# Project gates

`python3 kits/gates/gate.py <kind> <project-folder>` checks a finished project of one kind by machine. The last line is `PASS` or `FAIL <reasons>`; the exit code is 0 or 1. Lines starting `note:` say what was skipped.

| Kind | What the gate checks |
|---|---|
| `game3d` | At 390 px: page fits, no console errors; `window.gameState.frame` rises or the canvas changes; a key press and a tap each change `gameState`; a localStorage key named best/high survives a reload and matches `gameState.best`. |
| `pwa` | Manifest linked with name, short_name, start_url, display, icons; 192 and 512 px icon files exist; service worker registers; the page reloads with the network off. |
| `site` | Every internal link resolves; every img has alt; every page has `lang`; body text vs background contrast at least 4.5:1 where the CSS gives both colors; `sitemap.xml` lists every page. |
| `webapp` | Runs `commands.check_full` (or `check_fast`) from `.brain/project.json`; loads `index.html` (root, `public/`, `dist/`, `build/`) with no console errors. |
| `stats` | Every number of two or more digits in `REPORT.md` (headings excluded) appears in a file under `outputs/`; `commands.run` (or `run.py`, `analysis.py`, `make_outputs.py`, `main.py`) regenerates every output file in a scratch copy. |

The definitions of done these kinds belong to are [app-or-feature](../../method/dod/app-or-feature.md) and, for `stats`, [data-analysis](../../method/dod/data-analysis.md).

A `FAIL` can be wrong; read its reason before you repair a sound project:
- `game3d` fails every game without `window.gameState`, also one that works.
- `pwa` serves the page without https, so it fails an app that registers its service worker only on https, and it waits only 500 ms for the page without network.
- `site` wants a `sitemap.xml`, which a private page should not have.
- `stats` wants the names `REPORT.md` and `outputs/`.

Python is standard library only. Browser checks run `browser.js` with Node Playwright (as the eval graders do); without Node or Playwright they are skipped with a `note:` and the gate judges the rest.

A game must expose its state as `window.gameState` (with a `frame` counter and, if it has one, `best`) so the gate can see input change it.

Fixtures with one planted defect each: `tests/fixtures/gates/<kind>/{good,bad}`; tests: `tests/test_dod_gates.py`.
