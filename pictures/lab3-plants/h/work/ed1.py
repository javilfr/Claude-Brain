import re
p='make/things.py'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
R("np.cos((t - fat) / (1 - fat) * math.pi / 2) ** .85","np.maximum(0, np.cos((t - fat) / (1 - fat) * math.pi / 2)) ** .85")
R("np.sin(t / fat * math.pi / 2) ** .8","np.abs(np.sin(t / fat * math.pi / 2)) ** .8")
R("SHADE = '#26243f', '#2b3145', '#fcf5e6', '#c3cbe2'","SHADE = '#26243f', '#2b3145', '#fcf5e6', '#d6d5e3'")
for c in ("'#b4bcd8'","'#bcc4dc'","'#c0c8df'","'#aab4d2'","'#c6cde2'","'#ccd2e4'"): R(c,'SHADE')
# bougainvillea anew
a=t.index("def bougainvillea"); b=t.index("def trunk")
t=t[:a]+'''def bougainvillea(s, top, low, x0, x1, seed=1, dens=1.0, hang=26):
    """over the wall between the lines top(x) and low(x): dark leaves, then clump upon clump of papery bracts by threes, each clump bright towards the sun"""
    r = np.random.default_rng(seed)
    X = np.linspace(x0, x1, 60)
    shape = np.concatenate([np.stack([X, [top(q) + 8 for q in X]], 1), np.stack([X, [low(q) - 9 for q in X]], 1)[::-1]])
    s.area(shape + (12, 15), '#c9c6dc', soft=4, strength=.8)
    s.area(shape, '#33402f', along=60, length=10, soft=1)
    GR = pal('#4c8a43', -.6, .4)
    MG = ['#5d1a4f', '#7c1f61', '#a0266f', '#c22d78', '#d8397e', '#e65c96', '#f083ae', '#f7aec8']
    def leaves(L, x, y, n, sp, k):
        for _ in range(n):
            o, h, m = blade(x + r.normal(0, sp), y + r.normal(0, sp * .8), r.uniform(7, 10.5), r.uniform(4, 5.8), r.uniform(0, 360), fat=.36, n=7)
            q = k + r.uniform(-.22, .22)
            L.append((o, None, pick(GR, q)))
            if q > .35: L.append((h, None, pick(GR, q - .28)))
    def flower(L, cx, cy, z, k):
        a0, sq = r.uniform(0, 360), r.uniform(.6, 1)
        for j in range(3):
            o, h, m = blade(0, 0, z, z * .92, a0 + 120 * j + r.uniform(-14, 14), fat=.45, n=8)
            kk = k + (.10 if j == 0 else -.08 * j)
            L.append((o * (1, sq) + (cx, cy), None, pick(MG, kk))); L.append((h * (1, sq) + (cx, cy), None, pick(MG, kk - .15)))
        if k > .55 and r.random() < .6: L.append((oval(cx, cy, .9, .9, 6), None, '#fff3cf'))
    L = []
    for _ in range(int(330 * dens)):                               # the dark inside
        x = r.uniform(x0, x1); leaves(L, x, r.uniform(top(x) + 4, low(x) - 3), 4, 4, .22)
    s.strokes(L); L = []
    for i in range(int(20 * dens)):                                # long shoots that leave the mass
        x = r.uniform(x0 + 4, x1 - 4); up = i % 3 == 0
        y = top(x) + 6 if up else low(x) - 8
        l = r.uniform(.5, 1) * (hang * .8 if up else hang); d = r.choice([-1, 1])
        q = curve([(x, y), (x + d * l * .35, y + (-.7 if up else .35) * l), (x + d * l * .95, y + (-.55 if up else 1.0) * l)], 7)
        L.append((q, 1.1, '#5f4a45', .5))
        for j in range(3, len(q)): leaves(L, q[j][0], q[j][1], 2, 1.6, .5)
        for j in (6, 9, len(q) - 1): 
            for _ in range(3): flower(L, q[min(j, len(q) - 1)][0] + r.normal(0, 3), q[min(j, len(q) - 1)][1] + r.normal(0, 3), 4.6, .6)
    s.strokes(L)
    C = []
    tries = 0
    while len(C) < int(74 * dens) and tries < 9000:                # clumps, well spread, hanging like heavy cloth
        tries += 1
        x = r.uniform(x0, x1); a, b = top(x), low(x); y = r.uniform(a + 2, b - 5); R = r.uniform(11, 19)
        if all(math.hypot(x - u, (y - v) * 1.25) > .72 * (R + q) for u, v, q in C): C.append((x, y, R))
    for x, y, R in sorted(C, key=lambda c: c[1] + r.uniform(-14, 14)):
        a, b = top(x), low(x); t = (y - a) / (b - a); L = []
        base = .66 - .34 * t - .08 * (x - x0) / (x1 - x0) + r.uniform(-.06, .06)
        leaves(L, x + 2, y + R * .45, 9, R * .5, .30)
        n = int(R * R * .17)
        for q in sorted(r.random(n)):
            an, z = r.uniform(0, 6.283), math.sqrt(1 - q) * R
            u, v = z * math.cos(an), z * math.sin(an) * .74
            flower(L, x + u, y + v, r.uniform(4.4, 6.2), np.clip(base - .36 * u / R - .42 * v / R + .10 * q + r.uniform(-.10, .10), 0, 1))
        leaves(L, x - R * .4, y - R * .5, 3, R * .4, .72)
        s.strokes(L)


'''+t[b:]
# caper anew
a=t.index("def caper"); b=t.index("# ------------------------------------------------------------- things")
t=t[:a]+'''def caper(s, x, y, w=1.0, seed=21):
    """photographs 41 and 42: an old foot out of the crack, few long arms that arch out and hang; in December the last round leaves, some gone yellow"""
    r = np.random.default_rng(seed)
    arms = [((-20, -9), (-44, 8), (-60, 44)), ((-14, -3), (-34, 26), (-40, 76)), ((-9, 5), (-20, 44), (-15, 104)), ((2, 6), (8, 50), (2, 124)), ((11, 2), (30, 28), (30, 92)), ((14, -6), (42, 6), (50, 58)), ((-12, -8), (-34, -5), (-61, 14)), ((12, -9), (34, -8), (53, 14))]
    G = ['#5d8a4e', '#6f9c58', '#86ad62', '#a3bd63', '#d3b64c', '#4c7848']
    W, S, L = [], [], []
    for i, arm in enumerate(arms):
        c = curve(np.float32([(0, 0), *arm]) * w + (x, y), 9) + 0
        c = c + np.cumsum(r.normal(0, .22, c.shape), 0) * .6
        W.append((c, 3.4 * w if i < 6 else 2.4 * w, '#7d5f4f', .8 * w))
        side = [(c, len(c), 1)]
        for j in range(8, len(c) - 3, 5):
            sd = 1 if (j // 5) % 2 else -1
            t = c[j + 1] - c[j - 1]; a = math.degrees(math.atan2(t[1], t[0])) + sd * r.uniform(28, 52)
            l = r.uniform(15, 30) * w * (1.15 - .5 * j / len(c))
            q = [c[j]]
            for _ in range(7): a += (90 - a) * .10 + r.normal(0, 6); q.append(q[-1] + np.float32([math.cos(math.radians(a)), math.sin(math.radians(a))]) * l / 7)
            q = np.float32(q); W.append((q, 1.35 * w, '#8c6d57', .5 * w)); side.append((q, len(q), 0))
        for q, n, main in side:
            for j in range(12 if main else 2, n, 4 if main else 2):
                if r.random() < .36: continue
                sd = r.choice([-1, 1]); z = r.uniform(3.0, 4.4) * w
                p = q[j] + (sd * z * .95, r.uniform(-1, 2))
                L.append((p, z, G[r.integers(len(G))], q[j]))
    s.strokes([(q + (9, 5), t, SHADE, e) for q, t, _, e in W] + [(oval(p[0] + 9, p[1] + 5, z, z * .85, 12), None, SHADE) for p, z, _, _ in L])
    s.strokes(W[::-1])
    s.strokes([(q - (.35 * t * .5, .3), t * .32, '#c9a486', .2) for q, t, _, e in W if t > 2])
    F = []
    for p, z, c, q in L:
        tl = r.uniform(-40, 40); o = turn(oval(0, 0, z, z * .86, 16), tl, p[0], p[1])
        F += [([q, p], .6, '#8a8a55', .5), (o, None, tone(c, -.32)), (turn(oval(0, 0, z * .86, z * .72, 16), tl, p[0] - .5, p[1] - .5), None, c), ([o[0], o[8]], .5, tone(c, .45), .3)]
    s.strokes(F)


'''+t[b:]
# town calmer, larger
a=t.index("def town"); b=t.index("def bars")
t=t[:a]+'''def town(s, x1, y0, y1, seed=31):
    """what lies beyond the railing, in no particular town: white cubes going down to the sea, the near ones larger"""
    r = np.random.default_rng(seed)
    y, row = y0, 0
    while y < y1:
        t = (y - y0) / (y1 - y0); z = 13 + 27 * t; hz = .42 * (1 - t) + .06
        f = lambda c: mix(c, '#cfe0e8', hz)
        x = -r.uniform(0, z)
        while x < x1 + 6:
            w, h = z * r.uniform(.8, 1.3), z * r.uniform(.7, 1.1); d = w * r.uniform(.35, .55); yy = y + r.uniform(-.28, .28) * z
            if r.random() < .15: x += z * .4; s.tree('cypress', x, yy + h, z * 1.5, haze=hz) if row else None
            s.area([(x, yy), (x + w, yy), (x + w, yy + h + 20), (x, yy + h + 20)], f(('#fff6e2', '#fdf0da', '#fbe3c0', '#fff6e2')[r.integers(4)]), rough=.05)
            s.area([(x + w, yy), (x + w + d, yy - d * .30), (x + w + d, yy + h + 18), (x + w, yy + h + 20)], f('#aeb9dc'), rough=.06)
            if r.random() < .6:                                    # a flat roof one can walk on, with its low wall
                s.area([(x, yy), (x + w, yy), (x + w + d, yy - d * .30), (x + d, yy - d * .30)], f('#fff6e2'), rough=.05)
                s.area([(x + 2.2, yy - .8), (x + w - .5, yy - .8), (x + w + d - 2.2, yy - d * .26), (x + d + .6, yy - d * .26)], f('#d88a62'), rough=.08)
            else:
                e = z * .30
                s.area([(x - 1, yy + .8), (x + w + .8, yy + .8), (x + w + d * .55, yy - e), (x + d * .5, yy - e)], f('#cd6c48'), along=100, rough=.1)
                s.strokes([([(x + q * w, yy), (x + q * w + d * .5, yy - e)], .6, f('#a94f3b'), .4) for q in np.linspace(.12, .88, max(3, int(w / 5)))])
                s.area([(x + w + .5, yy), (x + w + d * .55, yy - e), (x + w + d, yy - d * .30 + 1)], f('#b9c2de'))
            c = f(('#3f6d95', '#4d5573', '#5b8a72')[r.integers(3)]); ww = z * .15
            s.strokes([(box(x + q * w - ww / 2, yy + h * .30, ww, z * .27), None, c) for q in ((.35,), (.28, .7), (.6,))[r.integers(3)]])
            x += w + d * r.uniform(.8, 1.15)
        if row == 0:                                               # a bell tower against the sea
            q, v = x1 * .36, y0 + 12
            s.area([(q, v), (q, v - 30), (q + 9, v - 30), (q + 9, v)], '#fff3dc', rough=.05); s.area([(q + 9, v), (q + 9, v - 30), (q + 13, v - 31), (q + 13, v)], '#b4bfdd', rough=.05)
            s.area([(q - 1, v - 30), (q + 6, v - 40), (q + 14, v - 31), (q + 9, v - 29.4)], '#cd6c48'); s.area([(q + 3, v - 19), (q + 3, v - 24), (q + 4.5, v - 26), (q + 6, v - 24), (q + 6, v - 19)], '#3d4a6c')
        y += z * .66; row += 1


'''+t[b:]
R("L, W = L * h / 200, W * h / 200","L, W = L * h / 200 * 1.28, W * h / 200 * 1.28")
# passion leaves: five separate fingers
R("z = r.uniform(8.2, 11.5) * (1 - .25 * i / n)","z = r.uniform(10, 13.5) * (1 - .25 * i / n)")
R("((-78, .62), (78, .62), (-40, .86), (40, .86), (0, 1))","((-96, .60), (96, .60), (-47, .88), (47, .88), (0, 1))")
R("z * w, z * .29, droop","z * w, z * .25, droop")
open(p,'w').write(t)
p='make/phone.py'; t=open(p).read()
R("figure('hand_up', 154, 415, 168, flip=True,","figure('reach', 151, 414, 166, flip=True, things=False, ")
R("lemon_tree(s, 200, 419, 196)","lemon_tree(s, 204, 419, 194)")
R("can(s, 272, 420, 46)","can(s, 268, 421, 52)"); R("aloe(s, 317, 416, 92)","aloe(s, 323, 418, 108)")
R("strelitzia(s, 34, 505, 186)","strelitzia(s, 31, 507, 178)")
R("top = lambda x: 74 +","top = lambda x: 74 + 12 * (x < 104) +")
R("town(s, 96, 268, 420)","town(s, 96, 272, 420)")
a=t.index("    s.strokes([(curve([(331, 537)"); b=t.index("    caper(s,")
t=t[:a]+'''    s.strokes([(curve([(328, 537), (325, 546), (331, 556), (327, 580), (334, 600), (329, 618), (336, 640)], 6), 1.5, '#8d7f8a', .3), (curve([(331, 590), (340, 598), (344, 610)], 6), .9, '#8d7f8a', .3)])
    q = np.float32([(303, 552), (308, 546), (318, 547), (324, 543), (337, 545), (343, 542), (353, 547), (351, 555), (357, 560), (350, 568), (340, 567), (333, 574), (324, 570), (314, 573), (309, 564), (302, 562)])
    s.area(q + (-1, -1.2), '#fffdf4', edge=.6); s.area(q, '#9a7f70')                  # where the lime has fallen: the stones of the wall
    for i, (a, b, c, d) in enumerate(((313, 552, 8, 4), (345, 550, 7, 4), (315, 563, 7.5, 4.4), (344, 561, 8, 4.6), (330, 549, 6, 3.4))): s.area(lump(a, b, c, d, i), ('#d9b48c', '#cba27c', '#e3c8a4', '#d2a883', '#dcbc98')[i], edge=.5)
    s.area(oval(330, 560, 5.5, 6.5), '#33263a', soft=.5)
'''+t[b:]
R("caper(s, 331, 558)","caper(s, 330, 560)")
R("def plaster","def lump(x, y, a, b, k):\n    r = np.random.default_rng(k + 5); t = np.linspace(0, 6.283, 10)[:-1]\n    return curve(np.stack([x + a * np.cos(t) * r.uniform(.85, 1.1, 9), y + b * np.sin(t) * r.uniform(.8, 1.1, 9)], 1), 4, True)\n\n\ndef plaster")
R("'#a9bbdc', soft=1.2, strength=.55, along=5","'#c3cfe8', soft=1.2, strength=.85, along=5")
R("redstart(s, 90, 73, 27)","redstart(s, 93, 74, 29)")
open(p,'w').write(t)
