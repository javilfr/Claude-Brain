"""Whitby from above, after its true map (OpenStreetMap)."""
import sys
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
from card import *
px = float(sys.argv[2]) if len(sys.argv) > 2 else 2
s = Sheet(390, 844, px=px, seed=2)
p = town_map(54.4892, -0.6112, 800)
at = p['at']; K = p['scale']
mary, abbey = at(54.48895, -0.61025), at(54.48835, -0.60745)
kirk = [q for q in p['places'] if q[2] == "St Mary's"][0]; mary = kirk[:2]
ruin = [q for q in p['places'] if q[2] == 'Whitby Abbey'][0][:2]
hall = [q for q in p['places'] if q[2] == 'St Hilda'] + [q for q in p['places'] if q[2] == "St. Hilda's"][:1]
near = lambda f, c, r: np.hypot(*(f['rings'][0].mean(0) - c)) < r
p['house'] = [f for f in p['house'] if not near(f, mary, 14) and not near(f, ruin, 24) and not any(near(f, c[:2], 8) for c in hall)]
s.town(p, wide=.9, trees=2)
s.church(*mary, 40, 180)
for c in hall: s.church(*c[:2], 30, 95, roof='#8a7f86')
# the abbey stands without a roof: walls alone
a = math.radians(-8); T = lambda q: np.array([(ruin[0] + (u * math.cos(a) - v * math.sin(a)) * 44, ruin[1] + (u * math.sin(a) + v * math.cos(a)) * 44) for u, v in q])
s.area(T([(-.62, -.34), (.62, -.34), (.62, .34), (-.62, .34)]), '#b7c98c', up=.4)
for q in ([(-.5, -.12), (-.1, -.12), (-.1, -.28), (.1, -.28), (.1, -.12), (.5, -.12), (.5, .12)], [(-.5, .12), (-.5, -.04)], [(.10, .12), (.10, .20)], [(.5, .12), (.18, .12)]): s.line(T(q), 2.6, '#d9c59c', smooth=False, up=5, drape=False)
for u in np.linspace(-.42, .42, 9):
    for v in (-.055, .055): t = np.linspace(0, 6.28, 7)[:-1]; s.area(T([(u, v)]) + np.stack([np.cos(t), np.sin(t)], 1) * .9, '#d9c59c', up=3)
# ships: where the map has water
W = np.zeros((844, 390), np.uint8)
for f in p['water']: cv2.fillPoly(W, [np.int32(q) for q in f['rings']], 1)
for f in p['pier']: cv2.polylines(W, [np.int32(q) for q in f.get('rings', [f.get('line')])], True, 0, 5)
D = cv2.distanceTransform(W, cv2.DIST_L2, 5); r = np.random.default_rng(5); got = []
hulls = ['#b5452f', '#2f5f86', '#e0a63a', '#3f7d68', '#f3ead6', '#7a3f4a']
river = [(x, y) for y in range(450, 838, 2) for x in range(150, 330, 2) if 4.5 < D[y, x] < 9]
for i in r.permutation(len(river)):
    x, y = river[i]
    if len(got) > 26: break
    if all(math.hypot(x - a, y - b) > 17 for a, b in got):
        gy, gx = D[y + 2, x] - D[y - 2, x], D[y, x + 2] - D[y, x - 2]; ang = math.degrees(math.atan2(gx, -gy)); got.append((x, y))
        s.boat(x, y, r.uniform(10, 15), ang + 180 * (r.random() < .5), hull=hulls[len(got) % 6], kind='cabin' if len(got) % 3 == 0 else 'open', up=1.6)
def wake(x, y, a, l):
    c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
    for g in (-1, 1): s.line([(x + (-u * c - g * (.10 + .30 * u / 1.6) * d) * l, y + (-u * d + g * (.10 + .30 * u / 1.6) * c) * l) for u in np.linspace(-.1, 1.0, 6)], l * .045, '#d8efe8', end=.3, up=.25)
wake(318, 226, 205, 62); s.boat(318, 226, 62, 205, kind='sail', hull='#6b4630')
wake(66, 232, -35, 22); s.boat(66, 232, 22, -35, kind='cabin', hull='#b5452f'); wake(161, 262, 85, 14); s.boat(161, 262, 14, 85, kind='cabin', hull='#2f5f86')
s.words('Whitby', ('Fraunces', 700), 72, 195, 112, '#fbf3df', 'middle')
s.words('On foot from the pier to the abbey', ('Inter', 500), 14, 195, 143, '#ffffff', 'middle')
# the walk on its true streets, and names on strips
name = lambda n: next(q[0] for q in p['names'] if q[1] == n)
way = route(p, name('West Pier')[0], name('Swing Bridge').mean(0), name('199 Steps')[-1], (ruin[0] - 14, ruin[1] + 18))
s.line(way, 3.4, '#fffaf0', smooth=False, up=.3); s.line(way, 2, '#1f3f5c', smooth=False, up=0, dash=(5, 3))
for q, c in ((way[0], '#e0a63a'), (way[-1], '#e0a63a')): s.area(oval(*q, 6.5), '#fffaf0', up=2); s.area(oval(*q, 4), c, up=.5)
for t, x, y in (('Abbey', ruin[0] - 2, ruin[1] + 48), ("St Mary's", mary[0] + 40, mary[1] - 24), ('Swing Bridge', 74, name('Swing Bridge').mean(0)[1] + 8)): s.words(t, ('Inter', 600), 12, x, y, '#1f3f5c', 'middle', strip='#fffaf0', pad=(7, 4))
s.words('\u00a9 OpenStreetMap', ('Inter', 500), 9, 382, 836, '#4a4a44', 'right')
s.save(sys.argv[1] if len(sys.argv) > 1 else 'whitby.png')
