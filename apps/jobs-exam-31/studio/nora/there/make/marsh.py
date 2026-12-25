"""Ribe from Slotsbanken, the castle mound of Riberhus, looking south-east over the water, late December, about twenty past eight: every kind of thing is a function that can be called again.
All in points of the phone, y down. Hand: LOOK/hands/crayon.py (six stones), people: LOOK/hands/people.py."""
import os, sys, math, json
LOOK = os.environ.get('LOOK', 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/Claude-Brain/kits/look')
sys.path.insert(0, LOOK + '/hands')
import numpy as np, cv2
from crayon import *
from crayon import noise, curve, mix, rgb, to_lab, from_lab
import people
from people import figure, A, G, pose

INKS_DAWN = ['#f6b94c', '#d6523c', '#86bfd0', '#1c5479', '#b99fa4', '#171d36']
CREAM, RIBBON = '#fff3d6', '#ffc928'
HOR = 326.                                    # eye level
YB = 340.                                     # where the town's gardens meet the flood

import inspect, textwrap, crayon as _cr
_src = textwrap.dedent(inspect.getsource(_cr.Sheet.pull)).replace("film = np.clip((.40 if px > 1.5 else .58) + .22 * busy", "film = np.clip((s.film if np.ndim(s.film) == 0 else s.film) + .15 * busy").replace("film * np.clip(c, 0, 1) + (1 - film) * a", "film * np.clip(c, 0, 1) + (1 - film) * a")
exec(compile(_src, 'pull', 'exec'), _cr.__dict__); _pull = _cr.__dict__.pop('pull')
class Dawn(_cr.Sheet):
    """the same six stones on a smoother paper and with more ink: at dawn bare paper would glitter in the deep blues"""
    film = .78
    pull = _pull

def stops(v, table):
    """colours between stops in Lab; v any array"""
    ks = np.float32([k for k, _ in table]); cs = np.stack([to_lab(rgb(c)) for _, c in table])
    return from_lab(np.stack([np.interp(v, ks, cs[:, i]) for i in range(3)], -1).astype(np.float32))

def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- sky
def sky(s, y1=YB, glow=(60, 330), clear=212):
    """dawn under a lid of stratus: deep blue where the words stand, the fire low in the south-east. clear: above it the bars stay faint"""
    H, W = int(y1 * s.px), s.W
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / s.px
    wob = 7 * noise(H, W, (26 * s.px, 120 * s.px), 5, 3)
    e = np.exp(-((X - glow[0]) / 230) ** 2)
    v = Y + wob + (e - .5) * 26 * sm(170, 300, Y)
    c = stops(v, [(0, '#1b4767'), (90, '#1d4b6d'), (170, '#2a637f'), (210, '#458091'), (236, '#9dbba8'), (258, '#f0d595'), (288, '#f8b267'), (318, '#ee7d4e'), (345, '#d85f49')])
    q = to_lab(c)
    # long bars of stratus, thinner and closer towards the horizon, each lit from under
    per = 1 / np.maximum(HOR + 40 - Y, 18)
    u = np.log(np.maximum(HOR + 40 - Y, 18)) * 90
    n = np.zeros_like(Y)
    big = noise(700, W, (17, 95 * s.px), 11, 4)
    row = np.clip(u - u.min(), 0, 690)
    n = cv2.remap(big.astype(np.float32), (X * s.px).astype(np.float32), row.astype(np.float32), 1)
    n2 = cv2.remap(big.astype(np.float32), (X * s.px).astype(np.float32), np.clip(row - 5.5, 0, 690).astype(np.float32), 1)
    bar = sm(.18, .62, n) * sm(120, 230, Y) * (1 - .55 * sm(296, 324, Y))
    rim = np.clip(sm(.1, .5, n2) * (1 - sm(.18, .62, n)), 0, 1) * sm(208, 250, Y)
    dark = to_lab(stops(Y, [(0, '#1d4464'), (200, '#2f5a77'), (240, '#54627f'), (280, '#8c5f73'), (320, '#a4505a')]))
    lit = to_lab(stops(Y, [(200, '#e8b79a'), (250, '#ffd98f'), (300, '#ffb35f'), (325, '#f58a50')]))
    q = q + (dark - q) * (bar * .8)[..., None]
    q = q + (lit - q) * (rim * .75 * (.35 + .65 * e))[..., None]
    faint = sm(.0, .8, n) * (1 - sm(150, 215, Y)) * .30
    q[..., 0] -= faint * .05
    s.air = rgb('#c98a76')
    s.area(box(0, 0, s.w, y1), from_lab(q.astype(np.float32)), along=lambda x, y: -4 + 9 * np.sin(x / 70 + y / 40), mark=1.3, length=38, rough=.085)

# ---------------------------------------------------------------- the town, traced from the photograph taken on this bank
KT = .115
def Z1(p, x0=12, yb=930): return np.float32([[(x - x0) * KT, YB + (y - yb) * KT] for x, y in p])
def Z2(p): return Z1([(x + 1560, y) for x, y in p])

def wall(s, p, c, along=88): s.area(p, c, along=along, rough=.12, length=7)
def roof(s, p, c, rows=True):
    """p: ridge left, ridge right, eave right, eave left, ... tiles as fine courses that follow the slope"""
    s.area(p, c, along=80, rough=.16, length=8)
    a, b, d, e = p[0], p[1], p[2], p[-1]
    n = max(2, int(np.linalg.norm(e - a) / 1.75)); L = []
    r = s.rng()
    for i in range(1, n):
        t = i / n; q0, q1 = a + (e - a) * t, b + (d - b) * t
        k0, k1 = sorted(r.uniform(0, 1, 2)); k0 *= .3; k1 = .7 + .3 * k1
        L.append(([q0 + (q1 - q0) * k0, q0 + (q1 - q0) * k1], .28, tone(c, -.42), .2))
    m = max(2, int(np.linalg.norm(b - a) / 2.6))
    for i in range(1, m):
        t = (i + r.uniform(-.2, .2)) / m; q0, q1 = a + (b - a) * t, e + (d - e) * t; k = r.uniform(0, .5)
        L.append(([q0 + (q1 - q0) * k, q0 + (q1 - q0) * min(1, k + r.uniform(.25, .5))], .3, tone(c, r.choice([-.35, .28])), .15))
    s.strokes(L)
    s.strokes([([a, b], .55, tone(c, .38), .4), ([e, d], .6, tone(c, -.7), .5)])
def win(s, x, y, w, h, lit=False, two=True, z=Z1):
    q = z([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    s.area(q, '#d9c6bd' if not lit else '#f3dcae', rough=.05)
    i = np.float32([[.4, .4], [-.4, .4], [-.4, -.4], [.4, -.4]])
    s.area(q + i, '#ffcf62' if lit else '#33465f', rough=.05)
    if two:
        m = (q[0] + q[1]) / 2; s.strokes([([m, (q[2] + q[3]) / 2], .42, '#f0dcc0' if not lit else '#b8703c', .42)])
def chimney(s, x, y, w, h, c='#7d4038', z=Z1):
    s.area(z([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), c, rough=.1)
    s.area(z([(x - 3, y), (x + w + 3, y), (x + w + 3, y + 7), (x - 3, y + 7)]), tone(c, .3), rough=.1)

def cathedral(s):
    st, sh, br, bd = '#a98a80', '#6d5f6d', '#a9553f', '#6c3b43'
    # crossing spire
    s.area(Z1([(998, 192), (1007, 262), (1013, 325), (1018, 364), (979, 364), (984, 325), (990, 262)]), '#2c5b58', along=88, rough=.1)
    s.area(Z1([(998, 192), (1000, 262), (998, 364), (979, 364), (984, 325), (990, 262)]), '#6f9c84', along=88, rough=.1)
    s.strokes([(Z1([(997, 200), (996, 168)]), .5, '#1b2338', .4), (Z1([(989, 180), (1003, 178)]), .6, '#1b2338', .4), (Z1([(976, 332), (1020, 332)]), .5, '#1b2338', .4)])
    # choir gable, transept roof, nave
    s.area(Z1([(1010, 437), (1195, 437), (1185, 500), (985, 500), (1010, 470)]), '#35434f', rough=.12)
    s.area(Z1([(1000, 355), (1194, 355), (1194, 440), (1032, 440)]), '#2f6d62', along=86, rough=.16)
    s.strokes([(Z1([(x, 357), (x + 6 + (1100 - x) * .06, 438)]), .3, '#1f4a4c', .25) for x in range(1012, 1190, 15)] + [(Z1([(1000, 355), (1194, 355)]), .55, '#8fb79b', .5)])
    s.area(Z1([(904, 352), (992, 352), (1034, 438), (950, 438)]), '#7fae8f', along=86, rough=.16)
    s.strokes([(Z1([(x, 354), (x + 44, 437)]), .3, '#4d8672', .25) for x in range(914, 990, 13)] + [(Z1([(904, 352), (992, 352)]), .6, '#d9e2ad', .5)])
    s.area(Z1([(904, 354), (950, 438), (950, 500), (850, 500), (850, 443)]), st, along=88, rough=.14)
    s.strokes([(Z1([(x, 436 - 66 * (1 - abs(x - 902) / 52)), (x, 470)]), .4, '#75606a', .3) for x in range(864, 948, 11)] + [(Z1([(850, 443), (904, 354)]), .7, '#e2c3a0', .5), (Z1([(904, 354), (950, 438)]), .6, '#4c4353', .5)])
    s.area(Z1([(950, 438), (1034, 438), (1022, 500), (950, 500)]), '#7c6a70', rough=.12)
    # the southern tower with its folded helm, behind
    s.area(Z1([(1320, 262), (1383, 262), (1386, 332), (1322, 330)]), '#8d6b66', rough=.12)
    s.area(Z1([(1345, 184), (1356, 326), (1321, 262)]), '#b98a70', along=80, rough=.12)
    s.area(Z1([(1345, 184), (1384, 312), (1356, 328)]), '#6a4a53', along=80, rough=.12)
    s.strokes([(Z1([(1345, 186), (1344, 142)]), .45, '#1b2338', .35), (Z1([(1338, 154), (1350, 153)]), .6, '#1b2338', .4)] + [(Z1([(x, 268), (x, 300)]), .8, '#2a2f47', .7) for x in (1329, 1338, 1366, 1375)])
    # the western roof and gable
    s.area(Z1([(1322, 330), (1386, 330), (1342, 440), (1304, 440)]), '#4f8d78', along=100, rough=.14)
    s.area(Z1([(1386, 332), (1408, 388), (1404, 500), (1330, 500), (1342, 436)]), '#9a7a75', along=88, rough=.14)
    s.strokes([(Z1([(x, 380 + abs(x - 1384) * 1.1), (x, 455)]), .4, '#5f4f5e', .3) for x in range(1352, 1404, 10)])
    # the great brick tower: the left side takes the dawn, the face to us lies in the shade
    L, R = [(1200, 134), (1266, 127), (1266, 470), (1190, 480), (1192, 292), (1200, 288)], [(1266, 127), (1317, 140), (1319, 290), (1321, 470), (1266, 470)]
    s.area(Z1(L), '#c56a47', along=2, rough=.2, length=5)
    s.area(Z1(R), bd, along=2, rough=.2, length=5)
    r = s.rng(); q = []
    for y in range(150, 462, 9):
        q.append((Z1([(1201 + r.uniform(0, 25), y), (1262 - r.uniform(0, 25), y - 2)]), .3, tone('#c56a47', r.choice([-.4, .25])), .2))
        q.append((Z1([(1268 + r.uniform(0, 14), y - 2), (1315 - r.uniform(0, 14), y + 2)]), .3, tone(bd, r.choice([-.4, .22])), .2))
    s.strokes(q)
    s.area(Z1([(1199, 130), (1266, 123), (1318, 136), (1318, 148), (1266, 139), (1199, 146)]), '#3a2d42', rough=.08)
    for x, y0, y1, w in ((1236, 220, 284, 15), (1213, 234, 284, 7), (1256, 232, 282, 6), (1233, 300, 344, 13), (1294, 224, 282, 13), (1278, 236, 280, 5), (1309, 238, 282, 5), (1292, 302, 344, 11)):
        s.area(Z1([(x - w / 2, y1), (x - w / 2, y0 + w * .8), (x, y0), (x + w / 2, y0 + w * .8), (x + w / 2, y1)]), '#241f38', rough=.05)
        s.strokes([(Z1([(x - w / 2 - 2, y1 + 2), (x + w / 2 + 2, y1 + 2)]), .45, '#e8a779' if x < 1266 else '#8d5b57', .4)])
    for x in (1214, 1254, 1280, 1308): s.area(oval(*Z1([(x, 203)])[0], .55), '#f0cfa2', rough=0)
    s.strokes([(Z1([(1192, 291), (1266, 288)]), .8, '#e69a68', .6), (Z1([(1266, 288), (1320, 292)]), .7, '#8f5550', .5), (Z1([(1200, 136), (1200, 288), (1193, 296), (1191, 470)]), .8, '#ffc083', .7), (Z1([(1262, 126), (1262, 80)]), .75, '#f3dcc0', .4)])
    s.area(Z1([(1245, 392), (1300, 432), (1306, 500), (1180, 500), (1192, 450)]), '#8d6560', rough=.12)
    s.area(Z1([(1245, 390), (1262, 396), (1228, 436), (1196, 452)]), '#356a62', rough=.12)

def crown(s, x, y, w, h, c='#5d4456', seed=1, hi='#c98a63'):
    """a winter tree: a stem that forks and forks, the finest twigs a haze that ends in a round crown"""
    r = np.random.default_rng(seed); L = []
    def go(px_, py_, a, l, wd, k):
        q = [px_ + math.cos(a) * l, py_ + math.sin(a) * l]
        mid = [(px_ + q[0]) / 2 + r.normal(0, l * .06), (py_ + q[1]) / 2 + r.normal(0, l * .06)]
        out = ((q[0] - x) / (w / 2)) ** 2 + ((q[1] - (y - h * .58)) / (h * .46)) ** 2
        L.append((curve([[px_, py_], mid, q], 3), wd, mix(c, hi, .0 if k > 1 else r.uniform(0, .5) * (1 if q[0] < x else .4)), wd * .62))
        if k == 0 or out > 1.1: return
        for _ in range(3 if k > 1 else 4): go(*q, a + r.normal(0, .48) - .10 * math.sin(a + math.pi / 2) * 0, l * r.uniform(.62, .86), max(.18, wd * .62), k - 1)
    for i in range(3):
        go(x + r.normal(0, w * .03), y, -math.pi / 2 + (i - 1) * .42 + r.normal(0, .1), h * .30, max(.5, h * .035), 5)
    s.strokes(L[::-1])

def shrub(s, x, y, w, h, c, seed=1, hi=None):
    """a clipped or a grown bush, by short strokes that turn round its mass: dark underneath, lit left above"""
    r = np.random.default_rng(seed); n = int(w * h * .62) + 14; L = []
    u, v = r.uniform(-1, 1, n), r.uniform(0, 1, n)
    for a, b in sorted(zip(u, v), key=lambda q: -q[1] * 0 + q[1]):
        t = math.sqrt(max(0, 1 - a * a)) * (1 + .12 * math.sin(a * 7 + seed)); X, Y = x + a * w / 2, y - b * h * t
        k = b * .7 - a * .25 + r.normal(0, .22)
        col = tone(c, -.6 + k * .75) if k < .72 or hi is None else mix(c, hi, .6)
        an = -math.pi / 2 + a * 1.0 + r.normal(0, .5); l = r.uniform(1.2, 2.6)
        L.append(([[X, Y], [X + math.cos(an) * l, Y + math.sin(an) * l]], r.uniform(.7, 1.4), col, .4))
    s.area(np.concatenate([curve([[x - w / 2, y], [x - w * .42, y - h * .5], [x, y - h * .8], [x + w * .42, y - h * .5], [x + w / 2, y]], 6)]), tone(c, -.55), rough=.2)
    s.strokes(L)

def town(s):
    o, d, dk = '#b9553a', '#8c4038', '#5b3140'
    for x, y, w, h, sd in ((40, 470, 60, 62, 3), (1428, 470, 190, 86, 4)): crown(s, *Z1([(x, y)])[0], w * KT, h * KT * 1.15, seed=sd)
    # long red house, its turret, the small brick tower
    s.area(Z1([(526, 362), (498, 414), (556, 416)]), '#a04a38', rough=.12)
    s.strokes([(Z1([(526, 366), (526, 345)]), .4, '#1b2338', .3)])
    roof(s, Z1([(80, 404), (588, 414), (600, 480), (600, 520), (90, 516)]), o)
    wall(s, Z1([(-20, 512), (604, 516), (604, 650), (-20, 650)]), '#7d5254')
    for x in (132, 210, 290, 374): win(s, x, 468, 34, 32, x == 290)
    s.area(Z1([(700, 404), (763, 404), (763, 500), (700, 500)]), '#8f4a40', rough=.14)
    s.area(Z1([(731, 372), (768, 408), (697, 408)]), '#343a50', rough=.1)
    for x in (712, 742): s.area(Z1([(x, 446), (x, 428), (x + 5, 420), (x + 10, 428), (x + 10, 446)]), '#262338', rough=0)
    cathedral(s)
    s.area(np.float32([[-2, YB], *Z1([(-10, 560), (600, 560), (820, 500), (1100, 520), (1440, 500), (1640, 560)]), *Z2([(500, 560), (800, 540), (1060, 560), (1240, 540), (1640, 580), (1990, 590)]), [392, YB]]), '#5f3a45', along=85, rough=.2)
    roof(s, Z1([(600, 448), (700, 456), (820, 480), (820, 520), (600, 520)]), d)
    # roofs behind, right of the church
    for p, c in (([(1500, 405), (1700, 410), (1640, 500), (1440, 480)], d), ([(1350, 452), (1470, 458), (1450, 500), (1330, 500)], dk), ([(1190, 460), (1320, 462), (1340, 510), (1165, 508)], d), ([(1330, 482), (1470, 482), (1410, 560), (1290, 545)], dk), ([(1470, 488), (1640, 490), (1500, 575), (1400, 572)], d), ([(1145, 508), (1270, 512), (1262, 560), (1120, 556)], o)):
        roof(s, Z1(p), c)
    for x, y in ((1552, 392), (1255, 490), (1324, 505), (1120, 510)): chimney(s, x, y, 14, 26)
    crown(s, *Z1([(905, 560)])[0], 27, 14, seed=8); crown(s, *Z1([(1075, 560)])[0], 17, 14, seed=9)
    # middle row: the slate roof, the house with the dormer
    s.area(Z1([(0, 530), (135, 530), (150, 640), (0, 640)]), '#4c5063', rough=.14)
    roof(s, Z1([(228, 512), (540, 516), (556, 645), (228, 640)]), '#4a5166')
    s.area(Z1([(415, 580), (450, 568), (488, 578), (484, 634), (456, 632), (418, 600)]), '#d8c0b6', rough=.08); win(s, 456, 588, 24, 40, True)
    chimney(s, 350, 486, 18, 34)
    s.area(Z1([(555, 640), (586, 502), (602, 645), (602, 760), (555, 760)]), '#5a4a5a', rough=.14)
    roof(s, Z1([(585, 500), (826, 506), (836, 560), (760, 646), (602, 646)]), o)
    wall(s, Z1([(602, 646), (745, 646), (735, 800), (602, 800)]), '#b9a09f')
    for x in (612, 640, 668, 696): win(s, x, 684, 20, 40, x == 640)
    s.area(Z1([(690, 588), (728, 556), (756, 582), (752, 645), (702, 642)]), '#d9c3b8', rough=.08); win(s, 706, 596, 36, 40)
    chimney(s, 682, 474, 18, 36)
    # white gables on the right, behind
    s.area(Z2([(800, 480), (990, 480), (930, 530), (800, 530)]), '#6d7388', rough=.12)
    s.area(Z2([(998, 476), (1056, 524), (1050, 640), (938, 640), (938, 530)]), '#c4b0b4', rough=.1); win(s, 980, 540, 36, 28, True, z=Z2)
    roof(s, Z2([(875, 520), (930, 530), (1040, 590), (940, 590)]), o); wall(s, Z2([(940, 590), (1046, 590), (1046, 690), (940, 690)]), '#8a5a50')
    roof(s, Z2([(1050, 504), (1180, 504), (1120, 590), (1050, 590)]), d)
    roof(s, Z2([(1680, 488), (1935, 488), (1990, 572), (1640, 562)]), d); wall(s, Z2([(1640, 562), (1990, 572), (1990, 700), (1640, 700)]), '#6d4848')
    chimney(s, 1785, 462, 24, 34, z=Z2)
    crown(s, *Z2([(395, 520)])[0], 30, 24, seed=21); crown(s, *Z2([(690, 520)])[0], 28, 26, seed=22); crown(s, *Z2([(860, 530)])[0], 34, 22, seed=23); crown(s, *Z2([(1040, 530)])[0], 26, 17, seed=24)
    roof(s, Z2([(1240, 468), (1536, 468), (1510, 560), (1500, 606), (1090, 600), (1185, 490)]), d)
    s.area(Z2([(1536, 468), (1640, 556), (1510, 558)]), '#a5583f', rough=.12)
    wall(s, Z2([(1090, 600), (1500, 606), (1500, 760), (1090, 760)]), '#7a4a46')
    for x in (1310, 1456): chimney(s, x, 432, 26, 42, z=Z2)
    for x in (1166, 1238, 1330): s.area(Z2([(x + 14, 560), (x + 40, 560), (x + 24, 588), (x - 4, 588)]), '#7f93a6' if x != 1238 else '#ffc75c', rough=.05)
    roof(s, Z2([(380, 512), (600, 500), (660, 640), (380, 650)]), '#9a4a3c'); wall(s, Z2([(380, 650), (660, 640), (660, 900), (380, 900)]), '#8a6a68')
    for x, l in ((430, 1), (500, 0), (570, 1)): win(s, x, 680, 30, 42, l, z=Z2)
    for x, l in ((960, 1), (1008, 0)): win(s, x, 620, 24, 40, l, z=Z2)
    for x, l in ((1120, 0), (1176, 1), (1236, 0)): win(s, x, 650, 30, 44, l, z=Z2)
    # the pointed houses: a deep roof and a gable each
    roof(s, Z2([(530, 420), (738, 418), (656, 512), (560, 600)]), dk)
    wall(s, Z2([(738, 418), (902, 692), (900, 860), (640, 860), (640, 528)]), '#cdb8b2')
    s.strokes([(Z2([(640, 528), (738, 418)]), .8, '#ffdca8', .6), (Z2([(738, 418), (902, 692)]), .7, '#6a5566', .6)])
    win(s, 728, 454, 14, 32, z=Z2); win(s, 712, 516, 40, 36, True, z=Z2); win(s, 774, 530, 16, 28, z=Z2); win(s, 812, 620, 28, 44, z=Z2); win(s, 700, 640, 30, 44, True, z=Z2)
    roof(s, Z2([(75, 412), (236, 412), (38, 690), (-120, 690)]), dk)
    wall(s, Z2([(236, 412), (388, 612), (388, 860), (38, 860), (38, 690)]), '#b86a58')
    s.strokes([(Z2([(38, 690), (236, 412)]), .9, '#ffc58c', .7), (Z2([(236, 412), (388, 612)]), .7, '#6a3a46', .6)])
    for x, y, w, h, l in ((224, 446, 22, 38, 0), (164, 530, 24, 38, 0), (212, 528, 48, 42, 1), (286, 530, 22, 36, 0), (104, 612, 50, 50, 1), (210, 612, 50, 50, 1), (320, 612, 40, 50, 0)): win(s, x, y, w, h, l, z=Z2)
    # front row on the left: ochre walls, brick semis with dormers
    roof(s, Z1([(-10, 580), (110, 578), (122, 728), (-10, 730)]), o)
    wall(s, Z1([(-10, 728), (124, 728), (124, 860), (-10, 860)]), '#d9a55f'); win(s, 26, 752, 32, 48, True)
    roof(s, Z1([(118, 636), (290, 640), (205, 728), (124, 728)]), o)
    wall(s, Z1([(124, 728), (232, 728), (232, 860), (124, 860)]), '#cbb6b0'); win(s, 134, 750, 30, 46)
    roof(s, Z1([(325, 565), (390, 565), (238, 704), (200, 732)]), dk)
    wall(s, Z1([(390, 565), (526, 692), (522, 860), (240, 860), (240, 704)]), '#e0ab5c')
    s.strokes([(Z1([(240, 704), (390, 565)]), .8, '#ffe0a0', .6), (Z1([(390, 565), (526, 692)]), .7, '#7c5650', .6)])
    win(s, 338, 646, 32, 46, True); win(s, 406, 646, 32, 46); win(s, 290, 752, 30, 44); win(s, 440, 752, 30, 44, True)
    s.area(Z1([(768, 545), (814, 706), (814, 860), (728, 860), (728, 700)]), '#6d3b40', rough=.16)
    wall(s, Z1([(812, 700), (1440, 700), (1440, 860), (812, 860)]), '#9a4f42', along=2)
    roof(s, Z1([(765, 543), (1096, 543), (1152, 702), (815, 710)]), o)
    roof(s, Z1([(1098, 543), (1386, 562), (1442, 702), (1160, 702)]), '#c0603f')
    s.strokes([(Z1([(1097, 541), (1156, 704)]), 1.0, '#6b3a40', .9)])
    s.area(Z1([(886, 610), (986, 608), (986, 668), (886, 674)]), '#dcc8bb', rough=.07)
    for x in (892, 914, 940, 962): win(s, x, 620, 17, 44, x in (914, 940), False)
    s.area(Z1([(843, 545), (955, 545), (992, 609), (884, 613)]), '#8d4238', rough=.14)
    s.area(Z1([(1250, 612), (1284, 588), (1308, 610), (1306, 666), (1264, 664)]), '#d6c0b4', rough=.07); win(s, 1270, 618, 30, 38, True)
    for x in (1014, 1064, 1374): s.area(Z1([(x, 622), (x + 26, 622), (x + 34, 644), (x + 8, 646)]), '#8ba3b0', rough=.05)
    win(s, 832, 726, 38, 38, True); win(s, 1030, 726, 30, 38); win(s, 1240, 726, 32, 36, True); win(s, 1326, 726, 30, 36)
    roof(s, Z2([(1400, 560), (1746, 565), (1850, 640), (1700, 768), (1375, 750), (1268, 722)]), '#93443a')
    wall(s, Z2([(1300, 742), (1375, 750), (1700, 768), (1700, 900), (1300, 900)]), '#c2b0b8')
    wall(s, Z2([(1775, 638), (1852, 640), (1900, 740), (1900, 900), (1700, 900), (1700, 768)]), '#d6c1bb')
    for x, l in ((1406, 0), (1486, 1), (1590, 1)): win(s, x, 784, 32, 54, l, z=Z2)
    win(s, 1772, 672, 18, 50, True, z=Z2); win(s, 1815, 672, 18, 50, z=Z2)
    # gardens: hedges of beech that keep their brown leaves, box, bare fruit trees
    crown(s, *Z1([(310, 880)])[0], 20, 19, '#6b3f45', 31); crown(s, *Z1([(535, 880)])[0], 15, 20, '#5b4450', 32); crown(s, *Z1([(975, 880)])[0], 19, 25, '#54405a', 33); crown(s, *Z1([(1560, 880)])[0], 20, 24, '#4f3f55', 34)
    crown(s, *Z2([(620, 900)])[0], 42, 44, '#4d3a50', 35); crown(s, *Z2([(1240, 880)])[0], 20, 30, '#6b4a50', 36); crown(s, *Z2([(1740, 900)])[0], 24, 24, '#5a4256', 37)
    r = np.random.default_rng(4)
    row = [(x, 900 + r.uniform(-8, 10), r.uniform(70, 170), r.uniform(50, 120), ['#4e5a43', '#8a5238', '#3f4c48', '#77593a', '#5b4a3c'][int(r.integers(5))]) for x in np.arange(-20, 3420, 72)]
    for i, (x, y, w, h, c) in enumerate(row):
        p = Z1([(x, y)])[0]; shrub(s, *p, w * KT, h * KT, c, 50 + i, '#d49a5c')
    shore(s)
    hedge(s, 0, 81, 9.5, '#7b4a35'); hedge(s, 88, 168, 8, '#4a5a42'); hedge(s, 192, 247, 8, '#7d5136')

def shore(s, y=YB):
    """the foot of the gardens: a dark edge and the straw of the reed that stands along the river"""
    r = np.random.default_rng(8); s.area(box(-2, y - 4, s.w + 4, 6), '#4a3338', rough=.2); L = []
    for x in r.uniform(-2, s.w + 2, 900):
        h = 6.5 * (.45 + .55 * abs(math.sin(x * .021 + 1) * math.sin(x * .057))) * r.uniform(.5, 1.2)
        L.append(([[x, y + .6], [x - h * .08, y - h * .6], [x - h * r.uniform(.05, .3), y - h]], .75, tone(['#d8a04a', '#c98a45', '#e6c27a', '#a8663a'][int(r.integers(4))], r.uniform(-.45, .1)), .3))
    s.strokes(L)

def hedge(s, x0, x1, h, c, y=YB - 3.5):
    r = np.random.default_rng(int(x0) + 5); top = y - h
    s.area(np.float32([[x0, y], [x0 + .6, top + .8], *[[x, top + r.normal(0, .35)] for x in np.linspace(x0 + 3, x1 - 3, 14)], [x1 - .6, top + .8], [x1, y]]), tone(c, -.25), along=80, rough=.25, length=4)
    L = []
    for _ in range(int((x1 - x0) * h * .55)):
        X, b = r.uniform(x0, x1), r.uniform(0, 1); a = r.uniform(0, 6.3); l = r.uniform(.8, 1.7)
        L.append(([[X, y - b * h], [X + math.cos(a) * l, y - b * h + math.sin(a) * l]], r.uniform(.6, 1.1), tone(c, -.55 + b * .8 + r.normal(0, .2)), .3))
    s.strokes(L); s.strokes([([[x0 + 1, top], [x1 - 1, top]], .5, tone(c, .4), .3)])

# ---------------------------------------------------------------- water
def flood(s, y0=YB, tint='#1f4f70'):
    """the drowned meadow: sky and town turned over in it, a breath of wind here and there"""
    s.mirror(y0, s.h, tint=tint, still=.62, depth=.34, squash=1.0, seed=6)
    r = np.random.default_rng(12); L = []
    # catspaws: thin close strokes in patches, never where words will stand
    for x, y, w, h, n, c in ((70, 334, 160, 5, 60, '#f3c08a'), (300, 338, 160, 7, 70, '#e8a98a'), (330, 398, 130, 12, 36, '#7fb0bd'), (40, 420, 110, 10, 20, '#7fb0bd'), (200, 366, 260, 14, 44, '#d9a48e')):
        for _ in range(n):
            X, Y = x + r.normal(0, w / 3), y + r.normal(0, h / 2); l = r.uniform(3, 12) * (.4 + (Y - HOR) / 70)
            L.append(([[X - l / 2, Y], [X, Y - .25], [X + l / 2, Y + .1]], .1, c, .1, .35 + (Y - HOR) / 260))
    s.strokes([q for q in L if q[0][0][1] > y0 + 1])

# ---------------------------------------------------------------- grass, reed, rush
BLADES = ('#d8a04a', '#c07a38', '#e6c27a', '#8a6a35', '#6f7a3e', '#a8552f', '#59663a')
def blades(x, y, h, r, cols=BLADES, lean=-.20, w=.09, n=1, frost=0.):
    """one tuft's strokes: each blade bends its own way, some are broken; returned for s.strokes"""
    L = []
    for _ in range(n):
        H = h * r.uniform(.45, 1.1); b = r.normal(lean, .34); X = x + r.normal(0, h * .12)
        c = rgb(cols[int(r.integers(len(cols)))]); c = tone(c, r.uniform(-.35, .2))
        p = [[X, y], [X + b * H * .22, y - H * .55], [X + b * H * .75, y - H * .95]]
        if r.random() < .28: p.append([X + b * H * 1.25 + H * .1 * np.sign(b), y - H * r.uniform(.6, .85)])
        L.append((curve(p, 4), h * w * r.uniform(.6, 1.1), c, .12))
        if frost and r.random() < frost:
            q = curve(p, 4); L.append((q[len(q) // 2:], h * w * .45, '#f4dfc4', .1))
    return L

def tongue(s, spine, thick, seed=1, size=9, dens=1.0, dark='#3a3340'):
    """a spit of drowned meadow: a low dark edge, tussocks upon it from far to near, everything given back by the water"""
    r = np.random.default_rng(seed); c = curve(spine, 14); n = len(c); t = np.linspace(0, 1, n)
    wd = thick(t) if callable(thick) else np.full(n, thick)
    up, lo = c - np.stack([0 * t, wd * .45], 1), c + np.stack([0 * t, wd * .55], 1)
    lo[:, 1] += .5 * np.sin(np.linspace(0, 40, n)) * wd / 8
    L0 = c[-1, 0] - c[0, 0]
    # its picture in the water: short upright strokes that lose themselves
    L = []
    for _ in range(int(abs(L0) * 1.5 * dens)):
        i = int(r.integers(n)); h = size * r.uniform(.4, 1.3) * (.3 + .7 * min(1, wd[i] / 7)); X = c[i, 0] + r.normal(0, 2); Y = lo[i, 1]
        for k in range(3):
            a, b = Y + h * (k / 3 + r.uniform(0, .1)), Y + h * (k / 3 + .24)
            L.append(([[X + r.normal(0, .5), a], [X + r.normal(0, .5), b]], r.uniform(.7, 1.5), mix(tone(BLADES[int(r.integers(5))], -.45), '#1f4666', .30 + .2 * k), .2))
    s.strokes(L)
    s.area(np.concatenate([up, lo[::-1]]), dark, along=0, rough=.18)
    s.strokes([(lo, .5, '#8fb2b8', .3, .7)])
    L = []
    pts = []
    for _ in range(int(abs(L0) * 2.1 * dens)):
        i = int(r.integers(n)); pts.append((up[i, 1] + (lo[i, 1] - up[i, 1]) * r.uniform(0, .92), c[i, 0] + r.normal(0, 1.5), wd[i]))
    for y, x, w in sorted(pts):
        k = .30 + .70 * min(1, w / 8)
        tuft = .65 + .55 * math.sin(x * .09 + seed) * math.sin(x * .23 + 2 * seed)
        L += blades(x, y + 1, size * k * max(.35, tuft + .2), r, n=3, frost=.16)
    s.strokes(L)

def reed(s, x, y, h, seed, plume=True, lean=-.10, col='#c79a52'):
    """one stalk of last summer's reed: joints, dry blades that hang to one side and break, a plume combed by the west wind"""
    r = np.random.default_rng(seed); b = lean + r.normal(0, .05)
    st = curve([[x, y], [x + b * h * .25, y - h * .5], [x + b * h, y - h]], 12); n = len(st); L = [(st, h * .0135 + .35, tone(col, -.35), .5), (st + [-.25 * h * .01, 0], h * .006 + .15, tone(col, .4), .2)]
    for i in range(3, n - 4, 5): L.append(([st[i] - [h * .009, 0], st[i] + [h * .011, .3]], .5, tone(col, -.6), .4))
    for k in range(int(r.integers(4, 7))):
        a = st[int(r.uniform(.22, .85) * (n - 1))]; l = h * r.uniform(.18, .40); sd = -1 if r.random() < .78 else 1
        e = [a, a + [sd * l * .4, -l * r.uniform(.25, .5)], a + [sd * l * .85, -l * r.uniform(.0, .35)], a + [sd * l * r.uniform(.9, 1.1), l * r.uniform(.05, .4)]]
        c = tone(mix(col, '#e8cf98', r.random() * .6), r.uniform(-.4, .25)); q = curve(e, 7)
        L += [(q, .3, c, .1, h * .026), (q, .15, tone(c, .5), .1, .4)]
    if plume:
        d = st[-1] - st[-4]; d = d / np.linalg.norm(d)
        for j in range(54):
            t = j / 54; a = st[-1] - d * h * .015 + np.float32([d[0] * .9 - .30 * t, d[1] * (1 - .25 * t)]) * h * .17 * t
            sp = math.sin(math.pi * (.12 + .88 * t) ** .8) * h * .085
            q = np.float32([-r.uniform(-.25, 1), r.uniform(-.35, .42)]) * sp
            L.append((curve([a, a + q * .55 + [0, -.25 * abs(q[0])], a + q + [0, .28 * abs(q[0])]], 4), .35, tone(mix('#7a5148', '#d9b083', r.random() ** 1.5), r.uniform(-.35, .3)), .2, h * .011))
    s.strokes(L)

def umbel(s, x, y, h, seed, col='#7a5238'):
    """angelica gone to seed: the rays stand, some still hold their seeds"""
    r = np.random.default_rng(seed); top = np.float32([x + r.normal(0, h * .06), y - h]); st = curve([[x, y], [x + r.normal(0, h * .03), y - h * .5], top], 8)
    L = [(st, h * .02 + .3, tone(col, -.3), h * .008 + .25)]
    heads = [(top, h * .16)]
    for k in range(2):
        a = st[int((.5 + .2 * k) * len(st))]; sd = 1 - 2 * (k % 2); e = a + [sd * h * .17, -h * .24]; L.append((curve([a, a + [sd * h * .11, -h * .08], e], 5), h * .011 + .2, col, .3)); heads.append((e, h * .10))
    for c, R in heads:
        for i in range(13):
            an = -math.pi / 2 + (i - 6) * .21 + r.normal(0, .05); q = c + np.float32([math.cos(an) * R * 1.05, math.sin(an) * R * .72])
            L.append((curve([c, (c + q) / 2 + [0, -R * .06], q], 4), .45, tone(col, r.uniform(-.2, .3)), .3))
            for j in range(5):
                b = an + (j - 2) * .35; e = q + np.float32([math.cos(b), math.sin(b)]) * R * .22
                L.append(([q, e], .3, col, .25)); 
                if r.random() < .75: L.append(([e, e + [.1, -.7]], .9, '#f1dcb8' if r.random() < .4 else tone(col, -.3), .7))
    s.strokes(L)

# ---------------------------------------------------------------- the 34 posts
def fence_line(n, pts, hor=HOR, cx=195):
    """n posts at equal steps over the ground; pts: the line of their feet as seen"""
    q = np.float32(pts); g = np.stack([(q[:, 0] - cx) / (q[:, 1] - hor), 100 / (q[:, 1] - hor)], 1)
    c = curve(g, 60); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0) * [1, 1], axis=1))]
    t = np.linspace(0, d[-1], n); X, Z = np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])
    y = hor + 100 / Z; return np.stack([cx + X * (y - hor), y], 1)

def post(t, x, y, h, job, seed):
    """an oak meadow post for one job. job: worth, out (sent or talking), refused, missed, or open. No two are split or leaned alike"""
    r = np.random.default_rng(seed); w = h * r.uniform(.095, .15) + .5; lean = r.normal(0, .045)
    c = ['#8c6a58', '#74564f', '#a07c5e', '#66504f', '#94735e', '#7f6a62'][int(r.integers(6))]
    H = h * r.uniform(.84, 1.12); kind = int(r.integers(5))
    if job == 'refused': H = h * r.uniform(.34, .5)
    if job == 'missed': lean = -.95; H = h * .8
    ax = np.float32([math.sin(lean), -math.cos(lean)]); sx = np.float32([ax[1] * -1, ax[0]]); f = np.float32([x, y])
    P = lambda u, v: f + sx * u * w + ax * v * H
    tw = r.uniform(.8, .97)
    top = {0: [(tw / 2, .97), (0, 1.0), (-tw / 2, .95)], 1: [(tw / 2, .92), (-tw / 2, 1.0)], 2: [(tw / 2, .98), (.12, .97), (.05, .86), (-.04, .985), (-tw / 2, .94)], 3: [(tw / 2, .95), (.3, .99), (-.3, .99), (-tw / 2, .95)], 4: [(tw / 2, 1.0), (-tw / 2, .93)]}[kind]
    if job == 'refused': top = [(.5, .72), (.34, .98), (.2, .74), (.02, 1.0), (-.12, .70), (-.3, .9), (-.5, .62)]
    if job == 'missed': top = [(.45, .97), (-.45, .93)]
    o = np.float32([P(-.5, -.06), P(-.48, .5), *[P(*q) for q in top[::-1]], P(.47, .5), P(.52, -.06)])
    t.area(o, c, along=90, rough=.2, length=9)
    t.area(np.float32([P(.08, -.05), P(.12, .5), P(.16, .90 if job != 'refused' else .6), P(top[0][0], top[0][1]), P(.47, .5), P(.52, -.05)]), tone(c, -.5), along=90, rough=.18, length=9)
    L = [(np.float32([P(-.44, .02), P(-.42, .5), P(-tw / 2 + .06, .9 if job != 'refused' else .55)]), max(.35, w * .13), '#f7c18d', max(.25, w * .08))]
    if h > 26:
        for _ in range(int(w * .8) + 1):
            u = r.uniform(-.36, .4); a, b = sorted(r.uniform(.03, .92 if job != 'refused' else .5, 2)); L.append((curve([P(u, a), P(u + r.normal(0, .05), (a + b) / 2), P(u + r.normal(0, .06), b)], 3), .25, tone(c, -.8 if r.random() < .7 else .3), .2, w * .055))
    t.strokes(L)
    if job != 'missed':                                  # dark and green where the water has stood
        t.area(np.float32([P(-.5, -.06), P(-.49, .10), P(-.1, .15), P(.2, .11), P(.5, .14), P(.52, -.06)]), '#3b4238', rough=.2, strength=.85)
        if h > 34 and r.random() < .8:                    # lichen
            for _ in range(int(r.integers(4, 11))):
                q = P(r.uniform(-.42, .1), r.uniform(.55, .93) * (.6 if job == 'refused' else 1)); t.area(oval(q[0], q[1], r.uniform(.4, w * .13), r.uniform(.3, w * .10), 8, r.uniform(0, 90)), '#e6a23c' if r.random() < .6 else '#c9d0a6', rough=.15)
    return P, H, w

def ribbon(t, P, H, w, h, seed, at=.72, loose=True):
    """the surveyor's tape on a post worth it: two turns, a knot, two tails in the wind from the west"""
    r = np.random.default_rng(seed); a = at
    q = lambda u, v: P(u, v)
    e = max(.022, 1.5 / H)
    t.area(np.float32([q(-.56, a - e * 1.6), q(0, a - e * 2.3), q(.57, a - e * 1.2), q(.57, a + e * 1.7), q(0, a + e * .9), q(-.56, a + e * 1.8)]), RIBBON, along=4, rough=.05)
    t.strokes([(np.float32([q(-.5, a - e * .1), q(0, a - e * .9), q(.55, a + e * .2)]), max(.25, w * .05), '#d07a1c', .2)])
    if not loose: return
    k = P(-.45, a)
    for i, (l, d) in enumerate(((h * .25, .55), (h * .17, 1.35))):
        l = max(l, 5); th = max(1.3, h * .036); s_ = np.linspace(0, 1, 16)
        c = np.stack([k[0] - l * s_, k[1] + l * d * s_ ** 1.3 + l * .10 * np.sin(s_ * 6.6 + i * 1.7 + seed) * s_ ** .6], 1)
        wv = th * (.75 + .35 * np.sin(s_ * 6.6 + i + seed)); n = np.float32([.1, 1]) 
        t.area(np.concatenate([c - n * wv[:, None] * .5, (c + n * wv[:, None] * .5)[::-1]]).astype(np.float32), RIBBON if i == 0 else '#f0ad1e', along=10, rough=.05)
        if h > 40: t.strokes([(c[4:9] + [0, wv.mean() * .22], .3, '#c97a1a', .2, .8), (c[11:15] + [0, wv.mean() * .22], .3, '#c97a1a', .2, .7)])

def fence(s, posts, jobs, wires=True, bird=None, dy=0):
    """posts: feet from near to far; jobs: what each stands for. Drawn from far to near with wire, drift and reflections"""
    n = len(posts)
    H = [(y - HOR) * .60 for _, y in posts]
    for i in range(n - 1, -1, -1):
        x, y = map(float, posts[i]); h = H[i]; job = jobs[i]; m = h * .8 + 14
        def draw(t, x0=x - m, y0=y - h * 1.35 - 6):
            P, HH, w = post(t, x - x0, y - y0, h, job, 300 + i * 7)
            if job == 'worth': ribbon(t, P, HH, w, h, 40 + i, .90 if i == 0 else .72, i > 0)
        s.reflect(draw, x - m, y - h * 1.35 - 6, 2 * m, h * 1.35 + 8, h * 1.35 + 6, .78, tint='#1f4f70', seed=i)
        if wires and i < n - 1:
            x2, y2 = map(float, posts[i + 1]); h2 = H[i + 1]
            if job != 'missed' and jobs[i + 1] != 'missed':
                for k in (.80, .42):
                    if (job == 'refused' or jobs[i + 1] == 'refused') and k > .5: continue
                    a, b = np.float32([x, y - h * k]), np.float32([x2, y2 - h2 * k])
                    s.line([a, (a + b) / 2 + [0, h * .035], b], max(.28, h * .008), '#33344a', max(.22, h2 * .008))
        P, HH, w = post(s, x, y, h, job, 300 + i * 7)
        if job == 'worth': ribbon(s, P, HH, w, h, 40 + i, .90 if i == 0 else .72, i > 0)
        if h > 14 and job != 'missed':
            s.strokes([([[x - w * 1.1, y + .3], [x, y + .9], [x + w * 1.4, y + .2]], .2, '#bcd2cc', .15, max(.4, w * .10))])
        if job == 'out' and bird: bird(s, *P(0, 1.0), h, i)

def gull(s, x, y, h, i):
    """a black-headed gull in its winter head, waiting on a post: one for each job that is out"""
    k = max(9.5, h * .23); f = [1, -1, -1, 1, -1][i % 5]; nd = [0, .05, -.04, .03, 0][i % 5]
    q = lambda p: np.float32([[x + f * a * k, y - b * k] for a, b in p])
    s.strokes([(q([(.02, .2), (.02, 0)]), .55, '#c8442f', .5), (q([(.12, .2), (.13, 0)]), .55, '#c8442f', .5)])
    s.area(q(curve([(-.70, .30), (-.40, .24), (-.05, .15), (.22, .20), (.42, .40), (.46, .60), (.53 + nd, .74), (.50 + nd, .90), (.36 + nd, .97), (.22 + nd, .90), (.18, .74), (.05, .62), (-.3, .46)], 5)), '#fbeedd', along=30, rough=.05)
    s.area(q(curve([(.16, .66), (.02, .62), (-.32, .47), (-.66, .32), (-.30, .28), (.05, .32), (.20, .46)], 4)), '#8fa6b6', along=20, rough=.08)
    s.area(q([(-.42, .40), (-.90, .28), (-.86, .24), (-.40, .30)]), '#20233a', rough=.05)
    s.area(q([(.51 + nd, .86), (.70 + nd, .80), (.50 + nd, .77)]), '#c8442f', rough=0)
    s.strokes([(q([(.30 + nd, .80), (.32 + nd, .85)]), k * .055, '#2a2c42', k * .05), (q([(.42 + nd, .86), (.44 + nd, .86)]), k * .05, '#161a2c', k * .05), (q([(.44, .42), (.24, .22), (-.02, .17)]), k * .05, '#b7a7b0', k * .02)])

# ---------------------------------------------------------------- Nora
pose('tie', turn=128, hip=(-8, 384), spine=(4, 12, 20), neck=34, nod=20, near=A(176, 408, -1, 'pinch', 2), far=A(150, 424, -1, 'pinch', 12), nleg=G(-62, 36), fleg=G(36, 36))
def cut_low(p, y):
    """what of an outline stands above the water at y"""
    p = np.asarray(p, float); o = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        if a[1] <= y: o.append(a)
        if (a[1] <= y) != (b[1] <= y): o.append(a + (b - a) * (y - a[1]) / (b[1] - a[1]))
    return np.float32(o) if len(o) > 2 else None
def cut_high(p, y): q = cut_low(np.asarray(p, float) * [1, -1], -y); return None if q is None else q * np.float32([1, -1])

def nora(x, y, h, clothes=None, wet=.085, boot=.215):
    """half from behind, as nobody knows her face, both hands at the tape; she stands in the flood in rubber boots. Gives (behind the post, before the post) for s.person"""
    c = dict(coat='#c63f2c', trousers='#414a6b', boots='#4f6b4a', beanie='#ecd9ae', scarf='#2f7f86', length=.30); c.update(clothes or {})
    T = figure('tie', x, y, h, flip=True, clothes=c, hair='braid', hair_colour='#6a4028', build=('woman', -5), light=(-1, -.55))
    for p in T:                                           # the coat falls straight from the hips, it is not gathered at its hem
        if p['name'] == 'coat':
            cx = None
            for key in ('outline', 'shade'):
                if p.get(key) is None or len(p[key]) < 3: continue
                o = np.array(p[key], float); cx = float((o[:, 0].min() + o[:, 0].max()) / 2) if cx is None else cx
                yu = (y - o[:, 1]) * 750 / h; o[:, 0] = cx + (o[:, 0] - cx) * np.interp(yu, [262, 335, 430, 520], [1.20, .95, .92, 1]); p[key] = o
    wl, bt, out = y - h * wet, y - h * boot, []
    for p in T:
        o = cut_low(p['outline'], wl)
        if o is None: continue
        q = dict(p, outline=o, shade=None if p.get('shade') is None else cut_low(p['shade'], wl), lines=[l for l in p.get('lines') or [] if l[:, 1].max() < (bt if p['name'] == 'trousers' else wl)])
        if p['name'] in ('shoe', 'sole'): continue
        out.append(q)
        if p['name'] == 'trousers':                       # the boot over the trouser leg, its rim wider than the leg
            b = cut_high(o, bt)
            if b is not None:
                m = b.mean(0); b = (b - m) * [1.10, 1.0] + m
                xm = b[:, 0].max(); e = np.float32([[xm - (xm - b[:, 0].min()) * .38, bt], [xm + 2, bt], [xm + 2, wl + 2], [xm - (xm - b[:, 0].min()) * .30, wl + 2]])
                top = b[b[:, 1] < bt + .6]; x0, x1 = top[:, 0].min(), top[:, 0].max()
                k = .84 if p['far'] else 1
                out.append(dict(p, name='boot', outline=b, colour=tuple(np.float32(rgb(c['boots'])) * k), shade=e, lines=[np.float32([[b[:, 0].min() + 1.6, bt + 3], [b[:, 0].min() + 1.9, wl - 5]])]))
                out.append(dict(p, name='rim', outline=np.float32([[x0 - .5, bt - 1.2], [x1 + .5, bt - 1.6], [x1 + .6, bt + .9], [x0 - .4, bt + 1.2]]), colour=tuple(np.float32(rgb('#9db07a')) * k), shade=None, lines=[]))
    return [p for p in out if p['far']], [p for p in out if not p['far']], wl

def binds(s, knot, hand, end):
    """the tape runs from the post to her hand, taut, and its end hangs from her fingers"""
    k, h, e = np.float32(knot), np.float32(hand), np.float32(end)
    c = curve([k, (k + h) / 2 + [0, .8], h], 6); s.area(np.concatenate([c - [0, 1.5], (c + [0, 1.5])[::-1]]), RIBBON, along=0, rough=.05)
    d = curve([h, h + (e - h) * [.2, .45] + [1.5, 0], h + (e - h) * [.75, .7] - [1, 0], e], 6); w = np.linspace(1.4, 1.7, len(d))[:, None] * [1, .35]
    s.area(np.concatenate([d - w, (d + w)[::-1]]).astype(np.float32), '#f0ad1e', along=80, rough=.05)

def coat(s, x, y, h, dark='#6d1d22', light='#ee8a62'):
    """what makes it her coat: the seam, a pocket with its flap, the turned cuff, the hem, the dawn along her front"""
    k = h / 750; q = lambda *p: np.float32([[x - a * k, y - b * k] for a, b in p])
    s.strokes([(curve(q((-22, 560), (-30, 450), (-40, 340), (-44, 284)), 6), .4, dark, .35), (curve(q((-66, 284), (-30, 277), (4, 280), (40, 292)), 6), .4, dark, .3), (curve(q((26, 372), (0, 362), (-26, 372)), 5), .9, dark, .8),
               (curve(q((26, 372), (25, 352), (0, 342), (-25, 352), (-26, 372)), 4), .45, dark, .4), (curve(q((44, 470), (46, 380), (43, 330), (41, 300)), 6), .3, light, .3, 1.1)])

def wades(s, x, wl, w, r0=1):
    """the rings where a leg stands in the flood"""
    for k, a, b in ((1.0, .2, 2.9), (1.0, 3.5, 5.0), (1.5, .5, 2.2), (1.55, 3.6, 4.3)):
        q = np.linspace(a, b, 14); s.strokes([(np.stack([x + np.cos(q) * w * k * .62, wl + np.sin(q) * w * k * .13], 1), .2, '#d9d6c4' if a < 3 else '#8fb4bf', .2, .9)])

# ---------------------------------------------------------------- the gauge
def gauge(s, x, y, dm, top=30, now=24, w=20, due=((27, 'Sun'), (28, 'Mon'), (29, 'Tue')), words=None):
    """a water board on its pile: decimetres, the E of every gauge, today's date at the waterline. dm: points to a decimetre. due: clips at the days that count, with their names"""
    f = lambda n: y - (n - now) * dm
    yt, foot = f(top) - 9, y + 3
    s.area(np.float32([[x + 2, foot], [x + 2.6, yt - 9], [x + 6, yt - 12.5], [x + w + 4, yt - 11.5], [x + w + 7, yt - 7], [x + w + 7.5, foot]]), '#7a554c', along=90, rough=.2)
    s.area(np.float32([[x + w, foot], [x + w, yt - 11.8], [x + w + 4, yt - 11.5], [x + w + 7, yt - 7], [x + w + 7.5, foot]]), '#443343', along=90, rough=.18)
    s.area(np.float32([[x - 1, foot], [x - 1, yt], [x + w + .2, yt - .4], [x + w + .5, foot]]), '#f8edd4', along=88, rough=.04)
    s.calm(box(x - 30, yt - 3, w + 36, y - yt + 8))
    ink = '#1c2440'; E = x + w * .66
    for n in range(now, top + 1):
        a = f(n)
        for j in range(3): s.area(np.float32([[E, a - dm * (.02 + .2 * j)], [x + w - 1, a - dm * (.02 + .2 * j)], [x + w - 1, a - dm * (.12 + .2 * j)], [E, a - dm * (.12 + .2 * j)]]), ink, rough=0)
        s.area(np.float32([[x + w - 2.6, a - dm * .02], [x + w - 1, a - dm * .02], [x + w - 1, a - dm * .52], [x + w - 2.6, a - dm * .52]]), ink, rough=0)
        if n < top:
            for j in range(2): s.area(np.float32([[E + 2.6, a - dm * (.64 + .2 * j)], [x + w - 1, a - dm * (.64 + .2 * j)], [x + w - 1, a - dm * (.74 + .2 * j)], [E + 2.6, a - dm * (.74 + .2 * j)]]), ink, rough=0)
        s.words(str(n), ('Alegreya Sans', 700), 11.5, x + w * .32, a - .4, ink if n not in [d for d, _ in due] else '#b5321f', 'middle')
    s.strokes([([[x - 1, yt], [x - 1, foot]], .5, '#ffe2b4', .5), ([[x + w + .4, yt], [x + w + .4, foot]], .5, '#2a2438', .5)])
    for px_ in (yt + 3, f(26.8)): s.area(oval(x + w * .5, px_, .8, .8, 9), '#6b5a5a', rough=0)
    for n, name in due:
        a = f(n) - 4.0
        s.words(name, ('Alegreya Sans', 700), 14, x - 6, a + 4.4, RIBBON, 'right')
    s.words('today', ('Alegreya Sans', 700), 14, x - 6, y - .4, CREAM, 'right')
    s.area(box(x - 1, y - 1.2, w + 8.5, 4.6), '#4b5a48', rough=.2, strength=.6)
    s.strokes([([[x - 5, y + 3.2], [x + 8, y + 4], [x + w + 13, y + 3.1]], .2, '#bcd2cc', .15, 1.0)])

# ---------------------------------------------------------------- spits of meadow with rush and tussock
RUSH = ('#5d6b3c', '#7a7a3e', '#8a5a34', '#46553a', '#a9793a')
def tussock(x, y, h, r, cols=BLADES, n=46, spread=.8, lean=-.12, frost=.12):
    """one clump: blades rise from one foot and fall outwards, dark within, light at the tips; the wind has combed it"""
    L = []
    for i in range(n):
        u = r.normal(0, .45); H = h * r.uniform(.5, 1.08) * (1 - .22 * min(1.4, abs(u))); X = x + u * h * .22
        b = u * spread + lean + r.normal(0, .10); c = tone(cols[int(r.integers(len(cols)))], r.uniform(-.5, .12) + .28 * i / n)
        p = [[X, y + r.uniform(-.06, .03) * h], [X + b * H * .22, y - H * .55], [X + b * H * .62, y - H * .92]]
        p.append([X + b * H * (1.0 + .3 * abs(u)), y - H * (1.0 - .32 * abs(b))]); q = curve(p, 4)
        L.append((q, max(.5, h * .040), c, .12, max(.5, h * .046)))
        if r.random() < frost: L.append((q[len(q) * 2 // 3:], max(.35, h * .022), '#fbe3bd', .1))
    return L

def spit(s, shape, seed, size=12, n=60, clumps=(), cols=BLADES, dark='#33303c'):
    """a tongue of meadow that the flood has left: shape = outline (upper edge first, then back along the lower). clumps: (x, y, height, kind)"""
    r = np.random.default_rng(seed); p = curve(shape, 8, True); lo_y = lambda x: max([q[1] for q in p if abs(q[0] - x) < 6] or [0])
    x0, x1 = p[:, 0].min(), p[:, 0].max()
    items = [(x, y, h, k) for x, y, h, k in clumps]
    while len(items) < n + len(clumps):
        q = np.float32([[r.uniform(x0, x1), r.uniform(p[:, 1].min(), p[:, 1].max())]])
        if inside(q, p)[0]: items.append((q[0, 0], q[0, 1], size * r.uniform(.45, 1.05), 0))
    # what the water gives back: upright, dark, lost after a hand's breadth
    L = []
    for x, y, h, k in items:
        Y = lo_y(x) if -8 < x < s.w + 8 else 0
        if not Y: continue
        reach = max(0, h * .95 - (Y - y) * .5)
        for _ in range(int(h * .9)):
            u = r.normal(0, .3) * h; l = reach * r.uniform(.4, 1) * max(.2, 1 - abs(u) / h)
            c0 = mix(tone((RUSH if k else cols)[int(r.integers(5))], -.45), '#1d4766', .34)
            for j in range(3): L.append(([[x + u + r.normal(0, .5), Y - .5 + l * (j / 3)], [x + u + r.normal(0, .6), Y - .5 + l * (j / 3 + .27)]], max(.6, h * .05), c0, .3))
    s.strokes(L)
    s.area(p, dark, along=0, rough=.2)
    low = np.float32([[x, lo_y(x) + .2] for x in np.arange(max(x0, -4) + 4, min(x1, s.w + 4) - 3, 5)])
    if len(low) > 3: s.strokes([(curve(low[i:i + 5], 3), .3, '#9fc0c2', .2, .8) for i in range(0, len(low) - 4, 5) if r.random() < .8])
    L = []
    for x, y, h, k in sorted(items, key=lambda q: q[1]):
        if k: L += tussock(x, y + 1, h, r, RUSH, int(h * 2.6), .55, frost=.10)
        else: L += tussock(x, y + 1, h, r, cols, int(10 + h * 1.6))
    s.strokes(L)

# ---------------------------------------------------------------- birds
CUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cut', '')
def swimmer(s, x, y, w, flip=False, low=0., seed=1):
    """a barnacle goose on the water, after a photograph; low: neck drawn in (0..1), so that no two hold themselves alike"""
    a = cutout(CUT + 'gooseswim.png').copy()
    if low:
        H, W = a.shape[:2]; k = W / 739; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); d = 62 * k * low; top, base = 122 * k, 232 * k
        sy = np.where(Y < top + d, Y - d, top + (Y - top - d) * (base - top) / (base - top - d)); sy = np.where(Y > base, Y, sy)
        sx = X + (12 * k * low) * np.clip((base - Y) / base, 0, 1)
        b = cv2.remap(a * np.dstack([a[..., 3:]] * 3 + [np.ones_like(a[..., 3])]), sx, sy.astype(np.float32), 1, borderValue=0); b[..., :3] /= np.maximum(b[..., 3:], 1e-3)
        m = (X > 500 * k)[..., None]; a = np.where(m, b, a).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * np.float32([1.05, .98, .92]) + np.float32([.03, .02, .02]), 0, 1)
    s.bird(a, x, y, w, True, flip=flip, contrast=1.15, tones=11, detail=.6, seed=seed)

def curlew(s, x, y, w, flip=False):
    """a curlew that wades, after a photograph; its legs go down into the flood"""
    a = cutout(CUT + 'curlew2.png').copy(); a[..., :3] = np.clip(a[..., :3] ** 1.25 * np.float32([1.0, .88, .74]), 0, 1)
    a = a[:int(a.shape[0] * .93)]; h = w * a.shape[0] / a.shape[1]; k = -1 if flip else 1
    legs = [(np.float32([[x + k * dx * w, y - h * .12], [x + k * (dx + .012) * w, y + .6]]), w * .022, '#5a5560', w * .016) for dx in (.085, .27)]
    s.reflect(lambda t: t.after(a, 6, 4, w, flip=flip, detail=.55), x - w / 2 - 6, y - h - 4, w + 12, h + 6, h + 4, .7, tint='#1f4f70')
    s.strokes(legs[:1]); s.after(a, x - w / 2, y - h, w, flip=flip, contrast=1.2, tones=10, detail=.55)
    for p, *_ in legs[:1]: s.rings(float(p[1, 0]), y + .6, w * .13, 2, .2, '#e8d8bc', '#173f5e')

def flyer(s, x, y, w, phase, tilt=0):
    """a barnacle goose on the wing, going left; phase 0 wings high .. 3 pressed down"""
    c, d = math.cos(tilt), math.sin(tilt); q = lambda p: np.float32([[x + (a * c - b * d) * w, y - (a * d + b * c) * w] for a, b in p])
    far = {0: [(-.10, .05), (-.02, .30), (.16, .46), (.20, .28), (.14, .05)], 1: [(-.08, .05), (-.02, .22), (.22, .30), (.24, .18), (.14, .04)], 2: [(-.06, .04), (.04, .12), (.30, .12), (.24, .04), (.12, .01)], 3: [(-.06, 0), (.0, -.16), (.18, -.26), (.18, -.10), (.12, 0)]}[phase]
    near = {0: [(-.14, .05), (-.12, .28), (.06, .56), (.24, .66), (.22, .44), (.20, .22), (.18, .04)], 1: [(-.14, .05), (-.08, .26), (.16, .42), (.42, .44), (.32, .28), (.20, .04)], 2: [(-.14, .05), (.0, .13), (.24, .16), (.52, .10), (.32, .02), (.16, -.02)], 3: [(-.14, .03), (-.10, -.18), (.06, -.38), (.24, -.46), (.22, -.26), (.18, -.02)]}[phase]
    s.area(q(curve(far, 3, True)), '#5a5a74', rough=.05)
    s.area(q(curve([(-.20, .06), (.10, .08), (.34, .03), (.50, .02), (.34, -.04), (.10, -.10), (-.14, -.07)], 4, True)), '#efd9c4', rough=.04)
    s.area(q([(.36, .035), (.54, .03), (.52, -.01), (.38, -.01)]), '#1c1f36', rough=0)
    s.area(q(curve([(-.12, .07), (-.26, .07), (-.40, .085), (-.42, .04), (-.28, .01), (-.18, -.07), (-.08, -.06)], 4, True)), '#1c1f36', rough=.04)
    s.area(q(curve([(-.40, .09), (-.49, .075), (-.48, .03), (-.40, .03)], 4, True)), '#f6ead2', rough=0)
    s.area(q([(-.48, .065), (-.56, .04), (-.48, .035)]), '#1c1f36', rough=0)
    s.area(q(curve(near, 3, True)), '#8a8ca2', rough=.05)
    m = np.float32(near); tip = len(m) // 2
    s.area(q([m[tip - 1] * .55 + m[tip] * .45, m[tip], m[tip + 1] if phase else m[tip + 1], (m[tip + 1] + m[tip + 2]) / 2]), '#2b2d46', rough=.04)

def skein(s, pts, w0=15, seed=3):
    r = np.random.default_rng(seed)
    for i, (x, y) in enumerate(pts): flyer(s, x, y, w0 * r.uniform(.88, 1.1), int(r.integers(4)), r.normal(0, .05))

# ---------------------------------------------------------------- the near bank and what lies on it
def bank(s, edge, seed=9, keep=()):
    """the last dry ground, at our feet: edge = its upper rim from left to right. keep: outlines where the grass is trodden flat"""
    r = np.random.default_rng(seed); e = curve(edge, 10); p = np.concatenate([e, [[s.w + 5, s.h + 5], [-5, s.h + 5]]]).astype(np.float32); ye = lambda x: float(np.interp(x, e[:, 0], e[:, 1]))
    L = []
    for x in r.uniform(0, s.w, 420):
        l = r.uniform(5, 22); y = ye(x)
        for j in range(3): L.append(([[x + r.normal(0, .8), y + l * j / 3], [x + r.normal(0, .8), y + l * (j / 3 + .27)]], r.uniform(1, 2), mix(tone(BLADES[int(r.integers(5))], -.5), '#1d4766', .3), .3))
    s.strokes(L)
    s.area(p, lambda X, Y: mix(rgb('#3d3336'), rgb('#6a4a34'), np.clip(noise(X.shape[0], X.shape[1], 26 * s.px, 4, 3) * .5 + .4, 0, 1)), along=-10, rough=.22)
    pts = []
    n = 760
    while len(pts) < n:
        x, y = r.uniform(-8, s.w + 8), r.uniform(690, s.h + 26)
        if y > ye(x) and not any(inside(np.float32([[x, y]]), np.float32(k))[0] for k in keep): pts.append((x, y))
    f = noise(200, 200, 34, 77, 2)
    L = []
    for x, y in sorted(pts, key=lambda q: q[1]):
        v = f[int(np.clip((y - 650) / 2, 0, 199)), int(np.clip(x / 2, 0, 199))]; h = (9 + (y - 690) * .13) * r.uniform(.7, 1.2) * (1 + .25 * v)
        cols = BLADES if v > -.25 else ('#6f7a3e', '#59663a', '#a8783a', '#8a6a35', '#c79a4e')
        L += tussock(x, y, h, r, cols, 20, .95, frost=.14)
    s.strokes(L)

def trod(s, shape, seed=4):
    """grass pressed flat by whoever knelt here: long pale blades, all lying"""
    r = np.random.default_rng(seed); p = np.float32(shape); lo, hi = p.min(0), p.max(0); L = []
    s.area(p, '#7a5a38', along=5, rough=.2, soft=2)
    while len(L) < 520:
        q = r.uniform(lo - 4, hi + 4)
        if not inside(np.float32([q]), p)[0]: continue
        a = r.normal(.05, .35) + (math.pi if r.random() < .6 else 0); l = r.uniform(8, 22)
        L.append((curve([q, q + np.float32([math.cos(a), math.sin(a) * .5]) * l * .5 + [0, r.normal(0, 1)], q + np.float32([math.cos(a), math.sin(a) * .5]) * l], 4), .5, tone(['#d8ad62', '#c08a45', '#e2c587', '#9a7a42'][int(r.integers(4))], r.uniform(-.45, .1)), .2, 1.3))
    s.strokes(L)

def schoolyard(t, w=200, h=128):
    """the open field book: left her planting notes as marks, right the sketch, 1:200: the school's edge, a mound, a rill for the rain, trees, a ring of logs"""
    r = np.random.default_rng(14); ink, pen = '#3a3442', '#5a4a4c'
    t.area(box(0, 0, w, h), '#f7ecd3', along=0, rough=.05); t.area(box(w / 2 - 7, 0, 14, h), lambda X, Y: mix(rgb('#f7ecd3'), rgb('#c9ad8a'), np.exp(-((X - w / 2) / 3.4) ** 2)), along=90, rough=.04)
    t.calm(box(0, 0, w, h)); L = []
    a = lambda *p: np.float32(p)
    wob = lambda p, k=.35: curve(np.float32(p) + r.normal(0, k, (len(p), 2)), 5) if len(p) > 2 else np.float32(p) + r.normal(0, k, (len(p), 2))
    # right page: the plan. School building at the top right, hatched
    B = a([112, 8], [188, 8], [188, 30], [150, 30], [150, 24], [112, 24]); t.area(B, '#e7b9a0', along=45, rough=.12)
    for x in np.arange(108, 200, 4.2):
        p0, p1 = a([x, 8], [x - 22, 30])
        seg = [q for q in np.linspace(p0, p1, 24) if inside(np.float32([q]), B)[0]]
        if len(seg) > 2: L.append((a(seg[0], seg[-1]), .45, ink, .3))
    for i in range(6): L.append((a(B[i], B[(i + 1) % 6]), 1.1, ink, .8))
    # rill of rain water from the roof to a basin
    ri = wob([[150, 30], [146, 44], [156, 56], [150, 70], [136, 82], [126, 96]], .3); t.line(ri, 4.6, '#7fb4c4', 7); t.area(curve([[112, 96], [122, 88], [138, 92], [142, 104], [130, 114], [114, 110]], 6, True), '#7fb4c4', along=0, rough=.12)
    L += [(ri + [-2.6, 0], .5, '#2d5a78', .4), (ri + [2.8, .4], .5, '#2d5a78', .4), (curve([[112, 96], [122, 88], [138, 92], [142, 104], [130, 114], [114, 110], [112, 96]], 6), .7, '#2d5a78', .5)]
    # the mound: contour lines
    for k in range(4): 
        q = curve([[178 + math.cos(b) * (17 - 4.2 * k) * (1.1 if i % 2 else .95), 62 + math.sin(b) * (14 - 3.5 * k)] for i, b in enumerate(np.linspace(0, 6.28, 9)[:-1])], 5, True)
        if k == 0: t.area(q, '#c9cf94', rough=.12)
        L.append((np.concatenate([q, q[:1]]), .55, '#5d6b3c', .4))
    # trees in plan, each with its own number of branches
    for x, y, R, c in ((118, 42, 9, '#a9bb78'), (131, 52, 6.5, '#a9bb78'), (116, 62, 7.5, '#b9c47e'), (166, 92, 9.5, '#a9bb78'), (184, 96, 7.5, '#c9b368'), (176, 112, 6.5, '#a9bb78'), (158, 114, 6, '#b9c47e')):
        n = int(r.integers(9, 14)); q = curve([[x + math.cos(b) * R * r.uniform(.86, 1.08), y + math.sin(b) * R * r.uniform(.86, 1.08)] for b in np.linspace(0, 6.28, n)[:-1]], 4, True)
        t.area(q, c, rough=.12); L.append((np.concatenate([q, q[:1]]), .6, ink, .45))
        for b in np.linspace(0, 6.28, n)[:-1]: L.append((a([x, y], [x + math.cos(b + .1) * R * r.uniform(.45, .8), y + math.sin(b + .1) * R * r.uniform(.45, .8)]), .4, ink, .2))
    for b in np.linspace(.4, 5.6, 9): t.area(oval(151 + math.cos(b) * 8, 100 + math.sin(b) * 6.5 - 18, 1.7, 1.2, 9), '#a8663a', edge=.3)
    L += [(a([108, 118], [148, 118]), .8, ink, .8)] + [(a([108 + 8 * i, 116.6], [108 + 8 * i, 119.4]), .6, ink, .6) for i in range(6)]
    L += [(a([192, 124], [192, 112]), .8, ink, .8), (a([189.6, 115], [192, 111], [194.4, 115]), .8, ink, .6)]
    # left page: a section through the rill, plants set out as marks, a few lines of writing too small to read
    g = wob([[8, 40], [24, 39], [34, 42], [42, 50], [52, 51], [60, 43], [72, 38], [90, 37]], .2); L.append((g, 1.1, ink, .9)); t.area(np.concatenate([g[14:26], [[g[25, 0], 47], [g[14, 0], 47]]]), '#7fb4c4', rough=.1)
    for x in list(np.arange(10, 34, 2.4)) + list(np.arange(62, 90, 2.6)):
        y = float(np.interp(x, g[:, 0], g[:, 1])); H = r.uniform(5, 15); L.append((curve([[x, y], [x + r.normal(0, .8), y - H * .6], [x + r.normal(-1, 1.6), y - H]], 3), .55, '#6f7a3e' if r.random() < .6 else '#a8663a', .2))
    L += [(a([g[0, 0] + 5 * i, float(np.interp(8 + 5 * i, g[:, 0], g[:, 1])) + 1], [5 + 5 * i, float(np.interp(8 + 5 * i, g[:, 0], g[:, 1])) + 5]), .35, pen, .2) for i in range(1, 17)]
    for k, y in enumerate((64, 72, 80, 88, 100, 108)):
        x = 9.; end = [84, 78, 88, 52, 80, 60][k]
        while x < end:
            l = r.uniform(4, 11); n = int(l * 2); q = np.stack([np.linspace(x, x + l, n), y + r.uniform(-1.3, 1.0, n)], 1); L.append((q, .5, pen, .4)); x += l + 2.6
    t.strokes(L)

def field_book(s, quad):
    """a hard-backed field book that lies open on the grass, its elastic hanging out"""
    q = np.float32(quad); c = q.mean(0)
    s.shadow(q + [0, 0], 5, .7, toward=(5, 5))
    out = c + (q - c) * [1.035, 1.045] + [0, 2.2]; s.area(out, '#8c3f34', along=10, rough=.12, edge=.8)
    for k in (1.6, .8): s.area(q + [0, k], tone('#e8d6b6', -.18 * k), rough=.05); 
    s.onto(q, schoolyard, 200, 128)
    s.strokes([([q[0], q[1]], .5, '#fff6e0', .5), ([q[3] + [0, 2.2], q[2] + [0, 2.2]], .7, '#5a3a38', .7)])

# ---------------------------------------------------------------- the hand once more over large surfaces
def worked(s, y0, y1, n, seed, length=(10, 46), width=(.7, 2.0), k=.10, along=None, x=(0, None)):
    """long crayon strokes over a finished surface, each in the colour that lies there, a little lighter or darker: sky and water are drawn, not sprayed"""
    r = np.random.default_rng(seed); C = s.seen(); L = []
    x1 = s.w if x[1] is None else x[1]
    for _ in range(n):
        X, Y = r.uniform(x[0] - 10, x1 + 10), r.uniform(y0, y1); a = r.normal(0, .035) if along is None else along(X, Y) + r.normal(0, .05)
        l = r.uniform(*length); i, j = int(np.clip(Y * s.px, 0, s.H - 1)), int(np.clip(X * s.px, 0, s.W - 1))
        i0, i1, j0, j1 = max(0, i - 3), i + 4, max(0, j - 6), j + 7
        c = C[i0:i1, j0:j1].reshape(-1, 3).mean(0); d = r.normal(0, k)
        q = np.float32([[X - l / 2, Y - l / 2 * a], [X, Y + r.normal(0, .5)], [X + l / 2, Y + l / 2 * a]]); w = r.uniform(*width)
        L.append((curve(q, 5), .2, tone(c, float(np.clip(d, -.25, .25))), .2, w))
    s.strokes(L)

# ---------------------------------------------------------------- spits, again: a sward first, clumps upon it
def spit(s, shape, seed, size=9, dens=1.0, clumps=(), cols=BLADES, edge='#33303c'):
    """a tongue of meadow that the flood has left. shape: its outline; dense low sward from its far to its near rim, then clumps (x, y, height, kind) rise out of it"""
    r = np.random.default_rng(seed); p = curve(shape, 8, True); x0, x1 = max(-6, p[:, 0].min()), min(s.w + 6, p[:, 0].max())
    xs = np.arange(x0, x1, 1.0); lo = np.full(len(xs), -1e9); up = np.full(len(xs), 1e9); q = np.concatenate([p, p[:1]])
    for a, b in zip(q[:-1], q[1:]):
        for X in np.arange(math.ceil(min(a[0], b[0]) - x0), max(a[0], b[0]) - x0):
            i = int(X); 
            if 0 <= i < len(xs):
                t = (xs[i] - a[0]) / (b[0] - a[0] + 1e-9); Y = a[1] + (b[1] - a[1]) * t; lo[i] = max(lo[i], Y); up[i] = min(up[i], Y)
    ok = lo > 0; xs, lo, up = xs[ok], lo[ok], up[ok]; T = np.clip((lo - up) / 9, .12, 1)
    at = lambda x: int(np.clip(x - xs[0], 0, len(xs) - 1))
    H = lambda x: size * (.45 + .55 * T[at(x)]) * (.62 + .38 * math.sin(x * .083 + seed) * math.sin(x * .031 + 2 * seed) + .25 * math.sin(x * .29))
    L = []
    for x in r.uniform(xs[0], xs[-1], int(len(xs) * 3.2)):
        i = at(x); l = max(1.5, H(x) * r.uniform(.5, 1.5)); c0 = mix(tone(cols[int(r.integers(5))], -.42), '#1d4766', .36)
        for j in range(3): L.append(([[x + r.normal(0, .5), lo[i] + l * j / 3], [x + r.normal(0, .6), lo[i] + l * (j / 3 + .27)]], .9, c0, .3))
    for x, y, h, k in clumps:
        i = at(x); reach = max(2, h * .95 - (lo[i] - y) * .4)
        for _ in range(int(h * 1.5)):
            u = r.normal(0, .3) * h; l = reach * r.uniform(.4, 1) * max(.2, 1 - abs(u) / h); c0 = mix(tone(RUSH[int(r.integers(5))], -.5), '#1d4766', .3); Y = lo[at(x + u)]
            for j in range(4): L.append(([[x + u + r.normal(0, .5), Y + l * j / 4], [x + u + r.normal(0, .7), Y + l * (j / 4 + .2)]], max(.7, h * .045), c0, .3))
    s.strokes(L)
    s.area(np.concatenate([np.stack([xs, up], 1), np.stack([xs, lo], 1)[::-1]]), lambda X, Y: mix(rgb('#8a6a3c'), rgb('#5b5236'), np.clip(.5 + .5 * noise(X.shape[0], X.shape[1], 18 * s.px, seed, 2), 0, 1)), along=0, rough=.2)
    m = np.stack([xs, lo], 1)[::3]; m[:, 1] += np.random.default_rng(seed).normal(0, .25, len(m))
    if len(m) > 6:
        s.strokes([(m - [0, .6], 1.7, edge, 1.2)]); s.strokes([(m[i:i + 7] + [0, .7], .3, '#a9c6c4', .2, .8) for i in range(0, len(m) - 7, 7) if r.random() < .75])
    L = []; items = [(float(up[at(x)] + (lo[at(x)] - up[at(x)] - .8) * r.beta(1, 1.1)), x) for x in r.uniform(xs[0] + 1, xs[-1] - 1, int(len(xs) * 1.05 * dens))]
    items = [(y, x, H(x) * r.uniform(.75, 1.15), 0) for y, x in items] + [(y, x, h, k) for x, y, h, k in clumps]
    for y, x, h, k in sorted(items):
        L += tussock(x, y + .8, h, r, RUSH, int(h * 2.8), .5, frost=.10) if k else tussock(x, y + .8, h, r, cols, 11, 1.0, frost=.10)
    s.strokes(L)

def swimmer(s, x, y, w, flip=False, low=0., seed=1):
    """a barnacle goose on the water, after a photograph; low: neck drawn in (0..1), so that no two hold themselves alike"""
    a = cutout(CUT + 'gooseswim.png').copy()
    if low:
        H, W = a.shape[:2]; k = W / 739; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); d = 62 * k * low; top, base = 122 * k, 232 * k
        sy = np.where(Y < top + d, Y - d, top + (Y - top - d) * (base - top) / (base - top - d)); sy = np.where(Y > base, Y, sy)
        sx = X + (12 * k * low) * np.clip((base - Y) / base, 0, 1)
        b = cv2.remap(a * np.dstack([a[..., 3:]] * 3 + [np.ones_like(a[..., 3])]), sx, sy.astype(np.float32), 1, borderValue=0); b[..., :3] /= np.maximum(b[..., 3:], 1e-3)
        m = (X > 500 * k)[..., None]; a = np.where(m, b, a).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * np.float32([1.05, .97, .90]) + np.float32([.03, .02, .02]), 0, 1)
    h = w * a.shape[0] / a.shape[1]; kw = dict(flip=flip, contrast=1.15, tones=11, detail=.55, seed=seed)
    s.reflect(lambda t: t.after(a, 6, 4, w, **kw), x - w / 2 - 6, y - h - 4, w + 12, h + 8, h + 3.4, .72, tint='#1f4f70')
    s.after(a, x - w / 2, y - h, w, **kw)
    f = -1 if flip else 1; u = np.linspace(-1, 1, 15)
    s.strokes([(np.stack([x + u * w * .37, y + .2 + .5 * np.sin(u * 8)], 1), .4, '#14243f', .3, 1.2)])
    for k, l in ((.50, .55), (.66, .42)):                      # small ripples pushed aside, broken, never through the bird
        for sd in (0, 1):
            q = np.float32([[x + f * w * (k - .1), y + 3 + 3 * sd], [x + f * w * (k - .1 - l * .5), y + 6 + 5 * sd], [x + f * w * (k - .1 - l * 1.4), y + 9.5 + 7 * sd]])
            s.strokes([(curve(q, 6)[1:7], .2, '#a9c9cc', .2, .9), (curve(q, 6)[8:12], .2, '#86b0bd', .2, .8)])

# ---------------------------------------------------------------- the near bank, again
def bank(s, edge, seed=9, keep=()):
    """the last dry ground, at our feet. Sheets of bent grass in their own light and shade: straw on the crowns, rust and moss in the hollows, rime where the night was coldest"""
    r = np.random.default_rng(seed); e = curve(edge, 10); p = np.concatenate([e, [[s.w + 5, s.h + 5], [-5, s.h + 5]]]).astype(np.float32); ye = lambda x: float(np.interp(x, e[:, 0], e[:, 1]))
    L = []
    for x in r.uniform(0, s.w, 700):
        l = r.uniform(5, 24); y = ye(x)
        for j in range(3): L.append(([[x + r.normal(0, .8), y + l * j / 3], [x + r.normal(0, .8), y + l * (j / 3 + .27)]], r.uniform(1, 2), mix(tone(BLADES[int(r.integers(5))], -.5), '#1d4766', .3), .3))
    s.strokes(L)
    s.area(p, lambda X, Y: mix(rgb('#4a3a34'), rgb('#7a5a36'), np.clip(noise(X.shape[0], X.shape[1], 26 * s.px, 4, 3) * .5 + .4, 0, 1)), along=-10, rough=.22)
    hum = noise(120, 210, (13, 24), 31, 2)                      # hummocks: where the grass stands high and pale, and the hollows between them
    f = lambda x, y: float(hum[int(np.clip((y - 670) / 2, 0, 119)), int(np.clip(x / 2, 0, 209))])
    pts = []
    while len(pts) < 900:
        x, y = r.uniform(-10, s.w + 10), r.uniform(680, s.h + 34)
        if y > ye(x) + .5 and not any(inside(np.float32([[x, y]]), np.float32(k))[0] for k in keep): pts.append((x, y))
    L = []
    for x, y in sorted(pts, key=lambda q: q[1]):
        v = f(x, y); near = (y - 680) / 180; h = (9 + 17 * near) * (1 + .38 * v) * r.uniform(.75, 1.2)
        cols = ('#e2b766', '#d8a04a', '#eccf92', '#c98b45', '#b98f4c') if v > .22 else ('#8f6a38', '#a8602f', '#6f6a38', '#7d5a3a', '#b9823f') if v < -.25 else BLADES
        L += [(q, w, tone(c, -.30 if v < -.25 else 0) if w > .5 else c, *z) for q, w, c, *z in tussock(x, y, h, r, cols, 15 if v > -.25 else 11, .85, -.18, frost=.05 + .22 * (v > .45))]
    s.strokes(L)

def over(s, line, seed, h=13, n=30, cols=BLADES):
    """grass that stands before a thing and covers its lower edge"""
    r = np.random.default_rng(seed); c = curve(line, 8); L = []
    for i in sorted(r.integers(0, len(c), n)): L += tussock(c[i, 0] + r.normal(0, 2), c[i, 1] + r.uniform(0, 4), h * r.uniform(.6, 1.2), r, cols, 9, .9, -.15, frost=.08)
    s.strokes(L)

def trod(s, shape, seed=4):
    """grass pressed flat by whoever knelt here: it lies in swathes, crossed, lit on top and dark between"""
    r = np.random.default_rng(seed); p = np.float32(shape); c = p.mean(0); p1 = c + (p - c) * .93; lo, hi = p.min(0), p.max(0); L = []
    s.area(p1, lambda X, Y: mix(rgb('#6a4c30'), rgb('#94703c'), np.clip(.5 + .5 * noise(X.shape[0], X.shape[1], (7 * s.px, 20 * s.px), seed, 3), 0, 1)), along=5, rough=.22, soft=5); n = 0
    swath = noise(60, 60, (7, 14), seed + 1, 2)
    while n < 1500:
        q = r.uniform(lo - 5, hi + 5)
        if not inside(np.float32([q]), p)[0]: continue
        n += 1; v = swath[int(np.clip((q[1] - lo[1]) / 3, 0, 59)), int(np.clip((q[0] - lo[0]) / 5, 0, 59))]
        a = .75 * v + r.normal(0, .22) + math.pi; l = r.uniform(6, 17); d = np.float32([math.cos(a), math.sin(a) * .55]); u = n / 1500
        L.append((curve([q, q + d * l * .5 + [0, r.normal(-.8, .9)], q + d * l], 4), .5, tone(['#d8ad62', '#c98f49', '#ead09a', '#b0864a', '#8f7a40'][int(r.integers(5))], -.5 + .55 * u + r.normal(0, .12)), .2, r.uniform(.8, 1.5)))
    s.strokes(L)

def pencil(s, a, b, w=3.4):
    """a soft pencil, six sides, sharpened with a knife"""
    a, b = np.float32(a), np.float32(b); d = (b - a) / np.linalg.norm(b - a); n = np.float32([-d[1], d[0]]); P = lambda t, u: a + d * t + n * u * w; l = float(np.linalg.norm(b - a))
    s.shadow(np.float32([P(0, -.5), P(l - 8, -.5), P(l, 0), P(l - 8, .5), P(0, .5)]), 2.2, .6, toward=(1.6, 2.2))
    s.area(np.float32([P(0, -.5), P(l - 10, -.5), P(l - 10, .5), P(0, .5)]), '#2f5f63', along=0, rough=.08)
    s.area(np.float32([P(0, -.5), P(l - 10, -.5), P(l - 10, -.16), P(0, -.16)]), '#7fb0a6', rough=.06); s.area(np.float32([P(0, .2), P(l - 10, .2), P(l - 10, .5), P(0, .5)]), '#1d3a48', rough=.06)
    s.area(np.float32([P(l - 10.6, -.5), P(l - 9.4, -.2), P(l - 11, .1), P(l - 9.6, .5), P(l - 2.4, .12), P(l - 2.4, -.12)]), '#e8bd85', rough=.08)
    s.area(np.float32([P(l - 2.8, -.15), P(l, 0), P(l - 2.8, .15)]), '#1b1f33', rough=0); s.area(np.float32([P(0, -.5), P(2.4, -.5), P(2.4, .5), P(0, .5)]), '#d9b36a', rough=.05)

def scale_rule(s, a, b, w=11):
    """the three-sided scale of her trade: two of its faces are seen, each with its own division, 1:200 up; a red and a green flute"""
    a, b = np.float32(a), np.float32(b); l = float(np.linalg.norm(b - a)); d = (b - a) / l; n = np.float32([-d[1], d[0]]); P = lambda t, u: a + d * t + n * u * w
    s.shadow(np.float32([P(0, -.5), P(l, -.5), P(l, .5), P(0, .5)]), 4, .7, toward=(2.4, 4))
    s.area(np.float32([P(0, -.5), P(l, -.5), P(l, .02), P(0, .02)]), '#fdf3dd', along=0, rough=.03); s.area(np.float32([P(0, .02), P(l, .02), P(l, .5), P(0, .5)]), '#d3c1ae', along=0, rough=.04)
    s.calm(np.float32([P(0, -.5), P(l, -.5), P(l, .5), P(0, .5)]))
    s.area(np.float32([P(0, -.10), P(l, -.10), P(l, .02), P(0, .02)]), '#c8442f', rough=.03); s.area(np.float32([P(0, .02), P(l, .02), P(l, .12), P(0, .12)]), '#4c8062', rough=.03)
    L = []
    for i, t in enumerate(np.arange(4, l - 3, 1.55)): L.append((np.float32([P(t, -.5), P(t, -.5 + (.27 if i % 10 == 0 else .20 if i % 5 == 0 else .12))]), .34, '#1c2440', .34))
    for i, t in enumerate(np.arange(4, l - 3, 2.05)): L.append((np.float32([P(t, .5), P(t, .5 - (.26 if i % 10 == 0 else .18 if i % 5 == 0 else .11))]), .34, '#1c2440', .34))
    s.strokes(L + [(np.float32([P(0, .5), P(l, .5)]), .6, '#5a4650', .6)])
    s.area(np.float32([P(l, -.5), P(l + 2.2, 0), P(l, .5)]), '#a89484', rough=.03)

def cup(s, x, y, w):
    """an enamel mug with a chipped blue rim, half full; the steam goes with the wind. x, y: middle of its foot"""
    h = w * .86; ry = w * .20; top = oval(x, y - h, w / 2, ry, 40)
    s.shadow(np.concatenate([oval(x + 3, y - 1, w * .56, ry * 1.1)]), 4, .75, toward=(4, 2))
    hd = curve([[x + w * .47, y - h * .80], [x + w * .80, y - h * .82], [x + w * .84, y - h * .42], [x + w * .47, y - h * .22]], 8)
    s.strokes([(hd, w * .11, '#e8dcc6', w * .10), (hd + [0, w * .035], .6, '#8f7f88', .6), (hd + [0, -w * .04], .5, '#fff6e0', .4)])
    a = np.linspace(0, math.pi, 24); body = np.concatenate([[[x - w / 2, y - h]], np.stack([x - np.cos(a) * w * .47, y - ry * .55 + np.sin(a) * ry * .95], 1), [[x + w / 2, y - h]]])
    s.area(body, lambda X, Y: stops((X - x) / w, [(-.5, '#fbf0d8'), (-.22, '#fff6e2'), (.12, '#d9c8bd'), (.36, '#a893a0'), (.5, '#c4aeb0')]), along=88, rough=.06)
    s.area(top, '#2f6f86', rough=.05); s.area(oval(x, y - h + .4, w * .455, ry * .84, 36), '#c9b7ac', rough=.05)
    s.area(oval(x, y - h + ry * .30, w * .43, ry * .60, 36), '#3b211f', rough=.06); s.area(oval(x - w * .12, y - h + ry * .26, w * .16, ry * .16, 20), '#9a5a34', rough=.05)
    s.strokes([(oval(x, y - h, w / 2, ry, 40)[20:39], .4, '#86bfd0', .3, 1.0)])
    for u, v, q in ((-.30, .42, 1.4), (.18, .22, 1.0)): s.area(curve([[x + u * w - q, y - h * v], [x + u * w, y - h * v - q], [x + u * w + q * 1.2, y - h * v + .3], [x + u * w, y - h * v + q]], 4, True), '#26304a', rough=.05)
    r = np.random.default_rng(3)
    for k in range(3):
        t = np.linspace(0, 1, 14); q = np.stack([x + (k - 1) * w * .16 - 16 * t ** 1.5 - 3 * np.sin(t * 7 + k * 2) * t, y - h - 2 - (30 + 6 * k) * t], 1)
        s.area(np.concatenate([q - [1.2, 0], (q + [1.4, 0])[::-1]]).astype(np.float32), '#f7e6cf', along=80, rough=.12, soft=1.1, strength=.42)

def tracing_roll(s, a, b, w=15):
    """a roll of sketching paper, thin and yellowish, its loose end lifted by the wind; one sees the turns at its mouth"""
    a, b = np.float32(a), np.float32(b); l = float(np.linalg.norm(b - a)); d = (b - a) / l; n = np.float32([-d[1], d[0]]); P = lambda t, u: a + d * t + n * u * w
    s.shadow(np.float32([P(0, -.4), P(l, -.4), P(l, .5), P(0, .5)]), 4, .75, toward=(3, 5))
    s.area(np.float32([P(0, -.5), P(l, -.5), P(l, .5), P(0, .5)]), lambda X, Y: stops(((X - a[0]) * n[0] + (Y - a[1]) * n[1]) / w, [(-.5, '#e8cf96'), (-.2, '#fdf0cb'), (.15, '#e6cd96'), (.5, '#9c7c54')]), along=math.degrees(math.atan2(d[1], d[0])), rough=.07, length=26)
    m = P(l, 0); tn = math.degrees(math.atan2(d[1], d[0]))
    s.area(oval(m[0], m[1], w * .20, w * .5, 30, tn), '#d9bb80', rough=.05); s.area(oval(m[0], m[1], w * .13, w * .33, 24, tn), '#4a3436', rough=.05)
    for k in (.44, .39): s.strokes([(np.concatenate([oval(m[0], m[1], w * k * .42, w * k, 30, tn)] * 1), .35, '#7c5c40', .3)])
    s.strokes([(np.float32([P(4, .18), P(l * .5, .23), P(l - 2, .16)]), .5, '#8f6c46', .3), (np.float32([P(0, -.5), P(l, -.5)]), .6, '#fff6dc', .5), (np.float32([P(0, .5), P(l, .5)]), .7, '#5a4038', .7)])
