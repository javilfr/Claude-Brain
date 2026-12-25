"""Somebody who kneels by a pot, seen from behind, and the small winter guest. Built like a tailor's dummy, so that light and shadow fall on them as on all the rest."""
import numpy as np
from core import unit
PI = np.pi
class Body:
    def __init__(s, sc, at, yaw, k=1., pitch=None):  # yaw: direction faced, degrees from south towards west
        s.sc, s.at, s.k = sc, np.array(at, float), k; y = np.radians(yaw); s.R = np.array([-np.cos(y), np.sin(y), 0]); s.F = np.array([-np.sin(y), -np.cos(y), 0]); s.M = np.stack([s.R, s.F, [0, 0, 1.]])
    def w(s, p): return s.at + np.asarray(p, float) * s.k @ s.M
    def loft(s, path, a, b, pid, side=(1, 0, 0), seg=26, fold=0., seed=0, nf=9., cap=True, v0=0.):
        """a sleeve, a leg, a back: ovals (a across, b deep) along a path; fold: how much the cloth creases"""
        p = np.asarray(path, float); n = len(p); t = np.linspace(0, 1, n); T = np.linspace(0, 1, 44); q = np.stack([_sp(t, p[:, i], T) for i in range(3)], -1); A, Bb = _sp(t, np.broadcast_to(a, n) * 1., T), _sp(t, np.broadcast_to(b, n) * 1., T)
        if cap: e = np.clip(np.sin(PI * np.clip(T * 1.0, 0, 1)) * 5.2, 0, 1) ** .5; A, Bb = A * np.maximum(e, .02), Bb * np.maximum(e, .02)
        d = unit(np.gradient(q, axis=0)); u = np.broadcast_to(side, d.shape) - d * (d @ np.array(side, float))[:, None]; u = unit(u); v = np.cross(d, u); th = np.linspace(0, 2 * PI, seg + 1)[None]; rr = np.random.default_rng(seed); ph = rr.random(6) * 6.28; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        w = 1 + fold * (np.sin(T[:, None] * nf * 2.1 + 1.6 * np.sin(th + ph[0]) + ph[1]) * (.6 + .4 * np.sin(th * 2 + ph[2])) + .5 * np.sin(T[:, None] * nf * 4.3 + 2.2 * np.sin(th + ph[3]) + ph[4]))
        P = q[:, None] + u[:, None] * (A[:, None] * np.cos(th) * w)[..., None] + v[:, None] * (Bb[:, None] * np.sin(th) * w)[..., None]; W = s.w(P.reshape(-1, 3)).reshape(P.shape); du = np.roll(W[:, :-1], -1, 1) - np.roll(W[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1); N = unit(np.cross(du, np.gradient(W, axis=0)))
        c = s.w(q)[:, None]; N = N * np.where(((W - c) * N).sum(-1).mean() < 0, -1, 1); s.sc.grids(W[None], np.stack(np.broadcast_arrays(th / (2 * PI), L[:, None] * s.k + v0), -1)[None], N[None], np.array([pid]))
    def turned(s, prof, c, ax, pid, seg=44, wave=0., seed=0, front=(0, 1, 0)):
        """turned round an axis: the hat"""
        ax = unit(ax); u = unit(np.cross(ax, front)); v = np.cross(u, ax); p = np.asarray(prof, float); th = np.linspace(0, 2 * PI, seg + 1)[None]; z = p[:, 1:2] + wave * (p[:, :1] / p[:, 0].max()) ** 3 * (np.sin(2 * th + seed) + .5 * np.sin(3 * th + seed)); P = np.asarray(c, float) + (p[:, :1] * np.cos(th))[..., None] * u + (p[:, :1] * np.sin(th))[..., None] * v + z[..., None] * ax; W = s.w(P.reshape(-1, 3)).reshape(P.shape)
        du = np.gradient(W, axis=1); N = unit(np.cross(du, np.gradient(W, axis=0))); N = N * np.where((N @ (ax @ s.M)).mean() < 0, -1, 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); s.sc.grids(W[None], np.stack(np.broadcast_arrays(th / (2 * PI), L[:, None]), -1)[None], N[None], np.array([pid]))
def _sp(t, y, T):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(t, y)(T)
def kneeling(sc, at, yaw, reach, k=1.):
    """on both knees, sitting back on the heels, leaning to the pot; reach: where the two hands are, in the body's own metres (right, forward, up)"""
    b = Body(sc, at, yaw, k); P = sc.pieces; rng = np.random.default_rng(1)
    J = lambda lw=1.: P(1, 'cloth', '#fffaf0', '#f3e9dc', '#9da3cc', lw, par=(6, 14, 1., .052)); T_ = lambda lw=1.05: P(1, 'cloth', '#7f97c4', '#46639b', '#263764', lw, par=(9, 20, 0, 0)); sh = lambda lw=.9: P(1, 'cloth', '#d9925c', '#b4683f', '#65394a', lw, par=(6, 30, 0, 0)); so = lambda: P(1, 'cloth', '#ecd2a6', '#d0ac7c', '#7d6678', .8, par=(30, 60, 0, 0))
    for s in (-1, 1):  # shins on the ground, soles up
        b.loft([(s * .115, .28, .060), (s * .115, .10, .062), (s * .110, -.09, .060), (s * .105, -.19, .062)], [.052, .062, .055, .040], [.050, .056, .050, .040], T_(), fold=.045, seed=3 + s, nf=8)
        b.loft([(s * .105, -.17, .070), (s * .108, -.24, .072), (s * .116, -.33, .052), (s * .120, -.40, .026)], [.038, .044, .048, .036], [.040, .042, .034, .022], sh(), fold=0.)
        b.loft([(s * .105, -.165, .108), (s * .108, -.23, .100), (s * .117, -.32, .078), (s * .122, -.405, .036)], [.032, .035, .043, .034], [.010, .010, .010, .009], so(), fold=0.)
        b.loft([(s * .075, -.10, .215), (s * .095, .04, .20), (s * .112, .20, .155), (s * .118, .30, .090)], [.090, .092, .080, .066], [.098, .092, .078, .066], T_(), fold=.035, seed=7 + s, nf=7)
    tr = T_(1.1); b.loft([(0, -.10, .115), (0, -.125, .20), (0, -.10, .29), (0, -.045, .385)], [.135, .182, .175, .148], [.10, .125, .125, .108], tr, fold=.018, seed=5, nf=6); b.loft([(0, -.205, .135), (0, -.222, .20), (0, -.195, .27)], [.004, .005, .004], [.012, .014, .012], P(1, 'cloth', '#4a659a', '#33497c', '#1f2c54', .5, par=(6, 20, 0, 0)))
    j = J(1.1); sp = [(0, -.075, .345), (0, -.030, .43), (0, .055, .56), (0, .135, .675), (0, .195, .755), (0, .235, .81)]; b.loft(sp, [.158, .150, .172, .188, .150, .062], [.118, .112, .118, .112, .088, .060], j, fold=.020, seed=9, nf=8)
    b.loft([(0, .215, .785), (0, .240, .825), (0, .262, .855)], [.064, .060, .055], [.066, .060, .055], P(1, 'cloth', '#f08a5c', '#d55a38', '#83304a', .9, par=(8, 20, 0, 0)), fold=.05, seed=2, nf=10)   # a neckerchief
    for s, h in zip((-1, 1), reach):
        h = np.array(h, float); S = np.array([s * .172, .165, .700]); m = (S + h) / 2; E = m + np.array([s * .085, -.05, -.105]); W = h + unit(E - h) * .085
        b.loft([S - [s * .055, .0, -.015], S, (S + E) / 2 + [s * .012, 0, 0], E, (E + W) / 2, W], [.060, .068, .056, .050, .043, .034], [.060, .068, .056, .050, .043, .034], j, fold=.050, seed=11 + s, nf=13); g = P(1, 'cloth', '#f0c987', '#d6a35e', '#7d5a62', .8, par=(10, 30, 0, 0))
        d = unit(h - W); b.loft([W - d * .012, W + d * .03, W + d * .075], [.036, .040, .034], [.030, .026, .020], g, fold=.03); u = unit(np.cross(d, [0, 0, 1.]))
        for q in range(4): f = W + d * .066 + u * (q - 1.5) * .017; b.loft([f, f + d * .030 + [0, 0, -.006], f + d * .050 + [0, 0, -.024]], [.0092, .009, .007], [.0092, .009, .007], g)
    # the apron, seen from behind: two straps that cross, a band, a bow
    ap = lambda lw=.7: P(1, 'cloth', '#7fb49a', '#4d8a76', '#2b5560', lw, par=(12, 30, 0, 0)); band = lambda t, g: np.array([_sp(np.linspace(0, 1, 6), np.array(sp)[:, i], t) for i in range(3)])
    b.loft([(0, -.062, .372), (0, -.045, .398)], [.166, .164], [.128, .126], ap(.8), cap=False)
    for s in (-1, 1): b.loft([(s * .030, -.158, .400), (-s * .012, -.120, .520), (-s * .062, -.040, .640), (-s * .098, .060, .735), (-s * .105, .160, .800)], [.016] * 5, [.006] * 5, ap(.7), cap=False)
    bw = ap(.8)
    for s in (-1, 1): b.loft([(0, -.180, .386), (s * .045, -.200, .412), (s * .085, -.196, .402), (s * .078, -.194, .376), (s * .030, -.196, .378), (0, -.184, .384)], [.008, .013, .015, .015, .012, .008], [.006] * 6, bw, side=(0, 1, .4), cap=False); b.loft([(s * .004, -.186, .384), (s * .030, -.215, .330), (s * .044, -.236, .262), (s * .062, -.243, .205)], [.010, .015, .017, .019], [.004] * 4, ap(.7), cap=False)
    b.loft([(-.013, -.190, .388), (.013, -.190, .384)], [.014, .014], [.014, .014], bw)
    # head and hat, bent over the work
    b.loft([(0, .235, .84), (0, .270, .885), (0, .300, .935)], [.060, .082, .070], [.066, .090, .070], P(1, 'cloth', '#8d7466', '#6b5450', '#42343f', .8, par=(40, 8, 0, 0))); ax = np.array([.05, .50, .86]); c = np.array([0, .285, .925]); st = lambda lw: P(1, 'cloth', '#fbe3a0', '#e6bd6c', '#93705f', lw, par=(4, 10, 2., .016))
    q = np.linspace(0, 1, 10); b.turned([(.103, .0)] + [(.103 + .125 * x, -.004 - .030 * x ** 1.6) for x in q], c, ax, st(1.1), wave=.012, seed=1.); b.turned([(.103, 0), (.101, .035), (.094, .070), (.078, .094), (.050, .104), (.001, .106)], c, ax, st(1.0)); b.turned([(.1055, .002), (.1045, .030)], c, ax, P(1, 'cloth', '#e0633f', '#bf4530', '#6f2740', .7, par=(6, 40, 0, 0)))
def redstart(sc, at, yaw, k=1.):
    """a cock black redstart, 14 cm: ash-grey cap and back, sooty face and breast, a white streak in the wing, and the rust-red tail that never keeps still"""
    b = Body(sc, at, yaw, k); P = sc.pieces; lc = '#191722'; W = lambda v: np.asarray(v, float) @ b.M; cm = lambda *p: [tuple(x / 100. for x in q) for q in p]; r = np.random.default_rng(5)
    Q = lambda L, Mi, D, lw=.7: P(1, 'cloth', L, Mi, D, lw, lc=lc, par=(26, 90, 0, 0))
    # tail: long feathers one over the other, the middle pair dark
    n = 7; a = np.linspace(-.13, .13, n); tail = P(n, 'cloth', '#ffab58', '#e8712a', '#a8482f', .5, lc='#5a241f', par=(10, 60, 0, 0)); base = np.array([0, -.034, .040]); sc.blades(np.repeat(b.w(base)[None], n, 0) + W(np.c_[a * .02, 0 * a, -.0008 * np.arange(n)]), W(np.stack([a, -.80 + 0 * a, -.60 + 0 * a], -1)), W([0, -.60, .80]), .062 * k, .0115 * k, lambda t: (.62 + .38 * t) * np.where(t > .95, .75, 1), tail + np.arange(n), ns=7)
    sc.blades(b.w(base + [0, 0, .0016]), W([[0, -.80, -.595]]), W([0, -.60, .80]), .061 * k, .0085 * k, lambda t: (.62 + .38 * t) * np.where(t > .95, .7, 1), P(1, 'cloth', '#7d4d3f', '#5b3431', '#3b2530', .45, lc=lc, par=(10, 60, 0, 0)), ns=7)
    # body: sooty in front, paler to the belly, grey over the back
    b.loft(cm((0, -4.0, 3.7), (0, -2.4, 3.7), (0, -.4, 4.5), (0, 1.4, 6.0), (0, 2.3, 7.4), (0, 2.6, 8.2)), [.007, .0195, .0255, .0235, .0175, .013], [.007, .0195, .0245, .0230, .0175, .013], Q('#4b4c60', '#2c2c3a', '#191822', .85))
    b.loft(cm((0, -3.6, 3.15), (0, -2.2, 2.95), (0, -.7, 3.15), (0, .3, 3.7)), [.006, .0150, .0170, .010], [.005, .0125, .0140, .009], Q('#b7b3bd', '#878896', '#53546a', .3))
    b.loft(cm((0, -3.7, 4.75), (0, -2.3, 5.45), (0, -.7, 6.45), (0, .8, 7.5), (0, 1.5, 8.7), (0, 2.6, 9.55), (0, 3.8, 9.35)), [.006, .0165, .0215, .0190, .0160, .0140, .006], [.004, .0085, .0110, .0110, .0085, .0060, .003], Q('#a9b1c8', '#7b839c', '#474d68', .55))
    b.loft(cm((0, 1.5, 8.3), (0, 2.6, 8.55), (0, 3.9, 8.60), (0, 4.7, 8.35)), [.012, .0172, .0155, .007], [.011, .0150, .0135, .007], Q('#45455a', '#262632', '#14131b', .75))
    b.loft(cm((0, 4.5, 8.45), (0, 5.4, 8.40), (0, 6.3, 8.20)), [.0036, .0022, .0005], [.0034, .0021, .0005], Q('#4e4e5c', '#262630', '#15141c', .55))
    for s in (-1, 1):
        b.loft([(s * .0136, .0362, .0888), (s * .0162, .0366, .0890)], [.0027, .0027], [.0027, .0027], P(1, 'dark', '#0c0a10', '#0c0a10', '#08070b', .55, lc='#7c8296')); b.loft([(s * .0164, .0374, .0899), (s * .0172, .0375, .0900)], [.0009, .0009], [.0009, .0009], P(1, 'plain', '#ffffff', '#ffffff', '#ffffff', 0))
        # the closed wing: small coverts, then the long quills with pale edges, the white streak between
        m = 9; e = np.linspace(0, 1, m); q = P(m, 'leaf', '#8d8896', '#57536a', '#2d2b40', .5, lc=lc, par=(0, 0, 0, 0), rng=r, var=.04); B_ = np.stack([s * (.0285 - .0045 * e), .016 - .016 * e, .066 - .017 * e], -1); D_ = np.stack([-s * (.01 + .07 * e), -.80 - .1 * e, -.50 - .02 * e], -1); sc.blades(b.w(B_), W(D_), W([s * .92, -.05, .38]), (.060 - .020 * (1 - e) * (e < .3) - .006 * e) * k, .0125 * k, lambda t: np.sin(PI * (t * .78 + .16)) ** .6, q + np.arange(m), bend=.12, ns=8)
        w = P(3, 'plain', '#ffffff', '#f3f4fa', '#b7bbd2', .25, lc=lc); sc.blades(b.w(B_[3:6] + [s * .0022, -.015, -.008]), W(D_[3:6]), W([s * .92, -.05, .38]), .026 * k, .0048 * k, lambda t: np.sin(PI * (t * .8 + .1)), w + np.arange(3), ns=4)
        c = P(8, 'leaf', '#a3a7bd', '#6a6d85', '#3a3b54', .4, lc=lc, par=(0, 0, 0, 0), rng=r, var=.05); g = np.arange(8); sc.blades(b.w(np.stack([s * (.0292 - .0012 * (g // 4)), .019 - .0065 * (g % 4) - .002 * (g // 4), .0705 - .0055 * (g % 4) - .0075 * (g // 4)], -1)), W([-s * .10, -.75, -.60]), W([s * .92, .05, .38]), .0165 * k, .0095 * k, lambda t: np.sin(PI * (t * .75 + .22)) ** .6, c + g, bend=.2, ns=5)
        lg = lambda: Q('#5d5866', '#34303c', '#1e1b25', .45); b.loft([(s * .009, -.004, .028), (s * .010, -.007, .014), (s * .010, .001, .002)], [.0019, .0012, .0012], [.0019, .0012, .0012], lg())
        for z in (-.5, 0, .5): b.loft([(s * .010, .001, .002), (s * .010 + z * .011, .012, .0014)], [.0011, .0008], [.0011, .0008], lg())
