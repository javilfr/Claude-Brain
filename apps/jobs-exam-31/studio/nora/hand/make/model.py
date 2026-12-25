"""model.py: a landscape architect's working model of card, sand paper and dried plants, seen close from the drawing chair, by the lamp on the left.
Built on LOOK/hands/card.py (its paper, its lamp, its cut letters). What that hand does not have is made here:
  Model(Sheet)      card.py's sheet plus: long shadows of things that stand up (shade), a lamp that falls off, things drawn as cut-outs (stamp)
  slab(...)         a board with its cut edge towards us            sprig(...)  one dried plant as model makers use it, seven kinds
  dowels, pin, goose, figure_card, house_card, rule, hand           each callable again, at any place, with another seed
All measures in points of the screen, y down."""
import os, sys, math
LOOK = os.environ.get('LOOK', 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/Claude-Brain/kits/look')
sys.path.insert(0, LOOK + '/hands')
from card import *
import world
F = np.float32
SH = (.80, .30)                       # where the shadow of a thing one point high falls: right and a little towards us


def hexmix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t


class Model(Sheet):
    def __init__(s, w, h, **k):
        super().__init__(w, h, **k)
        s.S = np.zeros((s.H_, s.W_), F)
        s.FC = np.zeros((s.H_, s.W_, 3), F); s.FA = np.zeros((s.H_, s.W_), F)      # what stands up in front of the boards keeps its own light

    def _lay(s, m, x0, y0, col, up, *a, **k):
        super()._lay(m, x0, y0, col, up, *a, **k)
        if up and up > .35:                      # a new sheet hides the shadow that lay below it
            q = s.S[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; q *= 1 - m
        q = s.FA[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; q *= 1 - m; q = s.FC[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; q *= 1 - m[..., None]

    def shade(s, m, x0, y0, foot, power=1., soft=.5, reach=1.):
        """Shadow on the ground of an upright mask (pixels) whose foot stands at foot (points)."""
        fx, fy = foot[0] * s.px, foot[1] * s.px
        a, b = SH[0] * reach, SH[1] * reach
        h, w = m.shape; hi = max(1., fy - y0)
        X0, X1 = int(x0 - 6 * s.px), int(x0 + w + hi * a + 10 * s.px); Y0, Y1 = int(min(y0, fy) - 4 * s.px), int(fy + hi * b + 12 * s.px)
        # source (u, v) with height q = fy - (y0 + v): X = x0 + u + q a, Y = fy + q b
        A = F([[1, -a, x0 + a * (fy - y0) - X0], [0, -b, fy + b * (fy - y0) - Y0]])
        W, H = X1 - X0, Y1 - Y0
        d = cv2.warpAffine(m.astype(F), A, (W, H), flags=cv2.INTER_AREA)
        near = cv2.GaussianBlur(d, (0, 0), max(.4, soft * s.px)); far = cv2.GaussianBlur(d, (0, 0), max(.8, soft * 3.6 * s.px))
        yy, xx = np.mgrid[:H, :W].astype(F); t = np.clip(((xx + X0 - fx) / max(1., hi * a)), 0, 1)
        d = (near * (1 - t) + far * t) * power * (1 - .35 * t)
        s._shade_in(d, X0, Y0)

    def _shade_in(s, d, X0, Y0):
        H, W = d.shape; j0, i0, j1, i1 = max(0, Y0), max(0, X0), min(s.H_, Y0 + H), min(s.W_, X0 + W)
        if j1 <= j0 or i1 <= i0: return
        q = s.S[j0:j1, i0:i1]; np.maximum(q, d[j0 - Y0:j1 - Y0, i0 - X0:i1 - X0], out=q)

    def stamp(s, cv, x, y, shadow=.9, soft=.5, reach=1., keep=.0):
        """A Canvas with its foot at x, y."""
        c, m = cv.small(s.px)
        x0, y0 = int(round((x - cv.fx) * s.px)), int(round((y - cv.fy) * s.px))
        if shadow: s.shade(m, x0, y0, (x, y), shadow, soft, reach)
        H, W = m.shape; j0, i0, j1, i1 = max(0, y0), max(0, x0), min(s.H_, y0 + H), min(s.W_, x0 + W)
        if j1 <= j0 or i1 <= i0: return
        a, b = slice(j0, j1), slice(i0, i1); q = m[j0 - y0:j1 - y0, i0 - x0:i1 - x0]; M = q[..., None]
        s._front(a, b, c[j0 - y0:j1 - y0, i0 - x0:i1 - x0], q)
        s.n += 1

    def _front(s, a, b, c, q):
        M = q[..., None]; A = s.FA[a, b]; s.FC[a, b] = s.FC[a, b] * (1 - M) + c * M; s.FA[a, b] = A * (1 - q) + q; s.S[a, b] *= 1 - q

    def _render(s):
        out = super()._render(); out = out * (1 - s.FA[..., None]) + s.FC * F([1.03, 1.01, .96])
        S = np.clip(s.S, 0, 1)[..., None]
        out = out * (1 - S * F([.60, .55, .44]))
        yy, xx = np.mgrid[:s.H_, :s.W_].astype(F) / s.px
        d = np.hypot((xx - 40) / 420, (yy - 250) / 720)
        fall = np.clip(1.10 - .20 * d ** 1.6, .7, 1.1)[..., None]
        warm = np.clip(1 - d, 0, 1)[..., None]
        out = out * fall * (1 + warm * F([.035, .012, -.035]))
        return np.clip(out, 0, 1)


class Canvas:
    """A small clear sheet on which one thing is drawn four times as fine. fx, fy: its foot."""
    def __init__(c, w, h, fx, fy, px, fine=3):
        c.k = px * fine; c.fine = fine; c.fx, c.fy = fx, fy
        c.I = np.zeros((int(h * c.k), int(w * c.k), 3), F); c.M = np.zeros(c.I.shape[:2], np.uint8)

    def small(c, px):
        h, w = c.M.shape; W, H = w // c.fine, h // c.fine
        m = cv2.resize(c.M[:H * c.fine, :W * c.fine].astype(F) / 255, (W, H), interpolation=cv2.INTER_AREA)
        i = cv2.resize(c.I[:H * c.fine, :W * c.fine], (W, H), interpolation=cv2.INTER_AREA) / np.maximum(m, 1e-3)[..., None]
        return np.clip(i, 0, 1), m

    def p(c, x, y): return int(round(x * c.k * 16)), int(round(y * c.k * 16))

    def ball(c, x, y, r, col):
        cv2.circle(c.I, c.p(x, y), int(r * c.k * 16), tuple(map(float, col)), -1, cv2.LINE_8, 4); cv2.circle(c.M, c.p(x, y), int(r * c.k * 16), 255, -1, cv2.LINE_8, 4)

    def oval(c, x, y, a, b, turn, col):
        cv2.ellipse(c.I, c.p(x, y), (int(a * c.k * 16), int(b * c.k * 16)), turn, 0, 360, tuple(map(float, col)), -1, cv2.LINE_8, 4); cv2.ellipse(c.M, c.p(x, y), (int(a * c.k * 16), int(b * c.k * 16)), turn, 0, 360, 255, -1, cv2.LINE_8, 4)

    def poly(c, q, col):
        q = np.round(np.asarray(q, F) * c.k * 16).astype(np.int32)[None]
        cv2.fillPoly(c.I, q, tuple(map(float, col)), cv2.LINE_8, 4); cv2.fillPoly(c.M, q, 255, cv2.LINE_8, 4)

    def twig(c, pts, w0, w1, col, lit=.35):
        """A stalk: dark side, body, light side."""
        p = curve(pts, 7) if len(pts) > 2 else curve(pts, 5)
        col = rgb(col)
        c.poly(ribbon(p + F([w0 * .12, w0 * .06]), w0 * 1.15, max(w1, .22)), col * .55)
        c.poly(ribbon(p, w0 * .8, max(w1 * .8, .18)), col)
        if w0 > .7: c.poly(ribbon(p - F([w0 * .2, 0]), w0 * .28, w1 * .3), np.clip(col * (1 + lit) + .05, 0, 1))
        return p

    def bud(c, x, y, r, col, light=1.):
        col = np.clip(rgb(col) * light, 0, 1)
        c.ball(x + r * .12, y + r * .18, r, col * .50)
        c.ball(x - r * .04, y - r * .04, r * .84, col)
        c.ball(x - r * .30, y - r * .32, r * .40, np.clip(col * 1.22 + .07, 0, 1))


# ---------------------------------------------------------------- dried plants, as model makers use them for trees
def _form(u, v):                                 # light on the whole crown: u, v from -1 to 1 across it
    return 1.06 - .24 * u - .26 * v

def yarrow(c, r, x, y, h, col, stalk, full=1.):
    """Achillea: stalks part high up and carry small domes of tight buds, all nearly at one height."""
    W = h * .40 * full; n = max(4, int(r.integers(7, 10) * full)); crotch = y - h * r.uniform(.36, .46)
    c.twig([(x, y + .6), (x + r.normal() * .6, y - h * .2), (x + r.normal() * .7, crotch)], 1.7, 1.2, stalk)
    heads = []
    for i in range(n):
        u = -1 + 2 * (i + .5) / n + r.normal() * .07; back = r.random()
        heads.append((x + u * W * .76, y - h * (.74 + .17 * (1 - u * u) + .07 * back - .06 * abs(r.normal())), W * r.uniform(.30, .43), back, u))
    for X, Y, R, b, u in heads:
        c.twig([(x + r.normal() * .5, crotch + r.uniform(-1, h * .06)), (x + (X - x) * .55, (crotch + Y) / 2 + h * .04), (X, Y + R * .3)], .95, .6, stalk)
    for X, Y, R, b, u in sorted(heads, key=lambda q: -q[3] - .0 * q[1]):
        k = max(.62, h * .0185); a, bb = R, R * .66
        c.oval(X + .3, Y + .5, a * .98, bb * .92, 0, rgb(col) * .42)
        pts = []
        for j in np.arange(-bb, bb + k, k * 1.25):
            for i in np.arange(-a, a + k, k * 1.45):
                px_, py = i + r.normal() * k * .28 + (int(j / k) % 2) * k * .7, j + r.normal() * k * .22
                if (px_ / a) ** 2 + (py / bb) ** 2 < 1: pts.append((px_, py))
        for i, j in sorted(pts, key=lambda q: q[1]):
            c.bud(X + i, Y + j - .1 * a, k * r.uniform(.78, 1.1), hexmix(col, '#fff0c0' if r.random() < .5 else '#6b2f12', r.uniform(0, .22)), _form(.45 * u + .55 * i / a, .75 * j / bb) * (1 - .10 * b))

def lavender(c, r, x, y, h, col, stalk, full=1.):
    """Limonium: sprays that arch outwards, the small flowers in rows on their upper side only."""
    top = y - h * r.uniform(.40, .5); c.twig([(x, y + .6), (x + r.normal(), y - h * .25), (x + r.normal(), top)], 1.6, 1.1, stalk)
    n = int(9 * full + 2); E = []
    for i in range(n):
        u = -1 + 2 * (i + .5) / n + r.normal() * .05; b = r.random()
        s0 = (x + r.normal() * .4, y - h * r.uniform(.30, .52)); s2 = (x + u * h * .43 * full, y - h * (.60 + .34 * (1 - abs(u) ** 1.7)) + r.normal() * h * .025); s1 = (x + u * h * .20, y - h * (.62 + .10 * (1 - abs(u))))
        E.append((b, u, s0, s1, s2))
    for b, u, s0, s1, s2 in sorted(E, key=lambda q: q[0]):
        p = c.twig([s0, s1, s2], .85, .4, stalk); L = len(p)
        for w in range(int(4 * full + 2)):       # side sprays
            q0 = p[int(L * r.uniform(.45, .97)) - 1]; sg = 1 if u > 0 else -1
            ln = h * r.uniform(.09, .17); q2 = q0 + F([sg * ln * r.uniform(.3, 1.), -ln * r.uniform(.45, .9)]); q1 = (q0 + q2) / 2 + F([sg * ln * .16, ln * .10])
            t = c.twig([q0, q1, q2], .5, .3, stalk)
            for e in np.linspace(.25, 1, 6):
                z = t[int(e * (len(t) - 1))]
                k = max(.55, h * .0165) * r.uniform(.8, 1.2)
                g = _form(np.clip((z[0] - x) / (h * .45), -1, 1), np.clip((z[1] - (y - h * .75)) / (h * .3), -1, 1)) * (.86 + .22 * b)
                c.bud(z[0] + r.normal() * .3, z[1] - k * .8, k, hexmix(col, '#f3dfe6' if r.random() < .45 else '#3d2142', r.uniform(.0, .34)), g)

def lichen(c, r, x, y, h, col, stalk, full=1.):
    """Cladonia, 'Iceland moss': a cushion of pale antlers that fork again and again."""
    c.twig([(x, y + .6), (x + r.normal() * .5, y - h * .24), (x + r.normal() * .8, y - h * .42)], 2.0, 1.5, stalk)
    R = h * .34 * full; X, Y = x, y - h * .64
    def fork(q, a, ln, w, d, g):
        e = q + F([math.sin(a), -math.cos(a)]) * ln
        cc = np.clip(rgb(col) * g, 0, 1)
        c.poly(ribbon(np.stack([q, e]) + F([.18, .24]), w * 1.35, w * 1.1), cc * .46); c.poly(ribbon(np.stack([q, e]), w, w * .8), cc)
        if d == 0:
            c.ball(e[0], e[1], w * .55, np.clip(cc * 1.16 + .05, 0, 1)); return
        for sg in (-1, 1): fork(e, a + sg * r.uniform(.30, .75), ln * r.uniform(.66, .86), w * .82, d - 1, g * r.uniform(.98, 1.07))
    c.oval(X, Y + R * .1, R * .8, R * .72, 0, rgb(col) * .36)
    A = [(r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(int(120 * full))]; A = sorted([q for q in A if q[0] ** 2 + q[1] ** 2 < 1], key=lambda q: -math.hypot(*q))
    for u, v in A:
        fork(F([X + u * R * .72, Y + v * R * .62]), math.atan2(u, -v + .35) * .9 + r.normal() * .3, h * .055, max(.5, h * .015), 2, _form(u, v) * (.80 + .25 * (1 - math.hypot(u, v))))

def reed(c, r, x, y, h, col, stalk, full=1.):
    """Phragmites: one straight stalk, the plume hanging over to one side, away from the wind."""
    lean = r.uniform(.05, .10) * h; tip = F([x + lean * 1.4, y - h])
    p = c.twig([(x, y + .6), (x + lean * .2, y - h * .4), (x + lean * .7, y - h * .75), tip], 1.25, .5, stalk)
    for sg, t in ((-1, .30), (1, .42)):          # two dry leaves
        q = p[int(t * len(p))]; c.poly(ribbon(curve([q, q + F([sg * h * .10, -h * .09]), q + F([sg * h * .23, -h * .02 + h * .04 * r.random()])], 8), .5, .2, 1.5), hexmix(stalk, '#c9a663', .35) * (1.02 if sg < 0 else .78))
    B = []
    for i in range(int(46 * full)):
        t = r.uniform(.60, 1.); q = p[min(len(p) - 1, int(t * len(p)))]; w = math.sin((t - .55) / .45 * math.pi * .86 + .15)
        d = r.uniform(-.35, 1.); B.append((d, q, t, w))
    for d, q, t, w in sorted(B, key=lambda q: -q[0]):
        ln = h * .20 * (.35 + .75 * w) * r.uniform(.7, 1.1); e = q + F([d * ln * .85, -ln * .40 + abs(d) * ln * .42]); mid = (q + e) / 2 + F([d * ln * .08, -ln * .16])
        g = _form(d, (t < .75) * .5 - .1); cc = np.clip(hexmix(col, '#f0d9b8' if r.random() < .4 else '#4a2433', r.uniform(0, .30)) * g, 0, 1)
        c.poly(ribbon(curve([q, mid, e], 5) + F([.2, .25]), .5, .3, 1.7), cc * .5); c.poly(ribbon(curve([q, mid, e], 5), .4, .2, 1.3), cc)

def cotton(c, r, x, y, h, col, stalk, full=1.):
    """Eriophorum: a few thin stalks from one point, each with a soft white tuft that hangs."""
    n = int(4 + 2 * full)
    for i in range(n):
        u = -1 + 2 * (i + .5) / n; X, Y = x + u * h * .30 + r.normal(), y - h * (.94 - .22 * abs(u) - .10 * r.random())
        c.twig([(x + u * .8, y + .6), (x + u * h * .08, y - h * .45), (X, Y)], .9, .5, stalk)
        a = h * r.uniform(.085, .115); sg = 1 if u + .2 > 0 else -1
        for j in range(70):
            t = r.uniform(-1, 1); d = r.uniform(.4, 1.25); e = F([X + sg * a * .25 + math.sin(t * 1.9) * a * d, Y + a * .35 + (abs(math.cos(t * 1.4)) * .5 + .45) * a * d * (1 if j % 3 else -.55)])
            g = _form(t * .7, .3 if e[1] > Y + a else -.4); c.poly(ribbon(np.stack([F([X, Y]), e]), .55, .22), np.clip(rgb(col) * g * r.uniform(.84, 1.06), 0, 1))

def heather(c, r, x, y, h, col, stalk, full=1.):
    """Calluna: a small upright bush, every shoot a brush of tiny bells."""
    c.twig([(x, y + .6), (x + r.normal() * .4, y - h * .2), (x, y - h * .34)], 1.9, 1.4, stalk)
    n = int(12 * full + 3); E = sorted([(r.random(), -1 + 2 * (i + .5) / n + r.normal() * .05) for i in range(n)])
    for b, u in E:
        s0 = F([x + u * .6, y - h * r.uniform(.24, .36)]); e = F([x + u * h * .33 * full, y - h * (.62 + .37 * (1 - u * u) * r.uniform(.74, 1.) - .08 * b)]); m = F([x + u * h * .22, y - h * .50])
        p = c.twig([s0, m, e], .8, .4, stalk)
        for t in np.arange(.34 + r.uniform(0, .08), 1.03, .036):
            q = p[min(len(p) - 1, int(t * (len(p) - 1)))] + F([0, r.normal() * h * .006]); w = h * .040 * math.sin(min(1, (1.06 - t) * 2.6) * 1.57)
            if r.random() < .12: continue
            for sg in (-1, 1, 0):
                k = max(.5, h * .0145); g = _form(u * .7 + sg * .35, (.7 - t) * 1.4) * (.84 + .22 * b)
                c.bud(q[0] + sg * w, q[1] - abs(sg) * w * -.5 + r.normal() * .4, k, hexmix(col, '#ffe3df' if r.random() < .4 else '#5a1f35', r.uniform(0, .3)), g)

def thistle(c, r, x, y, h, col, stalk, full=1.):
    """Sea holly, Eryngium: a cone in a star of stiff bracts, two or three to a stalk."""
    c.twig([(x, y + .6), (x + .3, y - h * .3), (x, y - h * .55)], 1.4, 1.1, stalk)
    for X, Y, q in ((x - h * .20, y - h * .62, .8), (x + h * .21, y - h * .68, .85), (x, y - h * .84, 1.)):
        c.twig([(x, y - h * .42), ((x + X) / 2, y - h * .52), (X, Y + 2)], 1., .8, stalk); a = h * .155 * q
        for i in range(11):
            t = i / 11 * 6.283 + r.normal() * .1; e = F([X + math.cos(t) * a * 1.35, Y + math.sin(t) * a * .62 + a * .3]); g = _form(math.cos(t), math.sin(t)); m = F([X, Y + a * .3])
            c.poly(ribbon(np.stack([m, (m + e) / 2, e]), .8, .2, 2.0), np.clip(rgb(col) * g, 0, 1))
        for J, j in enumerate(np.arange(-1, 1.01, .20)):
            for i in np.arange(-1.15 + (J % 2) * .15, 1.01, .30):
                if i * i + j * j < 1: c.bud(X + i * a * .50, Y + j * a * .62 - a * .05, a * .13, hexmix(col, '#26405e', .35), _form(i, j))

KINDS = dict(yarrow=yarrow, lavender=lavender, lichen=lichen, reed=reed, cotton=cotton, heather=heather, thistle=thistle)

def sprig(s, kind, x, y, h, col, stalk='#8a6a3c', full=1., seed=1, flat=None, tag=None, shadow=.95):
    """One dried plant stuck into the board at x, y. flat: pulled out, lying in that direction (degrees). tag: a thread round its stalk."""
    r = np.random.default_rng(seed); W = h * 1.25 + 8
    c = Canvas(W, h * 1.12 + 6, W / 2, h * 1.08 + 2, s.px); KINDS[kind](c, r, W / 2, h * 1.08 + 2, h, col, stalk, full)
    if flat is None:
        s.area(oval(x + .3, y + .2, 1.9, 1.1), '#3a2a20', up=0)      # the hole it stands in
        s.stamp(c, x, y, shadow)
        if tag is not None: thread(s, x, y - h * .20, tag)
        return
    i, m = c.small(s.px); a = math.radians(flat); q = int(2.2 * math.hypot(*m.shape)) + 6; M = cv2.getRotationMatrix2D((c.fx * s.px, c.fy * s.px), -flat, 1.); M[:, 2] += q / 2 - np.array([c.fx, c.fy]) * s.px
    mm = cv2.warpAffine(m, M, (q, q)); ii = cv2.warpAffine(i * m[..., None], M, (q, q)) / np.maximum(mm, 1e-3)[..., None]
    ys, xs = np.nonzero(mm > .3); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    x0, y0 = int(round(x * s.px - cx)), int(round(y * s.px - cy)); d = cv2.GaussianBlur(mm, (0, 0), .7 * s.px)
    s._shade_in(d * .9, x0 + int(1.6 * s.px), y0 + int(1.3 * s.px))
    j0, i0, j1, i1 = max(0, y0), max(0, x0), min(s.H_, y0 + q), min(s.W_, x0 + q); k = mm[j0 - y0:j1 - y0, i0 - x0:i1 - x0]
    s._front(slice(j0, j1), slice(i0, i1), ii[j0 - y0:j1 - y0, i0 - x0:i1 - x0], k)

def thread(s, x, y, colour):
    """A loop of thread with two loose ends: this one has been sent."""
    c = Canvas(20, 20, 8, 8, s.px); q = rgb(colour)
    c.poly([(5.6, 6.2), (10.4, 5.8), (10.4, 9.6), (5.6, 10.0)], q * .62)
    for d in (-1.2, 0, 1.2): c.poly(ribbon(F([(5.6, 8 + d + .3), (10.4, 8 + d - .3)]), .95), np.clip(q * (1.12 - .1 * d), 0, 1))
    for p in ([(10, 8), (13, 9), (15.5, 13)], [(10, 8.6), (11.5, 12), (10.8, 16.5)]): c.poly(ribbon(curve(p, 6), 1.3, .8), q)
    s.stamp(c, x, y, 0)


# ---------------------------------------------------------------- boards
def slab(s, shape, colour, t=5, edge='#b98d5e', plies=0, holes=None, cut=0, flute=False):
    """A board of thickness t: the shape is its foot, its face lies t higher, the cut edge looks at us. Returns nothing; stand things at y - t."""
    R = s._outlines(shape, holes); R = [scissors(q * s.px, cut * s.px) / s.px for q in R] if cut else R
    P = [q - F([0, t]) for q in R]; m, x0, y0 = s._mask(P)
    if m is None: return
    T = int(round(t * s.px)); m = np.pad(m, ((0, T), (0, 0)))[:max(0, s.H_ - y0)]
    full = m.copy(); depth = np.where(m > .5, 0, 99).astype(F)
    for i in range(1, T + 1):
        q = np.zeros_like(m); q[i:] = m[:-i]; new = np.maximum(full, q); depth = np.where((q > .5) & (depth > 90), i, depth); full = new
    g = cv2.GaussianBlur(m, (0, 0), 2.2 * s.px); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1); n = np.hypot(gx, gy) + 1e-5
    lit = np.clip(.80 + .26 * (gx / n), .55, 1.06)                  # edges that look to the lamp on the left are light
    lit = np.where(depth < 90, lit * (1 - .16 * depth / max(1, T)), lit)
    if plies: lit = lit * np.where((depth / max(1, T) * plies) % 1 < .22, .80, 1)
    if flute:                                                        # corrugated card: two liners and the wave between them
        X = (np.arange(m.shape[1])[None, :] + x0) / s.px; t = depth / max(1, T); w = .5 + .30 * np.sin(X * 6.283 / 4.6); g = np.clip(1.6 - np.abs(t - w) / .10, 0, 1); ln = np.clip((np.abs(t - .5) - .36) / .05, 0, 1)
        lit = np.where(depth < 90, lit * (.42 + .78 * np.maximum(g, ln)), lit)
    if callable(edge): Y, X = np.mgrid[y0:y0 + m.shape[0], x0:x0 + m.shape[1]].astype(F) / s.px; edge = edge(X, Y)
    else: edge = rgb(edge)
    s._lay(full, x0, y0, edge * lit[..., None], .01)
    s.H[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] += full * t * s.px
    s.S[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] *= 1 - full
    y, x = np.mgrid[y0:y0 + m.shape[0], x0:x0 + m.shape[1]].astype(F) / s.px
    c = np.broadcast_to(np.asarray(colour(x, y), F), m.shape + (3,)) if callable(colour) else rgb(colour)
    M = m[..., None]; q = s.C[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; q[:] = q * (1 - M) + c * M
    return P

def speck(s, x, y, a, b, k, size, seed):
    """Colour of a strewn ground (sand, flock, cork meal): two colours in fine grains, k how strongly."""
    n = noise(x.shape[0], x.shape[1], size * s.px, seed) * .5 + noise(x.shape[0], x.shape[1], size * 7 * s.px, seed + 1) * .6
    t = np.clip(.5 + n * k, 0, 1)[..., None]; return rgb(a) * (1 - t) + rgb(b) * t


# ---------------------------------------------------------------- small things on it
def rod(s, x, y, h, colour, w=2.7):
    """A ranging rod, as surveyors set them out: bands of white and one colour, a steel foot."""
    c = Canvas(w + 6, h + 8, w / 2 + 3, h + 4, s.px); X, Y = c.fx, c.fy; a = w / 2; n = 5; L = h - 3.2
    c.poly([(X - a * .55, Y - 3.4), (X + a * .55, Y - 3.4), (X + .15, Y + .2), (X - .15, Y + .2)], F([.36, .37, .40]))
    for k in range(n):
        col = rgb(colour) if k % 2 == 0 else rgb('#fbf4e4'); b0, b1 = Y - h + L * k / n, Y - h + L * (k + 1) / n
        for i in range(14):                      # round: light left of the middle, dark right
            u = -1 + 2 * (i + .5) / 14; g = 1.06 - .12 * abs(u + .35) - .46 * max(0, u - .05) ** 1.3; q = math.sqrt(1 - min(1, u * u)) * a * .45
            c.poly([(X + (u - .08) * a, b0 + q * (k > 0)), (X + (u + .08) * a, b0 + q * (k > 0)), (X + (u + .08) * a, b1 + q), (X + (u - .08) * a, b1 + q)], np.clip(col * g, 0, 1))
    c.oval(X, Y - h, a, a * .46, 0, np.clip(rgb(colour) * 1.18 + .06, 0, 1))
    s.area(oval(x + .2, y + .1, 1.3, .7), '#4a3626', up=0); s.stamp(c, x, y, .85, .35)

def pin(s, x, y, h, colour, r=3.6):
    c = Canvas(r * 2 + 6, h + r * 2 + 6, r + 3, h + r * 2 + 3, s.px); X, Y = c.fx, c.fy; col = rgb(colour)
    c.poly([(X - .45, Y - h), (X + .45, Y - h), (X + .15, Y), (X - .15, Y)], F([.55, .56, .58])); c.poly([(X - .4, Y - h), (X - .05, Y - h), (X - .05, Y)], F([.86, .87, .88]))
    q = Y - h - r * .7
    for i in range(16):
        t = i / 15; c.ball(X - r * .32 * t, q - r * .36 * t, r * (1 - .86 * t), np.clip(col * (.62 + .50 * min(1, t * 1.7)) , 0, 1))
    c.oval(X - r * .40, q - r * .46, r * .22, r * .15, -40, F([1, .96, .88]))
    s.stamp(c, x, y, .85, .4)

def goose(s, x, y, w, pose=0, flip=False):
    """Barnacle goose, Branta leucopsis, cut from card and painted: white face, black neck, barred grey back. pose 0 grazes, 1 looks up, 2 walks."""
    c = Canvas(w * 1.6, w * 1.5, w * .8, w * 1.4, s.px); f = -1 if flip else 1; k = w / 100.
    P = lambda q: [(c.fx + f * (a - 50) * k, c.fy - b * k) for a, b in q]
    for a in (47, 58): c.poly(P([(a, 26), (a + 5, 26), (a + 4, 0), (a - 6 , 0), (a + 1, 4)]), rgb('#2a2523'))
    c.poly(P(curve([(2, 46), (18, 50), (40, 62), (66, 62), (80, 50), (78, 34), (62, 22), (40, 22), (20, 32)], 6, True)), rgb('#e9e2d6'))
    c.poly(P(curve([(-6, 46), (14, 53), (40, 65), (64, 63), (66, 50), (48, 42), (24, 40)], 6, True)), rgb('#7d8794'))
    for i in range(4): c.poly(ribbon(curve(P([(12 + i * 13, 43 + i * 1), (20 + i * 13, 50 + i * 2.), (24 + i * 13, 58 + i * 1.2)]), 5), 2.6 * k, 2 * k), rgb('#2f3440')); c.poly(ribbon(curve(P([(15 + i * 13, 43 + i * 1), (23 + i * 13, 50 + i * 2.), (27 + i * 13, 57 + i * 1.2)]), 5), 1.6 * k, 1 * k), rgb('#dfe2e2'))
    c.poly(P([(-6, 46), (12, 51), (10, 42)]), rgb('#241f22'))
    neck = {0: [(70, 52), (88, 44), (96, 24), (100, 12)], 1: [(70, 50), (82, 70), (80, 92), (84, 104)], 2: [(70, 50), (88, 64), (94, 78), (100, 86)]}[pose]
    c.poly(P(curve([(60, 60), (76, 60), (84, 46), (76, 32), (64, 36)], 6, True)), rgb('#1f1c20')); c.poly(ribbon(curve(P(neck), 7), 20 * k, 11 * k), rgb('#1f1c20'))
    X, Y = neck[-1]; dx, dy = (4, -3) if pose == 0 else (7, 0)
    q = P([(X, Y)])[0]; c.oval(q[0], q[1], 10 * k, 8 * k, 0, rgb('#1f1c20')); q = P([(X + dx, Y + dy)])[0]; c.oval(q[0], q[1], 7 * k, 6 * k, 0, rgb('#f6efdf')); c.poly(P([(X + dx + 5, Y + dy + 4), (X + dx + 16, Y + dy - 2), (X + dx + 5, Y + dy - 4)]), rgb('#1f1c20'))
    s.stamp(c, x, y, .85, .35)

_hand = {}
def hand(s, x, y, size=.093, shadow=None):
    """Nora's right hand with the tweezers; x, y: the tip of the tweezers; size: points to a unit of the drawing (1400 units from tip to sleeve)."""
    if not _hand:
        d = os.path.dirname(os.path.abspath(__file__)); _hand['i'] = np.asarray(Image.open(d + '/hand.png')).astype(F) / 255; _hand['j'] = json.load(open(d + '/hand.json'))
    I, (tx, ty) = _hand['i'], _hand['j']['tip']; k = size * s.px; A = F([[k, 0, 0], [0, k, 0]]); W, H = int(I.shape[1] * k), int(I.shape[0] * k)
    m = cv2.resize(I[..., 3], (W, H), interpolation=cv2.INTER_AREA); c = cv2.resize(I[..., :3] * I[..., 3:], (W, H), interpolation=cv2.INTER_AREA) / np.maximum(m, 1e-3)[..., None]
    x0, y0 = int(round(x * s.px - tx * k)), int(round(y * s.px - ty * k))
    dx, dy = shadow or (44, 30); yy = np.linspace(0, 1, H)[:, None]
    # it hangs above the board: its shadow lies away from it, softer the higher
    p = int(24 * s.px); d = np.pad(m, p); near = cv2.GaussianBlur(d, (0, 0), 3.2 * s.px)
    s._shade_in(near * .74, x0 - p + int(dx * s.px), y0 - p + int(dy * s.px))
    j0, i0, j1, i1 = max(0, y0), max(0, x0), min(s.H_, y0 + H), min(s.W_, x0 + W); q = m[j0 - y0:j1 - y0, i0 - x0:i1 - x0]; Q = q[..., None]
    s._front(slice(j0, j1), slice(i0, i1), c[j0 - y0:j1 - y0, i0 - x0:i1 - x0], q)

def tuft(s, x, y, h, cols, n=11, seed=0, shadow=.6):
    """A tuft of dry grass, every blade by itself."""
    r = np.random.default_rng(seed); c = Canvas(h * 2.4 + 4, h * 1.2 + 3, h * 1.2 + 2, h * 1.15 + 1, s.px); X, Y = c.fx, c.fy
    for i in range(n):
        u = r.uniform(-1, 1); l = h * r.uniform(.55, 1.) * (1 - .25 * abs(u)); e = F([X + u * h * .75 + h * .12, Y - l * (1 - .28 * abs(u))]); q = F([X + u * h * .14, Y]); k = curve([q, (q + e) / 2 + F([-u * h * .10, -h * .10]), e], 5)
        c.poly(ribbon(k + F([.22, .1]), .75, .2), rgb('#4a3322')); c.poly(ribbon(k, .7, .15), np.clip(rgb(cols[int(r.integers(len(cols)))]) * r.uniform(.85, 1.15), 0, 1))
    s.stamp(c, x, y, shadow, .35)

def house(s, ring, h=4.5, wall='#efe6d6', roof='#b34a30'):
    """A house of white card on its true ground plan, its roof a folded red sheet."""
    ring = np.asarray(ring, F); slab(s, ring, wall, h, '#d9cdb8')
    (cx, cy), (w, d), a = cv2.minAreaRect(ring - F([0, h])); b = cv2.boxPoints(((cx, cy), (w + 1.2, d + 1.2), a))
    if np.linalg.norm(b[0] - b[1]) < np.linalg.norm(b[1] - b[2]): b = np.roll(b, -1, 0)      # b0-b1 the long side
    g0, g1 = (b[0] + b[3]) / 2 - F([0, 2.6]), (b[1] + b[2]) / 2 - F([0, 2.6])
    up, dn = ((b[0], b[1]), (b[3], b[2])) if b[0][1] + b[1][1] < b[3][1] + b[2][1] else ((b[3], b[2]), (b[0], b[1]))
    s.area([up[0], up[1], g1, g0], lighter(roof, .16), up=.3); s.area([dn[0], dn[1], g1, g0], roof, up=.3); s.line([g0, g1], .5, lighter(roof, .4), up=0, smooth=False)

def rule(s, x0, y0, x1, y1, first, days, week, wide=38, marks=None):
    """A triangular scale lying on its side: two white faces and the ridge between them, a groove with a red thread of paint. One day to `step` points, one stroke to two hours.
    first: the number at the start; days: how many; x0 is where the first stroke stands. Gives at(day) -> x, y on the far edge."""
    p0, p1 = F([x0, y0]), F([x1, y1]); u = (p1 - p0) / np.linalg.norm(p1 - p0); v = F([-u[1], u[0]]); L = float(np.linalg.norm(p1 - p0)); step = L / days
    at = lambda a, b: p0 + u * a + v * b
    box = lambda b0, b1, a0=-60, a1=None: [at(a0, b0), at(a1 or L + 80, b0), at(a1 or L + 80, b1), at(a0, b1)]
    r = wide * .56
    slab(s, [q + F([0, 6]) for q in box(0, wide)], '#efe9da', 6, '#cfc6b2')
    s.area(box(0, r), '#fbf6e8', up=0); s.area(box(r, wide), '#ddd4c0', up=0); s.area(box(r - .5, r + .7), '#fffdf4', up=0); s.area(box(r + .7, r + 1.7), '#b8ad98', up=0)
    s.area(box(wide * .84, wide * .90), '#c4452c', up=0); s.area(box(wide * .90, wide * .925), '#7d2b1f', up=0)
    for i in range(-12, days * 12 + 20):
        a = i * step / 12; k = 9.5 if i % 12 == 0 else 6.4 if i % 6 == 0 else 3.6; w = .95 if i % 12 == 0 else .6
        s.area([at(a - w / 2, .4), at(a + w / 2, .4), at(a + w / 2, k), at(a - w / 2, k)], '#2b2430', up=0)
    t = math.degrees(math.atan2(u[1], u[0]))
    for d in range(-1, days + 1):
        q = at(d * step + 2.6, r - 2.4); s.words(str(first + d), ('Vollkorn', 700), 13.5, q[0], q[1], '#2b2430', turn=t, up=0) if first + d < 32 else None
        q = at(d * step + 2.6, wide * .80); s.words(week[d % 7], ('Vollkorn', 500), 9.5, q[0], q[1], '#54484c', turn=t, up=0)
    return lambda d: at(d * step, 0)

def pencil(s, x, y, angle, l=150, w=7.5, colour='#2f5a45'):
    """A six-sided wooden pencil, sharpened with a knife; x, y: its point."""
    t = math.radians(angle); u = F([math.cos(t), math.sin(t)]); v = F([-u[1], u[0]]); at = lambda a, b: F([x, y]) + u * a + v * b; h = w / 2
    s.area([at(0, 0), at(20, -h), at(l, -h), at(l, h), at(20, h)], '#3a2a20', up=4.5)
    for b0, b1, k in ((-h, -h * .42, .30), (-h * .42, h * .42, .04), (h * .42, h, -.34)): s.area([at(19, b0), at(l, b0), at(l, b1), at(19, b1)], lighter(colour, k), up=0)
    s.area([at(24, -h * .30), at(l, -h * .30), at(l, -h * .16), at(24, -h * .16)], lighter(colour, .55), up=0)
    for b0, b1, k in ((-h, -h * .3, '#f0d3a0'), (-h * .3, h * .35, '#dfb47a'), (h * .35, h, '#b98650')): s.area([at(5.4, b0 * .27), at(5.4, b1 * .27), at(21 - 2.5 * abs(b1 + b0) / w, b1), at(23.4, (b0 + b1) / 2), at(21 - 2.5 * abs(b1 + b0) / w, b0)], k, up=0)
    s.area([at(0, 0), at(6.2, -h * .30), at(6.8, 0), at(6.2, h * .30)], '#3b3a42', up=0); s.line([at(1, -.1), at(6, -h * .16)], .6, '#8b8a94', up=0)

def figure_card(s, x, y, h, colour='#fdf6e6', staff='#e4572a', flip=False):
    """A person of white card as they stand on models, walking, with a levelling staff over the arm."""
    c = Canvas(h * 1.4 + 6, h * 1.7 + 4, h * .6 + 3, h * 1.6 + 2, s.px); f = -1 if flip else 1; k = h / 100.
    P = lambda q: [(c.fx + f * a * k, c.fy - b * k) for a, b in q]; col = rgb(colour)
    for j, (dx, g) in enumerate(((1.2, .55), (0, 1.))):
        cc = col * g; O = lambda q: c.poly(np.asarray(P(q), F) + F([dx * .5, dx * .35]), cc)
        O([(2, 46), (12, 46), (24, 4), (32, 3), (32, 0), (17, 0), (14, 6)]); O([(-10, 46), (4, 46), (-8, 22), (-20, 4), (-12, 1), (-14, -2), (-28, 3), (-19, 24)])
        O(curve([(-12, 44), (13, 44), (13, 70), (9, 82), (-6, 82), (-11, 66)], 6, True)); O([(5, 78), (11, 76), (24, 60), (32, 62), (31, 56), (20, 54)]); O(curve([(-5, 88), (0, 99), (9, 98), (11, 89), (5, 83)], 6, True)); O([(-1, 80), (6, 80), (6, 88), (-1, 88)])
    for i in range(8): b0, b1 = 2 + i * 16, 18 + i * 16; c.poly(P([(29, b0), (34, b0), (34, b1), (29, b1)]), rgb(staff) if i % 2 else rgb('#fffaf0'))
    s.stamp(c, x, y, .85, .3)

def tracing(s, x, y, w, h, r=11, seed=3):
    """Tracing paper off the roll, a planting plan begun on it in soft pencil and crayon: crowns, a path, a bank. x, y: upper left of the open sheet; the roll lies at its right end."""
    g = np.random.default_rng(seed); q = F([(x, y + 5), (x + w, y), (x + w + 3, y + h), (x, y + h + 6)])
    m, x0, y0 = s._mask([q]); keep = s.C[y0:y0 + m.shape[0], x0:x0 + m.shape[1]].copy()
    s.area(q, lambda X, Y: (keep * .07 + rgb('#fff2d6') * .95).clip(0, 1), up=.7)
    pen = '#5a4a50'
    def lead(p, k=1.):                                # soft pencil: thick and thin, never quite the same, and it stops a moment
        p = curve(p, 9) if len(p) > 2 and len(p) < 20 else F(p); n = len(p)
        for i0 in range(0, n - 1, 12):
            z = p[i0:i0 + 13]; s.line(z, .72 * k * g.uniform(.8, 1.15), mix(pen, '#fff2d6', g.uniform(0, .22)), up=0, smooth=False) if len(z) > 1 else None
    def crown(X, Y, a, kind, tone):
        t = np.linspace(0, 6.283, 60); wob = 1 + (.09 * np.abs(np.sin(t * 5.5 + X)) if kind else .02 * np.sin(t * 3 + X)); o = np.stack([X + a * wob * np.cos(t), Y + a * .84 * wob * np.sin(t)], 1)
        for e in np.arange(-a, a, 1.15):              # crayon, laid in one direction, leaving the paper to the light
            c_ = math.sqrt(max(0, 1 - (e / a) ** 2)) * a * .92; cut = -c_ + (c_ * g.uniform(.25, .75) if e < a * .25 else c_ * g.uniform(0, .25)); d = F([.80, -.60]); v = F([.60, .80])
            p0, p1 = F([X, Y]) + (v * e + d * cut) * F([1, .84]), F([X, Y]) + (v * e + d * c_) * F([1, .84]); s.line([p0, p1], g.uniform(.7, 1.05), mix(tone, '#fff2d6', g.uniform(.12, .42)), end=.5, up=0, smooth=False)
        lead(o); lead([(X - 1.7, Y), (X + 1.7, Y)]); lead([(X, Y - 1.7), (X, Y + 1.7)])
    P = lambda a, b: (x + a * w, y + b * h)
    for d in range(4): lead([P(0, .74 + d * .055), P(.3, .82 + d * .05), P(.62, .92 + d * .05)], .75)
    for e in np.linspace(0, 1, 26): a_ = F(P(.02 + e * .60, .745 + .20 * e)); s.line([a_, a_ + F([-1, 5 + g.uniform(-1, 3)])], .5, mix(pen, '#fff2d6', .4), up=0)
    for a, b, c, k, t in ((.14, .16, 10, 1, '#8aa255'), (.33, .15, 8, 0, '#d9a441'), (.46, .19, 9, 1, '#8aa255'), (.63, .24, 12, 0, '#a978b4'), (.82, .33, 8, 1, '#8aa255'), (.88, .17, 7, 0, '#d9a441'), (.12, .60, 8, 0, '#a978b4'), (.36, .66, 11, 1, '#8aa255'), (.80, .84, 9, 1, '#d9a441'), (.66, .74, 6, 0, '#8aa255')): crown(*P(a, b), c, k, t)
    for d in (0, 9): lead([P(0, .30 + d / h), P(.22, .42 + d / h), P(.48, .38 + d / h), P(.70, .55 + d / h), P(1.0, .61 + d / h)], 1.1)
    p0, p1 = F([x + w - 2, y - 7]), F([x + w + 1, y + h + 9]); n = 15                          # the roll
    s.area([p0, p0 + (r * 2, 0), p1 + (r * 2, 0), p1], '#e0cfa8', up=r * .8)
    for i in range(n):
        u = (i + .5) / n; k = 1.04 - .34 * abs(u - .30) ** 1.2 - .16 * (u > .8); a, b = p0 + (2 * r * i / n, 0), p0 + (2 * r * (i + 1) / n + .3, 0); a1, b1 = p1 + (2 * r * i / n, 0), p1 + (2 * r * (i + 1) / n + .3, 0)
        s.area([a, b, b1, a1], np.clip(rgb('#fff0d0') * k, 0, 1), up=0)
    s.line([p0 + (r * .5, 0), p1 + (r * .5, 0)], .7, '#fffaf0', up=0, smooth=False)
    s.area(oval(p0[0] + r, p0[1] + .6, r, 2.6), '#c9b587', up=0); s.area(oval(p0[0] + r, p0[1] + .8, r * .52, 1.4), '#6b5140', up=0); s.line(oval(p0[0] + r, p0[1] + .7, r * .76, 2.), .5, '#9c8760', up=0)

def sluice(s, xa, xb, y, h=11):
    """The lock in the dike: two cheeks of pale card, a pair of timber gates closed to a flat V against the tide, a foot bridge with its rail."""
    for a, b in ((xa - 5, xa), (xb, xb + 5)): slab(s, [(a, y - 9), (b, y - 9), (b, y + 9), (a, y + 9)], '#efe4cf', h, '#d3c4a6')
    c = (xa + xb) / 2
    for a, b, k in ((xa, c, 1.), (xb, c, .8)):
        ya, yb = y + 2, y - 1.4; slab(s, [(a, ya), (b, yb), (b, yb + 1.6), (a, ya + 1.6)], '#a4643c', h - 3, tuple(rgb('#7b4327') * k)); 
        for t in (.3, .6): x_ = a + (b - a) * t; y_ = ya + (yb - ya) * t + 1.4; s.line([(x_, y_ - h + 3.4), (x_, y_)], .5, '#4b2717', up=0)
    s.area([(xa - 4, y - h - 6), (xb + 4, y - h - 6), (xb + 4, y - h - 3.2), (xa - 4, y - h - 3.2)], '#c9a878', up=.6)
    s.line([(xa - 4, y - h - 9), (xb + 4, y - h - 9)], .6, '#fdf6e6', up=0)
    for x in np.linspace(xa - 4, xb + 4, 5): s.line([(x, y - h - 9), (x, y - h - 4)], .55, '#fdf6e6', up=0)
