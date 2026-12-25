"""What stands, flies and lies on the foreland: geese, curlew, tide staff, Nora, her tools, reed, sea lavender, letters."""
from marsh import *
from people import A, G
people.pose('sketch', turn=128, hip=(0, 152), spine=(2, 17, 26), neck=16, nod=16, near=A(158, 292, -1, 'pinch', -14), far=A(214, 268, -1, 'hold', -6), nleg=G(160, 36), fleg=G(214, 38, 4))
FLY = ['g1', 'h2', 'g2', 'b1', 'g6', 'h3', 'b3', 'g4', 'h4', 'b2', 'h1', 'g5', 'b4']
LEFT = {'g1', 'g2', 'g4', 'g5', 'g6', 'h1', 'h2', 'h3', 'h4', 't1', 't2', 't3', 't4', 'k1', 'k2'}        # these look to the left in their photographs
_c = {}
def model(n, warm=.16, light=1.0):
    """a cut-out, its colours pulled to those of this morning"""
    if (n, warm, light) not in _c:
        a = cutout(CUT + n + '.png').copy(); L = a[..., :3] @ np.float32([.3, .59, .11])
        if n == 't5': L = np.clip((L - .03) * 1.25, 0, 1) ** .52; a[..., :3] = L[..., None]      # taken against the sun: its white flank is brought back
        g = L[..., None] * .8 + a[..., :3] * .2                              # a barnacle goose is black, white and blue-grey
        a[..., :3] = np.clip(g * light * np.float32([1 + warm * .55, 1, 1 - warm * .75]), 0, 1); _c[n, warm, light] = a
    return _c[n, warm, light]

def goose_flying(s, n, x, y, w, turn=0, right=True):
    s.after(model(n, .06, .86), x - w / 2, y, w, flip=(n in LEFT) == right, turn=turn, tones=6, detail=.8, line=.4, rough=.05, contrast=1.3)

def flock(s, seed=5):
    """twenty-nine of the thirty-four, in three loose strings, the nearest in front; no two alike"""
    r = s.rng(seed); P = []
    for k, (x0, y0, x1, y1, m, w0, w1) in enumerate(((20, 220, 364, 198, 11, 27, 47), (12, 246, 326, 232, 11, 23, 37), (142, 276, 286, 262, 7, 18, 27))):
        for i in range(m):
            t = i / (m - 1); P.append((x0 + (x1 - x0) * t ** 1.1 + r.uniform(-3, 3), y0 + (y1 - y0) * t + (4.5 if i % 2 else -4.5) * (.6 + .5 * t) + r.uniform(-2, 2), w0 + (w1 - w0) * t))
    for i, (x, y, w) in enumerate(sorted(P, key=lambda q: q[2])):
        n = FLY[(i * 5 + i // 13) % 13]; a = model(n, .10, 1.0); goose_flying(s, n, x, y - .32 * w, w * r.uniform(.94, 1.06), turn=r.uniform(-8, 3))

def goose(s, n, x, y, w, right=True):
    """one on the ground, x, y between its feet"""
    a = model(n, .10, 1.05); h = w * a.shape[0] / a.shape[1]
    s.area(oval(x - 6, y - .5, w * .42, w * .055), '#4a3547', soft=1.6, strength=.6, along=0)
    s.after(a, x - w / 2, y - h, w, flip=(n in LEFT) == right, tones=9, detail=.9, line=.5, rough=.08, contrast=1.15)
    tufts(s, [(x - w * .3, y + 3), (x + w * .3, y + 3)], w * .10, seed=int(x), n=int(w * .42))

def curlew(s, x, y, w):
    a = cutout(CUT + 'k1.png'); h = w * a.shape[0] / a.shape[1]
    a = a.copy(); a[..., :3] = np.clip(a[..., :3] * np.float32([.62, .46, .34]), 0, 1); s.after(a, x - w / 2, y - h, w, flip=False, tones=8, detail=.9, line=.5, contrast=1.3, colour=1.2)

def staff(s, x, top, water, w=15, days=3):
    """a tide staff: it counts the days that are left; the water stands at today's and takes one a day"""
    u = (water - top) / (days + .98); n = days + 1
    s.area([(x + w, top + 3), (x + w + 4, top), (x + w + 4, water), (x + w, water)], '#6d4a3c', along=90)                   # the oak pile it is screwed to
    s.area(box(x, top, w, water - top), '#fdf6e2', along=90, rough=.04, edge=.7)
    for i in range(n):
        y = top + i * u; c = '#cf3f3a' if i % 2 == 0 else '#26223a'; e = lambda b, h: box(x + .6, y + b, w * .30, min(h, water - y - b))
        for j in (0, 2, 4):                                                     # the E of every staff in the trade
            if y + j * u / 5 < water: s.area(e(j * u / 5, u / 5), c, rough=.03)
        s.area(box(x + .6, y, 1.6, min(u, water - y)), c, rough=.03)
        s.words(str(i), ('Laila', 700), 16, x + w * .68, y + u * .5 + 5.4, DARK, 'middle')
    s.area([(x - 1.5, top - 4), (x + w + 5, top - 4), (x + w + 5, top + 1), (x - 1.5, top + 1)], '#8a5d44', edge=.5)
    px = s.px; h = int(44 * px); X0, X1, Y = int((x - 8) * px), int((x + w + 13) * px), int(water * px)                       # and once more in the water
    Yy, Xx = np.mgrid[0:h, 0:X1 - X0].astype(np.float32); t = Yy / h; up = s.seen(s.C[Y - h:Y, X0:X1])[::-1].copy()
    q = np.sin(Yy / px * 1.9) + .6 * np.sin(Yy / px * .8 + 1)
    im = cv2.remap(up, np.float32(Xx + q * px * (.5 + 2.4 * t)), Yy, 1, borderMode=cv2.BORDER_REPLICATE)
    al = np.zeros((h, X1 - X0), np.float32); al[:, int(8 * px):int((w + 12) * px)] = 1; al = cv2.remap(al, np.float32(Xx + q * px * (.5 + 2.4 * t)), Yy, 1)
    s.area((al * (.80 - .55 * t) * (np.sin(Yy / px * 1.9 + .8) > -.72), X0 / px, Y / px), mix(im, rgb('#7fa9bd'), .25), along=0, rough=.05)
    s.strokes([([(x - 7, water + .3), (x + w + 11, water + .2)], .9, '#fffbe6', .3)])

def block(s, x, y, w, h):
    """a granite block of the old dike foot, split, with lichen"""
    s.area(oval(x + w * .42, y + 2, w * .62, 9), '#3d2d42', soft=3, strength=.7)
    F = [([(x - 2, y - h + 8), (x + w * .36, y - h + 12), (x + w * .33, y - 2), (x + 4, y - 3), (x - 8, y - 12), (x - 6, y - h * .55)], '#7d6f80'),
         ([(x + w * .36, y - h + 12), (x + w * .78, y - h + 9), (x + w * .74, y - h * .45), (x + w * .8, y), (x + w * .33, y - 2)], '#a08f94'),
         ([(x + w * .78, y - h + 9), (x + w + 6, y - h + 6), (x + w + 9, y - 6), (x + w * .8, y), (x + w * .74, y - h * .45)], '#c7a898'),
         ([(x - 2, y - h + 8), (x + 9, y - h), (x + w * .5, y - h - 4), (x + w + 1, y - h - 1), (x + w + 6, y - h + 6), (x + w * .78, y - h + 9), (x + w * .36, y - h + 12)], '#e6d2bf')]
    r = s.rng(8)
    for i, (f, c) in enumerate(F):
        s.area(f, c, along=(70, 20, 60, 5)[i], length=6, rough=.16, edge=.35); p = np.float32(f); lo, hi = p.min(0), p.max(0); q = np.stack([r.uniform(lo[0], hi[0], 110), r.uniform(lo[1], hi[1], 110)], 1); q = q[inside(q, p)]
        s.strokes([(oval(a, b, r.uniform(.5, 1.7), r.uniform(.4, 1.1), 6), None, tone(c, [-.6, -.35, .45, .6][int(r.integers(4))])) for a, b in q])
    s.strokes([(curve([(x + w * .52, y - h + 11), (x + w * .49, y - h * .6), (x + w * .54, y - h * .3), (x + w * .51, y - 3)], 6), .5, '#4a4058', .3, 1.0)])
    for a, b, c in ((x + 12, y - 16, 5), (x + 21, y - 11, 3.5), (x + w - 16, y - 20, 5), (x + w - 7, y - 26, 3)): s.area(oval(a, b, c, c * .7, 9), '#dba03c', rough=.35)
    tufts(s, [(x - 10, y + 3), (x + w * .5, y + 7), (x + w + 10, y + 2)], 11, seed=4)

def river():
    """the true Ribe River from the sluice to the town, with its old loop, on a page 1 x 1"""
    import pickle
    d = pickle.load(open(HOME + '/make/river.pkl', 'rb')); return [[((x - 250) / 3300, (y + 2300) / 2700) for x, y in l] for l in d]

def nora(s, x, y, h):
    """from behind, on a stone of the dike, drawing what she sees"""
    parts = people.figure('sketch', x, y, h, flip=True, clothes={'coat': '#e2a62f', 'trousers': '#38507a', 'boots': '#2f6b5b', 'beanie': '#b93f42', 'scarf': '#efe0c2', 'length': .2}, hair='braid', hair_colour='#7a4326', build='woman', light=(1, -.6), things=False)
    i = next((i for i, p in enumerate(parts) if not p.get('far') and p['name'].lower() in ('arm', 'sleeve', 'hand', 'upper arm', 'forearm')), len(parts))
    if '-v' in sys.argv: print([(p['name'], bool(p.get('far'))) for p in parts], i)
    u = h / 750; P = lambda q: [(x - a * u, y - b * u) for a, b in q]
    book = [(96, 268), (246, 250), (300, 330), (152, 352)]
    s.person(parts[:i])
    s.area(P([(94, 262), (246, 243), (302, 325), (300, 332), (246, 252), (96, 270)]), '#6b3b36'); s.area(P(book), '#fbf3df', along=10, rough=.05, edge=.6)
    q = lambda a, b: P([(96 + 150 * a + 56 * b, 268 - 18 * a + 84 * b)])[0]     # a on the page across, b up
    W = [w for w in river() if len(w) > 3]
    s.strokes([([q(a, b) for a, b in w], None, '#4f94b8') for w in W] + [([q(a, b) for a, b in w], .55, '#2f6f98', .55) for w in W] + [([q(.05, .90), q(.97, .92)], .7, '#3b3650', .7), ([q(.62, .92), q(.62, 1.0)], 1.2, '#3b3650', 1.0)] + [([q(a, b), q(a + .05, b + .07)], .6, '#a8643c', .4) for a, b in ((.4, .7), (.5, .7), (.6, .69), (.3, .46), (.42, .45), (.55, .44), (.7, .2), (.82, .2), (.55, .14))])
    s.area([q(.70, .02), q(1.04, .0), q(1.05, .09), q(.71, .11)], '#e8c069', edge=.5); s.strokes([([q(.70, .065), q(1.045, .045)], .6, '#a4482f', .6)] + [([q(.72 + .04 * k, .03), q(.72 + .04 * k, .055)], .35, '#3b3650', .35) for k in range(8)])       # the three-edged scale
    s.strokes([(P([(164, 330), (196, 268)]), 1.7, '#2f6b5b', 1.5)]); s.person(parts[i:])
    m = s.mask([p['outline'] for p in parts]); a = m[2]; dx, dy = int(1.8 * s.px), int(.7 * s.px)                      # the low sun runs along her right side
    b = np.zeros_like(a); b[dy:, :-dx] = a[:-dy or None, dx:]; rim = np.clip(a - b, 0, 1) * (a > .5)
    s.area((np.float32(cv2.GaussianBlur(rim, (0, 0), .35 * s.px)) * .8, m[0] / s.px, m[1] / s.px), '#ffdf98', along=80, rough=.15)
    return parts

def bag(s, x, y, k=1.0):
    """her canvas bag, a roll of tracing paper and the folding rule in it"""
    P = lambda q: [(x + a * k, y - b * k) for a, b in q]
    s.area(oval(x + 2, y + 1, 50 * k, 7 * k), '#3a2c44', soft=3, strength=.65)
    s.area(P([(-26, 30), (-58, 60), (-52, 67), (-16, 38)]), '#f3ecd6', along=-42, round=4, edge=.6); s.area(oval(*P([(-55, 63.5)])[0], 3.2 * k, 5.6 * k, turn=-45), '#d8cdb8', edge=.5); s.strokes([(oval(*P([(-55, 63.5)])[0], 1.5 * k, 3 * k, 14, -45), .6, '#7c6a70', .6)])
    s.area(P([(2, 36), (-7, 74), (0, 76), (10, 38)]), '#eec14e', along=80, edge=.6); s.strokes([(P([(-6.6 + 7.4 * j / 9, 73 - 34 * i / 9), (-3 + 7.4 * i / 9 + 0, 74 - 34 * i / 9)]), .5, '#3b3650', .5) for i in range(1, 9) for j in (i,)])
    body = P([(-40, 2), (-43, 20), (-37, 36), (-10, 41), (22, 39), (40, 33), (44, 14), (41, 1), (10, -3)]); s.area(body, '#8d8060', along=8, length=8, round=5, rough=.2, edge=.7)
    s.area(P([(-39, 35), (-10, 41.5), (22, 39.5), (41, 33), (42, 20), (20, 13), (-14, 14), (-42, 21)]), '#a89a72', along=10, length=8, rough=.18, edge=.6)
    for a in (-22, 22): s.area(P([(a - 3, 33), (a + 3, 33), (a + 3.4, 7), (a - 3, 7)]), '#9a5a38', edge=.5); s.area(P([(a - 4, 14), (a + 4.4, 14), (a + 4.4, 9), (a - 4, 9)]), '#ecc876', edge=.5)
    s.strokes([(curve(P([(38, 30), (56, 16), (48, -2), (22, -8), (-8, -6)]), 10), 3.6 * k, '#9a5a38', 3.4 * k), (curve(P([(38, 31), (57, 16.6), (49, -1), (22, -6.6), (-8, -4.6)]), 10), .5, '#d99a68', .5)])
    tufts(s, P([(-46, -4), (46, -6)]), 9, seed=6)

def cup(s, x, y, k=1.0):
    """the lid of the flask, coffee in it, steam"""
    s.area(oval(x + 1, y + 1, 11 * k, 3 * k), '#4a4058', strength=.6, soft=1); s.area([(x - 8 * k, y - 13 * k), (x + 8 * k, y - 13 * k), (x + 6.4 * k, y), (x - 6.4 * k, y)], '#4f8a86', along=85, round=5, edge=.6)
    s.area(oval(x, y - 13 * k, 8 * k, 2.6 * k), '#dfe6dc', edge=.4); s.area(oval(x, y - 12.6 * k, 6.4 * k, 1.8 * k), '#5a3226')
    s.strokes([(curve([(x + a, y - 16 * k), (x + a + 5, y - 25 * k), (x + a - 3, y - 35 * k), (x + a + 4 + b, y - 47 * k)], 8), .5, '#fff4dc', .2, 1.7) for a, b in ((-3, 0), (2, 4))])

def reed(s, x, y, h, lean=.16, seed=1, bent=False):
    """one stalk of last summer's reed: straw, its dead blades torn to the lee, the plume hanging to one side"""
    r = s.rng(seed); X = x + lean * h; c = ['#e3bd74', '#cfa05a', '#dcb06a', '#b98a4c'][seed % 4]
    st = curve([(x, y), (x + lean * h * .25, y - h * .5), (X, y - h)], 16); L = [(st, h * .010 + .9, c, h * .005 + .5), (st + [h * .005 + .5, 0], .7, '#5a3238', .4)]
    for t in r.uniform(.2, .82, 3 + seed % 3):
        a = st[int(t * (len(st) - 1))]; l = h * r.uniform(.14, .26); d = 1 if r.random() < .82 else -1
        L.append((curve([a, a + [d * l * .5, -l * .42], a + [d * l * 1.0, -l * r.uniform(-.15, .35)]], 8), h * .005 + .3, tone(mix(rgb(c), rgb('#9a6a48'), r.random() * .6), r.uniform(-.2, .3)), .1, h * .02 + .9))
    top = st[-1]; ax = curve([top - (st[-1] - st[-4]) * .1, top + [h * .05, -h * .055], top + [h * .13, -h * .045]], 14)
    for i in range(58):
        a = ax[int(r.integers(len(ax)))]; k = 1 - .6 * np.linalg.norm(a - top) / (h * .14); l = h * .062 * k * r.uniform(.5, 1.2); L.append((curve([a, a + [l * .55, l * .05], a + [l * .95, l * r.uniform(.3, .75)]], 4), .3, tone(['#7a4a44', '#9a6450', '#5e3a40'][int(r.integers(3))], r.uniform(-.1, .5)), .15, .8 + h * .006))
    s.strokes(L)

def thicket(s, x0, x1, y0, y1, seed=3):
    """the dark at the foot of the reed: last year's blades, broken and wet"""
    r = s.rng(seed); s.area([(x0, y0 + 16), (x0 + 30, y0), (x0 + 66, y0 + 22), (x1 - 10, y0 + 50), (x1 + 14, y1), (x0, y1)], '#6b3d3a', along=-70, length=14, rough=.3, soft=9, strength=.72); L = []
    for i in range(330):
        t = r.random(); x = x0 + (x1 - x0) * t; y = y0 + 34 + 60 * t ** 1.4 + (y1 - y0 - 30) * r.random(); l = r.uniform(14, 34); b = r.normal(.35, .5)
        L.append((curve([(x, y), (x + b * l * .4, y - l * .7), (x + b * l, y - l * .9)], 5), 1.2, tone(['#8f5a3c', '#5a3440', '#b5834a', '#74503c'][int(r.integers(4))], r.uniform(-.3, .2)), .2))
    s.strokes(L)

def lavender(s, x, y, h, seed=1):
    """sea lavender gone brown: a leafless candelabra, its dry calyces still pale mauve"""
    r = s.rng(seed); L = []; D = []
    def grow(a, ang, l, w, k):
        b = a + np.float32([math.cos(ang), math.sin(ang)]) * l; m = (a + b) / 2 + np.float32([r.normal(0, l * .06), 0])
        L.append((curve([a, m, b], 5), w, tone('#7d4a36', r.uniform(-.2, .2)), w * .7))
        if k == 0:
            for j in range(7):
                q = b + np.float32([math.cos(ang), math.sin(ang)]) * (j - 4) * l * .13 + r.normal(0, .5, 2); D.append(([q, q + [r.uniform(-1.6, 1.6), -h * .028]], h * .021, ['#b08a94', '#8c6478', '#d9bdae', '#74505e'][int(r.integers(4))], h * .012))
            return
        for d in (-.62, -.12, .5)[:3 if k > 1 else 2 + int(r.random() > .4)]: grow(b, ang + d * r.uniform(.7, 1.2), l * r.uniform(.55, .8), w * .72, k - 1)
    grow(np.float32([x, y]), -math.pi / 2 + r.normal(0, .12), h * .34, h * .016 + .35, 3); s.strokes(L + D)

F1, F2 = ('Laila', 600), ('Laila', 500)
def words(s, tasks):
    s.words('Where next,', ('Laila', 700), 55, 17, 88, DARK); s.words('Nora?', ('Laila', 700), 55, 17, 140, DARK)
    s.words('Draw the schoolyard for Hamburg.', F1, 20.3, 18, 167, DARK)
    for (a, b), (x, y, z) in zip(tasks, ((34, 351, 18.3), (20, 431, 18.5), (18, 521, 18.7))): s.words(a, F1, 19.6, x, y, DARK); s.words(b, F2, 14.3, x, y + z, DARK)
