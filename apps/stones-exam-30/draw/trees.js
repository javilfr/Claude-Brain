// Trees, reeds and grass. Light comes from the upper left, always.
export function trees(S) {
  const { ink, wash, R, r, lay } = S;

  // A spruce: every tier of boughs hangs, long at the foot, with gaps where branches broke. No wood grows one tree in a row:
  // 0 the common one, 1 a slim one from a crowded stand, 2 an old broad one, 3 dry at the top, 4 leaning, bare on the windward side, 5 dead, 6 with two leaders.
  const KIND = [{ w: 1, gap: 0.06 }, { w: 0.62, gap: 0.04, drop: 1.5 }, { w: 1.3, gap: 0.15, drop: 1.25 }, { w: 1.02, gap: 0.12, dry: 0.24 }, { w: 1.05, gap: 0.08, lean: 0.11, one: 1 }, { w: 1, dead: 1 }, { w: 1.1, gap: 0.1, two: 1 }];
  const SNOW = '#f8f7f1', SNOWSHADE = '#bfcddd';
  const spruce = (x, y, h, o = {}) => {
    const K = KIND[o.kind || 0], side = r() < 0.5 ? -1 : 1, far = o.far || 0, w = h * (o.w || R(0.2, 0.27)) * K.w, lean = K.lean ? side * K.lean * h : R(-0.02, 0.02) * h, detail = o.detail ?? 1;
    const cx = (t) => x + lean * (1 - t) ** 1.25;
    if (K.dead) { // a grey pole with the stumps of its boughs
      const p = [[cx(0) + h * 0.012, y - h * 0.86], [cx(0.5) - h * 0.008, y - h / 2], [x, y]]; ink(p, h * 0.044, { a: 0.35, b: 1, at: 0.95, far, color: S.tone('#a39a8c', far) }); ink(p.map(([a, b]) => [a + h * 0.012, b]), Math.max(0.6, h * 0.012), { a: 0.5, b: 1, at: 0.9, far });
      for (let i = 0; i < 17; i++) { const t = 0.16 + i * 0.045 + R(0, 0.02), s = i % 2 ? 1 : -1, l = h * R(0.03, 0.12) * (0.4 + t), Y = y - h * (1 - t), q = [[cx(t), Y], [cx(t) + s * l * 0.6, Y + l * R(-0.05, 0.25)], [cx(t) + s * l, Y + l * R(0, 0.6)]]; ink(q, Math.max(0.55, h * 0.011), { a: 1, b: 0.1, at: 0.05, far }); if (S.win) ink(q.map(([a, b]) => [a, b - 0.9]), 1, { color: S.tone(SNOW, far) }); }
      return;
    }
    if (K.two) spruce(cx(0.3) + side * h * 0.055, y - h * 0.5, h * 0.42, { ...o, kind: 1, w: 0.3 });
    if (K.dry) for (let i = 0; i < 6; i++) { const t = 0.03 + i * 0.035, s = i % 2 ? 1 : -1, l = h * (0.022 + t * 0.2); ink([[cx(t), y - h * (1 - t)], [cx(t) + s * l * 0.6, y - h * (1 - t) + 0.4], [cx(t) + s * l, y - h * (1 - t) + l * 0.3]], 0.7, { a: 0.9, far }); }
    ink([[cx(0), y - h], [cx(0.5), y - h / 2], [x, y]], Math.max(0.7, h * 0.024), { a: 0.05, b: 1, at: 0.95, far });
    const n = Math.max(6, Math.round(h / (o.tier || 7.5)));
    const boughs = [];
    for (let i = 0; i < n; i++) {
      const t = (i + 0.7) / (n + 0.3);
      for (const s of [-1, 1]) {
        if (r() < K.gap && i > 2) continue; if (K.dry && t < K.dry) continue; if (K.one && s === side && t > 0.32 && t < 0.72 && r() < 0.7) continue;
        const reach = w * Math.pow(t, 0.8) * R(0.6, 1.16) * (i < 2 ? 0.8 : 1) * (K.dry && t < K.dry + 0.12 ? 0.6 : 1);
        boughs.push({ t, s, reach, y0: y - h * (1 - t * 0.93) - h * 0.02, drop: (reach * R(0.22, 0.6) + h * 0.012) * (K.drop || 1) });
      }
    }
    const thick = (h / n) * 0.95;
    for (const b of boughs) {
      const X = cx(b.t), tip = [X + b.s * b.reach, b.y0 + b.drop * 0.75];
      const under = [], k = 5;
      for (let j = 0; j <= k; j++) { const u = j / k; under.push([tip[0] - b.s * b.reach * u, tip[1] - (b.drop * 0.55) * u * u + thick * Math.sin(u * 2.6) * R(0.75, 1.15) + (j % 2 ? -1 : 1) * thick * 0.13]); }
      wash([[X, b.y0 - thick * 0.45], [X + b.s * b.reach * 0.5, b.y0 + b.drop * 0.28], tip, ...under], b.s < 0 ? (o.light || '#5f8f57') : (o.dark || '#33664d'), { far });
      if (b.s < 0 && detail > 0.4) wash([[X, b.y0 - thick * 0.4], [X - b.reach * 0.5, b.y0 + b.drop * 0.27], tip, [X - b.reach * 0.42, b.y0 + b.drop * 0.42 + thick * 0.15]], '#9dbb62', { far, alpha: S.win ? 0.3 : 0.65 });
      if (S.win && r() < 0.86) { const e = R(0.62, 0.95); wash([[X, b.y0 - thick * 0.6], [X + b.s * b.reach * 0.5 * e, b.y0 + b.drop * 0.14 - thick * 0.1], [X + b.s * b.reach * e, b.y0 + b.drop * 0.68 * e], [X + b.s * b.reach * 0.6 * e, b.y0 + b.drop * 0.4 + thick * 0.24], [X + b.s * b.reach * 0.34 * e, b.y0 + b.drop * 0.2 + thick * 0.1], [X, b.y0 + thick * 0.12]], b.s < 0 ? SNOW : SNOWSHADE, { far: far * 0.8 }); }
    }
    if (detail) for (const b of boughs) {
      const X = cx(b.t), sh = b.s > 0;
      const m = Math.round((b.reach / (sh ? 1.9 : 3.4)) * detail);
      for (let j = 0; j < m; j++) {
        const u = R(0.02, 1), px = X + b.s * b.reach * u, py = b.y0 + b.drop * (0.1 + 0.65 * u * u) + thick * (sh ? R(0.05, 0.4) : R(0.2, 0.5)) * (1 - u * 0.6);
        const l = thick * R(0.35, 0.8) * (1 - u * 0.35);
        ink([[px, py], [px + b.s * l * 0.28, py + l * 0.5], [px + b.s * l * 0.35, py + l]], sh ? R(0.55, 0.95) : R(0.35, 0.6), { far, a: 0.8, b: 0.05 });
      }
      if (sh || r() < 0.5) ink([[X, b.y0], [X + b.s * b.reach * 0.55, b.y0 + b.drop * 0.36], [X + b.s * b.reach, b.y0 + b.drop * 0.76]], sh ? 0.75 : 0.4, { far, a: 0.6 });
    }
  };

  // A leafy tree: masses of leaves, each a lit dome with its shadow below right. clumps: [dx, dy, radius] in parts of h.
  const SHAPES = [
    [[0, -0.86, 0.13], [-0.13, -0.74, 0.14], [0.13, -0.72, 0.15], [-0.22, -0.56, 0.14], [0.02, -0.6, 0.16], [0.24, -0.54, 0.14], [-0.14, -0.42, 0.14], [0.13, -0.4, 0.15], [-0.28, -0.4, 0.09], [0.29, -0.37, 0.1]],
    [[-0.06, -0.88, 0.1], [0.08, -0.78, 0.13], [-0.16, -0.7, 0.12], [-0.02, -0.64, 0.13], [0.2, -0.6, 0.12], [-0.24, -0.5, 0.12], [0.06, -0.47, 0.13], [0.27, -0.42, 0.1], [-0.1, -0.35, 0.12], [0.16, -0.31, 0.1]],
    [[0.07, -0.84, 0.12], [-0.1, -0.78, 0.11], [0.2, -0.7, 0.12], [-0.23, -0.63, 0.13], [0.04, -0.62, 0.17], [0.3, -0.52, 0.12], [-0.31, -0.45, 0.11], [-0.08, -0.43, 0.15], [0.17, -0.38, 0.13]],
  ];
  // The same tree in winter: every fork thinner than the last, snow lying where a bough is level enough to hold it.
  const bare = (x, y, h, o) => {
    const far = o.far || 0, bark = S.tone(o.bark || '#6b5647', far);
    const grow = (X, Y, a, l, w, d) => {
      const e = [X + Math.sin(a) * l, Y - Math.cos(a) * l], m = [(X + e[0]) / 2 + R(-0.07, 0.07) * l, (Y + e[1]) / 2 + R(-0.05, 0.05) * l];
      ink([[X, Y], m, e], w, { a: 1, b: 0.62, at: 0.05, far, n: 3, color: d > 2 ? S.inkFar(far + 0.18) : bark });
      if (w > 1.6) ink([[X + w * 0.32, Y], [m[0] + w * 0.28, m[1]], [e[0] + w * 0.16, e[1]]], w * 0.3, { a: 1, b: 0.5, far, n: 3 });
      if (d && Math.abs(a) > 0.45 && r() < 0.8) ink([[X, Y - w * 0.4], [m[0], m[1] - w * 0.5], [e[0], e[1] - w * 0.3]], Math.max(0.8, w * 0.75), { a: 0.3, b: 0.2, n: 3, color: S.tone(SNOW, far) });
      if (d > 5 || l < h * 0.022) return; const n = d < 1 ? 4 : r() < 0.4 ? 3 : 2;
      for (let i = 0; i < n; i++) { const s = n === 1 ? 0 : (i / (n - 1)) * 2 - 1; grow(e[0], e[1], a * 0.75 + s * R(0.34, 0.62) * (o.wide || 1) + R(-0.12, 0.12), l * R(0.66, 0.86), w * (n > 2 ? 0.56 : 0.64), d + 1); }
      if (d && d < 4) grow(m[0], m[1], a + (r() < 0.5 ? -1 : 1) * R(0.6, 0.95), l * 0.55, w * 0.4, d + 2);
    };
    grow(x, y, R(-0.04, 0.04), h * 0.27, h * 0.05, 0); ink([[x - h * 0.06, y + 1], [x, y - 1.5], [x + h * 0.07, y + 1]], 2.6, { color: S.tone(SNOW, far) });
  };
  const leafy = (x, y, h, o = {}) => {
    if (S.win) return bare(x, y, h, o);
    const far = o.far || 0, lights = o.lights || ['#5d8a45', '#86ab4b', '#b9cb68'];
    const shape = SHAPES[o.shape ?? Math.floor(r() * 3)].map(([a, b, c]) => [x + a * h * (o.wide || 1) + R(-0.02, 0.02) * h, y + b * h, c * h * R(0.92, 1.12)]);
    // trunk, forking into the crown
    const tw = h * 0.035;
    ink([[x - 1, y], [x + R(-1, 1), y - h * 0.2], [x + h * 0.02, y - h * 0.6]], tw * 1.6, { a: 1, b: 0.3, at: 0.05, far, color: S.tone(o.bark || '#6b5647', far) });
    ink([[x + tw * 0.6, y], [x + tw * 0.4, y - h * 0.2], [x + h * 0.03, y - h * 0.6]], tw * 0.5, { a: 1, b: 0.2, far });
    for (const [a, b] of shape.slice(4, 8)) ink([[x, y - h * 0.24], [(x + a) / 2 + 1, y - h * 0.34], [a, b + 2]], tw * 0.7, { a: 0.9, b: 0.1, at: 0.1, far });
    // Leaves are dabbed on with the tip of the brush, dark ones first, light ones where the sky reaches them.
    const dab = (px, py, s, c) => { const a = R(-0.7, 0.7), p = []; for (let i = 0; i < 7; i++) { const q = a + (i / 7) * 6.283, k = R(0.75, 1.2); p.push([px + Math.cos(q) * s * k * 1.25, py + Math.sin(q) * s * k * 0.85]); } wash(p, c, { far }); };
    const u = Math.max(1.5, h * 0.022);
    for (const [cx, cy, c] of shape) {
      const n = Math.round((c * c) / (u * u) * 1.25);
      for (let i = 0; i < n * 1.5; i++) { const a = R(0, 6.283), q = c * Math.sqrt(r()) * 1.04; dab(cx + Math.cos(a) * q * 1.08, cy + Math.sin(a) * q * 0.88, u * R(0.9, 1.5), lights[0]); }
      for (let i = 0; i < n; i++) { const a = R(0, 6.283), q = c * Math.sqrt(r()) * 0.8; dab(cx - c * 0.17 + Math.cos(a) * q, cy - c * 0.2 + Math.sin(a) * q * 0.8, u * R(0.7, 1.25), r() < 0.8 ? lights[1] : lights[0]); }
      for (let i = 0; i < n * 0.45; i++) { const a = R(0, 6.283), q = c * Math.sqrt(r()) * 0.52; dab(cx - c * 0.36 + Math.cos(a) * q, cy - c * 0.42 + Math.sin(a) * q * 0.7, u * R(0.55, 1), lights[2]); }
      // the burin: small lobed strokes, crowded below right, almost none in the light
      const m = Math.round(((c * c) / (u * u)) * 0.95 * (o.detail ?? 1)) + 5;
      for (let i = 0; i < m; i++) {
        const a = R(-0.7, 2.6), q = c * Math.pow(R(0.1, 1), 0.42);
        const px = cx + Math.cos(a) * q * 1.06, py = cy + Math.sin(a) * q * 0.87, s = u * R(0.45, 0.85), f = r() < 0.5 ? 1 : -1;
        ink([[px - s * f, py], [px - s * 0.5 * f, py + s * 0.8], [px, py + s * 0.1], [px + s * 0.55 * f, py + s * 0.8], [px + s * 1.05 * f, py]], R(0.35, 0.7) * (0.55 + 0.5 * (q / c)), { far, a: 0.5, b: 0.2, n: 3 });
      }
      for (let i = 0; i < c * 0.8; i++) { const a = R(2.6, 5.6), px = cx + Math.cos(a) * c * 1.1, py = cy + Math.sin(a) * c * 0.92, s = u * R(0.4, 0.8); if (r() < 0.5) ink([[px - s, py + s * 0.5], [px - s * 0.1, py - s * 0.6], [px + s, py + s * 0.3]], 0.42, { far, n: 3 }); }
    }
  };

  // The willow at the water: long rods that fall and trail.
  const willow = (x, y, h) => {
    for (const [dx, k] of [[-3, 1], [3, 0.8]]) ink([[x, y + 1], [x + dx * 0.4, y - h * 0.25], [x + dx * 3, y - h * 0.5], [x + dx * 7, y - h * 0.68]], 9 * k, { a: 1, b: 0.12, at: 0.05, color: S.tone('#6a5a45') });
    lay((t) => [x - 4 + t * 9, y - h * 0.02 - t * 3], (t) => [x - 5 + t * 11, y - h * 0.4], 1.5, 0.7, (t) => 0.3 + t * 0.6, { len: 10 });
    const rods = [];
    for (let i = 0; i < (S.win ? 175 : 150); i++) {
      const s = R(-1, 1), top = [x + s * h * 0.3 + R(-7, 7), y - h * (0.95 - 0.2 * s * s) + R(-3, 12)];
      const out = s * h * R(0.34, 0.6) + R(-5, 5);
      rods.push({ s, z: r(), p: [top, [x + out * 0.72, top[1] + h * R(0.02, 0.1)], [x + out * 0.98, y - h * R(0.42, 0.52)], [x + out * 1.02, y - R(1, h * 0.3) * (Math.abs(s) > 0.75 || r() < 0.5 ? 0.25 : 1)]] });
    }
    rods.sort((a, b) => a.z - b.z);
    rods.forEach((rod, i) => {
      const lit = rod.s < 0.15;
      if (S.win) { ink(rod.p, R(0.8, 1.7), { a: 0.9, b: 0.1, at: 0.2, color: S.tone(lit ? ['#d8ae52', '#c4963f', '#e2c473'][i % 3] : ['#a77c36', '#8d6a34', '#c4963f'][i % 3]) }); if (i % 3 === 0) ink(rod.p.map(([a, b]) => [a + 0.8, b]), 0.45, { a: 0.5 }); if (i % 4 === 0) ink([[rod.p[0][0] - 4, rod.p[0][1] - 1], rod.p[0], rod.p[1]], 1.7, { color: S.tone(SNOW) }); return; }
      const col = i < 55 ? '#4f7a41' : lit ? ['#8fae4c', '#b6c767', '#7b9c44'][i % 3] : ['#668f45', '#587f41', '#86a64b'][i % 3];
      ink(rod.p, R(3.2, 6.2), { a: 0.5, b: 0.08, at: 0.35, color: S.tone(col) });
      if (r() < 0.75) ink(rod.p.map(([a, b]) => [a + 1.2, b + 0.5]), lit ? 0.38 : 0.62, { a: 0.4, b: 0.05 });
      if (i > 50) { const c = S.curve(rod.p, 9); for (let j = 6; j < c.length; j += lit ? 4 : 2) { const d = r() < 0.5 ? -1 : 1; ink([c[j], [c[j][0] + d * 1.7, c[j][1] + 1.5], [c[j][0] + d * 2, c[j][1] + 3.8]], 0.55, { a: 0.6 }); } }
    });
  };

  const reeds = (x0, x1, y, h, n, o = {}) => {
    for (let i = 0; i < n; i++) {
      const x = R(x0, x1), H = h * R(0.55, 1.1), b = R(-0.22, 0.3) * H;
      const p = [[x, y + R(-1, 1.5)], [x + b * 0.15, y - H * 0.5], [x + b * 0.5, y - H * 0.85], r() < 0.35 ? [x + b * 1.25, y - H * 0.8] : [x + b, y - H]];
      ink(p, R(1.2, 2.3) * (o.k || 1), { a: 0.7, b: 0.03, at: 0.3, color: S.tone((S.win ? ['#c9b27c', '#b79a62', '#9c8052', '#dcc997'] : ['#8a9a48', '#a8ab58', '#6d8445', '#c2b768'])[i % 4], o.far) });
      if (i % 2) ink(p.map(([a, c]) => [a + 0.6, c]), 0.45, { a: 0.8, far: o.far });
      if (o.cattail && r() < 0.13) { const X = x + b * 0.4; ink([[x, y], [X, y - H * 1.12]], 0.7, { straight: 1, a: 1, b: 1 }); ink([[X - 0.2, y - H * 0.93], [X, y - H * 1.1]], 3, { a: 0.75, b: 0.75, color: S.tone('#7a4a2a') }); ink([[X + 1, y - H * 0.94], [X + 1.1, y - H * 1.09]], 0.7); if (S.win) ink([[X - 1.4, y - H * 1.1], [X, y - H * 1.14], [X + 1.4, y - H * 1.1]], 2, { a: 0.7, b: 0.7, color: S.tone(SNOW) }); }
    }
  };
  const grass = (x, y, s = 4, n = 5, far = 0) => { if (S.win && r() < 0.6) return; for (let i = 0; i < n; i++) { const a = R(-0.5, 0.5); ink([[x + i * s * 0.22 - s * 0.4, y], [x + i * s * 0.22 - s * 0.4 + a * s * 0.4, y - s * 0.6], [x + i * s * 0.22 - s * 0.4 + a * s, y - s * R(0.7, 1.2)]], 0.5, { a: 0.8, far }); } };
  return { spruce, leafy, willow, reeds, grass };
}
