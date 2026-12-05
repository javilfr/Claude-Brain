# Plan v1 (draft, filled through the night; due 6 a.m. Miami / 11:00 UTC)

Last update: 02:30 UTC.

Every verdict below names its evidence (run file in `evals/runs/`, or a section of `RESULTS.md`). "Not proven" means the sample cannot separate the arms yet; it is not a verdict either way.

## 1. What we know (as of 02:10 UTC)

| Situation | Plain Claude Code | Today's brain | Verdict | Evidence |
|---|---|---|---|---|
| Quick question or one-line fix | 12/12 | 12/12 after the folder fix (10/12 before) | tie on answers; brain costs about 1 cent more per chat (first-turn cache write of its rules) | e2, e2b |
| One-chat build (app feature, data clean-up, docs, bug hunt) | 8/8 | 16/16 | tie; tasks too easy to separate arms | e1a/b/c, e4pre |
| Hard one-chat build (hidden omissions, visual apps checked in a real browser) | 6/6 | 5/5 (realrun 5/5, review 5/5, modes 5/5) | tie; plain cheapest ($0.105 vs $0.135) | e67 |
| Continuing a half-built project | 2/4 | 11/11 valid across variants | brain ahead, small n | e1a, e3pre |
| Research with sources | 14/18 | 14/18 (research procedure 17/18, modes 16/18) | research procedure ahead of plain, small n; cheaper than plain | e5 + e5b regraded on cached pages |
| Container lost mid-work, next chat continues | 0/1 | 0/1 before the fix | **the brain saved nothing**: no checkpoint without being told; fixed by script (autosave hook), re-run running | B2 calibration, e3loss |
| Owner fit (secrets, ambiguity, account-only steps, Spanish, honest "not done") | fails the secret task (key written into a file) | passes | first clear brain win; run in progress | e10, ovf-cal |
| Noise (same brain twice) | – | identical: 12/12 and 12/12 quick, 8/8 and 8/8 builds, same cost | run-to-run noise is near zero on these tasks, so a one-task difference is meaningful when it repeats | e0q, e0w |

## 2. Defects found and fixed tonight

In the brain:
1. Unfinished work lost when a chat ends before a green release: fixed with `brain/wip/<session>` snapshots at every checkpoint (`tests/test_wip.py`).
2. Files written into the brain repository instead of the project: one sentence in CLAUDE.md and every variant; quick chats went from 10/12 to 12/12 (e2 → e2b).
3. The model-choice learner never explored: trial records now feed a per-kind-of-work variant scoreboard with a conservative switch rule (`variant_verdict`).
4. Trials feeding the model router flipped feature work to Sonnet "proven cheaper" with no Sonnet feature run (cross-class pooling): router feeding is now off unless a designed model comparison asks for it (`--teach-router`).
5. Trial records were skipped by the real fold (missing from `KIND_ORDER`); the test now goes through `fold()`.

6. **Nothing saved the work of a new project** (container-loss test): the brain never ran boot or checkpoint on "Build …". Now the Stop hook saves every changed project beside the brain to `brain/wip/<session>` and a SessionStart hook tells the next chat how to restore it (`state.autosave`, `state.restore_hints`, `tests/test_wip.py`). **Caveat from Anthropic's docs: repository hooks do not load in a cloud session with two repositories attached**, which is the owner's setup; see Needs you.

In the test itself (rows kept, marked `excluded`):
1. A plan that did not name the type of `today`.
2. A grader rejecting a total written as text.
3. Research grader blind to PDFs.
4. Research grader reading an honest rejection of an outside figure as a fabricated rate.
5. Research grades changing between runs (live pages): pages now cached so every arm is graded on the same copy.
6. Bot-wall pages served with HTTP 200 counted as the page; the PMC copy of a paper was not accepted as primary.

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

## 5. Needs you (draft)

1. **Make the save-and-restore hooks run in two-repository chats.** Anthropic's docs say a cloud session with several repositories loads no repository's `.claude/settings.json` hooks. A setup script can write user-level files, which do load. Proposed setup-script lines (to approve in the environment's settings, or on a card I can raise): write `~/.claude/settings.json` with a Stop hook `python3 /home/user/Claude-Brain/.claude/hooks/session_end.py` and a SessionStart hook `python3 /home/user/Claude-Brain/.claude/hooks/session_start.py`. Check it worked: in a new two-repository chat, ask "is there a brain/wip branch in the project?" after one turn that changed a file. Whether user-level hooks load in a two-repository session is not documented; this check settles it.
2. Merging tonight's work into `main` needs the owner's override label (kernel files changed).
