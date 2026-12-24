#!/usr/bin/env python3
"""people.py: people for every hand. figure() gives the parts of one person, people() of two who touch; s.person(parts) of any hand draws them.

    parts = figure('water', x=200, y=700, h=180, clothes={'shirt': '#c9d3cf', 'jeans': '#46597a', 'apron': '#4f6b4a', 'hat': '#d8b977'}, hair='bob', build='woman')
    s.person(parts)
    s.person(people('by_the_hand', 90, 640, 170, a=dict(clothes={'coat': '#c98a34'}, hair='long'), b=dict(clothes={'jacket': '#3f7d78'})))

x, y: the ground under the hips, y down. h: how high the person would stand upright, also when sitting or bent. All look right; flip=True turns them. python3 people.py <folder> draws the sheet of all, or of those named after it.

POSES  stand, walk (bag in hand), walk_away, throw (skimming a stone), thrown (the moment after), reach (shelf), water (can), kneel (something small in the hand), sit_table (cup), sit_wall (phone), lean_table (papers), photograph, cycle, cook, carry (box), stroll, lead (hand held out to a child), rail, sit_look (on a step, from behind), hand_up (a child's).
HAND  hand('phone', x, y, h, clothes={'jumper': '#4f7a74'}) or 'card', 'stone', 'cup': a hand holding it towards the viewer; x, y: the middle of the cut sleeve, y at or under the picture's edge; h: from there to the top of the phone.
HOW LARGE  Looked at up to 430 points of height (330 in thread), the hand up to 800. Larger people are drawn after a photograph: here faces grow empty.
TWO  arm_in_arm, by_the_hand. a and b take what figure() takes; b may have size (a child of six is .64 of h).
things=False leaves cup, table, bicycle and so on away. Their parts carry thing=True.

LIGHT  From 90 points of height every part has its light in seven tones from `light`, its folds, seams, buttons, strands; nothing to ask for. light=(-1, -.2) low from the side: half the figure lies in shade. Smaller ones stay flat and calm.
PATTERNS  clothes={'jumper': ('#c9572f', 'fair isle')} or 'striped', 'checked', 'dotted', 'cord', 'quilted', 'plain'; a third entry is the second colour. A jacket is quilted unless 'plain'; a beanie with a pattern has a bobble.
SHADOW  o = shadow(parts, light=(-1, -.5), length=1.2) over the ground from the feet, or shadow(parts, wall=30) upright on a wall 30 points behind: an outline, drawn before the person. crayon: s.shadow(o, 2, .6, toward=(0, 0)); thread: s.shadow(o, 0, 1.5); lino: s.shadow(o, 0, 0, ink); paint: s.area(o, darker ground, along=0, size=3, gaps=.02); card: s.area(o, darker ground, up=0). The dark place under a foot that touches comes with the person.

CLOTHES  a dict, piece -> colour, no new pose needed. Above: coat, jacket, cardigan, jumper, waistcoat, shirt, blouse, tshirt, dress (the outermost is drawn, a second one shows at the collar). Below: trousers, jeans, leggings, shorts, skirt; tights. Feet: boots, shoes, trainers. With them: apron, scarf, hat, cap, beanie, glasses, beard (colour or True), bag, rucksack. sleeves='short', 'long' or None; length= how far a coat or skirt reaches down the leg (0 to 1; the knee is .5); tucked=True. Things take colours too: cup, can, box, book, frame, phone, card, stone.
hair: short, crop, bob, long, bun, ponytail, braid, curly, bald; hair_colour, skin. age: under 13 a child with a larger head, from 68 bent and grey. build: 'man', 'woman', 'slim', 'broad', 'heavy' or ('woman', 8) with 8 units more. nod: head lower, in degrees. light: where the light comes from. reach={'near': (x, y)}: another place for a wrist, in units; four numbers: wrist and elbow.

A PART  name, outline, colour (0..1), along (degrees), shade (outline or None), lines; besides middle (the middle line of a limb or body), limb, thing, far, and from 90 points relief: relief.at(outline, x, y) gives tone (-1..1), colour and direction at any place, seams() and dots() what is drawn on top; who draws parts without it uses shade and lines. Under 60 points of height draw outline and colour, leave out lines and most shade; eyes stay.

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
def _worn(clothes):
    """('#c9572f', 'striped', '#fff') -> the colours by themselves and the patterns asked for"""
    cl, pat = dict(clothes or {}), {}
    for k, v in cl.items():
        if isinstance(v, (tuple, list)) and len(v) > 1 and isinstance(v[1], str): cl[k] = v[0]; pat[k] = (v[1], _c(v[2]) if len(v) > 2 else None)
    return cl, pat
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
    return np.vstack([_spline(P[:-3, None], P[1:-2, None], P[2:-1, None], P[3:, None], t[None]).reshape(-1, 2), p[-1:]])
def closed(p, k=6):
    """Smooth closed outline through points."""
    p = np.asarray(p, float); n = len(p); t = np.linspace(0, 1, k + 1)[:-1, None]
    i = np.arange(n); return _spline(p[i-1, None], p[i, None], p[(i+1) % n, None], p[(i+2) % n, None], t[None]).reshape(-1, 2)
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
    return dict(pcs=pcs, mid=q, s=s, A=A, B=B, lines=L, shoulder=(f[0], k[0]))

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
def _shade(o, L, d, quick=False):
    """The side away from the light: the outline less itself moved towards the light."""
    m, z = _mask([o]); v = np.asarray(L, float); v = v / (np.hypot(*v) + 1e-9) * d * R
    s = cv2.subtract(m, cv2.warpAffine(m, np.float32([[1, 0, v[0]], [0, 1, v[1]]]), m.shape[::-1]))
    r = max(3, int(d * .42 * R)) | 1
    if r < 11 or not quick: s = cv2.morphologyEx(s, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    else: g = r // 5; e = (r // g) | 1; s = cv2.resize(cv2.morphologyEx(cv2.resize(s, None, fx=1 / g, fy=1 / g, interpolation=cv2.INTER_AREA), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e))), s.shape[::-1], interpolation=cv2.INTER_LINEAR); s = (s > 127).astype(np.uint8) * 255      # the same, quicker
    return _outline(s, z, 2.2, 60)

def figure(pose='stand', x=0, y=0, h=200, flip=False, clothes=None, hair='short', skin=SKIN, age=35, build='man', light=(-1, -1), hair_colour=None, things=True, nod=0, reach=None):
    """The parts of one person, back to front. See the manual above."""
    if pose == 'hand_hold': return hand(next((t for t in ('phone', 'card', 'stone', 'cup') if t in (clothes or {})), 'phone'), x, y, h, flip, clothes, skin, light)
    Q = P[pose]; cl, pat = _worn(clothes); cl.update({'bobble': pat['beanie'][1] or cl['beanie']} if 'beanie' in pat and pat['beanie'][0] != 'plain' else {}); Q = dict(Q, near=Q['free']) if 'free' in Q and 'rucksack' not in cl else Q; T = []; turn = Q['turn']; v = 'q' if turn < 78 else 'side' if turn < 106 else 'qb' if turn < 155 else 'back'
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
    def put(name, o, colour, along=0., mid=None, lines=(), soft=2.5, far=False, raw=False, limb=None, thing=False, kind=None):
        o = np.asarray(o, float) if raw else join(o if isinstance(o, list) else [o], soft)
        if o is not None: T.append(dict(name=name, outline=o, colour=_dim(colour, .84 if far else 1), along=along, lines=[np.asarray(l, float) for l in lines], mid=mid, far=far, limb=limb, thing=thing, kind=kind))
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
            put('sleeve', a['pcs'] + ([_oval(*(S + (W - S) * .012), *[min(a['shoulder']) * .84] * 2)] if h >= SMALL else []), tc, deg(W - S), m, L, far=far, limb=which)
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
    meta = dict(view=v, over=over, low=low, shoe=shoe, hair=hair, pat=pat, stoop=sp[2] - sp[0], behind=behind, turn=turn, old=old, body=lambda yy, s: side(yy, s, ease), hs=hs, near=Sn, bare=h < SMALL)
    def head():
        if 'scarf' in cl and behind: _scarf(put, cl, N0, hd, nw, behind)
        off = np.array([0 if v == 'back' else -6, 24.]); pl = lambda pp: _rot((np.asarray(pp, float) - off) * hs, -nd, HP)
        def fall(pp): pp = np.asarray(pp, float); w = np.clip((45 - pp[:, 1:2]) / 60, 0, 1); return pl(pp) * (1 - w) + _rot((pp - off) * hs, -nd * .35, HP) * w     # hair hangs, though the head nods
        F = FACE[v]; hc = _c(hair_colour); fo = np.array(F['o'], float); hp = _hair(hair, v, Q.get('swing', 0)) if hair and hair != 'none' else []
        if child and v == 'side': fo[:, 0] = np.where((fo[:, 1] < 50) & (fo[:, 0] > 30), 30 + (fo[:, 0] - 30) * .72, fo[:, 0])
        def lay(over_):
            for n, o, l, z in hp:
                if z == over_: put('hair', closed(fall(o), 4), hc, 60 if n == 'hair' and v != 'back' else 90, fall((o[:len(o) // 2] + o[:len(o) // 2 - 1:-1]) / 2) if n == 'tail' else None, [curve(fall(i), 8) for i in l], soft=1.4, kind=n)
        def ears():
            for ex, ey, s in F['ear']: put('ear', closed(pl([(ex + s * a_, ey + b_) for a_, b_ in ((6,-9),(1,-12),(-5,-4),(-8,6),(-5,13),(2,14),(7,8),(6,0))]), 4), _dim(sk, .95), 90, None, [curve(pl([(ex + s * 4, ey + 9), (ex - s * 3, ey + 8), (ex - s, ey - 3)]), 5)], raw=True)
        meta['head'] = (pl, fall); lay(0); put('face', closed(pl(fo), 5), sk, 90 - nd, None, [curve(pl(l), 6) for l in F['line'] + ([F['old']] if old and 'old' in F else [])], soft=1.)
        for i, e in enumerate(F['eye']): put('eye', pl(_oval(*e)) if h < SMALL else closed(pl(LID[v][i]), 3), '#2a1d1a', raw=True)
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
    return _screen(T, x, y, h, flip, Li, meta=meta)

def _screen(T, x, y, h, flip, Li, deep=.62, meta=None):
    k = h / 750.; f = lambda p: None if p is None else np.stack([x + np.asarray(p)[:, 0] * k * (-1 if flip else 1), y - np.asarray(p)[:, 1] * k], 1); out = []
    for t in T:
        s = None
        if t['name'] not in ('eye', 'brow', 'cheek', 'sole', 'line', 'water', 'spoke', 'nail', 'screen', 'drink', 'card'):
            m, _ = _mask([t['outline']], 4); d = cv2.distanceTransform(m, cv2.DIST_L2, 3).max() / R
            if d > 4: s = _shade(t['outline'], (Li[0], 0) if deep < .5 and t['name'] == 'sleeve' else Li, max(2.6, d * (.36 if t['name'] == 'face' else deep)), h >= SMALL)
        al = t['along'] if flip else -t['along']
        out.append(dict(name=t['name'], outline=f(t['outline']), colour=t['colour'], along=(al + 90) % 180 - 90, shade=f(s), lines=[f(l) for l in t['lines']], middle=f(t['mid']), limb=t['limb'], thing=t['thing'], far=t['far']))
    if h >= SMALL or meta and meta['pat'] and h >= 60: _model(T, out, f, k, flip, (-Li[0] if flip else Li[0], -Li[1]), meta or dict(over='jumper', pat={}, view=None))
    return out

def hand(thing='phone', x=0, y=0, h=300, flip=False, clothes=None, skin=SKIN, light=(-1, -1)):
    """A hand that holds a phone, card, stone or cup towards us, the arm coming in from below; x, y: the middle of the cut sleeve, h: from there to the top of the phone. thing=None: the empty hand, closed round nothing."""
    cl, pat = _worn(clothes); T = []; sk = _c(skin); tc = _c(next((cl[k] for k in TOPS if k in cl), '#8fa3ad')); Li = (-light[0] if flip else light[0], -light[1]); c0 = np.array([0., 420.])
    def put(name, o, c, al=90, li=(), th=False, mid=None): T.append(dict(name=name, outline=np.asarray(o, float), colour=_c(c), along=al, lines=[np.asarray(l, float) for l in li], mid=mid, far=False, limb=None, thing=th, kind=None))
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
    return _screen(T, x, y, h, flip, Li, .42, dict(over=next((k for k in TOPS if k in cl), 'jumper'), pat=pat, view=None, large=True))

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

# ------------------------------------------------------------------ light, cloth and hair: every part gets a relief
SMALL = 90                                                   # figures below this many points stay flat and calm
LID = {'side': [[(23.5,54),(28,57.6),(33.6,56.6),(35.6,53.4),(33.8,50.4),(31,50.2),(29.6,53),(29.3,55.4),(26,55)]],
 'q': [[(-3.5,53.5),(1,57.2),(7,57.2),(11,53),(7.4,55),(7.2,51.5),(5,49.6),(2.6,51),(2,54.6)], [(20.5,53.5),(23.5,57),(28,56.8),(30.6,53),(27.8,54.6),(27.6,51.4),(25.8,49.8),(23.8,51.2),(23.4,54.6)]]}
class Relief:
    """What the light does on one part, and what its cloth is made of. at(outline, x, y) -> tone (-1 the deepest dark, -.7 core of the shade, 0 its own colour, .4 lit, 1 the edge that catches the light), own colour (n, 3), direction of thread or hair in degrees. seams(outline): (line, tone, width, colour or None) and dots(outline): (x, y, r, colour). It follows the outline of its part wherever that is moved, turned or scaled."""
    skip = False; touch_ = None; plain = True
    def __init__(s, o, x0, y0, q, tone, colour, base, flow, seams=(), dots=(), lost=None): s.o, s.x, s.y, s.q, s.T, s.C, s.base, s.F, s.seams_, s.dots_, s.lost = o, x0, y0, q, tone, colour, np.array(base, float), flow, list(seams), list(dots), lost
    def _way(s, o):
        o = np.asarray(o, float)
        if o.shape != s.o.shape: return None
        if np.abs(o - s.o).max() < 1e-3: return np.eye(2), np.zeros(2)
        A = np.linalg.lstsq(np.c_[s.o, np.ones(len(o))], o, rcond=None)[0]; return A[:2].T, A[2]                                 # new = A old + b
    def fits(s, o): return not s.skip and s._way(o) is not None
    def at(s, o, x, y, colour=None, way=True):
        A, b = s._way(o); plain = s.plain; x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); I = np.linalg.inv(A); u, v = x - b[0], y - b[1]
        px = ((I[0, 0] * u + I[0, 1] * v - s.x) * s.q - .5).astype(np.float32); py = ((I[1, 0] * u + I[1, 1] * v - s.y) * s.q - .5).astype(np.float32); sh = px.shape
        if px.ndim == 1: px, py = px[None], py[None]
        def get(a, how=cv2.INTER_LINEAR):
            if px.shape[1] < 32000: return cv2.remap(a, px, py, how, borderMode=cv2.BORDER_REPLICATE)
            return np.concatenate([cv2.remap(a, px[:, i:i + 30000], py[:, i:i + 30000], how, borderMode=cv2.BORDER_REPLICATE) for i in range(0, px.shape[1], 30000)], 1)
        c = np.broadcast_to(np.float32(s.base if colour is None else colour), px.shape + (3,)) if plain else get(s.C)
        if not plain and colour is not None and np.abs(np.asarray(colour) - s.base).max() > .004: c = np.clip(c * ((np.asarray(colour) + .02) / (s.base + .02)).astype(np.float32), 0, 1)
        if not way: return get(s.T).reshape(sh), c.reshape(sh + (3,)), None
        a = get(s.F, cv2.INTER_NEAREST); d = A @ np.stack([np.cos(a), np.sin(a)]).reshape(2, -1)
        return get(s.T).reshape(sh), c.reshape(sh + (3,)), np.degrees(np.arctan2(d[1], d[0])).reshape(sh).astype(np.float32)
    def seams(s, o): A, b = s._way(o); k = math.sqrt(abs(np.linalg.det(A))); return [(np.asarray(l) @ A.T + b, t, w * k, c) for l, t, w, c in s.seams_]
    def dots(s, o): A, b = s._way(o); k = math.sqrt(abs(np.linalg.det(A))); return [(*(A @ [x, y] + b), r * k, c) for x, y, r, c in s.dots_]
    def touch(s, o): A, b = s._way(o); return None if s.touch_ is None else s.touch_ @ A.T + b

def _haze(h, w, g, r):
    """Quiet noise, about -1..1, as coarse as g pixels (one number, or down and across)."""
    a, b = (g, g) if np.isscalar(g) else g; n = r.normal(0, .55, (int(h / a) + 3, int(w / b) + 3)).astype(np.float32); return cv2.resize(n, (int(n.shape[1] * b), int(n.shape[0] * a)), interpolation=cv2.INTER_CUBIC)[:h, :w]
def _edge01(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
class _Frame:
    """The cloth's own coordinates on a limb or a body: u across, -1..1 (+1 the front of a body, the back of a limb), v along its middle line, 0..1."""
    def __init__(s, shape, m, x0, y0, q, mid, flip):
        h, w = shape; g = max(1., max(h, w) / 64); H, W = int(math.ceil(h / g)), int(math.ceil(w / g)); X, Y = (np.arange(W) + .5) * g / q + x0, (np.arange(H) + .5) * g / q + y0; X, Y = np.meshgrid(X, Y)
        M = np.asarray(mid, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; s.L = L = d[-1]; n = 22; t = np.linspace(0, L, n); M = np.stack([np.interp(t, d, M[:, i]) for i in (0, 1)], 1)
        a, b = M[0] - M[2], M[-1] - M[-3]; a, b = a / np.hypot(*a), b / np.hypot(*b); M = np.vstack([M[0] + a * L * 1.6, M, M[-1] + b * L * .8]); V = np.r_[-1.6, np.linspace(0, 1, n), 1.8]
        A, B = M[:-1], M[1:]; D = B - A; l = (D ** 2).sum(1); px, py = X[..., None] - A[:, 0], Y[..., None] - A[:, 1]; t = np.clip((px * D[:, 0] + py * D[:, 1]) / l, 0, 1); dx, dy = px - t * D[:, 0], py - t * D[:, 1]; e = dx * dx + dy * dy; i = e.argmin(2)[..., None]
        pick = lambda z: np.take_along_axis(z, i, 2)[..., 0]; i0 = i[..., 0]; k = -1 if flip else 1; T = np.gradient(M, axis=0); T /= np.hypot(*T.T)[:, None]
        t = pick(t); tx, ty = (T[i0, j] * (1 - t) + T[i0 + 1, j] * t for j in (0, 1)); ax, ay = -ty * k, tx * k; dist = (X - A[i0, 0] - t * D[i0, 0]) * ax + (Y - A[i0, 1] - t * D[i0, 1]) * ay; dist = np.where(np.abs(dist) > 1e-6, np.sign(dist), 1) * np.sqrt(pick(e)); v = V[i0] * (1 - t) + V[i0 + 1] * t
        on = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) > .4; s.b = np.linspace(-1.6, 1.8, 69); j = np.clip(((v + 1.6) / 3.4 * 68).round().astype(int), 0, 68); hi, lo = np.full(69, np.nan), np.full(69, np.nan)
        for z in np.unique(j[on]): c = dist[on & (j == z)]; hi[z], lo[z] = max(c.max(), .5), max(-c.min(), .5)
        ok = ~np.isnan(hi); s.v0, s.v1 = (s.b[ok][0], s.b[ok][-1]) if ok.any() else (0, 1); f = lambda a: np.convolve(np.pad(np.interp(s.b, s.b[ok], a[ok]) if ok.any() else np.ones(69), 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid'); s.hi, s.lo = f(hi), f(lo)
        u = np.where(dist > 0, dist / np.interp(v, s.b, s.hi), dist / np.interp(v, s.b, s.lo)); up = lambda a: cv2.resize(cv2.GaussianBlur(a.astype(np.float32), (0, 0), .8), (int(round(W * g)), int(round(H * g))), interpolation=cv2.INTER_LINEAR)[:h, :w]
        fit = lambda a: a if a.shape == (h, w) else cv2.copyMakeBorder(a, 0, h - a.shape[0], 0, w - a.shape[1], cv2.BORDER_REPLICATE); s.u, s.v, s.ax, s.ay = (fit(up(z)) for z in (np.clip(u, -1.2, 1.2), v, ax, ay)); s.M, s.V, s.T, s.k = M, V, T, k
        s.W = float(np.interp(.5, s.b, (s.hi + s.lo) / 2)); s.c = np.arcsin(np.clip(s.u, -.98, .98)) * s.W                       # c: how far round, in points of cloth
    def pt(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); p = np.stack([np.interp(v, s.V, s.M[:, i]) for i in (0, 1)], -1); t = np.stack([np.interp(v, s.V, s.T[:, i]) for i in (0, 1)], -1); t /= np.hypot(t[..., 0], t[..., 1])[..., None]
        r = np.where(u > 0, u * np.interp(v, s.b, s.hi), u * np.interp(v, s.b, s.lo)); return p + np.stack([-t[..., 1], t[..., 0]], -1) * (s.k * r)[..., None]
    def bend(s):
        """How far the limb is bent at its joint, 0..1, and on which side the inner bend lies."""
        a, b = s.M[9] - s.M[4], s.M[-3] - s.M[14]; z = (a[0] * b[1] - a[1] * b[0]) / (np.hypot(*a) * np.hypot(*b) + 1e-9); f = (a @ b) / (np.hypot(*a) * np.hypot(*b) + 1e-9); return math.atan2(abs(z), f) / math.pi * 1.6, np.sign(z) * s.k

def _ridge(H, x0, y0, q, p, w, d, side=1., ends=(.25, 1.)):
    """A fold: a crest along p, w points wide, d high, with the hollow beside it; it starts strong and runs out."""
    p = curve(p, 9) if len(p) < 7 else np.asarray(p, float); a = (p - [x0, y0]) * q; g = w * q * 3; i0, j0 = np.maximum(0, np.floor(a.min(0) - g)).astype(int); i1, j1 = np.minimum(H.shape[::-1], np.ceil(a.max(0) + g).astype(int) + 1)
    if i1 <= i0 or j1 <= j0: return
    gr = max(1, int(w * q / 2.4)); W, H_ = -(-(i1 - i0) // gr), -(-(j1 - j0) // gr); X, Y = np.meshgrid(i0 + (np.arange(W) + .5) * gr, j0 + (np.arange(H_) + .5) * gr); A, D = a[:-1], np.diff(a, axis=0); l = (D ** 2).sum(1) + 1e-9; px, py = X[..., None] - A[:, 0], Y[..., None] - A[:, 1]; t = np.clip((px * D[:, 0] + py * D[:, 1]) / l, 0, 1); e = (px - t * D[:, 0]) ** 2 + (py - t * D[:, 1]) ** 2; i = e.argmin(2)
    pick = lambda z: np.take_along_axis(z, i[..., None], 2)[..., 0]; t = pick(t); z = (i + t) / len(l); r = np.sqrt(pick(e)); cr = D[i, 0] * pick(py) - D[i, 1] * pick(px); n = np.where(cr * side > 0, r, -r) / (w * q); wide = .55 + .75 * z; n = n / wide
    f = np.sin(np.pi * np.clip(.5 * np.minimum(z / ends[0], 1), 0, 1)) * np.cos(np.pi / 2 * np.clip((z - .3) / (ends[1] - .3 + 1e-6), 0, 1)) ** .8; z = (d * q * f * (np.exp(-n * n) - .48 * np.exp(-((n - 1.45) / .8) ** 2))).astype(np.float32); H[j0:j1, i0:i1] += z if gr == 1 else cv2.resize(z, (W * gr, H_ * gr), interpolation=cv2.INTER_LINEAR)[:j1 - j0, :i1 - i0]

def _pillow(m, R):
    """A swollen thing: the slope of a cushion whose edge is R pixels round."""
    d = cv2.distanceTransform((np.pad(m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]; R = max(1.5, min(R, float(d.max()))); z = np.sqrt(np.clip(1 - (1 - np.minimum(d / R, 1)) ** 2, 0, 1)) * R; z = cv2.GaussianBlur(z, (0, 0), max(.7, R * .22)); gy, gx = np.gradient(z); return -gx, -gy, np.ones_like(z) * .8
BUST = {'jacket', 'coat', 'cardigan', 'jumper', 'waistcoat', 'shirt', 'blouse', 'tshirt', 'dress'}
FLESH = {'face', 'hand', 'neck', 'ear', 'arm', 'finger', 'thumb', 'nail', 'leg'}
def _light(L):
    d = np.hypot(*L) + 1e-9; x, y = L[0] / d, L[1] / d; v = np.array([x, y, .34 + .42 * abs(y)]); return v / np.hypot(np.hypot(*v[:2]), v[2])

def _model(T, out, f, k, flip, L, meta):
    """Light, folds, seams and patterns for all parts of a figure. k: points to a unit; f: units -> points."""
    q = min(2., 1.5 / k); LL = _light(L); lx, ly = L[0] / np.hypot(*L), L[1] / np.hypot(*L); rng = np.random.default_rng(7); fine = _edge01(k * 750, 90, 200)
    A = np.vstack([t['outline'] for t in out]); X0, Y0 = np.floor(A.min(0) - 4); W0, H0 = (np.ceil((A.max(0) + 4 - (X0, Y0)) * q)).astype(int); U = np.zeros((H0, W0), np.uint8); shift = 9 * k * q
    for i in range(len(out) - 1, -1, -1):
        t, p = T[i], out[i]; n = p['name']; o = np.asarray(p['outline'], float); a = np.floor((o.min(0) - (X0, Y0)) * q).astype(int) - 2; b = np.ceil((o.max(0) - (X0, Y0)) * q).astype(int) + 3; a = np.maximum(a, 0); b = np.minimum(b, (W0, H0)); w, h = b - a
        m8 = np.zeros((h, w), np.uint8); cv2.fillPoly(m8, [np.round(((o - (X0, Y0)) * q - a - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m8.astype(np.float32) / 255; x0, y0 = X0 + a[0] / q, Y0 + a[1] / q; own = np.array(p['colour'], np.float32); cut = (slice(a[1], b[1]), slice(a[0], b[0]))
        flat = Relief(o.copy(), x0, y0, q, np.zeros((h, w), np.float32), np.broadcast_to(own, (h, w, 3)).copy(), p['colour'], np.full((h, w), math.radians(p['along']), np.float32), [(l, -.7, .5, None) for l in p['lines']])
        p['relief'] = flat
        if n in ('eye', 'brow', 'line', 'water', 'spoke', 'screen', 'nail'): continue
        if n == 'cheek': flat.skip = True; continue
        S = _Skin(flat, m, x0, y0, q, k, flip, t, p, meta, rng, fine, f, LL)
        bx, by, bz = S.build()
        gy, gx = np.gradient(S.H); nx, ny = bx - gx, by - gy; r = np.sqrt(nx * nx + ny * ny + bz * bz) + 1e-6; nx, ny, nz = nx / r, ny / r, bz / r; lam = nx * LL[0] + ny * LL[1] + nz * LL[2]
        flesh = n in FLESH; tone = np.interp(lam, [-.9, -.45, -.12, .06, .30, .58, .84, 1.], [-.46, -.66, -.80, -.56, -.16, .10, .42, .66]).astype(np.float32)
        tone += (lam < .1) * .20 * np.clip(ny * .8 - nx * lx * .5, 0, 1)                                                          # the ground throws light back into the shade
        # ---- what lies before it, and what that throws
        u = U[cut].astype(np.float32) / 255
        if u.any():
            g = max(.8, 3.2 * k * q); M = np.float32([[1, 0, -lx * shift], [0, 1, max(.25, -ly) * shift]]); c = cv2.GaussianBlur(cv2.warpAffine(u, M, (w, h)), (0, 0), g); d = cv2.GaussianBlur(u, (0, 0), g * 1.5); ao = np.clip(np.maximum(c * .95, d * 1.05), 0, 1) * (.62 if flesh or n == 'hair' else .80)
            tone = tone * (1 - ao) - 1.0 * ao
        if n == 'hand':                                      # the cuff over the wrist
            for z in out[max(0, i - 3):i]:
                if z['name'] == 'sleeve' and z['limb'] == p['limb']:
                    c = np.zeros((h, w), np.uint8); cv2.fillPoly(c, [np.round(((z['outline'] - (X0, Y0)) * q - a - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); tone -= .55 * cv2.GaussianBlur(c.astype(np.float32) / 255, (0, 0), max(.8, 4 * k * q))
        if p['far']: tone = tone * .8 - .14
        # ---- the edge that catches the light, lost here and there
        e = max(1., min(1.1, 5 * k) * q); sh = cv2.warpAffine(m, np.float32([[1, 0, -lx * e], [0, 1, -ly * e]]), (w, h)); rim = np.clip(m - sh, 0, 1) * _edge01(lam, .25, .7) * (1 - u) * (1 if n != 'sleeve' or S.F is None else _edge01(S.F.v, .02, .16)); rim *= np.clip(.75 + .6 * _haze(h, w, 26 * k * q + 2, rng), 0, 1); tone = np.maximum(tone, rim * (.62 if flesh else .95) - (1 - rim) * 1.2)
        tone = np.clip(tone + S.D, -1, 1 if n not in ('hair', 'beard') else .46)
        if flesh: tone = np.where(tone < 0, tone * .72, tone * .8)
        flat.T = tone.astype(np.float32); flat.C = np.clip(S.C, 0, 1).astype(np.float32); flat.plain = not S.dyed
        if n in ('sole', 'shoe') and p['outline'][:, 1].max() > f(np.array([[0, 12.]]))[0, 1]:
            y = o[:, 1].max(); c = o[o[:, 1] > y - 9 * k]; x1, x2 = c[:, 0].min(), c[:, 0].max(); r = max((x2 - x1) / 2, 8 * k); flat.touch_ = _oval((x1 + x2) / 2 - lx * 5 * k, y - 1 * k, r * 1.12 + 3 * k, 6.5 * k, 17) if n == 'sole' else None
        elif n == 'trousers' and p['outline'][:, 1].max() > f(np.array([[0, 45.]]))[0, 1] and S.F is not None:
            y = o[:, 1].max(); c = o[o[:, 1] > y - 14 * k]; flat.touch_ = _oval(c[:, 0].mean(), y, np.ptp(c[:, 0]) / 2 + 4 * k, 7 * k, 17) if y > f(np.array([[0, 20.]]))[0, 1] else None
        s = m8 if n != 'sleeve' or S.F is None else (m8 * (.08 + .92 * _edge01(S.F.v, .10, .36))).astype(np.uint8)
        U[cut] = np.maximum(U[cut], s)

class _Skin:
    """One part on its way to its relief: H height of folds in pixels, D what is darker or lighter for other reasons, C its colours, seams and dots."""
    def __init__(s, rel, m, x0, y0, q, k, flip, t, p, meta, rng, fine, f, LL): s.rel, s.m, s.x0, s.y0, s.q, s.k, s.flip, s.t, s.p, s.meta, s.r, s.fine, s.f, s.LL = rel, m, x0, y0, q, k, flip, t, p, meta, rng, fine, f, LL; s.H = np.zeros_like(m); s.D = np.zeros_like(m); s.C = rel.C; s.F = None; s.dyed = False; s.own = np.array(p['colour'], np.float32)
    def frame(s, mid): s.F = _Frame(s.m.shape, s.m, s.x0, s.y0, s.q, mid, s.flip); return s.F
    def fold(s, uv, w, d, side=1., ends=(.25, 1.)):
        """A fold from places on the cloth; w, d in units."""
        uv = np.asarray(uv, float); big = max(1., 1.25 / (w * s.k)) ; _ridge(s.H, s.x0, s.y0, s.q, s.F.pt(uv[:, 0], uv[:, 1]), w * s.k * big, d * s.k * min(big, 1.3), side * (-1 if s.flip else 1), ends)
    def seam(s, uv, tone=-.6, w=1.6, colour=None, raw=False):
        p = np.asarray(uv, float)
        if raw: p = np.vstack([a + (b - a) * np.linspace(0, 1, 5)[:, None] for a, b in zip(p[:-1], p[1:])])
        p = s.F.pt(np.clip(p[:, 0], -.93, .93), p[:, 1]); s.rel.seams_.append((curve(p, 14) if 2 < len(p) < 9 and not raw else p, tone, max(.32, w * s.k), None if colour is None else np.array(_c(colour))))
    def dot(s, u, v, r, colour): x, y = s.F.pt(u, v); s.rel.dots_.append((float(x), float(y), max(.4, r * s.k), np.array(_c(colour))))
    def tint(s, a, colour): s.dyed = True; a = np.asarray(a, np.float32)[..., None]; s.C = s.C * (1 - a) + np.array(_c(colour), np.float32) * a
    def per(s, units, least=2.1): return max(units * s.k, least)                                                                   # a repeat never finer than the hand can draw
    def build(s):
        n = s.p['name']; F = None; mt = s.meta; s.rel.seams_ = []; pat = mt['pat']; mid = s.p['middle']
        if n in ('sleeve', 'trousers', 'shorts', 'arm', 'leg') and mid is not None: F = s.frame(mid)
        elif n in BUST: F = s.frame(mid if mid is not None and len(mid) > 2 else s._axis())
        elif n in ('skirt', 'apron', 'scarf', 'neck'): F = s.frame(s._axis())
        elif n == 'hair' and s.t['kind'] == 'tail': F = s.frame(mid)
        if F is None: return s._solid(n)
        trunk = n in BUST or n in ('skirt', 'apron'); u = F.u; su = np.sign(u) * np.abs(u) ** (1.25 if trunk else 1.05) * .97; su = np.clip(su, -.985, .985); z = np.sqrt(1 - su * su); s.flow = np.arctan2(-F.ax, F.ay)
        s.rel.F = s.flow.astype(np.float32); tx, ty = F.ay, -F.ax; al = 0
        if F.M[0][1] < F.M[-1][1]: tx, ty = -tx, -ty
        if ty.mean() > 0: tx, ty = -tx, -ty                                                                                       # towards the top
        if n in BUST: al = np.interp(F.v, [-.6, 0, .45, .8, 1.05, 1.2], [.04, -.12, .0, .16, .42, .7])
        elif n == 'sleeve': al = np.interp(F.v, [-.05, .12, .3, .55, 1], [.5, .18, 0, -.05, -.1])
        getattr(s, '_' + {'arm': 'bare', 'leg': 'bare', 'neck': 'bare', 'shorts': 'legs', 'trousers': 'legs', 'sleeve': 'sleeve', 'skirt': 'skirt', 'apron': 'apron', 'scarf': 'scarf', 'hair': 'tail'}.get(n, 'bust'))(F)
        g = {'sleeve': mt['over'], 'trousers': mt.get('low'), 'shorts': mt.get('low')}.get(n, n)
        if g in pat: s._pattern(F, *pat[g])
        return su * F.ax + al * tx, su * F.ay + al * ty, z
    def _axis(s):
        a = math.radians(s.p['along']); o = np.asarray(s.p['outline']); c = o.mean(0); d = np.array([math.cos(a), math.sin(a)]); z = (o - c) @ d
        if d[1] > 0: d, z = -d, -z
        return np.array([c + d * v for v in np.linspace(z.min(), z.max(), 6)])
    def _bare(s, F): s.D += .0
    # ---- sleeves
    def _sleeve(s, F):
        k, q, mt = s.k, s.q, s.meta; g = mt['over']; quilt = s._quilted(g); knit = g in ('jumper', 'cardigan'); b, inn = F.bend(); d = (.55 if quilt else 1.) * (1.15 if g == 'coat' else 1.); r = s.r; j = .5; w = 9 if s.fine > .6 else 12
        if b > .16:
            a = d * (3.2 + 5.5 * min(1, b)); s.fold([(inn * .98, j), (inn * .3, j - .055), (-inn * .45, j - .15)], w, a, inn); s.fold([(inn * .98, j + .03), (inn * .2, j + .075), (-inn * .5, j + .16)], w, a * .95, -inn)
            s.fold([(inn * .95, j - .06), (inn * .45, j - .17), (inn * .0, j - .27)], w, a * .7, inn); s.D -= .30 * np.exp(-(((F.v - j) / .07) ** 2 + ((F.u - inn * 1.0) / .5) ** 2)) * min(1, b * 1.6)
            if s.fine > .5: s.fold([(-inn * .85, j - .02), (-inn * .5, j + .06), (-inn * .1, j + .2)], w * .8, a * .4, -inn)
        else:
            for z, e in ((.30, 1), (.50, -1), (.68, 1)): s.fold([(-e * .85, z), (0, z + .07), (e * .7, z + .19 + r.uniform(-.02, .03))], w * 1.1, d * 3.4, e)
        s.fold([(inn * .7, .10), (inn * .25, .20), (-inn * .1, .34)], w * 1.2, d * 3.4, inn); s.fold([(-inn * .2, .04), (-inn * .45, .16), (-inn * .5, .30)], w * 1.3, d * 2.4, -inn)
        if not mt.get('large'): s.fold([(.9, .86), (.1, .885), (-.7, .85)], w * .8, d * 3.6, 1); s.fold([(-.9, .80), (-.1, .825), (.6, .78)], w * .8, d * 2.6, 1)
        cuff = F.v1 - 26 * k / F.L
        if knit: s._ribs(F, F.v > cuff); s._stitches(F)
        elif quilt: s._quilt(F, cuff); s._band(F, cuff)
        elif g != 'tshirt' and F.v1 > .8: s._band(F, F.v1 - (30 if g == 'coat' else 20) * k / F.L); 
        if g in ('shirt', 'blouse', 'coat') and F.v1 > .8 and s.fine > .5: s.dot(-inn * .3 or .3, F.v1 - 13 * k / F.L, 2.6, _dim(s.own, .5))
        if not quilt and not mt.get('large'): s.seam([(-.6, .015), (0, -.01), (.6, .03)][::1], -.35, 1.3)
    # ---- the body
    def _bust(s, F):
        k, q, mt = s.k, s.q, s.meta; g = s.p['name']; quilt = s._quilted(g); knit = g in ('jumper', 'cardigan'); d = (.5 if quilt else 1.); beh = mt.get('behind'); st = mt.get('stoop', 0); w = 11 if s.fine > .6 else 14; r = s.r; hem = F.v0 + .02
        lo = 1 if mt.get('turn', 90) < 160 else 0
        # pulled from the armpit to the waist
        s.fold([(-.28, .74), (.08, .52), (.62, .26)], w, d * 5.2, 1); s.fold([(-.36, .64), (-.02, .38), (.40, .08)], w * 1.1, d * 5.4, 1); s.fold([(-.55, .60), (-.42, .34), (-.05, .06)], w, d * 4.4, -1)
        if s.fine > .4: s.fold([(.70, .84), (.45, .66), (.42, .46)], w * .9, d * 3.4, -1)
        if st > 6:                                           # whoever bends has the cloth pushed together before the belly
            for z, e in ((.36, 1.), (.20, .95), (.05, .7)): s.fold([(1., z), (.5, z - .03), (-.05, z + .04)], w * .85, d * min(6, 2.4 + st * .14) * e, 1)
        else: s.fold([(.95, .24), (.3, .17), (-.4, .22)], w, d * 3.6, 1)
        if g in ('coat', 'dress') or hem < -.35:             # the skirts of a coat fall in long folds
            for a, b, e in ((-.62, -.72, 1), (-.12, -.05, -1), (.38, .55, 1)): s.fold([(a * .8, .10), (a, hem * .4), (b, hem - .1)], w * 1.5, d * 5.6, e, (.35, 2.4))
        elif not knit: s.fold([(-.8, hem + .10), (-.1, hem + .13), (.6, hem + .08)], w, d * 3.4, 1)
        if knit:
            cuff = hem + 24 * k / F.L; s.fold([(-.9, cuff + .02), (0, cuff + .035), (.9, cuff + .02)], w * 1.2, d * 5, -1, (.1, 3)); s._ribs(F, F.v < cuff); s._stitches(F)
        elif quilt: s._quilt(F, None); s._band(F, hem + 12 * k / F.L, True)
        else: s._band(F, hem + 7 * k / F.L, True, .5)
        dark = _dim(s.own, .42); front = [(.06 + .0 * z, z) for z in (0, 1)]
        side = math.sin(math.radians(mt.get('turn', 90))); fu = .10 + .62 * side                                                  # where the front edge runs
        if beh:
            if g == 'coat': s.seam([(-.02, .94), (.03, .5), (.0, 0), (-.02, max(hem, -.5))], -.55, 1.7); s._tab(F, .16, -.42, .46)
            elif g in ('jacket', 'shirt', 'blouse') and not quilt: s.seam([(-.8, .82), (0, .78), (.8, .82)], -.45, 1.5)
        elif g in ('coat', 'jacket', 'cardigan', 'shirt', 'blouse', 'waistcoat'):
            top = .98; low = max(hem, -.9); line = [(fu, top), (fu + .04, .6), (fu, .2), (fu - .02, low)]; s.seam(line, -.7, 2.0)
            if g == 'jacket': s.seam([(u + .035, v) for u, v in line], .45, 1.2)
            else:
                for z in np.arange(.80, max(low + .08, -.35), -(.24 if g == 'coat' else .17)): s.dot(fu - .09, z, 3.6 if g == 'coat' else 2.4, '#e9e2d2' if g in ('shirt', 'blouse') else dark)
                if g in ('shirt', 'blouse', 'cardigan'): s.seam([(u - .17, v) for u, v in line], -.35, 1.3)
            if g == 'coat': s.seam([(fu - .02, .62), (fu - .34, .84), (fu - .22, .90), (fu - .30, .99)], -.62, 2.0); s.seam([(fu + .03, .62), (min(.97, fu + .24), .86)], -.5, 1.6)
        if g in ('jacket', 'coat', 'cardigan') and side > .45: a = -.05 if not beh else .45; s.seam([(a, .10), (a + .11, -.01), (a + .22, -.12)] if g != 'coat' else [(a - .12, .02), (a + .28, .0), (a + .28, -.05), (a - .12, -.03), (a - .12, .02)], -.62, 1.6, raw=True)
        if g in ('shirt', 'blouse') and not beh: s.seam([(fu - .5, .66), (fu - .24, .66), (fu - .24, .5), (fu - .37, .47), (fu - .5, .5), (fu - .5, .66)], -.4, 1.2, raw=True)
        if g in ('tshirt', 'dress') : pass
    def _skirt(s, F):
        lo, hi = F.v0, F.v1; w = 13
        for u0, u1, e in ((-.6, -.75, 1), (-.25, -.28, -1), (.12, .22, 1), (.5, .68, -1)): s.fold([(u0 * .7, hi - .12), (u0, (lo + hi) / 2), (u1, lo - .05)], w, 6, e, (.4, 2.6))
        s._band(F, lo + 9 * s.k / F.L, True, .5)
    def _apron(s, F):
        lo, hi = F.v0, F.v1
        for u0, u1, e in ((-.5, -.6, 1), (.05, .1, -1), (.5, .62, 1)): s.fold([(u0 * .5, .52), (u0, .3), (u1, lo - .05)], 12, 4.5, e, (.35, 2.4))
        s.seam([(-.45, .42), (.35, .42)], -.6, 1.8); s.seam([(-.45, .42), (-.45, .27), (-.05, .245), (.35, .27), (.35, .42)], -.45, 1.4); s.seam([(-.05, .42), (-.05, .245)], -.3, 1.2); s.seam([(-.9, lo + .03), (0, lo + .02), (.9, lo + .03)], -.3, 1.2)
    def _scarf(s, F):
        n = 4
        for u0 in (-.5, 0, .5): s.fold([(u0, F.v0), (u0 * .8, .5), (u0, F.v1)], 6, 4, 1, (.1, 3))
        s._ribs(F, F.v > -9, .5)
    # ---- legs
    def _legs(s, F):
        k, mt = s.k, s.meta; g = mt.get('low'); b, inn = F.bend(); inn = inn if b > .08 else 1; w = 10 if s.fine > .6 else 13; j = .51; d = 1.2 if g == 'trousers' else 1.; lng = F.v1 > .7
        s.fold([(.55, .06), (.05, .13), (-.62, .20)], w, d * 4, 1); s.fold([(.75, .13), (.3, .20), (-.3, .32)], w, d * 3.4, 1)
        if b > .16: a = d * (3 + 6 * min(1, b)); s.fold([(inn, j), (inn * .3, j - .05), (-inn * .5, j - .10)], w, a, inn); s.fold([(inn, j + .02), (inn * .25, j + .07), (-inn * .45, j + .13)], w, a, -inn); s.fold([(inn * .97, j - .06), (inn * .5, j - .15), (inn * .1, j - .25)], w, a * .65, inn); s.D -= .32 * np.exp(-(((F.v - j) / .06) ** 2 + ((F.u - inn) / .5) ** 2)) * min(1, b * 1.6)
        elif lng: s.fold([(.95, .50), (.35, .485), (-.35, .51)], w, d * 4.2, 1); s.fold([(.95, .57), (.4, .575), (-.2, .56)], w, d * 3.6, -1)
        if lng:
            s.fold([(-.2, .58), (.05, .70), (.45, .84)], w * 1.2, d * 3.6, 1)
            s.fold([(.95, .845), (.2, .87), (-.6, .85)], w * .85, d * 4.6, 1); s.fold([(-.95, .885), (-.2, .915), (.6, .895)], w * .85, d * 5, 1); s.fold([(.9, .925), (.3, .945), (-.3, .935)], w * .7, d * 3.4, 1)
        if g == 'jeans':
            pale = np.exp(-(((F.v - .49) / .10) ** 2 + ((F.u + .42) / .42) ** 2)) * .34 + np.exp(-(((F.v - .24) / .14) ** 2 + ((F.u + .3) / .4) ** 2)) * .22; s.tint(np.clip(pale * (1 + .5 * _haze(*s.m.shape, 7 * k * s.q + 1.5, s.r)), 0, .6), _mix(s.own, '#e6ecf0', .55))
            s.seam([(.16, .04), (.12, .3), (.12, .7), (.12, F.v1)], -.5, 1.5); 
            if s.fine > .3: s.seam([(.20, .05), (.17, .3), (.17, .7), (.17, F.v1 - .06)], 0, .9, _mix(s.own, '#c08a4a', .6))
            if lng: t = F.v1 - 24 * k / F.L; a = _edge01(F.v, t - .006, t + .006); s.tint(a * .62, _mix(s.own, '#dfe6ea', .55)); s.seam([(-1, t), (0, t + .012), (1, t)], -.75, 1.8); s.seam([(-.95, F.v1 - .012), (0, F.v1), (.95, F.v1 - .012)], .2, 1., '#c08a4a')
            if not s.p['far']: s.seam([(.30, .02), (.78, .03), (.76, .16), (.52, .185), (.30, .155), (.30, .02)], -.45, 1.3)
        elif g == 'trousers' and lng: s.seam([(-.42, .10), (-.40, .4), (-.36, .7), (-.34, F.v1)], .15, 1.2); s.seam([(.22, .03), (.2, .5), (.2, .95)], -.34, 1.3); s._band(F, F.v1 - 10 * k / F.L, False, .5)
        else: s._band(F, F.v1 - 9 * k / F.L, False, .5)
    # ---- how cloth is made
    def _quilted(s, g): w = s.meta['pat'].get(g); return g == 'jacket' if w is None else w[0] == 'quilted'
    def _quilt(s, F, stop):
        p = s.per(33, 5.); v = (F.v - F.v0) * F.L / p + .12 * _haze(*s.m.shape, 30 * s.k * s.q + 2, s.r); x = v - np.floor(v); on = 1. if stop is None else (F.v < stop); y = np.abs(2 * x - 1); s.H += p * s.q * .30 * np.sqrt(np.clip(1 - y ** 2.6, 0, 1)) * on; near = np.exp(-(((1 - y) / .20) ** 2)); s.D -= .42 * near * on
        s.H += near * on * .5 * s.q * p * .16 * _haze(s.m.shape[0], s.m.shape[1], max(1.6, 5 * s.k * s.q), s.r); s.D += .16 * np.exp(-((x - .66) / .16) ** 2) * on
    def _band(s, F, at, below=False, k=1.):
        a = np.array([-1, -.5, 0, .5, 1.]); s.seam(np.stack([a, np.full(5, at) + (-.008 if below else .008) * (1 - a * a)], 1), -.62 * (.5 + .5 * k), 1.6)
    def _ribs(s, F, on, k=1.): p = s.per(7.5); x = np.cos(F.c / p * 2 * np.pi) * on; s.D += .24 * x * k; s.H += .16 * p * s.q * x * k
    def _stitches(s, F):
        p = s.per(10.5, 2.3); x = F.c / p; y = np.abs((x % 1) - .5); z = np.cos(((F.v * F.L) / p * 1.15 + y * 1.1) * 2 * np.pi); s.D += (.10 + .05 * s.fine) * z + .10 * (np.cos(x * 2 * np.pi) < -.75) * -1
    def _tab(s, F, v, a, b): h = 13 * s.k / F.L; s.seam([(a, v), (b, v), (b, v - h), (a, v - h), (a, v)], -.6, 1.5, raw=True); s.dot(a + .08, v - h / 2, 3.2, _dim(s.own, .42)); s.dot(b - .08, v - h / 2, 3.2, _dim(s.own, .42))
    def _pattern(s, F, what, second=None):
        """Stripes, checks, dots, cord and fair isle, in the coordinates of the cloth, so that they go round and break at the folds."""
        dark = sum(s.own) < 1.2; c2 = np.array(second if second is not None else _mix(s.own, '#f4ead6', .8) if dark or what in ('fair isle', 'striped') else _dim(s.own, .5), float) * (.84 if s.p['far'] else 1); g = cv2.GaussianBlur(s.H, (0, 0), 1.) / s.q; v = F.v * F.L + g * 1.5; c = F.c + g * 1.2; soft = 1.1 / s.q
        band = lambda x, p, a: np.clip((a * p / 2 - np.abs((x / p) % 1 - .5) * p) / soft + .5, 0, 1)
        if what == 'striped': s.tint(band(v, s.per(30, 4.4), .42), c2)
        elif what == 'checked':
            p = s.per(40, 6.); a, b = band(v, p, .38), band(c, p, .38); s.tint(.52 * a, c2); s.tint(.52 * b, c2); s.tint(.8 * band(v + p * .5, p, .07), _mix(c2, '#f0d9a0', .6)); s.tint(.8 * band(c + p * .5, p, .07), _mix(c2, '#f0d9a0', .6))
        elif what == 'dotted': p = s.per(26, 4.6); y = v / p; x = c / p + .5 * (np.floor(y) % 2); s.tint(np.clip((.23 * p - np.hypot(x % 1 - .5, y % 1 - .5) * p) / soft + .5, 0, 1), c2)
        elif what == 'cord': p = s.per(8.5); x = np.cos(c / p * 2 * np.pi); s.H += .2 * p * s.q * x; s.D += .17 * x
        elif what == 'fair isle':
            p = s.per(7., 2.); y = np.floor((v - F.v0 * F.L) / p).astype(int); x = np.floor(c / p).astype(int); top = (F.v1 - F.v0) * F.L / p; bands = [np.array([list(r) for r in b]) == 'x' for b in (['x...x...', '.x.x.x.x', '..x...x.', '.x.x.x.x', 'x...x...'], ['...x...x', '..xxx...', '.xx.xx..', '..xxx...', '...x...x'], ['xx..xx..', '..xx..xx'])]
            yoke = s.p['name'] in BUST; a = np.zeros(s.m.shape, bool); line = np.zeros(s.m.shape, bool); start = int(top * (.52 if yoke else .08)); stop = int(top * (.97 if yoke else .36)); y0 = start; i = 0
            while y0 < stop: b = bands[i % 3]; z = (y >= y0) & (y < y0 + len(b)); a |= z & b[np.clip(y - y0, 0, len(b) - 1), x % 8]; line |= y == y0 + len(b) + 1; y0 += len(b) + 3; i += 1
            s.tint(cv2.GaussianBlur(a.astype(np.float32), (0, 0), .6), c2); s.tint(line * .85, _dim(s.own, .5) if not dark else _mix(s.own, '#c9572f', .6))
    # ---- hair, faces, shoes, hats
    def _solid(s, n):
        k, q, mt = s.k, s.q, s.meta; pl = mt.get('head'); d = cv2.distanceTransform((np.pad(s.m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 3).max(); s.rel.seams_ = [(l, -.6, max(.32, 1.8 * k), None) for l in s.p['lines']]
        if n == 'hair': return s._hair(mt, pl)
        if n == 'face' and pl: return s._face(mt, pl[0])
        if n == 'beard': s._strands([((x, y), (x + s.r.normal(0, 3) * k, y + 14 * k)) for x, y in zip(s.r.uniform(s.p['outline'][:, 0].min(), s.p['outline'][:, 0].max(), 90), s.r.uniform(s.p['outline'][:, 1].min() - 8 * k, s.p['outline'][:, 1].max(), 90))])
        if n in ('hand', 'finger', 'thumb'): warm = _mix(s.own, '#d8604a', .16); s.tint(np.full(s.m.shape, .3), warm)
        if n == 'ear': s.tint(np.full(s.m.shape, .5), _mix(s.own, '#d8604a', .30)); s.D -= .2
        o = s.p['outline']; al = s.p['along']
        if n in ('beanie', 'hat', 'cap'):
            F = s.frame(s._up(mt, pl)) if pl else None; s.F = None
            if F is not None:
                band = np.ptp(o[:, 1]) < np.ptp(o[:, 0]) * .5
                if s.t['kind'] == 'bobble': s._strands([(c_ := o.mean(0), c_ + 9 * k * np.array([math.cos(a), math.sin(a)])) for a in s.r.uniform(0, 6.28, 40)], (-.3, .3)); s.rel.seams_ = []; return _pillow(s.m, d)
                if n == 'beanie':
                    s._ribs(F, True, 1.25 if band else .8); s.rel.seams_ = [] if not band else [(o[len(o) // 2:len(o) // 2 + 1].repeat(2, 0), -.3, .3, None)][:0]
                    if not band and 'beanie' in mt['pat']: s._pattern(F, *mt['pat']['beanie'])
                elif n == 'hat' and not band and 'hat' in mt['pat']: s._pattern(F, *mt['pat']['hat'])
                elif n == 'hat': p = s.per(6, 1.8); s.D += .13 * np.cos(F.v * F.L / p * 2 * np.pi)
                s.rel.F = (np.arctan2(F.ay, F.ax) if n == 'hat' else np.arctan2(-F.ax, F.ay)).astype(np.float32)
                su = np.clip(F.u, -1, 1) * .93; v = _edge01(F.v, .3, 1.05) * .85; up = F.T[8]; up = up if up[1] < 0 else -up; return su * F.ax + v * up[0], su * F.ay + v * up[1], np.sqrt(np.clip(1.02 - su * su, .05, 1))
        if n == 'shoe':
            c = o.mean(0); s.tint(.35 * _edge01((np.mgrid[0:s.m.shape[0], 0:s.m.shape[1]][0] / q + s.y0 - c[1]) / (np.ptp(o[:, 1]) / 2), .1, 1), _dim(s.own, .6))
        if n == 'rucksack': s.H += 0; s._straps(o)
        if n in ('table', 'shelf', 'chair', 'wall', 'step', 'stove', 'hob', 'book', 'phone', 'card', 'paper', 'railing', 'frame', 'bar', 'spoon'):
            if s.p['shade'] is not None: c = np.zeros(s.m.shape, np.uint8); cv2.fillPoly(c, [np.round(((s.p['shade'] - (s.x0, s.y0)) * q - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); s.D -= c * (.55 / 255)
            gx, gy, gz = _pillow(s.m, 2.2 * q); return gx * .5, gy * .5, gz * 1.4
        return _pillow(s.m, d * (.95 if n not in ('hand', 'finger', 'thumb') else .75))
    def _straps(s, o): lo, hi = o.min(0), o.max(0); c = (lo + hi) / 2; r = (hi - lo) / 2; s.D += .0
    def _up(s, mt, pl): return s.f(np.array([pl[0](np.array([(-6., y)]))[0] for y in np.linspace(58, 122, 6)]))
    def _strands(s, L, tones=(-.40, -.18, .18, .32), wide=1.):
        """Hair: many strands, each in one of a few tones; they also say which way the hand goes."""
        h, w = s.m.shape; up, dn = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8); g = 3; cs = [np.zeros((h // g + 2, w // g + 2), np.float32) for _ in range(2)]; th = max(1, int(round(wide * 2.6 * s.k * s.q)))
        for l in L:
            p = (np.asarray(l, float) - (s.x0, s.y0)) * s.q; t = tones[int(s.r.integers(len(tones)))]; z = [np.round(p * 16).astype(np.int32)]; cv2.polylines(up if t > 0 else dn, z, False, int(abs(t) * 255), max(1, th - int(s.r.integers(0, 2))), cv2.LINE_AA, 4); d = np.gradient(p, axis=0); a = 2 * np.arctan2(d[:, 1], d[:, 0]); e = np.round(p / g).astype(np.int32)
            for i in range(0, len(p) - 1, 4):
                u, v = e[i].tolist(), e[min(i + 4, len(p) - 1)].tolist()
                for c, z in zip(cs, (math.cos(a[i]), math.sin(a[i]))): cv2.line(c, u, v, z, max(2, int(6 * s.k * s.q / g)))
        c, d = (cv2.resize(cv2.GaussianBlur(z, (0, 0), 1.6), (z.shape[1] * g, z.shape[0] * g), interpolation=cv2.INTER_LINEAR)[:h, :w] for z in cs); a = .5 * np.arctan2(d, c); s.rel.F = np.where(np.hypot(c, d) > .05, a, s.rel.F).astype(np.float32); s.str = (up.astype(np.float32) - dn) / 255; s.D += s.str * (.6 + .4 * s.fine); return s.str
    def _hair(s, mt, pl):
        k, q, r = s.k, s.q, s.r; kind, hair, v = s.t['kind'], mt['hair'], mt['view']; s.rel.seams_ = []; o = np.asarray(s.p['outline']); map_ = lambda pp: s.f(pl[1](np.asarray(pp, float))); n = int(np.clip(100 * k * 2.6, 46, 150))
        if kind == 'bun':
            c = o.mean(0); R = np.ptp(o, 0).mean() / 2; a = r.uniform(0, 6.28, 46); s._strands([[c + R * f * (1 - .25 * t) * np.array([math.cos(b + t * 1.9), math.sin(b + t * 1.9)]) for t in np.linspace(0, 1, 7)] for b, f in zip(a, r.uniform(.25, 1., 46))]); gx, gy, gz = _pillow(s.m, 99 * q); return gx, gy, gz
        whorl = {'side': (-14, 100), 'q': (-2, 102), 'qb': (-8, 94), 'back': (5, 86)}[v]; P = o; i = np.linspace(0, len(P), n, endpoint=False); C = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; e = np.linspace(0, d[-1], n, endpoint=False); E = np.stack([np.interp(e, d, C[:, j]) for j in (0, 1)], 1); cen = map_([(-4, 60)])[0]; L = []
        if hair in ('braid', 'ponytail', 'bun'):
            root = np.array({'bun': {'side': (-40, 80), 'q': (-32, 94), 'qb': (-32, 80), 'back': (0, 84)}, 'ponytail': {'side': (-42, 72), 'q': (-40, 66), 'qb': (-28, 70), 'back': (0, 68)}, 'braid': {'side': (-34, 34), 'q': (-32, 32), 'qb': (-20, 26), 'back': (0, 24)}}[hair][v], float); root = map_([root])[0]
            for a in E:
                for f in (0, r.uniform(.15, .6)): S = a + (root - a) * f; M = (S + root) / 2; out_ = (M - cen); L.append(curve([S, M + out_ * .28 * (1 - f), root + r.normal(0, 1.6, 2) * k], 10))
            if v in ('back', 'qb') and hair == 'braid': pa = map_([(6, 106), (2, 84), (-6, 62)] if v == 'qb' else [(1, 107), (3, 84), (1, 62)]); s.rel.seams_.append((curve(pa, 10), -.55, max(.35, 2 * k), None))
        else:
            w0 = map_([whorl])[0]; top = [map_([z])[0] for z in ({'side': [(20, 104), (-14, 102)], 'q': [(12, 104), (-4, 100)], 'qb': [(8, 105), (-8, 92)], 'back': [(4, 106), (4, 82)]}[v])]; lng = hair in ('bob', 'long')
            for a in E:
                for f in (0, r.uniform(.2, .7)):
                    S = top[0] + (top[1] - top[0]) * r.random() if lng else w0 + r.normal(0, 3, 2) * k; B = a + (S - a) * f * .0; M = S * .5 + a * .5; out_ = M - cen; Z = S + (a - S) * (1 - f * .6)
                    if lng and a[1] > cen[1]: Z = np.array([a[0] + (cen[0] - a[0]) * r.uniform(0, .95), a[1]]); M = np.array([S[0] * .25 + Z[0] * .75, cen[1] - 26 * k]) + (Z[0] - cen[0]) * np.array([.25, 0]); L.append(curve([S, M, (M + Z) / 2 + (r.normal(0, 1.5) * k, 0), Z], 13))
                    else: L.append(curve([S, M + out_ * .32, Z], 10))
            if hair != 'curly' and hair != 'bald': s.rel.seams_.append((curve(np.array(top) if lng else np.array([w0, (w0 + top[0]) / 2 + (0, 2 * k), top[0]]), 8), -.5, max(.35, 2 * k), None))
        if hair == 'curly': L = [[c + 7 * k * np.array([math.cos(t), math.sin(t)]) * (1 + .1 * j) for t in np.linspace(b, b + 4.2, 8)] for j in range(2) for c, b in zip(np.stack([r.uniform(o[:, 0].min(), o[:, 0].max(), n), r.uniform(o[:, 1].min(), o[:, 1].max(), n)], 1), r.uniform(0, 6.28, n))]
        st = s._strands(L); h, w = s.m.shape; Y, X = np.mgrid[0:h, 0:w]; R = 50 * k * mt['hs']; nx, ny = (X / q + s.x0 - cen[0]) / R / 1.02, (Y / q + s.y0 - cen[1]) / R / 1.08; r2 = np.clip(nx * nx + ny * ny, 0, 1); f = 1 / np.sqrt(np.maximum(1, nx * nx + ny * ny)); nx, ny = nx * f * .95, ny * f * .95; nz = np.sqrt(np.clip(1 - .9 * r2, .06, 1))
        lam = nx * s.LL[0] + ny * s.LL[1] + nz * s.LL[2]; g = np.exp(-((lam - .80 - .05 * _haze(h, w, 9 * k * q + 1, r)) / .085) ** 2); g = g * np.clip(.40 + st * 1.2, 0, .8); s.D += g * .62; s.tint(g * .45, _mix(s.own, '#d8843c', .5))                # the light on hair: a band, broken by the strands
        return nx, ny, nz
    def _tail(s, F):
        k, q = s.k, s.q; braid = s.meta['hair'] == 'braid'; s.rel.seams_ = []; L = []
        if braid:
            N = max(3, int(round((F.v1 - F.v0) * F.L / (17 * k)))); x = (F.v - F.v0) / (F.v1 - F.v0) * N; a = x + np.abs(F.u) * .75; left = F.u < .12 * np.sin(x * np.pi); y = np.where(left, a, a + .5); y -= np.floor(y); s.H += 5.5 * k * q * np.sqrt(np.clip(1 - np.abs(2 * y - 1) ** 2.2, 0, 1)); s.D -= .55 * np.exp(-((1 - np.abs(2 * y - 1)) / .22) ** 2)
            for i in range(N * 2 + 1):
                for e in (-1, 1):
                    for z in (0, .3, .6): c = F.v0 + (F.v1 - F.v0) * ((i * .5 if e < 0 else i * .5 + .25) + z) / N / 1.; L.append(F.pt(np.array([e * .95, e * .5, 0]), np.array([c, c + .35 / N * 1., c + .8 / N])))
        else:
            for u0 in np.linspace(-.95, .95, 22): L.append(F.pt(np.array([u0 * .8, u0, u0 * .9, u0 * .4]) + s.r.normal(0, .06, 4), np.linspace(F.v0, F.v1, 4)))
        st = s._strands([curve(l, 9) for l in L], wide=.8); lam = np.clip(F.u, -1, 1) * (F.ax * s.LL[0] + F.ay * s.LL[1]) + np.sqrt(np.clip(1 - F.u ** 2, 0, 1)) * s.LL[2]; s.D += .3 * _edge01(lam, .8, .97) * (1 + st)
    def _face(s, mt, pl):
        k, v = s.k, mt['view']; q = s.q; h, w = s.m.shape; map_ = lambda pp: s.f(pl(np.asarray(pp, float))); big = 100 * k > 15
        def spot(pp, blur): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(((map_(pp) - (s.x0, s.y0)) * q - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), max(.5, blur * k * q))
        red = _mix(s.own, '#cf4a3a', .42); dark, light, warm = [], [], []
        if v == 'side':
            dark = [(.34, [(20, 57), (34, 60), (35, 53), (24, 50)], 2.6), (.40, [(36, 35), (44, 36), (39, 32), (34, 32)], 1.6), (.26, [(32, 22), (38, 22), (37, 18), (31, 18)], 1.8), (.38, [(-10, 26), (8, 8), (26, 1), (30, -4), (0, -4), (-20, 20)], 4.5), (.22, [(4, 36), (20, 24), (14, 14), (-2, 24)], 5)]
            light = [(.26, [(22, 88), (34, 80), (37, 66), (26, 68)], 4), (.34, [(36, 54), (45, 41), (41, 40), (33, 52)], 1.8), (.26, [(16, 46), (28, 44), (24, 36), (12, 38)], 3.6), (.22, [(30, 14), (37, 13), (34, 5), (27, 6)], 2.4)]
            warm = [(.55, _oval(18, 37, 12, 8), 6), (.42, _oval(43, 40, 5, 4), 2.5), (.95, [(33, 29.5), (40.5, 29.5), (41, 26.6), (39.6, 22.6), (33, 24.4)], .9)]
        elif v == 'q':
            dark = [(.36, [(-5, 60), (12, 60), (12, 50), (-4, 50)], 2.6), (.34, [(20, 60), (32, 60), (31, 51), (20, 51)], 2.2), (.36, [(14, 37), (26, 38), (22, 32), (14, 32)], 1.6), (.26, [(6, 16), (20, 16), (18, 13), (8, 13)], 1.8), (.4, [(-34, 34), (-14, 10), (6, 0), (6, -6), (-20, -4), (-40, 24)], 5), (.2, [(-24, 40), (-8, 26), (-12, 16), (-26, 26)], 5)]
            light = [(.24, [(-6, 86), (24, 86), (30, 68), (0, 68)], 5), (.36, [(15, 58), (20, 58), (25, 40), (20, 38)], 1.6), (.24, [(-14, 46), (2, 44), (-2, 36), (-14, 38)], 3.4)]
            warm = [(.5, _oval(-9, 35, 10, 8), 6), (.38, _oval(29, 36, 5, 7), 3), (.42, _oval(23, 38, 5, 5), 2.5), (.95, [(4, 21.5), (13, 24.4), (21.6, 22), (14, 16)], .9)]
        elif v == 'qb': dark = [(.35, [(-30, 34), (8, 12), (24, 14), (20, 6), (-20, 10)], 5), (.2, [(16, 44), (28, 34), (24, 22), (14, 26)], 4)]; light = [(.3, [(24, 60), (34, 60), (33, 46), (25, 46)], 2.6)]; warm = [(.6, _oval(25, 40, 7, 9), 4)]
        z = 1. if big else .55
        for a, pp, b in dark: s.D -= a * z * spot(pp, b)
        for a, pp, b in light: s.D += a * z * spot(pp, b)
        for a, pp, b in warm: s.tint(np.clip(a * z * spot(pp, b), 0, 1), red)
        c = map_([(-4, 50)])[0]; R = 50 * k * mt['hs']; Y, X = np.mgrid[0:h, 0:w]; nx, ny = np.clip((X / q + s.x0 - c[0]) / R, -.92, .92), np.clip((Y / q + s.y0 - c[1]) / R / 1.15, -.8, .92); r2 = nx * nx + ny * ny; f = np.minimum(1, .96 / np.sqrt(r2 + 1e-6)); nx, ny = nx * f, ny * f
        s.rel.seams_ = [(l, -.62, max(.3, 1.5 * k), None) for l in (s.p['lines'] if 100 * k > 17 else s.p['lines'][1:2])]
        return nx, ny, np.sqrt(np.clip(1 - nx * nx - ny * ny, .07, 1)) * 1.1

def shadow(parts, foot=None, light=(-1, -.5), length=1.2, wall=None):
    """The outline of the shadow a figure throws: over flat ground from its feet, foreshortened, away from the light; or, with wall, upright on a wall that many points behind it. foot: the height of the ground, y; length: how long it is, in heights of the figure."""
    O = [np.asarray(p['outline'], float) for p in parts if p['name'] not in ('eye', 'brow', 'cheek', 'water', 'line')]; feet = [o[:, 1].max() for p, o in zip(parts, [np.asarray(p['outline'], float) for p in parts]) if p['name'] in ('shoe', 'sole')]; foot = float(foot if foot is not None else max(feet or [o[:, 1].max() for o in O])); H = max(1., foot - min(o[:, 1].min() for o in O)); d = np.hypot(*light) + 1e-9; dx, dy = -light[0] / d, -light[1] / d; g = max(.15, 300 / (H * max(1, length)) / 1.0); g = min(4., 420 / (H * max(1., length)))
    def lie(o):
        o = np.vstack([curve(np.array([a, b]), 3)[:-1] if np.hypot(*(b - a)) > H / 20 else [a] for a, b in zip(o, np.roll(o, -1, 0))]); z = np.maximum(0, foot - o[:, 1])
        if wall is None: return np.stack([o[:, 0] + dx * z * length, foot + np.sign(dy or 1) * (.10 + .32 * abs(dy)) * z * length], 1)
        low = max(1., wall / max(.2, length)); t = np.minimum(z / low, 1); return np.stack([o[:, 0] + dx * wall * t, foot - .3 * wall * t - np.maximum(0, z - low)], 1)
    P_ = [lie(o) for o in O]; a = np.vstack(P_); o0 = a.min(0) - 6; s = ((a.max(0) + 6 - o0) * g).astype(int) + 1; m = np.zeros((s[1], s[0]), np.uint8)
    for p in P_: cv2.fillPoly(m, [np.round((p - o0) * g * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(float); k = min(9, len(c) // 8 * 2 + 1); w = np.vstack([c[-k:], c, c[:k]]); c = np.stack([np.convolve(w[:, i], np.ones(k) / k, 'same') for i in (0, 1)], 1)[k:-k]
    return cv2.approxPolyDP(((c + .5) / g + o0).astype(np.float32).reshape(-1, 1, 2), .18, True)[:, 0].astype(float)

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
        c = cl['beanie']
        if 'bobble' in cl: x = -4 if v != 'back' else 0; put('beanie', closed(pl(_oval(x, 128, 13, 12) + np.array([(1.5, -1.)] * 6 + [(-1.5, 1.)] * 6)[np.arange(12) % 2 * 6]), 3), cl['bobble'], 90, soft=1., kind='bobble')
        put('beanie', closed(pl([(-49,62),(-50,88),(-36,110),(-6,120),(22,114),(38,96),(40,76),(0,70)]), 4), c, 90, None, [curve(pl([(-22,114),(-28,92),(-26,78)]), 6), curve(pl([(6,118),(10,98),(10,82)]), 6)], soft=1.6)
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
        r = t.get('relief')
        if r is not None and r.fits(t['outline']):
            o = t['outline'] * scale; x0, y0 = np.maximum(0, np.floor(o.min(0)).astype(int) - 1); x1, y1 = np.minimum(img.shape[1::-1], np.ceil(o.max(0)).astype(int) + 2)
            if x1 <= x0 or y1 <= y0: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [f(t['outline']) - [x0 * 16, y0 * 16]], 255, cv2.LINE_AA, 4); X, Y = np.meshgrid((np.arange(x0, x1) + .5) / scale, (np.arange(y0, y1) + .5) / scale); T, c, _ = r.at(t['outline'], X, Y, t['colour']); T = T[..., None]; c = np.where(T > 0, c + (np.float32([1, .97, .88]) - c) * T * .62, c * (1 + T * np.float32([.72, .70, .55]))); m = m[..., None] / 255.; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + c * 255 * m
            b = np.array(t['colour'])
            for l, k, w, c in r.seams(t['outline']): c = b if c is None else c; c = c * (1 + k * .8) if k < 0 else c + (1 - c) * k; cv2.polylines(img, [f(l)], False, (c * 255).tolist(), max(1, int(round(w * scale))), cv2.LINE_AA, 4)
            for x, y, q, c in r.dots(t['outline']): cv2.circle(img, (int(x * scale * 16), int(y * scale * 16)), int(q * scale * 16), (c * 255).tolist(), -1, cv2.LINE_AA, 4)
            continue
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
