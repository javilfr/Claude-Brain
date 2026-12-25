"""A winter dawn on the salt marsh before the dike at Ribe, cut open: everything in it is a function that can be called again.
s is a Sheet of LOOK/hands/crayon.py; all measures are points."""
import sys, os, glob, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('LOOK', '') + '/hands')
from crayon import *
from people import figure
from world import noise
import numpy as np, cv2

INK = ['#f6b63f', '#d5532f', '#8fc9d2', '#1c5075', '#bfa189', '#191f33']   # dawn, coat, water, clay, reed, peat
CREAM, NIGHT = '#fdf0d2', '#1b2036'
cut = lambda n: glob.glob(f'{HERE}/geese/{n}.*')[0]
U = lambda t, a, b: np.clip((t - a) / (b - a), 0, 1)

def field(X, Y, sx, sy, seed, o=3):
    """soft noise in points for the colour functions of area()"""
    px = 1 / max(1e-6, float(X[0, 1] - X[0, 0])) if X.shape[1] > 1 else 1
    return noise(X.shape[0], X.shape[1], (sy * px, sx * px), seed, o)

# ---------------------------------------------------------------- the air
def sky(s, y1, sun=(330, 268), quiet=196):
    """dawn: deep above, the glow where the sun will come up, long bars of cloud lit from below. Above `quiet` it stays calm for words."""
    def c(X, Y):
        t = U(Y, 0, y1)
        q = mix('#174766', '#2f7892', U(t, 0, .5)); q = mix(q, '#8fb9b4', U(t, .58, .80)); q = mix(q, '#f3c878', U(t, .74, .93)); q = mix(q, '#ee8b45', U(t, .92, 1.0))
        g = np.exp(-((X - sun[0]) / 190) ** 2 - ((Y - sun[1]) / 62) ** 2); q = mix(q, '#fbc55a', g * .75)
        tilt = Y + .10 * (X - 195)
        n = field(X, tilt, 150, 7, 5, 4) + .5 * field(X, Y, 60, 18, 9, 2)
        bar = U(n, .15, .9) * (.22 + .78 * U(Y, quiet - 25, quiet + 25)) * (1 - U(Y, y1 - 16, y1))
        under = np.clip(n - np.roll(n, max(1, int(3 / max(1e-6, float(X[0, 1] - X[0, 0])))), 0), -1, 1)
        q = mix(q, mix('#3b6f8c', '#8a6473', U(Y, quiet - 10, y1 - 14)), bar * .72)
        return mix(q, '#f59a5a', np.clip(-under * 1.6, 0, 1) * bar * U(Y, quiet - 14, quiet + 40))
    s.area(box(-2, -2, s.w + 4, y1 + 4), c, along=-6, mark=1.3, length=34, rough=.09, seed=3)

def bird_far(s, x, y, w, k=0):
    """a goose far off, four beats of the wing"""
    a = ((-.9, -.2, .95, -.55), (-.85, .28, .8, .35), (-.8, -.75, .55, -.85), (-1, .02, 1, -.1))[k % 4]
    s.area([(x - w * .5, y + w * .02), (x, y - w * .07), (x + w * .62, y - w * .05), (x + w * .6, y + w * .02), (x, y + w * .10)], '#2a2f45', rough=0)
    for i, d in ((0, -.12), (2, .1)):
        tip = (x + d * w + a[i] * w * .22, y + a[i + 1] * w * .8)
        s.area([(x - w * .16 + d * w, y), (x + w * .16 + d * w, y), tip], '#33384c' if i else '#4b5064', rough=0)

def goose(s, name, x, foot, w, flip=False, **k):
    """x: its middle; foot: where it stands"""
    a = cutout(cut(name)); h = w * a.shape[0] / a.shape[1]
    s.after(a, x - w / 2, foot - h, w, flip=flip, **{**dict(contrast=1.25, colour=.9, detail=.8, tones=8), **k})
    return h

# ---------------------------------------------------------------- the far land
def cathedral(s, x, y, h, c='#5a4358'):
    """Ribe's cathedral from the marsh: the broad flat Citizens' Tower, the nave, the cupola over the crossing, the slim spire"""
    d, l = tone(c, -.30), tone(mix(c, '#d9805a', .45), .1)
    s.area([(x - h * .05, y), (x - h * .05, y - h * .42), (x + h * .06, y - h * .55), (x + h * .8, y - h * .55), (x + h * .92, y - h * .40), (x + h * .92, y)], c, along=0)
    s.area([(x + h * .60, y - h * .5), (x + h * .60, y - h * .68), (x + h * .67, y - h * .82), (x + h * .74, y - h * .68), (x + h * .74, y - h * .5)], d)
    s.area([(x + h * .10, y - h * .3), (x + h * .10, y - h * .66), (x + h * .165, y - h * .90), (x + h * .23, y - h * .66), (x + h * .23, y - h * .3)], d)
    s.area([(x - h * .27, y), (x - h * .265, y - h), (x + h * .02, y - h), (x + h * .025, y)], c, along=90)
    s.area([(x - h * .045, y), (x - h * .045, y - h), (x + h * .02, y - h), (x + h * .025, y)], l, along=90, rough=.2)
    s.area([(x - h * .285, y - h * 1.03), (x + h * .04, y - h * 1.03), (x + h * .04, y - h * .985), (x - h * .285, y - h * .985)], d, rough=0)
    for k in (.225, .165, .105): s.line([(x - h * k, y - h * .88), (x - h * k, y - h * .72)], .8, '#f0b070')

def dike(s, y, h, gap):
    """the long green wall that shuts the sea out, grazed short, with the sluice in it"""
    top = [(x, y - h + 1.2 * math.sin(x / 70) + (2.5 if False else 0)) for x in range(-5, int(s.w) + 10, 8)]
    s.area(top + [(s.w + 5, y + 3), (-5, y + 3)], lambda X, Y: mix('#6f7f45', '#2f4a45', np.clip(U(Y, y - h, y) + .18 * field(X, Y, 40, 4, 21), 0, 1)), along=2, length=10)
    s.line([(x, b - .3) for x, b in top], .8, '#e9b25e')
    # the sluice: two brick heads, the gates between them, the keeper's house behind the crown
    x = gap
    s.area([(x + 15, y - h + 1), (x + 15, y - h - 7), (x + 19, y - h - 13), (x + 33, y - h - 13), (x + 37, y - h - 7), (x + 37, y - h + 1)], '#a9452f'); s.area([(x + 13, y - h - 6), (x + 18, y - h - 13.5), (x + 34, y - h - 13.5), (x + 39, y - h - 6)], '#4a3440')
    for k in (19, 25, 31): s.area(box(x + k, y - h - 4.5, 2.6, 3), '#ffd98a', rough=0)
    s.area(box(x - 7, y - h - 1, 14, h + 5), '#1f3442')
    for k in (-9.5, 6): s.area(box(x + k, y - h - 3, 4, h + 7), '#b0654a', along=0)
    for k in (-4.5, -.4): s.area(box(x + k, y - h + 3, 4, h), '#8d6a45', along=90)
    s.line([(x - 10, y - h - 3.2), (x + 10.5, y - h - 3.2)], 1.3, '#f3e3c0')

# ---------------------------------------------------------------- the marsh
def marsh(s, y0, front, seed=8):
    """the foreland in winter: salt-meadow grass bleached, sea lavender brown, glasswort red; blades grow as they come nearer. front(x): its near edge"""
    xs = np.arange(-5, s.w + 10, 6.)
    shape = np.array([(-5, y0), (s.w + 5, y0)] + [(x, front(x)) for x in xs[::-1]])
    y1 = max(front(x) for x in xs)
    cs = ['#d3a457', '#bd7440', '#87483f', '#93904e', '#e9ca84']
    rr = np.random.default_rng(seed); N = cv2.GaussianBlur(rr.normal(0, 1, (240, 240)).astype(np.float32), (0, 0), 3); N = (N - N.mean()) / N.std()
    def patch(X, Y):                                   # noise that shrinks towards the horizon
        z = 60 / (Y - y0 + 9)
        return cv2.remap(N, np.float32(((X - 195) * z * .15 + 120) % 239), np.float32((z * 40 + 3) % 239), 1)
    def col(X, Y):
        n = patch(np.float32(X), np.float32(Y)); q = mix(cs[0], cs[1], U(n, .1, .9)); q = mix(q, cs[2], U(n, .9, 1.6)); q = mix(q, cs[3], U(-n, .3, 1.1)); q = mix(q, cs[4], U(-n, 1.2, 1.9))
        return mix(q, '#c98a5c', .55 * (1 - U(Y, y0, y0 + 26))[..., None] if False else .55 * (1 - U(Y, y0, y0 + 26)))
    s.area(shape, col, along=0, length=18, rough=.12)
    r, L = s.rng(seed), []
    n = 5200; t = r.random(n) ** .75; X = r.uniform(-4, s.w + 4, n); Y = y0 + 2 + t * (y1 - y0 - 2)
    o = np.argsort(Y); X, Y, t = X[o], Y[o], t[o]
    C = col(X[None], Y[None])[0]
    for x, y, k, c in zip(X, Y, t, C):
        if y > front(x) + 1: continue
        l = (1.5 + 11 * k ** 1.7) * r.uniform(.5, 1.25); b = r.normal(.22, .25)
        L.append(([[x, y], [x + b * l * .4, y - l * .6], [x + b * l * 1.2, y - l * .95]], .35 + .9 * k, tone(c, r.choice((-.42, -.2, .22, .45))), .1))
    s.strokes(L)

def creek_top(s, line):
    """the creek that comes from the sluice, seen from above and flat: its mud banks, the dawn in it. line = [(x, y, half width), ...] far to near"""
    line = np.array(line, float); q = np.c_[curve(line[:, :2], 10), np.interp(np.linspace(0, 1, len(curve(line[:, :2], 10))), np.linspace(0, 1, len(line)), line[:, 2])]; a = np.stack([q[:, 0] - q[:, 2], q[:, 1]], 1); b = np.stack([q[:, 0] + q[:, 2], q[:, 1]], 1)
    k = U(q[:, 1], 300, 480)[:, None]
    s.area(np.concatenate([a - np.c_[1 + 5 * k, 1 + 2 * k], (b + np.c_[1 + 5 * k, -1 - 0 * k])[::-1]]), '#5b3d3c', along=8, rough=.2)
    w = np.concatenate([a, b[::-1]])
    s.area(w, lambda X, Y: mix(mix('#f8c566', '#e79a62', U(Y, 300, 370)), '#4d97a6', np.clip(U(Y, 350, 450) + .25 * field(X, Y, 40, 2.5, 31), 0, 1)), along=0, length=26, rough=.08)
    r, L = s.rng(31), []
    for i in range(150):
        j = int(r.uniform(.05, 1) ** .6 * (len(q) - 1)); x, y, h = q[j]; u = r.uniform(-.85, .85); l = h * r.uniform(.12, .45)
        L.append(([[x + u * h - l / 2, y], [x + u * h, y - .3], [x + u * h + l / 2, y]], .3, '#fbe0a0' if r.random() < .55 else '#2f6f86', .1, .3 + h / 34))
    s.strokes(L)

def reed(s, x, y, h, n, lean=.13, seed=2, spread=34):
    """common reed at the end of December: bare jointed stalks, a few torn blades all blown one way, plumes that hang to the lee, dark against the dawn"""
    r, L = np.random.default_rng(seed), []; sd = 1 if lean > 0 else -1
    for i in range(n):
        X, H, b = x + r.uniform(-.5, .5) * spread, h * r.uniform(.55, 1.05), lean + r.normal(0, .05); c = tone(('#a06a38', '#8a5434', '#b98446')[i % 3], r.uniform(-.2, .15))
        st = curve([(X, y + r.uniform(-3, 5)), (X + b * H * .25, y - H * .5), (X + b * H, y - H)], 12); L.append((st, 1.7, c, .6))
        for k in (.2, .42, .62): p = st[int(k * (len(st) - 1))]; L.append(([p - [1.1, 0], p + [1.1, .2]], 1.0, tone(c, -.6)))
        for _ in range(int(r.integers(1, 4))):
            p = st[int(r.uniform(.25, .8) * (len(st) - 1))]; l = H * r.uniform(.16, .30); d = r.uniform(-.05, .30)
            L.append((curve([p, p + [sd * l * .35, -l * .32], p + [sd * l * .75, -l * .28 + d * l], p + [sd * l, l * d * 1.6]], 6), .5, tone('#c08a48', r.uniform(-.5, .2)), .1, r.uniform(1.4, 2.6)))
        if r.random() < .85:
            q = curve([st[-1], st[-1] + [sd * 3, -7], st[-1] + [sd * 9, -11]], 8)
            for j in range(44):
                p = q[int(r.integers(len(q)))]; l = r.uniform(4, 10); L.append((curve([p, p + [sd * l * .5, -l * .05], p + [sd * l * r.uniform(.7, 1), l * r.uniform(.25, .75)]], 4), .3, tone('#6b3f42', r.uniform(-.45, .5)), .15, r.uniform(.7, 1.3)))
    s.strokes(L)

# ---------------------------------------------------------------- the earth, cut clean with the spade
def layer(s, top, bottom, x1, colour, seed, warp=1.0, deep=None, fleck=None):
    """one bed of the ground: laid down flood by flood, so faint lines run through it. top, bottom, x1(y) are functions"""
    xs = np.arange(-5, s.w + 8, 5.)
    p = [(x, top(x)) for x in xs if x < x1(top(x))]; y = np.linspace(top(s.w * .9), bottom(s.w * .9), 12)
    q = [(x, bottom(x)) for x in xs if x < x1(bottom(x))]
    shape = p + [(x1(v), v) for v in y] + q[::-1]
    a = float(np.mean([v for _, v in p])); b = float(np.mean([v for _, v in q]))
    def c(X, Y):
        n = field(X, Y + 3 * np.sin(X / 60 + seed), 130, 2.2, seed, 2); m = field(X, Y, 70, 26, seed + 1, 2)
        z = mix(tone(colour, .10), tone(colour, -.14), np.clip(.5 + .16 * warp * n + .16 * m, 0, 1)); z = mix(z, deep or tone(colour, -.4), .6 * U(Y, b - 13, b + 2))
        return mix(z, fleck, .75 * U(field(X, Y, 7, 5, seed + 2, 2), 1.35, 1.8) * (U(Y, b - 20, b - 6) + (1 - U(Y, a + 6, a + 13)))) if fleck else z
    s.area(shape, c, along=2, length=30, mark=1.0, rough=.10, seed=seed)
    r, L = s.rng(seed), []
    q = np.array(p); i = 0                            # the joint to the bed above: a line that comes and goes
    while i < len(q) - 3:
        j = min(len(q), i + int(r.integers(4, 12))); L.append((q[i:j] + [0, .8], .5, tone(colour, -.75), .3, r.uniform(.8, 1.7))); i = j + int(r.integers(0, 3))
    s.strokes(L, over=True)

def root(s, x, y, length, w, a=90, colour='#d8b27a', seed=1, depth=3, spread=.35):
    """a root and its finer ones; it seeks downwards"""
    r, L = np.random.default_rng(seed), []
    def go(p, a, l, w, k):
        q = [np.array(p, float)]
        for i in range(max(3, int(l / 5))):
            a += r.normal(0, .20) + .10 * (math.pi / 2 - a); q.append(q[-1] + 5 * np.array([math.cos(a), math.sin(a)]))
            if k and r.random() < spread: go(q[-1], a + r.choice((-1, 1)) * r.uniform(.6, 1.2), l * r.uniform(.25, .5), w * .5, k - 1)
        L.append((curve(q, 3), w, tone(colour, r.uniform(-.25, .2)), .15))
    go((x, y), math.radians(a), length, w, depth); s.strokes(L[::-1])

def cockle(s, x, y, w, turn=0, colour='#f3e3c4', seed=1):
    """a cockle's valve from outside: the hinge above, ribs that fan out, bands of growth, a scalloped rim"""
    r = np.random.default_rng(seed); t = np.linspace(math.radians(-22), math.radians(202), 34); c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    f = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
    R = w / 2 * (1 + .03 * np.cos(np.arange(34) * math.pi)) * r.uniform(.95, 1.05)
    o = [f(R[i] * math.cos(a) * 1.04, R[i] * math.sin(a) * .92 - w * .05) for i, a in enumerate(t)] + [f(-w * .16, -w * .40), f(0, -w * .50), f(w * .16, -w * .40)]
    s.shadow(o, w * .10, .7); s.area(o, colour, rough=.08, round=w * .3)
    L = [([f(0, -w * .40), f(w * .30 * math.cos(a), w * .22 * math.sin(a) - w * .05), f(w * .49 * math.cos(a), w * .44 * math.sin(a) - w * .05)], .25, tone(colour, -.55), .3, max(.35, w * .022)) for a in t[2:-2:3]]
    for k in (.62, .84): L.append(([f(w / 2 * k * math.cos(a), w / 2 * k * math.sin(a) * .92 - w * .05) for a in t], .4, '#a8643f', .3, max(.5, w * .035)))
    s.strokes(L, over=True); s.edge(o, .8)

def gaper(s, x, y, w, turn=78, colour='#e9dcc2'):
    """a sand gaper as it died, upright in the clay where it lived"""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn)); f = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
    o = [f(w * .5 * math.cos(a) * (1 if math.cos(a) > 0 else .98), w * .30 * math.sin(a) * (1 - .12 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]
    s.shadow(o, 3, .7); s.area(o, colour, rough=.10, round=w * .22)
    s.strokes([(curve([f(w * k * .5 * math.cos(a) + w * .03 * (1 - k), w * k * .30 * math.sin(a) - w * .05 * (1 - k)) for a in np.linspace(.15, 6.1, 22)], 2), .3, tone(colour, -.6), .2, .7) for k in (.35, .55, .72, .88)], over=True); s.edge(o, .9)

def shell_bed(s, x0, x1, y, n, big=13, seed=1):
    """a storm's harvest of cockles, thrown together, thickest at the creek; y(x): the foot of the bed"""
    r = np.random.default_rng(seed); P = []
    for i in range(n):
        x = x1 - (x1 - x0) * r.beta(1.1, 2.4); k = (x - x0) / (x1 - x0); P.append((x, y(x) - 3 - r.uniform(0, 13) * k, r.uniform(.45, 1) * big * (.55 + .45 * k)))
    for i, (x, v, w) in enumerate(sorted(P, key=lambda q: q[1])): cockle(s, x, v, w, r.uniform(0, 360), ('#f8ecd2', '#e8ab80', '#f3dcb0', '#c9cfc6', '#f1cf9c', '#d98f6a')[int(r.integers(6))], i)

def stump(s, x, y, w, h):
    """the drowned forest under the marsh: a pine stump, still standing in the sand on which it grew, worn to its hard ribs"""
    c = '#8f5a36'; r = np.random.default_rng(5); L = []
    for dx, dy, a in ((-2.5, .16, .9), (-1.7, .50, 1), (-.9, .78, .7), (.8, .74, .8), (1.7, .46, 1), (2.7, .12, .9)):
        q = [(x + math.copysign(w * .30, dx), y - h * .16), (x + dx * w * .33, y + dy * h * .12), (x + dx * w * .55, y + dy * h * .42 + 3), (x + dx * w * .74, y + dy * h * .50), (x + dx * w * .95, y + dy * h * .80)]
        s.line(q, w * .27 * a, tone(c, -.5), w * .02); s.line([(u, v - 1.2) for u, v in q], w * .19 * a, tone(c, .0), w * .015); s.line([(u, v - w * .05) for u, v in q[:4]], w * .05 * a, tone(c, .5), .3)
    top = [(-.40, .66), (-.35, .82), (-.31, .70), (-.25, .98), (-.21, .78), (-.15, .84), (-.10, .62), (-.03, .74), (.02, 1.10), (.06, .92), (.10, .80), (.17, .88), (.21, .66), (.27, .76), (.32, .54), (.38, .60)]
    o = [(x - w * .66, y + 3), (x - w * .46, y - h * .20)] + [(x + w * a, y - h * b) for a, b in top] + [(x + w * .47, y - h * .20), (x + w * .68, y + 3)]
    s.area(o, lambda X, Y: mix(tone(c, .25), tone(c, -.55), np.clip(.45 - .55 * (X - x) / w + .22 * field(X, Y, 2.4, 30, 71, 2), 0, 1)), along=88, length=20, rough=.16)
    for i in range(44):
        u = -.42 + .84 * i / 43 + r.normal(0, .008); hi = np.interp(u, [q[0] for q in top], [q[1] for q in top]) * .96; f = r.uniform(.0, .3)
        L.append((curve([(x + w * u * 1.5, y + 2 - h * f * .2), (x + w * u * 1.08, y - h * (.22 + .2 * f)), (x + w * u, y - h * hi * .7), (x + w * u, y - h * hi)], 5), .4, tone(c, r.choice((-.85, -.6, -.6, .55, .3))), .2, r.uniform(.5, 1.7)))
    s.strokes(L); s.line(o[1:-1], .8, '#2a1c22', .8, smooth=False, over=True)

def ribbon_mark(s, x, y, w, c='#d8402a'):
    """a red band tied round the board, the knot at its left, two ends hanging in the wind"""
    for q in ([(x - 1, y + 1), (x - 8, y + 1), (x - 13, y + 7), (x - 21, y + 6), (x - 18.5, y + 9.5), (x - 20, y + 12.5), (x - 11, y + 12), (x - 5, y + 6)], [(x - 1, y + 2), (x - 5, y + 8), (x - 5, y + 16), (x - 9, y + 23), (x - 5, y + 22), (x - 2, y + 25), (x, y + 15), (x + 2, y + 5)]): s.area(q, tone(c, -.2), along=60, edge=.7)
    s.area([(x - 2, y - 2.4), (x + w + 2, y - 1.6), (x + w + 2, y + 3.6), (x - 2, y + 3.2)], c, along=0, edge=.7); s.area(oval(x - 1, y + 1.5, 3.4, 3.8), c, round=3, edge=.7)

def laminae(s, y0, y1, x1, colour, n=9, seed=1):
    """thin sheets that single floods left: broken lines, only near the joints of a bed. y0, y1: functions"""
    r, L = np.random.default_rng(seed), []
    for i in range(n):
        u = r.random(); x = r.uniform(-20, x1 - 60); l = r.uniform(40, 170); q = np.arange(x, min(x + l, x1 - 3), 9.)
        if len(q) > 2: L.append(([(v, y0(v) * (1 - u) + y1(v) * u) for v in q], .2, colour, .2, r.uniform(.6, 1.5)))
    s.strokes(L)

def rust(s, x, y, h, seed=1):
    """the way of a dead root through the clay: iron has set round it, orange in the blue"""
    r = np.random.default_rng(seed); q = [(x + r.normal(0, 1.8), y + h * k) for k in np.linspace(0, 1, 5)]
    s.line(q, 5.5, '#a4663e', 1.0); s.line(q, 2.8, '#dc8a44', .5); s.line(q, .9, '#4a2a26', .3)

def peat_things(s, box_, seed=3):
    """what the peat has kept: reed stems pressed flat with their joints, leaves, hazelnuts"""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box_
    for i in range(17):
        x, y, l, a = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(18, 52), r.normal(0, .13); d = np.array([math.cos(a), math.sin(a)]); w = r.uniform(1.3, 3.2); c = ('#8a6238', '#6b4632', '#a67c46')[i % 3]
        s.line([(x, y), np.array([x, y]) + d * l * .5 + [0, r.normal(0, 1)], np.array([x, y]) + d * l], w, c, w * .7)
        for k in (.33, .71): p = np.array([x, y]) + d * l * k; s.line([p - [0, w * .8], p + [.4, w * .8]], .9, tone(c, .5))
    for i in range(5):
        x, y = r.uniform(x0, x1), r.uniform(y0 + 6, y1 - 4); s.area([(x - 4, y), (x - 3, y - 3.6), (x, y - 5.6), (x + 3.2, y - 3.4), (x + 4, y + .4), (x + 1, y + 3.4), (x - 2, y + 3.2)], '#a5673c', round=3, edge=.6)

def rule(s, a, b, w=2.6):
    """her folding rule, held down into the creek"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]) / np.hypot(*d); q = [a - d * .12, a + d * .38 + n * .8, b]
    s.line(q, w + 1, '#5b3d2c', smooth=False); s.line(q, w, '#ffd35a', smooth=False)
    s.strokes([([a + d * k - n * w * .5, a + d * k + n * w * (.0 if i % 5 else .5)], .45, NIGHT, .45) for i, k in enumerate(np.linspace(0, .97, 32))])

def creek_cut(s, bank, y0, y1, x1, strength=1, lines=True):
    """the creek where it is cut: green water, darker down"""
    ys = np.linspace(y0, y1, 26); shape = [(x1, y0)] + [(bank(y), y) for y in ys] + [(x1, y1 + 3)]
    s.area(shape, lambda X, Y: mix('#58a596', '#143f45', np.clip(U(Y, y0, y1) ** .7 + .10 * field(X, Y, 40, 5, 61), 0, 1)), along=2, rough=.10, strength=strength)
    if not lines: return
    s.line([(bank(y0) - 1, y0 + .4), (x1, y0 + .2)], 1.6, '#fbe3aa')
    s.line([(bank(y) - .4, y) for y in ys], 1.0, '#2b2230', .4, 1.5, over=True)

def gauge(s, x, w, y_now, now, step, top, bottom, flag=None):
    """a tide board: one field for each day, the water stands at today. Numbers under `now` are drowned"""
    lo, hi = now - int((bottom - y_now) / step), now + int((y_now - top) / step + .01)
    f = lambda d: y_now - (d - now) * step
    s.area(box(x + w * .30, top - 9, w * .4, 14), '#5b4038'); s.shadow(box(x, top, w, bottom - top), 4, .5)
    s.area(box(x, top, w, bottom - top), '#fbf1da', along=90, rough=.05)
    for d in range(lo, hi + 1):
        y = f(d)
        for k in range(5):                             # the E of the staff: five short bars, joined
            if k % 2 == 0 and y - (k + 1) * step / 5 >= top - .5: s.area(box(x + (0 if d % 2 else w * .60), y - (k + 1) * step / 5, w * .40, step / 5), NIGHT, rough=.03)
        if y - step >= top - 1: s.area(box(x + (w * .30 if d % 2 else w * .60), y - step, w * .10, step), NIGHT, rough=.03)
    s.edge(box(x, top, w, bottom - top), 1.0)
    return f
