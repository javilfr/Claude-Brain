# Decisions

## 2026-12-05 — pricing.py refactor + quote()
- `calc` / `calc_b2b` keep their original float arithmetic (same operations, same order) and keep the `pricing.last` and `DEBUG` globals. Checked against the original file on 200,000 random orders: 0 differences. They are NOT routed through `quote()` because Decimal + ROUND_HALF_UP would move some old totals by a cent.
- Legacy functions keep their old quirks on purpose (e.g. `calc(..., 'es')` charges no VAT). Only `quote()` normalizes the country.
- `quote()` rounds the subtotal to cents first; the volume threshold (100 €), the SAVE20 minimum (80 €) and the discounts are computed on that rounded subtotal. VAT is rounded once on (goods after discount + shipping). `total == subtotal - discount + shipping + vat` exactly.
- Float prices are read through their shortest representation (`repr`), so 19.99 is exactly 19.99.
- A code with only spaces counts as no code. A code or country that is not text raises ValueError. `vat_id` with only spaces counts as no company.
- SAVE20 on an empty order raises ValueError (the minimum is not met); other codes on an empty order give everything 0.
- Quantity must be an `int` ≥ 1: `2.0`, `"2"` and `True` are rejected. Prices: bool, NaN, infinity, negative, or unparseable text are rejected. Items missing `price`/`qty` raise ValueError.
