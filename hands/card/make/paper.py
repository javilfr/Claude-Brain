"""Cut paper: sheets with height and colour laid on one table, lit once by one lamp."""
import cv2, numpy as np

def rgb(s):
    """'#F4DFC8' -> three floats 0..1"""
    s = s.lstrip('#'); return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255

def noise(h, w, cell, seed, stretch=1.0):
    """Soft noise of mean 0, spread 1, with blots about `cell` pixels large, `stretch` times wider than high."""
    r = np.random.default_rng(seed); a = r.normal(size=(max(3, int(h / cell) + 3), max(3, int(w / cell / stretch) + 3))).astype(np.float32)
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return (a - a.mean()) / (a.std() + 1e-6)

def wide(a, sigma):
    """Gaussian blur of large radius, worked out on a small copy."""
    q = max(1, int(sigma / 4)); h, w = a.shape[:2]
    if q == 1: return cv2.GaussianBlur(a, (0, 0), sigma)
    b = cv2.GaussianBlur(cv2.resize(a, (max(4, w // q), max(4, h // q)), interpolation=cv2.INTER_AREA), (0, 0), sigma / q); return cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC)
def knife(mask, soft, crumb, facet=.9, wide=0, hole=None):
    """What a knife can cut of a mask (any float/bool, >.5 is paper): blurred by `soft` (wide: extra blur sideways, for water),
    pieces and holes under `crumb` pixels dropped, outline of straight cuts no further than `facet` pixels from the curve. -> uint8 0/1"""
    m = mask.astype(np.float32)
    m = (cv2.GaussianBlur(m, (0, 0), sigmaX=soft + wide, sigmaY=soft) > .5).astype(np.uint8) if soft > 0 else (m > .5).astype(np.uint8)
    cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = np.zeros_like(m)
    if hi is None: return out
    hole = crumb if hole is None else hole
    for want, v in ((-1, 1), (1, 0)):
        for c, k in zip(cs, hi[0]):
            if (k[3] < 0) == (want < 0) and cv2.contourArea(c) >= (crumb if v else hole): cv2.fillPoly(out, [cv2.approxPolyDP(c, facet, True)], v)
    return out

def tones(img, mask, n, even=.5, detail=0):
    """Splits the light and dark of a photograph into n steps (0 dark .. n-1 light) under mask. even: 1 = all steps equally large, 0 = equal steps of light.
    detail: radius of a local levelling, so that shade far away and near both keep their steps."""
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) if img.ndim == 3 else img.astype(np.float32); m = mask > 0
    if detail:
        w = np.maximum(wide(m.astype(np.float32), detail), 1e-3); g = g - .6 * wide(g * m, detail) / w
    v = g[m]
    if not v.size: return np.zeros(g.shape, np.float32)
    lo, hi = np.percentile(v, (3, 97)); q = np.linspace(0, 1, n + 1)[1:-1]
    cut = even * np.quantile(v, q) + (1 - even) * (lo + (hi - lo) * q); s = np.zeros(g.shape, np.float32)
    for c in cut: s += g > c
    return s

class Table:
    """The picture in the making. All sizes given in picture pixels; s = pixels worked with per picture pixel."""
    def __init__(self, w, h, s=1.0, ground='#BFD9E6'):
        self.s, self.w, self.h = s, int(w * s), int(h * s)
        self.H = np.zeros((self.h, self.w), np.float32); self.C = np.ones((self.h, self.w, 3), np.float32) * rgb(ground); self.k = 0
    def lay(self, mask, colour, z, x=0, y=0, add=False):
        """One sheet. mask: 0/1 in work pixels with its corner at x, y (work pixels); colour: '#hex', triple or picture of the size of mask;
        z: height of its upper side in picture pixels; add: above what lies there instead of above the table."""
        x, y = int(x), int(y); h, w = mask.shape; a, b, c, d = max(0, y), min(self.h, y + h), max(0, x), min(self.w, x + w)
        if a >= b or c >= d: return
        m = mask[a - y:b - y, c - x:d - x] > 0
        if not m.any(): return
        self.k += 1; col = rgb(colour) if isinstance(colour, str) else colour
        if getattr(col, 'ndim', 1) == 3: col = col[a - y:b - y, c - x:d - x][m]
        else: col = col * (1 + .022 * np.sin(self.k * 2.399))          # no two sheets of one colour are quite alike
        H = self.H[a:b, c:d]; H[m] = (H[m] + z * self.s) if add else z * self.s; self.C[a:b, c:d][m] = col
    def poly(self, pts, colour, z, facet=0, add=False):
        """One sheet cut along points in picture pixels (one ring or a list of rings, even-odd)."""
        rings = [pts] if np.ndim(pts[0]) == 1 else pts; R = [np.asarray(r, np.float32) * self.s for r in rings]
        A = np.concatenate(R); x, y = np.floor(A.min(0)).astype(int) - 1; w, h = np.ceil(A.max(0)).astype(int) - (x, y) + 3
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round((r - (x, y)) * 16).astype(np.int32) for r in R], 1, cv2.LINE_8, 4); self.lay(m, colour, z, x, y, add)

def light(t, slope=.80, reach=130, dark=.58, tint=(1.03, .95, .84), fibre=1.0, seed=5):
    """Photographs the table. One lamp at the upper left: marching along its light finds what stands in the way; a shadow is sharp where it starts
    and gets softer the further it falls. Corners get less of the room's light, cut edges towards the lamp are bright. -> picture 0..1, table size / s"""
    H, s = t.H, t.s; h, w = H.shape; dx, dy = .66, .75; top = float(H.max())
    def march(H, s, a, b, step):        # shadow falling from a to b picture pixels away
        h, w = H.shape; sh = np.zeros((h, w), np.float32); i = max(1.0, a * s)
        while i < b * s and i * slope <= top / t.s * s:
            u, v = int(round(dx * i)), int(round(dy * i))
            if u < w and v < h:
                d = H[:h-v, :w-u] - H[v:, u:]; g = np.clip(d, 0, 34 * s) * (.58 / (34 * s)) + .42; d -= i * slope; d /= i * .34 + 1.2 * s          # a low step still gets light from the room
                np.clip(d, 0, 1, out=d); d *= g; np.maximum(sh[v:, u:], d, out=sh[v:, u:])
            i += step
        return sh
    sh = march(H, s, 0, 26, 1); q = max(1, int(round(s)))                       # far shadows are soft: found on a copy at picture size
    far = march(cv2.resize(H, (w // q, h // q), interpolation=cv2.INTER_AREA) / q, s / q, 22, reach, 1); np.maximum(sh, cv2.resize(far, (w, h), interpolation=cv2.INTER_LINEAR), out=sh); del far
    f = .82 * cv2.GaussianBlur(sh, (0, 0), .8 * s) + .18 * wide(sh, 7 * s); q = 4
    small = cv2.resize(H, (w // q, h // q), interpolation=cv2.INTER_AREA) / s; occ = 0      # less of the room is seen from a corner
    for r, a in ((3, .09), (11, .13), (40, .16)):
        occ = occ + a * np.clip((cv2.GaussianBlur(small, (0, 0), r * s / q) - small) / (r * .9 + 2), 0, 1)
    occ = cv2.resize(occ, (w, h), interpolation=cv2.INTER_LINEAR); D = np.clip(f * dark + occ, 0, .8)
    e = max(1, int(round(1.3 * s))); up = np.zeros((h, w), np.float32); up[e:, e:] = np.clip((H[e:, e:] - H[:-e, :-e]) / (1.5 * s), 0, 1)
    dn = np.zeros((h, w), np.float32); dn[:-e, :-e] = np.clip((H[:-e, :-e] - H[e:, e:]) / (2.5 * s), 0, 1)
    fib = (.5 * noise(h, w, 1.6 * s, seed, 1.7) + .5 * noise(h, w, 1.5 * s, seed + 1, .5)) * .010 + noise(h, w, 5 * s, seed + 2) * .006 + noise(h, w, 240 * s, seed + 3) * .010
    yy, xx = np.mgrid[:h:8, :w:8].astype(np.float32); lamp = 1.055 - .13 * np.hypot((xx / w - .22) * .8, yy / h - .12); lamp = cv2.resize(lamp, (w, h))
    out = np.empty_like(t.C)
    for c in range(3):
        v = t.C[..., c] * (lamp * (1.02, 1.0, .965)[c] + fib * fibre) * (1 - np.clip(D * tint[c], 0, .85)) * (1 - .05 * dn)
        out[..., c] = v + (np.minimum(1, t.C[..., c] * 1.35 + .20) - v) * up * .46 * (1 - .75 * f)
    W, G = int(round(w / s)), int(round(h / s)); return np.clip(cv2.resize(out, (W, G), interpolation=cv2.INTER_AREA), 0, 1)
