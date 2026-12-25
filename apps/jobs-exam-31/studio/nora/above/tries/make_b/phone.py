#!/usr/bin/env python3
"""phone.py [px] [out]: the first screen, upright, 390 x 844 points."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from marsh import *
px = int(sys.argv[1]) if len(sys.argv) > 1 else 1; out = sys.argv[2] if len(sys.argv) > 2 else 'a.png'
s = Sheet(390, 844, px=px, seed=4, cloth='#2a5a8c', light=SUN); r = np.random.default_rng(8)
sea = lambda x: 244 + 6 * np.sin(x / 41. + .6) + 3 * np.sin(x / 17.)
# one creek winds through the whole marsh from the sea to the broad gully; the others run into it
river = [(394, 208), (376, 256), (384, 300), (366, 344), (374, 388), (350, 428), (286, 440), (218, 428), (146, 440), (74, 432), (30, 450), (18, 484), (46, 512), (116, 518), (190, 509), (262, 520), (330, 512), (368, 534), (372, 572), (344, 612)]
creeks = [(river, [44, 24, 16, 20, 19, 22, 13, 15, 12, 15, 20, 17, 21, 12, 15, 12, 15, 21, 20, 34]),
          ([(372, 350), (322, 342), (276, 356), (226, 346), (176, 357), (118, 345), (66, 356), (-20, 344)], [18, 14, 13, 10, 10, 8, 7, 6]),
          ([(24, 478), (4, 470), (-20, 474)], [12, 9, 8]), ([(200, 350), (206, 336), (198, 322)], [8, 5, 1]), ([(300, 438), (312, 418), (304, 402)], [9, 5, 1]), ([(140, 515), (128, 500), (134, 490)], [8, 4, 1]),
          ([(410, 608), (330, 612), (250, 624), (160, 618), (80, 628), (-30, 622)], [78, 66, 56, 56, 48, 46]),
          ([(262, 640), (272, 676), (250, 706), (268, 742), (246, 778), (262, 820), (250, 870)], [26, 13, 14, 10, 13, 9, 10]), ([(262, 712), (296, 722), (318, 712)], [8, 5, 1]), ([(252, 780), (216, 772), (196, 782)], [8, 5, 1])]
L = Land(390, 844, creeks, sea, seed=5, banks=[(40, -4, 150, 36, 3)])
water(s, L, ['#174180', '#1e5598', '#2f6fae', '#6a9fca', '#a9c9db'], ['#5f93ab', '#a9b99f', '#d9c79a'], 238)
groyne(s, [(276, -8), (312, 12), (354, 24), (404, 28)])
shore(s, L)
n_, lab = cv2.connectedComponents(L.land.astype(np.uint8), connectivity=4); comp = lambda x, y: L.at(lab, x, y); at = lambda x, y: int(comp(x, y))
SAND = ['#b58d62', '#d9b98a', '#efd8ac', '#fbecc9']; GOLD = ['#9a6a2c', '#c9953f', '#e6bd62', '#f6dc92']; STRAW = ['#b88b4c', '#dcb873', '#efd59a', '#f9e8bd']; ROSE = ['#b27a58', '#dba986', '#efccab', '#f8e4c8']; SAGE = ['#8f9a72', '#b7bf90', '#d3d6a8', '#e8e6c2']; GREEN = ['#5f6a34', '#8b8f45', '#b7ac5c', '#dccb8a']
def tones(c, big, amp=.5, base=.55): return lambda x, y: ramp(c, np.clip(base + (drift(x / big, y / big * 1.6) - .5) * amp + (drift(x / 7, y / 5) - .5) * .14, 0, 1))
K = {at(60, 4): (SAND, 50, .5, .5), at(200, 295): (GOLD, 26, .6, .5), at(150, 392): (STRAW, 60, .3, .62), at(200, 474): (SAGE, 60, .3, .62), at(150, 562): (ROSE, 60, .3, .62)}
col = {i: tones(*K.get(i, (GREEN, 40, .8, .48))) for i in range(1, n_)}
LIE = lambda x, y: 12 + 30 * (drift(x / 70 + 8, y / 40) - .5)
for i in range(1, n_):
    m = lab == i
    if m.sum() > 300: meadow(s, L, m, col[i], LIE, wild=.07 if i in K and K[i][0] in (STRAW, SAGE, ROSE) else .16)
def allcol(x, y):
    o = np.zeros((np.size(x), 3), np.float32) + .6; c = comp(x, y)
    for i in range(1, n_): j = c == i; o[j] = col[i](x[j], y[j]) if j.any() else o[j]
    return o
grows = lambda x, y: y > 200
glasswort(s, L, 1500, 3, lambda x, y: (y > 200) & (drift(x / 16 + 9, y / 16) > .5)); fringe(s, L, allcol, 5600, 4.2, 7.5, 2, grows)
x, y, _ = L.edge(5, 4000, 11, grows); q = []
for a, b in zip(x, y):
    if len(q) < 46 and drift(np.float32([a / 30 + 2]), np.float32([b / 30]))[0] > .5 and all(math.hypot(a - u, b - v) > 10 for u, v in q): q.append((a, b)); purslane(s, a, b, r.uniform(2.6, 6.2), len(q))
# the bank where she stands
sh = nora_shadow(76, 288, 222, 112); s.area(sh, lambda x, y: allcol(x, y) * rgb('#665585'), LIE, 'long', 1., 7, clip=True, wild=.1, under=.9)
for x, y, R in ((18, 270, 10), (30, 330, 9), (128, 264, 9), (158, 260, 7), (340, 272, 10), (344, 318, 8), (12, 306, 7), (246, 268, 8), (320, 296, 7), (300, 264, 6)): lavender(s, x, y, R, int(x))
staff(s, 128, 336, 178, 332) if False else staff(s, 22, 296, 50, 336)
nora(s, 76, 286, 66)
plank(s, 326, 328, 320, 366)
for x, y0, n in ((340, 366, 4), (366, 452, 3), (340, 532, 5)): pegs(s, x, y0 + (62 - 12 * (n - 1)) / 2, n, 12, seed=n)
for x, y, t in ((196, 12, 160), (222, 26, 172), (30, 20, -20)): oystercatcher(s, x, y, t, 24)
# geese: five in the air, twenty-nine on the grass, all with their heads to the west wind
for x, y, t, b, sd in ((168, 612, -166, .1, 1), (222, 632, -170, -.3, 2), (238, 596, -160, .4, 3), (296, 612, -166, -.1, 4), (352, 620, -172, .3, 5)): goose_fly(s, x, y, t, 68, b, seed=sd)
flock = []
for cx, cy, n, t in ((166, 690, 4, -130), (330, 686, 4, -110), (54, 742, 5, -100), (178, 742, 4, -150), (334, 760, 5, -125), (112, 806, 4, -115), (208, 816, 1, -90), (346, 822, 2, -140)):
    k = 0
    while k < n:
        x, y = cx + r.normal(0, 30), cy + r.normal(0, 17)
        if not (12 < x < 380 and 664 < y < 836) or x < 116 and y < 708 or L.far(x, y) < 13 or any(math.hypot(x - a, (y - b) * 1.25) < 33 for a, b, _ in flock): cx += r.normal(0, .5); continue
        flock.append((x, y, t + r.normal(0, 20))); k += 1
flock.sort(key=lambda p: p[1])
for i, (x, y, t) in enumerate(flock): goose(s, x, y, t, 29, 'alert' if i in (2, 7, 12, 17, 21, 26) else 'sleep' if i in (5, 14, 19, 24) else 'graze', r.uniform(-1.2, 1.2), i)
# words
V = lambda w: font('Vollkorn', w); INK = '#2b2333'
s.words('Where next,\nNora?', V(800), 60, 22, 104, ['#fffaf0', '#fbeecb', '#f2d694'], lead=.95)
s.words('Draw the schoolyard for Hamburg.', V(600), 22, 23, 194, '#fff8e8'); s.words('Then Lübeck’s forms, by Sunday.', V(500), 16.5, 23, 217, '#fff3da')
for x, xr, y, a, b, c in ((23, 328, 391, 'Draw the schoolyard', 'Studio Weide, Hamburg, due Monday', '4 days'), (50, 354, 474, 'Send the forms', 'Stadt Lübeck, due Sunday', '3 days'), (23, 328, 558, 'Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday', '5 days')):
    s.words(a, V(700), 21, x, y, INK); s.words(b, V(500), 15, x, y + 21, INK); s.words(c, V(600), 15, xr, y, INK, 'right')
s.words('Worth it', V(700), 21, 23, 633, '#fff8e8'); s.words('All 34', V(700), 21, 23, 692, INK)
s.save(out); print(n_, len(flock))
