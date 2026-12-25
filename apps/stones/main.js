import { scene, travel } from './scene.js';
import { throwStone, at, hand, STONES } from './throw.js';
import { place, VIEWS, HAND } from './world.js';
import { read, keep } from './best.js';
import { say, count } from './say.js';
import * as sound from './sound.js';

const $ = (q) => document.querySelector(q);
const steps = matchMedia('(prefers-reduced-motion: reduce)');
// it grows dark on this lake when it does where one stands, roughly: later in June than in December
const dusk = () => { const d = new Date(), day = (d - new Date(d.getFullYear(), 0, 0)) / 864e5, late = 1.7 * Math.cos((2 * Math.PI * (day - 172)) / 365), h = d.getHours() + d.getMinutes() / 60 - (day > 85 && day < 300 ? 1 : 0); return h > 17.9 + late || h < 6.2 - late; };
const night = () => (location.hash.includes('night') ? true : location.hash.includes('day') ? false : dusk());

const lake = await scene($('#lake'), 'img/lake', { night, hold: true });
const form = () => lake.view.split('-')[0];
const middle = (n) => lake.middle(n);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const two = (a, b) => { const p = document.createElement('span'); p.append(a); if (b) { const i = document.createElement('small'); i.textContent = b; p.append(i); } return p; };
const link = (text, go) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'link'; b.textContent = text; b.addEventListener('click', go); return b; };

// ---------------------------------------------------------------- the two lines in the sky
let best = read();
const line = (a, b) => { lake.words('line', two(a, b)); $('#said').textContent = [a, b].filter(Boolean).join(' '); };
const badge = () => lake.words('best', best.length ? link(`Best: ${best[0].n}`, openBest) : null);
line('Flick low and flat, and let it spin.');
badge();

// ---------------------------------------------------------------- the goosander: it swims, and it dives, above all when a stone comes near
const bird = { x: 0, y: 0, up: true, t: 0, next: 26000 + Math.random() * 20000 };
function rings(x, y, size, late = 0, big = 4, over = 2) { // a ring that opens: four prints, cut one after the other, as in a film made by hand
  const c = VIEWS[form()], far = (y - c.horizon) / ((form() === 'desk' ? 501 : 417) - c.horizon), k = Math.max(0.1, far) * size;
  let r;
  const show = (i, clear) => setTimeout(() => { const w = [k, k * Math.min(1.3, Math.max(0.35, far) ** 0.6)]; if (!r) r = lake.copy('ring', String(i), x, y, { size: w, over, clear }); else r.set(String(i), { size: w, clear }); }, late + [0, 0, 170, 470, 980][i]);
  for (let i = 1; i <= big; i += 1) show(i, 1);
  [0.8, 0.55, 0.3].forEach((clear, i) => setTimeout(() => r?.set(null, { clear }), late + 2100 + 420 * i)); // the row of rings is what one remembers of a throw
  setTimeout(() => r?.gone(), late + 3400);
}
function dive() {
  if (!bird.up) return;
  bird.up = false; const [x, y] = middle('bird');
  lake.set('bird', null); rings(x - 24, y + 14, 0.8, 0, 3);
  setTimeout(() => {
    lake.place('bird'); const [hx, hy] = middle('bird');
    bird.x = (Math.random() * 60 - 45) * (form() === 'desk' ? 2.4 : 1); bird.y = Math.random() * 10 - 6; bird.up = true; bird.next = 24000 + Math.random() * 26000; bird.t = performance.now();
    lake.set('bird', 'swims'); lake.place('bird', hx + bird.x, hy + bird.y); rings(hx + bird.x - 24, hy + bird.y + 14, 0.8, 0, 3);
  }, 3800 + Math.random() * 2600);
}
setInterval(() => {
  if (document.hidden || steps.matches || !bird.up || $('#lake').hidden) return;
  bird.x -= form() === 'desk' ? 0.55 : 0.28;
  lake.place('bird'); const [x, y] = middle('bird'); lake.place('bird', x + bird.x, y + bird.y);
  if (bird.x < (form() === 'desk' ? -230 : -86) || performance.now() - bird.t > bird.next) dive();
}, 240);
lake.el.addEventListener('view', () => { bird.x = 0; bird.y = 0; busy = false; Object.keys(STONES).forEach((n) => lake.set(n, 'lying')); lake.set('who', 'ready'); });

// ---------------------------------------------------------------- a throw
let busy = false, chosen = 'stone-1', thrown = 0;
async function fly(how, name) {
  busy = true; chosen = name; thrown += 1;
  const mine = thrown, t = throwStone({ ...how, stone: STONES[name], height: HAND });
  sound.wake(); lake.set('who', 'thrown'); lake.set(name, null); lake.words('line', null);
  const curl = (s) => (s > 12 ? ((s - 12) / 60) ** 2 * 7 * (t.end.why === 'tipped' ? 2.4 : 1) * (how.back ? -1 : 1) : 0); // a tired stone runs a bend
  const look = (s, h) => place(lake.view, s, h, curl(s));
  const p0 = look(0, HAND), stone = lake.copy(name, 'flying', p0.x, p0.y, { size: 0.8, over: 9 }), under = lake.copy(name, 'flying', p0.x, p0.water, { size: [0.5, -0.3], over: 2, clear: 0.3 });
  let number = null;
  let next = 0; const begun = performance.now();
  await new Promise((done) => {
    const step = (now) => {
      if (mine !== thrown || !lake.el.isConnected) return done();
      const sec = (now - begun) / 1000, q = at(t, sec), p = look(q.s, q.h), size = Math.max(0.34, 0.8 * (VIEWS[form()].near / p.z) ** 0.55); // larger than the eye would see it: one wants to follow it
      stone.set(null, { x: p.x, y: p.y, size, turn: Math.sin(sec * 23) * 3 + (t.end.why === 'tipped' && q.leg === t.legs.length - 1 ? 14 : 0) });
      under.set(null, { x: p.x, y: p.water + 2 * size, size: [size * 0.9, -size * 0.5], clear: 0.34 / (1 + q.h * 1.6) });
      while (next < t.skips.length && t.skips[next].t <= sec) {
        const k = t.skips[next], w = look(k.s, 0); next += 1;
        rings(w.x, w.y, 0.42 + 0.16 * Math.min(3, k.down), 0, k.down > 1.2 ? 4 : 3); sound.skip(next, k.s);
        const f = (VIEWS[form()].near / w.z) ** 0.4, big = form() === 'desk' ? 1.5 : 1, show = { size: Math.max(0.52, f) * big, over: 8 };
        const nx = w.x - 14 * f * big - 3, ny = w.y - 23 * f * big - 4; // behind the stone, which runs up and to the right
        const s = 0.42 * f * big, drop = lake.copy('splash', '1', w.x, w.y - 13 * s, { size: s, over: 5 }); setTimeout(() => drop.set('2'), 80); setTimeout(() => drop.gone(), 190);
        if (!number) number = lake.copy('count', '1', nx, ny, show); else number.set(String(Math.min(20, next)), { x: nx, y: ny, ...show });
        const [bx, by] = middle('bird'); if (bird.up && Math.hypot(w.x - bx, (w.y - by) * 2) < 60) dive();
      }
      if (q.over) return done();
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
  stone.gone(); under.gone();
  if (mine !== thrown) return;
  const e = look(t.end.s, 0), big = ['steep', 'tipped', 'nose'].includes(t.end.why), k = (VIEWS[form()].near / e.z);
  if (t.end.why !== 'shore') {
    sound.sink(t.end.s, big);
    if (big) { const f = Math.max(0.16, 1.25 * k ** 0.9), up = lake.copy('splash', '1', e.x, e.y - 14 * f, { size: f, over: 5 }); setTimeout(() => up.set('2'), 170); setTimeout(() => up.gone(), 430); }
    rings(e.x, e.y, big ? 1 : 0.6, big ? 120 : 0, big ? 4 : 3);
  }
  const first = !best.length, rank = keep(t, name); best = read();
  await wait(big ? 480 : 260); if (mine !== thrown) return;
  line(...say(t, rank, first)); badge();
  await wait(650); if (mine !== thrown) return;
  number?.gone(); lake.set('who', 'ready');
  lake.place(name); lake.set(name, 'lying'); busy = false; // there is always another one like it
  document.dispatchEvent(new CustomEvent('thrown', { detail: { n: t.skips.length, m: t.metres, why: t.end.why } }));
}

// ---------------------------------------------------------------- one thumb
let way = null, from = null;
const surface = $('#lake');
surface.addEventListener('pointerdown', (e) => {
  if (!e.isPrimary || e.target.closest('.link')) return;
  sound.wake();
  const [x, y] = lake.at(e), on = lake.hit(x, y);
  way = [{ x: e.clientX, y: e.clientY, t: e.timeStamp }]; from = /^stone/.test(on) ? on : null;
  if (from && !busy) { const [mx, my] = middle(from); from = { name: from, dx: mx - x, dy: my - y }; }
  surface.setPointerCapture?.(e.pointerId);
});
surface.addEventListener('pointermove', (e) => {
  if (!way || !e.isPrimary) return;
  for (const q of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) way.push({ x: q.clientX, y: q.clientY, t: q.timeStamp });
  if (from?.name && !busy) { const [x, y] = lake.at(e); lake.place(from.name, x + from.dx, y + from.dy, { over: 9, size: 1.04 }); } // it lies in the hand
});
const let_go = (e) => {
  if (!way || !e.isPrimary) return;
  const w = way, f = from; way = null; from = null;
  if (e.type === 'pointerup') w.push({ x: e.clientX, y: e.clientY, t: e.timeStamp });
  const how = hand(w);
  if (busy) return;
  if (!how) { if (f?.name) { lake.place(f.name); tell(f.name); } return; }
  fly(how, f?.name || chosen);
};
surface.addEventListener('pointerup', let_go); surface.addEventListener('pointercancel', let_go);
const ABOUT = { 'stone-1': ['Serpentine, flat and light.', 'It skips even when you are lazy.'], 'stone-2': ['Radiolarite, hard and even.', 'It forgives nothing and never breaks.'], 'stone-3': ['Granite, heavy.', 'It wants a strong arm, then it runs far.'] };
const tell = (name) => { chosen = name; line(...ABOUT[name]); };
for (const name of Object.keys(STONES)) lake.tap(name, (e) => { // by keyboard or by voice: a middling throw, never twice the same
  if (e.detail !== 0 || busy) return;
  fly({ speed: 11 + Math.random() * 6, angle: Math.random() * 7, spin: 7 + Math.random() * 4 }, name);
});
setTimeout(() => { if (!thrown) lake.stir(); }, 1400);

// ---------------------------------------------------------------- the best throws: the lake from above, every throw where it touched the water
let above, marks = [];
const LANE = { // where the drawing keeps room for the rows: from the shore out on to the water
  phone: { at: (i, m) => [106 + 36.5 * i, 640 - 9.2 * m], m: 9.2, wide: 36, most: 52, stone: [0, 13], number: [0, -26], size: 0.62 },
  desk: { at: (i, m) => [200 + 22 * m, 240 + 60 * i], m: 22, wide: 58, most: 54, stone: [-26, 0], number: [40, 0], size: 1 },
};
async function openBest() {
  if (busy) return;
  const first = !above;
  $('#best').hidden = false;
  if (first) { above = await scene($('#best'), 'img/best', { night: () => false }); above.el.addEventListener('view', draw); }
  $('#best').hidden = true;
  if (history.state?.v !== 'best') history.pushState({ v: 'best' }, '');
  const b = lake.el.querySelector('.words .link')?.getBoundingClientRect(), [x, y] = b ? lake.at({ clientX: b.left + b.width / 2, clientY: b.top }) : [195, 160];
  best = read(); await travel(lake, above, x, y); draw(); document.title = 'Best throws';
}
async function back() { if ($('#best').hidden) return; const [x, y] = VIEWS[form()].hand; await travel(above, lake, x, y - 60, true); document.title = 'Stones'; }
addEventListener('popstate', back);
const day = (w) => new Date(w).toLocaleDateString('en-US', { day: 'numeric', month: 'long' });
function draw() {
  marks.forEach((m) => (typeof m === 'function' ? m() : m.gone())); marks = [];
  const f = above.view.split('-')[0], g = LANE[f], desk = f === 'desk';
  const home = link('Back to the lake', () => history.back());
  const told = (a, b) => { const p = two(a, b), q = document.createElement('span'); q.className = 'row'; q.append(home); p.append(q); above.words('line', p); };
  told(best.length > 1 ? 'Each one as it ran, from the shore out.' : 'As it ran, from the shore out.');
  best.forEach((t, i) => {
    const run = Math.min(g.most, t.m), end = g.at(i, run);
    t.at.forEach((s, j) => {
      if (s > g.most) return;
      const gap = Math.min(s - (t.at[j - 1] ?? 0), (t.at[j + 1] ?? s + 9) - s), [x, y] = g.at(i, s);
      marks.push(above.copy('ring', gap > 3.6 ? '4' : gap > 2.2 ? '3' : gap > 1.1 ? '2' : '1', x, y, { size: gap > 0.8 ? 0.92 : 0.7, over: 2 }));
    });
    marks.push(above.copy('count', String(Math.min(20, t.n)), end[0] + g.number[0], end[1] + g.number[1], { size: g.size }));
    const b = document.createElement('button'), img = new Image(), long = run * g.m + 70, [x, y] = g.at(i, run / 2);
    b.type = 'button'; b.className = 'throw'; b.setAttribute('aria-label', `${count(t.n)}, ${Math.round(t.m)} metres, with ${STONES[t.stone].name}, ${day(t.when)}`);
    Object.assign(b.style, desk ? { width: `${long * above.k}px`, height: `${g.wide * above.k}px` } : { height: `${long * above.k}px`, width: `${g.wide * above.k}px` });
    b.addEventListener('click', () => told(`${count(t.n)}, ${Math.round(t.m)} metres`, `with ${STONES[t.stone].name}, ${day(t.when)}`));
    marks.push(above.add(b, x, y));
    img.src = `img/lake/${f}-${t.stone}.lying.webp`; img.alt = ''; img.style.cssText = `width:${(desk ? 40 : 25) * above.k}px;height:auto;z-index:6`;
    const [sx, sy] = g.at(i, 0); marks.push(above.add(img, sx + g.stone[0], sy + g.stone[1]));
  });
}

if ('serviceWorker' in navigator && location.protocol === 'https:') {
  const had = navigator.serviceWorker.controller;
  navigator.serviceWorker.register('./sw.js').then((r) => document.addEventListener('visibilitychange', () => { if (!document.hidden) r.update().catch(() => {}); })).catch(() => {});
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!had) return; const go = () => (busy || way || !$('#best').hidden ? setTimeout(go, 800) : location.reload()); go(); });
}
document.body.dataset.ready = '1';
