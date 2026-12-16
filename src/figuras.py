"""Figuras y tabla de resultados del artículo 1 (en inglés, como el manuscrito).

Se ejecuta después de src/sensibilidad.py:  python src/figuras.py
Escribe docs/articulo/figuras/fig1..fig4 (PNG 300 dpi y PDF) y docs/articulo/resultados.md.
Todos los números salen de data/resultados/.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "data" / "resultados"
ART = RES / "articulo"
FIG = RAIZ / "docs" / "articulo" / "figuras"

AZUL, NARANJA, AQUA, GRIS, TEXTO, TEXTO2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"
MODELOS = {"logistica": ("Logistic regression", AZUL), "boosting": ("Gradient boosting", NARANJA),
           "reglas": ("Simple rule score", AQUA)}
BLOQUES_EN = {"economico": "Economic (quintile)", "trabajo": "Works (survey week)", "demografico": "Demographic",
              "academico": "Academic (year of study)", "geografico": "Geographic", "institucional": "Institutional",
              "explicada_total": "Explained (total)", "no_explicada": "Unexplained", "brecha": "Total gap"}
GRUPOS_EN = {"Privada": "Private", "Pública": "Public", "Hombre": "Men", "Mujer": "Women", "Selva": "Amazon",
             "Sierra": "Highlands", "Costa": "Coast", "Lima Metropolitana": "Metropolitan Lima"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRIS, "axes.labelcolor": TEXTO,
                     "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False})


def _guardar(fig, nombre: str):
    FIG.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{nombre}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig1():
    s = pd.read_csv(RES / "serie_anual.csv")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.fill_between(s["anio"], s["ic_bajo"] * 100, s["ic_alto"] * 100, color=AZUL, alpha=0.18, lw=0,
                    label="90% CI (cluster bootstrap)")
    ax.plot(s["anio"], s["tasa"] * 100, color=AZUL, lw=2, marker="o", ms=5, label="Annual interruption rate")
    ax.plot(s["anio"], s["tasa_incl_vacaciones"] * 100, color=GRIS, lw=1.2, ls="--",
            label='Upper bound ("on vacation" counted)')
    for _, r in s.iterrows():
        ax.annotate(f"{r.tasa * 100:.1f}", (r.anio, r.tasa * 100), textcoords="offset points", xytext=(10, -12),
                    ha="center", fontsize=8, color=TEXTO)
    ax.set_ylabel("Students who interrupt (%)")
    ax.set_xticks(s["anio"])
    ax.set_ylim(0, None)
    ax.legend(loc="upper right", fontsize=8)
    _guardar(fig, "fig1_serie_anual")


def fig2():
    f = pd.read_csv(ART / "fairlie_ic.csv")
    f = f[f["escenario"] == "principal"].set_index("componente")
    orden = ["brecha", "explicada_total", "economico", "trabajo", "demografico", "academico", "geografico",
             "no_explicada"]
    f = f.loc[orden]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    y = range(len(f))[::-1]
    col = [AZUL if v >= 0 else NARANJA for v in f["aporte"]]
    ax.barh(list(y), f["aporte"] * 100, color=col, height=0.6)
    ax.errorbar(f["aporte"] * 100, list(y), xerr=[(f["aporte"] - f["ic_bajo"]) * 100, (f["ic_alto"] - f["aporte"]) * 100],
                fmt="none", ecolor=TEXTO2, elinewidth=1, capsize=2)
    ax.set_yticks(list(y), [BLOQUES_EN[c] for c in f.index])
    ax.axvline(0, color=TEXTO2, lw=0.8)
    for yi, v, lo, hi in zip(y, f["aporte"], f["ic_bajo"], f["ic_alto"]):
        derecha = v >= 0
        ax.annotate(f"{v * 100:+.1f}", ((hi if derecha else lo) * 100, yi), textcoords="offset points",
                    xytext=(4 if derecha else -4, -3), ha="left" if derecha else "right", fontsize=8, color=TEXTO)
    ax.set_xlim(-2, 4.5)
    ax.set_xlabel("Contribution to the private–public gap (percentage points), 2022–2025")
    _guardar(fig, "fig2_fairlie")


def fig3():
    todo = pd.read_csv(ART / "sensibilidad_alerta.csv")
    v = todo[todo["escenario"] == "sin_trabaja"]  # cifra principal (decisión de Ricardo, 12/12/2026)
    cota = todo[(todo["escenario"] == "principal") & (todo["modelo"] == "logistica")]
    anios = sorted(v["anio_prueba"].unique())
    fig, axs = plt.subplots(1, len(anios), figsize=(7.5, 2.9), sharey=True)
    for ax, t in zip(axs, anios):
        d = v[v["anio_prueba"] == t]
        for m, (et, c) in MODELOS.items():
            r = d[d["modelo"] == m].iloc[0]
            ys = [r.captura_top10 * 100, r.captura_top20 * 100, r.captura_top30 * 100]
            ax.plot([10, 20, 30], ys, color=c, lw=2, marker="o", ms=5, label=et)
        c = cota[cota["anio_prueba"] == t].iloc[0]
        ax.plot([10, 20, 30], [c.captura_top10 * 100, c.captura_top20 * 100, c.captura_top30 * 100], color=GRIS,
                lw=1.2, ls="--", label="Logistic + 'works' (upper bound)")
        ax.plot([10, 30], [10, 30], color=GRIS, lw=1, ls=":", label="Random targeting")
        ax.set_title(f"Test year {t}", fontsize=9, color=TEXTO)
        ax.set_xticks([10, 20, 30], ["10%", "20%", "30%"])
        ax.set_xlabel("Share of students flagged")
    axs[0].set_ylabel("Dropouts captured (%)")
    axs[0].set_ylim(0, 80)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.15))
    _guardar(fig, "fig3_captura")


def fig4():
    g = pd.read_csv(ART / "sensibilidad_brechas.csv")
    g = g[(g["modelo"] == "logistica") & (g["escenario"] == "sin_trabaja")].groupby(["variable", "grupo"], as_index=False)[["tasa_base", "fnr"]].mean()
    a = pd.read_csv(ART / "atribucion_bloques.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 3.6), gridspec_kw={"width_ratios": [1.2, 1]})
    filas = []
    for var in ("gestion", "sexo", "region", "quintil"):
        d = g[g["variable"] == var].sort_values("tasa_base")
        for _, r in d.iterrows():
            et = GRUPOS_EN.get(r.grupo, f"Quintile {r.grupo}" if var == "quintil" else r.grupo)
            filas.append((et, r.fnr * 100, r.tasa_base * 100))
    y = list(range(len(filas)))[::-1]
    ax1.barh(y, [f[1] for f in filas], color=AZUL, height=0.6)
    ax1.set_yticks(y, [f"{f[0]} (base {f[2]:.1f}%)" for f in filas], fontsize=7.5)
    ax1.set_xlabel("Missed dropouts at 20% capacity (FNR, %)")
    ax1.set_xlim(0, 100)
    for yi, f in zip(y, filas):
        ax1.annotate(f"{f[1]:.0f}", (f[1], yi), textcoords="offset points", xytext=(3, -3), fontsize=7, color=TEXTO)
    ax1.set_title("a. Missed dropouts (no 'works', 2023–25)", fontsize=9, loc="left", color=TEXTO)
    p = a.pivot(index="bloque", columns="escenario", values="participacion").fillna(0)
    p = p.sort_values("principal")
    yy = range(len(p))
    ax2.barh([i + 0.2 for i in yy], p["principal"] * 100, height=0.38, color=AZUL, label="With 'works'")
    ax2.barh([i - 0.2 for i in yy], p["sin_trabaja"] * 100, height=0.38, color=NARANJA, label="Without 'works'")
    ax2.set_yticks(list(yy), [BLOQUES_EN[b] for b in p.index], fontsize=7.5)
    ax2.set_xlabel("Share of mean |SHAP| (%), test year 2025")
    ax2.legend(loc="lower right", fontsize=7)
    ax2.set_title("b. What drives the risk score", fontsize=9, loc="left", color=TEXTO)
    fig.tight_layout()
    _guardar(fig, "fig4_equidad_mecanismo")


def tabla() -> str:
    s = pd.read_csv(RES / "serie_anual.csv")
    f = pd.read_csv(ART / "fairlie_ic.csv")
    sf = pd.read_csv(ART / "sensibilidad_fairlie.csv")
    sa = pd.read_csv(ART / "sensibilidad_alerta.csv")
    ai = pd.read_csv(ART / "alerta_ic.csv")
    pct = lambda x: f"{x * 100:.1f}"  # noqa: E731
    lin = ["# Results tables (generated by src/figuras.py; do not edit by hand)", "",
           "## Table 1. Annual interruption rate (RQ1)", "",
           "| Year | n | Cases | Rate % | 90% CI | Upper bound % |", "|---|---|---|---|---|---|"]
    lin += [f"| {r.anio} | {r.n} | {r.casos} | {pct(r.tasa)} | {pct(r.ic_bajo)}–{pct(r.ic_alto)} | "
            f"{pct(r.tasa_incl_vacaciones)} |" for r in s.itertuples()]
    lin += ["", "## Table 2. Fairlie decomposition of the private–public gap, 2022–2025 (RQ2)", "",
            "| Component | With 'works' (pp) | 90% CI | % of gap | Without 'works' (pp) | 90% CI | % of gap |",
            "|---|---|---|---|---|---|---|"]
    p, s2 = f[f.escenario == "principal"].set_index("componente"), f[f.escenario == "sin_trabaja"].set_index("componente")
    for c in ["brecha", "explicada_total", "economico", "trabajo", "demografico", "academico", "geografico", "no_explicada"]:
        a = p.loc[c]
        izq = f"{pct(a.aporte)} | {pct(a.ic_bajo)} to {pct(a.ic_alto)} | {a.aporte_pct_brecha * 100:.0f}"
        if c in s2.index:
            b = s2.loc[c]
            der = f"{pct(b.aporte)} | {pct(b.ic_bajo)} to {pct(b.ic_alto)} | {b.aporte_pct_brecha * 100:.0f}"
        else:
            der = "— | — | —"
        lin.append(f"| {BLOQUES_EN[c]} | {izq} | {der} |")
    lin += ["", "## Table 3. Temporal validation of the early-warning alert (RQ3)", "",
            "| Test year | Model | Scenario | PR-AUC [90% CI] | Captured at 20% [90% CI] |", "|---|---|---|---|---|"]
    for r in ai.itertuples():
        lin.append(f"| {r.anio_prueba} | {MODELOS[r.modelo][0]} | {r.escenario} | {r.pr_auc:.3f} "
                   f"[{r.pr_auc_ic_bajo:.3f}–{r.pr_auc_ic_alto:.3f}] | {pct(r.captura_top20)} "
                   f"[{pct(r.captura_top20_ic_bajo)}–{pct(r.captura_top20_ic_alto)}] |")
    lin += ["", "## Table 4. Sensitivity checks", "",
            "| Scenario | n | Cases | Unexplained % of gap | Logistic AUC (mean 2023–25) | Logistic capture at 20% (mean) |",
            "|---|---|---|---|---|---|"]
    for esc, d in sf.groupby("escenario", sort=False):
        ne = d.set_index("componente").loc["no_explicada", "aporte_pct_brecha"]
        m = sa[(sa.escenario == esc) & (sa.modelo == "logistica")]
        lin.append(f"| {esc} | {d.n.iloc[0]} | {d.casos.iloc[0]} | {ne * 100:.0f} | {m.auc.mean():.3f} | "
                   f"{pct(m.captura_top20.mean())} |")
    lin += ["", "Note: the model is unweighted, so the alert metrics do not change in the scenario without the "
            "expansion factor; only the rates and the decomposition do."]
    return "\n".join(lin) + "\n"


if __name__ == "__main__":
    fig1(), fig2(), fig3(), fig4()
    (RAIZ / "docs" / "articulo" / "resultados.md").write_text(tabla())
    print("figuras y tabla listas en", FIG)
