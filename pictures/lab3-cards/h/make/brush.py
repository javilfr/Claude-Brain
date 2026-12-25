"""The hand: opaque body colour laid with a flat bristle brush, large before small, each stroke along the thing it paints.
Leyendecker's cuffs and hands, La Tour's one lamp. The eye (scene.py) says what light falls where; every mark that is seen is laid here.
  paint(passes folder) -> picture 0..1; the letters of the one line are laid by the same brush (words)."""
import json, os, sys, numpy as np, cv2, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from see import read
cv2.setNumThreads(1)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a
def noise(h, w, s, seed): r = np.random.default_rng(seed); g = r.normal(size=(int(h / s) + 4, int(w / s) + 4)).astype(np.float32); g = cv2.resize(g, (int(w + 3 * s), int(h + 3 * s)), interpolation=cv2.INTER_CUBIC)[:h, :w]; return g / (g.std() + 1e-6)
@nb.njit(cache=True, fastmath=True)
def lay(out, hgt, own, seg, ref, U, V, X, Y, W, L, C, A, seed, bend, tol):
    """strokes one after the other: from x, y both ways along the field U, V; W wide, L long; they end where the thing ends or the colour is no longer theirs"""
    H, WW = seg.shape; np.random.seed(seed); n = len(X); px = np.zeros(1200, np.float32); py = np.zeros(1200, np.float32); br = np.zeros(128, np.float32); hb = np.zeros(128, np.float32)
    for k in range(n):
        x0, y0, w, l = X[k], Y[k], W[k], L[k]; s0 = seg[int(y0), int(x0)]; cr, cg, cb = C[k, 0], C[k, 1], C[k, 2]; m = 0; ends = 0
        dx, dy = U[int(y0), int(x0)], V[int(y0), int(x0)]
        back = np.random.random() * .5 + .25
        for way in (-1, 1):
            x, y, ux, uy = x0, y0, dx * way, dy * way; lim = int(l * (back if way < 0 else 1 - back)); tx = np.zeros(600, np.float32); ty = np.zeros(600, np.float32); q = 0; out_ = 0
            while q < min(lim, 599):
                ix, iy = int(x), int(y)
                if ix < 0 or iy < 0 or ix >= WW or iy >= H: break
                if seg[iy, ix] != s0:
                    out_ += 1
                    if out_ > 1: break
                if q > w * .7:
                    e = abs(ref[iy, ix, 0] - cr) + abs(ref[iy, ix, 1] - cg) + abs(ref[iy, ix, 2] - cb)
                    if e > tol: break
                a, b = U[iy, ix], V[iy, ix]
                if a * ux + b * uy < 0: a, b = -a, -b
                ux = ux * bend + a * (1 - bend); uy = uy * bend + b * (1 - bend); z = (ux * ux + uy * uy) ** .5 + 1e-6; ux /= z; uy /= z
                tx[q] = x; ty[q] = y; q += 1; x += ux; y += uy
            if way < 0:
                for i in range(q - 1, 0, -1): px[m] = tx[i]; py[m] = ty[i]; m += 1
            else:
                for i in range(q): px[m] = tx[i]; py[m] = ty[i]; m += 1
        if m < 2: continue
        nb_ = min(127, max(3, int(w * .9))); g = 0.
        for i in range(nb_ + 1): g = .45 * g + .55 * (np.random.random() * 2 - 1); br[i] = np.random.random(); hb[i] = g
        a0 = A[k]; tap = min(m * .35, w * .8); r = w / 2
        for i in range(m):
            j = min(i + 1, m - 1); h_ = max(i - 1, 0); ax = px[j] - px[h_]; ay = py[j] - py[h_]; z = (ax * ax + ay * ay) ** .5 + 1e-6; nx, ny = -ay / z, ax / z
            d0 = i; d1 = m - 1 - i; rr = r * min(1., .62 + .38 * d0 / tap) * min(1., .30 + .70 * d1 / tap); st = int(2 * rr / .6) + 1
            for t in range(st + 1):
                o = -rr + 2 * rr * t / st; bi = int((o / r * .5 + .5) * nb_); bi = max(0, min(nb_, bi))
                if d1 < w * .9 * br[bi] and w > 5: continue                                        # hairs leave the ground one by one
                xx = int(px[i] + nx * o + .5); yy = int(py[i] + ny * o + .5)
                if xx < 0 or yy < 0 or xx >= WW or yy >= H or own[yy, xx] == k + 1: continue
                if seg[yy, xx] != s0: continue
                own[yy, xx] = k + 1; f = a0 * (1. if abs(o) < rr - .8 else .6); v = 1 + .035 * hb[bi]
                out[yy, xx, 0] += (cr * v - out[yy, xx, 0]) * f; out[yy, xx, 1] += (cg * v - out[yy, xx, 1]) * f; out[yy, xx, 2] += (cb * v - out[yy, xx, 2]) * f
                e = abs(o) / rr; hgt[yy, xx] += ((hb[bi] * .6 + (.9 if e > .82 else 0.) + .3) * min(1., w / 12) - hgt[yy, xx]) * f
def srgb(x): x = np.maximum(x, 0); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def lum(c): return c[..., 0] * .3 + c[..., 1] * .59 + c[..., 2] * .11
def grade(x, expo=1.0):
    """light -> paint: whites keep their warmth, the dark is a deep plum and never a hole"""
    x = np.maximum(x, 0) * expo; k = .55; m = x.max(-1, keepdims=True); mm = np.where(m > k, k + (1 - k) * (1 - np.exp(-(m - k) / (1 - k) * .85)), m); x = x * mm / np.maximum(m, 1e-6)
    y = srgb(x).astype(np.float32); L = lum(y)[..., None]; dark = np.array([.090, .052, .078], np.float32); t = np.clip(1 - L / .34, 0, 1) ** 2; y = y + dark * t * .95
    return np.clip(y, 0, 1)
def planes(c, n, k):
    """tones gathered into planes, as a painter mixes them: n steps from dark to light, k how strict"""
    L = lum(c); q = L * n; f = q - np.floor(q); s = np.floor(q) + 1 / (1 + np.exp(-(f - .5) * 9)); return np.clip(c + ((s / n - L) * k)[..., None] * (c / np.maximum(L, .06)[..., None]).clip(0, 1.8), 0, 1)
class Eye:
    def __init__(s, folder):
        P = read(folder); g = lambda n: next(P[k] for k in P if k.endswith(n)); s.c = np.dstack([g('Combined.' + a) for a in 'RGB']); s.n = np.dstack([g('ViewLayer.Normal.' + a) for a in 'XYZ']); s.p = np.dstack([g('Position.' + a) for a in 'XYZ']); s.i = np.rint(g('Object Index.X')).astype(np.int32); s.k = json.load(open(folder + '/ids.json')); s.H, s.W = s.i.shape
    def pool(s, x=-1.5, y=31, sx=21, sy=28, lo=.52, hi=1.22): r = ((s.p[..., 0] - x) / sx) ** 2 + ((s.p[..., 1] - y) / sy) ** 2; s.c *= (lo + (hi - lo) * np.exp(-r * .5))[..., None]; return s
    def m(s, *names): return np.isin(s.i, [s.k[n] for n in names if n in s.k])
def field(e, T, view, s):
    """which way the brush goes: round the table on cloth and rail, along the limb on arms and hands, down the sheet on paper"""
    H, W = e.H, e.W; px = W / 390; P, N = e.p, e.n; F = np.zeros((H, W, 2), np.float32); F[..., 0] = .8; F[..., 1] = .6
    co, si = np.cos(view.p), np.sin(view.p); right, up, fw = np.array([1, 0, 0.]), np.array([0, si, co]), np.array([0, co, -si])
    def scr(D):                                                                       # a direction in the world, as it looks on the screen
        q = P - np.array([0, -view.b, view.h]); d = np.maximum(q @ fw, 1); a, b = q @ right / d, q @ up / d; dd = D @ fw; return np.dstack([(D @ right) - a * dd, -((D @ up) - b * dd)]).astype(np.float32)
    arc = np.dstack([-(P[..., 1] - 60), P[..., 0], 0 * P[..., 0]]); arc /= np.linalg.norm(arc, axis=-1, keepdims=True) + 1e-6; A = scr(arc); ro = e.m('cloth', 'rail', 'brass'); F[ro] = A[ro]
    limb = scr(np.cross(N, fw)); pe = np.isin(e.i, [v for k, v in e.k.items() if any(t in k for t in ('dealer', 'you', 'friend', 'body', 'glass', 'drink', 'ice'))]); F[pe] = limb[pe]
    fl = 1 - np.clip(np.linalg.norm(limb, axis=-1) * 1.6, 0, 1); two = lambda D: np.dstack([D[..., 0] ** 2 - D[..., 1] ** 2, 2 * D[..., 0] * D[..., 1]])
    for n, ax in (('dealer', (.30, 1)), ('you', (.38, 1)), ('friend', (1, .30)), ('dealer_sleeve', (.5, 1)), ('body', (.35, 1))):          # where a form looks straight at you: slanting hatches down the limb
        w = e.m(n); a_ = np.broadcast_to(np.array(ax, np.float32) / np.hypot(*ax), F.shape); d2 = two(F / (np.linalg.norm(F, axis=-1, keepdims=True) + 1e-6)) * (1 - fl[..., None]) + two(a_) * (fl[..., None] + .35); t_ = .5 * np.arctan2(d2[..., 1], d2[..., 0]); F[w] = np.dstack([np.cos(t_), np.sin(t_)])[w]
    pa = e.m('card', 'sign', 'days', 'book', 'pages', 'discard', 'shoe', 'cut'); F[pa] = (.12, 1); ch = e.m('chips', 'bet', 'tray'); F[ch] = limb[ch] * .7 + np.array([.7, .1])
    F /= np.linalg.norm(F, axis=-1, keepdims=True) + 1e-6; L = blur(lum(T).astype(np.float32), s); gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3); r = s * 2.2; a, b, c = blur(gx * gx, r), blur(gy * gy, r), blur(gx * gy, r)
    f2 = np.dstack([F[..., 0] ** 2 - F[..., 1] ** 2, 2 * F[..., 0] * F[..., 1]]); f2 = blur(f2, 2.5 * px)                      # as double angles, so that neither way counts as the front
    lam = np.sqrt((a - b) ** 2 + 4 * c * c); co_ = lam / (a + b + 1e-7); t2 = np.dstack([-(a - b), -2 * c]) / (lam[..., None] + 1e-9); w = np.clip((np.sqrt(a + b) - .02) * 9, 0, 1) * co_ ** 1.5; w = np.where(np.isin(e.i, [v for k, v in e.k.items() if k in ('dealer', 'you', 'friend')]), w * .3, w); q = f2 * (1 - w[..., None]) + t2 * w[..., None]
    th = .5 * np.arctan2(q[..., 1], q[..., 0]); return np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)
def paint(e, view, seed=7, expo=1.0, hook=None):
    H, W = e.H, e.W; px = W / 390; T = grade(e.c, expo); R = np.random.default_rng(seed)
    if hook: T = hook(T, e)
    pr = e.m('cloth', 'card', 'sign', 'days', 'book', 'shoe', 'bet', 'chips'); sk = np.isin(e.i, [v for k, v in e.k.items() if k in ('dealer', 'you', 'friend')])
    wob = np.dstack([noise(H, W, 9 * px, 3), noise(H, W, 9 * px, 4)]) * .17 * px; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); inner = blur((cv2.erode(pr.astype(np.uint8), np.ones((5, 5))) > 0).astype(np.float32), 2); T = cv2.remap(T, xx + wob[..., 0] * inner, yy + wob[..., 1] * inner, cv2.INTER_LINEAR)       # nothing printed or drawn by hand is quite straight
    Q = T.copy(); Q[sk] = planes(T, 9, .85)[sk]; o = ~(sk | pr); Q[o] = planes(T, 13, .6)[o]
    seg = e.i.copy(); seg = (seg * 1).astype(np.int32); out = np.empty((H, W, 3), np.float32); out[:] = (.30, .085, .09); hgt = np.zeros((H, W), np.float32); quiet = e.m('cloth', 'room', 'body', 'dealer_sleeve', 'rail')
    for li, (w, gap, thr, ln, jit, al) in enumerate(((13, .42, -1, 9, .035, .96), (6.4, .46, .030, 9, .028, .94), (3.2, .5, .034, 8, .02, .92), (1.55, .55, .040, 8, .012, .92), (.85, .6, .045, 8, .006, .95))):
        w *= px; ref = blur(Q, w * .22) if li < 3 else blur(Q, .35 * px / 3); U, V = field(e, T, view, max(1.2, w * .22)); g = max(1.5, w * gap); gy, gx = np.mgrid[g / 2:H:g, g / 2:W:g]; X = (gx + R.uniform(-.5, .5, gx.shape) * g).ravel().clip(0, W - 1); Y = (gy + R.uniform(-.5, .5, gx.shape) * g).ravel().clip(0, H - 1)
        ix, iy = X.astype(int), Y.astype(int)
        if li:
            er = np.abs(ref - out).sum(-1); er = blur(er, w * .25); t = np.where(quiet, thr * 1.5, thr); keep = er[iy, ix] > t[iy, ix]
            if li == 1: keep |= R.random(len(X)) < .30                                            # a second skin of strokes, here and there
            X, Y, ix, iy = X[keep], Y[keep], ix[keep], iy[keep]
        p = R.permutation(len(X)); X, Y, ix, iy = X[p], Y[p], ix[p], iy[p]; C = ref[iy, ix].astype(np.float32); n = len(X); j = R.normal(0, jit, n)[:, None]; tq = R.normal(0, jit * .55, n)[:, None] * np.array([1, .1, -1]); C = np.clip(C * (1 + j + tq), 0, 1).astype(np.float32)
        lay(out, hgt, np.zeros((H, W), np.int32), seg, ref.astype(np.float32), U, V, X.astype(np.float32), Y.astype(np.float32), (w * R.uniform(.75, 1.2, n)).astype(np.float32), (w * ln * R.uniform(.55, 1.25, n)).astype(np.float32), C, np.full(n, al, np.float32), seed + li, .55, .30 if li < 2 else .16)
    fine = np.abs(T - blur(T, 2.0 * px)).sum(-1); d = np.clip(blur(fine, .8 * px) * 5 - .1, 0, 1) * pr * .62; out = out * (1 - d[..., None]) + T * d[..., None]                        # small print keeps its edge
    out = contour(out, e, T, view, R); return out, hgt
def contour(out, e, T, view, R):
    """the drawing: a broken dark line on the shadow side, where one thing lies before another; none towards the light"""
    px = e.W / 390; H, W = e.H, e.W; near = -((e.p - np.array([0, -view.b, view.h])) ** 2).sum(-1) ** .5; near = np.where(e.i == 0, -999, near).astype(np.float32); Z = np.zeros((H, W), np.float32); k = max(1, int(.5 * px))
    who = np.isin(e.i, [v for n, v in e.k.items() if n in ('dealer', 'you', 'friend', 'dealer_cuff', 'friend_sleeve', 'you_sleeve', 'book', 'days', 'sign', 'card', 'bet', 'chips', 'shoe', 'cut')])
    for dx, dy, s in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (-1, 0, .35), (0, -1, .2)): sh = np.roll(near, (-dy * k, -dx * k), (0, 1)); Z = np.maximum(Z, np.clip((near - sh) / .5, 0, 1) * s * who)
    Z = blur(Z, .33 * px) * np.clip(.62 + .45 * noise(H, W, 11 * px, 21), 0, 1); c = T * np.array([.42, .30, .38]) + np.array([.03, .012, .03]); Z = (np.clip(Z * 1.5, 0, 1) * .75)[..., None]; return out * (1 - Z) + c * Z
def finish(out, hgt, px, seed=5):
    """the paint has a body: the lamp from the upper left catches its ridges"""
    h = blur(hgt, .28 * px); r = (np.roll(h, 1, 0) - h) * .6 + (np.roll(h, 1, 1) - h) * .5; r = np.clip(r, -.5, .5) * .13; return np.clip(out * (1 + r[..., None]) + np.maximum(r, 0)[..., None] * .10, 0, 1)

def hands(out, e, view, lines):
    """knuckles and nails, drawn with the small brush where they are seen"""
    import skia; H, W = e.H, e.W; px = W / 390; S = skia.Surface(W, H); c = S.getCanvas(); c.scale(px, px); N = skia.Surface(W, H); n = N.getCanvas(); n.scale(px, px); R = np.random.default_rng(3)
    def seen(q, kind): x, y = view(*q); i, j = int(y * px), int(x * px); return 0 <= i < H and 0 <= j < W and e.i[i, j] == e.k[kind] and np.linalg.norm(e.p[i, j] - q) < .9
    def path(P): b = skia.PathBuilder(); p = [view(*t) for t in P]; b.moveTo(*p[0]); [b.lineTo(*t) for t in p[1:]]; return b
    pen = lambda w, a: skia.Paint(Color=skia.ColorSetARGB(int(a * 255), 255, 255, 255), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
    for L in lines:
        z = L['size']
        for key, wd, m in (('pip', .50, 4), ('dip', .40, 2)):
            q, s, a = map(np.array, L[key])
            if not seen(q, L['kind']): continue
            for k in range(m):
                o = (k - (m - 1) / 2) * .17 * z + R.uniform(-.03, .03); w = wd * z * R.uniform(.62, 1) ; bow = -.10 * z * (1 + .8 * o); t = np.linspace(-1, 1, 9); c.drawPath(path([q + s * u * w + a * (o + bow * (1 - u * u) * (1 if k % 2 else .7)) for u in t]).detach(), pen(R.uniform(.45, .8), R.uniform(.22, .48)))
        q, s, a = map(np.array, L['nail'])
        if seen(q, L['kind']):
            t = np.linspace(0, 2 * np.pi, 40); se = lambda x: np.sign(x) * np.abs(x) ** .72; P = [q + s * se(np.cos(u)) * .46 * z + a * se(np.sin(u)) * .60 * z for u in t]; b = path(P); b.close(); n.drawPath(b.detach(), skia.Paint(Color=0xFFFFFFFF, AntiAlias=True)); c.drawPath(path([p for p, u in zip(P, t) if np.sin(u) < .45]).detach(), pen(.7, .55)); c.drawPath(path([p for p, u in zip(P, t) if np.sin(u) >= .45]).detach(), pen(.5, .3))
    D = blur(S.toarray()[..., 3].astype(np.float32) / 255, .18 * px)[..., None]; A = blur(N.toarray()[..., 3].astype(np.float32) / 255, .25 * px)[..., None]; base_ = blur(out, 1.5 * px)
    out = out * (1 - A * .55) + np.clip(base_ * np.array([1.10, 1.09, 1.13]) + np.array([.035, .025, .03]), 0, 1) * A * .55; return out * (1 - D) + base_ * np.array([.56, .42, .42]) * D
