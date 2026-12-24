#!/usr/bin/env python3
"""paint.py: gouache with a flat bristle brush. Opaque matt colour in few, bold, flat tones on a coloured
ground that shows between the strokes. Mary Blair, Eyvind Earle and Alice and Martin Provensen worked so.

MADE FOR  landscape, water, weather, trees, food, markets, rooms, houses, a figure or two in a place, night
          with lamps; large openers and covers; one thing after a photograph (after).
SPOILS    diagrams, maps, exact machines, lettering on things below 13 points, faces larger than 70 points,
          crowds, anything thinner than 1 point. A white thing on a white cloth needs a shadow or it is lost.

    from paint import *                              # A SMALL WHOLE PICTURE
    s = Sheet(390, 500, px=1, seed=2)                # px=1 to try, 2 or 3 to deliver; night=True: after dark
    s.lamp(120, 300, 60)                             # lights what comes after it, only at night
    s.sky(0, 300); s.cloud(270, 170, 180, seed=2)
    s.hills([[(0, 250), (90, 190), (200, 262), (390, 215)], [(0, 285), (180, 268), (390, 280)]], 310)
    s.ground(box(0, 296, 390, 30), '#a9a052'); s.house(80, 312, 70, 40, shutters='#5f8a80')
    s.woods(220, 380, 314, 80, ('oak', 'birch', 'pine'), n=5)
    s.mirror(312, 440)                               # mirrors what stands above y=312: paint that first
    s.stones(box(0, 430, 390, 70), 9); s.stone('granite', 300, 462, 90)
    s.area(oval(70, 455, 22, 21), '#ec7a22', round=1); s.line([(70, 436), (76, 424)], 3, '#5f7a3c')
    s.words('Morning', font('Young Serif'), 54, 195, 80, '#f8eed6', 'middle')
    s.save('small.png')

Points, y downwards. Colours are '#rrggbb'; lists of colours run dark to light. Paint from back to front.
SHEET   Sheet(w, h, px, seed, night, ground='#dba36f', loose=.5, light=(-.7, -.8))   loose 0..1; light: where
        it comes from. lamp(x, y, r, colour, power)   save(path)
BRUSH   area(shape, colour, along=angle, size=brush, gaps=.07, round=0..1, tones=n, under=True, op=1, lit=False)
          shape: points, or several outlines. colour: one, or fade(). round=1: a ball. under=False: single
          strokes over what is there, with gaps=.4 and dry=.6 for light or shade. lit=True: shines at night.
        line(points, width, colour, end=width, mid=width, dry, smooth=True)
        dabs(xy, length, width, colours, angle)   thousands at once; each argument one for all or one for each
        after(photo, x, y, w, tones=5, kinds=4, detail=.5, ramps=None, flip, turn)   a cut-out (clear ground)
        words(text, font, size, x, y, colour, align='left'|'middle'|'right', width=None, lead)   y: the baseline
        person(parts)   parts from people.py: figure(pose, x, y, h, ...)
        shadow(shape, dx, dy, colour, op)   piece(draw, w, h)   draw(t) on a clear sheet, for what moves
LAND    sky(y0, y1, colours, size, stars=70, moon=(x, y, r))   cloud(x, y, w, 'cumulus'|'veil'|'bank')
        hills(lines, y1, near, far)   lines far to near      ground(shape, colour, along)   grass(x0, x1, y, h)
        tree(kind, x, y, h, colours, fruit=colour)   oak birch larch spruce pine poplar cypress willow apple
        woods(x0, x1, y, h, kinds, n)   mirror(y, y1, shape, deep, calm=.5)   water(shape, colours) without mirror
        stones(shape, size, colours, under, avoid)   size and under: a number or a function
        stone(kind, x, y, w, h, colour, turn)   pebble slate granite veined flint sandstone
        reeds(x0, x1, y, h, n)   leaf(kind, x, y, w, turn, colour)   plain round heart monstera palm fern
        bird(kind, x, y, w, flip)   duck swan grebe gull sparrow robin tit blackbird
BUILT   wall(shape, kind, colour)   plaster brick stone planks tiles
        house(x, y, w, h, walls, roof, shutters, door, windows=(3, 2), roofs='gable'|'front', lamps=.6)
        heap(x0, x1, y0, y1, w, draw)   calls draw(x, y, i) for things packed in a crate or a bowl
HELP    tone(c, k) lighter and warmer, darker and cooler, k -1..1   fade(a, b, y0, y1)   oval(x, y, rx, ry)
        box(x, y, w, h, r)   lump(x, y, w, h, seed)   curve(points)   palettes LAKE KITCHEN MARKET

MEASURES  Brush 20-26 points in sky and walls, 4-9 in things, 1-3 for the last touches. Three to four tones
          in a painted thing, five in after(). Words on a phone: 15 points and more. A phone page (390 x 844) takes 5 to 11 s at
          px=2, the first run some 8 s more; about 1.6 MB as png, 0.4 MB as jpg.

WHAT LOOKED WRONG, AND WHY
- Dull and careful: one small brush everywhere. The large parts want a brush of 20 and more, and gaps.
- Dirt on a white wall or cloth: tones too far apart. Leave tones alone there; put light and shade in yourself.
- Photograph pasted in: too much detail. detail=.35 and ramps=(five colours dark to light, chosen by hand).
- Scratches: thin pale lines on a busy ground. Leave them out, or make them broad and few.
- Red blocks in a wood: one tree of a foreign colour. Keep woods in one family; one bright tree alone.
- Things float: each needs shade under it, first: area(oval(...), '#6d6384', under=False, gaps=.02, op=.55).
- Night muddy: lit things too many. One lamp, some windows, the moon; the lamp where the lantern stands.
- Words unreadable: cloud or roof behind them. Keep that part of the sky empty and one tone darker.
"""
import os, sys, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'look')
os.makedirs(CACHE, exist_ok=True)
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(CACHE, 'numba'))
sys.path.insert(0, HERE)
import need
import numpy as np, cv2
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from world import rgb, curve, noise, to_lab, from_lab, cutout, font, panorama, sun
from world import mix as blend
cv2.setNumThreads(1)
F = np.float32

LAKE = dict(sky='#3f7fc0', pale='#a9d0e4', cloud='#f7eedb', far='#7f93b8', fell='#c98f3a', gold='#eeb03a', pine='#24483f', stone='#7f8794', red='#c9362b', deep='#22496f')
KITCHEN = dict(wall='#e9c98f', cloth='#f3e6cf', blue='#3f6f9e', green='#6d8a4c', crust='#c07a35', orange='#ee7d27', rose='#d96a5c', wood='#8f5637', dark='#2c2a3d')
MARKET = dict(awning='#c8402f', cream='#f6e7c6', green='#4f7d3c', lime='#a8b545', aubergine='#4a2a52', tomato='#d8412b', pumpkin='#e98a2b', crate='#c99a5e', shade='#3a3556')


# ------------------------------------------------------------------ the brush
@njit(cache=True, fastmath=True)
def _r(i, j, s):
    n = (i * 374761393 + j * 668265263 + s * 1274126177) & 0x7fffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


@njit(cache=True, fastmath=True)
def _n(x, y, s):
    i = int(math.floor(x)); j = int(math.floor(y)); a = x - i; b = y - j
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
    return (_r(i, j, s) * (1 - a) + _r(i + 1, j, s) * a) * (1 - b) + (_r(i, j + 1, s) * (1 - a) + _r(i + 1, j + 1, s) * a) * b


@njit(cache=True, fastmath=True)
def _mark(C, A, H, G, P, W, n, r, g, b, seed, dry, streak, op, rag, M, ox, oy, k):
    """One mark of a flat brush along P (n points, half widths W): bristle streaks, a thicker rim, a ragged end, dry over the grain. M: frisket whose corner is ox, oy; k pixels to a point."""
    wm = 0.
    for i in range(n): wm = max(wm, W[i])
    lx = ly = 1e9; hx = hy = -1e9
    for i in range(n):
        lx = min(lx, P[i, 0]); hx = max(hx, P[i, 0]); ly = min(ly, P[i, 1]); hy = max(hy, P[i, 1])
    x0 = max(0, ox, int(lx - wm - 2)); x1 = min(C.shape[1], ox + M.shape[1], int(hx + wm) + 3)
    y0 = max(0, oy, int(ly - wm - 2)); y1 = min(C.shape[0], oy + M.shape[0], int(hy + wm) + 3)
    if x1 <= x0 or y1 <= y0: return
    L = np.zeros(n)
    for i in range(1, n): L[i] = L[i - 1] + math.hypot(P[i, 0] - P[i - 1, 0], P[i, 1] - P[i - 1, 1])
    T = max(L[n - 1], 1e-3); nb = max(1.5, wm / k * 1.25); short = min(1., T / (2 * wm + .1)); fade = min(1., T / (3 * wm + .1))
    for y in range(y0, y1):
        for x in range(x0, x1):
            m = M[y - oy, x - ox]
            if m < .02: continue
            best = 1e9; bs = 0.; bd = 0.; bw = 1.
            for i in range(n - 1):
                ax = P[i, 0]; ay = P[i, 1]; dx = P[i + 1, 0] - ax; dy = P[i + 1, 1] - ay; q = dx * dx + dy * dy
                if q < 1e-9: continue
                t = ((x - ax) * dx + (y - ay) * dy) / q; tt = min(1., max(0., t))
                ex = x - ax - tt * dx; ey = y - ay - tt * dy; ww = W[i] + (W[i + 1] - W[i]) * tt; d = math.sqrt(ex * ex + ey * ey) - ww
                if d < best:
                    q = math.sqrt(q); best = d; bw = ww; bd = (dx * ey - dy * ex) / q
                    bs = L[i] + (t if (i == 0 and t < 0) or (i == n - 2 and t > 1) else tt) * q
            if best > 1.: continue
            u = bd / max(bw, .5)
            b1 = _n((u + 1) * nb * .5 + 7.3, bs / k / 13, seed); b2 = _n((u + 1) * nb * 1.1, bs / k / 30, seed + 5); bb = .6 * b1 + .4 * b2
            wob = (_n(bs / k / 3, 3.1 if u > 0 else 9.7, seed + 9) - .5) * min(.75 * k, bw * .22)
            a = min(1., max(0., .2 - best - wob))
            if a <= 0: continue
            e = T + bw * .5 - rag * short * bw * 2.2 * bb
            if bs > e: a *= max(0., 1 - (bs - e) / 1.5)
            e = -bw * .55 + rag * short * bw * .7 * b2
            if bs < e: a *= max(0., 1 - (e - bs) / 1.2)
            q = dry * fade * min(1., max(0., bs / T)) ** 1.4
            if q > 0: a *= min(1., max(0., (.55 * bb + .45 * G[y, x] - q * .85 + .06) / .1))
            a *= op * m
            if a < .004: continue
            rim = max(0., 1 - abs(best + .8) / 1.6) * min(1., bw / 5)
            f = 1 + streak * (bb - .5) * 2 - .035 * rim
            o = A[y, x]; z = o + a - o * a; v = a / z      # over what is there; over nothing it is the paint alone
            C[y, x, 0] += (min(1., r * f) - C[y, x, 0]) * v; C[y, x, 1] += (min(1., g * f) - C[y, x, 1]) * v; C[y, x, 2] += (min(1., b * f) - C[y, x, 2]) * v
            A[y, x] = z
            H[y, x] += (min(1.4, .35 + bb * .5 + .5 * rim) * min(1., bw / 6 + .3) - H[y, x]) * a


@njit(cache=True, fastmath=True)
def _many(C, A, H, G, M, V, th, X, Y, hw, L, cols, seeds, bend, wj, dry, streak, op, rag, ox, oy, k):
    """Marks that walk both ways along th (radians) and stop where the tone V changes or the frisket M ends."""
    h, w = M.shape; out = np.zeros((40, 2)); buf = np.zeros((2, 12, 2)); W = np.zeros(40)
    for j in range(X.shape[0]):
        x = X[j]; y = Y[j]; xi = int(x); yi = int(y); v0 = V[yi, xi]; st = max(1.2, L[j] / 7); m = 3; cnt = [0, 0]
        for q in range(2):
            px = x; py = y; a = th[yi, xi] + (math.pi if q else 0.)
            for i in range(m):
                px += math.cos(a) * st; py += math.sin(a) * st; ix = int(px); iy = int(py)
                if ix < 0 or iy < 0 or ix >= w or iy >= h: break
                if M[iy, ix] < .3 or V[iy, ix] != v0: break
                buf[q, i, 0] = px; buf[q, i, 1] = py; cnt[q] += 1
                na = th[iy, ix]
                if math.cos(na - a) < 0: na += math.pi
                a += math.atan2(math.sin(na - a), math.cos(na - a)) * .7 + bend[j]
        n = 0
        for i in range(cnt[1] - 1, -1, -1): out[n, 0] = buf[1, i, 0]; out[n, 1] = buf[1, i, 1]; n += 1
        out[n, 0] = x; out[n, 1] = y; n += 1
        for i in range(cnt[0]): out[n, 0] = buf[0, i, 0]; out[n, 1] = buf[0, i, 1]; n += 1
        ww = hw * wj[j]
        if n < 2:
            a = th[yi, xi]; c = math.cos(a) * ww * .5; s = math.sin(a) * ww * .5
            out[0, 0] = x - c; out[0, 1] = y - s; out[1, 0] = x + c; out[1, 1] = y + s; n = 2; ww *= .8
        for i in range(n):
            out[i, 0] += ox; out[i, 1] += oy; W[i] = ww * (.74 + .26 * math.sin(math.pi * min(1., i / (n - 1) * 1.25)))
        _mark(C, A, H, G, out, W, n, cols[j, 0], cols[j, 1], cols[j, 2], seeds[j], dry, streak, op, rag, M, ox, oy, k)


# ------------------------------------------------------------------ colour and form
FLESH = {'face', 'hand', 'neck', 'ear', 'arm', 'finger', 'thumb', 'leg'}
TREAD = [-.88, -.64, -.42, -.18, .16, .42, .74]; LEVEL = np.array([-1.1, -.80, -.56, -.30, 0, .24, .52, .85], np.float32)      # the light on a body in eight mixtures


def tone(c, k):
    """The same colour in the light (k > 0, warmer) or in the shade (k < 0, cooler and fuller): what a painter mixes, not grey. k about -1..1"""
    q = to_lab(rgb(c)); k = np.asarray(k, F); q = np.array(np.broadcast_to(q, np.broadcast_shapes(q.shape[:-1], k.shape) + (3,)))
    up, dn = np.maximum(k, 0), np.maximum(-k, 0)
    q[..., 0] = q[..., 0] + up * .55 * (.985 - q[..., 0]) - dn * .42 * q[..., 0]
    q[..., 1] = q[..., 1] * (1 - .30 * up) + .006 * dn
    q[..., 2] = q[..., 2] * (1 - .30 * up - .25 * dn) + .022 * up - .042 * dn
    return from_lab(q)


def fade(a, b, p0, p1, down=True):
    """A colour that goes from a at p0 to b at p1, downwards (or to the right); for any `colour`. a may also be a list of (place, colour)."""
    st = a if isinstance(a, list) else [(p0, a), (p1, b)]
    at = [q[0] for q in st]; lab = np.stack([to_lab(rgb(q[1])) for q in st])
    return lambda x, y: from_lab(np.stack([np.interp(y if down else x, at, lab[:, i]) for i in range(3)], -1))


def oval(x, y, rx, ry, n=36, a0=0, a1=360):
    t = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360)); return np.stack([x + rx * np.cos(t), y + ry * np.sin(t)], 1).astype(F)


def box(x, y, w, h, r=0):
    """a rectangle; r rounds its corners"""
    if not r: return F([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    q = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    return np.concatenate([oval(a, b, r, r, 6, t, t + 90) for a, b, t in q])


def lump(x, y, w, h, seed=0, rough=.12, n=28, flat=0.):
    """the outline of something grown or broken: a pebble, a clod, a loaf; flat 0..1 flattens its foot"""
    r = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, n, endpoint=False); p = r.uniform(1.9, 3.)
    R = (abs(np.cos(t)) ** p + abs(np.sin(t)) ** p) ** (-1 / p)
    for k in range(1, 5): R = R * (1 + r.normal(0, rough / k ** .5) * np.cos(k * t + r.uniform(0, 6.3)))
    q = np.stack([np.cos(t) * R * w / 2, np.sin(t) * R * h / 2], 1); q[:, 1] = np.where(q[:, 1] > 0, q[:, 1] * (1 - flat), q[:, 1]); return (q + [x, y]).astype(F)


def _tensor(g, sig, fallback=0.):
    g = cv2.GaussianBlur(g.astype(F), (0, 0), max(.8, sig * .3)); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    B = lambda a: cv2.GaussianBlur(a, (0, 0), sig)
    a, b, c = B(gx * gx), B(gx * gy), B(gy * gy); e = np.sqrt((a - c) ** 2 + 4 * b * b); k = np.clip(e / (a + c + 1e-7) * 2.2 - .3, 0, 1) * np.clip((a + c) / (np.percentile(a + c, 70) + 1e-9), 0, 1)
    ph = np.arctan2(2 * b, a - c) + np.pi; f = np.asarray(fallback, F)
    return (.5 * np.arctan2(np.sin(ph) * k + np.sin(2 * f) * (1 - k), np.cos(ph) * k + np.cos(2 * f) * (1 - k))).astype(F)


def _axis(m):
    ys, xs = np.nonzero(m[::2, ::2] > .5)
    if len(xs) < 4: return 0.
    c = np.cov(np.stack([xs, ys]).astype(np.float64)); return .5 * math.atan2(2 * c[0, 1], c[0, 0] - c[1, 1])


def _crumbs(lab, r):
    """specks of a tone smaller than about r pixels go to their neighbours"""
    r = int(r) | 1
    if r < 3: return lab
    a = lab.astype(np.uint8)
    for k in {min(r, 5), r}: a = cv2.medianBlur(a, k)
    return a.astype(F)


def _in(x, y, shape):
    return any(cv2.pointPolygonTest(np.asarray(p, F).reshape(-1, 1, 2), (float(x), float(y)), False) >= 0 for p in ([shape] if np.ndim(shape[0]) == 1 else shape))


class Sheet:
    def __init__(s, w, h, px=3, seed=1, night=False, ground=None, loose=.5, light=(-.7, -.8), clear=False):
        s.w, s.h, s.px, s.seed, s.night, s.loose, s.t0 = w, h, float(px), seed, night, loose, time.time()
        s.E = 14; s.W, s.H = int(round((w + 2 * s.E) * px)), int(round((h + 2 * s.E) * px)); s.rng = r = np.random.default_rng(seed)
        s.lamps = []; s.clear = clear; v = np.hypot(*light); s.light = (float(light[0] / v), float(light[1] / v))
        s.paper = rgb(ground if ground is not None else ('#33304a' if night else '#dba36f'))
        s.C = np.ones((s.H, s.W, 3), F) * s.paper; s.A = np.zeros((s.H, s.W), F) if clear else np.ones((s.H, s.W), F); s.T = np.zeros((s.H, s.W), F)
        k = max(1., px / 2.4); g = cv2.GaussianBlur(r.random((s.H, s.W)).astype(F), (0, 0), 1.1 * k) + 1.1 * cv2.GaussianBlur(r.random((s.H, s.W)).astype(F), (0, 0), 2.4 * k)
        g = (g - g.mean()) / g.std(); s.G = np.clip(.5 + g * .22, 0, 1).astype(F)

    # -------------------------------------------------------------- colour
    def lamp(s, x, y, r, colour='#ffc46b', power=1.):
        """A light: what is painted after this call within r points of it is lit warmly at night. By day it does nothing."""
        s.lamps.append((x, y, r, to_lab(rgb(colour)), power)); return s

    def col(s, c, lit=False, x=None, y=None):
        """A colour as it is at this hour. c (3,) or (n, 3), x and y in points. lit: it shines itself (a window, a lamp, a screen)."""
        c = rgb(c) if not isinstance(c, np.ndarray) or c.dtype == np.uint8 else c.astype(F)
        if not s.night or lit: return c
        q = to_lab(c); n = q.copy(); n[..., 0] = .15 + .43 * q[..., 0] ** 1.25; n[..., 1] = q[..., 1] * .52 - .004; n[..., 2] = q[..., 2] * .42 - .040
        if s.lamps and x is not None:
            x, y = np.asarray(x, F), np.asarray(y, F)
            for lx, ly, r, lc, p in s.lamps:
                k = np.clip(p * np.exp(-2.2 * ((x - lx) ** 2 + (y - ly) ** 2) / r ** 2), 0, 1)[..., None]
                day = q * F([.93, .9, .9]) + F([0, .35, .35]) * F([0, lc[1], lc[2]]); n = n * (1 - k) + day * k
        return from_lab(n)

    # -------------------------------------------------------------- shapes
    def _shape(s, shape, wob=0., pad=3):
        """-> (mask 0..1, x0, y0 in pixels of the sheet)"""
        k, E = s.px, s.E
        if isinstance(shape, tuple) and len(shape) == 4 and isinstance(shape[0], np.ndarray) and shape[0].ndim == 2:      # (mask, x, y, w)
            m, x, y, w = shape; W = max(1, int(round(w * k))); m = cv2.resize(m.astype(F), (W, max(1, int(round(m.shape[0] * W / m.shape[1])))), interpolation=cv2.INTER_AREA if W < m.shape[1] else cv2.INTER_LINEAR)
            x0, y0 = int(round((x + E) * k)), int(round((y + E) * k)); u, v = max(0, -x0), max(0, -y0); m = m[v:max(v, s.H - y0), u:max(u, s.W - x0)]
            return np.ascontiguousarray(m), x0 + u, y0 + v
        ps = [shape] if np.ndim(shape[0]) == 1 else shape
        def rim(p):                                    # what reaches the edge of the sheet runs over it
            p = np.array(p, np.float64); p[:, 0] = np.where(p[:, 0] <= 0, np.minimum(p[:, 0], -E), np.where(p[:, 0] >= s.w, np.maximum(p[:, 0], s.w + E), p[:, 0])); p[:, 1] = np.where(p[:, 1] <= 0, np.minimum(p[:, 1], -E), np.where(p[:, 1] >= s.h, np.maximum(p[:, 1], s.h + E), p[:, 1])); return p
        ps = [(rim(p) + E) * k for p in ps]; a = np.concatenate(ps)
        x0, y0 = (max(0, int(v) - pad) for v in np.clip(a.min(0), 0, 1e6)); x1, y1 = min(s.W, int(a[:, 0].max()) + pad), min(s.H, int(a[:, 1].max()) + pad)
        if x1 <= x0 or y1 <= y0: return np.zeros((1, 1), F), 0, 0
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [np.round((np.clip(p, -4000, 9000) - [x0, y0]) * 16).astype(np.int32) for p in ps], 255, cv2.LINE_AA, 4)
        m = m.astype(F) / 255
        if wob and min(m.shape) > 6:                  # the hand trembles
            d = wob * k; yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(F); r = int(s.rng.integers(1 << 20))
            m = cv2.remap(m, xx + noise(*m.shape, 7 * k, r) * d, yy + noise(*m.shape, 7 * k, r + 1) * d, cv2.INTER_LINEAR)
        return m, x0, y0

    def _angle(s, along, m, x0, y0):
        if along is None: along = math.degrees(_axis(m))
        if callable(along):
            yy, xx = np.mgrid[0:m.shape[0]:4, 0:m.shape[1]:4]; a = np.radians(np.broadcast_to(np.asarray(along((xx + x0) / s.px - s.E, (yy + y0) / s.px - s.E), F), xx.shape))
            c, d = (cv2.resize(f(2 * a).astype(F), m.shape[::-1], interpolation=cv2.INTER_LINEAR) for f in (np.cos, np.sin)); return .5 * np.arctan2(d, c)
        if isinstance(along, np.ndarray): return np.radians(cv2.resize(along.astype(F), m.shape[::-1], interpolation=cv2.INTER_NEAREST))
        return np.full(m.shape, math.radians(along), F)

    def _flat(s, m, x0, y0, c, lit=False, op=1.):
        """an even coat of thin paint under the marks"""
        h, w = m.shape; S = (slice(y0, y0 + h), slice(x0, x0 + w)); a = m * op; yy = (np.arange(0, h, 8) + y0) / s.px - s.E; xx = (np.arange(0, w, 8) + x0) / s.px - s.E
        if callable(c) or (s.night and s.lamps and not lit):
            X, Y = np.meshgrid(xx, yy); q = c(X, Y) if callable(c) else np.broadcast_to(rgb(c), X.shape + (3,)); q = cv2.resize(s.col(np.asarray(q, F), lit, X, Y), (w, h), interpolation=cv2.INTER_LINEAR)
        else: q = s.col(c, lit)
        o = s.A[S]; z = o + a - o * a; s.C[S] += (q - s.C[S]) * (a / np.maximum(z, 1e-4))[..., None]; s.A[S] = z

    def _tints(s, m, x0, y0, V, cols, lit=False, k=-.06):
        """thin paint in the colour of each tone, so that no hole stays between the marks"""
        if cols is None: return
        h, w = m.shape; S = (slice(y0, y0 + h), slice(x0, x0 + w)); q = tone(cols, k)[V.astype(int)]
        if s.night and not lit:
            X, Y = np.meshgrid((np.arange(w) + x0) / s.px - s.E, (np.arange(h) + y0) / s.px - s.E); q = s.col(q, lit, X, Y)
        o = s.A[S]; z = o + m - o * m; s.C[S] += (q - s.C[S]) * (m / np.maximum(z, 1e-4))[..., None]; s.A[S] = z

    def _paint(s, m, x0, y0, pick, th, size, ratio=5., gaps=.07, V=None, dry=.25, streak=.045, jit=.03, hue=.007, rag=.6, op=1., where=None, lit=False, order=None, wander=0., bend=.05):
        """The one place where paint is laid. pick(xi, yi) -> colours (n, 3) at pixels of the window; size: width of the brush in points; gaps: the share left open."""
        r = s.rng; k = s.px; hw = max(.55, size * k / 2); h, w = m.shape; cover = -math.log(np.clip(gaps, .002, .9)); L = max(2., hw * 2 * ratio)
        a = L * hw * 1.7 / cover; sy = max(1., math.sqrt(a / 1.6)); sx = sy * 1.6
        gy, gx = np.mgrid[sy * r.random():h:sy, sx * r.random():w:sx]; X = (gx + r.uniform(-.6, .6, gx.shape) * sx).ravel(); Y = (gy + r.uniform(-.6, .6, gy.shape) * sy).ravel()
        o = (X >= 0) & (Y >= 0) & (X < w - .01) & (Y < h - .01); X, Y = X[o], Y[o]; xi, yi = X.astype(int), Y.astype(int); o = m[yi, xi] > .35
        if where is not None: o &= where[yi, xi]
        X, Y, xi, yi = X[o], Y[o], xi[o], yi[o]; n = len(X)
        if not n: return
        if wander: th = th + noise(h, w, max(4., 9 * hw), int(r.integers(1 << 20))) * F(wander)
        c = s.col(np.asarray(pick(xi, yi), F).reshape(-1, 3), lit, (X + x0) / k - s.E, (Y + y0) / k - s.E)
        q = to_lab(c); q[:, 0] *= 1 + r.normal(0, jit, n); q[:, 1:] += r.normal(0, hue, (n, 2)); c = from_lab(q)
        o = r.permutation(n) if order is None else np.argsort(order(xi, yi) + r.normal(0, .12, n))
        _many(s.C, s.A, s.T, s.G, m, np.zeros((h, w), F) if V is None else V, th.astype(F), X[o], Y[o], hw, L * r.uniform(.6, 1.35, n), c[o].astype(np.float64), r.integers(1, 1 << 20, n), r.normal(0, bend, n), r.uniform(.75, 1.2, n), dry, streak, op, rag, x0, y0, k)

    def form(s, m, soft=.5):
        """How a full body with this outline would lie in the light, -1 (shade) .. 1 (light)"""
        d = cv2.distanceTransform((np.pad(m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]; R = max(1., d.max()); z = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) * R
        z = cv2.GaussianBlur(z, (0, 0), max(.8, R * .22 * soft * 2)); gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1) / 8
        return (-(gx * s.light[0] + gy * s.light[1]) * 1.35 / np.sqrt(1 + gx * gx + gy * gy)).astype(F), z

    # -------------------------------------------------------------- the calls that carry a picture
    def area(s, shape, colour, along=None, size=None, gaps=None, round=0., tones=None, under=True, edge=.5, dry=None, ratio=5., jit=.03, hue=.007, wander=.12, lit=False, op=1., fine=True):
        """Fills anything."""
        m, x0, y0 = s._shape(shape, edge)
        on = m > .5; n = on.sum()
        if n < 2: return s
        k = s.px; thick = 2 * cv2.distanceTransform(on.astype(np.uint8), cv2.DIST_L2, 3).max() / k
        size = size or float(np.clip(thick * (.19 if round else .34), 1.1, 34) * (.8 + .4 * s.loose)); gaps = (.02 + .11 * s.loose if thick > 60 else .05) if gaps is None else gaps; dry = (.12 + .4 * s.loose) if dry is None else dry
        pic = isinstance(colour, np.ndarray) and colour.ndim == 3; V = None
        if pic: R = cv2.resize(colour[..., :3].astype(F) / (255. if colour.dtype == np.uint8 else 1.), m.shape[::-1], interpolation=cv2.INTER_AREA); base = lambda xi, yi: R[yi, xi]
        elif callable(colour): base = lambda xi, yi: np.asarray(colour((xi + x0) / k - s.E, (yi + y0) / k - s.E), F)
        else: c0 = rgb(colour); base = lambda xi, yi: np.broadcast_to(c0, (len(xi), 3))
        th = None; T = None
        if round:
            T, z = s.form(m); T = T * min(1.3, abs(round) * 1.3) + .05 * noise(*m.shape, max(3, thick * k * .12), int(s.rng.integers(1 << 20)))
            if along is None: th = _tensor(z / max(1e-6, z.max()), max(1.5, thick * k * .08), _axis(m))
        elif tones:                                    # an even colour broken into a few tones in large patches
            T = .30 * noise(*m.shape, (max(4, size * k * 1.6), max(4, size * k * 5)), int(s.rng.integers(1 << 20)))
        if T is not None:
            cut = [-.42, -.10, .34, .74] if (tones or 5) >= 5 else [-.30, .30, .70] if tones == 4 else [-.25, .32]
            val = F([-.95, -.5, 0, .42, .85]) if len(cut) == 4 else F([-.65, 0, .4, .8]) if len(cut) == 3 else F([-.55, 0, .42])
            val = val if round else val * F(.42)       # an even thing stays even
            V = _crumbs(np.digitize(T, cut), size * k * .5); flat = base; base = lambda xi, yi: tone(flat(xi, yi), val[V[yi, xi].astype(int)])
        if th is None: th = s._angle(along, m, x0, y0)
        if under is True: under = None if thick > 60 and not s.clear and not round else (lambda x, y: tone(colour(x, y), -.28)) if callable(colour) else tone(c0, -.28) if not pic else tone(R[on].mean(0), -.2)
        if under is not None and under is not False: s._flat(m, x0, y0, under, lit)
        if round and under is not None and under is not False: s._tints(m, x0, y0, V, tone(c0, val) if not callable(colour) and not pic else None, lit)
        kw = dict(V=V, dry=dry, jit=jit, hue=hue, lit=lit, op=op, wander=wander)
        s._paint(m, x0, y0, base, th, size, ratio, gaps, **kw)
        if fine and size > 2.2 and (V is not None or pic): s._paint(m, x0, y0, base, th, size * .5, ratio * .8, .55, **kw)
        return s

    def line(s, points, width, colour, end=None, mid=None, dry=.25, lit=False, smooth=True, op=1., streak=.04):
        """A stroke: width at its start, middle and end in points."""
        p = np.asarray(points, F); p = curve(p, 5) if smooth and len(p) > 2 else p; n = len(p); end = width if end is None else end
        W = np.interp(np.linspace(0, 1, n), [0, .5, 1], [width, (width + end) / 2 if mid is None else mid, end]) * s.px / 2; q = (p.astype(np.float64) + s.E) * s.px; a = q[n // 2] / s.px - s.E
        c = s.col(rgb(colour), lit, a[0], a[1]).ravel(); x0, y0 = np.maximum(0, (q.min(0) - W.max() - 3)).astype(int); x1, y1 = (q.max(0) + W.max() + 4).astype(int)
        M = np.ones((max(1, min(s.H, y1) - y0), max(1, min(s.W, x1) - x0)), F); op *= min(1., W.max() / .5)
        for i in range(0, max(1, n - 1), 24):          # long strokes in lengths, so that each looks only at its own ground
            j = min(n, i + 25); _mark(s.C, s.A, s.T, s.G, q[i:j], np.maximum(W[i:j], .42), j - i, float(c[0]), float(c[1]), float(c[2]), int(s.rng.integers(1 << 20)), dry if j == n else 0., streak, op, .4 if j == n else 0., M, int(x0), int(y0), s.px)
        return s

    def dabs(s, xy, length, width, colours, angle=0., dry=.2, bend=.1, lit=False):
        """Many short touches at once: xy (n, 2); length, width, angle, colours one for all or one for each."""
        p = np.atleast_2d(np.asarray(xy, np.float64)); n = len(p); a = np.radians(np.broadcast_to(angle, n)); l = np.broadcast_to(length, n) / 2; w = np.broadcast_to(width, n) * s.px / 2
        c = s.col(np.broadcast_to(np.asarray(colours, F) if not isinstance(colours, str) else rgb(colours), (n, 3)).astype(F), lit, p[:, 0], p[:, 1]).astype(np.float64); d = np.stack([np.cos(a), np.sin(a)], 1) * l[:, None]; u = np.stack([-d[:, 1], d[:, 0]], 1) * s.rng.normal(0, bend * 2, n)[:, None]
        M = np.ones((s.H, s.W), F); sd = s.rng.integers(1, 1 << 20, n)
        for i in range(n):
            q = (np.stack([p[i] - d[i], p[i] + u[i], p[i] + d[i]]) + s.E) * s.px
            _mark(s.C, s.A, s.T, s.G, q, np.maximum(w[i] * np.array([.65, 1, .6]), .4), 3, c[i, 0], c[i, 1], c[i, 2], int(sd[i]), dry, .05, 1., .4, M, 0, 0, s.px)
        return s

    def after(s, photo, x, y, w, h=None, tones=5, kinds=4, size=None, detail=.5, contrast=1.15, colour=1.15, ramps=None, flip=False, turn=0, shadow=None, lit=False, light=0., edge=.35):
        """Any thing after a cut-out photograph; x, y its left upper corner, w its width. Returns the outline's box (x, y, w, h)."""
        im = cutout(photo) if isinstance(photo, str) else np.asarray(photo, F)
        if flip: im = im[:, ::-1]
        if turn:
            H, W = im.shape[:2]; a = math.radians(turn); W2, H2 = int(abs(W * math.cos(a)) + abs(H * math.sin(a))) + 2, int(abs(H * math.cos(a)) + abs(W * math.sin(a))) + 2; t = cv2.getRotationMatrix2D((W / 2, H / 2), -turn, 1); t[:, 2] += [(W2 - W) / 2, (H2 - H) / 2]
            p = im.copy(); p[..., :3] *= p[..., 3:]; p = cv2.warpAffine(p, t, (W2, H2), flags=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:], 1e-3); im = p
        h = h or w * im.shape[0] / im.shape[1]; k = s.px; W, H = max(4, int(round(w * k))), max(4, int(round(h * k))); q = max(1., 300 / max(W, H)) if max(W, H) < 300 else 1.
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if W < im.shape[1] else cv2.INTER_CUBIC).clip(0, 1); pad = 4; im = np.pad(im, ((pad, pad), (pad, pad), (0, 0)))
        x0, y0 = int(round((x + s.E) * k)) - pad, int(round((y + s.E) * k)) - pad; u, v = max(0, -x0), max(0, -y0); full = im
        im = im[v:max(v + 1, s.H - y0), u:max(u + 1, s.W - x0)]; x0 += u; y0 += v; al = np.ascontiguousarray(im[..., 3]); on = al > .5
        if on.sum() < 9: return x, y, w, h
        size = size or float(np.clip(min(w, h) * .085, 1.3, 11) * (.75 + .5 * s.loose))
        wt = al + 1e-3; lab0 = to_lab(im[..., :3]); B = lambda sg: cv2.GaussianBlur(lab0 * wt[..., None], (0, 0), sg) / cv2.GaussianBlur(wt, (0, 0), sg)[..., None]
        # 1. few tones: the kinds of colour in it, and for each its lights and darks
        g = B(max(.7, size * k * .14)); P = g[on]; r = np.random.default_rng(3); P = P[r.permutation(len(P))[:9000]]; lo, hi = np.percentile(P[:, 0], [1.5, 98.5]); mid = (lo + hi) / 2
        Z = (P * F([.35, 2.6, 2.6])).astype(F); kinds = min(kinds, max(1, len(Z) // 20)); cv2.setRNGSeed(5)
        _, lb, ce = cv2.kmeans(Z, kinds, None, (3, 30, 1e-4), 2, cv2.KMEANS_PP_CENTERS); lb = lb.ravel(); tab, own = [], []
        for i in range(kinds):
            q = P[lb == i]
            if len(q) < 3: continue
            t = max(2, min(tones, int(np.ceil((np.percentile(q[:, 0], 96) - np.percentile(q[:, 0], 4)) / .085)) + 1)); _, l2, c2 = cv2.kmeans(q[:, :1].copy(), min(t, len(q)), None, (3, 20, 1e-4), 1, cv2.KMEANS_PP_CENTERS)
            for j in range(len(c2)):
                z = q[l2.ravel() == j]
                if len(z): tab.append(np.median(z, 0)); own.append(i)
        tab = F(tab); true = tab.copy(); sp = np.clip((tab[:, 0] - mid) / max(.04, (hi - lo) / 2), -1.2, 1.2)
        tab[:, 0] = np.clip(mid + (tab[:, 0] - mid) * contrast + .03 * sp + light, .06, .985); tab[:, 1:] *= colour; tab[:, 2] += .014 * sp; tab[:, 1] += .004 * sp     # lights warmer, shades cooler
        if ramps is not None:                           # tones chosen by hand, dark to light, spread over the thing's own lights and darks
            rp = np.stack([to_lab(rgb(c)) for c in ramps]); f = np.clip((true[:, 0] - lo) / (hi - lo), 0, 1) * (len(rp) - 1); tab = np.stack([np.interp(f, np.arange(len(rp)), rp[:, i]) for i in range(3)], 1).astype(F)
        cols = from_lab(tab); near = lambda a: np.argmin(((a[..., None, :] - true) * F([1.3, 2, 2])) ** 2 @ F([1, 1, 1]), -1).astype(F) if len(a) else a
        def label(sg):
            a = B(sg).reshape(-1, 3); out = np.empty(len(a), F)
            for i in range(0, len(a), 200000): out[i:i + 200000] = near(a[i:i + 200000])
            return out.reshape(al.shape)
        if shadow:                                      # (dx, dy) in points
            sm = cv2.warpAffine(al, F([[1, 0, 0], [0, 1, 0]]), al.shape[::-1]); s.area((sm, x0 / k - s.E + shadow[0], y0 / k - s.E + shadow[1], al.shape[1] / k), '#4a4058', size=max(1.5, size), under=False, gaps=.02, op=.55, dry=.1, along=0)
        if edge and min(al.shape) > 20:
            yy, xx = np.mgrid[0:al.shape[0], 0:al.shape[1]].astype(F); al = cv2.remap(al, xx + noise(*al.shape, 5 * k, 7) * edge * k * .6, yy + noise(*al.shape, 5 * k, 8) * edge * k * .6, cv2.INTER_LINEAR)
        gl = B(max(.8, size * k * .10))[..., 0]; th = _tensor(gl * wt, max(1.2, size * k * .55), _axis(al)); kw = dict(lit=lit, wander=0., bend=.03)
        # 2. the masses, 3. what breaks them, 4. only where the eye finds something: small touches of the same few colours
        V = _crumbs(label(max(.6, size * k * .30)), size * k * .6); pk = lambda V: lambda xi, yi: cols[V[yi, xi].astype(int)]
        s._tints(al, x0, y0, V, cols, lit)
        s._paint(al, x0, y0, pk(V), th, size, 4.5, .06, V=V, dry=.25, jit=.022, hue=.010, **kw)
        s._paint(al, x0, y0, pk(V), th, size * .55, 4., .22, V=V, dry=.35, jit=.02, hue=.008, **kw)
        z = size * .55
        for i, f in enumerate((.42, .2)):
            zz = max(.75 / min(k, 1.5), size * f)
            if zz >= z * .95 or (i == 1 and detail < .3): continue
            z = zz; V2 = _crumbs(label(max(.45, z * k * .30)), z * k * .55); S = (slice(y0, y0 + al.shape[0]), slice(x0, x0 + al.shape[1]))
            have = cv2.GaussianBlur(to_lab(s.C[S]), (0, 0), max(.5, z * k * .25)); want = to_lab(s.col(cols, lit))[V2.astype(int)]
            if s.night and s.lamps and not lit: wrong = V2 != V
            else: wrong = np.sqrt((((have - want) * F([1, 1.4, 1.4])) ** 2).sum(-1)) > (.115 if i else .085) * (1.5 - detail)
            th2 = _tensor(B(max(.6, z * k * .2))[..., 0] * wt, max(1., z * k * .6), _axis(al)); s._paint(al, x0, y0, pk(V2), th2, z, 3.6, .035, V=V2, dry=.2, jit=.015, hue=.006, where=wrong, **kw); V = V2
        return x, y, w, h

    def words(s, text, font, size, x, y, colour='#f8eeda', align='left', track=0., lit=True, width=None, lead=1.25, back=None):
        """Letters painted with a flat brush; x, y: the baseline. Large ones show the bristles, small ones stay calm. width: breaks the lines there. back: a colour laid softly behind each letter. Returns the box (x, y, w, h)."""
        k = s.px; f = ImageFont.truetype(font, max(4, int(round(size * k * 2)))); wid = lambda t: sum(f.getlength(c) for c in t) / 2 / k + track * max(0, len(t) - 1) if track else f.getlength(t) / 2 / k; rows = []
        for par in text.split('\n'):
            row = ''
            for wd in par.split(' '):
                if width and row and wid(row + ' ' + wd) > width: rows.append(row); row = wd
                else: row = (row + ' ' + wd) if row else wd
            rows.append(row)
        bx = [1e9, 1e9, -1e9, -1e9]
        for i, t in enumerate(rows):
            tw = wid(t); X = x - (tw if align == 'right' else tw / 2 if align in ('middle', 'center') else 0); Y = y + i * size * lead; p = int(size * k * .5); W, H = int(tw * k * 2) + 4 * p, int(size * k * 3.6)
            im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); bl = int(size * k * 2.3); px = 2. * p
            if track:
                for c in t: d.text((px, bl), c, 255, f, anchor='ls'); px += f.getlength(c) + track * k * 2
            else: d.text((px, bl), t, 255, f, anchor='ls')
            m = cv2.resize(np.asarray(im, F) / 255, (W // 2, H // 2), interpolation=cv2.INTER_AREA); x0, y0 = int(round((X + s.E) * k)) - p, int(round((Y + s.E) * k)) - bl // 2
            u, v = max(0, -x0), max(0, -y0); m = np.ascontiguousarray(m[v:max(v + 1, s.H - y0), u:max(u + 1, s.W - x0)]); x0 += u; y0 += v
            if m.max() < .1: continue
            d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5); stem = 2 * np.percentile(d[d > 0], 92) if (d > 0).any() else 1
            if back is not None: s._flat(np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))), (0, 0), max(1, size * k * .07)) * 1.2, 0, 1), x0, y0, back, True, .7)
            if size >= 24:
                th = _tensor(m, max(1.2, stem * .42), math.radians(80)); yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(F); c, e = np.cos(th), np.sin(th); a = min(1.1, size * .018) * k      # ends run out in bristles
                n = noise(*m.shape, max(1., .5 * k), 5) * (.6 + .4 * noise(*m.shape, 8 * k, 6)); m = cv2.remap(m, xx + c * n * a, yy + e * n * a, cv2.INTER_LINEAR); c0 = rgb(colour)
                s._flat(m, x0, y0, tone(c0, -.10), lit); s._paint(m, x0, y0, lambda xi, yi: np.broadcast_to(c0, (len(xi), 3)), th, stem / k * .62, 5, .05, dry=.18, jit=.012, hue=.004, streak=.05, lit=lit, bend=0.)
            else:
                s._flat(np.clip(m * 1.15, 0, 1), x0, y0, colour, lit); h, w = m.shape; g = s.G[y0:y0 + h, x0:x0 + w]; s.C[y0:y0 + h, x0:x0 + w] *= 1 + (.05 * m * (g - .5))[..., None]
            s.T[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] *= 1 - .8 * m; bx = [min(bx[0], X), min(bx[1], Y - size), max(bx[2], X + tw), max(bx[3], Y + size * .25)]
        return bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1]

    def _figure(s, p, r, m, x0, y0, lit):
        """One part with its relief: a coat in seven mixed tones, then strokes round the form that keep to their tone, hair along its strands."""
        n = p.get('name', ''); flesh = n in FLESH; hair = n in ('hair', 'beard'); h, w = m.shape; k = s.px; X, Y = np.meshgrid((np.arange(w) + x0 + .5) / k - s.E, (np.arange(h) + y0 + .5) / k - s.E); T, C, way = r.at(p['outline'], X, Y, p['colour'])
        th = 2 * cv2.distanceTransform((np.pad(m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 3).max() / k; T = cv2.GaussianBlur(T, (0, 0), max(.5, min(.6, th * .02) * k)) + .03 * noise(h, w, max(2., 3 * k), int(s.rng.integers(1 << 20)))
        V = np.digitize(T, TREAD).astype(F); K = LEVEL[V.astype(int)] * (.8 if flesh else 1.); q = tone(C, K); a = np.radians(way) + (0 if hair or flesh or n in ('hat', 'beanie') else math.pi / 2)
        S_ = (slice(y0, y0 + h), slice(x0, x0 + w)); z = s.col(q.reshape(-1, 3), lit, X.ravel(), Y.ravel()).reshape(h, w, 3) if s.night and s.lamps and not lit else s.col(q, lit); o = s.A[S_]; u = o + m - o * m; s.C[S_] += (z - s.C[S_]) * (m / np.maximum(u, 1e-4))[..., None]; s.A[S_] = u
        pick = lambda xi, yi: q[yi, xi]; sz = float(np.clip(th * (.16 if flesh else .13), .75, 4.2)); kw = dict(V=V, lit=lit, hue=.003 if flesh else .008)
        if th > 2: s._paint(m, x0, y0, pick, a.astype(F), sz if not hair else min(sz, 1.3), 4 if not hair else 8, .30, dry=.3, jit=.012 if flesh else .03, bend=.08, **kw)
        for l, t, wd, col in r.seams(p['outline']): c = p['colour'] if col is None else col; s.line(l, max(.42, wd * .8), tone(c, t * (1.15 if t < 0 else .9)), end=max(.3, wd * .5), mid=max(.45, wd), dry=.12, lit=lit, smooth=len(l) < 12)
        for x, y, d, col in r.dots(p['outline']): s.area(oval(x, y, max(.7, d), max(.7, d)), col, under=True, edge=0, gaps=.02, lit=lit)

    def person(s, parts, lit=False):
        """A figure from people.py: cloth and hair in seven tones, painted round the form; small ones flat, with a warm edge on the side of the light."""
        if not parts: return s
        a = np.concatenate([np.asarray(p['outline'], F) for p in parts]); big = float(np.ptp(a[:, 1]))
        for p in parts:                                # the dark place under what touches the ground
            r = p.get('relief'); t = r.touch(p['outline']) if r is not None and r.fits(p['outline']) else None
            if t is not None: s.shadow(t, 0, 0, op=.55)
        for p in parts:
            o = np.asarray(p['outline'], F); c = rgb(p['colour']); m, x0, y0 = s._shape(o); r = p.get('relief')
            if r is not None and r.skip: continue
            if r is not None and r.fits(p['outline']) and (m > .5).sum() > 12: s._figure(p, r, m, x0, y0, lit); continue
            if (m > .5).sum() < 2: s.area(o, c, edge=0, lit=lit); continue
            th = 2 * cv2.distanceTransform((np.pad(m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 3).max() / s.px; skin = p.get('name', '') in ('face', 'hand', 'head', 'neck', 'ear', 'foot', 'arm', 'leg', 'skin', 'eye', 'mouth', 'nose', 'brow'); al = p.get('along'); al = al if al is not None else math.degrees(_axis(m))
            sz = float(np.clip(th * (.42 if not skin else .34), .7, 9)); e = 0. if th < 5 else .12
            s._flat(m, x0, y0, c, lit); ang = s._angle(al, m, x0, y0)
            if th > 1.2: s._paint(m, x0, y0, lambda xi, yi: np.broadcast_to(c, (len(xi), 3)), ang, sz, 5, .12, dry=.15, jit=.012 if skin else .03, hue=.003 if skin else .01, lit=lit)
            lum = to_lab(c)[0]
            if th > 3.2:                               # light from its side, thin and broken
                q = s.light; d = min(2.6, th * .13) * s.px; M = cv2.warpAffine(m, F([[1, 0, -q[0] * d], [0, 1, -q[1] * d]]), m.shape[::-1]); rim = np.clip(m - M, 0, 1); up = tone(c, .30 if skin else .42)
                s._paint(rim, x0, y0, lambda xi, yi: np.broadcast_to(up, (len(xi), 3)), _tensor(m, max(1., sz * s.px * .5), math.radians(al)), max(.7, d / s.px * 1.1), 6, .25, dry=.3, jit=.01, hue=.004, lit=lit)
            sh = p.get('shade')
            for q in ([] if sh is None else sh if np.ndim(sh[0]) == 2 else [sh]):
                M, a0, b0 = s._shape(np.asarray(q, F)); f = np.zeros_like(m); u, v = a0 - x0, b0 - y0; H, W = f.shape; u0, v0, u1, v1 = max(0, u), max(0, v), min(W, u + M.shape[1]), min(H, v + M.shape[0])
                if u1 > u0 and v1 > v0: f[v0:v1, u0:u1] = M[v0 - v:v1 - v, u0 - u:u1 - u]
                f *= m; dk = tone(c, -.30 if skin else -.48); s._flat(f, x0, y0, dk, lit); s._paint(f, x0, y0, lambda xi, yi: np.broadcast_to(dk, (len(xi), 3)), ang, max(.7, sz * .8), 5, .2, dry=.25, jit=.012, hue=.005, lit=lit)
            for q in (p.get('lines') or []):
                if len(q) > 1: w = float(np.clip(big * .0052, .45, 2.2)); s.line(q, w, tone(c, -.7 if lum > .32 else .35), end=w * .45, dry=.1, lit=lit, smooth=len(q) < 12)
        return s

    # -------------------------------------------------------------- things
    def _labels(s, m, x0, y0, V, cols, angle, size, ratio=4., gaps=.08, lit=False, **k):
        """a mask, a map of tones 0.. and a colour for each: thin coat, then marks"""
        cols = np.stack([rgb(c) for c in cols]) if not isinstance(cols, np.ndarray) else cols; s._tints(m, x0, y0, V, cols, lit)
        s._paint(m, x0, y0, lambda xi, yi: cols[V[yi, xi].astype(int)], angle if isinstance(angle, np.ndarray) else np.full(m.shape, math.radians(angle), F), size, ratio, gaps, V=V, lit=lit, **k)

    def sky(s, y0=0, y1=300, colours=('#3f7fc0', '#7fb2d8', '#dfe3d0'), size=26, tilt=6, gaps=.05, stars=70, moon=None):
        """Broad strokes from colours[0] above to the last at the horizon y1; the ground shines through. At night: its own blues, stars, moon=(x, y, r)."""
        if s.night: colours = ('#141b3f', '#22305e', '#4a5684')
        n = len(colours); f = fade([(y0 + (y1 - y0) * i / (n - 1), c) for i, c in enumerate(colours)], None, 0, 0); a = s.rng.uniform(0, 6)
        s.area(box(0, y0, s.w, y1 - y0), f, along=lambda x, y: tilt * np.sin(x / s.w * 4 + y / 130 + a), size=size, gaps=gaps, jit=.028, hue=.008, ratio=6, lit=True, wander=.1, under=fade(f(np.zeros(1), F([y0]))[0], f(np.zeros(1), F([y1]))[0], y0, y1) if gaps <= .03 else None)
        if s.night:
            if moon: s.area(oval(*moon[:2], moon[2] * 2.1, moon[2] * 2.1), blend(f(np.zeros(1), F([moon[1]]))[0], '#f3e3b0', .16), size=9, gaps=.12, under=False, lit=True, along=lambda x, y: np.degrees(np.arctan2(y - moon[1], x - moon[0])) + 90); s.area(oval(*moon[:2], moon[2], moon[2]), '#f6e7bd', along=-25, size=moon[2] * .5, lit=True)
            p = np.stack([s.rng.uniform(0, s.w, stars), y0 + (y1 - y0) * .8 * s.rng.beta(1, 1.6, stars)], 1); q = s.rng.uniform(.7, 2.1, stars); s.dabs(p, q, q * .8, '#efe6cf', lit=True)
        return s

    def cloud(s, x, y, w, kind='cumulus', colours=('#8ea6c6', '#b9c6d8', '#e3ddd3', '#fbf2df'), seed=0, h=None, size=None):
        """x, y: the middle of its foot. cumulus: heaps on a flat foot; veil: long thin wisps; bank: a low grey layer. colours dark to light"""
        if s.night: colours = [blend(c, '#232f5c', .72) for c in colours]
        r = np.random.default_rng(seed + 31); k = s.px; cols = np.stack([rgb(c) for c in colours])
        if kind == 'veil':
            for i in range(int(6 + w / 26)):
                a, l, yy = r.normal(0, w * .24), w * r.uniform(.15, .45), y + r.normal(0, w * .045); s.line([(x + a - l / 2, yy + l * .05), (x + a, yy - l * .015), (x + a + l / 2, yy - l * .06)], r.uniform(1.5, 5), cols[r.integers(1, 4)], end=.8, mid=r.uniform(4, 9), dry=.85, lit=True, op=.75)
            return s
        h = h or w * (.42 if kind == 'cumulus' else .16); W, H = int(w * 1.12 * k), int(h * 1.35 * k); xx = np.linspace(-.56, .56, W, dtype=F); top = np.zeros(W, F)
        nt = int(r.integers(4, 7)); big = r.integers(0, nt)
        for i in range(nt):                            # towers of unequal height side by side, steep on one side
            c, b, a = (i / (nt - 1) - .5) * .66 + r.normal(0, .02), r.uniform(.12, .17), 1. if i == big else r.uniform(.5, .82) * (1 - .35 * (i in (0, nt - 1))); d = xx - c; top = np.maximum(top, a * np.sqrt(np.clip(1 - (d / (b * np.where(d < 0, r.uniform(.85, 1.3), r.uniform(.85, 1.3)))) ** 2, 0, 1)))
        top = np.maximum(top, .36 * np.clip(1 - np.abs(xx / .5) ** 3, 0, 1)); yy = np.linspace(1.3, -.05, H, dtype=F)[:, None]
        b = sum(a * (1 - np.abs(noise(H, W, max(2., h * k * f), seed + i)) * 1.25) for i, (f, a) in enumerate(((.42, .5), (.2, .32), (.09, .16)))); foot = .05 + .035 * noise(1, W, h * k * .5, seed + 9)
        d = np.minimum(top[None] / max(.3, top.max()) - yy + .22 * b - .12, (yy - foot) * 5 + .06 * b).astype(F); m = np.clip(d * 14 + .5, 0, 1).astype(F); m = cv2.GaussianBlur(m, (0, 0), max(.6, .35 * k))
        z = cv2.GaussianBlur(np.clip(d, -.1, .45) + .30 * b, (0, 0), h * k * .035); gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0), cv2.Sobel(z, cv2.CV_32F, 0, 1); q = -(gx * s.light[0] + gy * s.light[1]); q = cv2.GaussianBlur(q / (q[m > .5].std() + 1e-6), (0, 0), h * k * .02) if (m > .5).any() else q
        V = _crumbs(np.digitize(.42 * q + 1.5 * (yy - .42) + .25, [-.55, -.12, .35]), h * k * .05); z = size or max(3., h * .13); x0, y0 = int((x + s.E) * k - W / 2), int((y + s.E) * k - H * 1.3 / 1.35); u, v = max(0, -x0), max(0, -y0); m, V, q2 = (np.ascontiguousarray(a[v:max(v + 1, s.H - y0), u:max(u + 1, s.W - x0)]) for a in (m, V, b))
        if min(m.shape) < 3: return s
        s._labels(m, x0 + u, y0 + v, V, cols, _tensor(q2, h * k * .06, .1), z, 2.6, .10, lit=True, dry=.4, jit=.012, hue=.004); return s

    def hills(s, lines, y1, near='#c98f3a', far='#8fa6cc', x0=None, x1=None, slope=None, size=None, tones=True, light=None):
        """Ridges, far to near. lines: a list of ridge lines (points from left to right) or of (line, metres) as Panorama.layers gives after place(); each is filled down to y1. near, far: colours; a list gives one colour for each."""
        ls = [(q[0], q[1]) if isinstance(q, tuple) else (q, None) for q in lines]; n = len(ls); ds = [d for _, d in ls if d]
        for i, (q, d) in enumerate(ls):
            q = np.asarray(q, F); t = (math.log(d / min(ds)) / max(.1, math.log(max(ds) / min(ds) + 1e-6)) if d and len(ds) > 1 else 1 - i / max(1, n - 1)) if n > 1 else 0.; c = rgb(near[i]) if isinstance(near, (list, tuple)) and len(near) == n and not np.isscalar(near[0]) else blend(near, far, t)
            sh = np.concatenate([q, [[q[-1, 0], y1], [q[0, 0], y1]]]); m, a, b = s._shape(sh, .4); k = s.px; hh = max(8, y1 - q[:, 1].min()); g = np.interp((np.arange(m.shape[1]) + a) / k - s.E, q[:, 0], np.gradient(cv2.GaussianBlur(q[:, 1:2], (1, 9), 2)[:, 0], q[:, 0] + np.arange(len(q)) * 1e-4))
            an = np.arctan(np.clip(g * 1.7, -1.3, 1.3)).astype(F)[None].repeat(m.shape[0], 0); w = noise(*m.shape, (max(3, hh * k * .10), max(3, hh * k * .22)), s.seed + i * 7, 2); an = an + .35 * w                       # gullies run down the slope
            T = noise(*m.shape, (max(3, hh * k * .34), max(3, hh * k * .22)), s.seed + i, 2) * .42 + np.clip(cv2.GaussianBlur(np.asarray(g, F)[None], (0, 0), max(1, hh * k * .06))[0] * -s.light[0] * 2.2, -.55, .55)[None]; V = _crumbs(np.digitize(T, [-.45, .15, .62]), max(3, hh * k * .02)); f = 1 - .72 * t; z = size or float(np.clip(hh * .055, 2, 13))
            s._labels(m, a, b, V, np.stack([tone(c, v * f) for v in (-.55, -.18, .18, .50)]), slope if slope is not None else an, z, 4, .10, dry=.35, jit=.02, hue=.008); s._paint(m, a, b, lambda xi, yi: tone(c, F([-.55, -.18, .18, .5])[V[yi, xi].astype(int)] * f + .07), an, z * .5, 4, .72, V=V, dry=.5, jit=.03, hue=.010)
        return s

    KINDS = dict(  # crown (height of its foot 0..1, outline: width at heights), width to height, clumps, touch: length, width, angle; colours dark, middle, light, brightest; bark
        oak=dict(foot=.20, crown=[.75, 1, 1, .92, .7, .3], wide=1.0, clumps=17, touch=(.050, .024, 35), c=['#2f3d2a', '#4f6a35', '#7f9445', '#b6bb62'], bark='#5a4438'),
        birch=dict(foot=.16, crown=[.45, .85, .95, .8, .55, .2], wide=.52, clumps=16, touch=(.045, .014, 78), c=['#5b6a35', '#8c9a45', '#bcbf57', '#e3db85'], bark='#e8e0d2'),
        larch=dict(foot=.08, crown=[1, .85, .66, .47, .28, .07], wide=.55, clumps=20, touch=(.050, .013, 20), c=['#66602a', '#a18a34', '#d0ab44', '#efd07c'], bark='#4a352c'),
        spruce=dict(foot=.05, crown=[1, .85, .67, .48, .28, .06], wide=.46, clumps=22, touch=(.055, .017, 28), c=['#1c3335', '#2b4d42', '#456f4c', '#7a9660'], bark='#3d2e2a'),
        pine=dict(foot=.50, crown=[.55, .95, 1, .8, .45], wide=.62, clumps=11, touch=(.036, .013, 8), c=['#1f3636', '#32543f', '#54764a', '#8fa35d'], bark='#a8613c'),
        poplar=dict(foot=.06, crown=[.6, .95, 1, .9, .7, .25], wide=.22, clumps=18, touch=(.040, .014, 82), c=['#38492b', '#60793a', '#94a24b', '#c6c56d'], bark='#5b4a3c'),
        cypress=dict(foot=.03, crown=[.7, 1, .95, .75, .45, .08], wide=.17, clumps=16, touch=(.055, .012, 88), c=['#1d3230', '#2d4a3b', '#48664a', '#76895a'], bark='#4a382f'),
        willow=dict(foot=.14, crown=[.95, 1, .95, .85, .6, .25], wide=1.05, clumps=18, touch=(.085, .010, 86), c=['#4a5a38', '#7a8a4a', '#a9b264', '#d5d490'], bark='#5d4b3e'),
        apple=dict(foot=.26, crown=[.7, 1, 1, .85, .5], wide=1.15, clumps=13, touch=(.050, .024, 40), c=['#37492f', '#5b7a3c', '#8ea552', '#c2c878'], bark='#5b463b'))

    def tree(s, kind, x, y, h, colours=None, seed=0, wide=1., fruit=None, trunk=True):
        """kind: oak birch larch spruce pine poplar cypress willow apple. x, y: its foot, h its height; colours dark to light (four) for another season; fruit: a colour."""
        K = s.KINDS[kind]; r = np.random.default_rng(seed * 7 + 3); k = s.px; W, H = int(h * K['wide'] * wide * 1.3 * k) + 6, int(h * 1.06 * k) + 6; cols = np.stack([rgb(c) for c in (colours or K['c'])]); ft = K['foot']; prof = lambda v: np.interp(v, np.linspace(0, 1, len(K['crown'])), K['crown'])
        A = np.zeros((H, W), F) - 1; T = np.zeros((H, W), F); yy, xx = np.mgrid[0:H, 0:W].astype(F); U = (xx - W / 2) / (h * k); Vv = (H - 4 - yy) / (h * k); hw = K['wide'] * wide / 2; pt = []
        for i in range(K['clumps']):
            v = (i + r.uniform(.1, .9)) / K['clumps']; a = r.uniform(-1, 1); a = np.sign(a) * abs(a) ** .7; rr = hw * (.30 + .28 * prof(v)) * r.uniform(.7, 1.15) * (1. if hw > .2 else 1.25); pt.append((a * max(0, prof(v) * hw - rr * .8), ft + v * (.97 - ft - rr * .3), rr, rr * r.uniform(.55, .85) * (min(1., .32 / max(.12, hw)) ** -.4)))
        n1 = noise(H, W, max(1.5, h * k * .030), seed + 1); n2 = noise(H, W, max(1.2, h * k * .012), seed + 2)
        for cx, cy, a, b in sorted(pt, key=lambda q: q[1] if kind != 'pine' else -q[1]):
            d = 1 - np.sqrt(((U - cx) / a) ** 2 + ((Vv - cy) / b) ** 2) + .16 * n1 + .10 * n2; on = d > 0; up = d > A; t = (U - cx) / a * s.light[0] - (Vv - cy) / b * s.light[1]; T = np.where(on, .62 * t + .5 * (cx / hw * s.light[0] - (cy - .55) * s.light[1] * .8) + .24 * n1, T); A = np.where(up, d, A)
        m = cv2.GaussianBlur((A > 0).astype(F), (0, 0), .5 * k ** .5); V = _crumbs(np.digitize(T, [-.18, .34, .82]), h * k * .012); X0, Y0 = int((x + s.E) * k - W / 2), int((y + s.E) * k - H + 4); L, B, an = K['touch']
        side = np.where(U < 0, -1., 1.); th = np.radians(an * side + 16 * noise(H, W, max(3, h * k * .06), seed + 4)).astype(F); bark = K['bark']; w = h * (.040 if kind in ('oak', 'willow', 'apple') else .028 if kind != 'birch' else .02)
        def stem():
            q = r.normal(0, .012, 3) * h; top = .9 if kind != 'pine' else .93; P = [(x, y + 1), (x + q[0], y - h * .3), (x + q[1], y - h * .6), (x + q[2] * .5, y - h * top)]; s.line(P, w * 1.25, tone(bark, -.35 if kind != 'birch' else -.12), end=w * .2, dry=0); s.line([(a + w * .22 * -s.light[0] * -1, b) for a, b in P[:3]], w * .5, tone(bark, .25), end=w * .2, dry=.4)
            for i in range(3 if ft < .15 else 6):
                t = r.uniform(max(.2, ft * .9), .75); z = (-1) ** i; bx = x + np.interp(t, [0, .3, .6, .9], [0, q[0], q[1], q[2] * .5]); l = hw * h * prof((t - ft) / (1 - ft)) * r.uniform(.45, .8); s.line([(bx, y - h * t), (bx + z * l * .55, y - h * t - l * .38), (bx + z * l, y - h * t - l * .5)], w * .42, tone(bark, -.25), end=w * .1, dry=.1)
            if kind == 'birch': s.dabs(np.stack([x + r.uniform(-.25, .25, 9) * w, y - r.uniform(.02, .55, 9) * h], 1), w * .6, max(.5, w * .16), '#4b403c')
        if trunk and kind != 'pine': stem()
        u, v = max(0, -X0), max(0, -Y0); cut = lambda a: np.ascontiguousarray(a[v:max(v + 1, s.H - Y0), u:max(u + 1, s.W - X0)].astype(F)); m, V, th = cut(m), cut(V), cut(th)
        if min(m.shape) < 3: return s
        z = max(.9, B * h); kw = dict(dry=.3, jit=.045, hue=.012, bend=.12, rag=.5, wander=.25)
        if trunk and kind == 'pine': s._paint(m, X0 + u, Y0 + v, lambda xi, yi: np.broadcast_to(cols[0], (len(xi), 3)), th, z * 1.3, L / B, .2, **kw); stem(); hole = (noise(*m.shape, max(2., h * k * .04), seed + 8) < .55).astype(F); m = m * hole
        s._paint(m, X0 + u, Y0 + v, lambda xi, yi: cols[0] * F(1) + 0 * xi[:, None], th, z * 1.25, L / B, .10, **kw); s._paint(m, X0 + u, Y0 + v, lambda xi, yi: cols[V[yi, xi].astype(int)], th, z, L / B, .14, V=V if h > 60 else None, **kw)
        s._paint(m, X0 + u, Y0 + v, lambda xi, yi: tone(cols[V[yi, xi].astype(int)], .10), th, z * .62, L / B, .60, where=V >= 2, **kw)
        if fruit is not None:
            q = [(x + (c[0] + r.uniform(-.7, .7) * c[2]) * h, y - (c[1] + r.uniform(-.7, .5) * c[3]) * h) for c in pt for _ in range(3)]; z = max(1.6, h * .022); s.dabs(q, z, z, tone(fruit, -.15)); s.dabs(F(q) + F([z * .15 * s.light[0], z * .2 * s.light[1]]), z * .5, z * .5, tone(fruit, .4))
        return s

    def woods(s, x0, x1, y, h, kinds=('oak', 'birch', 'pine'), n=None, seed=0, colours=None):
        """A wood on the ground line y (a number or a function of x): a dark mass behind, single trees of the kinds before it. colours: {kind: four colours}."""
        r = np.random.default_rng(seed + 11); f = y if callable(y) else (lambda x: y); n = n or max(3, int((x1 - x0) / (h * .36))); c = dict(colours or {}); X = np.linspace(x0, x1, n) + r.normal(0, h * .08, n)
        for back in (1, 0):
            for i in r.permutation(n):
                kd = kinds[(i + back) % len(kinds)]; q = c.get(kd) or s.KINDS[kd]['c']; hh = h * r.uniform(.72, 1.08) * (1. if back else .78) * (1.15 if kd in ('pine', 'spruce') else 1)
                xx = X[i] + (h * .2 if back else 0); s.tree(kd, xx, f(xx) - (h * .05 if back else 0), hh, [tone(v, -.22) for v in q] if back else q, seed=seed * 13 + i + 50 * back, trunk=not back or kd == 'pine')
        X = r.uniform(x0, x1, int((x1 - x0) / h * 10)); s.dabs(np.stack([X, [f(v) + r.normal(0, h * .012) for v in X]], 1), h * r.uniform(.05, .13, len(X)), h * .05, np.stack([rgb((c.get(kinds[0]) or s.KINDS[kinds[0]]['c'])[i]) for i in r.integers(0, 3, len(X))]), r.normal(0, 12, len(X))); return s

    def mirror(s, y, y1, shape=None, deep='#22496f', dark=.14, calm=.5, size=6, k=1., keep=None):
        """What stands above the line y given back in the water under it, down to y1 or within shape: every level stroke looks up the painted picture a ripple's distance off. calm 0..1; keep(x, y) 0..1: the share of strokes laid (few over shallow ground). Paint everything above first."""
        r = s.rng; p = s.px; m, x0, y0 = s._shape(shape if shape is not None else box(0, y, s.w, y1 - y)); Y0 = (y + s.E) * p; C = cv2.GaussianBlur(s.C[:int(Y0)], (0, 0), .8 * p, sigmaY=1.8 * p); dc = s.col(deep)
        look = lambda X, Y: C[np.clip(Y0 - 1 - (Y - Y0) * k, 0, len(C) - 1).astype(int), np.clip(X, 0, s.W - 1).astype(int)]; h, w = m.shape; V = np.zeros((h, w), F); T = max(1., y1 - y)
        for step, (a, b) in enumerate(((1.6, 1.), (.8, 1.), (.42, .5))):
            for i in range(6):                         # nearer strokes are longer and broader
                u0, u1 = i / 6, (i + 1) / 6; f = (u0 + u1) / 2; ya, yb = int(np.clip(Y0 + u0 * T * p - y0, 0, h)), int(np.clip(Y0 + u1 * T * p - y0, 0, h))
                if yb - ya < 1: continue
                sz = max(.8, size * a * (.22 + .95 * f)); amp = (1 - calm) * (2 + 16 * f) * p
                def pick(xi, yi, ya=ya):
                    X = xi + x0 + r.normal(0, amp * .35, len(xi)); Y = yi + ya + y0 + r.normal(0, amp, len(xi)); return from_lab(to_lab(look(X, Y)) * (1 - dark) + to_lab(dc) * dark)
                wh = None
                if keep is not None: yy, xx = np.mgrid[ya:yb, 0:w].astype(F); wh = r.random((yb - ya, w)) < np.broadcast_to(keep((xx + x0) / p - s.E, (yy + y0) / p - s.E), (yb - ya, w))
                M = np.ascontiguousarray(m[ya:min(h, yb + int(sz * p))]); night, s.night = s.night, False      # the picture above is already of the night
                s._paint(M, x0, y0 + ya, pick, np.zeros(M.shape, F), sz, 7 + 5 * (1 - f), .02 if step == 0 and keep is None else .30 * b + .2, dry=.3, jit=.02, hue=.004, bend=.012, where=None if wh is None else np.vstack([wh, np.zeros((M.shape[0] - wh.shape[0], w), bool)])); s.night = night
        return s

    def water(s, shape, colours=('#6fa3c4', '#2f6795', '#1f4469'), size=9, light='#d8e6e6', sparks=.4):
        """Open water, far colour first, near last, in level strokes; sparks: the share of light touches. For what it gives back: mirror()."""
        a = np.concatenate([np.asarray(p, F) for p in ([shape] if np.ndim(shape[0]) == 1 else shape)]); y0, y1, n = a[:, 1].min(), a[:, 1].max(), len(colours); f = fade([(y0 + (y1 - y0) * i / max(1, n - 1), c) for i, c in enumerate(colours)], None, 0, 0)
        s.area(shape, f, along=lambda x, y: 3 * np.sin(x / 37 + y / 11), size=size, ratio=9, gaps=.02, under=f, jit=.04, hue=.008, dry=.4); m = int(sparks * (a[:, 0].max() - a[:, 0].min()) * (y1 - y0) / 420); r = s.rng
        if m: t = r.random(m) ** 1.3; X, Y = r.uniform(a[:, 0].min(), a[:, 0].max(), m), y0 + t * (y1 - y0); from_ = np.concatenate([np.flatnonzero([_in(x, y, shape) for x, y in zip(X, Y)])]).astype(int); s.dabs(np.stack([X, Y], 1)[from_], (6 + 26 * t[from_]) * r.uniform(.5, 1.3, len(from_)), .7 + 1.6 * t[from_], light, r.normal(0, 2, len(from_)), dry=.6)
        return s

    def ground(s, shape, colour='#b58a5a', along=0, size=None, tones=4, shade=None):
        """Earth, sand, floor, field: broad strokes in a few tones; shade: a second colour in patches."""
        s.area(shape, colour, along=along, size=size, tones=tones)
        if shade is not None: s.area(shape, shade, along=along, size=(size or 14) * .7, under=False, gaps=.72, dry=.7)
        return s

    def grass(s, x0, x1, y, h=14, colours=('#3f5a34', '#6c8440', '#a5a94e', '#d3c87a'), seed=0, dense=1., lean=.15):
        """A strip of blades with their feet on y (number or function), in front of what is painted."""
        r = np.random.default_rng(seed + 5); f = y if callable(y) else (lambda x: y); n = int((x1 - x0) * dense * 1.1); c = np.stack([rgb(v) for v in colours])
        for i in np.argsort(r.random(n)):
            x = r.uniform(x0, x1); l = h * r.uniform(.4, 1.1); a = lean + r.normal(0, .28); yy = f(x) + r.normal(0, h * .08); s.line([(x, yy), (x + a * l * .4, yy - l * .6), (x + a * l * 1.2, yy - l)], h * .10, c[min(3, int(r.integers(0, 3) + (l > h * .9)))], end=h * .02, smooth=False, dry=.1)
        return s

    def stones(s, shape, size=9, colours=('#7d8791', '#5f6874', '#98999a', '#a59a8c', '#8a7a78', '#6f7a70', '#c9c3b8'), seed=0, under=None, avoid=None, deep='#4d6a5c', far=None):
        """A packed beach or a path of cobbles. size: half the width of a usual stone, a number or a function of y (smaller far away). under(x, y) 0..1: seen through so much water of the colour deep. avoid(x, y, r): places kept free. Large ones first, small ones in the gaps."""
        r = np.random.default_rng(seed + 17); a = np.concatenate([np.asarray(p, F) for p in ([shape] if np.ndim(shape[0]) == 1 else shape)]); X0, Y0, X1, Y1 = max(-9, a[:, 0].min()), max(-9, a[:, 1].min()), min(s.w + 9, a[:, 0].max()), min(s.h + 9, a[:, 1].max()); f = size if callable(size) else (lambda y: size); q = 2.
        occ = np.zeros((int((Y1 - Y0) * q) + 3, int((X1 - X0) * q) + 3), np.uint8); msk = np.zeros_like(occ); cv2.fillPoly(msk, [np.int32((np.asarray(p) - [X0, Y0]) * q) for p in ([shape] if np.ndim(shape[0]) == 1 else shape)], 1); out = []; ys = np.linspace(Y0, Y1, 40); per = np.array([1 / f(v) ** 2 for v in ys]); cdf = np.cumsum(per) / per.sum(); tot = (X1 - X0) * (Y1 - Y0) * per.mean() / 2.6
        for d, lo, hi in ((.12, 1.5, 2.2), (.9, .95, 1.4), (2.4, .6, .9), (3.6, .38, .56)):
            for x, u in zip(r.uniform(X0, X1, int(tot * d * 2.2)), r.random(int(tot * d * 2.2))):
                y = np.interp(u, cdf, ys); w = f(y) * r.uniform(lo, hi); h = w * r.uniform(.5, .78); i, j = int((x - X0) * q), int((y - Y0) * q)
                if not msk[min(j, msk.shape[0] - 1), min(i, msk.shape[1] - 1)] or (avoid is not None and avoid(x, y, w)): continue
                A, B = max(1, int(w * .8 * q)), max(1, int(h * .82 * q)); z = occ[max(0, j - B):j + B + 1, max(0, i - A):i + A + 1]
                if z.size == 0 or z.any(): continue
                cv2.ellipse(occ, (i, j), (int(w * .96 * q), int(h * .96 * q)), 0, 0, 360, 1, -1); out.append((y, x, w, h, r.normal(0, 16)))
        for y, x, w, h, t in sorted(out):
            c = tone(colours[r.integers(len(colours))], r.normal(0, .12)); s.stone('pebble', x, y, w * 2, h * 2, c, seed=int(r.integers(1 << 20)), turn=t, under=0 if under is None else float(under(x, y)), deep=deep)
        return s

    def stone(s, kind, x, y, w, h=None, colour=None, seed=0, turn=0, under=0., deep='#4d6a5c'):
        """One stone, its middle at x, y. kind: pebble slate granite veined flint sandstone. under 0..1: that deep in water."""
        r = np.random.default_rng(seed + 3); h = h or w * .5; c = rgb(colour if colour is not None else dict(slate='#5d7391', granite='#cf8372', veined='#6d8f6c', flint='#4b4a50', sandstone='#c99a62').get(kind, '#7d8791')); wet = lambda q: blend(q, deep, under * .62) if under else rgb(q)
        t = math.radians(turn); R = F([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); P = lump(0, 0, w, h, seed, .10, 24, .12) @ R + F([x, y]); m, a, b = s._shape(P); k = s.px; d = F([-s.light[0], -s.light[1]]); al = turn; small = w < 26
        s.area(P + d * h * .16, wet('#2f2a38'), along=al, size=max(1, h * .5), under=False, gaps=.01, op=.6 * (1 - .6 * under), dry=0)
        if (m > .5).sum() < 4: return s
        T, _ = s.form(m); V = _crumbs(np.digitize(T + .05 * noise(*m.shape, max(2, w * k * .1), seed), [-.30, .42] if small else [-.42, -.05, .5]), h * k * .04); vs = (-.42, 0, .42) if small else (-.6, -.25, .08, .48)
        s._labels(m, a, b, V, np.stack([wet(tone(c, v * (1 - .5 * under))) for v in vs]), al, max(.9, h * (.34 if small else .17)), 4, .12, dry=.4, jit=.02, hue=.006)
        def on(q, wd, col, **kk):                       # a mark that stays on the stone
            q = [F(p) * [w / 2, h / 2] @ R + F([x, y]) for p in q]; s.line(q, wd, wet(col), **kk)
        if small: return s
        if kind == 'slate':
            for v in (-.42, -.12, .2, .44): e = math.sqrt(1 - min(.95, abs(v) + .18) ** 2) * .9; on([(-e, v + .06), (0, v + r.normal(0, .04)), (e, v - .06)], h * r.uniform(.02, .07), tone(c, r.choice([-.35, .35])), dry=.6)
        elif kind in ('granite', 'sandstone', 'flint'):
            n = int(w * (1.1 if kind == 'granite' else .4)); a_ = r.uniform(0, 6.3, n); q = np.sqrt(r.random(n)) * .82; p = np.stack([np.cos(a_) * q * w / 2, np.sin(a_) * q * h / 2], 1) @ R + F([x, y]); z = np.minimum(w * .035, w * .008 + r.exponential(w * .008, n)); s.dabs(p, z * 1.6, z, wet(np.stack([tone(c, v) for v in r.choice([-.6, -.3, .4, .65], n)])), r.uniform(0, 180, n))
        elif kind == 'veined':
            u = r.uniform(-.1, .35); on([(u + .30, -.74), (u + .16, -.3), (u + .02, -.1), (u - .10, .35), (u - .30, .76)], w * .022, '#e4dfcf', end=w * .008, mid=w * .030, dry=.45); on([(u + .02, -.1), (u - .25, -.16), (u - .55, .10), (-.80, .12)], w * .012, '#d8d4c4', end=w * .004, dry=.5)
        q = [(-.45 * -s.light[0] * -1 - .2, -.62), (-.1, -.72), (.28, -.62)]; on(q, h * .05, tone(c, .85), end=h * .02, dry=.7); return s

    def heap(s, x0, x1, y0, y1, w, draw, seed=0, squash=.62):
        """Calls draw(x, y, i) for things w wide that lie packed between x0..x1, y0 (behind) .. y1 (before), back to front: fruit in a crate, books, rolls. x, y: the middle of each."""
        r = np.random.default_rng(seed + 41); n = max(1, int(round((y1 - y0) / (w * squash)))) + 1; i = 0
        for k in range(n):
            y = y0 + (y1 - y0) * k / max(1, n - 1); m = max(1, int((x1 - x0) / (w * .86))); g = (x1 - x0 - w) / max(1, m - 1 + (k % 2) * 0)
            for x in r.permutation(m): draw(x0 + w / 2 + (x + (k % 2) * .5 * (m > 1)) * g * (1 if not k % 2 else (m - 1) / m) + r.normal(0, w * .05), y + r.normal(0, w * .05), i); i += 1
        return s

    def reeds(s, x0, x1, y, h, n=None, seed=0, lean=-.12, plumes=.35, colours=('#5a4f2f', '#8f7a3c', '#c4a253', '#e6ca78', '#7b7f40')):
        """Reeds or tall grasses at the water; y their feet (number or function), h their height."""
        r = np.random.default_rng(seed + 23); f = y if callable(y) else (lambda x: y); C = [rgb(c) for c in colours]; n = n or int((x1 - x0) / h * 60)
        for i, x in enumerate(r.uniform(x0, x1, n)):
            yy = f(x) + r.normal(0, h * .02); H = h * r.uniform(.55, 1.05); l = lean + r.normal(0, .06); w = h * .011; c = C[r.integers(len(C))]; P = [(x, yy), (x + l * H * .3, yy - H * .35), (x + l * H * .75, yy - H * .7), (x + l * H * 1.25, yy - H)]; s.line(P, w, c, end=w * .4, dry=.05)
            for _ in range(r.integers(1, 4)):
                t = r.uniform(.25, .85); z = 1 if r.random() < .35 else -1; a, b = x + l * H * t * 1.05, yy - H * t; q = h * r.uniform(.16, .34); s.line([(a, b), (a + z * q * .35, b - q * .42), (a + z * q * .75, b - q * .36), (a + z * q * 1.05, b - q * r.uniform(-.15, .2))], w * .7, C[r.integers(1, len(C))], end=w * .15, mid=w * 1.5, dry=.1)
            if r.random() < plumes:
                a, b = P[-1]; t = r.random(16); s.dabs(np.stack([a - t * h * .01 + r.normal(0, h * .008, 16), b - h * .07 + t * h * .13], 1), h * .04, h * .009, np.stack([tone('#7a5642', v) for v in r.uniform(-.4, .5, 16)]), 100 + r.normal(0, 22, 16))
        return s

    def leaf(s, kind, x, y, w, turn=0, colour='#5f7f3e', seed=0, vein=None):
        """One leaf, its stalk end at x, y, w its length, turn its direction in degrees. kind: plain (long, pointed), round, heart, monstera, palm, fern."""
        r = np.random.default_rng(seed); t = math.radians(turn); R = lambda q: np.asarray(q, F) @ F([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) * w + F([x, y]); c = rgb(colour); mid = [(0, 0), (.5, r.normal(0, .03)), (1, r.normal(0, .06))]
        if kind in ('fern', 'palm'):
            for i, u in enumerate(np.linspace(.1, .97, 15 if kind == 'fern' else 12)):
                l = (.30 if kind == 'fern' else .55) * math.sin(math.pi * min(1, u * .82 + .18)) ** .7
                for z in (-1, 1): a = u + l * (.35 if kind == 'fern' else .7); s.line(R([(u, 0), (u + (a - u) * .5, z * l * .55), (a, z * l * .85)]), w * .018, tone(c, -.35 if z * math.cos(t) * -s.light[1] < 0 else .25 + r.normal(0, .1)), end=w * .006, mid=w * (.05 if kind == 'fern' else .055), dry=.15)
            s.line(R(mid), w * .02, tone(c, -.3), end=w * .006); return s
        u = np.linspace(0, 1, 15); wd = dict(plain=.17 * np.sin(np.pi * u ** .8) ** .9, round=.42 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)), heart=.36 * np.sin(np.pi * u ** .55) ** .8 * (1 - .25 * u), monstera=.44 * np.sin(np.pi * u ** .6)).get(kind); bk = -.10 * np.sin(np.pi * np.clip(u * 3, 0, 1)) * (kind in ('heart', 'monstera'))
        up = np.stack([u + bk, -wd + r.normal(0, .008, 15)], 1); dn = np.stack([u + bk, wd + r.normal(0, .008, 15)], 1); md = np.stack([u, 0 * u], 1); lit = -s.light[1] * math.cos(t) - s.light[0] * -math.sin(t) * -1
        if kind in ('heart', 'monstera'):               # lobes behind the stalk, a drawn-out tip
            f = 1. if kind == 'heart' else 1.12; o = curve([(0, 0), (-.09, .07), (-.15, .20), (-.08, .33), (.10, .39), (.32, .35), (.56, .24), (.80, .10), (1, 0)], 4) * F([1, f]); up, dn, wd = o * F([1, -1]), o, np.interp(u, o[8:, 0], o[8:, 1])
        if kind == 'monstera':                          # slits from the rim towards the middle
            for q, z in ((up, -1), (dn, 1)):
                pts = []
                for a, b in zip(q[:-1], q[1:]):
                    pts.append(a)
                    if any(a[0] < v <= b[0] for v in (.14, .32, .50, .68)): m_ = (a + b) / 2; pts += [m_ - [.030, 0], [m_[0] - .13, m_[1] * .30], m_ + [.030, 0]]
                if z < 0: up = F(pts + [q[-1]])
                else: dn = F(pts + [q[-1]])
        for half, z in ((up, 1), (dn, -1)): v = .30 if z * lit > 0 else -.28; s.area(R(np.concatenate([half, md[::-1]])), tone(c, v), along=turn - z * 38, size=max(1., w * .10), gaps=.10, dry=.25, jit=.04)
        if kind != 'plain' or w > 14:
            s.line(R(mid), max(.5, w * .022), vein or tone(c, .55), end=.4, dry=.2)
            for v in (.2, .38, .56, .74): 
                for z in (-1, 1): e = np.interp(v, u, wd); s.line(R([(v, 0), (v + .10, z * e * .5), (v + .17, z * e * .82)]), max(.4, w * .010), tone(c, .45), end=.3, dry=.4)
        return s

    def wall(s, shape, kind='plaster', colour='#e6cfa4', size=None, seed=0, along=None):
        """kind: plaster, brick, stone (dry stone), planks, tiles (roof)."""
        a = np.concatenate([np.asarray(p, F) for p in ([shape] if np.ndim(shape[0]) == 1 else shape)]); X0, Y0, X1, Y1 = a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max(); r = np.random.default_rng(seed); c = rgb(colour)
        if kind == 'plaster': return s.area(shape, c, along=78 if along is None else along, size=size, tones=4, under=tone(c, -.08))
        s.area(shape, tone(c, -.42), along=0, tones=3, under=tone(c, -.42)); z = size or dict(brick=5, stone=9, planks=9, tiles=7)[kind]; m, x0, y0 = s._shape(shape); w = dict(brick=3.1, stone=1.8, tiles=.85)
        def put(q, v):
            M, u, t = s._shape(q); h, W = M.shape; f = np.zeros_like(M); a0, b0 = u - x0, t - y0; i0, j0, i1, j1 = max(0, a0), max(0, b0), min(m.shape[1], a0 + W), min(m.shape[0], b0 + h)
            if i1 > i0 and j1 > j0:
                f[j0 - b0:j1 - b0, i0 - a0:i1 - a0] = m[j0:j1, i0:i1]; M = M * f
                if (M > .5).any(): s._flat(M, u, t, tone(c, v)); s._paint(M, u, t, lambda xi, yi: np.broadcast_to(tone(c, v + .07), (len(xi), 3)), np.full(M.shape, 0 if kind != 'planks' else 1.57, F), z * .5, 4, .3, dry=.4)
        if kind == 'planks':
            x = X0
            while x < X1: b = z * r.uniform(.8, 1.25); put(box(x + .4, Y0, b - .8, Y1 - Y0), r.normal(.05, .13)); x += b
            return s
        y, i = Y0, 0
        while y < Y1:
            h = z * (r.uniform(.7, 1.3) if kind == 'stone' else 1); x = X0 - r.uniform(0, z) - (i % 2) * z * w[kind] * .5
            while x < X1: b = z * w[kind] * (r.uniform(.5, 1.5) if kind == 'stone' else r.uniform(.93, 1.05)); put(lump(x + b / 2, y + h / 2, b - z * .16, h - z * .16, int(r.integers(1 << 20)), .05, 16) if kind == 'stone' else box(x + .3, y + .3, b - z * .14, h - z * .14 + (z * .3 if kind == 'tiles' else 0)), r.normal(.02, .16)); x += b
            y += h * (.8 if kind == 'tiles' else 1); i += 1
        return s

    def house(s, x, y, w, h, walls='#eee2cb', roof='#8a4a3a', shutters=None, door='#3f6a68', windows=(3, 2), roofs='gable', chimney=True, seed=0, glass='#3c4a5e', lamps=.6):
        """A house seen from the front, its foot at y, x its left corner, h to the eaves. roofs: gable (ridge along the front), front (gable to us), flat. By night a share `lamps` of its windows is lit."""
        r = np.random.default_rng(seed + 9); c = rgb(walls); n, f = windows; rh = min(h * .42, w * .52); o = w * .05
        if chimney and roofs != 'flat': q = x + w * .74; s.area(box(q, y - h - rh * 1.25, w * .07, rh * .8), tone(c, -.12), along=90); s.line([(q - 1, y - h - rh * 1.25), (q + w * .07 + 1, y - h - rh * 1.25)], max(1., w * .016), tone(roof, -.3))
        if roofs == 'front': s.area([(x, y), (x, y - h), (x + w / 2, y - h - rh), (x + w, y - h), (x + w, y)], c, along=86, tones=3, under=tone(c, -.1), size=w * .08)
        else: s.area(box(x, y - h, w, h), c, along=86, tones=3, under=tone(c, -.1), size=w * .08)
        s.area(box(x + (w * .86 if s.light[0] < 0 else 0), y - h, w * .14, h), tone(c, -.30), along=88, under=False, gaps=.12, dry=.5, op=.8)
        if roofs == 'gable': s.area([(x - o, y - h + 1), (x + o * .8, y - h - rh), (x + w - o * .8, y - h - rh), (x + w + o, y - h + 1)], roof, along=80, tones=4, size=max(1.2, w * .035), under=tone(roof, -.25)); s.line([(x - o, y - h + 1), (x + w + o, y - h + 1)], max(.8, h * .025), tone(roof, -.6), smooth=False)
        elif roofs == 'front': s.line([(x - o, y - h + rh * .1), (x + w / 2, y - h - rh)], w * .05, tone(roof, .05), smooth=False, dry=0); s.line([(x + w / 2, y - h - rh), (x + w + o, y - h + rh * .1)], w * .05, tone(roof, -.3), smooth=False, dry=0)
        else: s.line([(x - 1, y - h), (x + w + 1, y - h)], h * .03, tone(roof, 0), smooth=False)
        cw, ch = w / n, h / f; ww, wh = min(cw * .42, ch * .5), ch * .52; di = int(n // 2) if door else -1
        for j in range(f):
            for i in range(n):
                a, b = x + cw * (i + .5) - ww / 2, y - ch * (f - 1 - j) - ch * .80
                if j == f - 1 and i == di: dw = ww * 1.1; s.area(box(a - ww * .05, y - ch * .78, dw, ch * .78), door, along=90, tones=3); s.line([(a - 1, y - ch * .79), (a + dw, y - ch * .79)], max(.7, h * .012), tone(c, -.45)); continue
                on = s.night and r.random() < lamps; s.area(box(a - ww * .09, b - wh * .06, ww * 1.18, wh * 1.12), tone(c, .5), along=90, size=1.4, lit=False)
                s.area(box(a, b, ww, wh), '#ffce74' if on else glass, along=70, tones=3, lit=on, size=max(1., ww * .3)); s.line([(a + ww / 2, b), (a + ww / 2, b + wh)], max(.5, ww * .08), tone(c, .4)); s.line([(a, b + wh * .45), (a + ww, b + wh * .45)], max(.45, ww * .06), tone(c, .4)); s.line([(a - ww * .15, b + wh * 1.07), (a + ww * 1.15, b + wh * 1.07)], max(.6, ww * .09), tone(c, -.4))
                if on: s.area(oval(a + ww / 2, b + wh * .6, ww * 1.3, wh * .9), '#ffb44e', under=False, gaps=.55, op=.18, lit=True, size=ww * .4)
                if shutters:
                    for z in (a - ww * .52, a + ww * 1.10): s.area(box(z, b, ww * .42, wh), shutters, along=0, tones=3, size=max(.8, ww * .12))
        return s

    BIRDS = dict(duck=('#2e5b46', '#efe6d6', '#7a5b45', '#e0a033', .30, 1.), swan=('#f4eee2', '#f4eee2', '#dcd8d2', '#df7a2e', .95, 1.1), grebe=('#6d3b2a', '#efe4d2', '#7c5c48', '#b5695a', .62, .85), sparrow=('#8a5f45', '#d9c8b0', '#7a5a42', '#4d4640', .12, .6), robin=('#d2592c', '#e9dccb', '#7b6a55', '#4b423c', .10, .6), tit=('#3f6fa3', '#efd45f', '#6f94ab', '#3b3a40', .10, .6), gull=('#f4efe6', '#f4efe6', '#9fb0c0', '#e6b23c', .20, 1.), blackbird=('#2b2b33', '#33333c', '#26262e', '#e9a22f', .12, .75))

    def bird(s, kind, x, y, w, flip=False, colours=None, seed=0, swims=None):
        """A bird from the side, looking left (flip: right), w from bill to tail; x, y: the middle of its foot or of the waterline. kind: duck swan grebe gull (swim), sparrow robin tit blackbird (stand); colours: head, breast, wing, bill. For a species its owner knows take after() with a photograph."""
        hd, br, wi, bl, nk, _ = s.BIRDS[kind]; hd, br, wi, bl = colours or (hd, br, wi, bl); sw = kind in ('duck', 'swan', 'grebe', 'gull') if swims is None else swims; g = -1 if flip else 1; Q = lambda p: [(x + g * a * w, y - b * w) for a, b in p]; z = w * .075; A = lambda p, c, al, **k: s.area(curve(Q(p), 6, True), c, along=g * al, **{**dict(size=z, gaps=.08, edge=.2), **k})
        if sw:
            n = nk * .42; hx, hy = -.33 - .05 * nk, .20 + n
            s.line(Q([(-.24, .13), (-.36, .16 + n * .3), (-.31, .15 + n * .8), (hx + .02, hy)]), w * .13, tone(hd, -.12), end=w * .085, mid=w * .085, dry=0); s.line(Q([(-.30, .14), (-.395, .17 + n * .3), (-.345, .15 + n * .8)]), w * .03, tone(hd, .35), end=w * .02, dry=.3)
            A([(-.36, .06), (-.30, .20), (-.05, .25), (.22, .23), (.50, .22), (.40, .07), (.15, -.015), (-.18, -.015)], br, 8, round=.8); A([(-.12, .20), (.05, .27), (.28, .25), (.47, .22), (.30, .10), (.05, .09)], wi, 12, round=.7)
            for v, a, b in ((-.3, .30, .22), (.2, .36, .26)): s.line(Q([(-.02, b), (a - .1, b - .045), (a + .06, b - .035)]), w * .022, tone(wi, v), end=w * .008, dry=.4)
        else:
            hx, hy = -.27, .47
            for a in (-.02, .07): s.line(Q([(a, .12), (a + .02, .05), (a - .03, 0)]), max(.7, w * .022), '#8a5a45', dry=0)
            A([(-.36, .44), (-.38, .30), (-.24, .14), (0, .08), (.18, .15), (.30, .24), (.12, .38), (-.10, .52), (-.25, .56)], br, 35, round=.8); s.line(Q([(.14, .24), (.40, .16), (.60, .13)]), w * .11, tone(wi, -.2), end=w * .05, dry=.2)
            A([(-.14, .42), (.02, .43), (.20, .30), (.36, .20), (.14, .16), (-.08, .24)], wi, 28, round=.7); s.line(Q([(-.05, .30), (.12, .25), (.30, .19)]), w * .022, tone(wi, .5), end=w * .01, dry=.3)
        R = w * (.085 if sw else .125); q = Q([(hx, hy)])[0]; s.area(oval(q[0], q[1], R * 1.12, R), hd, round=.8, size=z * .8)
        if kind == 'robin': A([(-.40, .46), (-.36, .30), (-.20, .24), (-.15, .40), (-.24, .50)], hd, 60, round=.5)
        if kind == 'tit': s.area(oval(q[0] - g * R * .1, q[1] + R * .25, R * .7, R * .4), '#f3ede0', size=z * .5)
        s.line([(q[0] - g * R * .8, q[1] + R * .08), (q[0] - g * R * (2.3 if sw else 1.6), q[1] + R * .34)], R * .5, bl, end=R * .16, dry=0); e = (q[0] - g * R * .35, q[1] - R * .18); s.dabs([e], R * .26, R * .26, '#17161c'); s.dabs([(e[0] - R * .05, e[1] - R * .08)], R * .1, R * .1, '#fff8e8')
        if sw:
            s.line(Q([(-.40, .0), (0, -.02), (.46, .005)]), w * .012, '#e8f0ee', end=w * .006, dry=.4); s.line(Q([(-.30, -.035), (.1, -.05), (.62, -.03)]), w * .010, '#e8f0ee', end=w * .004, dry=.6)
        return s

    def shadow(s, shape, dx=4, dy=5, colour='#4a3f5e', op=.5):
        """the shadow a thing throws on what is already painted; call it before the thing"""
        ps = [shape] if np.ndim(shape[0]) == 1 else shape; return s.area([np.asarray(p, F) + F([dx, dy]) for p in ps], colour, along=0, size=4, under=False, gaps=.015, op=op, dry=.1, jit=.01, hue=.004)

    def piece(s, draw, w, h, shadow=(2.5, 3.5)):
        """What moves or is tapped: draw(t) on an empty sheet of the same hand -> a picture with a clear ground, its shadow with it."""
        t = Sheet(w, h, s.px, s.seed + 5, s.night, s.paper, s.loose, s.light, clear=True); draw(t); a = t.pull().astype(F) / 255; e = int(round(t.E * t.px)); c = t.A[e:e + a.shape[0], e:e + a.shape[1]]
        if shadow:
            d = cv2.GaussianBlur(cv2.warpAffine(c, F([[1, 0, shadow[0] * s.px], [0, 1, shadow[1] * s.px]]), c.shape[::-1]), (0, 0), .6 * s.px) * .45; z = c + d * (1 - c); a = (a * c[..., None] + rgb('#2b2540') * (d * (1 - c))[..., None]) / np.maximum(z, 1e-3)[..., None]; c = z
        return Image.fromarray((np.dstack([a, c]).clip(0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

    def pull(s, relief=.028, grain=.024):
        """the finished sheet, uint8 rgb: raking light over the paint and the tooth of the paper"""
        k = max(.5, .3 * s.px); h = cv2.GaussianBlur(s.T, (0, 0), k); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 4, cv2.Sobel(h, cv2.CV_32F, 0, 1) / 4
        l = 1 + np.clip(-(gx * s.light[0] + gy * s.light[1]) * relief * 4 * s.px / 2.4, -.07, .07) + (s.G - .5) * grain * 2; e = int(round(s.E * s.px)); W, H = int(round(s.w * s.px)), int(round(s.h * s.px))
        return (np.clip(s.C * l[..., None], 0, 1)[e:e + H, e:e + W] * 255 + .5).astype(np.uint8)

    def save(s, path, quality=90):
        a = s.pull(); im = Image.fromarray(a); im.save(path, **({'quality': quality} if str(path).lower().endswith(('jpg', 'jpeg', 'webp')) else {})); print(f'{path}  {a.shape[1]} x {a.shape[0]}  {time.time() - s.t0:.1f} s'); return s


def demo(folder='.', px=1):
    """everything in this file on two small sheets, one by day, one at night"""
    os.makedirs(folder, exist_ok=True); t0 = time.time(); f, g = font('Fraunces', 700), font('Fraunces', 500)
    for night in (False, True):
        s = Sheet(780, 900, px, 3, night); s.lamp(150, 470, 90); s.sky(0, 330, moon=(640, 70, 20)); s.cloud(560, 215, 230, seed=2); s.cloud(560, 105, 200, 'veil'); s.cloud(180, 190, 150, seed=5)
        x = np.linspace(-20, 800, 60); s.hills([np.stack([x, y - a * np.abs(np.sin(x / b + c)) - 7 * np.sin(x / 23 + c)], 1) for y, a, b, c in ((290, 90, 150, .5), (320, 70, 210, 2.2), (360, 45, 260, 4))], 400)
        s.ground(box(0, 370, 780, 120), '#a9a052', size=14)
        for i, k in enumerate(s.KINDS): s.tree(k, 300 + i * 54, 455, 130, seed=i, fruit='#d8412b' if k == 'apple' else None)
        s.house(40, 460, 120, 78, shutters='#5f8a80', seed=1); s.house(180, 462, 66, 60, '#d9a05b', roofs='front', windows=(2, 2), seed=4); s.grass(0, 780, 482, 14)
        s.water(box(0, 480, 780, 20)); s.mirror(484, 620); s.stones([(0, 640), (300, 610), (780, 660), (780, 760), (0, 760)], lambda y: 5 + (y - 620) * .05); s.reeds(690, 770, 640, 150)
        for i, k in enumerate(('duck', 'swan', 'grebe', 'gull')): s.bird(k, 90 + i * 120, 560, 74, flip=i % 2 > 0)
        for i, k in enumerate(('slate', 'granite', 'veined', 'flint', 'sandstone')): s.stone(k, 80 + i * 150, 720, 110, seed=i)
        for i, k in enumerate(('brick', 'stone', 'planks', 'tiles', 'plaster')): s.wall(box(i * 156, 770, 156, 130), k, ('#b5593f', '#a49a8c', '#a87a4c', '#c0644a', '#e6cfa4')[i])
        for i, k in enumerate(('plain', 'round', 'heart', 'monstera', 'palm', 'fern')): s.leaf(k, 30 + i * 128, 870, 85, -40, ('#5f7f3e', '#7f9a4a', '#3f6f4a', '#2f6048', '#5c8a45', '#4d7a3a')[i])
        for i, k in enumerate(('sparrow', 'robin', 'tit', 'blackbird')): s.bird(k, 100 + i * 170, 792, 60)
        s.words('Paint' + ('ed at night' if night else 'ed by day'), f, 54, 30, 74); s.words('Small words stay calm and are easy to read.', g, 15, 32, 104); s.save(os.path.join(folder, f"paint-{'night' if night else 'day'}.jpg"))
    print(f'{time.time() - t0:.1f} s')


if __name__ == '__main__':
    demo(sys.argv[1] if len(sys.argv) > 1 else '.')
