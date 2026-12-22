# The Brain: the website

The public page about the brain: a Vite site in vanilla JS, four pages, no framework.

- `npm ci`, then `npm run dev` to preview, `npm run build` for `dist/`.
- `npm run check` runs the unit tests, the build, and a browser pass at 320, 390 and 1280 px: every page has its content and one headline, nothing scrolls sideways, every internal link and every old address leads somewhere, nothing is loaded from another site, the console is clean.

Where things are:

- `src/data/measured.js`: every measured figure, each with the file it comes from. `scripts/figures.test.mjs` compares them with those files, and the kinds of work and the models with `CLAUDE.md` and `memory/models.json`. Change a figure there, never in a page.
- `src/data/fleet.js`: the trial with several chats at once. The evidence page shows nothing about it while `results` is `null`; the comment in the file gives the shape.
- `src/flow.js`: the drawing. The width of a band is the number of finished features, five units each.
- `src/main.js`: the router, and where the addresses of removed pages lead now.

Vercel: import the repository as it is. The root `vercel.json` installs and builds inside `site/` and serves `site/dist`. Pages use hash routes (`#/evidence`), so no rewrites are needed.
