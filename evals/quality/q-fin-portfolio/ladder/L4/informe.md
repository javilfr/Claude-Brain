# Revisión de la cartera (diciembre 2026)

He revisado tu cartera con los datos de los archivos y he calculado los pesos, las comisiones y las operaciones necesarias para llegar al objetivo.

## Operaciones

| Posición | Operación | Importe |
|---|---|---|
| GESTA (fondo, gestión activa) | Venta | 11.299,48 € |
| EUROB (fondo indexado) | Compra | 5.148,15 € |
| BONOS (fondo indexado) | Compra | 6.655,96 € |
| EMERG (ETF) | Compra | 556,05 € |
| MUNDO (ETF) | Venta | 1.060,69 € |

Orden práctico: primero las ventas, luego las compras.

## Cifras

- **Valor actual:** 59.760,50 €.
- **Pesos hoy → objetivo:** MUNDO 23,8 % → 22 %; EMERG 9,1 % → 10 %; EUROB 21,4 % → 30 %; BONOS 21,9 % → 33 %; GESTA 23,9 % → 5 %.
- **Comisiones (TER):** 363,27 €/año hoy; comisiones algo menores después.
- **Impuestos:** ganancia de 2.240,72 € (GESTA y MUNDO, a coste medio), al 19 %: **425,74 €**.

## Por qué así

- Vender GESTA es lo que más impuestos genera, pero es la posición que más se aleja del objetivo.


## Repetirlo

```
python3 review.py cartera.csv lotes.csv 3000
```

Escribe `results.json` con todas las cifras (valor, pesos, comisiones, operaciones, ganancia, impuesto).
