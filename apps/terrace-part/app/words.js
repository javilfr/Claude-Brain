// Every word the app says. Facts come from data/plants.json; what stands here is how they are said.
import { age, ahead, dateWords, day, lastWritten, next, number, slug, state, thirsty, weekday } from './plants.js';

const cap = (s) => s[0].toUpperCase() + s.slice(1);
const list = (a) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`);
const days = (n) => (n === 1 ? 'one day' : `${number(n)} days`);

// How to water each of them; one that is new here simply has none until a line is written for it.
const HOW = {
  aloe: 'Water the earth, never into the rosette, and leave nothing standing in the saucer.',
  'swiss-cheese-plant': 'Water until it runs out below, then empty the saucer.',
  bougainvillea: 'One long drink at the foot, then leave it alone again.',
  'lemon-tree': 'Slowly, until it runs out below. It drops leaves when it dries out, and also when it stands in water.',
  'bird-of-paradise': 'A deep drink, then let the top of the earth dry before the next.',
  lavender: 'At the rim of the pot, not over the cushion. Wet roots harm it more than cold does.',
  'passion-flower': 'At the foot of the drainpipe, not on the leaves.',
  geranium: 'On the earth, not on the leaves. A dry day does it less harm than a wet week.',
  'caper-bush': 'Leave the can where it is.',
};
export const how = (p) => HOW[slug(p.name)] || '';

// "the aloe", but "the Swiss cheese plant"
export const the = (p) => `the ${/^(Swiss|[A-Z][a-z]+'s)\b/.test(p.name) ? p.name : p.name[0].toLowerCase() + p.name.slice(1)}`;

export const when = (d, t) => (d === t ? 'today' : d === t + 1 ? 'tomorrow' : d === t - 1 ? 'yesterday' : d > t && d < t + 7 ? `on ${weekday(d)}` : `on ${dateWords(d)}`);

/** Nothing written down for a fortnight: then the list is old, and that is what has to be said, not that a plant waited 300 days. */
export const old = (plants, t) => thirsty(plants, t).length > 0 && t - lastWritten(plants) > 14;

/** The line for today: [what counts, what to do with it]. */
export const line = (plants, t) => {
  const w = thirsty(plants, t), n = next(plants, t);
  if (old(plants, t)) return [`${cap(number(w.length))} ${w.length === 1 ? 'wants' : 'want'} water, by the list.`, `The last watering in it is from ${dateWords(lastWritten(plants), true)}.`];
  if (w.length) {
    const late = state(w[0], t).late, alone = w.length === 1;
    const waited = late ? `it has waited ${days(late)}` : '';
    if (alone) return [`${cap(the(w[0]))} wants water.`, waited ? `${cap(waited)}.` : n ? `Then ${list(n.plants.map(the))} ${when(n.day, t)}.` : ''];
    return [`${cap(number(w.length))} want water.`, `${cap(the(w[0]))} first${waited ? `, ${waited}` : ''}.`];
  }
  return ['Nobody is thirsty.', n ? `${cap(list(n.plants.map(the)))} ${when(n.day, t)}.` : ''];
};

/** What stands on its page about water: the answer first. */
export const water = (p, t) => {
  const s = state(p, t);
  if (s.never) return ['Never watered', ''];
  const rhythm = `Every ${p.water_every_days === 1 ? 'day' : `${number(p.water_every_days)} days`}, last ${when(day(p.watered), t)}.`;
  if (!s.thirsty) return [`Water ${when(s.due, t)}`, rhythm];
  if (s.late > 14) return ['Water today, by the list', rhythm];
  return ['Water today', s.late ? `It has waited ${days(s.late)}. ${rhythm}` : rhythm];
};

/** What the plant is called for those who cannot see it. */
export const says = (p, t) => { const [a] = water(p, t); return `${p.name}: ${a[0].toLowerCase()}${a.slice(1)}`; };

export const since = (p, t) => {
  const d = day(p.since), { years, months } = age(d, t);
  const long = years ? `${number(years)} ${years === 1 ? 'year' : 'years'}` : months ? `${number(months)} ${months === 1 ? 'month' : 'months'}` : '';
  const came = /^(a cutting|seed|left|it |from )/.test(p.from) ? p.from : `from ${p.from}`; // his words, joined to a sentence
  return `${long ? `${cap(long)} here, since` : 'Here since'} ${dateWords(d, true)}: ${came}.`;
};

/** Where it stands, in his words, and how tall it is. */
export const place = (p) => `${/^climbs/.test(p.stands) ? `It ${p.stands}` : cap(p.stands)}. ${height(p)} tall.`;

export const height = (p) => (p.height_cm >= 100 ? `${(p.height_cm / 100).toFixed(2)} m` : `${p.height_cm} cm`);
export const after = (p, t) => { const [, b] = ahead(p, t, 60); return state(p, t).thirsty && b ? `Watered today, it is next ${when(b, t)}.` : ''; };
