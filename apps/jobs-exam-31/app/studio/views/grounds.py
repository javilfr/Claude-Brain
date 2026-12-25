#!/usr/bin/env python3
"""grounds.py <what> <phone|desk> <day|night> [px]: worth-creek worth-head strip-1..6 weeks-creek weeks-head"""
from tools import *
what, name, night = sys.argv[1], sys.argv[2], sys.argv[3] == 'night'; phone = name == 'phone'; W = 390 if phone else 1440; px = int(sys.argv[4]) if len(sys.argv) > 4 else (3 if phone else 2); TRY = f'{V}/tries/raw' if len(sys.argv) > 4 else f'{V}/data/raw'; OUT = f'{V}/tries' if len(sys.argv) > 4 else V; os.makedirs(TRY, exist_ok=True); n_ = N(night)
def hour(s, c, x=0, y=0):
    """the threads for the dark, dyed so that each ground keeps its own colour"""
    c = rgb(c)
    if not s.night: return c
    one = c.ndim == 1 and np.ndim(x) == 0; n = max(np.size(x), 1 if c.ndim == 1 else len(c)); c = np.broadcast_to(c, (n, 3)); g = (c @ np.float32([.3, .55, .15]))[:, None]; out = np.maximum(c * 1.18 - g * .18, 0) * np.float32([.27, .28, .37]) + np.float32([.012, .024, .055])
    for lx, ly, r, lc in s.lamps: f = np.broadcast_to(np.maximum(0, 1 - np.hypot(np.asarray(x) - lx, np.asarray(y) - ly) / r) ** 1.8, (n,))[:, None]; out = out + (c * .8 + .05) * lc * f
    return out[0].astype(np.float32) if one else out.astype(np.float32)
Sheet.hour = hour
def plan(s, fun, near=30):
    """Land out of a true function f(x, y) > 0 on land, in points of the tile: so it repeats where f repeats"""
    L = object.__new__(Land); L.K, L.pad, L.w, L.h = 3., 16, s.w, s.h; ox, oy = getattr(s, 'ox', 0), getattr(s, 'oy', 0); H_, W_ = int((s.h + 32) * 3), int((s.w + 32) * 3); yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32) / 3 - 16; d = fun(xx - ox, yy - oy); L.land = d > 0
    L.d = cv2.distanceTransform(L.land.astype(np.uint8), cv2.DIST_L2, 5) / 3; L.dw = cv2.distanceTransform((~L.land).astype(np.uint8), cv2.DIST_L2, 5) / 3; b = cv2.GaussianBlur(np.clip(L.d - L.dw, -near, near), (0, 0), 5); L.gx, L.gy = [cv2.GaussianBlur(cv2.Sobel(b, -1, *q), (0, 0), 5) for q in ((1, 0), (0, 1))]; L.ang = np.degrees(np.arctan2(L.gx, -L.gy)).astype(np.float32); return L
def bank(s, L, mud, wide=5., per=(None, None), far=(8, 3.2, .62)):
    ox, oy = getattr(s, 'ox', 0), getattr(s, 'oy', 0); s.shadow(L.shape(L.land), *far, (.30, .36, .55)); s.shadow(L.shape(L.land), 3, 1.5, .5, (.3, .33, .5)); lit = (L.gx * SH[0] + L.gy * SH[1]) / (np.hypot(L.gx, L.gy) + 1e-3)
    s.area(L.shape(L.land & (L.d < wide + 4)), lambda x, y: ramp(list(mud), np.clip(.42 + .30 * L.at(lit, x, y) + (pdrift(x - ox, y - oy, 9, 9, *per) - .5) * .5 - (L.far(x, y) < 1.4) * .22, 0, 1)), lambda x, y: L.at(L.ang, x, y), 'long', 1., 7, vary=.05, wild=.12, sheen=.3)
def tuftline(s, L, col, n, seed, where=None, long=8., inland=4., w=.85, gold='#d9a94e'): fringe(s, L, lambda x, y: mix(col(x, y), np.broadcast_to(rgb(gold), (np.size(x), 3)), np.full(np.size(x), .4)), n, inland, long, seed, where, w)
def candles(s, xs, ys, size, seed=1, c=('#6d1526', '#a92a2f', '#d94a37', '#f08a5a')):
    """glasswort: jointed branching candles, seen from above and a little from the side, the light on their left"""
    r = np.random.default_rng(seed)
    for x, y, R in zip(xs, ys, size):
        n = r.integers(6, 11); a = np.sort(r.uniform(-2.9, -.25, n)); l = R * r.uniform(.6, 1.1, n); t = np.clip(.62 - .32 * np.cos(a) + r.normal(0, .14, n), 0, 1); s.shadow(ellipse(x + R * .4, y + R * .1, R * .8, R * .35), 1., 1.2, .5)
        x0 = x + r.normal(0, R * .1, n); s.many(x0, np.full(n, y), x0 + np.cos(a) * l * .4, y + np.sin(a) * l * .65, x + np.cos(a) * l, y + np.sin(a) * l, 1.35, ramp(list(c), t), shadow=.5)
        for q in (.45, .75): m = r.random(n) < .8; bx, by = (x + np.cos(a) * l * q)[m], (y + np.sin(a) * l * q)[m]; g = a[m] + r.choice([-1, 1], m.sum()) * r.uniform(.5, .9, m.sum()); k = R * .32; s.many(bx, by, bx + np.cos(g) * k * .5, by + np.sin(g) * k * .5, bx + np.cos(g) * k, by + np.sin(g) * k, 1.05, ramp(list(c), np.clip(t[m] + .12, 0, 1)), shadow=.4)
def reed(s, x, y, l, a, seed=1):
    """one reed laid over by the wind: straw stalk, long leaves, the plume combed to the lee"""
    r = np.random.default_rng(seed); t = math.radians(a); d = P(math.cos(t), math.sin(t)); n = P(-d[1], d[0]); e = P(x, y) + d * l; m = P(x, y) + d * l * .5 + n * l * r.uniform(.03, .09); s.line(curve(np.float32([(x, y), m, e]), 6), [1.35, .7], ('#b98b3c', '#d8ac58', '#8f6a34', '#e9c77a')[r.integers(4)], shadow=.55)
    for q in r.uniform(.15, .7, 2): b = P(x, y) + d * l * q; z = r.choice([-1, 1]); g = b + d * l * .34 + n * z * l * .12; s.line(curve(np.float32([b, (b + g) / 2 + n * z * 1.6, g]), 5), [1.7, .5], ('#e6c06a', '#c7a04c', '#a9a45a')[r.integers(3)], shadow=.4)
    k = 22; u = r.random(k) ** .8; L_ = l * .30; b = e + d * L_ * (u[:, None] - .25); z = r.normal(0, 1, k); f = b + d * r.uniform(2.6, 5.6, k)[:, None] + n * (z * 2.1 * (1.15 - u))[:, None]; s.many(*b.T, *((b + f) / 2 + n * (z * .7)[:, None]).T, *f.T, .8, ramp(['#4f2c35', '#83505a', '#b98a74', '#ecd0a2'], np.clip(.45 - z * .14 * (1 if n @ SH > 0 else -1) + r.normal(0, .16, k), 0, 1)), shadow=.5)
def cast(s, x, y, R, seed=1, c=('#4b3a44', '#8a6d66', '#d3b394')):
    """what a lugworm leaves on the flat at low water: a little heap of coiled sand, beside it the funnel"""
    r = np.random.default_rng(seed); s.shadow(ellipse(x, y, R, R * .8), R * .6, 1.2, .6); a0 = r.uniform(0, 6)
    for q in (1., .62, .3): a = np.linspace(a0, a0 + 5.4 + q, 14); a0 += 2; s.line(np.stack([x + np.cos(a) * R * q * (1 + .1 * np.sin(3 * a)) - R * .12 * (1 - q), y + np.sin(a) * R * q * .8 - R * .3 * (1 - q)], 1), R * .42, [rgb(c[1]), mix(c[1], c[2], .6), rgb(c[2])][int((1 - q) * 2.9)], 'stem', shadow=.5)
    fx, fy = x + r.choice([-1, 1]) * R * 2.3, y + R * r.uniform(-.5, 1.4); s.shadow(ellipse(fx - .4, fy - .3, R * .5, R * .4), 0, .8, .7)
def tracks(s, p, kind, seed=1, c='#241d30', k=1.):
    """a line of footprints: 'bird' three toes, 'boot' her rubber boots, 'hare' two and two"""
    r = np.random.default_rng(seed); p = np.float32(p); step = {'bird': 6.5, 'boot': 17, 'hare': 26}[kind] * k; q = spread(curve(p, 10), max(3, int(length(p) / step))); d = np.gradient(q, axis=0); a = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    for i, ((x, y), t) in enumerate(zip(q, a)):
        z = 1 if i % 2 else -1; f = lambda o: place(o, x, y, t, k)
        if kind == 'bird':
            for g in (-32, 0, 32): e = P(math.cos(math.radians(g)), math.sin(math.radians(g))) * 3.4; s.line(f([(0, z * 1.6), (e[0], e[1] + z * 1.6)]), .75, c, shadow=.2, sheen=.1)
        elif kind == 'boot':
            for o in (f(ellipse(2.6, z * 4, 5., 2.7)), f(ellipse(-5.4, z * 3.7, 2.4, 2.1))): s.area(o, [mix(c, '#000000', .1), rgb(c), mix(c, '#c9d6e6', .35)], t + 90, 'satin', .8, form=.7, shadow=.2, sheen=.2); s.line(o[24:46], .7, mix(c, '#f3dcc0', .55), shadow=.1)
        else:
            for u, v, R in ((-6, -1.8, 1.7), (-2, 1.4, 1.7), (7, -3, 2.6), (7.6, 3, 2.6)): s.area(f(ellipse(u, v, R * 1.3, R * .8)), c, t, 'satin', .7, shadow=.15, sheen=.1)
def spots(L, n, gap, ok, seed, W, H, ox=0, oy=0, rad=(4, 8)):
    """places that keep apart, where ok(x, y) says how likely"""
    r = np.random.default_rng(seed); q = []
    for _ in range(n * 40):
        x, y = r.uniform(-6, W + 6), r.uniform(0, H)
        if len(q) >= n: break
        if L.far(x + ox, y + oy) < 3 or r.random() > ok(x, y): continue
        R = r.uniform(*rad); 
        if all(math.hypot(x - a, (y - b) * 1.2) > gap * (R + c) / 2 for a, b, c in q): q.append((x, y, R))
    return sorted(q, key=lambda p: p[1])
def join(s, raw, wash, y1):
    """the head stands on the tile: its last rows are the tile's own"""
    H_, q = int(s.h), s.q; t = np.concatenate([raw] * 3)[-int(H_ * q):]; s.flush(); s.img[:] = t[:, :s.img.shape[1]]
save = lambda s, p: s.save(p)

# ================================================================ WORTH IT
CH = 240
def creekcol(x, y, H=CH):
    a = (pdrift(x, y, 90, 26, W, H) - .5) * .8 + (pdrift(x, y, 34, 4.4, W, H, 1) - .5) * .42; c = ramp(['#153f78', '#1f5a9c', '#3179b6', '#6cabd0', '#b5d6de'], np.clip(.42 + a, 0, 1)); g = ease(.63, .80, pdrift(x, y, 46, 3.4, W, H, 2)) * ease(.42, .62, pdrift(x, y, 110, 44, W, H, 3)); return mix(c, np.broadcast_to(rgb('#f6bd8c'), (np.size(x), 3)), g * .8)
wavy = lambda x, y, H=CH: np.degrees(.20 * np.sin(2 * PI * (x / W * max(2, round(W / 130)) + y / H)) + .13 * np.sin(2 * PI * (x / W * max(3, round(W / 74)) - 2 * y / H)))
def worth_creek():
    s = Round(W, CH, True, True, px=px, seed=5, night=night, cloth='#1f5a9c'); s.area(box(-9, -9, s.w + 18, s.h + 18), lambda x, y: creekcol(x - 24, y - 24), lambda x, y: wavy(x - 24, y - 24), 'long', 1.25, 20, vary=.03, wild=.03, sheen=.28, arch=.14, twist=-.3, shadow=.22, under=.92)
    put(s.tile(), f'{OUT}/worth/creek{"-desk" if not phone else ""}{n_}.png'); np.save(f'{TRY}/worth-{name}{n_}.npy', s.raw().astype(np.float16))
def worth_head():
    H = 300; s = Sheet(W, H, px=px, seed=8, night=night, light=SUN); join(s, np.load(f'{TRY}/worth-{name}{n_}.npy').astype(np.float32), 0, 0)
    if night: s.lamp(W * .74, -30, 210 if phone else 420, '#ffb070', .7)
    top = 34 if phone else 38; shore_ = lambda x: 26 + 7 * np.sin(x / 43. + 1) + 4 * np.sin(x / 17.) - 62 * (1 - ease(W * .40, W * .72, x)); isle = (W * .93, 236, 62, 30) if phone else (W * .86, 226, 190, 40)
    wob = lambda x, y: (drift(x / 14, y / 14) - .5) * 9 + (drift(x / 5, y / 5) - .5) * 3
    L = plan(s, lambda x, y: np.maximum(shore_(x) - y, (1 - np.hypot((x - isle[0]) / isle[2], (y - isle[1]) / isle[3])) * isle[3]) + wob(x, y))
    def glow(x, y):
        t = np.clip(y / 235 + (drift(x / 80 + 2, y / 9) - .5) * .30 + .10 * (x / W), 0, 1); c = ramp(['#fbdc94', '#fccd90', '#f8bd95', '#e6b0a2', '#93a9c4', '#4a7db5'], t); c = c + (rgb('#fff0c4') - c) * (np.exp(-((x - W * .74) / (70 if phone else 200)) ** 2) * ease(.52, .75, drift(x / 28 + 7, y / 2.6)) * .8 * (1 - ease(150, 230, y)))[:, None]; return mix(c, creekcol(x, y + 180), ease(150, 244, y + (drift(x / 40, y / 6 + 3) - .5) * 60))
    m = ~L.land.copy(); yy = np.mgrid[0:m.shape[0], 0:m.shape[1]][0] / 3. - 16; xx = np.mgrid[0:m.shape[0], 0:m.shape[1]][1] / 3. - 16; m = (yy < 246 + (drift(xx / 30, yy / 5) - .5) * 26).astype(np.uint8) > 0
    s.area(L.shape(m), glow, lambda x, y: wavy(x, y + 180) * .8, 'long', 1.25, 22, vary=.02, wild=.025, sheen=.24, arch=.12, twist=-.3, shadow=.18, under=.92)
    bank(s, L, ('#4a2f42', '#84544e', '#c98f62')); G = ['#8a5a3a', '#c98e48', '#efc36c', '#fde7a4']; col = lambda x, y: ramp(G, np.clip(.55 + (drift(x / 40, y / 24) - .5) * .8, 0, 1)); meadow(s, L, L.land, col, lambda x, y: 12 + 30 * (drift(x / 70 + 8, y / 40) - .5), wild=.14)
    glasswort(s, L, 420 if phone else 1500, 3); tuftline(s, L, col, 1300 if phone else 4200, 2)
    r = np.random.default_rng(4); x, y, _ = L.edge(5, 500, 11, lambda a, b: (b > 0) & (b < H)); q = []
    for a, b in zip(x, y):
        if len(q) < (7 if phone else 22) and all(math.hypot(a - u, b - v) > 20 for u, v in q): q.append((a, b)); purslane(s, a, b, r.uniform(3, 6), len(q))
    for i, (a, b, R) in enumerate(spots(L, 5 if phone else 22, 1.7, lambda x, y: float(L.far(x, y) > 10), 6, W, H, rad=(7, 12))): (lavender if i % 3 else lambda s, x, y, R, i: tussock(s, x, y, R, G, i))(s, a, b, R, i)
    # the skein comes in low from the right: a long arm and a short one, no two beats alike
    lead = (150, 178) if phone else (640, 196); sp = 50 if phone else 62; F = [(0, 0)]
    for i in range(1, 6 if phone else 11): F.append((i * (36 if phone else 53), -i * (19 if phone else 12.6)))
    for i in range(1, 3 if phone else 6): F.append((i * (40 if phone else 57), i * (13.5 if phone else 11.)))
    for i, (a, b) in enumerate(sorted(F, key=lambda p: p[1])):
        x, y = lead[0] + a + r.normal(0, 2.5), lead[1] + b + r.normal(0, 3)
        if x < W + 30: goose_fly(s, x, y, -178 + r.normal(0, 4) + (6 if b < 0 else -5), sp * r.uniform(.94, 1.04), float(np.clip(r.normal(0, .5), -.7, .7)), (22, 16), seed=i + 2)
    save(s, f'{OUT}/worth/{name}{n_}.png')
STRIPS = {1: (['#c2705a', '#e39c7e', '#f5c4a2', '#fde0c4'], ('#4a2434', '#7d3f42', '#b56f58'), '#e08a52'), 2: (['#a07f98', '#c9adbf', '#e6d1d8', '#f8ece8'], ('#3f2c44', '#715067', '#a98694'), '#b893b0'), 3: (['#c58a2c', '#e6b550', '#f6d584', '#fdebb4'], ('#46301f', '#7c5733', '#b98a54'), '#d89a34'), 4: (['#8a8c3c', '#b9b660', '#dcd48c', '#f1eabc'], ('#33352c', '#5f5a3c', '#96875a'), '#c9bf52'), 5: (['#6f9fbd', '#a9c3ca', '#e6d2b6', '#faead0'], ('#3a3a56', '#64708c', '#9fb0b8'), '#a8b38c'), 6: (['#8cbcb4', '#bcdcd2', '#deeee8', '#fbfefa'], ('#3f4258', '#6f7a8e', '#a9bcc4'), '#e6f1ee')}
def strip(i):
    H = 190 if phone else 170; calm = 296 if phone else 960; G, mud, gold = STRIPS[i]
    def draw(s):
        if night: s.lamp(calm * .45, H / 2, calm * 1.1, '#ffd9b0', .16)
        r = np.random.default_rng(40 + i); a = lambda x, k: 4.5 * np.sin(x / 47. + i * 1.7 + k) + 3.2 * np.sin(x / 19. + i * 2.3 + k * 2); wob = lambda x, y: (drift(x / 13 + i * 9, y / 13) - .5) * 8 + (drift(x / 5, y / 5 + i) - .5) * 3
        L = plan(s, lambda x, y: np.minimum(y - 17 - a(x, 0), H - 17 - a(x, 2.2) - y) + wob(x, y)); lie = lambda x, y: 8 + i * 3 + 26 * (drift(x / 70 + i, y / 40) - .5)
        full = lambda x, y: np.maximum(ease(calm - 10, calm + 34, np.asarray(x) - 10 + (16 if phone else 60) * np.sin(np.asarray(y) / 27. + i * 1.9) - (8 if phone else 40) * (i % 3) + (drift(np.asarray(x) / 16. + i, np.asarray(y) / 9.) - .5) * (62 if phone else 130)), 1 - ease(10, 17, L.far(x, y)))      # 0 where words stand, 1 at the edges and on the right
        col = lambda x, y: ramp(G, np.clip(.60 + (drift(x / 60 + i * 3, y / 26) - .5) * .55 + (drift(x / 7, y / 5) - .5) * .12 - .12 * full(x, y), 0, 1)); bank(s, L, mud, 4.5, far=(6, 2.6, .55)); f1 = lambda x, y: float(full(np.float32([x]), np.float32([y]))[0])
        sew = lambda **k: meadow(s, L, L.land, col, lie, **{'inner': 4., 'wild': .08, **k})
        many = (lambda n: n if phone else int(n * 3.1))
        if i == 1:
            sew(length=9); q = spots(L, many(150), .95, lambda x, y: f1(x, y) ** 1.5 * .9, 3, W, H, rad=(5, 9.5)); s.area(L.shape(L.land & (L.d > 3.5) & (up_(lambda x, y: full(x, y) + (drift(x / 11., y / 8.) - .5) * 1.1, L) > .78)), lambda x, y: ramp(['#7c1f2d', '#a9302f', '#cf5038'], np.clip(.4 + (drift(x / 9, y / 7) - .5), 0, 1)), lie, 'long', 1., 6, wild=.3, cover=1.5, under=.45); glasswort(s, L, many(700), 3); candles(s, *np.array(q).T, 3)
        elif i == 2:
            sew(); tuftline(s, L, col, many(1500), 2, long=6.5, gold=gold); [lavender(s, x, y, R, k + 9) for k, (x, y, R) in enumerate(spots(L, many(44), 1.05, lambda x, y: f1(x, y) ** 2, 5, W, H, rad=(7, 13)))]
        elif i == 3:
            sew(length=10); tuftline(s, L, col, many(2100), 2, long=9, gold=gold); q = spots(L, many(105), .62, lambda x, y: f1(x + 14, y) ** 2 * (1 if x > calm - 6 else .45), 5, W, H, rad=(14, 26))
            for k, (x, y, R) in enumerate(q): u = x > calm - 24; reed(s, x - (6 if u else 0), y + (4 if u else 0), R * (2.0 if u else 1.15), (-34 if u else -8) + r.normal(0, 9), k)
        elif i == 4:
            sew(); tuftline(s, L, col, many(1900), 2, long=8.5, gold=gold); [tussock(s, x, y, R, ['#3f5a28', '#7f9438', '#c2c257', '#f3ea9e'] if k % 3 else ['#7a5f2a', '#b9983f', '#e2c763', '#fbeeae'], k + 5, .95, .8) for k, (x, y, R) in enumerate(spots(L, many(62), .82, lambda x, y: f1(x, y) ** 1.6, 5, W, H, rad=(8, 15)))]
        elif i == 5:
            rp = lambda x, y: np.sin((y + 9 * drift(x / 34, y / 30)) * 1.05 + 5 * drift(x / 60 + 4, y / 50)); s.area(L.shape(L.land & (L.d > 3)), lambda x, y: ramp(G, np.clip(.58 + rp(x, y) * (.06 + .20 * full(x, y)) + (drift(x / 110, y / 9) - .5) * .42, 0, 1)), lambda x, y: 5 * np.cos(x / 23), 'long', 1.15, 14, vary=.02, wild=.04, sheen=.42, arch=.15, shadow=.2)
            def rill(p, a, l, w, deep):                                                        # rills that drain the flat into the creek: a root and its branches
                q = [np.float32(p)]
                for _ in range(max(3, int(l / 5))): a += r.normal(0, .26); q.append(q[-1] + P(math.cos(a), math.sin(a)) * 5)
                q = curve(np.float32(q), 4); s.line(q + P(.5, .5), [w * 1.5, .9], '#a58d84', shadow=.2); s.line(q, [w, .6], '#6fa0bd', shadow=.15); s.line(q - P(.2, .2), [w * .4, .3], '#c4e2e6', shadow=0)
                if deep:
                    for z in (-1, 1, -1)[:deep + 2]: j = int(len(q) * r.uniform(.3, .85)); b = q[min(j + 1, len(q) - 1)] - q[j]; rill(q[j], math.atan2(b[1], b[0]) + z * r.uniform(.5, .9), l * r.uniform(.35, .55), w * .6, deep - 1)
            for x0, z, l in (((calm + 26, 1, 62), (calm + 62, -1, 44), (calm + 84, 1, 36)) if phone else ((990, 1, 88), (1062, -1, 50), (1130, 1, 60), (1236, -1, 92), (1290, 1, 40), (1396, 1, 84))): rill((x0, H - 9 if z > 0 else 9), -z * PI / 2 + r.normal(0, .25), l, 4.4 if l > 55 else 3.2, 1)
            [cast(s, x, y, R, k, ('#4d5a74', '#8f9aa6', '#f0dcb8')) for k, (x, y, R) in enumerate(spots(L, many(20), 5., lambda x, y: f1(x, y) if L.far(x, y) > 9 else 0, 5, W, H, rad=(2.6, 4)))]; glasswort(s, L, many(260), 3); x = calm + (46 if phone else 170); tracks(s, [(x - 32, H * .30), (x - 12, H * .40), (x + 6, H * .5)], 'bird', c='#3f5c7c'); oystercatcher(s, x + 14, H * .55, 35, 27)
        else:
            sew(length=8); tuftline(s, L, col, many(2100), 2, long=8, gold=gold); [tussock(s, x, y, R, ['#4f8f86', '#8cc0bb', '#d3e8ea', '#ffffff'], k + 5, .95, .4) if k % 4 else purslane(s, x, y, R * .55, k) for k, (x, y, R) in enumerate(spots(L, many(56), .95, lambda x, y: f1(x, y) ** 1.6, 5, W, H, rad=(8, 13)))]
            k = r.integers(0, 99, 1); X, Y = r.uniform(0, W, many(520)), r.uniform(10, H - 10, many(520)); o = (L.far(X, Y) > 3) & (full(X, Y) > .5); s.knots(X[o], Y[o], r.uniform(.45, .8, o.sum()), '#ffffff')
            if not phone: tracks(s, [(1000, 118), (1100, 84), (1230, 96), (1360, 60)], 'hare', c='#6fa39f')
    put(clear(draw, W, H, px, 3, night), f'{OUT}/worth/strip-{i}{"-desk" if not phone else ""}{n_}.png')
def up_(f, L):
    yy, xx = np.mgrid[0:L.land.shape[0]:6, 0:L.land.shape[1]:6].astype(np.float32) / 3 - 16; return cv2.resize(f(xx.ravel(), yy.ravel()).reshape(xx.shape).astype(np.float32), L.land.shape[::-1])

# ================================================================ THE NEXT FOUR WEEKS
WH = 480; CX, CW = (100, 20) if phone else (500, 42)
mid = lambda y: CX + (7 if phone else 24) * np.sin(2 * PI * y / WH + .6) + (5 if phone else 13) * np.sin(4 * PI * y / WH + 2)
run = lambda y: mid(y) + (4 if phone else 13) * np.sin(4 * PI * y / WH + 3.4) + (3 if phone else 5) * np.sin(6 * PI * y / WH + 1)
def gully(x, y):
    """above 0 on the flat, below in the creek; small rills run in from both sides"""
    H = WH; d = np.abs(x - mid(y)) - CW + 2.5 * np.sin(2 * PI * y / WH * 3 + 1 + (x > CX) * 2)
    for y0, z, l, w in ((92, -1, 44, 4), (318, -1, 58, 5), (210, 1, 30, 4)) + (() if phone else ((60, 1, 120, 6), (390, 1, 90, 5), (430, -1, 170, 7), (180, -1, 130, 6))):
        l = l * (1 if phone else 1.6); u = (x - CX) * z - CW; yc = y0 + 7 * np.sin(u / 13.) + u * .22; dy = (y - yc + H / 2) % H - H / 2; d = np.minimum(d, np.maximum(np.abs(dy) - w * (1 - np.clip(u, 0, l) / l) * .6, np.maximum(u - l, -u - 12)))
    return d + (pdrift(x, y, 12, 12, None, WH) - .5) * 6 + (pdrift(x, y, 5, 5, None, WH, 1) - .5) * 2.4
FLAT = ['#2a2138', '#443446', '#67504f', '#96755e']
def flat(x, y, H=WH):
    n = 50; ph = 2 * PI * n * y / WH + 9 * (pdrift(x, y, 60, 70, None, WH, 2) - .5) + 5 * (pdrift(x, y, 22, 40, None, WH, 3) - .5); rp = np.sin(ph); far = np.abs(x - mid(y)) - CW; still = ease(20, 50, far) * (x > CX); c = ramp(FLAT, np.clip(.40 + rp * (.25 - .13 * still) + (pdrift(x, y, 70, 60, None, WH) - .5) * .20 + .22 * (1 - ease(0, 26, far)), 0, 1)); w = np.clip(-rp - .25, 0, 1) * (.80 - .36 * still); return mix(c, np.broadcast_to(rgb('#4a78a8'), (np.size(x), 3)), w)
def sky(x, y, wide=0.):
    """what the creek gives back: a pale winter sky, cream and rose low in it; beside it the slopes of wet silt"""
    ww = (10 if phone else 20) + (2.5 if phone else 5) * np.sin(2 * PI * y / WH * 3 + 2) + (pdrift(x, y, 9, 11, None, WH, 7) - .5) * 9 + wide; e = np.abs(x - run(y)) - ww
    t = np.clip(.5 + (pdrift(x, y, 13, 40, None, WH, 4) - .5) * .8 + (pdrift(x, y, 4, 26, None, WH, 5) - .5) * .5, 0, 1); c = ramp(['#8fb7d4', '#bcd6e2', '#e4ecea', '#fbeeda', '#f8d9bf'], t); c = mix(c, np.broadcast_to(rgb('#6f9cc4'), (np.size(x), 3)), ease(-6, 0, e) * .7)
    silt = ramp(['#5d4a5c', '#8a7078', '#b89a8a', '#dcc3a6'], np.clip(.62 - e / 26 + (pdrift(x, y, 5, 17, None, WH, 8) - .5) * .9, 0, 1)); o = np.abs(x - mid(y)) > CW + 3; return mix(mix(c, silt, ease(-.6, .8, e)), ramp(['#7fa6c6', '#c3d8e0'], np.clip(pdrift(x, y, 9, 9, None, WH, 4), 0, 1)), o * .9)
def tilebank(s, L, oy, m=True):
    lit = (L.gx * SH[0] + L.gy * SH[1]) / (np.hypot(L.gx, L.gy) + 1e-3); s.area(L.shape(L.land & (L.d < 7.5) & m), lambda x, y: ramp(['#3a2838', '#6d4a4a', '#a97a5e', '#e0b88a'], np.clip(.42 + .34 * L.at(lit, x, y) - .03 * L.far(x, y) + (pdrift(x, y - oy, 9, 9, None, WH) - .5) * .5, 0, 1)), lambda x, y: L.at(L.ang, x, y), 'long', 1., 7, vary=.05, wild=.14, sheen=.32)
def mudflat(s, L, oy, H, things=True, top=-99, ox=0):
    """the flat, its bank, the wet edge; oy = where the sheet's 0 lies in the tile"""
    F = lambda f: lambda x, y: f(x - ox, y - oy)
    s.area(L.shape(L.land), F(flat), lambda x, y: 6 * np.cos((x - ox) / 31) + 5 * np.sin(2 * PI * (y - oy) / WH * 2 + (x - ox) / 50), 'long', 1.15, 13, vary=.03, wild=.05, sheen=.34, arch=.18, shadow=.24, under=.9)
def weeks_creek():
    s = Round(W, WH, False, True, px=px, seed=7, night=night, cloth='#3b2f45'); o = s.oy; L = plan(s, gully)
    s.area(L.shape(~L.land | (L.d < 3)), lambda x, y: sky(x, y - o), lambda x, y: L.at(L.ang, x, y), 'long', 1.2, 17, vary=.02, wild=.03, sheen=.26, arch=.12, twist=-.3, shadow=.18, under=.92); s.shadow(L.shape(L.land), 5, 2.4, .5, (.35, .36, .6)); mudflat(s, L, o, WH)
    tilebank(s, L, o)
    r = np.random.default_rng(3); q = []; k = 1 if phone else 3
    ok = lambda x, y: (.0 if L.far(x, y + o) < 9 else 1.) * (1. if x < CX or x > W - 26 or abs(x - CX) < CW + 26 else .05 if phone else .10)
    for i, (x, y, R) in enumerate(spots(L, 13 * k, 4.6, ok, 5, W, WH, 0, o, (3.4, 5))):
        if 4 < x < W - 8: s.thing(lambda t, X, Y: cast(t, X, Y, R, i), x, y, 16, i)
    x, y, a = L.edge(1.2, 900 * k, 4); y = y - o; g = (y >= 0) & (y < WH) & (pdrift(x, y, 20, 30, None, WH, 6) > .56) & (x < W)            # glasswort, the last of it, on the bank
    for i, (u, v) in enumerate(list(zip(x[g], y[g]))[:46 * k]): s.thing(lambda t, X, Y: candles(t, [X], [Y], [3.6 + i % 4], i), u, v, 12, i)
    if not phone: tr = [((60, 40), (150, 110), (250, 150), (330, 250)), ((1290, 300), (1350, 360), (1400, 440))]
    else: tr = [((14, 200), (26, 236), (22, 268))]
    for i, p in enumerate(tr): s.thing(lambda t, X, Y: tracks(t, np.float32(p) - p[0] + (X, Y), 'bird', i, '#1b1527'), *p[0], 260, i)
    for i, y in enumerate((150, 385) if phone else (70, 170, 290, 400)):                    # shells: cockles, bone white
        x = [16, 48, 90, 380][i] if phone else [230, 90, 380, 640][i]; s.thing(lambda t, X, Y: [t.area(place(ellipse(0, 0, 3.4, 2.8), X, Y, 30 * i), ['#a98f80', '#e8d6be', '#fff8e8'], 'out', 'long', .7, 3, form=.7, pad=.8)], x, y, 8, i)
    put(s.tile(), f'{OUT}/weeks/creek-{name}{n_}.png'); np.save(f'{TRY}/weeks-{name}{n_}.npy', s.raw().astype(np.float16))
def weeks_head():
    H = 300; s = Sheet(W, H, px=px, seed=9, night=night, light=SUN); join(s, np.load(f'{TRY}/weeks-{name}{n_}.npy').astype(np.float32), 0, 0); oy = H - WH
    lip = (lambda x: 150 + 16 * np.sin(x / 60. + .4) + 6 * np.sin(x / 23.) - 74 * ease(170, 380, x) + 26 * np.exp(-((x - CX) / 60) ** 2)) if phone else (lambda x: 172 + 15 * np.sin(x / 90. + .4) + 7 * np.sin(x / 31.) - 110 * ease(700, 1300, x) + 34 * np.exp(-((x - CX) / 110) ** 2))
    L = plan(s, lambda x, y: np.minimum(gully(x, y - oy), (y - lip(x)) * .9 + (drift(x / 16, y / 16) - .5) * 9)); yy, xx = np.mgrid[0:L.land.shape[0], 0:L.land.shape[1]].astype(np.float32) / 3 - 16; low = yy < 236 + (drift(xx / 26, yy / 6) - .5) * 30
    def sea(x, y): t = np.clip(y / 190 + (drift(x / 90 + 2, y / 8) - .5) * .42, 0, 1); c = ramp(['#fdf0d8', '#f6e3d2', '#dbe7ea', '#bdd6e4', '#a5c6dc'], t); return mix(c, sky(x, y - oy, 40 * (1 - ease(-20, 50, y - lip(x)))), ease(-26, 26, y - lip(x)))
    s.area(L.shape(low & (~L.land | (L.d < 3))), sea, lambda x, y: L.at(L.ang, x, y) * ease(-60, 10, y - lip(x)), 'long', 1.2, 20, vary=.018, wild=.03, sheen=.24, arch=.12, twist=-.3, shadow=.16, under=.92)
    m = L.land & low; s.shadow(L.shape(m), 4, 2.4, .42, (.35, .36, .6)); s.area(L.shape(m), lambda x, y: flat(x, y - oy), lambda x, y: 6 * np.cos(x / 31) + 5 * np.sin(2 * PI * (y - oy) / WH * 2 + x / 50), 'long', 1.15, 13, vary=.03, wild=.05, sheen=.34, arch=.18, shadow=.24, under=.9)
    tilebank(s, L, oy, low); s.area(L.shape(m & (L.d < 12 * (1 - ease(4, 30, yy - lip(xx))))), lambda x, y: ramp(['#5b4456', '#97746a', '#d9b48c', '#f3d9b0'], np.clip(.75 - .06 * L.far(x, y) + (drift(x / 9, y / 9) - .5) * .5, 0, 1)), lambda x, y: L.at(L.ang, x, y), 'long', 1., 8, vary=.04, wild=.12, sheen=.32, cover=1.9)
    glasswort(s, L, 160 if phone else 500, 3, lambda x, y: (y > lip(x) + 4) & (y < 225)); r = np.random.default_rng(6)
    tracks(s, [(388, 214), (330, 196), (262, 206), (196, 238), (160, 282)] if phone else [(1420, 236), (1180, 176), (960, 214), (760, 208), (620, 262)], 'boot', 1, '#1d1728', .82 if phone else .95)
    for x, y, t in (((236, 156, 30), (290, 150, 160), (334, 118, -18), (208, 182, 100)) if phone else ((820, 176, 30), (890, 156, 160), (1010, 130, -18), (1090, 148, 200), (1240, 104, 20), (1330, 128, 150), (300, 226, 40), (240, 214, 170))):
        if L.far(x, y) < 5: y += 18
        oystercatcher(s, x, y, t, 24, int(x)); d = math.radians(t + 180); tracks(s, [(x + math.cos(d) * 16, y + math.sin(d) * 16), (x + math.cos(d) * 30, y + math.sin(d) * 26 + 3), (x + math.cos(d) * 46, y + math.sin(d) * 30 + 10)], 'bird', 3, '#1b1527', .8)
    [cast(s, x, y, R, i) for i, (x, y, R) in enumerate(spots(L, 9 if phone else 34, 6, lambda x, y: float(L.far(x, y) > 14 and y < 240 and abs(x - CX) > CW + 20), 5, W, H, rad=(3.2, 4.8)))]
    if phone: s.shadow(ellipse(344, 60, 1, 1), 0, .1, .01)
    save(s, f'{OUT}/weeks/{name}{n_}.png')
if __name__ == '__main__':
    if what.startswith('strip'):
        for i in ([int(what[-1])] if what[-1].isdigit() else range(1, 7)): strip(i)
    else: {'worth-creek': worth_creek, 'worth-head': worth_head, 'weeks-creek': weeks_creek, 'weeks-head': weeks_head}[what]()
