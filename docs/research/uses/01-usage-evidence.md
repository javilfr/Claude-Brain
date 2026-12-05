# Usage evidence: what people use Claude, Claude Code and peers for

Written 2026-12-05. Method: pages fetched with WebFetch (answers came back through a summarising model, so quotes are the summariser's rendering unless marked "read directly"). The NBER PDF was read directly. Confidence: high on the cited figures, low on any finer split than the sources give.

## Answer first
- Claude Code sessions (Oct 2025 to Apr 2026, ~400k sessions): fixing 26%, writing code 25%, operating software 17%, planning/exploring 14%, analysis/prose 13%, testing/orchestrating 5%.
- Claude.ai conversations: coding is the largest single block, about 34-36%. Personal use was 42% by Feb 2026. Education was about 12-15%.
- ChatGPT consumer messages (Jul 2024 to Jun 2025): practical guidance 28.8%, seeking information 24.4%, writing 23.9%, multimedia 7.3%, self-expression 5.3%, technical help 5.1%.
- Sub-kinds within software (frontend, tests, refactor, mobile, games, devops) are almost unmeasured on a common basis. See section 5.

## (a) Claude Code / coding-agent sessions
Source: https://www.anthropic.com/research/claude-code-expertise, 16 Jun 2026. Sample: "~400,000 interactive sessions from ~235,000 people between October 2025 and April 2026."

| Category | Share of sessions | Quoted text |
|---|---|---|
| Fixing broken code | 26% (33% to 19% over the period) | "the share of sessions spent fixing broken code fell from 33% to 19%" |
| Writing code | 25% | "About 56% of sessions consist of writing (25%), fixing (26%), or testing and orchestrating code (5%)." |
| Testing and orchestrating | 5% | same sentence |
| Operating software (deploy, configure, pipelines, monitoring) | 17% (14% to 21% over the period) | "Operating software comprises 17%" |
| Planning or exploring | 14% | "14% of sessions are planning or exploring" |
| Analysis or prose | 13% | "13% produce analysis or prose" |

- [EST] The six figures sum to 26+25+5+17+14+13 = 100.
- Tests alone, refactor alone and languages are not reported separately.

Other Claude Code facts:
- Automation: "79% of conversations on Claude Code were identified as 'automation'", against "only 49% of Claude.ai conversations". Source: https://www.anthropic.com/research/impact-software-development, 28 Apr 2025.
- Feedback-loop interactions were 35.8% on Claude Code and 21.3% on Claude.ai (same page).
- Startup work was 32.9% of Claude Code conversations. Enterprise was 23.8% in the body text and 13% in the intro, so the page is inconsistent (same page).
- Claude Code autonomy is higher than chat in 26 of 31 output types. The median blog-post session on Claude Code has one human prompt, against 13 rounds in chat. Source: https://anthropic.com/research/economic-index-june-2026-report, 26 Jun 2026.
- Claude Code's share of the whole sample: the March 2026 report says it "has grown to represent a large share of sampled traffic" and gives no number. Source: https://www.anthropic.com/research/economic-index-march-2026-report, 24 Mar 2026.

## (b) General assistant use
### Claude.ai (Anthropic Economic Index)
| Measure | Value | Source and date |
|---|---|---|
| Computer and math tasks | 36% | Sept 2025 report, 15 Sep 2025: "While the use of Claude for coding continues to dominate our total sample at 36%." https://www.anthropic.com/research/anthropic-economic-index-september-2025-report |
| Same, Nov 2025 | 34% (peak 40% in Mar 2025) | Jan 2026 report, 15 Jan 2026. https://anthropic.com/research/anthropic-economic-index-january-2026-report |
| Same, Feb 2026 | 35% | Mar 2026 report, 24 Mar 2026 |
| Education (instruction and library) | 12% (Sep 2025), 15% (Nov 2025; 16% in another chapter) | Sept and Jan reports |
| Use case: work / coursework / personal, Nov 2025 | 46% / 19% / 35% | Jan 2026 report |
| Use case, Feb 2026 | coursework 12%, personal 42% | Mar 2026 report: "Coursework: 19% → 12%", "Personal use: 35% → 42%" |
| Single most common task | "modifying software to correct errors", 6% of Claude.ai | Jan 2026 report |
| Debugging and error correction / creating new code | 13.3% / 8.6% of tasks | Sept 2025 report (page showed 16.1% and 4.1% for the earlier version) |
| Output type, chat and Cowork (June 2026) | explanations 17%, documents and reports 15%, guidance 11%, code/technical work "about a sixth" | June 2026 report, 26 Jun 2026 |
| Personal conversations, outputs | explanations 25%, recommendations 22%, documents 6% | June 2026 report |
| Affective conversations | 2.9% of Free and Pro conversations | https://www.anthropic.com/news/how-people-use-claude-for-support-advice-and-companionship, 27 Jun 2025 |
| Affective sub-types | interpersonal advice 2.26%, coaching 1.13%, counselling 0.34%, companionship 0.31% | same page |

- First-party API traffic is more coding-heavy: 46% computer and math (Nov 2025), and office/admin 13% (Jan 2026 report).
- Automation was 45% and augmentation 52% on Claude.ai (Nov 2025).
- Caveat: the affective sub-type values sum to 4.04%, which exceeds 2.9%. The fetch did not explain this, so treat the sub-type values cautiously.

### ChatGPT (NBER w34255, read directly from the PDF)
Source: https://www.nber.org/papers/w34255, Sept 2025. About 1.1M sampled messages, consumer plans, 15 May 2024 to 26 Jun 2025. Figures 7 and 9 are shares of all messages.

| Topic or sub-topic | Share |
|---|---|
| Practical guidance | 28.8% (Fig 9 shows 28.3%) |
| Seeking information | 24.4% (Fig 9: 21.3%) |
| Writing | 23.9% (Fig 9: 28.1%) |
| Multimedia | 7.3% |
| Self-expression | 5.3% |
| Technical help | 5.1% |
| Other or unknown | 5.2% |
| Tutoring or teaching | 10.2% |
| How-to advice | 8.5% |
| Health, fitness, beauty, self-care | 5.7% |
| Creative ideation | 3.9% |
| Specific info | 18.3% |
| Edit or critique provided text | 10.6% |
| Personal writing or communication | 8.0% |
| Translation | 4.5% |
| Argument or summary generation | 3.6% |
| Write fiction | 1.4% |
| Computer programming | 4.2% |
| Mathematical calculation | 3.0% |
| Data analysis | 0.4% |
| Relationships and personal reflection | 1.9% |
| Games and role play | 0.4% |

- Text quoted from the paper: "Practical Guidance has remained constant at roughly 29% of overall usage." "Technical Help declined from 12% from all usage in July 2024 to around 5% a year later."
- The paper's own note: the programming drop "may be because the use of LLMs for programming has grown very rapidly through the API (outside of ChatGPT)".
- Work vs non-work: non-work was 53% in June 2024 and 73% in June 2025 (read directly).
- Among work messages, writing is 40.0%, practical guidance 24.1%, seeking information 13.5% and technical help 10.0% (Fig 8).
- Intent: asking 49%, doing 40%, expressing 11%. The same split is on https://openai.com/index/how-people-are-using-chatgpt/, 15 Sep 2025.
- Fig 9 and Fig 7 disagree by a few points for the same topics. The paper does not explain this in the text I read. I cite both.

## Developer surveys (what developers say, not logged behaviour)
Stack Overflow Developer Survey 2025, https://survey.stackoverflow.co/2025/ai (year from the URL; I did not see a publication date):
- 84% use or plan to use AI tools. 47.1% use them daily.
- Used mostly for: search for answers 54.1%, generating content or synthetic data 35.8%, learning 33.1%, documenting code 30.8%.
- Partly handled by AI: writing code 59%, search 55.8%, learning 47.4%, debugging 47.1%.
- Agent users' use cases: software engineering 83.5%, data and analytics 24.9%, IT operations 18%.
- Do not plan to use AI for: deployment and monitoring 75.8%, project planning 69.2%.
- Caveat from the fetch: the page summary and its tables disagree on some figures.

Not reached:
- JetBrains State of Developer Ecosystem 2025. The blog returned 403, and the survey page had blank chart values.
- Octoverse 2025 (https://blog.github.com/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/, 28 Oct 2025, updated 28 Feb 2026) has no task-type breakdown. It has only 1M+ Copilot coding-agent PRs (May to Sep 2025), TypeScript at #1 with 2.64M monthly contributors, and Dockerfile repos up 120% YoY.
- Stack Overflow 2026 and any other late-2026 surveys: I did not search for them.

## 5. Software sub-kinds (measured only partly)
From https://www.anthropic.com/research/impact-software-development (Apr 2025). These are Claude.ai and Claude Code combined and weighted equally, not Claude Code alone:
- JavaScript and TypeScript: 31% of queries. HTML and CSS: 28%. Python: 14%. SQL: 6%.
- UI/UX component development: 12% of conversations. Web and mobile app development: 8%.
- [EST] Web front-end languages (JS/TS plus HTML/CSS) are about 59% of queries by language, from 31+28. Languages overlap with task type, so this is not a task share. The sources report no standalone mobile, games, refactor or CI figures.

## 6. NOT measured anywhere I found
- A Claude Code task split into frontend, backend, tests-only, refactor, mobile, games or devops. The only agentic split is the six-way one above.
- The programming-language mix of Claude Code sessions in the 2026 data. The June 2026 page says languages are not reported.
- Shares for career/job search, translation, statistics or planning on Claude. The Anthropic categories are O*NET occupation groups or output types, so there is no 500-way request taxonomy. Only ChatGPT gives translation (4.5%) and data analysis (0.4%).
- Claude Code's exact share of Claude traffic.
- Gemini, Copilot or Cursor usage breakdowns. I did not find them in the sources I read.
- Any figure after June 2026. I found no later Economic Index report.

## Caveats and weighting guidance
- [EST] To weight 500 request kinds, treat coding agents as roughly 25% build / 26% fix / 17% operate / 14% plan / 13% analysis-prose / 5% test. Treat chat as a ChatGPT-style split, plus about a third coding for Claude.
- Classifiers differ: O*NET tasks, Clio-style output types and OpenAI's 24 categories.
- Samples are first-party and the classification is automated.
- Shares drift fast. Debugging fell 33% to 19% in seven months.

END OF MEMO
