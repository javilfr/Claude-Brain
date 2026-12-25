"""Every plant and thing of the terrace, each a function that can be called again. x, y: middle of the foot on the ground; k: points to a metre there.
state of the soil: 'wet' (just watered), 'fine', 'dry' (thirsty: pale, shrunk from the rim, cracked, saucer dry), 'empty'."""
import os, sys, math
sys.path.insert(0, os.environ['LOOK'] + '/hands')
import numpy as np, cv2
from crayon import *
from crayon import noise, mix, curve, inside, ribbon, rgb, spaced
INK = ['#f7cd46', '#cf2a80', '#8dd0e6', '#2a62b0', '#dc9670', '#2b2742']
CLAY = '#cd7248'
R = np.random.default_rng
F = np.float32
def u(a): a = math.radians(a); return F([math.cos(a), math.sin(a)])

def lime(s, shape, light='#fdf6e6', dark='#eedcc4', seed=1, k=1., along=78):
    """limewash: many thin coats, close in tone"""
    m = s.mask(shape); h, w = m[2].shape
    n = noise(h, w, (60*s.px, 34*s.px), seed, 4); b = noise(h, w, (5*s.px, 16*s.px), seed+9, 2)
    s.area(shape, mix(light, dark, np.clip(.30 + .34*k*n + .10*b, 0, 1)), along=along, mark=1.2, length=26, rough=.045)

def leaf(x, y, L, w, a, c, bend=.12, fold=.34, rib=None):
    """a small leaf: two halves in two lights, pointed, on its stalk"""
    d, t = u(a), np.linspace(0, 1, 8)[:, None]
    n = F([-d[1], d[0]])
    mid = F([x, y]) + d*L*t + n*L*bend*np.sin(t*math.pi)
    pr = np.sin(math.pi*t**.8)**.9*w/2
    up = 1 if n[1] < 0 else -1
    o = [(np.concatenate([mid, (mid+n*up*pr)[::-1]]), None, tone(c, fold)), (np.concatenate([mid, (mid-n*up*pr)[::-1]]), None, tone(c, -fold))]
    if rib is not None: o.append((mid, .05*w+.12, rib, .1))
    return o

def pot(s, x, y, w, h, q=.55, c=CLAY, state='fine', saucer=True, rim=.2, seed=1, salt=.5, chip=False):
    """a clay pot, w wide at the rim, h high; q: how open its ellipses are seen. Returns the middle of the soil and its half width"""
    r = R(seed); rx, rb = w/2, w*.36; yt = y - h
    f = lambda X, Y: mix(mix(tone(c, -.62), tone(c, .03), np.clip((X-x+rx)/(w*.62), 0, 1)), tone(c, .34), np.clip(1-np.abs((X-x-rx*.45)/(rx*.38)), 0, 1)*.8)
    if saucer:
        sq = q*1.02
        s.area(oval(x-w*.12, y-w*.05, rx*1.08, rx*sq*.98), '#6b2f3c', over=True, strength=.75, soft=w*.02)
        s.area(oval(x, y+w*.045, rx*.98, rx*sq*.92), tone(c, -.42)); s.area(oval(x, y, rx*.98, rx*sq*.92), tone(c, .30))
        if state == 'wet':
            s.area(oval(x, y+.2, rx*.89, rx*sq*.82), '#3f6f9e'); s.line(oval(x, y+.2, rx*.80, rx*sq*.73)[4:15], w*.035, '#e8f6fa', .1)
        elif state == 'dry': s.area(oval(x, y+.2, rx*.88, rx*sq*.81), '#efcfae')
        else: s.area(oval(x, y+.2, rx*.88, rx*sq*.81), tone(c, -.12))
    t = np.linspace(0, math.pi, 20)
    low = np.stack([x+rb*np.cos(t), y+rb*q*.9*np.sin(t)-w*.02], 1)
    yr = yt + h*rim
    body = np.concatenate([[[x-rx*.93, yr]], low[::-1], [[x+rx*.93, yr]], np.stack([x+rx*.93*np.cos(t), yr+rx*.93*q*np.sin(t)], 1)])
    s.area(body, f, along=88, length=9, rough=.12)
    if salt:
        L = []
        for _ in range(int(16*salt)):
            a = r.uniform(.15, .85); X = x-rx*.8+a*w*.8; Y = yt+h*r.uniform(.55, .98)+rb*q*.6*math.sin(a*math.pi)
            L.append((curve([[X-w*r.uniform(.02,.08), Y], [X, Y+r.normal(0,.6)], [X+w*r.uniform(.02,.08), Y]], 3), w*r.uniform(.01,.035), tone(c, .55), .1))
        s.strokes(L)
    arc = lambda ry_, dy: np.stack([x+rx*np.cos(t), yt+dy+rx*q*np.sin(t)], 1)
    rimp = np.concatenate([arc(0, 0), arc(0, h*rim)[::-1]])
    s.area(np.concatenate([arc(0, h*rim*.9), (arc(0, h*rim*1.35))[::-1]]), '#5a2438', over=True, strength=.55)
    s.area(rimp, f, along=2, length=8, rough=.1)
    s.area(oval(x, yt, rx, rx*q), tone(c, .32), rough=.08)
    s.area(oval(x, yt+w*.01, rx*.87, rx*q*.86), '#54303a')
    if state == 'empty':
        s.area(oval(x, yt+w*.01, rx*.86, rx*q*.85), lambda X, Y: mix(tone(c, -.12), '#5e303c', np.clip((Y-yt+rx*q*.7)/(rx*q*1.25)+(x-X)/rx*-.22, 0, 1)), along=88, rough=.08)
        s.area(oval(x-rx*.06, yt+rx*q*.34, rx*.46, rx*q*.30), '#4a2632', soft=.5)
        s.edge(rimp, w*.012); return x, yt, rx*.8
    k = .74 if state == 'dry' else .85
    dy = w*.045 if state == 'dry' else w*.012
    col = {'dry': '#ecd6ae', 'fine': '#6a4030', 'wet': '#36201f'}[state]
    s.area(oval(x+(.02*w if state == 'dry' else 0), yt+dy, rx*k, rx*q*k*.98), col, rough=.16, mark=.7, length=2)
    L = []
    for _ in range(int(20+w*1.1)):
        a, d = r.uniform(0, 6.28), math.sqrt(r.random())*k*.93
        L.append((oval(x+rx*d*math.cos(a), yt+dy+rx*q*d*math.sin(a), w*r.uniform(.01,.026), w*r.uniform(.007,.016), 7), None, tone(col, r.choice([-.35, .3, -.2]))))
    if state == 'dry':
        for a in (20, 100, 165, 235, 310):
            e = a + r.uniform(-15, 15); p = [F([x+.02*w, yt+dy]) + u(e+j)*F([rx, rx*q])*k*d for d, j in ((.98,0),(.66,9),(.42,-8),(.2,10))]
            L.append((p, w*.026, '#8a5a44', w*.008))
    if state == 'wet': L.append((oval(x+rx*.25, yt+dy+rx*q*.35, rx*.3, rx*q*.18)[2:12], w*.02, '#8fb4cc', .1))
    s.strokes(L); s.edge(rimp, w*.012)
    return x, yt+dy, rx*k

def bracts(x, y, z, c, r, flower=False):
    """three papery bracts, seen from anywhere"""
    L, a0, sq = [], r.uniform(0, 360), r.uniform(.6, 1)
    for i in range(3):
        a = a0 + 120*i + r.uniform(-14, 14); d, n = u(a)*F([1, sq]), u(a+90)*F([1, sq])
        o = F([x, y]) + F([[0,0], *( d*.45+n*.42,), *( d*.72+n*.30,), *( d*1.05,), *( d*.72-n*.30,), *( d*.45-n*.42,)]).reshape(-1, 2)*z
        L.append((o, None, tone(c, (.24, -.05, -.26)[i])))
        if z > 3.3: L.append(([[x, y], F([x, y])+d*z*.8], z*.06, tone(c, -.45), .1))
    if flower: L.append((oval(x, y, z*.17, z*.17, 6), None, '#fdf3c4'))
    return L

BG = ('#86135c', '#bd1f78', '#de4295', '#f28cbf')
def bougainvillea(s, shape, clumps, trunk=(), size=lambda x, y: 4., n=2600, sprays=(), seed=2, leafy=.2):
    """a mass of clumps; each clump turns from light to shade. trunk: list of (points, width0, width1)"""
    r = R(seed); C = F(clumps); p = F(shape)
    for q, a, b in trunk:
        q = curve(q, 8); s.area(ribbon(q, a, b), '#8d6a55', along=80, round=a*.4)
        s.strokes([(q+F([r.uniform(-.3,.3)*a, 0]), .3, '#4c3340', .1) for _ in range(4)])
    s.area(p, '#5a1a48', rough=.3, length=5, soft=.3)
    a, b = p.min(0), p.max(0); q = r.uniform(a, b, (n*2, 2)); q = q[inside(q, p)][:n]; e = spaced(np.concatenate([p, p[:1]]), 3.2); q = np.concatenate([q, e+r.normal(0, 2.6, e.shape), e+r.normal(0, 1.4, e.shape)])
    D = np.hypot((q[:, None, 0]-C[None, :, 0])/C[None, :, 2], (q[:, None, 1]-C[None, :, 1])/(C[None, :, 2]*.8)); j = D.argmin(1); d = D.min(1)
    li = ((q-C[j, :2])@F([.5, -.86]))/C[j, 2] - .55*np.maximum(0, d-.7)
    L = []
    for i in np.argsort(li + r.normal(0, .25, len(q))):
        (x, y), v = q[i], li[i] + r.normal(0, .12); z = size(x, y)*r.uniform(.75, 1.15)
        g = leafy*(1.5 if v < -.25 else .8)
        if r.random() < g: L += leaf(x, y, z*2.0, z*1.0, r.uniform(20, 160), ('#39582f', '#56783a', '#8ca34d')[int(np.clip(1.4+v*1.6, 0, 2))])
        else: L += bracts(x, y, z, ('#5f1450',)+BG and (('#5f1450',)+BG)[int(np.clip(2.25+v*2.9, 0, 4))], r, v > .25 and r.random() < .5)
    s.strokes(L)
    for q, z in sprays:                                            # long arching shoots
        q = curve(q, 10); L = [(q, .9, '#6c5038', .3)]
        for i in range(3, len(q), 2):
            for _ in range(3 if i > len(q)*.4 else 1):
                e = q[i]+r.normal(0, z*.75, 2); L += bracts(*e, z*r.uniform(.7, 1.05), BG[r.integers(1, 4)], r, r.random() < .3) if r.random() < .74 else leaf(*e, z*2, z, r.uniform(20, 160), '#5d7f3c')
        s.strokes(L)

def lemon(s, x, y, k, state='dry', fruit=True, seed=5):
    """165 cm with its pot; exactly one lemon, hanging free"""
    r = R(seed); w = .62*k; h = .50*k
    cx, cy, rx = pot(s, x, y, w, h, .60, state=state, seed=seed, salt=1.2, rim=.17)
    top = y-1.98*k; H = cy-top; tr = curve([[cx, cy], [cx-1, cy-H*.2], [cx+1, cy-H*.42]], 6)
    tips, L = [], [(tr, .055*k, '#7d6450', .035*k)]
    for a, l, b in ((-150,.34,.36),(-128,.46,.42),(-108,.53,.42),(-88,.58,.42),(-66,.55,.42),(-47,.46,.40),(-28,.38,.36),(-172,.27,.34),(-6,.28,.34)):
        p0 = F([cx+1, cy-H*b]); e = p0+u(a)*H*l*F([.92,1]); m = (p0+e)/2+F([0, -H*.05])
        c = curve([p0, m, e], 9); L.append((c, .028*k, '#74604a', .01*k)); tips.append(c)
        for f in (.45, .7):
            i = int(f*(len(c)-1)); e2 = c[i]+u(a+r.choice([-48, 48]))*H*.2; c2 = curve([c[i], (c[i]+e2)/2+F([0,-1.5]), e2], 6); L.append((c2, .014*k, '#74604a', .006*k)); tips.append(c2)
    s.strokes(L); A = []
    for c in tips:
        for i in range(len(c)//4, len(c)):
            for _ in range(2):
                a = r.choice([1, -1])*r.uniform(35, 80)+math.degrees(math.atan2(*(c[-1]-c[0])[::-1])); a = a*.62+90*.38 if state == 'dry' else a
                A.append((c[i][0]+r.normal(0, .02*k), c[i][1]+r.normal(0, .02*k), a, r.random()))
    fx, fy = x+.57*k, cy-H*.80; q = curve([[cx+1, cy-H*.46], [cx+.22*k, cy-H*.80], [cx+.42*k, cy-H*.98], [fx-.03*k, fy-.20*k], [fx, fy-.13*k]], 7); s.strokes([(q, .030*k, '#74604a', .014*k)]); tips.append(q[:-6])
    A.sort(key=lambda q: q[3]); mid = F([cx, cy-H*.62]); L = []
    for px, py, a, _ in A:
        if math.hypot(px-fx, py-fy+1) < .17*k: continue
        v = ((px-mid[0])*.5-(py-mid[1])*.86)/(H*.42)+r.normal(0, .35)
        c = ('#2e5a38', '#437a3c', '#6a9a40', '#a3bb52')[int(np.clip(1.7+v*1.5, 0, 3))]
        L += leaf(px, py, k*r.uniform(.105, .15), k*r.uniform(.05, .068), a, c, bend=r.uniform(-.2, .2), rib=tone(c, .45))
    s.strokes(L)
    if fruit:
        s.strokes([(curve([[fx-.02*k, fy-.20*k], [fx, fy-.14*k], [fx, fy-.08*k]], 6), .02*k, '#6d7a40')])
        z = .088*k; o = F([fx, fy])+F([[0,-1.25],[.48,-1.08],[.84,-.55],[.92,.05],[.74,.66],[.34,1.10],[.16,1.36],[-.10,1.38],[-.30,1.12],[-.74,.66],[-.92,.05],[-.84,-.55],[-.48,-1.08]])*z
        o = curve(o, 6, True); s.area(o, '#f9d322', rough=.05); s.area(F([fx, fy])+(o-F([fx, fy]))*F([.80,.84])+F([-.12, .10])*z, '#f0b21e', soft=.7, strength=.55); s.area(oval(fx+.24*z, fy-.34*z, .40*z, .52*z, 20, 20), '#fdee8a', soft=.6, strength=.9); s.edge(o, .5, '#a8641c')
        s.strokes([([[fx, fy-.15*k], [fx, fy-.10*k]], .022*k, '#6d7a40')]+leaf(fx, fy-.15*k, .13*k, .055*k, 158, '#5f8f3f')+leaf(fx, fy-.17*k, .12*k, .05*k, -8, '#86a84a'))

def aloe(s, x, y, k, state='dry', pup=True, seed=3, c='#7ba084'):
    """Aloe vera: thick tapering leaves with pale teeth; thirsty: thinner, hollow, the tips brown and turning in"""
    r = R(seed); w = .54*k
    cx, cy, rx = pot(s, x, y, w, .33*k, .60, c='#c98058', state=state, seed=seed, salt=1.6, rim=.24)
    thin = .74 if state == 'dry' else 1.
    for a, l, b in ((-158,.62,14),(-20,.60,-16),(-146,.80,-20),(-34,.80,18),(-100,1.0,8),(-76,1.02,-9),(-128,.95,-14),(-52,.93,15),(-114,.80,-20),(-66,.76,17),(-90,.62,3),(-128,.50,-26),(-50,.52,24)):
        L = .60*k*l; q = [F([cx+math.cos(math.radians(a))*rx*.28, cy-.05*k])]
        for i in range(12): q.append(q[-1]+u(a+b*(i/11)**1.3*(1 if state != 'dry' else 1.5))*L/12)
        q = F(q); t = np.linspace(0, 1, 13)[:, None]; n = np.gradient(q, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]
        wd = .058*k*thin*(1-t**1.7)*(1+.25*np.sin(t*3)); lit = 1 if (n[6]@F([.5,-.86])) > 0 else -1
        s.strokes([(np.concatenate([q+n*wd*1.12, (q-n*wd*1.12)[::-1]]), None, '#2f5048'), (np.concatenate([q+n*wd, (q-n*wd)[::-1]]), None, tone(c, -.12)),
                   (np.concatenate([q+n*lit*wd, (q+n*lit*wd*.1)[::-1]]), None, tone(c, .36)), (q[1:-2]-n[1:-2]*lit*wd[1:-2]*.45, .013*k*thin, tone(c, -.48), .003*k)]
                  + [([q[i]+n[i]*e*wd[i], q[i]+n[i]*e*(wd[i]+.016*k)+(q[i]-q[i-1])*.2], .014*k, '#f3ecc8', .004*k) for i in range(2, 11) for e in (1, -1)]
                  + [(q[10:], .024*k, '#b5714a', .008*k)])
    if pup:
        for a in (-120, -92, -62): s.strokes(leaf(cx+rx*.62, cy+rx*.22, .15*k, .035*k, a, '#93b56c'))

def strelitzia(s, x, y, k, state='fine', seed=4):
    r = R(seed); cx, cy, rx = pot(s, x, y, .50*k, .40*k, .62, c='#4f86a0', state=state, seed=seed, salt=0, rim=.16)
    for a, l, b, z in ((-140,.70,-14,.9),(-42,.72,15,.9),(-124,.98,-10,1),(-60,.94,12,1),(-101,1.10,-5,.95),(-80,1.14,5,1),(-132,.62,-18,.85),(-50,.58,18,.9),(-112,.80,-9,1.05),(-70,.76,9,1.05),(-91,.86,3,1.1)):
        q = [F([cx+math.cos(math.radians(a))*rx*.4, cy+r.uniform(-1, 2)])]; st = l*k*.60
        for i in range(8): q.append(q[-1]+u(a+b*i/8)*st/8)
        s.strokes([(q, .036*k, '#4b7350', .022*k), (F(q)+F([.4,0]), .010*k, '#a9c48c', .006*k)])
        c = ('#4f8063', '#64966a', '#437259', '#7da878')[r.integers(4)]; L = .40*k*z; w = .145*k*z; aa = a+b*1.6; d = u(aa); n = F([-d[1], d[0]])
        t = np.linspace(0, 1, 16)[:, None]; mid = q[-1]+d*L*t+n*L*.10*np.sign(b)*np.sin(t*2.2)
        pr = np.sin(math.pi*t**.80)**.72*w/2; lt = 1 if n@F([.5,-.86]) > 0 else -1
        o = np.concatenate([mid+n*pr, (mid-n*pr)[::-1]])
        s.strokes([(np.concatenate([mid, (mid+n*lt*pr)[::-1]]), None, tone(c, .32)), (np.concatenate([mid, (mid-n*lt*pr)[::-1]]), None, tone(c, -.30))]
                  + [([mid[i], mid[min(15,i+2)]+n[None][0]*e*pr[min(15,i+2)]*.93], .22, tone(c, .05 if e == lt else -.55), .1) for i in range(1, 13) for e in (1,-1)]
                  + [(mid, .020*k, '#e9d9a0', .005*k)])
        s.edge(o, .5)

def monstera_leaf(x, y, L, a, c, r, flat=1.):
    """a heart with deep cuts between its lobes and holes along the rib"""
    d, n = u(a), u(a+90)*flat; P = lambda t, v: F([x, y])+d*L*t+n*L*v; out, V = [], []
    prof = lambda t: .50*max(0., math.sin(math.pi*min(1, (t+.20)/1.2)**.78))**.75
    lt = 1 if n@F([.5,-.86]) > 0 else -1
    for e in (1, -1):
        o = [P(0, 0), P(-.10, .10*e), P(-.15, .24*e), P(-.08, .38*e)]
        cuts = np.linspace(.14, .72, 4)+r.uniform(-.02, .02, 4)
        ts = [0., *cuts, 1.0]
        for i in range(5):
            a0, a1 = ts[i]+.035, ts[i+1]-.03
            for f in (0, .35, .7, 1): t = a0+(a1-a0)*f; o.append(P(t, e*prof(t)*(1 if 0 < f < 1 or i == 4 else .95)))
            if i < 4: dp = r.uniform(.12, .30); o.append(P(ts[i+1]-.10, e*prof(ts[i+1])*dp)); V.append(P(ts[i+1]-.12, e*.02))
        o.append(P(1.04, 0)); out.append((o, None, tone(c, .26 if e == lt else -.24)))
        for i in range(5): t = (ts[i]+ts[i+1])/2; out.append(([P(t-.14, 0), P(t+.02, e*prof(t)*.85)], .018*L, tone(c, .55 if e == lt else .15), .1))
    return out + [([P(0, 0), P(1., 0)], .03*L, tone(c, .6), .1)]

def monstera(s, x, y, k, state='dry', seed=6):
    """behind the glass, 210 cm; the new leaf, still rolled, on the side away from the light"""
    r = R(seed); cx, cy, rx = pot(s, x, y, .46*k, .36*k, .42, c='#ead9bd', state=state, seed=seed, salt=0)
    s.strokes([([[cx, cy], [cx-1, cy-1.35*k]], .055*k, '#8a6b4a', .05*k), (curve([[cx+2, cy], [cx+3, cy-.5*k], [cx-1, cy-1.0*k], [cx+1, cy-1.4*k]], 8), .035*k, '#5d7d45', .02*k)])
    s.strokes([(curve([[cx, cy-1.30*k], [cx+.10*k, cy-1.40*k], [cx+.15*k, cy-1.54*k]], 5), .024*k, '#8fb552', .03*k), ([[cx+.15*k, cy-1.50*k], [cx+.20*k, cy-1.84*k]], .062*k, '#cfe27c', .008*k), ([[cx+.17*k, cy-1.54*k], [cx+.195*k, cy-1.78*k]], .012*k, '#7fa548', .005*k)])
    for h, dx, dy, L, a, c in ((.34,-.42,-.12,.32,140,'#33744c'),(.34,.40,-.10,.32,42,'#2f6d4a'),(.80,.46,-.16,.40,38,'#3c8052'),(.80,-.44,-.14,.42,146,'#3f8a55'),(1.22,-.40,-.14,.40,150,'#4b9a5a'),(1.12,.10,.10,.46,84,'#66b068')):
        p, q = F([cx, cy-h*k]), F([cx+dx*k*.55, cy-(h-dy)*k])
        s.strokes([(curve([p, (p+q)/2+F([0, -3]), q], 6), .02*k, '#6e9a58', .015*k)]+monstera_leaf(*q, L*k, a, c, r))

def passion(s, x, y, ytop, k, state='wet', seed=8):
    """Passiflora caerulea on its drainpipe; leaves of five fingers, tendrils that grip"""
    r = R(seed); w = .10*k
    s.area([[x-w*1.5, ytop+8], [x-w*.5, ytop+4], [x-w*.5, y-4], [x-w*1.5, y-2]], '#a88fa0', over=True, strength=.45, soft=.6)
    s.area(box(x-w/2, ytop, w, y-ytop), lambda X, Y: mix('#4f7f95', '#b9dbe0', np.clip((X-x+w/2)/w, 0, 1)), along=90)
    s.area([[x-w, ytop-4], [x+w, ytop-4], [x+w*.6, ytop+5], [x-w*.6, ytop+5]], '#6f9db0', edge=.5)
    for yy in (ytop+30, (ytop+y)/2, y-34): s.area(box(x-w*.75, yy, w*1.5, 2.6), '#3e6478')
    cx, cy, rx = pot(s, x+1, y+3, .42*k, .32*k, .45, state=state, seed=seed)
    ys = np.linspace(cy, ytop-6, 60); st = np.stack([x+np.sin((cy-ys)/9.5)*w*.95+r.normal(0, .25, 60), ys], 1)
    s.strokes([(curve(st, 3), 1.4, '#5f7a3c', .6)]); L = []
    for i in range(4, 60, 2):
        e = st[i]; sd = 1 if (i//2) % 2 else -1; a = (0 if sd > 0 else 180)+r.uniform(-35, 45)*sd; b = e+u(a)*r.uniform(3, 7.5)
        L.append(([e, b], .5, '#7f9a4c')); z = r.uniform(.115, .165)*k; c = ('#2f6b3f', '#4a8a45', '#6da650', '#3b7a45')[r.integers(4)]
        for j in (-2, 2, -1, 1, 0): L += leaf(*b, z*(1-.16*abs(j)), z*.30, a+j*39+20*sd, c, fold=.25)
    for i in (9, 21, 31, 43, 52):
        e = st[i]; th = np.linspace(0, 6.28*3, 40); L.append((np.stack([x+np.cos(th)*w*.62, e[1]-th*.42+np.sin(th)*1.2], 1), .42, '#b9cf62', .25))
    q = np.linspace(0, 1, 40); L.append((np.stack([x+w+q*9+np.cos(q*20)*2.4*q, ytop+26-q*10+np.sin(q*20)*2.4*q], 1), .5, '#a9c35a', .3))
    s.strokes(L)

def lavender(s, x, y, k, state='fine', seed=9):
    """cut back hard: a grey mound of short shoots, each a tuft of narrow leaves"""
    r = R(seed); cx, cy, rx = pot(s, x, y, .30*k, .24*k, .60, state=state, seed=seed); L = []; A = []
    for _ in range(64):
        a, d = r.uniform(-178, -2), math.sqrt(r.random()); A.append((cx+math.cos(math.radians(a))*d*.235*k, cy+.01*k+math.sin(math.radians(a))*d*.29*k))
    for px, py in A[::3]: L.append((curve([[cx+(px-cx)*.35, cy], [(cx+px)/2+(px-cx)*.12, (cy+py)/2+1], [px, py]], 5), .7, '#6d6455', .4))
    for px, py in sorted(A, key=lambda q: q[1]):
        lean = (px-cx)/(.235*k)*48-90; v = ((px-cx)*.4-(py-cy+.14*k)*.8)/(.2*k); c = tone('#8fb0a4', float(np.clip(v*.4+r.normal(-.05, .2), -.6, .62))); l = r.uniform(.055, .085)*k
        for f in (-.5, 0, .5):
            q = F([px, py])+u(lean)*l*f
            for e in (-52, 52, -24, 24): L.append(([q, q+u(lean+e+r.normal(0, 8))*l*r.uniform(.6, .9)], .016*k, tone(c, r.choice([-.18, 0, .2])), .005*k, .022*k))
        L.append(([F([px, py])+u(lean)*l*.4, F([px, py])+u(lean)*l*1.35], .018*k, tone(c, .3), .005*k))
    s.strokes(L)

def geranium(s, x, y, k, state='fine', seed=10):
    r = R(seed); cx, cy, rx = pot(s, x, y, .30*k, .24*k, .60, c='#e0b04a', state=state, seed=seed, salt=0); L = []
    for i in range(34):
        a = r.uniform(-180, 0); d = math.sqrt(r.random()); p = F([cx+math.cos(math.radians(a))*d*.21*k, cy-1-abs(math.sin(math.radians(a)))*d*.17*k]); z = r.uniform(.040, .058)*k
        c = tone('#4d9048', r.choice([-.4, -.1, .15, .35])); t = np.linspace(0, 6.28, 29)[:-1]; rr = z*(1+.10*np.cos(t*7))
        L += [([[cx, cy], p], .4, '#6a8a4a'), (np.stack([p[0]+rr*np.cos(t), p[1]+rr*.8*np.sin(t)], 1), None, c), (oval(*p, z*.62, z*.48, 14), z*.16, tone(c, -.4)), ]
        L += [([p, p+u(q)*z*.8*F([1,.8])], .2, tone(c, .4), .1) for q in range(0, 360, 60)]
    for hx, hy, z in ((-.13,-.24,.062),(.03,-.33,.074),(.17,-.22,.064),(-.03,-.18,.05)):
        h = F([cx+hx*k, cy+hy*k]); L.append((curve([[cx+hx*k*.3, cy], (h+F([cx, cy]))/2+F([1,0]), h], 5), .6, '#79a052'))
        for q in range(15):
            a, d = r.uniform(0, 360), math.sqrt(r.random())*z*k*.85; p = h+u(a)*d*F([1, .82]); v = -(p-h)[1]/(z*k)
            c = ('#a81a22', '#d92a22', '#ee4a34')[int(np.clip(1.3+v*1.6+r.normal(0,.3), 0, 2))]
            for j in range(5): L.append((oval(*(p+u(j*72+a)*.016*k), .019*k, .015*k, 8, j*72+a), None, tone(c, .12*(j%2))))
    s.strokes(L)

def caper(s, x, y, k, crack=(), leafy=110, seed=11):
    """Capparis spinosa in winter: a woody arm out of the crack, long wands that arch over and hang down the wall, a few round leaves left"""
    r = R(seed); L = []
    c = spaced(curve(crack, 4), 3.5) if len(crack) else None
    if c is not None:
        c = c+r.normal(0, .9, c.shape); L += [(c, .9, '#6d4a4e', .3, 1.7), (c+F([1.0,.3]), .45, '#ffffff', .2)]
        for i in (6, 14, 33, 40): 
            if i < len(c): L.append(([c[i], c[i]+F([r.choice([-6,6]), 4]), c[i]+F([r.choice([-10,10]), 11])], .45, '#8d6a64', .15))
        s.strokes(L)
    kn = F([x-7, y-3]); W, wands, limbs = [], [], []
    for q, w in (([kn, kn+F([-9,-9]), kn+F([-21,-13]), kn+F([-35,-9]), kn+F([-46,1])], .046), ([kn, kn+F([-9,3]), kn+F([-19,12]), kn+F([-25,27]), kn+F([-27,42])], .038), ([kn, kn+F([1,-9]), kn+F([10,-16]), kn+F([23,-13]), kn+F([33,-3])], .036), ([kn, kn+F([2,8]), kn+F([5,20]), kn+F([4,34])], .026)):
        q = curve(F(q), 8)+r.normal(0, .35, (len(curve(F(q), 8)), 2)); W.append((q, w*k, '#7a5847', .012*k)); W.append((q+F([.3,-.5]), w*k*.28, '#b08c70', .004*k)); limbs.append(q)
    for j, m in ((0,17),(1,9),(2,9),(3,5)):                          # wands spring all along the limbs, rise a little, then hang
        for f in np.linspace(.22, 1, m):
            q = limbs[j]; i = min(len(q)-2, int(f*(len(q)-1))); g = q[i+1]-q[i]; b = math.degrees(math.atan2(g[1], g[0])); sd = r.choice([-1, 1]); left = g[0] < 0
            A = b+sd*r.uniform(15, 50); A = A-360 if A > 180 else A; l = r.uniform(.34, .72)*k; n = 18; p_ = [q[i]]; end = 90+r.uniform(-9, 9); dl = (end-A+180) % 360-180
            for h in range(n): p_.append(p_[-1]+u(A+dl*min(1, h/(n-1)*1.5)**1.2+7*math.sin(h*.6+i))*l/n)
            p_ = F(p_); W.append((p_, .015*k, r.choice(['#80604e', '#93745b', '#74584e']), .004*k)); wands.append(p_)
            for i2 in range(4, n-1, 3):
                sd = r.choice([-1, 1]); g = p_[i2+1]-p_[i2]; b = math.degrees(math.atan2(g[1], g[0])); m2 = r.uniform(.06, .16)*k
                e = curve([p_[i2], p_[i2]+u(b+sd*36)*m2*.5, p_[i2]+u(b+sd*14)*m2], 4); W.append((e, .009*k, '#98755f', .003*k)); wands.append(e)
    s.area([ribbon(q+F([-1.5, 7]), 1.6, .7) for q in wands], '#b3a8cc', over=True, strength=.5, soft=.4)
    s.strokes([(curve([[x, y+1], [x-3, y-3], kn], 5), .075*k, '#6b4a42', .05*k), (curve([[x, y], [x-3, y-4.4], kn+F([0,-1])], 5), .016*k, '#b9977a', .008*k)]+W); L = []
    for _ in range(leafy):
        q = wands[r.integers(len(wands))]; p = q[r.integers(len(q)//3, len(q))]+r.normal(0, 1, 2); z = r.uniform(.018, .030)*k; c = tone('#6a9a5c', r.uniform(-.35, .35)) if r.random() < .93 else '#c99a4e'; a = r.uniform(20, 160)
        o = oval(*p, z, z*r.uniform(.6, .9), 14, a); L += [(o, None, tone(c, -.25)), (o[:8], None, tone(c, .25)), ([p-u(a)*z, p+u(a)*z], .2, tone(c, .6), .1)]
    s.strokes(L)

def redstart(s, x, y, k):
    """Phoenicurus ochruros, a male: sooty, ashen crown, pale panel in the wing, the rust tail; x, y: under its feet"""
    P_ = lambda *q: F([[x+a*k, y-b*k] for a, b in q])
    s.strokes([(P_((.05,.35),(.02,0)), .05*k, '#2b2030'), (P_((.2,.35),(.2,0)), .05*k, '#2b2030'), (P_((-.08,.0),(.10,.0)), .04*k, '#2b2030'), (P_((.1,.0),(.28,.0)), .04*k, '#2b2030')])
    s.strokes([(P_((.42,.62),(.62,.62),(1.18,.12),(1.02,.02),(.40,.42)), None, '#d9632c'), (P_((.60,.52),(1.08,.09)), .05*k, '#7a3326')])
    body = curve(P_((-.62,1.18),(-.55,1.36),(-.34,1.46),(-.12,1.40),(.04,1.22),(.30,1.02),(.58,.72),(.62,.55),(.44,.38),(.16,.29),(-.14,.36),(-.38,.58),(-.50,.86),(-.52,1.06)), 5, True)
    s.area(body, '#3a3a4c', round=.24*k, rough=.06); s.strokes([(curve(P_((-.52,1.36),(-.34,1.45),(-.14,1.39),(.02,1.22),(.18,1.08),(-.02,1.14),(-.2,1.27),(-.4,1.31)), 4, True), None, '#8d9fb0'), (curve(P_((-.12,.40),(.16,.32),(.42,.42),(.34,.60),(.02,.62)), 4, True), None, '#9aa2b4'),
        (curve(P_((-.02,1.06),(.26,.98),(.56,.66),(.78,.44),(.46,.50),(.14,.62),(-.06,.84)), 4, True), None, '#262538'), (P_((.10,.86),(.46,.60)), .10*k, '#f1ede6', .03*k), (P_((.02,.96),(.52,.68)), .03*k, '#8d9fb0', .02*k), (P_((.2,.66),(.62,.50)), .03*k, '#8d9fb0', .02*k)])
    s.strokes([(P_((-.58,1.26),(-.86,1.17),(-.58,1.15)), None, '#1c1a28'), (oval(x-.40*k, y-1.26*k, .055*k, .055*k, 12), None, '#141220'), (oval(x-.42*k, y-1.28*k, .02*k, .02*k, 8), None, '#ffffff')])

def can(s, x, y, k, full=True, c='#9fc0cb'):
    """galvanised, one hoop above, one behind, a long spout with its rose; full to the brim"""
    w, h, q = .36*k, .36*k, .46; rx = w/2; t = np.linspace(0, math.pi, 18); yt = y-h
    s.area(oval(x-w*.2, y-w*.12, rx*1.15, rx*q), '#6b2f3c', over=True, strength=.75, soft=.6)
    met = lambda X, Y: mix(mix(tone(c, -.6), tone(c, .05), np.clip((X-x+rx)/(w*.5), 0, 1)), tone(c, .72), np.clip(1-np.abs((X-x-rx*.35)/(rx*.22)), 0, 1))
    s.line([[x-rx*.9, yt+h*.2], [x-rx*1.75, yt+h*.12], [x-rx*1.75, yt+h*.62], [x-rx*.9, yt+h*.75]], .045*k, tone(c, -.35)); s.line([[x-rx*.9, yt+h*.18], [x-rx*1.72, yt+h*.10], [x-rx*1.72, yt+h*.58]], .015*k, tone(c, .5))
    sp = [[x+rx*.7, y-h*.12], [x+rx*1.15, y-h*.30], [x+rx*2.5, yt-h*.10]]
    s.area(ribbon(curve(sp, 8), .13*k, .055*k), c, along=-40, round=.03*k, edge=.4); s.line([[x+rx*.85, yt+h*.12], [x+rx*1.95, yt+h*.16]], .022*k, tone(c, -.4))
    e = F([x+rx*2.62, yt-h*.17]); s.area(F([e+u(-128)*.012*k-u(-38)*.05*k, e+u(142)*.03*k*.5, e+u(52)*.075*k, e+u(-128)*.075*k]), tone(c, -.2)); s.area(oval(*(e+u(-38)*.012*k), .035*k, .085*k, 20, -38), tone(c, .4), edge=.5)
    s.area(np.concatenate([[[x-rx, yt]], np.stack([x+rx*np.cos(t), y-rx*q*.2+rx*q*np.sin(t)-rx*q*.6], 1)[::-1], [[x+rx, yt]]]), met, along=88, length=8, rough=.07)
    for f in (.12, .22, .88): s.line(np.stack([x+rx*np.cos(t), yt+h*f*.92+rx*q*np.sin(t)*.98], 1), .3, tone(c, -.55), smooth=False)
    s.area(oval(x, yt, rx, rx*q), tone(c, .55), edge=.5); s.area(oval(x, yt+.5, rx*.88, rx*q*.85), '#2f6f97' if full else tone(c, -.7))
    if full: s.area(oval(x+rx*.1, yt+1.2, rx*.6, rx*q*.42), '#9fd6ea'); s.line([[x-rx*.4, yt-rx*q*.35], [x+rx*.2, yt-rx*q*.45]], .02*k, '#ffffff', .1)
    a = np.linspace(math.pi, 2*math.pi, 16); s.line(np.stack([x+rx*.97*np.cos(a), yt+h*.95*np.sin(a)*.85], 1), .05*k, tone(c, -.45), smooth=False); s.line(np.stack([x+.3+rx*.97*np.cos(a), yt+h*.95*np.sin(a)*.85-.3], 1)[6:], .017*k, tone(c, .65), smooth=False)

def ring(s, x, y, w, c='#22424e'):
    """the iron ring that carries a pot on the rail: its front half, over the pot"""
    t = np.linspace(-.1, math.pi+.1, 20); s.strokes([(np.stack([x+w*.53*np.cos(t), y+w*.53*.6*np.sin(t)], 1), 1.7, c), (np.stack([x+w*.53*np.cos(t), y-.6+w*.53*.6*np.sin(t)], 1), .4, '#8fb4ba')])
