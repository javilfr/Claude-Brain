#!/usr/bin/env python3
"""people.py: people for every hand. figure() gives the parts of one person, people() of two who touch; s.person(parts) of any hand draws them.

    parts = figure('water', x=200, y=700, h=180, clothes={'shirt': '#c9d3cf', 'jeans': '#46597a', 'apron': '#4f6b4a', 'hat': '#d8b977'}, hair='bob', build='woman')
    s.person(parts)
    s.person(people('by_the_hand', 90, 640, 170, a=dict(clothes={'coat': '#c98a34'}, hair='long'), b=dict(clothes={'jacket': '#3f7d78'})))

x, y: the ground under the hips, y down. h: how high the person would stand upright, also when sitting or bent. All look right; flip=True turns them. python3 people.py <folder> draws the sheet of all, or of those named after it.

POSES  stand, walk (bag in hand), walk_away, throw (skimming a stone), thrown (the moment after), reach (shelf), water (can), kneel (something small in the hand), sit_table (cup), sit_wall (phone), lean_table (papers), photograph, cycle, cook, carry (box), stroll, lead (hand held out to a child), rail, sit_look (on a step, from behind), hand_up (a child's).
HAND  hand('phone', x, y, h, clothes={'jumper': '#4f7a74'}) or 'card', 'stone', 'cup': a hand holding it towards the viewer; x, y: the middle of the cut sleeve, y at or under the picture's edge; h: from there to the top of the phone.
HOW LARGE  Looked at up to 430 points of height (330 in thread), the hand up to 800. Larger people are drawn after a photograph: here faces and folds grow empty.
TWO  arm_in_arm, by_the_hand. a and b take what figure() takes; b may have size (a child of six is .64 of h).
things=False leaves cup, table, bicycle and so on away. Their parts carry thing=True.

CLOTHES  a dict, piece -> colour, no new pose needed. Above: coat, jacket, cardigan, jumper, waistcoat, shirt, blouse, tshirt, dress (the outermost is drawn, a second one shows at the collar). Below: trousers, jeans, leggings, shorts, skirt; tights. Feet: boots, shoes, trainers. With them: apron, scarf, hat, cap, beanie, glasses, beard (colour or True), bag, rucksack. sleeves='short', 'long' or None; length= how far a coat or skirt reaches down the leg (0 to 1; the knee is .5); tucked=True. Things take colours too: cup, can, box, book, frame, phone, card, stone.
hair: short, crop, bob, long, bun, ponytail, braid, curly, bald; hair_colour, skin. age: under 13 a child with a larger head, from 68 bent and grey. build: 'man', 'woman', 'slim', 'broad', 'heavy' or ('woman', 8) with 8 units more. nod: head lower, in degrees. light: where the light comes from. reach={'near': (x, y)}: another place for a wrist, in units; four numbers: wrist and elbow.

A PART  name, outline, colour (0..1), along (degrees), shade (outline or None), lines; besides middle (the middle line of a limb or body), limb, thing, far. Under 60 points of height draw outline and colour, leave out lines and most shade; eyes stay.

A NEW POSE IN TEN MINUTES  Look at three photographs of the act. Units: a grown person is 750 high, a head 100, ground at 0, y upwards. Write one pose(...) line: turn (60 three quarters, 90 side, 135 three quarters from behind, 180 behind); hip; spine (loins, ribs, shoulders in degrees, forward positive); neck and nod; for each arm A(x, y of the wrist, elbow side, hand, turn of the hand, thumb, how much of its length one sees) or j=(x, y) for the elbow itself; for each leg G(x, y of the ankle, foot, knee side). Elbow and knee find their own place. Ankle on the ground is 35. Hands: relaxed, grip, hold, pinch, flat, point. Arms are 245 long, legs 354.

WHAT MAKES A FIGURE STIFF  Hips at one height with both knees locked or both bent: put the weight on one leg, that knee nearly straight, the other ankle a little away. A straight back: three different angles in spine. Hip not over the feet: whoever bends forward pushes the hip back. A hand that floats: its wrist belongs 45 units before the thing it holds. Hanging arms bent like handles: keep the wrist 235 or more from the shoulder. A head that looks nowhere: nod it.
"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import need
import numpy as np, cv2

# ------------------------------------------------------------------ small geometry
R = 2.                                                       # pixels to a unit where areas are joined
def _c(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) / 255 for i in (0, 2, 4))
    return tuple(float(v) for v in c)
def _dim(c, k): return tuple(max(0., min(1., v * k)) for v in _c(c))
def _mix(a, b, t): return tuple(p * (1 - t) + q * t for p, q in zip(_c(a), _c(b)))
def _dir(deg): a = math.radians(deg); return np.array([math.sin(a), math.cos(a)])      # 0 = up, 90 = forward
def _rot(p, a, c): a = math.radians(a); return np.asarray(p, float) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + np.asarray(c, float)
def _oval(x, y, a, b, n=13): w = np.linspace(0, 2 * math.pi, n)[:-1]; return np.stack([x + a * np.cos(w), y + b * np.sin(w)], 1)
def _spline(a, b, c, d, t): return .5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3)
def curve(p, n=24):
    """Smooth line through points."""
    p = np.asarray(p, float)
    if len(p) < 3: return np.array([p[0] + (p[-1] - p[0]) * t for t in np.linspace(0, 1, 6)])
    P = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); k = max(2, n // (len(p) - 1)); t = np.linspace(0, 1, k + 1)[:-1, None]
    return np.vstack([_spline(*P[i-1:i+3], t) for i in range(1, len(P) - 2)] + [p[-1:]])
def closed(p, k=6):
    """Smooth closed outline through points."""
    p = np.asarray(p, float); n = len(p); t = np.linspace(0, 1, k + 1)[:-1, None]
    return np.vstack([_spline(p[i-1], p[i], p[(i+1) % n], p[(i+2) % n], t) for i in range(n)])
def _mask(polys, pad=30):
    A = np.vstack(polys); o = np.floor(A.min(0) - pad); s = ((A.max(0) + pad - o) * R).astype(int) + 1
    m = np.zeros((s[1], s[0]), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.round((np.asarray(p) - o) * R * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    return m, o
def _outline(m, o, soft=2.5, most=70, eps=.35):
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return None
    c = max(cs, key=cv2.contourArea)
    if cv2.contourArea(c) < 60 * R: return None
    c = c[:, 0].astype(float); C = np.vstack([c, c[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    n = max(48, int(d[-1] / R)); q = np.linspace(0, d[-1], n, endpoint=False)
    c = np.stack([np.interp(q, d, C[:, 0]), np.interp(q, d, C[:, 1])], 1)
    if soft:
        k = np.exp(-.5 * (np.arange(-12, 13) / soft) ** 2); k /= k.sum(); w = np.vstack([c[-12:], c, c[:12]])
        c = np.stack([np.convolve(w[:, i], k, 'valid') for i in (0, 1)], 1)
    c = c / R + o; e = eps
    while True:
        a = cv2.approxPolyDP(c.astype(np.float32).reshape(-1, 1, 2), e, True)[:, 0]
        if len(a) <= most: break
        e *= 1.25
    return a.astype(float) if len(a) >= 14 else c[np.linspace(0, len(c), 24, endpoint=False).astype(int)]
def join(polys, soft=2.5):
    """One outline round several shapes that overlap."""
    return _outline(*_mask([np.asarray(p, float) for p in polys]), soft)
def tube(mid, left, right=None):
    """A limb: a middle line and its half width on either side at every point. Gives the pieces and both edges."""
    mid = np.asarray(mid, float); left = np.broadcast_to(np.asarray(left, float), len(mid)); right = left if right is None else np.broadcast_to(np.asarray(right, float), len(mid))
    t = np.gradient(mid, axis=0); t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1)
    a = mid + n * left[:, None]; b = mid - n * right[:, None]
    q = [np.array([a[i], a[i+1], b[i+1], b[i]]) for i in range(len(mid) - 1)]
    q += [_oval(*mid[i], *[min(left[i], right[i]) * .94] * 2) for i in range(1, len(mid) - 1, 2)]
    return q, a, b
def band(mid, w):
    """A strap or stem as one outline."""
    _, a, b = tube(mid, w); return np.vstack([a, b[::-1]])

# ------------------------------------------------------------------ the body, in units: a grown person is 750, a head 100
SEC = {  # height, half width across, half depth, how far forward
 'man':   [(360,54,44,-6),(395,63,49,-9),(430,61,44,-4),(470,56,40,3),(520,62,44,4),(565,69,48,4),(600,65,41,-3),(622,46,31,-5),(640,25,22,0)],
 'woman': [(360,56,46,-8),(395,67,50,-11),(430,60,42,-5),(470,46,34,2),(520,52,40,5),(560,58,48,9),(598,55,37,-3),(620,38,28,-5),(640,21,19,0)]}
ARM = (133, 112); LEG = (182, 172)
AW = [(0,27,27),(.15,26,26),(.32,22,22),(.5,17,17),(.62,19,18),(.8,14,14),(1,10.5,10.5)]                      # bare arm
LW = [(0,46,44),(.12,42,42),(.3,36,34),(.5,24,24),(.62,19,30),(.72,17,29),(.86,13,18),(1,13,14)]               # bare leg: front, back
TOPS = {'coat':13,'jacket':11,'cardigan':8,'jumper':8,'waistcoat':7,'shirt':5,'blouse':5,'tshirt':4,'dress':4}
LOW = {'trousers':7,'jeans':4.5,'leggings':1.5,'shorts':8}
SKIN = '#d9a07c'; HAIRC = '#4a3227'

def _ik(a, b, l0, l1, side):
    """The joint between a and b; side +1: it lies to the left of the way from a to b. Gives joint and end."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d) + 1e-9; m = (l0 + l1) * .998
    if L > m: b = a + d * m / L; L = m; d = b - a
    x = (L*L + l0*l0 - l1*l1) / (2*L); h = math.sqrt(max(0, l0*l0 - x*x)); u = d / L
    return a + u * x + np.array([-u[1], u[0]]) * h * side, b
def _limb(a, j, b, table, ease, to=1., hem=None):
    """A limb from a over the joint j to b, wide as the table says (first number: left of the way) plus the ease of the cloth. to: where the cloth ends."""
    l0, l1 = np.hypot(*(j - a)), np.hypot(*(b - j)); u0, u1 = (j - a) / (l0 + 1e-9), (b - j) / (l1 + 1e-9); r = min(26, l0 * .3, l1 * .3)
    p0, p1 = j - u0 * r, j + u1 * r
    q = np.array([a + u0 * t for t in np.linspace(0, l0 - r, 9)] + [(1-t)**2 * p0 + 2*t*(1-t) * (j * .72 + (p0 + p1) * .14) + t*t * p1 for t in np.linspace(.12, .88, 7)] + [j + u1 * t for t in np.linspace(r, l1, 9)])
    s = np.r_[np.linspace(0, .5 * (1 - r / l0), 9), np.linspace(.5 - .4 * r / l0, .5 + .4 * r / l1, 7), np.linspace(.5 + .5 * r / l1, 1, 9)]
    T = np.array(table); f = np.interp(s, T[:, 0], T[:, 1]) + ease; k = np.interp(s, T[:, 0], T[:, 2]) + ease
    if hem: w = np.clip((s - .5) / .5, 0, 1); f = f * (1 - w) + hem * w; k = k * (1 - w) + hem * w
    turn = u0[0] * u1[1] - u0[1] * u1[0]; g = min(1., abs(turn) * 1.3) * min(1, ease / 6)
    puff = g * (7 * np.exp(-((s - .40) / .05) ** 2) + 6 * np.exp(-((s - .60) / .05) ** 2) - 2 * np.exp(-((s - .5) / .03) ** 2))
    if turn > 0: f = f + puff
    else: k = k + puff
    if to < 1:
        m = s <= to; end = [np.interp(to, s, z) for z in (q[:, 0], q[:, 1], f, k)]; q = np.vstack([q[m], [end[:2]]]); f = np.r_[f[m], end[2]]; k = np.r_[k[m], end[3]]; s = np.r_[s[m], to]
    pcs, A, B = tube(q, f, k); L = []
    if g > .3 and to > .6 and ease > 2.5:                    # creases run out of the inner bend
        inn = A if turn > 0 else B; i = int(np.argmin(abs(s - .5))); c = inn[i]
        for z, ln in ((i - 3, .33), (i + 2, .22))[:1 + (g > .75)]: L.append(curve([c * .9 + q[i] * .1, c * .45 + q[z] * .55, q[z] + (q[z] - inn[z]) * ln], 8))
    return dict(pcs=pcs, mid=q, s=s, A=A, B=B, lines=L)

# ------------------------------------------------------------------ hands: wrist at 0,0, fingers to the right, thumb up
HANDS = {
 'relaxed': dict(o=[(-3,10),(14,14),(30,16),(44,13),(55,6),(64,-4),(66,-13),(60,-16),(53,-11),(47,-13),(36,-17),(20,-15),(-3,-10)],
   t=[(8,11),(22,17),(35,19),(47,14),(50,8),(45,5),(33,9),(20,7)], l=[[(40,-3),(50,-5),(58,-11)],[(36,-9),(44,-9),(51,-12)]], at=(46,0)),
 'grip': dict(o=[(-3,10),(12,15),(28,19),(41,17),(50,10),(53,0),(51,-11),(44,-19),(31,-20),(16,-15),(-3,-10)],
   t=[(10,14),(24,21),(37,20),(46,12),(43,6),(32,9),(20,8)], l=[[(52,4),(42,4),(34,2)],[(52,-4),(42,-4),(33,-5)],[(49,-12),(40,-11),(32,-11)]], at=(40,0)),
 'hold': dict(o=[(-3,9),(14,11),(30,6),(46,5),(60,10),(68,20),(74,19),(75,8),(67,-4),(52,-12),(30,-17),(12,-14),(-3,-10)],
   t=[(8,9),(20,17),(31,28),(40,34),(46,30),(41,19),(31,7),(18,3)], l=[[(40,-2),(56,2),(68,12)],[(36,-8),(52,-6),(64,1)]], at=(48,16)),
 'pinch': dict(o=[(-3,10),(16,15),(34,15),(50,10),(64,2),(70,-5),(65,-9),(54,-5),(50,-12),(40,-19),(24,-17),(-3,-10)],
   t=[(12,-6),(28,-12),(46,-14),(62,-12),(66,-8),(60,-4),(44,-4),(26,0)], l=[[(36,4),(50,1),(60,-4)],[(34,-14),(42,-11),(50,-11)]], at=(70,-8)),
 'flat': dict(o=[(-3,10),(18,15),(38,15),(58,12),(74,7),(81,2),(76,-3),(80,-7),(72,-11),(50,-13),(26,-15),(-3,-10)],
   t=[(8,11),(20,21),(33,28),(43,30),(46,25),(37,17),(28,10)], l=[[(46,7),(74,4)],[(46,0),(76,-3)],[(44,-6),(70,-8)]], at=(50,4)),
 'lay': dict(o=[(-6,10),(10,13),(30,12),(50,7),(70,1),(80,-5),(75,-10),(40,-11),(10,-11),(-6,-10)], t=[(8,3),(24,0),(40,-4),(51,-8),(45,-11),(24,-11),(8,-9)], l=[[(48,3),(62,-1),(74,-6)]], at=(50,0)),
 'point': dict(o=[(-3,10),(16,15),(34,16),(54,12),(76,8),(80,4),(76,1),(56,2),(55,-5),(52,-13),(42,-18),(26,-18),(-3,-10)],
   t=[(10,10),(22,16),(36,17),(44,12),(41,7),(28,8)], l=[[(54,2),(42,2),(34,0)],[(54,-6),(42,-6),(34,-7)]], at=(80,4))}

# ------------------------------------------------------------------ heads: chin at 0, crown at 100, looking right
FACE = {
 'side': dict(o=[(26,92),(36,78),(39,66),(39,60),(35,55),(41,47),(46.5,40),(45.5,36.5),(39,34),(38,30),(41,27),(38,23.5),(40,20),(36,15),(37,8),(33,2),(24,0),(10,6),(-2,13),(-8,26),(-20,28),(-38,44),(-42,66),(-34,88),(-10,99),(12,99)],
   ear=[(-6,49,1)], eye=[(29,53,3.0,3.4)], brow=[[(26,62),(32,65),(38,62)]], cheek=(22,38), line=[[(40,35.5),(41,39),(44,41)],[(29,24.5),(34,23),(38,24)],[(24,55),(29,57.5),(33.5,55)]], old=[(24,40),(22,30),(24,22)]),
 'q': dict(o=[(25,92),(33,78),(35,66),(32,57),(33,48),(31,36),(27,22),(22,8),(14,0),(4,0),(-10,7),(-24,20),(-30,34),(-36,46),(-40,66),(-34,88),(-12,99),(10,99)],
   ear=[(-29,46,1)], eye=[(4,52,2.9,3.5),(25,52,2.3,3.4)], brow=[[(-4,60),(3,64.5),(11,62)],[(21,62),(26,64.5),(31,61)]], cheek=(-9,35), line=[[(18,56),(22,45),(26,38),(21,34),(14,35)],[(5,21),(13,18.5),(21,21.5)],[(-2,54),(4,57),(10,54)],[(21,54.5),(25.5,57),(29.5,54)]], old=[(2,38),(-1,28),(2,20)]),
 'qb': dict(o=[(22,92),(29,78),(32,64),(30,57),(33,49),(31,38),(26,26),(20,14),(8,14),(-10,20),(-34,34),(-41,56),(-38,84),(-14,99),(8,99)], ear=[(11,48,-1)], eye=[], brow=[], line=[]),
 'back': dict(o=[(0,100),(20,97),(34,84),(38,62),(34,40),(24,22),(0,16),(-24,22),(-34,40),(-38,62),(-34,84),(-20,97)], ear=[(38,48,-1),(-38,48,1)], eye=[], brow=[], line=[])}
CAP = {  # the hair that lies on the skull; the front edge first, then round the back
 'side': [(34,84),(26,80),(18,72),(13,60),(7,46),(3,60),(-6,64),(-14,56),(-15,40),(-16,28),(-26,20),(-36,30),(-45,48),(-48,70),(-40,92),(-20,106),(6,108),(26,102),(37,92)],
 'q': [(31,86),(20,82),(4,80),(-10,72),(-20,60),(-23,46),(-27,58),(-35,56),(-37,40),(-44,54),(-46,74),(-38,94),(-18,107),(8,108),(26,102),(35,93)],
 'qb': [(29,86),(24,74),(19,62),(16,48),(13,60),(5,60),(2,46),(4,32),(-2,18),(-18,15),(-34,24),(-45,44),(-48,68),(-42,92),(-20,107),(6,108),(24,102),(33,92)],
 'back': [(0,108),(24,104),(40,86),(43,62),(37,44),(31,30),(20,17),(0,13),(-20,17),(-31,30),(-37,44),(-43,62),(-40,86),(-24,104)]}
RIM = {'side': [(8,62),(4,48),(0,60),(-10,62),(-15,46),(-16,28),(-26,20),(-38,32),(-45,50),(-44,64),(-30,70),(-10,70)],
 'q': [(-14,64),(-21,58),(-23,46),(-28,56),(-36,54),(-38,40),(-44,52),(-45,64),(-34,70)],
 'qb': [(21,64),(16,50),(12,60),(4,60),(2,44),(0,22),(-18,15),(-36,26),(-46,46),(-44,64),(-26,72),(0,72)],
 'back': [(41,64),(37,44),(30,28),(18,17),(0,14),(-18,17),(-30,28),(-37,44),(-41,64),(-24,72),(0,74),(24,72)]}
BOB = {'side': [(35,86),(24,82),(17,66),(15,44),(13,24),(8,8),(-12,4),(-34,6),(-46,14),(-51,40),(-50,70),(-41,93),(-20,107),(6,109),(27,102),(38,92)],
 'q': [(32,86),(18,84),(0,78),(-12,62),(-14,40),(-12,20),(-18,6),(-34,4),(-46,12),(-50,38),(-49,72),(-40,94),(-18,108),(8,109),(27,102),(36,92)],
 'qb': [(31,86),(28,70),(27,48),(25,26),(20,8),(-4,3),(-28,5),(-44,12),(-51,40),(-50,70),(-42,93),(-20,108),(6,109),(25,102),(34,92)],
 'back': [(0,109),(25,105),(43,86),(48,58),(47,28),(40,8),(18,3),(-18,3),(-40,8),(-47,28),(-48,58),(-43,86),(-25,105)]}
LONG = {'side': [(35,86),(24,82),(16,66),(10,46),(4,22),(-2,-6),(-6,-44),(-14,-74),(-30,-82),(-48,-72),(-55,-36),(-53,10),(-50,60),(-42,92),(-20,107),(6,109),(27,102),(38,92)],
 'q': [(32,86),(18,84),(0,78),(-12,62),(-16,38),(-16,10),(-14,-24),(-18,-56),(-32,-66),(-47,-54),(-53,-12),(-51,40),(-49,72),(-40,94),(-18,108),(8,109),(27,102),(36,92)],
 'qb': [(31,86),(27,70),(24,48),(22,20),(24,-16),(20,-54),(8,-78),(-14,-84),(-36,-74),(-48,-40),(-51,10),(-50,60),(-42,93),(-20,108),(6,109),(25,102),(34,92)],
 'back': [(0,109),(25,105),(42,86),(46,56),(46,10),(42,-40),(28,-72),(0,-80),(-28,-72),(-42,-40),(-46,10),(-46,56),(-42,86),(-25,105)]}
COMB = {'side': [[(24,96),(0,100),(-24,92),(-38,72)],[(20,86),(0,88),(-22,78),(-34,56)]], 'q': [[(24,96),(4,98),(-20,90),(-36,72)],[(4,82),(-14,84),(-30,70)]],
 'qb': [[(22,96),(2,99),(-22,90),(-38,66)],[(14,74),(0,80),(-16,60),(-20,34)]], 'back': [[(4,104),(10,76),(8,40)],[(-10,102),(-24,76),(-24,42)]]}
KINDS = ('short', 'crop', 'bob', 'long', 'bun', 'ponytail', 'braid', 'curly', 'bald')

def _hair(kind, v, swing=0.):
    """Parts of the hair in head units: (name, outline, lines, lies over the skull?)."""
    cap = np.array(CAP[v], float); m = np.array([-4, 60.]); comb = COMB[v]; bx = {'side': -40, 'q': -34, 'qb': -30, 'back': 0}[v]; F = v != 'back'
    if kind == 'bald': return [('hair', RIM[v], [], 1)]
    if kind == 'crop': return [('hair', m + (cap - m) * .965, [], 1)]
    if kind == 'short': return [('hair', cap, comb[:1], 1)]
    if kind == 'curly':
        c = closed(cap, 5); a = np.arange(len(c)); out = a >= (50 if F else 0); up = np.clip((c[:, 1] - 28) / 30, 0, 1); k = 1 + out * up * (.16 + .055 * np.sin(a * 1.05))
        return [('hair', m + (c - m) * k[:, None], [[(x + 9 * math.cos(t), y + 7 * math.sin(t)) for t in np.linspace(.3, 3.6, 7)] for x, y in ((-26, 84), (0, 96), (-34, 58), (12, 88) if F else (22, 70))], 1)]
    if kind == 'bob': return [('hair', BOB[v], comb[:1] + [[(bx * .5, 60), (bx * .6, 34), (bx * .55, 12)]], 1)]
    if kind == 'long':
        s = swing; return [('hair', [(x + s * max(0, 30 - y) / 100, y) for x, y in LONG[v]], comb[:1] + [[(bx * .55 + s * .2, 40), (bx * .7 + s * .5, -10), (bx * .75 + s, -58)], [(bx * .9 + 8 * F, 30), (bx * 1.05 + s * .6, -20), (bx + s, -50)]], 1)]
    o = [('hair', m + (cap - m) * .975, comb, 1)]; over = v in ('back', 'qb')
    if kind == 'bun':
        x, y = {'side': (-47, 84), 'q': (-36, 100), 'qb': (-36, 84), 'back': (0, 88)}[v]
        o.insert(over, ('bun', _oval(x, y, 19, 17), [[(x-12,y+4),(x,y+10),(x+11,y+3)], [(x-10,y-6),(x+2,y-2),(x+12,y-7)]], over))
    else:
        s = swing - (14 if v == 'side' else 6 if F else 0); pl = kind == 'ponytail'
        x, y = ({'side': (-44, 72), 'q': (-42, 66), 'qb': (-30, 68), 'back': (0, 66)} if pl else {'side': (-40, 36), 'q': (-36, 32), 'qb': (-22, 26), 'back': (0, 26)})[v]; s *= 1 if pl else .4
        q = curve([(x, y), (x + s * .75, y - 24), (x + s * 1.15, y - 62), (x + s * 1.2, y - 108)], 21); t = np.linspace(0, 1, len(q))
        w = 6 + 12 * np.sin(np.pi * np.clip(t * .9 + .08, 0, 1)) ** .8 if pl else 10 - 3 * t + 2.2 * np.sin(t * 26); _, a, b = tube(q, w)
        o.insert(over, ('tail', np.vstack([a, b[::-1]]), [q[2:-3]] if pl else [[b[i], q[i+1], a[i]] for i in range(2, len(q) - 2, 3)], over))
    return o

# ------------------------------------------------------------------ poses (y upwards, ground at 0)
P = {}
def pose(name, **k): P[name] = k
def A(x, y, elbow=-1, hand='relaxed', ha=0, t=1, f=1., j=None): return dict(w=(x, y), e=elbow, hand=hand, ha=ha, t=t, f=f, j=j)
def G(x, y, foot=0, knee=1, f=1., view=None): return dict(a=(x, y), foot=foot, k=knee, f=f, view=view)
pose('stand', turn=62, hip=(4, 386), spine=(-3, 1, -1), neck=8, nod=-4, near=A(8, 556, -1, 'grip', 40, 1, .8), far=A(64, 366), nleg=G(-14, 35), fleg=G(44, 37), free=A(-24, 362))
pose('walk', turn=90, hip=(0, 372), spine=(3, 3, 1), neck=16, nod=0, near=A(30, 366, -1, 'grip', -6), far=A(-80, 380), nleg=G(-108, 66, -38), fleg=G(98, 40, 16), thing='bag')
pose('walk_away', turn=162, hip=(0, 386), spine=(1, 1, 0), neck=4, nod=0, near=A(80, 366, 1), far=A(-78, 368, -1), nleg=G(28, 35), fleg=G(-30, 88, -50, -1, .865))
pose('throw', turn=80, hip=(48, 304), spine=(20, 30, 30), neck=36, nod=12, near=A(-88, 352, j=(20, 384), hand='pinch', ha=4), far=A(366, 486, -1, 'relaxed', -4), nleg=G(-166, 58, -34), fleg=G(158, 35), thing='stone')
pose('thrown', turn=80, hip=(84, 306), spine=(26, 36, 36), neck=38, nod=8, near=A(348, 366, j=(252, 412), hand='relaxed', ha=12), far=A(104, 372, j=(66, 470), hand='relaxed'), nleg=G(-134, 62, -42), fleg=G(176, 35), thing='flying')
pose('sit_look', turn=128, hip=(0, 152), spine=(-2, 12, 18), neck=8, nod=-2, near=A(166, 232, -1, 'relaxed', -16), far=A(196, 246, -1, 'relaxed', -10), nleg=G(152, 36), fleg=G(206, 38, 4), thing='step')
pose('reach', turn=112, hip=(0, 412), spine=(2, 0, 4), neck=0, nod=-20, near=A(122, 874, -1, 'flat', 6), far=A(112, 560, -1, 'flat', 20), nleg=G(-14, 66, -38), fleg=G(20, 62, -34), thing='shelf', rise=(8, 22))
pose('water', turn=72, hip=(-4, 386), spine=(4, 7, 9), neck=24, nod=16, near=A(92, 470, -1, 'grip', -10), far=A(74, 372, -1, 'hold', 70), nleg=G(-34, 35), fleg=G(34, 36), thing='can')
pose('kneel', turn=84, hip=(0, 216), spine=(6, 12, 16), neck=30, nod=22, near=A(116, 350, -1, 'pinch', 4), far=A(134, 312, -1, 'hold', -4), nleg=G(-150, 82, -62), fleg=G(128, 35), thing='find')
pose('sit_table', turn=80, hip=(0, 246), spine=(2, 6, 8), neck=18, nod=6, near=A(140, 410, -1, 'grip', -14), far=A(176, 360, -1, 'flat', 4), nleg=G(150, 35), fleg=G(196, 37, 6), thing='table')
pose('sit_wall', turn=76, hip=(0, 296), spine=(-2, 10, 18), neck=32, nod=20, near=A(104, 446, -1, 'grip', 8), far=A(118, 440, -1, 'hold', 0), nleg=G(152, 64, -10), fleg=G(196, 76, -4), thing='wall')
pose('lean_table', turn=80, hip=(-40, 380), spine=(24, 34, 32), neck=48, nod=6, near=A(122, 346, j=(112, 455), hand='lay', ha=84), far=A(196, 366, -1, 'point', 4), nleg=G(-84, 35), fleg=G(-14, 36), thing='papers')
pose('photograph', turn=84, hip=(-2, 385), spine=(-4, 0, 5), neck=16, nod=2, near=A(82, 620, j=(62, 512), hand='hold'), far=A(112, 624, j=(86, 520), hand='hold'), nleg=G(-48, 35), fleg=G(42, 35), thing='camera')
pose('cycle', turn=88, hip=(-72, 436), spine=(16, 20, 20), neck=22, nod=-2, near=A(140, 486, -1, 'grip', 10), far=A(146, 490, -1, 'grip', 8), nleg=G(22, 100, -10), fleg=G(-54, 232, -14), thing='bicycle')
pose('cook', turn=76, hip=(-4, 386), spine=(3, 6, 8), neck=24, nod=18, near=A(92, 422, -1, 'grip', 8), far=A(126, 470, -1, 'grip', -14), nleg=G(-34, 35), fleg=G(28, 36), thing='stove')
pose('carry', turn=82, hip=(0, 380), spine=(-6, -5, 0), neck=12, nod=2, near=A(104, 424, -1, 'hold', 14), far=A(176, 470, -1, 'flat', 40), nleg=G(-62, 50, -18), fleg=G(62, 36, 8), thing='box')
pose('stroll', turn=48, hip=(0, 382), spine=(1, 3, 4), neck=10, nod=4, near=A(46, 476, j=(-28, 486), hand='grip'), far=A(74, 366, j=(66, 480)), nleg=G(-40, 48, -18), fleg=G(50, 36, 6))
pose('lead', turn=122, hip=(0, 380), spine=(2, 2, 2), neck=12, nod=8, near=A(74, 372, -1, 'grip'), far=A(-66, 368, -1), nleg=G(62, 38, 10), fleg=G(-66, 62, -34))
pose('rail', turn=140, hip=(-22, 378), spine=(10, 18, 18), neck=8, nod=0, near=A(134, 486, -1, 'relaxed', -14, 1, .92), far=A(150, 488, j=(52, 494)), nleg=G(-6, 35), fleg=G(-62, 38, -8), thing='railing', arms='under')
pose('hand_up', turn=104, hip=(0, 380), spine=(2, 2, 0), neck=6, nod=-8, near=A(-20, 700, -1, 'grip'), far=A(60, 380), nleg=G(-70, 58, -30), fleg=G(70, 38, 12))

# ------------------------------------------------------------------ the figure
def _shade(o, L, d):
    """The side away from the light: the outline less itself moved towards the light."""
    m, z = _mask([o]); v = np.asarray(L, float); v = v / (np.hypot(*v) + 1e-9) * d * R
    s = cv2.subtract(m, cv2.warpAffine(m, np.float32([[1, 0, v[0]], [0, 1, v[1]]]), m.shape[::-1]))
    r = max(3, int(d * .42 * R)) | 1; return _outline(cv2.morphologyEx(s, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))), z, 2.2, 60)

def figure(pose='stand', x=0, y=0, h=200, flip=False, clothes=None, hair='short', skin=SKIN, age=35, build='man', light=(-1, -1), hair_colour=None, things=True, nod=0, reach=None):
    """The parts of one person, back to front. See the manual above."""
    if pose == 'hand_hold': return hand(next((t for t in ('phone', 'card', 'stone', 'cup') if t in (clothes or {})), 'phone'), x, y, h, flip, clothes, skin, light)
    Q = P[pose]; cl = dict(clothes or {}); Q = dict(Q, near=Q['free']) if 'free' in Q and 'rucksack' not in cl else Q; T = []; turn = Q['turn']; v = 'q' if turn < 78 else 'side' if turn < 106 else 'qb' if turn < 155 else 'back'
    si, co = math.sin(math.radians(turn)), math.cos(math.radians(turn)); Li = (-light[0] if flip else light[0], -light[1])
    old = age >= 68; child = age < 13; behind = turn > 118
    if hair_colour is None: hair_colour = '#cfcac2' if old else HAIRC
    sex, fat = build if isinstance(build, (tuple, list)) else (build, 0)
    if sex in ('slim', 'broad', 'heavy'): sex, fat = 'man', {'slim': -5, 'broad': 5, 'heavy': 12}[sex]
    woman = sex == 'woman'; fat -= 3 * child; sec = np.array(SEC['man' if child else sex], float)
    sec[:, 1:3] += fat * np.array([.4,.7,1,1.3,1,.6,.3,.2,.2])[:, None]; sec[2:5, 3] += max(0, fat) * .7
    if child: sec[3, 1:3] += 5; sec[4:8, 1] -= 5
    if not any(k in cl for k in TOPS): cl['shirt'] = '#8fa3ad'
    worn = [k for k in TOPS if k in cl]; over = worn[0]; inner = worn[1] if len(worn) > 1 else None
    low = next((k for k in LOW if k in cl), None); skirt = next((k for k in ('dress', 'skirt') if k in cl), None)
    if low is None and not skirt: low = 'trousers'; cl[low] = '#3c4658'
    ease = TOPS[over]; tc = _c(cl[over]); sk = _c(skin); sleeve = cl.get('sleeves', {'tshirt': 'short', 'dress': 'short', 'waistcoat': None}.get(over, 'long'))
    shoe = next((k for k in ('boots', 'shoes', 'trainers') if k in cl), 'trainers'); shc = _c(cl.get(shoe, '#e9e4da'))
    # ---- the spine and the edges of the body
    sp = list(Q['spine']); hd = Q['neck']; nd = Q['nod'] + nod
    if old: sp = [sp[0] + 1, sp[1] + 5, sp[2] + 9]; hd += 12; nd -= 2
    hy = np.array([360, 385, 470, 560, 640.]); ang = np.array([sp[0], sp[0], (sp[0] + sp[1]) / 2, (sp[1] + sp[2]) / 2, sp[2]]); tilt = lambda yy: np.interp(yy, hy, ang)
    H = np.array(Q['hip'], float); ys = np.arange(385, 641, 5.); pts = np.vstack([H, H + np.cumsum([5 * _dir(tilt(z + 2.5)) for z in ys[:-1]], axis=0)])
    ys = np.r_[340, ys]; pts = np.vstack([H - 45 * _dir(sp[0]), pts]); at = lambda yy: np.array([np.interp(yy, ys, pts[:, 0]), np.interp(yy, ys, pts[:, 1])])
    def side(yy, s, e=0.):
        """The edge of the body at a height: s +1 the front, -1 the back."""
        a, b, c = (np.interp(yy, sec[:, 0], sec[:, i]) for i in (1, 2, 3)); return at(yy) + _dir(tilt(yy) + 90) * (c * si + s * math.hypot((a + e) * co, (b + e) * si))
    def body(y0, y1, e): z = np.linspace(y0, y1, 16); return np.vstack([[side(q, 1, e) for q in z], [side(q, -1, e) for q in z[::-1]]])
    sw, hw = (50, 34) if child else (52, 40) if woman else (60, 38); u = _dir(tilt(604) + 90)
    Sn = at(604) - u * (co * sw + 3 * si) + np.array(Q.get('rise', (0, 0))); Sf = at(604) + u * (co * sw + 2 * si); Hn = H + (-co * hw - 6 * si, 0); Hf = H + (co * hw - 4 * si, 0)
    def put(name, o, colour, along=0., mid=None, lines=(), soft=2.5, far=False, raw=False, limb=None, thing=False):
        o = np.asarray(o, float) if raw else join(o if isinstance(o, list) else [o], soft)
        if o is not None: T.append(dict(name=name, outline=o, colour=_dim(colour, .84 if far else 1), along=along, lines=[np.asarray(l, float) for l in lines], mid=mid, far=far, limb=limb, thing=thing))
    deg = lambda d: math.degrees(math.atan2(d[1], d[0]))
    prop = _Things(put, cl, Q.get('thing') if things else None, H)

    def arm(which):
        far = which == 'far'; q = Q[which]; S = Sf if far else Sn; k = q['f'] * (.93 if child else 1)
        R = (reach or {}).get(which); w, j = (R[:2], R[2:]) if R is not None else (q['w'], q['j']); E, W = (np.array(j, float), np.array(w, float)) if j else _ik(S, w, ARM[0] * k, ARM[1] * k, q['e']); fore = W - E; ha = deg(fore) + q['ha']; K = HANDS[q['hand']]
        ts = q['t']; ts = 1 if fore[1] < -40 and abs(fore[0]) < 60 else -ts if abs(deg(fore)) > 120 else ts; z = (.9 if woman else 1) * (.88 if child else 1)
        pl = lambda pp: _rot(np.asarray(pp, float) * [z, z * ts], ha, W); thin = .86 if woman or child else 1; bare = [(a, b * thin, c * thin) for a, b, c in AW]
        if sleeve != 'long': a = _limb(S, E, W, bare, 0); put('arm', a['pcs'], sk, deg(W - S), a['mid'], far=far, limb=which)
        if sleeve:
            a = _limb(S, E, W, bare, ease * (1.05 if sleeve == 'long' else 1.5), .985 if sleeve == 'long' else .34); L = a['lines']; m = a['mid']
            if sleeve == 'long': L = L + [np.array([a['A'][-2], m[-2] + (m[-2] - m[-3]) * .15, a['B'][-2]])]
            put('sleeve', a['pcs'], tc, deg(W - S), m, L, far=far, limb=which)
        return dict(hand=lambda: put('hand', closed(pl(K['o']), 4), sk, ha, None, [curve(pl(l), 6) for l in K['l']], raw=True, far=far, limb=which),
                    thumb=lambda: put('hand', closed(pl(K['t']), 4), _dim(sk, 1.04), ha, raw=True, far=far, limb=which), at=pl(K['at']), ha=ha, wrist=W)

    def leg(which, seat):
        far = which == 'fleg'; q = Q[which]; hp = Hf if far else Hn; K, An = _ik(hp, q['a'], LEG[0] * q['f'], LEG[1] * q['f'], q['k']); d = deg(An - hp)
        n = .92 if abs(co) > .4 else 1; tab = [(a, b + fat * .8 * (1 - a), c + fat * .8 * (1 - a)) for a, b, c in ([(a, (b + c) / 2 * .92, (b + c) / 2 * .92) for a, b, c in LW] if turn > 150 else [(a, b * n, c * n) for a, b, c in LW])]
        fa = q['foot']; hi = 38 if shoe == 'boots' else 10; ln = (.62 + .38 * si) * (.92 if woman else 1)
        if (q['view'] or ('end' if si < .4 else 'side')) == 'side':
            up = [(-19,hi),(17,hi),(18,6),(26,-4),(44,-11),(62,-16),(76,-21),(81,-29),(78,-35),(40,-35),(10,-34),(-24,-35),(-29,-28),(-27,-10),(-22,2)]
            so = [(-30,-28),(10,-28),(40,-29),(82,-28),(82,-34),(76,-37),(30,-36),(8,-35),(-8,-37),(-28,-37),(-31,-33)]
            li = [[(22,-3),(30,-14)],[(32,-8),(39,-17)]] if shoe != 'boots' else [[(20,8),(4,2),(-8,6)],[(26,-4),(16,-12)]]
        else:                                                  # the foot from behind; lifted, it shows its sole
            up = [(-18,hi),(18,hi),(20,-6),(27,-18),(29,-31),(20,-36),(-16,-36),(-25,-31),(-23,-18),(-19,-6)]; so = [(-25,-30),(29,-30),(29,-37),(-24,-37)]; li = [[(-13,2),(0,-6),(13,2)],[(0,-6),(1,-28)]]; ln = 1.
            if fa < -25: up = [(-18,hi),(18,hi),(22,-6),(26,-20),(20,-30),(-18,-30),(-24,-20),(-20,-6)]; so = [(-16,-18),(0,-13),(16,-18),(20,-34),(18,-46),(25,-62),(22,-80),(6,-88),(-12,-82),(-20,-66),(-17,-46),(-20,-34)]; li = [[(-13,2),(0,-6),(13,2)]]
            fa = 0
        tr = lambda pp: _rot(np.asarray(pp, float) * [ln, 1], fa, An)
        if low in (None, 'leggings', 'shorts'): a = _limb(hp, K, An, tab, 1.5 * (low == 'leggings')); put('leg', a['pcs'], cl.get('leggings', cl.get('tights', skin)), d, a['mid'], far=far, limb=which)
        put('shoe', closed(tr(up), 4), shc, fa, None, [tr(l) for l in li], soft=1.5, far=far, limb=which)
        put('sole', closed(tr(so), 4) if len(so) == 12 else tr(so), _dim(shc, .55) if shoe != 'trainers' else _mix(shc, '#7a7068', .55), fa, soft=1.2, far=far, limb=which)
        if low in ('trousers', 'jeans', 'shorts'):
            s = low == 'shorts'; a = _limb(hp, K, An, tab, LOW[low], .46 if s else .965, None if s else 24 if low == 'jeans' else 27); L = a['lines']; m, A_, B_ = a['mid'], a['A'], a['B']
            if not s: L = L + [curve([A_[-3] * .9 + m[-3] * .1, m[-3] * .8 + B_[-3] * .2 - (0, 5)], 5), curve([B_[-4] * .92 + m[-4] * .08, m[-4] * .7 + A_[-4] * .3 - (0, 3)], 5)]
            put('shorts' if s else 'trousers', a['pcs'] + ([body(374, 478, 3)] if seat else []), cl[low], d, m, L, far=far, limb=which)
        return hp, K, An, tab

    # ---- far arm, far leg, near leg, skirt, neck, body
    prop.back(); hf = arm('far'); hf['hand'](); prop.far(hf); hf['thumb'](); lf = leg('fleg', False)
    if 'rucksack' in cl and co > -.55: _rucksack(put, cl, at, side, tilt, co, si, ease, False)
    ln_ = leg('nleg', True)
    def cloth(name, col, length, e, ytop, more=()):
        es = [z for hp, K, An, tab in (lf, ln_) for a in [_limb(hp, K, An, tab, e, min(1, length))] for z in (a['A'], a['B'])]
        c = cv2.convexHull(np.vstack(es + [body(376, ytop, e * .7)]).astype(np.float32))[:, 0].astype(float); m = (lf[0] + ln_[0]) / 2; d = (es[0][-1] + es[2][-1]) / 2 - m; f = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
        put(name, [c, *more], col, deg(d) if not more else 90 - (sp[0] + sp[1]) / 2, None, [curve([m + d * .35 + f * s * 16, m + d * .7 + f * s * 24, m + d * .97 + f * s * 30], 6) for s in (-1, .25)], soft=5 if not more else 3, limb='body' if more else None)
    long_ = {'coat': .27, 'dress': .47, 'skirt': .5, 'jacket': .06}
    if skirt: cloth(skirt, cl[skirt], cl.get('length', long_[skirt]), 10, 474)
    N0 = at(628); un = _dir(hd); nw = (15.5 if woman else 19) - 3 * child; pn, _, _ = tube([N0 - un * 12, N0, N0 + un * 26, N0 + un * 52, N0 + un * 66], nw, nw * 1.08)
    HP = N0 + un * (36 if child else 44); hs = (.965 if woman else 1.) * (1.27 if child else 1.)
    if not behind: put('neck', pn, _dim(sk, .88), 90 - hd)
    if over in ('coat', 'jacket'): cloth(over, tc, long_[over] if skirt else cl.get('length', long_[over]), ease + 1, 470, [body(380, 636, ease)])
    y0 = 456 if over == 'dress' or cl.get('tucked') or (skirt == 'skirt' and over not in ('coat', 'jacket', 'jumper', 'cardigan')) else 372; L = []
    if over in ('coat', 'jacket', 'cardigan', 'shirt', 'blouse', 'waistcoat') and not behind:
        L.append(curve([side(z, 1, ease) * k + at(z) * (1 - k) for z, k in ((630, .8), (560, .45 + .4 * si), (470, .35 + .5 * si), (max(y0, 380), .35 + .5 * si))], 14))
    elif over in ('coat', 'jacket'): L.append(curve([at(596), at(520) + (2, 0), at(440)], 8))
    a, b = side(478, -1, ease), side(462, 1, ease); L.append(curve([a * .95 + b * .05, a * .72 + b * .28 - (0, 7), a * .52 + b * .48 - (0, 5)], 7))
    if over in ('jumper', 'cardigan'): z = y0 + 13; L.append(np.array([side(z, -1, ease), at(z) - _dir(tilt(z)) * 3, side(z, 1, ease)]))
    if over in ('coat', 'jacket'): T[-1]['lines'] += L; T[-1]['mid'] = np.array([at(z) for z in (400, 470, 540, 610)])
    else: put(over, body(y0, 636, ease), tc, 90 - (sp[0] + sp[1]) / 2, np.array([at(z) for z in (400, 470, 540, 610)]), L, limb='body')
    ib = max(i for i, t in enumerate(T) if t['limb'] == 'body')
    if behind: put('neck', tube([N0 + un * 14, N0 + un * 34, N0 + un * 60], nw)[0], sk, 90 - hd)
    ut = _dir(tilt(640)); hgt = 15 if over in ('coat', 'jacket', 'shirt', 'blouse') else 8
    if inner and not behind: put('collar', np.array([side(616, 1, -1), side(640, 1, 5), at(650) + (nw * .2, 0), at(624)]), cl[inner], 60, soft=1.5)
    if over != 'dress': put('collar', np.array([side(626, -1, 5), side(640, -1, 3) + ut * hgt * .8, at(640) + ut * hgt * (.8 if behind else .35), side(640, 1, 3) + ut * hgt * .1, side(624, 1, 5), at(620)]), _dim(tc, 1.08 if over in ('shirt', 'blouse') else .92), -sp[2], soft=1.8)
    if 'apron' in cl and not behind: _apron(put, cl, side, at, lf, ln_, ease, si)
    if 'rucksack' in cl: _rucksack(put, cl, at, side, tilt, co, si, ease, True)
    if 'bag' in cl: _shoulderbag(put, cl, at, side, Sf, ease)
    def head():
        if 'scarf' in cl and behind: _scarf(put, cl, N0, hd, nw, behind)
        off = np.array([0 if v == 'back' else -6, 24.]); pl = lambda pp: _rot((np.asarray(pp, float) - off) * hs, -nd, HP)
        def fall(pp): pp = np.asarray(pp, float); w = np.clip((45 - pp[:, 1:2]) / 60, 0, 1); return pl(pp) * (1 - w) + _rot((pp - off) * hs, -nd * .35, HP) * w     # hair hangs, though the head nods
        F = FACE[v]; hc = _c(hair_colour); fo = np.array(F['o'], float); hp = _hair(hair, v, Q.get('swing', 0)) if hair and hair != 'none' else []
        if child and v == 'side': fo[:, 0] = np.where((fo[:, 1] < 50) & (fo[:, 0] > 30), 30 + (fo[:, 0] - 30) * .72, fo[:, 0])
        def lay(over_):
            for n, o, l, z in hp:
                if z == over_: put('hair', closed(fall(o), 4), hc, 60 if n == 'hair' and v != 'back' else 90, None, [curve(fall(i), 8) for i in l], soft=1.4)
        def ears():
            for ex, ey, s in F['ear']: put('ear', closed(pl([(ex + s * a_, ey + b_) for a_, b_ in ((6,-9),(1,-12),(-5,-4),(-8,6),(-5,13),(2,14),(7,8),(6,0))]), 4), _dim(sk, .95), 90, None, [curve(pl([(ex + s * 4, ey + 9), (ex - s * 3, ey + 8), (ex - s, ey - 3)]), 5)], raw=True)
        lay(0); put('face', closed(pl(fo), 5), sk, 90 - nd, None, [curve(pl(l), 6) for l in F['line'] + ([F['old']] if old and 'old' in F else [])], soft=1.)
        for e in F['eye']: put('eye', pl(_oval(*e)), '#2a1d1a', raw=True)
        for br in F['brow']: put('brow', band(curve(pl(br), 8), np.linspace(2.2, 1.2, 9)), _dim(hc, .8), raw=True)
        if 'cheek' in F: put('cheek', pl(_oval(*F['cheek'], 8, 6)), _mix(sk, '#d8604a', .22), raw=True)
        if 'beard' in cl and v != 'back':
            be = {'side': [(6,48),(0,30),(-4,14),(6,0),(20,-8),(34,-8),(42,2),(43,14),(39,19),(35,22),(38,26),(43,28),(40,33),(30,32),(20,30),(12,38)], 'q': [(-24,44),(-26,24),(-14,2),(2,-8),(16,-9),(26,2),(30,20),(30,34),(24,30),(14,29),(2,30),(-10,32),(-18,40)], 'qb': [(16,40),(14,22),(16,8),(24,8),(30,22),(32,36),(24,34)]}[v]
            put('beard', closed(pl(be), 4), hc if cl['beard'] is True else cl['beard'], 80, None, [curve(pl(F['line'][1]), 5)] if v != 'qb' else [], soft=1.2)
        if v == 'back': ears()
        elif hair not in ('bob', 'long'): ears()
        lay(1); _headwear(put, cl, pl, v)
        if 'scarf' in cl and not behind: _scarf(put, cl, N0, hd, nw, behind)
    def near():
        hn = arm('near'); prop.near(hn, hf); hn['hand'](); prop.held(hn, hf); hn['thumb'](); prop.front(hn, hf)
    if Q.get('arms') == 'under': keep = T[ib:]; del T[ib:]; near(); T += keep; head()
    elif behind or hair in ('long', 'braid') and pose != 'photograph': near(); head()
    else: head(); near()
    return _screen(T, x, y, h, flip, Li)

def _screen(T, x, y, h, flip, Li, deep=.62):
    k = h / 750.; f = lambda p: None if p is None else np.stack([x + np.asarray(p)[:, 0] * k * (-1 if flip else 1), y - np.asarray(p)[:, 1] * k], 1); out = []
    for t in T:
        s = None
        if t['name'] not in ('eye', 'brow', 'cheek', 'sole', 'line', 'water', 'spoke', 'nail', 'screen', 'drink', 'card'):
            m, _ = _mask([t['outline']], 4); d = cv2.distanceTransform(m, cv2.DIST_L2, 3).max() / R
            if d > 4: s = _shade(t['outline'], (Li[0], 0) if deep < .5 and t['name'] == 'sleeve' else Li, max(2.6, d * (.36 if t['name'] == 'face' else deep)))
        al = t['along'] if flip else -t['along']
        out.append(dict(name=t['name'], outline=f(t['outline']), colour=t['colour'], along=(al + 90) % 180 - 90, shade=f(s), lines=[f(l) for l in t['lines']], middle=f(t['mid']), limb=t['limb'], thing=t['thing'], far=t['far']))
    return out

def hand(thing='phone', x=0, y=0, h=300, flip=False, clothes=None, skin=SKIN, light=(-1, -1)):
    """A hand that holds a phone, card, stone or cup towards us, the arm coming in from below; x, y: the middle of the cut sleeve, h: from there to the top of the phone. thing=None: the empty hand, closed round nothing."""
    cl = dict(clothes or {}); T = []; sk = _c(skin); tc = _c(next((cl[k] for k in TOPS if k in cl), '#8fa3ad')); Li = (-light[0] if flip else light[0], -light[1]); c0 = np.array([0., 420.])
    def put(name, o, c, al=90, li=(), th=False, mid=None): T.append(dict(name=name, outline=np.asarray(o, float), colour=_c(c), along=al, lines=[np.asarray(l, float) for l in li], mid=mid, far=False, limb=None, thing=th))
    tilt = lambda p, a=9: _rot(np.asarray(p, float) - c0, a, c0); rr = lambda cx, cy, w, hh, q: np.vstack([(cx + sx * (w - q), cy + sy * (hh - q)) + q * np.stack([np.cos(t), np.sin(t)], 1) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in [np.radians(np.linspace(a, a + 90, 7))]])
    fy = dict(card=(486, 432, 380, 332)).get(thing, (508, 452, 396, 344)); ex = {'cup': (104, 98, 92, 84), 'stone': (104, 112, 104, 78)}.get(thing, (104, 104, 104, 100))
    for n in (3, 2, 1, 0):
        w = (26, 27.5, 26.5, 22)[n]; q = curve([(-10, fy[n] - 34), (50, fy[n] - 14), (ex[n] + 18, fy[n])], 10); e = q[-1]; u = q[-1] - q[-2]; u /= np.hypot(*u); m = np.array([-u[1], u[0]]); _, a, b = tube(q, w)
        put('finger', tilt(np.vstack([a, [e + u * w * .95 * math.sin(t) + m * w * math.cos(t) for t in np.linspace(.25, math.pi - .25, 9)], b[::-1]])), _dim(sk, (1.03, 1.0, .97, .94)[n]), 20, [tilt(curve([e - u * 5 + m * w * .75, e - u * 1, e - u * 6 - m * w * .7], 6))])
    put('hand', closed([(-66,150),(-70,205),(-88,250),(-116,300),(-130,352),(-128,410),(-90,470),(0,500),(84,498),(100,430),(100,350),(90,280),(76,235),(68,200),(68,150)], 4), sk, 90, [curve([(-60,212),(-10,204),(56,212)], 10), curve([(-34,236),(-52,280),(-50,330)], 8)])
    put('sleeve', np.vstack([curve([(-58,0),(-70,90),(-80,172),(-66,184)], 15), curve([(-66,184),(0,178),(74,184)], 9)[1:], curve([(74,184),(86,170),(94,90),(112,0)], 15)[1:]]), tc, 86, [curve([(-77,146),(0,157),(86,148)], 10), curve([(86,96),(50,80),(24,84)], 7), curve([(-68,64),(-34,46),(-8,48)], 7)])
    at = {'phone': 'side'}.get(thing, 'over')
    if thing == 'phone':
        c = cl.get('phone', '#2a2d33'); put('phone', tilt(rr(4, 548, 97, 200, 22)), c, 90, th=True); put('screen', tilt(rr(4, 548, 87, 189, 14)), cl.get('screen', '#e9eef0'), 90, th=True)
    if thing == 'card': put('card', tilt(rr(6, 520, 104, 158, 8)), cl.get('card', '#cbd8d4'), 90, th=True)
    if thing == 'cup':
        c = _c(cl.get('cup', '#4f8794')); el = lambda cy, a, b, t0, t1, n=17: np.stack([4 + a * np.cos(np.radians(np.linspace(t0, t1, n))), cy + b * np.sin(np.radians(np.linspace(t0, t1, n)))], 1)
        put('cup', tilt(np.vstack([el(604, 112, 24, 180, 360), el(322, 84, 18, 360, 180)]), 4), c, 90, th=True); put('rim', tilt(el(604, 112, 24, 0, 345, 24), 4), _dim(c, 1.25), 0, th=True); put('drink', tilt(el(600, 101, 18, 0, 345, 24), 4), cl.get('drink', '#6b452c'), 0, th=True)
    if thing == 'stone': put('stone', tilt(closed([(-104,470),(-92,540),(-40,584),(30,588),(92,552),(116,488),(98,420),(40,386),(-34,384),(-88,416)], 5)), cl.get('stone', '#7c858c'), 10, [tilt(curve([(-70,540),(-10,556),(60,530)], 9)), tilt(curve([(20,566),(66,540),(88,500)], 8))], True)
    if at == 'side':
        th = [(-69,212),(-92,258),(-120,304),(-133,356),(-134,410),(-132,456),(-130,500),(-122,534),(-106,550),(-90,540),(-84,510),(-84,470),(-80,430),(-72,390),(-56,340),(-50,286),(-62,236)]
        put('thumb', closed(th, 4), _dim(sk, 1.05), 88, [curve([(-128,462),(-116,456),(-104,458)], 6), curve([(-131,392),(-120,384),(-110,385)], 6)])
    else:
        th = [(-69,212),(-92,258),(-119,304),(-133,352),(-129,398),(-112,440),(-90,476),(-62,512),(-34,534),(-8,532),(2,512),(-8,486),(-32,456),(-50,424),(-58,392),(-52,350),(-46,296),(-60,238)]
        put('thumb', closed(th, 4), _dim(sk, 1.05), 58, [curve([(-96,456),(-80,446),(-68,430)], 6), curve([(-90,462),(-76,453),(-62,440)], 6)]); put('nail', closed([(-46,500),(-38,518),(-20,526),(-8,520),(-8,508),(-22,494),(-36,488)], 4), _mix(_dim(sk, 1.12), '#f3d9cf', .45), 50)
    return _screen(T, x, y, h, flip, Li, .42)

def people(scene='arm_in_arm', x=0, y=0, h=200, flip=False, a=None, b=None, light=(-1, -1)):
    """Two people who touch, feet of the first at x, y. a and b: what figure() takes (clothes, hair, age ...). scenes: arm_in_arm, by_the_hand."""
    a, b = dict(a or {}), dict(b or {}); L = (-light[0], light[1]) if flip else light; k = h / 750.
    fig = lambda p, dx, dy, size=1., q=None, **e: figure(p, dx * k, -dy * k, h * size, light=L, **{**(q or {}), **e})
    limb = lambda ps, l, hand=None: [t for t in ps if t['limb'] == l and (hand is None or (t['name'] == 'hand') == hand)]
    but = lambda ps, *l: [t for t in ps if t['limb'] not in l]
    if scene not in ('arm_in_arm', 'by_the_hand'): raise ValueError('people(): arm_in_arm or by_the_hand, not ' + str(scene))
    if scene == 'arm_in_arm':
        A_ = fig('stroll', 48, 4, q=a); B_ = fig('stroll', -48, -6, .93, b, reach={'far': (92, 494)}); o = but(A_, 'near') + limb(B_, 'far', False) + limb(A_, 'near') + but(B_, 'far') + limb(B_, 'far', True)
    else:
        z = b.pop('size', .64); p = np.array([112, 342.]); d = 168; a.setdefault('nod', 8); q = (p - (d, 0)) / z; A_ = fig('lead', 0, 0, q=a, reach={'near': tuple(p)}); b.setdefault('age', 6); B_ = fig('hand_up', d, 0, z, b, reach={'near': tuple(q - (0, 26))}); o = B_ + A_
    m = lambda p: None if p is None else np.stack([x + p[:, 0] * (-1 if flip else 1), y + p[:, 1]], 1)
    return [dict(t, outline=m(t['outline']), shade=m(t['shade']), lines=[m(l) for l in t['lines']], middle=m(t['middle']), along=-t['along'] if flip else t['along']) for t in o]

# ------------------------------------------------------------------ what is worn over the clothes
def _rucksack(put, cl, at, side, tilt, co, si, ease, front):
    c = cl['rucksack']; f = lambda y, t: side(y, 1, ease) * t + side(y, -1, ease) * (1 - t)
    if co < -.55:                                                     # seen from behind it lies on the back
        if front: put('rucksack', closed([f(616, .15), f(622, .5), f(616, .87), f(520, .96), f(430, .92), f(424, .08), f(520, .03)], 5), c, 90, None, [curve([f(540, .05), f(528, .5), f(540, .95)], 8), [f(470, .3), f(470, .7)]], soft=4)
    elif not front:
        u = _dir(tilt(540) + 90); b = lambda y, d, e=0: side(y, -1, e) - u * d
        put('rucksack', closed([b(612, 0), b(612, 40), b(560, 66), b(480, 70), b(430, 52), b(428, 0), b(500, 0, -12)], 5), c, 90, None, [curve([b(560, 64), b(545, 30), b(552, 0)], 6)], soft=4)
    else: put('strap', band(curve([f(622, .2), at(632) + (12 * si, 4), f(590, .8), f(530, .67), f(480, .22)], 20), 6), _dim(c, .85), 80, raw=True)
def _shoulderbag(put, cl, at, side, Sf, ease):
    c = cl['bag']; h = side(400, -1, ease) * .45 + at(400) * .55; put('strap', band(curve([Sf + (0, 26), at(560), h + (0, 30)], 14), 4.5), _dim(c, .8), 60, raw=True)
    z = [h + p for p in ((-44, 34), (36, 40), (42, -38), (-36, -46))]; put('bag', np.array(z), c, 0, None, [curve([z[0] + (2, -4), h, z[1] - (2, 6)], 8)], soft=4)
def _apron(put, cl, side, at, lf, ln, ease, si):
    c = cl['apron']; f = lambda y, t: side(y, 1, ease + 2) * t + side(y, -1, ease + 2) * (1 - t); b = .52 - .1 * si; x0, y0 = ln[1][0] - 6, max(ln[1][1] - 30, 60); x1 = min(max(f(376, 1)[0], lf[1][0] + 30), f(376, 1)[0] + 40)
    put('apron', closed([f(592, .62), f(596, .98), f(540, 1.), f(480, 1.), f(400, 1.03), (x1 + 6, y0 + 8), (x0, y0), f(384, b), f(474, b), f(530, .56)], 4), c, 88, None, [curve([f(474, b), f(468, .75), f(474, 1.)], 7), curve([f(430, .7), f(385, .72) + (4, 0), f(376, .74) + (8, -50)], 7)])
    put('strap', band(curve([f(592, .66), f(618, .6), at(640) + (-4, 6)], 8), 3), _dim(c, .85), 90, raw=True); put('strap', band(curve([f(474, b), f(478, .2), f(480, .02)], 7), 3), _dim(c, .85), 0, raw=True)
def _scarf(put, cl, N0, hd, nw, behind):
    c = cl['scarf']; u, n = _dir(hd), _dir(hd + 90); w = nw + 12; z = [N0 + n * w * a + u * b for a, b in ((-1.02, 4), (-1.08, 20), (-.8, 34), (0, 30), (.8, 26), (1.12, 14), (1.05, -2), (.5, -12), (-.5, -9))]
    if not behind: t = N0 + n * w * .55; o = band(curve([t, t + (10, -50), t + (8, -112)], 9), np.linspace(11, 15, 9)); put('scarf', o, _dim(c, .94), 90, None, [[o[8] + (0, 12), o[9] + (0, 12)]], raw=True)
    put('scarf', closed(z, 5), c, -hd, None, [curve([z[0], N0 + u * 8, z[6]], 7), curve([z[1], N0 + u * 20, z[5]], 7)], raw=True)
def _headwear(put, cl, pl, v):
    if 'glasses' in cl and v in ('side', 'q'):
        gc = '#2e2a2a' if cl['glasses'] is True else cl['glasses']; ring = lambda x, y, a, b: [np.vstack([_oval(x, y, a, b, 17)] * 2)[i:i + 9] for i in (0, 8)]
        for r in ring(30, 52, 6, 9) + [[(-6, 55), (24, 54)]] if v == 'side' else ring(4, 52, 10, 9) + ring(26, 52, 6.5, 9) + [[(-28, 55), (-6, 54)], [(14, 54), (19, 54)]]: put('line', band(pl(r), .95), gc, raw=True)
    if 'hat' in cl:
        c = cl['hat']; put('hat', closed(pl([(-72,72),(-46,84),(0,86),(44,84),(70,76),(74,70),(44,68),(0,66),(-44,66),(-72,66)]), 4), _dim(c, .93), soft=1.2)
        put('hat', closed(pl([(-46,80),(-44,102),(-32,120),(-4,122),(24,119),(37,102),(41,80),(0,76)]), 4), c, soft=1.4); put('band', closed(pl([(-46,79),(-46,90),(0,87),(40,89),(41,79),(0,75)]), 4), _dim(c, .55), raw=True)
    if 'cap' in cl:
        c = cl['cap']; pk = {'side': [(24,80),(48,80),(72,72),(74,68),(54,70),(28,72)], 'q': [(4,78),(30,82),(52,76),(56,69),(36,68),(8,70)], 'qb': [(24,80),(40,80),(52,74),(50,70),(28,72)]}.get(v)
        put('cap', closed(pl([(-49,68),(-48,90),(-32,108),(-4,114),(22,108),(36,94),(38,76),(20,74),(-10,72),(-36,62)]), 4), c, 0, None, [curve(pl([(-4,113),(-12,92),(-12,74)]), 6)], soft=1.4)
        if pk: put('cap', closed(pl(pk), 4), _dim(c, .82), soft=1.)
    if 'beanie' in cl:
        c = cl['beanie']; put('beanie', closed(pl([(-49,62),(-50,88),(-36,110),(-6,120),(22,114),(38,96),(40,76),(0,70)]), 4), c, 90, None, [curve(pl([(-22,114),(-28,92),(-26,78)]), 6), curve(pl([(6,118),(10,98),(10,82)]), 6)], soft=1.6)
        put('beanie', closed(pl([(-51,58),(-52,74),(-20,82),(14,84),(40,86),(42,72),(12,67),(-20,64)]), 4), _dim(c, .86), 90, soft=1.4)

# ------------------------------------------------------------------ the things of the poses
class _Things:
    """back (behind the person), far / near (before that hand is drawn), held (between hand and thumb), front (before everything)."""
    def __init__(s, put, cl, k, H): s.k = k; s.H = H; s.cl = cl; s.p = lambda n, o, c, al=0, li=(), soft=1.2, raw=False: put(n, o, cl.get(n, c), al, None, li, soft=soft, raw=raw, thing=True)
    def bar(s, n, a, b, w, c): a, b = np.array(a, float), np.array(b, float); d = b - a; s.p(n, band([a + d * t for t in np.linspace(0, 1, 6)], w), c, math.degrees(math.atan2(d[1], d[0])), raw=True)
    def ring(s, n, c, r, w, col):
        for t0 in (0, math.pi): t = np.linspace(t0 - .02, t0 + math.pi + .02, 26); o = np.stack([np.cos(t), np.sin(t)], 1); s.p(n, np.vstack([c + o * (r + w), (c + o * (r - w))[::-1]]), col, raw=True)
    def rect(s, n, x0, y0, x1, y1, c, al=0, li=(), soft=1.): s.p(n, np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float), c, al, li, soft)
    def back(s):
        k = s.k
        if k == 'shelf':
            for i, y in enumerate((872, 700, 528)):
                x = 128
                for j in range(4): w = (24, 32, 20, 28)[(j + i) % 4]; s.rect('book', x, y, x + w, y + (112, 96, 124, 104)[(j * 2 + i) % 4], ('#a5533c', '#4f6b62', '#c8a45c', '#5c5a78', '#8c4a55')[(i * 3 + j) % 5], 90); x += w + 3
                s.rect('shelf', 112, y - 12, 290, y, '#b98d5e')
            s.rect('shelf', 290, 0, 304, 1010, '#a37a4e', 90)
        if k == 'table': s.rect('chair', -72, 0, -60, 430, '#7a5237', 90); s.rect('chair', -72, 186, 96, 200, '#8c6242'); s.rect('chair', 80, 0, 91, 188, '#6b472f', 90)
        if k == 'wall': s.rect('wall', -190, 0, 88, 250, '#a59a8b', 0, [[(-190, 226), (88, 226)], [(-120, 226), (-120, 150)], [(-190, 150), (88, 150)], [(-40, 150), (-40, 78)], [(-190, 78), (88, 78)], [(30, 226), (30, 150)], [(-100, 78), (-100, 2)]])
        if k == 'step': s.rect('step', -210, 0, 92, 124, '#a59a8b', 0, [[(-210, 104), (92, 104)]])
        if k == 'railing':
            for x in (-170, 40, 250): s.bar('railing', (x, 0), (x, 470), 7, '#59646b')
            for y in (160, 310): s.bar('railing', (-230, y), (320, y), 4, '#6c777e')
            s.bar('railing', (-230, 472), (320, 472), 9, '#59646b')
        if k == 'bicycle':
            for c in ((-194, 150), (266, 150)):
                for a in range(0, 180, 30): s.bar('spoke', c - _dir(a) * 138, c + _dir(a) * 138, .9, '#b9b4ab')
                s.ring('tyre', np.array(c, float), 143, 6, '#2f2d2e')
            s.bar('crank', (0, 119), (-38, 184), 5, '#8b8d90'); s.bar('pedal', (-58, 184), (-18, 184), 5, '#3a3a3c')
    def far(s, h):
        if s.k == 'bicycle':
            f = s.cl.get('frame', '#3f7d78')
            for a, b, w in (((-194, 150), (0, 119), 5), ((-194, 150), (-62, 372), 4.5), ((0, 119), (-72, 402), 7), ((0, 119), (196, 382), 7.5), ((-62, 372), (196, 408), 7), ((266, 150), (186, 442), 6)): s.bar('frame', a, b, w, f)
            s.bar('bar', (186, 438), (180, 486), 6, '#8b8d90'); s.bar('bar', (184, 484), (150, 488), 5.5, '#3a3a3c')
            s.p('saddle', closed([(-126, 412), (-116, 420), (-70, 414), (-26, 410), (-24, 402), (-60, 402), (-100, 394), (-124, 398)], 4), '#3a2a22'); s.p('crank', _oval(0, 119, 30, 30, 20), '#8b8d90')
    def near(s, h, f):
        k = s.k; at = h['at']
        if k == 'table': s.rect('table', 340, 0, 354, 334, '#a87f52', 90); s.rect('table', 118, 332, 380, 346, '#c59a68'); c = at + (28, 4); s.p('cup', band(curve([c + (-14, 14), c + (-30, 10), c + (-28, -10), c + (-12, -14)], 12), 3.5), '#3f7480', raw=True); s.p('cup', np.array([c + (-19, 26), c + (21, 26), c + (16, -24), c + (-14, -24)]), '#4f8794', 90, soft=2)
        if k == 'can':
            q = s.cl.get('can', '#5f8a80'); c = at + (4, -4); b = c + (6, -92); s.p('can', band(curve([c + (-36, -56), c + (-26, -8), c + (4, 3), c + (32, -14), c + (40, -52)], 18), 4), q, raw=True)
            s.p('can', np.array([b + (-44, 44), b + (44, 44), b + (50, -46), b + (-50, -46)]), q, 90, [[b + (-45, 26), b + (45, 26)], [b + (-48, -30), b + (48, -30)]]); e = b + (44, -26)
            s.p('can', band([e, e + (52, 26), e + (104, 62), e + (118, 72)], [10, 7, 5.5, 5.5]), _dim(q, .92), 35, raw=True); r = e + (122, 74); s.p('can', np.array([r + (-12, 14), r + (6, 20), r + (22, -8), r + (4, -14)]), _dim(q, .8), 35)
            for i in range(5): p = r + (18 - i * 3, 14 - i * 6); s.p('water', band(curve([p, p + (30 - i * 5, -24 - 3 * i), p + (62 - i * 11, -150 - 6 * i)], 8), 1.3), '#a9c8d2', 60, raw=True)
        if k == 'wall': s.p('phone', _rot([(-7, -30), (7, -30), (7, 44), (-7, 44)], 24, at + (6, 14)), '#2c3038', 60)
        if k == 'papers':
            for x in (58, 372): s.rect('table', x, 0, x + 13, 320, '#a87f52', 90)
            s.rect('table', 40, 318, 400, 333, '#c59a68'); s.p('paper', np.array([(150, 333), (330, 333), (344, 341), (166, 341)]), '#f1ece0'); s.p('paper', np.array([(226, 340), (372, 340), (366, 347), (232, 347)]), '#dfe5e3')
        if k == 'stove': s.rect('stove', 84, 0, 300, 348, '#e2ddd2', 90, [[(84, 300), (300, 300)], [(104, 270), (280, 270)], [(104, 60), (280, 60)], [(104, 270), (104, 60)], [(280, 270), (280, 60)]]); s.rect('hob', 78, 346, 306, 358, '#3a3b3e')
        if k == 'box': s.rect('box', 62, 430, 232, 548, '#c39a68', 0, [[(147, 430), (147, 548)], [(62, 516), (232, 516)]], 1.5)
    def held(s, h, f):
        k = s.k; at = h['at']; box = lambda c, w, hh, a=0: _rot([(-w, -hh), (w, -hh), (w, hh), (-w, hh)], a, c)
        if k == 'bag': c = at + (0, -6); q = '#c4794a'; s.p('bag', band(curve([c + (-26, -52), c + (-14, -12), c, c + (14, -12), c + (26, -52)], 18), 3), '#8a4b32', raw=True); s.p('bag', np.array([(-46, -50), (46, -50), (54, -166), (-54, -166)]) + c, q, 90, [[c + (-48, -72), c + (48, -72)]], 3)
        if k == 'stone': s.p('stone', closed(np.array([(-20, 0), (-8, 7), (10, 7), (21, 0), (10, -7), (-8, -7)]) + at, 4), '#59636e', raw=True)
        if k == 'flying': s.p('stone', closed(np.array([(-20, 0), (-8, 7), (10, 7), (21, 0), (10, -7), (-8, -7)]) + (400, 150), 4), '#59636e', raw=True)
        if k == 'find': s.p('find', closed(_rot([(-15, -4), (-9, 9), (6, 11), (15, 2), (9, -9), (-6, -10)], 20, at + (2, 2)), 4), '#d8b45a', raw=True)
        if k == 'camera': c = at + (6, 12); s.p('camera', box(c + (34, 0), 20, 15), '#26272b'); s.p('camera', [box(c, 16, 25), box(c + (0, 26), 9, 8)], '#38393f', 90, soft=1.5)
    def front(s, h, f):
        if s.k == 'bicycle': s.bar('crank', (0, 119), (38, 56), 5, '#8b8d90'); s.bar('pedal', (16, 55), (62, 55), 5, '#3a3a3c')
        if s.k == 'stove': a = h['at']; s.bar('spoon', f['at'] + (-8, 20), (196, 398), 3.6, '#b98d5e'); s.bar('pan', a - (14, 2), (142, 396), 5.5, '#2f3034'); s.p('pan', np.array([(136, 404), (262, 404), (252, 362), (146, 362)]), '#3f4248', 0, [[(138, 394), (260, 394)]], 2.5)

# ------------------------------------------------------------------ a plain look at it
def preview(parts, img, scale=1., line=.5):
    """Flat colours, shade and lines on an RGB picture (0..255)."""
    f = lambda p: np.round(np.asarray(p) * scale * 16).astype(np.int32)
    for t in parts:
        c = np.array(t['colour']) * 255; cv2.fillPoly(img, [f(t['outline'])], c.tolist(), cv2.LINE_AA, 4)
        if t['shade'] is not None: cv2.fillPoly(img, [f(t['shade'])], (c * np.array([.78, .78, .84])).tolist(), cv2.LINE_AA, 4)
        for l in t['lines']: cv2.polylines(img, [f(l)], False, (c * .55).tolist(), max(1, int(round(line * scale))), cv2.LINE_AA, 4)
    return img
DRESSED = {
 'stand': dict(clothes={'jacket':'#5d6b4a','tshirt':'#e6dcc8','jeans':'#46597a','rucksack':'#a8492f','boots':'#6b4630'}, hair='bob', build='woman'),
 'walk': dict(clothes={'coat':'#b5532f','trousers':'#39424f','scarf':'#d9b45f','boots':'#3b2a25'}, hair='bun', build='woman'),
 'walk_away': dict(clothes={'jacket':'#c08a3a','jeans':'#2f3b52','rucksack':'#6b4a35'}, hair='short'),
 'throw': dict(clothes={'jumper':'#e9dfcb','jeans':'#46597a','boots':'#3f4a34'}, hair='ponytail', hair_colour='#a8481f', build='woman'),
 'thrown': dict(clothes={'jumper':'#e9dfcb','jeans':'#46597a','boots':'#3f4a34'}, hair='ponytail', hair_colour='#a8481f', build='woman'),
 'reach': dict(clothes={'cardigan':'#7a5c86','skirt':'#38405a','tights':'#3a3036','shoes':'#5b2f28'}, hair='bun', hair_colour='#7a4a2a', build='woman'),
 'sit_look': dict(clothes={'jumper':'#4f7a74','trousers':'#7d6b52','boots':'#4a342a'}, hair='bob', build='woman'),
 'water': dict(clothes={'shirt':'#c9d3cf','trousers':'#6a5a45','apron':'#4f6b4a','hat':'#d8b977','boots':'#5a3d2a'}, hair='bob', build='woman', age=70),
 'kneel': dict(clothes={'shirt':'#7d95a8','trousers':'#8a7453','boots':'#5a4030','cap':'#a8492f'}, hair='short'),
 'sit_table': dict(clothes={'jumper':'#35606b','trousers':'#4a4440','shoes':'#33241e','glasses':True,'beard':True}, hair='short', hair_colour='#5a3a26'),
 'sit_wall': dict(clothes={'jacket':'#d9a03c','jeans':'#40506b'}, hair='curly', hair_colour='#2b1d19', skin='#8d5a3c', build='woman'),
 'lean_table': dict(clothes={'shirt':'#e8e2d4','trousers':'#33405a','shoes':'#4a2f22'}, hair='short', skin='#a86f4b', hair_colour='#1f1815'),
 'photograph': dict(clothes={'coat':'#46594f','trousers':'#7d6b52','beanie':'#b5482f','boots':'#3b2a25'}, hair='crop'),
 'cycle': dict(clothes={'jumper':'#c4553a','shorts':'#3a4356'}, hair='short', hair_colour='#6b4427'),
 'cook': dict(clothes={'shirt':'#a9bccb','trousers':'#3b3f4c','apron':'#e0d3b8','shoes':'#33241e'}, hair='bald', age=70, build=('man', 8)),
 'carry': dict(clothes={'tshirt':'#5b7f8a','jeans':'#3f4e6b'}, hair='crop', skin='#7a4c33', hair_colour='#1c1512'),
 'stroll': dict(clothes={'coat':'#58616e','trousers':'#3b3a40','shoes':'#33241e','hat':'#6b5a48'}, hair='short', age=75),
 'lead': dict(clothes={'coat':'#c98a34','jeans':'#cfd3d6'}, hair='curly', build='woman'),
 'rail': dict(clothes={'dress':'#a5433f','cardigan':'#e2d6c0','shoes':'#5b2f28'}, hair='braid', hair_colour='#8a5a30', build='woman')}
TOGETHER = {
 'arm_in_arm': dict(a=dict(clothes={'coat':'#58616e','trousers':'#3b3a40','shoes':'#33241e','hat':'#6b5a48','scarf':'#a5433f'}, age=76), b=dict(clothes={'coat':'#8c4f5a','skirt':'#4a4350','tights':'#6b5a55','shoes':'#33241e','bag':'#4a342a'}, hair='bun', age=74, build='woman')),
 'by_the_hand': dict(a=dict(clothes={'coat':'#c98a34','jeans':'#46597a','boots':'#5a3d2a'}, hair='long', build='woman'), b=dict(clothes={'jacket':'#3f7d78','trousers':'#7a4a42','boots':'#c9a03c','beanie':'#b5482f'}, hair='short'))}
def moved(parts, dx, dy):
    """The same parts at another place."""
    g = lambda p: None if p is None else np.asarray(p) + [dx, dy]; return [dict(t, outline=g(t['outline']), shade=g(t['shade']), lines=[g(l) for l in t['lines']], middle=g(t['middle'])) for t in parts]
def sheet(folder, only=None):
    os.makedirs(folder, exist_ok=True); t0 = time.time(); fig = {n: figure(n, 0, 0, 200, **DRESSED[n]) for n in DRESSED if not only or n in only}; fig.update({n: people(n, 0, 0, 200, **TOGETHER[n]) for n in TOGETHER if not only or n in only}); fig.update({'hand_hold ' + n: hand(n, 0, 0, 200, clothes={'jumper': c}) for n, c in (('phone', '#4f7a74'), ('card', '#b5532f'), ('stone', '#d9a03c'), ('cup', '#46597a')) if not only or 'hand_hold' in only})
    cw, ch, W = 190, 280, min(6, len(fig)); rows = -(-len(fig) // W)
    for S, name in ((2., 'people-200.png'), (.6, 'people-60.png')):
        img = np.full((int(rows * ch * S), int(W * cw * S), 3), (238, 232, 220), np.uint8)
        for i, (n, ps) in enumerate(fig.items()):
            preview(moved(ps, (i % W + .42) * cw, (i // W + .95) * ch), img, S)
            if S > 1: cv2.putText(img, n, (int((i % W * cw + 6) * S), int((i // W * ch + 12) * S)), 0, .5, (90, 80, 70), 1, cv2.LINE_AA)
        cv2.imwrite(os.path.join(folder, name), img[..., ::-1])
    print(f'{len(fig)} poses, {sum(map(len, fig.values()))} parts, {time.time() - t0:.1f} s')
if __name__ == '__main__': sheet(sys.argv[1] if len(sys.argv) > 1 else '.', sys.argv[2:])
