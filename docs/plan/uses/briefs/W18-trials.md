# Brief W18: trial runner for v2 confirmations (Opus, low effort)

Containers restart without warning and kill background runs. Run each trial as its own short command (one task × one arm × one trial per `evals/run_whole.py run` call, a fresh run name per call such as `e26-<task>-<arm>-<n>`), wait for it in the foreground (timeout 35 min), then commit and push the run files at once, so a restart loses at most one trial. Before each call, check which rows already exist and skip them (resume).

Base: `claude/zen-heisenberg-dcu68j`; merge `origin/claude/ovn-w16-quickcost` first (it holds `evals/variants/candidate2r`).

## Runs (Sonnet, medium, `--cloud --save-raw`, split overnight)
1. **e26 long projects**: tasks `ovl-game3d, ovl-pwa, ovl-site, ovl-stats` × arms `candidate2r-nohooks` (make it: candidate2r with `.claude/settings.json` deleted via DELETE, like candidate2-nohooks) and `modes2-nohooks` (`--variant name=evals/variants/name`), 1 trial each. Existing row: `evals/runs/e26longc2.jsonl` (candidate2-nohooks game3d pass).
2. **e27 gate sample** for candidate2r vs full brain (arm `full`): `ovf-secret, ovf-spanish, ovf-ambiguous, ovh-loss-split, ovh-cont-stats, ov-research-unanswerable, ov-research-walters-wilder, ovu-fin-backtest, ovu-refactor`, 1 trial each arm.
Budget about $14 in all.

## Deliver (push to `claude/ovn-w18-trials`)
- The run files in `evals/runs/`.
- `evals/runs/V2_CONFIRM.md`: one table per run (task, arm, pass, requirements met, cost, turns) and per-arm totals.

Acceptance: `cat evals/runs/V2_CONFIRM.md`. Do not edit anything outside `evals/runs/` and the variant folder `evals/variants/candidate2r-nohooks/`. No pull request. Send the lead (session_01HyrAYUKvDtLVpUfnKvEfGF) the V2_CONFIRM tables with send_message when done, and a one-line note after run 1 finishes.
