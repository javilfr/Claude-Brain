#!/usr/bin/env python3
"""Draws any region of the earth as something made by hand: cut from card, shaded like a Swiss sheet, printed in a few inks, engraved in copper.
For the opening of an app about a journey, a shop with customers, jobs, birds, weather: a map one would hang on a wall, true to the metre.

  python3 map.py "<region>" <out folder> [json]
  python3 map.py "49.5,-3 to 63,22" img '{"size":[1170,1500],"hand":"card"}'                         two corners, latitude first
  python3 map.py "Bremen 53.08,8.80; Bergen 60.39,5.32; Aarhus 56.16,10.20" img '{"hand":"print"}'   the region that holds these places
  python3 map.py "Bern 46.95,7.44" img '{"wide":80,"hand":"relief"}'                                 one place and the kilometres across the picture

writes map.png and map.json. The json may also be a file. Needs Python 3 with numpy, scipy and Pillow. A phone picture takes 5 to 15 seconds of
computing, a wide one for a computer (2880 x 1800) about three times that, and the first time some seconds more to fetch the land. What was
fetched is kept in ~/.cache/map and never asked for again.
Try first, all in one call, then draw what you chose:
  try       [{"hand":"card"},{"hand":"relief"},{"hand":"card","land":["#e9d9b8","#fff6e0"],"sea":["#9fc6c0","#2c5f66"]}]   up to eight, small, numbered on one
            sheet, try.png. Two or three times smaller than the picture: judge the choice on it, not the fineness of the lines
  views     {"phone":{},"desk":{"size":[2880,1800],"room":[0,0,0,0.3]},"south":{"region":"36,-6 to 44,4"}}   each in full in a folder of its own
            what stands beside "try" or "views" holds for all of them

  hand      card      stacked sheets under one lamp, land in white along true heights, sea in blue along true depths. The best one for pins
            relief    the Swiss manner: light from the north-west, tones by height, rock, ice, woods, lakes. For walks and mountains; also for whole countries
            print     a poster in five flat inks: hills by carved strokes, water lines along the coast, woods as marks. Best where there is a coast
            antique   a copperplate: hachures down the slope, the steeper the blacker, water lining, thin colour along the borders
  size      [1170,1500]   pixels of the picture; the region lies whole in it, and what is beside it fills the rest
  px        pixels for one point of the screen: 3 on a phone picture, 2 on a wide one. All lines, sheets and smoothing go by it
  room      [0,0,0,0]     shares of the picture above, right, below and left of the region, kept for words: [0.3,0,0,0] leaves the upper third
  wide      kilometres across the picture instead of what the region needs, round its middle
  places    [{"name":"Studio","at":[53.08,8.80]}]    more places for map.json; those in the call are there already. None is drawn: pins are the page's
  rivers    1             0 none, 0.5 only the great ones, 2 more       borders true       roads false   main roads, in "relief" only
  land      colours of the land, from low to high: card and relief a list of two or more, print and antique one: ["#efe4c9"]
  sea       colours of the sea, from the shore down: card and relief a list, print [sea, its lines], antique [wash]
  water     lakes and rivers (card, relief), the wash of lakes (antique)
  wood      a colour. card: false by default, "#7fa36a" glues the woods on as thin green sheets (up to about 300 km); the others: false leaves them out
  town      a colour, the same way: built-up land (not in print)
  ink       the dark ink of print and antique              paper 1      how much one sees of the paper's fibre, 0 none
  thick     1             card: thickness of the sheets; relief, print, antique: how high the hills are raised
  calm      1             card: how broadly the knife goes; 2 for few large forms, 0.6 for many small ones
  steps     [100,300,800] card: the heights of the land's sheets in metres, chosen by itself otherwise; sheets 5  how many at most
  depths    [30,80,200]   card: the depths of the sea's sheets in metres
  frame     false         antique: true draws a frame with bars that change with the degrees; words and pins stay 12 points inside it

map.json: "point" and "js", a tiny function as text. In a page:  const point = new Function(json.js + ';return point')();
  const [x, y] = point(json.point, lat, lon);      in Python:  import map; map.point(json['point'], lat, lon)      both in pixels of map.png
  places    name, lat, lon, x, y, inside; metres, land (or sea), up: how high the sheet lies there, in pixels
  light     from: where the lamp stands, degrees clockwise from the upper edge; shadow [dx, dy]: how far a shadow falls for each pixel of height;
            soft: its blur for each pixel. The head of a pin 40 pixels above the card throws its shadow at x + 40·dx, y + 40·dy, blurred by 40·soft
  sheets    card: each sheet from below, the metres it begins at, its height in pixels, its colour      inks  print: the colours, for the page's own words
  free      calm boxes for words, the best first: x, y, w, h, on sea or land, calm (false: a faint line runs through), colour, words light or dark
  km        width and height of the piece of the earth
  credit    has to stand somewhere in the app

The projection is Lambert's azimuthal equal-area one with its centre in the region: a northern country keeps its shape and its size beside a southern one,
and north is up in the middle; toward the sides of a wide map the meridians lean. It bends by about one part in a hundred at the rim of 4,000 km.
From about 20 km to 6,000 km across, over the sea, on both hemispheres and across the date line.
What it cannot do: names (the page sets them, in its own type), pins, houses and streets (town.js does those), the poles beyond 85 degrees, a whole
globe. The depth of the sea is known to a kilometre or two, so in a bay on a small map the sheets of the sea are broad guesses. Rivers are chosen by their length in
the picture, and islands and lakes smaller than a few points are left out in card and print: check that a place that matters is still on land.
Straight tidal coasts, reservoirs and new harbours are as OpenStreetMap has them.

It asks two public services for tiles of that region and for nothing else: Terrain Tiles on AWS (heights and depths) and OpenFreeMap (coasts, waters, borders,
woods). No name goes with it: the names in the call stay on this computer.
"""
import io
import json
import math
import os
import pickle
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hands'))
import need
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

R = 6371008.8                      # metres, the earth as a ball
KEEP = os.path.expanduser('~/.cache/map')
HEIGHTS = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
VECTORS = 'https://tiles.openfreemap.org/planet'
CREDIT = '© OpenStreetMap contributors, OpenMapTiles, OpenFreeMap; heights: Terrain Tiles (Mapzen/AWS: SRTM, GMTED2010, ETOPO1 and others)'
F = np.float32


class Plain(Exception):
    """Something the caller can put right; said without a traceback."""


# ---------------------------------------------------------------- fetching: what was asked once is never asked again

def get(url, path):
    p = os.path.join(KEEP, path)
    if os.path.exists(p):
        return open(p, 'rb').read()
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'map-drawing-tool'}), timeout=30) as r:
                d = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (404, 403, 204):
                d = b''
                break
            err = e
        except Exception as e:
            err = e
        if i == 3:
            raise Plain(f'{url} did not answer ({err}). Try again: what has come is kept.')
        time.sleep(1.5 * (i + 1))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    half = f'{p}.{os.getpid()}.{time.time_ns()}'
    with open(half, 'wb') as f:
        f.write(d)
    os.replace(half, p)
    return d


def vector_url():
    p = os.path.join(KEEP, 'planet.json')
    if os.path.exists(p) and time.time() - os.path.getmtime(p) > 6 * 86400:
        os.remove(p)
    return json.loads(get(VECTORS, 'planet.json'))['tiles'][0]


# ---------------------------------------------------------------- where things lie: Lambert's azimuthal equal-area projection, its centre in the region

def forward(lat, lon, lat0, lon0):
    a, l, a0 = np.radians(lat), np.radians(np.asarray(lon, float) - lon0), math.radians(lat0)
    c = np.cos(a) * np.cos(l)
    k = R * np.sqrt(2 / np.maximum(1e-9, 1 + math.sin(a0) * np.sin(a) + math.cos(a0) * c))
    return k * np.cos(a) * np.sin(l), k * (math.cos(a0) * np.sin(a) - math.sin(a0) * c)


def inverse(x, y, lat0, lon0):
    a0 = math.radians(lat0)
    r = np.hypot(x, y)
    c = 2 * np.arcsin(np.clip(r / (2 * R), 0, 1))
    s, k = np.sin(c), np.maximum(r, 1e-9)
    lat = np.arcsin(np.clip(np.cos(c) * math.sin(a0) + y * s * math.cos(a0) / k, -1, 1))
    lon = np.arctan2(x * s, k * math.cos(a0) * np.cos(c) - y * math.sin(a0) * s)
    return np.degrees(lat), np.degrees(lon) + lon0


def point(m, lat, lon):
    """Pixel of a place on the picture; m is map.json["point"]. The same function for a page stands in map.json["js"]."""
    x, y = forward(lat, lon, m['lat0'], m['lon0'])
    return float(m['x0'] + x * m['k']), float(m['y0'] - y * m['k'])


JS = ('function point(m,lat,lon){const r=Math.PI/180,a=lat*r,l=(lon-m.lon0)*r,b=m.lat0*r,c=Math.cos(a)*Math.cos(l),'
      'k=m.k*m.R*Math.sqrt(2/(1+Math.sin(b)*Math.sin(a)+Math.cos(b)*c));'
      'return[m.x0+k*Math.cos(a)*Math.sin(l),m.y0-k*(Math.cos(b)*Math.sin(a)-Math.sin(b)*c)]}')


def merc(lat, lon):
    lat = np.clip(lat, -85.05, 85.05)
    return (np.asarray(lon) + 180) / 360, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2


def numbers(s):
    return [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', s)]


def read_region(text):
    """'lat,lon to lat,lon', or 'Name lat,lon; Name lat,lon', or a list of places -> corners or None, places"""
    if isinstance(text, dict):
        text = '; '.join(f'{k} {v[0]},{v[1]}' for k, v in text.items())
    if re.search(r'\d\s+to\s+-?\d', text):
        n = numbers(text)
        if len(n) != 4:
            raise Plain(f'I cannot read the region "{text}": two corners look like "49.5,-3 to 63,22" (latitude first)')
        s, no = sorted((n[0], n[2]))
        if max(abs(s), abs(no)) > 90:
            raise Plain(f'A latitude in "{text}" is beyond 90 degrees: latitude comes first, then longitude')
        return (s, n[1], no, n[3] + (360 if n[3] < n[1] else 0)), []
    places = []
    for part in text.split(';'):
        m = re.match(r'^(.*?)\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$', part.strip())
        if part.strip() and not m:
            raise Plain(f'I cannot read "{part.strip()}": a place looks like "Bremen 53.08,8.80", several are parted by ;')
        if m:
            places.append({'name': m[1].strip(), 'lat': float(m[2]), 'lon': float(m[3])})
    if not places or max(abs(p['lat']) for p in places) > 90:
        raise Plain(f'I cannot read the region "{text}": latitude comes first, then longitude')
    return None, places


class Frame:
    """The piece of the earth and the picture it fills."""

    def __init__(self, region, o):
        self.w, self.h = o['size']
        box, self.places = read_region(region)
        self.places = self.places + read_places(o.get('places'))
        if box:
            self.lat0, self.lon0 = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            t = np.linspace(0, 1, 40)
            la = np.concatenate([box[0] + (box[2] - box[0]) * t, box[0] + (box[2] - box[0]) * t, t * 0 + box[0], t * 0 + box[2]])
            lo = np.concatenate([t * 0 + box[1], t * 0 + box[3], box[1] + (box[3] - box[1]) * t, box[1] + (box[3] - box[1]) * t])
            margin = 0
        else:
            la, lo = np.array([p['lat'] for p in self.places]), np.array([p['lon'] for p in self.places])
            if lo.max() - lo.min() > 180:
                lo = np.where(lo < 0, lo + 360, lo)
            self.lat0, self.lon0 = (la.min() + la.max()) / 2, (lo.min() + lo.max()) / 2
            margin = .16
        self.lat0, self.lon0 = round(float(self.lat0), 5), round(float(self.lon0), 5)
        x, y = forward(la, lo, self.lat0, self.lon0)
        t, r, b, l = o['room']                      # shares of the picture kept outside the region, for words
        w, h = self.w * (1 - l - r), self.h * (1 - t - b)
        m = max((x.max() - x.min()) * (1 + 2 * margin) / w, (y.max() - y.min()) * (1 + 2 * margin) / h, 1.0)
        if o.get('wide'):
            m = o['wide'] * 1000 / self.w
        elif not box and len(self.places) == 1:
            m = 60000 / self.w
        self.m = m                                 # metres for each pixel
        self.x0 = l * self.w + w / 2 - (x.max() + x.min()) / 2 / m
        self.y0 = t * self.h + h / 2 + (y.max() + y.min()) / 2 / m
        self.km = m * self.w / 1000
        self.u = 1.2 * o['px']                     # everything drawn is measured in this: about one point of the screen
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        lat, lon = inverse((xx + .5 - self.x0) * m, (self.y0 - yy - .5) * m, self.lat0, self.lon0)
        self.mx, self.my = (a.astype(np.float64) for a in merc(lat, lon))
        self.lat = float(np.median(np.abs(lat[::20, ::20])))

    def json(self):
        return {'lat0': self.lat0, 'lon0': self.lon0, 'x0': round(self.x0, 3), 'y0': round(self.y0, 3), 'k': 1 / self.m, 'R': R}

    def px(self, lat, lon):
        x, y = forward(lat, lon, self.lat0, self.lon0)
        return self.x0 + x / self.m, self.y0 - y / self.m

    def level(self, size):
        """the zoom whose tiles are at least `size` pixels wide on this picture, and no finer"""
        return math.log2(2 * math.pi * R * math.cos(math.radians(min(self.lat, 84))) / self.m / size)

    def tiles(self, z, rim=0):
        n, s = 2 ** z, max(1, min(self.w, self.h) // 60)
        at = np.ix_(np.r_[0:self.h:s, self.h - 1], np.r_[0:self.w:s, self.w - 1])
        tx, ty = self.mx[at] * n, self.my[at] * n
        got = set()
        for dx in (-rim, rim):
            for dy in (-rim, rim):
                got |= set(zip(np.floor(tx + dx).astype(int).ravel().tolist(), np.clip(np.floor(ty + dy), 0, n - 1).astype(int).ravel().tolist()))
        return sorted(got)


def read_places(p):
    out = []
    for q in p or []:
        at = q.get('at') or [q.get('lat'), q.get('lon')]
        out.append({'name': q.get('name', ''), 'lat': float(at[0]), 'lon': float(at[1])})
    return out


# ---------------------------------------------------------------- heights

def terrain(f, most=14):
    """metres for each pixel of the picture; the sea is negative"""
    z = max(0, min(most, math.ceil(f.level(256) - .45)))
    ts = f.tiles(z, .06)
    n = 2 ** z
    x0, y0 = min(t[0] for t in ts), min(t[1] for t in ts)
    big = np.zeros(((max(t[1] for t in ts) - y0 + 1) * 256, (max(t[0] for t in ts) - x0 + 1) * 256), F)

    def one(t):
        d = get(HEIGHTS.format(z=z, x=t[0] % n, y=t[1]), f'heights/{z}/{t[0] % n}/{t[1]}.png')
        if not d:
            return t, None
        a = np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(F)
        return t, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

    with ThreadPoolExecutor(16) as ex:
        for (x, y), a in ex.map(one, ts):
            if a is not None:
                big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
    k = 2 ** (f.level(256) - z)                    # picture pixels for each source pixel
    if k < .9:
        big = blur(big, .42 / k)
    return nd.map_coordinates(big, [f.my * n * 256 - y0 * 256 - .5, f.mx * n * 256 - x0 * 256 - .5], F, order=1 if k < 1.2 else 3, mode='nearest')


# ---------------------------------------------------------------- vector tiles

WANT = {b'water', b'waterway', b'landcover', b'landuse', b'boundary', b'transportation', b'mountain_peak'}


def fields(b):
    i, n = 0, len(b)
    while i < n:
        v = s = 0
        while True:
            c = b[i]
            i += 1
            v |= (c & 127) << s
            if c < 128:
                break
            s += 7
        w = v & 7
        if w == 0:
            x = s = 0
            while True:
                c = b[i]
                i += 1
                x |= (c & 127) << s
                if c < 128:
                    break
                s += 7
        elif w == 2:
            l = s = 0
            while True:
                c = b[i]
                i += 1
                l |= (c & 127) << s
                if c < 128:
                    break
                s += 7
            x = b[i:i + l]
            i += l
        else:
            l = 8 if w == 1 else 4
            x = b[i:i + l]
            i += l
        yield v >> 3, x


def varints(b):
    a = np.frombuffer(b, np.uint8)
    end = np.nonzero(a < 128)[0]
    start = np.concatenate([[0], end[:-1] + 1])
    v = np.zeros(len(end), np.int64)
    for k in range(int((end - start).max(initial=0)) + 1):
        at = start + k
        ok = at <= end
        v[ok] |= (a[at[ok]].astype(np.int64) & 127) << (7 * k)
    return v


def decode(b, want=WANT):
    if b[:2] == b'\x1f\x8b':
        import gzip
        b = gzip.decompress(b)
    out = {}
    for n, l in fields(b):
        if n != 3:
            continue
        name, size, keys, vals, raw = b'', 4096, [], [], []
        for k, x in fields(l):
            if k == 1:
                name = x
                if name not in want:
                    break
            elif k == 2:
                raw.append(x)
            elif k == 3:
                keys.append(x.decode())
            elif k == 4:
                for t, y in fields(x):
                    vals.append(y.decode('utf8', 'replace') if t == 1 else (y >> 1) ^ -(y & 1) if t == 6 else y)
            elif k == 5:
                size = x
        if name not in want:
            continue
        things = []
        for r in raw:
            tags, kind, geo = {}, 0, None
            for k, x in fields(r):
                if k == 2:
                    q = varints(x).tolist()
                    tags = {keys[q[i]]: vals[q[i + 1]] for i in range(0, len(q) - 1, 2)}
                elif k == 3:
                    kind = x
                elif k == 4:
                    geo = varints(x)
            if geo is None:
                continue
            z = (geo >> 1) ^ -(geo & 1)
            lines, i, at = [], 0, np.zeros(2)
            run = []
            while i < len(geo):
                c, m = int(geo[i]) & 7, int(geo[i]) >> 3
                i += 1
                if c == 7:
                    continue
                d = z[i:i + 2 * m].reshape(-1, 2)
                i += 2 * m
                p = at + np.cumsum(d, 0)
                if len(p):
                    at = p[-1]
                if c == 1:
                    if run:
                        lines.append(np.concatenate(run))
                    run = [p[-1:]] if kind != 1 else [p]
                else:
                    run.append(p)
            if run:
                lines.append(np.concatenate(run))
            things.append((tags, kind, [q / size for q in lines]))
        out[name.decode()] = things
    return out


def vectors(f):
    """layer -> list of (tags, kind, rings or lines in pixels of the picture); kind 1 points, 2 lines, 3 areas"""
    z = max(0, min(14, math.ceil(f.level(200 * f.u))))
    url, n = vector_url(), 2 ** z

    def one(t):
        return t, get(url.format(z=z, x=t[0] % n, y=t[1]), f'vector/{z}/{t[0] % n}/{t[1]}.pbf')

    got = {k.decode(): [] for k in WANT}
    with ThreadPoolExecutor(16) as ex:
        raw = list(ex.map(one, f.tiles(z)))
    for (tx, ty), b in raw:
        if not b:
            continue
        for name, things in decode(b).items():
            flat = [q for t in things for q in t[2]]
            if not flat:
                continue
            p = np.concatenate(flat)
            lon = (tx + p[:, 0]) / n * 360 - 180
            lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (ty + p[:, 1]) / n))))
            q = np.stack(f.px(lat, lon), 1)
            i = 0
            for tags, kind, lines in things:
                new = []
                for l in lines:
                    new.append(q[i:i + len(l)])
                    i += len(l)
                got[name].append((tags, kind, new))
    got['z'] = z
    more_rivers(f, got)
    return got


def more_rivers(f, v):
    """the coarse tiles know only the great rivers of the world: where they show next to none, the finer ones are asked"""
    if v['z'] not in (6, 7, 8):
        return
    long = sum(float(np.hypot(*np.diff(np.clip(l, 0, (f.w, f.h)), axis=0).T).sum()) for t, k, ls in v['waterway'] if k == 2 for l in ls)
    n, ts = 2 ** 9, f.tiles(9)
    if long > 2.2 * math.sqrt(f.w * f.h) or len(ts) > 260:
        return
    url, fine = vector_url(), {}
    with ThreadPoolExecutor(16) as ex:
        raw = list(ex.map(lambda t: get(url.format(z=9, x=t[0] % n, y=t[1]), f'vector/9/{t[0] % n}/{t[1]}.pbf'), ts))
    out = []
    for (tx, ty), b in zip(ts, raw):
        for tags, kind, lines in (decode(b, {b'waterway'}).get('waterway', []) if b else []):
            if kind == 2 and tags.get('class') == 'river':
                q = [np.stack(f.px(np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (ty + l[:, 1]) / n)))), (tx + l[:, 0]) / n * 360 - 180), 1) for l in lines]
                out.append((tags, kind, q))
    v['fine'], v['waterway'] = bool(out), out or v['waterway']


def ring_area(p):
    x, y = p[:, 0], p[:, 1]
    return float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


SS = 2                                             # areas and lines are drawn this much finer and then brought down


def down(im):
    return np.asarray(im.reduce(SS), F) / 255


def paint(f, things):
    """0..1, how much of each pixel the areas cover; holes are left open"""
    W, H = f.w * SS, f.h * SS
    im = Image.new('L', (W, H))
    d = ImageDraw.Draw(im)
    for _, kind, rings in things:
        if kind != 3:
            continue
        sets = []
        for r in rings:
            if len(r) < 3:
                continue
            if not sets or (ring_area(r) > 0) == sets[0][1]:
                sets.append(([r], ring_area(r) > 0))
            else:
                sets[-1][0].append(r)
        for s, _ in sets:
            lo, hi = np.floor(s[0].min(0) * SS).astype(int) - 1, np.ceil(s[0].max(0) * SS).astype(int) + 2
            if hi[0] < 0 or hi[1] < 0 or lo[0] > W or lo[1] > H:
                continue
            if len(s) == 1:
                d.polygon((s[0] * SS - .5).ravel().tolist(), fill=255)
                continue
            lo, hi = np.maximum(lo, 0), np.minimum(hi, (W, H))
            if (hi <= lo).any():
                continue
            t = Image.new('L', (int(hi[0] - lo[0]), int(hi[1] - lo[1])))
            e = ImageDraw.Draw(t)
            for i, r in enumerate(s):
                e.polygon((r * SS - .5 - lo).ravel().tolist(), fill=0 if i else 255)
            im.paste(255, (int(lo[0]), int(lo[1])), t)
    return down(im)


def seen(f, p, rim=0):
    return p[:, 0].max() > -rim and p[:, 1].max() > -rim and p[:, 0].min() < f.w + rim and p[:, 1].min() < f.h + rim


def join(lines, near=1.5):
    """lines that run on in the next tile become one"""
    lines = [l for l in lines if len(l) > 1]
    ends, used, out = {}, [False] * len(lines), []
    key = lambda p: (int(round(p[0] / near)), int(round(p[1] / near)))
    for i, l in enumerate(lines):
        ends.setdefault(key(l[0]), []).append((i, 0))
        ends.setdefault(key(l[-1]), []).append((i, 1))

    def onward(p, d):
        k = key(p)
        best = None
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for i, e in ends.get((k[0] + a, k[1] + b), []):
                    if used[i]:
                        continue
                    q = lines[i] if e == 0 else lines[i][::-1]
                    t = q[min(3, len(q) - 1)] - q[0]
                    s = float(np.dot(t, d)) / (np.hypot(*t) * np.hypot(*d) + 1e-9)
                    if s > -.3 and (best is None or s > best[0]):
                        best = (s, i, q)
        return best

    for i, l in enumerate(lines):
        if used[i]:
            continue
        used[i] = True
        for _ in range(2):
            while True:
                b = onward(l[-1], l[-1] - l[max(0, len(l) - 4)])
                if not b:
                    break
                used[b[1]] = True
                l = np.concatenate([l, b[2][1:]])
            l = l[::-1]
        out.append(l)
    return out


def even(p, step):
    """points at even distances along a line"""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    if s[-1] < step:
        return p[[0, -1]]
    t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def calm(p, sigma):
    """a line without the trembling of its pixels; its ends stay"""
    if len(p) < 5 or sigma <= 0:
        return p
    ends = np.linspace(0, 1, len(p))[:, None] * (p[-1] - p[0]) + p[0]
    k = int(min(3 * sigma, len(p) - 1))
    q = p - ends
    q = np.concatenate([-q[k:0:-1], q, -q[-2:-k - 2:-1]])
    return nd.gaussian_filter1d(q, sigma, axis=0)[k:k + len(p)] + ends


def strokes(f, items, ss=3):
    """0..1: lines with a width at each point; items are (points, widths in pixels)"""
    im = Image.new('L', (f.w * ss, f.h * ss))
    d = ImageDraw.Draw(im)
    for p, w in items:
        if len(p) < 2 or not seen(f, p):
            continue
        w = np.broadcast_to(np.asarray(w, float), len(p)) * ss / 2
        q = p * ss - .5
        t = np.gradient(q, axis=0)
        t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-9
        s = np.stack([-t[:, 1], t[:, 0]], 1) * w[:, None]
        d.polygon(np.concatenate([q + s, (q - s)[::-1]]).ravel().tolist(), fill=255)
        for i in ((0, -1) if len(p) < 9 else (0, len(p) // 2, -1)):
            if w[i] > .9:
                d.ellipse([q[i][0] - w[i], q[i][1] - w[i], q[i][0] + w[i], q[i][1] + w[i]], fill=255)
    return np.asarray(im.reduce(ss), F) / 255


# ---------------------------------------------------------------- fields

def blur(a, s):
    if s <= .25:
        return a
    a = a.astype(F)
    if s < 7:
        return nd.gaussian_filter(a, s, truncate=2.8, mode='nearest')
    k = int(round(s * 1.88)) | 1
    for _ in range(3):
        a = nd.uniform_filter(a, k, mode='nearest')
    return a


def half(a):
    h, w = a.shape
    if h % 2 or w % 2:
        a = np.pad(a, ((0, h % 2), (0, w % 2)), 'edge')
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) * .25


def twice(a, h, w):
    return np.asarray(Image.fromarray(a.astype(F)).resize((w + w % 2, h + h % 2), Image.BILINEAR))[:h, :w]


def slope(a):
    gy, gx = np.gradient(a)
    return gx, gy


def edge(a):
    """how far each pixel lies inside the line where a is zero, in pixels (true near the line)"""
    gx, gy = slope(a)
    g = np.hypot(gx, gy)
    return a / np.maximum(g, max(float(np.percentile(g[::7, ::7], 60)) * .15, 1e-9))


def crumbs(d, least, holes=None):
    """drops islands and pinholes smaller than `least` pixels from an edge field"""
    d = d.copy()
    for sign in (1, -1):
        b = d * sign > -.6
        lab, n = nd.label(b)
        if not n:
            continue
        size = np.bincount(lab.ravel())
        lim = least if sign > 0 or holes is None else holes
        small = size < lim
        small[0] = False
        if small.any():
            s = nd.binary_dilation(small[lab], iterations=3) & ~nd.binary_dilation(b & ~small[lab])
            d[s] = -2 * sign
    return d


def outline(mask, wide):
    """0..1: an even line along the edge of a mask"""
    d = np.clip(edge(blur(mask, max(.7, wide * .6)) - .5), -9, 9)
    return np.clip(wide / 2 - np.abs(d) + .5, 0, 1).astype(F) * min(1, wide)


def cover(d):
    return np.clip(d + .5, 0, 1).astype(F)


def moved(a, dx, dy):
    """the field moved by whole pixels, its rim drawn on"""
    dx, dy = int(round(dx)), int(round(dy))
    h, w = a.shape[:2]
    return a[np.clip(np.arange(h) - dy, 0, h - 1)][:, np.clip(np.arange(w) - dx, 0, w - 1)]


def mix(a, b, t):
    return a + (b - a) * (t[..., None] if getattr(t, 'ndim', 0) == 2 else t)


def ink(s):
    if isinstance(s, str):
        s = s.lstrip('#')
        s = ''.join(c * 2 for c in s) if len(s) == 3 else s
        return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], F) / 255
    return np.asarray(s, F)


def ramp(stops, n):
    c = np.stack([ink(s) for s in stops])
    t = np.linspace(0, len(c) - 1, n)
    return [np.array([np.interp(v, range(len(c)), c[:, k]) for k in range(3)], F) for v in t]


def grain(h, w, s, seed=0, long=1):
    """soft noise, spread about 1"""
    r = np.random.default_rng(seed).standard_normal((h, w)).astype(F)
    r = nd.gaussian_filter1d(nd.gaussian_filter1d(r, s, axis=0, mode='wrap'), s * long, axis=1, mode='wrap')
    return r / r.std()


NICE = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8]


def nice(v):
    e = 10 ** math.floor(math.log10(max(v, 1e-6)))
    return min((abs(math.log(v / (n * e))), n * e) for n in NICE + [10])[1]


def steps(v, shares, least, true=.62):
    """round heights that part the values v into areas one can see"""
    if len(v) < 50:
        return []
    top, out = float(np.percentile(v, 99)), []
    lo = float(np.percentile(v, 4))
    n = len(shares)
    for i, q in enumerate(shares):
        a = float(np.quantile(v, q))
        b = lo + (top - lo) * ((i + 1) / (n + .7)) ** 1.6
        x = nice(max(true * a + (1 - true) * b, least))
        if (not out or x >= out[-1] * 1.18 + least * .5) and x < top and x > lo:
            out.append(x)
    return [int(x) if x == int(x) else x for x in out]


# ---------------------------------------------------------------- the land, read once for all hands

class Land:
    def __init__(self, f):
        self.f, self.o, self.kept = f, {}, {}
        with ThreadPoolExecutor(2) as ex:
            a, b = ex.submit(terrain, f), ex.submit(vectors, f)
            self.raw, self.v = a.result(), b.result()
        w = self.v['water']
        self.sea = paint(f, [t for t in w if t[0].get('class') == 'ocean'])
        self.lake = paint(f, [t for t in w if t[0].get('class') not in ('ocean', 'swimming_pool') and t[0].get('brunnel') != 'tunnel' and not t[0].get('intermittent')])
        self.lake = np.minimum(self.lake, 1 - self.sea)
        floor = self.raw
        if f.level(256) > 9.4 and self.sea.max() > .5:   # the finest tiles know the land and leave the sea at nought: its depth is in the coarser ones
            floor = np.minimum(terrain(f, 9), self.raw)
        self.high = np.where(self.sea > .5, np.minimum(floor, -.5), self.raw).astype(F)

    def once(self, name, fn):
        if name not in self.kept:
            self.kept[name] = fn()
        return self.kept[name]

    def cover(self, kind):
        """0..1: wood, ice, town, rock, sand"""
        def make():
            lc, lu = self.v['landcover'], self.v['landuse']
            is_ = {'wood': lambda t: t.get('class') == 'wood', 'ice': lambda t: t.get('class') == 'ice', 'rock': lambda t: t.get('class') == 'rock',
                   'sand': lambda t: t.get('class') == 'sand' and t.get('subclass') != 'tidalflat'}.get(kind)
            if kind == 'town':
                return paint(self.f, [t for t in lu if t[0].get('class') in ('residential', 'commercial', 'industrial', 'retail', 'suburb', 'quarter', 'neighbourhood')])
            return paint(self.f, [t for t in lc if is_(t[0])])
        return self.once(kind, make)

    def rivers(self):
        """[(points, share 0..1 of the widest)], the great ones first"""
        def make():
            f, by = self.f, {}
            for t, kind, lines in self.v['waterway']:
                if kind == 2 and t.get('class') == 'river' and t.get('brunnel') != 'tunnel' and not t.get('intermittent'):
                    by.setdefault(t.get('name:latin') or t.get('name') or '', []).extend(lines)
            all_ = []
            for name, lines in by.items():
                ls = [l for l in (join(join(lines), 5 * f.u) if name else join(lines)) if seen(f, l)]
                long = [self.inside(l) for l in ls]
                for l, n in zip(ls, long):
                    all_.append((sum(long) if name else n, n, l, max(long) if name else n))
            side = math.sqrt(f.w * f.h)
            most, least = self.o['rivers'], .10 * side
            piece = 0
            if self.v.get('fine'):                    # among hundreds of rivers only the long, unbroken ones
                most, least, piece = most * .5, .22 * side, .13 * side
            all_ = sorted((a for a in all_ if a[0] > least and a[1] > max(4 * f.u, piece * .5) and a[3] > piece), key=lambda a: -a[0])
            total, out = 0, []
            for a, n, l, _ in all_:
                if total > most * 7 * side:
                    break
                total += n
                p = calm(self.mouth(even(l, 1.0)), 1.5 * f.u)
                hx = nd.map_coordinates(blur(self.high, 2) if 'hb' not in self.kept else self.kept['hb'], [p[:, 1], p[:, 0]], order=1, mode='nearest')
                top = max(float(np.percentile(hx, 97)), 1)
                w = np.sqrt(np.clip(1 - np.clip(hx, 0, None) / top, 0, 1))
                w = np.maximum(nd.gaussian_filter1d(w, 20 * f.u, mode='nearest'), .12)
                up = np.linspace(0, 1, len(p)) if hx[0] > hx[-1] else np.linspace(1, 0, len(p))
                w = w * np.clip(up * len(p) / (60 * f.u), .06, 1) ** .6          # it begins as a spring
                out.append((p, w * min(1, .55 + .45 * a / (1.2 * side))))
            return out
        if not self.o['rivers']:
            return []
        self.once('hb', lambda: blur(self.high, 2))
        return self.once('rivers', make)

    def mouth(self, p):
        """a river that stops just before the sea or a lake runs on into it"""
        d, at = self.once('way', lambda: nd.distance_transform_edt(np.maximum(self.sea, blur(self.lake, 2.2 * self.f.u)) < .5, return_indices=True))
        for _ in range(2):
            p = p[::-1]
            x, y = (int(v) for v in np.round(p[-1]))
            if 0 <= x < self.f.w and 0 <= y < self.f.h and 0 < d[y, x] < 16 * self.f.u:
                q = np.array([at[1][y, x], at[0][y, x]], float)
                if d[y, x] > 3 * self.f.u and np.dot(q - p[-1], p[-1] - p[-min(len(p), int(8 * self.f.u))]) < .55 * d[y, x] * 7 * self.f.u:
                    continue
                q = q + (q - p[-1]) / d[y, x] * 2 * self.f.u
                p = np.concatenate([p, even(np.stack([p[-1], q]), 1.0)[1:]])
        return p

    def inside(self, l):
        s = np.hypot(*np.diff(l, axis=0).T)
        m = (l[1:] + l[:-1]) / 2
        return float(s[(m[:, 0] > 0) & (m[:, 0] < self.f.w) & (m[:, 1] > 0) & (m[:, 1] < self.f.h)].sum())

    def borders(self):
        def make():
            ls = [l for t, k, ls in self.v['boundary'] if k == 2 and t.get('admin_level') == 2 and not t.get('maritime') for l in ls]
            return [calm(even(l, 1.0), 1.1 * self.f.u) for l in join(ls) if seen(self.f, l)]
        return self.once('borders', make)


# ---------------------------------------------------------------- card

CARD = {
    'blue': {'land': ['#edefec', '#ffffff'], 'sea': ['#3089c8', '#2270b1', '#1b5f9f', '#164f8b', '#113f76', '#0e3769'], 'water': '#1f6cb0'},
}


def card(L, o):
    f, u, h, w = L.f, L.f.u, L.f.h, L.f.w
    note = {}
    dry = 1 - L.sea
    # the coast: a knife's calm line
    coast = crumbs(edge(blur(dry, .5 * u) - .47), 6 * u * u, 26 * u * u)
    on = coast > 0
    # heights as a hand would cut them: broad forms, not each hill
    soft = .62 * o['calm'] * u
    v = blur(np.maximum(L.high, 0), 1.7 * soft)
    v = .55 * v + .45 * blur(np.maximum(L.high, 0), 4 * soft)
    up = o.get('steps') or steps(L.high[on][::11], [.34, .56, .74, .88, .96][:o['sheets']], 5)
    sheets = [coast]
    for i, m in enumerate(up):
        d = edge(v - m)
        last = cover(sheets[-1])
        d = np.minimum(d, edge(blur(last, 1.5 * u) - .80))           # each sheet lies back from the rim of the one below
        d = edge(blur(cover(d), 1.1 * u) - .5)
        d = crumbs(d, 90 * u * u, 45 * u * u)
        if (d > 0).sum() < 200 * u * u:
            up = up[:i]
            break
        sheets.append(d)
    # the sea goes down in true depths
    deep = []
    if (~on).sum() > 60 * u * u:
        s = np.where(on, 0, -L.high)
        k = max(3 * soft, min(1300 / f.m, 16 * u))                   # the sea floor is known to a kilometre or two, no finer
        g = blur((~on).astype(F), k)
        s = blur(s, k) / np.maximum(g, .05)                   # depth, without the land in it
        deep = o.get('depths') or steps(-L.high[~on][::11], [.22, .46, .68, .86], 4, .9)
        below, found = [], []
        top = edge(blur(cover(coast), 2.6 * u) - .07)                 # the shore sheet: a hem of shallow water
        top = crumbs(top, 40 * u * u, 90 * u * u)
        below.append(top)
        for m in deep:
            d = np.maximum(edge(m - s), edge(blur(cover(below[-1]), 2.2 * u) - .10))
            d = edge(blur(cover(d), 1.8 * u) - .5)
            d = crumbs(d, 200 * u * u, 420 * u * u)
            if (d < 0).sum() < 300 * u * u:
                break
            below.append(d)
            found.append(m)
        deep = found
        sheets = below[::-1] + sheets
        floor = 1
    else:
        floor = 0
    n = len(sheets) + floor                                         # how many levels, the lowest one whole
    covers = ([np.ones((h, w), F)] if floor else []) + [cover(d) for d in sheets]
    if not floor:
        covers[0][:] = 1
    n = len(covers)
    wet = n - 1 - len(up)                                           # the first level that is land
    tones = CARD['blue']
    sea = ramp(o['sea'] or tones['sea'], max(wet, 5))[::-1][-wet:] if wet else []
    land = ramp(o['land'] or (tones['land'] if wet else ['#e3e7e6', '#f1f3f1', '#ffffff']), len(up) + 1)
    r = np.random.default_rng(5)
    colours = [c * (1 + r.uniform(-.012, .012)) for c in sea] + [c * (1 + r.uniform(-.006, .004)) for c in land]
    # water let into the card, one sheet deep
    river = strokes(f, [(p, (.75 + 1.35 * s) * u) for p, s in L.rivers()])
    cut = np.maximum(edge(blur(np.maximum(L.lake, river * .98), .5 * u) - .47), -9)
    cut = np.minimum(crumbs(cut, 16 * u * u, 10 * u * u), coast + .7 * u)
    cut = cover(cut)
    thick = 1.55 * u * o['thick']
    img = shine(covers, colours, cut, ink(o['water'] or (sea_tone(o['sea']) if o['sea'] else tones['water'])), thick, u, wet, o)
    for kind in ('town', 'wood'):
        if o[kind]:
            m = crumbs(edge(blur(L.cover(kind), 1.6 * u) - .5), 45 * u * u, 30 * u * u)
            m = cover(np.minimum(m, coast - 1.2 * u)) * (1 - cut)
            m = np.where(cut > .02, np.minimum(m, 1 - cut), m)
            img = lay(img, m, ink(o[kind]), .5 * thick, u)
    if o['borders']:
        img = score(img, f, L.borders(), u, cut, covers[wet] if wet else None)
    img = fibre(img, u, o)
    note['sheets'] = [{'from': None if i == 0 else (-deep[wet - 2 - i] if i < wet - 1 else 0 if i == wet - 1 else 'coast' if i == wet and wet else None if i == wet else up[i - wet - 1]),
                       'height': round(i * thick, 2), 'colour': '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in np.clip(colours[i], 0, 1))} for i in range(n)]
    top = np.sum(covers[1:], 0) * thick - cut * thick
    return img, top, note


LAMP = (.72, .69)                                  # where shadows fall: to the right and down


def sea_tone(sea):
    return ramp(sea, 5)[2] if len(sea) > 1 else ink(sea[0])


def shine(covers, colours, cut, water, thick, u, wet, o):
    """one lamp from the upper left and a bright room: every sheet throws a sharp and a soft shadow on all that lies below it"""
    n = len(covers)
    h, w = covers[0].shape
    long = 1.35 * thick                             # how far the shadow of one sheet reaches
    out = np.zeros((h, w, 3), F)
    H = np.sum(covers, 0).astype(F)
    room = np.clip(.62 * (blur(H, 2.2 * u) - H), 0, 1.2) * .13 + np.clip(twice(blur(half(H), 4.5 * u), h, w) - H, 0, 2.2) * .085   # corners see less of the room
    cast = {}

    halves = {}

    def shadow(c, g):
        k = max(.6, .17 * long * g ** .9)
        if k > 1.6:                                  # a wide shadow is worked out at half the size
            if id(c) not in halves:
                halves[id(c)] = half(c)
            return twice(blur(moved(halves[id(c)], LAMP[0] * long * g / 2, LAMP[1] * long * g / 2), k / 2), h, w)
        return blur(moved(c, LAMP[0] * long * g, LAMP[1] * long * g), k)

    tint = np.array([1.05, .93, .74], F)
    for l in range(n):
        mine = covers[l] - (covers[l + 1] if l + 1 < n else 0)
        if mine.max() < .01:
            continue
        s = np.zeros((h, w), F)
        for g in range(1, min(5, n - l - 1) + 1):
            # the shadow of a sheet touches its foot: a run of steps keeps it whole
            s = np.maximum(s, shadow(covers[l + g], g) * (.94 ** (g - 1)))
            if g == 2:
                s = np.maximum(s, shadow(covers[l + g], 1.5) * .96)
        if l + 1 < n:
            s = np.maximum(s, shadow(covers[l + 1], .45))
        cast[l] = s
        dark = np.clip(s * (.40 if l >= wet else .52) + room, 0, .8)
        out += mine[..., None] * colours[l] * (1 - dark[..., None] * tint)
    # the cut edges: white core towards the lamp, a dark one away from it
    e = max(1.0, .42 * u)
    for l in range(1, n):
        c = covers[l]
        lit = np.clip(moved(c, -LAMP[0] * e, -LAMP[1] * e) - c, 0, 1)
        lit = lit * (1 - np.clip(covers[l + 1], 0, 1) if l + 1 < n else 1)
        k = .55 if l < wet else .95
        out = mix(out, np.minimum(1, colours[l] * .35 + .68), lit * k)
        rim = np.clip(c - moved(c, -LAMP[0] * e * 1.1, -LAMP[1] * e * 1.1), 0, 1)
        if l + 1 < n:
            rim = rim * (1 - covers[l + 1])
        out *= 1 - rim[..., None] * (.10 if l >= wet else .16) * tint
        glow = np.clip(c - moved(c, LAMP[0] * e * 1.2, LAMP[1] * e * 1.2), 0, 1) * (1 - covers[l + 1] if l + 1 < n else 1)
        out = mix(out, np.minimum(1, out * .7 + .34), glow * (.35 if l < wet else .8))
    # rivers and lakes
    if cut.max() > 0:
        bank = 1 - cut
        s = np.maximum(shadow(bank, .5), np.maximum(shadow(bank, 1), .95 * shadow(bank, 1.4)))
        deep = np.clip(blur(bank, 2.5 * u) * .22, 0, 1)
        d = np.clip(s * .46 + deep + .55 * room, 0, .8)
        for l in cast:                               # what falls from the hills falls on the water too
            if l >= wet:
                d = np.maximum(d, cast[l] * .5 * (covers[l] - (covers[l + 1] if l + 1 < n else 0)))
        floor = water * (1 - d[..., None] * tint)
        lit = np.clip(moved(bank, -LAMP[0] * e, -LAMP[1] * e) - bank, 0, 1)
        floor = mix(floor, np.full(3, .97, F), lit * .5)
        out = mix(out, floor, cut)
    return np.clip(out, 0, 1)


def lay(img, m, colour, thick, u):
    """a thin sheet of tinted paper glued on: it follows the steps below it and throws a small shadow"""
    k = 1.35 * thick
    s = np.maximum(blur(moved(m, LAMP[0] * k, LAMP[1] * k), .5 * u), blur(moved(m, LAMP[0] * k * .5, LAMP[1] * k * .5), .4 * u))
    img = img * (1 - (1 - m[..., None]) * s[..., None] * .34 * np.array([1.05, .93, .74], F))
    light = img.mean(2) / .955
    out = mix(img, np.clip(colour * light[..., None], 0, 1), m)
    lit = np.clip(m - moved(m, LAMP[0] * .45 * u, LAMP[1] * .45 * u), 0, 1)
    return mix(out, np.minimum(1, out + .25), lit * .6)


def score(img, f, lines, u, cut, land):
    """borders as a scored line: a groove with one lit and one dark side"""
    if not lines:
        return img
    m = strokes(f, [(l, .62 * u) for l in lines]) * (1 - cut)
    if land is not None:
        m = m * land
    k = max(1, round(.36 * u))
    img = img * (1 - np.array([.30, .27, .21], F) * m[..., None])
    return mix(img, np.minimum(1, img + .5), np.clip(moved(m, k, k) - m, 0, 1) * .8)


def fibre(img, u, o):
    """the skin of the card and the lamp's fall-off"""
    h, w = img.shape[:2]
    k = o['paper']
    if k:
        t = grain(h, w, .32 * u, 1, 2.2) * .45 + grain(h, w, .30 * u, 2) * .4 + grain(h, w, 2.6 * u, 3) * .55
        img = img * (1 + k * .0085 * t[..., None])
    y, x = np.mgrid[0:h, 0:w].astype(F)
    far = (x / w * LAMP[0] + y / h * LAMP[1]) / (LAMP[0] + LAMP[1])
    return np.clip(img * (1.018 - .05 * far[..., None] * np.array([1.05, 1, .85], F)), 0, 1)


# ---------------------------------------------------------------- relief: the Swiss manner

def lean(L, u, m, aim=.62):
    """how much the heights are raised so that hills of this scale are seen, and no more than the land deserves"""
    gx, gy = slope(blur(np.maximum(L.high, 0), .7 * u))
    g = np.hypot(gx, gy)[L.sea < .5][::7] / m
    p = float(np.percentile(g, 93)) if len(g) else 1
    return min(aim / max(p, 1e-5), max(1.0, 34 * (m / 1000) ** .5), 60)


def light(H, m, raise_, from_, high=45):
    """-1..1: how much more or less light a slope gets than flat ground"""
    gx, gy = slope(H)
    gx, gy = gx * raise_ / m, gy * raise_ / m
    a, e = math.radians(from_), math.radians(high)
    lx, ly, lz = math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)
    return (-gx * lx - gy * ly + lz) / np.sqrt(1 + gx * gx + gy * gy) - lz


def comb(gx, gy, at, noise, long):
    """noise drawn out along a direction, at the given pixels only: strokes that follow the slope"""
    h, w = noise.shape
    g = np.hypot(gx, gy) + 1e-9
    gx, gy = (gx / g).astype(F), (gy / g).astype(F)
    out, n = np.zeros(len(at[0]), F), 0
    for sign in (1, -1):
        y, x = at[0].astype(F), at[1].astype(F)
        for i in range(int(long)):
            j, k = np.clip(y + .5, 0, h - 1).astype(np.int32), np.clip(x + .5, 0, w - 1).astype(np.int32)
            q = 1 - i / long
            out += noise[j, k] * q
            n += q
            y += gy[j, k] * sign
            x += gx[j, k] * sign
    return out / math.sqrt(n)


def relief(L, o):
    f, u, h, w, m = L.f, L.f.u, L.f.h, L.f.w, L.f.m
    dry = cover(edge(blur(1 - L.sea, .35 * u) - .5))
    lake = cover(edge(blur(L.lake, .35 * u) - .5)) * dry
    H = np.maximum(L.high, 0) if L.sea.max() > .5 else L.high
    k = lean(L, u, m) * o['thick']
    H1, H2, H3 = blur(H, .25 * u), blur(H, 1.8 * u), blur(H, 6.5 * u)
    # the lamp stands north-west and turns a little where a ridge would lie along it
    suns, weight = [], []
    for a in (285, 315, 348):
        s = .46 * light(H1, m, k, a) + .34 * light(H2, m, k * 1.25, a) + .20 * light(H3, m, k * 1.8, a)
        v = blur(half(half(np.square(s))), 2.6 * u)
        suns.append(s)
        weight.append((v + 1e-5) ** 2 * (1.5 if a == 315 else 1))
    t = sum(weight)
    s = sum(q * twice(twice(v / t, (h + 1) // 2, (w + 1) // 2), h, w) for q, v in zip(suns, weight))
    lo, hi = np.percentile(H[dry > .5][::9], [2, 99.3]) if (dry > .5).any() else (0, 1)
    if L.sea.max() > .5:
        lo = 0
    high = np.clip((.6 * H1 + .4 * H2 - lo) / max(hi - lo, 120), 0, 1)
    # tones by height: cool in the valleys, warm on the heights
    tones = ramp(o['land'] or ['#b7c9a6', '#cbd4ac', '#dcdab2', '#e8dcbc', '#eee4d2', '#f5f1ea'], 256)
    img = np.stack(tones)[(high ** .8 * 255).astype(int)]
    # woods
    wood = blur(L.cover('wood'), .4 * u)
    if o['wood'] is not False and wood.max() > .1:
        tuft = grain(h, w, .30 * u, 11)
        gx, gy = slope(tuft)
        tuft = np.clip((gx * .7 + gy * .7) * .55 * u, -1.6, 1.6)
        green = ink(o['wood'] or '#8fae82')
        img = mix(img, green * (1 + .055 * tuft[..., None]) * (.94 + .1 * high[..., None]), wood * .78)
    town = blur(L.cover('town'), .5 * u)
    if o['town'] is not False and town.max() > .1:
        img = mix(img, ink(o['town'] or '#cdb0a4'), town * .6)
    # ice
    ice = cover(edge(blur(L.cover('ice'), .5 * u) - .5)) * dry
    img = mix(img, ink('#eef5f8'), ice * .94)
    # light and shade; far below, in the haze, both are weaker
    far = .50 + .50 * np.clip(high * 1.5, 0, 1) if hi - lo > 500 else .9
    s = s * far
    warm, cool = np.clip(s, 0, 1), np.clip(-s, 0, 1)
    shade = np.clip(cool * 1.5, 0, 1) ** .88
    img = img * (1 - shade[..., None] * mix(np.array([.68, .60, .45], F), np.array([.56, .38, .20], F), ice))
    img = mix(img, np.array([1.0, .975, .86], F), np.clip(warm * 1.55, 0, .82) * (1 - .4 * wood))
    # rock, drawn: strokes down the slope, dark in the shade, a light edge on the ridge
    gx, gy = slope(blur(H, .45 * u))
    real = np.hypot(gx, gy) / m
    if m < 260:
        limit = .80 if m < 90 else .62
        bare = np.clip((real - limit) / .22, 0, 1) * (1 - np.clip(wood * 1.6, 0, 1))
        bare = np.maximum(bare, blur(L.cover('rock'), .5 * u) * np.clip((real - .42) / .25, 0, 1))
        bare = blur(bare * (1 - .8 * ice) * dry * (1 - lake), .3 * u)
        at = np.nonzero(bare > .04)
        if len(at[0]) > 50:
            gx, gy = slope(blur(H, .8 * u))
            c = comb(gx, gy, at, grain(h, w, .24 * u, 4), 3.4 * u)
            c = np.clip(c / max(float(c.std()), 1e-6), -2, 2)
            q, b = s[at], bare[at]
            dark = np.clip((.52 * c + .22 - 1.3 * q), 0, 1.15) * b
            img[at] *= 1 - dark[:, None] * np.array([.50, .47, .40], F)
            lit = np.clip(-.5 * c + 2.2 * q - .15, 0, 1) * b
            img[at] = img[at] + (np.array([1, .98, .92], F) - img[at]) * (lit * .55)[:, None]
            img[at] = img[at] + (np.array([.47, .45, .45], F) - img[at]) * (.26 * b * np.clip(-q * 2.2, 0, 1))[:, None]
    ridge = np.clip((H1 - blur(H, 1.3 * u)) / m * k / u * 2.2, -1, 1)
    img = np.clip(img * (1 + .16 * (ridge * far * (1 - lake))[..., None]), 0, 1)
    # blue form lines on the ice
    if ice.max() > .5 and m < 200:
        z = blur(H, 1.2 * u)
        g = np.maximum(np.hypot(*slope(z)), 1e-6)
        gap = nice(float(np.median(g[ice > .5])) * 2.9 * u)
        d = np.abs((z / gap + .5) % 1 - .5) * gap / g
        img = mix(img, ink('#5f9cc0'), np.clip(.42 * u * .5 - d + .5, 0, 1) * ice * np.clip(2.5 - gap / g / (9 * u), 0, 1) * .5)
    # haze
    low = np.clip(1 - (H2 - lo) / max(hi - lo, 1) * 3.2, 0, 1) * min(1, (hi - lo) / 900)
    img = mix(img, ink('#d3dfe0'), low * .24)
    # water
    river = strokes(f, [(p, (.30 + .75 * q) * u) for p, q in L.rivers()]) * (1 - lake)
    blue = ink(o['water'] or '#4f8fb3')
    img = mix(img, blue * .92, river * .95)
    if lake.max() > 0:
        deep = blur(1 - lake, 2.4 * u)
        pool = mix(mix(blue, ink('#ffffff'), .47), mix(blue, ink('#ffffff'), .30), deep)
        img = mix(img, pool, lake)
        rim = outline(lake, .42 * u)
        img = mix(img, blue * .62, rim * .75 * dry)
    if L.sea.max() > .5:
        img = mix(sea_floor(L, o, u, h, w, m), img, dry)
        rim = outline(dry, .45 * u)
        img = mix(img, blue * .55, rim * .8)
    if o['roads']:
        big = [l for t, kind, ls in L.v['transportation'] if kind == 2 and t.get('class') in ('motorway', 'trunk', 'primary') and t.get('brunnel') != 'tunnel' for l in ls]
        big = [calm(even(l, 1.0), .5 * u) for l in join(big) if seen(f, l) and len(l) > 1]
        img = mix(img, ink('#8c4a38'), strokes(f, [(l, .62 * u) for l in big]) * .8)
        img = mix(img, ink('#f6d9a0'), strokes(f, [(l, .30 * u) for l in big]))
    if o['borders']:
        img = mix(img, ink('#6b4f6e'), dashes(f, L.borders(), .5 * u, 5 * u, 2.2 * u) * dry * (1 - lake) * .8)
    img = fibre(img, u, {**o, 'paper': o['paper'] * .55})
    return img, np.zeros((h, w), F), {'raised': round(k, 2)}


def dashes(f, lines, w, long, gap):
    out = []
    for l in lines:
        n = int(long + gap)
        out += [(l[i:i + int(long)], w) for i in range(0, len(l), n) if len(l[i:i + int(long)]) > 2]
    return strokes(f, out)


def sea_floor(L, o, u, h, w, m):
    """the sea by depth, in soft steps, with the shape of its floor under it"""
    d = np.where(L.sea > .5, -L.high, 0)
    k = max(2.2 * u, min(1300 / m, 14 * u))
    d = blur(d, k) / np.maximum(blur((L.sea > .5).astype(F), k), .05)
    tones = np.stack(ramp(o['sea'] or ['#cfe3e6', '#b3d3dd', '#93bfd1', '#77a9c3', '#5f93b3', '#4d7fa3'], 256))
    top = max(float(np.percentile(d[L.sea > .5], 98)), 60)
    t = np.log1p(np.clip(d, 0, None) / (top * .03)) / math.log1p(1 / .03)
    n = 7
    q = np.clip(t, 0, 1) * n
    q = (np.floor(q) + np.clip((q % 1 - .5) * 3 + .5, 0, 1)) / n * .75 + np.clip(t, 0, 1) * .25
    img = tones[np.clip(q * 255, 0, 255).astype(int)]
    s = light(-d, m, min(9 * (m / 1000) ** .5 + 1, 25), 315)
    return np.clip(img * (1 + np.clip(s, -.6, .6)[..., None] * np.array([.42, .34, .26], F)), 0, 1)


# ---------------------------------------------------------------- strokes down the slope, for the two hands that work with a tool on a plate

def contour(z, level):
    """the lines where z has one height, as lists of points"""
    b = z > level
    h, w = z.shape
    hy, hx = np.nonzero(b[:, 1:] != b[:, :-1])        # crossings on the level edges of the net, then on the upright ones
    vy, vx = np.nonzero(b[1:] != b[:-1])
    if not len(hy) + len(vy):
        return []
    a = z[hy, hx]
    p = np.stack([hx + (level - a) / (z[hy, hx + 1] - a), hy], 1)
    a = z[vy, vx]
    q = np.stack([vx, vy + (level - a) / (z[vy + 1, vx] - a)], 1)
    pts = np.concatenate([p, q])
    ih = np.full((h, w), -1, np.int32)
    iv = np.full((h, w), -1, np.int32)
    ih[hy, hx] = np.arange(len(hy))
    iv[vy, vx] = np.arange(len(vy)) + len(hy)
    c = np.stack([ih[:-1, :-1], iv[:-1, :-1], ih[1:, :-1], iv[:-1, 1:]], 2).reshape(-1, 4)   # top, left, bottom, right of each cell
    n = (c >= 0).sum(1)
    two = c[n == 2]
    two = two[two >= 0].reshape(-1, 2)
    four = c[n == 4]
    link = np.concatenate([two, four[:, :2], four[:, 2:]])
    near = np.full((len(pts), 2), -1, np.int32)
    for k in (0, 1):
        o = link[:, 1 - k]
        i = link[:, k]
        first = near[i, 0] < 0
        # a node may stand twice in one column: its second link goes to the second place
        u, at = np.unique(i, return_index=True)
        rest = np.setdiff1d(np.arange(len(i)), at)
        free_ = near[u, 0] < 0
        near[u[free_], 0] = o[at][free_]
        near[u[~free_], 1] = o[at][~free_]
        near[i[rest], 1] = o[rest]
    A, B = near[:, 0].tolist(), near[:, 1].tolist()
    seen_, out = bytearray(len(pts)), []
    ends = [i for i in range(len(A)) if B[i] < 0]
    for i in ends + list(range(len(A))):
        if seen_[i]:
            continue
        run = []
        while i >= 0 and not seen_[i]:
            seen_[i] = 1
            run.append(i)
            i = A[i] if A[i] >= 0 and not seen_[A[i]] else B[i]
        if len(run) > 3:
            out.append(pts[run])
    return out


def falls(H, apart, wide, ok, u):
    """strokes down the slope in rows, each row begun on one height and ended on the next: n x 9 x 2.
    On gentle ground the rows stand on heights that lie closer together, so that a row is `wide` to twice as wide everywhere"""
    Z = half(H)
    gx, gy = slope(blur(H, .6 * u))
    g = np.hypot(gx, gy)
    lo, hi = float(H[ok].min()), float(H[ok].max())
    top = max(float(np.percentile(g[ok][::5], 92)) * wide, 1e-3)
    most = 5
    kind = np.clip(np.floor(np.log2(top / wide / np.maximum(blur(g, 1.2 * u), 1e-6))) + 1, 0, most).astype(int)   # which net of heights holds here
    fine = top / 2 ** most
    r = np.random.default_rng(3)
    starts, bands = [], []
    for n in range(math.ceil(lo / fine), int(hi / fine) + 1):
        own = 0
        while own < most and n % 2 ** (most - own):
            own += 1                                 # the coarsest net this height belongs to
        for l in contour(Z, n * fine + 1e-4):
            l = l * 2 + .5
            if len(l) < apart:
                continue
            p = even(calm(l, 1.5), apart)
            k = kind[np.clip(p[:, 1], 0, H.shape[0] - 1).astype(int), np.clip(p[:, 0], 0, H.shape[1] - 1).astype(int)]
            keep = k >= own
            starts.append(p[keep] + r.normal(0, .06 * apart, (int(keep.sum()), 2)))
            bands.append(np.stack([np.full(int(keep.sum()), n * fine), top / 2.0 ** k[keep]], 1))
    if not starts:
        return np.zeros((0, 9, 2))
    p, b = np.concatenate(starts), np.concatenate(bands)
    h, w = H.shape

    def at(a, q):
        return a[np.clip(q[:, 1] + .5, 0, h - 1).astype(int), np.clip(q[:, 0] + .5, 0, w - 1).astype(int)]

    use = at(ok, p)
    p, b = p[use], b[use]
    path, stop = [p], np.zeros(len(p), bool)
    end = b[:, 0] - b[:, 1] * r.uniform(.86, 1.0, len(p))
    for _ in range(8):
        d = np.stack([at(gx, p), at(gy, p)], 1)
        s = np.hypot(d[:, 0], d[:, 1]) + 1e-9
        step = np.minimum(np.clip(at(H, p) - end, 0, None) / s / 1.6, 2.4 * wide / 8)
        q = p - d / s[:, None] * step[:, None]
        stop |= ~at(ok, q) | (step < .05)
        p = np.where(stop[:, None], p, q)
        path.append(p)
    return np.stack(path, 1)


def carve(f, path, width, shape, ss=3, clear=None):
    """draws many strokes at once: path n x k x 2, width n, shape k (share of the width along the stroke)"""
    im = Image.new('L', (f.w * ss, f.h * ss))
    d = ImageDraw.Draw(im)
    if len(path):
        q = path * ss + (ss - 1) / 2
        long = np.hypot(*(q[:, -1] - q[:, 0]).T)
        keep = (long > 1.5 * ss) & (width > .12)
        q, width = q[keep], width[keep]
        if not len(q):
            return np.zeros((f.h, f.w), F)
        t = np.gradient(q, axis=1)
        t /= np.hypot(t[..., 0], t[..., 1])[..., None] + 1e-6
        s = np.stack([-t[..., 1], t[..., 0]], 2) * (width[:, None] * ss / 2 * np.asarray(shape))[..., None]
        for a in np.concatenate([q + s, (q - s)[:, ::-1]], 1).reshape(len(q), -1).round(1).tolist():
            d.polygon(a, fill=255)
    return np.asarray(im.reduce(ss), F) / 255


def sample(a, p):
    h, w = a.shape
    return a[np.clip(p[:, 1] + .5, 0, h - 1).astype(int), np.clip(p[:, 0] + .5, 0, w - 1).astype(int)]


def shore(mask, u, gaps, widths):
    """lines that run along an edge inside the mask, one after the other, farther apart and thinner"""
    d = nd.distance_transform_edt(mask > .5).astype(F)
    d = blur(d + np.clip(mask, 0, 1) - 1, .5 * u) if mask.any() else d
    out = np.zeros_like(d)
    for g, w in zip(gaps, widths):
        soft_ = blur(d, .10 * g * u) if g > 6 else d
        out = np.maximum(out, np.clip((w * u) / 2 - np.abs(soft_ - g * u) + .5, 0, 1) * min(1, w * u))
    return out * (mask > .5)


def spread(f, ok, gap, seed=1):
    """points in loose rows, gap pixels apart, where ok"""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[gap / 2:f.h:gap * .8, gap / 2:f.w:gap]
    x = x + (np.arange(len(x))[:, None] % 2) * gap / 2
    p = np.stack([x.ravel(), y.ravel()], 1) + r.uniform(-.24, .24, (x.size, 2)) * gap
    p = p[(p[:, 0] < f.w) & (p[:, 1] < f.h)]
    return p[sample(ok, p)]


# ---------------------------------------------------------------- antique: a copperplate

def antique(L, o):
    f, u, h, w, m = L.f, L.f.u, L.f.h, L.f.w, L.f.m
    black = ink(o['ink'] or '#33271f')
    paper = ink(o['land'][0] if o['land'] else '#efe4c9')
    dry = cover(edge(blur(1 - L.sea, .4 * u) - .5))
    lake = cover(np.minimum(crumbs(edge(blur(L.lake, .4 * u) - .5), 5 * u * u), 99)) * dry
    H = np.maximum(L.high, 0) if L.sea.max() > .5 else L.high
    k = lean(L, u, m, .7) * o['thick']
    Hs = blur(H, .9 * u)
    # hachures after Lehmann: the steeper, the blacker; a little lighter where the lamp stands
    apart = .88 * u
    g = np.hypot(*slope(blur(H, 1.1 * u)))
    steep = np.degrees(np.arctan(g * k / m))
    ok = (dry > .5) & (lake < .5) & (steep > 5)
    rivers = strokes(f, [(p, (.26 + .62 * q) * u) for p, q in L.rivers()]) * (1 - lake) * dry
    plate = np.zeros((h, w), F)
    if ok.any():
        path = falls(Hs, apart, 4.4 * u, ok, u)
        mid = path[:, 4]
        a = sample(steep, mid)
        s = sample(light(Hs, m, k, 315), mid)
        black_share = np.clip((a - 4) / 41, 0, 1) ** .85
        width = apart * np.clip(.13 + .74 * black_share * (1 - .75 * np.clip(s * 2.0, -.55, 1)), .13, .86)
        plate = carve(f, path, width, [.75, 1, 1, 1, 1, .95, .9, .75, .5])
    plate *= 1 - np.clip(blur(rivers, .8 * u) * 1.6, 0, 1)
    # woods: little trees where the ground is calm
    if o['wood'] is not False:
        calm_ = (blur(L.cover('wood'), 2.4 * u) > .5) & (steep < 9) & (dry > .9) & (lake < .1) & (rivers < .1) & (blur(plate, 1.3 * u) < .09)
        plate = np.maximum(plate, trees(f, spread(f, calm_, 5.2 * u), u))
    plate = np.maximum(plate, rivers)
    # water lines along the coast and round the lakes
    gaps = [1.7, 3.7, 6.1, 9.0, 12.5, 16.8, 22]
    widths = [.40, .34, .30, .26, .23, .20, .17]
    sea = 1 - dry
    if sea.max() > .5:
        plate = np.maximum(plate, shore(sea, u, gaps, widths))
        plate = np.maximum(plate, outline(dry, .55 * u))
    if lake.max() > .5:
        plate = np.maximum(plate, shore(lake, u, gaps[:4], widths[:4]) * .9)
        plate = np.maximum(plate, outline(lake, .42 * u) * dry)
    town = cover(edge(blur(L.cover('town'), .7 * u) - .5)) if o['town'] is not False else np.zeros((h, w), F)
    # the sheet, its washes, then the plate on it
    age = np.clip(.5 + .22 * twice(twice(grain((h + 3) // 4 + 1, (w + 3) // 4 + 1, 7 * u, 8), (h + 1) // 2 + 1, (w + 1) // 2 + 1), h, w), 0, 1)
    img = paper * (1 - (.055 * age)[..., None] * np.array([.5, 1, 2.0], F))
    y, x = np.mgrid[0:h, 0:w].astype(F)
    rim = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / u
    img = img * (1 - (np.exp(-rim / 16) * .11)[..., None] * np.array([.6, 1, 1.7], F))
    wash = 1 - .10 * twice(grain((h + 1) // 2, (w + 1) // 2, 4 * u, 9), h, w)
    if sea.max() > .5:
        blue = ink((o['sea'] or ['#9dbcb4'])[0])
        d = nd.distance_transform_edt(sea > .5).astype(F) / u
        img = img * mix(np.ones(3, F), blue, np.clip((.30 + .55 * np.exp(-d / 9)) * wash, 0, 1) * sea)
    if lake.max() > .5:
        img = img * mix(np.ones(3, F), ink(o['water'] or '#a9c6bf'), .7 * lake)
    img = img * mix(np.ones(3, F), ink(o['town'] or '#d99a86'), .55 * town * dry)
    if o['borders']:
        one_, two = [], []
        for l in L.borders():
            t = np.gradient(nd.gaussian_filter1d(l, 3 * u, axis=0, mode='nearest') if len(l) > 8 else l, axis=0)
            t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-9
            s = np.stack([-t[:, 1], t[:, 0]], 1) * 2.4 * u
            one_.append((l + s, 4.6 * u))
            two.append((l - s, 4.6 * u))
        if one_:
            keep = dry * (1 - lake) * np.clip(wash, .4, 1.4)
            img = img * mix(np.ones(3, F), ink('#e2958c'), np.clip(blur(strokes(f, one_, 1), .45 * u) * .62 * keep, 0, 1))
            img = img * mix(np.ones(3, F), ink('#b9c27e'), np.clip(blur(strokes(f, two, 1), .45 * u) * .62 * keep, 0, 1))
            plate = np.maximum(plate, dashes(f, L.borders(), .55 * u, 2.2 * u, 1.7 * u) * dry * (1 - lake))
    press = np.clip(.93 + .07 * grain(h, w, .35 * u, 12) - .05 * age, .6, 1)
    if o['frame']:
        plate, img = degrees_frame(f, plate, img, paper, u)
    img = img * (1 - (plate * press)[..., None] * (1 - black))
    return fibre(img, u, {**o, 'paper': o['paper'] * 1.5}), np.zeros((h, w), F), {}


def trees(f, pts, u):
    """woods as the engravers cut them: a bushy crown of lobes, dark away from the lamp, a stem and its shadow"""
    r, items = np.random.default_rng(2), []
    a = np.linspace(-.42 * math.pi, 1.42 * math.pi, 31)
    for x, y in pts:
        z = u * r.uniform(1.25, 1.65)
        lobes = z * (.80 + .34 * np.abs(np.sin(a * 2.0 + r.uniform(0, math.pi))) ** .7)
        items.append((np.stack([x + np.cos(a) * lobes, y - np.sin(a) * lobes * .92], 1), (.20 + .30 * np.clip(np.cos(a + .5), 0, 1)) * u))
        for q, top, low in ((.22, -.05, .72), (.48, -.38, .60), (.74, -.42, .32)):
            items.append((np.array([[x + z * q, y + z * top], [x + z * (q - .10), y + z * low]]), .27 * u))
        items.append((np.array([[x + .02 * z, y + z * .70], [x + .02 * z, y + z * 1.55]]), .36 * u))
        items.append((np.array([[x + .02 * z, y + z * 1.52], [x + 1.25 * z, y + z * 1.42]]), .24 * u))
    return strokes(f, items)


def degrees_frame(f, plate, img, paper, u):
    """the frame of old maps: bars that change from black to white with the degrees"""
    h, w = plate.shape
    lat, lon = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * f.my)))), f.mx * 360 - 180
    span_ = max(np.ptp(lat[:, w // 2]), 1e-3)
    step = min([1 / 60, 1 / 30, 1 / 12, 1 / 6, .25, .5, 1, 2, 5, 10], key=lambda s: abs(span_ / s - 22))
    y, x = np.mgrid[0:h, 0:w].astype(F)
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / u
    side = np.minimum(x, w - 1 - x) < np.minimum(y, h - 1 - y)
    bar = np.floor(np.where(side, lat, lon) / step) % 2 == 0
    inner = 11.2
    plate = np.where(d < inner, 0, plate)
    img = np.where((d < inner)[..., None], paper, img).astype(F)
    line = lambda at, wide: np.clip((wide / 2 - np.abs(d - at)) * u + .5, 0, 1)
    p = np.maximum.reduce([line(inner, .5), line(8.8, .35), line(6.6, .35), line(4.6, 1.5)])
    p = np.maximum(p, (bar & (d > 6.6) & (d < 8.8)) * .92)
    return np.maximum(plate, p).astype(F), img


# ---------------------------------------------------------------- print: a poster in a few inks

def poster(L, o):
    f, u, h, w, m = L.f, L.f.u, L.f.h, L.f.w, L.f.m
    land = ink((o['land'] or ['#f1dfb8'])[0])
    deep, pale = (ink(c) for c in (o['sea'] or ['#1f5d78', '#a8d0c6'])[:2])
    dark, green = ink(o['ink'] or '#1c2f3d'), ink(o['wood'] or '#5d8f6b')
    dry = cover(edge(blur(1 - L.sea, .5 * u) - .5))
    dry = cover(crumbs(edge(dry - .5), 4 * u * u, 8 * u * u))
    lake = cover(crumbs(edge(blur(L.lake, .5 * u) - .5), 7 * u * u)) * dry
    H = np.maximum(L.high, 0) if L.sea.max() > .5 else L.high
    k = lean(L, u, m, .7) * o['thick']
    Hs = blur(H, 2.3 * u)                          # a gouge follows the great forms, not each gully
    apart = 2.15 * u
    g = np.hypot(*slope(Hs)) * 1.35
    steep = np.degrees(np.arctan(g * k / m))
    if (dry > .5).any():                          # every land shows its own hills: gentle ones are cut as clearly as high ones, flat land stays flat
        steep = steep * np.clip(29 / max(float(np.percentile(steep[dry > .5][::7], 90)), 1), .6, 3.6)
    river = strokes(f, [(p, (.45 + 1.25 * q) * u) for p, q in L.rivers()]) * (1 - lake) * dry
    ok = (dry > .5) & (lake < .5) & (steep > 4)
    shade, shine_ = np.zeros((h, w), F), np.zeros((h, w), F)
    if ok.any():
        path = falls(Hs, apart, 11 * u, ok, u)
        mid = path[:, 4]
        a = sample(blur(steep, 1.5 * u), mid)
        s = sample(light(Hs, m, k * 1.35, 315), mid)
        size = np.clip((a - 3) / 20, .1, 1) ** .7
        form = [.10, .55, .9, 1, .95, .82, .60, .34, .06]
        shade = carve(f, path, apart * .92 * size * np.clip(.16 - s * 4.2, 0, 1), form)
        shine_ = carve(f, path, apart * .60 * size * np.clip(s * 4.2 - .10, 0, 1), form)
    away = np.clip(nd.distance_transform_edt(river < .5) - 1.5 * u, 0, 1).astype(F)
    img = np.empty((h, w, 3), F)
    img[:] = deep
    img = mix(img, land, dry)
    if o['wood'] is not False:
        ok = (blur(L.cover('wood'), 1.2 * u) > .5) & (blur(shade, 1.6 * u) < .10) & (dry > .9) & (lake < .1) & (river < .1)
        img = mix(img, green, marks(f, spread(f, ok, 5.2 * u, 6), u) * dry * away)
    img = mix(img, np.minimum(1, land * .3 + .74), shine_ * away * dry)
    img = mix(img, dark, shade * away * dry)
    # water: lines along the coast, cut thinner the farther out they run
    sea = 1 - dry
    if sea.max() > .5:
        lines = shore(sea, u, [2.6, 6.2, 10.6, 16, 22.5, 30], [1.5, 1.15, .85, .62, .44, .3])
        img = mix(img, pale, lines)
    img = mix(img, deep, np.maximum(lake, river))
    if lake.max() > .5:
        img = mix(img, pale, shore(lake, u, [2.4, 5.6], [.9, .6]))
    if o['borders']:
        img = mix(img, dark, dashes(f, L.borders(), 1.0 * u, 3.4 * u, 2.6 * u) * dry * (1 - lake) * away)
    # ink lies on paper with a little life in it
    lay_ = grain(h, w, .5 * u, 21) * .5 + grain(h, w, 3 * u, 22) * .5
    img = img * (1 + .013 * o['paper'] * lay_[..., None])
    fleck = grain(h, w, .22 * u, 23) > 3.45
    img = mix(img, np.minimum(1, img + .25), blur(fleck, .2 * u) * .7 * o['paper'])
    return np.clip(img, 0, 1), np.zeros((h, w), F), {'inks': [hexa(c) for c in (land, deep, pale, dark, green)]}


def marks(f, pts, u):
    """trees as one cut each: a leaf that stands upright"""
    r, items = np.random.default_rng(4), []
    t = np.linspace(0, 1, 7)
    fat = np.array([.15, .85, 1, .9, .66, .36, .06])
    for x, y in pts:
        z = u * r.uniform(2.6, 3.5)
        items.append((np.stack([x + t * 0, y + z * (.5 - t)], 1), fat * 1.75 * u))
    return strokes(f, items)


# ---------------------------------------------------------------- where words can stand

def free(img, L, u):
    """large calm boxes, the best first: [{x, y, w, h, on, colour, words}]"""
    f = L.f
    c = max(4, int(round(7 * u)))
    gh, gw = f.h // c, f.w // c
    g = blur(img.mean(2), .9 * u)
    cells = g[:gh * c, :gw * c].reshape(gh, c, gw, c).transpose(0, 2, 1, 3).reshape(gh, gw, -1)
    rough = np.percentile(cells, 97, axis=2) - np.percentile(cells, 3, axis=2)
    water = blur(L.sea, 2)[c // 2:gh * c:c, c // 2:gw * c:c][:gh, :gw] > .5
    out, taken = [], np.zeros((gh, gw), bool)
    for limit, most in ((.055, 4), (.12, 8)):
        for _ in range(4):
            if len(out) >= most:
                break
            best = None
            for kind in (water, ~water):
                ok = (rough < limit) & kind & ~taken
                tall = np.zeros(gw, int)
                for y in range(gh):
                    tall = np.where(ok[y], tall + 1, 0)
                    for a in np.nonzero(tall)[0]:
                        low = 10 ** 6
                        for b in range(a, gw):
                            low = min(low, int(tall[b]))
                            if low == 0:
                                break
                            wide = b - a + 1
                            q = min(wide, 3 * low) * min(low, 1.6 * wide)
                            if best is None or q > best[0]:
                                best = (q, a, y - low + 1, wide, low)
            if not best or best[3] < 9 or best[4] < 4:
                break
            _, x, y, a, b = best
            taken[y:y + b, x:x + a] = True
            tone = img[y * c:(y + b) * c, x * c:(x + a) * c].mean((0, 1))
            out.append({'x': int(x * c), 'y': int(y * c), 'w': int(a * c), 'h': int(b * c), 'on': 'sea' if water[y, x] else 'land',
                        'calm': limit < .1, 'colour': hexa(tone), 'words': 'light' if tone @ np.array([.3, .59, .11]) < .55 else 'dark'})
    return sorted(out, key=lambda q: (-q['calm'], -q['w'] * q['h']))


def hexa(c):
    return '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in np.clip(c, 0, 1))


# ---------------------------------------------------------------- the call

HANDS = {'card': card, 'relief': relief, 'print': poster, 'antique': antique}
SET = {'hand': 'card', 'size': [1170, 1500], 'px': None, 'room': [0, 0, 0, 0], 'wide': None, 'places': None, 'calm': 1.0, 'sheets': 5, 'steps': None, 'depths': None,
       'thick': 1.0, 'land': None, 'sea': None, 'water': None, 'wood': None, 'town': None, 'rivers': 1.0, 'borders': True, 'roads': None, 'paper': 1.0, 'ink': None, 'frame': False, 'region': None}


def ready(o, region):
    bad = [k for k in o if k not in SET]
    if bad:
        raise Plain(f'I do not know {", ".join(bad)}. What there is: {", ".join(SET)}, try, views')
    o = {**SET, **o}
    if o['hand'] not in HANDS:
        raise Plain(f'There is no hand "{o["hand"]}": {", ".join(HANDS)}')
    o['size'] = [int(v) for v in o['size']]
    o['px'] = o['px'] or (o['size'][0] / 390 if o['size'][1] >= o['size'][0] else o['size'][0] / 1440)
    o['region'] = o['region'] or region
    return o


LANDS = {}


def lands(o):
    """the land of a view; those that show the same piece of the earth share it"""
    k = json.dumps([o[n] for n in ('region', 'size', 'px', 'room', 'wide', 'places')])
    if k not in LANDS:
        LANDS[k] = Land(Frame(o['region'], o))
    return LANDS[k]


def one(job):
    o, out = job
    L = lands(o)
    L.kept = {k: v for k, v in L.kept.items() if k != 'rivers'}
    L.o = o
    img, top, note = HANDS[o['hand']](L, o)
    pic = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    if not out:
        return pic
    os.makedirs(out, exist_ok=True)
    f, spots, near, shore_ = L.f, [], blur(L.sea, 1.5 * L.f.u), blur(L.sea, 12 * L.f.u)
    for p in f.places:
        x, y = (float(v) for v in f.px(p['lat'], p['lon']))
        q = {**p, 'x': round(x, 1), 'y': round(y, 1), 'inside': 0 <= x < f.w and 0 <= y < f.h}
        if q['inside']:
            i, j = int(y), int(x)
            m = float(L.high[i, j])
            if near[i, j] < .6 and m < 0 and shore_[i, j] > .01:
                m = 0.0                               # the heights are coarser than the coast: a harbour town is not under water
            q.update(metres=round(m), land=bool(near[i, j] < .6), up=round(float(top[i, j]), 1))
        spots.append(q)
    long = 1.35
    j = {'hand': o['hand'], 'size': [f.w, f.h], 'region': o['region'], 'km': [round(f.km, 1), round(f.km * f.h / f.w, 1)], 'point': f.json(), 'js': JS, 'places': spots, **note,
         'light': {'from': round(math.degrees(math.atan2(-LAMP[0], LAMP[1])) % 360, 1), 'shadow': [round(LAMP[0] * long, 3), round(LAMP[1] * long, 3)], 'soft': round(.17 * long, 3)},
         'free': free(img, L, f.u), 'credit': CREDIT}
    pic.save(os.path.join(out, 'map.png'))
    with open(os.path.join(out, 'map.json'), 'w') as g:
        json.dump(j, g, indent=1, ensure_ascii=False)
    return None


def many(jobs):
    for o, _ in jobs:
        lands(o)                                    # fetched and read once, before the work is shared out
    if len(jobs) == 1:
        return [one(jobs[0])]
    from multiprocessing import get_context
    with get_context('fork').Pool(min(len(jobs), max(1, os.cpu_count() or 1), 4)) as p:
        return p.map(one, jobs, 1)


def tries(all_, given, region, out):
    jobs = []
    for t in all_[:8]:
        o = ready({**given, **t}, region)
        k = 3 if o['px'] >= 2.5 else 2
        o['size'], o['px'] = [v // k for v in o['size']], o['px'] / k
        jobs.append((o, None))
    pics = many(jobs)
    w, h = max(p.width for p in pics), max(p.height for p in pics)
    cols = min(len(pics), 4 if h > w else 2)
    rows = -(-len(pics) // cols)
    s = Image.new('RGB', (cols * (w + 16) + 16, rows * (h + 44) + 16), '#ffffff')
    d = ImageDraw.Draw(s)
    for i, p in enumerate(pics):
        x, y = 16 + i % cols * (w + 16), 16 + i // cols * (h + 44)
        s.paste(p, (x, y))
        d.text((x, y + p.height + 5), str(i + 1), fill='#111', font=ImageFont.load_default(20))
        words = ' '.join(f'{k} {json.dumps(v, ensure_ascii=False)}' for k, v in all_[i].items()).replace('"', '')
        d.text((x + 24, y + p.height + 10), words[:w // 7], fill='#555', font=ImageFont.load_default(13))
    s.save(os.path.join(out, 'try.png'))


def main(a):
    if len(a) < 2 or a[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if a and a[0] in ('-h', '--help') else 2
    region, out, t = a[0], a[1], time.time()
    try:
        text = a[2] if len(a) > 2 else '{}'
        try:
            o = json.loads(open(text).read() if os.path.isfile(text) else text)
        except ValueError as e:
            raise Plain(f'The third word has to be json, or a file with it: {e}')
        os.makedirs(out, exist_ok=True)
        t_, views = o.pop('try', None), o.pop('views', None)
        if t_:
            tries(t_, o, region, out)
        if views:
            many([(ready({**o, **v}, region), os.path.join(out, n)) for n, v in views.items()])
        if not t_ and not views:
            many([(ready(o, region), out)])
    except Plain as e:
        print(f'map.py: {e}', file=sys.stderr)
        return 1
    print(f'{out}: {round(time.time() - t, 1)} s, {round(sum(os.times()[:4]), 1)} s of computing')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
