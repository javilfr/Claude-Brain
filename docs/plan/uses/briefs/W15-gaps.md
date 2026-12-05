# Brief W15: close the readiness gaps of the 500 kinds (Opus, low effort)

Base: `claude/zen-heisenberg-dcu68j`. Run `python3 evals/uses/check.py` and read its top gaps; read `docs/plan/uses/MODES.md`, `method/dod/`, `kits/`, `evals/variants/candidate2/`.

## Deliver (push to `claude/ovn-w15-gaps`)
1. `method/dod/advice.md` (advise mode: key point first, dated sources for facts that change, risks named, when to refer to a professional: health, legal, tax, money; no diagnosis; Spanish and US emergency numbers 112/911) and a short `brain-advise` skill in `evals/variants/candidate2/.claude/skills/` pointing to it.
2. Click-step templates `method/clicksteps/` for what only he can do: domain registrar DNS (generic + Namecheap/GoDaddy/Cloudflare wording without logos), creating a hosting account other than Vercel (Netlify, Render, Fly), connecting a Google Drive/Sheets connector, adding an API key through the environment's secure credential form, email-sending service account. Each: why, clicks, how to check it worked.
3. A revert procedure: `method/dod/revert.md` (find the commit, revert not reset, push, verify) and how `brain` handles "go back to the version from yesterday".
4. Native phone app route: `method/dod/native-app.md` saying what is possible in the cloud (Expo/React Native web preview, PWA first) and what needs his Mac (NEEDS_YOU click steps).
5. Update `ready`/`gap` in `evals/uses/kinds.jsonl` ONLY for kinds whose gap these files close (cite the file in the row's `dod`), and only in a separate commit listing the ids changed. Run check.py before and after.

Acceptance: `python3 evals/uses/check.py | head -12 && python3 -m unittest tests.test_uses -q`. Do not edit `CLAUDE.md`, `engine/`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request.
