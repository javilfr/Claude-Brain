"""Three small ones: there, from above, in the hand."""
import sys, os, math, pickle, random
LOOK = os.environ.get('LOOK', 'WORK/wt-studio/kits/look')
sys.path[:0] = [LOOK + '/hands']
from crayon import *
from people import figure, hand
import numpy as np
T = [('Draw the schoolyard', 'Studio Weide, Hamburg, due Monday'), ('Send the forms', 'Stadt Lübeck, due Sunday'), ('Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday')]
DARK = '#23233d'
def poly(top, bottom): return list(curve(top, 8)) + list(curve(bottom, 8))[::-1]

def there():
    """Two seconds: geese over a marsh at sunrise, somebody sits and draws, and the water says what to do."""
    s = Sheet(390, 844, px=1, seed=4, inks='rose')
    s.sky(0, 300, '#6fb0c8', '#f7c98a')
    for y, h, c in ((205, 9, '#e98f7c'), (232, 7, '#f0a878'), (252, 8, '#d97f86'), (272, 6, '#f7d08a'), (150, 8, '#f0d3bd')):
        s.area(poly([(-9, y + 4), (120, y), (260, y + 3), (399, y - 6)], [(-9, y + h), (140, y + h), (250, y + h - 1), (399, y + h - 5)]), c, along=0, soft=2, strength=.75)
    s.area(oval(318, 296, 15, 15), '#fff0c0', rough=0); s.area(box(-5, 296, 400, 34), '#7d6a86', along=0)
    s.area([(-5, 299), (60, 293), (150, 297), (250, 295), (395, 298), (395, 306), (-5, 306)], '#5d5a86', along=0)
    s.area([(66, 297), (66, 268), (78, 268), (78, 297)], '#54406a'); s.area([(82, 297), (82, 274), (87, 262), (92, 274), (92, 297)], '#54406a'); s.area([(60, 298), (64, 284), (110, 284), (114, 298)], '#54406a')
    s.area(box(-5, 304, 400, 560), '#b8763f', along=0)
    W = lambda X, Y: mix('#f9d79a', '#8fc3d2', np.clip((Y - 330) / 240, 0, 1))
    s.area(poly([(399, 326), (240, 322), (90, 324), (20, 340)], [(399, 372), (240, 374), (80, 374), (20, 380)]), W, along=0)
    s.area(poly([(20, 338), (60, 392), (200, 402), (399, 404)], [(0, 380), (20, 452), (200, 458), (372, 456)]), W, along=0)
    s.area(poly([(399, 400), (340, 470), (180, 490), (-9, 488)], [(399, 548), (300, 556), (150, 562), (-9, 556)]), W, along=0)
    for i, (y, a, b) in enumerate(((349, 21, 14), (430, 21, 14), (520, 22, 14))):
        s.words(T[i][0], ('Josefin Sans', 600), a, 40 - 8 * i, y, DARK); s.words(T[i][1], ('Josefin Sans', 500), b, 40 - 8 * i, y + 18, DARK)
    s.grass(box(-5, 566, 400, 290), '#b8763f', 9)
    G = [f'{HOME}/ref/cut/g{i}.png' for i in (1, 2, 3, 4)]; r = random.Random(3)
    for i in range(29):
        t = (i // 2) / 14; x = 372 - 372 * t; y = 192 + 62 * t ** .8 + (24 if i % 2 else 0) * (1 - .3 * t) + r.uniform(-5, 5)
        s.after(G[i % 4], x - 18, y, 36 - 14 * t, flip=True, tones=4, line=0)
    for i, (x, y, w) in enumerate(((14, 580, 84), (92, 604, 92), (170, 584, 84), (40, 640, 104), (150, 654, 108))): s.after(f'{HOME}/ref/cut/s1.png', x, y, w, flip=i % 3 == 1)
    s.person(figure('sit_look', 318, 770, 330, clothes={'coat': '#d9a02c', 'trousers': '#36496f', 'boots': '#2f6a5c', 'beanie': '#b8413f', 'scarf': '#e9dcc0'}, hair='braid', build='woman'))
    s.words('Where next,', 'Federo', 58, 18, 98, DARK); s.words('Nora?', 'Federo', 58, 18, 152, DARK)
    s.words('Draw the schoolyard for Hamburg.', ('Josefin Sans', 600), 21, 18, 184, DARK)
    s.words('All 34', ('Josefin Sans', 600), 19, 326, 282, DARK); s.words('Worth it', ('Josefin Sans', 600), 19, 18, 742, '#f9ecd0')
    s.save(HOME + '/ref/s1.png')

def goose_top(s, x, y, k, a):
    f = lambda p: [(x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a))) for u, v in p]
    s.area(f([(4, -3), (2, -20), (-6, -44), (-11, -46), (-10, -22), (-8, 0), (-10, 22), (-11, 46), (-6, 44), (2, 20), (4, 3)]), '#5d6680', along=60)
    s.area(f([(-9, -20), (-11, -45), (-14, -30), (-13, 0), (-14, 30), (-11, 45), (-9, 20)]), '#20223a'); s.area(f([(-22, -3), (-10, -5), (6, -5), (12, -2), (12, 2), (6, 5), (-10, 5), (-22, 3)]), '#474b66')
    s.area(f([(6, -4), (13, -2), (24, -1.6), (24, 1.6), (13, 2), (6, 4)]), '#1d1c30'); s.area(f(oval(25, 0, 3.4, 2.6)), '#fbf3e0', rough=0)

def above():
    """Two seconds: we fly with the geese over real ditched meadows, and each field is a thing to do."""
    d = pickle.load(open(HOME + '/make/plan.pkl', 'rb')); s = Sheet(390, 844, px=1, seed=5, inks='autumn'); k = .8; cx, cy = 2560, -1600
    f = lambda p: [(195 - (q[1] - cy) * k, 470 - (q[0] - cx) * k) for q in p]
    s.area(box(0, 0, 390, 844), lambda X, Y: mix('#c99b4e', '#a9a35c', np.clip(.5 + .5 * np.sin(Y / 47 + X / 300), 0, 1)), along=8)
    for n, t, kd, l in d:
        if n == 'water' and kd == 3: s.area(f(l), '#3f86a6', along=0, edge=.8)
    s.strokes([(f(l), 3.2, '#2c6b8f', 3.2) for n, t, kd, l in d if n == 'waterway' and kd == 2])
    s.strokes([(f(l), 2.6, '#f0dfb6', 2.6) for n, t, kd, l in d if n == 'transportation' and kd == 2])
    for i, y in enumerate((330, 430, 530)):
        s.words(T[i][0], ('Josefin Sans', 600), 21, 30, y, DARK); s.words(T[i][1], ('Josefin Sans', 500), 14, 30, y + 18, DARK)
    r = random.Random(2)
    for i in range(34):
        x, y = (r.uniform(20, 380), 200 + 16 * i) if i > 5 else (50 + 58 * i, 216 + 12 * i)
        if 300 < y < 556 and x < 296: x = r.uniform(306, 380)
        goose_top(s, x, y, .5 if i > 5 else .85, -1.1 + r.uniform(-.1, .1))
    s.words('Where next,', 'Federo', 58, 18, 98, DARK); s.words('Nora?', 'Federo', 58, 18, 152, DARK); s.words('Draw the schoolyard for Hamburg.', ('Josefin Sans', 600), 21, 18, 184, DARK)
    s.save(HOME + '/ref/s2.png')

def inhand():
    """Two seconds: a lamp, a hand, a schoolyard being drawn; every tree on the plan is one of the 34."""
    s = Sheet(390, 844, px=1, seed=6, inks='desk')
    s.area(box(0, 0, 390, 844), '#2f5560', along=4)
    s.area([(-5, 205), (395, 190), (395, 700), (-5, 712)], '#f1e4c2', along=3); s.shadow([(-5, 700), (395, 690), (395, 724), (-5, 738)], 6); s.area([(-5, 700), (395, 688), (395, 716), (-5, 728)], '#e3cf9f', along=0, round=8)
    s.area([(30, 520), (250, 505), (262, 660), (40, 672)], '#e6b98a', edge=1); s.area([(262, 505), (380, 500), (384, 580), (266, 584)], '#c96a4a', edge=1)
    r = random.Random(7)
    for i in range(34):
        x, y, q = r.uniform(20, 370), r.uniform(480, 680), r.uniform(8, 16); c = '#5e9a68' if i % 7 == 0 else '#b9c9a0'
        s.area(oval(x, y, q, q), c, edge=.8); s.strokes([([(x, y), (x + q * math.cos(a), y + q * math.sin(a))], .8, DARK, .3) for a in np.linspace(0, 6.28, 9)])
    for i, y in enumerate((262, 338, 414)):
        s.words(T[i][0], ('Josefin Sans', 600), 22, 28, y, DARK); s.words(T[i][1], ('Josefin Sans', 500), 14, 28, y + 20, DARK); s.line([(28, y + 32), (360, y + 28)], .8, '#8c7a5c')
    s.person(hand('card', 300, 900, 330, clothes={'jumper': '#c9572f'}))
    s.words('Where next,', 'Federo', 58, 18, 98, '#f6ead0'); s.words('Nora?', 'Federo', 58, 18, 152, '#f6ead0'); s.words('Draw the schoolyard for Hamburg.', ('Josefin Sans', 600), 21, 18, 182, '#f6ead0')
    s.save(HOME + '/ref/s3.png')
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if __name__ == '__main__':
    for f in (there, above, inhand): f()
    from PIL import Image
    W = Image.new('RGB', (390 * 3 + 40, 844), 'white')
    for i in (1, 2, 3): W.paste(Image.open(f'{HOME}/ref/s{i}.png').convert('RGB'), ((i - 1) * 410, 0))
    W.save(HOME + '/studies.jpg', quality=92)
