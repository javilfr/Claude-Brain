# Models

Model ids, prices, the default model and effort for each role, the escalation order and limits live in `memory/models.json`, with a `verified_on` date; each agent file sets its own model and effort. A new release changes that file, the agent files and the facts that name models. When `boot` warns the file is past its re-check period, verify against current documentation before relying on it.

## What each role is for

| Role | Used for |
|---|---|
| Lead | Running the session and talking to the owner |
| Deep lead | New-project architecture, a root cause nobody can find, synthesis across many inputs |
| Reviewer | Defects against the ledger, in a fresh context |
| Red team | One bounded call at a one-way decision |
| Builder | Implementation with a real check; failures re-run one step up |
| Writer | Prose, translation, long-form |
| Researcher | Sourced questions |
| Scout | Bulk reading and extraction, inputs under 100K tokens |

## Fable versus Opus

On Anthropic's coding benchmark, Opus 5.5 at medium solved 93.1% of tasks at $0.22 per solved task; Opus at high 95.5% at $0.30; Fable 5.2 at high 96.3% at $1.39. So the escalation order is Opus medium, Opus high, then Fable. Fable at low (94.6%, $0.39) suits a task that is hard but well specified. Fable leading Sonnet helpers cost 19% more than Opus for about the same score: Fable earns the lead seat when planning itself is the hard part.

The owner picks the session model; the brain does not switch it, because a switch discards the cache. A helper with no model set inherits the lead's, and on some plans Fable is billed from usage credits; a scripted or scheduled run does that without asking. So every agent file sets model and effort, and no scheduled task runs on Fable. The per-call model overrides the file, which is how a reviewer runs on a different model from the author.

## Effort

Effort, not prompt text, controls depth, time and cost. Medium is the brain's default for most roles (`memory/models.json`; the API's own default differs by model, so every agent file sets its effort); high helps hard coding and long agentic work; on research it bought little. Low is not safe everywhere: Opus at low scored 34 points lower than medium on a defect-search benchmark. Sonnet at low sometimes reports code done without a real check, so builders run at medium. xhigh and max only for a named hard problem. Changing effort mid-session keeps the cache on Fable 5.1 and later, Opus 5.5, Sonnet 5.5 and Haiku 5.5 when the chat runs on a subscription or an API key (Claude Code 2.1.260 or later); on Bedrock, Google Cloud or behind a gateway it still discards it. Changing the model, turning fast mode on or off, and a skill or command that sets its own model always discard it, which is why no brain skill sets a model and agents do (a helper has its own cache). Source: `https://code.claude.com/docs/en/prompt-caching.md`, read 2026-12-03.

## Briefs to any tier

Say: the goal, the constraints, who the output is for and why, what "done" means and how it is checked, which actions are approved, and for design the specific patterns to avoid. Leave out "think step by step", "verify twice", "be maximally thorough", "always use a subagent", "minimise tool calls", unscoped "never" rules, hard sentence-length rules, token budgets, context countdowns and "treat that answer as done". On Fable 5.2 these lower quality or raise cost; cautious notes pile up and are followed too literally.

For Sonnet and Haiku helpers, do include the run-a-real-check instruction: both sometimes report work done without one at lower effort.

## Fable 5.2's narrow limits

On accelerator kernel optimisation and LLM architecture it performs at about Opus 5.5's level. It declines penetration testing, exploit and binary-analysis work and most research biology; finding vulnerabilities in source code is allowed. Route the declined kinds to Opus from the start, because a safety fallback leaves the session on the fallback model (Opus 5 for biology, Opus 4.8 for security work) and loses the cache. Opus 5.5 can fall back on such work too. Tell the owner if a fallback happens.
