p='make/art.py';s=open(p).read()
# faces: fewer, surer marks
a=s.index("        for e in (-1, 1):       # sockets, eyes, brows");b=s.index("        for e in (-1, 1): A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 34 - 13)")
s=s[:a]+"""        for e in (-1, 1):       # sockets, eyes, brows: few marks, since they are small later
            A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 24 - 16) * s, top + 80 * s, 32 * s, 22 * s), A.P(sd, .45))
            A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 24 - 7.5) * s, top + 85 * s, 15 * s, 14 * s), A.P('#2b2320'))
            A.c.drawCircle(cx + (e * 24 + 3) * s, top + 89 * s, 2.6 * s, A.P('#f4efe6'))
            A.curve(q([(e * 11, 76), (e * 24, 70), (e * 38, 75)]), hair[2], .95, w=6.5 * s)
        A.curve(q([(6, 96), (11, 120), (6, 128), (-6, 127)]), sd, 1, w=6 * s)
        A.curve(q([(-22, 144), (-10, 152), (2, 154), (14, 151), (24, 143)]), '#8c3b34', 1, w=7 * s)
        A.curve(q([(-9, 163), (2, 165), (12, 162)]), sd, .8, w=4 * s)
"""+s[b:]
s=s.replace("A.curve(q([(-22, 150), (0, 158), (22, 149), (0, 147)]), '#a04a40', 1, close=True); A.curve(q([(-14, 150), (0, 152), (14, 149)]), '#f6efe6', 1, w=3.4 * s)","A.curve(q([(-20, 147), (0, 154), (22, 146)]), '#7c2f2a', 1, w=8 * s)")
# the tram as it runs in Bremen: the first car red, the rest white, dark roof
s=s.replace("    A.poly([(x0 + 2, y1), (x0 + 3, y1 - 76), (x1 - 3, y1 - 76), (x1 - 2, y1)], '#d0342a');","    A.rect(x0 + 110, y0 - 4, x1 - x0 - 220, 14, '#59626a'); A.rect(x0 + 120, y1 - 60, x1 - x0 - 150, 5, '#c9c5ba');")
i=s.index("; A.curve([(x1, y1), (x1, y1), (x1, y1 - 50)");j=s.index("\n",i);s=s[:i]+s[j:]
open(p,'w').write(s)

p='make/nora.py';s=open(p).read()
s=s.replace("ell(p, (-.010, 0, 1.035), (.085, .135, .062), ry(.75)), .022)","ell(p, (-.018, 0, 1.010), (.105, .150, .058), ry(.95)), .034)")
s=s.replace("'#fbf7ea')\n    for k in range(23)","'#fffdf2')\n    for k in range(23)")
open(p,'w').write(s)

p='make/pegs.py';s=open(p).read()
s=s.replace("            kx, ky, kX, kY = q[0], q[1], (q[0] - hx) / f * D, D\n","            kx, ky, kX, kY = q[0], q[1], (q[0] - hx) / f * D, D\n            if i > 4: k = int(np.argmin(np.hypot(px - q[0], py - q[1]))); kx, ky, kX, kY = px[k], py[k], X[k], Y[k]\n")
s=s.replace("(306, 437), (338, 449), (358, 432), (286, 428), (374, 458)]","(312, 424), (346, 432), (372, 420), (286, 418), (330, 414)]").replace("(806, 520), (858, 536), (884, 512), (770, 506), (926, 552)]","(806, 502), (858, 518), (900, 500), (770, 490), (950, 530)]")
s=s.replace("NEAR = {'phone': 416","NEAR = {'phone': 404")
open(p,'w').write(s)

p='make/scene.py';s=open(p).read()
s=s.replace("x, y = p['x'] + .33, p['y'] + .10","x, y = p['x'] - .36, p['y'] + .05").replace("L = .62 * h_far(p)","L = .46 * h_far(p)")
s=s.replace(".030, 12), '#e0301c'",".036, 12), '#e0301c'")
s=s.replace("sheet('bridge', (.245, .165)","sheet('bridge', (.215, .145)").replace("phone=dict(folder=((-.045, .235), .10)","phone=dict(folder=((-.030, .235), .10)").replace("bridge=((-.285, .205), .16), card","bridge=((-.258, .225), .13), card",1)
s=s.replace("ox, oy = L['folder'][0][0] + .045","ox, oy = L['folder'][0][0] + .030")
s=s.replace(".6 * smooth(.05, .5, fbm(x * .35, y * .35, 4, 81))",".6 * smooth(.05, .5, fbm(x * .35, y * .35, 4, 81)) * smooth(140, 60, r)")
open(p,'w').write(s)

p='make/paint.py';s=open(p).read()
s=s.replace("""        tune(('folder', 'photo', 'letters', 'bridge', 'card'), (1.17, 1.09, .98), 1.12, (.02, .02, .05))""","""        m = np.isin(I, [ID[n] for n in ('folder', 'photo', 'letters', 'bridge', 'card')]); c = T[m]; l = c.mean(-1, keepdims=True)
        cool = np.clip((c[:, 2:] - c[:, :1]) * 3, 0, 1) * np.clip((l - .25) * 3, 0, 1)      # paper in the shade: grey violet rather than sky blue
        c = c * (1 - .55 * cool) + (l * np.array([.97, .98, 1.06], np.float32)) * .55 * cool
        T[m] = np.clip(np.clip(c * np.array([1.12, 1.06, .985], np.float32), 0, 1) ** .84, 0, 1)
        # the mud of the banks: layers of silt, slumps, a wet shine near the water
        m = I == ID['land']; X_, Y_, Z_ = P[m].T; bk = np.zeros(len(X_), np.float32)
        ok = Y_ < 170
        _, w_ = land.ground(X_[ok], Y_[ok], False); bk[ok] = smooth(.25, .6, w_['bank']) * (1 - w_['dike'])
        la = fbm(X_ * .5 + 2, Z_ * 9 + .5 * fbm(X_ * .8, Y_ * .8, 2, 402), 4, 401); lb = fbm(X_ * 2.2, Y_ * 2.2, 3, 403)
        c = T[m]; e = c * (1 + (.55 * la + .30 * lb)[:, None]) + np.array([.055, .030, .020], np.float32) * (1 + la[:, None] * 1.6)
        wet = smooth(-.66, -.93, Z_) * smooth(-.1, .5, lb + .3 * la); e = e * (1 - .45 * wet[:, None]) + np.array([.46, .56, .70], np.float32) * .45 * wet[:, None]
        T[m] = np.clip(c * (1 - bk[:, None]) + e * bk[:, None], 0, 1); p.bank = np.zeros(I.shape, np.float32); p.bank[m] = bk""")
s=s.replace("tune(('town', 'roof', 'church'), (1.10, 1.05, 1.0), 1.10, (.04, .04, .08))","tune(('town', 'roof', 'church'), (1.05, 1.03, 1.0), .94, (.05, .05, .09))")
s=s.replace("def do_water(p):",'''def feet(p):
    """what has been driven into the ground stands in the grass: a shadow, then blades before it"""
    import pegs
    S, k, r, v = p.S, p.k, np.random.default_rng(52), p.v
    P = pegs.pegs(p.which); t = [q for q in P if q['today']][0]
    todo = [(q['x'], q['y'], .10 * max(1, q['h']), q['kind']) for q in P] + [(t['x'] - .36, t['y'] + .05, .06, 'rod')]
    Tb = cv2.GaussianBlur(p.T, (0, 0), 2 * k)
    for x, y, w, kind in todo:
        z = float(land.ground(np.array([x]), np.array([y]))[0][0]); cx, cy = p.xy(x, y, z); u = v['f'] / y * k
        n = 26 if kind != 'no' else 44; L = w * 2.2 if kind != 'no' else .55
        if not (0 <= int(cy) < p.h and 0 <= int(cx) < p.w): continue
        for j in range(int(n * min(1, 24 / y + .25))):
            bx = cx + r.normal(0, L) * u; by = cy + abs(r.normal(.05, .05)) * u; h = r.uniform(.12, .26) * u
            ix, iy = int(np.clip(bx, 0, p.w - 1)), int(np.clip(by, 0, p.h - 1))
            if p.I[iy, ix] != ID['land']: continue
            c = Tb[iy, ix] * r.uniform(.65, 1.25); c = c if r.random() < .6 else c * .4 + hexc(r.choice(['#e9cf8e', '#f4efe2', '#8a9450'])) * .6
            S.lay(bx, by, bx + r.normal(-.22, .3) * h, by - h, np.clip(c, 0, 1), max(1.1, .020 * u), bend=r.normal(0, .08), t0=0, t1=.8, op=.95, dry=.05)


def smooth_edges(p):
    """a brush leaves no steps: along every contour the colour is drawn once more in the direction of the contour"""
    S = p.S; I = p.I; e = np.zeros(I.shape, np.uint8)
    e[:, 1:] |= I[:, 1:] != I[:, :-1]; e[1:] |= I[1:] != I[:-1]
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3))).astype(np.float32), (0, 0), .8)[..., None]
    a, _, _ = hand.flow(S.can, 2.2)
    yy, xx = np.mgrid[0:p.h, 0:p.w].astype(np.float32); c = np.cos(a).astype(np.float32); s_ = np.sin(a).astype(np.float32)
    acc = 0; W = 0
    for t in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6):
        w = math.exp(-(t / 2.6) ** 2); acc = acc + w * cv2.remap(S.can, xx + c * t, yy + s_ * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); W += w
    S.can[:] = S.can * (1 - np.minimum(1, e * 1.3)) + acc / W * np.minimum(1, e * 1.3)


def do_water(p):''')
s=s.replace("    do_small(p); do_nora(p); do_table(p)\n","    do_small(p); feet(p); do_nora(p); do_table(p)\n    smooth_edges(p)\n")
s=s.replace("sizes=((9, 3), (4, 3), (2, 3), (1.3, 3)), n=40, thr=(0, .025, .025, .03), jit=.8, dry=.12, bend=.03, wild=.06, flowsig=4, streak=.06, soft=.45)","sizes=((9, 3), (4, 3), (2, 3), (1.2, 3), (1.1, 2.4)), n=44, thr=(0, .025, .022, .024, .03), jit=.6, dry=.12, bend=.03, wild=.05, flowsig=3, streak=.05, soft=.6)")
# no asters
a=s.index("        else:                          # aster");b=s.index("\n\ndef do_small(p):")
s=s[:a]+"\n"+s[b:]
open(p,'w').write(s)
