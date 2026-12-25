"""things.py: one function for each kind of thing, sewn the way embroiderers sew it. All take the cloth c, a place and a size in design pixels.
Light comes from the upper right, warm; shade is blue."""
from sew import *
PI = math.pi
def sway(r, n, a, k=1.): return np.cumsum(r.normal(0, a, n)) * k

# ---------- sky
def sky(c, A, tone, w=4.6, L=120, bend=30):
    """laid silk in long quiet rows that bend a little, tone(x, y) -> colour"""
    c.rows(A, 0, L, w, tone, warp=lambda u, v: (noise(u / 420 + 9, v / 260) - .5) * bend * 2, sheen=.16, arch=.12, shadow=.15, jit=.022, base=.95, twist=-.42)
def cloud(c, x, y, W, H, seed, tone, w=4.2, lit_='#fff1da', mid='#eadcd2', dark='#a3a8bf'):
    """a cumulus: billows heaped by chance on a level base, long and short stitch turning round each billow, its base dissolving into the rows of the sky"""
    r = np.random.default_rng(seed); k = .5; w2, h2 = int(W * k * 1.3), int(H * k * 1.5); yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32); X, Y = (xx / k - W * .15), (yy / k - H * .3); nx, ny = (noise(X / 46 + seed, Y / 40, 3) - .5) * 58, (noise(X / 46 + 40, Y / 40 + seed, 3) - .5) * 46; X2, Y2 = X + nx * min(1, H / 150), Y + ny * min(1, H / 150); h = np.full(xx.shape, -9., np.float32)
    tops = [(r.uniform(.16, .84), r.uniform(.62, 1)) for _ in range(3)] + [(r.uniform(.3, .7), 1.)]
    env = lambda u: max(.16, max(t * math.exp(-((u - q) / .17) ** 2) for q, t in tops)) * math.sin(PI * min(1, max(0, u))) ** .5
    for i in range(46):
        u = r.beta(1.5, 1.5); e = env(u) * H; v = r.random() ** .75; R = H * r.uniform(.17, .30) * (1.1 - .42 * v); cy = H - v * max(0, e - R) - R * .5; q = 1 - ((X2 - u * W) ** 2 + ((Y2 - cy) * 1.12) ** 2) / R ** 2; h = np.maximum(h, np.where(q > 0, np.sqrt(np.maximum(q, 0)) * R + v * H * .1 + i % 7, -9))
    m = (h > 0) & (Y < H * (.94 + .1 * noise(X / 70, X * 0 + seed))); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); hs = cv2.GaussianBlur(np.where(m > 0, h, 0), (0, 0), 5.5); gy, gx = np.gradient(hs); lum = np.clip(.52 + (gx * -.62 + gy * .75) * -.55 * -1, 0, 1)
    lum = np.clip(.5 - (gx * .62 * 1.0 - gy * .75) * .42, 0, 1); lum = lum * .60 + .46 * np.clip(1.02 - Y / H, 0, 1) - .03; ang = np.arctan2(gy, gx) + PI / 2; ang = (ang + PI / 2) % PI - PI / 2; ang = ang * .72; ox, oy = x - W * .15, y - H * .3; A = Area(arr=m * 255, at=(ox, oy), k=k)
    get = lambda G, a, b: G[np.clip(((b - oy) * k).astype(int), 0, h2 - 1), np.clip(((a - ox) * k).astype(int), 0, w2 - 1)]
    def col(a, b):
        t = get(lum, a, b); q = ramp([(.16, dark), (.46, mid), (.70, lit_), (1, '#fffaf0')], t); s_ = tone(a, b); f = ease(.62, 1.02, (b - y) / H) * .85; return q * (1 - f)[..., None] + s_ * f[..., None]
    c.fur(A, lambda a, b: get(ang, a, b), 32, w * .84, col, cover=2.9, order=lambda a, b: get(lum, a, b) * 40 - (b - y) * .2, sheen=.2, shadow=.13, jit=.015, base=.96, wob=.12, twist=-.45)

# ---------- land
def fells(c, view, k, layers, tone, W0=0):
    """hills out of real heights (heights.py): long and short stitch down the line water would run. layers = [(near m, far m, stitch, thread)], far ones first"""
    d, z, sx, sf = view['d'], view['z'], view['sx'], view['sf']; H, W = d.shape; g = lambda G, a, b: G[np.clip((b * k).astype(int), 0, H - 1), np.clip((a * k).astype(int), 0, W - 1)]
    for near, far, L, w in layers:
        m = ((d >= near) & (d < far)).astype(np.uint8); 
        if not m.any(): continue
        A = Area(arr=m * 255, at=(W0, 0), k=k); sx2, sf2 = cv2.GaussianBlur(sx, (0, 0), 2.5), cv2.GaussianBlur(sf, (0, 0), 2.5)
        turn = lambda a, b: np.arctan2(np.abs(g(sf2, a, b)) + .16, np.clip(-g(sx2, a, b) * 1.5, -1, 1) + (noise(a / 40, b / 30) - .5) * .25)
        c.fur(A, turn, L, w, lambda a, b: tone(a, b, g(d, a, b), g(z, a, b), g(sx, a, b), g(sf, a, b)), cover=2.2, sheen=.32, shadow=.42, wob=.16)
        # the ridge, one fine line of split stitch
        top = np.argmax(m, 0).astype(np.float32); has = m.any(0); xs = np.arange(W)[has][::6]; 
        if len(xs) > 8:
            p = np.stack([xs / k, top[has][::6] / k + 1], 1); cut = np.nonzero(np.hypot(*np.diff(p, axis=0).T) > 40)[0]
            for seg in np.split(p, cut + 1):
                if len(seg) > 4:
                    q = seg[len(seg) // 2]; cc = tone(np.array([q[0]]), np.array([q[1] + 6]), *[g(G, np.array([q[0]]), np.array([q[1] + 6])) for G in (d, z, sx, sf)])[0]; c.split(seg, w * .9, cc * 1.12, 26, shadow=.3)

# ---------- trees
def limb(c, p, w0, w1, cols, w=3.2):
    """a trunk or a bough in stem stitch rows side by side, shade left to light right"""
    p = np.asarray(p, np.float32); n = max(1, int(round(w0 / (w * .8)))); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; o = np.stack([-d[:, 1], d[:, 0]], 1); o = o * np.where(o[:, :1].mean() < 0, -1, 1); ww = np.linspace(w0, w1, len(p))[:, None]
    for i in range(n): f = (i + .5) / n - .5 if n > 1 else 0; c.stem(p + o * ww * f, max(1.6, w * (1 if n > 1 else w1 / w * .5 + .5)), ramp([(0, cols[0]), (.6, cols[1]), (1, cols[2])], (i + .5) / n), sheen=.25)
def tuft(c, r, x, y, R, cols, n, L, w, turn=None, flat=1., spread=1.):
    """a bunch of leaves: seed stitches that fall outward from the heart of the bunch, dark ones first, the lit ones last and to the right"""
    a = r.uniform(0, 2 * PI, n); q = np.sqrt(r.random(n)) * R; dx, dy = np.cos(a) * q, np.sin(a) * q * flat; t = np.clip(.46 + (dx * .42 - dy / flat * .62) / R * .72 + r.normal(0, .14, n), 0, 1); i = np.argsort(t + r.normal(0, .1, n)); dx, dy, t = dx[i], dy[i], t[i]
    g = np.arctan2(dy + R * .22, dx) if turn is None else turn(dx, dy); g = g + r.normal(0, .42 * spread, n); l = L * r.uniform(.6, 1.25, n) / 2; X, Y = x + dx, y + dy; c.many(X - np.cos(g) * l, Y - np.sin(g) * l, X + np.sin(g) * l * .12, Y - np.cos(g) * l * .12, X + np.cos(g) * l, Y + np.sin(g) * l, w * r.uniform(.8, 1.15, n), ramp([(i_ / (len(cols) - 1), q_) for i_, q_ in enumerate(cols)], t) * (1 + r.normal(0, .06, n))[:, None], sheen=.42, shadow=.5)
def oak(c, x, y, h, seed, cols=('#4a2f22', '#7d4a24', '#b06f2c', '#d9a044', '#f0c468'), wide=1.05, k=1.):
    """a broadleaf tree: bole and boughs in stem stitch, then bunches of leaves on every bough, sky between them"""
    r = np.random.default_rng(seed); bark = ('#2f2622', '#5a463a', '#92745a'); w = max(2.2, min(4., h / 80)) * k; ends = []
    def grow(px, py, a, l, wd, lev):
        n = 7; aa = a + np.r_[0, np.cumsum(r.normal(0, .1, n - 1))]; p = np.cumsum(np.vstack([[px, py], np.stack([np.cos(aa), np.sin(aa)], 1) * l / n]), 0); limb(c, p, wd, wd * .66, bark, w * .9); q = p[-1]
        if lev == 0 or wd < 2: ends.append((*q, lev)); return
        m = 3 if lev > 1 else 2
        for j in range(m): grow(*q, a * .82 + -PI / 2 * .18 + (j - (m - 1) / 2) * r.uniform(.55, .85) + r.normal(0, .1), l * r.uniform(.6, .82), wd * .62, lev - 1)
        if lev > 1: q = p[4]; grow(*q, a + r.choice([-1, 1]) * r.uniform(.8, 1.1), l * .6, wd * .4, lev - 2)
    grow(x, y, -PI / 2 + r.normal(0, .05), h * .27, h * .075, 3); ends = np.array(ends)[:, :2]
    # the crown: bunches at the ends and between, held in a broad uneven dome
    cx, cy = x, y - h * .62; B = [(ex, ey, h * r.uniform(.085, .125)) for ex, ey in ends]
    for _ in range(int(26 * wide)):
        a, q = r.uniform(0, 2 * PI), r.random() ** .5; B.append((cx + math.cos(a) * q * h * .43 * wide, cy + math.sin(a) * q * h * (.33 if math.sin(a) < 0 else .25), h * r.uniform(.08, .125)))
    B.sort(key=lambda b: -abs(b[0] - cx) * .3 + b[1] * -.5 + r.normal(0, h * .08))
    for bx, by, R in B:
        dx, dy = (bx - cx) / (h * .45 * wide), (by - cy) / (h * .33); s = np.clip(.5 + dx * .24 - dy * .30, 0, 1); cc = [mix(q, cols[0], .55 * (1 - s)) for q in cols]; tuft(c, r, bx, by, R, cc, int(max(30, R * R / (w * w) * 1.5)), w * 2.5, w * .92, flat=.74, spread=1.5)
def birch(c, x, y, h, seed, cols=('#8a6420', '#c08c2a', '#e6b83c', '#f7dc7a')):
    """a birch: white bole with black marks, thin boughs that rise and hang, small leaves strung along them"""
    r = np.random.default_rng(seed); w = max(2., min(3.4, h / 85)); lean = r.normal(0, .05) * h; T = curve([(x, y), (x + lean * .3, y - h * .35), (x + lean * .7, y - h * .7), (x + lean, y - h * .97)]); B = []
    for i in range(int(20)):
        t = r.uniform(.28, .97); q = T[int(t * (len(T) - 1))]; s = 1 if i % 2 else -1; l = h * .30 * (1.08 - t) ** .6 * r.uniform(.6, 1.15); B.append((s, curve([q, (q[0] + s * l * .5, q[1] - l * .55), (q[0] + s * l * .95, q[1] - l * .25), (q[0] + s * l * 1.12, q[1] + l * r.uniform(.3, .75))])))
    B.sort(key=lambda b: r.random())
    for i, (s, b) in enumerate(B):
        c.split(b, w * .55, '#5c4238', shadow=.2); p = along(b, max(6, int(length(b) / (w * 1.5)))); n = len(p) * 4; j = r.integers(len(p) // 5, len(p), n); X, Y = p[j, 0] + r.normal(0, w * 2.6, n), p[j, 1] + np.abs(r.normal(0, w * 4.2, n)) - w * 2; t = np.clip(.42 + (X - x) / h * .9 + (y - h * .55 - Y) / h * .6 + r.normal(0, .22, n), 0, 1); a = PI / 2 + r.normal(0, .5, n); l = w * r.uniform(.9, 1.7, n) * .9; k = np.argsort(t); c.many((X - np.cos(a) * l)[k], (Y - np.sin(a) * l)[k], X[k], Y[k], (X + np.cos(a) * l)[k], (Y + np.sin(a) * l)[k], w * 1.05, ramp([(i_ / 3, q_) for i_, q_ in enumerate(cols)], t[k]), sheen=.45, shadow=.45)
        if i == 11:
            wd = max(3.5, h * .034); A, D = ribbon(T, [wd, wd * .8, wd * .3]); c.satin(A, D, w * .9, lambda q: '#efe8dc', sheen=.35)
            for t in r.uniform(.02, .75, int(h / 14)): q = T[int(t * (len(T) - 1))]; e = wd * (.5 - t * .3); f = r.choice([-1, 1]); c.one(q[0] - e * f, q[1], q[0] + e * f * r.uniform(-.2, .7), q[1] + w * .3, w * .8, '#3a302c', shadow=.1)
def conifer(c, x, y, h, seed, cols, wide=.36, droop=.35, open_=.0, bark=('#33261f', '#5d4433', '#8d6a4c')):
    """spruce (dark, close, hanging) or larch (gold, open, light): tiers of boughs, each a spray of small stitches along its own bent twig, no two alike"""
    r = np.random.default_rng(seed); w = max(1.9, min(3.6, h / 90)); lean = r.normal(0, .012) * h; limb(c, [(x, y), (x + lean / 2, y - h / 2), (x + lean, y - h)], max(w * 1.2, h * .03), w * .7, bark, w * .8); v = .03; S = []
    while v < .93:
        for s in (-1, 1):
            if r.random() < open_: continue
            S.append((v + r.normal(0, .008), s, h * wide * v ** .85 * r.uniform(.72, 1.18) * .62 + w))
        if v > .1: S.append((v, r.choice([-1, 1]) * .35, h * wide * v ** .85 * .5))
        v += (.021 + .02 * r.random()) * (1 + open_)
    for v, s, l in S:
        px, py = x + lean * (1 - v), y - h * (1 - v); q = curve([(px, py), (px + s * l * .5, py + l * droop * .35), (px + s * l, py + l * droop * (1.0 if droop > .2 else .4) - l * .06)], n=5); p = along(q, max(3, int(l / (w * 1.0)))); n = len(p)
        for o in range(2):
            t = np.linspace(0, 1, n); tone = np.clip(.18 + .32 * t + .16 * (s > 0) + (.2 if o else 0) + r.normal(0, .11, n), 0, 1); L = w * r.uniform(1.6, 3.2, n) * (1.15 - .5 * t); a = PI / 2 - np.sign(s) * r.uniform(.25, .95, n); X, Y = p[:, 0] + r.normal(0, w * .3, n), p[:, 1] - o * w * .8; c.many(X, Y, X + np.cos(a) * L * .5 + 0, Y + np.sin(a) * L * .55, X + np.cos(a) * L, Y + np.sin(a) * L, w, ramp([(i_ / (len(cols) - 1), q_) for i_, q_ in enumerate(cols)], tone), sheen=.35, shadow=.5)
def pine(c, x, y, h, seed, cols=('#16302c', '#28483a', '#4a6a44', '#8a9a58')):
    """a Scots pine: tall bare bole that turns to fox red above, crooked boughs, flat pads of needles sewn as fans"""
    r = np.random.default_rng(seed); w = max(2., min(3.6, h / 90)); T = curve([(x, y), (x + r.normal(0, .02) * h, y - h * .3), (x + r.normal(.02, .03) * h, y - h * .62), (x + r.normal(0, .04) * h, y - h * .9)]); n = len(T); limb(c, T[:n // 2 + 1], h * .045, h * .036, ('#3a2a26', '#6e4e40', '#a07658'), w); limb(c, T[n // 2:], h * .036, h * .014, ('#7a3f26', '#b9683a', '#eaa066'), w); P = [(T[-1][0], T[-1][1] - h * .02, h * .15)]
    for i, t in enumerate((.52, .62, .7, .78, .86, .93)):
        q = T[int(t * (n - 1))]; s = 1 if (i + seed) % 2 else -1; l = h * r.uniform(.14, .27) * (1.35 - t * .5); e = (q[0] + s * l, q[1] - l * r.uniform(.15, .5)); limb(c, curve([q, (q[0] + s * l * .5, q[1] - l * .02), e]), h * .015, h * .008, ('#7a3f26', '#b9683a', '#eaa066'), w * .8); P += [(e[0], e[1] - h * .012, h * r.uniform(.09, .14)), (q[0] + s * l * .5, q[1] - l * .22, h * r.uniform(.07, .1))]
    for px, py, R in sorted(P, key=lambda p: p[1] * -1): tuft(c, r, px, py, R, cols, int(R * R / (w * w) * 1.1), w * 3.6, w * .9, turn=lambda dx, dy: np.arctan2(-R * .5 - np.abs(dy), dx * 1.3), flat=.42)
def farwood(c, x0, x1, base, h, seed, dens=1., palette=None, haze=('#8f93a4', .25), w=2.4):
    """a wood in the distance: small trees of every kind crowded behind one another, the further ones paler"""
    r = np.random.default_rng(seed); kinds = palette or [('b', ['#5a3524', '#9a5a2a', '#cf8f3c']), ('b', ['#5d4a22', '#a07a2a', '#dcb24c']), ('b', ['#3c4630', '#66703c', '#a3a052']), ('c', ['#1d332f', '#2f4d40', '#56704e']), ('l', ['#7a5320', '#bd8a34', '#ecc668']), ('b', ['#57302a', '#8f4a34', '#c47a4a'])]
    for row in range(3):
        x = x0
        while x < x1:
            k, cs = kinds[r.integers(len(kinds))]; H = h(x) * (1.15 - .28 * row) * r.uniform(.6, 1.12); by = base(x) - (2 - row) * h(x) * .16; f = haze[1] * (1 - row * .3); cs = [mix(q, haze[0], f) for q in cs]
            if k == 'b':
                R = H * .36
                for j in range(5): tuft(c, r, x + r.normal(0, R * .5), by - H * .22 - r.random() * H * .5, R * r.uniform(.5, .75), cs, int(max(16, R * R / (w * w) * .8)), w * 2.3, w, flat=.85, spread=1.6)
            else:
                n = int(H / (w * 1.25)); t = np.linspace(.02, 1, n) ** .9; l = (H * (.17 if k == 'c' else .15) * t + w) * r.uniform(.55, 1.6, n)
                for s in (-1, 1): X = np.full(n, x, np.float32); Y = by - H * (1 - t); c.many(X, Y, X + s * l * .5, Y + l * .4, X + s * l, Y + l * r.uniform(.5, .95, n), w * 1.15, ramp([(0, cs[0]), (.5, cs[1]), (1, cs[2])], np.clip(.3 + .25 * (s > 0) + r.normal(0, .16, n), 0, 1)), sheen=.3)
            x += h(x) * r.uniform(.22, .5) / dens

# ---------- the house by the water
def boathouse(c, x, y, W, seed=1):
    """a stone boathouse seen from the lake: x, y = where its front left corner meets the water, W = width of the gable. Laid stones, a slate roof course by course, green doors under an arch"""
    r = np.random.default_rng(seed); k = W / 150; H, G, S = 112 * k, 104 * k, 128 * k; P = lambda u, v: (x + u * k, y - v * k); w = 2.9 * min(1.2, max(.75, k ** .5))
    def wall(poly, tone):
        A = Area(np.array(poly)); c.ground(A, tone, .55); v = poly[0][1]; ymin = min(p[1] for p in poly); row = 0
        while v > ymin:
            hh = r.uniform(9, 13) * k; u = min(p[0] for p in poly) - r.uniform(0, 16) * k
            while u < max(p[0] for p in poly):
                l = r.uniform(11, 27) * k; q = np.array([[u + 1, v - hh + 1], [u + l - 1, v - hh + 1], [u + l - 1, v - 1], [u + 1, v - 1]]); m = A.inside(np.array([u + l / 2]), np.array([v - hh / 2]))[0]
                if m or A.inside(q[:, 0], q[:, 1]).any():
                    cc = mix(tone, ['#8c8f94', '#b7a58a', '#6f7a80', '#c9b698', '#9a8472'][r.integers(5)], r.uniform(.2, .6)) * r.uniform(.85, 1.1); n = int(hh / (w * .8)); yy = np.linspace(v - hh + w * .5, v - w * .4, n); a, b = np.full(n, u + 1.2), np.full(n, u + l - 1.2)
                    for i in range(n):
                        xs = np.linspace(a[i], b[i], 12); o = A.inside(xs, np.full(12, yy[i]))
                        if o.sum() > 1: c.one(xs[o][0], yy[i], xs[o][-1], yy[i] + r.normal(0, .4), w, cc, sheen=.2)
                u += l
            v -= hh
    # roof first where it lies behind, then side wall, gable, roof slope
    wall([P(150, 0), P(150 + 118, 6), P(150 + 118, 104), P(150, 108)], rgb('#a8937a') * 1.08); wall([P(0, 0), P(150, 0), P(150, 110), P(75, 200), P(0, 110)], rgb('#8b8680') * .92)
    a0, a1, b0, b1 = np.array(P(75, 208)), np.array(P(200, 206)), np.array(P(160, 98)), np.array(P(284, 94)); n = 11
    Rf = Area(np.array([a0, a1, b1, b0])); c.shade(Rf, -4 * k, 5 * k, 5 * k, .4); c.ground(Rf, '#4c5866', .7)
    for i in range(n - 1, -1, -1):
        t0, t1 = i / n, (i + 1.5) / n; p0, p1, q0, q1 = a0 + (b0 - a0) * t0, a1 + (b1 - a1) * t0, a0 + (b0 - a0) * min(1.03, t1), a1 + (b1 - a1) * min(1.03, t1); m = 13
        for j in range(m + 1):
            f0, f1 = np.clip((j - .5 * (i % 2)) / m, 0, 1), np.clip((j + 1 - .5 * (i % 2)) / m, 0, 1)
            if f1 - f0 < .02: continue
            cc = mix('#66748a', ['#8a97a6', '#56626f', '#7d7f86', '#a39a90', '#6f7d6c'][r.integers(5)], r.uniform(.2, .75)) * (1.12 + .05 * r.normal()); c.satin([p0 + (p1 - p0) * f0, p0 + (p1 - p0) * f1], [q0 + (q1 - q0) * f0, q0 + (q1 - q0) * f1], w, cc, sheen=.55, arch=.3)
        e = a0 + (b0 - a0) * min(1.02, (i + 1) / n), a1 + (b1 - a1) * min(1.02, (i + 1) / n); c.split([e[0], e[1]], 1.7, '#2c3542', 15, shadow=.35, alpha=.85)
    c.couch([a0, a1], w * 1.7, '#7a7a80', '#4a4a52'); barge = '#efe6d2'
    for q in (P(-9, 98), P(160, 97)): c.satin(*ribbon(along([P(75, 207), q], 12), [8 * k, 8 * k]), w, barge, sheen=.3, shadow=.6)
    # the arch, the dark inside it, the doors folded back
    arch = lambda m, top: np.vstack([[P(75 - m, -2)], [P(75 - m * math.cos(t), top - m + m * math.sin(t)) for t in np.linspace(0, PI, 15)], [P(75 + m, -2)]]); c.satin(arch(49, 98), arch(38, 87), w * 1.1, lambda t: lit('#c2ae90', .85 + .2 * math.sin(t * 60)), sheen=.2); D = Area(arch(39, 88)); c.rows(D, 0, 40, w, lambda a, b: mix('#1b2126', '#35403c', np.clip((b - y + 80 * k) / (80 * k), 0, 1)), sheen=.15)
    for s, wd in ((-1, 27), (1, 18)):
        e = 75 + s * 38; tops = lambda u: 50 + math.sqrt(max(0, 38 ** 2 - (u - 75) ** 2)); us = np.linspace(e, e - s * wd, 9); A = [P(u, tops(u) - 1) for u in us]; B = [P(u, 1) for u in us]; c.satin(A, B, w * 1.15, lambda t: lit('#3f6f5e' if s < 0 else '#5b9078', .8 + .25 * (int(t * 5) % 2)), sheen=.4, arch=.2)
        c.stem([P(e, 24), P(e - s * wd, 24)], w, '#2f5546'); c.stem([P(e, 62), P(e - s * wd, 62)], w, '#2f5546')
    c.satin([P(66, 128), P(84, 128)], [P(66, 156), P(84, 156)], w, '#2a3138'); c.split(np.array([P(65, 127), P(85, 127), P(85, 157), P(65, 157), P(65, 127)]), w * .9, barge, 14 * k); c.split([P(75, 128), P(75, 156)], w * .7, barge); c.split([P(66, 142), P(84, 142)], w * .7, barge)
    for u in (196, 236): c.satin([P(u, 46), P(u + 17, 46)], [P(u, 74), P(u + 17, 74)], w, '#33404a'); c.split(np.array([P(u, 45), P(u + 17, 45), P(u + 17, 75), P(u, 75), P(u, 45)]), w * .9, barge, 14 * k)

# ---------- water
def water(c, A, above, hor, tone, clear, w=lambda t: 4.4, L=110, ripple=1., stretch=1.0, seed=2):
    """long flat stitches that ask what stands above them. above = the finished picture (h*W*3, design size), hor = the line where it is mirrored, may be a function of x; tone(x, y) -> (own colour of the water, share of it); clear(x, y) = how thick the thread lies, 1 hides the bottom"""
    a = cv2.GaussianBlur(above, (0, 0), 2.2); hh = a.shape[0]
    def col(x, y):
        hr = hor(x) if callable(hor) else hor; d = np.maximum(0, y - hr); wob = (noise(x / 150 + 3, y / 7 + seed) - .5) * (4 + d * .075) * ripple + (noise(x / 40, y / 3.1) - .5) * (1 + d * .03) * ripple; dy = (noise(x / 170 + 70, y / 9) - .5) * (4 + d * .20) * ripple; sy = np.clip(hr - 4 - (d * stretch + dy), 0, hh - 1).astype(int); q = a[sy, np.clip((x + wob).astype(int), 0, a.shape[1] - 1)]; own, s = tone(x, y); own = rgb(own); return q * (1 - s)[..., None] + own * s[..., None]
    c.rows(A, 0, L, 4.4 if not callable(w) else w(0), col, warp=lambda u, v: (noise(u / 190 + 5, v / 60) - .5) * 7, sheen=lambda x, y: .22, arch=.1, shadow=lambda x, y: .22 * clear(x, y), twist=-.3, jit=.02, base=0, alpha=clear)
def streak(c, x, y, W, H, col, seed=0, w=3.8, alpha=.9):
    """a thin bank of far cloud: long level stitches in a lens that frays at its ends"""
    r = np.random.default_rng(seed); n = int(H / (w * .8))
    for i in range(n):
        v = (i + .5) / n * 2 - 1; l = W * .5 * math.sqrt(1 - v * v * .9) * r.uniform(.7, 1.05); q = x - l + r.normal(0, W * .05) + v * W * .06; e = q + 2 * l
        while q < e: m = min(e, q + r.uniform(50, 120)); c.one(q, y + v * H / 2 + r.normal(0, .5), m + 4, y + v * H / 2 + r.normal(0, .5), w, col, sheen=.2, arch=.1, shadow=.12, alpha=alpha, twist=-.4); q = m
def ring(c, x, y, R, col, w=3, f=.2, seed=0):
    """a ring on the water: broken arcs of flat stitches, a dark one behind each light one, the near lip brightest"""
    r = np.random.default_rng(seed)
    for q, dy, dark in ((1., -w * .9, 1), (1., 0, 0), (.6, -w * .8, 1), (.6, 0, 0), (.24, 0, 0)):
        a = r.uniform(0, 6)
        e = a + 6.2
        while a < e:
            l = r.uniform(.35, 1.0); near = .5 + .5 * math.sin(a + l / 2); t = np.linspace(a, min(a + l, e), 7); wob = 1 + r.normal(0, .03)
            if r.random() < .55 + .5 * near: c.split(np.stack([x + np.cos(t) * R * q * wob, y + dy + np.sin(t) * R * f * q * wob], 1), w * (.65 + .5 * near) * (.85 if q < 1 else 1), '#2c4f5c' if dark else mix('#a9c6ca', col, near), 20, shadow=.12, alpha=.6 if dark else .92, sheen=.7)
            a += l + r.uniform(.03, .2)

# ---------- living things
def swan(c, x, y, k, flip=False):
    """a mute swan on the water. x, y = middle of its water line, k = size (1 = 560 wide). Down in long and short stitch along the body, every wing feather a fishbone leaf, bill and mask in satin"""
    s = -1 if flip else 1; P = lambda a: np.stack([x + s * (np.asarray(a, np.float32)[..., 0] - 385) * k, y + (np.asarray(a, np.float32)[..., 1] - 1100) * k], -1); w = 3.0; r = np.random.default_rng(4); W, S1, S2 = rgb('#fffaf0') * 1.08, rgb('#efece9'), rgb('#adb6ca'); up = lambda a: a if not flip else PI - a
    body = P(curve([(118, 988), (165, 990), (230, 985), (330, 940), (450, 930), (545, 985), (610, 985), (636, 1040), (622, 1090), (560, 1106), (330, 1106), (210, 1086), (150, 1035)], True)); A = Area(body); c.shade(A, -3, 5, 5, .3); yy = lambda b: (b - (y - 200 * k)) / (200 * k)
    lx = (lambda a: (a - x) / (280 * k)); c.fur(A, lambda a, b: up(np.full(a.shape, .16)) + (noise(a / 40, b / 30) - .5) * .5, 30, w, lambda a, b: ramp([(0, W), (.45, W), (.8, S1), (1, S2)], np.clip(yy(b) - .10 * lx(a) + (noise(a / 26, b / 9) - .5) * .3, 0, 1)), sheen=.5, shadow=.32, cover=2.6)
    neck = P(curve([(588, 1106), (600, 1070), (603, 1010), (578, 930), (552, 850), (541, 795), (552, 758), (584, 752)], n=10)); e0, e1 = ribbon(neck, [70 * k, 92 * k, 84 * k, 62 * k, 50 * k, 47 * k, 50 * k, 44 * k]); N = Area(np.vstack([e0, e1[::-1]]), curve(P([(548, 742), (575, 724), (604, 738), (622, 766), (612, 792), (580, 796), (550, 780)]), True)); c.shade(N, -3 if not flip else 3, 3, 4, .32); tn = np.gradient(neck, axis=0); ta = np.arctan2(tn[:, 1], tn[:, 0])
    near = lambda a, b: np.argmin((np.asarray(a)[:, None] - neck[None, :, 0]) ** 2 + (np.asarray(b)[:, None] - neck[None, :, 1]) ** 2, 1)
    def nc(a, b): i = near(a, b); side = (a - neck[i, 0]) * -np.sin(ta[i]) + (b - neck[i, 1]) * np.cos(ta[i]); side = side * (1 if tn[:, 1].mean() < 0 else -1); return ramp([(0, S2), (.35, S1), (.6, W), (1, '#fff9ec')], np.clip(.55 + side / (52 * k) * .8 + (noise(a / 12, b / 12) - .5) * .2, 0, 1))
    c.fur(N, lambda a, b: ta[near(a, b)], 20, w * .9, nc, cover=2.8, sheen=.5, shadow=.3, wob=.08); fil = P(curve([(600, 742), (616, 752), (678, 806), (670, 816), (640, 806), (612, 792), (604, 770)], True)); B = Area(fil); d = PI / 5 * 1.0; c.fur(B, up(d), 14, w * .8, lambda a, b: mix('#e8833a', '#c65a2a', np.clip((b - fil[:, 1].min()) / (90 * k), 0, 1)), cover=3)
    def feather(ax, ay, bx, by, B, t):
        p, q = P(np.array([[ax, ay], [bx, by]])); a = math.atan2(*(q - p)[::-1]); L = float(np.hypot(*(q - p))); c.leaf(p[0], p[1], a, L, B * k, w, S1 * (.96 + .1 * t) if not flip else mix(S1, W, .4 + t * .6), mix(S1, W, .4 + t * .6) if not flip else S1 * (.96 + .1 * t), sheen=.6, shadow=.2, gap=1.02); c.split([p, p + (q - p) * .93], w * .6, S2 * .95, 20, shadow=.1)
    for bx, by, B, t in ((205, 1005, 34, .2), (188, 978, 36, .35), (192, 950, 38, .45), (206, 922, 38, .55), (222, 898, 40, .7), (246, 878, 42, .85), (292, 872, 42, .95), (340, 880, 42, 1)): feather(500, 1035 - (1005 - by) * .55, bx, by, B * 1.15, t)
    for bx, by, t in ((300, 1035, .3), (290, 1008, .45), (296, 980, .6), (312, 952, .75), (340, 928, .9), (384, 915, 1.)): feather(530, 1040 - (1035 - by) * .45, bx, by, 38, t)
    for bx, by, t in ((410, 1040, .5), (400, 1012, .7), (412, 984, .9), (440, 962, 1.)): feather(560, 1040 - (1040 - by) * .4, bx, by, 34, t)
    c.fur(Area(P(curve([(592, 744), (606, 738), (624, 752), (616, 764), (622, 790), (612, 796), (604, 776), (596, 760)], True))), up(.9), 12, w * .75, '#22242a', cover=3.4); q = P(np.array([[672, 811], [640, 803], [622, 794]])); c.split(q, w * .7, '#2a2628', 10); e = P(np.array([594, 750])); c.knots([e[0]], [e[1]], 3.2 * max(.8, k * 1.6), '#14161c', shadow=.1); c.one(e[0], e[1] - 1.6, e[0] + 1.2, e[1] - 1.2, 1.3, '#ffffff', shadow=0)
def person(c, x, y, h, coat=('#a8741c', '#dda02c', '#f8cc58'), hat=('#8d2f2a', '#c2483a'), seed=3):
    """somebody about to throw: x, y = the ground between the feet, h = height. Clothes in long and short stitch along each limb, folds dark, the knitted hat in ribs, a plait"""
    P = lambda a: np.stack([x + np.asarray(a, np.float32)[..., 0] * h / 100, y - np.asarray(a, np.float32)[..., 1] * h / 100], -1); w = max(2.1, h / 150); r = np.random.default_rng(seed); u = h / 100
    def part(line, widths, cols, L=20, k=1., fold=.0, shade=True):
        p = P(curve(line, n=8)); a, b = ribbon(p, [q * u for q in widths]); A = Area(np.vstack([a, b[::-1]])); t = np.gradient(p, axis=0); ta = np.arctan2(t[:, 1], t[:, 0]); near = lambda X, Y: np.argmin((X[:, None] - p[None, :, 0]) ** 2 + (Y[:, None] - p[None, :, 1]) ** 2, 1); wd = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths) * u
        def col(X, Y): i = near(X, Y); dx, dy = X - p[i, 0], Y - p[i, 1]; s = (dx * .75 - dy * .66) / (wd[i] / 2 + .5); return ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], np.clip(.5 + s * .5 * k + (noise(X / 9 / (u / 4) + i * .2, Y / 14 / (u / 4)) - .5) * (.3 + fold), 0, 1))
        if shade: c.shade(A, -2.5, 3, 3.5, .4)
        c.fur(A, lambda X, Y: ta[near(X, Y)], L, w, col, cover=2.7, sheen=.38, shadow=.4); return A
    navy = ('#1b2838', '#33485e', '#5f7a90'); boot = ('#243a34', '#3f6454', '#7aa088'); skin = ('#a8684c', '#dca07c', '#f6cba6'); hair = ('#4a2a1c', '#7d4a2c', '#b87a48')
    # far arm, far leg, near leg, boots
    part([(-1, 75), (10, 70), (19, 72.5)], [9.5, 8.5, 7], [lit(q, .86) for q in coat]); part([(18.5, 72.4), (22, 73.4), (26.5, 75.5)], [4.2, 4.4, 1.8], skin, 9); c.satin(P([(21.5, 74.6), (23.4, 77)]), P([(22.8, 74), (24.6, 76.6)]), w * .9, skin[1]); c.split(P([(23, 73.2), (27.4, 75.2)]), w * .45, skin[0], 9, shadow=0)
    part([(3, 45), (12.5, 29), (17, 11)], [13, 10.5, 8.2], navy); part([(15.6, 15), (18.4, 5), (19, 3.4)], [9.4, 8.2, 8.4], boot); part([(15.0, 3.2), (19, 3.6), (24, 2.8), (28.4, 1.9)], [5.2, 7.2, 5.4, 2.6], boot, 12, shade=False); c.stem(P([(15, .5), (21, .3), (28.6, .7)]), w * 1.1, '#1a2422')
    part([(-4, 46), (-7, 27), (-15, 11)], [14.5, 11.5, 8.6], navy); part([(-13.2, 15), (-16.5, 6), (-17.5, 3.6)], [10, 8.6, 8.8], boot); part([(-20.6, 3.4), (-16.4, 3.8), (-11, 2.8), (-6.4, 1.8)], [5.2, 7.4, 5.4, 2.6], boot, 12, shade=False); c.stem(P([(-21, .5), (-14, .3), (-6.2, .6)]), w * 1.1, '#1a2422')
    # the coat, open skirts blown back
    co = P(curve([(-9, 81.5), (-2, 82), (3.4, 77), (6, 66), (8, 54), (13, 40), (6, 36.5), (-4, 37.5), (-14, 35), (-23, 38), (-17, 50), (-14, 62), (-13, 74)], True)); C = Area(co); c.shade(C, -3, 4, 5, .45); hip = P(np.array([-3, 60.]))
    def cc(X, Y): a, b = (X - x) / u, (y - Y) / u; f = np.sin(a * .62 + b * .10 + np.sin(b * .16) * 1.4) * np.clip((62 - b) / 26, .15, 1); return ramp([(0, coat[0]), (.55, coat[1]), (1, coat[2])], np.clip(.54 + (a + 4 - (60 - b) * .02) / 15 * .34 + f * .27 + (noise(X / 14, Y / 22) - .5) * .25, 0, 1))
    c.fur(C, lambda X, Y: np.arctan2(1.0, ((X - x) / u + 3.5) * .030), 26, w, cc, cover=2.7, sheen=.42, shadow=.4); c.stem(P(curve([(12.6, 40), (6, 37), (-4, 38), (-14, 35.6), (-22.6, 38.4)])), w * 1.0, coat[0], shadow=.3); c.split(P(curve([(3, 78), (4.6, 64), (6.6, 50), (9.6, 38.6)])), w * .9, coat[0], shadow=.2)
    for b in (72, 63, 54, 46): q = P(np.array([2.9 + (78 - b) * .085, b])); c.knots([q[0]], [q[1]], w * .95, '#6d4a1c')
    c.split(P([(-8, 53), (-2, 51.4), (0, 51.8)]), w, coat[0]); c.split(P([(-7.6, 53), (-7, 47)]), w * .7, coat[0])
    # neck, head, plait, hat
    part([(-3.6, 80), (-1.6, 86)], [6.4, 6], skin, 8, shade=False); f = P(curve([(-6.4, 92), (-5.6, 86), (-1, 82.6), (3.2, 82.6), (4.6, 84.6), (4.5, 86.4), (5.4, 87), (4.7, 88.2), (6.9, 89.4), (5.4, 91.4), (5.4, 95), (0, 98)], True, 6)); c.shade(Area(f), -2, 3, 3, .3); c.fur(Area(f), 1.45, 10, w * .85, lambda X, Y: ramp([(0, skin[0]), (.5, skin[1]), (1, skin[2])], np.clip(.55 + (X - x) / u * .055 + (noise(X / 8, Y / 8) - .5) * .12, 0, 1)), cover=3.6, sheen=.22, shadow=.14, jit=.02, twist=-.4)
    q = P(np.array([[2.0, 86.8], [3.6, 91.2], [2.4, 92.6], [4.6, 92.6], [2.6, 85.4], [4.4, 85.6]])); c.knots([q[0][0]], [q[0][1]], w * 1.0, '#e58a6c', shadow=.05, alpha=.5); c.one(q[1][0], q[1][1] - w * .3, q[1][0] + .2, q[1][1] + w * .7, w * 1.15, '#241814', shadow=0); c.one(q[1][0] - w * .9, q[1][1] - w * .5, q[1][0] + w * .7, q[1][1] - w * .8, w * .5, '#3a2219', shadow=0); c.one(q[2][0], q[2][1] - 1, q[3][0], q[3][1] - 1, w * .6, '#6b3f28', shadow=0); c.one(*q[4], *q[5], w * .5, '#a04a3c', shadow=0)
    part([(-1.4, 96), (-4.4, 90), (-6.2, 85)], [6, 7, 5.6], hair, 14); pl = P(curve([(-6.6, 86), (-12, 82), (-18, 82.5), (-24, 80)], n=8))
    e = along(pl, 9)
    for i in range(8): 
        for s in (-1, 1): d = e[i + 1] - e[i]; o = np.array([-d[1], d[0]]) * .42 * s; c.one(*(e[i] + o * 1.25), *(e[i + 1] + d * .25), w * 1.7, hair[1 + (s < 0)], bow=.18 * s, sheen=.6)
    c.one(*(e[-1]), *(e[-1] + (e[-1] - e[-3]) * .35), w * 1.5, hair[2]); c.one(*(e[-2] + [0, -2.4 * u / 3]), *(e[-2] + [0, 2.4 * u / 3]), w * 1.1, hat[1])
    ht = P(curve([(-8.2, 92.4), (-8, 97.6), (-4, 102.4), (1.6, 102), (5.2, 97.8), (5.8, 94.2), (0, 94.6)], True)); H = Area(ht); c.shade(H, -2, 2, 2.5, .35); top = P(np.array([-3.6, 104.]))
    c.fur(H, lambda X, Y: np.arctan2(Y - top[1], X - top[0]), 14, w, lambda X, Y: mix(hat[0], hat[1], np.clip(.5 + np.sin(np.arctan2(Y - top[1], X - top[0]) * 13) * .6 + (X - x) / u * .04, 0, 1)), cover=3, sheen=.2); a, b = P(curve([(-8.8, 94.8), (-1.5, 95.8), (6.4, 96.2)])), P(curve([(-8.5, 90.6), (-1.5, 92), (6.2, 92.6)])); c.satin(a, b, w * 1.15, lambda t: '#f1e6d0', gap=.95, sheen=.2); n = 60; g = r.uniform(0, 6.28, n); R = r.uniform(.6, 3.2, n) * u; b0 = P(np.array([-3.8, 103.4])); c.many(np.full(n, b0[0]), np.full(n, b0[1]), b0[0] + np.cos(g) * R * .6, b0[1] + np.sin(g) * R * .6, b0[0] + np.cos(g) * R, b0[1] + np.sin(g) * R, w * .9, mix('#d8c8a8', '#fff6e2', r.random(n)))
    part([(-10.5, 78.4), (-5, 80.4), (1.8, 79.8)], [4, 6.4, 4.2], coat, 12)
    # the throwing arm, back and low, and the stone in the hand
    part([(-9, 76), (-20, 70.5), (-24.5, 66.4)], [11.4, 9.4, 8.6], coat); part([(-23.5, 67), (-30, 60.5), (-34, 56.5)], [8.8, 8, 7.2], coat, shade=False); part([(-33.6, 57), (-36.4, 54.4), (-39.2, 53.2)], [4.8, 5.4, 3.4], skin, 8); q = P(np.array([-41, 51.8])); t = np.linspace(-1, 1, 7); c.many(q[0] - 4 * u * np.sqrt(1 - t * t * .9), q[1] + t * 1.35 * u, np.full(7, q[0]), q[1] + t * 1.35 * u - .3, q[0] + 4 * u * np.sqrt(1 - t * t * .9), q[1] + t * 1.35 * u, w * .95, ramp([(0, '#9fb0ba'), (1, '#4b5b68')], (t + 1) / 2)); c.one(*P(np.array([-37.6, 53.8])), *P(np.array([-40.4, 52.9])), w * 1.2, skin[2])

# ---------- by the water
def reeds(c, x0, x1, y, h, n, seed, side=1):
    """reeds: stems in stem stitch, long leaves in satin that bend and break, plumes as sprays of fine stitches that all hang to one side"""
    r = np.random.default_rng(seed); xs = np.sort(r.uniform(0, 1, n)); r.shuffle(xs)
    for i, f in enumerate(xs):
        bx, H, t = x0 + (x1 - x0) * f, h * r.uniform(.62, 1) * (.72 + .28 * (f if side > 0 else 1 - f)), i / n; by = y(bx) + r.normal(0, 8); lean = -side * H * r.uniform(.02, .16); st = curve([(bx, by), (bx + lean * .2, by - H * .4), (bx + lean * .55, by - H * .75), (bx + lean, by - H)]); dim = .62 + .42 * t; gr = mix(['#8a8a44', '#a88a3e', '#6f7a40', '#b99a52'][r.integers(4)], '#4c5a3c', .25 * (1 - t)) * dim
        c.stem(st, 4.6 - 1.4 * (1 - t), gr, sheen=.4)
        for j in range(r.integers(2, 5)):
            q = st[int(len(st) * r.uniform(.12, .78))]; s = r.choice([-1, 1]); l = H * r.uniform(.2, .42); a = r.uniform(.25, .75); m = (q[0] + s * l * .45 * a, q[1] - l * .62); e = (q[0] + s * l * (.9 * a + .15), q[1] - l * r.uniform(.25, .85)); b = curve([q, m, e]); wd = r.uniform(9, 15) * (.8 + .3 * t); A, B = ribbon(b, [wd * .4, wd, wd * .75, .8]); cc = mix(gr, '#e6cf84' if r.random() < .4 else '#8f9a4e', r.uniform(.1, .6)); o = lambda A, B: c.fur(Area(np.vstack([A, B[::-1]])), lambda X, Y, b=b: np.arctan2(*(np.gradient(b, axis=0)[np.argmin((X[:, None] - b[None, :, 0]) ** 2 + (Y[:, None] - b[None, :, 1]) ** 2, 1)].T[::-1])), 44, 3.4, cc, cover=2.4, sheen=.6, shadow=.4, wob=.03); o(A, B); c.split(b[2:-3], 2., cc * .7, 26, shadow=.1)
        if r.random() < .72:
            tip = st[-1]; L = H * r.uniform(.14, .2); ax = curve([(tip[0], tip[1] + L * .1), (tip[0] + lean * .05 - side * L * .05, tip[1] - L * .45), (tip[0] - side * L * .24, tip[1] - L * .85)]); m = 15; P = along(ax, m)
            for i_ in range(m):
                q = i_ / (m - 1); l = L * (.34 * math.sin(PI * min(1, q * .8 + .16)) + .05)
                for o in range(3):
                    s_ = -side if o else side; l_ = l * r.uniform(.65, 1.1) * (1 if o else .55); e = (P[i_, 0] + s_ * l_ * r.uniform(.42, .8), P[i_, 1] - l_ * r.uniform(-.25, .5)); tw = curve([P[i_], ((P[i_, 0] + e[0]) / 2, (P[i_, 1] + e[1]) / 2 - l_ * .16), e], n=5); cc = mix(['#7a5348', '#a87a5c', '#d0a474', '#ecd09c'][r.integers(4)], '#f4dcaa', .2 * t) * (.88 + .22 * t); pp = along(tw, 6); c.split(tw, 1.5, cc * .8, 12, shadow=.2); X, Y = pp[1:, 0], pp[1:, 1]; g = r.normal(.9, .4, 5); c.many(X, Y, X + s_ * 3 * np.cos(g), Y + 4 * np.sin(g), X + s_ * 8 * np.cos(g), Y + 8 * np.sin(g), 2.7, cc, sheen=.5, shadow=.4)
ROCK = ['#6f7d88', '#82909a', '#5d6b76', '#77857f', '#98a09c', '#8c8076', '#a3937f', '#6e6a6c', '#927468', '#b3aa9c', '#56636b']
def pebble(c, r, x, y, R, col, f=None, a=None, w=3., vein=0., wet=0):
    """a pebble in one satin of its own direction, light on its shoulder; f = how flat, a = how turned"""
    f = f or r.uniform(.42, .7); a = r.normal(0, .3) if a is None else a; n = 16; t = np.linspace(0, 2 * PI, n, endpoint=False); k = r.integers(3, 6); q = R * (1 + .10 * np.cos(2 * t + r.uniform(0, 6)) + .09 * np.cos(k * t + r.uniform(0, 6))) * (np.abs(np.cos(t)) ** 2.6 + np.abs(np.sin(t)) ** 2.6) ** (-1 / 2.6) * .93; p = np.stack([np.cos(t) * q, np.sin(t) * q * f], 1); p = curve(np.stack([x + p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), y + p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1), True, 4); m = len(p); roll = int(r.integers(0, m)) if r.random() < .4 else int(r.normal(0, m * .06)); p = np.roll(p, roll, 0); A, B = p[:m // 2 + 1], np.vstack([p[m // 2:], p[:1]])[::-1]
    c.many([x - R * .55 - R * .12], [y + R * f * .3], [x - R * .12], [y + R * f * .34], [x + R * .45], [y + R * f * .3], R * f * 2.1, rgb('#20262e'), sheen=0, shadow=0, alpha=.55, arch=0); c.flush(); base = rgb(col); nn = max(3, int(max(length(A), length(B)) / (w * .78))); A, B = along(A, nn), along(B, nn); mid = (A + B) / 2; lum = lambda P: np.clip(.98 + ((P[:, 0] - x) * .30 - (P[:, 1] - y) / f * .42) / R, .5, 1.5)[:, None]; j = np.clip(r.normal(.5, .12, nn), .25, .75)[:, None]; M = A * (1 - j) + B * j; hue = base * (1 + r.normal(0, .05, nn))[:, None]
    if vein: d = np.abs((mid[:, 0] - x) * math.cos(vein) + (mid[:, 1] - y) * math.sin(vein)) / R; hue = np.where((d < .16)[:, None], rgb('#e9e2d2'), hue)
    cuts = [0 * j, j, 0 * j + 1] if R < 24 else [0 * j, j * .5, j * .5 + .34, 0 * j + 1]
    for q0, q1 in zip(cuts[:-1], cuts[1:]): a0, b0 = A + (B - A) * np.maximum(0, q0 - .04), A + (B - A) * q1; m0 = (a0 + b0) / 2; c.many(*a0.T, *m0.T, *b0.T, w, hue * lum(m0) * r.uniform(.97, 1.03), sheen=.35 + wet, shadow=.4, arch=.25)
def shingle(c, x0, x1, y0, y1, size, seed, dim=lambda x, y: 1., skip=None, col=ROCK, w=3.):
    """a shore of pebbles, the far ones first and small. size(y) = radius there; dim(x, y) = light; skip(x, y) leaves places free"""
    r = np.random.default_rng(seed); y = y0(0) if callable(y0) else y0
    while y < y1:
        R0 = size(y); x = x0 - R0 * r.random()
        while x < x1 + R0:
            R = R0 * (.55 + r.random() ** 2.2 * 1.0); py = y + r.normal(0, R0 * .22)
            if (not callable(y0) or py > y0(x)) and not (skip and skip(x, py)): pebble(c, r, x, py, R, lit(mix(col[r.integers(len(col))], '#efe7d8', .0 if r.random() > .05 else .85), r.uniform(.82, 1.12) * dim(x, py)), w=max(2.1, min(w, R * .3)), vein=r.uniform(.1, 3) if r.random() < .10 else 0)
            x += R * r.uniform(1.35, 1.8)
        y += R0 * .72
def throwing_stone(c, x, y, R, kind, seed=1, pts=None, turn=0., planes=None):
    """one stone for the hand, large: a side below in dark satin, a face broken into planes, each plane long and short stitch with its own turn and its own light. pts = outline in units of R; planes = [(x, y, light, angle)] in the same units.
    kind: 'slate' green with bands, 'quartz' blue with a white vein, 'granite' pink with specks"""
    r = np.random.default_rng(seed); ct, st = math.cos(turn), math.sin(turn); rot = lambda q: np.stack([q[:, 0] * ct - q[:, 1] * st, q[:, 0] * st + q[:, 1] * ct], 1); p = curve(rot(np.array(pts, np.float32) * R), True, 8) + [x, y]; th = R * .15; low = p + [0, th]; a, b = p[:, 0].argmin(), p[:, 0].argmax(); S = Area(p, low, np.vstack([p[a], low[a], low[b], p[b]])); c.shade(S, -R * .13, R * .08, R * .07, .72, (.1, .15, .25)); c.shade(S, -R * .03, R * .03, R * .02, .5, (.1, .12, .2)); F = Area(p); w = 3.2
    C = {'slate': ('#2f443d', '#56756a', '#86a392', '#c9d8bd'), 'quartz': ('#26323f', '#48596b', '#7689a0', '#b9c8d4'), 'granite': ('#6f4038', '#b07465', '#d9a48f', '#f6d6bd')}[kind]; planes = planes or [(-.45, -.25, .1, -.3), (.45, -.25, .2, -.1), (-.3, .35, -.12, .2), (.45, .35, .0, .0)]; PL = np.array(planes, np.float32); pc = rot(PL[:, :2] * R) + [x, y]
    def which(X, Y):
        nx, ny = X + (noise(X / R * 4, Y / R * 4 + seed) - .5) * R * .22, Y + (noise(X / R * 4 + 9, Y / R * 4) - .5) * R * .18; q = np.sort((nx[:, None] - pc[None, :, 0]) ** 2 + ((ny[:, None] - pc[None, :, 1]) * 1.3) ** 2, 1); return np.argmin((nx[:, None] - pc[None, :, 0]) ** 2 + ((ny[:, None] - pc[None, :, 1]) * 1.3) ** 2, 1), np.sqrt(q[:, 1]) - np.sqrt(q[:, 0])
    c.fur(S, .04, R * .2, w, lambda X, Y: mix(C[0], C[1], .2 + .5 * noise(X / 26, Y / 9)) * .8, cover=2.8, sheen=.25)
    def face(X, Y):
        e = F.edge(X, Y) / R; i, gap = which(X, Y); gap = gap / R; up = ((X - x) * .5 - (Y - y) * .85) / R; t = .44 + PL[i, 2] + up * .16 + (noise(X / R * 6 + seed, Y / R * 6, 2) - .5) * .34 + .20 * (gap < .05) * (PL[i, 2] > .0) + .24 * np.exp(-((e - .03) / .035) ** 2) * (up > .15); g = (X - x) * math.sin(-.30) + (Y - y) * math.cos(-.30)
        q = ramp([(0, C[0]), (.35, C[1]), (.68, C[2]), (1, C[3])], np.clip(t, 0, 1))
        return q
    c.fur(F, lambda X, Y: PL[which(X, Y)[0], 3] + turn + (noise(X / R * 3, Y / R * 3) - .5) * .3, R * .20, w, face, cover=3., sheen=.42, shadow=.32, wob=.07)
    def seam(line, widths, col, k=1.):
        q = rot(curve(np.array(line, np.float32) * R, n=10)) + [x, y]; q = q[F.inside(q[:, 0], q[:, 1])]
        if len(q) < 5: return
        q = q + np.stack([noise(q[:, 0] / 17, q[:, 1] / 17) - .5, noise(q[:, 0] / 15 + 5, q[:, 1] / 15) - .5], 1) * R * .05; a, b = ribbon(q, [v * R for v in widths]); t = np.gradient(q, axis=0); ta = np.arctan2(t[:, 1], t[:, 0]); near = lambda X, Y: np.argmin((X[:, None] - q[None, :, 0]) ** 2 + (Y[:, None] - q[None, :, 1]) ** 2, 1); c.fur(Area(np.vstack([a, b[::-1]])), lambda X, Y: ta[near(X, Y)], R * .16, w * .95, lambda X, Y: lit(col, .92 + PL[which(X, Y)[0], 2] * 1.1 + (noise(X / 14, Y / 9) - .5) * .25), cover=2.8, sheen=.45, shadow=.32, wob=.05)
    if kind == 'slate':
        for off, wd, cc in ((-.40, .05, '#a9c0a2'), (-.27, .10, '#3f5a50'), (-.10, .045, '#cfdcc2'), (.04, .16, '#46635a'), (.22, .05, '#b4c8ab'), (.36, .09, '#39524a')): seam([(-1.1, off + .22), (-.5, off + .10), (.1, off + .02), (.6, off - .10), (1.1, off - .20)], [wd * .5, wd, wd * .8, wd * 1.2, wd * .5], cc)
    if kind == 'quartz':
        seam([(.52, -.9), (.30, -.42), (.12, -.12), (-.16, .16), (-.26, .42), (-.52, .8)], [.05, .10, .15, .08, .13, .05], '#f6f0e2'); seam([(.02, .02), (.28, .02), (.55, .16), (1, .12)], [.06, .04, .03, .012], '#e9e4d8')
    if kind == 'granite':
        n = 170; X, Y = x + r.uniform(-R, R, n), y + r.uniform(-R, R, n); o = F.inside(X, Y) & (F.edge(X, Y) > 9); X, Y = X[o], Y[o]
        for X_, Y_ in zip(X, Y): # a crystal: two to four short stitches side by side
            m = r.integers(2, 5); a = r.uniform(0, PI); l = r.uniform(3, 7.5); cc = ['#2e262a', '#fdeedd', '#f3cdb8', '#4a3438', '#ffe6d2', '#c9b9b4'][r.integers(6)]; v = (np.arange(m) - (m - 1) / 2) * 2.7; q = l * r.uniform(.6, 1.1, m); c.many(X_ - np.cos(a) * q - np.sin(a) * v, Y_ - (np.sin(a) * q - np.cos(a) * v) * .75, X_ - np.sin(a) * v, Y_ + np.cos(a) * v * .75, X_ + np.cos(a) * q - np.sin(a) * v, Y_ + (np.sin(a) * q + np.cos(a) * v) * .75, 3., cc, sheen=.45, shadow=.28)
    c.split(np.vstack([p, p[:1]]), 2.4, C[0], 16, shadow=.1, alpha=.8)
def dog(c, x, y, h):
    """a sheepdog sitting and looking to the right: coat in long and short stitch that falls the way hair falls, white ruff, muzzle and paws"""
    u = h / 100; P = lambda a: np.stack([x + np.asarray(a, np.float32)[..., 0] * u, y - np.asarray(a, np.float32)[..., 1] * u], -1); w = max(2., h / 75); W = ('#a9b2c0', '#e6e2dc', '#fff8ea'); K = ('#14161c', '#2f343c', '#6b6f78')
    tail = curve([(-24, 6), (-40, 2), (-54, 5), (-62, 13)]); a, b = ribbon(P(tail), [8 * u, 13 * u, 11 * u, 2 * u]); T = Area(np.vstack([a, b[::-1]])); c.shade(T, -2, 3, 3, .4); c.fur(T, lambda X, Y: np.full(X.shape, .1), 16, w, lambda X, Y: ramp([(0, K[1]), (.49, K[1]), (.55, W[1]), (1, W[2])], (x - 32 * u - X) / (32 * u)), cover=2.8)
    body = P(curve([(2, 74), (-10, 62), (-22, 42), (-30, 20), (-29, 3), (-18, 0), (2, 0), (6, 5), (9, 12), (10, 1), (22, 0), (22, 5), (18.5, 10), (20, 32), (24, 48), (20, 64), (14, 74)], True)); B = Area(body); c.shade(B, -3, 4, 4, .45)
    def coat(X, Y): a, b = (X - x) / u, (y - Y) / u; white = (a > 9 + 3 * np.sin(b * .5)) & (b > 24) | (b < 13) & (a > 8) | (b < 5) & (a > -8); t = np.clip(.45 + a / 60 + (b - 40) / 160 + (noise(X / 9, Y / 14) - .5) * .5, 0, 1); return np.where(white[:, None], ramp([(0, W[0]), (.5, W[1]), (1, W[2])], t + .1), ramp([(0, K[0]), (.6, K[1]), (1, K[2])], t))
    c.fur(B, lambda X, Y: np.where((X - x) / u > 8, 1.5, 1.95) + (noise(X / 20, Y / 20) - .5) * .6, 17, w, coat, cover=2.9, sheen=.4, shadow=.38); c.stem(P(curve([(-6, 4), (4, 10), (2, 24), (-8, 30)])), w * .9, K[0])
    for e in ([(1, 86), (-3, 97), (-1.5, 106), (4, 101), (10, 94)], [(9, 93), (12, 101), (17.5, 107), (18.6, 99), (18, 91)]): E = Area(P(np.array(e, np.float32))); c.fur(E, 1.4, 12, w, K[1], cover=3)
    H = Area(P(curve([(0, 74), (0, 86), (7, 96), (17, 95), (23, 88), (34, 84), (37, 80), (34, 75), (24, 73), (14, 69)], True))); c.shade(H, -2, 3, 3, .4)
    def hd(X, Y): a, b = (X - x) / u, (y - Y) / u; white = (a > 22) | (np.abs((b - 84) - (a - 14) * .4 - 5) < 2.6) & (a > 10); t = np.clip(.5 + a / 90 + (b - 84) / 40, 0, 1); return np.where(white[:, None], ramp([(0, W[0]), (.5, W[1]), (1, W[2])], t), ramp([(0, K[0]), (.6, K[1]), (1, K[2])], t))
    c.fur(H, lambda X, Y: np.where((X - x) / u > 14, .1, .9), 11, w * .9, hd, cover=3.2, sheen=.35, shadow=.3); q = P(np.array([[36.4, 81.6], [19.5, 86.5], [33.5, 76.4], [25, 75.6]])); c.knots([q[0][0], q[1][0]], [q[0][1], q[1][1]], [w * 1.2, w * .95], '#0f1014', shadow=.1); c.one(q[1][0] - w * .8, q[1][1] - w * .9, q[1][0] + w * .9, q[1][1] - w * .5, w * .5, '#c98a4a', shadow=0); c.split(q[2:], w * .5, '#3a2a2a')
    n = 40; r = np.random.default_rng(2); t = r.random(n); X, Y = P(np.stack([2 + 20 * t, 70 - 6 * np.sin(t * 3) - r.random(n) * 8], 1)).T; c.many(X, Y, X + 1, Y + 6 * u, X + 3 * u * (t - .4), Y + 11 * u, w, ramp([(0, K[1]), (.3, K[1]), (.42, W[0]), (1, W[2])], t), sheen=.4)
