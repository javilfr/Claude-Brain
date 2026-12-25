"""python3 paint.py phone|desk scale scene.exr out.png [nowords]   lays the picture, from far to near."""
import sys, os, math, time
import numpy as np, cv2, OpenEXR
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hand, sky, land
from hand import hexc, lin2s, Sheet, paint, scatter, lines
from land import fbm, vnoise, smooth
from scene_view import VIEW

ID = dict(land=1, water=2, town=3, roof=4, train=5, peg=6, gauge=7, rod=8, nora=9, easel=10, sheet=11, table=12, folder=13, laptop=14, screen=15, photo=16, letters=17, bridge=18, card=19, thermos=20, stone=21, pencil=22, stool=23, church=24, sluice=25, small=26, keys=27)


def load(path):
    ch = {}
    for p in OpenEXR.File(path).parts:
        for k, c in p.channels.items(): ch[k] = c.pixels
    g = lambda n: ch['ViewLayer.' + n]
    return dict(c=g('Combined')[..., :3], a=g('Combined')[..., 3], P=np.stack([g('Position.' + i) for i in 'XYZ'], -1), N=np.stack([g('Normal.' + i) for i in 'XYZ'], -1), I=np.round(g('Object Index.X')).astype(np.int32), D=g('Diffuse Color'))


def grade(c, ex=1.0, sat=1.12):
    c = np.maximum(c, 0) * ex
    c = c * (1 + c / 6.) / (1 + c * .62)          # soft shoulder, so that light paper keeps its tone
    s = lin2s(c).astype(np.float32)
    l = s.mean(-1, keepdims=True)
    return np.clip(l + (s - l) * sat, 0, 1).astype(np.float32)


class Picture:
    def __init__(p, which, scale, exr):
        p.v = VIEW[which]; p.which = which; p.k = scale
        p.d = load(exr)
        h, w = p.d['I'].shape
        p.h, p.w = h, w
        p.sky = sky.sky(p.v, scale)[:h, :w]
        I = p.d['I'] * (p.d['a'] > .5)
        T = grade(p.d['c'], 1.0)
        P = p.d['P']; dist = np.hypot(P[..., 0], P[..., 1])
        haze = 1 - np.exp(-np.maximum(dist - 60, 0) / 1500)
        T = T * (1 - haze[..., None]) + hexc('#dfe4df') * haze[..., None]
        p.dist = dist
        # what the eye does with the light: papers warm and bright, the water as blue as the sky it carries, shadows never black
        def tune(names, gain, sat=1., lift=(0, 0, 0)):
            m = np.isin(I, [ID[n] for n in names]); c = T[m]; l = c.mean(-1, keepdims=True); c = (l + (c - l) * sat) * np.array(gain, np.float32)
            T[m] = np.clip(1 - np.maximum(1 - c, 0) if lift == (0, 0, 0) else c + (1 - np.clip(l, 0, 1)) ** 3 * np.array(lift, np.float32), 0, 1)
        m = np.isin(I, [ID[n] for n in ('folder', 'photo', 'letters', 'bridge', 'card')]); c = T[m]; l = c.mean(-1, keepdims=True)
        al = p.d['D'][m]; hi, lo_ = al.max(-1, keepdims=True), al.min(-1, keepdims=True)
        bare = np.clip((lo_ / (hi + 1e-4) - .62) * 6, 0, 1) * np.clip((hi - .45) * 5, 0, 1)      # bare paper only, never what is painted on it
        cool = np.clip((c[:, 2:] - c[:, :1] + .02) * 3, 0, 1) * bare      # in the shade grey violet rather than sky blue
        c = c * (1 - .62 * cool) + (l * np.array([1.0, .985, 1.02], np.float32)) * .62 * cool
        T[m] = np.clip(np.clip(c * np.array([1.19, 1.11, 1.0], np.float32), 0, 1) ** .78, 0, 1)
        # the mud of the banks: layers of silt, slumps, a wet shine near the water
        m = I == ID['land']; X_, Y_, Z_ = P[m].T; bk = np.zeros(len(X_), np.float32)
        ok = Y_ < 170
        _, w_ = land.ground(X_[ok], Y_[ok], False); bk[ok] = smooth(.25, .6, w_['bank']) * (1 - w_['dike'])
        la = fbm(X_ * .5 + 2, Z_ * 9 + .5 * fbm(X_ * .8, Y_ * .8, 2, 402), 4, 401); lb = fbm(X_ * 2.2, Y_ * 2.2, 3, 403)
        c = T[m]; e = c * (1 + (.55 * la + .30 * lb)[:, None]) + np.array([.055, .030, .020], np.float32) * (1 + la[:, None] * 1.6)
        wet = smooth(-.66, -.93, Z_) * smooth(-.1, .5, lb + .3 * la); e = e * (1 - .45 * wet[:, None]) + np.array([.46, .56, .70], np.float32) * .45 * wet[:, None]
        T[m] = np.clip(c * (1 - bk[:, None]) + e * bk[:, None], 0, 1); p.bank = np.zeros(I.shape, np.float32); p.bank[m] = bk
        tune(('peg', 'rod', 'gauge'), (1.24, 1.17, 1.06), 1.12, (.03, .03, .03))
        tune(('nora', 'easel', 'stool'), (1.08, 1.04, 1.0), 1.06, (.03, .03, .05))
        tune(('sheet',), (1.12, 1.09, 1.02), 1.15)
        tune(('water',), (.96, 1.10, 1.20), 1.45, (.01, .04, .09))
        tune(('land',), (1.05, 1.03, 1.0), 1.10, (.05, .06, .13))
        tune(('table',), (1.05, 1.02, .98), 1.05, (.02, .02, .06))
        tune(('town', 'roof', 'church'), (1.05, 1.03, 1.0), .94, (.05, .05, .09))
        p.T = np.where((I == 0)[..., None], p.sky, T).astype(np.float32)
        p.I = I
        p.S = Sheet(h, w, scale); p.S.own[:] = I
        p.r = np.random.default_rng(8)

    def m(p, *names): return np.isin(p.I, [ID[n] for n in names])

    def xy(p, x, y, z):
        """where a point of the world lies on the sheet"""
        return (p.v['hx'] + p.v['f'] * x / y) * p.k, (p.v['hy'] + p.v['f'] * (land.EYE - z) / y) * p.k


def do_sky(p):
    m = p.I == 0
    m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5))).astype(bool)
    m[int((p.v['hy'] + 6) * p.k):] = False
    paint(p.S, p.sky, m, sizes=((26, 6), (13, 5), (6, 4.5), (3., 5)), ang=0., angmix=.75, n=24, jit=1.2, thr=(0, .03, .035, .05), dry=.22, wild=.10, streak=.06, flowsig=9)


def do_town(p):
    S, T = p.S, p.T
    paint(S, T, p.m('town', 'church', 'sluice'), sizes=((6, 2.5), (3.2, 2.6), (1.8, 3)), n=26, thr=(0, .03, .03), jit=1.5, dry=.1, bend=.02, wild=.05, flowsig=3, soft=.3, streak=.05)
    paint(S, T, p.m('roof'), sizes=((6, 2.5), (3, 2.6), (1.7, 3)), n=16, thr=(0, .03, .03), jit=2.5, dry=.1, bend=.02, wild=.08, flowsig=3, soft=.25, streak=.08)
    trees(p)
    for n in ('sluice', 'train'): S.can[p.m(n)] = T[p.m(n)]
    paint(S, T, p.m('sluice'), sizes=((4, 2.5), (1.8, 3)), n=14, thr=(0, .03), jit=1.5, dry=.1, flowsig=3, soft=.3, streak=.05)
    paint(S, T, p.m('train'), sizes=((5, 5), (2.6, 4), (1.5, 4)), n=14, ang=0., angmix=.8, thr=(0, .025, .025), jit=1, dry=.05, bend=.0, wild=.03, flowsig=3, streak=.03)


def do_land(p):
    S, T, k, r = p.S, p.T, p.k, p.r
    L = p.m('land'); P = p.d['P']
    paint(S, T, L, idd=ID['land'], sizes=((13, 3.5), (6, 3), (3, 3)), ang=0., angmix=.7, n=30, jit=2.2, thr=(0, .05, .05), dry=.18, wild=.22, flowsig=5)


def feet(p):
    """what has been driven into the ground stands in the grass: a shadow, then blades before it"""
    import pegs
    S, k, r, v = p.S, p.k, np.random.default_rng(52), p.v
    P = pegs.pegs(p.which); t = [q for q in P if q['today']][0]
    todo = [(q['x'], q['y'], .10 * max(1, q['h']), q['kind']) for q in P] + [(t['x'] - .36, t['y'] + .05, .06, 'rod')]
    Tb = cv2.GaussianBlur(p.T, (0, 0), 2 * k)
    for x, y, w, kind in todo:
        z = float(land.ground(np.array([x]), np.array([y]))[0][0]); cx, cy = p.xy(x, y, z); u = v['f'] / y * k
        n = 26 if kind != 'no' else 44; L = w * 2.2 if kind != 'no' else .55
        if not (0 <= int(cy) < p.h and 0 <= int(cx) < p.w): continue
        for j in range(int(n * min(1, 24 / y + .25))):
            bx = cx + r.normal(0, L) * u; by = cy + abs(r.normal(.05, .05)) * u; h = r.uniform(.12, .26) * u
            ix, iy = int(np.clip(bx, 0, p.w - 1)), int(np.clip(by, 0, p.h - 1))
            if p.I[iy, ix] != ID['land']: continue
            c = Tb[iy, ix] * r.uniform(.65, 1.25); c = c if r.random() < .6 else c * .4 + hexc(r.choice(['#e9cf8e', '#f4efe2', '#8a9450'])) * .6
            S.lay(bx, by, bx + r.normal(-.22, .3) * h, by - h, np.clip(c, 0, 1), max(1.1, .020 * u), bend=r.normal(0, .08), t0=0, t1=.8, op=.95, dry=.05)


def smooth_edges(p):
    """a brush leaves no steps: along every contour the colour is drawn once more in the direction of the contour"""
    S = p.S; I = p.I; e = np.zeros(I.shape, np.uint8)
    e[:, 1:] |= I[:, 1:] != I[:, :-1]; e[1:] |= I[1:] != I[:-1]
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3))).astype(np.float32), (0, 0), .8)[..., None]
    a, _, _ = hand.flow(S.can, 2.2)
    yy, xx = np.mgrid[0:p.h, 0:p.w].astype(np.float32); c = np.cos(a).astype(np.float32); s_ = np.sin(a).astype(np.float32)
    acc = 0; W = 0
    for t in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6):
        w = math.exp(-(t / 2.6) ** 2); acc = acc + w * cv2.remap(S.can, xx + c * t, yy + s_ * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); W += w
    S.can[:] = S.can * (1 - np.minimum(1, e * 1.3)) + acc / W * np.minimum(1, e * 1.3)


def do_water(p):
    W = p.m('water')
    paint(p.S, p.T, W, idd=ID['water'], sizes=((9, 7), (4.5, 7), (2.4, 8)), ang=0., angmix=.15, n=22, jit=1.5, thr=(0, .03, .035), dry=.2, wild=.03, bend=.02, flowsig=4, streak=.07)


def grass(p, mask, dens=1., hmul=1., after=None):
    """the marsh is laid blade by blade, tuft by tuft, the far ones first"""
    S, T, k, r, P = p.S, p.T, p.k, p.r, p.d['P']
    x, y = scatter(mask, 4.2 * k / 3 / dens ** .5, r)
    ix, iy = x.astype(int), y.astype(int)
    X, Y, Z = P[iy, ix].T
    d = np.maximum(Y, 1)
    _, w = land.ground(X, Y, False)
    ok = (w['bank'] < .32)
    x, y, ix, iy, X, Y, Z, d = [q[ok] for q in (x, y, ix, iy, X, Y, Z, d)]
    dike = w['dike'][ok] > .5
    # tall and short stands, as they grow
    st = smooth(-.25, .45, fbm(X * .35, Y * .30, 3, 301))
    kind = fbm(X * .13, Y * .16, 3, 311)
    hh = np.where(dike, .10, .10 + .34 * st) * hmul
    px = np.maximum(hh * p.v['f'] / d * k, 1.5 * k)
    # not everywhere: open patches of rime stay open
    keep = r.random(len(x)) < np.where(dike, .75, .30 + .7 * st) * np.clip(px / (3 * k), .35, 1)
    x, y, ix, iy, X, Y, d, px, kind, dike = [q[keep] for q in (x, y, ix, iy, X, Y, d, px, kind, dike)]
    o = np.argsort(y + r.normal(0, 1.2 * k, len(y)))
    x, y, ix, iy, X, Y, d, px, kind, dike = [q[o] for q in (x, y, ix, iy, X, Y, d, px, kind, dike)]
    pick = hand.tints(T, mask, 34, r, .2)
    Tb = cv2.GaussianBlur(T, (0, 0), .9 * k)
    base = Tb[iy, ix]
    lum = base.mean(1)
    nb = 5
    xs, ys, x1, y1, c, ww, bd = [], [], [], [], [], [], []
    for j in range(nb):
        n = len(x)
        fan = (j - (nb - 1) / 2) / nb * 1.1 + r.normal(0, .12, n)
        lean = -.22 + fan * .9
        L = px * r.uniform(.6, 1.15, n)
        bx = x + fan * px * .22 + r.normal(0, .4 * k / 3, n)
        xs.append(bx); ys.append(y + r.uniform(0, .10, n) * px)
        x1.append(bx + lean * L); y1.append(y - L * np.sqrt(np.maximum(.2, 1 - lean ** 2)))
        t = r.normal(0, 1, (n, 1))
        cc = base * (1 + .13 * t)
        # those that catch the sun: straw gold; those with rime: nearly white, in the shade blue
        sun = (lum > .47) & (r.random(n) < .32)
        cc = np.where(sun[:, None], cc * .45 + hexc('#f0cf86') * .62, cc)
        rime = r.random(n) < .13
        cc = np.where(rime[:, None], np.where((lum > .45)[:, None], hexc('#fbf6ea'), hexc('#b9cbe2')) * .8 + cc * .2, cc)
        dark = r.random(n) < .20
        cc = np.where(dark[:, None], cc * np.array([.62, .58, .60]), cc)
        c.append(cc); ww.append(np.clip(px * .085, .42 * k, 1.35 * k) * r.uniform(.7, 1.3, n)); bd.append(-np.abs(r.normal(.06, .06, n)) * np.sign(lean + .01) * -1)
    Q = lambda a: np.stack(a, 1).reshape(-1, *a[0].shape[1:])
    col = pick(np.clip(Q(c), 0, 1), .8)
    S.lay(Q(xs), Q(ys), Q(x1), Q(y1), col, Q(ww), bend=Q(bd), t0=.0, t1=.75, op=.92, dry=.10, streak=.05)


def stalks(p, n=70):
    """tall couch grass and dead sea aster close by, each stem for itself, with rime on the side away from the sun"""
    S, k, v, r = p.S, p.k, p.v, np.random.default_rng(41)
    got = 0
    for _ in range(4000):
        if got >= n: break
        d = r.uniform(5.5, 15); X = r.uniform((0 - v['hx']) / v['f'], (v['w'] - v['hx']) / v['f']) * d
        z, w = land.ground(np.array([X]), np.array([d]), False)
        if w['bank'][0] > .1: continue
        x, y = p.xy(X, d, z[0]); 
        if not (0 <= int(y) < p.h and 0 <= int(x) < p.w) or p.I[int(y), int(x)] != ID['land']: continue
        if fbm(np.array([X * .5]), np.array([d * .4]), 3, 77)[0] < -.05: continue
        u = v['f'] / d * k; h = r.uniform(.34, .62) * u; ln = r.normal(-.20, .10) * h; got += 1
        q = [(x + ln * t ** 1.8, y - h * t) for t in np.linspace(0, 1, 7)]
        lit = r.random() < .75; c = hexc('#e9cd8c') if lit else hexc('#a98a5c')
        lines(S, [q], c, max(1.2, .010 * u), taper=0)
        if r.random() < .68:           # the ear: spikelets left and right
            for t in np.linspace(.70, 1.0, 9):
                a = np.array([x + ln * t ** 1.8, y - h * t]); s_ = 1 if int(t * 100) % 2 else -1; e = a + np.array([s_ * .020 - .012, -.034]) * u
                S.lay(*a, *e, c * r.uniform(.9, 1.12), .014 * u, op=1, t0=.3, t1=.6, dry=0)
            S.lay(*(np.array(q[-3]) + [-.010 * u, 0]), *(np.array(q[-1]) + [-.010 * u, 0]), hexc('#fbf7ee'), .008 * u, op=.85, dry=.2)



def do_small(p):
    S, T = p.S, p.T
    for n, a in (('sluice', None), ('peg', math.pi / 2), ('gauge', None), ('rod', math.pi / 2)):
        paint(S, T, p.m(n), idd=ID[n], sizes=((5, 3), (2.4, 3), (1.4, 3)), n=16, ang=a, angmix=.6, thr=(0, .02, .02), jit=1, dry=.03, bend=.01, wild=.04, flowsig=2, streak=.05, soft=.4)


def trees(p):
    """bare limes, poplars and thorns round the town, limb by limb, the west wind in all of them"""
    S, k, r, v = p.S, p.k, np.random.default_rng(31), p.v
    x0, x1 = (0 - v['hx']) / v['f'], (v['w'] - v['hx']) / v['f']
    todo = []
    n = int(26 * (x1 - x0) / .75)
    for i in range(n):
        d = r.uniform(330, 620); X = r.uniform(x0, x1) * d; h = r.uniform(9, 17) * (1.15 if r.random() < .2 else 1)
        if X < -.27 * d: continue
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


def island(p):
    """Fanoe across the flats: a low pale line of dunes and a little wood"""
    if p.which != 'desk': return
    S, k, r, v = p.S, p.k, np.random.default_rng(61), p.v
    m = p.m('water') | (p.I == 0); H = v['hy'] * k
    for x in np.arange(-10, 232, 1.6):
        e = (1 - smooth(150, 232, x)) * smooth(-40, 20, x); h = (2.2 + 2.6 * max(0, fbm(np.array([x * .035]), np.array([.3]), 4, 88)[0] + .2)) * e
        if h < .4: continue
        c = hexc(r.choice(['#c9c3ae', '#d9cfb2', '#a9b3a4', '#93a39b'])) if x < 120 or r.random() < .7 else hexc('#7f9389')
        S.lay(x * k, H + .8 * k, (x + 1.2) * k, H - h * k, c, 2.0 * k, t0=0, t1=.3, op=.9, dry=0)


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
    S = p.S; c = S.can[Y0:Y1, X0:X1]; A = f(al)[..., None]; before = c.copy()
    c[:] = f(T)
    full = np.zeros((p.h, p.w, 3), np.float32); full[Y0:Y1, X0:X1] = f(T); m = np.zeros((p.h, p.w), bool); m[Y0:Y1, X0:X1] = f(al) > .3
    own = S.own[Y0:Y1, X0:X1].copy(); S.own[m] = 998
    paint(S, full, m, idd=998, sizes=((4.5, 3), (2.2, 3.4), (1.3, 3.4)), n=9, thr=(0, .05, .05), jit=1.2, dry=.05, bend=.05, wild=.05, flowsig=3, streak=.10, soft=.2)
    S.own[Y0:Y1, X0:X1] = own
    c[:] = before * (1 - A) + c * A


FLOCK = {'phone': [   # which bird, where, how wide, turned
    (2, 100, 230, 44, 5), (4, 58, 245, 40, 9), (1, 146, 214, 39, 3), (10, 172, 240, 30, 0), (3, 196, 206, 36, -2), (12, 230, 222, 29, 4), (9, 258, 199, 29, 0), (8, 350, 224, 23, 5), (14, 30, 318, 36, -4),
    (11, 308, 194, 27, -4), (13, 332, 205, 24, 0), (7, 348, 188, 24, 4), (17, 370, 199, 20, 0), (16, 122, 254, 24, 0), (15, 66, 326, 26, 14)],
    'desk': [(2, 590, 226, 64, 5), (4, 530, 246, 60, 9), (1, 664, 200, 58, 3), (10, 694, 246, 46, 0), (3, 748, 184, 54, -2), (12, 796, 218, 44, 4), (9, 842, 180, 44, 0), (11, 918, 164, 42, -4), (8, 896, 212, 37, 5), (13, 980, 188, 35, 0), (7, 1012, 154, 34, 4), (17, 1066, 170, 29, 0), (16, 620, 268, 36, 0),
             (14, 238, 378, 58, -4), (15, 334, 362, 42, 14), (3, 292, 344, 46, 10), (2, 168, 352, 48, 14), (17, 1106, 142, 28, 6), (13, 1150, 160, 27, 3)]}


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


GROUND = {'phone': [(38, 352, 15, 'graze', -1), (58, 356, 16, 'up', -1), (80, 350, 14, 'graze', 1), (30, 366, 17, 'walk', -1), (98, 358, 15, 'graze', -1), (52, 338, 11, 'graze', 1), (24, 340, 11, 'up', 1), (76, 337, 10.5, 'walk', -1), (112, 344, 12, 'up', -1)],
    'desk': [(120, 408, 24, 'graze', -1), (152, 414, 25, 'up', -1), (188, 405, 22, 'graze', 1), (96, 430, 27, 'walk', -1), (226, 416, 24, 'graze', -1), (262, 402, 20, 'up', 1), (150, 386, 17, 'graze', 1), (90, 389, 17, 'up', 1), (204, 384, 16, 'walk', -1), (250, 382, 15, 'graze', -1), (296, 392, 18, 'up', -1), (330, 404, 20, 'graze', -1),
             (62, 405, 21, 'graze', 1), (176, 372, 13, 'up', 1), (128, 370, 12.5, 'graze', -1), (222, 368, 12, 'graze', 1), (356, 386, 15, 'graze', 1), (70, 374, 13, 'graze', -1)]}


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
        c = hexc(col) * (1 + r.normal(0, .07, (len(xs), 1))) + r.normal(0, .007, (len(xs), 3)) + (r.random((len(xs), 1)) < .16) * (hexc('#2f6b8f') - hexc(col)) * .28
        S.lay(xs - dx, ys - dy, xs + dx, ys + dy, np.clip(c, 0, 1), r.uniform(5, 11, len(xs)) * k / 3, op=.75, dry=.35, idd=999, streak=.30)
        S.own[:] = own
        L[:] = before * (1 - a[..., None]) + L * a[..., None]
    put(big, font[0], size, x, y, font[1], ink, True)
    put(line, font[2], s2, x2, y2, font[3], ink2, False)
    if small: put(small, font[2], s3, x2, y3, font[4], ink2, False)


def do_nora(p):
    S, T = p.S, p.T
    fine = dict(thr=(0, .025, .022, .025), jit=1.2, dry=.10, bend=.06, wild=.08, flowsig=4, streak=.09, soft=.3)
    for n in ('stool', 'easel'): paint(S, T, p.m(n), idd=ID[n], sizes=((5, 4), (2.6, 4), (1.5, 4)), n=16, **fine)
    paint(S, T, p.m('sheet'), idd=ID['sheet'], sizes=((9, 3), (3, 3), (1.6, 3), (1.1, 3)), n=26, **{**fine, 'jit': .5, 'streak': .05, 'soft': .5})
    paint(S, T, p.m('nora'), idd=ID['nora'], sizes=((9, 3.2), (4.6, 3.4), (2.4, 3.6), (1.5, 3.5)), n=34, **fine)


def do_table(p):
    S, T = p.S, p.T
    yaw = math.radians(-3.5)
    paint(S, T, p.m('table'), idd=ID['table'], sizes=((15, 9), (7, 9), (3, 12)), n=18, ang=yaw * .5 + .0, angmix=.0, thr=(0, .025, .03), jit=2.2, dry=.3, bend=.012, wild=.02, streak=.16)
    for n in ('letters', 'bridge', 'photo', 'folder', 'card', 'thermos', 'laptop', 'keys', 'screen', 'stone', 'pencil'):
        paint(S, T, p.m(n), idd=ID[n], sizes=((9, 3), (4, 3), (2, 3), (1.2, 3), (1.1, 2.4)), n=44, thr=(0, .025, .022, .024, .03), jit=.6, dry=.12, bend=.03, wild=.05, flowsig=3, streak=.05, soft=.6)


def write(p):
    words(p, *WORDS[p.which])


F = ('Vollkorn.ttf', 800, 'Vollkorn.ttf', 600, 500)
WORDS = {'phone': ('Vorland', 'Today: send Lübeck. It closes on Sunday.', 'Then the schoolyard for Hamburg.', F, 18, 36, 78, 21, 132, 18.2, 157, 16.5),
         'desk': ('Vorland', 'Today: send Lübeck. It closes on Sunday.', 'Then the schoolyard for Hamburg.', F, 44, 34, 112, 48, 176, 25, 211, 21)}


def main():
    which, k, exr, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
    t = time.time()
    p = Picture(which, k, exr)
    cv2.imwrite(out.replace('.png', '-seen.png'), (p.T[..., ::-1] * 255).astype(np.uint8))
    do_sky(p); island(p); do_town(p); do_land(p); do_water(p)
    grass(p, p.m('land') & (p.d['P'][..., 1] < 150))
    stalks(p, 46 if which == 'phone' else 130)
    do_small(p); feet(p); do_nora(p); do_table(p)
    smooth_edges(p)
    geese(p)
    for g in GROUND[which]: standing(p, *g)
    if 'nowords' not in sys.argv: write(p)
    cv2.imwrite(out, (np.clip(p.S.can, 0, 1)[..., ::-1] * 255).astype(np.uint8))
    print('laid in', round(time.time() - t), 's')


if __name__ == '__main__': main()
