"""Three small ones, plain masses only (skia, px=1), side by side as studies.jpg.

THERE   Two seconds: I sit at a blackjack table, the dealer has dealt and waits for me.
        Hardest word: the dark casino of every stock library. Answer: no casino at all. One lamp; out of the dark come only
        two cuffs, two hands, and the question, as if the dealer had said it. The cloth is the only colour in the room.
ABOVE   Two seconds: two people bend over one hand; the table is a map of the game.
        Hardest word: a flat lay, things sorted at right angles. Answer: the round of the table is the composition, seen by the lamp.
HAND    Two seconds: we practise for a evening at our own kitchen table, on a cloth that came out of a tube.
        Hardest word: cosy mock-up with mug. Answer: the cloth still curls, snow light, two hands disagree over two cards.
"""
import math, sys, numpy as np, skia
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from world import font
W, H = 390, 844
def C(h, a=1): h = h.lstrip('#'); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), int(a * 255))
class Cam:
    def __init__(s, h, back, pitch, f, cy=422): s.h, s.b, s.p, s.f, s.cy = h, back, math.radians(pitch), f, cy
    def __call__(s, x, y, z=0):
        dy, dz = y + s.b, z - s.h; c, n = math.cos(s.p), math.sin(s.p)
        d = dy * c - dz * n; u = dy * n + dz * c
        return 195 + s.f * x / d, s.cy - s.f * u / d
class Pic:
    def __init__(s, cam, bg): s.s = skia.Surface(W, H); s.c = s.s.getCanvas(); s.c.clear(C(bg)); s.cam = cam
    def poly(s, pts, col, z=0, a=1, stroke=0, flat=False, soft=0):
        p = skia.Path(); q = pts if flat else [s.cam(*(tuple(t) + ((z,) if len(t) == 2 else ()))) for t in pts]
        b = skia.PathBuilder(); b.moveTo(*q[0]); [b.lineTo(*t) for t in q[1:]]
        if not stroke or len(q) > 2 and stroke > 0 and pts[0] == pts[-1]: b.close()
        k = skia.Paint(Color=C(col, a), AntiAlias=True)
        if stroke: k.setStyle(skia.Paint.kStroke_Style); k.setStrokeWidth(stroke)
        if soft: k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, soft))
        s.c.drawPath(b.detach(), k)
    def ring(s, x, y, r, col, z=0, ry=None, **k): s.poly([(x + r * math.cos(t), y + (ry or r) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], col, z, **k)
    def box(s, x, y, w, d, h, turn, top, side, a=1):
        c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn)); q = [(x + u * c - v * n, y + u * n + v * c) for u, v in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))]
        for i in (2, 1, 3, 0): p, r = q[i], q[(i + 1) % 4]; s.poly([(*p, 0), (*r, 0), (*r, h), (*p, h)], side, a=a)
        s.poly(q, top, h, a=a)
    def card(s, x, y, t, col='#fffdf4', w=6.35, d=8.89, z=.1, mark=None, ink='#c8202c'):
        c, n = math.cos(math.radians(t)), math.sin(math.radians(t)); at = lambda u, v: (x + u * c - v * n, y + u * n + v * c)
        s.poly([at(u + .4, v - .5) for u, v in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))], '#000000', a=.35, soft=3)
        s.poly([at(u, v) for u, v in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))], col, z)
        if mark: X, Y = s.cam(*at(-w * .33, d * .32), z); s.text(mark, X, Y + 6, 19, ink, 'middle')
    def text(s, t, x, y, size, col, al='left', fam=('Young Serif', 400), turn=0):
        f = skia.Font(skia.Typeface.MakeFromFile(font(*fam)), size); w = f.measureText(t)
        s.c.save(); s.c.translate(x, y); s.c.rotate(turn); s.c.drawString(t, -w / 2 if al == 'middle' else 0, 0, f, skia.Paint(Color=C(col), AntiAlias=True)); s.c.restore()
    def arc(s, t, cx, cy, r, size, col, fam=('Young Serif', 400), track=1.0):
        f = skia.Font(skia.Typeface.MakeFromFile(font(*fam)), 100); ws = [f.measureText(ch) * size / 100 * track for ch in t]; a = -sum(ws) / 2 / r
        for ch, w in zip(t, ws):
            m = a + w / 2 / r; a += w / r; q = []
            path = f.getPath(f.textToGlyphs(ch)[0])
            if path is None: continue
            o = skia.PathBuilder()
            for verb, pts in path:
                pp = [s.cam(cx + (r + p.y() * size / 100) * math.sin(m) + (p.x() - f.measureText(ch) / 2) * size / 100 * math.cos(m), cy - (r + p.y() * size / 100) * math.cos(m) + (p.x() - f.measureText(ch) / 2) * size / 100 * math.sin(m)) for p in pts]
                if verb == skia.Path.kMove_Verb: o.moveTo(*pp[0])
                elif verb == skia.Path.kLine_Verb: o.lineTo(*pp[1])
                elif verb in (skia.Path.kQuad_Verb, skia.Path.kConic_Verb): o.quadTo(*pp[1], *pp[2])
                elif verb == skia.Path.kCubic_Verb: o.cubicTo(*pp[1], *pp[2], *pp[3])
                elif verb == skia.Path.kClose_Verb: o.close()
            s.c.drawPath(o.detach(), skia.Paint(Color=C(col), AntiAlias=True))
    def arm(s, a, b, w, sleeve, cuff, skin='#d79a74', fingers=5, spread=.35, point=False):
        """flat arm on the screen from a (cut) to b (wrist)"""
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]])
        q = lambda *p: [tuple(t) for t in p]
        s.poly(q(a + n * w * .7, b + n * w * .42, b - n * w * .42, a - n * w * .7), sleeve, flat=True)
        s.poly(q(b + n * w * .45, b + d * w * .22 + n * w * .43, b + d * w * .22 - n * w * .43, b - n * w * .45), cuff, flat=True)
        p = b + d * w * .2; s.poly(q(p + n * w * .3, p + d * w * .75 + n * w * .42, p + d * w * .9, p + d * w * .75 - n * w * .42, p - n * w * .3), skin, flat=True)
        for i in range(4):
            t = (i - 1.5) * spread * .6; v = d * math.cos(t) + n * math.sin(t); g = p + d * w * .7 + n * w * (i - 1.5) * .22
            l = w * (.75 if not point or i == 1 else .25); s.poly(q(g, g + v * l), skin, flat=True, stroke=w * .2)
        s.poly(q(p + d * w * .2 - n * w * .3, p + d * w * .75 - n * w * .75), skin, flat=True, stroke=w * .22)
LINE = ('Sixteen against a king.', 'What does the book say?')
MOVES = ('SURRENDER', 'STAND', 'HIT', 'DOUBLE', 'SPLIT')
def table(p, cloth, gold, cream, rail, R=66, cy=66, wall=None):
    ar = lambda r, a0=-90, a1=90: [(r * math.sin(math.radians(t)), cy - r * math.cos(math.radians(t))) for t in np.linspace(a0, a1, 90)]
    p.poly(ar(R + 13), '#120c0c', a=.5, soft=8); p.poly(ar(R + 12), rail); p.poly(ar(R + 9, -80, 80), wall or gold, stroke=3, a=.35); p.poly(ar(R), cloth)
    return ar
def there():
    p = Pic(Cam(44, 16, 53, 610), '#170f12'); g, k = '#e9b64c', '#f6e6c4'
    table(p, '#b3202b', g, k, '#4a2318', R=48, cy=46)
    p.box(0, 53, 24, 11, 1, 0, '#1d1517', '#120c0e')
    for i, c in enumerate(('#f0e6d2', '#c9252d', '#e8a91d', '#1f6b4f', '#20262e')): p.box(-8.6 + i * 4.3, 53, 3.7, 9, 3, 0, c, c)
    p.box(-20, 47, 7.5, 9.5, 9, 12, '#dbe7e4', '#e9f3ef', a=.35); p.box(20, 48, 10, 22, 9, 30, '#2a1d20', '#150e10'); p.card(16.5, 40, 30, '#2a4a86', w=8.8, d=6)
    p.arm((120, 60), (112, 172), 34, '#0f0b0d', '#fff8ea'); p.arm((262, 60), (272, 172), 34, '#0f0b0d', '#fff8ea')
    p.card(3.8, 34, 0, '#2a4a86'); p.card(-3.8, 34, 0, mark='K')
    p.arc('By the Book', 0, 58, 34, 4.2, g); p.arc('BLACKJACK PAYS 3 TO 2', 0, 58, 38, 2.3, k); p.arc('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s', 0, 58, 40.6, 1.25, k); p.arc('INSURANCE PAYS 2 TO 1', 0, 58, 43, 1.5, g)
    p.card(-3.4, 10.0, 4, mark='10', ink='#1a1a1e'); p.card(3.2, 9.6, -5, mark='6', z=.2)
    for i, m in enumerate(MOVES):
        a = math.radians((i - 2) * 9.4); x, y = 30 * math.sin(a), 31 - 30 * math.cos(a); p.ring(x, y, 2.2, '#8d1520'); p.ring(x, y, 2.2, g, stroke=1.5); X, Y = p.cam(x, y); p.text(m, X, Y + 4, 9, k, 'middle')
    p.text(LINE[0], 24, 88, 29, k); p.text(LINE[1], 24, 122, 29, k)
    p.arm((330, 900), (276, 790), 74, '#31506e', '#e6ddc9', point=True); p.poly([(20, 720), (100, 700), (122, 800), (40, 826)], '#23563f', flat=True); p.arm((440, 700), (376, 690), 44, '#c98a34', '#c98a34')
    return p
def above():
    p = Pic(Cam(300, 18, 89.9, 2850, 740), '#5a3a26'); g, k = '#f0c255', '#f4ead2'
    table(p, '#1d3f8f', g, k, '#3a1e14', R=62, cy=52)
    p.poly([(-30, 46), (30, 46), (30, 90), (-30, 90)], '#1a1416'); p.arm((90, -30), (118, 122), 40, '#0f0b0d', '#fff8ea'); p.arm((300, -30), (272, 122), 40, '#0f0b0d', '#fff8ea'); p.box(0, 42, 19, 8, .3, 0, '#151417', '#151417')
    for i, c in enumerate(('#f0e6d2', '#c9252d', '#e8a91d', '#1f6b4f')): p.box(-6.4 + i * 4.3, 42, 3.7, 7, .4, 0, c, c)
    p.card(-3.6, 30, 0, mark='K'); p.card(3.6, 30, 0, '#a32030'); p.box(13, 36, 9, 14, .5, 20, '#23191b', '#23191b'); p.box(-13, 38, 7, 9.5, .5, 0, '#a9c1d6', '#a9c1d6')
    p.arc('By the Book', 0, 52, 29, 3, g); p.arc('BLACKJACK PAYS 3 TO 2', 0, 52, 33, 1.7, k); p.arc('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s', 0, 52, 35.2, .95, k)
    p.card(-3, 10, 4, mark='10', ink='#1a1a1e'); p.card(3, 9.4, -5, mark='6')
    for i, m in enumerate(MOVES): a = math.radians((i - 2) * 7.3); x, y = 52 * math.sin(a), 53 - 52 * math.cos(a); p.ring(x, y, 2.5, '#15306f'); p.ring(x, y, 2.5, g, stroke=1.5); X, Y = p.cam(x, y); p.text(m, X, Y + 4, 9, k, 'middle')
    p.text(LINE[0], 30, 72, 27, k); p.text(LINE[1], 30, 104, 27, k); p.arm((330, 880), (262, 690), 66, '#d9822b', '#f3e8d0', point=True); p.arm((20, 900), (64, 730), 66, '#6f8f5a', '#f3e8d0')
    return p
def hand():
    p = Pic(Cam(33, 20, 52, 560), '#e8dcc4'); g, k = '#f3d27a', '#fbf3dd'
    for i in range(-8, 9): p.poly([(i * 9, -30), (i * 9 + 8.6, -30), (i * 9 + 8.6, 120), (i * 9, 120)], '#c99a63' if i % 2 else '#d2a670')
    p.poly([(-90, 74), (90, 74), (90, 220), (-90, 220)], '#dfe9ee'); p.poly([(-26, -4), (26, -6), (24, 50), (-25, 52)], '#0f6b57'); p.poly([(-25, 52), (24, 50), (24, 54), (-25, 56)], '#d8cfae')
    p.arc('By the Book', 0, 62, 34, 3.4, g); p.arc('BLACKJACK PAYS 3 TO 2', 0, 62, 38, 2.2, k); p.card(-4, 38, 0, mark='K'); p.card(4, 38, 0, '#a32030')
    p.card(-3.4, 11, 6, w=8, d=11, mark='10', ink='#1a1a1e'); p.card(3.6, 10, -5, w=8, d=11, mark='6')
    p.text(LINE[0], 24, 90, 29, '#23312e'); p.text(LINE[1], 24, 124, 29, '#23312e'); p.arm((60, 900), (120, 720), 100, '#b5462f', '#b5462f'); p.arm((440, 640), (330, 590), 84, '#e9e2d2', '#e9e2d2', point=True)
    for i, m in enumerate(MOVES): X, Y = p.cam((i - 2) * 6, 1.2); p.ring((i - 2) * 6, 1.2, 2.3, '#0b5444'); p.text(m, X, Y + 4, 9, k, 'middle')
    return p
if __name__ == '__main__':
    out = skia.Surface(W * 3 + 80, H + 40); c = out.getCanvas(); c.clear(C('#ffffff'))
    for i, f in enumerate((there, above, hand)): c.drawImage(f().s.makeImageSnapshot(), 20 + i * (W + 20), 20)
    out.makeImageSnapshot().save(sys.argv[1], skia.kJPEG)
