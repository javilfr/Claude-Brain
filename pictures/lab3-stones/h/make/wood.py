"""wood.py: a colour woodblock print of the shin-hanga kind (Hiroshi Yoshida, Kawase Hasui): flat blocks of clear colour,
each rubbed by hand, so that it is a little uneven and shades off along one side (bokashi); over them one key block of dark
line that swells on the shaded side of a thing and breaks off in the light. Points of the screen, y down.

  s = Sheet(390, 844, px=1)
  s.block(shape, colour, rub=.5, grain=0)      a large surface; colour '#hex' or f(x, y) -> (h, w, 3)
  s.fill(shape, colour)  s.ink(points, w0, w1, mid)  s.rim(shape, w)     small things: flat colour, a cut line, an outline
  s.words(text, fontpath, size, x, y, colour, align)   s.person(parts)   s.mirror(y0, y1, ...)   s.save(path)
"""
import sys, os, math
LOOK = os.environ.get('LOOK', 'WORK/wt-studio/kits/look')
sys.path.insert(0, LOOK + '/hands'); sys.dont_write_bytecode = True
import numpy as np, cv2, skia
from world import rgb, mix, curve, ribbon, noise, panorama, sun, font, cutout, to_lab, from_lab
cv2.setNumThreads(1)
INK = '#1d2238'

def sm(a, b, x):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def tone(c, k):
    """lighter and warmer (k > 0), darker and bluer (k < 0), never greyer"""
    q = to_lab(rgb(c)).copy()
    if k > 0: q[..., 0] += (1 - q[..., 0]) * k; q[..., 1:] *= 1 - .35 * k; q[..., 2] += .025 * k
    else: q[..., 0] *= 1 + .75 * k; q[..., 1:] *= 1 + .25 * k; q[..., 2] += .035 * k
    return np.clip(from_lab(q), 0, 1).astype(np.float32)
def c4(c, a=1.0):
    r = np.clip(rgb(c), 0, 1); return skia.Color4f(float(r[0]), float(r[1]), float(r[2]), float(a))
def many(shape):
    if isinstance(shape, skia.Path): return shape
    first = shape[0]
    return shape if (not np.isscalar(first[0]) and np.ndim(first[0]) >= 1) else [shape]
def path(shape):
    if isinstance(shape, skia.Path): return shape
    p = skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd if len(many(shape)) > 1 else skia.PathFillType.kWinding)
    for q in many(shape):
        q = np.asarray(q, np.float32)
        if len(q) > 2: p.addPoly([skia.Point(float(x), float(y)) for x, y in q], True)
    return p
def box(x, y, w, h): return np.float32([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
def lump(x, y, a, b, rnd, rough=.12, n=26, turn=0., power=2.3):
    """a worn stone: no circle, no ellipse, broad at one end"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = 1 + sum(rough / k ** 1.1 * rnd.uniform(-.9, .9) * np.cos(k * t + rnd.uniform(0, 6.3)) for k in (1, 2, 3, 4, 5))
    c, s_ = np.cos(t), np.sin(t); q = (np.abs(c) ** power + np.abs(s_) ** power) ** (-1 / power) * r
    u, v = a * q * c, b * q * s_
    return np.stack([x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)], 1).astype(np.float32)

class Sheet:
    def __init__(s, w, h, px=1, seed=1, ground='#efe4cb', light=(.8, -.6), clear=False):
        s.w, s.h, s.px, s.seed, s.light = w, h, px, seed, np.float32(light) / np.hypot(*light)
        s.W, s.H = int(round(w * px)), int(round(h * px))
        s.a = np.zeros((s.H, s.W, 4), np.uint8)
        if not clear: s.a[..., :3] = np.uint8(rgb(ground) * 255); s.a[..., 3] = 255
        s.surface = skia.Surface(s.a, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        s.c = s.surface.getCanvas(); s.c.scale(px, px); s.n = 0
        s.X, s.Y = np.meshgrid((np.arange(s.W) + .5) / px, (np.arange(s.H) + .5) / px); s.X = s.X.astype(np.float32); s.Y = s.Y.astype(np.float32)
    def rnd(s, seed=None):
        s.n += 1; return np.random.default_rng([s.seed, s.n if seed is None else 90000 + int(seed)])
    def noise(s, scale, seed=0, octaves=1):
        k = np.maximum(np.asarray(scale, float) * s.px, 1.01)
        return noise(s.H, s.W, tuple(k) if np.ndim(k) else float(k), seed, octaves)
    # ---- blocks
    def mask(s, shape, soft=0):
        if isinstance(shape, np.ndarray) and shape.ndim == 2 and shape.shape == (s.H, s.W): return shape.astype(np.float32)
        b = np.zeros((s.H, s.W, 4), np.uint8); u = skia.Surface(b, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        c = u.getCanvas(); c.scale(s.px, s.px); c.drawPath(path(shape), skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)); u.flushAndSubmit()
        m = b[..., 3].astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), soft * s.px) if soft else m
    def get(s): s.surface.flushAndSubmit(); return s.a[..., :3].astype(np.float32) / 255
    def put(s, m, C):
        """colours C (h, w, 3) where the mask m says"""
        s.surface.flushAndSubmit(); m = m[..., None]; a = s.a.astype(np.float32) / 255
        a[..., :3] = a[..., :3] * (1 - m) + C * m; a[..., 3:] = a[..., 3:] * (1 - m) + m
        s.a[...] = np.uint8(np.clip(a, 0, 1) * 255 + .5); s.surface.notifyContentWillChange(skia.Surface.kRetain_ContentChangeMode) if hasattr(s.surface, 'notifyContentWillChange') else None
    def rubbed(s, C, rub=.5, grain=0., seed=None):
        """how the baren leaves a colour: soft patches, fine specks where the paper drinks less, and the wood's own lines"""
        s.n += 1; k = s.n * 7 if seed is None else seed
        L = .020 * s.noise((26, 60), k, 2) + .013 * s.noise(1.1, k + 1) + .010 * s.noise(3.2, k + 2)
        sp = np.clip(s.noise(1.0, k + 3) - 1.6, 0, 1) * .05
        if grain:
            g = s.noise((240, 900), k + 4, 2) * 46 + s.Y / 2.3 + 1.6 * s.noise((60, 300), k + 5)
            L = L + grain * .016 * np.sin(g * 2.1) * (.6 + .5 * s.noise((40, 260), k + 6))
        q = to_lab(np.clip(C, 0, 1).astype(np.float32)); q = np.array(q, np.float32); q[..., 0] += (L + sp) * rub
        return np.clip(from_lab(q), 0, 1)
    def colour(s, c):
        if callable(c): return c(s.X, s.Y).astype(np.float32)
        c = np.asarray(rgb(c) if isinstance(c, (str, tuple)) else c, np.float32)
        return np.broadcast_to(c, (s.H, s.W, 3)).astype(np.float32)
    def block(s, shape, colour, rub=.5, grain=0., soft=0, op=1.0, seed=None):
        m = s.mask(shape, soft) * op; s.put(m, s.rubbed(s.colour(colour), rub, grain, seed))
    def fill(s, shape, colour, op=1.0): s.c.drawPath(path(shape), skia.Paint(AntiAlias=True, Color4f=c4(colour, op)))
    def shade(s, shape, c0, c1, p0, p1, op=1.0):
        """bokashi on a small thing: from c0 at p0 to c1 at p1"""
        a, b = c4(c0, op), c4(c1, op)
        sh = skia.GradientShader.MakeLinear([skia.Point(*map(float, p0)), skia.Point(*map(float, p1))], [a.toColor(), b.toColor()])
        s.c.drawPath(path(shape), skia.Paint(AntiAlias=True, Shader=sh))
    def clip(s, shape): s.c.save(); s.c.clipPath(path(shape), skia.ClipOp.kIntersect, True)
    def free(s): s.c.restore()
    # ---- key block
    def ink(s, pts, w0=1., w1=None, mid=None, colour=INK, op=1.0, smooth=True, wob=.18):
        p = np.asarray(pts, np.float32)
        if len(p) < 2: return
        if smooth and len(p) > 2: p = curve(p, 6)
        w1 = w0 * .25 if w1 is None else w1; r = s.rnd()
        n = len(p); t = np.linspace(0, 1, n); w = np.interp(t, [0, .5, 1], [w0, (w0 + w1) / 2 if mid is None else mid, w1])
        w = w * (1 + wob * np.interp(t, np.linspace(0, 1, 9), r.normal(0, 1, 9))); w = np.maximum(w, .12) / 2
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1)
        s.fill(np.concatenate([p + nn * w[:, None], (p - nn * w[:, None])[::-1]]), colour, op)
    def rim(s, shape, w=1., colour=INK, op=1.0, light=None, lost=.35):
        """outline that swells on the side away from the light and grows thin, even breaks, towards it"""
        L = s.light if light is None else np.float32(light); r = s.rnd()
        for q in many(shape):
            q = np.asarray(q, np.float32)
            if len(q) < 3: continue
            step = max(.8, np.ptp(q, 0).max() / 160); e = np.roll(q, -1, 0) - q; k = np.maximum(1, np.ceil(np.linalg.norm(e, axis=1) / step / 2)).astype(int)
            if k.max() > 1: q = np.concatenate([q[i] + e[i] * (np.arange(k[i])[:, None] / k[i]) for i in range(len(q))])
            area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
            d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
            nn = np.stack([d[:, 1], -d[:, 0]], 1) * (1 if area > 0 else -1)         # outwards
            f = nn @ L; n = len(q)
            z = np.interp(np.arange(n), np.linspace(0, n, 14), np.r_[(u := r.normal(0, .2, 13)), u[0]])
            ww = w * np.clip(.62 - lost * f + z, .1, 1.3)
            s.c.drawPath(path([q + nn * (ww * .35)[:, None], q - nn * (ww * .65)[:, None]]), skia.Paint(AntiAlias=True, Color4f=c4(colour, op)))
    # ---- letters and people
    def words(s, text, fp, size, x, y, colour, align='left', track=0., rough=0., shadow=None, wght=None):
        tf = skia.Typeface.MakeFromFile(fp); f = skia.Font(tf, size); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); f.setEdging(skia.Font.Edging.kAntiAlias)
        g = f.textToGlyphs(text); ws = f.getWidths(g); W = sum(ws) + track * (len(g) - 1)
        x0 = x - W / 2 if align == 'middle' else x - W if align == 'right' else x
        P = skia.Path(); cx = x0
        for q, w in zip(g, ws):
            p = f.getPath(q)
            if p: P.addPath(p, skia.Matrix.Translate(cx, y))
            cx += w + track
        if shadow: s.c.save(); s.c.translate(*shadow[:2]); s.fill(P, shadow[2]); s.c.restore()
        s.fill(P, colour) if not callable(colour) else s.block(P, colour, rub=.8, grain=1.)
        return x0, W
    def person(s, parts, w=.9, over=None):
        """over: (colour, function of one part) draws a pattern into the cloth of that colour, before its shade and lines"""
        for p in parts:
            o, c = np.float32(p['outline']), p['colour']
            if len(o) < 3: continue
            if 'cheek' in p.get('name', ''): s.fill(o, c, .35); continue
            s.fill(o, c); over and over(p); skin = any(k in p.get('name', '') for k in ('face', 'hand', 'skin', 'neck', 'ear', 'head'))
            if p.get('shade') is not None and len(p['shade']) > 2:
                s.clip(o); s.fill(p['shade'], tone(c, -.22 if skin else -.36)); s.free()
            size = float(np.linalg.norm(np.ptp(o, 0))); k = min(1., .3 + size / 80)
            if size > 4: s.rim(o, w * k, lost=.3)
            for l in p.get('lines') or []:
                if len(l) > 1: s.ink(l, .55 * k + .12, .15, .75 * k, op=.85)
    # ---- the finished print
    def pull(s, paper=.016):
        a = s.get(); f = 1 + paper * (.7 * noise(s.H, s.W, (.9 * s.px, 3.2 * s.px), 77) + .5 * noise(s.H, s.W, (2.4 * s.px, .8 * s.px), 78))
        return np.uint8(np.clip(a * f[..., None], 0, 1) * 255 + .5)
    def save(s, p): cv2.imwrite(p, cv2.cvtColor(s.pull(), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]) ; print(p)
