"""Buttermere at night, seen from the shingle at its north-western end, painted with paint.py. python3 lake.py out.png px"""
from paint_kit import *
out, px = sys.argv[1], float(sys.argv[2]); day = len(sys.argv) > 3
s = Sheet(390, 844, px, seed=6, loose=.6, night=not day, light=(.75, -.7)); H = 392
s.lamp(146, 384, 46); s.lamp(46, 668, 118, power=.95)
s.sky(0, H, ('#3f7fc0', '#86b8da', '#ead9b2'), size=26, moon=(306, 196, 17), stars=80)
s.cloud(84, 262, 210, seed=4); s.cloud(330, 268, 150, 'veil', seed=2)
p = panorama(54.5412, -3.2822, 98, 166, eye=2); L = [(p.place(q, -14, 404, H - 2, 1.55), d) for q, d in p.layers(5)]
s.hills(L, H, near='#a98548', far='#7f97c4')
s.ground([(0, 380), (120, 376), (260, 380), (390, 374), (390, H + 4), (0, H + 4)], '#8f9a4c', size=7)
s.house(118, H - 3, 56, 25, roof='#5a6478', windows=(4, 2), door='#3f6a68', lamps=.7, seed=3)
s.woods(214, 400, H, 78, ('birch', 'oak', 'pine', 'spruce'), n=6, seed=3); s.woods(-14, 74, H, 40, ('oak', 'spruce'), n=4, seed=8)
shore = lambda x: 640 + 56 * np.sin(x / 390 * 1.9 - .4) + 5 * np.sin(x / 31)
X = np.linspace(-14, 404, 60); sh = [(x, shore(x)) for x in X]
s.mirror(H, 700, [(-14, H), (404, H)] + sh[::-1], deep='#1f4a63', calm=.55, dark=.12)
s.ground(sh + [(404, 858), (-14, 858)], '#5f5a58', size=12)
bed = [(x, y - 58) for x, y in sh] + sh[::-1]
s.stones(bed, lambda y: 4.4 + (y - 560) * .012, seed=4, under=lambda x, y: np.clip(.30 + (shore(x) - y) / 70, 0, .95), deep='#3a6a78')
R = s.rng; q = R.uniform(-10, 400, 60); t = .45 + .55 * R.random(60); s.dabs(np.stack([q, shore(q) - 6 - t * 58], 1), 16 + 26 * R.random(60), 1.2 + 1.4 * (1 - t), np.stack([rgb(c) for c in ('#4f86b0', '#7fa9c4', '#2f5f86')])[R.integers(0, 3, 60)], dry=.5, bend=0)
S = [(78, 780, 128), (206, 798, 122), (326, 772, 124)]
s.stones(sh + [(404, 858), (-14, 858)], lambda y: 5 + (y - 620) * .035, seed=2, avoid=lambda x, y, r: any(((x - a) / (w * .52 + r * .2)) ** 2 + ((y - b) / (w * .28 + r * .2)) ** 2 < 1 for a, b, w in S))
for (x, y, w), k in zip(S, ('slate', 'granite', 'veined')): s.stone(k, x, y, w, w * .52, seed=len(k), turn=-4 if k == 'slate' else 3)
# the lantern on the stones, and who throws by its light
def ring(x, y, r):
    for a in (r, r * .62, r * .28): s.line(oval(x, y, a, a * .24, 26, 200, 520), 1.3, '#f2ecd4', end=.5, dry=.4, lit=a < r)
for a in ((196, 566, 21), (252, 520, 15), (294, 484, 10), (322, 458, 7)): ring(*a)
s.dabs([(343, 440)], 8, 3, '#2a2d3a', -12)
s.bird('grebe', 262, 612, 54, seed=1)
s.reeds(330, 392, lambda x: shore(x) - 14, 158, n=17, seed=5)
s.person(figure('throw', 118, 690, 196, clothes={'jumper': '#d1392c', 'jeans': '#4a6288', 'beanie': '#2f5670', 'boots': '#6a4636'}, hair='long', hair_colour='#5a3426', build='woman', age=30, light=(-.7, -.2)))
lx, ly = 44, 676
s.area(oval(lx, ly - 8, 25, 24), '#ffb648', along=0, under=False, gaps=.62, op=.25, lit=True, size=6) if s.night else None
s.area(box(lx - 7, ly - 20, 14, 19), '#ffd98a' if s.night else '#dfe6df', lit=True, size=5); s.line([(lx - 9, ly), (lx + 9, ly)], 3.4, '#33303c', smooth=False); s.line([(lx - 9, ly - 21), (lx + 9, ly - 21)], 3.2, '#33303c', smooth=False); s.line([(lx - 7, ly - 22), (lx, ly - 34), (lx + 7, ly - 22)], 1.6, '#33303c')
for a in (-7, 0, 7): s.line([(lx + a, ly - 20), (lx + a, ly)], 1.2, '#33303c', smooth=False)
f = font('Young Serif'); s.words('Stones', f, 86, 195, 108, '#f8eed6', 'middle'); s.words('Throw it low, flat and fast', font('Fraunces', 600), 18, 195, 142, '#f8eed6', 'middle')
s.save(out)
