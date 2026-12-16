"""Intervalos y pruebas de sensibilidad del artículo 1 (ver docs/articulo/diseno.md, sección Sensibilidad).

Se ejecuta después de src/articulo.py:  python src/sensibilidad.py
Escribe en data/resultados/articulo/:
  fairlie_ic.csv            descomposición principal con intervalos de 90% (bootstrap de conglomerados)
  sensibilidad_fairlie.csv  la descomposición en cada escenario
  sensibilidad_alerta.csv   la validación temporal en cada escenario
  sensibilidad_brechas.csv  brechas con signo al 20% en cada escenario (el principal de RQ3 es sin_trabaja)
  alerta_ic.csv             PR-AUC y captura top 20% con intervalos (bootstrap del año de prueba)
  atribucion_bloques.csv    atribución por bloque (SHAP lineal exacto de la regresión logística)
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from articulo import BLOQUES, DATA, POSPANDEMIA, SALIDA, disenio, fairlie, modelos, validacion_temporal  # noqa: E402

SIN_TRABAJO = {k: v for k, v in BLOQUES.items() if k != "trabajo"}
COLS = [c for b in BLOQUES.values() for c in b] + ["gestion"]


def fairlie_ic(d: pd.DataFrame, bloques=BLOQUES, B: int = 200, reps: int = 40, semilla: int = 3, **kw) -> pd.DataFrame:
    """Estimación puntual (200 órdenes) e intervalo de 90% re-muestreando conglomerados."""
    base = fairlie(d, "gestion", "Privada", "Pública", bloques, **kw).set_index("componente")
    rng = np.random.default_rng(semilla)
    grupos = d.groupby("cluster").indices
    claves = np.array(list(grupos))
    sims = []
    for i in range(B):
        idx = np.concatenate([grupos[k] for k in rng.choice(claves, len(claves))])
        r = fairlie(d.iloc[idx].reset_index(drop=True), "gestion", "Privada", "Pública", bloques, reps=reps,
                    semilla=i, **kw)
        sims.append(r.set_index("componente")[["aporte", "aporte_pct_brecha"]])
    sim = pd.concat(sims, keys=range(B), names=["rep"])
    q = sim.groupby(level="componente").quantile([0.05, 0.95]).unstack()
    out = base.copy()
    out["ic_bajo"], out["ic_alto"] = q[("aporte", 0.05)], q[("aporte", 0.95)]
    out["pct_ic_bajo"], out["pct_ic_alto"] = q[("aporte_pct_brecha", 0.05)], q[("aporte_pct_brecha", 0.95)]
    return out.reset_index()


def alerta_ic(d: pd.DataFrame, bloques=BLOQUES, anios=(2023, 2024, 2025), B: int = 500, semilla: int = 5) -> pd.DataFrame:
    """Re-muestrea el año de prueba para dar intervalos a PR-AUC y a la captura del 20% de mayor riesgo."""
    from sklearn.metrics import average_precision_score

    from articulo import alert_flags
    x, _ = disenio(d, {**bloques, "institucional": ["gestion"]})
    rng = np.random.default_rng(semilla)
    filas = []
    for t in anios:
        tr, te = d["AÑO"].between(2021, t - 1).to_numpy(), (d["AÑO"] == t).to_numpy()
        y = d.loc[te, "interrumpe"].to_numpy()
        for nombre, m in modelos(list(x.columns)).items():
            p = m.fit(x[tr], d.loc[tr, "interrumpe"]).predict_proba(x[te])[:, 1]
            est = {"pr_auc": [], "captura_top20": []}
            for _ in range(B):
                i = rng.integers(0, len(y), len(y))
                if y[i].sum() == 0:
                    continue
                est["pr_auc"].append(average_precision_score(y[i], p[i]))
                est["captura_top20"].append(alert_flags(p[i], 0.2)[y[i] == 1].mean())
            fila = {"anio_prueba": t, "modelo": nombre,
                    "pr_auc": average_precision_score(y, p), "captura_top20": alert_flags(p, 0.2)[y == 1].mean()}
            for k, v in est.items():
                fila[f"{k}_ic_bajo"], fila[f"{k}_ic_alto"] = np.percentile(v, [5, 95])
            filas.append(fila)
    return pd.DataFrame(filas)


def atribucion_bloques(d: pd.DataFrame, bloques=BLOQUES, anio_prueba: int = 2025) -> pd.DataFrame:
    """SHAP exacto de un modelo lineal en escala log-odds: coef_j * (z_ij - media de entrenamiento de z_j).

    Con StandardScaler la media de entrenamiento es 0, así que el aporte es coef_j * z_ij; se suma por bloque."""
    blq = {**bloques, "institucional": ["gestion"]}
    x, mapa = disenio(d, blq)
    tr, te = d["AÑO"].between(2021, anio_prueba - 1).to_numpy(), (d["AÑO"] == anio_prueba).to_numpy()
    m = modelos()["logistica"].fit(x[tr], d.loc[tr, "interrumpe"])
    z = m[0].transform(x[te])
    shap = z * m[-1].coef_[0]
    cols = list(x.columns)
    filas = []
    for b, cs in mapa.items():
        s = shap[:, [cols.index(c) for c in cs]].sum(axis=1)
        filas.append({"bloque": b, "media_abs_shap": float(np.abs(s).mean()),
                      "media_abs_shap_casos": float(np.abs(s[d.loc[te, "interrumpe"].to_numpy() == 1]).mean())})
    t = pd.DataFrame(filas)
    t["participacion"] = t["media_abs_shap"] / t["media_abs_shap"].sum()
    return t.sort_values("participacion", ascending=False)


def escenarios(u: pd.DataFrame) -> dict[str, dict]:
    """Cada escenario: datos para Fairlie (2022-2025), datos para la alerta, bloques y opciones."""
    base = u.dropna(subset=COLS)
    pos = base[base["AÑO"].isin(POSPANDEMIA)]
    mod = base[base["AÑO"] != 2020]
    vac = base.assign(interrumpe=base["no_matriculado"])  # cota superior: "de vacaciones" cuenta
    return {
        "principal": dict(fairlie=pos, alerta=mod, bloques=BLOQUES),
        "sin_trabaja": dict(fairlie=pos, alerta=mod, bloques=SIN_TRABAJO),
        "vacaciones_como_interrupcion": dict(fairlie=vac[vac["AÑO"].isin(POSPANDEMIA)], alerta=vac[vac["AÑO"] != 2020],
                                             bloques=BLOQUES),
        "sin_primer_anio": dict(fairlie=pos[pos["anio_estudio"] > 1], alerta=mod[mod["anio_estudio"] > 1],
                                bloques=BLOQUES),
        "con_2020_en_entrenamiento": dict(fairlie=pos, alerta=base, bloques=BLOQUES, desde=2020),
        "sin_factor_expansion": dict(fairlie=pos.assign(FACTOR07=1.0), alerta=mod, bloques=BLOQUES),
    }


if __name__ == "__main__":
    u = pd.read_parquet(DATA / "universitarios.parquet").rename(columns={"P208A": "edad"})
    SALIDA.mkdir(parents=True, exist_ok=True)
    sf, sa, sg = [], [], []
    for nombre, e in escenarios(u).items():
        f = fairlie(e["fairlie"], "gestion", "Privada", "Pública", e["bloques"])
        sf.append(f.assign(escenario=nombre, n=len(e["fairlie"]), casos=int(e["fairlie"]["interrumpe"].sum())))
        met, gaps = validacion_temporal(e["alerta"], bloques=e["bloques"], desde=e.get("desde", 2021))
        sa.append(met.assign(escenario=nombre))
        sg.append(gaps.assign(escenario=nombre))
        print(nombre, "listo", flush=True)
    pd.concat(sf).to_csv(SALIDA / "sensibilidad_fairlie.csv", index=False)
    pd.concat(sa).to_csv(SALIDA / "sensibilidad_alerta.csv", index=False)
    pd.concat(sg).to_csv(SALIDA / "sensibilidad_brechas.csv", index=False)
    e = escenarios(u)
    pd.concat([fairlie_ic(e["principal"]["fairlie"]).assign(escenario="principal"),
               fairlie_ic(e["sin_trabaja"]["fairlie"], SIN_TRABAJO).assign(escenario="sin_trabaja")]
              ).to_csv(SALIDA / "fairlie_ic.csv", index=False)
    print("fairlie_ic listo", flush=True)
    pd.concat([alerta_ic(e["principal"]["alerta"]).assign(escenario="principal"),
               alerta_ic(e["sin_trabaja"]["alerta"], SIN_TRABAJO).assign(escenario="sin_trabaja")]
              ).to_csv(SALIDA / "alerta_ic.csv", index=False)
    pd.concat([atribucion_bloques(e["principal"]["alerta"]).assign(escenario="principal"),
               atribucion_bloques(e["sin_trabaja"]["alerta"], SIN_TRABAJO).assign(escenario="sin_trabaja")]
              ).to_csv(SALIDA / "atribucion_bloques.csv", index=False)
    print("listo")
