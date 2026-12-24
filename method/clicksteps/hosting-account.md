# Give the project its address (Vercel, where his other apps run)

**Why:** GitHub shows only code, and the account is his. Whoever has the address can open the page: say in one line what it shows about him or others. Putting it online waits for his yes.

**Before he taps:**
- `main` holds the finished app. If it holds only a README, Vercel finds nothing to show.
- If the top folder of the repository is the site, commit a `.vercelignore` there with `.brain`, `.claude`, `CLAUDE.md`, `NEEDS_YOU.md`, `STATUS.md` and the tests, one per line, so that his words do not go online with it.
- The free plan is for personal, non-commercial use (Vercel's terms, read on 24 December 2026). A page that sells or offers paid work, a photographer's for example, needs a paid plan: say so first, the cost waits for his yes.

**Clicks, on the phone:**
1. Open vercel.com/new and sign in with GitHub.
2. Tap Import beside `<repo>`. If it is missing: Adjust GitHub App Permissions, allow it, come back.
3. Change nothing (app in a subfolder: Root Directory > `<folder>`). Tap Deploy, then Visit.
4. Send the address in the chat.
5. For an app: open the address in Safari > Share > Add to Home Screen.

**Check:** I run `BRAIN release --live <address>`; from then on every release checks it. If the address stays on an old version, Deployments on Vercel says why. The free plan refuses a commit to a private repository whose author is not the owner of the account.

**Once the address is known:** a site that others should find gets a `sitemap.xml`, and its share picture gets the full address. A private page gets neither, and asks search engines to stay away.

**Not GitHub Pages:** on a free account it needs a public repository.

**A server or a database:** read the host's current page before you write the clicks. Render's free database, for example, expires 30 days after it was made.
