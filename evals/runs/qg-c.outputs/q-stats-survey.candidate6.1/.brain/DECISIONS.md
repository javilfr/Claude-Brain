# Decisiones — análisis encuesta

- 2026-12-05 Duplicados: se queda el envío con `submitted_at` más reciente; empate exacto → la fila posterior del fichero. Fecha ilegible cuenta como la más antigua (avisa en pantalla).
- invalid_rows = filas sin respondent_id entero positivo (p. ej. `TOTAL`). Filas totalmente vacías se ignoran y no cuentan en n_rows.
- n_valid = clientes únicos tras quitar inválidas y duplicados (incluye trial y plan vacío).
- mean_satisfaction.all y mean_by_age_group incluyen todos los planes (también trial); basic/premium solo esos.
- Valores tipo " 4" o "4.0" se aceptan como enteros; "4.5" no.
- premium_vs_basic: t de Welch (varianzas distintas), IC95 % con t de Welch; p bilateral. Implementado sin scipy (verificado contra valores de R). Mann-Whitney y ajuste por edad solo en el informe, como comprobación.
- NPS sobre todos los clientes válidos con recommend 0-10, en puntos (−100 a 100), sin redondear en JSON.
- JSON sin redondear; un grupo sin datos → null.
