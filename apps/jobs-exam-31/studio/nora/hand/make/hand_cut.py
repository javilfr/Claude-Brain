"""The hand with the tweezers, drawn after a photograph (Pexels 4354597): its outline traced point by point, its light gathered into eight papers.
Writes hand.png (clear ground) and hand.json (where the tweezers' tip is)."""
import json
from model import *
im = cv2.cvtColor(cv2.imread('hand-model.jpg'), cv2.COLOR_BGR2RGB).astype(F) / 255
H, W = im.shape[:2]; k = 1400 / (W - int(.46 * W)); c = cv2.resize(im[int(.04 * H):int(.75 * H), int(.46 * W):], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
SX, SY = 2300, 2900                                         # the arm runs on to the right
C = np.zeros((SY, SX, 3), F); hh, ww = min(SY, c.shape[0]), min(SX, c.shape[1]); C[:hh, :ww] = c[:hh, :ww]; C[:, ww:] = C[:, ww - 1:ww]; C[hh:] = C[hh - 1:hh]
hand = [(505,212),(560,248),(620,290),(675,337),(730,388),(790,440),(850,497),(910,560),(975,632),(1040,720),(1110,820),(1190,930),(1290,1050),(1400,1170),(1520,1290),(2100,1840),
        (2100,2560),(1800,2240),(1600,2070),(1400,1888),(1290,1800),(1215,1745),(1150,1693),(1070,1636),(1000,1590),(930,1532),(870,1495),(800,1462),(740,1432),(690,1390),(640,1345),(590,1300),(545,1245),(490,1185),(440,1140),
        (405,1131),(370,1122),(330,1098),(270,1060),(225,1025),(206,995),(214,950),(232,890),(262,830),(300,770),(330,730),(310,690),(300,640),(318,590),(355,562),(372,540),(385,470),(405,420),(420,330),(470,215)]
index = [(425,188),(380,196),(330,224),(270,262),(215,312),(188,355),(183,400),(190,450),(165,505),(130,548),(104,595),(90,645),(93,690),(108,735),(114,790),(130,825),(165,841),(205,832),(235,795),(252,740),(262,690),(330,600),(420,400),(490,210),(470,190)]
def smooth(q): return curve(q, 6, True)
m = np.zeros((SY, SX), np.uint8)
for q in (hand, index): cv2.fillPoly(m, [np.round(smooth(q)).astype(np.int32)], 255, cv2.LINE_AA)
tw = np.zeros((SY, SX), np.uint8)                            # where the photograph's tweezers lie: filled from beside them
cv2.fillPoly(tw, [np.int32([(440,80),(530,95),(425,430),(300,790),(210,1010),(110,1240),(60,1240),(150,860),(215,790),(260,700),(395,330)])], 255); tw = cv2.dilate(tw, np.ones((9, 9), np.uint8))
g = C @ F([.40, .42, .18]); u8 = (np.clip(g, 0, 1) * 255).astype(np.uint8); u8 = cv2.inpaint(cv2.resize(u8, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.resize(tw, None, fx=.25, fy=.25), 6, cv2.INPAINT_TELEA)
g = np.where(tw > 0, cv2.resize(u8, (SX, SY)) / 255., g).astype(F)
# back of the hand and wrist lie behind a blurred shoulder in the photograph: round form by hand, light from the left and above
yy, xx = np.mgrid[:SY, :SX].astype(F)
ax = F([.72, .69]); d = (xx - 900) * -ax[1] + (yy - 1000) * ax[0]          # across the arm, + is below
form = .47 - .20 * np.clip(d / 420, -1.2, 1.2) + .05 * np.sin(np.clip(d / 420, -1, 1) * 3.1)
form += .05 * noise(SY, SX, 160, 5)
t = np.clip(((xx - 760) * .9 + (820 - yy) * .35) / 300, 0, 1) * np.clip((xx - 700) / 200, 0, 1); t = cv2.GaussianBlur(t.astype(F), (0, 0), 30)
g = g * (1 - t) + form * t
g = cv2.bilateralFilter(cv2.GaussianBlur(g, (0, 0), 2.), 0, .07, 9)
g = np.clip((g - .06) / .72, 0, 1) ** .72
steps = 9; q = g * steps; f = np.floor(q); g2 = (f + np.clip((q - f - .5) * 3.2 + .5, 0, 1)) / steps          # eight papers, their edges softly met
g = .35 * g + .65 * g2
ramp = np.stack([rgb(v) for v in ('#4a1d17', '#7a3524', '#a4553a', '#c57a55', '#dc9a72', '#ecb68f', '#f8d2ae', '#fdE6c8')]); lab = to_lab(ramp.astype(F))
pos = np.clip(g, 0, 1) * (len(ramp) - 1); i = np.clip(pos.astype(int), 0, len(ramp) - 2); w = (pos - i)[..., None]; col = from_lab((lab[i] * (1 - w) + lab[i + 1] * w).astype(F))
# nails: a little paler and pinker
for n in ([(195,440),(228,432),(243,462),(243,500),(225,540),(200,555),(186,510)], [(122,700),(150,684),(178,694),(186,730),(168,762),(140,775),(118,745)], [(452,618),(470,640),(468,680),(448,710),(430,705),(436,660)], [(345,985),(375,955),(420,965),(470,1015),(468,1045),(425,1085),(385,1050)]):
    a = np.zeros((SY, SX), np.uint8); cv2.fillPoly(a, [np.round(smooth(n)).astype(np.int32)], 255, cv2.LINE_AA); a = cv2.GaussianBlur(a, (0, 0), 2)[..., None] / 255. * .30
    col = col * (1 - a) + np.clip(col * 1.12 + F([.05, .02, .03]), 0, 1) * a
M = cv2.GaussianBlur(m.astype(F) / 255, (0, 0), 1.2)
ink = np.clip(1 - cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / 7, 0, 1)[..., None] * .28; col = col * (1 - ink) + rgb('#5a2418') * ink
layers = {}
def poly(q, colr):
    q = np.asarray(q, F); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, (SX, SY))
    if x1 <= x0 or y1 <= y0: return
    z = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(z, [np.round((q - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); z = z.astype(F) / 255
    c = col[y0:y1, x0:x1]; c[:] = c * (1 - z[..., None]) + rgb(colr) * z[..., None]; w = M[y0:y1, x0:x1]; np.maximum(w, z, out=w)
# tweezers, steel in lamp light: hard bands, the far leg behind the near one
sh = np.zeros((SY, SX), np.uint8); cv2.fillPoly(sh, [np.int32([(520,110),(545,130),(440,440),(330,800),(250,960),(200,1000),(300,700),(400,400)])], 255); sh = cv2.GaussianBlur(sh, (0, 0), 12)[..., None] / 255. * (M[..., None]) * .42; col[:] = col * (1 - sh) + rgb('#4a1d17') * sh
poly([(170,840),(205,832),(196,900),(150,1035),(82,1262),(66,1262),(104,1080)], '#8c97a0'); poly([(172,842),(188,838),(168,930),(112,1090),(72,1260),(66,1262),(104,1080)], '#d9dee0')
poly([(448,96),(470,86),(500,90),(514,106),(424,398),(306,770),(262,880),(196,1036),(92,1266),(76,1266),(150,1050),(196,905),(236,770),(300,600),(398,300)], '#a9b3b9')
poly([(500,90),(514,106),(424,398),(306,770),(262,880),(196,1036),(92,1266),(88,1266),(180,1040),(246,880),(290,765),(408,390)], '#4d5963')
poly([(452,100),(470,90),(482,92),(400,330),(310,600),(290,640),(396,310)], '#f7f6ef'); poly([(262,700),(286,730),(262,800),(214,915),(196,920),(226,810)], '#fbf8ee')
poly([(196,925),(206,930),(120,1160),(88,1240),(100,1200),(150,1056)], '#eef0ec')
# the jumper: a ribbed cuff, then plain knitting, stitch by stitch
u = F([.735, .678]); v = F([-.678, .735]); O = F([1200, 1350]); r = np.random.default_rng(4); WOOL = rgb('#1d6470')
def at(a, b): return O + u * a + v * b
def wool(g): return tuple(np.clip(WOOL * g + (.03 if g > 1 else 0), 0, 1))
s0 = cv2.GaussianBlur(M, (0, 0), 1); q = np.vstack([curve([at(-26, -345), at(4, -120), at(8, 130), at(-20, 372)], 12), [at(230, 372), at(262, 384), at(460, 452), at(1700, 458), at(1700, -414), at(460, -410), at(262, -352)]]); e = np.zeros((SY, SX), np.uint8); cv2.fillPoly(e, [np.round(q - (26, -8)).astype(np.int32)], 255, cv2.LINE_AA); e = cv2.GaussianBlur(e, (0, 0), 9)[..., None] / 255. * M[..., None] * .55; col[:] = col * (1 - e) + rgb('#4a1d17') * e
top = lambda b: 1.12 - .34 * (b + 345) / 717 - .34 * np.clip((b - 170) / 200, 0, 1) - .10 * np.clip((-b - 290) / 60, 0, 1)
poly(q, wool(.42))
bow = lambda b: 8 - 30 * (b / 350.) ** 2
for n, b in enumerate(np.linspace(-326, 354, 22)):
    a0, a1, w = bow(b), bow(b) + 250, 13.5; g = top(b) * r.uniform(.97, 1.03)
    p = np.stack([at(a, b + math.sin(a / 60. + n) * 1.4) for a in np.linspace(a0, a1, 14)]); poly(ribbon(p, 2 * w), wool(g * .82)); poly(ribbon(p - v * 3.5, 1.15 * w), wool(g * 1.04)); poly(ribbon(p - v * 6, .45 * w), wool(g * 1.22))
for i, a in enumerate(np.arange(262, 1200, 27)):
    for b in np.linspace(-338 - min(60, (a - 262) * .3), 366 + min(70, (a - 262) * .35), 34):
        z = at(a + bow(b), b); g = top(b) * r.uniform(.92, 1.06)
        for sg in (-1, 1): p = np.stack([z + v * sg * 10 - u * 15, z + v * sg * 4 + u * 13]); poly(ribbon(np.vstack([p[0], (p[0] + p[1]) / 2, p[1]]), 7, 5, 12), wool(g * (1.10 if sg < 0 else .88)))
Y, X = np.nonzero(M > .02); y1 = min(SY, Y.max() + 2)
out = np.dstack([np.clip(col, 0, 1), np.clip(M, 0, 1)])[:y1]
Image.fromarray((out * 255 + .5).astype(np.uint8)).save('hand.png'); json.dump(dict(tip=[82, 1266], size=[SX, int(y1)]), open('hand.json', 'w'))
bg = np.ones_like(out[..., :3]) * rgb('#cdb183'); v = bg * (1 - out[..., 3:]) + out[..., :3] * out[..., 3:]; cv2.imwrite('/tmp/nora/hand/ph/handtry.png', cv2.cvtColor((v * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
