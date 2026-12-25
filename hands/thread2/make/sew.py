"""sew.py: a library of stitches. Everything is measured in design pixels (a phone is 1170 wide); Cloth.ss makes it finer.
Colours are '#hex' or three floats 0..1. A colour, a direction or a length may be a function of arrays (x, y)."""
import ctypes, math, os, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(HERE + '/needle.so'): os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC -o {HERE}/needle.so {HERE}/needle.c -lm')
_c = ctypes.CDLL(HERE + '/needle.so'); F = ctypes.POINTER(ctypes.c_float)

# ---------- small tools
def rgb(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) if isinstance(c, str) else np.asarray(c, np.float32)
def mix(a, b, t):
    t = np.asarray(t, np.float32); t = t[..., None] if t.ndim else t; return rgb(a) * (1 - t) + rgb(b) * t
def lit(c, k):
    k = np.asarray(k, np.float32); k = k[..., None] if k.ndim else k; return rgb(c) * k
def ease(a, b, x): t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ramp(stops, t):
    """stops [(t, colour)...] -> colours at t"""
    ts = [s[0] for s in stops]; cs = np.array([rgb(s[1]) for s in stops]); return np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1).astype(np.float32)
_tab = np.random.default_rng(5).random((256, 256)).astype(np.float32)
def noise(x, y, oct=1):
    """smooth value noise 0..1"""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); s = 0; a = 1; n = 0
    for o in range(oct):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
        v = lambda p, q: _tab[p & 255, q & 255]
        s = s + a * ((v(i, j) * (1 - f) + v(i + 1, j) * f) * (1 - g) + (v(i, j + 1) * (1 - f) + v(i + 1, j + 1) * f) * g); n += a; a *= .5; x, y = x * 2.03 + 17.1, y * 2.03 + 5.3
    return s / n
def curve(p, closed=False, n=12):
    """a smooth line through points"""
    p = np.asarray(p, np.float32); m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = [p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2)]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1:])
    return np.vstack(out)
def along(p, n):
    """n points evenly on a line"""
    p = np.asarray(p, np.float32); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)
def length(p): return float(np.hypot(*np.diff(np.asarray(p), axis=0).T).sum())
def ribbon(p, widths):
    """a line with a width at each part -> its two edges"""
    p = np.asarray(p, np.float32); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths)[:, None] / 2; q = np.stack([-d[:, 1], d[:, 0]], 1) * w; return p + q, p - q

class Area:
    """a shape: from closed lines (points), or from an array with its place. inside(x, y), edge(x, y) = distance to the rim, away(x, y) = angle toward the nearest rim"""
    def __init__(s, *lines, holes=(), arr=None, at=(0, 0), k=2.0):
        s.k = k
        if arr is None:
            a = np.vstack(lines); s.x, s.y = np.floor(a.min(0)) - 3; w, h = np.ceil((a.max(0) - [s.x, s.y] + 4) * k).astype(int); m = np.zeros((h, w), np.uint8)
            for l in lines: cv2.fillPoly(m, [np.round((np.asarray(l) - [s.x, s.y]) * k * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            for l in holes: cv2.fillPoly(m, [np.round((np.asarray(l) - [s.x, s.y]) * k * 16).astype(np.int32)], 0, cv2.LINE_AA, 4)
        else: m = (np.asarray(arr) * 255).astype(np.uint8) if np.asarray(arr).dtype == bool else arr; s.x, s.y = at
        s.m = m; s.w, s.h = m.shape[1] / k, m.shape[0] / k; s._d = None
    def _at(s, A, x, y): return A[np.clip(((np.asarray(y) - s.y) * s.k).astype(int), 0, A.shape[0] - 1), np.clip(((np.asarray(x) - s.x) * s.k).astype(int), 0, A.shape[1] - 1)]
    def inside(s, x, y):
        x, y = np.asarray(x), np.asarray(y); return (x >= s.x) & (y >= s.y) & (x < s.x + s.w) & (y < s.y + s.h) & (s._at(s.m, x, y) > 127)
    def _dist(s):
        if s._d is None:
            s._d = cv2.distanceTransform(cv2.copyMakeBorder(s.m, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0) // 128, cv2.DIST_L2, 5)[1:-1, 1:-1] / s.k; b = cv2.GaussianBlur(s._d, (0, 0), 2.5 * s.k); gy, gx = np.gradient(b); s._a = np.arctan2(-gy, -gx)
        return s._d
    def edge(s, x, y): return s._at(s._dist(), x, y)
    def away(s, x, y): s._dist(); return s._at(s._a, x, y)

class Cloth:
    def __init__(s, W, H, ss=2, light=(.52, -.58, .63), ground='#cfc3a8', seed=3):
        s.W, s.H, s.ss = W, H, ss; s.img = np.ones((H * ss, W * ss, 3), np.float32) * rgb(ground); L = np.array(light, np.float32); s.L = L / np.linalg.norm(L); s.r = np.random.default_rng(seed); s.q = []; s.count = 0
    # ----- laying
    def many(s, x0, y0, cx, cy, x1, y1, w, col, sheen=.5, arch=.5, twist=0, shadow=.55, alpha=1):
        n = len(x0); 
        if not n: return
        a = np.empty((n, 16), np.float32); mid = (np.asarray(cx), np.asarray(cy)); sheen, arch, shadow, alpha = [v(*mid) if callable(v) else v for v in (sheen, arch, shadow, alpha)]
        for i, v in enumerate((x0, y0, cx, cy, x1, y1, w)): a[:, i] = np.asarray(v) * s.ss
        a[:, 7:10] = rgb(col); a[:, 10] = sheen; a[:, 11] = arch; a[:, 12] = twist; a[:, 13] = shadow; a[:, 14] = alpha; a[:, 15] = s.r.integers(0, 60000, n); s.q.append(a); s.count += n
    def one(s, x0, y0, x1, y1, w, col, bow=0, **k):
        """one straight or bowed stitch"""
        s.many([x0], [y0], [(x0 + x1) / 2 - (y1 - y0) * bow], [(y0 + y1) / 2 + (x1 - x0) * bow], [x1], [y1], w, col, **k)
    def flush(s):
        if s.q:
            a = np.vstack(s.q); s.q = []; _c.lay(s.img.ctypes.data_as(F), s.W * s.ss, s.H * s.ss, a.ctypes.data_as(F), len(a), s.L.ctypes.data_as(F))
    def _win(s, A, pad=0):
        x0, y0 = int(max(0, (A.x - pad) * s.ss)), int(max(0, (A.y - pad) * s.ss)); x1, y1 = int(min(s.W * s.ss, (A.x + A.w + pad) * s.ss)), int(min(s.H * s.ss, (A.y + A.h + pad) * s.ss)); return x0, y0, x1, y1
    def _cover(s, A, pad=0, dx=0, dy=0):
        x0, y0, x1, y1 = s._win(A, pad)
        if x1 <= x0 or y1 <= y0: return None
        k = A.k / s.ss; M = np.float32([[k, 0, (x0 / s.ss - A.x - dx) * A.k], [0, k, (y0 / s.ss - A.y - dy) * A.k]]); return (x0, y0, x1, y1), cv2.warpAffine(A.m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32) / 255
    def ground(s, A, col, k=.72):
        """the painted ground under stitches, so that no cloth shows between them"""
        s.flush(); g = s._cover(A)
        if g is None: return
        (x0, y0, x1, y1), m = g
        if callable(col): yy, xx = np.mgrid[y0:y1:4, x0:x1:4] / s.ss; c = cv2.resize(np.ascontiguousarray(np.broadcast_to(col(xx.ravel(), yy.ravel()), (xx.size, 3)).reshape(*xx.shape, 3).astype(np.float32)), (x1 - x0, y1 - y0))
        else: c = rgb(col)
        p = s.img[y0:y1, x0:x1]; p += (c * k - p) * m[..., None]
    def shade(s, A, dx=-4, dy=6, blur=6, k=.45, tint=(.45, .5, .7)):
        """the shadow a raised piece of work throws on the cloth"""
        s.flush(); g = s._cover(A, blur * 2 + abs(dx) + abs(dy), dx, dy)
        if g is None: return
        (x0, y0, x1, y1), m = g; m = cv2.GaussianBlur(m, (0, 0), blur * s.ss / 2)[..., None] * k; s.img[y0:y1, x0:x1] *= 1 - m * (1 - rgb(tint) * .5)
    # ----- stitches that fill
    def fur(s, A, turn, L, w, col, cover=2.1, order=None, jit=.05, wob=.12, base=.72, **k):
        """long and short stitch: a shape filled with stitches that follow turn(x, y) (angle), first laid first by order(x, y)"""
        if base: s.ground(A, col, base)
        g = max(1.2, math.sqrt(w * L / cover)); nx, ny = int(A.w / g) + 2, int(A.h / g) + 2; x, y = np.meshgrid(np.arange(nx), np.arange(ny)); x = A.x + (x.ravel() + s.r.random(nx * ny)) * g; y = A.y + (y.ravel() + s.r.random(nx * ny)) * g
        o = A.inside(x, y); x, y = x[o], y[o]
        if not len(x): return
        T = (lambda a, b: np.broadcast_to(turn(a, b), a.shape)) if callable(turn) else (lambda a, b: np.full(a.shape, turn, np.float32)); n = len(x); j = s.r.normal(0, wob, n); a = T(x, y) + j; h = L * s.r.uniform(.32, .62, n)
        def walk(sg):
            px, py = x.copy(), y.copy(); live = np.ones(n, bool)
            for i in range(7):
                b = a if i < 3 else b2; qx, qy = px + sg * np.cos(b) * h / 7, py + sg * np.sin(b) * h / 7; live &= A.inside(qx, qy); px, py = np.where(live, qx, px), np.where(live, qy, py)
                if i == 2: b2 = T(px, py) + j; b2 = a + (b2 - a + np.pi / 2) % np.pi - np.pi / 2
            return px, py
        x0, y0 = walk(-1); x1, y1 = walk(1); c = rgb(col(x, y)) if callable(col) else np.broadcast_to(rgb(col), (n, 3)); c = c * (1 + s.r.normal(0, jit, n))[:, None]
        v = (order(x, y) if order else y) + s.r.normal(0, L * .35, n); i = np.argsort(v, kind='stable'); W = np.broadcast_to(w, (n,)) * s.r.uniform(.85, 1.15, n)
        s.many(x0[i], y0[i], (2 * x - (x0 + x1) / 2)[i], (2 * y - (y0 + y1) / 2)[i], x1[i], y1[i], W[i], c[i], **k)
    def rows(s, A, ang, L, w, col, warp=None, gap=.84, jit=.035, base=.75, lap=1.1, down=True, **k):
        """laid work: parallel rows one below the other, each of stitches that meet end over end; warp(u, v) bends the rows"""
        if base: s.ground(A, col, base)
        ca, sa = math.cos(ang), math.sin(ang); cx, cy = A.x + A.w / 2, A.y + A.h / 2; U, V = (abs(A.w * ca) + abs(A.h * sa)) / 2 + L, (abs(A.w * sa) + abs(A.h * ca)) / 2 + w * 3; nv = int(2 * V / (w * gap)) + 1; nu = int(2 * U / (L * .62)) + 3
        ln = L * s.r.uniform(.42, .82, (nv, nu)); u1 = np.cumsum(ln, 1) - U - L * s.r.random((nv, 1)); u0 = u1 - ln - w * lap; v = np.broadcast_to((np.arange(nv) * w * gap - V)[:, None], u0.shape); order = np.tile(s.r.permutation(nu), (nv, 1)) if False else None
        u0, u1, v = u0.ravel(), u1.ravel(), v.ravel(); um = (u0 + u1) / 2; W = (lambda a, b: b + warp(a, b)) if warp else (lambda a, b: b)
        P = lambda u: (cx + u * ca - W(u, v) * sa, cy + u * sa + W(u, v) * ca); t = np.linspace(0, 1, 9); on = np.stack([A.inside(*P(u0 + (u1 - u0) * q)) for q in t]); keep = on.sum(0) >= 1; first = np.argmax(on, 0) / 8; last = 1 - np.argmax(on[::-1], 0) / 8; keep &= last > first
        a, b = u0 + (u1 - u0) * first, u0 + (u1 - u0) * last; u0, u1, v = a[keep], b[keep], v[keep]; um = (u0 + u1) / 2; x0, y0 = P(u0); x1, y1 = P(u1); x, y = P(um); n = len(u0)
        if not n: return
        c = rgb(col(x, y)) if callable(col) else np.broadcast_to(rgb(col), (n, 3)); c = c * (1 + s.r.normal(0, jit, n))[:, None]
        s.many(x0, y0, 2 * x - (x0 + x1) / 2, 2 * y - (y0 + y1) / 2, x1, y1, w * s.r.uniform(.92, 1.1, n), c, **k)
    def satin(s, A, B, w, col, gap=.8, slant=0, split=0, jit=.04, **k):
        """satin stitch from one edge to the other: leaves, limbs, letters, planks. slant shifts the far end; split > 0 breaks stitches longer than that"""
        n = max(2, int(max(length(A), length(B)) / (w * gap))); a, b = along(A, n), along(B, n)
        if slant: b = np.roll(b, int(slant), 0); b[:int(slant)] = b[int(slant)] if slant > 0 else b[:int(slant)]
        t = np.linspace(0, 1, n); c = np.array([rgb(col(q)) for q in t]) if callable(col) else np.broadcast_to(rgb(col), (n, 3)); c = c * (1 + s.r.normal(0, jit, n))[:, None]
        if split:
            m = np.clip(s.r.normal(.5, .16, n), .2, .8)[:, None]; p = a * (1 - m) + b * m; q = a * (1 - m - .06) + b * (m + .06 - .06); A2 = np.empty((2 * n, 2), np.float32); B2 = A2.copy(); A2[::2], B2[::2] = a, p; A2[1::2], B2[1::2] = q, b; a, b = A2, B2; c = np.repeat(c, 2, 0)
        s.many(a[:, 0], a[:, 1], *((a + b) / 2).T, b[:, 0], b[:, 1], w, c, **k)
    # ----- stitches that draw a line
    def stem(s, p, w, col, L=None, turn=.30, **k):
        """stem stitch: short slanting stitches, each beginning beside the last: a rope along a line"""
        L = L or w * 4.2; n = max(1, int(length(p) / (L * .5))); q = along(p, n + 1); d = np.gradient(q, axis=0) if n > 1 else np.diff(q, axis=0).repeat(2, 0); d /= np.hypot(*d.T)[:, None] + 1e-6; o = np.stack([-d[:, 1], d[:, 0]], 1) * w * turn
        i = np.arange(n); j = np.minimum(i + 2, n); a, b = q[i] + o[i], q[j] - o[j]; m = q[np.minimum(i + 1, n)] if n > 1 else (a + b) / 2; t = i / max(1, n); c = np.array([rgb(col(v)) for v in t]) if callable(col) else col; s.many(a[:, 0], a[:, 1], m[:, 0], m[:, 1], b[:, 0], b[:, 1], w, c, **{'twist': .5, 'arch': .35, **k})
    def split(s, p, w, col, L=None, **k):
        """split stitch: a fine smooth line"""
        L = L or w * 5; n = max(1, int(round(length(p) / L))); q = along(p, 2 * n + 1); a, m, b = q[:-1:2], q[1::2], q[2::2]; c = np.array([rgb(col(v)) for v in np.linspace(0, 1, n)]) if callable(col) else col; s.many(a[:, 0], a[:, 1], *(2 * m - (a + b) / 2).T, b[:, 0], b[:, 1], w, c, **{'arch': .25, **k})
    def couch(s, p, w, col, tie=None, every=5, **k):
        """couching: a thick cord laid along a line and tied down by small stitches"""
        s.split(p, w, col, w * every * .9, **{'twist': 1, 'sheen': .9, 'arch': .12, **k}); n = max(2, int(length(p) / (w * every))); q = along(p, n); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6
        if tie is not None: o = np.stack([-d[:, 1] + .35 * d[:, 0], d[:, 0] + .35 * d[:, 1]], 1) * w * .56; s.many(*(q - o).T, *q.T, *(q + o).T, w * .34, tie, sheen=.4, shadow=.4)
    def knots(s, x, y, r, col, **k):
        """French knots: a thread wound round the needle, one small coil each"""
        x, y = np.atleast_1d(x).astype(np.float32), np.atleast_1d(y).astype(np.float32); n = len(x); r = np.broadcast_to(r, (n,)); c = np.broadcast_to(rgb(col), (n, 3)); a = s.r.uniform(0, 6.28, n); arrs = []
        for q, g in ((0, 1.), (2.1, .98), (4.2, 1.04), (1.0, .9)):
            b = a + q; e = b + 2.2; f = .62 if q != 1.0 else .25; s_ = [x + np.cos(b) * r * f, y + np.sin(b) * r * f, x + np.cos((b + e) / 2) * r * f * 1.7, y + np.sin((b + e) / 2) * r * f * 1.7, x + np.cos(e) * r * f, y + np.sin(e) * r * f]; arrs.append((s_, g))
        s.flush(); X = [np.stack([p[0][i] for p in arrs], 1).ravel() for i in range(6)]; s.many(*X, np.repeat(r * .8, 4), np.stack([c * p[1] for p in arrs], 1).reshape(-1, 3), **{'sheen': .35, 'arch': .5, **k})
    def leaf(s, x, y, a, L, B, w, col, col2=None, gap=.85, **k):
        """fishbone stitch: a leaf or a feather, stitches from the edge down to the middle vein"""
        ca, sa = math.cos(a), math.sin(a); n = max(3, int(L / (w * gap))); t = np.linspace(.05, .97, n); h = B * np.sin(np.pi * t ** .8) ** .8 / 2; sp = .22 * L
        for sg, c in ((-1, col), (1, col2 if col2 is not None else col)):
            u0, u1 = t * L - sp * .4, t * L + sp * .35 * np.sin(np.pi * t); v0, v1 = np.zeros(n) + sg * -.25 * w, sg * h
            s.many(x + u0 * ca - v0 * sa, y + u0 * sa + v0 * ca, x + (u0 * .45 + u1 * .55) * ca - (v1 * .6) * sa, y + (u0 * .45 + u1 * .55) * sa + v1 * .6 * ca, x + u1 * ca - v1 * sa, y + u1 * sa + v1 * ca, w, rgb(c) * (1 + s.r.normal(0, .04, n))[:, None], **k)
    # ----- letters
    def word(s, text, font, size, x, y, w, col, col2=None, pad=0, slant=.12, var=None, track=0, middle=False, shadow=0, **k):
        """satin letters out of any font: the stitches lie across each stroke and turn with it. x, y = left end of the base line; gives the width"""
        from PIL import Image, ImageDraw, ImageFont
        z = 4 if size < 120 else 2; f = ImageFont.truetype(font, int(size * z))
        if var:
            try: f.set_variation_by_axes(var)
            except Exception: pass
        xs = [0]; 
        for i, c in enumerate(text): xs.append(xs[-1] + (f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2]) if i + 1 < len(text) else f.getlength(c)) + track * z)
        if middle: x = x - xs[-1] / z / 2
        letters = []
        for c, u in zip(text, xs):
            if c == ' ': continue
            W, H = int(f.getlength(c) + size * z * .5), int(size * z * 1.7); im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((size * z * .2, size * z * 1.2), c, font=f, fill=255, anchor='ls'); m = np.array(im)
            letters.append((m, x + (u - size * z * .2) / z, y - size * 1.2))
        for m, ax, ay in letters:
            A = Area(arr=m, at=(ax, ay), k=z)
            if shadow: s.shade(A, -shadow * .7, shadow, shadow * 1.2, .5)
        for m, ax, ay in letters:
            A = Area(arr=m, at=(ax, ay), k=z); C = (lambda px, py: mix(col, col2 if col2 is not None else col, np.clip((py - (y - size * .72)) / (size * .74), 0, 1))); s.ground(A, C, .8)
            sk = thin(m > 127); d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5); ys, xs_ = np.nonzero(sk); pts = np.stack([xs_, ys], 1).astype(np.float32)
            if len(pts) < 3: continue
            R = max(4, np.median(d[ys, xs_]) * 1.5); D = ((pts[:, None] - pts[None]) ** 2).sum(-1) if len(pts) < 6000 else None; g = np.exp(-D / (2 * (R * .75) ** 2)); g /= g.sum(1, keepdims=True); mu = g @ pts; xx = g @ (pts[:, 0] ** 2) - mu[:, 0] ** 2; yy = g @ (pts[:, 1] ** 2) - mu[:, 1] ** 2; xy = g @ (pts[:, 0] * pts[:, 1]) - mu[:, 0] * mu[:, 1]; th = .5 * np.arctan2(2 * xy, xx - yy)
            # walk the skeleton from an end so that each stitch lies on the one before
            left = np.ones(len(pts), bool); deg = (D < 2.6).sum(1); seq = []; cur = int(np.argmin(deg * 1000 + pts[:, 1])); step = (w * .74 * z) ** 2
            while True:
                seq.append(cur); left &= D[cur] >= step * .98
                if not left.any(): break
                e = np.where(left, D[cur], 1e12); cur = int(np.argmin(e))
            q = np.array(seq); a = th[q] + np.pi / 2 + slant; dirx, diry = np.cos(a), np.sin(a); sg = np.where(dirx < 0, -1, 1); dirx, diry = dirx * sg, diry * sg; lim = d[ys, xs_][q] * 1.5 + 1.5; px, py = pts[q].T; ends = []
            for sgn in (-1, 1):
                live = np.ones(len(q), bool); r = np.zeros(len(q)); 
                for _ in range(int(lim.max() / .5) + 1):
                    r2 = r + .5; ix, iy = (px + sgn * dirx * r2).astype(int), (py + sgn * diry * r2).astype(int); live &= (r2 <= lim) & (m[np.clip(iy, 0, m.shape[0] - 1), np.clip(ix, 0, m.shape[1] - 1)] > 127); r = np.where(live, r2, r)
                ends.append(r + .4 * w * 0)
            X0, Y0, X1, Y1 = ax + (px - dirx * ends[0]) / z, ay + (py - diry * ends[0]) / z, ax + (px + dirx * ends[1]) / z, ay + (py + diry * ends[1]) / z; c = C(None, (Y0 + Y1) / 2) * (1 + s.r.normal(0, .03, len(q)))[:, None]
            # a layer beneath fills corners the turning stitches leave open
            s.fur(A, lambda u, v: A.away(u, v), max(w * 4, float(np.median(ends[0])) / z * 1.6), w, C, cover=1.8, base=0, sheen=.3, shadow=.3); s.many(X0, Y0, (X0 + X1) / 2, (Y0 + Y1) / 2, X1, Y1, w, c, **{'sheen': .8, 'arch': .8, **k})
        return xs[-1] / z
    def finish(s, gain=1.0, sat=1.0):
        """the picture, 8 bit, at design size"""
        s.flush(); a = cv2.resize(s.img, (s.W, s.H), interpolation=cv2.INTER_AREA) if s.ss > 1 else s.img; a = a * gain; g = a.mean(2, keepdims=True); a = np.maximum(0, g + (a - g) * sat); a = np.where(a > .86, .86 + .14 * np.tanh((a - .86) / .14), a); return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[:, :, ::-1]

def thin(m):
    """the middle line of a shape (Zhang and Suen)"""
    p = np.pad(m.astype(np.uint8), 1)
    while True:
        n = 0
        for k in (0, 1):
            a = [np.roll(p, sh, (0, 1)) for sh in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; B = sum(a); T = sum(((a[i] == 0) & (a[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8)); P2, P4, P6, P8 = a[0], a[2], a[4], a[6]
            z = (p == 1) & (B >= 2) & (B <= 6) & (T == 1) & ((P2 * P4 * P6 == 0) if k == 0 else (P2 * P4 * P8 == 0)) & ((P4 * P6 * P8 == 0) if k == 0 else (P2 * P6 * P8 == 0)); n += int(z.sum()); p[z] = 0
        if not n: return p[1:-1, 1:-1] > 0
