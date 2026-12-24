# Contract compatibility

| Version | Released | What changed | Migration |
|---|---|---|---|
| 1 | 2026-11-10 | First version: `.brain/project.json`, `STATE.md`, `requirements.jsonl`, `PLAN.md`, `DECISIONS.md`, `memory/`, `ext/`, `log/`; owner files `STATUS.md` and `NEEDS_YOU.md` | none |

Rules:

- A schema file is frozen once released. Readers ignore keys they do not know.
- New optional keys with defaults do not need a new version.
- A rename or removal needs the next integer, and with it a way to bring older projects up to date. There is none today, because only version 1 exists: it was taken out on 24 December 2026 and is in the git history.
- Every released version has a frozen project snapshot in `evals/fixtures/`, opened and validated by CI on every change to the brain.
