"""The things on the table, as they are built, in centimetres. Each is one function that can be called again for another view, another state.
World: x right, y away from you, z up; the middle of the half-round lies at (0, 60)."""
import bpy, bmesh, math, os, sys, random, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand3
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
CX, CY = 0.0, 60.0
IDS = {}                                                        # a number for each kind of thing, read again by the brush
def lin(h): h = h.lstrip('#'); return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
_m = {}
def mat(name, col='#888888', rough=.6, img=None, metal=0, sheen=0, coat=0, bump=None, spec=.5, sss=0, attr=None, ext='EXTEND', trans=0, ior=1.45, emit=0):
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links.new; b = n['Principled BSDF']; s = b.inputs
    s['Base Color'].default_value = lin(col); s['Roughness'].default_value = rough; s['Metallic'].default_value = metal; s['Specular IOR Level'].default_value = spec; s['Sheen Weight'].default_value = sheen; s['Coat Weight'].default_value = coat; s['IOR'].default_value = ior
    if sss: s['Subsurface Weight'].default_value = sss; s['Subsurface Radius'].default_value = (1.0, .35, .18); s['Subsurface Scale'].default_value = .35
    if img: t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T}/{img}.png', check_existing=True); t.extension = ext; t.interpolation = 'Cubic'; L(t.outputs['Color'], s['Base Color'])
    if attr: a = n.new('ShaderNodeVertexColor'); a.layer_name = attr; L(a.outputs['Color'], s['Base Color'])
    if bump:
        sc, st, det = bump; no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = sc; no.inputs['Detail'].default_value = det; co = n.new('ShaderNodeTexCoord'); L(co.outputs['Object'], no.inputs['Vector']); bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = st; bu.inputs['Distance'].default_value = .05; L(no.outputs[0], bu.inputs['Height']); L(bu.outputs['Normal'], s['Normal'])
    if trans:                                                   #
        soft = {'glass': .35}.get(name, 0)
    if trans:                                                   # clear plastic and glass: they throw a light shadow, not a black one
        s['Transmission Weight'].default_value = 1; lp = n.new('ShaderNodeLightPath'); tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = tuple(c * trans for c in lin(col)[:3]) + (1,); mx = n.new('ShaderNodeMixShader'); ad = n.new('ShaderNodeMath'); ad.operation = 'MAXIMUM'; ad.inputs[1].default_value = soft; L(lp.outputs['Is Shadow Ray'], ad.inputs[0]); L(ad.outputs[0], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], n['Material Output'].inputs[0])
    if emit: s['Emission Color'].default_value = lin(col); s['Emission Strength'].default_value = emit
    _m[name] = m; return m
def obj(name, v, f, m, kind, uv=None, smooth=False, sub=0, bevel=0, where=None, ms=None, mi=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for x in (ms or [m]): me.materials.append(x)
    if mi: me.polygons.foreach_set('material_index', mi)
    if uv is not None: l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    o.pass_index = IDS.setdefault(kind, len(IDS) + 1)
    if where is not None: o.matrix_world = where
    return o
def at(x, y, z=0, turn=0, tilt=0, roll=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
def box(name, w, d, h, m, kind, where=None, bevel=.04, uvtop=False):
    v = [(sx * w / 2, sy * d / 2, z) for z in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return obj(name, v, f, m, kind, bevel=bevel, where=where)
def lathe(name, prof, m, kind, n=64, where=None, a0=0, a1=360, smooth=True):
    full = a1 - a0 >= 360; A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n if full else n + 1)]; k = len(prof); v = [(r * math.cos(a), r * math.sin(a), z) for a in A for r, z in prof]; f = []
    for i in range(n):
        j = (i + 1) % len(A)
        for q in range(k - 1): f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    return obj(name, v, f, m, kind, smooth=smooth, where=where)
def tube(name, pts, r, m, kind, n=8, rf=None, uv=False):
    """a tube along points; rf(i, angle) -> radius"""
    P = np.array(pts, float); v, f = [], []; tan = np.gradient(P, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]; ref = np.array([0, 0, 1.0]) if abs(tan[0][2]) < .9 else np.array([1.0, 0, 0]); 
    for i, (p, t) in enumerate(zip(P, tan)):
        a = np.cross(t, ref); a /= np.linalg.norm(a); b = np.cross(a, t); 
        for j in range(n): g = 2 * math.pi * j / n; R = rf(i, g) if rf else r; v.append(p + a * R * math.cos(g) + b * R * math.sin(g))
    for i in range(len(P) - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return obj(name, v, f, m, kind, smooth=True)
# ---------------------------------------------------------------- the table
def table(edge=53.4, far=66.0):
    a1 = math.acos(-(far - CY) / edge); ring = [(edge * math.sin(t), CY - edge * math.cos(t)) for t in np.linspace(-a1, a1, 160)]
    m = mat('cloth', rough=1, img='cloth', sheen=.2, bump=(9, .25, 6), spec=.1)
    v = [(x, y, 0) for x, y in ring]; uv = [((x + 32) / 64, y / 68) for x, y in ring]; obj('cloth', v, [tuple(range(len(v)))], m, 'cloth', uv=uv)
    lea = mat('leather', '#4a2023', rough=.38, bump=(2.6, .35, 8), coat=.15); prof = [(53.3, -.3), (53.35, .9), (53.9, 1.75), (55, 2.35), (56.8, 2.75), (59, 2.8), (61.2, 2.5), (63, 1.7), (64.2, .3), (64.6, -1.5), (64.4, -4), (62, -5)]
    n = 220; A = np.linspace(math.radians(180), math.radians(360), n + 1); P = np.array(prof); w = []
    for i, a in enumerate(A):
        for j, (r, z) in enumerate(P): w.append((r * math.cos(a), CY + r * math.sin(a), z))
    k = len(prof); f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]; obj('rail', w, f, lea, 'rail', smooth=True, sub=2)
    br = mat('brass', '#e3a842', rough=.24, metal=1); bead = lambda r, z, q, m, kd: tube('bead', [(r * math.cos(a), CY + r * math.sin(a), z) for a in np.linspace(math.radians(180), math.radians(360), 260)], q, m, kd, n=10)
    bead(53.35, .12, .26, br, 'brass'); bead(55.05, 2.34, .1, mat('piping', '#6d3030', .5), 'rail')
    th = mat('thread', '#f1d9a6', .8); v, f = [], []
    for r in (55.62,):                                                          # the seam: every stitch by itself
        for i, a in enumerate(np.arange(math.radians(245), math.radians(295), .46 / r)):
            c, s = math.cos(a), math.sin(a); q = len(v); l, b = .15, .038
            for u, t, z in ((-l, -b, 0), (l, -b, 0), (l, b, 0), (-l, b, 0), (-l * .7, 0, .07), (l * .7, 0, .07)): v.append((r * c - u * s + t * c, CY + r * s + u * c + t * s, 2.52 + z))
            f += [(q, q + 1, q + 5, q + 4), (q + 1, q + 2, q + 5), (q + 2, q + 3, q + 4, q + 5), (q + 3, q, q + 4)]
    obj('stitch', v, f, th, 'rail')
    wd = mat('wood', '#3a1a12', .35, bump=(1.2, .2, 6)); box('apron', 110, 3.2, 1.0, wd, 'wood', at(0, far + 1.4, -.2), bevel=.25)
# ---------------------------------------------------------------- cards and chips
def card(img, x, y, turn, z=.02, kind='card', w=6.35, d=8.89, bend=.06, where=None, lift=0):
    rc = .33; nx, ny = 26, 14; X = np.concatenate([np.linspace(0, rc, 6)[:-1], np.linspace(rc, w - rc, nx - 9), np.linspace(w - rc, w, 6)[1:]]) - w / 2; v, uv0 = [], []
    for a in X:
        e = max(0, rc - (w / 2 - abs(a))); cut = rc - math.sqrt(max(0, rc * rc - e * e))
        for j in range(ny + 1): b = (-d / 2 + cut) + (d - 2 * cut) * j / ny; v.append((a, b, bend * (2 * b / d) ** 2 + lift * max(0, (b / d + .5)) ** 2)); uv0.append((a / w + .5, b / d + .5))
    k = ny + 1; f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(X) - 1) for j in range(ny)]; uv = [uv0[q] for p in f for q in p]
    o = obj('card_' + img, v, f, mat('card_' + img, rough=.5, img=img, spec=.08), kind, uv=uv, smooth=True, where=where or at(x, y, z, turn)); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .035; s.offset = -1; s.use_rim = True; e = mat('cardedge', '#efe8d8', .7); o.data.materials.append(e); s.material_offset = 1; s.material_offset_rim = 1; return o
_chip = {}
LINES = []                                                      # where the small brush draws knuckles and nails on the hands
def chip(col, where, kind):
    if col not in _chip:
        r, h, n = 1.95, .33, 48; prof = [(r - .12, 0), (r, .06), (r, h - .06), (r - .12, h)]; v = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n) for q, z in prof]; f, uv, mi = [], [], []
        for i in range(n):
            j = (i + 1) % n
            for q in range(3): f.append((i * 4 + q, j * 4 + q, j * 4 + q + 1, i * 4 + q + 1)); uv += [(i / n, q / 3), ((i + 1) / n, q / 3), ((i + 1) / n, (q + 1) / 3), (i / n, (q + 1) / 3)]; mi.append(1)
        top = [i * 4 + 3 for i in range(n)]; bot = [i * 4 for i in range(n)][::-1]
        for ring in (top, bot): f.append(tuple(ring)); uv += [(.5 + v[i][0] / 4, .5 + v[i][1] / 4) for i in ring]; mi.append(0)
        me = obj('chip', v, f, None, kind, uv=uv, ms=[mat('cf_' + col, rough=.45, img='chip_' + col), mat('ce_' + col, rough=.5, img='edge_' + col)], mi=mi); _chip[col] = me.data; bpy.data.objects.remove(me)
    o = bpy.data.objects.new('chip', _chip[col]); bpy.context.scene.collection.objects.link(o); o.matrix_world = where; o.pass_index = IDS.setdefault(kind, len(IDS) + 1); return o
def stack(x, y, cols, seed=3, kind='bet'):
    R = random.Random(seed)
    for i, c in enumerate(cols): chip(c, at(x + R.uniform(-.1, .1), y + R.uniform(-.1, .1), .01 + i * .335, R.uniform(0, 360)), kind)
def tray(x, y, cols, depth=10.0, seed=5):
    R = random.Random(seed); n = len(cols); p = 4.3; w = n * p + .9; blk = mat('tray', '#1c181b', .38)
    box('trayfloor', w, depth + 1, .1, blk, 'tray', at(x, y, .02))
    for s in (-1, 1): box('rim', w + .5, .55, 1.05, blk, 'tray', at(x, y + s * (depth / 2 + .45), 0), .12); 
    for i in range(n + 1): box('wall', .36, depth + .8, 1.0, blk, 'tray', at(x + (i - n / 2) * p, y, 0), .1)
    for i, c in enumerate(cols):
        full = int(depth / .335) - (0, 5, 1, 3, 0, 2)[i % 6]; Y = y - depth / 2 + .12
        for j in range(full): chip(c, Matrix.Translation((x + (i - n / 2 + .5) * p + R.uniform(-.03, .03), Y + j * .335, 1.05)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z'), 'chips')
# ---------------------------------------------------------------- clear things
def acrylic(tint='#f4fbf9'): return mat('acrylic', tint, .02, trans=.93, ior=1.3, spec=.6)
def edge(): return mat('acredge', '#cfc8b8', .25)
def pane(name, w, h, m, kind, where, t=.32):
    o = box(name, w, t, h, m, kind, where, bevel=.05); return o
def discard(x, y, turn=0, w=6.9, d=9.0, h=5.2):
    W = at(x, y, 0, turn); a, e = acrylic(), edge(); K = 'discard'; box('dbase', w, d, .5, a, K, W @ at(0, 0, .02)); box('dfelt', w - .7, d - .7, .08, mat('dfelt', '#1f6a4a', 1, sheen=.3), K, W @ at(0, 0, .56), .02)
    pane('back', w, h, a, K, W @ at(0, d / 2 - .16, .5)); pane('front', w, h * .52, a, K, W @ at(0, -d / 2 + .16, .5))
    for s in (-1, 1):
        x0 = s * (w / 2 - .16); q = [(-d / 2, .5), (d / 2, .5), (d / 2, h + .5), (-d / 2, h * .52 + .5)]; v = [(x0 + t, a_, b_) for t in (-.16, .16) for a_, b_ in q]; obj('side', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], a, K, bevel=.05, where=W)
        v = [(x0 + t, a_, b_ + u) for t in (-.10, .10) for a_, b_, u in ((d / 2, h + .5, 0), (-d / 2, h * .52 + .5, 0), (-d / 2, h * .52 + .5, .07), (d / 2, h + .5, .05))]; obj('e', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], e, K, where=W)
    for yy, hh in ((d / 2 - .16, h), (-d / 2 + .16, h * .52)): box('e', w, .2, .05, e, K, W @ at(0, yy, hh + .5), .0)
def shoe(x, y, turn, left=1.0, cut=.72):
    """the mouth at x, y; turn 0: its body runs straight away from you. left: how full; cut: where the cut card stands (0 mouth .. 1 end)"""
    W = at(x, y, 0, turn); K = 'shoe'; a, e, blk = acrylic(), edge(), mat('shoeblack', '#241a1e', .3, coat=.3); L, w, h = 22.0, 10.0, 7.6
    box('sbase', w, L, .7, blk, K, W @ at(0, L / 2, .02), .1); lean = 28; dep = 10.4 * left
    for s in (-1, 1):
        x0 = s * (w / 2 - .17); q = [(0, .7), (L, .7), (L, h * .62), (3.6, h), (.3, 2.0)]; v = [(x0 + t, a_, b_) for t in (-.17, .17) for a_, b_ in q]; obj('sside', v, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], a, K, bevel=.05, where=W)
        v = [(x0 + t, a_, b_ + u) for t in (-.10, .10) for a_, b_, u in ((L, h * .62, 0), (3.6, h, 0), (3.6, h, .06), (L, h * .62, .06))]; obj('e', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], e, K, where=W)
    pane('send', w, h * .5, a, K, W @ at(0, L - .2, .7))
    F = W @ at(0, .9, .78, 0, 90 - lean); lx, up = 8.89, 6.35; sy, sz = up * math.sin(math.radians(lean)), up * math.cos(math.radians(lean)); long_ = dep / math.cos(math.radians(lean))
    m = mat('deckedge', '#efe7d6', .8); n = m.node_tree.nodes; wv = n.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 1.45; wv.inputs['Distortion'].default_value = 2.6; wv.inputs['Detail'].default_value = 3; rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = lin('#8f7a56'); rp.color_ramp.elements[1].color = lin('#fdf8ea'); sh = n.new('ShaderNodeCombineXYZ'); se = n.new('ShaderNodeSeparateXYZ'); ma = n.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = -math.tan(math.radians(lean)); co = n.new('ShaderNodeTexCoord'); l = m.node_tree.links.new
    l(co.outputs['Object'], se.inputs[0]); l(se.outputs[2], ma.inputs[0]); l(se.outputs[1], ma.inputs[2]); l(ma.outputs[0], sh.inputs[1]); l(sh.outputs[0], wv.inputs['Vector']); l(wv.outputs[0], rp.inputs[0]); l(rp.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    def slab(y0, y1, more, m, kind, wide=lx):
        q = [(y0, 0), (y1, 0), (y1 + sy * more, sz * more), (y0 + sy * more, sz * more)]; v = [(x_, .95 + a_, .76 + b_) for x_ in (-wide / 2, wide / 2) for a_, b_ in q]; return obj('deck', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, kind, bevel=.03, where=W)
    slab(0, long_ * cut, 1, m, K); slab(long_ * cut + .16, long_, 1, m, K); slab(long_ * cut + .02, long_ * cut + .15, 1.2, mat('cutcard', '#ffc21a', .3), 'cut', 9.0)
    slab(long_ + .15, long_ + 2.6, .72, blk, K, 8.6)                                               # the weight that pushes them
    for s in (-1, 1): box('lip', 1.5, 5.9, .4, blk, K, F @ at(s * 4.2, 3.4, .1), .12)                       # the front plate, open in the middle for the finger
    box('lip', 9.9, 1.0, .4, blk, K, F @ at(0, 6.2, .1), .12)
    card('back', 0, 0, 0, kind='shoe', where=F @ at(0, 3.2, .06, 90), bend=0); card('back', 0, 0, 0, kind='shoe', where=W @ at(0, -1.1, .06, 90, 0, 0), bend=0)
def sign(x, y, turn, w=7.9, h=8.9, lean=-14):
    W = at(x, y, 0, turn) @ at(0, 0, .9, 0, lean); K = 'sign'; v = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]; obj('signface', v, [(0, 1, 2, 3)], mat('sign', rough=.5, img='sign'), K, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], where=W)
    pane('signback', w + .7, h + .5, mat('signwood', '#5a2417', .35), K, W @ at(0, .3, -.2), t=.45); box('foot', w + 1.6, 3.4, .75, mat('signwood', '#5a2417', .35), K, at(x, y + .4, .02, turn), .14)
def coaster(x, y, z, r=4.3, turn=0):
    k = 56; v = [(0, 0, .16)] + [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), .16) for i in range(k)] + [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), 0) for i in range(k)]; f = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(1 + i, 1 + k + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k) for i in range(k)]
    obj('coaster', v, f, mat('coaster', rough=.95, img='coaster'), 'days', uv=[(.5 + v[q][0] / 9, .5 + v[q][1] / 9) for p in f for q in p], where=at(x, y, z, turn))
def tumbler(x, y, z, r=3.7, h=8.6, full=.5, seed=2):
    W = at(x, y, z); g = mat('glass', '#ffffff', .0, trans=.95, ior=1.45); K = 'glass'; t = .24; lathe('tumbler', [(0, 0), (r * .86, 0), (r * .9, .15), (r, h), (r - t * .5, h + .1), (r - t, h), (r * .88 - t, 1.3), (r * .7 - t, 1.0), (0, .95)], g, K, 72, W)
    q = r * .885 - t; top = 1.2 + (h - 1.4) * full; lathe('drink', [(0, 1.05), (q * .9, 1.12), (q + .02, 1.5), (q + (r - t - q) * (top / h) - .02, top), (0, top)], mat('whisky', '#f7bd52', .0, trans=.95, ior=1.33), 'drink', 72, W); R = random.Random(seed)
    for i, (a, b, zz) in enumerate(((-.95, .5, top - 1.7), (1.1, -.2, top - 1.45), (.1, 1.4, top - 2.5))): s = 2.05; o = box('ice', s, s * 1.05, s * .95, mat('ice', '#f3fbff', .06, trans=.95, ior=1.31, bump=(1.5, .5, 3)), 'ice', W @ at(a, b, zz, R.uniform(0, 90), R.uniform(-18, 18), R.uniform(-18, 18)), .32)
def book(x, y, z, turn, w=6.3, d=9.2, h=2.1, tilt=0, roll=0):
    """a pocket book, thumbed: boards a little warped, corners rubbed, a ribbon"""
    W = at(x, y, z, turn, tilt, roll); K = 'book'; cl = mat('bookcloth', '#1d4a3c', .85, bump=(16, .5, 2), sheen=.3)
    nx, ny = 24, 34; v, uv0 = [], []
    for i in range(nx + 1):
        for j in range(ny + 1): a, b = i / nx, j / ny; c = min(a, 1 - a) * w; e = min(b, 1 - b) * d; r = max(0, .5 - math.hypot(min(c, .5), min(e, .5)) * .72) if a > .5 and c < .5 and e < .5 else 0; v.append((a * (w - .16) - w / 2 - r * .5, (b - .5) * d + .10 * (1 - b), h + .1 * math.sin(a * 3) * (b - .3) + .75 * max(0, a - .75) ** 1.5 * 3 * (1.2 - b))); uv0.append((a, b))
    k = ny + 1; f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nx) for j in range(ny)]; o = obj('cover', v, f, mat('book', rough=.8, img='book', bump=(16, .45, 2), sheen=.25), K, uv=[uv0[q] for p in f for q in p], smooth=True, where=W); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .2; s.offset = -1
    box('under', w, d, .2, cl, K, W @ at(0, 0, 0), .06); pg = mat('pages', '#f2e2ba', .9, emit=.16); pg_o = box('pages', w - .14, d - .16, h - .30, pg, 'pages', W @ at(.05, 0, .18), .05)
    sp = [(-w / 2 + .12, y_, h / 2) for y_ in np.linspace(-d / 2, d / 2, 12)]; tube('spine', [W @ Vector(p) for p in sp], .8, cl, K, 16, rf=lambda i, g: .3 + .57 * abs(math.sin(g)))
    for i in range(16): zz = .3 + i * (h - .5) / 16; q = [W @ Vector(p) for p in ((-w / 2 + .5, -d / 2 + .075, zz), (w / 2 - .02, -d / 2 + .075, zz), (w / 2 - .02, d / 2 - .075, zz))]; tube('leaf', q, .012 + .008 * (i % 3), mat('leafline', '#a88d5a', .9), 'pages', 4)
    rb = [W @ Vector(p) for p in ((.6, -d / 2 + .5, h - .24), (.7, -d / 2 - .1, h - .4), (.9, -d / 2 - .9, h * .45), (.6, -d / 2 - 1.7, .1), (1.0, -d / 2 - 2.5, .02))]; rb = [tuple(p) for p in rb]; v = []; f = []
    for i, p in enumerate(rb): v += [(p[0] - .2, p[1], p[2]), (p[0] + .2, p[1], p[2])]; f += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)] if i < len(rb) - 1 else []
    o = obj('ribbon', v, f, mat('ribbon', '#c42433', .5, sheen=.4), 'book', smooth=True, sub=2)
def days(x, y, turn, w=5.2, d=6.13, h=1.15, z=0):
    W = at(x, y, z, turn); K = 'days'; pp = mat('padpaper', '#f1e6cc', .9); R = random.Random(4)
    for i in range(9): box('leaves', w - R.uniform(0, .08), d - R.uniform(0, .1), h / 9 - .012, pp, K, W @ at(R.uniform(-.04, .04), R.uniform(-.05, .03), i * h / 9, R.uniform(-.6, .6)), .01)
    nx, ny = 14, 20; v, uv0 = [], []
    for i in range(nx + 1):
        for j in range(ny + 1): a, b = i / nx, j / ny; c = max(0, (a + (1 - b)) / 2 - .62); v.append(((a - .5) * w - c * c * 1.2, (b - .5) * d + c * c * 1.1, h + .02 + c * c * 5)); uv0.append((a, b))
    k = ny + 1; f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nx) for j in range(ny)]; obj('leaf78', v, f, mat('leaf78', rough=.85, img='leaf'), K, uv=[uv0[q] for p in f for q in p], smooth=True, where=W)
    box('bind', w + .16, .95, h + .2, mat('bind', '#1f3f7c', .6), K, W @ at(0, d / 2 - .1, 0), .1)
    for s in (-1, 1): lathe('rivet', [(0, .16), (.13, .14), (.2, .04), (.21, 0)], mat('brass'), K, 20, W @ at(s * 1.6, d / 2 - .1, h + .2))
# ---------------------------------------------------------------- people
def skin(name, col, warm, nail):
    return dict(name=name, col=np.array(lin(col)[:3]), warm=np.array(lin(warm)[:3]), nail=np.array(lin(nail)[:3]))
LIGHT, DARK, OLIVE = skin('s1', '#e0a883', '#cf7560', '#e9ad93'), skin('s2', '#95593b', '#743a2b', '#b8826a'), skin('s3', '#d99e76', '#b96a4f', '#d9a081')
def arm(pose, wrist, fwd, back, side, tone, forearm=None, size=1.0, sleeve=None, cuff=None, kind='hand', start=5.0, wide=1.0, folds=1.0, long=26, seed=1, ribs=False):
    v, f, inf = hand3.hand(pose if isinstance(pose, dict) else hand3.POSES[pose], wrist, fwd, back, side, forearm, size)
    o = obj('hand', v, f, mat('skin_' + tone['name'], rough=.5, sss=.25, attr='c', spec=.35), kind, smooth=True); me = o.data; col = np.tile(tone['col'], (len(v), 1)); nl = np.zeros(len(v) * 3); me.vertices.foreach_get('normal', nl); nl = nl.reshape(-1, 3); bk = np.array(back, float); bk /= np.linalg.norm(bk)
    J = inf['tips']
    for g in range(1, 6):
        for j, s, k in ((1, 1.0, .45), (2, .85, .4), (3, 1.0, .5)):                                             # knuckles and finger ends are warmer
            p = J[f'finger{g}-{j}.R']; d2 = ((v - p) ** 2).sum(1); t = (np.exp(-d2 / (2 * (s * size) ** 2)) * k)[:, None]; col = col * (1 - t) + tone['warm'] * t
        a, b = J[f'finger{g}-2.R'], J[f'finger{g}-3.R']; ax = (b - a) / np.linalg.norm(b - a); u = (v - a) @ ax / np.linalg.norm(b - a); side_n = nl - (nl @ ax)[:, None] * ax; q = nl @ bk if g > 1 else None
        near = np.linalg.norm((v - a) - ((v - a) @ ax)[:, None] * ax, axis=1) < 1.1 * size
        if q is not None: n_ = near & (u > .60) & (u < .97) & (q > .74); col[n_] = tone['nail']
    c = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([col, np.ones((len(v), 1))], 1).astype(np.float32).ravel()); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
    vn = nl
    for g in range(2, 6):
        a, b, t_ = J[f'finger{g}-1.R'], J[f'finger{g}-2.R'], J[f'finger{g}-3.R']; h0 = hand3.base()
        def surf(p, ax):                                                                                         # the point of the skin above a joint, and across the finger
            sd = np.cross(ax, bk); sd /= np.linalg.norm(sd); up_ = np.cross(sd, ax); up_ *= np.sign(up_ @ bk); d_ = v - p; r_ = np.linalg.norm(d_ - (d_ @ ax)[:, None] * ax, axis=1); w_ = (np.abs(d_ @ ax) < .5 * size) & (r_ < 1.15 * size) & (vn @ up_ > .55); q_ = p + up_ * ((d_[w_] @ up_).max() if w_.any() else .6 * size); return q_, sd, up_
        n1 = lambda x: x / np.linalg.norm(x); q1, s1, u1 = surf(a, n1(b - a)); q2, s2, u2 = surf(b, n1(t_ - b)); q3, s3, u3 = surf(b + (t_ - b) * .66, n1(t_ - b))
        LINES.append(dict(kind=kind, size=size, pip=[q1.tolist(), s1.tolist(), n1(b - a).tolist()], dip=[q2.tolist(), s2.tolist(), n1(t_ - b).tolist()], nail=[q3.tolist(), s3.tolist(), n1(t_ - b).tolist()]))
    if sleeve:
        fa = inf['fa']; w0 = np.array(wrist, float); P = [w0 + fa * (start + long * i / 90) for i in range(91)]; R = random.Random(seed); fd = [(R.uniform(.02, .95), R.uniform(0, 6.28), R.uniform(-1.4, 1.4), R.uniform(.10, .30), R.uniform(.02, .045)) for _ in range(26)]
        def rf(i, g):
            t = i / 90; r = (3.55 + 1.75 * t ** .8) * wide * size
            if i < 4 and not ribs: r += .12 * (1 - abs(i - 1.5) / 2.5)
            for (t0, g0, sl, am, wd) in fd: dg = math.atan2(math.sin(g - g0), math.cos(g - g0)); r += am * folds * math.exp(-(dg / 1.0) ** 2) * math.exp(-((t - t0 - sl * .05 * dg) / wd) ** 2)
            if ribs: r += .07 * math.cos(g * 34) * (1 if t > .16 else 1.4) + (.0 if t > .16 else -.35)
            return r
        o = tube('sleeve', P, 1, sleeve, kind + '_sleeve', 180 if ribs else 72, rf); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .22; s.offset = -1
        if cuff:
            P = [w0 + fa * (start - 1.5 + i * .25) for i in range(14)]; o = tube('cuff', P, 1, cuff, kind + '_cuff', 72, lambda i, g: (3.32 + .05 * math.sin(3 * g + 1)) * wide * size); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .16; s.offset = -1
            sd = np.cross(fa, [0, 0, 1]); sd /= np.linalg.norm(sd); up_ = np.cross(sd, fa); up_ *= np.sign(up_[2])
            q = w0 + fa * (start - .75) + (sd * .55 * (-1 if side == 'R' else 1) + up_ * .83) * 3.4 * wide * size; lathe('link', [(0, .22), (.24, .2), (.33, .08), (.33, 0)], mat('brass'), 'brass', 24, Matrix.Translation(q) @ Vector(sd * .55 * (-1 if side == 'R' else 1) + up_ * .83).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return inf
