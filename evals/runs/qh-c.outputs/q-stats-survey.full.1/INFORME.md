# Encuesta de satisfacción — informe

Fichero: `encuesta.csv` · Datos completos en `results.json`.

## Lo esencial

- **Satisfacción media:** 3,52 / 5 (403 respuestas).
- **NPS:** -25,5 (96 promotores, 200 detractores de 408).
- **¿Premium más satisfechos que basic?** **Sí.** Premium puntúa 0,41 puntos más que basic (escala 1–5); la diferencia real está probablemente entre 0,20 y 0,62.

## Por plan

| Plan | Media | n |
|---|---|---|
| basic | 3,36 | 225 |
| premium | 3,76 | 160 |

Diferencia premium − basic: +0,41 (IC95 0,20 a 0,62; p < 0,001, t de Welch). Comprobación con Mann-Whitney (no asume escala de intervalo): p < 0,001.

## Por edad

| Edad | Media | n |
|---|---|---|
| 18-29 | 3,38 | 82 |
| 30-44 | 3,45 | 156 |
| 45-64 | 3,69 | 145 |
| 65+ | 3,36 | 14 |
| unknown | 3,50 | 6 |

Ojo: pocos casos en 65+, unknown; esas medias son orientativas.

## Limpieza

- Filas en el fichero: 424.
- Descartadas sin id válido (p. ej. la fila TOTAL): 1.
- Envíos repetidos del mismo cliente (vale el último): 11.
- Clientes válidos: 412; con satisfacción válida: 403.
- Clientes de otros planes (p. ej. trial): 18; cuentan en el total y el NPS, no en la comparación entre planes.

Es una encuesta voluntaria: describe a quien responde, no necesariamente a todos los clientes.
