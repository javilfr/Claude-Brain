"""A writing desk from above, eight in the morning."""
import sys
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from card import *
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ph', '')
px = float(sys.argv[2]) if len(sys.argv) > 2 else 2
s = Sheet(390, 844, px=px, seed=7, low=.8)
box = lambda x, y, w, h, a=0: turned([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], x, y, a)
s.area([(-5, -5), (395, -5), (395, 850), (-5, 850)], '#c08d5c', along=90, strips=74, gap=.8, breaks=620, jitter=.05)
r = np.random.default_rng(3)
for _ in range(46):                                             # the grain, printed
    x, y, l = r.uniform(0, 390), r.uniform(-50, 844), r.uniform(60, 220); s.line([(x, y), (x + r.normal() * 2, y + l / 2), (x + r.normal() * 2, y + l)], r.uniform(.4, 1.1), '#b47f4f', end=.2, up=0)
# the blotter with its corners
B = (196, 486, 344, 470); s.area(box(*B), '#3f6c60', up=1.6); s.area(box(B[0], B[1], B[2] - 18, B[3] - 18), '#4a7a6c', up=.4)
for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    x, y = B[0] + i * (B[2] / 2 + 1), B[1] + j * (B[3] / 2 + 1); s.area([(x, y), (x - i * 40, y), (x, y - j * 40)], '#8a4f35', up=1.2)
# letters: envelopes under, the sheet on top
def envelope(x, y, w, h, a, colour, stamp=None, back=False, edge=False):
    P = lambda q: turned(np.array(q) * (w / 2, h / 2), x, y, a)
    s.area(P([(-1, -1), (1, -1), (1, 1), (-1, 1)]), colour, up=1.5)
    if edge:
        for n, k in enumerate(np.arange(-1, .99, .1)):
            for g in (-1, 1): s.area(P([(k, g), (k + .05, g), (k + .08, g * .91), (k + .03, g * .91)]), ('#c4502f', '#2f5f86')[n % 2], up=0)
    if back:
        s.area(P([(-1, 1), (-.08, .02), (.08, .02), (1, 1)]), lighter(colour, .10), up=.5); s.area(P([(-1, -1), (-.10, .22), (0, .30), (.10, .22), (1, -1)]), lighter(colour, .22), up=.9)
        c = P([(0, .2)])[0]; t = np.linspace(0, 2 * math.pi, 22, endpoint=False); s.area(np.stack([c[0] + np.cos(t) * 12 * (1 + .07 * np.sin(5 * t)), c[1] + np.sin(t) * 12 * (1 + .08 * np.cos(4 * t))], 1), '#a93a2c', up=1.6, round=3); s.area(oval(*c, 7.5), '#bb4a38', up=-0.0)
        return
    if stamp:
        k = [(u, -20) for u in np.linspace(-15, 15, 11)] + [(15, v) for v in np.linspace(-20, 20, 13)][1:] + [(u, 20) for u in np.linspace(15, -15, 11)][1:] + [(-15, v) for v in np.linspace(20, -20, 13)][1:-1]
        c = P([(.76, -.50)])[0]; q = np.array(k) * [[.93 if i % 2 else 1.03] for i in range(len(k))]; s.area(turned(q, *c, a), '#fdf8ea', up=.5); s.area(box(*c, 24, 34, a), '#8fc0c6', up=0)
        s.after(stamp, c[0] - 11, c[1] - 12, 23, sheets=5, detail=.8, up=.25, first=.3, turn=a)
    for i, t in enumerate(('Miss Ida Lind', 'The Old Bakery', 'by the harbour')): c = P([(-.42, .02 + .27 * i)])[0]; s.words(t, ('Caveat', 600), 16, *c, '#2b4a66', turn=a)
envelope(300, 690, 190, 118, 14, '#d9b98a', back=True)
envelope(116, 716, 204, 124, -9, '#f4ead6', stamp=PH + 'puffin.png', edge=True)
L = (190, 398, 262, 372, -2.5); s.area(box(L[0] + 5, L[1] + 7, L[2], L[3], 1.5), '#e6dcc8', up=.8); s.area(box(*L), '#fbf6ea', up=1.4)
at = lambda x, y: turned([(x, y)], L[0], L[1], L[4])[0]
for v in (-62, 62): s.fold([at(-131, v), at(131, v)], .7, 9)
s.words('Dear Ida,', ('Fraunces', 700), 48, *at(-108, -96), '#23486a', turn=L[4])
s.words('Three letters to answer before the post.', ('Inter', 500), 12, *at(-107, -70), '#3a4a58', turn=L[4])
for i, t in enumerate(('the swallows are back under the roof,', 'and this morning the harbour was', 'so still that the boats stood double.', 'I am keeping your')): s.words(t, ('Caveat', 500), 17.5, *at(-107, -30 + 27 * i), '#2b4a66', turn=L[4])
# the pen, where the writing stopped
def pen(x, y, a, l):                                            # nib at x, y
    P = lambda q: turned(np.array(q) * l, x, y, a); s.area(P([(0, 0), (.05, -.016), (.115, -.018), (.115, .018), (.05, .016)]), '#d8b25a', up=1.5); s.line(P([(.015, 0), (.075, 0)]), .5, '#6b5426', up=0)
    s.area(P(curve([(.11, -.020), (.17, -.026), (.45, -.036), (.62, -.036)], 6).tolist() + curve([(.62, .036), (.45, .036), (.17, .026), (.11, .020)], 6).tolist()), '#24384a', up=4, round=4); s.area(P([(.60, -.040), (.635, -.040), (.635, .040), (.60, .040)]), '#d8b25a', up=.6, round=3)
    s.area(P([(.635, -.037), (.92, -.032), (1, -.022), (1, .022), (.92, .032), (.635, .037)]), '#2d4860', up=.6, round=4)
pen(*at(18, 52), 34, 168)
# spectacles, after a pair of 1800 in Cleveland
def glasses(x, y, a, k):
    P = lambda q: turned(np.array(q, F), x, y, a, k); c = '#7a4a2c'
    for g in (-1, 1): s.line(P([(g * 54, -4), (g * 53, -50), (g * 50, -78), (g * 41, -98)]), 3 * k, c, up=2.5, drape=False)
    for g in (-1, 1):
        o = P(oval(g * 28, 0, 23)); s.area(o, lambda X, Y: s.C[np.clip((Y * s.px).astype(int), 0, s.H_ - 1), np.clip((X * s.px).astype(int), 0, s.W_ - 1)] * .80 + .20 * F([.93, .98, 1.]), up=.2)
        s.area(P(oval(g * 28, 0, 24.5)), c, up=2.6, holes=[P(oval(g * 28, 0, 21.3))]); s.line(P([(g * 28 - 11, 6), (g * 28 + 3, -12)]), 1.6, '#ffffff', end=.4, up=0)
        s.area(P([(g * 51, -5), (g * 56, -5), (g * 56, 3), (g * 51, 3)]), c, up=2.8)
    s.line(P([(-6, -4), (-3, -10), (3, -10), (6, -4)]), 3 * k, c, up=3, drape=False)
glasses(286, 574, 164, .98)
# coffee
x, y = 322, 116; s.area(oval(x, y, 60), '#e9e2d2', up=2.5, round=5); s.area(oval(x, y, 41), '#d8cfbc', up=0); s.area(turned([(20, -7), (62, -6), (68, 0), (62, 6), (20, 7)], x, y, 128), '#d9663f', up=6, round=4)
s.area(oval(x, y, 38), '#d9663f', up=9, round=4); s.area(oval(x, y, 33.5), '#f7efe0', up=.2); s.area(oval(x, y, 31.5), '#5b3522', up=-3); s.area(oval(x + 1, y + 1, 27), '#6f4329', up=0); s.line(curve([(x - 14, y - 12), (x - 2, y - 19), (x + 12, y - 14)], 6), 2.4, '#a9764c', end=.4, up=0)
# the plant from above, after a Pilea
x, y = 62, 106; s.area(oval(x, y, 46), '#c26b45', up=8, round=4); s.area(oval(x, y, 40), '#8f4a30', up=.1); s.area(oval(x, y, 38), '#4a3527', up=-3)
for ring, (n, d, l) in enumerate(((9, 60, 40), (7, 36, 35), (5, 15, 26))):
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.18, .18) + ring * .4) / n; q = (x + math.cos(a) * d, y + math.sin(a) * d); z = l * r.uniform(.82, 1.12)
        s.line([(x, y), ((x + q[0]) / 2 + r.normal() * 2, (y + q[1]) / 2), q], 1.8, '#9cb56a', up=1.5, drape=False); s.leaf('round', q[0] - math.cos(a) * z * .35, q[1] - math.sin(a) * z * .35, z, math.degrees(a) + r.normal() * 12, ('#2f7050', '#418a5c', '#5fa468')[ring], up=2.5, seed=i, rib='#a9cf8a')
# scissors, after an old pair in Cleveland: two blades that cross at the screw
def scissors_at(x, y, a, k):
    for g, c in ((1, '#8b9aa3'), (-1, '#b9c5ca')):
        P = lambda q: turned(np.array(q, F) * (g, 1), x, y, a + g * 7, k)
        s.area(P(curve([(5, -8), (7, 0), (5, 14), (0, 104)], 6).tolist() + [(-3, 60), (-5, 10), (-6, -6)]), c, up=1.6); s.area(P([(-4, 12), (0, 12), (-.6, 88), (-2.6, 58)]), lighter(c, .3), up=0)
        s.area(P(ribbon(curve([(-1, 2), (-4, -18), (-11, -34)], 6), 10, 7)), '#2f3f4c', up=1.6); o = turned(oval(0, 0, 15, 22), -20, -52, -24); q = turned(oval(0, 0, 9.5, 16), -20, -52, -24)
        s.area(P(o), '#2f3f4c', up=2.6, holes=[P(q)]); s.line(P(turned(oval(0, 0, 13, 20)[38:56], -20, -52, -24)), 1.3 * k, '#6d8290', end=.4, up=0)
    s.area(oval(x, y, 4 * k), '#d8b25a', up=1, round=2)
scissors_at(312, 722, 22, .86)
s.sunlight([turned(np.array([(0, 0), (120, 0), (120, 250), (0, 250)]) @ np.array([[1, .30], [-.42, 1]]), 40 + 130 * i - 118 * j, 20 + 40 * i + 268 * j) for i in range(4) for j in range(-1, 4)], 4, .34)
s.save(sys.argv[1] if len(sys.argv) > 1 else 'desk.png')
