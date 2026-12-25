"""scene.py: Ullswater from Pooley Bridge, an October afternoon, sewn. python3 scene.py phone|desk [ss]"""
import sys, time, hashlib
from things import *; import heights
which = sys.argv[1] if len(sys.argv) > 1 else 'phone'; SS = int(sys.argv[2]) if len(sys.argv) > 2 else 2; T0 = time.time(); D = which == 'desk'
FONT = HERE + '/brygada1918.woff2'
G = dict(W=2880, H=1800, hor=760, shore=1330, bearing=219, fov=66, up=2.1, person=(800, 1385, 440), swan=(1480, 1010, .58), reeds=(2560, 2900, 1430, 860), title=(1010, 300, 290), line=(1018, 402, 58)) if D else dict(W=1170, H=2532, hor=1000, shore=2000, bearing=213, fov=36, up=2.35, person=(330, 2050, 440), swan=(690, 1440, .58), reeds=(985, 1200, 2110, 860), title=(585, 335, 296), line=(585, 440, 56))
W, H, hor = G['W'], G['H'], G['hor']; near = 780 if D else 610; bank = 38
c = Cloth(W, H, SS, ground='#8fa3ab'); whole = lambda y0, y1: Area(np.array([[-70, y0], [W + 70, y0], [W + 70, y1], [-70, y1]], np.float32), k=1); say = lambda s: print(f'{s} {time.time() - T0:.1f}s', flush=True)

# --- sky
SKY = [(0, '#7faac4'), (.3, '#a3c0c8'), (.58, '#cdd3c8'), (.8, '#f4dcb2'), (1, '#fbca92')]
sk = lambda x, y: ramp(SKY, np.clip(y / hor + (noise(np.asarray(x) / 300, np.asarray(y) / 34, 2) - .5) * .11 + (np.asarray(x) / W - .5) * .05, 0, 1)); sky(c, whole(-8, hor + 12), sk)
for q in ([(2090, 318, 680, 178, 5), (740, 448, 360, 78, 11)] if D else [(470, 545, 680, 190, 5), (30, 610, 330, 84, 11)]): cloud(c, *q[:2], q[2], q[3], q[4], sk)

for q in ([(2150, 640, 420, 17, 1), (1500, 655, 300, 12, 2), (2600, 668, 360, 14, 3)] if D else [(560, 836, 300, 14, 1), (770, 792, 330, 17, 2), (1090, 800, 260, 12, 3), (460, 806, 170, 10, 4)]): streak(c, *q[:4], '#fff0d2', q[4])
say('sky')
# --- the fells, out of the real heights
key = HERE + f'/../ref/view_{which}.npz'
import os
if os.path.exists(key): V = dict(np.load(key))
else: V = heights.view(54.6075, -2.8290, G['bearing'], G['fov'], G['up'], W // 2, hor // 2 + 6, hor // 2 + 4); np.savez(key, **V)
def land(x, y, d, z, sx, sf):
    n = noise(x / 26, y / 13, 2); m = noise(x / 90 + 7, y / 40, 2); g = ease(.55, .3, z / 420 + (n - .5) * .5); q = mix(mix('#c98240', '#9a5834', n), mix('#d9b862', '#8c9450', n), np.clip(g + (m - .5) * .9, 0, 1)); q = mix(q, '#8d8a90', ease(.62, .74, n) * ease(300, 520, z)); L = np.clip(.60 - sx * 2.1 + (n - .5) * .3, .12, 1.15); q = q * (.42 + .74 * L)[..., None]; q = mix(q, '#4f5b80', .42 * np.clip(.62 - L, 0, 1)); q = mix(q, '#2f4238', ease(46, 18, z) * ease(3000, 5000, d) * .5); return mix(q, '#bcb9c6', 1 - np.exp(-np.maximum(0, d - 1500) / 8200))
fells(c, V, .5, [(9500, 1e9, 16, 2.4), (6200, 9500, 19, 2.6), (3600, 6200, 22, 2.9), (0, 3600, 30, 3.6)], land); say('fells')
# --- the far shore and the near one with the boathouse
far = lambda x: hor + 3.; farwood(c, near - 120, W + 20, far, lambda x: (58 if D else 50) + 22 * float(noise(x / 90, 3.)), 5, w=2.3)
r = np.random.default_rng(8); hy = lambda x: hor + bank * ease(near + 40, near - 170, x)
farwood(c, -20, near - 90, lambda x: hor + 14, lambda x: 120 + 34 * float(noise(x / 70, 9.)), 12, haze=('#6d6a70', .3), w=2.9)
edge = np.array([[-8, hor + 8]] + [[x, hor + 10 + 5 * math.sin(x / 47)] for x in range(0, near + 30, 40)] + [[near + 26, hor + 14], [near + 10, hor + bank * .7], [near - 60, hor + bank], [-8, hor + bank + 4]], np.float32)
c.fur(Area(edge), .1, 24, 3.6, lambda x, y: mix('#8c8a3e', '#5b6a36', noise(x / 30, y / 6)) * (1.1 - .5 * ease(hor + 12, hor + bank, y))[:, None], sheen=.3)
SPR = ['#12282a', '#1f3f38', '#3c6048', '#7c8e58']; LAR = ['#7a4c1c', '#b5792a', '#e0ab42', '#f8d880']; b0 = hor + 22; BX = 460 if D else 330
trees = [('p', 40, 400), ('s', 128, 330), ('l', 205, 290), ('b', 300, 285), ('s', 372, 255), ('l', 612, 215), ('b', 700, 200), ('o', 110, 235)] if D else [('p', 62, 350), ('s', 138, 292), ('l', 206, 256), ('b', 276, 262), ('l', 352, 214), ('o', 80, 205)]
for i, (k, x, h) in enumerate(trees):
    if k == 'o': oak(c, x, b0 + 8, h, 3, wide=1.1)
    if k == 'b': birch(c, x, b0, h, 4 + i)
    if k == 's': conifer(c, x, b0, h, 5 + i, SPR, wide=.44)
    if k == 'l': conifer(c, x, b0, h, 6 + i, LAR, wide=.42, droop=.12, open_=.2)
    if k == 'p': pine(c, x, b0, h, 7)
if D: oak(c, 1010 - 270, b0 + 6, 180, 9, wide=1.1)
boathouse(c, BX - (0 if D else 58), hor + bank, 150 if D else 138); 
if not D: birch(c, near - 6, b0 + 8, 178, 21)
for i in range(26): x = r.uniform(-10, near - 20); pebble(c, r, x, hor + bank + r.normal(0, 3), r.uniform(6, 13), ROCK[r.integers(len(ROCK))], w=2.4)
# sheep on the fell, walls, the steamer
def wall(p): c.stem(curve(p), 2.6, '#8f8a88', 9, sheen=.1)
say('shore')
def steamer(x, y, k):
    P = lambda a: np.array([(x + u * k, y - v * k) for u, v in a], np.float32); c.satin(P([(-50, 9), (50, 10)]), P([(-44, 0), (46, 0)]), 2.4, '#f3ead8'); c.split(P([(-45, 1), (47, 1)]), 2.2, '#2f5a4c', 14); c.satin(P([(-30, 18), (28, 18)]), P([(-32, 10), (30, 10)]), 2.4, lambda t: '#f6efe0' if int(t * 14) % 2 else '#5d5048'); c.split(P([(-36, 19), (32, 19)]), 2.6, '#b98d56', 16); c.satin(P([(-5, 34), (3, 34)]), P([(-6, 19), (4, 19)]), 2.4, '#c23a2c'); c.split(P([(-6, 34), (4, 34)]), 2.4, '#26262c', 9); c.split(P([(34, 10), (34, 38)]), 1.6, '#6b4d38', 9); c.split(P([(-42, 10), (-42, 30)]), 1.4, '#6b4d38', 9)
steamer(*((1890, hor + 13, 1.5) if D else (925, hor + 12, 1.35)))
# --- water: first its bottom, then the thread over it
sh = lambda x: G['shore'] + 26 * math.sin(x / 390 + .4) + 15 * math.sin(x / 143 + 1) + 5 * math.sin(x / 47) + (x / W - .5) * 60 if D else G['shore'] + 34 * math.sin(x / 190 + .6) + 14 * math.sin(x / 71) + (x / W - .5) * (90 if not D else 40); SH = np.vectorize(sh)
c.flush(); above = cv2.resize(c.img[: (hor + 60) * SS], (W, hor + 60), interpolation=cv2.INTER_AREA); bed0 = G['shore'] - (330 if not D else 240)
Wt = Area(np.vstack([[[-70, hor + bank + 3], [near - 60, hor + bank + 2], [near + 12, hor + bank * .7 + 1], [near + 27, hor + 6]], [[W + 70, hor + 6]], [[x, sh(x)] for x in range(W + 70, -80, -12)]]).astype(np.float32), k=1)
c.ground(Wt, lambda x, y: mix('#4b6a74', '#3f5054', np.clip((y - hor) / (G['shore'] - hor), 0, 1)), 1); c.ground(whole(G['shore'] - 60, H + 9), '#3b454b', 1)
under = [mix(q, '#5f8480', .38) for q in ROCK] + [rgb('#a08a5c'), rgb('#8a7450')]
shingle(c, 0, W, bed0, G['shore'] + 60, lambda y: 13 + 15 * np.clip((y - bed0) / 330, 0, 1), 4, dim=lambda x, y: .80, col=under, w=2.8); say('bed')
deep = lambda x, y: (ramp([(0, '#7f9aa3'), (.35, '#4d7480'), (.7, '#36707f'), (1, '#548c8c')], (y - hor) / (G['shore'] - hor)), .10 + .66 * ease(.18, .86, (y - hor) / (G['shore'] - hor) + (noise(x / 210, y / 16) - .5) * .16))
clear = lambda x, y: np.clip(1 - .84 * ease(bed0 + 10, SH(x) - 20, y + (noise(x / 120, y / 11) - .5) * 130), .13, 1)
water(c, Wt, above, hy, deep, clear, L=120); say('water')
# glints of the low sun, few and long, and the wind's dark breath
for i in range(120 if D else 70):
    t = r.random() ** 1.2; y = hor + 40 + 420 * t; x = r.normal(W * (.70 if D else .86), 40 + 120 * t); l = r.uniform(7, 22) * (.7 + t); c.one(x - l, y, x + l, y + r.normal(0, .8), 3.6, '#ffe9bd', sheen=.8, arch=.1, shadow=.1, alpha=.9)
# --- the edge of the water, the beach
line = np.array([[x, sh(x)] for x in range(-10, W + 12, 14)], np.float32)
def light_(x, y): return .58 + .37 * float(ease(8, 80, y - sh(x)))
P0 = G['person']

r2 = np.random.default_rng(14)
for _ in range(2600 if D else 1500): # small grit between the stones, in shade
    x, y = r2.uniform(-10, W + 10), r2.uniform(G['shore'] - 50, H + 10)
    if y > sh(x) + 5: pebble(c, r2, x, y, r2.uniform(7, 15), lit(ROCK[r2.integers(len(ROCK))], r2.uniform(.42, .7)), w=2.6)
y = G['shore'] - 70
while y < H + 40:
    R0 = 14 + max(0, y - G['shore']) * .060; x = -R0 * r2.random()
    while x < W + R0:
        R = R0 * (.5 + r2.random() ** 2.2 * 1.05); py = y + r2.normal(0, R0 * .22)
        if py - R * .3 > sh(x): pebble(c, r2, x, py, R, lit(mix(ROCK[r2.integers(len(ROCK))], '#efe7d8', .85 if r2.random() < .05 else .06), r2.uniform(.84, 1.06) * light_(x, py)), w=max(2.2, min(3.1, R * .3)), vein=r2.uniform(.1, 3) if r2.random() < .1 else 0)
        x += R * r2.uniform(1.3, 1.75)
    y += R0 * .70
c.couch(line, 6.5, '#fbf6ea', '#c9d6d8', every=6, shadow=.6); c.split(line + [0, -11] + np.stack([line[:, 0] * 0, 5 * np.sin(line[:, 0] / 37)], 1), 2.6, '#dfe9e6', 24, alpha=.8, shadow=.2); say('beach')
# --- who is there
def mirrored(fn, y0, box, s=.55, k=.5):
    """what stands on the water given back below it: fn draws it on a cloth of its own, its threads come back as broken flat stitches"""
    x0, x1, h = box; t = Cloth(W, int(y0) + 4, 1); t.img[:] = -1; fn(t); t.flush(); im = cv2.blur(t.img, (1, 3)); im[t.img.min(2) < -.2] = -1; A = Area(np.array([[x0, y0 + 2], [x1, y0 + 2], [x1, y0 + h * s], [x0, y0 + h * s]], np.float32)); yy = np.arange(y0 + 3, y0 + h * s, 3.7)
    for yv in yy:
        d = (yv - y0) / s; row = im[int(np.clip(y0 - d, 0, im.shape[0] - 1)), x0:x1]; on = row.min(1) > -.2; off = 7 * math.sin(yv / 9) * (d / h) + 2 * math.sin(yv / 3.7); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]):
            q = a
            while q < b:
                l = min(b, q + r.integers(18, 60)); 
                if l - q > 5 and r.random() > d / h * .45: c.one(x0 + q + off, yv, x0 + l + off, yv, 3.8, np.clip(row[q:l].mean(0) * 1.12, 0, 1.1) * .84 + rgb('#7f9aa3') * .16, sheen=.25, arch=.1, shadow=.15, alpha=.85 - .35 * d / h)
                q = l
sx_, sy_, sk_ = G['swan']; mirrored(lambda t: swan(t, sx_, sy_, sk_, True), sy_, (int(sx_ - 190), int(sx_ + 190), 224), .8); swan(c, sx_, sy_, sk_, True)
for i in range(3): t = np.linspace(0, 1, 12); c.split(np.stack([sx_ - 165 + i * 4 + t * (380 + i * 40), sy_ + 3 + i * 9 + 6 * np.sin(t * 5 + i)], 1), 2.6, ['#f3ead8', '#bcd0d2', '#38565f'][i], 22, alpha=.8, shadow=.15)
rings = [(P0[0] + 300, P0[1] - 196, 80), (P0[0] + 412, P0[1] - 300, 60), (P0[0] + 494, P0[1] - 382, 45), (P0[0] + 556, P0[1] - 446, 33), (P0[0] + 600, P0[1] - 496, 24)]
if D: rings = [(P0[0] + 400, P0[1] - 130, 74), (P0[0] + 620, P0[1] - 200, 56), (P0[0] + 800, P0[1] - 252, 42), (P0[0] + 945, P0[1] - 292, 31), (P0[0] + 1060, P0[1] - 322, 22)]
for i, (x, y, R) in enumerate(rings): ring(c, x, y, R, '#f3efe2', 3.4 - i * .25, .24, i)
dog(c, *((560, 1420, 200) if D else (112, 2098, 196))); person(c, *P0); say('people')
ry = lambda x: G['reeds'][2] + 10 * math.sin(x / 30); reeds(c, G['reeds'][0], G['reeds'][1], ry, G['reeds'][3], 22 if D else 15, 3)
for i in range(40): x = r.uniform(G['reeds'][0] - 10, G['reeds'][1]); pebble(c, r, x, ry(x) + r.uniform(-4, 26), r.uniform(12, 20), lit(ROCK[r.integers(len(ROCK))], .85), w=2.8)
Q1, Q2, Q3 = [(-1.02, .10), (-.90, -.18), (-.52, -.44), (.02, -.50), (.46, -.52), (.86, -.30), (1.02, .0), (.84, .28), (.40, .40), (-.20, .46), (-.70, .36)], [(-.98, .04), (-.80, -.34), (-.36, -.62), (.16, -.58), (.66, -.34), (.98, .02), (.86, .30), (.34, .50), (-.24, .54), (-.76, .36)], [(-.94, .20), (-.92, -.14), (-.62, -.48), (-.10, -.66), (.46, -.60), (.84, -.28), (.94, .12), (.70, .44), (.10, .58), (-.56, .50)]
L1, L2, L3 = [(-.62, -.02, -.02, -.22), (.1, -.30, .22, -.34), (.75, -.12, .08, -.12), (.0, .28, -.14, -.28), (.6, .25, -.08, -.1)], [(-.55, -.2, .10, -.5), (.2, -.34, .24, -.05), (.7, .05, .06, .25), (-.35, .3, -.16, -.1), (.3, .28, -.06, .1)], [(-.6, .0, -.04, .5), (-.1, -.42, .20, .1), (.6, -.2, .14, -.3), (.2, .15, .02, .0), (-.25, .42, -.16, .2), (.6, .35, -.1, -.4)]
for a in ([(1130, 1610, 178, 'slate', 1, Q1, -.06, L1), (1590, 1640, 166, 'quartz', 2, Q2, .08, L2), (2030, 1600, 152, 'granite', 3, Q3, -.1, L3)] if D else [(208, 2300, 176, 'slate', 1, Q1, -.12, L1), (590, 2372, 162, 'quartz', 2, Q2, .10, L2), (952, 2296, 146, 'granite', 3, Q3, -.10, L3)]): throwing_stone(c, *a)
say('stones')
# --- the words
tx, ty, ts = G['title']; c.word('Stones', FONT, ts, tx, ty, 4.2, '#12304a', '#27536a', middle=not D, var=[700], shadow=5); tx, ty, ts = G['line']; c.word('Low and flat, with a flick of the thumb.', FONT, ts, tx, ty, 2.3, '#17324a', middle=not D, var=[600], sheen=.35)
cv2.imwrite(HERE + f'/../{which}.png', c.finish(1.13, 1.17)); say(f'{which} {c.count} stitches')
