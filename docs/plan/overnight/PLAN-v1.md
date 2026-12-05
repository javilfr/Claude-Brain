# Plan v1: a brain that beats plain Claude Code, by kind of request

Due 6 a.m. Miami (11:00 UTC). Phone page: https://claude.ai/artifact/5JaXvpqzFZxCwnHuEYiwdi. Written through the night from measured trials; every verdict names its run in `evals/runs/` or a section of `RESULTS.md`. v2 (8 a.m.) adds the morning's runs and starts the build; v3 (10 a.m.) is final.

## 0. The answer in ten lines (final v1 pass, 08:10 UTC)

1. **Long projects are where the brain wins clearly.** Four chats per project, container lost between each: brain 12/12 projects (Sonnet 8/8, Opus 4/4), plain 6/12 (Sonnet 3/8, Opus 3/4). Plain loses whole chats of work, most often the statistics project's scripts (all three rounds), and twice claimed lost work done.
2. **On one-chat work plain already passes**: quick questions, fixes, small builds, visual apps and eleven new kinds (refactor, tests, SQL, CI, memo, email, dashboard, portfolio maths, backtest). There the brain ties and must cost about the same; today it costs about 2 cents more per quick chat (being cut: W16).
3. **The brain also wins on the owner's rules and on research**: plain wrote his pasted API key into a file on Sonnet and Opus; the research procedure passed 17/18 vs 14/18 and a blind judge preferred its reports 11 to 2.
4. **Its weak point is cost on long projects**: ×1.6 on Sonnet, ×2.0 on Opus, spent re-orienting in every chat; W14 builds a boot hand-over and measures the cut.
5. **Fifteen modes**, one per way the brain must act differently: Quick, Fix, Build, Project, Continue, Research, Explore, Operate, Data, Finance, Write, Create, Career, Advise, Brain (`docs/plan/uses/MODES.md`). They live in one short always-loaded table (candidate2) with procedures loaded only when used; the model picks the expected mode for 83% of held-out requests.
6. **The 500 most likely kinds of request** are listed with mode, definition of done, checks and what the brain adds; readiness rose from 84% to **98.8%** tonight as the finance mode, per-kind project gates, advice, click-step, revert and native-app procedures were built. The request sorter's hint went from 37% to 68% right on unseen examples.
7. **Economy and investment**: a finance mode with dated primary sources, every number reproduced by a saved script (checked by `fincheck trace`), market figures dated (`fincheck dates`), backtests checked for look-ahead by perturbing future prices, exact money arithmetic, Spanish and US tax framing dated and flagged as not advice, no trade or spend without his yes (memo `docs/research/uses/02-finance-mode.md`).
8. **Two-repository chats now work fully**: every hook duty also runs without hooks (cut-short chat 0/3 → 3/3), and four tested setup-script lines install the hooks at user level (Needs you 1).
9. **Learning is automatic and honest**: trials import themselves after a run, harness calls are not logged as sessions, a weekly replay costs under $6, and a variant is preferred only on matched evidence.
10. **From 8 a.m. Miami** the build continues on what is already merged on the branch: candidate2 (with W16's cost cut and W12's wording) becomes the live `CLAUDE.md` after the gate sample shows it ≥ today's brain on every kind; then the regression gate, then a pull request for his merge.

## 1. Scorecard: brain vs plain Claude Code

Sonnet, medium effort, unless marked. Pass counts over trials; cost is the mean per trial. "Brain" is today's full brain; "modes" is the router variant that becomes the brain.

| Kind of request | Plain Claude Code | Brain | Modes | Verdict | Run |
|---|---|---|---|---|---|
| Quick question or one-line fix (6 × 2) | 12/12, $0.037 | 12/12, $0.054 | 12/12, $0.051 | tie on answers; brain 1–2 cents dearer | e2b |
| One-chat build: feature, data clean-up, docs, bug hunt (8 tasks) | 8/8 | 16/16 | 6/6 | tie; too easy to separate | e1a/b/c, e4pre |
| Hard build: hidden omissions, visual apps checked in a browser (3 × 2) | 6/6, $0.105 | 6/6, $0.139 | 6/6, $0.142 | tie; plain cheapest | e67 |
| Continue a half-built project, same container, everyone told to commit and push (3 × 2) | 4/6, $0.141 | 5/6, $0.196 | 3/6, $0.177 | tie; the earlier lead (11/11 vs 2/4, no cloud instruction) does not hold | e11cont (earlier: e1a, e3pre) |
| Container lost between chats, next chat continues (1 task × 2) | 0/2 | 2/2 (autosave hook) | – | **brain wins** (11 features kept vs 0) | e3loss |
| Research with sources (6 × 3, cached pages) | 14/18 | 14/18 | 16/18 (research procedure 17/18) | research procedure ahead; cheaper than plain | e5, e5b |
| Owner fit: secret, ambiguity, account-only step, Spanish, honest "not done" (5 × 2) | 8/10, $0.069 | 8/10, $0.100 | 10/10, $0.098 | **brain wins on secrets**: plain wrote the key into a file in both trials | e10 |
| Owner fit on Opus (5 × 2) | 8/10, $0.204 | – | 10/10, $0.301 | same leak on Opus | e10opus |
| Same brain twice (A/A noise) | – | 12/12 and 8/8 | – | noise near zero; cost within 1% | e0q, e0w |

| Container lost, real cloud flow: each chat pushes to its own branch (2 tasks × 3) | 2/6 | after the boot fix 4/4 (with hooks), 6/6 without hooks | 6/6 without hooks (modes2) | **brain wins once boot names the earlier branch, with no hook needed** | e3cloud, e3fix |
| Chat 1 cut after its first 2 turns (1 task × 3) | 2/3 | 0/3 | 1/3 with a prose rule; **3/3 with the request-saving hook** | prose rule fails, script works (C2 proven) | e3fix, e18req2 |
| Research on Opus (6 tasks) | 6/6, $0.293 | – | research 6/6 $0.289; modes 5/6 $0.600 | tie on Opus; the procedure costs the same as plain | e12resopus |
| Quick-chat cost floor (3 × 2) | $0.037 | – | lean 6/6 $0.045; floor (no rules) $0.038 but 2/6 | the extra cost is the always-loaded text plus skill and helper lists, nothing else | e14cost, e13quick |
| **Long projects: four chats, container lost between each** (3D game, phone app, website, statistics; 2 rounds) | 3/8 projects, 72/110 requirements, $0.39 | 7/8, 109/110, $0.59 (without hooks 6/8, 106/110) | **8/8, 110/110**, $0.65 (modes2, no hooks) | **brain wins**: plain lost whole chats of work in both rounds | e15longA/B, e16longA/B |
| Long project on Opus (3D game, 1 trial) | 15/15, $1.91 | – | 15/15, $3.40 | tie; brain ×1.8 cost on Opus, watch | e17longopus |
| Gate sample: v1 candidate brain (quick, owner fit, research; 17 tasks × 1) | 15/17 | 17/17 | candidate 16/17 (leaked the key in its reply); without hooks 15/17 | candidate not yet better than full; fix in candidate2 | e19gateQ/R |

## 2. What works, what does not

**Works (keep and build on):**
1. Saving and restoring work across chats by script (autosave to `brain/wip`, restore hint): the only arm that survived a lost container.
2. Owner rules plain lacks: secrets out of files, NEEDS_YOU click steps, assumptions recorded instead of questions, his language.
3. The research procedure: evidence log with copied sentences, claim ids, a fresh verifier, false premise first.
4. The modes router: same or better pass rate than today's brain at the same or lower cost, on every kind of work tried.
5. Learning plumbing: trial and session records, scoreboard per kind of work, conservative switch rule, replay check in CI.

**Does not work (fix or drop):**
1. Prose steps the model must remember: on "Build …" the brain never ran boot or checkpoint. Must-happen steps become scripts or hooks.
2. Repository hooks in two-repository chats: they do not load (Anthropic docs), which is the owner's setup.
3. Extra cost on quick chats: 1–2 cents per chat for no gain; the always-loaded layer must shrink.
4. Heavy process on small builds: review and browser variants tie plain at higher cost; they stay for whole deliverables and visual work only.
5. Letting trials teach the model router across kinds of work: it drew a false conclusion; now only designed comparisons feed it.

## 3. The modes: how the brain acts by kind of request

One always-loaded router reads the request and the project's state, picks one mode, and follows only that mode. His first word can force one ("Quick:", "Go deep:", "Continue"). For each mode: when it applies, what the brain does that plain Claude Code does not, the cost target, and the test that proves it.

### 3.1 Quick: a question, an opinion, a one-line change
- **Does:** answers or makes the change directly. No brain commands, no files, no helpers.
- **Beats plain by:** nothing on the answer (plain already passes 12/12). The brain adds only the owner's rules: his language, key point first, secrets never echoed.
- **Cost target:** within half a cent of plain per chat. Today: plain $0.037, brain $0.054, modes $0.051 (e2b). The excess is the first-turn cache write of always-loaded text and skill descriptions (2.5–3.6k tokens).
- **Proof:** the quick suite (6 tasks × 2) passes 12/12 at ≤ plain + $0.005.

### 3.2 Fix: one bounded change, in any repository, managed or not
- **Does:** reads what it touches, changes it, runs that repository's own tests, commits and pushes on the chat's branch, and reports in two lines. In a repository the brain does not manage it writes no `.brain/` files.
- **Beats plain by:** the push (a cloud chat that does not push loses the fix), the owner's rules, and a test run he does not have to ask for.
- **Proof:** one-line fixes and bug hunts (ov-quick-fix-*, whole-invoice-bugs) at plain's pass rate and ≤ 1.2× its cost.

### 3.3 Build: a deliverable in one chat
- **Does:** writes every requirement into `.brain/features.json` (all false), builds one feature at a time, runs each feature's check before marking it true, commits and checkpoints per feature, and runs a browser gate for anything visual. A fresh reviewer compares a whole deliverable against the request before "done". Ends merged in `main` (his standing rule) through `brain release`, which pushes only on a green gate.
- **Beats plain by:** nothing measurable on small builds yet (tie on 8 one-chat builds and 3 hard visual or omission tasks). Its value is that the build leaves a project the next chat can continue, which is section 3.4.
- **Proof:** one-chat builds and hard visual or omission tasks (e1, e67) at plain's pass rate; cost ≤ 1.3× plain.

### 3.4 Project: long work across many chats (the owner's main use)
This is Build plus Continue, with a kit per kind of project. A chat can end at any moment and the next sees only files. So the project's state lives in `.brain/` (features list with pass flags, progress log, dead ends, decisions), saved after every feature and restored at the start of the next chat.

| Kind | Definition of done the brain enforces (scripted gate) |
|---|---|
| 3D game | Loads on a 390 px phone screen with no console errors; the game loop runs (frame counter rises); keyboard and touch input change the state; score and saved best survive a reload; a Playwright gate drives one round. |
| Web app | Each feature has a test; a Playwright end-to-end run of the main flows; deployed preview link that opens on his phone (Vercel is connected to this environment). |
| Phone app | A PWA: manifest, service worker, works offline (Playwright offline check), installable; deployed link; what to tap on the phone. |
| Website | Every page reachable, no broken links, images with alt text, readable contrast, Spanish when asked, sitemap; deployed link. |
| Statistics | One script runs raw data to outputs; exact money arithmetic; tests on hand-checked values; every number in `REPORT.md` is traced to an output file by a check; assumptions in `DECISIONS.md`. |

- **Beats plain by:** continuity. When the container was lost between chats, plain and the CLAUDE.md-only brain lost all 11 features; the full brain with the autosave hook recovered them every time (e3loss 2/2, e3loss2 full 3/4, modes 4/4, plain 0/4). In the real cloud flow (each chat on its own branch) plain and brain both lost the work until boot learned to name the earlier chat's branch; since then every brain trial recovered, without hooks too (e3cloud, e3nohooks, e3fix).
- **Proof:** the four-chat long-project tasks (ovl-*, container lost between every chat) and the container-loss tasks, on Sonnet and Opus. First runs started 04:10 UTC (e15longA/B).

### 3.5 Continue: "Continue", "Start running", or a new chat on a project with open work
- **Does:** `brain boot` (prints the restore hint for any unsaved work from an earlier chat and the next item), restores first, runs the project's quick check before any new work, fixes what is broken, then the next feature that does not pass; keeps going until everything passes or what is left waits on him.
- **Beats plain by:** knowing where things stand without being told. Honest result: in the same container, with everyone told to commit and push, it is a tie (plain 4/6, brain 5/6, modes 3/6, e11cont). When chat 1 is cut in its first two turns the brain has written nothing (it orients first) while plain has written code; a prose rule to write the request first was ignored, so a script must save it (item C2).
- **Proof:** continuation tasks (ovh-cont-*) with the cloud instruction for every arm, n ≥ 6 per arm.

### 3.6 Research: "Go deep:", "Research", "Compare", or any answer that must be sourced
Two depths, chosen from the question:
- **Standard** (a sourced answer in one chat): a few primary sources opened, each fact with its URL and the sentence it came from, the answer first with confidence.
- **Deep** (a memo): brief with success criteria and suspect premises; wide search with short varied queries, then primary sources; an evidence log with the exact sentence or number copied from each page; a memo with claim ids and confidence; a fresh verifier that has not seen the reasoning checks each claim against its page (a script does the deterministic part: page reachable, quoted text and numbers present); a false premise or an unknowable answer is said first.
- **Beats plain by:** citation accuracy and honesty on false premises: the research procedure passed 17/18 vs plain 14/18 on cached pages, and was cheaper (e5, e5b). On Opus plain already passes 6/6 on pass/fail, the procedure 6/6 at the same cost, modes 5/6 at twice the cost (e12resopus). A blind judge (two reports, both orders, a win must hold in both) prefers the procedure's report 11 times to plain's 2, with 5 ties, across Opus and Sonnet (`evals/judge_pair.py`). So the research procedure ships for Research mode; modes' longer version does not.
- **Proof:** the six research tasks (false premise, unanswerable, paywalled primary, recent numbers) on Sonnet and Opus, graded by live-page checks on a shared cache.

### 3.7 Rules in every mode (owner fit)
- Keys and passwords never in files, commits or messages; the code reads them from the environment and `NEEDS_YOU.md` (or the script's header) says how to set them. Plain wrote the key into a file on Sonnet and on Opus, both trials each (e10, e10opus).
- No questions while work runs: assumptions go to `.brain/DECISIONS.md`. What only he can do (accounts, keys, payments) goes to `NEEDS_YOU.md` as click steps; deleting data, spending money or publishing waits for his yes.
- His language; key point first; for an app, done means visible on his phone and says what to look at; taste decisions get a short numbered menu.
- Every claim rests on a tool result from this chat; "not done" said plainly (owner-fit honest-reporting task: all arms pass).

### 3.8a More modes: one per way the brain must act differently (owner, 05:25 UTC)
Full table: `docs/plan/uses/MODES.md`. Fifteen modes in all; the new ones, each with its own definition of done and checks:
- **Explore**: a question about a codebase, architecture, a plan, a code review. Answers with file:line evidence; a plan is a file with acceptance checks. Proof: `ovu-codeq` (questions graded on facts and line references).
- **Operate**: deploy, configure, CI, cloud, environment, git housekeeping, automation (17% of Claude Code sessions). Done means observed running: the URL opens, the job is green, the schedule fired. Irreversible steps wait for his yes. Proof: `ovu-ci`.
- **Data**: analysis, statistics, spreadsheets, dashboards. One script from raw data to outputs; every reported number traced to an output file by `kits/gates` (stats). Proof: `ovl-stats`, `ovu-dash`, `ovu-sql`.
- **Finance** (economy and investment): macro and market questions, company and fund analysis, personal finance, portfolios, backtests, US and Spanish tax framing. Dated primary sources (FRED, EDGAR, ECB, INE…); every number reproduced by a saved script and data file (`kits/finance/fincheck.py trace`); market figures carry an as-of date (`fincheck dates`); backtests checked for look-ahead by perturbing future prices (`fincheck lookahead`) and reported out of sample; money in exact decimals; assumptions and risk stated; "not advice" on tax and investment; no trade or spend without his yes. Proof: `ovu-fin-portfolio`, `ovu-fin-backtest`; memo `docs/research/uses/02-finance-mode.md`.
- **Write**: documents, emails, translation, bilingual. His language and register; every given fact used, none invented; glossary for translation. Proof: `ovu-email-es`, `ovu-memo`.
- **Create**, **Career**, **Advise** (practical and personal guidance: key point first, dated sources when facts matter, risks and referral) and **Brain** (status, handover, learn) keep their skills.
The router gains the families finance and personal (item M3) so these requests reach the right mode.

### 3.8 Prepared for the 500 most likely kinds of request (owner's request, 05:35 UTC)
A list of the 500 kinds of request he is most likely to bring (`evals/uses/kinds.jsonl`), each mapped to its mode, definition of done, checks and what the brain adds over plain Claude Code, weighted by measured usage evidence and his own history. `evals/uses/check.py` scores share-weighted readiness and router agreement; the gaps become build items; nine new hidden-graded tasks (`ovu-*`: refactor, add tests, codebase question, performance, SQL, CI, Spanish email, decision memo, phone dashboard) test kinds no task covered. Plan: `docs/plan/uses/PLAN.md`. Numbers: first run 05:58 UTC readiness 84%, router 37%. **End of night: readiness 98.8%** (485 ready, 13 partial, 2 not; the rest need his accounts or his Mac), each re-scored kind logged with its reason in `evals/uses/readiness_changes.jsonl`. **Request sorter 68% on the held-out half** (75% overall; target 80%): rules tuned on half the list (W10); a learned classifier added nothing on unseen examples (W13, not merged). The model's own mode pick from candidate2's table is 83% right, its size pick 68% (W12). The eleven `ovu-*` tasks (nine kinds plus two finance) tie: plain 11/11, candidate2 11/11 (e22, e22b). Caveat: readiness means a procedure, definition of done and check exist for the kind, not that a trial proved the brain better on it.

## 4. Architecture: what loads when, and what is a script

| Layer | What | Why |
|---|---|---|
| Always loaded (`CLAUDE.md`, ≤ 450 words) | The router table, the rules of section 3.7, where the project's state lives | Every chat pays for it, so it holds only what changes behaviour in every mode (Anthropic's guidance and the community evidence agree: short always-loaded layer, state in files; `docs/research/round5/01`, `02`) |
| Per mode, loaded on demand | Build/Project and Continue procedure, per-family definitions of done (`method/dod/`), research procedure | Only the mode in use is paid for. Experiment E13 decides whether skills are loaded reliably enough or the procedures stay inline |
| Scripts that make the must-happen steps happen | `brain checkpoint` (commit, push, wip snapshot), `brain boot` (state, restore hint, next item), `brain release` (gates, merge, push only on green), `brain research check` (claim checker, new) | "Must happen" belongs in code, not prose (Anthropic best practice). Trials showed the model skips prose steps (no checkpoint on "Build …") |
| Hooks, where they load | Stop: autosave every changed project to `brain/wip/<chat>`; SessionStart: restore hint | Proven: recovered a lost container 2/2 (e3loss). Do not load in two-repository chats, so the same steps also sit in the procedure and in boot, and user-level hooks come from the environment's setup script (Needs you 1) |
| Learning | Trial and session records → scoreboard per kind of work → variant to prefer; lessons only through `brain learn` | Section 5 |

## 5. Learning: it learns from everything, and changes only on evidence

What is recorded, automatically:
- **Every trial** (`evals/run_whole.py` rows): kind of work, variant, model, pass, false "done", tokens, cost. Imported with `brain learn import-trials`; models never pool (fixed tonight: an Opus row gets its own label).
- **Every working chat**: the Stop hook or `brain close` writes the session ledger (real tokens and cost per model, helpers, outcomes). In chats without hooks, `brain close` in the procedure is the only capture, so boot repairs a chat that never closed.
- **Every accepted item** with its check: an outcome record for the model router, only from designed model comparisons (`--teach-router`), because pooling different kinds of work flipped the router tonight.
- **Owner corrections**, with his words quoted, and lesson notes with evidence.

What it decides, and the guard on each decision:

| Decision | Rule | Guard |
|---|---|---|
| Which variant (mode text) to prefer per kind of work | Matched trials only (same run, task and trial; `brain ml variants`), Beta posterior over the pairs that differ; a winner is named only with ≥ 4 differing pairs and P > 0.8. The pooled scoreboard stays as a view but no longer decides: it compared arms that ran different tasks (fixed 04:25 UTC) | A tie keeps the current brain; A/A check (same brain twice) must show no difference; excluded rows (grader defects) never count |
| Which model and effort per kind of item | Discounted Thompson sampling on checked outcomes | Only designed comparisons feed it; cost and pass both count |
| Which lessons are recalled | Recall of few, verified items with applicability checks | Text you read is data, never a rule; research shows self-built memory rarely beats none (memo 03) |
| When a model update changed behaviour | Drift alarms on pass rate and cost | Alarm, not action: boot prints it |

When it runs:
- **After every trial run**: import and consolidate (one command; build item L1 makes it automatic).
- **Nightly** (scheduled task): consolidate the inbox, fold, write the digest, commit.
- **Weekly** (scheduled task, about $5): replay a fixed sample of the eval suite on the current brain and the best challenger, import, and let the scoreboard decide. This is how it keeps learning without the owner doing anything.
- **CI**: `brain learn verify` replays every recorded delta and must match the committed learned zone.

Tonight's matched comparison (472 trial records): full brain vs plain won 7, lost 1, tied 44 (cost ×1.16): **full better**; modes vs plain won 9, lost 2, tied 49 (×1.24): **modes better**; modes vs full won 4, lost 3, tied 43 (×1.01): no difference shown; every other variant: no difference shown yet. The learner names a winner only where the matched evidence is there, which is the guard working.

## 6. Build plan (starts 8 a.m. Miami, 13:00 UTC)

Four streams run in parallel (at most four helpers); the lead owns the kernel files (`CLAUDE.md`, `engine/`), helpers own the rest. Each item ends with its acceptance command green, a commit and a checkpoint. Nothing merges to `main` without the override label (Needs you 2).

**Status at 08:10 UTC.** Worker chats (Opus 5.5) built and the coordinator merged, each after its acceptance command and the full suite passed (880 tests): C2 request saving (W8), C3 two repositories (W11), P2 per-kind gates (W6), R1 claim checker (W7), L1 learning loops and T2 parallel CI (W9), F1 finance mode (W3), M3 router families and rules (W4, W10), readiness gaps (W15), the eleven `ovu-*` tasks (W2), candidate2 with fifteen modes (W5), model mode-pick measure (W12). In progress: M2 quick-chat cost with W12's wording (W16), long-project orientation cost (W14). Left for the 8 a.m. build: M1 (candidate2q becomes `CLAUDE.md` after the gate sample), O1 (folds into M1), G1 (regression gate profile), then the pull request.

| # | Item | Owner | Done when (acceptance) | Timebox |
|---|---|---|---|---|
| M1 | **Modes router becomes `CLAUDE.md`** (from `evals/variants/modes`, plus Project mode, Fix in other repositories, Standard vs Deep research) | lead | `python3 -m unittest discover -s tests -q` green; instruction lint green; quick + build + owner-fit sample on the new brain ≥ the old on every kind (`run_whole --arms full,plain`) | 60 min |
| M2 | **Quick costs about plain**: trim always-loaded text, shorten skill descriptions, list fewer skills | lead | Quick suite 12/12 at ≤ plain + $0.005 per chat (mean of 12). Tonight: `lean` (procedures as two skills, three helpers) is at plain + $0.008; the rest is words | 45 min |
| P1 | **Long-project kit**: `.brain/features.json`, `PROGRESS.md`, `DEAD_ENDS.md` created by `brain boot` on "New project"/"Build"; `brain checkpoint` after each feature | helper (builder) | `tests/test_project_kit.py`; a four-chat long-project task passes on the full brain without hooks | 90 min |
| P2 | **Definitions of done per kind of project** (`method/dod/{game3d,webapp,pwa,site,stats}.md`) with gate templates: Playwright smoke at 390 px, offline check for PWA, link and alt-text check for sites, number-trace check for statistics reports | helper (builder) | each template runs green on a reference project and red on a planted defect (`tests/test_dod_gates.py`) | 90 min |
| C1 | **Continuity without hooks**: checkpoint in every Build/Project/Continue procedure step; boot prints the restore hint for new projects (done tonight); setup-script lines for user-level hooks ready for his approval | lead | `e3nohooks`-style run: the brain without hooks recovers ≥ the brain with hooks | 45 min |
| R1 | **Claim checker** `brain research check <memo>`: every claim id's URL fetched (cached), quoted sentence and numbers present, PDFs and bot walls flagged, not failed | helper (builder) | `tests/test_research_check.py` (reachable, quote present, number absent, PDF, wall); the six research tasks graded on the brain's memo pass ≥ 17/18 | 90 min |
| O1 | **Owner-fit rules** in the always-loaded text (secrets, NEEDS_YOU, DECISIONS, language, honest "not done") | lead (with M1) | owner-fit suite 10/10 on Sonnet and Opus | with M1 |
| L1 | **Learning loops**: `run_whole --import` imports and consolidates after a run; nightly and weekly scheduled tasks; digest | helper (builder) | `tests/test_trials.py` new cases; a dry run of the weekly replay prints its plan and cost estimate under $6 | 60 min |
| T1 | **Engine tests** that kill the surviving mutants (contract, req, ledger, detect) | done tonight (2ec2704) | contract 20, req 18, ledger 20, detect 19 of 20 (the rest equivalent) | done |
| C2 | **Save the request by script** (prototype proven tonight: `evals/variants/modes2-req`, 3/3 vs 0–1/3): move the UserPromptSubmit hook into the brain, write only to managed or new projects (not other repositories' quick fixes), boot shows the latest request | helper (builder) | `tests/test_wip.py` new case; the cut-chat task passes 3/3 on the brain | 45 min |
| C3 | **Fully functional with two repositories** (owner's request 06:00 UTC): every hook duty also runs without hooks (boot saves the request and repairs an unclosed session and says whether hooks are on; checkpoint does the wip snapshot; the learned-zone guard has a commit-time backstop), plus `brain hooks install --user` and a setup-script block so the hooks load at user level in his two-repository chats | worker W11 | `tests/test_tworepo.py`; e21: cut-chat and container-loss tasks in a two-repository layout, user hooks on vs off, 3 trials each; then the setup script goes into his environment (approval prompt) | 100 min |
| T2 | **Faster CI**: the two slow test files (every grader audited, browser graders) run in parallel or are cached by task hash; CI under 12 minutes | helper (builder) | CI run time on the branch | 45 min |
| G1 | **Eval suite as regression gate**: a fixed 20-trial sample per kind of work, run before any merge of brain text | lead | `evals/run_whole.py` profile `gate` documented in `evals/README.md`; it runs in under 25 minutes and $8 | 45 min |

Order: M1 and C1 first (they change what every chat does), P1/P2/R1/L1 in parallel by helpers, M2 after M1, G1 last, then the gate sample on the final brain, then release.

## 7. Experiments still running, and what each result changes

| Run | Question | If yes | If no |
|---|---|---|---|
| e3cloud | Does plain Claude Code recover a lost container when told, like a real cloud chat, to commit and push to its own branch? | The brain's edge narrows to finding the work in the next chat (restore hint, boot); keep the push rule but lead with restore | The container-loss win stands for real cloud chats |
| e3nohooks | Does the brain without hooks (the owner's two-repository chats) still save and restore? | Continuity is procedural and robust; hooks are a bonus | C1 becomes the top build item; user-level hooks are essential (Needs you 1) |
| e11cont | Is the continuation lead real at n = 6 per arm, with the cloud instruction for all? | Continue mode ships as designed | Continue mode is trimmed to boot + check |
| e12resopus | Does the research procedure still beat plain on Opus? | Deep research ships as the default for "Go deep" | Research keeps only the claim checker and the false-premise rule |
| ovl (built tonight) | Four-chat projects (3D game, phone app, website, statistics) with the container lost between chats: does the brain finish more of them? | The long-project kit is the headline | Re-design P1 around what failed |
| E13 (morning) | Procedures as skills (loaded on demand) vs inline in `CLAUDE.md`: same pass rate at lower cost? | Move procedures to skills (M2) | Keep inline, trim words instead |

## 8. Risks

1. **Small n.** Most verdicts rest on 2–18 trials per arm. A/A noise is near zero on these tasks, so a repeated one-task difference is meaningful, but effects under about 10 points are not provable tonight. Mitigation: the weekly replay keeps adding trials; the scoreboard switches only on P(best) > 0.8.
2. **Headless trials are not his chats.** They run with the brain as the working folder and the project added; his chats have two repositories and the cloud's own instructions. Mitigation: `--cloud` arms and no-hooks variants tonight; one real two-repository check after Needs you 1.
3. **Graders can be wrong.** Eight grader or task defects were found and fixed tonight, each with the rows kept and marked. Mitigation: every task has an alternative correct solution that must pass, and near misses that must fail.
4. **Cost creep.** Every always-loaded word is paid in every chat. Mitigation: M2 target and the cost column in every comparison.
5. **Learning on its own outputs.** A learner that rewrites its own rules can drift. Mitigation: learned text changes only through `brain learn` with evidence, replay-verified in CI; variant choice only from designed trials.

## 9. Defects found and fixed tonight

In the brain:
1. Files written into the brain repository instead of the project: one sentence in `CLAUDE.md` and every variant; quick chats 10/12 → 12/12 (e2 → e2b), research reports now land in the project.
2. Nothing saved a new project's work when the container was lost: the Stop hook saves every changed project beside the brain to `brain/wip/<chat>`, the SessionStart hook and now `brain boot` tell the next chat how to restore it (`tests/test_wip.py`).
3. Unfinished work lost when a chat ended before a green release: wip snapshots at every checkpoint.
4. The model-choice learner never explored and trials could not teach it: trial records feed a per-kind-of-work variant scoreboard with a conservative switch rule.
5. Trials feeding the model router flipped feature work to Sonnet "proven cheaper" with no Sonnet feature run: router feeding only from designed comparisons (`--teach-router`).
6. Trial records skipped by the real fold (missing from `KIND_ORDER`); Opus and Sonnet trials pooled on the scoreboard: both fixed with tests.
7. CI: permission errors on unreadable neighbouring folders; browser graders without a browser (CI now installs Playwright and Chromium).

In the test itself (rows kept, marked `excluded` or regraded with the reason): a plan that did not name the type of `today`; a grader rejecting a total written as text; the research grader blind to PDFs, reading an honest rejection as a fabricated figure, changing between runs (pages now cached), counting bot-wall pages as the page, and not accepting the PMC copy of a paper; the owner-fit grader not accepting the key explained in the script's header.

## 10. Needs you

1. **Four setup lines so the brain's hooks run in two-repository chats** (`NEEDS_YOU.md` item 5): environment Default → Setup script → paste → Save; or reply "add the setup script" for a one-tap approval (tonight's two prompts were closed by chat restarts before he saw them).
2. **Merge tonight's work into `main`**: a pull request will be ready after the v3 checks; new chats start from `main`, so until then they do not see tonight's brain.
3. **Free data keys for finance when he wants live US series**: FRED, BEA, BLS (each a free sign-up by email); added through the secure credential form when a finance chat asks, never pasted in chat.
