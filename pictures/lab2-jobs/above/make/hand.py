"""The hand for small drawn things: washes with a wandering edge, pen lines with pressure, hatching. On skia."""
import skia, math, os, numpy as np
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
def rgb(h, a=1.): return skia.Color4f(int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255, a)
def mix(a, b, t): A, B = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b)); return '#%02x%02x%02x' % tuple(round(p + (q - p) * t) for p, q in zip(A, B))
class Page:
    def __init__(s, w, h, paper='#f6f1e2', seed=1, clear=False):
        s.w, s.h = w, h; s.S = skia.Surface(w, h); s.c = s.S.getCanvas(); s.r = np.random.default_rng(seed)
        s.c.clear(rgb(paper, 0 if clear else 1))
    def rough(s, P, amp, step=9., close=True):
        P = np.array(P, float); Q = np.vstack([P, P[:1]]) if close else P; out = []
        for a, b in zip(Q[:-1], Q[1:]):
            n = max(1, int(np.hypot(*(b - a)) / step)); t = np.arange(n)[:, None] / n; out.append(a + (b - a) * t)
        out = np.vstack(out + ([] if close else [Q[-1:]])); n = len(out); k = s.r.normal(0, amp, (n, 2)); k = (k + np.roll(k, 1, 0) + np.roll(k, -1, 0)) / 1.7; return out + k
    def path(s, P, close=True):
        p = skia.Path(); p.moveTo(*map(float, P[0])); [p.lineTo(*map(float, q)) for q in P[1:]]
        if close: p.close()
        return p
    def fill(s, P, col, amp=.8, a=1.): s.c.drawPath(s.path(s.rough(P, amp) if amp else P), skia.Paint(Color4f=rgb(col, a), AntiAlias=True))
    def wash(s, P, col, amp=.9, a=1., var=.14, n=None, ang=None, size=None):
        """a flat colour, then broad strokes of its lighter and darker sisters, all inside its edge"""
        E = s.path(s.rough(P, amp)); s.c.save(); s.c.clipPath(E, skia.ClipOp.kIntersect, True); s.c.drawPath(E, skia.Paint(Color4f=rgb(col, a), AntiAlias=True)); P = np.array(P, float); lo, hi = P.min(0), P.max(0); d = hi - lo; size = size or max(5, min(d) * .16)
        n = n or int(min(420, d[0] * d[1] / size ** 2 * .8)); ang = ang if ang is not None else (0 if d[0] > d[1] else 90)
        for _ in range(n):
            p = lo + s.r.random(2) * d; L = size * s.r.uniform(1.5, 5); q = math.radians(ang + s.r.normal(0, 5)); v = np.array([math.cos(q), math.sin(q)]) * L / 2; t = s.r.normal(0, var); s.stroke([p - v, p + v * .1 + s.r.normal(0, size * .06, 2), p + v], size * s.r.uniform(.35, .9), mix(col, '#fff4d8' if t > 0 else '#1c2440', min(.6, abs(t))), a * .55)
        s.c.restore()
    def stroke(s, P, w, col, a=1., taper=.35):
        P = np.array(P, float)
        if len(P) > 2 and len(P) < 30:
            from scipy.interpolate import CubicSpline; t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T) + 1e-6)]; P = CubicSpline(t, P)(np.linspace(0, t[-1], max(8, min(80, int(t[-1] / 5)))))
        elif len(P) == 2: P = P[0] + (P[1] - P[0]) * np.linspace(0, 1, 6)[:, None]
        g = np.gradient(P, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9; m = np.c_[-g[:, 1], g[:, 0]]; t = np.linspace(0, 1, len(P)); k = np.clip(np.minimum(t, 1 - t) / max(taper, 1e-3), 0, 1) ** .6 * (.75 + .25 * np.sin(t * 5 + s.r.uniform(0, 6))) + .12; W = (w / 2 * k)[:, None]
        s.c.drawPath(s.path(np.vstack([P + m * W, (P - m * W)[::-1]])), skia.Paint(Color4f=rgb(col, a), AntiAlias=True))
    def line(s, P, w=2., col='#2b2a33', a=.9, amp=.5, close=False):
        P = [*P, P[0]] if close else P
        for p, q in zip(P[:-1], P[1:]):
            p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); n = s.r.normal(0, amp, 2) * min(1, L / 60); s.stroke([p + s.r.normal(0, amp * .4, 2), (p + q) / 2 + n, q + s.r.normal(0, amp * .4, 2)], w * s.r.uniform(.8, 1.15), col, a, .12)
    def hatch(s, P, ang, gap, w, col, a=.6, over=.3):
        P = np.array(P, float); q = math.radians(ang); d = np.array([math.cos(q), math.sin(q)]); m = np.array([-d[1], d[0]]); u, v = P @ d, P @ m; s.c.save(); s.c.clipPath(s.path(P), skia.ClipOp.kIntersect, True); y = v.min()
        while y < v.max():
            x = u.min() - s.r.uniform(0, 20)
            while x < u.max(): L = s.r.uniform(.25, .8) * max(30, (u.max() - u.min())); s.stroke([d * x + m * y, d * (x + L / 2) + m * (y + s.r.normal(0, gap * .15)), d * (x + L) + m * (y + s.r.normal(0, gap * .2))], w * s.r.uniform(.6, 1.2), col, a * s.r.uniform(.6, 1)); x += L * s.r.uniform(1.02, 1.3)
            y += gap * s.r.uniform(.75, 1.3)
        s.c.restore()
    def text(s, t, x, y, size, col, font='Caveatwght.ttf', turn=0, a=1.):
        f = skia.Font(skia.Typeface.MakeFromFile(f'{FONT}/{font}'), size); f.setSubpixel(True); s.c.save(); s.c.translate(x, y); s.c.rotate(turn); s.c.drawString(t, 0, 0, f, skia.Paint(Color4f=rgb(col, a), AntiAlias=True)); s.c.restore(); return f.measureText(t)
    def grain(s, k=.03):
        A = s.S.toarray(colorType=skia.kRGBA_8888_ColorType).astype('f'); from scipy.ndimage import gaussian_filter as g; n = s.r.standard_normal((s.h, s.w)).astype('f'); n = g(n, .9) * 1.4 + g(n, 3) * 3; A[..., :3] *= (1 + k * n)[..., None]; return np.clip(A, 0, 255).astype('u1')
    def save(s, path, k=.03): from PIL import Image; Image.fromarray(s.grain(k)).save(path)
