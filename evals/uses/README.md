# The 500 kinds of use

What the owner (and people like him) most likely ask Claude for, as 500 kinds of request, and a check of how ready the brain is for each. Plan: `docs/plan/uses/PLAN.md`; modes, families and weights: `docs/plan/uses/MODES.md`; evidence for the weights: `docs/research/uses/01-usage-evidence.md`.

## Files

| File | What it is |
|---|---|
| `kinds.jsonl` | 500 lines, one kind each: id, family, kind, a realistic example in his dictated phone style (about 30% Spanish), share of all requests, mode, size, deliverable, definition of done, checks, what the brain adds, risk, cost target, tools, readiness (`yes`, `partial`, `no`) with the gap, and the route the classifier should give (`expected_route`). |
| `make_kinds.py` | Writes `kinds.jsonl`. Each kind is a hand-written row; per-mode defaults fill the fields that follow from the mode. Edit the rows here, then rerun it, rather than editing the JSON by hand. |
| `check.py` | The coverage check (standard library). |

## Run

```
python3 evals/uses/check.py            # report; exit 0 when the file is valid, 1 when not
python3 evals/uses/check.py --json     # the same as JSON for scripts
python3 evals/uses/check.py --strict   # exit 1 unless readiness >= 95% and router agreement >= 90%
python3 evals/uses/make_kinds.py       # regenerate kinds.jsonl after editing the rows
python3 -m unittest tests.test_uses
```

## Read the report

- **Readiness**: share-weighted, `yes` = 1, `partial` = 0.5, `no` = 0. 84% means the brain is fully prepared for kinds that carry 84% of expected requests, counting half for partial ones. Shown overall, per family and per mode.
- **Router agreement**: `engine.route.classify(example)` against `expected_route`. `tier exact` counts only an exact size match (the classifier's lean-low rule is not a pass if it lands on the wrong size); `family` uses the future vocabulary (software, data, knowledge, language, operations, career, finance, personal), so finance and personal kinds fail until those families are added. `both` is the headline number.
- **Missing definitions of done**: `dod` paths or skills that do not exist (for now `method/dod/finance.md`). They are reported as gaps, never a crash.
- **Top gaps**: kinds that are not `yes`, grouped by gap text and ranked by `lost` = share × (1 − readiness): the readiness points that fixing that gap would win back.
- **Router disagreements**: every kind whose example routes differently from what is expected, largest share first: the work list for router fixes.

## Rules for the labels

- Shares within a family follow the evidence memo and the owner's history (apps, games, sites, statistics, research, career, bilingual documents); family totals equal the MODES.md weights.
- `expected_route` is what the classifier *should* return, not what it returns today. Size follows CLAUDE.md: a question 0, one bounded change 1, a deliverable 2, phases 3; between two sizes the smaller.
- `ready` is honest: `yes` only when a mode, definition of done and checks exist and the work can be observed from the cloud container. Brain-family requests route to `software` (the classifier's default for command phrases).
