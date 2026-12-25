p='make/things.py'; t=open(p).read()
def R(a,b):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
R("'#8dd0e6', '#2a5fae'","'#8ec7ee', '#2a5fae'")
R("'#fcf5e6', '#d6d5e3'","'#fcf5e6', '#c4dcea'")
R("SHADE, soft=1, strength=.6","SHADE, soft=1, strength=.9")
R("'#c9c6dc', soft=4, strength=.8","'#b4d2ea', soft=3, strength=.95")
R("f('#aeb9dc')","f('#9cc3e6')"); R("f('#b9c2de')","f('#a9cbe8')"); R("'#b4bfdd'","'#a9cbe8'")
R("mix(colour, '#eec39c', .38)","mix(colour, '#f0c8a2', .52)")
R("e = .165","e = .185")
R("base = .66 - .34 * t - .08 * (x - x0) / (x1 - x0) + r.uniform(-.06, .06)","base = .72 - .40 * t - .06 * (x - x0) / (x1 - x0) + .16 * F[int(np.clip(y - 40, 0, 199)), int(np.clip(x, 0, 399))]")
R("    for x, y, R in sorted(C, key","    F = noise(200, 400, 44, seed + 9, 2)\n    for i, (x, y, R) in enumerate(sorted(C, key")
R("lambda c: c[1] + r.uniform(-14, 14)):","lambda c: c[1] + r.uniform(-14, 14))):")
R("        n = int(R * R * .17)\n","        n = int(R * R * .17)\n        if i % 7 == 3: leaves(L, x, y, 26, R * .5, .5); n //= 5\n")
R("G = pal('#3f8f55', -.62, .5, 11)","G = pal('#4fa25c', -.62, .5, 11)")
# aloe: free the earth of its pot
R("(.70, .56, -.24, .32)","(.62, .60, -.24, .32)"); R("(.86, .27, -.30, .40)","(.72, .40, -.30, .40)"); R("(-.80, .36, .30, .66)","(-.78, .44, .30, .66)")
R("ph, pw = h * .33, h * .45","ph, pw = h * .33, h * .43")
R("bx = x0 + dx * pw * .20","bx = x0 + dx * pw * .13")
R("    for _ in range(3):\n            s.area(oval(x + r.uniform(.2, .8) * ww, q + r.uniform(12, h), r.uniform(1.5, 4), r.uniform(1, 2.6), 11), ('#e6d9a0', '#b9c0a0', '#8c4a40')[r.integers(3)], soft=.4, strength=.7)",
  "    for _ in range(r.integers(0, 3)):                          # lichen\n            a, b, z = x + r.uniform(.15, .6) * ww, q + r.uniform(10, h), r.uniform(1.5, 3.2)\n            for _ in range(6): s.area(oval(a + r.normal(0, z), b + r.normal(0, z * .8), r.uniform(.6, 1.5), r.uniform(.5, 1.1), 9), '#eadf9c' if x % 2 < 1.2 else '#c9cbb0', strength=.8)")
a=t.index("def caper"); b=t.index("# ------------------------------------------------------------- things")
t=t[:a]+'''def caper(s, x, y, w=1.0, seed=21):
    """photographs 41 and 42: an old foot out of the crack, long arms that arch out and hang, crooked twigs all along them; in December the last round leaves, some gone yellow"""
    r = np.random.default_rng(seed)
    W, tips = [], []
    def go(p, a, l, th, d, sag):
        q = [np.float32(p)]; n = 12 if d == 0 else 7
        for i in range(n):
            a += (90 - a) * sag + r.normal(0, 11 if d else 8) - (6 if i > n * .7 and a > 90 else -6 if i > n * .7 else 0) * (d > 0)
            q.append(q[-1] + np.float32([math.cos(math.radians(a)), math.sin(math.radians(a))]) * l / n)
            if d < 2 and i > 0 and (d == 0 or i % 2):
                go(q[-1], a + (1 if (i + d) % 2 else -1) * r.uniform(30, 62), l * (.44 - .018 * i if d == 0 else .5) * r.uniform(.7, 1.15), th * .52, d + 1, .05)
        W.append((np.float32(q), th, '#7d5f4f' if d == 0 else '#8f705a', th * .4)); tips.append((np.float32(q), d))
    for a, l in ((205, 66), (184, 88), (160, 104), (128, 98), (98, 112), (66, 104), (32, 88), (2, 66), (-28, 50)):
        go((x, y), a, l * w, 3.0 * w, 0, .085)
    G = ['#5d8a4e', '#6f9c58', '#86ad62', '#a3bd63', '#e0b84a', '#4c7848', '#79a55c']
    L = []
    for q, d in tips:
        for j in range(2, len(q)):
            if r.random() < (.16, .50, .42)[d]:
                t = q[j] - q[j - 1]; a = math.degrees(math.atan2(t[1], t[0])) + r.choice([-1, 1]) * r.uniform(35, 75)
                L.append((q[j], a, r.uniform(5, 7.2) * w, G[r.integers(len(G))]))
    s.strokes([(q + (8, 5), t, SHADE, e) for q, t, _, e in W] + [(blade(p[0] + 8, p[1] + 5, z, z * .86, a, fat=.5, n=7)[0], None, SHADE) for p, a, z, _ in L])
    s.strokes(W[::-1])
    s.strokes([(q - (.5, .4), t * .32, '#cfab8c', .2) for q, t, _, e in W if t > 2])
    F = []
    for p, a, z, c in L:
        o, h, m = blade(p[0], p[1], z, z * .86, a, fat=.5, n=7)
        F += [(o, None, c), (h, None, tone(c, -.24)), (m, .45, tone(c, .4), .2)]
    s.strokes(F)


'''+t[b:]
open(p,'w').write(t)
p='make/phone.py'; t=open(p).read()
R("figure('reach', 151,","figure('reach', 145,")
R("lemon_tree(s, 204,","lemon_tree(s, 197,"); R("pot(s, 246, 411, 36, 30","pot(s, 240, 411, 37, 31")
R("trunk(s, [(246, 384), (243, 372), (242, 352)]","trunk(s, [(240, 384), (239, 372), (241, 352)]")
R("[(246, 392), (241, 350)","[(240, 392), (241, 350)"); R("[(248, 372), (256, 330)","[(242, 372), (256, 330)")
R("can(s, 268, 421, 52)","can(s, 272, 421, 48)"); R("aloe(s, 323, 418, 108)","aloe(s, 322, 418, 108)")
R("    monstera(s, 349, 401, 192)\n    s.area(box(dx + dw / 2 - 26, dy, 4.5, dh), '#3f7f92', edge=.6)","    monstera(s, 361, 401, 192)\n    s.area(box(dx + dw / 2 - 26, dy, 4.5, dh), '#3f7f92', edge=.6); s.area(box(dx + dw - 6, dy, 6, dh), '#3f7f92', edge=.6); s.area(box(dx + dw, dy - 5, 5, dh + 5), '#dfe3ea')")
R("604, '#21509a')","600, '#21509a')"); R("660, '#21509a')","656, '#21509a')"); R("17, 19, 689,","17, 19, 685,")
R("caper(s, 330, 560)","caper(s, 330, 560, .92)")
R("'#c3cfe8', soft=1.2, strength=.85","'#aacdeb', soft=1.2, strength=.85"); R("'#a9b4d2', soft=1.6, strength=.75","'#9dc4e6', soft=1.4, strength=.9")
R("'#58b3dc', '#eaf2e4'","'#4aa6e0', '#eef2e6'")
R("'#eef0f2', '#d5dbea'","'#f3f2ee', '#bcd8ea'")
open(p,'w').write(t)
