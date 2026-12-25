// What people built along this shore. Coordinates: x, y of the left foot on the ground or the water; sizes in points.
export function built(S, T) {
  const { ink, wash, lay, R, r, along, clip } = S;
  const L = (a, b, w = 0.8, o = {}) => ink([a, [(a[0] + b[0]) / 2 + R(-0.25, 0.25), (a[1] + b[1]) / 2 + R(-0.25, 0.25)], b], w, { a: 0.75, b: 0.6, ...o });

  // A board: washed, its shadow edge drawn heavy, the grain a line or two.
  const board = (x, y, w, h, c, o = {}) => {
    wash([[x, y], [x + w, y + (o.skew || 0)], [x + w, y + h + (o.skew || 0)], [x, y + h]], c);
    L([x, y + h], [x + w, y + h + (o.skew || 0)], 0.9); if (!o.quiet) L([x, y], [x + w, y + (o.skew || 0)], 0.4);
    L([x + w, y], [x + w, y + h], 0.7);
  };
  const post = (x, y0, y1, w, c = '#8a7257') => {
    wash([[x - w / 2, y0], [x + w / 2, y0], [x + w / 2 + 0.3, y1], [x - w / 2, y1]], c);
    L([x + w / 2, y0], [x + w / 2 + 0.2, y1], 1.1); L([x - w / 2, y0], [x - w / 2, y1], 0.45); L([x - w / 2, y0], [x + w / 2, y0], 0.6);
    lay((t) => [x + w * (0.05 + t * 0.4), y0 + 1], (t) => [x + w * (0.05 + t * 0.4), y1], 1, 0.45, () => 0.7, { len: w * 0.5 });
  };
  // Shingles or tiles: course after course, each one with its own width, the lower edge in shadow.
  const roof = (tl, tr, br, bl, rows, w, cols) => {
    wash([tl, tr, br, bl], cols[0]);
    clip([tl, tr, br, bl], () => {
      for (let i = 0; i < rows; i++) {
        const t0 = i / rows, t1 = (i + 1) / rows;
        const P = (u, t) => { const a = [tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u], b = [bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u]; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
        let u = -R(0, 0.03); const span = Math.hypot(br[0] - bl[0], br[1] - bl[1]);
        while (u < 1) {
          const du = (w * R(0.7, 1.35)) / span, d = R(-0.03, 0.05);
          if (r() < 0.42) wash([P(u, t0), P(u + du, t0), P(u + du, t1 + d), P(u, t1 + d)], S.pick(cols), { alpha: 0.75 });
          if (r() < 0.8) L(P(u + du, t0 + 0.01), P(u + du, t1 - R(0, 0.02)), 0.45);
          if (r() < 0.9) L(P(u, t1 + d), P(u + du, t1 + d), R(0.55, 0.95));
          u += du;
        }
      }
    });
    L(tl, tr, 1.3); L(bl, br, 1.4); L(tr, br, 1.1); L(tl, bl, 0.7);
    if (S.win) { // snow: thick at the ridge, slid a little, its lower lip in shadow, the last course of tiles left bare
      const h = bl[1] - tl[1], cover = 0.86, n = 26, lip = []; for (let i = 0; i <= n; i++) { const u = i / n, x0 = tl[0] + (bl[0] - tl[0]) * cover, x1 = tr[0] + (br[0] - tr[0]) * cover; lip.push([x0 + (x1 - x0) * u, tl[1] + h * cover + Math.sin(u * 19 + tl[0]) * h * 0.035 + R(-0.03, 0.03) * h]); }
      const t = Math.min(4, h * 0.12), top = [[tl[0] - 1, tl[1] + 1], [tl[0] + 3, tl[1] - t], [(tl[0] + tr[0]) / 2, tl[1] - t * 1.15], [tr[0] - 2, tr[1] - t], [tr[0] + 1, tr[1] + 1]], p = [...top, ...lip.slice().reverse()];
      wash(p, '#f8f7f1'); clip(p, () => { wash([...lip, ...lip.slice().reverse().map(([a, b]) => [a, b - h * 0.13])], '#c3d0df'); lay((t) => [tl[0] + (tr[0] - tl[0]) * t, tl[1] + h * 0.5], (t) => [bl[0] + (br[0] - bl[0]) * t, tl[1] + h * 0.72], 7, 0.35, () => 0.3, { len: Math.abs(tr[0] - tl[0]) }); });
      ink(lip, 1, { straight: 1, a: 0.8, b: 0.8 }); ink(top, 0.8, { a: 0.8, b: 0.8 });
    }
  };
  // Snow along anything level: a soft cap with its shadow under it.
  const cap = (a, b, t) => { if (!S.win) return; const n = Math.max(3, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 6)), up = [], lo = []; for (let i = 0; i <= n; i++) { const u = i / n, x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u; up.push([x, y - t * (i && i < n ? R(0.8, 1.15) : 0.3)]); lo.push([x, y + 0.5]); } const p = S.curve(up, 4); wash([...p, ...lo.slice().reverse()], '#f8f7f1'); ink(p, 0.6, { a: 0.6, b: 0.6 }); ink(lo, 0.8, { color: S.tone('#9fb1c6'), a: 0.8, b: 0.8 }); };
  const boards = (x0, x1, yTop, y1, w, cols, dark = () => 0.4) => {
    let x = x0;
    while (x < x1 - 0.5) {
      const ww = Math.min(x1 - x, w * R(0.75, 1.3));
      const a = typeof yTop === 'function' ? yTop(x) : yTop, b = typeof yTop === 'function' ? yTop(x + ww) : yTop;
      wash([[x, a], [x + ww, b], [x + ww, y1], [x, y1]], S.pick(cols));
      L([x + ww, b], [x + ww, y1], R(0.5, 0.95));
      if (r() < dark((x - x0) / (x1 - x0))) L([x + ww * R(0.3, 0.7), a + R(2, 8)], [x + ww * R(0.3, 0.7), y1 - R(1, 14)], 0.35);
      if (r() < 0.18) { const k = [x + ww / 2, R(a + 6, y1 - 4)]; ink([[k[0] - 0.7, k[1]], [k[0], k[1] - 1], [k[0] + 0.7, k[1]], [k[0], k[1] + 1]], 0.7); }
      x += ww;
    }
  };

  const jetty = (x, y, len) => {
    for (let i = 0; i <= 5; i++) post(x + 4 + (i * (len - 10)) / 5, y - 11, y + 5 + (i > 1 ? 4 : 0), 3.4, '#7b6650');
    L([x + 6, y - 2], [x + len * 0.4, y - 8], 1.1); L([x + len * 0.4, y - 1], [x + len * 0.78, y - 8], 1.1);
    let X = x - 14;
    while (X < x + len) { const w = R(5, 7.5); wash([[X, y - 14.5], [X + w, y - 14.5], [X + w - 0.8, y - 11], [X - 0.8, y - 11]], S.pick(['#c2a57c', '#b3956d', '#d0b78e', '#a98d6b'])); L([X + w, y - 14.5], [X + w - 0.8, y - 11], 0.8); X += w; }
    L([x - 14, y - 14.5], [x + len, y - 14.5], 0.6); wash([[x - 14, y - 11.2], [x + len, y - 11.2], [x + len, y - 9.4], [x - 14, y - 9.4]], '#6d5a47'); L([x - 14, y - 9.4], [x + len, y - 9.4], 1.1);
    cap([x - 13, y - 14.5], [x + len * 0.53, y - 14.5], 3); cap([x + len * 0.58, y - 14.5], [x + len - 1, y - 14.5], 3);
    // the ladder, the mooring post with its rope turns, a bucket, a net to dry
    for (const dx of [0, 6]) L([x + len - 12 + dx, y - 18], [x + len - 12 + dx, y + 4], 1.2); for (let i = 0; i < 4; i++) L([x + len - 12, y - 8 + i * 3.6], [x + len - 6, y - 8 + i * 3.6], 1);
    post(x + len * 0.55, y - 27, y - 13, 4.4); for (let i = 0; i < 3; i++) ink([[x + len * 0.55 - 3, y - 23 + i * 1.6], [x + len * 0.55, y - 22 + i * 1.6], [x + len * 0.55 + 3, y - 23.4 + i * 1.6]], 1, { color: S.tone('#e4d3a4'), a: 0.8, b: 0.8 });
    cap([x + len * 0.55 - 2.6, y - 27], [x + len * 0.55 + 2.6, y - 27], 2.4);
    if (S.win) return; const bx = x + len * 0.24; wash([[bx, y - 22], [bx + 8, y - 22], [bx + 7, y - 14.5], [bx + 1, y - 14.5]], '#8fb0b5'); lay((t) => [bx + 4 + t * 4, y - 21.5], (t) => [bx + 4 + t * 3, y - 15], 1, 0.6, () => 0.8, { len: 4 }); ink([[bx, y - 22], [bx + 4, y - 23], [bx + 8, y - 22], [bx + 4, y - 21], [bx, y - 22]], 0.6); ink([[bx, y - 22], [bx + 4, y - 29], [bx + 8, y - 22]], 0.5); L([bx, y - 22], [bx + 1, y - 14.5], 0.6); L([bx + 8, y - 22], [bx + 7, y - 14.5], 1);
  };

  // A clinker rowing boat, bow to the right, five strakes, floating.
  const boat = (x, y, l, o = {}) => {
    const h = l * 0.13, top = (u) => y - h * (1 + 0.55 * u ** 2.4 + 0.18 * (1 - u) ** 3), cols = o.cols || ['#f1ead4', '#e6dcc0'];
    const stem = (v) => x + l * (1 - 0.055 * v), stern = (v) => x + l * 0.035 * v;
    const P = (u, v) => { const a = stern(v), b = stem(v); const yy = top(u) + (y + 1 - top(u)) * v; return [a + (b - a) * u, yy]; };
    // inside, far side
    const far = []; for (let i = 0; i <= 12; i++) far.push([x + l * (0.02 + 0.965 * i / 12), top(i / 12) - Math.sin((i / 12) * 3.14) * h * 0.42]);
    const near = []; for (let i = 0; i <= 12; i++) near.push(P(i / 12, 0));
    wash([...far, ...near.slice().reverse()], '#9b7650'); ink(far, 0.9, { a: 0.8, b: 0.8 });
    if (S.win) { wash([...far.map(([a, b]) => [a, b + 1]), ...near.slice().reverse()], '#eef1f1'); ink(far.map(([a, b]) => [a, b + 2.6]), 0.6); }
    for (const u of [0.22, 0.48, 0.74]) { const a = near[Math.round(u * 12)], b = far[Math.round(u * 12)]; wash([[a[0] - 3, a[1]], [a[0] + 5, a[1]], [b[0] + 4, b[1] + 1.4], [b[0] - 2, b[1] + 1.4]], '#d2ae77'); L([a[0] + 5, a[1]], [b[0] + 4, b[1] + 1.4], 0.8); L([a[0] - 3, a[1]], [b[0] - 2, b[1] + 1.4], 0.5); }
    for (let u = 0.08; u < 0.95; u += 0.065) L([x + l * u, top(u) - Math.sin(u * 3.14) * h * 0.36], [x + l * u + 0.5, top(u)], 0.4);
    const N = 5;
    for (let i = 0; i < N; i++) {
      const a = [], b = []; for (let j = 0; j <= 14; j++) { a.push(P(j / 14, i / N)); b.push(P(j / 14, (i + 1) / N)); }
      wash([...a, ...b.slice().reverse()], i === 0 ? (o.top || '#2f7d63') : i === N - 1 ? '#a8472f' : cols[i % 2]);
      ink(b, 0.7 + i * 0.09, { a: 0.7, b: 0.7 });
      lay((t) => P(0.5 + t * 0.48, (i + 0.35) / N), (t) => P(0.5 + t * 0.48, (i + 1) / N), 3.4, 0.45, (t) => 0.15 + t * 0.6, { len: l * 0.48 });
    }
    ink(near.map(([a, b]) => [a, b]), 1.7, { a: 0.9, b: 0.9, color: S.tone('#c08d52') }); ink(near.map(([a, b]) => [a, b + 1]), 0.7, { a: 0.8, b: 0.8 });
    L(P(1, 0), P(1, 1), 1.5); L(P(0, 0), P(0, 1), 1);
    const m = P(0.56, 0); ink([[m[0], m[1] + 1], [m[0] - 0.5, m[1] - 2.6]], 1); // oar shipped along the thwarts
    ink([[x + l * 0.16, top(0.1) - 4], [m[0], m[1] - 2], [x + l * 0.86, m[1] - 5.5]], 1.7, { a: 0.9, b: 0.9, color: S.tone('#d9b67c') }); ink([[x + l * 0.16, top(0.1) - 3.3], [m[0], m[1] - 1.2], [x + l * 0.86, m[1] - 4.8]], 0.5, { a: 0.8, b: 0.8 });
    wash([[x + l * 0.1, top(0.1) - 6.2], [x + l * 0.2, top(0.1) - 5.4], [x + l * 0.2, top(0.1) - 3], [x + l * 0.09, top(0.1) - 3.4]], '#d9b67c', { rim: 0.8 });
    return P(1, 0.05);
  };

  const boathouse = (x, y, w) => {
    const wall = y - 62, eave = y - 58, ridge = y - 122, m = x + w / 2, deck = y - 9;
    for (const u of [0.02, 0.28, 0.72, 0.98]) post(x + w * u, deck, y + 7, 5.4, '#6f5c49');
    // gable: boards run up to the slope
    const slope = (X) => { const u = Math.abs(X - m) / (w / 2 + 9); return ridge + 5 + u * (eave - ridge); };
    boards(x, x + w, slope, deck, 6.2, ['#a87c50', '#b98c5c', '#97704a', '#8a6546'], (t) => 0.3 + t * 0.5);
    lay((t) => [x + w * 0.72 + t * w * 0.28, slope(x + w * 0.72 + t * w * 0.28) + 3], (t) => [x + w * 0.72 + t * w * 0.28, deck - 3], 2.3, 0.6, () => 0.7, { len: w * 0.28 });
    // the opening over the water: dark inside, a boat's bow, light through the back boards
    const ox = m - 27, ow = 54, ot = y - 46;
    wash([[ox, y + 2], [ox, ot + 7], [ox + 7, ot], [ox + ow - 7, ot], [ox + ow, ot + 7], [ox + ow, y + 2]], S.hourName === 'night' ? '#5a4634' : '#3f342e');
    clip([[ox, y + 2], [ox, ot + 7], [ox + 7, ot], [ox + ow - 7, ot], [ox + ow, ot + 7], [ox + ow, y + 2]], () => {
      lay((t) => [ox + t * ow, ot - 2], (t) => [ox + t * ow, y - 8], 2.4, 0.9, (t) => (t < 0.18 ? 0.9 : 0.72), { len: ow });
      if (S.hourName !== 'night') for (const u of [0.3, 0.46, 0.68]) L([ox + ow * u, ot + 4], [ox + ow * u, y - 16], 0.6, { color: S.tone('#c9ae7c') });
      const X = ox + 26; wash([[X - 12, y - 16], [X, y - 20], [X + 12, y - 16], [X + 6, y - 2], [X, y + 2], [X - 6, y - 2]], '#c4573a');
      for (const k of [0.35, 0.65]) ink([[X - 12 + k * 6, y - 16 + k * 14], [X, y - 20 + k * 21], [X + 12 - k * 6, y - 16 + k * 14]], 0.7, { a: 0.7, b: 0.7 });
      ink([[X - 12, y - 16], [X, y - 20], [X + 12, y - 16]], 1.8, { a: 0.8, b: 0.8, color: S.tone('#ecd9a8') }); L([X, y - 20], [X, y + 2], 1.2); lay((t) => [X + 1 + t * 10, y - 18 + t * 3], (t) => [X + 1 + t * 5, y], 1.5, 0.6, () => 0.8, { len: 10 });
    });
    ink([[ox, y - 3], [ox, ot + 7], [ox + 7, ot], [ox + ow - 7, ot], [ox + ow, ot + 7], [ox + ow, y - 3]], 1.5, { straight: 1, a: 1, b: 1 });
    // the lamp that burns at night
    const lx = m, ly = ot - 9; ink([[lx, ly - 5], [lx, ly]], 0.9, { a: 1, b: 1 }); wash([[lx - 2.6, ly], [lx + 2.6, ly], [lx + 2, ly + 5.5], [lx - 2, ly + 5.5]], S.hour.win, { raw: 1 }); ink([[lx - 3.4, ly], [lx, ly - 2.4], [lx + 3.4, ly]], 0.9, { a: 0.8, b: 0.8 }); L([lx - 2.2, ly + 5.5], [lx + 2.2, ly + 5.5], 0.8);
    // small round window under the ridge, with its cross
    const wy = ridge + 32; const c = []; for (let i = 0; i <= 14; i++) c.push([m + Math.cos(i * 0.449) * 6, wy + Math.sin(i * 0.449) * 6]); wash(c, S.hour.win, { raw: 1 }); ink(c, 1.4, { a: 1, b: 1 }); L([m - 6, wy], [m + 6, wy], 0.7); L([m, wy - 6], [m, wy + 6], 0.7);
    // the verges: two thick shingled edges, seen from the front
    for (const s of [-1, 1]) {
      const a = [m, ridge], b = [m + s * (w / 2 + 11), eave + 4];
      wash([a, b, [b[0], b[1] + 6.5], [m, ridge + 9]], s < 0 ? '#a7a08d' : '#7c7a72');
      const n = 15; for (let i = 1; i < n; i++) { const t = i / n; L([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 7.5], R(0.5, 0.9)); }
      ink([a, b], 1.2, { a: 1, b: 0.8 }); ink([[m, ridge + 9], [b[0], b[1] + 6.5]], 1.8, { a: 0.8, b: 0.9 }); L(b, [b[0], b[1] + 6.5], 1.1);
    }
    for (const s of [-1, 1]) cap([m + s * (w / 2 + 11), eave + 4], [m, ridge], 5);
    if (!S.win) ink([[m - 3, ridge - 5], [m, ridge + 1], [m + 3, ridge - 5]], 1.4, { a: 0.8, b: 0.8 });
    // the walk around it, and the oars that lean there
    board(x - 12, deck, w + 24, 4.4, '#b99a70'); for (let X = x - 8; X < x + w + 10; X += R(6, 9)) if (X < ox || X > ox + ow) L([X, deck], [X, deck + 4.4], 0.6);
    cap([x - 11, deck], [ox - 1, deck], 3); cap([ox + ow + 1, deck], [x + w + 11, deck], 3);
    for (const [dx, k] of [[9, 3], [14, 6]]) { ink([[x + dx, deck], [x + dx + k, deck - 40]], 1.6, { a: 0.9, b: 0.9, color: S.tone('#e2c48c') }); ink([[x + dx + 0.8, deck], [x + dx + k + 0.8, deck - 40]], 0.5, { a: 0.8, b: 0.8 }); wash([[x + dx + k - 1.4, deck - 52], [x + dx + k + 2.6, deck - 52], [x + dx + k + 1.8, deck - 39], [x + dx + k - 1, deck - 39]], '#c4573a', { rim: 0.8 }); }
  };

  // The hayrack of these valleys: posts, bars through them, a narrow tiled roof; two bays are full.
  const hayrack = (x, y, w, h) => {
    const n = 5, bay = w / n, top = y - h;
    for (let i = 0; i <= n; i++) post(x + i * bay, top + 4, y + 2 + R(-1, 1), 4.6, '#a08a6c');
    for (let j = 0; j < 8; j++) { const yy = top + 14 + j * ((h - 22) / 7.6); for (let i = 0; i < n; i++) { const s = R(-0.6, 0.6); ink([[x + i * bay - 2, yy + s], [x + (i + 0.5) * bay, yy + s + 0.9], [x + (i + 1) * bay + 2, yy + R(-0.6, 0.6)]], 2, { a: 0.9, b: 0.9, color: S.tone('#b39b78') }); L([x + i * bay, yy + s + 1], [x + (i + 1) * bay, yy + 1.1], 0.7); } }
    if (S.win) for (const j of [1, 4, 6]) for (let i = 0; i < n; i++) cap([x + i * bay + 3, top + 13 + j * ((h - 22) / 7.6)], [x + (i + 1) * bay - 3, top + 13.5 + j * ((h - 22) / 7.6)], 1.7);
    if (!S.win) for (const [i, from, to] of [[1, 1, 7], [2, 3, 7.4], [4, 5, 7.6]]) for (let j = from; j < to; j++) {
      const yy = top + 13 + j * ((h - 22) / 7.6), x0 = x + i * bay + 2.6, x1 = x + (i + 1) * bay - 2.6, hang = (h - 22) / 7.6 + 4.5;
      const low = []; for (let k = 0; k <= 9; k++) low.push([x1 - ((x1 - x0) * k) / 9, yy + hang + R(-2, 2.4)]);
      wash([[x0, yy - 1], [(x0 + x1) / 2, yy - 2.6], [x1, yy - 1], ...low], ['#d9bd62', '#cdb05a', '#c3b15f'][j % 3]);
      for (let k = 0; k < 17; k++) { const X = R(x0 + 1, x1 - 1); ink([[X, yy + R(-1, 3)], [X + R(-1.5, 1.5), yy + hang * 0.55], [X + R(-2, 2), yy + hang + R(-2, 1.5)]], R(0.35, 0.75), { a: 0.6 }); }
    }
    roof([x - 6, top - 15], [x + w + 2, top - 15], [x + w + 10, top + 5], [x - 10, top + 5], 4, 7, ['#c0694a', '#cf7d58', '#a9583f', '#b4745a']);
    lay((t) => [x + t * w, top + 6], (t) => [x + t * w + 2, top + 12], 3, 0.7, () => 0.7, { len: w });
  };

  // The church by the lake: long shingled nave, a tall square tower with a needle roof, the great painted saint on its wall.
  const church = (x, y) => {
    const f = 0.1, win = (X, Y, w, h) => { const p = [[X, Y], [X, Y - h * 0.65], [X + w * 0.2, Y - h * 0.9], [X + w / 2, Y - h], [X + w * 0.8, Y - h * 0.9], [X + w, Y - h * 0.65], [X + w, Y]]; wash(p, S.hour.win, { raw: 1 }); ink([...p, p[0]], 1.1, { straight: 1, a: 1, b: 1, far: f }); L([X + w / 2, Y], [X + w / 2, Y - h], 0.55, { far: f }); L([X, Y - h * 0.45], [X + w, Y - h * 0.45], 0.55, { far: f }); };
    wash([[x, y + 4], [x, y - 46], [x + 118, y - 46], [x + 118, y + 4]], '#f6eedb', { rim: 1.6 });
    lay((t) => [x + 2 + t * 114, y - 45], (t) => [x + 1 + t * 114, y - 38], 2.2, 0.55, () => 0.75, { len: 114, far: f });
    lay((t) => [x + 60 + t * 58, y - 38], (t) => [x + 60 + t * 58, y - 2], 4.5, 0.4, (t) => 0.12 + t * 0.45, { len: 58, far: f });
    for (const X of [16, 42, 68]) win(x + X, y - 14, 8, 21);
    // porch
    roof([x + 90, y - 34], [x + 112, y - 34], [x + 116, y - 25], [x + 86, y - 25], 2, 5, ['#8f8a80', '#a49d90', '#79766f']); wash([[x + 95, y + 3], [x + 95, y - 15], [x + 101, y - 20], [x + 107, y - 15], [x + 107, y + 3]], '#5f4736'); for (const X of [98, 101, 104]) L([x + X, y - 17], [x + X, y + 3], 0.7); for (const X of [89, 113]) L([x + X, y - 25], [x + X, y + 3], 1.6);
    roof([x + 7, y - 88], [x + 120, y - 88], [x + 124, y - 44], [x - 7, y - 44], 9, 5, ['#948d83', '#a8a093', '#7d7a75', '#b3a994']);
    // tower
    const tx = x + 120, tw = 44, th = 146;
    wash([[tx, y + 4], [tx, y - th], [tx + tw, y - th], [tx + tw, y + 4]], '#fbf4e2', { rim: 1.8 });
    wash([[tx + tw * 0.7, y + 4], [tx + tw * 0.7, y - th], [tx + tw, y - th], [tx + tw, y + 4]], '#cfc9c4', { alpha: 0.8 });
    lay((t) => [tx + tw * 0.68 + t * tw * 0.32, y - th + 2], (t) => [tx + tw * 0.68 + t * tw * 0.32, y + 2], 2, 0.6, () => 0.75, { len: tw * 0.32, far: f });
    for (let i = 0; i < 8; i++) { const Y = y - 6 - i * 18; wash([[tx, Y], [tx + (i % 2 ? 6 : 4), Y], [tx + (i % 2 ? 6 : 4), Y - 8], [tx, Y - 8]], '#d8c9ac', { rim: 0.7 }); }
    for (const Y of [52, 104]) { wash([[tx - 1.5, y - Y], [tx + tw + 1.5, y - Y], [tx + tw + 1.5, y - Y - 3], [tx - 1.5, y - Y - 3]], '#e0d3b8'); L([tx - 1.5, y - Y], [tx + tw + 1.5, y - Y], 1.1, { far: f }); }
    // belfry openings with louvres, the clock, Saint Christopher with the child on his shoulder
    for (const X of [8, 24]) { win(tx + X, y - 112, 10, 25); if (S.hourName !== 'night') for (let k = 0; k < 5; k++) L([tx + X, y - 114 - k * 4], [tx + X + 10, y - 114 - k * 4], 0.8, { far: f }); }
    const cc = []; for (let i = 0; i <= 16; i++) cc.push([tx + 20 + Math.cos(i * 0.393) * 9, y - 80 + Math.sin(i * 0.393) * 9]); wash(cc, '#fffaf0'); ink(cc, 1.4, { a: 1, b: 1 }); for (let i = 0; i < 12; i++) L([tx + 20 + Math.cos(i * 0.5236) * 6.8, y - 80 + Math.sin(i * 0.5236) * 6.8], [tx + 20 + Math.cos(i * 0.5236) * 8.2, y - 80 + Math.sin(i * 0.5236) * 8.2], 0.6); L([tx + 20, y - 80], [tx + 20 - 3.2, y - 84.5], 1); L([tx + 20, y - 80], [tx + 25.8, y - 82.6], 0.8);
    const sx = tx + 18, sy = y - 6; wash([[sx - 11, sy], [sx - 11, sy - 40], [sx + 13, sy - 40], [sx + 13, sy]], '#e9cf9d', { rim: 1.6 }); wash([[sx - 5, sy - 4], [sx - 6, sy - 22], [sx - 1, sy - 28], [sx + 5, sy - 27], [sx + 8, sy - 14], [sx + 5, sy - 4]], '#a8402f'); wash([[sx - 5, sy - 13], [sx + 7, sy - 13], [sx + 5, sy - 4], [sx - 5, sy - 4]], '#4a6f8c'); wash([[sx - 1, sy - 28], [sx - 1, sy - 32], [sx + 3, sy - 32.5], [sx + 3.5, sy - 28]], '#e3b48a'); wash([[sx + 4, sy - 28], [sx + 5, sy - 34], [sx + 9, sy - 33], [sx + 9, sy - 27]], '#f4ead2'); L([sx - 8, sy - 1], [sx - 7, sy - 34], 1); L([sx - 2, sy - 26], [sx - 1, sy - 5], 0.6); L([sx + 3, sy - 25], [sx + 4, sy - 5], 0.6); ink([[sx - 11, sy - 3], [sx, sy - 1.6], [sx + 13, sy - 3]], 0.7);
    // needle roof
    const ty = y - th, m = tx + tw / 2; const base = [[tx - 4, ty + 2], [tx + tw + 4, ty + 2]];
    wash([base[0], [m - 9, ty - 20], [m, ty - 92], [m + 9, ty - 20], base[1]], '#8c5a4c'); wash([[m, ty - 92], [m + 9, ty - 20], base[1], [m + 6, ty + 2]], '#5f434a');
    clip([base[0], [m - 9, ty - 20], [m, ty - 92], [m + 9, ty - 20], base[1]], () => { for (let i = 0; i < 24; i++) { const Y = ty + 1 - i * 3.9; ink([[tx - 6, Y], [m, Y + 1.4], [tx + tw + 6, Y]], R(0.45, 0.8), { a: 0.7, b: 1, far: f }); for (let k = 0; k < 9; k++) { const X = R(tx - 4, tx + tw + 4); L([X, Y], [X, Y - 3.6], 0.45, { far: f }); } } });
    ink([base[0], [m - 9, ty - 20], [m, ty - 92]], 0.9, { a: 1, b: 0.8, far: f }); ink([base[1], [m + 9, ty - 20], [m, ty - 92]], 1.6, { a: 1, b: 0.8, far: f }); L(base[0], base[1], 1.8);
    if (S.win) { wash([base[0], [m - 9, ty - 20], [m, ty - 92], [m - 1, ty - 40], [m - 5, ty - 18], [tx + 9, ty + 1]], '#f8f7f1'); cap([tx - 4, ty + 2], [tx + tw + 4, ty + 2], 2.6); }
    L([m, ty - 91], [m, ty - 106], 1.2); L([m - 3.4, ty - 101], [m + 3.4, ty - 101], 1.1);
    // graveyard wall
    const wall = () => cap([x - 36, y - 11.5], [x + 204, y - 11.5], 4);
    wash([[x - 34, y + 6], [x - 34, y - 9], [x + 200, y - 9], [x + 200, y + 6]], '#d9d0bb'); wash([[x - 36, y - 9], [x - 34, y - 12.5], [x + 202, y - 12.5], [x + 204, y - 9]], '#a09a8d'); L([x - 36, y - 9], [x + 204, y - 9], 1); for (let i = 0; i < 70; i++) { const X = R(x - 32, x + 192), Y = R(y - 6, y + 3); L([X, Y], [X + R(3, 7), Y], 0.45); if (r() < 0.6) L([X, Y], [X, Y - 2.4], 0.4); } wall();
  };

  // Three low arches of dressed stone; every wedge is cut to its place.
  const bridge = (x, y, w) => {
    const deckY = (u) => y - 27 - 13 * Math.sin(u * Math.PI), A = [[0.19, 21, 17], [0.5, 26, 24], [0.81, 21, 17]].map(([u, a, h]) => ({ cx: x + w * u, a, h }));
    const top = []; for (let i = 0; i <= 24; i++) top.push([x + (w * i) / 24, deckY(i / 24)]);
    const under = [[x + w, y + 3]]; for (const q of A.slice().reverse()) { for (let i = 0; i <= 14; i++) { const a = (i / 14) * Math.PI; under.push([q.cx + Math.cos(a) * q.a, y + 2 - Math.sin(a) * q.h]); } } under.push([x, y + 3]);
    // the far side of each vault first
    for (const q of A) { const p = []; for (let i = 0; i <= 14; i++) { const a = (i / 14) * Math.PI; p.push([q.cx + Math.cos(a) * q.a, y + 2 - Math.sin(a) * q.h]); } wash(p, '#5d6f6b'); clip(p, () => { const l = p.map(([a, b]) => [a + 6, b + 3.5]); wash(l, '#8fb9a6'); lay((t) => [q.cx - q.a + t * 10, y + 2], (t) => [q.cx - q.a + 2 + t * 14, y - q.h], 1.5, 0.7, () => 0.85, { len: 10 }); }); }
    wash([...top, ...under], '#d3c7ad', { rim: 1.4 });
    clip([...top, ...under], () => {
      for (let j = 0; j < 9; j++) { const Y = y - 1 - j * 5; let X = x + R(-6, 0); while (X < x + w) { const l = R(6, 13); const c = r(); if (c < 0.4) wash([[X, Y], [X + l, Y], [X + l, Y - 5], [X, Y - 5]], S.pick(['#c2b294', '#ded5c0', '#b3a78f', '#cfbd98']), { alpha: 0.8 }); if (r() < 0.75) L([X, Y + R(-0.4, 0.4)], [X + l, Y + R(-0.4, 0.4)], 0.55); if (r() < 0.8) L([X + l, Y], [X + l, Y - 5], 0.5); X += l; } }
      lay((t) => [x + t * w, deckY(t) + 5], (t) => [x + t * w + 1, deckY(t) + 11], 2.6, 0.5, () => 0.7, { len: w });
    });
    for (const q of A) { const n = q.a > 22 ? 15 : 13; for (let i = 0; i < n; i++) { const a0 = (i / n) * Math.PI, a1 = ((i + 1) / n) * Math.PI, g = 1 + 6.5 / q.a, gh = 1 + 6.5 / q.h; const P = (a, k, kk) => [q.cx + Math.cos(a) * q.a * k, y + 2 - Math.sin(a) * q.h * kk]; wash([P(a0, 1, 1), P(a1, 1, 1), P(a1, g, gh), P(a0, g, gh)], S.pick(['#e6dcc4', '#d8ccb1', '#efe6d1'])); L(P(a0, 1, 1), P(a0, g, gh), 0.7); L(P(a0, 1, 1), P(a1, 1, 1), 1.2); L(P(a0, g, gh), P(a1, g, gh), 0.6); } }
    const para = top.map(([a, b]) => [a, b - 7]); wash([...top, ...para.slice().reverse()], '#e2d8c1'); ink(top, 1.1, { a: 0.8, b: 0.8 }); ink(para, 1.2, { a: 0.8, b: 0.8 }); ink(para.map(([a, b]) => [a, b + 2.2]), 0.5, { a: 0.8, b: 0.8 });
    if (S.win) for (let i = 0; i < 24; i++) cap(para[i], para[i + 1], 3.6);
    const al = along(para); for (let t = 0.02; t < 1; t += R(0.03, 0.055)) { const p = al(t); L(p, [p[0], p[1] + 7], 0.55); }
    for (const q of [[x + w * 0.345], [x + w * 0.655]]) { const X = q[0]; wash([[X - 7, y + 4], [X - 5, y - 14], [X, y - 18], [X + 5, y - 14], [X + 7, y + 4]], '#bfb296'); wash([[X, y - 18], [X + 5, y - 14], [X + 7, y + 4], [X, y + 4]], '#93897a'); L([X, y - 18], [X, y + 4], 1); ink([[X - 7, y + 4], [X - 5, y - 14], [X, y - 18], [X + 5, y - 14], [X + 7, y + 4]], 1, { straight: 1, a: 1, b: 1 }); lay((t) => [X + 1 + t * 5, y - 14], (t) => [X + 1 + t * 5.5, y + 3], 1.5, 0.5, () => 0.7, { len: 5 }); }
  };

  // Grey heron, one leg drawn up, bill down the wind.
  const heron = (x, y, k) => {
    const P = (a) => a.map(([p, q]) => [x + p * k, y + q * k]);
    ink(P([[0, 0], [0.4, -8], [0.2, -14]]), 1.3 * k, { a: 1, b: 1, color: S.tone('#c98a4e') }); ink(P([[3, -13], [5.5, -8], [2.4, -6]]), 1.1 * k, { a: 1, b: 0.8, color: S.tone('#a87446') });
    wash(P([[-6, -26], [-2, -29], [4, -25], [10, -16], [15, -8], [9, -11], [3, -12.5], [-3, -16]]), '#9fb0bf', { curve: 1 }); wash(P([[5, -18], [10, -15], [16, -6.5], [9, -10.5]]), '#38485a');
    for (const [a, b] of [[-2, 0], [0, 2.2], [2, 4.2]]) ink(P([[a, -26 + b], [5 + a * 0.5, -20 + b], [11 + a * 0.3, -12 + b * 0.6]]), 0.6 * k);
    wash(P([[-6, -25], [-8, -30], [-5, -35], [-4, -40], [-6, -44], [-9, -45], [-6, -47], [-2, -45], [-1, -40], [-2.4, -35], [-4.6, -30], [-1, -27], [-3, -23]]), '#f3f0e6', { curve: 1 }); ink(P([[-3, -24], [-4.6, -30], [-2.2, -35], [-1, -40], [-2.4, -45]]), 0.8 * k); ink(P([[-7.4, -29], [-5, -35], [-4.4, -40]]), 0.4 * k);
    for (let i = 0; i < 4; i++) ink(P([[-6.2 + i * 0.6, -28 + i], [-7.4 + i * 0.8, -23 + i]]), 0.5 * k);
    ink(P([[-8, -45.8], [-13, -45], [-19, -43.4]]), 2.2 * k, { a: 1, b: 0.1, at: 0.05, color: S.tone('#e2a03c') }); ink(P([[-8, -45], [-19, -43.3]]), 0.5 * k, { a: 1, b: 0.4 });
    ink(P([[-7.6, -46.6], [-4, -47.2], [0, -45.4], [4, -42]]), 1.5 * k, { a: 0.5, b: 0.05, at: 0.35 }); ink(P([[-7.2, -45.7], [-6.6, -45.8]]), 0.8 * k, { a: 1, b: 1 });
  };
  return { cap, jetty, boat, boathouse, hayrack, church, bridge, heron, post, board, roof, boards, L };
}
