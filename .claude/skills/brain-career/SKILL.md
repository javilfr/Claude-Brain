---
name: brain-career
description: Jobs, resumes, interviews, offers.
---

# Career: a job search, end to end

The outcome is interviews and offers the person wants, at employers that fit, not documents: a week counts by the strong applications and requests for a referral that reached such an employer. Evidence is in `docs/research/job-search-evidence.md`; `BRAIN recall "<topic>" --family career` gives the playbook lines.

## 1. The project

Personal data never goes in the brain. If the person's job-search repository lacks the kit, `BRAIN jobs init <repo>` installs it: `profile.json`, `documents/`, `data/`, `tracker.jsonl`, `tools/jobfeeds.py`, `tools/mddocx.py`, `tools/check.py` (the gate) and a daily GitHub Action, which he must switch on once in the repository's Actions tab (click steps in `NEEDS_YOU.md`). Never run it again where the kit is: it replaces the project's own `tools/jobfeeds.py` and `tools/mddocx.py` with the brain's.

Fill `profile.json` from what the person said: tags (from `kits/jobsearch/taxonomy.json`), target role families with title keywords and weights, roles to avoid, places, pay floor, years asked at most, plus and minus keywords. A choice you make for him (roles, places, pay floor) goes in `.brain/DECISIONS.md`. A fact you do not have (a number, a date, a skill) is never guessed: leave it out of the profile, and write `[add …]` in the master resume.

## 2. What to do, in order

`BRAIN jobs rank --profile profile.json --tracker tracker.jsonl --out /tmp/ranked.md`, then `head -17 /tmp/ranked.md`: the ten uses of Claude, of more than 1,000, that are worth most per hour for this person and for the step of the funnel that leaks, each with how it is done. Do yourself what you can; what only the person can do (asking a former colleague) you prepare. Do not hand over the list, which is 300 KB long. Rank again every week.

## 3. Find the jobs

- `python3 tools/jobfeeds.py sweep` reads every target's board and writes `MATCHES.md` (fit 0-100 with reasons; NEW since last time). Companies come from `data/companies.jsonl` ({"name", "careers"}), from a probe of each name on ten job systems, and from `tools/jobfeeds.py discover` (every board on each system, from the Common Crawl index; it falls back to older crawls when the newest is busy).
- `tools/jobfeeds.py detect <url>` names a careers page's job system; `probe "<name>"` finds a board from a name alone; `board <ats> <slug>` lists one board.
- Only public feeds: no logging in, no CAPTCHA, robots.txt honoured. Pages that refuse go to `UNREADABLE.md` with what to open by hand.
- A sweep stops at its `--max-minutes` (30 unless told otherwise).
- The sweep's score only says what to read first. Before you call a posting worth applying to, read its full text against the person's facts: demands met, gaps, what rules him out.
- Every job you name, in a reply, a list or a page, carries the link to its ad; where the data has none, a search for it, and say so.

## 4. Documents

The master resume is `documents/resume.md`; a tailored copy per posting is `documents/resume-<company>.md` using the posting's own words for skills the person really has, results with numbers first, one page early in a career. Where a number is missing, `[add …]` stands in the master only and the copy that is sent leaves it out: a Word file is built with the mark still in it. Ask for the missing numbers in one short list before the first application goes out; rough figures do.

`python3 tools/check.py` builds the documents into `out/*.docx`. Compare the count it prints with your files: it leaves out, without a word, a `resume.md` or `cover-letter.md` that contains Full Name, Company, Job Title or Month Year, even inside an employer's real name, and it calls the same words a fault in any other document. Read `method/dod/job-application.md` before delivering.

## 5. Outreach and referrals

For each top-tier employer, find the referral path first (alumni, former colleagues, second-degree contacts, recruiters), then draft short messages into `documents/outreach.md` with a day-5 follow-up. Never send anything yourself, not even after a yes: drafts go in the reply or `NEEDS_YOU.md`, and the sending is his. Where he has given it to an agent of his own, write its queue, keep it to what he allowed, and read its results back into the tracker.

## 6. Track and adapt

`BRAIN jobs track --company "<c>" --role "<r>" --status applied --channel referral --url <link>` records each step and rewrites `TRACKER.md` with the funnel, response rate by channel and the weakest step. A week's plan comes from the ranking, not from more research.

## 7. Interviews and offers

Stories with numbers from the person's real work; mock each format (screen, behavioral, case, panel, Spanish-language) with Claude as interviewer, scored against the posting. For an offer, prepare a counter backed by BLS OEWS figures for the metro and occupation, and ask about time off, title and start date as well as pay.

## Tell the person

What is new (matches, documents built, messages ready), the one thing they must do themselves, and where to look on their phone (`MATCHES.md`, `TRACKER.md`, or the project's own page). Send finished Word files into the chat.
