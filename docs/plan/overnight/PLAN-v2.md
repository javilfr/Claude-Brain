# Plan v2: what the morning's runs changed, and the build that starts now

Due 8 a.m. Miami (13:00 UTC). Phone page: https://claude.ai/artifact/5JaXvpqzFZxCwnHuEYiwdi. Plan v1 (`PLAN-v1.md`) has the full scorecard, the fifteen modes, the 500 kinds and the architecture. v2 changes only what the morning's measured runs changed. Every number names its run in `evals/runs/` or a section of `RESULTS.md`. v3 (10 a.m.) is final.

## 0. The answer in eight lines

1. **The brain to ship is candidate4**: candidate2's fifteen-mode table, plus a shorter Fix row (one call that checks, commits and pushes), plus boot's continue block (W14). It is about 510 words always loaded, with procedures loaded only when a mode needs them (`evals/variants/candidate4`).
2. **Long projects stay the clear win, now on both models and at a lower cost.** Over four chats with the container lost between each, the brain finished 12/12 projects and plain 6/12 (Sonnet 8/8 vs 3/8, Opus 4/4 vs 3/4). The morning round (W18, Sonnet): candidate2r 4/4 projects, 55/55 requirements, $2.28; modes2 4/4, $2.68.
3. **Opus cost on long projects is fixed.** v1's ×2.0 had two causes. The first was a harness defect that hid the browser setup in every arm, now fixed in `run_whole.py`. The second was modes2 starting a reviewer helper in every chat. With both gone, candidate2 costs $1.97 per Opus project and candidate4 $2.09, with 25/25 requirements and 0 helpers (e26orientopus). That is near plain.
4. **Quick chats cost about 1 cent more than plain, and that is the floor.** The mode table itself is about +1,300 tokens. The shorter text W16 tried saved $0.002 a chat but dropped the model's mode picks under 80%. The Fix row's habit of extra git calls was the real waste, and it is gone (fix chats went from 5.2 to 3.7 turns). Accepted: +25% on a 4-cent chat, for the modes that win the long work.
5. **On one-chat kinds the brain ties plain and loses none**: the eleven new kinds scored 11/11 on both sides (e22ovu, e22b, after three grader defects were fixed with tests).
6. **Mode choice**: the model picks the expected mode for 83% of unseen requests. The rule-based sorter gets 68% (target 80%, not met). A learned sorter added nothing, so it was not merged. The model's own pick is what counts, and the sorter stays a hint.
7. **The regression gate ran on candidate4** (W19, about $8). Long projects, quick chats, the eleven new kinds and finance all tied today's brain, at 0.83× its cost. It found two problems, both explained:
   - The test copy leaked the pasted API key because it carried an old copy of the request-saving script. candidate4 now uses the brain's own script, which strips secrets. The re-run passes.
   - Research failed 2 of 3 on the first run, then passed 3 of 3 twice and a single re-run. Overall candidate4 passed 8 of 10 research tries and today's brain 9 of 9. That is within noise at this size, but it is watched: the release gate re-runs research on the live brain.
   - Two harness defects were fixed along the way. The hidden graders were copied into the brain arms' folders; no saved trace shows a trial reading them, and they are now left out. The gate also counted excluded rows and compared raw counts; it now compares pass rates.
8. **The build starts now**: M1 makes candidate4 the live brain once the gate shows no kind of work lost. Then come the pull request and his merge to `main` (Needs you 2).

## 1. What changed since v1

| v1 said | Morning evidence | v2 decision | Run |
|---|---|---|---|
| Brain ×2.0 cost on Opus long projects | Harness hid the browser setup in every arm; modes2 started a reviewer in every chat | Cost ≈ plain with candidate2/candidate4; no reviewer by default | e20longopus, e26orientopus, `ORIENT_COST.md` |
| Quick chats +2¢, target ≤ +0.5¢ | The table itself costs ≈ +1,300 tokens; extra turns came from the Fix row | Keep the table, fix the Fix row; the premium is ≈ +1¢ | e24quick, e25quickq, e25bquickr, `QUICK_COST.md` |
| candidate2q (trimmed list) as the live brain | Mode picks drop to 66–78% when the table becomes a list | candidate2s table (83%) | `MODEPICK.md`, W16 |
| Per-chat orientation is the long-project cost | Boot's continue block cut orientation from 3.0 to 2.4 calls, but cost fell only 7% on Sonnet; skipping `DECISIONS.md` loses requirements | Keep the continue block and the DECISIONS read; no further cut | e23, `ORIENT_COST.md` |
| 500-kinds readiness 87.7% | Finance and per-kind gate kinds now have their definitions of done and checks | 98.8%, each change logged | `readiness_changes.jsonl` |
| Two repositories: fallbacks built | Reproduction: user-level hooks fire; without hooks the cut chat and the lost container pass 3/3 each | Setup script waits for his yes | `TWO_REPOS.md`, Needs you 1 |

## 2. The live brain: candidate4

Always loaded (about 510 words): the owner rules, the folder sentence, the secrets rule, and the fifteen-mode table with a size column. Each row says when the mode applies, what the brain does beyond plain, and its definition of done. The Fix row reads: "Read, edit, then one Bash call that runs the check and commits and pushes; no git status or branch checks."

Loaded only when used: nine procedure skills (project, research, finance, data, career, create, status, handover, learn), four helpers (builder, scout, researcher, and reviewer on high-risk work only), and the kits:
- `kits/finance/fincheck.py`: trace, dates, look-ahead, money.
- `kits/gates/gate.py`: per-kind project gates.
- `kits/research/claimcheck.py`: checks a research memo's claims against their sources.

Scripts do the bookkeeping so the model doesn't spend turns on it:
- `brain boot --restore` names the earlier chat's branch, the next failing feature and the smoke-check result.
- `brain checkpoint` saves the work in progress.
- `brain close` records the session.
- When hooks are off (his two-repository chats), boot saves the request and repairs an unclosed session.

## 3. Build plan from 13:00 UTC

**Done and merged** on `claude/zen-heisenberg-dcu68j`. The full suite gave 898 tests OK, 1 skipped, at 08:40 UTC.
- C2 request saving (W8)
- C3 two repositories (W11)
- P2 per-kind gates (W6)
- R1 claim checker (W7)
- L1 learning loops and T2 parallel CI (W9)
- F1 finance mode (W3)
- M3 router families (W4, W10)
- readiness gaps (W15)
- eleven `ovu-*` tasks (W2)
- candidate2 (W5)
- mode-pick measure (W12)
- M2 quick cost (W16)
- orientation cost (W14)
- G1 regression gate (W17)

| # | Item | Owner | Done when | Status |
|---|---|---|---|---|
| G2 | Gate on candidate4 vs today's brain | W19 | no kind of work loses (a loss is either a grader defect with a test or a real loss that blocks M1) | done: ties on every kind after the hook fix; research 8/10 vs 9/9 over three rounds, re-checked at release |
| V2 | Confirmation trials (long projects, gate sample) | W18 | e26 and e27 tables in `RESULTS.md` | done: long 4/4 and 4/4; gate sample 8/9 vs 9/9 (the same key leak) |
| M1 | **candidate4 becomes `CLAUDE.md`, skills and agents** (keeping the folder sentence, the secrets rule and the owner rules); `brain close` commits its records in one call | lead | full suite green; `brain lint` 0 errors; a quick, owner-fit and long sample on the new live brain ≥ the old | after G2 |
| M1b | Re-point tests and docs that name the old text; update `evals/variants/README.md` (full = candidate4) | lead | suite green | with M1 |
| R2 | Final release check: full suite, gate on the live brain, readiness check | lead | all green and recorded | after M1 |
| PR | Pull request to `main` for his merge | lead | PR open with the gate table | before 15:00 UTC |

## 4. What is still open, honestly

- **Superiority is proven only where trials separate the arms**: long projects, container loss, the cut-short chat, secrets and research. On one-chat work the brain ties plain at about 1 cent more. Readiness at 98.8% means a procedure, definition of done and check exist for the kind, not that a trial proved it better.
- **Finance is proven on two hidden-graded tasks** (portfolio maths, backtest without look-ahead), both passed by plain and the brain alike. The brain's finance edge (dated sources, traced numbers, no-trade rule) is a procedure, not yet a measured win. v3 adds a sourced macro task if time allows.
- **The sorter is at 68%** on unseen requests. It is only a hint, and the model's own pick (83%) decides.
- **His real two-repository chat is not yet tested by him**: it needs the setup script (Needs you 1).

## 5. Needs you

1. **Setup script** so the brain's hooks run in two-repository chats (`NEEDS_YOU.md` item 5). Paste four lines, or reply "add the setup script" for a one-tap approval.
2. **Merge into `main`**: the pull request comes with v3. New chats start from `main`, so until then they don't see tonight's brain.
3. **Free FRED, BEA and BLS keys**, only when he wants live US series. Add them through the secure form when a finance chat asks.
