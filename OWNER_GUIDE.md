# Owner guide

## What this is

The Claude Brain is a repository you attach to every Claude Code chat next to the project you want built. It holds the method, helpers and memory that make Claude plan, build and check your project well, using as few tokens as it can. It learns from each project, and every change it makes to itself is a small, reviewable change you can undo with one click.

You only read files, click in a browser, or type in the chat. If a step ever has to run on your own computer, Claude gives one copy-and-paste box per step and says what it should print.

## Starting a chat

1. Open Claude Code on the web (claude.ai/code) on your phone or computer.
2. Start a new session and select two repositories: **Claude-Brain** and your project. For a new project, first create an empty repository on GitHub and select that.
3. Pick the model. Opus 5.5 is the right choice for everyday work. Choose Fable 5.2 when you start a new project or something is genuinely hard. Keep one model per chat: switching makes Claude re-read everything at full price.
4. Type one of the phrases below, or just say what you want in your own words.

## What to type

| You type | What happens |
|---|---|
| **New project:** one sentence | The project is set up. You get at most three questions in one message, each with the answer used if you do not reply. Work starts straight away. |
| **Start running** / **Continue** / **set up** | Claude picks up exactly where the last chat stopped and keeps going until everything open is done, without asking. It stops only when you say so, when everything left needs you, or before a step that cannot be undone (deleting data, spending money, publishing), which waits for your yes in NEEDS_YOU.md. |
| **Quick:** a question or small change | A direct answer or a small fix, with no planning. |
| **Go deep:** a question | A researched answer with sources, saved as a memo. |
| **Status** | Where things stand, what is next, and what it has cost, in a few lines. |
| **Hand over** | Everything saved and pushed, and one line to paste into a new chat. |
| **What did you learn?** | A plain summary of what the brain learned in recent weeks, and how many real results each lesson rests on. |
| **Go back** | Returns the project to its last release you accepted, with a new change rather than by erasing history. |
| **Stop after this** | Finishes the current piece of work, saves, and summarises. |

The phrases work in Spanish too ("Nuevo proyecto: …", "Continúa", "Estado"). Claude replies in the language you write in.

## The three files you read

All are in your project repository on GitHub:

- **STATUS.md**: what is done, what is next, and what it cost. Short enough for a phone screen.
- **NEEDS_YOU.md**: the few things only you can do (an account, a key, a payment), as numbered click steps. Work never waits on these.
- **.brain/DECISIONS.md**: one line per choice Claude made on your behalf. To reverse one, edit the line on GitHub and write **OVERTURNED** with what you want instead. The next chat applies it.

In the brain repository, **learning/CHANGELOG.md** lists in plain words what the brain has learned (it appears after the first lesson is applied).

## Answering questions

Just reply in the chat; Claude records your answer in the right file. You can also edit NEEDS_YOU.md on GitHub and add **RESOLVED:** to an item. If you do not answer, the stated default is used and recorded, so you can change it later.

When Claude needs an API key, it either shows a secure form or adds a NEEDS_YOU.md item saying where to store the key in the environment's settings. Never paste a key in the chat. If a key does end up in the chat, replace it with a new one from the provider's website.

## What things cost and where to see it

STATUS.md shows tokens used and their list-price equivalent, for the latest chat and the project so far. On your subscription you are not charged those dollars; the real limit is your plan's usage window, and the figures show how fast work uses it. Fable 5.2 and fast mode may draw on usage credits rather than plan limits, so both are kept for when they are worth it. Claude runs at most four helpers at once unless you ask for more; wide fan-out has used up usage windows before.

## Job search

The brain is an expert job-search team. In a chat with your job-search repository attached, say what you want: "sweep for jobs", "tailor my resume for <link>", "write the outreach for <company>", "I applied to <company>", "what should I do this week?".

- `MATCHES.md`: open postings from every target employer's job system, scored 0-100 for you, with the reasons; new ones marked NEW. A GitHub Action refreshes it every morning (Actions → Job sweep → Run workflow to run it now).
- `RANKED_USES.md`: over 1,000 ways Claude can help, ranked for you by evidence, fit and time.
- `TRACKER.md`: your applications, the funnel, and the step that leaks.
- `out/`: your resume and letters as Word files.

Postings come only from feeds employers publish; nothing logs in for you, and nothing is sent or submitted without you.

## Add-ons

A normal chat uses only the brain's core: it orients itself, plans against your exact words, builds, checks, releases, saves and pushes. Some extras stay installed but run only when you ask for them or a skill needs them:

- **HR department**: a rack of 100 helper templates, with a token wage and a timebox for each helper. Claude now gives helpers short plain instructions by default, because in the one fair test plain instructions passed 8 tasks of 8, while instructions built on automatically chosen templates passed 6 of 8 and used 80% more tokens. Say "use HR" or ask for an "HR report" to use it.
- **Model learning**: suggestions for cheaper models and effort levels. It has too little variety to save anything yet (almost every result so far is on one model), so it only reports. Ask "what has the brain learned about cost?".
- **News radar**: checks official Anthropic and Claude Code pages for changes. It no longer runs at the start of every chat, which used the network and changed brain files each time; it runs when the brain consolidates what it learned, or when you ask "what is new?".
- **Job search**, **parallel schedules** for very large projects, **code maps** and **evaluations**.

Nothing was deleted; any of these can go back on the default path (see D-18 in `docs/DECISIONS.md`).

## Undoing something the brain learned

Ordinary chats only record what happened. The learning itself is folded in by one chat at a time, with only the brain attached (the weekly run, or when you type **Consolidate**), so two chats never change the brain's memory in conflicting ways. Claude opens each learning change as one pull request on the Claude-Brain repository on GitHub, described in plain words. Merge it to keep it. To undo a merged one, open that pull request and press **Revert**, then merge the revert.

## If something seems broken

Type **Check the brain** in a chat with the brain attached. Claude runs the brain's self-checks and explains any problem plainly. If a recent learning change caused it, revert that pull request as above. Your projects are not touched. A check named **brain** also runs on GitHub for every change to the brain; a red cross on a pull request means do not merge it yet.

If a chat says another chat is working on the same project, close the other chat or tell Claude which one continues.

If an app does not show your latest changes, type **Status**: when the project has a live address, Claude checks whether it serves the latest release and, if not, says so first with what to click.
