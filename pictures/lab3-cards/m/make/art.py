"""What is flat and printed: card faces and the back, the sign, the leaf of the calendar, the cover of the book, the print in the cloth. Each gives an array (h, w, 4), 0..1."""
import math, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
from world import font, rgb, noise
CREAM, RED, BLACK, BLUE, GOLD = '#fbf4e2', '#cf2430', '#1c1828', '#1f4f7c', '#f0b431'
REF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ref')
F = lambda n, w, k: ImageFont.truetype(font(n, w), int(k))
W, H = 760, 1064
def arr(im): return np.asarray(im.convert('RGBA')).astype(np.float32) / 255
def blank(w=W, h=H, r=38, c=CREAM):
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, c); return im.resize((w, h), Image.LANCZOS)
def pip(suit, w):
    """the outline of a suit, cut once with curves, w wide"""
    k = 4; n = int(w * k); im = Image.new('L', (n, int(n * 1.16)), 0); d = ImageDraw.Draw(im); t = np.linspace(0, 1, 40)[:, None]
    bz = lambda *p: sum(c * np.float64(q) for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p))
    if suit in 'hs':
        a = np.r_[bz((.5, .24), (.46, .02), (.27, -.02), (.18, .02)), bz((.18, .02), (-.06, .10), (-.02, .42), (.14, .60)), bz((.14, .60), (.30, .78), (.44, .92), (.5, 1.12))]
        if suit == 's': a = np.c_[a[:, 0], (1.12 - a[:, 1]) * .88]
        a = np.r_[a, np.c_[1 - a[::-1, 0], a[::-1, 1]]]; d.polygon([tuple(p * n) for p in a], 255)
        if suit == 's':
            b = np.r_[bz((.5, .60), (.50, .90), (.42, 1.06), (.27, 1.13))]; b = np.r_[b, np.c_[1 - b[::-1, 0], b[::-1, 1]]]; d.polygon([tuple(p * n) for p in b], 255)
    else:
        a = np.r_[bz((.5, 0), (.62, .22), (.76, .42), (.93, .57)), bz((.93, .57), (.76, .72), (.62, .92), (.5, 1.14))]; a = np.r_[a, np.c_[1 - a[::-1, 0], a[::-1, 1]]]; d.polygon([tuple(p * n) for p in a], 255)
    return im.resize((int(w), int(w * 1.16)), Image.LANCZOS)
def put(im, m, x, y, c, turn=False):
    if turn: m = m.rotate(180)
    im.paste(Image.new('RGBA', m.size, c), (int(x - m.width / 2), int(y - m.height / 2)), m)
def index(im, rank, suit, c):
    """rank and suit in the corner, large as casinos have them, and again upside down"""
    m = Image.new('L', (420, 300), 0); d = ImageDraw.Draw(m)
    if rank == '10':
        d.text((118, 250), '1', 255, F('Besley', 700, 210), anchor='ms'); d.text((236, 250), '0', 255, F('Besley', 700, 210), anchor='ms')
    else: d.text((190, 250), rank, 255, F('Besley', 700, 215), anchor='ms')
    b = m.getbbox(); m = m.crop(b); m = m.resize((118 if rank == '10' else 98, 150), Image.LANCZOS); p = pip(suit, 84)
    for t in (0, 1):
        g = lambda x, y: (W - x, H - y) if t else (x, y)
        put(im, m, *g(84, 118), c, t); put(im, p, *g(84, 252), c, t)
COLS = {'6': [(0, 0), (0, .5), (0, 1), (1, 0), (1, .5), (1, 1)], '10': [(x, y / 3) for x in (0, 1) for y in range(4)] + [(.5, 1 / 6), (.5, 5 / 6)]}
def face(rank, suit):
    if rank == 'K' and suit == 'd': return king()
    im = blank(); c = RED if suit in 'hd' else BLACK; index(im, rank, suit, c); p = pip(suit, 150)
    for u, v in COLS[rank]: put(im, p, 256 + u * 248, 170 + v * 724, c, v > .51)
    return arr(im)
def king():
    """the king of diamonds as the English pattern has him: profile, one eye, the axe behind; from Byron Knoll's drawing, printed in our inks"""
    a = np.asarray(Image.open(REF + '/KD.png').convert('RGB').resize((W * 2, H * 2), Image.LANCZOS)).astype(np.float32) / 255
    a = a[196:1932, 218:1302]                                              # what lies within his frame
    names = np.stack([rgb('#ffffff'), rgb('#df0000'), rgb('#000000'), rgb('#1f5fa8'), rgb('#ded000')]); new = np.stack([rgb(c) for c in (CREAM, RED, BLACK, '#1d5a9a', GOLD)])
    d = ((a[:, :, None] - names) ** 2).sum(-1); w = np.exp(-d * 26); w /= w.sum(-1, keepdims=True) + 1e-9; a = w @ new
    im = blank(); x0, y0, x1, y1 = 158, 74, W - 158, H - 74
    im.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0)); ImageDraw.Draw(im).rounded_rectangle((x0 - 3, y0 - 3, x1 + 2, y1 + 2), 12, None, '#1d3a66', 6)
    index(im, 'K', 'd', RED); return arr(im)
def back():
    """the back: a net of fine crossing curves round a medallion, in it an open book; the same upside down"""
    k = 2; im = blank().resize((W * k, H * k)); d = ImageDraw.Draw(im); q = lambda *v: tuple(int(t * k) for t in v)
    d.rounded_rectangle(q(50, 50, W - 50, H - 50), 26 * k, '#b51f2e'); c = '#fbe9d2'
    net = Image.new('L', im.size, 0); n = ImageDraw.Draw(net); t = np.linspace(0, 1, 260)
    for i in range(-14, 30):
        for g in (1, -1):
            x = i * 44 + t * 560 * g + (0 if g > 0 else 220) + 9 * np.sin(t * math.pi * 24); n.line([tuple(p) for p in np.c_[x * k, (50 + t * 964) * k]], 255, 5 * k)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle(q(92, 92, W - 92, H - 92), 14 * k, 255); cx, cy = W / 2, H / 2
    ImageDraw.Draw(m).ellipse(q(cx - 186, cy - 186, cx + 186, cy + 186), 0)
    for y in (240, H - 240): ImageDraw.Draw(m).ellipse(q(cx - 62, y - 62, cx + 62, y + 62), 0)
    im.paste(Image.new('RGBA', im.size, c), (0, 0), Image.fromarray(np.minimum(np.asarray(net), np.asarray(m))))
    d.rounded_rectangle(q(68, 68, W - 68, H - 68), 20 * k, None, c, 5 * k); d.rounded_rectangle(q(88, 88, W - 88, H - 88), 14 * k, None, c, 8 * k)
    for r, w in ((186, 9), (168, 4)): d.ellipse(q(cx - r, cy - r, cx + r, cy + r), None, c, w * k)
    for i in range(48):
        a = i * math.pi / 24; d.line([(k * (cx + 152 * math.cos(a)), k * (cy + 152 * math.sin(a))), (k * (cx + 166 * math.cos(a)), k * (cy + 166 * math.sin(a)))], c, 6 * k)
    for y in (240, H - 240):
        d.ellipse(q(cx - 60, y - 60, cx + 60, y + 60), None, c, 7 * k); p = pip('s', 62 * k); im.paste(Image.new('RGBA', p.size, c), (int(cx * k - p.width / 2), int(y * k - p.height / 2)), p if y < cy else p.rotate(180))
    for g in (1, -1):                                                      # two open books, foot to foot
        u = np.linspace(0, 1, 30); top = np.c_[u * 118, 84 - 26 * np.sin(u * math.pi * .8)]; bot = np.c_[u * 118, 12 - 26 * np.sin(u * math.pi * .8)]
        for h in (1, -1):
            pt = np.r_[top + [3, 12], bot[::-1] + [3, 12]] * [h, -g]; d.polygon([tuple((p + [cx, cy]) * k) for p in pt], c)
            for j in range(3): d.line([tuple((p * [h, -g] + [cx, cy]) * k) for p in np.c_[14 + u * 88, 78 - j * 17 - 26 * np.sin(u * math.pi * .74 + .3)]], '#b51f2e', 5 * k)
    return arr(im.resize((W, H), Image.LANCZOS))
def sign():
    im = blank(900, 700, 18, '#fbf4e2'); d = ImageDraw.Draw(im); d.rounded_rectangle((18, 18, 882, 682), 10, None, '#8c1c2a', 7)
    f, g = F('Sofia Sans Condensed', 700, 78), F('Sofia Sans Condensed', 800, 122); d.text((450, 118), '6 decks', '#8c1c2a', g, anchor='mm'); d.line((250, 186, 650, 186), '#8c1c2a', 5)
    for i, t in enumerate(('Double any first two cards,', 'also after a split.', 'Split to 4 hands, aces once,', 'one card each.', 'Late surrender.')): d.text((450, 244 + i * 89), t, BLACK, f, anchor='mm')
    return arr(im)
def leaf(n='78'):
    im = blank(600, 640, 10, '#fdf6e4'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 600, 96), '#cf2430'); d.text((300, 50), 'OUR EVENING', '#fdf6e4', F('Sofia Sans Condensed', 800, 84), anchor='mm')
    d.text((300, 318), n, BLACK, F('Besley', 800, 350), anchor='mm'); d.text((300, 565), 'days to go', '#cf2430', F('Sofia Sans Condensed', 700, 112), anchor='mm'); return arr(im)
def cover():
    """dark blue book cloth, blind lines, gilt title, corners rubbed pale by a pocket"""
    w, h = 720, 1000; im = blank(w, h, 22, '#22508c'); a = arr(im); n = noise(h, w, 5, 3, 2)[..., None]; a[..., :3] *= 1 + .05 * n
    Y, X = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); cr = np.hypot(np.minimum(X, w - X), np.minimum(Y, h - Y)); r = np.clip((34 + 22 * noise(h, w, 40, 5, 2) - e) / 30, 0, 1) * .35 + np.clip((92 + 40 * noise(h, w, 22, 8, 2) - cr) / 60, 0, 1) * .75
    a[..., :3] += (rgb('#9fb3c4') - a[..., :3]) * np.clip(r, 0, .8)[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); g = '#f4c65a'
    d.rectangle((64, 64, w - 64, h - 64), None, g, 7); d.rectangle((84, 84, w - 84, h - 84), None, g, 3)
    d.text((w / 2, 236), 'The', g, F('Besley', 700, 128), anchor='mm'); d.text((w / 2, 378), 'Book', g, F('Besley', 700, 196), anchor='mm'); p = pip('s', 210); im.paste(Image.new('RGBA', p.size, g), (int(w / 2 - 105), 560), p)
    d.line((250, 500, 470, 500), g, 6); return arr(im)
class Cloth:
    """the print in the cloth, on a plan in centimetres; .ink[name] are masks"""
    def __init__(s, k=36, x=30, y0=0, y1=74, mid=72): s.k, s.x, s.y1, s.mid = k, x, y1, mid; s.size = (int(2 * x * k), int((y1 - y0) * k)); s.ink = {}
    def _im(s, n): return s.ink.setdefault(n, Image.new('L', s.size, 0))
    def at(s, x, y): return ((x + s.x) * s.k, (s.y1 - y) * s.k)
    def arc(s, r, w, n, a0=180, a1=360):
        t = np.radians(np.linspace(a0, a1, 400)); ImageDraw.Draw(s._im(n)).line([s.at(r * math.cos(q), s.mid + r * math.sin(q)) for q in t], 255, int(w * s.k), joint='curve')
    def text(s, t, r, size, n, name=('Besley', 700), track=0):
        """letters whose middle stands on the circle of radius r, one after the other"""
        f = F(*name, size * s.k); tr = track * s.k; w = [f.getlength(c) + tr for c in t]; q = -sum(w) / 2 + tr / 2; im = s._im(n); g = int(size * s.k * 1.3)
        cap = f.getbbox('H', anchor='ls'); mid = -(cap[1] + cap[3]) / 2
        for c, v in zip(t, w):
            a = (q + (v - tr) / 2) / (r * s.k); q += v
            if c == ' ': continue
            m = Image.new('L', (2 * g, 2 * g), 0); ImageDraw.Draw(m).text((g, g + mid), c, 255, f, anchor='ms'); m = m.rotate(math.degrees(a), Image.BICUBIC); x, y = s.at(r * math.sin(a), s.mid - r * math.cos(a)); im.paste(255, (int(x - g), int(y - g)), m)
    def frame(s, pts, w, n):
        p = [s.at(*q) for q in pts]; ImageDraw.Draw(s._im(n)).line(p + [p[0], p[1]], 255, int(w * s.k), joint='curve')
