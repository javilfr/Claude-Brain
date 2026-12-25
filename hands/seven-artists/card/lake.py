"""Stones, the lake at night, after the true ridges above the Pragser Wildsee."""
import sys
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from card import *
from people import figure
px = float(sys.argv[2]) if len(sys.argv) > 2 else 2
s = Sheet(390, 844, px=px, seed=4, night=True)
SHORE = 392
s.sky(330, ('#6d9cc0', '#83aecb', '#a3c5d6', '#c9d6d8'), edges=[70, 165, 250], stars=80, seed=3, keep=[(20, 78, 370, 180), (296, 40, 350, 92)])
s.moon(322, 66, 17, phase=.62)
s.cloud(70, 268, 150, 34); s.cloud(345, 246, 130, 30)
p = world.panorama(46.7015, 12.0846, 138, 206)
s.hills(p, 0, 390, SHORE - 4, ('#e6dfe2', '#c3c3cc', '#7f9d98', '#4f7a72'), n=4, lift=1.12, faces=4, light=(110, 30), least=70)
s.ground([(-10, SHORE - 5), (120, SHORE - 7), (260, SHORE - 5), (400, SHORE - 7)], '#cdbf9f', up=1)
s.woods(-10, 178, SHORE - 3, 50, ('spruce', 'spruce', 'pine', 'larch', 'spruce', 'spruce', 'larch'), seed=7)
s.woods(330, 400, SHORE - 3, 62, ('spruce', 'larch', 'spruce'), seed=5)
# the boathouse on its posts
s.area([(0, SHORE), (390, SHORE), (390, 640), (0, 640)], '#2f7f8a', up=0)
for x in np.linspace(186, 336, 7): s.area([(x - 2.2, SHORE - 6), (x + 2.2, SHORE - 6), (x + 2.2, SHORE + 12), (x - 2.2, SHORE + 12)], '#8a6a4c', up=1)
s.house(180, SHORE - 2, 164, 32, wall='#a4552f', roof='#7a6a62', windows=(8, 1), door=False, lit=.7, seed=8)
s.area([(172, SHORE - 3), (392, SHORE - 3), (392, SHORE + 2), (172, SHORE + 2)], '#b98d60', up=1.5)
for x in (352, 368, 384): s.line([(x, SHORE - 2), (x, SHORE - 16)], 2, '#b98d60')
s.line([(344, SHORE - 15), (394, SHORE - 15)], 2, '#cfa577')
s.lamp(200, SHORE + 8, 60, '#ffb45e', .5)
s.mirror(SHORE + 9, 640, tint=['#2c7a86', '#5fb0b0'], strength=.72, n=7, broken=.55, seed=2)
s.glints(440, 640, '#bfe3da', n=26, long=(14, 60), seed=6)
s.glints(440, 640, '#fff6df', n=16, long=(8, 34), x0=285, x1=360, seed=9)
s.boat(118, 470, 84, view='side', hull='#c0522f')
s.bird('duck', 268, 512, 40)
for i, (x, y) in enumerate([(342, 538), (300, 556), (250, 578), (188, 604)]):      # where the stone touched
    for k in (1, .55):
        t = np.linspace(0, 2 * math.pi, 40); a = (11 + 4.2 * i) * k; s.line(np.stack([x + np.cos(t) * a, y + np.sin(t) * a * .24], 1), .9 + .2 * i, '#e9f6ef', up=.2)
shore = [(-10, 628), (90, 640), (200, 650), (300, 668), (400, 680)]
s.ground([(x, y - 22 + x * .01) for x, y in shore], '#8cc7bd', up=.7); s.ground([(x, y - 9) for x, y in shore], '#b9d2c0', up=.7)
s.ground(shore, '#cbbfa8', up=1)
big = [(76, 752, 104, 76), (196, 796, 112, 74), (318, 756, 100, 78)]
s.stones([(x, y + 3) for x, y in shore], 850, small=5, large=24, keep=[(x, y, w * .56, h * .60) for x, y, w, h in big])
s.lamp(56, 640, 120, '#ffca7a', .75)
s.person(figure('throw', x=62, y=672, h=150, clothes={'jumper': '#e0a52e', 'jeans': '#3f6a86', 'boots': '#7a4a34', 'beanie': '#c4502f'}, hair='short', build='man'))
for (x, y, w, h), c, k in zip(big, ('#6f8c92', '#c06a4c', '#8d5a70'), ('vein', 'bands', 'spots')): s.stone(x, y, w, c, k, h=h, seed=int(x))
s.lamp(196, 770, 210, '#ffd49a', .33)
s.words('Stones', ('Fraunces', 800), 76, 195, 138, '#e9b24c', 'middle', lit=.75)
s.words('Flick one low and flat, and count the skips.', ('Inter', 500), 15, 195, 172, '#fbf1da', 'middle', lit=.9)
s.save(sys.argv[1] if len(sys.argv) > 1 else 'lake.png')
