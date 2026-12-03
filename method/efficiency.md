# Efficiency

The evidence behind the cost rules in `CLAUDE.md` and brain-build. Read it when a cost decision is unclear.

## Where the money goes

Two measurements at list prices, and they disagree on purpose:

| | cached re-reads | cache writes | output |
|---|---|---|---|
| One short session | 7% | 36% | 57% |
| A two-week project: 29 lead sessions, 20,636 turns, $2,682 | 43% | 34% | 22% |

In a short session, output is the cost: one output token costs as much as 100 to 200 cached-input tokens, depending on the model, so short reports and edits instead of rewrites come first. In a long one, the conversation itself is the cost: every turn re-reads all of it. The median turn in that project carried 273,000 tokens, and the eleven sessions that ran past 800 turns were 69% of all spend; one ran 84 hours and cost $425. The unit that matters is cost per finished task: a cheap attempt that fails pays twice.

**One context rule.** Past about 200,000 tokens of context (or 60% of a smaller window), finish the current item and hand over. At that weight each further turn re-reads about $0.04 before it does anything; a fresh chat that boots from the state file starts near 40,000, so the handover pays for itself within about ten turns. `brain checkpoint` prints the weight once it passes the mark. That project used four different marks (30, 40, 50 and 60%); this is the one. Claude Code now compacts by itself near 400,000 tokens on the models with a million-token window, but not in a chat woken by a scheduled task, which runs to the full million; the mark stays at 200,000 because the cost is the re-read on every turn, not the limit.

**One idle rule.** The cache has a lifetime, and each turn inside it renews it: one hour for the main chat on a subscription inside the plan's usage, five minutes once the chat is billed from usage credits or an API key, five minutes for every helper. The first turn after a longer gap writes the whole conversation again at the write price, which is twice the input price for the one-hour cache and 1.25 times for the five-minute one. For that 273,000-token median chat on Fable 5.2 a turn costs $0.05 warm and $4.37 after the gap ($2.18 on Opus 5.5): about eighty times more, before any work. So:

- A wake-up exists for an event (a usage limit lifting, a build finishing), not as a heartbeat. That project woke chats every 60 to 90 minutes, which is the dearest spacing there is: each wake-up paid the full re-write.
- Before leaving a heavy chat for more than its cache lifetime, hand over (or compact) while it is still warm. A summary made warm reads the conversation at the read price; made cold, it pays full input for all of it. Coming back is then a fresh chat near 40,000 tokens.
- A helper left waiting more than five minutes for an answer from the lead starts cold again, so a brief holds everything the helper needs and the helper is not parked mid-task.

Source: `https://code.claude.com/docs/en/prompt-caching.md` and `https://platform.claude.com/docs/en/about-claude/pricing.md`, read 2026-12-03.

- Healthy sessions read about 80% or more of input from cache; lower means something broke it. Always-loaded text that changes mid-project (a date, a status line) rewrites the cache on every request.
- Each avoided turn saves a re-read and a wait, so independent read-only calls go out together.
- Running cheap first and re-running only failures at higher effort solved about 97% of tasks at about $0.17 each, against 95.3% at $0.29 for everything at high: about 40% less for a higher pass rate. It works only when each item has a check that can fail.

## Time: Parkinson's law

Work expands to fill the time available, so no time budget in the brain is a generous fixed number. One algorithm (`engine/timebox.py`) sets each one from evidence and gives it two marks: a **target** (what to aim for) and a **stop** (where a decision is made instead of more waiting).

- **Target** = the median of the recent observed durations (the last 20). **Stop** = their conformal 90th percentile times a safety factor. Old, slower runs age out, so budgets shrink as the work gets faster.
- **No evidence yet**: the estimate is the target and twice it the stop; with no estimate, the old fixed value, which is also the cap: evidence can only tighten a budget below what was allowed before.
- **A run that hits the stop** is censored, not a duration: each consecutive one doubles the next stop (up to the cap); the first run that finishes resets it.
- **At the stop**: deliver what is there, split or re-size the rest, or report what is left and why. Never quietly extend.

Where it applies:

| Budget | Before | Now |
|---|---|---|
| `brain run`, gates, helper checks | 3600 s fixed | the default until 5 successful runs, then 3 x their 90th percentile (never under 120 s; a killed healthy build costs a whole re-run). Failures do not shorten it. `--timeout` overrides. |
| `brain req verify` checks | 600 s fixed | the same rule, capped at 600 s |
| live check after `brain release` | 120 s fixed | learned from earlier deployments, at least 30 s, capped at 120 s |
| radar requests | 6 s per source | learned from that source's own latency, 1.5 s to 6 s |
| a size 0 or 1 request (`brain boot`) | none | 3/6 and 20/40 minutes (target/stop), calibrated by `mlearn` from closed sessions; `brain close --tier` records the timebox as the estimate so the calibration learns |
| a plan ticket (`plan schedule`, `plan packet`) | `est`, often the cautious 80th percentile | target = calibrated median, stop = calibrated 80th percentile (or twice `est`) |
| a helper (`hr hire`) | tokens only | a time wage per size (8, 20, 45, 90 minutes, stop twice that) in the brief's `<timebox>`, tightened by the minutes settled hires really took; `hr settle` flags OVER TIMEBOX |

Not applied, on purpose: eval graders keep their fixed timeout (a learned limit could fail a valid trial and bias a measurement), and the 120-minute checkpoint lease stays fixed (it guards against two sessions writing at once; shortening it trades safety, not effort). `brain timebox` shows the learned budgets.

## Helpers

Multi-agent work used about 15 times the tokens of a chat in Anthropic's measurements; it pays only for bulky, parallel work. Every helper starts with a cold cache, and its cache lasts five minutes: a helper that must wait longer and then resume (a reviewer called back, a build watcher) can be given the one-hour cache in its agent file (`experimental: cacheTtl: 1h`), which doubles its write price and so pays only when the wait is real.

Many similar items, each with a check (forty files to convert, a list of pages to verify), fit a saved workflow script better than separate hires: it fans out, pauses at a usage limit and resumes. It is the dearest tool there is, so it runs only on the owner's word and at the small size.

Measured on 122 settled hires of the first large project: a medium task took a median of 152,000 tokens against a wage of 24,000, a large one 327,000 against 100,000, and 93% ran over. The wages were guesses and nothing fed the results back, because the contracts stayed in the project. `brain learn harvest` now takes them in, and `hr hire` prices from what hires really used. Say the model the helper will really run on (`hr hire --model`), or the lesson is filed under the wrong one.

## Output

Short reports. Edits, not whole-file rewrites. No restating. No "think step by step" lines: effort sets depth. Very large single writes timed out in earlier projects, and a 2.6 MB paste ended a session, so large content lives in files and the conversation carries paths.

## Quiet-machine gates

A release was once blocked by a 2,652 ms load time against a 2,600 ms budget, measured while other agents shared the processor. Re-run a failed timing check alone before calling it red.

## Fast mode

It costs double and, on a subscription, is billed from usage credits. It stays off unless the owner asks.
