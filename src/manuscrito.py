"""Borrador de Methods y Results del artículo 1, en inglés, con cada número leído de data/resultados/.

Se ejecuta después de src/figuras.py:  python src/manuscrito.py
Escribe docs/articulo/manuscript_methods_results.md. Ricardo reescribe el texto con su voz; aquí solo
se garantiza que las cifras coinciden con los archivos de resultados.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "data" / "resultados"
ART = RES / "articulo"
POS = (2022, 2023, 2024, 2025)


def p1(x: float) -> str:
    """Porcentaje con un decimal."""
    return f"{x * 100:.1f}"


def p0(x: float) -> str:
    return f"{x * 100:.0f}"


def cifras() -> dict:
    """Todas las cifras que cita el texto, en un solo diccionario (regla de la etapa 5 del skill)."""
    c: dict = {}
    u = pd.read_parquet(RAIZ / "data" / "universitarios.parquet")
    pos = u[u["AÑO"].isin(POS)]
    w = pos["FACTOR07"]
    c["n_total"], c["n_pos"], c["casos_pos"] = len(u), len(pos), int(pos["interrumpe"].sum())
    c["sh_privada"] = np.average(pos["gestion"].eq("Privada"), weights=w)
    c["sh_trabaja"] = np.average(pos["trabaja"], weights=w)
    c["sh_lengua"] = np.average(pos["lengua_indigena"], weights=w)
    c["serie"] = pd.read_csv(RES / "serie_anual.csv").set_index("anio")
    c["gestion"] = pd.read_csv(RES / "brecha_gestion.csv").set_index("grupo")
    c["quintil"] = pd.read_csv(RES / "brecha_quintil.csv").set_index("grupo")
    c["sexo"] = pd.read_csv(RES / "brecha_sexo.csv").set_index("grupo")
    c["razones"] = pd.read_csv(RES / "razones.csv").set_index("razon")
    c["or"] = pd.read_csv(RES / "modelo.csv").set_index("variable")
    f = pd.read_csv(ART / "fairlie_ic.csv")
    c["fp"] = f[f["escenario"] == "principal"].set_index("componente")
    c["fs"] = f[f["escenario"] == "sin_trabaja"].set_index("componente")
    c["sf"] = pd.read_csv(ART / "sensibilidad_fairlie.csv")
    c["sa"] = pd.read_csv(ART / "sensibilidad_alerta.csv")
    c["ai"] = pd.read_csv(ART / "alerta_ic.csv")
    g = pd.read_csv(ART / "sensibilidad_brechas.csv")
    c["gaps"] = g[(g["escenario"] == "sin_trabaja") & (g["modelo"] == "logistica")].groupby(
        ["variable", "grupo"])[["tasa_base", "marcados", "fnr", "fpr"]].mean()
    c["shap"] = pd.read_csv(ART / "atribucion_bloques.csv")
    c["resumen"] = json.loads((ART / "resumen.json").read_text())
    return c


def resumen(c: dict) -> str:
    """Abstract para JCSR: como máximo 150 palabras (instrucciones para autores de SAGE)."""
    ge, fp, sa = c["gestion"], c["fp"], c["sa"]
    lg = sa[(sa["escenario"] == "sin_trabaja") & (sa["modelo"] == "logistica")]
    gp = c["gaps"]
    s = c["serie"]
    a = (f"Evidence on university dropout in Peru comes almost entirely from single institutions. Using seven rounds of the "
         f"nationally representative household survey (ENAHO, 2019–2025), we estimate annual interruption, "
         f"decompose the private–public gap and test a survey-based early warning. Interruption was "
         f"{p1(s.loc[2025, 'tasa'])}% in 2025. Private-university students interrupt more often than public ones "
         f"({p1(ge.loc['Privada', 'tasa'])}% vs. {p1(ge.loc['Pública', 'tasa'])}%), yet a Fairlie decomposition "
         f"attributes none of the gap to student composition: richer households should lower private dropout, and "
         f"the unexplained part equals {p0(fp.loc['no_explicada', 'aporte_pct_brecha'])}% of the gap. Flagging "
         f"20% of students, a model trained on earlier years captures {p0(lg['captura_top20'].min())}–"
         f"{p0(lg['captura_top20'].max())}% of the next year's interruptions and misses "
         f"{p0(gp.loc[('gestion', 'Pública'), 'fnr'])}% of those in public universities. National surveys can "
         f"size support programmes, but timely targeting needs institutional data.")
    n = len(a.split())
    if n > 150:
        raise ValueError(f"El abstract tiene {n} palabras; JCSR permite 150")
    return f"## Abstract ({n} words)\n\n{a}\n\n**Keywords:** university dropout; private universities; Fairlie decomposition; early warning; algorithmic fairness; Peru\n"


def texto(c: dict) -> str:
    s, ge, q, sx, rz, od = c["serie"], c["gestion"], c["quintil"], c["sexo"], c["razones"], c["or"]
    fp, fs, sf, sa, ai, gp = c["fp"], c["fs"], c["sf"], c["sa"], c["ai"], c["gaps"]
    pri = "C(gestion, Treatment('Pública'))[T.Privada]"
    main = sa[(sa["escenario"] == "sin_trabaja")]
    lg = main[main["modelo"] == "logistica"].set_index("anio_prueba")
    bo = main[main["modelo"] == "boosting"].set_index("anio_prueba")
    rg = main[main["modelo"] == "reglas"].set_index("anio_prueba")
    up = sa[(sa["escenario"] == "principal") & (sa["modelo"] == "logistica")].set_index("anio_prueba")
    ic = ai[(ai["escenario"] == "sin_trabaja") & (ai["modelo"] == "logistica")].set_index("anio_prueba")
    ne = sf[sf["componente"] == "no_explicada"].set_index("escenario")["aporte_pct_brecha"]
    otros = ne.drop(["principal"])
    sh = c["shap"]
    shs = sh[sh["escenario"] == "sin_trabaja"].set_index("bloque")["participacion"]
    shp = sh[sh["escenario"] == "principal"].set_index("bloque")["participacion"]

    def rango(serie, f=p0):
        return f"{f(serie.min())}–{f(serie.max())}"

    t = f"""# Draft: Methods and Results (Article 1)

*Generated by `src/manuscrito.py` from the files in `data/resultados/`. Every number below is read from those
files; do not edit numbers by hand, re-run the script instead. Ricardo rewrites the prose in his own voice.*

Working title: *Who leaves university in Peru? Private–public dropout gaps and the limits of survey-based early
warning, 2019–2025*

Target journal: *Journal of College Student Retention: Research, Theory & Practice* (APA 7th, abstract up to
150 words, usually 16–36 pages).

{resumen(c)}
## 2. Data and methods

### 2.1 Data

We use the annual microdata of Peru's National Household Survey (Encuesta Nacional de Hogares, ENAHO) for
2019–2025, published by the National Institute of Statistics and Informatics (INEI). We merge the education
module (module 300), the employment module (module 500) and the household summary file (Sumaria). ENAHO is a
stratified, multi-stage area sample of dwellings; every estimate uses the person-level expansion factor, and
uncertainty is computed by resampling primary sampling units (conglomerados).

### 2.2 Study population and outcome

The population is people aged 17–35 who were enrolled in a university in the previous year and had not yet
completed their degree. We keep interviews from April to December, because in the January–March summer break
"not enrolled" mostly means "on vacation". The outcome, *interruption*, equals 1 when the person is not enrolled
in the current year for any reason other than "finished studies" or "on vacation". The pooled sample has
{c["n_total"]:,} students in 2019–2025; the 2022–2025 post-pandemic pool used for group comparisons has
{c["n_pos"]:,} students and {c["casos_pos"]} interruptions.

### 2.3 Covariates

Covariates are grouped into blocks: *economic* (national quintile of household per-capita expenditure, weighted
by persons), *works* (employed in the survey reference week, module 500), *demographic* (sex, age, Indigenous
mother tongue: Quechua, Aymara or an Amazonian language, codes verified in the INEI data dictionaries),
*academic* (year of study, 1 to 5 or more), *geographic* (natural region and urban/rural area) and
*institutional* (private or public university). In 2022–2025, {p0(c["sh_privada"])}% of students attended a
private university, {p0(c["sh_trabaja"])}% worked in the reference week and {p0(c["sh_lengua"])}% had an
Indigenous mother tongue (weighted).

Employment is measured in the interview week, after the student has or has not left university, so it may be a
consequence of interruption rather than a cause. We therefore report every result with and without this block,
and the early-warning results without it are the main specification.

### 2.4 RQ1: annual interruption rate

Annual weighted rates with 90% intervals from 400 cluster-bootstrap replicates. As an upper bound we also
count "on vacation" as interruption.

### 2.5 RQ2: decomposition of the private–public gap

We decompose the 2022–2025 gap between private and public universities with the non-linear decomposition of
Fairlie (2005). A weighted logit on the pooled sample gives the coefficients; the explained part is the
difference in mean predicted probabilities between groups, and each block's contribution is obtained by
sequentially replacing the private-university students' block values with those of matched public-university
students (matched by rank of predicted probability), averaged over 200 random block orderings. Intervals (90%)
come from 200 cluster-bootstrap replicates.

### 2.6 RQ3: survey-based early warning

We emulate a university that can only tutor a fixed share of students. Models are trained on 2021 to *t*−1 and
tested on year *t* = 2023, 2024 and 2025 (2020 is excluded because of its mostly telephone fieldwork and small
sample). We compare a standardized logistic regression, a gradient-boosting classifier (histogram-based, depth
3) and a simple rule score with one point each for private university, first year, quintiles 1–2 and male.
Students are flagged by capacity (the top 10%, 20% or 30% of predicted risk), not by a 0.5 threshold. The
primary metric is the precision–recall AUC (Saito & Rehmsmeier, 2015), with ROC AUC, Brier score and the share
of dropouts captured at each capacity. Intervals (90%) come from 500 bootstrap resamples of the test year.
Fairness is assessed by slicing (Gardner et al., 2019): per-group flag rate, false-positive and false-negative
rates at 20% capacity, with signed gaps oriented by the observed base rate. Feature attribution uses exact
linear SHAP values (Lundberg & Lee, 2017) of the logistic model, summed by block. The models are unweighted, so
the base rates in this section are sample rates.

### 2.7 Sensitivity analyses

(1) without the *works* block; (2) "on vacation" counted as interruption; (3) first-year students excluded;
(4) 2020 included in training; (5) without the expansion factor (affects only the rates and the
decomposition).

## 3. Results

### 3.1 RQ1: interruption fell after the pandemic but did not disappear

The annual interruption rate was {p1(s.loc[2019, "tasa"])}% in 2019 (90% CI {p1(s.loc[2019, "ic_bajo"])}–{p1(s.loc[2019, "ic_alto"])}),
peaked at {p1(s.loc[2020, "tasa"])}% in 2020 and has stayed between {p1(s.loc[list(POS), "tasa"].min())}% and
{p1(s.loc[list(POS), "tasa"].max())}% since 2022, ending at {p1(s.loc[2025, "tasa"])}% in 2025 (90% CI
{p1(s.loc[2025, "ic_bajo"])}–{p1(s.loc[2025, "ic_alto"])}; upper bound {p1(s.loc[2025, "tasa_incl_vacaciones"])}%) (Figure 1, Table 1).
Households attribute most interruptions to money: economic problems ({p0(rz.loc["Problemas económicos", "porcentaje"])}%)
and working ({p0(rz.loc["Está trabajando", "porcentaje"])}%); lack of interest accounts for {p0(rz.loc["No le interesa / no le gusta", "porcentaje"])}%.

### 3.2 RQ2: the private–public gap is not explained by who enrols

In 2022–2025, {p1(ge.loc["Privada", "tasa"])}% of private-university students interrupted their studies, against
{p1(ge.loc["Pública", "tasa"])}% in public universities, a gap of {p1(fp.loc["brecha", "aporte"])} percentage points
(90% CI {p1(fp.loc["brecha", "ic_bajo"])}–{p1(fp.loc["brecha", "ic_alto"])}). Interruption falls with household
expenditure ({p1(q.loc[1, "tasa"])}% in the poorest quintile, {p1(q.loc[5, "tasa"])}% in the richest) and is higher
for men ({p1(sx.loc["Hombre", "tasa"])}%) than for women ({p1(sx.loc["Mujer", "tasa"])}%). In a logit with
cluster-robust errors, attending a private university multiplies the odds of interruption by
{od.loc[pri, "odds_ratio"]:.1f} (95% CI {od.loc[pri, "ic_bajo"]:.1f}–{od.loc[pri, "ic_alto"]:.1f}).

The decomposition (Figure 2, Table 2) shows that composition does not explain the gap. The explained part is
{p1(fp.loc["explicada_total", "aporte"])} points (90% CI {p1(fp.loc["explicada_total", "ic_bajo"])} to
{p1(fp.loc["explicada_total", "ic_alto"])}): private-university students come from richer households, which by
itself should lower their interruption by {p1(-fp.loc["economico", "aporte"])} points. Employment
({p1(fp.loc["trabajo", "aporte"])} points) and demographics ({p1(fp.loc["demografico", "aporte"])}) push the other way.
The unexplained part is {p1(fp.loc["no_explicada", "aporte"])} points, {p0(fp.loc["no_explicada", "aporte_pct_brecha"])}% of the gap.
Without the *works* block it rises to {p1(fs.loc["no_explicada", "aporte"])} points ({p0(fs.loc["no_explicada", "aporte_pct_brecha"])}%).
Across the sensitivity analyses the unexplained share ranges from {p0(otros.min())}% to {p0(otros.max())}% of the gap (Table 4).

### 3.3 RQ3: a household survey supports only a weak early warning, and it misses the low-risk groups

Without the *works* block, the logistic model flagging 20% of students captures
{p0(lg.loc[2023, "captura_top20"])}%, {p0(lg.loc[2024, "captura_top20"])}% and {p0(lg.loc[2025, "captura_top20"])}% of
interruptions in 2023, 2024 and 2025 (2025: 90% CI {p0(ic.loc[2025, "captura_top20_ic_bajo"])}–{p0(ic.loc[2025, "captura_top20_ic_alto"])}%),
with a PR-AUC of {lg["pr_auc"].min():.3f}–{lg["pr_auc"].max():.3f} against base rates of
{p1(lg["tasa_base"].min())}–{p1(lg["tasa_base"].max())}% and a ROC AUC of {lg["auc"].min():.2f}–{lg["auc"].max():.2f}
(Figure 3, Table 3). Gradient boosting does not improve on it (capture {rango(bo["captura_top20"])}%), and the
rule score captures {rango(rg["captura_top20"])}%. Adding *works*, measured after the fact, raises capture to
{rango(up["captura_top20"])}%; we treat that as an upper bound, not as attainable early warning.

The errors are not evenly spread (Figure 4a). At 20% capacity, averaged over the three test years, the model
misses {p0(gp.loc[("gestion", "Pública"), "fnr"])}% of interruptions in public universities against
{p0(gp.loc[("gestion", "Privada"), "fnr"])}% in private ones, {p0(gp.loc[("sexo", "Mujer"), "fnr"])}% among women
against {p0(gp.loc[("sexo", "Hombre"), "fnr"])}% among men, {p0(gp.loc[("region", "Sierra"), "fnr"])}% in the highlands
against {p0(gp.loc[("region", "Selva"), "fnr"])}% in the Amazon, and {p0(gp.loc[("quintil", "5"), "fnr"])}% in the
richest quintile against {p0(gp.loc[("quintil", "1"), "fnr"])}% in the poorest. A capacity rule concentrates flags on
high-base-rate groups, so students who leave from low-risk groups are largely invisible to it. Without *works*,
the risk score draws about equally on demographic ({p0(shs["demografico"])}% of mean absolute SHAP), institutional
({p0(shs["institucional"])}%) and economic ({p0(shs["economico"])}%) blocks; when *works* is included it becomes the
largest block ({p0(shp["trabajo"])}%) (Figure 4b).

## Figures and tables

- Figure 1: `figuras/fig1_serie_anual.png`. Annual interruption rate, 2019–2025, with 90% intervals and upper bound.
- Figure 2: `figuras/fig2_fairlie.png`. Fairlie decomposition of the private–public gap, 2022–2025.
- Figure 3: `figuras/fig3_captura.png`. Share of dropouts captured by capacity, model and test year.
- Figure 4: `figuras/fig4_equidad_mecanismo.png`. (a) Missed dropouts by group; (b) attribution by block.
- Tables 1–4: `resultados.md`.

## Placeholders for the author

[Author name, affiliation and ORCID] · [Funding: none / to complete] · [CRediT: sole author] ·
[Competing interests] · [Data availability: ENAHO microdata are public at INEI; code at the GitHub repository] ·
[Declaration of generative AI use, worded per the target journal's policy]
"""
    return t


if __name__ == "__main__":
    out = RAIZ / "docs" / "articulo" / "manuscript_methods_results.md"
    out.write_text(texto(cifras()))
    print("escrito", out)
