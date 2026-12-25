"""Everything that stands on the terrace, each a function: thing(s, x, y, ...), x, y = the middle of its foot, in points.
state: 'wet' (just watered), 'fine', 'dry' (overdue). Six inks chosen for this place: sun yellow, bougainvillea, sky, shutter blue, clay, night."""
import sys, os, math
K = os.environ.get('LOOK', 'WORK/wt-studio/kits/look') + '/hands'
sys.path.insert(0, K)
import numpy as np, cv2
from crayon import *
from people import figure
HERE = os.path.dirname(os.path.abspath(__file__))
INK = ['#f7c93f', '#d8397e', '#8ec7ee', '#2a5fae', '#d58055', '#26243f']
DARK, IRON, WHITE, SHADE = '#26243f', '#2b3145', '#fcf5e6', '#c4dcea'
CLAY = '#cf7148'
_pal = {}


def pal(c, lo=-.4, hi=.45, n=9):
    k = (c, lo, hi, n)
    if k not in _pal:
        _pal[k] = [hexa_(tone(c, t)) for t in np.linspace(lo, hi, n)]
    return _pal[k]


def hexa_(c): return '#%02x%02x%02x' % tuple(int(np.clip(v, 0, 1) * 255 + .5) for v in rgb(c))


def pick(p, t): return p[int(np.clip(t, 0, .999) * len(p))]


def turn(p, a, x=0, y=0, k=1):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    p = np.float32(p) * k
    return np.stack([x + p[:, 0] * c - p[:, 1] * s, y + p[:, 0] * s + p[:, 1] * c], 1)


def blade(x, y, L, W, a, bend=0., fat=.42, n=9):
    """a leaf from its stalk at x, y towards a: outline, its darker half, its middle line"""
    t = np.linspace(0, 1, n)
    w = W / 2 * np.where(t < fat, np.abs(np.sin(t / fat * math.pi / 2)) ** .8, np.maximum(0, np.cos((t - fat) / (1 - fat) * math.pi / 2)) ** .85)
    u, v = t * L, bend * L * np.sin(t * math.pi) * .5
    up, lo, mid = np.stack([u, v - w], 1), np.stack([u, v + w], 1), np.stack([u, v], 1)
    f = lambda p: turn(p, a, x, y)
    return f(np.concatenate([up, lo[::-1]])), f(np.concatenate([mid, lo[::-1]])), f(mid)


# ------------------------------------------------------------- pots
def pot(s, x, y, w, h, state='fine', colour=CLAY, saucer=True, seed=0, plain=False, empty=False, bands=0, back=True):
    r = np.random.default_rng(seed + 77)
    e = .185
    dry = state == 'dry'
    c = rgb(colour) if not dry else mix(colour, '#f0c8a2', .52)
    foot, rim = w * .36, w * .5
    if saucer:
        sw = w * .56
        s.area(oval(x + 5, y + 1.5, sw * 1.12, sw * .30), '#5a4a66', soft=1.2, strength=.45)
        s.area(oval(x, y - .5, sw, sw * .27), tone(c, -.35), edge=.6)
        s.area(oval(x, y - 1.8, sw * .97, sw * .24), '#e9c8a4' if dry else tone(colour, -.10))
        s.area(oval(x, y - 1.5, sw * .84, sw * .185), '#dfb48c' if dry else '#54414a')
        if not dry:
            s.line([(x - sw * .72, y - .2), (x - sw * .3, y + sw * .11)], .9, '#cfe6ee', .3)
    yr = y - h
    rh = max(3.2, h * .20)
    body = [(x - rim * .90, yr + rh * .6)] + [(x - foot, y - 1.5)] + [tuple(p) for p in oval(x, y - 1.8, foot, w * e * .55, 25)[12:0:-1]] + [(x + foot, y - 1.5), (x + rim * .90, yr + rh * .6)]
    lit, mid, dk = rgb(tone(c, .30)), rgb(c), rgb(tone(c, -.48))
    def col(X, Y):
        u = np.clip((X - x) / (w * .5), -1, 1)
        q = np.where((u < -.15)[..., None], mix(mid, lit, np.clip((-.15 - u) / .4, 0, 1)), mix(mid, dk, np.clip((u + .05) / .75, 0, 1)))
        if state == 'wet' or state == 'fine':                    # damp clay is darker at the foot
            d = np.clip((Y - (y - h * (.62 if state == 'wet' else .38)) + 1.5 * np.sin(X * .7)) / 3, 0, 1)
            q = mix(q, np.float32(q) * np.float32([.76, .70, .74]), d)
        return q
    s.area(body, col, along=88, length=9, rough=.2)
    if dry and not plain:                                        # lime that the water left
        for i in range(3):
            q = x + r.uniform(-.34, .24) * w
            s.area(oval(q, y - h * r.uniform(.12, .5), w * r.uniform(.05, .11), h * r.uniform(.04, .08), 12), '#f6dfc4', soft=.5, strength=.65)
    for i in range(bands):
        yy = yr + h * (.48 + .10 * i)
        k = rim * .90 + (foot - rim * .90) * (yy - yr) / h
        s.line([(x - k, yy), (x - k * .5, yy + w * .05), (x, yy + w * .068), (x + k * .5, yy + w * .05), (x + k, yy)], 1.3, tone(c, -.42), smooth=True)
        s.line([(x - k, yy + 1.5), (x - k * .5, yy + w * .05 + 1.5), (x, yy + w * .068 + 1.5)], .8, tone(c, .5), smooth=True)
    a = np.linspace(0, math.pi, 21)
    low = np.stack([x + rim * np.cos(a), yr + w * e * np.sin(a)], 1)
    s.area(np.concatenate([low + (0, rh * 1.02), low[::-1]]).tolist(), '#6f3438', strength=.55) if False else None
    s.area(np.concatenate([(low - (x, 0)) * (.97, 1) + (x, rh * 1.35), low[::-1]]), tone(c, -.55))
    s.area(np.concatenate([low + (0, rh), low[::-1]]), lambda X, Y: np.where(((X - x) < -.1 * w)[..., None], lit, mix(mid, dk, np.clip(((X - x) / w + .1) / .55, 0, 1))), along=0, length=8)
    s.area(oval(x, yr, rim, w * e), tone(c, .42), edge=.5)
    inn = oval(x, yr + .3, rim * .87, w * e * .82)
    s.area(inn, tone(c, -.45))
    if empty:
        s.area(oval(x + w * .05, yr + w * .055, rim * .72, w * e * .58), tone(c, -.8), soft=.8)
        s.area([(x + rim * .30, yr - w * .10), (x + rim * .84, yr - w * .01), (x + rim * .5, yr + w * .06), (x + rim * .2, yr)], tone(c, .15), soft=.8, strength=.8)
        return
    if dry:                                                      # pale earth, shrunk away from the rim, cracked
        s.area(inn, '#4a2f36')
        q = oval(x, yr + w * .035, rim * .70, w * e * .62, 26)
        q = q + r.normal(0, w * .008, q.shape)
        s.area(q + (0, w * .022), '#9b7458')
        s.area(q, '#f0dab4', along=5, length=5, edge=.35)
        s.strokes([(turn([(0, 0), (w * .07, 1), (w * .16, -.6)], b, x + r.uniform(-.1, .1) * w, yr + w * .035) * (1, .4) + (0, (yr + w * .035) * .6), .7, '#8a6047', .3) for b in (10, 140, 250, 320)])
    else:
        s.area(oval(x, yr + w * .022, rim * .84, w * e * .74), '#3f2b30' if state == 'fine' else '#2c2130', along=4)
        if not plain:
            q = [(x + r.uniform(-.34, .34) * w, yr + w * .02 + r.uniform(-.06, .06) * w) for _ in range(9)]
            s.strokes([(oval(a_, b_, .9, .6, 7), None, '#6a4a45') for a_, b_ in q])
            s.line([(x - rim * .55, yr + w * .06), (x - rim * .15, yr + w * .10)], .9, '#9fb9d2', .3)


# ------------------------------------------------------------- plants
def bougainvillea(s, top, low, x0, x1, seed=1, dens=1.0, hang=26):
    """over the wall between the lines top(x) and low(x): dark leaves, then clump upon clump of papery bracts by threes, each clump bright towards the sun"""
    r = np.random.default_rng(seed)
    X = np.linspace(x0, x1, 60)
    shape = np.concatenate([np.stack([X, [top(q) + 8 for q in X]], 1), np.stack([X, [low(q) - 9 for q in X]], 1)[::-1]])
    s.area(shape + (12, 15), '#b4d2ea', soft=3, strength=.95)
    s.area(shape, '#33402f', along=60, length=10, soft=1)
    GR = pal('#4c8a43', -.6, .4)
    MG = ['#5d1a4f', '#7c1f61', '#a0266f', '#c22d78', '#d8397e', '#e65c96', '#f083ae', '#f7aec8']
    def leaves(L, x, y, n, sp, k):
        for _ in range(n):
            o, h, m = blade(x + np.clip(r.normal(0, sp), -1.4 * sp, 1.4 * sp), y + np.clip(r.normal(0, sp * .8), -sp, sp), r.uniform(7, 10.5), r.uniform(4, 5.8), r.uniform(0, 360), fat=.36, n=7)
            q = k + r.uniform(-.22, .22)
            L.append((o, None, pick(GR, q)))
            if q > .35: L.append((h, None, pick(GR, q - .28)))
    def flower(L, cx, cy, z, k):
        a0, sq = r.uniform(0, 360), r.uniform(.6, 1)
        for j in range(3):
            o, h, m = blade(0, 0, z, z * .92, a0 + 120 * j + r.uniform(-14, 14), fat=.45, n=8)
            kk = k + (.10 if j == 0 else -.08 * j)
            L.append((o * (1, sq) + (cx, cy), None, pick(MG, kk))); L.append((h * (1, sq) + (cx, cy), None, pick(MG, kk - .15)))
        if k > .55 and r.random() < .6: L.append((oval(cx, cy, .9, .9, 6), None, '#fff3cf'))
    L = []
    for _ in range(int(330 * dens)):                               # the dark inside
        x = r.uniform(x0, x1); leaves(L, x, r.uniform(top(x) + 4, low(x) - 3), 4, 4, .22)
    s.strokes(L); L = []
    for i in range(int(20 * dens)):                                # long shoots that leave the mass
        x = r.uniform(x0 + 4, x1 - 4); up = i % 3 == 0
        y = top(x) + 6 if up else low(x) - 8
        l = r.uniform(.5, 1) * (hang * .8 if up else hang); d = r.choice([-1, 1])
        q = curve([(x, y), (x + d * l * .35, y + (-.7 if up else .35) * l), (x + d * l * .95, y + (-.55 if up else 1.0) * l)], 7)
        L.append((q, 1.1, '#5f4a45', .5))
        for j in range(3, len(q)): leaves(L, q[j][0], q[j][1], 2, 1.6, .5)
        for j in (6, 9, len(q) - 1): 
            for _ in range(3): flower(L, q[min(j, len(q) - 1)][0] + r.normal(0, 3), q[min(j, len(q) - 1)][1] + r.normal(0, 3), 4.6, .6)
    s.strokes(L)
    C = []
    tries = 0
    while len(C) < int(74 * dens) and tries < 9000:                # clumps, well spread, hanging like heavy cloth
        tries += 1
        x = r.uniform(x0, x1); a, b = top(x), low(x); y = r.uniform(a + 2, b - 5); R = r.uniform(11, 19)
        if all(math.hypot(x - u, (y - v) * 1.25) > .72 * (R + q) for u, v, q in C): C.append((x, y, R))
    F = noise(200, 400, 44, seed + 9, 2)
    for i, (x, y, R) in enumerate(sorted(C, key=lambda c: c[1] + r.uniform(-14, 14))):
        a, b = top(x), low(x); t = (y - a) / (b - a); L = []
        base = .72 - .40 * t - .06 * (x - x0) / (x1 - x0) + .16 * F[int(np.clip(y - 40, 0, 199)), int(np.clip(x, 0, 399))]
        leaves(L, x + 2, y + R * .45, 9, R * .5, .30)
        n = int(R * R * .17)
        if i % 7 == 3: leaves(L, x, y, 26, R * .5, .5); n //= 5
        for q in sorted(r.random(n)):
            an, z = r.uniform(0, 6.283), math.sqrt(1 - q) * R
            u, v = z * math.cos(an), z * math.sin(an) * .74
            flower(L, x + u, y + v, r.uniform(4.4, 6.2), np.clip(base - .36 * u / R - .42 * v / R + .10 * q + r.uniform(-.10, .10), 0, 1))
        leaves(L, x - R * .4, y - R * .5, 3, R * .4, .72)
        s.strokes(L)


def trunk(s, pts, w0, w1, colour='#93735f', seed=0):
    p = curve(pts, 8)
    s.strokes([(p + (7, 3), w0, SHADE, w1)])
    s.strokes([(p, w0, colour, w1), (p + (w0 * .22, 0), w0 * .45, tone(colour, -.45), w1 * .4), (p - (w0 * .28, 0), w0 * .2, tone(colour, .5), w1 * .2)])


def monstera_leaf(L, W, cuts=4, seed=0):
    """after photographs 17 and 19: a heart, cut in from the rim between the veins; both halves apart"""
    r = np.random.default_rng(seed)
    halves = []
    for sd in (-1, 1):
        n = 60
        v = np.linspace(0, 1, n)
        w = W / 2 * (np.sin(np.clip(v * 1.02, 0, 1) ** .62 * math.pi) ** .72)
        back = -L * .17 * np.exp(-(v / .10) ** 2) * 1.0
        rim = np.stack([v * L + back * (v > .0), sd * w], 1)
        vs = np.linspace(.26, .80, cuts) + r.uniform(-.03, .03, cuts)
        out = [np.float32([[0, 0]])]
        prev = 0
        for q in vs:
            i = int(q * n)
            out.append(rim[prev:i])
            depth = r.uniform(.24, .45)
            root = np.float32([[q * L - L * .09, sd * w[i] * depth]])
            out.append(root)
            prev = min(n - 1, i + 3)
        out.append(rim[prev:])
        out.append(np.float32([[L * 1.05, 0]]))
        halves.append(np.concatenate(out))
    return halves


def monstera(s, x, y, h, state='dry', seed=3):
    r = np.random.default_rng(seed)
    pot(s, x, y, h * .19, h * .155, state, '#e8dcc4', seed=2)
    yy = y - h * .15
    s.strokes([([(x, yy), (x - 3, y - h * .55), (x - 1, y - h * .84)], 3.6, '#7a6248', 1.6), ([(x + 3, yy), (x + 2, y - h * .5)], 1.4, '#a58a62', .8)])
    G = pal('#4fa25c', -.62, .5, 11)
    #  end of stalk (dx, up), length, width, direction, light
    leaves = [(-20, .90, 28, 25, 215, .52), (20, .60, 30, 27, 10, .36), (0, .90, 27, 23, -66, .44),
              (-30, .70, 33, 31, 165, .62), (20, .46, 30, 28, 32, .28), (-28, .47, 32, 30, 150, .50), (4, .74, 34, 32, 78, .74), (-10, .42, 30, 27, 100, .60)]
    for i, (dx, up, L, W, a, k) in enumerate(leaves):
        X, Y = x + dx * h / 200, y - h * up
        L, W = L * h / 200 * 1.28, W * h / 200 * 1.28
        s.line([(x - 1, y - h * max(.18, up - .24)), (x + dx * .45, Y + (4 if up > .6 else -7)), (X, Y)], 1.7, pick(G, k + .12), 1.0)
        A = monstera_leaf(L, W, 4 if L > 27 else 3, i)
        lit = 0 if math.cos(math.radians(a)) > 0 else 1
        for j, q in enumerate(A):
            s.area(turn(q, a, X, Y), pick(G, k + (.17 if j == lit else -.08)), along=a + (60 if j else -60), length=7, edge=.45)
        S = []
        for t in np.linspace(.12, .84, 6):
            for sd in (-1, 1):
                S.append((turn([(t * L * .9, 0), (t * L * .9 + L * .12, sd * W * .34 * math.sin(t ** .62 * math.pi))], a, X, Y), .6, pick(G, k + .38), .3))
        S.append((turn([(0, 0), (L, 0)], a, X, Y), 1.0, pick(G, k + .46), .4))
        s.strokes(S)
    # the new leaf, still rolled, on the side away from the light
    X, Y = x + 13 * h / 200, y - h * .74
    s.line([(x + 1, y - h * .60), (x + 7, y - h * .68), (X, Y)], 2.0, '#9fc463', 1.7)
    q = turn([(0, -1.6), (9, -3.6), (22, -2.6), (36, .2), (23, 2.5), (9, 2.9), (0, 1.5)], -74, X, Y)
    s.area(q, '#cfe36c', edge=.7); s.strokes([(turn([(2, 1.4), (14, -.8), (30, .1)], -74, X, Y), 1.0, '#6f9d3f', .3), (turn([(5, -1.6), (18, -1.7)], -74, X, Y), .8, '#eef6b0', .3)])


def aloe(s, x, y, h, state='dry', seed=5):
    """photograph 28: channelled leaves that stand up and bend in, teeth along the rim; thirsty: narrow, hollow, tips gone brown"""
    ph, pw = h * .33, h * .43
    pot(s, x, y, pw, ph, state, seed=4)
    x0, y0 = x, y - ph + pw * .04
    G = pal('#86ab86', -.6, .5, 11)
    H = h - ph
    #      reach  height  bend  light, from behind to the front
    L = [(-.10, 1.0, .10, .35), (.22, .95, -.12, .30), (-.34, .90, .22, .55), (.44, .80, -.2, .28), (.05, .86, .06, .5), (-.62, .66, .26, .62), (.62, .60, -.24, .32),
         (-.20, .74, .08, .72), (.26, .68, -.10, .46), (-.78, .44, .30, .66), (.72, .40, -.30, .40), (-.40, .46, .2, .85), (.44, .40, -.22, .52), (.04, .50, .1, .8)]
    thin = .74 if state == 'dry' else 1.0
    for i, (dx, up, b, k) in enumerate(L):
        bx = x0 + dx * pw * .13
        tip = (x0 + dx * H * .80, y0 - up * H)
        mid = (bx + (tip[0] - bx) * (.42 + .25 * abs(dx)) + b * 6, y0 - up * H * (.58 + .16 * abs(dx)))
        c = curve([(bx, y0), mid, tip], 12)
        n = np.gradient(c, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / (np.linalg.norm(n, axis=1)[:, None] + 1e-6)
        t = np.linspace(0, 1, len(c))[:, None]
        w = H * .078 * thin * (1 - t ** 1.7) * (.86 + .5 * t * (1 - t)) + .25
        A, B = c + n * w, c - n * w
        s.area(np.concatenate([A, B[::-1]]), pick(G, k), along=math.degrees(math.atan2(tip[1] - y0, tip[0] - bx)), length=9, edge=.55)
        s.area(np.concatenate([c + n * w * .1, B[::-1]]) if dx < .1 else np.concatenate([A, (c - n * w * .1)[::-1]]), pick(G, k - .26), length=6)
        S = [(c[2:-2] + n[2:-2] * w[2:-2] * .55, .9, pick(G, k + .36), .3)]
        for j in range(3, len(c) - 3, 2):
            for q, sd in ((A, 1), (B, -1)):
                S.append(([q[j], q[j] + n[j] * sd * 1.5 + (0, -.7)], .7, '#eef0c8', .3))
        S.append((c[-6:], w[-6][0] * 1.5, '#b9764f', .4))
        s.strokes(S)


def lemon_tree(s, x, y, h, state='dry', seed=17, fruit=True):
    r = np.random.default_rng(seed)
    pw, ph = h * .275, h * .235
    pot(s, x, y, pw, ph, state, bands=2, seed=6)
    y0, cy, R = y - ph + 2, y - h * .72, h * .235
    trunk(s, [(x, y0), (x + 1.5, y0 - h * .13), (x - 1, y - h * .54)], 4.4, 3, '#8f7560')
    B = []
    tips = []
    for a, l in ((-160, .95), (-128, 1.0), (-95, 1.12), (-62, 1.0), (-25, .95), (-178, .72), (2, .78), (28, .62), (152, .62)):
        q = curve([(x - 1, y - h * .53), (x + R * l * .5 * math.cos(math.radians(a)) + r.normal(0, 2), cy + R * .30 + R * l * .5 * math.sin(math.radians(a))), (x + R * l * math.cos(math.radians(a)), cy + R * l * 1.05 * math.sin(math.radians(a)))], 8)
        B.append((q + (6, 4), 1.4, SHADE, .6)); tips.append(q)
    s.strokes(B)
    G = pal('#478f48', -.6, .5, 11)
    S, L = [], []
    for q in tips: S.append((q, 2.0, '#6f5a4c', .8))
    s.strokes(S)
    pts = []
    for q in tips:
        for j in range(5, len(q)):
            for _ in range(3): pts.append((q[j][0] + r.normal(0, 5.6), q[j][1] + r.normal(0, 5.6)))
    for _ in range(40): a, z = r.uniform(0, 6.28), math.sqrt(r.random()); pts.append((x + R * z * math.cos(a), cy + R * z * math.sin(a) * 1.05))
    s.strokes([(oval(a + 8, b + 6, 4.5, 2.6, 8, r.uniform(0, 180)), None, SHADE) for a, b in pts[::2]])
    pts = [(a, b) for a, b in pts if a > x - R * .80]
    pts = [p for p in pts if sum(math.hypot(p[0] - q[0], p[1] - q[1]) < 11 for q in pts) > 4]      # no leaf without its twig
    order = r.permutation(len(pts))
    for m, i in enumerate(order):
        a, b = pts[i]
        d = math.degrees(math.atan2(b - cy + 6, a - x)) + r.uniform(-50, 50)
        d = d + .35 * (90 - d) if state == 'dry' else d           # thirsty leaves hang
        k = np.clip(.60 - .36 * ((a - x) / R * .6 + (b - cy) / R * .6) + .28 * m / len(pts) - .12 + r.uniform(-.24, .24), .06, 1)
        o, hh, mid = blade(a, b, r.uniform(11, 15.5), r.uniform(5, 6.6), d, r.uniform(-.2, .3), n=9)
        L += [(np.concatenate([o, o[:1]]), 1.1, '#1f3a34'), (o, None, pick(G, k + .06)), (hh, None, pick(G, k - .22)), (mid, .6, pick(G, k + .34), .3)]
    s.strokes(L)
    if fruit:
        X, Y = x + R * .62, cy + R * .98
        s.strokes([([(X - 6, Y - 17), (X - 1.5, Y - 13), (X, Y - 8)], 1.5, '#5f7a3c', 1.1)])
        for a, l in ((200, 13), (-15, 12)):
            o, hh, mid = blade(X - 1, Y - 11, l, 5, a, .2); s.strokes([(o, None, pick(G, .3)), (hh, None, pick(G, .12))])
        q = turn([(-9.6, 0), (-7.8, -4.4), (-3.4, -6.7), (2.4, -6.6), (6.8, -4), (8.6, -1.6), (10.9, -.7), (10.9, .9), (8.4, 1.9), (6.4, 4.4), (1.8, 6.8), (-3.6, 6.7), (-7.9, 4.2)], 78, X, Y)
        q = curve((q - (X, Y)) * 1.14 + (X, Y + 1), 5, True)
        s.area(q + (6, 3), SHADE, soft=1, strength=.9)
        s.area(q, '#f8c92c', round=6, edge=.9, edge_colour='#8a5a22')
        s.strokes([(oval(X - 2.6, Y - 3.6, 1.5, 2.4, 9, 12), None, '#fff2b4')])


def strelitzia(s, x, y, h, state='fine', seed=9):
    pw, ph = h * .29, h * .21
    pot(s, x, y, pw, ph, state, '#4f86a8', seed=8)
    y0 = y - ph + pw * .05
    H = h - ph
    G = pal('#4d8a72', -.62, .5, 11)
    # tip dx, height, leaf length, width, light
    L = [(-.02, 1.0, .40, .13, .35), (.20, .96, .38, .125, .25), (-.24, .95, .40, .13, .5), (.40, .80, .38, .13, .3), (-.46, .80, .38, .13, .62), (.10, .82, .38, .14, .55),
         (-.13, .78, .37, .135, .72), (.42, .60, .34, .12, .36), (-.62, .56, .35, .125, .7), (.27, .64, .36, .135, .6), (-.30, .58, .35, .13, .85)]
    for i, (dx, up, l, w, k) in enumerate(L):
        tx, ty = x + dx * H, y0 - up * H
        bx = x + dx * pw * .35
        a = math.atan2(ty - y0, (tx - bx) * 1.35)
        jx, jy = tx - l * H * math.cos(a), ty - l * H * math.sin(a)
        s.line([(bx, y0), ((bx * .45 + jx * .55) - dx * 5, (y0 * .5 + jy * .5)), (jx, jy)], 2.5, pick(G, k + .14), 1.7)
        s.line([(bx - .6, y0), ((bx * .45 + jx * .55) - dx * 5 - .6, (y0 * .5 + jy * .5)), (jx - .4, jy)], .6, pick(G, k + .5), .4)
        o, hh, m = blade(jx, jy, l * H, w * H * 1.12, math.degrees(a), .10 * (1 if dx > 0 else -1), .40, 14)
        s.area(o, pick(G, k + .12), along=math.degrees(a) + 55, length=6, edge=.55)
        s.area(hh, pick(G, k - .20), along=math.degrees(a) - 55, length=6)
        s.strokes([(m, 1.3, '#d9d58c', .5)] + [([m[j], m[j] + turn([(3, sd * w * H * .32)], math.degrees(a))[0]], .4, pick(G, k + .30), .25) for j in range(3, 12) for sd in (-1, 1)])


def geranium(s, x, y, R, seed=11):
    """x, y = the middle of the earth in its pot"""
    r = np.random.default_rng(seed)
    G = pal('#4a9148', -.6, .45, 11)
    S, L = [], []
    P = sorted([(y - 3 - R * .95 * abs(math.sin(a)) * z, x + R * 1.15 * math.cos(a) * z) for a, z in zip(r.uniform(0, math.pi, 46), np.sqrt(r.random(46)))])
    for q, p in P[::3]: S.append(([(x, y), ((x + p) / 2, (y + q) / 2 - 2), (p, q)], 1.1, '#6d8f4a', .8))
    s.strokes(S)
    for i, (q, p) in enumerate(P):                                 # round, scalloped, with the dark ring that gives it its name
        k = np.clip(.30 + .5 * i / 46 - .010 * (p - x) + r.uniform(-.12, .12), 0, 1); z = r.uniform(4.6, 6.6); a = np.linspace(0, 2 * math.pi, 29)[:-1]
        w = z * (1 + .09 * np.cos(7 * a))
        sq, tl = r.uniform(.62, .92), r.uniform(-30, 30)
        o = turn(np.stack([w * np.cos(a), w * np.sin(a) * sq], 1), tl, p, q)
        c = turn(np.stack([w * .62 * np.cos(a), w * .62 * np.sin(a) * sq], 1), tl, p, q + .5); d = turn(np.stack([w * .40 * np.cos(a), w * .40 * np.sin(a) * sq], 1), tl, p, q + .5)
        L += [(o + (.8, 1), None, pick(G, 0)), (o, None, pick(G, k)), (c, None, pick(G, k - .26)), (d, None, pick(G, k + .05))]
    s.strokes(L)
    RED = ['#8e1f3a', '#b8242f', '#d92f2b', '#ec4a35', '#f67a5a']
    for hx, hy, z in ((-.62, 1.12, 7.6), (.10, 1.62, 8.6), (.78, 1.18, 7.4), (-.18, .92, 6.4)):
        X, Y = x + hx * R, y - hy * R
        s.line([(x + hx * R * .5, y - R * .4), (X - 1, Y + 3)], 1.3, '#7d9c50', 1.0)
        L = []
        for i in range(24):
            a, q = r.uniform(0, 6.28), math.sqrt(r.random()) * z
            px, py = X + q * math.cos(a), Y + q * .86 * math.sin(a)
            k = .52 - .035 * (px - X) - .045 * (py - Y) + r.uniform(-.1, .1)
            a0 = r.uniform(0, 72)
            for j in range(5):
                o, _, _ = blade(px, py, 3.3, 2.7, a0 + 72 * j, fat=.6, n=6); L.append((o, None, pick(RED, k + .06 * (j % 2))))
            L.append((oval(px, py, .5, .5, 5), None, '#7a1830'))
        s.strokes(L)


def lavender(s, x, y, R, seed=13):
    r = np.random.default_rng(seed)
    G = ['#5e7a7c', '#7d9893', '#9db3a9', '#b9cabb', '#d6dfcc']
    L = []
    for i in range(54):
        a = math.radians(r.uniform(-172, -8)); l = R * r.uniform(.75, 1.25) * (1 - .12 * abs(math.cos(a)))
        q = curve([(x + r.normal(0, 3), y), (x + l * .55 * math.cos(a), y + l * .62 * math.sin(a)), (x + l * math.cos(a) * 1.02, y + l * math.sin(a))], 8)
        k = .2 + .6 * i / 54 - .15 * math.cos(a)
        L.append((q, .9, '#8a7a6c', .5))
        for j in range(5, len(q)):
            t = math.degrees(math.atan2(*(q[j] - q[j - 1])[::-1]))
            for sd in (-1, 1):
                p = q[j]; l2 = r.uniform(4.2, 6.4) * (1.1 - .5 * j / len(q))
                L.append(([p, p + turn([(l2 * .6, sd * l2 * .42)], t)[0], p + turn([(l2, sd * l2 * .50)], t)[0]], 1.25, pick(G, k + r.uniform(-.15, .2)), .4))
    s.strokes(L)


def passion(s, x, y0, y1, seed=15, foot=None):
    """up the drainpipe from y1 to y0: two stems wound round it, leaves of five fingers, tendrils that grip"""
    r = np.random.default_rng(seed)
    G = pal('#3f8a4c', -.62, .45, 11)
    Y = np.linspace(y1, y0, 90)
    front, S, L = [], [], []
    for ph, am in ((0, 6.5), (2.4, 8)):
        X = x + am * np.sin((y1 - Y) / 17 + ph) + 2 * np.sin(Y / 7)
        q = np.stack([X, Y], 1); S.append((q, 1.5, '#7c8a4a', .8)); front.append(q)
    s.strokes(S)
    n = 46
    for i in range(n):
        q = front[i % 2][int((i + .5) / n * 88)]
        sd = 1 if (i // 2) % 2 else -1
        a = (0 if sd > 0 else 180) + r.uniform(-35, 35)
        l = r.uniform(7, 15)
        p = q + turn([(l, 0)], a)[0] + (0, r.uniform(-2, 3))
        S = [([q, (q + p) / 2 + (0, -2), p], .8, '#7c8f4d', .6)]
        k = np.clip(.52 - .014 * (p[0] - x) + r.uniform(-.24, .2), 0, 1)
        z = r.uniform(10, 13.5) * (1 - .25 * i / n)
        droop = 90 + (a - 90) * .55 if sd > 0 else 90 + (a - 90) * .55
        for f, w in ((-96, .60), (96, .60), (-47, .88), (47, .88), (0, 1)):
            o, h, m = blade(p[0], p[1], z * w, z * .25, droop + f + r.uniform(-6, 6), r.uniform(-.1, .1), .45, 8)
            S += [(o, None, pick(G, k + .05 * w)), (h, None, pick(G, k - .2)), (m, .4, pick(G, k + .4), .2)]
        L += S
        if i % 5 == 2:                                           # a tendril: straight, then a spring
            t = np.linspace(0, 1, 46); d = -sd
            u = 13 * t; c = np.stack([q[0] + d * u + 1.9 * np.cos(t * 30) * (t > .35), q[1] - 5 * t + 1.9 * np.sin(t * 30) * (t > .35)], 1)
            L.append((c, .75, '#9fb552', .5))
    s.strokes(L)


def caper(s, x, y, w=1.0, seed=21):
    """photographs 41 and 42: an old foot out of the crack, long arms that arch out and hang, crooked twigs all along them; in December the last round leaves, some gone yellow"""
    r = np.random.default_rng(seed)
    W, tips = [], []
    def go(p, a, l, th, d, sag):
        q = [np.float32(p)]; n = 12 if d == 0 else 7
        for i in range(n):
            a += (90 - a) * sag + r.normal(0, 11 if d else 8) - (6 if i > n * .7 and a > 90 else -6 if i > n * .7 else 0) * (d > 0)
            q.append(q[-1] + np.float32([math.cos(math.radians(a)), math.sin(math.radians(a))]) * l / n)
            if d < 2 and i > 0 and (d == 0 or i % 2):
                go(q[-1], a + (1 if (i + d) % 2 else -1) * r.uniform(30, 62), l * (.44 - .018 * i if d == 0 else .5) * r.uniform(.7, 1.15), th * .52, d + 1, .05)
        W.append((np.float32(q), th, '#83694f' if d == 0 else '#8d9159', th * .4)); tips.append((np.float32(q), d))
    for a, l in ((205, 50), (184, 68), (158, 92), (128, 100), (98, 116), (68, 108), (34, 84), (4, 58), (-28, 42)):
        go((x, y), a, l * w, 2.6 * w, 0, .085)
    G = ['#5d8a4e', '#6f9c58', '#86ad62', '#a3bd63', '#e0b84a', '#4c7848', '#79a55c']
    L = []
    for q, d in tips:
        for j in range(2, len(q)):
            if r.random() < (.03, .11, .11)[d]:
                t = q[j] - q[j - 1]; a = math.degrees(math.atan2(t[1], t[0])) + r.choice([-1, 1]) * r.uniform(35, 75)
                L.append((q[j], a, r.uniform(5, 7.2) * w, G[r.integers(len(G))]))
    s.strokes([(q + (8, 5), t, SHADE, e) for q, t, _, e in W] + [(blade(p[0] + 8, p[1] + 5, z, z * .86, a, fat=.5, n=7)[0], None, SHADE) for p, a, z, _ in L])
    s.strokes(W[::-1])
    s.strokes([(q - (.5, .4), t * .32, '#cfab8c', .2) for q, t, _, e in W if t > 2])
    F = []
    for p, a, z, c in L:
        o, h, m = blade(p[0], p[1], z, z * .86, a, fat=.5, n=7)
        F += [(o, None, c), (h, None, tone(c, -.24)), (m, .45, tone(c, .4), .2)]
    s.strokes(F)


# ------------------------------------------------------------- things
def can(s, x, y, h, full=True):
    """zinc, photographs 46 and 47: x, y the middle of its foot, the spout to the right"""
    k = h / 50
    P = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    s.area(oval(x + 5 * k, y, 22 * k, 4 * k), '#5a4a66', soft=1.4, strength=.4)
    z, hi, lo, dk = '#a9bcc6', '#eaf2ee', '#6c8296', '#3f4f68'
    s.strokes([(curve(P((-15, -9), (-24, -13), (-25, -25), (-15, -29)), 8), 2.4 * k, dk, None), (curve(P((-15, -9.5), (-23.6, -13.4), (-24.4, -25), (-15, -29.4)), 8), 1.1 * k, z, None)])
    s.area(P((13, -14), (33, -36), (36, -34), (14, -4)), z, along=-48, edge=.7)
    s.area(P((14.5, -9), (35, -34.6), (36, -34), (14, -4)), lo)
    s.area(P((29.5, -39.5), (39.5, -31.6), (36.2, -31), (30.4, -36)), lo, edge=.7)
    s.area(turn([(-7, 0), (-4, -2.2), (4, -2.2), (7, 0), (4, 2.2), (-4, 2.2)], 39, x + 35 * k, y - 36.6 * k, k), hi, edge=.7)
    s.strokes([(oval(x + (35 + a) * k, y + (-36.6 + a * .8 + b) * k, .5 * k, .5 * k, 6), None, dk) for a, b in ((-3, 0), (0, .8), (3, 0), (1, -.9), (-1.4, -.6))])
    s.strokes([(P((14, -27), (25, -28)), 1.1 * k, dk)])
    body = P((-15, -29), (-15, -1)) + [(x + 15 * k * math.cos(a), y - 1 * k + 4 * k * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + P((15, -29))
    A, B, C, D = map(rgb, (hi, z, lo, dk))
    def col(X, Y):
        u = (X - x) / (15 * k)
        q = np.where((u < -.55)[..., None], B, np.where((u < -.15)[..., None], A, np.where((u < .45)[..., None], B, np.where((u < .85)[..., None], C, D))))
        return q
    s.area(body, col, along=88, length=9, rough=.22, edge=.8)
    for yy, c in ((-22.5, lo), (-8, lo)):
        s.strokes([([(x + 15 * k * math.cos(a), y + yy * k + 4 * k * math.sin(a)) for a in np.linspace(math.pi, 0, 12)], .9 * k, c), ([(x + 15 * k * math.cos(a), y + (yy - 1.1) * k + 4 * k * math.sin(a)) for a in np.linspace(math.pi, 1.2, 10)], .7 * k, hi)])
    s.area(oval(x, y - 29 * k, 15 * k, 4.6 * k), hi, edge=.9)
    s.area(oval(x, y - 28.7 * k, 13.2 * k, 3.7 * k), dk)
    if full:
        s.area(oval(x, y - 28.2 * k, 12.6 * k, 3.1 * k), '#5fb0d6')
        s.strokes([(P((-9, -28.6), (-2, -27)), 1.1 * k, '#f2fbf6', .4), (P((3, -29.6), (8, -28.9)), .8 * k, '#d6eef2', .3)])
    s.strokes([(curve(P((-10, -30), (-9, -42), (0, -48), (9, -42), (10, -30)), 8), 2.6 * k, dk), (curve(P((-10.4, -31), (-9.4, -42), (0, -48.4), (8.6, -42.4), (9.6, -31)), 8), 1.2 * k, hi)])


def redstart(s, x, y, w):
    """after photograph 56: a sooty cock, ash cap, white in the wing, the rust tail; x, y its feet"""
    a = cutout(os.path.join(HERE, 'redstart.webp')).copy(); h_, w_ = a.shape[:2]; h = w * h_ / w_
    a[..., :3] = np.clip(a[..., :3] ** .78 * 1.04, 0, 1)
    X, Y = x - w * .60, y - h * .93
    s.strokes([([(X + w * .46, Y + h * .74), (X + w * .60, Y + h * .93)], .9, '#2b2740'), ([(X + w * .56, Y + h * .72), (X + w * .70, Y + h * .92)], .9, '#2b2740')])
    s.after(a, X, Y, w, tones=9, detail=.34, contrast=1.05, colour=1.15, line=.5, still=.6)
    s.strokes([([(X + w * .60, Y + h * .098), (X + w * .47, Y + h * .072)], w * .045, '#1f1d30', .3), (oval(X + w * .755, Y + h * .058, w * .030, w * .030, 9), None, '#15131f'), (oval(X + w * .745, Y + h * .052, w * .011, w * .011, 7), None, '#f6f3e6')])


# ------------------------------------------------------------- the place
def town(s, x1, y0, y1, seed=31):
    """what lies beyond the railing, in no particular town: white cubes going down to the sea, the near ones larger"""
    r = np.random.default_rng(seed)
    y, row = y0, 0
    while y < y1:
        t = (y - y0) / (y1 - y0); z = 13 + 27 * t; hz = .42 * (1 - t) + .06
        f = lambda c: mix(c, '#cfe0e8', hz)
        x = -r.uniform(0, z)
        while x < x1 + 6:
            w, h = z * r.uniform(.8, 1.3), z * r.uniform(.7, 1.1); d = w * r.uniform(.35, .55); yy = y + r.uniform(-.28, .28) * z
            if r.random() < .15: x += z * .4; s.tree('cypress', x, yy + h, z * 1.5, haze=hz) if row else None
            s.area([(x, yy), (x + w, yy), (x + w, yy + h + 20), (x, yy + h + 20)], f(('#fff6e2', '#fdf0da', '#fbe3c0', '#fff6e2')[r.integers(4)]), rough=.05)
            s.area([(x + w, yy), (x + w + d, yy - d * .30), (x + w + d, yy + h + 18), (x + w, yy + h + 20)], f('#9cc3e6'), rough=.06)
            if r.random() < .6:                                    # a flat roof one can walk on, with its low wall
                s.area([(x, yy), (x + w, yy), (x + w + d, yy - d * .30), (x + d, yy - d * .30)], f('#fff6e2'), rough=.05)
                s.area([(x + 2.2, yy - .8), (x + w - .5, yy - .8), (x + w + d - 2.2, yy - d * .26), (x + d + .6, yy - d * .26)], f('#d88a62'), rough=.08)
            else:
                e = z * .30
                s.area([(x - 1, yy + .8), (x + w + .8, yy + .8), (x + w + d * .55, yy - e), (x + d * .5, yy - e)], f('#cd6c48'), along=100, rough=.1)
                s.strokes([([(x + q * w, yy), (x + q * w + d * .5, yy - e)], .6, f('#a94f3b'), .4) for q in np.linspace(.12, .88, max(3, int(w / 5)))])
                s.area([(x + w + .5, yy), (x + w + d * .55, yy - e), (x + w + d, yy - d * .30 + 1)], f('#a9cbe8'))
            c = f(('#3f6d95', '#4d5573', '#5b8a72')[r.integers(3)]); ww = z * .15
            s.strokes([(box(x + q * w - ww / 2, yy + h * .30, ww, z * .27), None, c) for q in ((.35,), (.28, .7), (.6,), (.22, .5, .78))[r.integers(4)]])
            if row > 1 and r.random() < .3:                        # an aerial, or washing on the roof
                u = x + w * r.uniform(.3, .7)
                if r.random() < .5: s.strokes([([(u, yy - 3), (u, yy - z * .7)], .8, '#5d6480'), ([(u - 5, yy - z * .62), (u + 5, yy - z * .66)], .7, '#5d6480'), ([(u - 3.4, yy - z * .5), (u + 3.4, yy - z * .53)], .7, '#5d6480')])
                else: s.strokes([(box(x + 3 + k * 4.2, yy - 7, 3.4, (6, 4.6, 5.4)[k % 3]), None, ('#fffaf0', '#e2683f', '#6fb3dd', '#f7d36a')[(k + row) % 4]) for k in range(max(1, int(w / 6)))])
            x += w + d * r.uniform(.8, 1.15)
        if row == 0:                                               # a bell tower against the sea
            q, v = x1 * .36, y0 + 12
            s.area([(q, v), (q, v - 30), (q + 9, v - 30), (q + 9, v)], '#fff3dc', rough=.05); s.area([(q + 9, v), (q + 9, v - 30), (q + 13, v - 31), (q + 13, v)], '#a9cbe8', rough=.05)
            s.area([(q - 1, v - 30), (q + 6, v - 40), (q + 14, v - 31), (q + 9, v - 29.4)], '#cd6c48'); s.area([(q + 3, v - 19), (q + 3, v - 24), (q + 4.5, v - 26), (q + 6, v - 24), (q + 6, v - 19)], '#3d4a6c')
        y += z * .66; row += 1


def bars(s, x0, x1, y0, y1, step=13, post=7, seed=0):
    """the railing: flat bars, a ring in each head, every seventh a post; light on their left"""
    S, H = [], []
    for i, x in enumerate(np.arange(x0, x1, step)):
        w = 3.0 if i % post == 0 else 1.7
        S.append(([(x, y0), (x, y1)], w, IRON)); H.append(([(x - w * .33, y0 + 4), (x - w * .33, y1 - 2)], .55, '#8b9dbb'))
        if i % post:
            S.append(([(x - 1.9, y0 + 55), (x + 1.9, y0 + 55)], 2.6, IRON))
        else: S.append((oval(x, y1 - 1, 4, 2.4, 14), None, IRON))
    s.strokes(S + H)


def tiles(s, y, h, n=9, seed=41):
    """old clay tiles: the ridge of the roof one looks from, no two alike"""
    r = np.random.default_rng(seed)
    w = s.w / n
    s.area(box(0, y + 6, s.w, h), '#5a2f38')
    for i in range(-1, n + 1):
        x = i * w + r.uniform(-1.5, 1.5) + 4; q = y + r.uniform(-2, 3); ww = w * .84
        c = ('#cf6f47', '#c4623f', '#dc8a60', '#b9583c', '#d57d52')[r.integers(5)]
        o = np.concatenate([[(x + ww / 2 - ww / 2 * math.cos(a), q + 13 - 13 * math.sin(a)) for a in np.linspace(0, math.pi, 17)], [(x + ww + 2.5, y + h + 8), (x - 2.5, y + h + 8)]])
        L, M, D = rgb(tone(c, .42)), rgb(c), rgb(tone(c, -.5))
        s.area(o, lambda X, Y: np.where((X < x + ww * .30)[..., None], L, mix(M, D, np.clip((X - x - ww * .40) / (ww * .55), 0, 1))), along=90, length=14, rough=.26, edge=.8)
        for _ in range(r.integers(0, 3)):                          # lichen
            a, b, z = x + r.uniform(.15, .6) * ww, q + r.uniform(10, h), r.uniform(1.5, 3.2)
            for _ in range(6): s.area(oval(a + r.normal(0, z), b + r.normal(0, z * .8), r.uniform(.6, 1.5), r.uniform(.5, 1.1), 9), '#eadf9c' if x % 2 < 1.2 else '#c9cbb0', strength=.8)
