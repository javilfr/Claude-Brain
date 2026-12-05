# Brief W12: does the model pick the right mode? (Opus, low effort)

Base: `claude/zen-heisenberg-dcu68j` (holds `evals/uses/`, candidate2, W10 is on `claude/ovn-w10-router500`). Read `docs/plan/uses/MODES.md`, `evals/variants/candidate2/CLAUDE.md`, `evals/uses/check.py`, `evals/uses/W10-router-report.md` (on W10's branch).

In a real chat the model reads the mode table in CLAUDE.md and picks the mode itself; `engine/route.py` only prints a hint at boot. So the number that matters is the model's own pick.

## Deliver (push to `claude/ovn-w12-modepick`)
1. `evals/uses/modepick.py`: for each kind (default: the held-out split as W10 defines it, CRC-32 of id even), calls `claude -p` once from a temp folder outside any repo (`BRAIN_NO_CAPTURE=1`), with candidate2's CLAUDE.md given as the system prompt (`--append-system-prompt` or `--system-prompt-file` as the CLI supports; check `claude --help`), asking only: "Which mode from the table would you use for this request, and what size (0-3)? Reply as JSON {\"mode\":..., \"size\":...}. Do not do the task." plus the example request. Model sonnet, effort low, `--max-turns 1`, no tools. Caches answers in `evals/uses/modepick_cache.jsonl`; resumable; prints cost.
2. Report agreement with `mode` and `size` in kinds.jsonl overall, per family, per mode, and a confusion list; compare with the deterministic router (W10's numbers). Budget: under $6 for 251 kinds; run a 20-kind sample first and show its cost.
3. `evals/uses/MODEPICK.md` with the numbers and the three most useful changes to candidate2's mode table wording (do not edit the variant; propose).
4. `tests/test_modepick.py` for parsing and scoring (no Claude calls).

Acceptance: `python3 -m unittest tests.test_modepick -q && head -30 evals/uses/MODEPICK.md`. Do not edit `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`, variants. No pull request.
