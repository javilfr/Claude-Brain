# Brief W10: router agreement on the 500 kinds (plan item M3)

Worker chat (Opus, medium effort). Base: `claude/ovn-integration` (holds W1's `evals/uses/` and W4's finance and personal families). Read `CLAUDE.md`, `docs/plan/uses/MODES.md`, `engine/route.py`, `tests/test_route.py`, `evals/routing.jsonl`, `evals/uses/check.py`, `evals/uses/kinds.jsonl`.

Today `check.py` reports router agreement about 42% (tier exact ~64%, family ~62%); target 90% on both together. Main faults: questions without domain words default to family software; operations, language and personal requests filed as software; size disagreements on deploys, emails, "Go deep" questions.

## Method (keeps it honest)
1. Split the 500 kinds by a fixed hash of the id into dev (odd) and held-out (even). Tune only on dev; report dev and held-out separately. Held-out agreement is the number that counts.
2. Label audit first: where you believe an `expected_route` label is wrong (against `CLAUDE.md`'s size table: "between two sizes choose the smaller"; MODES.md families), change it only with a one-line reason recorded in `evals/uses/label_changes.jsonl` (id, old, new, reason). At most 40 changes in total, and do this before any router change, then freeze labels.
3. Then improve `engine/route.py`: a neutral default family for no-domain questions (personal for everyday questions, knowledge for factual ones), vocabulary for operations (deploy, CI, configure, domain, DNS, cron, server, backup) and language (email, correo, letter, proofread, rewrite, tone), size rules. Keep it deterministic, standard library, fast.
4. Every existing test and `evals/routing.jsonl` line must still pass. Add `check.py --split dev|heldout`.

## Acceptance (run, paste output)
`python3 evals/uses/check.py --split heldout | head -5 && python3 evals/uses/check.py --split dev | head -5 && python3 -m unittest tests.test_route tests.test_uses -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3`
Target: held-out tier+family ≥ 80% (90% stretch); report honestly if not reached.

Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. Push to your branch `claude/ovn-w10-router500`; no pull request. The coordinator (and lead) merge. End with before/after numbers per family on held-out.
