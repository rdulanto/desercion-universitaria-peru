# Artículo 1 · Hallazgos con los datos reales (etapa 3)

Corrida del 12/12/2026 con la ENAHO 2019–2025. Todos los números salen de `data/resultados/` y las tablas completas están en `resultados.md`. Borrador para revisión de Ricardo.

## RQ1. Cuánto interrumpen

La tasa anual bajó de 5.7% en 2019 a 4.1% en 2025 (intervalo de 90%: 3.1%–5.1%), después del pico de 16.7% en 2020. Desde 2022 se mueve entre 3.3% y 4.8%.

## RQ2. La brecha privada–pública no es de composición

- Brecha 2022–2025: 2.8 puntos (privadas 4.9%, públicas 2.1%; intervalo de 90% de la brecha: 2.0–3.6).
- La composición de los alumnos **no la explica**: la parte explicada es −0.2 puntos (−0.6 a 0.2). Los alumnos de privadas son de hogares más ricos, y eso debería *bajar* su deserción (−0.8 puntos por el quintil). La brecha no explicada es 3.0 puntos (107% de la brecha).
- Sin la variable "trabaja", la conclusión se mantiene y se refuerza: no explicada 3.4 puntos (121%).
- "Trabaja" aporta 0.3 puntos (12%), y lo demográfico 0.4 (14%).
- En los cinco escenarios de sensibilidad la parte no explicada va de 107% a 146% de la brecha.

**Lectura para el artículo:** algo propio de la universidad privada (costo, financiamiento, oferta, calidad) y no el perfil del alumno está detrás de la brecha. La ENAHO no identifica la universidad, así que el artículo no puede decir qué es; debe decirse como límite.

## RQ3. La alerta con encuesta de hogares

- Regresión logística, marcando al 20% de mayor riesgo: captura 54%–55% de los casos en 2023, 2024 y 2025 (en 2025, intervalo de 90%: 45%–63%). PR-AUC 0.095–0.142, frente a una tasa base de 3%–4%.
- El boosting no supera a la logística. Un puntaje de reglas simple captura 31%–35%.
- **Sin "trabaja"** la captura cae a 43%–48%. Como "trabaja" se mide después del abandono, la cifra honesta para una alerta *anticipada* es la de sin "trabaja".
- **A quién deja pasar** (falsos negativos al 20%, modelo principal sin "trabaja", promedio 2023–2025): públicas 73% frente a privadas 49%; mujeres 64% frente a hombres 48%; Sierra 63% frente a Selva 38%; quintil 5 63% frente a quintil 1 23%. (Con "trabaja": 62% frente a 41% en públicas y privadas.) La alerta se concentra en los grupos de mayor tasa base y deja sin ver a quienes abandonan desde grupos de menor riesgo.
- Atribución por bloque (2025): con "trabaja", es el bloque que más pesa (23%); sin él, pesan parecido lo demográfico (25%), lo institucional (24%) y lo económico (22%).

## Decisiones que necesita Ricardo

1. **Cifra principal de RQ3 (decidido por Ricardo el 12/12/2026):** se reporta como principal el modelo **sin "trabaja"** (alerta realmente anticipada), y el modelo con "trabaja" como cota superior.
2. La tasa base en las métricas de la alerta es sin ponderar (el modelo no usa el factor de expansión); las tasas de RQ1 y RQ2 sí están ponderadas. Se aclarará en Métodos.

## Etapa 4 (16/12/2026)

Borrador en inglés de Métodos y Resultados en `manuscript_methods_results.md`, generado por `src/manuscrito.py` a partir de los archivos de resultados. Revistas candidatas en `revistas.md`.

## Siguiente etapa

Etapa 4 del skill: redactar Métodos y Resultados en inglés con estas tablas y figuras, y elegir 3 revistas Q2 candidatas.
