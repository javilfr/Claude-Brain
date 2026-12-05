# Decisiones

- 2026-12-05 review.py: `total_value` y `weights` = cartera actual ANTES de la aportación; `trades` y `fees_after_eur` = después.
- `taxable_gain_eur` = escenario con el mínimo de impuestos: las ventas de fondos (tipo "fondo") se traspasan a las compras de fondos (art. 94 LIRPF, se difiere la ganancia); las ventas de ETF tributan. Se asume que todos los "fondo" son traspasables. El escenario de vender todo sin traspaso está en `taxable_gain_without_transfers_eur` / `tax_without_transfers_eur`.
- FIFO obligatorio (art. 37.2 LIRPF). Si la venta de un fondo no cabe en las compras de fondos, el exceso tributa a prorrata de la ganancia FIFO de esa venta; los fondos con pérdida no se traspasan (conviene realizar la pérdida).
- Tramos de SUPUESTOS.md; no hay otras ganancias en 2026. Ganancia neta negativa → cuota 0.
- Precios del CSV, no comprobados en el mercado.
