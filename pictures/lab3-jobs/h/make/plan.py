"""The true ground between the Kammerslusen and Ribe, from OpenStreetMap by OpenFreeMap: metres east and north of the sluice."""
import sys, math, json, os
sys.path.insert(0, os.environ.get('LOOK', 'WORK/wt-studio/kits/look'))
import numpy as np
import map as M
LAT, LON = 55.3390, 8.6720
def tiles(s, w, n, e, z=14):
    k = 2 ** z
    ty = lambda la: int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * k)
    return [(x, y) for x in range(int((w + 180) / 360 * k), int((e + 180) / 360 * k) + 1) for y in range(ty(n), ty(s) + 1)]
def fetch(s=55.29, w=8.62, n=55.37, e=8.80, z=14):
    url, k, out = M.vector_url(), 2 ** z, []
    for x, y in tiles(s, w, n, e):
        b = M.get(url.format(z=z, x=x, y=y), f'vector/{z}/{x}/{y}.pbf')
        for name, things in (M.decode(b, {q.encode() for q in ('water', 'waterway', 'landcover', 'transportation', 'building', 'landuse', 'place', 'poi', 'water_name')}) if b else {}).items():
            for tags, kind, lines in things:
                for l in lines:
                    lon = (x + l[:, 0]) / k * 360 - 180
                    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (y + l[:, 1]) / k))))
                    out.append((name, tags, kind, np.stack([(lon - LON) * 111320 * math.cos(math.radians(LAT)), (lat - LAT) * 110574], 1)))
    return out
if __name__ == '__main__':
    import pickle
    d = fetch(); pickle.dump(d, open('make/plan.pkl', 'wb'))
    from PIL import Image, ImageDraw
    from collections import Counter
    print(Counter((n, t.get('class')) for n, t, k, l in d))
    print({t.get('name') for n, t, k, l in d if n in ('place', 'water_name', 'waterway', 'poi')})
    im = Image.new('RGB', (1500, 1100), 'white'); g = ImageDraw.Draw(im); f = lambda p: [(300 + x * .16, 550 - y * .16) for x, y in p]
    for n, t, k, l in d:
        c = t.get('class')
        if n == 'landcover' and k == 3: g.polygon(f(l), fill={'wetland': '#bcd9b8', 'wood': '#7fa070'}.get(c, '#eef0d8'))
    for n, t, k, l in d:
        c = t.get('class')
        if n == 'water' and k == 3: g.polygon(f(l), fill='#6aa')
        if n == 'waterway' and k == 2: g.line(f(l), fill='#28c')
        if n == 'transportation' and k == 2: g.line(f(l), fill='red' if c == 'rail' else '#bbb', width=2 if c == 'rail' else 1)
        if n == 'building' and k == 3: g.polygon(f(l), fill='#000')
    im.save('ref/plan.png')
