"""The lie of the land as formulas: heights and colours of marsh, creek, dike, dunes; where pegs, rod, gauge and the far things stand."""
import json, os, numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
MARSH, WATER = -6.6, -7.06
SUN = (128., 11.)            # degrees to the right of the view's axis, height
RIBE = (62., 420., .92); TRAIN = (-22., 405., 1.35); TRAINZ = -1.2; MEN = (-68., 300., 1.22)
_r = np.random.default_rng(5); _N = [gaussian_filter(_r.standard_normal((512, 512)), s, mode='wrap') for s in (1.6, 5, 14)]; _N = [n / n.std() for n in _N]
def noise(x, y, size, k=0):
    """smooth noise, about `size` metres from hill to hill"""
    n = _N[1]; u = (np.asarray(x) / size * 14 + 37 * k) % 512; v = (np.asarray(y) / size * 14 + 91 * k) % 512; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; I, J = (i + 1) % 512, (j + 1) % 512
    return (n[i, j] * (1 - a) + n[I, j] * a) * (1 - b) + (n[i, J] * (1 - a) + n[I, J] * a) * b
def curve(P, n=1500):
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T) ** .6)]; return CubicSpline(t, P)(np.linspace(0, t[-1], n))
# x, y, half width of the water
CREEK = curve([(-60, 9, 2.6), (-42, 14.5, 2.3), (-27, 14.2, 2.), (-16, 17, 1.9), (-8, 20.6, 1.9), (0, 23.6, 1.9), (5.6, 28.5, 2.), (4, 34.5, 2.1), (-4, 39, 2.3), (-9.5, 46, 2.5), (-6, 55, 2.8), (4, 62.5, 3.1), (12, 75, 3.6), (8, 94, 4.4), (-8, 116, 5.8), (-24, 145, 8), (-52, 185, 13), (-100, 250, 24)], 2400)
SIDE = [curve(p, 400) for p in ([(5.6, 29.5, 1.), (9., 32., .6), (11.5, 36, .4), (15, 38, .15)], [(-9.5, 46, 1.2), (-14, 44.5, .8), (-17, 40, .5), (-21, 39, .2)], [(-4, 39, .7), (-6.5, 34.5, .45), (-9.5, 32, .3), (-11, 28, .15)], [(12, 75, 1.6), (19, 76, 1.), (24, 84, .6), (30, 86, .2)], [(-8, 116, 2.), (-20, 104, 1.3), (-31, 106, .8), (-40, 98, .3)], [(8, 94, 1.6), (20, 104, 1.), (30, 106, .5), (36, 116, .2)], [(-6, 55, 1.), (-14, 60, .7), (-19, 70, .5), (-27, 72, .2)])]
DIKE = curve([(-14, -60), (-5, -20), (2.6, 0), (13, 9), (24, 26), (34, 55), (45, 100), (52, 180), (44, 300), (0, 372), (-60, 420), (-200, 560), (-420, 800)], 3000)
def _near(C, x, y):
    d, i = cKDTree(C[:, :2]).query(np.c_[np.ravel(x), np.ravel(y)], workers=2); return d.reshape(np.shape(x)), i.reshape(np.shape(x))
def _step(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lin(h): a = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def parts(x, y):
    """bank: metres from the water's edge (negative: in the creek); dike: metres from its middle line; side: which side of it; sea: past the shore"""
    d, i = _near(CREEK, x, y); wob = noise(x, y, 6) * .3 + noise(x, y, 1.6, 1) * .1; far = np.clip(y / 60, 1, 4); bank = d - CREEK[i, 2] + wob * far
    for s in SIDE: d, i = _near(s, x, y); bank = np.minimum(bank, (d - s[i, 2]) * 1.0 + wob * .7)
    dd, j = _near(DIKE, x, y); j = np.clip(j, 0, len(DIKE) - 2); t = DIKE[j + 1] - DIKE[j]; side = np.sign(t[..., 0] * (y - DIKE[j, 1]) - t[..., 1] * (x - DIKE[j, 0]))   # + left of it, the sea's side
    shore = x + 30 + (y - 170) * .42 + noise(x, y, 60, 2) * 12; sea = np.where(y > 120, -shore, -99.)     # >0: open water
    return bank, dd, side, sea
def dune(x, y): return np.exp(-((x - MEN[0] + 12) / 46) ** 2 - ((y - 306) / 26) ** 2) * (9.6 + 1.3 * noise(x, y, 22, 3))
def ground(x, y):
    bank, dd, side, sea = parts(x, y); fine = noise(x, y, 1.1, 4) * .05 + noise(x, y, 4, 5) * .09
    pans = noise(x, y, 7.5, 6); pan = _step(1.55, 1.75, pans) * (bank > 1.6) * (dd > 26) * (side > 0)
    z = MARSH + fine + .1 * np.exp(-np.maximum(bank - .8, 0) / 1.2); z = z - pan * .9
    cut = _step(-.2, .85, bank); z = np.where(bank < 1, WATER - .28 + (z - WATER + .28) * cut ** .8, z)
    z = np.where(sea > -20, np.minimum(z, MARSH - _step(-14, 6, sea) * 1.1), z)
    seaward = -(dd - 2.8) / 2.3; inland = -(dd - 2.8) / 2.6; dz = np.where(side > 0, seaward, inland) - .16; dz = np.minimum(dz, -.16) + .05 * noise(x, y, 3, 7); dk = dz > z; z = np.maximum(z, dz)
    dn = dune(x, y); isd = dn > .75; z = np.where(isd, np.maximum(z, MARSH - .9 + dn), z)
    # colours: samphire's red by the water, sea purslane's grey green along the banks, straw of cord grass, olive meadow grass, rust of the old asters
    n1, n2, n3 = noise(x, y, 9, 8), noise(x, y, 3.2, 9), noise(x, y, 26, 10)
    c = np.empty(np.shape(x) + (3,)); c[:] = lin('#b98f45')
    def lay(h, m): nonlocal c; c = c + (lin(h) - c) * np.clip(m, 0, 1)[..., None]
    lay('#8f9143', _step(-.1, .9, n1 + .4 * n2)); lay('#a4552c', _step(.35, 1.1, n3 + .5 * n2) * .85); lay('#d9b25e', _step(.5, 1.3, noise(x, y, 5, 11)) * .9); lay('#7d3a35', _step(.7, 1.3, noise(x, y, 12, 12) + .35 * n2) * .8)
    lay('#7f8f66', np.exp(-((bank - 1.5) / .8) ** 2) * (.75 + .25 * n2)); lay('#a43d33', np.exp(-((bank - 3.) / 1.1) ** 2) * _step(-.2, .7, n2 + n1 * .5) * .75)
    lay('#6f5b4c', _step(.95, .55, bank)); lay('#8b7462', _step(.5, .2, bank) * .8); lay('#7c6a5c', pan)
    far = _step(-26, -4, sea + 6 * n2); lay('#a08a74', far * .9)
    lay('#6c8f3a', dk * 1.); lay('#93a548', dk * _step(-.2, 1.1, noise(x, y, 4, 13)) * .7); lay('#4f7a34', dk * _step(.2, 1.2, noise(x, y, 9, 14)) * .6); lay('#b9a558', dk * _step(.9, 1.5, noise(x, y, 2.2, 15)) * .5)
    inl = (side < 0) & ~dk; lay('#7fa04a', inl * 1.); lay('#a9b45a', inl * _step(0, .6, noise(x, y, 60, 16)))
    lay('#ead7a4', isd * 1.); lay('#8d9a50', isd * _step(-.1, .7, noise(x, y, 7, 17)) * .85)
    return z, c
def folds(P, seed):
    """the creases of thick cloth: ridges that run round the limb, broken by a slower swell"""
    a = noise(P[:, 0] * 9 + P[:, 2] * 5, P[:, 2] * 38 + P[:, 1] * 12, 3.0, 20 + seed); b = noise(P[:, 0] * 8, P[:, 1] * 8 + P[:, 2] * 8, 1.6, 23 + seed); return .55 * (1 - np.abs(a) * 1.1) + .45 * b
def pegs(v):
    """34 stakes, one a job, along the right hand of the creek, the nearest closing first: today's comes first, the ones already over stand behind at the back"""
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'jobs.json')))['jobs']; best = {'Marsk', 'Blau Grün Partner', 'Kystnær'}
    st = lambda j: {'applied': 'sent', 'interview': 'talk', 'rejected': 'no', 'missed': 'missed'}.get(j['state'], 'closed' if j['deadline'] < '2026-12-24' else 'new')
    J = sorted(J, key=lambda j: (st(j) in ('no', 'missed', 'closed'), j['deadline'])); out = []
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(CREEK[:, :2], axis=0).T))]; r = np.random.default_rng(8); cand = []
    for s in np.arange(d[np.argmax(CREEK[:, 1] > 23.4)], d[np.argmax(CREEK[:, 1] > 100)], .25):
        i = np.searchsorted(d, s); t = CREEK[i + 1, :2] - CREEK[i, :2]; t /= np.hypot(*t)
        for e in (1, -1): p = CREEK[i, :2] + e * np.array([t[1], -t[0]]) * (CREEK[i, 2] + 1.7); cand.append((s, *p))
    def free(p, q): m = v['f'] / np.hypot(p[1], 9); return abs(p[1] - q[1]) * m * 9 / p[1] < 11 and abs(p[0] - q[0]) * m < 13
    got = []; b = parts(np.array([c[1] for c in cand]), np.array([c[2] for c in cand])); wide = v.get('wide', .255)
    for need in (1.,):
        for (s, x, y), bank, dk, side in zip(cand, b[0], b[1], b[2]):
            if len(got) == len(J): break
            if abs(x) > wide * y or bank < 1.1 or y < 25.6 or dk < 17 or np.hypot(x - GAUGE[0], y - GAUGE[1]) < 2.6 or (abs(x / y - GAUGE[0] / GAUGE[1]) * v['f'] < 17 and GAUGE[1] < y < 46): continue
            if s < (got[-1][0] if got else 0) + 1.2 + .05 * len(got) * .6 or any(free((x, y), g[1:]) for g in got): continue
            got.append((s, x + r.uniform(-.2, .2), y + r.uniform(-.2, .2)))
    assert len(got) == len(J), len(got)
    return [dict(company=j['company'], city=j['city'], deadline=j['deadline'], state=st(j), worth=j['company'] in best, x=float(p[1]), y=float(p[2])) for j, p in zip(J, got)]
GAUGE = (4.6, 31.5)
ROD = PEGS = None
def look(v):
    """sets what depends on where one looks from"""
    global RIBE, TRAIN, MEN, PEGS, ROD, GAUGE
    RIBE, TRAIN, MEN, GAUGE = v.get('ribe', RIBE), v.get('train', TRAIN), v.get('men', MEN), v.get('gauge', GAUGE); PEGS = pegs(v); L = [p for p in PEGS if p['city'] == 'Lübeck'][0]; ROD = (L['x'] + .32, L['y'] - .1)
