import os, pickle, math, cv2, numpy as np
from PIL import Image
from paper import *; from things import *

# ---- the mountain above the Pragser Wildsee, from one photograph (1024 x 683, lake line at 490)
LEFT = [(0, 80), (22, 108), (58, 150), (90, 148), (128, 150), (158, 182), (170, 262), (180, 292), (236, 288), (262, 318), (288, 352), (300, 392), (318, 440), (345, 470), (360, 492), (0, 492)]
RIGHT = [(1024, 186), (985, 228), (945, 276), (915, 300), (870, 332), (828, 354), (790, 382), (752, 402), (722, 424), (704, 436), (697, 460), (697, 492), (1024, 492)]
SHADE = [[(694, 68), (735, 92), (800, 96), (770, 150), (800, 215), (862, 330), (800, 372), (745, 330), (742, 250), (715, 165)], [(864, 88), (872, 118), (905, 135), (940, 150), (960, 215), (915, 200), (870, 165), (838, 140)],
         [(466, 148), (492, 172), (440, 255), (400, 330), (372, 390), (366, 330), (400, 262), (440, 205)], [(520, 215), (560, 230), (600, 215), (560, 330), (505, 420), (470, 410), (500, 330)], [(128, 150), (158, 182), (170, 262), (180, 292), (236, 288), (262, 318), (288, 352), (310, 440), (250, 420), (190, 372), (140, 300), (118, 220)], [(620, 260), (668, 285), (690, 400), (640, 430), (610, 360)]]
def mountain(t, x0, y0, k, z, open_left=False):
    """Photo pixel (x,y) goes to x0 + x k, y0 + (y - 490) k. Lays massif, cliff, forests, each a stack by light. open_left: the photograph's left edge is seen, so the cliff gets a flank of its own."""
    a = photo('seekofel')[:493]; s = t.s; a = cv2.resize(a, None, fx=k * s, fy=k * s, interpolation=cv2.INTER_CUBIC); h, w = a.shape[:2]; r, g, b = ch(cv2.GaussianBlur(a, (0, 0), 1.6 * s)); G = (r + g + b) / 3
    P = lambda q: cv2.fillPoly(np.zeros((h, w), np.uint8), [(np.array(q) * k * s).astype(np.int32)], 1) > 0
    ridge = [(0, 300), (178, 278), (190, 255), (215, 250), (250, 222), (300, 200), (372, 180), (395, 158), (440, 148), (466, 146), (480, 160), (492, 172), (520, 140), (556, 108), (580, 92), (640, 76), (690, 68), (724, 84), (735, 92), (772, 98), (800, 92), (860, 88), (872, 118), (905, 135), (940, 150), (1000, 138), (1024, 134), (1024, 493), (0, 493)]
    L_ = [(8, 492), (4, 400), (22, 330), (20, 270), (38, 215), (46, 172)] + LEFT[2:-1] if open_left else LEFT; ridge = [(60, 493)] + ridge[1:-1] if open_left else ridge
    mass = P(ridge); left, right = P(L_), P(RIGHT); X, Y = x0 * s, (y0 - 490 * k) * s
    A = a.astype(np.float32); D = np.zeros((h, w), np.float32)                 # the photograph was made under cloud: morning sun from the left puts the right flanks into shade
    for q in SHADE: D = np.maximum(D, wide(P(q).astype(np.float32), 4 * k * s))
    a = np.clip(A - D[..., None] * 70 + 10, 0, 255).astype(np.uint8)
    def stack(m, img, pal, z, soft, crumb, rise, even, detail, hole=None):
        for q, c, u in by_light(img, m, pal, s, soft, crumb, rise, even, detail, False, 1.6, hole)[0]: t.lay(q, c, z + u, X, Y)
    green = (g - r > 5) & (G < 118)
    stack(mass, a, ['#8C87A6', '#AE96A9', '#CFA9A4', '#E9BFA8', '#F6D6BE'], z, 5.0, 1500, 7, .5, 0, 3200)
    J = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 1.6 * s), cv2.COLOR_RGB2GRAY).astype(np.float32); J = J - wide(J, 9 * s)      # ledges and gullies: thin dark cuts
    M = mass & ~left & ~right & ~green & (np.arange(h)[:, None] > 75 * k * s); t.lay(knife(M & (J < np.percentile(J[M], 7)), 1.5 * s, 190 * s * s, 1.0 * s), '#A98C9C', z + 25, X, Y)
    f = mass & green & ~left & ~right; q = knife(f, 1.8 * s, 160 * s * s, s); t.lay(q, '#6F9088', z + 27, X, Y); stack(q, a, ['#56807A', '#74988A', '#98B39B'], z + 27, 2.2, 200, 2.5, .6, 20)
    stack(left, a, ['#6F7890', '#9A93A5', '#C9AFAE', '#EBD0BC', '#FBEAD4'], z + 44, 2.6, 240, 5, .6, 30, 1500)
    q = knife(left & green, 1.5 * s, 70 * s * s, s); stack(q, a, ['#2C5753', '#43735F', '#6C946D', '#A3B682'], z + 66, 1.7, 90, 2.5, .6, 24)
    stack(right & (G < 175), a, ['#23504C', '#336A59', '#528661', '#7FA56B', '#B4C680'], z + 60, 1.7, 80, 3.2, .65, 40)

def wave(x0, x1, y, amp, long, seed, step=9):
    """A calm knife line across the picture: points from x0 to x1 about y."""
    r = np.random.default_rng(seed); n = int((x1 - x0) / long) + 4; v = r.normal(size=n) * amp; X = np.arange(x0, x1 + step, step); u = (X - x0) / long + 1; i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f)
    return np.stack([X, y + v[i] * (1 - f) + v[np.minimum(i + 1, n - 1)] * f], 1)
def sky(t, edges, cols, seed=3, amp=20, step=13):
    """Sheets of sky from the zenith down, each ending in a long calm line (about the heights `edges`) and lying lower than the last; cols has one more than edges."""
    W, H = t.w / t.s, t.h / t.s; n = len(cols); t.poly([(0, 0), (W, 0), (W, H), (0, H)], cols[-1], 0)
    for i in range(n - 2, -1, -1): t.poly(np.concatenate([[(-20, -20), (W + 20, -20)], wave(-20, W + 20, edges[i], amp, 380, seed + i)[::-1]]), cols[i], (n - 1 - i) * step)
def hillside(t, x, y, w, h, z, flip=False, pal=('#2A5852', '#3D7461', '#5C8F68', '#8AAE74', '#BBCB88')):
    """The wooded slope of the photograph alone, brought to w x h with its foot at y, x: left edge; falls to the left, flipped to the right."""
    a = photo('seekofel')[186:492, 697:1024]; m = cv2.fillPoly(np.zeros(a.shape[:2], np.uint8), [np.array([(u - 697, v - 186) for u, v in RIGHT])], 1); d = (int(w * t.s), int(h * t.s)); a, m = cv2.resize(a, d, interpolation=cv2.INTER_CUBIC), cv2.resize(m, d); s = t.s
    for q, c, u in by_light(a, (m > 0) & (a.mean(2) < 178), list(pal), s, 1.9, 100, 3.2, .65, 40, flip, 1.5)[0]: t.lay(q, c, z + u, x * s, (y - h) * s)

def letters(t, text, font, size, x, y, colour, z, back=None, facet=.8, anchor='ls', out=7, wght=900):
    """Words cut out of paper: knife outlines of a font; back: colour of a wider sheet underneath."""
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype(font, int(size * t.s)); hasattr(f, 'set_variation_by_axes') and 'Piazz' in font and f.set_variation_by_axes([wght, 30]); m = Image.new('L', (t.w, t.h)); d = ImageDraw.Draw(m); X = x * t.s
    for wd in text.split(' '): d.text((X, y * t.s), wd, font=f, fill=255, anchor=anchor); X += f.getlength(wd) + .27 * size * t.s
    m = np.asarray(m) > 127
    m = knife(m, .5 * t.s, 4 * t.s ** 2, facet * t.s)
    if back: b = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * out * t.s) | 1,) * 2)); t.lay(knife(b, 3 * t.s, 2600 * t.s ** 2, 1.4 * t.s), back, z - 7)
    t.lay(m, colour, z)

def house(t, x0, yw, k, z):
    """The boathouse on its piles, after the photograph: photo pixel (x,y) goes to x0 + (x-222) k, yw + (y-585) k."""
    a = photo('house').astype(np.float32) / 255; r = np.random.default_rng(4); X = lambda x: x0 + (x - 222) * k; Y = lambda y: yw + (y - 585) * k; B = lambda l, u, q, d, c, z_: t.poly([(X(l), Y(u)), (X(q), Y(u + r.uniform(-1, 1))), (X(q), Y(d)), (X(l), Y(d + r.uniform(-1, 1)))], c, z_)
    for x, d in ((313, 548), (343, 527), (422, 548), (436, 527), (527, 545), (636, 552), (745, 545), (775, 525), (843, 523), (998, 570)): B(x - 6, 480, x + 6, d + 16, '#54433C', z - 26)       # back piles
    B(262, 478, 1100, 497, '#4A332A', z - 12)
    for x, d in ((275, 575), (403, 575), (549, 575), (668, 573), (794, 574), (827, 546), (901, 573), (964, 592), (1060, 590)):
        B(x - 8, 482, x + 8, d + 10, '#8A6E58', z); B(x - 7, 482, x - 1, d + 10, '#B0927A', z + 2)
    B(242, 340, 836, 480, '#4B2A20', z + 6); ys = np.linspace(345, 479, 12)
    for i in range(11):                                                        # boards, each with the brown it has there
        x = 246 + r.uniform(0, 40); l = 246
        while l < 834:
            q = min(834, l + r.uniform(70, 230)); q = 834 if 834 - q < 40 else q; m = a[int(ys[i]):int(ys[i+1]), int(l):int(q)].reshape(-1, 3).mean(0); g = float(m.mean()); c = rgb('#6E3420') + (rgb('#D98A54') - rgb('#6E3420')) * np.clip((g - .12) / .30, 0, 1)
            B(l + .8, ys[i] + 1.1, q - .8, ys[i+1] - .8, c, z + 9 + r.uniform(0, 1.5)); l = q
    for l, q, c in ((268, 293, '#2A2422'), (332, 356, '#241F1E'), (411, 435, '#8FB0A8'), (461, 485, '#A9C4B8'), (512, 536, '#8FB0A8'), (590, 614, '#E9E3CC'), (653, 678, '#241F1E'), (750, 774, '#8FB0A8')):
        B(l - 3, 352, q + 3, 393, '#EADBC0', z + 13); B(l, 356, q, 389, c, z + 8)
        if c != '#241F1E': B(l, 371, q, 374, '#EADBC0', z + 13); B((l + q) / 2 - 1.3, 356, (l + q) / 2 + 1.3, 389, '#EADBC0', z + 13)
    B(240, 338, 248, 482, '#C08A5C', z + 14); B(828, 338, 836, 482, '#A06A44', z + 14); B(236, 474, 842, 484, '#8C6246', z + 15)
    B(312, 262, 325, 316, '#A5482F', z + 12); B(308, 254, 329, 264, '#6B3A2C', z + 16)
    for i, (l, q, u, d) in enumerate(((222, 857, 325, 341), (232, 846, 319, 333), (243, 828, 313, 326), (254, 800, 307, 319))):
        n = int((q - l) / 14); p = [(X(l + 10), Y(u)), (X(q - 10), Y(u))] + [(X(l + (q - l) * j / n), Y(d + r.uniform(-1.6, 1.2) + (2.2 if (j // 1) % 2 else 0))) for j in range(n, -1, -1)]; t.poly(p, ('#5B4A47', '#6F5C57', '#85706A', '#9E8880')[i], z + 20 + i * 2.6)
    B(222, 336, 858, 345, '#C98A56', z + 24)
    B(834, 457, 1100, 470, '#B79A80', z + 4); B(834, 468, 1100, 482, '#6B5244', z + 1)                    # the pier
    for x in (846, 880, 937, 1008, 1080): B(x - 4, 404, x + 4, 462, '#A58A74', z + 5)
    B(836, 404, 1100, 412, '#D3B898', z + 8); B(836, 428, 1100, 435, '#BFA287', z + 6)

def boat(t, x, y, w, z, hull='#A24A30', flip=False):
    """A rowing boat of the lake, side view, w wide, waterline at y."""
    f = lambda q: [(x + (1 - u if flip else u) * w, y + v * w) for u, v in q]
    t.poly(f([(.0, -.155), (.06, -.10), (.3, -.075), (.7, -.075), (.94, -.10), (1, -.14), (.985, -.05), (.95, .012), (.06, .012), (.03, -.05)]), hull, z)
    t.poly(f([(.0, -.155), (.06, -.10), (.3, -.075), (.7, -.075), (.94, -.10), (1, -.14), (.93, -.115), (.7, -.10), (.3, -.10), (.08, -.125)]), '#5A2C22', z - 3)
    for a, b, c in ((-.075, -.052, '#D88B57'), (-.045, -.028, '#B95F3D')): t.poly(f([(.0 + (a + .075) * .5, a - .08), (.06, a - .025), (.3, a), (.7, a), (.94, a - .025), (.998, a - .065), (.99, b - .06), (.94, b - .02), (.7, b), (.3, b), (.06, b - .02), (.012, b - .07)]), c, z + 3)
    for u in (.24, .46, .68): t.poly(f([(u, -.098), (u + .06, -.098), (u + .055, -.078), (u + .005, -.078)]), '#E5B481', z + 1)
    t.poly(f([(.30, -.112), (.84, -.128), (.845, -.118), (.30, -.10)]), '#EBCB9C', z + 7); t.poly(f([(.80, -.138), (.92, -.142), (.93, -.128), (.81, -.116)]), '#EBCB9C', z + 7)

def thrower(t, x, y, high, z):
    """Somebody throwing a stone side-arm towards the right, traced from a photograph (crop 720 x 900), feet at x, y."""
    k = high / 815; f = lambda q: [(x + (u - 270) * k, y + (v - 808) * k) for u, v in q]; P = lambda q, c, u: t.poly(f(q), c, z + u); sk, sd = '#D9A079', '#B87A58'
    P([(262, 622), (330, 640), (300, 690), (205, 742), (186, 752), (214, 798), (176, 806), (150, 772), (118, 742), (128, 712), (180, 696), (240, 668)], sd, 3)               # back leg
    P([(385, 520), (418, 520), (418, 575), (396, 650), (380, 700), (372, 760), (384, 786), (440, 800), (430, 814), (320, 812), (314, 798), (328, 770), (322, 700), (330, 630)], sk, 4)
    P([(222, 402), (402, 412), (404, 510), (420, 530), (404, 566), (384, 610), (362, 646), (300, 634), (276, 622), (284, 560), (280, 520), (232, 470), (212, 430)], '#2F5A6B', 7)
    P([(222, 402), (300, 408), (330, 520), (330, 636), (300, 634), (276, 622), (284, 560), (280, 520), (232, 470), (212, 430)], '#3F7284', 10)
    P([(232, 122), (228, 100), (238, 86), (258, 80), (278, 86), (288, 104), (284, 130), (262, 150), (240, 142)], sd, 6)                                                       # far hand
    P([(352, 40), (460, 40), (462, 74), (446, 116), (400, 112), (366, 100), (354, 78)], sd, 10); P([(352, 44), (410, 48), (412, 86), (382, 104), (360, 88)], '#5B3726', 13)
    P([(350, 48), (352, 14), (372, -4), (420, -6), (452, 6), (464, 34), (486, 56), (462, 60), (440, 50)], '#F2E6CE', 17); P([(350, 48), (440, 50), (462, 60), (458, 50), (352, 38)], '#C44E33', 19)
    P([(262, 122), (322, 104), (366, 96), (400, 110), (452, 122), (478, 146), (476, 182), (454, 236), (428, 290), (412, 350), (404, 418), (318, 420), (214, 408), (216, 372), (240, 300), (248, 226), (190, 232), (188, 214), (212, 160)], '#DDA035', 14)
    P([(262, 122), (322, 104), (350, 112), (330, 230), (318, 330), (312, 418), (214, 408), (216, 372), (240, 300), (248, 226), (190, 232), (188, 214), (212, 160)], '#EDBA52', 17)
    P([(190, 180), (244, 210), (236, 232), (196, 240), (150, 270), (112, 304), (86, 338), (74, 366), (60, 374), (40, 398), (22, 394), (24, 350), (44, 322), (78, 296), (110, 240), (150, 206)], sk, 19)
    P([(8, 402), (18, 388), (48, 386), (62, 396), (50, 410), (20, 412)], '#4A5661', 23)
    P([(196, 158), (262, 122), (258, 200), (242, 234), (186, 234), (180, 200)], '#F6CE74', 21)

def reflect(t, y0, y1, squeeze, water, z, n=11, seed=9, share=(.10, .74), src=None, mask=None, through=((.76, .86, .86), (.74, .98, 1.05))):
    """Water as paper: what stands above y0 is turned over and pulled apart by small waves; lying slits in it open on the water's own paper
    (water: list of (y, colour)), few far off (share[0] of the surface), more with every hand towards us (share[1]); all of it is cut again out of n papers, dark on light."""
    s = t.s; a, b = int(y0 * s), int(y1 * s); C = t.C if src is None else src; w = t.w; h = b - a; yy = np.arange(h, dtype=np.float32)[:, None]; d = yy / h
    n1, n2 = noise(h, w, 7 * s, seed, 22), noise(h, w, 17 * s, seed + 1, 16); dx = (n1 * 12 + n2 * 14) * s * (.25 + 1.3 * d); dy = (n1 * 9 + n2 * 13) * s * (.12 + 1.2 * d)
    mx = np.arange(w, dtype=np.float32)[None] + dx; my = a - 1 - np.clip(yy * squeeze + dy, 0, a - 2); im = cv2.remap(cv2.GaussianBlur(C, (0, 0), 1.5 * s), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    W = np.stack([np.interp(yy[:, 0] / s + y0, [p[0] for p in water], [rgb(p[1])[c] for p in water]) for c in range(3)], 1)[:, None].astype(np.float32); lum = im.mean(2, keepdims=True)
    lo, hi = np.array(through, np.float32); im = im * (lo + (hi - lo) * np.clip(lum * 1.45 - .12, 0, 1)); u = np.clip(lum * 1.7 - .55, 0, 1); im = im * (.76 + .06 * u) + (W * (1 - u) + rgb('#DDF0EA') * u) * (.24 - .06 * u)
    g1, g2 = noise(h, w, 10 * s, seed + 5, 13), noise(h, w, 24 * s, seed + 6, 10); rip = g1 * (1 - .75 * d) + g2 * (.15 + .85 * d); rip = rip / rip.std()          # waves lie closer together far off
    q = np.linspace(0, 1, 60); lev = np.quantile(rip[::7, ::7], q); cut = np.interp(share[0] + (share[1] - share[0]) * np.clip(d * 1.05, 0, 1) ** 1.25, q, lev); im = np.where((rip < cut)[..., None], W, im).astype(np.float32); im = cv2.GaussianBlur(im, (0, 0), sigmaX=5 * s, sigmaY=1.0 * s)
    L = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); p = L[::7, ::7].reshape(-1, 3); _, lab, cen = cv2.kmeans(p, n, None, (3, 30, .2), 2, cv2.KMEANS_PP_CENTERS)
    D = np.stack([((L - c) ** 2).sum(2) for c in cen]).argmin(0); order = np.argsort(-cen[:, 0]); mask = np.ones((h, w), np.uint8) if mask is None else mask[a:b]; t.lay(mask, W * np.ones((1, w, 1), np.float32), z - 3, 0, a)
    pal = cv2.cvtColor(cen[None].astype(np.float32), cv2.COLOR_LAB2RGB)[0]; rank = np.empty(n, int); rank[order] = np.arange(n); K = rank[D]
    for i in range(n): m = knife(K >= i, 1.3 * s, 230 * s * s, .8 * s, 6 * s); t.lay(m & mask, pal[order[i]], z + i * 2.4, 0, a)

class Ground:
    """Perspective of the flat shore: horizon yh, near scale. Ground point (X, Z) -> picture."""
    def __init__(g, yh, near_y, scale, squash, cx): g.yh, g.cx = yh, cx; g.h = (near_y - yh) / scale; g.f = (near_y - yh) / squash
    def at(g, P): P = np.asarray(P, np.float32); k = g.f / P[..., 1]; return np.stack([g.cx + P[..., 0] * k, g.yh + g.h * k], -1)
    def back(g, x, y): k = (y - g.yh) / g.h; return (x - g.cx) / k, g.f / k
PEB = ['#8D9698', '#A7A9A6', '#BDB8AE', '#CFC6B8', '#DDD3C3', '#E9E0D1', '#F3ECDF']; WARM = ['#B98C78', '#CDA48E', '#D9BBA4', '#E3CDB5']
def pebbles(t, g, y0, y1, z, seed=2, keep_off=(), fine=False):
    """Shingle: the real stones of one photograph, each with its own outline and light, laid out on the ground in the order in which they lay."""
    if not os.path.exists(f'{R}/work/pebbles.pkl'): return
    C = pickle.load(open(f'{R}/work/pebbles.pkl', 'rb')); a = photo('pebbles').astype(np.float32); r = np.random.default_rng(seed); info = []
    lum = [a[int(np.clip(c[:, 1].mean(), 0, 1023)), int(np.clip(c[:, 0].mean(), 0, 1023))] for c in C]; rk = np.argsort(np.argsort([l.mean() for l in lum])) / len(C); W = t.w / t.s
    zf, zn = g.back(0, y0)[1], g.back(0, y1 + 40)[1]; xl, xr = g.back(-60, y0)[0], g.back(W + 60, y0)[0]; todo = []
    for j in range(int(zn // 1024) - 1, int(zf // 1024) + 1):
        for i in range(int(xl // 1024) - 1, int(xr // 1024) + 1):
            fx, fz = (i % 2), (j % 2)
            for c, l, k in zip(C, lum, rk):
                p = c.copy(); p[:, 0] = 1024 - p[:, 0] if fx else p[:, 0]; p[:, 1] = p[:, 1] if fz else 1024 - p[:, 1]; p = p + (i * 1024 + 350, j * 1024 + 410 * (i % 3))
                if p[:, 1].min() < zn * .9: continue
                q = g.at(p); m = q.mean(0)
                if y0 < m[1] < y1 + 60 and -60 < m[0] < W + 60: todo.append((m[1], q, l, k))
    todo.sort(key=lambda v: v[0])
    for y, q, l, k in todo:
        m = q.mean(0); w = np.ptp(q[:, 0]); hh = np.ptp(q[:, 1])
        if w < 7 or w > 200 or any(math.hypot((m[0] - x) / rx, (m[1] - v) / ry) < 1 for x, v, rx, ry in keep_off): continue
        wm = l[0] - l[2]; pal = WARM if wm > 32 and k < .8 else PEB; c = rgb(pal[int(np.clip(k * len(pal) + r.uniform(-.8, .8), 0, len(pal) - 1))])
        q = cv2.approxPolyDP((q * 8).astype(np.int32), int(max(3, w * .10)), True)[:, 0] / 8.; up = min(9, 1.5 + w * .07)
        if len(q) < 4: continue
        if fine: t.poly(q, c * .80, z + 1 + up * .4); continue
        t.poly(q, c * .84, z + up * .7); o = (-w * .05, -hh * .10)
        if w > 14: t.poly((q - m) * (.84, .78) + m + o, c, z + up * 1.3)
        if w > 60 and r.random() < .3:                                    # a seam of calcite in some
            v = np.linspace(-.40, .40, 6); u = r.uniform(-.2, .15) + v * r.uniform(-.3, .3) + r.normal(size=6) * .02; e = np.stack([m[0] + v * w * .8, m[1] + u * hh * .8], 1) + o; b = r.uniform(.2, 1, (6, 1)) * (0, hh * .035); t.poly(np.concatenate([e - b, (e + b)[::-1]]), '#F6F0E4', z + up * 1.7)
def slivers(t, x, y, w, h, cols, z, seed=1, lean=0, thick=1.0):
    """What a small thing gives back to the water: lying slips of paper under it, getting smaller. x: middle, y: waterline."""
    r = np.random.default_rng(seed); v = y + 3; i = 0
    while v < y + h:
        u = (v - y) / h; b = r.uniform(5, 9) * (1 + .4 * u) * thick; ww = w * (1 - .62 * u) * r.uniform(.78, 1.05); c = x + lean * u + r.normal() * w * .05; e = np.linspace(-1, 1, 11); up = np.sqrt(1 - np.abs(e) ** 2.6) * b / 2; j = r.normal(size=11) * .5
        t.poly(np.concatenate([np.stack([c + e * ww / 2, v + b / 2 - up + j], 1), np.stack([c + e * ww / 2, v + b / 2 + up + j], 1)[::-1]]), cols[i % len(cols)], z + r.uniform(0, 1.5)); v += b * r.uniform(1.15, 1.5 + u); i += 1
def streak(t, x, y, w, h, col, z, seed=1):
    """A post given back by the water: one wavering slip that thins out, and two drops of it below."""
    r = np.random.default_rng(seed); v = np.linspace(0, 1, 26); off = np.sin(v * 17 + r.uniform(0, 6)) * w * .34 * (.3 + v) + np.sin(v * 41 + r.uniform(0, 6)) * w * .13; b = w * .5 * (1 - .55 * v); c = x + off
    t.poly(np.concatenate([np.stack([c - b, y + v * h * .72], 1), np.stack([c + b, y + v * h * .72], 1)[::-1]]), col, z); e = np.linspace(0, 6.28, 12)
    for q, k in ((.83, .52), (.96, .32)): t.poly(np.stack([x + r.normal() * w * .3 + np.cos(e) * w * k, y + q * h + np.sin(e) * w * .13], 1), col, z)
def boots(t, x, y, w, z):
    """A pair of shoes left on the shore by somebody who went barefoot; x, y: middle of the soles."""
    k = w / 100
    for dx, dy, c, l, u in ((26, -9, '#6A4632', '#83583E', 0), (0, 0, '#7D5239', '#9A6A4A', 9)):
        P = lambda q, col, up: t.poly([(x + (a - 50 + dx) * k, y + (b + dy) * k) for a, b in q], col, z + u + up)
        P([(2, -8), (96, -8), (98, 0), (94, 3), (4, 3), (1, -2)], '#EADBC0', 0); P([(6, -58), (38, -62), (44, -40), (62, -30), (86, -25), (96, -14), (96, -7), (3, -7), (4, -30)], c, 4); P([(6, -58), (38, -62), (41, -50), (7, -46)], '#D9C6A4', 7); P([(44, -40), (62, -30), (86, -25), (95, -14), (70, -14), (52, -22), (40, -30)], l, 7)
        for i in range(3): P([(42 + i * 8, -40 + i * 5), (52 + i * 8, -34 + i * 4), (51 + i * 8, -31 + i * 4), (41 + i * 8, -36 + i * 5)], '#C9472F', 10)
def haze(t, y, y1, z, a=.6, seed=1, tint='#EFE6DC', amp=16, long=210):
    """Morning mist behind the wood: one see-through sheet from a calm upper edge at y down to y1."""
    W = t.w / t.s; e = wave(-20, W + 20, y, amp, long, seed); m = cv2.fillPoly(np.zeros((t.h, t.w), np.uint8), [np.round(np.concatenate([e, [(W + 20, y1), (-20, y1)]]) * t.s).astype(np.int32)], 1); vellum(t, m, tint, a, z, 1.5)
def vellum(t, mask, tint, a, z, blur=1.0):
    """A see-through sheet: what lies below shows through its tint, its upper side is flat."""
    B = cv2.GaussianBlur(t.C, (0, 0), blur * t.s) if blur else t.C; t.lay(mask, B * (1 - a) + rgb(tint) * a, z)
def skipstone(t, x, y, w, sq, turn, pal, z, kind, seed):
    """A throwing stone as a hill of contour sheets, light towards the lamp; kind: 'vein', 'bands', 'spots'."""
    r = np.random.default_rng(seed); n = 34; th = np.linspace(0, 2 * np.pi, n, endpoint=False); e = 2.35; ph = r.uniform(0, 6.3, 4)
    rad = (np.abs(np.cos(th)) ** e + np.abs(np.sin(th)) ** e) ** (-1 / e) * (1 + .05 * np.sin(2 * th + ph[0]) + .035 * np.sin(3 * th + ph[1]) + .012 * r.normal(size=n)); base = np.stack([rad * np.cos(th), rad * np.sin(th) * sq], 1) * w / 2; c, s_ = math.cos(turn), math.sin(turn); M = np.array([[c, s_], [-s_, c]]); N = len(pal)
    ring = lambda f: (base * f @ M) + (x - (1 - f) * w * .12, y - (1 - f) * w * .13 * 1.2); top = None
    for i, col in enumerate(pal):
        f = 1 - (i / N) ** 1.35 * .62; q = ring(f) + r.normal(size=(n, 2)) * w * .004 * (i > 0); zz = z + i * 5.0; t.poly(q, col, zz)
        m = np.zeros((t.h, t.w), np.uint8)
    # marks of the rock follow the hill: laid as sheets on top of whatever is there
    m = cv2.fillPoly(np.zeros((t.h, t.w), np.uint8), [np.round(ring(.965) * t.s).astype(np.int32)], 1); D = np.zeros_like(m); L = lambda u, v: tuple(np.array([u * w / 2, v * w / 2 * sq]) @ M + (x, y))
    def strip(p, wd, col, up=2.2):
        P = np.array([L(u, v) for u, v in p]); d = np.gradient(P, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-6); j = r.uniform(.6, 1.25, (len(P), 1)) * wd * w / 2; q = np.concatenate([P + nn * j, (P - nn * j)[::-1]]); k = cv2.fillPoly(np.zeros_like(m), [np.round(q * t.s).astype(np.int32)], 1) & m; t.lay(k, col, up, add=True)
    if kind == 'vein': V = lambda A, w0, c, n=22: strip([(np.interp(q, np.linspace(0, 1, len(A)), [e[0] for e in A]) + .012 * r.normal(), np.interp(q, np.linspace(0, 1, len(A)), [e[1] for e in A]) + .05 * math.sin(q * 5 + w0 * 90) + .014 * r.normal()) for q in np.linspace(0, 1, n)], w0, c); V([(-1.1, .42), (-.55, .22), (0, -.02), (.5, -.10), (1.1, -.40)], .052, '#FBF6EA'); V([(-1.1, .56), (-.5, .37), (.0, .12), (.3, .02)], .014, '#E9E6DC'); V([(-.1, .06), (.06, .42), (.34, 1.1)], .017, '#F4EFE2'); V([(.30, -1.1), (.42, -.5), (.58, -.12)], .012, '#E9E6DC')
    if kind == 'bands':
        for v, wd, col in ((-.62, .05, '#F0B793'), (-.30, .085, '#8E3327'), (.02, .04, '#F3C6A4'), (.30, .10, '#97392A'), (.62, .045, '#F0B793')): strip([(u, v + .10 * math.sin(u * 2.2 + 1) + r.uniform(-.02, .02)) for u in np.linspace(-1.1, 1.1, 9)], wd, col, 1.8)
    if kind == 'spots':
        for _ in range(46):
            u, v = r.uniform(-.92, .92, 2)
            if u * u + v * v > .8: continue
            sz = r.uniform(.018, .062) * w / 2; k = r.integers(4, 7); q = np.array([(math.cos(b) * sz * r.uniform(.7, 1.3), math.sin(b) * sz * .7 * r.uniform(.7, 1.3)) for b in np.linspace(0, 6.28, k, endpoint=False)]) + L(u, v); kk = cv2.fillPoly(np.zeros_like(m), [np.round(q * t.s).astype(np.int32)], 1) & m; t.lay(kk, ['#F7E9DC', '#E9C9B8', '#4B3440'][r.integers(0, 3)], 1.6, add=True)
def drake(t, x, y, w, z):
    """A mallard swimming to the right, traced from a photograph (crop 1560 x 720); x, y: middle of its waterline."""
    k = w / 1500; P = lambda q, c, u: t.poly([(x + (a - 720) * k, y + (b - 580) * k) for a, b in q], c, z + u)
    P([(-10, 430), (60, 420), (255, 466), (252, 512), (100, 492)], '#FBF6EA', 2); P([(60, 440), (74, 372), (110, 362), (190, 366), (340, 460), (250, 548), (160, 538), (100, 497), (255, 505), (250, 470)], '#27302F', 5)
    P([(72, 440), (60, 402), (72, 368), (104, 362), (124, 384), (106, 382), (86, 386), (82, 410), (96, 436)], '#27302F', 8); P([(124, 440), (116, 402), (130, 370), (160, 362), (184, 384), (160, 380), (142, 392), (140, 412), (156, 436)], '#3A4745', 9)
    P([(210, 545), (330, 455), (530, 430), (900, 390), (1040, 360), (1160, 430), (1180, 592), (1000, 602), (700, 588), (420, 574)], '#EFE4CF', 7); P([(300, 560), (420, 520), (700, 535), (1000, 550), (1176, 545), (1180, 592), (1000, 602), (700, 588), (420, 574)], '#D6C6AC', 9)
    P([(65, 335), (130, 324), (230, 330), (300, 295), (500, 255), (620, 248), (800, 262), (900, 283), (1010, 345), (980, 372), (700, 340), (230, 350)], '#5A5148', 10)
    P([(170, 345), (430, 330), (720, 298), (850, 305), (960, 350), (1010, 400), (900, 432), (800, 472), (640, 450), (530, 455), (480, 497), (400, 492), (330, 455), (240, 392)], '#CDBBA2', 13); P([(330, 455), (420, 440), (560, 425), (700, 410), (890, 420), (800, 472), (640, 450), (530, 455), (480, 497), (400, 492)], '#A5815F', 16); P([(175, 347), (430, 331), (720, 299), (850, 306), (955, 348), (800, 335), (500, 350), (300, 362)], '#F3EADB', 16)
    P([(1010, 350), (1130, 372), (1235, 322), (1292, 380), (1346, 500), (1346, 552), (1290, 577), (1180, 592), (1152, 440)], '#7A4632', 15); P([(1040, 372), (1130, 380), (1225, 335), (1262, 372), (1240, 470), (1200, 560), (1172, 440)], '#96593D', 18)
    P([(1000, 356), (1130, 382), (1242, 330), (1232, 306), (1120, 345), (1006, 330)], '#FBF6EA', 20)
    P([(980, 300), (972, 200), (1000, 110), (1070, 55), (1160, 34), (1240, 48), (1302, 100), (1333, 175), (1325, 235), (1285, 268), (1240, 300), (1225, 325), (1130, 362), (1040, 350), (1000, 335)], '#1C4A40', 23); P([(986, 235), (1010, 135), (1080, 78), (1150, 62), (1190, 90), (1140, 150), (1108, 220), (1090, 290), (1060, 330), (1004, 312)], '#2E8060', 26); P([(1002, 220), (1030, 140), (1090, 100), (1100, 130), (1064, 200), (1050, 270), (1016, 282)], '#5BB184', 29)
    P([(1330, 168), (1372, 203), (1504, 288), (1500, 310), (1420, 304), (1288, 266), (1284, 238), (1325, 215)], '#EDB13A', 25); P([(1330, 170), (1372, 205), (1500, 290), (1400, 268), (1318, 236)], '#F8CE66', 28)
    P([(1228, 132), (1240, 122), (1256, 126), (1262, 140), (1248, 152), (1232, 148)], '#F6EFE0', 27); P([(1235, 134), (1246, 128), (1255, 138), (1244, 147)], '#1B1F20', 29)
TWIGS = [[(345, 0), (400, 80), (470, 170), (520, 250), (550, 330), (610, 385), (660, 440), (720, 500), (790, 550), (860, 560)], [(455, 200), (430, 330), (420, 400), (412, 460)], [(380, 80), (330, 170), (318, 240), (335, 330), (340, 380)], [(500, 240), (556, 330), (570, 430)], [(540, 300), (620, 310), (700, 330)], [(600, 370), (690, 385), (740, 405)], [(170, -60), (160, 120), (158, 240), (165, 320), (200, 420), (250, 520)], [(165, 320), (130, 370), (105, 450), (90, 550)], [(400, 80), (470, 80), (540, 100), (590, 105)], [(200, -40), (300, 60), (400, 80)], [(60, -60), (70, 60), (100, 180), (120, 260)], [(20, 60), (10, 240), (30, 400), (60, 480)]]
def larch(t, x, y, k, turn, z, flip=True, seed=6, twigs=TWIGS):
    """Hanging larch twigs traced from a photograph, each short shoot a tuft of cut needles, with the red flowers of spring. x, y: where photo point (0,0) comes; k: scale."""
    r = np.random.default_rng(seed); c, s = math.cos(turn), math.sin(turn); f = lambda q: [(x + ((-1 if flip else 1) * (a * c - b * s)) * k, y + (a * s + b * c) * k) for a, b in q]; T = []
    for n, tw in enumerate(twigs):
        P = np.array(f(tw)); d = np.linalg.norm(np.diff(P, axis=0), axis=1); u = np.concatenate([[0], np.cumsum(d)]); L = u[-1]; at = lambda v: np.array([np.interp(v, u, P[:, 0]), np.interp(v, u, P[:, 1])]); v = np.linspace(0, L, 24); Q = np.array([at(q) for q in v]); g = np.gradient(Q, axis=0); nn = np.stack([-g[:, 1], g[:, 0]], 1) / (np.linalg.norm(g, axis=1)[:, None] + 1e-6); wd = np.linspace(5.4 if n in (0, 6, 9) else 3.4, 1.3, 24)[:, None] * k * 1.5
        t.poly(np.concatenate([Q + nn * wd, (Q - nn * wd)[::-1]]), '#6B4A39', z + 8); v = 12 * k
        while v < L: T.append((at(v) + r.normal(size=2) * 3 * k, r.uniform(.8, 1.15) * (1 if v > L * .3 else .8), r.random() < .12 and v < L * .8)); v += r.uniform(27, 42) * k
    r.shuffle(T)
    for i, (p, w, fl) in enumerate(T):
        for lay, col, up, m in ((0, ('#2F5E45', '#3B6E4B', '#2A5647')[i % 3], 5, 1.), (1, ('#6FA055', '#8DB665', '#5C9254')[i % 3], 11, .72)):
            n = int(r.integers(10, 14)); a0 = r.uniform(0, 6.3); q = []
            for j in range(n):
                a = a0 + (j + r.uniform(-.25, .25)) * 2 * np.pi / n; l = 41 * k * w * m * r.uniform(.75, 1.12) * (1 + .18 * math.sin(a)); q += [(p[0] + math.cos(a) * l, p[1] + math.sin(a) * l), (p[0] + math.cos(a + np.pi / n) * l * .20, p[1] + math.sin(a + np.pi / n) * l * .20)]
            t.poly(q, col, z + up + (i % 5) * 2)
        if fl: b = np.linspace(0, 2 * np.pi, 9)[:-1]; t.poly(np.stack([p[0] + np.cos(b) * 8 * k, p[1] + np.sin(b) * 10 * k], 1), '#C7506A', z + 26); t.poly(np.stack([p[0] - 1.5 * k + np.cos(b) * 4 * k, p[1] - 2 * k + np.sin(b) * 5 * k], 1), '#E58A98', z + 29)
def rings(t, x, y, w, n=2, sq=.24):
    """Where the stone touched: broken rings of white paper, lying on the water that is there."""
    a, b, c, d = (int(v * t.s) for v in (y - w * .13, y + w * .13, x - w / 2, x + w / 2)); z = float(np.percentile(t.H[a:b, c:d], 96)) / t.s + 3
    r = np.random.default_rng(int(x))
    for i in range(n):
        R0 = w / 2 * (1 - i * .42); th = np.linspace(0, 2 * np.pi, 60); wd = 3.4 * (1 - .2 * i)
        for a, b in ((.1 + r.uniform(0, .6), 2.6 + r.uniform(0, .5)), (3.3 + r.uniform(0, .4), 6.0)):
            u = np.linspace(a, b, 26); th = wd * np.sin(np.linspace(0, np.pi, 26)) + .5; o = np.stack([x + np.cos(u) * (R0 + th), y + np.sin(u) * (R0 * sq + th * .55)], 1); q = np.stack([x + np.cos(u) * (R0 - th), y + np.sin(u) * (R0 * sq - th * .55)], 1); t.poly(np.concatenate([o, q[::-1]]), '#F4F3E8', z)
