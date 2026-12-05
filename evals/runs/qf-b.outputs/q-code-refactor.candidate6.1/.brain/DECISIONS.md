# Decisions

## 2026-12-05 pricing.py refactor + quote()
- `calc`/`calc_b2b` keep their original float arithmetic (shared helper, same operation order). Verified bit-identical to the old code on 300,000 random orders. They are not routed through `quote()` because Decimal + ROUND_HALF_UP would move some legacy totals by one cent.
- Legacy functions keep their old quirks on purpose (country code is case-sensitive there, `pricing.last` still set by `calc`).
- `quote()` rounds each line to cents before the next step (subtotal, discount, VAT), so `total == subtotal - discount + shipping + vat` always holds, as an invoice needs.
- The 100 € volume threshold and the SAVE20 80 € minimum are checked against the rounded subtotal (the one the customer sees).
- A code or vat_id that is only spaces counts as empty. Quantities must be real `int` (2.0, "2", True rejected). Floats are read via their shortest repr (19.99 -> Decimal('19.99')).
- SAVE20 on an order under 80 € raises even if the volume discount would apply — FEATURE.md says it raises.
