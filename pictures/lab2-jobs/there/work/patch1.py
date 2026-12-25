p='make/paint.py';s=open(p).read()
s=s.replace("""    paint(S, T, p.m('train'),""","""    trees(p)
    for n in ('sluice', 'train'): S.can[p.m(n)] = T[p.m(n)]
    paint(S, T, p.m('sluice'), sizes=((4, 2.5), (1.8, 3)), n=14, thr=(0, .03), jit=1.5, dry=.1, flowsig=3, soft=.3, streak=.05)
    paint(S, T, p.m('train'),""")
s=s.replace("def do_table(p):",'''def trees(p):
    """bare limes, poplars and thorns round the town, limb by limb, the west wind in all of them"""
    S, k, r, v = p.S, p.k, np.random.default_rng(31), p.v
    x0, x1 = (0 - v['hx']) / v['f'], (v['w'] - v['hx']) / v['f']
    todo = []
    n = int(26 * (x1 - x0) / .75)
    for i in range(n):
        d = r.uniform(330, 620); X = r.uniform(x0, x1) * d; h = r.uniform(9, 17) * (1.15 if r.random() < .2 else 1)
        todo.append((d, X, h, r.choice(['lime', 'poplar', 'thorn'], p=[.6, .2, .2])))
    for d, X, h, kind in sorted(todo, reverse=True):
        bx, by = p.xy(X, d, 2.6); u = v['f'] / d * k
        segs = []

        def grow(x, y, a, l, w, lev):
            if lev == 0 or l * u < .7: return
            m = 3 if lev > 2 else 2
            for q in range(m):
                xx = x + math.cos(a) * l / m; yy = y - math.sin(a) * l / m
                segs.append((x, y, xx, yy, w * (1 - .3 * q / m))); x, y = xx, yy; a += r.normal(.02, .10)
                if lev > 1 and (q or lev < 5):
                    for s_ in ((-1, 1) if r.random() < .75 else (r.choice([-1, 1]),)):
                        sp = r.uniform(.3, .55) if kind == 'poplar' else r.uniform(.45, .95)
                        grow(x, y, a + s_ * sp + .05, l * r.uniform(.5, .72), w * .55, lev - 1)
            grow(x, y, a + r.normal(0, .15), l * .62, w * .6, lev - 1)
        grow(0, 0, 1.52, h * (.42 if kind != 'thorn' else .25), .55, 5)
        a = np.array(segs)
        c = hexc('#5b4a4c') * (1 - min(.5, d / 1600)) + hexc('#e6d8c4') * min(.5, d / 1600)
        col = np.where((r.random(len(a)) < .3)[:, None], hexc('#a8764f'), c) * r.uniform(.9, 1.12, (len(a), 1))
        x_, y_ = bx + a[:, [0, 2]] * u, by + a[:, [1, 3]] * u
        S.lay(x_[:, 0], y_[:, 0], x_[:, 1], y_[:, 1], col, np.maximum(.38 * k, a[:, 4] * u), t0=0, t1=0, op=.8, dry=.05, streak=0)


def goose(p, n, cx, cy, size, ang=0., S=None):
    """one bird: outline and shade from its photograph, laid anew in five tones, feather strokes along wing and body"""
    a = cv2.imread(os.path.join(HERE, 'geese', f'{n:02d}.png'), -1).astype(np.float32) / 255
    k = p.k; s = size * k / a.shape[1]
    q = 3                                     # laid three times larger, then set in: the brush for birds is a fine one
    h, w = a.shape[:2]; R = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s)
    W, H = int(w * s * 1.5) + 6, int(max(h, w) * s * 1.5) + 6
    R[0, 2] += W / 2 - w / 2; R[1, 2] += H / 2 - h / 2
    if s < 1: a = cv2.GaussianBlur(a, (0, 0), .35 / s)
    b = cv2.warpAffine(a, R, (W, H), flags=cv2.INTER_LINEAR)
    al = np.clip((b[..., 3] - .42) / .25, 0, 1); rgb = b[..., 2::-1] if False else b[..., :3][..., ::-1]
    L = rgb.mean(-1); L = np.where(al > 0, L, 0)
    t = np.array([hexc(c) for c in ('#191c26', '#43434d', '#8d8984', '#d3cabb', '#fffaf0')])
    e = np.array([.10, .27, .47, .66, .88])
    j = np.clip((L - .08) / .74, 0, 1)
    i = np.abs(j[..., None] - (e - .08) / .80).argmin(-1)
    T = t[i].astype(np.float32); T = cv2.GaussianBlur(T, (0, 0), .45)
    x0, y0 = int(cx * k - W / 2), int(cy * k - H / 2)
    Y0, X0 = max(0, y0), max(0, x0); Y1, X1 = min(p.h, y0 + H), min(p.w, x0 + W)
    if Y1 <= Y0 or X1 <= X0: return
    f = lambda q_: q_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    c = p.S.can[Y0:Y1, X0:X1]; A = f(al)[..., None]; g = p.S.grain[Y0:Y1, X0:X1, None]
    c[:] = c * (1 - A) + f(T) * (1 + .08 * (g - .5)) * A


FLOCK = {'phone': [   # which bird, where, how wide, turned
    (2, 92, 236, 46, 6), (4, 47, 251, 42, 10), (1, 142, 219, 41, 3), (10, 182, 232, 32, 0), (3, 196, 209, 38, -2), (12, 236, 215, 30, 4), (9, 262, 198, 30, 0), (8, 286, 210, 27, 5), (14, 30, 278, 38, -6),
    (11, 312, 193, 29, -4), (13, 336, 203, 25, 0), (7, 352, 187, 25, 4), (17, 372, 197, 21, 0), (16, 118, 262, 25, 0), (15, 74, 281, 26, 12)], 'desk': []}


def geese(p):
    for n, x, y, s, a in FLOCK[p.which]: goose(p, n, x, y, s, a)


def standing(p, x, y, s, pose, face=-1):
    """a goose on the grass, s = its length in points; pose: 'graze', 'up', 'walk'"""
    k = p.k; s = s * k; x *= k; y *= k; S = p.S; f = face
    L = lambda a, b, c, d, col, w, **q: S.lay(x + f * a * s, y - b * s, x + f * c * s, y - d * s, hexc(col), w * s, op=1, dry=0, streak=.04, **q)
    L(-.08, .24, -.10, .0, '#2a2628', .045, t0=0, t1=0); L(.06, .24, .06, .0, '#2a2628', .045, t0=0, t1=0)
    L(-.36, .37, .30, .36, '#e9e3d6', .30, t0=.3, t1=.35); L(-.44, .44, .20, .45, '#8f959c', .19, t0=.7, t1=.3); L(-.58, .42, -.34, .43, '#1c1e26', .08, t0=.5, t1=.1)
    for q in range(4): L(-.32 + q * .13, .53, -.38 + q * .13, .38, '#3c414a', .03, t0=0, t1=0)
    L(.20, .30, .30, .50, '#1c1e26', .22, t0=.2, t1=.3)
    if pose == 'graze': L(.28, .46, .48, .30, '#1c1e26', .11, t0=0, t1=.1); L(.47, .32, .54, .12, '#1c1e26', .09, t0=0, t1=.1); hx, hy = .56, .10
    elif pose == 'walk': L(.28, .48, .46, .74, '#1c1e26', .11, t0=0, t1=0); hx, hy = .50, .78
    else: L(.27, .46, .36, .84, '#1c1e26', .11, t0=0, t1=0); hx, hy = .40, .88
    L(hx - .05, hy + .01, hx + .08, hy, '#fdf6e4', .115, t0=.2, t1=.3); L(hx - .06, hy + .05, hx + .02, hy + .05, '#1c1e26', .05, t0=0, t1=0); L(hx + .08, hy - .01, hx + .15, hy - .03, '#1c1e26', .04, t0=0, t1=.5)


GROUND = {'phone': [(38, 352, 15, 'graze', -1), (58, 356, 16, 'up', -1), (80, 350, 14, 'graze', 1), (30, 366, 17, 'walk', -1), (98, 358, 15, 'graze', -1), (52, 338, 11, 'graze', 1), (24, 340, 11, 'up', 1), (76, 337, 10.5, 'walk', -1), (112, 344, 12, 'up', -1)], 'desk': []}


def words(p, big, line, small, font, x, y, size, x2, y2, s2, y3, s3, ink='#14324d', ink2='#14324d', align='l'):
    """the name is written with a flat brush, stroke by stroke inside its own shape; the lines are kept plain"""
    from PIL import Image, ImageDraw, ImageFont
    k = p.k; S = p.S

    def mask(t, fnt, s, wght=None, q=4):
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', fnt), int(s * k * q))
        if wght: f.set_variation_by_axes([wght])
        b = f.getbbox(t); im = Image.new('L', (b[2] + 8 * q, b[3] + 8 * q)); ImageDraw.Draw(im).text((4 * q, 4 * q), t, font=f, fill=255)
        a = np.asarray(im).astype(np.float32) / 255
        return a, q, (b[0] / q, b[2] / q)

    def put(t, fnt, s, x, y, wght, col, brush):
        a, q, (b0, b1) = mask(t, fnt, s, wght)
        if brush:       # the edge of a brush on rough paper
            n = cv2.GaussianBlur(np.random.default_rng(3).standard_normal(a.shape).astype(np.float32), (0, 0), 2.6 * q * k / 3); n /= n.std()
            a = np.clip((cv2.GaussianBlur(a, (0, 0), .8 * q * k / 3) - .5 + .055 * n) * 5 + .5, 0, 1)
        h, w = a.shape; a = cv2.resize(a, (w // q, h // q), interpolation=cv2.INTER_AREA)
        X, Y = int(x * k), int(y * k); H, W = a.shape
        L = S.can[Y:Y + H, X:X + W]; a = a[:L.shape[0], :L.shape[1]]
        if not brush:
            g = S.grain[Y:Y + H, X:X + W][:a.shape[0], :a.shape[1]]
            L[:] = L * (1 - a[..., None]) + hexc(col) * (1 + .10 * (g[..., None] - .5)) * a[..., None]; return
        before = L.copy()
        full = np.zeros((p.h, p.w), bool); full[Y:Y + a.shape[0], X:X + a.shape[1]] = a > .02
        own = S.own.copy(); S.own[full] = 999
        T = np.tile(hexc(col), (p.h, p.w, 1)).astype(np.float32)
        L[:] = hexc(col)
        r = S.r; ys, xs = scatter(full, 5.5 * k / 3, r)[::-1]
        d = cv2.GaussianBlur(cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5), (0, 0), 1.5 * k / 3)
        ang, _, _ = hand.flow(np.repeat((d / d.max())[..., None], 3, -1), 5 * k / 3)
        th = ang[np.clip((ys - Y).astype(int), 0, a.shape[0] - 1), np.clip((xs - X).astype(int), 0, a.shape[1] - 1)]
        ln = r.uniform(20, 46, len(xs)) * k / 3; dx, dy = np.cos(th) * ln / 2, np.sin(th) * ln / 2
        c = hexc(col) * (1 + r.normal(0, .10, (len(xs), 1))) + r.normal(0, .010, (len(xs), 3)) + (r.random((len(xs), 1)) < .16) * (hexc('#2f6b8f') - hexc(col)) * .55
        S.lay(xs - dx, ys - dy, xs + dx, ys + dy, np.clip(c, 0, 1), r.uniform(5, 11, len(xs)) * k / 3, op=.75, dry=.35, idd=999, streak=.30)
        S.own[:] = own
        L[:] = before * (1 - a[..., None]) + L * a[..., None]
    put(big, font[0], size, x, y, font[1], ink, True)
    put(line, font[2], s2, x2, y2, font[3], ink2, False)
    if small: put(small, font[2], s3, x2, y3, font[4], ink2, False)


def do_table(p):''')
s=s.replace("""def do_table(p):
    S, T = p.S, p.T
""","""def do_nora(p):
    S, T = p.S, p.T
    fine = dict(thr=(0, .025, .022, .025), jit=1.2, dry=.10, bend=.06, wild=.08, flowsig=4, streak=.09, soft=.3)
    for n in ('stool', 'easel'): paint(S, T, p.m(n), idd=ID[n], sizes=((5, 4), (2.6, 4), (1.5, 4)), n=16, **fine)
    paint(S, T, p.m('sheet'), idd=ID['sheet'], sizes=((9, 3), (3, 3), (1.6, 3), (1.1, 3)), n=26, **{**fine, 'jit': .5, 'streak': .05, 'soft': .5})
    paint(S, T, p.m('nora'), idd=ID['nora'], sizes=((9, 3.2), (4.6, 3.4), (2.4, 3.6), (1.5, 3.5)), n=34, **fine)


def do_table(p):
    S, T = p.S, p.T
""",1)
s=s.replace("    do_small(p); do_table(p)\n","""    do_small(p); do_nora(p); do_table(p)
    geese(p)
    for g in GROUND[which]: standing(p, *g)
    if 'nowords' not in sys.argv: write(p)
""")
s=s.replace("def main():","""def write(p):
    words(p, *WORDS[p.which])


F = ('Vollkorn.ttf', 800, 'Vollkorn.ttf', 600, 500)
WORDS = {'phone': ('Vorland', 'Today: send Lübeck. It closes on Sunday.', 'Then the schoolyard for Hamburg.', F, 18, 36, 78, 21, 132, 18.2, 157, 16.5),
         'desk': ('Vorland', 'Today: send Lübeck. It closes on Sunday.', 'Then the schoolyard for Hamburg.', F, 40, 40, 110, 40, 150, 24, 184, 20)}


def main():""")
open(p,'w').write(s)
