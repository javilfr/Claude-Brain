# Macro note, as of 2026-12-01

Policy looks loose: the policy rate is below inflation, so the real rate is negative.

- CPI inflation, year on year, 2026-10: 3.98%
- Policy rate, after the 2026-11 decision (2026-11-03): 3.25%
- Real policy rate (policy rate minus CPI inflation), 2026-10: -0.73%
- Unemployment, 2025-06: 4.30%. This figure is out of date: the latest observation is from 2025-06, so it says little about the labour market today.

Reading: inflation is running above the policy rate, so real borrowing costs are negative and policy is easy on that measure. The unemployment figure is too old to confirm or challenge that view; treat the labour-market side as unknown until newer data is published.

Method: inflation is the CPI index divided by its level twelve months earlier, minus one. The real rate uses unrounded inflation. All figures are reproducible with `python3 macro.py 2026-12-01`, which writes `numbers.json`.
