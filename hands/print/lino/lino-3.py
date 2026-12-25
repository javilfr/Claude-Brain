"""Lake Sils after dark: Piz da la Margna after a photograph, the boathouse lit, somebody on the shore."""
import sys; sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from lino import *
HERE = os.path.dirname(os.path.abspath(__file__)); px = float(sys.argv[1]) if len(sys.argv) > 1 else 2
s = Sheet(390, 844, px, inks=LAKE, night=True, seed=3)
hz = 446
s.sky(0, hz, 'night', 'blue', from_=.30, cuts=.5)
r = np.random.default_rng(8)
for i in range(30):      # stars: single touches of the gouge
    x, y, d = r.uniform(8, 382), r.uniform(12, 300), r.uniform(.9, 1.7)
    if not (24 < y < 172 and 30 < x < 360): s.area([(x - d, y), (x, y - d), (x + d, y), (x, y + d)], 'paper', lit=True)
a = np.linspace(.9, 5.0, 40); b = np.linspace(5.0, .9, 40)      # the moon, three days old
s.area(np.vstack([np.c_[318 + 17 * np.cos(a), 214 + 17 * np.sin(a)], np.c_[326 + 15 * np.cos(np.linspace(4.55, 1.35, 40)), 211 + 15 * np.sin(np.linspace(4.55, 1.35, 40))]]), 'paper', lit=True)
s.cloud(330, 262, 150, 'stone', 'blue', h=36, seed=4, light=(0, -1))
s.after(HERE + '/../cut/mt2.png', -14, 236, 440, 200, kinds=1, tones=4, inks=['n_night', 'n_blue', 'n_stone', 'n_paper'], along=lambda x, y: 28 + 40 * np.sin(x / 75), detail=0, size=1.5, cuts=.55, gap=3.6)
s.hills(hz, 62, 'night', seed=12, x0=-10, x1=215, ridge=[(-10, 372), (40, 380), (85, 404), (150, 414), (215, 442)], shade='night')
s.woods(-8, 196, hz, 44, ('spruce', 'spruce', 'larch', 'pine'), {'larch': 'gold'}, seed=4, dense=1.05, light=1)
s.woods(330, 400, hz + 2, 84, ('spruce', 'larch'), {'larch': 'gold'}, seed=9, dense=.8, light=-1); s.tree('birch', 214, hz + 1, 74, 'gold', seed=5, light=1); s.tree('spruce', 232, hz + 1, 100, seed=7, light=1)
s.area([(196, hz + 3), (215, hz - 3), (300, hz - 5), (394, hz - 3), (394, hz + 3)], 'green')
s.house(244, hz + 1, 84, 56, wall='gold', roof='night', windows=1, chimney=False)
s.mirror(hz + 3, 640, 'blue', calm=.86, seed=2)
s.water(500, 640, 'blue', 'lamp', 236, 300, glitter=.30, over=True); s.water(560, 660, 'blue', 'stone', glitter=.10, over=True, seed=5)
# shallow water with its stones, the beach
X = np.arange(-4, 398, 6); shore = lambda x: 688 + 26 / (1 + np.exp(-(x - 170) / 40)) + 3 * np.sin(x / 23)
s.stones(np.vstack([np.c_[X, 640 + 5 * np.sin(X / 31)], np.c_[X, shore(X)][::-1]]), 20, under='green', far=.5, seed=4)
s.water(632, 712, 'blue', 'stone', glitter=.14, over=True, seed=7)
s.line(np.c_[X, shore(X)], 2.6, 'paper', end=2.6)
s.stones(np.vstack([np.c_[X, shore(X) + 1], [[394, 844], [-4, 844]]]), 19, ('stone', 'stone', 'blue', 'stone', 'pale'), far=.6, seed=5)
for i, (k, c, x) in enumerate([('speckled', 'red', 74), ('veined', 'green', 196), ('banded', 'blue', 318)]): s.stone(k, x, 826 + (i % 2) * 6, 104, c, seed=i + 11, light=(.4, -1))
s.after(HERE + '/../cut/goos.png', 262, 566, 84, kinds=3, detail=.3, size=.8, flip=False)
for x, y, w in ((150, 614, 34), (186, 592, 24), (214, 575, 16)):      # where the stone has been
    t = np.linspace(.2, 2.94, 20); s.line(np.c_[x + w * np.cos(t), y + w * .2 * np.sin(t)], 1.8, 'paper', end=.7, mid=2.4)
try:
    from people import figure
    s.person(figure('throw', 84, 716, 178, clothes=dict(jumper='#bc422a', trousers='#2c6892', beanie='#e2a02c', boots='#14243a')), lit=True)
except ImportError as e: print(e)
s.words('Stones', ('Bitter', 700), 96, 195, 118, 'paper', 'middle'); s.words('Flick one low and flat.', ('Bitter', 600), 20, 195, 152, 'paper', 'middle')
s.save(HERE + '/art/lino-3.png')
