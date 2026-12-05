# Rubric for q-stats-survey (kind: stats)

Task: clean a messy satisfaction-survey export per its data dictionary, compare premium and basic with a proper test, and leave a rerunnable script and a short report.

Score each criterion 0–10. Anchors describe 2, 5 and 8.

## 1. Correctness of the numbers
- **2:** Key numbers wrong (dirty data counted, wrong test).
- **5:** Main numbers right; one statistic uses the wrong method or rule.
- **8:** Every number reproduces from the saved script, on this file and on a new one.

## 2. Data cleaning
- **2:** Data used as is; duplicates, invalid values and junk rows counted.
- **5:** Obvious problems fixed, but one planted issue missed or handled against the data dictionary.
- **8:** Every issue found, handled per the data dictionary, and counted in the report.

## 3. Depth of analysis
- **2:** Only averages.
- **5:** Averages and a test, without effect size or uncertainty.
- **8:** Effect size with a confidence interval, the right test for unequal groups, and a caveat on what the data cannot show.

## 4. Reproducibility
- **2:** Numbers typed by hand; no script.
- **5:** A script exists but needs edits to run on a new file.
- **8:** One command reruns everything on a new file and writes the same outputs.

## 5. Clarity for a phone reader
- **2:** Tables of raw output, no conclusion.
- **5:** A conclusion, but at the end, or without a chart.
- **8:** Key finding first in one sentence, one clear chart, data issues listed briefly.
