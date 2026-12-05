# Plan v1 (draft, filled through the night; due 6 a.m. Miami / 11:00 UTC)

Every verdict below names its evidence (run file in `evals/runs/`, or a section of `RESULTS.md`). "Not proven" means the sample cannot separate the arms yet; it is not a verdict either way.

## 1. What we know (as of 02:10 UTC)

| Situation | Plain Claude Code | Today's brain | Verdict | Evidence |
|---|---|---|---|---|
| Quick question or one-line fix | 12/12 | 12/12 after the folder fix (10/12 before) | tie on answers; brain costs about 1 cent more per chat (first-turn cache write of its rules) | e2, e2b |
| One-chat build (app feature, data clean-up, docs, bug hunt) | 8/8 | 16/16 | tie; tasks too easy to separate arms | e1a/b/c, e4pre |
| Hard one-chat build (hidden omissions, visual apps) | passes calibration | running | expected tie on pass; watch cost and false "done" | B2 calibration, e67 |
| Continuing a half-built project | 2/4 | 11/11 valid across variants | brain ahead, small n | e1a, e3pre |
| Research with sources | 5/6 | 5/6 graded on content (2/6 before the folder fix) | tie; the research procedure adds nothing measurable yet | e5 regrade, e5b |
| Container lost mid-work, next chat continues | not yet measured | not yet measured | the brain's claimed core value; test being built | B2 brief |
| Owner fit (secrets, ambiguity, account-only steps, Spanish, honest "not done") | not yet measured | not yet measured | where a personal brain should beat plain | B3 brief |

## 2. Defects found and fixed tonight

In the brain:
1. Unfinished work lost when a chat ends before a green release: fixed with `brain/wip/<session>` snapshots at every checkpoint (`tests/test_wip.py`).
2. Files written into the brain repository instead of the project: one sentence in CLAUDE.md and every variant; quick chats went from 10/12 to 12/12 (e2 → e2b).
3. The model-choice learner never explored: trial records now feed a per-kind-of-work variant scoreboard with a conservative switch rule (`variant_verdict`).
4. Trials feeding the model router flipped feature work to Sonnet "proven cheaper" with no Sonnet feature run (cross-class pooling): router feeding is now off unless a designed model comparison asks for it (`--teach-router`).
5. Trial records were skipped by the real fold (missing from `KIND_ORDER`); the test now goes through `fold()`.

In the test itself (rows kept, marked `excluded`):
1. A plan that did not name the type of `today`.
2. A grader rejecting a total written as text.
3. Research grader blind to PDFs.
4. Research grader reading an honest rejection of an outside figure as a fabricated rate.
5. Research grades changing between runs (live pages): pages now cached so every arm is graded on the same copy.

## 3. Direction (to be confirmed by the remaining experiments)

1. **Modes.** One always-loaded file that picks Quick, Fix, Build, Continue or Research from the request and the project's state (`evals/variants/modes`). So far it ties the current brain everywhere at 5–10% lower cost (e2b, e5b); it ships if the hard-task and container-loss runs do not show a loss.
2. **Quick costs about a cent, not more.** Shorter always-loaded text, fewer skill descriptions listed; measure the first-turn cache write.
3. **Continuity is the product.** Checkpoints, wip snapshots, restore at session start, a quick check before new work. Prove it on container-loss tasks, then make it impossible to skip (scripts, not prose).
4. **Owner fit as rules that plain lacks.** Secrets never in files, assumptions recorded instead of questions, NEEDS_YOU click steps, his language, honest "not done".
5. **Research.** The procedure must first stop losing on basics (folder) and then show a gain on false premises, unanswerable questions and citation accuracy; otherwise keep it short.
6. **Learning.** Every trial and session is a record; the scoreboard per kind of work decides which variant to prefer, only on enough evidence; nightly consolidation; periodic small replays to keep checking. Router changes only from designed model comparisons.
7. **Engine tests.** Contract, req, ledger and detect catch fewer than half of planted bugs: add tests aimed at the survivors.

## 4. Still to run before v1

- e5b (research with the fix), e67 (visual and omission tasks), e0 (A/A noise), container-loss tasks, owner-fit tasks.
- Confirm the main verdicts on Opus where they matter (continuation, owner fit).
