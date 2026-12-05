# Decisions

One line per decision made without asking you. To reverse one, write `OVERTURNED:` and what you want instead on the line below it, or say so in chat.

| # | Date | Decision | Why | Status |
|---|---|---|---|---|
| 1 | 2026-12-05 | Fila inválida = solo id no entero positivo (p. ej. la fila `TOTAL`); se cuenta en invalid_rows, no en duplicates_removed | DICCIONARIO: "filas sin id válido no son respuestas" | active |
| 2 | 2026-12-05 | Duplicados: se queda el `submitted_at` más reciente; empate exacto → la línea posterior del fichero; fecha ilegible cuenta como la más antigua | Regla del último envío; desempate determinista | active |
| 3 | 2026-12-05 | mean_satisfaction.all incluye trial y otros planes; basic/premium solo esos planes | "Otros planes cuentan como respuestas" | active |
| 4 | 2026-12-05 | Valores tipo " 4 " o "4.0" son válidos; "3.5", "N/A", "-" no | Exportación con espacios; la regla pide enteros | active |
| 5 | 2026-12-05 | premium_vs_basic: test t de Welch (IC 95 %, p bilateral), sin scipy; Mann-Whitney y permutación solo como comprobación | Varianzas distintas; script sin dependencias | active |
| 6 | 2026-12-05 | NPS en puntos (−100 a 100), sobre todos los clientes únicos con recommend 0–10, todos los planes | DICCIONARIO | active |
| 7 | 2026-12-05 | Grupos de edad: 18–29, 30–44, 45–64, 65–99; edad fuera de 18–99 o no numérica → unknown | DICCIONARIO | active |
| 8 | 2026-12-05 | El script también escribe informe.md (desactivable con --report '') y acepta CSV con `;` y BOM | Se repite cada mes; exportaciones de Excel en español | active |
