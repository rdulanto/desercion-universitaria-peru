"""Arma el manuscrito completo para JCSR a partir de los dos borradores y de referencias.md.

Salida en docs/articulo/jcsr/:
- manuscript_anonymized.md: cuerpo sin datos del autor (para revisión ciega), con referencias APA 7.
- title_page.md: página de título con autor, afiliación, ORCID y declaraciones (para completar por Ricardo).

No cambia ningún número: el texto de métodos y resultados sale de manuscript_methods_results.md,
que a su vez genera src/manuscrito.py desde los archivos de resultados.
Uso: python src/ensamblar_jcsr.py
"""
from __future__ import annotations

import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs" / "articulo"
SALIDA = DOCS / "jcsr"

TITULO = ("Who leaves university in Peru? Private–public dropout gaps and the limits of survey-based "
          "early warning, 2019–2025")

DATOS_INEI = ("Instituto Nacional de Estadística e Informática. (2019–2025). *Encuesta Nacional de Hogares "
              "(ENAHO)* [Data set]. https://proyectos.inei.gob.pe/microdatos/")


def seccion(texto: str, inicio: str, fin: str | None = None) -> str:
    i = texto.index(inicio)
    j = texto.index(fin, i) if fin else len(texto)
    return texto[i:j].strip()


def referencias_apa(refs_md: str) -> list[str]:
    lineas = [l[2:].strip() for l in refs_md.splitlines() if l.startswith("- ") and re.search(r"\(\d{4}\)", l)]
    lineas.append(DATOS_INEI)
    # APA 7: el volumen va en cursiva, el número entre paréntesis no.
    lineas = [re.sub(r"\*, (\d+)(\(|,)", r"*, *\1*\2", l) for l in lineas]
    return sorted(set(lineas), key=lambda s: s.lower())


def palabras(texto: str) -> int:
    return len(re.findall(r"\b\w+\b", re.sub(r"[#*`|]", " ", texto)))


# Sage AI policy (read 2026-12-30): disclosure on the title page AND in the main manuscript. Approved by Ricardo 2026-12-29.
DECLARACION_IA = (
    "The author used Claude (Anthropic) to support the literature search, write and check the analysis code, "
    "draft a first version of some sections, and translate the author's Spanish text into English. "
    "The author defined the research questions and analytical decisions, interpreted the results, and rewrote the text. "
    "The author verified the output by re-running the code on the ENAHO microdata, checking every number against the result files, "
    "and confirming every reference by its DOI, and takes full responsibility for the accuracy, originality, and integrity of the work."
)

def main() -> None:
    mr = (DOCS / "manuscript_methods_results.md").read_text(encoding="utf-8")
    idd = (DOCS / "manuscript_intro_discussion.md").read_text(encoding="utf-8")
    refs = (DOCS / "referencias.md").read_text(encoding="utf-8")

    resumen = seccion(mr, "## Abstract", "## 2. Data")
    resumen = re.sub(r"## Abstract \(\d+ words\)", "## Abstract", resumen)
    intro = seccion(idd, "## 1. Introduction", "## 4. Discussion")
    metodos = seccion(mr, "## 2. Data", "## Figures and tables")
    discusion = seccion(idd, "## 4. Discussion", "## Declarations")
    figuras = seccion(mr, "## Figures and tables", "## Placeholders")

    cuerpo = "\n\n".join([intro, metodos, discusion])
    lista = "\n\n".join(referencias_apa(refs))

    SALIDA.mkdir(parents=True, exist_ok=True)
    metodos_ia = (
        "### 2.8 Use of AI tools\n\n"
        "The analysis code was written with the assistance of a generative AI tool (see the AI-use disclosure). "
        "I ran and checked all code, and every number in the text was taken from the result files in the replication package.\n\n"
    )
    cuerpo = cuerpo.replace("## 3. Results", metodos_ia + "## 3. Results", 1)
    cuerpo += f"\n\n## AI-use disclosure\n\n{DECLARACION_IA}"
    manuscrito = (
        f"# {TITULO}\n\n"
        "*Anonymized manuscript for peer review: no author names, affiliations or acknowledgements. "
        "Repository links that identify the author are replaced by [link removed for review].*\n\n"
        f"{resumen}\n\n{cuerpo}\n\n## References\n\n{lista}\n\n{figuras}\n"
    )
    manuscrito = re.sub(r"https://github\.com/rdulanto/\S+", "[link removed for review]", manuscrito)
    (SALIDA / "manuscript_anonymized.md").write_text(manuscrito, encoding="utf-8")

    portada = (
        f"# Title page\n\n**Title:** {TITULO}\n\n"
        "**Author:** Ricardo Martín Dulanto Ramírez\n\n"
        "**Affiliation:** [Ricardo: institution to list, e.g. Universidad Peruana de Ciencias Aplicadas, Lima, Peru]\n\n"
        "**ORCID:** https://orcid.org/0000-0002-9943-9974\n\n"
        "**Corresponding author:** Ricardo Martín Dulanto Ramírez, [email to use for the journal]\n\n"
        "## Declarations\n\n"
        "- **Funding:** [The author received no financial support for the research, authorship, and/or publication of this article.]\n"
        "- **Declaration of conflicting interests:** [The author declares no potential conflicts of interest with respect to the research, authorship, and/or publication of this article.]\n"
        "- **Ethics:** ENAHO microdata are public and anonymized; no ethics approval was required. [Ricardo: confirm wording]\n"
        "- **Data availability:** ENAHO microdata are public at INEI. Code and result files: https://github.com/rdulanto/desercion-universitaria-peru\n"
        f"- **AI-use disclosure:** {DECLARACION_IA}\n"
    )
    (SALIDA / "title_page.md").write_text(portada, encoding="utf-8")

    n_cuerpo = palabras(cuerpo)
    n_total = palabras(manuscrito)
    pendientes = len(re.findall(r"\[Ricardo", manuscrito))
    print(f"Palabras del cuerpo: {n_cuerpo}; con resumen y referencias: {n_total}; marcas [Ricardo] pendientes: {pendientes}")


if __name__ == "__main__":
    main()
