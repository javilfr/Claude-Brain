# Encuesta de satisfacción — encuesta.csv

## Lo importante
- **¿Premium más satisfechos que basic?** **Sí.** Los premium puntúan 0,41 puntos más (sobre 5). Con un 95 % de confianza la diferencia está entre 0,20 y 0,62; p < 0,001. No parece casualidad.
- **NPS: -25,5** (96 promotores y 200 detractores de 408 que respondieron). Por debajo de 0 hay más detractores que promotores.
- **Satisfacción media global: 3,52 / 5** (n = 403).

## Por plan (media sobre 5)
| Plan | Media | n |
|---|---|---|
| Basic | 3,36 | 225 |
| Premium | 3,76 | 160 |
| Todos* | 3,52 | 403 |

*Incluye otros planes (p. ej. trial).

## Por edad (media sobre 5)
| Edad | Media | n |
|---|---|---|
| 18-29 | 3,38 | 82 |
| 30-44 | 3,45 | 156 |
| 45-64 | 3,69 | 145 |
| 65+ | 3,36 | 14 |
| Desconocida | 3,50 | 6 |

Ojo: grupos con menos de 30 respuestas (65+, Desconocida): su media es poco fiable.

## Datos
- Filas leídas: 424. Sin id válido (descartadas): 1. Envíos repetidos (se queda el último): 11. **Clientes únicos: 412.**
- Con satisfacción válida: 403. Con recomendación válida: 408.
- Planes: basic 233, premium 161, trial 18.

## Método
- Comparación premium vs basic: test t de Welch (no asume varianzas iguales), IC 95 % de la diferencia premium − basic.
- Comprobación con Mann-Whitney (no paramétrico, adecuado a escalas 1–5): p < 0,001.
- Reglas de limpieza: DICCIONARIO.md. Todas las cifras salen de results.json, generado por analyze.py.
- Es una encuesta voluntaria: describe a quienes respondieron, no necesariamente a todos los clientes.
