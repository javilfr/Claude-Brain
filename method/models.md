# Models

Checked on 22 December 2026. The table a command reads is `memory/models.json` (ids, prices, roles, `verified_on`); this page says why. A new model changes that file, then the agent files (`BRAIN budget` names one that disagrees), then this page. `BRAIN ledger` says "price unknown" when a chat ran on a model the table lacks.

## Which model and effort

The first three rows are the owner's own decision (D-23). Eye, guest, illustrator and reader are fixed as well: no statistic moves any of the seven.

| Role | Runs on | For |
|---|---|---|
| main | Opus 5.6, max | The chat he talks to: plans, judges, merges |
| auxiliary | Opus 5.6, high | A chat the main chat opens |
| auxiliary-simple | Opus 5.6, medium | The same, when the piece is small and fully specified |
| builder, researcher, writer | Opus 5.6, medium | Helpers inside a chat |
| mechanical | Sonnet 5.6, medium | Exact edits that a test checks |
| reviewer | Opus 5.6, high | Finished work, once, in a fresh context |
| eye | Opus 5.6, medium | A stranger's look at finished pictures; 10 to 55 cents, depending on how many (D-64, D-67) |
| guest | Opus 5.6, medium | Somebody who uses the app before he does |
| redteam | Opus 5.6, xhigh | One call before a step that is hard to undo |
| illustrator | Opus 5.6, high | One picture he will look at and nothing else; seven of them against everything built before: 22 of 22 comparisons won, $3 to $5 each without the hands of `kits/look/hands`, about a third with them (D-101) |
| reader | Opus 5.6, medium | Reading much at once, several side by side, also as the helpers of a workflow |

Haiku is not used for reading: in one job it found 19 of 20 errors and named some that were none.

- **A chat is opened with model and effort named, a helper with its kind** (`subagent_type`, in a workflow `agentType`). The kind brings both, so leave the effort out, except to raise it as below or where a skill names one, as for the second `illustrator`. A new chat takes the main chat's model but not its effort: left out, it runs at medium. A helper without a kind takes the main chat's effort, so at max it runs at max, and carries all its tools too: together six times the price for the same finds (D-94).
- **Fable only when he names it.** Opus 5.6 beat Fable 5.2 on FrontierCode 2.0 (57.6% against 50.2%, both at xhigh) at $3.12 against $14.19 a task.
- **When work fails its check twice**, raise the effort one step on the same model: medium, high, xhigh, max. First check that the brief was not what was missing.

## Effort

- It sets depth, time and cost; prompt text does not. On FrontierCode the five levels of Opus 5.6 scored between 55.7% and 57.6%, at about $1.35 (medium), $1.83 (high), $3.12 (xhigh) and $12.68 (max) a task.
- On a subscription, changing the effort keeps the cache (Opus 5.5 and later); changing the model loses it, so never change the model in the middle. The main chat stays at max; `brain-create` works at medium by its own header, and the level comes back afterwards (D-51).
- Do not set `CLAUDE_CODE_EFFORT_LEVEL` in an environment: it overrides every helper's own level.
- Reviews and security work never run at low.

## Prices

US dollars per million tokens stand in `memory/models.json`, from https://platform.claude.com/docs/en/about-claude/pricing. All models have a 1M context and 128K output; a Haiku prompt over 100,000 tokens costs five times as much.

## How many at once

There is no fixed number. What he pays is the weekly allowance. On 23 December it went from 7% to 99% in seven hours, while ten chats of one project built in ultracode and a second project built beside them; the first project then stood still for eleven hours. When to ask `BRAIN week` and what to open first stands in `brain-chats`.

## When the model changes by itself

A request a safety filter stops moves the chat to an older Opus, and it stays there. Tell him when that happens.
