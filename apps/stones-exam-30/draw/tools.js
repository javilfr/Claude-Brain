// The hand: one burin for every line, one brush for every colour. All drawings use only these.
export function mulberry(a) {
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
export const mix = (a, b, k) => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * k).toString(16).padStart(2, '0')).join(''); };

// The same plate, printed in four inks. mul darkens a pigment towards the hour's light, cast and k pull it to the hour's air.
export const HOURS = {
  morning: { mul: [1, 0.97, 0.93], cast: '#f7dcc0', k: 0.17, ink: '#4a3d3c', haze: '#f3dcc6', sky: ['#a9cfd6', '#f4e6bf', '#f9d2b2'], cloud: '#fdeedd', cloudShade: '#e3bfb4', lit: '#fbe6b0', win: '#5b5a60', snow: '#fff3e2', shade: '#a392b4' },
  day: { mul: [1, 1, 1], cast: '#ffffff', k: 0, ink: '#2b2a2c', haze: '#cfe3e2', sky: ['#4f9fcb', '#a5d2dc', '#e8efd9'], cloud: '#fffdf4', cloudShade: '#b9cfda', lit: '#fff6d8', win: '#3a4650', snow: '#fffbee', shade: '#7f93bd' },
  evening: { mul: [1, 0.79, 0.7], cast: '#e8794e', k: 0.12, ink: '#33203a', haze: '#eba283', sky: ['#5f6fa8', '#e59a86', '#fbc873'], cloud: '#ffc796', cloudShade: '#b96f86', lit: '#ffd894', win: '#ffd166', snow: '#ffc79b', shade: '#7a5a93' },
  night: { mul: [0.34, 0.45, 0.62], cast: '#1b3a6b', k: 0.3, ink: '#0b1330', haze: '#2b4c7e', sky: ['#0f2148', '#1d3d70', '#42699a'], cloud: '#5a7ba8', cloudShade: '#2f5080', lit: '#a9c2dc', win: '#ffd05e', snow: '#b9cde2', shade: '#2d4678' },
};

export function studio(ctx, hourName, seed, win = false) {
  const hour = HOURS[hourName];
  const r = mulberry(seed);
  const R = (a, b) => a + (b - a) * r();
  const pick = (a) => a[Math.floor(r() * a.length)];
  let light = hour; const relight = (o) => { light = { ...hour, ...o }; }; // another light on the same pigments
  const tone = (c, far = 0) => {
    const p = hex(c).map((v, i) => Math.round(v * light.mul[i]));
    let out = '#' + p.map((v) => v.toString(16).padStart(2, '0')).join('');
    out = mix(out, light.cast, light.k);
    return far ? mix(out, hour.haze, far) : out;
  };
  const inkFar = (far) => mix(hour.ink, hour.haze, far);

  // A curve through points, sampled.
  const curve = (pts, n = 8) => {
    if (pts.length < 3) return pts.slice();
    const out = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i - 1] || pts[i], b = pts[i], c = pts[i + 1], d = pts[i + 2] || c;
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map((j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3)));
      }
    }
    out.push(pts[pts.length - 1]);
    return out;
  };

  // A burin line: starts thin, swells, runs out. o.a, o.b: how thin the two ends are (0..1). o.at: where it is thickest.
  const ink = (pts, w = 0.8, o = {}) => {
    const p = o.straight ? pts : curve(pts, o.n || 6);
    if (p.length < 2) return;
    const a = o.a ?? 0.15, b = o.b ?? 0.05, at = o.at ?? 0.45;
    const L = [], Q = [];
    for (let i = 0; i < p.length; i++) {
      const u = i / (p.length - 1);
      const prev = p[Math.max(0, i - 1)], next = p[Math.min(p.length - 1, i + 1)];
      let nx = -(next[1] - prev[1]), ny = next[0] - prev[0];
      const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const s = u < at ? a + (1 - a) * Math.sin((u / at) * 1.57) : b + (1 - b) * Math.sin(((1 - u) / (1 - at)) * 1.57);
      const h = (w * s) / 2;
      L.push([p[i][0] + nx * h, p[i][1] + ny * h]); Q.push([p[i][0] - nx * h, p[i][1] - ny * h]);
    }
    ctx.fillStyle = o.color || inkFar(o.far || 0);
    ctx.beginPath();
    L.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1])));
    for (let i = Q.length - 1; i >= 0; i--) ctx.lineTo(Q[i][0], Q[i][1]);
    ctx.closePath(); ctx.fill();
  };
  const path = (pts, open) => { ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); if (!open) ctx.closePath(); };
  // A wash of thin colour. Where it dried the pigment gathered at the rim.
  const wash = (pts, c, o = {}) => {
    const p = o.curve ? curve([...pts, pts[0]], 6) : pts;
    ctx.save();
    ctx.globalAlpha = o.alpha ?? 1;
    path(p); ctx.fillStyle = o.raw ? c : tone(c, o.far || 0); ctx.fill();
    if (o.rim) { ctx.clip(); ctx.globalAlpha = 0.28; ctx.strokeStyle = o.raw ? c : tone(mix(c, '#20303a', 0.45), o.far || 0); ctx.lineWidth = o.rim; ctx.stroke(); }
    ctx.restore();
  };
  // Lines laid between two edges. a(t) and b(t) give the edges, dark(t) in 0..1 how close and how strong they stand.
  const lay = (a, b, step, w, dark = () => 0.6, o = {}) => {
    let t = 0; const len = o.len || 100;
    while (t < 1) {
      const d = dark(t);
      const gap = (step / len) * (1.75 - d * 1.05) * R(0.8, 1.25);
      t += gap;
      if (t > 1 || d < 0.06 || r() > 0.35 + d) continue;
      const p = a(t), q = b(t);
      const e = R(0.78, 1) * Math.min(1, 0.45 + d * 0.75), s = R(0, 0.06);
      const p1 = [p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s], q1 = [p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e];
      const m = [(p1[0] + q1[0]) / 2 + R(-0.5, 0.5) + (o.bow || 0) * Math.abs(q1[0] - p1[0]) * 0.1, (p1[1] + q1[1]) / 2 + R(-0.4, 0.4) + (o.sag || 0)];
      ink([p1, m, q1], w * (0.55 + d * 0.6), { far: o.far, a: 0.7, b: 0.05, at: 0.2 });
    }
  };
  const along = (p) => { // walk a polyline by 0..1
    const L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    const all = L[L.length - 1];
    const f = (t) => { const g = Math.max(0, Math.min(1, t)) * all; let i = 1; while (i < L.length - 1 && L[i] < g) i++; const k = (g - L[i - 1]) / (L[i] - L[i - 1] || 1); return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k]; };
    f.len = all; return f;
  };
  const clip = (pts, fn) => { ctx.save(); path(pts); ctx.clip(); fn(); ctx.restore(); };
  const to = (c) => { ctx = c; S.ctx = c; }; // the same hand on another sheet
  const S = { win, to, relight, ctx, hour, hourName, r, R, pick, tone, inkFar, ink, wash, lay, along, clip, curve, path };
  return S;
}
