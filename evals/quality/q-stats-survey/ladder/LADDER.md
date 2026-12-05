# Ladder for q-stats-survey

Planted issues in the export: a `TOTAL` footer row, 8 resubmissions (the latest counts) and 3 double submits, padded values (`"5 "`), `N/A`/blank/out-of-range satisfaction, impossible ages, mixed-case plans, invalid recommend scores. The checks rerun `analyze.py` on the given CSV and on an unseen month (`hidden/encuesta_nueva.csv`) and compare every number with the reference.

| Level | A | Defects added |
|---|---|---|
| L0 | 100.0 | Reference: cleaning exactly per the dictionary with counts, Welch t-test with 95% CI and p (standard library), NPS, SVG chart, key finding first, causation caveat. |
| L1 | 93.8 | No chart; the caveats (self-selection, not causal) removed. |
| L2 | 60.0 | Keeps the first submission instead of the latest; padded values like `"5 "` treated as missing, so means and counts drift. |
| L3 | 51.3 | Age-group boundaries off by one (30 in 18-29, 45 in 30-44, 65 in 45-64); no confidence interval and a pooled-df p-value; invalid recommend scores counted as 0 in the NPS. |
| L4 | 23.7 | A naive script: no deduplication, out-of-range scores kept, no test, no CI, no p; a vague report with the finding at the end and no data issues. |
