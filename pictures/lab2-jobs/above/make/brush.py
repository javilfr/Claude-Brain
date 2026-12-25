"""One brush for everything: a stroke is a bent line that swells and thins, full of bristles, dry where the hand is light, kept to its thing by the mask."""
import numpy as np, numba as nb
from scipy.ndimage import gaussian_filter
_r = np.random.default_rng(1)
_b = gaussian_filter(_r.standard_normal((256, 2048)), (.9, 26), mode='wrap'); BR = ((np.argsort(np.argsort(_b.ravel())) / _b.size).reshape(_b.shape)).astype('f4')
def paper(h, w, seed=4):
    n = np.random.default_rng(seed).standard_normal((h, w)); n = gaussian_filter(n, 1.0) + gaussian_filter(n, 2.2) * 1.6; return ((n - n.min()) / (n.max() - n.min())).astype('f4')
@nb.njit(cache=True, fastmath=True)
def lay(img, ids, depth, tooth, PX, PY, N, W, COL, A, DRY, WANT, ROOT, T0, SEED, BR, stamp, cov, base):
    """PX, PY: points (n, k); W: widths; WANT: thing the stroke belongs to, -1 any; ROOT: with a depth > 0 the stroke passes before all that is farther"""
    H, Wd = ids.shape
    for s in range(PX.shape[0]):
        k = N[s]; L = 0.
        for i in range(k - 1): L += np.hypot(PX[s, i + 1] - PX[s, i], PY[s, i + 1] - PY[s, i])
        if L < .5: continue
        run = 0.; row = (SEED[s] * 37) % 256; off = (SEED[s] * 911) % 2048; w0 = W[s]; tag = base + s + 1
        for i in range(k - 1):
            ax, ay, bx, by = PX[s, i], PY[s, i], PX[s, i + 1], PY[s, i + 1]; dx, dy = bx - ax, by - ay; l = np.hypot(dx, dy)
            if l < 1e-6: continue
            ux, uy = dx / l, dy / l; r = w0 / 2 + 1.5
            for y in range(max(0, int(min(ay, by) - r)), min(H, int(max(ay, by) + r) + 2)):
                for x in range(max(0, int(min(ax, bx) - r)), min(Wd, int(max(ax, bx) + r) + 2)):
                    if WANT[s] >= 0 and ids[y, x] != WANT[s]: continue
                    if ROOT[s] > 0 and depth[y, x] < ROOT[s]: continue
                    qx, qy = x - ax, y - ay; t = qx * ux + qy * uy; tc = min(max(t, 0.), l); v = (qx - tc * ux) * -uy + (qy - tc * uy) * ux; d = np.hypot(qx - tc * ux, qy - tc * uy); f = (run + tc) / L
                    e = min(f / max(T0[s], 1e-3), 1.) if f < .5 else min((1 - f) / .45, 1.); hw = w0 / 2 * (.18 + .82 * e ** .6); c = hw - d + .5
                    if c <= 0: continue
                    c = min(c, 1.); b = BR[(row + int((v / max(w0, 1.) + .5) * max(w0, 1.) * 1.1 + 60)) % 256, (off + int(run + tc)) % 2048]; dr = DRY[s] * (.55 + .9 * f)
                    g = .55 * b + .45 * tooth[y, x]; c *= min(1., max(0., (g - dr * .72) * 7. + .5)) if dr > 0 else 1.
                    c *= A[s]
                    if c <= .004: continue
                    old = cov[y, x] if stamp[y, x] == tag else 0.
                    if c <= old: continue
                    q = (c - old) / (1 - old + 1e-6); stamp[y, x] = tag; cov[y, x] = c; m = 1 + .16 * (b - .5)
                    for z in range(3): img[y, x, z] += (min(1., COL[s, z] * m) - img[y, x, z]) * q
            run += l
class Brush:
    def __init__(s, img, ids, depth, seed=1): s.img = img; s.ids = ids.astype('i4'); s.depth = depth.astype('f4'); s.t = paper(*ids.shape); s.stamp = np.zeros(ids.shape, 'i8'); s.cov = np.zeros(ids.shape, 'f4'); s.n = 0; s.r = np.random.default_rng(seed)
    def put(s, X, Y, W, C, A=1., dry=0., want=-1, root=0., t0=.12, n=None):
        m = len(X)
        if not m: return
        f = lambda a, t='f4': np.ascontiguousarray(np.broadcast_to(np.asarray(a, t), (m,))); lay(s.img, s.ids, s.depth, s.t, np.ascontiguousarray(X, 'f4'), np.ascontiguousarray(Y, 'f4'), f(X.shape[1] if n is None else n, 'i8'), f(W), np.ascontiguousarray(np.broadcast_to(np.asarray(C, 'f4'), (m, 3))), f(A), f(dry), f(want, 'i8'), f(root), f(t0), s.r.integers(0, 1 << 30, m), BR, s.stamp, s.cov, s.n); s.n += m
    def follow(s, x, y, th, L, k=7, jit=0., bend=0.):
        """lines of length L through (x, y) along the field of directions th (radians, by pixel)"""
        h, w = s.ids.shape; m = len(x); X = np.empty((m, 2 * k + 1)); Y = X.copy(); X[:, k] = x; Y[:, k] = y; L = np.broadcast_to(L, m); j = s.r.normal(0, jit, m) if jit else np.zeros(m)
        t0 = th[y.astype(int).clip(0, h - 1), x.astype(int).clip(0, w - 1)] + j
        for sg in (1, -1):
            px, py, pt = x.astype(float).copy(), y.astype(float).copy(), t0.copy()
            for i in range(1, k + 1):
                a = th[py.astype(int).clip(0, h - 1), px.astype(int).clip(0, w - 1)] + j; a = a + np.pi * np.round((pt - a) / np.pi); a = a + bend * i * sg; px = px + sg * np.cos(a) * L / (2 * k); py = py + sg * np.sin(a) * L / (2 * k); X[:, k + sg * i] = px; Y[:, k + sg * i] = py; pt = a
        return X, Y
    def scatter(s, mask, gap):
        """places about `gap` apart, inside the mask, in a loose order"""
        h, w = mask.shape; ny, nx = max(1, int(h / gap)), max(1, int(w / gap)); g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2) + s.r.random((nx * ny, 2)); x = (g[:, 0] * w / nx).clip(0, w - 1); y = (g[:, 1] * h / ny).clip(0, h - 1); k = mask[y.astype(int), x.astype(int)]; o = s.r.permutation(int(k.sum())); return x[k][o], y[k][o]
