"""The terrace itself, what lies beyond its railing, and the things that stand about: door, step, drainpipe, can."""
import numpy as np
from core import unit, TS
PI = np.pi
WHITE = ('#fffbf0', '#fbeedb', '#aab1dc'); IRON = ('#6f8a94', '#2c434d', '#1c2a38'); GREEN = ('#79b8a6', '#33857c', '#1f5660'); TILE = ('#eda16c', '#d8814f', '#8f5765')
def floor(sc, x1, ystep, ynear, tile=.30, drop=.17):
    """burnt clay tiles; one step down towards the house"""
    p = sc.pieces(1, 'floor', '#f7b27c', '#e6925c', '#a96474', 0, par=(tile, .007, 0, 0)); sc.sheet((0, 0, 0), (x1, 0, 0), (0, ystep, 0), p, 40, 40)
    n = int(x1 / tile) + 1; b = sc.pieces(n, 'tileband', '#f6b27e', '#e08d58', '#9a5f68', .8, par=(0, 0, 0, 0), rng=np.random.default_rng(3), var=.05)
    for k in range(n): sc.box((k * tile + .003, ystep - .002, -.032), ((k + 1) * tile - .003, ystep + .024, .004), int(b + k), 'YZ')  # the nosing, tile by tile
    w = sc.pieces(1, 'wall', '#fff8ea', '#f3e4d4', '#a3a8d3', .7); sc.sheet((x1, ystep, -.032), (-x1, 0, 0), (0, 0, -drop + .032), w, n=(0, 1, 0))
    q = sc.pieces(1, 'floor', '#f3aa78', '#e08c5a', '#a96676', 0, par=(tile, .007, 0, 0)); sc.sheet((0, ystep, -drop), (x1, 0, 0), (0, ynear - ystep, 0), q, 40, 40)
def westwall(sc, y0, y1, zt, door=None, z0=0., room=True, r=None, open_=True, step=None):
    """the wall of the house, whitewashed over and over; the door in it as (y from, y to, height)"""
    bm = lambda i, j: .006 * np.sin(i * 23 + 3 * np.sin(j * 7)) * np.sin(j * 17 + 2 * np.sin(i * 9)); w = sc.pieces(1, 'wall', *WHITE, 1.); uv = lambda a, b, c, d: ((a, b), (c, d)); parts = [(y0, y1, z0, zt)] if door is None else [(y0, door[0], z0, zt), (door[0], door[1], door[2], zt), (door[1], y1, z0, zt)]
    for a, b, c, d in parts: sc.sheet((0, a, c), (0, b - a, 0), (0, 0, d - c), w, 60, 60, uv=((a, c), (b, d)), n=(1, 0, 0), bump=None)
    sc.sheet((0, y0, z0), (-.32, 0, 0), (0, 0, zt - z0), w, n=(0, -1, 0)); sc.sheet((-.32, y0, zt), (.32, 0, 0), (0, y1 - y0, 0), w, n=(0, 0, 1))
    if step is not None: sc.sheet((0, step, z0 - .20), (0, y1 - step, 0), (0, 0, .21), w, 40, 2, uv=((step, z0 - .20), (y1, z0 + .01)), n=(1, 0, 0))
    n = int((y1 - y0 + .1) / .17); c = sc.pieces(n, 'clay', '#f0b184', '#d58a5c', '#8e5660', .8, par=(.6, 0, 1, 1), rng=r, var=.07)
    for k in range(n):  # the coping: a row of curved tiles across the wall
        y = y0 - .06 + k * .17; a = np.linspace(0, PI, 9); X = np.linspace(-.40, .085, 3); V = np.stack([np.broadcast_to(X[:, None], (3, 9)), y + .088 + .088 * np.cos(a)[None] * np.ones((3, 1)), zt + .055 * np.sin(a)[None] + .02 - .05 * (X[:, None] + .4)], -1); N = np.broadcast_to(np.stack([0 * a, np.cos(a), np.sin(a)], -1), V.shape); sc.grids(V[None], np.stack(np.broadcast_arrays(a[None] / PI, X[:, None]), -1)[None], N[None], np.array([c + k])); sc.sheet((.085, y, zt + .0), (0, .176, 0), (0, 0, .03), c + k, n=(1, 0, 0))
    if door is None: return
    a, b, h = door; dp = .16; rv = sc.pieces(3, 'wall', *WHITE, .9); sc.sheet((0, a, z0), (-dp, 0, 0), (0, 0, h - z0), rv, n=(0, 1, 0)); sc.sheet((-dp, b, z0), (dp, 0, 0), (0, 0, h - z0), rv + 1, n=(0, -1, 0)); sc.sheet((0, a, h), (-dp, 0, 0), (0, b - a, 0), rv + 2, n=(0, 0, -1))
    fr = lambda lw=.8: sc.pieces(1, 'wood', *GREEN, lw, par=(.55, 0, 0, 0)); x = -dp; m = (a + b) / 2; g = []
    s = sc.pieces(1, 'clay', '#f3c39a', '#dd9a6c', '#946070', .8, par=(.4, 0, 1, 1)); sc.box((-dp - .1, a, z0), (.05, b, z0 + .03), s, 'XZYy')
    sc.box((x - .05, a, z0 + .03), (x + .02, a + .05, h), fr(), 'XYy'); sc.box((x - .05, b - .05, z0 + .03), (x + .02, b, h), fr(), 'Xy'); sc.box((x - .05, a, h - .05), (x + .02, b, h), fr(), 'Xz')
    for q0, q1 in ((a + .05, m - .002), (m + .002, b - .05))[:1 if open_ else 2]:   # two leaves, each three panes over a wooden foot
        st = .065; sc.box((x - .02, q0, z0 + .04), (x + .03, q0 + st, h - .05), fr(), 'XY'); sc.box((x - .02, q1 - st, z0 + .04), (x + .03, q1, h - .05), fr(), 'XYy'); zz = [z0 + .04, z0 + .42, h - .05 - .07]
        for i, z in enumerate(zz): sc.box((x - .02, q0 + st, z), (x + .025, q1 - st, z + (.07 if i != 1 else .05)), fr(.7), 'XZz')
        pn = fr(.7); sc.box((x - .02, q0 + st, z0 + .11), (x + .005, q1 - st, z0 + .42), pn, 'X'); sc.box((x - .02, q0 + st + .04, z0 + .16), (x + .016, q1 - st - .04, z0 + .37), fr(.6), 'XZ'); g.append((x + .004, q0 + st, z0 + .46, q1 - st, h - .12))
    if open_:  # the other leaf stands open, turned into the room
        y = b - .06; q0, q1 = x - .02, x - .02 - (m - a - .05); sc.box((q1, y - .02, z0 + .04), (q0, y + .025, z0 + .42), fr(), 'Xy'); sc.box((q1, y - .02, h - .12), (q0, y + .025, h - .05), fr(), 'Xy'); sc.box((q0 - .065, y - .02, z0 + .04), (q0, y + .025, h - .05), fr(), 'Xy'); sc.box((q1, y - .02, z0 + .04), (q1 + .065, y + .025, h - .05), fr(), 'Xy')
    hd = sc.pieces(1, 'iron', '#fff0b0', '#c89b3c', '#5e4632', .7, par=(.2, 0, 0, 0)); sc.tube([(x + .03, m - .035, z0 + 1.03), (x + .075, m - .035, z0 + 1.03), (x + .075, m - .10, z0 + 1.02)], .010, hd, 8)
    if room:
        f = sc.pieces(1, 'floor', '#e2a878', '#cd8a5c', '#6d4a58', 0, par=(.30, .006, 0, 0)); sc.sheet((-4.0, a - 2.2, z0), (4.0 - dp, 0, 0), (0, b - a + 4.4, 0), f, 20, 20); q = sc.pieces(4, 'room', '#8b7f86', '#77707f', '#4b4a60', .5)
        sc.sheet((-2.6, a - 2.2, z0), (0, b - a + 4.4, 0), (0, 0, 3), q, n=(1, 0, 0)); sc.sheet((-2.6, a - 1.7, z0), (2.4, 0, 0), (0, 0, 3), q + 1, n=(0, 1, 0)); sc.sheet((-2.6, a - 2.2, z0 + 2.75), (2.44, 0, 0), (0, b - a + 4.4, 0), q + 3, n=(0, 0, -1)); g_ = sc.pieces(2, 'wood', '#a06a48', '#7a4c38', '#48303a', .6, par=(0, 0, 0, 0)); sc.box((-2.58, a - .6, z0 + 1.15), (-2.55, a + .25, z0 + 1.75), g_, 'X'); q2 = sc.pieces(1, 'plain', '#d8c7a4', '#c9b48e', '#8c8294', .4); sc.box((-2.55, a - .54, z0 + 1.21), (-2.54, a + .19, z0 + 1.69), q2, 'X')
    return g
def drainpipe(sc, at, zt, r=.045, z0=0.):
    x, y = at; p = sc.pieces(1, 'iron', '#d5e2e6', '#93a9b6', '#56647f', 1., par=(.16, 0, 0, 0)); sc.tube([(x, y, z0 + .16), (x, y, zt - .22), (x - .01, y, zt - .12), (x - .05, y, zt - .02), (x - .07, y, zt + .05)], r, p, 14); sc.tube([(x, y, z0 + .20), (x + .01, y, z0 + .12), (x + .08, y, z0 + .055), (x + .15, y, z0 + .04)], r, sc.pieces(1, 'iron', '#d5e2e6', '#93a9b6', '#56647f', .9, par=(.16, 0, 0, 0)), 14)
    for z in np.arange(z0 + .55, zt - .3, .95): sc.lathe([(r * 1.02, -.016), (r * 1.28, -.014), (r * 1.28, .014), (r * 1.02, .016)], (x, y, z), sc.pieces(1, 'iron', '#c2d2d8', '#7f95a4', '#4a5872', .7, par=(.16, 0, 0, 0)), 16)
def parapet(sc, x1, h=.55, th=.24, rail=1.04, r=None, zlow=-1.2):
    """low wall, a coping of flat tiles, and an iron railing in it"""
    w = sc.pieces(2, 'wall', '#fffbf0', '#fbeedb', '#b4bae2', .8); sc.sheet((0, 0, -.04), (x1, 0, 0), (0, 0, h + .04), w, uv=((9, -.04), (9 + x1, h)), n=(0, 1, 0)); n = int(x1 / .30) + 1; c = sc.pieces(n, 'tileband', '#f4ae7b', '#df8b58', '#96606c', .7, rng=r, var=.05)
    for k in range(n): sc.box((k * .30 + .002, -th - .03, h), (k * .30 + .297, .035, h + .032), int(c + k), 'YZ')
    i = lambda lw=.7: sc.pieces(1, 'iron', *IRON, lw, par=(.2, 0, 0, 0)); y = -th / 2
    sc.box((0, y - .022, rail - .012), (x1, y + .022, rail + .006), i(.8), 'YZz'); sc.box((0, y - .011, h + .09), (x1, y + .011, h + .105), i(.6), 'YZ')
    for k, x in enumerate(np.arange(.08, x1, .115)):
        q = i(.55); s = .0075
        if k % 10 == 5: s = .014
        sc.box((x - s, y - s, h + .03), (x + s, y + s, rail - .012), q, 'YXx')
        if k % 10 != 5 and k % 2 == 0: sc.lathe([(.001, -.022), (.017, -.008), (.017, .008), (.001, .022)], (x, y, (h + rail) / 2 + .03), i(.5), 8)
def ring(sc, x, y, z, R):  # the iron hoop that holds a pot at the railing
    q = sc.pieces(1, 'iron', *IRON, .7, par=(.2, 0, 0, 0)); a = np.linspace(0, 2 * PI, 25); sc.tube(np.stack([x + R * np.cos(a), y + R * np.sin(a), 0 * a + z], -1), .007, q, 6)
    for s in (-1, 1): sc.tube([(x + s * R * .8, y - R * .5, z), (x + s * R * .8, -.10, z + .02), (x + s * R * .8, -.115, z + .05)], .006, q, 6)
def can(sc, at, rot, fill=1., r=None, s=1.):
    """an enamelled watering can: oval body, long spout with its rose, one bow from front to back"""
    c, S = np.cos(rot), np.sin(rot); at = np.array(at, float); C = ('#7fc0ee', '#2f7fcb', '#1c4a8c'); tr = lambda p: at + np.stack([p[..., 0] * c - p[..., 1] * S, p[..., 0] * S + p[..., 1] * c, p[..., 2]], -1) * s
    b = lambda lw=1.2, k=.9: sc.pieces(1, 'enamel', *C, lw, par=(k, 0, 0, 0)); a = np.linspace(0, 2 * PI, 41); g = sc.grids
    def oval(prof, pid, flip=1, ex=1.16, ey=.80):
        p = np.asarray(prof, float); d = np.gradient(p, axis=0); X, Y = p[:, :1] * np.cos(a) * ex, p[:, :1] * np.sin(a) * ey; V = tr(np.stack([X, Y, np.broadcast_to(p[:, 1:2], X.shape)], -1)); n = np.stack([d[:, 1:2] * np.cos(a) / ex, d[:, 1:2] * np.sin(a) / ey, -d[:, :1] * np.ones_like(a)], -1) * flip; n = unit(n); N = np.stack([n[..., 0] * c - n[..., 1] * S, n[..., 0] * S + n[..., 1] * c, n[..., 2]], -1); g(V[None], np.stack(np.broadcast_arrays(a[None] / (2 * PI), p[:, 1:2] * 3), -1)[None], N[None], np.array([pid]))
    oval([(.118, 0), (.128, .012), (.128, .235), (.124, .245)], b()); oval([(.129, .012), (.133, .018), (.129, .024)], b(.6)); oval([(.129, .222), (.134, .231), (.130, .242), (.122, .246)], b(.8)); oval([(.122, .246), (.118, .20)], sc.pieces(1, 'enamel', '#d5e8f4', '#9dbfdc', '#41608f', .6), -1)
    wtr = sc.pieces(1, 'water', '#d8ecfa', '#8fb9de', '#33557f', .7); k = np.linspace(0, 1, 4)[:, None]; V = np.stack([k * .119 * 1.16 * np.cos(a), k * .119 * .80 * np.sin(a), 0 * k * a + .205 + .024 * fill], -1); g(tr(V)[None], np.stack([V[..., 0], V[..., 1]], -1)[None] * 3, np.broadcast_to([0, 0, 1.], V.shape)[None], np.array([wtr]))
    sp = np.array([[.135, 0, .055], [.20, 0, .10], [.29, 0, .20], [.365, 0, .285], [.395, 0, .315]]); sc.tube(tr(sp), np.array([.030, .024, .018, .014, .014]) * s, b(1.1), 14); d = unit(sp[-1] - sp[-2]); e = tr(sp[-1:])[0]; dw = np.array([d[0] * c, d[0] * S, d[2]])
    u = unit(np.cross(dw, [0, 0, 1])); v = np.cross(u, dw)  # the rose
    pr = np.array([(.014, 0), (.040, .035), (.044, .042)]) * s; V = e + pr[:, 1][:, None, None] * dw + pr[:, 0][:, None, None] * (np.cos(a)[None, :, None] * u + np.sin(a)[None, :, None] * v); N = np.broadcast_to(np.cos(a)[None, :, None] * u + np.sin(a)[None, :, None] * v, V.shape); g(V[None], np.zeros((1,) + V.shape[:2] + (2,)), N[None], np.array([b(1.)]))
    k = np.linspace(0, 1, 4); V = e + .042 * s * dw + (k[:, None, None] * .044 * s) * (np.cos(a)[None, :, None] * u + np.sin(a)[None, :, None] * v) + dw * (.010 * s * (1 - k[:, None, None] ** 2)); g(V[None], np.zeros((1,) + V.shape[:2] + (2,)), np.broadcast_to(dw, V.shape)[None], np.array([sc.pieces(1, 'enamel', '#fff2c4', '#d9b36a', '#7a5a48', .9)]))
    h = np.linspace(0, 1, 30)[:, None]; P0, P1, P2, P3 = [np.array(q) for q in ((.105, 0, .240), (.10, 0, .47), (-.24, 0, .47), (-.150, 0, .10))]; bow = P0 * (1 - h) ** 3 + 3 * P1 * h * (1 - h) ** 2 + 3 * P2 * h ** 2 * (1 - h) + P3 * h ** 3; sc.tube(tr(bow), .0095 * s, b(1.), 9); sc.tube(tr(np.array([[.128, 0, .20], [.22, 0, .19], [.265, 0, .175]])), .0045 * s, b(.7), 6)
def empty_pot(sc, at, r, R=.135, H=.225):
    from plants import pot
    x, y, z = at; C = ('#f6b98c', '#dc8a59', '#93545a'); p = sc.pieces(1, 'clay', *C, 1.2, par=(.35, 0, 1, 1)); hr = H * .2; sc.lathe([(R * .66, 0), (R * .87, H - hr), (R * .87, H - hr + .002), (R * .985, H - hr + .004), (R, H - .012), (R * .985, H)], (x, y, z), p, wob=.005); t = R * .1
    sc.lathe([(R * .985, H), (R * .97, H + .003), (R - t, H)], (x, y, z), sc.pieces(1, 'clay', *C, .9, par=(.3, 0, 1, 1))); sc.lathe([(R - t, H), (R * .80, H - hr), (R * .60, .02)], (x, y, z), sc.pieces(1, 'clay', '#efae80', '#d58a5e', '#8e5058', .8, par=(0, 0, 1, 1)), flip=True); sc.disc((x, y, z + .02), R * .61, sc.pieces(1, 'clay', '#d98c5e', '#c27a55', '#8a4d56', 0, par=(0, 0, 1, 1))); sc.disc((x, y, z + .022), .016, sc.pieces(1, 'dark', '#2a1a22', '#2a1a22', '#1b1018', 0))
def ledge(sc, w0, w1, h, zlow, r, depth=.30):
    """the low wall of the stair by which one comes up, in its own measures: x along it, y towards us; whitewashed, flat tiles on top"""
    w = sc.pieces(1, 'wall', '#fffbf0', '#fbeedb', '#ccd1ee', .8, par=(h, 0, 0, 0)); sc.sheet((w0, 0, zlow), (w1 - w0, 0, 0), (0, 0, h - zlow), w, 30, 30, uv=((w0 + 20, zlow), (w1 + 20, h)), n=(0, 1, 0)); t = .245; n = int((w1 - w0) / t) + 1; c = sc.pieces(n, 'tileband', '#f6b482', '#e29260', '#a06a78', 1., rng=r, var=.045)
    for k in range(n): d = r.normal(0, .002); sc.box((w0 + k * t + .003, -depth, h), (w0 + (k + 1) * t - .003, .035 + d, h + .034), int(c + k), 'YZX')
def shortrail(sc, x0, x1, y, z, h=.26):
    """the last piece of the railing: bars, a hand rail, and the curl in which it ends"""
    q = lambda lw=.9: sc.pieces(1, 'iron', *IRON, lw, par=(.2, 0, 0, 0)); t = np.linspace(0, 1, 44); a = t * 2 * PI * 1.5; R = .058 * (1 - .74 * t); curl = np.stack([x0 - R * np.sin(a), 0 * a + y, z + h - .058 + R * np.cos(a)], -1)
    sc.tube(np.r_[[[x1, y, z + h], [(x0 + x1) / 2, y, z + h], [x0 + .02, y, z + h]], curl], np.r_[[.0105] * 3, np.linspace(.0105, .0065, 44)], q(1.), 9)
    for k, x in enumerate(np.arange(x0 + .05, x1, .125)): sc.tube([(x, y, z + .02), (x, y, z + h - .008)], .0085 if k else .012, q(.8), 7); sc.lathe([(.002, .0), (.016, .001), (.016, .006), (.009, .010)], (x, y, z + .001), q(.6), 12)
def tools(sc, x, y, z, r):
    """a hand fork's cousin: the trowel, and a ball of garden twine"""
    w = sc.pieces(1, 'wood', '#e0a86a', '#c4834a', '#7d5058', .8, par=(0, 0, 0, 0)); a = np.array([.96, -.28, 0]); b = np.array([.28, .96, 0]); o = np.array([x, y, z + .014]); sc.tube([o, o + a * .05, o + a * .10], [.012, .0145, .011], w, 9); m = lambda lw=.8: sc.pieces(1, 'iron', '#dfe8ee', '#9fb2c0', '#5c6a84', lw, par=(.3, 0, 0, 0)); sc.tube([o + a * .10, o + a * .13 + [0, 0, .012], o + a * .155 + [0, 0, .002]], .0045, m(), 7); sc.blades((o + a * .15)[None], a, [0, 0, 1], .135, .062, lambda t: np.clip(np.minimum(1, .55 + t * 3) * (1 - np.clip((t - .45) / .55, 0, 1) ** 2) ** .5, .02, 1), m(1.), fold=.30, ns=14, nx=5)
    c = np.array([x + .36, y - .03, z + .036]); g = np.linspace(0, PI, 14); sc.lathe(np.stack([.036 * np.sin(g) + .0004, -.036 * np.cos(g)], -1), c, sc.pieces(1, 'cloth', '#f1d9a4', '#d8b577', '#8b6f74', .9, par=(5, 60, 0, 0)), 26)
    for k in range(7): q = np.linspace(0, 2 * PI, 40); u = unit(r.normal(size=3)); v = unit(np.cross(u, r.normal(size=3))); sc.tube(c + .0368 * (np.cos(q)[:, None] * u + np.sin(q)[:, None] * v), .0016, sc.pieces(1, 'cloth', '#fbe9bd', '#e3c388', '#94777a', .35, par=(5, 60, 0, 0)), 4)
    q = np.linspace(0, 1, 40); sc.tube(np.stack([c[0] - .03 - .20 * q, c[1] + .03 + .05 * np.sin(q * 7) + .03 * q, 0 * q + z + .003], -1), .0020, sc.pieces(1, 'cloth', '#fbe9bd', '#e3c388', '#94777a', .5, par=(5, 60, 0, 0)), 4)
# ---- far off
def ground(x, y):  # height of the land in metres, 0 is the terrace floor
    d = -y; h = -9 - 20 * (1 - np.exp(-np.clip(d - 8, 0, 1e9) / 55)); hill = lambda cx, cy, a, sx, sy: a * np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    return h + hill(-58, -255, 50, 62, 70) + hill(-150, -330, 26, 80, 90) + hill(70, -430, 40, 110, 110) + hill(-60, -900, 66, 330, 260) + hill(330, -800, 52, 260, 260) + 1.2 * np.sin(x * .11) * np.sin(y * .09)
def far(sc, r, dens=1.):
    X, Y = np.meshgrid(np.linspace(-900, 1100, 150), -np.concatenate([np.linspace(6, 60, 20), np.linspace(66, 520, 90), np.linspace(540, 2600, 40)])); Z = ground(X, Y); V = np.stack([X, Y, Z], -1); gy, gx = np.gradient(Z, axis=0) / np.gradient(Y, axis=0), np.gradient(Z, axis=1) / np.gradient(X, axis=1); N = unit(np.stack([-gx, -gy, np.ones_like(Z)], -1))
    p = sc.pieces(1, 'hill', '#b9cc78', '#8db565', '#4f7a6c', .7, lc='#4d6a78', par=(.030, 1, .10, 1)); sc.grids(V[None], np.stack([X, Y], -1)[None] * 0 + np.stack([X, Y], -1)[None], N[None], np.array([p]))
    for k, (d, hh, a, b, c, hz) in enumerate([(5200, 250, '#a9c3cf', '#93b1c8', '#7c9bbd', .35), (11000, 640, '#b3cbe2', '#a3bddd', '#8facd4', .55)]):  # two ranges, paler as they go
        x = np.linspace(-9000, 9000, 260) * (d / 5200); z = hh * (.42 + .30 * np.sin(x / d * 5.1 + k * 2) + .20 * np.sin(x / d * 11 + 1 + k) + .12 * np.sin(x / d * 23 + 2 * k)) + np.cumsum(r.normal(0, 1, 260)) * hh * .012; z = np.maximum(z, 5); s = np.linspace(0, 1, 9)[:, None]; V = np.stack([np.broadcast_to(x, (9, 260)), -d + 900 * s * np.ones((1, 260)) * (1 - s) * 0 - d * .2 * (s - 1) * 0 + 0 * s * x, z * s - 40 * (1 - s)], -1); n = np.stack([.5 * np.sin(x / d * 40) * np.ones((9, 1)), .2 + 0 * V[..., 0], .8 + 0 * V[..., 0]], -1); sc.grids(V[None], np.stack(np.broadcast_arrays(x[None] / d, s), -1)[None], unit(n)[None], np.array([sc.pieces(1, 'hill', a, b, c, .55, lc='#6d8cb0', par=(.0010, .10, hz, 1))]))
def silhouettes(sc):
    """trees as they stand against a slope: umbrella pine, cypress, olive, palm"""
    import cv2
    r = np.random.default_rng(12); g = np.linspace(0, 1, TS); X, Y = np.meshgrid(g, g); nz = lambda s, q: cv2.resize(np.random.default_rng(q).random((s, s)).astype(np.float32), (TS, TS), interpolation=cv2.INTER_CUBIC)
    for k in range(3): n = (nz(9, k) - .5) * .5 + (nz(26, k + 9) - .5) * .5; m = (((X - .5) / .46) ** 2 + ((Y - .74) / .20) ** 2 + n * 1.3 < .86) & (Y > .58 + .1 * n); m |= (np.abs(X - .5 - .05 * np.sin(Y * 5 + k)) < .022) & (Y < .7); m |= np.abs(X - .5 - (Y - .4) * .45) * (Y > .4) + (Y <= .4) + (Y > .72) < .016; sc.cut.add(f'pine{k}', (m * 255).astype(np.uint8))
    for k in range(2): n = (nz(14, 30 + k) - .5) * .5 + (nz(40, 40 + k) - .5) * .4; m = np.abs(X - .5) < (.17 * np.sin(PI * np.clip(Y, 0, 1) ** .7) ** .6) * (1 + n * 1.1); sc.cut.add(f'cypress{k}', (m * 255).astype(np.uint8))
    for k in range(4): n = (nz(7, 50 + k) - .5) * .9 + (nz(22, 60 + k) - .5) * .7; m = (((X - .5) / .45) ** 2 + ((Y - .55) / .36) ** 2 + n < .72); m |= (np.abs(X - .5) < .035) & (Y < .4); sc.cut.add(f'olive{k}', (m * 255).astype(np.uint8))
    m = np.zeros((TS, TS), np.uint8); cv2.polylines(m, [np.array([[128, 2], [124, 90], [128, 176]])], False, 255, 9)
    for a in np.linspace(-.5, PI + .5, 15): t = np.linspace(0, 1, 12); x = 128 + np.cos(a) * 95 * t; y = 178 + np.sin(a) * 66 * t - 62 * t ** 2.2; cv2.polylines(m, [np.stack([x, y], -1).round().astype(np.int32)], False, 255, 7)
    sc.cut.add('palm0', m)
def trees(sc, P, kinds, size, r, haze=0.):
    n = len(P); f = unit(sc.eye - P); f[:, 2] = 0; f = unit(f); C = dict(pine=('#7fa35a', '#4c7a4c', '#2b5350'), cypress=('#5f8a58', '#37654a', '#23484a'), olive=('#bccaa0', '#8ca382', '#546f70'), palm=('#9db866', '#5f8a4e', '#36584c'))
    for k in sorted(set(kinds)):
        s = np.array([q == k for q in kinds]); m = s.sum(); nm = [x for x in sc.cut.n if x.startswith(k)]; tx = np.array([sc.cut.n[nm[i % len(nm)]] for i in range(m)]); c = [np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255 * (1 - haze) + haze * np.array([.70, .78, .88]) for h in C[k]]; i = sc.pieces(m, 'leaf', *c, .5, lc='#33504f', par=(0, 0, 0, 0), rng=r, var=.07); L = size[s]; ms = unit(f[s] * .5 + np.array([.55, 0, .6])); sc.blades(P[s] - [0, 0, .3], np.array([[0, 0, 1.]] * m), f[s], L, L * (.8 if k != 'cypress' else 1.), lambda t: np.ones_like(t), i + np.arange(m), ns=2, tex=tx, mass=ms, massw=.8)
def house(sc, x, y, w, d, h, rot, r, flat, near=False, haze=0., z=None):
    """one house of the town: whitewashed walls, a tiled or a flat roof, its windows, a door, a chimney"""
    z = ground(x, y) - 1.5 if z is None else z; c, s = np.cos(rot), np.sin(rot); Rm = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); o = np.array([x, y, z]); T = lambda p: o + np.asarray(p, float) @ Rm.T; D = lambda v: np.asarray(v, float) @ Rm.T; hz = lambda q: tuple(np.array([int(k[i:i + 2], 16) for i in (1, 3, 5)]) / 255 * (1 - haze) + haze * np.array([.80, .85, .93]) for k in q); lw = .62 if near else .42
    wc = [('#fffaf0', '#f6ead9', '#bcc6e6')] * 8 + [('#fbe7c6', '#efd3a4', '#c3b0c2'), ('#f7ddd0', '#ecc4b2', '#c0a8c0')]; wc = hz(wc[r.integers(len(wc))]); H = h + 1.5; hw, hd = w / 2, d / 2; W4 = [((-hw, -hd), (w, 0), (0, -1)), ((hw, -hd), (0, d), (1, 0)), ((hw, hd), (-w, 0), (0, 1)), ((-hw, hd), (0, -d), (-1, 0))]
    p = sc.pieces(4, 'house', *wc, lw, lc='#4c4a63')
    for k, ((a, b), (e, f), n) in enumerate(W4):
        ln = abs(e) + abs(f); sc.sheet(T((a, b, 0)), D((e, f, 0)), (0, 0, H), p + k, n=D((*n, 0)))
        if n[1] < 0: continue  # what faces away from us is not seen
        fl = max(1, int(h / 2.9)); nw = max(1, int(ln / 2.7)); u = unit(np.array([e, f, 0.])); nn = np.array([*n, 0.])
        for q in range(fl):
            for j in range(nw):
                if r.random() < .22: continue
                xx = (j + .5 + r.uniform(-.12, .12)) * ln / nw; zz = 1.5 + q * 2.9 + 1.0; ww, wh = (.85, 1.25) if q or r.random() < .55 else (.95, 2.05); zz = zz if wh < 2 else 1.55 + q * 2.9; o2 = np.array([a, b, 0]) + u * (xx - ww / 2) + nn * .04 + [0, 0, zz]; col = [('#6b7f8e', '#4a5b70', '#36435c'), ('#7a5a48', '#5d4038', '#40303c'), ('#5f9484', '#3f7468', '#2e5058'), ('#54667a', '#3b495e', '#2c3650')][r.integers(4)]; sc.sheet(T(o2), D(u * ww), (0, 0, wh), sc.pieces(1, 'plain', *hz(col), lw * .7, lc='#3a3a52'), n=D(nn))
                if near and wh < 2: sc.sheet(T(o2 + [0, 0, -.12] + nn * .06 - u * .1), D(u * (ww + .2)), (0, 0, .1), sc.pieces(1, 'house', *wc, .4, lc='#4c4a63'), n=D(nn))
    if flat:
        q = sc.pieces(1, 'roof', *hz(('#eda878', '#d98a5c', '#8f6076')), lw, lc='#5a4458', par=(.3, .3, 0, 0)); sc.sheet(T((-hw + .25, -hd + .25, H - .7)), D((w - .5, 0, 0)), D((0, d - .5, 0)), q, n=(0, 0, 1)); pw = sc.pieces(4, 'house', *wc, lw * .8, lc='#4c4a63'); sc.sheet(T((-hw, -hd + .25, H)), D((w, 0, 0)), D((0, -.25, 0)), pw, n=(0, 0, 1)); sc.sheet(T((-hw + .25, -hd + .25, H - .7)), D((w - .5, 0, 0)), (0, 0, .7), pw, n=D((0, 1, 0))); sc.sheet(T((-hw + .25, -hd, H - .7)), D((0, d, 0)), (0, 0, .7), pw + 1, n=D((1, 0, 0))); sc.sheet(T((hw - .25, -hd, H - .7)), D((0, d, 0)), (0, 0, .7), pw + 2, n=D((-1, 0, 0))); sc.sheet(T((-hw, hd - .25, H)), D((w, 0, 0)), D((0, .25, 0)), pw + 3, n=(0, 0, 1))
    else:
        e = .28; rh = (d / 2 + e) * .42; al = w >= d; q = sc.pieces(2, 'roof', *hz(('#f0a878', '#dd8a5a', '#8d5a6c')), lw, lc='#5a3f50', par=(3.6 if near else 2.2, 2.6 if near else 1.6, 0, 0), rng=r, var=.05); sc.sheet(T((-hw - e, -hd - e, H)), D((w + 2 * e, 0, 0)), D((0, hd + e, rh)), q, n=D(unit([0, -.42, 1.]))); sc.sheet(T((hw + e, hd + e, H)), D((-w - 2 * e, 0, 0)), D((0, -hd - e, rh)), q + 1, n=D(unit([0, .42, 1.]))); g = sc.pieces(2, 'house', *wc, lw, lc='#4c4a63')
        for k, sx in enumerate((-1, 1)): V = np.array([T((sx * hw, -hd, H)), T((sx * hw, hd, H)), T((sx * hw, 0, H + hd * .42))]); sc.add(V, [[0, 1, 2]], np.array([[0, 0], [d, 0], [d / 2, 1]]), np.repeat(D([[sx, 0, 0]]), 3, 0), g + k)
    if r.random() < .75:  # chimney
        cx, cy = r.uniform(-.3, .3) * w, r.uniform(-.2, .25) * d; b = H + (0 if flat else .1); t = 1.5 + r.random() * .6; k = sc.pieces(2, 'house', *wc, lw * .8, lc='#4c4a63')
        for (a, bb, (e, f), n) in ((-.3, -.3, (.6, 0), (0, -1)), (.3, -.3, (0, .6), (1, 0)), (.3, .3, (-.6, 0), (0, 1)), (-.3, .3, (0, -.6), (-1, 0))): sc.sheet(T((cx + a, cy + bb, b - .5)), D((e, f, 0)), (0, 0, t + .5), k, n=D((*n, 0)))
        kk = sc.pieces(1, 'roof', *hz(('#eda878', '#d98a5c', '#8f6076')), lw * .8, lc='#5a4458', par=(2, 2, 0, 0)); sc.sheet(T((cx - .42, cy - .42, b + t)), D((.84, 0, 0)), D((0, .84, 0)), kk, n=(0, 0, 1)); sc.sheet(T((cx + .42, cy + .42, b + t - .15)), D((-.84, 0, 0)), (0, 0, .15), kk, n=D((0, 1, 0))); sc.sheet(T((cx + .42, cy - .42, b + t - .15)), D((0, .84, 0)), (0, 0, .15), kk, n=D((1, 0, 0)))
    if near and flat and r.random() < .7:  # an aerial
        i = sc.pieces(1, 'iron', '#66707c', '#3f4a58', '#303848', .5, par=(.2, 0, 0, 0)); a = np.array([r.uniform(-.3, .3) * w, r.uniform(-.3, .1) * d, H - .7]); sc.tube([T(a), T(a + [0, 0, 3.4])], .035, i, 5)
        for zz, l in ((3.3, .5), (3.0, .7), (2.7, .8)): sc.tube([T(a + [-l, 0, zz]), T(a + [l, 0, zz])], .025, i, 4)
