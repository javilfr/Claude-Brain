"""light.py: the real thing under a lamp. What people own is built from its true measures, lit by one light and computed (Blender's Cycles). Look at watch and camera catalogues, at old still lifes, at a table by a window at five in the afternoon.

MADE FOR  watches, cameras, lenses, pens, coins, cards, chips, tools, keys, books, glass, leather, metal, cloth, wood: on a table, in a drawer, on a shelf. Whoever owns such things sees at once whether it is exactly that one: measure it on its photograph.
SPOILS  landscapes, plants, animals, people: the other hands do those. What grew or was worn by the sea, a stone, a shell, has no measures: photo() lays its cut-out photograph into the same light.
FETCHES  Blender's module with the first call, once: 400 MB, about two minutes.

A SMALL PICTURE
    from light import *
    s = Sheet(390, 300, px=2, wide=240, pitch=62)            # 240 mm of table across the screen, seen from 62 degrees above
    s.ground('linen', '#2f666c'); s.window('left')            # by day; at night s.lamp(-170, 150, 300)
    s.slab(92, 128, 11, r=3, stuff='leather', colour='#7a3e22', at=(-52, 6), turn=-9)
    s.turned([(0, 120), (3.4, 120), (3.4, 14), (.5, 1), (0, 0)], 'enamel', '#e0a21e', z=3.6, at=(-105, -62), lean=(0, 90), turn=8)
    def dial(p):
        p.disc(0, 0, 18, '#f4efe2'); p.ticks(60, 15.4, 16.6, .22, '#1d2030'); p.ticks(12, 13.6, 16.6, .7, '#1d2030')
        p.text('ALBATROS', 0, -6.4, 2.1, '#1d2030', 'Jost', 600, track=.25)
    s.turned([(18.2, 7.4), (18.6, 9.6), (20, 9.2), (20.4, 7), (20.4, 2.5), (18, 0), (0, 0)], 'steel', at=(56, 8))
    s.slab(36.4, 36.4, .4, r=18.2, top=dial, at=(56, 8), z=7)
    s.cut([(-.8, -3), (.8, -3), (.35, 14.5), (-.35, 14.5)], .3, 'steel', at=(56, 8), z=8, turn=-62)
    s.turned(dome(18.4, 1.6), 'clear', at=(56, 8), z=9.2)
    s.save('small.png')                                       # px=1 answers in seconds and shows light and masses rightly

MILLIMETRES of the table: (0, 0) the middle of the screen, x right, y away from him, z up. s.at(x, y, z=0) gives the place under a point of the screen, s.see(x, y, z) the point of a place.
Sheet(w, h, px, wide, pitch, far, look, seed)  pitch: 90 straight down, 68 a table, 8 a shelf; far: how far the eye is (900; small = steep perspective); look: the place in the middle of the screen

GROUND AND LIGHT
ground(kind, colour, draw, up)  felt linen wood leather paper slate metal; draw(p): what is printed on it, in its own cloth
wall(y, kind, colour, draw)  behind a shelf          window(side, height, power, colour, panes, wide, soft)  the sun through a window: its panes lie on the table, its bars throw shadows
lamp(x, y, z, size, power, colour, aim)  one lamp; small = hard shadows          room(colour, power)  what fills the shadows and what metal and glass mirror; a window stands in it

BODIES  all take at=(x, y), z, turn (degrees, against the clock), lean=(towards him, to the right), size; each gives itself back
slab(w, h, t, r, top, stuff, colour, bend)  flat with round corners: card, book, phone, plate; top: colour, draw(p), array or picture; bend: how far its ends lift
box(w, d, h, stuff, colour, bevel)          turned(profile, stuff, colour, top, knurl=(count, depth, z0, z1))  [(radius, height), ...] from the middle of the top outwards and down: case, bezel, lens, knob, cup, coin, pen
tube(points, r, stuff, colour, closed, flat=(width, thick), across)  wire, spring, cord, handle; flat: a strap, across: the way its width lies, (1, 0, 0)
cut(shape, t, stuff, colour, holes, bevel)  sawn from sheet: hands of a watch, keys, gears     letters(words, t, stuff, colour, size, font, weight, track)  letters as bodies
relief(height, w, h, deep, stuff, colour)  an array 0..1 becomes a coin, a cover, an engraving     photo(path, w, thick, round)  a cut-out photograph as a body with its own shadow
together(things, at...)  one thing out of many, placed as one          again(thing, at...)  the same once more
STUFF  felt linen velvet leather paper card wood plastic rubber bakelite enamel steel brushed brass gold bronze silver ivory stone glass (thick: lenses) clear (thin: crystal, acrylic) glow

FACES  draw(p) gets a pen in millimetres, (0, 0) the middle of the thing, y down
p.line(points, width, ink)  p.fill(points, ink)  p.disc(x, y, r, ink, width)  p.rect(x, y, w, h, ink, r, width)  p.ticks(n, r0, r1, width, ink, start, but)  p.picture(path or array, x, y, w)
p.text(words, x, y, size, ink, font, weight, italic, align, track, turn)     p.arc(words, r, middle, size, ink, font, weight, track)  letters along a circle, middle in degrees: 90 below, read from outside; -90 on top

OUT
save(path, samples, without=[...])  the picture; without: what will move is left out: that is the ground          piece(path, thing, without=[...])  the smallest clear picture that laid on this ground gives the thing with its shadow and its mirror image

MEASURES
px=1 and 12 samples: 5 to 15 seconds; px=3 and 48: one to three minutes, in the background. A real thing has edges: bevel .3 to 1; steel lies in a room, or it is grey. Small print is drawn, never left out: minute track, serial number, stitches (tube, 2.6 mm long, 3.4 apart). Hands and indices stand .3 to .5 over the dial, so that they throw their shadow. Two lights at most: one that makes the shadow, one that fills it.

WHAT LOOKS WRONG, AND WHY
Toy: edges without bevel, everything new and straight. Turn things by some degrees, let two touch, let one lie half under another.
Floating: z forgotten; a thing that leans on another needs its true height.
Grey metal: nothing to mirror: room(), and a light thing beside it.
Burnt white: power down to .7; paper is '#efe9db', not '#ffffff'.
Not his: a general watch. Count the indices, look at the crown guards, the lugs, the colour of the date.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from need import need
need(bpy='bpy', skia='skia-python', cv2='opencv-python-headless')
import bpy, bmesh, cv2, numpy as np, skia
from mathutils import Matrix, Vector
from world import font as _font, noise

U = .1                                                       # one unit of Blender is a centimetre
STUFF = dict(  # colour, rough, metal, coat, specular, sheen, grain (size mm, depth mm), unevenness of the shine
    felt=('#1f5a3c', .92, 0, 0, .18, .25, None, 0), linen=('#cfc6b2', .9, 0, 0, .15, .2, None, 0), velvet=('#3a1626', .95, 0, 0, .1, .9, (.5, .05), 0),
    leather=('#8c4a24', .42, 0, .1, .5, 0, (1.1, .10), .16), paper=('#efe9db', .8, 0, 0, .16, 0, (.7, .012), 0), card=('#f3efe4', .6, 0, 0, .18, 0, None, 0),
    wood=('#9a6a3c', .5, 0, .12, .4, 0, (.8, .02), .1), plastic=('#1a191f', .34, 0, 0, .5, 0, (1.2, .03), .06), rubber=('#1c1c1e', .72, 0, 0, .3, 0, (.6, .03), .05),
    bakelite=('#2a130c', .2, 0, .35, .5, 0, None, .05), enamel=('#c8452b', .16, 0, .6, .5, 0, None, .04), steel=('#cdcbc6', .13, 1, 0, .5, 0, None, .07),
    brushed=('#bdbab4', .33, 1, 0, .5, 0, None, .08), brass=('#c9a052', .2, 1, 0, .5, 0, None, .12), gold=('#e4b45a', .15, 1, 0, .5, 0, None, .06), bronze=('#8d5c36', .36, 1, 0, .5, 0, (1.6, .02), .2),
    silver=('#e2dfd8', .14, 1, 0, .5, 0, None, .1), ivory=('#efe4c9', .3, 0, .2, .5, 0, None, .05), stone=('#8b8880', .7, 0, 0, .3, 0, (1.8, .16), .1), glow=('#ffe2a8', 1, 0, 0, 0, 0, None, 0))


def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def hexa(c): return '#%02x%02x%02x' % tuple(int(np.clip(q + .5, 0, 255)) for q in c)
def dome(r, high, n=14, edge=0.):
    """the outline of a domed glass or a button: `high` over its rim"""
    R = (r * r + high * high) / (2 * high); a = math.asin(min(1, r / R))
    return [(R * math.sin(a * i / n), high - R + R * math.cos(a * i / n) + edge) for i in range(n + 1)] + ([(r, 0)] if edge else [])


def _colour(h, a=1.): c = rgb(h); return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(round(255 * a)))


class Pen:
    """draws flat, in millimetres, on what will lie on a thing"""
    _faces = {}

    def __init__(s, w, h, px, ground=None, middle=(0, 0)):
        s.w, s.h, s.px = w, h, px; s.a = np.zeros((max(2, round(h * px)), max(2, round(w * px)), 4), np.uint8)
        s.sf = skia.Surface(s.a, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType); s.c = s.sf.getCanvas()
        if ground: s.c.drawColor(_colour(ground))
        s.c.scale(px, px); s.c.translate(w / 2 - middle[0], h / 2 - middle[1])

    def _p(s, ink, width=None, alpha=1., blur=0, dash=None):
        p = skia.Paint(AntiAlias=True, Color=_colour(ink, alpha))
        if width: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(width); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kButt_Cap if dash else skia.Paint.kRound_Cap)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
        return p

    @staticmethod
    def _path(points, close):
        q = skia.Path(); q.addPoly([skia.Point(float(a), float(b)) for a, b in points], close); return q

    def line(s, points, width, ink, alpha=1., close=False, dash=None, blur=0): s.c.drawPath(s._path(points, close), s._p(ink, width, alpha, blur, dash))
    def fill(s, points, ink, alpha=1., blur=0): s.c.drawPath(s._path(points, True), s._p(ink, None, alpha, blur))
    def disc(s, x, y, r, ink, width=None, alpha=1., blur=0): s.c.drawCircle(x, y, r, s._p(ink, width, alpha, blur))
    def rect(s, x, y, w, h, ink, r=0, width=None, alpha=1., turn=0):
        s.c.save(); s.c.translate(x + w / 2, y + h / 2); s.c.rotate(turn); s.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), r, r), s._p(ink, width, alpha)); s.c.restore()

    def ticks(s, n, r0, r1, width, ink, start=0, but=(), x=0, y=0):
        for i in range(n):
            if i in but: continue
            a = math.radians(start + 360 * i / n - 90); s.c.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), _butt(s._p(ink, width)))

    def _type(s, font, weight, italic, size, wide=1.):
        k = (font, weight, italic)
        if k not in s._faces: s._faces[k] = skia.Typeface.MakeFromFile(str(_font(font, weight, italic)))
        f = skia.Font(s._faces[k], size); f.setScaleX(wide); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f

    def width(s, words, size, font='Besley', weight=600, italic=False, track=0, wide=1.):
        f = s._type(font, weight, italic, size, wide); return sum(f.measureText(ch) + track for ch in words) - track

    def text(s, words, x, y, size, ink, font='Besley', weight=600, italic=False, align='m', track=0, turn=0, alpha=1., wide=1.):
        """y: the line the letters stand on"""
        f = s._type(font, weight, italic, size, wide); p = s._p(ink, None, alpha); s.c.save(); s.c.translate(x, y); s.c.rotate(turn)
        at = -{'l': 0, 'm': .5, 'r': 1}[align[0]] * (sum(f.measureText(ch) + track for ch in words) - track)
        for ch in words: s.c.drawString(ch, at, 0, f, p); at += f.measureText(ch) + track
        s.c.restore()

    def arc(s, words, r, middle, size, ink, font='Besley', weight=600, italic=False, track=0, x=0, y=0, alpha=1., wide=1.):
        f = s._type(font, weight, italic, size, wide); p = s._p(ink, None, alpha); below = math.sin(math.radians(middle)) > 0; way = -1 if below else 1
        at = math.radians(middle) - way * (sum(f.measureText(ch) + track for ch in words) - track) / 2 / r
        for ch in words:
            cw = f.measureText(ch); at += way * cw / 2 / r; s.c.save(); s.c.translate(x + r * math.cos(at), y + r * math.sin(at)); s.c.rotate(math.degrees(at) + (-90 if below else 90)); s.c.drawString(ch, -cw / 2, 0, f, p); s.c.restore(); at += way * (cw / 2 + track) / r

    def picture(s, what, x, y, w, turn=0):
        a = _read(what); h = w * a.shape[0] / a.shape[1]; s.c.save(); s.c.translate(x + w / 2, y + h / 2); s.c.rotate(turn)
        s.c.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); s.c.restore()

    def done(s):
        s.sf.flushAndSubmit(); q = s.a.astype(np.float32); al = q[..., 3:] / 255; q[..., :3] = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-4), 0); return np.clip(q + .5, 0, 255).astype(np.uint8)


def _butt(p): p.setStrokeCap(skia.Paint.kButt_Cap); return p


def _read(what):
    """a picture as RGBA"""
    if isinstance(what, np.ndarray): a = what
    else:
        a = cv2.imread(str(what), cv2.IMREAD_UNCHANGED)
        if a is None: raise SystemExit(f'light.py: no picture at {what}')
        a = cv2.cvtColor(a, cv2.COLOR_GRAY2RGBA if a.ndim == 2 else cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGBA)
    return a if a.ndim == 3 and a.shape[2] == 4 else np.dstack([a if a.ndim == 3 else np.repeat(a[..., None], 3, 2), np.full(a.shape[:2], 255, np.uint8)])


# the grounds: (colour 0..255, height 0..1), h x w pixels at `d` pixels to the millimetre
def _strokes(h, w, d, seed, ways, long):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for ang, am in ways:
        L = max(3, int(d * long)) | 1; k = np.zeros((L, L), np.float32); q = math.radians(ang); c, e = math.cos(q) * L / 2, math.sin(q) * L / 2
        cv2.line(k, (round(L / 2 - c), round(L / 2 + e)), (round(L / 2 + c), round(L / 2 - e)), 1, 1); f = cv2.filter2D(r.normal(size=(h, w)).astype(np.float32), -1, k / k.sum()); out += am * f / f.std()
    return out / out.std()


def _felt(h, w, d, c, seed): F = _strokes(h, w, d, seed, ((8, 1), (98, .9), (52, .7), (-37, .7)), 1.2); return c * (1 + .05 * F + .045 * noise(h, w, d * 38, seed + 1, 3))[..., None], F * .12 + .5, .4
def _linen(h, w, d, c, seed):
    step = max(.62, 3.2 / d); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / d; a, b = noise(h, w, (d * 2, d * 26), seed, 2), noise(h, w, (d * 26, d * 2), seed + 1, 2)
    u, v = xx / step + .16 * b, yy / step + .16 * a; over = (np.floor(u) + np.floor(v)) % 2; warp, weft = np.abs(np.sin(np.pi * u)) ** .7, np.abs(np.sin(np.pi * v)) ** .7
    H = np.where(over > 0, warp * (.72 + .28 * weft), weft * (.72 + .28 * warp)); t = np.where(over > 0, b, a)
    return c * (.80 + .24 * H + .05 * t + .035 * noise(h, w, d * 45, seed + 2, 3))[..., None], H, .55


def _wood(h, w, d, c, seed, plank=0):
    r = np.random.default_rng(seed); yy = np.arange(h, dtype=np.float32)[:, None] / d; g = noise(h, w, (d * 9, d * 170), seed, 2); u = yy / 4.4 + 2.6 * g; ring = (u - np.floor(u)) ** 2.4
    fine = noise(h, w, (d * .28, d * 9), seed + 1, 3); por = np.clip(noise(h, w, (d * .22, d * 3.4), seed + 2, 2) - 1.25, 0, 1); V = 1 + .10 * fine - .30 * ring + .06 * noise(h, w, (d * 16, d * 90), seed + 3, 2) - .5 * por
    H = .6 + .1 * fine - .9 * por; col = c * V[..., None] ** np.array([.85, 1., 1.25], np.float32)
    if plank:
        k = np.floor(yy / plank).astype(int); shade = r.normal(1, .06, k.max() + 1).astype(np.float32)[k]; gap = np.clip(1 - np.abs(yy / plank - np.round(yy / plank)) * plank / .5, 0, 1); col *= (shade * (1 - .75 * gap))[..., None]; H = H - gap
    return col, np.clip(H, 0, 1), .35


def _leather(h, w, d, c, seed): n = noise(h, w, d * 1.15, seed, 3); return c * (1 + .035 * noise(h, w, d * 30, seed + 1, 3) + .03 * n)[..., None], np.clip(.5 + .3 * np.abs(n), 0, 1), .22
def _paper(h, w, d, c, seed): F = _strokes(h, w, d, seed, ((0, 1), (60, .8), (115, .8)), 1.4); return c * (1 + .008 * F + .012 * noise(h, w, d * 24, seed + 1, 3))[..., None], .5 + .15 * F, .05
def _slate(h, w, d, c, seed): n = noise(h, w, (d * 5, d * 14), seed, 4); return c * (1 + .06 * n + .05 * noise(h, w, d * .7, seed + 1, 2))[..., None], np.clip(.5 + .3 * n, 0, 1), .5
def _metal(h, w, d, c, seed): n = noise(h, w, (d * .16, d * 60), seed, 2); return c * (1 + .035 * n)[..., None], .5 + .2 * n, .02
GROUNDS = dict(felt=(_felt, '#1f5a3c', 'felt'), linen=(_linen, '#cfc6b2', 'linen'), wood=(_wood, '#9a6a3c', 'wood'), planks=(lambda *a: _wood(*a, plank=92), '#8a6a4a', 'wood'), leather=(_leather, '#6b3a22', 'leather'), paper=(_paper, '#efe9db', 'paper'), slate=(_slate, '#4d545c', 'stone'), metal=(_metal, '#b9b7b2', 'brushed'))


class Sheet:
    def __init__(s, w=390, h=844, px=2, wide=240, pitch=68, far=900, look=(0, 0), seed=1):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.w, s.h, s.px, s.wide, s.far, s.seed = w, h, px, wide, far, seed; s._m, s._i, s.names, s.lit, s._bare = {}, {}, 0, False, {}
        p = math.radians(pitch); s.f = w * far / wide; s.fw = np.array([0, math.cos(p), -math.sin(p)]); s.up = np.array([0, math.sin(p), math.cos(p)]); s.look = np.array([look[0], look[1], 0.]); s.eye = s.look - s.fw * far; s.pitch = pitch
        c = bpy.data.cameras.new('eye'); o = bpy.data.objects.new('eye', c); s.sc.collection.objects.link(o); s.sc.camera = o; big = max(w, h); c.sensor_fit = 'AUTO'; c.sensor_width = big; c.lens = s.f; c.clip_start = .1; c.clip_end = 5000
        e, u, f = s.eye * U, s.up, s.fw; o.matrix_world = Matrix(((1, 0, 0, e[0]), (0, u[1], -f[1], e[1]), (0, u[2], -f[2], e[2]), (0, 0, 0, 1)))
        s.sc.render.resolution_x, s.sc.render.resolution_y, s.sc.render.resolution_percentage = round(w * px), round(h * px), 100

    # places
    def at(s, x, y, z=0):
        d = s.fw + np.array([(x - s.w / 2) / s.f, 0, 0]) + s.up * ((s.h / 2 - y) / s.f)
        if d[2] >= -1e-4: raise SystemExit(f'light.py: under the point {x}, {y} there is no table, it lies above the horizon')
        k = (z - s.eye[2]) / d[2]; q = s.eye + d * k; return float(q[0]), float(q[1])

    def see(s, x, y, z=0): q = np.array([x, y, z]) - s.eye; d = q @ s.fw; return float(s.w / 2 + s.f * q[0] / d), float(s.h / 2 - s.f * (q @ s.up) / d)

    # pictures and stuffs
    def _name(s, what): s.names += 1; return f'{what}{s.names}'
    def _image(s, a, flat=False):
        h, w = a.shape[:2]; f = a.dtype != np.uint8; i = bpy.data.images.new(s._name('image'), w, h, alpha=a.ndim == 3 and a.shape[2] == 4, float_buffer=f)
        if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
        if a.shape[2] == 3: a = np.dstack([a, np.full((h, w), 1. if f else 255, a.dtype)])
        i.colorspace_settings.name = 'Non-Color' if flat else 'sRGB'; i.pixels.foreach_set((a[::-1].astype(np.float32) / (1 if f else 255)).ravel()); i.pack(); return i

    def stuff(s, kind, colour=None, face=None, height=None, deep=.2, clear=False):
        """a material by its name; face: an array laid on it by its uv, height: its relief"""
        key = (kind, colour, id(face) if face is not None else None)
        if key in s._m: return s._m[key]
        m = bpy.data.materials.new(s._name(kind)); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; s._m[key] = m; m['face'] = 0; s._i[key] = face  # held, so that no other array gets its number
        if kind in ('glass', 'clear'):
            n.clear(); out = n.new('ShaderNodeOutputMaterial'); mx = n.new('ShaderNodeMixShader'); tr = n.new('ShaderNodeBsdfTransparent'); tint = lin(colour or '#f2f7f7'); tr.inputs[0].default_value = tint
            if kind == 'clear':   # a thin sheet: it lets through and mirrors, more at a flat angle
                b = n.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .02; f = n.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.5; l.new(f.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2])
            else:   # thick: it bends the light; the lamp still falls through it
                b = n.new('ShaderNodeBsdfGlass'); b.inputs['Roughness'].default_value = 0; b.inputs['IOR'].default_value = 1.5; b.inputs['Color'].default_value = tint; p = n.new('ShaderNodeLightPath'); l.new(p.outputs['Is Shadow Ray'], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2])
            l.new(mx.outputs[0], out.inputs['Surface']); return m
        if kind not in STUFF: raise SystemExit(f'light.py: no stuff called {kind!r}; there are {", ".join([*STUFF, "glass", "clear"])}')
        c, rough, metal, coat, spec, sheen, grain, vary = STUFF[kind]; b = n['Principled BSDF']; I = b.inputs
        for k, v in (('Base Color', lin(colour or c)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .08), ('Specular IOR Level', spec), ('Sheen Weight', sheen), ('Sheen Roughness', .5)): I[k].default_value = v
        if kind == 'brushed': I['Anisotropic'].default_value = .7
        if kind == 'ivory': I['Subsurface Weight'].default_value = .25; I['Subsurface Radius'].default_value = (.8, .4, .2); I['Subsurface Scale'].default_value = .2
        if kind == 'glow': I['Emission Color'].default_value = lin(colour or c); I['Emission Strength'].default_value = 2.
        where = n.new('ShaderNodeTexCoord'); normal = None
        if not height is not None and kind not in ('felt', 'linen', 'glow'):   # every real edge is a little round and catches the light
            normal = n.new('ShaderNodeBevel'); normal.samples = 4; normal.inputs['Radius'].default_value = (.16 if metal else .22) * U
        if vary:
            t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1 / (14 * U); t.inputs['Detail'].default_value = 5; q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 2 * vary; q.inputs[2].default_value = rough - vary
            l.new(where.outputs['Object'], t.inputs['Vector']); l.new(t.outputs[0], q.inputs[0]); l.new(q.outputs[0], I['Roughness'])
        if face is not None:
            t = n.new('ShaderNodeTexImage'); t.image = s._image(face); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; l.new(t.outputs['Color'], I['Base Color']); m['face'] = 1
            if clear: l.new(t.outputs['Alpha'], I['Alpha'])
        if height is not None: t = n.new('ShaderNodeTexImage'); t.image = s._image(height.astype(np.float32), True); tall = t.outputs['Color']; far = deep
        elif grain: t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1 / (grain[0] * U); t.inputs['Detail'].default_value = 4; l.new(where.outputs['Object'], t.inputs['Vector']); tall = t.outputs[0]; far = grain[1]
        if height is not None or grain:
            q = n.new('ShaderNodeBump'); q.inputs['Distance'].default_value = far * U; q.inputs['Strength'].default_value = 1; l.new(tall, q.inputs['Height'])
            if normal: l.new(normal.outputs[0], q.inputs['Normal'])
            normal = q
        if normal: l.new(normal.outputs[0], I['Normal'])
        return m

    def _face(s, top, w, h, ground=None):
        """what lies on a thing, as an array: a drawing gets the fineness the picture needs"""
        if callable(top):
            d = min(4000 / max(w, h), max(3., 1.7 * s.px * s.f / s.far)); p = Pen(w, h, d, ground); top(p); return p.done()
        return _read(top)

    # bodies
    def _place(s, o, at=(0, 0), z=0, turn=0, lean=(0, 0), size=1.):
        """lean first, so that a pen lies down and is then turned on the table"""
        o.location = (at[0] * U, at[1] * U, z * U); o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(lean[0]), math.radians(lean[1]), math.radians(turn)); o.scale = (size,) * 3; return o

    def _body(s, verts, faces, stuffs, uv=None, which=None, smooth=30, **where):
        me = bpy.data.meshes.new(s._name('body')); me.from_pydata([tuple(float(q) * U for q in v) for v in verts], [], faces)
        for m in stuffs: me.materials.append(m)
        if uv: L = me.uv_layers.new(name='UV'); L.data.foreach_set('uv', [float(q) for f in uv for p in f for q in p])
        if which is not None: me.polygons.foreach_set('material_index', which)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth))
        me.update(); o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o); return s._place(o, **where)

    def _skin(s, stuff, colour, top, w, h):
        side = s.stuff(stuff, colour)
        if top is None and stuff == 'wood': d = min(8, 1200 / max(w, h)); col, high, deep = _wood(max(8, int(h * d)), max(8, int(w * d)), d, rgb(colour or STUFF['wood'][0]), s.seed + len(s._m)); return [s.stuff(stuff, colour, np.clip(col, 0, 255).astype(np.uint8), np.float32(high), .08), s.stuff(stuff, hexa(rgb(colour or STUFF['wood'][0]) * .8))], True
        if top is None: return [side, side], False
        if isinstance(top, str) and top.startswith('#'): return [s.stuff(stuff, top), side], False
        a = s._face(top, w, h, colour or (STUFF.get(stuff) or ('#efe9db',))[0]); return [s.stuff(stuff if stuff in STUFF else 'card', colour, a), side], True

    def slab(s, w, h, t, r=0, top=None, stuff='card', colour=None, bend=0, **where):
        n = 10; r = max(.01, min(r, w / 2 - .01, h / 2 - .01)); ms, _ = s._skin(stuff, colour, top, w, h); nx, ny = 12, 16; half = lambda y: w / 2 if abs(y) <= h / 2 - r else w / 2 - r + math.sqrt(max(0, r * r - (abs(y) - h / 2 + r) ** 2))
        ys = sorted({round(q * (h / 2 - r + r * math.sin(math.pi / 2 * i / n)), 5) for q in (-1, 1) for i in range(n + 1)} | {round(h * (i / ny - .5), 5) for i in range(ny + 1)}); m = nx + 1; lift = lambda x, y: bend * ((2 * y / h) ** 2 * .7 + (2 * x / w) ** 2 * .3)
        V = [(half(y) * (2 * i / nx - 1), y) for y in ys for i in range(m)]; V = [(x, y, t + lift(x, y)) for x, y in V]; N = len(V); F, uv, wh = [], [], []; V += [(x, y, q - t) for x, y, q in V]
        for j in range(len(ys) - 1):
            for i in range(nx): f = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i); F.append(f); uv.append([(V[q][0] / w + .5, V[q][1] / h + .5) for q in f]); wh.append(0); F.append(tuple(q + N for q in f[::-1])); uv.append([(0, 0)] * 4); wh.append(1)
        e = [*range(m)] + [j * m + nx for j in range(1, len(ys))] + [(len(ys) - 1) * m + i for i in range(nx - 1, -1, -1)] + [j * m for j in range(len(ys) - 2, 0, -1)]
        for i in range(len(e)): a, b = e[i], e[(i + 1) % len(e)]; F.append((a, a + N, b + N, b)); uv.append([(0, 0)] * 4); wh.append(1)
        return s._body(V, F, ms, uv, wh, **where)

    def box(s, w, d, h, stuff='wood', colour=None, bevel=.6, top=None, **where):
        ms, _ = s._skin(stuff, colour, top, w, d); x, y = w / 2, d / 2; V = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (0, h)]; F = [(1, 5, 7, 3), (0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4)]
        o = s._body(V, F, ms, [[(V[q][0] / w + .5, V[q][1] / d + .5) for q in f] for f in F], [0, 1, 1, 1, 1, 1], smooth=0, **where)
        if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel * U; b.segments = 3; b.limit_method = 'ANGLE'; b.harden_normals = True; o.data.polygons.foreach_set('use_smooth', [True] * 6)
        return o

    def turned(s, profile, stuff='steel', colour=None, top=None, knurl=None, n=None, **where):
        prof = [(max(0., float(r)), float(z)) for r, z in profile]; R = max(r for r, _ in prof); n = n or (knurl[0] * 4 if knurl else 128); ms, _ = s._skin(stuff, colour, top, 2 * R, 2 * R); V, ring = [], []
        for r, z in prof:
            if r < 1e-6: ring.append([len(V)] * n); V.append((0, 0, z)); continue
            q = []
            for i in range(n):
                a = 2 * math.pi * i / n; k = r - (knurl[1] * (i % 4 in (2, 3)) if knurl and knurl[2] <= z <= knurl[3] else 0); q.append(len(V)); V.append((k * math.cos(a), k * math.sin(a), z))
            ring.append(q)
        F, uv, wh = [], [], []
        for (r0, z0), (r1, z1), a, b in zip(prof, prof[1:], ring, ring[1:]):
            for i in range(n):
                f = [a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]]; f = [q for k, q in enumerate(f) if q not in f[:k]]
                if len(f) < 3: continue
                F.append(tuple(f)); uv.append([(V[q][0] / (2 * R) + .5, V[q][1] / (2 * R) + .5) for q in f]); wh.append(0 if top is not None and r1 > r0 and abs(z1 - z0) < .6 * (r1 - r0) else 1)
        return s._body(V, F, ms, uv, wh, **where)

    def tube(s, points, r=1., stuff='steel', colour=None, closed=False, flat=None, across=None, n=16, fine=8, top=None, **where):
        P = [np.array(p if len(p) == 3 else (*p, 0.), float) for p in points]; P = _smooth(P, fine, closed); T = [(P[(i + 1) % len(P)] if closed or i + 1 < len(P) else P[i]) - (P[i - 1] if closed or i else P[i]) for i in range(len(P))]; T = [t / max(1e-9, np.linalg.norm(t)) for t in T]
        side = np.array(across, float) if across else np.cross(T[0], (0, 0, 1)); side = side if np.linalg.norm(side) > 1e-6 else np.array([1., 0, 0]); V, F, uv = [], [], []
        if flat:
            a, b = flat[0] / 2, flat[1] / 2; k = min(a, b) * .7; sec = [(x, y) for q in ((a - k, b - k, 0), (-a + k, b - k, 90), (-a + k, -b + k, 180), (a - k, -b + k, 270)) for j in range(4) for x, y in [(q[0] + k * math.cos(math.radians(q[2] + 30 * j)), q[1] + k * math.sin(math.radians(q[2] + 30 * j)))]]
        else: sec = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        m = len(sec); run = 0.; L = [0.]
        for i in range(1, len(P)): L.append(L[-1] + np.linalg.norm(P[i] - P[i - 1]))
        for p, t in zip(P, T):
            side = (np.array(across, float) if across else side); side = side - t * (side @ t); side /= max(1e-9, np.linalg.norm(side)); up = np.cross(side, t); V += [tuple(p + side * x + up * y) for x, y in sec]
        for i in range(len(P) - (0 if closed else 1)):
            for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % len(P)) * m + (j + 1) % m, ((i + 1) % len(P)) * m + j)); uv.append([(j / m, L[i] / L[-1]), ((j + 1) / m, L[i] / L[-1]), ((j + 1) / m, 1 if i + 1 == len(P) else L[i + 1] / L[-1]), (j / m, 1 if i + 1 == len(P) else L[i + 1] / L[-1])])
        if not closed: F += [tuple(range(m))[::-1], tuple(range(len(V) - m, len(V)))]; uv += [[(0, 0)] * m] * 2
        return s._body(V, F, [s.stuff(stuff, colour)], uv, **where)

    def _curve(s, splines, t, stuff, colour, bevel, **where):
        c = bpy.data.curves.new(s._name('cut'), 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; b = min(bevel, t * .4); c.extrude = (t / 2 - b) * U; c.bevel_depth = b * U; c.bevel_resolution = 2; c.offset = -b * U
        for q in splines:
            p = c.splines.new('POLY'); p.points.add(len(q) - 1); p.use_cyclic_u = True
            for k, (x, y) in enumerate(q): p.points[k].co = (x * U, y * U, 0, 1)
        return s._solid(c, t, stuff, colour, **where)

    def _solid(s, c, t, stuff, colour, **where):
        """a flat curve or letters become a mesh that stands on its place"""
        c.materials.append(s.stuff(stuff, colour)); o = bpy.data.objects.new(c.name, c); s.sc.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        me.transform(Matrix.Translation((0, 0, t / 2 * U))); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35)); o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o); return s._place(o, **where)

    def cut(s, shape, t=1., stuff='steel', colour=None, holes=(), bevel=.12, **where): return s._curve([shape, *holes], t, stuff, colour, bevel, **where)

    def letters(s, words, t=1., stuff='brass', colour=None, size=12, font='Besley', weight=700, italic=False, track=1., bevel=.15, align='CENTER', **where):
        c = bpy.data.curves.new(s._name('letters'), 'FONT'); c.body = words; c.font = bpy.data.fonts.load(str(_font(font, weight, italic))); c.size = size * U; c.space_character = track; c.align_x = align; b = min(bevel, t * .4); c.extrude = (t / 2 - b) * U; c.bevel_depth = b * U; c.offset = -b * U * .5
        return s._solid(c, t, stuff, colour, **where)

    def relief(s, height, w, h=None, deep=1., stuff='bronze', colour=None, top=None, base=1., **where):
        """height: an array or a picture, light is high; its clear parts are cut away"""
        a = _read(height) if not (isinstance(height, np.ndarray) and height.dtype != np.uint8) else height; mask = None
        if a.ndim == 3: mask = a[..., 3] / 255.; a = a[..., :3].astype(np.float32).mean(-1) / 255
        h = h or w * a.shape[0] / a.shape[1]; return s._field(a, mask, w, h, deep, base, s._skin(stuff, colour, top, w, h)[0], **where)

    def _field(s, a, mask, w, h, deep, base, ms, most=420, rim=None, **where):
        k = min(1., most / max(a.shape)); size = (max(8, round(a.shape[1] * k)), max(8, round(a.shape[0] * k))); Z = cv2.resize(np.float32(a), size, interpolation=cv2.INTER_AREA); M = cv2.resize(np.float32(mask), size, interpolation=cv2.INTER_AREA) > .5 if mask is not None else np.ones(Z.shape, bool)
        H, W = Z.shape; no = -np.ones((H, W), int); V, F, uv, wh = [], [], [], []; M[[0, -1]] &= mask is None; M[:, [0, -1]] &= mask is None
        for i, j in zip(*np.nonzero(M)): no[i, j] = len(V); V.append(((j / (W - 1) - .5) * w, (.5 - i / (H - 1)) * h, base + deep * float(Z[i, j])))
        q = np.stack([no[:-1, :-1], no[1:, :-1], no[1:, 1:], no[:-1, 1:]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]; F = [tuple(map(int, f)) for f in q]; count = {}
        for f in F:
            for e in zip(f, f[1:] + f[:1]): count[frozenset(e)] = None if frozenset(e) in count else e
        uv = [[(V[i][0] / w + .5, V[i][1] / h + .5) for i in f] for f in F]; wh = [0] * len(F); under = {}
        for e in filter(None, count.values()):   # the side, down to the table
            for i in e:
                if i not in under: under[i] = len(V); V.append((V[i][0], V[i][1], 0 if rim is None else rim))
            a_, b_ = e; F.append((b_, a_, under[a_], under[b_])); uv.append([(V[i][0] / w + .5, V[i][1] / h + .5) for i in (b_, a_, a_, b_)]); wh.append(1)
        me = s._body(V, F, ms, uv, wh, smooth=50, **where); return me

    def photo(s, path, w, thick=4., round=.7, turn_in=0, **where):
        """a cut-out photograph (png with clear ground, cut.py makes it) as a low body: the picture is its colour, this lamp gives it its shadow. round: how much of it curves down to its edge"""
        a = _read(path); m = a[..., 3] > 127; m = m.astype(np.uint8)
        if m.all(): raise SystemExit(f'light.py: {path} has no clear ground; cut the thing out first')
        d = cv2.distanceTransform(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]; k = np.clip(d / max(1., d.max() * max(.02, round)), 0, 1); z = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)), (0, 0), max(1., d.max() * .06))
        h = w * a.shape[0] / a.shape[1]; solid = a.copy(); fill = cv2.inpaint(a[..., :3], (1 - cv2.erode(m, np.ones((3, 3), np.uint8))) * 255 * (cv2.dilate(m, np.ones((9, 9), np.uint8))), 3, cv2.INPAINT_TELEA) if max(a.shape) < 2600 else a[..., :3]; solid[..., :3] = fill; solid[..., 3] = 255
        ma = s.stuff('card', None, solid); ma.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55; return s._field(z, a[..., 3] / 255., w, h, thick, .3, [ma, ma], **where)

    def together(s, things, **where):
        e = bpy.data.objects.new(s._name('group'), None); s.sc.collection.objects.link(e)
        for o in _flat(things): o.parent = e
        return s._place(e, **where)

    def again(s, thing, **where):
        def one(o):
            q = o.copy(); s.sc.collection.objects.link(q)
            for c in o.children: k = one(c); k.parent = q; k.matrix_parent_inverse = c.matrix_parent_inverse
            return q
        return s._place(one(thing), **where)

    # ground and light
    def _plane(s, kind, colour, draw, x0, x1, y0, y1, up, stand=None):
        make, c, stuff = GROUNDS[kind] if kind in GROUNDS else (_ for _ in ()).throw(SystemExit(f'light.py: no ground called {kind!r}; there are {", ".join(GROUNDS)}')); w, h = x1 - x0, y1 - y0; d = min(4200 / max(w, h), max(1.5, 1.25 * s.px * s.f / s.far)); H, W = int(h * d), int(w * d); col, high, deep = make(H, W, d, rgb(colour or c), s.seed); high = np.float32(high)
        if draw:
            p = Pen(W / d, H / d, d, middle=((x0 + x1) / 2, -(y0 + y1) / 2)); draw(p); ink = p.done().astype(np.float32); ink = cv2.resize(ink, (W, H)) if ink.shape[:2] != (H, W) else ink; al = ink[..., 3] / 255 * np.clip(.97 - .12 * np.clip(1 - high, 0, 1) - .05 * noise(H, W, d * 1.2, s.seed + 9, 2), 0, 1); col = col * (1 - al[..., None]) + ink[..., :3] * (.95 + .08 * high[..., None]) * al[..., None]
        m = s.stuff(stuff, colour or c, np.clip(col, 0, 255).astype(np.uint8), high, deep); V = [(x0, y0, up), (x1, y0, up), (x1, y1, up), (x0, y1, up)] if stand is None else [(x0, stand, y0), (x1, stand, y0), (x1, stand, y1), (x0, stand, y1)]
        return s._body(V, [(0, 1, 2, 3)], [m], [[(0, 0), (1, 0), (1, 1), (0, 1)]], smooth=0)

    def ground(s, kind='linen', colour=None, draw=None, up=0, deep=520):
        """as large as the view, and a hand more; draw in the millimetres of the table, y down"""
        c = []
        for x, y in ((0, 0), (s.w, 0), (0, s.h), (s.w, s.h)):
            try: q = s.at(x, y, up); c.append((q[0], min(q[1], s.look[1] + deep)))
            except SystemExit: c.append((math.copysign(s.wide * .9, x - 1), s.look[1] + deep))
        x, y = [q[0] for q in c], [q[1] for q in c]; return s._plane(kind, colour, draw, min(x) - 40, max(x) + 40, min(y) - 40, max(y) + 40, up)

    def wall(s, y, kind='paper', colour=None, draw=None, high=600):
        w = s.wide * (np.array([0, y, 0]) - s.eye) @ s.fw / s.far + 80; return s._plane(kind, colour, draw, s.look[0] - w / 2, s.look[0] + w / 2, 0, high, 0, stand=y)

    def _lamp(s, kind, colour, energy):
        L = bpy.data.lights.new(s._name('lamp'), kind); L.color = lin(colour)[:3] if isinstance(colour, str) else colour; L.energy = energy; o = bpy.data.objects.new(L.name, L); s.sc.collection.objects.link(o); s.lit = True; return L, o

    def lamp(s, x=-170, y=150, z=300, size=90, power=1., colour='#ffe0b0', aim=(0, 0)):
        d = np.linalg.norm([x - aim[0], y - aim[1], z]) * U; L, o = s._lamp('AREA', colour, power * 9.5 * d * d); L.shape = 'DISK'; L.size = size * U; L.spread = math.radians(150)
        o.location = (x * U, y * U, z * U); o.rotation_euler = (Vector((aim[0] * U, aim[1] * U, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o

    def window(s, side='left', height=36, power=1., colour='#ffd9a6', panes=(2, 3), wide=None, soft=1.1, aim=(0, 0), behind=24):
        """the sun through a window; behind: how far it stands behind the table instead of straight beside it, in degrees"""
        L, o = s._lamp('SUN', colour, 2.9 * power / math.sin(math.radians(height))); L.angle = math.radians(soft); a, h = math.radians(behind), math.radians(height); sx = -1 if side == 'left' else 1; d = Vector((sx * math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        W = wide or s.wide * .62; bar = W * .055; cols, rows = panes; H = W * rows / cols; q = d.to_track_quat('Z', 'Y'); far = 4000
        def lines(n, whole): one = (whole - bar * (n - 1)) / n; return [-far] + [v for i in range(n) for v in (-whole / 2 + i * (one + bar), -whole / 2 + i * (one + bar) + one)] + [far]
        X, Y = lines(cols, W), lines(rows, H); c = Vector((aim[0], aim[1], 0)) + d * 1500; V = [tuple(c + q @ Vector((x, y, 0))) for y in Y for x in X]; n = len(X)
        F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Y) - 1) for i in range(n - 1) if not (i % 2 and j % 2)]
        f = s._body(V, F, [s.stuff('rubber')], smooth=0); f.name = 'frame'; f.visible_camera = f.visible_glossy = f.visible_diffuse = f.visible_transmission = False; f['light'] = 1; s._side = sx; return o

    def room(s, colour='#a39a8c', power=1., side=None):
        """all round: a wall in this colour, a darker floor, a bright window beside and a small lamp behind"""
        H, W = 256, 512; v, u = np.mgrid[0:H, 0:W].astype(np.float32); el = 90 - 180 * (v + .5) / H; az = 360 * (u + .5) / W - 180; b = np.array(lin(colour)[:3], np.float32); a = b * (.55 + .45 * np.clip((el + 30) / 60, 0, 1))[..., None]; side = side or getattr(s, '_side', -1)
        def light(az0, el0, w, h, c, bars=0):
            x, y = (az - az0 + 180) % 360 - 180, el - el0; m = np.clip(w / 2 - np.abs(x) + .5, 0, 1) * np.clip(h / 2 - np.abs(y) + .5, 0, 1)
            if bars: m = m * np.clip((np.abs(x) - 1.2), 0, 1) * np.clip(np.abs(np.abs(y) - h / 6) - 1.0, 0, 1)
            a[:] = a * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
        # u=0 looks along -x, 90 degrees of azimuth on lies +y
        light(170 if side < 0 else 10, 38, 46, 44, (7., 7.6, 8.6), 1); light(-60 if side < 0 else -120, 55, 34, 22, (3.2, 2.5, 1.7)); w = bpy.data.worlds.new(s._name('room')); s.sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; t = n.new('ShaderNodeTexEnvironment'); t.image = s._image(a, True); w.node_tree.links.new(t.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = power; s.lit = True

    # the picture
    def _shoot(s, path, samples, region=None):
        if not s.sc.world: s.room()
        if not any(o.type == 'LIGHT' for o in s.sc.objects): s.window()
        c, r = s.sc.cycles, s.sc.render; r.engine = 'CYCLES'; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03 if samples < 20 else .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 8; c.transparent_max_bounces = 12; c.transmission_bounces = 8; c.caustics_refractive = c.caustics_reflective = False; c.sample_clamp_indirect = 4; c.filter_width = 1.2; c.seed = s.seed
        t = int(os.environ.get('LIGHT_THREADS', 0)); r.threads_mode = 'FIXED' if t else 'AUTO'
        if t: r.threads = t
        v = s.sc.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.filepath = str(path); r.use_persistent_data = True; r.use_border = r.use_crop_to_border = bool(region); W, H = r.resolution_x, r.resolution_y
        if region: x0, y0, x1, y1 = region; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
        with _quiet(): bpy.ops.render.render(write_still=True)
        a = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(np.float32) / 65535
        if region and a.shape[:2] != (y1 - y0, x1 - x0): a = cv2.resize(a, (x1 - x0, y1 - y0))
        a = np.where(a > .82, .82 + .18 * np.tanh((a - .82) / .18), a); a = a + .16 * (a - a * a) * (2 * a - .8); g = a.mean(-1, keepdims=True); return np.clip(g + (a - g) * 1.05, 0, 1)

    def _without(s, gone):
        gone = {o for q in _flat(gone) for o in _all(q)}
        for o in s.sc.objects: o.hide_render = o in gone

    def save(s, path, samples=None, without=()):
        s._without(without); a = s._shoot(path, samples or (12 if s.px <= 1 else 40)); cv2.imwrite(str(path), (a[..., ::-1] * 255 + .5).astype(np.uint8)); s._without(()); return path

    def piece(s, path, thing, without=(), samples=None, reach=70):
        """a clear picture as large as the screen: over save(…, without=[…]) it gives the thing, its shadow and what it dulls"""
        n = samples or (12 if s.px <= 1 else 40); gone = [o for o in _flat(without)]; mine = _all(thing) if not isinstance(thing, (list, tuple)) else [o for q in thing for o in _all(q)]; key = frozenset(o.name for q in gone for o in _all(q)) | frozenset(o.name for o in mine)
        if key not in s._bare: s._without([*gone, *mine]); s._bare[key] = s._shoot(str(path), n)
        A = s._bare[key]; H, W = A.shape[:2]; own = s._outline(mine); ys, xs = np.nonzero(own)
        if not len(xs): raise SystemExit('light.py: this thing stands outside the picture')
        k = int(reach * s.px); x0, y0, x1, y1 = max(0, xs.min() - k), max(0, ys.min() - k), min(W, xs.max() + k), min(H, ys.max() + k); hide = {o for q in gone for o in _all(q)} - set(mine)
        for o in s.sc.objects: o.hide_render = o in hide
        B = s._shoot(str(path), n, (x0, y0, x1, y1)); s._without(()); out = np.zeros((H, W, 4), np.float32); a = _cutout(A[y0:y1, x0:x1], B, own[y0:y1, x0:x1]); e = np.ones(a.shape[:2], np.float32); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        for q, inner in ((xx, x0 > 0), (a.shape[1] - 1 - xx, x1 < W), (yy, y0 > 0), (a.shape[0] - 1 - yy, y1 < H)):
            if inner: e *= np.clip(q / (12 * s.px), 0, 1)
        a[..., 3] *= np.maximum(e, own[y0:y1, x0:x1] > 0); out[y0:y1, x0:x1] = a; q = (out * 255 + .5).astype(np.uint8); q[q[..., 3] == 0] = 0; cv2.imwrite(str(path), q[..., [2, 1, 0, 3]]); return path

    def _outline(s, things):
        m = np.zeros((s.sc.render.resolution_y, s.sc.render.resolution_x), np.uint8); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        for o in things:
            if o.type != 'MESH': continue
            q = o.evaluated_get(dg); me = q.data; M = np.array(q.matrix_world); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = (v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / U - s.eye; d = np.maximum(1e-3, v @ s.fw); xy = np.stack([s.w / 2 + s.f * v[:, 0] / d, s.h / 2 - s.f * (v @ s.up) / d], 1) * s.px
            for p in me.polygons: cv2.fillPoly(m, [np.round(xy[list(p.vertices)] * 8).astype(np.int32)], 255, shift=3)
        return m


def _all(o): return [o] + [q for c in o.children for q in _all(c)]
def _flat(q): return [q] if not isinstance(q, (list, tuple, set)) else [o for x in q for o in _flat(x)]


def _smooth(P, k, closed):
    """a soft line through the points"""
    n = len(P)
    if n < 3 or k < 2: return P
    g = (lambda i: P[i % n]) if closed else (lambda i: P[min(n - 1, max(0, i))]); out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.arange(k) / k: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [P[-1]]


def _cutout(A, B, own):
    """the smallest clear picture that turns A into B, solid where the thing is"""
    d = cv2.GaussianBlur(np.abs(B - A).max(-1), (0, 0), 1.2); a = np.clip(np.where(B > A, (B - A) / np.maximum(1 - A, 1e-3), (A - B) / np.maximum(A, 1e-3)).max(-1), 0, 1) * np.clip((d - .012) / .018, 0, 1)
    near = cv2.dilate((d > .012).astype(np.uint8), np.ones((5, 5), np.uint8)); s = cv2.GaussianBlur(cv2.erode(own, np.ones((3, 3), np.uint8)).astype(np.float32) / 255 * near, (0, 0), .8); a = np.maximum(a, s); C = np.where(a[..., None] > 1e-3, (B - A * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0); return np.dstack([np.clip(C, 0, 1), a]).astype(np.float32)


class _quiet:
    """Blender tells every tile; nobody needs it"""
    def __enter__(s): sys.stdout.flush(); s.keep = os.dup(1); n = os.open(os.devnull, os.O_WRONLY); os.dup2(n, 1); os.close(n)
    def __exit__(s, *a): os.dup2(s.keep, 1); os.close(s.keep)


def _show(folder):
    """a small sheet with everything in it: its test"""
    s = Sheet(300, 300, px=1, wide=230, pitch=64); s.ground('linen', '#2f666c', lambda p: p.text('LIGHT', 60, 84, 15, '#f2e6c8', weight=800)); s.window('left'); s.room()
    book = s.slab(80, 108, 10, r=3, stuff='leather', colour='#7a3e22', at=(-58, 14), turn=-8); s.box(30, 22, 14, 'wood', at=(80, 70), turn=20); s.tube([(-70, -70), (-20, -82), (30, -64)], 1.2, 'brass'); s.cut([(-9, -9), (9, -9), (9, 9), (-9, 9)], 2, 'steel', holes=[[(-4, -4), (4, -4), (4, 4), (-4, 4)]], at=(88, -20)); s.letters('Aa', 3, 'enamel', at=(0, 82), size=26)
    y, x = np.mgrid[-1:1:80j, -1:1:80j]; q = np.hypot(x, y); f = np.where(q < .9, .4 + .6 * np.exp(-((q - .55) / .12) ** 2), .9) * 255; coin = s.relief(np.dstack([f, f, f, (q < 1) * 255]).astype(np.uint8), 30, deep=1.2, at=(20, -48)); a = np.zeros((120, 120, 4), np.uint8); cv2.circle(a, (60, 60), 50, (190, 150, 120, 255), -1); s.photo(a, 26, 6, at=(66, -62))
    watch = s.together([s.turned([(18.2, 7.4), (18.6, 9.6), (20, 9.2), (20.4, 7), (20.4, 2.5), (18, 0), (0, 0)], 'steel'), s.slab(36.4, 36.4, .4, r=18.2, top=lambda p: (p.disc(0, 0, 18, '#f4efe2'), p.ticks(12, 13, 16.6, .8, '#1d2030'), p.arc('NOON', 11, -90, 3, '#1d2030'), p.rect(6, -2, 5, 4, '#1d2030', .5, .3), p.line([(-8, 4), (8, 4)], .3, '#1d2030'), p.fill([(-2, 6), (2, 6), (0, 9)], '#b23a2a')), z=7), s.turned(dome(18.4, 1.6), 'clear', z=9.2)], at=(38, 20))
    s.again(watch, at=(-10, -30), size=.4); s.save(os.path.join(folder, 'ground.png'), 8, without=[watch]); s.piece(os.path.join(folder, 'watch.png'), watch, samples=8); s.save(os.path.join(folder, 'light.png'), 8); return book, coin


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); _show(sys.argv[1]); print(os.path.join(sys.argv[1], 'light.png'))
