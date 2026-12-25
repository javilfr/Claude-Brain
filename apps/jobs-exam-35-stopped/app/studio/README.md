# How the pictures were made, and how a new job gets its page

Everything on the screen is drawn by the programs here; the app only lays the pieces where the day wants them.

- `first/`: the opening (`scene.py`, `whole.py`, `all.sh`). `views/`: 34 job pages (`places2.py` has one function for each place, `one.py` draws a page), comparison, four weeks and map (`views.py`).
- The programs were written for `/tmp/nora/first/make` and `/tmp/nora/views/make` and call the brain's `kits/look`. Copy them there first.

**Something changed:** write it into `data/jobs.json` beside the job, run `node tools/build.mjs` and `bash tests/all.sh`, release. No picture and no other text is needed; every state has its own words in `site/js/rules.js` (`page()`).
| He says | In `data/jobs.json` |
|---|---|
| she sent it | `"state": "applied", "sent": "2026-12-27"` |
| they invite her | `"state": "interview"`, with the day `"talk": {"at": "2027-01-08T14:00", "line": "by video"}` |
| they said no, or she let it pass | `"state": "rejected"` or `"missed"` |
| she asked how it stands | `"asked": "2027-01-20"` |
| she wrote to Mette | `"messaged": "2026-12-26"` |
| the schoolyard sketch went out | `"handed": "2026-12-27"` |
| the advertisement has an address | `"link": "https://…"` |
| pay, days at home, date or note differ | the field itself; with other pay, city or days at home the page changes to the one that fits any job until its picture is drawn again |
| a job is worth more or less than thought | `worth`, `head`, `why`, `watch`, `step` in `studio/judged.py`, run it (1 to 12 worth it, best first, 20 up perhaps, 30 up leave it) |

**A new job:** add it to both files, its city to `data/places.json` with sources; `facts.json` is `read()` of `rules.js` written out; give it a place function in `views/places2.py`, run `python3 one.py <id> phone 2`, the same for `desk` and the nights, `python3 one.py tell`, `python3 views.py tell`, then `python3 tools/join.py <views folder> <id>` and the build. The comparison and the four weeks find room by themselves; the map needs `python3 views.py where phone 2` and the like.
