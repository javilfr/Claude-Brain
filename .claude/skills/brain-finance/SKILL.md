---
name: brain-finance
description: Markets, companies, funds, personal finance, tax.
---

# Finance

Definition of done: `method/dod/finance.md`. Checker: `python3 kits/finance/fincheck.py <output folder>`.

1. Dated primary sources (filings, central banks, statistics offices); cite each with its date.
2. Every number comes from a saved script and data file in the project; rerun the script before reporting.
3. State assumptions and risks. Backtests: no look-ahead, keep an out-of-sample period, include costs.
4. Tax and investment answers carry a "not advice" line and name when a professional is due.
5. No trade, transfer or spend without his yes in `NEEDS_YOU.md`.

Size 1 (a question, not a backtest or model): one short script with its data computes every number and runs once; run the checker only for backtests and multi-part analyses. The reply leads with the answer and the one or two numbers that decide it, then the caveats an expert would raise.
