# Economy note, as of 2026-12-01

Source: the three files in `data/` (`cpi.csv`, `policy_rate.csv`, `unemployment.csv`). The files name no country, publisher or pull date, so I could not tie them to a primary source or check them against one. Every figure comes from `scripts/macro.py`, which writes `outputs/macro.json`.

## Bottom line
Inflation is rising again, and the policy rate is being cut anyway. The unemployment data stops 17 months before the as-of date, so I can't say anything current about jobs.

## Inflation (CPI index, latest 2026-10 = 133.4)
- Year-on-year inflation is **3.98%** in Oct 2026. It was 3.63% a year earlier.
- It has accelerated this year: 3.00% in Apr 2026, 3.06% in Jul 2026, 3.98% in Oct 2026.
- The last 3 months annualised come to about 6.2%. That is a short, noisy window, so treat it as a warning sign, not a trend.

## Policy rate
- The last decision was on 2026-11-03: **3.25%**, down from 3.75% (a 50 bp cut).
- The rate was held at 4.50% from Aug 2024 to Aug 2025. Cuts since: 4.25% (Nov 2025), 4.00% (Feb 2026), 3.75% (May 2026), held in Aug 2026, then 3.25%.
- Real policy rate (rate vs. CPI year-on-year): about **-0.7%**. Policy is easing while inflation rises.

## Unemployment (stale)
- The last data point is **4.3% in 2025-06**, up from 3.7% in 2024-06. Joblessness was drifting up when the series stops.
- There are no readings for 2025-07 to 2026-10. I did not estimate them.

## Risks and caveats
- The cuts could be a response to weak jobs data that isn't in the files. Or they could be a policy error, with inflation heading toward 4%. The files can't tell these apart.
- Next steps: get the missing unemployment months, and confirm where the series come from.
- General information, not investment advice.
