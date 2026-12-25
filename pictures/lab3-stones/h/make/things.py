"""What lies, grows, stands and swims at Lake McDonald, each a function that may be called again for another view."""
from wood import *
LAKE = (48.5285, -113.9925)                       # the beach at Apgar
SUN = (133, 21)                                   # 16 October, 10.30: from the right
ROCKS = {'red': '#8e3a3a', 'plum': '#7a4a5e', 'green': '#4f8a78', 'sage': '#7fa08a', 'blue': '#4f6f8f', 'slate': '#36485f',
         'ochre': '#c08a4a', 'cream': '#d9cba9', 'rose': '#b8705c', 'teal': '#2f6a70'}

# ---------------------------------------------------------------- air and mountains
def sky(s, y1, top='#3f93ab', mid='#8fc6c4', low='#f6dcae'):
    def c(x, y):
        a = mix(rgb(top), rgb(mid), sm(-10, y1 * .62, y)); return mix(a, rgb(low), sm(y1 * .5, y1 * .98, y))
    s.block(box(0, 0, s.w, y1), c, rub=.7, grain=.7)

def islands(f, level, least, px, soft=1.2):
    """outlines of what lies over a level in a field, as a knife would follow them"""
    g = cv2.GaussianBlur(f.astype(np.float32), (0, 0), soft * px); out = []
    P = cv2.copyMakeBorder((g > level).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    for q in cv2.findContours(P, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(q) < least * px * px: continue
        q = q[:, 0].astype(np.float32) - 1; k = max(1, int(1.6 * px)); w = np.ones(2 * k + 1) / (2 * k + 1)
        q = np.stack([np.convolve(np.r_[q[-k:, i], q[:, i], q[:k, i]], w, 'valid') for i in (0, 1)], 1)[::max(1, int(.8 * px))]
        out.append(q / px)
    return out

def clouds(s, banks, seed=4, light='#fff3da', shade='#b9bccd', low='#ecc7ac'):
    """long morning clouds: (x, y, width, height); torn at their ends, heaped a little above, flat below"""
    F = np.full((s.H, s.W), -9., np.float32); n = s.noise((5, 15), seed, 4); f = s.noise((1.6, 5), seed + 9, 2)
    for x, y, w, h in banks:
        u, v = (s.X - x) / (w / 2), (s.Y - y - 1.5 * np.sin(s.X / 17 + x)) / h
        F = np.maximum(F, 1 - np.abs(u) ** 1.7 - np.where(v > 0, (v * 2.2) ** 2, np.abs(v) ** 1.15) + .62 * n + .16 * f)
    body = islands(F, .46, 5, s.px, .3)
    s.block(body, lambda x, y: mix(rgb(low), rgb(shade), sm(-.7, .9, s.noise((8, 40), seed + 5) + .8 * f)), rub=.6)
    up = cv2.warpAffine(F, np.float32([[1, 0, -3.4 * s.px], [0, 1, 3.4 * s.px]]), (s.W, s.H), borderValue=-9)   # how much cloud stands above and to the right
    lit = islands(np.where(F > .46, .9 * F - .62 * up + .16 * f, -9), .30, 3, s.px, .3)
    if lit: s.block(lit, light, rub=.5)
    for q in body: s.rim(q, .7, colour='#5f7fa3', op=.75, lost=.7)

def mountains(s, y, az=(21.5, 60.5), lift=1.75, snow=1950, seed=2):
    """the true ones from the beach, by the height model: snow, rock and wood in light and in shade, their edges cut"""
    p = panorama(*LAKE, az[0], az[1], eye=2.5, step=.03, near=250, far=60000)
    k = s.w / (az[1] - az[0]); rows = int(max(p.el) * k * lift * s.px); W = s.W
    mx = np.broadcast_to(((np.arange(W) + .5) / s.px / k / p.step).astype(np.float32), (s.H, W))
    el = (y - s.Y) / (k * lift); my = ((p.el[0] - el) / p.step).astype(np.float32)
    g = lambda a, m=cv2.INTER_LINEAR: cv2.remap(np.nan_to_num(a, nan=-1).astype(np.float32), mx.copy(), my, m, borderValue=-1)
    dist, hgt = g(p.dist, cv2.INTER_NEAREST), g(p.height, cv2.INTER_NEAREST); on = (dist > 0) & (s.Y < y)
    lt = p.light(*SUN); lt = cv2.GaussianBlur(np.nan_to_num(lt, nan=.4), (0, 0), 2.2); L = g(lt)
    sl = np.hypot(np.nan_to_num(p.gx), np.nan_to_num(p.gy)); S = g(cv2.GaussianBlur(sl, (0, 0), 2))
    n = s.noise((2.6, 1.8), seed, 3); n2 = s.noise((7, 12), seed + 1, 2)
    hz = sm(3000, 22000, dist)[..., None] if False else sm(3000, 24000, dist)
    # wood below, rock, snow above
    lit = sm(.36, .40, L + .05 * n)
    white = (hgt + 150 * n + 120 * n2 - 260 * np.clip(S - .75, 0, 1) - 120 * (L > .5)) > snow
    wood = (hgt + 130 * n2 + 90 * n) < 1750
    rock = mix(rgb('#5b78a6'), rgb('#d9b596'), lit); R2 = mix(rgb('#46648f'), rgb('#c49a80'), lit)
    C = np.where((s.noise((3, 2.2), seed + 3, 2) > .5)[..., None], R2, rock)
    C = np.where(white[..., None], mix(rgb('#a8c0df'), rgb('#fff3dc'), sm(.30, .34, L + .04 * n)), C)
    trees = mix(rgb('#27465f'), rgb('#436f74'), lit)
    gold = (s.noise((1.6, 1.1), seed + 7, 2) + .75 * n2 + .5 * sm(1500, 1050, hgt)) > 1.75
    trees = np.where(gold[..., None], mix(rgb('#8a7a4c'), rgb('#e0a83c'), lit), trees)
    C = np.where(wood[..., None], trees, C)
    C = mix(C, rgb('#a9c4d2'), .42 * hz * np.where(white, .25, 1.))
    mist = sm(y - 34, y - 2, s.Y) * sm(6000, 12000, dist); C = mix(C, rgb('#f3e2c4'), .75 * mist)
    s.put(cv2.GaussianBlur(on.astype(np.float32), (0, 0), .45 * s.px), s.rubbed(C, .5))
    # the key block: ridges against what is behind them, then the edges between light and shade
    for line, d in p.ridges(.5):
        q = p.place(line, 0, s.w, y, lift); 
        if len(q) < 4 or q[:, 1].mean() > y - 30: continue
        f = 1 - .55 * float(sm(4000, 24000, d)); s.ink(q[::3], 1.15 * f, .5 * f, 1.25 * f, colour=mix(rgb(INK), rgb('#5d7ea6'), .45 * float(sm(3000, 24000, d))), smooth=False)
    e = np.where(on & (hgt > 1150), L, .0); r = s.rnd(5)
    for lev, w in ((.38, .9), (.62, .55), (.22, .7)):
        for q in islands(e, lev, 1.5, s.px, .45):
            m = len(q); i = 0
            while i < m - 5:
                j = i + int(r.integers(5, 26)); a = q[i:j]
                if len(a) > 4:
                    c = a.mean(0); yy, xx = int(np.clip(c[1] * s.px, 0, s.H - 1)), int(np.clip(c[0] * s.px, 0, W - 1))
                    d = np.abs(a[-1] - a[0]); edge = (~on[max(0, yy - 2 * s.px):yy + 2 * s.px + 1, xx]).any()
                    if not edge and hgt[yy, xx] > 1600 and d[1] > .25 * d[0]:
                        s.ink(a[::2], w * r.uniform(.5, 1.), .15, colour=INK, op=.62 if dist[yy, xx] > 9000 else .8)
                i = j + int(r.integers(2, 14))
    # single trees on the nearer slopes, small and sharp, in rows that follow the ground
    for _ in range(int(1500)):
        x, yy = r.uniform(0, s.w), r.uniform(y - 75, y - 2); a, b = int(yy * s.px), int(x * s.px)
        if a < 0 or b >= W or not on[a, b] or not wood[a, b] or dist[a, b] > 16000 or mist[a, b] > .5: continue
        h = 5.5 * (1 - .62 * float(sm(1500, 14000, dist[a, b]))) * r.uniform(.7, 1.3); c = C[a, b]
        s.fill([(x, yy - h), (x + h * .2, yy), (x - h * .2, yy)], tone(c, -.2) if r.random() < .75 else tone('#d99a35', -.1 + .2 * r.random()))
    return on

# ---------------------------------------------------------------- what grows
def bough(x, y, L, side, drop, thick, r, teeth):
    """one bough of a fir from the trunk to its tip, fringed below"""
    t = np.linspace(0, 1, teeth * 2 + 1); top = np.stack([x + side * L * t, y + drop * L * t ** 1.4 - thick * .35 * np.sin(np.pi * t)], 1)
    low = np.stack([x + side * L * t[::-1], y + drop * L * t[::-1] ** 1.4 + thick * (np.sin(np.pi * np.clip(t[::-1] * .92 + .08, 0, 1)) ** .7) * np.where(np.arange(len(t)) % 2, 1.15, .45) * r.uniform(.75, 1.25, len(t))], 1)
    return np.concatenate([top, low[1:-1]]).astype(np.float32)

def fir(s, x, y, h, cols=('#1c3044', '#2c5257', '#4d7c66'), seed=None, wide=.2, drop=.34, line=1., bare=.06):
    """fir, spruce or cedar (wide=.26, drop=.62)"""
    r = s.rnd(seed); n = max(6, int(4 + h / 6.5)); s.ink([(x, y), (x + r.uniform(-1, 1), y - h * .5), (x, y - h)], h * .028, .4, smooth=False)
    B = []
    for i in range(n):
        t = i / (n - 1); yy = y - h * bare - (h * (.97 - bare)) * t; L = h * wide * (1.04 - t) ** .82
        for side in (-1, 1): B.append((yy + r.uniform(-1, 1) * h * .012, side, L * r.uniform(.68, 1.18), t))
        B.append((yy, 0, L * .55, t))
    for yy, side, L, t in B:
        if L < .6: continue
        th = h * .055 * (1.05 - .55 * t)
        if side: q = bough(x, yy, L, side, drop * r.uniform(.75, 1.25), th, r, max(3, int(L / 2.6))); c = cols[0] if side < 0 else cols[1]
        else: q = np.concatenate([bough(x, yy - th * .3, L, 1, drop, th * 1.1, r, max(3, int(L / 2.6))), bough(x, yy - th * .3, L, -1, drop, th * 1.1, r, max(3, int(L / 2.6)))[::-1]]); c = mix(rgb(cols[0]), rgb(cols[1]), .5)
        s.fill(q, tone(c, r.uniform(-.06, .05)))
        if side > 0 and h > 34:                                       # the sun lies on the upper side of the right boughs
            m = len(q) // 2; a = q[:m + 1]; s.fill(np.concatenate([a, (a + np.float32([-.6, th * .55]))[::-1]]), cols[2], .9)
        if h > 44: s.ink(q[len(q) // 2 + 1:][::1], .55 * line, .2, .75 * line, smooth=False, op=.8)
    s.fill([(x - .5, y - h * .95), (x, y - h * 1.03), (x + .5, y - h * .95)], cols[1])

def larch(s, x, y, h, cols=('#a2601f', '#e39c25', '#fbcf55'), seed=None, line=1.):
    """a western larch in October: a bare foot, boughs that sag and turn up again at the tip, combed needles, gaps between"""
    r = s.rnd(seed); lean = r.uniform(-.015, .015) * h; bx = lambda t: x + lean * t
    s.ink([(x, y + 1), (bx(.5), y - h * .5), (bx(1), y - h * 1.02)], h * .034 + .7, .5, colour=INK, smooth=False)
    s.ink([(x + h * .004, y), (bx(.5) + h * .003, y - h * .5), (bx(.8), y - h * .8)], h * .017, .2, colour='#a8694c', smooth=False)
    n = max(7, int(4 + h / 9.)); B = []
    for i in range(n):
        t = .14 + .85 * (i / (n - 1)) ** .95; L0 = h * .25 * (1.04 - t) ** .8 * min(1, .55 + t * 2.2)
        for side in (-1, 1): B.append((t + r.uniform(-.022, .022), side, L0 * r.uniform(.5, 1.3)))
        if i % 2: B.append((t + .015, r.choice([-1, 1]) * .45, L0 * .8))
    for t, side, L in B:
        if L < 1.2: L = 1.2
        yy = y - h * t; k = max(4, int(L / 1.15)); u = np.linspace(0, 1, k); up = r.uniform(.10, .30); sag = r.uniform(.12, .26)
        mx = bx(t) + side * L * u; my = yy + L * (sag * np.sin(np.pi * np.minimum(1, u * 1.15)) - up * u ** 2.2)
        th = (h * .0145 + .5) * (1.15 - .75 * u)
        def comb(a, b, dy, seed_):
            hi = np.stack([mx + r.uniform(-.3, .3, k), my + dy - th * a * np.where(np.arange(k) % 2, 1.35, .35)], 1); lo = np.stack([mx - side * th * .5, my + dy + th * b * np.where(np.arange(k) % 2, .3, 1.5) * r.uniform(.7, 1.3, k)], 1)
            return np.concatenate([[(bx(t), yy)], hi, [(mx[-1] + side * L * .05, my[-1] + dy - th[-1])], lo[::-1]]).astype(np.float32)
        s.fill(comb(.7, 1.9, th[0] * .35, 0), cols[0]); s.fill(comb(1., 1.0, 0, 1), cols[1] if side > 0 or r.random() < .45 else mix(rgb(cols[0]), rgb(cols[1]), .5))
        if side > 0 or r.random() < .35: s.fill(comb(1.05, -.05, -th[0] * .12, 2), cols[2])
        if h > 55: s.ink(np.stack([mx, my + th * 1.5], 1)[:max(3, k * 2 // 3)], .6 * line, .15, .45 * line, colour='#4a2a26', op=.75, smooth=False)

def broadleaf(s, x, y, h, cols=('#a06c1e', '#dba02a', '#f8d35a'), seed=1, trunk='#f3ead8', stems=2, line=1.):
    """a birch or cottonwood in autumn: pale stems, a crown torn into leafy heaps, the light in patches on its right"""
    r = s.rnd(seed); w = h * .72; W, Hh = int(w * s.px * 1.5), int(h * 1.15 * s.px); X, Y = np.meshgrid(np.arange(W) / s.px - w * .75, np.arange(Hh) / s.px - h * 1.08)
    nz = lambda k, sd: noise(Hh, W, max(1.01, k * s.px), seed * 31 + sd, 2); g = -9 * np.ones((Hh, W), np.float32); G = []
    for i in range(int(6 + h / 14)):
        t = r.uniform(.34, .95); a = h * r.uniform(.11, .19); cx, cy = r.uniform(-1, 1) * w * .36 * math.sin(math.pi * min(1, 1.12 - t * .85)), -h * t; G.append((cx, cy, a))
        g = np.maximum(g, 1 - np.hypot((X - cx) / a, (Y - cy) / (a * .78)))
    f = g + .34 * nz(1.1, 1) + .16 * nz(3.4, 2) + .10; at = lambda Q: [q + np.float32([x - w * .75, y - h * 1.08]) for q in Q]
    crown = at(islands(f, .16, 1.2, s.px, .25))
    for i in range(stems):
        dx = (i - (stems - 1) / 2) * h * .17 + r.uniform(-1, 1); p = [(x + dx * .35, y + 1), (x + dx * .6 + r.uniform(-1, 1), y - h * .42), (x + dx, y - h * r.uniform(.74, .86))]; s.ink(p, h * .03 + 1., .8, colour=INK)
        s.ink(p, h * .03 + .2, .4, colour=trunk)
        for u in r.uniform(.04, .45, int(h / 8)): s.ink([(x + dx * (.35 + .55 * u) - h * .014, y - h * u), (x + dx * (.35 + .55 * u) + h * .004, y - h * u + .5)], .8, .2, smooth=False)
    if not crown: return
    s.fill(crown, cols[0])
    a = np.max([1 - np.hypot((X - cx - .28 * q) / q, (Y - cy + .25 * q) / (q * .72)) for cx, cy, q in G], 0); f2 = np.where(f > .16, a + .5 * nz(.9, 5) + .22 * nz(3., 6) + .3 * X / w, -9)
    for lev, c in ((.05, cols[1]), (.52, cols[2])):
        Q = at(islands(f2, lev, .8, s.px, .22))
        if Q: s.fill(Q, c)
    for q in crown: s.rim(q, .75 * line, lost=.6, op=.85)
    for cx, cy, q in G:                                              # the shaded foot of each heap
        t = np.linspace(.15, .8, 9) * np.pi; s.ink(np.stack([x + cx + q * .8 * np.cos(t) + r.uniform(-.7, .7, 9), y + cy + q * .55 * np.sin(t) + r.uniform(-.7, .7, 9)], 1), .2, .2, .8 * line, colour='#5a4320', op=.7, smooth=False)

# ---------------------------------------------------------------- water
def mirror(s, y0, y1, calm=1., tint='#2f7d92', seed=9):
    """what stands above y0 is given back, squeezed and slit by a breath of wind; far slits fine, near ones broad"""
    a = s.get(); D = np.maximum(s.Y - y0, 0); v = 34 * np.log1p(D / 9); u = s.X / (9 + D * .085)
    T = noise(700, 900, (3.4, 5.), seed, 2); N = cv2.remap(T, (u * 9 % 899).astype(np.float32), (v * 3.6 % 699).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    N2 = cv2.remap(T, ((u * 3 + 300) % 899).astype(np.float32), ((v * 2.2 + 90) % 699).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    amp = (.4 + D * .042) / calm; src = y0 - .4 - D * .97 + amp * ((np.floor(N * 2.2) + sm(.2, .8, (N * 2.2) % 1)) / 2.2 * .8 + N2 * .7)
    src = np.minimum(src, y0 - .3); R = cv2.remap(a, (s.X * s.px - .5 + 0 * D).astype(np.float32), (src * s.px - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    q = np.array(to_lab(np.clip(R, 0, 1)), np.float32); t = to_lab(rgb(tint)); q[..., 0] = q[..., 0] * .84 + .035; q[..., 1:] = q[..., 1:] * .86 + .14 * t[1:]
    R = np.clip(from_lab(q), 0, 1).astype(np.float32); R = mix(R, rgb('#1f6f86'), .30 * sm(20, 330, D))
    k = int(.9 * s.px) * 2 + 1; R = cv2.medianBlur(np.uint8(R * 255), k).astype(np.float32) / 255 if k > 1 else R
    m = ((s.Y >= y0) & (s.Y < y1)).astype(np.float32); s.put(m, s.rubbed(R, .55)); return R, N

def lenses(s, y0, y1, n=260, seed=3, x=(0, 390), avoid=None):
    """single slits in the water: each takes its colour from a little above or below"""
    a = s.get(); r = s.rnd(seed)
    for _ in range(n):
        d = r.random() ** 1.5 * (y1 - y0); yy, xx = y0 + d + 2, r.uniform(*x); L = (5 + d * .13) * r.uniform(.4, 1.5); w = (.5 + d * .008) * r.uniform(.6, 1.3)
        if avoid and avoid(xx, yy): continue
        k = r.choice([-1, 1]) * r.uniform(2, 5) * (1 + d * .02); i, j = int(np.clip((yy + k) * s.px, y0 * s.px + 2, s.H - 1)), int(np.clip(xx * s.px, 0, s.W - 1)); c = a[i, j]
        s.ink([(xx - L / 2, yy), (xx - L * .1, yy + r.uniform(-.3, .3)), (xx + L / 2, yy + r.uniform(-.2, .2))], .15, .15, w * 1.7, colour=c, op=.9)

def ring(s, x, y, r0, n=3, flat=.26, light='#f4f3e4', dark='#17405a', seed=None, op=1.):
    r = s.rnd(seed)
    for k in range(n):
        R = r0 * (1 - .36 * k); w = (.75 + r0 * .04) * (1 - .15 * k); t0 = r.uniform(0, 6.28)
        for a, b, c, ww in ((.02, .47, light, w), (.52, .98, light, w * 1.25), (.04, .95, dark, w * .7)):
            t = np.linspace(a * 6.283, b * 6.283, 40) + (t0 * 0 + .15 * k); q = np.stack([x + R * np.cos(t), y + R * flat * np.sin(t) + (w * .75 if c == dark else 0)], 1)
            s.ink(q, .15, .15, ww, colour=c, op=op * (.9 if c == light else .55), smooth=False)

# ---------------------------------------------------------------- stones
def pebbles(s, inside, size, flat, wet, n=9000, seed=1, keep=(), dark='#22303f', y=(440, 860), leaf=True):
    """a packed beach, large ones first; every one with its own rock; wet(x, y) 0..1: wet ones show their colour"""
    r = s.rnd(seed); k = 2; occ = np.zeros((int(s.h * k) + 80, int(s.w * k) + 80), np.uint8); P = []
    for X, Y, a, b in keep: cv2.ellipse(occ, (int(X * k) + 40, int(Y * k) + 40), (int(a * k), int(b * k)), 0, 0, 360, 1, -1)
    names = list(ROCKS); prob = np.float32([.17, .07, .15, .12, .12, .1, .06, .1, .07, .04]); prob /= prob.sum()
    for i in range(n):
        g = (n - i) / n; X, Y = r.uniform(-8, s.w + 8), r.uniform(*y)
        if not inside(X, Y): continue
        a = size(Y) * (.30 + 1.35 * g ** 4.2 * r.uniform(.5, 1.2)); b = a * flat(Y) * r.uniform(.72, 1.1)
        u, v = int(X * k) + 40, int(Y * k) + 40
        if not (0 <= v < occ.shape[0] and 0 <= u < occ.shape[1]) or occ[v, u]: continue
        e = occ[max(0, v - int(b * k * .5)):v + int(b * k * .5) + 1, max(0, u - int(a * k * .62)):u + int(a * k * .62) + 1]
        if e.any(): continue
        cv2.ellipse(occ, (u, v), (max(1, int(a * k * .86)), max(1, int(b * k * .82))), 0, 0, 360, 1, -1); P.append((X, Y, a, b, names[r.choice(len(names), p=prob)]))
    for X, Y, a, b, kind in sorted(P, key=lambda p: p[1]): pebble(s, X, Y, a, b, kind, wet(X, Y), r)
    return P

def pebble(s, x, y, a, b, kind, wet, r):
    c = tone(ROCKS[kind], r.uniform(-.14, .14)); c = c if wet > .5 else mix(tone(c, r.uniform(.04, .28)), rgb(r.choice(['#bcae99', '#a9aaa4', '#cbbb9f', '#9d9a95', '#d8ccb4'])), r.uniform(.45, .75))
    q = lump(x, y, a, b, r, r.uniform(.12, .26), 12 if a < 5 else 26, r.uniform(-.35, .35), r.uniform(1.8, 3.2))
    if a > 4 and r.random() < .3: q = cv2.approxPolyDP(q[:, None], a * .11, True)[:, 0]; q = curve(np.repeat(q, 2, 0) + np.tile(np.float32([[.0, 0], [.01, .01]]), (len(q), 1)) * a, 2, True) if len(q) > 4 else q
    if a > 2.5: s.fill(q + np.float32([-a * .16, b * .2]), '#1a2636', .5)
    s.fill(q, c)
    if a > 2.2:
        s.clip(q); L = np.float32([a * .22, -b * .3])
        s.fill(lump(x + L[0], y + L[1], a * .82, b * .72, r, .2, 14), tone(c, .15 if wet > .5 else .09))
        if a > 5:
            t = r.random(); an = r.uniform(-.5, .5)
            f = lambda k, w=1.25: [(x + math.cos(an) * u * a * w - math.sin(an) * k * b, y + math.sin(an) * u * a * w + math.cos(an) * k * b + b * .08 * math.sin(u * 3 + k * 5)) for u in (-1, -.4, .2, 1)]
            if t < .22:
                for k in np.arange(-.8, .9, r.uniform(.26, .5)): s.ink(f(k), a * .05, a * .05, a * r.uniform(.04, .13), colour=tone(c, -.22), op=.8)
            elif t < .34: s.ink(f(r.uniform(-.4, .4)), a * .08, a * .03, a * .13, colour='#efe5cf')
            elif t < .55:
                for _ in range(int(5 + a * .8)): u = r.uniform(-.8, .8, 2); d = a * r.uniform(.02, .06); s.fill(lump(x + u[0] * a, y + u[1] * b, d, d * .8, r, .3, 7), tone(c, r.choice([-.35, .4])))
            elif t < .62: s.ink(f(0), .5, .3, .8, op=.7)
        if wet <= .5 and a > 5:               # dry: dull, dusty, pitted
            for _ in range(int(a * 1.6)): u = r.uniform(-.9, .9, 2); s.ink([(x + u[0] * a, y + u[1] * b), (x + u[0] * a + r.uniform(.4, 1.6), y + u[1] * b + .2)], r.uniform(.4, 1.), .2, colour=tone(c, r.choice([-.28, -.2, .25])), op=.55, smooth=False)
        if wet > .5 and a > 4: s.ink([(x + a * .1, y - b * .62), (x + a * .42, y - b * .56), (x + a * .66, y - b * .3)], .1, .1, max(.6, a * .07), colour='#f6f1e0', op=.75)
        s.free()
    s.rim(q, float(np.clip(a * (.115 if wet > .5 else .09), .3, 1.5)), lost=.45, op=1. if wet > .5 else .78)

def skipper(s, x, y, a, b, kind, turn=0., wet=.6, seed=1, thick=None, shadow=True, lift=0):
    """a flat stone to throw, seen a little from above: a worn upper face, a rounded rim below it, a line up to which it is wet"""
    r = np.random.default_rng([77, seed]); th = b * .34 if thick is None else thick; n = 90
    top = lump(x, y, a, b, r, .085, n, turn, 2.25); low = top + np.float32([0, th]); hull = cv2.convexHull(np.concatenate([top, low]))[:, 0]
    hull = curve(hull[::3], 3, True); c = rgb(ROCKS[kind]); dry = mix(tone(c, .34), rgb('#dccfba'), .4)
    if shadow:
        s.fill(hull + np.float32([-a * .13, th * .75]), '#141f30', .55); s.fill(hull + np.float32([-a * .05, th * .4]), '#141f30', .6)
    s.fill(hull, tone(c, -.30)); s.clip(hull)
    for k in range(5): s.ink([(x - a * 1.1, y + b * (.2 + .2 * k)), (x - a * .3, y + b * (.72 + .13 * k) + th * .3), (x + a * .5, y + b * (.68 + .13 * k) + th * .3), (x + a * 1.1, y + b * (.1 + .2 * k))], .6, .4, 1.1, colour=tone(c, -.55), op=.7)
    s.ink([(x + a * .15, y + b * .98 + th * .45), (x + a * .55, y + b * .8 + th * .45), (x + a * .9, y + b * .42 + th * .45)], .2, .2, 1.8, colour=tone(c, .3), op=.8)
    s.free()
    e = np.float32([math.cos(turn), math.sin(turn)]); f = np.float32([-e[1], e[0]]); at = lambda u, v: np.float32([x, y]) + e * u * a + f * v * b
    def marks(c, k):
        """what makes this rock this rock; k: how strong"""
        if kind == 'red':                      # argillite with the ripples of a shore 1.4 thousand million years old
            for i, v in enumerate(np.arange(-1.15, 1.2, .27)):
                w = r2.uniform(-.05, .05, 6); L = [at(u, v + .13 * math.sin(u * 3.1 + i * .5) + .2 * u + w[j]) for j, u in enumerate(np.linspace(-1.1, 1.1, 6))]
                s.ink(L, 1.4, 1.4, 3.6, colour=tone(c, -.26), op=.85 * k); s.ink([p + np.float32([1., -2.7]) for p in L], .4, .4, 2.0, colour=tone(c, .30), op=.85 * k)
            for u, v, d in ((-.55, -.3, .1), (-.4, .12, .05), (.62, .38, .075), (.1, -.62, .045)):
                q = lump(*at(u, v), a * d, a * d * .62, r2, .2, 16); s.fill(q, '#b9c9a6', k); s.rim(q, .6, op=.5)
        elif kind == 'green':                  # argillite in thin beds, cut slantwise by the water; a crack, a rusty stain
            for i, v in enumerate((-.86, -.66, -.42, -.3, -.02, .22, .34, .62, .84)):
                wd = (1.2, 3.2, 1., 2.4, 5., 1.2, 2.6, 1.4, 3.)[i]; L = [at(u, v + .1 * u * u - .06 * math.sin(2.2 * u + i)) for u in np.linspace(-1.15, 1.15, 7)]
                s.ink(L, wd * .6, wd * .5, wd, colour=tone(c, (-.3, .28, -.42, -.2, .36, -.34, -.22, .3, -.3)[i]), op=.85 * k)
            s.fill(lump(*at(.55, -.25), a * .17, b * .2, r2, .3, 22), '#b9813f', .7 * k); s.fill(lump(*at(.58, -.3), a * .09, b * .1, r2, .3, 16), '#d9a55a', .8 * k)
            s.ink([at(-.35, -1), at(-.28, -.4), at(-.36, .1), at(-.2, .55)], 1.3, .2, .9, op=.8 * k)
        else:                                  # blue limestone, broken once and healed with calcite
            for L, w in (([(-1.1, .42), (-.5, .2), (.05, .06), (.5, -.32), (1.1, -.62)], 5.2), ([(-.34, .12), (-.2, -.42), (-.22, -1.1)], 2.6), ([(.12, .03), (.3, .5), (.26, 1.1)], 3.), ([(.52, -.34), (.72, .1), (1.1, .3)], 1.5), ([(-.8, -.5), (-.5, -.3), (-.22, -.36)], 1.2)):
                P = [at(*p) for p in L]; s.ink(P, w * .7, w * .35, w, colour='#f2ead6', op=.95 * k); s.ink([p + np.float32([-.4, w * .42]) for p in P], .35, .2, .8, op=.55 * k)
            for _ in range(26): u, v = r2.uniform(-.9, .9, 2); d = r2.uniform(.5, 1.2); s.fill(lump(*at(u, v), d, d * .7, r2, .3, 7), tone(c, r2.choice([-.45, .3])), .7 * k)
    def face(c, k):
        nonlocal r2
        r2 = np.random.default_rng([5, seed]); s.fill(top, c)
        s.shade(top, tone(c, .20), tone(c, -.12), (x + a * .8, y - b), (x - a * .8, y + b)); marks(c, k)
        for _ in range(int(a * 1.3)):          # pits and grains
            u, v = r2.uniform(-.95, .95, 2); s.ink([at(u, v), at(u + r2.uniform(.01, .04), v + .01)], .7, .2, colour=tone(c, r2.choice([-.45, -.45, .4])), op=.6, smooth=False)
    r2 = None; s.clip(top); face(dry, .55)
    if wet > 0:
        v = 1 - 2 * wet; line = [at(u, v + .16 * math.sin(u * 2.4 + seed) + .05 * math.sin(u * 7) - .18 * u) for u in np.linspace(-1.3, 1.3, 14)]
        W = np.concatenate([curve(line, 4), [at(1.4, 2.2), at(-1.4, 2.2)]]); s.clip(W); face(c, 1.)
        s.free(); s.ink(line, .5, .5, .9, colour=tone(c, -.5), op=.7)
    s.free()
    if wet > .3:                               # the sky in the wet part, along the lit shoulder
        for a0, a1, rad, w in ((-62, -18, .86, 1.9), (-6, 16, .90, 1.5), (-52, -34, .74, .9)):
            v = np.radians(np.linspace(a0, a1, 12)); L = np.float32([at(rad * math.cos(z), rad * math.sin(z)) for z in v]); lim = 1 - 2 * wet + .1
            L = np.float32([p for p, z in zip(L, v) if rad * math.sin(z) > lim])
            if len(L) > 3: s.ink(L, .15, .15, w, colour='#fdf6e4', op=.85, smooth=False)
    s.rim(top, .8, lost=.7, op=.55); s.rim(hull, 2.1, lost=.4)

# ---------------------------------------------------------------- built things
def solid(ox, oy, k, yaw, e=24):
    """looks from e degrees above: (length, breadth, height) in metres of a thing turned by yaw -> points"""
    c, q, se, ce = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.sin(math.radians(e)), math.cos(math.radians(e))
    return lambda u, v, z=0.: np.float32([ox + k * (u * c - v * q), oy - k * ((u * q + v * c) * se + z * ce)])

def canoe(s, ox, oy, k=37., yaw=14, hull='#2f6b58', seed=4, under=None):
    """a wood and canvas canoe, 4.9 m, painted outside, ribs and planking inside; under: only its shadow, moved by so much"""
    P = solid(ox, oy, k, yaw); t = np.linspace(-1, 1, 61); H = 2.45
    beam = lambda u: .45 * np.maximum(0, 1 - np.abs(u) ** 2.3) ** .8; sheer = lambda u: .27 + .24 * np.abs(u) ** 5
    if under is not None:
        q = np.concatenate([[P(u * H * .97, beam(u) * .95) for u in t], [P(u * H * .97, -beam(u) * .95) for u in t[::-1]]]) + np.float32(under); return q
    near = np.float32([P(u * H, -beam(u), sheer(u)) for u in t]); far = np.float32([P(u * H, beam(u), sheer(u)) for u in t])
    wl = np.float32([P(u * H * .955, -beam(u) * .92, 0) for u in t]); inn = lambda u, a, z: P(u * H * .985, a * beam(u) * .93, z)
    inside = np.concatenate([near, far[::-1]]); s.fill(inside, '#a8693a'); s.clip(inside)
    floor = np.concatenate([[inn(u, .55, .06) for u in t], [inn(u, -.75, .03) for u in t[::-1]]]); s.fill(floor, '#d19a58')
    s.fill(np.concatenate([[inn(u, 1, sheer(u)) for u in t], [inn(u, .8, .16) for u in t[::-1]]]), '#8a4f30')
    for a, c in ((.95, .2), (.72, .1), (.4, .04), (.05, .02), (-.35, .03)): s.ink([inn(u, a, c) for u in t[2:-2:4]], .4, .4, .7, colour='#5b3426', op=.75)
    for u in np.linspace(-.9, .9, 27):
        q = [inn(u, 1, sheer(u) - .02), inn(u, .86, .13), inn(u, .5, .045), inn(u, 0, .02), inn(u, -.6, .04), inn(u, -.95, .2)]; s.ink([p + np.float32([-.7, .5]) for p in q], 1.4, 1.4, 1.6, colour='#6d3e29', op=.8); s.ink(q, 1.2, 1.2, 1.5, colour='#edbf78')
    # the light falls from the right over the near rim: the near half lies in shade
    s.fill(np.concatenate([near, [inn(u, -.15 + .15 * u, .03) for u in t[::-1]]]), '#3a2438', .42); s.free()
    for u, w in ((-.62, .13), (.5, .15)):       # cane seats
        q = [P(u * H - w, beam(u) * .92, .2), P(u * H + w, beam(u) * .92, .2), P(u * H + w, -beam(u) * .92, .2), P(u * H - w, -beam(u) * .92, .2)]; s.fill(q, '#e8c583'); s.rim(q, .9)
        for j in np.linspace(.2, .8, 4): s.ink([q[0] * (1 - j) + q[1] * j, q[3] * (1 - j) + q[2] * j], .4, .4, .4, colour='#7a5234', smooth=False)
    for u in (-.05,): q = [P(u * H, beam(u), sheer(u)), P(u * H, -beam(u), sheer(u))]; s.ink(q, 3.4, 3.4, 2.4, smooth=False); s.ink(q, 2.2, 2.2, 1.5, colour='#d9a35e', smooth=False)
    side = np.concatenate([near, wl[::-1]]); s.fill(side, hull); s.clip(side)
    s.fill(np.concatenate([near + np.float32([0, k * .17]), wl[::-1] + np.float32([0, 4])]), tone(hull, -.3)); s.ink(near + np.float32([0, k * .075]), .8, .8, 1.5, colour='#ecdcb4', smooth=False); s.free(); s.rim(side, 1.3)
    s.ink(far, 1.6, 1.6, 2.2, smooth=False); s.ink(far, .8, .8, 1.2, colour='#d9a35e', smooth=False); s.ink(near, 2.6, 2.6, 3.4, smooth=False, wob=.05); s.ink(near + np.float32([0, -.3]), 1.3, 1.3, 2.1, colour='#edbf78', smooth=False, wob=.05)
    for e in (0, -1): s.fill(lump(*(near[e] + np.float32([2.4 if e == 0 else -2.4, 1.])), 3.4, 2., s.rnd(3), .1, 14), '#d9a35e')
    # a paddle, left leaning over the thwart
    a, b = P(-.42 * H, .12, .1), P(.36 * H, -.5, .42); s.ink([a, b], 3.2, 3., 3., smooth=False, wob=.03); s.ink([a, b], 1.9, 1.7, 1.8, colour='#f0cf8e', smooth=False, wob=.03)
    d = (a - b) / np.linalg.norm(a - b); f = np.float32([-d[1], d[0]]); q = curve([a - d * 2 + f, a + d * 7 + f * 4, a + d * 21 + f * 4.4, a + d * 27, a + d * 21 - f * 4.4, a + d * 7 - f * 4, a - d * 2 - f], 5, True); s.fill(q, '#c23f2b'); s.rim(q, 1.); s.ink([a, a + d * 20], 1., .3, colour='#7d2620', smooth=False)
    return near, wl

def boathouse(s, x, y, w, seed=3):
    """a log boathouse of the old kind on the lake, its gate to the water, on a crib of stones, a jetty beside it"""
    h = w * .52; r = s.rnd(seed); wall, dark = '#9a5636', '#5b3029'
    side = [(x + w * .62, y), (x + w * .62, y - h), (x + w * 1.16, y - h * .96), (x + w * 1.16, y - 1)]; s.fill(side, '#c98650')
    for i in range(7): yy = y - h * (i + .5) / 7; s.ink([(x + w * .62, yy), (x + w * 1.16, yy * .0 + y - 1 - (h * .96 - 1) * (i + .5) / 7)], .5, .5, .7, colour='#6b382a', smooth=False)
    s.rim(side, .9); g = [(x, y), (x, y - h), (x + w * .31, y - h * 1.72), (x + w * .62, y - h), (x + w * .62, y)]; s.fill(g, wall)
    for i in range(12): yy = y - h * 1.6 * (i + .5) / 12; k = max(0, (h * 1.6 * (i + .5) / 12 - h) / (h * .72)); s.ink([(x + w * .31 * k + .5, yy), (x + w * .62 - w * .31 * k - .5, yy)], .5, .5, .7, colour=dark, smooth=False)
    gate = [(x + w * .12, y + .5), (x + w * .12, y - h * .66), (x + w * .5, y - h * .66), (x + w * .5, y + .5)]; s.fill(gate, '#1a2233'); s.rim(gate, 1.); s.fill([(x + w * .15, y), (x + w * .15, y - h * .2), (x + w * .3, y - h * .24), (x + w * .31, y)], '#c23f2b')
    q = [(x + w * .24, y - h * 1.02), (x + w * .24, y - h * 1.28), (x + w * .38, y - h * 1.28), (x + w * .38, y - h * 1.02)]; s.fill(q, '#f3d999'); s.rim(q, .8); s.ink([(x + w * .31, y - h * 1.02), (x + w * .31, y - h * 1.28)], .6, .6, smooth=False)
    s.rim(g, 1.); roof = [(x + w * .31, y - h * 1.82), (x + w * .9, y - h * 1.72), (x + w * 1.24, y - h * .86), (x + w * .69, y - h * .9)]; s.fill(roof, '#6f8a62')
    for i in range(1, 6): j = i / 6; s.ink([(x + w * (.31 + .38 * j), y - h * (1.82 - .92 * j)), (x + w * (.9 + .34 * j), y - h * (1.72 - .86 * j))], .4, .4, .8, colour='#33503f', smooth=False)
    s.rim(roof, 1.1); s.ink([(x - w * .07, y - h * .84), (x + w * .31, y - h * 1.82), (x + w * .69, y - h * .9)], 2., 2., 2.4, smooth=False); s.ink([(x - w * .06, y - h * .88), (x + w * .31, y - h * 1.82), (x + w * .68, y - h * .93)], .8, .8, 1., colour='#d9b98a', smooth=False)
    x0, x1 = x + w * 1.12, x + w * 1.95; s.fill([(x0, y - 4.2), (x1, y - 3.2), (x1, y - 1.3), (x0, y - 1.6)], '#d8b98c'); s.ink([(x0, y - 1.4), (x1, y - 1.1)], 1., 1., smooth=False); s.ink([(x0, y - 4.2), (x1, y - 3.2)], .5, .5, smooth=False)
    for i in range(4): u = x0 + (x1 - x0) * (.25 + .25 * i); s.ink([(u, y - 6.5 + i * .4), (u, y + 1.5)], 1.7, 1.7, colour='#4a2d2a', smooth=False)

# ---------------------------------------------------------------- the bird
def after(s, photo, x, y, w, k=11, line=.8, least=1.2, flip=False, seed=2, ramps=None):
    """a cut-out photograph cut again in wood: few flat colours, crumbs away, a line where two tones meet hard"""
    im = cutout(photo); im = im[:, ::-1] if flip else im; q = w * s.px / im.shape[1]; hh = int(im.shape[0] * q); W = int(w * s.px)
    im = cv2.resize(im, (W, hh), interpolation=cv2.INTER_AREA); m = im[..., 3]; rgb_ = np.where(m[..., None] > .02, im[..., :3], .5).astype(np.float32)
    f = np.uint8(np.clip(rgb_, 0, 1) * 255); d = cv2.bilateralFilter(f, 0, 26, max(1, .7 * s.px)); d = cv2.bilateralFilter(d, 0, 20, max(1, .7 * s.px))
    L = np.array(to_lab(d.astype(np.float32) / 255), np.float32); on = m > .5
    v = L[on] * np.float32([1.3, 1.6, 1.6]); cv2.setRNGSeed(seed); _, lab, cen = cv2.kmeans(v, k, None, (3, 40, 1e-4), 2, cv2.KMEANS_PP_CENTERS); cen = cen / np.float32([1.3, 1.6, 1.6])
    A = np.zeros((hh, W), np.uint8); A[on] = lab[:, 0] + 1; A = cv2.medianBlur(A, 3 if s.px < 3 else 5)
    cen[:, 0] = np.clip((cen[:, 0] - .55) * 1.05 + .55, .08, .95); cen[:, 1:] *= 1.25; pal = np.concatenate([[[0, 0, 0]], np.clip(from_lab(cen), 0, 1)]).astype(np.float32)
    C = pal[A]; Lp = np.r_[0, cen[:, 0]].astype(np.float32)[A]; e = np.zeros_like(Lp); e[:, 1:] = np.maximum(e[:, 1:], abs(Lp[:, 1:] - Lp[:, :-1])); e[1:] = np.maximum(e[1:], abs(Lp[1:] - Lp[:-1])); e[~on] = 0
    e = cv2.GaussianBlur((e > .10).astype(np.float32), (0, 0), .33 * s.px) * line; C = mix(C, rgb(INK), np.clip(e * 1.1, 0, .8))
    full = np.zeros((s.H, s.W), np.float32); FC = np.zeros((s.H, s.W, 3), np.float32); X0, Y0 = int(x * s.px), int(y * s.px)
    a, b = max(0, -X0), min(W, s.W - X0); c, d2 = max(0, -Y0), min(hh, s.H - Y0); full[Y0 + c:Y0 + d2, X0 + a:X0 + b] = m[c:d2, a:b]; FC[Y0 + c:Y0 + d2, X0 + a:X0 + b] = C[c:d2, a:b]
    s.put((cv2.GaussianBlur(full, (0, 0), .4 * s.px) > .5).astype(np.float32) if False else sm(.3, .7, full), FC)
    o = islands(full, .5, 6, s.px, .3)
    for q in o: s.rim(q, 1., lost=.4)
    return hh / s.px, o

def fallen(s, x, y, a, turn, r, water=False, c=None):
    """a cottonwood leaf in October: a long heart, its rib pale, its stalk still on"""
    c = c or r.choice(['#f0c040', '#e6a92e', '#d98f2c', '#f5d568']); k = .55; u = np.float32([(0, 0), (.16, -.30), (.42, -.36), (.72, -.20), (1, 0), (.72, .20), (.42, .36), (.16, .30)]) * a
    c0, s0 = math.cos(turn), math.sin(turn); R = lambda q: np.float32([(x + p[0] * c0 - p[1] * s0, y + (p[0] * s0 + p[1] * c0) * k) for p in q]); q = curve(R(u), 4, True)
    s.fill(q + np.float32([-1.4, 1.8]), '#14202e', .45); s.fill(q, c); s.clip(q); s.fill(R([(0, 0), (1.1 * a, 0), (.6 * a, .6 * a), (0, .5 * a)]), tone(c, -.14)); s.free(); s.rim(q, .9)
    s.ink(R([(-.38 * a, .1 * a), (0, 0), (.9 * a, 0)]), .9, .2, .8, colour='#8a4f22')
    for v in (.25, .45, .65):
        for z in (-1, 1): s.ink(R([(v * a, 0), ((v + .16) * a, z * .2 * a)]), .4, .15, colour='#a8692a', smooth=False)

def needles(s, pts, r, L=3.2):
    """larch needles, blown together"""
    for x, y in pts: d = r.uniform(-.9, .9); s.ink([(x, y), (x + L * r.uniform(.6, 1.2) * math.cos(d), y + L * .5 * math.sin(d))], .8, .35, colour=r.choice(['#e8a834', '#c67c26', '#f6cf62']), smooth=False)

def plaid(s, parts, colour, dark='#2a1a2a', gap=8.5):
    """checks woven into the parts of that colour, along each limb"""
    want = np.array(rgb(colour))
    for p in parts:
        if len(p['outline']) < 3 or np.ptp((np.array(p['colour'][:3]) + .02) / (want + .02)) > .16: continue
        o = np.float32(p['outline']); c = o.mean(0); an = math.radians(p.get('along') if p.get('along') is not None else 80); e = np.float32([math.cos(an), math.sin(an)]); f = np.float32([-e[1], e[0]]); R = np.ptp(o, 0).max()
        if R < 6: continue
        s.clip(o)
        for k in np.arange(-R, R, gap):
            for u, v in ((e, f), (f, e)): s.ink([c + u * R + v * k, c + v * (k + .4), c - u * R + v * k], gap * .42, gap * .42, gap * .42, colour=dark, op=.42, wob=.04)
        s.free()

def hollow(s, x, y, a, b, r):
    """where a stone lay until a moment ago: its shape pressed into the beach, the sand there still damp"""
    q = lump(x, y, a, b, r, .09, 40, .12, 2.2); s.shade(q, '#8a7a66', '#5a4d47', (x - a * .6, y + b), (x + a * .7, y - b)); s.clip(q)
    for _ in range(420): u = r.uniform(-1, 1, 2); d = r.uniform(.35, 1.1); s.fill(lump(x + u[0] * a, y + u[1] * b, d, d * .7, r, .3, 6), r.choice(['#4a4040', '#6d5f52', '#a08d74', '#b8a487', '#7d5a50']), .8)
    t = np.radians(np.linspace(-150, 20, 14)); L = np.stack([x + a * .97 * np.cos(t), y + b * .93 * np.sin(t)], 1); s.ink(L, 1, 1, 6.5, colour='#2a2530', op=.6); s.ink(L + np.float32([-1, 3]), 1, 1, 4, colour='#2a2530', op=.25); s.free(); s.rim(q, .9, op=.7)

def merganser(s, x, y, w, seed=1, wake=True):
    """a female common merganser, drawn after a photograph by Peter Abrahamsen; swims to the right; x: its tail, y: the waterline"""
    r = s.rnd(seed); k = w / 616; L = 303                              # the photograph's own measures; L: where the water cuts it
    def draw(t, M):
        f = lambda q: np.float32([M(px_, py_) for px_, py_ in q]); C = lambda q: curve(f(q), 5, True); u = abs(M(1, 0)[0] - M(0, 0)[0]); I = lambda q, a, b, m, **z: t.ink(f(q), a * u, b * u, m * u, **z)
        body = C([(362, 150), (330, 147), (285, 138), (240, 143), (195, 165), (150, 203), (108, 243), (60, 262), (18, 268), (2, 288), (18, 306), (90, 318), (200, 320), (330, 318), (420, 300), (476, 250), (498, 212), (492, 176), (470, 142), (452, 122), (400, 118)])
        t.fill(body, '#f4eee2'); t.clip(body)
        back = C([(372, 146), (330, 140), (240, 136), (180, 170), (110, 238), (0, 262), (0, 330), (70, 322), (130, 296), (215, 262), (330, 262), (420, 236), (446, 206), (420, 172)])
        t.shade(back, '#c3cbd6', '#6f8099', M(400, 130), M(60, 300)); t.fill(C([(300, 138), (238, 138), (190, 160), (150, 200), (215, 178), (300, 160)]), '#a99f9c')
        for q in ([(395, 168), (330, 176), (250, 200), (170, 238)], [(420, 190), (340, 206), (260, 226), (180, 256)], [(432, 212), (350, 236), (270, 250), (196, 268)], [(360, 156), (290, 162), (230, 182)]): I(q, 1.5, 1.5, 4.5, colour='#3b4a66', op=.75)
        for i in range(17):                                            # scapulars, each a pale edge under a dark one
            a, b = 395 - 14 * i + r.uniform(-4, 4), 172 + 3.2 * i + r.uniform(-5, 5) + 16 * (i % 2); q = [(a, b), (a - 13, b + 9), (a - 30, b + 7)]; I(q, 1, 1, 4, colour='#4b5b78', op=.8); I([(p, z + 4) for p, z in q], .8, .8, 3, colour='#e8ebea', op=.8)
        I([(205, 172), (150, 212), (112, 256)], 5, 7, 22, colour='#3f5274'); I([(200, 168), (146, 208), (110, 252)], 1, 1, 5, colour='#8ea3c0')
        I([(250, 250), (180, 236), (120, 250), (60, 284)], 5, 2, 17, colour='#2c3349'); I([(150, 262), (90, 282), (10, 288)], 4, 3, 16, colour='#56688a')
        for row in range(3):                                           # the barred flank
            for i in range(19): a = 440 - i * 17 - row * 7 + r.uniform(-2, 2); b = 246 + row * 17 + .10 * (440 - a) - 9 * math.sin((440 - a) / 105); I([(a + 7, b - 5), (a, b + 4), (a - 9, b - 3)], 1, 1, 4.2, colour='#8b93a6', op=.9)
        t.fill(C([(20, 330), (120, 300), (260, 306), (400, 290), (470, 245), (480, 262), (430, 330)]), '#8c9bb4', .55); t.free(); t.rim(body, max(.8, 7 * u), lost=.45)
        head = [(455, 124), (470, 100), (494, 80), (522, 78), (524, 56), (500, 36), (462, 14), (420, 3), (376, 4), (352, 22)]
        for i, (a, b) in enumerate([(338, 34), (344, 48), (326, 56), (334, 68), (314, 78), (324, 88), (303, 100), (316, 108), (298, 122), (322, 126), (340, 130)]): head.append((a + r.uniform(-2, 2), b))
        head += [(362, 136), (400, 142), (436, 138)]; hd = f(head); t.fill(hd, '#c2602c'); t.clip(hd)
        t.fill(C([(350, 20), (420, 0), (500, 36), (530, 56), (520, 70), (470, 56), (420, 60), (380, 90), (340, 120), (300, 120)]), '#8c3a24'); t.fill(C([(440, 14), (470, 18), (492, 40), (470, 44), (430, 34), (390, 34), (400, 14)]), '#d9803c')
        t.fill(C([(522, 80), (500, 68), (478, 82), (470, 104), (490, 100)]), '#f4eee2')
        for i in range(24): a = r.uniform(330, 440); b = 8 + (440 - a) * .55 + r.uniform(-6, 70); I([(a + 24, b - 16), (a + 6, b - 3), (a - 18, b + 13)], .8, .6, 4, colour=r.choice(['#6b2a22', '#6b2a22', '#e39a55']), op=.75)
        t.free(); t.rim(hd, max(.7, 6 * u), lost=.45)
        bill = f([(518, 52), (545, 55), (590, 64), (612, 68), (618, 76), (610, 84), (604, 78), (560, 80), (520, 80)]); t.fill(bill, '#d8432f'); I([(520, 55), (560, 60), (612, 71)], 4, 3, 6, colour='#5e2028'); t.rim(bill, max(.6, 5 * u), lost=.3); I([(522, 70), (560, 72), (600, 76)], 1.5, 1, 2, op=.8)
        e = M(497, 48); t.fill(lump(*e, 9.5 * u, 9 * u, r, .02, 14), '#1a1420'); t.fill(lump(e[0] + 3 * u, e[1] - 3 * u, 3 * u, 2.6 * u, r, .02, 9), '#fdf6e4')
    at = lambda a, b: np.float32([x + a * k, y + (b - L) * k])
    t = Sheet(s.w, s.h, s.px, seed=3, clear=True); draw(t, at); t.surface.flushAndSubmit(); A = t.a.astype(np.float32) / 255; h = 303 * k
    D = s.Y - y; src = y - D * 1.12 + 1. * np.sin(s.Y * 1.9 + 1.4 * np.sin(s.X / 8)); sx = s.X + (1.6 * np.sin(s.Y * 1.5) + .8 * np.sin(s.Y * 3.7 + 1)) * sm(0, 16, D)
    R = cv2.remap(A, (sx * s.px).astype(np.float32), (src * s.px).astype(np.float32), cv2.INTER_LINEAR); m = R[..., 3] * (D > 0) * (1 - .65 * sm(h * .3, h * 1.0, D)); s.put((m * .75).astype(np.float32), mix(R[..., :3], rgb('#2f7d92'), .32))
    s.put((A[..., 3] * (1 - sm(-.5, .3, D + .6 * np.sin(s.X / 3.3)))).astype(np.float32), A[..., :3])
    s.ink([(x + w * .01, y + .5), (x + w * .4, y + 1.2), (x + w * .74, y + .2)], .3, .3, 1.8, colour='#17404f', op=.8)
    if wake:
        for u, v, z in ((.72, 5, 1.3), (1.15, 11, 1.1), (1.35, 16, .8)):
            q = np.float32([(x + w * .79, y - .5), (x + w * (.79 - u * .45), y + v * .5), (x + w * (.79 - u), y + v)]); s.ink(q, .3, .2, z, colour='#f4f3e4', op=.85); s.ink(q + np.float32([0, 1.3]), .3, .2, z, colour='#17404f', op=.45)
        q = np.float32([(x + w * .80, y - .5), (x + w * .86, y + 2.2), (x + w * .97, y + 3.6)]); s.ink(q, .3, .2, 1., colour='#f4f3e4', op=.7)
