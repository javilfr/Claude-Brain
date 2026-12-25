"""Washes, pen and paper: from the pieces that the eye sees to a sheet in ink and watercolour."""
import numpy as np, cv2, ctypes
from core import B, ptr, F, M, Sun
def noise(h, w, s, seed, octv=4, stretch=1.):
    """soft noise, -1..1; s: size of its largest cloud in pixels"""
    r = np.random.default_rng(seed); o = np.zeros((h, w), F); a, t = 1., 0.
    for k in range(octv):
        gh, gw = max(2, int(h / s * stretch) + 3), max(2, int(w / s) + 3); g = r.random((gh, gw)).astype(F); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5; s = max(1.5, s / 2.1)
    return (o / t - .5) * 2.4
def paperground(H, W, S):
    """cold pressed paper: its teeth decide where the pigment settles"""
    r = np.random.default_rng(4); g = r.random((H, W)).astype(F); a = cv2.GaussianBlur(g, (0, 0), .55 * S); b = cv2.GaussianBlur(r.random((H, W)).astype(F), (0, 0), 1.5 * S / 2); f = lambda x: (x - x.mean()) / x.std(); return np.clip(.65 * f(a) + .5 * f(b), -2.5, 2.5)
def sky(H, W, S, eye, seed=1, sunside=0.):
    """a graded wash, laid wet from above in broad strokes; the cirrus is paper left bare and lifted with a dry brush"""
    hy = eye.hy * S; y = np.arange(H, dtype=F)[:, None] / S; x = np.arange(W, dtype=F)[None] / S; t = np.clip(y / eye.hy, 0, 1.05)
    warp = noise(H, W, 130 * S, seed, 3) * .10 + noise(H, W, 34 * S, seed + 1, 3, 3.5) * .055; q = np.clip(t + warp, 0, 1)[..., None]
    c = np.array([[.16, .45, .80], [.27, .57, .88], [.47, .72, .93], [.70, .85, .94], [.90, .92, .88], [.99, .92, .80]], F); p = np.array([0, .28, .55, .76, .92, 1.]); im = np.concatenate([np.interp(q[..., 0], p, c[:, k])[..., None] for k in range(3)], -1).astype(F)
    # strokes of the big brush: long, slightly rising bands
    yy = y - .10 * x; band = noise(H, W, 26 * S, seed + 5, 2, 5.); im *= (1 + .045 * band * (1 - q[..., 0] * .6))[..., None]
    # cirrus: combed out by the wind high above
    Y, X = np.meshgrid(np.arange(H, dtype=F) / S, np.arange(W, dtype=F) / S, indexing='ij'); an = -.32; U = X * np.cos(an) - Y * np.sin(an); Vv = X * np.sin(an) + Y * np.cos(an)
    rm = lambda n, x, y: cv2.remap(n, x.astype(F), y.astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    big = rm(noise(1200, 1200, 420, seed + 11, 4), (U + 300) * .8, (Vv + 340) * 2.0); bend = 9 * rm(noise(700, 700, 200, seed + 12, 3), (U + 250) * .7, (Vv + 250) * .7)
    fine = rm(noise(2400, 2400, 220, seed + 13, 6), (U + 300) * 1.1, (Vv + bend + 340) * 9.); cl = np.clip((big * .9 + fine * .75 - .42) * 2.4, 0, 1); cl = cl * np.clip((y - 10) / 40, 0, 1) * np.clip((eye.hy - y) / 60, 0, 1); cl = cl ** 1.1 * .80
    im = im * (1 - cl[..., None]) + np.array([.995, .975, .94], F) * cl[..., None]; return np.clip(im, 0, 1)
def soft(m, s): return cv2.GaussianBlur(m, (0, 0), s)
def draw(sc, eye, sun, near, far, imgs=None, log=print, glass=None, seed=1, floorart=None, skyart=True):
    """near, far: boxes (lo, hi, resolution) which the sun maps cover"""
    S = eye.S; zb, pb, ub, nb = eye.look(sc); H, W = zb.shape; log('seen', H, W, sc.np)
    m1 = sun.map(sc, *near); m2 = sun.map(sc, *far); log('sun')
    r, f = eye.basis(); eb = np.array([*eye.pos, *r, *f, eye.f * S, eye.cx * S, eye.hy * S], F); sb = np.array([*sun.r, *sun.u, *sun.d], F); mm = lambda m, b: np.array([m['x0'], m['y0'], m['k'], m['res'], b], F)
    q = 3 if S > 3 else 2 if S > 1.4 else 1; h2, w2 = H // q, W // q; dz = np.ascontiguousarray(np.where(zb[::q, ::q] > 0, 1 / np.maximum(zb[::q, ::q], 1e-9), 0)[:h2, :w2].astype(F)); ao = np.zeros((h2, w2), F)
    from core import R; ff = ctypes.c_float; R.shut(w2, h2, ptr(dz), ff(eye.f * S / q), ff(.16), ptr(ao)); ao = np.ascontiguousarray(cv2.resize(soft(ao, 1.6), (W, H), interpolation=cv2.INTER_LINEAR)); log('shut')
    if imgs: io, off = [], 0; 
    if imgs:
        for im in imgs: io += [off, im.shape[1], im.shape[0]]; off += im.size
        ia = np.concatenate([im.reshape(-1) for im in imgs]).astype(np.uint8); io = np.array(io, np.int32)
    else: ia, io = np.zeros(4, np.uint8), np.zeros(3, np.int32)
    def paint(zb, pb, ub, nb, ao):
        rgb = np.zeros((H, W, 3), F); wid = np.zeros((H, W), np.int32); ink = np.zeros((H, W), F); lit = np.zeros((H, W), F)
        B.paint(W, H, ff(S), ptr(zb), ptr(pb), ptr(ub), ptr(nb), ptr(sc.table), ptr(eb), ptr(sb), ptr(m1['z']), ptr(mm(m1, .010)), ptr(m2['z']), ptr(mm(m2, .30)), ptr(ao), ptr(ia), ptr(io), ptr(rgb), ptr(wid), ptr(ink), ptr(lit)); return rgb, wid, ink, lit
    rgb, wid, ink, lit = paint(zb, pb, ub, nb, ao); del ub, nb, ao; log('painted')
    void = pb == 0
    if skyart: sk = sky(H, W, S, eye, seed); rgb[void] = sk[void]; del sk
    if floorart is not None: rgb = floorart(rgb, zb, pb, eye, sc, lit)
    # the edge of every wash is a little darker: pigment runs there and dries
    e = np.zeros((H, W), np.uint8); d = wid[:, 1:] != wid[:, :-1]; e[:, 1:] |= d; e[:, :-1] |= d; d = wid[1:] != wid[:-1]; e[1:] |= d; e[:-1] |= d; e[void] = 0; dist = cv2.distanceTransform((1 - e), cv2.DIST_L2, 3); del e, wid; n = noise(H, W, 14 * S, 77, 3); dens = .13 * np.exp(-(dist / (.55 * S)) ** 2) * (1 + .8 * n) - .035 * np.exp(-((dist - 2.2 * S) / (1.3 * S)) ** 2)
    # here and there a sliver of bare paper between the wash and the line
    g = noise(H, W, 9 * S, 78, 3); sl = np.clip((g - .42) * 5, 0, 1) * np.clip(1 - np.abs(dist - .5 * S) / (.42 * S), 0, 1) * (lit > .5) * (zb > 1 / 14.) * .55; del dist
    lum = rgb.mean(-1); dens = dens * np.clip(1.25 - lum, .25, 1); rgb = np.clip(rgb, .004, 1) ** (1 + dens[..., None] * 2.2); rgb = rgb * (1 - sl[..., None]) + np.array([.995, .975, .93], F) * sl[..., None]; del dens, sl, g, n
    # colour and line never meet exactly
    dx, dy = noise(H, W, 40 * S, 91, 2) * .75 * S, noise(H, W, 40 * S, 92, 2) * .75 * S; X, Y = np.meshgrid(np.arange(W, dtype=F), np.arange(H, dtype=F)); rgb = cv2.remap(rgb, X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); del dx, dy
    own = np.where(ink > 0, pb, 0).astype(np.int32); B.pen(W, H, ff(S), ptr(zb), ptr(pb), ptr(sc.table), ptr(lit), ptr(ink), ptr(own)); log('pen')
    lc = sc.table[own][..., 11:14].astype(F); z = np.where(zb > 0, 1 / np.maximum(zb, 1e-9), 1e4); fd = np.clip((z - 14) / 420, 0, 1)[..., None] ** .5 * .62; lc = lc * (1 - fd) + np.array([.42, .50, .68], F) * fd; a = np.clip(ink * (.90 + .16 * noise(H, W, 5 * S, 93, 2)), 0, 1)[..., None] * (1 - fd * .35) * .93
    for g_ in (glass or []):  # the pane: what stands behind it is a little cooler, and the sky lies on it in slanting streaks
        xg, y0, z0, y1, z1 = g_; pr = eye.see([(xg, y0, z0), (xg, y1, z0), (xg, y1, z1), (xg, y0, z1)]); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(pr[:, :2]).astype(np.int32), 1); ax = (np.arange(W, dtype=F) + .5 - eye.cx * S) / (eye.f * S); dg = (xg - eye.pos[0]) / (f[0] + r[0] * ax); m = (m > 0) & (zb < 1 / (dg[None] + .012)); yy, xx = np.nonzero(m)
        if not len(yy): continue
        w_ = xx.max() - xx.min() + 1; q_ = (xx - xx.min()) / w_ + (yy - yy.min()) / (w_ * 1.5) + .10 * noise(H, W, 30 * S, 41, 2)[yy, xx]; st = np.zeros(len(yy), F)
        for c_, b_, k_ in ((.75, .14, .34), (1.02, .05, .26), (2.35, .10, .26), (2.62, .20, .16)): st = np.maximum(st, k_ * np.clip((b_ - np.abs(q_ - c_)) / .03, 0, 1))
        k_ = (.10 + st)[:, None]; sky_ = np.array([.80, .90, .98], F); rgb[yy, xx] = rgb[yy, xx] * (1 - k_) + sky_ * k_; a[yy, xx] *= (1 - .9 * st)[:, None]
    # the hand is never quite steady
    wx, wy = noise(H, W, 60 * S, 95, 3) * .55 * S, noise(H, W, 60 * S, 96, 3) * .55 * S; out = rgb * (1 - a) + lc * a; out = cv2.remap(out, X + wx, Y + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); log('laid'); return out, dict(z=zb, p=pb, lit=lit)
def words(im, S, view, sc=None):
    """the words, painted on the wall with one brush in washing blue"""
    import letters as Lt
    H, W = im.shape[:2]; g = paperground(H, W, S)
    for t in view['words']:
        a, br, _ = Lt.write(H, W, t['text'], t['x'] * S, t['y'] * S, t['xh'] * S, w=t['w'], flat=t.get('flat', .5), angle=t.get('angle', 28), seed=t.get('seed', 3), track=t.get('track', .1), wob=t.get('wob', .018))
        c = np.array(t['col'], F); dry = np.clip((br - .62) * 2.2, 0, 1) * t.get('dry', .5); den = 1 + .28 * noise(H, W, 22 * S, 5, 3) + .10 * noise(H, W, 4 * S, 6, 2); ed = np.clip(a - soft(a, .9 * S), 0, 1) * 1.1; k = a * (1 - dry * np.clip(.5 + .5 * g, 0, 1)) * t.get('op', .96); k = np.clip(k, 0, 1)[..., None]; ink = np.clip(c, .01, 1)[None, None] ** (np.clip(den, .55, 1.6) + ed)[..., None]; im = im * (1 - k) + ink * im ** .35 * k
    return im
def onpaper(im, S, grain=1.):
    """the tooth of the paper goes through everything, and a little of its warm white"""
    H, W = im.shape[:2]; g = paperground(H, W, S); l = im.mean(-1); blue = np.clip((im[..., 2] - im[..., 0] - .25) * 3, 0, 1); g = g * (1 - .45 * blue); im = np.clip(im, .004, 1) ** (1 + grain * (.085 * g * np.clip(1.4 - l, .3, 1))[..., None]); im = im * (1 + 0.012 * grain * g[..., None]); return np.clip(im * np.array([1., .992, .972], F), 0, 1)
