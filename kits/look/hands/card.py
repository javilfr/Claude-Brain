#!/usr/bin/env python3
"""card.py: cut paper in layers. Every form is a sheet cut with scissors or scalpel; one lamp from the upper left lights the stack and gives each sheet its edge and shadow. Look at Matisse (few large forms), Eiko Ojala (light and calm shadow), Owen Gildersleeve (letters), Sam Pierpoint (towns).

MADE FOR  what is made of sheets, seen from above or straight on: maps, true towns, plans, desks and tables, rooms, houses, leaves, stones, night with lit windows.
SPOILS  fur, faces close by, hair, food with a wet gloss, thick foliage in detail, a photograph taken over whole. A mountain needs few faces and a calm sky.

A SMALL PICTURE
    from card import *
    s = Sheet(390, 300, px=2, seed=3)                       # night=True: the same lines, by moon and lamps
    s.sky(170); s.cloud(290, 80, 120)
    s.hills([[(0, 120), (90, 60), (200, 130), (390, 90)], [(0, 150), (180, 120), (390, 160)]], 0, 390, 180, ('#b9cdd6', '#6f9a8a'))
    s.woods(0, 200, 178, 40)
    s.house(250, 180, 70, 32)
    s.ground([(-9, 176), (200, 179), (399, 177)], '#8fae6a', up=1)
    s.mirror(188, 300, tint=['#2f8f95', '#7cc4b8'])
    s.boat(120, 235, 70, view='side'); s.bird('duck', 300, 250, 34)
    s.words('Still water', ('Fraunces', 700), 40, 20, 60, '#23486a')
    s.words('one evening at the lake', 'Inter', 13, 22, 82, '#23486a')
    s.save('small.png')

POINTS of the screen, y down; what comes later lies on top, so lay far to near. up: thickness of the sheet in points (0 = printed). seed: another tree, stone, cloud; without it the place decides.

FORMS
Sheet(w, h, px, seed, night, ground, light=(-.66,-.75), low=.95)  low: smaller = longer shadows
area(shape, colour, along, up, cut, straight, strips, gap, breaks, jitter, round, roof, holes, lit, drape, lean)  shape: points, a list of outlines, or a mask; colour: hex, or f(x, y); strips+along: planks, tiles, furrows that wide, breaks: their length; round: domed edge; roof: hipped; drape: follows what lies below; lit: shines at night
line(points, width, colour, end, mid, smooth, up, dash, drape, lit)   fold(points, depth, width) a crease
after(photo, x, y, w, sheets, detail, up, papers, straight, flip, turn, foot)  a cut-out (png with clear ground) in few sheets; papers: your own colours, dark to light. Good for one small thing with a clear outline
words(text, font, size, x, y, colour, align, up, back, rim, strip, pad, track, turn, lit)  font 'Inter' or ('Fraunces', 700); from 24 points cut out, below printed flat; strip: paper under it
person(parts)  from people.py   lamp(x, y, reach, colour, power) at night   sunlight(shapes, soft, shade) by day only these lie in the sun: a window on a table
piece(draw, w, h, path)  one thing on clear ground with its shadow   picture() array   save(path)
curve(points, n), ribbon(points, w0, w1, wmid), oval(x, y, a, b), turned(points, x, y, angle, size), mix, lighter

THINGS
sky(y1, colours, edges, swing, stars, keep)   moon(x, y, r, phase)   cloud(x, y, w, h, colours)
hills(where, x0, x1, y, colours, n, lift, faces, light, snow)  where: lines, or world.panorama(lat, lon, az0, az1): the true ridges
woods(x0, x1, y, h, kinds, n)   tree(kind, x, y, h, colours)  spruce larch pine round birch poplar palm bare bush, top = from above
water(y0, y1, colours, n)   mirror(y, y1, tint, strength, n, broken)  gives back what stands above; lay boats after it   glints(y0, y1, colour, n, long, mask)
ground(points, colour)   stones(line, y1, small, large, colours, keep)   stone(x, y, w, colour, kind, h, turn)  plain vein bands spots
grass(x0, x1, y, h)   reeds(x0, x1, y, h, n)   leaf(kind, x, y, l, angle, colour, bend)  simple lance heart round oak maple fern frond
wall(shape, colour, kind, size)  brick stone boards planks tiles   house(x, y, w, h, wall, roof, kind='side'|'gable', windows=(3, 1), door, lit)
boat(x, y, l, angle, hull, kind, view)  top: open cabin sail; side   bird(kind, x, y, w, flip)  duck swan gull swallow perched   church(x, y, l, angle) from above
p = town_map(lat, lon, metres, w, h, turn); s.town(p, colours..., trees, wide)  any true town. p['places'], p['names'], p['at'](lat, lon); route(p, a, b, ...) the way on its streets

MEASURES
Small words 12 to 15 points on one plain sheet. Lines from 1 point; under .7 they vanish. up .5 to 1.5 for tones, 2 to 5 for things, 9 for a cup. 3 to 5 tones to a thing, 6 to 8 colours to a picture. A town: 500 to 900 metres across a phone, else roofs turn to crumbs. A phone picture at px=2 takes 3 to 11 seconds and 1 to 1.5 MB as png, 100 to 200 KB as jpg.

WHAT LOOKS WRONG, AND WHY
Blobs like traced shapes: too many sheets, too little straightness; faces=3, straight=True, a larger cut.
Restless shadows: too many high steps; keep tones under 1 point, only things stand up.
Night too even: no lamp. One warm pool at the person, one at the house, the rest left alone.
Stars or streets behind words: give sky keep=[box], leave the sea or a wall free for them.
A thing made by after looks shattered: metal and glass; draw them with area, oval and ribbon.
Many alike in a row: change kinds, h and seed.
A map shows (c) OpenStreetMap in small letters: its licence asks for it. Where the map lacks houses, choose another town.
"""
import os, sys, time, math, json, gzip, struct, subprocess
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
from world import rgb, mix, lighter, curve, ribbon, spaced, noise, even, to_lab, from_lab
cv2.setNumThreads(1)
F = np.float32


# ------------------------------------------------------------------ the lamp
@njit(cache=True, fastmath=True)
def _march(H, lx, ly, slope, far, unit):
    """What stands between each point and the lamp: 0..1. Sharp close to the thing, softer further off; low steps throw little."""
    h, w = H.shape
    top = H.max()
    out = np.zeros((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            a = H[y, x]
            best = 0.
            i = 1.
            while i < far:
                if a + i * slope > top:
                    break
                v, u = int(y + ly * i + .5), int(x + lx * i + .5)
                if u < 0 or v < 0 or u >= w or v >= h:
                    break
                d = H[v, u] - a
                if d > i * slope:
                    k = (d - i * slope) / (i * .30 + .9 * unit)
                    k = 1. if k > 1 else k
                    g = d / (7. * unit)
                    g = 1. if g > 1 else g
                    k *= .16 + .84 * g * g * (3 - 2 * g)
                    if k > best:
                        best = k
                i = i + 1 if i < 24 else i * 1.05
            out[y, x] = best
    return out


@njit(cache=True, fastmath=True)
def _roll(img, guide, ss, sr, r):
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
    """Everything smaller than `size` pixels melts into its surroundings, what remains keeps its edges."""
    g = cv2.GaussianBlur(lab, (0, 0), size * .6)
    for _ in range(4):
        g = _roll(lab, g, .5 / size ** 2, .5 / alike ** 2, max(2, int(size * 1.6)))
    return g


# ------------------------------------------------------------------ scissors and scalpel
def scissors(points, slack, corner=48, straight=False):
    """An outline as a hand cuts it: a few long runs, the true corners sharp, the rest in one clean sweep. slack = how far it may leave the line."""
    p = np.asarray(points, F)
    if len(p) < 4:
        return p
    v = cv2.approxPolyDP(p[:, None], float(slack), True)[:, 0]
    if straight or len(v) < 4:
        return v
    a, b = v - np.roll(v, 1, 0), np.roll(v, -1, 0) - v
    turn = np.abs((np.degrees(np.arctan2(b[:, 1], b[:, 0]) - np.arctan2(a[:, 1], a[:, 0])) + 180) % 360 - 180)
    c = np.nonzero(turn > corner)[0]
    n = max(3, int(5 - slack / 6))
    if not len(c):
        return curve(v, n, closed=True)
    v = np.roll(v, -c[0], 0)
    c = np.r_[c - c[0], len(v)]
    v = np.vstack([v, v[:1]])
    return np.concatenate([curve(v[i:j + 1], n)[:-1] if j - i > 1 else v[i:j] for i, j in zip(c[:-1], c[1:])]).astype(F)


def rings(mask, soft):
    """Outlines and holes of a mask, finer than a pixel."""
    m = np.pad(np.asarray(mask, F), 3)
    if soft > 0:
        m = cv2.GaussianBlur(m, (0, 0), soft)
    k = 2 if m.size < 3e6 else 1
    b = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR) if k > 1 else m
    cs, _ = cv2.findContours((b > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [(c[:, 0].astype(F) + .5) / k - 3.5 + .5 for c in cs if len(c) > 5]


def tidy(lab, n, least):
    """Pieces smaller than `least` pixels go to the neighbour they touch most."""
    for _ in range(3):
        keep = np.zeros(lab.shape, bool)
        for k in range(n):
            c, l, st, _ = cv2.connectedComponentsWithStats((lab == k).astype(np.uint8), connectivity=4)
            ok = st[:, 4] >= least; ok[0] = False
            keep |= ok[l]
        if keep.all() or not keep.any():
            break
        _, ix = cv2.distanceTransformWithLabels((~keep).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(keep)
        table = np.zeros(ix.max() + 1, lab.dtype)
        table[ix[ys, xs]] = lab[ys, xs]
        lab = np.where(keep, lab, table[ix])
    return lab


class Sheet:
    def __init__(s, w, h, px=3, seed=1, night=False, ground='#efe6d6', light=(-.66, -.75), low=.95):
        """light: where the lamp stands (x, y); low: how steeply its light falls (.6 long evening shadows, 1.4 noon)."""
        s.w, s.h, s.px, s.seed, s.night, s.low = w, h, px, seed, night, low
        n = math.hypot(*light)
        s.lamp_at = (light[0] / n, light[1] / n)
        s.H_, s.W_ = int(round(h * px)), int(round(w * px))
        s.C = np.ones((s.H_, s.W_, 3), F) * rgb(ground)
        s.H = np.zeros((s.H_, s.W_), F)
        s.T = np.ones((s.H_, s.W_), F)              # how a sheet that leans catches the light
        s.L = np.zeros((s.H_, s.W_), F)             # what shines by itself at night
        s.A = None                                  # what is covered, for piece()
        s.lamps, s.n, s.t0 = [], 0, time.time()
        s.r = np.random.default_rng(seed)

    # -------------------------------------------------------------- laying
    def _outlines(s, shape, holes=None):
        """Any shape -> rings in points."""
        if isinstance(shape, tuple) and len(shape) >= 3 and np.ndim(shape[0]) == 2 and np.shape(shape[0])[1] != 2:     # (mask, x, y[, points per pixel])
            k = shape[3] if len(shape) > 3 else 1 / s.px
            q = [r * k + F([shape[1], shape[2]]) for r in rings(shape[0], .6)]
        elif isinstance(shape, np.ndarray) and shape.ndim == 2 and shape.shape[1] != 2:
            q = [r / s.px for r in rings(shape, .6)]
        elif np.ndim(shape[0]) == 1:
            q = [np.asarray(shape, F)]
        else:
            q = [np.asarray(r, F) for r in shape]
        if holes is not None:
            q += [np.asarray(r, F) for r in ([holes] if np.ndim(holes[0]) == 1 else holes)]
        return [r for r in q if len(r) > 2]

    def _mask(s, R):
        """Rings in points -> soft mask in pixels with its corner."""
        A = np.concatenate(R) * s.px
        x0, y0 = max(0, int(math.floor(A[:, 0].min())) - 1), max(0, int(math.floor(A[:, 1].min())) - 1)
        x1, y1 = min(s.W_, int(math.ceil(A[:, 0].max())) + 2), min(s.H_, int(math.ceil(A[:, 1].max())) + 2)
        if x1 <= x0 or y1 <= y0:
            return None, 0, 0
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [np.round((np.clip(r * s.px, -20000, 20000) - (x0, y0) - .5) * 16).astype(np.int32) for r in R], 255, cv2.LINE_AA, 4)
        return m.astype(F) / 255, x0, y0

    def _lay(s, m, x0, y0, col, up, z=None, drape=False, tilt=1., lit=False, relief=None):
        """One sheet of mask m. up in points above what lies there; relief: height map in pixels on top of it."""
        h, w = m.shape
        a, b = slice(y0, y0 + h), slice(x0, x0 + w)
        on = m > .5
        if not on.any():
            return
        s.n += 1
        M = m[..., None]
        s.C[a, b] = s.C[a, b] * (1 - M) + col * M
        s.T[a, b] = s.T[a, b] * (1 - m) + tilt * m if up or np.ndim(tilt) or tilt != 1 else s.T[a, b]
        s.L[a, b] = s.L[a, b] * (1 - m) + float(lit) * m
        if s.A is not None:
            s.A[a, b] = np.maximum(s.A[a, b], m)
        if not up and z is None and relief is None:
            return                                  # printed: no thickness
        H = s.H[a, b]
        if z is not None:
            q = z * s.px
        elif drape:
            q = H + up * s.px
        else:
            v = H[on]
            q = float(np.quantile(v[::max(1, v.size // 4000)], .9)) + up * s.px
        if relief is not None:
            q = q + relief
        s.H[a, b] = H * (1 - m) + q * m

    def area(s, shape, colour, along=None, up=1.2, z=None, cut=0, straight=False, strips=0, gap=.5, breaks=0, jitter=.03, round=0, roof=0, holes=None, lit=False, drape=False, lean=0):
        """Any area as paper. See the head for the arguments."""
        R = s._outlines(shape, holes)
        if not R:
            return
        if cut:
            R = [scissors(r * s.px, cut * s.px, straight=straight) / s.px for r in R]
        m, x0, y0 = s._mask(R)
        if m is None:
            return
        h, w = m.shape
        if callable(colour):
            y, x = np.mgrid[y0:y0 + h, x0:x0 + w].astype(F) / s.px
            c = np.asarray(colour(x, y), F)
            c = np.broadcast_to(c, (h, w, 3))
        elif isinstance(colour, np.ndarray) and colour.ndim == 3:
            c = cv2.resize(rgb(colour), (w, h), interpolation=cv2.INTER_AREA)
        else:
            c = rgb(colour) * (1 + .012 * math.sin(s.n * 2.399 + 1))
        tilt, relief = 1., None
        if lean and along is not None:              # the sheet leans: its lower edge lies in direction `along`
            t = math.radians(along)
            tilt = 1 - lean * (math.cos(t) * s.lamp_at[0] + math.sin(t) * s.lamp_at[1]) * -1
        if roof or round:
            d = cv2.distanceTransform(np.pad(m > .5, 1).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)[1:-1, 1:-1]
            if roof:
                top = roof * s.px
                e = np.minimum(cv2.GaussianBlur(d, (0, 0), .35 * s.px), top)
                relief = e * .8
            else:
                k = max(1e-3, min(round * s.px, float(d.max())))
                q = np.clip(d / k, 0, 1)
                e = np.sqrt(1 - (1 - q) ** 2) * k * .55
                e = cv2.GaussianBlur(e, (0, 0), max(.6, k * .12)); relief = e
            gx, gy = cv2.Sobel(e, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(e, cv2.CV_32F, 0, 1, scale=1 / 8)
            tilt = 1 - (.30 if roof else .42) * np.clip(gx * s.lamp_at[0] + gy * s.lamp_at[1], -1, 1) * -1
        if not strips:
            s._lay(m, x0, y0, c, up, z, drape, tilt, lit, relief)
            return
        # laid in strips: planks, tiles, furrows, courses, blinds
        s._lay(m, x0, y0, lighter(c, -.38) if np.ndim(c) == 1 else c * .66, up * .4, z, drape, 1., lit)
        base = s.H[y0:y0 + h, x0:x0 + w].copy()
        t = math.radians(along or 0)
        P = np.concatenate(R); u, v = P @ F([math.cos(t), math.sin(t)]), P @ F([-math.sin(t), math.cos(t)])
        r = np.random.default_rng(s.n + s.seed * 977)
        ax, ay = F([math.cos(t), math.sin(t)]), F([-math.sin(t), math.cos(t)])
        k = v.min() - r.uniform(0, .5) * strips
        while k < v.max():
            wd = strips * r.uniform(.9, 1.1)
            ends = [u.min() - 1]
            if breaks:
                ends[0] -= r.uniform(0, 1) * breaks
                while ends[-1] < u.max():
                    ends.append(ends[-1] + breaks * r.uniform(.55, 1.45))
            else:
                ends.append(u.max() + 1)
            for a, b in zip(ends[:-1], ends[1:]):
                q = [ax * U + ay * V for U, V in ((a + gap / 2, k + gap / 2), (b - gap / 2, k + gap / 2), (b - gap / 2, k + wd - gap / 2), (a + gap / 2, k + wd - gap / 2))]
                n, nx, ny = s._mask([np.stack(q)])
                if n is None:
                    continue
                i0, j0 = max(nx, x0), max(ny, y0); i1, j1 = min(nx + n.shape[1], x0 + w), min(ny + n.shape[0], y0 + h)
                if i1 <= i0 or j1 <= j0:
                    continue
                n = n[j0 - ny:j1 - ny, i0 - nx:i1 - nx] * m[j0 - y0:j1 - y0, i0 - x0:i1 - x0]
                cc = c[j0 - y0:j1 - y0, i0 - x0:i1 - x0] if np.ndim(c) == 3 else c
                s._lay(n, i0, j0, cc * (1 + r.normal() * jitter), 0, None, False, 1., lit)
                H = s.H[j0:j1, i0:i1]; s.H[j0:j1, i0:i1] = H + n * min(up, 1.) * .6 * s.px
            k += wd

    def line(s, points, width, colour, end=None, mid=None, smooth=True, up=.5, dash=None, drape=True, lit=False):
        """A narrow strip of paper; end, mid: its width there; dash (long, gap); up=0 prints it."""
        p = np.asarray(points, F)
        p = curve(p, 8) if smooth and len(p) > 2 else p
        if not dash:
            return s.area(ribbon(p, width, end, mid), colour, up=up, drape=drape, lit=lit)
        p = spaced(p, 1.)
        i = 0
        while i + 1 < len(p):
            s.area(ribbon(p[i:i + int(dash[0]) + 1], width), colour, up=up, drape=drape, lit=lit) if len(p[i:i + int(dash[0]) + 1]) > 1 else None
            i += int(sum(dash))

    def fold(s, points, depth=.5, width=5):
        """A crease: the sheet falls to a line and rises again. Give the line in points."""
        p = np.asarray(points, F) * s.px
        w = max(2, width * s.px); n = p[-1] - p[0]; n = F([-n[1], n[0]]) / (np.hypot(*n) + 1e-6)
        x0, y0 = np.maximum(0, (p.min(0) - w - 2).astype(int)); x1, y1 = (p.max(0) + w + 3).astype(int); x1, y1 = min(x1, s.W_), min(y1, s.H_)
        y, x = np.mgrid[y0:y1, x0:x1].astype(F)
        e = p[-1] - p[0]; L = np.hypot(*e); u = ((x - p[0, 0]) * e[0] + (y - p[0, 1]) * e[1]) / L
        d = (x - p[0, 0]) * n[0] + (y - p[0, 1]) * n[1]
        k = np.exp(-np.abs(d) / (w * .33)) * np.sign(d) * ((u > 0) & (u < L)) * (np.abs(d) < w)
        s.T[y0:y1, x0:x1] *= 1 + depth * .22 * k * -(n[0] * s.lamp_at[0] + n[1] * s.lamp_at[1])

    # -------------------------------------------------------------- whole pictures of tones as sheets
    def _stack(s, lab, cols, x, y, k, up, cut, least, straight=False, order=None, lit=False, z=None, soft=1.):
        """Labels (-1 = nothing) -> sheets one on the other, largest first. k: points per pixel of lab."""
        n = len(cols)
        lab = np.where(lab < 0, n, lab)
        size = [(lab == i).sum() for i in range(n)]
        order = list(np.argsort(size)[::-1]) if order is None else order
        rank = np.full(n + 1, -1); rank[order] = np.arange(len(order))
        K = rank[lab]
        for j, i in enumerate(order):
            if not size[i]:
                continue
            m = K >= j
            c, l = cv2.connectedComponents(m.astype(np.uint8), connectivity=4)
            has = np.unique(l[K == j]); m = np.isin(l, has[has > 0])
            R = [scissors(r, cut / k, straight=straight) * k + F([x, y]) for r in rings(m, soft) if cv2.contourArea(r[:, None]) >= least / k ** 2]
            if R:
                s.area(R, cols[i], up=0 if j == 0 and not up else up, z=None if z is None else z + j * up, lit=lit, drape=False)

    def after(s, photo, x, y, w, sheets=5, detail=.5, up=.8, first=1.6, cut=None, least=None, straight=False, papers=None, bright=1., flip=False, turn=0, foot=False, shade=1.0, lit=False):
        """A cut-out thing (path or (h, w, 4) array) in few sheets, its left upper corner at x, y (foot=True: the middle of its foot), w points wide."""
        a = world.cutout(photo) if isinstance(photo, str) else np.asarray(photo, F)
        a = a / 255 if a.max() > 2 else a
        a = np.dstack([a, np.ones(a.shape[:2], F)]) if a.shape[2] == 3 else a
        a = a[:, ::-1] if flip else a
        if turn:
            H, W = a.shape[:2]; M = cv2.getRotationMatrix2D((W / 2, H / 2), -turn, 1); c, t = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(H * t + W * c), int(H * c + W * t); M[:, 2] += (nw / 2 - W / 2, nh / 2 - H / 2)
            b = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); b = cv2.warpAffine(b, M, (nw, nh), flags=cv2.INTER_AREA); b[..., :3] /= np.maximum(b[..., 3:], 1e-3); a = np.clip(b, 0, 1)
            g = a[..., 3] > .3; r_, c_ = np.nonzero(g.any(1))[0], np.nonzero(g.any(0))[0]; a = a[r_[0]:r_[-1] + 1, c_[0]:c_[-1] + 1]
        h = w * a.shape[0] / a.shape[1]
        if foot:
            x, y = x - w / 2, y - h
        q = min(520, max(a.shape[:2]), max(w, h) * 3) / max(a.shape[:2])           # worked out at one size, so that a quick try shows the same sheets
        a = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
        k = w / a.shape[1]
        on = a[..., 3] > .5
        cut = max(.5, .011 * math.sqrt(w * h) * (1.5 - detail)) if cut is None else cut
        least = w * h * .0016 * (1.8 - 1.6 * detail) if least is None else least
        c = np.where(on[..., None], a[..., :3], 0)                                  # colours run on over the rim, so that no ground mixes in
        _, ix = cv2.distanceTransformWithLabels((~cv2.erode(on.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(cv2.erode(on.astype(np.uint8), np.ones((3, 3), np.uint8)))
        tab = np.zeros((ix.max() + 1, 3), F); tab[ix[ys, xs]] = a[ys, xs, :3]; c = tab[ix]
        lab = to_lab(c)
        g = gather(lab, max(1.6, (3.6 - 2.6 * detail) * max(a.shape[:2]) / 300), .075)
        v = g[on]; W3 = F([1., 1.7, 1.7])
        if papers is None:
            r = np.random.default_rng(3); p = v[r.permutation(len(v))[:6000]] * W3
            cv2.setRNGSeed(7)
            _, _, cen = cv2.kmeans(p.astype(F), min(sheets, len(p)), None, (3, 60, 1e-4), 5, cv2.KMEANS_PP_CENTERS)
            L = ((g[:, :, None] * W3 - cen) ** 2).sum(3).argmin(2)
        else:
            P = np.stack([to_lab(rgb(p)) for p in papers]); L = (((g[:, :, None] - P) * W3) ** 2).sum(3).argmin(2)
        n = len(papers) if papers is not None else len(cen)
        L = tidy(L.astype(np.int32), n, least / k ** 2)
        hot = np.stack([cv2.GaussianBlur((L == i).astype(F), (0, 0), max(.8, cut / k * .5)) for i in range(n)]); L = tidy(hot.argmax(0).astype(np.int32), n, least / k ** 2)
        cols = []
        for i in range(n):
            q = lab[on & (L == i)]
            if papers is not None:
                cols.append(rgb(papers[i])); continue
            q = np.median(q, 0) if len(q) else F([.5, 0, 0])
            q = q * F([1, 1.03, 1.03]); q[0] = np.clip(q[0] * bright, .16, .97); cols.append(from_lab(q) * shade)
        big = int(np.argmax([((L == i) & on).sum() for i in range(n)]))
        R = [scissors(r, cut / k * .7, straight=straight) * k + F([x, y]) for r in rings(on, .8) if cv2.contourArea(r[:, None]) >= least * .5 / k ** 2]
        if not R:
            return h
        s.area(R, cols[big], up=first, lit=lit)
        m1, ax, ay = s._mask(R)                     # neighbours run a little beyond the rim; the outline of the thing cuts them off
        e = int(8 * s.px); mx, my = max(0, ax - e), max(0, ay - e); m0 = np.zeros((min(s.H_, ay + m1.shape[0] + e) - my, min(s.W_, ax + m1.shape[1] + e) - mx), F)
        m0[ay - my:ay - my + m1.shape[0], ax - mx:ax - mx + m1.shape[1]] = m1
        rest = np.where(cv2.dilate(on.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(2, int(3 / k))) > 0, L, -1); rest[rest == big] = -1
        old = {n_: getattr(s, n_)[my:my + m0.shape[0], mx:mx + m0.shape[1]].copy() for n_ in 'CHTL'}
        s._stack(rest, cols, x, y, k, up, cut, least, straight, soft=.8, lit=lit, order=[i for i in np.argsort([-(L == i).sum() for i in range(n)]) if i != big])
        for n_, q in old.items():                   # what lies outside the thing comes back
            f = getattr(s, n_)[my:my + m0.shape[0], mx:mx + m0.shape[1]]; m = m0 if f.ndim == 2 else m0[..., None]
            f[...] = f * m + q * (1 - m)
        return h

    # -------------------------------------------------------------- letters
    def words(s, text, font, size, x, y, colour='#22384a', align='left', up=None, back=None, rim=2.5, strip=None, pad=None, track=0., turn=0, lit=False):
        """Large letters (24 points and more) are cut out and stand on the sheet; small ones are printed flat. y: the line they stand on. Gives their width.
        back: a wider sheet under large letters, rim points wide; strip: a strip of paper under the words."""
        font = font if os.path.exists(str(font)) else world.font(*(font if isinstance(font, tuple) else (font, 600)))
        up = (0 if size < 24 else min(4, size * .035)) if up is None else up
        q = 4 if size < 40 else 2
        f = ImageFont.truetype(font, max(1, int(round(size * s.px * q))))
        X, pos = 0., []
        for ch, nx in zip(text, text[1:] + ' '):
            pos.append(X); X += (f.getlength(ch + nx) - f.getlength(nx)) + track * size * s.px * q
        W = X / s.px / q
        e = int(size * s.px * q * .5)
        im = Image.new('L', (int(X) + 2 * e, int(size * s.px * q * 1.7) + e))
        d = ImageDraw.Draw(im); by = int(size * s.px * q * 1.15) + e // 2
        for ch, p in zip(text, pos):
            d.text((e + p, by), ch, font=f, fill=255, anchor='ls')
        m = cv2.resize(np.asarray(im).astype(F) / 255, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA)
        x = x - W * dict(left=0, middle=.5, center=.5, right=1)[align]
        if strip is not None:
            px, py = pad or (size * .7, size * .55)
            box = F([(x - px, y - size * .72 - py), (x + W + px, y - size * .74 - py), (x + W + px, y + size * .22 + py), (x - px, y + size * .23 + py)])
            s.area(box, strip, up=1.6)
        ex, ey = e / q, by / q
        if turn:
            t = math.radians(turn); c, si = math.cos(t), math.sin(t); D = 2 * int(math.hypot(*m.shape)) + 4
            M = F([[c, -si, D / 2 - c * ex + si * ey], [si, c, D / 2 - si * ex - c * ey]]); m = cv2.warpAffine(m, M, (D, D), flags=cv2.INTER_LINEAR); ex = ey = D / 2
        fx, fy = x * s.px - ex, y * s.px - ey
        x0, y0 = int(math.floor(fx)), int(math.floor(fy))
        m = cv2.warpAffine(m, F([[1, 0, fx - x0], [0, 1, fy - y0]]), (m.shape[1] + 1, m.shape[0] + 1))
        if back is not None and up:
            r = rim * s.px; b = cv2.dilate((m > .4).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * r) | 1,) * 2))
            R = [scissors(c_, max(.3, .006 * size * s.px), corner=70) for c_ in rings(b, r * .7) if cv2.contourArea(c_[:, None], True) > 0 or cv2.contourArea(c_[:, None]) > (size * s.px * .16) ** 2]
            s.area([(r_ + F([x0, y0])) / s.px for r_ in R], back, up=up)
        if s.night and back is None and strip is None and to_lab(rgb(colour))[0] < .62:   # dark ink is lost at night
            colour, lit = '#f6ecd4', .8
        if s.night and strip is None and to_lab(rgb(colour))[0] > .75:
            lit = lit or .8
        a0, b0 = max(0, y0), max(0, x0); m = m[a0 - y0:s.H_ - y0, b0 - x0:s.W_ - x0]
        if m.size:
            if up and size >= 24:                   # the scalpel follows the printed letter exactly
                s._lay(m, b0, a0, rgb(colour), up, lit=lit)
            else:
                s._lay(m, b0, a0, rgb(colour), up, drape=True, lit=lit)
        return W

    def _figure(s, p, r, up, lit):
        """One part with its relief: its sheet, and on it thin ones cut to the light and the shade, each with its own small edge."""
        o = np.asarray(p['outline'], F); m, x0, y0 = s._mask([o]); n = p.get('name', '')
        if m is None: return
        h, w = m.shape; k = s.px; X, Y = np.meshgrid((np.arange(w) + x0 + .5) / k, (np.arange(h) + y0 + .5) / k); T, C, _ = r.at(p['outline'], X, Y, p['colour'], way=False); flesh = n in ('face', 'hand', 'neck', 'ear', 'arm', 'finger', 'thumb', 'leg'); size = float(np.sqrt(max(1, cv2.contourArea(o))))
        s._lay(m, x0, y0, C, up, lit=lit); T = cv2.GaussianBlur(T, (0, 0), max(.5, min(.5, size * .02) * k))
        for at, v in ((-.22, -.17), (-.48, -.34), (-.80, -.52), (.26, .17), (.56, .40)) if size > 11 else ((-.46, -.32), (.42, .28)):
            q = np.clip((T - at) * (1 if v > 0 else -1) * 9 * min(1.5, k) + .5, 0, 1) * m; big = (q > .5).astype(np.uint8); c, l, st, _ = cv2.connectedComponentsWithStats(big, connectivity=4)
            ok = st[:, 4] > max(2., 1.1 * k * k); ok[0] = False
            if not ok.any(): continue
            keep = ok[l]; q = q * cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8))
            if flesh: v *= .72
            a, b, wd, ht = (int(i) for i in (st[1:, 0].min(), st[1:, 1].min(), (st[1:, 0] + st[1:, 2]).max(), (st[1:, 1] + st[1:, 3]).max())); a, b = max(0, a - 2), max(0, b - 2); cut = (slice(b, ht + 2), slice(a, wd + 2)); z = C[cut]; z = z * (1 + v * F([1.28, 1.34, 1.16])) if v < 0 else z + (F([1, .97, .90]) - z) * v; s._lay(q[cut], x0 + a, y0 + b, z, .16 if size < 40 else .26, drape=True, lit=lit)
        for l, t, wd, col in r.seams(p['outline']): c = rgb(p['colour'] if col is None else col); s.line(l, max(.36, wd * .6), lighter(c, t * .7), end=max(.3, wd * .4), up=0, lit=lit)
        for x, y, d, col in r.dots(p['outline']): s.area(oval(x, y, max(.8, d), max(.8, d)), col, up=.4, drape=True, lit=lit)

    def person(s, parts, up=.9, lit=False):
        """A figure from people.py: each part a sheet, light and shade in thin ones on it, seams and fingers as fine creases."""
        H = float(np.ptp(np.concatenate([np.asarray(q['outline'], F) for q in parts])[:, 1])) if parts else 0
        for p in parts:                             # the dark place under what touches the ground
            r = p.get('relief'); t = r.touch(p['outline']) if r is not None and r.fits(p['outline']) else None
            if t is not None:
                m, x0, y0 = s._mask([np.asarray(t, F)])
                if m is not None:
                    g = int(3.6 * s.px); u, v = min(g, x0), min(g, y0); m = cv2.copyMakeBorder(m, v, min(g, s.H_ - y0 - m.shape[0]), u, min(g, s.W_ - x0 - m.shape[1]), cv2.BORDER_CONSTANT); x0, y0 = x0 - u, y0 - v
                    q = (slice(y0, y0 + m.shape[0]), slice(x0, x0 + m.shape[1])); s.C[q] *= 1 - cv2.GaussianBlur(m, (0, 0), 1.2 * s.px)[..., None] * F([.50, .46, .38])
        for i, p in enumerate(parts):
            r = p.get('relief')
            if r is not None and (r.skip or r.fits(p['outline'])):
                if not r.skip: s._figure(p, r, up, lit)
                continue
            o = np.asarray(p['outline'], F); c = rgb(p['colour'])
            s.area(o, c, up=up, lit=lit)
            if p.get('shade') is not None and len(p['shade']) > 2:
                m, x0, y0 = s._mask([o]); n, a, b = s._mask([np.asarray(p['shade'], F)])
                if m is not None and n is not None:
                    i0, j0, i1, j1 = max(x0, a), max(y0, b), min(x0 + m.shape[1], a + n.shape[1]), min(y0 + m.shape[0], b + n.shape[0])
                    if i1 > i0 and j1 > j0:
                        s._lay(m[j0 - y0:j1 - y0, i0 - x0:i1 - x0] * n[j0 - b:j1 - b, i0 - a:i1 - a], i0, j0, lighter(c, -.20), .25, drape=True, lit=lit)
            for l in p.get('lines') or []:
                if len(l) > 1:
                    s.line(l, max(.45, H * .0035), lighter(c, -.42 if to_lab(c)[0] > .35 else .25), end=.3, up=0)

    # -------------------------------------------------------------- light
    def lamp(s, x, y, reach, colour='#ffc26a', power=1.):
        """At night: a pool of light with its middle at x, y. By day nothing."""
        if s.night:
            s.lamps.append((x, y, reach, rgb(colour), power))

    def sunlight(s, shapes, soft=5, shade=.42):
        """By day: only these shapes lie in the sun (a window's panes on a table), the rest in the shade of the room."""
        m = np.zeros((s.H_, s.W_), F)
        for q in shapes:
            a, x0, y0 = s._mask([np.asarray(q, F)])
            if a is not None: m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = np.maximum(m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]], a)
        s.beam = (cv2.GaussianBlur(m, (0, 0), soft * s.px), shade)

    def _render(s):
        H, px = s.H, s.px; h, w = H.shape; lx, ly = s.lamp_at
        sh = _march(H, lx, ly, s.low, min(120 * px, max(h, w)), px)
        sh = cv2.GaussianBlur(sh, (0, 0), max(.45, .3 * px))
        q = max(1, int(px * 2)); small = cv2.resize(H, (max(2, w // q), max(2, h // q)), interpolation=cv2.INTER_AREA) / px; occ = 0
        for r, a in ((3, .10), (12, .12), (40, .12)):                             # corners see less of the room
            occ = occ + a * np.clip((cv2.GaussianBlur(small, (0, 0), max(.5, r * px / q)) - small) / (r * .8 + 3), 0, 1)
        occ = cv2.resize(np.asarray(occ, F), (w, h), interpolation=cv2.INTER_LINEAR)
        d = max(1, px * .55)
        G = cv2.warpAffine(H, F([[1, 0, lx * d], [0, 1, ly * d]]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        up = np.clip((H - G) / (1.3 * px), 0, 1) * np.clip((H - G) / (.25 * px) - .3, 0, 1)      # the cut edge towards the lamp
        r = s.seed * 31
        fib = noise(h, w, (.7 * px, 1.5 * px), r) * .0075 + noise(h, w, (1.6 * px, .8 * px), r + 1) * .0060 + noise(h, w, 5 * px, r + 2) * .005 + noise(h, w, 110 * px, r + 3) * .008
        yy, xx = np.mgrid[:h:8, :w:8].astype(F)
        fall = 1.05 - .11 * np.hypot(xx / w - .5 - lx * .45, (yy / h - .5 - ly * .5) * min(1.6, h / w * .8))
        fall = cv2.resize(fall, (w, h))
        D = np.clip(sh * .56 + occ, 0, .78); T = (s.T * (fall + fib))
        s._shade = np.clip(sh * .56 + occ, 0, .7)
        out = np.empty_like(s.C)
        if not s.night:
            for c, (t, k) in enumerate(((1.04, 1.015), (.95, 1.), (.82, .97))):
                v = s.C[..., c] * T * k * (1 - D * t)
                out[..., c] = v + (np.minimum(1, s.C[..., c] * 1.25 + .16) - v) * up * .42 * (1 - .8 * sh)
            if getattr(s, 'beam', None):
                b, k = s.beam; b = b[..., None]; out = s.C * T[..., None] * (1 - np.clip(occ, 0, .5) - .25 * sh)[..., None] * (1 - k * F([1.05, .92, .70])) * (1 - b) + out * F([1.05, 1.015, .95]) * b
            return np.clip(out, 0, 1)
        warm = np.zeros((h // 4 + 1, w // 4 + 1, 3), F); yy, xx = np.mgrid[:warm.shape[0], :warm.shape[1]].astype(F) * 4 / px
        for x, y, reach, col, power in s.lamps:
            warm += (power * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (.42 * reach) ** 2 / 2))[..., None] * col
        warm = cv2.resize(warm, (w, h), interpolation=cv2.INTER_LINEAR)
        g = s.C @ F([.3, .55, .15])
        for c, k in enumerate((.27, .37, .56)):                                   # the moon: less colour, bluer, darks open enough to read
            C = s.C[..., c] * .62 + g * .38
            v = (C * .92 + .075) * k * T * (1 - D * .80)
            v += (np.minimum(1, C + .3) * k * 1.35 - v) * up * .40 * (1 - sh)
            v = v + s.C[..., c] * warm[..., c] * (1 - .45 * D) * T
            out[..., c] = v * (1 - s.L) + np.clip(s.C[..., c] * (1.02 + fib) * T, 0, 1) * s.L
        halo = cv2.GaussianBlur(cv2.resize(s.L[..., None] * s.C, (w // 4 + 1, h // 4 + 1), interpolation=cv2.INTER_AREA), (0, 0), max(1, 7 * px / 4)) * .5
        return np.clip(out + cv2.resize(halo, (w, h)) * F([1, .72, .40]) * (1 - s.L[..., None]), 0, 1)

    def picture(s):
        """The picture as an array (h, w, 3), 0..1."""
        return s._render()

    def save(s, path, quality=92):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        im = Image.fromarray((s._render() * 255 + .5).astype(np.uint8))
        im.save(path, quality=quality) if str(path).lower().endswith(('jpg', 'jpeg', 'webp')) else im.save(path)
        print(f'{path}  {im.width} x {im.height}, {s.n} sheets, {time.time() - s.t0:.1f} s, {os.path.getsize(path) // 1024} KB')
        return path

    def piece(s, draw, w, h, path=None):
        """draw(t) on an empty sheet t -> (h, w, 4) uint8 with a clear ground and its own shadow; path: saved as .png or .webp."""
        t = s.__class__(w, h, s.px, s.seed, s.night, '#000000', s.lamp_at, s.low)
        t.A = np.zeros((t.H_, t.W_), F)
        draw(t)
        p = t._render(); a = t.A; d = t._shade * .8 * (1 - a); A = a + d
        c = (p * a[..., None] + F([.05, .09, .16]) * d[..., None]) / np.maximum(A, 1e-3)[..., None]
        out = (np.dstack([c, A]).clip(0, 1) * 255 + .5).astype(np.uint8)
        if path:
            Image.fromarray(out).save(path)
        return out

    # ============================================================== things
    def _r(s, seed, *a):
        return np.random.default_rng([s.seed, 0 if seed is None else int(seed)] + [abs(int(v * 7)) for v in a])

    def sky(s, y1, colours=('#7db3cb', '#9ac7d6', '#bfdadb', '#efe4d2'), edges=None, swing=9, up=2.2, stars=0, seed=1, keep=()):
        """Large calm sheets from the zenith down to y1, each ending in one long line; the last colour lies lowest. stars: how many holes with light behind them (night); keep: boxes (x0, y0, x1, y1) without stars, for words."""
        r = s._r(seed); n = len(colours)
        edges = edges or [y1 * ((i + 1) / n) ** .9 for i in range(n - 1)]
        s.area([(-9, -9), (s.w + 9, -9), (s.w + 9, y1), (-9, y1)], colours[-1], up=0)
        for i in range(n - 2, -1, -1):
            x = np.linspace(-20, s.w + 20, max(4, int(s.w / 130) + 2)); q = curve(np.stack([x, edges[i] + r.normal(size=len(x)) * swing], 1), 12)
            s.area(np.vstack([[(-20, -20), (s.w + 20, -20)], q[::-1]]), colours[i], up=up)
        for _ in range(stars if s.night else 0):
            x, y, k = r.uniform(0, s.w), r.uniform(0, y1 * .8) , r.choice([.5, .7, 1.1], p=[.5, .35, .15])
            if any(a - 5 < x < c + 5 and b - 5 < y < d + 5 for a, b, c, d in keep): continue
            t = r.uniform(0, 1.5) + np.arange(8) * math.pi / 4
            s.area(np.stack([x + np.cos(t) * k * np.where(np.arange(8) % 2, .5, 1.2), y + np.sin(t) * k * np.where(np.arange(8) % 2, .5, 1.2)], 1), '#fff3d6', up=0, lit=.85)

    def moon(s, x, y, r, colour='#fbf1d8', phase=.0, up=2):
        """A disc; phase 0 full .. 1 thin crescent."""
        t = np.linspace(0, 2 * math.pi, 60, endpoint=False); a = np.stack([x + np.cos(t) * r, y + np.sin(t) * r], 1)
        if phase:
            u = t[:31] - math.pi / 2; a = np.vstack([np.stack([x + np.cos(u) * r, y + np.sin(u) * r], 1), np.stack([x + np.cos(u[::-1]) * r * (2 * phase - 1), y + np.sin(u[::-1]) * r], 1)])
        s.area(a, colour, up=up, lit=True)
        s.lamp(x, y, r * 7, '#8fb0d8', .35)

    def _lobes(s, r, path, lo, hi, bulge=.42):
        """Scallops along a path: arcs of unlike width that bulge to the left of its direction."""
        p = spaced(path, 1.); out, i = [], 0
        while i < len(p) - 2:
            j = min(len(p) - 1, i + int(max(2, r.uniform(lo, hi)))); j = len(p) - 1 if len(p) - 1 - j < lo * .5 else j
            a, b = p[i], p[j]; d = b - a; n = F([d[1], -d[0]]); k = np.linspace(0, 1, 9); c = r.uniform(.38, .62); f = np.sin(np.pi * k ** (math.log(.5) / math.log(c))) ** .8 * bulge * r.uniform(.75, 1.2)
            out.append((a + d * k[:, None] + n * f[:, None])[:-1]); i = j
        return np.vstack(out)

    def cloud(s, x, y, w, h=None, colours=('#b9c9d6', '#e2e8ea', '#fcfaf4'), up=1.6, seed=None):
        """A cumulus with its flat foot at y, its middle at x: shade, body and lit heads."""
        r = s._r(seed, x, y, w); h = h or w * r.uniform(.30, .42); k = r.integers(3, 5)
        c = np.sort(r.uniform(-.34, .34, k)); a = r.uniform(.55, 1, k); a[r.integers(k)] = 1.05; sd = r.uniform(.09, .17, k)
        env = lambda u: np.max([a[i] * np.exp(-((u - c[i]) / sd[i]) ** 2 / 2) for i in range(k)], 0) * np.clip((.5 - np.abs(u)) / .10, 0, 1) ** .6
        for j, (col, f, dx, dy) in enumerate(zip(colours, (1, .90, .70), (0, -.015, -.045), (0, -.10, -.27))):
            u = np.linspace(-.5, .5, 60) * (1 - .06 * j); top = np.stack([x + (u + dx) * w, y + dy * h - env(u) * h * f * (1 - .16 * j) - .04 * h], 1)
            q = s._lobes(r, top, w * .06, w * .15, .36)
            foot = curve([(x + (.5 - .03 * j + dx) * w, y + dy * h * .9 - h * .03), (x + .2 * w, y + dy * h * .75 + r.uniform(-.02, .05) * h), (x - .16 * w, y + dy * h * .8 + r.uniform(-.03, .03) * h), (x + (-.5 + .03 * j + dx) * w, y + dy * h * .9 - h * .03)], 6)
            if j == 2:                              # the lit heads sit on the body with a wandering lower edge
                foot = curve([(q[-1, 0], q[-1, 1])] + [(x + u_ * w, y - h * (.30 + .34 * r.random()) * max(.3, float(env(np.array([u_]))[0]))) for u_ in np.linspace(.30, -.38, 6)] + [(q[0, 0], q[0, 1])], 5)
            s.area(np.vstack([q, foot]), col, up=up if j else up * 1.6)

    def hills(s, where, x0, x1, y, colours=('#b9cdd6', '#4f7a6a'), n=4, lift=1.25, faces=3, light=None, snow=None, cut=1.6, least=90, up=1.5, foot=None):
        """Mountains. where: a panorama() from world.py, or a list of lines (far to near) already in points. y: the horizon; colours: far, near (or one for each).
        faces: how many tones cut each slope into its faces (1 = plain sheets); light: (azimuth, height) of the sun; snow: metres above which it is white."""
        foot = foot or y
        if isinstance(where, (list, tuple)):
            for i, l in enumerate(where):
                q = np.asarray(l, F); c = colours[i] if len(colours) == len(where) else mix(colours[0], colours[-1], i / max(1, len(where) - 1))
                s.area(np.vstack([scissors_open(q, cut), [(q[-1, 0], foot), (q[0, 0], foot)]]), c, up=up)
            return
        p = where; K = (x1 - x0) / (p.az[-1] - p.az[0]); d = p.dist; good = d[np.isfinite(d)]
        edge = np.exp(np.quantile(np.log(good), np.linspace(0, 1, n + 1))); edge[-1] *= 1.01
        W = int(x1 - x0); q = lambda a, i=cv2.INTER_LINEAR: cv2.resize(a.astype(F), (W, max(2, int(len(p.el) * p.step * K * lift))), interpolation=i)
        top = y - p.el[0] * K * lift; far = q(np.where(np.isfinite(d), d, 1e9), cv2.INTER_NEAREST)
        az, el = light or (float(p.az.mean()) - 70, 28)
        L = p.light(az, el); ok = np.isfinite(L); L = q(np.where(ok, L, 0)); o = q(ok) + 1e-3; hi = q(np.where(ok, p.height, 0))
        for i in range(n - 1, -1, -1):
            sheet = far <= edge[i + 1] if i else far <= edge[1]
            if sheet.sum() < least:
                continue
            c = colours[n - 1 - i] if len(colours) == n else mix(colours[-1], colours[0], (math.log(edge[i] * edge[i + 1]) / 2 - math.log(edge[0])) / max(.1, math.log(edge[-1] / edge[0])))
            R = [scissors(v, cut) + F([x0, top]) for v in rings(sheet, .8) if cv2.contourArea(v[:, None]) > least]
            if not R:
                continue
            s.area(R, c, up=up)
            if faces < 2:
                continue
            z = max(2.5, 7 - 2.2 * math.log10(max(edge[i], 300) / 300)); own = sheet & (far > edge[i] * .92)
            l = cv2.GaussianBlur(L, (0, 0), z) / cv2.GaussianBlur(o, (0, 0), z); v = l[own]
            if v.size < 50:
                continue
            lo, up_ = np.quantile(v, (.04, .96)); t = np.digitize(l, [lo + (up_ - lo) * (j + 1) / faces for j in range(faces - 1)])
            t = tidy(t.astype(np.int32), faces, least * 1.5)
            cols = [lighter(c, k) for k in np.linspace(-.20, .26, faces)]
            if snow is not None:
                w = cv2.GaussianBlur(((hi + noise(*hi.shape, 9, 5) * 60 > snow) & (l > lo + (up_ - lo) * .25)).astype(F), (0, 0), 1.5) > .5; t = np.where(w, t + faces, t); cols += [mix('#c9d6e2', '#ffffff', k) for k in np.linspace(.0, .95, faces)]
            mid = int(np.argmin(np.abs(np.linspace(-.20, .26, faces)))); t = np.where(own & (t != mid), t, -1)
            s._stack(t, cols, x0, top, 1., .45, cut * 1.8, least, straight=True)

    def ground(s, points, colour, y1=None, up=2, cut=1.2):
        """Land below a line of points, down to y1."""
        q = curve(points, 10); y1 = y1 or s.h + 9
        s.area(np.vstack([q, [(q[-1, 0], y1), (q[0, 0], y1)]]), colour, up=up)
        return q

    TREES = dict(spruce=('#1f4a44', '#2f6657', '#4c8468'), larch=('#a9762a', '#cf9b3a', '#e8c265'), pine=('#2d5341', '#4a7353', '#7a9a66'), round=('#4c7440', '#73994e', '#a3bf66'), birch=('#8a9a3e', '#b9bf56', '#dcd884'), poplar=('#4f7a48', '#79a057', '#a9c372'), bare=('#5a4a40', '#6f5c4e', '#8b7563'), palm=('#2f6b4a', '#4f8f58', '#86b56a'), bush=('#4c7440', '#6f9350', '#9cb868'))

    def tree(s, kind, x, y, h, colours=None, seed=None, up=.9, lean=0.):
        """kind: spruce larch pine round birch poplar palm bare bush, or 'top' (seen from above: h = its width, x, y its middle)."""
        r = s._r(seed, x, y, h); c = [rgb(v) for v in (colours or s.TREES.get(kind, s.TREES['round']))]; bark = '#7a5a44'
        X = lambda u, v: (x + (u + lean * (1 - v) + 0) * h, y - (1 - v) * h)      # u: sideways in heights, v: 0 top .. 1 foot
        if kind == 'top':
            for j, (f, col) in enumerate(((1, c[0]), (.72, c[1]), (.42, c[2]))):
                t = np.linspace(0, 2 * math.pi, 40)[::-1]; w = h / 2 * f; o = (s.lamp_at[0] * h * .07 * j, s.lamp_at[1] * h * .07 * j); q = np.stack([x + o[0] + np.cos(t) * w * .86, y + o[1] + np.sin(t) * w * .86], 1)
                s.area(s._lobes(r, q, max(1, w * .45), max(1.6, w * .85), -.30), col, up=min(up * 2.2, h * .10), drape=j == 0 and False)
            return
        if kind in ('spruce', 'larch'):
            soft = kind == 'larch'; wd = r.uniform(.17, .21) * (1.1 if soft else 1); n = int(np.clip(h / 11, 4, 9))
            s.area([X(-.014, .85), X(.014, .85), X(.018, 1), X(-.018, 1)], bark, up=up * .6)
            for i in range(n - 1, -1, -1):          # the lowest boughs lie undermost
                a, b = .02 + .86 * (i / n) ** 1.02, .02 + .86 * ((i + 1.35) / n); b = min(.93, b); w = wd * (b + .06) ** .85 * r.uniform(.9, 1.08); k = max(3, int(5 * w * h / 14)) * 2 + 1; u = np.linspace(-1, 1, k)
                saw = np.where(np.arange(k) % 2, .0, 1.); low = [X(q * w + r.normal() * .004, b - .035 * abs(q) ** 1.5 * (-1 if soft else 1) - (0 if v else .032) + r.normal() * .004) for q, v in zip(u, saw)]
                q = np.vstack([[X(0, a - (.03 if i == 0 else 0)), X(w * .30, a + (b - a) * .45)], low[::-1], [X(-w * .30, a + (b - a) * .45)]]); s.area(q, mix(c[0], c[1], .15 + .85 * (1 - i / n) * r.uniform(.6, 1)), up=up)
                if h > 40:
                    m = k // 2; s.area(np.vstack([[X(-.004, a + .012)], [X((p[0] - x) / h - lean * (1 - b) + .012, (p[1] - y) / h + 1 - .012) for p in low[:m - 1]][::-1], [X(-w * .26, a + (b - a) * .46)]]), mix(c[1], c[2], .35 + .6 * (1 - i / n)), up=up * .5)
            return
        if kind == 'poplar':
            s.area([X(-.012, .8), X(.012, .8), X(.016, 1), X(-.016, 1)], bark, up=up * .6)
            for f, col, dx in ((1, c[0], 0), (.80, c[1], -.012), (.45, c[2], -.03)):
                v = np.linspace(0, 1, 14); w = .095 * f * np.sin(np.pi * v ** .75) ** .7; q = np.array([X(-a + dx, .02 + (.90 * f + .02) * b + (1 - f) * .16) for a, b in zip(w, v)][::-1] + [X(a + dx, .02 + (.90 * f + .02) * b + (1 - f) * .16) for a, b in zip(w, v)][1:]); s.area(s._lobes(r, q, h * .05, h * .10, .22), col, up=up)
            return
        if kind == 'bare':
            def bough(px, py, a, l, w, k):
                q = (px + math.cos(a) * l, py + math.sin(a) * l); m = ((px + q[0]) / 2 + r.normal() * l * .06, (py + q[1]) / 2 + r.normal() * l * .06); s.line([(px, py), m, q], w, mix(c[0], c[2], r.random() * .6), end=w * .55, up=.5)
                if k and w > .5:
                    for g in (-1, 1, r.uniform(-.4, .4))[:2 + (r.random() < .6)]:
                        bough(*q, a + g * r.uniform(.28, .62), l * r.uniform(.62, .82), w * .62, k - 1)
            return bough(x, y, -math.pi / 2 + lean, h * .30, h * .045, 5)
        if kind == 'palm':
            q = curve([X(0, 1), X(.03, .6), X(.02, .2)], 8); s.area(ribbon(q, h * .045, h * .028), '#a58a6a', up=up); tx, ty = q[-1]
            for i, a in enumerate(r.permutation(np.linspace(-.35, math.pi + .35, 11))):
                l = h * r.uniform(.30, .40); e = (tx + math.cos(a) * l, ty - math.sin(a) * l * .55 + l * .30); s.leaf('frond', tx, ty, l, math.degrees(math.atan2(e[1] - ty, e[0] - tx)), c[i % 3], up=up * .8, seed=i, bend=.5 if e[0] > tx else -.5)
            return
        if kind == 'pine':
            q = curve([X(r.uniform(-.01, .02), 1), X(r.uniform(-.03, .03), .6), X(r.uniform(-.02, .04), .12)], 8); s.area(ribbon(q, h * .042, h * .02), '#a9663f', up=up); s.area(ribbon(q[:9], h * .042, h * .034), '#7c5442', up=.2)
            for i in range(6):
                v = .10 + .105 * i; g = -1 if i % 2 else 1; u = 0 if i == 0 else g * r.uniform(.07, .16); w = r.uniform(.15, .22) * (1.05 - .3 * (i == 0)); hh = r.uniform(.055, .075); P = X(u, v)
                if i: s.line([q[int(len(q) * (1 - v) * .98) - 1], P], h * .014, '#8f5a40', end=h * .006)
                for f, col, d in ((1, c[0], 0), (.82, c[1], .012), (.5, c[2], .026)):
                    e = np.linspace(-1, 1, 12); arc = np.stack([P[0] + e * w * h * f - d * h * .6, P[1] - np.sqrt(1 - e ** 2) * hh * h * f - d * h], 1); s.area(np.vstack([s._lobes(r, arc, h * .035, h * .075, .30), curve([(P[0] + w * h * f - d * h * .6, P[1] - d * h), (P[0], P[1] + hh * h * .32 * f - d * h), (P[0] - w * h * f - d * h * .6, P[1] - d * h)], 5)]), col, up=up * .8)
            return
        slim = kind == 'birch'; low = kind == 'bush'; R = (.20, .37) if slim else (.62, .5) if low else (.34, .36); cy = .41 if slim else .52 if low else .37
        if not low:
            t = [curve([X(0, 1), X(r.uniform(-.015, .015), .75), X(r.uniform(-.03, .03), .35)], 6)] + ([curve([X(.05, 1), X(.07, .7), X(.10, .4)], 6)] if slim and h > 40 else [])
        for j, (f, col) in enumerate(((1, c[0]), (.80, c[1]), (.52, c[2]))):
            t0 = np.linspace(0, 2 * math.pi, 40)[::-1]; k = 1 + .10 * np.sin(2 * t0 + r.uniform(0, 6)) + .07 * np.sin(3 * t0 + r.uniform(0, 6)); o = (s.lamp_at[0] * .06 * j, s.lamp_at[1] * .075 * j)
            q = np.array([X(np.cos(a) * R[0] * f * g + o[0], cy + np.sin(a) * R[1] * f * g * (1 if np.sin(a) < 0 or not low else .9) + o[1]) for a, g in zip(t0, k)]); s.area(s._lobes(r, q, h * .07 * f + 1, h * .15 * f + 1, -.28), col, up=up * (1.4 if j == 0 else 1))
            if j == (1 if slim else 0) and not low:
                for i, b in enumerate(t):
                    w = h * (.026 if slim else .05); s.area(ribbon(b, w * (1 - .25 * i), w * .45), '#f1ebdf' if slim else '#7a5a44', up=.6)
                    for _ in range(5 if slim else 0):
                        z = b[int(r.integers(2, len(b) - 3))]; s.line([z + F([-w * .4, 0]), z + F([r.uniform(-.1, .4) * w, .2])], w * .22, '#4b4640', smooth=False, up=0)

    def woods(s, x0, x1, y, h, kinds=('spruce', 'spruce', 'larch', 'pine', 'birch'), n=None, uneven=.3, seed=None):
        """A wood on the line y (a number or a function of x), n trees about h high, those behind first."""
        r = s._r(seed, x0, x1, h); n = n or int((x1 - x0) / h * 3.4); X = np.linspace(x0, x1, n) + r.normal(size=n) * (x1 - x0) / n * .3; k = [kinds[i % len(kinds)] for i in r.permutation(n * 7)[:n]]; f = y if callable(y) else (lambda _: y)
        for i in sorted(range(n), key=lambda i: (i * 2) % 3):
            row = (i * 2) % 3; s.tree(k[i], X[i], f(X[i]) + (row - 2) * h * .03, h * (1.12 - .10 * row) * (1 + uneven * r.uniform(-1, .6)), seed=i, colours=[lighter(c, -.10 * (2 - row)) for c in s.TREES[k[i]]])

    def water(s, y0, y1, colours=('#2f8f95', '#49aeaa', '#8fd0c4'), n=None, up=.9, swing=5, seed=None):
        """Lying sheets from the far shore y0 to y1; the last colour is nearest."""
        r = s._r(seed, y0, y1); n = n or len(colours); s.area([(-9, y0), (s.w + 9, y0), (s.w + 9, y1), (-9, y1)], colours[0], up=0)
        for i in range(1, n):
            y = y0 + (y1 - y0) * (i / n) ** 1.25; x = np.linspace(-20, s.w + 20, max(4, int(s.w / 110) + 2)); q = curve(np.stack([x, y + r.normal(size=len(x)) * swing * (.4 + i / n)], 1), 10)
            s.area(np.vstack([q, [(s.w + 20, y1), (-20, y1)]]), colours[i] if n == len(colours) else mix(colours[0], colours[-1], i / (n - 1)), up=up)

    def glints(s, y0, y1, colour, n=40, long=(16, 70), x0=0, x1=None, up=.35, seed=None, mask=None):
        """Lying slips of paper on water, thin and short far off, long near. mask(x, y): where they may lie."""
        r = s._r(seed, y0, y1, n); x1 = x1 or s.w
        for _ in range(n):
            t = r.random() ** .75; y = y0 + (y1 - y0) * t; l = (long[0] + (long[1] - long[0]) * t) * r.uniform(.5, 1.15); x = r.uniform(x0, x1); b = l * r.uniform(.05, .085)
            if mask and not mask(x, y): continue
            e = np.linspace(-1, 1, 9); w = b * (1 - np.abs(e) ** 1.7) + .12; m = r.normal(size=9) * b * .16; s.area(np.vstack([np.stack([x + e * l / 2, y - w * .5 + m], 1), np.stack([x + e * l / 2, y + w * .5 + m], 1)[::-1]]), colour, up=up)

    def mirror(s, y, y1, tint='#2f8f95', strength=.62, n=7, broken=.5, x0=0, x1=None, up=.5, squeeze=1., seed=None):
        """What stands above the shore line y given back by the water below it, down to y1, in n papers; broken: how far waves pull it apart; tint: a colour or [near the shore, near us]."""
        r = s._r(seed, y); x1 = x1 or s.w; k = 1. ; W, h = int(x1 - x0), int(y1 - y); a = cv2.resize(s.C, (int(s.w), int(s.h)), interpolation=cv2.INTER_AREA)
        lit = cv2.resize(s.L, (int(s.w), int(s.h)), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[:h, :W].astype(F); d = yy / h; sd = int(r.integers(1e6))
        dx = (noise(h, W, (3, 60), sd) * 5 + noise(h, W, (7, 110), sd + 1) * 8) * broken * (.35 + 1.4 * d); dy = noise(h, W, (5, 80), sd + 2) * 9 * broken * (.2 + d)
        mx, my = xx + x0 + dx, np.clip(y - 1.5 - yy * squeeze - dy, 0, s.h - 1); g = lambda im, b: cv2.remap(b, mx, my.astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        t = tint if isinstance(tint, (list, tuple)) and not isinstance(tint[0], (int, float)) else [tint, tint]; T = to_lab(rgb(t[0])) * (1 - d[..., None]) + to_lab(rgb(t[-1])) * d[..., None]
        q = to_lab(g(None, cv2.GaussianBlur(a, (0, 0), 1.2))); m = strength * (1 - .45 * d[..., None]); q = q * F([.93, .85, .85]) * m + T * (1 - m); q = cv2.GaussianBlur(q, (0, 0), sigmaX=4, sigmaY=.8)
        cv2.setRNGSeed(5); w3 = F([1, 1.5, 1.5]); _, _, cen = cv2.kmeans((q[::3, ::3].reshape(-1, 3) * w3).astype(F), n, None, (3, 40, 1e-4), 3, cv2.KMEANS_PP_CENTERS); L = ((q[:, :, None] * w3 - cen) ** 2).sum(3).argmin(2)
        hot = np.stack([cv2.GaussianBlur((L == i).astype(F), (0, 0), sigmaX=4.5, sigmaY=1.1) for i in range(n)]); L = tidy(hot.argmax(0).astype(np.int32), n, 45); cols = [from_lab(c / w3) for c in cen]
        s.area([(x0, y), (x1, y), (x1, y1), (x0, y1)], cols[int(np.bincount(L.ravel()).argmax())], up=0); s._stack(L, cols, x0, y, k, up, .7, 45, soft=.6)
        if s.night and lit.max() > .9:              # a lit window draws a long broken path
            c, l, st, ce = cv2.connectedComponentsWithStats((lit[:int(y)] > .9).astype(np.uint8))
            for i in range(1, c):
                if st[i, 4] < 3 or ce[i, 0] < x0 or ce[i, 0] > x1: continue
                col = a[l.shape[0] * 0 + int(ce[i, 1]), int(ce[i, 0])]; Y = y + (y - ce[i, 1]) * squeeze; w = max(2, st[i, 2]); v = Y
                while v < min(y1 - 2, Y + 26 + w * 3):
                    u = (v - Y) / (26 + w * 3); ww = w * r.uniform(.55, 1.15) * (1 - .55 * u); e = np.linspace(-1, 1, 7); b = r.uniform(.8, 1.5); X = ce[i, 0] + r.normal() * w * .22; s.area(np.vstack([np.stack([X + e * ww, v - b * (1 - e ** 2)], 1), np.stack([X + e * ww, v + b * (1 - e ** 2)], 1)[::-1]]), col, up=.2, lit=.8 * (1 - .7 * u)); v += r.uniform(2.6, 5)

    def stone(s, x, y, w, colour='#76898c', kind='plain', h=None, turn=0, up=2.5, seed=None, mark=None):
        """A river stone, w wide, its middle at x, y: a domed sheet with two lighter ones on it. kind: plain vein bands spots."""
        r = s._r(seed, x, y, w); h = h or w * r.uniform(.60, .78); n = 26; t = np.linspace(0, 2 * math.pi, n, endpoint=False); e = 2.3
        k = (np.abs(np.cos(t)) ** e + np.abs(np.sin(t)) ** e) ** (-1 / e) * (1 + .06 * np.sin(2 * t + r.uniform(0, 6)) + .045 * np.sin(3 * t + r.uniform(0, 6))); a = math.radians(turn); M = F([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        b = np.stack([k * np.cos(t) * w / 2, k * np.sin(t) * h / 2], 1) @ M; at = lambda f, o=0: b * f + F([x + s.lamp_at[0] * w * o, y + s.lamp_at[1] * h * o]); c = rgb(colour)
        s.area(at(1), c, up=up, round=min(w, h) * .30)
        if w > 14: s.area(at(.72, .055), lighter(c, .13), up=.5)
        if w > 60: s.area(at(.44, .10), lighter(c, .25), up=.5)
        full = at(.975); mk = mark or dict(vein='#f7f2e6', bands=lighter(c, -.28), spots='#f3e4d8').get(kind)
        def on(q, col):
            m, x0, y0 = s._mask([full]); g = s._mask([np.asarray(q, F)])
            if g[0] is None: return
            G = np.zeros_like(m); i0, j0, i1, j1 = max(x0, g[1]), max(y0, g[2]), min(x0 + m.shape[1], g[1] + g[0].shape[1]), min(y0 + m.shape[0], g[2] + g[0].shape[0])
            if i1 > i0 and j1 > j0: G[j0 - y0:j1 - y0, i0 - x0:i1 - x0] = g[0][j0 - g[2]:j1 - g[2], i0 - g[1]:i1 - g[1]]; s._lay(G * m, x0, y0, rgb(col), .3, drape=True)
        P = lambda u, v: F([u * w / 2, v * h / 2]) @ M + F([x, y])
        if kind == 'vein':
            v0 = r.uniform(-.25, .25); u = np.linspace(-1.15, 1.15, 14); line = [P(q, v0 + .30 * q + .07 * r.normal()) for q in u]; on(ribbon(line, w * .055, w * .04), mk); on(ribbon([line[6], P(.15, .45), P(.32, 1.2)], w * .022), mk); on(ribbon([line[9], P(.42, -.5), P(.34, -1.2)], w * .016), mk)
        if kind == 'bands':
            for v in np.arange(-.75, .9, .36): on(ribbon([P(q, v + .10 * math.sin(q * 2.1 + 1) + r.normal() * .012) for q in np.linspace(-1.15, 1.15, 12)], h * r.uniform(.05, .10)), mk)
        if kind == 'spots':
            for _ in range(int(14 + w * .18)):
                u, v = r.uniform(-.9, .9, 2); z = r.uniform(.02, .055) * w / 2; g = np.linspace(0, 6.28, int(r.integers(5, 8)), endpoint=False); on(P(u, v) + np.stack([np.cos(g) * z * r.uniform(.7, 1.3, len(g)), np.sin(g) * z * .75 * r.uniform(.7, 1.3, len(g))], 1), mk if r.random() < .7 else lighter(c, -.35))

    def stones(s, line, y1, small=5, large=26, colours=('#8d9698', '#a7a9a6', '#c3bcb0', '#ddd3c3', '#efe7d8', '#b98c78', '#7f7a78'), full=.8, keep=(), seed=None):
        """Shingle below a line of points down to y1: small far off, large near. keep: [(x, y, half width, half height)] left free."""
        r = s._r(seed, y1); q = curve(line, 8); y0 = q[:, 1].min(); y = y0; todo = []; c = [rgb(v) for v in colours]
        while y < y1 + large * .4:
            t = np.clip((y - y0) / max(1, y1 - y0), 0, 1); d = small + (large - small) * t ** 1.15; x = -r.uniform(0, d)
            while x < s.w + d:
                w = d * r.uniform(.45, 1.45) * (1 if r.random() < .9 else 1.5); X, Y = x + w / 2, y + r.normal() * d * .16; x += w * 1.12 + d * .10
                if r.random() < full and Y > np.interp(X, q[:, 0], q[:, 1]) + w * .22 and not any(((X - a) / (g + w * .4)) ** 2 + ((Y - b) / (e + w * .3)) ** 2 < 1 for a, b, g, e in keep): todo.append((Y, X, w))
            y += d * .56
        for Y, X, w in sorted(todo):
            k = int(r.integers(6, 10)); t = np.sort(r.uniform(0, 2 * math.pi, k) * .25 + np.linspace(0, 2 * math.pi, k, endpoint=False) * 1.) ; g = np.stack([np.cos(t) * w / 2 * r.uniform(.85, 1.08, k), np.sin(t) * w * r.uniform(.26, .34) * r.uniform(.85, 1.1, k)], 1); col = c[int(r.integers(len(c)))] * r.uniform(.94, 1.04)
            g = curve(g, 3, closed=True) if w > 9 else g; s.area(g + F([X, Y]), lighter(col, -.12) if w > 9 else col, up=min(1.8, .4 + w * .05))
            if w > 9: s.area(g * F([.82, .76]) + F([X + s.lamp_at[0] * w * .04, Y + s.lamp_at[1] * w * .04]), col, up=.35)

    def grass(s, x0, x1, y, h, colours=('#4f7a48', '#7a9d55', '#a9bf6d'), n=None, lean=.25, up=.5, seed=None):
        """Blades on the line y (a number or a function of x)."""
        r = s._r(seed, x0, x1, h); n = n or int((x1 - x0) / h * 9); f = y if callable(y) else (lambda _: y)
        for x in np.sort(r.uniform(x0, x1, n))[r.permutation(n)]:
            l = h * r.uniform(.5, 1.1); a = r.normal() * lean; Y = f(x) + r.uniform(0, h * .12); s.area(ribbon(curve([(x, Y), (x + a * l * .35, Y - l * .6), (x + a * l * 1.1, Y - l)], 4), max(.8, h * .07), .15), colours[int(r.integers(len(colours)))], up=up, drape=True)

    def reeds(s, x0, x1, y, h, n=14, colours=('#6f7f46', '#97a05a', '#c3b676'), heads='#7a4a34', seed=None, up=1.1):
        """Reeds: stalks with bent leaves and nodding heads."""
        r = s._r(seed, x0, x1, h)
        for x in r.uniform(x0, x1, n):
            l = h * r.uniform(.68, 1.05); b = r.normal() * .06 + .03; c = colours[int(r.integers(len(colours)))]; q = curve([(x, y + r.uniform(0, h * .03)), (x + b * l * .4, y - l * .55), (x + b * l * 1.3, y - l)], 6); s.area(ribbon(q, h * .013, h * .007), c, up=up)
            for _ in range(int(r.integers(2, 5))):
                i = int(r.integers(3, len(q) - 3)); g = r.choice([-1, 1]); z = h * r.uniform(.18, .34); p = q[i]; s.area(ribbon(curve([p, (p[0] + g * z * .42, p[1] - z * .55), (p[0] + g * z * .95, p[1] - z * r.uniform(.2, .55))], 6), h * .017, .2, h * .015), lighter(c, r.uniform(-.1, .12)), up=up * .7)
            p = q[-1]; g = 1 if b > 0 else -1; L = h * .13
            s.area(s._lobes(r, np.vstack([ribbon(curve([p, (p[0] + g * L * .25, p[1] - L * .55), (p[0] + g * L * .62, p[1] - L * .72)], 6), h * .006, h * .004, h * .034)]), h * .014, h * .028, .35), heads, up=up)

    def leaf(s, kind, x, y, l, angle, colour='#4f8a52', up=1.2, seed=None, bend=0., rib=None, wide=None):
        """One leaf from its stalk end x, y, l long, pointing to angle (0 right, 90 down): two halves folded at the rib. kind: simple lance heart round oak maple fern frond."""
        r = s._r(seed, x, y, l); a = math.radians(angle); c = rgb(colour); ax = F([math.cos(a), math.sin(a)]); nx = F([-ax[1], ax[0]]); v = np.linspace(0, 1, 15)
        P = lambda t, u: F([x, y]) + ax * (t * l) + nx * (u * l + bend * l * t * t * .35)
        if kind in ('fern', 'frond'):
            n = 15 if kind == 'fern' else 17
            for i in range(n):
                t = .10 + .88 * i / n; z = l * (.34 if kind == 'fern' else .36) * math.sin(math.pi * min(1, .18 + t * .80)) ** .8
                for g in (-1, 1): p = P(t, 0); d = ax * .62 + nx * g * .9; e = p + d * z; s.area(ribbon(curve([p, p + d * z * .55 + nx * g * z * .05, e + ax * z * .10], 4), z * .03 + .3, .2, z * .115 + .4), lighter(c, .10 if (nx * g) @ F(s.lamp_at) > 0 else -.10), up=up * .5)
            return s.line([P(t, 0) for t in v], max(.6, l * .014), rib or lighter(c, .35), end=.3, up=.4)
        w = wide or dict(simple=.27, lance=.13, heart=.44, round=.47, oak=.27, maple=.52)[kind]
        if kind == 'heart': f = lambda t: w * np.sqrt(np.clip(t + .10, 0, 1.1)) ** .5 * (1 - t) ** .62 * 1.25
        elif kind == 'round': f = lambda t: w * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * 1.02
        elif kind == 'oak': f = lambda t: w * np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .8 * (1 + .36 * np.sin(t * 27))
        else: f = lambda t: w * np.sin(np.pi * t ** .82) ** .92
        if kind == 'oak': v = np.linspace(0, 1, 40)
        halves = []
        for g in (-1, 1):
            if kind == 'maple': q = [(.06, 0), (.0, .10), (.02, .17), (-.06, .30), (.06, .27), (.10, .36), (.19, .25), (.27, .20), (.33, .33), (.32, .43), (.45, .40), (.62, .54), (.60, .42), (.72, .40), (.60, .28), (.56, .15), (.52, .10), (.66, .12), (.70, .20), (.80, .11), (.88, .13), (1, 0)]
            else: q = [(0, 0)] + [(t, float(f(t))) for t in v] + [(1, 0)]
            halves.append((g, np.array([P(t, g * u) for t, u in q])))
        for g, q in halves:
            s.area(q, lighter(c, .12 if (nx * g) @ F(s.lamp_at) > 0 else -.12), up=up if g == -1 else up, z=None, drape=False) if g == -1 else s._second(q, lighter(c, .12 if (nx * g) @ F(s.lamp_at) > 0 else -.12), halves[0][1])
        s.line([P(t, 0) for t in np.linspace(0, .94, 8)], max(.5, l * .018), rib or lighter(c, .34), end=.25, up=0)
        if l > 26 and kind != 'maple':
            for t in np.arange(.18, .82, .16):
                for g in (-1, 1): u = float(f(min(1, t + .14))) * .78; s.line([P(t, 0), P(t + .08, g * u * .6), P(t + .13, g * u)], max(.3, l * .007), lighter(c, .22), end=.15, up=0)

    def _second(s, q, colour, first):
        """The other half of a folded sheet, as high as the first."""
        m, x, y = s._mask([first]); H = s.H[y:y + m.shape[0], x:x + m.shape[1]] if m is not None else s.H
        s.area(q, colour, z=float(np.median(H[m > .5])) / s.px if m is not None and (m > .5).any() else None)

    def wall(s, shape, colour='#a9583f', kind='brick', size=5, up=1.5):
        """kind: brick, stone, boards (lying), planks (standing), tiles."""
        k = dict(brick=(0, size, size * 2.6, .07), stone=(0, size * 1.5, size * 2.4, .10), boards=(0, size, size * 14, .05), planks=(90, size, 0, .06), tiles=(0, size, size * 1.1, .06))[kind]
        s.area(shape, colour, along=k[0], strips=k[1], breaks=k[2], jitter=k[3], gap=max(.3, size * .09), up=up)

    def house(s, x, y, w, h, wall='#a4452f', roof='#6f6660', kind='side', windows=(3, 1), door=True, trim='#efe3cb', lit=.6, up=2., boards='boards', seed=None):
        """A house front, x: left, y: foot, h: up to the eaves. kind: side (eaves to us) or gable. windows (across, floors); lit: share of windows with light at night."""
        r = s._r(seed, x, y, w); g = h * .55 if kind == 'side' else w * .46
        body = [(x, y), (x, y - h), (x + w, y - h), (x + w, y)] if kind == 'side' else [(x, y), (x, y - h), (x + w / 2, y - h - g), (x + w, y - h), (x + w, y)]
        s.wall(body, wall, boards, max(1.6, h * .07), up=up)
        o = w * .05; t = max(1., w * .03)
        if kind == 'side':
            R = [(x - o, y - h + t * .5), (x + o * 1.2, y - h - g), (x + w - o * 1.2, y - h - g), (x + w + o, y - h + t * .5)]; s.area(R, roof, along=0, strips=max(1.6, g * .16), breaks=max(3, g * .3), jitter=.06, gap=.3, up=2.4); s.area([(x - o, y - h), (x + w + o, y - h), (x + w + o, y - h + t), (x - o, y - h + t)], trim, up=1)
        else:
            for a in (-1, 1): m = x + w / 2; e = m + a * (w / 2 + o); s.area([(m, y - h - g - t * 1.6), (e, y - h + t * .9 * (g / w * 2)), (e, y - h + t * 2.2), (m, y - h - g + t * .6)], lighter(roof, .1 if a < 0 else -.1), up=2.2)
        nx, ny = windows; dx = w / (nx + (1 if door and ny == 1 else 0)); fl = h / ny
        def pane(cx, cy, ww, hh):
            on = s.night and r.random() < lit; s.area([(cx - ww / 2 - t * .45, cy - hh / 2 - t * .45), (cx + ww / 2 + t * .45, cy - hh / 2 - t * .45), (cx + ww / 2 + t * .45, cy + hh / 2 + t * .45), (cx - ww / 2 - t * .45, cy + hh / 2 + t * .45)], trim, up=.8)
            s.area([(cx - ww / 2, cy - hh / 2), (cx + ww / 2, cy - hh / 2), (cx + ww / 2, cy + hh / 2), (cx - ww / 2, cy + hh / 2)], '#ffc870' if on else '#35505c', up=0, lit=on); b = max(.35, ww * .07)
            for q in ([(cx - b / 2, cy - hh / 2), (cx + b / 2, cy - hh / 2), (cx + b / 2, cy + hh / 2), (cx - b / 2, cy + hh / 2)], [(cx - ww / 2, cy - b / 2), (cx + ww / 2, cy - b / 2), (cx + ww / 2, cy + b / 2), (cx - ww / 2, cy + b / 2)]): s.area(q, trim, up=0)
            if on: s.lamp(cx, cy + hh, ww * 3.2, '#ffb85c', .5)
        for j in range(ny):
            for i in range(nx):
                if door and ny > 1 and j == 0 and abs(dx * (i + .5) - w / 2) < w * .14: continue
                pane(x + dx * (i + .5), y - fl * (j + .56), min(dx * .42, fl * .40), fl * .42)
        if door: dw = min(w * (.16 if kind == 'side' else .24), h * .34); cx = x + w - dx * .5 if ny == 1 else x + w * .5; s.area([(cx - dw / 2 - t * .4, y), (cx - dw / 2 - t * .4, y - fl * .72), (cx + dw / 2 + t * .4, y - fl * .72), (cx + dw / 2 + t * .4, y)], trim, up=.9); s.area([(cx - dw / 2, y), (cx - dw / 2, y - fl * .68), (cx + dw / 2, y - fl * .68), (cx + dw / 2, y)], lighter(roof, -.25), up=0)

    def _under(s, x, y, l, colour, r, n=4):
        for i in range(n): e = np.linspace(-1, 1, 9); a = l * (.46 - .07 * i) * r.uniform(.85, 1.1); b = l * .016; q = x + r.normal() * l * .03; v = y + l * (.022 + .042 * i); s.area(np.vstack([np.stack([q + e * a, v - b * (1 - e ** 2)], 1), np.stack([q + e * a, v + b * (1 - e ** 2)], 1)[::-1]]), lighter(colour, -.22), up=.2)

    def boat(s, x, y, l, angle=0, hull='#b5452f', deck='#e2c79b', kind='open', view='top', up=2.4, trim='#f3ead6'):
        """view 'top': middle at x, y, bow towards angle; kind open (thwarts), cabin (fishing boat), sail (masts, bowsprit). view 'side': a rowing boat, x: middle, y: waterline."""
        if view == 'side':
            s._under(x, y, l, hull, s._r(1, x, y))
            q = lambda p: [(x + (u - .5) * l, y + v * l) for u, v in p]; s.area(q([(0, -.155), (.10, -.10), (.35, -.085), (.7, -.085), (.92, -.11), (1, -.15), (.90, -.06), (.5, -.05), (.10, -.06)]), lighter(hull, -.4), up=.6)
            s.area(q(scissors_open(curve([(0, -.155), (.10, -.098), (.35, -.075), (.7, -.075), (.92, -.10), (1, -.15)], 5), .001).tolist() + [(.975, -.05), (.93, .0), (.07, .0), (.03, -.05)]), hull, up=up * .6)
            return s.line(q([(0, -.150), (.10, -.092), (.35, -.069), (.7, -.069), (.92, -.094), (1, -.145)]), l * .018, trim, up=.4)
        a = math.radians(angle); c, d = math.cos(a), math.sin(a); q = lambda p: np.array([(x + (u * c - v * d) * l, y + (u * d + v * c) * l) for u, v in p], F); b = dict(open=.17, cabin=.15, sail=.125)[kind]
        def out(f, e=0.): t = np.linspace(0, 1, 12); top = [(.5 * f - (1 - k) * 0 - k * f, -b * f * np.sin(np.pi * min(1, k * .62 + .0) ** 1.0) ** .8 * (1 - max(0, k - .8) * 1.1)) for k in t]; return top + [(u, -v) for u, v in top[::-1]]
        s.area(q(out(1)), hull, up=up); s.area(q([(u * .97 - .004, v) for u, v in out(.90)]), trim, up=.5); s.area(q([(u * .97 - .004, v) for u, v in out(.82)]), deck if kind != 'open' else lighter(deck, -.30), up=0)
        if kind == 'open':
            for u in (-.27, -.06, .15): s.area(q([(u, -b * .82), (u + .05, -b * .82), (u + .05, b * .82), (u, b * .82)]), deck, up=.6)
        if kind == 'cabin': s.area(q([(.02, -b * .55), (.22, -b * .46), (.22, b * .46), (.02, b * .55)]), '#f6f1e4', up=2.2); s.area(q([(.185, -b * .36), (.215, -b * .34), (.215, b * .34), (.185, b * .36)]), '#3b5663', up=0); s.area(q([(-.33, -b * .4), (-.12, -b * .45), (-.12, b * .45), (-.33, b * .4)]), lighter(hull, -.25), up=.5)
        if kind == 'sail':
            s.line(q([(.42, 0), (.66, 0)]), l * .016, '#7a5a3c', end=l * .006, up=2, drape=False)
            for u, z in ((.24, .17), (-.04, .20), (-.30, .15)): s.line(q([(u, -z), (u + .015, z)]), l * .016, '#7a5a3c', up=3, drape=False); s.line(q([(u - .025, -z * .85), (u - .012, z * .85)]), l * .032, '#f3ead6', up=.8, drape=False); g = np.linspace(0, 6.28, 9)[:-1]; s.area(q(np.stack([u + .004 + np.cos(g) * .012, np.sin(g) * .012], 1)), '#5a4030', up=2)

    def bird(s, kind, x, y, w, colours=None, flip=False, up=.8):
        """kind: duck, swan (swimming, y: waterline), gull (gliding, seen from the side), swallow, perched (a songbird, y: its feet)."""
        g = -1 if flip else 1; q = lambda p: [(x + g * u * w, y + v * w) for u, v in p]; A = lambda p, c, n=1.: s.area(q(curve(p, 5, closed=True)), c, up=up * n)
        c = [rgb(v) for v in (colours or dict(duck=('#d8c9b0', '#7a4632', '#1f5a48', '#edb13a'), swan=('#faf7ef', '#dfe3e2', '#faf7ef', '#e2873a'), gull=('#f7f5ee', '#aab8c0', '#3a4248', '#edb13a'), swallow=('#24405c', '#f3e9da', '#9a4a34', '#24405c'), perched=('#8a7460', '#e8d9c0', '#c9623a', '#3a3530'))[kind])]
        if kind in ('duck', 'swan'):
            s._under(x, y, w * .9, c[0], s._r(1, x, y), 3)
            k = 1.75 if kind == 'swan' else 1; A([(-.50, -.13), (-.36, -.10), (-.1, -.20), (.16, -.17), (.33, -.10), (.34, 0), (.2, .035), (-.2, .03), (-.40, -.03)], c[0], 1.4); A([(-.42, -.105), (-.12, -.185), (.12, -.135), (.05, -.06), (-.16, -.045)], c[1] if kind == 'swan' else lighter(c[0], -.28)); A([(.16, -.15), (.30, -.14), (.35, -.05), (.30, .01), (.20, -.02)], c[1] if kind == 'duck' else c[0])
            if k > 1: s.area(q(ribbon(curve([(.27, -.06), (.36, -.22), (.26, -.38), (.30, -.50), (.38, -.52)], 7), .11, .075)), c[2], up=up)
            hy = -.27 if k == 1 else -.51; hx = .29 if k == 1 else .37
            if k == 1: s.area(q(ribbon([(.25, -.10), (.28, -.24)], .13, .12)), c[2], up=up)
            A([(hx - .085, hy), (hx - .02, hy - .075), (hx + .07, hy - .035), (hx + .075, hy + .03), (hx, hy + .06)], c[2]); s.area(q([(hx + .06, hy - .03), (hx + .19, hy + .035), (hx + .185, hy + .055), (hx + .055, hy + .035)]), c[3], up=up * .6); e = np.linspace(0, 6.28, 9)[:-1]; s.area(q(np.stack([hx + .03 + np.cos(e) * .011, hy - .015 + np.sin(e) * .011], 1)), '#15181a', up=0)
        elif kind == 'gull':
            A([(-.02, .02), (-.20, -.10), (-.50, -.17), (-.34, -.05), (-.10, .06)], lighter(c[1], -.08)); A([(-.17, .10), (-.05, .03), (.10, .0), (.17, .02), (.10, .07), (-.03, .11)], c[0]); s.area(q([(-.15, .09), (-.27, .12), (-.25, .155), (-.12, .12)]), c[0], up=.3)
            s.area(q(curve([(.05, .03), (.02, -.08), (.16, -.20), (.42, -.24)], 5).tolist() + curve([(.42, -.24), (.24, -.13), (.13, .0), (-.04, .07)], 5).tolist()), c[1], up=up * 1.4); s.area(q([(.42, -.24), (.30, -.225), (.29, -.165)]), c[2], up=.2); s.area(q([(.165, .02), (.21, .045), (.155, .05)]), c[3], up=.3)
        elif kind == 'swallow':
            s.area(q(curve([(.05, .0), (-.10, -.16), (-.42, -.26)], 5).tolist() + curve([(-.42, -.26), (-.2, -.05), (-.06, .06)], 5).tolist()), c[0], up=up); s.area(q([(-.08, .03), (-.38, .10), (-.16, .08), (-.34, .20), (-.02, .09)]), c[0], up=up); A([(-.12, .05), (.05, -.01), (.20, .0), (.24, .03), (.10, .09), (-.05, .10)], c[1]); A([(-.10, .04), (.06, -.02), (.21, -.01), (.24, .025), (.08, .04)], c[0], .5); A([(.17, .03), (.23, .03), (.18, .06)], c[2], .4); s.area(q(curve([(.08, .03), (.10, -.18), (.0, -.40)], 5).tolist() + curve([(.0, -.40), (-.04, -.14), (-.05, .05)], 5).tolist()), lighter(c[0], .10), up=up * 1.4)
        else:
            for u in (-.02, .06): s.line(q([(u, -.16), (u + .01, 0)]), w * .02, c[3], up=.5)
            s.area(q([(-.18, -.30), (-.52, -.12), (-.48, -.06), (-.12, -.20)]), lighter(c[0], -.15), up=up); A([(-.24, -.28), (-.10, -.47), (.08, -.62), (.22, -.60), (.26, -.48), (.22, -.28), (.06, -.13), (-.12, -.16)], c[0], 1.4); A([(.02, -.16), (.16, -.24), (.24, -.40), (.20, -.50), (.10, -.40), (-.02, -.24)], c[2]); A([(-.22, -.27), (-.10, -.42), (.04, -.40), (.02, -.28), (-.14, -.19), (-.36, -.12)], lighter(c[0], -.22)); s.area(q([(.25, -.55), (.36, -.52), (.25, -.49)]), c[3], up=.4); e = np.linspace(0, 6.28, 9)[:-1]; s.area(q(np.stack([.185 + np.cos(e) * .018, -.55 + np.sin(e) * .018], 1)), '#15181a', up=0)

    # -------------------------------------------------------------- towns from above
    def town(s, p, ground='#e9dfc9', water=('#2f7f93', '#5aa6ac', '#9accc4'), park='#a9bd84', wood='#6f9464', sand='#ecd9ad', road='#fbf6ea', roofs=('#c8603f', '#b9543a', '#d47a52', '#8d8f94', '#a9644a'), pier='#a98a66', rail='#8b8378', steps=12, bank=5, storey=1.9, trees=1., wide=1.):
        """A true town from town_map(): water below, land in sheets of `steps` metres, streets, piers, houses with their own roofs, trees. Thin where the map is thin."""
        r = s._r(3); h, w = s.H_, s.W_; px = s.px
        def mask(fs, grow=0):
            m = np.zeros((h, w), np.uint8)
            for f in fs:
                cv2.fillPoly(m, [np.round((q * px - .5) * 16).astype(np.int32) for q in f['rings']], 255, cv2.LINE_AA, 4)
            return m.astype(F) / 255
        W = mask(p['water']); deep = cv2.distanceTransform((W > .5).astype(np.uint8), cv2.DIST_L2, 5) / px
        full = [(-5, -5), (s.w + 5, -5), (s.w + 5, s.h + 5), (-5, s.h + 5)]; s.area(full, water[0], up=0)
        lay = lambda m, c, up, cut=.5, least=6, **k: s.area([scissors(q, cut * px) / px for q in rings(m, .6) if cv2.contourArea(q[:, None]) > least * px * px], c, up=up, **k) if (m > .5).any() else None
        d = deep + noise(h, w, 34 * px, 4) * 2.4
        lay((W > .5) & (d < 26), water[1], .8, 1.2, 60); lay((W > .5) & (d < 9), water[2], .8, 1., 40)
        land = 1 - W; lay(land, ground, bank, .35, 3)
        e = p['heights']; e = cv2.resize(cv2.GaussianBlur(e, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC); inner = land > .5; tone = rgb(ground)
        for i, v in enumerate(np.arange(steps, float(e.max()), steps)):
            m = (e > v) & inner & (deep < .5)
            if m.sum() > 120 * px * px: lay(m, lighter(mix(tone, '#d9d6a8', min(.8, .16 * (i + 1))), .02 * i), 1.5, 1.4, 120)
        for k, c in (('sand', sand), ('park', park), ('wood', wood)):
            m = mask(p[k]) * land; lay(m, c, .5, .7, 8, drape=True)
        for f in p['rail']: s.line(f['line'], 1.5 * wide, rail, smooth=False, up=.3); s.line(f['line'], .5, lighter(rail, .45), smooth=False, up=0, dash=(1.2, 1.6)) if len(f['line']) > 1 else None
        R = sorted(p['road'], key=lambda f: f['wide'])
        for f in R:
            if len(f['line']) > 1: s.line(f['line'], max(.7, f['wide'] * p['scale']) * wide, road if f['wide'] > 3 else lighter(road, -.05), smooth=False, up=0 if f['wide'] < 5 else .15)
        for f in p['pier']:
            if 'rings' in f: s.area(f['rings'], pier, up=bank * .8)
            else: s.line(f['line'], max(1.6, 7 * p['scale']), pier, smooth=False, up=bank * .8, drape=True)
        B = np.zeros((h, w), np.uint8); col = np.zeros((h, w, 3), F); rf = [rgb(c) for c in roofs]; hue = noise(64, 64, 9, 8)
        for f in sorted(p['house'], key=lambda f: -f['area']):
            for q in f['rings'][:1]:
                c = q.mean(0); i, j = int(np.clip(c[1] / s.h * 63, 0, 63)), int(np.clip(c[0] / s.w * 63, 0, 63)); k = int(np.clip((hue[i, j] * .5 + .5) * len(rf) + r.normal() * 1.1, 0, len(rf) - 1)); one = np.zeros((h, w), np.uint8) if False else None
                x0, y0 = np.floor(q.min(0) * px).astype(int) - 1; x1, y1 = np.ceil(q.max(0) * px).astype(int) + 2; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
                if x1 <= x0 or y1 <= y0: continue
                m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((v * px - (x0, y0) - .5) * 16).astype(np.int32) for v in f['rings']], 255, cv2.LINE_AA, 4); on = m > 60; col[y0:y1, x0:x1][on] = rf[k] * r.uniform(.93, 1.05); B[y0:y1, x0:x1] = np.maximum(B[y0:y1, x0:x1], m)
        if B.any():
            s._houses(B.astype(F) / 255, col, storey, max(2.0, 5.5 * p['scale']))
        free = cv2.distanceTransform(((B < 60) & inner).astype(np.uint8), cv2.DIST_L2, 5) / px; g = np.maximum(mask(p['park']) * .5, mask(p['wood'])) * land
        for f in R:
            if len(f['line']) > 1: cv2.polylines(g, [np.int32(f['line'] * px)], False, 0, max(1, int(f['wide'] * p['scale'] * px + 3 * px)))
        ys, xs = np.nonzero((g > .3) & (free > 2.5)); n = int(len(ys) / px ** 2 / 170 * trees); got = []
        for i in r.permutation(len(ys))[:n * 6]:
            x, y = xs[i] / px, ys[i] / px; z = r.uniform(5, 9) * max(.75, p['scale'] * 1.6) * (.7 + .5 * g[ys[i], xs[i]])
            if len(got) < n and all((x - a) ** 2 + (y - b) ** 2 > (.42 * (z + k)) ** 2 for a, b, k in got): got.append((x, y, z)); s.tree('top', x, y, z, colours=[lighter(c, r.uniform(-.08, .08)) for c in s.TREES['round']], up=.7)
        if s.night:
            for f in R[::2]:
                if len(f['line']) > 1 and f['wide'] > 5: q = spaced(f['line'], 34); [s.lamp(a, b, 15, '#ffb75a', .55) for a, b in q[1::2]]

    def _houses(s, m, col, storey, half):
        """All roofs at once: every plan gets the hipped roof its outline asks for."""
        px = s.px; d = cv2.distanceTransform((m > .45).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE); e = np.minimum(d, half * px); g = cv2.GaussianBlur(e, (0, 0), max(.6, .28 * px))
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(g, cv2.CV_32F, 0, 1, scale=1 / 8); t = 1 + .27 * np.clip(-(gx * -s.lamp_at[0] + gy * -s.lamp_at[1]) * -1, -1, 1)
        s._lay(m, 0, 0, col, storey, None, True, t, False, e * .55)

    def church(s, x, y, l, angle=0, wall='#d9ccb2', roof='#7d868c', spire='#5c6a70', up=3):
        """A church from above, x, y its middle, the tower at the end towards angle."""
        a = math.radians(angle); c, d = math.cos(a), math.sin(a); q = lambda p: np.array([(x + (u * c - v * d) * l, y + (u * d + v * c) * l) for u, v in p], F)
        s.area(q([(-.42, -.17), (.24, -.17), (.24, .17), (-.42, .17)]), lighter(roof, .10), up=up, roof=l * .05); s.area(q([(-.14, -.27), (.04, -.27), (.04, .27), (-.14, .27)]), roof, up=1., roof=l * .09); s.area(q([(-.50, -.105), (.26, -.105), (.26, .105), (-.50, .105)]), roof, up=1.2, roof=l * .11)
        s.area(q([(.24, -.12), (.48, -.12), (.48, .12), (.24, .12)]), wall, up=3.2); s.area(q([(.265, -.095), (.455, -.095), (.455, .095), (.265, .095)]), spire, up=.6, roof=l * .10); s.area(q([(.35, -.012), (.37, -.012), (.37, .012), (.35, .012)]), '#e8c25a', up=1.5)


def scissors_open(points, slack):
    """An open line in few long runs."""
    v = cv2.approxPolyDP(np.asarray(points, F)[:, None], float(slack), False)[:, 0]
    return v if len(v) < 4 else curve(v, 3) if slack > 3 else v


# ------------------------------------------------------------------ true maps
def _var(b, i):
    r = k = 0
    while True:
        c = b[i]; i += 1; r |= (c & 127) << k; k += 7
        if c < 128:
            return r, i


def _msg(b):
    i = 0
    while i < len(b):
        k, i = _var(b, i); t = k & 7
        if t == 0: v, i = _var(b, i)
        elif t == 2: n, i = _var(b, i); v = b[i:i + n]; i += n
        else: n = 4 if t == 5 else 8; v = b[i:i + n]; i += n
        yield k >> 3, v


def _tile(z, x, y):
    """One tile of OpenStreetMap (OpenFreeMap): [(layer, properties, type, [rings in 0..1])]"""
    path = os.path.join(CACHE, 'map', f'{z}_{x}_{y}.pbf')
    if not os.path.exists(path):
        idx = world.fetch('https://tiles.openfreemap.org/planet', os.path.join(CACHE, 'map', 'planet.json')); world.fetch(json.load(open(idx))['tiles'][0].format(z=z, x=x, y=y), path)
    b = open(path, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; out = []
    for f, v in _msg(b):
        if f != 3: continue
        L = list(_msg(v)); name = next(w for k, w in L if k == 1).decode(); keys = [w.decode() for k, w in L if k == 3]; ext = next((w for k, w in L if k == 5), 4096); vals = []
        if name not in ('water', 'building', 'transportation', 'transportation_name', 'landcover', 'landuse', 'park', 'poi', 'water_name', 'waterway'): continue
        for k, w in L:
            if k == 4:
                for a, c in _msg(w): vals.append(c.decode() if a == 1 else struct.unpack('<f', c)[0] if a == 2 else struct.unpack('<d', c)[0] if a == 3 else c)
        for k, w in L:
            if k != 2: continue
            tags, typ, geo = {}, 0, b''
            for a, c in _msg(w):
                if a == 2:
                    i, t = 0, []
                    while i < len(c): q, i = _var(c, i); t.append(q)
                    tags = {keys[m]: vals[n] for m, n in zip(t[::2], t[1::2])}
                elif a == 3: typ = c
                elif a == 4: geo = c
            i = px = py = 0; R = []
            while i < len(geo):
                q, i = _var(geo, i); op, n = q & 7, q >> 3
                if op == 7: continue
                for _ in range(n):
                    dx, i = _var(geo, i); dy, i = _var(geo, i); px += (dx >> 1) ^ -(dx & 1); py += (dy >> 1) ^ -(dy & 1)
                    if op == 1: R.append([])
                    R[-1].append((px / ext, py / ext))
            out.append((name, tags, typ, [np.array(q) for q in R]))
    return out


WIDE = dict(motorway=16, trunk=13, primary=11, secondary=10, tertiary=9, minor=7, service=4, track=3, path=2.2, pedestrian=6, busway=6)


def route(p, *stops):
    """The shortest way on the true streets of a town_map from stop to stop, as a line of points."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    ids, P, a, b, c = {}, [], [], [], []
    def node(q):
        k = (round(float(q[0]) * 1.5), round(float(q[1]) * 1.5))
        if k not in ids: ids[k] = len(P); P.append(q)
        return ids[k]
    for f in p['road']:
        q = spaced(f['line'], 4) if len(f['line']) > 1 else []
        for u, v in zip(q[:-1], q[1:]): i, j = node(u), node(v); a.append(i); b.append(j); c.append(float(np.hypot(*(u - v))) + .01)
    P = np.array(P); G = coo_matrix((c, (a, b)), (len(P),) * 2).tocsr(); out = []
    ij = cKDTree(P).query_pairs(2.6, output_type='ndarray'); G = G + coo_matrix((np.hypot(*(P[ij[:, 0]] - P[ij[:, 1]]).T) * 1.6 + .5, ij.T), G.shape).tocsr()      # streets that end beside one another meet
    S = [int(np.hypot(*(P - F(q)).T).argmin()) for q in stops]
    for i, j in zip(S[:-1], S[1:]):
        _, pre = dijkstra(G, directed=False, indices=i, return_predecessors=True); k, w = j, [P[j]]
        while pre[k] >= 0: k = pre[k]; w.append(P[k])
        out += w[::-1]
    return scissors_open(np.array(out), .8)


def turned(points, x, y, angle=0, size=1.):
    """Points about 0, 0 brought to x, y, turned (clockwise) and scaled."""
    t = math.radians(angle); return np.asarray(points, F) @ F([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) * size + F([x, y])


def oval(x, y, a, b=None, n=72):
    """A circle or ellipse as points."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.stack([x + np.cos(t) * a, y + np.sin(t) * (b or a)], 1).astype(F)


def town_map(lat, lon, metres, w=390, h=844, turn=0):
    """The true map around a place for a picture w x h points: metres across its width, turned by `turn` degrees. A dict of layers in points:
    water, park, wood, sand, house (rings, area, height), road, rail, pier (line, wide, name), places (x, y, name, kind), heights (picture), scale (points per metre), at(lat, lon)."""
    z = 14; n = 2 ** z; U = lambda la, lo: F([(lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n]).astype(np.float64) if False else np.array([(lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n])
    c0 = U(lat, lon); m = 40075016.7 * math.cos(math.radians(lat)) / n; K = w / metres; t = math.radians(turn); M = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) * m * K
    to = lambda p: ((np.atleast_2d(p) - c0) @ M + (w / 2, h / 2)); back = np.linalg.inv(M); cor = np.array([((a, b) - np.array([w / 2, h / 2])) @ back + c0 for a in (-20, w + 20) for b in (-20, h + 20)])
    out = dict(water=[], park=[], wood=[], sand=[], house=[], road=[], rail=[], pier=[], places=[], scale=K, at=lambda la, lo: to(U(la, lo))[0])
    for X in range(int(cor[:, 0].min()), int(cor[:, 0].max()) + 1):
        for Y in range(int(cor[:, 1].min()), int(cor[:, 1].max()) + 1):
            for name, tag, typ, R in _tile(z, X, Y):
                q = [to(r + (X, Y)).astype(F) for r in R]; A = np.concatenate(q)
                if A[:, 0].max() < -30 or A[:, 1].max() < -30 or A[:, 0].min() > w + 30 or A[:, 1].min() > h + 30: continue
                k, sub = tag.get('class', ''), tag.get('subclass', '')
                if typ == 1:
                    if name in ('poi', 'water_name') and tag.get('name'): out['places'].append((float(q[0][0, 0]), float(q[0][0, 1]), tag['name'], sub or k))
                elif typ == 3:
                    if name == 'building':            # one feature may hold many houses: an outer ring and the holes that follow it
                        sg = lambda r: cv2.contourArea(r[:, None], True); first = np.sign(sg(q[0])) if len(q) else 1; g = []
                        for r in q:
                            if np.sign(sg(r)) == first or not g: g.append([r])
                            else: g[-1].append(r)
                        out['house'] += [dict(rings=r, area=abs(sg(r[0])) / K ** 2, height=tag.get('render_height', 6)) for r in g if abs(sg(r[0])) / K ** 2 > 12]
                    elif name == 'water': out['water'].append(dict(rings=q))
                    elif name == 'transportation' and k == 'pier': out['pier'].append(dict(rings=q))
                    elif name == 'landcover' and k in ('sand',): out['sand'].append(dict(rings=q))
                    elif name == 'landcover' and k in ('wood',): out['wood'].append(dict(rings=q))
                    elif (name == 'landcover' and k == 'grass') or (name == 'landuse' and k in ('cemetery', 'pitch', 'park')): out['park'].append(dict(rings=q))
                elif typ == 2 and name == 'transportation':
                    for r in q: out['pier' if k == 'pier' else 'rail' if k in ('rail', 'transit') else 'road'].append(dict(line=r, wide=WIDE.get(sub if sub == 'pedestrian' else k, 0), name='')) if k in WIDE or k in ('pier', 'rail', 'transit') else None
                elif typ == 2 and name == 'transportation_name' and tag.get('name'): out.setdefault('names', []).append((q[0], tag['name'], k))
    H, W = int(h / 4), int(w / 4); yy, xx = np.mgrid[:H, :W].astype(np.float64) * 4 + 2; g = (np.stack([xx, yy], 2) - (w / 2, h / 2)) @ back + c0; out['heights'] = world._heights(13, g[..., 0] * 128, g[..., 1] * 128, 1.)[0]
    return out


def _sheet(folder, px=1):
    """Everything in this file on three small pictures."""
    os.makedirs(folder, exist_ok=True); t0 = time.time()
    import people
    s = Sheet(780, 1010, px=px, night=False); s.sky(250); s.cloud(150, 96, 180); s.cloud(520, 70, 140); s.moon(735, 40, 16)
    s.hills(world.panorama(46.6988, 12.0846, 140, 215), 0, 780, 250, n=4, faces=3, snow=2300)
    s.woods(0, 330, 262, 40); s.house(560, 262, 70, 34); s.house(650, 262, 34, 40, kind='gable', windows=(1, 2), wall='#e8dcc0'); s.ground([(0, 255), (300, 262), (780, 258)], '#8fae6a')
    s.mirror(275, 400, tint=['#2f8f95', '#7cc4b8']); s.glints(300, 400, '#bfe3da', n=30); s.boat(330, 345, 110, view='side'); s.bird('duck', 110, 340, 40); s.bird('swan', 205, 350, 60); s.bird('gull', 430, 50, 60); s.bird('swallow', 330, 60, 50)
    s.area([(-9, 400), (790, 400), (790, 1020), (-9, 1020)], '#eadfca', up=2)
    for i, k in enumerate(('spruce', 'larch', 'pine', 'round', 'birch', 'poplar', 'palm', 'bare', 'bush')): s.tree(k, 45 + i * 86, 560, 140 if k != 'bush' else 60); s.words(k, 'Inter', 11, 45 + i * 86, 578, '#23424a', 'middle')
    s.tree('top', 740, 440, 50)
    for i, k in enumerate(('simple', 'lance', 'heart', 'round', 'oak', 'maple', 'fern', 'frond')): s.leaf(k, 30 + i * 82, 690, 84, -60); s.words(k, 'Inter', 11, 50 + i * 82, 708, '#23424a', 'middle')
    for i, k in enumerate(('plain', 'vein', 'bands', 'spots')): s.stone(60 + i * 100, 760, 84, ('#76898c', '#5f7480', '#b98c78', '#a7a9a6')[i], k)
    s.bird('perched', 455, 790, 60); s.boat(530, 760, 90, -20); s.boat(620, 765, 100, -60, kind='cabin'); s.boat(710, 770, 130, -80, kind='sail')
    s.stones([(0, 830), (400, 840), (780, 835)], 1020, keep=[(620, 920, 90, 50)]); s.reeds(20, 110, 940, 130); s.grass(130, 230, 940, 40); s.church(620, 920, 90, -30)
    for i, k in enumerate(('brick', 'stone', 'boards', 'planks', 'tiles')): s.wall([(330 + i * 38, 850), (364 + i * 38, 850), (364 + i * 38, 900), (330 + i * 38, 900)], ('#a9583f', '#b7ae9e', '#a4452f', '#a9764c', '#7f7a78')[i], k, 5)
    s.person(people.figure('walk', x=270, y=985, h=130, clothes={'coat': '#c98a34', 'trousers': '#46597a'}, hair='bob', build='woman'))
    s.after(s.piece(lambda q: q.tree('round', 40, 74, 70), 80, 80), 330, 910, 70, sheets=4); s.words('Cut paper', ('Fraunces', 700), 44, 720, 996, '#c4502f', 'right', back='#fbf5e8'); s.words('small words lie flat', 'Inter', 12, 480, 955, '#23424a', 'middle', strip='#fbf5e8'); s.save(os.path.join(folder, 'things.png'))
    m = town_map(43.5081, 16.4402, 520, 390, 420)
    for n in (False, True): s = Sheet(390, 420, px=px, night=n); s.town(m); s.words('Split', ('Fraunces', 700), 46, 20, 400, '#fbf3df', back='#23486a'); s.save(os.path.join(folder, 'town-night.png' if n else 'town.png'))
    print(f'all in {folder}, {time.time() - t0:.1f} s')


if __name__ == '__main__':
    _sheet(sys.argv[1] if len(sys.argv) > 1 else os.path.join(CACHE, 'card-sheet'))
