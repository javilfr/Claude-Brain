#!/usr/bin/env python3
"""thread.py: a hand that embroiders. Every mark is a stitch of silk, lit from the upper left, raised a little, with its own shadow.

After James Hunter Smart's crewel and Chinese silk painting (long-and-short stitch): colour changes from thread to thread, never inside one, and thread follows the form.

GOOD FOR  birds, cats, fur and feathers after a photograph; flowers, herbs, leaves; trees, water, shores, stones; cottages; big words; night.
SPOILS  glass, steel, straight machines, crowds, a face larger than 60 points, photographs with hard shadows, anything under 12 points. A picture sewn edge to edge tires: leave a third as bare linen or quiet sky, words there.

    from thread import *
    s = Sheet(390, 844, px=2, seed=3)
    s.sky(y1=430)
    s.cloud(190, 250, 170, 60, seed=4)
    s.hills(430, 90, seed=2)
    s.woods(0, 390, 434, 24)
    s.ground((428, 850))
    s.house(60, 520, 90, 'stone', arch=True)
    s.tree('birch', 300, 540, 170)
    s.stones(700, 850, (4, 13))
    s.reeds(300, 390, 720, 200)
    s.words('Morning', font('Young Serif'), 60, 195, 110, '#1d3f5c', 'middle')
    s.save('a.png')

Points, y down. px=1 to try (2 to 12 s), px=2 or 3 to finish. Sew from back to front. Angles in degrees, 0 = right, 90 = down. A colour is '#hex', a list from shade to light, or f(x, y) -> colours for arrays.

ANYTHING
Sheet(w, h, px, seed, night, cloth=[colours top to bottom], light=(-1, -1))
s.area(shape, colour, along, stitch, w, length, form, pad, flat, vary)   the thing that carries a picture. shape: points, ellipse(x, y, a, b, deg), box(x, y, w, h), band(points, widths), a mask (m, x, y, w). along: None = the form decides, degrees, 'rim', 'out', or f(x, y). stitch: 'long' fur, land, cloth; 'laid' calm rows; 'satin' small smooth things; 'seed' speckle; 'knots'. form 0..1 swells it, pad lifts it, flat=1 smooths it
s.line(points, width, colour, stitch)    'split', 'stem', 'cord', 'run', 'satin'; width may be a list
s.limb(points, w0, w1, colours)          trunk, rope, handle. s.bar(x0, y0, x1, y1, w, colour) frame, beam
s.after(photo, x, y, w, flip, tones=26, warm, lift, pop, along=[(x, y, degrees, reach)], fine=[(u, v, r)], foot=False)   a cut-out picture (cutout() in world.py). fine = the eye, in parts of the picture: always give it. warm=.7 takes a blue cast out of black fur
s.words(text, font, size, x, y, colour, 'left'|'middle'|'right')   y = base line; colour may be a list from top to bottom
s.person(figure(...))                    from people.py. s.knots(x, y, r, colour)
s.piece(draw, w, h)                      what moves: draw(t) on an empty sheet, gives RGBA with its shadow
s.mirror(draw, y, h)                     what stands on the water, given back below y
s.lamp(x, y, reach, colour, k)           night only, before what it falls on

THINGS
sky(colours, y0, y1, sewn, stars, quiet=(x0, y0, x1, y1))   cloud(x, y, w, h, 'heap'|'veil'|'bank')   moon(x, y, r, full)
hills(y, h, place=(lat, lon, from, to), ridges, colours, haze)   true fells with place: compass degrees
woods(x0, x1, y, h, kinds)   tree(kind, x, y, h, colours)   s.TREES holds the kinds: oak summer blossom birch poplar cypress spruce larch pine
water(shape, hor, colours, clear, glints)   asks what is sewn above hor: call it after that. ring(x, y, r)
ground(shape or (y0, y1), colours)   grass(x0, x1, y, h)   reeds(x0, x1, y, h, n)
stones(y0, y1, (small, large), light, skip)   stone('slate'|'quartz'|'granite'|'plain', x, y, r)   pebble(x, y, r, colour)
branch(points, w0, w1, colours, twigs, leaves, leafs) -> places   flower(x, y, r, petals, colour, heart, side)   bud(x, y, r, a)   leaf(x, y, a, length, breadth, colour)   tuft(x, y, r, colours)
plant('basil'|'rosemary'|'chives'|'thyme'|'mint'|'fern'|'geranium'|'lavender', x, y, h)
vessel(x, y, [(half width, height), ...], colour, handle, band_)   pot, cup, jug, lamp
wall(shape, 'stone'|'brick'|'board'|'clap'|'plaster'|'tile'|'thatch')   window(x, y, w, h)   house(x, y, w, wall, colour, roof, floors, arch, side)
bird(x, y, w, colours, 'perch'|'fly')   any small bird; for one species use after()

MEASURES  thread .8 to 1.4 points; faces .5; under .6 it is noise. Large words from 40 points, small from 14. 26 tones for an animal. 80,000 to 280,000 stitches, 12 to 33 s at px=2.

WHAT LOOKS WRONG, AND WHY
Speckled pale things: dark furrows between white threads. Use flat=.6 or bar().
A beard on every face: shade sewn upright. Skin is level, fine, flat, two tones close together.
A flower like a button: petals that touch. The dark gap makes the petal.
A purple cat: black fur mirrors the sky. warm=.7.
Glued-on animals: no feet. Sew legs first, longer than needed, the body over them.
Noise behind words: stars, twigs, clouds. Keep quiet= free.
Night as a dimmed day: give it a light. One lamp, one window, one moon are enough.
"""
import ctypes, hashlib, math, os, platform, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import need
import numpy as np, cv2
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
    # ----- after a photograph
    def after(s, photo, x, y, w, flip=False, tones=26, calm=1., pop=1.12, along=None, fine=(), thread=1.1, pad=1.4, whole=False, foot=False, warm=0., lift=0.):
        """sews a cut-out photograph. See the head of the file. Gives its Shape."""
        a = cutout(photo) if isinstance(photo, str) and not whole else (cv2.imread(photo)[..., ::-1] / 255. if isinstance(photo, str) else np.asarray(photo)); a = a[:, ::-1] if flip else a; a = np.asarray(a, np.float32); a = np.dstack([a, np.ones(a.shape[:2], np.float32)]) if a.shape[2] == 3 else a
        h = w * a.shape[0] / a.shape[1]; y = y - h if foot else y; k = min(4.5, 1500 / max(w, h)); W, H = max(8, int(w * k)), max(8, int(h * k)); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if W < a.shape[1] else cv2.INTER_CUBIC); im, al = np.clip(a[..., :3], 0, 1), np.clip(a[..., 3], 0, 1); g_ = im @ np.float32([.3, .6, .1]); im = im + (np.clip(g_[..., None] * np.float32([1.16, 1., .80]), 0, 1) - im) * warm if warm else im; im = np.clip(im + lift * (1 - im) ** 2, 0, 1).astype(np.float32); A = Shape(((al > .5).astype(np.uint8) * 255, x, y, w)); hard = al > .5
        hole = cv2.erode(hard.astype(np.uint8), np.ones((3, 3))); near = cv2.GaussianBlur(im * hole[..., None], (0, 0), 2.5 * k) / (cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2.5 * k)[..., None] + 1e-4); im = np.where(hole[..., None] > 0, im, np.clip(near, 0, 1)).astype(np.float32)
        # the way of hair and feather: along the finest edges; where there are none, along the form
        def flow(src, sg):
            g = cv2.GaussianBlur(src, (0, 0), max(.8, .3 * k)); J = np.zeros((3, H, W), np.float32)
            for c in range(3): gx, gy = cv2.Scharr(g[..., c], -1, 1, 0), cv2.Scharr(g[..., c], -1, 0, 1); J += np.stack([gx * gx, gy * gy, gx * gy])
            J *= cv2.erode(hard.astype(np.uint8), np.ones((5, 5))); p, q, c = [cv2.GaussianBlur(j, (0, 0), sg * k) for j in J]; X, Y = q - p, -2 * c; m = np.sqrt(X * X + Y * Y); return X, Y, m
        X, Y, m = flow(im, 2.4); X2, Y2, m2 = flow(im, 7.); f = A.field(None); m0 = np.percentile(m[hard], 75) + 1e-9; u = np.clip(m / m0, 0, 1); X = X / (m + 1e-9) * u + X2 / (m2 + 1e-9) * .5 + np.cos(2 * f) * .22; Y = Y / (m + 1e-9) * u + Y2 / (m2 + 1e-9) * .5 + np.sin(2 * f) * .22
        if along is not None:                      # what you know: a direction, a function, or [(x, y, degrees, how far), ...] in points
            if isinstance(along, list):
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx, yy = xx / k + x, yy / k + y
                for px, py, d, r in along: g = 2.2 * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (r * r)); X += g * math.cos(2 * math.radians(d)); Y += g * math.sin(2 * math.radians(d))
            else: g = A.field(along); X, Y = X * .35 + np.cos(2 * g), Y * .35 + np.sin(2 * g)
        ang = (.5 * np.arctan2(Y, X)).astype(np.float32)
        # few large tones: smooth inside forms, edges kept, then a box of threads
        q = max(1, max(W, H) / 620); t = cv2.resize(im, (int(W / q), int(H / q)), interpolation=cv2.INTER_AREA)
        for _ in range(int(3 * calm)): t = cv2.bilateralFilter(t, 9, .13 * calm, 3.2)
        t = cv2.resize(t, (W, H), interpolation=cv2.INTER_LINEAR); lab = cv2.cvtColor(t, cv2.COLOR_RGB2LAB); mid = np.median(lab[hard][:, 0]); lab[..., 0] = np.clip(mid + (lab[..., 0] - mid) * pop, 3, 98); lab[..., 1:] *= pop; t = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1); px = lab[hard]; ch = np.hypot(px[:, 1], px[:, 2]) + 7; cv2.setRNGSeed(3); rr = np.random.default_rng(3); px = px[rr.choice(len(px), 9000, p=ch / ch.sum())]
        _, _, C = cv2.kmeans(px.astype(np.float32), tones, None, (3, 40, .3), 2, cv2.KMEANS_PP_CENTERS); T = np.clip(cv2.cvtColor(C.reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3), 0, 1)
        def pick(c, loose=2.): L = cv2.cvtColor(np.clip(c, 0, 1).reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_RGB2LAB).reshape(-1, 3) + s.r.normal(0, loose, (len(c), 3)); return T[np.concatenate([((L[i:i + 8000, None] - C[None]) ** 2).sum(2).argmin(1) for i in range(0, len(L), 8000)])]
        if pad: s.shadow(A, pad, pad, .45)
        s._under(A, lambda px_, py_: A.at(t, px_, py_), .8); detail = cv2.GaussianBlur(np.abs(im - cv2.GaussianBlur(im, (0, 0), 2.2 * k)).sum(2), (0, 0), 1.1 * k); detail = np.clip(detail / (np.percentile(detail[hard], 92) + 1e-6), 0, 1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); eye = np.zeros((H, W), np.float32)
        for u_, v_, r_ in fine: u_ = 1 - u_ if flip else u_; eye = np.maximum(eye, np.clip(1.6 - np.hypot(xx - u_ * W, yy - v_ * H) / (r_ * W), 0, 1))
        crisp = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); crisp[..., 0] = np.clip(mid + (crisp[..., 0] - mid) * pop, 2, 99); crisp[..., 1:] *= pop; crisp = np.clip(cv2.cvtColor(crisp, cv2.COLOR_LAB2RGB), 0, 1)
        for ww, L, cover, src, need, thr in ((thread * 1.25, 10., 2., t, None, .42), (thread * .9, 7., 2.2, t, None, .3), (thread * .62, 4.4, 2.6, cv2.addWeighted(t, .45, crisp, .55, 0), detail, .22), (thread * .42, 2.4, 5., crisp, eye, .2)):
            if need is not None and need.max() < .05: continue
            n = int(A.size * cover / (ww * L * .8)); P = s.r.random((n, 2)) * [W - 1, H - 1]; n = int(n * W * H / k / k / max(A.size, 1)); P = s.r.random((n, 2)) * [W - 1, H - 1]; i = P.astype(int); ok = hard[i[:, 1], i[:, 0]]
            if need is not None: ok &= s.r.random(n) < need[i[:, 1], i[:, 0]]
            P, i = P[ok], i[ok]; c = pick(src[i[:, 1], i[:, 0]]) if ww > thread * .5 else src[i[:, 1], i[:, 0]]; s._sew(A, ang, P[:, 0] / k + x, P[:, 1] / k + y, ww, L, c * (1 + s.r.normal(0, .03, len(P)))[:, None], .05, None, pic=src, thr=thr, sheen=.38, shadow=.34)
        return A
    # ----- letters
    def words(s, text, path, size, x, y, colour=None, align='left', w=None, track=0, lead=1.12, pad=None, under=None, **k):
        """letters. See the head of the file. Gives (x, y, w, h) of what it wrote."""
        from PIL import Image, ImageDraw, ImageFont
        colour = colour if colour is not None else ('#fbeed2' if s.night else '#1d3348'); z = float(np.clip(1500 / size / 6, 4, 14)); f = ImageFont.truetype(path, int(size * z)); left, right, bot = 1e9, -1e9, y
        for ln, row in enumerate(text.split('\n')):
            by = y + ln * size * lead; at = [f.getlength(row[:i + 1]) - f.getlength(c) + track * z * i for i, c in enumerate(row)]; wide = (f.getlength(row) + track * z * max(0, len(row) - 1)) / z; x0 = x - wide * {'left': 0, 'middle': .5, 'right': 1}[align]; left, right, bot = min(left, x0), max(right, x0 + wide), by; G = []
            for c, u in zip(row, at):
                if c.isspace(): continue
                e = size * z * .3; im = Image.new('L', (int(f.getlength(c) + 2 * e), int(size * z * 1.9))); ImageDraw.Draw(im).text((e, size * z * 1.3), c, font=f, fill=255, anchor='ls'); m = np.array(im); G.append(Shape((m, x0 + (u - e) / z, by - size * 1.3, m.shape[1] / z)))
            if not G: continue
            stem = 2 * float(np.median([np.median(A.dist[(A.dist > .15) & (A.dist >= cv2.dilate(A.dist, np.ones((5, 5))) - .01 / A.k)]) for A in G[:12] if A.dist.max() > .15] or [1])); small = stem < 3.6; ww = w or (max(.42, stem * .24) if small else float(np.clip(stem * .11, .62, 1.35))); far = (0 if small else min(1.8, stem * .16)) if pad is None else pad
            tone = colour if callable(colour) else (lambda px, py: ramp(colour, np.clip((py - by + size * .74) / (size * .76), 0, 1))) if isinstance(colour, list) else (lambda px, py: np.broadcast_to(rgb(colour), (np.size(px), 3)))
            if far:
                for A in G: s.shadow(A, far, far, .5)
            for A in G:
                g = s._cover(A, 1)
                if g is None: continue
                (a0, b0, a1, b1), m = g; was = s.img[b0:b1, a0:a1].copy(); s._under(Shape((cv2.dilate(A.m, np.ones((5, 5))), A.x, A.y, A.w)), tone, .97 if small else .86, True)
                for p, r0, r1, d in _strokes(A):
                    n = max(2, int(length(p) / (ww * .78))); q = spread(p, n); t = np.linspace(0, 1, n); T = np.linspace(0, 1, len(p)); a, b = np.interp(t, T, r0)[:, None], np.interp(t, T, r1)[:, None]; dx, dy = np.interp(t, T, d[:, 0]), np.interp(t, T, d[:, 1]); nrm = np.stack([dx, dy], 1); e0, e1 = q - nrm * a, q + nrm * b; c = tone((e0[:, 0] + e1[:, 0]) / 2, (e0[:, 1] + e1[:, 1]) / 2) * (1 + s.r.normal(0, .018 if small else .032, n))[:, None]; s.many(*e0.T, *((e0 + e1) / 2).T, *e1.T, ww, c, raw=True, **({'sheen': .16, 'arch': .1, 'twist': -.72, 'shadow': .14, **k} if small else {'sheen': .62, 'arch': .75, 'shadow': .36, **k}))
                s.flush(); m = np.clip(m * (1.15 if small else 1.5), 0, 1)[..., None]; s.img[b0:b1, a0:a1] = was * (1 - m) + s.img[b0:b1, a0:a1] * m
        return left, y - size * .75, right - left, bot - y + size
    # ----- people, and what moves by itself
    def _figure(s, p, r, w):
        """one part with its relief: silk in shaded threads, every stitch the colour of its place, along cloth and hair"""
        o = np.asarray(p['outline'], np.float32); n = str(p.get('name', '')); A = Shape(o); flesh = n in ('face', 'hand', 'neck', 'ear', 'leg', 'arm', 'finger', 'thumb'); hair = n in ('hair', 'beard'); big = min(A.w, A.h); O = p['outline']; base = p['colour']
        def tone(x, y):
            x, y = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32)); T, c, _ = r.at(O, x.ravel(), y.ravel(), base); T = np.interp(T, [-1, -.86, -.80, -.62, -.56, -.36, -.30, -.10, .10, .30, .36, .60, .66, 1], [-1, -1, -.76, -.72, -.50, -.46, -.22, 0, 0, .24, .30, .52, .62, .95])[:, None].astype(np.float32); d = c * np.float32([.46, .40, .44]) + np.float32([.10, .03, .03]) * c if flesh else c * np.float32([.26, .28, .36]) + np.float32([.012, .014, .035])
            return np.where(T < 0, c * (1 + T) - d * T, c + (np.float32([1, .965, .87]) - c) * T * (.50 if flesh else .62)).reshape(x.shape + (3,))
        way = lambda x, y: r.at(O, *np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32)))[2]
        if big < 1.2 * w: s.area(A, tone, w=.4 * w, length=big, flat=1, under=.9)
        elif flesh: s.area(A, tone, way, w=.42 * w + .08, length=3.8 * w, cover=3., pad=.35 * w, flat=1., vary=.006, under=.98, shadow=.10, sheen=.14, wild=.03)
        else: s.area(A, tone, way, w=(.46 if hair else .60) * w, length=w * (8 if hair else 4.6), cover=2.4, pad=.6 * w, vary=.03 if hair else .02, under=.96, wild=.03, shadow=.22, sheen=.42 if hair or n == 'shoe' else .24)
        for l, t, wd, col in r.seams(O): c = rgb(base if col is None else col); s.line(l, float(np.clip(wd * .9, .34 * w, .75 * w)), c * (1 + t * .75) if t < 0 else mix(c, '#fff4dc', t), shadow=.08, sheen=.15, alpha=.9)
        D = r.dots(O)
        if D: s.knots([d[0] for d in D], [d[1] for d in D], np.maximum(.5, [d[2] * .8 for d in D]), np.array([d[3] for d in D], np.float32))

    def person(s, parts, w=None):
        """a figure from people.py, sewn part by part from back to front"""
        hgt = np.ptp(np.vstack([np.asarray(p['outline']) for p in parts])[:, 1]); w = w or float(np.clip(hgt / 230, .5, 1.05)); SKIN = ('face', 'hand', 'neck', 'ear', 'leg', 'foot', 'arm', 'cheek')
        for p in parts:                                      # the dark place under what touches the ground
            r = p.get('relief'); t = r.touch(p['outline']) if r is not None and r.fits(p['outline']) else None
            if t is not None: s.shadow(t, 0, 1.6, .5)
        for p in parts:
            r = p.get('relief')
            if r is not None and r.skip: continue
            if r is not None and p.get('name') not in ('eye', 'brow') and r.fits(p['outline']): s._figure(p, r, w); continue
            o = np.asarray(p['outline'], np.float32); n = str(p.get('name', '')); c = rgb(p['colour']); A = Shape(o); skin = n in SKIN; mid = p.get('middle'); al = p.get('along') or 0.; big = min(A.w, A.h)
            if n == 'eye': s.knots([o[:, 0].mean()], [o[:, 1].mean()], max(.45, np.ptp(o[:, 1]) * .42), c, shadow=0, sheen=.1); continue
            if n in ('brow', 'mouth') or big < 1.2 * w: q = o[[o[:, 0].argmin(), o[:, 0].argmax()]] if A.w > A.h else o[[o[:, 1].argmin(), o[:, 1].argmax()]]; m = o.mean(0) * 2 - q.mean(0); s.many(q[:1, 0], q[:1, 1], [m[0]], [m[1]], q[1:, 0], q[1:, 1], float(np.clip(big * .4, .4, .8 * w)), c, shadow=0, sheen=.1); continue
            if n == 'cheek': s.area(A, c, 4, w=.42 * w + .1, length=big, under=.0, shadow=.02, sheen=.15, alpha=.45, flat=1, cover=2.2); continue
            sh = p.get('shade'); S = Shape(np.asarray(sh, np.float32)) if sh is not None and len(sh) > 2 else None; dark = c * .80 + rgb('#8a4a4a') * .06 if skin else mix(c * .56, '#2a3558', .16); soft = (2.6 if skin else 1.1) * w; m = A.light((s.lx, s.ly), .3)
            def tone(x, y, S=S, c=c, dark=dark, A=A, skin=skin, m=m, soft=soft):
                t = np.zeros(np.size(x), np.float32) if S is None else (np.clip(S.edge(x, y) / soft, 0, 1) * S.inside(x, y)).astype(np.float32); q = c * (1 - t[:, None]) + dark * t[:, None]; l = (A.at(m, x, y) - .5) * (1 - t) * (.12 if skin else .42); return q * (1 + l)[:, None]
            if skin: s.area(A, tone, 6 if n in ('face', 'neck', 'ear') else al, w=.44 * w + .1, length=4.6 * w, form=.04, cover=3.6, pad=.35 * w, flat=1., vary=.006, under=.97, shadow=.10, sheen=.16, wild=.02)
            else:
                f = al
                if mid is not None and len(mid) > 6: M = np.asarray(mid, np.float32); g = np.gradient(M, axis=0); g = np.degrees(np.arctan2(g[:, 1], g[:, 0])); f = lambda x, y, M=M, g=g: g[np.hypot(np.asarray(x)[:, None] - M[None, :, 0], np.asarray(y)[:, None] - M[None, :, 1]).argmin(1)]
                hair = n in ('hair', 'beard'); s.area(A, tone, f, w=(.62 if hair or n in ('shoe', 'sole') else .82) * w, length=w * (9 if hair else 7), form=.16, cover=2.8, pad=.6 * w, vary=.04 if hair else .018, under=.92, wild=.03, shadow=.26, sheen=.45 if hair or n == 'shoe' else .3)
            for l in p.get('lines') or []:
                if len(l) > 1: s.line(curve(l) if len(l) < 9 else l, w * (.42 if skin else .6), c * .62 if skin else mix(c * .60, '#2a3558', .15), shadow=.05, sheen=.15, alpha=.8)
    def piece(s, draw, w, h, seed=None):
        """what moves or is tapped: draw(t) sews on an empty sheet t; gives an RGBA picture (0..255) with clear ground and its own shadow"""
        R = []
        for g in (0., 1.):
            t = Sheet(w, h, s.px, s.seed if seed is None else seed, s.night, light=(s.lx, s.ly), fine=max(1, round(s.q / s.px))); t.img[:] = g; draw(t); t.flush(); R.append(cv2.resize(t.img, (int(w * s.px), int(h * s.px)), interpolation=cv2.INTER_AREA))
        a = np.clip(1 - (R[1] - R[0]).mean(2, keepdims=True), 0, 1); c = s._finish(R[0] / np.maximum(a, 1e-3)); return (np.dstack([c, a]) * 255 + .5).clip(0, 255).astype(np.uint8)
    def mirror(s, draw, y, h, part=.8, own='#6f8f99', k=.86):
        """what stands on the water at y given back below it, h points of it: draw(t) sews it again as it stands"""
        t = Sheet(s.w, s.h, 1, s.seed, s.night, light=(s.lx, s.ly)); R = []
        for g in (0., 1.): t.img[:] = g; t.r = np.random.default_rng(s.seed); draw(t); t.flush(); R.append(t.img.copy())
        a = 1 - (R[1] - R[0]).mean(2); im = cv2.blur(R[0] / np.maximum(a, .02)[..., None], (3, 5)); q = t.q; w = 1.25
        for yv in np.arange(y + .6, y + h * part, w * .95):
            d = (yv - y) / part; r = int(np.clip((y - d) * q, 0, im.shape[0] - 1)); on = np.abs(a[r]) > .6; off = 2.2 * math.sin(yv / 3) * d / h + .7 * math.sin(yv / 1.25); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for u, v in zip(e[::2], e[1::2]):
                while u < v:
                    m = min(v, u + s.r.integers(int(6 * q), int(19 * q)))
                    if m - u > 1.5 * q and s.r.random() > d / h * .4: s.one(u / q + off, yv, m / q + off, yv, w, np.clip(im[r, u:m].mean(0) * 1.05, 0, 1.1) * k + s.hour(own) * (1 - k), sheen=.2, arch=.1, shadow=.14, twist=-.3, alpha=.88 - .4 * d / h, raw=True)
                    u = m
    def _finish(s, a):
        a = a * (1.12 if s.night else 1.13); g = a.mean(-1, keepdims=True); a = np.maximum(0, g + (a - g) * 1.06); return np.where(a > .86, .86 + .14 * np.tanh((a - .86) / .14), a)
    def picture(s): s.flush(); return (s._finish(cv2.resize(s.img, (int(s.w * s.px), int(s.h * s.px)), interpolation=cv2.INTER_AREA)) * 255 + .5).clip(0, 255).astype(np.uint8)
    def save(s, path):
        """writes the picture; says its size, stitches and seconds"""
        from PIL import Image
        a = Image.fromarray(s.picture()); a.save(path, **({'quality': 90} if path.endswith(('jpg', 'webp')) else {})); print(f'{path} {a.width} x {a.height}, {s.count} stitches, {time.time() - s.t0:.1f} s', flush=True)
    # ================================================================ sky, land, water
    def sky(s, colours=None, y0=0, y1=None, sewn=True, bend=8, stars=70, w=1.45, quiet=None):
        """from the top down to the horizon y1. sewn: laid silk in long quiet rows; False: dyed linen, the calmest ground for words. At night with stars; quiet = (x0, y0, x1, y1), a place for words without them"""
        y1 = s.h if y1 is None else y1; cs = colours or (['#0f1d3c', '#1b3158', '#38507a'] if s.night else ['#7faac4', '#a9c5cb', '#d3d8cb', '#f2dcb4']); r = np.random.default_rng(s.seed + 7)
        if not sewn: s.cloth(cs, y0, y1)
        else: s.area(box(-20, y0 - 2, s.w + 40, y1 - y0 + 2), lambda x, y: ramp(cs, np.clip((y - y0) / (y1 - y0) + (drift(x / 100, y / 11, 2) - .5) * .11, 0, 1)), 0, 'laid', w, 40, vary=.02, under=.95, warp=lambda u, v: (drift(u / 140 + 9, v / 86) - .5) * bend * 2, sheen=.16, arch=.12, shadow=.15, twist=-.42, raw=True)
        if s.night and stars:
            for x, y, q in zip(r.uniform(6, s.w - 6, stars), y0 + (y1 - y0) * r.random(stars) ** 1.5 * .8, r.random(stars) ** 5):
                if quiet and quiet[0] < x < quiet[2] and quiet[1] < y < quiet[3]: continue
                l = 1. + 2.6 * q
                for a in ((0, PI / 2) if q < .3 else (0, PI / 4, PI / 2, 3 * PI / 4)): s.one(x - math.cos(a) * l, y - math.sin(a) * l, x + math.cos(a) * l, y + math.sin(a) * l, .7, mix('#8fa3cc', '#fff3d0', .3 + .7 * q), raw=True, shadow=0, alpha=.55 + .45 * q)
    def moon(s, x, y, r, full=1., colour='#f6ecca'):
        """full = 1, half = .5, a sickle down to .1"""
        t = np.linspace(-PI / 2, PI / 2, 30); o = ellipse(x, y, r) if full >= 1 else np.vstack([np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), np.stack([x + r * (1 - 2 * full) * np.cos(t[::-1]), y + r * np.sin(t[::-1])], 1)])
        s.area(o, lambda a, b: mix(colour, '#cfc6b0', ease(.55, .75, drift(a / r * 2.2, b / r * 2.2, 2))), 'rim' if full >= 1 else lambda a, b: np.degrees(np.arctan2(b - y, a - x)) + 90, w=.95, raw=True, sheen=.5, shadow=.2)
    def cloud(s, x, y, w, h, kind='heap', seed=1, colours=None, w_=1.):
        """x, y = left end and level base. kind 'heap': a cumulus built of domes; 'veil': long high streaks with cloth between; 'bank': a thin level bar"""
        r = np.random.default_rng(seed); cs = colours or (['#2b3c62', '#44577f', '#6d80a6', '#97a5c2'] if s.night else ['#a3b0c6', '#d3d6dd', '#f7eddf', '#fffaf0'])
        if kind == 'bank':
            for i in range(int(h / (w_ * 1.1))):
                v = (i + .5) / (h / (w_ * 1.1)) * 2 - 1; l = w / 2 * math.sqrt(max(0, 1 - v * v * .9)) * r.uniform(.7, 1.05); q = x + w / 2 - l + r.normal(0, w * .05) + v * w * .06; e = q + 2 * l
                while q < e: m = min(e, q + r.uniform(16, 40)); s.one(q, y + v * h / 2, m + 1.4, y + v * h / 2 + r.normal(0, .2), 1.25 * w_, cs[-2], sheen=.2, arch=.1, shadow=.12, alpha=.9, twist=-.4, raw=True); q = m
            return
        k = float(np.clip(900 / w, 1.5, 4)); W, H = int(w * 1.16 * k), int(h * 1.25 * k); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = xx / k - w * .08, yy / k - h * .16; ox, oy = x - w * .08, y - h * 1.16; at = lambda G, a, b: G[np.clip(((b - oy) * k).astype(int), 0, H - 1), np.clip(((a - ox) * k).astype(int), 0, W - 1)]
        if kind == 'veil':
            f = drift(X / w * 2.6 + seed * 3.1, (Y + X * .10) / h * 5 + drift(X / w * 4, Y / h * 3 + seed) * 1.6, 4); e = np.clip(np.minimum(np.minimum(X, w - X) / w * 4, np.minimum(Y, h - Y) / h * 4), 0, 1); m = (f * (.55 + .45 * e) + .12 * e > .47); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 5), np.uint8)); hs = cv2.GaussianBlur(f, (0, 0), 1.5 * k); gy, gx = np.gradient(hs, 1 / k); t = np.clip(.62 + gy * h * .16 + (f - .6) * 1.1, 0, 1); wv = lambda a, b: np.degrees((drift(a / 55, b / 14 + seed) - .5) * .9 - .10)
            s.area((m * 255, ox, oy, w * 1.16), lambda a, b: ramp(cs, at(t, a, b)), wv, w=1.2 * w_, length=11, cover=2., under=.0, vary=.02, raw=True, sheen=.3, shadow=.3, order=lambda a, b: at(t, a, b) * 40); return
        # domes: a few large ones under an uneven roof line, smaller ones budding from their shoulders toward the light
        D = []; tops = sorted(((r.uniform(.24, .76), r.uniform(.6, 1.)) for _ in range(2 + (w > 1.8 * h))), key=lambda q: -q[1]); tops[0] = (tops[0][0], 1.); roof = lambda u: max(max(t * math.exp(-(abs(u - q) / .20) ** 1.8) for q, t in tops), .30 * math.sin(PI * min(1, max(0, u))) ** .6)
        for u in np.linspace(.07, .93, int(7 + w / h * 1.6)): u += r.normal(0, .015); e = roof(u) * h; R = min(e * .56, h * .30) * r.uniform(.85, 1.1) + h * .03; D.append((u * w, h - e + R, R)); e > .55 * h and D.append((u * w + r.normal(0, R * .3), h - e * .42, R * 1.05))
        for cx, cy, R in list(D):
            for a in r.uniform(-2.7, -.45, 5): D.append((cx + math.cos(a) * R * .72, cy + math.sin(a) * R * .72, R * r.uniform(.34, .58)))
        n1, n2 = drift(X / (h * .2) + seed, Y / (h * .2), 3) - .5, drift(X / (h * .2) + 40, Y / (h * .2) + seed, 3) - .5; X2, Y2 = X + n1 * h * .11, Y + n2 * h * .11; hgt, who = np.full(X.shape, -9., np.float32), np.zeros(X.shape, np.int32)
        for i, (cx, cy, R) in enumerate(D): q = 1 - ((X2 - cx) ** 2 + (Y2 - cy) ** 2) / R ** 2; z = np.where(q > 0, np.sqrt(np.maximum(q, 0)) * R + cy * .55, -9); b = z > hgt; hgt[b] = z[b]; who[b] = i
        base = h * (.97 + .05 * (drift(X / 16, X * 0 + seed) - .5)); m = cv2.morphologyEx(((hgt > -9) & (Y < base)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); z = np.where(m > 0, hgt, hgt[m > 0].min() if m.any() else 0); hs = cv2.GaussianBlur(z, (0, 0), 1.1 * k); gy, gx = np.gradient(hs, 1 / k); nn = np.sqrt(gx ** 2 + gy ** 2 + .8); lum = .5 - (gx * s.lx + gy * s.ly) / nn * .42; big = np.clip(1.0 - Y / h, 0, 1); lum = np.clip(lum * .78 + .30 * big + .02 + (n1 * .10), 0, 1); lum *= 1 - .45 * ease(.62, 1., Y / h); C = np.array(D)[who]; ang = np.arctan2(Y2 - C[..., 1] - C[..., 2] * .45, X2 - C[..., 0]) + PI / 2; low = ease(.45, .95, Y / h) * .85; c2, s2 = np.cos(2 * ang) * (1 - low) + low, np.sin(2 * ang) * (1 - low); c2, s2 = [cv2.GaussianBlur(v, (0, 0), 1.6 * k) for v in (c2, s2)]; ang = np.degrees(.5 * np.arctan2(s2, c2)).astype(np.float32)
        s.area((m * 255, ox, oy, w * 1.16), lambda a, b: ramp([(.12, cs[0]), (.42, cs[1]), (.62, cs[2]), (.86, cs[3])], at(lum, a, b)), lambda a, b: at(ang, a, b), w=.86 * w_, length=8.5, cover=2.8, under=.95, vary=.014, raw=True, wild=.05, sheen=.2, shadow=.15, twist=-.35, order=lambda a, b: at(lum, a, b) * h * .6)
    def hills(s, y, h=None, place=None, ridges=None, colours=None, haze=None, far=9000, when=(235, 24), lift=1.5, seed=1, x0=0, x1=None):
        """y = foot of the hills. place = (lat, lon, first, last compass direction): the true hills from there; else ridges = [(line, metres away), ...]; else hills are made up, h points high. colours = low, middle, high, rock. haze = colour of the distance, far = metres until things are mostly haze"""
        x1 = s.w if x1 is None else x1; cs = colours or ['#7d8c4a', '#b98a48', '#8a5a40', '#8d8a90']; hz = haze or ('#53688f' if s.night else '#bcc0cc'); k = 1.5; W = int((x1 - x0) * k) + 2; r = np.random.default_rng(seed)
        if place:
            p = panorama(*place, step=max(.02, (place[3] - place[2]) / W)); q = (x1 - x0) / (p.az[-1] - p.az[0]) * lift; top = p.el[0] * q; H = int(top * k) + 2; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = xx / W * (len(p.az) - 1); ro = (p.el[0] - (top - yy / k) / q) / p.step; M = np.isfinite(p.dist).astype(np.float32); g = lambda a, i=cv2.INTER_LINEAR: cv2.remap(np.nan_to_num(a).astype(np.float32), c.astype(np.float32), ro.astype(np.float32), i, borderMode=cv2.BORDER_REPLICATE)
            m = g(M) > .5; d = np.where(m, g(p.dist, cv2.INTER_NEAREST), 1e9); z = g(p.height) - p.ground; a = np.radians(np.interp(xx[0], [0, W], [p.az[0], p.az[-1]]))[None]; E, S = g(p.gx), g(p.gy); sx, sf = E * np.cos(a) + S * np.sin(a), E * np.sin(a) - S * np.cos(a); lum = np.clip(g(p.light(*when)) * 1.15 - .05, 0, 1); zz = np.clip(z / max(120, np.percentile(z[m], 97)), 0, 1)
        else:
            h = h or 90; H = int(h * k) + 4; top = h; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d, z = np.full((H, W), 1e9, np.float32), np.zeros((H, W), np.float32); sx, sf = np.zeros((H, W), np.float32), np.full((H, W), .45, np.float32); X = xx / k + x0
            if ridges is None:
                u = np.linspace(x0, x1, 90); ridges = [(np.stack([u, y - h * (1 - .26 * i) * (.35 + .62 * drift(u / (75 + 25 * i) + seed * 7.3 + i * 11, u * 0 + i, 3) ** 1.3)], 1), 9000 / (1 + 1.6 * i)) for i in range(3)]
            for i, (ln, dd) in enumerate(ridges): t = np.interp(X[0], ln[:, 0], ln[:, 1]) - (y - h); dy = yy / k - t; on = dy >= 0; gl = drift((X + (drift(X / 30, yy / 40) - .5) * 26 + dy * .35 * math.copysign(1, r.normal())) / 26 + i * 9 + seed, dy / 70, 2); d[on] = dd; z[on] = (np.clip(1 - dy / (h * .8), 0, 1))[on]; sx[on] = (np.gradient(gl, axis=1) * k * 8 - np.gradient(t) * k * .5)[on]
            m = d < 1e8; zz = z; lum = np.clip(.58 + sx * s.lx * .8 * -1 * -1, .05, 1)
        at = lambda G, a, b: G[np.clip(((b - y + top) * k).astype(int), 0, H - 1), np.clip(((a - x0) * k).astype(int), 0, W - 1)]
        def tone(a, b): n = drift(a / 9, b / 4.4, 2); zq = at(zz, a, b); q = ramp([(0, cs[0]), (.4, cs[1]), (.85, cs[2])], np.clip(zq + (drift(a / 30 + 7, b / 13, 2) - .5) * .8, 0, 1)); q = mix(q, cs[-1] if len(cs) < 4 else cs[3], ease(.60, .74, n) * ease(.45, .8, zq)); l = at(lum, a, b) + (n - .5) * .25; q = q * (.50 + .72 * l)[:, None]; q = mix(q, '#45547e', .45 * np.clip(.62 - l, 0, 1)); f = 1 - np.exp(-np.maximum(0, at(d, a, b) - 900) / far); q = s.hour(q, a, b) if s.night else q; return mix(q, hz, f * .92)
        turn = lambda a, b: np.degrees(np.arctan2(np.abs(at(sfb, a, b)) + .14, np.clip(-at(sxb, a, b) * 1.5, -1, 1) + (drift(a / 13, b / 10) - .5) * .25)); sxb, sfb = cv2.GaussianBlur(sx, (0, 0), 1.6), cv2.GaussianBlur(sf, (0, 0), 1.6); ds = d[m]; cut = np.unique(np.quantile(ds, [0, .25, .5, .75, 1])) if place else np.array(sorted({float(q[1]) for q in ridges}) + [1e8]) - 1
        for i in range(len(cut) - 2, -1, -1):
            mm = (d >= cut[i]) & (d <= cut[i + 1] if i == len(cut) - 2 else d < cut[i + 1]) & m; near = 1 - i / max(1, len(cut) - 1)
            if mm.sum() < 30: continue
            s.area((mm.astype(np.uint8) * 255, x0, y - top, W / k), tone, turn, w=.78 + .42 * near, length=5.5 + 5 * near, cover=2.3, wild=.13, sheen=.3, raw=True); tp = np.argmax(mm, 0) / k; has = np.flatnonzero(mm.any(0))[::3]
            if len(has) > 6:
                q = np.stack([has / k + x0, tp[has] + y - top + .3], 1)
                for seg in np.split(q, np.nonzero(np.hypot(*np.diff(q, axis=0).T) > 9)[0] + 1):
                    if len(seg) > 5: c = tone(*seg[len(seg) // 2][:, None])[0]; s.line(seg, .7 + .4 * near, mix(c, '#ffe9c0' if not s.night else '#8094bd', .22), raw=True, shadow=.25)
    def ground(s, shape, colours=('#8c8a3e', '#5b6a36'), size=9, **k):
        """grass land, earth, sand, snow, a floor: short level stitches, paler and yellower far away, mown and lying in soft patches. shape or (y0, y1)"""
        shape = box(-8, shape[0], s.w + 16, shape[1] - shape[0]) if len(shape) == 2 and np.ndim(shape[0]) == 0 else shape; A = Shape(shape); y0, hh = A.box[1], A.box[3]; cs = list(colours); patch = lambda x, y: drift(x / 62, (y - y0) / (5 + hh * .10), 3); return s.area(A, lambda x, y: mix(ramp(cs, np.clip(drift(x / (4 + size), y / 3.2, 2) * .7 - .1 + 1.5 * (patch(x, y) - .36), 0, 1)), '#e4dca8', .34 * np.exp(-(y - y0) / (hh * .22)) + .16 * ease(.52, .75, 1 - patch(x, y))), lambda x, y: (drift(x / 30, y / 8) - .5) * 22, length=size, cover=2.5, **k)
    def grass(s, x0, x1, y, h, colours=('#4c5f2e', '#7f8f3e', '#bdb45c'), thick=1., seed=1, w=1.):
        """standing blades from x0 to x1, foot at y (number or f(x)), h high"""
        r = np.random.default_rng(seed); n = int((x1 - x0) * 1.3 * thick); x = r.uniform(x0, x1, n); f = np.array([y(q) for q in x]) if callable(y) else np.full(n, float(y)); f = f + r.uniform(-.08, .12, n) * h; i = np.argsort(f); x, f = x[i], f[i]; l = h * r.uniform(.45, 1.1, n); a = r.normal(0, .28, n) + .25 * np.sin(x / 13); s.many(x, f, x + a * l * .25, f - l * .6, x + a * l, f - l, w * r.uniform(.7, 1.1, n), ramp(list(colours), np.clip(r.normal(.5, .27, n), 0, 1)))
    def water(s, shape, hor, colours=('#7f9aa3', '#4d7480', '#36707f', '#548c8c'), own=(.10, .72), clear=None, ripple=1., w=1.42, glints=0, sun_x=None):
        """long flat stitches that ask what stands above them: call it when all above the line hor (number or f(x)) is sewn. own = share of the water's own colour, far and near. clear(x, y) = how thick the thread lies, under 1 one sees the bottom sewn before. glints = how many lights of the sun, under sun_x"""
        s.flush(); A = Shape(shape); H = lambda x: hor(x) if callable(hor) else hor; ym = float(np.max(H(np.linspace(0, s.w, 40)))) ; up = cv2.GaussianBlur(cv2.resize(s.img[:int((ym + 2) * s.q)], (int(s.w * 2), int((ym + 2) * 2)), interpolation=cv2.INTER_AREA), (0, 0), 1.5); y0, hh = A.box[1], A.box[3]; clear = clear or (lambda x, y: 1.); nt = s.hour
        def col(x, y): h = H(x); d = np.maximum(0, y - h); wob = (drift(x / 50 + 3, y / 2.3 + 2) - .5) * (1.4 + d * .075) * ripple * 1. + (drift(x / 13, y) - .5) * (.4 + d * .03) * ripple; dy = (drift(x / 57 + 70, y / 3) - .5) * (1.4 + d * .2) * ripple; sy = np.clip((h - 1.3 - d - dy) * 2, 0, up.shape[0] - 1).astype(int); q = up[sy, np.clip((x + wob * 1.4) * 2, 0, up.shape[1] - 1).astype(int)]; t = (y - y0) / hh; f = own[0] + (own[1] - own[0]) * ease(.12, .86, t + (drift(x / 70, y / 5.3) - .5) * .16); return q * (1 - f)[:, None] + nt(ramp(list(colours), np.clip(t, 0, 1)), x, y) * f[:, None]
        s.area(A, col, 0, 'laid', w, 40, vary=.02, under=0, raw=True, warp=lambda u, v: (drift(u / 63 + 5, v / 20) - .5) * 2.4, sheen=.22, arch=.1, twist=-.3, shadow=lambda x, y: .22 * np.asarray(clear(x, y)), alpha=lambda x, y: np.asarray(clear(x, y)))
        for _ in range(glints): t = s.r.random() ** 1.2; yy = y0 + 8 + hh * .5 * t; x = s.r.normal(s.w * .7 if sun_x is None else sun_x, 12 + 38 * t); l = s.r.uniform(2.2, 7) * (.7 + t); s.one(x - l, yy, x + l, yy, 1.2, '#dfe6f4' if s.night else '#ffe9bd', sheen=.7, arch=.1, shadow=.1, alpha=.9, raw=True)
    def bar(s, x0, y0, x1, y1, w, colour, t=1., **k):
        """a straight beam, frame or edge from point to point, w wide, in short stitches across"""
        s.shadow(band([(x0, y0), (x1, y1)], [w] * 2), 1.6, 1.4, .4); return s.satin(*sides(spread([(x0, y0), (x1, y1)], 24), [w] * 24), t, colour, **k)
    def ring(s, x, y, r, colour='#f3efe2', w=1.1, flat=.24, seed=0):
        """a ring on the water where something fell or a fish rose"""
        q_ = np.random.default_rng(seed)
        for q, dy, dark in ((1., -w * .9, 1), (1., 0, 0), (.6, -w * .8, 1), (.6, 0, 0), (.24, 0, 0)):
            a = q_.uniform(0, 6); e = a + 6.2
            while a < e:
                l = q_.uniform(.35, 1.); near = .5 + .5 * math.sin(a + l / 2); t = np.linspace(a, min(a + l, e), 7)
                if q_.random() < .55 + .5 * near: s.line(np.stack([x + np.cos(t) * r * q, y + dy + np.sin(t) * r * flat * q], 1), w * (.65 + .5 * near) * (.85 if q < 1 else 1), '#2c4f5c' if dark else mix('#a9c6ca', colour, near), shadow=.12, alpha=.6 if dark else .92)
                a += l + q_.uniform(.03, .2)
    # ================================================================ trees and plants
    def limb(s, p, w0, w1, colours=('#2f2622', '#5a463a', '#92745a'), w=1.):
        """a trunk, a bough, a rope: rows of stem stitch side by side, light on one side"""
        p = np.asarray(p, np.float32); p = curve(p, 6) if len(p) < 9 else p; n = max(1, int(round(w0 / (w * .8)))); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; o = np.stack([-d[:, 1], d[:, 0]], 1); o = o * (1 if (o @ [s.lx, s.ly]).mean() > 0 else -1); ww = np.linspace(w0, w1, len(p))[:, None]
        for i in range(n): f = (i + .5) / n - .5 if n > 1 else 0; s.line(p + o * ww * f, [w, max(.55, w * (.8 if n > 1 else w1 / max(w0, .1)))] if n > 1 else [max(.6, w0), max(.5, w1)], ramp(list(colours), (i + .5) / n), 'stem', sheen=.25)
    def tuft(s, x, y, r_, colours, n=None, L=3., w=1., flat=.8, seed=1, turn=None, spread_=1.4):
        """a bunch of leaves or needles: small stitches falling outward, dark ones first, lit ones last on the side of the light"""
        r = np.random.default_rng(seed); n = n or int(max(24, r_ * r_ / (w * w) * 1.4)); a = r.uniform(0, 2 * PI, n); q = np.sqrt(r.random(n)) * r_; dx, dy = np.cos(a) * q, np.sin(a) * q * flat; t = np.clip(.46 + (dx * s.lx * .5 + dy / flat * s.ly * .7) / r_ * .72 + r.normal(0, .14, n), 0, 1); i = np.argsort(t + r.normal(0, .1, n)); dx, dy, t = dx[i], dy[i], t[i]; g = (np.arctan2(dy + r_ * .22, dx) if turn is None else turn(dx, dy)) + r.normal(0, .42 * spread_, n); l = L * r.uniform(.6, 1.25, n) / 2; X, Y = x + dx, y + dy; s.many(X - np.cos(g) * l, Y - np.sin(g) * l, X + np.sin(g) * l * .12, Y - np.cos(g) * l * .12, X + np.cos(g) * l, Y + np.sin(g) * l, w * r.uniform(.8, 1.15, n), ramp(list(colours), t) * (1 + r.normal(0, .06, n))[:, None], shadow=.5)
    TREES = {'oak': ['#4a2f22', '#7d4a24', '#b06f2c', '#d9a044', '#f0c468'], 'summer': ['#22382a', '#3a5a34', '#628042', '#98a855', '#c9cf80'], 'birch': ['#8a6420', '#c08c2a', '#e6b83c', '#f7dc7a'], 'poplar': ['#2f4a2c', '#577a38', '#8fa648', '#cfd078'], 'blossom': ['#a8647a', '#d493a4', '#f2c6ca', '#fff0ea'], 'spruce': ['#12282a', '#1f3f38', '#3c6048', '#7c8e58'], 'larch': ['#7a4c1c', '#b5792a', '#e0ab42', '#f8d880'], 'pine': ['#16302c', '#28483a', '#4a6a44', '#8a9a58'], 'cypress': ['#14261f', '#24402f', '#40603c', '#6f8450']}
    def tree(s, kind, x, y, h, colours=None, seed=1, wide=1.):
        """x, y = foot of the trunk. kinds: oak and summer and blossom (round heads on boughs), birch, poplar, cypress, spruce, larch, pine. colours = leaves from shade to light"""
        r = np.random.default_rng(seed * 77 + 5); cs = [rgb(c) for c in (colours or s.TREES[kind])]; w = float(np.clip(h / 85, .62, 1.35))
        if kind in ('spruce', 'larch'):
            sp = kind == 'spruce'; wd, drop, gap = .40 * wide, .35 if sp else .12, 0 if sp else .2; lean = r.normal(0, .012) * h; s.limb([(x, y), (x + lean / 2, y - h / 2), (x + lean, y - h)], max(w * 1.2, h * .03), w * .7, ('#33261f', '#5d4433', '#8d6a4c'), w * .8); v, S = .03, []
            while v < .93:
                S += [(v + r.normal(0, .008), q, h * wd * v ** .85 * r.uniform(.72, 1.18) * .62 + w) for q in (-1, 1) if r.random() >= gap] + ([(v, r.choice([-1, 1]) * .35, h * wd * v ** .85 * .5)] if v > .1 else []); v += (.021 + .02 * r.random()) * (1 + gap)
            for v, q, l in S:
                px, py = x + lean * (1 - v), y - h * (1 - v); b = curve([(px, py), (px + q * l * .5, py + l * drop * .35), (px + q * l, py + l * drop * (1. if sp else .4) - l * .06)], 5); p = spread(b, max(3, int(l / w))); n = len(p); t = np.linspace(0, 1, n)
                for o in range(2): L = w * r.uniform(1.6, 3.2, n) * (1.15 - .5 * t); a = PI / 2 - np.sign(q) * r.uniform(.25, .95, n); X, Y = p[:, 0] + r.normal(0, w * .3, n), p[:, 1] - o * w * .8; s.many(X, Y, X + np.cos(a) * L * .5, Y + np.sin(a) * L * .55, X + np.cos(a) * L, Y + np.sin(a) * L, w, ramp(cs, np.clip(.18 + .32 * t + .16 * (q * s.lx > 0) + .2 * o + r.normal(0, .11, n), 0, 1)), sheen=.35, shadow=.5)
        elif kind == 'birch':
            lean = r.normal(0, .05) * h; T = curve([(x, y), (x + lean * .3, y - h * .35), (x + lean * .7, y - h * .7), (x + lean, y - h * .97)], 12); B = []
            for i in range(20): t = r.uniform(.28, .97); q = T[int(t * (len(T) - 1))]; g = 1 if i % 2 else -1; l = h * .3 * wide * (1.08 - t) ** .6 * r.uniform(.6, 1.15); B.append(curve([q, (q[0] + g * l * .5, q[1] - l * .55), (q[0] + g * l * .95, q[1] - l * .25), (q[0] + g * l * 1.12, q[1] + l * r.uniform(.3, .75))]))
            for i in r.permutation(20):
                b = B[i]; s.line(b, w * .55, '#5c4238', shadow=.2); p = spread(b, max(6, int(length(b) / (w * 1.5)))); n = len(p) * 4; j = r.integers(len(p) // 5, len(p), n); X, Y = p[j, 0] + r.normal(0, w * 2.6, n), p[j, 1] + np.abs(r.normal(0, w * 4.2, n)) - w * 2; t = np.clip(.42 + (X - x) * s.lx / h * .9 + (y - h * .55 - Y) / h * .6 + r.normal(0, .22, n), 0, 1); a = PI / 2 + r.normal(0, .5, n); l = w * r.uniform(.8, 1.5, n); k = np.argsort(t); s.many((X - np.cos(a) * l)[k], (Y - np.sin(a) * l)[k], X[k], Y[k], (X + np.cos(a) * l)[k], (Y + np.sin(a) * l)[k], w * 1.05, ramp(cs, t[k]), shadow=.45)
                if i == 6:
                    q = max(1.2, min(h * .034, 1.6 + h * .014)); a, d = sides(T, [q, q * .8, q * .3]); s.satin(a, d, w * .9, '#efe8dc', sheen=.35)
                    for t in r.uniform(.02, .75, int(h / 5)): c = T[int(t * (len(T) - 1))]; e = q * (.5 - t * .3); f = r.choice([-1, 1]); s.one(c[0] - e * f, c[1], c[0] + e * f * r.uniform(-.2, .7), c[1] + w * .3, w * .8, '#3a302c', shadow=.1)
        elif kind in ('poplar', 'cypress'):
            s.limb([(x, y), (x, y - h * .5)], h * .03, h * .015, w=w); n = int(26 * wide + h / 8)
            for t in np.sort(r.uniform(0, 1, n)): q = math.sin(PI * min(1, .12 + t * .86)) ** .7; R = h * (.055 if kind == 'cypress' else .07) * (.5 + .6 * q) * wide; s.tuft(x + r.normal(0, .4) * h * .07 * q * wide, y - h * (.09 + .86 * t), R, cs, L=w * 2.8, w=w * .95, flat=1.5, seed=int(r.integers(1e6)), turn=lambda dx, dy: -PI / 2 + dx / R * .5)
        elif kind == 'pine':
            T = curve([(x, y), (x + r.normal(0, .02) * h, y - h * .3), (x + r.normal(.02, .03) * h, y - h * .62), (x + r.normal(0, .04) * h, y - h * .9)], 12); n = len(T); fox = ('#7a3f26', '#b9683a', '#eaa066'); s.limb(T[:n // 2 + 1], h * .045, h * .036, ('#3a2a26', '#6e4e40', '#a07658'), w); s.limb(T[n // 2:], h * .036, h * .014, fox, w); P = [(T[-1][0], T[-1][1] - h * .02, h * .15)]
            for i, t in enumerate((.52, .62, .7, .78, .86, .93)): q = T[int(t * (n - 1))]; g = 1 if (i + seed) % 2 else -1; l = h * wide * r.uniform(.14, .27) * (1.35 - t * .5); e = (q[0] + g * l, q[1] - l * r.uniform(.15, .5)); s.limb([q, (q[0] + g * l * .5, q[1] - l * .02), e], h * .015, h * .008, fox, w * .8); P += [(e[0], e[1] - h * .012, h * r.uniform(.09, .14)), (q[0] + g * l * .5, q[1] - l * .22, h * r.uniform(.07, .1))]
            for px, py, R in sorted(P, key=lambda p: -p[1]): s.tuft(px, py, R, cs, int(R * R / (w * w) * 1.1), w * 3.6, w * .9, .42, int(r.integers(1e6)), lambda dx, dy: np.arctan2(-R * .5 - np.abs(dy), dx * 1.3), 1.)
        else:
            E, bark = [], ('#2f2622', '#5a463a', '#92745a')
            def grow(px, py, a, l, wd, lev):
                aa = a + np.r_[0, np.cumsum(r.normal(0, .1, 6))]; p = np.cumsum(np.vstack([[px, py], np.stack([np.cos(aa), np.sin(aa)], 1) * l / 7]), 0); s.limb(p, wd, wd * .66, bark, w * .9); q = p[-1]
                if lev == 0 or wd < .7: E.append(q); return
                m = 3 if lev > 1 else 2
                for j in range(m): grow(*q, a * .82 - PI / 2 * .18 + (j - (m - 1) / 2) * r.uniform(.55, .85) + r.normal(0, .1), l * r.uniform(.6, .82), wd * .62, lev - 1)
                if lev > 1: grow(*p[4], a + r.choice([-1, 1]) * r.uniform(.8, 1.1), l * .6, wd * .4, lev - 2)
            grow(x, y, -PI / 2 + r.normal(0, .05), h * .27, h * .075, 3); cx, cy = x, y - h * .62; B = [(*e, h * r.uniform(.085, .125)) for e in E]
            for _ in range(int(26 * wide)): a, q = r.uniform(0, 2 * PI), r.random() ** .5; B.append((cx + math.cos(a) * q * h * .43 * wide, cy + math.sin(a) * q * h * (.33 if math.sin(a) < 0 else .25), h * r.uniform(.08, .125)))
            for bx, by, R in sorted(B, key=lambda b: -b[1] * .5 + r.normal(0, h * .08)): g = np.clip(.5 + (bx - cx) / (h * .45 * wide) * s.lx * .24 + (by - cy) / (h * .33) * s.ly * .3, 0, 1); s.tuft(bx, by, R, [mix(q, cs[0], .55 * (1 - g)) for q in cs], int(max(30, R * R / (w * w) * 1.5)), w * 2.5, w * .92, .74, int(r.integers(1e6)), None, 1.5)
    def woods(s, x0, x1, y, h, kinds=('oak', 'birch', 'summer', 'spruce', 'larch', 'oak'), haze=None, k=.3, thick=1., seed=1, w=.8):
        """a wood in the distance: small trees crowded behind one another, the further rows paler. y, h numbers or f(x)"""
        r = np.random.default_rng(seed); Y, Hh = (y if callable(y) else lambda x: y), (h if callable(h) else lambda x: h * (.8 + .4 * float(drift(x / 30, seed)))); hz = haze or '#8f93a4'
        for row in range(3):
            x = x0
            while x < x1:
                n = kinds[r.integers(len(kinds))]; H = Hh(x) * (1.15 - .28 * row) * r.uniform(.6, 1.12); by = Y(x) - (2 - row) * Hh(x) * .16; cs = [mix(q, hz, k * (1 - row * .3)) for q in s.TREES[n]]; cs = [mix(q, '#8f4a34', .5) for q in cs] if n == 'oak' and r.random() < .35 else cs
                if n not in ('spruce', 'larch', 'cypress', 'poplar'):
                    for j in range(5): s.tuft(x + r.normal(0, H * .18), by - H * .22 - r.random() * H * .5, H * .36 * r.uniform(.5, .75), cs, L=w * 2.3, w=w, flat=.85, seed=int(r.integers(1e6)), spread_=1.6, n=int(max(16, (H * .23 / w) ** 2 * .9)))
                else:
                    m = int(H / (w * 1.25)); t = np.linspace(.02, 1, m) ** .9
                    for g in (-1, 1): l = (H * .16 * t + w) * r.uniform(.55, 1.6, m); X = np.full(m, x, np.float32); V = by - H * (1 - t); s.many(X, V, X + g * l * .5, V + l * .4, X + g * l, V + l * r.uniform(.5, .95, m), w * 1.15, ramp(cs, np.clip(.3 + .25 * (g * s.lx > 0) + r.normal(0, .16, m), 0, 1)), sheen=.3)
                x += Hh(x) * r.uniform(.22, .5) / thick
    def leaf(s, x, y, a, L, B, colour, w=.9, gap=.86, vein=None, **k):
        """a leaf or a feather in fishbone stitch: foot at x, y, pointing to a (degrees), L long, B broad; the half towards the light is lighter"""
        t0 = math.radians(a); ca, sa = math.cos(t0), math.sin(t0); n = max(3, int(L / (w * gap))); t = np.linspace(.04, .98, n); h = B * np.sin(PI * t ** .8) ** .8 / 2; sp = .22 * L; cs = colour if isinstance(colour, list) else [lit(colour, .78), mix(colour, '#fff0c4', .22)]
        for g in (-1, 1):
            c = cs[-1] if (-sa * s.lx + ca * s.ly) * g > 0 else cs[0]; u0, u1, v0, v1 = t * L - sp * .4, t * L + sp * .35 * np.sin(PI * t), np.full(n, -.25 * w * g), g * h; um = u0 * .45 + u1 * .55; s.many(x + u0 * ca - v0 * sa, y + u0 * sa + v0 * ca, x + um * ca - v1 * .6 * sa, y + um * sa + v1 * .6 * ca, x + u1 * ca - v1 * sa, y + u1 * sa + v1 * ca, w, rgb(c) * (1 + s.r.normal(0, .045, n))[:, None], **{'sheen': .5, 'shadow': .36, **k})
        if vein is not None: s.line([(x, y), (x + ca * L * .92, y + sa * L * .92)], w * .6, vein, shadow=.1)
    def flower(s, x, y, r_, petals=5, colour='#fbf3ea', heart='#d9a92e', side=0., stamens=14, seed=1, tip=None, w=.8, turn=None):
        """an open flower: petals in long stitch from the rim inwards, stamens with a knot on each. side 0 seen from the front .. .8 from the side"""
        r = np.random.default_rng(seed); a0 = r.uniform(0, 360) if turn is None else turn; q = math.radians(r.uniform(0, 360)); sq = 1 - side; tilt = lambda p: (np.asarray(p, np.float32) - [x, y]) @ np.float32([[1, 0], [0, 1]]) * [1, sq] + [x, y]; col = [rgb(c) for c in (colour if isinstance(colour, list) else [mix(lit(colour, .66), '#8fa07a', .35), lit(colour, .93), mix(colour, '#ffffff', .6)])]
        for i in r.permutation(petals):
            a = math.radians(a0 + i * 360 / petals + r.normal(0, 4)); R = r_ * r.uniform(.9, 1.06); B = R * min(1.05, 5.2 / petals) * .43; u = np.float32([(0, .05), (.35, .42), (.72, .98), (.93, .62), (1., .10), (.95, -.55), (.70, -1.), (.35, -.44)]) * [R, B]; s.shadow(tilt(curve(np.stack([x + u[:, 0] * math.cos(a) - u[:, 1] * math.sin(a), y + u[:, 0] * math.sin(a) + u[:, 1] * math.cos(a)], 1), 6, True)), r_ * .05, r_ * .05, .38); p = np.stack([x + u[:, 0] * math.cos(a) - u[:, 1] * math.sin(a), y + u[:, 0] * math.sin(a) + u[:, 1] * math.cos(a)], 1); P = Shape(tilt(curve(p, 6, True)))
            s.area(P, lambda X, Y: ramp(col if tip is None else [*col, tip], np.clip(.02 + np.hypot(X - x, (Y - y) / sq) / R * .95 - .5 * np.exp(-P.edge(X, Y) / (R * .045)) + (drift(X / 3, Y / 3) - .5) * .3 + (math.cos(a) * s.lx + math.sin(a) * s.ly) * .14, 0, 1)), lambda X, Y: np.degrees(np.arctan2((Y - y), X - x)), w=w, length=r_ * .5, cover=2.8, pad=.7, vary=.02, shadow=.24, sheen=.4)
        if stamens:
            a = r.uniform(0, 2 * PI, stamens); l = r_ * r.uniform(.28, .62, stamens); ex, ey = x + np.cos(a) * l, y + np.sin(a) * l * sq - r_ * .1 * side; s.many(np.full(stamens, x), np.full(stamens, y), (x + ex) / 2, (y + ey) / 2 - .4, ex, ey, .38, mix(heart, '#fff6d8', .5), shadow=.3); s.knots(ex, ey, r_ * .055 + .25, mix(heart, '#a85a1c', .35))
        s.knots(x + r.normal(0, r_ * .05, 5), y + r.normal(0, r_ * .05 * sq, 5), r_ * .07 + .3, mix(heart, '#8a9a3c', .5))
    def bud(s, x, y, r_, a=-90, colours=('#a9b48c', '#f3ecdc', '#fffdf6'), cup='#6f8248'):
        """a closed flower on its little stalk; a = where it points"""
        q = math.radians(a); d = np.float32([math.cos(q), math.sin(q)]); e = np.float32([x, y]); f = e - d * r_ * 2.6; s.line([f, e], .9, cup); s.area(ellipse(*(e + d * r_ * .5), r_ * 1.1, r_ * .9, a), list(colours), a, w=min(.8, r_ * .25), pad=.6); [s.leaf(*(e - d * r_ * .55), a + g, r_ * 1.2, r_ * .6, cup, w=.6) for g in (-32, 0, 32)]
    def branch(s, points, w0, w1, colours=('#2e2523', '#5d4a40', '#9a8068'), twigs=5, leaves=0, leafs=('#4f6a32', '#a3b356'), size=12, seed=1):
        """a bough through points, thick to thin, knotted, with twigs and leaves; gives [(x, y, degrees), ...], the places where flowers, buds or fruit may sit"""
        r = np.random.default_rng(seed); p = curve(points, 10) if len(points) < 12 else np.asarray(points, np.float32); d = np.gradient(p, axis=0); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); at = lambda t: int(t * (len(p) - 1)); out, T = [], []
        for i in range(twigs):
            j = at((i + r.uniform(.3, .9)) / max(1, twigs)); g = 1 if (i + seed) % 2 else -1; q, b = p[j], math.radians(a[j] + g * r.uniform(28, 62)); l = size * r.uniform(1.3, 2.6); e = q + l * np.float32([math.cos(b), math.sin(b)]); m = (q + e) / 2 + r.normal(0, l * .08, 2); s.limb([q, m, e], max(.9, w1 * .8), .7, colours, .8); T += [(*e, math.degrees(b)), (*m, math.degrees(b) + 40 * g)]
        s.limb(p, w0, w1, colours, 1.1)
        for j in r.integers(0, len(p), int(length(p) / 26)): s.knots([p[j, 0]], [p[j, 1]], w0 * .16 + .5, colours[1])
        out = [(*p[at(t)], a[at(t)] + r.choice([-70, 70])) for t in np.linspace(.06, .98, max(3, int(length(p) / (size * 1.5))))] + T
        for i in range(leaves): q = out[r.integers(len(out))]; s.leaf(q[0], q[1], q[2] + r.normal(0, 25), size * r.uniform(.8, 1.4), size * .5, [rgb(leafs[0]), rgb(leafs[1])], vein='#d6d59a')
        return out
    def plant(s, kind, x, y, h, colours=None, seed=1):
        """herbs and house plants, foot at x, y: basil, rosemary, chives, thyme, mint, fern, geranium, lavender"""
        r = np.random.default_rng(seed); g = colours or {'basil': ['#2f5a2c', '#79a544'], 'rosemary': ['#38564a', '#93a98a'], 'chives': ['#3a6a38', '#8fb75a'], 'thyme': ['#46603c', '#a3b06c'], 'mint': ['#2c6145', '#86b780'], 'fern': ['#2f5c34', '#8db350'], 'geranium': ['#3c6436', '#94ad58'], 'lavender': ['#5c7460', '#a3b29a']}[kind]; g = [rgb(c) for c in g]; stem = mix(g[0], '#6b5a34', .35); n = {'chives': 34, 'rosemary': 13, 'thyme': 20, 'lavender': 16}.get(kind, 9); S = []
        for i in range(n): f = (i + .5) / n * 2 - 1; l = h * r.uniform(.62, 1.) * (1 - .22 * abs(f)); o = f * h * {'chives': .34, 'rosemary': .34, 'lavender': .4}.get(kind, .42) + r.normal(0, h * .03); S.append(curve([(x + f * h * .13, y), (x + f * h * .15 + o * .22, y - l * .5), (x + f * h * .1 + o, y - l * (1 - .1 * abs(f)))], 9))
        for i in r.permutation(n):
            p = S[i]; t0 = r.uniform(.75, 1.15); c = [lit(q, t0) for q in g]
            if kind == 'chives':
                s.line(p, [1.5, 1.4, .6], mix(c[0], c[1], r.random()), 'split', sheen=.5)
                if r.random() < .16: s.tuft(*p[-1], h * .055, ['#6d4a86', '#a77bb8', '#e0bfe0'], L=2.4, w=.7, flat=.9, seed=int(r.integers(1e6)))
                continue
            s.line(p, [1.3, .7], stem, 'stem'); L = length(p); step = {'rosemary': 1.7, 'thyme': 3.2, 'fern': 2.6, 'lavender': 3.4}.get(kind, h * .115); m = max(3, int(L * (.86 if kind != 'geranium' else .5) / step)); q = spread(p, m * 6); d = np.degrees(np.arctan2(*np.gradient(q, axis=0).T[::-1]))
            for j in range(m):
                u = 1 - j / m * .86; k = int(u * (len(q) - 1)); b, a = q[k], d[k]
                if kind in ('basil', 'mint'):
                    z = h * (.13 + .13 * (1 - u) ** .5) * r.uniform(.8, 1.15)
                    for e in (-1, 1): s.leaf(*b, a + e * r.uniform(38, 78) * (.35 + (1 - u) * 1.6 if j == 0 else 1), z, z * (.62 if kind == 'basil' else .5), c, vein=mix(c[1], '#e9efb0', .4))
                elif kind in ('rosemary', 'lavender'):
                    z = (h * .10 if kind == 'rosemary' else h * .13) * r.uniform(.7, 1.1); e = np.array([-1, 1, -.5, .5]); v = np.radians(a + e * r.uniform(30, 58, 4)); s.many(np.full(4, b[0]), np.full(4, b[1]), b[0] + np.cos(v) * z * .5, b[1] + np.sin(v) * z * .5 - .3, b[0] + np.cos(v) * z, b[1] + np.sin(v) * z, .85, np.array([mix(c[0], c[1], w) for w in r.random(4)]))
                    if kind == 'lavender' and u > .72: s.knots(b[0] + r.normal(0, .8, 3), b[1] + r.normal(0, .8, 3), 1.2, mix('#5c4a94', '#b79ad8', r.random()))
                elif kind == 'thyme':
                    for e in (-1, 1): s.leaf(*b, a + e * 58, h * .055, h * .035, c, w=.7)
                elif kind == 'fern':
                    for e in (-1, 1): s.leaf(*b, a + e * (62 - 18 * (1 - u)), h * .26 * math.sin(PI * min(1, (1 - u) * .9 + .1)) + 1.2, h * .045 + .8, c, w=.75)
                else:
                    z = h * .16 * r.uniform(.8, 1.2); cx, cy = b[0] + r.normal(0, h * .1), b[1] + r.normal(0, h * .05); t = np.linspace(0, 2 * PI, 40, endpoint=False); s.area(np.stack([cx + np.cos(t) * z * (1 + .1 * np.sin(6 * t)), cy + np.sin(t) * z * .8 * (1 + .1 * np.sin(6 * t))], 1), lambda X, Y: ramp([c[0], c[1]], np.clip(np.hypot(X - cx, Y - cy) / z, 0, 1)), 'out', w=.85, pad=.6)
            if kind == 'geranium' and i % 3 == 0:
                for _ in range(9): o = r.normal(0, h * .06, 2); s.flower(p[-1][0] + o[0], p[-1][1] + o[1] * .8, h * .05, 5, '#d8432f', '#ffe0b0', stamens=0, seed=int(r.integers(1e6)))
    def reeds(s, x0, x1, y, h, n=15, colours=('#8a8a44', '#a88a3e', '#6f7a40', '#b99a52'), plumes=.7, side=1, seed=3):
        """reeds: stems, long leaves that bend and break, plumes hanging to one side. y number or f(x)"""
        r = np.random.default_rng(seed); xs = r.permutation(np.sort(r.uniform(0, 1, n))); Y = y if callable(y) else lambda x: y
        for i, f in enumerate(xs):
            bx, H, t = x0 + (x1 - x0) * f, h * r.uniform(.62, 1) * (.72 + .28 * (f if side > 0 else 1 - f)), i / n; by = Y(bx) + r.normal(0, 2.6); lean = -side * H * r.uniform(.02, .16); st = curve([(bx, by), (bx + lean * .2, by - H * .4), (bx + lean * .55, by - H * .75), (bx + lean, by - H)], 12); gr = mix(colours[r.integers(len(colours))], '#4c5a3c', .25 * (1 - t)) * (.62 + .42 * t); s.line(st, 1.1 + .45 * t, gr, 'stem')
            for j in range(r.integers(2, 5)):
                q = st[int(len(st) * r.uniform(.12, .78))]; g = r.choice([-1, 1]); l = H * r.uniform(.2, .42); a = r.uniform(.25, .75); b = curve([q, (q[0] + g * l * .45 * a, q[1] - l * .62), (q[0] + g * l * (.9 * a + .15), q[1] - l * r.uniform(.25, .85))], 12); wd = r.uniform(3, 5) * (.8 + .3 * t); cc = mix(gr, '#e6cf84' if r.random() < .4 else '#8f9a4e', r.uniform(.1, .6)); s.area(band(b, [wd * .4, wd, wd * .75, .3]), cc, w=1.1, length=14, sheen=.6, wild=.03); s.line(b[2:-3], .65, cc * .7, shadow=.1)
            if r.random() < plumes:
                tip = st[-1]; L = H * r.uniform(.14, .2); P = spread(curve([(tip[0], tip[1] + L * .1), (tip[0] + lean * .05 - side * L * .05, tip[1] - L * .45), (tip[0] - side * L * .24, tip[1] - L * .85)]), 15)
                for m in range(15):
                    l = L * (.34 * math.sin(PI * min(1, m / 14 * .8 + .16)) + .05)
                    for o in range(3): g = -side if o else side; z = l * r.uniform(.65, 1.1) * (1 if o else .55); e = (P[m, 0] + g * z * r.uniform(.42, .8), P[m, 1] - z * r.uniform(-.25, .5)); tw = curve([P[m], ((P[m, 0] + e[0]) / 2, (P[m, 1] + e[1]) / 2 - z * .16), e], 5); cc = mix(['#7a5348', '#a87a5c', '#d0a474', '#ecd09c'][r.integers(4)], '#f4dcaa', .2 * t) * (.88 + .22 * t); s.line(tw, .5, cc * .8, shadow=.2); X, V = spread(tw, 6)[1:].T; a = r.normal(.9, .4, 5); s.many(X, V, X + g * np.cos(a), V + 1.3 * np.sin(a), X + g * 2.7 * np.cos(a), V + 2.7 * np.sin(a), .9, cc)
    # ================================================================ stones, walls, houses, vessels
    ROCK = ['#6f7d88', '#82909a', '#5d6b76', '#77857f', '#98a09c', '#8c8076', '#a3937f', '#6e6a6c', '#927468', '#b3aa9c', '#56636b']
    def pebble(s, x, y, R, colour, r=None, flat=None, turn=None, w=None, vein=0.):
        """one small stone in satin of its own direction"""
        r = r or s.r; f = flat or r.uniform(.42, .7); a = r.normal(0, .3) if turn is None else math.radians(turn); w = w or float(np.clip(R * .28, .6, 1.02)); t = np.linspace(0, 2 * PI, 16, endpoint=False); q = R * (1 + .1 * np.cos(2 * t + r.uniform(0, 6)) + .09 * np.cos(r.integers(3, 6) * t + r.uniform(0, 6))) * (np.abs(np.cos(t)) ** 2.6 + np.abs(np.sin(t)) ** 2.6) ** (-1 / 2.6) * .93; p = np.stack([np.cos(t) * q, np.sin(t) * q * f], 1) @ np.float32([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + [x, y]; p = curve(p, 4, True); m = len(p); p = np.roll(p, int(r.integers(0, m)) if r.random() < .4 else int(r.normal(0, m * .06)), 0); A, B = p[:m // 2 + 1], np.vstack([p[m // 2:], p[:1]])[::-1]
        s.many([x - R * .5 - s.lx * R * .12], [y + R * f * .3], [x - s.lx * R * .12], [y + R * f * .34], [x + R * .5 - s.lx * R * .12], [y + R * f * .3], R * f * 2.1, '#20262e', sheen=0, shadow=0, alpha=.5, arch=0); n = max(3, int(max(length(A), length(B)) / (w * .78))); A, B = spread(A, n), spread(B, n); mid = (A + B) / 2; j = np.clip(r.normal(.5, .12, n), .25, .75)[:, None]; hue = rgb(colour) * (1 + r.normal(0, .05, n))[:, None]
        if vein: hue = np.where((np.abs((mid[:, 0] - x) * math.cos(vein) + (mid[:, 1] - y) * math.sin(vein)) / R < .16)[:, None], rgb('#e9e2d2'), hue)
        cut = [0 * j, j, 0 * j + 1] if R < 8 else [0 * j, j * .5, j * .5 + .34, 0 * j + 1]
        for q0, q1 in zip(cut[:-1], cut[1:]): a0, b0 = A + (B - A) * np.maximum(0, q0 - .04), A + (B - A) * q1; m0 = (a0 + b0) / 2; l = np.clip(.98 + ((m0[:, 0] - x) * s.lx * .42 + (m0[:, 1] - y) / f * s.ly * .58) / R, .5, 1.5)[:, None]; s.many(*a0.T, *m0.T, *b0.T, w, hue * l, sheen=.35, shadow=.4, arch=.25)
    def stones(s, y0, y1, size=(4, 14), x0=0, x1=None, colours=None, light=None, skip=None, seed=1, grit=True):
        """a shore, a path, gravel: every stone its own, far ones small. y0 number or f(x); light(x, y) = 1 dry, less wet or shaded; skip(x, y) leaves places free"""
        x1 = s.w if x1 is None else x1; cs = [rgb(c) for c in (colours or s.ROCK)]; r = np.random.default_rng(seed); Y = y0 if callable(y0) else lambda x: y0; top = min(Y(x) for x in np.linspace(x0, x1, 30)); lg = light or (lambda x, y: 1.); ok = lambda x, y: y > Y(x) and not (skip and skip(x, y)); z = lambda y: size[0] + (size[1] - size[0]) * max(0, (y - top) / max(1, y1 - top))
        if grit:
            for _ in range(int((x1 - x0) * (y1 - top) / 45)):
                x, y = r.uniform(x0 - 3, x1 + 3), r.uniform(top, y1 + 3)
                if ok(x, y - 1.5): s.pebble(x, y, z(y) * r.uniform(.3, .55), cs[r.integers(len(cs))] * r.uniform(.45, .7) * lg(x, y), r)
        y = top
        while y < y1 + size[1]:
            R0 = z(y); x = x0 - R0 * r.random()
            while x < x1 + R0:
                R = R0 * (.5 + r.random() ** 2.2 * 1.05); py = y + r.normal(0, R0 * .22)
                if ok(x, py - R * .3): s.pebble(x, py, R, mix(cs[r.integers(len(cs))], '#efe7d8', .85 if r.random() < .05 else .05) * r.uniform(.84, 1.06) * lg(x, py), r, vein=r.uniform(.1, 3) if r.random() < .1 else 0)
                x += R * r.uniform(1.3, 1.75)
            y += R0 * .7
    def stone(s, kind, x, y, R, seed=1, turn=None, colours=None):
        """one large stone lying flat, R = half its width: 'slate' banded, 'quartz' with white veins, 'granite' with crystals, 'plain'. Broken into planes, each sewn its own way"""
        r = np.random.default_rng(seed * 31 + 7); tn = math.radians(r.normal(0, 6) if turn is None else turn); t = np.linspace(0, 2 * PI, 9, endpoint=False) + r.normal(0, .1, 9); q = 1 + r.normal(0, .06, 9); rot = lambda q: np.asarray(q, np.float32) @ np.float32([[math.cos(tn), math.sin(tn)], [-math.sin(tn), math.cos(tn)]]); p = curve(rot(np.stack([np.cos(t) * q, np.sin(t) * q * r.uniform(.5, .64)], 1) * R), 8, True) + [x, y]; low = p + [0, R * .15]; a, b = p[:, 0].argmin(), p[:, 0].argmax(); S = Shape(np.vstack([p])); hull = cv2.convexHull(np.vstack([p, low]).astype(np.float32))[:, 0]; s.shadow(hull, R * .11, R * .09, .72, (.1, .15, .25)); s.shadow(hull, R * .03, R * .03, .5, (.1, .12, .2))
        C = [rgb(c) for c in (colours or {'slate': ('#2f443d', '#56756a', '#86a392', '#c9d8bd'), 'quartz': ('#26323f', '#48596b', '#7689a0', '#b9c8d4'), 'granite': ('#6f4038', '#b07465', '#d9a48f', '#f6d6bd'), 'plain': ('#4a4640', '#857c70', '#b8ac98', '#e6dcc6')}[kind])]; m = 5; pc = rot(np.stack([r.uniform(-.7, .7, m), r.uniform(-.42, .42, m)], 1) * R) + [x, y]; pl = np.stack([(pc[:, 0] - x) / R * s.lx * .22 + (pc[:, 1] - y) / R * s.ly * .34 + r.normal(0, .07, m), r.normal(0, .28, m)], 1)
        def which(X, Y): u, v = X + (drift(X / R * 4, Y / R * 4 + seed) - .5) * R * .22, Y + (drift(X / R * 4 + 9, Y / R * 4) - .5) * R * .18; d = np.hypot(u[:, None] - pc[None, :, 0], (v[:, None] - pc[None, :, 1]) * 1.3); e = np.sort(d, 1); return d.argmin(1), (e[:, 1] - e[:, 0]) / R
        s.area(hull, lambda X, Y: mix(C[0], C[1], .2 + .5 * drift(X / 9, Y / 3)) * .8, 2, w=1.07, length=R * .2, sheen=.25)
        def face(X, Y): e = S.edge(X, Y) / R; i, gap = which(X, Y); up = ((X - x) * s.lx * .5 + (Y - y) * s.ly * .85) / R; return ramp(C, np.clip(.44 + pl[i, 0] + up * .16 + (drift(X / R * 6 + seed, Y / R * 6, 2) - .5) * .34 + .2 * (gap < .05) * (pl[i, 0] > 0) + .24 * np.exp(-((e - .03) / .035) ** 2) * (up > .15), 0, 1))
        s.area(S, face, lambda X, Y: np.degrees(pl[which(X, Y)[0], 1] + tn + (drift(X / R * 3, Y / R * 3) - .5) * .3), w=1.07, length=R * .2, cover=3., wild=.05, shadow=.32)
        def seam(line, widths, col):
            q = rot(curve(np.array(line, np.float32) * R, 10)) + [x, y]; q = q[S.inside(q[:, 0], q[:, 1])]
            if len(q) > 5: q = q + np.stack([drift(q[:, 0] / 6, q[:, 1] / 6) - .5, drift(q[:, 0] / 5 + 5, q[:, 1] / 5) - .5], 1) * R * .05; s.area(band(q, [v * R for v in widths]), lambda X, Y: lit(col, .92 + pl[which(X, Y)[0], 0] * 1.1), w=1., length=R * .16, cover=2.8, under=0, sheen=.45, shadow=.3)
        if kind == 'slate':
            o = -.48
            while o < .5: wd = r.uniform(.035, .13); g = r.uniform(-.05, .05); seam([(-1.1, o + .22 + g), (-.5, o + .1), (.1, o + .02 + g), (.6, o - .1), (1.1, o - .2)], [wd * .5, wd, wd * .8, wd * 1.2, wd * .5], [mix(C[2], C[3], .5), C[0] * 1.1, C[3], C[1] * .85][r.integers(4)]); o += wd + r.uniform(.05, .13)
        if kind == 'quartz': g = r.uniform(-.3, .3); seam([(g + .52, -.9), (g + .3, -.42), (g + .12, -.12), (g - .16, .16), (g - .26, .42), (g - .52, .8)], [.05, .1, .15, .08, .13, .05], '#f6f0e2'); seam([(g + .02, .02), (g + .3, .02), (g + .57, .16), (1.05, .12)], [.06, .04, .03, .012], '#e9e4d8')
        if kind == 'granite':
            X, Y = x + r.uniform(-R, R, 170), y + r.uniform(-R, R, 170); o = S.inside(X, Y) & (S.edge(X, Y) > R * .06)
            for X_, Y_ in zip(X[o], Y[o]): m = r.integers(2, 5); a = r.uniform(0, PI); l = R * r.uniform(.018, .045); c = ['#2e262a', '#fdeedd', '#f3cdb8', '#4a3438', '#ffe6d2', '#c9b9b4'][r.integers(6)]; v = (np.arange(m) - (m - 1) / 2) * .9; q = l * r.uniform(.6, 1.1, m); s.many(X_ - np.cos(a) * q - np.sin(a) * v, Y_ - (np.sin(a) * q - np.cos(a) * v) * .75, X_ - np.sin(a) * v, Y_ + np.cos(a) * v * .75, X_ + np.cos(a) * q - np.sin(a) * v, Y_ + (np.sin(a) * q + np.cos(a) * v) * .75, 1., c, shadow=.28)
    def wall(s, shape, kind='stone', colour=None, size=4., seed=1, w=.95):
        """a flat surface: 'stone' laid courses, 'brick', 'board' upright planks, 'clap' level boards, 'plaster', 'tile' tiles or slates (a slope), 'thatch'. size = height of a course"""
        A = Shape(shape); r = np.random.default_rng(seed); c0 = rgb(colour if colour is not None else {'stone': '#97897a', 'brick': '#a8573f', 'board': '#8a3b2c', 'clap': '#c9b38a', 'plaster': '#e6d8bd', 'tile': '#5c6a80', 'thatch': '#b08d52'}[kind]); bx, by, bw, bh = A.box
        if kind in ('plaster', 'thatch'): return s.area(A, lambda x, y: lit(c0, .92 + .16 * drift(x / 7, y / 3)), 0 if kind == 'plaster' else 90, w=w, length=9, cover=2.4, flat=.6 if kind == 'plaster' else 0, vary=.02)
        if kind == 'board': return s.area(A, lambda x, y: lit(c0, .84 + .28 * _tab[3, (np.floor((x - bx) / size)).astype(int) & 255] - .3 * (((x - bx) % size) < .5)), 90, w=w, length=16, cover=2.5, wild=.02)
        s._under(A, lambda x, y: np.broadcast_to(c0, (np.size(x), 3)), .55); v, row = by + bh, 0
        while v > by:
            hh = size * r.uniform(.85, 1.25) if kind == 'stone' else size; u = bx - (r.uniform(0, size * 1.6) if kind == 'stone' else size * (row % 2) * (1.1 if kind == 'brick' else .55)); row += 1
            while u < bx + bw:
                l = size * (r.uniform(1., 2.6) if kind == 'stone' else 2.2 if kind == 'brick' else 1.1 if kind == 'tile' else 99); c = (mix(c0, ['#8c8f94', '#b7a58a', '#6f7a80', '#c9b698', '#9a8472'][r.integers(5)], r.uniform(.2, .6)) if kind == 'stone' else mix(c0, ['#d9c9a8', '#3a3a44', '#b98a70'][r.integers(3)], r.uniform(0, .28))) * r.uniform(.86, 1.12); g = .4 if kind != 'clap' else 0
                for q in np.arange(v - hh + w * .5 + g * .4, v - w * .3, w * .8):
                    X = np.linspace(u + g, u + l - g, 14 if l < 60 else 120); o = A.inside(X, np.full(len(X), q)); e = np.flatnonzero(np.diff(np.r_[0, o.astype(int), 0]))
                    for a, b in zip(e[::2], e[1::2]):
                        if b - a > 1: s.one(X[a], q, X[b - 1], q + r.normal(0, .12), w, c * (.8 if kind in ('tile', 'clap') and q > v - w else 1), sheen=.5 if kind == 'tile' else .2)
                u += l
            v -= hh
        return A
    def window(s, x, y, w, h, frame='#efe6d2', glass='#33404a', panes=(2, 2), glow='#ffc766', t=.9, lit_=None):
        """a window; at night there is light in it unless lit_=False"""
        on = s.night if lit_ is None else lit_
        if on: s.area(box(x, y, w, h), lambda a, b: mix(glow, '#fff0bf', np.clip(1 - np.hypot(a - x - w / 2, b - y - h * .4) / max(w, h), 0, 1)), 90, w=t, length=h, raw=True, sheen=.7)
        else: s.area(box(x, y, w, h), lambda a, b: mix(glass, '#9fb6c0', .45 * ease(.62, .9, (a - x) / w * .5 + 1 - (b - y) / h * .8)), 90, 'satin', w=t)
        for i in range(1, panes[0]): s.line([(x + w * i / panes[0], y), (x + w * i / panes[0], y + h)], t * .8, frame)
        for i in range(1, panes[1]): s.line([(x, y + h * i / panes[1]), (x + w, y + h * i / panes[1])], t * .8, frame)
        for a, b in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)), ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))): s.line([a, b], t, frame)
    def house(s, x, y, w, wall='stone', colour=None, roof='#5c6a80', door='#3f6f5e', long=.8, floors=1, seed=1, arch=False, chimney=True, trim='#efe6d2', side=1):
        """a house seen from a corner: gable w wide with its foot at x, y (left), its long wall to the right (side=-1: to the left), long = length of that wall in w. stone, brick, board, clap or plaster"""
        k = w / 100; H, G = 52 * k * (.55 + .75 * floors), 52 * k; D = long * w * .8; P = (lambda u, v: (x + u, y - v)) if side > 0 else (lambda u, v: (x + w - u, y - v)); sz = 5.2 * k + 1.2; c = colour; sm = min(1., .7 + k * .3)
        s.wall([P(w, 0), P(w + D, 1 * k), P(w + D, H - 3 * k), P(w, H)], wall, None if c is None else lit(c, .78 if side * s.lx < 0 else 1.08), sz, seed, sm); s.wall([P(0, 0), P(w, 0), P(w, H), P(w / 2, H + G), P(0, H)], wall, None if c is None else lit(c, 1.05 if side * s.lx < 0 else .84), sz, seed + 1, sm); a0, a1, b0, b1 = np.array(P(w / 2, H + G + 5 * k)), np.array(P(w / 2 + D, H + G + 3 * k)), np.array(P(w + 7 * k, H - 8 * k)), np.array(P(w + 7 * k + D, H - 11 * k)); R = np.array([a0, a1, b1, b0]); s.shadow(R, 2.2 * k, 1.8 * k, .45); s._under(Shape(R), lambda X, Y: np.broadcast_to(rgb(roof), (np.size(X), 3)), .7); n = max(5, int(np.hypot(*(b0 - a0)) / (5.5 * k + 1))); r = np.random.default_rng(seed)
        for i in range(n - 1, -1, -1):
            f0, f1 = i / n, min(1.03, (i + 1.5) / n); m = max(4, int(D / (8 * k + 1.4)))
            for j in range(m + 1):
                g0, g1 = np.clip((j - .5 * (i % 2)) / m, 0, 1), np.clip((j + 1 - .5 * (i % 2)) / m, 0, 1)
                if g1 - g0 > .02: e = lambda f, g: (a0 + (b0 - a0) * f) * (1 - g) + (a1 + (b1 - a1) * f) * g; s.satin([e(f0, g0), e(f0, g1)], [e(f1, g0), e(f1, g1)], sm, mix(roof, ['#8a97a6', '#3f4650', '#a39a90', '#6f7d6c'][r.integers(4)], r.uniform(.0, .4)) * (1.1 + .05 * r.normal()), arch=.3)
            f = min(1.02, (i + 1) / n); s.line([a0 + (b0 - a0) * f, a1 + (b1 - a1) * f], .55, lit(roof, .5), shadow=.3, alpha=.85)
        s.line([a0, a1], 1.7 * sm, lit(roof, .8), 'cord')
        if chimney: u = w / 2 + D * .72; s.wall([P(u, H + G - 8 * k), P(u + 11 * k, H + G - 12 * k), P(u + 11 * k, H + G + 17 * k), P(u, H + G + 17 * k)], 'brick', None, 3 * k + 1, seed, sm); s.line([P(u - 1, H + G + 17 * k), P(u + 12 * k, H + G + 17 * k)], 1.3 * sm, '#4a4038')
        for q in (P(-6 * k, H - 8 * k), P(w + 7 * k, H - 8.5 * k)): s.satin(*sides(spread([P(w / 2, H + G + 5 * k), q], 12), [4 * k + .8] * 2), sm, trim, shadow=.6)
        dw, dh = 17 * k, 36 * k
        if arch: t = np.linspace(0, PI, 15); m = lambda q, h: np.vstack([[P(w / 2 - q, -.5)], [P(w / 2 - q * math.cos(v), h - q + q * math.sin(v)) for v in t], [P(w / 2 + q, -.5)]]); s.satin(m(31 * k, 62 * k), m(25 * k, 56 * k), sm, lambda v: lit('#c2ae90', .85 + .2 * math.sin(v * 60))); s.area(m(25.5 * k, 56 * k), '#ffbe5c' if s.night else '#1f2629', 0, raw=s.night, w=sm); [s.satin([P(w / 2 + g * (25 * k), 0.5), P(w / 2 + g * 10 * k, .5)], [P(w / 2 + g * 25 * k, 33 * k), P(w / 2 + g * 10 * k, 50 * k)], sm, door) for g in (-1, 1)]
        else: s.area([P(w * .5 - dw / 2, 0), P(w * .5 + dw / 2, 0), P(w * .5 + dw / 2, dh), P(w * .5 - dw / 2, dh)], door, 90, 'satin', w=sm); s.line([P(w * .5 - dw / 2, 0), P(w * .5 - dw / 2, dh), P(w * .5 + dw / 2, dh), P(w * .5 + dw / 2, 0)], sm, trim); s.knots([P(w * .5 + dw * .28, 0)[0]], [y - dh * .45], .5 + k * .6, '#e8c469')
        ww, wh = 13 * k, 19 * k; put = lambda u, v, f=1: s.window(min(P(u, 0)[0], P(u + ww * f, 0)[0]), P(0, v + wh)[1], ww * f, wh, trim, t=sm)
        for fl in range(floors):
            v = 20 * k + fl * 40 * k; [put(w * u - ww / 2, v) for u in ((.18, .82) if fl == 0 and not arch else () if arch and fl == 0 else (.24, .76))]
            for u in np.linspace(.2, .8, max(1, int(D / (30 * k)))): put(w + D * u - ww * .4, v, .8)
        put(w / 2 - ww * .4, H + G * .28, .8)
    def vessel(s, x, y, profile, colour, handle=None, spout=False, glaze=.5, band_=None, rim=None, inside_='#2f2622', w=1., pad=1.8):
        """a turned thing standing at x, y (middle of its foot): pot, cup, jug, bowl, vase, bottle, lamp. profile = [(half width, height), ...] from foot to rim; rows of thread run round it. band_ = [(from, to, colour), ...] in parts of its height; handle = (from, to) in parts of the height; glaze = how much it gleams"""
        p = np.float32(profile); q = curve(p, 8) if len(p) > 2 else spread(p, 16); H = q[-1, 1]; e = .15; hw = lambda h: np.interp(h, q[:, 1], q[:, 0]); body = np.vstack([np.stack([x - q[:, 0], y - q[:, 1]], 1), np.stack([x + q[::-1, 0], y - q[::-1, 1]], 1), np.stack([x + np.cos(t_ := np.linspace(0, PI, 14)) * p[0, 0], y + np.sin(t_) * p[0, 0] * e], 1)]); A = Shape(body); c0 = rgb(colour); s.area(ellipse(x - s.lx * p[0, 0] * .5, y + p[0, 0] * .06, p[0, 0] * 1.35, p[0, 0] * .24), '#2a2630', 0, alpha=.28, under=0, sheen=0, shadow=0) if pad else None
        if handle: a, b = handle; g = 1; h0, h1 = b * H, a * H; r = (h0 - h1) * .62; hp = curve([(x + g * hw(h0) * .92, y - h0), (x + g * (hw(h0) + r * .75), y - h0 + r * .1), (x + g * (hw(h0) * .5 + hw(h1) * .5 + r), y - (h0 + h1) / 2), (x + g * hw(h1) * .94, y - h1)], 10); s.shadow(band(hp, [H * .1] * 2), pad * .7, pad * .7, .4); s.limb(hp, H * .1 + 1, H * .08 + 1, [lit(c0, .6), c0, mix(c0, '#fff6e0', .5)], w)
        def tone(X, Y):
            h = y - Y; u = np.clip((X - x) / np.maximum(hw(np.clip(h, 0, H)), .5), -1, 1); c = np.broadcast_to(c0, (np.size(X), 3)).copy()
            for a, b, cc in band_ or []: m = (h / H >= a) & (h / H < b); c[m] = rgb(cc)
            l = 1.02 + u * s.lx * .34 - .34 * np.abs(u) ** 3; c = c * np.clip(l, .4, 1.3)[:, None]; g = glaze * np.exp(-((u * -np.sign(s.lx or 1) + .48) / .11) ** 2); return c + (np.float32([1, .98, .92]) - c) * g[:, None] * .55
        s.area(A, tone, lambda X, Y: np.degrees(np.arctan2(e * 2.2 * np.clip((x - X) / np.maximum(hw(np.clip(y - Y, 0, H)), .5), -1, 1) * -1 * -1, 1.)), w=w, length=max(5., p[:, 0].max() * .42), cover=2.6, pad=pad, wild=.03, vary=.022, flat=.35); R = q[-1, 0]
        s.area(ellipse(x, y - H, R, R * e + .3), inside_, 0, w=w * .9); s.line(ellipse(x, y - H, R, R * e + .3)[np.r_[0:48, 0]], w * 1.25, rim or mix(c0, '#fff4dc', .4), 'stem', twist=.2)
        return A
    # ================================================================ animals
    def bird(s, x, y, w, colours=None, pose='perch', flip=False, seed=1):
        """a small songbird, foot at x, y, w long: pose 'perch' or 'fly'. colours: back, wing, breast, cap, cheek, tail, bill. For a species one must know, use after() with a photograph"""
        c = {'back': '#7d6a4e', 'wing': '#4a4038', 'breast': '#d98a4a', 'cap': '#6b5a44', 'cheek': '#e8d8b8', 'tail': '#4a4038', 'bill': '#3a3430', **(colours or {})}; k = w / 100; g = -1 if flip else 1; P = lambda a: np.stack([x + g * np.asarray(a, np.float32)[..., 0] * k, y - np.asarray(a, np.float32)[..., 1] * k], -1); t = float(np.clip(w / 90, .55, 1.05)); d = lambda a: 180 - a if flip else a; F = lambda pts, col, al, **q: s.area(P(curve(pts, 8, True)), shades(col), None if al is None else d(al), w=t, **q)
        if pose == 'fly':
            F([(-52, 2), (-30, 8), (0, 12), (30, 10), (46, 4), (38, -6), (10, -10), (-24, -4)], c['breast'], 0, pad=.8)
            for q, sg in ((.8, 1), (1, -1)):
                for i in range(9): a = d(-(104 + i * 6) + (22 if sg > 0 else 0)); l = 64 - i * 3.6; b = P(np.float32([18 - i * 3.6 + (6 if sg > 0 else 0), 7])); s.leaf(b[0], b[1], a, l * k, 15 * k, lit(c['wing'], q + i * .02), w=t * .8)
            [s.leaf(*P(np.float32([-44, 3])), d(180 + a), 34 * k, 6 * k, c['tail'], w=t * .8) for a in (-8, 0, 8)]; F([(34, 12), (46, 15), (57, 9), (56, 2), (46, -4), (36, -2)], c['cap'], 0); F([(56, 8), (66, 5), (56, 3)], c['bill'], 0); q = P(np.float32([51, 8])); s.knots([q[0]], [q[1]], 1.5 * k + .3, '#14161a'); return
        for a in (-6, 0, 6): s.leaf(*P(np.float32([-30, 22])), d(152 + a), 40 * k, 8 * k, c['tail'], w=t * .85)
        for u in (-2, 8): s.line(P([(u, 14), (u + 2, 6), (u + 1, 0)]), 1.6 * k + .3, '#5a4a44'); [s.line(P([(u + 1, 0), (u + 1 + v, -1.5)]), 1.2 * k + .3, '#5a4a44') for v in (-5, 4, 8)]
        F([(-36, 24), (-22, 40), (0, 56), (22, 62), (32, 52), (32, 34), (20, 16), (0, 9), (-20, 13)], c['breast'], 118, pad=1.); F([(-38, 25), (-24, 44), (0, 62), (20, 66), (18, 54), (0, 42), (-16, 28)], c['back'], 145); [s.leaf(*P(np.float32([14 - i * 3, 50 - i * 3.6])), d(143 + i * 2.4), (52 - i * 2) * k, 11 * k, lit(c['wing'], .8 + i * .08), w=t * .85, vein=mix(c['wing'], '#e8dcc0', .4)) for i in range(6)]
        F([(8, 58), (10, 76), (24, 86), (40, 82), (47, 71), (42, 60), (28, 53)], c['cap'], 160, pad=.6); F([(22, 60), (24, 71), (36, 74), (44, 69), (40, 60), (30, 55)], c['cheek'], 170); F([(45, 74), (59, 69), (45, 66)], c['bill'], 10); q = P(np.float32([37, 74])); s.knots([q[0]], [q[1]], 2.1 * k + .3, '#14161a'); s.one(q[0] - .5 * k, q[1] - .7 * k, q[0] + .3 * k, q[1] - .8 * k, .55, '#ffffff', shadow=0)


def sheet(folder, px=1):
    """everything in this file on one small sheet: the test"""
    os.makedirs(folder, exist_ok=True); s = Sheet(390, 844, px, seed=2); s.sky(y1=200); s.cloud(20, 80, 130, 44); s.cloud(170, 70, 130, 26, 'veil', seed=2); s.cloud(300, 60, 70, 5, 'bank'); s.moon(350, 28, 11, .4); s.hills(200, 60); s.woods(230, 390, 204, 18); s.ground((200, 262))
    for i, k in enumerate(s.TREES): s.tree(k, 22 + i * 43, 250, 66, seed=i + 1)
    s.house(16, 330, 48, arch=True); s.house(140, 330, 44, 'brick', floors=2, seed=2); s.house(260, 330, 44, 'clap', roof='#a8573f', seed=3)
    for i, k in enumerate(('basil', 'rosemary', 'chives', 'thyme', 'mint', 'fern', 'geranium', 'lavender')): s.vessel(26 + i * 48, 420, [(9, 0), (13, 20), (14, 22)], ['#c0683f', '#e8dcc4', '#4f7d86'][i % 3]); s.plant(k, 26 + i * 48, 400, 36, seed=i)
    s.vessel(30, 470, [(9, 0), (15, 7), (17, 26)], '#f1ead9', handle=(.3, .85), band_=[(.6, .72, '#3a6a8a')]); s.bird(100, 470, 56); s.bird(180, 455, 60, pose='fly')
    for i, (x, y, a) in enumerate(s.branch([(230, 470), (290, 450), (380, 440)], 5, 2, twigs=4, leaves=8, size=9)): s.flower(x, y, 8, 5, seed=i, side=.2) if i % 2 else s.bud(x, y, 2.6, a)
    s.water([(0, 490), (390, 490), (390, 560), (0, 560)], 490, glints=9); s.ring(200, 530, 24); s.mirror(lambda t: t.area(ellipse(320, 497, 26, 6), '#b8432f'), 503, 14); s.area(ellipse(320, 497, 26, 6), '#b8432f', 'rim', form=.6)
    s.stones(560, 640, (7, 12), grit=False); [s.stone(k, 60 + i * 92, 610, 34, seed=i + 1) for i, k in enumerate(('slate', 'quartz', 'granite', 'plain'))]; s.grass(0, 390, 652, 16); s.reeds(340, 385, 650, 120, 6)
    for i, k in enumerate(('long', 'laid', 'satin', 'seed', 'knots')): s.area(ellipse(40 + i * 60, 690, 24, 18), ['#1d3f5c', '#4f8d96', '#d9d3a8'], 20, k, form=.4)
    for i, k in enumerate(('split', 'stem', 'cord', 'run', 'satin')): s.line(curve([(318, 670 + i * 9), (350, 664 + i * 9), (382, 672 + i * 9)]), 2., '#8a3b2c', k)
    try:
        from people import figure
        s.person(figure('stand', 40, 836, 110)); s.person(figure('walk', 92, 836, 110, hair='bob', build='woman'))
    except ImportError: print('people.py is not beside this file: no person')
    s.words('Thread & silk', font('Young Serif'), 34, 136, 760, ['#33607f', '#1d3f5c']); s.words('Small words stay calm from 14 points.', font('Alegreya', 600), 14, 138, 784, '#2c4557')
    from PIL import Image; p = s.piece(lambda t: t.flower(20, 20, 15, 5, '#d8432f'), 40, 40); Image.fromarray(p).save(os.path.join(folder, 'thread-piece.png')); s.save(os.path.join(folder, 'thread-sheet.png'))
    n = Sheet(195, 200, px, night=True); n.lamp(70, 150, 60); n.sky(y1=130); n.house(40, 160, 60, arch=True); n.ground((150, 204)); n.save(os.path.join(folder, 'thread-night.png'))


if __name__ == '__main__': sheet(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser('~'), '.cache', 'look', 'thread'))
