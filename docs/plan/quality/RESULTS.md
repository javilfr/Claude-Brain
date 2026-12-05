# Quality programme: results (5 Dec 2026)

Plan: `PLAN.md`. Phone page: `brochure.html`, published as an artifact. All trials ran on Opus 5.5 at medium effort (two at high), `--cloud`, with outputs saved. The judge was Opus at high effort, blind to the arm.

## Q1–Q3: the measure

- **Harness:** `evals/quality/score.py` (A hidden checks per requirement, B rubric with written reasons, C pairwise in both orders, quality = 0.5 A + 0.3·10 B + 0.2 C) and `run_whole --score quality`. 25-criterion rubrics: `rubrics/wide-build.md`, `rubrics/wide-analysis.md`.
- **Tasks:** eight quality tasks (`evals/quality/q-*`), each with hidden checks, a rubric and a five-step ladder. Every ladder goes strictly down by A.
- **Validation** (`q1-validate-q-doc-memo.json`):
  - ladder ρ = 1.0 (A and A+B), 0.9 for B alone;
  - Krippendorff α 0.86–0.98 per criterion, none dropped;
  - position flips 0 on the ladder pairs, and 27 of 32 baseline pairs held across both orders;
  - padding lowered B (7.8 → 6.6).

## Q4: baseline, the live brain this morning (candidate4) against plain

The live brain this morning was candidate4. On 15 tasks and 64 trials, judged on 25 criteria (`baseline.table.json`), it tied plain overall:

| Kind | Result |
|---|---|
| App | **Brain better**: 87.5 vs 73.0 |
| Finance | Brain 78.1 vs 72.9 |
| Documents | Even |
| Research | **Plain better**: 83.5 vs 78.9 |
| Code | **Plain better**: 89.7 vs 71.9, plain won every decided pair |
| Long projects | **Plain better**: 86.7 vs 77.2 |

A and B barely separated the arms. The pairwise verdicts did.

From the judges' reasons:
- Plain wrote more edge-case tests.
- The brain left `.brain/REQUESTS.md` in repositories that never asked for it. This was a trial artifact; the harness now dates its setup commit back.
- The brain spent extra calls on bookkeeping.

## Q5: candidate6

Changes from candidate4:
- an expert pass before done (edge cases, tests, caveats, extras), and result-first replies;
- edge-case tests on Fix;
- lighter one-chat builds and size-1 finance;
- `brain release` in one call in any repository.

A lighter research procedure was tried and dropped: it lost citations (ov-research-agentsmd 1/4 against the live brain's 5/6). With the live procedure kept, it passed 4/4.

| Round | Quality brain vs plain | Blind pairs | Cost | Time | Runs |
|---|---|---|---|---|---|
| Eight quality tasks (habit task excluded: its check cannot drive a dialog form) | **87.2 vs 62.5**; A 85.8 vs 81.0; B 8.1 vs 7.3 | **7–0** (habit: tie) | 1.23× | 1.2× | `qg-*`, `qgp.jsonl`, `qf-*` (plain) |
| Ten first-round tasks, 25 criteria | **88.3 vs 71.9** | 7–1–2 | 1.32× | 1.3× | `qc6b-*`, `qc6b--*.quality.jsonl` |
| Long projects (4 chats, container lost) | ovl-pwa 12/12, ovl-stats 15/15 | – | ≈ 1.1× | ≈ 1× | `qc6l-*` |

**The brain that went live (D-21)** is candidate6 with T1's project start and today's research procedure. On the same eight quality tasks against the same plain outputs:
- quality 86.1 vs 64.0;
- hidden requirements 87.7% vs 81.0%;
- judged criteria 7.9 vs 7.3;
- blind pairs 6–0, with 2 ties (the habit task, and the memo, where each order favoured the memo shown first);
- cost 1.36×, time 1.5×.

The regression gate against candidate4 lost no kind, at 1.09× its cost (`qh-*`, `qhp.jsonl`, `gate-full-*`).

Without the pairwise part, the brain's lead on A and B is about 6 points. The pairwise judge preferred it in every decided pair of the final round.

The criteria that rose most (first-round tasks):
- tests written +1.5;
- test quality +1.5;
- reproducibility +1.4;
- dates given +1.0;
- docs +0.8;
- unasked-but-expected extras +0.7.

Slight drops:
- scope discipline −0.5;
- fit to the request −0.4.

## Defects found and fixed during the programme

Each fix has a test.
- `learn correction --text` looped forever (it reused the delta's list name).
- The `q-app-habit` check now opens an add dialog. It is still unable to drive one plain output, which is excluded.
- Merging Q2's per-kind rubrics broke a test that assumed the generic rubric.
- `release` refused unmanaged repositories, which cost five to eight calls per chat. It is now one call. The owner's project beside the brain is adopted (T1); any other repository is fast-forwarded.
- The brochure counted judge rows as builds, and showed API minutes instead of wall-clock minutes.
