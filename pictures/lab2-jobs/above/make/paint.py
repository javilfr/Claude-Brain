"""Paints a view out of thousands of single strokes: python3 make/paint.py phone|desk [out.png] [--nowords]"""
import sys, os, json, math, time, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import exr, land, geese
from brush import Brush, paper
from views import VIEWS
from scipy.ndimage import gaussian_filter as G, binary_erosion, binary_dilation, distance_transform_edt as edt
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def linr(a): return np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)
class Picture:
    def __init__(s, view):
        t = time.time(); s.v = v = VIEWS[view]; land.look(v); s.view = view; R = exr.read(f'{HERE}/../tmp/{view}.exr'); s.meta = json.load(open(f'{HERE}/../tmp/{view}.json'))
        g = lambda n, q='RGB': np.stack([R[f'ViewLayer.{n}.ViewLayer.{n}.{c}'] for c in q], -1).astype('f4')
        s.alb = g('Diffuse Color'); s.lit = g('Diffuse Direct') + g('Diffuse Indirect'); s.N = g('Normal', 'XYZ'); s.P = g('Position', 'XYZ'); s.id = R['ViewLayer.Object Index.ViewLayer.Object Index.X'].round().astype(int); s.comb = g('Combined'); s.H, s.W = s.id.shape; s.px = v['px'] * s.W / (v['size'][0] * v['px'])
        s.names = {b: a for a, b in s.meta['ids'].items()}; s.no = s.meta['ids']; s.cam = np.array(v['cam']); s.depth = np.where(s.id > 0, np.linalg.norm(s.P - s.cam, axis=-1), 1e9)
        x0, x1, y0, y1 = v['deck']; gap = np.isin(s.id, [s.no['ground'], s.no['under']]) & (s.P[..., 0] > x0 + .1) & (s.P[..., 0] < x1 - .1) & (s.P[..., 1] > y0) & (s.P[..., 1] < y1 - .03); s.no['gap'] = 99; s.names[99] = 'gap'; gap |= (s.id == s.no['deck']) & (s.N[..., 1] < -.5) & (s.P[..., 1] > y0 + .1); s.id[gap] = 99; s.alb[gap] = .012; s.depth[gap] = .1; dk = (s.id == s.no['deck']).astype('u1'); op = cv2.morphologyEx(dk, cv2.MORPH_OPEN, np.ones((4, 5), 'u1')); s.id[(dk > 0) & (op == 0)] = 99; nl, lb = cv2.connectedComponents(op, connectivity=4); k = lb > 0; s.id[k] = 1000 + lb[k]; del s.no['deck']
        for i in range(1, nl): s.no[f'deck{i}'] = 1000 + i; s.names[1000 + i] = f'deck{i}'
        s.y, s.x = np.mgrid[:s.H, :s.W].astype('f4'); s.target(); s.k = s.px / 3
        print('read', round(time.time() - t, 1))
    def mask(s, *names): return np.isin(s.id, [i for n, i in s.no.items() if n in names or any(q.endswith('*') and n.startswith(q[:-1]) for q in names)])
    def project(s, P):
        q = np.asarray(P, float) - s.cam; a = math.radians(s.v['pitch']); b = math.radians(s.v.get('yaw', 0)); X = q[..., 0] * math.cos(b) - q[..., 1] * math.sin(b); Y = q[..., 0] * math.sin(b) + q[..., 1] * math.cos(b); Z = q[..., 2]; f = s.v['f'] * s.px
        z = Y * math.cos(a) - Z * math.sin(a); u = Y * math.sin(a) + Z * math.cos(a); return s.W / 2 + f * X / z, s.H / 2 - f * u / z, z
    # ---- the colours the strokes are dipped in
    def target(s):
        L = s.lit.mean(-1); deck = s.mask('deck*'); flat = np.median(L[deck]); s.shade = np.clip((L / flat - .52) / .42, 0, 1); s.shade = np.where(deck, G(s.shade, 1.2), s.shade)
        cool, warm = np.array([.33, .37, .60]), np.array([1.20, 1.07, .86]); t = s.shade[..., None]; gr = s.mask('ground'); t = np.where(gr[..., None], .22 + .78 * t, t); far = np.clip((s.depth - 60) / 420, 0, 1)[..., None] * np.where(s.mask('ribe*', 'dom*', 'train'), .45, 1.)[..., None]
        T = s.alb * (cool * (1 - t) + warm * t) * (1 + .3 * np.clip(L / flat - 1.3, 0, 1.2))[..., None]
        T = np.where((s.id > 0)[..., None], T * (1 - .30 * far) + np.array([.62, .70, .72]) * .30 * far, 0); T = srgb(T)
        g = T.mean(-1, keepdims=True); T = g + (T - g) * 1.16
        s.T = np.clip(T, 0, 1).astype('f4')
        mn = s.mask('men'); q = np.clip((L / flat - .4) / 2.3, 0, 1)[..., None]; s.T[mn] = (hexc('#6f8bab') + (hexc('#fffcf2') - hexc('#6f8bab')) * q)[mn]
        w = s.mask('water'); c = srgb(np.clip(s.comb * 1.0, 0, 1)); s.T[w] = c[w]; k = w & (s.depth > 90); q = np.clip((s.depth - 90) / 90, 0, 1)[..., None] * .5; s.T[k] = (s.T * (1 - q) + np.array(hexc('#a8d2e0')) * q)[k]; s.sky()
    def sky(s):
        """a clear winter morning: warm at the rim, thin high ice cloud combed by the wind"""
        hz = s.H * 0; m = s.id == 0; f = s.v['f'] * s.px; a = np.arctan((s.H / 2 - s.y) / f) - math.radians(s.v['pitch']); a = np.degrees(a); s.alt = a
        top = s.v.get('skytop', 21.); u = np.clip(a / top, 0, 1); K = [0, .10, .26, .48, .75, 1]; C = np.array([hexc(c) for c in ('#fbd89c', '#fdE8bb', '#f4efd8', '#c2e2e4', '#8ac7de', '#5caad3')]); S = np.stack([np.interp(u, K, C[:, i]) for i in range(3)], -1)
        q = s.px; x, y = s.x / q, s.y / q; n = lambda sx, sy, k, dx=0: land.noise((x + dx) / sx * 14 / 14, (y - .22 * x) / sy * 14 / 14, 1., k)
        w1 = n(150, 13, 30) + .55 * n(60, 5, 31) + .7 * n(260, 40, 32); band = np.exp(-((u - .36) / .20) ** 2); s.cl = np.clip((w1 * .5 + .10) * band * 1.5, 0, 1); lo = np.exp(-((u - .12) / .06) ** 2) * np.clip(n(220, 5, 33) * .8 + .1, 0, 1)
        S = S + (hexc('#fffaf0') - S) * (.86 * s.cl)[..., None]; S = S + (hexc('#f3b894') - S) * (.62 * lo)[..., None]; under = np.clip(n(150, 13, 30, 6) + .55 * n(60, 5, 31, 6) - w1, 0, 1) * band; S = S + (hexc('#d9c3c0') - S) * (.22 * under)[..., None]
        s.T[m] = S[m]
    def dirs(s):
        """how the brush goes on each thing"""
        th = np.zeros((s.H, s.W), 'f4'); N = np.stack([G(s.N[..., i], 1.2) for i in range(3)], -1); round_ = s.mask('coat', 'trousers', 'skin', 'men', 'stone', 'hair', 'boots', 'hat', 'scarf', 'band', 'mug', 'bridge_roll'); a = np.arctan2(N[..., 0], N[..., 2] * .9 + N[..., 1] * .3); th[round_] = a[round_]; cl = s.mask('coat', 'trousers', 'boots', 'skin', 'men'); m = cl.astype('f4'); q = cv2.GaussianBlur(m, (0, 0), 5 * s.px) + 1e-4; n = np.stack([cv2.GaussianBlur(s.N[..., i] * m, (0, 0), 5 * s.px) / q for i in range(3)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6; dn = n * n[..., 2:3] - np.array([0, 0, 1.]); pt = math.radians(s.v['pitch']); a = np.arctan2(-(dn[..., 1] * math.sin(pt) + dn[..., 2] * math.cos(pt)), dn[..., 0]); th[cl] = a[cl]
        steep = s.mask('ribe*', 'dom*', 'peg*', 'rod', 'gauge', 'pencil') & (np.abs(s.N[..., 2]) < .8); th[steep] = math.pi / 2; roof = s.mask('ribe_roof', 'dom_roof'); th[roof] = math.pi / 2 - .15
        sk = s.id == 0; q = s.px; th[sk] = (-.10 + .10 * land.noise(s.x / q, s.y / q, 160, 40) + .05 * np.sin(s.x / q / 70))[sk]; th[s.mask('ground')] = 0.; return th
    def paint(s, words=True, stop=None):
        c = np.empty((s.H, s.W, 3), 'f4'); c[:] = hexc('#e9c98f'); s.b = B = Brush(c, s.id, s.depth, 5); s.th = s.dirs(); p = s.px; t = time.time()
        def cover(mask, w, L, gap, blur, var=.03, dry=.0, A=1., jit=.05, warmcool=.02, inside=True, T=None):
            """lays strokes over a thing in the colours it has there"""
            x, y = B.scatter(mask, gap * p); 
            if not len(x): return
            Q = T if T is not None else s.T; S = Q if not blur else s.soft(mask, Q, blur * p); C = S[y.astype(int), x.astype(int)]; C = C * (1 + B.r.normal(0, var, (len(x), 1))) + B.r.normal(0, warmcool, (len(x), 1)) * np.array([1, .1, -1.]); X, Y = B.follow(x, y, s.th, L * p * B.r.uniform(.6, 1.35, len(x)), jit=jit)
            B.put(X, Y, w * p * B.r.uniform(.7, 1.3, len(x)), np.clip(C, 0, 1), A, dry, s.id[y.astype(int), x.astype(int)] if inside else -1)
        s.cover = cover; al = s.id == 0
        # sky
        cover(al, 11, 78, 5.5, 3, .012, 0, 1, .04, .006); cover(al, 6, 44, 5, 1.0, .012, .3, .85, .05, .008); cover(al & (s.cl > .16), 2.6, 34, 3.2, .4, .02, .35, .9, .06, .008); cover(al, 1.3, 40, 7.5, .5, .022, .5, .35, .04, .012); s.refine(al, 3, 26, 3, .022)
        # water: long level strokes, then the light on its skin
        wa = s.mask('water'); cover(wa, 5, 26, 3, 1, .02, 0, 1, .0, .01); cover(wa, 2.4, 18, 2.4, .4, .035, .2, .9, .01, .012)
        x, y = B.scatter(binary_erosion(wa, iterations=int(2 * p)), 7 * p); k = land.noise(s.P[y.astype(int), x.astype(int), 0], s.P[y.astype(int), x.astype(int), 1] * .5, 7, 50) > .1; x, y = x[k], y[k]; X, Y = B.follow(x, y, s.th, 13 * p * B.r.uniform(.4, 1.5, len(x)), bend=.0); B.put(X, Y + np.sin(X / (3 * p)) * .35 * p, .9 * p, np.where(B.r.random((len(x), 1)) < .6, hexc('#eaf3ee'), hexc('#3f7fa8')), .75, .3, s.no['water'])
        # the land: a wash, then blade by blade from far to near
        s.land(); print('land', round(time.time() - t, 1))
        fr = s.mask('ribe*', 'dom*', 'train', 'rail'); cover(fr, 2.2, 5, 1.2, .2, .03, 0, 1, .04, .015); cover(fr, .8, 3.0, .8, 0, .05, .1, 1, .08, .02); ex = fr | s.mask('men'); cover(s.mask('men'), 1.0, 3, .7, 0, .012, 0, 1, .1, .006)
        c[ex] = c[ex] * .4 + s.T[ex] * .6; ex = s.mask('men'); c[ex] = c[ex] * .3 + s.T[ex] * .7
        s.deck(); s.stakes(); s.nora(); s.papers(); s.edges(); s.birds(); print('things', round(time.time() - t, 1))
        if words: s.words()
        s.finish(); print('done', round(time.time() - t, 1), 'strokes', B.n); return s.b.img
    def refine(s, mask, w, L, gap, thr, T=None):
        """goes over it again with a smaller brush, only where the colour is still wrong"""
        B, p = s.b, s.px; T = s.T if T is None else T; x, y = B.scatter(mask, gap * p); yi, xi = y.astype(int), x.astype(int); k = np.abs(cv2.blur(B.img, (3, 3))[yi, xi] - T[yi, xi]).mean(-1) > thr; x, y, yi, xi = x[k], y[k], yi[k], xi[k]; X, Y = B.follow(x, y, s.th, L * p * B.r.uniform(.5, 1.3, len(x)), jit=.04); B.put(X, Y, w * p * B.r.uniform(.7, 1.2, len(x)), T[yi, xi] * B.r.normal(1, .02, (len(x), 1)), .95, .05, s.id[yi, xi])
    def soft(s, mask, T, r):
        m = mask.astype('f4'); w = cv2.GaussianBlur(m, (0, 0), max(r, .3)) + 1e-4; return np.stack([cv2.GaussianBlur(T[..., i] * m, (0, 0), max(r, .3)) / w for i in range(3)], -1)
    def land(s):
        B, p, v = s.b, s.px, s.v; g = s.mask('ground'); s.cover(g, 6, 24, 3, 1.5, .04, 0, 1, .02, .02); s.cover(g, 2.6, 13, 2.2, .5, .06, .15, .95, .05, .03); P = s.P; X0, Y0 = P[..., 0], P[..., 1]
        bank, dd, side, sea = [np.zeros((s.H, s.W), 'f4') for _ in range(4)]; yy, xx = np.nonzero(g); q = land.parts(X0[yy, xx], Y0[yy, xx])
        for a, b in zip((bank, dd, side, sea), q): a[yy, xx] = b
        dike = P[..., 2] > land.MARSH + .55; mud = g & (bank < .7) & ~dike; s.cover(mud, 2.2, 12, 1.8, .4, .07, .25, .9, .02, .03)
        wet = g & (bank < .3) & (P[..., 2] < land.WATER + .35); x, y = B.scatter(wet, 8 * p); X, Y = B.follow(x, y, s.th, 9 * p * B.r.uniform(.4, 1.4, len(x))); B.put(X, Y, 1.1 * p, hexc('#cfd8d8'), B.r.uniform(.25, .75, len(x)), .4, s.no['ground'])   # wet mud gives back the sky
        # shadows of the geese on the grass come first
        s.flock_shadows()
        # clumps
        d = s.depth; grow = g & ~mud & (sea < -6) & (d < 260); clump = []; rows = []
        for lo, hi, gap, n in ((110, 260, 2.6, 4), (60, 110, 3.0, 6), (30, 60, 3.9, 8), (0, 30, 4.8, 10)):
            x, y = B.scatter(grow & (d >= lo) & (d < hi), gap * p); yi, xi = y.astype(int), x.astype(int); dk = dike[yi, xi]; m = v['f'] * p / d[yi, xi]; h = np.where(dk, .16, .42) * np.clip(1 + .35 * land.noise(X0[yi, xi], Y0[yi, xi], 6, 51), .45, 1.8) * m * 1.2; h = np.clip(h, np.where(dk, 3.4, 2.2) * p, 17 * p); lean = .28 + .16 * land.noise(X0[yi, xi], Y0[yi, xi], 14, 52); o = np.argsort(-d[yi, xi]); x, y, h, lean, dk, yi, xi = [a[o] for a in (x, y, h, lean, dk, yi, xi)]
            M = len(x); C = s.T[yi, xi]; sh = s.shade[yi, xi][:, None]
            fan = B.r.normal(0, .30, (M, n)) - lean[:, None]; H = h[:, None] * B.r.uniform(.45, 1.15, (M, n)); bx = x[:, None] + B.r.normal(0, 1, (M, n)) * h[:, None] * .28; by = y[:, None] + B.r.normal(0, .8 * p, (M, n)); f = np.linspace(0, 1, n); f = np.broadcast_to(f, (M, n)); tone = .62 + .75 * f + B.r.normal(0, .07, (M, n)); wc = B.r.normal(0, .035, (M, n)) + .05 * (f - .4)
            hue = C[:, None] * tone[..., None] + wc[..., None] * np.array([1.2, .5, -1.4]); dry = B.r.random((M, n)) < .16; hue = np.where((dry & (f > .5))[..., None], hue * .45 + hexc('#f1d590') * .55 * (.55 + .45 * sh[:, None]), hue)
            t = np.linspace(0, 1, 6); X = bx[..., None] + (np.sin(fan) * H)[..., None] * t ** 1.5; Y = by[..., None] - (np.cos(fan) * H)[..., None] * (t - .12 * t ** 3); w = np.clip(np.where(dk, .05, .055) * m[o] * 1.0, .8 * p, 1.9 * p)
            B.put(X.reshape(-1, 6), Y.reshape(-1, 6), np.repeat(w, n) * B.r.uniform(.7, 1.3, M * n), np.clip(hue, 0, 1).reshape(-1, 3), 1, .05, -1, np.repeat(d[yi, xi] * .985, n), t0=.05)
            # samphire and sea lavender: small dots of red and dusk on their stalks
            k = (~dk) & (land.noise(X0[yi, xi], Y0[yi, xi], 10, 53) > .55) & (B.r.random(M) < .5); k = np.nonzero(k)[0]
            for _ in range(3): qx = x[k] + B.r.normal(0, .3, len(k)) * h[k]; qy = y[k] - h[k] * B.r.uniform(.4, 1, len(k)); r = np.clip(h[k] * .10, .7 * p, 1.6 * p); X = qx[:, None] + np.linspace(-.6, .6, 3) * r[:, None]; Y = qy[:, None] + np.linspace(.25, -.25, 3) * r[:, None]; col = np.where(B.r.random((len(k), 1)) < .6, hexc('#c4473a'), hexc('#8c4a63')) * (.62 + .45 * sh[k]); B.put(X, Y, r * 1.5, col, .95, 0, -1, d[yi[k], xi[k]] * .985)
        az = math.radians(land.SUN[0] + 180); foot = [(q['x'], q['y'], .5 if q['state'] == 'no' else 1.15 * (1 + (q['y'] - 27) / 75)) for q in s.meta['pegs']] + [(*land.ROD, 2.2)]
        for a, b, hh in foot:
            z = float(land.ground(np.array([[a]], float), np.array([[b]], float))[0][0, 0]); t = np.linspace(.03, 1, 12); u, w, q = s.project(np.c_[a + math.sin(az) * hh * 1.7 * t, b + math.cos(az) * hh * 1.7 * t, np.full(12, z + .12)]); k = v['f'] * p / q[0]
            for _ in range(5): j = B.r.normal(0, .035 * k, 2); c0 = B.r.uniform(0, .5); n = int(12 * c0); B.put((u[n:] + j[0])[None], (w[n:] + j[1] - B.r.uniform(0, .08) * k)[None], max(.05 * k, .9 * p), hexc('#4a2f35'), .36, .35, s.no['ground'], t0=.05)
        # the turf's own dark lip above the creek, and its foot of light
        lip = g & ~dike & (bank > .55) & (bank < 1.0) & (d < 170); x, y = B.scatter(lip, 1.9 * p); m = v['f'] * p / d[y.astype(int), x.astype(int)]; L = np.clip(.3 * m, 1.5 * p, 9 * p); X = x[:, None] + B.r.normal(0, .12, (len(x), 1)) * L[:, None] * np.linspace(0, 1, 4); Y = y[:, None] + L[:, None] * np.linspace(-.35, .65, 4); B.put(X, Y, np.clip(.05 * m, .8 * p, 1.7 * p), s.T[y.astype(int), x.astype(int)] * .55, .8, .1, -1, d[y.astype(int), x.astype(int)] * .985)
    def deck(s):
        """old larch: each plank its own wash, long grain, knots, two nails at each bearer"""
        B, p = s.b, s.px; m = s.mask('deck*'); T = s.T; r = np.random.default_rng(21); s.b.img[s.id == 99] = hexc('#3b2d2c'); s.cover(m, 6, 60, 3.2, .6, .012, 0, 1, .0, .006); s.cover(m, 2.4, 55, 2.8, .3, .022, .42, .8, .0, .010)
        x, y = B.scatter(m, 5.4 * p); yi, xi = y.astype(int), x.astype(int); C = T[yi, xi]; dark = B.r.random(len(x)) < .55; C = np.where(dark[:, None], C * [.76, .74, .78], np.clip(C * 1.12 + .02, 0, 1)); L = p * B.r.uniform(18, 95, len(x)); k = np.linspace(-.5, .5, 11); px = s.v['f'] * p / s.depth[yi, xi]
        X = x[:, None] + L[:, None] * k; Y = y[:, None] + (land.noise(X / px[:, None], np.repeat(s.P[yi, xi, 1][:, None], 11, 1), .55, 61) * .008 * px[:, None]); B.put(X, Y, B.r.uniform(.4, .95, len(x)) * p, C, B.r.uniform(.3, .75, len(x)), .32, s.id[yi, xi]); s.refine(m, 2.2, 16, 2.0, .05)
        for _ in range(s.v.get('knots', 7)):   # knots: grain flows round them
            i = r.integers(m.sum()); yy, xx = [a[i] for a in np.nonzero(m)]; q = s.v['f'] * p / s.depth[yy, xx]; R = q * r.uniform(.010, .018)
            for e in (2.1, 1.2, .5): t = np.linspace(0, 6.6, 18); B.put((xx + np.cos(t) * R * e * 1.9)[None], (yy + np.sin(t) * R * e * .62)[None], (.8 if e > .8 else 2.2) * p, T[yy, xx] * (.74 if e > .8 else .5), .45, .2, s.id[yy, xx], t0=.02)
        x0, x1, y0, y1 = s.v['deck']; 
        for a in np.arange(x0 + .25, x1, 1.6):
            for b in np.arange(y0 + .05, y1, .176):
                for e in (0, .075): 
                    u, w, z = s.project([a, b + e, .0]); 
                    if 0 < u < s.W and 0 < w < s.H and s.id[int(w), int(u)] >= 1000: rr = s.v['f'] * p / z * .006; B.put(np.array([[u - rr, u, u + rr]]), np.array([[w, w, w]]), rr * 1.9, hexc('#4a3b36'), .85, 0, -1); B.put(np.array([[u, u + rr, u + 7 * rr]]), np.array([[w, w + rr, w + 1.3 * rr]]), rr, hexc('#8a5a3c'), .35, .4, -1)
        s.cover(s.mask('felt', 'board', 'under', 'case'), 3, 20, 2, .5, .05, .1, 1, .03, .02); s.cover(s.mask('felt'), 1.1, 5, 1.6, 0, .10, .1, .9, 1.2, .02)
    def stakes(s):
        w = s.mask('peg*', 'rod', 'gauge', 'pencil', 'ruler', 'band', 'folder_side', 'folder_tab', 'laptop', 'mug', 'tea', 'stone', 'pen*', 'bridge_roll'); s.cover(w, 1.6, 8, 1.1, .2, .03, 0, 1, .03, .015); s.cover(w, .75, 5, .75, 0, .035, .05, 1, .03, .012); f = s.mask('gauge', 'peg*', 'rod', 'folder_side', 'folder_tab'); B = s.b; B.img[f] = B.img[f] * .35 + s.T[f] * .65
    def nora(s):
        B, p = s.b, s.px; c = s.mask('coat', 'trousers', 'boots', 'scarf'); s.cover(c, 6, 22, 2.6, 1.2, .03, 0, 1, .08, .015); s.cover(c, 3, 17, 2.1, .5, .022, .2, .95, .08, .012); x, y = B.scatter(c, 3.1 * p); yi, xi = y.astype(int), x.astype(int); sh = s.shade[yi, xi][:, None]; C = s.T[yi, xi] * (.82 + .38 * sh) + np.array([.05, .03, 0]) * sh; s.refine(c, 2.2, 10, 1.8, .045); X, Y = B.follow(x, y, s.th, 12 * p * B.r.uniform(.5, 1.5, len(x)), jit=.12); B.put(X, Y, B.r.uniform(.6, 1.3, len(x)) * p, np.clip(C, 0, 1), .5, .34, s.id[yi, xi])
        k = s.mask('skin'); s.cover(k, 2.2, 7, 1.3, .3, .015, 0, 1, .05, .01)
        h = s.mask('hair'); s.cover(h, 2.6, 9, 1.5, .4, .05, 0, 1, .1, .02); hn = s.th.copy(); s.th = np.where(h, s.th + math.pi / 2 * .75, s.th); s.cover(h, .9, 9, 1.1, 0, .20, .1, .9, .15, .04); s.th = hn
        t = s.mask('hat'); s.cover(t, 2.4, 7, 1.4, .2, .03, 0, 1, .1, .015); u, w, _ = s.project(np.array(s.meta['nora']['head'])); a = np.arctan2(s.y - w, s.x - u); s.th = np.where(t, a, s.th); s.cover(t, 1.0, 6, 1.2, 0, .05, .1, .95, .06, .02); s.th = hn; q = s.mask('cuff', 'pompon'); s.cover(q, 1.6, 4, 1.1, .3, .05, 0, 1, .3, .02); s.cover(q, .9, 4, 1.0, 0, .13, .1, .95, 1.2, .03)
        # the quilting of the coat: seams as darker bent lines
    def papers(s):
        """they were drawn by the same hand already; here they only get the tooth of their paper and the light"""
        m = s.mask('folder', 'sketch', 'screen', 'keys', 'letter*', 'bridge', 'photo', 'tram'); g = (paper(s.H, s.W, 9) - .5); T = s.T * (1 + .10 * g[..., None]); s.b.img[m] = np.clip(T, 0, 1)[m]
        q = s.mask('ruler'); s.b.img[q] = np.clip(T, 0, 1)[q]; sc = s.mask('screen'); A = srgb(s.alb); s.b.img[sc] = np.clip(A * 1.04, 0, 1)[sc]
        B, p = s.b, s.px; mm = m & ~sc & (np.abs(s.T - s.soft(m, s.T, 5 * s.px)).mean(-1) < .02) & ~s.mask('folder'); x, y = B.scatter(mm, 7 * p); X, Y = B.follow(x, y, s.th, 9 * p, jit=.03); B.put(X, Y, 1.0 * p, np.clip(s.T[y.astype(int), x.astype(int)] * 1.07, 0, 1), .22, .4, s.id[y.astype(int), x.astype(int)])
    def edges(s):
        """a pen line, now thick, now gone, where one thing ends before another"""
        B, p = s.b, s.px; near = s.id.copy(); skip = [s.no[n] for n in ('ground', 'water') if n in s.no]; e = np.random.default_rng(3)
        for name, i in s.no.items():
            if i in skip or name in ('rail',): continue
            m = (s.id == i).astype('u1')
            if m.sum() < 12: continue
            y0, x0 = max(0, np.nonzero(m.any(1))[0][0] - 3), max(0, np.nonzero(m.any(0))[0][0] - 3); sub = np.pad(m[y0:np.nonzero(m.any(1))[0][-1] + 4, x0:np.nonzero(m.any(0))[0][-1] + 4], 2); cs, _ = cv2.findContours(sub, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
            far = name.startswith(('ribe', 'dom', 'train', 'men')); w0 = (.38 if name == 'men' else .55 if far else .75 if name.startswith('peg') else .95) * p; seg = int((10 if far else 26) * p)
            for c in cs:
                c = c[:, 0].astype(float) + [x0 - 2, y0 - 2]
                if len(c) < 8: continue
                c = np.c_[cv2.GaussianBlur(np.r_[c[-9:], c, c[:9]][:, :1], (1, 5), 1.1)[9:-9], cv2.GaussianBlur(np.r_[c[-9:], c, c[:9]][:, 1:], (1, 5), 1.1)[9:-9]]; a = 0
                while a < len(c) - 4:
                    L = int(seg * e.uniform(.5, 1.6)); q = c[a:a + L + 1]; a += int(L * e.uniform(.9, 1.12))
                    if len(q) < 4: continue
                    t = np.linspace(0, len(q) - 1, 14); X = np.interp(t, np.arange(len(q)), q[:, 0]) + e.normal(0, .15 * p); Y = np.interp(t, np.arange(len(q)), q[:, 1]) + e.normal(0, .15 * p)
                    if X.min() < 3 or X.max() > s.W - 4 or Y.max() > s.H - 4: continue
                    mx, my = int(X[7]), int(Y[7]); col = s.T[np.clip(my, 0, s.H - 1), np.clip(mx, 0, s.W - 1)]; ink = hexc('#2b2438') * .62 + col * .30
                    if name == 'men': ink = hexc('#8fa3b4')
                    if name.startswith(('deck', 'felt')): ink = hexc('#4a3c40')
                    if name == 'gap' or (name.startswith('deck') and e.random() < .55): continue
                    B.put(X[None], Y[None], w0 * e.uniform(.7, 1.3), ink, .82 if not far else .6, .12, t0=.2)
        m = s.mask('water').astype('u1'); cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)   # the water's edge
        for c in cs:
            c = c[:, 0].astype(float); a = 0
            if len(c) < 30: continue
            while a < len(c) - 6:
                L = int(e.uniform(10, 30) * p); q = c[a:a + L]; a += int(L * .9)
                if len(q) < 6: continue
                t = np.linspace(0, len(q) - 1, 9); k = np.ones(5) / 5; q = np.c_[np.convolve(np.pad(q[:, 0], 2, 'edge'), k, 'valid'), np.convolve(np.pad(q[:, 1], 2, 'edge'), k, 'valid')]; X = np.interp(t, np.arange(len(q)), q[:, 0]); Y = np.interp(t, np.arange(len(q)), q[:, 1]) - .3 * p
                if X.min() < 3 or X.max() > s.W - 4: continue
                mx, my = int(X[4]), int(Y[4]); near_ = s.id[max(0, my - 3):my + 4, max(0, mx - 3):mx + 4]
                up = s.id[max(0, my - int(3 * p)), mx]; dn = s.id[min(s.H - 1, my + int(3 * p)), mx]
                if up != s.no['ground'] or dn != s.no['water']: continue
                if not np.isin(near_, [s.no['ground']]).any() or np.isin(near_, [s.no['ground'], s.no['water']]).mean() < .95: continue
                far = np.clip(120 / s.depth[max(0, my - 2), mx], .4, 1); B.put(X[None], Y[None], e.uniform(1.2, 2.4) * p * far, hexc('#4b3a38'), .75, .2, -1)
        # inside the coat: folds where the light turns
        c = s.mask('coat', 'trousers'); g = np.hypot(*[cv2.Sobel(G(np.where(c, s.shade, 0).astype('f4'), 1.5), cv2.CV_32F, *k) for k in ((1, 0), (0, 1))]); n = binary_erosion(c, iterations=int(3 * p)) & (g > np.percentile(g[c], 86)); x, y = B.scatter(n, 3.2 * p); X, Y = B.follow(x, y, s.th, 13 * p, jit=.05); B.put(X, Y, .9 * p, s.T[y.astype(int), x.astype(int)] * .62, .5, .25, s.id[y.astype(int), x.astype(int)])
    # ---- birds
    def flock_shadows(s):
        B, p = s.b, s.px; az = math.radians(land.SUN[0] + 180); 
        for x, y, *_ in s.v['flock']:
            z = float(land.ground(np.array([[x]], float), np.array([[y]], float))[0][0, 0]); t = np.linspace(0, 1, 7); a, b, d = s.project(np.c_[x + math.sin(az) * 2.2 * t, y + math.cos(az) * 2.2 * t, np.full(7, z + .02)]); 
            for e in (-1, 0, 1): B.put(a[None], b[None] + e * 1.1 * p, 2.6 * p, hexc('#3d3a3c'), .6, .1, s.no['ground'])
    def sprite(s, im, foot, x, y, mirror=False, root=0.):
        im = im.astype('f4') / 255
        if mirror: im = im[:, ::-1]; foot = (im.shape[1] - foot[0], foot[1])
        h, w = im.shape[:2]; X, Y = int(round(x - foot[0])), int(round(y - foot[1])); a0, b0, a1, b1 = max(0, X), max(0, Y), min(s.W, X + w), min(s.H, Y + h)
        if a1 <= a0 or b1 <= b0: return
        I = im[b0 - Y:b1 - Y, a0 - X:a1 - X]; A = I[..., 3:].copy()
        if root: A *= (s.depth[b0:b1, a0:a1] > root)[..., None]
        c = I[..., :3] * np.array([1.03, 1.0, .95]) * (1 + .12 * (s.b.t[b0:b1, a0:a1, None] - .5)); D = s.b.img[b0:b1, a0:a1]; D += (c - D) * A
    def birds(s):
        p = s.px
        for x, y, feed, mir, size in sorted(s.v['flock'], key=lambda q: -q[1]):
            z = float(land.ground(np.array([[x]], float), np.array([[y]], float))[0][0, 0]); u, w, d = s.project([x, y, z]); k = size * p * 1.0 / 760; big = 3; im, ft = geese.standing(k * big, feed); im = cv2.resize(im, None, fx=1 / big, fy=1 / big, interpolation=cv2.INTER_AREA); s.sprite(im, (ft[0] / big, ft[1] / big), u, w, mir)
            x_, y_ = np.array([w]), np.array([u]); n = 7; B = s.b; X = u + B.r.normal(0, 3 * p, (n, 1)) + np.linspace(0, -1.2 * p, 4); Y = w + p * B.r.uniform(.5, 2, (n, 1)) - np.linspace(0, 4 * p, 4); yi, xi = min(s.H - 1, int(w + 2)), int(np.clip(u, 0, s.W - 1)); B.put(X, Y, 1.1 * p, s.T[yi, xi] * B.r.uniform(.7, 1.2, (n, 1)), 1)
        for x, y, pose, size, *m in s.v['fly']:
            k = size * p / 240; big = 3; im, ft = geese.flying(pose, k * big); im = cv2.resize(im, None, fx=1 / big, fy=1 / big, interpolation=cv2.INTER_AREA); s.sprite(im, (ft[0] / big, ft[1] / big), x * p, y * p, bool(m and m[0]))
    # ---- the words, painted with the same brush
    def glyphs(s, text, size, x, y, track=0.):
        from PIL import Image, ImageDraw, ImageFont
        S = 2; f = ImageFont.truetype(f'{HERE}/fonts/Laila-SemiBold.ttf', size * s.px * S); I = Image.new('L', (s.W * S, s.H * S)); d = ImageDraw.Draw(I); X = x * s.px * S
        for i, ch in enumerate(text): d.text((X, y * s.px * S), ch, font=f, fill=255, anchor='ls'); X += f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2]) + track * s.px * S
        s.end = X / s.px / S; return cv2.resize(np.asarray(I), (s.W, s.H), interpolation=cv2.INTER_AREA).astype('f4') / 255
    def words(s):
        B, p = s.b, s.px
        for text, size, x, y, col, track in s.v['words']:
            m = s.glyphs(text, size, x, y, track); print(text, 'ends at', round(s.end)); c = hexc(col); lay = np.empty_like(B.img); lay[:] = c
            if size > 30:   # the name: strokes down each letter, the brush a little dry, the edge a hand's edge
                q = Brush(lay, np.zeros((s.H, s.W), int), np.ones((s.H, s.W)), 8); box = binary_dilation(m > 0, iterations=3); X0, Y0 = q.scatter(box, 3.0 * p); th = np.full((s.H, s.W), math.pi / 2 - .12, 'f4'); X, Y = q.follow(X0, Y0, th, 26 * p, jit=.10); e = q.r.normal(0, 1, (len(X0), 1)); q.put(X, Y, 4 * p * q.r.uniform(.5, 1.2, len(X0)), np.clip(c * (1 + .13 * e) + np.array([.0, .012, .03]) * e, 0, 1), .7, .3)
                n = G(np.random.default_rng(2).standard_normal((s.H, s.W)), 1.6 * p / 3 * 1.5); n /= n.std(); d = G(m, .5 * p) ; m = np.clip((d - .5 + n * .035) * 5.5 + .5, 0, 1); m *= np.clip((B.t - .30) * 14 + .4, .72, 1)
            B.img += (lay - B.img) * m[..., None]
    def finish(s):
        g = s.b.t[..., None] - .5; s.b.img *= 1 + .05 * g; np.clip(s.b.img, 0, 1, out=s.b.img)
if __name__ == '__main__':
    view = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else f'{HERE}/../{view}.png'; P = Picture(view); im = P.paint('--nowords' not in sys.argv); cv2.imwrite(out, (im[..., ::-1] * 255 + .5).astype('u1'))
