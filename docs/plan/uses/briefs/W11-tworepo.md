# Brief W11: the brain fully functional in two-repository chats

Worker chat (Opus, medium effort). Base: `claude/zen-heisenberg-dcu68j`; W8 (request hook, branch `claude/ovn-w8-reqhook`) may merge first: fetch and merge it before you start if its acceptance passes, and build on it.

## The problem (cited: `docs/research/round5/01-anthropic.md` line 54, from https://code.claude.com/docs/en/cloud-environments)
The owner's chats attach two repositories: the brain and the project. In such a session Claude Code loads each repository's CLAUDE.md, skills and agents, but **no repository's `.claude/settings.json` hooks**. So `.claude/hooks/session_start.py` (restore hint, earlier chat's branch), `session_end.py` (session capture, wip autosave) and `guard_paths.py` (learned zone guard) and the new UserPromptSubmit request hook (W8) never run there. Trials: brain without hooks recovers lost containers 6/6 (boot names the earlier branch), but loses a chat cut in its first two turns (0/3) and records no session unless `brain close` is run.

## Deliver (commit and push often to `claude/ovn-w11-tworepo`)
1. **Hookless fallbacks, so every must-happen step also runs without hooks:**
   a. `brain boot "<request>"` saves the request to the project's `.brain/REQUESTS.md` (same rules and secret stripping as W8's hook; skip if the hook already saved the same text this session) and pushes the wip branch where a remote exists.
   b. `brain boot` detects a previous session that never closed (inbox or marker) and records it (the repair path; make sure it exists and is tested).
   c. `brain boot` prints one line saying whether hooks are active in this chat (SessionStart hook writes a per-session marker; absent marker → "hooks: off (two-repository chat?) — fallbacks on: checkpoint pushes, close records").
   d. `brain checkpoint` also does the wip snapshot the Stop hook would (check it does; test it).
   e. The learned-zone guard has a hookless backstop: `brain learn verify` or a lint run by `brain checkpoint` refuses to commit hand edits to `memory/`, `owner/`, `stats/`, `playbooks/` that did not come through `brain learn` (find what exists; add a test).
2. **User-level hooks installer**: `brain hooks install --user [--brain PATH]` merges the brain's hooks into `~/.claude/settings.json` (does not clobber other settings or hooks; idempotent; `uninstall` removes only its own entries) with absolute paths to this brain's hook scripts. Every hook script must work when called with `CLAUDE_PROJECT_DIR` pointing at another folder (user-level hooks run in every session): find the brain from the script's own path, and exit 0 silently when the brain folder or the project is absent. `brain hooks setup-script` prints the bash lines for the cloud environment's setup script: they start in the folder holding the checkouts, run the installer only `if [ -d Claude-Brain ]`, never fail (`|| true`). Run those lines yourself from the parent folder of the brain checkout and show they work.
3. **Proof by real trials** (headless `claude -p`, Sonnet, medium effort; budget about $8):
   a. Show user-level hooks fire: install with `HOME` set to a temp folder (`claude -p` in that HOME needs the real credentials: copy or symlink `~/.claude/.credentials.json` or whatever auth file exists, read-only, never print it), start `claude -p` from a parent folder holding `Claude-Brain` and `project`, with `--add-dir` for both if that is how the two-repo layout is reproduced; check the SessionStart marker, the request line and the Stop capture appear.
   b. Add to `evals/run_whole.py` a `--layout tworepo` option (or a variant) that reproduces the two-repository chat as faithfully as possible: repository hooks off, brain and project both added, user-level hooks on or off. Run the cut-chat task (`ovh-cont-*` used in e3fix/e18req2) and one container-loss task with `tworepo` + user hooks vs `tworepo` without, 3 trials each, `--cloud --save-raw`. Save rows to `evals/runs/e21tworepo.jsonl`.
4. `tests/test_tworepo.py`: installer merge, idempotence, uninstall; hook scripts with a foreign `CLAUDE_PROJECT_DIR` exit 0; boot request saving and hooks-off line; checkpoint wip.
5. `docs/TWO_REPOS.md`: what loads, what does not, the fallbacks, the installer, the setup-script block, and how the owner checks it in a real chat (click steps). Update `README.md`'s hooks line.

## Acceptance (run, paste output)
`python3 -m unittest tests.test_tworepo tests.test_wip -q && python3 bin/brain hooks setup-script && python3 -m unittest discover -s tests -q 2>&1 | tail -3` plus the e21 summary table.

Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. Never print or commit credentials. No pull request. End with the e21 table and your branch name.
