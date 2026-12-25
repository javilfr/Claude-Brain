import { studio, mix } from './tools.js';
import { trees } from './trees.js';
import { built } from './built.js';
import { LAKE, STONES, CHART, sizeOf } from '../src/lake.js';

const setup = (w, h, k, hour, seed, win) => {
  const c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k);
  const ctx = c.getContext('2d'); ctx.scale(k, k); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const S = studio(ctx, hour, seed, win); return { c, ctx, S, T: trees(S) };
};
const SNOW = '#f8f7f1', BLUE = '#c3d0df';
// The low evening sun stands to the left. A thing that rises into it is drawn on a sheet of its own first: its long shadow falls to the right
// over the grass, its right side sinks into violet, and along every edge that looks to the sun runs a thread of gold.
const lowSun = (S, ctx, k, top) => (x0, x1, foot, fn) => {
  if (S.hourName !== 'evening') { fn(); return; }
  const w = Math.round((x1 - x0) * k), h = ctx.canvas.height, sheet = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d'); };
  const a = sheet(); a.setTransform(k, 0, 0, k, -x0 * k, top * k); a.lineJoin = 'round'; a.lineCap = 'round'; S.to(a); fn(); S.to(ctx); a.setTransform(1, 0, 0, 1, 0, 0);
  const b = sheet(); b.drawImage(a.canvas, 0, 0); b.globalCompositeOperation = 'source-in'; b.fillStyle = '#43234f'; b.fillRect(0, 0, w, h);
  const F = (top + foot) * k; ctx.save(); const m = ctx.getTransform(); ctx.setTransform(1, 0, -1.15, -0.075, m.e + x0 * k + 1.15 * F, F * 1.075); ctx.globalCompositeOperation = 'source-atop'; ctx.globalAlpha = 0.5; ctx.drawImage(b.canvas, 0, 0); ctx.restore();
  const e = sheet(); e.drawImage(a.canvas, 0, 0); e.globalCompositeOperation = 'destination-out'; e.drawImage(a.canvas, 1.9 * k, 0.5 * k); e.globalCompositeOperation = 'source-in'; e.fillStyle = '#ffe093'; e.fillRect(0, 0, w, h);
  a.globalCompositeOperation = 'source-atop'; const g = a.createLinearGradient(w * 0.12, 0, w * 0.88, 0); g.addColorStop(0, 'rgba(255,196,96,.34)'); g.addColorStop(0.42, 'rgba(255,170,90,.06)'); g.addColorStop(0.6, 'rgba(74,34,96,.2)'); g.addColorStop(1, 'rgba(60,26,88,.52)'); a.fillStyle = g; a.fillRect(0, 0, w, h); a.globalAlpha = 0.9; a.drawImage(e.canvas, 0, 0);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(a.canvas, Math.round(m.e + x0 * k), 0); ctx.restore();
};
// Lamplight on what stands around it.
const shine = (ctx, x, y, r, a) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(255,205,96,${a})`); g.addColorStop(0.35, `rgba(255,170,70,${a * 0.4})`); g.addColorStop(1, 'rgba(255,150,60,0)'); ctx.save(); ctx.globalCompositeOperation = 'source-atop'; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore(); };

// Where a light burns: metres along, points above the water, reach. The game lays the same lights on the water.
export const LIGHTS = LAKE.lights;

// ---- the bank -----------------------------------------------------------------------------------------------------
export function bank(hour, k = 3, win = false) {
  const B = LAKE.bank, W = (B.to - B.from) * B.scale, H = B.above + B.below;
  const { c, ctx, S, T } = setup(W, H, k, hour, 7, win), sun = lowSun(S, ctx, k, B.above);
  const { ink, wash, R, r, lay, along } = S;
  const A = built(S, T);
  ctx.translate(-B.from * B.scale, B.above);
  const M = (m) => m * B.scale, X0 = M(B.from), X1 = M(B.to);

  // 1. the wood behind, one mass, with single tips that stand out of it
  const wood = (a, b, base, h, far, step) => {
    const xs = []; for (let x = a; x < b; x += step * (r() < 0.13 ? R(2, 3) : R(0.55, 1.35))) xs.push(x);
    const row = xs.map((x) => { const e = Math.min(1, (x - a) / 60 + 0.45, (b - x) / 60 + 0.45); return [x, base + R(-3, 3), h * e * (r() < 0.2 ? R(0.42, 0.66) : R(0.74, 1.24))]; });
    for (const [x, y, hh] of row) T.spruce(x, y, hh, { far, detail: 0.5, tier: hh * R(0.052, 0.08), w: R(0.19, 0.25), kind: S.pick([0, 0, 1, 1, 2, 2, 3, 4, 6, 0, r() < 0.4 ? 5 : 1]), light: S.pick(['#54845a', '#5f8a55', '#4c7a5c']), dark: S.pick(['#2f5f4d', '#3a6248', '#2a5550']) });
  };
  // the meadow that climbs behind the hayrack and the church
  const hill = along(S.curve([[M(22), -30], [M(30), -62], [M(39), -80], [M(50), -86], [M(60), -70], [M(68), -44], [M(75), -30]], 10));
  wood(M(32), M(64), -64, 58, 0.42, 10);
  const slope = []; for (let i = 0; i <= 60; i++) slope.push(hill(i / 60));
  wash([...slope, [M(75), 0], [M(22), 0]], win ? '#f1f2ee' : '#b9cc72', { far: 0.12 });
  wash([...slope.slice(8, 44).map(([a, b]) => [a, b + 6]), [M(52), -40], [M(34), -34]], win ? BLUE : '#d6d583', { alpha: 0.7, far: 0.1 });
  for (const y of [18, 34]) ink(slope.slice(6, 52).map(([a, b]) => [a, b + y + R(-1, 1)]), 0.5, { far: 0.35 }); // the old mowing terraces
  for (let i = 0; i < 90; i++) { const p = hill(R(0.05, 0.95)); T.grass(p[0], p[1] + R(3, 44), 3, 3, 0.25); }
  for (let i = 0; i < 46; i++) { const x = R(M(30), M(62)), y = -R(26, 72), l = R(9, 26); ink([[x, y], [x + l / 2, y - 0.8 + R(-1, 1)], [x + l, y + R(-1, 1)]], 0.4, { far: 0.3 }); }
  { const path = S.curve([[M(56.5), -16], [M(55), -34], [M(57.6), -46], [M(54.8), -58], [M(56.6), -72]], 8); ink(path, 4, { a: 1, b: 0.3, at: 0.1, color: S.tone(win ? '#d5dce3' : '#ead9ae', 0.1) }); ink(path.map(([a, b]) => [a + 1.8, b + 0.4]), 0.5, { far: 0.2, a: 1 }); }
  for (let i = 0; i < 13; i++) { const x = M(31) + i * 9.5, y = -50 - i * 1.3 + R(-0.6, 0.6); ink([[x, y + 5], [x + R(-0.5, 0.5), y - 5]], 1.1, { a: 1, b: 0.8, far: 0.12 }); if (i) for (const d of [-3, 0.6]) ink([[x - 9.5, y + 1.3 + d], [x, y + d]], 0.7, { a: 0.8, b: 0.8, far: 0.15 }); }
  { const under = []; for (let x = X0; x <= M(25); x += 9) under.push([x, -34 + R(-5, 5)]); wash([...under, [M(26), 0], [X0, 0]], win ? '#4c6a68' : '#2f5a4b', { far: 0.2 }); const u2 = []; for (let x = M(69); x <= X1; x += 9) u2.push([x, -30 + R(-5, 5)]); wash([...u2, [X1, 0], [M(68), 0]], win ? '#4c6a68' : '#2f5a4b', { far: 0.22 }); }
  wood(X0, M(5), -14, 150, 0.2, 13); wood(M(3), M(17), -16, 108, 0.26, 12); wood(M(14), M(25), -18, 142, 0.24, 13);
  wood(M(69), X1, -10, 128, 0.24, 13);
  for (const [m, h] of [[31.4, 40], [42.2, 34], [55, 46]]) T.leafy(M(m), -48, h, { far: 0.18, detail: 0.6 });

  // 2. the shore line itself: a low undercut bank of turf over stones
  const edge = (x) => -9 - 4 * Math.sin(x * 0.011 + 1) - 2.4 * Math.sin(x * 0.043) - 1.2 * Math.sin(x * 0.13);
  const turf = []; for (let x = X0; x <= X1; x += 6) turf.push([x, edge(x) - 7 - 3 * Math.sin(x * 0.021)]);
  // the church stands back on its rise, the trees around it
  sun(M(40), M(46.5), -28, () => T.leafy(M(43.2), -28, 92, { shape: 1, far: 0.1 }));
  sun(M(43), M(53.5), -20, () => A.church(M(44.6), -24));
  sun(M(51), M(55.6), -20, () => T.leafy(M(53.3), -20, 74, { shape: 0, far: 0.06 }));

  wash([...turf, [X1, 2], [X0, 2]], win ? '#c9d5e0' : '#8fb052');
  wash([...turf.map(([a, b]) => [a, b + 1.5]), ...turf.slice().reverse().map(([a, b]) => [a, b + 7 + 2 * Math.sin(a * 0.08)])], win ? SNOW : '#bfd06d', { alpha: win ? 1 : 0.9 });
  sun(M(32.2), M(40.6), -13, () => A.hayrack(M(33.4), -13, 150, 92));
  // the stream's mouth under the bridge
  sun(M(61), M(71), -1, () => A.bridge(M(61.6), -1, 214));

  // the big trees of the front, no two alike
  const tree = (m, y, h, o, kind) => sun(M(m) - h * 0.62, M(m) + h * 0.62, y, () => T[kind](M(m), y, h, o)), spruce = (m, y, h, o) => tree(m, y, h, o, 'spruce'), leafy = (m, y, h, o) => tree(m, y, h, o, 'leafy');
  spruce(-13.6, -9, 150, { w: 0.24, kind: 2 }); leafy(-10.9, -9, 104, { shape: 0 }); spruce(-7.6, -8, 205, { w: 0.25, kind: 3 }); spruce(-4.9, -9, 96, { w: 0.24 }); spruce(-3, -10, 172, { w: 0.2, kind: 1 });
  leafy(1.4, -10, 128, { shape: 2, wide: 1.05 });
  leafy(14.2, -10, 118, { shape: 0, lights: ['#6f8f45', '#9db350', '#d2cf72'] });
  spruce(24.6, -9, 182, { w: 0.23, kind: 4 }); spruce(26.1, -8, 88, { w: 0.27 });
  leafy(59.8, -9, 96, { shape: 2, lights: ['#58833f', '#7fa548', '#b4c666'] });
  spruce(71.8, -10, 158, { w: 0.23, kind: 2 }); spruce(73.7, -8, 104, { w: 0.25, kind: 1 }); spruce(74.6, -9, 146, { kind: 5 }); leafy(77.5, -9, 112, { shape: 1 }); spruce(81.6, -8, 190, { w: 0.24, kind: 6 });

  // the undercut and its stones, roots, tufts that hang over
  for (let x = X0; x < X1; ) {
    const under = (x > M(61.4) && x < M(70.7)) || (x > M(17) && x < M(23.6));
    const w = R(5, 16), h = R(3, 9);
    if (!under && r() < 0.86) {
      const y = 1.5, g = R(-1, 1), p = [[x, y], [x + w * 0.06, y - h * 0.6], [x + w * R(0.25, 0.4), y - h], [x + w * 0.72, y - h * R(0.8, 1)], [x + w, y - h * 0.4], [x + w * 1.02, y]];
      wash(p, S.pick(['#c9bfa8', '#b3aa98', '#d9cfb9', '#a29c90', '#bda98c'])); wash([[x + w * 0.6, y], [x + w * 0.55, y - h * 0.8], [x + w, y - h * 0.4], [x + w * 1.02, y]], '#7f7b78', { alpha: 0.75 });
      ink(p.slice(1), 0.9, { straight: 1, a: 0.3, b: 1, at: 0.8 }); if (w > 9) ink([[x + w * 0.4, y - h * 0.9], [x + w * 0.45 + g, y - h * 0.5], [x + w * 0.4, y - 1]], 0.5); if (win) wash([[x + w * 0.04, y - h * 0.55], [x + w * 0.3, y - h - 2.4], [x + w * 0.74, y - h - 1.6], [x + w, y - h * 0.4], [x + w * 0.6, y - h * 0.66], [x + w * 0.3, y - h * 0.74]], SNOW, { curve: 1 });
    }
    x += w * R(0.85, 1.3);
  }
  for (let x = X0; x < X1; x += R(3, 9)) if (!(x > M(61) && x < M(71))) T.grass(x, edge(x) + R(-1, 4), R(4, 7), 4);
  for (let i = 0; i < 260; i++) { const x = R(X0, X1); if (x > M(61) && x < M(71)) continue; T.grass(x, edge(x) - R(0, 6), 3, 3); }
  ink(Array.from({ length: 200 }, (_, i) => { const x = X0 + ((X1 - X0) * i) / 199; return [x, 1.4 + Math.sin(x * 0.3) * 0.4]; }), 1.1, { a: 1, b: 1, straight: 1 });
  if (win) for (let x = X0; x < X1; ) { const w = R(40, 150); if (r() < 0.62 && !(x + w > M(16) && x < M(24)) && !(x + w > M(60) && x < M(71))) { const p = []; for (let i = 0; i <= 14; i++) p.push([x + (w * i) / 14, 2 + Math.sin((i / 14) * Math.PI) * R(2.4, 6.4)]); wash([[x, 1], ...p, [x + w, 1]], '#dbe9ee', { alpha: 0.72 }); ink(p, 0.7, { color: S.tone('#ffffff') }); ink(p.map(([a, b]) => [a, b + 0.8]), 0.4, { far: 0.3 }); } x += w * R(0.9, 1.5); } // the first ice, thin, only where the water stands

  // 3. what stands in the water
  sun(M(3.6), M(10), -2, () => A.jetty(M(4.6), 0, 116));
  let bow; sun(M(9), M(14.4), 2, () => { bow = A.boat(M(9.6), 3, 104); });
  ink([[bow[0], bow[1] + 2], [bow[0] - 12, -6], [M(4.6) + 116 * 0.55 + 5, -19]], 0.9, { a: 1, b: 1, color: S.tone('#dcc997') });
  sun(M(16.4), M(24.2), -4, () => A.boathouse(M(17.4), 0, 138));
  sun(M(24.6), M(32.6), -8, () => T.willow(M(28.6), -8, 132));
  T.reeds(M(52.4), M(56), 2, 26, 60, { cattail: 1 }); T.reeds(M(31), M(33.1), 2, 20, 26); T.reeds(M(41), M(43), 2, 22, 34, { cattail: 1 });
  wash([[M(56.7), 3], [M(56.9), -3], [M(57.4), -5], [M(58), -3.6], [M(58.2), 3]], '#a9a294', { rim: 1 }); ink([[M(56.7), 3], [M(56.9), -3], [M(57.4), -5], [M(58), -3.6], [M(58.2), 3]], 1);
  sun(M(56), M(59), -4, () => A.heron(M(57.5), -4, 1.15));
  T.reeds(M(58.4), M(60.6), 2, 24, 34, { cattail: 1 }); T.reeds(M(70.9), M(80), 2, 34, 190, { cattail: 1 }); T.reeds(M(80), X1, 2, 30, 60);
  // washing hung between two trees by the hayrack: one line of white and red
  if (!win) { const a = [M(39.9), -52], b = [M(42.6), -50]; A.post(a[0], a[1] - 2, -13, 3); A.post(b[0], b[1] - 2, -13, 3); const cord = (t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + Math.sin(t * Math.PI) * 5]; ink([0, 0.25, 0.5, 0.75, 1].map(cord), 0.7, { a: 1, b: 1 });
    [['#fbf6e8', 0.08, 14, 17], ['#c4573a', 0.34, 8, 13], ['#fbf6e8', 0.52, 15, 19], ['#6d93b3', 0.8, 8, 11]].forEach(([col, t, w, h]) => { const p = cord(t), q = cord(t + w / 66); const s = [p, q, [q[0] + 1.4, q[1] + h], [(p[0] + q[0]) / 2, p[1] + h + 1.5], [p[0] + 1, p[1] + h - 0.6]]; wash(s, col, { rim: 1.2 }); ink([...s, p], 0.6, { straight: 1, a: 1, b: 1 }); lay((u) => [p[0] + w * (0.45 + u * 0.5), p[1] + 3], (u) => [p[0] + 1.4 + w * (0.45 + u * 0.5), p[1] + h - 1], 2.4, 0.4, () => 0.6, { len: w * 0.5 }); }); }
  if (hour === 'night' || hour === 'evening') { const a = hour === 'night' ? 0.62 : 0.34; for (const [x, y, q] of LIGHTS) { shine(ctx, M(x), -y, q * 2.6, a); shine(ctx, M(x), -y, q, a); } }
  return c;
}

export const SUN = LAKE.sun;
// ---- sky and mountains ----------------------------------------------------------------------------------------------
export function back(hour, k = 3, win = false) {
  const { width: W, height: H } = LAKE.back;
  const { c, ctx, S, T } = setup(W, H, k, hour, 21, win);
  const { ink, wash, R, r, lay, clip, along } = S;
  const sky = ctx.createLinearGradient(0, 0, 0, H * 0.86);
  S.hour.sky.forEach((s, i) => sky.addColorStop([0, 0.52, 1][i], s)); ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
  if (hour === 'night') {
    for (let i = 0; i < 210; i++) { const x = R(0, W), y = R(6, 215) * R(0.5, 1), s = r() < 0.08 ? 1.5 : R(0.35, 0.85); if (x < 330 && y > 40 && y < 210) continue; ctx.fillStyle = mix('#fdf3cf', S.hour.sky[0], R(0, 0.45)); ctx.beginPath(); ctx.moveTo(x, y - s * 1.5); ctx.quadraticCurveTo(x, y, x + s * 1.5, y); ctx.quadraticCurveTo(x, y, x, y + s * 1.5); ctx.quadraticCurveTo(x, y, x - s * 1.5, y); ctx.quadraticCurveTo(x, y, x, y - s * 1.5); ctx.fill(); }
  }
  if (hour === 'evening') { // the sun itself, a hand above the ridge, and the air it lights
    const [x, y] = SUN, g = ctx.createRadialGradient(x, y, 8, x, y, 420); g.addColorStop(0, 'rgba(255,240,178,.95)'); g.addColorStop(0.08, 'rgba(255,214,130,.5)'); g.addColorStop(0.35, 'rgba(255,186,104,.13)'); g.addColorStop(1, 'rgba(255,180,100,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#fff6cf'; ctx.beginPath(); ctx.arc(x, y, 17, 0, 7); ctx.fill();
  }
  // clouds: domes with a flat foot, shaded by level lines
  const cloud = (x, y, w, h) => {
    const lobes = []; const n = Math.round(w / 9);
    for (let i = 0; i < n; i++) { const u = (i + R(0.2, 0.8)) / n, e = Math.pow(Math.sin(u * Math.PI), 0.8), q = (5 + h * 0.24 * e) * R(0.75, 1.25); lobes.push([x + w * u, y - q * 0.7 - h * e * R(0.25, 0.75), q]); }
    const all = new Path2D(); for (const [a, b, q] of lobes) { all.moveTo(a + q, b); all.arc(a, b, q, 0, 7); } all.moveTo(x + 4, y); all.quadraticCurveTo(x + w * 0.2, y - h * 0.55, x + w * 0.5, y - h * 0.5); all.quadraticCurveTo(x + w * 0.85, y - h * 0.5, x + w - 2, y); all.closePath();
    ctx.save(); ctx.beginPath(); ctx.rect(x - 60, y - h * 2 - 60, w + 120, h * 2 + 60); ctx.clip();
    ctx.fillStyle = S.hour.cloud; ctx.fill(all); ctx.clip(all);
    // the shaded underside: every dome keeps its light upper left
    ctx.fillStyle = S.hour.cloudShade; ctx.globalAlpha = 0.75; ctx.beginPath(); ctx.moveTo(x, y + 2); for (let i = 0; i <= 12; i++) ctx.lineTo(x + (w * i) / 12, y - h * 0.3 * Math.sin((i / 12) * Math.PI) - R(0, h * 0.16)); ctx.lineTo(x + w, y + 2); ctx.fill();
    for (const [a, b, q] of lobes) { if (q < 7) continue; ctx.beginPath(); ctx.arc(a, b, q, -0.6, 2); ctx.arc(a - q * 0.34, b - q * 0.3, q * 1.02, 1.75, -0.35, true); ctx.fill(); }
    ctx.globalAlpha = 1;
    for (const [a, b, q] of lobes) { if (q < 7) continue; for (let k = 0; k < 4; k++) { const s = R(-0.4, 0.1), e = s + R(0.8, 1.5), g = q * (0.95 - k * 0.1), p = []; for (let i = 0; i <= 6; i++) p.push([a + Math.cos(s + ((e - s) * i) / 6) * g, b + Math.sin(s + ((e - s) * i) / 6) * g]); ink(p, 0.55, { far: 0.42 }); } }
    for (let i = 0; i < h / 4.4; i++) { const Y = y - 1.5 - i * 2.6, a = x + w * R(0.08, 0.45) + i * 3, b = x + w * R(0.6, 0.95) - i * 4; if (b > a) ink([[a, Y], [(a + b) / 2, Y + 0.5], [b, Y]], 0.5, { far: 0.4, a: 0.05 }); }
    ctx.restore();
    for (const [a, b, q] of lobes) { const s = R(3.4, 4.2), e = s + R(0.8, 1.6), p = []; for (let i = 0; i <= 8; i++) { const g = s + ((e - s) * i) / 8; p.push([a + Math.cos(g) * q, b + Math.sin(g) * q]); } const M = p[4]; if (lobes.some(([c, d, f]) => f !== q && Math.hypot(c - M[0], d - M[1]) < f * 0.96)) continue; ink(p, 0.6, { far: 0.3 }); }
  };
  // Not one cloud for all: a tall one, a torn one, feathers high up, a flock of small fleece, and the lens that stands over the peaks when wind is coming.
  const shadeOf = (c, a) => { ctx.fillStyle = c; ctx.globalAlpha = a; };
  const lensCloud = (x, y, w, h) => { for (const [d, q, v] of [[0, 1, 1], [h * 0.62, 0.72, 0.8], [-h * 0.55, 0.6, 0.72]]) { const a = x - (w * q) / 2 + d * 1.4, b = x + (w * q) / 2 + d * 1.4, Y = y + d; shadeOf(S.hour.cloud, 1); ctx.beginPath(); ctx.moveTo(a, Y); ctx.bezierCurveTo(a + w * q * 0.26, Y - h * v, b - w * q * 0.34, Y - h * v, b, Y + 1); ctx.bezierCurveTo(b - w * q * 0.3, Y + h * 0.22, a + w * q * 0.3, Y + h * 0.24, a, Y); ctx.fill(); shadeOf(S.hour.cloudShade, 0.7); ctx.beginPath(); ctx.moveTo(a + w * 0.05, Y); ctx.quadraticCurveTo(x + d, Y - h * 0.22, b, Y + 1); ctx.bezierCurveTo(b - w * q * 0.3, Y + h * 0.22, a + w * q * 0.3, Y + h * 0.24, a + w * 0.05, Y); ctx.fill(); ctx.globalAlpha = 1; ink([[a, Y], [a + w * q * 0.3, Y - h * v * 0.66], [x + d, Y - h * v * 0.76], [b - w * q * 0.26, Y - h * v * 0.6], [b, Y + 1]], 0.55, { far: 0.35 }); for (let i = 0; i < 3; i++) ink([[a + w * q * (0.24 + i * 0.05), Y + 0.5 + i * 1.6], [x + d, Y + 1.4 + i * 1.7], [b - w * q * (0.1 + i * 0.09), Y + 1 + i * 1.2]], 0.45, { far: 0.45 }); } };
  const feathers = (x, y, w, n) => { for (let i = 0; i < n; i++) { const X = x + R(0, w * 0.55), Y = y + i * 5.5 + R(-3, 3), l = w * R(0.32, 0.62), up = R(9, 20); ctx.globalAlpha = R(0.5, 0.95); ink([[X, Y], [X + l * 0.4, Y - 2.5], [X + l * 0.78, Y - up * 0.42], [X + l, Y - up]], R(1.6, 4.2), { a: 0.03, b: 0.04, at: 0.6, color: S.hour.cloud }); for (let j = 0; j < 5; j++) { const t = R(0.3, 0.8); ink([[X + l * t, Y - up * t * t * 0.7], [X + l * (t + 0.1), Y - up * t * t * 0.7 + 2.4], [X + l * (t + 0.24), Y - up * t * t * 0.7 + 2.8]], R(0.6, 1.5), { a: 0.2, color: S.hour.cloud }); } } ctx.globalAlpha = 1; };
  const fleece = (x, y, w, rows) => { for (let i = 0; i < rows; i++) for (let j = 0, n = Math.round(w / 21); j < n; j++) { if (r() < 0.2) continue; const u = j / n, X = x + w * u + i * 9 + R(-4, 4), Y = y + i * 9.5 - Math.sin(u * 3) * 9 + R(-2, 2), s = R(4, 8.5) * Math.sin((0.12 + u * 0.8) * 3.14) ** 0.5; const p = []; for (let q = 0; q < 8; q++) p.push([X + Math.cos(q * 0.785) * s * R(0.95, 1.45), Y + Math.sin(q * 0.785) * s * R(0.34, 0.5)]); wash(p, S.hour.cloud, { raw: 1, curve: 1, alpha: 0.92 }); wash(p.slice(0, 5).map(([a, b]) => [X + (a - X) * 0.85, b]), S.hour.cloudShade, { raw: 1, curve: 1, alpha: 0.5 }); if (r() < 0.6) ink([[X - s, Y + s * 0.3], [X, Y + s * 0.46], [X + s * 1.1, Y + s * 0.2]], 0.4, { far: 0.45 }); } };
  feathers(530, 66, 230, 6); lensCloud(716, 196, 104, 14); cloud(806, 158, 196, 78); fleece(1060, 84, 210, 4); cloud(1236, 176, 116, 20); feathers(1330, 122, 280, 7); cloud(1560, 160, 90, 34);

  // The mountains: a ridge, and spurs that run down from it. West of a spur the light, east of it the shade.
  const range = (o) => {
    const rough = (p, n, a) => { for (let i = 0; i < n; i++) { const q = []; for (let j = 0; j < p.length - 1; j++) { const [A, B] = [p[j], p[j + 1]]; q.push(A, [(A[0] + B[0]) / 2 + R(-a, a) * 0.4, (A[1] + B[1]) / 2 + R(-a, a)]); } q.push(p[p.length - 1]); p = q; a *= 0.52; } return p; };
    const ridge = rough(o.ridge, 3, o.rough), al = along(ridge);
    const body = [...ridge, [ridge[ridge.length - 1][0], o.base], [ridge[0][0], o.base]];
    wash(body, S.hour.snow, { raw: 1 });
    ctx.save(); ctx.globalAlpha = o.far; ctx.fillStyle = S.hour.haze; S.path(body); ctx.fill(); ctx.restore();
    clip(body, () => {
      const peaks = o.ridge.slice(1, -1).map(([x, y]) => [x, y]);
      const spur = (x, y, len, width, depth) => {
        // the spur's own crest, stepping down
        const p = [[x, y]]; let a = R(-0.5, 0.35); const n = Math.max(4, Math.round(len / 13));
        for (let i = 0; i < n; i++) { a = a * 0.55 + R(-0.55, 0.55); p.push([p[i][0] + a * (len / n) * 0.95, p[i][1] + (len / n) * R(0.7, 1.3)]); }
        const right = p.map(([q, s], i) => { const u = i / n; return [q + width * Math.pow(Math.sin(Math.min(1, u * 1.15 + 0.06) * Math.PI), 0.8) * R(0.6, 1.2), s + width * 0.22 * u + R(-2, 2)]; });
        wash([...p, ...right.slice().reverse()], S.hour.shade, { raw: 1, alpha: 0.62 - o.far * 0.5 });
        const f = along(p), g = along(right);
        lay(f, (t) => g(Math.min(1, t + 0.2)), 2.5, 0.62, (t) => 0.92 - t * 0.55, { len: f.len, far: 0.2 + o.far * 0.7, sag: 1 });
        ink(p, 1.15 - depth * 0.25, { far: o.far * 0.7, straight: 1, a: 0.9 });
        // strata: short level breaks on the lit side, following the dip of the beds
        for (let i = 0; i < len / 9; i++) { const q = f(R(0.05, 0.9)); const l = R(4, 13); ink([[q[0] - 3, q[1] + 1], [q[0] - 3 - l * 0.5, q[1] + 1.2], [q[0] - 3 - l, q[1] + R(2, 5)]], R(0.35, 0.65), { far: o.far * 0.9 }); }
        if (depth < 2) { const m = depth ? 2 : 4; for (let i = 0; i < m; i++) { const q = f(0.14 + i * 0.19 + R(-0.05, 0.05)); spur(q[0] - 2, q[1], len * R(0.3, 0.5), width * 0.5, depth + 1); if (r() < 0.6) spur(q[0] + width * 0.55, q[1] + 8, len * R(0.25, 0.4), width * 0.36, depth + 1); } }
      };
      for (const [x, y] of peaks) spur(x, y, (o.base - y) * R(0.66, 0.86), (o.base - y) * R(0.2, 0.3), 0);
      // the lower walls: scree and alpine grass, thin, running up between the spurs
      { const g = ctx.createLinearGradient(0, o.base - 120, 0, o.base - 10); g.addColorStop(0, S.tone(win ? '#e6ebee' : '#c9cfa0') + '00'); g.addColorStop(1, S.tone(win ? '#d5dee4' : '#a9c08a')); ctx.globalAlpha = 0.85 - o.far; ctx.fillStyle = g; ctx.fillRect(-20, o.base - 120, W + 40, 130); ctx.globalAlpha = 1; }
      for (let i = 0; i < W * 0.5; i++) { const q = al(r()), d = Math.pow(r(), 0.8) * (o.base - q[1]), x = q[0], y = q[1] + d; if (Math.sin(x * 0.05) + Math.sin(x * 0.017 + y * 0.03) < -0.2) continue; const l = R(3, 10); ink([[x, y], [x + l * R(-0.5, -0.1), y + l * 0.5], [x + l * R(-0.8, -0.2), y + l]], R(0.3, 0.55), { far: 0.35 + o.far * 0.7 }); }
      for (let i = 0; i < o.more; i++) { const q = al((i + R(0.2, 0.8)) / o.more); spur(q[0], q[1], (o.base - q[1]) * R(0.35, 0.6), (o.base - q[1]) * R(0.09, 0.16), 1); }
    });
    ink(ridge, 0.95, { far: o.far * 0.7, straight: 1, a: 0.9, b: 0.9 });
    return ridge;
  };
  range({ ridge: [[-20, 278], [110, 264], [240, 254], [340, 242], [430, 264], [560, 238], [700, 256], [860, 244], [1010, 260], [1180, 233], [1330, 254], [1500, 228], [1720, 264]], base: 330, rough: 13, far: 0.55, more: 26 });
  range({ ridge: [[150, 344], [225, 303], [262, 282], [296, 253], [322, 227], [348, 236], [392, 252], [424, 236], [470, 268], [540, 289], [640, 299], [760, 282], [830, 252], [872, 262], [930, 243], [985, 276], [1090, 299], [1200, 289], [1290, 262], [1340, 240], [1392, 266], [1470, 285], [1600, 272], [1720, 291]], base: 372, rough: 11, far: 0.12, more: 52 });

  // the forest that climbs their feet, trees merged, only the upper edge counted out
  const foot = (y0, amp, far, h, col0, ph) => { const col = win ? mix(col0, '#c9d6dc', 0.42) : col0;
    const e = (x) => y0 - amp * (0.5 + 0.5 * Math.sin(x * 0.0072 + ph)) - amp * 0.35 * Math.sin(x * 0.019 + ph * 2);
    const p = []; for (let x = -5; x <= W + 5; x += 7) p.push([x, e(x)]);
    wash([...p, [W + 5, H], [-5, H]], col, { far });
    const lit = win ? '#f1f4f2' : mix(col, '#c3cf78', 0.5), deep = mix(col, '#1c3f48', 0.4);
    for (let row = 0; row < 13; row++) for (let x = -5 + R(0, 5); x < W; x += R(3.4, 7.2)) {
      const y = e(x) + 3 + row * 7.4 + R(-3, 3), hh = h * R(0.6, 1.25) * (1 + row * 0.05); if (y > H + 6) continue;
      if (row && Math.sin(x * 0.017 + row * 0.5 + ph) + Math.sin(x * 0.041 - row * 0.3) > 1.35) continue; // clearings
      wash([[x, y - hh], [x + hh * 0.12, y - hh * 0.45], [x + hh * 0.24, y + 1], [x - hh * 0.22, y + 1], [x - hh * 0.1, y - hh * 0.5]], col, { far }); wash([[x, y - hh], [x + hh * 0.13, y - hh * 0.45], [x + hh * 0.25, y + 1], [x + 0.4, y + 1]], deep, { far, alpha: 0.75 });
      if (r() < 0.6) wash([[x, y - hh], [x - hh * 0.09, y - hh * 0.5], [x - hh * 0.2, y]], lit, { far, alpha: 0.7 });
      if (r() < 0.75) ink([[x, y - hh], [x + 0.8, y - hh * 0.5], [x + hh * 0.2, y]], R(0.4, 0.75), { far: 0.12 + far, a: 0.4, b: 0.8, at: 0.8 });
    }
    return e;
  };
  foot(338, 34, 0.42, 9, '#5d8f79', 1.2);
  foot(374, 30, 0.25, 11, '#4d8263', 4);
  // mist lies in the valley in the morning
  if (hour === 'morning') for (const [x, y, w, h] of [[-40, 366, 520, 15], [420, 352, 480, 12], [860, 370, 560, 15], [1300, 356, 460, 12]]) { const p = []; for (let i = 0; i <= 18; i++) p.push([x + (w * i) / 18, y - h * Math.sin((i / 18) * Math.PI) * R(0.6, 1.1)]); for (let i = 18; i >= 0; i--) p.push([x + (w * i) / 18, y + h * 0.55 * Math.sin((i / 18) * Math.PI)]); wash(p, '#fff4e6', { raw: 1, alpha: 0.82, curve: 1 }); }
  return c;
}

// ---- one stone --------------------------------------------------------------------------------------------------------
// A skipping stone lies on the beach as one sees it from above and a little from the front: a dry matt face, a sharp or a worn edge,
// and under it the thickness, still wet from the lake. Each kind has its own outline and the sign by which one knows it.
const OUTLINE = {
  slate: [1, 0.96, 0.9, 0.93, 0.95, 0.9, 0.93, 1, 1.03, 0.97, 0.86, 0.86, 0.93, 0.97, 0.94, 0.95], tile: [1, 1.1, 1.04, 0.9, 0.86, 0.94, 1.1, 1.06, 0.95, 1.02, 1.06, 0.92, 0.84, 0.9, 1.08, 1.1],
  granite: [1, 0.98, 0.97, 0.98, 1, 1.02, 1, 0.97, 0.95, 0.96, 0.99, 1.01, 1, 0.98, 1, 1.01], sandstone: [1.02, 0.97, 0.92, 0.9, 0.92, 0.97, 1.02, 1.04, 1.03, 0.98, 0.92, 0.88, 0.89, 0.94, 0.99, 1.02],
  serpentine: [1.06, 0.98, 0.92, 0.94, 0.98, 0.98, 0.94, 0.9, 0.88, 0.9, 0.95, 0.98, 0.96, 0.92, 0.93, 1.01], limestone: [0.98, 1, 1.02, 1.02, 0.98, 0.94, 0.94, 0.98, 1, 0.97, 0.95, 0.98, 1.03, 1.04, 1, 0.97],
  gneiss: [1.03, 1.02, 0.95, 0.88, 0.9, 0.98, 1.04, 1.04, 0.98, 0.9, 0.88, 0.94, 0.99, 0.98, 0.95, 0.98], jasper: [1.08, 0.98, 0.9, 0.94, 1.06, 1.04, 0.92, 0.88, 0.96, 1.05, 1.02, 0.9, 0.86, 0.9, 1, 1.08] };
const CHIPS = { slate: [1.1, 3.75], tile: [2.4, 0.3, 5.2], granite: [], sandstone: [0.5], serpentine: [2.2], limestone: [1.7, 4.6], gneiss: [0.9], jasper: [1.4, 2.7, 5.6] };
export function pebble(S, x, y, w, h, kind, turn, lead) {
  const { ink, wash, R, r, clip, lay, ctx } = S; ctx.save(); ctx.translate(x, y); ctx.rotate(turn);
  const info = STONES.find((s) => s.id === kind), th = w * sizeOf(info).thick * 0.95, dn = [Math.sin(turn), Math.cos(turn)], n = 16, round = info.flat < 0.5, p = OUTLINE[kind].map((k, i) => { const a = (i / n) * 6.2832; return [Math.cos(a) * w * k, Math.sin(a) * h * k]; });
  const rim = S.curve([p[n - 1], ...p, p[0], p[1]], 4).slice(4, n * 4 + 5);
  const base = info.col, dark = mix(base, '#1f2738', 0.42), light = mix(base, '#fffdf2', 0.42);
  const down = (d, q = 1) => rim.map(([a, b]) => [a * q + dn[0] * d, b * q + dn[1] * d]), sun = S.hourName === 'evening';
  // the damp sand it lies in, then its shadow; in the evening that one is long
  if (lead) wash(down(th * 1.04, 1.1), '#8a7255', { alpha: 0.5 });
  for (const d of sun ? [0.3, 0.6, 0.9, 1.2] : [0.5]) { const cs = Math.cos(turn), sn = Math.sin(turn), X = (sun ? 0.85 : 0.45) * th * d + (sun ? w * 0.06 * d : w * 0.04), Y = th * 0.18; wash(down(th * 0.98).map(([a, b]) => [a + cs * X + sn * Y, b - sn * X + cs * Y]), '#4d3f42', { alpha: sun ? 0.3 : 0.6 }); }
  // the thickness: everything between the face and the foot, dark and wet, with the light of the sky along its middle
  const edgeCol = mix(base, '#1c2433', round ? 0.2 : 0.4), body = (q, c, a = 1) => { for (let d = th * q; d >= 0; d -= 0.8) wash(down(d, round ? 1 - 0.1 * (d / th) ** 2 : 1 - 0.035 * (d / th)), c, { alpha: a }); };
  body(1, mix(base, '#171d2b', 0.62)); body(0.8, edgeCol); body(round ? 0.55 : 0.34, mix(base, round ? '#8f8a88' : '#2c3442', round ? 0.12 : 0.2));
  if (round) { const f = down(th * 0.5, 0.95).filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.sin(a) > 0.35 && Math.cos(a) < 0.5; }); ink(f, th * 0.1, { straight: 1, color: S.tone(mix(base, '#ffffff', 0.35)) }); for (const q of [0.3, 0.62, 0.82]) ink(down(th * q, 1 - q * 0.08).filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.sin(a) > 0.1 && Math.cos(a) > -0.2; }), 0.7, { straight: 1 }); ink(down(th, 0.9).filter((_, i) => Math.sin((i / (n * 4)) * 6.283 + turn) > -0.05), 1.9, { straight: 1, a: 0.4, b: 0.7 }); }
  else { const f = down(th * 0.56, 0.985).filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.sin(a) > 0.2 && Math.cos(a) < 0.7; }); if (f.length > 3) { ink(f, th * 0.15, { straight: 1, color: S.tone(mix(base, '#f4fbff', 0.4)) }); ink(f.slice(2, 14).map(([a, b]) => [a - dn[0] * th * 0.02, b - dn[1] * th * 0.02]), th * 0.1, { straight: 1, color: S.tone('#fdfdf6') }); }
    for (const q of [0.36, 0.78]) { const e = down(th * q, 0.99).filter((_, i) => Math.sin((i / (n * 4)) * 6.283 + turn) > 0.12); if (e.length > 3) ink(e.map(([a, b]) => [a, b + R(-0.25, 0.25)]), 0.55, { straight: 1 }); }
    const foot = down(th, round ? 0.9 : 0.965).filter((_, i) => Math.sin((i / (n * 4)) * 6.283 + turn) > -0.05); ink(foot, lead ? 1.9 : 1.2, { straight: 1, a: 0.4, b: 0.7 }); }
  wash(rim, mix(base, '#1f2738', round ? 0.05 : 0.26)); // the rim of the face is still wet
  const dry = rim.map(([a, b]) => [a * 0.925 - dn[0] * th * 0.06, b * 0.9 - dn[1] * th * 0.06]); wash(dry, mix(base, '#efe9dc', 0.17));
  clip(rim, () => {
    const cs = Math.cos(-turn), sn = Math.sin(-turn), lx = -0.55 * cs - -0.6 * sn, ly = -0.55 * sn + -0.6 * cs; // to the light, in the stone's own frame
    if (round) wash(rim.map(([a, b]) => [a * 0.7 + lx * w * 0.16, b * 0.66 + ly * h * 0.2]), mix(base, light, 0.5));
    for (let i = 0; i < w * 1.6; i++) { const a = R(0, 6.283), q = Math.sqrt(r()) * 0.9, s = R(0.5, 1.7); ctx.globalAlpha = 0.4; ctx.fillStyle = S.tone(mix(base, r() < 0.6 ? '#fbf5e8' : '#2a3040', 0.3)); ctx.beginPath(); ctx.ellipse(Math.cos(a) * q * w, Math.sin(a) * q * h, s * 1.7, s * 0.7, 0, 0, 7); ctx.fill(); } ctx.globalAlpha = 1; // matt: a grain, no gloss
    const V = (pts, w0, c) => ink(pts, w0, { a: 0.5, b: 0.4, color: S.tone(c) });
    if (kind === 'slate') { // a quartz vein that closes on itself: a wishing stone
      const v = []; for (let i = 0; i <= 14; i++) { const t = i / 14; v.push([w * (-0.16 + 0.3 * Math.sin(t * 3)) + R(-0.6, 0.6), h * (-1.1 + 2.2 * t)]); } V(v, w * 0.13, '#f4f0e4'); ink(v.map(([a, b]) => [a + w * 0.06, b]), 0.6); V(v.map(([a, b]) => [a + w * 0.34 + b * 0.12, b]), w * 0.035, '#e9e6dc');
      for (let i = 0; i < w * 0.45; i++) { const a = R(-w, w), b = R(-h, h), l = R(3, 10); ink([[a, b], [a + l / 2, b + 0.4], [a + l, b + R(-0.5, 0.5)]], 0.4); }
    } else if (kind === 'tile') { for (let i = 0; i < w * 1.1; i++) { const a = R(-w, w), b = R(-h, h), s = R(0.4, 1.2); ctx.fillStyle = S.tone(S.pick(['#8e3f29', '#e59a72', '#f0c9a0', '#7a3524'])); ctx.beginPath(); ctx.ellipse(a, b, s * 1.3, s, R(0, 3), 0, 7); ctx.fill(); } V([[-w, h * 0.25], [0, h * 0.33], [w, h * 0.22]], h * 0.13, '#9c4a30'); ink([[-w, h * 0.34], [0, h * 0.41], [w, h * 0.3]], 0.6); // the groove where the next tile gripped
    } else if (kind === 'granite') { for (let i = 0; i < w * h * 0.16; i++) { const a = R(-w, w), b = R(-h, h), s = R(0.5, 1.7), g = R(0, 3); ctx.fillStyle = S.tone(S.pick(['#3a3940', '#3a3940', '#e7a897', '#fdf8ee', '#8c8892', '#fdf8ee'])); ctx.beginPath(); for (let q = 0; q < 5; q++) ctx.lineTo(a + Math.cos(g + q * 1.26) * s * R(0.7, 1.2), b + Math.sin(g + q * 1.26) * s); ctx.fill(); }
    } else if (kind === 'sandstone') { for (let i = -6; i <= 6; i++) { const b = (i / 6) * h * 1.1 + R(-1, 1), c = S.pick(['#b97b3d', '#efcf93', '#a9683a', '#e2b673']); V([[-w, b + 3], [-w * 0.3, b - 1.5], [w * 0.3, b + 1.5], [w, b - 2]], h * R(0.05, 0.14), c); } for (let i = 0; i < w * 0.9; i++) { ctx.fillStyle = S.inkFar(0.3); ctx.fillRect(R(-w, w), R(-h, h), 0.6, 0.6); }
    } else if (kind === 'serpentine') { for (let i = 0; i < 7; i++) { const a = R(-w, w * 0.6), b = R(-h, h); V([[a, b], [a + w * 0.22, b + R(-7, 7)], [a + w * 0.46, b + R(-4, 9)], [a + w * 0.75, b + R(-8, 8)]], R(1.2, 4), S.pick(['#8ec39a', '#235343', '#b9d9ac', '#1d4438'])); } V([[-w, -h * 0.3], [-w * 0.2, h * 0.1], [w * 0.5, h * 0.05], [w, h * 0.5]], 1, '#eef3dc');
    } else if (kind === 'limestone') { // the ammonite: a spiral, ribbed
      const X = w * 0.12, Y = h * 0.04, q = h * 0.62, sp = []; for (let i = 0; i <= 74; i++) { const a = i * 0.27, d = q * Math.exp(-a * 0.115); sp.push([X + Math.cos(a) * d * 1.08, Y + Math.sin(a) * d]); } wash(sp.slice(0, 24), '#c8b48c'); ink(sp, 1.1, { a: 1, b: 0.4, at: 0.05, straight: 1 }); for (let i = 0; i < 48; i++) { const a = i * 0.27, d = q * Math.exp(-a * 0.115), d2 = d * 0.56; ink([[X + Math.cos(a) * d * 1.06, Y + Math.sin(a) * d * 0.98], [X + Math.cos(a + 0.12) * (d + d2) / 2 * 1.08, Y + Math.sin(a + 0.12) * (d + d2) / 2], [X + Math.cos(a + 0.05) * d2 * 1.08, Y + Math.sin(a + 0.05) * d2]], 0.7, { a: 0.9, b: 0.3 }); }
    } else if (kind === 'gneiss') { for (let i = -5; i <= 5; i++) { const b = (i / 5) * h * 1.1; V([[-w, b + R(-4, 4)], [-w * R(0.3, 0.6), b + h * R(0.05, 0.24)], [w * R(-0.1, 0.1), b - h * R(-0.05, 0.16)], [w * R(0.35, 0.6), b + h * R(0, 0.2)], [w, b + R(-3, 3)]], h * R(0.03, 0.17), i % 2 ? '#f1ece2' : '#4c4857'); }
    } else if (kind === 'jasper') { V([[-w, h * 0.1], [-w * 0.2, -h * 0.25], [w * 0.4, -h * 0.05], [w, -h * 0.5]], h * 0.12, '#f3dcc6'); V([[-w * 0.2, -h * 0.25], [w * 0.1, h * 0.4], [w * 0.2, h]], h * 0.06, '#f3dcc6'); for (let i = 0; i < 9; i++) V([[R(-w, w), R(-h, h)], [R(-w, w), R(-h, h)]], 0.8, '#6d2420'); }
    // a few lines of shade towards the far corner, no more: the face is flat
    lay((t) => [w * (0.36 + t * 0.6), -h * 0.62 + t * h * 0.5], (t) => [w * (0.2 + t * 0.66), h * (0.96 - t * 0.5)], 3.4, 0.4, (t) => 0.1 + t * 0.4, { len: w * 0.6 });
    // chips: a bite out of the rim, its fresh face lighter than the weathered one
    for (const c of CHIPS[kind]) { const q = [-0.17, -0.05, 0.08, 0.16].map((d, i) => { const a = c + d, o = rim[Math.round((((a % 6.283) + 6.283) % 6.283) / 6.283 * n * 4)], k = i === 0 || i === 3 ? 1.02 : R(0.8, 0.88); return [o[0] * k, o[1] * k]; }); wash([q[0], q[1], q[2], q[3], [q[3][0] * 1.1, q[3][1] * 1.1], [q[0][0] * 1.1, q[0][1] * 1.1]], mix(base, '#fffaf0', 0.5)); ink(q, 0.9, { straight: 1, a: 0.7, b: 0.7 }); ink([q[1], [(q[1][0] + q[0][0] * 1.0) / 2 + 1, (q[1][1] + q[3][1]) / 2]], 0.5); }
  });
  { const bright = rim.filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.sin(a) > 0.25; }); if (!round && bright.length > 3) ink(bright.map(([a, b]) => [a * 0.985, b * 0.975]), 1, { straight: 1, color: S.tone(mix(base, '#ffffff', 0.7)) }); }
  if (round) { const up = rim.filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.sin(a) < 0.1; }); ink(up, 1, { straight: 1, a: 0.8, b: 0.8 }); } else ink(rim, lead ? 1 : 0.7, { straight: 1, a: 0.8, b: 0.8 });
  if (sun) ink(rim.filter((_, i) => { const a = (i / (n * 4)) * 6.283 + turn; return Math.cos(a) < -0.35; }).map(([a, b]) => [a * 0.97, b * 0.97]), 1.7, { straight: 1, color: '#ffe093' });
  ctx.restore();
}
export function stone(kind, hour, k = 3) {
  const i = STONES.findIndex((s) => s.id === kind), s = STONES[i], { c, S } = setup(104, 84, k * 1.5, hour, 100 + i); // half as fine again: the best throw shows its stone large
  const w = sizeOf(s).w; pebble(S, 50, 37, w, w * (s.flat < 0.5 ? 0.7 : 0.58), kind, [-0.18, 0.12, 0.2, -0.1, 0.22, -0.24, 0.08, -0.3][i], true);
  if (hour === 'night') { const q = c.getContext('2d'), m = document.createElement('canvas'); m.width = c.width; m.height = c.height; m.getContext('2d').drawImage(c, 0, 0); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'lighter'; q.globalAlpha = 0.16; q.drawImage(m, 0, 0); q.globalAlpha = 1; q.globalCompositeOperation = 'source-atop'; const l = q.createLinearGradient(0, 0, c.width * 0.8, c.height); l.addColorStop(0.1, 'rgba(218,222,224,.4)'); l.addColorStop(0.7, 'rgba(206,214,222,.1)'); q.fillStyle = l; q.fillRect(0, 0, c.width, c.height); } // moonlight, from the upper left like every light here
  return c;
}

// ---- the beach ----------------------------------------------------------------------------------------------------------
export const shore = (x) => 34 + 9 * Math.sin(x * 0.013 + 0.6) + 5 * Math.sin(x * 0.031) + Math.max(0, x - 640) ** 1.32 * 0.13; // where the water ends, from the picture's top
export function beach(hour, k = 3, win = false) {
  const { width: W, height: H } = LAKE.beach;
  const { c, ctx, S } = setup(W, H, k, hour, 5, win);
  const { ink, wash, R, r } = S;
  const line = []; for (let x = -10; x <= W + 10; x += 5) line.push([x, shore(x) + 1.6 * Math.sin(x * 0.11)]);
  const all = (d) => [...line.map(([a, b]) => [a, b + d]), [W + 10, H + 10], [-10, H + 10]];
  // stones seen through the shallows, then the lip of the water, wet sand, dry sand
  for (let i = 0; i < 150; i++) { const x = R(0, W * 0.86), d = R(1, 24), y = shore(x) - d; if (y > H) continue; const w = R(2.5, 7); ctx.save(); ctx.globalAlpha = 0.42 * (1 - d / 27); wash(blobAt(S, x, y, w, w * 0.45), S.pick(['#8d8a72', '#a99e7e', '#6f7a6c', '#b8a888'])); ctx.globalAlpha *= 1.3; ink([[x - w * 0.7, y + w * 0.3], [x, y + w * 0.46], [x + w * 0.8, y + w * 0.2]], 0.7); ctx.restore(); }
  if (win) { // ice: a thin flat pane frozen on to the shore, clear enough that the stones under it can still be told
    const wide = (a) => 17 + 5 * Math.sin(a * 0.0125 + 0.7) + 2 * Math.sin(a * 0.043), out = line.map(([a, b]) => [a, b - wide(a)]), pane = [...out, ...line.slice().reverse()]; wash(pane, '#d3e4e8', { alpha: 0.56 });
    S.clip(pane, () => { for (let i = 0; i < 13; i++) { const x = R(0, W * 0.9), y = shore(x) - R(3, 15), l = R(24, 80); ink([[x, y], [x + l * 0.5, y + (shore(x + l * 0.5) - shore(x)) + 0.4], [x + l, y + shore(x + l) - shore(x)]], R(0.6, 1.7), { a: 0.05, color: S.tone('#e2eff1') }); } // the sky in it
      for (let x = 60; x < W * 0.82; x += R(130, 240)) { const y = shore(x), l = R(26, 60); ink([[x, y - 1], [x + l * 0.45, y - 8], [x + l, shore(x + l) - R(13, 19)]], 0.8, { a: 0.6, color: S.tone('#ffffff') }); ink([[x + l * 0.45, y - 8], [x + l * 0.7, y - 7], [x + l * 1.1, shore(x + l) - 5]], 0.55, { a: 0.6, color: S.tone('#ffffff') }); } });
    ink(out.map(([a, b]) => [a, b + 1.3]), 0.7, { straight: 1, a: 0.6, b: 0.6, color: S.tone('#6f97a0') }); ink(out, 1.1, { straight: 1, a: 0.7, b: 0.7, color: S.tone('#ffffff') });
  }
  if (!win) wash(all(-2.6), '#fdfbef', { alpha: 0.95 }); wash(all(0.6), '#8d7a60'); wash(all(9), '#b29b78'); wash(all(22), '#cdb891'); wash(all(40), '#dcc9a2');
  ink(line.map(([a, b]) => [a, b + 0.8]), 0.9, { straight: 1, a: 0.8, b: 0.8 }); if (!win) ink(line.filter((_, i) => i % 2).map(([a, b]) => [a, b - 6 + Math.sin(a * 0.05) * 2]), 0.6, { a: 0.4, straight: 1 });
  // what is left of the last snow lies in the hollows between the stones: thick, rounded at the rim, blue where it turns from the light
  const DRIFT = win ? [[34, 214, 74, 17], [178, 238, 92, 13], [352, 230, 78, 14], [512, 241, 84, 11], [648, 206, 70, 16], [764, 236, 74, 13], [560, 84, 40, 8]].map(([x, y, w, h], j) => ({ x, y, w, h, p: Array.from({ length: 48 }, (_, i) => { const a = (i / 48) * 6.2832, k = 1 + 0.15 * Math.sin(a * 2 + j * 2.1) + 0.1 * Math.sin(a * 3 + j) + 0.05 * Math.sin(a * 5 + j * 3); return [x + Math.cos(a) * w * k, y + Math.sin(a) * h * k]; }) })) : [];
  for (const { x, y, w, h, p } of DRIFT) { const at = (d, q = 1, u = 0) => p.map(([a, b]) => [x + (a - x) * q - u, y + (b - y) * q + d]); wash(at(4.6, 1.015, -2), '#74675c', { alpha: 0.5 }); for (const d of [3.4, 2.4]) wash(at(d), '#93a8c4'); wash(at(1.2), '#c5d3e3'); wash(at(0, 0.985), '#eef1f1'); wash(at(-h * 0.1, 0.8, w * 0.04), '#fbfaf5');
    for (let i = 0; i < w * 0.8; i++) { const a = R(0, 6.283), q = Math.sqrt(r()) * 0.88, X = x + Math.cos(a) * w * q, Y = y + Math.sin(a) * h * q; ctx.fillStyle = S.tone(r() < 0.6 ? '#b4c5da' : '#ffffff'); ctx.beginPath(); ctx.ellipse(X, Y, R(0.4, 1.1), R(0.3, 0.6), 0, 0, 7); ctx.fill(); }
    for (let i = 0; i < 3; i++) { const X = x + R(-0.55, 0.2) * w, Y = y + R(-0.3, 0.5) * h; ink([[X, Y], [X + w * 0.16, Y + 1.6], [X + w * 0.34, Y + 0.4]], 1.6, { color: S.tone('#cfdae7') }); } }
  const inSnow = (x, y) => DRIFT.some((d) => ((x - d.x) / d.w) ** 2 + ((y - d.y) / d.h) ** 2 < 0.95);
  // gravel, laid row by row, the far ones first. A bed of sand stays bare where the good ones lie.
  const G = [];
  const calm = (x, y) => { const u = (x - 330) / 300, v = (y - 152) / 62; return u * u * u * u + v * v; };
  for (let y = 26; y < H + 12; y += 2.1) for (let i = 0; i < 44; i++) {
    const x = R(-10, W + 10), Y = y + R(-1, 1), d = Y - shore(x); if (d < 4) continue;
    if ((Y > 98 && Y < 172 && x > 396 && x < 576) || (Y > 112 && Y < 180 && x > 566 && x < 730)) continue; // here a word lies in the sand
    const q = calm(x, Y); if (q < 1 && r() > Math.max(0.012, (q - 0.55) * 0.9)) continue;
    const band = 0.55 + 0.45 * Math.sin(d * 0.085 + x * 0.004), w = (2 + d * 0.035) * R(0.7, 1.9) * (r() < 0.05 ? 2 : 1) * (q < 1 ? 0.6 : 1);
    if (r() > 0.35 + band * 0.5) continue;
    if (win && inSnow(x, Y) && (w < 5 || r() < 0.45)) continue; // only the big ones look out of the snow
    let ok = true; for (let j = G.length - 1; j >= 0 && j > G.length - 420; j--) { const g = G[j]; if (Math.abs(g[0] - x) < (g[2] + w) * 0.86 && Math.abs(g[1] - Y) < (g[2] + w) * 0.5) { ok = false; break; } }
    if (ok) G.push([x, Y, w, d]);
  }
  const cols = ['#c8b89a', '#a79f93', '#8d8b8a', '#d9cdb4', '#b08e6e', '#9aa09a', '#c39a7a', '#e6dcc6', '#7f8487', '#b9ab95'];
  for (const [x, y, w, d] of G) {
    const h = w * R(0.52, 0.72), p = blobAt(S, x, y, w, h), col = mix(S.pick(cols), '#4d4438', d < 12 ? 0.32 : 0), sx = w * 0.16;
    wash(p.map(([a, b]) => [a + sx * (hour === 'evening' ? 4.4 : 1), b + h * 0.3]), '#6f5d49', { alpha: 0.6 }); wash(p, col);
    wash(p.map(([a, b]) => [x + (a - x) * 0.6 - w * 0.16, y + (b - y) * 0.56 - h * 0.2]), mix(col, '#fffdf4', 0.45), { alpha: 0.85 });
    if (w > 5 && r() < 0.3) ink([[x - w * 0.6, y - h * 0.2], [x, y + h * R(-0.2, 0.2)], [x + w * 0.7, y - h * 0.1]], w * 0.16, { a: 0.8, b: 0.6, color: S.tone('#f7f2e4') });
    ink([[x + w * 0.96, y - h * 0.2], [x + w * 0.72, y + h * 0.66], [x, y + h * 0.99], [x - w * 0.75, y + h * 0.6]], 0.5 + w * 0.07, { a: 0.2, at: 0.4 });
    if (w > 4) { ink([[x - w * 0.95, y - h * 0.15], [x - w * 0.5, y - h * 0.86], [x + w * 0.3, y - h * 0.95]], 0.45); ink([[x + w * 0.7, y + h * 0.1], [x + w * 0.45, y + h * 0.6], [x - w * 0.1, y + h * 0.75]], 0.5); }
    if (win && w > 6.5 && y > 150 && r() < (inSnow(x, y) ? 0.6 : 0.3)) { const s = []; for (let i = 0; i <= 10; i++) { const a = Math.PI * (1.02 + 0.92 * (i / 10)); s.push([x + Math.cos(a) * w * 0.86, y - h * 0.12 + Math.sin(a) * h * 1.02 - 1.2]); } const low = S.curve(Array.from({ length: 5 }, (_, i) => [x + w * (0.84 - 1.68 * (i / 4)), y - h * (0.16 + (i % 2 ? 0.02 : 0.12) + 0.08 * Math.sin(i * 2.3 + x))]), 5); wash([...s, ...low.map(([a, b]) => [a, b + 1.5])], '#93a8c4'); wash([...s, ...low], '#f7f8f4'); ink(s, 0.6, { straight: 1, a: 0.5, b: 0.5 }); }
    else if (w > 7) ink([[x + w * 0.55, y - h * 0.05], [x + w * 0.32, y + h * 0.42], [x - w * 0.02, y + h * 0.54]], 0.45);
  }
  // sand: grains, close at the edges of the bed. And what the lake brought: a feather, a snail, a bleached twig.
  for (let i = 0; i < 520; i++) { const x = R(0, 700), y = R(80, H), q = calm(x, y); if (q > 1.05 || r() > q * 0.8 + 0.1) continue; ctx.fillStyle = S.inkFar(R(0.15, 0.5)); ctx.beginPath(); ctx.ellipse(x, y, R(0.35, 0.8), R(0.3, 0.5), 0, 0, 7); ctx.fill(); }
  twig(S, 770, 200); feather(S, 74, 96);
  return c;
}
const blobAt = (S, x, y, w, h) => { const n = 11, a0 = S.R(0, 6), p = []; for (let i = 0; i < n; i++) { const a = a0 + (i / n) * 6.283, k = S.R(0.9, 1.08); p.push([x + Math.cos(a) * w * k, y + Math.sin(a) * h * k]); } return S.curve([...p, p[0]], 3); };
function twig(S, x, y) { const { ink } = S; const main = [[x - 52, y + 13], [x - 20, y + 4], [x + 14, y + 3], [x + 50, y - 12]]; ink(main.map(([a, b]) => [a + 2, b + 4]), 4, { color: S.tone('#7a664e'), a: 0.4 }); ink(main, 5.4, { a: 0.6, b: 0.25, color: S.tone('#e3d8c2') }); ink([[x + 10, y + 3], [x + 24, y + 9], [x + 38, y + 8]], 3, { a: 1, b: 0.2, color: S.tone('#d3c6ac') }); ink(main.map(([a, b]) => [a, b + 2]), 1.1); ink([[x + 10, y + 5], [x + 24, y + 10.6], [x + 38, y + 9]], 0.8); for (let i = 0; i < 7; i++) { const a = x - 44 + i * 12; ink([[a, y + 9 - i * 2.2], [a + 6, y + 8 - i * 2.4], [a + 11, y + 7 - i * 2.4]], 0.45); } }
function feather(S, x, y) { const { ink, wash } = S; const q = [[x - 36, y + 12], [x - 10, y + 3], [x + 14, y - 1], [x + 40, y - 11]]; const al = S.along(S.curve(q, 8)); const up = [], lo = []; for (let i = 0; i <= 16; i++) { const t = 0.2 + i * 0.05, p = al(t), w = 7.5 * Math.sin(Math.min(1, (t - 0.17) * 1.25) * Math.PI) ** 0.6; up.push([p[0] - w * 0.25, p[1] - w]); lo.push([p[0] + w * 0.35, p[1] + w * 0.8]); } wash(lo.map(([a, b]) => [a + 2, b + 2]).concat(q), '#7a664e', { alpha: 0.5 }); wash([...up, ...lo.slice().reverse()], '#f2eee2'); wash([...up.slice(9), ...lo.slice(9).reverse()], '#5d6b7b'); for (let i = 0; i <= 40; i++) { const t = 0.2 + i * 0.019, p = al(t), u = Math.min(16, Math.round(i * 0.38)); ink([p, [p[0] + 3, p[1] - 4 * (u > 1 ? 1 : 0.4)], [up[u][0] + 2, up[u][1]]], 0.4); ink([p, [lo[u][0] + 1, lo[u][1] - 1]], 0.55); } ink(q, 1.3, { a: 1, b: 0.2, color: S.tone('#fffaf0') }); ink(q.map(([a, b]) => [a, b + 0.7]), 0.6, { a: 1 }); }

// Water lilies, two beds that share nothing: one round and open, one a long tongue with its flowers at the far end. In winter the same shallows carry ice.
export const lilies = (hour, k = 3, win = false) => (win ? floes(hour, k, 0) : bed(hour, k, 0)), lilies2 = (hour, k = 3, win = false) => (win ? floes(hour, k, 1) : bed(hour, k, 1));
function floes(hour, k, no) { // skins of new ice, broken and frozen together again, their rims pushed up white
  const { c, S } = setup(420, 130, k, hour, 60 + no), { ink, wash, R, r } = S, P = no ? [[96, 84, 70], [196, 64, 46], [270, 92, 62], [330, 58, 30], [160, 108, 28], [36, 58, 22]] : [[210, 62, 84], [96, 92, 44], [318, 84, 48], [128, 46, 26], [276, 110, 32], [374, 50, 18]];
  for (const [x, y, w] of P.sort((a, b) => a[1] - b[1])) { const n = 9 + Math.round(w / 12), p = []; for (let i = 0; i < n; i++) { const a = (i / n) * 6.283, q = R(0.78, 1.08); p.push([x + Math.cos(a) * w * q, y + Math.sin(a) * w * 0.24 * q]); }
    wash(p.map(([a, b]) => [a + 1, b + 3]), '#14474f', { alpha: 0.4 }); wash(p, '#d6e6ec', { alpha: 0.93 }); wash(p.map(([a, b]) => [x + (a - x) * 0.8 - w * 0.05, y + (b - y) * 0.74 - 1]), '#f4f7f5', { alpha: 0.9 }); ink([...p, p[0]], 0.8, { straight: 1, a: 0.9, b: 0.9 }); ink(p.filter(([, b]) => b > y - 1).sort((a, b) => a[0] - b[0]).map(([a, b]) => [a, b - 1.4]), 1.5, { straight: 1, color: S.tone('#ffffff') });
    for (let i = 0; i < w / 13; i++) { const a = R(0, 6.283); ink([[x + R(-0.2, 0.2) * w, y], [x + Math.cos(a) * w * 0.4, y + Math.sin(a) * w * 0.1], [x + Math.cos(a + 0.2) * w * 0.82, y + Math.sin(a + 0.2) * w * 0.19]], 0.5, { a: 0.5 }); } }
  return c;
}
function bed(hour, k, no) {
  const { c, S } = setup(420, 130, k, hour, no ? 91 : 77), { ink, wash, R, r } = S;
  const leaves = []; for (let i = 0; i < 500 && leaves.length < (no ? 21 : 27); i++) { const y = R(16, 116), x = no ? 30 + (y - 16) * 2.6 + R(0, 96) * (0.6 + 0.6 * r()) : 210 + R(-1, 1) * 190 * Math.sin(((y - 4) / 126) * 3.1), w = (11 + y * 0.115) * (no ? R(0.62, 1.32) : R(0.75, 1.2)); if (leaves.every((q) => Math.hypot((q.x - x) / 1.9, (q.y - y) / 0.72) > (q.w + w) * 0.5)) leaves.push({ x, y, w }); }
  leaves.sort((a, b) => a.y - b.y).forEach((q, i) => {
    const h = q.w * 0.36, a0 = R(0, 6.28), p = [[q.x + Math.cos(a0) * q.w * 0.12, q.y + Math.sin(a0) * h * 0.12]]; for (let j = 0; j <= 22; j++) { const a = a0 + 0.16 + (j / 22) * 5.96; p.push([q.x + Math.cos(a) * q.w * R(0.975, 1.02), q.y + Math.sin(a) * h * R(0.97, 1.03)]); }
    wash(p.map(([a, b]) => [a + 1.5, b + 3]), '#0e4a4c', { alpha: 0.45 }); wash(p, ['#6f9f4a', '#86b04f', '#5d9150'][i % 3]); S.clip(p, () => { wash([[q.x - q.w, q.y - h], [q.x + q.w * 0.5, q.y - h], [q.x - q.w * 0.3, q.y + h * 0.5], [q.x - q.w, q.y + h * 0.3]], '#b5cd6c', { alpha: 0.75 }); for (let j = 0; j < 11; j++) { const a = a0 + 0.4 + j * 0.54; ink([[q.x, q.y], [q.x + Math.cos(a) * q.w * 0.55, q.y + Math.sin(a) * h * 0.55 - 0.6], [q.x + Math.cos(a) * q.w * 0.95, q.y + Math.sin(a) * h * 0.95]], Math.sin(a) > -0.2 && Math.cos(a) > -0.5 ? 0.7 : 0.4, { a: 0.8 }); } if (i % 6 === 2) wash([[q.x + q.w * 0.4, q.y - 1], [q.x + q.w, q.y - h * 0.5], [q.x + q.w, q.y + h * 0.4]], '#c98a4a', { alpha: 0.7 }); });
    ink([...p, p[0]], 0.8, { straight: 1, a: 0.9, b: 0.9 }); ink(p.slice(2).filter(([a, b]) => (a - q.x) / q.w + (b - q.y) / h > 0.35), 1.7, { straight: 1 });
    if (no ? i === 1 || i === 3 || i === 11 : i === 5 || i === 13 || i === 20) { const X = q.x + q.w * 0.8, Y = q.y + 1, z = q.w * 0.5; for (const [n, l, col] of [[9, 1, '#f3dfe0'], [7, 0.72, '#fffaf2']]) for (let j = 0; j < n; j++) { const a = Math.PI * (0.02 + (0.96 * j) / (n - 1)), tx = X + Math.cos(a) * z * l * 1.15, ty = Y - Math.sin(a) * z * l * 1.05, nx = Math.sin(a) * z * 0.17, ny = Math.cos(a) * z * 0.17, f = [[X, Y], [(X + tx) / 2 + nx, (Y + ty) / 2 + ny], [tx, ty], [(X + tx) / 2 - nx, (Y + ty) / 2 - ny]]; wash(f, col); ink([...f, f[0]], 0.6, { straight: 1, a: 1, b: 1 }); } wash([[X - z * 0.25, Y], [X - z * 0.2, Y - z * 0.34], [X + z * 0.2, Y - z * 0.34], [X + z * 0.25, Y]], '#eebd3e'); for (const d of [-0.18, 0, 0.18]) ink([[X + d * z, Y], [X + d * z * 1.1, Y - z * 0.38]], 0.6); ink([[X - z * 1.1, Y + 1], [X, Y + 3], [X + z * 1.1, Y + 1]], 1.2); }
  }); return c;
}

// The near corner of a wide screen: a low stand of reeds, thin towards the open water. Only the computer loads it.
export function front(hour, k = 2, win = false) {
  const { c, S, T } = setup(640, 360, Math.min(k, 2), hour, 19, win), { ink, R } = S;
  for (const [x0, x1, h, n] of [[400, 470, 62, 7], [448, 600, 104, 30], [505, 606, 136, 34], [430, 600, 74, 26]]) T.reeds(x0, x1, 372, h * 1.25, n, { k: 2, cattail: 1 });
  for (let i = 0; i < 9; i++) { const x = R(350, 560), y = R(318, 348), l = R(26, 70); ink([[x, y], [x + l * 0.4, y + 1.2], [x + l, y]], R(0.7, 1.5), { a: 0.05, color: S.hour.lit }); }
  return c;
}

// ---- the map of the lake: the same shore from above, its houses set up in front view as surveyors drew them -----------------
function chart(hour, k, wide, win) {
  const C = wide ? CHART.wide : CHART.tall, { c, ctx, S, T } = setup(C.w, C.h, k, hour, 31, win), { ink, wash, R, r } = S, A = built(S, T), P = C.at, s = C.s;
  const moon = win && hour === 'night' ? { mul: [0.63, 0.68, 0.73], cast: '#8794a4', k: 0.12 } : {}; S.relight(moon); // full moon on snow: the land grey and light, the lake alone deep blue
  const wob = (m, q) => 1.5 * Math.sin(m * 0.1 + q) + 0.75 * Math.sin(m * 0.27 + q * 2.3) + 0.22 * Math.sin(m * 0.83 + q);
  // the shore as a closed line, clockwise from your feet: far bank, reeds at the end, near bank, beach
  const far = [], close = []; for (let m = 5; m <= 76; m += 1) far.push([m, 21.5 + wob(m, 1) + (m > 61 && m < 71 ? 1.6 * Math.sin(((m - 61) / 10) * 3.14) : 0) - Math.max(0, m - 70) ** 2 * 0.09]); for (let m = 76; m >= 5; m -= 1) close.push([m, -9 + wob(m, 5) + Math.max(0, m - 70) ** 2 * 0.09]);
  const bend = (A, B, out, q) => Array.from({ length: 21 }, (_, i) => { const t = ((i + 1) / 22) * Math.PI; return [(A[0] + B[0]) / 2 + out * Math.sin(t) + 0.35 * Math.sin(t * 5 + q), (A[1] + B[1]) / 2 + ((A[1] - B[1]) / 2) * Math.cos(t)]; });
  const L = [...far, ...bend(far.at(-1), close[0], 6.4, 1), ...close, ...bend(close.at(-1), far[0], -6.6, 3)];
  const rim = S.curve(L, 3).map(([m, a]) => P(m, a));
  const inset = (d) => { let p = rim; const n = p.length, turn = wide ? 1 : 1, out = []; for (let i = 0; i < n; i += 2) { const a = p[(i - 7 + n) % n], b = p[(i + 7) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; out.push([p[i][0] - ((b[1] - a[1]) / l) * d * turn, p[i][1] + ((b[0] - a[0]) / l) * d * turn]); } return out; };
  ctx.fillStyle = S.tone(win ? '#eef1f0' : '#a9c469'); ctx.fillRect(0, 0, C.w, C.h);
  // meadows of another green, their edges following the paths
  for (let i = 0; i < 26; i++) { const x = R(0, C.w), y = R(0, C.h), w = R(40, 120), h = w * R(0.3, 0.6), p = []; for (let j = 0; j < 9; j++) p.push([x + Math.cos(j * 0.7) * w * R(0.8, 1.1), y + Math.sin(j * 0.7) * h * R(0.8, 1.1)]); wash(p, S.pick(win ? ['#dbe4ea', '#f8f7f1', '#e3e9ec'] : ['#bdd07a', '#9dbb60', '#c7d584']), { alpha: 0.6, curve: 1 }); }
  // the beach: sand to the picture's edge, left bare for the words
  const sand = wide ? [[0, 0], ...Array.from({ length: 61 }, (_, i) => { const y = (C.h * i) / 60; return [338 - 46 * Math.cos((y - 520) * 0.0061) + 26 * Math.sin((y - 60) * 0.0042) + 4 * Math.sin(y * 0.031), y]; }), [0, C.h]] : [[0, C.h], ...Array.from({ length: 61 }, (_, i) => { const x = (C.w * i) / 60; return [x, 694 + 9 * Math.sin(x * 0.0085 + 0.4) + 3 * Math.sin(x * 0.034)]; }), [C.w, C.h]];
  if (win) wash(sand.map(([x, y]) => (wide ? [x && x + 7, y] : [x, y === C.h ? y : y - 6])), '#ffffff'); S.relight({}); wash(sand, '#dcc9a2'); S.relight(moon); ink(sand.slice(1, -1), 0.7, { straight: 1, a: 0.8, b: 0.8, far: 0.3 });
  // the stream, before the lake covers its mouth
  { const p = wide ? [P(66, 20), P(66.4, 27), P(64, 33), P(67, 40), P(65, 48)] : [P(66, 20), P(66.3, 28), P(63, 36), P(66, 46), P(64, 58)]; ink(p, s * 1.9, { a: 1, b: 0.6, at: 0.05, color: win && hour === 'night' ? '#1d3d6c' : S.tone('#3aa79c') }); for (const d of [-0.9, 0.9]) ink(p.map(([x, y]) => (wide ? [x + d * s, y] : [x, y + d * s])), 0.8, { a: 0.8, b: 0.5 }); }
  const lake = win && S.hourName === 'night' ? ['#1d3d6c', '#173461', '#122b55'] : S.hourName === 'night' ? ['#2c5080', '#1f4374', '#173766'] : S.hourName === 'evening' ? ['#e0a17c', '#c97f7c', '#a96d80'] : S.hourName === 'morning' ? ['#b9d6c0', '#8fc4b4', '#74b4aa'] : ['#79c2b4', '#46aca3', '#2f9f99'];
  wash(rim, '#5d5138', { alpha: 0.5 }); wash(rim, lake[0], { raw: 1 }); wash(inset(wide ? 26 : 13), lake[1], { raw: 1, curve: 0 }); wash(inset(wide ? 62 : 31), lake[2], { raw: 1 });
  // waterlining: the shore repeated inwards, each line finer and further off, as on every engraved chart
  S.clip(rim, () => { let d = 0; for (let i = 0; i < 8; i++) { d += (wide ? 3.6 : 2.3) + i * (wide ? 1.15 : 0.62); const p = inset(d); ink([...p, p[0]], 0.8 - i * 0.065, { straight: 1, a: 1, b: 1, far: i * 0.075 }); } });
  if (win) { const e = inset(wide ? 7 : 4); wash([...rim, rim[0], e[0], ...e.slice().reverse()], '#e4eef1', { alpha: hour === 'night' ? 0.55 : 0.8 }); ink([...e, e[0]], 0.6, { straight: 1, a: 1, b: 1 }); } // ice along the edge
  ink([...rim, rim[0]], 1.7, { straight: 1, a: 1, b: 1 });
  // fields that lie as the land lies: their long sides follow the shore, hedges stand between them, a path leads in from the track; haycocks where it was mown
  const hedges = [];
  { const field = (m0, m1, a0, a1, n, q) => { const sway = (m, a) => [m + (a - a0) * 0.16 * Math.sin(q), a + 1.1 * Math.sin(m * 0.16 + q) + 0.5 * Math.sin(m * 0.37 + q * 2)], G = (u, v) => { const e = v * (1 - 0.16 * Math.sin(u * 3.14 + q)); return P(...sway(m0 + (m1 - m0) * u + (v - 0.5) * 1.5 * Math.sin(q * 3), a0 + (a1 - a0) * e)); }, N = 14, side = (u, r0 = 0, r1 = 1) => Array.from({ length: N + 1 }, (_, i) => G(u, r0 + ((r1 - r0) * i) / N));
      const cuts = [0]; while (cuts.at(-1) < 1) cuts.push(Math.min(1, cuts.at(-1) + R(0.6, 1.4) / n)); if (1 - cuts.at(-2) < 0.3 / n) cuts.splice(-2, 1);
      const cols = win ? ['#e2e8ea', '#eef0ee', '#d5dee4', '#f4f3ee'] : ['#e2cf74', '#cddc88', '#b3c763', '#d8c668', '#9fbf5e', '#c9b45e'];
      for (let i = 1; i < cuts.length; i++) { const a = cuts[i - 1], b = cuts[i], L0 = side(a), L1 = side(b); wash([...L0, ...Array.from({ length: 7 }, (_, j) => G(a + ((b - a) * j) / 6, 1)), ...L1.slice().reverse(), ...Array.from({ length: 7 }, (_, j) => G(b - ((b - a) * j) / 6, 0))], cols[(i * 2 + Math.floor(q * 3)) % cols.length], { alpha: 0.95 }); const kind = win ? (i + Math.floor(q * 3)) % 3 : 9, f = Math.round((b - a) * n * 4); if (kind === 0) for (let j = 1; j < f; j++) for (const [x, y] of side(a + ((b - a) * j) / f, 0.03, 0.96).flatMap((p0, z, all) => (all[z + 1] ? [p0, [(p0[0] + all[z + 1][0]) / 2, (p0[1] + all[z + 1][1]) / 2]] : [p0]))) { if (r() < 0.24) continue; for (const d of [-1.3, 0.4, 1.9]) ink([[x + d, y + 1.6], [x + d + R(-0.5, 0.5), y - R(1.4, 3.4)]], 0.9, { a: 0.9, color: S.tone(S.pick(['#b8964f', '#9d7f45', '#cfae6a'])) }); } // stubble
        else if (kind === 1) for (let j = 1; j < f * 1.5; j++) { const s0 = side(a + ((b - a) * j) / (f * 1.5), 0.02, 0.97); for (let z = 0; z < s0.length - 1; z++) if (r() < 0.84) ink([s0[z], s0[z + 1]], wide ? 2.3 : 1.6, { a: 0.4, b: 0.3, color: S.tone(S.pick(['#8fae78', '#7fa06c', '#a5bd8b'])) }); } // winter rye, green under the thaw
        else for (let j = 1; j < f; j++) ink(side(a + ((b - a) * j) / f, R(0.02, 0.09), R(0.9, 0.98)), win ? 1.8 : 0.5, { a: 0.5, far: 0.2, straight: 1, ...(win ? { color: S.tone('#b9c9dc') } : {}) }); ink(L1, 0.8, { straight: 1, a: 0.6, b: 0.6 }); }
      const round = [...Array.from({ length: 30 }, (_, j) => G(j / 30, 0)), ...side(1), ...Array.from({ length: 30 }, (_, j) => G(1 - j / 30, 1)), ...side(0).reverse()]; round.forEach((p, i) => { if (i % 2 && r() < 0.8) hedges.push([p[0] + R(-1.5, 1.5), p[1] + R(-1.5, 1.5)]); }); };
    if (!wide) { field(30, 46, 47, 60, 6, 0.6); field(53, 62, 47, 60, 4, 2.1); field(24, 38, -14.6, -24, 5, 1.2); } else { field(5, 19, -15.6, -30, 5, 0.7); field(21, 29, -16.4, -30, 3, 2.4); field(44, 61, -15.4, -30, 7, 1.5); }
    const way = S.curve((wide ? [[3, -13.6], [12, -14], [20, -14.6], [20.4, -21], [19.6, -30]] : [[50, 44.6], [49.4, 48], [50, 54], [49, 62]]).map(([m, a]) => P(m, a)), 8), way2 = wide ? S.curve([[20, -14.6], [31, -13.4], [43, -13.6], [54, -13.4], [66, -14.6], [74, -19], [80, -30]].map(([m, a]) => P(m, a)), 8) : null; for (const w of [way, way2]) if (w) { ink(w, wide ? 5 : 3.4, { a: 1, b: 1, color: S.tone(win ? '#cbd5dc' : '#e6d6a6') }); ink(w.map(([x, y]) => (wide ? [x, y + 2.4] : [x + 1.7, y])), 0.6, { a: 1, b: 1, straight: 1 }); }
    const tr = wide ? S.curve([[312, 226], [390, 196], [470, 158], [580, 146], [700, 143], [810, 148], [900, 150], [990, 160], [1048, 196], [1094, 246], [1112, 270]], 8).concat(S.curve([[1210, 270], [1240, 256], [1300, 226], [1400, 194], [1500, 160]], 8)) : S.curve([[-1, 27], [6, 26], [12, 25.4], [18, 26], [26, 26.4], [36, 25.8], [46, 26.6], [56, 25.6], [63, 26], [70, 27], [80, 30], [90, 33]].map(([m, a]) => P(m, a + 19)), 8); ink(tr, wide ? 7 : 5, { a: 1, b: 1, color: S.tone(win ? '#cbd5dc' : '#e6d6a6') }); for (const d of [-1, 1]) ink(tr.map(([x, y]) => (wide ? [x, y + d * 3.4] : [x + d * 2.5, y])), 0.7, { a: 1, b: 1, straight: 1 });
    if (!win && wide) for (let i = 0; i < 7; i++) { const [x, y] = P(36 + (i % 4) * 2.4 + R(-0.5, 0.5), 34.5 + (i > 3 ? 2.6 : 0) + R(-0.4, 0.4)); const h = wide ? 11 : 8; wash([[x - h * 0.5, y], [x - h * 0.34, y - h * 0.7], [x, y - h], [x + h * 0.36, y - h * 0.66], [x + h * 0.5, y]], '#dcc067', { curve: 1 }); ink([[x, y - h], [x + h * 0.36, y - h * 0.6], [x + h * 0.5, y]], 1); for (let j = 0; j < 4; j++) ink([[x + R(-2, 3), y - h * 0.8], [x + R(-3, 4), y - 1]], 0.5); } }
  // land behind the shores: tufts, then trees, each standing on its own foot, upper ones first
  for (let i = 0; i < (wide ? 420 : 240); i++) { const x = R(0, C.w), y = R(0, C.h); if (inLake(rim, x, y, 5) || inside(sand, x, y)) continue; T.grass(x, y, 3.4, 3, 0.2); }
  const spots = []; const plant = (m0, m1, a0, a1, n, kind, h) => { for (let i = 0; i < n; i++) { const [x, y] = P(R(m0, m1), R(a0, a1)); spots.push({ x, y, h: h * R(0.75, 1.25), kind }); } };
  const z = wide ? 1.35 : 0.92, near = wide ? 9 : 5;
  if (wide) { plant(-3, 15, 27, 36, 40, 's', 46); plant(23, 27.5, 25, 36, 12, 's', 46); plant(69, 90, 26, 37, 42, 's', 46); plant(84, 93, -20, 26, 46, 's', 44); plant(30, 43, 34, 37, 9, 's', 34); plant(55, 63, 31, 36, 7, 'l', 34); plant(6, 80, -28, -14, 64, 'l', 34); plant(30, 90, -29, -15, 50, 's', 40); }
  else { plant(0, 13, 26, 52, 32, 's', 30); plant(13, 18, 41, 52, 6, 's', 28); plant(23.5, 26, 30, 52, 11, 's', 28); plant(69, 98, 24, 52, 56, 's', 31); plant(87, 98, -34, 24, 48, 's', 30); plant(30, 63, 45, 52, 14, 's', 26); plant(6, 86, -34, -13.4, 118, 's', 28); plant(6, 86, -34, -13, 52, 'l', 23); }
  const q = C.q, names = Object.values(C.things).map((t) => (t[2] === 'right' ? [t[1][0] - 32, t[1][1]] : t[1])); // front views, each on its own foot, its name beside it
  for (const [kind, [foot]] of Object.entries(C.things)) if (foot) spots.push({ x: foot[0], y: foot[1], kind, big: 1 });
  for (const [x, y] of hedges) spots.push({ x, y: y + 3, h: wide ? R(9, 17) : R(6, 11), kind: r() < 0.06 ? 'l' : 'h' });
  const fields = wide ? [[4, 30, -31, -13], [43, 63, -31, -13]] : [[29, 64, 46, 61], [23, 39, -25, -13.6]], tilled = (p) => fields.some(([a, b, d, e]) => { const A = P(a, d), B = P(b, e), n = 6; return p.x > Math.min(A[0], B[0]) - n && p.x < Math.max(A[0], B[0]) + n && p.y > Math.min(A[1], B[1]) - 2 && p.y < Math.max(A[1], B[1]) + p.h * 0.8; });
  if (win) { // the land in snow is not empty: drifts with a blue lee side, a hare's track, a fox's, wood stacked for the stove
    const open = (x, y) => !inLake(rim, x, y, 12) && !inside(sand, x, y - 6) && !(wide ? y > 150 && y < 300 && x < 1330 : x > 100 && x < 250 && y > 190) && !tilled({ x, y, h: 0 });
    for (let i = 0, n = 0; i < 400 && n < (wide ? 46 : 34); i++) { const x = R(0, C.w), y = R(0, C.h), l = R(26, 74) * (wide ? 1.2 : 0.8), h = l * R(0.07, 0.13); if (!open(x, y) || !open(x + l, y)) continue; n++; const up = [], lo = []; for (let j = 0; j <= 12; j++) { const u = j / 12; up.push([x + l * u, y - h * Math.sin(u * 3.14) * (1 + 0.3 * Math.sin(u * 7 + i))]); lo.push([x + l * u, y + h * 0.75 * Math.sin(u * 3.14) ** 1.5]); } wash([...up, ...lo.reverse()], '#c4d3e5', { alpha: 0.65 }); ink(up, 1.1, { a: 0.1, color: S.tone('#ffffff') }); ink(up.slice(5).map(([a, b]) => [a, b + 1.6]), 0.5, { far: 0.45 }); }
    const track = (pts, hare) => { const al = S.along(S.curve(pts, 8)), gap = hare ? 10 : 5.4; for (let d = 4; d < al.len; d += gap) { const [x, y] = al(d / al.len), [a, b] = al((d + 2) / al.len), l = Math.hypot(a - x, b - y) || 1, ux = (a - x) / l, uy = (b - y) / l; if (!open(x, y)) continue; for (const [f, s] of hare ? [[0, 0], [2.4, 0.2], [5, 1.5], [5, -1.5]] : [[0, (Math.round(d / gap) % 2) * 1.6 - 0.8]]) { ctx.fillStyle = S.tone('#8296b0'); ctx.beginPath(); ctx.ellipse(x + ux * f - uy * s, y + uy * f + ux * s, hare && f > 4 ? 1.5 : 1.05, 0.9, Math.atan2(uy, ux), 0, 7); ctx.fill(); } } };
    if (wide) { track([[1330, 640], [1290, 720], [1236, 752], [1190, 748]], 1); track([[620, 30], [740, 96], [880, 70], [1000, 110], [1090, 60]], 1); track([[1420, 330], [1480, 420], [1430, 560], [1500, 700], [1440, 860]], 0); track([[430, 120], [540, 60], [640, 110]], 0); }
    else { track([[500, 620], [540, 560], [505, 480], [560, 400]], 1); track([[330, 40], [400, 66], [470, 110], [520, 210], [500, 300]], 0); track([[90, 660], [150, 620], [110, 540]], 1); }
    for (const [x, y] of wide ? [[700, 112], [1262, 700], [520, 700]] : [[492, 584], [146, 648], [486, 150]]) { const z = wide ? 1 : 0.7, n = 6; for (let j = 0; j < 4; j++) for (let i = 0; i < n - (j === 3 ? 1 : 0); i++) { const X = x + (i * 5.2 + (j % 2) * 2.6) * z, Y = y - j * 4.4 * z, e = []; for (let q = 0; q <= 8; q++) e.push([X + Math.cos(q * 0.785) * 2.7 * z, Y + Math.sin(q * 0.785) * 2.5 * z]); wash(e, S.pick(['#c39a68', '#b48858', '#d3ae7c'])); ink(e, 0.6, { straight: 1, a: 1, b: 1 }); } A.cap([x - 3 * z, y - 15.6 * z], [x + 30 * z, y - 15.6 * z], 3.4 * z); }
  }
  const free = (p) => p.big || p.kind === 'h' || (!tilled(p) && !inLake(rim, p.x, p.y, near) && !inside(sand, p.x, p.y) && !names.some(([x, y]) => Math.abs(x - p.x) < 44 && p.y > y - 12 && p.y - p.h < y + 12) && !(!wide && p.x > 470 && [20, 40, 60].some((m) => Math.abs(P(m, 0)[1] - p.y + p.h * 0.4) < p.h * 0.5 + 12)) && !(wide && [20, 40, 60].some((m) => Math.abs(P(m, 0)[0] - p.x) < 40 && p.y - p.h < 730 && p.y > 690)) && !spots.some((o) => o.big && Math.abs(o.x - p.x) < (wide ? 100 : 62) && p.y - o.y > (wide ? -96 : -60) && p.y - o.y < (wide ? 40 : 34)));
  for (const p of spots.filter(free).sort((a, b) => a.y - b.y)) {
    if (p.kind === 'h') { if (win) { ink([[p.x - 3, p.y], [p.x, p.y - p.h * 0.5], [p.x + 3, p.y]], 3, { color: S.tone('#8d8378') }); ink([[p.x - 4, p.y - p.h * 0.3], [p.x, p.y - p.h * 0.6], [p.x + 4, p.y - p.h * 0.3]], 1.8, { color: S.tone(SNOW) }); } else { wash(blobAt(S, p.x + 1.4, p.y - p.h * 0.24, p.h * 0.52, p.h * 0.34), '#3f6a3d'); wash(blobAt(S, p.x, p.y - p.h * 0.36, p.h * 0.42, p.h * 0.3), S.pick(['#6d9a49', '#7fa850', '#5b8a45'])); ink([[p.x - p.h * 0.3, p.y - p.h * 0.1], [p.x + p.h * 0.2, p.y + p.h * 0.04], [p.x + p.h * 0.5, p.y - p.h * 0.3]], 0.7); } }
    else if (p.kind === 's') T.spruce(p.x, p.y, p.h, { detail: 0.55, tier: 4.6, far: 0.05, kind: S.pick([0, 0, 1, 2, 3, 4]) }); else if (p.kind === 'l') T.leafy(p.x, p.y, p.h, { detail: 0.8 });
    else { ctx.save(); ctx.translate(p.x, p.y); ctx.scale(q, q);
      if (p.kind === 'jetty') { ctx.scale(0.86, 0.86); A.jetty(0, 0, 116); A.boat(wide ? 120 : 118, 5, 100); } if (p.kind === 'boathouse') A.boathouse(-69, 12, 138); if (p.kind === 'willow') T.willow(0, 6, 128); if (p.kind === 'hayrack') A.hayrack(-75, 0, 150, 92); if (p.kind === 'church') { ctx.scale(0.82, 0.82); A.church(-84, 0); } if (p.kind === 'heron') { ctx.scale(wide ? 1.2 : 1.9, wide ? 1.2 : 1.9); A.heron(0, 0, 1); } if (p.kind === 'bridge') { ctx.scale(0.86, 0.86); A.bridge(-107, 8, 214); }
      ctx.restore(); }
  }
  // reeds at the far end
  for (let i = 0; i < 9; i++) { const [x, y] = P(R(76, 81), R(-6, 15)); T.reeds(x - 9, x + 9, y, wide ? 24 : 15, 13, { k: 0.7, cattail: 1 }); }
  // gravel along your own shore
  S.relight({});
  for (let i = 0; i < (wide ? 420 : 330); i++) { const [x, y] = wide ? P(R(-3.4, 1.2), R(-26, 24)) : P(R(-2.6, 1.2), R(-34, 46)); if (inLake(rim, x, y, 4) || !inside(sand, x, y)) continue; const w = R(1.4, 4); wash(blobAt(S, x + 0.6, y + 0.9, w, w * 0.66), '#6f5d49', { alpha: 0.5 }); wash(blobAt(S, x, y, w, w * 0.66), S.pick(['#c8b89a', '#a79f93', '#8d8b8a', '#e6dcc6', '#b08e6e'])); ink([[x + w, y], [x + w * 0.4, y + w * 0.6], [x - w * 0.5, y + w * 0.55]], 0.6); }
  return c;
}
const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < ((p[j][0] - p[i][0]) * (y - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
const inLake = (p, x, y, d) => inside(p, x, y) || p.some(([a, b]) => Math.hypot(a - x, b - y) < d);
export const map = (hour, k = 3, win = false) => chart(hour, k, false, win);
export const mapwide = (hour, k = 2, win = false) => chart(hour, Math.min(k, 2), true, win);
export function icon(k = 512) {
  const { c, ctx, S } = setup(100, 100, k / 100, 'day', 9), { ink } = S; ctx.fillStyle = '#2f9f99'; ctx.fillRect(0, 0, 100, 100);
  for (const [rx, w] of [[46, 2.4], [35, 2.8], [24, 3.2]]) for (const [col, d, q] of [['#eafff2', 0, 1], ['#14474b', 2.4, 0.8]]) { const p = []; for (let i = 0; i <= 40; i++) { const a = 0.1 + (i / 40) * 6.1; p.push([50 + Math.cos(a) * rx, 66 + d + Math.sin(a) * rx * 0.42]); } ink(p, w * q, { straight: 1, a: 0.3, b: 0.2, color: col }); }
  ctx.translate(49, 42); pebble(S, 0, 0, 31, 19, 'slate', -0.22, true); return c;
}
