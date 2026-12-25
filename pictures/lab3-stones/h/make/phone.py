"""Stones. The beach at Apgar, Lake McDonald, Montana, 16 October, half past ten in the morning."""
from things import *
from people import figure
import sys
HZ, FOOT = 296, 303
def shore(x): x = np.asarray(x, float); return 652 - 98 * sm(110, 430, x) + 4 * np.sin(x / 23.) + 2.4 * np.sin(x / 9. + 1)
def land(s):
    sky(s, HZ); clouds(s, [(215, 214, 170, 13), (352, 196, 150, 12), (120, 196, 90, 8), (300, 232, 120, 9)])
    mountains(s, HZ)
    r = s.rnd(8)
    # the far shore on the right, then the near point on the left with its wood
    s.fill([(150, HZ + 1), (240, HZ - 2.5), (392, HZ - 6), (392, HZ + 2.5), (150, HZ + 2)], '#2b4a5a')
    for i in range(95): x = 158 + 234 * (i / 95) ** .8 + r.uniform(-1, 1); h = (3 + 9 * (x - 150) / 240) * r.uniform(.7, 1.3); c = r.choice(['#24445a', '#2f5a5c', '#d99a35', '#2a4c5c'], p=[.4, .25, .13, .22]); s.fill([(x, HZ + 1 - h), (x + h * .2, HZ + 1.5), (x - h * .2, HZ + 1.5)], c)
    pt = lambda x: FOOT - 1.5 * sm(60, 160, x)
    mass = [(-4, FOOT)] + [(x, FOOT - (118 - .62 * x) * r.uniform(.72, 1.) if i % 2 else FOOT - (84 - .55 * x) * r.uniform(.8, 1.)) for i, x in enumerate(np.linspace(-4, 118, 34))] + [(150, FOOT - 3), (166, FOOT)]
    s.block([np.float32(mass)], '#1f3a4e', rub=.8)
    for x, h, k in ((4, 128, 1), (30, 120, 2), (50, 96, 1), (74, 88, 2), (17, 104, 2), (100, 66, 1), (117, 50, 2)): fir(s, x, FOOT - 3, h, ('#1a2f43', '#24485a', '#3f7068') if k == 1 else ('#1c3347', '#2b5257', '#4d7c66'), wide=.17 if k == 1 else .23, drop=.34 if k == 1 else .6)
    larch(s, 12, FOOT - 1, 118, seed=21); larch(s, 64, FOOT - 1, 112, seed=22); larch(s, 88, FOOT - 1, 74, seed=25); larch(s, 128, FOOT - 1, 42, seed=23)
    broadleaf(s, 37, FOOT, 58, seed=5); broadleaf(s, 112, FOOT - .5, 40, seed=7, stems=3); fir(s, 141, FOOT - 1, 34); fir(s, 151, FOOT - 1, 20)
    boathouse(s, 52, FOOT, 40)
    s.fill([(-3, FOOT - 3)] + [(x, pt(x) - 2.5 - r.uniform(0, 2.4)) for x in range(0, 51, 4)] + [(52, FOOT + 1.5), (-3, FOOT + 2.5)], '#b59a83'); s.ink([(-3, FOOT + 2), (52, FOOT + 1)], 1.2, .8, smooth=False)
    s.fill([(100, FOOT - 2), (140, FOOT - 3.4), (168, FOOT - .8), (150, FOOT + .6), (100, FOOT + .8)], '#c2a88c'); s.ink([(98, FOOT + .8), (150, FOOT + .7), (170, FOOT - .8)], 1., .3)
def water(s, stage=9):
    R, N = mirror(s, HZ + 2, 850)
    # the point stands nearer than the far shore: its own edge
    lenses(s, FOOT + 4, 560, 420)
    refl = s.get().copy()
    if stage < 2: return
    inside = lambda x, y: y > 470
    size = lambda y: .9 + 14 * ((y - 440) / 400) ** 1.15; flat = lambda y: float(np.interp(y, (440, 600, 844), (.34, .5, .74)))
    bed = Sheet(s.w, s.h, s.px, seed=5, ground='#1f3440'); pebbles(bed, lambda x, y: y < shore(x) + 14, size, flat, lambda x, y: 1, n=16000, seed=3, y=(448, 700))
    q = canoe(bed, 78, 560, under=(-24, 33)); bed.block([q], '#0a1c2c', op=.86, soft=.8)
    B = bed.get(); depth = np.clip((shore(s.X) - s.Y) / 170, 0, 1)
    wob = (N * (1 + 3 * depth) * s.px).astype(np.float32); gx, gy = np.meshgrid(np.arange(s.W, dtype=np.float32), np.arange(s.H, dtype=np.float32)); B = cv2.remap(B, gx + wob * .6, gy + wob * .25, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = mix(B, rgb('#1d7f88'), .72 * sm(.05, 1., depth)); lum = np.array(to_lab(refl))[..., 0]
    see = (1 - sm(.30, 1.02, depth + .10 * N)) * (1 - .30 * sm(.45, .85, lum)); see = np.maximum(see, .97 * sm(.16, .0, depth)) * sm(446, 520, s.Y + 6 * N)
    m = (s.Y > 452) * see; s.put(m.astype(np.float32), s.rubbed(B, .35))
    lenses(s, 470, 640, 90, seed=8, x=(0, 390), avoid=lambda x, y: y > shore(x) - 8)
def beach(s):
    size = lambda y: .9 + 14 * ((y - 440) / 400) ** 1.15; flat = lambda y: float(np.interp(y, (440, 600, 844), (.34, .5, .74)))
    x = np.arange(-6, 400, 4.); top = np.stack([x, shore(x)], 1)
    s.block([np.concatenate([top, [(400, 860), (-6, 860)]])], lambda X, Y: mix(rgb('#33424c'), rgb('#7d7468'), sm(4, 40, Y - shore(X))))
    keep = [(68, 666, 51, 27), (194, 657, 50, 26), (322, 661, 52, 28), (256, 727, 36, 17)]
    hollow(s, 256, 727, 37, 17.5, s.rnd(44))
    pebbles(s, lambda x, y: y > shore(x) - 1, size, flat, lambda x, y: float(y < shore(x) + 13 + 9 * math.sin(x / 31)), n=15000, seed=4, keep=keep, y=(520, 870))
    # the last small wave: a glassy lip, foam broken along it; and what the larches have dropped on the lake
    r = s.rnd(9); L = np.stack([x, shore(x) + 1.5], 1); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([d[:, 1], -d[:, 0]], 1); off = lambda k: L + nn * k
    s.ink(off(-1.6), 1., 1., 1.4, colour='#1a2836', op=.5); i = 0
    while i < len(x) - 4:
        j = i + int(r.integers(6, 17)); s.ink(off(r.uniform(-.5, .5))[i:j], .2, .2, r.uniform(1., 2.), colour='#fdf6e6'); r.random() < .4 and s.ink(off(r.uniform(4, 7))[i:i + 5], .1, .1, 1., colour='#fdf6e6', op=.55); i = j + int(r.integers(0, 2))
    q = []
    for k in range(700): u = r.uniform(-4, 394); c = .5 + .5 * math.sin(u / 19 + 1.3 * math.sin(u / 47)); (r.random() < c ** 2) and q.append((u, shore(u) + r.normal(6, 2.2) + 4 * math.sin(u / 33)))
    needles(s, q, r)
    for X, Y, a, t in ((38, 746, 17, .5), (146, 768, 19, 2.6), (306, 762, 15, -.4), (352, 792, 21, 3.5), (232, 806, 16, 1.2), (92, 812, 20, -1.), (376, 628, 11, 2.), (262, 642, 10, .4), (18, 700, 13, 2.8)): fallen(s, X, Y, a, t, r)
def lives(s):
    near, wl = canoe(s, 78, 560)
    r = s.rnd(12)
    for i in range(5, 56, 5): p = wl[i]; s.ink([p + np.float32([-9, 2 + r.uniform(0, 1.5)]), p + np.float32([0, 3]), p + np.float32([9, 1.5])], .2, .2, 2.2, colour='#173c40', op=.75)
    for x, y, q in ((172, 462, 22), (152, 414, 14.5), (142, 384, 9.6), (136, 364, 6.6), (132, 350, 4.6)): ring(s, x, y, q, 3 if q > 6 else 2, flat=.17 + .11 * (y - 300) / 210)
    for X, Y in ((129, 346), (134.5, 344.5), (131, 342), (136, 347)): s.fill(lump(X, Y, .7, .7, r, .1, 8), '#fdf6e6')
    s.fill(lump(125, 337, 3.1, 1.15, r, .08, 14, -.12), INK); s.fill(lump(125, 344.5, 2.6, .6, r, .1, 12), '#12303f', .55)
    for X, Y, a, t in ((214, 556, 10, .3), (258, 470, 6, 2.4), (196, 590, 10, 2.9), (330, 505, 7.5, -.4)): fallen(s, X, Y, a, t, r)
    merganser(s, 282, 432, 88)
    parts = figure('throw', 300, 616, 172, flip=True, clothes={'jacket': '#c9412c', 'jeans': '#34507a', 'boots': '#6b4630', 'beanie': '#e0a93a'}, hair='short', age=11, light=(1, -1))
    s.fill([(262, 613), (240, 617), (180, 628), (214, 632), (268, 619), (338, 617), (344, 611), (330, 609)], '#141f30', .4)
    s.person(parts, over=lambda p: plaid(s, [p], '#c9412c'))
    skipper(s, 68, 664, 48, 22, 'red', turn=.06, wet=.98, seed=1); skipper(s, 194, 655, 47, 21, 'green', turn=-.10, wet=.62, seed=2); skipper(s, 322, 659, 49, 22, 'blue', turn=.05, wet=.40, seed=3)
def words(s):
    s.words('Stones', font('Inknut Antiqua', 800), 84, 195, 114, '#1d2c4c', 'middle'); s.words('Flick it low and flat.', font('Inknut Antiqua', 500), 16.5, 195, 146, '#1d2c4c', 'middle')
if __name__ == '__main__':
    px = float(sys.argv[1]) if len(sys.argv) > 1 else 3; px = int(px) if px == int(px) else px; upto = int(sys.argv[2]) if len(sys.argv) > 2 else 9
    s = Sheet(390, 844, px, seed=3); land(s)
    if upto > 1: water(s, upto)
    if upto > 2: beach(s)
    if upto > 3: lives(s)
    words(s); s.save(sys.argv[3] if len(sys.argv) > 3 else '../phone.png')
