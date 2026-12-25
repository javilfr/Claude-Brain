"""The phone picture. python3 phone.py out.png [s]"""
import sys, time; t0 = time.time()
from scene import *
out = sys.argv[1]; S = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''
W, Ht = 1170, 2532; t = Table(W, Ht, S); say = lambda n: print(f'{time.time() - t0:6.1f} {n}', flush=True)
F = f'{R}/font/Piazzolla.ttf'; Y0 = 1200
sky(t, [128, 330, 585], ['#7DB3CB', '#9AC7D6', '#BFDADB', '#EFE4D2'])
put(t, cloud('cloudD', (375, 130, 1024, 320), 150, S), 1040, 752, 34)
put(t, cloud('cloudA', (37, 5, 790, 285), 330, S), 235, 925, 30)
say('sky'); mountain(t, -262, Y0, 1.40, 60); say('mountain')
haze(t, 1022, Y0, 140, .34, 3); haze(t, 1088, Y0, 148, .46, 5)
# the wood on the far shore
r = np.random.default_rng(12); t.poly(np.concatenate([wave(-20, 1200, Y0 - 10, 4, 160, 4), [(1200, Y0 + 6), (-20, Y0 + 6)]]), '#E9DEC6', 150)
wood = [('spruceA', 2, 318, 0), ('spruceC', 84, 232, 0), ('larchB', 150, 215, 0), ('spruceS', 214, 132, 0), ('birchB', 300, 176, 0), ('spruceA', 384, 252, 1), ('pineA', 474, 222, 0), ('spruceB', 552, 156, 0), ('larchA', 640, 150, 1), ('spruceS', 716, 176, 1), ('pineB', 790, 214, 0), ('spruceC', 880, 206, 1), ('birchB', 972, 200, 1), ('spruceA', 1062, 300, 0), ('larchB', 1150, 218, 1)]
for i, (k, x, h, f) in enumerate(wood): put(t, tree(k, h, S, bool(f)), x, Y0 + 1 + (i % 3) * 2, 156 + (i * 7 % 5) * 5, shade=1.0)
b = wave(-20, 1200, Y0 - 1, 5, 90, 8); t.poly(np.concatenate([b, wave(-20, 1200, Y0 + 13, 6, 120, 9)[::-1]]), '#EFE3CC', 156); say('wood')
# water, mirrored; the house is mirrored about its own foot
YH, HX, HK = 1392, 520, .80; up = t.C.copy(); tmp = Table(W, Ht, S, '#FF00FF'); house(tmp, HX, YH, HK, 200); boat(tmp, 300, YH + 26, 235, 200)
key = np.abs(tmp.C - rgb('#FF00FF')).sum(2) > .02; h0 = int((2 * Y0 - YH) * S); sh = int((YH - Y0) * S); src = up.copy(); k2 = np.zeros_like(key); a = tmp.C.copy()
n = int(Y0 * S); k2[:n] = key[sh:sh + n] if False else 0
# a point p above the house's foot shows at 2 YH - p; reflect() reads row 2 Y0 - y, so the house goes to p - 2 (YH - Y0)
k2[:-2 * sh] = key[2 * sh:]; a[:-2 * sh] = tmp.C[2 * sh:]; src[k2] = np.clip(a[k2] * np.array([1.55, 1.02, .92], np.float32), 0, 1); del tmp
Y1 = 1905; water = [(Y0, '#3E8F93'), (1420, '#2F9296'), (1640, '#35A3A0'), (1800, '#4DB5AB'), (Y1, '#6CC4B4')]
# the shallows: shingle under see-through sheets, the deep water ends in a wave above them; then the dry beach
g, gf = Ground(Y0, Ht, 1.42, .62, 500), Ground(Y0, Ht, .62, .62, 300); shore = wave(-20, 1200, 0, 16, 230, 21); slope = lambda x: 1930 + 175 * (x / 1170) ** 1.2
bed = lambda d, sd, amp=10: [(x, slope(max(0, x)) + d + v[1]) for x, v in zip(np.arange(-20, 1209, 9), wave(-20, 1200, 0, amp, 210, sd))]
yy = np.arange(t.h)[:, None] / S
def below(line): p = np.array(line); return np.asarray(yy >= np.interp(np.arange(t.w) / S, p[:, 0], p[:, 1])[None], np.uint8)
E0 = bed(-205, 31, 14); L1, L2, L3 = bed(-142, 32, 12), bed(-70, 33, 12), bed(6, 34, 9); m = below(E0)
stones = [(222, 2262, 330), (596, 2392, 372), (948, 2262, 336)]
off = [(x, y + 10, w * .47, w * .30) for x, y, w in stones]
sand = np.ones((t.h, t.w, 1), np.float32) * (rgb('#A0968A') + noise(t.h, t.w, 90 * S, 3)[..., None] * .02); t.lay(m, sand, 80); pebbles(t, gf, 1700, Ht, 80, 7, (), True); pebbles(t, g, 1700, Ht, 83, 2, off); say('pebbles')
for line, tint, a_, z in ((L3, '#B4E3D0', .30, 98), (L2, '#74CBBB', .43, 108), (L1, '#43AEA8', .58, 118)): vellum(t, (below(line) == 0) & (m > 0), tint, a_, z, .6)
q = np.array(L3); t.poly(np.concatenate([q + (0, -7), (q + (0, 5 + 0))[::-1]]), '#FBF7EA', 102)
reflect(t, Y0 + 10, Y1 + 190, 1.0, water, 130, 11, src=src, share=(.05, .46), mask=1 - m); say('water'); up = src = None
for i, (x, d) in enumerate(((275, 575), (403, 575), (549, 575), (668, 573), (794, 574), (901, 573), (964, 592), (1060, 590))): streak(t, HX + (x - 222) * HK, YH + (d - 580) * HK, 15, 92, ['#7A7260', '#66695A', '#857B66'][i % 3], 160, 40 + i)
slivers(t, 420, YH + 28, 215, 64, ['#7C5B47', '#8E6B50', '#5F5B4B', '#7C5B47'], 158, 5); slivers(t, 306, 1564, 168, 44, ['#D8D2BC', '#9FA48F', '#C9C9B4', '#5E7A66'], 158, 8, 26)
house(t, HX, YH, HK, 222); boat(t, 300, YH + 26, 235, 184); say('house')
drake(t, 300, 1560, 205, 176)
thrower(t, 175, 1990, 318, 140); say('people')
for x, y, w in ((470, 1838, 150), (668, 1748, 112), (826, 1684, 82), (950, 1640, 58)): rings(t, x, y, w, 2 if w > 70 else 1)
t.poly([(1012, 1600), (1024, 1594), (1040, 1597), (1046, 1603), (1032, 1609), (1016, 1607)], '#3E4A55', 200)
skipstone(t, 222, 2262, 330, .70, .10, ['#4E5F66', '#61747A', '#76898C', '#8D9E9D', '#A6B4AF'], 96, 'vein', 3)
skipstone(t, 596, 2392, 372, .62, -.08, ['#9C4433', '#B65A42', '#CB7354', '#DB8E6C', '#E8AA88'], 96, 'bands', 8)
skipstone(t, 948, 2262, 336, .72, .16, ['#5B3A4C', '#73495A', '#8A5B69', '#A0707A', '#B78A8F'], 96, 'spots', 5); say('stones')
boots(t, 372, 2066, 78, 98)
letters(t, 'Stones', F, 282, 66, 400, '#B4482F', 74, '#FBF3E2', .9, 'ls', 9)
letters(t, 'Flick one low and flat,', F, 56, 74, 486, '#17404F', 30, None, .35, 'ls', 7, 750)
letters(t, 'and count the skips.', F, 56, 74, 552, '#17404F', 28, None, .35, 'ls', 7, 750)
larch(t, 1215, -30, .66, -.38, 60); say('letters')
p = light(t); say('light'); Image.fromarray((p * 255 + .5).astype(np.uint8)).save(out); say(f'done, {t.k} sheets')
