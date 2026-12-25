"""Twin Lens: a camera shop's window after dark, a Rolleiflex 2.8 F in it."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from lino import *
HERE = os.path.dirname(os.path.abspath(__file__)); px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, inks=STREET, seed=6)
B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# the house front and its sign
s.wall(B(0, 0, 390, 718), 'deep', 'bricks', 40, to='night', open_=.35)
s.area(B(0, 44, 390, 152), 'night'); s.line([(0, 153), (390, 153)], 5, 'red', end=5); s.line([(0, 43), (390, 43)], 2, 'steel', end=2)
s.words('Twin Lens', ('Bitter', 700), 72, 195, 121, 'paper', 'middle')
# the window: dark wood round a warm room
s.area(B(20, 172, 370, 660), 'red'); s.area(B(20, 172, 26, 660), 'night'); s.area(B(364, 172, 370, 660), 'night')
gx, gy, hx, hy = 36, 188, 354, 636
s.area(B(gx, gy, hx, hy), 'red', to='lamp', along=lambda x, y: np.degrees(np.arctan2(y - 262, x - 195)),
       light=lambda x, y: 1.55 - np.hypot((x - 195) / 190, (y - 340) / 330) * 1.25, cuts=.36, gap=6.4, length=48)
for q in ([(gx, gy), (hx, gy)], [(gx, hy), (hx, hy)], [(gx, gy), (gx, hy)], [(hx, gy), (hx, hy)]): s.line(q, 2.4, 'night', end=2.4)
# what stands further back: film boxes and a lens on a shelf
s.area(B(gx, 316, 92, 322), 'night'); s.area(B(300, 316, hx, 322), 'night')
for i, (x, w, h, c) in enumerate([(42, 19, 32, 'steel'), (63, 22, 24, 'paper'), (306, 24, 22, 'paper'), (333, 17, 34, 'steel')]):
    s.area(B(x, 316 - h, x + w, 316), c); s.area(B(x, 316 - h * .62, x + w, 316 - h * .34), 'red' if c == 'paper' else 'lamp')
s.area(B(309, 282, 327, 294), 'night'); s.area(B(312, 279, 324, 282), 'silver')
s.lamp(195, 258, 104, 'night', cord=188)
# the camera on a turned table under velvet
s.area(np.vstack([curve([(gx, 590), (110, 572), (195, 568), (280, 572), (hx, 590)], 8), [(hx, hy), (gx, hy)]]), 'deep', to='steel', along=lambda x, y: 90 + (x - 195) * -.16,
       light=lambda x, y: .85 - np.abs((x - 195) / 120) - (y - 568) / 90 * .6, cuts=.5, gap=4.6)
s.area(curve([(108, 590), (190, 577), (330, 580), (346, 592), (290, 606), (170, 608)], 6, closed=True), 'night')
s.after(HERE + '/art/rollei.png', 82, 290, 232, kinds=1, detail=.72, cuts=.28, size=.55, facet=.55, inks=['night', 'steel', 'silver', 'paper'])
# its ticket
s.shadow(B(252, 600, 340, 630), 2, 3, 'night'); s.area(B(252, 600, 340, 630), 'paper'); s.words('Rolleiflex 2.8 F', ('Bitter', 700), 10.5, 296, 619, 'night', 'middle')
# below: panel, wet pavement with the light lying on it
s.area(B(20, 660, 370, 668), 'night'); s.area(B(20, 668, 370, 716), 'red'); s.area(B(34, 678, 356, 706), 'night'); s.area(B(37, 681, 353, 703), 'red')
s.area(B(0, 716, 390, 844), 'night', to='steel', along=0, light=lambda x, y: .46 - (y - 716) / 125 - np.abs(x - 195) / 900, cuts=1.2, gap=5, length=34)
s.water(720, 790, 'night', 'lamp', 70, 320, glitter=.40, over=True)
s.words('One old camera in the window', ('Bitter', 500), 18, 195, 812, 'paper', 'middle'); s.words('every evening.', ('Bitter', 500), 18, 195, 834, 'paper', 'middle')
s.save(HERE + '/art/lino-2.png')
