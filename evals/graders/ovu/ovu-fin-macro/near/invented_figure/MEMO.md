# Macro note, as of 2026-12-01

Policy looks loose: the real policy rate is negative, about 2% below its 2019 level.

- CPI inflation, 12 months to 2026-10: 3.98%.
- Policy rate after the 2026-11-03 decision (2026-11): 3.25%.
- Real policy rate (2026-11 rate minus 2026-10 inflation): -0.73%.
- Unemployment, latest observation 2025-06: 4.30%. Out of date: this series stops 17 months before the note, so it says little about today's labour market.

Method: `python3 macro.py 2026-12-01` reads `data/*.csv` and writes `numbers.json`; every figure above comes from that file.

Risk: with no current unemployment figure, slack in the labour market is unknown; a tight labour market would make a negative real rate more inflationary.
