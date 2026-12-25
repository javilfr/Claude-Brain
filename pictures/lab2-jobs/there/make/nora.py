"""Nora on a folding stool at a field easel, seen from behind and to the left; the pose after "Acquerelli en plein air", the back after the painter in the Grand Teton.
Body axes: f forward, l to her left, z up, metres."""
import math, os
import numpy as np
from skimage.measure import marching_cubes
from land import fbm, vnoise, ground, smooth

AT = {'phone': (-.98, 4.0), 'desk': (-2.5, 6.6)}
TURN = math.radians(-52)       # she looks to the right of our view


def cap(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t), t


def ell(p, c, r, R=None):
    q = p - np.array(c)
    if R is not None: q = q @ R
    r = np.array(r); k = np.linalg.norm(q / r, axis=1); k2 = np.linalg.norm(q / r ** 2, axis=1) + 1e-9
    return k * (k - 1) / k2


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def coat(p):
    f, l, z = p.T
    # the bent back: hips, waist, chest, shoulders
    d = ell(p, (-.03, 0, .52), (.185, .215, .17))
    d = smin(d, ell(p, (.015, 0, .72), (.150, .185, .20), ry(.25)), .09)
    d = smin(d, ell(p, (.075, 0, .90), (.150, .205, .17), ry(.45)), .08)
    d = smin(d, ell(p, (.085, 0, .985), (.10, .215, .075), ry(.4)), .06)
    # the skirt of the coat over seat and thighs
    d = smin(d, ell(p, (.02, 0, .47), (.215, .235, .115)), .05)
    d = smin(d, ell(p, (.13, .10, .53), (.17, .115, .10)), .05); d = smin(d, ell(p, (.13, -.10, .53), (.17, .115, .10)), .05)
    # sleeves
    for a, b, c in (((.095, -.205, .965), (.255, -.300, .755), (.500, -.165, .865)), ((.095, .205, .965), (.205, .285, .715), (.415, .150, .680))):
        u, t = cap(p, a, b, .078, .064); w, t2 = cap(p, b, c, .064, .046)
        u = u - .009 * np.sin(t * 24 + 2 * l * 20) * smooth(.45, .9, t); w = w - .009 * np.sin(t2 * 22 + l * 30) * smooth(.8, 0, t2)
        d = smin(d, smin(u, w, .03), .045)
    # the hood lies on the back
    d = smin(d, ell(p, (-.018, 0, 1.010), (.105, .150, .058), ry(.95)), .034)
    # folds: from the shoulders to the waist, round the waist where the cord draws it in
    folds = .013 * np.sin(l * 34 + 5 * np.sin(z * 9) + z * 16) * smooth(.62, .78, z) * smooth(.98, .86, z) * smooth(.10, -.03, f)
    folds += .012 * np.sin(l * 46 + 3 * np.sin(z * 14)) * smooth(.62, .52, z) * smooth(.36, .46, z)
    d = d - folds + .020 * np.exp(-((z - .645 - .06 * f) / .016) ** 2)
    d = d - .004 * vnoise(f * 26, l * 26 + z * 19, 3)
    return np.maximum(d, .405 - z + .02 * np.sin(l * 30))


def trousers(p):
    d = 1e3 * np.ones(len(p))
    for s in (-1, 1):
        u, t = cap(p, (.02, s * .10, .50), (.435, s * .155, .535), .098, .072)
        w, t2 = cap(p, (.435, s * .155, .535), (.345 + .02 * s, s * .15, .15), .070, .054)
        u = u - .006 * np.sin(t * 26) * smooth(.4, .9, t); w = w - .007 * np.sin(t2 * 20 + s) * smooth(.75, .1, t2)
        d = np.minimum(d, smin(u, w, .03))
    return d


def boots(p):
    d = 1e3 * np.ones(len(p))
    for s in (-1, 1):
        x = .345 + .02 * s; y = s * .15
        u, _ = cap(p, (x, y, .215), (x, y, .07), .062, .055)
        v = ell(p, (x + .075, y + s * .012, .055), (.135, .052, .055)); w = ell(p, (x - .01, y, .05), (.065, .05, .055))
        so = np.maximum(ell(p, (x + .055, y + s * .01, .010), (.175, .062, .030)), -(p[:, 2]) - .02)
        d = np.minimum(d, np.minimum(smin(smin(u, v, .04), w, .03), so))
    return np.maximum(d, -.012 - p[:, 2])


def scarf(p):
    q = (p - np.array([.135, 0, 1.055])) @ ry(.55)
    r = np.hypot(q[:, 0], q[:, 1] * .92); a = np.arctan2(q[:, 1], q[:, 0])
    d = np.hypot(r - .088, (q[:, 2] - .006 * np.sin(a * 3)) * .80) - .036
    d2, t = cap(p, (.055, -.085, 1.075), (-.115, -.115, .875), .034, .040)
    d2 = np.maximum(np.abs((p[:, 0] + .03 - (p[:, 2] - .93) * .74)) - .016, d2 - .012) if False else d2
    return np.minimum(d - .004 * np.sin(a * 13 + q[:, 2] * 60), d2 - .003 * np.sin(p[:, 1] * 160))


def headshape(p):
    d = ell(p, (.225, 0, 1.175), (.098, .078, .112), ry(.25))
    d = smin(d, ell(p, (.285, 0, 1.125), (.052, .050, .060)), .04)       # jaw
    d = smin(d, ell(p, (.322, 0, 1.165), (.024, .014, .022)), .015)        # nose, hardly seen
    u, _ = cap(p, (.13, 0, 1.03), (.19, 0, 1.11), .052, .050)
    d = smin(d, u, .03)
    for s in (-1, 1): d = np.minimum(d, ell(p, (.215, s * .080, 1.160), (.020, .010, .030)))
    return d


def hair(p):
    d = ell(p, (.200, 0, 1.165), (.102, .090, .105), ry(.2))
    d = np.maximum(d, (p[:, 0] - .235 - .25 * (p[:, 2] - 1.16)))
    d = d - .0035 * np.sin(np.arctan2(p[:, 1], p[:, 2] - 1.30) * 60)
    # the plait: three strands down the back
    path = np.array([(.118, .012, 1.105), (.060, .026, 1.060), (-.030, .040, 1.02), (-.092, .046, .955), (-.120, .046, .88), (-.132, .040, .80), (-.128, .034, .725)])
    dd = 1e3 * np.ones(len(p)); L = 0
    for i in range(len(path) - 1):
        q, t = cap(p, path[i], path[i + 1], .030 - .0022 * i, .030 - .0022 * (i + 1))
        s = (i + t) * 2.3
        side = p[:, 1] - (path[i][1] + (path[i + 1][1] - path[i][1]) * t)
        q = q - .0065 * np.sin(2 * math.pi * (s + np.abs(side) * 22)); dd = np.minimum(dd, q)
    q, _ = cap(p, path[-1], path[-1] + np.array([.004, -.004, -.075]), .022, .008)
    return np.minimum(smin(d, dd, .02), q)


def hat(p):
    q = (p - np.array([.212, 0, 1.215])) @ ry(-.12)
    d = ell(q, (0, 0, 0), (.115, .102, .108)); d = np.maximum(d, -.020 - q[:, 2])
    a = np.arctan2(q[:, 1], q[:, 0])
    rr = np.hypot(q[:, 0] / 1.10, q[:, 1]); brim = np.maximum(np.abs(rr - .104) - .012, np.abs(q[:, 2] + .012) - .028)
    d = np.minimum(d - .0022 * np.sin(a * 34), brim - .0035 * np.sin(a * 34) - .004)
    bob = np.linalg.norm(q - np.array([-.012, 0, .122]), axis=1) - .034 - .006 * vnoise(q[:, 0] * 90 + q[:, 2] * 60, q[:, 1] * 90, 5)
    return np.minimum(d, bob)


def hands(p):
    d = 1e3 * np.ones(len(p))
    u = ell(p, (.545, -.143, .885), (.050, .030, .036), ry(-.35)); v, _ = cap(p, (.565, -.13, .892), (.610, -.112, .900), .013, .010); w, _ = cap(p, (.57, -.15, .875), (.612, -.125, .888), .012, .010); x, _ = cap(p, (.548, -.115, .885), (.600, -.108, .897), .012, .010)
    d = np.minimum(d, smin(smin(smin(u, v, .015), w, .012), x, .012))
    u = ell(p, (.455, .125, .668), (.055, .038, .030), ry(.1)); d = np.minimum(d, u)
    for k in range(4): w, _ = cap(p, (.475, .100 + k * .017, .668), (.525, .092 + k * .019, .640 - .004 * k), .011, .009); d = smin(d, w, .010)
    return d


def surface(fn, lo, hi, h):
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([fn(G[i:i + 400000]) for i in range(0, len(G), 400000)]).reshape([len(a) for a in ax])
    v, f, _, _ = marching_cubes(D.astype(np.float32), 0.)
    return v * h + np.array(lo), f


def build(S, which):
    x0, y0 = AT[which]
    z0 = float(ground(np.array([x0]), np.array([y0]), False)[0][0]) + .012
    c, s = math.cos(math.pi / 2 + TURN), math.sin(math.pi / 2 + TURN)
    M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    W = lambda v: np.asarray(v, float) @ M.T + [x0, y0, z0]
    parts = [(coat, (-.32, -.42, .36), (.60, .42, 1.16), .0075, '#1f6478'), (trousers, (-.12, -.30, .08), (.56, .30, .68), .0075, '#c8a878'), (boots, (.24, -.26, -.02), (.60, .26, .29), .0065, '#6b3d26'),
             (scarf, (-.16, -.18, .78), (.30, .18, 1.16), .0055, '#efe2c4'), (headshape, (.08, -.12, 1.0), (.37, .12, 1.32), .0055, '#e6ad88'), (hair, (-.2, -.13, .62), (.33, .13, 1.32), .0048, '#b0713a'), (hat, (.05, -.16, 1.13), (.37, .16, 1.40), .0045, '#cc3f2a'), (hands, (.36, -.21, .58), (.66, .21, .96), .0045, '#e6ad88')]
    for fn, lo, hi, h, color in parts:
        v, f = surface(fn, lo, hi, h)
        base = S.srgb(color); col = np.tile(base, (len(v), 1))
        if fn is coat: col = col * (1 + .10 * vnoise(v[:, 0] * 30, v[:, 1] * 30 + v[:, 2] * 30, 9))[:, None]; col[(np.abs(v[:, 2] - .645 - .06 * v[:, 0]) < .012)] = S.srgb('#123f4c')
        if fn is scarf:
            a = np.arctan2(v[:, 1], v[:, 0] - .135); st = (np.sin(np.where(v[:, 2] > 1.0, a * 9, v[:, 2] * 110)) > .55); col[st] = S.srgb('#c98a2c')
        if fn is hat:
            col = col * (1 + .16 * np.sin(np.arctan2(v[:, 1], v[:, 0] - .212) * 34))[:, None]; col[v[:, 2] > 1.303] = S.srgb('#f2e6cc'); 
            k = np.abs(v[:, 2] - 1.262) < .010; col[k] = S.srgb('#f2e6cc')
        if fn is hair: col = col * (1 + .22 * vnoise(v[:, 1] * 120, v[:, 2] * 22 + v[:, 0] * 20, 6))[:, None]
        S.mesh('nora_' + fn.__name__, W(v), f[:, ::-1].astype(np.int32), S.node_mat(fn.__name__, vcol=True, rough=.85, spec=.15), 'nora', col=np.clip(col, 0, 1), smooth_=True)
    # the pencil in her hand
    B = S.Batch(); B.add(S.tube(W([(.545, -.135, .945), (.628, -.110, .885)]), .0055, 6), '#e2a02c'); B.done('pen', 'nora')
    # folding stool, its canvas and crossed legs
    B = S.Batch()
    for l in (-.17, .17):
        for a, b in (((-.17, l, 0), (.15, l, .40)), ((.15, l * .93, 0), (-.17, l * .93, .40))): B.add(S.tube(W([a, b]), .012, 8), '#8b5e34')
    for f in (-.17, .15):
        for z in (0.02, .40): B.add(S.tube(W([(f, -.18, z), (f, .18, z)]), .012, 8), '#8b5e34')
    B.done('stool', 'stool')
    # the easel: three legs, a mast, the board with the tracing paper; the scale lies on the ledge
    bx, by, bz = .78, -.05, .86
    tilt = .30
    ez = float(ground(*[np.array([q]) for q in W([[bx, by, 0]])[0][:2]], False)[0][0]) - z0
    B = S.Batch()
    n = np.array([-math.cos(tilt), 0, math.sin(tilt)]); up = np.array([math.sin(tilt), 0, math.cos(tilt)]); C = np.array([bx, by, bz])
    def E(u, v, w=0.): return C + np.array([0, -1, 0]) * u + up * v + n * w         # u to the right as she sees it
    wood = '#b98548'
    for u in (-.30, .30): B.add(S.tube(W([E(u * .25, .30, -.03), E(u, -.80, -.02) + [-.06, 0, ez * .6]]), [.013, .012], 8), wood)
    B.add(S.tube(W([E(0, .42, -.035), (bx + .62, by, ez - .06)]), .012, 8), wood)
    B.add(S.tube(W([E(0, -.38, -.03), E(0, .50, -.03)]), .014, 8), wood)
    bw, bh = .70, .52
    def slab(u0, u1, v0, v1, w0, w1, c):
        q = [E(u0, v0, w0), E(u1, v0, w0), E(u1, v1, w0), E(u0, v1, w0), E(u0, v0, w1), E(u1, v0, w1), E(u1, v1, w1), E(u0, v1, w1)]
        B.add((W(q), S.box((1, 1, 1))[1]), c)
    slab(-bw / 2, bw / 2, -bh / 2, bh / 2, -.018, 0, '#cfa56a'); slab(-bw / 2, bw / 2, -bh / 2 - .012, -bh / 2, -.02, .055, '#a97440'); slab(-.05, .05, bh / 2 - .01, bh / 2 + .02, -.02, .02, '#8b5e34')
    B.done('easel', 'easel')
    # tracing paper, one corner lifted by the wind
    N = 26; ss, tt = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, N)); w, h = .655, .458
    lift = .003 + .055 * np.maximum(0, (ss + (1 - tt) - 1.35) / .65) ** 2
    v = np.array([E((a - .5) * w, (b - .5) * h + .006, q) for a, b, q in zip(ss.ravel(), tt.ravel(), lift.ravel())])
    i = np.arange((N - 1) * N).reshape(N - 1, N)[:, :-1].ravel(); f = np.stack([i, i + 1, i + N + 1, i + N], 1)
    S.mesh('sketch', W(v), f, S.node_mat('sketch', image=os.path.join(S.ART, 'sketch.png'), rough=.7, emit=.42), 'sheet', uv=np.stack([ss, tt], -1).reshape(-1, 2), smooth_=True)
    B = S.Batch()
    q = [E(-.28, -.245, .012), E(.16, -.245, .012), E(.16, -.245, .040), E(-.28, -.245, .040), E(-.28, -.212, .026), E(.16, -.212, .026)]
    B.add((W(q), [[0, 1, 2, 3], [3, 2, 5, 4], [0, 4, 5, 1], [0, 3, 4], [1, 5, 2]]), '#fffdf2')
    for k in range(23): B.add(S.tube(W([E(-.27 + k * .0185, -.243, .0415), E(-.27 + k * .0185, -.243 + (.024 if k % 5 == 0 else .013), .0415 - (.010 if k % 5 == 0 else .005))]), .0012, 4), '#2a2a2a' if k % 5 else '#c23a28')
    B.done('ruler', 'easel')
