---
name: brain-research
description: Research a question with sources and leave a memo. Use for "Go deep: …", "Research …", "Find out …", "Compare …", legal or technical questions where claims need sources, or in Spanish "Investiga …", "A fondo: …".
---

# Research

The outcome is an answer he can act on: every factual claim tied to a source that says it, estimates kept apart from facts, false premises named, and a memo a later chat can reuse.

1. **Brief.** One sentence for the question, what a useful answer looks like, how current it must be, and when to stop (a simple fact: a few sources; a comparison or open question: more). Check `BRAIN recall "<question>"` and the project's `research/` folder first.
2. **Plan.** List the sub-questions and, for each, the kind of source that would settle it (the primary page, the paper, the official docs). Note any premise in the question that may be false.
3. **Wide, then deep.** Short, varied searches first; then open the primary sources. Prefer the original over a summary of it.
4. **Evidence log.** In `research/<topic>-evidence.md`, for every fact you may use: the URL, the date read, and the exact sentence or number copied from the page. A claim with no copied evidence cannot go in the memo as fact.
5. **Draft.** `research/<topic>.md`: the answer in the first five lines with a confidence level; each claim with an id (C1, C2 …), its source URL and a confidence; contrary evidence; what is unknown; what was searched.
6. **Verify with fresh eyes.** Give the draft and the evidence log to a researcher agent that has not seen your reasoning: for each claim id, does the cited page say it? It answers supported / not supported / unreachable per claim. Fix or drop every claim that is not supported, and say in the memo how many claims were verified.
7. **Tell him** the answer and two or three reasons in plain words, then the memo path. If the question rests on a false premise, or the answer cannot be known from public sources, say so first.

A fact that other projects will need goes to the learning inbox with its source: `BRAIN learn note --trust external --source <url> --text "…" --class research`.
