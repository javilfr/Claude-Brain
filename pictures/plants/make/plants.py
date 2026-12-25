"""How each plant on the terrace grows. Every function takes the scene, the place where the pot stands, and a dice; sizes are metres."""
import numpy as np
from core import unit, TS
PI = np.pi
# ---- outlines of leaves, once, as cut-outs
def cutouts(sc):
    c = sc.cut; r = np.random.default_rng(5)
    # monstera: a heart, slit from the edge between the side veins, with holes beside the midrib
    for k in range(3):
        rr = np.random.default_rng(50 + k); t = np.linspace(0, 1, 90)
        half = lambda t: .485 * np.clip(np.sin(PI * np.clip(t, 0, 1) ** .62) ** .72, 0, 1)
        L = [(.5 - half(q) * (1 if q > .0 else 0), .085 + .895 * q) for q in t]; Rr = [(1 - x, y) for x, y in L][::-1]
        L[0] = (.5, .135); heart = [(.5, .15), (.44, .075), (.34, .035), (.22, .06)] + L[14:] + Rr[:-14] + [(.78, .06), (.66, .035), (.56, .075)]
        import cv2
        ss = 4; Z = TS * ss; im = np.zeros((Z, Z), np.uint8); cv2.fillPoly(im, [np.round(np.array(heart) * Z).astype(np.int32)], 255)
        for side in (-1, 1):
            for i in range(5):
                y0 = .25 + i * .135 + rr.normal(0, .008); w = .012 + .008 * rr.random(); inn = .15 + .08 * rr.random() + (i in (0, 5)) * .07; a = np.array([.5 + side * inn, y0 + inn * .55 + .02]); b = np.array([.5 + side * .56, y0 + .56 * .62 + .03])
                n = np.array([-(b - a)[1], (b - a)[0]]); n = n / np.linalg.norm(n); m = (a + b) / 2 + n * side * .014
                cv2.fillPoly(im, [np.round(np.array([a, m + n * w * .75, b + n * w * 2.1, b - n * w * 2.1, m - n * w * .75]) * Z).astype(np.int32)], 0); cv2.circle(im, tuple(np.round(a * Z).astype(int).tolist()), int(w * .8 * Z), 0, -1)
                if i in (1, 2, 3) and rr.random() < .85:
                    h = np.array([.5 + side * (.055 + .02 * rr.random()), y0 + .085]); cv2.ellipse(im, tuple(np.round(h * Z).astype(int).tolist()), (int(.034 * Z), int(.013 * Z)), 35 * side, 0, 360, 0, -1)
        c.add(f'monstera{k}', cv2.GaussianBlur(cv2.resize(im, (TS, TS), interpolation=cv2.INTER_AREA), (3, 3), 0))
    a = np.linspace(0, 2 * PI, 240)
    for k in range(4):  # geranium: round, with shallow lobes and small teeth, open at the stalk
        rad = .47 * (1 - .07 * np.abs(np.sin(a * 3.5 + k)) ** .6 - .022 * np.abs(np.sin(a * 17 + k))) ; op = np.exp(-((np.angle(np.exp(1j * (a + PI / 2)))) / .22) ** 2); rad = rad * (1 - .62 * op)
        c.poly(f'geranium{k}', np.stack([.5 + rad * np.cos(a), .48 + rad * np.sin(a)], -1))
    for k in range(3):  # passion flower: five fingers from one point
        pts = []; q = np.random.default_rng(70 + k)
        for i in range(5):
            an = (i - 2) * .62 + q.normal(0, .05); ln = (.60, .74, .82, .74, .60)[i] * q.uniform(.93, 1.05); w = .088
            e, n = np.array([np.sin(an), np.cos(an)]), np.array([np.cos(an), -np.sin(an)]); o = np.array([.5, .14]); s = np.linspace(.12, 1, 9); wd = np.sin(PI * s ** .8) ** .75 * w
            pts += [o + e * ln * x - n * y for x, y in zip(s, wd)] + [o + e * ln * x + n * y for x, y in list(zip(s, wd))[::-1]]
        c.poly(f'passion{k}', np.clip(pts, .01, .99))
    for k in range(3):  # floret of the geranium: five petals
        q = np.random.default_rng(80 + k); rad = .30 + .18 * np.abs(np.cos(a * 2.5 + k)) ** .55 * (1 + .1 * np.sin(a + k)); c.poly(f'floret{k}', np.stack([.5 + rad * np.cos(a), .5 + rad * np.sin(a)], -1))
    for k in range(4):  # caper leaf, nearly round
        c.poly(f'round{k}', np.stack([.5 + .40 * np.cos(a) * (1 - .10 * np.sin(a)), .5 + .47 * np.sin(a) + .03 * np.sin(a) ** 9], -1))
ov = lambda t: np.sin(PI * np.clip(t, 0, 1) ** .8) ** .85          # a plain leaf
bra = lambda t: np.sin(PI * np.clip(t, 0, 1) ** .62) ** .8          # a bract, broad below, pointed
lan = lambda t: np.clip((1 - t) ** .55 * np.minimum(1, t * 9 + .45), 0, 1)
def rdir(r, n): v = r.normal(size=(n, 3)); return unit(v)
def wander(r, a, b, k, amp, sag=0.):
    t = np.linspace(0, 1, k)[:, None]; w = np.cumsum(r.normal(size=(k, 3)), 0); w -= w[0] + t * (w[-1] - w[0]); w[:, 2] *= .7
    return a + (np.asarray(b) - a) * t + w * amp + np.array([0, 0, -sag]) * (4 * t * (1 - t))
# ---- pots
def pot(sc, c, R, H, kind, r, dry, saucer=True, soil_r=None, shrink=.0, lime=.5):
    """a pot turned on the wheel, its soil, its saucer. dry 1: pale soil, shrunk from the rim, dry saucer; dry 0: dark soil, water in the saucer; between: fine"""
    C = dict(clay=('#f7b27e', '#e48a55', '#a55a58'), old=('#f3c49a', '#d9976b', '#9d6262'), ochre=('#ffd75e', '#ecae2c', '#a56a2c'), green=('#86c795', '#2f8c6b', '#1b5a55'), blue=('#8fb6e6', '#3d6fbf', '#22417f'), white=('#fffaf0', '#f0e6da', '#9fa3c6'), pink=('#f6bfa2', '#e3937a', '#a55f68'))[kind]
    glaz = kind in ('ochre', 'green', 'blue'); x, y, z = c; h0 = z + (.035 if saucer else 0)
    par = (0, 0, 1, 1) if glaz or kind == 'white' else (lime, .55 * (1 - dry), 1, 1); mat = 'enamel' if glaz else 'clay'; lw = 1.15
    if saucer:
        s = sc.pieces(1, 'clay', '#f2ac7c', '#dc8753', '#a05a58', lw, par=(lime * .9, .8 * (1 - dry), 1, 1)); rs = R * 1.12
        sc.lathe([(0, .004), (rs * .82, .004), (rs * .96, .03), (rs, .034), (rs, .042), (rs * .95, .043), (rs * .84, .016)], (x, y, z), s, wob=.004)
        if dry > .75:   # a dry saucer with the white ring the last water left
            q = sc.pieces(1, 'clay', '#f6d3b0', '#e2a67a', '#9a5f5c', .5, par=(1.6, 0, 1, 1)); sc.disc((x, y, z + .017), rs * .86, q)
        else:
            q = sc.pieces(1, 'water', '#9fb6cf', '#6c7596', '#4a3f58', .5); sc.disc((x, y, z + .026), rs * .89, q)
    t = R * .085; p = sc.pieces(1, mat, *C, lw, par=par); hr = H * .20
    if kind == 'green' or kind == 'blue': prof = [(R * .60, 0), (R * .70, H * .1), (R * .93, H * .48), (R * .97, H * .72), (R * .90, H * .90), (R, H * .96), (R, H)]
    elif kind == 'ochre': prof = [(R * .62, 0), (R * .86, H * .74), (R * .86, H * .75), (R * .99, H * .76), (R, H)]
    else: prof = [(R * .68, 0), (R * .87, H - hr), (R * .87, H - hr + .002), (R * .985, H - hr + .004), (R, H - .012), (R * .985, H)]
    sc.lathe(prof, (x, y, h0), p, wob=.006, seed=r.random() * 6)
    rim = sc.pieces(1, mat, *C, .8, par=par); sc.lathe([(R * .985, H), (R * .97, H + .004), (R - t, H)], (x, y, h0), rim, wob=.0)
    inn = sc.pieces(1, 'clay' if not glaz else 'enamel', C[1], C[1], C[2], .7, par=(.3 * dry, 0, 1, 1)); d = H * (.16 if dry > .75 else .11); sc.lathe([(R - t, H), (R - t * 1.25, H - d - .03)], (x, y, h0), inn, flip=True)
    if dry > .75: gap = sc.pieces(1, 'dark', '#2a1a22', '#2a1a22', '#1b1018', 0); sc.disc((x, y, h0 + H - d - .028), R - t * 1.2, gap)
    so = sc.pieces(1, 'soil', '#d8bd9c', '#d8bd9c', '#d8bd9c', .8 if dry > .75 else .5, par=(dry, 0, 0, 0)); sc.disc((x, y, h0 + H - d), (R - t) * (.90 - shrink if dry > .75 else .995), so, dome=.010 if dry > .75 else .012)
    if dry > .75: q = sc.pieces(1, 'soil', '#8d7463', '#8d7463', '#5a4650', 0, par=(.55, 0, 0, 0)); sc.lathe([((R - t) * (.90 - shrink), 0), ((R - t) * (.88 - shrink), -.03)], (x, y, h0 + H - d), q)
    return np.array([x, y, h0 + H - d])
def label(sc, soil, off, r, h=.10):
    p = sc.pieces(1, 'plain', '#fffdf4', '#f4ecdd', '#b9bcd8', .6); a = r.uniform(-.25, .25); sc.sheet(np.asarray(soil) + [off[0] - .012, off[1], -.02], (.024, 0, 0), (a * h, .02, h), p, n=(0, 1, .2)); q = sc.pieces(3, 'plain', '#5b6a9a', '#4a5a8c', '#3b466e', 0)
    for k in range(3): sc.sheet(np.asarray(soil) + [off[0] - .003 + .005 * (k - 1) + a * h * .35, off[1] + .009, h * .22], (.0014, 0, 0), (a * h * .55, .011, h * (.55 - .1 * k)), q + k, n=(0, 1, .2))
def specks(sc, c, R, r, n):  # crumbs beside a pot, a few on the floor
    a = r.random(n) * 2 * PI; q = R * (1 + r.random(n) ** 2 * .5); P = np.stack([c[0] + np.cos(a) * q, c[1] + np.sin(a) * q, np.full(n, c[2] + .003)], -1); i = sc.pieces(n, 'plain', '#8b6650', '#6e4d40', '#40303c', 0)
    sc.blades(P, rdir(r, n) * [1, 1, 0], [0, 0, 1], .012, .011, lambda t: np.ones_like(t), i + np.arange(n), ns=2)
# ---- 7 aloe
def aloe(sc, at, r, dry=1.):
    base = pot(sc, at, .20, .27, 'old', r, dry, lime=1.05, shrink=.03); label(sc, base, (-.10, .09), r, .11); n = 15; k = np.arange(n); an = k * 2.39996 + .5; ring = k / (n - 1.)          # inner leaves last
    el = np.radians(24 + 56 * ring ** 1.05 + r.normal(0, 4, n)); d = np.stack([np.cos(an) * np.cos(el), np.sin(an) * np.cos(el), np.sin(el)], -1); up = np.stack([-np.cos(an) * np.sin(el), -np.sin(an) * np.sin(el), np.cos(el)], -1)
    L = (.40 + .15 * np.sin(PI * (.25 + .6 * ring))) * r.uniform(.92, 1.08, n); L[-3:] *= .8; W = (.122 - .024 * dry) * r.uniform(.9, 1.1, n); bend = r.uniform(-.55, -.1, n) + dry * r.uniform(.0, .55, n) * (1 - ring); b0 = base + np.stack([np.cos(an), np.sin(an), 0 * an], -1) * (.045 * (1 - ring))[:, None] + [0, 0, .005]
    i = sc.pieces(n, 'aloe', '#dbe9ad', '#97bf8d', '#4b7f7b', 1.15, par=(.90 - .10 * dry, 0, 0, 0), rng=r, var=.05); o = lambda t: (1 - t ** 1.75) ** .95 * (1 - .10 * np.exp(-t * 14)) + .010
    C, Nm = sc.blades(b0, d, up, L, W, o, i + k, bend=bend, fold=.34 + .12 * dry, ns=14, nx=5, bow=1.4)
    # the teeth along both edges
    B, D, U, Ls, I = [], [], [], [], []; t = np.linspace(.05, .93, 19)
    for j in range(n):
        s = np.linspace(0, 1, 14); c = np.stack([np.interp(t, s, C[j][:, q]) for q in range(3)], -1); m = np.stack([np.interp(t, s, Nm[j][:, q]) for q in range(3)], -1); tg = unit(np.gradient(c, axis=0)); bb = unit(np.cross(tg, m)); f = .34 + .12 * dry; w = o(t) * W[j] / 2
        for sg in (-1, 1): e = c + bb * (sg * w * np.cos(f))[:, None] + m * (w * np.sin(f))[:, None]; B.append(e); D.append(bb * sg * .8 + tg * .55 + m * .3); U.append(m); Ls.append(np.full(len(t), .0085) * (1 - .5 * t)); I.append(len(t))
    B, D, U, Ls = map(np.concatenate, (B, D, U, Ls)); q = sc.pieces(len(B), 'plain', '#f3ecc0', '#d9c98a', '#7a7a62', .32); sc.blades(B, D, U, Ls, .0062, lambda t: 1 - t, q + np.arange(len(B)), ns=2)
    dead = 4; a2 = r.random(dead) * 2 * PI; i2 = sc.pieces(dead, 'aloe', '#e6bd84', '#c48f5b', '#7a5250', .9, par=(.3, 0, 0, 0)); sc.blades(base + np.stack([np.cos(a2) * .05, np.sin(a2) * .05, 0 * a2 + .01], -1), np.stack([np.cos(a2), np.sin(a2), 0 * a2 + .25], -1), [0, 0, 1], .16, .026, o, i2 + np.arange(dead), bend=1.0, fold=.7, ns=8)
# ---- 4 bird of paradise
def strelitzia(sc, at, r, dry=0.2, flowers=0):
    base = pot(sc, at, .27, .36, 'green', r, dry); label(sc, base, (.12, .15), r, .13); n = 21; an = r.random(n) * 2 * PI; an = np.where(np.arange(n) % 3 == 0, an, np.where(r.random(n) < .5, 0.6, 0.6 + PI) + r.normal(0, .6, n)); rk = np.sort(r.random(n))[::-1]; lean = np.radians(6 + 36 * rk + r.normal(0, 3, n))
    tot = r.uniform(.66, 1.05, n) * (1 - .18 * rk); Lb = .33 + .15 * r.random(n); Lp = tot - Lb; d = np.stack([np.cos(an) * np.sin(lean), np.sin(an) * np.sin(lean), np.cos(lean)], -1); b0 = base + d * [.16, .16, 0] + np.concatenate([r.normal(0, .025, (n, 2)), np.zeros((n, 1))], 1)
    st = sc.pieces(n, 'leaf', '#c9d690', '#7fa768', '#2f5f50', .85, par=(0, 0, 0, 0), rng=r, var=.05); tips = []
    for j in range(n):
        t = np.linspace(0, 1, 9)[:, None]; p = b0[j] + d[j] * Lp[j] * t + np.array([d[j][0], d[j][1], -.12]) * .18 * t ** 2.4 * (1 + rk[j]); sc.tube(p, np.linspace(.0135, .0070, 9), st + j, 6); tips.append((p[-1], unit(p[-1] - p[-2])))
    P = np.array([a for a, _ in tips]); D = np.array([b for _, b in tips]); side = np.stack([-np.sin(an), np.cos(an), 0 * an], -1); up = np.cross(side, D); up = unit(up * np.where(up[:, 2:] > 0, 1, -1)) + r.normal(0, .35, (n, 3))
    i = sc.pieces(n, 'strelitzia', '#a9d38f', '#4f9a68', '#1f5f55', 1.1, par=(17, .55, 1., .8), rng=r, var=.06); sc.blades(P - D * .01, D, up, Lb, Lb * r.uniform(.38, .47, n), lambda t: np.sin(PI * np.clip(t, 0, 1) ** .78) ** .72, i + np.arange(n), bend=r.uniform(.05, .75, n), fold=r.uniform(.12, .5, n), ns=12, nx=5, bow=1.3)
# ---- 5 lemon
def lemon(sc, at, r, dry=1., fruit=True, fruit_dir=(.2, .9)):
    base = pot(sc, at, .265, .43, 'clay', r, dry, lime=.75, shrink=.02); label(sc, base, (-.13, .12), r, .13); bk = sc.pieces(1, 'bark', '#c9b48e', '#9a8468', '#54474f', 1.); c = base + [0.02, 0, .82]; tr = wander(r, base - [0, 0, .02], base + [.02, .01, .50], 9, .006); sc.tube(tr, np.linspace(.021, .015, 9), bk, 8)
    A, tips = [], []
    for j in range(11):
        a = j * 2.4 + r.normal(0, .3); e = r.uniform(.05, 1.35); L = r.uniform(.30, .46); q = tr[-1 - (j % 3)] + np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]) * L; p = wander(r, tr[-1 - (j % 3)], q, 7, .010, -.02); w = sc.pieces(1, 'bark', '#b6b586', '#7f8762', '#424c4c', .8); sc.tube(p, np.linspace(.010, .005, 7), w, 6)
        for k in range(5):
            s = p[3 + k % 4]; dd = unit(q - tr[-1]) + r.normal(0, .55, 3); dd[2] += .25; tips.append((s, s + unit(dd) * r.uniform(.12, .23)))
    S, E = np.array([a for a, _ in tips]), np.array([b for _, b in tips]); m = len(S); w = sc.pieces(m, 'leaf', '#a9bf6b', '#6c9145', '#33553f', .55, par=(0, 0, 0, 0)); sc.tubes(S, E, .0032, w + np.arange(m), 5)
    nn_ = 11; n = nn_ * m; j = np.repeat(np.arange(m), nn_); t = np.tile(np.linspace(.12, 1, nn_), m); P = S[j] + (E - S)[j] * t[:, None]; ax = unit(E - S)[j]; a = np.arange(n) * 2.4 + r.normal(0, .3, n); u = unit(np.cross(ax, [.2, .3, .9])); v = np.cross(ax, u); D = unit(ax * (.35 + .5 * t[:, None]) + u * np.cos(a)[:, None] + v * np.sin(a)[:, None] + [0, 0, -.18 - .25 * dry])
    ms = unit((P - c) + [0, 0, .06]); up = unit(ms + r.normal(0, .5, (n, 3)) + [0, 0, .6]); i = sc.pieces(n, 'leaf', '#bcd16a', '#558f3e', '#1f4f40', .72, par=(9, .8, .4, .75), rng=r, var=.09)
    if fruit:
        f = c + np.array([fruit_dir[0] * .42, fruit_dir[1] * .42, fruit_dir[2] if len(fruit_dir) > 2 else -.20]); keep = np.linalg.norm(P + D * .05 - f, axis=1) > .135; toeye = sc.eye - f; toeye = unit(toeye); rel = P + D * .05 - f; al = rel @ toeye; keep &= ~((np.linalg.norm(rel - al[:, None] * toeye, axis=1) < .115) & (al > -.02))
        P, D, up, ms, i = P[keep], D[keep], up[keep], ms[keep], (i + np.arange(n))[keep]
        tw = sc.pieces(1, 'leaf', '#a9bf6b', '#6c9145', '#33553f', .7, par=(0, 0, 0, 0)); sc.tube(np.array([c + (f - c) * .45 + [0, 0, .12], c + (f - c) * .75 + [0, 0, .13], f + [0, 0, .085], f + [0, 0, .055]]), .004, tw, 6)
        ph = np.linspace(0, 1, 18); rad = .043 * np.sin(PI * ph ** .92) ** .62 * (1 - .25 * np.exp(-((ph - .04) / .07) ** 2)); rad[0] = rad[-1] = .0005; rad += .006 * np.exp(-((ph - .95) / .035) ** 2); y = sc.pieces(1, 'lemon', '#fff06a', '#fbc814', '#c98a1c', 1.2); sc.lathe(np.stack([rad, -ph * .118 + .058], -1), f, y, 30)
        al = sc.pieces(3, 'leaf', '#bcd16a', '#558f3e', '#1f4f40', .8, par=(9, .8, .4, .75)); a = np.array([.4, 2.4, 4.6]); sc.blades(np.repeat((f + [0, 0, .075])[None], 3, 0), np.stack([np.cos(a), np.sin(a), 0 * a + .55], -1), [0, 0, 1], .075, .034, ov, al + np.arange(3), bend=.7, fold=.25, ns=7)
    sc.blades(P, D, up, r.uniform(.070, .105, len(P)) * (1 - .04 * dry), .042, ov, i, bend=r.uniform(.1, .8, len(P)) + .25 * dry, fold=r.uniform(.1, .45, len(P)) + .1 * dry, ns=6, mass=ms, massw=.45)
# ---- 6 swiss cheese plant
def monstera(sc, at, r, dry=1., away=(-.8, .6), face=(1., -.1, .35), new=True, leaves=None):
    base = pot(sc, at, .22, .34, 'white', r, dry, lime=.2); pole = sc.pieces(1, 'bark', '#a98a62', '#7b5f49', '#40333b', .9); sc.tube([base, base + [0, 0, .8], base + [-.01, .01, 1.45]], .028, pole, 9); f = unit(np.array(face)); s = unit(np.cross([0, 0, 1], f))
    spec = leaves or [(-.36, .42, .40, -.5), (.38, .55, .42, .5), (-.42, .86, .46, -.35), (.36, 1.02, .47, .45), (-.10, .70, .42, .1), (-.36, 1.28, .48, -.3), (.34, 1.45, .46, .3), (-.04, 1.18, .50, .05)]; st = sc.pieces(len(spec) + 1, 'leaf', '#a7c878', '#57935a', '#1f4f45', .8, par=(0, 0, 0, 0)); i = sc.pieces(len(spec), 'monstera', '#b2e07f', '#55ad62', '#2b8260', 1.05, rng=r, var=.06)
    for k, (sx, z, L, tw) in enumerate(spec):
        q = base + s * sx * .62 + f * (.06 + .08 * r.random()) + np.array([0, 0, z]); o = base + np.array([0, 0, max(.05, z * .72 - .10)]); mid = (o + q) / 2 + np.array([0, 0, .10]) + s * sx * .1; t = np.linspace(0, 1, 9)[:, None]; sc.tube(o * (1 - t) ** 2 + 2 * mid * t * (1 - t) + q * t ** 2, np.linspace(.010, .006, 9), st + k, 6)
        d = unit(s * (sx * .8 + .25 * tw) + f * .26 + np.array([0, 0, -.70])); up = unit(f * .8 + np.array([0, 0, .62]) + s * sx * .25); sc.blades(q - d * L * .13, d, up, L, L * .98, lambda t: np.ones_like(t), i + k, bend=.45, fold=.12, ns=9, nx=5, tex=sc.cut.n[f'monstera{k % 3}'], bow=1.4)
    if new:  # the new leaf, still rolled: a pale green spear, on the side away from the window
        aw = unit(np.array([away[0], away[1], 0.])); o = base + [0, 0, 1.10]; q = o + aw * .09 + [0, 0, .12]; t = np.linspace(0, 1, 8)[:, None]; sc.tube(o * (1 - t) ** 2 + 2 * (o + aw * .16) * t * (1 - t) + q * t ** 2, np.linspace(.010, .007, 8), st + len(spec), 6)
        n = sc.pieces(1, 'leaf', '#f0f7a0', '#c4e05c', '#7da94a', 1.1, par=(0, 0, 0, 0)); z = np.linspace(0, 1, 12); sc.tube(q + np.stack([aw[0] * .05 * z, aw[1] * .05 * z, .40 * z], -1) + .010 * np.stack([np.sin(z * 9), np.cos(z * 9), 0 * z], -1), .024 * np.sin(PI * np.clip(z * .93 + .05, 0, 1)) ** .7 + .001, n, 9)
# ---- 8 lavender, in its winter grey
def lavender(sc, at, r, dry=.3, R=.13):
    base = pot(sc, at, R, .20, 'ochre', r, dry, saucer=False); n = 95; a = r.random(n) * 2 * PI; e = np.arccos(r.uniform(.12, 1, n)); d = np.stack([np.cos(a) * np.sin(e), np.sin(a) * np.sin(e), np.cos(e) + .12], -1); d = unit(d); L = r.uniform(.17, .27, n) * (1 - .15 * np.sin(e)); b0 = base + d * [.05, .05, 0]; w = sc.pieces(n, 'bark', '#b9a58c', '#8d7a6c', '#51485a', .35); E = b0 + d * L[:, None]; sc.tubes(b0, E, .0026, w + np.arange(n), 4)
    m = 26; j = np.repeat(np.arange(n), m); N = n * m; t = r.random(N) ** .55; P = b0[j] + (E - b0)[j] * (t * 1.0)[:, None]; D = unit(d[j] * .95 + rdir(r, N) * .62); ms = unit(P - base + [0, 0, .02]); i = sc.pieces(N, 'leaf', '#edf1dc', '#b3c4b1', '#5f7587', .42, lc='#3f4a5c', par=(0, 0, 0, 0), rng=r, var=.05); sc.blades(P, D, ms + r.normal(0, .3, (N, 3)), r.uniform(.026, .044, N), .0062, lambda t: np.sin(PI * (t * .9 + .08)) ** .5, i + np.arange(N), bend=r.uniform(-.2, .5, N), ns=3, mass=ms, massw=.72)
# ---- 9 geranium, red
def geranium(sc, at, r, dry=.35, R=.12):
    base = pot(sc, at, R, .19, 'blue', r, dry, saucer=False); n = 60; a = np.arange(n) * 2.4; e = np.arccos(np.linspace(1, .02, n) ** .9); d = np.stack([np.cos(a) * np.sin(e), np.sin(a) * np.sin(e), np.cos(e) * .85 + .1], -1); P = base + d * r.uniform(.12, .165, n)[:, None] * [1.15, 1.15, .95] + [0, 0, .01]
    st = sc.pieces(n, 'leaf', '#b5cf7c', '#74a052', '#355f46', .4, par=(0, 0, 0, 0)); sc.tubes(np.repeat((base)[None], n, 0) + d * [.03, .03, 0], P, .0028, st + np.arange(n), 4); s = r.uniform(.066, .092, n); up = unit(d + r.normal(0, .25, (n, 3)) + [0, 0, .5]); t0 = unit(np.cross(up, rdir(r, n))); i = sc.pieces(n, 'geranium', '#aed264', '#5c9c45', '#275c41', .8, rng=r, var=.07); tx = np.array([sc.cut.n[f'geranium{k}'] for k in range(4)])[np.arange(n) % 4]
    sc.blades(P - t0 * s[:, None] / 2, t0, up, s, s, lambda t: np.ones_like(t), i + np.arange(n), bend=.35, fold=.2, ns=4, nx=5, tex=tx, mass=unit(d), massw=.4)
    for k, (ax, ay, z) in enumerate([(-.10, .07, .245), (.03, .12, .285), (.12, .03, .235), (.0, -.03, .32), (-.14, -.02, .19), (.10, .13, .17)]):
        c = base + [ax, ay, z]; q = sc.pieces(1, 'leaf', '#b5cf7c', '#74a052', '#355f46', .6, par=(0, 0, 0, 0)); sc.tube([base + [ax * .3, ay * .3, .02], base + [ax * .7, ay * .7, z * .6], c - [0, 0, .02]], .0032, q, 5); m = 30; v = rdir(r, m); v[:, 2] = np.abs(v[:, 2]) * 1.1 - .25; v = unit(v); F = c + v * .036; g = sc.pieces(m, 'petal', '#ff7a55', '#ea2a1f', '#9b1531', .55, lc='#6d0f22', rng=r, var=.05); t0 = unit(np.cross(v, rdir(r, m))); sz = r.uniform(.030, .040, m); sc.blades(F - t0 * sz[:, None] / 2, t0, v, sz, sz, lambda t: np.ones_like(t), g + np.arange(m), bend=.3, ns=3, tex=np.array([sc.cut.n[f'floret{x}'] for x in range(3)])[np.arange(m) % 3], mass=v, massw=.5)
# ---- 3 bougainvillea over the whole wall
def bougainvillea(sc, at, r, top, clear, y0, y1, ztop, dry=1., boughs=820, big=1.):
    """at: its pot. The crown covers the wall x=0 from y0 to y1; clear(y,z) True where the wall stays free (door, pipe)"""
    base = pot(sc, at, .33, .36, 'pink', r, dry, lime=.8, shrink=.02); label(sc, base, (.10, .20), r, .14); tk = lambda: sc.pieces(1, 'bark', '#c8ab88', '#93745f', '#4b3b48', 1.1); knee = base + [-.12, .05, .62]; trunks = []
    for k in range(4): p = wander(r, base + [.03 * np.cos(k * 1.6), .035 * np.sin(k * 1.6), -.02], knee + [r.normal(0, .02), .07 * (k - 1.5), .06 * k], 12, .010); sc.tube(p, np.linspace(.030 - .003 * k, .019, 12), tk(), 9); trunks.append(p[-1])
    yy = np.linspace(y0 + .15, y1 - .1, 11); lim = []
    for k, y in enumerate(yy):
        z = top(y) - r.uniform(.35, .8); s = trunks[int(np.clip((y - y0) / (y1 - y0) * 4, 0, 3))]; e = np.array([.07 + .05 * r.random(), y, z]); t = np.linspace(0, 1, 24)[:, None]; far_ = np.clip((y - s[1]) / 2.2, -1, 1); c1 = s + [-.10, far_ * .35, .55 + .18 * r.random()]; c2 = np.array([.07, s[1] + (y - s[1]) * .55, min(z - .05, 2.42 + .22 * r.random())]); p = s * (1 - t) ** 3 + 3 * c1 * t * (1 - t) ** 2 + 3 * c2 * t ** 2 * (1 - t) + e * t ** 3 + wander(r, np.zeros(3), np.zeros(3), 24, .017); p[:, 0] = np.maximum(p[:, 0], .025); sc.tube(p, np.linspace(.0185, .007, 24) * (1 + .12 * np.sin(np.linspace(0, 30, 24) + k)), tk(), 7); lim.append(p)
    # the boughs, thicker above, hanging a little
    Bc = []
    while len(Bc) < boughs:
        y, z = r.uniform(y0, y1), r.uniform(1.0, ztop + .62)
        if z > top(y) or clear(y, z): continue
        h = (z - 1.0) / (ztop - 1.0); th = .10 + .30 * np.clip(h, 0, 1) * r.random() ** .6; Bc.append((th * (1 if z < ztop else .8) - (.10 if z > ztop else 0), y, z))
    Bc = np.array(Bc); m = len(Bc); k = np.linspace(0, 1, m); lump = np.sin(Bc[:, 1] * 5.1 + 1.3 * np.sin(Bc[:, 2] * 3.7)) * np.sin(Bc[:, 2] * 5.9 + Bc[:, 1] * 2.3); green = np.clip(.30 - .33 * lump + r.normal(0, .12, m), .04, .85)
    sh = []
    for q in range(26):
        y = r.uniform(y0, y1 - .1); z = top(y) - r.uniform(-.02, .25); up_ = r.random() < .62; d = np.array([r.uniform(.25, .9), r.normal(0, .55), 1.0 if up_ else .15]); d = unit(d); L_ = r.uniform(.35, .75); t = np.linspace(0, 1, 12)[:, None]; pth = np.array([.15, y, z if up_ else z - r.uniform(.3, 1.0)]) + d * L_ * t + np.array([0, 0, -1.]) * L_ * (.55 if up_ else .9) * t ** 2.2; sc.tube(pth, np.linspace(.006, .002, 12), sc.pieces(1, 'bark', '#b9a07c', '#86695a', '#4b3b48', .6), 5); sh += [p_ for p_ in pth[4:]]
    Bc = np.r_[Bc, np.array(sh)]; m = len(Bc); lump = np.r_[lump, np.zeros(len(sh))]; green = np.r_[green, r.uniform(.25, .6, len(sh))]; thin_ = np.r_[np.ones(m - len(sh)), np.full(len(sh), .38)]
    lp = np.array([q_[i_] for q_ in lim for i_ in range(6, 20, 2) if r.random() < .55]) + [.03, 0, 0]; lp = lp[~np.array([clear(a_, b_) and abs(a_ - 1.78) < .0 for _, a_, b_ in lp])]; Bc = np.r_[Bc, lp]; m = len(Bc); lump = np.r_[lump, np.zeros(len(lp))]; green = np.r_[green, np.full(len(lp), .9)]; thin_ = np.r_[thin_, np.full(len(lp), .22)]
    s = Bc + [-.05, 0, -.10] * thin_[:, None]; sc.tubes(np.maximum(s, [.02, -9, 0]), Bc, .0035, sc.pieces(m, 'bark', '#b99a7c', '#86695a', '#4b3b48', .4) + np.arange(m), 4)
    cu = []; tr_ = 0
    while len(cu) < 46 and tr_ < 6000:
        tr_ += 1; q = Bc[r.integers(m)] * [0, 1, 1] + [.10, 0, 0]
        if all(np.hypot(*(q - c)[1:]) > .34 for c in cu): cu.append(q)
    cu = np.array(cu); jc = np.argmin(np.hypot(Bc[:, None, 1] - cu[None, :, 1], (Bc[:, None, 2] - cu[None, :, 2]) * .9), 1); rel = (Bc - cu[jc]) / .30; big_n = unit(rel * [.4, 1.1, 1.25] + [.60, 0, .12]); low = np.clip(-rel[:, 2] * .9 - .15, 0, 1); hue_c = r.random(len(cu))[jc]
    nl = ((26 * green + 4) * thin_).astype(int); j = np.repeat(np.arange(m), nl); N = len(j); v = rdir(r, N); P = Bc[j] + v * (r.uniform(.03, .11, N) * (.5 + .5 * thin_[j]))[:, None]; P[:, 0] = np.maximum(P[:, 0], .015); ms = unit(v * .45 + big_n[j]); i = sc.pieces(N, 'leaf', '#c3d266', '#6e9a40', '#28533f', .42, lc='#23443a', par=(7, .7, .0, .6), rng=r, var=.10); sc.blades(P, unit(v + r.normal(0, .5, (N, 3)) + [.2, 0, -.35]), unit(ms + r.normal(0, .45, (N, 3))), r.uniform(.038, .060, N) * big, .036 * big, ov, i + np.arange(N), bend=.4, fold=.2, ns=4, mass=ms, massw=.6)
    nf = ((21 * (1 - green) + 1) * thin_).astype(int); j = np.repeat(np.arange(m), nf); N = len(j); v = rdir(r, N); P = Bc[j] + v * (r.uniform(.04, .135, N) * (.5 + .5 * thin_[j]))[:, None]; P[:, 0] = np.maximum(P[:, 0], .02); ms = unit(v * .45 + big_n[j]); ax = unit(ms * .8 + rdir(r, N) * .75 + [.25, 0, -.1]); u = unit(np.cross(ax, rdir(r, N))); w = np.cross(ax, u); hue = r.random(N)
    for q in range(3):  # three papery bracts round each tiny flower
        a = q * 2.0944; o = u * np.cos(a) + w * np.sin(a); Ls = r.uniform(.034, .046, N) * big; i = sc.pieces(N, 'bract', '#ff9ad6', '#ea3da6', '#94288a', .40, lc='#6a1560', rng=r, var=.06); a_ = sc.pr[-1]['a']; a_[:, 1:10] *= (1 - .17 * low[j])[:, None]; a_[:, 1:4] += (.05 * (hue_c[j] - .5))[:, None] * np.array([1., -1.4, .2]); a_[:, 4:7] += (.16 * (hue_c[j] - .5))[:, None] * np.array([.7, -.5, -.9]); a_[:, 1:10] = np.clip(a_[:, 1:10], .02, 1); sc.blades(P, unit(o * .85 + ax * .62), unit(ax - o * .5), Ls, Ls * .78, bra, i + np.arange(N), bend=.35, fold=.25, ns=4, mass=ms, massw=.62)
    sel = r.random(N) < .55; q = P[sel] + ax[sel] * .012; n = len(q); i = sc.pieces(n, 'plain', '#fffbe0', '#f6eec0', '#a98fa8', .18, lc='#6a1560'); sc.blades(q, ax[sel], u[sel], .014, .011, lambda t: np.array([.3, 1, 1])[:len(t)] if len(t) == 3 else np.ones_like(t), i + np.arange(n), ns=3)
    return base
def fallen(sc, spots, r):  # papery bracts the wind has carried over the floor
    n = len(spots); i = sc.pieces(n, 'bract', '#ff9ad2', '#e0439f', '#8a2a78', .55, lc='#5a1550', rng=r, var=.08); a = r.random(n) * 2 * PI; sc.blades(np.c_[spots, np.full(n, .006)], np.stack([np.cos(a), np.sin(a), .12 + 0 * a], -1), [0, 0, 1], .045, .035, bra, i + np.arange(n), bend=-.25, fold=.35, ns=5)
# ---- 10 passion flower on the drainpipe
def passion(sc, at, pipe, zt, r, dry=.4, pr=.045, side=1):
    base = pot(sc, at, .15, .24, 'clay', r, dry, lime=.3); label(sc, base, (.06, .07), r, .10); px, py = pipe; w = lambda k=.9: sc.pieces(1, 'leaf', '#a9c56c', '#64904e', '#2f5545', k, par=(0, 0, 0, 0)); N = 90; vines = []
    for q in range(3):
        t = np.linspace(0, 1, N); z = .10 + (zt - .10) * t; a = q * 2.1 + t * (15 + 3 * q); R = pr + .012 + .05 * np.abs(np.sin(t * 9 + q)); p = np.stack([px + R * np.cos(a), py + R * np.sin(a), z], -1); p = p[(z > base[2] + .15)]; s = np.linspace(0, 1, 12)[:, None]; p = np.concatenate([base + (p[0] - base) * s[:-1] + [0, 0, .04] * np.sin(s[:-1] * PI), p]); p[:, 0] = np.maximum(p[:, 0], .012); vines.append(p); sc.tube(p, .0045, w(.7), 5)
    # tendrils: tight coils round the pipe
    for k in range(17):
        z = .55 + k * (zt - .8) / 17 + r.uniform(-.04, .04); t = np.linspace(0, 1, 40); a = r.random() * 6 + t * 2 * PI * 2.6; R = pr + .005; c = w(.62); sc.tube(np.stack([px + R * np.cos(a), py + R * np.sin(a), z + .05 * t], -1), .0046, c, 5)
    for k in range(12):   # and some that still feel for a hold
        o = vines[k % 3][18 + int(k * 5.4)]; sg = r.choice([-1, 1]); t = np.linspace(0, 1, 46); a = t * t * 2 * PI * 2.8; R = .028 * (1 - t * .75); e = np.array([.05, sg * r.uniform(.12, .20), r.uniform(.02, .08)]); p = o + e * np.minimum(t * 1.35, 1)[:, None] + np.stack([0 * a, sg * R * np.sin(a) * (t > .2), R * (1 - np.cos(a)) * (t > .2)], -1); p[:, 0] = np.maximum(p[:, 0], .01); sc.tube(p, np.linspace(.0044, .0026, 46), w(.6), 4)
    n = 235; q = r.integers(0, 3, n); s = r.random(n) ** .85; P0 = np.array([vines[a][int(12 + b * (len(vines[a]) - 14))] for a, b in zip(q, s)]); an = r.random(n) * 2 * PI; out = np.stack([.35 + .6 * np.abs(np.cos(an)), np.sin(an) * 1.0, r.normal(0, .35, n)], -1); L = r.uniform(.03, .13, n) * (1.15 - .5 * s); P = P0 + unit(out) * L[:, None]; P[:, 0] = np.maximum(P[:, 0], .02); st = sc.pieces(n, 'leaf', '#a9c56c', '#64904e', '#2f5545', .35, par=(0, 0, 0, 0)); sc.tubes(P0, P, .0022, st + np.arange(n), 4)
    d = unit(out * [.5, .8, .3] + [0, 0, -.75] + r.normal(0, .25, (n, 3))); up = unit(np.stack([.9 + 0 * an, .45 * np.sin(an), .55 + 0 * an], -1) + r.normal(0, .28, (n, 3))); sz = r.uniform(.095, .14, n); i = sc.pieces(n, 'passion', '#a6cf62', '#4a9050', '#1c5046', .72, par=(.62, 0, 0, 0), rng=r, var=.08); sc.blades(P, d, up, sz, sz, lambda t: np.ones_like(t), i + np.arange(n), bend=.5, fold=.12, ns=6, nx=3, tex=np.array([sc.cut.n[f'passion{k}'] for k in range(3)])[np.arange(n) % 3], mass=up, massw=.3)
# ---- 11 the caper that came by itself
def caper(sc, at, r, leaves=85, size=1.):
    """at: the crack, on the inner face of the parapet (y=0), growing towards +y"""
    o = np.array(at, float); k = sc.pieces(1, 'dark', '#241a26', '#241a26', '#1b131d', .7); t = np.linspace(-.5, .5, 21); w = .016 * np.cos(t * PI) + .003 * r.random(21); mid = np.stack([o[0] + t * .30, 0 * t + .004, o[2] - .06 * t + .012 * np.sin(t * 23)], -1)
    V = np.stack([mid - [0, 0, 1] * w[:, None], mid + [0, 0, 1] * w[:, None]], 1); sc.grids(V[None], np.zeros((1, 21, 2, 2)), np.broadcast_to([0, 1., 0], V.shape)[None], np.array([k]))
    for s in (-1, 1):  # the plaster has split a little further
        p = mid[0 if s < 0 else -1] + np.cumsum(np.c_[s * r.uniform(.01, .03, 9), np.zeros(9), r.normal(-.006 * s, .012, 9)], 0); sc.tube(np.r_[[mid[0 if s < 0 else -1]], p], np.linspace(.0035, .0008, 10), sc.pieces(1, 'dark', '#3a2c38', '#3a2c38', '#2a2030', 0), 4)
    P, D = [], []; bk = lambda l=.8: sc.pieces(1, 'bark', '#c9a98a', '#8a6a5c', '#5a4350', l); sc.tube([o + [0, -.02, 0], o + [.01, .05, .01], o + [0, .09, -.01]], [.024, .021, .017], bk(1.1), 8)
    def twig(p0, d, L, w, lev):
        # each shoot sets out, then bows under its own weight; at every node it turns a little, and throws a side shoot
        n = max(5, int(L / .032)); p = [np.array(p0, float)]; d = unit(d); st = L / n
        for q in range(n):
            d = unit(d + np.array([0, 0, -1.]) * st * (3.2 + 2.2 * r.random()) / (.6 if lev else .9) * .55 + np.array([.055, .05, .055]) * r.normal(size=3) * (1 if q % 2 else -1) ); a = p[-1] + d * st; a[1] = max(a[1], .012 + .02 * r.random()); p.append(a)
        p = np.array(p); sc.tube(p, w * (1 - .80 * np.linspace(0, 1, len(p)) ** 1.3), bk(.8 if lev == 0 else .6 if lev == 1 else .45), 6 if lev == 0 else 4)
        for q in range(2 if lev == 0 else 1, len(p) - 1):
            if lev < 2 and r.random() < (.62 if lev == 0 else .34): twig(p[q], (p[q + 1] - p[q]) / st + np.array([r.choice([-1, 1]) * r.uniform(.4, 1.0), r.uniform(-.1, .5), r.uniform(-.1, .9)]), L * r.uniform(.22, .48), w * .55, lev + 1)
            elif r.random() < .5: P.append(p[q]); D.append((p[q + 1] - p[q]) / st + r.normal(0, .7, 3))
        P.append(p[-1]); D.append(d)
    for a, L in zip(np.linspace(-1.45, 1.45, 15), (.40, .50, .44, .52, .40, .54, .44, .58, .46, .56, .42, .54, .46, .50, .40)): twig(o + [0, .075, 0], [np.sin(a) * 1.0, .30 + .30 * r.random(), .10 + .50 * np.cos(a) * r.uniform(.5, 1.1)], L * size, .0062, 0)
    P, D = np.array(P), np.array(D); s = r.permutation(len(P))[:leaves]; n = len(s); i = sc.pieces(n, 'leaf', '#c6d39a', '#8dad86', '#557f74', .75, par=(5, .5, 0, .7), rng=r, var=.09); sz = r.uniform(.017, .034, n); sc.blades(P[s], unit(D[s] + r.normal(0, .03, (n, 3))), unit(np.array([.1, 1, .7]) + r.normal(0, .5, (n, 3))), sz, sz, lambda t: np.ones_like(t), i + np.arange(n), bend=.3, ns=4, tex=np.array([sc.cut.n[f'round{k}'] for k in range(4)])[np.arange(n) % 4])
