# Owner guide

The brain is a repository you attach to a Claude Code chat next to your project. It holds how the work is done, what earlier projects taught, and your standing rules. Your project holds everything about itself. You read, tap and type; nothing here needs a computer.

## Start a chat

1. Open Claude Code on your phone and start a session with two repositories: **Claude-Brain** and your project. For a new project attach only Claude-Brain and say what you want: the chat offers you the new repository, and one tap makes it.
2. Pick the model once and keep it: Claude Opus 5.6. For the main chat of a long project choose effort **max**, or type `/effort max`; for everyday work **high** or **medium** is as good and uses far less of your week.
3. Say what you want in your own words, or use a phrase below.

## A long project has one main chat

- You talk to the **main chat**. It plans, decides, judges how things look, merges and releases. It opens the **auxiliary chats** it needs, each with its own part, on Opus 5.6 high, and brings their work together.
- You can open any auxiliary chat and type there. It does what you say, and your words arrive in the main chat too.
- When the main chat gets full it compacts and reads its place again from the project's files. It also takes in what is new in the brain, then and each time you type **Continue**. You need not do anything, and there is no reason to start a new one unless you want to.
- If a chat waits for "Approve or deny", the main chat tells you which one and what to tap. This should become rare: auxiliary chats no longer do the things that caused it.
- If you do start a second main chat, tell the first one, or type **Hand over** in it. Only one may merge.
- **Projects**, a test feature of Claude Code, look similar: one conversation that starts threads. Good for a stream of small separate tasks; attach the brain and your project to it. For large work keep a main chat: the conversation of a Project cannot be set to effort max, and nobody there judges how the parts fit together.

## What to type

| You type | What happens |
|---|---|
| **New project:** one sentence | It is set up and the work starts. |
| **Continue** | The chat finds the newest work, wherever the last chat left it, and goes on until everything open is done. |
| **Audit** (all of it, or one thing) | Everything is listed and looked at with fresh eyes; each fault is repaired everywhere it occurs, and it is looked at again until a round finds nothing. You get the numbers. |
| **/goal** and what must be true at the end | The chat cannot stop early: after each turn a second, small model looks whether that is reached, and if not it goes on. For "do not stop until …". **/goal clear** ends it. |
| **Quick:** a question | A direct answer. |
| **Go deep:** a question | A researched answer with sources, kept as a memo. |
| **From now on** … | It becomes a standing rule that every later chat has. The page with these rules is public, so say how you want the work done, not why. To end one: "forget the rule about …". |
| **Status**, or **Where are we?** | Where things stand, what waits for you, what it cost. You get it from the records after about a minute. Did you also want the work to go on, the chat starts again by itself when its first check has ended; you need not write anything. |
| **Hand over** | Everything saved, and one line to paste in a new chat. |
| **Go back** | The project returns to what was online before this version, or to the day or version you name. Say it again and it goes further back. Nothing is erased. |
| **What did you learn?** | What the brain learned lately, in plain words. |

All of it works in Spanish.

## Choosing how things look

When it is a matter of taste you get numbered pictures and one recommendation. Answer with the numbers. The rest of the work goes on meanwhile.

## What to read, in your project

- **STATUS.md**: done, next, cost.
- **NEEDS_YOU.md**: the few things only you can do, as taps. Work does not wait for them.
- **.brain/PLAN.md**: the plan of a large project, on one page.
- **.brain/DECISIONS.md**: what was decided for you and why. To turn one around, say so in the chat.

## Keys and passwords

Never paste one in a chat. When a chat needs a key you get a secure form; for a key of the finished app you get the taps to store it. If one ends up in a chat, make a new one at the provider. A release stops when it finds a key in what would go out.

## What it costs

The dollars in STATUS.md are list prices, not your bill. What you use up is your plan's weekly allowance, shared by all chats. A main chat looks at it before it opens many others and tells you when the week will not carry the plan.

## Job search

In a chat with your job-search repository say what you want: "sweep for jobs", "tailor my resume for <link>", "write to <company>", "I applied to <company>", "what should I do this week?". `MATCHES.md` holds the open postings scored for you, `TRACKER.md` your applications, `out/` the Word files. Nothing is sent without you.

## If something seems wrong

- Type **Check the brain** in a chat with the brain attached.
- To undo something the brain learned, say which; it stops using it.
- If an app does not show your latest changes, type **Status**: the chat compares the live address with the last release.
