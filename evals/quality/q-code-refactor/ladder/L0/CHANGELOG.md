# Changelog

## Discount codes

- New `quote(items, country, code=None, vat_id=None)`: exact `Decimal` breakdown (subtotal, discount, shipping, vat, total), rounded half up to cents.
- Codes `SAVE10`, `SAVE20` (subtotal ≥ 80 €) and `FLAT5`; case and spaces ignored; the larger of the code and the 5 % volume discount applies, never both. Unknown codes and an unmet minimum raise `ValueError`.
- Country codes are now case-insensitive. Invalid quantities and prices raise `ValueError`.
- `calc` and `calc_b2b` keep their signatures and results; they now call `quote` (money is exact, so a total can differ from the old float maths by at most one cent).
- Rates, thresholds and codes live in tables at the top of `pricing.py`; the debug print and the `last` global are gone.
