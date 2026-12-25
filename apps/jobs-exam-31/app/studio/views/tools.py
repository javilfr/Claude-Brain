"""tools.py: what the three views share on top of ../../above/make/marsh.py: a cloth that closes on itself (Round), pieces on clear ground, fields that repeat."""
import os, sys, json, math
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE)
sys.path.insert(0, os.environ.get('MARSH', '/tmp/nora/above/make')); sys.path.append(HERE + '/marsh-as-used')
import marsh as MA
from marsh import *            # noqa: thread.py and the marsh with it
from PIL import Image
FONT = lambda w: font('Vollkorn', w)
INK, CREAM, RED = '#2b2333', '#fff8e8', ['#7e1c1c', '#c9302a', '#f06a4e']
smooth = lambda a, b, x: ease(a, b, x)
class Round(Sheet):
    """a cloth w x h that closes on itself: across (px_), down (py_). It has a rim of `rim` points on the closing sides; every stitch is kept once, where its middle lies, and sewn again on the other side."""
    def __init__(s, w, h, across=True, down=False, rim=24, px=3, seed=1, night=False, cloth=None, fine=2):
        s.W, s.H, s.ax, s.dn, s.ox, s.oy, s.turn = w, h, across, down, rim if across else 0, rim if down else 0, True
        super().__init__(w + 2 * s.ox, h + 2 * s.oy, px=px, seed=seed, night=night, cloth=cloth, light=SUN, fine=fine)
    def many(s, *a, **k):
        n = len(s._q); super().many(*a, **k)
        if len(s._q) == n or not s.turn: return
        A = s._q.pop(); X, Y = s.W * s.q, s.H * s.q; ox, oy = s.ox * s.q, s.oy * s.q; mx, my = (A[:, 0] + A[:, 4]) / 2, (A[:, 1] + A[:, 5]) / 2; on = np.ones(len(A), bool)
        if s.ax: on &= (mx >= ox) & (mx < ox + X)
        if s.dn: on &= (my >= oy) & (my < oy + Y)
        A = A[on]; sh = [(i * X, j * Y) for j in ((-1, 0, 1) if s.dn else (0,)) for i in ((-1, 0, 1) if s.ax else (0,))]; B = np.repeat(A, len(sh), 0); d = np.tile(np.float32(sh), (len(A), 1))
        for c in (0, 2, 4): B[:, c] += d[:, 0]; B[:, c + 1] += d[:, 1]
        m = 14 * s.q; o = (B[:, 0] > -m) & (B[:, 0] < s.w * s.q + m) & (B[:, 1] > -m) & (B[:, 1] < s.h * s.q + m); s._q.append(B[o])
    def thing(s, draw, x, y, r, seed=1):
        """a single thing at x, y (points of the tile), reaching r: sewn again beyond the rim, the same stitch for stitch"""
        s.turn = False
        for j in ((-1, 0, 1) if s.dn else (0,)):
            for i in ((-1, 0, 1) if s.ax else (0,)):
                X, Y = x + i * s.W + s.ox, y + j * s.H + s.oy
                if -r < X < s.w + r and -r < Y < s.h + r: s.r = np.random.default_rng(seed); draw(s, X, Y)
        s.turn = True; s.r = np.random.default_rng(seed + 991)
    def tile(s):
        a = s.picture(); p = s.px; return a[int(s.oy * p):int((s.oy + s.H) * p), int(s.ox * p):int((s.ox + s.W) * p)]
    def raw(s): s.flush(); q = s.q; return s.img[int(s.oy * q):int((s.oy + s.H) * q), int(s.ox * q):int((s.ox + s.W) * q)].copy()
def pdrift(x, y, sx, sy, W=None, H=None, k=0):
    """drift that repeats after W across and H down"""
    a = lambda X, Y: drift(X / sx + 3.1 + k * 7.7, Y / sy + 5.3 + k * 3.9)
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    def ax(X, Y):
        if not W: return a(X, Y)
        X = X % W; m = min(W * .4, sx * 2.5); t = ease(W - m, W, X); return (a(X, Y) * (1 - t) + a(X - W, Y) * t - .5) / np.sqrt((1 - t) ** 2 + t ** 2) + .5
    if not H: return ax(x, y)
    y = y % H; m = min(H * .4, sy * 2.5); t = ease(H - m, H, y); return (ax(x, y) * (1 - t) + ax(x, y - H) * t - .5) / np.sqrt((1 - t) ** 2 + t ** 2) + .5
def clear(draw, w, h, px=3, seed=3, night=False, fine=2, cls=None, **k):
    """RGBA: draw(t) sewn on black and on white; what differs is clear"""
    R = []
    for g in (0., 1.):
        t = cls(w, h, px=px, seed=seed, night=night, fine=fine, **k) if cls else Sheet(w, h, px=px, seed=seed, night=night, light=SUN, fine=fine); t.img[:] = g; draw(t); t.flush()
        im = t.raw() if cls else t.img; R.append(cv2.resize(im, (int(w * px), int(h * px)), interpolation=cv2.INTER_AREA))
    a = np.clip(1 - (R[1] - R[0]).mean(2, keepdims=True), 0, 1); c = t._finish(R[0] / np.maximum(a, 1e-3)); return (np.dstack([c, a]) * 255 + .5).clip(0, 255).astype(np.uint8)
def put(a, path): os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray(a).save(path, optimize=True); print(path, a.shape, flush=True)
def N(night): return '-night' if night else ''
def warm(a): return np.clip(a, 0, 1)
