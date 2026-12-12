"""Análisis del artículo 1 (ver docs/articulo/diseno.md).

RQ2: descomposición de Fairlie (2005) de la brecha de interrupción entre universidades privadas y públicas.
RQ3: validación temporal de una alerta temprana con punto de operación por capacidad (top-k) y brechas con signo.

Se ejecuta después de src/download.py y src/analysis.py:  python src/articulo.py
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
SALIDA = DATA / "resultados" / "articulo"
POSPANDEMIA = (2022, 2023, 2024, 2025)

# Bloques de variables (los nombres de columna salen de download.py / analysis.py).
BLOQUES = {
    "economico": ["quintil"],
    "trabajo": ["trabaja"],
    "demografico": ["sexo", "edad", "lengua_indigena"],
    "academico": ["anio_estudio"],
    "geografico": ["region", "area"],
}
CATEGORICAS = {"quintil", "sexo", "anio_estudio", "region", "area", "gestion"}


# ---------------------------------------------------------------- utilidades
def disenio(d: pd.DataFrame, bloques: dict[str, list[str]]) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Matriz de variables con dummies; devuelve también qué columnas pertenecen a cada bloque."""
    partes, mapa = [], {}
    for b, cols in bloques.items():
        cols = [c for c in cols if c in d.columns]
        if not cols:
            continue
        cat = [c for c in cols if c in CATEGORICAS]
        num = [c for c in cols if c not in CATEGORICAS]
        x = pd.get_dummies(d[cat].astype(str), drop_first=True, dtype=float) if cat else pd.DataFrame(index=d.index)
        x = pd.concat([x, d[num].astype(float)], axis=1)
        partes.append(x)
        mapa[b] = list(x.columns)
    return pd.concat(partes, axis=1), mapa


def _logit(x: pd.DataFrame, y: np.ndarray, w: np.ndarray):
    import statsmodels.api as sm
    return sm.GLM(y, sm.add_constant(x, has_constant="add"), family=sm.families.Binomial(), freq_weights=w).fit()


def _prob(x: np.ndarray, beta: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-(beta[0] + x @ beta[1:])))


# ---------------------------------------------------------------- RQ2: Fairlie
def fairlie(d: pd.DataFrame, grupo: str, alto: str, bajo: str, bloques: dict[str, list[str]] = BLOQUES,
            y: str = "interrumpe", peso: str = "FACTOR07", reps: int = 200, semilla: int = 11) -> pd.DataFrame:
    """Descomposición no lineal de Fairlie con coeficientes agrupados y orden aleatorio de bloques.

    brecha = P(alto) - P(bajo). Cada bloque recibe la caída media en la probabilidad predicha del grupo `alto`
    al reemplazar sus variables por las de un par del grupo `bajo` (pares por rango de probabilidad predicha).
    """
    rng = np.random.default_rng(semilla)
    x, mapa = disenio(d, bloques)
    w = d[peso].to_numpy(float)
    yv = d[y].to_numpy(float)
    beta = _logit(x, yv, w).params.to_numpy()
    X = x.to_numpy(float)
    ia, ib = np.flatnonzero(d[grupo].eq(alto).to_numpy()), np.flatnonzero(d[grupo].eq(bajo).to_numpy())
    brecha = np.average(yv[ia], weights=w[ia]) - np.average(yv[ib], weights=w[ib])
    explicada = np.average(_prob(X[ia], beta), weights=w[ia]) - np.average(_prob(X[ib], beta), weights=w[ib])
    idx = {b: [x.columns.get_loc(c) for c in cols] for b, cols in mapa.items()}
    nombres = list(idx)
    aporte = {b: [] for b in nombres}
    n = min(len(ia), len(ib))
    for _ in range(reps):
        sa = rng.choice(ia, n, replace=False, p=w[ia] / w[ia].sum()) if len(ia) > n else ia
        sb = rng.choice(ib, n, replace=False, p=w[ib] / w[ib].sum()) if len(ib) > n else ib
        sa = sa[np.argsort(_prob(X[sa], beta))]
        sb = sb[np.argsort(_prob(X[sb], beta))]
        actual = X[sa].copy()
        p_prev = _prob(actual, beta).mean()
        for b in rng.permutation(nombres):
            actual[:, idx[b]] = X[sb][:, idx[b]]
            p_new = _prob(actual, beta).mean()
            aporte[b].append(p_prev - p_new)
            p_prev = p_new
    filas = [{"componente": b, "aporte": float(np.mean(v)), "aporte_pct_brecha": float(np.mean(v) / brecha)}
             for b, v in aporte.items()]
    filas += [{"componente": "explicada_total", "aporte": float(explicada), "aporte_pct_brecha": float(explicada / brecha)},
              {"componente": "no_explicada", "aporte": float(brecha - explicada),
               "aporte_pct_brecha": float((brecha - explicada) / brecha)},
              {"componente": "brecha", "aporte": float(brecha), "aporte_pct_brecha": 1.0}]
    return pd.DataFrame(filas)


# ---------------------------------------------------------------- RQ3: alerta temprana
def alert_flags(prob: np.ndarray, rate: float) -> np.ndarray:
    """Marca el `rate` de mayor riesgo (regla de capacidad, no umbral fijo)."""
    k = max(1, int(round(rate * len(prob))))
    flag = np.zeros(len(prob), dtype=bool)
    flag[np.argsort(-prob, kind="stable")[:k]] = True
    return flag


def signed_gap(y: np.ndarray, flag: np.ndarray, grupos: np.ndarray) -> pd.DataFrame:
    """Tasa de marcados, FPR y FNR por grupo, y su diferencia con signo frente al grupo de menor tasa base."""
    filas = []
    for g in pd.unique(grupos):
        m = grupos == g
        yy, ff = y[m], flag[m]
        filas.append({"grupo": g, "n": int(m.sum()), "casos": int(yy.sum()), "tasa_base": float(yy.mean()),
                      "marcados": float(ff.mean()),
                      "fpr": float(ff[yy == 0].mean()) if (yy == 0).any() else np.nan,
                      "fnr": float((~ff[yy == 1]).mean()) if (yy == 1).any() else np.nan})
    t = pd.DataFrame(filas).sort_values("tasa_base").reset_index(drop=True)
    ref = t.iloc[0]
    for c in ("marcados", "fpr", "fnr"):
        t[f"brecha_{c}"] = t[c] - ref[c]
    return t


class ReglasSimples:
    """Puntaje de reglas que una oficina de bienestar podría aplicar sin modelo: 1 punto por cada factor de
    riesgo conocido (universidad privada, primer año, quintiles 1-2, hombre). No aprende nada de los datos."""

    def __init__(self, columnas: list[str]):
        self.columnas = list(columnas)

    def fit(self, x, y):
        return self

    def predict_proba(self, x):
        x = pd.DataFrame(np.asarray(x, float), columns=self.columnas)
        def col(c):
            return x[c] if c in x else pd.Series(0.0, index=x.index)
        primer_anio = 1 - x[[c for c in x if c.startswith("anio_estudio_")]].sum(axis=1)
        quintil_bajo = 1 - x[[c for c in x if c.startswith("quintil_") and c[-1] in "345"]].sum(axis=1)
        s = (1 - col("gestion_Pública")) + primer_anio + quintil_bajo + (1 - col("sexo_Mujer"))
        s = s.to_numpy() + np.random.default_rng(0).random(len(s)) * 1e-6  # desempate reproducible
        p = s / 5
        return np.column_stack([1 - p, p])


def modelos(columnas: list[str] | None = None):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {
        "logistica": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
        "boosting": HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                                   l2_regularization=1.0, random_state=0),
        **({"reglas": ReglasSimples(columnas)} if columnas is not None else {}),
    }


def validacion_temporal(d: pd.DataFrame, anios_prueba=(2023, 2024, 2025), tasas=(0.1, 0.2, 0.3),
                        y: str = "interrumpe", bloques: dict[str, list[str]] = BLOQUES, desde: int = 2021,
                        reglas: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Entrena con desde..(t-1) (por defecto sin 2020) y prueba en t. Devuelve métricas y brechas con signo."""
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
    blq = {**bloques, "institucional": ["gestion"]}
    x_all, _ = disenio(d, blq)
    met, gaps = [], []
    for t in anios_prueba:
        tr = d["AÑO"].between(desde, t - 1).to_numpy()
        te = (d["AÑO"] == t).to_numpy()
        ytr, yte = d.loc[tr, y].to_numpy(), d.loc[te, y].to_numpy()
        for nombre, m in modelos(list(x_all.columns) if reglas else None).items():
            m.fit(x_all[tr], ytr)
            p = m.predict_proba(x_all[te])[:, 1]
            fila = {"anio_prueba": t, "modelo": nombre, "n": int(te.sum()), "casos": int(yte.sum()),
                    "tasa_base": float(yte.mean()), "pr_auc": float(average_precision_score(yte, p)),
                    "auc": float(roc_auc_score(yte, p)), "brier": float(brier_score_loss(yte, p))}
            for r in tasas:
                f = alert_flags(p, r)
                fila[f"captura_top{int(r * 100)}"] = float(f[yte == 1].mean())
                if r == 0.2:
                    for col in ("gestion", "region", "quintil", "sexo"):
                        g = signed_gap(yte, f, d.loc[te, col].astype(str).to_numpy())
                        gaps.append(g.assign(anio_prueba=t, modelo=nombre, variable=col))
            met.append(fila)
    return pd.DataFrame(met), pd.concat(gaps, ignore_index=True)


if __name__ == "__main__":
    u = pd.read_parquet(DATA / "universitarios.parquet").rename(columns={"P208A": "edad"})
    falta = [c for c in ("trabaja", "lengua_indigena") if c not in u]
    if falta:
        raise SystemExit(f"Faltan {falta}: vuelve a correr src/download.py y src/analysis.py con el módulo 500.")
    SALIDA.mkdir(parents=True, exist_ok=True)
    pos = u[u["AÑO"].isin(POSPANDEMIA)].dropna(subset=[c for b in BLOQUES.values() for c in b] + ["gestion"])
    fairlie(pos, "gestion", "Privada", "Pública").to_csv(SALIDA / "fairlie_gestion.csv", index=False)
    mod = u[u["AÑO"] != 2020].dropna(subset=[c for b in BLOQUES.values() for c in b] + ["gestion"])
    met, gaps = validacion_temporal(mod)
    met.to_csv(SALIDA / "validacion_temporal.csv", index=False)
    gaps.to_csv(SALIDA / "brechas_con_signo.csv", index=False)
    (SALIDA / "resumen.json").write_text(json.dumps({"n_pospandemia": len(pos), "casos": int(pos["interrumpe"].sum())}, indent=2))
    print(met.round(3).to_string(index=False))
