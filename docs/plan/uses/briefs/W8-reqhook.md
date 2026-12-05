# Brief W8: save the request by script (plan item C2)

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/overnight/PLAN-v1.md` §6 item C2, `docs/plan/overnight/RESULTS.md` (E3d, "Saving the request by script"), `evals/variants/modes2-req/` (the proven prototype hook), `.claude/settings.json`, the brain's existing hooks and `tests/test_wip.py`, `engine/state.py` (wip and chat-branch code), `engine/detect.py` (boot).

## Deliver (commit and push often)
1. Move the prototype UserPromptSubmit hook into the brain proper (script under `bin/` or `engine/` hook entry point as the existing Stop/SessionStart hooks are done; registered in `.claude/settings.json`). It appends each message with a timestamp to `.brain/REQUESTS.md` of a brain-managed project or a new git project beside the brain, never in an unmanaged existing repository (decide "unmanaged existing" as: has commits from before this chat and no `.brain/`), never in the brain itself; pushes the wip branch only where a remote exists; never fails the prompt (any error → silent exit 0); strips anything that looks like a secret key (`sk-`, `wk_live_`, `ghp_`, long base64/hex tokens) before writing, replacing it with `[secret removed]`.
2. `brain boot` shows the latest saved request (one line, truncated) when the project has `.brain/REQUESTS.md`.
3. Tests in `tests/test_wip.py` (new cases): managed project gets the line; unmanaged existing repo gets nothing; brain repo gets nothing; secret stripped; error path exits 0; boot shows the last request.
4. Setup-script lines for user-level hooks (owner's two-repository chats): write them to `docs/plan/overnight/NEEDS_YOU-hooks.md` as a ready-to-paste block with click steps, not applied.

## Acceptance (run, paste output)
`python3 -m unittest tests.test_wip -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3 && python3 bin/brain doctor 2>&1 | tail -3`

Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request. End with your branch name.
