# ------------------------------------------------------------------ colours and fields: what every view of this marsh shares
C = dict(
    sea=['#174180', '#1e5598', '#2f6fae', '#6a9fca', '#a9c9db'], shoal=['#5f93ab', '#a9b99f', '#d9c79a'], mud=['#3f2c38', '#6b4a48', '#a07a62'],
    sand=['#b58d62', '#d9b98a', '#efd8ac', '#fbecc9'], elymus=['#9a6a2c', '#c9953f', '#e6bd62', '#f6dc92'], meadow=['#66703a', '#929448', '#bfb25f', '#e2d08c'],
    glasswort=['#7a2a26', '#9c3a2c', '#b04a30', '#c56a3c'], cordgrass=['#3f5a34', '#54703c', '#66803f', '#8f9a4c'], lavender=['#573a50', '#704c62', '#825a6a', '#a07a78'],
    cream='#fff6e2', ink='#2b2333', night_words='#ffeccb')
FRINGE = dict(glasswort=['#8e2f28', '#c9502f', '#e8894a', '#e3bb66'], cordgrass=['#3c5a30', '#7c9a45', '#c3c667', '#f0dc93'], lavender=['#6b5a4a', '#a98d64', '#d8bd84', '#f0dfae'],
              elymus=['#9a6a2c', '#d0983c', '#ecc35c', '#f8e29a'], meadow=['#7a7a38', '#b0a548', '#d9c662', '#f0e08e'], sand=['#a07a55', '#caa877', '#ead2a4', '#f6e6c0'])
def tones(c, big, amp=.5, base=.55):
    """a colour that wanders: c from dark to light, spots so big, amp how far"""
    return lambda x, y: ramp(c, np.clip(base + (drift(x / big, y / big * 1.6) - .5) * amp + (drift(x / 7, y / 5) - .5) * .14, 0, 1))
LIE = lambda x, y: 12 + 30 * (drift(x / 70 + 8, y / 40) - .5)

def quiet(boxes, soft=14.):
    """how still a place has to be: 1 inside the boxes (x0, y0, x1, y1) where words stand, falling to 0 over so many points"""
    def f(x, y):
        o = np.zeros(np.shape(x), np.float32)
        for a, b, c, d in boxes: q = np.hypot(np.maximum(0, np.maximum(a - x, x - c)), np.maximum(0, np.maximum(b - y, y - d))); o = np.maximum(o, 1 - np.clip(q / soft, 0, 1))
        return o
    return f

def strew(L, m, n, gap, seed=1, keep=None, inland=5., edge=16., tries=60000):
    """places for plants on the land m: thick along the water, thinner inland, none where keep() says words stand. gives x, y"""
    r = np.random.default_rng(seed); ys, xs = np.nonzero(m & (L.d > inland)); o = []
    if not len(xs): return o
    i = r.integers(0, len(xs), tries); x, y = xs[i] / L.K - L.pad, ys[i] / L.K - L.pad; p = .12 + .88 * np.exp(-(L.far(x, y) - inland) / edge)
    if keep: p = p * (keep(x, y) <= .02)
    p = p * np.clip((drift(x / 26 + seed, y / 26) - .25) * 2.4, 0, 1); ok = r.random(tries) < p; x, y = x[ok], y[ok]
    for a, b in zip(x, y):
        if len(o) >= n: break
        g = gap * (.7 + .6 * r.random())
        if all((a - u) ** 2 + (b - v) ** 2 > g * g for u, v in o[-400:]): o.append((a, b))
    return sorted(o, key=lambda q: q[1])

def glass_plant(s, x, y, R, seed=1):
    """one glasswort from above: candles of fat joints branching from the root, green at the heart, crimson at the tips"""
    r = np.random.default_rng(seed); s.shadow(ellipse(x + 1, y + .5, R * .8, R * .6), R * .35, 1.4, .5); hue = r.uniform(-.2, .2); A = []
    for a in np.cumsum(r.uniform(.55, 1.15, 9)):
        l = R * r.uniform(.6, 1.1)
        A.append((x, y, a, l, 0.))
        for z in (-1, 1): q = r.uniform(.35, .6); A.append((x + math.cos(a) * l * q, y + math.sin(a) * l * q, a + z * r.uniform(.45, .8), l * r.uniform(.3, .5), q))
    for u, v, a, l, q in A:
        n = max(2, int(l / 1.7)); t = np.arange(n); g = l / n; x0, y0 = u + math.cos(a) * g * t, v + math.sin(a) * g * t; f = np.clip(q + (1 - q) * t / n + hue + r.normal(0, .1, n), 0, 1); f = f - .25 * (math.cos(a) * SH[0] + math.sin(a) * SH[1])
        s.many(x0, y0, x0 + math.cos(a) * g * .5, y0 + math.sin(a) * g * .5, x0 + math.cos(a) * g * 1.05, y0 + math.sin(a) * g * 1.05, 1.5, ramp(['#6d6a34', '#8c2430', '#c5342f', '#e4603a', '#f3a05e'], np.clip(f, 0, 1)), arch=.7, shadow=.5)

def cordgrass(s, x, y, R, seed=1):
    """a clump of cord grass: stiff blades, green still at the root, straw at the tips"""
    tussock(s, x, y, R, ['#26412a', '#4a6b34', '#86a044', '#cfc566', '#f3e29c'], seed, .95, .35)

def silt(s, L, m, seed=1, n=6, keep=None, size=(7, 15)):
    """wet silt lying open in the green, with the sky in it: flat threads, brown at the rim, pewter blue in the middle"""
    r = np.random.default_rng(seed)
    for x, y in strew(L, m, n, 40, seed, keep, 9, 30):
        a, b = r.uniform(*size), r.uniform(*size) * .42; t = r.uniform(-14, 14); p = ellipse(0, 0, 1, 1, 0, 14); p = curve(p * (1 + r.normal(0, .13, (len(p), 1))) * P(a, b), 4, True) if False else p * (1 + r.normal(0, .10, (len(p), 1))) * P(a, b); p = place(p, x, y, t)
        s.area(place(p - P(x, y), x, y, 0, 1.22), '#5d4340', t, 'long', .95, 6, vary=.06); s.area(p, lambda u, v, x=x, a=a: ramp(['#7d6a62', '#8fa3ac', '#c7d6d8'], np.clip(.5 + (u - x) / a * -.35 + (drift(u / 6, v / 2) - .5) * .5, 0, 1)), t, 'laid', .95, 12, sheen=.5)

def field(s, L, m, kind, keep=None, seed=1, size=1., dense=1.):
    """one piece of salt marsh, sewn whole: kind glasswort, cordgrass, lavender, elymus, meadow or sand. m: its mask in L. keep: quiet([...]) where words stand.
    Its ground, its grass over the bank, its plants, thick along the water and none under words. size: how large the plants are"""
    r = np.random.default_rng(seed); K = keep or (lambda x, y: np.zeros(np.shape(x), np.float32)); big = {'glasswort': 34, 'cordgrass': 30, 'lavender': 32, 'elymus': 26, 'meadow': 46, 'sand': 50}[kind] * size
    amp = {'elymus': .6, 'meadow': .95, 'sand': .5}.get(kind, .95); base = {'elymus': .5, 'meadow': .52, 'sand': .5}.get(kind, .42); c = C[kind]; other = {'glasswort': '#8f7434', 'cordgrass': '#a08a48', 'lavender': '#75784c'}.get(kind)
    def col(x, y):
        k = K(x, y); q = ramp(c, np.clip(base - .08 * k + (drift(x / big + seed, y / big * 1.6) - .5) * amp * (1 - .7 * k) + (drift(x / 7, y / 5) - .5) * .2 * (1 - .5 * k), 0, 1))
        return q if other is None else mix(q, np.broadcast_to(rgb(other), q.shape), np.clip((drift(x / big * .8 + 31 + seed, y / big * 1.3 + 7) - .56) * 3, 0, .62) * (1 - .85 * k))
    meadow(s, L, m, col, LIE, wild=.16 if kind in ('elymus', 'meadow', 'sand') else .11)
    if kind == 'sand': return col
    here = lambda x, y: L.at(m, x, y); f = FRINGE[kind]; area = float((m & (L.d < 14)).sum()) / L.K ** 2
    if kind not in ('elymus', 'meadow'): silt(s, L, m, seed + 3, int(3 + area / 3000), keep, (7 * size, 14 * size))
    hang = lambda x, y: ramp(f, np.clip(.55 + (drift(x / 15, y / 15) - .5) * 1.1, 0, 1))
    fringe(s, L, hang, int(area * (.42 if kind in ('elymus', 'meadow') else .30) / size), 4.2, 8. * size, seed + 1, here, .85)
    glasswort(s, L, int(area * .05), seed + 2, lambda x, y: here(x, y) & (drift(x / 16 + 9, y / 16) > .45))
    n = lambda d: int(area / d * dense)
    todo = []
    if kind == 'glasswort': todo = [(glass_plant, 60, 9, (5, 9.5)), (cordgrass, 700, 30, (6, 9)), (purslane, 900, 36, (3, 5.5))]
    if kind == 'cordgrass': todo = [(cordgrass, 75, 10, (6.5, 11)), (glass_plant, 600, 28, (4, 7)), (lavender, 1500, 50, (6, 8))]
    if kind == 'lavender': todo = [(lavender, 95, 11.5, (6, 10.5)), (purslane, 260, 17, (3.5, 6.5)), (glass_plant, 1100, 38, (4, 6))]
    if kind in ('elymus', 'meadow'): todo = [(purslane, 420, 16, (3, 6))]
    done = []
    for i, (what, d, gap, (a, b)) in enumerate(todo):
        for x, y in strew(L, m, n(d), gap * size, seed + 11 * i, keep, 4.5 if what is not lavender else 6, 9 if kind not in ('elymus', 'meadow') else 4): done.append((y, what, x, r.uniform(a, b) * size))
    for y, what, x, R in sorted(done, key=lambda q: q[0]): what(s, x, y, R, int(x * 7 + y))
    return col

# ------------------------------------------------------------------ barnacle geese from above
SHADE = (.30, .34, .5)
def _head(s, x, y, a, k, lit=1., open_=False):
    """head of a barnacle goose from above at x, y looking to a: creamy white face, black crown running into the neck, short black bill"""
    f = lambda p: place(p, x, y, a, k); o = f([(-5.6, -2.9), (-2, -4.9), (3, -4.5), (6.4, -2.4), (7.2, 0), (6.4, 2.4), (3, 4.5), (-2, 4.9), (-5.6, 2.9)]); s.shadow(o, 1.1, 1, .42)
    if open_: s.line(f([(6, -1), (11.5, -2.6)]), [2. * k, 1. * k], '#1f1c24'); s.line(f([(6, 1), (11.5, 2.2)]), [2. * k, 1. * k], '#3a2f35')
    else: s.line(f([(6, 0), (11.6, 0)]), [2.8 * k, 1.5 * k], '#1f1c24', shadow=.2)
    s.area(o, lambda u, v: np.broadcast_to(rgb('#fdf3da') * lit, (np.size(u), 3)), a, 'long', .55, 2.6, under=1, sheen=.12, shadow=.05, arch=.1, vary=.015)
    s.area(f([(-8.4, -3.3), (-5, -2.7), (-1, -2.), (1.8, 0), (-1, 2.), (-5, 2.7), (-8.4, 3.3)]), '#1b1821', a, 'long', .55, 3, sheen=.3)
    for z in (1, -1): s.line(f([(2.2, 3.1 * z), (6.4, 1.2 * z)]), .8 * k, '#2a2430', shadow=0)

def _bars(s, f, k, rows, half, r, z, dim, dark='#3b404e', white='#eceeea', inner=.8, lag=3.4):
    """the curved bars over one wing: each a black crescent that swells in the middle, a white edge behind it, bent towards the tail"""
    for u in rows:
        h = half(u); u = u + r.normal(0, .3); e = r.uniform(.86, .98)
        if h < 2: continue
        p = lambda d: curve(f([(u - .6 - d, inner * z), (u - lag * .8 - d, h * .38 * z), (u - lag * .72 - d, h * .66 * z), (u + 1.4 - d, h * e * z)]), 5)
        s.line(p(0), [.7 * k, 1.9 * k, 1.7 * k, .5 * k], dim(dark), shadow=.05, sheen=.2); s.line(p(1.75), [.3 * k, 1.25 * k, 1.2 * k, .3 * k], dim(white), shadow=.03, sheen=.2)

def goose_fly(s, x, y, turn, span=72, beat=0., high=(20, 7), seed=1, shadow=True, fold=1.):
    """flying, from above. beat -1..1: hands swept back .. reaching forward; fold .55..1: how much of the wings one sees (raised or pressed down)"""
    r = np.random.default_rng(seed); k = span / 140.; f = lambda p: place(p, x, y, turn, k); F = fold; b = beat
    lead = [(10, 5), (16 + 4 * b, 15 * F + 2), (20 + 7 * b, 30 * F), (15 + 11 * b, 45 * F), (5 + 15 * b, 58 * F), (-9 + 19 * b, 71 * F)]; trail = [(-13, 6), (-12, 17 * F), (-11 + 2 * b, 30 * F), (-11 + 7 * b, 43 * F), (-14 + 12 * b, 56 * F), (-14 + 18 * b, 69 * F)]
    body = [(-24, -3), (-14, -8.4), (0, -10.6), (11, -7.6), (19, -4), (30, -2.8), (43, -3.4), (50, 0), (43, 3.4), (30, 2.8), (19, 4), (11, 7.6), (0, 10.6), (-14, 8.4), (-24, 3), (-33, 6), (-36, 0), (-33, -6)]
    if shadow:
        g = lambda p: place(p, x + high[0], y + high[1], turn, k * .97); m = [g([(a, c * z) for a, c in lead + trail[::-1]]) for z in (1, -1)] + [g(body)]
        lo = np.vstack(m).min(0) - 6; hi = np.vstack(m).max(0) + 6; M = np.zeros((int((hi[1] - lo[1]) * 4), int((hi[0] - lo[0]) * 4)), np.uint8)
        for q in m: cv2.fillPoly(M, [np.round((q - lo) * 64).astype(np.int32)], 255, cv2.LINE_AA, 4)
        s.shadow(Shape((M, lo[0], lo[1], hi[0] - lo[0])), 0, 2.4, .42, SHADE)
    s.area(f([(-20, -3), (-33, -7.4), (-37, -4), (-38, 0), (-37, 4), (-33, 7.4), (-20, 3)]), '#1c1b24', turn, 'long', .8, 6, pad=.8)
    for z in (1, -1):
        A, B = [f(curve(np.float32([(a, c * z) for a, c in q]), 8)) for q in (lead, trail)]; s.shadow(np.vstack([A, B[::-1]]), 1.6, 1.2, .5); lit = 1.14 if (place([(0, z)], 0, 0, turn)[0] @ SH) < 0 else .93; lit *= 1 + .1 * (1 - F)
        s.area(np.vstack([A, B[::-1]]), rgb('#6f7888') * lit, turn, 'long', .8, 5); n = 34; a, e = spread(A, n), spread(B, n)
        for i in range(n):                                                                 # quills: slate arm, black hand, fingers spread at the tip
            t = i / (n - 1); m = a[i] * .46 + e[i] * .54; q = e[i] + (e[i] - a[i]) * (.02 + .15 * (i % 2)) * (t > .6); s.one(*a[i], *m, 1.2 * span / 72, rgb('#8a95a4') * lit if t < .7 else rgb('#4a5060') * lit); s.one(*(m + (a[i] - m) * .12), *q, 1.15 * span / 72, (rgb('#555d6e') if t < .42 else rgb('#262631')) * lit * (1.06 if i % 2 else .94), bow=.05 * z)
        cov = lambda q0, q1, w0, w1: np.vstack([(a * (1 - q0) + e * q0)[w0:w1], (a * (1 - q1) + e * q1)[w0:w1][::-1]])
        s.area(cov(.0, .34, 0, 24), lambda u, v: ramp([hexa_(rgb('#9aa6b4') * lit), hexa_(rgb('#c2ccd3') * lit)], drift(u / 3, v / 3)), turn, 'long', .7, 4, under=.95)
        for q, w1 in ((.17, 25), (.36, 23), (.52, 17)):                                    # three rows of coverts, each feather a small black and white hem
            row = a * (1 - q) + e * q; d = (e - a) / (np.hypot(*(e - a).T)[:, None] + 1e-6)
            for i in range(1, w1, 2): p0, p2 = row[i], row[min(i + 2, n - 1)]; mid = (p0 + p2) / 2 + d[i] * 2.0 * k; s.line(curve([p0, mid, p2], 4), [.4 * k, 1.5 * k, .4 * k], '#3d4250', shadow=.04); s.line(curve([p0 + d[i] * 1.5 * k, mid + d[i] * 1.6 * k, p2 + d[i] * 1.5 * k], 4), [.3 * k, 1.1 * k, .3 * k], '#e6eae9', shadow=.03)
        s.line(A, [2.6 * k, 1.4 * k], np.minimum(rgb('#c9d1d8') * lit, 1), shadow=.2)
    U = f([(-22, -3), (-13, -8), (0, -10), (9, -8), (12, 0), (9, 8), (0, 10), (-13, 8), (-22, 3)]); s.area(U, ['#6f7a8a', '#98a4b2', '#c9d1d6'], turn, 'long', .72, 5, form=.75, pad=1.1)
    for z in (1, -1): _bars(s, f, k, np.arange(8, -17, -4.4) + (z < 0) * 1.6, lambda q: 9.6 * math.sqrt(max(.05, 1 - ((q + 2) / 18) ** 2)), r, z, rgb)
    s.line(curve(f([(-16, -7.4), (-22.5, -4.4), (-24.4, 0), (-22.5, 4.4), (-16, 7.4)]), 4), [2.4 * k, 4.4 * k, 2.4 * k], '#fbf6e8', shadow=.15)
    s.area(f([(5, -9), (12, -7.8), (20, -4.8), (30, -3.2), (42, -3.1), (42, 3.1), (30, 3.2), (20, 4.8), (12, 7.8), (5, 9), (9.5, 0)]), ['#0f0e16', '#1d1b25', '#454355'], turn, 'long', .75, 6, form=.7, pad=.9)
    _head(s, *f([(43.5, 0)])[0], turn, k * 1.22)
def hexa_(c): return '#%02x%02x%02x' % tuple(int(np.clip(v, 0, 1) * 255) for v in c)

POSES = {'graze': 'graze', 'alert': 'up', 'up': 'up', 'sleep': 'asleep', 'asleep': 'asleep', 'preen': 'preen', 'quarrel': 'quarrel'}
def goose(s, x, y, turn, long=29, pose='graze', bend=0., seed=1, dull=0.):
    """on the ground, from above; long: length of the body in points. pose: graze (neck stretched to the grass), up (head high, waits), asleep (sits, bill under the wing), preen, quarrel.
    bend -1..1: to which side the neck goes"""
    r = np.random.default_rng(seed); pose = POSES[pose]; k = long / 46.; f = lambda p: place(p, x, y, turn, k); dim = lambda c: mix(rgb(c), rgb('#8f8466'), dull); z0 = 1 if bend >= 0 else -1; b = abs(bend); fat = 1.02 + r.normal(0, .04) + (.10 if pose == 'asleep' else 0) + (.12 if pose == 'quarrel' else 0)
    tall = {'asleep': 5., 'graze': 10., 'preen': 10.}.get(pose, 12.) * long / 27; hull0 = place([(-30, 0), (-20, -5.5), (-8, -10 * fat), (4, -11 * fat), (14, -7.6), (18, 0), (14, 7.6), (4, 11 * fat), (-8, 10 * fat), (-20, 5.5)], 0, 0, turn, k)
    hull = cv2.convexHull(np.float32(np.vstack([hull0 + SH * 1.5, hull0 * .9 + SH * tall * 1.1])))[:, 0] + P(x, y); s.shadow(hull, 0, 1.6, .5, SHADE)
    nk = {'graze': [(11, 0), (20, 2 * b), (27, 7 * b), (31, 13 * b)], 'up': [(11, 0), (15.5, .8 * b), (19, 3 * b)], 'asleep': [(10, 0), (15, 3.4), (12, 7.4), (4, 6.6)], 'preen': [(11, 0), (18, 5), (16.5, 12.5), (7, 14.5)], 'quarrel': [(11, 0), (22, 1), (33, 4 * b), (41, 8 * b)]}[pose]; nk = np.float32(nk) * P(1, z0); nc = curve(nk, 7)
    if pose == 'up':                                                                      # the head stands high: its shadow says so
        q = f(nk[:1])[0]; h = q + SH * tall * 2.3; s.shadow(band([q + SH * 3, (q + h) / 2, h], [6.4 * k, 4.4 * k, 4.6 * k]), 0, 1.1, .46, SHADE); a = turn + bend * 40; e = h + SH * 2.5 * k; s.shadow(np.vstack([ellipse(*e, 6.6 * k, 4 * k, a)]), 0, 1.1, .46, SHADE)
    elif pose != 'asleep': s.shadow(band(place(nc, x + 2.4, y + 1.2, turn, k), [9 * k, 7 * k, 6 * k]), 0, 1.4, .46, SHADE)
    s.area(f([(-16, -5), (-29, -4), (-34, -1.6), (-34, 1.6), (-29, 4), (-16, 5)]), dim('#1b1a23'), turn, 'long', .7, 5, pad=.6)
    s.line(curve(f([(-13, -8), (-21.5, -5), (-24, 0), (-21.5, 5), (-13, 8)]), 4), 3.2 * k, dim('#f9f4e6'), shadow=.1)
    s.area(f([(-22, -3), (-12, -9.4 * fat), (1, -11.6 * fat), (12, -9), (16, 0), (12, 9), (1, 11.6 * fat), (-12, 9.4 * fat), (-22, 3)]), [dim('#7f858f'), dim('#c8ccce'), dim('#f6f3ea')], turn, 'long', .7, 4.5, form=.8, pad=1.1)      # pale flanks
    wide = lambda u: 9.9 * fat * math.sqrt(max(.02, 1 - ((u - 1) / 25.) ** 2)) * (1 if u > -6 else 1 - (-6 - u) / 40.)
    for z in (z0, -z0):
        w = f([(13, .4 * z), (13, 6.6 * z), (8, 9.2 * fat * z), (0, 10 * fat * z), (-10, 8.2 * fat * z), (-20, 4.4 * z), (-32, -1.2 * z), (-24, -1.2 * z), (-10, .2 * z)]); lit = 1.08 if (place([(0, z)], 0, 0, turn)[0] @ SH) < 0 else .94
        s.shadow(w, .9, .9, .4); s.area(w, [hexa_(dim(c) * lit) for c in ('#6b7585', '#94a0ae', '#c4ccd3')], turn, 'long', .72, 5, form=.75)
        _bars(s, f, k, np.arange(10.4, -17, -4.5) - (z == z0) * 1.9, wide, r, z, lambda c: dim(c) * min(1, lit), '#343946', '#f2f3ee')
        s.line(curve(f([(-9, 6.6 * fat * z), (-19, 3.8 * z), (-33, -1.4 * z)]), 4), [1.2 * k, 2.6 * k, 1.2 * k], dim('#17161f'), shadow=.25); s.line(curve(f([(-11, 4 * z), (-20, 1.8 * z), (-27, -.4 * z)]), 4), [.6 * k, 1.3 * k, .5 * k], dim('#dfe3e2'), shadow=.05)
    c = [dim('#0f0e16'), dim('#201e28'), dim('#4a485a')]; s.area(f([(8, -8.6), (13.5, -6.8), (18, 0), (13.5, 6.8), (8, 8.6), (10.4, 0)]), c, turn + 90, 'long', .7, 4, form=.6, pad=.6)
    q = f(nc); d = q[-1] - q[-2]; a = math.degrees(math.atan2(d[1], d[0])); wn = {'graze': [10.5, 7.4, 5.8, 5.4], 'up': [11, 9.4, 8], 'asleep': [10.5, 8.4, 7.4, 6], 'preen': [10.5, 7.6, 6.4, 5.6], 'quarrel': [11, 8, 6.4, 5.6]}[pose]
    s.area(band(q, np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(wn)), wn) * k), c, None, 'long', .7, 4, form=.85, pad=.7 if pose != 'up' else 1.8)
    e = q[-1] + d / (np.hypot(*d) + 1e-6) * 3. * k
    if pose == 'asleep':
        s.area(ellipse(*e, 5 * k, 3.9 * k, a), lambda u, v: np.broadcast_to(dim('#fbf1d8'), (np.size(u), 3)), a, 'long', .55, 2.6, under=1, vary=.015, shadow=.05, sheen=.12); t = P(math.cos(math.radians(a)), math.sin(math.radians(a)))
        s.line([q[-1], e + t * 1.2 * k], [4.2 * k, 1.6 * k], dim('#1b1821')); w = e + t * 5.4 * k; s.line(curve([w + P(-t[1], t[0]) * 4.4 * k, w + t * 1.2 * k, w - P(-t[1], t[0]) * 4.4 * k], 4), 1.7 * k, dim('#a9b4bf')); return
    _head(s, e[0], e[1], turn + bend * 40 if pose == 'up' else a, k * (1.26 if pose != 'up' else 1.4), 1 - .1 * dull, pose == 'quarrel')

# ------------------------------------------------------------------ Nora and her things
def nora_shadow(x, y, k=.88, long=1.5):
    """the shadow of somebody who sits on the ground with a board on her knees, as outlines. k: points to a centimetre, long: shadow to height. forward is up"""
    out = [(-17, 0), (-19, 16), (-18, 34), (-13, 50), (-8, 60), (-9, 66), (-14, 70), (-15, 80), (-10, 90), (-5, 93), (-5, 99), (0, 102), (5, 99), (5, 93), (9, 89), (12, 80), (12, 75), (17, 69), (12, 66), (12, 61), (7, 57), (12, 47), (20, 38), (29, 40), (44, 57), (47, 55), (39, 44), (45, 45), (53, 40), (59, 26), (65, 9), (78, 5), (79, 0), (55, 0), (52, 14), (46, 30), (34, 20), (18, 6), (12, 0)]
    pen = [(33, 45), (36, 44), (30, 64), (28, 63)]; g = lambda o: np.stack([x + np.float32(o)[:, 1] * k * long * SH[0], y - np.float32(o)[:, 0] * k + np.float32(o)[:, 1] * k * long * SH[1]], 1)
    return [curve(g(out), 4), g(pen)]

def nora(s, x, y, m=88, turn=-90, move=0, coat=('#8a2320', '#cc3d28', '#f07a48'), hat=('#143b45', '#2f757a', '#8fc0b0'), hair=('#6b3a1c', '#a8622c', '#dda257'), lit=False):
    """straight from above: she sits in the grass on a folded blanket, knees drawn up, and draws on the board that lies on them; the plait falls over her shoulder.
    m = points to a metre; x, y = the middle of her hat; move -1..1: where the pencil hand and the plait are just now"""
    k = m / 100.; f = lambda p: place(p, x, y, turn, k); w = .75 if m < 100 else .85; seed = lambda n: setattr(s, 'r', np.random.default_rng(n)); mv = float(move)
    s.shadow(f([(-24, -30), (28, -27), (28, 29), (-22, 31)]), 2, 2, .5, SHADE); seed(1)
    s.area(f([(-24, -30), (28, -27), (28, 29), (-22, 31)]), lambda u, v: np.where(((((np.stack([u, v], 1) - P(x, y)) @ P(math.cos(math.radians(turn)), math.sin(math.radians(turn)))) / k) % 13 < 3.2)[:, None], rgb('#f0dfb4'), rgb('#3f6b73')), turn + 90, 'laid', .9, 12, vary=.05)
    for z in (1, -1): s.line(f([(-24 + (z > 0) * 2, 30.5 * z), (28, 28 * z)]), 1., '#f0dfb4', 'run', gap=1.4, on=1.4)
    legs = ['#26324a', '#40547a', '#7b91b0']
    s.shadow(f([(60, -19), (84, -17), (84, 17), (60, 19)]), 4, 2, .45, SHADE)
    for z in (1, -1):                                                                     # boots, shins, knees: near things last
        seed(5 + z); b = f([(56, 6 * z), (57, 15 * z), (70, 17.5 * z), (82, 16.5 * z), (87, 11 * z), (82, 5.6 * z), (68, 5 * z)]); s.area(b, ['#14352a', '#2f6a4a', '#86b07c'], turn, 'long', w, 5, form=.9, pad=1.4); s.line(curve(f([(83, 6.5 * z), (87, 11 * z), (82.5, 16 * z)]), 4), 1.6 * k, '#e8d59c'); s.line(f([(59, 5.4 * z), (59.6, 16 * z)]), 2.2 * k, '#173c2e')
        s.area(f([(6, 3 * z), (6, 17 * z), (30, 20 * z), (52, 18.6 * z), (62, 14 * z), (60, 5 * z), (50, 3.6 * z), (30, 2.4 * z)]), legs, turn, 'long', w, 7, form=.95, pad=1.6); s.line(curve(f([(47, 18 * z), (52, 13 * z), (50, 7 * z)]), 4), .9, legs[0], shadow=.05)
    seed(9); body = [(-17, -9), (-18, 0), (-17, 9), (-11, 20), (-1, 26), (8, 23), (13, 11), (14, 0), (13, -11), (8, -23), (-1, -26), (-11, -20)]
    s.shadow(f(body), 3, 2, .5); s.area(curve(f(body), 4), list(coat), turn + 90, 'long', w, 7, form=.95, pad=2.)
    s.line(curve(f([(-12, -19.5), (-15.5, 0), (-12, 19.5)]), 5), .9, coat[0], shadow=.1)
    seed(12); brd = [(24, -22), (54, -19), (52, 23), (22, 20)]; g = f(brd); s.shadow(g, 3, 1.8, .5); s.area(f([(22.4, -23.6), (55.6, -20.6), (53.6, 24.6), (20.4, 21.6)]), '#8a5f3a', turn + 95, 'satin', .8, under=.95)
    s.area(g, '#fffaf0' if not lit else '#fff3d8', turn + 96, 'laid', .8, 20, flat=1, vary=.008, under=1, shadow=.06, sheen=.08)
    ln = lambda p, c='#3d4552', w_=.62: s.line(f(p), w_ * max(1, k), c, shadow=.03, sheen=.05)
    ln([(28, -16), (49, -14), (48, 1), (27, -1), (28, -16)]); ln([(27.6, 3), (47.6, 5), (46.6, 18), (34, 17)]); ln([(35, 6), (45, 15)], '#a8743c')                               # the yard: building, trees, play sand
    for a, b, q in ((33, -11, 3.2), (42, -9, 2.6), (37, -4, 2.3), (43, 9, 3.)): s.area(f(ellipse(a, b, q, q)), '#9fc08a', None, 'satin', .5, under=.9, shadow=.05); s.line(f(ellipse(a, b, q, q)), .5 * max(1, k), '#3f7044', shadow=.03)
    s.line(f([(26, 12), (30, 12.4)]), 2.4 * k, '#e2b14a', shadow=.05)
    def arm(p, wd, n): seed(n); q = curve(np.float32(p), 6); b = band(f(q), np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(wd)), wd) * k); s.shadow(b, 1.8, 1.2, .42); s.area(b, list(coat), None, 'long', w, 6, form=.9, pad=1.2)
    skin = ['#c07a58', '#ecb48e', '#fbd9ba']
    def hand(cx, cy, a, n, tips):
        seed(n); c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); h = lambda p: f(np.stack([cx + np.float32(p)[:, 0] * c - np.float32(p)[:, 1] * z, cy + np.float32(p)[:, 0] * z + np.float32(p)[:, 1] * c], 1))
        s.shadow(h([(-4, -3.6), (4, -3.6), (8, 0), (4, 3.6), (-4, 3.6)]), 1.2, 1, .35)
        for t, l in tips: s.line(h([(1.5, t), (1.5 + l, t * 1.05)]), [2.6 * k, 2. * k], skin[1], shadow=.25, sheen=.15)
        s.area(h(ellipse(0, 0, 4.8, 4.2)), skin, a, 'long', .55, 3, form=.7, flat=.6)
    arm([(1, -21), (13, -28), (24, -26.5)], [14, 12, 9], 20); hand(27.5, -25, 35, 21, ((-2.6, 5), (-.4, 5.8), (1.8, 5.2)))                                                   # the left holds the board
    hx, hy = 31 + 2.4 * mv, 13.5 - 3.4 * mv; arm([(1, 21), (15, 28), (hx - 6, hy + 6.5)], [14, 12, 9], 22); s.line(f([(hx - 4, hy + 6), (hx + 9.5, hy - 7)]), 1.7 * k, '#e8a92c'); s.line(f([(hx + 9.5, hy - 7), (hx + 11.6, hy - 9)]), 1.2 * k, '#2a2a30'); hand(hx, hy, -42, 23, ((-1.8, 5.4), (.4, 6), (2.4, 4.6)))
    seed(30); s.line(curve(f([(-10, -10), (-14, 0), (-10, 10)]), 5), 5.4 * k, '#e9c65a', 'satin', w=.8)                                                                       # scarf
    C0 = f([(1, 0)])[0]; s.shadow(ellipse(*C0, 13.6 * k), 2.6, 1.6, .5)
    seed(31); s.area(f(ellipse(-3.4, 0, 11.6, 12)), list(hair), turn + 90, 'long', .6, 5, form=.6, pad=1)                                                                     # hair under the hat
    q = curve(np.float32([(-11, 6), (-17, 13), (-13 + 1.5 * mv, 21 + 1.2 * mv), (-3 + 3 * mv, 25.5 + 1.6 * mv)]), 9); q = f(q); n = 11; q = spread(q, n); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; o = np.stack([-d[:, 1], d[:, 0]], 1); s.shadow(band(q, [8 * k, 5 * k]), 1.6, 1.2, .5); seed(32)
    for i in range(n):                                                                    # the plait: strands laid over each other from left and right
        wd = (4.6 - 1.6 * i / n) * k
        for z in (1, -1): s.many(*[np.float32([v]) for v in (*(q[i] + o[i] * wd * z), *(q[i] + d[i] * 1.6 * k + o[i] * wd * .7 * z), *(q[i] + d[i] * 4.4 * k - o[i] * wd * .15 * z))], 2.5 * k, ramp(list(hair), np.float32([.62 + .3 * (z * (o[i] @ -SH)) + .08 * (i % 2)])), arch=.6, shadow=.5)
    e = q[-1] + d[-1] * 3 * k; s.line([e - o[-1] * 2.6 * k, e + o[-1] * 2.6 * k], 2.2 * k, '#2f757a'); 
    for t in (-.5, 0, .5): s.line([e, e + (d[-1] + o[-1] * t) * 6 * k], [1.6 * k, .6 * k], hair[2])
    R0 = 12.6 * k; seed(33); s.area(ellipse(*C0, R0 * 1.02, R0), list(hat), 'out', 'long', .8, 4, form=1., pad=1.4)                                                             # the knitted hat: ribs from the crown to the brim
    for i in range(22):
        a = 2 * PI * i / 22; u = P(math.cos(a), math.sin(a)); l = np.clip(.5 - .45 * (u @ SH), 0, 1); s.one(*(C0 + u * R0 * .24), *(C0 + u * R0 * .80), 1.5 * k, ramp(list(hat), np.float32([l * .9 + .1]))[0] * (1.12 if i % 2 else .82), shadow=.35)
    s.line(np.vstack([ellipse(*C0, R0 * .93, R0 * .91), ellipse(*C0, R0 * .93, R0 * .91)[:1]]), 3. * k, '#e9dfc0', 'stem', shadow=.3); s.knots([C0[0] - .4], [C0[1]], 3.4 * k, '#f3e5c3')

def lantern(s, x, y, k=1.):
    """a storm lantern from above, on the ground by her: brass cap, wire, the glass round it"""
    s.shadow(band([(x, y), (x + SH[0] * 15 * k, y + SH[1] * 15 * k)], [9 * k, 7 * k]), 0, 1.2, .5, SHADE); s.area(ellipse(x, y, 6.6 * k), ['#7a4f22', '#c98f3c', '#f3cf7c'], 'rim', 'long', .8, 4, form=.8, pad=1.4); s.area(ellipse(x, y, 5 * k), '#ffe7a6', 'rim', 'long', .7, 3, under=1); s.area(ellipse(x, y, 3.4 * k), ['#6b4520', '#b98236', '#f6d98c'], 'rim', 'long', .7, 3, form=1, pad=.8); s.line([(x - 6 * k, y - 1), (x, y - 1.8), (x + 6 * k, y + 1)], .9 * k, '#4a3a2c')

def peg(s, x, y, k=1., lying=False, seed=1):
    """a surveyor's peg driven into the marsh: squared oak, bevelled top painted red with a brass nail, the shaft seen down to the grass. x, y: where it meets the ground"""
    r = np.random.default_rng(seed); wd = 2.5 * k; t = P(r.uniform(-.8, .9) * k, -15 * k + r.normal(0, .6) * k)
    if lying: a, t = P(x - 7 * k, y), P(15 * k, -2.4 * k); d = t / np.hypot(*t); n = P(-d[1], d[0])
    else: a, d, n = P(x, y), t / np.hypot(*t), P(1, 0)
    l = float(np.hypot(*t)); g = lambda u, v: a + d * u + n * v; s.shadow(band([a, a + SH * 11 * k], [4.6 * k, 3.6 * k]) if not lying else band([g(0, 0) + P(1, 2), g(l, 0) + P(1, 2)], [5 * k, 5 * k]), 0, 1., .5, SHADE)
    side = 1.7 * k
    s.area(np.float32([g(0, -wd), g(l * .62, -wd), g(l * .62, wd - side), g(0, wd - side)]), ['#b98a55', '#e0b67c', '#f7dcaa'], math.degrees(math.atan2(d[1], d[0])), 'satin', .62, under=.95, pad=.8)
    s.area(np.float32([g(l * .6, -wd), g(l, -wd), g(l, wd - side), g(l * .6, wd - side)]), '#dc3a2b', math.degrees(math.atan2(n[1], n[0])), 'satin', .62, under=.95)
    s.area(np.float32([g(0, wd - side), g(l * .62, wd - side), g(l * .62, wd), g(0, wd)]), '#7c5230', math.degrees(math.atan2(d[1], d[0])), 'satin', .55, under=.95); s.area(np.float32([g(l * .6, wd - side), g(l, wd - side), g(l, wd), g(l * .6, wd)]), '#97211d', math.degrees(math.atan2(n[1], n[0])), 'satin', .55, under=.95)
    top = np.float32([g(l, -wd), g(l + 2.1 * k, -wd + 1.1 * k), g(l + 2.1 * k, wd + .3 * k), g(l, wd)]); s.area(top, '#f58a6a', math.degrees(math.atan2(n[1], n[0])), 'satin', .55, under=.95); s.knots([g(l + 1.1 * k, 0)[0]], [g(l + 1.1 * k, 0)[1]], .65 * k, '#f9e08a')
    if not lying:
        for _ in range(7): u = r.uniform(-1.3, 1.3) * wd; h = r.uniform(2.5, 5) * k; s.one(x + u, y + 1.2 * k, x + u * 1.5 + r.normal(0, 1), y - h, .8, ('#d9b25a', '#8d9a4a', '#f0d995')[r.integers(3)], bow=r.normal(0, .15))

def pegs(s, x, y, n, k=1., gap=8., seed=1):
    """as many pegs as days are left, in a row that ends at x on the right, feet at y; at 0 the last one lies in the grass"""
    if n == 0: return peg(s, x - 10 * k, y - 2 * k, k, True, seed)
    for i in range(n): peg(s, x - gap * k * (n - 1 - i), y + (i % 2) * .7 * k, k, False, seed + 10 - (n - i))

def flag(s, x, y, k=1., seed=1, colour=('#b8541c', '#f08a2c', '#ffc36a')):
    """a surveyor's wire flag in a tuft of grass: here one can go"""
    tussock(s, x, y, 7 * k, ['#7a6a34', '#b59c48', '#e6cf78', '#f9ecb0'], seed, .85); s.shadow(band([(x, y), (x + SH[0] * 13 * k, y + SH[1] * 13 * k)], [1.4, 1.4]), 0, .8, .45, SHADE); s.line([(x, y + 1), (x + .6 * k, y - 17 * k)], 1.1 * k, '#4a4048')
    s.area(curve([(x + .6 * k, y - 17 * k), (x + 6 * k, y - 18.2 * k), (x + 12 * k, y - 16 * k), (x + 11.4 * k, y - 9.4 * k), (x + 6 * k, y - 10.4 * k), (x + .5 * k, y - 9 * k)], 3), list(colour), 4, 'long', .7, 5, form=.4, pad=1.2)

def plank(s, x0, y0, x1, y1, w=15, seed=3, boards=3):
    """weathered boards over a creek, two sleepers under them"""
    r = np.random.default_rng(seed); a, b = P(x0, y0), P(x1, y1); d = (b - a) / np.hypot(*(b - a)); n = P(-d[1], d[0]); s.shadow(band([a, b], [w, w]), 6, 2, .55, SHADE)
    for p in (a + d * 5, b - d * 5): s.area(band([p - n * (w * .5 + 3), p + n * (w * .5 + 3)], [3.6, 3.6]), ['#3d2a26', '#6a4a3a', '#94705a'], None, 'satin', .8, pad=1)
    for i in range(boards):
        o = n * (i - (boards - 1) / 2) * w / boards; e0, e1 = a + o - d * r.uniform(-1, 2.6), b + o + d * r.uniform(-1, 2.6); t = r.uniform(-.06, .06)
        s.area(band([e0, e1], [w / boards - 1.2] * 2), lambda x, y, t=t, i=i: ramp(['#8e7560', '#c7ad8a', '#ecd9b4'], np.clip(.55 + t * 4 + (drift(x / 3 + i * 9, y / 9) - .5) * .8, 0, 1)), math.degrees(math.atan2(d[1], d[0])), 'long', .75, 11, pad=1., wild=.02)
        for p in (e0 + d * 6.4, e1 - d * 6.4): s.knots([p[0]], [p[1]], .8, '#4b3a38')

def groyne(s, pts, gap=13, wide=9, k=1., seed=2):
    """a brushwood groyne: two rows of stakes rammed into the flat, bundles of twigs laid between and tied down with wire. seen a little from the land, so the stakes show their length"""
    r = np.random.default_rng(seed); q = spread(np.float32(pts), max(3, int(length(np.float32(pts)) / gap))); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); n = n * np.where(n[:, 1:] > 0, 1, -1); s.shadow(band(q, [wide * 1.5] * len(q)), 7 * k, 2.6, .5, SHADE)
    def stake(p, h):
        s.shadow(band([p, p + SH * 12 * k], [3.4 * k, 2.6 * k]), 0, 1, .42, SHADE); t = p + P(r.normal(0, .7), -h); s.area(band([p, t], [3.4 * k, 3. * k]), ['#5a3d2e', '#a67c56', '#e2c092'], 0, 'satin', .7, form=.9, pad=.8); s.area(ellipse(*t, 1.9 * k, 1.4 * k), '#f4e2bb', 0, 'satin', .6, under=.95)
        for z in (1, -1): s.one(p[0] - 4 * k, p[1] + z, p[0] + 4 * k, p[1] + z + .4, .9, '#cfe0e6', shadow=.05, alpha=.7)
    for i in range(len(q)): stake(q[i] - n[i] * wide * .62, 9 * k)
    s.area(band(q, [wide] * len(q)), ['#4a3026', '#7d573c', '#b58c5c'], None, 'long', .9, 12, wild=.2, pad=1.6, form=.6)
    for i in range(len(q)):
        for _ in range(int(20 * k)): c = q[i] + n[i] * r.uniform(-.5, .5) * wide + d[i] * r.uniform(-gap / 2, gap / 2); a = math.atan2(d[i][1], d[i][0]) + r.normal(0, .22); l = r.uniform(5, 11) * k; u = P(math.cos(a), math.sin(a)) * l; s.one(*(c - u), *(c + u), .9, ('#8a6446', '#b98f5c', '#5b3d31', '#d8b67e', '#a0503a')[r.integers(5)], bow=r.normal(0, .07), shadow=.45)
        if i % 2: s.line([q[i] - n[i] * wide * .55, q[i] + n[i] * wide * .55], 1.3 * k, '#e9dcc0', 'stem')
    for i in range(len(q)): stake(q[i] + n[i] * wide * .62, 10 * k)

def wader(s, x, y, k=1., kind='oystercatcher', pose='stand', flip=False, seed=1):
    """a wader whole, seen across the flat: x, y = its feet. oystercatcher: black over white, long red bill, red eye, pink legs; curlew: brown, streaked, the long bent bill. pose stand, probe, rest"""
    r = np.random.default_rng(seed); z = -1 if flip else 1; f = lambda p: np.stack([x + np.float32(p)[:, 0] * k * z, y - np.float32(p)[:, 1] * k], 1); cur = kind == 'curlew'
    dn = P(9, -13) if pose == 'probe' else P(0, 0); H = lambda p: np.float32(p) + dn; legc = '#e8909a' if not cur else '#8fa0a0'
    sh = lambda o: np.stack([x + np.float32(o)[:, 0] * k * z * .5 + np.float32(o)[:, 1] * k * 1.25 * SH[0], y + np.float32(o)[:, 1] * k * 1.25 * SH[1] + 1], 1); s.shadow(sh([(-1, 0), (1, 0), (2, 11), (12, 14), (15, 22), (19, 29), (12, 31), (6, 25), (-10, 22), (-20, 17), (-10, 11), (-2, 11)]), 0, 1.1, .5, SHADE)
    for a, b in (((-1, 10), (-2, 0)), ((3, 10), (5.5, 1))) if pose != 'rest' else (((1, 10), (.6, 0)),): s.line(f([a, ((a[0] + b[0]) / 2 + .7, (a[1] + b[1]) / 2), b]), 1.5 * k, legc); s.line(f([b, (b[0] + 3.4, b[1] - .4)]), 1.2 * k, legc); s.line(f([b, (b[0] - 1.6, b[1] - .5)]), 1. * k, legc)
    belly = [(-17, 15), (-10, 10), (0, 7.8), (9, 9.6), (13, 14), (10, 20), (-8, 20)]; s.area(curve(f(belly + belly[:1]), 4), ['#b9b2a6', '#f3ecdc', '#fffdf6'] if not cur else ['#a08a68', '#d9c39a', '#f4e6c4'], 0 if z > 0 else 180, 'long', .7 * max(1, k * .8), 5, form=.7, pad=1.4)
    tone = ['#0e0d14', '#201e28', '#54525f'] if not cur else ['#6a4c30', '#a27c50', '#d6b684']
    if pose == 'rest': bk = [(-22, 15), (-10, 14.6), (2, 15.4), (9, 14.6), (13, 13), (15.6, 17), (14.6, 23), (11, 27.6), (6, 28.4), (2, 26), (-2, 24), (-12, 21.4)]
    else: bk = [(-22, 15), (-10, 14.4), (2, 15.4), (8, 15), (12.4, 12), H((16.4, 18)), H((18.6, 23.4)), H((19.6, 27.6)), H((16, 31)), H((11.2, 29.8)), (8.4, 25), (0, 23.8), (-12, 21)] if pose == 'stand' else [(-22, 17), (-10, 15), (2, 15), (8, 13), (12.6, 9.4), (17.6, 7.6), (24, 8), (27.6, 11.6), (26, 16), (20.4, 18.6), (12, 21), (2, 23.4), (-12, 22)]
    s.area(curve(f(bk + bk[:1]), 4), tone, 8 * z, 'long', .72 * max(1, k * .8), 5, form=.75, pad=1.2)
    if cur:
        for _ in range(46): u, v = r.uniform(-18, 12), r.uniform(11, 23); s.one(*f([(u, v)])[0], *f([(u + 2.4, v - .6)])[0], .8 * k, ('#4d3826', '#7a5a38')[r.integers(2)], shadow=.05)
    else: s.line(f([(-13, 16.2), (-4, 16), (3, 17)]), [1.2 * k, 2.4 * k, 1. * k], '#fbf6ea', shadow=.1)
    s.line(f([(-10, 19.4), (-20, 15.6)]), .8 * k, tone[2], shadow=.1); bc = '#ef4f22' if not cur else '#6b4a3a'
    if pose == 'rest': s.line(f([(4, 24), (-7, 22)]), [2.2 * k, 1.2 * k], bc); eye = (8.4, 25.4)
    elif pose == 'probe': s.line(curve(f([(26.4, 10.4), (32, 5), (37, -1 if not cur else -3)]), 4), [2.6 * k, 1.5 * k], bc); eye = (24.4, 13)
    else: s.line(curve(f([(19, 27), (28, 25.8 if not cur else 26.4), (37, 24.6 if not cur else 20)]), 4), [2.6 * k, 1.5 * k], bc); eye = (16.4, 27.6)
    e = f([eye])[0]; s.knots([e[0]], [e[1]], 1.25 * k, '#e8361e' if not cur else '#20160f', shadow=.1); s.knots([e[0]], [e[1]], .5 * k, '#140a0a', shadow=0)
def oystercatcher(s, x, y, turn=0, long=26, seed=1): wader(s, x, y, long / 40., 'oystercatcher', 'stand', abs(turn) > 90, seed)

def quadrat(s, x, y, a=34, turn=8, seed=1):
    """the square frame of one metre that is laid on the marsh to count what grows in it, strung in fields, a peg at each corner"""
    f = lambda p: place(p, x, y, turn, a / 2.); c = f([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]); r = np.random.default_rng(seed)
    for i in range(7): u, v = r.uniform(-.75, .75, 2); (glass_plant, cordgrass, purslane)[i % 3](s, *f([(u, v)])[0], a * r.uniform(.09, .15), seed + i)
    for t in (-.33, .33): s.line(f([(t, -1), (t, 1)]), .7, '#f4ead0', shadow=.5); s.line(f([(-1, t), (1, t)]), .7, '#f4ead0', shadow=.5)
    for p, q in zip(c[:-1], c[1:]): s.shadow(band([p, q], [3, 3]), 2, 1, .5); s.line([p, q], 2.8, '#fbf5e4', 'satin', w=.8)
    for p in c[:-1]: s.knots([p[0]], [p[1]], 2.2, '#d63b2b')

def tripod(s, x, y, k=1., turn=20):
    """her level on its tripod, from above: three yellow legs, the grey telescope across"""
    for a in (turn, turn + 118, turn + 243): u = P(math.cos(math.radians(a)), math.sin(math.radians(a))); s.shadow(band([P(x, y) + SH * 30 * k, P(x, y) + u * 24 * k], [3 * k, 2 * k]), 0, 1.2, .42, SHADE)
    s.shadow(ellipse(x + SH[0] * 32 * k, y + SH[1] * 32 * k, 10 * k, 5 * k), 0, 1.6, .42, SHADE)
    for a in (turn, turn + 118, turn + 243): u = P(math.cos(math.radians(a)), math.sin(math.radians(a))); n = P(-u[1], u[0]); [s.limb([P(x, y) + u * 4 * k + n * z * k, P(x, y) + u * 25 * k + n * z * .3 * k], 2.2 * k, 1.6 * k, ('#9a6a20', '#e2a93a', '#fbdc86')) for z in (-1.4, 1.4)]; s.line([P(x, y) + u * 23 * k, P(x, y) + u * 28 * k], [2 * k, .8 * k], '#55565f')
    s.area(ellipse(x, y, 7 * k), ['#3d4048', '#7b808a', '#c9cdd2'], 'rim', 'long', .7, 4, form=.9, pad=1.4); u = P(math.cos(math.radians(turn + 60)), math.sin(math.radians(turn + 60))); s.limb([P(x, y) - u * 11 * k, P(x, y) + u * 11 * k], 6 * k, 5 * k, ('#1f5f52', '#3f9a80', '#a6dcc0')); s.line([P(x, y) + u * 11 * k, P(x, y) + u * 14 * k], 6.4 * k, '#23262d', 'satin'); s.knots([x + 2 * k], [y - 3 * k], 1.6 * k, '#f2e27a')

def hare(s, x, y, turn=0, k=1., seed=1):
    """a hare in its form from above, ears laid along the back"""
    f = lambda p: place(p, x, y, turn, k); s.shadow(f(ellipse(1, 0, 20, 11)), 5, 2, .5, SHADE); c = ['#5f4226', '#a5793f', '#dcb678']
    s.area(f([(-20, 0), (-17, -8), (-6, -10.4), (7, -7.6), (13, -4.4), (13, 4.4), (7, 7.6), (-6, 10.4), (-17, 8)]), c, turn, 'long', .75, 5, form=.9, pad=1.8, wild=.25); s.area(f(ellipse(-20.5, 0, 3.6, 2.8)), '#f4ecd8', None, 'long', .7, 3, form=.4)
    s.area(f([(10, -4.6), (17, -5), (24, -2.4), (26, 0), (24, 2.4), (17, 5), (10, 4.6)]), c, turn, 'long', .7, 4, form=.8, pad=1.2)
    for z in (1, -1): s.area(f([(15, 1.4 * z), (6, 1.6 * z), (-5, 3.4 * z), (-9, 5 * z), (-5, 6 * z), (6, 5 * z), (14, 4 * z)]), ['#7a5430', '#b98a52', '#e6c690'], turn, 'long', .7, 4, form=.6, pad=1); s.line(f([(-6, 4.6 * z), (-9.4, 5.2 * z)]), 1.6 * k, '#1f1712'); s.knots(*[[v] for v in f([(19, 4.4 * z)])[0]], .95 * k, '#1a120c')

def driftwood(s, x, y, l=60, turn=10, seed=1):
    """a trunk the winter flood left behind, silver and split"""
    r = np.random.default_rng(seed); p = place(np.stack([np.linspace(-l / 2, l / 2, 6), r.normal(0, l * .03, 6)], 1), x, y, turn); s.shadow(band(curve(p, 5), [l * .15, l * .09]), 4, 1.8, .5, SHADE); s.limb(curve(p, 5), l * .15, l * .08, ('#5e5048', '#a8957e', '#ebdcc0'))
    for i in (1, 3): q = p[i]; t = math.radians(turn + r.choice([-1, 1]) * r.uniform(35, 60)); s.limb([q, q + P(math.cos(t), math.sin(t)) * l * .2], l * .06, l * .03, ('#5e5048', '#a8957e', '#ebdcc0'))

def moon_in_water(s, x, y, r=17, seed=1):
    """by night: the full moon lying in the sea below, its light broken by small waves"""
    q = np.random.default_rng(seed)
    for _ in range(150): a = q.normal(0, 1, 2); u, v = x + a[0] * r * 2.3, y + a[1] * r * .95; l = q.uniform(3, 11) * (1.2 - min(1, abs(a[0]) / 3)); s.one(u - l, v - .1 * l, u + l, v + .1 * l, 1.25, ('#c9d8e6', '#8fb0d0', '#f2ecd6')[q.integers(3)], raw=True, sheen=.5, shadow=.08, alpha=float(np.clip(.75 - .22 * np.hypot(*a), .12, .8)))
    s.area(ellipse(x, y, r, r * .97), '#fff4d6', 5, 'laid', 1.2, 12, under=1, raw=True, sheen=.3, vary=.02)
    for _ in range(7): v = y + q.uniform(-.8, .8) * r; l = q.uniform(5, 12); u = x + q.choice([-1, 1]) * r * .85; s.one(u - l, v - .8, u + l, v + .8, 1.4, '#3f6a9c', raw=True, alpha=.85)

def piece(px, night, lamps, box, draw, seed=4):
    """one thing on clear ground, sewn in its own small box (x, y, w, h) of the picture: gives (RGBA, x, y in pixels). draw(t) works in the coordinates of the picture"""
    x0, y0, w, h = [int(math.floor(v)) for v in box]; R = []
    class Moved(Sheet):                                                                    # a small sheet that lies at x0, y0
        def many(t, a, b, c, d, e, g, wd, col, **k):
            f = lambda v, o: np.asarray(v, np.float32) - o
            col = t.hour(col, np.asarray(c, np.float32), np.asarray(d, np.float32)) if t.night and not k.get('raw') else rgb(col); k['raw'] = True
            Sheet.many(t, f(a, x0), f(b, y0), f(c, x0), f(d, y0), f(e, x0), f(g, y0), wd, col, **k)
        def _cover(t, A, pad=0, dx=0, dy=0): B = object.__new__(Shape); B.__dict__.update(A.__dict__); B.x = A.x - x0; B.y = A.y - y0; return Sheet._cover(t, B, pad, dx, dy)
        def _under(t, A, f, k=.75, raw=False):
            g = lambda x, y: (np.broadcast_to(f(x + x0, y + y0), (np.size(x), 3)) if raw else t.hour(np.broadcast_to(f(x + x0, y + y0), (np.size(x), 3)), x + x0, y + y0)); Sheet._under(t, A, g, k, True)
    for g in (0., 1.):
        t = Moved(w, h, px=px, seed=seed, night=night, light=SUN); t.lamps = list(lamps); t.img[:] = g; draw(t); t.flush(); R.append(cv2.resize(t.img, (w * px, h * px), interpolation=cv2.INTER_AREA))
    a = np.clip(1 - (R[1] - R[0]).mean(2, keepdims=True), 0, 1); c = t._finish(R[0] / np.maximum(a, 1e-3)); return (np.dstack([c, a]) * 255 + .5).clip(0, 255).astype(np.uint8), x0 * px, y0 * px
