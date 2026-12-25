"""Stones at night: the Lej da Segl under a full moon, the Margna in new snow, somebody still up, one more stone."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from crayon import *
from people import figure
import os; HERE = os.path.dirname(os.path.abspath(__file__))
px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, seed=3, night=True, light=(-1, -1))
YH = 394                                                        # the far shore, at the height of the eye
s.sky(0, YH + 3, clear=[(24, 30, 330, 134)])
s.moon(62, 196, 15)
s.cloud([(196, 300, 14), (228, 288, 22), (262, 278, 30), (306, 272, 36), (350, 274, 40), (396, 280, 44)], seed=6, flat=332)
s.hills((46.4215, 9.7455, 184, 230), 0, 390, YH + 3, lift=1.25, sun=(150, 28), snow=2380, trees=2130, near=900, seed=2)
# the tongue of land with its wood and the house
shore = lambda x: YH + 3 - 13 * min(1, max(0, (x - 186) / 70)) ** .8
land = [(186, YH + 3)] + [(x, shore(x)) for x in range(192, 400, 8)] + [(400, YH + 4)]
s.woods([(214, 384), (250, 376), (400, 372), (400, 384)], ['larch', 'spruce', 'larch', 'pine', 'larch'], 26, (34, 56), haze=.25, seed=4)
s.area(land, '#b98a48', along=5)
s.grass(land, '#b98a48', 3, .8, ground=False)
s.house(240, 386, 76, lit=.62, seed=3)
s.lamp(262, 384, 26, '#ffc95a', .75, .5)
for k, x, h in (('birch', 219, 30), ('spruce', 232, 46), ('larch', 328, 96), ('pine', 350, 80), ('spruce', 371, 92), ('larch', 389, 84)):
    s.tree(k, x, shore(x) + 6, h, seed=int(x))
s.strokes([([(x, YH + 1), (x + 5, YH + .6)], 2.2, '#a59c90', None) for x in range(192, 392, 9)])
s.mirror(YH + 3, 700)
r = np.random.default_rng(1)
for i in range(64):                                             # the moon's road on the water, broken by the waves
    t = r.random() ** 1.3
    y, w = YH + 10 + 226 * t, (2 + 9 * t) * r.uniform(.6, 1.6)
    x = 62 + r.normal(0, 3 + 13 * t)
    s.line([(x - w, y), (x, y - .5), (x + w, y + .3)], .3, '#fff0c8', .3, .8 + 1.5 * t, glow=True)
edge = lambda x: 654 + 11 * math.sin(x / 83 + .6) + 4 * math.sin(x / 28 + 2) - 13 * x / 390
keep = [(72, 756, 64, 44), (197, 792, 68, 44), (318, 752, 64, 44)]
def bottom(t):
    t.ground(box(0, 520, 390, 324))
    t.stones(box(-6, 530, 402, 330), (3, 9.5), .85, keep=keep, seed=8)
s.shallows(bottom, 540, edge)
for x, y, q in ((200, 500, 30), (257, 475, 20), (297, 458, 14), (325, 447, 9)):
    s.rings(x, y, q)
# the bar of gravel and whoever is throwing
bar = curve([(-10, 535), (27, 530), (67, 532), (100, 536), (119, 542), (100, 549), (63, 553), (20, 557), (-10, 559)], 8, True)
girl = figure('throw', 72, 545, 116, clothes={'jacket': '#c9553a', 'jeans': '#46597a', 'boots': '#6b3a30', 'beanie': '#f1e6cc', 'scarf': '#f0b53c'}, hair='long', build='woman', age=11)
s.reflect(lambda t: t.person(figure('throw', 72, 125, 116, clothes={'jacket': '#c9553a', 'jeans': '#46597a', 'boots': '#6b3a30', 'beanie': '#f1e6cc', 'scarf': '#f0b53c'}, hair='long', build='woman', age=11)), 0, 428, 160, 130, 126, .7, limit=edge)
s.shadow(bar, 3, .8)
s.area(bar, '#b7a68c')
s.stones(bar, (2, 4.6), 1.3, seed=5)
s.person(girl)
s.bird(os.path.join(HERE, 'ref/goos_cut.webp'), 292, 574, 74, water=True, flip=True)
s.stone('serpentine', 72, 754, 56, 35, 6, 1)
s.stone('radiolarite', 197, 793, 57, 38, -9, 4, 2.6)
s.stone('granite', 318, 752, 53, 37, 7, 12, 2.6)
s.bough([(402, 170), (356, 186), (302, 184), (258, 196), (228, 214)], 'larch', 5.5, 9, 52, seed=5)
s.words('Stones', 'Federo', 118, 31, 124, '#fbf1d6', weight=1.1, width=318)
s.words('One more, by the light of the moon.', ('Josefin Sans', 500), 17.5, 33, 156, '#fbf1d6')
s.save(os.path.join(HERE, f'lake_night{"" if px == 2 else "-try"}.png'))
