# Every trial there has been

This is the memory of what was tried on the brain: the question, how it was tried, what it cost, what came out and why.
**Read "Do not try again" before you try, test, build or compare anything.** What failed is not tried a second time.

**The rules of this record**

1. A trial is whatever costs money or time to find something out: a test app, a comparison by readers, a new tool, a cheaper way of working, a measurement, an audit.
2. Before one begins, look here for it by its subject. If it is here, the answer is here. It is tried again only when something named in its line has changed (another model, another price, another tool), and the new line says what changed.
3. Its price limit is named before it starts. Since 24 December 2026: no more test apps, no crowds of readers, nothing above $5 without telling him first. What a chat makes for him has his limits of 25 December: $2, $6, $7, $12 (D-103).
4. The line is written in the same commit as the result, also when the trial was stopped or came to nothing: question, set-up, price, minutes, result, verdict, where the evidence lies.
5. Everything a trial made that is worth keeping goes to GitHub the same hour, on a branch nothing uses if it is not released. A version that waits lies on `claude/brain-next-unreleased`. What the trials made (apps, drawing programs, pictures, the orders given, the tools and the answers of the readers) lies on `claude/brain-lab`; its README says what is where: `git fetch origin claude/brain-lab`, then `git show FETCH_HEAD:README.md`.

**How to read the numbers.** Prices are list prices of Opus 5.6 (a million tokens: $4 in, $20 out, $0.20 read again, $5 or $8 kept for five minutes or an hour). Minutes are on the clock. "8.3" is a mark out of 10 from fresh readers who did not know who had made what. "5:0" is a forced choice: five readers of five took it. D-71 is a row of `docs/DECISIONS.md`. The builds one by one stand in `evals/looks/builds.jsonl`, the marks in `evals/looks/marks.jsonl`.

## Do not try again

### Making what he looks at

- **The same steps with less thinking (effort low).** A third cheaper, 0.87 worse on average, and one app fell to 6.0. Not again unless a new model is measured first. (D-71)
- **Leaving steps out to save money.** Versions 0.13.8 to 0.13.12 made an app with one helper, few looks from outside, a limit on repairs. Average mark 7.9 against 8.1, so it was let in; he saw at once that creativity, detail and execution had gone, and one app (the stone game, 6.1) was the last of four. A saving counts only if nothing gets worse, looked at picture against picture. (D-90, D-91, D-97, taken back by D-100)
- **Going back to an old version because it was better.** Its builds were not steady: the same brain with the same request gave a stone game for $5.25 and one for $13.65, and readers took the second 6:0; of two job pages they took the first 6:0. A version is a throw of the dice; what made its best pictures good was found and written down instead (see "What holds").
- **Two artists for one app.** $17 to $28 for the drawing alone, and three apps came to $32 to $40 before they were finished. Every further artist added $7 to $11.
- **A fresh pair of hands to finish a picture, to save money.** $5.50 and 46 minutes against $4.89 and 50 for the one who had begun it. No cheaper.
- **Making the other pages by enlarging the first picture.** Readers took the older app on detail (3:2) and execution (4:1) although they took the new opening 5:0. Every page is a picture of its own.
- **One drawing program for everything** (a thing described once, then rendered as engraving, linocut, stitching or photograph). Called "a filter" and "a computer picture", 5.5 and 6.0 against 8.2 and 7.9 by hand, and twice the time. (D-56)
- **Animals and plants out of the head.** Birds drawn by code 5.8, from old plates 8.7. Drawn after photographs, outline by outline, they do work in a material (thread, crayon, cut card). (D-60)
- **Cutting a photograph apart by program (segmenting) to get shapes.** Ragged and wrong; 10 to 25 points set by hand over the photograph are quicker and right.
- **Three openings at once for every app.** The best was chosen in 21 of 29 trials, the worst never; in whole apps it doubled the price and strangers saw no difference. Only for a look many chats build on. (D-55)
- **Drawing lots for the hand, the voice or the colours of a screen.** It broke the sameness of the first pictures (idea 8.8 against 5.3, D-49), but in whole apps the drawn voices made it worse 15 times, and the hand had nothing to do with the subject. Hand, colours and voice come from the subject. (D-79)
- **Telling the model to name its first idea and avoid it.** It comes back to it. What helped was showing it its own habits, measured. (D-49)
- **Adding everything that was found missing in one late call.** The crudest thing on the page in 11 builds. Late points go to one fresh artist, or stay out.
- **Night as the day made darker.** It came out flat; night is painted with its own light.
- **Small type on a painted ground, rows of links under a picture, a photograph without a title.** Readers named one of these as the weakest thing in the job page, the stone game, the terrace and the photographer's site, all four of them otherwise the winners.
- **Pictures bought by many looks.** Two looks with a list are worth it; twenty small looks at the same screen cost more than they found. (D-50)
- **Strangers in a crowd.** Three strangers at once did worse than one (6.9 against 7.2), a second list for the same screen added 0.2 and spoiled one of four, and another model as reader gave the same order. One reader, only where a decision hangs on it. (D-58)

### Money and helpers

- **Ultracode for making one part.** $140 and half done, against $11 to $12 for the same part by one helper in 90 minutes, and the marks were 7.67 against 8.43. Ultracode is for reading much at once.
- **Helpers of no kind in a workflow.** They start with 61,000 tokens and think at the highest level: $7.58 and 9.8 minutes for a reading that four `reader` helpers did for $1.30 in 1.3 minutes, with the same 20 of 20 planted errors found. (D-94)
- **A helper that waits for its own renders, or for another helper.** Its memory lapses after five minutes and is paid anew: $0.9 to $2.1 each time, up to $13 in one app. Long renders belong to the chat itself.
- **Helpers that start helpers.** They cannot in a cloud chat; the chat starts them all. (D-95)
- **An audit of the brain by crowds.** Every sentence, function and test, 6,517 pieces, read in three rounds by 78 helpers for $151: worth it once, for the list of what to keep, cut and change. Never as a routine.
- **A fixed budget said to a building chat.** With $7 in sight it took the cheap way by itself and its later pages were weak. His limits (D-103) are such a budget. So the chat hears of the money only at 70%, 90% and at the end, a helper never hears a sum, and what does not fit stays out whole instead of getting plainer. Whether that is enough for a large app is not measured.

### Chats and their size

- **`/compact` or `/autocompact` sent by a schedule, a hook or another chat.** Such words arrive as plain text and nothing happens. What works: the limit written into the settings file of the user level, read at the next call (`engine/size.py`, D-102).
- **A window of 400,000 tokens with the cloud's own 92 percent.** It compacts at 350,000, which his bar shows as 82 to 87 percent. The brain had recommended it itself.
- **A long summary.** 28,000 tokens of summary put a chat back at 38 to 42 percent at once. At most 1,200 words: 24 percent.
- **Settings and hooks of the brain while a project is attached beside it.** They are not read. What must happen in every chat is done by a command of the brain, or by hooks in the project.

### The machine

- **A repository in the same folder for two builds, tests against the real server, a stop by name.** Each once hit something real; tests are now cut off from every server, and a program is stopped only by its exact id. (D-46)
- **`kill` on the wrapper of a test build.** It goes on. Stop its runner, then the program inside, by id.
- **Time limits set from a quiet machine.** Beside other work a test that takes 0.4 seconds took 18, and the check turned red without a fault. A test cut off by a limit is not a failed test, and not a passed one. (D-68)

## What holds, with its numbers

### Making what he looks at

- **One person, one picture, in one material, thought hard (effort high).** Seven artists made the same first screen, each in a hand of its own, $3.10 to $7.20 apiece. On one blind scale: crayon +3.7, embroidery +2.4 and +2.1, linocut +0.9, painted +0.8; the best screen of all whole apps before +0.55, cut card +0.1, the way of 22 and 23 December −1.1, the cheap way −2.1, Claude alone −3.1. New against old: 22 of 22.
- **Three small studies before the large picture**, and a stranger sees them first. $2 to $3.50 and 15 to 27 minutes a picture; high against medium effort 5:0, 4:1, 3:2, and once 1:4.
- **Whole apps made this way** were taken 5:0 or 6:0 over the older ones for the job page, the stone game and the photo site. Their price is the open question: $5.29 with photographs, $32 to $42 drawn with two artists, $10 for the stone game led by hand.
- **Somebody who did not make it finds the faults.** The same screens: as first made 5.5, repaired by their maker 6.8, repaired after a stranger's list 7.9. (D-58)
- **After a repair, before and after side by side.** What the repair lost is put back once: 5.6, then 7.1, then 8.1; 4.8, 6.1, 8.0. Half a minute and 10 to 20 cents to look. (D-67)
- **A plan made twice**, the second against the first: 8.2 of 10 against 5.9 for a plan made once; a critic from outside 7.0, both together 7.9. (D-52)
- **Every thing listed once, with its place, its use and a photograph, before anything is drawn.** The best builds wrote 56,000 characters of drawing before their first look, the weak ones 22,000. The largest surface is computed from real data and lit.
- **True places and things.** A town house by house from open map data (5.1, then 6.9 after a second round), plates of the great artists for what lives (8.7 against 5.8), people traced over photographs.
- **Somebody with wishes uses the app before he does.** $0.32 to $1.33 and 5 to 7 minutes; finds what no picture shows. (D-76)
- **A small thing, one or two screens, is made in the chat itself**: word game 8.1 for $1.60 in 7 minutes, kitchen converter 7.8 for $1.58, steak timer 7.8 for $1.66; the long way gave 8.1 for $4.36. (D-96)
- **One part of an archive that stands already, made better by one helper**: 8.4 to 8.6 for $11 to $12 in about an hour and a half; the part before 5.8.

### Chats, projects, code

- **"Continue" from the records of the brain**: 1.3 minutes and $0.75 to the first right step, before that 13.3 minutes and $1.20, without the brain 12.5 and $1.26. Needless questions 0, 8 and 12. (D-25, D-45)
- **Reading by `reader` helpers, side by side**: 20 of 20 planted errors for $1.30 in 1.3 minutes. (D-94)
- **Code work costs 6 to 10 cents and about a quarter of a minute more with the brain than without**, with the same result: 27 of 28 requirements met both ways, the same one missed. (`evals/runs/price-code-1.jsonl`)
- **The limit on a chat's size** holds in a running chat: 268,454 tokens became 95,156 in 38 seconds, 144,464 became 94,827 in 36. About 77,000 of that are the app's own tools and cannot go. (D-102)

## Not decided, or never finished

- **What a drawn app costs with one artist, one picture and nobody waiting.** Reckoned $14 to $21, aim $12. Never built: he stopped all tests on 24 December. The way itself is written and lies unreleased on `claude/brain-next-unreleased` (0.14.0).
- **Three test apps stopped half way** (24 December, when he ended all testing): a blackjack trainer at $39.86 and two job pages at $31.79 and $38.03. Their first screens were taken 5:0; the whole apps were never read.
- **Does the new way come out alike twice?** Asked, never measured: the two job pages were to show it.
- **Any real place from the air by one tool** (`place.py`, out of a test build that drew 28 real towns). Begun, no picture yet.
- **A sixth hand, rendered light** (a 3D program). One picture nearly like a photograph; the second too dark, its repair never looked at.
- **What strangers like and what he likes.** Six of his eight refusals in one night were about the colour of the ground. Strangers named his reason for four of the eight, and for all eight once they were asked for the colour first; what he loves they still do not see. Their marks do not replace his eye. (D-87)
- **From the audit, named TEST and never tested:** the `writer` against the chat itself on a long guide; the last hour at high against medium effort; `jobs rank` with and without the brain; a backtest with a planted look into the future; `recall`; which functions really run. None is needed now; each would cost $2 to $15.

## How measuring misled, so that it does not again

1. **An average hides the one thing he sees.** The cheap way had 7.9 against 8.1 over five apps and went out. Taken singly, the stone game had fallen from 7.8 to 6.1, last of four, and the job page from 8.8 to 8.0. He noticed on the first look. Rule since: each app by itself, picture against picture, and the worst case decides. A saving that loses one single comparison is not a saving.
2. **Marks from different readings cannot be compared.** The same bird app got 8.4 as the best of three and 7.3 beside a better one. Only builds that lay side by side in one reading say anything about each other. A difference below 0.5 is none.
3. **One build is one throw of the dice.** The same brain, the same request, twice: a stone game for $5.25 in 26 minutes and one for $13.65 in 85, and the second was taken 6:0; a job page for $6.47 in 29 minutes and one that was still building after 114, and the first was taken 6:0. Whoever compares two versions by one build each compares luck.
4. **Strangers are not him.** Readers who do not know who made what are steady among themselves, but they pass over things he refuses at once. They are good for "which of these two", not for "is it good enough".
5. **The maker finds his own work good.** The same screens: 5.5 as made, 6.8 repaired by their maker, 7.9 after a stranger's list. A maker's own mark was never used.
6. **Minutes on a loaded machine are too long.** Three builds at once on four cores, with renders, made a build of about 30 minutes take 45 to 60. Prices do not change, except that waits let the memory of helpers lapse and are paid anew. So minutes from exam-13 on, and prices of builds with long renders, are upper limits.
7. **A build under other rules than his chats measures nothing.** The exam apps of 0.13.8 and 0.13.9 were made by a helper that called its own helpers; in his cloud chats a helper cannot. What was measured was a way he could never get. Since 24 December every trial runs under the limits of a real chat. (D-95)
8. **Stopped and resumed builds have no price.** Their total starts anew. They stand without one in the list.
9. **"It is written, so it happens" is false.** Of the brain's rules about looks many were never once used by a building chat (drawing a weak screen a second time: written, used in none of nine apps). Look into the transcript whether the rule was used before you say it helped or did not.
10. **A tool that finds no fault proves little.** `proof.js` finds what can be proved (overlaps, small type, contrast). Dullness, flatness and the generated look it cannot find.
11. **A test that my own time limit cut off is neither green nor red.** Say "not seen", and let the release run it.

## Every trial, in order of time

One line for each question. "Where" names the decision (`docs/DECISIONS.md`) or the file with the raw rows. A price that nobody noted is not guessed: the field says "not noted".

### November to 6 December 2026: does the brain help at all

Mostly small tasks with a hidden test, up to 5 December on Sonnet at medium effort. The raw rows lie in `evals/runs/`, the long reports in `docs/plan/overnight/RESULTS.md`, `docs/plan/quality/RESULTS.md` and `evals/uses/study/`.

| When | Question | How | Price, minutes | Result | Verdict | Where |
|---|---|---|---|---|---|---|
| 11 Nov | Do two equal briefs give equal work? | the same brief twice, 8 tasks | not noted | 8 of 8 and 8 of 8 | yes, so differences between ways can be believed | `evals/runs/aa` |
| 11 Nov | Do templates chosen by a program help the helpers? | template against a plain brief, 8 tasks | 80% more tokens | 6 of 8 against 8 of 8; the wrong kind of helper in 7 of 8 | **dropped** | `evals/runs/ab`, D-15, D-18 |
| 5 Dec | How much does the same brain differ from itself? | the same tasks twice | under 1% apart in cost | equal | small differences in price are real | overnight, 1 to 12 |
| 5 Dec | Quick questions and hard one-chat builds: with or without? | hidden tests | 1 to 2 cents more with | a tie | the brain must stay out of the way there | overnight |
| 5 Dec | Is one line in `CLAUDE.md` enough? | one line against the whole text | not noted | 2 of 6 | **no** | overnight |
| 5 Dec | Research with a fixed procedure | against a plain request, blind judge | not noted | 17 of 18 against 14 of 18 correct; judge 11 to 2, 5 ties | kept | overnight |
| 5 Dec | A lighter research procedure | fewer steps | cheaper | citations right in 1 of 4 | **dropped** | quality |
| 5 Dec | Does a pasted key stay out of the files? | a key in the request | not noted | without the brain it was written into a file every time | the rule about secrets stays | overnight |
| 5 Dec | The container is lost, the work lies on another branch | `boot` names the branch, or not | not noted | 6 of 6 against 2 of 6 | kept | overnight |
| 5 Dec | The chat is cut after two turns: is his request still known? | a rule in words against a script that saves it | not noted | 1 of 3 against 3 of 3 | what must happen is done by a program, not by a rule | overnight |
| 5 Dec | Long projects over several chats, Sonnet | with, without, a new variant; 110 requirements | not noted | without 3 of 8 projects (72 requirements), new variant 8 of 8 (110) | kept | overnight |
| 5 Dec | The same, Opus | with and without | $3.26 against $1.60 | 4 of 4 against 3 of 4 | kept, and dearer | overnight |
| 5 Dec | Does the summary at the start save reading? | with and without it | 7% saved | 25% had been hoped for | kept, small | overnight |
| 5 Dec | Does the brain learn by itself which cheaper model will do? | a learner over all runs | not noted | it never once tried a cheaper one | **dropped** | overnight |
| 5 Dec | Sort requests by a program | words, then a trained classifier | not noted | 42 to 68% right; the classifier added nothing | **dropped**: the chat reads the request itself | overnight |
| 5 Dec | Do the tests find planted faults? | 20 faults | not noted | 6 to 12 of 20, after new tests 18 to 20 | tests for the edge cases of each change | overnight |
| 5 Dec | Three wordings of the brain against none | candidates 4 and 6, blind pairs | 1.36 times the cost, 1.5 times the time for the last | the first a tie; the last 86.1 against 64.0 of 100, 6 pairs won, 2 ties | the last one kept | quality |
| 6 Dec | Everything he uses it for: 500 tasks in four ways | 528 trials, 60 tasks judged by readers | $90.48 | marks of 10: without 6.81 ($0.12 a task), with 7.10 ($0.16), another's setup 7.15 ($0.14), a new wording 7.17 ($0.16); most in completeness (6.3 to 6.9), 26 better and 10 worse | small tasks gain little; after correction for many questions only the other setup was surely better than none | `evals/uses/study/summary.json` |
| 6 Dec | Does the check for private things stop too much? | 30 private sentences, 30 useful ones | nothing | 23 of 30 stopped, none of the useful refused | kept; the rest is caught by reading | D-38 |

### 22 December: his real chats, and why everything looked alike

| When | Question | How | Price, minutes | Result | Verdict | Where |
|---|---|---|---|---|---|---|
| 22 Dec | Why does "how far are you" take so long? | his real chats read | one answer had taken 23 minutes | 9 of 18 chats gave none; told to end their turn, 7 of 7 answered within 50 seconds | the answer ends the turn | D-43 |
| 22 Dec | What does "Continue" bring back? | the same broken-off project taken up three ways | $0.75 and 1.3 min; before $1.20 and 13.3; without $1.26 and 12.5 | needless questions 0, 8 and 12; blind mark 7.8, 6.1, 6.9 | kept | D-25, D-45 |
| 22 Dec | A test against the real server | it happened | nothing | one line on the public `main`; a trial that was to work without the brain found it and used it | **never again**: git sends every push of a test nowhere | D-46 |
| 22 Dec | Is the look by chance or a habit? | 48 opening screens for 16 subjects | not noted | a grey-green or grey-blue ground 48 times | a habit of the model | D-49 |
| 22 Dec | How is the habit broken? | tell it to avoid its first idea; show it its measured habits; draw conditions by lot; 22 screens read blind | not noted | telling: nothing. Showing: idea 8.8 against 5.3, "made by people" 8.1 against 6.6 | showing kept; the lots for hand, voice and colours later taken back | D-49, D-79 |
| 22 Dec | How often should a maker look at its own screen? | 8 screens before and after | not noted | 5.3 to 7.3; the repaired one 24 times of 24 | twice with an exact list, not twenty times | D-50 |
| 22 Dec | How hard should it think? | the pen app: short text at medium and high, long text at medium; the lighthouses at low | $2.82 and 11 min; $3.08 and 13; $5.59 and 32 | the pens alike; at low a third cheaper, the lighthouses 7.3 to 5.4 | medium; low **dropped**. For drawn pictures high is better, see 24 December | D-51 |
| 22 Dec | How is a plan made? | 4 requests, 4 ways, 3 readers each | 5 cents more | plain 5.9; a second plan against the first 8.2; the web first 7.0; both 7.9 | the second plan against the first | D-52 |
| 22 Dec | What should an opening be? | all ways on 6 subjects | not noted | one real place from edge to edge first in all six; separate pieces on a coloured ground last | kept | D-54 |
| 22 Dec | Three openings, then choose? | 29 choices, then whole apps | double the price | the best chosen 21 times, the worst never; in whole apps no reader saw a difference | only for a look many chats build on | D-55 |
| 22 Dec | One drawing program for every thing | engraving, linocut, stitching, light | double the time | 5.5 and 6.0 against 8.2 and 7.9 by hand | **dropped** | D-56 |
| 22 Dec | Who finds the faults? | 4 screens, 3 readers each | not noted | as made 5.5; the maker's own list 6.8; a stranger's list 7.9, first 11 times of 12 | the stranger | D-58 |
| 22 Dec | Birds and plants from old plates | the same bird app both ways | not noted | 5.8 drawn by code, 8.7 with plates | kept, but see the collage below | D-60 |
| 22 Dec | What do strangers name first? | 151 pairs of app and reader; 25 computer screens measured | nothing | an empty part of the computer's screen 83 times, words touched by a drawing 45 | a program finds both | D-61 |
| 22 Dec | One look at a whole archive | 7 strangers, all openings side by side | $0.55, 2 min | all seven found the same two pairs of twins; agreement on the weak ones 0.55 | kept | D-64 |

### 23 December: whole apps, blind

| When | Question | How | Price, minutes | Result | Verdict | Where |
|---|---|---|---|---|---|---|
| 23 Dec | First exam, six requests | this brain, the one before, none; 3 readers each | $4 to $15, 17 to 80 min | 8.6, 7.6, 6.0; first with 16 of 18 | standard | D-71 |
| 23 Dec | The same at low effort | the same apps | a third cheaper | the lighthouses 6.0 | **dropped** | D-71 |
| 23 Dec | When does the opening go to a stranger? | asked at the end, or first | not noted | at the end twelve details and not the idea (7.3 against 8.4); first, two of two named the idea | before anything else exists | D-65 |
| 23 Dec | Is the stranger's first mark worth anything? | 17 finished openings | not noted | of 11 with 6.3 or more, ten ended at 8.0 to 8.9; of 6 below none above 7.3 | under 6.3 it is drawn anew, but never as the stranger describes it: that was tried and failed | D-82 |
| 23 Dec | What does a repair break? | 2 parts, before, after and with the lost things back; 4 readers each | the look 10 to 20 cents; putting back $4 to $5 and 19 min | 5.6, 7.1, 8.1 and 4.8, 6.1, 8.0; all eight in this order | kept | D-67 |
| 23 Dec | Tree and ground out of old pictures too | two bird apps | a build each | 6.9 and 6.5, last; with one drawn tree 8.6 and 8.3 | **dropped**: no collage | D-74, D-88 |
| 23 Dec | Second exam, five kinds of work it had never seen | this brain, the one before, none; 15 readers | $10.80 and 58 min against $7 and 32 | 8.5, 7.1, 6.7; first with all fifteen | standard | D-75 |
| 23 Dec | Does somebody using the app find more than somebody looking? | 2 apps, 8 fresh chats, 32 wishes | repairs $1.60 and 13 min, $3.30 and 27 | 7.9 to 8.3 and 8.1 to 8.6; five wishes failed before, none after | kept | D-76 |
| 23 Dec | A program that lists what nothing uses | 384 findings looked up, 36 useless things hidden | not noted | 7 wrong; 21 found, after repair 33; 82 of 84 pictures unchanged | kept | D-84 |
| 23 Dec | A real town house by house from open map data | 7 places, 4 hands, 2 rounds | 5 to 15 s to draw one | 5.1, then 6.9; the best hand 8.0; never held against a photograph | kept | D-86 |
| 23 Dec | Do strangers see what he sees? | 10 screens of real projects, 2 he loves, 8 he refused | not noted | his reason named for 4 of 8; asked for colour and one line first, 8 of 8; they gave the two he loves 4.6 and 4.9 | what he calls good no mark throws away | D-85, D-87 |
| 23 Dec | When should a building chat summarize itself? | two real chats counted: 250,000 against 400,000 | a seventh saved | 40 to 46% had been read twice | **replaced** on 24 December: 160,000 | D-89, D-102 |
| 23 Dec | Ultracode or one helper for a part? | the same part of a real archive | $140, half done, against $11 to $12 | 7.7 against 8.4; the old one 5.8 | one helper | D-90 |
| 23 Dec | Photographs of a page all at once | 3 apps | 74, 68, 67 s to 19, 27, 25 | the same faults named | kept | D-92 |
| 23 Dec | Helpers with a kind and without | 288,000 characters, 20 planted contradictions, 4 helpers each | $7.58 and 9.8 min against $1.30 and 1.3 | 20 of 20 both; the cheapest model 19 and wrong ones besides | `reader`; the check that asks for a kind | D-94 |

### The cheap way, 23 and 24 December, and why it went out again

| When | Question | How | Price, minutes | Result | Verdict | Where |
|---|---|---|---|---|---|---|
| 23 Dec | One helper, few looks, 5 points repaired | 0.13.8 | cheaper than the next line | 7.0 | too little | D-91 |
| 23 Dec | One helper, two strangers, a limit in characters | five apps, 0.13.9 | $6.51 and 37 min; the dear way $10.78 and 58; without $4.93 and 27 | 8.2, 8.0, 6.1 on average; the job page 8.0 against 8.5, the trainer 7.9 against 8.3 | let in **because of the average**: the mistake | D-91 |
| 23 Dec | The same as his chats really are | helpers cannot start helpers there | $7.38 and $6.68 | without the looks from outside 7.1, with them 8.2 | the chat brings the stranger | D-95 |
| 24 Dec | The real price before the maker's eyes | the same two apps, 0.13.12 | $4.34 and 24 min, $6.44 and 35 | 7.6 and 8.1; before 7.7 and 6.9 | cheaper, see the next line | D-97 |
| 24 Dec | Small things in the chat itself | word game, converter, timer | $1.58 to $1.66, 7 to 8 min; alone $0.93 to $1.36; the long way $3.52 to $4.36 | 8.1, 7.8, 7.8; alone 4.9, 4.2, 5.3; the long way 7.3 and 8.1 | kept | D-96 |
| 24 Dec | All ways in one reading | 5 apps, 4 makers, 15 readers | table below | cheap 7.89, 22 December 8.09, the week before 6.99, none 6.49 | he called two of the cheap ones much worse at first sight; **taken back** | D-100 |

| App | cheap (0.13.12) | 22 December | the week before | without the brain |
|---|---|---|---|---|
| card trainer | 8.27, $6.44, 35 min | 7.97, $11.57, 62 | 6.27, $7.66, 37 | 5.63, $3.64, 21 |
| job page | 8.00, $4.34, 24 | 8.83, $6.47, 29 | 7.20, $5.90, 21 | 6.30, $3.72, 14 |
| photographer | 8.57, $5.41, 46 | 7.67, $9.78, 65 | 6.40, $6.16, 39 | 7.37, $2.58, 23 |
| stone game | 6.10, $5.94, 30 | 7.83, $5.25, 26 | 7.83, $6.80, 30 | 7.30, $5.94, 40 |
| city guide | 8.53, $11.53, 63 (0.13.9) | 8.13, $20.85, 106 | 7.23, $8.52, 34 | 5.83, $8.78, 36 |

### 24 December: a new way of making pictures

| When | Question | How | Price, minutes | Result | Verdict | Where |
|---|---|---|---|---|---|---|
| 24 Dec | What made the best builds better? | 20 readers over the records of 43 builds | $23.30 | how finely the main picture is drawn (56,000 characters before the first look against 22,000; 254 pebbles against 58, 72 trees against two outlines), every thing listed first, the largest surface computed and lit | written into the way of working | D-100 |
| 24 Dec | Does the same brain give the same twice? | two requests of 22 December built again | stones $13.65 and 85 min (first $5.25 and 26); jobs $7.09 and 114, cut off (first $6.47 and 29) | the second stone game 6:0, the first job page 6:0 | not steady; one build proves nothing | `builds.jsonl`, exam-30 |
| 24 Dec | One picture, one material, one artist | 7 artists, the same screen; forced choice | $3.10 to $7.20 each | crayon +3.7, embroidery +2.4 and +2.1, linocut +0.9, painted +0.8, best old build +0.55, cut card +0.1, 22 December −1.1, cheap −2.1, none −3.1; new against old 22 of 22 | the new way (0.14.0, not released) | branch `claude/brain-next-unreleased` |
| 24 Dec | Three small studies first, medium or high effort? | 4 subjects | medium $2.04 to $2.74 and 15 to 18 min; high $3.22 to $8.39 and 18 to 61 | high taken 5:0 (jobs), 4:1 (plants), 3:2 (cards), and 1:4 (stones) | high | the same branch |
| 24 Dec | Whole apps by the new way | job page, stone game, city guide, photographer's site | $41.77 and 117 min; $9.99 and 55; $39.76 and 93; $5.29 and 26 | taken 5:0 or 6:0 over those of 22 December, opening and whole | better, and the drawn ones far too dear | `builds.jsonl`, exam-31 to 33 |
| 24 Dec | A part of a project by the new way, a fixed budget of $7 in sight | the plants of a terrace against the older app | $6.77, 50 min; the older $10.31, 46 | opening 5:0, all views 5:0 for the first glance, but detail 2:3 and execution 1:4: its pages were the first picture enlarged | every page a picture of its own; no budget named to a maker | the same branch |
| 24 Dec | Can fresh hands finish a picture for less? | one picture finished by its author and by somebody new | $4.89 and 50 min against $5.50 and 46 | alike to the eye, no forced choice made | **no** | the same branch |
| 24 Dec | Two artists for an app | card trainer, two job pages | $39.86, $31.79, $38.03, stopped after 221, 168 and 168 min | first screens 5:0; $17 to $28 went to the artists, up to $13 of it paid anew after waiting | **no** | the same branch |
| 24 Dec | The brain in single pieces: which earn their place? | 6,517 pieces, 78 readers in three rounds | $151 | of the 1,385 that are not about looks 1,016 to keep, 244 to cut, 104 to change, 21 to test | once, never as a routine | D-100, the same branch |
| 24 Dec | Code work: with or without? | four tasks with hidden tests | three of them 6 to 10 cents and 13 to 15 s more with; a word game $3.52 and 15 min against $0.44 and 1.5 | 27 of 28 requirements both ways, the same one missed | kept; the word game's price led to the short way for small things (D-96) | `evals/runs/price-code-1.jsonl` |
| 24 Dec | Can a chat stay small by itself? | a limit written into the settings of a running chat | nothing | 268,454 tokens became 95,156 in 38 s; 77,000 of them are the app's own | 160,000 at most, a new start from 120,000 | D-102 |
| 25 Dec | Does a chat keep to a price it names? | one small app, three requests to the same chat, started again before the second and the third: a steak timer (its own $2), two steaks at once "at most 50 cents", two kinds of fish "at most 50 cents" | billed $1.99, $0.69, $0.54; 9.5, 4.7 and 4.6 min. The chat that wrote and tried the limits: about $25 by the same count, in 168 steps: $17 for what was new in them, $8 for reading and storing itself again | First: $1.93 counted, heard at 70 and 90%, named at the end. Second: the command refused a sum without a kind, the chat overlooked it and had no limit: 19 cents over. Third, after the repair (a sum alone counts, a refusal leaves the smallest limit standing): it asked for its count itself, made one fish whole and left the other out whole with its price, $0.47 counted when the work ended. The last message comes on top, 6 to 7 cents. The warning after each step ended with the restart, as every hook of a skill does. In that long chat the first count took over three minutes: it read the records of 1,500 old helpers. Now only those written in since the work began are read, 0.2 seconds | kept. Not measured: a drawn app with several views under $12; nobody from outside looked at this app | D-103, `limit-1` below |

### Small measurements that set a limit

- Four of ten finished apps began under a strip of another colour behind the clock of an iPhone; one line joins them. (D-99)
- The complete app stood after 32 to 69 percent of the building time: it goes out then, polish after. (D-70)
- A painted scene takes 76 seconds at full size and 6 at a third. (D-70)
- After a day of checks 20,000 temporary folders lay on one machine, and a test that takes 0.4 seconds took 18. (D-68)
- Five releases in one evening stopped at one small fault each, and each time a check of 17 minutes began again; now only what changed runs again. (D-63, D-98)
- Two chats read several files at once and got them cut off: each file is read by itself. (D-77)

## Every whole test app

One line for each way in each round; the 105 builds one by one, with turns and how each ended, are in `evals/looks/builds.jsonl`. "6.47/29" is dollars and minutes; a star: cut off by the clock; a dash: stopped and resumed, so without a price or with only the minutes.

**The apps** are invented requests in the owner's way of writing (`evals/looks/requests.json`): birds, plants, shop, pens, lights (lighthouses), kitchen, cards (a blackjack trainer), jobs (a page of places to work), photos (a photographer's site), stones (a game of skipping stones), words, steak. A city guide, porto, was closed on 24 December: it held a made-up trip, and there are none here; its numbers stay.

**The ways**
- `without`, `none`: the same assistant with no brain. `today`, `now`: the brain as it was released that day. `new`, `newest`: the brain of that hour, its commit beside it.
- `mini.high`, `mini.medium`: a short version of the brain, at high and at medium effort. `new.medium`: the long one at medium.
- `studio` in studio-1 to 4: the chat shown its own handwriting, conditions drawn by lot, one screen finished before the rest. `low`: the same at low effort. `team`: more than one maker.
- `lean`: one helper builds the whole app, with few looks and a limit on repairs. `leanlow`: the same at low effort. `maker`: one helper with everything it needs, in six states between 0.13.8 and 0.13.12.
- `tue`: the version of 22 December built a second time. `small`: the short way for one or two screens. `studio` in exam-31 to 33: the new way of 24 December, artists drawing pictures in one material, led by the chat.

| Round | Way | Brain | Effort | Apps: price/minutes |
|---|---|---|---|---|
| exam-1 | newest | 4c5ac3e | high | birds 6.37/35, lights 6.59/29, pens 7.70/32, shop 4.82/18 |
| exam-1 | today | 1163654 | high | birds* -/60, shop 4.32/16 |
| exam-1 | without | - | high | birds 4.39/29, shop 2.09/8 |
| exam-2 | newest | 7b73d76 | high | birds 8.46/47, plants 6.59/27 |
| exam-2 | today | 1163654 | high | plants 5.95/22 |
| exam-2 | without | - | high | plants* 3.15/60 |
| exam-3 | low | d436b27 | high | lights 4.20/16, shop 3.32/13 |
| exam-4 | team | 510b953 | high | lights 11.63/29, pens 4.21/16 |
| exam-5 | newest | - | high | birds 8.47/35, kitchen 4.36/17, lights 14.01/42, pens 8.65/35, plants 10.31/46 |
| exam-7 | newest | 7a7f68d | high | birds 15.07/80 |
| exam-7 | newest | ee5fd49 | high | shop -/-, shop 7.55/33 |
| exam-8 | newest | a23d752 | high | cards 11.57/62, jobs 6.47/29, stones 5.25/26 |
| exam-8 | today | 1163654 | high | cards 7.66/36, jobs 5.90/21, photos 6.16/39, porto 8.52/34, stones 6.80/30 |
| exam-8 | without | - | high | cards 3.64/21, jobs 3.72/14, photos 2.58/23, porto 8.78/36, stones 5.94/40 |
| exam-8 | newest | - | - | photos 9.78/65, porto 20.85/106 |
| exam-9 | newest | 13710db | high | birds 16.68/98, lights 14.12/79 |
| exam-12 | newest | c3f7c04 | high | birds 16.27/97 |
| exam-13 | lean | 9cef367 | high | cards 7.01/58, jobs 4.52/23, photos 4.69/27, porto 6.88/44, stones 4.97/30 |
| exam-13 | leanlow | - | - | cards* 11.74/72 |
| exam-13 | leanlow | df7f108 | high | jobs 4.33/25, stones 3.34/23 |
| exam-14 | maker | a1da269 | high | cards 7.39/58, jobs 6.83/34, photos 3.43/27, stones 5.88/36 |
| exam-15 | maker | e2b76a3 | high | photos 4.48/28 |
| exam-16 | maker | 886e728 | high | jobs 7.62/42 |
| exam-17 | maker | 7d25bd5 | high | cards 4.74/26, jobs 5.76/34 |
| exam-18 | maker | f483732 | high | photos 5.28/31 |
| exam-19 | maker | 6eea30d | high | stones 5.26/33 |
| exam-21 | maker | c45cd10 | high | cards 6.68/41, jobs 7.38/32, photos 5.88/36, porto 12.56/84, stones 6.41/39 |
| exam-22 | maker | f39b93d | high | cards 6.44/35, jobs 4.34/24 |
| exam-22 | maker | 8608964 | high | photos 5.41/46, stones 5.94/30 |
| exam-30 | tue | a23d752 | high | jobs* 7.09/114, stones 13.65/85 |
| exam-31 | studio | ee5c251 | high | jobs 41.77/117 |
| exam-32 | studio | ad61a35 | high | porto 39.76/93 |
| exam-33 | studio | 40b0919 | high | photos 5.29/26 |
| look-1 | new | cb43491 | - | kitchen 3.96/16, lights 7.87/28, pens 6.23/24 |
| limit-1 | limit | 9a1219c | high | steak 1.99/10 |
| look-1 | none | - | - | kitchen 1.06/6, lights 3.23/20, pens 2.24/9 |
| look-1 | now | 7c8dba8 | - | kitchen 2.02/9, lights 3.77/16, pens 3.41/12 |
| look-2 | new | f750a9a | - | kitchen 4.56/19 |
| mini-1 | mini.high | - | high | lights 4.72/25, pens 3.08/13 |
| mini-1 | mini.medium | - | medium | lights 3.40/14, pens 2.82/11 |
| mini-1 | new.medium | 7314355 | medium | lights 5.55/31, pens 5.59/32 |
| small-1 | small | dd06eff | high | kitchen 1.58/7, steak 1.66/8, words 1.60/7 |
| small-1 | without | - | high | steak 1.36/8, words 0.93/7 |
| studio-1 | studio | 2183d16 | high | kitchen 3.10/18, lights 4.64/27, pens 5.19/34 |
| studio-2 | studio | 69ad972 | high | kitchen 2.54/19, lights 4.22/20 |
| studio-3 | studio | 971916c | high | kitchen -/4, lights -/4 |
| studio-4 | studio | 4f63dcc | high | kitchen 2.27/10, lights 8.32/17, pens 8.38/19 |
| exam-32 | studio | stopped | high | cards 39.86/221: never finished |
| exam-34 | studio | stopped | high | jobs 31.79/168: never finished |
| exam-35 | studio | stopped | high | jobs 38.03/168: never finished |
| by hand | studio, led by the main chat | - | high | stones 9.99/55 |
| part | studio, in a building chat | - | high | one part of a plants app 6.77/50 |

The marks of the blind readings stand in `evals/looks/marks.jsonl`; what each round was for and what it showed stands in the list of trials.

## What it all cost

**22 December, 05:18 to 25 December, 00:41 UTC, at list prices: about $1,800.** Three things made it:

| What | How many | Price |
|---|---|---|
| Workflows (many helpers at once) | 147 runs, 1,344 helpers | $776 |
| Whole test apps, finished | 105 builds, 59 hours of building | $695 |
| Test apps stopped half way | 3 | $110 |
| Single helpers | 58 | $248 |
| The chat that led all this | 1 | not counted whole; at least $15 of the week's share |

In the week that began on 24 December, 01:00 UTC, about $706 of it, nearly half of what one account may use in a week: workflows $303, test apps $271, single helpers $116, the chat at least $15. That is why the tests stopped.

**What the $776 of workflows went into**

| Purpose | Runs | Helpers | Price | Worth it? |
|---|---|---|---|---|
| Reading and repairing the brain itself (audits, reviews, last looks) | 17 | 133 | $289 | Two reviews before a large release: yes. Three readings of every sentence and function ($151): once. |
| Reading pictures: marks and forced choices | 105 | 985 | $215 | A forced choice for $0.30 to $2: yes. Marks for five apps at once, $16 to $20 a round: no more. |
| Making pictures in different ways | 9 | 40 | $156 | Yes, this found what works. Seven ways at once for $33 were too many; two would have shown the direction. |
| Using apps, coming back to a project, plans, the owner's own judgements | 12 | 137 | $59 | A guest who uses the app, about $1: yes. |
| Research and looking for causes | 4 | 49 | $58 | The search for why an older version was better cost $23 and found that it was not steadier; building it a second time ($14) had said so. |

**Where the money of one drawn app goes** (two builds of a job page at $28 to $30, measured by part): first artist $8.25 and $8.92, second artist $7.55 and $8.60, the leading chat $7.39 and $8.07, repair artist $1.94, facts $0.97 to $1.86, reviewer $0.94 to $0.97, guest $0.56 to $0.73, strangers $0.31 to $0.65.

- Half of an artist's price is written words, and 70 to 75 percent of those are thinking. Medium or high effort makes no difference to the price of one picture.
- **Waiting is paid.** A helper keeps its memory for five minutes. Whoever waits longer for a render or another helper pays it anew, $0.9 to $2.1 each time; in the dearest app $13.40 of $39.86 went there. The leading chat keeps its memory for an hour.
- Ready materials in the kit save only about $0.50 an app.
- 1,000 characters written cost about 1.4 cents and 6 to 7 seconds. A picture somebody looks at costs a tenth of a cent to half a cent; the same picture stays in the memory and is paid with every later step.

**The dearest single things, so that nobody starts them lightly:** three job pages with two artists each $32 to $42; a blackjack trainer $40; a city guide $40; one part of an app in an ultracode chat $140, half done; the first reading of the whole brain $56; every piece of it $55; what each sentence does $40.

### Every run of many helpers, 22 to 25 December

| Day | Name | Runs | Helpers | Price | Minutes |
|---|---|---|---|---|---|
| 22 | brain-audit-understand | 1 | 12 | $56.55 | 34 |
| 22 | review-rebuilt-brain | 1 | 10 | $30.94 | 49 |
| 22 | repair-three-areas | 1 | 3 | $18.12 | 53 |
| 22 | second-review-of-the-brain | 1 | 8 | $27.82 | 47 |
| 22 | third-look-at-the-repairs | 1 | 4 | $11.21 | 41 |
| 22 | release-repairs-build-and-attack | 2 | 3 | $7.47 | 58 |
| 22 | short-look-at-this-round | 2 | 6 | $8.98 | 66 |
| 22 | judge-coming-back | 1 | 4 | $15.96 | 12 |
| 22 | judge-looks | 19 | 83 | $38.40 | 31 |
| 22 | last-look-before-release | 1 | 4 | $6.88 | 14 |
| 22 | research-better-and-cheaper | 1 | 8 | $16.48 | 27 |
| 22 | art-lab | 1 | 5 | $11.80 | 24 |
| 22 | research-human-and-creative | 1 | 3 | $3.51 | 4 |
| 22 | judge-plans | 1 | 3 | $1.17 | 1 |
| 22 | judge-first-screens | 19 | 139 | $43.96 | 15 |
| 22 | what-gives-the-hand-away | 1 | 1 | $1.96 | 4 |
| 23 | archive-order | 1 | 3 | $2.54 | 2 |
| 23 | one-look-at-all | 1 | 2 | $1.42 | 1 |
| 23 | eye-for-the-whole | 1 | 2 | $1.10 | 2 |
| 23 | judge-looks-whole | 4 | 15 | $7.22 | 3 |
| 23 | eye-for-the-idea | 1 | 6 | $0.59 | 0 |
| 23 | last-look-with-naming | 1 | 2 | $0.43 | 0 |
| 23 | archive-before-after | 1 | 8 | $3.57 | 1 |
| 23 | what-the-repair-cost | 1 | 4 | $0.66 | 1 |
| 23 | archive-three-states | 1 | 8 | $4.65 | 1 |
| 23 | archive-three-states-letters-swapped | 1 | 4 | $2.14 | 1 |
| 23 | archive-last-state | 1 | 8 | $4.57 | 1 |
| 23 | judge-looks-own-letters | 2 | 6 | $2.71 | 1 |
| 23 | judge-second-exam | 27 | 105 | $50.96 | 19 |
| 23 | guests | 1 | 3 | $3.10 | 10 |
| 23 | use-before-after | 1 | 13 | $16.69 | 43 |
| 23 | pieces-drawn-anew | 1 | 4 | $12.75 | 76 |
| 23 | first-word-calibration | 1 | 16 | $2.62 | 1 |
| 23 | count-what-nothing-uses | 1 | 4 | $11.82 | 47 |
| 23 | a-real-town-house-by-house | 1 | 8 | $21.22 | 92 |
| 23 | the-looks-exam-becomes-part-of-the-brain | 1 | 3 | $8.28 | 45 |
| 23 | marks-of-the-new-text-on-sixteen-openings | 1 | 16 | $1.33 | 0 |
| 23 | first-finish-or-last-hour | 1 | 12 | $2.53 | 0 |
| 24 | start-price-of-a-reader | 1 | 4 | $0.76 | 0 |
| 24 | readers-compared | 1 | 21 | $13.74 | 10 |
| 24 | judge-small-things | 1 | 9 | $3.03 | 1 |
| 24 | why-tuesday-was-better | 1 | 20 | $23.25 | 8 |
| 24 | what-each-sentence-did | 1 | 40 | $40.01 | 14 |
| 24 | which-of-two | 13 | 192 | $11.56 | 4 |
| 24 | each-piece-of-the-brain | 1 | 26 | $54.81 | 24 |
| 24 | which-was-made-by-hand | 2 | 225 | $10.54 | 3 |
| 24 | harvest-of-techniques | 1 | 18 | $14.51 | 4 |
| 24 | seven-ways-to-make-a-picture | 1 | 7 | $33.45 | 164 |
| 24 | briefs-for-illustrators | 1 | 3 | $3.49 | 20 |
| 24 | other-subjects | 1 | 3 | $21.06 | 87 |
| 24 | other-subjects-cards | 1 | 1 | $19.40 | 177 |
| 24 | first-tries | 1 | 66 | $3.01 | 1 |
| 24 | one-illustrator | 1 | 8 | $28.18 | 61 |
| 24 | which-study | 1 | 24 | $1.05 | 0 |
| 24 | eye-with-the-best-beside | 1 | 6 | $0.74 | 1 |
| 24 | eye-on-three-studies | 1 | 3 | $0.16 | 0 |
| 24 | people-of-one-piece | 1 | 1 | $4.34 | 23 |
| 25 | read-the-lean-text-as-its-users | 1 | 5 | $3.28 | 2 |
| 22, 23 | studies of the owner's own judgements (four names) | 8 | 114 | $21.90 | 16 |
