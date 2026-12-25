"""phone.py [px]: the first screen, 390 x 844. python3 phone.py 3 writes ../phone.png."""
import pickle, datetime, re
from model import *
PX = int(sys.argv[1]) if len(sys.argv) > 1 else 1
HERE_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE_)
JOBS = 'TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/jobs.json'
INK = '#33202b'; TODAY = datetime.date(2026, 12, 24)
s = Model(390, 844, px=PX, ground='#2f7396', seed=5)
plan = pickle.load(open('kammerslusen.pkl', 'rb'))
Y0, K = 198, .74
def P(q): q = np.asarray(q, F); return np.stack([q[:, 0], Y0 + K * (q[:, 1] - 372)], 1)       # the plan, seen from the chair: heights shortened

# ------------------------------------------------ water: blue board
def deep(x, y):
    n = noise(x.shape[0], x.shape[1], (10 * PX, 46 * PX), 3) * .5 + noise(x.shape[0], x.shape[1], (2.2 * PX, 17 * PX), 4) * .28
    t = np.clip(.5 + n * .5, 0, 1)[..., None]; return rgb('#256485') * (1 - t) + rgb('#3f88a6') * t
s.area([(-9, -9), (400, -9), (400, 853), (-9, 853)], deep, up=0)

# ------------------------------------------------ the flats at low tide, three boards, and the name on them
def flat(a, b, seed): return lambda x, y: speck(s, x, y, a, b, .34, 1.0, seed)
low = [(-20, 30), (30, 36), (80, 26), (140, 30), (190, 20), (250, 26), (310, 16), (360, 22), (410, 12), (410, 176), (372, 184), (330, 196), (300, 206), (286, 200), (262, 208), (240, 196), (214, 190), (186, 180), (150, 178), (112, 184), (80, 196), (52, 214), (34, 236), (10, 252), (-20, 262)]
slab(s, curve(low, 7, True), flat('#c98f78', '#d9a68b', 11), 2.5, '#a8674f')
mid = [(-20, 42), (34, 47), (90, 37), (150, 42), (200, 33), (262, 38), (320, 28), (410, 25), (410, 162), (366, 170), (322, 181), (292, 188), (258, 191), (226, 183), (180, 171), (140, 169), (104, 174), (70, 186), (42, 204), (18, 226), (-20, 238)]
slab(s, curve(mid, 7, True), flat('#e0ae90', '#ecc3a4', 12), 2.5, '#b9785c')
top = [(-20, 56), (40, 60), (100, 50), (160, 54), (220, 46), (280, 50), (340, 41), (410, 38), (410, 150), (360, 156), (316, 167), (270, 173), (226, 169), (176, 161), (132, 159), (92, 163), (56, 172), (30, 188), (-20, 208)]
slab(s, curve(top, 7, True), flat('#f0cfae', '#f7dfc2', 13), 2.5, '#c98e6c')

# ------------------------------------------------ the marsh before the dike, after the true plan
dk = [(-20, 655), (0, 648), (60, 624), (130, 596), (190, 572), (204, 566)]; dk2 = [(212, 562), (240, 548), (290, 520), (340, 492), (390, 463), (420, 446)]
DY = lambda x: np.interp(x, P(dk + dk2)[:, 0], P(dk + dk2)[:, 1])                               # where the dike stands
m = np.ones((s.H_, s.W_), np.uint8) * 255
for w in plan['water']:
    cv2.fillPoly(m, [np.round(P(q) * PX * 16).astype(np.int32) for q in w['rings']], 0, cv2.LINE_8, 4)
m[:int(150 * PX)] = 0
bx = (slice(int(300 * PX), int(450 * PX)), slice(int(222 * PX), None)); q = cv2.GaussianBlur(m[bx].astype(F) / 255, (0, 0), 3.4 * PX)      # the clay pit behind the dike, its small spits left out
yy, xx = np.mgrid[bx[0], bx[1].start:s.W_].astype(F) / PX; m[bx] = np.where(yy > DY(xx) + 6, (q > .60) * 255, m[bx]).astype(np.uint8)
creeks = [([(48, 262), (66, 268), (84, 264), (98, 272)], 4.4), ([(66, 268), (74, 278)], 2.4), ([(150, 214), (152, 234), (164, 246), (160, 262)], 4.2), ([(164, 246), (180, 252)], 2.4),
          ([(226, 306), (208, 300), (196, 308), (182, 304)], 4), ([(196, 308), (188, 322)], 2.4)]
for q, w in creeks: cv2.fillPoly(m, [np.round(ribbon(curve(q, 8), w, .8) * PX * 16).astype(np.int32)], 0, cv2.LINE_8, 4)
n_, l_, st_, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8))                      # slivers between two tiles of the map
for i in range(1, n_):
    if st_[i, 4] < 60 * PX * PX: m[l_ == i] = 0
sea = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5) / PX + noise(s.H_, s.W_, 9 * PX, 21) * 1.8; sea[m == 0] = 0
def ground(a, b, seed, k=.5, c=None):
    def f(x, y):
        q = speck(s, x, y, a, b, k, .8, seed)
        if c:                                                                                   # behind the dike no salt: reed and ditch grass
            t = np.clip((y - DY(x) + 2) / 5, 0, 1)[..., None]; q = q * (1 - t) + speck(s, x, y, *c, k, .8, seed + 7) * t
        return q
    return f
def rim(a, b): return lambda x, y: (lambda t: rgb(a) * (1 - t) + rgb(b) * t)(np.clip((y - DY(x) + 2) / 5, 0, 1)[..., None])
slab(s, m.astype(F) / 255, ground('#93352f', '#bd563c', 31, c=('#8f7a42', '#a58d4e')), 4, rim('#7a3a2c', '#7c6238'))      # glasswort, red till Christmas
slab(s, (sea > 5.5).astype(F), ground('#80604a', '#a07a55', 32, c=('#94914a', '#aba858')), 2.6, rim('#6d4a34', '#777038'))  # sea lavender gone brown
slab(s, (sea > 13).astype(F), ground('#c2a14e', '#dcbf72', 33, .6, c=('#9aa552', '#b6b964')), 2.6, rim('#8f6f3c', '#7f8a44'))  # salt-meadow grass, straw in winter; the fields behind stay green
for q in (dk, dk2):
    l = curve(P(q), 8)
    for w, dy, c1, c2, e in ((25, 0, '#668a4c', '#7c9e55', '#6b8a49'), (15, 4.2, '#7b9c55', '#91b060', '#7f9f56'), (4, 8.4, '#ceb67e', '#dfcb98', '#86a058')): slab(s, ribbon(l - F([0, dy + 7]), w), ground(c1, c2, 41), 4.2, e)
for h_ in sorted(plan['house'], key=lambda q: q['rings'][0][:, 1].mean()):
    q = P(h_['rings'][0]); c = q.mean(0)
    if 150 < c[0] < 260 and 330 < c[1] < 440 and h_['area'] > 60: house(s, (q - c) * 1.25 + c - F([0, 8]))

sluice(s, 203, 215, 352)

# ------------------------------------------------ the 34, each a dried plant: the country gives the kind, what it is worth to her gives size and colour
C = dict(yarrow='#dfa01c', lavender='#8d63ab', lichen='#a9c08f', reed='#94505a', cotton='#fbf3e2', heather='#cf4f74', thistle='#4f86a8')
KIND = dict(DE='yarrow', DK='lavender', NL='reed', NO='heather', SE='lichen', BE='cotton', UK='thistle')
data = json.load(open(JOBS)); jobs = next(v for v in data.values() if isinstance(v, list)); rate = dict(data['exchange_to_eur'], EUR=1)
def facts(j):
    c, p = j['pay_in'].split('/'); k = rate[c] * (12 if p == 'month' else 1); h = re.match(r'\d', j['work']); h = int(h[0]) if h else 0
    lo, hi = j['pay_from'] * k, j['pay_to'] * k; gone = datetime.date.fromisoformat(j['deadline']) < TODAY
    state = {'applied': 'out', 'interview': 'out', 'rejected': 'refused', 'missed': 'missed'}.get(j['state'], 'missed' if gone else 'open')
    return dict(state=state, home=h, lo=lo, hi=hi, worth=state == 'open' and h > 0 and hi >= 58000 and lo >= 49900)
FIVE = ['Marsk', 'Blau Grün Partner', 'City of Vejle', 'Stadt Lübeck, Grünflächen', 'Stadtgrün Kiel']
G = {j['company']: dict(facts(j), kind=KIND[j['country']], seed=i + 1) for i, j in enumerate(jobs)}
if PX == 1: print({k: sum(g['state'] == k for g in G.values()) for k in ('open', 'out', 'refused', 'missed')}, [n for n, g in G.items() if g['worth']])
AT = json.load(open('places.json'))
def plant(n, x, y, shadow=.95):
    g = G[n]; big = 64 if n in FIVE else 52 if g['worth'] else 48 if g['state'] == 'out' else 34; r = np.random.default_rng(g['seed'] + 200); h = big * r.uniform(.94, 1.06)
    if g['worth'] or g['state'] == 'out': sprig(s, g['kind'], x, y, h, C[g['kind']], full=1. if n in FIVE else .85, seed=g['seed'], tag='#e4572a' if g['state'] == 'out' else None, shadow=shadow)
    elif g['state'] == 'open': sprig(s, g['kind'], x, y, h, mix('#ecd9b4', C[g['kind']], .16), '#a58a5c', full=.72, seed=g['seed'], shadow=shadow * .8)
    else: sprig(s, g['kind'], x, y, 44, '#d2b98f', '#94795a', full=.6, seed=g['seed'], flat=r.uniform(62, 98))
TUFT = ['#d9b45f', '#c78f4a', '#a86a3c', '#e8cf92']
stand = [('t', y, (x, h, i)) for i, (x, y, h) in enumerate(AT['tufts'])] + [('p', y, (n, x)) for n, (x, y) in AT['jobs'].items() if n != 'Marsk'] + [('g', y, (x, w, p, f)) for x, y, w, p, f in AT['geese']]
for k, y, q in sorted(stand, key=lambda q: q[1]):
    if k == 't': tuft(s, q[0], y, q[1], TUFT, seed=q[2])
    if k == 'p': plant(q[0], q[1], y)
    if k == 'g': goose(s, q[0], y, q[1], q[2], q[3])
figure_card(s, *AT['walker'], 15)
s.words('Vadehavet', ('Vollkorn', 500), 10.5, 3, 290, '#d8ebe9', up=0, turn=-4)
for t, x, y in (('Worth it', *AT['worth']), ('All 34', *AT['all'])): s.words(t, ('Vollkorn', 700), 18, x, y, INK, up=0)

# ------------------------------------------------ three sheets not yet glued, stepping down to us: what is to do
s.area([(-9, 628), (400, 624), (400, 853), (-9, 853)], lambda x, y: speck(s, x, y, '#5d2b38', '#6a3444', .3, 1.2, 90))
s.H[int(622 * PX):] = 0
def edge(q): return curve(q, 8)
back = [(410, 424), (-20, 437)]
e1 = [(-20, 503), (24, 506), (62, 500), (96, 503), (150, 511), (196, 508), (238, 499), (286, 500), (330, 507), (372, 504), (410, 498)]
e2 = [(-20, 574), (30, 570), (74, 575), (118, 580), (170, 576), (214, 568), (262, 570), (300, 578), (350, 577), (410, 569)]
e3 = [(-20, 646), (410, 641)]
for q, a, b, e, fl in ((e3, '#dcb98a', '#e8caa0', '#a87c4b', False), (e2, '#e9cf98', '#f2dcae', '#c49a5e', True), (e1, '#f5e8c8', '#fcf3dc', '#d9bd8c', False)):
    slab(s, np.vstack([edge(q) if len(q) > 2 else F(q), F([(410, 428), (-20, 441)])]), flat(a, b, 50 + int(q[0][1])), 7, e, plies=3 if not fl else 0, flute=fl)
TODO = [('Draw the schoolyard', 'Studio Weide, Hamburg, due Monday', datetime.date(2026, 12, 28), '#e4572a'), ('Send the forms', 'Stadt Lübeck, due Sunday', datetime.date(2026, 12, 27), '#2b7aa6'), ('Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday', datetime.date(2026, 12, 29), '#5d8f3e')]
for (a, b, d, c), y in zip(TODO, (461, 530, 601)):
    s.words(a, ('Vollkorn', 700), 21, 18, y, INK, up=0); s.words(b, ('Vollkorn', 500), 15, 18, y + 21, '#5a3d3a')
    n = (d - TODAY).days
    for i in range(n): rod(s, 373 - i * 12.5, y + 24 + .6 * math.sin(i * 2.4 + y), 27, c)

# ------------------------------------------------ the table: dark red linoleum, the scale with its days, the tools
at = rule(s, 26, 658, 370, 654, 24, 7, ['Thu', 'Fri', 'Sat', 'Sun', 'Mon', 'Tue', 'Wed'])
for a, b, d, c in TODO:
    q = at((d - TODAY).days); pin(s, q[0], q[1] + 1, 15, c)
tracing(s, -14, 716, 176, 150)
pencil(s, 92, 800, -24, 176)
for n, (x, y) in AT['aside'].items(): plant(n, x, y)
s.words('© OpenStreetMap', ('Vollkorn', 500), 8.5, 380, 836, '#c99aa0', align='right', up=0)
s.save('/tmp/nora-try/nohand.png') if PX == 1 else None
plant('Marsk', *AT['jobs']['Marsk']); mx, my = AT['jobs']['Marsk']
hand(s, mx + 1.5, my - 19)
s.words('Where next, Nora?', ('Vollkorn', 800), 40, 195, 98, INK, align='middle', up=1.6)
s.words('Draw the schoolyard for Hamburg.', ('Vollkorn', 600), 21.5, 195, 126, INK, align='middle', up=0)
s.words('Then Lübeck’s forms, by Sunday.', ('Vollkorn', 500), 15.5, 195, 146, '#5a3340', align='middle')
s.save('../phone.png' if PX == 3 else f'/tmp/nora-try/phone{PX}.png')
