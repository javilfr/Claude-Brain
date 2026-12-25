"""The sky of a cold clear morning over the Wadden Sea: long low banks that thin out upwards, the sun from the right."""
import numpy as np, cv2
from land import fbm, vnoise, smooth
from hand import hexc


def sky(view, scale):
    h, w = int(round(view['h'] * scale)), int(round(view['w'] * scale))
    hz = int(view['hy'] * scale) + 6
    y, x = np.mgrid[0:hz, 0:w].astype(np.float64)
    dx = (x / scale - view['hx']) / view['f']; dz = np.maximum((view['hy'] - y / scale) / view['f'], .0015)
    el = np.degrees(np.arctan(dz / np.sqrt(1 + dx ** 2)))
    st = [(0, '#f8e3b8'), (1.6, '#f7e6c4'), (4.5, '#e6e6d2'), (9, '#b9d9de'), (15, '#8fc3dd'), (22, '#6fafd6'), (32, '#5a9dcd')]
    e = [s[0] for s in st]; c = np.array([hexc(s[1]) for s in st])
    T = np.stack([np.interp(el + 1.2 * dx * 2, e, c[:, i]) for i in range(3)], -1)
    # the layer of clouds, seen from below, drawn out across the view
    H = 1.0; px = dx / dz * H; py = 1 / dz * H
    def dens(px, py):
        warp = fbm(px * .35, py * .35, 3, 201)
        big = fbm(px * .23 + .5 * warp, py * .50 + .4 * warp, 4, 211)
        cell = fbm(px * 1.15 + warp, py * 2.3 + warp, 5, 221, .55)
        cov = np.interp(el, [0, 2, 5, 9, 13, 17, 21], [.02, .10, .15, .06, -.10, -.32, -.8])
        return big * .75 + cell * .48 + cov
    d = dens(px, py)
    a = smooth(.06, .34, d)
    ds = dens(px + .22, py - .10)
    lit = smooth(-.16, .20, d - ds)
    thick = smooth(.2, .75, d)
    hi, mid, lo = hexc('#fffaf0'), hexc('#f3dcc4'), hexc('#a9b4cf')
    low = smooth(9, 1.5, el)[..., None]
    lo = lo * (1 - low) + hexc('#c9b6bd') * low
    s = (lit * (1 - .35 * thick))[..., None]
    cl = np.where(s > .5, mid + (hi - mid) * (s - .5) * 2, lo + (mid - lo) * s * 2)
    T = T * (1 - a[..., None] * .95) + cl * a[..., None] * .95
    # high thin feathers, few
    f = smooth(.12, .6, fbm(px * .5 + 4, py * 2.6 + .8 * fbm(px * .4, py * .4, 3, 5), 5, 251, .6)) * smooth(8, 13, el) * smooth(25, 15, el) * .55
    T = T * (1 - f[..., None]) + hexc('#f4f1ea') * f[..., None]
    out = np.zeros((h, w, 3), np.float32); out[:hz] = T; out[hz:] = T[-1:]
    # direction: strokes lie along the banks, which lie along the horizon
    return np.clip(out, 0, 1)
