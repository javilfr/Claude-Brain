"""What is drawn on the papers: python3 make/tex.py -> tmp/tex/*.png . Each paper is a function."""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import Page, mix
D = os.path.dirname(os.path.abspath(__file__)) + '/../tmp/tex'; os.makedirs(D, exist_ok=True)
INK = '#2a2c3a'
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def cloud(p, x, y, w, h, n=60, lit='#ffffff', dark='#b9c8d8'):
    """a fair-weather cloud: flat below, heaps above, laid in short curved strokes"""
    r = p.r; hs = [(r.uniform(-.8, .8), r.uniform(.5, 1)) for _ in range(5)]
    for i in range(n):
        u = r.uniform(-1, 1); top = max((1 - ((u - c) / .45) ** 2) * k for c, k in hs); top = max(top, .15) * (1 - abs(u) ** 3); v = r.uniform(0, 1) ** .8 * top; q = (x + u * w / 2, y - v * h); L = w * r.uniform(.05, .13); p.stroke([(q[0] - L, q[1] + h * .05), (q[0], q[1] - h * .04), (q[0] + L, q[1] + h * .05)], h * r.uniform(.1, .22), mix(dark, lit, min(1, .25 + v / max(top, .1) * .9 + r.normal(0, .1))), .9)
def holstentor(p, x, y, k):
    """after photograph 11: the field side, two round brick towers under slate cones, the stepped gable between; k: size, (x, y): foot of its middle"""
    X = lambda a: x + (a - 378) * k; Y = lambda b: y + (b - 474) * k; R = lambda a, b, c, d: rect(X(a), Y(b), X(c), Y(d)); br, dk, lt, glaze = '#b04a2e', '#6d2a22', '#d9764c', '#3e2a2c'
    p.wash(R(314, 250, 436, 475), br, var=.22, ang=0, size=6 * k)
    for a, b, t in ((318, 340, 212), (340, 361, 187), (361, 388, 155), (388, 410, 187), (410, 432, 212)):
        p.wash(R(a, t, b, 252), mix(br, lt, .15), var=.2, size=5 * k); p.fill(R(a - 1, t - 3, b + 1, t), dk, .3)
        m = (a + b) / 2; p.fill([(X(m - 5), Y(248)), (X(m - 5), Y(t + 16)), (X(m), Y(t + 8)), (X(m + 5), Y(t + 16)), (X(m + 5), Y(248))], '#f0d9b4', .3); p.line([(X(m), Y(t + 12)), (X(m), Y(248))], 2 * k, dk)
    for m in (346, 374.5, 403): p.line([(X(m), Y(178)), (X(m), Y(150))], 2 * k, dk)
    def lights(a, b, n, t, h, col):
        g = (b - a) / n
        for i in range(n): m = a + g * (i + .5); w = g * .3; p.fill([(X(m - w), Y(t + h)), (X(m - w), Y(t + h * .3)), (X(m), Y(t)), (X(m + w), Y(t + h * .3)), (X(m + w), Y(t + h))], col, .2)
    lights(320, 430, 7, 268, 32, '#3a2329'); lights(320, 430, 9, 338, 26, '#3a2329'); lights(323, 427, 9, 364, 12, '#f0d9b4')
    for b in (259, 306, 311, 331, 381, 386, 402): p.fill(R(314, b, 436, b + 2.4), dk if b % 2 else '#e3a274', .3)
    p.text('CONCORDIA DOMI FORIS PAX', X(319), Y(399), 7.4 * k, '#f3cf74', 'Laila-SemiBold.ttf')
    t = np.linspace(math.pi, 0, 14); arch = lambda r: [(X(377 + r * math.cos(q)), Y(449 - r * math.sin(q))) for q in t]
    p.fill([(X(377 - 45), Y(475)), *arch(45), (X(377 + 45), Y(475))], dk, .3); p.fill([(X(377 - 40), Y(475)), *arch(40), (X(377 + 40), Y(475))], '#d98a5c', .3); p.fill([(X(377 - 35), Y(475)), *arch(35), (X(377 + 35), Y(475))], '#241d2c', .3); p.fill([(X(377 - 20), Y(475)), *[(X(377 + 20 * math.cos(q)), Y(459 - 16 * math.sin(q))) for q in t], (X(397), Y(475))], '#a9cfe2', .3)
    for a, b, ax, ay in ((187, 318, 271, 56), (432, 572, 482, 56)):
        w = b - a; m = (a + b) / 2; sag = lambda h: [(X(a), Y(h)), (X(a + w * .2), Y(h + 6)), (X(m), Y(h + 9)), (X(b - w * .2), Y(h + 6)), (X(b), Y(h))]
        p.wash([*sag(240), *[(X(b), Y(474))], (X(a), Y(474))], br, var=.22, size=6 * k)
        for f0, f1, c, al in ((0, .14, dk, .55), (0, .3, dk, .35), (.62, .86, lt, .55), (.7, .8, '#f0a070', .5)): p.fill(rect(X(a + w * f0), Y(246), X(a + w * f1), Y(474)), c, .8, al)
        for h in (262, 300, 312, 318, 376, 384, 452): p.stroke(sag(h), 3.2 * k, dk if h % 4 else '#e3a274', .85, .02)
        for h in range(268, 470, 7): p.stroke([(X(a + w * p.r.uniform(0, .5)), Y(h + 4)), (X(a + w * .5), Y(h + 8)), (X(a + w * p.r.uniform(.6, 1)), Y(h + 5))], 1.3 * k, dk, .35)
        for h, xs in ((282, (.28, .5, .76)), (345, (.3, .62)), (420, (.5,))):
            for f in xs: q = a + w * f; H = 24 if h < 300 else 13; p.fill([(X(q - 4), Y(h + H / 2)), (X(q - 4), Y(h - H / 4)), (X(q), Y(h - H / 2)), (X(q + 4), Y(h - H / 4)), (X(q + 4), Y(h + H / 2))], '#2c2028', .3)
        cone = [(X(ax), Y(ay)), (X(ax + 9), Y(ay + 40)), (X(b + 3), Y(243)), (X(m), Y(251)), (X(a - 3), Y(243)), (X(ax - 9), Y(ay + 40))]; p.wash(cone, '#5f7f86', var=.2, ang=90, size=6 * k); p.fill([(X(ax), Y(ay)), (X(a - 3), Y(243)), (X(a + w * .3), Y(249))], '#2f4653', .6, .6); p.fill([(X(ax), Y(ay)), (X(a + w * .66), Y(250)), (X(a + w * .84), Y(247))], '#a9c6c4', .6, .55)
        for f in np.linspace(.05, .95, 9): p.stroke([(X(ax), Y(ay + 10)), (X(a + w * f), Y(243 + 7 * math.sin(math.pi * f)))], 1.2 * k, '#263a48', .4)
        p.line([(X(ax), Y(ay + 6)), (X(ax), Y(ay - 34))], 2.4 * k, '#3a3340'); p.fill([(X(ax + 3 * math.cos(q)), Y(ay - 12 + 3 * math.sin(q))) for q in np.linspace(0, 6, 9)], '#d9a53a', .2)
def folder():
    p = Page(1300, 936, '#f4ead0', 3); p.wash(rect(0, 0, 1300, 936), '#f4e6c4', 0, var=.05, size=60, ang=4)
    p.wash([(70, 60), (850, 60), (850, 860), (70, 860)], '#a8d0da', 5, var=.1, size=26, ang=2); cloud(p, 250, 330, 300, 120, 70); cloud(p, 690, 220, 260, 90, 60)
    p.wash([(70, 742), (850, 742), (850, 860), (70, 860)], '#86a64e', 4, var=.14, size=18); p.wash([(395, 742), (520, 742), (640, 860), (270, 860)], '#e2bd84', 3, var=.1, size=12)
    for x, s in ((122, 1.), (160, .8), (796, .95), (765, .7)):
        for i in range(90): q = np.clip(p.r.normal(0, 1, 2), -1.5, 1.5) * (22 * s, 40 * s); p.stroke([(x + q[0] - 9, 690 + q[1] + 5), (x + q[0], 686 + q[1]), (x + q[0] + 9, 692 + q[1])], 9, mix('#2f5a3a', '#8fae4e', p.r.random() * .8 + (q[0] / 160)), .9)
    holstentor(p, 458, 760, 1.42)
    p.line(rect(70, 60, 850, 860), 3, INK, .8, 1.2, True)
    # the label, in her hand
    p.wash(rect(900, 110, 1240, 520), '#fffaf0', 2, var=.03, size=40); p.line(rect(900, 110, 1240, 520), 3, '#b0372a', .9, 1, True); p.text('Lübeck', 926, 228, 118, '#1c2f52'); p.text('Stadt, Grünflächen', 928, 304, 40, '#1c2f52'); p.text('by Sunday', 930, 400, 66, '#b0372a'); p.text('27 December', 930, 466, 58, '#b0372a')
    for i, t in enumerate(('forms', 'forms', 'forms')): p.text(t, 930, 640 + i * 78, 64, '#4a5468', turn=-2)
    p.fill(rect(0, 0, 34, 936), '#b0372a', 1); p.hatch(rect(0, 0, 34, 936), 90, 7, 3, '#6d1f1c', .5); p.save(D + '/folder.png')
def sketch():
    """a schoolyard as a plan, pencil on tracing paper: the left half worked out, the right half still thin lines"""
    p = Page(1300, 910, '#eef0e4', 5); r = p.r; p.wash(rect(0, 0, 1300, 910), '#edf0e6', 0, var=.03, size=80); L = '#3b4048'
    for x in range(65, 1300, 65): p.line([(x, 20), (x, 890)], 1.2, '#9fb6c4', .35)
    for y in range(65, 910, 65): p.line([(20, y), (1280, y)], 1.2, '#9fb6c4', .35)
    b = [(90, 90), (620, 90), (620, 230), (300, 230), (300, 520), (90, 520)]; p.fill(b, '#d9a08a', 1, .75); p.hatch(b, 45, 15, 3.4, '#8a3f30', .8); p.line(b, 7, L, .95, 1, True); p.line([(b[0][0] + 14, 104), (606, 104), (606, 216), (286, 216), (286, 506), (104, 506), (104, 104)], 2.5, L, .7)
    path = [(620, 160), (760, 210), (830, 330), (800, 470), (680, 590), (470, 660), (190, 680), (60, 760)]
    for o, w in ((-34, 4), (34, 4)): p.stroke([(x + o * .7, y + o) for x, y in path], w, L, .9, .05)
    q = [(380, 320), (560, 290), (700, 350), (690, 450), (560, 540), (400, 520), (340, 420)]; p.fill(q, '#a9cf86', 2, .75); p.hatch(q, -30, 13, 2.6, '#5d8a3c', .7); p.line(q, 3.4, L, .8, 2, True)
    pond = [(470, 400), (540, 372), (610, 400), (590, 452), (510, 466)]; p.fill(pond, '#6fb0d2', 2, .95); p.line(pond, 4, '#1f5c86', .95, 2, True); p.stroke([(500, 420), (540, 410), (580, 420)], 3, '#1f5c86', .8)
    def tree(x, y, R, done):
        for k in range(2 if done else 1): t = np.linspace(0, 6.6, 26); rr = R * (1 + .07 * np.sin(t * 7 + r.uniform(0, 6))) * (1 - .04 * k); P = np.c_[x + rr * np.cos(t), y + rr * np.sin(t)]; (p.fill(P, '#7fae54', 0, .8) if done and k == 0 else None); p.stroke(P, 3.6 if done else 2, L, .9 if done else .5, .02)
        if done:
            for a in np.arange(0, 6.28, .45): p.stroke([(x + R * .15 * math.cos(a), y + R * .15 * math.sin(a)), (x + R * .85 * math.cos(a + .1), y + R * .85 * math.sin(a + .1))], 2, '#3e6a2c', .7)
            p.fill([(x + 4 * math.cos(a), y + 4 * math.sin(a)) for a in np.linspace(0, 6, 8)], L, 0)
    for x, y, R in ((150, 610, 44), (250, 590, 36), (360, 600, 46), (720, 130, 48), (860, 210, 42), (90, 850, 40), (330, 790, 52), (460, 760, 38), (570, 700, 42)): tree(x, y, R, True)
    for x, y, R in ((960, 330, 50), (1080, 260, 44), (1190, 360, 54), (1000, 720, 48), (1150, 660, 42)): tree(x, y, R, False)
    c = [(880, 440), (1210, 430), (1220, 620), (890, 630)]; p.line(c, 2.2, L, .5, 1, True); p.line([(1045, 435), (1055, 625)], 2, L, .4); p.stroke([(1050 + 40 * math.cos(a), 530 + 40 * math.sin(a)) for a in np.linspace(0, 6.4, 24)], 2, L, .45)
    for i in range(6): p.line([(700, 700 + i * 24), (820 + i * 8, 700 + i * 24)], 2, L, .5)
    p.text('schoolyard, Hamburg', 700, 74, 62, L, a=.95); p.stroke([(640, 815), (610, 700), (560, 480)], 3, '#1f5c86', .7)
    p.save(D + '/sketch.png', .015)
def screen():
    """three people of Kystnær in one picture, the gabled wharf of Bergen behind them"""
    p = Page(1100, 700, '#7db3cf', 7); r = p.r; p.wash(rect(0, 0, 1100, 420), '#7fb6d6', 0, var=.08, size=40, ang=3); cloud(p, 250, 110, 420, 90, 80); cloud(p, 860, 80, 340, 70, 60)
    p.wash([(0, 160), (180, 110), (420, 60), (640, 120), (880, 70), (1100, 130), (1100, 330), (0, 330)], '#3f6b4e', 3, var=.2, size=18, ang=20)
    for _ in range(70): x = r.uniform(20, 1080); y = r.uniform(150, 215); p.fill(rect(x, y, x + 15, y + 12), r.choice(['#f3ead8', '#e9d6b0', '#ffffff']), .6); p.fill([(x - 2, y), (x + 7, y - 8), (x + 17, y)], '#b5533a', .5)
    cs = ['#a5312b', '#f3efe2', '#d99a2b', '#b8392d', '#f3efe2', '#8c2c2a', '#e0a93c', '#c4472f', '#a5312b']; x = -10
    for i, c in enumerate(cs):
        w = 124; m = x + w / 2; b = [(x, 520), (x, 290), (m, 195), (x + w, 290), (x + w, 520)]; p.wash(b, c, 1, var=.12, size=12, ang=0)
        for y in range(300, 520, 11): p.line([(x, y), (x + w, y)], 1.5, mix(c, '#201820', .5), .35)
        p.line([(x - 5, 294), (m, 192), (x + w + 5, 294)], 8, '#4c4a44', .95); wc = '#fbf6e6' if c != '#f3efe2' else '#5b7c86'
        for y in (318, 386):
            for e in (-38, 0, 38): p.fill(rect(m + e - 12, y, m + e + 12, y + 42), wc, .5); p.fill(rect(m + e - 8, y + 4, m + e + 8, y + 38), '#2c3e4e', .4); p.line([(m + e, y + 4), (m + e, y + 38)], 2.5, wc); p.line([(m + e - 8, y + 19), (m + e + 8, y + 19)], 2.5, wc)
        p.fill(rect(m - 11, 240, m + 11, 272), wc, .5); p.fill(rect(m - 7, 244, m + 7, 268), '#2c3e4e', .4); x += w
    p.wash(rect(0, 500, 1100, 700), '#caa77c', 1, var=.08, size=20)
    def person(x, y, k, coat, hair, skin, style):
        S = lambda P: [(x + a * k, y + b * k) for a, b in P]
        if style == 'long': p.fill(S([(-46, -178), (-52, -110), (-62, -40), (-30, -20), (30, -20), (62, -40), (52, -110), (46, -178), (0, -218)]), hair, 1.2)
        p.wash(S([(-26, -78), (-62, -62), (-104, -36), (-122, 60), (-124, 120), (124, 120), (122, 60), (104, -36), (62, -62), (26, -78)]), coat, 1.2, var=.12, size=13 * k, ang=80)
        p.fill(S([(-21, -110), (-24, -68), (0, -46), (24, -68), (21, -110)]), mix(skin, '#7a3020', .25), .6)
        t = np.linspace(0, 2 * math.pi, 26)[:-1]; f = [(42 * math.cos(a) * (1 - .12 * max(0, math.sin(a))), -146 + 53 * math.sin(a)) for a in t]; p.wash(S(f), skin, .5, var=.06, size=9 * k, ang=70); p.fill(S([(40, -170), (41, -130), (24, -100), (6, -94), (22, -118), (28, -150)]), mix(skin, '#8a3a2a', .4), .8, .55)
        for e in (-16, 16): p.fill(S([(e - 5, -151), (e, -155), (e + 5, -151), (e, -147)]), '#26202a', .2); p.stroke(S([(e - 10, -163), (e, -168), (e + 10, -164)]), 4 * k, mix(hair, '#201820', .4), .9)
        p.stroke(S([(1, -152), (5, -134), (-2, -131)]), 3 * k, '#a8553c', .7); p.stroke(S([(-14, -117), (0, -110), (15, -118)]), 5.5 * k, '#a83c34', .95)
        if style == 'long': p.wash(S([(-45, -128), (-48, -176), (-24, -206), (6, -210), (36, -198), (48, -168), (45, -128), (36, -168), (8, -186), (-22, -178), (-36, -158)]), hair, .8, var=.2, size=6 * k)
        if style == 'short': p.wash(S([(-43, -146), (-48, -180), (-24, -208), (14, -210), (44, -188), (43, -146), (36, -174), (0, -186), (-34, -174)]), hair, .8, var=.2, size=6 * k)
        if style == 'grey': p.wash(S([(-43, -140), (-49, -176), (-30, -204), (10, -208), (42, -190), (44, -140), (35, -170), (10, -190), (-28, -180)]), hair, .8, var=.15, size=6 * k); p.wash(S([(-38, -136), (-32, -106), (0, -90), (32, -106), (38, -136), (20, -126), (0, -123), (-20, -126)]), hair, .8, var=.15, size=5 * k); p.stroke(S([(-13, -114), (0, -109), (13, -114)]), 5 * k, '#a83c34', .9); [p.stroke(S([(e + 12 * math.cos(a), -151 + 10 * math.sin(a)) for a in np.linspace(0, 6.4, 14)]), 3 * k, '#2a2430', .9, .01) for e in (-16, 16)]
    person(215, 590, 1.42, '#274d73', '#8a4a22', '#eec09c', 'long'); person(880, 590, 1.42, '#3e6a4a', '#2c2024', '#c98f68', 'short'); person(548, 610, 1.52, '#d9a53a', '#d8d8d4', '#f0c5a4', 'grey')
    p.save(D + '/screen.png', .012)
def photo():
    """her photograph of the harbour bath, after photograph 08"""
    p = Page(900, 670, '#fbf8ef', 9); p.c.save(); import skia; p.c.clipRect(skia.Rect(34, 34, 866, 610)); X = lambda a: 34 + a * 1.114; Y = lambda b: 34 + b * 1.03; P = lambda *q: [(X(a), Y(b)) for a, b in q]
    p.wash(P((0, 0), (747, 0), (747, 260), (0, 260)), '#8fc3df', 0, var=.1, size=40, ang=3); cloud(p, X(420), Y(90), 520, 90, 110, dark='#9fb4c6'); cloud(p, X(640), Y(160), 300, 60, 50)
    for q, c in ((P((95, 92), (125, 92), (150, 118), (200, 150), (260, 175), (262, 235), (95, 235)), '#e9e4d6'), (P((262, 180), (320, 130), (383, 100), (383, 235), (262, 235)), '#a9cddc')):
        p.wash(q, c, 1, var=.1, size=9, ang=0)
    for y in range(100, 235, 9): p.line(P((97, y), (min(262, 125 + max(0, (y - 92)) * 1.9), y)), 3, '#4d6474', .7); p.line(P((max(264, 383 - (y - 98) * 3), y), (383, y - 2)), 2.4, '#3c6f8c', .6)
    p.wash(P((0, 215), (300, 215), (300, 262), (0, 285)), '#a5553a', 1, var=.25, size=12); p.wash(P((0, 262), (310, 236), (330, 248), (0, 330)), '#c3b193', 1, var=.12, size=10)
    p.wash(P((380, 222), (747, 215), (747, 275), (380, 245)), '#5f8fae', 1, var=.12, size=9)
    p.wash(P((0, 405), (0, 330), (360, 256), (480, 262), (747, 330), (747, 560), (0, 560)), '#dccfb4', 1, var=.1, size=14, ang=-12)
    for k in np.linspace(0, 1, 13): p.line(P((0, 335 + k * 150), (375 - 30 * k, 258 + 8 * k)), 1.8, '#9c8c72', .6); p.line(P((482 + 24 * k * 0, 262), (560 + 260 * k, 560 - 0 * k)) if 0 else P((480 + k * 20, 263), (747, 540 - k * 200)), 1.8, '#9c8c72', .6)
    pool = P((0, 545), (385, 278), (472, 278), (690, 560), (0, 560)); p.wash(pool, '#1f6f94', 1, var=.16, size=16, ang=0); p.stroke(P((0, 541), (190, 408), (385, 276)), 8, '#f4ecd8', .95, .02); p.stroke(P((474, 276), (590, 420), (694, 560)), 8, '#f4ecd8', .95, .02)
    for _ in range(46): x, y = p.r.uniform(300, 600), p.r.uniform(300, 545); p.stroke(P((x - 26, y), (x, y - 2), (x + 26, y + 1)), 4, '#7fc1d6', .55) if abs(x - 430) < (y - 260) * .55 else 0
    for i, c in enumerate(('#c8261f', '#fbf6ea', '#c8261f', '#fbf6ea', '#c8261f')):
        a, b = 184 + i * 22, 206 + i * 22; w0, w1 = 17 + i * 2.2, 19 + i * 2.2; p.fill(P((293 - w0, a), (293 + w0, a), (293 + w1, b), (293 - w1, b)), c, .5); p.fill(P((293 - w0, a), (293 - w0 * .3, a), (293 - w1 * .3, b), (293 - w1, b)), '#3a2030', .3, .22)
        a, b = 335 + i * 18, 353 + i * 18; p.fill(P((297 - 22, a), (297 + 22, a), (297 + 21, b), (297 - 21, b)), mix(c, '#1f6f94', .45), .8, .9)
    for x in (0, 60, 120, 165): p.line(P((x, 372 - x * .28), (x, 335 - x * .28)), 3, '#3a4650')
    p.line(P((0, 335), (172, 288)), 3, '#3a4650'); p.c.restore(); p.save(D + '/photo.png', .015)
def tram():
    """Bremen, for the two offices there: the red and white tram beside a rain garden"""
    p = Page(1000, 730, '#f8f3e4', 12); r = p.r; p.c.save(); import skia; p.c.clipRect(skia.Rect(30, 30, 970, 640))
    p.wash(rect(0, 0, 1000, 400), '#b9dbe4', 0, var=.07, size=40, ang=3); cloud(p, 640, 120, 380, 80, 70); x = 0
    for c, ro in (('#e6c890', '#b5462e'), ('#b86a48', '#8a3a2c'), ('#efe4cc', '#c25636'), ('#d9a86a', '#a8402c'), ('#c9795a', '#8a3a2c'), ('#f0e6d0', '#c25636')):
        w = 168; m = x + w / 2; p.wash(rect(x, 150, x + w, 420), c, 1, var=.1, size=14); p.wash([(x, 152), (x + 26, 100), (m - 26, 88), (m - 20, 52), (m, 40), (m + 20, 52), (m + 26, 88), (x + w - 26, 100), (x + w, 152)], c, 1, var=.1, size=9); p.line([(x, 152), (x + 26, 100), (m - 26, 88), (m - 20, 52), (m, 40), (m + 20, 52), (m + 26, 88), (x + w - 26, 100), (x + w, 152)], 5, ro, .9)
        for y in (112, 180, 255):
            for e in ((-24, 24) if y < 150 else (-52, 0, 52)): p.fill(rect(m + e - 13, y, m + e + 13, y + 44), '#fbf6e8', .5); p.fill(rect(m + e - 9, y + 4, m + e + 9, y + 40), '#39505e', .4); p.line([(m + e, y + 4), (m + e, y + 40)], 2.5, '#fbf6e8')
        x += w
    p.wash(rect(0, 405, 1000, 660), '#c9b79c', 0, var=.08, size=16)
    for a, b in ((452, 456), (478, 486)): p.line([(0, a + 14), (1000, b)], 4.5, '#55565c', .9)
    # the tram, from its side and a little from the front
    b = [(120, 232), (140, 214), (850, 220), (862, 232), (862, 440), (120, 452)]; p.wash(b, '#f3f2ee', 1, var=.05, size=16); p.fill([(120, 420), (862, 412), (862, 442), (120, 455)], '#c9ccce', .6); p.fill([(232, 254), (858, 256), (858, 350), (232, 356)], '#24303c', .7)
    for k in range(9): xx = 262 + k * 68; p.line([(xx, 256), (xx, 354)], 5, '#f3f2ee'); p.stroke([(xx + 14, 344), (xx + 34, 268)], 7, '#8fb6c8', .5)
    for xx in (388, 560, 726): p.fill(rect(xx, 222, xx + 10, 448), '#4a5058', .5)
    for xx in (300, 470, 640, 790): p.fill(rect(xx, 262, xx + 46, 440), '#d5281f', .6); p.fill(rect(xx + 6, 272, xx + 21, 404), '#24303c', .4); p.fill(rect(xx + 25, 272, xx + 40, 404), '#24303c', .4)
    nose = [(238, 216), (150, 212), (112, 236), (86, 330), (80, 440), (92, 462), (238, 458)]; p.wash(nose, '#d5281f', 1, var=.1, size=12); p.fill([(148, 250), (120, 258), (98, 340), (100, 372), (150, 372)], '#1f2a36', .7); p.fill([(166, 254), (226, 256), (226, 360), (166, 372)], '#1f2a36', .7); p.stroke([(112, 350), (136, 268)], 8, '#8fb6c8', .6)
    for q in ((100, 412), (132, 416)): p.fill([(q[0] + 8 * math.cos(a), q[1] + 6 * math.sin(a)) for a in np.linspace(0, 6, 9)], '#fff3c0', .2)
    p.fill(rect(150, 222, 224, 242), '#1f2a36', .4); p.stroke([(160, 232), (212, 232)], 7, '#ffb52e')
    p.line([(560, 214), (600, 172), (640, 214)], 4, '#33363c'); p.line([(0, 168), (1000, 176)], 2.5, '#33363c', .8)
    # the rain garden: a hollow with sedge, purple loosestrife, iris, water standing in it
    g = [(0, 540), (180, 506), (520, 498), (820, 510), (1000, 536), (1000, 660), (0, 660)]; p.wash(g, '#6b8b3c', 2, var=.2, size=16); p.wash([(210, 580), (420, 556), (680, 560), (800, 590), (640, 622), (330, 620)], '#5ba3c2', 2, var=.12, size=12); p.stroke([(360, 582), (480, 574), (620, 582)], 6, '#d5eef2', .8)
    for i in range(330):
        x, y = r.uniform(20, 980), r.uniform(530, 650)
        if 230 < x < 780 and 556 < y < 616 and r.random() < .93: continue
        h = r.uniform(24, 60) * (y / 600); d = r.normal(0, 14); p.stroke([(x, y), (x + d * .3, y - h * .6), (x + d, y - h)], 5, r.choice(['#3f6a2e', '#8fae4a', '#c9b458', '#55813a', '#2f5534']), .95)
        if r.random() < .22: p.stroke([(x + d * .6, y - h * .75), (x + d * 1.1, y - h * 1.25)], 10, r.choice(['#a2408c', '#c25aa0', '#e0b52e']), .95)
    p.c.restore(); p.line(rect(30, 30, 970, 640), 2.5, INK, .7, 1, True); p.text('Same tram as now.', 330, 702, 66, '#1c2f52'); p.save(D + '/tram.png', .015)
def bridge():
    """the footbridge drawings: elevation, plan, section, blue line on drawing paper"""
    p = Page(1300, 640, '#eef4f4', 15); r = p.r; p.wash(rect(0, 0, 1300, 640), '#e9f1f3', 0, var=.03, size=70); B = '#1d4f86'; p.line(rect(40, 36, 1260, 604), 4, B, .9, .5, True)
    deck = lambda x: 210 - 62 * math.sin(math.pi * (x - 120) / 1040); xs = np.linspace(120, 1160, 40)
    p.stroke([(x, deck(x)) for x in xs], 9, B, 1, .01); p.stroke([(x, deck(x) - 44) for x in xs], 4, B, .9, .01); p.stroke([(x, 262 - 110 * math.sin(math.pi * (x - 120) / 1040)) for x in xs] , 7, B, .95, .01)
    for x in xs[::1]: p.line([(x, deck(x)), (x, deck(x) - 44)], 2.2, B, .8)
    for x in np.linspace(180, 1100, 17): p.line([(x, deck(x)), (x + 26, 262 - 110 * math.sin(math.pi * (x + 26 - 120) / 1040))], 3, B, .8)
    for x in (120, 1160): p.fill([(x - 34, 212), (x + 34, 212), (x + 44, 296), (x - 44, 296)], '#8fb2cc', .6); p.hatch([(x - 34, 212), (x + 34, 212), (x + 44, 296), (x - 44, 296)], 45, 9, 2.4, B, .9)
    p.wash([(170, 290), (1110, 290), (1110, 318), (170, 318)], '#a9d3e4', 1, var=.08, size=9); p.line([(60, 292), (1240, 290)], 3, B); 
    for x, h in ((480, 1), (508, .95), (800, 1.02)): y = deck(x); p.fill([(x - 5, y), (x - 6, y - 34 * h), (x + 6, y - 34 * h), (x + 5, y)], '#2c5f94', .3); p.fill([(x + 5 * math.cos(a), y - 41 * h + 6 * math.sin(a)) for a in np.linspace(0, 6, 8)], '#2c5f94', 0)
    p.line([(120, 348), (1160, 348)], 2.4, B); [p.line([(x, 338), (x, 358)], 2.4, B) for x in (120, 640, 1160)]
    for o in (0, 46): p.stroke([(90, 470 + o), (400, 452 + o), (800, 440 + o), (1010, 452 + o)], 5, B, .95, .01)
    for x in np.linspace(100, 1000, 62): y = 470 - 30 * math.sin(math.pi * (x - 90) / 1500); p.line([(x, y - 2), (x, y + 46)], 1.7, B, .6)
    p.line([(1090, 440), (1220, 440)], 6, B); p.line([(1100, 440), (1100, 396)], 4, B); p.line([(1210, 440), (1210, 396)], 4, B); p.line([(1115, 442), (1155, 492), (1195, 442)], 5, B); p.text('Footbridge', 90, 590, 60, B); p.text('sent to Malmö, 12 December', 720, 588, 48, B); p.save(D + '/bridge.png', .012)
def letters():
    for k, (who, seed) in enumerate((('Atelier Loop', 1), ('Fold', 2), ('Rand', 3))):
        p = Page(700, 960, '#fbf8ee', 20 + k); c = ('#3d6f8e', '#8a4a34', '#4e6b45')[k]; p.wash(rect(0, 0, 700, 960), '#faf5e8', 0, var=.03, size=60); p.text(who, 70, 110, 62, c, 'Laila-SemiBold.ttf'); p.line([(70, 134), (630, 134)], 4, c)
        y = 250
        for n in (5, 4, 2):
            for i in range(n): e = 630 if i < n - 1 else p.r.uniform(300, 520); x = 70; 
            for i in range(n):
                x = 70; e = 630 if i < n - 1 else p.r.uniform(260, 500)
                while x < e: w = p.r.uniform(22, 70); p.stroke([(x, y), (x + w, y)], 8, '#5a5f6b', .75, .1); x += w + 14
                y += 38
            y += 34
        p.stroke([(90, 800), (130, 760), (150, 820), (200, 770), (230, 815), (300, 785)], 5, '#1c2f52', .9)
        for yy in (322, 640): p.line([(0, yy), (700, yy)], 3, '#b9b19e', .7)
        p.save(D + f'/letter{k}.png', .012)
def keys():
    p = Page(900, 600, '#545b62', 30); p.wash(rect(0, 0, 900, 600), '#596068', 0, var=.05, size=40)
    for j in range(5):
        for i in range(13): x = 58 + i * 61; y = 50 + j * 58; p.fill(rect(x, y, x + 51, y + 48), '#23272d', .8); p.stroke([(x + 5, y + 5), (x + 46, y + 5)], 3, '#7d8890', .7)
    p.fill(rect(300, 372, 600, 560), '#6b737b', .8); p.line(rect(300, 372, 600, 560), 3, '#3a4046', .8, .5, True); p.save(D + '/keys.png')
def ruler():
    p = Page(1200, 130, '#f2c86c', 31); p.wash(rect(0, 0, 1200, 130), '#f0c25e', 0, var=.06, size=20)
    for i in range(0, 121): x = 14 + i * 9.8; h = 62 if i % 10 == 0 else 44 if i % 5 == 0 else 28; p.line([(x, 0), (x, h)], 3, '#3a2a1c', .9, 0)
    for i in range(12): p.text(str(i), 20 + i * 98, 108, 44, '#3a2a1c', 'Laila-SemiBold.ttf')
    p.save(D + '/ruler.png')
if __name__ == '__main__':
    for f in (sys.argv[1:] or ['folder', 'sketch', 'screen', 'photo', 'tram', 'bridge', 'letters', 'keys', 'ruler']): globals()[f]()
