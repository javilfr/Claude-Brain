"""A Speedmaster Professional on an unfolded map of the country it comes from: Biel, the lake, the ridges of the Jura."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from crayon import *
from world import heights
import os; HERE = os.path.dirname(os.path.abspath(__file__))
px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, seed=7, inks='desk', light=(-1, -1))
# ---- the map: true heights round Biel, contour lines every 50 m, relief lit from the north-west
LAT, LON, KM = 47.23, 7.11, 26
hh = cv2.GaussianBlur(heights(LAT, LON, KM, s.W, s.H), (0, 0), 1.6 * px)
gy, gx = np.gradient(hh, KM * 1000 / s.W)
flat = cv2.GaussianBlur(np.hypot(gx, gy), (0, 0), 1.5 * px)
relief = np.clip(.5 + (gx + gy) * 1.6, 0, 1)
to = lambda la, lo: (195 + (lo - LON) * 111.32 * math.cos(math.radians(LAT)) * 390 / KM, 422 - (la - LAT) * 111.2 * 390 / KM)
shore = curve([to(*q) for q in ((47.131, 7.234), (47.115, 7.196), (47.097, 7.163), (47.083, 7.135), (47.066, 7.104), (47.055, 7.082), (47.046, 7.094), (47.054, 7.128), (47.052, 7.155), (47.066, 7.186), (47.084, 7.206), (47.103, 7.222), (47.121, 7.238))], 8, True)
lake = np.zeros((s.H, s.W), np.float32)
x_, y_, m_ = s.mask(shore)
lake[y_:y_ + m_.shape[0], x_:x_ + m_.shape[1]] = m_
wood = np.clip((flat - .16) * 9 + .7 * noise(s.H, s.W, 14 * px, 3, 3), 0, 1)
c = to_lab(mix('#f4ead0', '#cfd6a8', wood))
c[..., 0] += np.clip(.5 - relief, -.5, .2) * .26 * -1 * -1
c = mix(from_lab(c), '#a3c9c4', np.clip(lake, 0, 1))
s.area(box(0, 0, 390, 844), c, along=-45, rough=.05)
for step, wd, k in ((50, .62, .60), (250, 1.15, .9)):
    f = hh / step
    d = np.abs(f - np.round(f)) / np.maximum(np.hypot(*np.gradient(f)), 1e-4) / px     # points to the next contour
    m = np.clip(wd - d + .3, 0, 1) * (np.hypot(*np.gradient(f)) * px < .30) * (lake < .3) * (flat > .012)
    s.area((m.astype(np.float32), 0, 0), '#b5744f', rough=0, strength=k)
s.line(shore, .9, '#2f6283', closed=True, smooth=False)
aare = [to(*q) for q in ((47.045, 7.13), (47.06, 7.20), (47.088, 7.255), (47.115, 7.27), (47.125, 7.30), (47.14, 7.345), (47.165, 7.36), (47.18, 7.42))]
s.line(aare, 1.8, '#5d9bb0')
for road, w in (([(47.23, 7.21), (47.19, 7.235), (47.16, 7.255), (47.137, 7.247), (47.115, 7.262), (47.075, 7.31), (47.03, 7.33)], 2.6), ([(47.06, 7.06), (47.09, 7.13), (47.12, 7.19), (47.137, 7.247), (47.155, 7.29), (47.175, 7.33), (47.20, 7.40)], 2.0)):
    q = [to(*p) for p in road]
    s.line(q, w, '#7a5a48'), s.line(q, w * .62, '#ecc566' if w > 2.2 else '#f8f2e2')
r = np.random.default_rng(2)
s.strokes([(box(x, y, r.uniform(1.6, 3.6), r.uniform(1.4, 3)), None, '#3a3338') for x, y in np.float32(to(47.140, 7.250)) + r.normal(0, (11, 8), (120, 2))])
f = ('Cormorant Garamond', 600)
for t, la, lo, z, a, col, it in (('Biel', 47.150, 7.238, 17, 0, '#2a2228', 0), ('Bieler See', 47.072, 7.160, 14, -38, '#25506e', 1), ('Franches-Montagnes', 47.300, 6.978, 11, -28, '#6b3f2c', 1), ('Nidau', 47.114, 7.253, 10, 0, '#2a2228', 0), ('Erlach', 47.036, 7.088, 10.5, 0, '#2a2228', 0), ('Ins', 47.003, 7.106, 10.5, 0, '#2a2228', 0), ('Seeland', 47.022, 7.205, 17, -24, '#6b3f2c', 1), ('Montoz', 47.262, 7.262, 12, -24, '#6b3f2c', 1)):
    x, y = to(la, lo)
    s.words(t, (font(f[0], 600, bool(it))), z, x, y, col, 'middle', turn=a, track=.6)
# folds: each panel lies a little otherwise in the light
for x in (0, 130, 260):
    s.area(box(x, 0, 14, 844), '#7a6a66', soft=3, rough=.1, over=True, strength=.16)
    s.area(box(x - 5, 0, 5, 844), '#fbf5e6', soft=1.6, rough=0, strength=.55)
for y in (238, 640):
    s.area(box(0, y, 390, 12), '#7a6a66', soft=3, rough=.1, over=True, strength=.18)
    s.area(box(0, y - 4.5, 390, 4.5), '#fbf5e6', soft=1.4, rough=0, strength=.55)
# the title of the map is the title of the page
s.area(box(-4, -4, 208, 214), '#f7efdb', along=-45, rough=.04)
s.line(box(-6, -6, 206, 212), 1.5, '#2a2228', closed=True, smooth=False), s.line(box(-6, -6, 201, 207), .5, '#cc4a36', closed=True, smooth=False)
s.words('Swiss', 'Federo', 62, 22, 92, '#1f2129', weight=.5), s.words('watch', 'Federo', 62, 22, 144, '#1f2129', weight=.5)
s.words('Speedmaster Professional', ('Josefin Sans', 500), 14, 23, 172, '#1f2129', width=164), s.words('Wind it daily', ('Josefin Sans', 500), 14, 23, 190, '#1f2129')
# ---- the watch, seen from straight above, twelve o'clock up and turned a little
CX, CY, R0, TURN = 190, 456, 142, 21                             # R0: rim of the bezel
co, si = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
W = lambda p: np.float32([[CX + (a * co - b * si) * R0, CY + (a * si + b * co) * R0] for a, b in np.atleast_2d(np.float32(p))])   # in parts of the bezel, y down
ring = lambda q, n=90: W([(q * math.cos(t), q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
STEEL, DARK = '#b9b6b0', '#20222a'
def steel(shape, c=STEEL, along=TURN, **k): s.area(shape, c, along=along, mark=.6, length=26, rough=.22, **k)
def lug(sx, sy): return W(curve([(sx * a, sy * b) for a, b in ((.40, .80), (.51, .92), (.52, 1.17), (.60, 1.22), (.72, 1.20), (.80, 1.06), (.93, .72), (1.045, .34), (1.065, 0), (.9, 0))], 6))
link_ys = [1.00 + i * .26 for i in range(14)]
sh = [W([(-.5, -4.6), (.5, -4.6), (.5, 4.6), (-.5, 4.6)]), ring(1.05)] + [lug(a, b) for a in (-1, 1) for b in (-1, 1)]
s.shadow(sh, 15, .85), s.shadow(sh, 6, .8)
for sg in (-1, 1):
    for i, y in enumerate(link_ys):                             # the bracelet: brushed links, two thin polished bars between them
        w = .500 - .006 * i
        L = lambda a, b, y0, y1: W([(a, sg * y0), (b, sg * y0), (b, sg * y1), (a, sg * y1)])
        s.area(L(-w, w, y, y + .26), '#5d5b60', rough=.1)
        k = (.06 if sg < 0 else -.06) - .015 * i
        steel(L(-w, -.222, y + .012, y + 0.248), tone('#cfccc4', k)), steel(L(.222, w, y + .012, y + 0.248), tone('#a5a29e', k)), steel(L(-.172, .172, y + .012, y + 0.248), tone('#c3c0b9', k))
        for a in (-.220, .176):
            s.area(L(a, a + .044, y + .012, y + 0.248), '#f8f4ea', rough=0), s.area(L(a + .027, a + .044, y + .012, y + 0.248), '#44434c', rough=0)
        for a, b in ((-w, w),):
            s.line(L(a, b, y + (.25 if sg > 0 else .008), y + .26)[:2], 1.1, DARK, smooth=False), s.line(L(a, b, y + .03, y + .1)[:2], .8, '#fbf7ec', smooth=False)
for a in (-.46, .46):                                           # pushers and crown
    p = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
    steel(W([p(1.0, -.06), p(1.15, -.065), p(1.15, .06), p(1.0, .06)]), '#8f8c8a'), s.area(W([p(1.115, -.095), p(1.265, -.095), p(1.28, -.07), p(1.28, .07), p(1.265, .095), p(1.115, .095)]), '#c9c6be', round=8, edge=1, rough=.1)
    s.line(W([p(1.13, -.055), p(1.26, -.055)]), 2.6, '#fffaf0', 1.6)
s.area(W([(1.04, -.13), (1.20, -.145), (1.235, -.11), (1.235, .11), (1.20, .145), (1.04, .13)]), '#aaa7a2', round=9, edge=1.1)
s.strokes([(W([(1.06, y), (1.22, y)]), 1.5, DARK if i % 2 else '#fbf7ec', None) for i, y in enumerate(np.linspace(-.125, .125, 15))])
for a in (-1, 1):                                               # the lugs: brushed above, a polished bevel that twists along them
    for b in (-1, 1):
        o = lug(a, b)
        steel(o, tone('#c6c3bb', .15 if a < 0 else -.18), along=TURN + 90, edge=1.0)
        s.area(W(curve([(a * x, b * y) for x, y in ((1.065, .0), (1.045, .34), (.93, .72), (.80, 1.06), (.72, 1.20), (.69, 1.19), (.76, 1.0), (.87, .70), (1.0, .34))], 6)), '#fbf7ec' if a < 0 else '#6c6a70', rough=.1)
s.area(ring(1.02), '#8b8986', rough=.1), s.area(ring(1.012), '#efebe0', rough=.05), s.area(ring(.995), DARK, rough=.03)
BZ, WH, LUME = '#24252d', '#f4eedc', '#e9ecd2'
s.area(ring(.985), BZ, rough=.05, along=lambda x, y: np.degrees(np.arctan2(y - CY, x - CX)) + 90)
pt = lambda q, deg: W([(q * math.sin(math.radians(deg)), -q * math.cos(math.radians(deg)))])[0]
for v in (500, 400, 350, 300, 275, 250, 225, 200, 190, 180, 170, 160, 150, 140, 130, 120, 110, 100, 90, 85, 80, 75, 70, 65, 60):
    d = 21600 / v                                               # a tachymeter: the hand that stands here after one kilometre has done v an hour
    s.words(str(v), ('Archivo Narrow', 500), 7.7, *pt(.862, d), WH, 'middle', turn=d + TURN)
    if v != 60: s.area(oval(*pt(.835, d), .75), WH, rough=0)
for i, ch in enumerate('TACHYMÈTRE'):
    d = 7 + i * 3.35
    s.words(ch, ('Jost', 500), 6.6, *pt(.868, d), WH, 'middle', turn=d + TURN)
s.area(ring(.815), '#c9c6be', rough=.05), s.area(ring(.803), '#6c6a70', rough=.05), s.area(ring(.79), '#15161c', rough=.03)
s.area(ring(.735), '#25262d', rough=.06)
s.strokes([(np.stack([pt(.725, d), pt(.725 - (.055 if i % 5 == 0 else .030), d)]), .55 if i % 5 == 0 else .30, WH, None) for i in range(300) for d in [i * 1.2]])
for h in range(12):
    d = h * 30
    for off in ((-.030, .030) if h == 0 else (0,)):             # twelve is a double baton with two dots
        u, v = (pt(1, d) - pt(0, d)) / 1, (pt(1, d + 90) - pt(0, d + 90))
        s.strokes([(np.float32([np.float32((CX, CY)) + u * .625 + v * off, np.float32((CX, CY)) + u * .52 + v * off]), 4.1 if h else 3.6, LUME, None)], glow=True)
for x in (-.09, .09): s.area(oval(*W([(x, -.655)])[0], 1.7), LUME, rough=0)
def sub(x, y, texts, hand, n, long):                            # a small dial sunk into the large one
    c, q = W([(x, y)])[0], .205
    s.area(oval(*c, q * R0), '#191a20', rough=.04), s.line(oval(*c, q * R0), .4, '#4c4e58', closed=True, smooth=False)
    s.strokes([(np.stack([c + (pt(1, d) - pt(0, d)) * a for a in (q - .012, q - (.060 if i % long == 0 else .036))]), .5, WH, None) for i in range(n) for d in [i * 360 / n]])
    for t, d in texts:
        k = c + (pt(1, d) - pt(0, d)) * .108
        s.words(t, ('Michroma', 400), 6.6, *(k + np.float32([-si, co]) * 2.4), WH, 'middle', turn=TURN)
    u = pt(1, hand) - pt(0, hand)
    s.strokes([(np.stack([c - u * .045, c + u * .175]), 1.7, WH, .7)]), s.area(oval(*c, 2.6), WH, rough=0), s.area(oval(*c, .8), DARK, rough=0)
sub(-.335, 0, (('60', 0), ('20', 120), ('40', 240)), 168, 12, 4)
sub(.335, 0, (('30', 0), ('10', 120), ('20', 240)), 0, 30, 5)
sub(0, .335, (('12', 0), ('3', 90), ('6', 180), ('9', 270)), 0, 12, 3)
at = lambda x, y: W([(x, y)])[0]
s.words('Ω', ('Jost', 600), 17, *at(0, -.395), WH, 'middle', turn=TURN)
s.words('OMEGA', ('Jost', 600), 11.2, *at(0, -.305), WH, 'middle', turn=TURN, track=.5)
s.words('Speedmaster', ('Yellowtail', 400), 11.2, *at(0, -.232), WH, 'middle', turn=TURN)
s.words('PROFESSIONAL', ('Jost', 500), 6.4, *at(0, -.172), WH, 'middle', turn=TURN, track=.5)
s.words('SWISS MADE', ('Jost', 500), 3.6, *at(0, .772), WH, 'middle', turn=TURN)
def hand(deg, long, wide, tail):                                # white batons with a point, their lume a shade warmer
    u, v = pt(1, deg) - pt(0, deg), pt(1, deg + 90) - pt(0, deg + 90)
    c = np.float32((CX, CY))
    o = np.float32([c - v * wide * .5 - u * tail, c + v * wide * .5 - u * tail, c + v * wide * .5 + u * .1, c + v * wide + u * .16, c + v * wide + u * (long - .09), c + u * long, c - v * wide + u * (long - .09), c - v * wide + u * .16, c - v * wide * .5 + u * .1])
    s.shadow(o, 2.4, .9, colour='#05060a'), s.area(o, '#fbf6e8', rough=0, edge=.5), s.line(np.stack([c + u * .2, c + u * (long - .1)]), wide * R0 * 1.0, LUME)
hand(305, .43, .030, .08), hand(60, .665, .026, .08)            # eight minutes past ten
u = pt(1, 0) - pt(0, 0); c = np.float32((CX, CY))
s.strokes([(np.stack([c - u * .19, c + u * .715]), 1.15, '#fbf6e8', .6)])
v = pt(1, 90) - pt(0, 90)
s.area(np.stack([c + u * .43, c + u * .47 + v * .026, c + u * .55, c + u * .47 - v * .026]), LUME, rough=0), s.area(np.stack([c - u * .2 - v * .012, c - u * .2 + v * .012, c - u * .08 + v * .012, c - u * .08 - v * .012]), '#fbf6e8', rough=0)
s.area(oval(*c, 5.4), '#d8d4ca', round=3, edge=.6), s.area(oval(*c, 1.6), DARK, rough=0)
s.area(W(curve([(-.70, -.22), (-.60, -.44), (-.38, -.63), (-.10, -.72), (-.36, -.56), (-.56, -.38)], 6, True)), '#ffffff', rough=.1, soft=1.2, strength=.14)   # the glass
s.calm(ring(1.0))
s.save(os.path.join(HERE, f'watch{"" if px == 2 else "-try"}.png'))
