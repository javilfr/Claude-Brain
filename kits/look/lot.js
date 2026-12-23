#!/usr/bin/env node
// lot.js: conditions for a screen, drawn by lot, against the one screen this model designs every time.
//
//   node lot.js "watches"                      one of each: whole, voice, hand
//   node lot.js "watches" whole                that one again, once, when it would make the screen untrue
//   node lot.js "watches" + "fossils" + "food" several areas of one product at once: no condition comes twice while they last
//
// Run it inside the project: what was drawn is kept in its .brain/lots.jsonl, so that no two of its areas are built alike.
'use strict';
const fs = require('fs'), path = require('path');

const LOTS = {
  // What blind readers put first was one thing from edge to edge; separate pieces on a ground came last, however well drawn.
  whole: [
    'a cut straight through: every thing lies at its own depth, height or layer',
    'a plan seen from straight above: the real place, every thing at its own spot in it',
    'one single thing as large as the screen; its own parts carry the names, the facts and the way to the others',
    'the surface on which each of them has just left its trace, and the trace is seen before the thing',
    'one real line from edge to edge, a shore, a ridge, the edge of a table, a street, and all of them on it where they truly stand',
    'a field without gaps, edge against edge: of each the one part that tells it',
    'one place at one hour, seen by somebody who stands in it: the near things large, the far ones small',
    'the cover is off: the inside of one thing, everything where it really sits',
    'one true scale from the smallest to the largest, and the scale itself is the picture',
    'the way from one to the next as it was really gone',
    'one force that reaches all of them, light, water, wind, heat or time, drawn large, with what it does to each right now',
    'the thing in use, in the hand or at its work, close enough to touch; the rest of the screen is what it works on',
    'the working sheet of the people who look after such things, filled in for exactly these',
  ],
  voice: [
    'the largest words are what the owner says about it',
    'the largest sign is one number with its unit, the one the whole screen turns on',
    'the name is by far the largest thing on the screen, and all of it is there',
    'only the names, and not a word more before the first touch',
    'no words but those that stand on such things in life, engraved, painted, sewn or stamped, until something is touched',
    'one whole sentence, spoken, with the facts inside it',
    'a question that the picture answers',
  ],
  hand: [
    'engraved in one ink: every line cut along the form, crowded where it is dark, none where light falls; never a hatching laid over a finished shape',
    'an engraving coloured by hand: lines cut along the form, thin clear colour under them',
    'cut in linoleum: two or three inks, the subject\'s own colours, and the edge of the knife',
    'a maker\'s drawing: section, parts, measures, all to scale',
    'cut out of paper in layers, with real shadows',
    'stitched: threads that follow the form, in the colours of the thing itself',
  ],
};
const root = (d) => (fs.existsSync(path.join(d, '.brain')) ? d : path.dirname(d) === d ? null : root(path.dirname(d)));

function main() {
  const args = process.argv.slice(2), own = (a) => Object.hasOwn(LOTS, a), kinds = args.slice(1).filter(own), areas = args.filter((a, i) => !(i && own(a)) && a !== '+');
  if (!areas.length || areas.some((a) => a.startsWith('-'))) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 8).map((l) => l.slice(3)).join('\n')); process.exit(2); }
  const home = root(process.cwd()), file = home && path.join(home, '.brain', 'lots.jsonl');
  let had = [], kept = Boolean(file);
  try { had = file && fs.existsSync(file) ? fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).flatMap((l) => { try { return [JSON.parse(l)]; } catch { return []; } }) : []; } catch { kept = false; }
  if (!kinds.length) {
    const t = JSON.parse(fs.readFileSync(path.join(__dirname, 'taken.json'), 'utf8'));
    console.log(`What ${t.model} designs every time, whatever the subject, and takes for its own idea (${t.how}):`);
    console.log(t.taken.map((l) => '  - ' + l).join('\n') + '\nThat is taken. Whatever comes to your mind first is this screen, also when it feels new.\n');
    console.log(`What gives its hand away (${t.seen}, in brackets on how many it was named). It does each of these while it draws:`);
    console.log(t.hand.map((l) => '  - ' + l).join('\n') + '\n');
  }
  const again = [];
  for (const area of areas) {
    console.log(`Drawn for ${area}:`);
    for (const k of kinds.length ? kinds : Object.keys(LOTS)) {
      // never what this area had before; what no other area has first; else what was drawn least
      const uses = (t) => had.filter((r) => r.lot === t).length, mine = LOTS[k].filter((t) => !had.some((r) => r.area === area && r.lot === t)), pool = mine.length ? mine : LOTS[k];
      const least = Math.min(...pool.map(uses)), best = pool.filter((t) => uses(t) === least), lot = best[Math.floor(Math.random() * best.length)];
      had.push({ area, kind: k, lot });
      console.log(`  ${k.padEnd(7)} ${lot}${k === 'hand' ? '\n          (where plates of a great artist carry the screen, plates.js, the hand is that artist\'s and all you draw follows it)' : ''}`);
      if (least && uses(lot) > 1) again.push(lot);
      try { if (kept) fs.appendFileSync(file, JSON.stringify({ area, kind: k, lot, on: new Date().toISOString().slice(0, 10) }) + '\n'); } catch { kept = false; }
    }
  }
  if (!kinds.length || kinds.includes('hand')) console.log('  colours never by lot, nor from the material of the hand: measured in his photographs of the subject, else in the best there are');
  if (again.length) console.log(`Drawn before for another area, all of its kind are used up: ${again.join('; ')}. Solve it another way there.`);
  if (!kept) console.log('Not remembered: this folder is in no project with .brain/. Run it inside the project, or the next draw may give the same.');
}
if (require.main === module) main();
module.exports = { LOTS };
