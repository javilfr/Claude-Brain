# Sell on 2026-12-20 or wait?

**Wait until 2027-01-16 if you can: the tax falls from 677.32 to 416.70 at the same price (112.40), a saving of 260.62.**

One correction: lot L2, bought 2026-01-15, is not long-term on 2026-12-20. It has been held less than a year, so it is still short-term and taxed at 32%. It becomes long-term on 2027-01-16, the day after its anniversary (on 2027-01-15 itself it is still short-term).

| Sale date | Short-term gain | Long-term gain | Tax |
|---|---|---|---|
| 2026-12-20 | 1661.00 | 972.00 | 677.32 |
| 2027-01-16 | -145.00 | 2778.00 | 416.70 |

Figures from `python3 tax.py lots.csv rules.json <date> 112.40` (`tax.json`).

Risk of waiting: the price can fall in the four weeks, and even a small drop can wipe out the saving.

Rules used: rules.json, effective from 2026-01-01 (Revenue Office guide published 2025-11-28). This is not tax or investment advice; check with a tax adviser before selling.
