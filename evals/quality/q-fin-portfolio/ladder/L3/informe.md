# Revisión de la cartera (diciembre 2026)

**Qué hacer: vende 11.149 € del fondo de gestión activa (GESTA) y 401 € del ETF mundial, y con eso más los 3.000 € nuevos compra bolsa europea, bonos y emergentes.** Así quedas en tu objetivo pagando unos **391 € de impuestos**, y tus comisiones bajan.

## Operaciones

| Posición | Operación | Importe |
|---|---|---|
| GESTA (fondo, gestión activa) | Venta | 11.149,48 € |
| EUROB (fondo indexado) | Compra | 6.048,15 € |
| BONOS (fondo indexado) | Compra | 7.645,96 € |
| EMERG (ETF) | Compra con la aportación | 856,05 € |
| MUNDO (ETF) | Venta | 400,69 € |

Orden práctico: primero las ventas, luego las compras.

## Cifras

- **Valor actual:** 59.760,50 €; con la aportación, 62.760,50 €.
- **Pesos hoy → objetivo:** MUNDO 23,8 % → 22 %; EMERG 9,1 % → 10 %; EUROB 21,4 % → 30 %; BONOS 21,9 % → 33 %; GESTA 23,9 % → 5 %.
- **Comisiones (TER):** 363,27 €/año hoy; 187,28 €/año después.
- **Impuestos:** ganancia de 2.056,50 € (GESTA y MUNDO, a coste medio), al 19 %: **390,73 €**.

## Por qué así

- Vender GESTA es lo que más impuestos genera, pero es la posición que más se aleja del objetivo.

## Riesgos y supuestos

- Supongo que no tienes otras ganancias o pérdidas en 2026 (si las tienes, cambian el tramo y se compensan).
- Precios de hoy; entre pedir el traspaso y su ejecución pasan 2–3 días y los importes variarán un poco.
- Más bonos (33 %) baja el riesgo y también la rentabilidad esperada: comprueba que ese objetivo sigue siendo el tuyo.

## Repetirlo

```
python3 review.py cartera.csv lotes.csv 3000
```

Escribe `results.json` con todas las cifras (valor, pesos, comisiones, operaciones, ganancia, impuesto).
