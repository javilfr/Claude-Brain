"""The land: one height function, one colour function, both of metres. Marsh z=0, the crest of the dike 3.2 m, the eye 4.85 m."""
import numpy as np
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
import cv2

EYE = 4.85
_rng = np.random.default_rng(7)
_tab = _rng.random((1024, 1024)).astype(np.float32)


def vnoise(x, y, seed=0):
    x = np.asarray(x, np.float64) + seed * 37.17
    y = np.asarray(y, np.float64) + seed * 91.73
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    g = lambda a, b: _tab[(a) & 1023, (b) & 1023]
    return ((g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v) * 2 - 1


def fbm(x, y, oct=5, seed=0, gain=.5, lac=2.03):
    s, a, n = 0, 1, 0
    c, d = np.cos(.6), np.sin(.6)
    for i in range(oct):
        s = s + a * vnoise(x, y, seed + i * 5)
        n += a
        a *= gain
        x, y = (x * c - y * d) * lac, (x * d + y * c) * lac
    return s / n


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spline(pts, n=1600):
    p = np.array(pts, float)
    tck, _ = splprep([p[:, 0], p[:, 1]], s=0, k=3)
    return np.array(splev(np.linspace(0, 1, n), tck)).T


# the main creek: x, y, half width of the water bed at the banks
CREEK_K = [(17, 9.5), (9.2, 12.4), (3.4, 15.6), (.4, 20), (1.6, 26.5), (8.6, 33), (13, 41), (9, 51), (-3, 61), (-10, 76), (-5, 96), (9, 116), (18, 140), (17, 168)]
CREEK = spline(CREEK_K)
SIDE = [spline(p, 500) for p in (
    [(.2, 20.5), (-3.6, 21.8), (-6.5, 24.6), (-11, 25.8), (-16, 30), (-24, 31), (-34, 38)],
    [(12.6, 41.5), (17, 42.5), (21, 47), (27, 48), (34, 55), (45, 58)],
    [(-9.8, 74), (-16, 78), (-22, 76), (-31, 84), (-45, 86)],
    [(-6.5, 24.6), (-7.6, 28), (-6.4, 31.5), (-9, 35)],
    [(17, 42.5), (18, 39), (22, 36), (25, 31)],
    [(-4.6, 96.5), (-14, 104), (-22, 103), (-36, 114)],
    [(9, 116.5), (18, 117), (27, 109), (38, 111)])]
DIKE = spline([(-160, -30), (-60, -9), (-20, -1.5), (0, 0), (20, .5), (42, 10), (58, 40), (62, 85), (50, 130), (24, 168), (-14, 184), (-70, 190), (-130, 214), (-176, 300), (-214, 450), (-270, 800)], 3000)
_ct, _dt = cKDTree(CREEK), cKDTree(DIKE)
_st = [cKDTree(s) for s in SIDE]


def creek_dist(x, y):
    """distance beyond the edge of the bed, main and side creeks (negative inside)"""
    q = np.stack([np.ravel(x), np.ravel(y)], 1)
    d, i = _ct.query(q)
    t = i / len(CREEK)
    hw = 1.75 + 1.7 * t
    wob = .55 * vnoise(q[:, 0] * .55, q[:, 1] * .55, 3) + .25 * vnoise(q[:, 0] * 1.7, q[:, 1] * 1.7, 4)
    m = d - hw - wob * (1 + t)
    s = np.full(len(q), 1e9)
    for k, tr in enumerate(_st):
        e, j = tr.query(q)
        u = j / len(SIDE[k])
        s = np.minimum(s, e - (.55 * (1 - u) + .12) * (1 if k < 3 else .7) * (1.5 if k > 1 else 1) - wob * .35)
    return m.reshape(np.shape(x)), s.reshape(np.shape(x))


def shore(x, y):
    """metres of foreland left before the open flats, which lie to the north-west: negative where the sea is"""
    e = np.interp(y, [0, 25, 60, 110, 200, 300, 450, 800, 1500], [-34, -36, -52, -86, -168, -214, -250, -306, -420])
    return x - e - 5 * vnoise(y * .06, x * .02, 77) - 2.2 * vnoise(y * .22, x * .05, 78)


def dike_dist(x, y):
    q = np.stack([np.ravel(x), np.ravel(y)], 1)
    d, i = _dt.query(q)
    return d.reshape(np.shape(x)), (i / len(DIKE)).reshape(np.shape(x))


def ground(x, y, fine=True):
    """height, and what grows there: dict of weights"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    m, s = creek_dist(x, y)
    dd, _ = dike_dist(x, y)
    r = np.hypot(x, y)
    base = .12 * fbm(x * .12, y * .12, 3, 11)
    levee = .16 * np.exp(-((m - 2.6) / 1.3) ** 2)
    marsh = base + levee
    bank = smooth(1.55, 0, m)
    slump = .16 * vnoise(x * 1.3, y * 1.3, 8) * smooth(1.8, .6, m) * smooth(-1.5, 0, m)
    z = marsh * (1 - bank) + bank * (-1.02 - .5 * smooth(0, -1.5, m)) + slump
    sb = smooth(.55, -.25, s)
    z = np.minimum(z, marsh * (1 - sb) - .62 * sb)
    dk = 3.2 * smooth(9.4, 1.9, dd) if False else 3.2 * np.clip((9.6 - dd) / (9.6 - 2.1), 0, 1)
    k = .35
    dk = np.where(dd < 9.5, dk, -9.)
    inland = 0
    z = np.maximum(z, dk) + 0
    on_dike = smooth(9.9, 9.0, dd)
    sh = shore(x, y); z = z * smooth(-6, 3, sh) - 1.7 * smooth(2.5, -5, sh)
    if fine:
        far = np.clip(r / 14, 1, 12)
        tuft = np.maximum(0, fbm(x * 3.1 / far ** .5, y * 3.1 / far ** .5, 3, 21)) ** 1.0
        am = np.where(on_dike > .5, .05, .21) * (1 - bank) * (1 - sb)
        near = smooth(1.5, 5, r)
        z = z + tuft * am * (.35 + .65 * near) * np.clip(far, 1, 3) ** .4 * (.12 + .88 * smooth(85, 28, r))
    return z, dict(creek=m, side=s, dike=on_dike, bank=np.maximum(np.maximum(bank, sb), smooth(3, -.5, sh)), dd=dd, shore=sh)
