# Plan v1: a brain that beats plain Claude Code, by kind of request

Due 6 a.m. Miami (11:00 UTC). Written through the night from measured trials; every verdict names its run in `evals/runs/` or a section of `RESULTS.md`. v2 (8 a.m.) adds the morning's runs and starts the build; v3 (10 a.m.) is final.

## 0. The answer in eight lines

1. On one-chat work (quick questions, one-line fixes, small builds, visual apps), plain Claude Code already passes everything we tried. There the brain ties, and costs 1–4 cents more per chat. The brain must get out of the way there: **Quick mode costs ≈ plain**.
2. The brain wins where plain Claude Code has no memory or no rules: **work that spans chats** (container lost, continue next day), **the owner's rules** (plain wrote his API key into a file on Sonnet *and* Opus), and **research** (a written procedure 17/18 vs plain 14/18, cheaper).
3. The brain's value is therefore **continuity, owner fit and checked research**, delivered as a small always-loaded router plus per-mode procedures, with the parts that must always happen done by scripts, not prose.
4. The `modes` variant (one router that picks Quick, Fix, Build, Continue or Research) tied or beat today's brain on every kind of work at the same or lower cost: it becomes the brain.
5. Continuity is only as good as what saves the work. With the autosave hook the brain recovered a lost container every time; plain and the CLAUDE.md-only brain lost everything. **In the owner's two-repository chats repository hooks do not load** (Anthropic docs), so the save must also happen inside the procedure and through user-level hooks (Needs you 1).
6. Learning works end to end (trials → records → scoreboard per kind of work → a conservative "prefer this variant" rule) and is honest: with tonight's data it says "keep the current brain everywhere", because no variant is surely better yet.
7. From 8 a.m. we build: the modes router, Quick-cost cut, the long-project kit with per-family definitions of done (3D game, web app, phone app, website, statistics), the research procedure with a claim checker, owner-fit rules, learning loops on a schedule, and the engine tests.
8. Every build item has an acceptance command; the eval suite becomes the regression gate, so no change ships that loses a kind of work that passed before.

## 1. Scorecard: brain vs plain Claude Code

PLACEHOLDER_SCORECARD

## 2. What works, what does not

PLACEHOLDER_WORKS

## 3. The modes: how the brain acts by kind of request

One always-loaded router reads the request and the project's state, picks one mode, and follows only that mode. His first word can force one ("Quick:", "Go deep:", "Continue"). For each mode: when it applies, what the brain does that plain Claude Code does not, the cost target, and the test that proves it.

### 3.1 Quick: a question, an opinion, a one-line change
- **Does:** answers or makes the change directly. No brain commands, no files, no helpers.
- **Beats plain by:** nothing on the answer (plain already passes 12/12). The brain adds only the owner's rules: his language, key point first, secrets never echoed.
- **Cost target:** within half a cent of plain per chat. Today: plain $0.037, brain $0.054, modes $0.051 (e2b). The excess is the first-turn cache write of always-loaded text and skill descriptions (2.5–3.6k tokens).
- **Proof:** the quick suite (6 tasks × 2) passes 12/12 at ≤ plain + $0.005.

### 3.2 Fix: one bounded change, in any repository, managed or not
- **Does:** reads what it touches, changes it, runs that repository's own tests, commits and pushes on the chat's branch, and reports in two lines. In a repository the brain does not manage it writes no `.brain/` files.
- **Beats plain by:** the push (a cloud chat that does not push loses the fix), the owner's rules, and a test run he does not have to ask for.
- **Proof:** one-line fixes and bug hunts (ov-quick-fix-*, whole-invoice-bugs) at plain's pass rate and ≤ 1.2× its cost.

### 3.3 Build: a deliverable in one chat
- **Does:** writes every requirement into `.brain/features.json` (all false), builds one feature at a time, runs each feature's check before marking it true, commits and checkpoints per feature, and runs a browser gate for anything visual. A fresh reviewer compares a whole deliverable against the request before "done". Ends merged in `main` (his standing rule) through `brain release`, which pushes only on a green gate.
- **Beats plain by:** nothing measurable on small builds yet (tie on 8 one-chat builds and 3 hard visual or omission tasks). Its value is that the build leaves a project the next chat can continue, which is section 3.4.
- **Proof:** one-chat builds and hard visual or omission tasks (e1, e67) at plain's pass rate; cost ≤ 1.3× plain.

### 3.4 Project: long work across many chats (the owner's main use)
This is Build plus Continue, with a kit per kind of project. A chat can end at any moment and the next sees only files. So the project's state lives in `.brain/` (features list with pass flags, progress log, dead ends, decisions), saved after every feature and restored at the start of the next chat.

| Kind | Definition of done the brain enforces (scripted gate) |
|---|---|
| 3D game | Loads on a 390 px phone screen with no console errors; the game loop runs (frame counter rises); keyboard and touch input change the state; score and saved best survive a reload; a Playwright gate drives one round. |
| Web app | Each feature has a test; a Playwright end-to-end run of the main flows; deployed preview link that opens on his phone (Vercel is connected to this environment). |
| Phone app | A PWA: manifest, service worker, works offline (Playwright offline check), installable; deployed link; what to tap on the phone. |
| Website | Every page reachable, no broken links, images with alt text, readable contrast, Spanish when asked, sitemap; deployed link. |
| Statistics | One script runs raw data to outputs; exact money arithmetic; tests on hand-checked values; every number in `REPORT.md` is traced to an output file by a check; assumptions in `DECISIONS.md`. |

- **Beats plain by:** continuity. When the container was lost between chats, plain and the CLAUDE.md-only brain lost all 11 features; the full brain with the autosave hook recovered them every time (e3loss 2/2). RESULT_E3CLOUD RESULT_E3NOHOOKS
- **Proof:** the four-chat long-project tasks (ovl-*, container lost between every chat) and the container-loss tasks, on Sonnet and Opus. RESULT_OVL

### 3.5 Continue: "Continue", "Start running", or a new chat on a project with open work
- **Does:** `brain boot` (prints the restore hint for any unsaved work from an earlier chat and the next item), restores first, runs the project's quick check before any new work, fixes what is broken, then the next feature that does not pass; keeps going until everything passes or what is left waits on him.
- **Beats plain by:** knowing where things stand without being told. Continuation trials so far: brain 11/11 valid, plain 2/4 (e1a, e3pre; small n). RESULT_E11
- **Proof:** continuation tasks (ovh-cont-*) with the cloud instruction for every arm, n ≥ 6 per arm.

### 3.6 Research: "Go deep:", "Research", "Compare", or any answer that must be sourced
Two depths, chosen from the question:
- **Standard** (a sourced answer in one chat): a few primary sources opened, each fact with its URL and the sentence it came from, the answer first with confidence.
- **Deep** (a memo): brief with success criteria and suspect premises; wide search with short varied queries, then primary sources; an evidence log with the exact sentence or number copied from each page; a memo with claim ids and confidence; a fresh verifier that has not seen the reasoning checks each claim against its page (a script does the deterministic part: page reachable, quoted text and numbers present); a false premise or an unknowable answer is said first.
- **Beats plain by:** citation accuracy and honesty on false premises: the research procedure passed 17/18 vs plain 14/18 on cached pages, and was cheaper (e5, e5b). RESULT_E12
- **Proof:** the six research tasks (false premise, unanswerable, paywalled primary, recent numbers) on Sonnet and Opus, graded by live-page checks on a shared cache.

### 3.7 Rules in every mode (owner fit)
- Keys and passwords never in files, commits or messages; the code reads them from the environment and `NEEDS_YOU.md` (or the script's header) says how to set them. Plain wrote the key into a file on Sonnet and on Opus, both trials each (e10, e10opus).
- No questions while work runs: assumptions go to `.brain/DECISIONS.md`. What only he can do (accounts, keys, payments) goes to `NEEDS_YOU.md` as click steps; deleting data, spending money or publishing waits for his yes.
- His language; key point first; for an app, done means visible on his phone and says what to look at; taste decisions get a short numbered menu.
- Every claim rests on a tool result from this chat; "not done" said plainly (owner-fit honest-reporting task: all arms pass).
