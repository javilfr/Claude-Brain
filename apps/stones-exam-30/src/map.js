// The lake from above. Every kept throw lies on it as it went: a ring for each touch, at its true distance,
// and at the end the stone itself on the lake floor, with its count.
import { throwStone } from './physics.js';
import { stoneOf, sizeOf, placeAt, plate, STONES, CHART, LAKE } from './lake.js';
import { sideView } from './figure.js';
const LANES = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5], pics = {};
const load = (n) => (pics[n] ||= new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete pics[n]; no(); }; i.src = `art/${n}.webp`; }));

export function openMap({ store, art, close, replay }) {
  const $ = (id) => document.getElementById(id), c = $('chart'), g = c.getContext('2d'); let sel = null, ends = [], turn = 0;
  const COL = { morning: ['#fffdf2', '#3c3136', '#b8321f'], day: ['#fbfff6', '#14353a', '#c4301c'], evening: ['#fff1d2', '#33203a', '#a51f2c'], night: ['#dfe9f8', '#0b1330', '#ffd05e'] };
  // By night the stones lie in moonlight: brightened from the upper left, with a pale edge, so that each can still be told from the water.
  const moonlit = {}, lifted = (im, id) => (moonlit[id] ||= (() => { const s = document.createElement('canvas'), w = (s.width = im.naturalWidth), h = (s.height = im.naturalHeight), q = s.getContext('2d'); q.drawImage(im, 0, 0); q.globalCompositeOperation = 'source-atop'; const l = q.createLinearGradient(0, 0, w * 0.75, h); l.addColorStop(0.1, 'rgba(232,236,240,.3)'); l.addColorStop(0.75, 'rgba(214,222,230,.04)'); q.fillStyle = l; q.fillRect(0, 0, w, h); return s; })());
  async function draw() {
    const me = ++turn, wide = innerWidth > innerHeight * 1.15, C = wide ? CHART.wide : CHART.tall, W = innerWidth, H = innerHeight, d = Math.min(3, devicePixelRatio || 1), { hour, season } = art();
    const u = wide ? Math.max(H / 900, W / C.w) : Math.max((H - 205) / 672, W / C.w); // the plate always reaches the edges
    const ox = wide ? 0 : W / 2 - C.mid * u, oy = -C.up * u, top = wide ? H * 0.2 : 652 * u + 14;
    document.body.classList.toggle('wide', wide); $('map').style.setProperty('--m', wide ? u : 1); $('told').style.top = `${wide ? top + 146 * u : top}px`;
    const got = await Promise.all([load(plate(wide ? 'mapwide' : 'map', hour, season)), ...STONES.map((s) => load(`stone-${s.id}-${hour}`))]).catch(() => null); if (me !== turn) return;
    c.width = W * d; c.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); if (!got) return; g.save(); g.translate(ox, oy); g.scale(u, u); g.drawImage(got[0], 0, 0, C.w, C.h);
    const night = hour === 'night', picture = (t) => { const id = stoneOf(t.stone).id, im = got[1 + STONES.findIndex((s) => s.id === id)]; return night ? lifted(im, id) : im; };
    const [pale, dark, loud] = COL[hour], gap = 2.35, F = (px) => `400 ${px / u}px "Old Standard TT", serif`, name = wide ? 18 : 14; ends = [];
    const side = (lane, m) => 3.2 + lane * gap * (1 - Math.exp(-m / 13)) - (2.2 * Math.exp(-m / 9));
    const land = night && season !== 'winter' ? pale : dark; g.fillStyle = land; g.textBaseline = 'middle'; g.textAlign = 'center';
    // names of the shore, each beside its own thing, and on the near bank how far it is
    g.font = F(name); for (const p of LAKE.places) { const [, [x, y], how] = C.things[p.short.toLowerCase()]; g.textAlign = how === 'right' ? 'right' : 'center'; g.fillStyle = how === 'water' ? pale : land; g.fillText(p.short, x, y); } g.fillStyle = land;
    g.strokeStyle = land; g.lineWidth = 1 / u; for (const m of [20, 40, 60]) { const [a, b] = C.at(m, -10.6), [e, f] = C.at(m, wide ? -11.5 : -11.4), [x, y] = C.at(m, wide ? -12.4 : -12); g.beginPath(); g.moveTo(a, b); g.lineTo(e, f); g.stroke(); g.textAlign = wide ? 'center' : 'left'; g.fillText(`${m} m`, x, y); }
    g.textAlign = 'center';
    const list = store.best.map((t, i) => { const r = throwStone(t.launch, stoneOf(t.stone)); return { t, r, on: t === sel, pts: [0, ...r.hits.map((h) => h.x)].map((m) => ({ m, p: C.at(m, side(LANES[i], m)) })) }; }); list.sort((a, b) => a.on - b.on);
    const busy = []; // what a number may not touch: lines, stones, other numbers
    for (const q of list) {
      const { r, pts, on } = q; g.lineCap = 'round'; g.strokeStyle = on ? loud : pale; g.globalAlpha = on ? 1 : 0.85; // the hops: one bow for each, as high as it was long
      for (let k = 1; k < pts.length; k++) { const a = pts[k - 1].p, b = pts[k].p, l = pts[k].m - pts[k - 1].m, bow = Math.min(7, l * 0.55) * (wide ? 1.4 : 1), mid = wide ? [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - bow * 2] : [(a[0] + b[0]) / 2 + bow * 2, (a[1] + b[1]) / 2]; g.lineWidth = on ? 1.8 : 0.9; g.beginPath(); g.moveTo(...a); g.quadraticCurveTo(...mid, ...b); g.stroke(); for (let i = 0; i <= 6; i++) { const s = i / 6, v = 1 - s; busy.push([0, 1].map((n) => v * v * a[n] + 2 * v * s * mid[n] + s * s * b[n]).concat(2.4, 2.4)); } }
      for (const [k, h] of r.hits.entries()) { const p = pts[k + 1].p, z = Math.max(1.3, (wide ? 1.6 : 1) * (1.2 + h.speed * 0.13)); g.beginPath(); g.ellipse(p[0], p[1], z, z * (wide ? 0.5 : 0.72), 0, 0, 7); g.lineWidth = on ? 1.5 : 0.9; g.stroke(); }
      g.globalAlpha = 1; const e = pts.at(-1).p, z = ((on ? 0.36 : 0.23) * (wide ? 1.4 : 1.08)) / Math.max(1, u), half = sizeOf(stoneOf(q.t.stone)).w * z; q.z = z; q.half = half; q.at = [e[0] + (wide ? half + 3 : 0), e[1] - (wide ? 0 : half * 0.6 + 4)]; busy.push([...q.at, half + 2, half * 0.68 + 2]);
    }
    for (const q of list) { const [x, y] = q.at; g.drawImage(picture(q.t), x - 50 * q.z, y - 39 * q.z, 104 * q.z, 84 * q.z); }
    for (const q of [...list].reverse()) { // the chosen throw first, then the others: each number takes the first free place beside its stone
      const px = q.on ? (wide ? 26 : 22) : wide ? 18 : 15, h = (px / u) * 0.4, w = (px / u) * 0.27 * String(q.t.skips).length + 1, X = q.half + w + 4, Y = q.half * 0.68 + h + 3, [x, y] = q.at;
      const places = [[0, -Y], [X, 0], [-X, 0], [X * 0.8, -Y * 0.75], [-X * 0.8, -Y * 0.75], [X * 0.85, Y * 0.7], [-X * 0.85, Y * 0.7], [0, Y], [X * 1.4, -Y * 0.5], [-X * 1.4, -Y * 0.5]]; if (wide) places.unshift(places.splice(1, 1)[0]);
      let best = places[0], cost = 1e9; places.forEach(([a, b], i) => { let k = i * 0.4; for (const [bx, by, bw, bh] of busy) { const ex = w + 1.5 + bw - Math.abs(x + a - bx), ey = h + 1.5 + bh - Math.abs(y + b - by); if (ex > 0 && ey > 0) k += 4 + Math.min(ex, ey); } if (k < cost) { cost = k; best = [a, b]; } });
      const at = [x + best[0], y + best[1]]; busy.push([...at, w, h]); g.font = F(px); g.fillStyle = q.on ? loud : pale; g.fillText(String(q.t.skips), at[0], at[1] + h * 0.1);
      ends.push({ t: q.t, pts: [...q.pts.map((p) => p.p), q.at, at].map(([a, b]) => [a * u + ox, b * u + oy]) });
    }
    g.restore(); // now the sand: the very stone of this throw, large, and how it met the water
    if (!sel) return; const s = stoneOf(sel.stone), r = throwStone(sel.launch, s), ink = night ? pale : dark, z = wide ? 1.9 * u : 1.18;
    const [x, y] = wide ? [40 + 48 * z, top + 40 * u] : [W - 18 - 48 * z, top + 42]; g.drawImage(picture(sel), x - 50 * z, y - 38 * z, 104 * z, 84 * z);
    if (wide) sideView(g, r, sel.launch, s, hour, 40, $('toldMore').getBoundingClientRect().bottom + 78 * Math.max(1, u), 236 * Math.max(1, u), ink, Math.max(1, u)); else sideView(g, r, sel.launch, s, hour, 18, top + 132, Math.min(W - 36, 400), ink, 1.1);
    c.setAttribute('aria-label', `Down at ${Math.round(r.entry)} degrees, ${sel.launch.spin.toFixed(0)} turns a second`);
  }
  function tell() {
    const t = sel, s = stoneOf(t.stone);
    $('toldBig').textContent = `${t.skips} ${t.skips === 1 ? 'skip' : 'skips'}, ${t.distance.toFixed(1)} m`;
    $('toldMore').textContent = `${placeAt(t.distance).replace(/^./, (c2) => c2.toUpperCase())}. ${s.name}, ${t.launch.speed.toFixed(1)} m/s. ${new Date(t.when).toLocaleDateString('en-US', { day: 'numeric', month: 'long', year: 'numeric' })}.`;
  }
  c.addEventListener('click', (e) => { let best = null, d0 = 34; for (const q of ends) for (const [k, [x, y]] of q.pts.entries()) { const d = Math.hypot(x - e.clientX, y - e.clientY) * (k > 1 ? 1 : 1.8); if (d < d0) { d0 = d; best = q.t; } } if (best) { sel = best; tell(); draw(); } });
  $('again').onclick = () => replay(sel); $('toLake').onclick = close;
  addEventListener('resize', () => { if (!$('map').hidden) draw(); }); addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('map').hidden) close(); });
  return { show(t) { sel = store.best.includes(t) ? t : store.best[0]; if (!sel) { close(); return; } tell(); draw(); } };
}
