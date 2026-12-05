# Modes and families for the 500 kinds (draft v1, 5 Dec 05:45 UTC)

A mode exists only where the brain must act differently from plain Claude Code: its own procedure, definition of done or checks. Each mode is proven by a hidden-graded trial or a router test.

## Modes

| id | When | What the brain does beyond plain | Definition of done (file) |
|---|---|---|---|
| quick | Question, opinion, explanation, one-line change | Nothing extra; owner rules only; cost ≈ plain | method/dod/answer.md |
| fix | One bounded change in any repository (bug, small feature, small refactor, config line) | Runs the repo's own tests, commits and pushes on the chat branch, two-line report; no `.brain/` in unmanaged repos | method/dod/code-change.md |
| build | One-chat deliverable (script, page, small app, document set) | Requirements ledger, one feature at a time with its check, browser gate for visual work, release on green | method/dod/app-or-feature.md |
| project | Long work over many chats (3D game, web app, phone app, website, statistics) | Features file with pass flags, progress and dead-ends logs, checkpoint per feature, per-kind gate | method/dod/app-or-feature.md (+ per-kind gates, item P2) |
| continue | "Continue", "Start running", new chat with open work | Boot, restore earlier chat's branch or wip, smoke check, next failing feature | method/dod/app-or-feature.md |
| research | "Go deep:", "Research", "Compare", a sourced answer | Evidence log with copied sentences, claim ids, fresh verifier, false premise first | method/dod/research-memo.md |
| explore | Question about a codebase, architecture, plan, code review | Answers with file:line evidence; plan as a file with acceptance checks | method/dod/plan.md |
| operate | Deploy, configure, CI, cloud, environment, git housekeeping, automation | Done = observed running (URL opens, job green, schedule fired); irreversible steps wait for his yes | method/dod/automation.md |
| data | Analysis, statistics, spreadsheets, dashboards, scraping | One script raw → outputs; every reported number traced to an output file | method/dod/data-analysis.md |
| finance | Economy and investment: macro and markets, company and fund analysis, personal finance, portfolios, backtests, tax framing | Dated primary sources; every number reproduced by a saved script and data file; assumptions and risk stated; backtests without look-ahead and with out-of-sample; "not advice" framing for tax and investment; no trade or spend without his yes | method/dod/finance.md (new, gap) |
| write | Documents, emails, letters, editing, translation, bilingual work | His language and voice; glossary for translation; word counts; exported file when asked | method/dod/writing-or-translation.md |
| create | Taste decisions: names, icons, palettes, layouts, landing pages | Diverge then a short numbered menu | skill brain-create |
| career | Job search, resumes, letters, interviews, offers | Pipeline across employer job systems, tailoring with evidence | method/dod/job-application.md, skill brain-career |
| advise | Practical guidance and personal decisions (health, travel, purchases, learning, relationships) | Key point first, facts sourced and dated when they matter, risks named, professional referral where due | method/dod/answer.md |
| brain | Status, handover, what did you learn, revert, set up | The brain's own commands | skills brain-status, brain-handover, brain-learn |

## Families (router vocabulary)

Current router (`engine/route.py`) families: software, data, knowledge, language, operations, career. Gaps to add in the build phase: **finance** (economy and investment) and **personal** (advice, learning, health, travel). Until then their kinds are expected to route to the nearest current family and are marked as router gaps.

## Weights for the 500 kinds (sum 100)

From `docs/research/uses/01-usage-evidence.md` (Claude Code: fix 26, write 25, operate 17, plan/explore 14, analysis/prose 13, test 5; chat: guidance 29, information 24, writing 24) and the owner's own history, which weighs most (53 of 55 sessions from a phone; apps, games, sites, statistics, research, career, bilingual documents) plus his 5 Dec request to cover economy and investment fully.

| Family | Weight | Main modes |
|---|---|---|
| software (build, fix, test, refactor, explore) | 34 | build, project, fix, continue, explore, create |
| operations (deploy, CI, config, automation, local machine) | 7 | operate |
| data (analysis, statistics, dashboards, scraping) | 10 | data, build |
| finance (economy and investment) | 10 | finance |
| knowledge (research, documents, plans, audits) | 14 | research, write, explore |
| language (writing, editing, translation, bilingual) | 10 | write |
| career | 5 | career |
| personal (advice, learning, health, travel, purchases) | 7 | advise, quick |
| meta (the brain itself: status, handover, learn) | 3 | brain |
