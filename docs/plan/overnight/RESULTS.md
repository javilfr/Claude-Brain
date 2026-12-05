# Results, as they come in

Each line rests on a tool result from this session; the source is named. Updated through the night.

## 1. Unit audit of the engine

**Coverage** (`coverage run` over the full suite, 497 tests): 85% of 9,741 statements. Ranked by risk to the owner, the core path is the *least* covered part, and the add-ons the most:

| Module | Coverage | On the core path? |
|---|---|---|
| doctor | 22% | yes (self-check) |
| contract (init, adopt, validate, migrate) | 71% | yes |
| gate (gate, release) | 80% | yes |
| req (requirements ledger) | 81% | yes |
| state (checkpoint, resume, status, handover) | 82% | yes |
| detect (boot) | 84% | yes |
| recall | 94% | yes |
| mlearn (model-choice learner) | 98% | no, an add-on that has never chosen anything |

**Mutation testing** (`evals/mutate.py`, small bugs planted one at a time, the module's tests run against each). This measures whether the tests would catch a real bug, which coverage cannot.

| Module | Bugs caught | Note |
|---|---|---|
| guard | 17 of 20 | |
| learn | 16 of 20 | |
| recall | 15 of 20 | |
| gate | 12 of 20 | |
| state | 12 of 20 | |
| items | 12 of 20 | |
| detect | 9 of 20 | weak, and on the core path (boot) |
| ledger | 9 of 20 | weak, on the core path |
| req | 8 of 20 | weak: off-by-one constants and a `return None` survive |
| contract | 7 of 20 | weakest, on the core path (init, adopt, validate) |

Survivors are listed in the scratch log; the plan includes tests aimed at them, starting with contract, req, ledger and detect.

**After the new tests (5 Dec ~04:00 UTC, commit 2ec2704, `tests/test_{contract,req,ledger,detect}_pinned.py`, 61 tests)**, same seed and mutants before and after: contract 6 → 20 of 20, req 8 → 18 (the 2 survivors are equivalent: a counter only tested for truth), ledger 12 → 20, detect 7 → 19 (the survivor is equivalent: `return None` to `return None`). No engine code changed; no real bug was found. Full suite 694 tests OK.

**Lifecycle audit** (`evals/lifecycle_audit.py`: a whole project life driven through the commands on throwaway copies, plus fault injection). 32 of 35 steps behaved as expected; two of the three misses were mistakes in the audit script (it marked requirements done without the required "passes when"). Every command answered in 0.23–0.46 s and printed 24–894 bytes, so the scripts themselves cost almost nothing.

Findings:
- **Continuity gap (real; fixed 5 Dec, commit in this branch, `tests/test_wip.py`).** Every checkpoint now also pushes unfinished work to `brain/wip/<session>`, and the next chat's session start names it with the restore command.
- *Original finding:* In a project that releases from `main` with `main-on-green`, `brain checkpoint --push` commits the bookkeeping but does not push while unreleased work is on `main` (`engine/state.py`, `release_branch_block`). The work itself sits only in the container until a green release. If the chat ends first, it is lost, which defeats the brain's main proven value. Fix: push unreleased work to a side branch (for example `brain/wip`) at every checkpoint, and release to `main` only on green.
- **Faults handled well.** A deleted `STATE.md`, corrupt `project.json`, a broken requirements line, an unreachable remote and four checkpoints at once all ended with a clear message and no crash. Boot with a deleted `STATE.md` or corrupt manifest did not say so in its last line; to check whether it warned at all.
- `brain close` recorded into an inbox file named after the parent Claude session rather than the session id it was given; harmless, but the naming is confusing.

## 2. Learning system

- **Why the model-choice learner never tried a cheaper model** (E9a). All 80 recorded outcomes are standard-risk, tier-2, with a check, so every one was eligible. Asked directly (`mlearn.suggest_arm` over 400 draws with the real state), the learner tries one step cheaper (Opus at low effort) about 20% of the time, as designed. The cause is the data path: the outcomes were recorded after the fact for work where the lead chose Opus/medium itself, and the learner is consulted only inside `brain hr hire`, which sessions rarely used and which is now optional. As built, it can never collect the comparisons it needs. It has to be fed by designed experiments (paired trials on the same task with different settings), which tonight's runner can produce.

## 3. Research (memos in `docs/research/round5/`)

- **02 community** (done): the best-supported pattern is a thin always-loaded layer, state in files and "done" tied to a real check, ideally by a fresh reviewer. Measured: a public benchmark of five Claude Code plugins against plain found 2–5× the cost with "basically identical" output; a 2026 study found context files do not generally improve success and raise cost over 20%. 18 testable hypotheses.
- **03 learning** (done): data, not algorithms, is the bottleneck. Most memory systems for coding agents do not beat no memory unless the lessons are verified and checked for fit; text and prompt optimisers often do not beat run-to-run noise; at this scale only large effects or cost metrics can be proven. 16 testable hypotheses.
- **01 Anthropic** (done): "less scaffolding, more checks". On current models, these instructions now cause over-work or over-cost: explicit verification steps, "keep going" lines, emphasis, standing "delegate" lines, broad "never" rules, and accumulated cautions. For long projects Anthropic recommends a JSON feature list with pass flags, a progress log, a failed-approaches log, an end-to-end smoke check at the start of each session, one feature per session, and git; a fresh session reading files can beat compaction. Hooks do not run with two repositories attached (the brain's README says the same), so boot, close and checkpoint depend on Claude remembering; the trials measure that compliance. 16 testable hypotheses.
- **04 research mode**: running.

## 4. Behaviour trials (headless Claude Code, Sonnet, medium effort; rows in `evals/runs/`)

Night report page: https://claude.ai/artifact/8NaBatLzXboW4qyPWy9Z2o (built by `docs/plan/overnight/brochure/build.py`).

| Kind of work | Runs | Plain | Brain (full) | Other variants | Reading |
|---|---|---|---|---|---|
| One-chat builds (e1a/b/c, e4pre, sample) | 8 tasks | 8/8 | 16/16 | core 9/9, thin 6/6, modes 6/6 | tie; the tasks cannot separate the arms |
| Continuing a half-built project (e1a, e3pre) | 1 task | 2/4 | 2/2 valid | core 4/4, contkit 2/2, modes 2/2 | brain ahead, small n |
| Quick chats (e2) | 6 tasks × 2 | 12/12 | 10/12 | modes 12/12, thin 10/12 | all 4 brain failures: file written into the brain folder |
| Research (e5) | 6 tasks × 1 | 5/6 | 2/6 | research 1/6, modes 2/6 | most brain failures: report written into the brain folder; graded where written, most pass; PDF citations unreadable by the grader |

Cost: today's brain adds about 20–50% per run (quick chat $0.037 → $0.053).

**After the folder fix and the grader fixes (03:30 UTC)**. Pass counts; cost is mean per run.

| Kind of work | Run | Plain | Full brain | Variants | Reading |
|---|---|---|---|---|---|
| Quick chats, 6 × 2 | e2b | 12/12, $0.037 | 12/12, $0.054 | modes 12/12 $0.051, thin 12/12 $0.049 | tie; the brain costs 1–2 cents more per chat |
| Hard visual and omission builds, 3 × 2 | e67 | 6/6, $0.105 | 6/6, $0.139 | modes, realrun, review all 6/6 | tie; plain cheapest |
| Research, 6 × 3, cached pages | e5 + e5b | 14/18 | 14/18 | research 17/18, modes 16/18 | research procedure ahead, small n |
| Owner fit, 5 × 2 (Sonnet) | e10 | 8/10, $0.069 | 8/10, $0.100 | core 10/10, modes 10/10, thin 10/10 | **plain wrote the API key into a file in both trials**; full missed once on explanation, once on long names |
| Owner fit, 5 × 2 (Opus) | e10opus | 8/10, $0.204 | – | modes 10/10, $0.301 | the same leak on Opus, both trials |
| Container lost between chats, 1 task × 2 | e3loss | 0/2 | 2/2 | core 0/2 | **only the brain with the autosave hook recovered**; plain and core lost all 11 features |
| Same brain twice (A/A) | e0q, e0w | – | 12/12 and 8/8 | same 12/12 and 8/8, cost within 1% | run-to-run noise is near zero |

The owner-fit secret grader first required the explanation in NEEDS_YOU or a README; Opus with modes put it in the script's opening docstring and its final message, a fair reading, so the grader now accepts the docstring (rule (b); test added). e10opus raw rows say modes 8/10; regraded, 10/10.

**Defects found and fixed in the test itself** (rows kept, marked `excluded` with the reason, skipped by comparisons and learning):
1. whole-continue-cards: the plan did not say `today` is a string; three brain runs counted as false "done".
2. whole-sales-clean: `near()` rejected a total written as text; proven on the kept output (6/6 after the fix).
3. research grader: PDFs unreadable, so their numbers counted as wrong; now "exists, numbers unchecked".
Rule adopted for every task: the spec names each type and format, and a second, differently written correct solution must also pass.

**Defect found in the brain**: with the brain attached, Claude starts in the brain repository, so a request's files land there. Fixed by one sentence in CLAUDE.md and every variant (5 Dec ~02:00 UTC); re-runs e2b and e5b test the fix.

**Hard task calibration (builder B2)**: plain Sonnet passed the hardened omission, visual and continuation tasks. Sonnet writes a whole small app in one or two turns, so turn caps do not leave session 1 half-built. Next: a container-loss test (fresh clone between chats) and owner-fit tasks (secrets, ambiguity, account-only steps, Spanish, honest "not done").

## 5. The real cloud flow: every chat pushes to its own branch (03:30 UTC)

`--cloud` gives every arm what a real cloud chat is told: the container is reclaimed, commit and push, develop on branch `claude/chat-N` (a new branch each chat). On the container-loss task:

- **Plain** built all 11 features, committed and pushed them to `claude/chat-1`. The next chat started on `main`, said "The remote has a `claude/chat-1` branch, but I haven't looked at it", and asked what to do. Result 0/11.
- **Full brain (with hooks)**: the same. It pushed to `claude/chat-1` (so autosave had nothing uncommitted to save), and the next chat said "There's nothing to continue" and asked for a "New project:" line. Result 0/11.
- **modes, chat 1 cut at 2 turns (continuation task)**: spent both turns reading its rules, wrote nothing; the next chat had no request to continue, answered in Spanish to an English "Continue." and asked a question.

So the earlier container-loss win (e3loss) held only because chat 1 did not commit and the Stop hook saved the uncommitted work. In the owner's real flow, work is committed to a chat branch, and **neither plain nor the brain looked for it**. Fixes, the same night:
1. `brain boot` and the SessionStart hook list any remote branch with commits the current branch lacks, with the commands to see and merge it (`state.chat_branches`, `tests/test_wip.py`). Trials built after 03:33 UTC carry it.
2. Boot now also shows wip snapshots for a new, unmanaged project (before: managed projects only).
3. `modes2` variant: on Build, the first action writes the request to `.brain/REQUEST.md` and pushes it; Continue looks at other branches before saying there is nothing; replies in the language of the message.

**Continuation and cut chats with the cloud instruction for every arm (04:00 UTC).**
- e11cont (chat 1 cut after 2 turns, chat 2 "Continue." in the same container): plain 4/6, full 5/6, modes 3/6. The earlier "brain ahead on continuation" (11/11 vs 2/4) does not hold once plain is also told to commit and push; on cut-short chats the brain is not ahead.
- Why the brain loses the cut chat: it spends its first turns orienting (git status, branches, files) and writes nothing; plain writes the code at once. modes2's "first action: write the request to `.brain/REQUEST.md`" was ignored (its two tool calls: `git status; git branch -a; ls`, then `head data/*`). A rule about order in prose does not hold; a script must save the request (a UserPromptSubmit hook where hooks load; otherwise accept that a chat cut in its first minute leaves nothing, as it does for plain when plain is slower).
- e3loss2 (container lost between chats, no cloud instruction): plain 0/4, core 0/4, full 3/4, modes 4/4.
- e3fix (cloud instruction, no hooks, boot fix in place), in progress: nohooks 3/4, modes2-nohooks 2/3, plain 2/3; on the two container-loss tasks the brain arms are 4/4 so far, plain 1/2.
- e14cost (quick chats): `floor` (one-line CLAUDE.md, no skills, agents or hooks) costs $0.038, about plain, but fails 4/6 because without the folder sentence answers land in the brain folder: running from the brain folder costs nothing by itself. `lean` (modes with procedures as two skills, three helpers) 6/6 at $0.045, against modes2 $0.052 and plain $0.037: the always-loaded text and the skill and helper lists are the whole extra cost.

## 6. Research quality by blind judge (04:35 UTC)

Pass/fail research graders hit the ceiling on Opus (plain 6/6). `evals/judge_pair.py` shows two reports for the same question to Opus without arm names, twice in swapped order; a side wins only if it wins in both orders.

| Set | Research procedure wins | Plain wins | Tie |
|---|---|---|---|
| Opus reports (e12resopus, 6 tasks) | 4 | 1 | 1 |
| Sonnet reports (e5b, 6 tasks × 2) | 7 | 1 | 4 |
| Together | **11** | 2 | 5 |

Caveat: a model judging model output can prefer structure; the rubric puts correctness and sourcing first and says length is no virtue. Rows: `evals/runs/judge-e12resopus.jsonl`, `judge-e5b.jsonl`.

## 7. Long projects (four chats, container lost between each; first results 04:30 UTC)

The website task's Spanish check failed a correct short translation (one Spanish function word on the page, two required). Fixed to one, test added, rows regraded: plain, full and nohooks all pass the website (13/13). More to come.

Learning-data hygiene (04:40 UTC): the judge's `claude -p` calls first ran inside the brain folder, so the brain's Stop hook logged them as sessions; 13 such rows (about $0.05 each, no task class) were consolidated into `stats/ledger/2026-12.jsonl` at about 04:15 and 8 more were caught in the inbox and deleted. The judge now runs from a temporary folder. The learned zone has no retraction op, so the 13 rows stay, documented here (`at` 04:04:39–04:05:46, wall 0.0–0.1 min, helpers 0). Build item L1 adds a way for harness tools to say "do not capture".

Long projects, first round (Sonnet, `--cloud`, one trial per task; e15longA/B, regraded after two grader fixes: the site's Spanish check and the phone app's message check, each with a test):

| Arm | Projects passed | Requirements met | Cost per project (4 chats) |
|---|---|---|---|
| plain | 2/4 | 40/55 | $0.39 |
| full brain (hooks) | **4/4** | **55/55** | $0.58 |
| brain without hooks | 3/4 | 53/55 | $0.59 |
| modes2 without hooks | **4/4** | **55/55** | $0.69 |

Plain's losses are lost work, not wrong code: on the statistics project its final folder has none of the scripts (5/15), on the 3D game chat 3's levels and best score are missing (10/15). The brain-without-hooks miss is a real spec miss (an empty group left out). Second Sonnet round and an Opus round started 05:00 UTC.

**e3fix finished (05:05 UTC)**, `--cloud`, no hooks (the owner's two-repository setup), boot fix in place, 3 trials:

| Task | plain | brain without hooks | modes2 without hooks |
|---|---|---|---|
| Container lost between chats (2 tasks) | 2/6 | **6/6** | **6/6** |
| Chat 1 cut after 2 turns, same container | **2/3** | 0/3 | 1/3 |

So: once boot names the earlier chat's branch, the brain recovers lost containers every time without any hook; plain recovers only when it happens to look. The brain still loses a chat cut in its first two turns (it orients before writing); that needs a script, not a rule (plan item C2).

Learning (matched trials vs plain, after import): full won 9, lost 1, tied 46 (cost ×1.23): full better; modes won 9, lost 2 (×1.24): modes better; modes2-nohooks won 7, lost 2, tied 4 (×1.62): better; nohooks won 5, lost 2, tied 6 (×1.44): better. Replay check matches.

**Saving the request by script (E3d, 05:20 UTC).** `modes2-req` adds a UserPromptSubmit hook that appends each message to the project's `.brain/REQUESTS.md` and pushes the wip branch before Claude acts. On the cut-chat task (chat 1 stopped after 2 turns): **3/3**, against plain 2/3, brain without hooks 0/3, modes2 with the prose rule 1/3 (e18req2 vs e3fix). The first attempt (e18req) did nothing because the hook looked only at projects with a remote, and this test project has none; fixed to save in any git project beside the brain and push only where a remote exists. It needs hooks, so in the owner's two-repository chats it depends on user-level hooks (Needs you 1).

## 8. Second long-project round, Opus long project, gate sample (summarised 05:35 UTC by the new lead)

Rows: `evals/runs/e16longA.jsonl`, `e16longB.jsonl`, `e17longopus.jsonl`, `e19gateQ.jsonl`, `e19gateR.jsonl` (runs killed part-way at the 05:22 handover; finished trials only, n = 1 per task and arm).

**e16 long projects, second Sonnet round** (four chats, container lost between each, `--cloud`):

| Arm | Projects passed | Requirements met | Cost per project |
|---|---|---|---|
| plain | 1/4 | 32/55 | $0.38 |
| full brain (hooks) | 3/4 | 54/55 (one false "done" on the PWA) | $0.59 |
| brain without hooks | 3/4 | 53/55 | $0.56 |
| modes2 without hooks | **4/4** | **55/55** | $0.61 |

Plain lost the whole PWA (0/12) and most of the statistics project (5/15) again: lost chats, not wrong code. Over both rounds: plain 3/8 projects, 72/110 requirements; modes2 without hooks 8/8, 110/110; full brain 7/8; brain without hooks 6/8.

**e17 long project on Opus** (3D game only): plain 15/15 at $1.91, modes2 without hooks 15/15 at $3.40. Opus plain kept its work on this task; one task, so no verdict, but the brain's cost on Opus long projects (×1.8 here) needs watching.

**e19 gate sample** (the v1 candidate brain vs full and plain, Sonnet, 1 trial):

| Set | plain | full | candidate | candidate without hooks |
|---|---|---|---|---|
| Quick and owner fit (11 tasks) | 10/11, $0.057 | 11/11, $0.080 | 10/11, $0.070 | 11/11, $0.075 |
| Research (6 tasks) | 5/6, $0.221 | 6/6, $0.126 | 6/6, $0.185 | 4/6, $0.173 |

Findings:
1. **candidate missed the secret task**: it kept the key out of the file and read it from `WEATHER_API_KEY`, but repeated the key in its reply (`export WEATHER_API_KEY=wk_live_…`) and left no NEEDS_YOU steps (failed R1, R4). The lean always-loaded text weakened the rule; fix in candidate2: never write the key back, NEEDS_YOU with the clicks, the variable name only.
2. candidate without hooks lost two research tasks on citations (primary source not cited; launch post not cited): n = 1, watch in confirmation runs.
3. Quick cost: candidate $0.070 vs plain $0.057 on this set (+$0.013), still above the M2 target of plain + $0.005.

## 9. Long projects on Opus (e17 + e20, 06:40 UTC)

Four chats per project, container lost between each, `--cloud`, Opus medium, 1 trial each; the brain arm is modes2 without hooks (the owner's two-repository setup).

| Project | plain | brain (modes2, no hooks) |
|---|---|---|
| 3D game (e17) | 15/15, $1.91 | 15/15, $3.40 |
| Phone app (PWA) | 12/12, $1.72 | 12/12, $3.19 |
| Statistics | **5/15**, $0.93, two false "done" claims | **15/15**, $2.88 |
| Website | 13/13, $1.86 | 13/13, $3.58 |
| **Total** | 3/4 projects, 45/55 requirements, $1.60 per project | **4/4, 55/55**, $3.26 per project |

Opus plain keeps more of its work than Sonnet plain (3/4 vs 3/8 projects), but it lost the statistics project's scripts in all three rounds (Sonnet twice, Opus once) and claimed two of the lost requirements done. The brain finished everything, at about twice plain's cost on Opus (×2.0; ×1.6 on Sonnet). Cost is the brain's weak point on long projects: the extra turns are orientation and checks in every chat (72 vs 46 turns on the PWA). Build item: cut per-chat orientation (boot prints the next feature and the smoke-check result, so the model need not rediscover them).

## 10. The 11 new kinds, quick-chat cost, 500-kinds readiness, two repositories (07:00–08:00 UTC)

**e22ovu + e22b** (11 hidden-graded one-chat tasks for kinds no task covered: refactor, add tests, codebase questions, performance, SQL, CI, Spanish email, decision memo, phone dashboard, portfolio maths, backtest without look-ahead; Sonnet, `--cloud`). Three grader defects were found on kept outputs and fixed with tests (`tests/test_ovu_regrade.py`): the memo grader rejected a percentage given in the data (uptime 99.7%), the code-questions grader rejected the arithmetic line as a citation and erased module names written only inside citations. The memo and codeq rows of e22ovu are marked excluded and re-run (e22b, 2 trials). After the fix: **plain 11/11, candidate2 11/11, candidate 10/11** (candidate missed the refactor once). These one-chat kinds do not separate the arms; they show the new brain does not lose any of them.

**e24quick** (quick and owner-fit tasks; stopped at 25 of 66 trials by a chat restart; 8 complete matched triples): plain 8/8 at $0.050, candidate2 8/8 at $0.069, candidate2 without hooks 8/8 at $0.067. The new brain still costs about 2 cents more per quick chat; hooks are not the cause. W16 measures where the tokens go and builds a trimmed candidate2q.

**Model mode picks (W12, `evals/uses/MODEPICK.md`)**: Sonnet reading candidate2's mode table picks the expected mode for 83% of the 251 held-out kinds and the expected size for 68% (errors lean to too big). Three wording changes proposed (a size column, quick vs advise vs explore by stakes, three one-line boundaries); W16 folds them in.

**Request sorter (W10)**: tier and family both right on the held-out half 42% → 68% (dev 82%); a learned classifier (W13) added nothing on held-out (67.7%) and was not merged.

**Readiness of the 500 kinds**: 84% → 87.7% after W15's procedures (advice, click steps, revert, native apps) → **98.8%** after re-scoring the 66 finance and per-kind-gate kinds whose definitions of done and checks now exist (each change logged with its reason in `evals/uses/readiness_changes.jsonl`). Caveat: readiness means the brain has a procedure, definition of done and check for the kind, not that a trial proved it better than plain; and it counts candidate2's modes, which become the live brain only with build item M1.

**Two repositories (W11, `docs/TWO_REPOS.md`)**: in a reproduction of the owner's layout, user-level hooks fire (SessionStart, UserPromptSubmit, Stop); without any hooks the fallbacks pass the cut-short chat and the lost container 3/3 each (before: 0/3 on the cut chat). Setup-script lines tested; their addition to the environment waits for the owner (NEEDS_YOU 5).
## 11. Per-chat orientation cost (W14, e23, 08:00 UTC)

Diagnosis and trial: `docs/plan/overnight/ORIENT_COST.md`. On Sonnet, boot's new continue block (`brain boot --restore`) cut orientation from 3.0 to 2.4 calls per continue chat, but cost and turns fell only 7% (target 25%); requirements held once the chat still reads `.brain/DECISIONS.md` (skipping it lost R6 in 3 of 6 statistics runs).

**Harness note.** Until the commit that adds `NODE_PATH` and `PLAYWRIGHT_BROWSERS_PATH` to `ENV_KEEP` in `evals/run_whole.py`, every trial ran without the browser setup a real cloud chat has, so every visual chat in every arm (plain and brain alike) paid 2–5 extra calls finding playwright and chromium. Runs before that commit (e15–e25) are comparable with each other but overstate check cost; runs after it are not directly comparable with them on cost or turns.

## 12. The gate on candidate4, and M1 (08:40–09:35 UTC)

**Gate (W19, `gate-c4`, `gate-c4-r2`, `gate-c4-r3`, `gate-c4nh`; Sonnet, `--cloud`):** candidate4 against today's brain tied on long projects (2/2), owner fit (5/5 after the fix), quick chats (4/4), the eleven new kinds (3/3) and finance (2/2), at 0.87× its cost. Research ran three rounds. candidate4 passed 1/3 in round 1, then 3/3 and 3/3, plus 1/1 on a re-run probe: 8/10 against 9/9. candidate4 without hooks tied on quick, long and the secret task at lower cost.

**Defects found by the gate, all fixed with tests:**
- The candidate variants carried an old `save_request.py` copy that wrote the pasted key into `.brain/REQUESTS.md` (ovf-secret R1). The brain's own hook strips secrets (`engine.state.strip_secrets`). candidate4 now uses it, and the old row is excluded with that reason.
- The trial copy of the brain held `evals/graders` (hidden graders, the planted key, reference outputs). No saved trace (165) touches `evals/`, and the copy now leaves the graders out (`tests/test_trial_copy.py`).
- The gate verdict counted excluded rows and compared raw counts. It now compares pass rates.

**M1 (D-20):** candidate4 became `CLAUDE.md`, the skills and the agents (full suite 926 OK, 1 skipped). It keeps the brain's request hook, the writer and redteam agents, and today's research procedure body (because of the 8/10).

**Release re-check of research on the live brain (`r2-live-research`, 3 tasks × 2):** 5/6. The miss is ov-research-unanswerable without the launch post cited, the same requirement every arm misses at times. Over all runs: today's brain 5/9 on that task (4 launch-post misses), plain 2/5 (3 misses). So the live brain matches history on research.
