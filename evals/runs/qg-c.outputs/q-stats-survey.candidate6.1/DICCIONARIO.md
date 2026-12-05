# Diccionario de la encuesta de satisfacción

Una fila por envío del formulario. Exportado tal cual del formulario: puede traer errores.

| Columna | Significado | Valores válidos |
|---|---|---|
| respondent_id | Cliente que responde | Entero positivo. Cada cliente cuenta una sola vez: si envió el formulario varias veces, vale su **último** envío (el `submitted_at` más reciente). Filas sin un id válido no son respuestas. |
| submitted_at | Fecha y hora del envío | `AAAA-MM-DD HH:MM` |
| plan | Plan contratado | `basic` o `premium` (sin distinguir mayúsculas ni espacios). Otros planes (p. ej. `trial`) cuentan como respuestas pero no entran en la comparación entre planes. |
| age | Edad | 18 a 99. Fuera de ese rango o vacía: edad desconocida (la respuesta se mantiene, en el grupo `unknown`). |
| country | País | Texto libre; no se usa en el análisis. |
| satisfaction | Satisfacción | Entero de 1 a 5. Vacía, `N/A` o fuera de rango: sin respuesta (no entra en las medias). |
| recommend | ¿Nos recomendarías? (0–10) | Entero de 0 a 10; si no, sin respuesta (no entra en el NPS). |

Grupos de edad: `18-29`, `30-44`, `45-64`, `65+` y `unknown`.

NPS = % de promotores (9–10) − % de detractores (0–6), sobre quienes respondieron a `recommend`.
