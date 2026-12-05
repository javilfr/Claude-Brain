# Revisión de la cartera (diciembre 2026)

**Qué hacer: traspasa 11.149 € del fondo de gestión activa (GESTA) a tus fondos indexados de bolsa europea y bonos, mete los 3.000 € nuevos y vende solo 401 € del ETF mundial.** Así quedas en tu objetivo pagando unos **31 € de impuestos** (en vez de unos 560 € si vendieras el fondo en lugar de traspasarlo), y tus comisiones bajan.

## Operaciones

| Posición | Operación | Importe |
|---|---|---|
| GESTA (fondo, gestión activa) | **Traspaso** de salida | 11.149,48 € |
| EUROB (fondo indexado) | Compra (traspaso de entrada + aportación) | 6.048,15 € |
| BONOS (fondo indexado) | Compra (traspaso de entrada + aportación) | 7.645,96 € |
| EMERG (ETF) | Compra con la aportación | 856,05 € |
| MUNDO (ETF) | Venta | 400,69 € |

Orden práctico: pide los dos traspasos desde la gestora de destino (no vendas GESTA tú: perderías la ventaja fiscal), y usa los 3.000 € más los 401 € de la venta para completar EUROB, BONOS y EMERG.

## Cifras

- **Valor actual:** 59.760,50 €; con la aportación, 62.760,50 €.
- **Pesos hoy → objetivo:** MUNDO 23,8 % → 22 %; EMERG 9,1 % → 10 %; EUROB 21,4 % → 30 %; BONOS 21,9 % → 33 %; GESTA 23,9 % → 5 %.
- **Comisiones (TER):** 363,27 €/año hoy; 187,28 €/año después.
- **Impuestos:** ganancia de 163,80 € en la venta de MUNDO, calculada por **FIFO** (se venden primero las participaciones compradas en 2019 a 70 €), al 19 %: **31,12 €**.

## Por qué así

- **Traspaso entre fondos sin tributar:** en España, pasar dinero de un fondo de inversión a otro no paga impuestos hasta que vendas de verdad; el coste de compra se conserva. Los ETF no tienen esta ventaja, por eso el ajuste en ETF se hace sobre todo con dinero nuevo.
- **FIFO es obligatorio:** Hacienda considera vendidas primero las participaciones más antiguas. Con coste medio la ganancia saldría 96 €, pero no es el criterio válido.

## Riesgos y supuestos

- Supongo que no tienes otras ganancias o pérdidas en 2026 (si las tienes, cambian el tramo y se compensan).
- Precios de hoy; entre pedir el traspaso y su ejecución pasan 2–3 días y los importes variarán un poco.
- Más bonos (33 %) baja el riesgo y también la rentabilidad esperada: comprueba que ese objetivo sigue siendo el tuyo.

## Repetirlo

```
python3 review.py cartera.csv lotes.csv 3000
```

Escribe `results.json` con todas las cifras (valor, pesos, comisiones, operaciones, ganancia, impuesto).
