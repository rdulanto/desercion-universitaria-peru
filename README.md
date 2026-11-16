# ¿Quién deja la universidad en el Perú y por qué?

*[English below](#english)*

Análisis y dashboard de la **interrupción anual de estudios universitarios** en el Perú entre 2019 y 2025, con los microdatos públicos de la Encuesta Nacional de Hogares (ENAHO) del INEI.

![Dashboard](docs/dashboard.png)

## Las preguntas de negocio

Para una universidad, cada estudiante que se va es ingreso perdido y un indicador de calidad que mira el regulador. Para quien financia crédito educativo, es riesgo de impago. Las preguntas:

1. ¿Cuántos universitarios interrumpen sus estudios cada año, y cómo cambió después de la pandemia?
2. ¿En qué grupos es más alta la interrupción?
3. ¿Por qué lo dejan?
4. La brecha entre universidades privadas y públicas, ¿es solo un tema de ingresos del hogar?
5. ¿Se puede anticipar quién lo dejará?

## Hallazgos

| | |
|---|---|
| Interrupción anual 2025 | **4.1%** (intervalo de 90%: 3.1%-5.1%) |
| Pico de la pandemia (2020) | 16.7% |
| Privada vs. pública (2022-2025) | **4.9% vs. 2.1%** |
| Quintil más pobre vs. más rico (2022-2025) | 6.2% vs. 2.9% |
| Hombres vs. mujeres (2022-2025) | 5.0% vs. 3.1% |
| Razón principal | problemas económicos 52%, está trabajando 24% |

1. **Después de la pandemia la interrupción se estabilizó en torno a 4% al año**, por debajo del 5.7% de 2019.
2. **Tres de cada cuatro lo dejan por dinero** (problemas económicos o porque trabajan). La falta de interés es menos de 4%.
3. **La brecha de las privadas no se explica por el ingreso.** En una regresión logística con quintil de gasto, sexo, región, área, año de estudios y edad, estudiar en una privada multiplica por **2.5** las probabilidades (odds) de interrumpir (IC 95%: 1.9-3.3). Al separar ese efecto, el del ingreso se vuelve más fuerte: el quintil más rico tiene odds 78% menores que el más pobre. El primer año es el más crítico, y la Selva tiene más riesgo que Lima Metropolitana (odds ×1.7).
4. **Una encuesta de hogares no basta para alertas tempranas.** Entrenado con 2022-2024 y medido en 2025, el modelo logra un AUC de 0.72, pero el 20% de mayor riesgo solo concentra el 38% de los casos. Una universidad que quiera actuar a tiempo necesita sus propios datos: notas, pagos, asistencia y uso de plataformas.

## Decisiones de datos (el ángulo de gobierno de datos)

- **Universo:** personas de 17 a 35 años que el año anterior estuvieron matriculadas en una universidad y aún no terminan la carrera.
- **Se excluyen las entrevistas de enero a marzo:** en verano, "no estoy matriculado" suele significar vacaciones (en 2024, 312 de los 337 que respondieron "de vacaciones" fueron entrevistados de enero a marzo).
- **Qué cuenta como interrupción:** no estar matriculado este año, salvo por "terminó sus estudios" o "de vacaciones". Incluyendo "de vacaciones", la tasa 2025 sube de 4.1% a 4.5%; el resultado se publica junto a esa cota.
- **Formatos que cambian entre años:** el archivo 2025 del INEI usa punto y coma y coma decimal; los de 2019-2024 usan coma y punto, y el nombre de la columna AÑO viene con codificaciones distintas. La carga detecta el formato en lugar de suponerlo, y un test lo comprueba.
- **Incertidumbre explícita:** cerca de 2 400 universitarios y 80-140 casos por año. Las tasas usan el factor de expansión de la ENAHO y llevan intervalos por bootstrap de conglomerados; la regresión usa errores agrupados por conglomerado. Para comparar grupos se agrupa 2022-2025.
- **2020 es distinto:** fue una encuesta mayormente telefónica con menos casos (963). Se muestra, pero no se usa en el modelo.
- **Limitación:** la razón es la que declara el hogar, y el quintil se mide con el gasto del hogar en el mismo año en que el estudiante deja la universidad, así que es una asociación, no un efecto causal.

## Estructura

```
src/download.py   descarga la ENAHO (módulo 300 Educación y Sumaria) y arma la base
src/analysis.py   universo, tasas con intervalos, brechas, razones, regresión y validación
app/app.py        dashboard bilingüe (Streamlit + Plotly)
data/resultados/  tablas que usa el dashboard
tests/            pruebas de la definición, la ponderación y la lectura de formatos
```

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
streamlit run app/app.py          # usa las tablas de data/resultados/
python src/download.py            # opcional: descarga ~1.6 GB del INEI y rearma la base
python src/analysis.py            # recalcula data/resultados/
pip install -r requirements-dev.txt && pytest
```

No se usan claves ni datos personales identificables: la ENAHO es una encuesta pública y anonimizada por el INEI.

**Fuente:** INEI, Encuesta Nacional de Hogares sobre Condiciones de Vida y Pobreza, 2019-2025 ([microdatos](https://proyectos.inei.gob.pe/microdatos/)).

---

## English

**Who drops out of university in Peru, and why?** An analysis and dashboard of annual university dropout from 2019 to 2025, using INEI's public National Household Survey (ENAHO) microdata.

**Findings**

- Annual dropout settled at about **4%** after the pandemic (4.1% in 2025; 16.7% in 2020; 5.7% in 2019).
- Three in four leave over money: financial problems (52%) or work (24%).
- Private universities lose **4.9%** of students a year vs. **2.1%** at public ones. The gap is **not** explained by income: holding income quintile, sex, region, area, year of study and age constant, a private university multiplies the odds of dropping out by **2.5** (95% CI 1.9-3.3). Once separated, the income effect gets stronger (richest quintile: 78% lower odds than the poorest). First year is the most critical.
- Household-survey data is not enough for early warning: trained on 2022-2024 and tested on 2025, AUC is 0.72 but the riskiest 20% holds only 38% of cases. Universities need their own data (grades, payments, attendance, platform use).

**Data decisions:** students aged 17-35 enrolled at a university the previous year, degree unfinished; January-March interviews excluded (summer break); "on vacation" and "finished" not counted as dropout (upper bound reported); loader detects INEI's changing file formats (2025 uses semicolons and decimal commas); survey weights, cluster-bootstrap intervals and cluster-robust errors; 2020 (mostly phone survey) shown but not modeled; associations, not causal effects.

**Run:** `pip install -r requirements.txt && streamlit run app/app.py`.

## Licencia / License

MIT. Ricardo Dulanto.
