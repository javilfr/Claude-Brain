---
name: brain-create
description: Anything he will look at or call by name - screens, sites, apps, icons, game art, palettes, names. Load before the first CSS or drawing.
---

# Look and names

What he rejects most is work that looks generated; what he asks for is far more detail in every part that still reads calmly. You draw plainly unless told otherwise, so: **make visuals look better.** A small change to a screen needs only steps 3 and 6. `LOOK` is `<brain>/kits/look`.

1. **Source.** Build each product on one real object from its subject (a road guide, a tide chart). A tool used in a hurry is built on its task: the one answer first, fast; the detail goes into how its things are drawn, not into more of them. Take one or two pictures of the object (one search, no more) and measure its proportions, line widths, colours and density. If a pasted spec prescribes a look, keep its functions and bans, and show him its opening screen beside yours.
2. **Few decisions.** Draw three real versions of the opening screen, different in composition, main drawing, ground and typeface; recommend the best and go on with it. Derive the rest from about ten values in one tokens file. Every mark carries a value, an identity or a construction fact; items differ because their data differ. One loud thing per screen, fine detail in low contrast (words stay readable).
3. **Not by default:** cream ground, one italic or coloured word in a title, small spaced capitals, monospaced labels, 01/02/03, middle dots, arrows on links, identical rounded cards, gradients, near-black with one bright accent, emoji as icons, stamps, grain, fade-ups. Unless his words or the source ask.
4. **Proof first.** Finish the opening screen, or one sample of a series, before the rest. `node LOOK/proof.js <page or folder> --ref <source picture>` photographs each screen into a temporary folder and lists what a machine can prove wrong. Open every picture and correct. For a whole product, a fresh `reviewer` then gets only the pictures, the source and his words. A likeness is laid over photographs, and should match them as well as they match each other. Failed twice: change the method, not the strokes.
5. **His choice** decides icons, names, styles and first looks. Put ten numbered pictures (or his number; for a first look the three of step 2) in a folder, `node LOOK/choose.js <folder> --title "..." --question "..."`, look at the page it names, publish it as an artifact: he swipes, compares and copies one line, "3, with the colours of 7". Names: five in the chat, numbered, the plainest first, one line each; plain words, never Latin or invented ones. Work on meanwhile; redraw the chosen one properly, wherever it is used.
6. **Done:** every view looked at, 390 and 1440 px (`--wide`), light and dark, with three times his things, failing (never "saved" when it was not) and, where he fills it in, empty (`--steps`); used twice in a row with nothing cleared; what can be tapped looks it; no word crosses a line, a shadow or an edge; what is cropped runs to the edge of the screen or of its own ground; pictures newer than the last edit. Send him the picture in the chat.

**An app that shows his things** (places, collections, trips) looks finished every day and grows from the chat: what he types into an app stays on his phone, where no chat sees it. So no form, "add", settings or backup unless he asks for one, and no "yet", "unknown", "0 photos" or empty part. Leave out what is not known. Where the page needs it, take a public fact with its source, or else an example with the word "Example" on it, never about people, health, money or feelings. List the examples in your last message; his yes takes the mark away. Keep one record per thing in a content folder, with a few lines there for the chat that adds the next, so that one sentence of his makes a page.

An auxiliary chat gets `proof.js` through `BRAIN chats open` (`.brain/look/` in the project). Its brief names the object, the loud drawing, what must stay, and says "Make visuals look better."

The look never changes facts or numbers.
