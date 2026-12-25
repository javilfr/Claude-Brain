import ctypes, hashlib, math, os, platform, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import rgb, mix, curve, panorama, sun, font, cutout, outline, CACHE
cv2.setNumThreads(1)
PI = math.pi

NEEDLE = r'''
#include <math.h>
#define N 16
/* a stitch: x0 y0 cx cy x1 y1 (a quadratic curve), width, r g b, sheen, arch, twist (1 cord, 0 round, -1 flat floss), shadow, alpha, seed */
static inline float hashf(int a, int b) { unsigned h = (unsigned)a * 374761393u + (unsigned)b * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffff) / 65535.0f; }
void lay(float *img, int W, int row0, int row1, const float *st, int n, const float *L) {
  float Hx = L[0], Hy = L[1], Hz = L[2] + 1, hl = sqrtf(Hx * Hx + Hy * Hy + Hz * Hz); Hx /= hl; Hy /= hl; Hz /= hl;
  for (int k = 0; k < n; k++) {
    const float *s = st + k * N; float w = s[6], hw = w * 0.5f, sh = s[13], reach = hw + (sh > 0 ? w * 0.75f : 0) + 1.0f, px[17], py[17], len[17];
    float bend = fabsf((s[0] + s[4]) * 0.5f - s[2]) + fabsf((s[1] + s[5]) * 0.5f - s[3]); int m = bend < 0.3f ? 1 : bend < 3 ? 4 : bend < 12 ? 8 : 16;
    float x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; len[0] = 0;
    for (int i = 0; i <= m; i++) {
      float t = (float)i / m, a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t; px[i] = a * s[0] + b * s[2] + c * s[4]; py[i] = a * s[1] + b * s[3] + c * s[5];
      if (i) len[i] = len[i - 1] + hypotf(px[i] - px[i - 1], py[i] - py[i - 1]);
      if (px[i] < x0) x0 = px[i]; if (px[i] > x1) x1 = px[i]; if (py[i] < y0) y0 = py[i]; if (py[i] > y1) y1 = py[i];
    }
    float all = len[m]; if (all < 0.01f) all = 0.01f;
    if (!(x1 + reach > 0 && x0 - reach < W && y1 + reach > row0 && y0 - reach < row1)) continue;
    int ax = (int)floorf(x0 - reach), bx = (int)ceilf(x1 + reach), ay = (int)floorf(y0 - reach), by = (int)ceilf(y1 + reach);
    if (ax < 0) ax = 0; if (ay < row0) ay = row0; if (bx > W - 1) bx = W - 1; if (by > row1 - 1) by = row1 - 1;
    float ox = -L[0] * w * 0.30f, oy = -L[1] * w * 0.30f; int seed = (int)s[15];
    for (int y = ay; y <= by; y++) {
      int from = ax, to = bx;
      if (m == 1) { float dy = s[5] - s[1], dx = s[4] - s[0];
        if (fabsf(dy) > 0.5f * fabsf(dx) && fabsf(dy) > 1) { float xm = s[0] + dx * (y - s[1]) / dy, r = (reach + 1) * sqrtf(1 + dx * dx / (dy * dy)) + 1; if (xm - r > from) from = (int)(xm - r); if (xm + r < to) to = (int)(xm + r); } }
      for (int x = from; x <= to; x++) {
        float best = 1e9, bu = 0, bs = 0, tx = 1, ty = 0, d2s = 1e9;
        for (int i = 0; i < m; i++) {
          float dx = px[i + 1] - px[i], dy = py[i + 1] - py[i], l2 = dx * dx + dy * dy + 1e-6f, t = ((x - px[i]) * dx + (y - py[i]) * dy) / l2; t = t < 0 ? 0 : t > 1 ? 1 : t;
          float ex = x - px[i] - t * dx, ey = y - py[i] - t * dy, d = ex * ex + ey * ey;
          if (d < best) { best = d; float l = sqrtf(l2); tx = dx / l; ty = dy / l; bu = (len[i] + t * l) / all; bs = -ex * ty + ey * tx; }
          if (sh > 0) { float qx = x - ox, qy = y - oy, t2 = ((qx - px[i]) * dx + (qy - py[i]) * dy) / l2; t2 = t2 < 0 ? 0 : t2 > 1 ? 1 : t2; ex = qx - px[i] - t2 * dx; ey = qy - py[i] - t2 * dy; d = ex * ex + ey * ey; if (d < d2s) d2s = d; }
        }
        float d = sqrtf(best), e = bu < 0.5f ? bu : 1 - bu; if (e < 0) e = 0; e = e * all / (w * 1.2f); if (e > 1) e = 1;
        int flat = s[12] < 0; float fl_ = flat ? 0.30f : 0, hh = hw * (0.55f + fl_ + (0.45f - fl_) * sqrtf(e)); float *p = img + ((long)y * W + x) * 3;
        if (sh > 0) { float q = (sqrtf(d2s) - hh) / (w * 0.62f); if (q < 0) q = 0;
          if (q < 1) { float f = 1 - sh * s[14] * (flat ? e : 0.25f + 0.75f * e) * (1 - q) * (1 - q); p[0] *= f; p[1] *= f; p[2] *= f * 0.5f + 0.5f * sqrtf(f); } }
        float cov = hh - d + 0.5f; if (cov <= 0) continue; if (cov > 1) cov = 1; if (w < 1) cov *= w;
        float c = bs / (hh + 0.2f); if (c > 1) c = 1; if (c < -1) c = -1;
        float tz = s[11] * (1 - 2 * bu), tl = 1 / sqrtf(1 + tz * tz), T0 = tx * tl, T1 = ty * tl, T2 = tz * tl, up = sqrtf(1 - c * c * 0.96f), nx = -ty * c, ny = tx * c;
        float diff = nx * L[0] + ny * L[1] + up * L[2]; if (diff < 0) diff = 0;
        float th = T0 * Hx + T1 * Hy + T2 * Hz, sp = 1 - th * th; if (sp < 0) sp = 0; float s2 = sp * sp; s2 *= s2; s2 *= s2; s2 *= s2;
        float nh = nx * Hx + ny * Hy + up * Hz; if (nh < 0) nh = 0; nh = nh * nh; nh *= nh;
        float fib = (c + 1) * 3.4f; int fi = (int)fib; float ff = fib - fi, fl = hashf(seed, fi) * (1 - ff) + hashf(seed, fi + 1) * ff, body = 0.60f + 0.52f * diff + (fl - 0.5f) * 0.13f;
        if (s[12] > 0) { float ph = bu * all / (w * 1.05f) + c * 0.42f; ph -= floorf(ph); float g = fabsf(ph - 0.5f) * 2; body *= 1 - s[12] * 0.42f * g * g * g; }
        if (flat) body += -s[12] * (0.93f - body);
        float gl = s[10] * s2 * nh * (0.55f + 0.7f * fl);
        for (int i = 0; i < 3; i++) { float v = s[7 + i] * body + gl * (0.24f + 0.42f * s[7 + i]); p[i] += (v - p[i]) * cov * s[14]; }
      }
    }
  }
}
/* from each point both ways along the field until the length is reached, the shape ends, the colour changes or the way turns too far */
void trace(const unsigned char *mask, const float *ang, const float *img, int H, int W, const float *P, const float *len, int n, float thr, float step, float *out) {
  for (int i = 0; i < n; i++) {
    float x = P[2 * i], y = P[2 * i + 1]; long q0 = (long)(int)y * W + (int)x; float a0 = ang[q0];
    for (int s = 0; s < 2; s++) {
      float X = x, Y = y, dx = cosf(a0), dy = sinf(a0), l = 0, turn = 0; if (s) { dx = -dx; dy = -dy; }
      while (l < len[i] * 0.5f) {
        float nx = X + dx * step, ny = Y + dy * step; int jx = (int)floorf(nx), jy = (int)floorf(ny); if (jx < 0 || jy < 0 || jx >= W || jy >= H) break; long q = (long)jy * W + jx; if (mask[q] < 128) break;
        if (img && l > step * 1.5f && fabsf(img[3 * q] - img[3 * q0]) + fabsf(img[3 * q + 1] - img[3 * q0 + 1]) + fabsf(img[3 * q + 2] - img[3 * q0 + 2]) > thr) break;
        float ex = cosf(ang[q]), ey = sinf(ang[q]); if (ex * dx + ey * dy < 0) { ex = -ex; ey = -ey; } turn += 1 - (ex * dx + ey * dy); if (turn > 0.14f) break; dx = ex; dy = ey; X = nx; Y = ny; l += step;
      }
      out[4 * i + 2 * s] = X; out[4 * i + 2 * s + 1] = Y;
    }
  }
}
'''


def _build():
    so = os.path.join(CACHE, 'thread-' + hashlib.md5((NEEDLE + platform.node() + platform.machine()).encode()).hexdigest()[:12] + '.so')
    if not os.path.exists(so):
        os.makedirs(CACHE, exist_ok=True); c, tmp = so + f'.{os.getpid()}.c', so + f'.{os.getpid()}'
        open(c, 'w').write(NEEDLE)
        for go in (['gcc'], ['cc'], ['clang'], [sys.executable, '-m', 'ziglang', 'cc']):
            if 'ziglang' in go: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ziglang'])
            try:
                if subprocess.run(go + ['-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', tmp, c, '-lm'], capture_output=True).returncode == 0: break
            except OSError: pass
        os.replace(tmp, so); os.remove(c)
    return ctypes.CDLL(so)


_c = _build(); _F = ctypes.POINTER(ctypes.c_float); _p = lambda a: a.ctypes.data_as(_F)


# ---------------------------------------------------------------- small tools
def lit(c, k):
    """a colour darker (k < 1) or lighter"""
    k = np.asarray(k, np.float32); return rgb(c) * (k[..., None] if k.ndim else k)
def ease(a, b, x): t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ramp(colours, t):
    """colours, or (place, colour) pairs, at t (0..1, number or array)"""
    st = [(i / max(1, len(colours) - 1), c) for i, c in enumerate(colours)] if not (isinstance(colours[0], (tuple, list)) and len(colours[0]) == 2) else colours
    ts, cs = [q[0] for q in st], np.array([rgb(q[1]) for q in st]); return np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1).astype(np.float32)
_tab = np.random.default_rng(5).random((256, 256)).astype(np.float32)
def drift(x, y, oct=1):
    """soft random field 0..1 at any places; divide x and y by the size of its spots"""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); s, a, n = 0, 1, 0
    for _ in range(oct):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); v = lambda p, q: _tab[p & 255, q & 255]
        s = s + a * ((v(i, j) * (1 - f) + v(i + 1, j) * f) * (1 - g) + (v(i, j + 1) * (1 - f) + v(i + 1, j + 1) * f) * g); n += a; a *= .5; x, y = x * 2.03 + 17.1, y * 2.03 + 5.3
    return s / n
def shades(c, deep=.5, high=.45):
    """three threads of one colour: in shade (cooler), itself, in light (warmer)"""
    c = rgb(c); return [mix(c * .52, '#2a3558', .56 * deep), c, mix(c, '#fff2d0', high)]
def length(p): return float(np.hypot(*np.diff(np.asarray(p, np.float32), axis=0).T).sum())
def spread(p, n):
    """n points evenly on a line"""
    p = np.asarray(p, np.float32); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)
def sides(p, widths):
    """a line and its width from start to end (two or more numbers) -> its two edges"""
    p = np.asarray(p, np.float32); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths)[:, None] / 2; q = np.stack([-d[:, 1], d[:, 0]], 1) * w; return p + q, p - q
def band(p, widths): a, b = sides(p, widths); return np.vstack([a, b[::-1]])
def ellipse(x, y, rx, ry=None, turn=0, n=48):
    t = np.linspace(0, 2 * PI, n, endpoint=False); ry = rx if ry is None else ry; a = math.radians(turn); u, v = np.cos(t) * rx, np.sin(t) * ry; return np.stack([x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)], 1).astype(np.float32)
def box(x, y, w, h, r=0):
    if not r: return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], np.float32)
    t = np.linspace(0, PI / 2, 7); c = lambda cx, cy, a: np.stack([cx + r * np.cos(t + a), cy + r * np.sin(t + a)], 1); return np.vstack([c(x + w - r, y + h - r, 0), c(x + r, y + h - r, PI / 2), c(x + r, y + r, PI), c(x + w - r, y + r, 1.5 * PI)]).astype(np.float32)
def _thin(m):
    """the middle line of a shape (Zhang and Suen)"""
    p = np.pad(m.astype(np.uint8), 1)
    while True:
        n = 0
        for k in (0, 1):
            a = [np.roll(p, q, (0, 1)) for q in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; B = sum(a); T = sum(((a[i] == 0) & (a[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8)); P2, P4, P6, P8 = a[0], a[2], a[4], a[6]
            z = (p == 1) & (B >= 2) & (B <= 6) & (T == 1) & ((P2 * P4 * P6 == 0) if k == 0 else (P2 * P4 * P8 == 0)) & ((P4 * P6 * P8 == 0) if k == 0 else (P2 * P6 * P8 == 0)); n += int(z.sum()); p[z] = 0
        if not n: return p[1:-1, 1:-1] > 0


class Shape:
    """An outline, several (one inside another is a hole), or (mask, x, y, w): a mask with its place and width. In points."""
    def __init__(s, shape, most=8.):
        if isinstance(shape, tuple) and len(shape) == 4 and np.ndim(shape[0]) == 2:
            m, s.x, s.y, w = shape; m = np.asarray(m); m = (m * 255).astype(np.uint8) if m.dtype != np.uint8 else m; s.k = m.shape[1] / w; s.m = m
        else:
            L = [np.asarray(shape, np.float32)] if np.ndim(shape[0]) == 1 else [np.asarray(q, np.float32) for q in shape]; a = np.vstack(L); s.x, s.y = np.floor(a.min(0)) - 2; w, h = a.max(0) - [s.x, s.y] + 3; s.k = float(np.clip(1300 / max(w, h), 1.5, most))
            s.m = np.zeros((int(h * s.k), int(w * s.k)), np.uint8); cv2.fillPoly(s.m, [np.round((q - [s.x, s.y]) * s.k * 16).astype(np.int32) for q in L], 255, cv2.LINE_AA, 4)
        s.h, s.w = s.m.shape[0] / s.k, s.m.shape[1] / s.k; ys, xs = np.nonzero(s.m > 127); s.box = (s.x + xs.min() / s.k, s.y + ys.min() / s.k, (np.ptp(xs) + 1) / s.k, (np.ptp(ys) + 1) / s.k) if len(xs) else (s.x, s.y, 1, 1); s.size = len(xs) / s.k ** 2; s._d = None
    def at(s, A, x, y): return A[np.clip(((np.asarray(y) - s.y) * s.k).astype(int), 0, A.shape[0] - 1), np.clip(((np.asarray(x) - s.x) * s.k).astype(int), 0, A.shape[1] - 1)]
    def inside(s, x, y):
        x, y = np.asarray(x), np.asarray(y); return (x >= s.x) & (y >= s.y) & (x < s.x + s.w) & (y < s.y + s.h) & (s.at(s.m, x, y) > 127)
    @property
    def dist(s):
        if s._d is None: s._d = cv2.distanceTransform(cv2.copyMakeBorder(s.m, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0) // 128, cv2.DIST_L2, 5)[1:-1, 1:-1] / s.k
        return s._d
    def edge(s, x, y): return s.at(s.dist, x, y)
    def light(s, L, soft=.12):
        """how light falls on it if it is swollen like a cushion: a picture, 0 shade .. .5 flat .. 1 light"""
        d = s.dist; R = max(d.max(), 1e-3); h = np.sqrt(np.maximum(0, d * (2 * R - d))); h = cv2.GaussianBlur(h, (0, 0), max(.8, R * soft * s.k)); gy, gx = np.gradient(h, 1 / s.k); n = np.sqrt(gx * gx + gy * gy + 1); return np.clip(.5 - (gx * L[0] + gy * L[1]) / n * .62, 0, 1).astype(np.float32)
    def grid(s, f, n=60000):
        """f(x, y) as a picture over the shape's place"""
        q = max(1, int(math.sqrt(s.m.size / n))); y, x = np.mgrid[0:s.m.shape[0] + q:q, 0:s.m.shape[1] + q:q]; return np.asarray(f((x / s.k + s.x).ravel(), (y / s.k + s.y).ravel())), x.shape, q
    def field(s, along):
        """directions as a picture, radians"""
        H, W = s.m.shape
        if along is None or isinstance(along, str):
            b = cv2.GaussianBlur(s.m.astype(np.float32) / 255, (0, 0), 1.5); gx, gy = cv2.Sobel(b, -1, 1, 0), cv2.Sobel(b, -1, 0, 1); R = max(2., s.dist.max() * s.k); sg = R * (.55 if along is None else .22); f = max(1, int(sg / 5)); X, Y = -(gx * gx - gy * gy), -2 * gx * gy; small = (max(2, W // f), max(2, H // f)); X, Y = [cv2.GaussianBlur(cv2.resize(v, small, interpolation=cv2.INTER_AREA), (0, 0), max(.8, sg / f), borderType=cv2.BORDER_CONSTANT) for v in (X, Y)]
            if along is None:
                ys, xs = np.nonzero(s.m[::4, ::4] > 127)
                if len(xs) > 5: c = np.cov(np.stack([xs, ys])); q = np.hypot(X, Y).max() * .25 / (abs(c[0, 0]) + abs(c[1, 1]) + 1e-6); X, Y = X + (c[0, 0] - c[1, 1]) * q, Y + 2 * c[0, 1] * q
            a = .5 * np.arctan2(cv2.resize(Y, (W, H)), cv2.resize(X, (W, H))); return (a + PI / 2 if along == 'out' else a).astype(np.float32)
        if callable(along):
            v, sh, q = s.grid(along); v = np.radians(np.broadcast_to(v, (sh[0] * sh[1],)).reshape(sh).astype(np.float32)); v = np.stack([np.cos(2 * v), np.sin(2 * v)], -1); v = cv2.resize(v, (sh[1] * q, sh[0] * q))[:H, :W]; return (.5 * np.arctan2(v[..., 1], v[..., 0])).astype(np.float32)
        if np.ndim(along) == 2: v = np.radians(np.asarray(along, np.float32)); v = cv2.resize(np.stack([np.cos(2 * v), np.sin(2 * v)], -1), (W, H)); return .5 * np.arctan2(v[..., 1], v[..., 0])
        return np.full((H, W), math.radians(along), np.float32)


def _strokes(A):
    """a letter parted as an embroiderer parts it: [(middle line, reach to one side, to the other, direction across), ...]; where strokes meet, one runs through and the others end under it"""
    z = max(1, int(round(A.dist.max() * A.k / 13))); m = cv2.resize(A.m, None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA) > 127; k = A.k / z; m = np.pad(m, 2); d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); sk = _thin(m); K = np.ones((3, 3), np.float32); cnt = lambda q: cv2.filter2D(q.astype(np.float32), -1, K, borderType=cv2.BORDER_CONSTANT) - 1
    def walk(px):                                   # pixels of one branch in their order
        P = {tuple(p) for p in px}; nb = lambda p: [(p[0] + i, p[1] + j) for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)) if (p[0] + i, p[1] + j) in P]; st = min(P, key=lambda p: len(nb(p))); o = [st]; P.discard(st)
        while True:
            n = nb(o[-1])
            if not n: return np.array(o)
            o.append(n[0]); P.discard(n[0])
    def parts(sk):
        nd = sk & (cnt(sk) >= 3); nn, nl = cv2.connectedComponents(cv2.dilate(nd.astype(np.uint8), K.astype(np.uint8)), connectivity=8); br = sk & (nl == 0); bn, bl = cv2.connectedComponents(br.astype(np.uint8), connectivity=8); return nn, nl, [walk(np.argwhere(bl == i)) for i in range(1, bn)]
    def touch(nl, p): a = nl[max(0, p[0] - 1):p[0] + 2, max(0, p[1] - 1):p[1] + 2]; return int(a.max())
    for _ in range(3):
        nn, nl, B = parts(sk); cut = False
        for b in B:
            e = touch(nl, b[0]), touch(nl, b[-1])
            if (e[0] > 0) != (e[1] > 0):
                c = np.argwhere((nl == max(e)) & sk); r = d[c[:, 0], c[:, 1]].max() if len(c) else 0
                if len(b) + 1.5 < 2.0 * r: sk[b[:, 0], b[:, 1]] = False; cut = True
        if not cut: break
        sk = _thin(sk)
    nn, nl, B = parts(sk); C = {i: np.argwhere((nl == i) & sk).mean(0) for i in range(1, nn) if ((nl == i) & sk).any()}; R = {i: d[int(c[0]), int(c[1])] for i, c in C.items()}; ends = {}
    B = [b for b in B if len(b) > 1]
    for i, b in enumerate(B):
        for j in (0, -1):
            t = touch(nl, b[j])
            if t in C: q = b[min(len(b) - 1, int(R[t] * 1.6))] if j == 0 else b[max(0, len(b) - 1 - int(R[t] * 1.6))]; v = q - C[t]; ends.setdefault(t, []).append((i, j, v / (np.hypot(*v) + 1e-6)))
    mate = {}
    for t, E in ends.items():
        P = sorted(((float(a[2] @ b[2]), a[:2], b[:2]) for n, a in enumerate(E) for b in E[n + 1:]), key=lambda p: p[0])
        for c, a, b in P:
            if c < -.62 and a not in mate and b not in mate: mate[a] = (b, t); mate[b] = (a, t)
    used, out = set(), []
    for i in sorted(range(len(B)), key=lambda i: ((i, 0) in mate) + ((i, -1) in mate)):
        if i in used: continue
        j = 0 if (i, 0) not in mate else -1; line, near, i0 = [], [], i; t0 = touch(nl, B[i][j]); start = t0 if t0 in C else 0
        while True:
            used.add(i); b = B[i] if j == 0 else B[i][::-1]; line.append(b.astype(float)); e = (i, -1 if j == 0 else 0)
            if e not in mate: t1 = touch(nl, b[-1]); end = t1 if t1 in C else 0; break
            (n, jn), t = mate[e]; line.append(C[t][None]); near.append(t)
            if n in used: end = 0; break
            i, j = n, jn
        p = np.vstack(line)[:, ::-1]
        if start: p = np.vstack([C[start][None, ::-1], p]); near.append(start)
        if end: p = np.vstack([p, C[end][None, ::-1]]); near.append(end)
        if len(p) < 3: continue
        ring = not start and not end and np.hypot(*(p[0] - p[-1])) < 3 and len(p) > 12; p = spread(np.vstack([p, p[:1]]) if ring else p, max(6, len(p))); sg = max(1., .55 * np.median(d[p[:, 1].astype(int), p[:, 0].astype(int)])); pad = int(3 * sg) + 2
        ext = np.vstack([p[-pad - 1:-1] if ring else 2 * p[0] - p[np.minimum(np.arange(pad, 0, -1), len(p) - 1)], p, p[1:pad + 1] if ring else 2 * p[-1] - p[np.maximum(len(p) - 1 - np.arange(1, pad + 1), 0)]]).astype(np.float32); p = np.stack([cv2.GaussianBlur(ext[:, c:c + 1], (1, 0 | (2 * pad + 1)), 0.1, sigmaY=sg)[pad:-pad, 0] for c in (0, 1)], 1)
        ins = lambda q: (q[0] >= 0) & (q[1] >= 0) & (q[0] < m.shape[1] - 1) & (q[1] < m.shape[0] - 1) and m[int(q[1]), int(q[0])]
        for side, fixed in ((0, start or ring), (-1, end or ring)):   # a free end runs on to the edge of the letter
            if fixed: continue
            q = p[side]; v = q - p[min(len(p) - 1, 5) if side == 0 else max(-len(p), -6)]; v = v / (np.hypot(*v) + 1e-6); add = []
            while ins(q + v) and len(add) < 60: q = q + v; add.append(q)
            if add: p = np.vstack([np.array(add)[::-1], p]) if side == 0 else np.vstack([p, add])
        g = np.gradient(p, axis=0); g = np.stack([cv2.blur(g[:, c:c + 1].astype(np.float32), (1, max(3, int(sg * 1.5) | 1)))[:, 0] for c in (0, 1)], 1); g /= np.hypot(*g.T)[:, None] + 1e-6; nr = np.stack([-g[:, 1], g[:, 0]], 1); dc = np.array([d[int(np.clip(q[1], 0, m.shape[0] - 1)), int(np.clip(q[0], 0, m.shape[1] - 1))] for q in p]); lim = np.full(len(p), 6 * np.median(dc) + 3)
        for t in near:
            c = C[t][::-1]; q = np.hypot(*(p - c).T); hot = q < 2.1 * R[t]; cold = (q > 2.1 * R[t]) & (q < 4.5 * R[t]); base = np.median(dc[cold]) if cold.any() else np.median(dc); lim[hot] = np.minimum(lim[hot], base * 1.22 + .6)
        rr = []
        for sgn in (-1, 1):
            r = np.zeros(len(p)); live = np.ones(len(p), bool)
            for q in np.arange(.5, lim.max() + .5, .5): X = p + sgn * nr * q; ix, iy = np.clip(X[:, 0].astype(int), 0, m.shape[1] - 1), np.clip(X[:, 1].astype(int), 0, m.shape[0] - 1); live &= m[iy, ix] & (q <= lim); r = np.where(live, q, r)
            rr.append((r + .5) / k)
        out.append(((p - 2 + .5) / k + [A.x, A.y], rr[0], rr[1], nr))
    if not out:                                     # a dot, a comma
        out.append((np.array([[A.box[0] + A.box[2] / 2, A.box[1]], [A.box[0] + A.box[2] / 2, A.box[1] + A.box[3]]]), np.full(2, A.box[2] / 2), np.full(2, A.box[2] / 2), np.array([[1., 0], [1., 0]])))
    return out


class Sheet:
    def __init__(s, w=390, h=844, px=3, seed=1, night=False, cloth=None, light=(-1, -1), fine=2):
        """a cloth w x h points, px pixels to a point. cloth = its colour; light = where the light comes from (right and down are plus); night=True dyes every thread for the dark"""
        s.w, s.h, s.px, s.q, s.seed, s.night, s.t0 = w, h, px, px * fine, seed, night, time.time(); l = math.hypot(*light); s.lx, s.ly = light[0] / l, light[1] / l; L = np.float32([s.lx, s.ly, .81]); s.L = L / np.linalg.norm(L)
        s.r = np.random.default_rng(seed); s.img = np.empty((int(h * s.q), int(w * s.q), 3), np.float32); s._q, s.count, s.lamps = [], 0, []; s.cloth(cloth or ('#1c2b45' if night else '#e9dfca'))
    # ----- colour of the hour
    def lamp(s, x, y, r, colour='#ffb45a', k=1.):
        """a light at night: say it before you sew what it falls on; r = how far it reaches"""
        s.lamps.append((x, y, r, rgb(colour) * k))
    def hour(s, c, x=0, y=0):
        """the thread one takes for this colour at this place: by day the colour itself"""
        c = rgb(c)
        if not s.night: return c
        one = c.ndim == 1 and np.ndim(x) == 0; n = max(np.size(x), 1 if c.ndim == 1 else len(c)); c = np.broadcast_to(c, (n, 3)); g = (c @ np.float32([.3, .55, .15]))[:, None]; out = (c * .52 + g * .48) * np.float32([.27, .37, .58]) * 1.1 + np.float32([.022, .040, .088])
        for lx, ly, r, lc in s.lamps: f = np.broadcast_to(np.maximum(0, 1 - np.hypot(np.asarray(x) - lx, np.asarray(y) - ly) / r) ** 1.8, (n,))[:, None]; out = out + (c * .8 + .05) * lc * f
        return out[0].astype(np.float32) if one else out.astype(np.float32)
    # ----- laying
    def many(s, x0, y0, cx, cy, x1, y1, w, col, sheen=.42, arch=.45, twist=0, shadow=.42, alpha=1, raw=False):
        """stitches from arrays: ends, middle (where a curve is pulled to), width, colours. raw = the colour is already that of the hour"""
        n = len(x0)
        if not n: return
        a = np.empty((n, 16), np.float32); mid = (np.asarray(cx), np.asarray(cy)); sheen, arch, twist, shadow, alpha = [v(*mid) if callable(v) else v for v in (sheen, arch, twist, shadow, alpha)]
        for i, v in enumerate((x0, y0, cx, cy, x1, y1, w)): a[:, i] = np.asarray(v) * s.q
        a[:, 7:10] = rgb(col) if raw or not s.night else s.hour(col, *mid); a[:, 10] = np.asarray(sheen) * (.55 if s.night else 1); a[:, 11], a[:, 12], a[:, 13], a[:, 14] = arch, twist, shadow, alpha; a[:, 15] = s.r.integers(0, 60000, n); a[:, 13] *= 1 - .5 * np.clip(a[:, 7:10].mean(1), 0, 1) ** 2; s._q.append(a[np.isfinite(a).all(1)]); s.count += n   # pale threads: lighter furrows
    def one(s, x0, y0, x1, y1, w, col, bow=0, **k): s.many([x0], [y0], [(x0 + x1) / 2 - (y1 - y0) * bow], [(y0 + y1) / 2 + (x1 - x0) * bow], [x1], [y1], w, col, **k)
    def flush(s):
        if not s._q: return
        a = np.vstack(s._q); s._q = []; H, W = s.img.shape[:2]; n = min(4, os.cpu_count() or 1) if len(a) > 400 else 1; cut = np.linspace(0, H, n + 1).astype(int); go = lambda i: _c.lay(_p(s.img), W, int(cut[i]), int(cut[i + 1]), _p(a), len(a), _p(s.L))
        if n == 1: go(0)
        else:
            with ThreadPoolExecutor(n) as ex: list(ex.map(go, range(n)))
    def _cover(s, A, pad=0, dx=0, dy=0):
        s.flush(); H, W = s.img.shape[:2]; x0, y0, x1, y1 = [int(v) for v in (max(0, (A.x - pad) * s.q), max(0, (A.y - pad) * s.q), min(W, (A.x + A.w + pad) * s.q), min(H, (A.y + A.h + pad) * s.q))]
        if x1 <= x0 or y1 <= y0: return None
        k = A.k / s.q; m = A.m if k < 1.6 else cv2.GaussianBlur(A.m, (0, 0), k * .4); M = np.float32([[k, 0, (x0 / s.q - A.x - dx) * A.k], [0, k, (y0 / s.q - A.y - dy) * A.k]]); return (x0, y0, x1, y1), cv2.warpAffine(m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32) / 255
    def _under(s, A, f, k=.75, raw=False):
        """the painted ground under a filling, so that no cloth shows between the threads"""
        g = s._cover(A)
        if g is None: return
        (x0, y0, x1, y1), m = g; st = max(2, int(s.q)); yy, xx = np.mgrid[y0:y1 + st:st, x0:x1 + st:st] / s.q; c = np.broadcast_to(f(xx.ravel(), yy.ravel()), (xx.size, 3)); c = c if raw else s.hour(c, xx.ravel(), yy.ravel()); c = cv2.resize(np.ascontiguousarray(c.reshape(*xx.shape, 3), np.float32), (xx.shape[1] * st, xx.shape[0] * st))[:y1 - y0, :x1 - x0]; p = s.img[y0:y1, x0:x1]; p += (c * (k + (1 - k) * .75 * np.clip(c.mean(2, keepdims=True), 0, 1) ** 2) - p) * m[..., None]
    def shadow(s, shape, far=1.6, soft=1.6, k=.42, tint=(.45, .5, .7)):
        """the shadow a raised piece throws, away from the light"""
        A = shape if isinstance(shape, Shape) else Shape(shape); g = s._cover(A, soft * 2 + far, -s.lx * far * .8, -s.ly * far)
        if g is None: return
        (x0, y0, x1, y1), m = g; m = cv2.GaussianBlur(m, (0, 0), max(.4, soft * s.q / 2))[..., None] * k; s.img[y0:y1, x0:x1] *= 1 - m * (1 - np.float32(tint) * .5)
    def cloth(s, colours, y0=0, y1=None, weave=.13):
        """dyes the bare linen: one colour, or a list from y0 down to y1: the calm ground for words"""
        s.flush(); H, W = s.img.shape[:2]; y1 = s.h if y1 is None else y1; cs = colours if isinstance(colours, list) else [colours, colours]; yy = (np.arange(H) / s.q - y0) / (y1 - y0); r = np.random.default_rng(s.seed); p = 1.7 * s.q; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); wob = lambda a, b: cv2.resize(r.normal(0, 1, (int(H / (a * s.q)) + 3, int(W / (b * s.q)) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        f = ramp(cs, np.clip(yy, 0, 1))[:, None]; X, Y = X / p + wob(55, 20) * .22, Y / p + wob(20, 55) * .22; ov = (np.floor(X) + np.floor(Y)) % 2; fx, fy = np.abs(X % 1 - .5) * 2, np.abs(Y % 1 - .5) * 2; h = np.where(ov > 0, (1 - fx ** 2.2) * (.72 + .28 * (1 - fy ** 2)), (1 - fy ** 2.2) * (.72 + .28 * (1 - fx ** 2)))
        a = r.normal(0, 1, int(W / p) + 9)[np.floor(X).astype(int) % (int(W / p) + 9)]; b = r.normal(0, 1, int(H / p) + 9)[np.floor(Y).astype(int) % (int(H / p) + 9)]; t = (h - .58) * weave * (.6 if s.night else 1) + np.where(ov > 0, a, b) * .014; new = (f * .9 * (1 + t[..., None])).astype(np.float32); m = (yy >= 0) & (yy <= 1); s.img[m] = new[m]
    # ----- the one call that carries a picture
    def area(s, shape, colour, along=None, stitch='long', w=None, length=None, cover=2.4, form=0., edge=None, pad=0., flat=0., vary=.04, wild=.09, order=None, under=.78, clip=False, **k):
        """fills anything. See the head of the file."""
        A = shape if isinstance(shape, Shape) else Shape(shape)
        if A.size < .05: return A
        w = w or float(np.clip(A.dist.max() * .16, .75, 1.25)); L = length or float(np.clip(math.sqrt(A.size) * .30, 4 * w, 9 * w)); bx, by, bw, bh = A.box; raw = k.get('raw', False)
        if flat: k = {'twist': -flat, 'shadow': .42 - .27 * flat, 'arch': .2, 'sheen': .42 - .2 * flat, **k}
        lum = A.light((s.lx, s.ly)) if form or isinstance(colour, list) else None
        if isinstance(colour, np.ndarray) and colour.ndim == 3:
            P = rgb(colour); f = lambda x, y: P[np.clip(((np.asarray(y) - by) / bh * P.shape[0]).astype(int), 0, P.shape[0] - 1), np.clip(((np.asarray(x) - bx) / bw * P.shape[1]).astype(int), 0, P.shape[1] - 1)]
        elif isinstance(colour, list): fm = form or 1.; f = lambda x, y: ramp(colour, np.clip(.5 + (A.at(lum, x, y) - .5) * 1.15 * fm + (drift(np.asarray(x) / (5 * w), np.asarray(y) / (5 * w)) - .5) * .22, 0, 1))
        elif callable(colour): f = lambda x, y: np.broadcast_to(rgb(colour(x, y)), (np.size(x), 3))
        else: one = rgb(colour); f = lambda x, y: np.broadcast_to(one, (np.size(x), 3))
        if form and not isinstance(colour, list):
            f0 = f
            def f(x, y): t = np.clip((A.at(lum, x, y) - .5) * 1.7 * form, -.6, .6)[:, None]; c = f0(x, y); return np.where(t > 0, c + (np.float32([1, .96, .86]) - c) * t * .62, c * (1 + t * np.float32([.98, .92, .72])))
        if pad: s.shadow(A, pad, pad, .45)
        old = s._cover(A, 2) if clip else None; old = old and (old[0], s.img[old[0][1]:old[0][3], old[0][0]:old[0][2]].copy())
        if under: s._under(A, f, under, raw)
        n_ = lambda c, n: c * (1 + s.r.normal(0, vary, n))[:, None]
        if stitch in ('long', 'seed', 'knots'):
            g = max(.35 if stitch == 'long' else w * .8, math.sqrt(w * L / cover)) if stitch != 'knots' else w * 1.25 / math.sqrt(cover / 2.4); nx, ny = int(A.w / g) + 2, int(A.h / g) + 2; x, y = np.meshgrid(np.arange(nx), np.arange(ny)); x, y = A.x + (x.ravel() + s.r.random(nx * ny)) * g, A.y + (y.ravel() + s.r.random(nx * ny)) * g; o = A.inside(x, y); x, y = x[o], y[o]
            if stitch == 'knots': s.knots(x, y, w * s.r.uniform(.5, .75, len(x)), n_(f(x, y), len(x)), **k)
            elif stitch == 'seed': t, l = s.r.uniform(0, PI, len(x)) if along is None else np.radians(along) + s.r.normal(0, .35, len(x)), L * .34 * s.r.uniform(.6, 1.2, len(x)); a, b = np.cos(t) * l, np.sin(t) * l; s.many(x - a, y - b, x, y, x + a, y + b, w, n_(f(x, y), len(x)), **k)
            elif len(x): s._sew(A, A.field(along), x, y, w, L, n_(f(x, y), len(x)), wild, order, **k)
        elif stitch == 'laid': s._rows(A, along or 0, w, L, f, vary, **k)
        else: s._satin(A, 90 if along is None else along, w, length, f, vary, **k)
        if edge is not None:
            for c in cv2.findContours(cv2.threshold(A.m, 127, 255, 0)[1], cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
                if len(c) > 12: q = c[:, 0].astype(np.float32) / A.k + [A.x, A.y]; q = np.stack([cv2.blur(np.r_[q[-9:, i], q[:, i], q[:9, i]][:, None], (1, 5))[9:-9, 0] for i in (0, 1)], 1); s.line(np.vstack([q, q[:1]]), w * .8, edge, raw=raw)
        if old:
            s.flush(); (x0, y0, x1, y1), was = old; m = np.clip(s._cover(A, 2)[1] * 1.6, 0, 1)[..., None]; s.img[y0:y1, x0:x1] = was * (1 - m) + s.img[y0:y1, x0:x1] * m
        return A
    def _sew(s, A, ang, x, y, w, L, c, wild, order, pic=None, thr=.4, **k):
        n = len(x); H, W = A.m.shape; j = cv2.resize(s.r.normal(0, 1, (max(2, int(A.h / 5)), max(2, int(A.w / 5)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); ang = np.ascontiguousarray(ang + j * wild, np.float32); P = np.stack([np.clip((x - A.x) * A.k, 0, W - 1.01), np.clip((y - A.y) * A.k, 0, H - 1.01)], 1).astype(np.float32); ln = (np.broadcast_to(L, (n,)) * s.r.uniform(.6, 1.3, n) * A.k).astype(np.float32); out = np.empty((n, 4), np.float32); m = np.ascontiguousarray(A.m); pic = None if pic is None else np.ascontiguousarray(pic, np.float32)
        _c.trace(m.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)), _p(ang), _p(pic) if pic is not None else None, H, W, _p(P), _p(ln), n, ctypes.c_float(thr), ctypes.c_float(max(1., min(w * A.k * .4, float(np.mean(L)) * A.k * .12))), _p(out))
        e = out / A.k + np.float32([A.x, A.y, A.x, A.y]); x0, y0, x1, y1 = e.T; a, b = np.hypot(x0 - x, y0 - y), np.hypot(x1 - x, y1 - y); q = np.clip(np.minimum(a, b) / (np.maximum(a, b) + 1e-6), 0, 1); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; cx, cy = (2 * x - mx) * q + mx * (1 - q), (2 * y - my) * q + my * (1 - q)
        v = (order(x, y) if callable(order) else y) + s.r.normal(0, np.mean(L) * .4, n); i = np.argsort(v, kind='stable'); i = i[(a + b)[i] > np.mean(w) * .9]; s.many(x0[i], y0[i], cx[i], cy[i], x1[i], y1[i], (np.broadcast_to(w, (n,)) * s.r.uniform(.84, 1.16, n))[i], c[i], **k)
    def _rows(s, A, deg, w, L, f, vary, warp=None, gap=.84, **k):
        t = math.radians(deg); ca, sa = math.cos(t), math.sin(t); cx, cy = A.x + A.w / 2, A.y + A.h / 2; U, V = (abs(A.w * ca) + abs(A.h * sa)) / 2 + L, (abs(A.w * sa) + abs(A.h * ca)) / 2 + w * 3 + (12 if warp else 0); nv, nu = int(2 * V / (w * gap)) + 1, int(2 * U / (L * .62)) + 3
        ln = L * s.r.uniform(.42, .82, (nv, nu)); u1 = np.cumsum(ln, 1) - U - L * s.r.random((nv, 1)); u0 = u1 - ln - w * 1.1; v = np.broadcast_to((np.arange(nv) * w * gap - V)[:, None], u0.shape); u0, u1, v = u0.ravel(), u1.ravel(), v.ravel(); b = (lambda u, v: v + warp(u, v)) if warp else (lambda u, v: v); P = lambda u, v: (cx + u * ca - b(u, v) * sa, cy + u * sa + b(u, v) * ca)
        on = np.stack([A.inside(*P(u0 + (u1 - u0) * q, v)) for q in np.linspace(0, 1, 13)]); first, last = np.argmax(on, 0) / 12, 1 - np.argmax(on[::-1], 0) / 12; keep = (on.sum(0) >= 1) & (last > first); a, e = u0 + (u1 - u0) * first, u0 + (u1 - u0) * last; u0, u1, v = a[keep], e[keep], v[keep]
        if not len(u0): return
        x0, y0 = P(u0, v); x1, y1 = P(u1, v); x, y = P((u0 + u1) / 2, v); n = len(u0); s.many(x0, y0, 2 * x - (x0 + x1) / 2, 2 * y - (y0 + y1) / 2, x1, y1, w * s.r.uniform(.92, 1.1, n), f(x, y) * (1 + s.r.normal(0, vary, n))[:, None], **k)
    def _satin(s, A, deg, w, most, f, vary, gap=.8, **k):
        t = math.radians(deg); c, z = math.cos(t), math.sin(t); ys, xs = np.nonzero(A.m > 127); xs, ys = xs / A.k + A.x, ys / A.k + A.y; v = -xs * z + ys * c; u = xs * c + ys * z; U = np.arange(u.min() - .5, u.max() + .5, .5 / A.k); out = []
        for q in np.arange(v.min() + w * .3, v.max(), w * gap):
            on = A.inside(U * c - q * z, U * z + q * c); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for a, b in zip(e[::2], e[1::2]):
                a, b = U[a], U[min(b, len(U) - 1)]; m = 1 if not most or b - a < most * 1.4 else int(math.ceil((b - a) / most)); cut = np.r_[a, np.sort(a + (b - a) * (np.arange(1, m) + s.r.uniform(-.36, .36, m - 1)) / m), b]
                for g, h in zip(cut[:-1], cut[1:]): out.append((g - (w * .5 if g > a else 0), h, q))
        if not out: return
        a, b, q = np.array(out, np.float32).T; x0, y0, x1, y1 = a * c - q * z, a * z + q * c, b * c - q * z, b * z + q * c; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; s.many(x0, y0, mx, my, x1, y1, w, f(mx, my) * (1 + s.r.normal(0, vary, len(a)))[:, None], **{'sheen': .6, 'arch': .5, **k})
    # ----- lines
    def line(s, points, width, colour, stitch='split', **k):
        """a line. width: a number, or [start, .., end]. stitch: 'split' fine and smooth, 'stem' a rope, 'cord' laid and tied down, 'run' a dashed line, 'satin' for broad ones"""
        p = np.asarray(points, np.float32); W = list(width) if np.ndim(width) else [width, width]; w = max(W); l = length(p)
        if l < .3: return
        col = lambda t: np.array([rgb(colour(v)) for v in t]) if callable(colour) else np.broadcast_to(rgb(colour), (len(t), 3)); wd = lambda t: np.interp(t, np.linspace(0, 1, len(W)), W)
        if stitch == 'satin' or w > 3.2 and stitch == 'split': a, b = sides(p, W); return s.satin(a, b, k.pop('w', 1.), colour, **k)
        if stitch == 'split': n = max(1, int(round(l / max(3.2, w * 5)))); q = spread(p, 2 * n + 1); a, m, b = q[:-1:2], q[1::2], q[2::2]; t = np.arange(n) / n; b = b + (b - m) * .18; s.many(*a.T, *(2 * m - (a + b) / 2).T, *b.T, wd(t), col(t), **{'arch': .25, **k})
        elif stitch == 'stem':
            n = max(2, int(l / (max(2.4, w * 4.2) * .5))); q = spread(p, n + 1); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; t = np.arange(n) / n; o = np.stack([-d[:, 1], d[:, 0]], 1) * .3 * wd(np.linspace(0, 1, n + 1))[:, None]; i = np.arange(n); j = np.minimum(i + 2, n); s.many(*(q[i] + o[i]).T, *q[np.minimum(i + 1, n)].T, *(q[j] - o[j]).T, wd(t), col(t), **{'twist': .5, 'arch': .35, **k})
        elif stitch == 'cord':
            tie = k.pop('tie', None); s.line(p, W, colour, 'split', **{'twist': 1, 'sheen': .8, 'arch': .12, **k}); n = max(2, int(l / (w * 5))); q = spread(p, n); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; o = np.stack([-d[:, 1] + .35 * d[:, 0], d[:, 0] + .35 * d[:, 1]], 1) * w * .56; s.many(*(q - o).T, *q.T, *(q + o).T, w * .34, mix(colour if not callable(colour) else colour(.5), '#6b5230', .6) if tie is None else tie, shadow=.4)
        else: gap, on = k.pop('gap', 2.2), k.pop('on', 4.5); n = max(1, int(l / (on + gap))); q = spread(p, n * 20 + 1); a = np.arange(n) * 20; b = a + int(20 * on / (on + gap)); m = (a + b) // 2; t = a / (n * 20); s.many(*q[a].T, *(2 * q[m] - (q[a] + q[b]) / 2).T, *q[b].T, wd(t), col(t), **k)
    def satin(s, A, B, w, colour, gap=.8, split=0, vary=.04, **k):
        """threads from one edge to the other: A and B are lines; colour may be f(t) along them; split > 0 breaks each thread in two"""
        n = max(2, int(max(length(A), length(B)) / (w * gap))); a, b = spread(A, n), spread(B, n); t = np.linspace(0, 1, n); c = np.array([rgb(colour(q)) for q in t]) if callable(colour) else np.broadcast_to(rgb(colour), (n, 3)); c = c * (1 + s.r.normal(0, vary, n))[:, None]
        if split: m = np.clip(s.r.normal(.5, .16, n), .2, .8)[:, None]; p, q = a * (1 - m) + b * m, a * (1 - m + .06) + b * (m - .06); a, b = np.stack([a, q], 1).reshape(-1, 2), np.stack([p, b], 1).reshape(-1, 2); c = np.repeat(c, 2, 0)
        s.many(*a.T, *((a + b) / 2).T, *b.T, w, c, **{'sheen': .55, **k})
    def knots(s, x, y, r, colour, **k):
        """French knots: berries, buds, stamens, buttons"""
        x, y = np.atleast_1d(x).astype(np.float32), np.atleast_1d(y).astype(np.float32); n = len(x)
        if not n: return
        r = np.broadcast_to(r, (n,)); c = np.broadcast_to(rgb(colour), (n, 3)); a = s.r.uniform(0, 6.28, n); o = []
        for q, g, f in ((0, 1., .62), (2.1, .98, .62), (4.2, 1.04, .62), (1.0, .95, .25)): b = a + q; e = b + 2.2; o.append(([x + np.cos(b) * r * f, y + np.sin(b) * r * f, x + np.cos((b + e) / 2) * r * f * 1.7, y + np.sin((b + e) / 2) * r * f * 1.7, x + np.cos(e) * r * f, y + np.sin(e) * r * f], g))
        X = [np.stack([p[0][i] for p in o], 1).ravel() for i in range(6)]; s.many(*X, np.repeat(r * .8, 4), np.stack([c * p[1] for p in o], 1).reshape(-1, 3), **{'sheen': .35, 'arch': .5, **k})
