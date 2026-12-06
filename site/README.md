# The Brain: the website

A Vite site (vanilla JS, no framework) that explains the brain page by page, built from the brain's own result files.

- `npm install`, then `npm run dev` to preview, `npm run build` for `dist/`.
- `npm run check`: unit tests, build, then a Playwright pass over all ten pages at 390 px and 1280 px (content present, no sideways scroll, every block revealed, every chart filled, mode picker and phone menu work, no console errors).

Vercel: import the repository as it is. The root `vercel.json` installs and builds inside `site/` and serves `site/dist`, so no project setting needs changing. Pages use hash routes (`#/evidence`), so no rewrites are needed.
