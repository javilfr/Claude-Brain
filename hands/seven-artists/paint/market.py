"""A market stall, painted with paint.py. python3 market.py out.png px"""
from paint_kit import *
out, px = sys.argv[1], float(sys.argv[2])
s = Sheet(390, 844, px, seed=9, loose=.55, ground='#d99a6a'); R = s.rng
# morning over the square
s.sky(0, 230, ('#3a7fbe', '#4f93cb', '#7fb2d8'), size=22)
for i, (x, w, h, c, rf) in enumerate(((-14, 74, 112, '#d98f5a', 'gable'), (58, 58, 96, '#e9c98f', 'front'), (276, 62, 92, '#c97a62', 'front'), (334, 74, 108, '#e6d3a8', 'gable'))): s.house(x, 352, w, h + 86, c, ('#8a4438', '#a3543c')[i % 2], shutters=('#5f8a80', '#4f6f8f')[i % 2], windows=(2, 5), roofs=rf, seed=i, chimney=i % 3 == 0)
s.wall(box(0, 350, 390, 230), 'stone', '#b9a58f', size=13, seed=5)
f = font('Young Serif'); s.words('Market day', f, 58, 195, 82, '#fbf0d6', 'middle'); s.words('What is ripe, and what it costs today', font('Fraunces', 600), 17, 195, 113, '#fbf0d6', 'middle')
# under the awning: shade, a few things hanging
s.area(box(22, 208, 346, 330), '#54486a', along=88, size=22, tones=3, under=tone('#54486a', -.2)); s.area(box(22, 420, 346, 60), '#6e5a72', along=0, under=False, gaps=.4, size=12)
for x in (24, 366): s.line([(x, 196), (x, 700)], 8, '#a8713f', smooth=False, dry=0); s.line([(x - 2, 200), (x - 2, 700)], 2, '#dba868', smooth=False)
for i, x in enumerate((60, 84, 108)):                      # plaits of garlic and onions
    s.line([(x, 226), (x + 2, 300)], 2, '#c9b27c')
    for k in range(7): s.area(oval(x + (-1) ** k * 6, 252 + k * 10, 7.5, 7), ('#efe3cf', '#b8623a', '#efe3cf')[i], round=.9)
# the seller, the customer
S = figure('carry', 128, 652, 372, clothes={'shirt': '#e7d6b4', 'apron': '#3f7a6a', 'cap': '#c8402f', 'trousers': '#4a4458', 'beard': '#7a4a34'}, hair_colour='#7a4a34', age=48, build='broad', light=s.light, things=False)
s.person(S)
C = figure('stand', 312, 668, 366, flip=True, clothes={'coat': '#d8893a', 'scarf': '#3f6f9e', 'skirt': '#5a3a55'}, hair='bob', hair_colour='#3a2a2c', build='woman', age=36, light=s.light)
s.person(C)
def paperbag(x, y): 
    for n, a, b, w in (('pear2', -17, -40, 24), ('pear1', 2, -44, 25)): s.after(f'cut/{n}.png', x + a, y + b, w)
    s.area([(x - 22, y - 16), (x - 8, y - 20), (x + 6, y - 15), (x + 26, y - 19), (x + 24, y + 30), (x - 19, y + 30)], '#c9995f', along=86, tones=4, size=7); s.line([(x + 6, y - 14), (x + 8, y + 29)], 1.4, '#8f6238')
paperbag(222, 398)
# the stall: boards, and the crates that lean towards us
s.wall(box(0, 560, 390, 284), 'planks', '#8f5f3d', size=26, seed=2)
def crate(x, y, w, h, back, draw, n, lab, seed):
    """x, y its left lower corner; back: how deep one sees into it; draw(x, y, i) one thing of width n"""
    s.area([(x + 6, y - h - back), (x + w - 6, y - h - back), (x + w, y - h), (x, y - h)], '#3b2f3f', along=0, size=6); s.heap(x + 5, x + w - 5, y - h - back + n * .28, y - h - n * .02, n, draw, seed)
    for k in range(3): hh = h / 3; s.area(box(x, y - h + k * hh, w, hh - 2.2), tone('#d3a263', R.normal(0, .10)), along=0, size=hh * .5, tones=3, under=tone('#d3a263', -.3))
    for q in (x, x + w - 8): s.area(box(q, y - h - 3, 8, h + 2), tone('#b98348', .05), along=90, size=4)
    if lab: a = x + w / 2; t = 15 * len(lab) * .30 + 9; s.area([(a - t, y - h * .92), (a + t, y - h * .95), (a + t - 1, y - h * .16), (a - t + 1, y - h * .13)], '#fbf3e0', along=0, size=5, gaps=.02, under='#efe2c6'); s.words(lab, font('Fraunces', 700), 14.5, a, y - h * .36, '#4a2430', 'middle')
r_ = lambda i: np.random.default_rng(i * 17 + 5)
def ball(c, w, h=.92, leaf=None):
    def d(x, y, i):
        q = r_(i); s.area(oval(x + 1.5, y + w * .16, w * .5, w * .44), '#33283a', size=4, op=.6, under=False, gaps=.02); s.area(lump(x, y, w, w * h, i, .03), tone(c, q.normal(0, .06)), round=1); s.dabs([(x - w * .18, y - w * .2)], w * .17, w * .11, tone(c, .9), -35)
        if leaf: a = (x + w * q.normal(.05, .06), y - w * .22); s.dabs([a] * 5, w * .34, w * .08, leaf, np.arange(5) * 36 + q.uniform(0, 36)) if c != '#7c2f4c' else [s.line([(x, y - w * .38), (x + k * 3, y - w * .7), (x + k * 7, y - w * 1.02)], 2.4, ('#b03a62', '#5f8c45', '#c9527a')[k % 3], end=5 if k % 3 == 1 else 2, dry=.3) for k in (-2, -1, 0, 1, 2)]
    return d
def cabbage(x, y, i):
    w = 60; s.area(lump(x, y, w, w * .92, i, .06), '#4f7a4c', round=.8)
    for k, (a, b, z, c) in enumerate(((-14, 5, 40, '#6f9a58'), (14, 4, 42, '#5f8c55'), (0, -6, 42, '#93b56a'), (2, 6, 30, '#b9cf83'))):
        q = lump(x + a, y + b, z, z * .9, i * 5 + k, .09); s.area(q, c, round=.7)
        for t in (-60, -20, 20, 60): u = math.radians(t - 90); s.line([(x + a, y + b + z * .36), (x + a + math.cos(u) * z * .16, y + b + z * .1), (x + a + math.cos(u) * z * .4, y + b + math.sin(u) * z * .34)], 1.5, '#dbe6b4', end=.5, dry=.3)
def aubergine(x, y, i):
    a = r_(i).normal(-62, 9); u = F([math.cos(math.radians(a)), math.sin(math.radians(a))]); p = F([x, y]); n = F([-u[1], u[0]]); L = 46
    s.area(curve([p - u * L * .5, p - u * L * .3 + n * 11, p + u * L * .1 + n * 8, p + u * L * .45 + n * 4.5, p + u * L * .45 - n * 4.5, p + u * L * .1 - n * 8, p - u * L * .3 - n * 11], 6, True), '#56305f', round=1); s.line([p - u * L * .28 - n * 5, p + u * L * .15 - n * 3.5], 2.6, '#cdb2d6', end=1, dry=.3); s.dabs([p + u * L * .45, p + u * L * .40 + n * 3, p + u * L * .40 - n * 3], 13, 5, '#6f8f4a', [a, a + 40, a - 40]); s.line([p + u * L * .5, p + u * L * .68], 3, '#4f7038')
def carrot(x, y, i):
    q = r_(i); a = math.radians(q.normal(78, 9)); u = F([math.cos(a), math.sin(a)]); p = F([x, y - 8])
    for k in range(5): b = math.radians(math.degrees(a) + 180 + q.normal(0, 20)); s.line([p, p + F([math.cos(b), math.sin(b)]) * 14, p + F([math.cos(b), math.sin(b)]) * q.uniform(22, 32) + F([q.normal(0, 4), 3])], 2, ('#5f8c45', '#87a94f', '#46703c')[k % 3], end=5, dry=.5)
    s.line([p, p + u * 20, p + u * 46], 13, '#c9611f', end=2.5, dry=0); s.line([p + F([-2, 1]), p + u * 18 + F([-2, 0]), p + u * 38], 6, '#f0913a', end=1.5, dry=.2)
    for k in range(4): s.dabs([p + u * (8 + k * 8) + F([1, 0])], 6, .9, '#a34a1c')
def lemon(x, y, i):
    a = r_(i).uniform(-35, 35); t = math.radians(a); p = F([(-.60, .02), (-.50, -.10), (-.30, -.31), (0, -.38), (.30, -.31), (.50, -.10), (.60, .0), (.50, .11), (.30, .32), (0, .38), (-.30, .32), (-.50, .11)]) * 36 @ F([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) + F([x, y])
    s.area(p + F([1.5, 4]), '#33283a', size=4, op=.6, under=False, gaps=.02); s.area(curve(p, 5, True), '#f6cf2c', round=1, hue=.003); s.dabs([(x - 6, y - 7)], 7, 3.4, '#fff3b8', a)
def after(names, w, **k): return lambda x, y, i: s.after(f'cut/{names[i % len(names)]}.png', x - w / 2, y - w * .62, w, flip=i % 3 == 1, **k)
crate(8, 626, 120, 34, 38, after(['artichoke'], 46, ramps=('#24402f', '#46704a', '#7fa05a', '#c3cf8a', '#efe6bd'), detail=.35), 44, '1.20', 1); crate(134, 626, 122, 34, 38, ball('#d8412b', 31, .88, '#4f7d3c'), 31, '2.80', 2); crate(262, 626, 120, 34, 38, after(['pear1', 'pear2', 'pear3', 'pear4', 'pear2'], 33), 32, '3.10', 3)
crate(-14, 738, 150, 40, 46, cabbage, 60, '1.90', 4); crate(144, 738, 122, 40, 50, aubergine, 30, '2.40', 5); crate(274, 738, 134, 40, 46, lemon, 34, '2.20', 6)
crate(-10, 862, 200, 44, 52, carrot, 26, '', 7); crate(198, 862, 206, 44, 48, ball('#7c2f4c', 40, .92, '#8a4a6a'), 40, '', 8)
for x, y, t in ((90, 838, '1.50'), (300, 838, '1.70')): s.area([(x - 24, y - 17), (x + 24, y - 19), (x + 23, y + 7), (x - 23, y + 8)], '#fbf3e0', along=0, size=5, under='#efe2c6'); s.words(t, font('Fraunces', 700), 16, x, y, '#4a2430', 'middle')
# the awning
cols = ('#c8402f', '#f6e7c6'); n = 9; xt = np.linspace(26, 364, n + 1); xb = np.linspace(-6, 396, n + 1)
for i in range(n):
    s.area([(xt[i], 140), (xt[i + 1], 140), (xb[i + 1], 212), (xb[i], 212)], cols[i % 2], along=math.degrees(math.atan2(72, (xb[i] + xb[i + 1] - xt[i] - xt[i + 1]) / 2)), size=13, tones=3)
    a, b = xb[i], xb[i + 1]; s.area(np.vstack([[(a, 211), (b, 211)], oval((a + b) / 2, 226, (b - a) / 2, 13, 10, 0, 180)]), tone(cols[i % 2], -.22), along=88, size=8)
s.line([(-6, 212), (396, 212)], 2, '#7a2c2a', smooth=False, dry=.5, op=.7)
s.save(out)
