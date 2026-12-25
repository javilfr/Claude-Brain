import re
p='make/land.py';s=open(p).read()
s=s.replace("z = z + tuft * am * (.35 + .65 * near) * np.clip(far, 1, 3) ** .4","z = z + tuft * am * (.35 + .65 * near) * np.clip(far, 1, 3) ** .4 * (.12 + .88 * smooth(85, 28, r))")
open(p,'w').write(s)
p='make/scene.py';s=open(p).read()
# town: small houses, as they are in the old streets
s=s.replace("parts = int(round(L / 17))","parts = int(round(L / 12))").replace("if L > 30 and L > 1.6 * B","if L > 19 and L > 1.4 * B")
s=s.replace("if B > 13:","if B > 9.5:").replace("q = 13 / B","q = 9.5 / B").replace("; B = 13\n","; B = 9.5\n")
s=s.replace("rng.choice([1, 2, 2])","rng.choice([1, 1, 2, 2])").replace("h = 1.2 + 2.7 * lv + rng.uniform(0, .8); rh = min(B, 13) / 2 * rng.uniform(.95, 1.2)","h = .9 + 2.3 * min(lv, 2) + rng.uniform(0, .8); rh = B / 2 * rng.uniform(.95, 1.25)")
s=s.replace("> 270 or c.y < 250","> 290 or c.y < 345")
s=s.replace("P = lambda u, v, z: [ox + u * U[0] + v * V[0], oy + u * U[1] + v * V[1], 2.6 + z]","G = 1.22          # drawn a fifth larger than it is, as one sees what one is fond of\n    P = lambda u, v, z: [ox + G * (u * U[0] + v * V[0]), oy + G * (u * U[1] + v * V[1]), 2.6 + G * z]")
s=s.replace("GAUGE_AT = (3.0, 17.2)","GAUGE_AT = (2.75, 19.0)")
s=s.replace("math.radians(12.), math.radians(102)","math.radians(13.5), math.radians(102)")
# wooden top out of one drawing
a=s.index("    B = Batch()\n    depth = .74");b=s.index("    # the application for Luebeck")
s=s[:a]+"""    depth = .74
    w = L['table'][1] - L['table'][0]; um = sum(L['table']) / 2
    v, f = box((w, depth, .028)); v = v @ rot(YAW).T + T(um, depth / 2, -.0145)
    B = Batch(); B.add((v, f), '#b98f62'); B.done('table', 'table')
    q = np.array([T(um - w / 2, 0), T(um + w / 2, 0), T(um + w / 2, depth), T(um - w / 2, depth)])
    mesh('top', q, [[0, 1, 2, 3]], node_mat('top', image=os.path.join(ART, 'wood.png'), rough=.75), 'table', uv=[[.5 + (um - w / 2) / 3., 0], [.5 + (um + w / 2) / 3., 0], [.5 + (um + w / 2) / 3., 1], [.5 + (um - w / 2) / 3., 1]])
"""+s[b:]
# jar with pencils and brushes in place of the mug
a=s.index("    B.add(lathe([(.001, .001), (.038, .001)");b=s.index("    B.done('mug'")
s=s[:a]+"""    B.add(lathe([(.001, .001), (.034, .001), (.037, .004), (.037, .082), (.034, .086), (.035, .092), (.033, .092), (.032, .080), (.030, .02), (.001, .02)], c), '#cfd9d2')
    r_ = np.random.default_rng(6)
    for i, (cc, tip) in enumerate((('#d8a41e', 1), ('#b8402c', 1), ('#2f6f66', 1), ('#2a4a78', 1), ('#d8a41e', 1), ('#7a4a2a', 2), ('#1d1d22', 2), ('#c96a2c', 1))):
        a_ = i * .83 + .3; e = np.array([math.cos(a_), math.sin(a_), 0]); h_ = r_.uniform(.135, .178)
        p0 = c + e * -.016 + [0, 0, .02]; p1 = c + e * r_.uniform(.026, .040) + [0, 0, h_]; d_ = p1 - p0; d_ = d_ / np.linalg.norm(d_)
        B.add(tube([p0, p1], .0037, 6), cc)
        if tip == 1: B.add(tube([p1, p1 + d_ * .014], [.0036, .0012], 6), '#e9cba0'); B.add(tube([p1 + d_ * .013, p1 + d_ * .019], [.0014, .0004], 6), cc)
        else: B.add(tube([p1, p1 + d_ * .010], .0042, 6), '#c9ccca'); B.add(tube([p1 + d_ * .010, p1 + d_ * .020, p1 + d_ * .034], [.0042, .0058, .0006], 6), '#4a3426')
"""+s[b:]
s=s.replace("card=((-.085, .60), .06), thermos=(-.015, .635)","card=((-.060, .585), .05), thermos=(-.052, .665)")
open(p,'w').write(s)
p='make/nora.py';s=open(p).read()
a=s.index("    # her rucksack");s=s[:a].rstrip()+"\n"
s=s.replace("folds = .0085","folds = .013").replace("folds += .008 *","folds += .012 *").replace("u - .006 * np.sin(t * 24","u - .009 * np.sin(t * 24").replace("w - .006 * np.sin(t2 * 22","w - .009 * np.sin(t2 * 22")
s=s.replace("image=os.path.join(S.ART, 'sketch.png'), rough=.7)","image=os.path.join(S.ART, 'sketch.png'), rough=.7, emit=.42)")
open(p,'w').write(s)
p='make/pegs.py';s=open(p).read()
s=s.replace("    past = [j for j","    v0 = FIRST[which]\n    past = [j for j").replace("jobs = jobs[:4] + past + jobs[4:]            # what is over lies a little aside, behind the first four","jobs = jobs[:5] + past + jobs[5:]")
s=s.replace("""        k = int(np.argmin(cost))
        done.append((px[k], py[k], size[k]))""","""        if i < len(v0):        # the first ones, by hand: a row on the near bank with the water behind them; what is over lies aside in the grass
            q = np.array(v0[i], float); D = 12.
            for _ in range(30): D = .5 * D + .5 * f * (land.EYE - land.ground(np.array([(q[0] - hx) / f * D]), np.array([D]), False)[0][0]) / (q[1] - hy)
            kx, ky, kX, kY = q[0], q[1], (q[0] - hx) / f * D, D
        else:
            k = int(np.argmin(cost)); kx, ky, kX, kY = px[k], py[k], X[k], Y[k]
        done.append((kx, ky, f * 1.05 / kY))""")
s=s.replace("x=float(X[k]), y=float(Y[k]), px=float(px[k]), py=float(py[k])","x=float(kX), y=float(kY), px=float(kx), py=float(ky)").replace("max(0, Y[k] - 18)","max(0, kY - 18)")
s=s.replace("ys = NEAR[which] + (hy + 21 - NEAR[which]) * (np.arange(n) / (n - 1)) ** .62","ys = np.r_[np.zeros(10), NEAR[which] + (hy + 21 - NEAR[which]) * (np.arange(n - 10) / (n - 11)) ** .72]")
s=s.replace("NEAR = {'phone': 512, 'desk': 560}","NEAR = {'phone': 446, 'desk': 480}\nFIRST = {'phone': [(228, 498), (256, 505), (290, 509), (325, 512), (361, 514), (226, 536), (243, 551), (214, 556), (322, 446), (366, 466)], 'desk': []}")
open(p,'w').write(s)
p='make/art.py';s=open(p).read()
s=s.replace("if __name__ == '__main__':",'''# ------------------------------------------------------------------ the table: six planks of larch that have stood outside
def wood():
    import cv2
    r = np.random.default_rng(14); W, H, n = 3000, 740, 6; h = H / n
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = [(.83, .66, .46), (.79, .61, .41), (.86, .70, .50), (.77, .59, .40), (.84, .67, .47), (.80, .62, .43)]
    im = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        m = (y >= i * h) & (y < (i + 1) * h)
        yy = (y - i * h) / h; wob = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=160, sigmaY=14); wob /= wob.std()
        u = yy * r.uniform(5, 9) + .55 * wob + i * 3
        kn = [(r.uniform(0, W), r.uniform(.25, .75), r.uniform(.8, 1.5)) for _ in range(5)]        # knots push the grain aside
        dark = np.zeros_like(x)
        for (kx, ky, ks) in kn:
            q = np.hypot((x - kx) / 46, (yy - ky) / .15) / ks; u += 1.6 * np.exp(-q ** 2 / 2.2) * np.sign(yy - ky + 1e-6) * (1 - np.exp(-q)); dark = np.maximum(dark, np.clip(1.25 - q * 1.6, 0, 1))
        g = .5 + .5 * np.sin(u * 6.283); g = g ** 2.2
        f = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=.9); f /= f.std()
        c = np.array(base[i], np.float32)[None, None] * (1 - .20 * g[..., None] + .035 * f[..., None])
        c = c * (1 - .55 * dark[..., None] * np.array([.8, 1, 1.15], np.float32))
        e = np.minimum(yy, 1 - yy) * h
        c = c * (1 - .72 * np.clip(1 - e / 3.2, 0, 1))[..., None] * (1 + .10 * np.exp(-((e - 7) / 3) ** 2))[..., None]
        im = np.where(m[..., None], c, im)
        for kx in (620, 2350):
            q = np.hypot(x - kx - 8 * (i % 2), (yy - .5) * h - (r.uniform(-20, 20))); im = np.where((q < 6.5)[..., None], np.array([.33, .31, .32], np.float32), im); im = np.where(((q >= 6.5) & (q < 9))[..., None], im * .75, im)
    cv2.imwrite(os.path.join(OUT, 'wood.png'), (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))


if __name__ == '__main__':''').replace("sketch, letters, men)","sketch, letters, men, wood)")
s=s.replace("def sketch():\n    A = Art(1500, 1050, '#eee9d8')\n    g = '#3c4046'","def sketch():\n    A = Art(1500, 1050, '#f3eedd')\n    g = '#2b2f38'")
open(p,'w').write(s)
p='make/paint.py';s=open(p).read()
s=s.replace("        p.dist = dist\n","""        p.dist = dist
        # what the eye does with the light: papers warm and bright, the water as blue as the sky it carries, shadows never black
        def tune(names, gain, sat=1., lift=(0, 0, 0)):
            m = np.isin(I, [ID[n] for n in names]); c = T[m]; l = c.mean(-1, keepdims=True); c = (l + (c - l) * sat) * np.array(gain, np.float32)
            T[m] = np.clip(1 - np.maximum(1 - c, 0) if lift == (0, 0, 0) else c + (1 - np.clip(l, 0, 1)) ** 3 * np.array(lift, np.float32), 0, 1)
        tune(('folder', 'photo', 'letters', 'bridge', 'card'), (1.17, 1.09, .98), 1.12, (.02, .02, .05))
        tune(('sheet',), (1.12, 1.09, 1.02), 1.15)
        tune(('water',), (.96, 1.10, 1.20), 1.45, (.01, .04, .09))
        tune(('land',), (1.05, 1.03, 1.0), 1.10, (.05, .06, .13))
        tune(('table',), (1.05, 1.02, .98), 1.05, (.02, .02, .06))
        tune(('town', 'roof', 'church'), (1.10, 1.05, 1.0), 1.10, (.04, .04, .08))
""")
s=s.replace("""    f = lambda q_: q_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    c = p.S.can[Y0:Y1, X0:X1]; A = f(al)[..., None]; g = p.S.grain[Y0:Y1, X0:X1, None]
    c[:] = c * (1 - A) + f(T) * (1 + .08 * (g - .5)) * A
""","""    f = lambda q_: q_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    S = p.S; c = S.can[Y0:Y1, X0:X1]; A = f(al)[..., None]; before = c.copy()
    c[:] = f(T)
    full = np.zeros((p.h, p.w, 3), np.float32); full[Y0:Y1, X0:X1] = f(T); m = np.zeros((p.h, p.w), bool); m[Y0:Y1, X0:X1] = f(al) > .3
    own = S.own[Y0:Y1, X0:X1].copy(); S.own[m] = 998
    paint(S, full, m, idd=998, sizes=((4.5, 3), (2.2, 3.4), (1.3, 3.4)), n=9, thr=(0, .05, .05), jit=1.2, dry=.05, bend=.05, wild=.05, flowsig=3, streak=.10, soft=.2)
    S.own[Y0:Y1, X0:X1] = own
    c[:] = before * (1 - A) + c * A
""")
s=s.replace("hexc('#2f6b8f') - hexc(col)) * .55","hexc('#2f6b8f') - hexc(col)) * .28").replace("r.normal(0, .10, (len(xs), 1))) + r.normal(0, .010","r.normal(0, .07, (len(xs), 1))) + r.normal(0, .007")
s=s.replace("def do_small(p):",'''def stalks(p, n=70):
    """tall couch grass and dead sea aster close by, each stem for itself, with rime on the side away from the sun"""
    S, k, v, r = p.S, p.k, p.v, np.random.default_rng(41)
    got = 0
    for _ in range(4000):
        if got >= n: break
        d = r.uniform(5.5, 15); X = r.uniform((0 - v['hx']) / v['f'], (v['w'] - v['hx']) / v['f']) * d
        z, w = land.ground(np.array([X]), np.array([d]), False)
        if w['bank'][0] > .1: continue
        x, y = p.xy(X, d, z[0]); 
        if not (0 <= int(y) < p.h and 0 <= int(x) < p.w) or p.I[int(y), int(x)] != ID['land']: continue
        if fbm(np.array([X * .5]), np.array([d * .4]), 3, 77)[0] < -.05: continue
        u = v['f'] / d * k; h = r.uniform(.34, .62) * u; ln = r.normal(-.20, .10) * h; got += 1
        q = [(x + ln * t ** 1.8, y - h * t) for t in np.linspace(0, 1, 7)]
        lit = r.random() < .75; c = hexc('#e9cd8c') if lit else hexc('#a98a5c')
        lines(S, [q], c, max(1.2, .010 * u), taper=0)
        if r.random() < .68:           # the ear: spikelets left and right
            for t in np.linspace(.70, 1.0, 9):
                a = np.array([x + ln * t ** 1.8, y - h * t]); s_ = 1 if int(t * 100) % 2 else -1; e = a + np.array([s_ * .020 - .012, -.034]) * u
                S.lay(*a, *e, c * r.uniform(.9, 1.12), .014 * u, op=1, t0=.3, t1=.6, dry=0)
            S.lay(*(np.array(q[-3]) + [-.010 * u, 0]), *(np.array(q[-1]) + [-.010 * u, 0]), hexc('#fbf7ee'), .008 * u, op=.85, dry=.2)
        else:                          # aster: a branched head of small brown and white tufts
            for t in (.62, .72, .80, .88, .95, 1.0):
                a = np.array([x + ln * t ** 1.8, y - h * t])
                for s_ in (-1, 1):
                    e = a + np.array([s_ * r.uniform(.03, .08), -r.uniform(.04, .08)]) * u; S.lay(*a, *e, hexc('#8a6444'), max(1.1, .006 * u), op=1, dry=0, t0=0, t1=0)
                    S.lay(e[0] - .010 * u, e[1], e[0] + .010 * u, e[1] - .008 * u, hexc(r.choice(['#fbf4e6', '#c9a070', '#f1dfb8'])), .020 * u, op=1, dry=.1, t0=.3, t1=.3)


def do_small(p):''').replace("    do_small(p); do_nora(p)","    stalks(p, 46 if which == 'phone' else 130)\n    do_small(p); do_nora(p)")
open(p,'w').write(s)
