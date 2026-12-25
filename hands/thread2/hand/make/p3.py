"""Ullswater after dark, from the shore at Pooley Bridge: the real fells, a lamp on the stones, one more throw"""
import sys, math, numpy as np
from thread import *
from people import figure
px = int(sys.argv[1]) if len(sys.argv) > 1 else 1
s = Sheet(390, 844, px, seed=8, night=True); r = np.random.default_rng(8); A, B = font('Brygada 1918', 700), font('Brygada 1918', 600)
hor, bank = 334, 13; near = 203; shore = lambda x: 667 + 11 * math.sin(x / 63 + .6) + 5 * math.sin(x / 24) + (x / 390 - .5) * 30
s.lamp(76, 330, 46, '#ffb45a', .5); s.lamp(172, 694, 165, '#ff9a3c', 1.7)       # the boathouse, and the lamp on the beach
s.sky(['#0d1a38', '#1a2f58', '#38527e', '#7383a0'], -4, hor + 4, stars=60, quiet=(20, 26, 370, 166))
s.moon(300, 214, 17); s.cloud(208, 280, 190, 30, 'veil', seed=5); s.cloud(18, 236, 110, 30, seed=8, w_=.85)
s.hills(hor + 4, place=(54.6075, -2.8290, 195, 231), when=(160, 38), lift=1.35)
s.woods(near - 30, 396, hor + 2, 20, haze='#5a6480', seed=5, w=.8); s.woods(-6, near - 40, hor + 4, 40, seed=12, haze='#5a5a60')
edge = [(-6, hor + 2), (near + 8, hor + 3), (near + 2, hor + bank * .7), (near - 20, hor + bank), (-6, hor + bank + 1)]
s.ground(edge, ('#5b6a36', '#8c8a3e'), 7)
for k, x, h, i in (('pine', 20, 116, 7), ('spruce', 46, 97, 6), ('larch', 68, 84, 8), ('birch', 92, 86, 3), ('larch', 150, 70, 5), ('oak', 24, 66, 3)): s.tree(k, x, hor + 9, h, seed=i)
s.house(92, hor + bank, 45, 'stone', arch=True, chimney=False, seed=2); s.tree('birch', near - 4, hor + 9, 58, seed=9)
# the bottom of the lake, then the water over it
W = [(-20, hor + bank + 1), (near - 20, hor + bank), (near + 3, hor + bank * .7), (near + 9, hor + 2), (410, hor + 2)] + [(x, shore(x)) for x in range(410, -24, -5)]
s.area(box(-6, 540, 402, 310), '#4a4f55', 0, 'laid', w=1.4, flat=1); s.stones(566, 690, (4.4, 9), colours=[mix(c, '#5f8480', .4) for c in s.ROCK], light=lambda x, y: .8, seed=4)
s.water(W, lambda x: hor + bank * ease(near + 12, near - 40, x), clear=lambda x, y: np.clip(1 - .8 * ease(585, 660, y + (drift(x / 40, y / 4) - .5) * 40), .16, 1), glints=0)
for i in range(120): t = r.random() ** .9; y = hor + 6 + 210 * t; x = 303 + r.normal(0, 5 + 13 * t); l = r.uniform(2, 8) * (.6 + t); s.one(x - l, y, x + l, y, 1.15, mix('#f6e6b8', '#8fa3cc', r.random() * .7), raw=True, sheen=.5, alpha=.9 - .4 * t, shadow=.1)
s.stones(shore, 850, (4.6, 13), seed=14, light=lambda x, y: .62 + .36 * float(ease(3, 26, y - shore(x))))
line = np.array([(x, shore(x)) for x in range(-6, 400, 5)]); s.line(line, 2., '#e6ecec', 'cord'); s.line(line - [0, 4], .9, '#b9c8cc', shadow=.1)
for x, y, R, i in ((247, 616, 25, 0), (268, 578, 19, 1), (286, 549, 14, 2), (301, 527, 10, 3), (313, 511, 7, 4)): s.ring(x, y, R, '#ccd6ea', 1.1, seed=i)
# the lamp and the child
s.person(figure('throw', 108, 716, 172, clothes={'coat': '#e0a52e', 'jeans': '#46597a', 'boots': '#3f7d5c', 'beanie': '#c8382e'}, hair='braid', hair_colour='#a5562e', age=9))
s.vessel(178, 712, [(8, 0), (8, 3), (6, 4)], '#5a4a3a', pad=1); s.area(box(172.5, 692, 11, 16), lambda x, y: mix('#ffb648', '#fff6cf', np.clip(1 - np.hypot(x - 178, y - 701) / 8, 0, 1)), 90, 'satin', w=.9, raw=True, sheen=.7)
for q in ([(172, 708), (172, 691)], [(184, 708), (184, 691)], [(171, 691), (185, 691)], [(174, 688), (182, 688)]): s.line(q, 1.4, '#6a5540')
s.line(curve([(173, 690), (173, 679), (183, 679), (183, 690)]), 1., '#8a7050')
s.reeds(332, 396, 690, 280, 15)
for k, x, y, R, i in (('slate', 68, 772, 56, 1), ('quartz', 197, 794, 52, 2), ('granite', 322, 770, 48, 3)): s.stone(k, x, y, R, seed=i)
s.words('Stones', A, 98, 195, 116, ['#ffe9bd', '#e9b96c'], 'middle'); s.words('One more, before it is quite dark.', B, 20, 195, 148, '#f1e3c4', 'middle')
s.save('../p3.png')
