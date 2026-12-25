# What the trials made

**Nothing here is used, and nothing here goes to `main`.** This branch keeps what the trials of 22 to 25 December 2026 made:
the programs that drew the pictures, the test apps, the questions put to the readers and their answers, the audit's tables.
What each trial asked, cost and showed, and what is not to be tried again, stands in
[`docs/TRIALS.md`](https://github.com/javilfr/claude-brain/blob/main/docs/TRIALS.md) on `main`. Read that first.

Every request in here was written for a trial: Nora and her job page, Ilse Brandt and her photographs, the blackjack trainer,
the stone game, the plants. None of them is a real person or a real project.

## Folders

| Folder | What lies there | How it ended |
|---|---|---|
| `overview/` | small pictures: the first screen of three apps by four ways of making, four of the drawing hands, the three stopped builds, one part of a project | the new way was taken over the others every time |
| `hands/` | seven ways to draw a picture by program: `crayon`, `paint`, `print` (linocut), `thread` and `thread2` (embroidery), `card` (cut card), `map`; `light` is an eighth, a rendered scene, stopped because its first picture was too dark; `seven-artists` holds the round in which the artists were compared | crayon and embroidery best, card weakest; the common programs made from them are `kits/look/hands` on `claude/brain-next-unreleased` |
| `pictures/` | whole pictures: `cards` (the painted table), `plants`, `lab2-jobs` and `coast` (the marsh and its towns, embroidered), `place` (any town seen from the air, from OpenStreetMap; "A new town in ten lines" in its README), `lab3-*` (one artist, three small studies first; `m` medium, `h` high effort) | high effort taken 5:0, 4:1, 3:2 and 1:4 |
| `apps/stones` | the stone game led by hand, $9.99 and 55 minutes | taken 6:0 over the one of 22 December |
| `apps/stones-exam-30` | the stone game by the brain of 22 December, built a second time, $13.65 and 85 minutes | taken 6:0 over its own first build: one build proves nothing |
| `apps/jobs-exam-31` | the job page by the new way, $41.77 and 117 minutes | best page, far too dear |
| `apps/photographer-exam-33` | the photographer's site by the new way, $5.29 and 26 minutes | better than 22 December, and cheaper |
| `apps/blackjack-exam-32-stopped`, `apps/jobs-exam-34-stopped`, `apps/jobs-exam-35-stopped` | two artists for one app: $39.86, $31.79 and $38.03 | never finished; not again |
| `apps/terrace-part` | one part of a plants app, made inside a building chat, $6.77 and 50 minutes | opening 5:0, the other pages weaker in detail |
| `briefs/` | `before-and-after`: the texts that lead an artist, before and after they were changed; `lab5-a`: the order for fresh hands that finish somebody else's picture | fresh hands were no cheaper |
| `readings/` | what readers who did not know the makers said | see below |
| `audit/` | 157 practices held against 34 recorded builds, and the strength of every first screen | see below |
| `tools/` | the programs that ran the trials, counted money and minutes and set the readers their questions; `tools/README.md` has one line for each | |
| `branches/` | two changes that were never merged, as patches; the first lines of each say what it changes | the lean way at low effort: 0.87 worse on average, not again; people drawn of one piece: good, unfinished, not in 0.14 |

Most apps have a folder `app` (what would be published) and a folder `studio` (the programs that drew its pictures); the two stone games lie straight in their folder.

## The ways of making

`without`, `none`: Claude with no brain. `today`, `now`: the brain released that day. `newest`, `new`: the brain of that hour.
`lean`, `leanlow`, `maker`: the cheap ways of 23 and 24 December, taken back. `tue`: the brain of 22 December, run again.
`studio`: pictures drawn in one material by artists, led by the chat. On the pictures in `overview/`: "the brain before 22 Dec" is `today` in exam-8,
"22 December" is `newest` in exam-8.

## Reading the readings

- `readings/questions/`: the question as it was put, one file for each kind of comparison, the last wording of it.
- `readings/answers/`: one file for each round, named by day, hour (UTC) and kind, with helpers, minutes and tokens.
- `readings/keys/`: which letter or number was which way of making. A round and its key belong together by the folder of pictures (`pictures_from`) and the name.
- `readings/judged-*.json`: the same rounds summed up: marks out of 10, or how many of five or six took which.

## Reading the audit

`audit/practices-by-build.csv` has a row for each practice (their texts are in `practices.txt`) and a column for each build: D done, P done in part,
N not done although it applied, X the opposite was done, O does not apply, T cannot be told. The second letter is how sure the reader was.
`practices-by-build/` has the reasons, build by build. `elo-one-scores.json` and `scale-first.json` put every first screen on one scale.

## What is changed, and what is missing

- Paths of the machine are replaced by names in capitals (`WORK`, `TRIALS`, `BRAIN`), so no program runs as it lies here.
- Fonts, drawn pictures, photographs and map data are not here, so the apps do not open complete. The programs in `studio` draw the pictures again; the fonts are free ones, named in the style sheets.
- Left out: the recorded conversations, tables that quote real chats, one closed test (a guide to a city) with everything said about it, and test subjects whose contents were not certainly invented.
- An outing that one test request had made up is an evening here.

## Sources

Map data © OpenStreetMap contributors, under the ODbL. Photographs and old prints that were drawn after or looked at stand in the `credits.json` beside each picture, with author, licence and address.
