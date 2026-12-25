"""The wide picture, composed anew. python3 desk.py out.png [s]"""
import sys, time; t0 = time.time()
from scene import *
out = sys.argv[1]; S = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
W, Ht = 2880, 1800; t = Table(W, Ht, S); say = lambda n: print(f'{time.time() - t0:6.1f} {n}', flush=True)
F = f'{R}/font/Piazzolla.ttf'; Y0 = 900; K = 1.72; X0 = 1119
sky(t, [112, 205, 490], ['#7DB3CB', '#9AC7D6', '#BFDADB', '#EFE4D2'], amp=26)
put(t, cloud('cloudA', (37, 5, 790, 285), 330, S, least=16000), 800, 700, 22); put(t, cloud('cloudD', (375, 130, 1024, 320), 210, S), 1560, 520, 24); put(t, cloud('cloudD', (20, 350, 700, 520), 180, S, True), 2740, 330, 34)
mountain(t, X0, Y0, K, 60, True); hillside(t, -40, Y0, 1400, 470, 112, True); say('mountain')
haze(t, 722, Y0, 140, .34, 3, amp=20, long=300); haze(t, 790, Y0, 148, .46, 5, amp=18, long=260)
r = np.random.default_rng(12); t.poly(np.concatenate([wave(-20, 2900, Y0 - 12, 5, 160, 4), [(2900, Y0 + 6), (-20, Y0 + 6)]]), '#E9DEC6', 150)
wood = [('spruceA', 30, 420, 0), ('spruceC', 150, 300, 0), ('larchB', 268, 330, 0), ('spruceB', 372, 236, 1), ('spruceA', 470, 372, 1), ('birchB', 590, 262, 0), ('spruceS', 684, 200, 0), ('pineA', 790, 300, 0), ('spruceC', 895, 214, 1), ('larchA', 1000, 196, 0), ('spruceA', 1108, 282, 0), ('birchB', 1205, 206, 1), ('spruceS', 1290, 216, 1), ('spruceB', 1376, 180, 0), ('pineB', 1480, 262, 0), ('larchB', 1590, 238, 1), ('spruceA', 1690, 300, 1), ('spruceC', 1800, 222, 0), ('birchB', 1905, 240, 0), ('spruceA', 2020, 318, 0), ('larchA', 2150, 230, 1), ('pineA', 2275, 310, 1), ('spruceB', 2380, 250, 0), ('larchB', 2490, 312, 0), ('spruceA', 2610, 380, 1), ('birchB', 2725, 280, 1), ('spruceA', 2850, 430, 0)]
for i, (k, x, h, f) in enumerate(wood): put(t, tree(k, h, S, bool(f)), x, Y0 + 1 + (i % 3) * 2, 156 + (i * 7 % 5) * 5)
b = wave(-20, 2900, Y0 - 1, 5, 90, 8); t.poly(np.concatenate([b, wave(-20, 2900, Y0 + 13, 6, 130, 9)[::-1]]), '#EFE3CC', 156); say('wood')
YH, HX, HK = 1140, 1790, 1.245; tmp = Table(W, Ht, S, '#FF00FF'); house(tmp, HX, YH, HK, 200); key = np.abs(tmp.C - rgb('#FF00FF')).sum(2) > .02; sh = int((YH - Y0) * S); src = t.C.copy(); src[:-2 * sh][key[2 * sh:]] = np.clip(tmp.C[2 * sh:][key[2 * sh:]] * np.array([1.55, 1.02, .92], np.float32), 0, 1); del tmp, key
g, gf = Ground(Y0, Ht, 1.75, .62, 1300), Ground(Y0, Ht, .78, .62, 700); slope = lambda x: 1395 + 150 * (x / W) ** 1.2
bed = lambda d, sd, amp=12: [(x, slope(max(0, x)) + d + v[1]) for x, v in zip(np.arange(-20, 2919, 9), wave(-20, 2910, 0, amp, 300, sd))]
yy = np.arange(t.h)[:, None] / S
def below(line): p = np.array(line); return np.asarray(yy >= np.interp(np.arange(t.w) / S, p[:, 0], p[:, 1])[None], np.uint8)
E0 = bed(-190, 31, 14); L1, L2, L3 = bed(-132, 32, 12), bed(-64, 33, 12), bed(6, 34, 9); m = below(E0); stones = [(1020, 1632, 400), (1500, 1662, 450), (1985, 1645, 405)]
off = [(x, y + 10, w * .47, w * .30) for x, y, w in stones]; sand = np.ones((t.h, t.w, 1), np.float32) * (rgb('#A0968A') + noise(t.h, t.w, 90 * S, 3)[..., None] * .02); t.lay(m, sand, 80)
pebbles(t, gf, 1200, Ht, 80, 7, (), True); pebbles(t, g, 1200, Ht, 83, 2, off); say('pebbles')
for line, tint, a_, z in ((L3, '#B4E3D0', .30, 98), (L2, '#74CBBB', .43, 108), (L1, '#43AEA8', .58, 118)): vellum(t, (below(line) == 0) & (m > 0), tint, a_, z, .6)
q = np.array(L3); t.poly(np.concatenate([q + (0, -8), (q + (0, 6))[::-1]]), '#FBF7EA', 102)
reflect(t, Y0 + 10, 1500, 1.25, [(Y0, '#3E8F93'), (1000, '#2F9296'), (1130, '#35A3A0'), (1260, '#4DB5AB'), (1500, '#6CC4B4')], 130, 11, src=src, share=(.05, .46), mask=1 - m); del src; say('water')
for i, (x, d) in enumerate(((275, 575), (403, 575), (549, 575), (668, 573), (794, 574), (901, 573), (964, 592), (1060, 590))): streak(t, HX + (x - 222) * HK, YH + (d - 580) * HK, 23, 120, ['#7A7260', '#66695A', '#857B66'][i % 3], 160, 40 + i)
slivers(t, 1420, 1118, 330, 74, ['#7C5B47', '#8E6B50', '#5F5B4B', '#7C5B47'], 158, 5); slivers(t, 868, 1175, 200, 50, ['#D8D2BC', '#9FA48F', '#C9C9B4', '#5E7A66'], 158, 8, 34)
house(t, HX, YH, HK, 222); boat(t, 1240, 1115, 360, 184); drake(t, 860, 1170, 240, 176); thrower(t, 430, 1530, 455, 140)
for x, y, w in ((850, 1340, 200), (1120, 1284, 150), (1350, 1244, 112), (1560, 1206, 80)): rings(t, x, y, w, 2 if w > 100 else 1)
t.poly([(1716, 1090), (1732, 1082), (1754, 1086), (1762, 1094), (1744, 1102), (1722, 1100)], '#3E4A55', 200)
skipstone(t, *stones[0], .62, .10, ['#4E5F66', '#61747A', '#76898C', '#8D9E9D', '#A6B4AF'], 96, 'vein', 3); skipstone(t, *stones[1], .56, -.06, ['#9C4433', '#B65A42', '#CB7354', '#DB8E6C', '#E8AA88'], 96, 'bands', 8); skipstone(t, *stones[2], .64, .14, ['#5B3A4C', '#73495A', '#8A5B69', '#A0707A', '#B78A8F'], 96, 'spots', 5)
boots(t, 700, 1590, 110, 98)
letters(t, 'Stones', F, 270, 120, 262, '#B4482F', 74, '#FBF3E2', .9, 'ls', 9); letters(t, 'Flick one low and flat, and count the skips.', F, 50, 126, 344, '#17404F', 32, None, .35, 'ls', 7, 750)
larch(t, 2950, -50, .80, -.42, 60); say('letters')
p = light(t); Image.fromarray((p * 255 + .5).astype(np.uint8)).save(out); say(f'done, {t.k} sheets')
