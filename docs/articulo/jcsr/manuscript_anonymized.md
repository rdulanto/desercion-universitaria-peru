# Who leaves university in Peru? Private–public dropout gaps and the limits of survey-based early warning, 2019–2025

*Anonymized manuscript for peer review: no author names, affiliations or acknowledgements. Repository links that identify the author are replaced by [link removed for review].*

## Abstract

Evidence on university dropout in Peru comes almost entirely from single institutions. Using seven rounds of the nationally representative household survey (ENAHO, 2019–2025), we estimate annual interruption, decompose the private–public gap and test a survey-based early warning. Interruption was 4.1% in 2025. Private-university students interrupt more often than public ones (4.9% vs. 2.1%), yet a Fairlie decomposition attributes none of the gap to student composition: richer households should lower private dropout, and the unexplained part equals 107% of the gap. Flagging 20% of students, a model trained on earlier years captures 43–48% of the next year's interruptions and misses 73% of those in public universities. National surveys can size support programmes, but timely targeting needs institutional data.

**Keywords:** university dropout; private universities; Fairlie decomposition; early warning; algorithmic fairness; Peru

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
15,871 students in 2019–2025; the 2022–2025 post-pandemic pool used for group comparisons has
9,802 students and 375 interruptions.

### 2.3 Covariates

Covariates are grouped into blocks: *economic* (national quintile of household per-capita expenditure, weighted
by persons), *works* (employed in the survey reference week, module 500), *demographic* (sex, age, Indigenous
mother tongue: Quechua, Aymara or an Amazonian language, codes verified in the INEI data dictionaries),
*academic* (year of study, 1 to 5 or more), *geographic* (natural region and urban/rural area) and
*institutional* (private or public university). In 2022–2025, 69% of students attended a
private university, 41% worked in the reference week and 5% had an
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

### 2.8 Use of AI tools

The analysis code was written with the assistance of a generative AI tool (see the AI-use disclosure). I ran and checked all code, and every number in the text was taken from the result files in the replication package.

## 3. Results

### 3.1 RQ1: interruption fell after the pandemic but did not disappear

The annual interruption rate was 5.7% in 2019 (90% CI 4.6–6.6),
peaked at 16.7% in 2020 and has stayed between 3.3% and
4.8% since 2022, ending at 4.1% in 2025 (90% CI
3.1–5.1; upper bound 4.5%) (Figure 1, Table 1).
Households attribute most interruptions to money: economic problems (52%)
and working (24%); lack of interest accounts for 3%.

### 3.2 RQ2: the private–public gap is not explained by who enrols

In 2022–2025, 4.9% of private-university students interrupted their studies, against
2.1% in public universities, a gap of 2.8 percentage points
(90% CI 2.0–3.6). Interruption falls with household
expenditure (6.2% in the poorest quintile, 2.9% in the richest) and is higher
for men (5.0%) than for women (3.1%). In a logit with
cluster-robust errors, attending a private university multiplies the odds of interruption by
2.5 (95% CI 1.9–3.3).

The decomposition (Figure 2, Table 2) shows that composition does not explain the gap. The explained part is
-0.2 points (90% CI -0.6 to
0.2): private-university students come from richer households, which by
itself should lower their interruption by 0.8 points. Employment
(0.3 points) and demographics (0.4) push the other way.
The unexplained part is 3.0 points, 107% of the gap.
Without the *works* block it rises to 3.4 points (121%).
Across the sensitivity analyses the unexplained share ranges from 107% to 146% of the gap (Table 4).

### 3.3 RQ3: a household survey supports only a weak early warning, and it misses the low-risk groups

Without the *works* block, the logistic model flagging 20% of students captures
48%, 46% and 43% of
interruptions in 2023, 2024 and 2025 (2025: 90% CI 35–52%),
with a PR-AUC of 0.082–0.124 against base rates of
3.3–4.3% and a ROC AUC of 0.73–0.75
(Figure 3, Table 3). Gradient boosting does not improve on it (capture 41–46%), and the
rule score captures 31–35%. Adding *works*, measured after the fact, raises capture to
54–55%; we treat that as an upper bound, not as attainable early warning.

The errors are not evenly spread (Figure 4a). At 20% capacity, averaged over the three test years, the model
misses 73% of interruptions in public universities against
49% in private ones, 64% among women
against 48% among men, 63% in the highlands
against 38% in the Amazon, and 63% in the
richest quintile against 23% in the poorest. A capacity rule concentrates flags on
high-base-rate groups, so students who leave from low-risk groups are largely invisible to it. Without *works*,
the risk score draws about equally on demographic (25% of mean absolute SHAP), institutional
(24%) and economic (22%) blocks; when *works* is included it becomes the
largest block (22%) (Figure 4b).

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

## AI-use disclosure

The author used Claude (Anthropic) to support the literature search, write and check the analysis code, draft a first version of some sections, and translate the author's Spanish text into English. The author defined the research questions and analytical decisions, interpreted the results, and rewrote the text. The author verified the output by re-running the code on the ENAHO microdata, checking every number against the result files, and confirming every reference by its DOI, and takes full responsibility for the accuracy, originality, and integrity of the work.

## References

Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education*, *32*(4), 1052–1092. https://doi.org/10.1007/s40593-021-00285-9

Barbosa Camargo, M. I., García Sánchez, A., & Ridao Carlini, M. L. (2021). Inequality and dropout in higher education in Colombia: A multilevel analysis of regional differences, institutions, and field of study. *Mathematics*, *9*(24), 3280. https://doi.org/10.3390/math9243280

Behr, A., Giese, M., Teguim Kamdjou, H. D., & Theune, K. (2020). Dropping out of university: A literature review. *Review of Education*, *8*(2), 614–652. https://doi.org/10.1002/rev3.3202

Cavagnoud, R., & Ames, P. (2024). Persistence, retention, and interruption in higher education among Peruvian scholarship students in a context of emergency remote learning. *Education Policy Analysis Archives*, 32. https://doi.org/10.14507/epaa.32.8476

Escalante López, J. I., Medina Valderrama, C. J., & Vásquez Muñoz, A. (2023). La deserción universitaria: un problema no resuelto en el Perú. *Hacedor - AIAPÆC*, *7*(1), 60–72. https://doi.org/10.26495/rch.v7i1.2421

Fairlie, R. W. (2005). An extension of the Blinder-Oaxaca decomposition technique to logit and probit models. *Journal of Economic and Social Measurement*, *30*(4), 305–316. https://doi.org/10.3233/JEM-2005-0259

Ferreyra, M. M., Avitabile, C., Botero Álvarez, J., Haimovich Paz, F., & Urzúa, S. (2017). *At a crossroads: Higher education in Latin America and the Caribbean*. World Bank. https://doi.org/10.1596/978-1-4648-1014-5

Gardner, J., Brooks, C., & Baker, R. (2019). Evaluating the fairness of predictive student models through slicing analysis. *Proceedings of LAK 2019*, 225–234. https://doi.org/10.1145/3303772.3303791

Instituto Nacional de Estadística e Informática. (2019–2025). *Encuesta Nacional de Hogares (ENAHO)* [Data set]. https://proyectos.inei.gob.pe/microdatos/

Kemper, L., Vorhoff, G., & Wigger, B. U. (2020). Predicting student dropout: A machine learning approach. *European Journal of Higher Education*, *10*(1), 28–47. https://doi.org/10.1080/21568235.2020.1718520

Lundberg, S., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. NeurIPS 2017. arXiv:1705.07874

Quimiz-Moreira, M. A., Delgadillo, R., Párraga Álava, J. A., Maculan, N. F., & Mauricio, D. (2025). Factors, prediction, explainability, and simulating university dropout through machine learning: A systematic review, 2012–2024. *Computation*, *13*(8), 198. https://doi.org/10.3390/computation13080198

Quincho Apumayta, R., Carrillo Cayllahua, J., Ccencho Pari, A., Inga Choque, V., Cárdenas Valverde, J. C., & Huamán Ataypoma, D. (2024). University dropout: A systematic review of the main determinant factors. *F1000Research*, *13*, 942. https://doi.org/10.12688/f1000research.154263.2

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE*, *10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432

Sánchez Bardales, E., Carrasco Rituay, A. M., Reina Marín, Y., Cruz Caro, O., Torres Fernández, M., & Chávez Santos, R. (2025). Determinants of academic desertion: A case study in a Peruvian university. *Power and Education*, *18*(2), 169–181. https://doi.org/10.1177/17577438241312617

Sánchez-Hernández, G., Barboza-Palomino, M., & Castilla Cabello, H. (2017). Análisis de la deserción y los factores asociados a la permanencia estudiantil en una universidad peruana. *Actualidades Pedagógicas*, (69), 169–191. https://doi.org/10.19052/ap.4075

Tinto, V. (1975). Dropout from higher education: A theoretical synthesis of recent research. *Review of Educational Research*, *45*(1), 89–125. https://doi.org/10.3102/00346543045001089

Valenzuela, J. P., & Kuzmanic, D. (2023). Dropouts and transfers: Socioeconomic segregation in entrance to and exit from the Chilean higher education. *Higher Education Research & Development*, *42*(8), 2048–2065. https://doi.org/10.1080/07294360.2023.2209510

von Hippel, P. T., & Hofflinger, Á. (2021). The data revolution comes to higher education: Identifying students at risk of dropout in Chile. *Journal of Higher Education Policy and Management*, *43*(1), 2–23. https://doi.org/10.1080/1360080X.2020.1739800

## Figures and tables

- Figure 1: `figuras/fig1_serie_anual.png`. Annual interruption rate, 2019–2025, with 90% intervals and upper bound.
- Figure 2: `figuras/fig2_fairlie.png`. Fairlie decomposition of the private–public gap, 2022–2025.
- Figure 3: `figuras/fig3_captura.png`. Share of dropouts captured by capacity, model and test year.
- Figure 4: `figuras/fig4_equidad_mecanismo.png`. (a) Missed dropouts by group; (b) attribution by block.
- Tables 1–4: `resultados.md`.
