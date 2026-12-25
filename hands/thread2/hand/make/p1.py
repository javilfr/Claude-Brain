"""a blue tit on blackthorn in flower, one morning in March"""
import sys, math, numpy as np
from thread import *
px = int(sys.argv[1]) if len(sys.argv) > 1 else 1
s = Sheet(390, 844, px, seed=4, cloth=['#b9ccd2', '#d6ddd6', '#ece4cd'])
A, B = font('Young Serif'), font('Alegreya', 600); r = np.random.default_rng(6)
# far twigs, one pale thread: depth without noise
for q in ([(-10, 300), (60, 262), (150, 240), (250, 196), (400, 182)], [(400, 420), (330, 380), (290, 330), (262, 262)], [(-10, 560), (30, 500), (52, 430), (60, 380)], [(400, 640), (350, 668), (300, 712), (276, 752)]):
    p = curve(q, 10); s.line(p, [2.6, 1.], '#a9b8b6', 'stem', shadow=.15)
    for i in range(5, len(p) - 1, 3): u = p[i] + r.normal(0, 5, 2); s.line([p[i], u], .8, '#a9b8b6', shadow=.1); s.knots(u[0] + r.normal(0, 2.6, 4), u[1] + r.normal(0, 2.4, 4), r.uniform(1.5, 2.6, 4), ['#d5dbd3', '#f1efe4'][i % 2], shadow=.2)
# the bough
main = curve([(-14, 748), (60, 712), (130, 664), (205, 640), (285, 580), (330, 520), (404, 470)], 12)
P = s.branch(main, 11, 4.5, ('#2b2527', '#5b4b48', '#a08a7c'), twigs=9, size=17, seed=5)
bird = lambda: s.after('../cut/tit.png', 48, 318, 262, fine=[(.815, .17, .055)], pop=1.08, tones=30)
for x, y in ((184, 622), (208, 612)):               # legs and toes hold the bough
    f = (x + 4, float(np.interp(x + 4, main[:, 0], main[:, 1])) - 4); s.line([(x, y - 50), (x - 2, y + 4), f], 3., '#4d5a68', 'stem')
    for d in (-9, 1, 10): s.line(curve([f, (f[0] + d * .7, f[1] - 2), (f[0] + d * 1.2, f[1] + 4 - d * .3)]), [2.4, 1.3], '#56636f', 'stem')
bird()
# blossom in bunches, buds between
free = lambda u, v: not (100 < u < 258 and v < 664)
n = 0
for x, y, a in sorted(P, key=lambda q: q[1]):
    for _ in range(4):
        b = r.uniform(-170, 10); u, v = x + 15 * math.cos(math.radians(b)), y + 15 * math.sin(math.radians(b)) + 5
        if free(u, v): s.bud(u, v, r.uniform(2.6, 3.8), b)
    for _ in range(r.integers(1, 3)):
        u, v = x + r.normal(0, 15), y + r.normal(-3, 13); n += 1
        if free(u, v): s.flower(u, v, r.uniform(15, 20), 5, '#fbf4ea', '#c9642a', r.uniform(0, .4), 16, seed=n, w=.72)
s.words('Blue tit', A, 58, 26, 96, ['#33607f', '#1d3f5c'])
s.words('on blackthorn, the first week of March', B, 18, 28, 128, '#2c4557')
s.words('Heard 6 times this week', B, 18, 364, 806, '#2c4557', 'right')
s.save('../p1.png')
