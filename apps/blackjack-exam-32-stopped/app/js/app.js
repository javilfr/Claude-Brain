import { scene } from './scene.js';
import { cloth, notes, warm, spread, describe, said } from './cards.js';
import * as G from './game.js';
import { ROWS } from './strategy.js';
import { NAME, RULE, holds, why, price, verdict, INSURANCE, countdown } from './words.js';
import { PLACE } from './place.js';
import { openView } from './views.js';

const KEY = 'third-base';
const load = () => { try { return G.read(localStorage.getItem(KEY)); } catch { return G.fresh(); } };
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch { /* a private window: it is only kept while the page is open */ } };
const [rules, odds] = await Promise.all(['data/rules.json', 'data/odds.json'].map(async (f) => (await fetch(f)).json()));
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const wait = (ms) => new Promise((ok) => { setTimeout(ok, calm.matches ? 0 : ms); });
const el = (tag, cls, ...kids) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids); return e; };

let tip = '', m = load(), g = null, overAt = 0, openAt = 0, red = null, turn = 0;
const table = document.getElementById('table'), voice = document.getElementById('voice');
const s = await scene(table, 'img/table', { night: () => false, hold: true });
const place = (f) => PLACE[f] || PLACE.phone;
const cards = cloth(s, place), written = notes(s, await (await fetch('data/waiting.json')).json());
warm();
const FIELD = { H: 'hit', S: 'stand', D: 'double', P: 'split', R: 'surrender' };

// --- the words on the cloth ---
const speak = (t) => { voice.textContent = t; };
const say = (head, text = '', cls = '', now = '') => { const e = el('div', 'say ' + cls, el('b', '', head)); if (text) e.append(' ', el('span', '', text)); if (now) e.append(' ', el('b', '', now)); s.words('say', e); };
const today = () => { s.words('line', countdown(rules.evening)); };

// --- what the table shows of what he knows ---
const step = (n, name) => { const have = place(s.view.split('-')[0]).steps[name], at = have.findLastIndex((x) => x <= n); return String(name === 'bet' ? Math.max(1, at + 1) : Math.max(0, at)); };
const pocket = document.createElement('div'); pocket.className = 'pocket';
function standing() {
  const n = G.waiting(m).length;
  s.set('cuts', step(n, 'cuts').replace(/^0$/, '') || null);
  s.set('stack', m.run ? step(m.run, 'stack') : null);
  s.set('rack', step(Math.round((1 - G.left(m.shoe) / G.FULL) * 100), 'rack'));
  const count = G.sitting(m);
  s.words('count', count === 280 ? 'All 280 by heart' : count ? `${count} of 280 by heart` : G.once(m) ? `${G.once(m)} right once` : '280 to learn');
  written(G.waiting(m));
  s.words('owed', n ? `${n} to come back` : null);
  // the squares of the pocket card: inked in once they sit, pale while they are new, ringed red while they wait
  const p = place(s.view.split('-')[0]), c = p.pocket, Q = 14;
  if (!pocket.isConnected) cards.layer.prepend(pocket);
  pocket.replaceChildren(...c.blocks.map((b, n) => {
    const e = document.createElement('canvas'), x = e.getContext('2d'), [w, h] = b.size, [cw, ch] = b.cell, [a, d] = b.middle.mm;
    e.width = w * Q; e.height = h * Q;
    Object.assign(e.style, { width: w * 4 + 'px', height: h * 4 + 'px', left: -w * 2 + 'px', top: -h * 2 + 'px', transform: `translate(${a * 4}px,${d * 4}px) rotate(${c.turn}deg)` });
    ORDER[n].forEach((r, j) => G.UPS.forEach((u, i) => {
      const key = `${r}:${u}`, had = m.cells[key], owes = had?.owe || m.cells[key + ':n']?.owe, at = [(i + .06) * cw, (j + .06) * ch, cw * .88, ch * .88].map((v) => v * Q);
      x.fillStyle = p.inks[FIELD[G.right(key)]]; x.globalAlpha = G.sits(m, key) ? .95 : had?.yes ? .32 : 0; x.fillRect(...at);
      if (owes) { x.globalAlpha = 1; x.strokeStyle = '#c3201d'; x.lineWidth = 5; x.strokeRect(at[0] + 2, at[1] + 2, at[2] - 4, at[3] - 4); }
    }));
    return e;
  }));
}
const ORDER = [ROWS.filter((r) => r[0] === 'h').reverse(), ROWS.filter((r) => r[0] === 's').reverse(), ['p1', 'p10', 'p9', 'p8', 'p7', 'p6', 'p5', 'p4', 'p3', 'p2']];
function fields(right) {
  const c = g && !g.over ? G.can(g) : {};
  for (const [a, name] of Object.entries(FIELD)) s.set(name, right === a ? 'right' : g?.over ? (a === 'H' || a === 'S' || g.last?.[a] ? 'ready' : 'asleep') : 'DPR'.includes(a) && !c[a] ? 'asleep' : 'ready');
}
const bets = () => { const n = g.hands.reduce((a, h) => a + h.bet, 0); s.set('bet', g.hands[0].out === 'gave up' ? 'half' : step(n, 'bet')); s.place('bet'); if (n > 1) s.place('bet', ...s.middle('bet'), { size: .8 }); };

// --- one hand after the other ---
function next(want) {
  const mine = ++turn;
  if (g) { if (red) { sendBack(); cards.away('shoe'); } else cards.away('rack'); }
  g = G.deal(m, Math.random, want);
  save(); standing(); fields(); bets(); today();
  const h = g.hands[0].cards, begin = red ? 260 : 60;
  red = null;
  cards.show(g, new Map([[h[0], begin], [g.dealer[0], begin + 110], [h[1], begin + 220], [g.dealer[1], begin + 330]]));
  openAt = performance.now() + 420;
  ask(hint() || g.reshuffled ? tip ||  'A fresh shoe.' : g.back ? 'This one you had wrong.' : '');
  void mine;
}
// Once, after a dozen hands: an iPhone forgets what a page in Safari keeps.

function hint() {
  tip = '';
  if (m.n < 12 || m.told || navigator.standalone || !/iPhone|iPad/.test(navigator.userAgent)) return false;
  m.told = true; save(); tip = 'Share, then Add to Home Screen, or the iPhone may forget what you know.'; return true;
}
function ask(more = '') {
  const h = G.hand(g).cards, line = holds(h, g.up, G.can(g).P);
  say(line, more, 'asks');
  speak(`${more} You hold ${describe(h)}, against ${said(g.dealer[0])}. ${line}.`);
}
const SLEEP = { D: 'You can double only on two cards.', R: 'You can surrender only on your first two cards.', P: 'You can split only two cards of the same worth.' };
async function choose(a) {
  if (document.body.dataset.view !== 'table' || !g) return;
  if (g.over || performance.now() < openAt) return; // a second tap of the same thumb must not answer a hand he has not seen
  if ('DPR'.includes(a) && !G.can(g)[a]) { const t = a === 'P' && g.hands.length === 4 ? 'Four hands are the most at these tables.' : SLEEP[a]; say(holds(G.hand(g).cards, g.up, G.can(g).P), t, 'asks'); speak(t); return; }
  const mine = ++turn, was = G.hand(g).cards.slice(), up = g.up, can = G.can(g); g.last = can;
  const r = G.play(g, m, a), [row] = r.key.split(':'), v = G.total(was).v;
  save();
  if (g.over) overAt = performance.now();
  const reason = why(r.key, odds, row[0] === 'h' ? v : undefined);
  if (g.over) overAt = performance.now();
  if (!r.ok) {
    fields(r.act);
    wrong(verdict(false, r.act), reason, RULE[row], price(was, up, can, a, odds), /^h1[2-7]/.test(row) ? v : 0);
    return;
  }
  fields(a); bets();
  const now = !g.over && g.hands.length === 1 ? `Now ${holds(G.hand(g).cards, up, false).split(' against')[0].toLowerCase()}.` : '';
  say(verdict(true, r.act), reason, 'right', now.length + reason.length < 128 ? now : '');
  speak(`${verdict(true, r.act)} ${reason}`);
  // the cards that came, one after the other
  const when = new Map(); let t = 0;
  for (const x of r.steps) { if (x.card) { when.set(x.card, t || 1); t += x.t === 'dealer' ? 330 : 190; } if (x.t === 'hole') t += 260; }
  cards.show(g, when);
  if (!g.over) { openAt = performance.now() + t + 260; await wait(420); if (mine === turn) { fields(); } return; }
  standingSoon(mine, t);
}
async function standingSoon(mine, t) {
  await wait(t + 240);
  if (mine !== turn) return;
  const end = G.result(g);
  s.words('line', end); speak(end); standing();
}
// The red card: laid over the answers, read, and put back into the shoe with the hand it belongs to.
function wrong(head, reason, rule, cost, hard) {
  const p = place(s.view.split('-')[0]).red, e = el('div', 'red', el('div', 'red-in', el('b', '', head), el('p', '', reason), hard ? spread(hard) : '', cost ? el('p', 'cost', cost) : '', el('p', 'rule', rule), el('p', 'on', 'Tap for the next hand')));
  e.style.setProperty('--w', p.w); e.style.setProperty('--h', p.h); e.dataset.on = s.view.split('-')[0];
  // a phone on its side shows the table small: the red card keeps the size its words need
  const wide = table.clientWidth, small = p.w * s.k < 330 && wide > 420, half = 180 / s.k, left = -s.on(0, 0)[0] / s.k;
  if (small) e.dataset.small = '1';
  const px = small ? Math.min(p.x, left + wide / s.k - half) : p.x, py = small ? (innerHeight / 2 - s.on(0, 0)[1]) / s.k : p.y;
  const gone = s.add(e, px, py);
  e.animate([{ transform: `translateY(${p.h * s.k}px) rotate(5deg)`, opacity: 0 }, { transform: `rotate(${p.turn}deg)`, opacity: 1 }], { duration: calm.matches ? 1 : 240, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'both' });
  red = { e, gone, p, words: [head, reason, rule, cost, hard] };
  s.words('say', null);
  speak(`${head} ${reason} ${cost} ${rule}`);
}
function sendBack() {
  const { e, gone, p } = red, to = place(s.view.split('-')[0]).shoe, k = s.k;
  e.animate([{ transform: `rotate(${p.turn}deg)` }, { transform: `translate(${(to.x - p.x) * k}px,${(to.y - p.y) * k}px) rotate(24deg) scale(.3)`, opacity: 1, offset: .9 }, { transform: `translate(${(to.x - p.x) * k}px,${(to.y - p.y) * k}px) rotate(24deg) scale(.26)`, opacity: 0 }], { duration: calm.matches ? 1 : 420, easing: 'cubic-bezier(.4,0,.3,1)', fill: 'both' }).finished.then(gone, gone);
}
const go = () => { if (!g?.over || performance.now() - overAt < (red ? 650 : 380)) return false; next(); return true; };

for (const [a, name] of Object.entries(FIELD)) s.tap(name, () => choose(a));
s.tap('chart', () => { location.hash = '#card'; });
s.tap('cuts', () => { if (g?.over && performance.now() - overAt < 650) return; views.look(G.waiting(m)[0]?.replace(':n', '')); location.hash = '#card'; });
s.tap('stack', () => { if (g?.over) return; const t = `${m.run} right in a row${m.best > m.run ? `, ${m.best} at best` : ''}. One mistake, and the chips are gone.`; say(holds(G.hand(g).cards, g.up, G.can(g).P), t, 'asks'); speak(t); });
table.addEventListener('click', (e) => {
  const [x, y] = s.at(e), p = place(s.view.split('-')[0]);
  if (['chart', 'cuts'].includes(s.hit(x, y))) return;
  if (g?.over) { go(); return; }
  if (y > p.insurance[0] && y < p.insurance[1] && !s.hit(x, y) && x > p.insurance[2] && x < p.insurance[3]) { say('Insurance? No.', INSURANCE.replace('Never. ', ''), 'right'); speak(INSURANCE); }
});
addEventListener('keydown', (e) => {
  if (document.body.dataset.view !== 'table' || e.metaKey || e.ctrlKey || e.altKey || e.repeat) return;
  const a = { h: 'H', s: 'S', d: 'D', p: 'P', r: 'R' }[e.key.toLowerCase()];
  if (g?.over && (a || e.key === ' ' || (e.key === 'Enter' && !e.target.closest('.piece[data-name=chart]')))) { e.preventDefault(); go(); } else if (a) choose(a);
});
const redraw = () => { cards.again(g); standing(); };
table.addEventListener('view', () => { redraw(); fields(g.wrong?.act); bets(); if (red) { const was = red.words; red.gone(); wrong(...was); } });
addEventListener('resize', () => requestAnimationFrame(redraw));
document.addEventListener('visibilitychange', () => { if (!document.hidden) today(); });

const views = openView({ table, scene: s, know: () => m, odds, drill: (key) => { if (red) { sendBack(); red = null; } next(key); } });
next(new URLSearchParams(location.search).get('deal') || undefined);
document.documentElement.classList.add('there');
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').then(async () => {
  const ready = await navigator.serviceWorker.ready, list = await (await fetch('files.json')).json();
  setTimeout(() => ready.active?.postMessage(list), 4000); // so that it opens on the plane, too
}).catch(() => {});
window.thirdBase = { get g() { return g; }, get m() { return m; }, G, NAME }; // for the script that plays it
