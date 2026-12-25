"""A steep street in Lisbon on a bright morning: the 28 turns out of the hill, people on the steps."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from crayon import *
from people import figure, people
import os; HERE = os.path.dirname(os.path.abspath(__file__))
px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, seed=4, inks='south', light=(-1, -.8))
VX, VY, F = 212, 648, 400                                   # the eye: 1.6 m over the street, looking up the hill
g = lambda Z: max(0, Z - 11.5) * .20                        # the street climbs from 11.5 m on
P = lambda X, Y, Z: (VX + F * X / Z, VY - F * (Y - 1.6) / Z)
s.sky(0, 660, top='#58b3dc', low='#e4efe6', along=-18)
s.cloud([(28, 236, 10), (52, 228, 17), (86, 224, 22), (120, 233, 14)], seed=3, flat=248)
s.cloud([(236, 196, 8), (258, 190, 13), (284, 194, 9)], seed=8, flat=205)
# the hill at the end of the street: small houses one above the other, trees, the castle wall
s.air = rgb('#bfe0ea')
s.area([(40, 640), (60, 400), (110, 340), (155, 306), (196, 292), (240, 290), (276, 306), (320, 338), (372, 420), (372, 640)], '#9fbf8e', along=60)
s.wall([(150, 302), (150, 286), (178, 282), (178, 276), (194, 276), (194, 280), (236, 279), (236, 270), (252, 270), (252, 284), (274, 292), (274, 308), (150, 308)], 'slabs', '#e6d5b4', 4, joint='#cbb796')
s.strokes([([[x, 281], [x, 278]], 2.2, '#e6d5b4', None) for x in np.arange(197, 236, 5)])
s.woods([(100, 350), (140, 326), (330, 352), (290, 306), (150, 304)], ['olive', 'umbrella', 'cypress', 'olive'], 44, (15, 22), haze=.35, seed=5)
r = np.random.default_rng(6)
for row in range(9):
    k_ = 1 + row * .10
    for i in range(8 if row < 6 else 6):
        x, y, w, h = 212 + (i - 4) * 27 * k_ + r.uniform(-6, 6) + row % 2 * 12, 350 + row * 23 * k_ + r.uniform(-5, 5), r.uniform(22, 32) * k_, r.uniform(18, 27) * k_
        if row % 3 == 1 and i % 2:
            s.tree(['umbrella', 'cypress', 'olive', 'palm'][int(r.integers(4))], x, y - 6, h * 1.2, haze=.25 - row * .02, seed=row * 9 + i)
        c = ['#fbf3e2', '#f6d9a4', '#f0b9a0', '#fbf3e2', '#cfe3e8'][int(r.integers(5))]
        s.area(box(x, y - h, w, h + 30), s.far(c, .22 - row * .02), along=85)
        s.area([(x - 1.5, y - h), (x + w * .5, y - h - 6), (x + w + 1.5, y - h)], s.far('#d9714b', .12), along=10)
        for k in range(3):
            for j in (0, 1):
                s.area(box(x + 4 + k * w / 3.4, y - h + 5 + j * 9 * k_, 3 * k_, 4.6 * k_), '#6d8ea6', rough=.05)
# the street itself
road = [P(-2.6, g(Z), Z) for Z in (40, 30, 22, 16, 11.5, 7, 3.2)] + [P(9, 0, 3.2), P(9, 0, 11.5)] + [P(4.6, g(Z), Z) for Z in (14, 20, 30, 40)]
s.area(road, '#d9cdbd', along=8)
s.area(box(0, P(0, 0, 11.5)[1], 390, 160), '#d9cdbd', along=4)
# houses, far ones first; (side, near, far, height, storeys, windows, colour, wall)
R = [(1, 26, 38, 10.5, 3, 3, '#fbf1dc', 'plaster', None), (1, 19, 26, 12, 4, 2, '#f2b08c', 'plaster', None), (1, 13.6, 19, 12.2, 4, 3, '#dfeaf0', 'tiles', None), (1, 8.4, 13.6, 13.5, 4, 3, '#f9dd96', 'plaster', None)]
L = [(-1, 26, 38, 9, 3, 3, '#f7d58c', 'plaster', '#3d7f6b'), (-1, 19, 26, 11.5, 4, 2, '#fbf1dc', 'plaster', None), (-1, 13, 19, 11, 3, 3, '#f0a58e', 'plaster', '#3d7f6b'), (-1, 7.6, 13, 13, 4, 3, '#fdf5e4', 'plaster', None)]
for i, (sd, a, b, h, fl, co, c, kind, sh) in enumerate(sorted(R + L, key=lambda q: -q[1])):
    X = 4.6 if sd > 0 else -4.6
    base = g(a)
    near, far_ = [P(X, base + h, a), P(X, base, a)], [P(X, base + h, b), P(X, base, b)]
    q = [far_[0], near[0], near[1], far_[1]] if sd > 0 else [near[0], far_[0], far_[1], near[1]]
    s.area([P(X, base + .2, a), P(X, base + .2, b), P(X, g(b) - .5, b), P(X, -.3, a)], tone(c, -.35), along=85)
    s.front(q, fl, co, c, kind, shutters=sh, seed=20 + i, shade=.34 if sd > 0 else 0, door=['#2f6f62', '#a8432f', '#2b4f86'][i % 3], size=5)
    if b < 38:                                               # the wall that looks over the next roof
        s.area([near[0], P(X, base + h, a), P(X + sd * .1, base + h - 2, a), near[0]], c)
# wires over the street, washing, a lamp
for a, b, k in ((P(-4.6, 9.4, 12), P(4.6, 9, 12), 9), (P(-4.6, 9.5, 17), P(4.6, 9.4, 17), 6), (P(-4.6, 12, 25), P(4.6, 12, 25), 4)):
    s.line([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + k), b], .5, '#2b2742', over=True)
s.line([(20, 352), (190, 408), (342, 432), (392, 436)], .5, '#2b2742', over=True)
a, b = P(-4.6, 8.0, 15.5), P(4.6, 8.4, 16)
wash = curve([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 10), b], 12)
s.line(wash, .45, '#6b5a55', smooth=False)
for i, c in enumerate(['#ffffff', '#e2683f', '#8dd0e6', '#fbf1dc', '#f7cd46', '#ffffff', '#2a62b0', '#f3c3b0']):
    p = wash[3 + i * 2 + (i > 3)]
    w, h = 8 + 3 * (i % 3), 11 + 5 * (i % 2)
    s.area([p, p + [w, .6], p + [w + .8, h * .55], p + [w - .3, h], p + [w * .5, h + .9], p + [.4, h - .2], p + [-.7, h * .5]], c, along=88, edge=.5)
    s.strokes([([p + [w * f, 1.5], p + [w * f + .5, h * .8]], .5, tone(c, -.35), .2) for f in (.3, .68)])
# steps up the left side
steps = [(Z, g(Z)) for Z in np.arange(6.2, 26, .62)]
rise = lambda Z: max(0, Z - 6.2) * .36
for Z in np.arange(25.4, 6.1, -.62):
    y0, y1 = rise(Z), rise(Z + .62)
    s.area([P(-4.6, y0, Z), P(-1.9, y0, Z), P(-1.9, y0, Z + .62), P(-4.6, y0, Z + .62)], '#fbf2df', along=0, rough=.08)
    s.area([P(-4.6, y1, Z + .62), P(-1.9, y1, Z + .62), P(-1.9, y0, Z + .62), P(-4.6, y0, Z + .62)], '#cfbca4', along=90, rough=.1)
    s.area([P(-1.9, y0, Z), P(-1.9, y0, Z + .62), P(-1.9, -.1, Z + .62), P(-1.9, -.1, Z)], '#a593a0', along=90, rough=.1)
rail = [P(-1.95, rise(Z) + 1.0, Z) for Z in np.arange(25, 6, -1.24)]
s.strokes([([P(-1.95, rise(Z) + 1.0, Z), P(-1.95, rise(Z), Z)], .06 * F / Z, '#2f5d56', None) for Z in np.arange(25, 6, -1.24)])
s.line(rail, .6, '#2f5d56', 2.6, smooth=False)
at = lambda X, Z, m, up=True: (P(X, 0, Z)[0], P(X, rise(Z) if up else 0, Z)[1], m * F / Z)
s.person(figure('walk_away', *at(-4.0, 14.6, 1.7), clothes={'dress': '#e2683f', 'hat': '#f1dfb0', 'shoes': '#6b4a3f'}, hair='long', build='woman'))
s.person(figure('walk_away', *at(-2.7, 11.6, 1.78), clothes={'shirt': '#f7f0e0', 'trousers': '#2a62b0', 'rucksack': '#c0573a', 'shoes': '#3a3040'}, build='man'))
s.person(people('arm_in_arm', *at(-3.5, 9.4, 1.66), a=dict(clothes={'cardigan': '#3f8f7f', 'skirt': '#5a4a6a', 'shoes': '#3a3040'}, build='woman', age=74, hair='bun', hair_colour='#d8d4cc'), b=dict(clothes={'jacket': '#8c6f58', 'trousers': '#5c6477', 'cap': '#5c6477', 'shoes': '#3a3040'}, build='man', age=76)))
# paving in front: light stones, dark waves, the rails
s.onto([(-150, 700), (540, 700), (760, 846), (-370, 846)], lambda t: (t.wall(box(0, 0, 330, 90), 'cobbles', '#ece1cd', 5, joint='#b7a998'), [t.line(curve([(x, 12 + k * 26 + (6 if (x // 22) % 2 else -6)) for x in range(-22, 360, 22)], 6), 8, '#4a4660', smooth=False) for k in (1, 2)]), 330, 90)
for off in (0, 11):
    s.line([(404, 676 + off * .8), (250, 699 + off), (120, 712 + off), (-10, 742 + off * 1.6)], 1.5, '#5d5a6c', 2.6)
    s.line([(404, 675 + off * .8), (250, 698 + off), (120, 711 + off), (-10, 740.6 + off * 1.6)], .6, '#f3efe2', .8)
s.shadow([(162, 702), (392, 678), (392, 694), (330, 706), (176, 718)], 3, .8)
s.after(os.path.join(HERE, 'ref/tram_cut.webp'), 146, 500, 306, detail=.75, tones=12)
s.line([(270, 516), (304, 470), (342, 432)], 1.6, '#8c4a3a', 1)
s.words('28', ('Josefin Sans', 700), 11, 192, 521, '#fff3c4', 'middle')
# near us
for f, x, y, h, kw in (('walk', 66, 826, 176, dict(clothes={'blouse': '#f7cd46', 'skirt': '#2a62b0', 'bag': '#c0573a', 'shoes': '#6b3a30'}, hair='bob', hair_colour='#3a2a2c', build='woman')),
                       ('sit_wall', 328, 822, 150, dict(clothes={'jumper': '#3f8f7f', 'jeans': '#46597a', 'trainers': '#f7f0e0'}, hair='curly', build='man', flip=True))):
    s.shadow(oval(x + 26, y - 1, 46, 5), 1, .7)
    if f == 'sit_wall':
        s.area([(x - 30, y - 47), (x + 70, y - 47), (x + 70, y + 2), (x - 24, y + 2)], '#c4ad97', along=4, rough=.2, edge=.6)
        s.area([(x - 34, y - 52), (x + 70, y - 52), (x + 70, y - 45), (x - 34, y - 45)], '#fbf2df', along=0, edge=.7)
    s.person(figure(f, x, y, h, things=f != 'sit_wall', **kw))
s.words('Steep Lisbon', 'Federo', 62, 195, 96, '#2b2742', 'middle', weight=.8, width=350)
s.words('Fourteen walks, uphill by tram, down by the steps', ('Josefin Sans', 500), 15.5, 195, 124, '#2b2742', 'middle')
s.save(os.path.join(HERE, f'lisbon{"" if px == 2 else "-try"}.png'))
