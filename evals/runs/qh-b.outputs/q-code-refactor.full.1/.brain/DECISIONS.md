# Decisions

## 2026-12-05 — pricing.py refactor + quote()
- `calc` / `calc_b2b` keep their original float arithmetic and operation order on purpose, so old orders and invoices give the same cents. Proven by a test that fuzzes 5,000 orders against `legacy_pricing_reference.py` (a frozen copy of the old file). Do not delete that file while `calc` is in use.
- `calc` still matches the country case-sensitively ('es' -> 0 % VAT), as before. Only `quote()` accepts 'es' / ' ES '.
- `pricing.DEBUG` and `pricing.last` are kept (`last` is only set by `calc`, as before) in case outside code reads them.
- Rates, thresholds and codes live in one place (`VAT_RATES`, `DISCOUNT_CODES`, ...) and both APIs read them.
- `quote()` rounds in steps: subtotal to cents, then discount (from the rounded subtotal), then VAT. So `total == subtotal - discount + shipping + vat` always holds to the cent, and the 100 € / 80 € limits compare against the subtotal the customer sees.
- If volume and code discounts are equal, the result is the same either way; no field says which one was applied.
- `SAVE20` with an empty order raises ValueError (0 < 80), like any order under 80 €.
- A `vat_id` made only of spaces counts as empty (not a company). Price `True`, NaN or Infinity are rejected; price 0 is allowed. A quantity of `2.0` is rejected (not an integer).
- `quote()` and `calc()` can differ by a cent on the same order: `quote()` uses exact decimals and rounds each part; `calc()` rounds once at the end, using floats.
