# Brief W14: cut the brain's per-chat orientation cost on long projects (Opus, medium effort)

Base: `claude/zen-heisenberg-dcu68j`. Read `docs/plan/overnight/RESULTS.md` §7, §8, §9 (brain ×1.6 cost on Sonnet, ×2.0 on Opus long projects; 72 vs 46 turns on the PWA), `engine/detect.py` (boot), `engine/state.py`, `evals/variants/modes2-nohooks` and `candidate2`, a few raw transcripts in `evals/runs/e20longopus.raw/` and `e16longA.raw/` (the `result` and turn counts; find where the extra turns go).

## Deliver (push to `claude/ovn-w14-orientcost`)
1. Diagnosis in `docs/plan/overnight/ORIENT_COST.md`: where the brain's extra turns and tokens go per chat (reading rules, git archaeology, re-reading files, running checks), from the raw rows.
2. Changes that remove the waste without losing continuity, e.g. `brain boot` prints in one block: the earlier chat's branch and the merge command, the features file's next failing item, the last smoke-check result and the files touched last; the Continue/Build procedure says "trust boot's block, do not re-derive"; checks run once per feature, not per turn. Put procedure text changes in a new variant `evals/variants/candidate3` (copy of candidate2 plus your edits) and engine changes in `engine/` with tests.
3. Trial (`evals/run_whole.py`, Sonnet, `--cloud --save-raw`, no hooks layout as candidate2-nohooks): `ovl-pwa,ovl-stats` × arms `candidate2-nohooks` (make it if missing: candidate2 without `.claude/settings.json`) and `candidate3-nohooks`, 2 trials. Budget about $12. Rows `evals/runs/e23orient.jsonl`. Target: same requirements met, cost and turns down ≥ 25%.
4. Tests for boot's new block.

Acceptance: `python3 -m unittest discover -s tests -q 2>&1 | tail -3` and the e23 table (cost, turns, requirements per arm). Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request.
