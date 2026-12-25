#!/usr/bin/env python3
"""geo.py phone|desk: true coast, heights, depths, woods, rivers, lakes and the railway from Bremen, at two pixels to a point with 14 points to spare; into data/<name>.npz and .json"""
import sys, json, math, heapq, collections
import numpy as np
LOOK = 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/Claude-Brain/kits/look'
sys.path.insert(0, LOOK); import map as M
D = '/tmp/nora/views/data/'; PAD = 14; Q = 2
def jobs():
    w = json.load(open('TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/words.json')); return {k: (v['at'], v['worth']) for k, v in w.items()}
SIZE = {'phone': (390, 844), 'desk': (1440, 900)}
def projection(name):
    """k points a metre, where the middle of the projection stands: Edinburgh and Berlin 26 points from the sides of the phone; on the desk Trondheim under the title, Leipzig over the lower edge"""
    lat0, lon0 = 57., 6.; P = np.array([a for a, _ in jobs().values()]); x, y = M.forward(P[:, 0], P[:, 1], lat0, lon0)
    if name == 'phone': k = (390 - 52) / (x.max() - x.min()); x0 = 26 - x.min() * k; y0 = 158 + y.max() * k
    else: k = (786 - 146) / (y.max() - y.min()); y0 = 146 + y.max() * k; x0 = 850 - (x.max() + x.min()) / 2 * k
    return dict(lat0=lat0, lon0=lon0, x0=float(x0), y0=float(y0), k=float(k), R=M.R)
def frame(name):
    p = projection(name); w, h = SIZE[name]; f = M.Frame('50,-3 to 63,14', dict(size=[int((w + 2 * PAD) * Q), int((h + 2 * PAD) * Q)], room=[0, 0, 0, 0], px=Q, places=None)) if False else object.__new__(M.Frame)
    f.w, f.h = (w + 2 * PAD) * Q, (h + 2 * PAD) * Q; f.places = []; f.lat0, f.lon0 = p['lat0'], p['lon0']; f.m = 1 / p['k'] / Q; f.x0, f.y0 = (p['x0'] + PAD) * Q, (p['y0'] + PAD) * Q; f.km = f.m * f.w / 1000; f.u = 1.2 * Q
    yy, xx = np.mgrid[0:f.h, 0:f.w]; lat, lon = M.inverse((xx + .5 - f.x0) * f.m, (f.y0 - yy - .5) * f.m, f.lat0, f.lon0); f.mx, f.my = (a.astype(np.float64) for a in M.merc(lat, lon)); f.lat = float(np.median(np.abs(lat[::20, ::20]))); return f, p, lat, lon
def rail():
    """shortest ways on the true railways (Natural Earth) from Bremen to every town; the great belt, the Sound and the Channel are crossed where the trains cross them"""
    g = collections.defaultdict(dict); key = lambda c: (round(c[0], 3), round(c[1], 3)); km = lambda a, b: math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1]) * 111.2; ends = []
    for q in json.load(open(D + 'ne_10m_railroads.geojson'))['features']:
        ge = q['geometry']
        if ge is None: continue
        for l in ([ge['coordinates']] if ge['type'] == 'LineString' else ge['coordinates']):
            if any((8 < (a[0] + b[0]) / 2 < 10 and 57.62 < (a[1] + b[1]) / 2 < 58.05) or (11.22 < (a[0] + b[0]) / 2 < 11.36 and 54.51 < (a[1] + b[1]) / 2 < 54.64) for a, b in zip(l[:-1], l[1:])): continue      # ferries, no trains: Hirtshals to Kristiansand, Puttgarden to Rødby
            if not (-7 < l[0][0] < 21 and 47.5 < l[0][1] < 65.5): continue
            for a, b in zip(l[:-1], l[1:]):
                a, b = key(a), key(b)
                if a != b: g[a][b] = g[b][a] = km(a, b)
            ends += [key(l[0]), key(l[-1])]
    N = list(g); A = np.array(N); from_ = lambda c, r: [N[i] for i in np.flatnonzero((abs(A[:, 0] - c[0]) < r * 2) & (abs(A[:, 1] - c[1]) < r)) if N[i] != c]
    for e in set(ends):                                      # pieces that end a little beside one another are one line
        for n in from_(e, .02):
            d = km(e, n)
            if d < 2 and n not in g[e]: g[e][n] = g[n][e] = d * 2.5
    for a, b in (((1.166, 51.095), (1.81, 50.925)), ((10.77, 55.31), (11.12, 55.35)), ((12.61, 55.63), (12.95, 55.565))):          # Eurotunnel, Great Belt, Oresund
        c = [N[int(np.argmin([km(n, q) for n in N]))] for q in (a, b)]; g[c[0]][c[1]] = g[c[1]][c[0]] = km(*c)
    near = lambda la, lo: N[int(np.argmin(np.hypot((A[:, 0] - lo) * math.cos(math.radians(la)), A[:, 1] - la)))]
    s = near(53.083, 8.813); dist, prev, h = {s: 0}, {}, [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist[u]: continue
        for v, l in g[u].items():
            if d + l < dist.get(v, 1e9): dist[v] = d + l; prev[v] = u; heapq.heappush(h, (d + l, v))
    seen, out, kms = {s}, [], {}
    for k, (at, _) in sorted(jobs().items(), key=lambda t: -dist.get(near(*t[1][0]), 0)):
        n = near(*at); kms[k] = (round(dist.get(n, -1)), round(km(n, (at[1], at[0])), 1)); l = [n]
        while n in prev and n not in seen: seen.add(n); n = prev[n]; l.append(n)
        if len(l) > 1: out.append(l)
    return out, kms
if __name__ == '__main__':
    r, kms = rail(); print(kms); json.dump(dict(lines=r, km=kms), open(D + 'rail.json', 'w'))
    for name in sys.argv[1:]:
        f, p, lat, lon = frame(name); L = M.Land(f); L.o = dict(rivers=1.4); P = {k: [round(v / Q - PAD, 1) for v in f.px(*a)] for k, (a, _) in jobs().items()}
        print(name, p, f.km, P); np.savez_compressed(D + name + '.npz', high=L.high, sea=L.sea, lake=L.lake, wood=L.cover('wood'), ice=L.cover('ice'), lat=lat[::4, ::4].astype(np.float32), lon=lon[::4, ::4].astype(np.float32))
        rv = [(np.round(q / Q - PAD, 2).tolist(), np.round(w, 2).tolist()) for q, w in L.rivers()]; json.dump(dict(point=p, at=P, rivers=rv), open(D + name + '.json', 'w')); print('rivers', len(rv), 'wood', L.cover('wood').mean())
        import cv2; cv2.imwrite(f'/tmp/nora/views/tries/geo-{name}.png', np.dstack([L.sea * 200, L.cover('wood') * 255, np.clip(L.high / 8, 0, 255)]).astype(np.uint8)[::2, ::2])
