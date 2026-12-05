# W12: does the model pick the right mode?

Held-out split (CRC-32 of id even, 251 kinds). `claude -p`, sonnet, effort low, one turn, no tools, candidate2's CLAUDE.md as system prompt, from a temp folder (`BRAIN_NO_CAPTURE=1`). Cost: **$1.47** total (20-kind sample first: $0.12). Rerun: `python3 evals/uses/modepick.py --report-only`.

## Result

| | mode | size | both |
|---|---|---|---|
| model pick (held-out) | **83.3%** | **68.1%** | 57.4% |
| deterministic router, W10 after tuning (held-out) | n/a (no mode output) | tier 83.3% | tier+family 68.1% |

The model's mode pick is good (fix 100%, advise 100%, project 100%); its size pick is the weak point and is lower than the router's tier (68.1 vs 83.3). Size errors lean upward: 57 too big vs 23 too small.

By family (mode / size): career 76.9/69.2, data 88.0/88.0, finance 80.0/44.0, knowledge 71.4/65.7, language 84.0/60.0, meta 62.5/87.5, operations 70.6/64.7, personal 94.1/35.3, software 90.7/77.9.

Worst modes (mode / size): quick 61.1/72.2, explore 63.6/36.4, brain 62.5/87.5, operate 70.6/64.7, advise 100/33.3, finance 80/44.

Top confusions (expected -> picked): quick->advise 5, build->project 3, operate->fix 3, quick->explore 2, finance->research 2, research->advise 2, write->build 2, brain->fix 2.
Top size errors (mode, expected->picked): advise 0->1 ×10, write 2->1 ×9, finance 1->2 ×7, finance 0->1 ×6, build 2->1 ×5, quick 0->1 ×5, operate 1->2 ×5.

## Three proposed changes to candidate2's mode table (not applied)

1. **Put the size in the table.** Add a Size column: quick 0, advise 0 (1 if sources needed), explore 0–1, fix 1, operate 1, finance 1 (2 for a backtest or model), write 1 (2 for long pieces: chapter, speech, contract), build 2, continue 2, project 3. Today size lives only in the root CLAUDE.md, so the model guesses; this targets the 57 over-sized picks.
2. **Split quick from advise and explore by stakes, not topic.** quick: "any question answerable in a few lines, any topic, including health/travel/code"; advise: "a decision with risks or money at stake"; explore: "needs reading this repo's files". Targets quick->advise/explore (7) and explore's 36% size.
3. **Sharpen three boundaries with one example each.** operate vs fix: "something that was running is down or misconfigured = operate"; build vs project: "fits in one chat = build, even if it is an app"; brain: "anything about the brain itself or this chat's cost/status/handover, including 'the brain seems broken'". Targets operate->fix 3, build->project 3, brain->fix 2.
