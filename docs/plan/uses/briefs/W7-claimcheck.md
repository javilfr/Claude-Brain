# Brief W7: research claim checker (plan item R1)

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/overnight/PLAN-v1.md` §3.6 and §6 item R1, `evals/research_grade.py` (how the research grader checks citations and caches pages), `.claude/skills/brain-research/`, `evals/variants/research/` (the winning procedure: evidence log, claim ids).

## Deliver (commit and push often)
1. `kits/research/claimcheck.py` (standard library): `claimcheck.py <memo.md> [--cache DIR] [--offline]` parses claim ids with URL and quoted sentence (support the evidence-log format the research variant prescribes; document the format), fetches each URL once (cache on disk), and reports per claim: reachable, quote present (whitespace and punctuation normalised, case-insensitive), every number in the claim present on the page, PDF (flag "unchecked", not fail), bot wall or 403 (flag, not fail). Last line `PASS n/n` or `FAIL k/n ids`. Exit 0/1.
2. `tests/test_research_check.py` using local fixture pages served from a temp HTTP server or `--offline` cache files: reachable, quote present, quote absent, number absent, PDF, wall.
3. `kits/research/README.md`, and a line in `evals/variants/research` procedure is NOT to be edited; instead write the one sentence the procedure should gain into your final message.

## Acceptance (run, paste output)
`python3 -m unittest tests.test_research_check -q && python3 kits/research/claimcheck.py --help && python3 -m unittest discover -s tests -q 2>&1 | tail -3`

Do not edit `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`, `evals/variants/`. No pull request. End with your branch name.
