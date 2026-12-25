"""Freewheel: a bicycle workshop in the evening."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from lino import *
HERE = os.path.dirname(os.path.abspath(__file__)); px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, inks=EVENING, seed=5)
B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
ring = lambda x, y, r, w, c, n=60: (lambda t: s.area([np.c_[x + r * np.cos(t), y + r * np.sin(t)]], c, holes=[np.c_[x + (r - w) * np.cos(t), y + (r - w) * np.sin(t)]], wobble=0))(np.linspace(0, 2 * np.pi, n))
disc = lambda x, y, r, c: s.area(np.c_[x + r * np.cos(np.linspace(0, 6.283, 30)), y + r * np.sin(np.linspace(0, 6.283, 30))], c)
floor = 742
s.area(B(0, 0, 390, 150), 'teal'); s.area(B(0, 150, 390, floor), 'teal', to='sage', along=lambda x, y: np.degrees(np.arctan2(y - 262, x - 181)), light=lambda x, y: 1.32 - np.hypot((x - 181) / 190, (y - 345) / 215) * 1.02, cuts=.24, gap=6.5, length=46)
# the window with the last light
s.area(B(20, 196, 118, 372), 'night'); s.sky(202, 366, 'plum', 'gold', 26, 112, from_=.2, cuts=.5, gap=4); s.hills(367, 34, 'plum', seed=3, x0=26, x1=112, shade='night')
s.area(B(66, 200, 72, 368), 'night'); s.area(B(24, 280, 114, 285), 'night'); s.area(B(14, 370, 124, 378), 'clay')
# tools on their board
s.shadow(B(240, 204, 378, 372), 3, 4, 'night'); s.area(B(240, 204, 378, 372), 'gold')
def spanner(x, y, l, c):
    w = l * .13; s.line([(x, y + w), (x, y + l)], w, c, end=w, smooth=False); disc(x, y + l, w * .95, c); disc(x, y + l, w * .42, 'gold'); disc(x, y + w * .3, w * 1.25, c); s.area(B(x - w * .45, y - w * 1.4, x + w * .45, y + w * .3), 'gold')
for i in range(5): spanner(252 + i * 17, 218, 60 - i * 7, 'night')
s.line([(356, 220), (356, 274)], 5, 'clay', end=4.4, smooth=False); s.area([(341, 214), (371, 214), (371, 227), (350, 227), (341, 222)], 'night')
for k, (x, c) in enumerate([(252, 'clay'), (268, 'teal'), (284, 'clay')]): s.line([(x, 300), (x, 326)], 7.5, c, end=6, smooth=False); s.line([(x, 326), (x, 356)], 2.4, 'night', end=1.6, smooth=False)
for sg in (-1, 1): s.line([(318 + sg * 9, 358), (318 + sg * 10, 334), (318 + sg * 2, 314), (318 - sg * 4, 300)], 5.4, 'night', end=3.4)
ring(353, 326, 19, 4, 'night'); disc(353, 326, 4, 'night')
for a in np.arange(0, 6.28, 6.283 / 5): s.line([(353, 326), (353 + 16 * np.cos(a), 326 + 16 * np.sin(a))], 2, 'night', end=2, smooth=False)
s.area(B(0, 146, 390, 153), 'night'); s.lamp(181, 250, 86, 'night', cord=150)
# floor boards and a mat of shadow
s.area(B(0, floor, 390, 844), 'plum', to='clay', along=0, light=lambda x, y: .62 - np.abs(x - 205) / 330 - (y - floor) / 260, cuts=.9, gap=6, length=60)
s.area(curve([(30, 768), (180, 757), (360, 763), (376, 776), (210, 790), (40, 782)], 8, closed=True), 'night')
# the bicycle on its stand (measured on a racing frame: wheel 1, base 2.9 wheels' radius)
def bicycle(ox, oy, R, frame):
    P = lambda x, y: (ox + x * R, oy + y * R); T = lambda a, b, w, c, e=None: s.line([P(*a), P(*b)], w * R, c, end=(e or w) * R, smooth=False)
    rear, front, bb, seat, head, crown = (0, 0), (3.02, 0), (1.23, .22), (.76, -1.36), (2.42, -1.42), (2.58, -.98)
    for c in (rear, front):
        for a in np.arange(.1, 6.28, 6.283 / 14): s.line([P(c[0] + .08 * np.cos(a + 1.2), .08 * np.sin(a + 1.2)), P(c[0] + .9 * np.cos(a), .9 * np.sin(a))], .8, 'paper', end=.8, smooth=False)
        ring(*P(*c), R, .085 * R, 'night'); ring(*P(*c), .915 * R, .05 * R, 'paper'); disc(*P(*c), .09 * R, 'night')
    T(rear, bb, .065, frame); T(rear, seat, .055, frame); T(seat, (2.44, -1.36), .10, frame); T((2.52, -1.12), bb, .115, frame); T(seat, bb, .105, frame); T(head, crown, .13, frame)
    s.line([P(*crown), P(2.74, -.5), P(2.86, -.18), P(*front)], .09 * R, frame, end=.05 * R)
    T((.66, -1.72), seat, .07, 'paper'); s.area(curve([P(.26, -1.84), P(.44, -1.90), P(.80, -1.80), P(1.12, -1.80), P(1.10, -1.73), P(.72, -1.70), P(.42, -1.70)], 5, closed=True), 'night')
    T(head, (2.38, -1.60), .08, 'paper'); T((2.38, -1.60), (2.70, -1.66), .08, 'paper'); s.line([P(2.66, -1.68), P(2.98, -1.66), P(3.08, -1.44), P(2.92, -1.20), P(2.62, -1.16)], .10 * R, 'night', end=.10 * R)
    s.line([P(2.98, -1.64), P(3.12, -1.52), P(3.10, -1.30)], .06 * R, 'paper', end=.03 * R)
    ring(*P(*bb), .27 * R, .06 * R, 'paper'); disc(*P(*bb), .08 * R, 'paper'); T(bb, (1.42, .66), .06, 'paper'); T((1.30, .69), (1.56, .67), .07, 'night'); T(bb, (1.04, -.22), .06, 'paper')
    T((0, -.10), (1.23, -.04), .028, 'night'); T((.05, .32), (1.23, .48), .028, 'night'); disc(*P(0, 0), .13 * R, 'night'); s.line([P(0, 0), P(.07, .20), P(.04, .34)], .06 * R, 'night', end=.05 * R)
ox, oy, R = 114, 588, 63
s.line([(176, 772), (176, 448)], 8, 'night', end=8, smooth=False); s.line([(120, 778), (176, 752), (234, 778)], 7, 'night', end=6, smooth=False)
bicycle(ox, oy, R, 'clay'); s.area(B(160, 478, 192, 503), 'night'); s.line([(165, 490), (187, 490)], 2, 'gold', end=2)
try:
    from people import figure
    s.person(figure('kneel', 98, 786, 318, things=False, build='woman', hair='bun', hair_colour='#5a3448', skin='#e3a676', clothes=dict(shirt='#f4e6c8', apron='#c8603a', trousers='#1b2136', boots='#5a3448'), reach={'near': (196, 368), 'far': (176, 430)}))
    s.line([(203, 626), (228, 597)], 4.6, 'gold', end=4.6, smooth=False); disc(229, 596, 5.4, 'gold'); disc(203, 627, 4, 'gold')
except ImportError as e: print(e)
s.words('Freewheel', ('Bitter', 700), 70, 195, 96, 'paper', 'middle'); s.words('Bring it in tonight, ride it home tomorrow.', ('Bitter', 600), 16.5, 195, 128, 'paper', 'middle')
s.save(HERE + '/art/lino-1.png')
