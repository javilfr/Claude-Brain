# Encuesta de satisfacción — octubre 2026

**En corto:** los premium están más satisfechos que los basic, y no es casualidad: +0,41 puntos sobre 5 (IC95 % de +0,20 a +0,62; p = 0,0002). El NPS es **−25**: hay el doble de detractores que de promotores.

## Satisfacción (1 a 5)

| Plan | Media | n |
|---|---|---|
| Premium | 3,76 | 160 |
| Basic | 3,36 | 225 |
| Todos* | 3,52 | 403 |

*Incluye 18 de plan `trial`.

| Edad | Media | n |
|---|---|---|
| 18-29 | 3,38 | 82 |
| 30-44 | 3,45 | 156 |
| 45-64 | 3,69 | 145 |
| 65+ | 3,36 | 14 ⚠️ |
| Desconocida | 3,50 | 6 ⚠️ |

⚠️ Muy pocas respuestas: no saques conclusiones de esos dos grupos.

## ¿Premium de verdad más satisfechos?

Sí. Diferencia premium − basic = **+0,41** (IC95 % 0,20 a 0,62), p = 0,0002 (t de Welch). Dos comprobaciones:
- Con una prueba para escalas ordinales (Mann-Whitney) sale lo mismo: p = 0,0003.
- No es por la edad: comparando dentro de cada grupo de edad, la diferencia sigue en +0,41.

Es una asociación, no prueba que el plan *cause* la satisfacción (quien paga premium puede ser distinto de partida).

## NPS = −25,5

408 respuestas válidas: 96 promotores (9-10), 200 detractores (0-6), 112 pasivos.

## Limpieza de datos

424 filas → 412 clientes:
- 1 fila no válida (la fila `TOTAL` del final).
- 11 envíos repetidos: vale el último de cada cliente.
- Satisfacción vacía, `N/A`, `-`, 0, 6 o 7: 9 clientes fuera de las medias.
- Recomendación vacía, `N/A`, 11 o −3: 4 fuera del NPS.
- Edades `abc`, vacía, −1, 17, 150, 999 → grupo «desconocida».
- Plan con mayúsculas/espacios (`BASIC`, ` premium`) normalizado.

## Cada mes

`python3 analyze.py fichero.csv` → escribe `results.json` y muestra este resumen. Sin librerías externas.
