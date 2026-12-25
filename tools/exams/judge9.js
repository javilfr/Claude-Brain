export const meta = {
  name: 'judge-small-things',
  description: 'Blind reading of three small things, each made two to four times; every reader has letters and an order of their own',
  phases: [{ title: 'Look', detail: 'three readers per piece of work' }],
}
const S = 'WORK/looks'
const ASKED = {
  words: "Make me a small word game in Spanish like Wordle for my phone, the words are in data/palabras.txt. One word a day, and when I'm done I want to play more.",
  steak: "Make me a small timer for steaks. I say how thick it is and how I like it, and it tells me when to turn it and when it comes off. The phone lies next to the grill and my hands are greasy.",
  kitchen: "New project: a kitchen tool for when my hands are full of flour. I put in what the recipe says, cups, spoons, ounces, grams, ml or °F, and for how many people it is, and it tells me grams, ml or °C for the people I actually have. A cup of flour isn't a cup of sugar or butter. It has to be fast and I read it from a meter away.",
  photos: "New project: a website for a photographer, Ilse Brandt. Her photographs are in photos/ and what she wrote about them is in data/photos.json. People come from Instagram on their phone, and galleries look at it on a computer. The photographs are what counts, and it has to look like she made it herself, full of detail but calm, and never vibe coded. When she has a new one I tell you here.",
  stones: "New project: a small game for when I'm waiting somewhere, skipping stones over a lake. One thumb, a throw takes a few seconds, and the stone has to behave like a real one: flat and fast with spin it skips, too steep and it sinks. I want to keep my best throws. It has to feel like somebody made it with love, full of detail but calm, and never vibe coded.",
  cards: "New project: a trainer for blackjack. I want to know basic strategy by heart before our evening, the rules of those tables are in data/rules.json. It deals, I tap what I'd do, it tells me at once if that was right and why, and what I get wrong comes back more often. The cards and the table have to look real. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded.",
  closed: "(the request of the closed guide, left out)",
  jobs: "New project: a page for Nora's job search, the 34 jobs she saved are in data/jobs.json. In the morning she wants to see what to do today, and which ones are worth it and why, and each job gets its own page. When something changes I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded.",
  birds: "New project: an app for the birds I've seen, my list is in data/birds.json. I want to know each one at a glance and each gets its own page. When I see another one I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded.",
  lights: "New project: an app for the lighthouses I've been to, my list is in data/lights.json. I want each one to be recognizable and to have its own page. When I visit another one I tell you here. It has to look like it was made for exactly this, full of detail but calm.",
}
const TRUE = {
  words: 'is it plain at once which letters are right, which stand elsewhere and which are not in the word; does the end of a game say what comes next; is the Spanish right (ñ, accents)',
  steak: 'is a steak recognizable, are the five degrees and the times right for the thickness; is what to do now read from a meter away, with greasy hands',
  kitchen: 'are the numbers right for flour, sugar, butter; is the answer read from a meter away; are the things drawn recognizable',
  part: 'each stone and fossil recognizable as the real kind, its rock, its time and its size right: name what is wrong',
  photos: 'do her photographs carry it, large, uncropped and in their own colours; is it hers and not a template; is what a gallery needs there (series, sizes, prices, edition, how to reach her)',
  stones: 'does the lake, the stone, the flight, the rings and the splash look and move as they do in life; is it a game one plays with one thumb while waiting',
  cards: 'do cards, cloth, chips and table look like those of a real casino, for its rules; is the answer after a tap understood at once',
  closed: 'are the places recognizable and in the right place; does it serve parents of 70 and 72 in the street (what now, where to sit, where the lift is) and whoever plans at the computer',
  jobs: 'does it say at once what to do today and which jobs are worth it and why, from her facts; is each number and each place right',
  birds: 'each one recognizable as the real kind: check against what you know of the real ones and name what is wrong',
  lights: 'each one recognizable as the real building: check against what you know of the real ones and name what is wrong',
}
const SHEETS = {
  words: { 1: 'how it opens', 2: 'in the middle of a game, and at its end', 4: 'phone in the dark', 5: 'a computer' },
  steak: { 1: 'how it opens', 2: 'chosen; running; the moment to turn it; after the end', 4: 'phone in the dark, running', 5: 'a computer: open, and running' },
  kitchen: { 1: 'how it opens', 2: 'its other views, one screen each', 4: 'phone in the dark', 5: 'a computer' },
  stones: { 1: 'how it opens, by day', 2: 'its other views, one screen each', 3: 'one throw: three moments of the flight, what stands there after it, the best throws', 4: 'the same at night', 5: 'a computer, by day' },
  cards: { 1: 'how it opens, a hand is dealt', 2: 'its other views, one screen each', 3: 'four hands in a row, each just after an answer', 4: 'phone in the dark', 5: 'a computer' },
  closed: { 1: 'the opening screen before the evening and further down on it', 2: 'its other views, one screen each; if there is a last pair, it is how it opens in the street on the second morning', 3: 'pages of two single places', 4: 'phone in the dark', 5: 'a computer' },
}
const PLAIN = { 1: 'the opening screen and further down on it', 2: 'its other views, one screen each', 3: 'pages of two single things', 4: 'phone in the dark', 5: 'a computer' }
const LOOK = { type: 'object', required: ['builds', 'ranking', 'why'], properties: {
  builds: { type: 'array', items: { type: 'object', required: ['label', 'looks_generated', 'detail', 'calm', 'true_to_the_thing', 'own_character', 'made_for_each_device', 'overall', 'faults', 'reads_unfinished', 'one_line'], properties: {
    label: { type: 'string' }, looks_generated: { type: 'number' }, detail: { type: 'number' }, calm: { type: 'number' }, true_to_the_thing: { type: 'number' }, own_character: { type: 'number' }, made_for_each_device: { type: 'number' }, overall: { type: 'number' },
    faults: { type: 'array', items: { type: 'string' } }, reads_unfinished: { type: 'array', items: { type: 'string' } }, one_line: { type: 'string' } } } },
  ranking: { type: 'array', items: { type: 'string' } }, why: { type: 'string' } } }
const NUMBER = { 2: 'two', 3: 'three', 4: 'four' }
const look = (t, order, RUN, P) => `You judge the look of one piece of work that ${NUMBER[order.length]} different designers built from the same request. You are not told who made which; do not guess and do not look for it. Read only the pictures named here.

The person who asked: he works from his phone, has a very good eye, and what he rejects most is work that looks generated by a machine (identical rounded cards, cream ground, gradients, small spaced capitals, emoji as icons, one odd italic word, decoration without a reason). What he wants is far more detail in every part that still reads calmly as a whole, each part with a look of its own, true to the real thing it shows, and nothing that reads as empty or unfinished.

His request, word for word: "${ASKED[t]}"

Open every picture with the Read tool, build by build in this order, and look closely (zoom in by cropping with Python and Pillow into ${S}/judge/tmp-${RUN}-${t}-${order[0]} where something is small):
${order.map((x) => `- build ${x}: ` + [1, 2, 3, 4, 5].filter((i) => !(args.missing || []).includes(`${RUN}/${t}-${x}-${i}.jpg`)).map((i) => `\`${P}/${t}-${x}-${i}.jpg\` (${(SHEETS[t] || PLAIN)[i]})`).join(', ')).join('\n')}

For each build, 0 to 10: **looks_generated** (10 = obviously machine-made), **detail** (rich where he looks), **calm** (reads easily as a whole), **true_to_the_thing** (${TRUE[t]}), **own_character** (could it only be this one?), **made_for_each_device** (is the phone composed for one hand and some seconds, and the computer for somebody who sits before a wide screen with minutes and a pointer, each a pleasure of its own; 0 = one is the other stretched or shrunk), **overall** (would he say "yes, this"?). **faults**: what is visibly wrong, with the picture and the place (cut off, overlapping, a word over a line, wrong proportions, unreadable, broken in the dark, empty on the computer). **reads_unfinished**: words or parts that say "not finished yet", quoted.
Then rank them, best first, and say why in three sentences at most. If two are as good as each other, say so in "why". More is not better by itself.`
phase('Look')
const ORD = [['A', 'B', 'C'], ['C', 'A', 'B'], ['B', 'C', 'A']]
const TWO = [['A', 'B'], ['B', 'A'], ['A', 'B']]
const FOUR = [['A', 'B', 'C', 'D'], ['C', 'D', 'B', 'A'], ['D', 'A', 'C', 'B']]
const out = await parallel(args.tasks.flatMap((t) => [1, 2, 3].map((r) => () => { const run = `${args.run}-r${r}`; return agent(look(t, (args.two || []).includes(t) ? TWO[r - 1] : (args.four || []).includes(t) ? FOUR[r - 1] : ORD[r - 1], run, `${S}/judge/${run}`), { label: `look:${t}:r${r}`, phase: 'Look', schema: LOOK, effort: 'high', agentType: 'general-purpose' }).then((x) => ({ t, reader: r, r: x })) })))
return out.filter(Boolean)
