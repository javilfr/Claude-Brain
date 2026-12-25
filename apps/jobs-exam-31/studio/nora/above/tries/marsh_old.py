#!/usr/bin/env python3
"""marsh.py: the foreland of Ribe seen straight down, sewn with hands/thread.py. Up is west (the sea), left is south (the sun).

Every kind of thing is a function that takes the sheet first and can be called again for another view.
Land(...)            land and water of a view as fields: land mask, distance to the water, plan of the creeks
water, shore, meadow the three large surfaces      lavender, purslane, glasswort, elymus  what grows there
goose_fly, goose     barnacle geese from above     nora  from above, with her shadow     pegs, plank, groyne, rucksack, staff
"""
import math, os, sys
import numpy as np, cv2
LOOK = os.environ.get('LOOK', 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/Claude-Brain/kits/look')
sys.path.insert(0, LOOK + '/hands')
from thread import *            # noqa
from people import figure
import people as P_

SUN = (-1., -.22)               # half past one at the end of February: 193 degrees, 25 high, up = west
SH = np.float32([1., .22]) / math.hypot(1, .22)      # where shadows go
LONG = 2.1                      # length of a shadow to the height of the thing

def P(*a): return np.float32(a)
def place(p, x, y, turn, k=1.):
    """points drawn with 'forward' = +x, put at x, y, looking to turn (0 right, -90 up)"""
    t = math.radians(turn); c, z = math.cos(t), math.sin(t); p = np.asarray(p, np.float32) * k
    return np.stack([x + p[:, 0] * c - p[:, 1] * z, y + p[:, 0] * z + p[:, 1] * c], 1)

# ------------------------------------------------------------------ land and water
class Land:
    K = 3.
    def __init__(s, w, h, creeks, sea=None, seed=1, pad=16, banks=()):
        """creeks: [(points, widths)], sea: f(x) -> y of the shore (above it all is water)"""
        s.w, s.h, s.pad = w, h, pad; K = s.K; H, W = int((h + 2 * pad) * K), int((w + 2 * pad) * K)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K - pad
        r = np.random.default_rng(seed); wob = sum(cv2.resize(r.normal(0, a, (int(H / K / q) + 3, int(W / K / q) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) for a, q in ((1.5, 17), (.9, 7), (.45, 3)))
        d = np.full((H, W), 1e3, np.float32)
        for pts, wd in creeks:
            q = curve(np.float32(pts), 14); t = np.linspace(0, 1, len(q)); ws = np.interp(t, np.linspace(0, 1, len(wd)), wd)
            for (a, b), wa in zip(zip(q[:-1], q[1:]), ws):
                x0, y0 = np.minimum(a, b) - 60; x1, y1 = np.maximum(a, b) + 60; sl = (slice(max(0, int((y0 + pad) * K)), max(0, int((y1 + pad) * K))), slice(max(0, int((x0 + pad) * K)), max(0, int((x1 + pad) * K))))
                X, Y = xx[sl], yy[sl]
                if not X.size: continue
                v = b - a; u = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / (v @ v + 1e-6), 0, 1); d[sl] = np.minimum(d[sl], np.hypot(X - a[0] - u * v[0], Y - a[1] - u * v[1]) - wa / 2)
        if sea is not None: d = np.minimum(d, yy - sea(xx))
        for x, y, a, b, t in banks: t = math.radians(t); u, v = (xx - x) * math.cos(t) + (yy - y) * math.sin(t), (yy - y) * math.cos(t) - (xx - x) * math.sin(t); d = np.maximum(d, (1 - np.hypot(u / a, v / b)) * min(a, b))
        d = d + wob * np.clip(d / 30 + 1, .6, 1); s.land = d > 0
        s.d = cv2.distanceTransform(s.land.astype(np.uint8), cv2.DIST_L2, 5) / K; s.dw = cv2.distanceTransform((~s.land).astype(np.uint8), cv2.DIST_L2, 5) / K
        s.gx, s.gy = [cv2.GaussianBlur(v, (0, 0), 6) for v in (cv2.Sobel(cv2.GaussianBlur(s.d - s.dw, (0, 0), 5), -1, 1, 0), cv2.Sobel(cv2.GaussianBlur(s.d - s.dw, (0, 0), 5), -1, 0, 1))]
    def at(s, A, x, y): return A[np.clip(((np.asarray(y) + s.pad) * s.K).astype(int), 0, A.shape[0] - 1), np.clip(((np.asarray(x) + s.pad) * s.K).astype(int), 0, A.shape[1] - 1)]
    def far(s, x, y): return s.at(s.d, x, y)                      # points from the water, on land
    def shape(s, m): return Shape(((m * 255).astype(np.uint8), -s.pad, -s.pad, s.w + 2 * s.pad))
    def edge(s, inland=0., n=None, seed=1, where=None):
        """places along the water's edge, so far inland, with the direction towards the water in radians"""
        r = np.random.default_rng(seed); m = s.land & (s.d >= inland) & (s.d < inland + 1.2)
        ys, xs = np.nonzero(m); i = r.permutation(len(xs))[:n or len(xs)]; x, y = xs[i] / s.K - s.pad, ys[i] / s.K - s.pad
        if where is not None: o = where(x, y); x, y, i = x[o], y[o], i[o]
        return x, y, np.arctan2(-s.at(s.gy, x, y), -s.at(s.gx, x, y))

def water(s, L, deep, shoal, y_sea):
    """the sea at noon from above: cobalt, over shoals the sand shines through; long calm stitches, in the creeks the thread follows the stream"""
    Y, X = np.mgrid[0:L.land.shape[0], 0:L.land.shape[1]] / L.K - L.pad
    def col(x, y):
        z = y + .16 * x; dw = L.at(L.dw, x, y); wide = np.where(y < y_sea, 34., 9.)
        n = (drift(x / 150 + 3, z / 30 + 9) - .5) * .62 + (drift(x / 46 + 40, z / 5) - .5) * .20 + .10 * (1 - x / 390.)
        near = np.clip(1 - dw / (wide * (.55 + .9 * drift(x / 40 + 5, z / 24))) + (drift(x / 15, z / 4) - .5) * .5, 0, 1); c = ramp(deep, np.clip(.40 + n, 0, 1)); return mix(c, ramp(shoal, near), np.clip(near * 1.25, 0, .92))
    sea = ~L.land & (Y < y_sea); cr = ~L.land & (Y >= y_sea - 2)
    s.area(L.shape(sea | (L.land & (Y < y_sea) & (L.d < 5))), col, 5, 'laid', 1.35, 30, vary=.02, under=.9, warp=lambda u, v: (drift(u / 63 + 5, v / 20) - .5) * 6, sheen=.24, arch=.1, twist=-.3, shadow=.2)
    a = np.degrees(np.arctan2(L.gx, -L.gy)).astype(np.float32)
    s.area(L.shape(cv2.dilate(cr.astype(np.uint8), np.ones((9, 9))) > 0), col, lambda x, y: L.at(a, x, y), 'long', 1.2, 15, vary=.035, wild=.03, sheen=.26, arch=.12, twist=-.3, shadow=.22)

def shore(s, L, mud=('#4a3340', '#7a5648', '#a98262'), wide=5.5):
    """the mud that lies bare between water and plants, with the shadow of the bank on the water"""
    s.shadow(L.shape(L.land), 9, 3.2, .62, (.30, .36, .55)); s.shadow(L.shape(L.land), 3, 1.5, .5, (.3, .33, .5))
    a = np.degrees(np.arctan2(L.gx, -L.gy)).astype(np.float32); lit = (L.gx * SH[0] + L.gy * SH[1]); lit = lit / (np.hypot(L.gx, L.gy) + 1e-3)
    def col(x, y): t = np.clip(.42 + .30 * L.at(lit, x, y) + (drift(x / 9, y / 9) - .5) * .5 - (L.far(x, y) < 1.4) * .22, 0, 1); return ramp(list(mud), t)
    s.area(L.shape(L.land & (L.d < wide + 4)), col, lambda x, y: L.at(a, x, y), 'long', 1., 7, vary=.05, wild=.12, sheen=.3)

def meadow(s, L, m, col, along, w=1.05, length=8.5, wild=.10, inner=4.5, **k):
    """grass of the salt marsh as a cloth of short stitches lying the way the last flood combed it"""
    r = np.random.default_rng(7); H, W = L.land.shape; j = cv2.resize(r.normal(0, 1.1, (H // 9, W // 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return s.area(L.shape(m & (L.d + j > inner)), col, along, 'long', w, length, vary=.045, wild=wild, sheen=.34, arch=.3, shadow=.30, **k)

def fringe(s, L, col, n, inland=4.5, long=7., seed=1, where=None, w=.95, droop=.75):
    """tall grass that hangs over the bank all along the water: dark at the root, light at the tip"""
    x, y, a = L.edge(inland, n, seed, where); r = np.random.default_rng(seed + 5); full = drift(x / 13 + 4, y / 13); i = np.flatnonzero(full + r.normal(0, .08, len(x)) > .36); i = i[np.argsort(y[i])]; x, y, a, full = x[i], y[i], a[i], full[i]; n = len(x)
    lit = np.clip(.5 - .5 * (np.cos(a) * SH[0] + np.sin(a) * SH[1]), 0, 1)
    for q in (0, 1):
        g = a + r.normal(.18, .42, n); l = long * r.uniform(.5, 1.2, n) * (1 - .25 * q) * np.clip(full * 1.7, .45, 1.35); bx, by = x + r.normal(0, 1.2, n), y + r.normal(0, 1.2, n)
        c = col(bx, by) * (.62 + .42 * q + .30 * lit * q)[:, None] * (1 + r.normal(0, .08, n))[:, None]; ex, ey = bx + np.cos(g) * l, by + np.sin(g) * l; b = r.normal(.12, .22, n) * l
        s.many(bx - np.cos(g) * l * .35, by - np.sin(g) * l * .35, (bx + ex) / 2 - np.sin(g) * b, (by + ey) / 2 + np.cos(g) * b, ex, ey, w * r.uniform(.7, 1.15, n), np.clip(c, 0, [.97, .90, .70]), shadow=.5)

# ------------------------------------------------------------------ what grows
def tussock(s, x, y, R, colours, seed=1, w=.85, comb=.5):
    """a tuft of grass from above: blades from one root outward, combed to the lee side"""
    r = np.random.default_rng(seed); n = int(26 + R * 5); s.shadow(ellipse(x, y, R * .72, R * .6), R * .5, 1.6, .5)
    a = r.uniform(0, 2 * PI, n); l = R * r.uniform(.5, 1.1, n) * (1 + comb * np.cos(a - .3)) * .82; bx, by = x + np.cos(a) * R * .1, y + np.sin(a) * R * .1; ex, ey = x + np.cos(a) * l, y + np.sin(a) * l; b = r.normal(.1, .22, n) * l
    t = np.clip(.52 - .34 * np.cos(a - .3) + r.normal(0, .17, n), 0, 1); i = np.argsort(t); s.many(bx[i], by[i], ((bx + ex) / 2 - np.sin(a) * b)[i], ((by + ey) / 2 + np.cos(a) * b)[i], ex[i], ey[i], w * r.uniform(.8, 1.2, n)[i], ramp(list(colours), t[i]), shadow=.45)

def lavender(s, x, y, R, seed=1):
    """sea lavender in winter: a rosette of leathery leaves gone red and brown, over it the dry branching heads, bone and brown, a last violet in them"""
    r = np.random.default_rng(seed); s.shadow(ellipse(x + 1, y, R * .85, R * .6), R * .5, 1.8, .5)
    for a in np.sort(r.uniform(0, 2 * PI, r.integers(5, 10))): s.leaf(x, y, math.degrees(a), R * r.uniform(.45, .85), R * r.uniform(.2, .3), ('#6d3b36', '#8a5a3a', '#6c7044', '#7b2f3c', '#a06a3c')[r.integers(5)], w=.65)
    kx, ky, kc = [], [], []; dye = r.uniform(.15, .8)
    for a in np.cumsum(r.uniform(.5, 1.3, 9)):
        l = R * r.uniform(.55, 1.2) * (1 + .3 * math.cos(a - .2)); e = P(x + math.cos(a) * l, y + math.sin(a) * l); m = (e + P(x, y)) / 2 + r.normal(0, R * .08, 2); s.line([(x, y), m, e], [.75, .45], '#5a3b34')
        for q in np.sort(r.uniform(.4, 1., r.integers(3, 6))):
            b = a + r.choice([-1, 1]) * r.uniform(.4, .95); f = m + (e - m) * (q * 2 - 1) if q > .5 else P(x, y) + (m - P(x, y)) * q * 2; g = f + P(math.cos(b), math.sin(b)) * R * r.uniform(.2, .42); s.line([f, g], .45, '#6b473e'); n = r.integers(2, 5); t = r.uniform(.4, 1.05, (n, 1)); o = f * (1 - t) + g * t + r.normal(0, .4, (n, 2)); kx += list(o[:, 0]); ky += list(o[:, 1]); kc += [mix(rgb(('#c9ab86', '#8f6a56', '#e0cba6', '#a98a72')[r.integers(4)]), rgb(('#9a78b4', '#b99ac2')[r.integers(2)]), dye * r.uniform(.3, 1)) for _ in range(n)]
    s.knots(kx, ky, r.uniform(.55, .85, len(kx)), np.array(kc))

def purslane(s, x, y, R, seed=1):
    """sea purslane, the silver shrub of the creek banks: small thick leaves in cushions"""
    r = np.random.default_rng(seed); s.shadow(ellipse(x, y, R, R * .75), R * .35, 1.6, .55); n = int(R * R * .95) + 8; a, q = r.uniform(0, 2 * PI, n), np.sqrt(r.random(n)) * R; dx, dy = np.cos(a) * q, np.sin(a) * q * .8
    t = np.clip(.5 - (dx * SH[0] + dy * SH[1]) / R * .42 + r.normal(0, .15, n), 0, 1); i = np.argsort(t); g = a + r.normal(0, .7, n); l = r.uniform(1.3, 2.3, n); c = ramp(['#3f5550', '#6d8478', '#a3b39d', '#d3dcc2'], t); k = r.random(n) < .1; c[k] = rgb('#b77f86')
    s.many(*[v[i] for v in (x + dx - np.cos(g) * l, y + dy - np.sin(g) * l, x + dx, y + dy, x + dx + np.cos(g) * l, y + dy + np.sin(g) * l)], 1.5, c[i], arch=.6, shadow=.5)

def glasswort(s, L, n, seed=1, where=None, inland=.8, spread_=3.):
    """glasswort on the bare mud: jointed candles, burning red in the cold"""
    x, y, a = L.edge(inland, n, seed, where); r = np.random.default_rng(seed); n = len(x); x, y = x + r.normal(0, spread_, n), y + r.normal(0, spread_, n); o = L.far(x, y) > .5; x, y = x[o], y[o]; n = len(x); c = ramp(['#7c1f2d', '#b5342f', '#d9573a', '#e88a55'], np.clip(r.normal(.45, .25, n), 0, 1))
    for z in (-.5, 0, .5): g = r.uniform(-2.2, -.9, n) + z; l = r.uniform(1.4, 3.2, n); s.many(x, y, x + np.cos(g) * l * .5, y + np.sin(g) * l * .5, x + np.cos(g) * l, y + np.sin(g) * l, .95, c, shadow=.4)

# ------------------------------------------------------------------ barnacle geese from above
def _head(s, f, k):
    """white face, black crown and bill; f puts goose units on the sheet, at the head's middle"""
    o = f([(-5.4, -2.6), (-2, -4.3), (2.4, -3.9), (5.2, -2), (5.8, 0), (5.2, 2), (2.4, 3.9), (-2, 4.3), (-5.4, 2.6)]); s.shadow(o, 1.2, 1, .45); s.line(f([(4.6, 0), (9.4, 0)]), [2.5 * k, 1.2 * k], '#1f1c24', shadow=.2)
    s.area(o, lambda x, y: np.broadcast_to(rgb('#fdf5e0'), (np.size(x), 3)), None, 'long', .6, 3, under=1, sheen=.2, shadow=.12, arch=.1, vary=.02)
    s.area(f([(-8, -2.9), (-4.6, -2.2), (-.6, -1.5), (1.6, 0), (-.6, 1.5), (-4.6, 2.2), (-8, 2.9)]), '#1d1a22', None, 'long', .55, 3, sheen=.3)

def _plumes(s, f, k, rows, half, dim, r, light=1.):
    """the back as feathers that overlap from the tail forward: grey, each with a dark band and a white edge"""
    for i, q in enumerate(rows):
        h = max(half(q) - 1.5, 1); q = q + r.normal(0, .25); n = max(2, int(round(2 * h / 3.3))); 
        for v in np.linspace(-h, h, n) if i % 2 else np.linspace(-h, h, n + 1)[:-1] + h / n:
            v = float(np.clip(v + r.normal(0, .45), -h, h)); b = -.045 * v * v / max(h, 1) * 2.2; side = 1 - .16 * (v / max(h, 1)) * np.sign((f([(0, 1)])[0] - f([(0, 0)])[0]) @ SH + 1e-6)
            g = rgb(('#8b97a6', '#9aa6b3', '#aab4bf', '#7f8a99')[r.integers(4)]) * side * light; a0, a1, a2, a3 = f([(q + 4.2 + b, v * .92), (q - 1.4 + b + r.normal(0, .5), v), (q - 2.5 + b, v), (q - 3.3 + b, v)])
            s.one(*a0, *a1, 3.1 * k, dim(g), shadow=.2, sheen=.35); t = f([(q - 1.7 + b, v - 1.5), (q - 1.7 + b, v + 1.5), (q - 3. + b, v - 1.35), (q - 3. + b, v + 1.35)])
            s.one(*t[0], *t[1], 1.35 * k, dim('#3a3e4c'), shadow=.08, bow=-.12, sheen=.15); s.one(*t[2], *t[3], .95 * k, dim('#eceeea'), shadow=.05, bow=-.12, sheen=.15)

def goose_fly(s, x, y, turn, span=72, beat=0., high=(24, 8), seed=1, shadow=True):
    """flying, seen from above. beat -1..1: wings swept back or reaching forward"""
    r = np.random.default_rng(seed); k = span / 140.; f = lambda p: place(p, x, y, turn, k)
    lead = [(9, 4), (15 + 3 * beat, 16), (18 + 6 * beat, 31), (12 + 9 * beat, 46), (3 + 13 * beat, 58), (-9 + 16 * beat, 70)]; trail = [(-14, 5), (-13, 16), (-13 + 2 * beat, 30), (-12 + 6 * beat, 44), (-15 + 10 * beat, 56), (-13 + 15 * beat, 69)]
    body = [(-24, -3), (-14, -8.4), (0, -10.4), (11, -7.4), (19, -4), (30, -2.4), (43, -2.6), (47, 0), (43, 2.6), (30, 2.4), (19, 4), (11, 7.4), (0, 10.4), (-14, 8.4), (-24, 3), (-33, 6), (-36, 0), (-33, -6)]
    if shadow:
        for z in (1, -1): s.shadow(place([(a, b * z) for a, b in lead + trail[::-1]], x + high[0], y + high[1], turn, k), 0, 2.2, .5, (.3, .36, .55))
        s.shadow(place(body, x + high[0], y + high[1], turn, k), 0, 2.2, .5, (.3, .36, .55))
    s.area(f([(-20, -3), (-34, -7), (-37, -3.5), (-37.5, 0), (-37, 3.5), (-34, 7), (-20, 3)]), '#1c1b24', turn, 'long', .8, 6, pad=.8)
    for z in (1, -1):
        A, B = [f(curve(np.float32([(a, b * z) for a, b in q]), 8)) for q in (lead, trail)]; s.shadow(np.vstack([A, B[::-1]]), 1.6, 1.2, .5); lit = 1.12 if (place([(0, z)], 0, 0, turn)[0] @ SH) < 0 else .9
        s.area(np.vstack([A, B[::-1]]), rgb('#8c98a8') * lit, turn, 'long', .8, 5, pad=0)
        n = 30; a, b = spread(A, n), spread(B, n)                                          # each quill from the front edge to the back
        for i in range(n):
            t = i / (n - 1); c0, c1 = rgb('#aab4c0') * lit, (rgb('#565e70') if t < .45 else rgb('#2b2b36')) * lit; m = a[i] * .52 + b[i] * .48; e = b[i] + (b[i] - a[i]) * (.03 + .10 * (i % 2)) * (t > .5)
            s.one(*a[i], *(m + (m - a[i]) * .1), 1.25 * span / 72, c0 if t < .8 else rgb('#5c6474') * lit); s.one(*m, *e, 1.05 * span / 72, c1)
        for q, w0 in ((.26, .62), (.44, .8), (.60, .7)):                                    # the white-edged bars across
            row = a * (1 - q) + b * q; j = int(n * w0); s.line(row[1:j], [1.1 * k * 2, .7 * k * 2], '#4a5060', shadow=.1); s.line(row[1:j] + (b[1:j] - a[1:j]) * .055, [.7 * k * 2, .4 * k * 2], '#dfe4e6', shadow=.05)
        s.line(A, [1.6 * k * 2, .8 * k * 2], rgb('#c3ccd4') * min(1, lit), shadow=.2)
    s.area(f(ellipse(-4, 0, 16, 10)), ['#6f7a8a', '#98a4b2', '#c3ccd3'], turn, 'long', .75, 5, form=.7, pad=1.)
    _plumes(s, f, k, np.arange(-15, 9, 4.), lambda q: 9.2 * math.sqrt(max(.12, 1 - ((q + 3) / 17) ** 2)), rgb, r)
    s.line(f([(-17, -7), (-22.5, -4), (-24, 0), (-22.5, 4), (-17, 7)]), 4.0 * k, '#fbf6e8', shadow=.15)
    s.area(f([(6, -9), (13, -7.4), (20, -4.4), (30, -2.7), (42, -2.8), (42, 2.8), (30, 2.7), (20, 4.4), (13, 7.4), (6, 9), (10, 0)]), ['#0f0e16', '#1d1b25', '#3d3b4a'], turn, 'long', .75, 6, form=.7, pad=.9)
    _head(s, lambda p: f(np.float32(p) * 1.3 + P(43, 0)), k * 2)

def goose(s, x, y, turn, long=27, pose='graze', bend=0., seed=1, dull=0.):
    """on the ground, from above. pose: graze (neck stretched to the grass), alert (head up: waits), sleep (head under the wing)"""
    r = np.random.default_rng(seed); k = long / 46.; f = lambda p: place(p, x, y, turn, k); dim = lambda c: mix(rgb(c), rgb('#8f8466'), dull)
    body = [(-27, 0), (-20, -4.5), (-10, -9), (3, -10.4), (13, -7.6), (18, 0), (13, 7.6), (3, 10.4), (-10, 9), (-20, 4.5)]
    o = place(body, 0, 0, turn, k); tall = 12. * long / 27
    hull = cv2.convexHull(np.float32(np.vstack([o + SH * 2, o * .92 + SH * tall * 1.15])))[:, 0] + P(x, y); s.shadow(hull, 0, 1.6, .62, (.28, .33, .5))
    nk = {'graze': [(12, 0), (20, bend * 2), (27, bend * 7), (31, bend * 12)], 'alert': [(12, 0), (17, bend * 1.5), (21, bend * 3)], 'sleep': [(12, 0), (12.5, 3.4), (7, 5.2), (1, 3.4)]}[pose]; nk = np.float32(nk)
    if pose == 'alert':
        q = f(nk[:1])[0]; h = q + SH * tall * 2.5 + (f(nk[-1:])[0] - q); s.shadow(band([q + SH * 3, (q + h) / 2 + P(0, .5), h], [5.2 * k, 3.6 * k, 4 * k]), 0, 1.2, .6, (.28, .33, .5)); s.shadow(ellipse(*(h + SH * 2), 5.4 * k * 1.2, 3 * k * 1.2, turn), 0, 1.2, .6, (.28, .33, .5))
    if pose == 'graze': s.shadow(place(curve(nk, 5), x + 3, y + 1.4, turn, k), 0, 1, .4); s.shadow(band(place(curve(nk, 5), x + 3, y + 1.5, turn, k), [7 * k, 5 * k]), 0, 1.4, .55, (.28, .33, .5))
    s.area(f([(-16, -5), (-28, -3.4), (-32, 0), (-28, 3.4), (-16, 5)]), dim('#1b1a23'), turn, 'long', .7, 5, pad=.6)
    s.line(f([(-15, -6.4), (-22, -3.4), (-22, 3.4), (-15, 6.4)]), 3 * k, dim('#f7f2e4'), shadow=.1)
    s.area(f([(-22, 0), (-14, -7), (0, -10.4), (12, -8), (17, 0), (12, 8), (0, 10.4), (-14, 7)]), [dim('#737e8e'), dim('#9da9b6'), dim('#c3ccd3')], turn, 'long', .72, 4.5, form=.8, pad=1.1)
    _plumes(s, f, k, np.arange(-19, 12, 3.7), lambda q: 10. * math.sqrt(max(.10, 1 - ((q + 1) / 20) ** 2)), dim, r)
    for z in (1, -1): s.line(f([(-9, 7.2 * z), (-19, 3.2 * z), (-30, -1.6 * z)]), [2.4 * k, 1.1 * k], dim('#17161f'), shadow=.2); s.line(f([(9, 9.6 * z), (0, 11 * z), (-10, 8.8 * z)]), [1.1 * k, 1.9 * k, .8 * k], dim('#f2efe4'), shadow=.05)
    c = [dim('#0f0e16'), dim('#201e28'), dim('#484658')]; s.area(f([(8, -7.4), (13, -6.4), (17, 0), (13, 6.4), (8, 7.4), (10, 0)]), c, turn + 90, 'long', .7, 4, form=.5)
    q = f(curve(nk, 6)); s.area(band(q, [9.6 * k, 6.2 * k, 4.8 * k]), c, None, 'long', .7, 4, form=.8, pad=.7 if pose != 'alert' else 1.6)
    a = math.degrees(math.atan2(*(q[-1] - q[-2])[::-1])); e = q[-1]
    if pose == 'sleep': s.area(ellipse(*e, 3.4 * k, 2.4 * k, a), dim('#f3ecd9'), a, 'satin', .6); return
    _head(s, lambda p: place(np.float32(p) * 1.35 + P(3, 0), e[0], e[1], a, k), k * 2)

# ------------------------------------------------------------------ Nora and her things
def nora_shadow(x, y, tall, wide, up=(0, -1)):
    """her shadow on flat ground as outlines: the figure from people.py, upright = away from the sun, forward = up"""
    c = '#000000'; parts = figure('carry', 0, 0, 750, clothes={'jacket': c, 'trousers': c, 'boots': c, 'beanie': c}, hair='short', build='slim', things=False, nod=10)
    out = []
    for p in parts:                                                                       # a thick woollen hat over a narrow neck, so that the head is one on the ground too
        o = np.asarray(p['outline'], np.float32)
        if len(o) > 5 and p['name'] not in ('neck', 'collar'): out.append((o - P(8, -640)) * P(1.34, 1.12) + P(6, -668) if p['name'] in ('face', 'hair', 'beanie', 'ear') else o)
    out += [np.float32([(88, -420), (262, -492), (268, -478), (94, -404)]), ellipse(0, -812, 30, 22), np.float32([(-34, -600), (18, -600), (22, -700), (-22, -700)]), np.float32([(206, -470), (214, -472), (190, -548), (184, -546)])]
    K = 1.; m = np.zeros((900, 700), np.uint8)
    for o in out: cv2.fillPoly(m, [np.round((o + P(300, 850)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))); L = [c[:, 0].astype(np.float32) - P(300, 850) for c in cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 60]
    U = np.float32(up); return [np.stack([x + -o[:, 1] / 750 * tall * SH[0] + o[:, 0] / 750 * wide * U[0], y + -o[:, 1] / 750 * tall * SH[1] + o[:, 0] / 750 * wide * U[1]], 1) for o in L]

def nora(s, x, y, m=54, turn=-90, coat=('#7e1f1c', '#c23a26', '#ea6a3c'), hat=('#143b45', '#2b6a70', '#7fb0a4'), ground=None):
    """from above, drawing on a board that lies on her left arm. m = points to a metre. forward = +x"""
    k = m / 100.; f = lambda p: place(p, x, y, turn, k)
    s.shadow(f(ellipse(0, 0, 17, 27)), 3, 2.5, .6)
    for z in (1, -1): s.area(f(ellipse(9 + 5 * z, 8.5 * z, 15, 5.6)), ['#1c2f27', '#35523f', '#6c8a63'], turn, 'satin', .7, form=.8, pad=1)          # rubber boots
    s.area(f([(-13, -11), (-15, 0), (-13, 11), (-6, 21), (4, 24), (11, 20), (13, 9), (14, 0), (13, -9), (11, -20), (4, -24), (-6, -21)]), list(coat), turn + 90, 'long', .8, 7, form=.9, pad=2.)
    hood = f([(-14, -9), (-20, -5), (-21, 0), (-20, 5), (-14, 9), (-7, 7), (-6, 0), (-7, -7)]); s.area(hood, [coat[0], mix(coat[0], coat[1], .7), coat[1]], None, 'long', .75, 5, form=1., pad=1.)
    board = f([(22, -20), (50, -17), (48, 21), (20, 18)]); 
    s.shadow(board, 3.5, 1.8, .55); s.area(f([(20.5, -21.5), (51.5, -18.5), (49.5, 22.5), (18.5, 19.5)]), '#7d5636', turn + 95, 'satin', .8, under=.95)
    s.area(board, '#fffaf0', turn + 96, 'laid', .8, 20, flat=1, vary=.008, under=1, shadow=.08, sheen=.1)
    for q in ([(27, -14), (45, -12), (44, 2), (26, 0), (27, -14)], [(30, 7), (43, 8), (42, 16)], [(30, 7), (29.5, 14)]): s.line(f(q), .55, '#3d4552', shadow=.05, sheen=.05)
    for a, b, r in ((33, -8, 3.2), (40, -6, 2.4), (38, 12, 2.8)): s.line(f(ellipse(a, b, r, r)), .5, '#4f7a4c', shadow=.05)
    def arm(p, w): s.shadow(band(f(curve(p, 6)), [v * k for v in w]), 2, 1.2, .45); s.area(band(f(curve(p, 6)), [v * k for v in w]), list(coat), None, 'long', .75, 6, form=.8, pad=1.2)
    arm(np.float32([(2, -20), (14, -25), (26, -21)]), [13, 11, 9]); arm(np.float32([(2, 20), (16, 27), (30, 18)]), [13, 11, 9])
    s.area(f(ellipse(28.5, -19.5, 4.4, 3.4)), '#e8b48f', None, 'satin', .6, sheen=.2); s.area(f(ellipse(33, 14.5, 4.2, 3.4, -35)), '#e8b48f', None, 'satin', .6, sheen=.2)
    s.line(f([(31, 17), (39, 6)]), 1.1, '#e0a52c'); s.line(f([(39, 6), (41, 3.4)]), .8, '#2a2a30')
    s.shadow(f(ellipse(4, 0, 12, 10.5)), 2.6, 1.6, .55); C = f([(4.5, 0)])[0]
    for i, R in enumerate((11.6, 9.4, 7.2, 5., 2.8)): s.area(ellipse(*(C - SH * i * .35), R * k * 1.12, R * k, turn), list(hat) if i % 2 == 0 else [mix(c, '#f2e6c8', .22) for c in hat], 'out', 'long', .8, 2.6, form=1., vary=.05)
    s.knots([C[0] - 1.2], [C[1] - .4], 2.7, '#f3e5c3')

def rucksack(s, x, y, turn=20, k=.5):
    """her rucksack in the grass with the roll of tracing paper under the flap"""
    f = lambda p: place(p, x, y, turn, k); s.shadow([*f([(-18, -13), (18, -13), (18, 13), (-18, 13)])], 9, 2, .6, (.28, .33, .5))
    s.area(f([(-17, -13), (12, -14), (18, -8), (18, 8), (12, 14), (-17, 13), (-20, 0)]), ['#22323f', '#3f5a68', '#7f9da3'], turn, 'long', .8, 6, form=.9, pad=1.6)
    s.area(f([(-16, -10), (0, -11), (3, 0), (0, 11), (-16, 10)]), ['#8a5a2a', '#c08a42', '#e3b96f'], turn + 90, 'long', .8, 5, form=.6, pad=.8)
    for z in (-6, 6): s.line(f([(-2, z), (15, z)]), 1.6, '#e3c48a')
    s.shadow(f([(-9, -30), (-2, -30), (-2, 32), (-9, 32)]), 5, 1.4, .5); s.area(f([(-10, -30), (-2, -30), (-2, 32), (-10, 32)]), ['#c9bf9f', '#f4ecd2', '#fffbea'], turn, 'satin', .8, form=1., pad=1.4); s.area(f(ellipse(-6, 32, 4, 1.8)), '#a99b74', None, 'satin', .6); s.line(f([(-10, 2), (-2, 2)]), 1.4, '#b5402c')

def staff(s, x0, y0, x1, y1, w=5.2):
    """a levelling staff laid down in the grass: E marks in black and red on yellow-white, a decimetre each"""
    a, b = P(x0, y0), P(x1, y1); d = (b - a) / np.hypot(*(b - a)); n = P(-d[1], d[0]); q = lambda u, v: a + d * u + n * v; l = float(np.hypot(*(b - a))); s.shadow(band([a, b], [w, w]), 2.6, 1.4, .55)
    s.area(np.float32([q(0, -w / 2), q(l, -w / 2), q(l, w / 2), q(0, w / 2)]), '#fbf3d9', math.degrees(math.atan2(d[1], d[0])) + 90, 'satin', .8, under=.96, sheen=.35, pad=.6); step = l / 30
    for i in range(30):
        c = '#c8372a' if (i // 10) % 2 else '#22232b'; side = -1 if (i // 5) % 2 else 1; u = step * (i + .5)
        if i % 5 in (0, 2, 4): s.one(*q(u, 0), *q(u, side * w * .46), step * .62, c, shadow=.05, sheen=.15)
        if i % 5 == 1: s.one(*q(u - step, side * .3), *q(u + 3 * step, side * .3), .9, c, shadow=.05, sheen=.15)

def pegs(s, x, y, n, gap=12.5, lean=0., seed=1, wet=0):
    """survey pegs, one for each day that is left, red heads towards the sky; the first is the next to go"""
    r = np.random.default_rng(seed); q = [P(x + lean * i + r.normal(0, .5), y + gap * i + r.normal(0, .4)) for i in range(n)]
    for p in q: s.shadow(band([p, p + SH * 17], [4.4, 3.6]), 0, .9, .68, (.25, .3, .5))
    for a, b in zip(q[:-1], q[1:]): s.line([a, (a + b) / 2 + P(1.3, 0), b], .8, '#f2ead2', shadow=.5)
    for p in q: t = r.uniform(-20, 20); s.area(place([(-2.9, -2.9), (2.9, -2.9), (2.9, 2.9), (-2.9, 2.9)], *p, t), ['#7e1c1c', '#c9302a', '#f06a4e'], t, 'satin', .75, form=.5, pad=1.3)
    return q

def plank(s, x0, y0, x1, y1, w=15, seed=3):
    """three weathered boards over the creek, two sleepers under them"""
    r = np.random.default_rng(seed); a, b = P(x0, y0), P(x1, y1); d = (b - a) / np.hypot(*(b - a)); n = P(-d[1], d[0]); s.shadow(band([a, b], [w, w]), 7, 2, .66, (.25, .3, .5))
    for p in (a + d * 4, b - d * 4): s.area(band([p - n * (w * .5 + 3), p + n * (w * .5 + 3)], [3.4, 3.4]), ['#3d2a26', '#6a4a3a', '#94705a'], None, 'satin', .8, pad=1)
    for i in range(3):
        o = n * (i - 1) * w / 3; e0, e1 = a + o - d * r.uniform(0, 2.4), b + o + d * r.uniform(0, 2.4); t = r.uniform(-.05, .06)
        s.area(band([e0, e1], [w / 3 - .9] * 2), lambda x, y, t=t: ramp(['#8e7560', '#c7ad8a', '#ecd9b4'], np.clip(.55 + t * 4 + (drift(x / 3 + i * 9, y / 9) - .5) * .8, 0, 1)), math.degrees(math.atan2(d[1], d[0])), 'long', .75, 11, pad=.9, wild=.02)
        for p in (e0 + d * 6, e1 - d * 6): s.knots([p[0]], [p[1]], .7, '#4b3a38')

def groyne(s, pts, gap=9, wide=7, seed=2):
    """a brushwood groyne of the foreland: two rows of stakes, bundles of twigs tied between them"""
    r = np.random.default_rng(seed); q = spread(np.float32(pts), int(length(np.float32(pts)) / gap)); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); s.shadow(band(q, [wide] * len(q)), 6, 2.4, .6, (.3, .36, .55))
    s.area(band(q, [wide * .9] * len(q)), ['#3f2a26', '#6e4b38', '#a07a54'], None, 'long', .9, 12, wild=.22, pad=1)
    for i in range(len(q)):
        for _ in range(9): p = q[i] + n[i] * r.uniform(-.55, .55) * wide + d[i] * r.uniform(-6, 6); a = math.atan2(d[i][1], d[i][0]) + r.normal(0, .3); l = r.uniform(4, 9); s.one(*(p - P(math.cos(a), math.sin(a)) * l), *(p + P(math.cos(a), math.sin(a)) * l), .8, ('#8a6446', '#b08a5e', '#5b3d31', '#cba878')[r.integers(4)], bow=r.normal(0, .08), shadow=.4)
        for z in (-1, 1): p = q[i] + n[i] * z * wide * .62 + r.normal(0, .5, 2); s.shadow(band([p, p + SH * 11], [2.6, 2.]), 0, .9, .55, (.3, .36, .55)); s.knots([p[0]], [p[1]], 1.75, '#d8bf98'); s.knots([p[0] - .4], [p[1] - .2], .9, '#f3e3c0')

def oystercatcher(s, x, y, turn, long=26, seed=1):
    """from above: black, white rump and wing bar, the long orange bill"""
    k = long / 46.; f = lambda p: place(p, x, y, turn, k); o = place(ellipse(0, 0, 17, 9), 0, 0, turn, k); s.shadow(cv2.convexHull(np.float32(np.vstack([o + SH * 2, o * .9 + SH * 13])))[:, 0] + P(x, y), 0, 1.5, .55, (.3, .33, .5))
    s.line(f([(20, 0), (39, 1.5)]), [3. * k, 1.8 * k], '#ee5f25')
    s.area(f([(-22, 0), (-14, -6), (0, -9.4), (11, -7.4), (16, 0), (11, 7.4), (0, 9.4), (-14, 6)]), ['#15131b', '#2a2730', '#55505c'], turn, 'long', .72, 5, form=.8, pad=1.1)
    for z in (1, -1): s.line(f([(6, 8.4 * z), (-4, 8.0 * z), (-13, 5 * z)]), [1.4 * k, 2.6 * k, 1.2 * k], '#f8f3e6', shadow=.1)
    s.area(f(ellipse(17, 0, 6.6, 5)), ['#0f0e16', '#1f1d26', '#4a4754'], None, 'satin', .6, form=.8, pad=.9)

def cup(s, x, y, R=5.4):
    """an enamel mug of coffee standing in the grass"""
    s.shadow(band([(x, y), (x + SH[0] * 13, y + SH[1] * 13)], [R * 1.9, R * 1.7]), 0, 1.1, .6, (.28, .33, .5)); s.line([(x - 1, y + R - 1), (x - 2.5, y + R + 3.4), (x + 2, y + R + 3.6), (x + 2.2, y + R - 1)], 1.5, '#f3ead6')
    s.area(ellipse(x, y, R), ['#b9b3a6', '#f1e9d8', '#fffaf0'], 'rim', 'long', .8, 4, form=.7, pad=1); s.line(ellipse(x, y, R), 1., '#24508c'); s.area(ellipse(x + .2, y + .1, R - 1.7), ['#6d3f22', '#4a2816', '#2c170e'], 'rim', 'long', .7, 3, form=.8); s.line([(x - 2, y - 1.6), (x - .4, y - 2.5), (x + 1.4, y - 2.1)], .7, '#c99463', shadow=0)
