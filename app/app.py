"""Dashboard: ¿quién deja la universidad en el Perú y por qué? (ENAHO 2019-2025)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RES = Path(__file__).resolve().parents[1] / "data" / "resultados"
ACCENT, INK, MUTED, SAND, WARN, GREY = "#0F5E6E", "#1F2933", "#5B6770", "#E9E4D8", "#B4532A", "#9AA5AE"

T = {
    "es": {
        "title": "¿Quién deja la universidad en el Perú y por qué?",
        "sub": "Interrupción anual de estudios universitarios, 2019-2025. Fuente: INEI, Encuesta Nacional de Hogares (ENAHO).",
        "k1": "Interrumpen cada año (2025)", "k2": "Privada vs. pública", "k3": "Hogares más pobres vs. más ricos",
        "k1d": "de los universitarios", "k2d": "2022-2025", "k3d": "quintil 1 vs. 5, 2022-2025",
        "h1": "1. ¿Cuántos interrumpen cada año?",
        "h1d": "Tasa ponderada con intervalo de 90% (bootstrap por conglomerado). 2020 fue una encuesta telefónica con menos casos.",
        "f1": "**Hallazgo:** después del pico de la pandemia (17% en 2020), la interrupción se estabilizó en torno a 4% al año, por debajo del 5.7% de 2019. En 2025 fue {t25:.1%}.",
        "h2": "2. ¿Dónde es más alta?",
        "pick": "Comparar por",
        "dims": {"gestion": "Tipo de universidad", "quintil": "Quintil de gasto del hogar", "sexo": "Sexo",
                 "anio_estudio": "Año de estudios", "region": "Región", "area": "Área"},
        "f2": "**Hallazgo:** las universidades privadas pierden 4.9% de sus estudiantes al año, más del doble que las públicas (2.1%). También interrumpen más los hombres (5.0% vs. 3.1%) y los estudiantes de hogares de menores ingresos.",
        "h3": "3. ¿Por qué lo dejan?",
        "h3d": "Razón principal declarada por quienes interrumpieron, 2022-2025 (ponderado).",
        "f3": "**Hallazgo:** tres de cada cuatro lo dejan por dinero: problemas económicos (52%) o porque están trabajando (24%). La falta de interés es menos de 4%.",
        "h4": "4. ¿La brecha de las privadas se explica por el ingreso?",
        "h4d": "Regresión logística, 2022-2025. Un valor de 2 significa el doble de probabilidad (en odds) de interrumpir, con todo lo demás igual. Las líneas son intervalos de 95%.",
        "f4": "**Hallazgo:** no. Comparando estudiantes del mismo nivel de ingreso, sexo, región, año de estudios y edad, estudiar en una privada multiplica por 2.5 las probabilidades de interrumpir. Y al separar ese efecto, el del ingreso se vuelve más fuerte: las probabilidades (odds) del quintil más rico son 78% menores que las del más pobre. El primer año es el más crítico.",
        "h5": "5. ¿Se puede anticipar quién lo dejará?",
        "h5d": "Modelo entrenado con 2022-2024 y medido en 2025, un año que no vio.",
        "auc": "Capacidad de ordenar el riesgo (AUC)", "cap": "Casos detectados en el 20% de mayor riesgo",
        "f5": "**Hallazgo:** con datos de una encuesta de hogares, el modelo ordena el riesgo mejor que el azar (AUC {auc:.2f}), pero solo detecta {cap:.0%} de los casos en el 20% de mayor riesgo. Para alertas tempranas útiles, una universidad necesita sus propios datos: notas, pagos, asistencia y uso de plataformas.",
        "h6": "6. Decisiones de datos",
        "q": [
            "**Quién entra:** matriculados en una universidad el año anterior, sin carrera terminada, de 17 a 35 años.",
            "**Abril a diciembre:** se excluyen entrevistas de enero a marzo, cuando \"no estoy matriculado\" suele significar vacaciones.",
            "**Qué cuenta como interrupción:** no estar matriculado este año, salvo por \"terminó sus estudios\" o \"de vacaciones\". Incluyendo vacaciones, la tasa 2025 sube de {t25:.1%} a {s25:.1%}.",
            "**Formatos que cambian:** el archivo 2025 del INEI usa punto y coma y coma decimal; 2019-2024 usan coma y punto. La carga detecta el formato en vez de suponerlo.",
            "**Muestra:** cerca de 2 400 universitarios por año y unos 80-140 casos de interrupción, por eso se muestran intervalos y se agrupan 2022-2025 para comparar grupos.",
        ],
        "foot": "Datos: microdatos públicos de la ENAHO (INEI). Código y metodología en GitHub. Autor: Ricardo Dulanto.",
        "tasa": "Tasa de interrupción",
    },
    "en": {
        "title": "Who drops out of university in Peru, and why?",
        "sub": "Annual university dropout, 2019-2025. Source: INEI National Household Survey (ENAHO).",
        "k1": "Drop out each year (2025)", "k2": "Private vs. public", "k3": "Poorest vs. richest households",
        "k1d": "of university students", "k2d": "2022-2025", "k3d": "quintile 1 vs. 5, 2022-2025",
        "h1": "1. How many drop out each year?",
        "h1d": "Weighted rate with 90% interval (cluster bootstrap). 2020 was a phone survey with fewer cases.",
        "f1": "**Finding:** after the pandemic peak (17% in 2020), dropout settled at about 4% a year, below 5.7% in 2019. In 2025 it was {t25:.1%}.",
        "h2": "2. Where is it highest?",
        "pick": "Compare by",
        "dims": {"gestion": "University type", "quintil": "Household spending quintile", "sexo": "Sex",
                 "anio_estudio": "Year of study", "region": "Region", "area": "Area"},
        "f2": "**Finding:** private universities lose 4.9% of their students a year, more than twice public ones (2.1%). Men (5.0% vs. 3.1%) and students from lower-income households also drop out more.",
        "h3": "3. Why do they leave?",
        "h3d": "Main reason given by those who dropped out, 2022-2025 (weighted).",
        "f3": "**Finding:** three in four leave over money: financial problems (52%) or because they are working (24%). Lack of interest is under 4%.",
        "h4": "4. Is the private-university gap explained by income?",
        "h4d": "Logistic regression, 2022-2025. A value of 2 means twice the odds of dropping out, all else equal. Lines are 95% intervals.",
        "f4": "**Finding:** no. Comparing students with the same income level, sex, region, year of study and age, attending a private university multiplies the odds of dropping out by 2.5. Once that is separated, the income effect gets stronger: the richest quintile has 78% lower odds than the poorest. First year is the most critical.",
        "h5": "5. Can we predict who will drop out?",
        "h5d": "Model trained on 2022-2024 and measured on 2025, a year it never saw.",
        "auc": "Ability to rank risk (AUC)", "cap": "Cases caught in the riskiest 20%",
        "f5": "**Finding:** with household-survey data, the model ranks risk better than chance (AUC {auc:.2f}) but catches only {cap:.0%} of cases in the riskiest 20%. Useful early warnings need a university's own data: grades, payments, attendance and platform usage.",
        "h6": "6. Data decisions",
        "q": [
            "**Who is in:** enrolled at a university the previous year, degree not finished, aged 17 to 35.",
            "**April to December:** January-March interviews are excluded, when \"not enrolled\" usually means summer break.",
            "**What counts as dropout:** not enrolled this year, except for \"finished studies\" or \"on vacation\". Counting vacation, the 2025 rate rises from {t25:.1%} to {s25:.1%}.",
            "**Changing formats:** INEI's 2025 file uses semicolons and decimal commas; 2019-2024 use commas and points. The loader detects the format instead of assuming it.",
            "**Sample:** about 2,400 university students a year and 80-140 dropouts, so intervals are shown and 2022-2025 are pooled to compare groups.",
        ],
        "foot": "Data: public ENAHO microdata (INEI). Code and methodology on GitHub. Author: Ricardo Dulanto.",
        "tasa": "Dropout rate",
    },
}
EN = {"Privada": "Private", "Pública": "Public", "Hombre": "Men", "Mujer": "Women", "Urbana": "Urban", "Rural": "Rural",
      "Costa": "Coast", "Sierra": "Highlands", "Selva": "Amazon", "Lima Metropolitana": "Metropolitan Lima",
      "Problemas económicos": "Financial problems", "Está trabajando": "Working", "Otra razón": "Other",
      "Problemas familiares": "Family problems", "Quehaceres del hogar": "Housework",
      "No le interesa / no le gusta": "Not interested", "No hay centro de estudios cerca": "No school nearby"}
EN_OR = {"Quintil 2 (vs. quintil 1, el más pobre)": "Quintile 2 (vs. 1, poorest)", "Quintil 3": "Quintile 3",
         "Quintil 4": "Quintile 4", "Quintil 5 (el más rico)": "Quintile 5 (richest)",
         "Universidad privada (vs. pública)": "Private university (vs. public)", "Mujer (vs. hombre)": "Woman (vs. man)",
         "Costa (vs. Lima Metropolitana)": "Coast (vs. Metro Lima)", "Sierra": "Highlands", "Selva": "Amazon",
         "Área urbana (vs. rural)": "Urban (vs. rural)", "2.º año (vs. 1.º)": "Year 2 (vs. year 1)", "3.er año": "Year 3",
         "4.º año": "Year 4", "5.º año o más": "Year 5+", "Cada año más de edad": "Each extra year of age"}

st.set_page_config(page_title="Deserción universitaria en el Perú", page_icon="🎓", layout="wide")
st.markdown("<style>.block-container{max-width:1050px;padding-top:2rem} h1{font-size:2rem!important;letter-spacing:-.02em}"
            "[data-testid=stMetricValue]{color:#0F5E6E}</style>", unsafe_allow_html=True)
lang = st.radio("Idioma / Language", ["es", "en"], horizontal=True, label_visibility="collapsed",
                format_func=lambda x: "Español" if x == "es" else "English")
t = T[lang]
tr = (lambda s: EN.get(s, s)) if lang == "en" else (lambda s: s)


@st.cache_data
def leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(RES / nombre)


def layout(fig: go.Figure, h: int = 340, xfmt: str | None = None, yfmt: str | None = None) -> go.Figure:
    fig.update_layout(height=h, margin=dict(l=10, r=30, t=10, b=10), plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=INK, size=13), showlegend=False)
    fig.update_xaxes(gridcolor=SAND, zeroline=False, tickformat=xfmt)
    fig.update_yaxes(gridcolor=SAND, zeroline=False, tickformat=yfmt)
    return fig


serie = leer("serie_anual.csv")
gest, quint = leer("brecha_gestion.csv").set_index("grupo"), leer("brecha_quintil.csv").set_index("grupo")
val = json.loads((RES / "validacion.json").read_text())
u25 = serie.set_index("anio").loc[2025]

st.title(t["title"])
st.caption(t["sub"])
c1, c2, c3 = st.columns(3)
c1.metric(t["k1"], f"{u25.tasa:.1%}")
c1.caption(t["k1d"])
c2.metric(t["k2"], f"{gest.loc['Privada', 'tasa']:.1%} vs. {gest.loc['Pública', 'tasa']:.1%}")
c2.caption(t["k2d"])
c3.metric(t["k3"], f"{quint.loc[1, 'tasa']:.1%} vs. {quint.loc[5, 'tasa']:.1%}")
c3.caption(t["k3d"])

st.subheader(t["h1"])
st.caption(t["h1d"])
fig = go.Figure()
fig.add_trace(go.Scatter(x=list(serie.anio) + list(serie.anio[::-1]), y=list(serie.ic_alto) + list(serie.ic_bajo[::-1]),
                         fill="toself", fillcolor="rgba(15,94,110,0.12)", line=dict(width=0), mode="lines", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=serie.anio, y=serie.tasa, mode="lines+markers", line=dict(color=ACCENT, width=3),
                         marker=dict(size=7), name=t["tasa"], hovertemplate="%{x}: %{y:.1%}<extra></extra>"))
fig.add_trace(go.Scatter(x=serie.anio, y=serie.ic_alto + 0.012, mode="text", text=[f"{v:.1%}" for v in serie.tasa],
                         textfont=dict(color=INK), hoverinfo="skip"))
layout(fig, yfmt=".0%").update_yaxes(range=[0, 0.22])
st.plotly_chart(fig, width="stretch")
st.markdown(t["f1"].format(t25=u25.tasa))

st.subheader(t["h2"])
dim = st.segmented_control(t["pick"], list(t["dims"]), format_func=lambda d: t["dims"][d], default="gestion")
dim = dim or "gestion"
b = leer(f"brecha_{dim}.csv")
if dim == "quintil":
    b["etq"] = ["Q1 (" + ("más pobre" if lang == "es" else "poorest") + ")", "Q2", "Q3", "Q4",
                "Q5 (" + ("más rico" if lang == "es" else "richest") + ")"]
elif dim == "anio_estudio":
    b["etq"] = [f"{int(g)}" + ("+" if g == 5 else "") for g in b.grupo]
else:
    b["etq"] = [tr(str(g)) for g in b.grupo]
fig = go.Figure(go.Bar(x=b.etq, y=b.tasa, marker_color=ACCENT, text=[f"{v:.1%}" for v in b.tasa], textposition="inside",
                       insidetextanchor="start", textfont=dict(color="white"),
                       error_y=dict(type="data", symmetric=False, array=b.ic_alto - b.tasa, arrayminus=b.tasa - b.ic_bajo,
                                    color=MUTED, thickness=1.2), customdata=b[["n", "casos"]],
                       hovertemplate="%{x}: %{y:.1%}<br>n=%{customdata[0]}, casos=%{customdata[1]}<extra></extra>"))
layout(fig, yfmt=".0%").update_yaxes(range=[0, max(0.11, b.ic_alto.max() * 1.15)])
st.plotly_chart(fig, width="stretch")
st.markdown(t["f2"])

st.subheader(t["h3"])
st.caption(t["h3d"])
r = leer("razones.csv")
fig = go.Figure(go.Bar(y=[tr(x) for x in r.razon], x=r.porcentaje, orientation="h", text=[f"{v:.0%}" for v in r.porcentaje],
                       textposition="outside", marker_color=[ACCENT if i < 2 else GREY for i in range(len(r))]))
layout(fig, h=300, xfmt=".0%").update_yaxes(autorange="reversed").update_xaxes(range=[0, 0.62])
st.plotly_chart(fig, width="stretch")
st.markdown(t["f3"])

st.subheader(t["h4"])
st.caption(t["h4d"])
m = leer("modelo.csv")
m["etq"] = [EN_OR.get(e, e) if lang == "en" else e for e in m.etiqueta]
col = [WARN if lo > 1 else ACCENT if hi < 1 else GREY for lo, hi in zip(m.ic_bajo, m.ic_alto)]
fig = go.Figure(go.Scatter(x=m.odds_ratio, y=m.etq, mode="markers", marker=dict(color=col, size=10),
                           error_x=dict(type="data", symmetric=False, array=m.ic_alto - m.odds_ratio,
                                        arrayminus=m.odds_ratio - m.ic_bajo, color=MUTED, thickness=1.2),
                           hovertemplate="%{y}: %{x:.2f}<extra></extra>"))
fig.add_vline(x=1, line=dict(color=INK, width=1, dash="dot"))
layout(fig, h=470).update_xaxes(type="log", tickvals=[0.1, 0.25, 0.5, 1, 2, 4]).update_yaxes(autorange="reversed")
st.plotly_chart(fig, width="stretch")
st.markdown(t["f4"])

st.subheader(t["h5"])
st.caption(t["h5d"])
c1, c2 = st.columns(2)
c1.metric(t["auc"], f"{val['auc']:.2f}")
c2.metric(t["cap"], f"{val['captura_top20']:.0%}")
st.markdown(t["f5"].format(auc=val["auc"], cap=val["captura_top20"]))

st.subheader(t["h6"])
for q in t["q"]:
    st.markdown("- " + q.format(t25=u25.tasa, s25=u25.tasa_incl_vacaciones))
st.caption(t["foot"])
