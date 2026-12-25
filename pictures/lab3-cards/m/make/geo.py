"""Where everything stands: a table in centimetres (x to the right, y away from you, z up) and the eye of the one who sits at it."""
import math, numpy as np
class Eye:
    def __init__(s, at=(0, -18.5, 48), down=47, f=760, mid=(195, 422)):
        s.at, s.f, s.mid = np.float64(at), f, mid; a = math.radians(down); s.c, s.s = math.cos(a), math.sin(a)
    def p(s, pts):
        """points in cm, (n, 2) or (n, 3) -> points of the screen"""
        q = np.atleast_2d(np.asarray(pts, np.float64))
        if q.shape[1] == 2: q = np.c_[q, np.zeros(len(q))]
        q = q - s.at; d = q[:, 1] * s.c - q[:, 2] * s.s; u = q[:, 1] * s.s + q[:, 2] * s.c; d = np.maximum(d, 2)
        return np.stack([s.mid[0] + s.f * q[:, 0] / d, s.mid[1] - s.f * u / d], 1).astype(np.float32)
    def g(s, x, y, z=0):
        """a point of the screen -> the spot on the cloth (or on a level z above it)"""
        u, v = (x - s.mid[0]) / s.f, (s.mid[1] - y) / s.f; dy, dz = s.c + v * s.s, -s.s + v * s.c
        t = (z - s.at[2]) / dz; return np.float64([s.at[0] + t * u, s.at[1] + t * dy])
    def scale(s, x, y):
        a = s.g(x, y); return float(np.hypot(*(s.p([a + [1, 0]]) - s.p([a]))[0]))
def turned(pts, at, deg):
    a = math.radians(deg); c, q = math.cos(a), math.sin(a); p = np.asarray(pts, float); return np.stack([at[0] + p[:, 0] * c - p[:, 1] * q, at[1] + p[:, 0] * q + p[:, 1] * c], 1)
def rect(at, w, h, deg=0):
    """upper left, upper right, lower right, lower left as you see it"""
    return turned([(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2)], at, deg)
def ring(at, r, n=64, a0=0, a1=360):
    t = np.radians(np.linspace(a0, a1, n)); return np.stack([at[0] + r * np.cos(t), at[1] + r * np.sin(t)], 1)
