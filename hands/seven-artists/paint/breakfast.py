"""Breakfast for two by an open window, painted with paint.py. python3 breakfast.py out.png px"""
from paint_kit import *
out, px = sys.argv[1], float(sys.argv[2])
s = Sheet(390, 844, px, seed=4, loose=.55, ground='#d99a68')
# the wall, and the words on it
s.wall(box(0, 0, 390, 560), 'plaster', '#e8b96a', size=26, along=70)
s.area([(0, 0), (120, 0), (0, 330)], '#d39a55', along=112, size=22, gaps=.35, under=False, dry=.6)
f = font('Young Serif'); s.words('Slow Sunday', f, 55, 195, 88, '#4a2430', 'middle'); s.words('Breakfast for two, in twenty minutes', font('Fraunces', 600), 17.5, 195, 121, '#5a2c33', 'middle')
# the window: a bay in the morning
X0, X1, Y0, Y1 = 98, 292, 158, 420
sky = fade([(Y0, '#5b9fd4'), (300, '#cfe3dc'), (340, '#f7e3b9')], None, 0, 0)
s.area(box(X0, Y0, X1 - X0, 190), sky, along=5, size=15, gaps=.06)
s.cloud(150, 262, 110, seed=2); s.cloud(262, 238, 90, seed=6)
s.hills([[(98, 318), (130, 306), (165, 312), (200, 322), (240, 328), (292, 330)], [(180, 338), (215, 322), (250, 306), (292, 296)]], 350, near='#6f8fa0', far='#94aed0')
s.water(box(X0, 334, X1 - X0, 40), ('#9ccad2', '#4f94b5', '#3a7fa6'), size=5)
s.ground([(98, 372), (160, 362), (230, 368), (292, 356), (292, 420), (98, 420)], '#8da04e', along=-6, size=9)
s.tree('cypress', 124, 392, 92, seed=1); s.tree('apple', 262, 398, 66, seed=4)
s.house(176, 376, 40, 20, roof='#c4553a', windows=(3, 1), chimney=False)
# frame, open casements, sill
W = '#f2ead8'
for x in (X0, X1): s.line([(x, Y0 - 5), (x, Y1)], 11, W, smooth=False, dry=.1)
s.line([(X0 - 5, Y0), (X1 + 5, Y0)], 11, tone(W, -.12), smooth=False)
for z, x in ((-1, X0 - 5), (1, X1 + 5)):
    P = lambda u, v: (x + z * 50 * u, Y0 + (Y1 - Y0) * v + 17 * u * (1 if v > .5 else -1) * .9); q = [P(0, 0), P(1, 0), P(1, 1), P(0, 1)]
    s.area(q, '#9fc4c6' if z < 0 else '#c8dcd0', along=70 * z, size=10, gaps=.05); s.area([P(.1, .1), P(.8, .0), P(.35, .6), P(.1, .75)], '#e6efe0', along=60, under=False, gaps=.45, dry=.6)
    for a, b, t in ((q[0], q[1], 7), (q[1], q[2], 8), (q[2], q[3], 7), (P(0, .5), P(1, .5), 4)): s.line([a, b], t, tone(W, -.10 if z < 0 else -.28), smooth=False, dry=.1)
s.area(box(X0 - 14, Y1 - 4, X1 - X0 + 28, 13), W, along=0, size=6); s.line([(X0 - 14, Y1 + 10), (X1 + 14, Y1 + 10)], 4, tone(W, -.5), smooth=False)
s.area([(X0 - 40, Y1 + 12), (X1 + 40, Y1 + 12), (X1 + 60, 560), (X0 + 10, 560)], '#f6d58b', along=78, size=20, under=False, gaps=.35, dry=.5)
# a pot of basil on the sill
r = np.random.default_rng(2)
for i in range(16): s.leaf('round', 262 + r.normal(0, 9), Y1 - 22 + r.normal(0, 7), r.uniform(11, 17), r.uniform(-170, -10), ('#4f7a3c', '#6f9a45', '#3c6338')[i % 3], seed=i)
s.area([(248, Y1 - 24), (277, Y1 - 24), (273, Y1 - 1), (252, Y1 - 1)], '#c4603c', round=.8)
# the two at the table
A = figure('sit_table', 66, 722, 372, clothes={'blouse': '#f1e3cf', 'skirt': '#3f6f8a', 'cup': '#d9483a'}, hair='bun', hair_colour='#6b3426', build='woman', age=34, light=s.light)
B = figure('sit_table', 322, 722, 384, flip=True, clothes={'jumper': '#2f6b62', 'trousers': '#4a4458'}, hair='curly', hair_colour='#2e2426', skin='#a9704c', age=38, light=s.light, nod=7, reach={'near': (118, 318), 'far': (205, 345)}, things=False)
cups = [p for p in A if p.get('thing') and 'cup' in p['name']]
s.person(only(A)); s.person(only(B)); s.person(cups)
# the table and its cloth
T = 552; cloth = '#f4ead6'
s.area([(0, T + 8), (26, T), (364, T), (390, T + 8), (390, 844), (0, 844)], cloth, along=2, size=22, tones=3, under=tone(cloth, -.12), gaps=.05)
for i, x in enumerate(np.linspace(-.5, 1.5, 11)): s.line([(195 + (x * 390 - 195) * .80, T + 2), (195 + (x * 390 - 195) * 1.5, 846)], 4.5, '#c9584a' if i % 2 else '#dd8a70', end=9, smooth=False, dry=.5, op=.8)
for y in (578, 622, 684, 768): s.line([(-5, y), (395, y + 2)], 2.5 + (y - T) * .02, '#d77a64', smooth=False, dry=.5, op=.8)
sh = lambda x, y, rx, ry: s.area(oval(x + rx * .28, y + ry * .45, rx, ry), '#6d6384', along=0, under=False, gaps=.02, op=.55, dry=.1, size=6)
def orange(x, y, r):
    sh(x, y + r * .55, r * .95, r * .38); s.area(oval(x, y, r, r * .96), '#ec7a22', round=1); s.area(oval(x - r * .42, y - r * .46, r * .24, r * .15), '#ffd9a0', along=-35, size=2.5)
    s.dabs(np.stack([x + s.rng.normal(0, r * .4, 26), y + s.rng.normal(0, r * .38, 26)], 1), 1.6, 1.2, '#c95a18'); s.area(lump(x + r * .2, y - r * .56, r * .22, r * .16, 2), '#5f7a3c')
def half(x, y, r):
    sh(x, y + r * .4, r, r * .5); s.area(oval(x, y, r, r * .92), '#e8761f', size=4); s.area(oval(x, y - r * .03, r * .9, r * .82), '#fbe7bd', along=0, size=4)
    for i in range(10):
        a = i * 36 + 5; p = oval(x, y - r * .03, r * .78, r * .70, 6, a + 4, a + 32); s.area(np.vstack([[(x + r * .09 * math.cos(math.radians(a + 18)), y - r * .03 + r * .08 * math.sin(math.radians(a + 18)))], p]), ('#f59a2e', '#ee8424', '#f8ad46')[i % 3], along=a + 18, size=2.6, gaps=.05)
def loaf(x, y, w, h):
    sh(x, y + h * .30, w * .46, h * .22); q = lump(x, y, w, h, 8, .03, 30, .16); s.area(q, '#b8702f', round=1, size=9)
    for i in range(4):
        a = x - w * .30 + i * w * .20; p = lambda u, v: (a + u * w * .17 + v * w * .05, y - h * .40 + v * h * .56 + abs(u) * h * .02); s.area(curve([p(-.5, .12), p(.1, -.02), p(.62, .5), p(.7, 1), p(.2, .82), p(-.3, .5)], 5, True), '#efc98a', along=62, tones=3, size=5); s.line([p(-.5, .12), p(-.3, .5), p(.2, .82), p(.7, 1)], 2.6, '#7a3f1f', end=1.2, dry=.2)
def plate(x, y, r, c='#e9eef0', rim='#3f6f9e'):
    sh(x, y, r, r * .40); s.area(oval(x, y, r, r * .38), c, along=0, size=r * .16); s.area(oval(x + r * .04, y + r * .03, r * .68, r * .24), tone(c, -.12), along=0, size=r * .12); s.line(np.vstack([oval(x, y, r * .92, r * .34, 40), oval(x, y, r * .92, r * .34, 40)[:1]]), 1.6, rim, dry=.3)
# coffee pot, bread, fruit
plate(76, 612, 46); s.after('cut/croissant.png', 36, 582, 80); s.after('cut/croissant.png', 48, 594, 70, flip=True)
sh(196, 676, 40, 12); s.after('cut/moka.png', 148, 548, 112, detail=.55, tones=4, kinds=2)
sh(312, 638, 52, 14); bowl = '#3f76a3'
for n, x, y, w in (('pear2', 270, 565, 44), ('pear4', 316, 560, 46), ('pear1', 292, 572, 50)): s.after(f'cut/{n}.png', x, y, w)
s.area(curve([(262, 612), (312, 620), (364, 612), (350, 640), (330, 650), (296, 650), (276, 640)], 6, True), bowl, round=.9, size=6); s.line([(262, 612), (312, 621), (364, 612)], 3, tone(bowl, .7), dry=.3)
s.area([(16, 716), (196, 706), (214, 768), (4, 782)], '#a8683c', along=-3, size=9, tones=4); s.line([(4, 783), (214, 769)], 5, '#6d3d2a', smooth=False)
loaf(86, 704, 138, 98)
for i in range(2): s.area(lump(170 + i * 13, 742 + i * 6, 42, 54, i, .06), '#a9622c', size=4); s.area(lump(171 + i * 13, 743 + i * 6, 35, 46, i, .06), '#f0d9a6', along=70, tones=3, size=6)
orange(336, 716, 36); half(274, 736, 31)
s.line([(236, 800), (322, 776)], 7, '#5a3a35', end=6, smooth=False, dry=0); s.area([(318, 772), (380, 757), (384, 764), (324, 784)], '#c9d3d8', along=-14, size=4); s.line([(320, 774), (380, 758)], 1.4, '#ffffff')
s.save(out)
