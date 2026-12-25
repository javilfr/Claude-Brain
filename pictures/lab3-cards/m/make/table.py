"""The table and every single thing at it, each a function: name(s, e, place, ...). s: the sheet (crayon.py), e: the eye (geo.py), places in points of the screen."""
import numpy as np, math, cv2
from stone import *; from geo import *; import art
from art import CREAM, RED, BLACK, BLUE, GOLD
INKS = ['#f2b632', '#d5262c', '#3aa6a0', '#1f4f7c', '#a08c78', '#201a2a']
DARK, LIT, DEEP = '#072f2f', '#27976a', '#0d4742'
GLOW = (190, 400)
def light(x, y): return np.clip(1.06 - ((x - GLOW[0]) / 300) ** 2 * .8 - ((y - GLOW[1]) / 330) ** 2 * .72, 0, 1)
def dim(c, x, y, k=.55):
    """a colour as it is at this spot: the lamp hangs over the middle"""
    return tone(rgb(c), -(1 - float(light(x, y))) * k)
def flat(s, a, quad, calm=True, dimmed=.5, rough=.05):
    q = np.float32(quad); p = s.px; x0, y0 = np.floor(q.min(0) * p).astype(int) - 2; x1, y1 = np.ceil(q.max(0) * p).astype(int) + 2; h, w = a.shape[:2]
    k = min(1, 1.25 * max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])) * p / w); b = a.copy(); b[..., :3] *= b[..., 3:]
    if k < 1: b = cv2.resize(b, (max(2, int(w * k)), max(2, int(h * k))), interpolation=cv2.INTER_AREA)
    h, w = b.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q * p - np.float32([x0, y0])); b = cv2.warpPerspective(b, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    c = b[..., :3] / np.maximum(b[..., 3:], .02); al = b[..., 3]; ax, ay = max(0, -x0), max(0, -y0); c, al = c[ay:s.H - y0 if y0 < s.H else 0, ax:s.W - x0], al[ay:s.H - y0, ax:s.W - x0]
    x0, y0 = max(0, x0), max(0, y0)
    if dimmed:
        Y, X = np.mgrid[0:al.shape[0], 0:al.shape[1]]; c = mix(np.clip(c, 0, 1), rgb('#1d2437'), (1 - light((X + x0) / p, (Y + y0) / p)) * dimmed)
    s.area((al, x0 / p, y0 / p), np.clip(c, 0, 1), rough=rough, mark=.7)
    if calm: s.calm(q)
def shade(s, shape, d=(3, 5), soft=2.5, k=.55, c=DARK): s.area([np.float32(p) + np.float32(d) for p in several(shape)], c, soft=soft, strength=k, rough=0)
def hull(*p): return cv2.convexHull(np.float32(np.concatenate(p))).reshape(-1, 2)
def up(p, z): return np.c_[np.asarray(p, float)[:, :2], np.full(len(p), z)]

# ------------------------------------------------------------- the ground
def cloth(s, e):
    A, B = to_lab(rgb(LIT)), to_lab(rgb(DEEP))
    def f(x, y):
        v = light(x, y)[..., None]; v = v * v * (3 - 2 * v); return from_lab(B + (A - B) * v)
    s.area(box(0, 0, s.w, s.h), f, along=lambda x, y: 14 + 16 * np.sin(x / 130) + 10 * np.cos(y / 170), mark=.8, length=9, rough=.10)
    r = s.rng(5)                                                           # the nap: hairs brushed one way, close in tone
    xy = r.uniform([0, 140], [s.w, 720], (5200, 2)); L = []
    for x, y in xy:
        k = float(light(x, y)); a = .3 + .5 * r.normal(0, .5); n = r.uniform(1.6, 4.2); L.append((np.float32([[x, y], [x + n * math.cos(a), y + n * math.sin(a)]]), .5, tone(from_lab(B + (A - B) * k), r.choice([.16, -.18])), .3))
    s.strokes(L)
def prints(s, e, name=True):
    c = art.Cloth(); yc = c.mid
    R = lambda y: yc - e.g(195, y)[1]
    if name: c.text('By the Book', R(329), 3.75, 'gold')
    c.text('BLACKJACK PAYS 3 TO 2', R(362), 1.75, 'cream', track=.16); c.text('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s', R(382), 1.12, 'gold', track=.03)
    a, b = R(396), R(418); c.arc(a, .16, 'cream'); c.arc(b, .16, 'cream'); c.text('INSURANCE PAYS 2 TO 1', (a + b) / 2, 1.35, 'cream', track=.32)
    for t in (-37, 0, 37):                                                 # the boxes: yours, and those of the empty seats beside you
        q = e.g(195, 575) if t == 0 else None
        if t == 0:
            r = turned([(-3.3, -2.9), (3.3, -2.9), (3.3, 2.9), (-3.3, 2.9)], q, 0); c.frame(r, .2, 'gold')
    P = e.p([(-c.x, c.y1), (c.x, c.y1), (c.x, 0), (-c.x, 0)])
    for n, col in (('cream', '#f8ecd0'), ('gold', '#ffd36a')):
        m = np.asarray(c.ink[n]).astype(np.float32) / 255; m = cv2.GaussianBlur(m, (0, 0), 1.0)
        a4 = np.dstack([np.ones(m.shape + (3,), np.float32) * rgb(col), m * .93]); flat(s, a4, P, calm=False, dimmed=.2, rough=.16)
    for q in [(20, 335, 370, 90)]: s.calm(box(*q))
def rail(s, e, r=70.5, mid=(0, 72)):
    """the padded rail: brown leather over foam, lit along its crest, a seam on either side, creased where arms have leant"""
    P = e.p(ring(mid, r, 90, 205, 335)); P = np.r_[P, [(s.w + 60, s.h + 20), (-60, s.h + 20)]]; shade(s, P, (0, -5), 4, .7)
    def f(x, y):
        u, v = (x - e.mid[0]) / e.f, (e.mid[1] - y) / e.f; dz, dy = -e.s + v * e.c, e.c + v * e.s; t = (1.6 - e.at[2]) / dz; d = np.hypot(t * u - mid[0], e.at[1] + t * dy - mid[1]) - r + .9
        d = d / 9.6; a = np.interp(d, [0, .07, .2, .36, .55, .78, 1.0, 1.2], [-.62, -.35, .12, .34, .06, -.28, -.66, -.98]); a = a - .22 * np.abs(x - 195) / 195 - .03
        b = to_lab(rgb('#a9552c')); L = [to_lab(tone('#b05a2e', k)) for k in (-1, -.5, 0, .5)]; q = np.stack([np.interp(a, [-1, -.5, 0, .5], [l[i] for l in L]) for i in range(3)], -1); return from_lab(q)
    s.area(P, f, along=0, mark=1.5, length=2, rough=.055)
    rr = s.rng(8)
    for q, col, w in ((r + .1, '#2a1518', 1.6), (r + 1.5, '#5e2a1c', 1.2)): s.line(e.p(up(ring(mid, q, 80, 230, 310), .8)), w, col)
    t = np.radians(np.arange(238, 303, .62)); L = []
    for a in t:
        p = [(mid[0] + q * math.cos(a + d), mid[1] + q * math.sin(a + d), .9) for q, d in ((r + 1.15, 0), (r + 1.15, .0062))]; L.append((e.p(p), 1.3, '#f0c98c'))
    s.strokes(L)
    L = []                                                                 # the leather's own grain: short dints, darker on one side, only where the lamp strikes across it
    for _ in range(2600):
        a, q = math.radians(rr.uniform(236, 304)), r + abs(rr.normal(2.6, 2.4)) + .9; x, y = e.p([(mid[0] + q * math.cos(a), mid[1] + q * math.sin(a), .9)])[0]; n = rr.uniform(.8, 2.0); w = rr.uniform(-.7, .9)
        if y < s.h: L.append((np.float32([[x, y], [x + n * math.cos(w), y + n * math.sin(w)]]), rr.uniform(.4, .8), rr.choice(['#7c3a22', '#8a4526', '#cf7c48']), .3))
    s.strokes(L)
# ------------------------------------------------------------- cards, chips, lammers
_a = {}
def picture(n):
    if n not in _a: _a[n] = art.back() if n == 'back' else art.face(n[:-1], n[-1]) if n not in ('sign', 'leaf', 'cover') else getattr(art, n)()
    return _a[n]
def card(s, e, at, n, turn=0, lift=.12):
    g = e.g(*at); r = rect(g, 6.35, 8.89, turn); q = e.p(up(r, lift)); f = e.p(r)
    shade(s, f, (4, 6), 4, .42); shade(s, f, (1.5, 2.2), .9, .6); flat(s, picture(n), q); s.line(q[[3, 2]] + [[3, .3], [-3, .3]], .8, '#a99d84', smooth=False)
CHIP = {'red': (RED, CREAM), 'blue': ('#22548f', CREAM), 'green': ('#2f8f5a', CREAM), 'black': ('#26212f', '#f3e6c8'), 'white': ('#f4ead2', '#22548f'), 'plum': ('#7a3a78', '#f6d27a'), 'yellow': ('#f0b431', '#8c1c2a')}
def chip(s, e, g, z, kind, turn, top=False, r=1.95, h=.34):
    a, b = CHIP[kind]; lo, hi = e.p(up(ring(g, r, 60), z)), e.p(up(ring(g, r, 60), z + h)); body = hull(lo, hi); s.area(body, tone(a, -.22), rough=.05)
    for i in range(8):
        t = turn + i * 45
        if math.sin(math.radians(t)) < .12:
            k = ring(g, r, 5, t - 8, t + 8); s.area(np.r_[e.p(up(k, z)), e.p(up(k, z + h))[::-1]], tone(b, -.12), rough=0)
    s.line(lo[30:60], .7, '#1c1828'); s.area(hi, a, rough=.05)
    if top:
        for i in range(8):
            k = np.r_[ring(g, r, 5, turn + i * 45 - 8, turn + i * 45 + 8), ring(g, r * .76, 5, turn + i * 45 - 8, turn + i * 45 + 8)[::-1]]; s.area(e.p(up(k, z + h)), b, rough=0)
        s.line(e.p(up(ring(g, r * .72, 50), z + h)), .7, b); s.area(e.p(up(ring(g, r * .6, 50), z + h)), CREAM, rough=.03)
        m = np.asarray(art.pip('s', 300)).astype(np.float32) / 255; q = e.p(up(rect(g, 1.35, 1.35 * 1.16, 6), z + h)); flat(s, np.dstack([np.ones(m.shape + (3,), np.float32) * rgb(a), m]), q)
def stack(s, e, at, kinds=('red', 'red', 'blue', 'red', 'blue', 'red')):
    g = e.g(*at); r = s.rng(4); shade(s, hull(e.p(ring(g, 2.0)), e.p(ring(g + [.9, -.5], 2.1))), (3, 4), 2.6, .7)
    for i, k in enumerate(kinds): chip(s, e, g + r.normal(0, .07, 2), i * .34, k, r.uniform(0, 45), i == len(kinds) - 1)
def lammer(s, e, at, word, rest=False, r=2.36):
    """a house disc of ivory plastic with one word cut into it; at rest it lies dull"""
    g = e.g(*at); h = .55; lo, hi = e.p(up(ring(g, r, 72), 0)), e.p(up(ring(g, r, 72), h)); c = '#f7ecd0' if not rest else '#7fa890'; n = '#22304e' if not rest else '#3c6c5e'
    shade(s, lo, (4, 6), 3, .55 if not rest else .35); shade(s, lo, (1, 2), .8, .6 if not rest else .3); s.area(hull(lo, hi), tone(c, -.42), rough=.05); s.line(lo[38:70], .8, '#2a2a30'); s.area(hi, c, rough=.05, along=20)
    s.line(e.p(up(ring(g, r * .9, 60, 40, 200), h)), .9, tone(c, .7)); a, b = e.p(up(ring(g, r * .84, 90), h)), e.p(up(ring(g, r * .78, 90), h)); s.line(a, 1.5, n if rest else '#b51f2e', closed=True, smooth=False)
    k = 40; f = art.F('Sofia Sans Condensed', 800, 40 * 1.2); w = f.getlength(word) / k; from PIL import Image, ImageDraw
    m = Image.new('L', (int((w + .4) * k), int(2 * k)), 0); ImageDraw.Draw(m).text((m.width / 2, k), word, 255, f, anchor='mm'); m = np.asarray(m).astype(np.float32) / 255; ww = min(w, 3.34) * (w + .4) / w
    flat(s, np.dstack([np.ones(m.shape + (3,), np.float32) * rgb(n), m]), e.p(up(rect(g, ww, 2.5), h)), dimmed=0); s.calm(hi)
# ------------------------------------------------------------- the dealer's side
def tray(s, e, x0=-21, x1=21, y0=57.5, y1=71):
    """the rack: tubes in dark wood, chips on edge, not two rows equally full"""
    s.area(e.p([(-45, 73), (45, 73), (45, 71.6), (-45, 71.6)]), '#5a3222', along=0); o = [(x0 - 1.1, y1 + .6), (x1 + 1.1, y1 + .6), (x1 + 1.1, y0 - 1.1), (x0 - 1.1, y0 - 1.1)]
    shade(s, e.p(o), (2, 4), 2.5, .6); s.area(e.p(up(o, .5)), '#6b3d26', along=0, edge=.8); s.area(e.p([(x0 - 1.1, y0 - 1.1, .5), (x1 + 1.1, y0 - 1.1, .5), (x1 + 1.1, y0 - 1.1, 0), (x0 - 1.1, y0 - 1.1, 0)]), '#3a2018'); s.line(e.p(up(o, .55))[[3, 2]], 1, '#c98a4c', smooth=False)
    kinds = ['white', 'red', 'red', 'green', 'black', 'plum', 'black', 'green', 'red', 'white']; full = [.93, .72, 1, .86, .95, .58, .78, 1, .82, .9]; n = len(kinds); w = (x1 - x0) / n; r = s.rng(21)
    for i in range(n):
        a = x0 + i * w + .14; b = a + w - .28; s.area(e.p([(a, y1), (b, y1), (b, y0), (a, y0)]), '#1d1420', rough=.03); y = y0 + .15; col, sp = CHIP[kinds[i]]; L = []; c = (a + b) / 2; h = (b - a) / 2
        while y < y0 + (y1 - y0) * full[i]:                                # one chip on edge after the other
            j = r.normal(0, .04); q = lambda u, yy: (c + j + u * h, yy, .25 + 1.35 * math.sqrt(max(0, 1 - u * u)))
            us = np.linspace(-.97, .97, 9); base = e.p([q(u, y) for u in us] + [q(u, y + .36) for u in us[::-1]]); L.append((base, None, tone(col, -.05)))
            t = r.uniform(0, 1.2)
            for m in (-1.6, -.4, .8):
                u0, u1 = math.sin(np.clip(m + t - .16, -1.5, 1.5)), math.sin(np.clip(m + t + .16, -1.5, 1.5))
                if abs(u1 - u0) > .05: L.append((e.p([q(u0, y), q(u1, y), q(u1, y + .34), q(u0, y + .34)]), None, sp))
            L.append((base[:9], .55, tone(col, -.75) if kinds[i] != 'white' else '#a08c78')); y += .37
        s.strokes(L); s.area(e.p([(b - .75, y1), (b, y1), (b, y0), (b - .5, y0)]), '#1d1420', soft=1.2, strength=.55, rough=0)
        s.line(e.p([(a + .25 * (b - a), y0 + .3, 1.5), (a + .25 * (b - a), y0 + (y1 - y0) * full[i] - .3, 1.5)]), .9, tone(col, .7), .5)
def waistcoat(s, e):
    """he stands in the dark behind the lamp: a black waistcoat, its folds and buttons, a watch chain"""
    y0 = 150
    def f(x, y): v = np.clip((y - 60) / 90, 0, 1) * .45 + .05 * np.sin(x / 31 + y / 60) + .1 * np.exp(-((x - 195) / 80) ** 2) * np.clip((y - 90) / 50, 0, 1); return mix(rgb('#221a2c'), rgb('#4b3a58'), np.clip(v, 0, 1))
    s.area(box(0, 0, s.w, y0 + 6), f, along=80, mark=.9, length=6, rough=.045)
    s.line([(196, 118), (197, 134), (195, 152)], 1.4, '#120d18', .9)
    for y in (127, 143): s.area(oval(203, y, 3.3, 3), '#c9a35a', edge=.5); s.area(oval(202.2, y - .8, 1.2, 1), '#f6e2ae', rough=0)
def model(photo, wrist=.76, skin=None, ring=True, calm=0, top=1.):
    """the photographed hand made ready as a model: cut at the wrist, forms gathered, too bright skin brought back; ring=False: without the ring"""
    a = cutout(photo).copy(); h, w = a.shape[:2]; c = np.clip(a[..., :3], 0, 1).astype(np.float32)
    if not ring:
        m = np.zeros((h, w), np.uint8); q = to_lab(c); box_ = np.zeros((h, w), bool); box_[int(.255 * h):int(.36 * h), int(.20 * w):int(.45 * w)] = True; m[(np.hypot(q[..., 1], q[..., 2]) < .045) & (q[..., 0] > .38) & box_ & (a[..., 3] > .5)] = 255
        m = cv2.dilate(m, np.ones((13, 13), np.uint8)); c = cv2.inpaint((c * 255).astype(np.uint8), m, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255
    c = cv2.bilateralFilter(c, 9, .09, 7); c = cv2.GaussianBlur(c, (0, 0), calm) if calm else c; q = to_lab(c); o = np.maximum(q[..., 0] - top, 0); q[..., 0] -= o * .62; q[..., 1] += o * .10; q[..., 2] -= o * .02; c = from_lab(q)
    if skin:
        L = q[..., 0]; lo, hi = np.percentile(L[a[..., 3] > .5], [3, 97]); u = np.clip((L - lo) / (hi - lo), 0, 1); d, m_, l = (to_lab(rgb(k)) for k in skin)
        g = np.where(u[..., None] < .5, d + (m_ - d) * (u[..., None] * 2), m_ + (l - m_) * (u[..., None] * 2 - 1)); red = (q[..., 1] - np.median(q[..., 1][a[..., 3] > .5]))[..., None]; q = g + np.concatenate([red * 0, red * .8, red * .2], -1)
        c = from_lab(q.astype(np.float32))
    a[..., :3] = np.clip(c, 0, 1); a[..., 3] *= (np.arange(h) < h * wrist)[:, None]; return a.astype(np.float32)
def hand(s, a, x, y, w, turn, flip=False, shadow=(5, 8), detail=.85, soft=3, ground=DARK, line=.75, rough=.12):
    if shadow:
        h, ww = a.shape[:2]; k = w / ww; m = a[..., 3]; m = m[:, ::-1] if flip else m; M = cv2.getRotationMatrix2D((ww / 2, h / 2), -turn, 1); R = int(np.hypot(h, ww)); M[:, 2] += (R / 2 - ww / 2, R / 2 - h / 2); m = cv2.warpAffine(np.ascontiguousarray(m), M, (R, R)); cx, cy = x + w / 2, y + h * k / 2
        s.area((m, cx - R * k / 2 + shadow[0], cy - R * k / 2 + shadow[1], R * k), ground, soft=soft, strength=.55, rough=0)
    s.after(a, x, y, w, turn=turn, flip=flip, tones=8, detail=detail, line=line, rough=rough, contrast=1.05, colour=1.05)
def sleeve(s, mid, w0, w1, colour, cuff=None, stripes=None, folds=7, seed=1, ribs=0, ground=DARK):
    """an arm in cloth along mid (from the shoulder to the wrist): modelled, with folds that run round it; cuff: a shirt's, with its button; ribs: knitted; stripes: colour, distance, width"""
    m = curve(np.float32(mid), 14); n = len(m); t = np.gradient(m, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6; q = np.stack([-t[:, 1], t[:, 0]], 1); r = np.random.default_rng(seed); z = np.linspace(0, 1, n)
    w = np.linspace(w0, w1, n) / 2 * (1 + .035 * np.sin(z * 11 + seed) + .025 * np.sin(z * 23 + 2 * seed)); end = [m[-1] + q[-1] * w[-1] * u + t[-1] * math.sqrt(1 - u * u) * w[-1] * .30 for u in np.linspace(.97, -.97, 14)]
    o = np.r_[m + q * w[:, None], np.float32(end), (m - q * w[:, None])[::-1]]; shade(s, o, (4, 7), 4, .5, ground); s.area(o, colour, round=min(w0, w1) * .46, rough=.08, edge=.8, along=math.degrees(math.atan2(*(m[-1] - m[0])[::-1])))
    across = lambda i, u: m[i] + q[i] * w[i] * u + t[i] * math.sqrt(max(0, 1 - u * u)) * w[i] * .30
    if stripes:
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]
        for v in np.arange(d[-1] - 3, 4, -stripes[1]): i = int(np.searchsorted(d, v)); s.line([across(min(i, n - 1), u) for u in np.linspace(-.985, .985, 11)], stripes[2], stripes[0])
    if ribs:
        L = []
        for u in np.linspace(-.94, .94, ribs):
            for i in range(0, n - 4, 3): L.append((np.float32([across(j, u) for j in range(i, min(n, i + 4))]), .8 + .5 * abs(u), tone(colour, -.42 - .2 * abs(u)), .5)); L.append((np.float32([across(j, u + .55 / ribs) for j in range(i, min(n, i + 3))]), .6, tone(colour, .35), .3))
        s.strokes(L)
        for k in (.80, .84): i = int(n * k); s.line([across(i, u) for u in np.linspace(-.98, .98, 9)], 1.1, tone(colour, -.6))
    for i in range(folds):
        j = int(r.integers(1, n - 3)); g = r.choice([-1, 1]); us = np.linspace(.97, r.uniform(.05, .5), 7) * g; k = r.uniform(3, 9); s.line([across(j, u) + t[j] * k * (1 - abs(u)) for u in us], 1.3, tone(colour, -.42), .3, 1.0)
    if cuff:
        d = t[-1]; c = m[-1]; v = q[-1]; h = w[-1] * 1.10; bow = [c + d * (4 + h * .28 * math.sqrt(1 - u * u)) + v * h * u for u in np.linspace(-.98, .98, 12)]; hem = [c - d * (cuff - h * .28 * math.sqrt(1 - u * u)) + v * h * u for u in np.linspace(.98, -.98, 12)]
        p = np.float32(bow + hem); s.area(p, tone(colour, .1), round=h * .5, rough=.05, edge=.9); s.line(np.float32(hem) + d * 2.2, .5, tone(colour, -.45)); s.line(np.float32(bow) - d * 2.0, .5, tone(colour, -.45)); s.area(oval(*(c - d * cuff * .3 + v * h * .25), 1.9, 1.9), '#c9a35a', edge=.5)
def shoe(s, e, at, turn=8):
    """six decks lean behind the sloping mouth, long side across; the sides are clear red plastic"""
    g = e.g(*at); a = math.radians(turn); ax, ay = np.float64([math.cos(a), math.sin(a)]), np.float64([-math.sin(a), math.cos(a)])
    P = lambda *q: e.p([tuple(g + ax * u + ay * v) + (w,) for u, v, w in q]); D, L_, T, S = 9.0, 24, 6.0, 5.0
    shade(s, P((-.3, 0, 0), (L_, 0, 0), (L_, D, 0), (-.3, D, 0)), (3, 7), 4, .65); s.area(P((0, D, 0), (0, D, .6), (S, D, T), (L_, D, T), (L_, D, 0)), '#7a1626')
    s.area(P((0, 0, 0), (L_, 0, 0), (L_, D, 0), (0, D, 0)), '#541322'); th = 10.6; dx, dz = 3.9, 4.5; b0 = .9
    s.area(P((b0 + dx, .4, dz + .3), (b0 + dx + th, .4, dz + .3), (b0 + dx + th, D - .4, dz + .3), (b0 + dx, D - .4, dz + .3)), '#efe3c8', along=60, rough=.05)
    s.area(P((b0, .4, .3), (b0 + th, .4, .3), (b0 + th + dx, .4, dz + .3), (b0 + dx, .4, dz + .3)), '#f3e8cf', rough=.05); L = []; r = s.rng(31)
    for i in np.arange(0, th, .17):
        c = r.choice(['#b9a98c', '#cdbd9f', '#97866f']); L.append((P((b0 + i, .4, .3), (b0 + i + dx, .4, dz + .3)), .5, tone(c, -.2))); L.append((P((b0 + dx + i, .4, dz + .3), (b0 + dx + i, D - .4, dz + .3)), .42, c))
    s.strokes(L)
    s.area(P((0, .1, .2), (0, D - .1, .2), (S - .3, D - .1, T - .5), (S - .3, .1, T - .5)), '#8c1c2a'); q = P((.55, D - .5, .9), (S - .6, D - .5, T - 1), (S - .6, .5, T - 1), (.55, .5, .9)); flat(s, np.rot90(picture('back'), 1).copy(), q[[0, 1, 2, 3]], dimmed=.3)
    near = P((0, 0, 0), (0, 0, .6), (S, 0, T), (L_, 0, T), (L_, 0, 0)); s.area(near, '#d5262c', strength=.22, rough=.04)
    for p, w, c in ((P((0, 0, .6), (S, 0, T), (L_, 0, T)), 2.0, '#e8565a'), (P((0, D, .6), (S, D, T), (L_, D, T)), 1.5, '#c23a44'), (P((0, 0, .6), (0, D, .6)), 2.4, '#e8565a'), (P((S, 0, T), (S, D, T)), 1.8, '#c23a44'), (P((0, 0, 0), (L_, 0, 0)), 1.2, '#3a0d18'), (P((0, 0, 0), (0, D, 0)), 1.2, '#3a0d18')): s.line(p, w, c, smooth=False)
    i = th * .5                                                            # the cut card, plain yellow plastic, a little prouder than the cards
    s.line(P((b0 + dx + i, .1, dz + .7), (b0 + dx + i, D - .3, dz + .7)), 2.3, '#f7c02e', smooth=False); s.line(P((b0 + i, 0, .4), (b0 + i + dx, 0, dz + .7)), 2.3, '#f7b52a', smooth=False)
    s.line(P((.5, 0, 1.0), (S * .9, 0, T * .88)), 1.0, '#ffd9cc', .4); s.line(P((S + 1, 0, T - .4), (S + 5, 0, T - .4)), .9, '#ffd9cc', .3)
def holder(s, e, at, turn=-4, w=7.2, d=9.6, h=7):
    """the discard holder: clear, open above and in front, empty; one sees the cloth through it"""
    r = rect(e.g(*at), w, d, turn); lo, hi = e.p(up(r, 0)), e.p(up(r, h)); shade(s, lo, (4, 7), 4, .4); c = '#bfe6d8'
    s.area(lo, '#0f5247', strength=.55, rough=.05)
    for i, j, k in ((0, 1, .20), (3, 0, .26), (1, 2, .16)): s.area([lo[i], lo[j], hi[j], hi[i]], c, strength=k, rough=.04)
    f = lo * .0; a, b = lo[3], lo[2]; ha, hb = hi[3], hi[2]; m = lambda p, q, t: p + (q - p) * t
    for side in (([a, m(a, b, .3), m(ha, hb, .3), ha]), ([m(a, b, .7), b, hb, m(ha, hb, .7)])): s.area(side, c, strength=.34, rough=.04); s.line(side + [side[0]], .8, '#e9fbf0', smooth=False)
    for p, wd in ((np.r_[hi, hi[:1]][[3, 0, 1, 2]], 1.8), (np.r_[lo, lo[:1]], .9), ([lo[0], hi[0]], 1.0), ([lo[1], hi[1]], 1.0), ([lo[3], hi[3]], 1.9), ([lo[2], hi[2]], 1.9)): s.line(p, wd, '#e4f8ec', smooth=False)
    s.line([m(lo[3], hi[3], .2) + [4, 0], m(lo[3], hi[3], .75) + [4, 0]], 1.6, '#ffffff', .5)
# ------------------------------------------------------------- yours
def standing(s, e, at, n, w, h, turn=0, lean=.35, foot=2.4, frame=None):
    """a leaf that stands on the cloth and leans back: the sign in its clear stand, the block of the calendar"""
    g = e.g(*at); a = math.radians(turn); ax, ay = np.float64([math.cos(a), math.sin(a)]), np.float64([-math.sin(a), math.cos(a)]); P = lambda *q: e.p([tuple(g + ax * u + ay * v) + (z,) for u, v, z in q]); x = w / 2; dy, dz = h * math.sin(lean), h * math.cos(lean)
    shade(s, P((-x, -.6, 0), (x, -.6, 0), (x + 1.4, dy + 2.5, 0), (-x + 1, dy + 2.5, 0)), (4, 6), 4, .5); return P, x, dy, dz
def sign(s, e, at, w=9.7, turn=3):
    h = w * 700 / 900; P, x, dy, dz = standing(s, e, at, 'sign', w, h, turn); s.area(P((-x, -2.4, .2), (x, -2.4, .2), (x, .3, .2), (-x, .3, .2)), '#bfe6d8', strength=.45, rough=.04)
    s.area(P((-x, -2.4, .2), (x, -2.4, .2), (x, -2.4, 0), (-x, -2.4, 0)), '#e9fbf0', rough=0); q = P((-x, dy, dz + .4), (x, dy, dz + .4), (x, 0, .4), (-x, 0, .4)); c = q.mean(0); o = c + (q - c) * 1.045
    s.area(o, '#cdeee2', rough=.03, edge=.6); flat(s, picture('sign'), q, dimmed=.12); s.line(o[[0, 3]], 1.2, '#ffffff', smooth=False)
def calendar(s, e, at, w=5.0, turn=-6):
    h = w * 640 / 600; P, x, dy, dz = standing(s, e, at, 'leaf', w, h, turn, .5); T = 2.6                                          # a thick block still
    s.area(P((-x, 0, 0), (-x, T, 0), (-x, dy + T * .8, dz * .96), (-x, dy, dz)), '#d9c9a6', rough=.05); s.area(P((-x, dy, dz), (x, dy, dz), (x, dy + T * .8, dz * .96), (-x, dy + T * .8, dz * .96)), '#8c1c2a', rough=.05); s.line(P((-x, dy + .5, dz), (x, dy + .5, dz)), .8, '#e8565a')
    s.area(P((x, 0, 0), (x, T, 0), (x, dy + T * .8, dz * .96), (x, dy, dz)), '#b7a582', rough=.05)
    for k in np.linspace(.15, .9, 7): s.line(P((x, T * k, 0), (x, dy + T * .8 * k, dz * (1 - .04 * k))), .4, '#8f7d62')
    q = P((-x, dy, dz), (x, dy, dz), (x, 0, 0), (-x, 0, 0)); flat(s, picture('leaf'), q, dimmed=.12); s.line(q[[3, 2]], .9, '#8f7d62', smooth=False)
def book(s, e, at, turn=9, w=7.4, d=10.3, t=1.7):
    """a pocket book in blue cloth, thumbed: rubbed corners, the block of pages a little swollen, a ribbon"""
    r = rect(e.g(*at), w, d, turn); lo, hi = e.p(up(r, 0)), e.p(up(r, t)); shade(s, hull(lo, hi), (5, 8), 4, .6); shade(s, lo, (1, 2), 1, .7)
    s.area(hull(lo, e.p(up(r, .22))), '#163a68', rough=.05, edge=.6); inn = turned([(-w / 2 + .15, -d / 2 + .22), (w / 2 - .25, -d / 2 + .22), (w / 2 - .25, d / 2 - .2)], e.g(*at), turn); a, b = e.p(up(inn, .22)), e.p(up(inn, t - .15)); L = []
    for i in (0, 1):
        s.area([a[i], a[i + 1], b[i + 1], b[i]], '#efe0ba', rough=.05)
        for k in np.linspace(.12, .9, 6): L.append((np.float32([a[i] + (b[i] - a[i]) * k, a[i + 1] + (b[i + 1] - a[i + 1]) * (k + .02)]), .45, '#b59c70' if int(k * 10) % 2 else '#cbb488'))
    s.strokes(L); rb = e.p(up(turned([(1.1, -d / 2 + .3), (1.25, -d / 2 - .9), (.95, -d / 2 - 1.9)], e.g(*at), turn), .5)); s.line(rb, 3.2, '#c22431', 3.2)
    s.area(np.r_[lo[[0]], lo[[3]], hi[[3]], hi[[0]]], '#163a68', rough=.05); flat(s, picture('cover'), hi, dimmed=.35); s.line(hi[[3, 2]], 1.1, '#6f8fb4', smooth=False)
def glass(s, e, at, r=2.75, top=7.2, foot=2.0):
    """a heavy tumbler standing in the rail's brass ring: thick foot, cut facets, amber, two lumps of ice, the lamp in it"""
    g = e.g(at[0], at[1], 2); E = lambda q, z, a0=0, a1=360, n=72: e.p(up(ring(g, q, n, a0, a1), z)); R = lambda z: r * (.86 + .14 * (z - foot) / (top - foot))
    s.area(E(r * 1.3, 1.7) + np.float32([4, 7]), '#2b1512', soft=4, strength=.6, rough=0); s.area(hull(E(r * 1.2, 1.7), E(r * 1.2, 2.1)), '#8a5f22', edge=.8); s.area(E(r * 1.2, 2.1), '#d9a646', rough=.06); s.line(E(r * 1.15, 2.1, 70, 200), 1.5, '#fdeab0', .5); s.area(E(r * 1.0, 2.1), '#2b1512', rough=.05)
    lv = 5.0; s.area(hull(E(R(foot), foot), E(R(top), top)), '#dfe3cf', strength=.40, rough=.04); s.area(hull(E(R(foot) * .95, foot + .7), E(R(lv) * .94, lv)), '#c8741f', rough=.06)
    s.area(hull(E(R(foot) * .95, foot + .7, 195, 345), E(R(foot + 1.6) * .94, foot + 1.6, 195, 345)), '#f0a63a', soft=1.2, strength=.8, rough=0)
    for i, a in enumerate(range(190, 351, 20)):                               # the facets
        p = np.r_[E(R(foot + .3), foot + .3, a - 8, a + 8, 5), E(R(4.0), 4.0, a + 6, a - 6, 7)]; s.area(p, ['#ffd98a', '#9a4e18', '#f3b551'][i % 3], strength=.42, rough=.04); s.line(p[[0, -1]], .8, '#fbe7bb', smooth=False)
    s.area(E(R(lv) * .94, lv), '#d9832a', rough=.05); s.area(E(R(lv) * .94, lv, 20, 160), '#8f4517', soft=2.5, strength=.6, rough=0)
    for (u, v), a, k in (((-.85, .3), 20, 1.6), ((.85, -.45), -25, 1.45)):
        q = rect(g + [u, v], k, k, a); t, b = e.p(up(q, lv + .65)), e.p(up(q, lv - .1)); t, b = (curve(np.r_[z_ * .86 + np.roll(z_, 1, 0) * .14, z_ * .86 + np.roll(z_, -1, 0) * .14].reshape(2, 4, 2).transpose(1, 0, 2).reshape(8, 2), 4, True) for z_ in (t, b)); s.area(hull(t, b), '#e9bd7c', rough=.04, edge=.4); s.area(t, '#f6e6c4', rough=.05); s.area(t.mean(0) + (t - t.mean(0)) * .55 + [2, 2], '#dba35c', soft=2.2, strength=.6, rough=0); s.line(t.mean(0) + (t[:14] - t.mean(0)) * .84, 1.3, '#fffdf6', .4)
    s.area([E(R(top), top)][0], '#fff3d8', strength=.09, rough=0); s.calm(E(R(top), top)); s.line(E(R(top), top), 2.6, '#8d8a72', closed=True, smooth=False); s.line(E(R(top) * .985, top), 1.5, '#e6e6cf', closed=True, smooth=False); s.line(E(R(top), top, 75, 165), 2.4, '#fffdf2', .6); s.line(E(R(top), top, 240, 300), 1.8, '#fffdf2', .5)
    for a, z in ((205, 4.4), (212, 5.2)): s.line([E(R(top - .4), top - .4, a, a + 1)[0], E(R(z), z, a, a + 1)[0]], 1.9, '#fffaf0', .6, smooth=False)
