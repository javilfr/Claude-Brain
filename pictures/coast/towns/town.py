#!/usr/bin/env python3
"""town.py <id> [px] [night] [out]: one true town seen straight down, embroidered in the hand of marsh.py. 480 x 568.4 points, north is up.

Town(id, look)  the plan as fields: water, land by kind, streets, rails, roofs         sew(id, px, night, out)  the whole picture
ground, stream, banks, streets, rails, bridges, crowns, roofs, spire                   the kinds of things every town has
things.py       what only that job has, once in each picture                           looks.py  what only that place has
"""
import sys, os, json, math, subprocess
sys.path.insert(0, '/tmp/nora/above/make'); sys.path.insert(0, '/tmp/nora/towns/make'); sys.dont_write_bytecode = True
import marsh as M
from marsh import *            # noqa: the winning picture's own hand, imported, not changed
from places import AT
D = '/tmp/nora/towns/data/'; W, HH = 480, 568.4; K = 4.; PAD = 10
WIDE = {'motorway': 16, 'trunk': 15, 'primary': 13, 'secondary': 11, 'tertiary': 9, 'minor': 6.5, 'service': 3.6, 'pedestrian': 7, 'track': 2.6, 'path': 2.2, 'busway': 7}

def noise(shape, q, seed, a=1.):
    H, W_ = shape; r = np.random.default_rng(seed); return cv2.resize(r.normal(0, a, (int(H / q) + 3, int(W_ / q) + 3)).astype(np.float32), (W_, H), interpolation=cv2.INTER_CUBIC)

class Town(Land):
    K = K
    def __init__(s, id, look):
        s.id, s.look = id, look; s.w, s.h, s.pad = W, HH, PAD; s.la, s.lo, s.m = AT[id]; s.k = W / s.m; k = s.k; s.H, s.W = int((HH + 2 * PAD) * K), int((W + 2 * PAD) * K); H, WW = s.H, s.W
        T = json.load(open(D + id + '.json')); pt = lambda g: np.float32(g) * k + P(W / 2, HH / 2); px = lambda g: np.round((np.float32(g) + PAD) * K * 16).astype(np.int32)
        s.kind = np.zeros((H, WW), np.uint8); wet = np.zeros((H, WW), np.uint8); s.lines, s.rail, s.pier, s.span, raw = [], [], [], [], []; order = ['farmland', 'grass', 'wetland', 'wood', 'sand', 'rock', 'cemetery', 'pitch', 'plaza', 'pierarea']; s.order = order
        for t in T:
            b = np.float32(t['box']).reshape(2, 2) * k + P(W / 2, HH / 2); X0, Y0, X1, Y1 = np.clip(np.round((b + PAD) * K).astype(int).ravel(), 0, [WW, H, WW, H]); l = t['l']
            if X1 <= X0 or Y1 <= Y0: continue
            def fill(dst, f, v): a = np.zeros((H, WW), np.uint8); cv2.fillPoly(a, [px(pt(g)) for g in f['g']], 255, 0, 4); a = a[Y0:Y1, X0:X1] > 0; dst[Y0:Y1, X0:X1][a] = v
            for f in l['landcover'] + l['landuse']:
                c = f['t'].get('class', ''); c = {'track': 'pitch', 'stadium': 'pitch', 'park': 'grass'}.get(c, c)
                if f['k'] == 3 and c in order and not (c == 'grass' and s.kind[Y0:Y1, X0:X1].mean() > 1e9): fill(s.kind, f, order.index(c) + 1)
            for f in l['transportation']:
                if f['k'] == 3 and f['t'].get('class') != 'pier': fill(s.kind, f, 9)
            for f in l['water']:
                if f['k'] == 3 and f['t'].get('brunnel') != 'tunnel' and f['t'].get('intermittent') != 1: fill(wet, f, 1)
            in_ = lambda q: ((q >= b[0] - .5) & (q <= b[1] + .5)).all(1)
            for f in l['transportation'] + l['waterway']:
                c = f['t'].get('class', ''); br = f['t'].get('brunnel', '')
                if br == 'tunnel' or c in ('ferry',) or 'construction' in c: continue
                for g in f['g']:
                    q = pt(g)
                    if f['k'] == 3:
                        if c == 'pier': s.pier.append((q, 0, 1))
                        continue
                    o = in_(q); run = []
                    for i in range(len(q)):                                            # what the next tile has too is left to it
                        if o[i] or (i + 1 < len(q) and o[i + 1]) or (i and o[i - 1]): run.append(q[i])
                        elif len(run) > 1: break
                    if len(run) < 2: continue
                    q = np.float32(run)
                    if c in ('rail', 'transit'): s.rail.append((q, f['t'].get('subclass', c), br, f['t'].get('service', '')))
                    elif c == 'pier': s.pier.append((q, 2.6 * k, 0))
                    elif c in WIDE: (s.span if br == 'bridge' else s.lines).append((q, c, f['t'].get('subclass', '')))
                    elif c in ('river', 'canal', 'stream') and f in l['waterway'] and look.get('brooks', 1): cv2.polylines(wet, [px(q)], False, 1, int(max(1, K * k * look.get('brook', 3))), 8, 4)
            for f in l['building']:
                if f['k'] != 3 or f['t'].get('hide_3d'): continue
                for g in f['g']:
                    q = pt(g)
                    if len(q) > 1 and (q[0] == q[-1]).all(): q = q[:-1]
                    if len(q) < 3: continue
                    a = cv2.contourArea(q, True); c = (q.min(0) + q.max(0)) / 2
                    if ((c >= b[0]) & (c < b[1])).all(): raw.append((q, a, f['t'].get('render_height', 5) or 5, f['t'].get('colour')))
        for q in look.get('dry', []): cv2.fillPoly(wet, [px(np.float32(q))], 0, 0, 4)
        for q in look.get('wet', []): cv2.fillPoly(wet, [px(np.float32(q))], 1, 0, 4)
        r = noise((H, WW), 3 * K, 3, .35 if look.get('bank', 'quay') == 'quay' else 1.1); d = cv2.distanceTransform(1 - wet, cv2.DIST_L2, 5) / K - cv2.distanceTransform(wet, cv2.DIST_L2, 5) / K
        yy, xx = np.mgrid[0:H, 0:WW].astype(np.float32) / K - PAD; s.end = lambda x: 496 + (drift(np.asarray(x) / 46 + 3, np.zeros_like(x) + s.la * 7) - .5) * 24 + (drift(np.asarray(x) / 9, np.zeros_like(x) + s.la * 11) - .5) * 8
        s.low = yy > s.end(xx); s.land = (d + r > 0); s.kind[~s.land] = 0
        nn, lab, st, _ = cv2.connectedComponentsWithStats(s.land.astype(np.uint8), connectivity=4); small = np.flatnonzero(st[:, 4] < 14 * K * K); s.land[np.isin(lab, small)] = False
        s.d = cv2.distanceTransform(s.land.astype(np.uint8), cv2.DIST_L2, 5) / K; s.dw = cv2.distanceTransform((~s.land).astype(np.uint8), cv2.DIST_L2, 5) / K
        s.gx, s.gy = [cv2.GaussianBlur(v, (0, 0), 6) for v in (cv2.Sobel(cv2.GaussianBlur(s.d - s.dw, (0, 0), 5), -1, 1, 0), cv2.Sobel(cv2.GaussianBlur(s.d - s.dw, (0, 0), 5), -1, 0, 1))]
        s.build(raw); s.relief()
    def xy(s, la, lo): m = 40075017 / 360; return P(W / 2 + (lo - s.lo) * m * math.cos(math.radians(s.la)) * s.k, HH / 2 - (la - s.la) * m * s.k)
    def build(s, raw):
        """roofs: an outline with its yards, its height, whether it is free of the thing"""
        s.b = []; px = lambda g: np.round((np.float32(g) + PAD) * K * 16).astype(np.int32); cur = None; sg = np.sign(sum(np.sign(a) * abs(a) for _, a, _, _ in raw)) or 1
        for q, a, h, c in raw:
            if a * sg > 0: cur = {'q': [q], 'a': abs(a), 'h': h, 'c': c}; s.b.append(cur)
            elif cur is not None: cur['q'].append(q); cur['a'] -= abs(a)
        keep = []; free = s.look.get('free', [])                                           # room for the one thing: [(x, y, reach)]
        for b in s.b:
            q = b['q'][0]; c = q.mean(0); b['mid'] = c; b['m2'] = b['a'] / s.k ** 2
            if b['a'] * s.k ** -2 < s.look.get('least', 14) or q[:, 1].max() > s.end(np.float32([c[0]]))[0] - 5 or q[:, 1].max() < -4 or q[:, 0].max() < -4 or q[:, 0].min() > W + 4: continue
            if any(np.hypot((q[:, 0] - x), (q[:, 1] - y)).min() < R or cv2.pointPolygonTest(q, (float(x), float(y)), False) > 0 for x, y, R in free): continue
            keep.append(b)
        s.b0 = s.b; s.b = keep; s.lab = np.zeros((s.H, s.W), np.int32)
        for i, b in enumerate(keep): cv2.fillPoly(s.lab, [px(g) for g in b['q']], i + 1, 0, 4)
        e = (cv2.morphologyEx(s.lab.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((2, 2))) != 0) | (s.lab == 0); s.in_ = cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 5) / K
        s.out = cv2.distanceTransform((s.lab == 0).astype(np.uint8), cv2.DIST_L2, 5) / K
    def relief(s):
        """true heights where the place is steep: shade from the light, and the way the slope lies"""
        s.shade = s.lie = None; f = s.look.get('steep', 0)
        if not f: return
        z = 13; n = 2 ** z; mx = 40075017 * math.cos(math.radians(s.la)) / n; X = (s.lo + 180) / 360 * n; Y = (1 - math.asinh(math.tan(math.radians(s.la))) / PI) / 2 * n; hw, hh = s.m / 2 / mx * 1.05, s.m / 2 / mx * 1.25; x0, x1, y0, y1 = int(X - hw), int(X + hw), int(Y - hh), int(Y + hh); big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32); os.makedirs(D + 'heights', exist_ok=True)
        for i in range(x0, x1 + 1):
            for j in range(y0, y1 + 1):
                p = f'{D}heights/{z}-{i}-{j}.png'
                if not os.path.exists(p): subprocess.run(['curl', '-s', '-f', '-m', '60', '-A', 'town-drawing-tool', '-o', p, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{i}/{j}.png'])
                a = cv2.imread(p).astype(np.float32); big[(j - y0) * 256:(j - y0 + 1) * 256, (i - x0) * 256:(i - x0 + 1) * 256] = a[..., 2] * 256 + a[..., 1] + a[..., 0] / 256 - 32768
        big = cv2.GaussianBlur(big, (0, 0), 1.6); g = mx / 256; M_ = np.float32([[1 / K / s.k / g, 0, (X - x0) * 256 - (W / 2 + PAD) / s.k / g], [0, 1 / K / s.k / g, (Y - y0) * 256 - (HH / 2 + PAD) / s.k / g]]); s.z = cv2.warpAffine(big, M_, (s.W, s.H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
        q = cv2.GaussianBlur(s.z, (0, 0), 5); gx, gy = np.gradient(q, axis=1) * K * s.k, np.gradient(q, axis=0) * K * s.k; s.slope = np.hypot(gx, gy); s.shade = np.clip((gx * -SH[0] + gy * -SH[1]) * -f, -.42, .36); s.lie = np.degrees(np.arctan2(gx, -gy)).astype(np.float32)

# ------------------------------------------------------------------ the sheet, with the lights of a town at night
class Night(Sheet):
    glow = None
    def hour(s, c, x=0, y=0):
        c0 = Sheet.hour(s, c, x, y)
        if not s.night or s.glow is None: return c0
        c = rgb(c); one = np.ndim(x) == 0; g = s.glow[np.clip(((np.asarray(y) + PAD) * 2).astype(int), 0, s.glow.shape[0] - 1), np.clip(((np.asarray(x) + PAD) * 2).astype(int), 0, s.glow.shape[1] - 1)]; return (c0 + (c * .85 + .06) * g).astype(np.float32)
def lights(s, L, windows, lamps, thing):
    g = np.zeros((int((HH + 2 * PAD) * 2), int((W + 2 * PAD) * 2), 3), np.float32); at = lambda x, y: (np.clip(((np.asarray(y) + PAD) * 2).astype(int), 0, g.shape[0] - 1), np.clip(((np.asarray(x) + PAD) * 2).astype(int), 0, g.shape[1] - 1)); out = np.zeros_like(g)
    for (x, y), R, col, k in ((windows, 2.6, '#ff9c3a', .34), (lamps, 6., '#ffb050', .30)):
        if len(x): a = np.zeros_like(g); np.add.at(a, at(x, y), rgb(col)); a = cv2.GaussianBlur(a, (0, 0), R * 2) * (2 * PI * (R * 2) ** 2) * k; out += np.minimum(a, .42 * rgb(col))
    x, y, R = thing; Y, X = np.mgrid[0:g.shape[0], 0:g.shape[1]] / 2. - PAD; out = np.minimum(out, .50); out += (np.clip(1 - np.hypot(X - x, Y - y) / (R * 1.5), 0, 1) ** .8)[..., None] * np.float32([.74, .62, .46]) * .74; s.glow = out.astype(np.float32)

# ------------------------------------------------------------------ the large surfaces
def tone(L, x, y):
    """the colour of the ground at any places: kind of land, relief, long soft changes"""
    k = L.look; kd = L.at(L.kind, x, y); t = .5 + (drift(x / 58 + L.la, y / 40, 2) - .5) * .62 + (drift(x / 8, y / 6) - .5) * .16; y0 = L.end(x); t = np.where(y > y0 - 14, t + (.55 - t) * np.clip((y - y0 + 14) / 22, 0, 1), t)
    if L.shade is not None: t = t + L.at(L.shade, x, y) * (y < y0)
    t = np.clip(t, 0, 1); c = ramp(k['ground'], t); G = {**{'grass': ['#6f7d3a', '#9aa04c', '#c0bf66', '#dcd48c'], 'wood': ['#46552f', '#6a7440', '#8f8f50', '#b0a562'], 'wetland': ['#6d7a44', '#9a9a50', '#c4b562', '#e2cf8a'], 'sand': ['#c39d6c', '#e0c18e', '#f2dcb0', '#fdeecb'], 'rock': ['#6a6c74', '#8f9094', '#b4b2ae', '#d6d0c4'], 'farmland': ['#8d8a48', '#b5ab60', '#d5c67e', '#eadd9e'], 'cemetery': ['#5f7043', '#87945a', '#aeb277', '#ccca96'], 'pitch': ['#5f8a4a', '#7aa35a', '#9abb70', '#b6cd8a']}, **k.get('land', {})}
    for i, n in enumerate(L.order):
        if n in G: j = (kd == i + 1) & (y < y0); c[j] = ramp(G[n], t[j]) if j.any() else c[j]
    return c
def ground(s, L):
    lie = L.look.get('lie', 12); a = np.degrees(np.arctan2(L.gx, -L.gy))
    def along(x, y): v = lie + 34 * (drift(x / 70 + 8, y / 40) - .5); return v if L.lie is None else np.where((L.at(L.slope, x, y) > .10) & (y < 486), L.at(L.lie, x, y), v)
    L.along = along; s.area(L.shape(L.land), lambda x, y: tone(L, x, y), along, 'long', 1.08, L.look.get('stitch', 7.5), vary=.045, wild=.13, sheen=.32, arch=.3, shadow=.3)
def stream(s, L):
    """as the sea in marsh.py: long calm rows on wide water, in rivers and canals the thread follows the stream"""
    k = L.look; deep, shoal = k['deep'], k['shoal']; edge = k.get('shallow', 7.); wide = np.full((L.H, L.W), bool(k.get('sea')))
    def col(x, y): dw = L.at(L.dw, x, y); n = (drift(x / 130 + 3 + L.lo, (y + .16 * x) / 28 + 9) - .5) * .66 + (drift(x / 40 + 40, y / 5) - .5) * .22; near = np.clip(1 - dw / (edge * (.5 + .9 * drift(x / 34 + 5, y / 24))) + (drift(x / 13, y / 5) - .5) * .5, 0, 1); return mix(ramp(deep, np.clip(.42 + n, 0, 1)), ramp(shoal, near), np.clip(near * 1.2, 0, k.get('clear', .85)))
    sea = cv2.dilate((~L.land).astype(np.uint8), np.ones((9, 9))) > 0; g = np.arctan2(L.gx, -L.gy)[::4, ::4]; w = (np.hypot(L.gx, L.gy)[::4, ::4] * (~L.land)[::4, ::4]).astype(np.float32); C, Z = [cv2.GaussianBlur((h(2 * g) * w).astype(np.float32), (0, 0), k.get('calm', 9)) for h in (np.cos, np.sin)]; b = k.get('flow'); q = 0 if b is None else .02 * w.max(); C, Z = C + q * math.cos(2 * math.radians(b or 0)), Z + q * math.sin(2 * math.radians(b or 0)); a = np.degrees(.5 * np.arctan2(cv2.resize(Z, (L.W, L.H)), cv2.resize(C, (L.W, L.H)))).astype(np.float32); tilt = k.get('tide', 0)
    if (wide & sea).any(): s.area(L.shape(sea & wide), col, tilt, 'laid', 1.35, 28, vary=.02, under=.9, warp=lambda u, v: (drift(u / 63 + 5, v / 20) - .5) * 6, sheen=.24, arch=.1, twist=-.3, shadow=.2)
    if (~wide & sea).any(): s.area(L.shape(sea & ~wide), col, lambda x, y: L.at(a, x, y), 'long', 1.2, 14, vary=.035, wild=.03, sheen=.26, arch=.12, twist=-.3, shadow=.22)
def banks(s, L):
    """the edge of the water: quay stones, mud with grass, sand or rock, each with the shadow of the bank on the water"""
    k = L.look; kind = k.get('bank', 'quay'); green = np.isin(L.kind, [2, 3, 4, 5, 6]); soft = cv2.dilate(green.astype(np.uint8), np.ones((13, 13))) > 0
    a = np.degrees(np.arctan2(L.gx, -L.gy)).astype(np.float32); lit = (L.gx * SH[0] + L.gy * SH[1]); lit = lit / (np.hypot(L.gx, L.gy) + 1e-3); f = k.get('fringe', 1.)
    natural = L.land & soft if kind == 'quay' else L.land; up = L.land & ~soft if kind == 'quay' else np.zeros_like(L.land); no = ~L.low
    mud = k.get('mud', ['#4a3340', '#7a5648', '#a98262'] if kind != 'sand' else ['#b08a5c', '#d9bd8c', '#f3e0b6'] if kind == 'sand' else 0)
    if kind == 'rock': mud = k.get('mud', ['#4e525c', '#7d8086', '#b3b1ab'])
    for m, wd in ((natural & no & (L.d < 4.2 * k.get('edge', 1.)), mud),):
        if m.any(): s.area(L.shape(m), lambda x, y: ramp(list(wd), np.clip(.42 + .30 * L.at(lit, x, y) + (drift(x / 9, y / 9) - .5) * .5 - (L.far(x, y) < 1.2) * .22, 0, 1)), lambda x, y: L.at(a, x, y), 'long', 1., 6, vary=.05, wild=.12, sheen=.3)
    if up.any():
        m = up & no & (L.d < 2.6); st = k.get('stone', ['#8d8378', '#c9bca4', '#efe4cb']); s.area(L.shape(m), lambda x, y: ramp(st, np.clip(.55 + .3 * -L.at(lit, x, y) + (drift(x / 3, y / 3) - .5) * .5, 0, 1)), lambda x, y: L.at(a, x, y), 'long', 1.1, 6, vary=.06, wild=.02, sheen=.3)
    if f and kind != 'rock': fringe(s, L, lambda x, y: mix(tone(L, x, y), np.broadcast_to(rgb(k.get('reed', '#d9a94e')), (np.size(x), 3)), np.full(np.size(x), .4)), int(4200 * f), 3., 5.4 * k.get('tall', 1.), 2, lambda x, y: (L.at(soft if kind == 'quay' else L.land, x, y) > 0) & (y < L.end(x) - 6) & (L.at(L.out, x, y) > 2), .8)
def lay(s, q, w, colour, stitch=1.1, L_=9, vary=.05, **k):
    """a street: threads side by side along a line"""
    if length(q) < 1: return
    q = spread(q, max(2, int(length(q) / 2.5))); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1); m = max(1, int(round(w / (stitch * .82)))); 
    for i in range(m): s.line(q + n * ((i - (m - 1) / 2) * w / m), min(stitch, w / m * 1.2), mix(colour, '#6b5a4a', float(np.clip(s.r.normal(.03, vary), 0, .2))), **{'shadow': .22, 'sheen': .25, **k})
def streets(s, L):
    k = L.look; c = k['street']; q = sorted([l for l in L.lines if l[0][:, 1].min() < 505], key=lambda l: WIDE[l[1]])
    for p, cl, sub in q:
        if length(p) < 2: continue
        e = L.end(p[:, 0]) - 3; j = p[:, 1] < e
        if j.sum() < 2: continue
        p = p[j]; w = WIDE[cl] * L.k * k.get('road', 1.) ; w = max(w, .7)
        if cl in ('path', 'track', 'service') and w < 1.1: s.line(p, .8, mix(c, '#8a7350', .12), 'split', shadow=.3)
        else: lay(s, p, min(w, 11), c)
def rails(s, L, y1=None):
    """the railway as a laid cord with its ties, trams as two thin threads"""
    seen = []
    for p, sub, br, sv in sorted(L.rail, key=lambda r: bool(r[3])):
        j = p[:, 1] < L.end(p[:, 0]) - 4
        if j.sum() < 2 or length(p[j]) < 5: continue
        p = p[j]; q = spread(p, max(2, int(length(p) / 6))); ok = np.array([not seen or np.min(np.hypot(*(np.vstack(seen) - v).T)) > L.look.get('track', 4.6) for v in q])
        if sub in ('tram', 'light_rail') and sub == 'tram':
            if ok.mean() < .5: continue
            seen.append(q); lay(s, q, 2.4, mix(L.look['street'], '#8a7a6a', .35)); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1)
            for z in (-.8, .8): s.line(q + n * z, .55, '#5b5560', shadow=.3)
            continue
        i = 0
        while i < len(q):
            if not ok[i]: i += 1; continue
            e = i
            while e + 1 < len(q) and ok[e + 1]: e += 1
            if e > i:
                v = q[i:e + 1]; seen.append(v); s.shadow(band(v, [4.4, 4.4]), 1.2, 1., .4); lay(s, v, 4.4, '#8d7a6c'); t = spread(v, max(2, int(length(v) / 2.3))); d = np.gradient(t, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1); a, b = t + n * 1.9, t - n * 1.9; s.many(*a.T, *t.T, *b.T, .95, '#5b3f34', shadow=.4)
                s.line(v, 1.25, '#23222b', 'cord', tie='#e6d6ae')
            i = e + 1
def deck(s, L, p, w, colour, high=5):
    s.shadow(band(p, [w, w]), high, 2., .6, (.25, .3, .5)); lay(s, p, w, colour); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1)
    for z in (-1, 1): s.line(p + n * z * w / 2, .8, mix(colour, '#4a4038', .45), shadow=.35)
def bridges(s, L):
    for p, a, full in L.pier:
        if p[:, 1].max() > L.end(p[:, 0]).min() - 4: continue
        if full: s.shadow(p, 2.5, 1.3, .5); s.area(p, ['#8e7560', '#c7ad8a', '#ecd9b4'], None, 'long', .9, 7)
        else: w = max(1.7, a); s.shadow(band(spread(p, 12), [w, w]), 2.2, 1.2, .5); lay(s, p, w, '#cdb28b', .9)
    for p, c, sub in sorted(L.span, key=lambda l: WIDE[l[1]]):
        j = p[:, 1] < L.end(p[:, 0]) - 4
        if j.sum() < 2 or length(p[j]) < 3: continue
        p = p[j]; w = float(np.clip(WIDE[c] * L.k, 1.5, 11)); q = spread(p, max(3, int(length(p) / 3))); over = (~L.land)[np.clip(((q[:, 1] + PAD) * K).astype(int), 0, L.H - 1), np.clip(((q[:, 0] + PAD) * K).astype(int), 0, L.W - 1)].any(); (deck(s, L, q, w, L.look['street']) if over else lay(s, q, w, L.look['street']))

# ------------------------------------------------------------------ trees and roofs
def crowns(s, L, x, y, R, sets, conifer=0., seed=1, high=1.5):
    """trees from above: a crown of short threads from the middle outward, light on the side of the sun"""
    n = len(x)
    if not n: return
    r = np.random.default_rng(seed); o = np.argsort(y); x, y, R = x[o], y[o], R[o]; m = np.zeros((L.H, L.W), np.uint8); c = lambda v: int(round(v * 16 * K))
    for a, b, q in zip(x, y, R):
        for t in (.5, 1.): cv2.circle(m, (c(a + PAD + SH[0] * q * high * t), c(b + PAD + SH[1] * q * high * t)), c(q * .88), 255, -1, 8, 4)
    s.shadow(L.shape(m > 0), 0, 1.3, .5, (.28, .33, .5)); con = r.random(n) < conifer; pick = r.integers(0, len(sets[0]), n); N = np.clip((R * R * 2.1 + 14).astype(int), 14, 90); i = np.repeat(np.arange(n), N); u = np.concatenate([np.arange(v) / v for v in N]); inner = u < .45
    a = r.uniform(0, 2 * PI, len(i)); lo = np.where(inner, .0, .42) * R[i]; hi = np.where(inner, .62, 1.08) * R[i] * r.uniform(.72, 1.05, len(i)); lo = np.where(con[i], lo * .5, lo); u0 = u; o = np.lexsort((-u0, i)); i, a, lo, hi = i[o], a[o], lo[o], hi[o]; ca, sa = np.cos(a), np.sin(a); X, Y = x[i], y[i]
    t = np.clip(.5 - (ca * SH[0] + sa * SH[1]) * .36 * (hi / R[i]) + r.normal(0, .14, len(i)), 0, 1); col = np.zeros((len(i), 3), np.float32); 
    for j in range(len(sets[0])): v = (pick[i] == j) & ~con[i]; col[v] = ramp(sets[0][j], t[v])
    v = con[i]; col[v] = ramp(['#1d3a30', '#31573f', '#5c7f50', '#9aae70'], t[v]) if v.any() else 0; bend = r.normal(0, .22, len(i)) * (hi - lo) * ~con[i]; mx, my = X + ca * (lo + hi) / 2 - sa * bend, Y + sa * (lo + hi) / 2 + ca * bend
    s.many(X + ca * lo, Y + sa * lo, mx, my, X + ca * hi, Y + sa * hi, np.clip(R[i] * .22, .65, 1.15), col, shadow=.45, arch=.5)
def forest(s, L):
    """where trees stand: thick in the woods, loose in parks, one by one between the houses"""
    k = L.look; r = np.random.default_rng(11); R0 = k.get('crown', 4.2); put = []; cell = {}; free = k.get('free', []); road = np.zeros((L.H, L.W), np.uint8)
    for p, c, _ in L.lines + L.span: cv2.polylines(road, [np.round((p + PAD) * K).astype(np.int32)], False, 1, int(max(2, WIDE[c] * L.k * K + 1)))
    for p, *_ in L.rail: cv2.polylines(road, [np.round((p + PAD) * K).astype(np.int32)], False, 1, 22)
    dens = {4: k.get('wood', .95), 2: k.get('park', .16), 7: .22, 0: k.get('yards', .05), 3: .0, 1: .01, 5: 0, 6: .03, 8: 0, 9: .02}; X, Y = r.uniform(-4, W + 4, 26000), r.uniform(-4, HH, 26000); kd = L.at(L.kind, X, Y); pr = np.vectorize(lambda v: dens.get(int(v), 0))(kd) * np.where(kd == 2, 2.2 * drift(X / 22 + 3, Y / 22) ** 1.6 * 2, 1); ok = (r.random(len(X)) < pr) & (L.at(L.d, X, Y) > 3) & (L.at(L.out, X, Y) > 1.6) & (L.at(road, X, Y) == 0) & (Y < L.end(X) - 9)
    for x, y, q in zip(X[ok], Y[ok], kd[ok]):
        if any(math.hypot(x - a, y - b) < c + 3 for a, b, c in free): continue
        R = R0 * r.uniform(.62, 1.15) * (1 if q else .8); g = (int(x // 12), int(y // 12)); near = [p for i in (-1, 0, 1) for j in (-1, 0, 1) for p in cell.get((g[0] + i, g[1] + j), [])]
        if any(math.hypot(x - a, y - b) < (R + c) * .74 for a, b, c in near): continue
        if L.at(L.out, x, y) < R * .7: continue
        cell.setdefault(g, []).append((x, y, R)); put.append((x, y, R))
    q = np.float32(put).reshape(-1, 3); crowns(s, L, *q.T, [k.get('trees', [['#4f5a2c', '#7f8a3c', '#b3b255', '#dcd487'], ['#5e4a2a', '#94763a', '#c8a552', '#ead08a'], ['#4a5a3a', '#6f8450', '#9db06c', '#ccd293']])], k.get('conifer', 0.)); L.trees = q
def bodies(s, L, which, k=.6):
    """the shadows of houses on the ground, as long as each is high"""
    m = np.zeros((L.H, L.W), np.uint8); px = lambda g: np.round((np.float32(g) + PAD) * K * 16).astype(np.int32); f = L.look.get('sun', .75)
    for b in which:
        h = float(np.clip(b['h'] if b['h'] > 5 else 8, 5, 60)) * L.k * f; h = max(h, 1.4); n = max(2, int(h / 1.5) + 1)
        for t in np.linspace(.2, 1, n): cv2.fillPoly(m, [px(g + SH * h * t) for g in b['q'][:1]], 255, cv2.LINE_AA, 4)
    s.shadow(L.shape(m > 100), 0, 1.1, k, (.27, .32, .5))
def roofs(s, L, which=None, only=None):
    """roofs as stitched slopes: threads run from the ridge to the eaves, one slope in the light, one in the shade; wide halls lie flat"""
    k = L.look; r = np.random.default_rng(5); A = [[] for _ in range(9)]; pal = k['roofs']; wt = np.float32([p[1] for p in pal]); wt /= wt.sum(); cols = [p[0] for p in pal]; flatc = k.get('flat', ['#a79f98', '#c5bcb0', '#e2d8c8']); L.win = []; tops = []
    def add(p0, p1, w, c, bow=None):
        n = len(p0); A[0].append(p0); A[1].append((p0 + p1) / 2); A[2].append(p1); A[3].append(np.broadcast_to(w, (n,))); A[4].append(np.clip(c * (1 + r.normal(0, .05, n))[:, None], 0, 1))
    todo = which if which is not None else L.b
    if todo: s._under(Shape([z for b in todo for z in b['q']]), lambda x, y: np.broadcast_to(rgb(cols[0][0]) * .8, (np.size(x), 3)), .8)
    for b in todo:
        q = b['q'][0]; c, (lu, lv), ang = cv2.minAreaRect(q); c = P(*c); t = math.radians(ang); u, v = P(math.cos(t), math.sin(t)), P(-math.sin(t), math.cos(t))
        if lv > lu: u, v, lu, lv = v, -u, lv, lu
        g = b['roof'] if 'roof' in b else cols[r.choice(len(cols), p=wt)] if not callable(k.get('paint')) else k['paint'](b, r) or cols[r.choice(len(cols), p=wt)]; g = [rgb(z) for z in g]; f = b['a'] + sum(cv2.contourArea(z) for z in b['q'][1:]); near = f / max(lu * lv, .1); w = float(np.clip(lv * .15, .5, 1.05)); deep = lv / L.k
        shade = lambda d: float(np.clip(.52 - float(d @ SH) * .46, 0, 1)); warm = float(r.normal(0, .06))
        if b.get('flat', len(b['q']) == 1 and (deep > k.get('hall', 24) and near > .6)):
            fc = b.get('roof', flatc); s.area(b['q'], lambda x, y, z=float(r.uniform(.3, .75)): ramp(fc, np.clip(z + (drift(x / 9, y / 9) - .5) * .5, 0, 1)), math.degrees(math.atan2(u[1], u[0])), 'long', 1., 9, vary=.03, wild=.02, sheen=.2, shadow=.2, twist=-.5, under=.95)
            for z in b['q']: e = np.vstack([z, z[:1]]); s.line(e, .95, mix(rgb(fc[-1] if not callable(fc) else '#ffffff'), '#fff6e2', .4), shadow=.4)
            if b['m2'] > 900 and 'roof' not in b:
                for _ in range(int(min(6, b['m2'] / 900))): e = c + u * r.uniform(-.32, .32) * lu + v * r.uniform(-.3, .3) * lv; s.area(place(box(-1.7, -1.1, 3.4, 2.2), *e, ang), mix(rgb(fc[0]), '#4a5560', .5), ang, 'satin', .6, pad=.5) if cv2.pointPolygonTest(q, (float(e[0]), float(e[1])), False) > 3 else 0
            continue
        if near > .80 and len(b['q']) == 1 and lv > .8:
            lu, lv = lu * math.sqrt(near) * .99, lv * math.sqrt(near) * .99; n = max(2, int(lu / (w * .82))); t = (np.arange(n) + .5) / n * lu - lu / 2; parts = max(1, int(round(lv / 2 / 5.5)))
            for z in (1, -1):
                h = shade(v * z); 
                for j in range(parts): a0, a1 = lv / 2 * z * j / parts, lv / 2 * z * (j + 1.12 if j < parts - 1 else j + 1) / parts; j0, j1 = r.normal(0, .18, n) * (j > 0), r.normal(0, .12, n); add(c + u * t[:, None] + v * (a0 + j0)[:, None], c + u * t[:, None] + v * (a1 + j1)[:, None], w, ramp(g, np.clip(h + warm + r.normal(0, .07, n) - .10 * j / parts, 0, 1)))
            tops.append((c - u * lu / 2, c + u * lu / 2, w, ramp(g, np.float32([1.]))[0])); m = max(1, int(lu * lv / 26))
            for _ in range(m): z = r.choice([-1, 1]); L.win.append((*(c + u * r.uniform(-.4, .4) * lu + v * z * lv * r.uniform(.24, .38)), *(u * .8)))
            continue
        for ring in b['q']:                                                                # wings round a yard, corners, odd plans: each edge has its slope
            e0, e1 = ring, np.roll(ring, -1, 0); ln = np.hypot(*(e1 - e0).T)
            for a, d, l in zip(e0, e1, ln):
                if l < .5: continue
                n = max(1, int(l / (w * .85))); t = (np.arange(n) + .5) / n; p = a + (d - a) * t[:, None]; dr = (d - a) / l; nr = P(-dr[1], dr[0]); o = p + nr * .7
                if (L.at(L.lab, o[:, 0], o[:, 1]) > 0).mean() < (L.at(L.lab, *(p - nr * .7).T) > 0).mean(): nr = -nr
                top = np.zeros(n); live = np.ones(n, bool)
                for z in np.arange(.5, 9.5, .5): e = L.at(L.in_, *(p + nr * z).T); live &= e > z * .80 - .5; top = np.where(live, z, top)
                j = top > .4
                if j.any(): p, z = p[j], (top[j] + r.normal(.1, .2, j.sum()))[:, None]; add(p + nr * z, p, w, ramp(g, np.clip(shade(-nr) + warm + r.normal(0, .07, len(p)), 0, 1))); L.win += [(*(p[i] + nr * z[i] * .45), *(dr * .8)) for i in range(0, len(p), 9)]
    if A[0]:
        p0, pm, p1, w, c = [np.concatenate(z) for z in A[:5]]; 0
        o = np.argsort(pm[:, 1], kind='stable'); s.many(*p0[o].T, *pm[o].T, *p1[o].T, w[o], c[o], shadow=.4, arch=.35, sheen=.36)
        for a, b, w, c in tops: s.one(*a, *b, w * .9, c, shadow=.45)
    q = np.float32(L.win).reshape(-1, 4); return q
def windows(s, q, share, seed=3):
    """lamplight in the roof windows"""
    r = np.random.default_rng(seed); q = q[r.random(len(q)) < share]; n = len(q); c = np.stack([rgb(('#ffd98a', '#ffc25e', '#ffe9b8', '#ffab4a')[i]) for i in r.integers(0, 4, n)]) if n else np.zeros((0, 3)); x, y, a, b = q.T
    if n: s.many(x - a, y - b, x, y, x + a, y + b, 1.25, c, raw=True, shadow=.2, sheen=.1)
    return q
def spire(s, x, y, R, colours, high=30, turn=0, sides=4, shadow=True):
    """a church tower or a dome from above: facets that meet in the middle, a long shadow"""
    if shadow: s.shadow(np.vstack([cv2.convexHull(np.float32(np.vstack([ellipse(x, y, R, R, turn, 8), [P(x, y) + SH * high]])))[:, 0]]), 0, 1.1, .6, (.25, .3, .5))
    a = np.linspace(0, 2 * PI, sides, endpoint=False) + math.radians(turn) + PI / sides
    for i in range(sides): p, q = P(x + math.cos(a[i]) * R, y + math.sin(a[i]) * R), P(x + math.cos(a[(i + 1) % sides]) * R, y + math.sin(a[(i + 1) % sides]) * R); m = (p + q) / 2 - P(x, y); m /= np.hypot(*m); t = float(np.clip(.5 - m @ SH * .48, 0, 1)); n = max(3, int(np.hypot(*(q - p)) / .8)); f = spread(np.float32([p, q]), n); s.many(*f.T, *((f + P(x, y)) / 2).T, np.full(n, x), np.full(n, y), .95, ramp(colours, np.full(n, t)), shadow=.4)
    s.knots([x], [y], max(.8, R * .16), '#f2d98a')
def moonlight(s, L, avoid):
    """the moon in the water: a round of pale threads, broken by the current, and its road"""
    d = np.where(L.low, 0, L.dw).copy(); yy, xx = np.mgrid[0:L.H, 0:L.W] / K - PAD; d[(np.hypot(xx - avoid[0], yy - avoid[1]) < avoid[2] * .9) | (xx < 26) | (xx > W - 26) | (yy < 22) | (yy > 470) | (L.busy > 0)] = 0; j = np.argmax(np.minimum(d, 30) - .015 * np.hypot(xx - 240, yy - 220)); y, x = np.unravel_index(j, d.shape); R = float(np.clip(d[y, x] * .55, 2.6, 13)); x, y = x / K - PAD, y / K - PAD; r = np.random.default_rng(4)
    for q in np.arange(-R, R, 1.25): h = math.sqrt(max(0, R * R - q * q)); o = r.normal(0, R * .05); s.one(x - h + o, y + q, x + h + o, y + q + r.normal(0, .15), 1.35, mix('#fff6d6', '#e9d9a8', float(r.uniform(0, 1))), raw=True, shadow=.1, sheen=.2)
    n = 240; f = np.abs(r.normal(0, 1, n)); X, Y = x + r.normal(0, .5, n) * R * (1 + f), y + r.normal(0, 1, n) * R * 2.6; l = R * r.uniform(.1, .42, n) * np.exp(-f * .3); o = (L.at(L.dw, X - l, Y) > 2) & (L.at(L.dw, X + l, Y) > 2) & (np.hypot(X - x, Y - y) > R * 1.05) & (Y < 478) & (L.at(L.busy, X, Y) == 0); X, Y, l, f = X[o], Y[o], l[o], f[o]; s.many(X - l, Y, X, Y + .2, X + l, Y, .9, mix(np.broadcast_to(rgb('#f3e3b4'), (len(X), 3)), np.broadcast_to(rgb('#6f8fc0'), (len(X), 3)), np.clip(f * .45, 0, .85)), raw=True, shadow=0, alpha=.85)

def finish(s, L, out):
    """the lowest eighth: the bare field of one colour, and the ragged end of the sewing on nothing"""
    r = np.random.default_rng(21); yy, xx = np.mgrid[0:L.H, 0:L.W].astype(np.float32) / K - PAD; col = lambda x, y: tone(L, x, np.maximum(y, 520.)); s.area(L.shape(L.low), col, lambda x, y: L.look.get('lie', 12) * .4 + 14 * (drift(x / 70 + 8, y / 40) - .5), 'long', 1.1, 10, vary=.025, wild=.06, sheen=.24, arch=.25, shadow=.17, twist=-.35, under=.92)
    n = 900; x = r.uniform(-4, W + 4, n); y = L.end(x) + r.normal(-3, 3.5, n); l = r.uniform(3, 8, n); a = np.radians(r.normal(6, 9, n)); s.many(x - np.cos(a) * l, y - np.sin(a) * l, x, y, x + np.cos(a) * l, y + np.sin(a) * l, 1.05, col(x, y), shadow=.35)
    ye = lambda x: 545 + (drift(x / 70 + 1, x * 0 + L.la * 3) - .5) * 16 + (drift(x / 15, x * 0 + L.la) - .5) * 7; q = s.px * 2; m = np.zeros((int(HH * q), int(W * q)), np.uint8); X = np.arange(m.shape[1]) / q; Y = np.arange(m.shape[0]) / q; m[Y[:, None] < ye(X)[None] - 1] = 255
    n = 1000; x = r.uniform(-4, W + 4, n); y = ye(x) + r.normal(-1.4, 2.4, n); l = r.uniform(2.5, 8, n); a = np.radians(r.normal(3, 9, n)); w = r.uniform(.95, 1.2, n); x0, y0, x1, y1 = x - np.cos(a) * l, y - np.sin(a) * l, x + np.cos(a) * l, y + np.sin(a) * l; s.many(x0, y0, x, y, x1, y1, w, col(x, y), shadow=.3); f = lambda v: int(round(v * q * 16))
    for i in range(n): cv2.line(m, (f(x0[i]), f(y0[i])), (f(x1[i]), f(y1[i])), 255, max(1, int(round(w[i] * q * .84))), cv2.LINE_AA, 4)
    pic = s.picture(); pic = np.clip(pic * np.float32(L.look.get('cast', (1, 1, 1))), 0, 255).astype(np.uint8); m = cv2.resize(m, (pic.shape[1], pic.shape[0]), interpolation=cv2.INTER_AREA); from PIL import Image; im = Image.fromarray(np.dstack([pic, m]))
    if s.want: im = im.resize(s.want, Image.LANCZOS) if im.size != s.want else im
    im.save(out); print(out, im.size, s.count, 'stitches', round(time.time() - s.t0, 1), 's', flush=True)

def sew(id, px=1., night=False, out=None):
    from looks import LOOKS; from things import THING
    k = LOOKS[id]; L = Town(id, k); s = Night(W, HH, px=px, seed=4, cloth=k['ground'][1], light=SUN, night=night); s.want = (1520, 1800) if px > 3 else None; L.busy = np.zeros((L.H, L.W), np.uint8)
    f = k['thing']; tx, ty, tr = f[1], f[2], f[3]; r = np.random.default_rng(9)
    if night:
        w = np.float32([(*(b['mid'] + (b['q'][0][i] - b['mid']) * 1.05),) for b in L.b for i in range(0, len(b['q'][0]), 4) if r.random() < .5]).reshape(-1, 2); lamps = [spread(p, max(2, int(length(p) / 26)))[:-1] for p, c, _ in L.lines + L.span if c in ('primary', 'secondary', 'tertiary', 'minor', 'pedestrian') and length(p) > 12]; q = np.vstack(lamps) if lamps else np.zeros((0, 2)); q = q[(q[:, 1] < L.end(q[:, 0]) - 10)]; lights(s, L, w.T, q.T, (tx, ty, tr))
    stream(s, L); q = k.get('bank', 'quay') == 'quay'; s.shadow(L.shape(L.land), 6 if q else 4, 2.6, .62, (.30, .36, .55)); s.shadow(L.shape(L.land), 2, 1.3, .5, (.3, .33, .5)); ground(s, L); banks(s, L); streets(s, L); rails(s, L); bridges(s, L)
    if k.get('early'): THING[k['early'][0]](s, L, *k['early'][1:])
    low = [b for b in L.b if b['h'] < k.get('tall_from', 27)]; high = [b for b in L.b if b['h'] >= k.get('tall_from', 27)]; bodies(s, L, L.b); forest(s, L); q = [roofs(s, L, low)] if low else []
    if high: bodies(s, L, high, .5); q.append(roofs(s, L, high))
    for la, lo, R, c, h, *z in k.get('spires', []): spire(s, *(L.xy(la, lo) if la > 30 else (la * 1., lo)), R, c, h, *(z or [0]))
    if night: windows(s, np.vstack(q), k.get('lit', .55)); q = q; c = np.vstack(lamps) if lamps else np.zeros((0, 2)); c = c[c[:, 1] < L.end(c[:, 0]) - 10]; s.knots(*c.T, .85, '#ffe7b0', raw=True) if len(c) else 0
    if night: moonlight(s, L, (tx, ty, tr))
    for g in [f] + k.get('more', []): THING[g[0]](s, L, *g[1:])
    finish(s, L, out or f'/tmp/nora/towns/tries/{id}{"-night" if night else ""}.png')
if __name__ == '__main__':
    a = sys.argv; px = float(a[2]) if len(a) > 2 else 1.
    for i in (a[1].split(',') if a[1] != 'all' else AT): sew(i, px, len(a) > 3 and a[3] == '1', (a[4] % i) if len(a) > 4 else None)
