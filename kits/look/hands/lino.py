#!/usr/bin/env python3
"""lino.py: a colour linocut. Few inks, each from its own block, printed light to dark; between two inks there is no blur, only cuts of a gouge.

    from lino import *
    s = Sheet(390, 844, px=2, inks=LAKE)
    s.sky(0, 430, 'blue', 'pale'); s.cloud(280, 210, 170, seed=2)
    s.hills(430, 150, 'stone', seed=5, shade='blue', snow='paper')
    s.woods(-5, 210, 430, 60, ('spruce', 'larch'), seed=3); s.house(240, 432, 110, 66)
    s.mirror(430, 640, 'blue')                                     # gives back all that stands above 430
    s.stones([(0, 640), (390, 660), (390, 844), (0, 844)], 20)
    s.stone('banded', 200, 820, 130, 'red')
    s.after('heron.png', 60, 470, 110)                             # a cut-out from cut.py
    from people import figure
    s.person(figure('throw', 300, 720, 190, flip=True, clothes={'jumper': '#bc422a', 'trousers': '#2c6892'}))
    s.words('Heron', ('Bitter', 700), 90, 195, 120, align='middle')
    s.save('heron.png')

Masters: Edward Bawden (joins, wit), Cyril Power and Sybil Andrews (one swing through all), Gustave Baumann (many blocks, warm air), Angie Lewin (plants).
FOR: things with a clear outline (camera, tool, bird, bottle, boat, house), landscape, shops, people at work, evening and night. SPOILS: soft faces close up, skin, food that must look wet, fog, small print, more than three pale tones side by side.

INKS  An argument: inks=dict(paper='#..', name='#..', ...), five to seven. At hand: LAKE, EVENING, STREET, GARDEN. A colour is an ink's name, '#hex' or (r, g, b); every colour goes to the nearest ink. s.darker(c), s.lighter(c): the neighbours.
night=True  every ink gets its moonlit sister ('n_blue'); lit=True (area, line, after, person) keeps the day colour: lamps, windows, moon. Words are lit by themselves; the extra ink 'lamp' is for light.

THE CALLS  (points of the screen, y down; along in degrees, 0 level, 90 upright)
Sheet(w, h, px=3, seed=1, night=False, inks=LAKE, cuts=.45, gap=4.5)   cuts: 0 none, 1 many; gap: from one cut to the next
area(shape, colour, along=None, to=None, light=0, cuts, gap, length=26, holes=None, rim=0, lit=False)
     shape: points, a list of outlines, or (mask, x, y[, width]). One colour lies flat. to= and light= (a number, or f(x, y) from 0 to 1) cut it open to a second ink: over 1 it is wholly that ink, under 0 not at all, and only between are there cuts. colour may also be a picture or a function of x, y giving a colour.
line(points, width, colour, end=, mid=, smooth=True)     thick and thin
after(photo, x, y, w, h=None, tones=3, kinds=3, size=1, detail=.5, cuts, gap, along=None, light=0, contrast=.7, facet=.3, rim=.5, inks=[...], flip, turn, shadow=(dx, dy))
     The photograph is gathered into kinds of colour and tones, crumbs go, each form gets one direction of cuts; detail brings back the thin lines and letters its owner knows it by. Metal and machines: kinds=1, inks=[dark .. light], size=.5, facet=.6, detail=.7, cuts=.3. Plants, animals: as it stands. Mountains: size=1.5, detail=0, kinds=1.
words(text, font, size, x, y, colour='paper', align='left'|'middle'|'right', cut=, track=0)   font: a path or ('Bitter', 700); under 26 points letters stay plain; gives the width
person(parts)    parts from people.py.     shadow(shape, dx, dy)   dark, before the thing
piece(draw, w, h, shadow=(3, 4))    draw(t) on a clear sheet -> RGBA picture.     save(path), pull() -> array
sky(y0, y1, top, low, from_=.45)   cloud(x, y, w, colour, shade)   hills(y, h, colour, ridge=points, shade=, snow=, foot=)   ridge from world.panorama
woods(x0, x1, y, h, kinds, colours={}, dense=1)   tree(kind, x, y, h, colour)   spruce larch pine poplar birch broad bare
water(y0, y1, colour, light, x0, x1, glitter=.18, over=False)   over=True: only the lights, a path of them between x0 and x1
mirror(y, y1, colour, ripple=1, calm=.75)   call it when all above y stands, before what stands in the water
ground(shape, colour, to)   grass(x0, x1, y, h)   reeds(x0, x1, y, h, n=14)   stones(shape, size, colours, far=.35, under=ink)   under: pebbles below water
stone(kind, x, y, w, colour)   plain banded veined speckled split.   leaf(x, y, size, angle, colour, kind)   oval long heart maple
house(x, y, w, h, wall, roof, windows=2, floors=1, door=)   window(x, y, w, h)   wall(shape, colour, kind, size)   boards bricks stones plaster
lamp(x, y, w, colour, cord=y)   bird(kind, x, y, w, colour)   duck song gull heron.   Underneath: gather, form, knife, _cuts, s._lay (level field -> blocks).

MEASURES  A cut is 1.5 to 4 points wide; under 1.5 it turns to grey on a phone. gap 4.5 to 6.5 for walls and skies, 2 to 3 inside things. Two or three tones to a thing. A third of the picture flat. A phone screen at px=2: 5 to 10 s; px=1 for tries: 2 to 5 s; the first call ever compiles for 15 s more.

WHAT LOOKS WRONG AND WHY
- Like a posterised photograph: too many small islands. Raise size, lower tones and detail, choose inks= yourself.
- Harsh: cuts everywhere. Let light run steeply past 0 and 1, so that cuts lie only in a band between two still parts.
- Two neighbours in one ink melt together: change one ink, or rim=1.
- Words over cuts tremble: end the cuts before the words.
- A thing is lost: give it a flat ground of the opposite tone, dark on light or light on dark.
- Straight things wave: draw them as area with straight points, or facet=.6 and more in after.
- A cut-out ends where its photograph ends: hide that edge behind something.
- Skin in two colours: give the set a skin ink and people.py the same colour.
- At night do not darken inks yourself; one warm light and its path on the water carry the picture.

Test: python3 lino.py <folder> [px] writes a sheet of everything by day and by night."""
import os, sys, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import need
import numpy as np, cv2
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'look')
os.makedirs(CACHE, exist_ok=True)
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(CACHE, 'numba'))
from numba import njit
from PIL import Image, ImageDraw, ImageFont
import world
from world import rgb, curve, ribbon, noise, to_lab, from_lab
cv2.setNumThreads(1)
F = np.float32

LAKE = dict(paper='#f2ead8', pale='#accdd4', gold='#e2a02c', stone='#9692a0', green='#466e5c', red='#bc422a', blue='#2c6892', night='#14243a')
EVENING = dict(paper='#f4e6c8', gold='#eba83c', clay='#c8603a', sage='#8aa08c', teal='#2f6670', plum='#5a3448', night='#1b2136', skin='#e3a676')
STREET = dict(paper='#f3ead6', lamp='#f2b84e', silver='#aab6bd', red='#b8402e', steel='#4d6f88', deep='#223f5c', night='#111b2e')
GARDEN = dict(paper='#f5eedd', straw='#e9c46a', rose='#d9785f', leaf='#7fa05a', pine='#2f5d46', sky='#8fbcc4', night='#1d2a2c')


# ------------------------------------------------------------------ the gouge
@njit(cache=True)
def _cuts(cov, vx, vy, gap, length, seeds, rnd, thick):
    """Cuts side by side along (vx, vy) wherever cov (share cut away, 0..1) asks for them: 0..1 mask. Each begins blunt and runs out thin."""
    h, w = cov.shape
    out = np.zeros((h, w), np.float32)
    cs = gap * .4
    gh, gw = int(h / cs) + 3, int(w / cs) + 3
    ids = np.zeros((gh, gw), np.int32); ox = np.zeros((gh, gw), np.float32); oy = np.zeros((gh, gw), np.float32)
    n = len(seeds)
    qx = np.empty(n * 9 + 16, np.float32); qy = np.empty(n * 9 + 16, np.float32)
    qa = qb = 0
    lim = 2000
    px = np.empty(2 * lim + 1, np.float32); py = np.empty(2 * lim + 1, np.float32)
    step = max(.7, gap * .28)
    si = 0; me = 0; k = 0
    while True:
        if qa < qb:
            x0, y0 = qx[qa], qy[qa]; qa += 1
        elif si < n:
            x0, y0 = seeds[si, 0], seeds[si, 1]; si += 1
        else:
            break
        me += 1
        ends = [0, 0]
        want = length * (.55 + .9 * rnd[me % len(rnd)]) * .5
        for side in range(2):
            x, y = x0, y0
            sg = 1. if side == 0 else -1.
            lx = ly = 0.
            m = 0
            while m < lim - 1 and m * step < want:
                xi, yi = int(x), int(y)
                if xi < 0 or yi < 0 or xi >= w or yi >= h or cov[yi, xi] < .06:
                    break
                cx, cy = int(x / cs) + 1, int(y / cs) + 1
                near = False
                for b in range(max(0, cy - 2), min(gh, cy + 3)):
                    for a in range(max(0, cx - 2), min(gw, cx + 3)):
                        if ids[b, a] > 0 and ids[b, a] != me and (ox[b, a] - x) ** 2 + (oy[b, a] - y) ** 2 < (.86 * gap) ** 2:
                            near = True
                if near:
                    break
                j = lim + m if side == 0 else lim - m
                px[j], py[j] = x, y
                dx, dy = vx[yi, xi], vy[yi, xi]
                if m == 0:
                    dx, dy = dx * sg, dy * sg
                elif dx * lx + dy * ly < 0:
                    dx, dy = -dx, -dy
                lx, ly = dx, dy
                x += dx * step; y += dy * step
                m += 1
            ends[side] = m
        a, b = lim - max(0, ends[1] - 1), lim + max(0, ends[0] - 1)
        if ends[0] == 0 or (b - a) * step < 1.3 * gap:
            continue
        L = b - a
        flip = rnd[(me * 7) % len(rnd)] < .5
        for j in range(a, b + 1):
            x, y = px[j], py[j]
            cx, cy = int(x / cs) + 1, int(y / cs) + 1
            ids[cy, cx] = me; ox[cy, cx] = x; oy[cy, cx] = y
            s = (j - a) / L
            if flip: s = 1 - s
            t = min(1., (s / .10 + .25)) * min(1., ((1 - s) / .55 + .10))
            c = cov[min(h - 1, int(y)), min(w - 1, int(x))]
            r = .5 * gap * thick * (.20 + .84 * c) * t
            R = int(r + 2)
            if j < b:
                ex, ey = px[j + 1] - x, py[j + 1] - y
            for v in range(max(0, int(y) - R), min(h, int(y) + R + 2)):
                for u in range(max(0, int(x) - R), min(w, int(x) + R + 2)):
                    qq = max(0., min(1., ((u - x) * ex + (v - y) * ey) / (ex * ex + ey * ey + 1e-6)))
                    d = math.sqrt((u - x - qq * ex) ** 2 + (v - y - qq * ey) ** 2)
                    val = r + .5 - d
                    if val > out[v, u]:
                        out[v, u] = min(1., val)
        for f in range(1, 4):
            j = a + (L * f) // 4
            ex, ey = px[min(b, j + 1)] - px[max(a, j - 1)], py[min(b, j + 1)] - py[max(a, j - 1)]
            q = math.sqrt(ex * ex + ey * ey) + 1e-6
            for sg in (-1., 1.):
                if qb < len(qx):
                    qx[qb] = px[j] - ey / q * gap * sg * 1.02; qy[qb] = py[j] + ex / q * gap * sg * 1.02; qb += 1
    return out


@njit(cache=True, fastmath=True)
def _roll(img, guide, ss, sr, r):
    """one step of the rolling guidance filter: the picture averaged where the guide is alike"""
    h, w, c = img.shape
    out = np.empty_like(img)
    for y in range(h):
        for x in range(w):
            a0 = a1 = a2 = t = 0.
            for v in range(max(0, y - r), min(h, y + r + 1), 2):
                for u in range(max(0, x - r), min(w, x + r + 1), 2):
                    d = (guide[v, u, 0] - guide[y, x, 0]) ** 2 + (guide[v, u, 1] - guide[y, x, 1]) ** 2 + (guide[v, u, 2] - guide[y, x, 2]) ** 2
                    k = math.exp(-((v - y) ** 2 + (u - x) ** 2) * ss - d * sr)
                    a0 += k * img[v, u, 0]; a1 += k * img[v, u, 1]; a2 += k * img[v, u, 2]; t += k
            t += 1e-9
            out[y, x, 0] = a0 / t; out[y, x, 1] = a1 / t; out[y, x, 2] = a2 / t
    return out


def gather(lab, size, alike=.07):
    """Everything smaller than `size` pixels goes, what remains keeps its edges."""
    g = cv2.GaussianBlur(lab, (0, 0), size * .6)
    r = max(2, int(size * 1.6))
    for _ in range(4):
        g = _roll(lab, g, .5 / size ** 2, .5 / alike ** 2, r)
    return g


def knife(mask, least=0., facet=.5, smooth=.8):
    """A ragged mask as a knife leaves it: crumbs and holes under `least` px² gone, the outline calm, in small straight facets."""
    m = (mask > .5).astype(np.uint8)
    if least > 0:
        for v in (1, 0):
            n, l, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4)
            bad = st[:, 4] < least; bad[0] = False
            m[bad[l]] = 1 - v
    if not m.any() or m.all():
        return m.astype(F)
    p = cv2.copyMakeBorder(m, 3, 3, 3, 3, cv2.BORDER_REPLICATE).astype(F)
    big = cv2.resize(cv2.GaussianBlur(p, (0, 0), max(.5, smooth)), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    cs, _ = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = np.zeros(big.shape, np.uint8)
    P = [c for c in (cv2.approxPolyDP(c, max(.3, facet * 2), True) for c in cs) if len(c) > 2]
    if P:
        cv2.fillPoly(out, P, 255)
    return cv2.resize(out, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_AREA)[3:-3, 3:-3].astype(F) / 255


def form(tone, sigma):
    """Direction along the form: the smoothed structure tensor."""
    g = cv2.GaussianBlur(tone, (0, 0), max(1, sigma / 5))
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    b = lambda a: cv2.GaussianBlur(a, (0, 0), sigma)
    t = np.arctan2(2 * b(gx * gy), b(gx * gx) - b(gy * gy)) / 2 + np.pi / 2
    return np.cos(t).astype(F), np.sin(t).astype(F)


def _runs(on):
    e = np.flatnonzero(np.diff(np.r_[0, np.asarray(on, int), 0]))
    return list(zip(e[::2], e[1::2]))


def _fit(a, shape):
    return a if a.shape == shape else cv2.resize(a, (shape[1], shape[0]))


class Sheet:
    def __init__(s, w, h, px=3, seed=1, night=False, inks=None, cuts=.45, gap=4.5, facet=.3):
        s.w, s.h, s.px, s.seed, s.night, s.cuts, s.gap, s.facet = w, h, px, seed, night, cuts, gap, facet
        s.day = {k: rgb(v) for k, v in dict(inks or LAKE).items()}
        s.day.setdefault('paper', rgb('#f2ead8'))
        s.inks = dict(s.day)
        if night:      # moonlight: darker, bluer, closer together; the bare paper is kept for lamps and words
            for k, v in s.day.items():
                q = to_lab(v)
                q = np.array([.18 + .52 * q[0] ** 1.6, q[1] * .45 - .005, q[2] * .30 - .038], F)
                s.inks['n_' + k] = from_lab(q)
            s.inks['lamp'] = rgb('#f4bd55')
        s.lum = {k: float(to_lab(v)[0]) for k, v in s.inks.items()}
        s.H, s.W = int(round(h * px)), int(round(w * px))
        s.P = {}
        s.cover = np.zeros((s.H, s.W), F)
        s.t0, s.n = time.time(), 0
        if night:
            s.P[min((k for k in s.inks if k.startswith('n_')), key=lambda k: s.lum[k])] = np.ones((s.H, s.W), F)

    # -------------------------------------------------------------- inks
    def _names(s, lit=False):
        if not s.night:
            return list(s.day)
        return list(s.day) + ['lamp'] if lit else ['n_' + k for k in s.day]

    def ink(s, colour, lit=False):
        """The ink nearest to a colour, by name. At night a day colour gives its night ink, unless lit."""
        if isinstance(colour, str) and not colour.startswith('#') and colour in s.inks:
            return colour if (lit or not s.night or colour.startswith('n_') or colour == 'lamp') else 'n_' + colour
        q = to_lab(rgb(colour))
        names = s._names(lit)
        src = [s.day.get(k[2:] if k.startswith('n_') else k, s.inks.get(k)) for k in names]
        d = [float((((to_lab(c) - q) * F([1, 1.6, 1.6])) ** 2).sum()) for c in src]
        return names[int(np.argmin(d))]

    def _next(s, colour, sign, lit):
        k = s.ink(colour, lit); n = k.startswith('n_'); src = s.day if n or k in s.day else s.inks
        k0 = k[2:] if n else k; q = to_lab(src.get(k0, s.inks[k])); L = {a: float(to_lab(v)[0]) for a, v in s.day.items()}
        c = [a for a in L if (q[0] - L[a]) * sign > .05]
        if not c:
            return k
        b = min(c, key=lambda a: abs(abs(L[a] - q[0]) - .17) + 1.1 * float(np.hypot(*(to_lab(s.day[a]) - q)[1:])))
        return 'n_' + b if n else b

    def darker(s, colour, steps=1, lit=False):
        """The ink one step under a colour, near to it in hue."""
        for _ in range(steps):
            colour = s._next(colour, 1, lit)
        return s.ink(colour, lit)

    def lighter(s, colour, lit=False):
        return s._next(colour, -1, lit)

    # -------------------------------------------------------------- shapes
    def _shape(s, shape, holes=None, facet=None):
        """-> soft mask, left and upper pixel"""
        px = s.px
        if isinstance(shape, tuple) and len(shape) >= 3 and isinstance(shape[0], np.ndarray) and shape[0].ndim == 2 and np.isscalar(shape[1]):
            m, x, y = shape[0].astype(F), shape[1], shape[2]
            if len(shape) > 3 and shape[3]:
                k = shape[3] * px / m.shape[1]
                m = cv2.resize(m, (max(2, round(m.shape[1] * k)), max(2, round(m.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
            return m, int(round(x * px)), int(round(y * px))
        many = isinstance(shape, (list, tuple)) and len(shape) and np.ndim(shape[0]) == 2
        P = [np.asarray(p, F) for p in (shape if many else [shape])]
        A = np.concatenate(P)
        x0, y0 = int(max(-2, np.floor(A[:, 0].min() * px) - 2)), int(max(-2, np.floor(A[:, 1].min() * px) - 2))
        x1, y1 = int(min(s.W + 2, np.ceil(A[:, 0].max() * px) + 2)), int(min(s.H + 2, np.ceil(A[:, 1].max() * px) + 2))
        if x1 <= x0 or y1 <= y0:
            return np.zeros((2, 2), F), 0, 0
        q = 3
        m = np.zeros(((y1 - y0) * q, (x1 - x0) * q), np.uint8)
        put = lambda p, v: cv2.fillPoly(m, [np.round((p * px - [x0, y0]) * q * 16).astype(np.int32)], v, cv2.LINE_8, 4)
        for p in P:
            put(p, 255)
        for p in (holes or []):
            put(np.asarray(p, F), 0)
        return cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(F) / 255, x0, y0

    def _dir(s, along, shape, x0, y0, tone=None, sigma=20):
        h, w = shape
        if along is None:
            return form(tone, sigma) if tone is not None else (np.ones(shape, F), np.zeros(shape, F))
        if isinstance(along, tuple) and len(along) == 2 and isinstance(along[0], np.ndarray):
            return along
        if callable(along):
            X, Y = np.meshgrid((np.arange(w) + x0) / s.px, (np.arange(h) + y0) / s.px)
            a = np.asarray(along(X, Y), F) * np.ones(shape, F)
        else:
            a = np.full(shape, float(along), F)
        a = np.radians(a)
        return np.cos(a).astype(F), np.sin(a).astype(F)

    def _put(s, plates, edge, x0, y0):
        h, w = edge.shape
        a, b, c, d = max(0, x0), max(0, y0), min(s.W, x0 + w), min(s.H, y0 + h)
        if a >= c or b >= d:
            return
        at, of = (slice(b, d), slice(a, c)), (slice(b - y0, d - y0), slice(a - x0, c - x0))
        e = edge[of]
        for k in plates:
            if k != 'paper' and k not in s.P:
                s.P[k] = np.zeros((s.H, s.W), F)
        for k, p in s.P.items():
            p[at] *= 1 - e
            if k in plates:
                p[at] = np.minimum(1, p[at] + plates[k][of])
        s.cover[at] = np.maximum(s.cover[at], e)

    def _rim(s, edge, x0, y0, rim, ink='paper'):
        if rim <= 0:
            return
        r = rim * s.px; n = int(np.ceil(r)) + 1
        e = cv2.copyMakeBorder(edge, n, n, n, n, cv2.BORDER_CONSTANT)
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
        e = cv2.dilate(e, (xx ** 2 + yy ** 2 <= r * r + .5).astype(np.uint8))
        s._put({ink: e}, e, x0 - n, y0 - n)

    def _lay(s, edge, x0, y0, ramp, level, v, gap, length, soft, least, only=None, thick=1., facet=None):
        """The core. ramp: inks dark to light; level: field 0..n-1 saying which ink a place wants; between two inks cuts along v."""
        px, h, w = s.px, *edge.shape
        s.n += 1
        r = np.random.default_rng(s.seed * 1000 + s.n)
        g = max(1.7, gap * px)
        inside = edge > .02
        only = inside if only is None else only & inside
        plates, prev = {ramp[-1]: edge * only}, None
        for i in range(len(ramp) - 2, -1, -1):      # from light to dark: what of the light side of step i is open
            f = level - i
            full = knife((f > .5 + .5 * soft) & only, least, (facet or s.facet) * px, .35 * px)
            open_ = full
            if soft > .02:
                cov = np.clip((f - .5) / soft + .5, 0, 1).astype(F) * only
                cov = np.where(full > .5, 1, np.minimum(cov, .93)).astype(F)
                if ((cov > .06) & (full < .5)).any():
                    c = max(2., g * .9); H, W = int(h / c) + 1, int(w / c) + 1
                    yy, xx = np.mgrid[:H, :W]
                    sd = np.stack([(xx.ravel() + r.random(H * W)) * c, (yy.ravel() + r.random(H * W)) * c], 1).astype(F)
                    sd = sd[r.permutation(len(sd))]
                    X, Y = np.minimum(sd[:, 0].astype(int), w - 1), np.minimum(sd[:, 1].astype(int), h - 1)
                    sd = sd[(cov[Y, X] > .1) & (full[Y, X] < .99)]
                    if len(sd):
                        open_ = np.maximum(full, _cuts(cov, v[0], v[1], g, length * px, sd, r.random(997).astype(F), thick))
            if prev is not None:
                open_ = np.minimum(open_, 1) if False else open_
            m = edge * (1 - open_) * only
            plates[ramp[i]] = np.maximum(plates.get(ramp[i], 0), m)
        return plates

    # -------------------------------------------------------------- the calls everybody has
    def area(s, shape, colour, along=None, to=None, light=0., cuts=None, gap=None, length=26, tones=None, holes=None, rim=0., lit=False, least=3., wobble=6):
        """Fills anything. See the head."""
        cuts = s.cuts if cuts is None else cuts
        gap = s.gap if gap is None else gap
        m, x0, y0 = s._shape(shape, holes)
        if m.max() < .3:
            return s
        h, w = m.shape; px = s.px
        edge = knife(m, 0, s.facet * px * .7, .3 * px) if min(h, w) > 5 * px else m
        s._rim(edge, x0, y0, rim)
        plain = isinstance(colour, (str, tuple, list)) or (isinstance(colour, np.ndarray) and colour.ndim == 1)
        X, Y = np.meshgrid((np.arange(w) + x0) / px, (np.arange(h) + y0) / px)
        wob = 0 if not wobble else np.radians(wobble) * noise(h, w, 50 * px, s.seed + s.n)
        if plain:
            base = s.ink(colour, lit)
            if callable(light) or np.ndim(light) or light:
                other = s.lighter(colour, lit) if to is None else s.ink(to, lit)
                t = light(X, Y) if callable(light) else light
                t = np.broadcast_to(np.asarray(t, F), (h, w)).astype(F)
                a, b = (base, other) if s.lum[base] <= s.lum[other] else (other, base)
                t = t if a == base else 1 - t
                even = not (callable(light) or np.ndim(light))
                v = s._turn(s._dir(along, (h, w), x0, y0), wob)
                s._put(s._lay(edge, x0, y0, [a, b], t, v, gap, length, 1.9 if even else max(.05, min(1.6, cuts * 1.6)), least * px * px), edge, x0, y0)
            else:
                s._put({base: edge}, edge, x0, y0)
            return s
        if callable(colour):
            st = max(1, int(2 * px)); gx, gy = X[::st, ::st], Y[::st, ::st]
            c = colour(gx, gy)
            c = np.stack([np.broadcast_to(np.asarray(q, F), gx.shape) for q in c], 2) if isinstance(c, (tuple, list)) else np.broadcast_to(np.asarray(c, F), gx.shape + (3,))
            c = cv2.resize(np.ascontiguousarray(c), (w, h), interpolation=cv2.INTER_LINEAR)
        else:
            c = np.asarray(colour)
            c = c[..., :3].astype(F) / (255 if c.dtype == np.uint8 else 1)
            c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA if c.shape[1] > w else cv2.INTER_CUBIC)
        L = to_lab(c); on = m > .5
        ramp, level = s._ramp(L, on, tones or 3, lit)
        v = s._turn(s._dir(along, (h, w), x0, y0, level, 14 * px), wob)
        s._put(s._lay(edge, x0, y0, ramp, level, v, gap, length, max(.05, min(1.6, cuts * 1.6)), least * px * px), edge, x0, y0)
        return s

    @staticmethod
    def _turn(v, a):
        if np.ndim(a) == 0:
            return v
        c, n = np.cos(a), np.sin(a)
        return (v[0] * c - v[1] * n).astype(F), (v[0] * n + v[1] * c).astype(F)

    def _ramp(s, L, on, tones, lit=False, among=None):
        """One kind of colour -> its inks dark to light, and for every place where it stands between them."""
        t = L[..., 0]
        q = t[on][::max(1, int(on.sum()) // 20000)]
        lo, hi = np.percentile(q, (3, 97))
        cen = np.linspace(lo, hi, tones) if hi - lo > .02 else np.array([q.mean()])
        for _ in range(12):
            who = np.abs(q[:, None] - cen[None]).argmin(1)
            cen = np.array([q[who == i].mean() if (who == i).any() else cen[i] for i in range(len(cen))])
        cen = np.sort(cen)
        P = L[on][::max(1, int(on.sum()) // 20000)]
        names = among or s._names(lit)
        ramp, keep = [], []
        for i, c in enumerate(cen):
            near = np.abs(q - c) < max(.02, (hi - lo) / tones / 2)
            m = P[near].mean(0) if near.any() else P.mean(0)
            ch = float(np.hypot(m[1], m[2])); m = m * F([1, 1, 1]); m[1:] *= 1 + .7 * min(1, ch / .05) if ch > .03 else .6      # inks are stronger than photographs; what is nearly grey stays grey
            m[0] += (.07 if i == len(cen) - 1 else -.05 if i == 0 else 0) if len(cen) > 1 else 0
            src = {k: to_lab(s.day.get(k[2:] if k.startswith('n_') else k, s.inks[k])) for k in names}
            k = min(names, key=lambda k: float((((src[k] - m) * F([1, 2.2, 2.2])) ** 2).sum()))
            if ramp and s.lum[k] <= s.lum[ramp[-1]] + .02:
                keep[-1] = (keep[-1] + c) / 2
                continue
            ramp.append(k); keep.append(c)
        if len(ramp) == 1:
            return ramp, np.zeros(t.shape, F)
        return ramp, np.interp(t, keep, np.arange(len(keep))).astype(F)

    def after(s, photo, x, y, w, h=None, tones=3, kinds=3, size=1., detail=.5, cuts=None, gap=None, length=18, along=None, light=0., contrast=.7, facet=.3, rim=.5, inks=None, lit=False, flip=False, turn=0, shadow=None):
        """Any thing after a cut-out photograph. See the head."""
        a = world.cutout(photo) if isinstance(photo, str) else np.asarray(photo, F)
        if flip:
            a = a[:, ::-1]
        if turn:
            H, W = a.shape[:2]; M = cv2.getRotationMatrix2D((W / 2, H / 2), turn, 1)
            c, n = abs(M[0, 0]), abs(M[0, 1]); W2, H2 = int(H * n + W * c), int(H * c + W * n)
            M[:, 2] += [(W2 - W) / 2, (H2 - H) / 2]
            a = cv2.warpAffine(np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]), M, (W2, H2)); a[..., :3] /= np.maximum(a[..., 3:], 1e-3)
            q = a[..., 3] > .3; r_, c_ = np.nonzero(q.any(1))[0], np.nonzero(q.any(0))[0]; a = a[r_[0]:r_[-1] + 1, c_[0]:c_[-1] + 1]
        cuts = s.cuts if cuts is None else cuts
        gap = s.gap * .72 if gap is None else gap
        px = s.px
        h = w * a.shape[0] / a.shape[1] if h is None else h
        k = 2. if w < 420 else 840 / w                       # looked at with always the same eye, whatever px is
        ww, hh = max(8, round(w * k)), max(8, round(h * k))
        big = a.shape[1] > ww
        b = cv2.resize(np.ascontiguousarray(np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])), (ww, hh), interpolation=cv2.INTER_AREA if big else cv2.INTER_CUBIC)
        al = np.clip(b[..., 3], 0, 1); on = al > .5
        c = b[..., :3] / np.maximum(al, .05)[..., None]
        far = cv2.GaussianBlur(b[..., :3], (0, 0), 6) / np.maximum(cv2.GaussianBlur(al, (0, 0), 6), .02)[..., None]
        L0 = to_lab(np.clip(np.where(on[..., None], c, far), 0, 1))
        lo, hi = np.percentile(L0[..., 0][on], (2, 98))      # the whole scale of inks is used, whatever the photograph
        L0[..., 0] = np.clip(L0[..., 0] * (1 - contrast) + contrast * (.22 + .74 * (L0[..., 0] - lo) / (hi - lo + .02)), 0, 1)
        if light:      # the light falls from the left above, more or less strongly
            yy, xx = np.mgrid[:hh, :ww]; L0[..., 0] = np.clip(L0[..., 0] - light * (((xx / ww) * .35 + (yy / hh) * .65) - .45), 0, 1).astype(F)
        g = gather(L0.astype(F), max(1.2, size * (1.2 + .012 * min(ww, hh))))
        # kinds of colour
        q = (g[on] * F([.55, 2.2, 2.2])).astype(F); q = q[::max(1, len(q) // 12000)]
        n = min(kinds, 5)
        if n > 1 and len(q) > 50:
            cv2.setRNGSeed(5)
            _, _, cen = cv2.kmeans(q, n, None, (3, 30, 1e-3), 3, cv2.KMEANS_PP_CENTERS)
            keep = []
            for e in cen:
                if all(np.hypot(*(e - f)[1:]) > .055 or abs(e[0] - f[0]) > .30 for f in keep):
                    keep.append(e)
            who = np.stack([(((g * F([.55, 2.2, 2.2])) - e) ** 2).sum(2) for e in keep], 0).argmin(0)
        else:
            keep = [0]; who = np.zeros((hh, ww), int)
        W, H = max(2, round(w * px)), max(2, round(h * px))
        x0, y0 = int(round(x * px)), int(round(y * px))
        up = lambda f, how=cv2.INTER_CUBIC: cv2.resize(f.astype(F), (W, H), interpolation=how)
        edge = knife(up(al), 0, facet * .75 * px, .28 * px)
        if shadow:
            sh = np.zeros((H, W), F); dx, dy = int(shadow[0] * px), int(shadow[1] * px)
            M = F([[1, 0, dx], [0, 1, dy]]); pad = abs(dx) + abs(dy) + 2
            e = cv2.warpAffine(cv2.copyMakeBorder(edge, pad, pad, pad, pad, cv2.BORDER_CONSTANT), M, (W + 2 * pad, H + 2 * pad))
            s._put({s.ink(shadow[2] if len(shadow) > 2 else '#14243a', lit): e}, e, x0 - pad, y0 - pad)
        s._rim(edge, x0, y0, rim, 'paper' if not s.night else s.ink('paper', lit))
        tone = up(g[..., 0])
        v = s._dir(along, (H, W), x0, y0, tone, max(6., .09 * min(W, H)))
        allp = {}
        for i in range(len(keep)):
            sel = (who == i) & on
            if sel.sum() < 12:
                continue
            ramp, level = s._ramp(g, sel, tones, lit, inks)
            mine = up(cv2.GaussianBlur((who == i).astype(F), (0, 0), .8), cv2.INTER_LINEAR) if len(keep) > 1 else np.ones((H, W), F)
            level = up(level)
            for ink_, p in s._lay(edge, x0, y0, ramp, level, v, gap, length, max(.04, min(1.5, cuts)), (1.6 + .004 * w) * size * px * px, facet=facet).items():
                allp[ink_] = allp.get(ink_, 0) + p * (np.clip((mine - .5) * 4 + .5, 0, 1))
        if detail > 0:      # what its owner knows it by: thin dark and light things that the gathering took away
            t = cv2.GaussianBlur(L0[..., 0], (0, 0), .7).astype(F)
            ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(2.2 * k / 2)) + 3,) * 2)
            thr = .30 - .24 * detail
            for sign, op in ((-1, cv2.MORPH_CLOSE), (1, cv2.MORPH_OPEN)):
                d = (t - cv2.morphologyEx(t, op, ker)) * sign
                still = ((t - g[..., 0]) * sign) > thr * .35
                mm = knife(up((d > thr) & still & on), .8 * px * px, .5 * facet * px, .22 * px) * edge
                if mm.max() < .5:
                    continue
                names = inks or s._names(lit)
                dark, li = min(names, key=lambda n: s.lum[n]), max(names, key=lambda n: s.lum[n])
                K = dark if sign < 0 else li
                for q_ in allp:
                    allp[q_] = allp[q_] * (1 - mm)
                allp[K] = np.maximum(allp.get(K, 0), mm)
        s._put({k_: np.clip(p, 0, 1) for k_, p in allp.items()}, edge, x0, y0)
        return s

    def line(s, points, width, colour, end=None, mid=None, smooth=True, lit=False, facet=None):
        """A cut or a printed line, thick and thin."""
        p = np.asarray(points, F)
        if smooth and len(p) > 2:
            p = curve(p, 8)
        end = width * .35 if end is None else end
        q = ribbon(world.spaced(p, max(.8, width)) if len(p) > 2 else curve(p, 6), width, end, mid)
        m, x0, y0 = s._shape(q)
        n = cv2.dilate(m, np.ones((1, 1), np.uint8))
        s._put({s.ink(colour, lit): n}, n, x0, y0)
        return s

    def words(s, text, font, size, x, y, colour='paper', align='left', cut=None, seed=3, track=0., lit=True):
        """y is the line the letters stand on. Large letters get facets and a slight tilt, small ones stay calm. Gives the width."""
        font = font if os.path.exists(str(font)) else world.font(*(font if isinstance(font, tuple) else (font, 600)))
        cut = (min(1., max(0, (size - 26) / 50))) if cut is None else cut
        q, px = 4, s.px
        f = ImageFont.truetype(font, int(round(size * px * q)))
        L = lambda t: f.getlength(t) / px / q + track * len(t)
        W = L(text) - track
        x -= {'left': 0, 'middle': W / 2, 'right': W}[align]
        r = np.random.default_rng(seed)
        for i, ch in enumerate(text):
            if ch == ' ':
                continue
            cx = x + L(text[:i + 1]) - L(ch)
            im = Image.new('L', (int(f.getlength(ch) + size * px * q * .7), int(size * px * q * 1.8)))
            ImageDraw.Draw(im).text((size * px * q * .35, size * px * q * 1.2), ch, font=f, fill=255, anchor='ls')
            if cut:
                im = im.rotate(r.normal(0, .55) * cut, resample=Image.BICUBIC)
            b = np.asarray(im)
            if cut:
                cs, _ = cv2.findContours((b > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
                b = np.zeros_like(b); cv2.fillPoly(b, [cv2.approxPolyDP(c, .0085 * size * cut * px * q, True) for c in cs], 255)
            gx, gy = (cx - size * .35) * px, (y - size * 1.2) * px
            x0, y0 = int(np.floor(gx)), int(np.floor(gy))
            M = F([[1 / q, 0, gx - x0], [0, 1 / q, gy - y0]])
            H, Wd = b.shape[0] // q + 2, b.shape[1] // q + 2
            m = cv2.resize(cv2.warpAffine(b, F([[1, 0, (gx - x0) * q], [0, 1, (gy - y0) * q]]), (Wd * q, H * q)), (Wd, H), interpolation=cv2.INTER_AREA).astype(F) / 255
            s._put({s.ink(colour, lit): m}, m, x0, y0)
        return W

    def _figure(s, p, r, col, flesh, lit, cuts):
        """One part with its relief: the inks from deepest shade to light, between them cuts that go round the form; hair is cut along its strands."""
        o = np.asarray(p['outline'], F); size = float(np.sqrt(max(1, cv2.contourArea(o)))); n = p['name']; m, x0, y0 = s._shape(o); h, w = m.shape
        X, Y = np.meshgrid((np.arange(w) + x0 + .5) / s.px, (np.arange(h) + y0 + .5) / s.px); T, C, way = r.at(p['outline'], X, Y, p['colour'])
        base = s.ink(col, lit); d1 = s.darker(col, 1, lit); d2 = s.darker(col, 2, lit); up = s.lighter(base, lit); hair = n in ('hair', 'beard')
        ramp = [d1, base] if flesh else [d2, d1, base]; ramp = [a for i, a in enumerate(ramp) if a not in ramp[i + 1:]]
        T = cv2.GaussianBlur(T, (0, 0), max(.5, .3 * s.px)); a = np.radians(way + (0 if hair else 90)); v = (np.cos(a).astype(F), np.sin(a).astype(F))
        lev = np.interp(T, [-1, -.78, -.46, -.12] if flesh else [-1, -.62, -.30, .05], [-.1, .45, .75, 1.3]) if len(ramp) == 2 else np.interp(T, [-1, -.80, -.62, -.38, -.14, .05], [-.1, .4, .9, 1.35, 1.8, 2.4]) if len(ramp) == 3 else np.zeros((h, w))
        if up != base and not flesh: ramp = ramp + [up]; lev = lev + np.interp(T, [.42, .66, .95], [0, .45, 1.1]) * (lev >= len(ramp) - 2)
        gap = min(s.gap * .55, max(1.5, size * .07)); length = max(5, size * .22); put = lambda e, R_, l: s._put(s._lay(e, x0, y0, R_, l.astype(F), v, gap, length, cuts if size > 14 else .02, .8 * s.px ** 2), e, x0, y0)
        if len(ramp) > 1: put(m, ramp, lev)
        else: s._put({base: m}, m, x0, y0)
        far = np.zeros((1, 1), bool) if r.plain or flesh else np.abs(C - rgb(p['colour'])).sum(2) > .36      # a second colour: stripes, stars, a turned-up hem
        if far.any() and not flesh:
            c2 = s.ink(np.median(C[far & (m > .5)], 0) if (far & (m > .5)).any() else col, lit); e = np.minimum(m, cv2.GaussianBlur(far.astype(F), (0, 0), .5))
            if c2 != base: d = s.darker(c2, 1, lit); l2 = np.interp(T, [-1, -.5, -.2], [-.1, .4, 1.2]); (put(e, [d, c2], l2) if d != c2 else s._put({c2: e}, e, x0, y0))
        mark = s.darker(col, 1 if flesh else 2, lit)
        for l, t, wd, c in r.seams(p['outline']):
            k = mark if t < 0 else up
            if k != base: s.line(l, max(.5, min(1.4, wd * 1.1)), k, smooth=len(l) < 12, lit=lit)
        for x, y, d, c in r.dots(p['outline']): s.area([(x + max(.8, d) * math.cos(z), y + max(.8, d) * math.sin(z)) for z in np.linspace(0, 6.28, 13)[:-1]], c, lit=lit)

    def person(s, parts, rim=.5, lit=False, cuts=.5):
        """Parts from people.py, back to front."""
        if rim:
            for p in parts:
                m, x0, y0 = s._shape(p['outline']); s._rim(m, x0, y0, rim)
        for p in parts:                         # the dark place under what touches the ground
            r = p.get('relief'); t = r.touch(p['outline']) if r is not None and r.fits(p['outline']) else None
            if t is not None:
                s.shadow(t, 0, 0)
        skin = {'face', 'hand', 'neck', 'ear', 'head', 'leg', 'arm'}; tone = next((p['colour'] for p in parts if p['name'] == 'face'), None)
        for p in parts:
            if p['name'] == 'cheek' and tone is not None:
                continue
            r = p.get('relief')
            if r is not None and r.fits(p['outline']) and p['name'] not in ('eye', 'brow'):
                s._figure(p, r, tone if tone is not None and p['name'] in skin else p['colour'], p['name'] in skin, lit, cuts)
                continue
            o = np.asarray(p['outline'], F); size = float(np.sqrt(max(1, cv2.contourArea(o))))
            col = tone if tone is not None and p['name'] in skin else p['colour']; base = s.ink(col, lit); dark = s.darker(col, 1, lit)
            m, x0, y0 = s._shape(o)
            pl = {base: m}
            sh = p.get('shade')
            many = [] if sh is None else (sh if isinstance(sh, (list, tuple)) and len(sh) and np.ndim(sh[0]) == 2 else [sh])
            if many and dark != base:
                S_, sx, sy = s._shape([np.asarray(q, F) for q in many])
                f = np.zeros_like(m); a, b = sx - x0, sy - y0
                H, W = f.shape; u0, v0, u1, v1 = max(0, a), max(0, b), min(W, a + S_.shape[1]), min(H, b + S_.shape[0])
                if u1 > u0 and v1 > v0:
                    f[v0:v1, u0:u1] = S_[v0 - b:v1 - b, u0 - a:u1 - a]
                r = max(.5, min(3., size * .05) * s.px)
                lev = 1 - cv2.GaussianBlur(f, (0, 0), r) if size > 14 else 1 - f
                v = s._dir(p.get('along') if p.get('along') is not None else 90, m.shape, x0, y0)
                pl = s._lay(m, x0, y0, [dark, base], lev, v, min(s.gap * .7, max(1.6, size * .09)), max(6, size * .35), cuts if size > 14 else .02, 1.5 * s.px ** 2)
            s._put(pl, m, x0, y0)
            face = p.get('name') in ('face', 'hand', 'head', 'neck', 'ear')
            mark = s.darker(col, 2 if s.lum[dark] > .5 or face else 1, lit)
            for q in (p.get('lines') or []):
                q = np.asarray(q, F)
                if len(q) > 1 and mark != base:
                    s.line(q, max(.55, min(1.5, size * .035)), mark, smooth=len(q) < 12, lit=lit)
        return s

    def shadow(s, shape, dx, dy, colour='#14243a', lit=False):
        """The same shape in the darkest ink, moved: what a thing throws on wall or table. Call it before the thing."""
        m, x0, y0 = s._shape(shape)
        s._put({s.ink(colour, lit): m}, m, x0 + int(dx * s.px), y0 + int(dy * s.px))
        return s

    def piece(s, draw, w, h, shadow=(3, 4)):
        """What moves or is tapped: draw(t) on an empty sheet of the same hand -> a picture with a clear ground, its shadow with it."""
        t = Sheet(w, h, s.px, s.seed, s.night, {k: v for k, v in s.day.items()}, s.cuts, s.gap, s.facet)
        t.P.clear(); draw(t)
        a, c = t.pull(), t.cover
        if shadow:
            sh = cv2.warpAffine(c, F([[1, 0, shadow[0] * s.px], [0, 1, shadow[1] * s.px]]), (t.W, t.H)) * .5
            dark = min(s.inks.values(), key=lambda v: to_lab(v)[0])
            al = c + sh * (1 - c)
            a = (a / 255. * c[..., None] + dark * (sh * (1 - c))[..., None]) / np.maximum(al, 1e-3)[..., None] * 255
            c = al
        return Image.fromarray(np.dstack([np.clip(a, 0, 255), c * 255]).astype(np.uint8), 'RGBA')

    # -------------------------------------------------------------- what is at hand
    def _rng(s, seed):
        return np.random.default_rng(seed * 7919 + 13)

    def sky(s, y0, y1, top, low, x0=None, x1=None, from_=.45, along=0, cuts=.45, gap=None):
        """top ink above, low ink below, opened by long level cuts from the share `from_` of the way down."""
        x0, x1 = 0 if x0 is None else x0, s.w if x1 is None else x1
        f = lambda x, y: np.clip(((y - y0) / (y1 - y0) - from_) / (1 - from_) * 1.25, 0, 1.2)
        dark = s.lum[s.ink(top)] <= s.lum[s.ink(low)]
        return s.area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], top if dark else low, along=along, to=low if dark else top, light=f if dark else (lambda x, y: 1.1 - f(x, y)), cuts=cuts, gap=gap or s.gap * 1.25, length=70, wobble=4)

    def cloud(s, x, y, w, colour='#f2ead8', shade='#accdd4', h=None, seed=1, light=(-1, -1), lit=False):
        """A heap cloud: flat below, towers above; x, y = the middle of its foot."""
        h = w * .42 if h is None else h; r = s._rng(seed); px = s.px
        W, H = int(w * 1.3 * px), int(h * 1.5 * px)
        X, Y = np.meshgrid(np.linspace(-.65, .65, W), np.linspace(1.35, -.15, H))
        base = np.zeros_like(X); k = r.integers(3, 6)
        for i in range(k):      # towers of different height, each from noise and no circle
            c, b, t = r.uniform(-.32, .32), r.uniform(.16, .30), r.uniform(.45, 1.)
            base = np.maximum(base, t * np.clip(1 - ((X - c) / (b * 1.15)) ** 2, 0, 1) ** .8)
        base = np.maximum(base, .32 * np.clip(1 - (X / .56) ** 2, 0, 1)) * np.clip(1.7 * (1 - (X / .6) ** 2), 0, 1)
        rough = noise(H, W, .16 * w * px, seed + 3, 4)
        m = ((base + .20 * rough * np.clip(Y * 3, 0, 1) - Y) > 0) & (Y > .03 + .03 * noise(H, W, (.3 * h * px, .3 * w * px), seed + 9))
        m = knife(m.astype(F), .01 * W * H, .7 * px, 1.0 * px)
        d = cv2.GaussianBlur(m, (0, 0), .10 * w * px)
        lev = .5 + 1.5 * (d - cv2.warpAffine(d, F([[1, 0, light[0] * -.08 * w * px], [0, 1, light[1] * -.10 * w * px]]), (W, H), borderMode=cv2.BORDER_REPLICATE)) * -1 + .9 * (np.clip(Y, 0, 1) - .30) + .10 * rough
        a = s._shape((m, x - w * .65, y - h * 1.35))
        inks = sorted({s.ink(shade, lit), s.ink(colour, lit)}, key=lambda q: s.lum[q])
        level = lev.astype(F) if len(inks) > 1 else np.zeros((H, W), F)
        v = s._dir(lambda X_, Y_: 12 * np.sin(X_ / (.12 * w)), (H, W), a[1], a[2])
        s._put(s._lay(m, a[1], a[2], inks, level, v, s.gap, w * .12, .5, 8 * px * px), m, a[1], a[2])
        return s

    def hills(s, y, h, colour, seed=1, x0=None, x1=None, foot=None, ridge=None, shade=None, snow=None, light=1, rough=1., cuts=None):
        """A range: ridge between y - h and y, filled down to foot. ridge: own points (from world.panorama). shade: the dark flanks' ink, snow: ink of the tops."""
        x0, x1 = -4 if x0 is None else x0, s.w + 4 if x1 is None else x1
        foot = y if foot is None else foot
        n = int((x1 - x0) / 1.5); X = np.linspace(x0, x1, n)
        if ridge is None:
            t = noise(8, n, (99, max(20, h * 1.5)), seed, 1)[4] * .5 + .30 * noise(8, n, (99, max(5, h * .45)), seed + 1, 3)[4] * rough
            t = (t - t.min()) / (np.ptp(t) + 1e-6); Y = y - h * t
        else:
            q = np.asarray(ridge, F); Y = np.interp(X, q[:, 0], q[:, 1])
        P = np.vstack([np.c_[X, Y], [[x1, foot], [x0, foot]]])
        dark = s.darker(colour) if shade is None else shade
        ys = lambda x: np.interp(x, X, Y)
        # flanks: a rib runs down from every summit, first steep, then leaning; one side of it lies in the shade
        g = cv2.GaussianBlur(Y.astype(F)[None], (0, 0), max(1, h * .10))[0]
        slope = np.gradient(g, X)
        def tone(x, yy):
            d = np.maximum(0, yy - ys(x)); lean = noise(*x.shape, max(4, h * .5) * s.px, seed + 5) * h * .16
            u = x + lean * np.clip(d / h, 0, 1) - light * d * .28
            k = np.interp(u, X, slope) * light
            return np.clip(.55 - k * 1.5 + .25 * noise(*x.shape, max(3, h * .22) * s.px, seed + 6, 2) + .35 * np.clip(d / h - .5, 0, 1), 0, 1.2)
        s.area(P, dark, to=colour, light=tone, along=lambda x, yy: 90 - np.degrees(np.arctan(np.interp(x, X, slope))) * .6 - 38 * np.sign(np.interp(x, X, slope)) * np.clip(np.abs(np.interp(x, X, slope)) * 3, 0, 1), cuts=cuts, length=max(8, h * .22), gap=max(2.2, s.gap * min(1, .35 + h / 160)))
        if snow:
            top = Y.min(); lim = top + h * .42 + h * .16 * noise(8, n, (99, h * .22), seed + 8, 2)[4]
            on = Y < lim
            for a, b in _runs(on):
                if b - a > 4:
                    up = np.c_[X[a:b], Y[a:b]]; lo = np.c_[X[a:b], np.maximum(Y[a:b] + 1, lim[a:b] + h * .06 * np.sign(np.sin(X[a:b] / (h * .05))))][::-1]
                    s.area(np.vstack([up, lo]), s.lighter(colour), to=snow, light=lambda x, yy: tone(x, yy) + .15, along=70, cuts=.3, gap=max(2, s.gap * .6), length=h * .12)
        return s

    def tree(s, kind, x, y, h, colour=None, seed=1, light=-1, trunk=None, dark=None):
        """kind: spruce, larch, pine, poplar, birch, broad, bare. x, y = foot of the trunk, h = height. light: -1 from the left, 1 from the right."""
        r = s._rng(seed)
        colour = {'spruce': '#466e5c', 'pine': '#466e5c', 'larch': '#e2a02c', 'birch': '#e2a02c', 'poplar': '#7f9a50', 'broad': '#7f9a50', 'bare': '#14243a'}[kind] if colour is None else colour
        dark = s.darker(colour) if dark is None else dark; trunk = s.darker(colour, 2) if trunk is None else trunk
        lean = r.normal(0, .012) * h
        ax = lambda t: x + lean * t + .01 * h * np.sin(t * 5 + seed)
        if kind in ('spruce', 'larch', 'poplar'):
            half = {'spruce': .19, 'larch': .22, 'poplar': .13}[kind] * h * r.uniform(.88, 1.12)
            n = int({'spruce': 9, 'larch': 7, 'poplar': 11}[kind] + min(5, h / 60)); low = {'spruce': .05, 'larch': .12, 'poplar': .06}[kind]
            s.line([(ax(0), y + .01 * h), (ax(.9), y - .9 * h)], max(1, .035 * h), trunk, end=.4)
            L, R = [], []
            for i in range(n):
                t0, t1 = low + (1 - low) * (i / n) ** .92, low + (1 - low) * ((i + 1) / n) ** .92
                for sg, out in ((-1, L), (1, R)):
                    w = half * ((1 - t0) ** .85 if kind != 'poplar' else np.sin(np.pi * min(1, .12 + t0 * .9)) ** .6) * r.uniform(.74, 1.16)
                    dr = (.032 if kind == 'spruce' else -.012) * h * r.uniform(.5, 1.3)
                    k = 3 if h > 60 else 1
                    out.append((ax(t0) + sg * w, y - t0 * h + dr))
                    for j in range(1, k + 1):
                        q = j / (k + 1); out.append((ax(t0) + sg * w * (1 - q * (.62 if kind != 'poplar' else .2)), y - (t0 + (t1 - t0) * (q * .75)) * h + dr * (1 - q) + r.normal(0, .006) * h))
                    out.append((ax(t1) + sg * w * (.34 if kind != 'poplar' else .8), y - (t0 + (t1 - t0) * .82) * h))
            P = L + [(ax(1), y - h)] + R[::-1]
            f = lambda X_, Y_: .52 + light * (X_ - ax(0) - lean * (y - Y_) / h) / (half * np.clip(1.05 - (y - Y_) / h, .08, 1)) * .55
            al = lambda X_, Y_: 90 + np.sign(ax(0) - X_) * np.clip(np.abs(X_ - ax(0)) / half * 3, 0, 1) * (-58 if kind == 'spruce' else -40 if kind == 'larch' else -14)
            s.area(P, dark, to=colour, light=f, along=al, cuts=.45, gap=np.clip(h * .035, 1.7, s.gap), length=h * .09, wobble=0)
            return s
        # crowns out of boughs: each bough a lump with a ragged edge, lighter where the sun is
        limbs = []
        th = {'pine': .055, 'birch': .035, 'broad': .06, 'bare': .05}[kind] * h
        top = {'pine': .82, 'birch': .9, 'broad': .72, 'bare': .55}[kind]
        s.line([(x, y + .01 * h), (ax(.35), y - .35 * h), (ax(1) + lean, y - top * h)], th, trunk, end=th * .25)
        n = {'pine': 6, 'birch': 8, 'broad': 9, 'bare': 9}[kind]; wide = {'pine': .27, 'birch': .20, 'broad': .33, 'bare': .3}[kind] * h
        for i in range(n):
            t = i / (n - 1); a = r.uniform(.8, 1.1)
            if kind == 'pine':
                q = (.40 + .54 * t, wide * (1 - .55 * t) * a * (1 if i % 2 else -1), .13 * h * (1.1 - .35 * t), .42)
            elif kind == 'birch':
                q = (.36 + .56 * t, wide * np.sin(np.pi * (.2 + .7 * t)) * .7 * a * (1 if i % 2 else -1), .115 * h * (1.2 - .5 * t), 1.15)
            else:
                an = np.pi * (.02 + .96 * t); q = (.55 + .30 * np.sin(an) * a, wide * np.cos(an) * a, .15 * h, .85)
            bx, by = ax(q[0]) + q[1], y - q[0] * h
            s.line([(ax(max(.2, q[0] - .16)), y - max(.2, q[0] - .16) * h), ((ax(q[0]) + bx) / 2, by + .05 * h), (bx, by)], th * (.55 if kind != 'bare' else .7), trunk, end=.5)
            limbs.append((bx, by, q[2], q[3]))
            if kind == 'bare':
                for sg in (-1, 1):
                    s.line([((ax(q[0]) + bx) / 2, by + .05 * h), (bx + sg * .03 * h, by - .05 * h), (bx + sg * .10 * h + .04 * h * np.sign(q[1]), by - .13 * h)], th * .3, trunk, end=.4)
        if kind == 'bare':
            return s
        if kind == 'broad':
            limbs.append((ax(.7), y - .72 * h, .24 * h, .8))
        px = s.px; x0, y0 = x - .62 * h, y - 1.12 * h
        W, H = int(1.24 * h * px), int(1.05 * h * px)
        X_, Y_ = np.meshgrid(np.arange(W) / px + x0, np.arange(H) / px + y0)
        rag = noise(H, W, max(1.5, .05 * h * px), seed + 2, 3); fl = np.full((H, W), -9., F); lev = np.zeros((H, W), F)
        for bx, by, rad, sq in limbs:
            u, v = (X_ - bx) / rad, (Y_ - by) / (rad * sq)
            f = 1 - np.sqrt(u * u + v * v) + .40 * rag
            l = .5 + light * u * .42 - v * .42
            lev = np.where(f > fl, l, lev); fl = np.maximum(fl, f)
        m = knife((fl > 0).astype(F), (.018 * h * px) ** 2, .25 * px, .3 * px)
        s.area((m, x0, y0), dark, to=colour, light=lambda a_, b_: _fit(lev, a_.shape) + .12, along=(35 if light < 0 else 145) if kind != 'birch' else 80, cuts=.45, gap=np.clip(h * .03, 1.7, s.gap * .9), length=h * .07, wobble=25)
        return s

    def woods(s, x0, x1, y, h, kinds=('spruce', 'larch', 'pine'), colours=None, seed=1, dense=1., back=True, light=-1):
        """Trees side by side, no two alike, y = their foot (a number or a function of x). colours: {kind: colour}."""
        r = s._rng(seed); foot = y if callable(y) else (lambda x: y); C = colours or {}
        for row in ((1, 0) if back else (0,)):
            x = x0 + r.uniform(0, .2) * h
            while x < x1:
                k = kinds[int(r.integers(len(kinds)))]; hh = h * r.uniform(.62, 1.1) * (.92 if row else 1)
                s.tree(k, x, foot(x) - row * h * .10, hh, C.get(k), int(r.integers(1e6)), light)
                x += hh * r.uniform(.20, .42) / dense
        return s

    def water(s, y0, y1, colour, light='#accdd4', x0=None, x1=None, glitter=.18, seed=1, over=False):
        """Level cuts, narrow far away and wide near by. over=True: only the cuts, over what is there."""
        x0, x1 = 0 if x0 is None else x0, s.w if x1 is None else x1
        if not over:
            s.area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], colour)
        n = 4; e = y0 + (y1 - y0) * (np.linspace(0, 1, n + 1) ** 1.4)
        for i in range(n):
            a, b = e[i], e[i + 1]; W, H = max(2, int((x1 - x0) * s.px)), max(2, int((b - a) * s.px)); g = 2.4 + 1.7 * i
            f = noise(H, W, (max(3, g * 1.6 * s.px), g * 16 * s.px), seed + i, 2)
            if x0 > 0 or x1 < s.w:      # a path of light: ragged at its sides
                f = f - 2.2 * np.abs(np.linspace(-1, 1, W, dtype=F))[None] ** 3
            cov = np.clip((f - np.quantile(f, 1 - glitter * 1.6)) * 1.3 + .1, 0, .8).astype(F) * (f > np.quantile(f, 1 - glitter * 1.6))
            r = s._rng(seed + i); sd = np.c_[r.random(2500) * W, r.random(2500) * H].astype(F)
            z = np.zeros((H, W), F); m = _cuts(cov, z + 1, z, g * s.px, g * 9 * s.px, sd, r.random(997).astype(F), .75)
            s._put({s.ink(light): m}, m, int(x0 * s.px), int(a * s.px))
        return s

    def mirror(s, y, y1, colour, ripple=1., calm=.75, seed=1, x0=None, x1=None):
        """What stands above the line y is given back below it down to y1, drawn out and slit by the water, whose ink is `colour`."""
        px = s.px; a, b = int(round(y * px)), min(s.H, int(round(y1 * px))); H, W = b - a, s.W
        d = np.arange(H, dtype=F)[:, None]; X = np.arange(W, dtype=F)[None]
        row = noise(H, 8, (2.6 * px, 99), seed + 1)[:, :1]
        sx = (X + row * (.5 * px + d * .03) * ripple + ripple * .02 * d * noise(H, W, (3 * px, 40 * px), seed + 2)).astype(F)
        sy = np.repeat((a - 1 - d * 1.04).astype(F), W, 1)
        r = s._rng(seed); z = np.zeros((H, W), F)
        cov = np.clip((1 - calm) * (.35 + 1.5 * d / H) * z.__add__(1) + .12 * noise(H, W, (8 * px, 60 * px), seed + 3), 0, .85).astype(F)
        sd = np.c_[r.random(int(W * H / (3 * px) ** 2)) * W, r.random(int(W * H / (3 * px) ** 2)) * H].astype(F)
        slit = _cuts(cov, z + 1, z, 3.1 * px, 46 * px, sd, r.random(997).astype(F), .8)
        base = s.ink(colour); pl = {}
        for k in list(s.P):
            p = cv2.remap(s.P[k], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            pl[k] = knife(p, 2 * px * px, .3 * px, .4 * px) if p.max() > .5 else p
        bare = 1 - np.clip(sum(pl.values()), 0, 1)
        pale = s.lighter(colour); pl[pale] = np.maximum(pl.get(pale, 0), bare)
        for k in pl: pl[k] = pl[k] * (1 - slit)
        pl[base] = np.maximum(pl.get(base, 0), slit)
        e = np.ones((H, W), F)
        if x0 is not None: e[:, :max(0, int(x0 * px))] = 0
        if x1 is not None: e[:, int(x1 * px):] = 0
        s._put({k: v * e for k, v in pl.items()}, e, 0, a)
        return s

    def ground(s, shape, colour, to=None, seed=1, light=.16, along=0, size=1.):
        """Earth, sand, floor, a table: one ink with few lone cuts lying in groups."""
        f = lambda X, Y: np.clip(light * 2.2 * (noise(*X.shape, (20 * size * s.px, 60 * size * s.px), seed) + .1), 0, .7)
        return s.area(shape, colour, along=along, to=to, light=f, cuts=.95, gap=s.gap * 1.2 * size, length=16 * size)

    def grass(s, x0, x1, y, h, colour='#466e5c', seed=1, dense=1., tips=None):
        """Blades in tufts, y = their foot (number or function of x)."""
        r = s._rng(seed); foot = y if callable(y) else (lambda x: y); C = [s.ink(colour), s.darker(colour), tips or s.lighter(colour)]
        for x in np.sort(r.uniform(x0, x1, int((x1 - x0) / h * 9 * dense))):
            hh = h * r.uniform(.45, 1.1); b = r.normal(.12, .30) * hh
            s.line([(x, foot(x) + 1), (x + b * .3, foot(x) - hh * .6), (x + b, foot(x) - hh)], max(.8, h * .055), C[r.choice(3, p=[.5, .33, .17])], end=.3)
        return s

    def reeds(s, x0, x1, y, h, colour='#e2a02c', seed=1, n=14, head='#bc422a', wind=.12):
        """Reeds with leaves and plumes, y = where they stand."""
        r = s._rng(seed)
        for x in r.uniform(x0, x1, n):
            hh = h * r.uniform(.6, 1.05); b = (wind + r.normal(0, .06)) * hh; c = colour if r.random() < .65 else s.darker(colour)
            at = lambda t: (x + b * t ** 2, y - hh * t)
            s.line([at(0), at(.5), at(1)], max(1, h * .012), c, end=.6)
            for t in r.uniform(.25, .8, 3):
                sg = 1 if r.random() < .5 + wind else -1; p = at(t); L = hh * r.uniform(.18, .32)
                s.line([p, (p[0] + sg * L * .5, p[1] - L * .55), (p[0] + sg * L, p[1] - L * .25)], .8, c, end=.3, mid=max(1.4, h * .016))
            p, q = at(.90), at(1.02)
            s.line([p, ((p[0] + q[0]) / 2 + 1, (p[1] + q[1]) / 2), (q[0] + hh * .03, q[1])], h * .02, head, end=.5, mid=h * .035)
        return s

    def leaf(s, x, y, size, angle=0, colour='#466e5c', kind='oval', seed=1, vein=None, light=-1):
        """kind: oval, long, heart, maple. x, y = where the stalk begins, angle = where the tip points (degrees, 0 right, -90 up)."""
        r = s._rng(seed); a = np.radians(angle); t = np.linspace(0, 1, 26); bend = r.normal(0, .10)
        prof = {'oval': .23 * np.sin(np.pi * t ** .75) ** 1.2, 'long': .10 * np.sin(np.pi * t ** .7), 'heart': .38 * np.clip(np.sin(np.pi * np.clip(t * .97 + .03, 0, 1) ** .5), 0, 1) ** 1.1, 'maple': .34 * np.clip(np.sin(np.pi * t ** .7), 0, 1) ** .8 * (.55 + .6 * np.abs(np.sin(t * 9.4 + .5)))}[kind]
        mid = np.c_[t, bend * np.sin(np.pi * t)]
        to_ = lambda P: np.c_[x + size * (P[:, 0] * np.cos(a) - P[:, 1] * np.sin(a)), y + size * (P[:, 0] * np.sin(a) + P[:, 1] * np.cos(a))]
        O = to_(np.vstack([mid + np.c_[0 * t, prof], (mid - np.c_[0 * t, prof])[::-1]]))
        side = lambda X, Y: ((Y - y) * np.cos(a) - (X - x) * np.sin(a)) / size - bend * np.sin(np.pi * np.clip(((X - x) * np.cos(a) + (Y - y) * np.sin(a)) / size, 0, 1))
        s.area(O, s.darker(colour), to=colour, light=lambda X, Y: .72 - light * side(X, Y) * 3.4 * np.sign(-np.cos(a) or 1) * -1, along=lambda X, Y: angle + np.where(side(X, Y) > 0, 42, -42), cuts=.55, gap=np.clip(size * .05, 1.7, s.gap), length=size * .22, wobble=0)
        s.line(to_(mid[:-2]), max(.8, size * .022), vein or s.lighter(colour), end=.4)
        return s

    def stone(s, kind, x, y, w, colour=None, seed=1, h=None, light=(-.6, -1), shadow=True, turn=0):
        """kind: plain, banded, veined, speckled, split. x, y = middle of the foot."""
        r = s._rng(seed); h = w * r.uniform(.55, .72) if h is None else h
        colour = {'plain': 'stone', 'banded': 'blue', 'veined': 'green', 'speckled': 'red', 'split': 'stone'}[kind] if colour is None else colour
        colour = s.ink(colour) if colour in s.inks or str(colour).startswith('#') or not isinstance(colour, str) else s.ink('#9692a0')
        a = np.linspace(0, 2 * np.pi, 40, endpoint=False); e = 2.5 + r.uniform(-.2, .5)
        rad = (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e)
        for k in (2, 3, 5): rad = rad * (1 + r.normal(0, .035) * np.cos(k * a + r.uniform(0, 6)))
        q = np.radians(turn + r.normal(0, 5)); P = np.c_[rad * np.cos(a) * w / 2, rad * np.sin(a) * h / 2]
        P = np.c_[P[:, 0] * np.cos(q) - P[:, 1] * np.sin(q), P[:, 0] * np.sin(q) + P[:, 1] * np.cos(q)]; P += [x, y - P[:, 1].max()]
        cy = P[:, 1].mean()
        if shadow:
            s.area(np.c_[P[:, 0] - light[0] * w * .10, np.maximum(P[:, 1], cy) + h * .07], min(s._names(), key=lambda k: s.lum[k]))
        dark = s.darker(colour, 1)
        X0, Y0 = P.min(0)
        f = lambda X, Y: 1.35 - np.hypot((X - x) / w * 1.5 - light[0] * .5, (Y - cy) / h * 1.5 - light[1] * .45) * .95 + .10 * noise(*X.shape, w * .3 * s.px, seed + 1)
        s.area(P, dark, to=colour, light=f, along=lambda X, Y: turn + np.degrees(np.arctan2((Y - cy) / h, 1.2)) * 1.1 * np.sign(X - x + 1e-3) + 4, cuts=.38, gap=np.clip(w * .035, 1.8, s.gap), length=w * .22, rim=.4)
        pale = s.lighter(colour) if s.lum[s.ink(colour)] > .5 else s.ink('paper')
        m, x0, y0 = s._shape(P); H, W = m.shape
        U, V = np.meshgrid(np.arange(W) / s.px / w, np.arange(H) / s.px / h)
        th = r.uniform(-.5, .5) if kind != 'banded' else r.normal(.1, .12)
        c = V * np.cos(th) + U * np.sin(th) + .055 * noise(H, W, w * .35 * s.px, seed + 4, 2)
        if kind == 'banded':
            z = c * r.uniform(4.5, 6.5); k = np.floor(z); g = (np.abs(z - k - .5) < .11 + .10 * np.sin(k * 7.3 + seed)) & (r.random(64)[np.clip(k.astype(int), 0, 63)] < .8)
        elif kind == 'veined':
            g = (np.abs(c - .5) < .028 + .022 * noise(H, W, w * .2 * s.px, seed + 6)) | (np.abs(U * np.cos(th) - V * np.sin(th) * .7 - .62 + .05 * noise(H, W, w * .3 * s.px, seed + 7)) < .010)
        elif kind == 'speckled':
            n = noise(H, W, max(1.2, w * .028 * s.px), seed + 5, 2); g = n > np.quantile(n, .93)
        elif kind == 'split':
            g = np.abs(c - .42) < .012
        else:
            return s
        g = knife(g.astype(F), .6 * s.px ** 2, .2 * s.px, .25 * s.px) * m
        k = pale if kind != 'split' else min(s._names(), key=lambda k: s.lum[k])
        s._put({k: g}, g, x0, y0)
        return s

    def stones(s, shape, size=16, colours=('#9692a0', '#accdd4', '#f2ead8', '#9692a0'), between='#14243a', far=.35, seed=1, under=None):
        """A beach or bed of pebbles, small at the top of the shape and large below. far: size at the top against the bottom. under: the ink of water over them (two tones only)."""
        r = s._rng(seed); m, x0, y0 = s._shape(shape); px = s.px; H, W = m.shape
        X0, Y0, X1, Y1 = x0 / px, y0 / px, (x0 + W) / px, (y0 + H) / px
        lo = s.ink(between) if under is None else s.ink(under)
        s._put({lo: m}, m, x0, y0)
        C = [s.ink(c) for c in colours] if under is None else [s.lighter(under)]
        y = Y0 - size * far; row = 0
        while y < Y1 + size * .4:
            k = far + (1 - far) * np.clip((y - Y0) / max(1, Y1 - Y0), 0, 1); d = size * k; x = X0 - r.uniform(0, d); row += 1
            while x < X1 + d:
                w = d * r.choice([.62, .85, 1., 1.25, 1.6], p=[.2, .28, .27, .17, .08]); h = d * r.uniform(.50, .74)
                cx, cy = x + w / 2, y + r.normal(0, .10) * d
                a = np.linspace(0, 2 * np.pi, 11, endpoint=False) + r.uniform(0, .5); e = r.uniform(2.1, 3.2)
                rad = (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e) * (1 + r.normal(0, .06, 11))
                P = curve(np.c_[cx + rad * np.cos(a) * w * .47, cy + rad * np.sin(a) * h * .5], 3, closed=True)
                g, u, v = s._shape(P); a_, b_ = max(0, x0 - u), max(0, y0 - v)
                if g[g.shape[0] // 2, g.shape[1] // 2] > 0 and (under is None or r.random() < .42):      # below water only some are seen
                    G = np.zeros_like(g); vv, uu = max(0, y0 - v), max(0, x0 - u); v2, u2 = min(g.shape[0], y0 + H - v), min(g.shape[1], x0 + W - u)
                    if v2 > vv and u2 > uu:
                        G[vv:v2, uu:u2] = g[vv:v2, uu:u2] * m[v + vv - y0:v + v2 - y0, u + uu - x0:u + u2 - x0]
                        c = C[int(r.integers(len(C)))]; pl = {c: G}
                        if under is None and d > 7:      # one side in the shade, one cut
                            S_ = cv2.warpAffine(g, F([[1, 0, -.05 * w * px], [0, 1, -.20 * h * px]]), (g.shape[1], g.shape[0]))
                            dk = s.darker(c); sh = G * (1 - S_)
                            if dk != lo: pl = {c: G - sh, dk: sh}
                        s._put(pl, G, u, v)
                x += w * r.uniform(1.0, 1.10)
            y += d * .56
        return s

    def house(s, x, y, w, h, wall='#e2a02c', roof='#14243a', seed=1, windows=2, floors=1, door=None, side=.45, light=-1, frame='#f2ead8', chimney=True, boards=True):
        """Gable to the front, long side beside it. x, y = left lower corner of the gable, w = whole width, h = up to the ridge."""
        g = w * (1 - side); e = y - h * .58; top = y - h; sx = 1
        shade = s.darker(wall); dk = min(s._names(), key=lambda k: s.lum[k])
        s.area([(x + g, e), (x + w, e), (x + w, y - h * .02), (x + g, y)], shade, along=90)
        s.area([(x, y), (x, e), (x + g / 2, top), (x + g, e), (x + g, y)], wall)
        if boards:
            r = s._rng(seed)
            for u in np.arange(.08, .96, max(.07, 5 / g)):
                yt = e - (h * .42) * (1 - abs(u - .5) * 2) + 3
                a, b = sorted(r.uniform(0, 1, 2)); L = y - yt
                s.line([(x + g * u, yt + a * L * .4), (x + g * u, yt + (.45 + .55 * b) * L)], max(.7, w * .006), shade, end=.5, smooth=False)
        o = w * .045
        s.area([(x + g / 2, top - o * .3), (x + w - g * .02 + o * .4 - g * .28 * 0, top - o * .3), (x + w + o, e + o * .8), (x + g + o * .9, e + o * .9)], roof, along=65, light=.10, gap=s.gap)
        s.line([(x - o, e + o * 1.1), (x + g / 2, top)], w * .03, roof, end=w * .03, smooth=False); s.line([(x + g / 2, top), (x + g + o, e + o * 1.1)], w * .03, roof, end=w * .03, smooth=False)
        if chimney:
            cx = x + g / 2 + (w - g / 2) * .45; s.area([(cx, top + h * .04), (cx, top - h * .10), (cx + w * .06, top - h * .10), (cx + w * .06, top + h * .04)], shade)
        ww, wh = min(w * .10, g / (windows * 2.0)), min(h * .15, w * .13)
        for f in range(floors):
            yy = y - h * .58 * (f + .62) / floors
            for i in range(windows):
                s.window(x + g * (i + .5) / windows - ww / 2, yy - wh / 2, ww, wh, frame)
            for i in range(max(1, windows - 1)):
                s.window(x + g + (w - g) * (i + .5) / max(1, windows - 1) - ww / 2, yy - wh / 2, ww, wh, frame)
        if door:
            s.area([(x + g * .42, y), (x + g * .42, y - h * .30), (x + g * .60, y - h * .30), (x + g * .60, y)], door)
        return s

    def window(s, x, y, w, h, frame='#f2ead8', glass=None, lit=None, bars=(2, 2)):
        """A window; at night it is lit unless lit=False."""
        on = s.night if lit is None else lit; q = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        b = max(.8, w * .09); s.area([(x - b, y - b), (x + w + b, y - b), (x + w + b, y + h + b), (x - b, y + h + b)], frame)
        s.area(q, ('lamp' if s.night else 'gold') if on else (glass or min(s._names(), key=lambda k: s.lum[k])), lit=bool(on))
        for i in range(1, bars[0]): s.line([(x + w * i / bars[0], y), (x + w * i / bars[0], y + h)], b * .8, frame, end=b * .8, smooth=False)
        for i in range(1, bars[1]): s.line([(x, y + h * i / bars[1]), (x + w, y + h * i / bars[1])], b * .8, frame, end=b * .8, smooth=False)
        return s

    def wall(s, shape, colour, kind='boards', size=26, to=None, seed=1, open_=.5):
        """kind: boards, bricks, stones, plaster. The joints are cut, here and there only (open_ = share), so that the wall stays still."""
        s.area(shape, colour); m, x0, y0 = s._shape(shape); px = s.px; H, W = m.shape; r = s._rng(seed)
        X, Y = np.meshgrid((np.arange(W) + x0) / px, (np.arange(H) + y0) / px); t = max(.55, size * .035)
        wob = .4 * noise(H, W, 9 * px, seed); keep = noise(H, W, size * 1.6 * px, seed + 2, 2) > np.quantile(noise(H, W, size * 1.6 * px, seed + 2, 2), 1 - open_)
        if kind == 'boards':
            g = np.abs((X + wob) % size - size / 2) < t * .8
        elif kind == 'bricks':
            b = size * .42; k = np.floor(Y / b); g = (np.abs((Y + wob) % b - b / 2) > b / 2 - t * .8) | (np.abs((X + (k % 2) * size / 2 + wob) % size - size / 2) > size / 2 - t * .8)
        elif kind == 'stones':
            b = size * .6; k = np.floor((Y + 2 * wob) / b); q = size * (1.1 + .35 * np.sin(k * 5.1)); g = (np.abs((Y + 2 * wob) % b - b / 2) > b / 2 - t) | (np.abs((X + 2 * wob + k * size * .37) % q - q / 2) > q / 2 - t)
        else:
            return s.area(shape, colour, to=to, light=lambda a, b: np.clip(.35 * noise(*a.shape, size * 2 * px, seed + 3), 0, .5), along=70, cuts=.9, length=size * .4)
        g = knife((g & keep).astype(F), 2 * px * px, .25 * px, .2 * px) * m
        s._put({s.ink(to) if to else s.darker(colour): g}, g, x0, y0)
        return s

    def lamp(s, x, y, w, colour='#1b2136', cord=None, glow='paper'):
        """A hanging lamp: shade, bulb, cord. x, y = middle of its lower edge."""
        if cord is not None:
            s.line([(x, cord), (x, y - w * .5)], max(1, w * .03), colour, end=max(1, w * .03), smooth=False)
        t = np.linspace(-1, 1, 21); b = np.c_[x + t * w * .2, y + w * .10 * np.sqrt(1 - t * t)]
        s.area(np.vstack([b, [[x + w * .2, y - 2], [x - w * .2, y - 2]]]), glow, lit=True)
        P = curve([(x - w / 2, y), (x - w * .44, y - w * .16), (x - w * .22, y - w * .33), (x - w * .09, y - w * .42), (x - w * .07, y - w * .54)], 6)
        P = np.vstack([P, np.c_[2 * x - P[::-1, 0], P[::-1, 1]]])
        s.area(P, colour, to=s.lighter(colour), light=lambda X, Y: .35 - (X - x) / w * 1.1, along=lambda X, Y: 90 + (X - x) / w * -60, gap=max(1.8, w * .05), length=w * .3)
        return s

    def bird(s, kind, x, y, w, colour='#9692a0', head=None, beak='#bc422a', flip=False, seed=1, belly='#f2ead8'):
        """kind: duck (swims), song (sits), gull (flies), heron (stands). x, y = middle of the water line or the feet, w = length."""
        f = -1 if flip else 1; A = lambda P: np.c_[x + f * w * np.asarray(P, F)[:, 0], y + w * np.asarray(P, F)[:, 1]]
        C = lambda P, n=5: A(curve(P, n, closed=True)); dk = min(s._names(), key=lambda k: s.lum[k]); head = head or s.darker(colour)
        ln = lambda P, t, c, e=None: s.line(A(P), t * w, c, end=e)
        if kind == 'duck':
            s.area(C([(-.38, .0), (-.40, -.11), (-.30, -.20), (-.20, -.17), (0, -.23), (.28, -.18), (.50, -.10), (.40, -.02), (.2, .03), (-.2, .04)]), belly, to=s.lighter(colour), rim=.4)
            s.area(C([(-.20, -.12), (0, -.225), (.28, -.18), (.50, -.10), (.30, -.05), (.05, -.05)]), s.darker(colour), to=colour, light=lambda X, Y: .9 - (Y - y + .2 * w) / (.16 * w) * .8, along=12, gap=max(1.8, w * .022), length=w * .12)
            s.area(C([(-.38, -.10), (-.37, -.25), (-.43, -.33), (-.36, -.42), (-.25, -.41), (-.20, -.33), (-.21, -.20), (-.22, -.10)]), head, rim=.4)
            s.area(A([(-.41, -.36), (-.60, -.315), (-.605, -.295), (-.41, -.305)]), beak); ln([(-.342, -.365), (-.330, -.365)], .02, 'paper', .02 * w)
        elif kind == 'song':
            for q in (-.02, .06): ln([(q, -.18), (q + .01, 0)], .014, dk, 1)
            s.area(A([(.22, -.30), (.62, -.12), (.58, -.06), (.16, -.20)]), s.darker(colour))
            s.area(C([(-.26, -.46), (-.20, -.60), (-.06, -.62), (.04, -.50), (.22, -.34), (.26, -.22), (.10, -.13), (-.12, -.16), (-.25, -.30)]), colour, to=belly, light=lambda X, Y: .25 - f * (X - x) / w * 1.6 + (Y - y + .4 * w) / w, along=60, gap=max(1.8, w * .03), length=w * .12, rim=.4)
            s.area(C([(-.02, -.44), (.16, -.40), (.36, -.20), (.10, -.24)]), s.darker(colour)); s.area(A([(-.25, -.53), (-.36, -.49), (-.24, -.47)]), dk); ln([(-.165, -.53), (-.15, -.53)], .035, dk, .035 * w)
        elif kind == 'gull':
            tip = s.darker(colour, 2); g = max(1.8, w * .03)
            for P_, T_ in (([(-.10, .03), (-.18, -.14), (-.34, -.26), (-.56, -.27), (-.36, -.15), (-.16, .08)], [(-.44, -.268), (-.57, -.275), (-.43, -.205)]), ([(.0, .03), (.06, -.20), (.24, -.38), (.52, -.46), (.32, -.24), (.16, .08)], [(.40, -.428), (.53, -.465), (.40, -.325)])):
                s.area(C(P_, 4), colour, to=belly, light=lambda X, Y: .35 + (Y - y + .2 * w) / w * 1.6, along=-35, gap=g, length=w * .12, rim=.4); s.area(A(T_), tip)
            s.area(C([(-.27, .055), (-.20, .0), (-.08, -.005), (.12, .03), (.27, .085), (.10, .115), (-.12, .105), (-.22, .09)]), belly, to=colour, light=lambda X, Y: .9 - (Y - y - .02 * w) / (.09 * w), along=8, gap=g, length=w * .1, rim=.4); s.area(A([(-.26, .04), (-.35, .07), (-.255, .078)]), beak)
        else:
            for q in (0, .07): ln([(q, -.55), (q + .02, -.28), (q - .01, 0)], .018, dk, 1)
            s.area(C([(-.10, -.70), (.05, -.80), (.24, -.66), (.42, -.48), (.20, -.52), (0, -.54)]), colour, to=s.lighter(colour), light=lambda X, Y: .5 - (Y - y + .66 * w) / w * 3, along=25, gap=max(1.8, w * .03), rim=.4)
            ln([(-.05, -.70), (-.16, -.86), (-.06, -1.0), (-.13, -1.12)], .075, colour, .05 * w); s.area(A([(-.08, -1.15), (-.16, -1.17), (-.42, -1.09), (-.15, -1.10)]), beak); ln([(-.13, -1.15), (.06, -1.10)], .02, dk)
        return s

    # -------------------------------------------------------------- the press
    def pull(s, off=.22):
        """Prints: every ink a hair off its place, light to dark, grain in the ink, fibre in the paper -> uint8 rgb"""
        h, w, px = s.H, s.W, s.px
        r = np.random.default_rng(s.seed + 77)
        grain = noise(h, w, max(1., .5 * px), s.seed + 5, 2); lay = noise(h // 4 + 1, w // 4 + 1, 9 * px, s.seed + 6, 2)
        lay = cv2.resize(lay, (w, h)); fib = noise(h, w, (max(1., .4 * px), max(1., 2.2 * px)), s.seed + 7, 2)
        out = s.inks['paper'] * (1 + .012 * fib[..., None])
        X, Y = np.meshgrid(np.arange(w, dtype=F), np.arange(h, dtype=F))
        wob = noise(h, w, 6 * px, s.seed + 8) * .10 * px
        solid = np.clip(.965 + .014 * lay - .10 * np.maximum(0, grain - .62), 0, 1)
        names = sorted(s.P, key=lambda k: -s.lum[k])
        for i, k in enumerate(names):
            dx, dy = (0, 0) if i == len(names) - 1 else r.uniform(-off, off, 2) * px
            m = cv2.remap(s.P[k], X + F(dx) + wob, Y + F(dy) - wob, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * solid
            m = m[..., None]
            out = out * (1 - m) + m * s.inks[k]
        return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

    def save(s, path, quality=90):
        im = Image.fromarray(s.pull()); im.save(path, **({'quality': quality} if str(path).endswith('jpg') else {}))
        print(f'{path}  {im.width} x {im.height}  {time.time() - s.t0:.1f} s')
        return im


def sheet(folder, px=1):
    """Everything in this hand on one sheet, by day and by night."""
    os.makedirs(folder, exist_ok=True)
    for night in (False, True):
        s = Sheet(760, 900, px, night=night, seed=4)
        s.sky(0, 230, 'blue', 'pale'); s.cloud(150, 90, 170, seed=2); s.cloud(560, 120, 210, seed=5)
        s.hills(236, 110, 'stone', seed=5, shade='blue', snow='paper'); s.hills(236, 48, 'green', seed=9, shade='night')
        s.woods(20, 330, 236, 62, seed=3); s.house(520, 238, 130, 74, windows=2)
        s.mirror(236, 330, 'blue'); s.water(290, 370, 'blue', over=True); s.bird('duck', 440, 320, 70)
        s.stones([(0, 372), (760, 360), (760, 460), (0, 460)], 20)
        for i, k in enumerate(('plain', 'banded', 'veined', 'speckled', 'split')): s.stone(k, 80 + i * 145, 452, 104, seed=i + 1)
        s.area([(0, 460), (760, 460), (760, 900), (0, 900)], 'paper')
        for i, k in enumerate(('spruce', 'larch', 'pine', 'poplar', 'birch', 'broad', 'bare')): s.tree(k, 55 + i * 107, 610, 135, seed=i + 2)
        for i, k in enumerate(('oval', 'long', 'heart', 'maple')): s.leaf(30 + i * 95, 720, 78, -40, kind=k, seed=i)
        for i, k in enumerate(('song', 'gull', 'heron')): s.bird(k, 460 + i * 105, 715, 70 if k != 'heron' else 62)
        for i, k in enumerate(('boards', 'bricks', 'stones', 'plaster')): s.wall([(20 + i * 95, 740), (105 + i * 95, 740), (105 + i * 95, 815), (20 + i * 95, 815)], ('gold', 'red', 'stone', 'pale')[i], k, 16)
        s.reeds(420, 500, 840, 110); s.grass(510, 600, 840, 40); s.lamp(670, 800, 90, cord=735)
        s.words('Linocut, large and small', ('Bitter', 700), 36, 20, 868, 'night', lit=not night); s.words('Small words stay calm and readable.', ('Bitter', 500), 14, 20, 890, 'night', lit=not night)
        s.save(os.path.join(folder, 'lino-night.png' if night else 'lino.png'))


if __name__ == '__main__':
    sheet(sys.argv[1] if len(sys.argv) > 1 else 'lino-sheet', float(sys.argv[2]) if len(sys.argv) > 2 else 1)
