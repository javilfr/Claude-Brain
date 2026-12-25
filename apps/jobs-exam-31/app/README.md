# Where next, Nora?

Nora's job search on one page: what to do today, which jobs are worth it and why, a page for each of the 34, the map and the next four weeks. No build step: `index.html` and `app/` are the site.

**When something changes** (the owner says it in the chat), change `data/jobs.json`, then run `node tools/calendar.mjs` and the tests:

- `state`: `new`, `applied` (add `"sent": "2027-01-04"`), `interview` (add `"talk": "2027-01-12T10:00"` and `"with": "by video"`), `offer`, `rejected`, `missed`
- `did`: one line for a step that is done, for example `"did": "Sketch sent on 26 December"`. It takes the step off the list for today. Take it out again when it is her turn.
- `link`: the address of the advertisement. Without it the page offers a search.
- `deadline`: a new last day

What stands in `data/jobs.json` wins over the same field in `data/words.json`, where the judgements, reasons and letters are, written by hand for each job.

**A new job**: a record in `data/jobs.json`, its words in `data/words.json` (key: the company in small letters with hyphens), its town: a line in `studio/towns/places.py` and `looks.py`, then `many.py 3.01 0` and `many.py 3.01 1`, then `python3 tools/pictures.py towns <folder>`; its point in `img/map-points.json`. The first page holds 34 geese; a 35th needs one more.

`studio/` holds the programs that sewed the pictures, on top of the brain's `kits/look/hands/thread.py`; the paths in them are those of the day they were made.

Tests: `node --test tests/rules.test.mjs` and, with Chrome and the brain beside it, `node tests/hand.mjs`. Another day: `index.html?day=2026-12-29&time=07:40`.
