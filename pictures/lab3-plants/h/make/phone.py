"""The first screen, upright. A terrace somewhere in the south, 24 December, about ten in the morning, seen from the roof across the lane; the sun low behind our left shoulder."""
import sys
from things import *


def lump(x, y, a, b, k):
    r = np.random.default_rng(k + 5); t = np.linspace(0, 6.283, 10)[:-1]
    return curve(np.stack([x + a * np.cos(t) * r.uniform(.85, 1.1, 9), y + b * np.sin(t) * r.uniform(.8, 1.1, 9)], 1), 4, True)


def plaster(s, shape, c=WHITE, seed=0):
    f = {}
    def col(X, Y):
        n = noise(X.shape[0], X.shape[1], 46 * s.px, seed, 3)
        return mix(mix(c, '#fffaf0', np.clip(n, 0, 1) * .8), '#e9dfd6', np.clip(-n - .15, 0, 1) * .55)
    s.area(shape, col, along=78, length=26, mark=1.3, rough=.10)


def picture(px=1, seed=3):
    s = Sheet(390, 844, px, seed, inks=INK, light=(-1, -.55))
    # ---- far off
    s.sky(0, 258, '#4aa6e0', '#eef2e6', along=-14)
    s.area(box(-2, 243, 110, 24), lambda X, Y: mix('#3f93c4', '#8cc9dc', np.clip((Y - 243) / 20, 0, 1)), along=0, length=20)
    s.strokes([([(x, y), (x + l, y)], .8, '#e8f5ee', .4) for x, y, l in ((8, 249, 12), (40, 252, 18), (22, 256, 9), (62, 248, 10))])
    s.area([(-2, 262), (10, 256), (30, 259), (52, 251), (74, 255), (100, 249), (100, 290), (-2, 290)], '#8fb39a', along=12)
    town(s, 96, 272, 420)
    # ---- the house
    plaster(s, box(92, 78, 300, 346), seed=2)
    s.area([(92, 78), (97, 78), (97, 410), (92, 410)], '#fffdf4')
    s.area(box(88, 71, 304, 8), '#d98d64', along=0, edge=.6)
    # door and the room behind it
    dx, dy, dw, dh = 284, 203, 104, 206
    s.area(box(dx - 5, dy - 5, dw + 10, dh + 5), '#dfe3ea')
    s.area(box(dx, dy, dw, dh), '#3f7f92', along=90, edge=1)
    s.area(box(dx + 6, dy + 6, dw - 12, dh - 14), lambda X, Y: mix('#1f2c4a', '#3a4a6a', np.clip((Y - dy) / dh, 0, 1)), along=70)
    s.area([(dx + 6, 382), (dx + dw - 6, 376), (dx + dw - 6, dy + dh - 8), (dx + 6, dy + dh - 8)], '#a5674e', along=0)
    s.area([(dx + 6, 402), (dx + 44, 380), (dx + 92, 378), (dx + 70, 402)], '#e6ad74', strength=.8, along=0)
    monstera(s, 361, 401, 192)
    s.area(box(dx + dw / 2 - 26, dy, 4.5, dh), '#3f7f92', edge=.6); s.area(box(dx + dw - 6, dy, 6, dh), '#3f7f92', edge=.6); s.area(box(dx + dw, dy - 5, 5, dh + 5), '#dfe3ea')
    for q in ([(292, 212), (302, 212), (292, 262)], [(316, 212), (330, 212), (316, 280)]):
        s.area(q, '#cfe6ee', strength=.28)
    s.line([(dx + 20, 296), (dx + 20, 308)], 2.4, '#f0c65a')
    # terrace floor behind
    s.area([(92, 402), (392, 402), (392, 424), (88, 424)], '#e09a70', along=0, edge=.5)
    s.strokes([([(x, 402), (200 + (x - 200) * 1.08, 424)], .8, '#b8694c') for x in range(100, 392, 24)] + [([(90, 412), (392, 412)], .7, '#b8694c')])
    # ---- the west wall and all over it
    top = lambda x: 74 + 12 * (x < 104) + 7 * math.sin(x / 23.) + 5 * math.sin(x / 9. + 1) - 5 * (x > 330)
    low = lambda x: float(np.interp(x, [84, 112, 150, 196, 232, 262, 290, 350, 392], [214, 196, 176, 164, 186, 198, 181, 176, 184])) + 5 * math.sin(x / 11.)
    trunk(s, [(240, 392), (241, 350), (252, 305), (243, 258), (250, 215), (238, 170)], 6.6, 5, seed=1)
    trunk(s, [(242, 372), (256, 330), (246, 290), (258, 240), (270, 200)], 3.4, 2.6)
    s.strokes([([(110, 76), (110, 402)], 7.6, '#c0c8de')])
    s.strokes([([(104, 74), (104, 404)], 7.4, '#8ba3b4'), ([(102.2, 74), (102.2, 404)], 1.8, '#e3eeee'), ([(106.8, 74), (106.8, 404)], 1.6, '#566a86')])
    for y in (150, 236, 322): s.strokes([([(99, y), (109, y)], 3, '#5c708a')])
    bougainvillea(s, top, low, 88, 394)
    pot(s, 104, 414, 27, 25, 'wet', '#b9603f', seed=12)
    passion(s, 104, 172, 392)
    # ---- what stands there
    pot(s, 240, 411, 37, 31, 'dry', seed=14); trunk(s, [(240, 384), (239, 372), (241, 352)], 7, 6.2)
    who = (figure('reach', 145, 414, 166, flip=True, things=False,  clothes={'jumper': '#eab63a', 'trousers': '#33497c', 'shoes': '#b5543c'}, hair='bun', build='woman', light=(-1, -.5)))
    for q in who: s.area(np.float32(q['outline']) + (15, 7), SHADE)
    s.person(who)
    lemon_tree(s, 197, 419, 194)
    s.area([(268, 416), (392, 416), (392, 425), (262, 425)], '#f3e7d3', edge=.5); s.area([(268, 408), (392, 408), (392, 417), (266, 417)], '#fbf3e4', edge=.5)
    can(s, 272, 421, 48)
    aloe(s, 322, 418, 114)
    r = np.random.default_rng(8); F = []                             # bracts that the vine has let go
    for u, v in [(r.uniform(122, 182), r.uniform(405, 421)) for _ in range(9)] + [(r.uniform(222, 262), r.uniform(414, 421)) for _ in range(4)] + [(r.uniform(350, 388), r.uniform(410, 420)) for _ in range(5)]:
        o, h, _ = blade(0, 0, r.uniform(3.6, 5), 3.6, r.uniform(0, 360), fat=.5, n=7); F += [(o * (1, .55) + (u + .8, v + .8), None, '#8a5a5c'), (o * (1, .55) + (u, v), None, ('#d8397e', '#e65c96', '#c22d78')[int(u) % 3])]
    s.strokes(F)
    # ---- the lower floor, seen through the bars
    s.area(box(86, 424, 306, 62), lambda X, Y: mix('#f3f2ee', '#bcd8ea', np.clip((Y - 424) / 60, 0, 1)), along=80)
    s.area(box(-2, 484, 394, 46), '#cc7551', along=0)
    s.strokes([([(200 + (x - 200) * .9, 485), (200 + (x - 200) * 1.05, 530)], .9, '#a3543f') for x in range(-10, 420, 30)] + [([(-2, 500), (392, 500)], .8, '#a3543f')])
    s.area([(-2, 424), (88, 368), (88, 486), (-2, 530)], '#f4ecdd') if False else None
    s.strokes([([(-4, 402), (92, 362)], 3.4, IRON)] + [([(x, 402 - (x + 4) * .417), (x, 500 - x * .15)], 1.4, IRON) for x in range(2, 92, 11)])
    strelitzia(s, 29, 507, 178)
    # ---- the railing with its rings
    s.calm(box(-60, 370, 510, 210)); s.calm(box(250, 120, 170, 360))
    bars(s, 4, 392, 426, 528)
    s.area(box(-2, 421, 394, 5.4), IRON); s.strokes([([(-2, 422.3), (392, 422.3)], 1.1, '#8fa1c0')])
    s.area(box(-2, 519, 394, 3), IRON)
    for x, st, em in ((92, 'fine', 0), (160, 'fine', 0), (228, 'fine', 1)):
        s.strokes([(curve([(x - 19, 424), (x - 19.5, 440), (x - 18, 457)], 5), 1.9, IRON), (curve([(x + 19, 424), (x + 19.5, 440), (x + 18, 457)], 5), 1.9, IRON)])
        pot(s, x, 490, 37, 36, st, saucer=False, seed=int(x), empty=bool(em))
        a = np.linspace(0, math.pi, 16); s.strokes([(np.stack([x + 18.6 * np.cos(a), 459 + 6.5 * np.sin(a)], 1), 2.2, IRON), (np.stack([x + 18.6 * np.cos(a), 458.4 + 6.5 * np.sin(a)], 1), .6, '#8fa1c0')])
    lavender(s, 92, 455, 30); geranium(s, 160, 455, 24)
    # ---- the wall below, the caper's own
    plaster(s, box(-2, 536, 394, 310), seed=5)
    s.area(box(-2, 526, 394, 10), '#e0a27a', along=0, edge=.7); s.strokes([([(x, 526), (x + 1, 536)], .8, '#a8644a') for x in range(18, 392, 38)]); s.area(box(-2, 536, 394, 7), '#9dc4e6', soft=1.4, strength=.9)
    e = [(-4, 850), (-4, 752)]                                      # the shadow of the roof we look from: its ridge tiles and its chimney
    for i in range(-1, 11):
        x = i * 41 + 6
        if i == 5: e += [(x + 1, 757), (x + 1, 727), (x - 2, 727), (x - 2, 721), (x + 8, 721), (x + 9, 714), (x + 23, 714.6), (x + 24, 722), (x + 34, 722), (x + 34, 728), (x + 31, 728), (x + 31, 760)]
        else: e += [(x + 18 - 18 * math.cos(a), 757 + i * 1.6 - 6 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    s.area([q for q in e if q[0] < 394] + [(394, 772), (394, 850)], '#bcd5ea', soft=.8, strength=.95, along=78)
    s.strokes([(curve([(328, 537), (325, 546), (331, 556), (327, 580), (334, 600), (329, 618), (336, 640)], 6), 1.5, '#8d7f8a', .3), (curve([(331, 590), (340, 598), (344, 610)], 6), .9, '#8d7f8a', .3)])
    q = np.float32([(303, 552), (308, 546), (318, 547), (324, 543), (337, 545), (343, 542), (353, 547), (351, 555), (357, 560), (350, 568), (340, 567), (333, 574), (324, 570), (314, 573), (309, 564), (302, 562)])
    s.area(q + (-1, -1.2), '#fffdf4', edge=.6); s.area(q, '#9a7f70')                  # where the lime has fallen: the stones of the wall
    for i, (a, b, c, d) in enumerate(((313, 552, 8, 4), (345, 550, 7, 4), (315, 563, 7.5, 4.4), (344, 561, 8, 4.6), (330, 549, 6, 3.4))): s.area(lump(a, b, c, d, i), ('#d9b48c', '#cba27c', '#e3c8a4', '#d2a883', '#dcbc98')[i], edge=.5)
    s.area(oval(331, 564, 5.5, 6.5), '#33263a', soft=.5)
    caper(s, 332, 566, .90)
    # ---- the words
    s.words('Not the', 'Yeseva One', 62, 17, 600, '#21509a'); s.words('Caper', 'Yeseva One', 62, 17, 656, '#21509a')
    s.words('Four are thirsty. Start with the aloe.', ('Overlock', 700), 17, 19, 685, '#26406e')
    tiles(s, 806, 40)
    redstart(s, 95, 72, 31)
    return s


if __name__ == '__main__':
    px = float(sys.argv[1]) if len(sys.argv) > 1 else 1
    px = int(px) if px == int(px) else px
    picture(px).save(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'work', 'try.png'))
