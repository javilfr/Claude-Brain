# Revisión de cartera — 5 dic 2026

Cifras de `results.json`, generado con `python3 review.py cartera.csv lotes.csv 3000`.

**Lo importante:** GESTA (gestión activa, TER 1,85 %) es el 24 % de la cartera y se lleva 264 € de los 363 € que pagas al año en comisiones. Si rebalanceas pasando GESTA a EUROB y BONOS **por traspaso entre fondos**, pagas **31 € de IRPF** en vez de 560 €, y tus comisiones bajan a **187 €/año**.

| | Hoy | Tras rebalancear |
|---|---|---|
| Valor | 59.760,50 € | 62.760,50 € |
| Comisiones/año | 363,27 € (TER medio 0,61 %) | 187,28 € (0,30 %) |

## Operaciones (para quedar justo en tus pesos objetivo)
1. **GESTA → traspaso** de 11.149,47 € a EUROB y BONOS (fondo a fondo, sin tributar).
2. **MUNDO → vender** 400,69 € (ETF: no admite traspaso). Ganancia 163,80 € → **31,12 € de IRPF**.
3. Con los 3.000 € + 400,69 €: **comprar** EMERG 856,05 € y completar EUROB y BONOS.

Resultado: EUROB +6.048,15 €, BONOS +7.645,96 €, EMERG +856,05 €.

## Por qué así
- Si vendieras GESTA en vez de traspasar: ganancia 2.948 €, 560 € de IRPF. El traspaso lo aplaza (no lo borra: el coste fiscal viaja al fondo nuevo).
- FIFO es obligatorio: de MUNDO se venden las participaciones de 2019 (compradas a 70 €).
- Opción: si no vendes MUNDO, ahorras 31 € y quedas a 0,6 puntos del objetivo (22,6 % en vez de 22 %).

## Ojo
- El traspaso lo pides en la gestora/banco **del fondo destino**; el dinero no pasa por tu cuenta. Si lo vendes tú y luego compras, tributa.
- Supuesto: EUROB, BONOS y GESTA admiten traspaso (fondos españoles, o extranjeros con más de 500 partícipes comercializados en España). Compruébalo.
- Precios de `cartera.csv`; al ejecutar cambian algo.
- Tramos de SUPUESTOS.md (2026). Fuente: Ley 35/2006 del IRPF (arts. 37.2, 49, 66 y 94), agenciatributaria.gob.es.

*Es información general, no asesoramiento personal. Si tienes otras ganancias o pérdidas, o dudas con el traspaso de algún fondo extranjero, consulta a un asesor fiscal.*
