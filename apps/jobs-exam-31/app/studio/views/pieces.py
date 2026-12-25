#!/usr/bin/env python3
"""pieces.py: everything small that lies on the grounds, each on clear ground, day and night. python3 pieces.py [pins] [scale] [days] [icon]"""
from tools import *
def finish(a, px, rim=None, wide=1.1, drop=(1.6, .9), k=.5, night=False):
    """a cream edge round the thing, so that it is told from any ground, and its shadow"""
    a = a.astype(np.float32) / 255; al = a[..., 3]; R = al.copy(); rc = rgb(rim or '#fff6df') * (.62 if night else 1) * (np.float32([.92, .95, 1.08]) if night else 1)
    if wide: r = wide * px; n = int(r) * 2 + 1; R = cv2.GaussianBlur(cv2.dilate((al > .45).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))), (0, 0), .7)
    R = np.maximum(R, al); sh = cv2.GaussianBlur(cv2.warpAffine(R, np.float32([[1, 0, drop[0] * px], [0, 1, drop[1] * px]]), al.shape[::-1]), (0, 0), .8 * px) * k; c = a[..., :3] * al[..., None] + rc * (R * (1 - al))[..., None]; A = R + sh * (1 - R); c = (c + rgb('#1a1a30') * (sh * (1 - R))[..., None] * .6) / np.maximum(A, 1e-3)[..., None]
    return (np.dstack([np.clip(c, 0, 1), A]) * 255 + .5).clip(0, 255).astype(np.uint8)
# ---------------------------------------------------------------- barnacle geese from the side, after a photograph by egorbirder (iNaturalist, CC BY)
def goose_side(s, pose, x=17, foot=30.5, k=.27):
    """units: the bird is about 100 long, looks to the right, stands on 0; pose out (head up), plain (grazing), over (asleep)"""
    f = lambda p: np.float32(p) * k + P(x, foot); r = np.random.default_rng(4); down = 26 if pose != 'over' else 13
    b = lambda p: f([(u, v - down) for u, v in p]); w = .62
    if pose != 'over':
        for u, z in ((-1, 0), (8, 2)): s.line(b([(u, 2), (u + 1, down - 2)]), 3.4 * k, '#17151d'); s.line(b([(u - 2, down - 1), (u + 9, down)]), 2.6 * k, '#17151d')
    s.area(b([(-52, -20), (-66, -25), (-70, -21), (-58, -13), (-40, -6)]), ['#0e0d14', '#23212b'], 200, 'long', w, 4)                          # tail
    s.area(b([(-46, -12), (-54, -20), (-40, -22), (-30, -8)]), '#fdf8ea', 200, 'long', w, 4)
    body = [(-44, -18), (-30, -4), (-8, 3), (14, 1), (30, -9), (37, -24), (30, -40), (12, -46), (-12, -42), (-32, -32)]
    s.area(b(curve(P(*body, body[0]), 5)), ['#a9a7a8', '#e2dfd6', '#fdf9ee'], 14, 'long', w, 5, form=.8)                                      # belly and flank
    for i in range(7): u = -22 + i * 7.5; s.line(b([(u + 3, -22), (u, -12), (u - 4, -3)]), 1.6 * k, '#b9b7b4', shadow=.1)
    back = [(-62, -17), (-40, -34), (-14, -46), (12, -48), (27, -42), (24, -30), (6, -21), (-18, -16), (-40, -13)]; s.area(b(curve(P(*back, back[0]), 5)), ['#6d7889', '#97a4b3', '#c3cdd6'], 24, 'long', w, 5, form=.7, pad=.5)
    for i, u in enumerate(np.linspace(20, -38, 7)):                                        # barred feathers, black then white
        q = lambda d: b([(u + 3 - d, -44 + i * 3.4), (u - 5 - d, -32 + i * 2.1), (u - 15 - d, -20 + i * 1.)]); s.line(q(0), 4.4 * k, '#2c2d3a', shadow=.15); s.line(q(3.4), 2.6 * k, '#f3f2ec', shadow=.05)
    s.line(b([(-30, -20), (-50, -17), (-68, -17)]), [4 * k, 2 * k], '#16151e')
    dark = ['#0b0a11', '#1c1a24', '#474456']
    if pose == 'out': neck, wd, h, turn = [(24, -26), (33, -44), (35, -62), (37, -76)], [27, 20, 13, 13], (41, -80), 4
    elif pose == 'plain': neck, wd, h, turn = [(24, -30), (42, -32), (54, -16), (59, 4)], [26, 19, 13, 12], (63, 12), 62
    else: neck, wd, h, turn = [(26, -26), (30, -44), (18, -55), (4, -52)], [24, 20, 15, 13], (0, -50), 164
    s.area(band(b(curve(P(*neck), 7)), [v * k for v in np.interp(np.linspace(0, 1, 6), np.linspace(0, 1, 4), wd)]), dark, None, 'long', w, 4, form=.8, pad=.4)
    o = b([h])[0]; g = lambda p: place(p, *o, turn, k)
    if pose == 'over': s.area(g(ellipse(1, 0, 9, 6.4)), dark, None, 'long', .55, 3, form=.7); s.area(g(ellipse(4, 1.4, 6.6, 4.4)), '#fdf5e0', None, 'long', .5, 3, under=1); s.line(g([(1, 1), (6, 2)]), 1.4 * k, '#1a1820', shadow=0); return
    s.line(g([(8, 1), (19, 3)]), [6 * k, 3 * k], '#15131b'); s.area(g(ellipse(0, 0, 13, 10.4)), dark, None, 'long', .55, 3, form=.6); s.area(g(ellipse(4.4, 1.6, 8.8, 7.4)), '#fff8e6', None, 'long', .5, 3, under=1, sheen=.2, shadow=.1); s.line(g([(5, -2), (13, 1)]), 2.2 * k, '#15131b', shadow=0); s.knots([g([(4.6, -2)])[0][0]], [g([(4.6, -2)])[0][1]], 1.5 * k, '#0b0a11', shadow=0)
def cottage(s, x, y, w, lit=True, chimney=True, snow=True):
    """a small house from the front, x its middle, y its foot"""
    k = w / 24; f = lambda p: np.float32(p) * k + P(x, y); wall = ['#8f2f24', '#c24a35', '#e0745a'] if lit else ['#3c4a68', '#5a6b8c', '#7f90ac']; roof = ['#4a3038', '#744a4a', '#a06c60'] if lit else ['#27304a', '#3a4767', '#586789']
    if chimney: s.area(f([(5, -24), (9, -24), (9, -15), (5, -15)]), wall, 0, 'satin', .6, form=.5); snow and s.line(f([(4.6, -24.4), (9.4, -24.4)]), 1.7 * k, '#fffdf4')
    s.area(f([(-10, 0), (-10, -12), (0, -22), (10, -12), (10, 0)]), wall, 0, 'satin', .7, 5, form=.4)
    if w > 21:
        for v in (-3, -6, -9, -12): s.line(f([(-9.4, v), (9.4, v)]), .35 * k, '#f0b090' if lit else '#93a3bd', shadow=0, alpha=.5)
    for z in (-1, 1): s.area(f([(0, -25.4), (13 * z, -11.6), (11.4 * z, -9.4), (0, -20.6)]), roof, 47 * z, 'long', .7, 4, pad=.5); snow and s.line(f([(0, -25.2), (12.4 * z, -12.2)]), 2 * k, '#fffdf4' if lit else '#c9d6e6')
    if lit: s.area(f([(-5.6, -13.4), (5.6, -13.4), (5.6, -3), (-5.6, -3)]), ['#f59a2a', '#ffc84a', '#fff0a8'], 90, 'satin', .6, form=.3, raw=True, sheen=.2)
    else: s.area(f([(-5.6, -13.4), (5.6, -13.4), (5.6, -3), (-5.6, -3)]), ['#151c30', '#1f2942', '#33415f'], 90, 'satin', .6)
    c = '#fff8e6' if lit else '#a9b9cf'; s.line(f([(-5.6, -13.4), (5.6, -13.4), (5.6, -3), (-5.6, -3), (-5.6, -13.4)]), 1.3 * k, c); s.line(f([(0, -13.4), (0, -3)]), 1. * k, c); s.line(f([(-5.6, -8.2), (5.6, -8.2)]), 1. * k, c)
def stake(s, x, y0, y1, w, head=None, cut=.3, band_=None):
    """a peg of split oak seen from the front, sharp below; head = its painted top"""
    s.area([(x - w / 2, y0 + .6), (x + w / 2, y0), (x + w / 2, y1 - w * 1.5), (x + .3, y1), (x - w / 2, y1 - w * 1.3)], ['#7a5434', '#c39461', '#f0d3a0'], 90, 'long', .65, 7, form=.8)
    for d in (-.18, .2): s.line([(x + d * w, y0 + (y1 - y0) * .4), (x + d * w * .8, y1 - w * 1.8)], .4, '#6b4529', shadow=.1)
    if head: s.area([(x - w / 2 - .35, y0), (x + w / 2 + .35, y0 - .5), (x + w / 2 + .35, y0 + (y1 - y0) * cut), (x - w / 2 - .35, y0 + (y1 - y0) * cut)], head, 0, 'satin', .65, form=.8)
    if band_: s.line([(x - w / 2 - .2, band_), (x + w / 2 + .2, band_ - .3)], 1.7, '#fff6df')
def wave(s, kind):
    """26 x 26: a breaking wave; half of one that runs out on the sand; the dry place where one was"""
    B = ['#123f78', '#2a74b4', '#7cc3dc']
    if kind == 'none':
        s.area(curve(P((3, 20), (8, 17.4), (14, 17), (20, 18), (23.4, 20.4), (18, 22.6), (8, 22.8), (3, 20)), 6), ['#b98a4e', '#e2bd7c', '#f8e2ae'], 4, 'long', .65, 5, form=.6)
        for x, y, q in ((8, 19.6, 1.), (15, 20.6, .8), (18.6, 19.4, 1.1)): s.knots([x], [y], q, ('#a9744a', '#8d95a2', '#fff2d6')[int(x) % 3])
        for x, l, d in ((11, 9, -2), (12, 11, .6), (13, 8, 2.6)): s.line(curve(P((x, 18), (x + d * .4, 18 - l * .6), (x + d, 18 - l)), 5), [.95, .5], '#a8893c')
        return
    y0 = 11 if kind == 'full' else 14
    sea = [(2, 22), (2, y0 + 4)] + [(x, y0 + 3.4 + 1.2 * math.sin(x / 2.2)) for x in np.linspace(3, 23, 9)] + [(24, 22), (13, 23.4)] if kind == 'full' else [(2, 21.6), (2.4, y0 + 2), (9, y0 + 2), (15, y0 + 5), (18, y0 + 8), (10, 23)]
    if kind == 'half': s.area(curve(P((10, 22.4), (15, 18.6), (20, 18.4), (24, 20.6), (20, 23), (10, 22.4)), 6), ['#b98a4e', '#e2bd7c', '#f8e2ae'], 4, 'long', .65, 5, form=.6)
    s.area(sea, B, lambda x, y: np.degrees(np.arctan(.5 * np.cos(x / 2.2))), 'long', .7, 6, form=.7)
    for cx, cy, R in (((8.4, 11, 5.6), (18, 12.4, 4.4)) if kind == 'full' else ((9, 14.4, 5),)):         # crests that curl over to the right
        a = np.linspace(2.6, 6.1, 12); crest = np.stack([cx + np.cos(a) * R * np.linspace(1.25, .78, 12), cy + np.sin(a) * R * np.linspace(1., .9, 12) + 1.5], 1); s.area(np.vstack([crest, [(cx + R * .35, cy + 1.4), (cx - R * .1, cy + 3.6), (cx + R * .3, cy + 7), (cx - R * 1.5, cy + 7)]]), B, 'rim', 'long', .65, 5, form=.7, pad=.4); s.line(crest[2:], [1.2, 2., 1.5], '#fffdf2'); s.knots(crest[-3:, 0] + [0, .8, .3], crest[-3:, 1] + [0, .7, 2.2], .75, '#fffdf2')
    for v in ((19.4,) if kind == 'half' else (17.6, 20.4)): s.line([(x, v + .8 * math.sin(x / 1.9)) for x in np.linspace(3.6, 13 if kind == 'half' else 22.6, 16)], .9, '#bfe4ea', shadow=.15)
def rope(t):
    t.night and t.lamp(54, 6, 900, '#ffe0b8', .85)
    n = 12; g = 60 / n; y = 5.4
    t.shadow(box(-30, y - 2.4, 130, 5.6), 2.2, 1.2, .5, (.3, .3, .45)); t.area(box(-30, y - 2.6, 130, 5.2), '#7e1c1c', 0, 'laid', .8, 12, under=1)
    for i in range(n):
        def strand(s, x, yy):
            for q in np.linspace(-.5, .5, 7): u = x + q * g * .95; b = 1 - abs(q) * 1.1; s.many([u - g * .85], [yy + 3.1], [u + .4], [yy - .2], [u + g * .85], [yy - 3.1], 1.05, ramp(['#7a1518', '#c62d26', '#f4745a'], np.float32([.15 + .75 * b - .1 * (q > 0)])), arch=.3, sheen=.6, shadow=.3)
        strand(t, 0, 0) if False else None
    t.turn = False
    for j in range(-6, 32): t.r = np.random.default_rng(j % n); strand(t, (j - 1 + .5) * g, y)
    t.turn = True
def pale(t):
    t.night and t.lamp(54, 6, 900, '#ffe0b8', .95)
    y = 6.; t.shadow(box(-30, y - 1, 130, 2.2), 1.3, .8, .75, (.2, .2, .35)); t.area(box(-30, y - 1.45, 130, 2.9), '#5b4a58', 0, 'laid', .8, 10, under=1, shadow=.1)
    for i in range(20): t.thing(lambda s, x, yy: s.many([x - 2.3], [yy + .62], [x], [yy], [x + 2.3], [yy - .62], 1.5, '#fff4d8', twist=.6, arch=.3, shadow=.2), i * 3. + 1.5, y - .1, 6, seed=1)
def small(draw, w, h, night, path, rim=1., glow=None, **k):
    def d(t):
        if night: t.lamp(w / 2, h * .5, max(w, h) * 2.2, '#ffe0b8', .85 if not glow else glow)
        draw(t)
    put(finish(clear(d, w, h, 3, 3, night, 4), 3, None, rim, night=night, **k), f'{V}/{path}{N(night)}.png')
if __name__ == '__main__':
    what = sys.argv[1:] or ['pins', 'scale', 'days', 'icon']
    for night in (False, True):
        if 'pins' in what:
            small(lambda t: goose_fly(t, 16.2, 17.6, -52, 35, .15, seed=2, shadow=False), 34, 34, night, 'map/pin-go', drop=(2.4, 1.6))
            for n, p, x in (('out', 'out', 16.4), ('plain', 'plain', 15.4), ('over', 'over', 17.6)): small(lambda t: goose_side(t, p, x, 31 if p == 'out' else 29.6 if p == 'plain' else 27.5, .25 if p != 'over' else .262), 34, 34, night, 'map/pin-' + n)
            small(lambda t: cottage(t, 16.4, 31, 27), 34, 34, night, 'map/pin-home', glow=1.)
        if 'scale' in what:
            for fn, n in ((rope, 'rope'), (pale, 'thread')): put(clear(fn, 60, 12, 3, 3, night, 4, cls=lambda w, h, **k: Round(w, h, rim=24, **k)), f'{V}/worth/{n}{N(night)}.png')
            small(lambda t: stake(t, 5.6, 2.4, 32, 5.2, RED, .28, 13.4), 12, 34, night, 'worth/peg', .7); small(lambda t: cottage(t, 10.6, 20.4, 18.6), 22, 22, night, 'worth/house', .8, 1.); small(lambda t: cottage(t, 10.6, 20.4, 18.6, False), 22, 22, night, 'worth/house-dark', .8)
            for k, n in (('full', 'wave'), ('half', 'wave-half'), ('none', 'wave-none')): small(lambda t: wave(t, k), 26, 26, night, 'worth/' + n, .9)
        if 'days' in what:
            small(lambda t: stake(t, 6.4, 8, 37.4, 4.2), 20, 40, night, 'weeks/day-peg', .6)
            def red(t): stake(t, 6.4, 3, 37.4, 6, RED, .46, 19); t.line([(9, 17), (12, 19), (14.4, 23)], [1.6, 1.1], '#e0432f'); t.line([(9, 17), (10.8, 20.6), (11.4, 25)], [1.6, 1.1], '#b82a22')
            small(red, 20, 40, night, 'weeks/day-peg-red', .6)
            def today(t): stake(t, 6.4, 2, 37.4, 4.6); t.area(curve(P((8, 3), (12, 2), (17.6, 5.6), (15, 8.4), (16.6, 12.6), (11.6, 11), (8, 12.4), (8, 3)), 4), ['#d9861a', '#f7b732', '#ffe58a'], 8, 'long', .65, 5, form=.8, pad=.5)
            small(today, 20, 40, night, 'weeks/day-peg-today', .6)
    if 'icon' in what:
        s = Sheet(256, 256, px=4, seed=5, cloth='#1f5a98', light=SUN); sw = lambda x, y: np.degrees(.28 * np.sin(x / 60 + 1) + .22 * np.cos(y / 44)) - 14
        s.area(box(-8, -8, 272, 272), lambda x, y: ramp(['#123d78', '#1c5a9e', '#2f7fbe', '#7cc0dc'], np.clip(.42 + (drift(x / 70 + 2, y / 26 + 4) - .5) * 1. + (drift(x / 30, y / 6) - .5) * .35 - (x + y - 256) / 1400, 0, 1)), sw, 'long', 3., 46, vary=.03, wild=.03, sheen=.3, arch=.2, shadow=.25, under=.95)
        goose_fly(s, 122, 134, -45, 268, .12, (26, 26), seed=3); s.save(f'{V}/icon.png')
