# Brief R1/R2/R3: baseline trials, plain against the brain (Opus 5.5)

**Goal.** Measure quality, time and token cost for plain Claude Code and the live brain on the same tasks, on the owner's setup. This is not a pass/fail test. Every trial keeps its final output, so its quality can be judged afterwards (Q1's scorer). Deadline: all your trials pushed by **21:15 UTC**.

**Base.** `main`, at or after the commit that adds `run_whole --save-output`. Your branch is `claude/r<N>-baseline`. Push only there.

**Command.** Run one trial per call: one task, one arm, `--trials 1`. Run it in the foreground (it takes 30 min at most), and commit and push after each, because restarts kill background runs. Before each call, check which rows already exist and skip them.

```
python3 evals/run_whole.py run <RUN> --split overnight --tasks <TASK> --arms <ARM> --trials 1 \
  --model opus --effort <EFFORT> --cloud --save-raw --save-output --work-dir /tmp/bw-<RUN>
git add evals/runs && git commit -m "<RUN>: <TASK> <ARM>" && git push origin HEAD:claude/r<N>-baseline
```

Arms are `plain` and `full`. Alternate arms task by task (plain, full, full, plain, …) so that time of day doesn't bias either arm. Two trials per task and arm.

**Your slice.**

| Runner | RUN | Effort | Tasks |
|---|---|---|---|
| R1 | qb-r1 | medium | ovh-vis-pwa, ovh-vis-canvas, ovh-omit-recipes, ovu-refactor, ovu-perf, ovu-addtests |
| R2 | qb-r2 | medium | ov-research-unanswerable, ov-research-deepresearch-bench, ovu-memo, ovu-email-es, ovu-dash, ovu-fin-macro-h, ovu-fin-sell-h |
| R3 | qb-r3 (long) and qb-r3h (high) | medium for ovl-stats and ovl-pwa (long projects, 1 trial each arm first, a second if time allows); then high for ovu-refactor and ovu-memo (1 trial each arm) | as listed |

**Report** to the lead (send_message, session_id "@parent") when done, or at 21:15 with whatever is finished. Per task × arm: the trials, the hidden-check share met (req_met/req_total), minutes, tokens and cost. Also any infra errors.

**Rules.**
- Never change brain files.
- Never skip a test.
- No model id in repo files.
- Spend cap: R1 $20, R2 $20, R3 $30.
