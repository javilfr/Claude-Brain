"""The three small ones, side by side: there (a cut through the marsh), from above (the creeks), in the hand (tracing paper at the window)."""
import sys, os, glob, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ['LOOK'] + '/hands')
from crayon import *; from people import figure, hand
import numpy as np, cv2
INK = ['#f4b43e', '#d65a36', '#8fc6cf', '#1f5072', '#bba08a', '#1b2235']
F, T = 'Federo', ('Josefin Sans', 600)
cut = lambda n: glob.glob(f'{HERE}/geese/{n}.*')[0]
JOBS = [('Draw the schoolyard', 'Studio Weide, Hamburg, due Monday'), ('Send the forms', 'Stadt Lübeck, due Sunday'), ('Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday')]

def three(s, at, cols):
    for (a, b), (x, y), c in zip(JOBS, at, cols):
        s.words(a, T, 20, x, y, c); s.words(b, T, 14.5, x, y + 20, c)

def there():
    s = Sheet(390, 844, px=1, seed=4, inks=INK, light=(1, -.5))
    s.sky(0, 300, '#1f5f80', '#f6c06a', along=-8)
    s.area([(-5, 262), (395, 262), (395, 276), (-5, 278)], '#e88a48', soft=5)
    s.area([(-5, 290), (120, 286), (395, 288), (395, 320), (-5, 320)], '#3a4a52')
    s.area(box(70, 262, 13, 26), '#3a3a4a')
    s.area([(-5, 305), (395, 303), (395, 440), (-5, 440)], lambda X, Y: mix('#d9a24a', '#8a4a32', np.clip((Y - 305) / 110, 0, 1)), along=0)
    ys = [416, 482, 560, 636, 706, 850]; cs = ['#4a2f2c', '#94562f', '#e0bd7c', '#2f6a80', '#2a2530']
    for i in range(5):
        top = [(x, ys[i] + 5 * math.sin(x / 60 + i * 2)) for x in range(-5, 400, 10)]
        s.area(top + [(395, 850), (-5, 850)], cs[i], along=3)
    s.area([(300, 418), (322, 450), (345, 478), (375, 482), (395, 480), (395, 435), (302, 435)], '#5fa3b0', along=0)
    s.area(box(352, 262, 9, 218), '#f6ead0'); [s.area(box(352, 264 + 24 * i, 9, 12), '#c8402c') for i in range(9)]
    s.person(figure('stand', 318, 424, 150, clothes={'coat': '#e2a42c', 'jeans': '#2d4a62', 'boots': '#2c5a48', 'beanie': '#c44a30'}, hair='long', build='woman'))
    for x, n in ((20, 'a1'), (82, 'a2'), (150, 'b3')):
        s.after(cut(n), x, 372, 52)
    for x, y in ((40, 215), (80, 228), (120, 205), (160, 222), (205, 212)): s.line([(x, y - 5), (x + 7, y), (x + 14, y - 6)], 2, '#1b2235')
    s.words('Where next,', F, 60, 20, 92, '#fbe9c6'); s.words('Nora?', F, 60, 20, 150, '#fbe9c6'); s.words('Draw the schoolyard for Hamburg.', T, 21, 21, 182, '#fbe9c6')
    three(s, ((20, 520), (20, 596), (20, 668)), ('#fdeccb', '#2a2230', '#fdeccb'))
    s.words('Worth it', T, 19, 20, 456, '#f6c06a'); s.words('All 34', T, 19, 235, 222, '#fbe9c6')
    return s.pull()

def above():
    s = Sheet(390, 844, px=1, seed=5, inks=INK, light=(-1, -.4))
    s.area(box(0, 0, 390, 844), lambda X, Y: mix('#a4603a', '#cda04a', np.clip(.5 + .5 * np.sin(X / 47 + Y / 71) * np.cos(Y / 53), 0, 1)), along=30)
    s.area(curve([(-9, -9), (399, -9), (399, 190), (330, 225), (250, 196), (150, 230), (60, 205), (-9, 235)], 8), '#2f7486', along=0)
    r = np.random.default_rng(2)
    def creek(p, a, w, n):
        q = [np.array(p, float)]
        for _ in range(n): a += r.normal(0, .3); q.append(q[-1] + 26 * np.array([math.cos(a), math.sin(a)]))
        s.line(q, w * 1.5, '#5a3a34', w * .4); s.line(q, w, '#4f97a2', w * .2)
        if w > 5: [creek(q[int(k)], math.atan2(*(q[int(k)] - q[int(k) - 1])[::-1]) + d, w * .42, max(3, n // 3)) for k in np.linspace(3, n - 2, 4) for d in [r.choice((-1.0, 1.0))]]
    creek((320, 200), 1.6, 34, 24); creek((90, 210), 1.3, 13, 8)
    s.person(figure('walk_away', 290, 560, 54, clothes={'coat': '#e2a42c', 'boots': '#2c5a48', 'beanie': '#c44a30'}))
    for i in range(34): x, y = r.uniform(20, 370), r.uniform(240, 800); s.line([(x - 5, y + 3), (x, y), (x + 5, y + 4)], 2.4, '#f8efdc')
    s.words('Where next,', F, 60, 20, 92, '#fbe9c6'); s.words('Nora?', F, 60, 20, 150, '#fbe9c6'); s.words('Draw the schoolyard for Hamburg.', T, 21, 21, 182, '#fbe9c6')
    three(s, ((20, 420), (20, 520), (20, 640)), ('#fdeccb',) * 3)
    return s.pull()

def inhand():
    s = Sheet(390, 844, px=1, seed=6, inks=INK, light=(-1, -1))
    s.area(box(0, 0, 390, 844), '#1f4a68', along=-8); s.area(box(0, 210, 390, 50), '#e0895a', soft=16)
    for i, x in enumerate(range(-10, 390, 48)): s.area([(x, 330), (x, 262 - i % 3 * 9), (x + 24, 236 - i % 4 * 7), (x + 48, 262), (x + 48, 330)], tone('#28384f', i % 3 * .1)); s.area(box(x + 18, 280, 9, 13), '#f4c05a')
    s.area([(20, 300), (372, 288), (384, 760), (30, 770)], '#f1dfb8', along=88, edge=1); s.area([(14, 292), (376, 280), (378, 302), (16, 314)], '#fbf0d6', edge=1)
    for k in range(3): s.line([(60 + 90 * k, 700), (110 + 80 * k, 560), (180 + 60 * k, 470)], 2, '#8a5a4a')
    s.area([(210, 620), (330, 600), (350, 700), (225, 715)], '#c9d0a0', edge=1); s.area(oval(300, 540, 30), '#a9b98a', edge=1)
    s.person(hand('card', 240, 860, 260, clothes={'jumper': '#b5452f'}))
    s.words('Where next,', F, 60, 20, 92, '#fbe9c6'); s.words('Nora?', F, 60, 20, 150, '#fbe9c6'); s.words('Draw the schoolyard for Hamburg.', T, 21, 21, 182, '#fbe9c6')
    three(s, ((48, 350), (48, 410), (48, 470)), ('#2a2230',) * 3)
    return s.pull()

p = [np.asarray(f()) for f in (there, above, inhand)]
p = [(q * 255).clip(0, 255).astype(np.uint8) if q.dtype != np.uint8 else q for q in p]
from PIL import Image
gap = np.full((p[0].shape[0], 18, 3), 245, np.uint8)
Image.fromarray(np.concatenate([p[0][..., :3], gap, p[1][..., :3], gap, p[2][..., :3]], 1)).save(HERE + '/../studies.jpg', quality=92)
