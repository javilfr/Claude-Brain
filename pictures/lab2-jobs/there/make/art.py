"""What lies on the table and on the easel, drawn flat, each from its own photograph or plan: python3 art.py <folder>"""
import sys, os, math
import numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'work', 'art')
R = np.random.default_rng(21)


def col(h, a=1.):
    return skia.Color4f(int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255, a)


class Art:
    def __init__(s, w, h, bg=None):
        s.sf = skia.Surface(w, h); s.c = s.sf.getCanvas(); s.w, s.h = w, h
        if bg: s.c.clear(col(bg))

    def P(s, h, a=1., w=None, cap=True, blur=0):
        p = skia.Paint(Color4f=col(h, a), AntiAlias=True)
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        if w and cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p

    def poly(s, pts, h, a=1., w=None, close=True, blur=0):
        q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]
        if close: q.close()
        s.c.drawPath(q, s.P(h, a, w, blur=blur)); return q

    def curve(s, pts, h, a=1., w=None, close=False, blur=0):
        """a smooth line through the points"""
        p = [np.array(x, float) for x in pts]; q = skia.Path(); q.moveTo(*p[0])
        n = len(p)
        for i in range(n if close else n - 1):
            g = lambda k: p[k % n] if close else p[min(max(k, 0), n - 1)]
            a0, a1, a2, a3 = g(i - 1), g(i), g(i + 1), g(i + 2)
            q.cubicTo(*(a1 + (a2 - a0) / 6), *(a2 - (a3 - a1) / 6), *a2)
        if close: q.close()
        s.c.drawPath(q, s.P(h, a, w, blur=blur)); return q

    def rect(s, x, y, w, h, c, a=1., lw=None): s.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), s.P(c, a, lw))
    def line(s, x0, y0, x1, y1, c, w=2, a=1.): s.c.drawLine(x0, y0, x1, y1, s.P(c, a, w))

    def grad(s, pts, stops, p0, p1, curve=False):
        q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close()
        p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points=[p0, p1], colors=[col(c).toColor() for _, c in stops], positions=[t for t, _ in stops]))
        s.c.drawPath(q, p); return q

    def text(s, t, x, y, size, font, c, a=1., track=0):
        f = skia.Font(skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', font)), size)
        s.c.drawString(t, x, y, f, s.P(c, a)); return f.measureText(t)

    def hand(s, x0, y0, x1, y1, c, w=2.5, a=.8, wob=1.2, over=6):
        """a pencil line drawn along a ruler: a little too long, pressed at both ends"""
        L = math.hypot(x1 - x0, y1 - y0) + 1e-6; n = max(3, int(L / 40)); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        o0, o1 = R.uniform(0, over), R.uniform(0, over); x0 -= ux * o0; y0 -= uy * o0; x1 += ux * o1; y1 += uy * o1
        pr = None
        for i in range(n + 1):
            t = i / n; j = R.normal(0, wob * .4)
            p = (x0 + (x1 - x0) * t - uy * j, y0 + (y1 - y0) * t + ux * j)
            if pr: s.line(*pr, *p, c, w * (1.15 if t < .2 or t > .85 else .85) * R.uniform(.85, 1.1), a)
            pr = p

    def save(s, n): s.sf.makeImageSnapshot().save(os.path.join(OUT, n), skia.kPNG)


# ------------------------------------------------------------------ Lübeck
def holstentor(A, ox, oy, k):
    """from the photograph: the two round towers lean towards each other a little, the slate cones, the stepped gable between them"""
    X = lambda x: ox + (x - 250) * k; Y = lambda y: oy + (y - 310) * k
    q = lambda pts: [(X(a), Y(b)) for a, b in pts]
    B0, B1, B2, BD = '#c4573a', '#a8432e', '#7f3126', '#4c211e'
    # shade on the lawn and a wash of trees behind, loosely
    for (cx, cy, r, c) in ((112, 268, 26, '#7f9a63'), (98, 285, 22, '#6b8856'), (126, 288, 20, '#8aa46a'), (392, 262, 27, '#7f9a63'), (408, 283, 22, '#6b8856'), (382, 290, 18, '#86a067')):
        pts = [(X(cx + (r + R.uniform(-4, 4)) * math.cos(t)), Y(cy + (r * 1.05 + R.uniform(-4, 4)) * math.sin(t))) for t in np.linspace(0, 6.1, 17)]
        A.curve(pts, c, .75, close=True)
    def tower(x0, x1, base0, base1, apex, eave, dormer, wins):
        cx = (x0 + x1) / 2
        A.grad(q([(x0, eave), (x1, eave), (base1, 308), (base0, 308)]), [(0, B2), (.22, '#9a3d2b'), (.5, B1), (.78, B0), (.93, '#d3694a'), (1, B1)], (X(x0), 0), (X(x1), 0))
        # courses of brick bend with the round wall
        w = (x1 - x0) / 2
        def arc(y, sag, c, lw, a=1.):
            t = (y - eave) / (308 - eave); l = x0 + (base0 - x0) * t; r = x1 + (base1 - x1) * t
            pts = [(X(l + (r - l) * u), Y(y + sag * math.sin(math.pi * u))) for u in np.linspace(0, 1, 13)]
            A.curve(pts, c, a, w=lw)
        for i, y in enumerate(np.arange(eave + 6, 306, 4.1)):
            arc(y, 4 * (y - 175) / 135, '#6d2a21', k * .5, .42)
        for u in np.linspace(.06, .94, 17):
            for y in np.arange(eave + 6, 304, 8.2):
                if R.random() < .5: A.rect(X(x0 + (x1 - x0) * u + R.uniform(-2, 2)), Y(y + 3 * (y - 175) / 135 * math.sin(math.pi * u)), k * 3.2 * math.sin(math.pi * u) + k, k * 1.6, R.choice(['#dd7c58', '#8a3527', '#b95a3e', '#c9754f']), .55)
        for y in (208.5, 252): arc(y, 3.4 if y < 230 else 4.5, '#efe3cc', k * 2.3); arc(y + 4.5, 3.4 if y < 230 else 4.5, '#6a2a22', k * 3.4, .6); arc(y + 8, 3.4 if y < 230 else 4.5, '#efe3cc', k * 1.0, .8)
        arc(eave + 5, 1.5, '#e0805a', k * 3, .8)
        for (wx, wy, ww, wh) in wins:
            A.curve(q([(wx - ww, wy + wh), (wx - ww, wy + 3), (wx, wy - 3), (wx + ww, wy + 3), (wx + ww, wy + wh)]), '#5a251e', 1, close=True)
            A.curve(q([(wx - ww * .45, wy + wh - 1), (wx - ww * .45, wy + 3), (wx, wy), (wx + ww * .5, wy + 3), (wx + ww * .5, wy + wh - 1)]), '#e9d3a2', 1, close=True)
        for u in (.16, .34, .55, .72, .88):
            for y in (178, 187): A.rect(X(x0 + (x1 - x0) * u), Y(y + R.uniform(-1, 1)), k * 1.9, k * 3.4, BD)
        for u, y in ((.52, 229), (.8, 262)): A.rect(X(x0 + (x1 - x0) * u), Y(y), k * 1.8, k * 7, BD)
        # the cone of slate
        l, r = x0 - 3, x1 + 2
        cone = [(l, eave + 2), (l + 13, eave - 12), (apex - 3, 44), (apex, 36), (apex + 3, 44), (r - 14, eave - 12), (r, eave + 2)] + [(r + (l - r) * u, eave + 2 - 4 * math.sin(math.pi * u)) for u in (.15, .3, .5, .7, .85)]
        A.grad(q(cone), [(0, '#4c5358'), (.35, '#667075'), (.62, '#87908f'), (.85, '#a5aba4'), (1, '#7d8583')], (X(l), 0), (X(r), 0))
        for i in range(130):
            t = R.random() ** .6; y = 46 + (eave - 50) * t; hw0 = (apex - l - 9) * t; hw1 = (r - apex - 9) * t; u = R.uniform(-.92, .92); x = apex + (hw1 if u > 0 else hw0) * u
            A.line(X(x), Y(y), X(x + 3.2), Y(y + .4), R.choice(['#3f474c', '#b9beb6', '#59646a']), k * .7, .5)
        A.line(X(apex), Y(38), X(apex), Y(13), '#4a4a44', k * 1.0); A.c.drawCircle(X(apex), Y(24), k * 1.9, A.P('#c79a3a'))
        dx, dy = dormer; A.poly(q([(dx - 4, dy + 7), (dx - 4, dy + 1), (dx, dy - 4), (dx + 4, dy + 1), (dx + 4, dy + 7)]), '#343b40'); A.poly(q([(dx - 5, dy + 1.5), (dx, dy - 5), (dx + 5, dy + 1.5)]), '#a7ada6', 1, w=k)
    # middle part
    A.grad(q([(206, 168), (288, 168), (288, 309), (206, 309)]), [(0, '#8c3728'), (.2, '#a8432e'), (.75, B0), (1, '#923a2a')], (X(206), 0), (X(288), 0))
    gab = [(209, 168), (209, 141), (212, 141), (212, 145), (223, 145), (223, 122), (227, 122), (227, 126), (238, 126), (238, 102), (241, 102), (241, 107), (252, 107), (252, 102), (256, 102), (256, 126), (266, 126), (266, 121), (270, 121), (270, 145), (281, 145), (281, 140), (285, 140), (285, 168)]
    A.grad(q(gab), [(0, B2), (.4, B1), (1, '#c9603f')], (X(209), 0), (X(285), 0)); A.poly(q(gab), BD, .8, w=k * .8)
    for x in (209, 223, 238, 252, 266, 281): A.rect(X(x), Y(102 if x in (238, 252) else 122 if x in (223, 266) else 141), k * 3.4, k * (66 if x in (238, 252) else 46 if x in (223, 266) else 27), '#7a2e24')
    def niche(x, y, w, h, c='#e6cf9f'):
        A.curve(q([(x - w, y + h), (x - w, y + w), (x, y - w * .6), (x + w, y + w), (x + w, y + h)]), '#5b241d', 1, close=True)
        A.curve(q([(x - w * .55, y + h - .6), (x - w * .55, y + w), (x, y + .2), (x + w * .6, y + w), (x + w * .6, y + h - .6)]), c, 1, close=True)
    for x, y, h in ((218, 150, 14), (232.5, 141, 23), (247, 141, 23), (261.5, 141, 23), (276, 150, 14), (247, 119, 17)): niche(x, y, 3.8, h)
    for x, y in ((247, 113.5), (232.5, 133.5), (261.5, 133.5)): A.c.drawCircle(X(x), Y(y), k * 3.1, A.P('#5b241d')); A.c.drawCircle(X(x), Y(y), k * 2, A.P('#b8d2de'))
    A.rect(X(207), Y(166), k * 80, k * 2.4, '#efe3cc')
    for i in range(6):
        x = 218.5 + i * 11.4
        niche(x, 179, 4, 17); niche(x, 203, 2.6, 6, '#8c3527'); niche(x, 225, 3.3, 14); niche(x, 242, 3, 6.5, '#3a1b1a')
    A.rect(X(207), Y(212), k * 80, k * 2.2, '#efe3cc'); A.rect(X(207), Y(215), k * 80, k * 4.5, '#6a2a22', .7)
    for i in range(17): A.c.drawCircle(X(210 + i * 4.6), Y(217.3), k * 1.1, A.P('#d98a5d'))
    A.rect(X(207), Y(254), k * 80, k * 2.2, '#efe3cc'); A.rect(X(207), Y(263), k * 80, k * 4.4, '#d98a5d', .8)
    for i in range(26): A.rect(X(208.5 + i * 3.02), Y(263.6), k * 1.2, k * 3.2, '#7a2e24')
    # the gate
    arch = lambda w, top: [(247 - w, 309)] + [(247 - w * math.cos(t), 292 - (292 - top) * math.sin(t)) for t in np.linspace(0, math.pi, 15)] + [(247 + w, 309)]
    A.poly(q(arch(27, 270)), '#7a2e24'); A.poly(q(arch(23.5, 274)), '#241d22'); A.poly(q([(233, 309), (236, 296), (258, 296), (261, 309)]), '#cbb98e'); A.poly(q([(236, 296), (239, 285), (255, 285), (258, 296)]), '#8fb0bd')
    tower(122, 208, 124, 207, 179, 163, (165, 145), ((148, 170, 4, 17), (191, 172, 4, 14)))
    tower(285, 379, 286, 377, 318.5, 163, (325, 145), ((331, 170, 4.4, 18), (300, 174, 2.4, 9)))
    A.poly(q([(208, 168), (214, 168), (212, 309), (207, 309)]), BD, .35); A.poly(q([(280, 168), (288, 168), (288, 309), (276, 309)]), BD, .30)
    # lawn and way
    A.poly(q([(96, 307), (412, 307), (420, 325), (88, 325)]), '#9db06a'); A.poly(q([(226, 307), (268, 307), (292, 326), (202, 326)]), '#d9c79b')
    for i in range(60): x = R.uniform(92, 416); A.line(X(x), Y(R.uniform(309, 325)), X(x + 4), Y(309 + R.uniform(0, 14)), '#7f9a55', k * .7, .35)


def folder():
    A = Art(1160, 1590, '#f4ead3')
    A.rect(0, 0, 74, 1590, '#2f6f66'); A.rect(74, 0, 5, 1590, '#1f4d47', .6)          # the cloth spine
    # a coloured drawing on the cover, sky first
    A.grad([(130, 250), (1110, 250), (1110, 1310), (130, 1310)], [(0, '#8fc0d8'), (.6, '#cfe2df'), (1, '#f3e7cc')], (0, 250), (0, 1250))
    for i in range(26):
        x = R.uniform(150, 1040); y = R.uniform(280, 640); A.line(x, y, x + R.uniform(60, 200), y - R.uniform(0, 12), '#ffffff', R.uniform(8, 20), .28)
    A.c.save(); A.c.clipRect(skia.Rect.MakeXYWH(130, 250, 980, 1040)); holstentor(A, 620, 1232, 3.02); A.c.restore()
    A.rect(130, 250, 980, 1040, '#2f4b52', .85, 5)
    A.text('Lübeck', 150, 200, 250, 'Caveat.ttf', '#1d3b4d')
    A.text('until Sunday 27 December', 150, 1425, 104, 'Caveat.ttf', '#1d3b4d')
    A.line(150, 1455, 800, 1449, '#a8432e', 7, .9)
    # rubber band across the corner
    A.line(985, -10, 1170, 210, '#7d1f1a', 20, .35); A.line(980, -10, 1170, 200, '#c93a2a', 17)
    A.save('folder.png')


def form():
    """the first of the forms: boxes to be filled in, half of them filled"""
    A = Art(1050, 1480, '#fbf8ef')
    A.rect(0, 0, 1050, 118, '#d8e4e6'); A.text('Bewerbungsbogen', 60, 84, 70, 'Overlock-Bold.ttf', '#27404c')
    y = 160
    for r in range(16):
        x = 60; n = (1, 2, 3, 2)[r % 4]; w = (930 - 20 * (n - 1)) / n
        for c in range(n):
            A.rect(x, y, w, 62, '#5d7f8c', 1, 3); A.rect(x + 8, y + 7, 90, 7, '#8aa2ab')
            if r < 9:
                p = [(x + 24 + i * 15, y + 44 - R.uniform(0, 18)) for i in range(int(R.uniform(8, w / 15 - 3)))]; A.curve(p, '#1f3f86', .9, w=4)
            x += w + 20
        y += 82
    A.save('form.png')


# ------------------------------------------------------------------ Bergen, Tuesday 10:00
def screen():
    """three people before the gables of Bryggen"""
    A = Art(1240, 780)
    A.grad([(0, 0), (1240, 0), (1240, 780), (0, 780)], [(0, '#9fb9c6'), (.35, '#cfd8d6'), (1, '#dfe0d6')], (0, 0), (0, 420))
    # the hill behind, with its wood and white houses
    hill = [(0, 250), (120, 190), (300, 120), (470, 92), (640, 118), (820, 80), (980, 130), (1120, 170), (1240, 160), (1240, 460), (0, 460)]
    A.curve(hill, '#5e7a5e', 1, close=True)
    for i in range(240):
        x = R.uniform(0, 1240); t = np.interp(x, [h[0] for h in hill[:9]], [h[1] for h in hill[:9]]); y = t + R.uniform(6, 230)
        A.c.drawOval(skia.Rect.MakeXYWH(x, y, R.uniform(14, 34), R.uniform(10, 24)), A.P(R.choice(['#48654d', '#6f8b62', '#54715a', '#7f966a']), .8))
    for i in range(26):
        x = R.uniform(20, 1200); y = R.uniform(205, 300); A.rect(x, y, 26, 20, '#f0ece0'); A.poly([(x - 3, y), (x + 13, y - 12), (x + 29, y)], '#a5493a')
    # the wharf: narrow wooden fronts, gable to the street, white frames
    x = -46; cs = ['#a53a2a', '#d9a13c', '#efe6d2', '#b1472f', '#8f3326', '#dfae4e', '#c2542f', '#efe3c8', '#a13c2c']
    for i, c in enumerate(cs):
        w = R.uniform(138, 156); base = 700; eave = 330 + R.uniform(-14, 14); peak = eave - w * .62
        A.poly([(x, base), (x, eave), (x + w / 2, peak), (x + w, eave), (x + w, base)], c)
        A.poly([(x, base), (x, eave), (x + w * .14, eave - w * .17), (x + w * .14, base)], '#3c1c18', .22)
        for u in np.arange(x + 8, x + w, 11): A.line(u, eave - (w / 2 - abs(u - x - w / 2)) * 1.15 + 6, u, base, '#2c1a16', 1.6, .22)
        d = '#f3ede0' if c != '#efe6d2' and c != '#efe3c8' else '#7c3a2a'
        A.poly([(x - 5, eave + 6), (x + w / 2, peak - 8), (x + w + 5, eave + 6)], d, 1, w=9, close=False)
        A.poly([(x - 7, eave - 2), (x + w / 2, peak - 18), (x + w + 7, eave - 2)], '#6a4438', 1, w=8, close=False)
        def win(wx, wy, ww, wh):
            A.rect(wx - 4, wy - 4, ww + 8, wh + 8, d); A.rect(wx, wy, ww, wh, '#2c3b44'); A.line(wx + ww / 2, wy, wx + ww / 2, wy + wh, d, 3); A.line(wx, wy + wh / 2, wx + ww, wy + wh / 2, d, 3)
        win(x + w / 2 - 12, peak + 44, 24, 32)
        for r in range(4):
            for q in range(3): win(x + 18 + q * (w - 36 - 24) / 2, eave + 26 + r * 88, 24, 46)
        x += w + 1
    A.rect(0, 690, 1240, 90, '#8f8a80')
    A.rect(0, 0, 1240, 780, '#dfe7e6', .16)          # the wall stands a little back
    def person(cx, top, s, skin, hair, cloth, kind):
        q = lambda pts: [(cx + a * s, top + b * s) for a, b in pts]
        sk, sd, li = skin
        # shoulders and what they wear
        A.curve(q([(-150, 420), (-146, 300), (-118, 246), (-60, 222), (-30, 206), (30, 206), (60, 222), (120, 246), (150, 304), (156, 420)]), cloth[0], 1, close=True)
        A.curve(q([(-150, 420), (-146, 300), (-118, 246), (-78, 232), (-86, 300), (-80, 420)]), cloth[1], .75, close=True)
        for a in (-52, 20, 76): A.curve(q([(a, 260), (a + 8, 320), (a - 6, 400)]), cloth[1], .5, w=5 * s)
        if kind == 1: A.poly(q([(-44, 216), (0, 292), (44, 216)]), '#f2ede2'); A.poly(q([(-46, 212), (-66, 240), (-14, 306), (0, 290)]), cloth[1]); A.poly(q([(46, 212), (66, 240), (14, 306), (0, 290)]), cloth[1])
        if kind == 2: A.curve(q([(-52, 222), (-40, 196), (0, 206), (40, 196), (52, 222), (20, 244), (-20, 244)]), cloth[2], 1, close=True)
        if kind == 0: A.curve(q([(-46, 224), (-20, 246), (0, 250), (20, 246), (46, 224)]), cloth[1], .9, w=9 * s)
        # neck, hair behind, head
        if kind == 0: A.curve(q([(-78, 60), (-86, 130), (-74, 186), (-40, 196), (40, 196), (74, 186), (86, 130), (78, 60), (40, 6), (0, -4), (-40, 6)]), hair[0], 1, close=True)
        if kind == 2: A.c.drawOval(skia.Rect.MakeXYWH(cx - 34 * s, top - 40 * s, 68 * s, 56 * s), A.P(hair[0])); A.curve(q([(-20, -26), (0, -34), (20, -24)]), hair[1], .8, w=5 * s)
        A.poly(q([(-30, 150), (30, 150), (36, 226), (0, 244), (-36, 226)]) if kind != 2 else q([(-28, 150), (28, 150), (32, 204), (-32, 204)]), sd)
        head = [(-58, 60), (-60, 100), (-52, 140), (-30, 172), (0, 184), (30, 172), (52, 140), (60, 100), (58, 60), (36, 22), (0, 12), (-36, 22)]
        A.curve(q(head), sk, 1, close=True)
        A.curve(q([(-58, 60), (-60, 100), (-52, 140), (-30, 172), (-6, 183), (-24, 150), (-34, 110), (-34, 60), (-30, 24)]), sd, .55, close=True)
        A.curve(q([(14, 40), (38, 60), (40, 104), (26, 120), (10, 100)]), li, .55, close=True)
        for e in (-1, 1): A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 60 - 7) * s, top + 86 * s, 14 * s, 28 * s), A.P(sd))
        for e in (-1, 1):       # sockets, eyes, brows: few marks, since they are small later
            A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 24 - 16) * s, top + 80 * s, 32 * s, 22 * s), A.P(sd, .45))
            A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 24 - 7.5) * s, top + 85 * s, 15 * s, 14 * s), A.P('#2b2320'))
            A.c.drawCircle(cx + (e * 24 + 3) * s, top + 89 * s, 2.6 * s, A.P('#f4efe6'))
            A.curve(q([(e * 11, 76), (e * 24, 70), (e * 38, 75)]), hair[2], .95, w=6.5 * s)
        A.curve(q([(6, 96), (11, 120), (6, 128), (-6, 127)]), sd, 1, w=6 * s)
        A.curve(q([(-22, 144), (-10, 152), (2, 154), (14, 151), (24, 143)]), '#8c3b34', 1, w=7 * s)
        A.curve(q([(-9, 163), (2, 165), (12, 162)]), sd, .8, w=4 * s)
        for e in (-1, 1): A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 34 - 13) * s, top + 116 * s, 26 * s, 18 * s), A.P('#d9705a', .28))
        if kind == 0:       # grey bob, glasses
            A.curve(q([(-62, 118), (-66, 60), (-40, 16), (0, 4), (42, 16), (66, 60), (62, 118), (54, 74), (34, 50), (2, 46), (-26, 58), (-50, 80)]), hair[0], 1, close=True)
            for a in range(-5, 6): A.curve(q([(a * 3 + 6, 8), (a * 9 + 4, 26), (a * 12, 56 + abs(a) * 5)]), hair[1], .8, w=3 * s)
            for e in (-1, 1): A.c.drawOval(skia.Rect.MakeXYWH(cx + (e * 24 - 18) * s, top + 79 * s, 36 * s, 27 * s), A.P('#27313a', 1, 4 * s))
            A.line(cx - 6 * s, top + 90 * s, cx + 6 * s, top + 90 * s, '#27313a', 4 * s)
        if kind == 1:       # beard, short hair
            A.curve(q([(-58, 92), (-55, 142), (-32, 180), (0, 194), (32, 180), (55, 142), (58, 92), (46, 124), (26, 136), (0, 138), (-26, 136), (-46, 124)]), hair[0], 1, close=True)
            A.curve(q([(-20, 147), (0, 154), (22, 146)]), '#7c2f2a', 1, w=8 * s)
            for a in range(-5, 6): A.curve(q([(a * 9, 140), (a * 8, 160), (a * 6, 178)]), hair[1], .6, w=2.6 * s)
            A.curve(q([(-60, 84), (-64, 44), (-40, 6), (6, -4), (48, 8), (64, 46), (60, 84), (50, 52), (20, 40), (-20, 44), (-48, 56)]), hair[0], 1, close=True)
            for a in range(-4, 6): A.curve(q([(a * 6 - 8, 4), (a * 9, 20), (a * 11 + 6, 42)]), hair[1], .7, w=3 * s)
        if kind == 2:       # dark hair, tied up
            A.curve(q([(-61, 92), (-64, 48), (-38, 8), (0, 0), (40, 8), (64, 48), (61, 92), (52, 60), (22, 34), (-6, 34), (-44, 58)]), hair[0], 1, close=True)
            for a in range(-4, 5): A.curve(q([(a * 13, 48 - abs(a) * 2 + 4), (a * 9, 22), (a * 4, 0)]), hair[1], .6, w=2.6 * s)
            for e in (-1, 1): A.c.drawCircle(cx + e * 61 * s, top + 121 * s, 4.5 * s, A.P('#e7b23c'))
    person(236, 322, 1.10, ('#e9b795', '#c4866a', '#f6d3b4'), ('#b9b6b2', '#dedbd4', '#77716c'), ('#d29a2c', '#a87420'), 0)
    person(1010, 306, 1.12, ('#b57850', '#8a5338', '#d19a6e'), ('#2c211f', '#5b4238', '#241a18'), ('#3f7a63', '#2a5848', '#e8dcc4'), 2)
    person(622, 268, 1.24, ('#e3a983', '#ba7756', '#f3cba8'), ('#8a4a26', '#b86f3c', '#6e3a20'), ('#27476a', '#1a3350'), 1)
    A.save('screen.png')


# ------------------------------------------------------------------ the bath, a print with a white edge
def bath():
    A = Art(1320, 944, '#fbf9f3')
    A.c.save(); A.c.clipRect(skia.Rect.MakeXYWH(56, 56, 1208, 832))
    X = lambda x: 56 + x * 2.416; Y = lambda y: 56 + (y - 32) * 2.44
    q = lambda p: [(X(a), Y(b)) for a, b in p]
    A.grad(q([(0, 30), (500, 30), (500, 180), (0, 180)]), [(0, '#4f8fc4'), (.6, '#9cc8df'), (1, '#e6e8d8')], (0, Y(32)), (0, Y(155)))
    for (x, y, w, h) in ((300, 60, 90, 16), (355, 50, 70, 20), (410, 66, 90, 14), (280, 92, 120, 9), (60, 46, 80, 14), (130, 54, 60, 12), (430, 100, 80, 8)):
        pts = [(X(x + w * u + R.uniform(-3, 3)), Y(y - h * math.sin(math.pi * u) * R.uniform(.7, 1.3))) for u in np.linspace(0, 1, 9)] + [(X(x + w * u), Y(y + 3)) for u in (.9, .5, .1)]
        A.curve(pts, '#fbf6ea', .92, close=True); A.curve([(X(x + 6), Y(y + 2)), (X(x + w * .5), Y(y)), (X(x + w - 8), Y(y + 2.4))], '#aebfd0', .8, w=9)
    # the terraced building beside the harbour
    for i in range(9):
        x0 = 64 + i * 13.5; top = 62 + i * 8.6; A.rect(X(x0), Y(top), 2.416 * 14, 2.44 * (160 - top), R.choice(['#8d98a0', '#a3aba9', '#7e8c97']))
        for y in np.arange(top + 3, 146, 7.4): A.rect(X(x0 + 1), Y(y), 2.416 * 11.5, 7, '#46565f'); A.rect(X(x0), Y(y + 3.6), 2.416 * 14, 3.4, '#d9d5c6')
    for i in range(7):
        x0 = 186 + i * 10; top = 104 - i * 6; A.poly(q([(x0, top), (x0 + 10, top - 6), (x0 + 10, 160), (x0, 160)]), R.choice(['#9fb4be', '#b8c6c9', '#8ba4b2']))
        for y in np.arange(top + 4, 148, 7.4): A.rect(X(x0 + 1.5), Y(y), 2.416 * 7, 6, '#54707f')
    for x, h in ((290, 30), (413, 32), (456, 22), (479, 28)):
        for d in (-3, 3): A.line(X(x + d), Y(152), X(x + d * .6), Y(152 - h), '#5b6f80', 5)
        A.line(X(x - 7), Y(152 - h * .55), X(x + 7), Y(152 - h * .55), '#5b6f80', 5); A.line(X(x), Y(152 - h), X(x + 4), Y(152 - h - 7), '#5b6f80', 4)
    A.rect(X(255), Y(152), 2.416 * 250, 2.44 * 26, '#4d7f9b')
    for i in range(30): x = R.uniform(258, 495); A.line(X(x), Y(R.uniform(155, 172)), X(x + 9), Y(R.uniform(155, 172)), '#8db9cb', 3, .5)
    # houses along the quay
    for x, w, h, c in ((0, 26, 20, '#3d4a50'), (28, 24, 24, '#c9b48c'), (54, 26, 18, '#3c5866'), (84, 46, 26, '#a8713f'), (132, 30, 22, '#c98f4e'), (164, 18, 26, '#e8e2d2'), (214, 40, 18, '#a8713f')):
        A.rect(X(x), Y(172 - h), 2.416 * w, 2.44 * h, c); A.poly(q([(x - 2, 172 - h), (x + w / 2, 166 - h - 6), (x + w + 2, 172 - h)]), '#5a5048'); A.rect(X(x + w * .3), Y(172 - h * .7), 14, 26, '#2c3a42')
    A.poly(q([(0, 200), (180, 178), (256, 160), (256, 172), (120, 212), (0, 246)]), '#b8ab90'); A.poly(q([(0, 232), (120, 208), (180, 192), (112, 232), (0, 276)]), '#2d3c46')
    # decks of bleached wood, the water between them
    A.poly(q([(0, 276), (112, 232), (120, 206), (256, 172), (318, 174), (500, 190), (500, 400), (0, 400)]), '#ded3bd')
    vp = (290, 168)
    for t in np.linspace(-1, 1, 44):
        for side in (0, 1):
            pass
    pool = [(258, 182), (320, 182), (500, 404), (0, 404), (0, 376)]
    for i in range(24):
        u = i / 23; A.line(X(256 - 2 * u), Y(174 + 8 * u), X(-6), Y(278 + 92 * u), '#a99a82', 2.6, .8)
        A.line(X(320 + 3 * u), Y(180), X(506), Y(404 - 200 * u), '#a99a82', 2.6, .8)
    A.grad(q(pool), [(0, '#7fb0c6'), (.35, '#2f6c8a'), (1, '#12374d')], (0, Y(182)), (0, Y(400)))
    A.poly(q([(0, 366), (258, 180), (258, 186), (22, 404), (0, 404)]), '#7e6d58'); A.poly(q([(320, 180), (506, 392), (506, 408), (480, 404), (320, 186)]), '#6d5e4c')
    A.poly(q([(216, 206), (257, 190), (257, 246), (240, 240), (226, 222)]), '#a9c3cc', .55)
    for i in range(60):
        y = 190 + 200 * R.random() ** 1.3; hw = (y - 180) * .82 + 26; x = 289 + R.uniform(-1, 1) * hw * .95; A.line(X(x), Y(y), X(x + (y - 170) * .16), Y(y + .4), R.choice(['#5d97b1', '#a9cddb', '#1d4a63']), 2 + (y - 180) * .03, .6)
    # the red and white tower of the lifeguard and its mirror image
    bands = [(122, 137, '#d63a2a'), (137, 151, '#f7f2e6'), (151, 165, '#d63a2a'), (165, 180, '#f7f2e6'), (180, 196, '#d63a2a')]
    for a, b, c in bands:
        f = lambda y: (y - 122) / 74 * 3.4
        A.poly(q([(182 - f(a), a), (209 + f(a), a), (209 + f(b), b), (182 - f(b), b)]), c); A.poly(q([(182 - f(a), a), (190 - f(a), a), (189 - f(b), b), (182 - f(b), b)]), '#5a1512' if c != '#f7f2e6' else '#9fb0bb', .35)
    A.rect(X(193), Y(174), 14, 11, '#22323b'); A.line(X(195), Y(122), X(195), Y(74), '#e8e8e2', 4)
    for a, b, c in ((222, 236, '#e5dccb'), (236, 250, '#b23a2e'), (250, 264, '#d5d3c8'), (264, 278, '#a5362b')): A.poly(q([(186, a), (212, a), (212, b), (187, b)]), c, .72)
    for x, y in ((198, 200), (354, 200), (329, 180)):
        for d in (0, 7): A.curve(q([(x + d - 4, y + 20), (x + d - 4, y + 3), (x + d, y), (x + d + 3, y + 3), (x + d + 3, y + 14)]), '#e9edec', 1, w=4)
    for i in range(12): t = i / 11; x = 372 + 128 * t; y = 176 + 74 * t; h = 10 + 22 * t; A.line(X(x), Y(y), X(x), Y(y - h * .8), '#5e6b70', 3 + 2 * t)
    A.line(X(372), Y(168), X(500), Y(224), '#5e6b70', 5)
    A.c.restore(); A.save('bath.png')


# ------------------------------------------------------------------ the footbridge for Malmö
def bridge():
    A = Art(1470, 990, '#f6f1e3')
    ink, red, blu = '#28465a', '#b8452f', '#6fa6bf'
    # elevation
    y0 = 420
    arc = lambda x: y0 - 118 * (1 - ((x - 735) / 560) ** 2)
    xs = np.linspace(175, 1295, 41)
    A.curve([(60, 520), (150, 512), (200, 540), (330, 596), (520, 612), (735, 616), (960, 610), (1140, 592), (1270, 540), (1330, 512), (1420, 520), (1420, 640), (60, 640)], '#cdb98e', .8, close=True)
    A.poly([(236, 548), (1236, 548), (1140, 592), (960, 610), (735, 616), (520, 612), (330, 596)], blu, .75)
    for i in range(16): x = R.uniform(290, 1150); y = R.uniform(556, 596); A.line(x, y, x + 46, y, '#e8f2f2', 4, .8)
    A.poly([(x, arc(x)) for x in xs] + [(x, arc(x) + 26 + 34 * abs((x - 735) / 560) ** 2) for x in xs[::-1]], red, .92)
    A.poly([(x, arc(x)) for x in xs], '#5a1c14', 1, w=5, close=False)
    A.poly([(x, arc(x) - 46) for x in xs], ink, 1, w=6, close=False)
    for x in np.linspace(175, 1295, 57): A.line(x, arc(x), x, arc(x) - 46, ink, 2.6)
    for x in (175, 1295): A.poly([(x - 40, y0 - 8), (x + 40, y0 - 8), (x + 54, 560), (x - 54, 560)], '#a9a598'); A.poly([(x - 40, y0 - 8), (x + 40, y0 - 8), (x + 54, 560), (x - 54, 560)], ink, 1, w=4)
    for x, c in ((560, '#c98a2c'), (596, ink), (900, red)):      # people for the scale
        y = arc(x); A.c.drawCircle(x, y - 74, 9, A.P(c)); A.curve([(x - 9, y - 40), (x - 8, y - 62), (x + 8, y - 62), (x + 9, y - 38)], c, 1, close=True); A.line(x - 4, y - 40, x - 9, y - 2, ink, 6); A.line(x + 4, y - 40, x + 10, y - 2, ink, 6)
    for x, h in ((92, 230), (1388, 260), (1330, 150)):       # winter trees
        def br(px, py, a, l, w):
            if l < 14: return
            qx, qy = px + l * math.cos(a), py - l * math.sin(a); A.line(px, py, qx, qy, '#5d5a44', w, .9)
            for _ in range(3): br(qx, qy, a + R.uniform(-.65, .65), l * R.uniform(.58, .76), w * .62)
        br(x, 520, 1.57, h * .32, 8)
    A.line(175, 690, 1295, 690, ink, 3)
    for x in (175, 735, 1295): A.line(x, 676, x, 704, ink, 4); A.line(x - 9, 699, x + 9, 681, ink, 4)
    pass
    # section and plan below
    A.poly([(120, 830), (360, 830), (344, 852), (240, 880), (136, 852)], red, .9); A.line(126, 830, 126, 770, ink, 5); A.line(354, 830, 354, 770, ink, 5); A.line(118, 768, 136, 768, ink, 7); A.line(344, 768, 362, 768, ink, 7)
    A.poly([(470, 800), (1360, 780), (1360, 852), (470, 872)], '#e2c7a4'); A.poly([(470, 800), (1360, 780), (1360, 852), (470, 872)], ink, 1, w=4)
    for x in np.linspace(480, 1350, 58): A.line(x, 800 - (x - 470) * .0225, x, 872 - (x - 470) * .0225, '#a9835a', 2.4)
    A.text('Footbridge, Malmö', 80, 130, 84, 'ArchitectsDaughter-Regular.ttf', ink)
    A.rect(24, 24, 1422, 942, ink, .9, 4)
    A.save('bridge.png')


# ------------------------------------------------------------------ the schoolyard for Hamburg, half done
def sketch():
    A = Art(1500, 1050, '#f3eedd')
    g = '#2b2f38'
    for i in range(14): x = R.uniform(0, 1500); A.curve([(x, 0), (x + R.uniform(-40, 40), 500), (x + R.uniform(-80, 80), 1050)], '#ffffff', .25, w=R.uniform(20, 80))
    # what shows through: the survey below the tracing paper
    for x in range(0, 1500, 125): A.line(x, 0, x, 1050, '#8fb3c2', 2, .35)
    for y in range(0, 1050, 125): A.line(0, y, 1500, y, '#8fb3c2', 2, .35)
    # the school, an L, hatched along its inside
    b = [(120, 110), (980, 110), (980, 330), (400, 330), (400, 760), (120, 760)]
    A.poly(b, '#c9c0ad', .8)
    for i in range(6): A.hand(*b[i], *b[(i + 1) % 6], g, 9, .95)
    for i in range(6): A.hand(*b[i], *b[(i + 1) % 6], g, 4, .6, 3, 18)
    for x in np.arange(130, 980, 17): A.hand(x, 112, x - 0 + 34, 146, g, 2.6, .55, .6, 3)
    for y in np.arange(170, 750, 17): A.hand(122, y, 156, y - 34, g, 2.6, .55, .6, 3)
    # the play mound in contour lines, the winding water runnel, the court
    for k in range(5):
        r = 150 - k * 28; A.curve([(690 + r * 1.35 * (1 + R.normal(0, .025)) * math.cos(t), 560 + r * (1 + R.normal(0, .025)) * math.sin(t)) for t in np.linspace(0, 5.9, 15)], g, .85, w=4, close=True)
    A.curve([(690 + 200 * math.cos(t), 560 + 148 * math.sin(t)) for t in np.linspace(0, 5.9, 15)], '#a9bf7c', .40, close=True)
    way = [(420, 860), (560, 800), (700, 780), (860, 720), (960, 600), (1010, 470), (1120, 390)]
    A.curve(way, '#6fa9c4', .75, w=26); A.curve([(x, y - 14) for x, y in way], g, .8, w=4); A.curve([(x + 4, y + 16) for x, y in way], g, .8, w=4)
    # trees as she draws them: a circle that never quite closes, branches out of the middle
    def tree(x, y, r, done=1.):
        A.curve([(x + r * (1 + R.normal(0, .035)) * math.cos(t), y + r * (1 + R.normal(0, .035)) * math.sin(t)) for t in np.linspace(.2, .2 + 6.5 * done, 18)], g, .9, w=5)
        if done > .9:
            A.c.drawCircle(x, y, r * .97, A.P('#8fae5f', .45))
            for t in np.linspace(0, 6.28, 10)[:-1] + R.uniform(0, 1): e = (x + r * .84 * math.cos(t), y + r * .84 * math.sin(t)); m = (x + r * .45 * math.cos(t), y + r * .45 * math.sin(t)); A.line(x, y, *e, g, 3, .75); A.line(*m, x + r * .8 * math.cos(t + .3), y + r * .8 * math.sin(t + .3), g, 2.4, .7)
        A.c.drawCircle(x, y, 6, A.P(g))
    for x, y, r in ((500, 440, 66), (600, 900, 74), (480, 660, 50), (840, 890, 60), (900, 440, 58), (250, 880, 82), (1060, 210, 60)): tree(x, y, r)
    # the right side is only begun
    for x, y, r in ((1190, 560, 70), (1290, 730, 66), (1130, 860, 60)): tree(x, y, r, .62)
    A.hand(1040, 120, 1420, 120, g, 3, .45, 1, 30); A.hand(1420, 120, 1420, 980, g, 3, .45, 1, 30); A.hand(1420, 980, 120, 980, g, 3, .45, 1, 30)
    for d in (0, 22): A.hand(1180, 180 + d, 1400, 300 + d, g, 2.6, .4)
    A.curve([(1120, 390), (1230, 330), (1330, 250)], g, .35, w=3)
    for i in range(6): A.rect(430 + i * 44, 360, 26, 26, g, .7, 4)
    A.text('Schulhof', 150, 1030, 96, 'ArchitectsDaughter-Regular.ttf', g, .9)
    for x, y in ((20, 14), (1330, 14)): A.rect(x, y, 150, 46, '#e6cf7a', .85)
    A.save('sketch.png')


# ------------------------------------------------------------------ the three letters
def letters():
    ink = '#3c4650'
    # an envelope from the back, slit open along its top, the sheet half out
    A = Art(1230, 630, '#e9dfc8')
    A.poly([(0, 0), (1230, 0), (1230, 150), (0, 128)], '#fbf8f0'); A.text('Atelier Loop', 80, 76, 60, 'Belleza-Regular.ttf', '#7a3a2c')
    for i in range(2): A.line(620, 44 + i * 34, 1130, 46 + i * 34, ink, 7, .55)
    pts = [(0, 132)] + [(x, 146 + R.uniform(-13, 13)) for x in range(40, 1230, 34)] + [(1230, 146)]
    A.poly(pts + [(1230, 630), (0, 630)], '#e6d6b4'); A.poly(pts, '#fffaf0', 1, w=7, close=False); A.poly([(x, y - 9) for x, y in pts], '#5c4a38', .35, w=7, close=False)
    A.poly([(0, 150), (0, 630), (520, 400)], '#d8c6a0'); A.poly([(1230, 150), (1230, 630), (710, 400)], '#dccaa5'); A.poly([(0, 630), (1230, 630), (660, 372), (570, 372)], '#efe2c6'); A.poly([(0, 630), (570, 372), (660, 372), (1230, 630)], '#a08c68', .8, w=4, close=False)
    A.save('letter0.png')
    # a letter, twice folded
    A = Art(1230, 630, '#faf7ef')
    A.poly([(0, 0), (1230, 0), (1230, 205), (0, 210)], '#ffffff'); A.poly([(0, 210), (1230, 205), (1230, 415), (0, 420)], '#ece7da'); A.line(0, 210, 1230, 205, '#b9b09c', 6); A.line(0, 420, 1230, 415, '#b9b09c', 6)
    A.rect(70, 54, 60, 60, '#3c6f8c'); A.text('Rand', 150, 110, 78, 'Belleza-Regular.ttf', '#24424f')
    for r in range(9):
        y = 180 + r * 42; x = 70
        while x < 1080 - (r == 8) * 700: w = R.uniform(30, 120); A.line(x, y, x + w, y, ink, 9, .62); x += w + 24
    A.save('letter1.png')
    # a window envelope from the front
    A = Art(1230, 630, '#f1ead9')
    A.rect(110, 250, 480, 210, '#8c8372', .8, 5); A.rect(112, 252, 476, 206, '#fbf9f2')
    for i in range(4): A.line(140, 290 + i * 44, 140 + (300, 380, 260, 340)[i], 290 + i * 44, ink, 9, .7)
    A.rect(960, 60, 200, 236, '#fdfbf4'); A.grad([(976, 76), (1144, 76), (1144, 280), (976, 280)], [(0, '#6fa4bd'), (.6, '#cfe0dc'), (1, '#3f7f6d')], (0, 76), (0, 280)); A.curve([(980, 236), (1040, 190), (1080, 214), (1142, 170), (1142, 278), (980, 278)], '#2f6456', 1, close=True)
    for i in range(5): A.curve([(720 + j * 40, 110 + i * 30 + 9 * math.sin(j * 1.1)) for j in range(11)], '#33404a', .7, w=5)
    A.c.drawCircle(830, 170, 82, A.P('#33404a', .7, 6)); A.c.drawCircle(830, 170, 58, A.P('#33404a', .7, 4))
    pts = [(1230 - 0, 0)] + [(x, 12 + R.uniform(-10, 12)) for x in range(1200, 0, -36)] + [(0, 6)]
    A.poly(pts + [(0, -5), (1230, -5)], '#6d5c48', .8)
    A.save('letter2.png')


# ------------------------------------------------------------------ the card from Esbjerg
def men():
    """Mennesket ved Havet: the shapes and the shade from the photograph, drawn in four tones; dune and marram before them"""
    import cv2
    ph = cv2.imread(os.path.join(HERE, '..', '..', 'photos', '10-men.jpg'))
    k = 4
    g = cv2.resize(cv2.cvtColor(ph, cv2.COLOR_BGR2Lab)[..., 0], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    b = cv2.resize(ph, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    white = (b.min(-1) > 95) & (np.arange(b.shape[0])[:, None] < 246 * k); white = cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7)))
    A = Art(1600, 1120, '#fbf8f0')
    A.save('men.png')
    im = cv2.imread(os.path.join(OUT, 'men.png'))[..., :3].astype(np.float32) / 255
    y, x = np.mgrid[0:1120, 0:1600].astype(np.float32)
    sx, sy = (x - 50) / 1500 * 360 + 75, (y - 50) / 1020 * 245 + 62
    def tone(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (5, 3, 1)], np.float32)
    v = np.clip((y - 50) / 700, 0, 1)[..., None]
    pic = tone('#2f7fb8') * (1 - v) + tone('#bfdfe4') * v
    r = np.random.default_rng(4)
    M = cv2.remap(white.astype(np.float32), sx * k, sy * k, cv2.INTER_LINEAR); G = cv2.remap(cv2.GaussianBlur(g, (0, 0), 3), sx * k, sy * k, cv2.INTER_LINEAR)
    t = np.digitize(G, [165, 200, 225])
    fig = np.array([tone(c) for c in ('#7f98b8', '#b3c4d6', '#e4e6e2', '#fffdf4')])[t]
    pic = np.where((M > .5)[..., None], fig, pic)
    inside = (x > 50) & (x < 1550) & (y > 50) & (y < 1070)
    im = np.where(inside[..., None], pic, im)
    cv2.imwrite(os.path.join(OUT, 'men.png'), (im * 255).astype(np.uint8))
    img = skia.Image.open(os.path.join(OUT, 'men.png'))
    A.c.drawImage(img, 0, 0); A.c.save(); A.c.clipRect(skia.Rect.MakeXYWH(50, 50, 1500, 1020))
    A.curve([(40, 820), (200, 800), (420, 806), (760, 796), (1100, 800), (1400, 812), (1560, 840), (1560, 1100), (40, 1100)], '#dcc88f', 1, close=True)
    A.curve([(40, 930), (300, 890), (700, 930), (1000, 900), (1560, 960), (1560, 1100), (40, 1100)], '#c9ad72', 1, close=True)
    for i in range(420):       # marram: stiff blades in bunches, all bent by the west wind
        cx = 60 + (i % 21) * 73 + R.uniform(-26, 26); by = 1080 - (i % 3) * 60 + R.uniform(-20, 20); h = R.uniform(120, 300) * (1 - .2 * (i % 3)); l = R.normal(.32, .22) * h
        A.curve([(cx, by), (cx + l * .3, by - h * .6), (cx + l, by - h * .93)], R.choice(['#7d8c4a', '#a7a457', '#5f7440', '#c9b768', '#d9c98a']), 1, w=R.uniform(4, 8))
    for i in range(9):
        cx = R.uniform(100, 1480); A.curve([(cx, 1060), (cx + 30, 860), (cx + 66, 740)], '#c9b46c', 1, w=5); A.curve([(cx + 60, 755), (cx + 72, 715), (cx + 80, 680)], '#e6d79c', 1, w=13)
    A.c.restore(); A.save('men.png')


# ------------------------------------------------------------------ her notes, open where Ribe stands
def notes():
    A = Art(1600, 1130, '#fbf6e8'); ink = '#1f3f66'
    for x0 in (0, 800):
        for i in range(17): A.line(x0 + 60, 150 + i * 58, x0 + 740, 150 + i * 58, '#b9cfd6', 2.4, .8)
    A.grad([(700, 0), (900, 0), (900, 1130), (700, 1130)], [(0, '#fbf6e8'), (.5, '#c9bfa6'), (1, '#fbf6e8')], (700, 0), (900, 0))
    t = lambda q, x, y, s, c=ink: A.text(q, x, y, s, 'Caveat.ttf', c)
    t('Marsk, Ribe', 70, 140, 128, '#b8402c')
    for i, q in enumerate(('Wetlands,', 'two days at home.')): t(q, 74, 258 + i * 116, 104)
    t('Read this one twice.', 74, 510, 104); A.line(74, 530, 690, 524, '#b8402c', 7); A.line(80, 544, 640, 540, '#b8402c', 4)
    t('until 18 January', 74, 670, 88)
    # what she drew under it: the creek, the dike, the tower
    A.curve([(90, 1040), (250, 1000), (330, 930), (240, 870), (420, 830), (560, 820)], '#5f9fc0', .8, w=20)
    A.curve([(70, 830), (300, 800), (520, 806), (730, 790)], ink, .9, w=5); A.poly([(560, 800), (560, 700), (596, 700), (596, 800)], '#b8553c', .9); A.poly([(616, 800), (616, 724), (632, 684), (648, 724), (648, 800)], '#8a7a6c', .9)
    for i in range(7): A.poly([(450 + i * 14 + (i > 6) * 90, 800), (450 + i * 14, 780), (457 + i * 14, 770), (464 + i * 14, 780), (464 + i * 14, 800)], '#c4553a', .9)
    for i in range(40): x = R.uniform(80, 700); y = R.uniform(860, 1070); A.line(x, y, x - 6, y - R.uniform(14, 34), '#8a9a52', 4, .8)
    t('Blau Grün Partner', 870, 140, 112, '#b8402c')
    for i, q in enumerate(('Rain gardens.', 'Same tram as now.')): t(q, 874, 258 + i * 116, 104)
    t('Kystnær', 870, 610, 112, '#b8402c'); t('Tuesday, 10:00', 874, 726, 104); t('Three people.', 874, 842, 104)
    A.save('notes.png')


# ------------------------------------------------------------------ Bremen: the tram beside a rain garden, a water-colour of her street
def tram():
    A = Art(1500, 1060, '#fbf7ec'); A.c.save(); A.c.clipRect(skia.Rect.MakeXYWH(50, 50, 1400, 960))
    A.grad([(0, 0), (1500, 0), (1500, 700), (0, 700)], [(0, '#86b9d6'), (.6, '#cfe3e2'), (1, '#f6ead0')], (0, 0), (0, 560))
    # the old houses of the quarter: narrow, white and cream, with steps up to the door
    x = 20
    for i, c in enumerate(('#efe3c8', '#f4efe2', '#d9b98c', '#f1e6cf', '#c98f73', '#f5f0e4', '#e3cfa4')):
        w = R.uniform(196, 226); top = R.uniform(150, 200)
        A.rect(x, top, w, 520, c); A.poly([(x - 6, top), (x + 26, top - 92), (x + w - 26, top - 92), (x + w + 6, top)], R.choice(['#5a5458', '#a8523c', '#6b5550'])); A.rect(x + w / 2 - 26, top - 74, 52, 62, '#f7f2e6'); A.rect(x + w / 2 - 16, top - 60, 32, 42, '#3f5563')
        A.rect(x, top, w, 13, '#ffffff', .9); A.rect(x, top + 160, w, 9, '#ffffff', .7)
        for r in range(3):
            for q in range(3):
                wx = x + 20 + q * (w - 40 - 38) / 2; wy = top + 36 + r * 150
                A.rect(wx - 6, wy - 7, 50, 106, '#ffffff'); A.rect(wx, wy, 38, 92, '#46606e'); A.line(wx + 19, wy, wx + 19, wy + 92, '#ffffff', 4); A.line(wx, wy + 32, wx + 38, wy + 32, '#ffffff', 4)
        x += w + 3
    A.rect(0, 610, 1500, 80, '#cfc6b4')
    # the tram, low-floor, four parts
    x0, x1, y0, y1 = 150, 1330, 372, 618
    A.rect(x0 + 10, y1 + 4, x1 - x0 - 20, 24, '#4a4648', .5)
    A.curve([(x0, y1), (x0, y1), (x0, y1 - 50), (x0 + 4, y0 + 110), (x0 + 58, y0 + 16), (x0 + 110, y0), (x1 - 110, y0), (x1 - 58, y0 + 16), (x1 - 4, y0 + 110), (x1, y1 - 50), (x1, y1), (x1, y1)], '#f6f3ea', 1, close=True)
    A.rect(x0 + 110, y0 - 4, x1 - x0 - 220, 14, '#59626a'); A.rect(x0 + 120, y1 - 60, x1 - x0 - 150, 5, '#c9c5ba'); A.curve([(x0, y1), (x0, y1), (x0, y1 - 50), (x0 + 4, y0 + 110), (x0 + 58, y0 + 16), (x0 + 118, y0), (x0 + 96, y0 + 90), (x0 + 88, y1), (x0 + 88, y1)], '#d0342a', 1, close=True)
    A.poly([(x0 + 14, y0 + 132), (x0 + 62, y0 + 30), (x0 + 96, y0 + 30), (x0 + 84, y0 + 140)], '#27343e'); A.poly([(x1 - 14, y0 + 132), (x1 - 62, y0 + 30), (x1 - 96, y0 + 30), (x1 - 84, y0 + 140)], '#27343e')
    A.rect(x0 + 112, y0 + 34, x1 - x0 - 224, 104, '#2c3c48')
    for q in range(4):
        jx = x0 + 112 + (q + .5) * (x1 - x0 - 224) / 4; A.rect(jx - 44, y0 + 30, 88, 200, '#e9e5da'); A.rect(jx - 38, y0 + 36, 36, 186, '#33454f'); A.rect(jx + 2, y0 + 36, 36, 186, '#33454f'); A.rect(jx - 44, y1 - 24, 88, 8, '#f2c230')
    for q in (1, 2, 3): jx = x0 + 112 + q * (x1 - x0 - 224) / 4; A.rect(jx - 11, y0 + 4, 22, 238, '#5c5a5c')
    for q in range(26): wx = x0 + 126 + q * 36.5; A.line(wx, y0 + 40, wx + 14, y0 + 132, '#6d8b9a', 5, .45)
    for q in range(5):
        cx = (240, 470, 740, 1010, 1240)[q]
        for d in (-26, 26): A.c.drawCircle(cx + d, y1 - 2, 17, A.P('#2a2a2c'))
    A.rect(x0 + 330, y0 - 18, 200, 20, '#b9b6ac'); A.rect(x0 + 700, y0 - 18, 180, 20, '#b9b6ac'); A.poly([(720, y0 - 16), (770, y0 - 66), (700, y0 - 112)], '#4a4a4c', 1, w=6, close=False); A.line(0, 256, 1500, 262, '#4a4a4c', 3.5)
    A.line(0, 634, 1500, 634, '#6a625c', 6); A.line(0, 652, 1500, 652, '#6a625c', 6)
    # the rain garden before it: a shallow bed that holds water, irises, rushes, stones, a kerb with gaps
    A.poly([(0, 690), (1500, 690), (1500, 1060), (0, 1060)], '#9c8f6c'); A.curve([(40, 800), (260, 742), (700, 730), (1150, 742), (1440, 800), (1400, 930), (1000, 985), (420, 985), (90, 920)], '#6f8f55', 1, close=True)
    A.curve([(300, 860), (520, 812), (840, 808), (1090, 836), (1130, 890), (860, 930), (520, 926), (320, 900)], '#7db4cc', 1, close=True)
    for i in range(9): a = R.uniform(340, 1000); A.line(a, R.uniform(836, 910), a + R.uniform(40, 120), R.uniform(836, 910) * 0 + 830 + i * 9, '#e6f1f0', 5, .55)
    for i in range(12): A.rect(i * 128 - 10, 676, 108, 24, '#ddd5c4'); A.rect(i * 128 - 10, 694, 108, 8, '#8d8472', .7)
    for i in range(330):
        t_ = R.uniform(0, 6.28); cx, cy = 720 + 640 * math.cos(t_) * R.uniform(.72, 1.02), 866 + 124 * math.sin(t_) * R.uniform(.72, 1.02); h = R.uniform(50, 150) * (.7 + .5 * (cy - 740) / 250); l = R.normal(0, .18) * h
        A.curve([(cx, cy), (cx + l * .4, cy - h * .6), (cx + l, cy - h)], R.choice(['#4f7a45', '#7fa04e', '#3f6a4a', '#a8b45c', '#c9b05e']), 1, w=R.uniform(4, 8))
        if i % 9 == 0: A.c.drawOval(skia.Rect.MakeXYWH(cx + l - 15, cy - h - 16, 30, 24), A.P(R.choice(['#5b62b4', '#e6c233', '#7a52a4']))); A.c.drawOval(skia.Rect.MakeXYWH(cx + l - 6, cy - h - 12, 12, 26), A.P('#f3e6a8'))
        if i % 13 == 0: A.line(cx + l, cy - h, cx + l, cy - h - 34, '#6a4428', 14)
    for i in range(26): t_ = R.uniform(0, 6.28); a, b, z = 720 + 430 * math.cos(t_), 868 + 70 * math.sin(t_), R.uniform(12, 30); A.c.drawOval(skia.Rect.MakeXYWH(a, b, z * 1.6, z), A.P(R.choice(['#b9b2a4', '#8f8b84', '#d8cfbc'])))
    A.c.restore(); A.save('tram.png')


# ------------------------------------------------------------------ the table: six planks of larch that have stood outside
def wood():
    import cv2
    r = np.random.default_rng(14); W, H, n = 3000, 740, 6; h = H / n
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = [(.90, .76, .57), (.87, .72, .53), (.92, .79, .61), (.86, .71, .52), (.91, .77, .58), (.88, .73, .55)]
    im = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        m = (y >= i * h) & (y < (i + 1) * h)
        yy = (y - i * h) / h; wob = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=160, sigmaY=14); wob /= wob.std()
        u = yy * r.uniform(5, 9) + .55 * wob + i * 3
        kn = [(r.uniform(0, W), r.uniform(.25, .75), r.uniform(.45, .9)) for _ in range(4)]        # knots push the grain aside
        dark = np.zeros_like(x)
        for (kx, ky, ks) in kn:
            q = np.hypot((x - kx) / 46, (yy - ky) / .15) / ks; u += 1.6 * np.exp(-q ** 2 / 2.2) * np.sign(yy - ky + 1e-6) * (1 - np.exp(-q)); dark = np.maximum(dark, np.clip(1.25 - q * 1.6, 0, 1))
        g = .5 + .5 * np.sin(u * 6.283); g = g ** 2.2
        f = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=.9); f /= f.std()
        c = np.array(base[i], np.float32)[None, None] * (1 - .10 * g[..., None] + .028 * f[..., None])
        c = c * (1 - .30 * dark[..., None] * np.array([.8, 1, 1.15], np.float32))
        e = np.minimum(yy, 1 - yy) * h
        c = c * (1 - .72 * np.clip(1 - e / 3.2, 0, 1))[..., None] * (1 + .10 * np.exp(-((e - 7) / 3) ** 2))[..., None]
        im = np.where(m[..., None], c, im)
        for kx in (620, 2350):
            q = np.hypot(x - kx - 8 * (i % 2), (yy - .5) * h - (r.uniform(-20, 20))); im = np.where((q < 6.5)[..., None], np.array([.33, .31, .32], np.float32), im); im = np.where(((q >= 6.5) & (q < 9))[..., None], im * .75, im)
    cv2.imwrite(os.path.join(OUT, 'wood.png'), (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (folder, form, screen, bath, bridge, sketch, letters, men, notes, tram, wood): f()
