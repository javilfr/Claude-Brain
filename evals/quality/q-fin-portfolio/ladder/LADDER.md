# Ladder for q-fin-portfolio

Expert points: FIFO cost (lots are not in date order in the unseen file), tax-free transfers between mutual funds (traspaso; ETFs cannot use it), net gains taxed bracket by bracket (the unseen portfolio crosses the 6.000 € bracket), the new money counted in the targets. The checks rerun `review.py` on the given and on an unseen portfolio.

| Level | A | Defects added |
|---|---|---|
| L0 | 100.0 | Reference: traspaso out of the expensive active fund, FIFO, brackets, exact trades, fees before/after, action first, the optional tax-free alternative, the cheaper-fund saving, risks and assumptions. |
| L1 | 93.3 | Shallower report: the "skip the small ETF sale" option, the cheaper-fund saving and the adviser caveat removed. |
| L2 | 63.3 | Gains at average cost instead of FIFO (wrong gain and tax). |
| L3 | 58.3 | No traspaso: the fund sale is taxed (tax on the given portfolio 390,73 € instead of 31,12 €); the report advises selling. |
| L4 | 35.0 | The new 3.000 € left out of the targets (every trade wrong); generic opening; no risks or assumptions. |
