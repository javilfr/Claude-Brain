# Encuesta de satisfacción — octubre 2026

**En una frase:** los premium están más satisfechos que los basic (+0,4 puntos sobre 5, diferencia real), pero el NPS es claramente negativo: **−25**.

## Datos
- 424 filas → 412 clientes válidos
- 1 fila descartada (la línea "TOTAL")
- 11 envíos repetidos: se queda el último
- 403 respondieron a satisfacción, 408 a recomendación

## Satisfacción (1–5)
- **Premium: 3,76** (n=160)
- **Basic: 3,36** (n=225)
- Total: 3,52 (incluye 18 trial/sin plan)

## ¿Premium > Basic?
**Sí.** Diferencia +0,41 puntos.
- IC 95 %: +0,20 a +0,62
- p = 0,0002 (test t de Welch)

Muy improbable que sea casualidad. Ojo: muestra que *van juntos*, no que el plan premium *cause* la satisfacción (puede ser que los clientes contentos se pasen a premium).

## Por edad
- 18–29: 3,38 (n=82)
- 30–44: 3,45 (n=156)
- **45–64: 3,69** (n=145) ← los más satisfechos
- 65+: 3,36 (n=14) ⚠ pocos datos
- Desconocida: 3,50 (n=6) ⚠ pocos datos

## NPS: −25,5
Hay bastantes más detractores (0–6) que promotores (9–10). Contrasta con una satisfacción media aceptable: la gente está "bien" pero no nos recomienda.

## Cada mes
```
python3 analyze.py encuesta_noviembre.csv
```
Genera `results.json`. Sin dependencias (solo Python 3).
