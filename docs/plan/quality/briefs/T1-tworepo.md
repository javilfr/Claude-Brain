# Brief T1: the attached project repository works perfectly (Opus 5.5, medium)

**Owner's request (5 Dec):** "You must ensure it works perfectly when adding a certain repository to save the project we are building and work on."

His chats attach two repositories: the brain (`Claude-Brain`) and a project repository, which is often empty at the start. Everything about the project must live in the project repository, and the brain repository must only gain learning-inbox records. Read `docs/TWO_REPOS.md`, `CLAUDE.md` (the live brain since M1, D-20) and `.claude/skills/brain-project/SKILL.md`.

**Base and branch.** Base `main`; your branch is `claude/t1-tworepo`. Push only there; the lead merges.

**What "works perfectly" means (each item is a scripted check):**
1. **New project in an empty attached repository.** "New project: …" or "Build me …" creates the project's files and `.brain/` (project.json, features, progress, decisions, NEEDS_YOU) in the project repository. M1 removed the `brain-new` skill: check that `brain-project` and `BRAIN boot` still initialise a new project; if not, fix it in the engine or the skill.
2. **Nothing about the project goes into the brain repository.** The brain's diff after the chat holds only `learning/inbox/*`. No project files, no `.brain/` and no project name appear in brain files.
3. **Saved and pushed.** Each feature is committed and pushed to the project's remote. A chat that is cut short or loses its container is continued by the next chat ("Continue"), with nothing lost, both with user-level hooks and without any hooks.
4. **Merged into the project's `main` by the brain** (owner rule since 5 Dec: never ask him). `BRAIN release --run-gates --push` merges into the project's `main` only on a green gate, never forced. When there is no deploy gate, the project's own checks are the gate.
5. **An existing (non-empty) project repository** is adopted on "Continue" or on a first request without a `.brain/`, without rewriting the owner's files.

**How.**
- Extend `--layout tworepo` in `evals/run_whole.py` (or add `evals/tworepo_e2e.py`) with tasks for items 1–5. Each task has a bare-remote project repository, a hidden check script for items 1–5, and a 2–3 chat sequence with the container lost between chats.
- Unit-test every check (`tests/test_tworepo_e2e.py`) with fakes, no model calls.
- Then run it for real on Opus 5.5 at medium effort with the live brain, `tworepo-nohooks` and `tworepo-hooks` arms, 2 trials each. Run one trial per command, and push after each one, because restarts kill background runs. Cap $25.
- Fix every failure at its root, in the engine, a skill or `CLAUDE.md` wording. Each fix comes with a test, and the failing trial is re-run after the fix. A change to `CLAUDE.md` wording must stay within the mode table's style, so mention it to the lead before changing it.

**Acceptance.**
- `python3 -m unittest tests.test_tworepo_e2e tests.test_tworepo -q` OK.
- The full suite, `python3 -m unittest discover -s tests -q`, OK.
- Real runs: every item passes in every trial after the fixes, with the run files committed.

**Rules.**
- Never run `evals/mutate.py` in the live checkout.
- Never skip a test.
- No model id in repo files.
- Secrets are never written anywhere.
- Report to the lead with send_message (session_id "@parent"): the table (item × arm × trial), every defect found and its fix, and the cost.
