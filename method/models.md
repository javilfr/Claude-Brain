# Models

Checked on 22 December 2026. The table a command reads is `memory/models.json` (ids, prices, roles, `verified_on`); this page says why. A new model changes that file, then the agent files (`BRAIN budget` names one that disagrees), then this page. `BRAIN ledger` says "price unknown" when a chat ran on a model the table lacks.

## Which model and effort

The owner decided the first three rows; no statistic moves them.

| Role | Runs on | For |
|---|---|---|
| main | Opus 5.6, max | The chat he talks to: plans, judges, merges |
| auxiliary | Opus 5.6, high | A chat the main chat opens |
| auxiliary-simple | Opus 5.6, medium | The same, when the piece is small and fully specified |
| builder, researcher, writer | Opus 5.6, medium | Helpers inside a chat |
| mechanical | Sonnet 5.6, medium | Exact edits that a test checks |
| reviewer | Opus 5.6, high | Finished work, once, in a fresh context |
| eye | Opus 5.6, medium | One look at a finished picture; about seven cents |
| redteam | Opus 5.6, xhigh | One call before a step that is hard to undo |
| maker | Opus 5.6, medium | One thing he will look at, whole; low was cheaper and 0.9 worse |
| reader | Opus 5.6, medium | Reading much at once, several side by side, also as the helpers of a workflow |
| scout | Haiku 5.5, low | Finding where something stands; it found 19 of 20 errors in a reading job, and named some that were none |

- **Always name both when opening a chat or a helper.** A new chat takes the main chat's model but not its effort: left out, it runs at medium. A helper without an effort takes the main chat's, so at max it runs at max, and one without a kind carries all its tools too: together six times the price for the same finds (D-94).
- **Fable only when he names it.** Opus 5.6 beat Fable 5.2 on FrontierCode 2.0 (57.6% against 50.2%, both at xhigh) at $3.12 against $14.19 a task. One official guide still prefers Fable for leading other agents, without a measurement.
- **When work fails its check twice**, raise the effort one step on the same model: medium, high, xhigh, max. First check that the brief was not what was missing.

## Effort

- It sets depth, time and cost; prompt text does not. On FrontierCode the five levels of Opus 5.6 scored between 55.7% and 57.6%, at about $1.35 (medium), $1.83 (high), $3.12 (xhigh) and $12.68 (max) a task. Max can overthink routine work.
- On a subscription, changing the effort keeps the cache (Opus 5.5 and later); changing the model loses it. So plan at max and do the routine hours at high in the same chat, and never change the model in the middle.
- Do not set `CLAUDE_CODE_EFFORT_LEVEL` in an environment: it overrides every helper's own level.
- Reviews and security work never run at low.

## Prices

US dollars per million tokens (https://platform.claude.com/docs/en/about-claude/pricing). All have a 1M context and 128K output.

| Model | Input | Write, 5 min | Write, 1 h | Cache read | Output |
|---|---|---|---|---|---|
| Opus 5.6 `claude-opus-5-6` (5.5 the same) | 4 | 5 | 8 | 0.20 | 20 |
| Sonnet 5.6 `claude-sonnet-5-6` (5.5 the same) | 2 | 2.50 | 4 | 0.10 | 10 |
| Haiku 5.5 `claude-haiku-5-5` | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 |
| Haiku 5.5, prompt over 100,000 tokens | 0.50 | 0.625 | 1 | 0.05 | 2.50 |
| Fable 5.2 `claude-fable-5-2` | 8 | 10 | 16 | 0.20 | 40 |
| Fable 5.1 `claude-fable-5-1` | 10 | 12.50 | 20 | 0.25 | 50 |

## How many at once

There is no fixed number. What he pays is the weekly allowance, and it has run out in the middle of a job: thirteen builders used 9 points of it in 26 minutes. `BRAIN week` says in two seconds how much of it all his chats have used and when it starts again; `chats open`, `chats wait` and `status` say it by themselves. If it cannot be read, say so and open first what he is waiting for. Open what the rest of the week can carry and tell him the figure when it cannot carry the plan. Open chats only for parts that are independent and can be checked: each one starts with a cold cache.

## Briefs

- Say the goal and who it is for, the constraints, what done means and how it is checked, what is approved, and for design the patterns to avoid. Leave out "think step by step", "verify twice", "be thorough", token budgets and context countdowns.
- Sonnet and Haiku: add "run a real check before reporting done" and "mention every change you made and anything important that failed".
- A request a safety filter stops moves the chat to an older Opus, and it stays there. Tell him when that happens.
