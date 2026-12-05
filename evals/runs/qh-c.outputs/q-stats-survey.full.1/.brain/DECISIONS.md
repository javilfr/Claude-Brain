# Decisiones — análisis de la encuesta

- 2026-12-05 Id válido = entero positivo (espacios alrededor permitidos). "TOTAL", vacío, 0, negativos o decimales → fila inválida (`invalid_rows`).
- Duplicados: vale el `submitted_at` más reciente. Empate exacto → la fila más abajo en el fichero. Fecha ilegible → pierde frente a cualquier fecha válida.
- `duplicates_removed` = filas con id válido − clientes únicos. Las respuestas se cuentan después de deduplicar, así que la última respuesta manda aunque traiga satisfacción vacía.
- Edad, satisfacción y recommend: enteros estrictos tras quitar espacios ("4.0" no vale). Edad 18–99; fuera → `unknown`.
- Plan: minúsculas y sin espacios; vacío o cualquier otro valor (trial) → "otros": cuentan en `all`, por edad y NPS, no en la comparación.
- premium_vs_basic: t de Welch (varianzas distintas), IC95 con t de Student, p bilateral. Implementado sin scipy (solo biblioteca estándar) y verificado contra test de permutación (p ≈ 0,00015 en ambos) y valores de tabla. Mann-Whitney como comprobación en el informe.
- NPS en escala −100..100, sobre todos los clientes válidos con recommend válido (todos los planes).
- results.json lleva floats sin redondear; el informe redondea. Valores sin datos → null.
- Salida: results.json + INFORME.md en la carpeta actual o en la indicada como 2º argumento.
