# Brief W13: learned classifier beside the rule router (Opus, low effort)

Base: `claude/ovn-w10-router500` (W10's rule router: held-out 68.1%, dev 81.5%). Read its `evals/uses/W10-router-report.md`, `engine/route.py`, `engine/mlearn.py`, `evals/uses/check.py`.

## Deliver (push to `claude/ovn-w13-mlrouter`)
1. A standard-library multinomial naive Bayes (or logistic regression by plain gradient descent) over word and bigram features of the example text (accent-folded, as route.py folds), trained ONLY on dev kinds plus `evals/routing.jsonl`, predicting family and size. Stored as a small JSON model in `engine/` data (`engine/route_model.json`), built by `evals/uses/train_router.py` (deterministic).
2. A hybrid in `engine/route.py`: rules first where they are confident (triggers, explicit forcing words), the model where rules are unsure or default; a flag to turn the model off.
3. Report held-out agreement for rules alone, model alone, hybrid. Keep the hybrid only if held-out improves by at least 5 points and every existing test and `evals/routing.jsonl` line passes; otherwise leave route.py unchanged and report.
4. Tests in `tests/test_route_model.py` (training deterministic, model file matches a rebuild, hybrid falls back when the file is missing).

Acceptance: `python3 evals/uses/check.py --split heldout | head -4 && python3 -m unittest tests.test_route tests.test_route_model tests.test_uses -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3`. Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`; do not change `kinds.jsonl` labels. No pull request.
