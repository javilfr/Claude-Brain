"""phone.png: LOOK=<the kit> python3 make/phone.py [px] [out]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marsh import *
PX = float(sys.argv[1]) if len(sys.argv) > 1 else 3
OUT = sys.argv[2] if len(sys.argv) > 2 else HERE + '/../phone.png'
TITLE = os.environ.get('TITLE', 'Fondamento'); T, TB = ('Josefin Sans', 600), ('Josefin Sans', 700)
s = Sheet(390, 844, px=PX, seed=4, inks=INK, light=(1, -.45))
HORIZON, WATER = 298, 478

sky(s, HORIZON - 4)
cathedral(s, 74, HORIZON - 7, 34)
dike(s, HORIZON, 11, 206)
front = lambda x: 421 + 2.5 * math.sin(x / 37) + 1.5 * math.sin(x / 13 + 1) + (max(0, x - 296) / 30) ** 2 * 26
marsh(s, HORIZON, front)
s.area([(286, 414), (345, 410), (345, 484), (300, 484)], '#6b4a44', along=60)
creek_top(s, [(206, 300, 2.2), (214, 306, 4), (248, 316, 7), (232, 330, 11), (205, 344, 15), (250, 362, 21), (318, 384, 28), (352, 420, 36), (364, 482, 42)])
reed(s, 387, 374, 108, 10, -.07, 4)

# the 34: six on their way, five worth it, four that are gone, nineteen on the meadow
for i, (x, y) in enumerate(((12, 262), (24, 257), (37, 260), (50, 254))): bird_far(s, x, y, 7, i)
FAR = [(18, 330), (38, 322), (60, 333), (83, 321), (104, 330), (128, 320), (146, 331), (166, 322), (30, 345), (56, 351), (92, 344), (118, 350), (148, 346), (172, 352), (14, 366), (70, 368), (186, 372), (206, 384), (163, 374)]
POSE = ['b2', 'b5', 'b3', 'b4', 'b6', 'c2', 'b2', 'b5', 'a1']
for i, (x, y) in enumerate(sorted(FAR, key=lambda p: p[1])): goose(s, POSE[(i * 5 + i // 3) % 9], x, y, 9 + (y - 318) * .22, flip=i % 3 == 1, line=.4)

# the beds under it
bank = lambda y: float(np.interp(y, [420, 440, WATER, 500, 540, 600, 660, 704, 716], [298, 312, 324, 332, 341, 348, 351, 354, 372]))
E1, E2, E3, E4, E5 = (lambda x, b=b, k=k, m=m: b + m * math.sin(x / 71 + k) + 1.3 * math.sin(x / 23 + 2 * k) for b, k, m in ((486, .4, 3), (560, 2.2, 4), (632, 4.0, 3.5), (706, 1.2, 4), (792, 3.1, 6)))
wide = lambda y: 420
layer(s, E5, lambda x: 850, wide, '#c9a16a', 45, fleck='#8f6a48')
layer(s, E4, E5, wide, '#3b2a30', 44, deep='#241c28', fleck='#7a4a34')
layer(s, E3, E4, bank, '#386a8a', 43, .8, deep='#274a68', fleck='#c4743c')
layer(s, E2, E3, bank, '#e6c384', 42, deep='#b98a54')
layer(s, E1, E2, bank, '#934f30', 41, deep='#6b3a2c', fleck='#d9853c')
layer(s, front, E1, bank, '#4a2d2c', 40, .6, deep='#38222a')

for i, (x, y, a, b, k) in enumerate(((36, 822, 26, 15, 'granite'), (84, 836, 15, 9, 'gneiss'), (152, 829, 19, 11, 'gneiss'), (352, 826, 24, 14, 'granite'), (318, 840, 12, 8, 'ochre'))): s.stone(k, x, y, a, b, i * 23, i + 2)
laminae(s, lambda x: E1(x) + 2, lambda x: E1(x) + 9, 330, '#d9a06a', 9, 1); laminae(s, lambda x: E2(x) - 13, lambda x: E2(x) - 3, 338, '#e2b27c', 12, 2)
laminae(s, lambda x: E2(x) + 3, lambda x: E2(x) + 9, 340, '#b98650', 10, 3); laminae(s, lambda x: E3(x) + 4, lambda x: E3(x) + 10, 346, '#7fa9b8', 8, 4); laminae(s, lambda x: E4(x) - 14, lambda x: E4(x) - 4, 350, '#86aeb8', 14, 5)
laminae(s, lambda x: E5(x) + 8, lambda x: E5(x) + 40, 395, '#a87a4c', 26, 6)
for i, (x, y, h) in enumerate(((306, 640, 44), (292, 636, 22), (338, 640, 30), (12, 638, 13), (318, 636, 15))): rust(s, x, y, h, i)
peat_things(s, (4, 722, 372, 780))
stump(s, 256, 792, 54, 58)
s.area([(180 + 10 * i, E5(180 + 10 * i) + 1 + (i % 3)) for i in range(16)] + [(330 - 10 * i, E5(330 - 10 * i) + 8 + (i * 7 % 4)) for i in range(16)], '#b98f5e', soft=1.2, strength=.85)
shell_bed(s, 170, 344, E3, 34)
gaper(s, 326, 668, 30)
for i, (x, l, w) in enumerate(((6, 60, 2.0), (112, 52, 1.6), (150, 70, 2.6), (196, 44, 1.5), (232, 60, 2.0), (268, 72, 2.4), (296, 46, 1.6))): root(s, x, front(x) + 5, l * .8, w, 90 + (i % 3 - 1) * 12, seed=i + 3)

creek_cut(s, bank, WATER, 706, 395)
yday = gauge(s, 353, 24, WATER, 24, 24, WATER - 7 * 24 - 6, 700)
creek_cut(s, bank, WATER, 706, 395, .60)
for d in range(25, 31): s.words(str(d), TB, 12, 353 + (17 if d % 2 else 7), yday(d) - 7.5, NIGHT, 'middle')

reed(s, 0, 426, 158, 9, .04, 9, 24)
# the five that are worth it stand on the edge
for n, x, w, f in (('a1', 42, 62, 0), ('c2', 152, 58, 0), ('b3', 100, 48, 0), ('b6', 186, 34, 1), ('b4', 217, 44, 1)): goose(s, n, x, front(x) + 1, w, flip=bool(f), contrast=1.05)
NORA = figure('kneel', 266, front(266) - 3, 180, clothes={'coat': '#cf3f28', 'jeans': '#2b4a66', 'boots': '#2f6a52', 'beanie': '#2f6f78', 'scarf': '#f3e3c0'}, hair='braid', build='woman', light=(1, -.5), things=False)
s.person(NORA)
r = s.rng(3); s.strokes([([[x, front(x) + 2], [x + b * 3, front(x) - l * .6], [x + b * 7, front(x) - l]], 1.1, c, .1) for x, l, b, c in ((r.uniform(-3, 306), r.uniform(4, 13), r.normal(.25, .4), ['#e2b45c', '#b8753c', '#8b8a48', '#f0d08a', '#6b3a2c'][int(r.integers(5))]) for _ in range(330))])
H = [p for p in NORA if 'hand' in p['name']]; hx, hy = H[-1]['outline'].mean(0); rule(s, (hx, hy), (336, 470))
s.person(H[-1:])
ribbon_mark(s, 353, yday(27) - 1, 24)
# six on their way, towards the sun
for n, x, y, w in (('e5', 132, 262, 28), ('e4', 170, 260, 30), ('e2', 212, 252, 30), ('e7', 256, 246, 32), ('e3', 302, 236, 32), ('e4', 348, 232, 32)):
    try: goose(s, n, x, y + 8, w)
    except Exception as e: print(n, e)


s.words('Where next,', TITLE, 62, 19, 100, CREAM, weight=.5); s.words('Nora?', TITLE, 62, 19, 156, CREAM, weight=.5)
s.words('Draw the schoolyard for Hamburg.', T, 19.5, 20, 187, CREAM)
s.words('All 34', TB, 19, 20, 230, CREAM); s.words('Worth it', TB, 19, 20, 459, '#ffcf72')
for y, c, a, b in ((514, CREAM, 'Draw the schoolyard', 'Studio Weide, Hamburg, due Monday'), (587, '#2a1f2c', 'Send the forms', 'Stadt Lübeck, due Sunday'), (660, CREAM, 'Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday')):
    s.words(a, TB, 19, 20, y, c); s.words(b, T, 15, 20, y + 20, c)
s.save(OUT)
