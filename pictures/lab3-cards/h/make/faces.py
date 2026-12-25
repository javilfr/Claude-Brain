"""Everything that is printed: cards, their back, the cloth, chips, the sign, the book, the leaf that counts the days. skia; one unit = one centimetre."""
import math, os, re, sys, numpy as np, skia
from PIL import Image
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from world import font
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'tex'); REF = os.path.join(HERE, 'data')
RED, DEEP, GOLD, CREAM, INK = '#8f1226', '#8c121f', '#e6b04a', '#f7e8c8', '#1b1a22'
def C(h, a=1): h = h.lstrip('#'); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a * 255))
def fill(h, a=1): return skia.Paint(Color=C(h, a), AntiAlias=True)
def pen(h, w, a=1, cap=skia.Paint.kRound_Cap): p = fill(h, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def fnt(size, fam='Besley', wt=800, it=False): f = skia.Font(skia.Typeface.MakeFromFile(font(fam, wt, it)), size); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); return f
class Page:
    """w x h centimetres, `d` pixels to one; y down from the upper edge"""
    def __init__(s, w, h, d, ground=None): s.w, s.h, s.d = w, h, d; s.s = skia.Surface(round(w * d), round(h * d)); s.c = s.s.getCanvas(); s.c.clear(C(ground) if ground else 0); s.c.scale(d, d)
    def save(s, n): s.s.makeImageSnapshot().save(f'{T}/{n}.png', skia.kPNG); return n
    def text(s, t, x, y, size, col, al='middle', track=0, **k):
        f = fnt(100, **k); g = f.textToGlyphs(t); ws = [w * size / 100 + track for w in f.getWidths(g)]; W = sum(ws) - track; X = x - (W / 2 if al == 'middle' else 0)
        f.setSize(100); s.c.save(); s.c.translate(X, y); s.c.scale(size / 100, size / 100); at = 0
        for ch, w in zip(t, ws): s.c.drawString(ch, at * 100 / size, 0, f, fill(col)); at += w
        s.c.restore(); return W
    def arc(s, t, cx, cy, r, size, col, track=0, paint=None, dx=0, dy=0, **k):
        f = fnt(100, **k); ws = [f.measureText(ch) * size / 100 + track for ch in t]; a = -(sum(ws) - track) / 2 / r
        for ch, w in zip(t, ws):
            m = a + (w - track) / 2 / r; a += w / r; s.c.save(); s.c.translate(cx + r * math.sin(m) + dx, cy + r * math.cos(m) + dy); s.c.rotate(-math.degrees(m)); s.c.scale(size / 100, size / 100)
            s.c.drawString(ch, -f.measureText(ch) / 2, 0, f, paint or fill(col)); s.c.restore()
        return a
def pip(kind, x, y, h):
    """the four signs, h high, their middle at x, y"""
    d = {'D': 'M0 -50 C12 -28 24 -12 38 0 C24 12 12 28 0 50 C-12 28 -24 12 -38 0 C-24 -12 -12 -28 0 -50Z',
         'S': 'M0 -50 C10 -26 44 -10 44 16 C44 34 18 40 7 22 C8 36 12 44 20 50 L-20 50 C-12 44 -8 36 -7 22 C-18 40 -44 34 -44 16 C-44 -10 -10 -26 0 -50Z',
         'H': 'M0 50 C-10 26 -44 4 -44 -24 C-44 -50 -10 -54 0 -26 C10 -54 44 -50 44 -24 C44 4 10 26 0 50Z',
         'C': 'M7 14 C10 34 14 44 22 50 L-22 50 C-14 44 -10 34 -7 14 C-20 34 -46 26 -46 5 C-46 -14 -26 -20 -14 -13 C-26 -26 -20 -50 0 -50 C20 -50 26 -26 14 -13 C26 -20 46 -14 46 5 C46 26 20 34 7 14Z'}[kind]
    b = skia.PathBuilder()
    for op, t in re.findall('([MCLZ])([^MCLZ]*)', d):
        q = [float(u) * h / 100 + (x, y)[i % 2] for i, u in enumerate(t.split())]
        if op == 'M': b.moveTo(*q)
        for i in range(0, len(q), 6 if op == 'C' else 2): (b.cubicTo(*q[i:i + 6]) if op == 'C' else b.lineTo(*q[i:i + 2]) if op == 'L' else None)
        if op == 'Z': b.close()
    return b.detach()
RD, BK = '#c01a27', '#0c0b11'
def index(p, t, kind):
    """the corner index, large as on casino cards, twice, the second upside down"""
    col = RD if kind in 'DH' else BK
    for u in (0, 1):
        c = p.c; c.save()
        if u: c.translate(6.35, 8.89); c.rotate(180)
        c.save(); c.translate(.66, 1.3); c.scale(.80 if t != '10' else .70, 1); p.text(t, 0, 0, 1.36, col, wt=700, track=-.06 if t == '10' else 0); c.restore(); c.drawPath(pip(kind, .66, 1.86, .78), fill(col)); c.restore()
def spots(n, t, kind):
    """a number card: the lower half of its signs stands upside down"""
    p = Page(6.35, 8.89, 150, '#fdfaf0'); col = RD if kind in 'DH' else BK; index(p, t, kind); L, R, M = 2.02, 4.33, 3.175
    P = {'6': [(x, y) for x in (L, R) for y in (1.6, 4.445, 7.29)], '10': [(x, y) for x in (L, R) for y in (1.6, 3.5, 5.39, 7.29)] + [(M, 2.55), (M, 6.34)]}[t]
    for x, y in P: p.c.save(); p.c.translate(x, y); p.c.rotate(180 if y > 4.5 else 0); p.c.drawPath(pip(kind, 0, 0, 1.32 if t == '10' else 1.5), fill(col)); p.c.restore()
    p.save(n)
def king():
    """the king of diamonds of the English pattern, after the drawing given away by Dmitry Fomin (CC0), in the inks of our deck, with our index"""
    s = open(f'{REF}/ep_king_of_diamonds.svg').read()
    for a, b in KING.items(): s = s.replace(a, b)
    p = Page(6.35, 8.89, 150, '#fdfaf0'); open(f'{T}/K.svg', 'w').write(s); d = skia.SVGDOM.MakeFromStream(skia.FILEStream.Make(f'{T}/K.svg')); c = p.c; k = 8.89 / 540 * 1.04; c.save(); c.clipRect(skia.Rect.MakeLTRB(1.0, .5, 5.35, 8.39)); c.translate(3.175 - 180 * k * 1.0, 4.445 - 270 * k); c.scale(k, k); d.render(c); c.restore(); c.drawRect(skia.Rect.MakeLTRB(1.0, .5, 5.35, 8.39), pen('#24459c', .05)); index(p, 'K', 'D'); p.save('K')
KING = {'#5555aa': '#24459c', '#ff5555': '#cc232d', '#ffff55': '#f2b62e', '#010000': '#0f0e14', '#000000': '#0f0e14', '#ffffff': '#fdfaf0'}
def back():
    """our own back: guilloche of two waves in blue, a rosette with an open book, the same from both ends"""
    p = Page(6.35, 8.89, 150, '#fdfaf0'); c = p.c; blue, deep, pale = '#1f4fa0', '#143372', '#f6f1e2'; rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(.38, .38, 5.97, 8.51), .22, .22)
    c.drawRRect(rr, fill(blue)); c.save(); c.clipRRect(rr, True)
    for k in range(-34, 64):
        for sg in (1, -1):
            q = skia.PathBuilder(); X = 3.175 + sg * (k * .26 - 3.9)
            for i in range(121): y = i / 120 * 8.89; x = X + sg * (y - 4.445) * .62 + .085 * math.sin(y * 9.2 + k * .9); (q.lineTo if i else q.moveTo)(x, y)
            c.drawPath(q.detach(), pen(pale, .025, .9))
    for i in range(-14, 15):
        for j in range(-20, 21): c.drawCircle(3.175 + i * .42 + (.21 if j % 2 else 0), 4.445 + j * .335, .04, fill(pale))
    c.restore(); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(.54, .54, 5.81, 8.35), .16, .16), pen(blue, .2)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(.62, .62, 5.73, 8.27), .12, .12), pen(pale, .04)); c.drawRRect(rr, pen(deep, .05))
    for R, n, a, col, w in ((1.72, 0, 0, blue, 0), (1.62, 24, .07, pale, .03), (1.5, 0, 0, deep, 0), (1.42, 0, 0, pale, .035)):
        if w == 0: c.drawCircle(3.175, 4.445, R, fill(col)); continue
        for ph in ((0, .5) if n else (0,)):
            q = skia.PathBuilder()
            for i in range(361): t = i / 360 * 2 * math.pi; r = R + a * math.cos(n * t + ph * 2 * math.pi); (q.lineTo if i else q.moveTo)(3.175 + r * math.cos(t), 4.445 + r * math.sin(t))
            c.drawPath(q.detach(), pen(col, w))
    for k in range(3, 14):
        q = skia.PathBuilder()
        for i in range(361): t = i / 360 * 2 * math.pi; r = 1.02 + .34 * math.cos(9 * t + k * math.pi / 5.5); (q.lineTo if i else q.moveTo)(3.175 + r * math.cos(t), 4.445 + r * math.sin(t))
        c.drawPath(q.detach(), pen(pale, .018, .9))
    c.drawCircle(3.175, 4.445, .72, fill(deep)); c.drawCircle(3.175, 4.445, .72, pen(pale, .04))
    for u in (0, 180): c.save(); c.translate(3.175, 4.445); c.rotate(u); c.drawPath(pip('S', 0, -.31, .58), fill(pale)); c.restore()       # two spades foot to foot, the same from both ends
    for y in (1.18, 7.71):
        for x in (1.1, 5.25): c.drawPath(pip('S' if y < 4 else 'D', x, y, .001), fill(pale))
    p.save('back')
CX, CY = 32.0, 60.0                                              # the middle of the half-round, in the cloth's own centimetres (x + 32, 60 from above = y 60 - y)
MOVES = ('SURRENDER', 'STAND', 'HIT', 'DOUBLE', 'SPLIT')
def em(p, n, x, y, h, col, turn=0):
    a = np.load(f'{T}/em_{n}.npy'); lum, al = a[..., 0], a[..., 1]; k = np.clip((lum - .32) * 9, 0, 1) * al; import cv2
    rim = np.clip(al - cv2.erode(al, np.ones((9, 9))), 0, 1); k = np.maximum(k, rim); r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
    im = np.dstack([np.full_like(k, r), np.full_like(k, g), np.full_like(k, b), k * 255]).astype(np.uint8); im = skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kRGBA_8888_ColorType)
    s = h / im.height(); p.c.save(); p.c.translate(x, y); p.c.rotate(turn); p.c.scale(s, s); p.c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.CubicResampler.Mitchell())); p.c.restore()
def chipmark(c, x, y, r, col, ground):
    c.drawCircle(x, y, r, fill(col)); c.drawCircle(x, y, r * .66, fill(ground)); c.drawCircle(x, y, r * .52, fill(col))
    for i in range(8): a = i * math.pi / 4 + .2; c.drawLine(x + r * .72 * math.cos(a), y + r * .72 * math.sin(a), x + r * .98 * math.cos(a), y + r * .98 * math.sin(a), pen(ground, r * .2, cap=skia.Paint.kButt_Cap))
def spot(p, i, state='rest'):
    """one move, printed in the cloth: a frame of two gold lines, the signal a player gives, its word"""
    c = p.c; a = math.radians((i - 2) * 5.62); r = 49.8; c.save(); c.translate(CX + r * math.sin(a), r * math.cos(a) + (60 - CY)); c.rotate(-math.degrees(a)); f = .48 if MOVES[i] == 'SPLIT' else 1
    g = {1: GOLD, .48: '#a8412f'}[f]; k = CREAM if f == 1 else '#c97a66'; b = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-2.24, -2.55, 2.24, 2.55), .62, .62); c.drawRRect(b, fill('#630c1b' if f == 1 else '#7c1024')); c.drawRRect(b, pen(g, .17)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-1.99, -2.3, 1.99, 2.3), .42, .42), pen(g, .05))
    q = type('Q', (), {})(); q.c = c; P = lambda *t, **kw: Page.text(q, *t, **kw)
    w = MOVES[i]; P(w, 0, 1.72, .465 if w == 'SURRENDER' else .70 if w == 'DOUBLE' else .78, k, fam='Besley', wt=800, track=0 if w == 'SURRENDER' else .03)
    if w == 'HIT': em(q, 'point', .12, -.72, 2.3, g, 0); [c.drawArc(skia.Rect.MakeXYWH(-.93 - e, -2.02 - e * .7, .9 + 2 * e, .9 + 2 * e), 195, 150, False, pen(g, .09)) for e in (.12, )]
    if w == 'STAND': em(q, 'flat', 0, -.62, 2.35, g, 74); [c.drawArc(skia.Rect.MakeXYWH(-1.5 + e, -2.15 - .0, 1.0, .62), 200, 140, False, pen(g, .08)) for e in (0, 1.0, 2.0)]
    if w == 'DOUBLE': chipmark(c, -.82, -.62, .76, g, '#630c1b'); chipmark(c, .82, -.62, .76, g, '#630c1b')
    if w == 'SURRENDER': chipmark(c, -.35, -1.3, .66, g, '#630c1b'); c.drawLine(-1.55, -.3, .75, -.3, pen(g, .14)); em(q, 'point', 1.0, .38, 1.7, g, -30)
    if w == 'SPLIT':
        for sx in (-1, 1): c.save(); c.translate(sx * .82, -.62); c.rotate(sx * 9); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-.6, -.84, .6, .84), .12, .12), fill(g)); c.drawPath(pip('S' if sx < 0 else 'H', 0, 0, .72), fill('#7c1024')); c.restore()
    c.restore()
def cloth():
    d = 60; p = Page(64, 68, d, RED); c = p.c; c.translate(0, 8)                       # y = -8 .. 60 of the page: table y 68 .. 0
    ring = lambda r, w, col, a=1: c.drawCircle(CX, 0, r, pen(col, w, a))
    ring(52.75, .16, GOLD); ring(53.05, .05, GOLD)
    k = dict(fam='Besley', wt=900, it=True)
    p.arc('By the Book', CX, 0, 21.3, 3.15, '#4a0711', dx=.09, dy=.11, track=.04, **k); p.arc('By the Book', CX, 0, 21.3, 3.15, GOLD, track=.04, **k)
    p.arc('BLACKJACK PAYS 3 TO 2', CX, 0, 25.15, 1.78, CREAM, track=.09, fam='Besley', wt=800)
    p.arc('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s', CX, 0, 27.1, .87, GOLD, track=.02, fam='Besley', wt=700)
    c.drawCircle(CX, 0, 29.1, pen('#630c1b', 2.0)); ring(28.05, .07, GOLD); ring(30.15, .07, GOLD); ring(30.32, .03, GOLD)
    p.arc('INSURANCE  PAYS  2  TO  1', CX, 0, 29.62, 1.28, CREAM, track=.13, fam='Besley', wt=800)
    for s in (-1, 1): a = s * .455; c.drawPath(pip('D', CX + 29.1 * math.sin(a), 29.1 * math.cos(a), .95), fill(GOLD))
    for j in (-2, -1, 0, 1, 2):                                                         # the bet: your box, and the neighbours' that run off the picture
        a = math.radians(j * 19); c.save(); c.translate(CX + 43.4 * math.sin(a), 43.4 * math.cos(a)); c.rotate(-math.degrees(a)); b = skia.Rect.MakeLTRB(-2.75, -2.75, 2.75, 2.75)
        c.drawRRect(skia.RRect.MakeRectXY(b, .5, .5), pen(CREAM, .15)); c.drawRRect(skia.RRect.MakeRectXY(b.makeInset(.28, .28), .32, .32), pen(CREAM, .045)); c.restore()
    for i in range(5): spot(p, i)
    p.save('cloth')
def sign():
    p = Page(8.6, 9.7, 130, '#f8efd9'); c = p.c; c.drawRect(skia.Rect.MakeLTRB(.2, .2, 8.4, 9.5), pen('#9c1826', .1)); c.drawRect(skia.Rect.MakeLTRB(.35, .35, 8.25, 9.35), pen('#9c1826', .03))
    p.text('6 decks.', 4.3, 1.55, 1.25, '#9c1826', wt=800)
    for i, t in enumerate(('Double any', 'first two cards,', 'also after a split.', 'Split to 4 hands,', 'aces once,', 'one card each.')): p.text(t, 4.3, 2.65 + i * .98 + (.12 if i > 2 else 0), .87, INK, wt=600)
    p.text('Late surrender.', 4.3, 8.72, .84, '#9c1826', wt=800); p.save('sign')
def coaster():
    p = Page(9, 9, 60, '#f4ead2'); c = p.c
    for r, w in ((4.2, .12), (3.95, .04), (3.1, .03)): c.drawCircle(4.5, 4.5, r, pen('#9c1826', w))
    for i in range(24): c.save(); c.translate(4.5, 4.5); c.rotate(i * 15); c.drawPath(pip('SDCH'[i % 4], 0, -3.52, .42), fill('#9c1826' if i % 2 else INK)); c.restore()
    p.save('coaster')
def leaf():
    p = Page(5.6, 6.6, 150, '#fbf4e2'); p.text('78', 2.8, 3.95, 3.7, '#b31b28', wt=800, track=-.05); p.text('days', 2.8, 5.02, 1.12, INK, wt=700); p.c.drawLine(1.0, 5.42, 4.6, 5.42, pen(INK, .025)); p.text('Friday 12 March', 2.8, 6.08, .58, INK, wt=700); p.save('leaf')
def book():
    p = Page(8.4, 12.4, 110, '#1d4a3c'); c = p.c; g = '#dcae55'
    for i, w in ((.55, .1), (.75, .035)): c.drawRect(skia.Rect.MakeLTRB(i, i, 8.4 - i, 12.4 - i), pen(g, w))
    p.text('THE', 4.2, 2.75, .95, g, wt=700, track=.22); p.text('BOOK', 4.2, 4.6, 1.72, g, wt=800, track=.05)
    c.drawPath(pip('S', 4.2, 7.25, 2.9), fill(g)); c.drawPath(pip('S', 4.2, 7.25, 2.35), pen('#1d4a3c', .05)); p.text('BASIC', 4.2, 10.1, .8, g, wt=700, track=.2); p.text('STRATEGY', 4.2, 11.05, .8, g, wt=700, track=.1); R = np.random.default_rng(9)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, .16, 12.4), fill('#123227')); c.drawLine(.30, 0, .30, 12.4, pen('#143a2e', .07)); worn, board = '#5f8a72', '#c3a876'                    # thumbed: the groove at the spine, rubbed edges, corners down to the board
    for i in range(420):
        t = R.random(); e = R.integers(0, 3); d = abs(R.normal(0, .07)); x, y = ((8.4 * t, d) if e == 0 else (8.4 * t, 12.4 - d) if e == 1 else (8.4 - d, 12.4 * t)); n = R.uniform(.05, .3); c.drawLine(x - (n if e < 2 else 0), y - (n if e == 2 else 0), x + (n if e < 2 else 0), y + (n if e == 2 else 0), pen(worn, R.uniform(.02, .06), R.uniform(.3, .8)))
    for (x, y, s) in ((8.4, 0, .62), (8.4, 12.4, .85)):
        for i in range(90): a, r = R.uniform(0, 6.28), abs(R.normal(0, s * .5)); c.drawCircle(x + r * math.cos(a), y + r * math.sin(a), R.uniform(.03, .14), fill(board if r < s * .42 else worn, .85))
    for i in range(46): x, y, a = R.uniform(1, 8), R.uniform(1, 12), R.normal(-.5, .35); n = R.uniform(.15, .8); c.drawLine(x, y, x + n * math.cos(a), y + n * math.sin(a), pen(worn, .018, R.uniform(.15, .45)))
    c.drawArc(skia.Rect.MakeXYWH(5.0, 7.6, 3.0, 3.0), 200, 250, False, pen('#0f2f25', .09, .45)); p.save('book')
CHIPS = {'blue': ('#1e3f86', '#f3e9d2'), 'cream': ('#f1e6cd', '#b32530'), 'black': ('#23222a', '#f1e6cd'), 'green': ('#1f6a4a', '#f1e6cd'), 'gold': ('#e2a52c', '#7a1d2a'), 'plum': ('#6b2a5c', '#f0c75a')}
def chips():
    for n, (a, b) in CHIPS.items():
        p = Page(4, 4, 90, a); c = p.c
        for i in range(6): c.save(); c.translate(2, 2); c.rotate(i * 60); c.drawRect(skia.Rect.MakeLTRB(-.42, -2, .42, -1.42), fill(b)); c.restore()
        c.drawCircle(2, 2, 1.36, pen(b, .06)); c.drawCircle(2, 2, 1.12, fill('#f8efd9')); c.drawCircle(2, 2, 1.0, pen(a, .035)); c.drawPath(pip('S', 2, 1.95, 1.25), fill(a if n != 'cream' else '#b32530')); p.save('chip_' + n)
        e = Page(12, .34, 90, a)
        for i in range(6): e.c.drawRect(skia.Rect.MakeXYWH(i * 2 + .58, 0, .84, .34), fill(b))
        e.c.drawRect(skia.Rect.MakeXYWH(0, 0, 12, .03), fill('#000000', .3)); e.c.drawRect(skia.Rect.MakeXYWH(0, .31, 12, .03), fill('#000000', .3)); e.save('edge_' + n)
if __name__ == '__main__':
    king(); spots('10', '10', 'S'); spots('6', '6', 'H'); back(); cloth(); sign(); coaster(); leaf(); book(); chips()
    s = Image.new('RGB', (1900, 1500), '#777'); x = 0
    for n in ('K', '10', '6', 'back', 'sign', 'leaf', 'book', 'chip_blue'):
        i = Image.open(f'{T}/{n}.png').convert('RGB'); i.thumbnail((270, 380)); s.paste(i, (x, 0)); x += i.width + 8
    i = Image.open(f'{T}/cloth.png').convert('RGB'); i = i.crop((900, 480 + 900, 2940, 480 + 3300)); i.thumbnail((1900, 1100)); s.paste(i, (0, 390)); i = Image.open(f'{T}/cloth.png').convert('RGB').crop((1100, 480 + 2700, 2740, 480 + 3260)); i.thumbnail((950, 1100)); s.paste(i, (945, 390)); s.save(T + '/sheet.jpg', quality=88)
