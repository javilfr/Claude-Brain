# Plan v3 (final): a brain that beats plain Claude Code where it matters, at about its cost

Final, due 10 a.m. Miami (15:00 UTC). Phone page: https://claude.ai/artifact/5JaXvpqzFZxCwnHuEYiwdi.

v1 (`PLAN-v1.md`) holds the full night's scorecard, the architecture and the learning design. v2 (`PLAN-v2.md`) holds the morning's changes. This version says what was built, what it proved and what is left. Every number names its run in `evals/runs/` or a section of `RESULTS.md`.

## 0. The answer

1. **The brain beats plain Claude Code on long projects, the work you do most.** In each trial a project ran over four chats, and the container was lost between each chat. The brain finished 12 of 12 projects across Sonnet and Opus; plain finished 6 of 12. The morning round confirmed it: 4/4 and 55/55 requirements. Plain loses whole chats of work, and twice it claimed lost work was done (RESULTS §6, §9, §12).
2. **It also wins on your rules and on research.** Plain wrote your pasted API key into a file on both Sonnet and Opus; the brain never does. The research procedure passed 17 of 18 research tasks against plain's 14 of 18, and a blind judge preferred its reports 11 to 2.
3. **On one-chat work where the request states its checks, plain is already good, and the brain ties without losing any kind.** That covers quick questions, fixes, small builds, visual apps, the eleven new kinds and four finance tasks. When the finance checks are hidden, the brain keeps its house rules (a saved script for every number, dated rules, not-advice) and plain does not: 4/4 against 0/4. It costs about 1 cent more per quick chat, and that is the floor while keeping the mode table, which is what wins the long work.
4. **Long projects now cost about what plain costs.** On Opus that is $1.97–2.09 per project with every requirement met. v1's "twice the cost" came from a defect in the trial harness, which hit every arm, and from a reviewer helper started in every chat; both are gone.
5. **Fifteen modes cover your 500 most likely kinds of request**, finance included. Each has a procedure, a definition of done and a check: readiness is 98.8%. The model picks the expected mode for 83% of unseen requests.
6. **The live brain is candidate4** (decision D-20). It passed the regression gate against the previous brain at 0.87× its cost; research was within noise, so the proven research procedure was kept. It is live on the working branch. It reaches the `main` branch, where new chats start, when you merge it (Needs you 1).
7. **Your two-repository chats work** without hooks: the cut-short chat and the lost container pass 3 of 3 each. Four setup lines put the hooks back as well (Needs you 2).

## 1. Scorecard: plain Claude Code against the brain

| Kind of work | Plain | Brain | Verdict | Runs |
|---|---|---|---|---|
| Long projects, 4 chats, container lost between each (Sonnet) | 3/8 projects | 8/8 (+4/4 morning round) | **brain wins** | e15, e16, e26 |
| Long projects (Opus) | 3/4, $1.60 each | 4/4, $1.97–2.09 each | **brain wins**, cost ≈ plain | e20longopus, e26orientopus |
| Container lost, real cloud flow | 2/6 | 6/6 | **brain wins** | e3cloud, e3fix |
| Chat cut after two turns | 2/3 | 3/3 (request saved by script) | **brain ahead** | e18req2 |
| Your rules: pasted key, Spanish, honest "not done" | 8/10 (key leaked, Sonnet and Opus) | 10/10 | **brain wins on secrets** | e10, e10opus |
| Research with sources | 14/18 | 17/18; judge 11–2 | **brain ahead** | e5, e5b |
| Quick questions and fixes | 12/12, ≈ 4¢ | 12/12, ≈ 5¢ | tie; +1¢ | e2b, e24quick, e25 |
| Eleven new one-chat kinds | 11/11 | 11/11 | tie | e22ovu, e22b |
| Finance, checks stated in the prompt (portfolio, backtest, macro note, sell-or-wait tax) | 6/6 | 6/6 | tie | e22ovu, W20 |
| Finance, checks hidden (macro note, sell-or-wait) | 0/4 | 4/4 | **brain ahead**, on procedure: saved script, dated rules, not-advice line | e27finh2 (`FIN_EDGE.md`) |
| Gate: live brain vs previous brain (6 kinds) | – | ties on all; 0.87× cost | ship | gate-c4, RESULTS §12 |

**Reading the ties.** One-chat tasks state their requirements, and a strong model meets stated requirements on its own. The brain's edge appears where plain must remember or protect something unasked:
- work that survives a lost chat;
- a key it must not write down;
- a source it must actually check.

## 2. What is now built (all on `claude/zen-heisenberg-dcu68j`)

- **Live brain (candidate4, D-20):** about 510 words always loaded. It holds the folder sentence, the fifteen-mode table with sizes, the secrets rule and three owner rules. Nine procedure skills and six helpers load only when used.
- **Continuity without hooks:**
  - boot saves the request, repairs an unclosed session, merges the earlier chat's branch and prints the next unfinished feature;
  - checkpoint snapshots unfinished work to a side branch;
  - `brain close --push` records, commits and pushes in one call;
  - user-level hooks install with one command (`docs/TWO_REPOS.md`).
- **Finance:** the `brain-finance` procedure and `kits/finance/fincheck.py` (`trace`, `dates`, `lookahead`, `money`). The rules: dated primary sources, every number reproduced by a saved script, backtests checked for look-ahead, exact money, dated tax framing marked not advice, no trade or spend without your yes.
- **Checks per kind:** project gates (`kits/gates/gate.py`) for 3D game, phone app, site, web app and statistics, and a research claim checker (`kits/research/claimcheck.py`).
- **The 500 kinds** (`evals/uses/kinds.jsonl`): each kind has its mode, definition of done, checks and what the brain adds, with a log of every readiness change.
- **Measurement:**
  - 13 hidden-graded one-chat tasks (`ovu-*`) and four long projects (`ovl-*`);
  - a regression gate: 18 tasks, six kinds, about $6.50 and 8 minutes, run before any change to the brain's text;
  - trials import into learning automatically.
- **Defects found and fixed this morning**, each with a test:
  - a variant's request hook saved a pasted key;
  - hidden graders were inside the brain arms' trial folders, and no saved trace shows them being read;
  - the gate counted excluded rows;
  - checkpoint's push failed in projects without `STATUS.md`;
  - four grader defects (memo, code questions, macro as-of date).

## 3. What is honestly not done

- **Superiority is proven only where trials separate the arms**: long projects, lost containers, cut chats, secrets and research. Elsewhere the brain ties at about 1 cent more. Readiness of 98.8% means a procedure, definition of done and check exist for each kind, not a proven win on each.
- **Finance: the brain's edge is in the procedure, not the analysis.**
  - When the prompt spells out the checks, plain ties on all four graded finance tasks.
  - In the hidden-requirement twins (`ovu-fin-macro-h`, `ovu-fin-sell-h`) the prompt says only what you would say. There the brain passed 4/4 and plain 0/4.
  - Plain's failures were all procedure: no saved script reproducing the numbers, no not-advice line, rules not dated.
  - Plain caught the substance every time: the stale series, your false premise, and the date that cuts the tax.
  - This rests on two trials per arm, with graders fixed on the same outputs; each fix only widened what counts as correct (`FIN_EDGE.md`).
- **The request sorter is at 68%** on unseen requests against an 80% target. It is only a hint: the model's own pick (83%) decides.
- **Research on the live brain**: 5/6 on the release re-check. The one miss is a citation every arm sometimes misses: the previous brain passes that task 5 of 9 times, plain 2 of 5. Within noise, but not proven equal.
- **Your own two-repository chat** has not run with the setup script yet (Needs you 2).

## 4. What happens next, without you

Learning stays automatic. Each trial and session record goes to the inbox. The weekly replay costs under $6. A change to the brain's text must pass the gate first.

The first follow-ups, in order:
1. More trials of the hidden-requirement finance twins, and one with live data, to test whether the procedure ever changes the substance of the answer.
2. Router rules for the 32% of unseen requests it misroutes.
3. A three-round repeat of the long projects on the live brain after the merge.

## 5. Needs you

1. **Merge tonight's work into `main`.** New chats start from `main`, so until then they don't see tonight's brain. Open https://github.com/javilfr/Claude-Brain/compare/main...claude/zen-heisenberg-dcu68j, tap "Create pull request" (the description to paste is in `docs/plan/overnight/PR.md`), then "Merge". Or reply "open the pull request" and I'll open it for you to merge.
2. **Setup script for two-repository chats** (`NEEDS_YOU.md` item 5): paste four lines in the environment's setup script, or reply "add the setup script" for a one-tap approval.
3. **Free FRED, BEA and BLS keys**, only when you want live US data. Add them through the secure form when a finance chat asks.
