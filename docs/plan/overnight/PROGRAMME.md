# Overnight programme, 5 December 2026

The owner asked at 00:57 UTC for the most comprehensive test of the brain ever run on something like it: test every part, research everywhere, experiment and compare, change things as we test, design modes so the brain beats plain Claude Code in every situation (above all long projects and research), and deliver a plan in three versions, with the base of the improvements built from 8 a.m.

## Clock (decision D-19)

The owner is in Miami (US Eastern, UTC-5 in December).

| Milestone | UTC | Miami | What is delivered |
|---|---|---|---|
| v1 | 11:00 | 6 a.m. | What works and what does not, with evidence; modes design; learning-system design; the plan |
| v2 | 13:00 | 8 a.m. | Plan refined by confirmation runs; **building the base starts automatically** |
| v3 | 15:00 | 10 a.m. | Final polished plan; base under construction |

Each version is a file in this folder (`PLAN-v1.md`, `PLAN-v2.md`, `PLAN-v3.md`) and the same content as a page the owner can read on his phone.

## What the request asks for (requirements ledger)

| # | Requirement | Done when |
|---|---|---|
| R1 | Test every single part of the brain | Every command, skill, agent, hook, memory and learning path, contract and doc has a test result in `RESULTS.md` |
| R2 | Research comprehensively: Anthropic, forums, the internet, Hugging Face | Memos in `docs/research/round5/` with sources, each ending in testable hypotheses |
| R3 | Test what was researched | Each top hypothesis has an experiment with a recorded verdict |
| R4 | Be experimental: try different things and compare | Paired experiments with variants, pre-registered, in `EXPERIMENTS.md` |
| R5 | Tests must be great, so we know what works | Graders audited (pass reference, fail null), noise measured with A/A, n reported, verdict rules fixed in advance |
| R6 | Change things as we test | Improvements that win are kept on the branch, with the evidence |
| R7 | Know what works and what does not by 6 a.m. | v1 has a works / does not work / unproven table |
| R8 | Modes: act differently by request; not always helpers | Modes design in the plan, with the evidence for each mode |
| R9 | Better than plain Claude Code, always: quick chats, other repos, long projects (3D game, web app, phone app, website, statistics, research) | Each situation has a task in the test suite and a measured result against plain |
| R10 | Amazing at research | A research mode tested against plain on cited-research tasks |
| R11 | Plan v1 by 6, v2 by 8, polished final by 10 | Files and page published at the milestones |
| R12 | Start building the base at 8 a.m. even if he is asleep | Base work committed on the branch from v2 onward |
| R13 | Use everything we have as a base | The plan builds on the existing engine; nothing deleted without evidence |
| R14 | The machine-learning and constant-learning system fully works and is comprehensive: research, test and compare many ML approaches; learn in the background from everything we do as training data; constantly improve | Learning memo in `docs/research/round5/`; every learner tested offline on recorded data and compared against simple baselines; the capture pipeline proven to record every session, trial and outcome (tonight's trials included) without the session having to remember; a design in the plan with what each learner decides and the evidence it needs |

## How the night runs

| Phase | UTC | Work | Owner of the work |
|---|---|---|---|
| 0 Setup | 01:00–01:30 | This file, decisions, checkpoints, briefs | lead |
| 1 Research | 01:15–04:30 | Four cited memos: Anthropic and Claude Code; community frameworks and forums; papers and Hugging Face; machine learning for agent harnesses | researcher helpers |
| 2 Unit audit | 01:15–03:30 | Every command run on fixtures; coverage; mutation testing (does the suite catch seeded bugs?); output size and time per command; fault injection (missing, corrupt, concurrent state) | lead |
| 3 Behaviour tests | 02:00–04:30 | Headless Claude Code trials (`claude -p`), arms plain / core / full on a task suite covering every situation in R9, including a two-session continuation | whole-brain test helper's runner, lead |
| 3b Learning system | 02:00–09:00 | Audit capture and every learner; replay recorded data; compare learners with baselines; make capture automatic; feed tonight's trials in as training data | lead and one builder |
| 4 Experiments | 03:00–09:30 | Variants from research hypotheses, compared against the current brain and plain | lead and up to two builders |
| 5 Plan v1 | 09:30–11:00 | Results, modes design, roadmap | lead |
| 6 Confirm and refine | 11:00–13:00 | Re-run close calls with more trials; test the modes prototype | lead |
| 7 Build the base | 13:00 onward | Modes router and the winning changes, behind tests | lead and builders |
| 8 Polish | 13:00–15:00 | v3 final plan | lead |

## Rules that keep the results honest

1. Pre-register each experiment (hypothesis, metric, tasks, arms, decision rule) in `EXPERIMENTS.md` before its first trial.
2. Same model and effort in every arm of a comparison. Screening runs may use a cheaper model; a verdict that goes in the plan is confirmed on the owner's model (Opus) where the budget allows, and the plan says which model each verdict rests on.
3. A/A noise run before reading any A/B difference. Report n every time; fewer than 8 paired tasks is never "proven".
4. Graders are deterministic where possible; any judged grade (research quality) uses a fixed rubric, blinded arm labels and a check of every cited source that the grader can reach.
5. Infrastructure failures are re-run, not counted.
6. Cost is tracked per trial. Budget for live trials: about $400 at list price by v1, re-planned at v1. At most four helpers or trial processes at once, because running out of the usage window would stop the whole night.
7. Nothing is deleted from the brain; losing changes are reverted, not erased.
