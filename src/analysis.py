"""Interrupción anual de estudios universitarios con la ENAHO.

Definición (ver README): estudiantes que el año pasado estuvieron matriculados en una universidad, aún no
terminan la carrera, tienen 17-35 años y fueron entrevistados de abril a diciembre (para no confundir
vacaciones de verano con abandono). "Interrumpe" = este año no está matriculado, por una razón distinta de
"terminó sus estudios" o "de vacaciones".
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
RAZONES = {1: "Problemas económicos", 2: "Está trabajando", 3: "Terminó sus estudios", 5: "Problemas familiares",
           6: "De vacaciones", 7: "No hay centro de estudios cerca", 9: "No le interesa / no le gusta",
           10: "Quehaceres del hogar", 11: "Otra razón"}
POSPANDEMIA = (2022, 2023, 2024, 2025)


def universo(b: pd.DataFrame) -> pd.DataFrame:
    u = b[(b["P303"] == 1) & (b["P304A"] == 5) & (b["MES"] >= 4)
          & ~b["P301A"].isin([10, 11]) & b["P208A"].between(17, 35)].copy()
    u["no_matriculado"] = (u["P306"] == 2).astype(int)
    u["interrumpe"] = (u["no_matriculado"].astype(bool) & ~u["P313"].isin([3, 6])).astype(int)
    u["anio_estudio"] = u["P304B"].clip(1, 5)
    u["razon"] = u["P313"].map(RAZONES)
    u["cluster"] = u["AÑO"].astype(str) + "-" + u["CONGLOME"].astype(str)
    return u


def tasa(d: pd.DataFrame, col: str = "interrumpe") -> float:
    """Tasa ponderada con el factor de expansión de la ENAHO."""
    return float(np.average(d[col], weights=d["FACTOR07"]))


def tasa_ic(d: pd.DataFrame, col: str = "interrumpe", B: int = 400, semilla: int = 7) -> tuple[float, float, float]:
    """Tasa e intervalo de 90% por bootstrap de conglomerados (la ENAHO muestrea viviendas por conglomerado)."""
    rng = np.random.default_rng(semilla)
    grupos = {k: g[[col, "FACTOR07"]].to_numpy() for k, g in d.groupby("cluster")}
    claves = list(grupos)
    estim = []
    for _ in range(B):
        m = np.concatenate([grupos[claves[i]] for i in rng.integers(0, len(claves), len(claves))])
        estim.append(np.average(m[:, 0], weights=m[:, 1]))
    lo, hi = np.percentile(estim, [5, 95])
    return tasa(d, col), float(lo), float(hi)


def serie_anual(u: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for a, d in u.groupby("AÑO"):
        t, lo, hi = tasa_ic(d)
        filas.append({"anio": a, "tasa": t, "ic_bajo": lo, "ic_alto": hi,
                      "tasa_incl_vacaciones": tasa(d, "no_matriculado"), "n": len(d), "casos": int(d["interrumpe"].sum())})
    return pd.DataFrame(filas)


def brechas(u: pd.DataFrame, por: str) -> pd.DataFrame:
    d = u[u["AÑO"].isin(POSPANDEMIA)]
    filas = []
    for k, g in d.groupby(por):
        t, lo, hi = tasa_ic(g)
        filas.append({"grupo": k, "tasa": t, "ic_bajo": lo, "ic_alto": hi, "n": len(g), "casos": int(g["interrumpe"].sum())})
    return pd.DataFrame(filas)


def razones(u: pd.DataFrame) -> pd.DataFrame:
    d = u[u["AÑO"].isin(POSPANDEMIA) & (u["interrumpe"] == 1)]
    r = d.groupby("razon")["FACTOR07"].sum().sort_values(ascending=False)
    return pd.DataFrame({"razon": r.index, "porcentaje": (r / r.sum()).to_numpy(),
                         "casos": d["razon"].value_counts().reindex(r.index).to_numpy()})


FORMULA = ("interrumpe ~ C(quintil) + C(gestion, Treatment('Pública')) + C(sexo) "
           "+ C(region, Treatment('Lima Metropolitana')) + C(area) + C(anio_estudio) + edad")
ETIQUETAS = {
    "C(quintil)[T.2]": "Quintil 2 (vs. quintil 1, el más pobre)", "C(quintil)[T.3]": "Quintil 3",
    "C(quintil)[T.4]": "Quintil 4", "C(quintil)[T.5]": "Quintil 5 (el más rico)",
    "C(gestion, Treatment('Pública'))[T.Privada]": "Universidad privada (vs. pública)",
    "C(sexo)[T.Mujer]": "Mujer (vs. hombre)",
    "C(region, Treatment('Lima Metropolitana'))[T.Costa]": "Costa (vs. Lima Metropolitana)",
    "C(region, Treatment('Lima Metropolitana'))[T.Sierra]": "Sierra", "C(region, Treatment('Lima Metropolitana'))[T.Selva]": "Selva",
    "C(area)[T.Urbana]": "Área urbana (vs. rural)",
    "C(anio_estudio)[T.2.0]": "2.º año (vs. 1.º)", "C(anio_estudio)[T.3.0]": "3.er año", "C(anio_estudio)[T.4.0]": "4.º año",
    "C(anio_estudio)[T.5.0]": "5.º año o más", "edad": "Cada año más de edad",
}


def _datos_modelo(u: pd.DataFrame) -> pd.DataFrame:
    return u[u["AÑO"].isin(POSPANDEMIA)].dropna(subset=["quintil", "gestion", "anio_estudio", "sexo", "region"]).rename(
        columns={"P208A": "edad"})


def modelo(u: pd.DataFrame) -> pd.DataFrame:
    """Regresión logística con errores agrupados por conglomerado: razones de probabilidad (odds ratios)."""
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    p = _datos_modelo(u)
    m = smf.glm(FORMULA, data=p, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(p["cluster"])[0]})
    ic = m.conf_int()
    t = pd.DataFrame({"variable": m.params.index, "odds_ratio": np.exp(m.params.to_numpy()),
                      "ic_bajo": np.exp(ic[0].to_numpy()), "ic_alto": np.exp(ic[1].to_numpy()), "p_valor": m.pvalues.to_numpy()})
    t = t[t["variable"] != "Intercept"]
    t["etiqueta"] = t["variable"].map(ETIQUETAS)
    return t


def validacion(u: pd.DataFrame, anio_prueba: int = 2025) -> dict:
    """Entrena con los años anteriores y mide en un año que el modelo no vio."""
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    from sklearn.metrics import roc_auc_score
    p = _datos_modelo(u)
    tr, te = p[p["AÑO"] < anio_prueba], p[p["AÑO"] == anio_prueba]
    pred = smf.glm(FORMULA, data=tr, family=sm.families.Binomial()).fit().predict(te)
    corte = pred.quantile(0.8)
    return {"anio_prueba": anio_prueba, "auc": float(roc_auc_score(te["interrumpe"], pred)),
            "captura_top20": float(te.loc[pred >= corte, "interrumpe"].sum() / te["interrumpe"].sum()),
            "n_prueba": int(len(te)), "casos_prueba": int(te["interrumpe"].sum())}


if __name__ == "__main__":
    import json
    b = pd.read_parquet(DATA / "enaho_educacion.parquet")
    u = universo(b)
    salida = DATA / "resultados"
    salida.mkdir(exist_ok=True)
    u.to_parquet(DATA / "universitarios.parquet", index=False)
    serie_anual(u).to_csv(salida / "serie_anual.csv", index=False)
    for por in ["quintil", "gestion", "sexo", "region", "area", "anio_estudio"]:
        brechas(u, por).to_csv(salida / f"brecha_{por}.csv", index=False)
    razones(u).to_csv(salida / "razones.csv", index=False)
    modelo(u).to_csv(salida / "modelo.csv", index=False)
    v = validacion(u)
    (salida / "validacion.json").write_text(json.dumps(v, indent=2))
    print(pd.read_csv(salida / "serie_anual.csv").round(3).to_string(index=False))
    for por in ["quintil", "gestion", "sexo"]:
        print(pd.read_csv(salida / f"brecha_{por}.csv").round(3).to_string(index=False))
    print(pd.read_csv(salida / "razones.csv").round(3).to_string(index=False))
    print(v)
