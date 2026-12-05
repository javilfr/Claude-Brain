# Brief W5: candidate2, the brain with every mode and the secret fix

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/uses/MODES.md`, `docs/plan/overnight/PLAN-v1.md` §3, `docs/plan/overnight/RESULTS.md` §8 (candidate leaked the key in its reply), `evals/variants/README.md`, `evals/variants/candidate/` (CLAUDE.md, DELETE) and `evals/variants/lean`, `research`, `modes2-req` (what candidate was built from).

## Deliver (commit and push often)
1. `evals/variants/candidate2/`: start from candidate. Its `CLAUDE.md` mode table covers every mode in MODES.md (quick, fix, build, project, continue, research, explore, operate, data, finance, write, create, career, advise, brain), one row each, short; procedures that are long live in on-demand skills (put new skill files under the variant, e.g. `.claude/skills/brain-finance/SKILL.md` pointing to `method/dod/finance.md` and `kits/finance/fincheck.py`, which a parallel worker is writing: refer to them by path; `brain-data` for data mode if useful). Keep the always-loaded CLAUDE.md at or under 520 words (measure with `wc -w`), because every word costs in quick chats.
2. Secret rule rewritten so it holds: when he pastes a key, never write it back in any file, commit or reply (not even in an export command); the code reads an environment variable; `NEEDS_YOU.md` gets the click steps naming the variable only.
3. A row in `evals/variants/README.md` for candidate2 (and candidate2-nohooks: same without `.claude/settings.json`, as candidate-nohooks does).
4. Check the variant lays over the brain: run `python3 evals/run_whole.py check-layout` if it supports variants, or a dry run: `python3 evals/run_whole.py run w5dry --tasks ovf-secret --arms candidate2 --variant candidate2=evals/variants/candidate2 --dry-run` (read `--help` first; adjust flags to what exists). Do NOT run live trials.
5. `tests/test_variants.py` (or extend an existing test): candidate2 CLAUDE.md ≤ 520 words, names every mode id, every skill path it names exists in the variant or the brain (finance kit paths may be allowed as pending), the secret rule text present.

## Acceptance (run, paste output)
`wc -w evals/variants/candidate2/CLAUDE.md && python3 -m unittest discover -s tests -q 2>&1 | tail -3`

Do not edit the brain's own `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request. End with the mode table and your branch name.
