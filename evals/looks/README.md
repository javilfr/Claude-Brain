# The blind exam on looks

**First read `docs/TRIALS.md`**: 108 apps have been built and read already, $800 of them, listed in `builds.jsonl`. No new app is built for a question that is answered there, and none without the owner's word.

Does the brain make apps that look better than the same assistant without it? Twelve short requests, ten for apps and two for small things, written the way the owner writes, are each built by two or three makers. Every app is photographed in the same way. Fresh readers see two openings side by side and only choose; others see all pictures under letters and give marks. Nobody tells them who built what.

## When

- **A new model**: the same requests with the brain and without it, on that model (`--model`).
- **A changed line about looks**, in the skill `brain-create` or in `kits/look/hour.md`: the brain with the line against the brain without it. The line goes in only when no single app is "worse". A build gets only what is committed: commit the line on a branch of its own first, then the makers are `with@HEAD,without@HEAD~1`.

Two to five requests are enough for one question. All of them are for a new model.

## What it costs

From `marks.jsonl`, December 2026, one app each, at list price:

| Maker | Price | Minutes |
|---|---|---|
| with the brain, under the limits of a real chat, the real price before the maker's eyes (2 apps so far, 0.13.12) | $4.34 and $6.44 | 24 and 35 |
| with the brain, under the limits of a real chat, a limit in characters (3 apps, 0.13.11) | $5.88 to $7.38, on average $6.65 | 32 to 41, on average 36 |
| with the brain, one maker with a limit for every view and two strangers (5 apps, 0.13.9) | $4.74 to $11.53, on average $6.51 | 26 to 63, on average 37 |
| with the brain, one maker without that limit (11 apps, 0.13.8) | $3.43 to $7.62, on average $5.79 | 23 to 59, on average 37 |
| with the brain until 0.13.7 and again since 0.13.13, a last hour by others (8 apps) | $5.25 to $20.85, on average $11.60 | 26 to 106, on average 62 |
| without the brain (10 apps) | $1.06 to $8.78, on average $3.77 | 6 to 40, on average 21 |
| a small thing with the brain, made in the chat itself (3, since 0.13.12) | $1.58 to $1.66 | 7 to 8 |
| the same three without the brain | $0.93 to $1.36 | 6 to 8 |

Since 24 December a build runs under the limits of a real cloud chat: its helpers cannot start helpers. The way with three `illustrator`s, `eye`, `guest` and `builder` has no price here yet; no build may pass $45 or 200 minutes. A reader who gives marks costs about $0.40 for each request, one who chooses reads about 16,000 tokens; all of them together take a few minutes. Taking the pictures takes one or two minutes for each app.

## The steps

Run them from the brain's folder. `L` stands for `python3 evals/looks/looks.py`, `model-6` is a name you choose. Every new comparison gets a new name.

1. `L build model-6 newest@HEAD,before@<commit>,alone jobs,stones` says what it would start and what that costs. A maker with `@` gets the brain of that commit; one without works alone. The same call with `--go` starts it, three at once. Run it in the background. Money is spent here: a large exam waits for his yes.
2. `L photo model-6`, when all builds are done. It names what it did not find. An app that is there already, from an older exam or anywhere else: `L photo model-6 jobs old=<folder of the app>`; its pictures are then called `jobs-old-app`.
3. **Look at the pictures yourself.** The tool can miss a view that is there; "no other view found" is right only for an app that has none. For the stone game look whether the throw is a good one; if not: `L photo model-6 stones-newest-1 --with '{"throw": {"ways": [{"from": [195, 715], "to": [205, 560], "ms": 64}]}}'`: from where to where the thumb moves, in how many milliseconds. Last of all, photograph a missed view by hand and save it under the missing name (`more-1.png`): `L photo` for that build empties its folder first.
4. **First they choose.** `L pairs model-6 jobs:newest=jobs-newest-1 jobs:before=jobs-before-1`, once for each request, prints a script and its arguments: six readers for these two. A picture is a build of this run, a folder or a file. Give both to the Workflow tool as they are. More than two pictures, also of several requests: each is met six times (`--each`), and their strength comes out.
5. `L chosen model-6 <the file with its output>`: who was taken how often and why, and for the first name against the second "worse", "better" or "open".
6. The marks come second. `L letters model-6 jobs`, once for each request, for all its builds of this run. Others by name, two to four of them: `L letters model-6 jobs new=jobs-newest-1 old=jobs-old-app`, or a whole path. Three builds get three readers, two or four builds get four: only so each build is equally often under each letter and equally often the first.
7. `L read model-6` prints the call for them. Save what it returns as the file that the command names. The same call once more is a second reading of the same pictures: its readers are added.
8. `L marks model-6`, with `-f` for what the readers found wrong. `L marks --all` shows every exam so far.
9. `L keep model-6` adds the marks to `marks.jsonl` and the choices to `choices.jsonl`. Commit both. `brain: null` there means built without the brain, `unknown` an app that this run did not build.

Everything else lies in `/root/brain-trials/looks` (another place: `LOOKS_WORK=<folder>`). It is gone when the machine is gone, so keep the marks the same day. What the illustrators made is in `<build>/studio`. A build that was cut has `"cut": true` in `builds.jsonl`; take its line out and start step 1 again, or read it as it is.

## How to read the result

- **The choice counts before the marks**, because marks hid what the owner saw at first sight: a mean of 7.9 against 8.1, and he called two of five apps much worse. Both of them, two pictures at a time, readers who only choose took as he did, six times out of six.
- **A change goes in only when no single request is "worse"**: no average over apps, and none over makers. Five or six readers of six decide; anything less is open.
- `overall` answers "would he say: yes, this?". In `looks_generated` a low mark is the good one.
- **Marks compare only within one reading.** A mark depends on what stands beside it: one bird app got 8.4 as the best of three and 7.3 beside a better one. So never set a mark of today against one of last month: photograph both and read them together.
- One build is one build. The same maker can do better or worse next time. A difference of marks under 0.5 is no difference. If much depends on it, use `--trials 2` or more requests.
- **Keep the lost readings too.** In the first exam the new brain's birds came last (7.3 against 8.4); built again with a changed brain they got 8.6. Both are in `marks.jsonl`. A request that was repaired like this is no longer a blind one.
- The readers are fresh chats in the place of people. His own eye decides. What he says about a real app counts more than any mark here.

## Traps that were found

- Each reader needs letters of their own. With the same letters for all, whatever the first place does to a mark, it does three times to the same build. `letters` sees to it.
- Never photograph while the machine is full. Pictures come out half drawn and views are missed. `photo` refuses then.
- A builder must not see the exam, other builds or the brain itself. `box.sh` hides them (Linux, as root), and `evals/looks` is left out of the brain a builder gets. It does not hide everything: the rest of the home folder can be read, and `/var/tmp` is the same for every build. Leave nothing about the exam there. `LOOKED AT THE EXAM` after a build means it does not count.
- A line that sounds right can make things worse. One about old bird pictures went in without a reading: 6.5 where the app without it had 8.3. A ban drawn from one failure did the same for photographs (6.9); the line that says how to compose with them got 8.6.
- Minutes count only when nothing else runs. Four to six builds at once on one machine take up to half as long again.
- A request the brain was tuned on says less than a new one. When the old ones are used up, write new ones, short, in his way of asking.

## A new request

One entry in `requests.json` and a folder in `inputs/`, everything in it invented. `request` is his message; `true` tells the readers what "true to the thing" means here; `sheets` says what a sheet shows where it differs from the usual; `fetch` names public photographs that are loaded for the build; `moves` is for dates that age: they move with the calendar in steps of so many days; `before` shows the readers the old app too. An evening out moves the day after it: `from` is that day, a step earlier. No request holds a trip, not even a made-up one: the one there was, `porto`, is closed, and only its marks are kept.

`photo` is for the camera: `open` (two things to open by name), `things` (a pattern for all single things, so that they are not taken for other views), `zone`, `at`, `night` and `then` (the clock of the page, the clock in the dark, one more opening at another moment), `before` (words to tap first), `play` (a game of questions: the `answers` to tap one after another, `otherwise` when that button is not there, `next` for the next question), `throw` (a game of one stroke: `ways` to throw, each `from`, `to`, `ms`, with `curl` and `curlY` for a bent stroke and `hold` for a rest before it; `moments` of the flight to photograph, in milliseconds; `wait` until the next throw; `best`, the number of the way to photograph instead of the one with the most skips; `list`, the button of the best throws), `desk_scale` (1 for a game that is slow on a large screen), `pause` (milliseconds after a tap).
