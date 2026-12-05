# Shared layout for quality tasks (Q1 reads it, Q2 writes it)

One folder per task, `evals/quality/<id>/`:

- `task.json`: `{"id", "kind": "app|code|research|document|stats|finance|longproject", "prompt": "<what the owner would say>", "setup": "<optional folder copied into the project first>", "chats": 1 (or more for long projects), "rubric": "rubric.md"}`.
- `setup/` (optional): starting files for the project.
- `checks/check.py`: graded hidden checks. It is run as `python3 -I checks/check.py <output-project-dir>`, needs no network, and finishes in under 5 minutes. It prints one JSON object on its last line: `{"checks": [{"id": "...", "weight": 1-5, "score": 0.0-1.0, "note": "..."}]}`. The score A is the weighted mean × 100. Checks are graded rather than all-or-nothing wherever possible: the share of hidden tests passed, of features working, of numbers reproduced.
- `rubric.md`: 4–6 criteria for this kind (from `evals/quality/rubrics/<kind>.md`), with anchors for 2, 5 and 8 out of 10, written before any trial.
- `ladder/L0` … `ladder/L4`: five complete outputs of known, decreasing quality. L0 is the reference, an expert-level answer. Each later level adds controlled defects (`ladder/LADDER.md` says which): fewer edge cases, shallower analysis, weaker design or writing, a wrong number, a missing unasked-but-expected element. The levels must stay plausible, not broken.
- `hidden/` (optional): data or inputs used only by the checks.

Graders and ladders never go into a trial's brain copy (`run_whole` leaves out `evals/graders` and, after Q1, `evals/quality`).
