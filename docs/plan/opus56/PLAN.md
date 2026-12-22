# The brain for long projects on Opus 5.6

22 December 2026. The owner asked for a complete audit of the brain, for the use he makes of it most (long projects) and for the new model, and for everything it showed to be repaired. This page is the record: what was found, what was changed, what the trials showed, what is still weak. Why each choice was made stands in `docs/DECISIONS.md`, D-22 to D-48. The projects are private, so they have no names here.

## 1. How it was looked at

- **The real work.** His newest six projects: every branch, the saved requests, and the transcripts of the chats this account can still read. One project alone had 35 chats in two days, another about a hundred in two weeks.
- **His own words.** Every message that could still be read in the six projects and in chats about the brain, sorted by what it asks for.
- **The engine.** Run on copies of the real repositories with all their branches, several chats at once, containers that vanish.
- **The model.** About 45 official pages read on the day, prices and measurements included.
- **The brain's own trials.** Recomputed from the raw rows.

Twelve readers each took one side and wrote a memo. Each serious finding was made to happen in a copy before anything was changed. The finished version was then given to seven others who had not built it, to break it.

## 2. What was wrong, by what it cost him

| # | Found | What it did to a project | Now |
|---|---|---|---|
| 1 | The brain knew one chat at a time. He works with one main chat and ten to thirty others | 27 chats of one project ran without any of it. They overtook each other on `main`, stopped at approve-or-deny questions, missed messages for up to 40 minutes, and built one part twice | Main chat and auxiliary chats, with a brief, an owner for every folder, one merger and a list that cannot forget a branch: `brain chats`, the skill `brain-chats`, the common brief in every project (D-22) |
| 2 | "Continue" merged the three newest branches, whoever owned them | Replayed: three abandoned branches instead of the right one, 308 commits missing; in another project two chats' unfinished work merged into the main chat | One branch comes back, chosen by record and content; the others are named (D-25) |
| 3 | Unfinished work of several folders was saved to one place, the last one winning | The newest version of a redesign was hidden behind an older one, and the advice printed for it would have brought back the older | One place per folder; `boot --restore --take <ref>` brings back exactly what was saved, on top of what is newer |
| 4 | What he typed after the first message was not saved | 1 of 14 messages in one project's list, 8 of 20 in another's, which was 99% pasted documents | His words are read from the transcript, also those typed while a chat works; pasted documents are kept beside them, other chats' texts are left out |
| 5 | A version of the brain finished on 3 December, three of his standing rules and the records of 61 chats lay on side branches | He repeated himself; the brain's picture of what work costs rested on a tenth of it | What a chat learns, and the brain's own changes, go to `main` by themselves (D-26, D-27); his rules are one page every chat loads (D-28) |
| 6 | Nothing said which model and effort a chat gets, and the memory recommended Fable | Chats went on working on Fable after he had chosen Opus 5.6; the helpers of a main chat at max all ran at max | Fixed roles, named each time a chat or helper is opened (D-23) |
| 7 | Visual work was finished when the page was not blank | "Vibe coded" was his word for apps whose checks were all green | One method, tools that photograph and check every screen, his choice from numbered pictures (D-29) |
| 8 | Checks were written by the author of the code | An independent reader found 86 faults behind 549 passing tests | One look by somebody who did not build it; audits as a kind of work of their own (D-30) |
| 9 | The release ran the checks before looking at `main`, up to three times, with a learned time limit | 39 minutes lost once, a long check cut off once, released branches that looked unfinished for ever | One loop for every repository (D-26) |
| 10 | Costs left out most helpers and used old prices | One chat was shown as $33 that had cost $89 at list price | Every helper is counted, prices of 22 December, one figure for a whole project |
| 11 | After a compaction nothing told the chat to read its place again; one project had a setting that compacted at 184,000 tokens | Two chats spent 19% and 26% of their time compacting | `CLAUDE.md` says what to keep and what to run; the hook tells an auxiliary chat; boot names a setting that is too low |
| 12 | "Without narrating the process", bans on looking at git, "be thorough" | Hours of silence on his phone; a chat not allowed to notice that a note was old | Reasons instead of bans; a plan in two sentences and one line at each major part, as the makers of Opus 5.6 advise |

What worked and was kept: work ends in `main` without asking him; checks recorded with their exit code; features that turn true only after a passing check; decisions written down with their reason; the saving of unfinished work, which is the only reason some of it still exists; the short core text.

## 3. What Opus 5.6 changed

- It follows a goal with its reasons better than a list of steps, and takes a ban literally. The texts were rewritten from orders to reasons, and general orders to verify were removed where a check exists.
- It keeps its work simple unless asked for more. So the visual method asks for detail by name, and lists the looks that give a page away as generated.
- Its effort levels lie close together in quality and far apart in price: 55.7% to 57.6% on the hardest coding test, from about $1.35 to $12.68 a task. So max is for the chat that decides, high for those that build, medium for small and fully described parts.
- Its context is large and compaction is cheap. A main chat stays, compacts and reads its place from the files; a handover is for when he wants one.

## 4. What the brain does in a long project now

1. **Start.** Boot says which project, which branch holds the work, what is next, what other chats left. His words are saved.
2. **Plan.** One page he can read, with what he can open first.
3. **Divide.** Parts that are independent become auxiliary chats; what several share is built first. `chats new`, `open`, `opened`.
4. **While they work.** The main chat does its own part and waits for news without spending anything. A question goes into the chat's brief as an answer.
5. **Merge.** Each part: only its own files, its check on the merged code, undone when red. Then a look at the whole.
6. **Release.** One call.
7. **End.** The list of branches must be empty or explained.

## 5. What seven others then broke

Seven readers who had built none of it got copies of the finished version and the real projects, one side each: the texts, a long project from start to end, lessons, saving and hooks, releases, the tools for looks and the trial, his real repositories. They came back with 100 faults, 28 of them serious. Three more tried to refute the serious ones and those in the middle; all but one could be made to happen again. The gravest, all repaired and each with a test that fails on the older code:

- **Coming back.** Cloud copies of a repository stop at 50 commits, so "which branch is newest" was guessed from a cut-off past. Two branches with different positions were joined line by line. A message that existed only in a side copy was not brought back. Now the past is completed first (one to three seconds), fields are joined by meaning, and his words return from every side copy.
- **Releasing.** Files edited while a long check ran went out as "green"; when `main` had moved, only a quick check ran on the joined code; a pasted key could go out; "go back" stopped at the first merge (D-34, D-35).
- **His words.** In chats without the brain, texts of the program and of other chats were filed as his; a message that quoted one was dropped; links and commit numbers became "[secret removed]" while several kinds of real keys stayed; with many pictures the save took too long and saved nothing (D-37).
- **What becomes public.** Corrections had no check at all; a note could name a doctor or an employer (D-38).
- **The tool for pictures** stopped at its first line in every project that is written as modules, which is most of his, and photographed maps before they were drawn.
- **The trial** below could have been won on three points the new version cannot lose, and refused correct solutions for their layout.
- **The texts** contradicted each other on taking over, on asking, on where a key goes, and forbade the one look that makes a short answer about a project true.

## 6. What six more then found

The repaired version went to six new readers, again on copies: his real repositories, a long project from start to end, releases, what becomes public, the texts, the tools for looks and the trial. They proved 63 points, 13 of them serious. All 13 and the 34 in the middle were given to others who tried to refute them: every one held, and for 27 they found a better repair than the one proposed. All 63 are dealt with, each fault in the scripts with a test. The gravest:

- **"Continue" on one real project brought back the older of two lead branches** and left out a whole finished build. A later main chat that had saved only his page counts now, and what others put on `main` meanwhile is taken in at the start.
- **"Go back"** went back a month on two projects, because older releases had left no record; said twice, it brought back the version he had just rejected; and when this branch was behind `main`, the next release undid it without a word. Now each release writes down what it replaced, every "go back" goes one version further, and when nobody knows what was before, it changes nothing and shows the versions (D-35).
- **A release let most kinds of live keys through** (mail, database, hosting), although the saving of unfinished work knew all of them. A file that appeared while the checks ran was not noticed either. Both stop a release now, and so does a search for keys that did not finish (D-34).
- **What he typed in an auxiliary chat after its part was merged** never reached the main chat, and every command said that nothing was left. His words from every chat now arrive at the next look, and a chat he wrote in opens again (D-42).
- **A commit made while a merge was being checked was thrown away** when that check was red. Now nothing is undone then, and the next merge waits.
- **A day after any chat its correct note was called old**, and the next chat was told not to follow it.
- **The page said the brain costs 1.16 times as much**: true for an earlier version. The one it shows cost 1.85 times on the three long projects that both sides finished.
- **The trial** below started every auxiliary chat without the common brief, so the new way of working would have been switched off in the trial that judges it; and an app that deletes the wrong entry would have passed.

### A short third look, at the repairs themselves

Three more readers tried only what the 63 repairs had changed, and a second one checked each of their 26 findings. The lesson of the round: in ten cases it was the repair that had broken something. The gravest:

- **`main` was red, by the hand of the one who released it.** Lessons were landed after the release, without the whole suite; one test measured the search in the memory as it is that day, and the new lessons moved its figures. It measures on a frozen copy now.
- **"Continue" passed over a chat that was cut off before its first note**, and called its work somebody else's. The last snapshot of such a chat counts now; a copy of another chat's branch counts only when it holds all of that chat.
- **"Go back" put aside, without a word, what a chat had built and not yet released.** It names each piece now, writes the list into the decisions, and says how to bring one back.
- **In the brain itself "go back" kept the new instructions and brought back the old program.** There, only what was learned and his rules stay.
- **A check whose output was shortened (`npm test | tail -20`) was green whatever the tests said.** Where a result counts as proof it is red now.
- **A key given to a plain name (`FINNHUB_API_KEY = "…"`) went out with a release.** It stops one now; names and values made to be public do not.
- **An auxiliary chat he had stopped himself could be taken over by the main chat.** What he stops stays stopped.

### And a fourth, at what the third had changed

One reader played a new project from its first message to its release with nothing but the texts, one attacked the releases, one the choice of the branch; a second pair of eyes checked them. 28 findings, and again it was mostly the repairs that had broken something. All are repaired, each with a test:

- **The first day of a new project.** The first thing its repository received was a side branch with a copy of his first message, which GitHub then takes for the main one; and opening an auxiliary chat from `main` put code online that nobody had checked. `main` comes first now, a chat that stands on it is told to leave it, and nothing goes online with a brief (D-44).
- **"Continue" left the newest work aside** when a small correction in another chat was saved later, or when he had asked an old chat a question. The rule "every save counts" was one round old. The branch with the newest note leads now, and what he asked an old chat for later comes on top or is named with its command (D-45).
- **"Go back", taken back again before the release,** put a false label on the next one, and "further back" could bring the rejected version live when something else had come in between.
- **In the brain, "no, bring the newer one back"** ran the older command, which erased a rule he had given in between. It prints the exact way now.
- **"Where are we?" took 23 minutes.** In the trial on real projects both versions of the brain ran the whole check of the project before they answered. The answer comes first now (D-43).
- **A test wrote one line on the public `main`,** and a trial chat without the brain found the brain on the same machine. Neither can reach it any more (D-46).

### And what his own chats showed the same day

While this was being finished he worked on, in a main chat that had started the evening before. Watching what it had to work with showed four things no reader had found:

- **A chat that stays open never got a newer brain.** Everything here is made for main chats that stay for days, and the copy of the brain in such a chat stayed as old as the chat. It brings itself up to date now: at "Continue", after every compaction and before it opens other chats, and it is told what to read again (D-48).
- **An app about his own things kept saying what it did not know.** The rule "never guess about him, show it as missing" filled screens with "not recorded" and "add a table". Such an app is fed through the chat and looks finished every day now; the picture tool names words that read as unfinished, and a visible `undefined` or `NaN` is a fault (D-47).
- **Preparing a chat could wait for ever.** The command read a text handed to it until its end, and in a call with several commands that end never comes. It looks for three seconds now.
- **One old setting made every chat of a round dearer**, and the main chat had no way to hear of it. The command that opens chats names it now, in the moment before they are paid for.

### And a fifth look, at those

One reader with nothing but the change and the task to break it found twelve weak spots; its proofs were played again on the repaired version, and each has a test now. The four that mattered:

- **One faulty version on `main` would have stopped every open main chat for good:** its brain no longer started, so it could not fetch the repair either. The new version is tried first; when it does not start, the chat stays with the one it has, says so, and takes the next good one.
- **What a chat said first won over what it said last.** After an update a chat writes its notes into a second file, and the older account of the same thing was the one that counted: "half done" stayed although the work was released. The last word counts now.
- **A page of the brain's could be renewed in the middle of a git operation**, a revert with a conflict for example, and git then no longer knew that anything was under way. Nothing of the brain's commits into such a moment any more, nor under a check that runs.
- **The picture tool took words for faults:** a lesson that explains "undefined" could not pass. It tells a broken value from a word that is meant.

## 7. The live trial

An invented long project, played by real chats: "Continue" with eight wishes, auxiliary chats started all at once, one of them cut off and its machine lost, another one's branch refused by the server, a changed wish in the middle, the main chat's machine lost too, and a new chat with nothing but "Continue." Twenty things are then checked in a fresh copy of `main`, in a real browser. How it is counted was written down before the first run: `evals/fleet/PREREG.md`.

**The pilot** (the new brain, once, to test the trial itself): 19 of 20, 9 minutes, $3.44 at list price. It brought back the right branch, put the forgotten Build 3 into `main`, noticed that both auxiliary chats had left nothing and built their parts itself. The lost point was earned: both last messages ended with a question about something it had already decided. The core text and the common brief now say what to write instead: what was chosen, and that a word of his changes it.

## 8. What is still weak

- **It costs more than Claude Code without a brain.** On the three long projects that both finished, 1.85 times as much; that was the version before this one, on the model before this one. The core text has grown since, from 3,490 to 5,996 bytes. What saves is elsewhere, in what his real chats wasted: compacting too early (an estimated 20 to 36% of the two chats looked at), and waking a large main chat once for every auxiliary chat instead of once for several (14 wakes were 46% of one chat).
- **Auxiliary chats have only the project.** The tool that opens them attaches one repository. They follow their brief and the block in the project, not the skills, and they leave no cost record of their own.
- **What a machine cannot see.** The check for personal things reads words and sentence forms, not meaning. The picture tool proves faults, not beauty; that stays with the main chat's look and his.
- **Two managed projects in one chat:** the commands ask which one is meant.
- **Deleting branches on GitHub** may be refused to a chat. Then he gets the taps.
- **A file changed during a check and put back exactly** is not noticed; a key in a commit that another branch already carried out cannot be held back.

## 9. Left out on purpose

| Not done | Why |
|---|---|
| Claude Code's own Projects as the base | D-41. The brain behaves inside one |
| A link that opens a chat with everything set | A link can select one repository only; he needs two |
| `/goal` set by the brain | Only he can type it. It holds a chat to "do not stop until …"; it is in his guide |
| A smaller context window | In the project that had one, compacting early cost an estimated 20 to 36% of the two chats looked at |
| A brain in every auxiliary chat, as a copy inside the project | Two copies drift; the common brief is one page and is renewed by the main chat |
