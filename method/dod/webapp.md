# Definition of done: Web app

Read before reporting a web app finished. The scripted gate is `python3 <brain>/kits/gates/gate.py webapp <project>`.

- [ ] Does each feature have a test, and does the project's own test command (in `.brain/project.json`) pass?
- [ ] Has a Playwright end-to-end run covered the main flows, not just the first page?
- [ ] Does the first page load without console errors?
- [ ] Is there a deployed preview link that opens on his phone?
- [ ] Are keys read from the environment, with `NEEDS_YOU.md` saying how to set them?
