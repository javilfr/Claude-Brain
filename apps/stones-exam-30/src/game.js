import { throwStone, readThumb, at } from './physics.js';
import { LAKE, STONES, stoneOf, sizeOf, placeAt, hourOf, seasonOf, plate } from './lake.js';
import { WATER, lines, swell, glitter, rings, burst, spray } from './water.js';
import { drawStone } from './figure.js';
import { openStore } from './store.js';
import * as sound from './sound.js';
import { openMap } from './map.js';
import { moonPhase, drawMoon } from './moon.js';

const $ = (id) => document.getElementById(id);
const canvas = $('lake'), g = canvas.getContext('2d', { alpha: false });
const ask = new URLSearchParams(location.search);
let box; try { box = window.localStorage; } catch { box = { getItem: () => null, setItem() { throw new Error('closed'); } }; }
export const store = openStore(box);

// The scene is 844 points high on every screen; only how much of the lake one sees changes.
const TALL = 844, FAR = 400, LIFT = 95, STRIP = 100;
let FLY = 584, near = LAKE.near, desk = false;
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let W = 390, u = 1, dpr = 1, cx = 164, cam = 0, home = 0, beachX = 0, hour = 'day', season = 'summer', art = null, tiles = null, inset = 0;

const scale = (y) => LAKE.bank.scale + ((y - FAR) * (near - LAKE.bank.scale)) / (FLY - FAR);
const X = (m, s) => cx + (m - cam) * s;
const view = { far: FAR, bottom: TALL, still: [556, 600], scale, x: X, left: (y) => cam - cx / scale(y), right: (y) => cam + (W - cx) / scale(y) };

// ---- the plates --------------------------------------------------------------------------------------------------------
const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
const foreground = (h, n) => load(`art/${plate('front', h, n)}.webp`).catch(() => null); // only a wide screen has room for it, and it opens without it too
async function takeOut(h, n) {
  const [front, bank, back, beach, lilies, lilies2, ...st] = await Promise.all([desk ? foreground(h, n) : null, ...['bank', 'back', 'beach', 'lilies', 'lilies2'].map((p) => load(`art/${plate(p, h, n)}.webp`)), ...STONES.map((s) => load(`art/stone-${s.id}-${h}.webp`))]);
  return { h, n, front, bank, back, beach, lilies, lilies2, stones: Object.fromEntries(STONES.map((s, i) => [s.id, st[i]])) };
}
const sheet = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
// The long plate is cut to pieces of this very screen's size once, and its mirror image is tinted once: a frame then only lays them down.
function cut() {
  const k = Math.min(u * dpr, 3), B = LAKE.bank, w = (B.to - B.from) * B.scale, h = B.above + B.below, step = 512, ink = WATER[hour];
  const kx = art.bank.naturalWidth / w; tiles = [];
  for (let x = 0; x < w; x += step) {
    const c = sheet(step * k, h * k), q = c.getContext('2d'); q.drawImage(art.bank, x * kx, 0, step * kx, h * kx, 0, 0, c.width, c.height);
    const m = sheet(step * k, B.above * k), e = m.getContext('2d'); e.translate(0, m.height); e.scale(1, -1); e.drawImage(c, 0, 0);
    e.setTransform(1, 0, 0, 1, 0, 0); e.globalCompositeOperation = 'source-atop'; e.globalAlpha = ink.fade; e.fillStyle = ink.tint; e.fillRect(0, 0, m.width, m.height);
    e.globalAlpha = 1; e.globalCompositeOperation = 'destination-in'; const f = e.createLinearGradient(0, 0, 0, m.height); f.addColorStop(0, 'rgba(0,0,0,.95)'); f.addColorStop(0.35, 'rgba(0,0,0,.62)'); f.addColorStop(0.8, 'rgba(0,0,0,0)'); e.fillStyle = f; e.fillRect(0, 0, m.width, m.height);
    tiles.push({ x, c, m });
  }
  const one = (img, w1, h1) => { const c = sheet(w1 * k, h1 * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); return c; };
  tiles.back = one(art.back, LAKE.back.width, LAKE.back.height); tiles.beach = one(art.beach, LAKE.beach.width, LAKE.beach.height); tiles.lilies = one(art.lilies, 420, 130); tiles.lilies2 = one(art.lilies2, 420, 130); if (art.front) tiles.front = one(art.front, 640, 360);
  // the mountains lie in the water too, paler and only in outline
  const b = LAKE.back, m = sheet(b.width * k, 150 * k), e = m.getContext('2d'); e.translate(0, m.height); e.scale(1, -1); e.drawImage(tiles.back, 0, 235 * k, b.width * k, 150 * k, 0, 0, m.width, m.height);
  e.setTransform(1, 0, 0, 1, 0, 0); e.globalCompositeOperation = 'source-atop'; e.globalAlpha = 0.55; e.fillStyle = ink.tint; e.fillRect(0, 0, m.width, m.height); e.globalAlpha = 1; e.globalCompositeOperation = 'destination-in'; const f = e.createLinearGradient(0, 0, 0, m.height); f.addColorStop(0, 'rgba(0,0,0,.9)'); f.addColorStop(1, 'rgba(0,0,0,0)'); e.fillStyle = f; e.fillRect(0, 0, m.width, m.height); tiles.deep = m;
}

function fit() {
  const w = innerWidth, h = innerHeight; dpr = Math.min(3, devicePixelRatio || 1); u = h / TALL; W = w / u;
  canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
  document.documentElement.style.setProperty('--u', u);
  desk = W > 900; document.body.classList.toggle('desk', desk); FLY = desk ? 552 : 584; near = desk ? LAKE.wide : LAKE.near;
  cx = W * (desk ? 0.36 : 0.42); home = (cx - (desk ? Math.min(370, W * 0.28) : 62)) / near; if (mode === 'rest') cam = home;
  beachX = Math.min(0, W / 2 - 330); inset = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--top')) || 0;
  layOut(false);
  if (art) { cut(); face(); if (desk && !art.front) { const a = art; foreground(a.h, a.n).then((i) => { if (i && art === a) { a.front = i; cut(); } }); } }
}

// Where the five lie: over the whole width, and closer together only when "Best throws" needs its place on the sand.
let crowded = null, slots = [];
function layOut(glide) {
  crowded = store.best.length > 0; const at = desk ? [[88, 742], [184, 766], [282, 716], [382, 764], [472, 716]] : crowded ? [[W * 0.145, 710], [W * 0.365, 694], [W * 0.585, 710], [W * 0.29, 776], [W * 0.66, 780]] : [[W * 0.16, 712], [W * 0.5, 694], [W * 0.84, 710], [W * 0.31, 778], [W * 0.69, 780]];
  slots = at.map(([x, y], i) => { const o = slots[i]; return { ...o, x, y, from: glide && o ? { x: o.x, y: o.y, t: clock } : o?.from }; });
}

// ---- the beach and the throw ---------------------------------------------------------------------------------------------
let lying = ['slate', 'sandstone', 'tile', 'granite', 'serpentine'], next = 5;
let mode = 'loading', held = null, run = null, wakeRings = [], sprays = [], fish = { next: 5 }, swallow = null, message = '', clock = 0, lastT = 0, showing = null, back0 = null;

const met = (r, l) => `Down at ${Math.round(r.entry)}°, ${l.spin.toFixed(0)} turns a second`;
const TOLD = {
  steep: (r) => `Down at ${Math.round(r.entry)}°, too steep to skip.`,
  slow: () => 'Too slow for the water to carry it.',
  round: () => 'Too round to lie on the water.',
  tipped: (r, l) => `${met(r, l)}, until it tipped.`,
  spent: (r, l) => (r.skips > 0 ? `${met(r, l)}, then too slow.` : 'Too slow for the water to carry it.'),
};

function begin(launch, stoneId, from, replay = null) {
  const stone = stoneOf(stoneId), r = throwStone(launch, stone);
  run = { r, launch, stone, from, start: clock, hit: 0, replay, done: false, trail: 0 };
  mode = 'flight'; wakeRings = []; count(0, ''); say(''); $('toBest').hidden = true; $('sound').hidden = true; document.body.classList.remove('landed');
}
function settle() {
  const { r, launch, stone, replay } = run; run.done = true; run.end = clock;
  let place = 0; const before = store.longest;
  if (!replay) {
    const t = { stone: stone.id, launch: { speed: launch.speed, angle: launch.angle, spin: launch.spin }, skips: r.skips, distance: Math.round(r.distance * 10) / 10, when: Date.now(), end: r.end };
    place = store.add(t); run.kept = place ? t : null;
    if (store.thrown === 1 && navigator.storage?.persist) navigator.storage.persist().catch(() => {});
  }
  const where = `${r.distance.toFixed(1)} m, ${placeAt(r.distance)}`;
  count(r.skips, place === 1 && store.best.length > 1 ? `${where}. Your best throw.` : before && r.distance > before && place ? `${where}. Your longest.` : `${where}.`);
  say(TOLD[r.end](r, launch)); if (crowded !== store.best.length > 0) layOut(true); run.hold = r.skips ? 3 : 2.4; run.shift = shoreShift(); run.gone = run.shift < -200; // long enough to read the sentence; a touch goes on at once
  document.body.classList.add('landed'); $('toBest').hidden = !!replay || !store.best.length;
}
const shoreShift = () => -(cam - home) * 41;
function homeward(fast) { mode = 'back'; back0 = { cam, t: clock, len: calm.matches ? 0.01 : fast ? 0.45 : Math.min(2.4, 0.7 + (cam - home) * 0.045) }; }
function rest(glide) { // glide: a stone was picked up before the lake had passed back, it does so under the hand
  document.body.classList.remove('landed');
  if (run?.replay) { run = null; mode = 'rest'; face(); openBest(); return; }
  if (run) { lying[run.slot] = STONES[next % STONES.length].id; let guard = 0; while (lying.indexOf(lying[run.slot]) !== run.slot && guard++ < 9) { next += 1; lying[run.slot] = STONES[next % STONES.length].id; } next += 1; slots[run.slot].in = clock; }
  run = null; mode = 'rest'; if (!glide) cam = home; lift = glide ? dy : 0; dy = lift; wakeRings = []; face();
}

// ---- words ------------------------------------------------------------------------------------------------------------------
const INKS = { morning: '#3c3136', day: '#16303f', evening: '#2e1a36', night: '#e6eefa' };
function engrave(n) { // the figures are cut like the rest of the plate: an outline, and level lines that thicken to the lower right
  const c = $('number'), title = typeof n !== 'number', big = desk ? 1.3 : 1, k = dpr * u * big, q = c.getContext('2d'), size = title ? 55 : 112, rows = title ? n.split(' ') : [String(n)], step = 48, font = `400 ${size}px "Old Standard TT", "Times New Roman", serif`;
  q.font = font; const w = Math.max(...rows.map((s) => q.measureText(s).width)) + 8, h = title ? 106 : 92, base = title ? 41 : 84, all = (f) => rows.forEach((s, i) => q[f](s, 1, base + i * step));
  c.width = Math.ceil(w * k); c.height = Math.ceil(h * k); c.style.width = `${w * u * big}px`; c.style.height = `${h * u * big}px`;
  q.setTransform(k, 0, 0, k, 0, 0); q.font = font; q.textBaseline = 'alphabetic'; q.fillStyle = INKS[hour];
  all('fillText'); q.save(); q.globalCompositeOperation = 'source-atop'; const back = hour === 'evening' ? '#e8a893' : hour === 'night' ? '#6f93c4' : hour === 'day' ? '#a5d4e4' : '#e9dcb9'; q.fillStyle = back;
  for (let i = 0; i < rows.length; i++) for (let y = title ? 4 : 9, y0 = y, e = title ? 44 : 90; y < e; y += 3.1) { const t = 1 - (y - y0) / e, Y = y + i * step; q.beginPath(); q.moveTo(0, Y); q.quadraticCurveTo(w * 0.4, Y - 0.5, w, Y + 0.2); q.lineTo(w, Y + 0.2 + 1.5 * t); q.quadraticCurveTo(w * 0.4, Y + 1.4 * t, 0, Y + 1.1 * t); q.fill(); }
  q.restore(); q.lineWidth = title ? 1.1 : 1.5; q.strokeStyle = INKS[hour]; q.lineJoin = 'round'; all('strokeText');
}
let shown = null;
function count(n, under) { if (shown !== n + hour + u + dpr) { engrave(n); shown = n + hour + u + dpr; } const title = typeof n !== 'number', unit = title ? '' : n === 1 ? 'skip' : 'skips'; $('unit').textContent = unit; $('count').classList.toggle('title', title); $('count').querySelector('.said').textContent = title ? n : `${n} ${unit}`; $('under').textContent = under; }
function say(t) { if (t !== message) { message = t; $('line').textContent = t; } }
function face() {
  document.body.dataset.hour = hour; const b = store.best[0];
  if (b) count(b.skips, `Your best, ${b.distance.toFixed(1)} m, ${placeAt(b.distance)}.`); else count('Skipping Stones', 'One stone once made 88\u00a0skips:\nKurt Steiner, Pennsylvania, 2013.');
  say(store.best.length ? '' : 'Pick up a stone and flick it to the right.');
  $('toBest').hidden = !store.best.length; $('sound').hidden = false; $('sound').textContent = store.quiet ? 'Sound off' : 'Sound on'; $('sound').setAttribute('aria-pressed', String(!store.quiet));
}

// ---- the thumb ----------------------------------------------------------------------------------------------------------------
const near2 = (s, p) => Math.hypot(s.x - p.x, s.y + dy - p.y);
const spot = (e) => ({ x: e.clientX / u, y: e.clientY / u, t: e.timeStamp || performance.now() });
canvas.addEventListener('pointerdown', (e) => {
  if (mode === 'loading' || held) return; if (!store.quiet) sound.wake();
  const p = spot(e);
  if (mode === 'flight') { if (!run.done) return; if (run.replay || !slots.some((s, i) => i !== run.slot && near2(s, p) < 60)) { homeward(true); return; } p.y -= dy; rest(true); }
  if (mode === 'back') { if (p.y < 610) return; p.y -= dy; const at = cam; rest(true); if (mode !== 'rest') return; cam = at; }
  let best = -1, d0 = 74; slots.forEach((s, i) => { const d = Math.hypot(s.x - p.x, (s.y - p.y) * 1.15); if (d < d0) { d0 = d; best = i; } }); if (best < 0) return;
  held = { id: e.pointerId, slot: best, pts: [p], x: slots[best].x, y: slots[best].y, px: p.x, py: p.y }; try { canvas.setPointerCapture(e.pointerId); } catch { /* a finger already gone */ }
  const s = stoneOf(lying[best]); say(`${s.name}, ${s.mass} g, ${s.note}.`); $('toBest').hidden = true; navigator.vibrate?.(6);
});
canvas.addEventListener('pointermove', (e) => { if (!held || e.pointerId !== held.id) return; const all = e.getCoalescedEvents?.() || []; for (const q of all.length ? all : [e]) held.pts.push(spot(q)); if (held.pts.length > 90) held.pts.splice(0, 30); const p = spot(e); held.px = p.x; held.py = p.y; });
const letGo = (e) => {
  if (!held || e.pointerId !== held.id) return; const h = held; held = null; if (e.type === 'pointerup') h.pts.push(spot(e));
  const px = h.pts.map((p) => ({ x: p.x * u, y: p.y * u, t: p.t })), l = e.type === 'pointerup' ? readThumb(px, innerWidth) : null;
  if (!l || l.way < 0) { slots[h.slot].from = { x: h.x, y: h.y, t: clock }; if (!store.quiet) sound.clack(); face(); if (l) say('To the right, along the shore.'); return; }
  begin(l, lying[h.slot], { x: h.x, y: h.y }); run.slot = h.slot;
};
canvas.addEventListener('pointerup', letGo); canvas.addEventListener('pointercancel', letGo);
$('sound').onclick = () => { store.quiet = !store.quiet; if (!store.quiet) { sound.wake(); setTimeout(() => sound.skip(9), 60); } face(); };
const map = openMap({ store, art: () => ({ hour, season }), close: () => { $('map').hidden = true; $('game').inert = false; face(); lastT = 0; }, replay: (t) => { $('map').hidden = true; $('game').inert = false; lastT = 0; showing = t; begin(t.launch, t.stone, { x: 60, y: 640 }, t); } });
function openBest() { $('game').inert = true; $('map').hidden = false; map.show(showing); showing = null; }
$('toBest').onclick = () => { if (mode === 'flight' || mode === 'back') { if (run.replay || !run.done) return; rest(); } if (mode === 'rest') { showing = null; openBest(); } };

// ---- one frame --------------------------------------------------------------------------------------------------------------------
const height = (y) => { const h = y * LIFT; return h < 90 ? h : 90 + 260 * (1 - Math.exp(-(h - 90) / 260)); };
const sizeInFlight = (stone) => sizeOf(stone).w * 0.48;
function flying(x, y, p, stone, t, grow = 1) { // the stone that lay on the beach: nearly level, its leading edge a little raised, its mark drawn out by the spin
  const a = sizeInFlight(stone) * grow, tipped = p.tilt > 0.9;
  drawStone(g, stone, x, y - a * 0.2, a, { tilt: (tipped ? p.tilt : Math.min(0.2, p.tilt * 0.4)) + Math.sin(t * 24) * Math.min(1, p.wobble) * 0.16, phase: t * Math.min(p.spin, 7) * 0.42, blur: Math.min(1, p.spin / 8), hour });
}
function mirrorStrips(img, x, top, w, h, t, amp) { // the still mirror, taken apart by the water row by row
  const k = img.height / h; let y = 0; while (y < h) { const s = 1.9 + y * 0.03, dx = Math.sin(y * 0.33 + t * 1.15) * (0.25 + y * amp) + Math.sin(y * 0.11 - t * 0.7) * y * amp * 0.8; g.drawImage(img, 0, y * k, img.width, Math.min(s, h - y) * k + 0.5, x + dx, top + y * 0.86, w, s * 0.86 + 0.35); y += s; }
}
const LILIES = [[17, 440, 0.5, 0], [33, 448, 0.56, 1], [52, 436, 0.5, 0], [66, 444, 0.55, 1]]; // two beds, in the shallows of the far side, clear of the throw
let dy = 0, dyShown = null, lift = 0;
function draw(t) {
  const ink = WATER[hour], B = LAKE.bank; g.setTransform(u * dpr, 0, 0, u * dpr, 0, 0);
  // sky and mountains hardly move; the bank passes
  const bx = -(LAKE.back.width - W > 0 ? Math.min(LAKE.back.width - W, 120 + (cam - home) * 2.1) : 0); g.drawImage(tiles.back, bx, FAR - LAKE.back.height + 2, Math.max(LAKE.back.width, W), LAKE.back.height);
  if (FAR - LAKE.back.height + 2 > 0) { g.fillStyle = hourSky; g.fillRect(0, 0, W, FAR - LAKE.back.height + 3); }
  const moonAt = { x: W * (W > 900 ? 0.72 : 0.8), y: 104 }; if (hour === 'night') drawMoon(g, moonAt.x, moonAt.y, 19, moon);
  if (swallow) bird(t);
  const w = g.createLinearGradient(0, FAR, 0, 800); w.addColorStop(0, ink.top); w.addColorStop(0.36, ink.mid); w.addColorStop(1, ink.low); g.fillStyle = w; g.fillRect(0, FAR - 1, W, TALL);
  mirrorStrips(tiles.deep, bx, FAR + 34, Math.max(LAKE.back.width, W), 150, t, 0.012);
  const left = X(B.from, B.scale);
  for (const q of tiles) { const x = left + q.x; if (x > W + 30 || x + 512 < -30) continue; mirrorStrips(q.m, x, FAR, 512, B.above, t, 0.014); }
  swell(g, view, t, ink);
  if (hour === 'night') glitter(g, [{ x: moonAt.x, y0: FAR + 40, y1: desk ? 700 : 620, w: 13, k: 0.4 + 0.6 * moon.lit }], t, `rgba(${ink.lit},.7)`);
  if (hour === 'evening') glitter(g, [{ x: bx + LAKE.sun[0], y0: FAR + 6, y1: desk ? 500 : 552, w: 15 }], t, 'rgba(255,236,170,.8)');
  if (hour === 'night' || hour === 'evening') glitter(g, LAKE.lights.map(([m, h, r]) => ({ x: X(m, B.scale), y0: FAR + 7, y1: FAR + 24 + h * 1.35, w: r * 0.17 })).filter((q) => q.x > -30 && q.x < W + 30), t, hour === 'night' ? 'rgba(255,206,104,.85)' : 'rgba(255,214,130,.6)'); // lamp and windows
  lines(g, view, t, ink);
  g.drawImage(tiles[0].c, -9999, 0); for (const q of tiles) { const x = left + q.x; if (x > W || x + 512 < 0) continue; g.drawImage(q.c, x, FAR - B.above, 512.4, B.above + B.below); }
  for (const [m, y, k, two] of LILIES) { const x = X(m, scale(y + 60)); if (x < W && x + 420 * k > 0) g.drawImage(two ? tiles.lilies2 : tiles.lilies, x, y + Math.sin(t * 0.8 + m) * 0.6, 420 * k, 130 * k); }
  if (store.longest > 3) buoy(X(store.longest, scale(FLY - 26)), FLY - 26, t);
  if (fish.x !== undefined) rings(g, X(fish.x, scale(fish.y)), fish.y, scale(fish.y) * 0.7, t - fish.t, 0.25, ink);
  // the throw
  if (desk && run) touches(ink);
  for (const q of wakeRings) rings(g, X(q.x, near), FLY, 46, t - q.t, q.f, ink, q.base);
  if (run) throwNow(t, ink);
  for (const q of sprays) spray(g, q.b, X(q.x, near), FLY, 40, t - q.t, ink); sprays = sprays.filter((q) => t - q.t < 1.1);
  // your own shore. When the stone has gone under, it comes up again from below: the next stones, and the way to the best throws, under the thumb
  let shift = mode === 'rest' ? 0 : shoreShift(), strip = desk ? 0 : STRIP; dy = mode === 'rest' ? lift : 0;
  if (run?.done && (run.gone || !desk)) { const q = Math.min(1, (t - run.end) / 0.55), e = 1 - (1 - q) ** 3; shift = run.gone ? 0 : run.shift * (1 - e); dy = run.gone ? 270 + (strip - 270) * e : strip * e; if (mode === 'back') { const b = Math.min(1, (t - back0.t) / back0.len); dy *= 1 - b * b * (3 - 2 * b); } }
  if (dyShown !== dy) { document.documentElement.style.setProperty('--dy', dyShown = dy); }
  if (tiles.front) { const x = W - 560 + shift * 0.8; if (x > -640) g.drawImage(tiles.front, x, TALL - 338 + dy, 640, 360); }
  const px = beachX + shift; if (px + LAKE.beach.width > 0) { g.drawImage(tiles.beach, px, TALL - LAKE.beach.height + dy, LAKE.beach.width, LAKE.beach.height); slots.forEach((s, i) => { if (held?.slot === i || (run && !run.replay && run.slot === i)) return; put(i, s, shift, t); }); }
  if (held) { held.x += (held.px - held.x) * 0.55; held.y += (held.py - 34 - held.y) * 0.55; stoneTop(lying[held.slot], held.x, held.y, 1.12); }
}
const onWater = { morning: '#2c2a33', day: '#f4fff2', evening: '#fff3d9', night: '#e6eefa' };
function touches(ink) { // on a wide screen every touch has its distance written under it, as long as there is room
  const size = Math.max(17, 17 / u); g.font = `400 ${size}px "Old Standard TT", serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = onWater[hour]; let last = -99;
  for (let i = 0; i < run.hit; i++) { const m = run.r.hits[i].x, x = X(m, near); if (x - last < size * 2.5 || x > W + 40 || (run.done && X(run.r.distance, near) - x < 76)) continue; last = x; g.fillText(last < 0 || i ? m.toFixed(1) : `${m.toFixed(1)} m`, x, FLY + 27); }
}
const stoneTop = (id, x, y, k0 = 1) => { const k = desk ? k0 * 1.12 : k0; g.drawImage(art.stones[id], x - 50 * k, y - 40 * k, 104 * k, 84 * k); };
function put(i, s, shift, t) {
  let { x, y } = s, k = 1; if (s.from) { const q = Math.min(1, (t - s.from.t) / 0.22), e = 1 - (1 - q) ** 3; x = s.from.x + (x - s.from.x) * e; y = s.from.y + (y - s.from.y) * e; if (q >= 1) s.from = null; }
  if (s.in !== undefined) { const q = Math.min(1, (t - s.in) / 0.35); g.globalAlpha = q; k = 1 + (1 - q) * 0.06; if (q >= 1) s.in = undefined; } stoneTop(lying[i], x + shift, y + dy, k); g.globalAlpha = 1;
}
function throwNow(t, ink) {
  const { r, stone, from } = run, age = (t - run.start) * 0.92;
  // the way it went, pricked in small dots, stays until you are back
  if (run.done) { const a = Math.min(1, (t - run.end) * 2) * (mode === 'back' ? 1 : 1); g.fillStyle = `rgba(${ink.lit},${0.9 * a})`; g.beginPath(); let last = -9; for (const p of r.path) { if (p.x - last < (desk ? 0.4 : 0.24) || p.y < 0) continue; last = p.x; const x = X(p.x, near); if (x < -5 || x > W + 5) continue; const y = FLY - height(p.y); g.moveTo(x + 1.5, y); g.arc(x, y, 1.5, 0, 7); } g.fill(); sinking(t); return; }
  while (run.hit < r.hits.length && r.hits[run.hit].t <= age) {
    const h = r.hits[run.hit], last = run.hit === r.hits.length - 1; run.hit += 1; const f = Math.min(1, 0.25 + (h.speed / 20) * 0.6);
    wakeRings.push({ x: h.x, t, f: last ? 0.9 : f, base: (sizeInFlight(stone) + 5) / 46 }); if (!calm.matches || last) sprays.push({ x: h.x, t, b: burst(h, last) });
    if (!last || r.end === 'tipped') { if (run.hit <= r.skips) { count(run.hit, `${h.x.toFixed(1)} m`); if (!store.quiet) sound.skip(h.speed); navigator.vibrate?.(8); } } if (last) { if (!store.quiet) sound.plop(); navigator.vibrate?.(22); }
  }
  if (age >= r.time) { settle(); return; }
  const p = at(r.path, age), join = Math.max(0, 1 - age / 0.16), ease = join * join, x = X(p.x, near), y = FLY - height(p.y);
  const sx = x + (from.x - x) * ease, sy = y + (from.y - y) * ease;
  if (!join) { const d = Math.min(26, height(p.y)); g.fillStyle = `rgba(${ink.ink},${0.5 - d * 0.009})`; g.beginPath(); g.ellipse(x, FLY + 3 + d * 0.35, sizeInFlight(stone) * (0.9 - d * 0.012), 5 - d * 0.09, 0, 0, 7); g.fill(); }
  flying(sx, sy, p, stone, t);
}
function sinking(t) { // under the surface: paler and smaller the deeper it is, turning over, a few bubbles on their way up
  const { r, stone } = run, d = (t - run.end) / 2.6; if (d >= 1) return; const p = r.path.at(-1), x = X(p.x, near) + d * 10, y = FLY + 3 + 27 * d ** 0.8, a = sizeInFlight(stone), first = r.end === 'tipped' ? 1.3 : 0.2;
  const keep = g.globalAlpha; g.save(); g.beginPath(); g.rect(0, FLY + 1, W, 90); g.clip(); drawStone(g, stone, x, y, a * (1 - d * 0.5), { tilt: first - d * 1.5 + Math.sin(d * 9) * 0.25, phase: 0.1 + d * 0.3, hour, under: 0.35 + d * 0.8 }); g.restore(); g.globalAlpha = keep;
  g.strokeStyle = `rgba(${WATER[hour].lit},${0.8 * (1 - d)})`; g.lineWidth = 1; g.beginPath(); for (let i = 0; i < 6; i++) { const q = (d * 1.7 + i * 0.17) % 1, bx = x + Math.sin(i * 2.4) * 9, by = y - q * (y - FLY - 2), s = 1 + (i % 3) * 0.7; g.moveTo(bx + s, by); g.arc(bx, by, s, 0, 7); } g.stroke();
}
function buoy(x, y, t) { // your longest throw: a cork with a little flag
  if (x < -30 || x > W + 30) return; const a = Math.sin(t * 1.3) * 0.07; const dk = hour === 'night' ? '#070d24' : '#2b2a2c'; g.save(); g.translate(x, y + Math.sin(t * 1.7) * 0.8); g.fillStyle = `rgba(${WATER[hour].ink},.35)`; g.beginPath(); g.ellipse(1, 4, 9, 2, 0, 0, 7); g.fill(); g.rotate(a); g.lineWidth = 1; g.strokeStyle = dk;
  g.fillStyle = hour === 'night' ? '#8a7f86' : '#efe2c2'; g.beginPath(); g.moveTo(0, -26); g.lineTo(0, 0); g.lineWidth = 1.6; g.stroke(); g.lineWidth = 1; g.beginPath(); g.ellipse(0, 0, 6, 5, 0, 3.14, 6.284); g.lineTo(5, 3); g.lineTo(-5, 3); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#c4472f'; g.beginPath(); g.ellipse(0, 0, 6, 5, 0, 3.14, 6.284); g.closePath(); g.fill(); g.stroke();
  const f = Math.sin(t * 2.4) * 1.4; g.beginPath(); g.moveTo(0.6, -26); g.quadraticCurveTo(7, -26 + f, 15, -21.5 + f * 0.6); g.quadraticCurveTo(7, -19 - f * 0.4, 0.6, -17); g.closePath(); g.fill(); g.stroke(); g.restore();
  const size = Math.max(15, 15 / u), txt = 'your longest'; g.font = `400 ${size}px "Old Standard TT", serif`; g.textBaseline = 'middle'; g.textAlign = x > W - 116 ? 'right' : 'left'; g.fillStyle = onWater[hour]; g.fillText(txt, x + (x > W - 116 ? -9 : 20), y - 11); // whose flag it is
}
function bird(t) { // a swallow, by night a bat, once in a while
  const q = (t - swallow.t) / swallow.len; if (q > 1) { swallow = null; return; } const bat = hour === 'night', x = swallow.d * (q - 0.5) * (W + 90) + W / 2, y = swallow.y + Math.sin(q * 7 + swallow.t) * 26 - Math.sin(q * 3.14) * 18, f = Math.sin(t * (bat ? 21 : 15)) * (Math.sin(t * 2.2) > 0.1 || bat ? 1 : 0.15), k = 1.05; g.save(); g.translate(x, y); g.scale(swallow.d * k, k); g.rotate(Math.cos(q * 7 + swallow.t) * 0.3); g.fillStyle = bat ? '#050a1c' : hour === 'day' ? '#1d2f4d' : '#33203a';
  g.beginPath(); g.moveTo(7, 0); g.quadraticCurveTo(3, -2.4, -3, -1.2); if (bat) { g.lineTo(-5, 0); g.lineTo(-3, 1.2); } else { g.lineTo(-11, -2.6); g.lineTo(-5, 0); g.lineTo(-11, 2.2); } g.quadraticCurveTo(3, 2.4, 7, 0); g.fill(); g.beginPath(); g.moveTo(3, -0.6); g.quadraticCurveTo(-1, -5 * f - 2, -9, -11 * f - 1); g.quadraticCurveTo(-5, -3 * f, -3, 0.6); g.closePath(); g.fill(); g.beginPath(); g.moveTo(3, 0); g.quadraticCurveTo(2, -4 * f, -3, -9 * f + 1); g.quadraticCurveTo(-3, -2 * f, -2, 0.8); g.closePath(); g.fill(); g.restore();
}
let hourSky = '#4f9fcb', moon = moonPhase(new Date());
function frame(now) {
  requestAnimationFrame(frame); if (!$('map').hidden || document.hidden) { lastT = 0; return; }
  const dt = lastT ? Math.min(0.05, (now - lastT) / 1000) * hurry : 0.016; lastT = now; clock += dt;
  if (mode === 'flight') {
    const lim = LAKE.bank.to - (W - cx) / LAKE.bank.scale; if (!run.done) { const p = at(run.r.path, (clock - run.start) * 0.92), goal = Math.min(lim, Math.max(home, desk ? p.x - (W * 0.55 - cx) / near : p.x)); cam += (goal - cam) * (1 - Math.exp(-dt * 11)); }
    else if (clock - run.end > run.hold) homeward(false);
  } else if (mode === 'back') { const q = Math.min(1, (clock - back0.t) / back0.len), e = q * q * (3 - 2 * q); cam = back0.cam + (home - back0.cam) * e; if (q >= 1) rest(); }
  if (mode === 'rest' && lift) { lift *= Math.exp(-dt * 9); if (lift < 0.3) lift = 0; }
  if (mode === 'rest' && cam !== home) { cam += (home - cam) * (1 - Math.exp(-dt * 7)); if (Math.abs(cam - home) < 0.02) cam = home; }
  if (mode === 'rest' && clock > fish.next) { fish = { x: cam + 1 + Math.random() * ((W - cx) / 27), y: 440 + Math.random() * 60, t: clock, next: clock + 7 + Math.random() * 9 }; }
  if (!swallow && !calm.matches && clock > birdNext) { birdNext = clock + 14 + Math.random() * 18; swallow = { t: clock, len: 5.5, y: 250 + Math.random() * 50, d: Math.random() < 0.5 ? 1 : -1 }; }
  view.still = run?.done && !desk ? [612, 704] : desk ? [496, 552] : [556, 600]; draw(clock);
}
const hurry = ask.has('fast') ? 8 : 1; let birdNext = 4;

// ---- start ----------------------------------------------------------------------------------------------------------------------------
const wanted = () => (WATER[ask.get('hour')] ? ask.get('hour') : hourOf(new Date()));
const wantedSeason = () => (['summer', 'winter'].includes(ask.get('season')) ? ask.get('season') : seasonOf(new Date()));
async function print() { // when the light or the season has changed, the next printing is laid out
  const h = wanted(), n = wantedSeason(); if (art?.h === h && art.n === n) return; const a = await takeOut(h, n); art = a; hour = h; season = n; shown = null; const c = sheet(1, 1), q = c.getContext('2d'); q.drawImage(a.back, 4, 0, 1, 1, 0, 0, 1, 1); const d = q.getImageData(0, 0, 1, 1).data; hourSky = `rgb(${d[0]},${d[1]},${d[2]})`; document.querySelector('meta[name=theme-color]').content = hourSky; moon = moonPhase(new Date()); fit();
}
addEventListener('resize', fit); document.addEventListener('visibilitychange', () => { lastT = 0; if (!document.hidden && mode === 'rest' && !held) print().catch(() => {}); });
canvas.addEventListener('contextmenu', (e) => e.preventDefault()); document.addEventListener('gesturestart', (e) => e.preventDefault()); document.addEventListener('dblclick', (e) => e.preventDefault());
fit();
Promise.all([print(), document.fonts.load('400 40px "Old Standard TT"').catch(() => {})]).then(() => { mode = 'rest'; shown = null; fit(); face(); document.body.classList.add('ready'); requestAnimationFrame(frame); }).catch(() => { document.body.classList.add('ready'); say('The lake did not load. Open it once more when there is a connection.'); });
if ('serviceWorker' in navigator && window.isSecureContext && !ask.has('nosw')) navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then((w) => w.active.postMessage({ rest: true, desk })).catch(() => {}); // this season is kept first, then the other one
if (ask.has('test')) window.stones = { store, state: () => ({ mode, cam, home, clock, hour, season, run: run && { skips: run.r.skips, done: run.done, distance: run.r.distance, end: run.r.end }, slots: slots.map((s) => ({ x: s.x * u, y: (s.y + dy) * u })), lying: [...lying] }) };
