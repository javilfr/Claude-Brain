# Brief W6: per-kind project gates (plan item P2)

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/overnight/PLAN-v1.md` §3.4 and §6 item P2, `method/dod/`, `kits/` (what exists), `evals/graders/common.py` (browser helpers the graders use), `tests/test_long_projects.py`.

## Deliver (commit and push often)
1. `method/dod/game3d.md`, `webapp.md`, `pwa.md`, `site.md`, `stats.md`: the definition of done for each kind, as in PLAN-v1 §3.4, in the style of the existing files.
2. `kits/gates/` (standard library Python; Playwright only where a browser is needed, imported lazily, with a clear skip message when absent): `gate.py <kind> <project-folder>` running: game3d (loads at 390 px with no console errors, frame counter or canvas changes over time, a key and a tap change state, saved best survives reload); pwa (manifest fields, service worker registers, page loads offline in Playwright, installable icons); site (every internal link resolves, every img has alt, lang attribute, sitemap.xml lists the pages, contrast check of body text vs background where computable); webapp (runs the project's own tests command from `.brain/project.json` if present, and a smoke load); stats (every number in REPORT.md appears in a file under outputs/, one script regenerates outputs). Each prints `PASS`/`FAIL <reasons>` as last line, exit 0/1.
3. Fixtures under `tests/fixtures/gates/<kind>/good` and `bad` (one planted defect each) and `tests/test_dod_gates.py`: good passes, bad fails with the planted reason. Browser cases skip cleanly if Playwright is missing (Chromium is preinstalled here: `require('playwright')` in Node, or Python playwright if installed; check what the graders use and reuse it).
4. `kits/gates/README.md`.

## Acceptance (run, paste output)
`python3 -m unittest tests.test_dod_gates -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3`

Do not edit `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request. End with what each gate checks and your branch name.
