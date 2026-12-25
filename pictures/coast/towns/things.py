"""things.py: what each job is about, sewn once into its town. f(sheet, town, x, y, reach, ...)"""
from town import *
INK_ = '#23212b'
def at_(x, y, turn, k): return lambda p: place(p, x, y, turn, k)
def geese(s, L, x, y, R, n=9, spots=None):
    r = np.random.default_rng(3); put = []
    for i in range(4000):
        a, b = x + r.normal(0, R * .75), y + r.normal(0, R * .8)
        if len(put) >= n: break
        if 14 < a < W - 14 and 14 < b < 480 and L.far(a, b) > 9 and L.at(L.kind, a, b) in (1, 2, 3) and L.at(L.out, a, b) > 12 and all(math.hypot(a - u, (b - v) * 1.2) > 31 for u, v in put): put.append((a, b))
    for i, (a, b) in enumerate(sorted(put, key=lambda p: p[1])): goose(s, a, b, -140 + r.normal(0, 24), 33, 'alert' if i % 4 == 1 else 'sleep' if i % 6 == 4 else 'graze', r.uniform(-1, 1), i)
def flight(s, L, x, y, R, n=3):
    for i, (a, b, t) in enumerate(((0, 0, -168), (66, -24, -164), (52, 42, -172), (126, -52, -168))[:n]): goose_fly(s, x + a, y + b, t, 70, (.2, -.3, .4, 0)[i], (18, 7), seed=i + 1)
def tram(s, L, x, y, R, turn, long=104, colours=(['#a51f24', '#d8322c', '#f3685a'], ['#b9b4ac', '#ece6da', '#fffaf0'])):
    """a tram of four cars from above: pale roof with its boxes, red flanks, dark panes at both ends, the wire over it"""
    k = long / 104; f = at_(x, y, turn, k); h = 6.6; s.shadow(f(box(-52, -h, 104, 2 * h, 4)), 4.5, 1.8, .62, (.25, .3, .5))
    for i, (a, b) in enumerate(((-52, -27.5), (-25.5, -1), (1, 25.5), (27.5, 52))):
        c = f(np.float32([(a, -h), (b, -h), (b, h), (a, h)]) if 0 < i < 3 else np.float32([(a, -h), (b, -h), (b, h), (a, h)]) * [1, 1] if 0 else ([(a + 3 * (i == 0), -h), (b - 3 * (i == 3), -h), (b, -h * (.55 if i == 3 else 1)), (b, h * (.55 if i == 3 else 1)), (b - 3 * (i == 3), h), (a + 3 * (i == 0), h), (a, h * (.55 if i == 0 else 1)), (a, -h * (.55 if i == 0 else 1))]))
        s.area(c, list(colours[0]), turn, 'long', .95, 8, form=.4); s.area(f(box(a + (4.8 if i == 0 else .8), -h + 2.1, b - a - (5.6 if i in (0, 3) else 1.6), 2 * h - 4.2, 1)), list(colours[1]), turn, 'long', .9, 9, form=.7, pad=.5, vary=.02)
        if i < 3: s.line(f([(b + .75, -h + 1), (b + .75, h - 1)]), 1.7 * k, INK_)
        s.area(f(box(a + 9, -2.2, 9, 4.4, .6)), ['#7f8890', '#a9b1b5', '#d3d7d4'], turn + 90, 'satin', .7, pad=.7)
    for z in (-1, 1): s.area(f([(z * 51.4, -3.4), (z * 47.6, -4.6), (z * 47.6, 4.6), (z * 51.4, 3.4)]), ['#1c2530', '#33465a', '#7f9fb4'], turn + 90, 'satin', .7)
    s.line(f([(-3, -4), (2.5, 0), (-3, 4)]), .8, INK_, shadow=.6); s.line(f([(2.5, -4.6), (2.5, 4.6)]), .9, INK_, shadow=.6)
def raingarden(s, L, x, y, R, turn, a=40, b=19):
    """a hollow that drinks the rain: a stone rim with its inlet, wet ground, a last pool, sedge, iris and purple loosestrife"""
    r = np.random.default_rng(6); o = ellipse(x, y, a, b, turn, 60); d = o - P(x, y); o = P(x, y) + d * (1 + .13 * (drift(d[:, 0] / 12 + 4, d[:, 1] / 12) - .5))[:, None]; f = at_(x, y, turn, 1); sc = lambda t: P(x, y) + (o - P(x, y)) * t
    s.shadow(sc(1.07), 2.5, 1.6, .5); s.area(sc(1.07), ['#7f8b48', '#a9ad5c', '#d2cb80'], 'rim', 'long', 1., 7); s.area(sc(.97), ['#33412c', '#566437', '#86904c'], 'rim', 'long', 1., 6, form=-.8, under=.9); s.area(sc(.66), ['#3a3338', '#5a4a40', '#7b6650'], 'rim', 'long', 1., 6)
    s.area(f(ellipse(-3, 1, a * .60, b * .50)), lambda X, Y: ramp(['#1e4f90', '#3f7fbb', '#9cc6dd'], np.clip(.4 + (drift(X / 12, Y / 3) - .5) * 1.3, 0, 1)), turn, 'long', 1.1, 10, twist=-.3); s.line(f(ellipse(-3, 1, a * .60, b * .50)), .8, '#dcd6b4', 'run')
    for i in range(int(a * 1.5)):
        t = 2 * PI * i / int(a * 1.5); p = P(x, y) + (o[int(t / 2 / PI * 60) % 60] - P(x, y)) * r.uniform(1., 1.05); q = r.uniform(1.4, 2.4); s.area(ellipse(*p, q, q * .8, r.uniform(0, 180)), ['#8b8580', '#c5bcae', '#f1e8d6'], None, 'satin', .7, pad=.8, form=.7)
    for j in range(5): s.area(f(box(-a - 15 + j * 4.2, -3.4 + r.normal(0, .3), 3.6, 6.8, .8)), ['#a39a8e', '#d4cab8', '#f6eddb'], turn + 90, 'satin', .8, pad=.7, form=.4)
    P_ = [(t, q) for t in np.linspace(0, 2 * PI, 15)[:-1] for q in (.86,)]
    for i, (t, q) in enumerate(P_):
        p = f([(math.cos(t) * a * q, math.sin(t) * b * q)])[0]; tussock(s, *p, r.uniform(5.6, 7.6), (['#2f4a2a', '#5f8238', '#a5b850', '#e0dc86'], ['#6e5a26', '#a98a3a', '#dcbc5e', '#f6e29a'])[i % 3 == 1], i, .9)
        if i % 3 == 0:
            for _ in range(3): e = p + r.normal(0, 3, 2); s.flower(*e, 2.7, 3, '#7a5bb8' if i % 2 else '#f2c53a', '#ffe9a0', stamens=3, seed=i)
        if i % 3 == 2: e = p + r.normal(0, 2.6, (9, 2)); s.knots(*e.T, .95, '#b8478a')
def barque(s, L, x, y, R, turn, long=92):
    """the white three-master at her berth: deck of planks, three masts with their yards and furled sails, bowsprit"""
    k = long / 100; f = at_(x, y, turn, k); hull = [(-46, 0), (-45, -4.6), (-36, -6.8), (0, -7.4), (24, -6.4), (38, -3.4), (46, 0), (38, 3.4), (24, 6.4), (0, 7.4), (-36, 6.8), (-45, 4.6)]; hull = curve(np.float32(hull + hull[:1]), 5); s.shadow(f(hull), 5, 2, .66, (.22, .28, .5)); s.line(f([(42, 0), (62, 0)]), 1.6, '#c9973f', shadow=.6)
    s.area(f(hull), ['#c9c6c0', '#f4efe4', '#fffdf4'], turn, 'long', .9, 9); s.area(f(hull * [.955, .76]), lambda X, Y: ramp(['#8a5a30', '#c18d4e', '#e9c283'], np.clip(.55 + (drift(X / 3, Y / 3) - .5) * .9, 0, 1)), turn, 'laid', .85, 9); s.line(f(np.vstack([hull, hull[:1]]) * [.965, .82]), .8, '#7d2f24')
    for a, w, h in ((-33, 7, 6), (-12, 8, 5), (8, 7, 5), (30, 5, 4)): s.area(f(box(a - w / 2, -h / 2, w, h, .8)), ['#c8bfae', '#f3ead6', '#fffaf0'], turn, 'satin', .7, pad=.9)
    for a, m, yd in ((-26, 0, (9,)), (-2, 1, (19, 16, 12.5, 9)), (23, 1, (18, 15, 12, 8.5))):
        s.shadow(f([(a, 0), (a + .1, 0), (a + 1.4, 1.4)]), 0, 1, .4); p = f([(a, 0)])[0]; s.line([p, p + SH * 30], 1.5, '#1b2446', shadow=0, alpha=.45)
        for i, w in enumerate(yd):
            u = a + (i - 1.2) * 2.7; q = f([(u, -w), (u + 1.6, 0), (u, w)]); s.line([v + SH * (9 + 4 * i) for v in q], 1.3, '#1b2446', shadow=0, alpha=.35); s.line(q, 1.25, '#6b4424', shadow=.6); s.line(f(curve(np.float32([(u + .9, -w * .93), (u + 2.6, -w * .5), (u + 2.4, 0), (u + 2.6, w * .5), (u + .9, w * .93)]), 5)), [1.3, 2.1, 1.3], '#fffaf0', shadow=.45, stitch='split')
        s.knots(*p[:, None], 1.6, '#e8c06a')
    for z in (-1, 1): s.line(f([(23, 5.6 * z), (62, 0)]), .5, '#5d4630'); s.line(f([(-46, 3 * z), (-26, 0)]), .5, '#5d4630')
    e = f([(-46, 0)])[0]; s.area(f([(-49, 0), (-57, -2.6), (-57, 2.6)]), '#c8302c', turn + 90, 'satin', .8); s.line(f([(-53, -2.6), (-53, 2.6)]), .8, '#fffaf0'); s.line(f([(-57, 0), (-49, 0)]), .8, '#23407c')

def A(s, f, p, c, along=None, st='long', w=.95, l=7, pad=0, form=.5, **k): return s.area(f(np.float32(p)), c, along, st, w, l, pad=pad, form=form, **k)
WOOD = ['#7b5836', '#b88a56', '#e6c18a']; STEEL = ['#6f7a86', '#a9b2ba', '#e6e8e6']; BARK = ['#4a3126', '#7d5a42', '#b48c68']; LEAF = ['#3f5a28', '#76933a', '#b4c25a', '#e6e092']
def man(s, x, y, turn, k=1., coat='#d8472e', hat='#2b3a55'):
    """somebody small from above, with the shadow of the hour"""
    f = at_(x, y, turn, k); s.shadow(band([P(x, y), P(x, y) + SH * 13 * k], [5 * k, 3.4 * k]), 0, 1, .55, (.25, .3, .5)); A(s, f, ellipse(0, 0, 2.6, 4.6), coat, turn + 90, 'satin', .7, pad=.7); s.knots([x], [y], 1.9 * k, hat)
def sandbags(s, L, x, y, R, turn=0, arc=62, rad=44):
    """a wall of sandbags against the high water, two rows and a third on top, and the staff that reads the level"""
    r = np.random.default_rng(2); c = P(x, y) - P(math.cos(math.radians(turn)), math.sin(math.radians(turn))) * rad
    for row, (q, o) in enumerate(((rad + 5.5, 0), (rad - 5.5, .5), (rad, .25))):
        n = int(2 * math.radians(arc) * q / 19)
        for i in range(n):
            a = math.radians(turn - arc + (i + o) * 2 * arc / n); e = c + P(math.cos(a), math.sin(a)) * q; f = at_(*e, math.degrees(a) + 90 + r.normal(0, 4), 1.); g = float(r.uniform(-.1, .12)); C = [mix(v, '#ffffff' if g > 0 else '#5a3a20', abs(g)) for v in ('#97704a', '#d5b182', '#fbe6bd')]
            A(s, f, np.float32([(-7, -2.6), (-5.5, -4), (5.5, -4), (7, -2.6), (7, 2.6), (5.5, 4), (-5.5, 4), (-7, 2.6)]) * 1.36, C, float(math.degrees(a) + 90), 'long', .8, 5, 1.6 + row * .25, .9); s.line(f([(-7.6, -4.6), (-6.8, 0), (-7.6, 4.6)]), .7, '#7a5533')
    staff(s, x + 25, y - 36, x + 33, y + 36, 9)
def barrow(s, x, y, turn, k=1., load='earth'):
    """a gardener's wheelbarrow, seen into"""
    f = at_(x, y, turn, k); r = np.random.default_rng(3); s.shadow(f([(-34, -9), (18, -12), (32, 0), (18, 12), (-34, 9)]), 5, 1.8, .55, (.25, .3, .5))
    for z in (-1, 1): s.line(f([(26, 2 * z), (0, 9 * z), (-32, 10.5 * z)]), 1.9 * k, '#b98a50', shadow=.6); s.line(f([(-24, 10.2 * z), (-34, 10.8 * z)]), 2.8 * k, '#28282e', shadow=.5)
    A(s, f, box(22, -2.4, 13, 4.8, 2), ['#1f1f26', '#45454f', '#8b8b92'], turn, 'long', .9, 6, 1.2, 1.); A(s, f, [(-14, -10), (14, -13), (21, -8), (21, 8), (14, 13), (-14, 10)], ['#1d5a3c', '#2f8a58', '#7cc391'], None, 'long', .95, 7, 1.6, .7)
    A(s, f, [(-11, -7.6), (12, -10), (17.5, -6), (17.5, 6), (12, 10), (-11, 7.6)], ['#3c2820', '#6b4a35', '#9a7352'] if load == 'earth' else ['#7a3a1c', '#c4702c', '#f0b04c'], None, 'long', .9, 4, -.0, .8, wild=.6)
    if load != 'earth':
        for _ in range(int(34)): e = f([(r.uniform(-9, 15), r.uniform(-6.5, 6.5))])[0]; s.leaf(*e, r.uniform(0, 360), r.uniform(4, 6.5) * k, 3 * k, ('#c8472c', '#e58a2e', '#f2c04a', '#9a5a2a')[r.integers(4)], w=.7)
def sapling(s, L, x, y, R):
    """a young tree just planted: the round of dark earth, the watering rim, three stakes tied to the stem, buds; the barrow and the spade beside it"""
    r = np.random.default_rng(5); s.area(ellipse(x, y, 29, 27), ['#6a4c38', '#93694a', '#bf9468'], 'rim', 'long', 1., 6, pad=2, form=.8); s.area(ellipse(x, y, 21, 19.5), ['#32231d', '#523a2c', '#7a5a42'], 'rim', 'long', 1., 5, form=-.6)
    st = [P(x + math.cos(a) * 17, y + math.sin(a) * 16) for a in (.4, 2.5, 4.6)]
    for a, b in zip(st, st[1:] + st[:1]): s.shadow(band([a, b], [2.5, 2.5]), 3, 1, .5); s.line([a, b], 2.6, '#d2a563', shadow=.6)
    for a in st: s.shadow(band([a, a + SH * 20], [3, 2.4]), 0, 1, .55, (.25, .3, .5)); s.line([a, (a + P(x, y)) / 2 + P(1, 1), (x, y)], 1.5, '#e9dcc0', shadow=.5); s.knots([a[0]], [a[1]], 2.7, '#f0cf92')
    for a in np.arange(0, 2 * PI, 2 * PI / 7):
        e = P(x + math.cos(a + .2) * r.uniform(27, 33), y + math.sin(a + .2) * r.uniform(27, 33)); m = (P(x, y) + e) / 2 + r.normal(0, 2, 2); s.line([P(x, y) + SH * 6, m + SH * 8, e + SH * 9], 1.4, '#2a2030', shadow=0, alpha=.3); s.line(curve(np.float32([(x, y), m, e]), 6), [2.2, 1.], '#b08a5c', shadow=.5)
        for q, z in ((.55, 1), (.7, -1), (.85, 1), (1., 0), (1., -1)): o = P(x, y) + (e - P(x, y)) * q; s.leaf(*o, math.degrees(a + .2) + z * 48, r.uniform(9, 12), r.uniform(5.5, 7), ('#7fae2e', '#a9cf44', '#d3e66e')[r.integers(3)], w=.85)
    s.knots([x], [y], 3.2, '#8a6448')
    barrow(s, x + 40, y + 46, 25, .85); f = at_(x - 6, y + 50, 160, .9); s.shadow(f(box(-24, -4, 44, 8)), 2.5, 1.2, .4); s.line(f([(-22, 0), (10, 0)]), 2.4, '#c8925a', shadow=.6); s.line(f([(-22, -4), (-22, 4)]), 2.4, '#8a5a34', shadow=.5); A(s, f, [(9, -5), (22, -4.6), (28, 0), (22, 4.6), (9, 5)], STEEL, 160, 'long', .9, 6, 1.2)
def rake(s, L, x, y, R):
    """the leaves of the limes on the old rampart: a heap, the rake, the barrow half full"""
    r = np.random.default_rng(8); s.area(ellipse(x + 2, y - 4, 31, 76), ['#6f8a3c', '#9ab650', '#c8d47c'], 80, 'long', 1.1, 8, wild=.2); s.shadow(ellipse(x, y, 20, 16), 4, 3, .5)
    for i in range(330):
        a = r.uniform(0, 6.3); q = math.sqrt(r.random()) * (1 if i > 60 else 1.6); s.leaf(x + math.cos(a) * q * 18, y + math.sin(a) * q * 15, r.uniform(0, 360), r.uniform(5, 8), r.uniform(3, 4.6), ('#b8402a', '#dc7a2c', '#f0b840', '#a86a2c', '#f6d468')[r.integers(5)], w=.8)
    barrow(s, x + 2, y - 46, -62, .95, 'leaves'); f = at_(x + 2, y + 34, 62, .82); s.shadow(f(box(-40, -2, 70, 4)), 3, 1, .45); s.line(f([(-42, 0), (22, 0)]), 2.2, '#d8b070', shadow=.6); s.line(f([(22, -11), (22, 11)]), 2.6, '#a2742e', shadow=.6)
    for v in np.linspace(-10, 10, 9): s.line(f([(22, v), (30, v * 1.15)]), 1.1, '#5f6a72', shadow=.5)
def mill(s, L, x, y, R, turn=28):
    """the mill on the rampart: gallery, thatched cap, four sails of laths and cloth, and round it the beds"""
    r = np.random.default_rng(1); s.area(ellipse(x, y, 33, 30), lambda X, Y: ramp(['#9a3a34', '#d8603c', '#f0b94e', '#f7e6a0', '#7f9a44'], np.clip((np.hypot(X - x, (Y - y) * 1.1) % 11) / 11 + (drift(X / 3, Y / 3) - .5) * .5, 0, 1)), 'rim', 'long', 1., 5, form=0)
    c = [P(x + math.cos(a) * 58, y + math.sin(a) * 58) for a in np.radians(turn + np.arange(4) * 90)]
    for q in c: s.shadow(band([P(x, y) + SH * 17, q + SH * 17], [7, 10]), 0, 1.6, .5, (.25, .3, .5))
    s.area(ellipse(x, y, 21, 21, n=16), WOOD, 'out', 'long', 1., 7, pad=3, form=.6); s.line(ellipse(x, y, 21, 21, n=17), 1.3, '#f6efdc'); s.shadow(ellipse(*(P(x, y) + SH * 5), 14), 2, 2, .6)
    spire(s, x, y, 14.5, ['#4c3527', '#8a6446', '#c59a6c', '#ecd0a0'], 6, turn, 8, False)
    for i, q in enumerate(c):
        t = turn + i * 90; f = at_(x, y, t, 1.); A(s, f, [(14, 1), (57, 1), (57, 10), (14, 8)], ['#cfc4ac', '#f7eedb', '#fffdf4'], t + 90, 'satin', .9, 5, 1.5, .4)
        for u in np.arange(16, 58, 5.2): s.line(f([(u, -1.5), (u, 9)]), .8, '#7a4a2c', shadow=.4)
        s.line(f([(6, 0), (59, 0)]), 2.6, '#8e2f22', shadow=.6); s.line(f([(14, 9), (57, 10)]), .9, '#7a4a2c')
    s.knots([x], [y], 4, '#d9a441')
def logs(s, L, x, y, R):
    """the forester's yard: logs side by side, one great stump with its rings, three seedlings in a row"""
    r = np.random.default_rng(4)
    for i in range(6):
        f = at_(x - 16, y - 32 + i * 9.6, -8, 1.); a, b = -36 + r.normal(0, 4), 36 + r.normal(0, 5); w = r.uniform(4.2, 5.2); s.shadow(f([(a, -w), (b, -w), (b, w), (a, w)]), 4, 1.6, .55, (.25, .3, .5)); A(s, f, [(a, -w), (b, -w), (b, w), (a, w)], [BARK, ['#5a4a42', '#97867a', '#d8c8b4']][i % 3 == 1], -8, 'long', 1., 10, 1, 1.); 
        for z, e in ((a, 1), (b, -1)): A(s, f, ellipse(z, 0, 2, w), ['#c98f52', '#f0c98c'], 82, 'satin', .7, 3)
        for _ in range(3): u = r.uniform(a + 6, b - 6); s.knots(*f([(u, r.uniform(-2, 2))]).T, 1.1, '#3a261e')
    c = P(x + 42, y + 30); s.shadow(ellipse(*c, 25, 24), 5, 2.4, .6, (.25, .3, .5)); o = ellipse(*c, 25, 24, n=70); o = c + (o - c) * (1 + .09 * np.sin(np.linspace(0, 2 * PI, 70) * 7))[:, None]; s.area(o, BARK, 'out', 'long', 1.1, 5, form=.6)
    for q in np.linspace(.88, .10, 12): s.area(c + (o - c) * q, ['#d99a58', '#f3cf94', '#c07f42'][int(round(q * 100)) % 2 * 2 - int(round(q * 100)) % 2] if False else ('#e9bd7e' if int(q * 100 / 7.1) % 2 else '#b9783e'), 'rim', 'long', .95, 6, form=0, under=1)
    s.line([c, c + P(15, 7)], .9, '#5a3420'); s.line([c, c + P(-10, 13)], .8, '#5a3420')
    for i in range(3): e = P(x - 44 + i * 25, y + 40); s.area(ellipse(*e, 8, 7), ['#3c2820', '#6b4a35'], 'rim', 'long', .9, 4); [s.leaf(*e, a + i * 20, 11, 5.5, LEAF[1 + (a // 60) % 3], w=.8) for a in range(0, 360, 60)]
def floatpark(s, L, x, y, R, turn=-14):
    """the floating park: rafts of planks moored in the dock, with beds, birches and reed, and the bridges between them"""
    r = np.random.default_rng(7); f = at_(x, y, turn, 1.)
    for a, b in (((-46, -4), (-10, 2)), ((8, 4), (48, -8)), ((-46, -4), (-64, -30)), ((48, -8), (70, 20))): q = spread(f([a, b]), 8); deck(s, L, q, 4.4, '#d8b889', 3)
    for cx, cy, a, b in ((-34, -6, 25, 17), (4, 6, 21, 21), (42, -8, 23, 16)):
        o = f(ellipse(cx, cy, a, b, 12, 7)); s.shadow(o, 5, 2, .66, (.2, .28, .5)); s.area(o, WOOD, turn, 'laid', 1.1, 10, pad=1); s.line(np.vstack([o, o[:1]]), 1.2, '#fbf1dc'); c = f([(cx, cy)])[0]; s.area(c + (o - c) * .76, LEAF[:3], None, 'long', 1., 6, pad=1.2)
        for _ in range(5): e = c + r.normal(0, 1, 2) * (a * .35, b * .35); tussock(s, *e, r.uniform(5, 7), ['#5a7030', '#96a548', '#d6cc72', '#f2e8a8'], int(r.integers(99)), .85)
        q = np.float32([c + r.normal(0, 1, 2) * (a * .28, b * .28) for _ in range(3)]); crowns(s, L, q[:, 0], q[:, 1], np.float32([6.5, 8, 7]), [[LEAF, ['#7a5a20', '#c2963a', '#eccb62', '#fbeaa6']]], 0, int(a)); man(s, *(c + (o[1] - c) * .87), 40, .7)
def pylon(s, L, x, y, R, turn, a=78, b=30):
    """the bent white mast of the Erasmus bridge, its cables to the deck, its shadow on the water"""
    f = at_(x, y, turn, 1.); top = P(x, y) + SH * 52; s.line([P(x, y), top], 4, '#142043', shadow=0, alpha=.4)
    for z in (-1, 1):
        for q in np.linspace(.25, 1, 9): s.line(f([(-10, 0), (a * q, z * 4.6)]), .55, '#f3f2ee', shadow=.5)
        s.line(f([(-10, 0), (-b - 8, z * 4)]), .8, '#f3f2ee', shadow=.5)
    A(s, f, [(4, -7.5), (8, -7.5), (-8, -1.6), (-16, 0), (-8, 1.6), (8, 7.5), (4, 7.5), (-10, 0)], ['#a9c3d4', '#eef4f5', '#ffffff'], turn, 'long', 1., 6, 1.5)
def kayaks(s, L, x, y, R):
    """three kayaks out from the quay, each with its paddler and the wake"""
    for a, b, t, c in ((0, 0, -24, ['#9c2018', '#dc4028', '#ff9068']), (-44, 32, -30, ['#a8740f', '#f0b429', '#ffe28a']), (48, 27, -16, ['#0f5f58', '#2aa090', '#98e0c8'])):
        f = at_(x + a, y + b, t, .9); [s.line(f([(-22, 0), (-40, z * 5), (-62, z * 11)]), [1.4, .6], '#dcebf0', shadow=0, alpha=.8) for z in (-1, 1)]; o = curve(np.float32([(-33, 0), (-16, -5), (6, -5.6), (22, -3.6), (34, 0), (22, 3.6), (6, 5.6), (-16, 5), (-33, 0)]), 5); s.shadow(f(o), 4, 1.6, .6, (.2, .28, .5)); A(s, f, o, c, t, 'long', .95, 8, 0, 1.); s.line(f([(-31, 0), (32, 0)]), .8, mix(c[2], '#ffffff', .5)); s.area(f(ellipse(-2, 0, 7.6, 4.2)), '#1b1f2c', t, 'satin', .8); A(s, f, ellipse(-3, 0, 4, 6.4), ['#22406a', '#3f6ca0', '#8fb4d4'], t + 90, 'satin', .8, 4, 1)
        s.line(f([(9, -26), (3, 0), (-3, 26)]), 1.3, '#e8c98e', shadow=.7); [A(s, f, ellipse(6 * -z + 3 * -z * -0 + (9 if z < 0 else -3), 27 * z, 2.8, 6), ['#c9c4b8', '#fffaf0'], t + 90, 'satin', .7, 4, .6) for z in (-1, 1)]; s.area(f(ellipse(-3, 0, 3.4)), ['#4a2c20', '#7d4d34', '#b98056'], None, 'satin', .7, form=.7, pad=.8)
def beds(s, L, x, y, R, turn=-20):
    """raised beds in the green court between the houses: lettuce, cabbage, leeks, chard, and the round table"""
    r = np.random.default_rng(6); K_ = [(['#4f7a24', '#8fbf3c', '#d3ec84'], 5), (['#4a3a6a', '#7f68a8', '#c0b2dc'], 5.4), (['#2f6a4a', '#5fa070', '#b4dcaa'], 5), (['#8c1f2c', '#d04a3c', '#f49a6c'], 4.6), (['#6a8424', '#b4c840', '#eef09a'], 5), (['#2a5a50', '#5a9488', '#a8d0bc'], 5.4)]
    for i, (c, q) in enumerate(K_):
        f = at_(*at_(x, y, turn, 1.)([((i % 3 - 1) * 39, (i // 3 - .5) * 39)])[0], turn, 1.); s.shadow(f(box(-16, -15, 32, 30)), 4, 1.6, .58, (.25, .3, .5)); A(s, f, box(-16, -15, 32, 30), WOOD, turn, 'laid', 1., 9, 0, 0); A(s, f, box(-13, -12, 26, 24), ['#33221b', '#56402f', '#7c5f46'], turn, 'long', 1., 5, 0, 0)
        for a in (-8.4, 0, 8.4):
            for b in (-7.6, 0, 7.6): e = f([(a, b)])[0]; [s.leaf(*e, t + r.normal(0, 9), q * u, q * .74, c[v], w=.75, gap=.8) for u, v, n in ((1., 0, 7), (.78, 1, 6), (.46, 2, 4)) for t in np.arange(n) * 360 / n]
def harbourbath(s, L, x, y, R, turn, k=1.):
    """the bath in the harbour: a great triangle of planks on the water, in it the round pool, the long one and the small ones for children"""
    f = at_(x, y, turn, k); T_ = [(-62, 30), (-50, 36), (50, 36), (62, 28), (10, -46), (-4, -46)]; s.shadow(f(T_), 5, 2.4, .66, (.2, .28, .5)); A(s, f, T_, ['#a07a50', '#d6ae78', '#f6dcae'], turn, 'laid', 1.15, 14, 0, 0); s.line(np.vstack([f(T_), f(T_[:1])]), 1.8, '#fdf5e4', shadow=.6)
    wat = lambda X, Y: ramp(['#0e6f94', '#2ba3bb', '#8fdcd8', '#e2f6ea'], np.clip(.45 + (drift(X / 12, Y / 3.4) - .5) * 1.2, 0, 1))
    for p in (ellipse(4, -14, 17, 17), np.float32([(-40, 14), (44, 14), (44, 29), (-40, 29)]), ellipse(-27, 1, 8, 7), ellipse(31, 1, 7, 6.4)): q = f(p); s.area(q, '#5e4630', None, 'long', 1., 5); s.area(q.mean(0) + (q - q.mean(0)) * .93, wat, turn, 'long', 1.15, 10, twist=-.3, sheen=.3); s.line(np.vstack([q, q[:1]]), 1.3, '#fffaf0', shadow=.6)
    for v in (17.7, 21.5, 25.3): s.line(f([(-38, v), (42, v)]), .8, '#d8392c', 'run', gap=2, on=2.6)
    s.line(f([(4, -42), (4, -24)]), 3, '#e8d2a6', shadow=.7); s.area(f(box(1.5, -43, 5, 5)), ['#a83020', '#e8553a'], None, 'satin', .8, pad=1.5)
    for a, b, t, c in ((-22, -12, 30, '#f0b52e'), (24, -14, 200, '#d8392c'), (-50, 31, 90, '#2f6fae'), (12, 9, 80, '#f3ead6')): man(s, *f([(a, b)])[0], t, .85, c, '#5a3a26')
    s.line(f([(-24, 21), (-30, 21)]), 2.4, '#e8b48f'); s.knots(*f([(-22, 21)]).T, 2, '#d8392c'); s.line(f([(0, -12), (6, -16)]), 2.4, '#e8b48f'); s.knots(*f([(7.6, -17)]).T, 2, '#5a3a26')
def dunes(s, L, x, y, R):
    """white dunes: crests that throw a shadow, ripples of the wind, marram in tufts combed to the lee, a creeping willow or two"""
    r = np.random.default_rng(12)
    for i, (a, b, w, h, t) in enumerate(((-34, -30, 40, 15, -18), (34, -36, 34, 13, -14), (0, -4, 50, 18, -16), (-46, 24, 30, 13, -20), (46, 24, 42, 16, -12))):
        o = curve(np.float32([(-w, 2), (-w * .5, -h * .9), (w * .1, -h), (w * .7, -h * .5), (w, 1), (w * .4, h * .55), (-w * .3, h * .8), (-w, 2)]), 6); f = at_(x + a, y + b, t, 1.); s.shadow(f(o), 4, 4, .5, (.45, .38, .45)); u = f(o)
        s.area(u, lambda X, Y, f=f, a=a, b=b, h=h, t=t: ramp(['#b98f62', '#e6c792', '#fae7bd', '#fffbea'], np.clip(.62 - (((X - x - a) * .72 + (Y - y - b) * .7) / h) * .30 + (drift(X / 11, Y / 3) - .5) * .4, 0, 1)), t, 'long', 1.1, 10, wild=.12, vary=.03); 
        crest = f(curve(np.float32([(-w * .9, 0), (-w * .3, -h * .22), (w * .3, h * .05), (w * .92, 1)]), 6)); s.line(crest, 1.2, '#fffdf2', shadow=.5)
        for q in spread(crest, 6 if i == 2 else 4)[1:-1] + r.normal(0, 3.5, (4 if i == 2 else 2, 2)): tussock(s, *(q + P(2, 4)), r.uniform(11, 15), ['#5a6a34', '#97a04e', '#d3c878', '#fbf0b8'], int(r.integers(999)), 1., .8)
    for a, b in ((-70, 0), (72, -8), (14, 44), (-14, -50), (76, 44)): tussock(s, x + a, y + b, 9, ['#5a6a34', '#97a04e', '#d3c878', '#fbf0b8'], int(a + 100), .95, .8)
def _scroll(s, f, c, w=1.7):
    for z in (-1, 1): s.line(f(curve(np.float32([(0, 11 * z * 0), (5, 2 * z), (10, 7 * z), (5, 11 * z), (0, 8 * z), (3, 5 * z)]), 6)), w, c, shadow=.6); s.line(f(curve(np.float32([(0, 0), (-6, 3 * z), (-11, 8 * z), (-6, 11 * z), (-3, 8 * z)]), 6)), w, c, shadow=.6)
def parterre(s, L, x, y, R, k=1., vines=1):
    """the old garden: six curved terraces of vines with the stair, below them the parterre, its box scrolls, its statues and the great basin"""
    f = at_(x, y, 0, k)
    if vines:
        for i in range(6): 
            y0 = -78 + i * 9.4; q = curve(np.float32([(-44 - i * 1.6, y0), (0, y0 + 6), (44 + i * 1.6, y0)]), 8); s.shadow(f(band(q, [6, 6])), 2.4, 1.4, .5); s.area(f(band(q, [7.4, 7.4])), ['#5b7a2c', '#97ad46', '#dcd988'], 0, 'long', 1., 6, form=.8); s.line(f(q + P(0, 4.2)), 1.7, '#fbf0d6', shadow=.6)
            for a in np.linspace(-38, 38, 13): 
                if abs(a) > 7: e = f([(a, y0 + 6 - 6 * (a / 44) ** 2 - 1)])[0]; s.knots(*(e + s.r.normal(0, .8, (3, 2))).T, 1.2, ('#3f5a24', '#6d8530', '#a8562c')[int(abs(a)) % 3])
        A(s, f, box(-5.4, -82, 10.8, 60), ['#b8a88c', '#ecdfc4', '#fffaf0'], 0, 'satin', 1., 5, 1.4, .4)
    o = [(-48, -18), (48, -18), (48, 46), (-48, 46)]; A(s, f, o, ['#d9bd8c', '#efd9ae', '#fbedca'], 0, 'laid', 1.1, 14, 0, 0)
    for a in (-1, 1):
        for b in (-1, 1): g = at_(x + a * 30 * k, y + (14 + b * 17) * k, 0 if a > 0 else 180, k * .98); A(s, g, box(-15, -13, 30, 26, 3), ['#5f8a34', '#93b34c', '#cbd980'], 0, 'long', 1., 6, 1); _scroll(s, g, '#24452a'); s.knots(*g([(0, 0), (12, -10), (12, 10), (-12, -10), (-12, 10)]).T, 1.7 * k, ('#d8392c', '#f3ead6')[b > 0])
    c = f([(0, 14)])[0]; s.area(ellipse(*c, 17 * k), ['#b0a48e', '#e9dfc8', '#fffaf0'], 'rim', 'long', 1., 5, pad=1.6); s.area(ellipse(*c, 14 * k), ['#1e5598', '#4f93c4', '#bfe0ea'], 'rim', 'long', 1.1, 6)
    for a in np.linspace(0, 6.28, 17): s.one(*c, c[0] + math.cos(a) * 7.5 * k, c[1] + math.sin(a) * 7.5 * k, 1., '#ffffff', bow=.12, raw=False, shadow=.4)
    s.knots(*c[:, None], 2.6 * k, '#ffffff')
    for i in range(8): a = i * PI / 4 + PI / 8; e = c + P(math.cos(a), math.sin(a)) * 22 * k; s.shadow(band([e, e + SH * 9], [3, 2]), 0, .9, .5); s.knots([e[0]], [e[1]], 1.9 * k, '#fffdf4')
def broderie(s, L, x, y, R, k=1.):
    parterre(s, L, x, y - 14 * k, R, k, 0); f = at_(x, y - 14 * k, 0, k)
    for a in (-58, 58): e = f([(a, 14)])[0]; s.area(ellipse(*e, 9 * k), ['#b0a48e', '#e9dfc8', '#fffaf0'], None, 'satin', .9, pad=1.6); [s.one(*(e + (P(math.cos(t), math.sin(t)) * 6.4 * k)), *(e + (P(math.cos(t), math.sin(t)) * 8.4 * k)), .9, INK_) for t in np.arange(12) * PI / 6]; s.area(np.float32([e + P(-1.2, 0), e + P(1.2, 0), e + SH * 7.4 * k]), '#2a2d44', None, 'satin', .7, under=1); s.line([e, e + P(0, -4.5 * k)], 1.5, '#c98f2e')
    for a in (-52, 52):
        for b in (-22, 50): e = f([(a, b)])[0]; spire(s, *e, 6 * k, ['#1f3f28', '#3f6a38', '#7f9c50', '#c4cf80'], 18, 0, 8)
def greenroof(s, L, x, y, R):
    """a roof that has become a meadow: sedum red and green in patches, a gravel edge, a path of slabs, thyme in flower, two hives"""
    b = min((b for b in L.b0 if b['m2'] > 1500), key=lambda b: np.hypot(*(b['mid'] - P(x, y))) - math.sqrt(b['a']) * .7); q = b['q']; c = b['mid']; r = np.random.default_rng(3); S = Shape(q); s.shadow(S, 5, 2, .5, (.25, .3, .5)); s.area(S, ['#8a857c', '#c9c2b2', '#f0e8d6'], None, 'seed', 1.1, 5); inn = Shape(((S.dist > 3.2), S.x, S.y, S.w)); e = np.vstack([q[0], q[0][:1]]); s.line(e, 2, '#f6efdc', shadow=.7)
    s.area(inn, lambda X, Y: (lambda n: np.where((n > .60)[:, None], ramp(['#8c2f2a', '#cf5a3c', '#f2a05e'], drift(X / 6, Y / 6)), np.where((n < .36)[:, None], ramp(['#b08a2c', '#e6c448', '#fbec94'], drift(X / 5, Y / 5)), ramp(['#3f7a30', '#7fb344', '#cfe07a'], drift(X / 6 + 3, Y / 6)))))(drift(X / 14 + 2, Y / 14)), 'rim', 'long', 1.15, 5, wild=.8, pad=1.2, sheen=.3)
    X, Y = r.uniform(S.x, S.x + S.w, 900), r.uniform(S.y, S.y + S.h, 900); o = inn.inside(X, Y) & (drift(X / 9, Y / 9) > .45); s.knots(X[o], Y[o], r.uniform(.7, 1.3, o.sum()), np.stack([rgb(('#f6e27a', '#e88ab0', '#fff6e0', '#d84a34')[i]) for i in r.integers(0, 4, o.sum())]))
    (cc, (lu, lv), an) = cv2.minAreaRect(q[0]); u = P(math.cos(math.radians(an)), math.sin(math.radians(an))); u, l = (u, lu) if lu > lv else (P(-u[1], u[0]), lv); t = math.degrees(math.atan2(u[1], u[0]))
    for v in np.arange(-l / 2 + 7, l / 2 - 5, 6.4): e = P(*cc) + u * v; s.area(place(box(-2.5, -2.5, 5, 5), *e, t), ['#b8b0a2', '#ebe3d2', '#fffaf0'], t, 'satin', .8, pad=.9) if inn.inside(e[0], e[1]) else 0
    j = [e for e in (P(*cc) + u * w + P(-u[1], u[0]) * z for w in (-l * .22, l * .2) for z in (9, -9)) if inn.inside(e[0], e[1])][:2]
    for e in j: s.area(place(box(-4.5, -4, 9, 8), *e, t), ['#b87a1c', '#eab13c', '#ffe08a'], t, 'satin', .9, pad=2.4)
def van(s, L, x, y, R, turn=-14, k=1.):
    """the move: a van with its back open, the ramp down, boxes, a chair, the drawing table's lamp and the plants on the quay"""
    f = at_(x, y, turn, k); r = np.random.default_rng(5); s.shadow(f(box(-26, -13, 62, 26, 3)), 9, 2.4, .62, (.25, .3, .5)); A(s, f, box(-26, -13, 42, 26, 1.5), ['#1f6a60', '#38a08c', '#9adcc4'], turn + 90, 'satin', 1.1, 9, 1, .5); [s.line(f([(a, -12), (a, 12)]), .8, '#1f6a60') for a in range(-20, 14, 7)]; s.line(f([(-26, 0), (16, 0)]), 3, '#fff3da', shadow=.2)
    A(s, f, [(17, -12.5), (31, -11.5), (36, -7), (36, 7), (31, 11.5), (17, 12.5)], ['#9c2a1c', '#dc4f34', '#ff9a78'], turn + 90, 'satin', 1., 8, 1, .7); A(s, f, [(24, -10), (30, -8.4), (30, 8.4), (24, 10)], ['#1c2a3c', '#4a6a88', '#a8c8d8'], turn + 90, 'satin', .9, 6)
    A(s, f, [(-27, -10), (-48, -8), (-48, 8), (-27, 10)], STEEL, turn + 90, 'satin', 1., 7, 1.6, 0); [s.line(f([(-30 - i * 3.6, -8.6), (-30 - i * 3.6, 8.6)]), .7, '#5f6872') for i in range(5)]
    for a, b, w, t in ((-62, -14, 12, 8), (-60, 2, 10, -12), (-74, -4, 11, 20), (-66, 17, 13, 3), (-61, -15, 7, 30)): g = at_(*f([(a, b)])[0], turn + t, k); A(s, g, box(-w / 2, -w / 2, w, w * .86), ['#97683a', '#cf9a5c', '#f2cb92'], turn + t, 'satin', .95, 7, 2.6, .4); s.line(g([(-w / 2, 0), (w / 2, 0)]), 1.7, '#f4e2ba', shadow=.3)
    for a, b, q in ((-46, 22, 9), (-82, 12, 7.5), (-50, -24, 8)):
        e = f([(a, b)])[0]; s.shadow(ellipse(*e, q), 6, 2, .5); s.area(ellipse(*e, q * .55), ['#8a3a22', '#d0683c'], 'rim', 'long', .9, 4); [s.leaf(*e, t + a, q * 1.25 * r.uniform(.8, 1.1), q * .5, LEAF[int(r.integers(1, 4))], w=.8) for t in np.arange(0, 360, 36)]
def square(s, L, x, y, R):
    """the square round the old weigh house: bricks laid in fans, a ring of young elms, benches, two bicycles"""
    r = np.random.default_rng(4); m = (L.at(L.out, *np.meshgrid(np.arange(x - 62, x + 62, .25), np.arange(y - 52, y + 60, .25))) > 3).astype(np.uint8); yy, xx = np.mgrid[y - 52:y + 60:.25, x - 62:x + 62:.25]; m &= (((xx - x) / 60) ** 2 + ((yy - y) / 54) ** 2 < 1).astype(np.uint8); S = Shape((m > 0, x - 62, y - 52, 124.))
    fan = lambda X, Y: (np.hypot(((X + 7 * (np.floor(Y / 7) % 2)) % 14) - 7, Y % 7) / 1.9) % 2
    s.area(S, lambda X, Y: np.where((fan(X, Y) > 1)[:, None], ramp(['#b88468', '#d0a080', '#e4bc9a'], drift(X / 9, Y / 9)), ramp(['#d8b494', '#f0d4b4', '#fdeccf'], drift(X / 9 + 5, Y / 9))), lambda X, Y: np.degrees(np.arctan2(Y % 7, ((X + 7 * (np.floor(Y / 7) % 2)) % 14) - 7)) + 90, 'long', 1.1, 3.4, wild=.02, vary=.04)
    b = min(L.b0, key=lambda b: np.hypot(*(b['mid'] - P(x - 5, y - 8))) + (0 if 250 < b['m2'] < 1500 else 99)); c = b['mid']; b = {**b, 'q': [c + (z - c) * 1.4 for z in b['q'][:1]], 'a': b['a'] * 1.96, 'flat': False}; s.shadow(Shape(b['q'][0]), 6, 2, .6, (.25, .3, .5)); g = ['#38414f', '#5c6a7c', '#8e9caa', '#d0d6d6']; b = {**b, 'roof': g}; roofs(s, L, [b]); q = b['q'][0]; h = cv2.convexHull(q)[:, 0]
    for a in np.linspace(0, len(h), 6)[:-1].astype(int): e = c + (h[a] - c) * .86; spire(s, *e, 5.4, g, 12, 0, 8)
    spire(s, *c, 7, g, 18, 0, 8); a = np.linspace(0, 2 * PI, 11)[:-1] + .2; q = np.stack([x + np.cos(a) * 45, y + 2 + np.sin(a) * 40], 1); q = q[[bool(S.inside(u[0], u[1])) for u in q]]; crowns(s, L, q[:, 0], q[:, 1], np.full(len(q), 7.4), [[LEAF, ['#6b7a2c', '#a5b040', '#dcd46a', '#f6ee9e']]], 0, 3)
    for a in np.linspace(.5, 6.6, 7)[:-1]: e = P(x + math.cos(a) * 30, y + 4 + math.sin(a) * 28); s.area(place(box(-6, -1.7, 12, 3.4), *e, math.degrees(a) + 90), WOOD, math.degrees(a) + 90, 'long', .8, 8, pad=1.4) if S.inside(e[0], e[1]) else 0
    for a, b, t, k_ in ((22, 26, 10, '#d8392c'), (-26, 24, 170, '#e8b52e'), (30, -20, 80, '#2f6fae')): man(s, x + a, y + b, t, .8, k_)
def causeway(s, L, x, y, R, a=(270, 137), b=(152, 372)):
    """the way out to the island, dry only at low water: sand on both sides, the row of concrete teeth, seals asleep on the bar"""
    q = spread(np.float32([a, b]), 60); d = (q[-1] - q[0]) / np.hypot(*(q[-1] - q[0])); n = P(-d[1], d[0]); r = np.random.default_rng(3); w = 16 + 16 * drift(np.arange(60) / 7., np.zeros(60)) ; w = w * np.clip((30.5 - np.abs(np.arange(60) - 29.5)) / 7, .12, 1) ** .6; o = np.vstack([q + n * w[:, None], (q - n * (w * .8)[::-1, None])[::-1]])
    s.area(o, lambda X, Y: ramp(['#8f7a60', '#bfa47c', '#e2cba0', '#f8e9c4'], np.clip(.52 + (drift(X / 16, Y / 5) - .5) * 1., 0, 1)), 10, 'long', 1.1, 9, wild=.2); 
    for _ in range(9): e = q[r.integers(6, 54)] + n * r.uniform(-13, 13); s.area(ellipse(*e, r.uniform(4, 9), r.uniform(1.5, 3), 12), ['#5f93ab', '#a9c9db'], 12, 'long', 1., 7)
    deck(s, L, q, 4.6, '#cfc6b4', 2)
    for t in np.linspace(.03, .97, 37): e = q[0] + (q[-1] - q[0]) * t + n * 7.4; s.shadow(band([e, e + SH * 7], [4, 1.4]), 0, .9, .5, (.25, .3, .5)); spire(s, *e, 3.1, ['#6d6a68', '#9a9690', '#cfc8ba', '#fffaf0'], 0, 20, 4, False)
    for a_, b_, t, k in ((62, -14, 24, 1.1), (44, 22, 62, .95), (84, 18, 8, .95)):
        c = q[30] + P(a_, b_) - n * 0; s.area(ellipse(*(c + P(0, 3)), 25, 13, 10), ['#8f7a60', '#c9ae84', '#f0dcb0'], 10, 'long', 1., 7) ; f = at_(*c, t, k); o = curve(np.float32([(19, 0), (14, -4), (4, -6.6), (-8, -5), (-17, -1.6), (-24, -4.4), (-22, 0), (-24, 4.4), (-17, 1.6), (-8, 5), (4, 6.6), (14, 4), (19, 0)]), 5); s.shadow(f(o), 3, 1.6, .55); A(s, f, o, ['#4a4c58', '#7f828c', '#c6c6c4'], t, 'long', .85, 5, 0, 1.); [s.leaf(*f([(6, 5 * z)])[0], t + 60 * z, 7 * k, 3 * k, '#565864', w=.7) for z in (-1, 1)]; s.knots(*f([(20, 0)]).T, 1.1, '#1d1c24'); e = f(r.normal(0, 1, (9, 2)) * (7, 2.4)); s.knots(*e.T, .7, '#3c3e4a')
def turfhouse(s, L, x, y, R, turn=-12):
    """two log houses and a store with grass growing on their roofs round a yard, snow on it, birch wood stacked, a kick sled with its tracks"""
    r = np.random.default_rng(6); F = at_(x, y, turn, 1.); s.line(F(curve(np.float32([(-60, 42), (-20, 22), (10, 14), (60, 30)]), 8)), 1.1, '#8fa3c0'); s.line(F(curve(np.float32([(-60, 47), (-20, 27), (10, 19), (60, 35)]), 8)), 1.1, '#8fa3c0')
    for a, b, l, w, t in ((-12, -22, 58, 28, 0), (42, 2, 40, 24, 90), (-46, 10, 24, 22, 90)):
        f = at_(*F([(a, b)])[0], turn + t, 1.); s.shadow(f(box(-l / 2, -w / 2, l, w)), 9, 2.2, .6, (.35, .42, .62)); A(s, f, box(-l / 2 - 1.4, -w / 2 - 1, l + 2.8, w + 2), ['#4c2c1c', '#8a5430', '#c08850'], turn + t, 'long', 1., 9)
        for z in (-1, 1): 
            h = float(np.clip(.5 - (at_(0, 0, turn + t, 1.)([(0, z)])[0] @ SH) * .4, 0, 1)); g = lambda X, Y, h=h: ramp(['#4a5a2a', '#7f8f3c', '#b8b85a', '#eae6a8', '#ffffff'], np.clip(h * .72 + .08 + (drift(X / 8, Y / 8) - .5) * .75, 0, 1)); A(s, f, [(-l / 2, 0), (l / 2, 0), (l / 2, z * w / 2), (-l / 2, z * w / 2)], g, turn + t + 90, 'long', 1.1, 7, 0, 0, wild=.4)
        s.line(f([(-l / 2, 0), (l / 2, 0)]), 1.8, '#fffdf4', shadow=.5); [s.line(f([(-l / 2, z * w / 2), (l / 2, z * w / 2)]), 1.7, '#d8b078', shadow=.5) for z in (-1, 1)]
        for _ in range(int(l / 7)): tussock(s, *f([(r.uniform(-l * .45, l * .45), r.uniform(-w * .4, w * .4))])[0], 4.6, ['#5a6a2a', '#98a044', '#d8cc6a', '#fbf2b4'], int(r.integers(999)), .8)
        e = f([(-l * .22, 0)])[0]; s.area(place(box(-3.4, -3.4, 6.8, 6.8), *e, turn + t), ['#6a6870', '#a8a4a4', '#e8e2d8'], None, 'satin', .9, pad=2.4); s.area(place(box(-1.6, -1.6, 3.2, 3.2), *e, turn + t), '#1f1c22', None, 'satin', .8)
        if s.night: s.many(*f([(q, z * (w / 2 + 2)) for q in (-l * .3, 0, l * .3) for z in (-1, 1)]).T, *f([(q + 2, z * (w / 2 + 2)) for q in (-l * .3, 0, l * .3) for z in (-1, 1)]).T, *f([(q + 4, z * (w / 2 + 2)) for q in (-l * .3, 0, l * .3) for z in (-1, 1)]).T, 2.2, '#ffd277', raw=True)
    f = at_(*F([(4, 27)])[0], turn + 14, 1.); [s.line(f([(-16, 5 * z), (16, 5 * z), (20, 3.4 * z)]), 1.3, '#4a5160', shadow=.6) for z in (-1, 1)]; A(s, f, box(2, -5, 9, 10), ['#8c2a1c', '#d04a30', '#f49a74'], turn + 104, 'satin', .9, 6, 2); s.line(f([(-3, -7), (-3, 7)]), 1.9, '#c8925a', shadow=.7)
def playground(s, L, x, y, R):
    """a playground from above: the sandpit with its castle, the red slide, two swings, the roundabout, children"""
    r = np.random.default_rng(2); o = ellipse(x, y, 50, 42, n=60); d = o - P(x, y); o = P(x, y) + d * (1 + .16 * (drift(d[:, 0] / 22 + 2, d[:, 1] / 22) - .5))[:, None]; s.area(o, ['#c08a54', '#ecc088', '#fce4b8'], 12, 'long', 1.1, 8, pad=1.4, form=.25); s.line(np.vstack([o, o[:1]]), 1.8, '#fbf1dc', shadow=.6)
    f = at_(x - 24, y + 12, 10, 1.); A(s, f, ellipse(0, 0, 17, 14, 0, 8), WOOD, 'rim', 'long', 1., 6, 1.6); A(s, f, ellipse(0, 0, 14, 11, 0, 8), ['#d9b478', '#f5dda6', '#fff6d4'], None, 'long', 1., 5, 0, 0); [spire(s, *f([(a, b)])[0], q, ['#a87c48', '#d9b274', '#f6dca2', '#fff4cc'], 5, 0, 8) for a, b, q in ((-3, 0, 4.4), (3.6, -3.4, 2.8), (4, 3.4, 3))]; A(s, f, ellipse(-9, 5, 2.2), ['#1f5fa0', '#5fa8dc'], None, 'satin', .7, 3, .9)
    f = at_(x + 20, y + 20, -28, 1.); s.shadow(f(box(-20, -5, 40, 10)), 6, 2, .55); A(s, f, box(-20, -5, 9.6, 10), WOOD, -28, 'satin', .9, 6, 2); A(s, f, [(-11, -4), (20, -4), (23, 0), (20, 4), (-11, 4)], ['#a81c18', '#e8412c', '#ff9c78'], -28, 'long', 1., 10, 1, 0); [s.line(f([(-11, 4 * z), (20, 4 * z)]), 1.5, '#ffd9b8', shadow=.6) for z in (-1, 1)]
    f = at_(x + 18, y - 20, 14, 1.); s.shadow(f(box(-22, -1.5, 44, 3)), 12, 1.6, .5); [s.line(f([(z * 20 - 3, -9), (z * 20, 0), (z * 20 - 3, 9)]), 1.8, '#2f6fae', shadow=.6) for z in (-1, 1)]; s.line(f([(-20, 0), (20, 0)]), 2.6, '#3f8fd0', shadow=.7)
    for a, c, q in ((-9, '#e8b52e', 8), (9, '#d8392c', -6)): [s.line(f([(a + z * 2.6, 0), (a + z * 2.6, q)]), .7, '#5a5a60') for z in (-1, 1)]; A(s, f, box(a - 4, q - 1.4, 8, 3), ['#24242c', '#5a5a64'], 14, 'satin', .8, 5, 2); A(s, f, ellipse(a, q, 3.4, 2.6), c, None, 'satin', .8, 4, 1); s.knots(*f([(a, q - .4)]).T, 1.8, '#5a3a26')
    c = P(x - 20, y - 21); s.shadow(ellipse(*c, 12), 4, 2, .5)
    for i in range(6): a = np.linspace(i, i + 1, 7) * PI / 3; s.area(np.vstack([c, c + np.stack([np.cos(a), np.sin(a)], 1) * 12]), ('#d8392c', '#f6efdc', '#2f8a7a')[i % 3], math.degrees(a[3]), 'satin', 1.)
    [s.line([c, c + P(math.cos(a), math.sin(a)) * 11], 1.1, '#e8e4d8', shadow=.6) for a in np.arange(6) * PI / 3]; s.knots([c[0]], [c[1]], 2.4, '#e8b52e')
    for a, b, t, k_ in ((-30, 14, 0, '#f0b52e'), (0, 4, 40, '#7a5bb8'), (-28, -26, 90, '#2f6fae')): man(s, x + a, y + b, t, .85, k_, '#5a3a26')
def plansheet(s, L, x, y, R, turn=-10):
    """a competition: the park as a plan on a great sheet laid over its own meadow, its corners rolled, the scale and the pencil on it"""
    f = at_(x, y, turn, 1.); o = [(-50, -34), (50, -34), (50, 34), (-50, 34)]; s.shadow(f(o), 4, 2.4, .6, (.25, .3, .5)); A(s, f, o, ['#ddd5c2', '#fbf6e8', '#fffef8'], turn, 'laid', 1., 22, 0, 0, flat=1, vary=.008, under=1, shadow=.1); s.line(f([(-46, -30), (46, -30), (46, 30), (-46, 30), (-46, -30)]), .8, INK_, shadow=.1)
    A(s, f, curve(np.float32([(-46, 10), (-20, 4), (4, 14), (24, 6), (46, 12), (46, 20), (24, 14), (4, 22), (-20, 12), (-46, 18)]), 5), ['#2f6fae', '#7fb0d8'], turn, 'long', .95, 7); s.line(f(curve(np.float32([(-40, -30), (-24, -8), (6, -14), (30, -4), (46, -20)]), 7)), 2.2, '#d9a05a', shadow=.2); s.line(f(curve(np.float32([(-24, -8), (-10, 6), (-6, 30)]), 7)), 1.7, '#d9a05a', shadow=.2)
    r = np.random.default_rng(3)
    for _ in range(24): e = f([(r.uniform(-42, 42), r.choice([r.uniform(-27, -14), r.uniform(21, 28)]))])[0]; q = r.uniform(2.6, 4.6); s.area(ellipse(*e, q), ('#8fae4a', '#b8c868', '#5f8a4a')[r.integers(3)], 'out', 'long', .75, 3); s.line(ellipse(*e, q, n=13), .5, '#33442a', shadow=.1)
    [A(s, f, box(a, b, 9, 6), ['#c8452e', '#f08a64'], turn, 'satin', .8) for a, b in ((-8, -26), (18, -18), (-36, -20))]
    for z in (-1, 1): A(s, f, box(z * 50 - 3.4, -35, 6.8, 70, 3), ['#b8ac90', '#f3ead4', '#fffef6'], turn, 'satin', .9, 7, 2.4, 1.)
    g = at_(*f([(12, 26)])[0], turn + 8, 1.); A(s, g, box(-34, -3.6, 68, 7.2), ['#c9a24a', '#f0cc74', '#fff0b4'], turn + 98, 'satin', .9, 6, 2.4); [s.line(g([(a, -3.4), (a, -3.4 + (3.6 if i % 5 == 0 else 2))]), .6, INK_, shadow=.1) for i, a in enumerate(np.linspace(-31, 31, 32))]
    g = at_(*f([(20, -4)])[0], turn - 38, 1.); s.shadow(g(box(-20, -1.6, 40, 3.2)), 3, 1, .5); s.line(g([(-18, 0), (15, 0)]), 3.1, '#d8392c', shadow=.6); s.line(g([(15, 0), (20, 0)]), [3, 1.2], '#efc894'); s.line(g([(20, 0), (22.5, 0)]), 1.1, INK_)
def digger(s, L, x, y, R, turn=-32, k=1.):
    """a yellow excavator at a trench: tracks, cab, boom and bucket, the heap it has made, the foreman's string"""
    f = at_(x, y, turn, k); r = np.random.default_rng(5); A(s, f, curve(np.float32([(34, -34), (52, -30), (60, 0), (54, 34), (38, 36), (42, 6), (34, -34)]), 5), ['#2c1f1a', '#4e3729', '#7a5a40'], turn + 90, 'long', 1.1, 6, 0, -.7); c = f([(18, 40)])[0]; s.shadow(ellipse(*c, 22, 15), 5, 3, .5); s.area(ellipse(*c, 22, 15, turn), ['#6a4830', '#9c7048', '#d4a672'], None, 'long', 1.1, 5, form=1., wild=.6)
    for z in (-1, 1):
        s.shadow(f(box(-24, z * 13 - 5, 46, 10, 4)), 3, 1.6, .55); A(s, f, box(-24, z * 13 - 5, 46, 10, 4), ['#24242a', '#4c4c54', '#8a8a90'], turn + 90, 'satin', 1.2, 6, 0, .8); [s.line(f([(a, z * 13 - 4.6), (a, z * 13 + 4.6)]), .9, '#17171c') for a in np.arange(-20, 21, 4)]
    s.shadow(f(box(-26, -13, 40, 26, 4)), 7, 2.2, .6, (.25, .3, .5)); Y_ = ['#b8720c', '#f2b020', '#ffe070']; A(s, f, [(-28, -9), (-22, -13), (12, -13), (14, 0), (12, 13), (-22, 13), (-28, 9)], Y_, turn, 'long', 1.05, 9, 1.4, .8); A(s, f, box(-25, -9, 11, 18, 2), ['#33333a', '#5e5e66'], turn + 90, 'satin', .9, 6); A(s, f, box(-6, 2, 18, 10.4, 2), ['#1f3044', '#4f7a98', '#bfe0ea'], turn + 90, 'satin', .95, 6, 1.4)
    s.shadow(f([(8, -7), (56, -6), (56, 1), (8, 0)]), 11, 2, .55, (.25, .3, .5)); A(s, f, [(6, -7.6), (36, -6.6), (36, -.6), (6, .4)], Y_, turn, 'long', 1., 9, 1.5, .9); A(s, f, [(33, -5.8), (55, -5), (55, -1.6), (33, -1.4)], Y_, turn, 'long', 1., 8, 1.4, .9); s.line(f([(12, -3.6), (32, -3.6)]), 1.6, '#e6e8e8', shadow=.6); A(s, f, [(53, -10), (63, -10), (65, -3.4), (63, 3.4), (53, 3.4)], ['#4a4a52', '#7e7e88', '#c0c0c4'], turn, 'satin', 1., 6, 1.6); [s.line(f([(63.4, v), (67.4, v)]), 1.5, '#e8e4da') for v in (-8.6, -5.2, -1.6, 2)]
def cyclist(s, L, x, y, R, k=1.):
    """a red cycle track beside the stream, on it somebody on a Dutch bicycle, with a crate of plants in front"""
    c = [l[0] for l in L.lines + L.span if l[1] in ('path', 'minor', 'tertiary', 'secondary', 'service') and length(l[0]) > 60]; p = min(c, key=lambda q: np.hypot(*(spread(q, 40) - P(x, y)).T).min()); q = spread(p, max(8, int(length(p) / 3))); lay(s, q, 13, '#c8604a'); [s.line(q + 0, 1., '#fbeedd', 'run', gap=6, on=6)]; i = int(np.argmin(np.hypot(*(q - P(x, y)).T))); i = int(np.clip(i, 1, len(q) - 2)); d = q[i + 1] - q[i - 1]; turn = math.degrees(math.atan2(d[1], d[0])); f = at_(*q[i], turn, k)
    e = q[i]; s.shadow(band([e, e + SH * 34], [15, 9]), 0, 2, .5, (.25, .3, .5)); [s.shadow(f(ellipse(z * 25, 0, 13, 2)), 5, 1.4, .5) for z in (-1, 1)]; [A(s, f, ellipse(z * 25, 0, 13, 2.1), ['#1c1c22', '#3c3c44'], turn, 'satin', .9, 6) for z in (-1, 1)]; s.line(f([(-25, 0), (25, 0)]), 2.2, '#2f8a7a', shadow=.6); s.line(f([(12, -12), (17, -6), (18, 0), (17, 6), (12, 12)]), 1.9, '#d4d8d8', shadow=.7)
    A(s, f, box(24, -9, 14, 18), WOOD, turn + 90, 'satin', .9, 6, 2.4); [tussock(s, *f([(31 + a, b)])[0], 6, LEAF, 9 + int(b), .85) for a, b in ((-2, -4), (2, 4))]
    for z in (-1, 1): A(s, f, band([(-6, 4 * z), (4, 7.4 * z), (6, 4 * z)], [6.4, 5.4, 4]), ['#22304e', '#3f5684', '#88a0c4'], None, 'long', .85, 5, 1); A(s, f, band([(-1, 9 * z), (8, 12.6 * z), (13, 10 * z)], [6.4, 5, 3.8]), ['#a8780c', '#f0b52e', '#ffe690'], None, 'long', .85, 5, 1.2)
    A(s, f, ellipse(-3, 0, 8, 12.4), ['#a8780c', '#f0b52e', '#ffe690'], turn + 90, 'long', .95, 6, 2, .9); s.shadow(f(ellipse(1, 0, 6)), 2.4, 1.4, .5); A(s, f, ellipse(1, 0, 6.4, 5.8), ['#5a2a18', '#9a5430', '#d8925c'], 'rim', 'long', .8, 4, 1, .9)
def snake(s, L, x, y, R):
    """the orange cycle bridge that winds between the houses over the water, as the plan has it, and those who ride there"""
    Q = [spread(p, max(4, int(length(p) / 2))) for p, c, sub in L.span if c == 'path' and length(p) > 20 and 95 < p[:, 0].mean() < 246 and np.hypot(*(p.mean(0) - P(x, y))) < R]; r = np.random.default_rng(2)
    for q in Q: s.shadow(band(q, [8, 8]), 9, 2.4, .6, (.2, .28, .5))
    for q in Q:
        lay(s, q, 7.4, '#f07820'); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1); [s.line(q + n * z * 4.1, 1.2, '#fff6e6', shadow=.6) for z in (-1, 1)]
        for i in range(8, len(q) - 5, 17): e, t = q[i] + n[i] * r.choice([-1.7, 1.7]), math.degrees(math.atan2(d[i][1], d[i][0])); f = at_(*e, t, .62); s.line(f([(-9, 0), (9, 0)]), 1.3, INK_, shadow=.6); s.line(f([(4.6, -4), (5.6, 0), (4.6, 4)]), .9, '#e8e8e4'); A(s, f, ellipse(0, 0, 3.2, 5), ('#2f6fae', '#f3ead6', '#2f8a7a')[i % 3], t + 90, 'satin', .7, 4, .8); s.knots(*f([(.6, 0)]).T, 1.7, '#4a2c20')
def hopscotch(s, L, x, y, R, turn=-24):
    """the schoolyard: hopscotch from earth to heaven, a circle to play in, two trees with a round bench, satchels, children"""
    f = at_(x, y, turn, 1.); o = [(-54, -34), (54, -34), (54, 34), (-54, 34)]; A(s, f, o, ['#6a5a78', '#9484a0', '#c0b0c4'], turn, 'laid', 1.1, 12, 1.4, 0); s.line(np.vstack([f(o), f(o[:1])]), 1.9, '#f6ead2', shadow=.6); C = ('#f2c53a', '#fffaf0', '#e8604a', '#7fc4c8')
    sq = [(-44, 0), (-32, 0), (-20, -6), (-20, 6), (-8, 0), (4, -6), (4, 6), (16, 0)]
    for i, (a, b) in enumerate(sq): A(s, f, box(a - 5.3, b - 5.3, 10.6, 10.6), C[i % 4], turn + 90 * (i % 2), 'satin', 1.1, 7, .8, .2); s.line(np.vstack([f(box(a - 5.6, b - 5.6, 11.2, 11.2)), f([(a - 5.6, b - 5.6)])]), 1., '#fffdf4', shadow=.4)
    a = np.linspace(-PI / 2, PI / 2, 14); A(s, f, np.stack([22.5 + np.cos(a) * 12, np.sin(a) * 12], 1), '#7fc4c8', turn + 90, 'satin', 1.1, 7, .8, .2); s.knots(*f([(28, 0)]).T, 2.6, '#f2c53a')
    for a, b in ((-38, -22), (40, 23)): e = f([(a, b)])[0]; s.area(ellipse(*e, 12.5, n=8), WOOD, 'out', 'long', 1., 5, pad=2); s.area(ellipse(*e, 8), ['#4a3428', '#6b4a35'], 'rim', 'long', .9, 4); crowns(s, L, e[:1], e[1:], np.float32([9.5]), [[LEAF]], 0, int(b + 30))
    for a, b, t, c in ((-6, 1, 0, '#d8392c'), (20, 24, 40, '#2f6fae'), (28, 18, 200, '#f0b52e'), (44, -20, 80, '#2f8a7a'), (-26, 23, 10, '#7a5bb8')): man(s, *f([(a, b)])[0], turn + t, .95, c, '#5a3a26')
    A(s, f, ellipse(10, 25, 2.4), ['#d8d0c0', '#fffaf0'], None, 'satin', .7, 3, 1); [A(s, f, box(a, -29, 6, 7, 1.4), c, turn + 90, 'satin', .8, 5, 1.6) for a, c in ((2, '#d8392c'), (11, '#2f6fae'), (20, '#2f8a7a'))]
def groynes(s, L, x, y, R, turn=78, n=3, gap=50, l=46, dir_=172):
    """groynes of dark basalt reaching into the Waal, the eddy behind each, sand between them; a barge goes by"""
    r = np.random.default_rng(3); g = P(math.cos(math.radians(dir_)), math.sin(math.radians(dir_)))
    for i in range(n):
        a = P(x, y) + g * gap * (i - (n - 1) / 2) + P(0, r.normal(0, 2)); t = math.radians(turn + r.normal(0, 3)); d = P(math.cos(t), math.sin(t)); b = a + d * l; e = a + d * l * .55 - g * -15
        for q in np.linspace(3, 13, 6): s.line(ellipse(*(a + d * l * .66 - g * 15), q, q * .7, dir_, 26)[:22], 1.1, ('#cfe4ee', '#8fbbd8')[int(q) % 2], shadow=.1, alpha=.85)
        q = band(spread(np.float32([a - d * 8, b]), 12), [15, 13, 11, 9]); s.shadow(q, 5, 2.2, .66, (.2, .28, .5)); s.area(q, ['#33343e', '#5c5c66', '#94929a'], turn, 'long', 1., 6, pad=1); p = spread(np.float32([a - d * 5, b]), 26)
        for e in np.vstack([p + P(-d[1], d[0]) * z for z in (-3.4, 0, 3.4)]) + r.normal(0, .8, (78, 2)): v = r.uniform(1.7, 3.1); s.area(ellipse(*e, v, v * .75, r.uniform(0, 180)), [['#3c3d48', '#6f6f7a', '#bdbac0'], ['#54505a', '#8f8a90', '#d9d3d0']][r.integers(2)], None, 'satin', .75, pad=.7, form=.8)
        s.line(spread(np.float32([a, b]), 8), 1., '#7f9a4a', shadow=.4); c = b - d * 3; s.shadow(band([c, c + SH * 16], [3, 2]), 0, 1, .55, (.2, .28, .5)); s.area(ellipse(*c, 3.6), '#d8392c', None, 'satin', .8, pad=1.4); s.knots(*c[:, None], 1.6, '#fffaf0')
def barge(s, L, x, y, R, turn, long=92):
    f = at_(x, y, turn, long / 100); [s.line(f([(-46, z * 6), (-66, z * 11), (-90, z * 19)]), [1.6, .6], '#e2eef2', shadow=0, alpha=.8) for z in (-1, 1)]; o = curve(np.float32([(-48, -7), (36, -8), (47, -4), (51, 0), (47, 4), (36, 8), (-48, 7), (-50, 0), (-48, -7)]), 4); s.shadow(f(o), 5, 2, .66, (.2, .28, .5)); A(s, f, o, ['#1f2c44', '#3d5478', '#8ca4c0'], turn, 'long', 1., 10); [A(s, f, box(a, -5.2, 18, 10.4), ['#9c4a2c', '#d07a4c', '#f4b488'] if i % 2 else ['#c8a45a', '#ecd08a', '#fff0be'], turn + 90, 'satin', 1., 7, .8, .5) for i, a in enumerate((-26, -7, 12))]; A(s, f, box(-45, -5.4, 15, 10.8, 1), ['#b8b4aa', '#f3eee2', '#ffffff'], turn + 90, 'satin', .95, 6, 2, .5); A(s, f, box(-37, -4.4, 4, 8.8), ['#1f3044', '#6a90a8'], turn + 90, 'satin', .8); s.line(f([(36, 0), (46, 0)]), 1.1, '#e8c06a')
def swans(s, L, x, y, R):
    """swans on the Alster, and the rings they draw"""
    for i, (a, b, t, k) in enumerate(((0, 0, -28, 1.05), (-42, 27, -12, .95), (24, 38, -50, .9), (60, 8, -36, .85))):
        f = at_(x + a, y + b, t, k); [s.line(f([(-14, z * 8), (-30, z * 14), (-46, z * 22)]), [1.4, .6], '#d9e8ee', shadow=0, alpha=.8) for z in (-1, 1)]; o = curve(np.float32([(-24, 0), (-17, -7), (-4, -11), (9, -8.6), (15, 0), (9, 8.6), (-4, 11), (-17, 7), (-24, 0)]), 5); s.shadow(f(o), 6, 2.2, .6, (.2, .28, .5)); W_ = ['#b9c4d2', '#f3f1ea', '#ffffff']; A(s, f, o, W_, t, 'long', .95, 7, 0, .8)
        for z in (-1, 1): A(s, f, curve(np.float32([(8, 2 * z), (4, 9.6 * z), (-9, 9 * z), (-22, 2.4 * z), (-10, 2 * z), (8, 2 * z)]), 5), W_, t, 'long', .9, 6, 1.4, .8); [s.line(f([(2 - q * 5, 8.8 * z - q * z), (-9 - q * 4, (5.4 - q * 1.1) * z)]), .8, '#aebaca') for q in range(4)]
        n = curve(np.float32([(11, 0), (19, 2.5 * (-1) ** i), (25, 0), (30, -1.4 * (-1) ** i)]), 6); s.shadow(f(band(n, [5, 4])), 4, 1.6, .5, (.2, .28, .5)); A(s, f, band(n, [6.4, 4.4, 4]), W_, None, 'long', .85, 5, 1, .8); e = f(n)[-1]; g = at_(*e, t, k); A(s, g, ellipse(1.4, 0, 4.2, 3.2), W_, t, 'satin', .8, 4, .8); A(s, g, [(4.4, -1.8), (11, -1), (11, 1), (4.4, 1.8)], '#ee7a24', t, 'satin', .8, 5, .4); s.line(g([(3.6, -2), (5, 0), (3.6, 2)]), 1., INK_)
def fountain(s, L, x, y, R):
    r = np.random.default_rng(1); s.area(ellipse(x, y, 15, 13), ['#8fbbd8', '#d6e8ee', '#ffffff'], 'rim', 'long', 1., 5, form=0, under=.4); a = r.uniform(0, 6.3, 60); l = r.uniform(5, 15, 60); s.many(np.full(60, x), np.full(60, y), x + np.cos(a) * l * .6 + 1, y + np.sin(a) * l * .6 - 1.4, x + np.cos(a) * l + SH[0] * 3, y + np.sin(a) * l, 1.1, np.float32([[1, 1, 1]] * 60), shadow=.35); s.knots([x], [y], 2.6, '#ffffff')
def opera(s, L, x, y, R):
    """the house one walks on: white marble folded down into the fjord, the glass foyer, the metal tower, people everywhere"""
    b = max((b for b in L.b0 if np.hypot(*(b['mid'] - P(x, y))) < 45), key=lambda b: b['a']); q = b['q'][0]; r = np.random.default_rng(3); S = Shape(q); c = b['mid']; w = P(-.72, .69); o = np.vstack([q, q[(q @ w).argsort()[-3:]] + w * 13]); o = cv2.convexHull(np.float32(o))[:, 0]; s.shadow(o, 6, 2.4, .55, (.2, .28, .5)); an = cv2.minAreaRect(q)[2]
    fold_ = lambda X, Y: np.floor((X * .52 + Y * .85) / 25) % 2 * .22 + np.floor((X * .9 - Y * .42) / 33) % 2 * .16
    s.area(o, lambda X, Y: ramp(['#a9b2c2', '#dfe1e2', '#fbf7ec', '#ffffff'], np.clip(.42 + fold_(X, Y) + (drift(X / 12, Y / 4) - .5) * .28, 0, 1)), lambda X, Y: an + 40 * (fold_(X, Y) > .2), 'long', 1.1, 13, wild=.02, vary=.02); s.line(np.vstack([o, o[:1]]), 1.6, '#ffffff', shadow=.7)
    for i in range(9): e = c + (o[i % len(o)] - c); s.line([c, e], .7, '#9aa6ba', shadow=.35) if i < len(o) else 0
    f = at_(*c, an, 1.); s.shadow(f(box(-20, -15, 40, 30)), 11, 2.4, .6, (.25, .3, .5)); A(s, f, box(-20, -15, 40, 30), ['#8c97a8', '#c6ced6', '#f4f6f4'], an + 90, 'satin', 1.2, 8, 0, .3); [s.line(f([(a, -14.5), (a, 14.5)]), .7, '#8c97a8') for a in np.arange(-16, 20, 5)]; A(s, f, [(-26, 15), (24, 15), (18, 23), (-20, 23)], ['#1f4a68', '#4f8fae', '#c4e6ec'], an + 90, 'satin', 1., 7, 1.2, .3)
    if s.night: s.many(*f([(a, 16) for a in range(-22, 21, 4)]).T, *f([(a, 19) for a in range(-21, 22, 4)]).T, *f([(a, 22) for a in range(-20, 23, 4)]).T, 2.4, '#ffd98a', raw=True)
    X, Y = r.uniform(S.x, S.x + S.w, 90), r.uniform(S.y, S.y + S.h, 90); g = Shape(o); k = 0
    for u, v in zip(X, Y):
        if k < 17 and g.inside(u, v) and np.hypot(u - c[0], v - c[1]) > 28: man(s, u, v, r.uniform(0, 360), .6, ('#d8392c', '#f0b52e', '#2f6fae', '#2f8a7a', '#7a5bb8')[k % 5]); k += 1
def footbridge(s, L, x, y, R, turn=6, long=112):
    """a footbridge in one light curve over the canal: planks across, a rail on both sides, three trestles in the water, two people who meet"""
    f = at_(x, y, turn, long / 112); c = curve(np.float32([(-56, 12), (-26, -3), (4, -8), (32, -3), (56, 11)]), 12); q = f(c); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); W_ = 15; s.shadow(band(q, [W_, W_]), 10, 3, .66, (.2, .28, .5))
    for t in (.3, .5, .7): i = int(t * len(q)); s.line([q[i] - n[i] * 13, q[i] + n[i] * 13], 3.4, '#4a3428', shadow=.6); s.knots(*np.stack([q[i] - n[i] * 13, q[i] + n[i] * 13]).T, 2.4, '#7d5a42')
    m = int(length(q) / 2.9); t = spread(q, m); d2 = np.gradient(t, axis=0); d2 /= np.hypot(*d2.T)[:, None]; n2 = np.stack([-d2[:, 1], d2[:, 0]], 1); r = np.random.default_rng(3); a, b = t + n2 * (W_ / 2 + r.normal(0, .3, (m, 1))), t - n2 * (W_ / 2 + r.normal(0, .3, (m, 1))); s._under(Shape(band(q, [W_, W_])), lambda X, Y: np.broadcast_to(rgb('#6a4a2c'), (np.size(X), 3)), .8); s.many(*a.T, *t.T, *b.T, 3.3, ramp(['#b07a40', '#dcae6c', '#fbdfa8'], r.random(m)), shadow=.5, arch=.12)
    for z in (-1, 1): u = q + n * z * (W_ / 2 + 1); s.shadow(band(u, [2, 2]), 4, 1, .5); s.line(u, 1.9, '#b8402a', shadow=.7); v = spread(u, 17); s.knots(*v.T, 1.5, '#fff3da')
    for i, z, c_ in ((int(len(q) * .42), -2.6, '#2f6fae'), (int(len(q) * .56), 2.6, '#f0b52e')): man(s, *(q[i] + n[i] * z), turn + 90, .95, c_)
def pingpong(s, L, x, y, R, turn=-18):
    """a table of concrete in the park, with its steel net, two who play, their bicycles in the grass"""
    f = at_(x, y, turn, 1.); s.area(f(ellipse(0, 0, 56, 36)), ['#b99a68', '#dcc08c', '#f4e2b6'], turn, 'long', 1.1, 9, wild=.3); s.shadow(f(box(-28, -16, 56, 32)), 9, 2.4, .62, (.25, .3, .5)); A(s, f, box(-28, -16, 56, 32, 2), ['#2a6a5c', '#4c9a84', '#a4d8bc'], turn, 'laid', 1.05, 12, 2, 0); s.line(f([(-26.4, -14.4), (26.4, -14.4), (26.4, 14.4), (-26.4, 14.4), (-26.4, -14.4)]), 1.4, '#fffaf0', shadow=.2); s.line(f([(-26, 0), (26, 0)]), 1., '#fffaf0', shadow=.2); s.shadow(f(box(-1, -18, 2, 36)), 5, 1.2, .5); s.line(f([(0, -18.5), (0, 18.5)]), 2.6, '#d4d8da', 'cord', tie='#6f7a86', shadow=.7)
    s.shadow(ellipse(*(f([(9, -6)])[0] + SH * 8), 1.8), 0, .8, .6); A(s, f, ellipse(9, -6, 2.6), ['#e0d8c4', '#ffffff'], None, 'satin', .7, 3, 1)
    for z, c, h in ((-1, ['#9c2418', '#dc4a30', '#ff9a78'], '#e6c06a'), (1, ['#1c3c70', '#3a6cae', '#9cc0e4'], '#3a2620')):
        g = at_(*f([(z * 42, z * 3)])[0], turn + (180 if z > 0 else 0), 1.15); s.shadow(band([P(*g([(0, 0)])[0]), P(*g([(0, 0)])[0]) + SH * 26], [13, 8]), 0, 1.6, .55, (.25, .3, .5)); A(s, g, ellipse(0, 0, 5.4, 10), c, turn + 90, 'long', .9, 5, 1.6, .9); A(s, g, band([(1, 8), (9, 11), (14, 6)], [4.4, 3.4, 3]), c, None, 'long', .8, 4, .8); A(s, g, ellipse(17, 4, 4, 3.4), ['#8c1c18', '#d8392c'], None, 'satin', .8, 4, 1); A(s, g, band([(1, -8), (7, -10)], [4.2, 3]), c, None, 'long', .8, 4, .8); s.area(g(ellipse(1, 0, 4.6)), [mix(h, '#000000', .4), h, mix(h, '#ffffff', .4)], 'rim', 'long', .8, 3, pad=1, form=.9)
def tvtower(s, L, x, y, R):
    """the tower on the Alex: its long shadow with the ball over the roofs, the ball itself from above"""
    e = P(x, y) - SH * 0; t = e + SH * 92; s.line([e, t], 3.4, '#1b1f3a', shadow=0, alpha=.42); s.line([t, t + SH * 34], 1.4, '#1b1f3a', shadow=0, alpha=.42); s.shadow(ellipse(*(e + SH * 78), 8.6), 0, 1.4, .55, (.25, .28, .5)); s.shadow(ellipse(x, y, 10), 4, 2, .6); s.area(ellipse(x, y, 10.5), ['#66788c', '#b8c6d0', '#ffffff'], 'rim', 'long', .95, 5, pad=2, form=1.); s.line(ellipse(x, y, 7, 7, n=25), .8, '#5a6c80'); s.area(ellipse(x, y, 3), ['#a82018', '#f0604a'], None, 'satin', .8, pad=1.4); s.knots([x], [y], 1.2, '#fffaf0')
def portfolio(s, L, x, y, R, turn=-62):
    """her portfolio lies on the quay: black boards, the ribbon untied, drawings of parks looking out of it"""
    f = at_(x, y, turn, 1.); r = np.random.default_rng(4)
    for a, b, t, c in ((10, -8, 7, 0), (4, 6, -9, 1)):
        g = at_(*f([(a, b)])[0], turn + t, 1.); s.shadow(g(box(-34, -22, 68, 44)), 3, 1.6, .5); A(s, g, box(-34, -22, 68, 44), ['#ddd5c2', '#fbf6e8', '#fffef8'], turn + t, 'laid', 1., 18, 0, 0, flat=1, vary=.01, under=1, shadow=.1); A(s, g, curve(np.float32([(-30, 4), (0, -6), (31, 2), (31, 12), (0, 4), (-30, 14)]), 5), ['#2f6fae', '#8fbce0'], turn, 'long', .95, 7); [(s.area(ellipse(*e, q), ('#8fae4a', '#5f8a4a', '#d9a94e')[int(q * 7) % 3], 'out', 'long', .8, 3)) for e, q in ((g([(u, v)])[0], w) for u, v, w in ((25, -14, 5), (30, -4, 3.6), (14, -15, 4.2), (28, 17, 3.6), (0, -16, 4), (-14, -15, 3.4)))]
    g = at_(*f([(-9, 0)])[0], turn, 1.); s.shadow(g(box(-34, -26, 60, 52)), 4, 2, .62, (.25, .3, .5)); A(s, g, box(-34, -26, 58, 52, 1.5), ['#1a1922', '#33323f', '#63637a'], turn + 90, 'satin', 1.15, 9, 1.4, .3); A(s, g, box(-34, -26, 9, 52), ['#7a1c18', '#b83428', '#ec7a5c'], turn + 90, 'satin', 1.1, 7, .4, .6); s.line(g(curve(np.float32([(23, 0), (33, 5), (42, -3), (52, 6), (60, 2)]), 7)), 2.1, '#d8392c', shadow=.7); s.line(g(curve(np.float32([(23, 2), (30, -8), (41, -12), (50, -9)]), 7)), 2.1, '#d8392c', shadow=.7); A(s, g, box(-12, -10, 24, 15), ['#e0d6c0', '#fbf4e2'], turn, 'laid', .9, 9, .8, 0)
def stopped(s, L, x, y, R, turn=-66):
    """a square that was never begun: pegs and string round it, the first slabs, red and white barriers, a heap of sand with grass on it"""
    f = at_(x, y, turn, 1.); o = [(-40, -20), (40, -20), (40, 20), (-40, 20)]; A(s, f, o, ['#8a6a48', '#b8946a', '#dcbd92'], turn, 'long', 1.1, 8, 0, 0, wild=.3); r = np.random.default_rng(5)
    for i in range(4):
        for j in range(3 - i // 2): A(s, f, box(-38 + i * 9.4, -18 + j * 9.4, 8.6, 8.6), [['#a8a098', '#dcd4c6', '#fffaf0'], ['#8f8a90', '#c0bac0', '#ece6e4']][(i + j) % 2], turn + 90 * ((i + j) % 2), 'satin', 1., 6, 1.2, .3)
    c = f([(20, 5)])[0]; s.shadow(ellipse(*c, 15, 11), 4, 2.4, .5); s.area(ellipse(*c, 15, 11, turn), ['#c39a62', '#ecc98e', '#fff0c4'], None, 'long', 1., 5, form=1.); [tussock(s, *(c + r.normal(0, 5, 2)), 5.4, LEAF, i, .85) for i in range(4)]
    q = f([(-44, -24), (44, -24), (44, 24), (-44, 24), (-44, -24)]); [s.line(spread(np.float32([a, b]), 6), 1., '#fffaf0', shadow=.6) for a, b in zip(q[:-1], q[1:])]
    for p in list(q[:4]) + [(q[0] + q[1]) / 2, (q[2] + q[3]) / 2]: s.shadow(band([p, p + SH * 17], [5, 4]), 0, .9, .6, (.25, .3, .5)); s.area(place(box(-3.3, -3.3, 6.6, 6.6), *p, turn + 20), ['#7e1c1c', '#c9302a', '#f06a4e'], turn, 'satin', .85, pad=1.4)
    for a, b, t in ((-24, 33, 4), (10, 34, -5), (54, 2, 86)):
        g = at_(*f([(a, b)])[0], turn + t, 1.); s.shadow(g(box(-15, -2.4, 30, 4.8)), 6, 1.6, .55, (.25, .3, .5)); [A(s, g, [(-15 + i * 5, -2.4), (-10 + i * 5, -2.4), (-10 + i * 5, 2.4), (-15 + i * 5, 2.4)], ('#d8392c', '#fffaf0')[i % 2], turn + t + 90, 'satin', 1., 5, .6, .2) for i in range(6)]; [s.line(g([(z * 12, -6), (z * 12, 6)]), 2, '#3c3c46', shadow=.6) for z in (-1, 1)]
def ferry(s, L, x, y, R, turn=-52, long=74):
    """the ferry has just left: its white wake leads back to the quay"""
    f = at_(x, y, turn, long / 74); r = np.random.default_rng(6); n = 260; u = r.uniform(0, 1, n) ** 1.2; z = r.normal(0, 1, n); a, b = -36 - u * 92, z * (4 + u * 8); l = r.uniform(3, 9, n); p, q, v = f(np.stack([a - l, b * 1.05], 1)), f(np.stack([a, b], 1)), f(np.stack([a + l, b * .95], 1)); s.many(*p.T, *q.T, *v.T, 1.2, mix(np.broadcast_to(rgb('#ffffff'), (n, 3)), np.broadcast_to(rgb('#8fbbd8'), (n, 3)), u * .8), shadow=.1, alpha=.9); [s.line(f(curve(np.float32([(20, z * 9), (-10, z * 17), (-60, z * 34)]), 6)), [1.6, .5], '#e6f0f2', shadow=0, alpha=.85) for z in (-1, 1)]
    o = curve(np.float32([(-37, -9), (12, -11), (28, -7.4), (38, 0), (28, 7.4), (12, 11), (-37, 9), (-39, 0), (-37, -9)]), 5); s.shadow(f(o), 6, 2.2, .66, (.2, .28, .5)); A(s, f, o, ['#a8b0ba', '#f0eee6', '#ffffff'], turn, 'long', 1., 9, 0, .5); s.line(np.vstack([f(o)]), 1.6, '#1f5a9c', shadow=.5); A(s, f, box(-32, -7.4, 44, 14.8, 2), ['#b9c2ca', '#fbf8ee', '#ffffff'], turn + 90, 'satin', 1.1, 8, 2.4, .4); A(s, f, box(13, -6, 8, 12, 2), ['#1f3044', '#4f7a98', '#bfe0ea'], turn + 90, 'satin', .95, 6, 1.4); [s.line(f([(a, -6), (a, 6)]), 1.6, '#c98a4a', shadow=.5) for a in (-28, -24, -20, -16)]; A(s, f, box(-8, -3, 10, 6), ['#1f5a9c', '#5f9ad4'], turn, 'satin', .9, 5, 1.6)
    for a, b, c in ((-22, -3, '#d8392c'), (-18, 3, '#f0b52e'), (-26, 2, '#2f8a7a'), (30, 0, '#d8392c')): s.knots(*f([(a, b)]).T, 2.1, c)
THING = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__}
