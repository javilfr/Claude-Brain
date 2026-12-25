#!/usr/bin/env python3
"""pages.py [night]: one phone page of each view with stand-in words, only to be looked at; into tries/pages.jpg. Also tests the tiles three times beside themselves (tries/tiles.jpg) and measures the ink."""
import sys, json, cv2, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); sys.path.insert(0, 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/Claude-Brain/kits/look/hands')
from PIL import Image, ImageDraw, ImageFont
from thread import font
from look2 import birds, over
V = '/tmp/nora/views/'; q = 2; F = lambda s, w=600: ImageFont.truetype(font('Vollkorn', w), int(s * q))
def rd(p): a = cv2.imread(V + p, -1); a = a if a.shape[2] == 4 else np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]); return a
def fit(p, w): a = rd(p); return cv2.resize(a, (int(w * q), int(round(a.shape[0] * w * q / a.shape[1]))), interpolation=cv2.INTER_AREA)
def text(b, L):
    im = Image.fromarray(b[..., ::-1]); d = ImageDraw.Draw(im)
    for x, y, s, t, c, *a in L: d.text((x * q, y * q), t, font=F(s, 700 if s > 17 else 500), fill=c, anchor=(a or ['ls'])[0])
    return np.array(im)[..., ::-1].copy()
def page(n):
    ink, cr = ('#2b2333', '#fff6df'); t = cr if n else ink; H = 844 * q
    a = birds(cv2.resize(rd(f'map/phone{n}.png')[..., :3], (780, 1688), interpolation=cv2.INTER_AREA), 2, 'phone', n); a = text(a, [(23, 62, 32, 'All 34', t), (23, 86, 15, 'From Bremen, by train', t)])
    c = fit(f'worth/creek{n}.png', 390)[..., :3]; b = np.vstack([fit(f'worth/phone{n}.png', 390)[..., :3], c, c, c])[:H].copy(); W = json.load(open('TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/words.json')); T = [(23, 62, 32, 'Worth it', t), (23, 86, 15, '10 to write to first', t)]
    P = {k: fit(f'worth/{k}{n}.png', w) for k, w in (('rope', 60), ('thread', 60), ('peg', 12), ('house', 22), ('house-dark', 22), ('wave', 26), ('wave-half', 26))}; X = lambda e: 23 + (e - 40000) / 60000 * 262
    for i, (nm, w, lo, hi, home, wv) in enumerate((('Marsk, Ribe', 'Wetlands, every day of the week', 74000, 85000, 2, 'wave'), ('Blau Grün Partner, Bremen', 'Rain gardens, by the same tram', 53000, 62000, 3, 'wave'), ('Stadtgrün Kiel', 'Beside the fjord', 52000, 60000, 2, 'wave-half'))):
        y = 288 + i * 180; over(b, fit(f'worth/strip-{(1, 3, 4)[i] if not n else (2, 5, 6)[i]}{n}.png', 390), 0, y * q); T += [(23, y + 56, 20, nm, t), (23, y + 76, 14.5, w, t)]
        for k in range(5): over(b, P['house' if k < home else 'house-dark'], (22 + k * 23) * q, (y + 136) * q)
        over(b, P[wv], 146 * q, (y + 134) * q); th = np.hstack([P['thread']] * 5)[:, :262 * q]; over(b, th, 23 * q, (y + 106) * q); rp = np.hstack([P['rope']] * 3)[:, :int((X(hi) - X(lo)) * q)]; over(b, rp, X(lo) * q, (y + 106) * q); over(b, P['peg'], (X(52000) - 6) * q, (y + 90) * q)
    b = text(b, T); m = fit(f'weeks/creek-phone{n}.png', 390)[..., :3]; c = np.vstack([fit(f'weeks/phone{n}.png', 390)[..., :3], m, m])[:H].copy(); T = [(23, 62, 32, 'Four weeks', t), (23, 86, 15, 'What closes on which day', t)]
    D = [('Thu 24', '', 'today'), ('Fri 25', '', ''), ('Sat 26', '', ''), ('Sun 27', 'Stadt Lübeck', 'red'), ('Mon 28', 'Studio Weide, Hamburg', 'red'), ('Tue 29', 'Grün hoch Drei, Bremen', 'red'), ('Wed 30', '', '')]
    for i, (d, w, k) in enumerate(D): y = 306 + i * 74; over(c, fit(f'weeks/day-peg{"-" + k if k else ""}{n}.png', 20), 136 * q, (y - 28) * q); T += [(166, y, 16, d, cr), (222, y, 17.5, w, cr)]
    return a, b, text(c, T)
if __name__ == '__main__':
    n = '-night' if 'night' in sys.argv else ''; g = np.zeros((1688, 14, 3), np.uint8); a, b, c = page(n); cv2.imwrite(V + f'tries/pages{n}.jpg', np.hstack([a, g, b, g, c]), [1, 92])
    lum = lambda a: (np.where(a / 255. <= .04045, a / 255. / 12.92, ((a / 255. + .055) / 1.055) ** 2.4)[..., ::-1] @ [.2126, .7152, .0722]); L = lambda h: lum(np.array([[[int(h[i:i + 2], 16) for i in (5, 3, 1)]]], float))[0, 0]; con = lambda a, b: (max(a, b) + .05) / (min(a, b) + .05)
    for n in ('', '-night'):
        for p, bx in [('map/phone', (16, 30, 370, 96)), ('map/desk', (40, 24, 900, 92)), ('worth/phone', (16, 30, 250, 100)), ('worth/desk', (40, 24, 600, 100)), ('weeks/phone', (16, 30, 250, 100)), ('weeks/desk', (40, 24, 900, 90)), ('weeks/creek-phone', (150, 0, 372, 480)), ('weeks/creek-desk', (580, 0, 1400, 480))] + [(f'worth/strip-{i}', (18, 34, 280, 156)) for i in range(1, 7)] + [(f'worth/strip-{i}-desk', (40, 34, 900, 140)) for i in range(1, 7)]:
            a = rd(p + n + '.png'); k = a.shape[1] / (390 if a.shape[1] == 1170 else 1440); r = a[int(bx[1] * k):int(bx[3] * k), int(bx[0] * k):int(bx[2] * k), :3].astype(float); r = cv2.resize(r, None, fx=1 / k / 2, fy=1 / k / 2, interpolation=cv2.INTER_AREA); l = np.sort(lum(r).ravel()); lo, hi = l[int(len(l) * .02)], l[int(len(l) * .98)]
            print(p + n, 'ink %.1f' % con(L('#2b2333'), lo), 'cream %.1f' % con(L('#fff6df'), hi), 'red %.1f' % con(L('#8c1c1a'), lo), 'blue %.1f' % con(L('#123f78'), lo), 'gold %.1f' % con(L('#ffcf7a'), hi), '#%02x%02x%02x' % tuple(int(v) for v in r.mean((0, 1))[::-1]))
    def seam(a, ax):                                    # how far the step over the join is from the steps beside it
        a = a.astype(float); s = lambda i: np.abs(np.take(a, i % a.shape[ax], ax) - np.take(a, (i + 1) % a.shape[ax], ax)).mean(); return round(s(a.shape[ax] - 1) / np.mean([s(i) for i in range(5, a.shape[ax] - 5, 37)]), 2)
    for n in ('', '-night'): print('seams', n, {p: seam(rd(p + n + '.png'), ax) for p, ax in (('worth/creek', 1), ('worth/creek-desk', 1), ('weeks/creek-phone', 0), ('weeks/creek-desk', 0), ('worth/rope', 1), ('worth/thread', 1))}, 'down', [seam(rd('worth/' + p + n + '.png'), 0) for p in ('creek', 'creek-desk')])
