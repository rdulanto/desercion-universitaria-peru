# Draft: Introduction, Related work, Discussion, Limitations, Conclusion (Article 1)

*Draft of 16/12/2026 for Ricardo to rewrite in his own voice. Every number here also appears in
`manuscript_methods_results.md`, which is generated from the result files; every reference is in
`referencias.md`, verified by DOI. Phrases in [brackets] are for Ricardo to complete or decide.*

## 1. Introduction

Leaving university without a degree is costly for students, who lose tuition and time, for families that
finance them, and for institutions and regulators that answer for completion. A large literature, from
Tinto's (1975) integration model to recent reviews (Behr et al., 2020; Quincho Apumayta et al., 2024),
links dropout to academic, economic and institutional factors. Latin America combines a fast expansion of
enrolment, much of it in private institutions, with high non-completion (Ferreyra et al., 2017).

Peru is an informative case. [One or two sentences by Ricardo on the private-university expansion and the
SUNEDU licensing reform; add a verified source before submission.] Yet evidence on who leaves Peruvian
universities comes almost entirely from single-institution studies (Sánchez-Hernández et al., 2017;
Sánchez Bardales et al., 2025) or from specific programmes such as scholarship holders (Cavagnoud & Ames,
2024). A search of the citation graph found nine or more machine-learning dropout models built on data from
one Peruvian university between 2020 and 2025, and none that measures university interruption with a
nationally representative sample. Without such a sample, two policy questions cannot be answered: whether
the higher dropout of private universities reflects who they enrol, and whether national survey data are
enough to target support before students leave.

We use seven rounds of the National Household Survey (ENAHO, 2019–2025) to answer three questions:

- **RQ1.** How often do Peruvian university students interrupt their studies each year, and how did this
  change after the pandemic?
- **RQ2.** How much of the gap between private and public universities is explained by the socioeconomic and
  demographic composition of their students?
- **RQ3.** Can a household survey sustain a useful early-warning alert, and how are its errors distributed
  across groups?

The results contradict the most intuitive explanation of the private–public gap. Private universities lose
more than twice as many students as public ones (4.9% against 2.1% a year in 2022–2025), but their students
come from richer households, so composition predicts a *smaller* gap, not a larger one; 107% of the gap is
unexplained. And while a survey-based model captures 43–48% of interruptions when it flags one student
in five, it misses most of those who leave public universities. [Ricardo: one sentence on what this means
for SUNEDU, MINEDU or university welfare offices.]

## 1.1 Related work

**Determinants.** Reviews agree that economic hardship, academic preparation, the first year and
institutional characteristics matter most (Behr et al., 2020; Quincho Apumayta et al., 2024). In Peru,
case studies report economic, academic and vocational factors at single universities (Sánchez-Hernández
et al., 2017; Escalante López et al., 2023; Sánchez Bardales et al., 2025). Elsewhere in the region,
administrative data show strong socioeconomic gradients in dropout and transfer in Chile (Valenzuela &
Kuzmanic, 2023) and regional and institutional differences in Colombia (Barbosa Camargo et al., 2021).
None of these decomposes a private–public gap with national data.

**Prediction.** Machine-learning models of dropout are now common (Kemper et al., 2020; Quimiz-Moreira et
al., 2025), and national administrative records can support them (von Hippel & Hofflinger, 2021). Most are
evaluated with random splits and ROC AUC, which overstate performance when the outcome is rare (Saito &
Rehmsmeier, 2015) and say nothing about the capacity of the office that must act on the alerts.

**Fairness.** Predictive student models can perform unequally across groups (Gardner et al., 2019; Baker &
Hawn, 2022). We extend slicing analysis to a capacity rule and report signed gaps oriented by base rate,
which shows *which* groups lose out rather than only that some do.

## 4. Discussion

**The gap is institutional, not compositional.** If private universities simply enrolled poorer, younger
or more often working students, a decomposition would assign most of the gap to those characteristics. It
does the opposite: the economic block works against the gap, and what remains is larger than the gap
itself. Interruption is therefore associated with something about attending a private university, such as
cost and how it is financed, the programmes offered or the quality of the institution, that ENAHO does not
observe. This is consistent with the regional evidence that institutional differences shape dropout beyond
student background (Barbosa Camargo et al., 2021; Valenzuela & Kuzmanic, 2023). [Ricardo: link to tuition
financing and to the licensing reform, with sources.] Two cautions apply: the decomposition is
associational, and employment, measured after the decision, explains little of the gap in either
specification.

**What a national survey can and cannot do for early warning.** A model trained on earlier years captures
43–48% of the interruptions of the following year when it can flag one student in five, clearly better
than a simple rule and than random targeting, and gradient boosting adds nothing over a logistic regression.
That is useful for planning (for example, sizing a national support programme) but weak for individual
targeting. The equity analysis shows why: a capacity rule concentrates alerts where base rates are high
(private universities, men, the poorest quintile, the Amazon), so most students who leave from lower-risk
groups, such as public universities, women and the highlands, are never flagged. An institution that wants
to act early needs its own records: grades, payments, attendance and platform use.

**The *works* variable.** Including employment raises the share of interruptions captured, but employment is
observed in the survey week, after the decision. Treating that model as the main result would overstate what
an early alert can achieve. We report it only as an upper bound; we recommend the same practice for any study
that uses cross-sectional surveys to "predict" an outcome that has already happened.

## 5. Limitations

The design is cross-sectional, so relationships are associations, not causal effects. Prior-year enrolment
is reported by the household, and expenditure quintile and employment are measured in the same year as the
interruption. Annual case counts are small, so group comparisons pool 2022–2025. ENAHO does not identify the
university, so the effects of licensing and of individual institutions cannot be separated. 2020 was a
mostly telephone survey and is excluded from the models. The alert metrics use unweighted sample rates.

## 6. Conclusion

With nationally representative data, university interruption in Peru stabilised at about 4% a year after
the pandemic. Private universities lose students at more than twice the public rate, and the difference is
not explained by who they enrol. A household survey supports only a coarse early warning that misses most
students who leave public universities. Policies that focus on student characteristics alone are unlikely to
close the private–public gap; [Ricardo: closing sentence on institutional data and accountability].

## Declarations (placeholders)

[Funding] · [Competing interests: none] · [Data availability: ENAHO microdata are public at INEI; code and
result files at the GitHub repository] · [Declaration of generative AI use: per the journal's policy,
stating that Claude (Anthropic) assisted with the literature search, code and first draft, and that the
author reviewed, rewrote and takes full responsibility for the content.]
