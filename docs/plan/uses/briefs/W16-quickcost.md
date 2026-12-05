# Brief W16: quick chats at plain's cost (plan item M2; Opus, low effort)

Base: `claude/zen-heisenberg-dcu68j`. Read `docs/plan/overnight/RESULTS.md` (e14cost: floor $0.038 vs plain $0.037; lean $0.045), `evals/variants/candidate2/` (CLAUDE.md 518 words, skills, agents, DELETE), `evals/variants/lean`, `evals/variants/floor`, `evals/run_whole.py`. Tonight's e24quick (rows `evals/runs/e24quick.jsonl`, raw in `e24quick.raw/`): plain $0.050, candidate2 $0.069 per quick or owner-fit chat, same pass rate.

## Deliver (push to `claude/ovn-w16-quickcost`)
1. Measure where candidate2's extra tokens come from on the first turn: from raw rows (`usage.cache_creation_input_tokens`, `cache_read_input_tokens`) and one-shot `claude -p "Reply OK"` probes (from a temp copy of each variant laid over the brain, as run_whole builds it; `BRAIN_NO_CAPTURE=1`): CLAUDE.md words, skill descriptions listed, agent descriptions listed, MCP or hook output, anything else. Table in `docs/plan/overnight/QUICK_COST.md`.
2. Build `evals/variants/candidate2q`: candidate2 with the cheapest form that keeps every mode reachable (e.g. fewer, shorter skill descriptions; agents trimmed to builder, reviewer, researcher, scout; mode table rows shortened; procedures in skills). Keep the secret rule, owner rules and the folder sentence (without it answers land in the brain folder: e14 floor failed 4/6). Keep `tests/test_variants.py` passing (extend it for candidate2q).
3. Trial: quick and owner-fit tasks (`ov-quick-*`, `ovf-*`, 11 tasks) × arms `plain,candidate2q`, 2 trials, Sonnet, `--cloud --save-raw`; rows `evals/runs/e25quickq.jsonl`. Budget about $4. Target: same pass rate as plain and cost ≤ plain + $0.005 per chat; report honestly if not.

Acceptance: `python3 -m unittest tests.test_variants -q && head -40 docs/plan/overnight/QUICK_COST.md` and the e25 table. Do not edit `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`, other variants. No pull request.
