#!/usr/bin/env python3
"""scene_make.py <phone|desk>[-night] [quick]: one view of the marsh with everything that lives in it.
quick: one try at 1 pixel to a point, all on one cloth, to tries/. Without it: ground/, pieces/ and the joined picture.   scene_make.py json: pieces.json"""
import sys, json, glob; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from marsh import *
from PIL import Image
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = lambda w: font('Vollkorn', w)
TODAY = dict(line='Draw the schoolyard for Hamburg.', then='Then Lübeck’s forms, by Sunday.', t1='Draw the schoolyard', s1='Studio Weide, Hamburg, due Monday', d1='4 days', t2='Send the forms', s2='Stadt Lübeck, due Sunday', d2='3 days',
             t3='Finish the letter', s3='Grün hoch Drei, Bremen, due Tuesday', d3='5 days', worth='Worth it', why='Ribe: wetlands, two days at home', all='All 34', weeks='Four weeks')
DAYS = (4, 3, 5)
UP, ASLEEP = range(1, 7), range(7, 12)                                                      # the rest grazes, 12 and 13 quarrel, some preen
BEATS = [((.10, 1.), (-.05, .82), (.40, .62)), ((.45, .64), (.2, .84), (.05, .98)), ((-.30, .86), (.0, .98), (.3, .74)), ((.25, .80), (.45, .60), (.05, .95)), ((-.12, .96), (-.35, .78), (.2, .70))]

PHONE = dict(size=(390, 844), px=3, k=1., y_sea=238, sea=lambda x: 244 + 6 * np.sin(x / 41. + .6) + 3 * np.sin(x / 17.), banks=[(106, 22, 99, 20, 1)],
    creeks=[([(394, 208), (376, 256), (384, 300), (366, 344), (374, 388), (350, 428), (286, 441), (222, 435), (146, 441), (74, 434), (26, 450), (12, 484), (38, 516), (112, 521), (188, 520), (262, 525), (330, 516), (368, 534), (372, 572), (344, 612)], [44, 24, 16, 20, 19, 22, 13, 15, 12, 15, 20, 17, 21, 12, 15, 12, 15, 21, 20, 34]),
            ([(372, 351), (322, 346), (276, 354), (226, 348), (176, 355), (118, 346), (66, 356), (-20, 346)], [18, 14, 13, 10, 10, 8, 7, 6]), ([(16, 478), (0, 470), (-20, 474)], [12, 9, 8]),
            ([(410, 608), (330, 615), (250, 630), (160, 618), (80, 628), (-30, 622)], [78, 66, 56, 56, 48, 46]),
            ([(254, 640), (246, 676), (226, 706), (244, 742), (224, 778), (242, 820), (230, 870)], [26, 13, 14, 10, 13, 9, 10]), ([(230, 782), (196, 774), (176, 784)], [8, 5, 1]), ([(38, 776), (56, 772)], [9, 15, 10]), ([(350, 748), (366, 754)], [8, 14, 9])],
    title=('Where next,\nNora?', 60, 22, 104, .95), moon=(322, 146, 15),
    words=dict(line=(23, 194, 352, 20.5, 600), then=(23, 217, 340, 16.5, 500), t1=(23, 391, 245, 21, 700), s1=(23, 413, 300, 15, 500), d1=(271, 381, 72, 15, 600, 'right'), t2=(53, 475, 245, 21, 700), s2=(53, 497, 300, 15, 500), d2=(302, 465, 72, 15, 600, 'right'),
               t3=(23, 558, 245, 21, 700), s3=(23, 580, 300, 15, 500), d3=(271, 548, 72, 15, 600, 'right'), worth=(23, 621, 100, 21, 700), why=(23, 641, 232, 15, 500), all=(23, 693, 80, 21, 700), weeks=(268, 697, 114, 21, 700)),
    fields=dict(glasswort=(150, 392), cordgrass=(200, 474), lavender=(150, 562), elymus=(200, 295), sand=(100, 22), channel=None, meadow=(120, 720)), pegs=((343, 402), (374, 486), (343, 569)), pk=(.92, 7.4), flags=((263, 390), (296, 474), (263, 557)), fk=.8,
    nora=(84, 316, 80), nl=1.4, lamp=(130, 262, 1.), fly=((268, 613, -172), (300, 600, -168), (326, 632, -174), (348, 599, -166), (374, 628, -171)), span=48, long=27.5, flock=(12, 672, 380, 834), out=((0, 664, 122, 716), (198, 664, 390, 717), (0, 580, 390, 688)), pair=(74, 742, 60), keep=[50, 706])
DESK = dict(size=(1440, 900), px=2, k=1.35, y_sea=214, sea=lambda x: 224 + 9 * np.sin(x / 95. + .4) + 4 * np.sin(x / 37.), banks=[(1118, 92, 178, 40, 2)],
    creeks=[([(722, 196), (692, 258), (706, 316), (684, 368), (704, 424), (668, 474), (560, 489), (430, 474), (300, 490), (160, 476), (82, 498), (56, 546), (94, 590), (210, 599), (360, 586), (500, 600), (620, 588), (690, 614), (700, 664), (654, 730)], [80, 40, 24, 32, 28, 32, 19, 23, 18, 23, 30, 24, 32, 18, 23, 18, 23, 32, 30, 56]),
            ([(690, 374), (600, 364), (500, 378), (390, 365), (280, 378), (160, 365), (60, 378), (-24, 366)], [28, 20, 18, 14, 14, 12, 10, 8]), ([(70, 548), (24, 538), (-24, 544)], [18, 13, 11]), ([(704, 424), (730, 480), (716, 546), (728, 590), (698, 632)], [22, 15, 17, 14, 20]), ([(330, 372), (340, 350), (326, 334)], [11, 7, 1]),
            ([(-40, 792), (120, 796), (320, 784), (520, 794), (680, 772), (820, 802), (1000, 850), (1250, 906), (1490, 934)], [92, 92, 86, 88, 100, 86, 78, 84, 90]),
            ([(1100, 214), (1066, 262), (1084, 330), (1052, 410), (1096, 490), (1060, 570), (1104, 650), (1070, 730), (1096, 800), (1076, 880)], [46, 22, 18, 20, 16, 19, 16, 19, 18, 30]), ([(1060, 566), (1000, 548), (960, 566), (930, 556)], [13, 9, 6, 1]), ([(1098, 648), (1160, 668), (1200, 652)], [12, 8, 1]), ([(1300, 520), (1336, 528)], [16, 25, 17]), ([(858, 664), (890, 658)], [14, 22, 13])],
    title=('Where next, Nora?', 92, 70, 122, 1.), moon=(985, 158, 24),
    words=dict(line=(72, 166, 800, 30, 600), then=(72, 195, 700, 20, 500), t1=(72, 419, 380, 28, 700), s1=(72, 446, 400, 18, 500), d1=(430, 437, 100, 19, 600, 'right'), t2=(136, 536, 380, 28, 700), s2=(136, 563, 400, 18, 500), d2=(450, 552, 100, 19, 600, 'right'),
               t3=(72, 662, 380, 28, 700), s3=(72, 690, 400, 18, 500), d3=(430, 680, 100, 19, 600, 'right'), worth=(72, 786, 140, 28, 700), why=(72, 812, 330, 18, 500), all=(786, 296, 110, 28, 700), weeks=(1124, 300, 160, 28, 700)),
    fields=dict(glasswort=(300, 425), cordgrass=(400, 545), lavender=(300, 690), elymus=(300, 300), sand=(1118, 92), channel=None, meadow=(900, 400)), pegs=((640, 442), (664, 557), (640, 686)), pk=(1.3, 9.), flags=((398, 420), (420, 536), (398, 664)), fk=1.15,
    nora=(186, 330, 100), nl=1.5, lamp=(250, 262, 1.35), fly=((452, 790, -172), (524, 766, -168), (590, 806, -174), (664, 772, -166), (742, 812, -171)), span=92, long=43, flock=(760, 262, 1412, 846), out=((740, 240, 920, 326), (1020, 240, 1310, 334), (0, 0, 745, 900)), pair=(890, 520, 96), keep=[60, 820])

def land(D):
    L = Land(*D['size'], D['creeks'], D['sea'], seed=5, banks=D['banks']); n, lab = cv2.connectedComponents(L.land.astype(np.uint8), connectivity=4); return L, n, lab

def flock(D, L, lab):
    """twenty-nine places on the meadow, no two alike, all more or less into the west wind. gives [(x, y, turn, bend)]"""
    r = np.random.default_rng(21); x0, y0, x1, y1 = D['flock']; g = D['long']; px, py, pd = D['pair']; pts = [(px, py), (px + pd * 1.05, py + pd * .16), (px + pd * .5, py + pd * .1)]; Kf = 1.25
    cand = np.stack([r.uniform(x0, x1, 9000), r.uniform(y0, y1, 9000)], 1); ok = (L.far(cand[:, 0], cand[:, 1]) > g * .52)
    for a, b, c, d in D['out']: ok &= ~((cand[:, 0] > a) & (cand[:, 0] < c) & (cand[:, 1] > b) & (cand[:, 1] < d + 7 * D['k'] * np.sin(cand[:, 0] / (17. * D['k']))))
    for t in things(D): ok &= np.hypot(cand[:, 0] - t[0], cand[:, 1] - t[1]) > t[2]
    cand = cand[ok]
    while len(pts) < 30:                                                                    # the farthest of some: loose, not even
        c = cand[r.integers(0, len(cand), 60 if D['k'] == 1 else 26)]; q = np.float32(pts); d = np.min(np.hypot(c[:, None, 0] - q[None, :, 0], (c[:, None, 1] - q[None, :, 1]) * Kf), 1); pts.append(tuple(c[d.argmax()]))
    pair, rest = pts[:2], pts[3:]; r.shuffle(rest); out = {12: (*pair[0], 9., .2), 13: (*pair[1], -170., .3)}
    for i, (x, y) in zip([j for j in range(1, 30) if j not in (12, 13)], rest): out[i] = (float(x), float(y), float(-128 + 30 * (drift(np.float32([x / 90]), np.float32([y / 90]))[0] - .5) + r.normal(0, 27)), float(r.uniform(-1, 1)))
    for i, (x, y, a, b) in out.items():                                                      # right under a label a goose looks along it, not into it
        for nm in ('all', 'weeks'):
            q = D['words'][nm]
            if i not in (12, 13) and q[0] - g < x < q[0] + q[2] + 1.4 * g and 0 < y - q[1] < 1.75 * g: out[i] = (x, y, 180. + (a % 17) - 14, b * .3)
    return out
def things(D): return [] if D['k'] == 1 else [(905, 640, 62), (1372, 420, 56), (1330, 726, 58), (840, 500, 0)]

def ground(s, D, L, n, lab, night):
    k = D['k']; W, H = D['size']; at = lambda p: int(L.at(lab, *p)); w = D['words']; kind = {at(p): f for f, p in D['fields'].items() if p}
    water(s, L, C['sea'], C['shoal'], D['y_sea'])
    if night: moon_in_water(s, *D['moon'])
    if k == 1: groyne(s, [(408, 30), (346, 25), (262, 21)], 13, 10, .9)
    else: groyne(s, [(1300, 262), (1330, 190), (1392, 112), (1462, 60)], 19, 15, 1.45)
    if night: moonlight(s, L, D['y_sea'] + 8, quiet([(w['worth'][0] - 8, w['worth'][1] - 30 * k, w['why'][0] + w['why'][2] + 8, w['why'][1] + 10 * k)], 8), int(200 * k * k))
    shore(s, L, wide=5.5 * k); col = {}
    fbox = {}
    for f, (a, b, c) in dict(glasswort=('t1', 's1', 0), cordgrass=('t2', 's2', 1), lavender=('t3', 's3', 2)).items():
        x, y = D['pegs'][c]; fbox[f] = quiet([(w[a][0] - 4, w[a][1] - w[a][3] * .8, x + 6, w[b][1] + w[b][3] * .35)], 8 * k)
    fbox['meadow'] = quiet([(w[a][0] - 6, w[a][1] - 24 * k, w[a][0] + w[a][2] + 4, w[a][1] + 8) for a in ('all', 'weeks')], 10)
    nx, ny, nm = D['nora']; fbox['elymus'] = quiet([(nx - .4 * nm, ny - nm, nx + 1.6 * nm, ny + .3 * nm)], 6)
    order = sorted(range(1, n), key=lambda i: {'sand': 0, 'elymus': 1, 'meadow': 3}.get(kind.get(i, 'meadow'), 2))
    for i in order:
        m = lab == i
        if m.sum() > 250: f = kind.get(i, 'meadow'); field(s, L, m, f, fbox.get(f), 3 + i, k ** .8)
    r = np.random.default_rng(8)
    if k == 1:
        for x, y, R in ((346, 272, 10), (334, 262, 7), (352, 294, 8), (14, 268, 9), (26, 278, 6), (14, 330, 8), (240, 330, 6)): lavender(s, x, y, R, int(x))
        for x, y, R in ((180, 262, 9), (196, 268, 6), (228, 328, 6), (346, 324, 9), (40, 262, 7)): tussock(s, x, y, R, C['elymus'], int(x))
        quadrat(s, 312, 296, 32, 9); rucksack(s, 250, 270, 14, .5); cup(s, 34, 302); staff(s, 216, 306, 276, 322, 4.8); lantern(s, *D['lamp']); plank(s, 326, 328, 321, 368, 16); plank(s, 206, 700, 254, 692, 25, 5, 4)
        for x, p, f in ((52, 'stand', False), (104, 'probe', False), (158, 'rest', True)): wader(s, x, 37 - (x == 158) * 2, .92, pose=p, flip=f, seed=x)
    else:
        for x, y, R in ((28, 262, 14), (56, 276, 10), (20, 300, 11), (44, 340, 12), (74, 262, 9), (660, 270, 13), (664, 300, 11), (650, 332, 9), (300, 262, 10), (1408, 300, 13), (1392, 326, 9), (770, 340, 12), (1240, 800, 13), (800, 700, 12)): lavender(s, x, y, R, int(x))
        for x, y, R in ((350, 266, 13), (372, 278, 9), (100, 268, 10), (560, 344, 11), (470, 262, 9), (880, 340, 12), (1180, 560, 13), (1200, 572, 9), (1400, 620, 13), (780, 560, 12), (980, 760, 13)): tussock(s, x, y, R, C['elymus'], int(x))
        quadrat(s, 606, 300, 50, 9); rucksack(s, 418, 276, 14, .72); cup(s, 104, 334, 7.6); staff(s, 372, 326, 466, 342, 7); tripod(s, 512, 294, .95); lantern(s, *D['lamp']); plank(s, 624, 346, 616, 398, 24); plank(s, 700, 546, 752, 538, 22, 9); plank(s, 1040, 300, 1106, 288, 36, 5, 4)
        driftwood(s, 1372, 420, 78, -14); hare(s, 1330, 726, -158, 1.05); wader(s, 905, 640, 1.35, 'curlew', 'probe', True)
        for x, y, p, f in ((1010, 104, 'stand', False), (1082, 118, 'probe', False), (1160, 98, 'stand', True), (1226, 110, 'rest', True)): wader(s, x, y, 1.45, pose=p, flip=f, seed=x)
    t, size, x, y, lead = D['title']; s.words(t, V(800), size, x, y, ['#fffaf0', '#fbeecb', '#f2d694'] if not night else ['#fff3d4', '#f7dfa4', '#e3b866'], lead=lead)

def pieces(D, geese):
    """[(name, state, print, box, draw)], far to near"""
    k = D['k']; o = []; pk, gap = D['pk']
    for i in range(3):
        x, y = D['pegs'][i]; o += [(f'pegs-{i + 1}', str(n), 1, (x - 8 * gap * pk, y - 26 * pk, 8 * gap * pk + 26 * pk, 36 * pk), lambda t, x=x, y=y, n=n, i=i: pegs(t, x, y, n, pk, gap, i)) for n in range(8)]
        x, y = D['flags'][i]; q = D['fk']; o.append((f'field-{i + 1}', 'here', 1, (x - 16 * q, y - 26 * q, 44 * q, 42 * q), lambda t, x=x, y=y, i=i: flag(t, x, y, D['fk'], i + 2)))
    for i, (x, y, a, b) in sorted(geese.items(), key=lambda q: q[1][1]):
        l = D['long'] * (1 + .10 * math.sin(i * 2.4)); 
        for st in ('graze', 'up', 'asleep'):
            p = st if st != 'graze' else 'quarrel' if i in (12, 13) else 'preen' if i in (15, 20, 26) else 'graze'
            o.append((f'goose-{i:02d}', st, 1, (x - 1.7 * l, y - 1.7 * l, 4.2 * l, 3.4 * l), lambda t, x=x, y=y, a=a, b=b, l=l, p=p, i=i: goose(t, x, y, a, l, p, b, i)))
    x, y, m = D['nora']
    for j, mv in enumerate((0, .8, -.7)):
        def draw(t, mv=mv, x=x, y=y, m=m):
            for q in nora_shadow(x + .06 * m, y, m / 100., D['nl'])[:1]: t.shadow(q, 0, 1.2, .46, SHADE)
            nora(t, x, y, m, move=mv, lit=t.night)
        o.append(('nora', 'draws', j + 1, (x - .5 * m, y - 1.05 * m, 2.5 * m, 1.5 * m), draw))
    for i, (x, y, a) in enumerate(D['fly']):
        sp = D['span'] * (1 + .05 * math.sin(i * 3)); o += [(f'fly-{i + 1}', 'fly', j + 1, (x - .7 * sp, y - .75 * sp, 1.8 * sp, 1.6 * sp), lambda t, x=x, y=y, a=a, b=b, F=F, i=i, sp=sp: goose_fly(t, x, y, a, sp, b, (sp * .30, sp * .11), i, fold=F)) for j, (b, F) in enumerate(BEATS[i])]
    return o
def first(name): return '4 3 5'.split()[int(name[-1]) - 1] if name.startswith('pegs') else {'nora': 'draws', 'fly': 'fly', 'field': 'here'}.get(name.split('-')[0]) or ('up' if int(name[-2:]) in UP else 'asleep' if int(name[-2:]) in ASLEEP else 'graze')
def lay_words(t, D, night):
    for n, q in D['words'].items(): x, y, w, size, wt = q[:5]; al = (q[5:] or ('left',))[0]; t.words(TODAY[n], V(wt), size, x + (w if al == 'right' else 0), y, wcol(n, night), al)
def wcol(n, night): return (C['night_words'] if night else C['cream']) if n not in ('all', 'weeks') or night else C['ink']

def lamps(D, night):
    if not night: return []
    k = D['k']; x, y = D['lamp'][:2]; c = rgb('#ffb45a'); return [(x - 8 * k, y + 26 * k, 158 * k, c * 1.15), (x, y, 40 * k, c * .7)]

def make(view, quick=False):
    form = view.split('-')[0]; night = view.endswith('night'); D = PHONE if form == 'phone' else DESK; W, H = D['size']; px = 1 if quick else D['px']; L, n, lab = land(D); geese = flock(D, L, lab)
    s = Marsh(W, H, px=px, seed=4, cloth='#2a5a8c' if not night else '#142a4a', light=SUN, night=night); s.lamps = lamps(D, night); ground(s, D, L, n, lab, night); P_ = pieces(D, geese)
    if quick:
        for nm, st, j, box_, draw in P_:
            if st == first(nm) and j == 1: draw(s)
        lay_words(s, D, night); s.save(f'{HOME}/tries/{view}.png'); print('land', n, s.count); return
    os.makedirs(f'{HOME}/ground', exist_ok=True); os.makedirs(f'{HOME}/pieces/{view}', exist_ok=True); g = Image.fromarray(s.picture()); g.save(f'{HOME}/ground/{view}.png')
    for f in glob.glob(f'{HOME}/pieces/{view}/*.png'): os.remove(f)
    for nm, st, j, box_, draw in P_:
        a, u, v = piece(px, night, s.lamps, box_, draw, 11); full = Image.new('RGBA', g.size, (0, 0, 0, 0)); full.paste(Image.fromarray(a), (u, v)); full.save(f'{HOME}/pieces/{view}/{nm}.{st}' + (f'.{j}' if j > 1 else '') + '.png', compress_level=3)
    print(view, s.count, len(P_), round(time.time() - s.t0)); join(view)
OVER = {'field': 2, 'pegs': 3, 'goose': 3, 'nora': 4, 'fly': 5}
def join(view):
    """the whole picture out of its ground, its pieces in the order in which scene.py lays them, and the words of today"""
    form = view.split('-')[0]; night = view.endswith('night'); D = PHONE if form == 'phone' else DESK; W, H = D['size']; px = D['px']; whole = Image.open(f'{HOME}/ground/{view}.png').convert('RGBA')
    for nm in sorted((n for n in {os.path.basename(f).split('.')[0] for f in glob.glob(f'{HOME}/pieces/{view}/*.png')}), key=lambda n: (OVER[n.split('-')[0]], n)): whole.alpha_composite(Image.open(f'{HOME}/pieces/{view}/{nm}.{first(nm)}.png'))
    a, u, v = piece(px, night, [], (0, 0, W, H), lambda t: lay_words(t, D, night), 11); whole.alpha_composite(Image.fromarray(a)); whole.convert('RGB').save(f'{HOME}/{view}.png')

def outline_of(L, m, eps=2.2):
    c = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, eps * L.K, True)[:, 0] / L.K - L.pad; return [[round(float(np.clip(x, 0, L.w)), 1), round(float(np.clip(y, 0, L.h)), 1)] for x, y in c]
def notes():
    J = {'keep': {}, 'words': {}, 'areas': {}}
    says = {'nora': 'Nora sits in the grass with a board on her knees and draws; her long shadow lies on the marsh'}
    for i in range(3): says[f'field-{i + 1}'] = f'a small orange surveyor’s flag in a tuft of grass on the {("first", "second", "third")[i]} field'; says[f'pegs-{i + 1}'] = 'surveyor’s pegs with red heads, one for each day that is left; at none the last one lies in the grass'
    for i in range(5): says[f'fly-{i + 1}'] = 'a barnacle goose in flight over the channel, one of the five jobs most worth it'
    for i in range(1, 30): says[f'goose-{i:02d}'] = 'a barnacle goose on the salt meadow, one of the 34 jobs: grazing is open, head up is out and unanswered, asleep is closed'
    for nm, t in says.items(): J[nm] = {'says': t, 'over': OVER[nm.split('-')[0]], 'first': first(nm)}
    for form, D in (('phone', PHONE), ('desk', DESK)):
        L, n, lab = land(D); at = lambda p: L.at(lab, *p); J['keep'][form] = D['keep']; ar = {}; W, H = D['size']
        for nm, f in (('field-1', 'glasswort'), ('field-2', 'cordgrass'), ('field-3', 'lavender'), ('meadow', 'meadow')):
            m = lab == at(D['fields'][f])
            if nm == 'meadow': m = np.isin(lab, [i for i in range(1, n) if (np.nonzero(lab == i)[0].mean() / L.K - L.pad > (650 if form == 'phone' else 1e9)) or (form == 'desk' and np.nonzero(lab == i)[1].mean() / L.K - L.pad > 740 and np.nonzero(lab == i)[0].mean() / L.K - L.pad > 215)]); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((90 if form == 'phone' else 150,) * 2)) > 0
            ar[nm] = outline_of(L, m)
        Y, X = np.mgrid[0:lab.shape[0], 0:lab.shape[1]] / L.K - L.pad; ch = ~L.land & ((Y > 585) & (Y < 655) if form == 'phone' else (Y > 735) & (X < 830) & ((X < 640) | (Y > 745))); lb = cv2.connectedComponents(ch.astype(np.uint8))[1]; ar['channel'] = outline_of(L, lb == L.at(lb, *((120, 622) if form == 'phone' else (300, 790))))
        w = D['words']['weeks']; bx = (200, 674, 386, 712) if form == 'phone' else (1028, 266, 1290, 324); ar['weeks'] = [[bx[0], bx[1]], [bx[2], bx[1]], [bx[2], bx[3]], [bx[0], bx[3]]]; w = D['words']['all']; ar['all'] = [[w[0] - 10, w[1] - w[3] * 1.3], [w[0] + w[2] + 10, w[1] - w[3] * 1.3], [w[0] + w[2] + 10, w[1] + w[3] * .8], [w[0] - 10, w[1] + w[3] * .8]]
        J['areas'][form] = ar; g = flock(D, L, lab); J['areas'][form]['geese'] = {f'goose-{i:02d}': [round(g[i][0], 1), round(g[i][1], 1)] for i in sorted(g)} | {f'fly-{i + 1}': list(q[:2]) for i, q in enumerate(D['fly'])}
        for nm, q in D['words'].items():
            x, y, wd, size, wt = q[:5]; e = J['words'].setdefault(nm, {'font': 'Vollkorn', 'weight': wt, 'size': PHONE['words'][nm][3], 'colour': wcol(nm, False), 'night': wcol(nm, True), 'align': (q[5:] or ('left',))[0], 'lead': 1.25, 'today': TODAY[nm]}); e[form] = [x, round(y - .88 * size, 1), wd, size]
    os.makedirs(f'{HOME}/pieces', exist_ok=True); json.dump(J, open(f'{HOME}/pieces/pieces.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    for v in sys.argv[1].split(','): notes() if v == 'json' else join(v[5:]) if v.startswith('join:') else make(v, 'quick' in sys.argv)
