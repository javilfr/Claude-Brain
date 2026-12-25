// The terrace and the page of each plant. Who is thirsty is decided in plants.js, what is said in words.js, what is drawn in make/.
import { scene, travel } from './scene.js';
import { leaf, wayBack } from './leaf.js';
import { calendar, dateWords, slug, state, thirsty, today, weekday } from './plants.js';
import { after, how, line, place, says, since, water } from './words.js';

// The plant's address -> the name of its pictures. One without a line here stands on the terrace as a freshly planted pot.
const DRAWN = {
  'bird-of-paradise': 'strelitzia', 'swiss-cheese-plant': 'monstera', bougainvillea: 'bougainvillea', 'lemon-tree': 'lemon', lavender: 'lavender',
  'passion-flower': 'passion', aloe: 'aloe', geranium: 'geranium', 'caper-bush': 'caper',
};
// Where its paper tag hangs when it is thirsty, in points of the phone's picture; the computer's is seen from the same spot, 1.172 times as large.
const TAG = {
  aloe: [333, 618], monstera: [316, 288], bougainvillea: [172, 338], lemon: [234, 556], strelitzia: [118, 512], passion: [262, 372],
  geranium: [50, 440], lavender: [78, 354], new: [190, 536],
};
const drawn = (p) => DRAWN[slug(p.name)] || 'new';
const $ = (id) => document.getElementById(id);
const make = (tag, text = '', more = {}) => Object.assign(document.createElement(tag), { textContent: text }, more);

let plants, day, home, shown = '', notes = [];

async function read() {
  const url = new URL('../../data/plants.json', import.meta.url);
  try {
    const r = await fetch(url, { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    const l = await r.json();
    try { localStorage.setItem('plants', JSON.stringify(l)); } catch { /* a private window */ }
    return l;
  } catch (e) { // no net on the terrace: the list as it was last read
    const l = localStorage.getItem('plants');
    if (l) return JSON.parse(l);
    throw e;
  }
}

function terrace() { // as it stands today
  const first = thirsty(plants, day)[0], names = [...Object.values(DRAWN), 'new'];
  for (const name of names) {
    const p = plants.find((q) => drawn(q) === name);
    home.set(name, !p ? null : state(p, day).thirsty ? 'thirsty' : 'fine');
    home.tap(name, p ? () => { location.hash = `#/${slug(p.name)}`; } : null);
    home.set(name === 'caper' ? 'can' : `can-${name}`, name === 'caper' ? (first ? null : 'stands') : first && drawn(first) === name ? 'stands' : null);
  }
  label();
  const [a, b] = line(plants, day);
  $('today').replaceChildren(make('strong', a), document.createElement('br'), b);
}

function label() { // a paper tag at the foot of every bottle; and for a voice, what each plant wants
  notes.forEach((gone) => gone()); notes = [];
  const at = ([x, y]) => (home.view.startsWith('desk') ? [985 + (x - 195) * 1.172, 345 + (y - 340) * 1.172] : [x, y]);
  for (const p of plants) {
    const name = drawn(p);
    home.el.querySelector(`button[data-name="${name}"]`)?.setAttribute('aria-label', says(p, day));
    if (!state(p, day).thirsty) continue;
    const a = make('a', p.name, { href: `#/${slug(p.name)}`, className: 'tag', tabIndex: -1 });
    a.setAttribute('aria-hidden', 'true');
    notes.push(home.add(a, ...at(TAG[name])));
  }
}

function weeks(p) { // three weeks of floor: wet on the days it drinks
  const box = make('ol', '', { className: 'weeks' });
  calendar([p], day).forEach((d, i) => {
    const wet = d.plants.length > 0, li = make('li', '', { className: wet ? 'wet' : '' });
    li.append(make('span', dateWords(d.day).split(' ')[0]));
    li.style.backgroundPosition = `${(i % 7) / 6 * 100}% ${Math.floor(i / 7) / 2 * 100}%`;
    li.setAttribute('aria-label', `${weekday(d.day)} ${dateWords(d.day)}${wet ? ', water' : ''}`);
    box.append(li);
  });
  return box;
}

function tell(p) { // the page of one plant
  const [answer, more] = water(p, day), s = state(p, day), i = plants.indexOf(p);
  const by = (k) => plants[(i + k + plants.length) % plants.length], link = (q, rel) => make('a', q.name, { href: `#/${slug(q.name)}`, rel });
  const file = `img/pages/${drawn(p)}.${s.thirsty ? 'thirsty' : 'fine'}`;
  const pic = make('picture'), night = make('source', '', { srcset: `${file}-night.webp`, media: '(prefers-color-scheme: dark)' });
  pic.append(night, make('img', '', { src: `${file}.webp`, alt: `${p.name}: ${p.stands}`, width: 1200, height: 1500 }));
  const up = make('a', 'The terrace', { href: '#/', className: 'up' });
  const wall = make('article'), nav = make('nav');
  nav.setAttribute('aria-label', 'The plants beside it');
  nav.append(link(by(-1), 'prev'), link(by(1), 'next'));
  const drink = make('p', '', { className: 'drink' });
  drink.append(make('strong', answer), ...(more ? [document.createElement('br'), more] : []));
  wall.append(make('h1', p.name), make('p', p.latin, { className: 'latin', lang: 'la' }), drink, make('blockquote', p.note),
    make('p', `${since(p, day)} ${place(p)}`));
  if (how(p)) wall.append(make('p', how(p)));
  if (!s.never) wall.append(make('h2', s.thirsty && after(p, day) ? after(p, day) : 'Wet tiles are its days'), weeks(p));
  wall.append(nav);
  $('page').replaceChildren(pic, up, wall);
  wayBack(up);
  leaf({ page: $('page'), prev: `#/${slug(by(-1).name)}`, next: `#/${slug(by(1).name)}`, up: '#/' });
}

async function show(move = true) {
  const p = plants.find((q) => `#/${slug(q.name)}` === location.hash), was = plants.find((q) => slug(q.name) === shown);
  const on = $('page'), top = $('terrace');
  if (p) tell(p); else leaf();
  document.title = p ? p.name : 'Plants';
  shown = p ? slug(p.name) : '';
  if (p) scrollTo(0, 0);
  const there = (q) => home.middle(drawn(q));
  if (move && p && !was) await travel(home, { el: on }, ...there(p));
  else if (move && !p && was) { scrollTo(0, 0); await travel({ el: on }, home, ...there(was), true); }
  // whoever tapped on during the way decides
  on.hidden = !shown; top.hidden = !!shown;
  dispatchEvent(new Event('resize'));
}

async function fresh() { // a page left open: the next morning, or after he has told the chat that he watered
  const d = today(), l = await read().catch(() => plants);
  if (d === day && JSON.stringify(l) === JSON.stringify(plants)) return;
  day = d; plants = l; terrace(); show(false);
}

try {
  plants = await read();
  day = today();
  if (location.hash.length > 2) await show(false); // straight to its page: the terrace is drawn behind it
  home = await scene($('terrace'), 'img/terrace');
  home.el.append($('head'));
  $('head').hidden = false;
  terrace();
  home.el.addEventListener('view', label);
  await show(false);
  addEventListener('hashchange', () => show());
  document.addEventListener('visibilitychange', () => { if (!document.hidden) fresh(); });
  setInterval(fresh, 600000);
} catch (e) {
  console.error(e);
  const again = make('button', 'Try again', { type: 'button', onclick: () => location.reload() });
  const box = make('p', 'The plants did not load. ', { className: 'failed' });
  box.append(again); $('terrace').replaceChildren(box); $('terrace').hidden = false; $('page').hidden = true;
}
