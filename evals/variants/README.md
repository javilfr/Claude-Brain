# Variant brains for the overnight experiments

Each folder is laid over a full copy of the brain by `evals/run_whole.py --variant <name>=evals/variants/<name>`: its files replace or add to the copy, and a `DELETE` file lists paths to remove. Experiments and verdicts: `docs/plan/overnight/EXPERIMENTS.md` and `RESULTS.md`.

| Variant | Experiment | What it changes |
|---|---|---|
| thin | E4 | `CLAUDE.md` cut to what Claude cannot infer: owner facts, the commands that keep work alive between chats, release and secrets |
| contkit | E3 | Long-project memory as Anthropic's long-running harness: a feature list whose `passes` flag changes only after its check passes, a progress log, a dead-ends log, a smoke check at the start of every chat, one feature at a time |
| research | E5 | Research protocol: success criteria, wide then deep, verbatim evidence log, claim ids with confidence, a fresh verifier checks each claim against its source |
| realrun | E6 | Visual work (game, web, phone) is done only after a scripted browser check exercises it |
| review | E7 | A fresh read-only reviewer compares the work with every requirement before a size 2+ deliverable is called done |
| modes | E8 | One brain, five procedures chosen from the request: quick, fix, build, continue, research (with the winning parts above) |
| nohooks | E3b | The full brain without `.claude/settings.json`: what the owner gets in a two-repository cloud chat, where repository hooks do not load (Anthropic docs) |
| modes-nohooks | E3b | modes without `.claude/settings.json`, for the same reason |
| modes2 | E8b | modes plus the morning fixes: request written first on Build, Continue looks at other branches before giving up, reply in the message's language |
| modes-skills | E13 | modes2 with the project and research procedures moved to on-demand skills: same behaviour at lower always-loaded cost? |
| modes2-nohooks | E3c | modes2 without repository hooks (the owner's two-repository chats) |
| lean | E14 | modes-skills with only the project and research skills and three helpers (builder, reviewer, researcher): the Quick cost floor with the procedures kept |
| floor | E14 | diagnostic only: a one-line CLAUDE.md, no skills, agents or hooks; what running from the brain folder costs by itself |
| modes2-req | E3d | modes2 plus a UserPromptSubmit hook that saves each message to the project's `.brain/REQUESTS.md` and the wip branch before Claude acts |
| candidate | E19 | lean + the research variant's procedure + the request-saving hook: tonight's winners in one brain, the v1 recommendation |
| candidate-nohooks | E19 | candidate as the owner gets it today in two-repository chats: no hooks |
| candidate2 | E19b | candidate with every mode of `docs/plan/uses/MODES.md` in one short table (long procedures in on-demand skills, new `brain-data` and `brain-finance`) and a secret rule that never writes a pasted key back, not even in a reply or export line |
| candidate2-nohooks | E19b | candidate2 without `.claude/settings.json` (the owner's two-repository chats) |
| candidate3 | E23 | candidate2 with Continue trusting `brain boot --restore` (merges the earlier chat's branch and prints features, next failing, last check, kept checks, files) and checks run once per feature with `brain check` (W14, `docs/plan/overnight/ORIENT_COST.md`) |
| candidate3-nohooks | E23 | candidate3 without `.claude/settings.json` (the owner's two-repository chats) |
| candidate4 | E26 (live brain since M1, D-20) | candidate2r (W16: mode table with sizes, short skills and agents) with candidate3's Continue (boot --restore, trust the block, read DECISIONS.md), checks once, the suite once at the end, a reviewer only for a requirement no scripted check covers, no deliberate-break runs |
| candidate4-nohooks | E26 | candidate4 without `.claude/settings.json` (the owner's two-repository chats) |
| candidate6 | Q5 | candidate4 plus the quality round's fixes: an expert pass before done (edge cases, tests, caveats, extras), result-first replies, edge-case tests on Fix, lighter one-chat builds (checkpoint every few features, one browser script), lighter size-1 finance; research keeps the live procedure (the lighter one lost citations, 1/4 on ov-research-agentsmd) |
| arc | Study 6 Dec | ARC v0.2 as published (docs/plan/study/ARC_ARM.md): its CLAUDE.md, every brain file removed |
| cand | Study 6 Dec | the live brain plus ARC's ideas: lead reruns helper checks and splits claims checked / repeated / unchecked (P-010), helper commit points and resume-not-restart (P-007, P-008), brief contents (P-007), stand-ins for device inputs (P-011) |
