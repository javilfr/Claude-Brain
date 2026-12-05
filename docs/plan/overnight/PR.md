# Pull request description (paste when merging tonight's work into main)

**Title:** Overnight programme, 5 Dec: fifteen-mode brain (candidate4), finance mode, two-repository continuity

**Description:**

What changes for new chats:
- The always-loaded `CLAUDE.md` is a fifteen-mode table (about 510 words). Procedures load as skills only when a mode needs them (decision D-20).
- Finance mode: `brain-finance` skill and `kits/finance/fincheck.py`.
- Per-kind project gates and a research claim checker.
- Continuity without hooks:
  - boot saves the request and restores the earlier chat's branch;
  - checkpoint snapshots unfinished work;
  - `brain close --push` records, commits and pushes in one call;
  - `brain hooks install --user` puts the hooks back at user level.

Evidence (`docs/plan/overnight/RESULTS.md`, `PLAN-v3.md`):
- Long projects over four chats, container lost between each: brain 12/12, plain 6/12.
- Pasted key: plain wrote it into a file on Sonnet and Opus; the brain never did.
- One-chat kinds: tie, at about 1 cent more per quick chat.
- Regression gate against the previous brain: ties on all six kinds at 0.87× the cost; research within noise, with the proven procedure kept.

Checks: full test suite green on the merged branch; `brain lint` 0 errors.
