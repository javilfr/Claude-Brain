#!/usr/bin/env python3
"""map_view.py phone|desk day|night [px] [out]: the North Sea and the Baltic, true to coast, depth and height (data/ out of geo.py), sewn."""
from tools import *
name, night = sys.argv[1], sys.argv[2] == 'night'; W, H = (390, 844) if name == 'phone' else (1440, 900); px = int(sys.argv[3]) if len(sys.argv) > 3 else (3 if name == 'phone' else 2); out = sys.argv[4] if len(sys.argv) > 4 else f'{V}/map/{name}{N(night)}.png'
Z = np.load(f'{V}/data/{name}.npz'); J = json.load(open(f'{V}/data/{name}.json')); R = json.load(open(f'{V}/data/rail.json')); sys.path.insert(0, LOOK); import map as M
PAD, Q = 14, 2; high, sea, lake = Z['high'], Z['sea'], Z['lake']; up = lambda a: cv2.resize(a, (high.shape[1], high.shape[0])); lat, lon = up(Z['lat']), up(Z['lon'])
S = 1. if name == 'phone' else 1.12                          # the wide one is looked at from further away
at = lambda A, x, y: A[np.clip(((np.asarray(y) + PAD) * Q).astype(int), 0, A.shape[0] - 1), np.clip(((np.asarray(x) + PAD) * Q).astype(int), 0, A.shape[1] - 1)]
shape = lambda m: Shape(((m * 255).astype(np.uint8), -PAD, -PAD, W + 2 * PAD)); P = lambda la, lo: tuple(v[()] if np.ndim(v) == 0 else v for v in (lambda q: (J['point']['x0'] + q[0] * J['point']['k'], J['point']['y0'] - q[1] * J['point']['k']))(M.forward(np.asarray(la, float), np.asarray(lo, float), 57., 6.)))
land = cv2.GaussianBlur(sea, (0, 0), .8) < .5; land = cv2.morphologyEx(land.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2))) > 0
n_, lab, st, _ = cv2.connectedComponentsWithStats(land.astype(np.uint8)); small = st[lab, 4] < 14; land &= ~small
lakes = (cv2.GaussianBlur(lake, (0, 0), .7) > .5) & land; n_, lab, st, _ = cv2.connectedComponentsWithStats(lakes.astype(np.uint8)); lakes &= st[lab, 4] > 26
_y, _x = np.mgrid[0:land.shape[0], 0:land.shape[1]].astype(np.float32) / Q - PAD; EDGE = 116 + (drift(_x / 80 + 3, _y / 4 + 2) - .5) * 18; true_land = land; land = land & (_y > EDGE); lakes &= _y > EDGE + 8
dc = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5) / Q; dl = cv2.distanceTransform(land.astype(np.uint8), cv2.DIST_L2, 5) / Q
dT = cv2.distanceTransform((~true_land).astype(np.uint8), cv2.DIST_L2, 5) / Q
deep = np.where(true_land, 0, np.maximum(-high, 0)).astype(np.float32); deep = cv2.GaussianBlur(deep, (0, 0), 3) / np.maximum(cv2.GaussianBlur((~land).astype(np.float32), (0, 0), 3), .05); Ld = np.log1p(deep)
def along(F, soft):
    """the way that keeps to one height or depth, as degrees; a line has no head, so twice the angle is smoothed"""
    F = cv2.GaussianBlur(F, (0, 0), soft); gx, gy = cv2.Sobel(F, -1, 1, 0, ksize=5), cv2.Sobel(F, -1, 0, 1, ksize=5); a = np.arctan2(gx, -gy); g = np.hypot(gx, gy); g = g / (g.mean() + 1e-6); g = np.minimum(g, 3) + .02; return cv2.GaussianBlur(np.cos(2 * a) * g, (0, 0), soft * 1.6), cv2.GaussianBlur(np.sin(2 * a) * g, (0, 0), soft * 1.6)
Y0 = np.mgrid[0:high.shape[0], 0:high.shape[1]][0].astype(np.float32) / Q - PAD; fog_t = 1 - ease(66, 132, Y0)
c2, s2 = along(np.where(land, .6, Ld) - np.exp(-dc / 7) * 1.4, 7); c2 = c2 + .42 + 3 * fog_t; seaA = np.degrees(np.arctan2(s2, c2) / 2).astype(np.float32)
hs = np.where(land, high, 0).astype(np.float32); c2, s2 = along(np.sqrt(np.maximum(hs, 0)), 3); flat = np.exp(-cv2.GaussianBlur(hs, (0, 0), 9) / 170); c2 = c2 * (1 - .6 * flat) + .10 + .75 * flat; s2 = s2 * (1 - .6 * flat) + .25 * flat * np.sin(lon * 1.1 + lat); landA = np.degrees(np.arctan2(s2, c2) / 2 + .10).astype(np.float32)
hb = cv2.GaussianBlur(hs, (0, 0), 1.6); gx, gy = cv2.Sobel(hb, -1, 1, 0), cv2.Sobel(hb, -1, 0, 1); hill = (gx * MA.SH[0] + gy * MA.SH[1]); hill = -np.clip(hill / (np.percentile(np.abs(hill[land]), 95) + 1e-6), -1.3, 1.3)          # minus: falls away from the light
hill = -hill if False else hill
# what each country looks like from above at Christmas: (lat, lon, reach, shade, middle, light, second colour of its fields)
LANDS = [(57.2, -4.6, 1.3, '#4f3a30', '#8a5f3e', '#c79a5c', '#6f7040'), (55.6, -3.2, 1., '#4c5a34', '#84894a', '#bdb46c', '#a8743f'), (52.8, -1.2, 1.7, '#3f6236', '#76994a', '#b4c26e', '#b98a4c'), (54.6, -7, 1.5, '#2f6a3c', '#5f9c4b', '#a3c56c', '#8a9a4a'), (53., -8, 1.6, '#2f6a3c', '#639f4b', '#a9c86c', '#8a9a4a'),
 (51.9, 5., .9, '#2f7448', '#5fae58', '#a7d177', '#8bbf7c'), (53.1, 6.6, .8, '#33704a', '#6aad5a', '#b0d27a', '#8fb463'), (50.9, 4.2, .8, '#5f6b34', '#9ea54e', '#d2c873', '#b98f52'), (50.2, 5.7, .8, '#2f4a34', '#5b7244', '#93995a', '#7d5a3c'), (48.6, 1.5, 2.4, '#8a6a34', '#c6a455', '#ead38e', '#8fa656'), (46.5, 2.5, 2., '#5f6a34', '#9a9b4e', '#d0bf76', '#b0803f'),
 (52.9, 9.3, 1., '#77552f', '#b98b48', '#e4c37c', '#7f9a4c'), (54.3, 9.4, .7, '#4f7a3c', '#8bb052', '#c6d482', '#c9a35a'), (55.9, 8.7, .8, '#8a5f34', '#c79a52', '#ecca86', '#8da652'), (55.6, 10.3, .8, '#4f7f3e', '#8db455', '#cbd886', '#dcb866'), (55.5, 11.8, .7, '#568240', '#98b957', '#d3da8a', '#dfbd6a'), (57.2, 9.9, .7, '#8f6a3a', '#cda75c', '#f0d592', '#93a955'),
 (51.6, 9.6, .9, '#30482f', '#5d7540', '#9ba256', '#a2713c'), (52.2, 13.2, 1.2, '#8a7038', '#c2a658', '#e9d594', '#53703e'), (53.8, 12.6, .9, '#66803c', '#a7b657', '#dcd98c', '#d0a75a'), (51., 12.5, .9, '#7d6236', '#b9954f', '#e2c987', '#7c914a'), (49.3, 10.5, 1.8, '#3c5232', '#728046', '#b2ad63', '#a97a42'), (50., 15., 1.8, '#47582f', '#8a8c4a', '#c3b56c', '#a3763f'), (52.5, 18.5, 2.4, '#86713a', '#bda55a', '#e6d393', '#66803f'), (50.5, 24, 4., '#7a6a3a', '#b5a45c', '#e3d8a4', '#e9e6da'),
 (57., 14.5, 1.1, '#22402e', '#47673e', '#84915a', '#a8804a'), (58.5, 13.2, .9, '#4d6a36', '#8a9a4e', '#cbc47e', '#355238'), (59.5, 16., 1.2, '#2b4a36', '#5a7549', '#a0a86e', '#c2ab68'), (61., 14.5, 1.4, '#213f35', '#4b6b50', '#94a583', '#dfe6e2'), (63.5, 15.5, 1.8, '#2f4f4c', '#77938a', '#c3d2ca', '#f1f4ef'), (60.3, 11., .8, '#2a4634', '#5b7448', '#a4a870', '#d9ddd0'), (60.8, 7.5, 1., '#3a4a44', '#7f8a76', '#c6c9b4', '#eef1ea'), (63.4, 10.6, .7, '#3b5440', '#7f9268', '#c5c79a', '#e8ece4'),
 (66.5, 17, 2.5, '#5f7c8a', '#a9c0c6', '#e3ecec', '#ffffff'), (62.5, 26, 3., '#3a5a55', '#8aa39a', '#d3ddd4', '#ffffff'), (58.5, 25.5, 2.2, '#3f5a3c', '#83935c', '#c6c98f', '#ecece2'), (56, 24, 2., '#4a6038', '#949a58', '#d3cd90', '#e9e7da'), (65, -18, 2., '#5b5a50', '#a7a899', '#e9ece8', '#ffffff')]
def region():
    q = 4; la, lo = lat[::q, ::q], lon[::q, ::q]; w = np.stack([np.exp(-np.minimum(((la - a) ** 2 + ((lo - b) * np.cos(np.radians(la))) ** 2) / (2 * (r * .62) ** 2), 60)) + 1e-9 / (((la - a) ** 2 + ((lo - b) * .55) ** 2) / r ** 2 + .1) ** 2 for a, b, r, *_ in LANDS]); w /= w.sum(0)
    return [cv2.resize(np.tensordot(w, np.stack([rgb(l[i]) for l in LANDS]), (0, 0)).astype(np.float32), (high.shape[1], high.shape[0])) for i in (3, 4, 5, 6)]
c0, c1, c3, c4 = region(); lowline = np.interp(lat, [44, 47, 50, 53, 57, 59, 61, 63, 65, 68], [1250, 1000, 720, 640, 620, 560, 520, 330, 180, 30]) - 180 * np.clip((lon - 11) / 6, 0, 1) * (lat > 59) + 160 * np.clip((8 - lon) / 5, 0, 1) * (lat > 58)
MIST = ['#33507a', '#3b5a86', '#46688f'] if night else ['#fbdcae', '#f8e6c8', '#cfe5ea']
def fogged(c, x, y):
    t = (1 - ease(108, 134, y + (drift(x / 80 + 3, y / 4 + 2) - .5) * 26)) * .97; m = ramp(MIST, np.clip(y / 120 + (drift(x / 90 + 1, y / 7) - .5) * .35, 0, 1)); return mix(c, m, t)
DEPTH = np.log1p([0, 8, 22, 45, 80, 130, 260, 600, 1500, 3500]); BLUE = np.stack([rgb(c) for c in ('#d8e3c0', '#9fd0c4', '#62b2bd', '#3d92b9', '#2c77ad', '#2163a0', '#1a4f8d', '#164179', '#113366', '#0d2856')])
def seacol(x, y):
    d = at(Ld, x, y) + (drift(x / 34, y / 9) - .5) * .5 + (drift(x / 9 + 3, y / 4) - .5) * .22; c = np.stack([np.interp(d, DEPTH, BLUE[:, i]) for i in range(3)], 1).astype(np.float32); near = np.exp(-at(dc, x, y) / 1.7)[:, None]
    c = c + (rgb('#e6efdc') - c) * near * .55; o = (at(true_land, x, y) | (at(dT, x, y) < 9)) & (np.asarray(y) < 136) & (np.asarray(x) > W * .6); c[o] = rgb('#dbe6ea' if not night else '#56719a'); return fogged(c, x, y)
def landcol(x, y):
    h = at(high, x, y); n = drift(x / 11 + 9, y / 8); f = drift(x / 3.4 + 2, y / 2.6 + 8); t = np.clip(.57 + .42 * at(hill, x, y) + (n - .5) * .55, 0, 1)[:, None]; a, b, c, e = [at(k, x, y) for k in (c0, c1, c3, c4)]
    o = np.where(t < .5, a + (b - a) * t * 2, b + (c - b) * (t * 2 - 1)); g = (ease(.56, .66, f) * .75 * (1 - ease(120, 500, h)))[:, None]; o = o + (e * (.82 + .36 * t) - o) * g
    sn = ease(-130, 150, h - at(lowline, x, y) + (n - .5) * 260)[:, None]; w = np.where(t < .45, rgb('#8fa9c9') + (rgb('#dfe8f0') - rgb('#8fa9c9')) * (t / .45), rgb('#dfe8f0') + (rgb('#fffdf6') - rgb('#dfe8f0')) * ((t - .45) / .55)); o = o + (w - o) * sn
    return fogged(o * (1 - .20 * np.exp(-at(dl, x, y) / 1.1))[:, None], x, y)
s = Sheet(W, H, px=px, seed=6, night=night, cloth='#24507f', light=SUN)
if night:
    T = {}
    for k, (x, y) in J['at'].items(): T.setdefault((round(x / 6), round(y / 6)), (x, y))
    for x, y in T.values(): s.lamp(x, y, 15 * S, '#ffb04a', .85)
    s.lamp(*J['at']['blau-gruen-partner'], 34 * S, '#ffa03c', 1.15)
s.area(shape(~land | (dl < 3)), seacol, lambda x, y: at(seaA, x, y), 'long', 1.15 * S, 19 * S, vary=.03, wild=.03, sheen=.26, arch=.12, twist=-.3, shadow=.22, under=.9)
s.shadow(shape(land & (Y0 > 100)), 3.2, 1.6, .55, (.3, .36, .55)); s.shadow(shape(land & (Y0 > 100)), 1.2, .7, .4, (.3, .36, .55))
s.area(shape(land), landcol, lambda x, y: at(landA, x, y), 'long', .92 * S, 5.6 * S, vary=.05, wild=.10, sheen=.34, arch=.3, shadow=.32, cover=2.9, under=.9)
for c in cv2.findContours((land & (Y0 > EDGE + 6)).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:                              # the coast as one laid thread
    q = c[:, 0].astype(np.float32) / Q - PAD
    if len(q) > 26: q = np.stack([cv2.blur(np.r_[q[-3:, i], q[:, i], q[:3, i]][:, None], (1, 5))[3:-3, 0] for i in (0, 1)], 1); q = q[::2]; q = q[(q[:, 1] > 108)]; j = np.flatnonzero(np.hypot(*np.diff(q, axis=0).T) > 3); [s.line(p, .55 * S, '#f6ecd0', shadow=.25, alpha=.8) for p in np.split(q, j + 1) if len(p) > 4]
s.shadow(shape(lakes), -1., .6, .4); s.area(shape(lakes), lambda x, y: fogged(ramp(['#2c6fa6', '#4f97bf', '#9ccbd6'], np.clip(.35 + (drift(x / 14, y / 5) - .5) * .8, 0, 1)), x, y), 8, 'laid', .95 * S, 9, sheen=.3, under=.95)
for q, w in sorted(J['rivers'], key=lambda t: max(t[1]))[-(12 if name == 'phone' else 34):]:
    q, w = np.float32(q)[::3], np.float32(w)[::3]; o = q[:, 1] > 118; q, w = q[o], w[o]
    if len(q) > 5: s.line(q, (np.clip(w, .25, 1) * 1.5 * S).tolist(), '#2f7fb4', shadow=.35, sheen=.4); s.line(q + [.0, -.2], (np.clip(w, .2, 1) * .45 * S).tolist(), '#a4d3de', shadow=0, sheen=.3)
# spruces where the woods of Norway and Sweden stand, sparse, never where a town lies
r = np.random.default_rng(3); T = list(J['at'].values()); done = []; ok = land & ~lakes & (dl > 4) & (lat > 56.6) & (lon > 5) & (lon < 31) & (high < lowline + 60) & (Y0 > 132); ys, xs = np.nonzero(ok); rails = np.float32([P(b, a) for l in R['lines'] for a, b in l])
for i in r.permutation(len(xs))[:9000]:
    x, y = xs[i] / Q - PAD, ys[i] / Q - PAD
    if len(done) > (70 if name == 'phone' else 260): break
    if drift(np.float32([x / 24 + 5]), np.float32([y / 24]))[0] < .5 or any(math.hypot(x - a, y - b) < 24 * S for a, b in T) or np.hypot(*(rails - (x, y)).T).min() < 7 or any(math.hypot(x - a, (y - b) * 1.2) < 7.5 * S for a, b in done): continue
    done.append((x, y))
for x, y in sorted(done, key=lambda p: p[1]):
    h = r.uniform(6, 9) * S; s.shadow(ellipse(x + 2.4, y + .5, 3.4, 1.4), 0, .8, .5); wh = float(np.clip((at(high, x, y) - at(lowline, x, y) + 330) / 400, .08, .75))
    for v in np.linspace(0, 1, 6):
        b = (1 - v) * h * .34 + .5; yy = y - v * h * .86; c = mix('#17382d', '#3d6a4a', .2 + .6 * v)
        for z in (-1, 1): s.one(x, yy - 1., x + z * b, yy + .7, 1.0 * S, mix(c, '#eef4f4', wh * (.9 if z < 0 else .45)), bow=.12 * z, shadow=.4)
# how far: rings round Bremen every 250 kilometres, true on the globe
b0 = np.radians([53.083, 8.813])
def ring(km, a): d = km / 6371.; la = np.arcsin(np.sin(b0[0]) * np.cos(d) + np.cos(b0[0]) * np.sin(d) * np.cos(a)); lo = b0[1] + np.arctan2(np.sin(a) * np.sin(d) * np.cos(b0[0]), np.cos(d) - np.sin(b0[0]) * np.sin(la)); return np.stack(P(np.degrees(la), np.degrees(lo)), 1).astype(np.float32)
LB = {250: -52, 500: -30, 750: -33, 1000: -19}; 
for km in (250, 500, 750, 1000):
    q = ring(km, np.linspace(0, 2 * PI, 900)); lb = ring(km, np.radians([LB[km]]))[0]; o = (np.hypot(*(q - lb).T) > 17 * S) & (q[:, 1] > 126) & (q[:, 1] < H + 5) & (q[:, 0] > -5) & (q[:, 0] < W + 5); j = np.flatnonzero(np.diff(np.flatnonzero(o)) > 1)
    for p in np.split(q[o], j + 1):
        if len(p) > 8: s.line(p, .95 * S, '#fff1c4', 'run', on=4.2 * S, gap=4.4 * S, shadow=.55, sheen=.3)
    t = ring(km, np.radians([LB[km] - 3, LB[km] + 3])); s.words(f'{km} km', FONT(600), 12.5 * S, lb[0], lb[1] + 4, '#fff6dc', 'middle')
for l in R['lines']:                                          # the railway from Bremen: a red cord, laid and tied down
    q = np.float32([P(b, a) for a, b in l]); keep = [0]
    for i in range(1, len(q)):
        if np.hypot(*(q[i] - q[keep[-1]])) > 1.6: keep.append(i)
    q = q[keep] if len(keep) > 3 else q; q = np.stack([np.convolve(np.r_[q[0, i], q[:, i], q[-1, i]], [.25, .5, .25], 'valid') for i in (0, 1)], 1).astype(np.float32); s.shadow(band(q, [1.9 * S] * len(q)), 1.2, .8, .6); s.line(q, 1.85 * S, '#c5281f' if not night else '#b8422f', 'cord', tie='#ffd9a0' if not night else '#d9a878', raw=night)
s.save(out)
