// The lake's surface, drawn anew in every frame with the same burin as the plates: level lines that swell and run out,
// rings that widen, the thin sheets and drops that a stone throws up.
const h2 = (a, b) => { let t = (a * 374761393 + b * 668265263) | 0; t = Math.imul(t ^ (t >>> 13), 1274126177); return ((t ^ (t >>> 16)) >>> 0) / 4294967296; };

export const WATER = {
  morning: { top: '#d9d9bd', mid: '#8fc0b2', low: '#4b8f8b', ink: '74,61,60', lit: '255,247,226', tint: '#a9cdbd', sky: 'rgba(247,236,205,.3)', fade: 0.42 },
  day: { top: '#79c2b4', mid: '#2f9f99', low: '#1b7079', ink: '20,52,58', lit: '240,255,240', tint: '#3aa79c', sky: 'rgba(158,214,226,.27)', fade: 0.5 },
  evening: { top: '#f0b06f', mid: '#c97f7c', low: '#6a4a78', ink: '51,28,60', lit: '255,222,160', tint: '#cf8577', sky: 'rgba(255,190,132,.27)', fade: 0.4 },
  night: { top: '#2c5080', mid: '#17386a', low: '#0c2148', ink: '6,14,38', lit: '196,216,238', tint: '#1b3d70', sky: 'rgba(92,134,192,.27)', fade: 0.42 },
};

// One swelling stroke, level, from x0 to x1.
const lens = (g, x0, x1, y, w) => { const m = x0 + (x1 - x0) * 0.42; g.moveTo(x0, y); g.quadraticCurveTo(m, y - w, x1, y); g.quadraticCurveTo(m, y + w * 0.6, x0, y); };

export function lines(g, view, t, ink) {
  // Rows stand close at the far bank and open out towards you; one still belt stays almost bare for the words.
  let y = view.far + 3, i = 0;
  const dark = new Path2D(), soft = new Path2D(), lit = new Path2D();
  while (y < view.bottom) {
    const s = view.scale(y), k = (y - view.far) / 200, gap = 2.6 + k * 7.5;
    const cell = 1.5 + h2(i, 3) * 2.2 + k, a = Math.floor((view.left(y)) / cell) - 1, b = Math.ceil((view.right(y)) / cell) + 1;
    const still = y > view.still[0] && y < view.still[1] ? 0.12 : 1;
    const many = (k < 0.55 ? 0.74 - k * 0.55 : 0.36) * still;
    for (let j = a; j <= b; j++) {
      const p = h2(i, j);
      if (p > many) continue;
      const q = h2(j, i + 77), at = (j + h2(i + 5, j) * 0.6) * cell + Math.sin(t * 0.35 + i * 1.7 + j) * 0.05;
      const breath = 0.72 + 0.28 * Math.sin(t * (0.5 + q * 0.7) + q * 40);
      const len = cell * (0.25 + q * 0.75) * breath, x0 = view.x(at, s), x1 = view.x(at + len, s);
      const yy = y + (h2(j, i) - 0.5) * gap * 0.8 + Math.sin(t * 0.9 + j * 2 + i) * 0.35 * (0.4 + k);
      lens(q > 0.8 ? lit : q > 0.42 ? soft : dark, x0, x1, yy, (0.55 + Math.min(k, 1.3) * 1.1) * (0.6 + p));
    }
    y += gap; i += 1;
  }
  g.fillStyle = `rgba(${ink.ink},.62)`; g.fill(dark); g.fillStyle = `rgba(${ink.ink},.32)`; g.fill(soft); g.fillStyle = `rgba(${ink.lit},.72)`; g.fill(lit);
}

// The near water is not flat: long swells pass, one flank full of sky, the other looking down into the lake.
export function swell(g, view, t, ink) {
  const sky = new Path2D(), deep = new Path2D();
  for (let i = 0; i < 7; i++) {
    const y = 566 + i * i * 3.4 + i * 26 + Math.sin(t * 0.32 + i * 1.9) * 3, s = view.scale(y), cell = 9, a = Math.floor(view.left(y) / cell) - 1, b = Math.ceil(view.right(y) / cell);
    for (let j = a; j <= b; j++) { const q = h2(i + 40, j), at = (j + q * 0.7) * cell + Math.sin(t * 0.2 + i * 2 + j) * 0.5, l = 4.5 + q * 6.5, x0 = view.x(at, s), x1 = view.x(at + l, s), w = (3.2 + i * 1.5) * (0.75 + 0.25 * Math.sin(t * 0.5 + q * 30)); lens(sky, x0, x1, y, w); lens(deep, x0 + l * s * 0.12, x1 + l * s * 0.1, y + w * 0.95, w * 1.15); }
  }
  g.fillStyle = `rgba(${ink.ink},.13)`; g.fill(deep); g.fillStyle = ink.sky; g.fill(sky);
}
// Light on the water below a sun, a moon or a window: level flakes that will not stay together.
export function glitter(g, list, t, col) {
  g.fillStyle = col; g.beginPath();
  for (const { x, y0, y1, w, k = 1 } of list) for (let i = 0, y = y0; y < y1; i++, y += 3 + 4.4 * h2(i, 5) + i * 0.1) { if (h2(i, 9) < 0.16) continue; const o = 0.55 + 0.9 * ((y - y0) / (y1 - y0)), s = w * o * (0.25 + 0.9 * h2(i, 11)) * (0.45 + 0.55 * Math.abs(Math.sin(i * 2.1 + t * 0.9 + x * 0.01))) * k, X = x + (h2(i, 13) - 0.5) * w * o * 1.3 + Math.sin(i * 1.3 + t * 0.6) * (1 + i * 0.12); g.moveTo(X - s, y); g.quadraticCurveTo(X, y - 1.7, X + s, y); g.quadraticCurveTo(X, y + 1.2, X - s, y); }
  g.fill();
}

// Rings of one touch. The front of each is drawn heavier than its back; a pale line lies inside every dark one.
export function rings(g, x, y, s, age, force, ink, base = 0.1) { // base: where the first ring starts, outside the stone
  const life = 5 + force * 4; if (age > life) return;
  const fade = Math.pow(1 - age / life, 1.3), n = 2 + Math.round(force * 2);
  for (let i = 0; i < n; i++) {
    const r = (base + (age * (0.42 + force * 0.12)) / (1 + age * 0.12) - i * (0.16 + age * 0.045)) * s; if (r < 2) continue;
    const a = fade * (1 - i * 0.2), w = 0.5 + 1.5 * fade * (0.5 + force * 0.5);
    for (const [col, dr, k] of [[ink.lit, 2.2, 0.85], [ink.ink, 0, 0.75]]) {
      const R = Math.max(1, r - dr);
      g.strokeStyle = `rgba(${col},${a * k})`;
      g.lineWidth = w * (dr ? 0.9 : 1.15); g.beginPath(); g.ellipse(x, y, R, R * 0.21, 0, 0.25 + i * 0.3, 2.75 - i * 0.1); g.stroke();
      g.lineWidth = w * 0.5; g.beginPath(); g.ellipse(x, y, R, R * 0.21, 0, 3.3 + i * 0.12, 6.1 - i * 0.25); g.stroke();
    }
  }
}

// What a touch throws up: a low curved sheet at the front edge and drops that fly on with the stone.
export function burst(hit, last) {
  const v = Math.max(0.2, Math.min(1, (hit.speed * Math.sin((Math.max(6, hit.steep) * Math.PI) / 180)) / 5)), n = Math.round((last ? 24 : 9) + v * 16), drops = [];
  for (let i = 0; i < n; i++) {
    const q = h2(i, Math.round(hit.x * 100)), p = h2(i + 50, Math.round(hit.x * 100)), side = q * 2 - 1;
    drops.push({ vx: last ? side * 1.1 : 0.5 + hit.speed * 0.12 * p + side * 0.8, vz: side * 0.5, vy: (last ? 1.6 + 2.3 * p * (1 - Math.abs(side) * 0.6) : 0.9 + 2 * p) * (0.55 + v * 0.65), s: 0.8 + 1.9 * h2(i + 9, i) * (0.6 + v * 0.5) });
  }
  return { v, last, drops };
}
export function spray(g, b, x, y, s, age, ink) {
  if (age > 1.1) return;
  const up = s * 1.9, body = new Path2D(), edge = new Path2D();
  // the fan: thin tongues of water thrown low and forward, a few back, each torn off at its tip; the last touch also sends one up
  const k = age / 0.62;
  if (k < 1) {
    const reach = (b.last ? 30 : 26 + b.v * 34) * (1 - (1 - k) ** 2.4), fall = k * k, n = b.last ? 11 : 12;
    for (let i = 0; i < n; i++) {
      const q = h2(i, 7 + Math.round(b.v * 50)), back = b.last ? i % 2 : i > 8, e = b.last ? 0.75 + q * 0.75 : back ? 0.5 + q * 0.5 : 0.12 + (i / 9) * 0.72 + q * 0.08, l = reach * (b.last ? 0.6 + q * 0.6 : back ? 0.36 : 1.1 - (i / 9) * 0.45 + q * 0.2), d = back ? -1 : 1;
      const x0 = x + d * (6 + q * 13), tx = x0 + d * Math.cos(e) * l, ty = y - Math.sin(e) * l + fall * l * 0.42, mx = x0 + d * Math.cos(e) * l * 0.5, my = y - Math.sin(e) * l * 0.72 + fall * 3, w = (1.5 + q * 1.7) * (1 - k * 0.6);
      body.moveTo(x0 - w * 2, y + 1.4); body.quadraticCurveTo(mx, my - w * 0.5, tx, ty); body.quadraticCurveTo(mx + d * w, my + w * 1.1, x0 + w * 2, y + 1.4); body.closePath();
      if (i % 3 === 0) { edge.moveTo(x0 + w, y); edge.quadraticCurveTo(mx + d * w, my + w * 1.5, tx, ty + 0.8); }
    }
    const f = 15 + reach * 0.42; body.moveTo(x - f * 0.7, y + 1.5); body.quadraticCurveTo(x, y - 4 * (1 - k), x + f, y + 1.5); body.quadraticCurveTo(x, y + 4.6, x - f * 0.7, y + 1.5);
    if (b.last) { const h = 46 * Math.sin(Math.min(1, k * 1.15) * 3.14); body.moveTo(x - 4, y); body.quadraticCurveTo(x - 1.2, y - h * 0.5, x + 1, y - h); body.quadraticCurveTo(x + 2, y - h * 0.5, x + 4.4, y); body.closePath(); }
  }
  for (const d of b.drops) {
    const px = x + d.vx * age * s, h = d.vy * age - 4.9 * age * age; if (h < 0) continue;
    const py = y - h * up + d.vz * age * s * 0.3, vx = d.vx * s, vy = -(d.vy - 9.8 * age) * up, l = Math.hypot(vx, vy) || 1, q = Math.min(6, l * 0.02) * (0.4 + d.s * 0.3), ux = vx / l, uy = vy / l, w = d.s * 0.75;
    body.moveTo(px + ux * w, py + uy * w); body.quadraticCurveTo(px + uy * w, py - ux * w, px - ux * q * 1.6, py - uy * q * 1.6); body.quadraticCurveTo(px - uy * w, py + ux * w, px + ux * w, py + uy * w); body.closePath();
  }
  g.globalAlpha = Math.min(1, (1.1 - age) * 3); g.fillStyle = `rgba(${ink.lit},.92)`; g.fill(body); g.strokeStyle = `rgba(${ink.ink},.6)`; g.lineWidth = 0.7; g.lineJoin = 'round'; g.stroke(edge); g.globalAlpha = 1;
}
