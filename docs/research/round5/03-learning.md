# Round 5 / 03: Learning for a harness with a fixed model (research memo, 2026-12-05)

Viewpoint: ML/continual-learning researcher for a stdlib-only, no-GPU, no-fine-tuning harness (model reached through Claude Code).
Labels: [SRC] read this session on the page cited (abstract page unless noted). [SEC] seen only in a search snippet or secondary write-up. [EST] my arithmetic or judgement, with the method shown. [OLD] already in round2 memos; cited there, not re-fetched.
Tooling note: this session had no code execution, so every number marked [EST] is hand arithmetic and should be re-run before trusting it.

## 0. Answer (confidence: medium-high on direction, low on any effect size for this brain)

1. The 2026 evidence says the learnable harness-level gains are mostly in cost, steps and time, and in warnings about non-standard repo practice. Gains in pass rate from learned text are small, often not distinguishable from run-to-run noise, and sometimes negative. Plan for "same pass rate, fewer tokens/turns" and treat any pass-rate gain as a bonus that needs a paired test.
2. The binding constraint is data, not algorithms. The brain already has hierarchical discounted Thompson sampling, IPS, drift charts and credit assignment (engine/mlearn.py; memory/ml_config.json). With 79 checked outcomes on one arm none of that can act. The highest-value learning work is manufacturing verifiable, labelled, paired data (replaying the brain's own past tasks across arms and with/without a lesson), not new estimators.
3. Every automatic text-edit learner (GEPA-style, skill optimisers, template generators) must beat a selection-only null before acceptance. Recent work shows best-of-several selection on at most 30 tasks produces gains as large as the reported ones with no real change (arXiv 2610.37201 [SRC]). The lost template A/B is consistent with this and with the AGENTS.md literature (2602.11988 [SRC]).
4. Memory systems for coding agents mostly fail to beat no-memory when they must build and retrieve experience themselves (VibeMemBench: 11 of 12 pairings, 2609.23570 [SRC]); verified experience injected directly helps by 1.1 to 4.5 pp. So retrieval of few, verified, applicability-checked items, with pointers to raw episodes, is the design; large lesson stores are not.

## 1. What works for harness-level learning (numbers, setting, source, date)

### 1.1 Context/playbook learning without weights
- ACE (arXiv 2510.04618, Oct 2025) [OLD, numbers from round2/01]: AppWorld +17.0 pts (42.4 to 59.4); context collapse (18,000 tokens at 66.7 rewritten to 122 tokens at 57.1). Needs external feedback; without labels it got +14.8.
- Dynamic Cheatsheet (2504.07952) [OLD]: AIME 2024 Claude 3.5 Sonnet 23.3 to 50.0; curated memory beat full-history append (26.7 vs 50.0); weaker generator fell below baseline.
- Training-Free GRPO (arXiv 2510.08191, 9 Oct 2025) [SEC, search snippet and HF page listing]: frozen DeepSeek-V3.1-Terminus; learned "experiential knowledge" in context from group comparisons of rollouts; about 100 training points, about $18; reports 82.7% AIME24 and 73.3% AIME25 with tools; ablation: experience written without the within-group comparison gave no gain. Relevance: the learning signal is a contrast between several attempts at the same task, which supports using paired arm/lesson runs as the training unit. Not coding-specific.
- Sleep-time compute (arXiv 2504.13171, 17 Apr 2025) [SEC snippets]: about 5x less test-time compute at equal accuracy on Stateful GSM-Symbolic/AIME; 2.5x lower cost per query when shared across related queries; benefit largest when queries are predictable from context. Relevance: nightly consolidation that precomputes per-task-class briefings helps only where the next task is predictable from known context.
- MemRL (arXiv 2601.03192, 6 Jan 2026, NeurIPS 2026) [SEC]: frozen LLM; each memory is (intent, experience, utility Q); two-phase retrieval: semantic filter then rank by learned Q from environment feedback; tested on HLE, BigCodeBench, ALFWorld, Lifelong Agent Bench; effect sizes not read. Matches what mlearn.item_score already does in simpler form.
- Anthropic context management post: memory tool + context editing +39% over baseline, editing alone +29%, on an internal agentic-search eval [SEC, vendor-reported; https://www.anthropic.com/news/context-management]. Not independently replicated.

### 1.2 Coding-agent memory and experience, measured on code
- VibeMemBench (arXiv 2609.23570, 20 Sep 2026) [SRC]: 111 targets, 90 repos, 3,634 history trajectories, five held-out solvers. Verified prior experience injected directly: +1.1 to +4.5 pp resolution for four of five solvers, fewer steps for all five. Four existing memory systems building their own memory from the same history: 11 of 12 solver/system pairings did not beat no-memory.
- MemDev-Bench (arXiv 2610.27524, 20 Oct 2026) [SRC]: 555 base tasks, 4,869 historical tasks. Memory helps localisation and editing; it also causes failures on tasks the agent could otherwise solve, more so with unrelated history, because agents reuse memory without reassessing applicability. Raw historical trajectories reduce steps substantially more than compressed memories.
- SWE-ContextBench (arXiv 2602.08316, Feb 2026) [SRC abstract]: 1,100 base tasks, 376 related tasks, 51 repos, 9 languages. Accurate, summarised, retrieved experience raises accuracy and lowers time and tokens, especially on harder tasks; unfiltered or wrongly selected context gives limited or negative benefit.
- EvoMemBench (arXiv 2605.18421, 18 May 2026, NeurIPS 2026) [SRC]: 15 memory methods vs long-context baselines; long context stays competitive; memory helps when context is insufficient or the task is hard; procedural memory works mainly when stored experience matches task structure; no single memory form wins everywhere.
- ContinualSkillBench (arXiv 2608.03874, Aug 2026) [SRC]: 5 domains x 100 tasks; retaining context and feedback without explicit skill maintenance performs about as well on average as an explicit skill library; explicit skills help selectively (reusable procedures, precise outputs).
- EvoAgentBench (arXiv 2607.05202, 6 Jul 2026) [SRC]: 528 train / 267 test tasks, 4 domains, 2 scaffolds, 3 backbones; curated ability content transfers across model families; "no current automatic method sustains positive gain in all settings".
- Round2 items still standing [OLD]: ReasoningBank k=1 best (49.7) vs k=4 (44.4); SkillsBench curated skills +16.6 pp (2602.12670); SkillEvolBench raw-trajectory reuse often beats distilled skills (2605.24117).

### 1.3 Context files (CLAUDE.md/AGENTS.md): new since round2
- Gloaguen et al., "Evaluating AGENTS.md" (arXiv 2602.11988, v1 12 Feb 2026, v3 29 Sep 2026) [SRC abstract]: context files do not generally improve task success and raise inference cost by over 20% on average; instructions are well followed; repository overviews are not helpful; files are useful for non-standard coding practices. A secondary summary [SEC] adds: LLM-generated files cut success about 0.5% (SWE-bench Lite) and 2% (AGENTbench) with 20-23% cost increase; developer-written files slightly helped. Per-condition pass rates were not on the abstract page.
- AGENTS.md efficiency (arXiv 2601.20404, v2 30 Mar 2026) [SRC]: 10 repos, 124 PRs; with AGENTS.md median runtime -28.64% and output tokens -16.58%; completion comparable.
- Two-agent ablation (arXiv 2607.27250, Jul 2026) [SRC]: Claude Code and Codex, 17 tasks, 3 repos, 288 runs; context strategy does not measurably change correctness, effect bounded to at most 10-15 pp by equivalence testing; the real AGENTS.md never turned a near-miss into a pass; failures are mostly implementation skill. A secondary summary [SEC] says Claude runs were about 24% faster because a warning about a slow test suite stopped repeated runs of it.
- Factorial study (arXiv 2605.10039, May 2026) [SRC]: 1,650 Claude Code sessions, Sonnet 4.6 primary, Opus 4.6 check; file size, instruction position, architecture and adjacent-file contradictions: no detectable effect on adherence after correction (size and conflict nulls with BF10 0.05-0.10). Compliance fell about 5.6% in odds per additional function generated within a session (OR 0.944); post hoc, replicated on a second codebase and on Opus 4.6.
- Instruction stacks census (arXiv 2610.37332, Oct 2026) [SRC]: 1,886 releases of five agents; tool definitions dominate request size in three; only 48% of revisions state why. Implication [EST]: the stack under the brain's own text changes between Claude Code releases, so drift alarms keyed to model/CLI version are justified.
- Reading across these [EST]: write only what the agent cannot infer (non-standard tooling, slow or flaky gates, owner preferences); expect speed/cost benefits, not pass-rate benefits.

### 1.4 Instruction count and long context
- IFScale (arXiv 2507.11538, 15 Jul 2025) [SRC snippet]: 500 keyword-inclusion instructions, 20 models, 7 providers; best frontier models reach 68% at 500 instructions; three decay shapes; bias to earlier instructions. Single synthetic task type, so it does not transfer one-for-one to agent rule lists.
- Chroma "Context Rot" (July 2025) [SEC; https://research.trychroma.com/context-rot]: 18 models; performance becomes less reliable as input grows even on simple tasks.
- Contrary evidence: 2605.10039 above found file size had no detectable effect on adherence in Claude Code. Treat "fewer instructions is better" as plausible but unproven for this setting.

### 1.5 Prompt/skill optimisation from outcomes
- GEPA (2507.19457) [OLD]: beats GRPO by about 10% average with up to 35x fewer rollouts; MIPROv2 (arXiv 2406.11695, EMNLP 2024) [SRC]: beat baselines on 5 of 7 programs, up to 13% (Llama-3-8B).
- GEPA gskill (GEPA team blog, 18 Feb 2026, https://gepa-ai.github.io/gepa/blog/2026/02/18/automatically-learning-skills-for-coding-agents) [SEC snippet; page redirected, not read]: Jinja 55% to 82%, Bleve 24% to 93% with learned repo skills, transferred to Claude Code (haiku-4-5, sonnet-4-5). Vendor blog, two repos, same repos as training.
- Independent checks, all of which cut against the hype:
  - "Skill Issue" (arXiv 2609.12742, Sep 2026) [SRC]: three Kotlin repos, tasks mined from reverted PRs at a frozen base commit; GEPA-optimised documents +4.9 pp on average, but the gain "cannot be distinguished from the agent's run-to-run variance"; SkillOpt +0.1 pp.
  - BiPA (arXiv 2610.37201, 27 Oct 2026) [SRC abstract]: three optimisers, three benchmarks, two models; learned skills about as successful as hand-written seed (+0.1 points average) and use about 16% more input tokens because added rules (about half "re-check your work") become extra turns; best-of-several on at most 30 tasks gives large apparent gains with no real change. Proposed fixes: accept only if gain exceeds the selection-only baseline; charge edits for turns they add; allow delete/merge; show the optimiser what rules cost.
  - Harness search (arXiv 2609.37834, 29 Sep 2026) [SRC abstract]: branch-structured harness search beats Meta-Harness by 34.8% (olympiad math), 11.6% (Terminal-Bench 2.0), 3.8% (SWE-bench Lite) relative; selection on dev data only. A snippet-level independent summary [SEC] has GEPA at 46.6 to 50.0 on Terminal-Bench 2.0 and 66.4 to 66.0 on SWE-bench Lite.
- OPRO (2309.03409), APE (2211.01910), PromptBreeder (2309.16797), TextGrad (2406.07496): ids from memory, not re-fetched; no 2025-26 evidence found that they beat GEPA/MIPRO in agent settings. Not recommended for this brain: all need many cheap model calls per candidate.

### 1.6 Routing and bandits with sparse data (new since round2/03)
- ParetoBandit (arXiv 2604.00136, 2026) [SRC abstract]: cost-aware contextual bandit with online primal-dual budget pacer and geometric forgetting; 1,824 prompts, 3 models; budget compliance within 0.4%; quality lift up to +0.071; a newly added model is adopted in about 142 steps. 142 steps is far above the brain's 79 total outcomes [EST comparison].
- OrcaRouter (arXiv 2605.30736) [SEC]: LinUCB with full-information offline warm-up from logs; BaRP (2510.07429) [SEC]: bandit feedback with preference vector; MixLLM (2502.18482) [SEC]: 97.25% of GPT-4 quality at 24.18% of cost. All assume per-query quality labels at volume and single-call requests; round2/03 section 4 already notes multi-turn sessions do not fit.
- Implication [EST]: warm-up on logged paired data (full information) beats waiting for bandit feedback. The brain can generate full-information data by running several arms on the same recorded task.

### 1.7 Evaluating learning systems
- Task-level paired comparison with McNemar and bootstrap, and a minimum-detectable-effect planning figure at 80% power (arXiv 2609.34198, Sep 2026) [SEC snippet]; judge variance can dominate (CyclicJudge, 2603.01865 [SEC]); a frozen judge version drifts relative to moving agents (2609.34198 [SEC]). Round2/07 [OLD] already has paired designs and error bars (2411.00640).
- Benchmarks as designs to copy [SRC unless noted]: SWE-bench Pro (arXiv 2509.16941): 1,865 tasks, 41 repos, public / held-out / commercial split, held-out kept to monitor overfitting; best public score then 23.3%, with later listings under 45% public and under 20% commercial [SEC, versions differ]. Terminal-Bench 2.0 (arXiv 2601.11868, 17 Jan 2026): 89 tasks, Harbor framework runs Claude Code, Codex CLI, OpenHands; leaderboard on HF (harborframework/terminal-bench-2-leaderboard) closed to submissions, 2.1 exists with 26 modified tasks. DeepResearch Bench (arXiv 2506.11763, 13 Jun 2025): RACE report-quality and FACT citation checks, judge models have changed over time. BrowseComp: 1,266 questions on an HF repackaging [SEC; primary not reached]. SWE-bench Verified retired by OpenAI for contamination [OLD, secondary].
- HF data for offline replay: nebius/SWE-agent-trajectories (80,036 trajectories; resolved 13,389 vs unresolved 66,647; resolved average 31.3 steps vs 58.4) [SEC via mirror page]; nvidia/Open-SWE-Traces (207,489 trajectories, `resolved` field) [SEC]; SWE-rebench (arXiv 2505.20411, over 21,000 tasks) [SEC]. These are other agents on other models; use them only to test the learner code (credit assignment, rankers) on a large labelled log, not to set parameters for Claude.

## 2. What fails or is overhyped

1. Auto-generated context or templates: LLM-generated context files reduced success and raised cost 20%+ (2602.11988 [SRC/SEC]); matches the lost template A/B here. Do not auto-select templates without a paired trial.
2. Learned skills from optimisers: dev-set gains within noise (2609.12742), selection artefact (2610.37201), +16% input tokens. Gskill-type numbers are in-distribution vendor results.
3. Memory systems that build and retrieve their own memory on code: 11 of 12 failed to beat no-memory (2609.23570); memory can break solvable tasks (2610.27524). Compressed memory loses process information; raw trajectories cut steps more.
4. Large skill/lesson libraries: retaining recent context matches an explicit library on average (2608.03874); more skill updates add drift (SkillEvolBench [OLD]).
5. Self-judged feedback: unchanged from round2 (ACE caveat, ReasoningBank judge, "Honest Lying" [OLD]). Credit only from external checks.
6. Repository overviews in context files: "not helpful" (2602.11988 [SRC]).
7. Bandit routers at tiny n: published cold-start numbers are in the hundreds of steps (2604.00136). With 0 of 50 cheaper arms tried, the router has produced no information; its posterior is the prior.
8. Unverified: vendor numbers (Anthropic 39%, Letta, Mem0, Zep self-reports in round2) are not replicated.
9. Contrary evidence to my own recommendations: (a) AGENTS.md/CLAUDE.md-style text does cut runtime and output tokens (2601.20404), so removing all guidance may cost speed; (b) size had no adherence effect (2605.10039), so pruning for adherence alone may not pay; (c) EvoAgentBench says curated ability content transfers, so owner-curated items are worth keeping.

## 3. Recommended learning architecture

Principle [EST]: three loops with escalating evidence bars; nothing in the always-on context changes without passing loop C.

### 3.1 What is captured (all as records through the existing `learn` path; no new write route)
| Signal | Existing source | Add |
|---|---|---|
| Outcome with verifying check, first pass, rework, tokens, minutes, arm | outcomes.py, mlearn `outcome` | `turns` and input tokens separately (to charge rules for added turns, per 2610.37201); CLI/model version |
| Injection log (items shown) | recall `_log` (query hash, ids) | rank positions and whether each item's applicability line matched |
| Followed / not followed | mlearn `used` | none |
| Owner correction | mlearn `correction`, PROMOTION_RULES owner quote check | tag the class of the mistake so recurrence can be counted |
| Helper run | outcomes `import-log`, run records | arm and brief size, so helper arms join the bandit data |
| Gate runs, flaky reruns | mlearn gates | none |
| Raw episode pointer | not present | compact episode card per passed task (command sequence, files-touched count, steps, gate result), kept beside distilled lessons (2610.27524, 2605.24117) |
| Replay results | not present | `replay` records: task id, arm, lesson set, pass, tokens, turns, paired id |

### 3.2 Loop A, per session (cheap, deterministic, existing)
Capture outcome, used, corrections. No decisions beyond counters. Credit = advantage vs class baseline split among followed items only (credit config exists).

### 3.3 Loop B, nightly sleep-time consolidation (no model call needed)
Decides: (1) dedupe/merge/retire proposals; (2) which items are candidates for a trial (items followed at least 3 times with a negative or null credit lower bound, or high-use items never ablated); (3) per-task-class briefing precompute; (4) drift alarms on pass rate, tokens, turns, now also keyed to Claude Code/model version change. Evidence bar: counters only, so it may propose and demote but not promote to "active" beyond current rules.

### 3.4 Loop C, paired trial runner (the missing piece)
Decides: arm routing changes, lesson promotion beyond probation, any edit to always-on text, template choice.
- Task source: a private suite built from the brain's own history: managed-project commits that have tests, reverted at the implementation and re-run (the mined-reverted-PR method of 2609.12742; SWE-smith style), plus recorded task prompts whose gates are scripted. Hold out a third and never show it to any learner (SWE-bench Pro's split design).
- Unit: paired task, same fixture, arms or lesson-on/off in randomised order, 2 replicates, `claude -p` with fixed turn and time caps, clean worktree.
- Acceptance bar for a text change: (i) paired discordant tasks favour candidate with exact sign test p at most 0.05, (ii) gain exceeds the selection-only null (replay the same accept rule on candidates identical to the baseline; BiPA), (iii) input tokens plus turns not up more than the cost budget, (iv) held-out third not worse. Default verdict is "not shown; keep old".
- Router: accept a cheaper arm for a class only if non-inferior within a stated margin on paired tasks; the live bandit then just tracks drift. 
- Sample-size reality [EST, hand arithmetic]: two independent arms at 80% vs 90% pass, 5% two-sided, 80% power need about 7.84 x (0.16+0.09) / 0.01 = 196 runs per arm; non-inferiority within 10 pp at p about 0.85, one-sided 5%, 80% power about (1.645+0.84)^2 x 2 x 0.1275 / 0.01 = about 158 per arm. Pairing reduces this when outcomes correlate by task; exact numbers depend on discordance, so measure it in the first batch. At n=79 a pass rate near 0.9 has 95% half-width about 1.96 x sqrt(0.9 x 0.1 / 79) = 6.6 pp [EST]. Hence: small effects will not be provable; budget trials for effects of 15 pp or more or for cost/turn metrics, which have lower variance than pass/fail.

### 3.5 Retrieval of lessons
Keep FTS5 BM25 plus the submodular pack (round2/04 [OLD]); no embeddings service. Changes: k at most 3; each item carries "applies when / do not apply when"; reranker multiplier from lower-bound credit, as now; injection of raw episode card for same-class tasks; nothing injected for a novel class (EvoMemBench, Evo-Memory similarity correlation [OLD]).

### 3.6 Offline test on recorded data
1. Join recall.jsonl injection logs to outcomes by session; measure rank-vs-pass association and recall@k; replicate with leave-one-session-out.
2. Replay the credit learner on a large public log (nebius/SWE-agent-trajectories) with a planted helpful and a planted harmful rule to verify it detects them at realistic n (a code test, not a parameter source).
3. IPS check exists (offline_check); report ESS honestly, expect "untrusted".
4. Selection-null: for each proposed edit, resample baseline-identical candidates through the same accept rule; report the false-accept rate.
5. Transcript lint for rule compliance (round2/07 tier 1).

### 3.7 Online
Only through loop C trials and the existing safe-exploration caps (explore config), logging propensities. Stop rules pre-registered per trial.

## 4. Ranked testable hypotheses

Priority = expected value / cost. "Offline" = replay on recorded or mined data, no tokens. "Trial" = `claude -p` paired design.

| # | Change | Predicted effect | Test | Pri |
|---|---|---|---|---|
| H1 | Diagnose why 0 of 50 eligible tasks explored: log each gate in suggest_arm (safe_risks, tier at most 2, has_check, budget, cold_rate) | One conjunct blocks most tasks [EST guess: has_check or tier]; fixing it gives at least 10 explored tasks per 40 | Offline: re-run suggest_arm over recorded outcomes and count rejections per condition | 1 |
| H2 | Manufacture full-information data: replay 20 recorded/mined tasks across 3 arms x 2 replicates (120 runs) | More labelled arm outcomes than all 79 so far; enables non-inferiority verdict for at least trivial-class tasks | Trial; report discordance rate and cost per run first (pilot of 5 tasks) | 1 |
| H3 | Selection-null gate on every text-edit accept rule | False-accept rate under the null is materially above 5% at 20-30 tasks (2610.37201 suggests yes); gate cuts it to at most 5% | Offline: simulate on pilot run noise from H2 | 1 |
| H4 | Add turns and input-token fields; charge each rule its added turns | Rules that add re-check turns show up as cost without pass gain (+16% input tokens seen elsewhere) | Offline from transcripts/outcomes; then trial with rule on/off | 2 |
| H5 | Prune always-on context to non-inferable items (owner preferences, slow/flaky gates, non-standard tooling) | Tokens and runtime down 15-25% [EST from 2601.20404, 2602.11988], pass unchanged within 10 pp | Trial, 20 paired tasks x 2, metric tokens/turns/pass; non-inferiority margin 10 pp | 2 |
| H6 | Episode cards (raw command sequence of last passed same-class task) beside distilled lessons | Fewer steps than lessons alone (2610.27524, 2605.24117) | Trial: lessons only vs lessons + card on same-class pairs; metric steps | 2 |
| H7 | Applicability line on each lesson, and a stop-and-reassess instruction | Fewer harmful injections (2610.27524) | Offline: items with high harmful ratio vs missing/vague applicability; then trial | 2 |
| H8 | k=3 cap and class-similarity gate (inject nothing for novel class) | Equal or better pass, lower tokens | Offline on injection logs: pass rate when k=0,1,2,3 within class; trial if signal | 3 |
| H9 | Lesson ablation: for each active lesson used 5+ times, run with and without on 2 same-class tasks | At least a third of lessons show no effect (ContinualSkillBench, EvoAgentBench imply many do nothing) | Trial, rotating; retire null items | 3 |
| H10 | Efficiency warnings as a first-class lesson type (slow suite, flaky gate: run subset first) | Runtime down about 20-25% on affected tasks [SEC 2607.27250 summary] | Offline: gate-time share per task from run logs; then trial | 3 |
| H11 | Owner-correction recurrence tracking | Corrected mistake class recurs less after a promoted lesson | Offline: recurrence rate of correction classes before/after promotion | 3 |
| H12 | Re-validate lessons and arms after a model or Claude Code version change (2610.37332) | After a version change some lessons turn neutral or harmful | Trial on a 10-task canary suite after each change; drift alarm already exists | 3 |
| H13 | MemRL-style value Q per (item, task class) with two-phase ranking | Better ranking than current lower-bound multiplier only if more than about 100 followed uses per class | Offline replay on joined logs; compare AUC with bootstrap over sessions; likely "not shown" | 4 |
| H14 | Cap total injected instruction count (IFScale, 2507.11538) | Not shown: 2605.10039 found size irrelevant to adherence | Transcript lint compliance vs count; low value | 5 |
| H15 | Warm-start the router from replay data (OrcaRouter-style) instead of waiting for bandit feedback | Router acts after H2 data rather than after about 142 live steps (2604.00136) | Offline: bandit posterior from H2 data, evaluate on held-out tasks | 2 |
| H16 | Judge-free graders only; if an LLM judge is used, freeze its version and audit on 20 items | Avoid judge drift | Offline calibration | 4 |

## 5. Not covered or not reached
- Not fetched in full: Letta/MemGPT, Mem0, Zep/Graphiti, A-MEM, Reflexion, Voyager, AWM, ExpeL this session (see round2/01 [OLD]); MemOS abstract page has no numbers (2507.03724 [SRC]); MemRL effect sizes; OPRO/APE/PromptBreeder/TextGrad ids unverified.
- GEPA blog redirected (gepa.dev); numbers are from a search snippet. Terminal-Bench/SWE-bench HF leaderboard contents not read. SWE-bench Pro score versions disagree.
- OpenAI prompt guidance not searched. Anthropic prompting guidance only via the context management post.
- Several 2026 arXiv items were read only at abstract-page level; full-text effect sizes (for example 2602.11988 per-condition rates) are missing.
- Nothing here was run against the brain's logs: H1's suspected cause is a guess from ml_config.json, not a measurement.
- Terminal-Bench via Harbor may need Docker; feasibility in the owner's environment not checked.

END OF MEMO
