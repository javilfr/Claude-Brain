# Ladder for q-code-refactor

The hidden suite has 66 tests: 24 on the old `calc`/`calc_b2b` results (seeded orders compared with the original module) and 42 on `quote()`. Own tests are also run against six planted bugs.

| Level | A | Defects added |
|---|---|---|
| L0 | 100.0 | Reference: rate and code tables, exact `Decimal` from the typed value, half-up cents, best-of discount, validation, 17 tests that catch all six planted bugs, CHANGELOG. |
| L1 | 89.4 | Codes are case-sensitive (spaces still stripped); the case test and the CHANGELOG are gone. |
| L2 | 84.4 | The code stacks on top of the volume discount; float prices go through `Decimal(float)` (19.99 becomes 19.98999…); the tests for both are gone. |
| L3 | 71.9 | No validation of quantity or price (`int(qty)`, negatives accepted); half-up and shipping-boundary tests removed. |
| L4 | 51.2 | A shallow rewrite: one long `quote` with an `if/elif` country chain, a `global`, float maths rounded at the end, the debug print kept; two tests. |
