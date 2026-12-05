# Finance kit

`fincheck.py` turns the must-happen steps of `method/dod/finance.md` into commands. Standard library only; Python 3.9+.

| Command | Passes when | Fails with |
|---|---|---|
| `fincheck.py trace REPORT.md outputs/` | every figure in the report rounds from a number in a text file under `outputs/` (percent figures may come from fractions) | each untraced figure with its line |
| `fincheck.py dates REPORT.md` | every line with a money or percent figure and a market word has an as-of date and a source on the line, in its table row, or in a section line starting "As of …" | each undated or unsourced line |
| `fincheck.py lookahead strategy.py prices.csv` | trades dated on or before each cut date are identical when prices after the cut are randomly scaled | the first changed trade; exit 2 if no trades precede any cut (vacuous) |
| `fincheck.py money twr\|xirr\|cagr\|mdd\|sharpe\|sortino\|payment\|real …` | prints a Decimal result | exit 2 on bad input |

Conventions
- `trace` skips years, ISO dates, single-digit integers, list numbering, inline code, fenced code and any line containing `fincheck: ignore` (use it for inputs such as "rule of 72", and say why).
- `lookahead` runs `python3 strategy.py PRICES` and reads trades from stdout: one per line, starting with an ISO date. Prices: CSV, header row, first column ISO date. Cut dates default to 25%, 50% and 75% through the file; `--cut 2020-01-01` sets them.
- `dates` is a heuristic (a money or percent figure plus a market word such as rate, price, CPI); it can flag prose like "pass rate 30%". Mark such lines `fincheck: ignore` rather than weakening the check.
- `money` formulas are in each function's docstring. XIRR uses Actual/365 like Excel; Sharpe uses the sample standard deviation and √periods annualisation.

Examples
```
python3 kits/finance/fincheck.py money xirr 2024-01-01:-1000 2025-01-01:1100
python3 kits/finance/fincheck.py money payment 300000 0.0025 360    # 3% a year, monthly, 30 years
```
Tests: `python3 -m unittest tests.test_fincheck -q` (expected values and where each comes from are in the test file).
