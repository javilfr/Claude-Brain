"""world.py: what every hand needs and none should make twice: colours, lines, noise, true mountains, the sun, fonts, cut-outs.

  from world import rgb, mix, curve, ribbon, noise, panorama, sun, font, cutout, outline

COLOURS   rgb('#c33') or rgb((200, 60, 50)) or rgb((.8, .2, .2))     three numbers 0..1 (float32)
          mix(a, b, t)             between two colours as the eye sees it (t 0..1, a number or an array)
          lighter(c, k)            k > 0 towards white, k < 0 towards dark, the hue kept;  hexa(c) -> '#rrggbb'
LINES     curve(points, n=8, closed=False)     a smooth line through a few points, n steps between two
          ribbon(points, w0, w1=None, mid=None)  the outline of a stroke: width at its start, end and middle
          spaced(points, step)     the same line with points at equal distance
          inside(points, outline)  which of the points lie inside
NOISE     noise(h, w, scale, seed, octaves=1)  soft random field, about -1..1; scale = size of its spots in pixels, a number or (y, x)
          even(field)              the same field with all values 0..1 equally frequent (a threshold t then covers the share t)
PLACES    p = panorama(lat, lon, az0, az1, eye=2, step=.1, near=150, far=60000)
             what one sees from that spot, from compass direction az0 to az1 (degrees, 180 = south; az1 may be over 360).
             Heights are fetched once and kept. eye = metres above the ground. In the sea or on a lake the ground is the water.
             p.dist, p.height, p.gx, p.gy    pictures (row 0 is the top, a pixel is `step` degrees): metres away, metres high, slope to east and south; nan = sky
             p.az, p.el                      the direction of each column, the angle of each row over the horizon
             p.layers(5)      [(line, metres), ...] far to near: each line runs over the whole width, so it can be filled downwards: for paper, cloth, lino
             p.ridges()       [(line, metres), ...] the edges one would draw with a pen, far to near, each only where it is seen
             p.light(azimuth, height)        how the sun falls on it, 0..1, same size as p.dist
             p.place(line, x0, x1, y, lift=1)   a line put on the picture: from x0 to x1, horizon at y; lift 1.2 makes mountains as high as one remembers them
          heights(lat, lon, km, w, h)     a map of metres above the sea, w x h pixels, north up, km wide: contour lines, relief, coasts
          sun(lat, lon, '2025-10-14T09:00+02:00') -> (azimuth, height) in degrees; under -6 it is night
FONTS     font('Josefin Sans', 600, italic=False) -> path of the .ttf from Google Fonts, fetched once
CUT-OUTS  cutout(path, size=None) -> array (h, w, 4), colour and clearness 0..1, trimmed to the thing; size = longest side in pixels
          outline(mask, smooth=2, least=.002) -> [points, ...] the outlines of a mask, the largest first, crumbs left out
ONE EYE   e = Eye(at=(0, -20, 48), look=(0, 25, 0), wide=30, sun=(-60, 25))     a table, a floor, a street seen from one spot, everything in its true size.
             Any one measure (cm, m): x to the right, y away from you, z up. at: where the eye is; look: the spot in the middle of the picture;
             wide: how many degrees the picture's width shows (phone 25 to 45; a wide room 60). w=390, mid=(195, 422): its width in points and where `look` lies; the computer's: w=1440, mid=(720, 450). sun=(from where, how high): 0 it stands behind the things and shines
             towards you, 90 at the right, -90 at the left, 180 at your back; or lamp=(x, y, z).
             e.p(points)                  spots (x, y) or (x, y, z) -> points of the picture;  e.on(px, py, z=0) the other way;  e.size((x, y, z)) points for one measure there
             e.flat(shape, at, turn=0, thick=0)   what lies: a card, a book, a rug, letters; shape in its own measure round (0, 0) -> its outlines: [side, top] or [top]
             e.stand(shape, at, turn=0)   what stands and is flat: a sign, a window, a cut-out: (across, up), foot at 0 -> its outline
             e.turned([(radius, height), ...], at)   what a potter turns: cup, pot, can, bottle, chip, lamp -> .body .top .foot .rings(heights) outlines; .left of the light 0..1
             e.box(at, w, d, h, turn=0)   -> [(outline, light 0..1), ...] of the sides one sees, far to near
             e.shadow(points or a turned body, z=0)   the outline of what it throws on the level z;  e.cast(outline, foot) the same for a figure already drawn, foot = its spot in the picture
LOOKING   look(out, picture, (x, y), (x, y, photo), ...)   one small sheet instead of five large pictures: the whole at a phone's size, beside it
             up to six places at more than double size, each with its photograph, if one is given. The same from a shell:
             python3 LOOK/hands/world.py look try.png 200,300 90,600,ref/goose.jpg --out look.jpg      several pictures: each whole, side by side
PIECES    lay(path, piece, x, y, w, h, px)       what any hand's piece() gives, its upper left corner at x, y of a clear picture of w x h points: as scene.py wants it

Everything fetched lies in ~/.cache/look. Heights: Terrain Tiles on AWS (Mapzen, SRTM, EU-DEM and others; name them in credits.json)."""
import os, re, sys, math, time, hashlib, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import need
import numpy as np, cv2
cv2.setNumThreads(1)
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'look')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; picture tool)'}


def fetch(url, path, tries=4):
    """A file from the net, once; the path of the copy."""
    if os.path.exists(path) and os.path.getsize(path):
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for k in range(tries):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            part = f'{path}.{os.getpid()}.{id(data)}'
            with open(part, 'wb') as f:
                f.write(data)
            os.replace(part, path)
            return path
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404) or k == tries - 1:
                raise
            time.sleep(min(30, int(e.headers.get('retry-after') or 2 + 2 * k)))
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(1 + k)


# ---------------------------------------------------------------- colours
def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = ''.join(x * 2 for x in c) if len(c) == 3 else c
        return np.float32([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    whole = isinstance(c, (tuple, list)) and max(c) > 1      # (200, 60, 50)
    a = np.asarray(c, np.float32)[..., :3]
    return a / 255 if whole or (isinstance(c, np.ndarray) and c.dtype == np.uint8) else a


def hexa(c):
    return '#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in np.clip(rgb(c), 0, 1))


_M1 = np.float32([[.4122215, .5363325, .0514460], [.2119035, .6806995, .1073970], [.0883025, .2817188, .6299787]])
_M2 = np.float32([[.2104543, .7936178, -.0040721], [1.9779985, -2.4285922, .4505937], [.0259040, .7827718, -.8086758]])
_I1, _I2 = np.linalg.inv(_M1).astype(np.float32), np.linalg.inv(_M2).astype(np.float32)


def to_lab(c):
    """sRGB 0..1 -> OKLab: lightness, green to red, blue to yellow; equal steps look equal."""
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(l @ _M1.T) @ _M2.T


def from_lab(q):
    l = np.clip((np.asarray(q, np.float32) @ _I2.T) ** 3 @ _I1.T, 0, 1)
    return np.clip(np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055), 0, 1).astype(np.float32)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    t = t[..., None] if t.ndim else t
    return from_lab(to_lab(rgb(a)) * (1 - t) + to_lab(rgb(b)) * t)


def lighter(c, k):
    q = to_lab(rgb(c)).copy()
    q[..., 0] += k * ((1 - q[..., 0]) if k > 0 else q[..., 0])
    q[..., 1:] *= 1 - .55 * abs(k)
    return from_lab(q)


# ---------------------------------------------------------------- lines
def curve(points, n=8, closed=False):
    p = np.asarray(points, np.float32)
    k = len(p)
    if k < 3 and not closed:
        return np.stack([np.linspace(p[0, j], p[-1, j], n + 1) for j in (0, 1)], 1).astype(np.float32)
    i = np.arange(k if closed else k - 1)
    at = (lambda j: p[j % k]) if closed else (lambda j: p[np.clip(j, 0, k - 1)])
    a, b, c, d = (at(i + j)[:, None] for j in (-1, 0, 1, 2))
    t = np.linspace(0, 1, n, endpoint=False, dtype=np.float32)[None, :, None]
    q = (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)).reshape(-1, 2)
    return (q if closed else np.concatenate([q, p[-1:]])).astype(np.float32)


def ribbon(points, w0, w1=None, mid=None):
    p = np.asarray(points, np.float32)
    w1 = w0 if w1 is None else w1
    if len(p) < 2:
        return p
    d = np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-4, np.linalg.norm(n, axis=1))[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    w = np.interp(s / max(s[-1], 1e-6), [0, .5, 1], [w0, (w0 + w1) / 2 if mid is None else mid, w1])[:, None] / 2
    return np.concatenate([p + n * w, (p - n * w)[::-1]]).astype(np.float32)


def spaced(points, step):
    p = np.asarray(points, np.float32)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(2, int(round(s[-1] / step)) + 1))
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1).astype(np.float32)


def inside(points, shape):
    q = np.atleast_2d(np.asarray(points, np.float64))
    a = np.asarray(shape, np.float64)
    b = np.roll(a, -1, 0)
    x, y = q[:, :1], q[:, 1:2]
    dy = np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1])
    hit = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / dy + a[:, 0])
    return hit.sum(1) % 2 == 1


# ---------------------------------------------------------------- noise
def noise(h, w, scale, seed=0, octaves=1):
    r = np.random.default_rng(seed)
    sy, sx = scale if isinstance(scale, (tuple, list)) else (scale, scale)
    out, a, t = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        sy, sx = max(1.0, sy), max(1.0, sx)
        g = r.normal(size=(int(h / sy) + 5, int(w / sx) + 5)).astype(np.float32)
        m = np.float32([[1 / sx, 0, 1.5], [0, 1 / sy, 1.5]])
        out += a * cv2.warpAffine(g, m, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        t, a, sy, sx = t + a * a, a / 2, sy / 2, sx / 2
    return out * (.9 / math.sqrt(t))


def even(field):
    f = np.asarray(field, np.float32)
    s = np.sort(f.ravel()[::max(1, f.size // 60000)])
    return np.interp(f, s, np.linspace(0, 1, len(s))).astype(np.float32)


# ---------------------------------------------------------------- places
def _tile(z, x, y):
    p = os.path.join(CACHE, 'heights', f'{z}_{x}_{y}.png')
    for _ in range(2):
        try:
            fetch(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', p)
        except urllib.error.HTTPError:
            return np.zeros((256, 256), np.float32)
        a = cv2.imread(p)
        if a is not None:
            a = a.astype(np.float32)
            return a[..., 2] * 256 + a[..., 1] + a[..., 0] / 256 - 32768
        os.remove(p)
    return np.zeros((256, 256), np.float32)


def _heights(z, X, Y, blur):
    """Height and slope (metres per pixel, east and south) at world pixels X, Y of zoom z, with only the tiles that are touched."""
    pad = 6
    want = set()
    for dx in (-pad, pad):
        for dy in (-pad, pad):
            want |= set(np.unique(((X + dx) // 256).astype(np.int64) * 1000000 + ((Y + dy) // 256).astype(np.int64)).tolist())
    want = [(k // 1000000, k % 1000000) for k in want]
    x0, y0 = min(k[0] for k in want), min(k[1] for k in want)
    nx, ny = max(k[0] for k in want) - x0 + 1, max(k[1] for k in want) - y0 + 1
    A = np.zeros((ny * 256, nx * 256), np.float32)
    with ThreadPoolExecutor(6) as ex:
        for (x, y), a in zip(want, ex.map(lambda k: _tile(z, *k), want)):
            A[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
    G = cv2.GaussianBlur(A, (0, 0), blur * 1.5)
    u, v = (X - x0 * 256 - .5).astype(np.float32), (Y - y0 * 256 - .5).astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), blur)
    f = lambda a: cv2.remap(a, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f(A), f(cv2.Sobel(G, cv2.CV_32F, 1, 0, scale=1 / 8)), f(cv2.Sobel(G, cv2.CV_32F, 0, 1, scale=1 / 8))


def panorama(lat, lon, az0, az1, eye=2.0, step=.1, near=150, far=60000):
    key = hashlib.md5(repr((3, lat, lon, az0, az1, eye, step, near, far)).encode()).hexdigest()[:16]
    path = os.path.join(CACHE, 'panorama', key + '.npz')
    if os.path.exists(path):
        try:
            with np.load(path) as d:
                return Panorama(**{k: d[k] for k in d.files})
        except Exception:
            os.remove(path)
    az = np.linspace(az0, az1, int(round((az1 - az0) / step)) + 1)
    world = lambda z: ((lon + 180) / 360 * 2 ** z * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z * 256)
    metres = lambda z: 156543.034 * math.cos(math.radians(lat)) / 2 ** z
    x, y = world(13)
    ground = float(_heights(13, np.float64([[x]]), np.float64([[y]]), .8)[0][0, 0])
    D, H, U, V = [], [], [], []
    s, c = np.sin(np.radians(az))[:, None], np.cos(np.radians(az))[:, None]
    for z, a, b, d in ((13, near, 12000, 9), (12, 12000, 28000, 20), (10, 28000, far, 60)):
        a, b = max(a, near), min(b, far)
        if a >= b:
            continue
        ds, m, (x, y) = np.arange(a, b, d, dtype=np.float64), metres(z), world(z)
        parts = [_heights(z, x + ds * s[i:i + 400] / m, y - ds * c[i:i + 400] / m, .8) for i in range(0, len(az), 400)]
        h, gx, gy = (np.concatenate([p[j] for p in parts]) for j in range(3))
        D.append(ds), H.append(h), U.append(gx / m), V.append(gy / m)
    D = np.concatenate(D)
    H, U, V = (np.concatenate(q, 1) for q in (H, U, V))
    el = np.degrees(np.arctan2(H - ground - eye - D * D / (2 * 6371000 * 1.16), D))
    top = np.maximum.accumulate(el, 1)
    rows = np.arange(min(-.5, max(-12., float(el[:, 0].min()))), max(1., float(top[:, -1].max())) + step * 3, step)[::-1]
    out = {k: np.full((len(rows), len(az)), np.nan, np.float32) for k in ('dist', 'height', 'gx', 'gy')}
    for i in range(len(az)):
        k = np.searchsorted(top[i], rows)
        ok = k < len(D)
        k = k[ok]
        for n, a in (('dist', D), ('height', H[i]), ('gx', U[i]), ('gy', V[i])):
            out[n][ok, i] = a[k]
    out.update(az=az.astype(np.float32), el=rows.astype(np.float32), ground=np.float32(ground))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path[:-4] + f'.{os.getpid()}.npz', **out)
    os.replace(path[:-4] + f'.{os.getpid()}.npz', path)
    return Panorama(**out)


class Panorama:
    def __init__(s, dist, height, gx, gy, az, el, ground):
        s.dist, s.height, s.gx, s.gy, s.az, s.el, s.ground = dist, height, gx, gy, az, el, float(ground)
        s.step = float(az[1] - az[0])

    def __getitem__(s, k):
        return getattr(s, k)

    def _line(s, cols, rows):
        return np.stack([s.az[cols], np.interp(rows, np.arange(len(s.el)), s.el)], 1).astype(np.float32)

    def _top(s, m):
        r = np.where(m.any(0), m.argmax(0), len(s.el) - 1).astype(np.float32)
        return r if len(r) < 5 else cv2.GaussianBlur(r[None], (5, 1), .8)[0]

    def layers(s, n=5):
        d = s.dist[np.isfinite(s.dist)]
        d = d[d > 200] if (d > 200).any() else d
        if not len(d):
            return []
        edge = np.exp(np.quantile(np.log(d), np.linspace(0, 1, n + 1)))
        out = []
        for a, b in zip(edge[:-1], edge[1:]):
            m = np.isfinite(s.dist) & (s.dist <= b)
            band = s.dist[m & (s.dist >= a)]
            out.append((s._line(np.arange(len(s.az)), s._top(m)), float(np.median(band)) if len(band) else float(b)))
        return out[::-1]

    def ridges(s, least=1.2):
        """least: shortest line, in degrees"""
        d = np.where(np.isfinite(s.dist), s.dist, 1e6)
        up = np.vstack([np.full((1, d.shape[1]), 1e6, np.float32), d[:-1]])
        j = (up > d * 1.06 + 110) & (d < 9e5)
        n, lab = cv2.connectedComponents(cv2.dilate(j.astype(np.uint8), np.ones((5, 1), np.uint8)), connectivity=8)
        ys, xs = np.nonzero(j)
        g = lab[ys, xs]
        o = np.lexsort((ys, xs, g))
        ys, xs, g = ys[o], xs[o], g[o]
        out = []
        for q in np.split(np.arange(len(g)), np.nonzero(np.diff(g))[0] + 1):
            if not len(q):
                continue
            u, k = np.unique(xs[q], return_index=True)
            if len(u) * s.step < least:
                continue
            r = ys[q][k].astype(np.float32)
            r2 = cv2.GaussianBlur(r[None], (3, 1), .8)[0] if len(r) > 3 else r
            out.append((s._line(u, r2), float(np.median(d[ys[q][k], u]))))
        return sorted(out, key=lambda q: -q[1])

    def light(s, azimuth, height):
        a, e = math.radians(azimuth), math.radians(height)
        l = (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
        return np.clip((-s.gx * l[0] - s.gy * l[1] + l[2]) / np.sqrt(s.gx ** 2 + s.gy ** 2 + 1), 0, 1)

    def place(s, line, x0, x1, y, lift=1.0):
        k = (x1 - x0) / (s.az[-1] - s.az[0])
        q = np.asarray(line, np.float32)
        return np.stack([x0 + (q[:, 0] - s.az[0]) * k, y - q[:, 1] * k * lift], 1).astype(np.float32)


def heights(lat, lon, km, w, h):
    """a map: metres above the sea on a picture of w x h, north up, `km` wide, its middle at lat, lon"""
    m = km * 1000 / w
    z = int(np.clip(math.floor(math.log2(156543.034 * math.cos(math.radians(lat)) / m) + .5), 5, 14))
    k = m / (156543.034 * math.cos(math.radians(lat)) / 2 ** z)
    x, y = (lon + 180) / 360 * 2 ** z * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z * 256
    X, Y = np.meshgrid(x + (np.arange(w) - w / 2) * k, y + (np.arange(h) - h / 2) * k)
    return _heights(z, X, Y, max(.6, 1 / k * .5 if k < 1 else .6))[0]


def sun(lat, lon, when):
    t = datetime.fromisoformat(when.replace('Z', '+00:00')) if isinstance(when, str) else when
    if t.tzinfo is None:
        raise ValueError("say the time zone too: '2025-10-14T09:00+02:00'")
    t = t.astimezone(timezone.utc)
    h = t.hour + t.minute / 60 + t.second / 3600
    g = 2 * math.pi / 365 * (t.timetuple().tm_yday - 1 + (h - 12) / 24)
    eq = 229.18 * (7.5e-5 + .001868 * math.cos(g) - .032077 * math.sin(g) - .014615 * math.cos(2 * g) - .040849 * math.sin(2 * g))
    de = (.006918 - .399912 * math.cos(g) + .070257 * math.sin(g) - .006758 * math.cos(2 * g) + .000907 * math.sin(2 * g)
          - .002697 * math.cos(3 * g) + .00148 * math.sin(3 * g))
    ha, la = math.radians((h * 60 + eq + 4 * lon) / 4 - 180), math.radians(lat)
    e = math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(ha))
    a = math.atan2(-math.sin(ha), math.tan(de) * math.cos(la) - math.sin(la) * math.cos(ha))
    return math.degrees(a) % 360, math.degrees(e)


# ---------------------------------------------------------------- fonts
def font(name, weight=400, italic=False):
    path = os.path.join(CACHE, 'fonts', f"{name.replace(' ', '')}-{weight}{'i' if italic else ''}.ttf")
    if os.path.exists(path):
        return path
    fam = urllib.parse.quote_plus(name)
    axes = (f':ital,wght@1,{weight}' if italic else f':wght@{weight}', ':ital@1' if italic else '', '')
    for q in axes:                                  # a font of one weight does not answer to others
        try:
            css = urllib.request.urlopen(urllib.request.Request(f'https://fonts.googleapis.com/css2?family={fam}{q}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 400:
                continue
            raise
        return fetch(re.findall(r'url\((https://[^)]+\.ttf)\)', css)[-1], path)
    raise ValueError(f'Google Fonts has no {name!r}')


# ---------------------------------------------------------------- cut-outs
def cutout(path, size=None):
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255
    m = a[..., 3] > .1
    if m.all() or not m.any():
        raise ValueError(f'{path} has no clear ground: cut the thing out first with cut.py')
    r, c = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    a = a[r[0]:r[-1] + 1, c[0]:c[-1] + 1].copy()
    a[..., :3] *= a[..., 3:]                       # no colour of the ground at the rim
    if size:
        k = size / max(a.shape[:2])
        a = cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    a[..., :3] /= np.maximum(a[..., 3:], 1e-3)
    return np.clip(a, 0, 1)


def outline(mask, smooth=2, least=.002):
    m = np.asarray(mask, np.float32)
    m = m / 255 if m.max() > 1 else m
    m = np.pad(m, 6)                               # what touches the rim closes too
    if smooth:
        m = cv2.GaussianBlur(m, (0, 0), smooth)
    k = 4                                          # finer than a pixel, so that curves have no steps
    n = k if max(m.shape) < 700 else 1
    big = cv2.resize(m, None, fx=n, fy=n, interpolation=cv2.INTER_LINEAR) if n > 1 else m
    cs, _ = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cs = sorted((c[:, 0].astype(np.float32) for c in cs if cv2.contourArea(c) > least * big.size), key=lambda c: -cv2.contourArea(c))
    return [cv2.approxPolyDP(c[:, None], .5 if n > 1 else .4, True)[:, 0] / n - 6 + (.5 / n) for c in cs]


def lay(path, piece, x, y, w, h, px):
    from PIL import Image
    a = np.asarray(piece)
    a = a if a.dtype == np.uint8 else (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    im = Image.new('RGBA', (round(w * px), round(h * px)), 0)
    im.paste(Image.fromarray(a), (round(x * px), round(y * px)))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    im.save(path, compress_level=1)


class Eye:
    """Everything that lies, stands and is held in one picture, seen from one spot, in its true size, in one light."""
    def __init__(s, at=(0, -20, 48), look=(0, 25, 0), wide=30, sun=(-60, 25), lamp=None, w=390, mid=(195, 422)):
        s.at = np.float64(at); d = np.float64(look) - s.at; s.fwd = d / np.linalg.norm(d); r = np.cross(s.fwd, (0, 0, 1.)); s.right = r / np.linalg.norm(r)
        s.up = np.cross(s.right, s.fwd); s.f = w / 2 / math.tan(math.radians(wide) / 2); s.mid = mid; s.lamp = None if lamp is None else np.float64(lamp)
        a, h = math.radians(sun[0]), math.radians(max(2, sun[1])); s.ray = -np.float64([math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)])
    @staticmethod
    def _3(q, z=0.):
        q = np.atleast_2d(np.asarray(q, np.float64)); return q if q.shape[1] == 3 else np.c_[q, np.full(len(q), float(z))]
    def p(s, pts):
        q = s._3(pts) - s.at; d = np.maximum(q @ s.fwd, 1e-3); return np.stack([s.mid[0] + s.f * (q @ s.right) / d, s.mid[1] - s.f * (q @ s.up) / d], 1).astype(np.float32)
    def _way(s, x, y): v = s.fwd + s.right * (x - s.mid[0]) / s.f + s.up * (s.mid[1] - y) / s.f; return v
    def on(s, x, y, z=0.):
        v = s._way(x, y)
        if abs(v[2]) < 1e-6 or (z - s.at[2]) / v[2] <= 0: raise ValueError('that point of the picture lies over the horizon')
        return tuple(float(k) for k in (s.at + v * (z - s.at[2]) / v[2]))
    def size(s, at): return float(s.f / max(1e-3, (s._3([at])[0] - s.at) @ s.fwd))
    @staticmethod
    def _turn(shape, at, turn):
        q, a = np.asarray(shape, np.float64), math.radians(turn); c, i = math.cos(a), math.sin(a); return np.stack([at[0] + q[:, 0] * c - q[:, 1] * i, at[1] + q[:, 0] * i + q[:, 1] * c], 1)
    def flat(s, shape, at, turn=0, thick=0.):
        z = float(at[2]) if len(at) > 2 else 0.; q = s._turn(shape, at, turn); top = s.p(s._3(q, z + thick))
        return [_hull([s.p(s._3(q, z)), top], whole=False), top] if thick else [top]
    def stand(s, shape, at, turn=0):
        q = np.asarray(shape, np.float64); a = math.radians(turn); z = float(at[2]) if len(at) > 2 else 0.
        return s.p(np.stack([at[0] + q[:, 0] * math.cos(a), at[1] + q[:, 0] * math.sin(a), z + q[:, 1]], 1))
    def turned(s, profile, at, n=48): return Turned(s, profile, at, n)
    def to_light(s, at): v = -s.ray if s.lamp is None else s.lamp - np.float64(at); return v / np.linalg.norm(v)
    def box(s, at, w, d, h, turn=0):
        z = float(at[2]) if len(at) > 2 else 0.; q = s._turn([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], at, turn); lo, hi = s._3(q, z), s._3(q, z + h); out = []
        for f in [np.stack([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]]) for i in range(4)] + [hi]:
            m = f.mean(0); k = np.cross(f[1] - f[0], f[2] - f[0]); k /= np.linalg.norm(k) + 1e-12
            if k @ (s.at - m) > 0: out.append((s.p(f), float(.35 + .65 * max(0., k @ s.to_light(m))), float(np.linalg.norm(s.at - m))))
        return [(o, l) for o, l, _ in sorted(out, key=lambda v: -v[2])]
    def _fall(s, q, z):
        q = s._3(q); h = q[:, 2] - z
        if s.lamp is None: return q[:, :2] + s.ray[None, :2] * (h / -s.ray[2])[:, None]
        k = np.clip((s.lamp[2] - z) / np.maximum(s.lamp[2] - q[:, 2], 1e-3), 0, 12)[:, None]; return s.lamp[None, :2] + (q[:, :2] - s.lamp[None, :2]) * k
    def shadow(s, what, z=0.):
        rows = [r for r in what.pts] if isinstance(what, Turned) else [s._3(what)]
        return _hull([s.p(s._3(s._fall(r, z), z)) for r in rows], whole=len(rows) == 1)
    def cast(s, shape, foot, z=0.):
        """the shadow of something already drawn that stands upright at the point `foot` of the picture; what is under the foot falls on the foot"""
        o = np.float64(s.on(*foot, z)); n = np.float64([s.fwd[0], s.fwd[1], 0]); n /= np.linalg.norm(n); q = []
        for x, y in np.asarray(shape, np.float64): v = s._way(x, y); g = s.at + v * ((o - s.at) @ n) / (v @ n); g[2] = max(g[2], z); q.append(g)
        q = np.array(q); b = (s.ray if s.lamp is None else o - s.lamp)[:2]; b = np.float64([-b[1], b[0], 0]) / (np.linalg.norm(b) + 1e-9); b = -b if b @ s.right < -1e-6 or (abs(b @ s.right) <= 1e-6 and b @ n < 0) else b
        wide = (q - o) @ s.right; up = np.clip((q[:, 2] - z) / (.3 * float(np.ptp(q[:, 2])) + 1e-9), 0, 1)[:, None]; k = s.right * (1 - up) + b * up      # a body is round: from the feet upwards it turns towards the light
        q[:, :2] = o[None, :2] + (wide[:, None] * k / np.linalg.norm(k, axis=1)[:, None])[:, :2]; return s.p(s._3(s._fall(q, z), z))


class Turned:
    def __init__(s, e, profile, at, n):
        z = float(at[2]) if len(at) > 2 else 0.; t = np.linspace(0, 2 * math.pi, n, endpoint=False); s.e, s.at, s.z, s.t, s.profile = e, at, z, t, np.float64(profile)
        s.pts = [s._ring(r, h) for r, h in s.profile]; s.body = _hull([e.p(r) for r in s.pts], whole=False); s.top, s.foot = e.p(s.pts[-1]), e.p(s.pts[0]); s.left = float(.5 - .5 * (e.to_light(e._3([at], z)[0]) @ e.right))
    def _ring(s, r, h): return np.stack([s.at[0] + r * np.cos(s.t), s.at[1] + r * np.sin(s.t), np.full(len(s.t), s.z + h)], 1)
    def rings(s, heights): return [s.e.p(s._ring(np.interp(h, s.profile[:, 1], s.profile[:, 0]), h)) for h in heights]


def _hull(rows, whole=True):
    """one outline round outlines that follow each other: round all of them, or round each with the next"""
    pairs = [np.vstack(rows)] if whole or len(rows) < 2 else [np.vstack(rows[i:i + 2]) for i in range(len(rows) - 1)]; hulls = [cv2.convexHull(q.astype(np.float32))[:, 0] for q in pairs]
    if len(hulls) == 1: return hulls[0]
    a = np.vstack(hulls); o = a.min(0) - 2; k = min(8., 3000 / max(1., float(np.ptp(a, 0).max()))); wh = np.ceil((a.max(0) - o + 2) * k).astype(int); m = np.zeros((wh[1] + 1, wh[0] + 1), np.uint8)
    for h in hulls: cv2.fillPoly(m, [np.round((h - o) * k).astype(np.int32)], 255)
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); return (cv2.approxPolyDP(c, .6, True)[:, 0] / k + o).astype(np.float32)


def look(out, *what, span=150, side=400):
    """pictures (paths) and places (x, y[, photo]) in points of the last picture named before them"""
    from PIL import Image
    fit = lambda im, w, h: im.resize((max(1, round(im.width * min(w / im.width, h / im.height))), max(1, round(im.height * min(w / im.width, h / im.height)))), Image.LANCZOS)
    whole, spots, k, im = [], [], 1, None
    for q in what:
        if isinstance(q, (str, os.PathLike)):
            im = Image.open(q).convert('RGB')
            wide = im.width > im.height
            k = im.width / (1440 if wide else 390)
            whole.append(fit(im, 760 if wide else 390, 844))
            continue
        x, y = (min(max(float(v), span / 2), m / k - span / 2) for v, m in zip(q, im.size))
        box = [round(v * k) for v in (x - span / 2, y - span / 2, x + span / 2, y + span / 2)]
        spots.append(im.crop(box).resize((side, side), Image.LANCZOS))
        if len(q) > 2:
            spots.append(fit(Image.open(q[2]).convert('RGB'), side, side))
    cols = min(3, math.ceil(len(spots) / 2))
    w = sum(i.width + 10 for i in whole) + cols * (side + 10)
    h = max([i.height for i in whole] + [math.ceil(len(spots) / max(1, cols)) * (side + 10)])
    s = Image.new('RGB', (w, h), (128, 128, 128))
    x = 0
    for i in whole:
        s.paste(i, (x, 0))
        x += i.width + 10
    for n, i in enumerate(spots):                  # a place and its photograph stand beside each other
        s.paste(i, (x + n % cols * (side + 10), n // cols * (side + 10)))
    s.save(out, quality=88)
    return out


if __name__ == '__main__' and sys.argv[1:2] == ['look']:
    arg, out = sys.argv[2:], 'look.jpg'
    if '--out' in arg:
        out = arg[arg.index('--out') + 1]
        del arg[arg.index('--out'):arg.index('--out') + 2]
    spot = lambda a: re.fullmatch(r'([\d.]+),([\d.]+)(?:,(.+))?', a)
    print(look(out, *[(float(m[1]), float(m[2]), *([m[3]] if m[3] else [])) if (m := spot(a)) else a for a in arg]))
elif __name__ == '__main__':                       # a quick look at everything
    t = time.time()
    p = panorama(46.4215, 9.7455, 184, 230)
    print('Lake Sils', p.dist.shape, 'ground', p.ground, 'ridges', len(p.ridges()), 'layers', [round(d) for _, d in p.layers(5)], round(time.time() - t, 1), 's')
    print('sun', sun(46.4215, 9.7455, '2025-10-14T09:00+02:00'))
    print(font('Josefin Sans', 600), font('Federo'), hexa(mix('#f00', '#00f', .5)), hexa(lighter('#285a8c', .4)))
    im = np.ones((420, 900, 3), np.float32)
    for q, d in p.layers(6):
        a = p.place(q, 0, 900, 380, 1.2)
        cv2.fillPoly(im, [np.int32(np.vstack([a, [[900, 420], [0, 420]]]))], mix('#24324a', '#cfe0ea', min(1, d / 14000)).tolist()[::-1])
    for q, d in p.ridges():
        cv2.polylines(im, [np.int32(p.place(q, 0, 900, 380, 1.2))], False, (0, 0, .5), 1, cv2.LINE_AA)
    m = np.zeros((100, 100), np.uint8)
    cv2.circle(m, (50, 50), 30, 255, -1)
    o = outline(m)[0]
    print('outline', len(o), o.min(0), o.max(0), 'inside', inside([[50, 50], [5, 5]], o))
    out = os.path.join(CACHE, 'world.png')
    cv2.imwrite(out, (im * 255).astype(np.uint8))
    print(out)
