"""Single things out of photographs, as stacks of sheets. A thing = (list of (mask, colour, rise), width, height), foot at its lower middle."""
import os, cv2, numpy as np
from paper import rgb, knife, tones
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def photo(name, box=None, high=None):
    """src/name.jpg, cut to box (x0,y0,x1,y1 in its pixels) and brought to `high` pixels, RGB uint8."""
    a = cv2.cvtColor(cv2.imread(f'{R}/src/{name}.jpg'), cv2.COLOR_BGR2RGB)
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    if high: a = cv2.resize(a, (max(1, round(a.shape[1] * high / a.shape[0])), int(high)), interpolation=cv2.INTER_CUBIC if high > a.shape[0] else cv2.INTER_AREA)
    return a
def ch(a): return [a[..., i].astype(np.float32) for i in range(3)]
# what in a photograph is the thing and not the ground behind it
def against_blue(a): r, g, b = ch(a); return (b - r < 42) | ((r + g + b) < 200)
def against_white(a, t=135): return cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), (0, 0), 1) < t
def warm(a): r, g, b = ch(a); return r - b > 28
def white_on_blue(a): r, g, b = ch(a); return (b - r < 62) & (r > 105)

def by_light(a, mask, pal, s, soft=1.2, crumb=30, rise=2.2, even=.6, detail=0, flip=False, facet=.9, hole=None):
    """Stack of sheets by light: the whole outline in pal[0] (dark), on it ever lighter and smaller sheets. soft, crumb, facet in picture pixels, s = pixels per picture pixel."""
    if flip: a, mask = a[:, ::-1], mask[:, ::-1]
    base = knife(mask, soft * s, crumb * s * s, facet * s, 0, hole and hole * s * s); L = tones(cv2.GaussianBlur(a, (0, 0), soft * s), base, len(pal), even, detail * s); out = [(base, pal[0], 0)]
    for i in range(1, len(pal)): out.append((knife(L >= i, soft * s, crumb * s * s, facet * s, 0, hole and hole * s * s) & base, pal[i], i * rise))
    return out, a.shape[1], a.shape[0]
def put(t, thing, x, y, z, flip=False, shade=1.0):
    """Lays a thing with its foot (lower middle) at x, y (picture pixels), its lowest sheet z above the table."""
    sh, w, h = thing; X, Y = x * t.s - w / 2, y * t.s - h
    for m, c, r in sh: t.lay(m[:, ::-1] if flip else m, np.clip((rgb(c) if isinstance(c, str) else c) * shade, 0, 1), z + r, X, Y)

SPRUCE = ['#1F4440', '#2F5F52', '#4B7D62', '#7CA072']; SPRUCE2 = ['#22494A', '#34645C', '#54836F', '#8AA98A']; LARCH = ['#55702F', '#7F9A3C', '#A9BC55', '#D3D884']
PINE = ['#2B4A3A', '#46694A', '#6E8C5A', '#A5B47A']; BIRCH = ['#5E8240', '#86A84E', '#B1C767', '#DDE29A']
def tree(kind, high, s, flip=False):
    """kind: one of the photographed trees; high: picture pixels."""
    h = int(high * s); k = high / 300; so, cr = 1.25 + .7 * k, 26 + 50 * k
    if kind == 'spruceA': a = photo(kind, (110, 115, 580, 885), h); m = against_white(a, 120); p = SPRUCE
    if kind == 'spruceS': a = photo('spruceA', (590, 520, 800, 858), h); m = against_white(a, 120); p = SPRUCE2
    if kind == 'spruceC': a = photo(kind, (265, 285, 645, 683), h); m = against_blue(a) & _cone(a, 255); p = SPRUCE2
    if kind == 'spruceB': a = photo(kind, (340, 200, 850, 985), h); m = _cone(a); p = SPRUCE2
    if kind == 'larchA': a = photo(kind, (45, 70, 610, 540), h); m = warm(a) & _crown(a); p = LARCH
    if kind == 'larchB': a = photo(kind, (190, 0, 768, 960), h); m = warm(a) & (_cone(a, 255)); p = LARCH
    if kind == 'pineA': a = photo(kind, (394, 50, 800, 548), h); m = against_blue(a) & (cv2.cvtColor(a, cv2.COLOR_RGB2GRAY) < 150); p = PINE
    if kind == 'pineB': a = photo(kind, (172, 180, 553, 632), h); m = against_white(a, 118); p = PINE
    if kind == 'birchB': a = photo(kind, (50, 20, 625, 880), h); m = against_white(a, 112) & _crown(a); p = BIRCH
    sh, w, H = by_light(a, m, p, s, so, cr, 2.4, .55, 0, flip)
    if kind.startswith('pine'):        # a pine's trunk is red in the sun
        T = np.zeros((H, w), np.uint8); c = .47 if kind == 'pineA' else .52; c = 1 - c if flip else c
        cv2.fillPoly(T, [(np.array([[c-.014, .45], [c+.014, .45], [c+.03, 1], [c-.03, 1]]) * (w, H)).astype(np.int32)], 1); sh.insert(1, (T, '#A9663F', 1.2))
    if kind in ('larchB', 'larchA', 'spruceC'):
        T = np.zeros((H, w), np.uint8); cv2.fillPoly(T, [(np.array([[.485, .7], [.515, .7], [.53, 1], [.47, 1]]) * (w, H)).astype(np.int32)], 1); sh.insert(0, (T, '#6E5140', 0))
    if kind == 'birchB':
        T = np.zeros((H, w), np.uint8)
        for q in ([[.40, 1], [.415, .6], [.43, .3], [.445, .3], [.445, .62], [.445, 1]], [[.50, 1], [.52, .66], [.58, .36], [.595, .36], [.55, .68], [.54, 1]]):
            q = np.array(q); q[:, 0] = 1 - q[:, 0] if flip else q[:, 0]; cv2.fillPoly(T, [(q * (w, H)).astype(np.int32)], 1)
        sh.insert(2, (T, '#F3EEE2', 3.0))
    return sh, w, H
def _crown(a): h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; return ((x / w - .5) / .5) ** 2 + ((y / h - .44) / .46) ** 2 < 1 + .10 * np.sin(x / w * 21) * np.cos(y / h * 17)
def _cone(a, t=200):
    """The room of a conifer within its box, with a ragged edge, so that a neighbour cut by the box does not come along."""
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); y /= h; x = np.abs(x / w - .5) * 2; r = np.interp(y, [0, .12, .45, .8, .93, 1], [.06, .26, .66, 1.04, .98, .80]); saw = (y * 17) % 1
    return (x < r + (saw - .6) * .20 + .04 * np.sin(y * 57)) & against_white(a, t)
CLOUD = ['#A9BDD0', '#C6D3DE', '#E3E7EA', '#FBF9F3']
def cloud(name, box, high, s, flip=False, pal=CLOUD, least=900):
    """A cumulus out of a photograph of blue sky; least: smallest scrap kept, square picture pixels."""
    a = photo(name, box, int(high * s)); m = white_on_blue(a); m = knife(m, 3 * s, least * s * s, 1.4 * s, 0, 9000 * s * s)
    return by_light(a, m, pal, s, 3.0, 260, 5, .5, 0, flip, 1.4, 4000)
