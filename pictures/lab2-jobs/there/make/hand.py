"""The hand: bodycolour on rough paper. One function lays one stroke of a brush; everything in the picture is laid with it."""
import numpy as np, cv2
from numba import njit
import math


def lin2s(r):
    r = np.clip(r, 0, 1)
    return np.where(r <= .0031308, r * 12.92, 1.055 * r ** (1 / 2.4) - .055)


def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def paper(h, w, seed=1):
    """the grain of a rough sheet, 0 to 1, middle .5"""
    r = np.random.default_rng(seed)
    n = np.zeros((h, w), np.float32)
    for s, a in ((1.1, .8), (2.2, 1.), (4.5, .7), (11, .35)):
        g = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), s)
        n += a * g / g.std()
    n /= n.std()
    return np.clip(.5 + n * .19, 0, 1)


BR_N = 97
_b = np.random.default_rng(4).random((512, BR_N)).astype(np.float32)
_b = cv2.GaussianBlur(_b, (0, 0), sigmaX=1.25, sigmaY=.01)
BRISTLE = ((_b - _b.min(1, keepdims=True)) / np.ptp(_b, axis=1, keepdims=True)).astype(np.float32)


@njit(cache=True, fastmath=True)
def lay(can, grain, own, S, C, bristle, dry_all):
    """S: x0 y0 x1 y1 bend width taper0 taper1 opacity dryness id seed streak ; own: what each point belongs to, id<0: anywhere"""
    H, W = can.shape[0], can.shape[1]
    nb = bristle.shape[1]
    for i in range(S.shape[0]):
        x0, y0, x1, y1, bend, w, t0, t1, op, dry, idd, seed, streak = S[i]
        dx, dy = x1 - x0, y1 - y0
        L = math.sqrt(dx * dx + dy * dy) + 1e-6
        mx, my = (x0 + x1) / 2 - dy * bend, (y0 + y1) / 2 + dx * bend
        r = w * .5
        a0 = max(0, int(min(x0, x1, mx) - r - 1)); a1 = min(W - 1, int(max(x0, x1, mx) + r + 2))
        b0 = max(0, int(min(y0, y1, my) - r - 1)); b1 = min(H - 1, int(max(y0, y1, my) + r + 2))
        if a1 < a0 or b1 < b0:
            continue
        ux, uy = dx / L, dy / L
        br = bristle[int(seed) % bristle.shape[0]]
        cr, cg, cb = C[i, 0], C[i, 1], C[i, 2]
        for y in range(b0, b1 + 1):
            for x in range(a0, a1 + 1):
                if idd >= 0 and own[y, x] != int(idd):
                    continue
                # position along and across a gently bent path (parabola)
                px, py = x - x0, y - y0
                s = (px * ux + py * uy) / L
                if s < -.06 or s > 1.06:
                    continue
                off = 2 * bend * L * s * (1 - s)
                c = (-px * uy + py * ux) - off
                ss = min(max(s, 0.), 1.)
                ww = r
                if t0 > 0 and ss < t0: ww = r * math.sqrt(max(0., 1 - (1 - ss / t0) ** 2)) if t0 < .3 else r * (ss / t0) ** .7
                if t1 > 0 and ss > 1 - t1:
                    q = (1 - ss) / t1
                    ww = r * math.sqrt(max(0., 1 - (1 - q) ** 2)) if t1 < .3 else r * q ** .8
                over = 0.
                if s < 0: over = -s * L
                if s > 1: over = (s - 1) * L
                d = ww + .5 - math.sqrt(c * c + over * over)
                if d <= 0:
                    continue
                a = d if d < 1 else 1.
                if r < .5: a *= max(.35, r * 2)
                bi = (c / (r + 1e-6) * .5 + .5) * (nb - 1)
                bv = br[min(nb - 1, max(0, int(bi)))]
                g = grain[y, x]
                # a brush that runs dry: towards its end only the tops of the paper take colour
                dr = dry * (.35 + .9 * ss) * dry_all
                if dr > 0:
                    k = (g * .6 + bv * .5 + .15) - dr
                    k = k / .16 + .5
                    if k < 1: a *= max(0., k)
                if a <= 0: continue
                a *= op
                e = 1 + streak * (bv - .5) + streak * .35 * (g - .5)
                can[y, x, 0] += (cr * e - can[y, x, 0]) * a
                can[y, x, 1] += (cg * e - can[y, x, 1]) * a
                can[y, x, 2] += (cb * e - can[y, x, 2]) * a


class Sheet:
    def __init__(s, h, w, scale, ground='#e9dcc0', seed=1):
        s.h, s.w, s.k = h, w, scale
        s.grain = paper(h, w, seed)
        s.can = np.tile(hexc(ground), (h, w, 1)).astype(np.float32) * (1 + .05 * (s.grain[..., None] - .5))
        s.own = np.zeros((h, w), np.int32)
        s.r = np.random.default_rng(seed + 10)

    def lay(s, x0, y0, x1, y1, col, width, bend=0., t0=.15, t1=.35, op=.92, dry=.25, idd=-1, streak=.10):
        n = len(np.atleast_1d(x0))
        if n == 0: return
        S = np.empty((n, 13), np.float64)
        for j, v in enumerate((x0, y0, x1, y1, bend, width, t0, t1, op, dry, idd, s.r.integers(0, 512, n), streak)):
            S[:, j] = v
        C = np.empty((n, 3), np.float64); C[:] = col
        lay(s.can, s.grain, s.own, S, C, BRISTLE, 1.)


def tints(T, mask, n, r, soft=.12, n_fit=6000):
    """the colours that are mixed on the palette for one thing: n of them; every stroke takes the nearest"""
    lab = cv2.cvtColor(T.astype(np.float32), cv2.COLOR_RGB2Lab)
    p = lab[mask]
    if len(p) == 0: return lambda c, j=0: c
    q = p[r.integers(0, len(p), min(n_fit, max(len(p), 200)))].astype(np.float32)
    n = min(n, len(np.unique(q.round(1), axis=0)))
    cv2.setRNGSeed(3)
    _, _, cen = cv2.kmeans(q, n, None, (3, 25, .5), 2, cv2.KMEANS_PP_CENTERS)

    def pick(c, jitter=0.):
        c = np.asarray(c, np.float32).reshape(1, -1, 3)
        l = cv2.cvtColor(np.clip(c, 0, 1), cv2.COLOR_RGB2Lab)[0]
        if jitter: l = l + r.normal(0, jitter, l.shape) * [1, .6, .9]
        out = np.empty_like(l)
        for a in range(0, len(l), 20000):
            b = l[a:a + 20000]
            i = ((b[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
            out[a:a + 20000] = cen[i] * (1 - soft) + b * soft
        return np.clip(cv2.cvtColor(out[None].astype(np.float32), cv2.COLOR_Lab2RGB)[0], 0, 1)
    return pick


def scatter(mask, step, r):
    """places a step apart, never in rows"""
    h, w = mask.shape
    ys, xs = np.where(mask)
    if len(ys) == 0: return np.zeros(0), np.zeros(0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    gy, gx = np.mgrid[y0:y1:step, x0:x1:step]
    gy = (gy + r.uniform(0, step, gy.shape)).ravel(); gx = (gx + r.uniform(0, step, gx.shape)).ravel()
    ok = (gy < h) & (gx < w); gy, gx = gy[ok], gx[ok]
    ok = mask[gy.astype(int), gx.astype(int)]
    p = r.permutation(ok.sum())
    return gx[ok][p], gy[ok][p]


def flow(T, sigma):
    """the direction in which form runs: along edges, never across"""
    g = cv2.cvtColor(T.astype(np.float32), cv2.COLOR_RGB2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), max(.8, sigma * .35))
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    J = [cv2.GaussianBlur(q, (0, 0), sigma) for q in (gx * gx, gx * gy, gy * gy)]
    ang = .5 * np.arctan2(2 * J[1], J[0] - J[2]) + np.pi / 2
    coh = np.sqrt((J[0] - J[2]) ** 2 + 4 * J[1] ** 2) / (J[0] + J[2] + 1e-7)
    return ang, coh, J[0] + J[2]


def paint(S, T, mask, idd=-1, sizes=((16, 4.), (7, 3.5), (3.2, 3.5)), ang=None, angmix=.0, n=14, jit=2.0, thr=(0, .045, .035), op=.93, dry=.25, bend=.08, streak=.10, wild=.12, flowsig=6, soft=.15):
    """one thing, from broad to fine: a coat of broad strokes, then finer ones only where the picture still differs from what is seen.
    T: what is seen, sizes: (width, length in widths), ang: own direction of the thing in radians (number or field)"""
    if mask.sum() < 6: return
    r = S.r; k = S.k / 3
    ys, xs = np.where(mask)
    pad = int(40 * k) + 4
    Y0, Y1, X0, X1 = max(0, ys.min() - pad), min(S.h, ys.max() + pad), max(0, xs.min() - pad), min(S.w, xs.max() + pad)
    t = T[Y0:Y1, X0:X1]; m = mask[Y0:Y1, X0:X1]
    pick = tints(t, m, n, r, soft)
    mf = m.astype(np.float32)
    for li, (w, l) in enumerate(sizes):
        w = max(1.1, w * k)
        sg = max(.6, w * .28)
        # colour is taken only from the thing itself, not across its edge
        tb = cv2.GaussianBlur(t * mf[..., None], (0, 0), sg) / (cv2.GaussianBlur(mf, (0, 0), sg)[..., None] + 1e-4)
        a, coh, en = flow(t, max(1.5, flowsig * k * (w / (sizes[0][0] * k)) ** .5))
        if ang is not None:
            aa = ang if np.isscalar(ang) else ang[Y0:Y1, X0:X1]
            c = np.clip((coh - .35) * 2, 0, 1) * angmix
            vx = np.cos(2 * aa) * (1 - c) + np.cos(2 * a) * c; vy = np.sin(2 * aa) * (1 - c) + np.sin(2 * a) * c
            a = .5 * np.arctan2(vy, vx)
        step = w * (.62 if li == 0 else .75)
        cur = S.can[Y0:Y1, X0:X1]
        sel = m
        if li and thr[min(li, len(thr) - 1)] > 0:
            e = np.abs(cv2.GaussianBlur(cur, (0, 0), sg) - tb).max(-1)
            sel = m & (cv2.GaussianBlur(e, (0, 0), sg) > thr[min(li, len(thr) - 1)])
        x, y = scatter(sel, step * (1 if li == 0 else .85), r)
        if len(x) == 0: continue
        if li == 0 and w > 2.5:   # broad ones start a little inside, so that edges stay clean
            pass
        ix, iy = x.astype(int), y.astype(int)
        th = a[iy, ix] + r.normal(0, wild, len(x))
        ln = w * l * r.uniform(.6, 1.35, len(x))
        # shorter where the form turns quickly
        ln = np.where(coh[iy, ix] < .25, ln * .7, ln)
        dx, dy = np.cos(th) * ln / 2, np.sin(th) * ln / 2
        flip = r.random(len(x)) < .5
        dx = np.where(flip, -dx, dx); dy = np.where(flip, -dy, dy)
        col = pick(tb[iy, ix], jit)
        S.lay(x - dx + X0, y - dy + Y0, x + dx + X0, y + dy + Y0, col, w * r.uniform(.75, 1.2, len(x)), bend=r.normal(0, bend, len(x)), op=op, dry=dry if li == 0 else dry * .7, idd=idd, streak=streak)


def lines(S, pts_list, col, width, op=.9, dry=.15, taper=.3, idd=-1):
    """pen-like strokes of a fine brush along given polylines"""
    a = []
    for p, w in zip(pts_list, np.broadcast_to(width, len(pts_list))):
        p = np.asarray(p, float)
        n = len(p) - 1
        for i in range(n): a.append((*p[i], *p[i + 1], w * (1 if n < 3 else min(1, .5 + 1.4 * min(i + .5, n - i - .5) / n * 2))))
    if not a: return
    a = np.array(a)
    S.lay(a[:, 0], a[:, 1], a[:, 2], a[:, 3], col, a[:, 4], op=op, dry=dry, t0=0, t1=0, idd=idd, streak=.05)
