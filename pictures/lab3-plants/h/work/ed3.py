p='make/things.py'; t=open(p).read()
def R(a,b):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
R("(.16, .50, .42)[d]","(.05, .22, .22)[d]")
R("((205, 66), (184, 88), (160, 104), (128, 98), (98, 112), (66, 104), (32, 88), (2, 66), (-28, 50))","((205, 50), (184, 68), (158, 92), (128, 100), (98, 116), (68, 108), (34, 84), (4, 58), (-28, 42))")
R("(-3, -31), (-8, -46), (0, -51), (9, -45), (4, -30)","(-10, -30), (-9, -42), (0, -48), (9, -42), (10, -30)")
R("(-3.4, -31), (-8.2, -46), (0, -51.4), (8.6, -45.4), (3.6, -31)","(-10.4, -31), (-9.4, -42), (0, -48.4), (8.6, -42.4), (9.6, -31)")
R("for q in ((.35,), (.28, .7), (.6,))[r.integers(3)]])","for q in ((.35,), (.28, .7), (.6,), (.22, .5, .78))[r.integers(4)]])\n            if row > 1 and r.random() < .3:                        # an aerial, or washing on the roof\n                u = x + w * r.uniform(.3, .7)\n                if r.random() < .5: s.strokes([([(u, yy - 3), (u, yy - z * .7)], .8, '#5d6480'), ([(u - 5, yy - z * .62), (u + 5, yy - z * .66)], .7, '#5d6480'), ([(u - 3.4, yy - z * .5), (u + 3.4, yy - z * .53)], .7, '#5d6480')])\n                else: s.strokes([(box(x + 3 + k * 4.2, yy - 7, 3.4, (6, 4.6, 5.4)[k % 3]), None, ('#fffaf0', '#e2683f', '#6fb3dd', '#f7d36a')[(k + row) % 4]) for k in range(max(1, int(w / 6)))])")
open(p,'w').write(t)
p='make/phone.py'; t=open(p).read()
R("    s.person(figure('reach', 145,","    who = (figure('reach', 145,")
R("light=(-1, -.5)))\n    lemon","light=(-1, -.5)))\n    for q in who: s.area(np.float32(q['outline']) + (15, 7), SHADE)\n    s.person(who)\n    lemon")
R("caper(s, 330, 560, .92)","caper(s, 332, 560, .92)")
R("    s.area([(-2, 742), (392, 772), (392, 846), (-2, 846)], '#aacdeb', soft=1.2, strength=.85, along=5)",
"""    e = [(-4, 850), (-4, 752)]                                      # the shadow of the roof we look from: its ridge tiles and its chimney
    for i in range(-1, 11):
        x = i * 41 + 6
        if i == 5: e += [(x + 1, 757), (x + 1, 727), (x - 2, 727), (x - 2, 721), (x + 8, 721), (x + 9, 714), (x + 23, 714.6), (x + 24, 722), (x + 34, 722), (x + 34, 728), (x + 31, 728), (x + 31, 760)]
        else: e += [(x + 18 - 18 * math.cos(a), 757 + i * 1.6 - 6 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    s.area([q for q in e if q[0] < 394] + [(394, 772), (394, 850)], '#bcd5ea', soft=.8, strength=.95, along=78)""")
R("    # ---- the lower floor","""    r = np.random.default_rng(8); F = []                             # bracts that the vine has let go
    for u, v in [(r.uniform(122, 182), r.uniform(405, 421)) for _ in range(9)] + [(r.uniform(222, 262), r.uniform(414, 421)) for _ in range(4)] + [(r.uniform(350, 388), r.uniform(410, 420)) for _ in range(5)]:
        o, h, _ = blade(0, 0, r.uniform(3.6, 5), 3.6, r.uniform(0, 360), fat=.5, n=7); F += [(o * (1, .55) + (u + .8, v + .8), None, '#8a5a5c'), (o * (1, .55) + (u, v), None, ('#d8397e', '#e65c96', '#c22d78')[int(u) % 3])]
    s.strokes(F)
    # ---- the lower floor""")
R("    s.area(box(-2, 526, 394, 10), '#e0a27a', along=0, edge=.7);","    s.area(box(-2, 526, 394, 10), '#e0a27a', along=0, edge=.7); s.strokes([([(x, 526), (x + 1, 536)], .8, '#a8644a') for x in range(18, 392, 38)]);")
open(p,'w').write(t)
