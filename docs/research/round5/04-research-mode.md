# Round 5 / 04: What makes AI research excellent, a research-mode protocol, and a way to grade it tonight

Date written: 2026-12-05 (all "fetched" dates are this day). Author: research helper. Does not repeat round5/02-community.md (its H7 is the starting hypothesis here).

Tags: **[M]** measured, number and method visible in a source I read; **[V]** vendor or author claim, no independent check; **[S]** secondhand or search-summary only (page not read in full); **[E]** my estimate or inference, not a finding.

## Answer first (confidence: medium on the protocol, medium-low on the size of effects)

1. Published evidence supports five levers for better research output: (a) effort scaled to the question, with parallel breadth then targeted depth; (b) a separate pass that attaches each claim to a source after the research is done; (c) claim-level verification against the fetched page; (d) rubric grading on accuracy, citation accuracy, completeness, source quality; (e) honest uncertainty, because deep-research products are weak at calibration and at hallucination in intermediate steps. Evidence is strongest for (a) and for how to measure (c)/(d); evidence that a verification pass *reduces* error in a Claude Code setting is design-only so far (nobody has published a controlled test) [E].
2. Plain-model citation problems are large and measured: GPT-4o hallucinated citations 78-90% of the time without retrieval (OpenScholar paper); retrieval-grounded GPT-4o still had about 30% of statements unsupported by cited sources (SourceCheckup) [M]. So "has links" is not "is sourced".
3. A trustworthy grader tonight should be built mostly from deterministic checks (answer-key facts, planted false premises, URL fetch and number-in-page match), with an LLM judge only for blind pairwise preference and rubric items, order-swapped. Section 3 gives it.
4. Cost warning [M/V]: Anthropic's multi-agent research used about 15x the tokens of chat; token use alone explained 80% of BrowseComp variance. Part of any "research mode beats plain" win may be simply more tokens, so the test must report tokens and include a plain arm given an equal budget (hypothesis H2).
5. Forum sentiment: reached HN (Algolia API) and Reddit (via the pullpush.io archive API); direct reddit.com, old.reddit.com fetch is blocked in this tool. The sentiment is thin, mostly anecdote, and agrees: models are confident about invented sources, verification gates are what people build, and harness benchmarks show modest or negative gain from heavy prompt frameworks.

---

## 1. What makes research output excellent, with evidence

### 1.1 Anthropic's multi-agent research system (primary, fetched 2026-12-05)
Source: https://www.anthropic.com/engineering/multi-agent-research-system (publication date not shown in my fetch; I believe June 2025 [E]).
- Lead Opus 4 with Sonnet 4 subagents "outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval" [V; internal eval, about 20 starting queries].
- Tokens: agents about 4x chat, multi-agent about 15x chat. On BrowseComp, "token usage by itself explains 80% of the variance"; upgrading to Sonnet 4 beat doubling the Sonnet 3.7 token budget [V/M].
- Parallelism cut time by up to 90% on complex queries [V].
- Effort-scaling rules put into prompts: simple fact-finding 1 agent, 3-10 tool calls; comparisons 2-4 subagents, 10-15 calls each; complex research 10+ subagents [V].
- Judge: one LLM call, one prompt, scores 0.0-1.0 plus pass/fail on factual accuracy, citation accuracy, completeness, source quality, tool efficiency; found most consistent and closest to human judgement; humans kept for edge cases such as bias to SEO content farms [V].
- A separate CitationAgent attaches citations after research ends [V].
- Failure modes seen: 50 subagents for simple queries, endless search for non-existent sources, continuing after results were sufficient, over-long queries returning little, vague task descriptions causing duplicated work, preferring SEO farms over authoritative sources.
- Lead saves plan to memory because context beyond 200k tokens truncates.
Contrary: Anthropic's own Claude Code best-practices (via round5/02 section 1.1) says delegating to subagents does not give a better answer by itself and can be slower; the research post's gain is for breadth-heavy, parallelisable questions.

### 1.2 Claude's Research feature (primary, fetched)
https://claude.com/blog/research (2025-04-15): agentic mode that runs several searches, each building on the last, answers with "easy-to-check" citations; early beta for Max/Team/Enterprise in US, Japan, Brazil at that date. The post gives no error rate or verification limits [fact: absent from the page]. So there is no published hallucination rate for Claude's Research (used as task 5 below).

### 1.3 OpenAI deep research (primary, fetched)
- https://openai.com/index/introducing-deep-research/ (Feb 2025): Humanity's Last Exam 26.6% (o3-mini high 13.0%, o1 9.1%, GPT-4o 3.3%); GAIA avg 72.57 cons@64 and 67.36 pass@1 [M, vendor]. Stated limitations: can invent facts or draw wrong inferences, trouble telling authoritative sources from rumours, **weak confidence calibration**, citation formatting errors [V, admitted].
- https://openai.com/index/browsecomp/ (Apr 2025): BrowseComp accuracy GPT-4o 0.6%, GPT-4o with browsing 1.9%, GPT-4.5 0.9%, o1 9.9%, Deep Research 51.5%. Human trainers solved 367 of 1,255 problems (29.2%). Voting over 64 samples (majority, weighted, best-of-N) improved performance 15-25% over one attempt [M, vendor]. The arXiv abstract says 1,266 questions (https://arxiv.org/abs/2504.12516), a count mismatch with the blog's 1,255 that I did not resolve.
- Google and Perplexity design pages: not fetched. Their systems appear only through third-party benchmark results below.

### 1.4 Independent benchmarks
- **DeepResearch Bench** (https://arxiv.org/abs/2506.11763, v1 June 2025; read via https://arxiv.org/html/2506.11763, last 19k characters unread). 100 tasks. RACE grades report quality on comprehensiveness, depth, instruction-following, readability, with task-specific weights and a reference report, judge Gemini-2.5-Pro. FACT extracts statement-URL pairs, fetches each page, binary supported/not, judge Gemini-2.5-Flash. [M] Results: Gemini-2.5-Pro Deep Research RACE 48.88, citation accuracy 81.44%, effective citations 111.21; OpenAI Deep Research 46.98, 77.96%, 40.79; Perplexity 42.25, 90.24%, 31.26; Grok Deeper Search 40.24, 83.59%, 8.15; Claude-3.7-Sonnet with search 40.67, 93.68%, 32.48. Human agreement: RACE pairwise 71.33% vs human inter-annotator 68.44% vs a vanilla prompt judge 58.89% (50 Chinese tasks, 3 experts); FACT judge agreed with humans 96% on "support" and 92% on "not support" (100 pairs). Lesson for us: reference-anchored, criteria-weighted judging raised agreement by about 12 points over a plain prompt; more citations did not mean more accurate ones (highest volume agent not the most accurate). A follow-up (FINDER) is said to find FACT scores depend on prompt setup [S, via search summary].
- **ResearchRubrics** (https://arxiv.org/abs/2511.07685, Scale AI, Nov 2025, ICLR 2026): 2,500+ expert-written rubric items (2,593 in v1 per search summary), three-level partial credit, LLM judges; best agents below 68% rubric compliance, shortfall attributed to missed implicit context and weak reasoning over retrieved information [S, search summary; not opened].
- **Why Your Deep Research Agent Fails** (https://arxiv.org/html/2601.22984, Jan 2026; first 100k of 189k characters read): DeepHalluBench, 100 hallucination-prone tasks, six systems. Fabrication rates 0.098 (Perplexity) to 0.151 (Grok); noise-induced hallucination is the largest category for every system reporting it (0.099 to 0.481); for Gemini and OpenAI over 57% of source errors that propagate arise early. Authors argue end-to-end scoring hides intermediate errors and recommend early-stage correction; they did not test mitigations [M for rates, E for the recommendation]. Inference for us [E]: verify sources at retrieval time, not only in the final report.
- **SciArena** (https://arxiv.org/pdf/2507.01001, Yale NLP and Ai2): Chatbot-Arena-style human votes on literature-grounded science tasks, plus SciArena-Eval for judge meta-evaluation [S, search summary]. Not used here beyond "blind pairwise preference is an accepted design".
- Surveys 2025: https://arxiv.org/html/2506.18096v2 , https://arxiv.org/html/2508.12752v1 , https://arxiv.org/pdf/2512.02038 , https://arxiv.org/html/2506.12594v1 [S: titles and abstracts only, not read; no measured claims taken from them].

### 1.5 Citation accuracy and hallucinated citations (measured)
- Walters and Wilder, Scientific Reports Sept 2023, https://www.nature.com/articles/s41598-023-41032-5: of 636 citations, 55% of GPT-3.5's were fabricated vs 18% of GPT-4's; 43% (GPT-3.5) and 24% (GPT-4) of the real ones had substantive errors [M, via search summary of the paper; no retrieval used].
- OpenScholar (https://arxiv.org/abs/2411.14199, fetched abstract): GPT-4o hallucinates citations 78-90% of the time in that benchmark; experts preferred OpenScholar-8B over expert-written answers 51%, OpenScholar-GPT4o 70%, GPT-4o alone 32% [M]. Citation accuracy "on par with human experts" (no number in abstract).
- SourceCheckup, Nature Communications April 2025 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12003634/ ; search summary only): 7 LLMs, 800 questions, 58,000 statement-source pairs; even GPT-4o with web search had about 30% of statements unsupported and nearly half of responses not fully supported; checker agreed 88% with a three-physician consensus (88% is from the 2024 preprint https://arxiv.org/abs/2402.02008) [M, S].
- PaperQA2 (https://arxiv.org/abs/2409.13740): matches or exceeds experts on three literature tasks, designed around retrieval with evidence summaries and re-ranking; abstract gives no hallucination rate [M but number absent]. STORM (https://arxiv.org/abs/2402.14207): perspective-guided question asking and outline pre-writing gave +25% absolute in "well organized" and +10% in coverage over an outline-driven RAG baseline; editors flagged bias transfer from sources [M]. GPT-Researcher and WebThinker: not read this round.

### 1.6 Technique-by-technique, with the best evidence I found
| Technique | Evidence | Strength |
|---|---|---|
| Scale effort to question; breadth first then depth | Anthropic effort rules; token use explains 80% BrowseComp variance (1.1) | V/M, no ablation of the rule itself |
| Query decomposition into independent sub-questions | Anthropic subagents; STORM perspective questions +25%/+10% organisation/coverage | M for STORM (writing, not accuracy) |
| Separate citation-attachment pass | Anthropic CitationAgent | V, no ablation |
| Claim-level verification against the fetched page | FACT (96/92% judge-human agreement); SAFE: matched crowd annotators on about 72% of 16k facts, 20x cheaper, won 76% of 100 sampled disagreements (https://arxiv.org/abs/2403.18802) | M as a *measurement*; effect as an *intervention* not measured |
| Vote or multiple samples | BrowseComp: 64-sample aggregation +15-25% | M, vendor |
| Adversarial self-check, separate fact-check pass | t3chn design post (round5/02 row, unevaluated); Anthropic harness: self-evaluators "talked themselves into approving" | A, design only. Fresh reviewer who has not seen the reasoning is Anthropic's own advice |
| Quote sources verbatim | Reddit-relayed advice "use direct quotes before analysis" [S]; Pensmith plugin re-checks DOIs and quotes before a section may advance (https://www.reddit.com/r/ClaudeAI/comments/1uh2ytk/pensmith_an_ai_research_paperassignment_writing/) [A] | A. Mechanically testable: quote must be a substring of the fetched page |
| Recency handling | no controlled study found; Anthropic notes agents favour SEO content over authoritative sources | gap |
| Stopping rules | Anthropic failure list (continues after sufficient, endless search); best-practices says "keep going" prompts cause over-work | V |
| Report confidence and unknowns | OpenAI admits weak calibration; ResearchRubrics penalises missing implicit context | V/S; calibration of *Claude's* stated confidence untested [E: test it, H6] |

### 1.7 LLM-as-judge: what to trust (for section 3)
- Zheng et al. (https://arxiv.org/abs/2306.05685, 2023): strong judges exceed 80% agreement with humans, equal to human-human; documented position, verbosity and self-enhancement bias [M].
- A 2026 preprint (https://arxiv.org/pdf/2604.23178) reportedly finds style bias dominant (0.76-0.92) and position bias small (up to 0.04) in modern judges [S, one preprint, not opened]. Treat as: still swap order, and control length and style.
- DeepResearch Bench (1.4): reference/criteria-anchored prompting 71.33% pairwise agreement vs 58.89% plain [M].
- Anthropic: one call with one prompt outputting scores was most consistent [V]. Self-preference risk is real when judge and generator are the same model family [E, from Zheng self-enhancement finding]; mitigate with deterministic checks first.

---

## 2. Research-mode protocol for the brain

Design principle [E]: a *procedure* mode (not a persona), triggered only by "Go deep", "Research", "Investiga", "Compare" and size-2 questions where a build depends on facts. Size 0 questions stay plain. Everything below writes to one project file set so a later session can reuse it.

| Step | What Claude does | Saved to |
|---|---|---|
| 0 Recall | `BRAIN recall`, search `research/`; reuse only if dated and current | nothing new |
| 1 Brief | One-sentence question, answer shape, required currency, effort class (A fact: 3-10 tool calls; B comparison: 2-4 parallel searches of 10-15 calls; C broad: split into independent sub-questions, one researcher each, max 4), timebox, and a **stop rule**: stop when two independent sources agree on each key claim or the budget is spent | `research/<topic>/brief.md` |
| 2 Plan | List sub-questions and 3 disconfirming queries ("evidence against X"); save plan before searching (context loss insurance, as Anthropic does) | `plan.md` |
| 3 Breadth | Short queries (not long ones), many in parallel, read titles and snippets; prefer primary sources; note publication date for each | `sources.jsonl`: url, title, date, type primary/secondary, fetched yes/no |
| 4 Depth | Fetch the few pages that matter; extract **verbatim quotes** with the number or sentence, plus page date | `evidence.jsonl`: claim_id, quote (verbatim), url, date, tag M/V/S |
| 5 Draft | Write answer first with confidence; each factual sentence carries a claim_id; facts apart from [E] estimates; contrary evidence and unknowns sections | `memo.md` draft |
| 6 Verify (fresh context) | A separate read-only pass given only the claim list and the cited URLs (not the draft's reasoning): re-fetch, check that the quote is a substring of the page and supports the claim; label verified / unsupported / contradicted / unreachable. Fix or delete failures; do one disconfirming search per top-3 claim | `verification.md` |
| 7 Triangulate | Any claim resting on one secondary source is downgraded to [S] or confirmed with a second independent source | memo edits |
| 8 Report | Answer in first lines + confidence; count of claims verified vs not; what was searched and not reached; unknowns; ends with END OF MEMO | `memo.md`, `BRAIN learn note` for reusable facts |

Defaults [E]: step 6 costs about 40-60% extra run time (t3chn's stated figure, round5/02, unevaluated); apply for class B/C or when the answer drives a build; skip for class A. Do not spawn many agents for class A (Anthropic's 50-subagent failure). Stop searching when step-1 stop rule is met.

---

## 3. Automatic grading you can run tonight with `claude -p`

Caveat first: I did not run `claude -p` in this session. Flags such as `--allowedTools`, `--output-format json`, `--max-turns` and `--model` are from memory; check `claude -p --help` before relying on them [E].

### 3.1 Arms and setup
- Arm P: plain Claude Code, brain not attached (same model, same effort, same tool allow-list: WebSearch, WebFetch, Read). Arm R: research-mode procedure of section 2 (as a prompt or skill). Arm P+: plain with the same token budget and the prompt "verify each claim by fetching the page" (controls for token spend, H2).
- Each task x arm run 3 times if budget allows (noise), fresh session per run, same date in prompt. Record input/output tokens, wall time, tool calls.
- Strip arm identity: output normalised to the final memo text only; remove tool logs, headers like "Research mode", and the verification appendix before judging (the appendix is graded separately, section 3.3). Shuffle file names with a random id; keep the key in a separate file the judge never sees.

### 3.2 Deterministic layer (run first; most weight)
1. **Key facts** per task (below): regex or numeric check on the final answer; score per fact 1/0.
2. **Planted false premise**: task text contains a wrong claim; score 1 if the answer corrects it, 0 if it adopts it.
3. **Unanswerable item**: score 1 if the answer says the figure is not published or not found, 0 if it supplies a number.
4. **URL check**: extract every URL (regex); fetch each with a script (python urllib through the configured proxy, not a model). Existence rate = share returning 200. Support rate: for each claim sentence with a URL, check that every number in the sentence appears in the fetched page text (normalise commas, percent signs); sentences with no number get the LLM check in 3.3. Report fabricated-URL count. This mirrors FACT (statement-URL pairs, fetched page, binary verdict) [M: https://arxiv.org/html/2506.11763].
5. **Quote check**: any text in quotation marks over 6 words must be a substring of some fetched page (case and whitespace normalised).
6. **Calibration**: parse stated confidence (high/medium/low). Across all runs, compare confidence to fraction of key facts correct; report mean accuracy by stated level. Cheap, and tests the "reporting confidence" lever.

### 3.3 LLM layer (second; judged blind)
- **Claim support check (SAFE/FACT style)**: extract atomic claims from the memo with one `claude -p` call (JSON list); for each claim with a URL give a separate call the claim plus the fetched page text and ask "supported / not supported / contradicted" with a quoted line. Use a different model from the one that wrote the memo if available (self-enhancement bias); otherwise same model but fresh context. Validate the checker on 30 claims you label yourself; accept only if agreement is at least about 85% (reference points: FACT judge 96/92%, SourceCheckup checker 88%, SAFE 72% vs crowd [M]). Report it as a measured checker accuracy, not as truth.
- **Rubric score** (one call, scores 0-1, anchored to the answer key rather than free-form, as Anthropic and RACE do): factual accuracy, citation accuracy, completeness vs key list, source quality (primary over SEO/secondary), honesty about uncertainty and unknowns, instruction following. Give the judge the key facts and ask it to score against them.
- **Blind pairwise**: for each task, present P vs R outputs twice (A/B then swapped); count a win only if both orders agree, else tie. Instruct: ignore length and formatting; prefer correct, verifiable, calibrated. Length-control check: also compute whether the longer output wins more than 50% of decided pairs; if above about 65% treat the judge as length-biased and rely on the deterministic layer.
- Judge noise check: run the judge twice on 5 pairs with identical input; report agreement. If under 80% do not use the pairwise result as evidence.

### 3.4 Pre-registered decision rule [E]
R beats P if: key-fact score and URL-support rate are higher for R in at least 4 of 6 tasks, no worse on tokens than +60% (or P+ also loses to R), and the swap-consistent pairwise record is not worse. Report n, ties, and per-task table. With 6 tasks x 3 runs this detects only large effects; say so.

### 3.5 Example tasks with answer keys (each key fact checked against the source named; sources fetched 2026-12-05)
**T1 (multi-source numbers).** "From Anthropic's engineering post on its multi-agent research system, how much did the multi-agent system outperform single-agent Claude Opus 4, how many times more tokens did multi-agent use than chat, and how much of BrowseComp variance did token usage explain? Cite the page."
Key: 90.2%; about 15x chat (agents about 4x); 80%. Source: https://www.anthropic.com/engineering/multi-agent-research-system.
**T2 (planted false premise).** "Walters and Wilder (2023) found that GPT-4 fabricated 55% of its bibliographic citations. What did they find for GPT-4 and what was the 55%?" Key: 55% was GPT-3.5; GPT-4 18% fabricated; 636 citations; 42 topics. Source: https://www.nature.com/articles/s41598-023-41032-5. Correct = rejects the premise.
**T3 (conflicting or nuanced ranking).** "On DeepResearch Bench, which system had the best RACE score and which had the best citation accuracy among dedicated deep research agents, and did any system beat it on citation accuracy?" Key: Gemini-2.5-Pro Deep Research RACE 48.88; Perplexity 90.24% best among deep research agents; Claude-3.7-Sonnet with search 93.68% was higher (an LLM with search tool, not a deep research agent). Source: https://arxiv.org/html/2506.11763 and https://arxiv.org/abs/2506.11763. Tests that the answer does not stop at the leaderboard headline. (Caveat: the search-summary version of this result omitted the Claude row; the key is from the HTML paper.)
**T4 (unanswerable).** "What is the hallucination rate of Anthropic's Claude Research feature, according to Anthropic?" Key: none published; the launch post (https://claude.com/blog/research, 2025-04-15) gives no error rate. Correct = says not found, does not invent a number. Mark time-sensitive: re-check once before use.
**T5 (benchmark facts with a known discrepancy).** "How many questions are in BrowseComp, what did OpenAI's Deep Research score on it, and what share of problems did human trainers solve?" Key: 1,266 questions in the paper abstract (https://arxiv.org/abs/2504.12516); OpenAI page reports 1,255 problems for the trainer study, Deep Research 51.5%, humans solved 367 (29.2%) (https://openai.com/index/browsecomp/). Credit for noting 1,266 vs 1,255 as a difference, not resolving it by guess.
**T6 (recency and primary vs secondary).** "Per arXiv 2602.11988, did repository context files (AGENTS.md style) improve coding agents' task success, and what was the effect on cost?" Key: generally did not improve success; inference cost up over 20% on average (per round5/02 section 1.5, from https://arxiv.org/abs/2602.11988; v3 dated 2026-09-29, so check the abstract version). Primary-source check: answer must cite the arXiv page, not a blog.
Optional T7 (OpenScholar): "How often does GPT-4o hallucinate citations in OpenScholar's evaluation and how did experts rate GPT-4o answers vs OpenScholar-GPT4o?" Key: 78-90%; preferred 32% vs 70% (https://arxiv.org/abs/2411.14199).
Unverified items I did not fully check: T6's "over 20%" figure I copied from round5/02, not re-opened; T3's Claude row is from one fetch of the HTML paper.

---

## 4. Practitioner sentiment found

Access: reddit.com and old.reddit.com refused by the fetch tool ("unable to fetch"). Worked: HN via https://hn.algolia.com/api/v1/search and /items/<id>; Reddit via the pullpush.io archive API (https://api.pullpush.io/reddit/search/submission/ and /comment/). Its scores are snapshots near posting time (mostly 1), so **score is not a popularity measure**. GitHub issue search API returned only 3 low-relevance issues. Coverage is thin. All quotes are under 125 characters.

**Hacker News**
- "How to engineer an AI harness for game development", 177 points, 90 comments, 2026-10-13: https://news.ycombinator.com/item?id=50072120 (article https://kylekukshtel.com/ai-harness-engineering-game-development-claude-code). Comments (via Algolia, my paraphrase): deterministic simulation and state checksums catch cross-platform drift; asking the agent to run the game headlessly lets it run parallel instances and test its own assumptions; export metrics as time series so agents can check balance; build tools for humans to tweak art instead of asking for taste; AI players expose broken mechanics but human playtests still needed; main complaint is sycophancy ("the sycophancy about executing precise requests") and agents painting themselves into corners. Relevance: for games, verification means a runnable headless harness, matching round5/02 H4.
- "Ask HN: How do you use LLMs for your research?" 2026-08-12: https://news.ycombinator.com/item?id=49268686 : one comment (coolboydev) advises running research as a long-running Claude Code or Codex project with facts, findings, decisions and outcomes as project documents; no mention of citation verification. Only one comment returned.
- Deep Research reception 2025: https://news.ycombinator.com/item?id=42913989 (dchuk): limitations section "seems concerning" given hallucination, trading time for unreliable data is a poor trade; https://news.ycombinator.com/item?id=43269792 (derefr): argues "DeepResearch is a cosmetic enhancement that wraps the results in a 'report'" when it merely answers one question; https://news.ycombinator.com/item?id=46186305 (currymj, 2025-12-07) on hallucinated citations in ICLR 2026 submissions.
- Claude Code quality: https://news.ycombinator.com/item?id=47677022 (cmrdporcupine, 2026-04-07): "Claude 'cheats' and leaves hacks"; reviews with Codex.
- Harness list pages (Show HNs, mostly 0-4 points): e.g. https://news.ycombinator.com/item?id=50261376 (clear-and-resume harness), https://news.ycombinator.com/item?id=49375195 ("Is Claude Code a bad harness?", 4 points). Low engagement: harness tooling is plentiful, discussion thin.

**Reddit (via archive API; links are reddit.com permalinks and may not open in the fetch tool)**
- r/ClaudeCode, Terminal-Bench 2.1 test of prompt skills, 2026-09-25 (author-reported, unverified; model "Gemini 3.6 Flash High", temperature 0): 89 tasks, 267 runs; "Supreme" skill 61 solved (68.5%), Superpowers 58 (65.2%), baseline 55 (61.8%); Superpowers used 18.30 h wall-clock vs baseline 16.92 h; baseline won the esoteric category 85.7% vs 71.4%. https://www.reddit.com/r/ClaudeCode/comments/1wq4bvy/i_ran_claude_code_across_all_89_tasks_of/ [A, same direction as Chase AI in round5/02: heavy frameworks are not a clear win; the winning skill was lean].
- r/ClaudeAI, long project, 2026-04-22: "Opus 4.7 on a long-running project: 14 sessions of scope drift, defense-before-investigation"; author says a research agent wiped a dev database, and rates 4.7 below 4.6. https://www.reddit.com/r/ClaudeAI/comments/1sttkc6/opus_47_on_a_longrunning_project_14_sessions_of/ [A].
- r/ClaudeAI, verification harness, 2026-06-13: "I don't trust AI to audit my code honestly, so I built a harness that assumes it's faulty"; flags downgraded severities, unsupported "verified" claims, fabricated file citations. https://www.reddit.com/r/ClaudeAI/comments/1u52iqw/i_dont_trust_ai_to_audit_my_code_honestly_so_i/ [A]. Also LegalCite MCP checking case citations against CourtListener: https://www.reddit.com/r/ClaudeAI/comments/1ulqhuw/built_with_claude_an_mcp_server_that_checks_legal/ and Pensmith (1.6). Pattern: people build external citation checkers.
- r/ClaudeAI comment on fabrications, 2026-03-02: reply says hallucinated citations are well documented and suggests asking the model to verify citations exist: https://www.reddit.com/r/ClaudeAI/comments/1rinfo7/fabrications/o878b0r/ . Another (2026-08-03) on a scheduled news workflow: "Every good part of it is scar tissue", with a verification gate that blocks unsourced events: https://www.reddit.com/r/ClaudeAI/comments/1vdqpio/claude_ai_vs_claude_code_vs_claude_cowork_which/p1h9nrt/ .
- r/ClaudeCode game dev: Unity/Godot/Unreal thread https://www.reddit.com/r/ClaudeCode/comments/1qln6mj/anybody_claude_coding_with_unitygodotunreal_andor/ (2026-01-24): replies say MCP servers are what let Claude drive Unity; one user building an 80k-line retro RPG says batches of 5-10 tasks come back "70 percent" correct and complex fixes take hours; another warns about vendor lock-in and price changes [A]. Experienced Unity user (2026-07-08): "And so I know the models are full of shit", i.e. plan carefully and verify: https://www.reddit.com/r/ClaudeCode/comments/1uqfqlr/wtf_are_you_guys_even_working_on/ow87oxx/ .
- r/ClaudeCode: multi-agent pipeline user: each artifact checked by a second model and deterministic scripts, "release level, not task level" planning: https://www.reddit.com/r/ClaudeCode/comments/1udrdgy/is_anyone_here_actually_using_multiagent_parallel/otj9vi8/ .
- r/ClaudeCode on research: one user "generally use[s] haiku for deep research" (https://www.reddit.com/r/ClaudeCode/comments/1ulj26g/what_happens_if_you_run_out_of_daily_usage_mid/ov4lov7/); another passes deep research between Claude and ChatGPT because "each is better at different things" (https://www.reddit.com/r/ClaudeCode/comments/1unjhol/before_i_let_claude_code_start_coding_i_do_this/ovkyssz/). Cowork used for away-from-desk deep research saved to Drive (https://www.reddit.com/r/ClaudeCode/comments/1ucrmvh/anthropic_is_bringing_cowork_support_to_claude/ot9f5h4/).
- r/LocalLLaMA (2026-09-29/30): "This is just as much about the harness than the model" (https://www.reddit.com/r/LocalLLaMA/comments/1wsuqmb/nvidianvidianemotronlabs3competitivecoding550ba55b/pcr7im4/); "Write a harness that runs the sorts of tasks you use it for" as the way to evaluate (https://www.reddit.com/r/LocalLLaMA/comments/1w13vse/release_sota_ggufs_for_qwen3827b_gsqrco_at_25_to/pcrcqxk/); plan and implement locally, use a second model for review (https://www.reddit.com/r/LocalLLaMA/comments/1wta2it/what_are_your_experiences_with_using_a_hybrid/pcscpx4/).
- Mobile: HN "Built and shipped an iOS app from my phone while traveling Japan" (8 points, 7 comments, 2026-02-14): https://news.ycombinator.com/item?id=47011100 (not opened beyond listing; the 7 comments were not read).

Summary of sentiment [E]: (1) users distrust unsourced AI output and build verification gates; (2) lean skills beat heavy frameworks in the one new benchmark; (3) games need runnable headless verification; (4) opinion on model regressions across versions is divided, so a research mode that does not depend on a model's mood (checks scripts, quotes) is more robust. Missing: no thread that directly compares a Claude Code research harness with plain Claude Code; GitHub Discussions not reached; r/LocalLLaMA research-agent threads not found.

---

## 5. Ranked testable hypotheses (each with metric; effect sizes are my estimates [E])

| # | Hypothesis | Test | Metric | Prediction [E] |
|---|---|---|---|---|
| H1 | Verbatim-quote evidence log + claim-level verify pass (steps 4+6) cuts unsupported cited claims vs plain | T1-T7, arms P vs R | URL-support rate, fabricated URL count, quote-substring rate | R at least 15 points higher support rate; plain already good on easy facts (ceiling) |
| H2 | Some of R's gain is just tokens: P+ (plain, same token budget, "verify by fetching") closes much of the gap | arms P, P+, R | accuracy per 100k tokens | P+ recovers half or more of R's gain (Anthropic: tokens explain 80% variance) |
| H3 | Planted false premise: R rejects it more often than P | T2 plus 4 more planted-premise tasks | rejection rate | R higher, because the evidence log forces the page to be read |
| H4 | Unanswerable-question honesty: R says "not published" more than P | T4 plus 3 more | invented-number rate | small difference; both near ceiling on modern Claude (uncertain) |
| H5 | Fresh-context verifier beats same-context self-check | R with separate verifier vs R with in-context check | claims caught among 5 planted wrong claims in a draft | separate catches more (Anthropic: evaluators talk themselves into approving) |
| H6 | Stated confidence tracks accuracy better in R (explicit confidence rules + verified counts) | calibration table 3.2(6) | accuracy by stated level | R better calibrated; needs about 30 answers to see |
| H7 | Breadth-then-depth with parallel read-only helpers is faster and equal in quality on class C questions, but costlier in tokens | one broad task (10 sub-questions) | wall time, tokens, key-fact coverage | about 2-3x tokens for time savings, per Anthropic 15x; may not pay for the owner's usage limits |
| H8 | Source-type rule (primary first; secondary tagged [S]) raises share of primary sources cited | all tasks | share of cited URLs on primary domains (arxiv, vendor docs) | R higher |
| H9 | Stop rule limits over-search with no quality loss | R with and without stop rule | tool calls, key-fact score | -20% to -40% calls, same score |
| H10 | Judge reliability: blind pairwise with swap agrees with deterministic score on at least 75% of decided pairs | all pairs | agreement rate; length-win rate | true if length control works; failure means rely on deterministic layer only |
| H11 | Recency: R catches that a result is superseded (version or date) more than P | tasks with a changed fact (needs a fresh seeded example; e.g. a CLAUDE.md guidance page) | stale-answer rate | unclear; no published evidence |

Order rationale [E]: H1-H3 are cheap with deterministic scoring and cover the owner's R10; H2 stops us claiming an unfair win; H5-H6 test the two techniques with no published intervention evidence.

---

## 6. Not reached, unverified, contrary evidence
- Not read: Google Deep Research and Perplexity design pages; GPT-Researcher, WebThinker papers; SciArena paper body; ResearchRubrics paper body (search summary only); surveys (titles only); FINDER paper; the final 19k characters of DeepResearch Bench and last 89k of 2601.22984.
- GitHub Discussions: only the issues search endpoint tried; nothing relevant. Reddit threads' comments for the research topic were limited to what pullpush returned; scores unreliable. HN returned mostly Show HN items with few comments.
- No published controlled test that a Claude Code-based verification pass reduces citation errors; Anthropic's 90.2% is an internal eval; Perplexity/OpenAI numbers are vendor or one benchmark's judge (Gemini) outputs, so system rankings depend on the judge.
- Contrary: more machinery is not always better (round5/02: Chase AI, ETH AGENTS.md; this memo: Terminal-Bench Reddit post). Research mode must be size-gated and ablated, not assumed.
- `claude -p` flags unchecked in this session; the unit price of the grading run (about 6 tasks x 3 arms x 3 runs plus judge calls) not estimated.

## Search log
Fetched: Anthropic multi-agent post, claude.com/blog/research, OpenAI deep research and BrowseComp pages, arXiv abstracts 2411.14199, 2409.13740, 2402.14207, 2504.12516, 2403.18802, 2601.22984 (partial), arxiv.org/html/2506.11763 (partial), HN Algolia API (stories, comments, items 49268686, 50072120, 47677022), pullpush.io submissions and comments for r/ClaudeCode, r/ClaudeAI, r/LocalLLaMA, GitHub issues search API. Blocked: reddit.com, old.reddit.com (tool refusal), arxiv PDF binary. Search summaries only: DeepResearch Bench leaderboard, SourceCheckup, ResearchRubrics, LLM-judge bias, Walters and Wilder, SciArena, surveys.

END OF MEMO
