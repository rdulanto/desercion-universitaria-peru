# Artículo 1 · Diseño del estudio (etapa 2)

Estado: borrador para revisión de Ricardo, 12/12/2026. El manuscrito se escribirá en inglés para una revista Scopus Q2.

## Título de trabajo

*Who leaves university in Peru? Private–public dropout gaps and the limits of survey-based early warning, 2019–2025*

## Vacío que cubre

En el Perú, los estudios de deserción universitaria usan datos de **una sola universidad** (más de 9 modelos de ML publicados entre 2020 y 2025) o encuestas propias de intención de abandono. No encontramos ninguno que mida la deserción universitaria con una **muestra nacional representativa** (ENAHO), ni que descomponga la brecha entre universidades privadas y públicas. Búsqueda en OpenAlex del 12/12/2026; detalle en `referencias.md`.

## Preguntas de investigación

- **RQ1.** ¿Cuánto interrumpen sus estudios los universitarios peruanos cada año entre 2019 y 2025, y cómo cambió después de la pandemia?
- **RQ2.** ¿Qué parte de la brecha de deserción entre universidades privadas (4.9%) y públicas (2.1%) se explica por la composición socioeconómica y demográfica de sus estudiantes?
- **RQ3.** ¿Puede una encuesta de hogares sostener una alerta temprana útil, y cómo se reparten sus errores entre grupos (región, quintil, sexo, tipo de universidad)?

## Datos

- ENAHO 2019–2025, módulo 300 (Educación) y Sumaria. Universo ya definido en `src/analysis.py`: 17–35 años, matriculados en una universidad el año anterior, carrera sin terminar, entrevistas de abril a diciembre.
- Tamaño: 2,300–2,800 universitarios y 80–145 casos por año (2020: 963 y 119). Agrupado 2022–2025: 9,800 universitarios y 375 casos (278 en privadas, 97 en públicas). Cada subgrupo de región, quintil y sexo tiene 34 casos o más.
- **Variables por agregar** (a confirmar en los módulos de la ENAHO): si el estudiante trabaja (módulo 500), lengua materna, educación del jefe de hogar, tamaño del hogar y área de la carrera. Sin el trabajo del estudiante, RQ2 queda corta, porque "está trabajando" es la segunda razón declarada (24%).

## Métodos

| Pregunta | Método | Detalle |
| --- | --- | --- |
| RQ1 | Tasas ponderadas por año | Factor de expansión de la ENAHO e intervalos por bootstrap de conglomerados (ya implementado) |
| RQ2 | Regresión logística ponderada + descomposición de Fairlie | Errores agrupados por conglomerado; la descomposición separa la brecha explicada (composición) de la no explicada |
| RQ3 | Validación temporal con 3 familias de modelos | Regresión logística, LightGBM y un modelo de reglas simple; entrenar con años anteriores y probar con el siguiente (2023, 2024 y 2025) |

### Decisiones de evaluación (RQ3)

- **Métrica principal:** PR-AUC, por el desbalance (≈4% de casos). Se reportan también AUC, calibración (Brier) e intervalos por bootstrap.
- **Punto de operación por capacidad:** marcar al 10%, 20% y 30% de mayor riesgo, como haría una universidad con horas limitadas de tutoría. No se usa el umbral de 0.5.
- **Equidad:** tasa de marcados, falsos positivos y falsos negativos por grupo, con brechas **con signo** orientadas por la tasa base observada.
- **Mecanismo:** valores SHAP sumados por bloque de variables (económico, demográfico, académico, geográfico, institucional).

### Sensibilidad

1. Contar "de vacaciones" como interrupción (cota superior: la tasa de 2025 sube de 4.1% a 4.5%).
2. Excluir el primer año de estudios.
3. Incluir 2020 en el modelo.
4. Sin el factor de expansión.
5. Sin la variable "trabaja" (se mide después del abandono).

## Límites que el artículo declarará

Es un diseño transversal, así que las relaciones son asociaciones y no efectos causales. La matrícula del año anterior es recordada por el hogar. El quintil se mide en el mismo año del abandono. Hay pocos casos por año, por eso se agrupa 2022–2025. La ENAHO no identifica la universidad, así que no se puede separar el efecto del licenciamiento de SUNEDU.

## Figuras previstas

1. Serie anual 2019–2025 con intervalos (RQ1).
2. Descomposición de la brecha privada/pública: parte explicada por cada bloque y parte no explicada (RQ2).
3. Casos capturados según la capacidad de la alerta (10/20/30%), por modelo y año de prueba (RQ3).
4. Brechas con signo de falsos negativos por grupo, y la atribución SHAP por bloque (mecanismo).

## Decisiones de Ricardo (11/12/2026)

- [x] Aprueba las tres preguntas de investigación.
- [x] Se agrega si el estudiante trabaja (módulo 500, `OCU500`) y la lengua materna (`P300A`).
- [x] Autor único: Ricardo Dulanto.

**Cuidado con "trabaja":** la ENAHO lo mide en la semana de la entrevista, es decir, después de que el estudiante dejó o no la universidad. Puede ser consecuencia del abandono y no causa. Por eso entra en RQ2 como bloque separado y se reporta la descomposición con y sin él; en RQ3 se prueba el modelo sin esa variable como sensibilidad.

## Código

- `src/download.py`: ahora descarga también el módulo 500 y la lengua materna.
- `src/articulo.py`: descomposición de Fairlie (RQ2) y validación temporal con top-k y brechas con signo (RQ3).
- `tests/test_articulo.py`: pruebas con datos sintéticos (la descomposición atribuye la brecha al bloque correcto).
- `src/sensibilidad.py`: intervalos por bootstrap de conglomerados (Fairlie) y del año de prueba (alerta), seis escenarios de sensibilidad y atribución por bloque (SHAP lineal exacto).
- `src/figuras.py`: figuras 1–4 (`docs/articulo/figuras/`) y tablas (`docs/articulo/resultados.md`).
- Corrido con los datos reales el 12/12/2026; resumen en `hallazgos.md`.

Orden: `python src/download.py && python src/analysis.py && python src/articulo.py && cd src && python sensibilidad.py && cd .. && python src/figuras.py`.

Notas de datos: los códigos de lengua materna (P300A) se verificaron en los diccionarios del INEI 2019 y 2025 (1 quechua, 2 aimara, 3 otra nativa; 10–15 lenguas amazónicas desde 2020). `OCU500 = 1` es "ocupado". El modelo de reglas suma un punto por universidad privada, primer año, quintil 1–2 y hombre.

## Uso de IA

Claude (Anthropic) apoya en la búsqueda de literatura, el código y el borrador. Ricardo revisa cada resultado, reescribe el texto y es el único responsable. Esto se declarará en el manuscrito según la política de la revista.
