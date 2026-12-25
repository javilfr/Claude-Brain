"""The foreland at the Kammerslusen, Ribe, in the last week of December, as the sun comes over the dike: every kind of thing one function, in chalk lithograph (crayon.py).
Points of the screen, y down; HOR is the horizon. Light comes low from the right."""
import sys, os, math
LOOK = os.environ.get('LOOK', 'WORK/wt-studio/kits/look')
sys.path[:0] = [LOOK + '/hands']
import numpy as np, cv2
from crayon import *
from crayon import noise
import people
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT = HOME + '/make/cut/'
INKS = ['#f6c75f', '#dd5a55', '#9ccbdc', '#33588f', '#cdb0a4', '#26223a']
DARK, HOR = '#23213b', 304
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def ramp(y, stops):
    """colour at height y between (y, colour) stops"""
    c = np.stack([rgb(q) for _, q in stops]); p = [a for a, _ in stops]
    return np.stack([np.interp(y, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
def ring(top, bottom): return list(curve(top, 8)) + list(curve(bottom, 8))          # there and back again

def sky(s, y1=HOR, sun=(322, 290), seed=11, still=(40, 172)):
    """dawn: thin ribs of cloud, wide overhead, close at the horizon, lit from under; quiet between still[0] and still[1]"""
    H, W, px = int(y1 * s.px) + 4, s.W, s.px
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); y, x = Y / px, X / px
    d = np.hypot((x - sun[0]) / 1.9, y - sun[1])
    c = ramp(y + 9 * noise(H, W, (30 * px, 140 * px), seed, 2), [(0, '#5fa3c2'), (90, '#93c5d0'), (170, '#c3dcd0'), (222, '#f0e2ba'), (262, '#f9cf8c'), (300, '#f3a26c')])
    c = mix(c, rgb('#ffe9a6'), .85 * np.exp(-(d / 62) ** 2))
    v = 46 * np.log((y1 + 34 - y) / 34) + .05 * (x - sun[0]) * np.clip((y1 - y) / 200, 0, 1)      # ribs thin out towards the horizon
    big = noise(420, 700, (17, 150), seed + 1, 3); fine = noise(420, 700, (6, 60), seed + 2, 2)
    f = cv2.remap(big + .45 * fine, x * 1.25 + 60, v * 3.2 + 12, 1, borderMode=cv2.BORDER_REFLECT)
    up = cv2.remap(big + .45 * fine, x * 1.25 + 60, v * 3.2 + 12 - 7, 1, borderMode=cv2.BORDER_REFLECT)
    hi = sm((y - still[0] + 14) / 26) * (1 - sm((y - still[1]) / 60))
    m = sm((f - .16 - .10 * hi) / .30) * (1 - .62 * hi)
    body = ramp(y, [(0, '#e3e4da'), (120, '#dfe0d2'), (185, '#f0d3b8'), (238, '#f2b394'), (262, '#e08a80'), (280, '#c66c7c'), (300, '#a8607c')])
    lit = ramp(y, [(0, '#f3ead8'), (150, '#f6dcc0'), (215, '#fbc98c'), (300, '#ffd774')])
    c = mix(mix(c, body, (.92 * m)), lit, (sm((f - up) / .5) * m * .9))
    s.area(box(-2, -2, s.w + 4, y1 + 4), cv2.resize(c, (0, 0), fx=1, fy=1)[:, :], along=-3, mark=1.2, length=30, rough=.09)
    return s.seen(s.C[:int((y1 - 6) * px)]).copy()

def sun(s, x=322, y=293, r=13):
    s.area(oval(x, y, r * 3.4, r * 2.1), '#ffdf8e', rough=.05, soft=11, strength=.75); s.area(oval(x, y, r * 1.5, r * 1.4), '#ffeeb0', rough=.05, soft=3, strength=.8); s.area(oval(x, y, r), '#fffbea', rough=0)
    s.strokes([([(x - a, y - b), (x + c, y - b - .4)], .3, '#f6a36c', .2, 1.3) for a, b, c in ((19, 4, 9), (8, 8, 20))])       # two thin bars of cloud before it

def ribe(s, x=84, y=299, k=1.0):
    """Ribe from the west: the citizens' tower with its flat top, the spire of the Maria tower, the copper roof, red roofs and winter trees"""
    P = lambda q: [(x + a * k, y - b * k) for a, b in q]; far = lambda c: mix(rgb(c), rgb('#d8948a'), .30)
    r = np.random.default_rng(5)
    for i in range(30):                                                        # trees of the town, bare, a brown haze
        a = r.uniform(-74, 92); h = r.uniform(4, 9); s.area(oval(x + a * k, y - h * .45 * k, h * .8 * k, h * .55 * k, 12), far(['#8a6470', '#7a6078', '#94707a'][i % 3]), rough=.2, strength=.85)
    for i in range(22):
        a = r.uniform(-58, 74); w, h = r.uniform(5, 9), r.uniform(2.5, 5)
        s.area(P([(a, 0), (a, h), (a + w, h), (a + w, 0)]), far('#d9b7a4')); s.area(P([(a - .5, h), (a + 1.2, h + 3), (a + w - 1.2, h + 3), (a + w + .5, h)]), far(['#a8483f', '#b65a47', '#8f4650'][i % 3]))
    s.area(P([(-8, 0), (-8, 15), (20, 15), (20, 0)]), far('#c79a7c')); s.area(P([(-9, 14), (-5, 21), (22, 19), (24, 14)]), far('#5f9a88'))   # nave, copper
    s.area(P([(-3, 0), (-3, 14), (2.5, 22), (8, 14), (8, 0)]), far('#d8b08c'), edge=.3)                                                    # west gable
    s.area(P([(-16, 0), (-16, 35), (-4, 35), (-4, 0)]), far('#9a4640'), edge=.4); s.area(P([(-7.2, 0), (-7.2, 35), (-4, 35), (-4, 0)]), far('#d9805c'))
    s.strokes([(P([(-16.6, 35.4), (-3.4, 35.4)]), 1.1 * k, far('#6e3a44'), 1.1 * k)] + [(P([(a, 27), (a, 23)]), 1.1 * k, far('#43304a'), 1.1 * k) for a in (-13, -9.6)] + [(P([(-11, 18), (-11, 14)]), 1.3 * k, far('#43304a'), 1.3 * k)])
    s.area(P([(9, 0), (9, 27), (17, 27), (17, 0)]), far('#c9a07e'), edge=.4); s.area(P([(14.6, 0), (14.6, 27), (17, 27), (17, 0)]), far('#f0c592'))
    s.area(P([(8.6, 27), (13, 42), (17.4, 27)]), far('#6f5468'), edge=.3); s.strokes([(P([(13, 41), (13, 46)]), .8 * k, far('#5a4660'), .3)] + [(P([(a, h), (a, h - 3)]), 1 * k, far('#5a4258'), 1 * k) for a in (11, 14) for h in (24, 17)])
    s.area(P([(27, 0), (27, 17), (28.5, 27), (30, 17), (30, 0)]), far('#5f9a88'))                                                          # the little copper spire over the crossing

def dike(s, y=HOR):
    """seven metres of grass, the sun along its crown; behind it the roofs at the sluice"""
    for a, w, h in ((196, 17, 6), (216, 12, 5), (238, 9, 4)):
        s.area([(a, y), (a, y - 5 - h * .4), (a + w, y - 5 - h * .4), (a + w, y)], '#ecd3b0'); s.area([(a - 1, y - 6 - h * .3), (a + 2, y - 7 - h), (a + w - 2, y - 7 - h), (a + w + 1, y - 6 - h * .3)], '#a84440', edge=.3)
        s.strokes([([(a + w * .3, y - 7 - h), (a + w * .3, y - 10 - h)], 1.6, '#8c4a48', 1.6)])
    top = curve([(-5, y - 3), (60, y - 4), (150, y - 5), (230, y - 4), (300, y - 5), (395, y - 7)], 10)
    s.area(list(top) + [(395, y + 8), (-5, y + 8)], lambda X, Y: mix(mix(rgb('#8b8a52'), rgb('#4f6152'), sm((Y - y + 4) / 8)), rgb('#e8a85c'), .55 * np.exp(-((X - 322) / 46) ** 2) * (1 - sm((Y - y + 4) / 7))), along=70, length=5, rough=.2)
    r = s.rng(4); xs = np.sort(r.uniform(0, 390, 240)); s.strokes([([(x, y - 3 + 9 * k), (x + r.uniform(1, 3), y - 1 + 10 * k)], .7, tone(['#6f7a4e', '#4b5d50', '#8d8a50'][int(r.integers(3))], r.uniform(-.2, .3)), .2) for x, k in zip(xs, r.random(240) ** 1.4)])
    s.line([(-5, y + 2.6), (130, y + 1.8), (260, y + 2.2), (395, y + .4)], .5, '#d9c08a', .5, .8)                          # the gravel road on its berm
    s.line([(p[0], p[1] + .4) for p in top], .5, '#f4c774', 1.3, 1.0)

def flow(x, y, seed=3):
    q = noise(220, 100, (26, 24), seed, 2)
    return q[np.clip((y / 4).astype(int), 0, 219), np.clip((x / 4 + 1).astype(int), 0, 99)]
ZONES = ('#c98f48', '#a8794a', '#8d9268', '#b0573f', '#d9aa58')
def sward(s, shape, y0=None, dens=1.0, seed=1, dark=0.0, edge=None):
    """salt-meadow grass, laid down by the last flood and combed like hair; sea purslane grey-green, glasswort red, in flat patches"""
    r = s.rng(seed); p = np.float32(shape); lo, hi = p.min(0), p.max(0)
    def col(X, Y):
        k = np.clip((Y - HOR) / 260, .05, 2)
        h, w = X.shape
        n1 = noise(h, w, (np.float32(7 + 26 * float(k.mean())) * s.px, 95 * s.px), seed, 2); n2 = noise(h, w, (np.float32(5 + 16 * float(k.mean())) * s.px, 60 * s.px), seed + 9, 2)
        c = mix(np.broadcast_to(rgb(ZONES[0]), (h, w, 3)), rgb(ZONES[1]), sm((n1 + .1) / .7)  * .8)
        c = mix(c, rgb(ZONES[2]), sm((n2 - .45) / .35)  * .75); c = mix(c, rgb(ZONES[3]), sm((-n2 - .62) / .3)  * .72)
        c = mix(c, rgb(ZONES[4]), sm((-n1 - .5) / .5)  * .7)
        return mix(c, rgb('#5c3f52'), dark + .10 * noise(h, w, 30 * s.px, seed + 4, 2).clip(-1, 1))
    s.area(shape, col, along=4, length=12, rough=.12)
    base = s.seen(s.C)
    n = int(dens * (hi[0] - lo[0]) * (hi[1] - lo[1]) / 15)
    y = lo[1] + (hi[1] - lo[1]) * r.random(n) ** 1.0; x = r.uniform(lo[0], hi[0], n); q = np.stack([x, y], 1); q = q[inside(q, p)]; q = q[np.argsort(q[:, 1])]
    a = flow(q[:, 0], q[:, 1] * 1.6, seed) ; L = []
    for (X, Y), t in zip(q, a):
        k = np.clip((Y - HOR) / 260, .07, 1.7); l = (5 + 24 * k) * r.uniform(.6, 1.25)
        ang = -.35 + 1.0 * t; dx, dy = math.cos(ang) * l, -abs(math.sin(ang)) * l * .55 - .1 * l
        c = base[int(np.clip(Y * s.px, 0, s.H - 1)), int(np.clip(X * s.px, 0, s.W - 1))]
        L.append((curve([[X, Y], [X + dx * .5, Y + dy * .9], [X + dx, Y + dy * .75]], 4), .5 + 1.0 * k, tone(c, float(np.clip(r.normal(.06 + .3 * t, .24), -.55, .6))), .15, .7 + 1.1 * k))
    s.strokes(L)

def tufts(s, line, h, seed=2, colours=('#d8ad5e', '#b57f40', '#8f6238', '#8d9268', '#6a4a3c'), n=None, lean=.35, down=False):
    """grass standing along an edge; down=True hangs over it"""
    r = s.rng(seed); p = spaced(np.float32(line), 1.0); L = []
    for _ in range(int(n or len(p) * .9)):
        x, y = p[int(r.integers(len(p)))]; l = h * r.uniform(.45, 1.3) * (1 + .6 * math.sin(x * .11 + seed)); b = r.normal(lean, .45); d = -1 if not down else .8
        L.append((curve([[x, y + 1], [x + b * l * .4, y + d * l * .62], [x + b * l * 1.05, y + d * l * (.95 if not down else 1)]], 5), .4 + h * .045, tone(colours[int(r.integers(len(colours)))], r.uniform(-.3, .35)), .12))
    s.strokes(L)

def creek(s, shape, dawn, y0=HOR, y1=556, seed=8):
    """still tidal water: it gives back the sky that stands over it, near us the blue from high up, far off the gold"""
    m = s.mask(shape); X0, Y0, a = m; h, w = a.shape; px = s.px
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); y, x = (Y + Y0) / px, (X + X0) / px
    t = np.clip((y - y0) / (y1 - y0), 0, 1.1)
    n = noise(h, w, (2.2 * px, 46 * px), seed, 2); n2 = noise(h, w, (6 * px, 90 * px), seed + 1, 2)
    src = (y0 - 12 - 262 * t ** .92 + (2 + 13 * t) * n + 8 * t * n2) * px
    R = cv2.remap(dawn, np.float32(x * px + 4 * px * n2 * t), np.float32(np.clip(src, 0, dawn.shape[0] - 1)), 1, borderMode=cv2.BORDER_REPLICATE)
    R = cv2.GaussianBlur(R, (0, 0), sigmaX=9 * px, sigmaY=.8 * px); R = mix(R, np.broadcast_to(R.mean(1, keepdims=True), R.shape), .45)
    s.area((a, X0 / px, Y0 / px), mix(R, rgb('#fbf0d2'), .16), along=0, length=30, mark=.8, rough=.06)

def bank(s, line, h, seed=4):
    """the cut edge of the marsh over the water: dark mud, roots, grass hanging down, and all of it given back below"""
    p = np.float32(line); lo = [(x, y + h) for x, y in p]
    s.area([(x, y + h - .5) for x, y in p] + [(x, y + h * 1.75 + .8 * math.sin(x * .3)) for x, y in p][::-1], '#7a6474', along=0, rough=.1, soft=.6, strength=.62)
    s.area(list(p) + lo[::-1], lambda X, Y: mix(rgb('#7c5242'), rgb('#3f2f42'), np.clip(.5 + .8 * noise(*X.shape, (3 * s.px, 12 * s.px), seed, 2), 0, 1)), along=80, length=6, rough=.2)
    s.line(lo, .7, '#f7dca2', .7, .8)
    tufts(s, [(x, y + .5) for x, y in p], h * .75, seed + 1, down=True, n=len(spaced(p, 1)) * .55); tufts(s, p, h * .9, seed + 2, n=len(spaced(p, 1)) * .8)

def glitter(s, x, bands, seed=6):
    """the road of the sun on the water, broken by the small waves"""
    r = s.rng(seed); L = []
    for y0, y1 in bands:
        for y in np.arange(y0 + 1.5, y1 - 1, 1.7):
            k = (y - HOR) / 250
            for _ in range(2 + int(2 * r.random())):
                a, l = x + r.normal(0, 6 + 9 * k), r.uniform(3, 8) * (.6 + 1.3 * k); L.append(([(a - l, y), (a, y - .3), (a + l, y + .2)], .2, ['#fffbe6', '#ffe6a4', '#fff2cc'][int(r.integers(3))], .2, .5 + 1.0 * k))
    s.strokes(L)

def pan(s, x, y, w, h, dawn):
    """a salt pan: the shallow pool that stays in the marsh when the tide has gone"""
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False); e = (1 + .07 * np.sin(2 * a + 2.2) + .07 * np.sin(3 * a + .4) + .04 * np.sin(5 * a)) * (np.abs(np.cos(a)) ** 3 + np.abs(np.sin(a)) ** 3) ** (-1 / 3) * .93
    o = lambda k: np.stack([x + (w / 2 + k) * e * np.cos(a), y + (h / 2 + k * .5) * e * np.sin(a)], 1)
    s.area(o(5), '#8a5a4c', along=0, soft=1.5, strength=.7); s.area(o(1.4), '#5b4150', along=0); creek(s, o(0), dawn, y0=HOR, y1=HOR + 2.05 * (y - HOR))
    p = o(2); tufts(s, p[2:19], h * .10, 5); tufts(s, p[21:39], h * .13, 6)

def lahnung(s, pts, h=6, seed=2):
    """a brushwood groyne: two rows of stakes with bundles between, that make the mud settle"""
    r = s.rng(seed); p = spaced(np.float32(pts), 3.4); L = []
    for i, (x, y) in enumerate(p):
        for d, k in ((-1.6, .86), (0, 1)): L.append(([(x + d + r.normal(0, .3), y + d * .5), (x + d + r.normal(0, .5), y + d * .5 - h * k * r.uniform(.75, 1.15))], 1.0, ['#4a3548', '#6b4a48'][i % 2], .8))
        L.append(([(x - 1.8, y - h * .42), (x + 2.2, y - h * .5)], 1.6, ['#8f5f4a', '#a87452'][i % 2], 1.2))
    s.strokes(L)

def shade(s, y0, y1, colour='#5b2f3c', strength=.42):
    """the near ground lies still in the shadow of the night"""
    H = int((y1 - y0) * s.px); t = np.linspace(0, 1, H, dtype=np.float32)[:, None]; m = np.repeat(sm(t + .18 * noise(H, s.W, (30 * s.px, 60 * s.px), 4, 2)) * strength, s.W, 1)
    s.area((np.float32(m), 0, y0), colour, along=20, rough=.2)
