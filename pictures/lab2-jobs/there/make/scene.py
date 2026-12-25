"""The place as a model in true metres, lit by the sun of 24 December, 11:30 (10.8 degrees high, due right of the view).
python3 scene.py phone|desk scale out.exr [samples]   gives light, normals, positions and what each point is."""
import sys, os, json, math
import numpy as np
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import land
from land import ground, fbm, vnoise, smooth, EYE

from scene_view import VIEW
TABLE_Z = 3.2 + .78
ID = dict(land=1, water=2, town=3, roof=4, train=5, peg=6, gauge=7, rod=8, nora=9, easel=10, sheet=11, table=12, folder=13, laptop=14, screen=15, photo=16, letters=17, bridge=18, card=19, thermos=20, stone=21, pencil=22, stool=23, church=24, sluice=25, small=26, keys=27)
rng = np.random.default_rng(5)


def srgb(c):
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.array(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def node_mat(name, color=(.5, .5, .5), rough=.8, image=None, vcol=False, metal=0., emit=0., spec=.3, bump=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    src = None
    if image:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(image, check_existing=True)
        t.interpolation = 'Cubic'
        t.extension = 'EXTEND'
        src = t.outputs['Color']
    elif vcol:
        t = nt.nodes.new('ShaderNodeAttribute')
        t.attribute_name = 'Col'
        src = t.outputs['Color']
    if src:
        nt.links.new(src, b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*srgb(color), 1)
    if emit:
        if src:
            nt.links.new(src, b.inputs['Emission Color'])
        else:
            b.inputs['Emission Color'].default_value = (*srgb(color), 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


def mesh(name, v, f, mat, idx, col=None, uv=None, smooth_=False):
    me = bpy.data.meshes.new(name)
    v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray):
        n = f.shape[1]
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32))
        me.update(calc_edges=True)
    else:
        me.from_pydata(v.tolist(), [], f)
    me.validate()
    if col is not None:
        a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    if uv is not None:
        l = me.uv_layers.new(name='UV')
        vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        l.data.foreach_set('uv', np.asarray(uv, np.float32)[vi].ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    o.pass_index = ID[idx]
    if smooth_:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    return o


def rot(a, axis='z'):
    c, s = math.cos(a), math.sin(a)
    return np.array({'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]], 'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]]}[axis])


def box(size, at=(0, 0, 0), r=None, base=False):
    x, y, z = np.array(size) / 2
    v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]], float)
    if base:
        v[:, 2] += z
    if r is not None:
        v = v @ np.asarray(r).T
    return v + np.array(at), [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]


def tube(path, rad, n=10, cap=True):
    path = np.array(path, float); rad = np.broadcast_to(rad, len(path))
    v, f = [], []
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        t = t / (np.linalg.norm(t) + 1e-9)
        a = np.cross(t, [0, 0, 1.] if abs(t[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a)
        b = np.cross(t, a)
        for k in range(n):
            w = 2 * math.pi * k / n
            v.append(p + rad[i] * (math.cos(w) * a + math.sin(w) * b))
    for i in range(len(path) - 1):
        for k in range(n):
            f.append([i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k])
    if cap:
        f.append(list(range(n))[::-1]); f.append(list(range((len(path) - 1) * n, len(path) * n)))
    return np.array(v), f


class Batch:
    """many small bodies in one mesh, each with its colour"""
    def __init__(s): s.v, s.f, s.c, s.n = [], [], [], 0
    def add(s, vf, color):
        v, f = vf
        s.v.append(np.asarray(v, float)); s.f += [[i + s.n for i in q] for q in f]
        s.c.append(np.tile(srgb(color) if not isinstance(color, np.ndarray) or color.ndim == 1 else color, (len(v), 1)) if not (isinstance(color, np.ndarray) and color.ndim == 2) else color)
        s.n += len(v)
    def done(s, name, idx, rough=.8, **k):
        # faces do not share vertices, so that colours and edges stay sharp
        return mesh(name, np.concatenate(s.v), s.f, node_mat(name, vcol=True, rough=rough, **k), idx, col=np.concatenate(s.c))


# ---------------------------------------------------------------- land
def marsh_colour(x, y, z, w):
    """what grows where: straw couch grass, green salt grass, brown sea lavender, grey purslane on the banks, mud, rime"""
    r = np.hypot(x, y)
    sc = 1 / np.clip(r / 25, 1, 9)
    a = fbm(x * .10, y * .10 * 1.4, 4, 31); b = fbm(x * .19 + 9, y * .24, 4, 41); c = fbm(x * .9 * sc ** .5, y * .9 * sc ** .5, 3, 51)
    straw, gold, green, rust, silver, mud, wetmud = [srgb(q) for q in ('#cfae6d', '#b98a45', '#8f9a4e', '#8c5a3c', '#a3a888', '#7a5a41', '#5a4436')]
    lerp = lambda p, q, t: p * (1 - t[..., None]) + q * t[..., None]
    col = lerp(np.broadcast_to(straw, x.shape + (3,)), np.broadcast_to(gold, x.shape + (3,)), smooth(-.35, .45, c))
    col = lerp(col, green, .75 * smooth(.08, .30, a))
    col = lerp(col, rust, .8 * smooth(.16, .36, b))
    m = w['creek']; s = w['side']
    col = lerp(col, silver, .7 * smooth(3.4, 1.4, m) * smooth(-.4, .3, c + .2))
    # rime lies where the sun has not been: in hollows and on the tops of the tufts
    rime = smooth(.02, .42, fbm(x * .16, y * .34, 4, 61) + .35 * c)
    col = lerp(col, srgb('#eef1f4'), .72 * rime)
    turf = lerp(np.broadcast_to(srgb('#98a052'), x.shape + (3,)), np.broadcast_to(srgb('#c4b06c'), x.shape + (3,)), smooth(-.3, .4, fbm(x * .5, y * .5, 4, 71)))
    turf = lerp(turf, srgb('#eef2f4'), .45 * smooth(.05, .5, fbm(x * .5, y * .5, 4, 81)) * smooth(140, 60, r))
    col = lerp(col, turf, w['dike'])
    bk = w['bank']
    md = lerp(np.broadcast_to(mud, x.shape + (3,)), np.broadcast_to(wetmud, x.shape + (3,)), smooth(-.3, -.85, z))
    md = md * (1 + .25 * vnoise(x * 3, y * 3, 91))[..., None]
    col = lerp(col, md, smooth(.18, .5, bk) * (1 - w['dike']))
    return np.clip(col, 0, 1)


def build_land(view, dens=1.0):
    nu, nv = int(1100 * dens * max(1, view['w'] / 700)), int(1300 * dens)
    hw = max(view['hx'], view['w'] - view['hx']) / view['f'] * 1.12
    y = np.r_[np.linspace(-6, 1.4, 60)[:-1], 1 / np.linspace(1 / 1.4, 1 / 900, nv)]
    u = np.linspace(-1, 1, nu)
    Y, U = np.meshgrid(y, u, indexing='ij')
    X = U * hw * np.maximum(np.abs(Y), 3) + 0
    Z, w = ground(X, Y)
    col = marsh_colour(X, Y, Z, w)
    # behind the far dike lies the polder, green, with ditches
    far = Y > 178
    pg = np.stack([.27 + .05 * fbm(X * .01, Y * .02, 3, 5), .31 + .05 * fbm(X * .013, Y * .03, 3, 6), .12 + 0 * X], -1)
    dk = w['dike'][..., None]
    behind = smooth(-1, 1, Y - np.interp(X, land.DIKE[1100:][::-1, 0][np.argsort(land.DIKE[1100:][::-1, 0])], land.DIKE[1100:][::-1, 1][np.argsort(land.DIKE[1100:][::-1, 0])]))[..., None] * (Y > 120)[..., None]
    col = col * (1 - behind * (1 - dk)) + pg * behind * (1 - dk)
    Z = np.where((behind[..., 0] > .5) & (dk[..., 0] < .5), .4 + 0 * Z, Z)
    H, W = Z.shape
    i = np.arange((H - 1) * W).reshape(H - 1, W)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + W + 1, i + W], 1)
    mesh('land', np.stack([X, Y, Z], -1).reshape(-1, 3), f, node_mat('land', vcol=True, rough=.95, spec=.1), 'land', col=col.reshape(-1, 3), smooth_=True)
    m = node_mat('water', '#12303f', rough=.03, spec=1.)
    m.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 2.1
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.8, 3.2, 1)
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.1; ns.inputs['Detail'].default_value = 3
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .08
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], ns.inputs['Vector'])
    nt.links.new(ns.outputs['Fac'] if 'Fac' in ns.outputs else ns.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    mesh('water', [[-3000, 5, -.95], [120, 5, -.95], [120, 172, -.95], [-3000, 172, -.95]], [[0, 1, 2, 3]], m, 'water')
    mesh('sea', [[-6000, 172, -.95], [-120, 172, -.95], [-150, 4000, -.95], [-6000, 4000, -.95]], [[0, 1, 2, 3]], m, 'water')


# ---------------------------------------------------------------- Ribe, from its own ground plans
TOWN_AT, TOWN_AZ, TOWN_S = (92., 470.), 66., 1.0


def town_xy(lat, lon):
    e = (lon - 8.76125) * math.cos(math.radians(55.328)) * 111320; n = (lat - 55.32785) * 110950
    a = math.radians(TOWN_AZ)
    return TOWN_AT[0] + TOWN_S * (e * math.cos(a) - n * math.sin(a)), TOWN_AT[1] + TOWN_S * (e * math.sin(a) + n * math.cos(a))


def build_town():
    from shapely.geometry import Polygon
    d = json.load(open(os.path.join(HERE, 'ribe.json')))['elements']
    W, R = Batch(), Batch()
    walls = ['#a65a42', '#b5674a', '#ece3d2', '#e9d9b4', '#9c4f3c', '#f0ebe0', '#c98f5c', '#b0563f']
    roofs = ['#c4492c', '#b8432a', '#cf5b36', '#a83c28', '#d06a42', '#bd5030', '#7c4a40', '#5f5a5c']
    keep = []
    for e in d:
        g = [town_xy(p['lat'], p['lon']) for p in e.get('geometry', [])]
        if len(g) < 4 or e['id'] == 243818466: continue
        p = Polygon(g)
        if not p.is_valid: p = p.buffer(0)
        if p.is_empty or p.area < 45: continue
        c = p.centroid
        if math.hypot(c.x - TOWN_AT[0], c.y - TOWN_AT[1]) > 290 or c.y < 345: continue
        keep.append((c, p, e['tags']))
    def house(k, t):
        a, b = k[1] - k[0], k[2] - k[1]
        L, B = np.hypot(*a), np.hypot(*b)
        if B > 9.5:
            m = (k[0] + k[1] + k[2] + k[3]) / 4; q = 9.5 / B; k = np.array([k[0] + (1 - q) / 2 * (k[3] - k[0]), k[1] + (1 - q) / 2 * (k[2] - k[1]), k[2] - (1 - q) / 2 * (k[2] - k[1]), k[3] - (1 - q) / 2 * (k[3] - k[0])]); b = k[2] - k[1]; B = 9.5
        lv = float(t.get('building:levels', 0) or 0) or rng.choice([1, 1, 2, 2])
        h = .9 + 2.3 * min(lv, 2) + rng.uniform(0, .8); rh = B / 2 * rng.uniform(.95, 1.25)
        base = 2.6
        v = [[*k[i], base] for i in range(4)] + [[*k[i], base + h] for i in range(4)]
        m0, m1 = (k[1] + k[2]) / 2, (k[3] + k[0]) / 2
        v += [[*m0, base + h + rh], [*m1, base + h + rh]]
        wc = walls[rng.integers(len(walls))]
        W.add((v, [[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 8, 5], [3, 0, 4, 9, 7]]), wc)
        ea = (b / B) * .35; ex = (a / L) * .25; dz = .35 * rh / (B / 2)
        r0 = [[*(k[0] - ea - ex), base + h - dz], [*(k[1] - ea + ex), base + h - dz], [*(m0 + ex), base + h + rh + .15], [*(m1 - ex), base + h + rh + .15]]
        r1 = [[*(k[2] + ea + ex), base + h - dz], [*(k[3] + ea - ex), base + h - dz], [*(m1 - ex), base + h + rh + .15], [*(m0 + ex), base + h + rh + .15]]
        rc = roofs[rng.choice(len(roofs), p=[.2, .18, .17, .13, .12, .1, .05, .05])]
        R.add((r0, [[0, 1, 2, 3]]), rc); R.add((r1, [[0, 1, 2, 3]]), rc)
        for _ in range(rng.integers(1, 3)):
            t_ = rng.uniform(.12, .88); pc = m1 * (1 - t_) + m0 * t_
            W.add(box((.9, .9, 1.9), (*pc, base + h + rh + .5)), '#9d4a36')
    for c, p, t in keep:
        q = p.minimum_rotated_rectangle
        k = np.array(q.exterior.coords)[:4]
        a, b = k[1] - k[0], k[2] - k[1]
        if np.hypot(*a) < np.hypot(*b): k = np.roll(k, -1, 0); a, b = k[1] - k[0], k[2] - k[1]
        L, B = np.hypot(*a), np.hypot(*b)
        if L > 19 and L > 1.4 * B: parts = int(round(L / 12))
        else: parts = 1
        for pi_ in range(parts):
            k_ = np.array([k[0] + a * pi_ / parts, k[0] + a * (pi_ + 1) / parts, k[3] + a * (pi_ + 1) / parts, k[3] + a * pi_ / parts])
            house(k_, t)
        continue
    W.done('walls', 'town'); R.done('roofs', 'roof')
    build_cathedral()


def build_cathedral():
    """Ribe Domkirke from the west: the square Commoners' Tower on the left, the Mary Tower with its spire, nave, transept and lantern"""
    C = Batch()
    a = -math.radians(TOWN_AZ - 90) + 0
    ox, oy = town_xy(55.32785, 8.76125)
    ex, ny = np.array([math.sin(math.radians(TOWN_AZ - 0)), math.cos(math.radians(TOWN_AZ))]), None
    # local axes: u to the east (away from us), v to the north (to the left)
    A = math.radians(TOWN_AZ)
    U = np.array([math.cos(A), math.sin(A)]); V = np.array([-math.sin(A), math.cos(A)])
    G = 1.22          # drawn a fifth larger than it is, as one sees what one is fond of
    P = lambda u, v, z: [ox + G * (u * U[0] + v * V[0]), oy + G * (u * U[1] + v * V[1]), 2.6 + G * z]
    def block(u0, u1, v0, v1, z0, z1, col): C.add(([P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0), P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)], [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), col)
    def gable(u0, u1, v0, v1, z0, h, col, along='u', wall='#b9a48c'):
        if along == 'u':
            r = [P(u0, (v0 + v1) / 2, z0 + h), P(u1, (v0 + v1) / 2, z0 + h)]
            e = [P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0)]
            C.add(([e[0], e[1], r[1], r[0]], [[0, 1, 2, 3]]), col); C.add(([e[2], e[3], r[0], r[1]], [[0, 1, 2, 3]]), col)
            C.add(([e[3], e[0], r[0]], [[0, 1, 2]]), wall); C.add(([e[1], e[2], r[1]], [[0, 1, 2]]), wall)
        else:
            r = [P((u0 + u1) / 2, v0, z0 + h), P((u0 + u1) / 2, v1, z0 + h)]
            e = [P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0)]
            C.add(([e[3], e[0], r[0], r[1]], [[0, 1, 2, 3]]), col); C.add(([e[1], e[2], r[1], r[0]], [[0, 1, 2, 3]]), col)
            C.add(([e[0], e[1], r[0]], [[0, 1, 2]]), wall); C.add(([e[2], e[3], r[1]], [[0, 1, 2]]), wall)
    def pyr(u, v, s, z0, h, col): C.add(([P(u - s, v - s, z0), P(u + s, v - s, z0), P(u + s, v + s, z0), P(u - s, v + s, z0), P(u, v, z0 + h)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), col)
    brick, stone, lead = '#a9523c', '#c0a98d', '#7fb59f'
    # outer aisles, nave, clerestory
    block(-4, 40, -17, 17, 0, 9, brick); gable(-4, 40, -17, -5, 9, 5, lead); gable(-4, 40, 5, 17, 9, 5, lead)
    block(-6, 42, -5.4, 5.4, 0, 17, stone); gable(-6, 42, -5.4, 5.4, 17, 7, lead)
    block(36, 47, -20, 20, 0, 16, stone); gable(36, 47, -20, 20, 16, 7, lead, 'v')
    block(47, 56, -5, 5, 0, 13, stone); gable(47, 56, -5, 5, 13, 5, lead)
    # crossing lantern
    block(40, 43, -1.5, 1.5, 22, 27, '#4c5350'); pyr(41.5, 0, 2.0, 27, 22, '#3f4644')
    # Commoners' tower: heavy, square, flat, a railing on top
    T = (2, 13.5, 6.5, 18)
    block(*T, 0, 50, brick)
    for z in (15, 28, 39, 48.6): block(T[0] - .35, T[1] + .35, T[2] - .35, T[3] + .35, z, z + .7, '#8f4634')
    block(T[0] - .5, T[1] + .5, T[2] - .5, T[3] + .5, 50, 51.2, '#c98d6e')
    for side in range(3):
        for k in range(3):
            for z0, z1 in ((17.5, 26), (30, 37.5), (41, 47.3)):
                o = 1.7 + k * 3.1
                if side == 0: block(T[0] - .12, T[0] + .1, T[2] + o, T[2] + o + 1.7, z0, z1, '#4a2a26')
                if side == 1: block(T[0] + o, T[0] + o + 1.7, T[2] - .12, T[2] + .1, z0, z1, '#5a2f28')
    # Mary tower with its four gables and its spire, almost as high
    slate = '#7d6a62'
    block(-7, 0, -12.5, -5.5, 0, 36, stone)
    for z in (13, 21, 29): block(-7.3, .3, -12.8, -5.2, z, z + .6, '#a38c72')
    for z0, z1 in ((14.5, 19.5), (22.5, 27.5), (30.5, 35)):
        for k in range(2): block(-7.12, -6.9, -11.6 + k * 3.2, -9.6 + k * 3.2, z0, z1, '#5a493e'); block(-6 + k * 2.9, -4.2 + k * 2.9, -12.62, -12.4, z0, z1, '#6e5a4a')
    for (u0, u1, v0, v1, al) in ((-7, -6.2, -12.5, -5.5, 'u'), (-7, 0, -12.5, -11.7, 'v')): gable(u0, u1, v0, v1, 36, 5.2, stone, al, stone)
    pyr(-3.5, -9, 3.7, 36, 15.5, slate)
    # the west front between the towers
    block(-6.4, -5.8, -5.2, 6.2, 0, 17, stone); gable(-6.4, -5.8, -5.2, 6.2, 17, 7, lead, 'u', stone)
    block(-6.7, -6.35, -1.6, 1.6, 0, 6, '#5b4438'); block(-6.6, -6.35, -1.3, 1.3, 9.5, 12, '#4a4a52')
    C.done('church', 'church')


def build_train():
    """a small regional train of two cars on the marsh line, on its bank behind the dike"""
    B = Batch()
    y, z0 = 205., 3.35
    m = box((720, 9, 2.6), (245, y, 1.9)); B.add(m, '#8f8f5a')
    B.add(box((720, 3, .35), (245, y, 3.3)), '#8b7f74')
    x0 = -52
    for c in range(2):
        L = 20.4; cx = x0 + 10.4 + c * 21
        v = []
        prof = [(-1.4, .55), (-1.42, 2.2), (-1.3, 3.4), (-.9, 3.95), (.9, 3.95), (1.3, 3.4), (1.42, 2.2), (1.4, .55)]
        sl = [(-L / 2, .0), (L / 2, .0)]
        nose = -1 if c == 0 else 1
        ends = [(-L / 2 + (1.7 if nose < 0 else 0)), L / 2 - (1.7 if nose > 0 else 0)]
        vs = []
        for e, xx in enumerate((-L / 2, L / 2)):
            for (py, pz) in prof:
                t = (pz - .55) / 3.4
                sh = (1.7 * t ** 1.6) if (e == 0 and nose < 0) else (-1.7 * t ** 1.6 if (e == 1 and nose > 0) else 0)
                vs.append([cx + xx + sh, y + py, z0 + pz])
        n = len(prof)
        fs = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n)), list(range(n, 2 * n))[::-1]]
        B.add((vs, fs), '#e8eaea')
        B.add(box((L - 2.6, .05, .95), (cx, y - 1.45, z0 + 2.55)), '#26323c')
        B.add(box((L - .3, .06, .5), (cx, y - 1.44, z0 + .95)), '#2b62a8')
        for q in (-5.2, 5.2):
            B.add(box((1.5, .07, 2.3), (cx + q, y - 1.47, z0 + 1.9)), '#f0c33c')
            B.add(box((1.1, .08, .9), (cx + q, y - 1.49, z0 + 2.5)), '#26323c')
        for q in (-7.4, 7.4):
            for w in (-.95, .95): B.add(tube([[cx + q + w, y - 1.2, z0 + .42], [cx + q + w, y - 1.0, z0 + .42]], .42), '#2c2a2a')
        xe = cx + nose * L / 2
        B.add(box((.05, 2.0, 1.1), (xe - nose * 1.05, y, z0 + 2.5), rot(-nose * .42, 'y')), '#1f2a34')
    B.done('train', 'train', rough=.35)


def build_sluice():
    B = Batch()
    y = 169.5
    for x in (13.5, 21.5):
        B.add(box((1.6, 9, 5.2), (x, y + 3, 1.2)), '#b9aa96')
        B.add(box((2.6, 3, 2.6), (x, y + 4, 5.0)), '#a8543e')
        v = [[x - 1.6, y + 2.2, 6.2], [x + 1.6, y + 2.2, 6.2], [x + 1.6, y + 5.8, 6.2], [x - 1.6, y + 5.8, 6.2], [x, y + 4, 8]]
        B.add((v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), '#b8432a')
    B.add(box((8, 1, 2.2), (17.5, y + 3, .1)), '#4c3b30')
    B.add(box((8, 3, .4), (17.5, y + 4, 3.5)), '#c9bfae')
    B.done('sluice', 'sluice')


# ---------------------------------------------------------------- what she has set out
def h_far(p): return max(1., p['h'] * .95)


def build_pegs(which):
    import pegs
    P = pegs.pegs(which)
    B = Batch()
    S = Batch()
    fallen = -1
    for i, p in enumerate(P):
        x, y = p['x'], p['y']
        z = float(ground(np.array([x]), np.array([y]))[0][0])
        w = .092 * h_far(p)
        k = p['kind']; h = p['h']
        R = rot(p['lean'][0], 'x') @ rot(p['lean'][1], 'y') @ rot(p['turn'])
        wood = {'new': '#f0c886', 'talk': '#f0c886', 'sent': '#eec484', 'missed': '#a39a92', 'unsent': '#dcbc8c', 'no': '#d8b482'}[k]
        if k == 'no':
            fallen += 1; a = (.16, -.12, .34)[fallen % 3]
            R = rot(a) @ rot(math.pi / 2 - .05, 'y')
            v, f = box((w, w, h), (0, 0, 0)); v = v @ R.T + [x, y, z + .10]
            B.add((v, f), wood)
            tip = np.array([0, 0, -h / 2 - .16])
            q = np.array([[-w / 2, -w / 2, -h / 2], [w / 2, -w / 2, -h / 2], [w / 2, w / 2, -h / 2], [-w / 2, w / 2, -h / 2], tip]) @ R.T + [x, y, z + .10]
            B.add((q, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), '#8c7355')
            continue
        if k == 'missed': R = rot(.42, 'y') @ rot(.4)
        if k == 'unsent': h = .5
        v, f = box((w, w, h + .3), (0, 0, 0), None, True); v[:, 2] -= .3
        B.add((v @ R.T + [x, y, z], f), wood)
        head = {'new': '#ffffff', 'sent': '#1f66b8', 'talk': '#f7ac14', 'unsent': '#6a5a4a', 'missed': '#84786e'}[k]
        hh = {'new': .15, 'unsent': .05, 'missed': .06}.get(k, .32) * h_far(p)
        if p['worth']: head, hh = '#e0402a', .32 * h_far(p)
        v, f = box((w * 1.12, w * 1.12, hh), (0, 0, 0), None, True); v[:, 2] += h - hh + .003
        B.add((v @ R.T + [x, y, z], f), head)
        if k == 'talk' or p['worth']:
            # a ribbon that lies in the east wind
            t = np.linspace(0, 1, 9); L = .46 * h_far(p)
            c = '#f0a81e' if k == 'talk' and not p['worth'] else '#d8402a'
            zz = z + h - .10 * h_far(p) - .10 * t + .035 * np.sin(t * 9 + i); xx = x - .02 - L * t; yy = y - .04 - .10 * np.sin(t * 5 + i)
            v = np.r_[np.c_[xx, yy, zz], np.c_[xx, yy + .01, zz - .11 * h_far(p)]]
            S.add((v, [[j, j + 1, j + 10, j + 9] for j in range(8)]), c)
    B.done('pegs', 'peg', rough=.85); S.done('ribbons', 'peg', rough=.7)
    return P


def build_rod(P):
    p = [q for q in P if q['today']][0]
    x, y = p['x'] - .36, p['y'] + .05
    z = float(ground(np.array([x]), np.array([y]))[0][0])
    B = Batch()
    for i in range(4):
        B.add(tube([[x, y, z - .1 + i * .55], [x, y, z - .1 + (i + 1) * .55]], .036, 12), '#e0301c' if i % 2 == 0 else '#f6f2ea')
    B.done('rod', 'rod', rough=.4)


GAUGE_AT = (1.86, 18.6)


def build_gauge():
    """a staff gauge on its post: white enamel, black E marks, one metre in five decimetre blocks"""
    B = Batch()
    x, y = GAUGE_AT
    B.add(box((.16, .16, 3.4), (x, y + .11, -1.9), None, True), '#6d5644')
    B.add(box((.24, .03, 2.0), (x, y, -.98), None, True), '#f7f5ee')
    for d in range(20):
        z = -.95 + d * .1
        side = 1 if d % 2 == 0 else -1
        for c in range(3):
            B.add(box((.10, .012, .022), (x + side * .06, y - .02, z + .012 + c * .034)), '#1b1f26')
        B.add(box((.018, .012, .09), (x + side * .012, y - .02, z + .046)), '#1b1f26')
    B.add(box((.30, .10, .04), (x, y + .05, 1.04)), '#4d4038')
    B.done('gauge', 'gauge', rough=.35)


# ---------------------------------------------------------------- the table and what lies on it
YAW = math.radians(-3.5)
NEAR = .775


def T(u, v, h=0.):
    """a place on the table: metres to the right of the middle and away from the near edge"""
    c, s = math.cos(YAW), math.sin(YAW)
    return np.array([u * c - v * s, NEAR + u * s + v * c, TABLE_Z + h])


def sheet(name, size, at, turn, img, idx, lift=.0015, curl=0., curl_axis=0, bend=0., rough=.8, n=24, seed=0, thick=False):
    """a sheet of paper that is never quite flat"""
    w, h = size
    s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    x = (s - .5) * w; y = (t - .5) * h
    z = lift + .0012 * (vnoise(s * 3, t * 3, seed + 3) + 1)
    if curl:
        e = s if curl_axis == 0 else t
        z = z + curl * (np.maximum(0, e - .62) / .38) ** 2.2
    if bend: z = z + bend * ((s - .5) ** 2) * 4
    p = np.stack([x, y, 0 * x], -1).reshape(-1, 3) @ rot(turn).T
    q = np.array([T(at[0], at[1])] * 1)[0]
    c = rot(YAW)
    v = p @ c.T + q; v[:, 2] += z.ravel()
    i = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + n + 1, i + n], 1)
    m = node_mat(name, image=img, rough=rough) if img and os.path.exists(img) else node_mat(name, '#f1ece0', rough=rough)
    return mesh(name, v, f, m, idx, uv=np.stack([s, t], -1).reshape(-1, 2), smooth_=True)


ART = os.path.join(HERE, '..', 'work', 'art')
LAY = dict(
    phone=dict(folder=((-.030, .235), .10), laptop=((.262, .46), -.16), photo=((.235, .13), -.12), letters=((-.31, .47), .22), bridge=((-.258, .225), .13), card=((-.060, .585), .05), thermos=(-.052, .665), table=(-1.2, 1.2)),
    desk=dict(folder=((.02, .40), .09), laptop=((.74, .515), -.24), photo=((.99, .345), -.20), letters=((-.82, .53), .24), bridge=((-.66, .345), .13), card=((-.33, .585), .10), thermos=(-.32, .645), notes=((.345, .36), -.07), tram=((-.33, .37), -.06), table=(-1.08, 1.7)))


def build_table(which):
    L = LAY[which]
    depth = .74 if which == 'phone' else .675
    w = L['table'][1] - L['table'][0]; um = sum(L['table']) / 2
    v, f = box((w, depth, .028)); v = v @ rot(YAW).T + T(um, depth / 2, -.0145)
    B = Batch(); B.add((v, f), '#b98f62'); B.done('table', 'table')
    q = np.array([T(um - w / 2, 0), T(um + w / 2, 0), T(um + w / 2, depth), T(um - w / 2, depth)])
    mesh('top', q, [[0, 1, 2, 3]], node_mat('top', image=os.path.join(ART, 'wood.png'), rough=.75), 'table', uv=[[.5 + (um - w / 2) / 3., 0], [.5 + (um + w / 2) / 3., 0], [.5 + (um + w / 2) / 3., 1], [.5 + (um - w / 2) / 3., 1]])
    # the application for Luebeck: a thick folder
    (u, v), a = L['folder']
    A = lambda n: os.path.join(ART, n)
    r = np.random.default_rng(3)
    B = Batch()
    R = rot(a)
    def at(du, dv): q = R @ np.array([du, dv, 0]); return u + q[0], v + q[1]
    B.add((box((.235, .322, .002))[0] @ (rot(YAW) @ R).T + T(*at(0, 0), .001), box((1, 1, 1))[1]), '#2d6b62')
    h = .003
    for i in range(16):
        t = .0016
        uu, vv = at(r.normal(0, .002) + (.004 if i % 5 == 0 else 0), r.normal(-.001, .002))
        ang = r.normal(0, .010)
        q, f = box((.212, .299, t)); q = q @ (rot(YAW) @ R @ rot(ang)).T + T(uu, vv, h + t / 2)
        B.add((q, f), ['#f7f3e8', '#efe6cf', '#f4f1ea', '#dfe7ea', '#f6eed8'][i % 5]); h += t + .0002
    for i, c in enumerate(('#e2a02c', '#cf4a30', '#3a78b0', '#e2a02c')):   # the index tabs on the right side
        q, f = box((.020, .030, .0012)); q = q @ (rot(YAW) @ R).T + T(*at(.114, .11 - i * .052), .006 + i * .006)
        B.add((q, f), c)
    B.done('stack', 'folder', rough=.85)
    sheet('cover', (.232, .318), at(0, 0), a, A('folder.png'), 'folder', lift=h + .001, curl=.003, seed=2)
    # one of the forms looks out from under the cover
    (du, dv) = (.020, .046); q_ = at(du, dv)
    sheet('form', (.210, .297), q_, a - .12, A('form.png'), 'folder', lift=h - .0005, seed=31)
    # laptop
    (u, v), a = L['laptop']
    R = rot(YAW + a)
    B = Batch()
    q, f = box((.305, .212, .014)); B.add((q @ R.T + T(u, v, .008), f), '#a9afb4')
    q, f = box((.262, .098, .001)); B.add((q @ R.T + T(u, v, .0155) + R @ np.array([0, .035, 0]), f), '#363a40')
    q, f = box((.095, .058, .001)); B.add((q @ R.T + T(u, v, .0155) + R @ np.array([0, -.062, 0]), f), '#989ea4')
    tilt = math.radians(14)
    S = R @ rot(-tilt, 'x')
    hinge = T(u, v, .014) + R @ np.array([0, .106, 0])
    q, f = box((.305, .007, .205), (0, .004, 0), None, True); B.add((q @ S.T + hinge, f), '#8f959b')
    q, f = box((.299, .002, .199), (0, -.0006, .003), None, True); B.add((q @ S.T + hinge, f), '#16191d')
    B.done('laptop', 'laptop', rough=.4, metal=0.)
    K = Batch()
    for r_ in range(5):
        for c in range(13):
            q, f = box((.0165, .0145, .0022)); K.add((q @ R.T + T(u, v, .0172) + R @ np.array([(c - 6) * .0196, .035 + (r_ - 2) * .0185, 0]), f), '#23262b')
    K.done('keys', 'keys', rough=.6)
    e = np.array([[-.143, -.0022, .012], [.143, -.0022, .012], [.143, -.0022, .192], [-.143, -.0022, .192]]) @ S.T + hinge
    img = A('screen.png')
    m = node_mat('screen', image=img, emit=1.15, rough=.5) if os.path.exists(img) else node_mat('screen', '#7fa0b8', emit=1.)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
    mesh('screen', e, [[0, 1, 2, 3]], m, 'screen', uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    # the photograph of the harbour bath, the letters, the footbridge
    (p, a) = L['photo']; sheet('photo', (.165, .118), p, a, A('bath.png'), 'photo', lift=.003, bend=.006, seed=5, rough=.5)
    (p, a) = L['bridge']; sheet('bridge', (.215, .145), p, a, A('bridge.png'), 'bridge', lift=.002, curl=.022, seed=9)
    (p, a) = L['letters']
    for i, (du, dv, da) in enumerate(((-.012, .022, -.20), (.034, -.030, .14), (-.006, -.082, -.05))):
        sheet(f'letter{i}', (.205, .105), (p[0] + du, p[1] + dv), a + da, A(f'letter{i}.png'), 'letters', lift=.003 + i * .005, bend=.004, seed=20 + i)
    if 'notes' in L: (p, a) = L['notes']; sheet('notes', (.29, .205), p, a, A('notes.png'), 'bridge', lift=.010, bend=.006, seed=40)
    if 'tram' in L: (p, a) = L['tram']; sheet('tram', (.25, .177), p, a, A('tram.png'), 'photo', lift=.002, bend=.004, curl=.010, seed=44)
    (p, a) = L['letters']
    # a pebble holds them, because there is a wind
    import bmesh
    c = T(p[0] + .075, p[1] - .012, .032)
    th, ph = np.meshgrid(np.linspace(0, 2 * math.pi, 41), np.linspace(0, math.pi, 21))
    rr = 1 + .10 * vnoise(np.cos(th) * 1.3 + 3, np.sin(th) * 1.3 + np.cos(ph) * 1.5 + 5, 2)
    pv = np.stack([.036 * rr * np.sin(ph) * np.cos(th), .026 * rr * np.sin(ph) * np.sin(th), .017 * rr * np.cos(ph)], -1).reshape(-1, 3) @ rot(.5).T + c
    i = (np.arange(20)[:, None] * 41 + np.arange(40)).ravel()
    mesh('pebble', pv, np.stack([i, i + 41, i + 42, i + 1], 1), node_mat('pebble', '#6f7480', rough=.6), 'stone', smooth_=True)
    # postcard against the flask
    (p, a) = L['card']; tz = L['thermos']
    lean = math.radians(20)
    e = np.array([[-.080, 0, 0], [.080, 0, 0], [.080, 0, .112], [-.080, 0, .112]]) @ (rot(YAW + a) @ rot(-lean, 'x')).T + T(*p, .001)
    img = A('men.png')
    mesh('card', e, [[0, 1, 2, 3]], node_mat('card', image=img, rough=.6) if os.path.exists(img) else node_mat('card', '#4070b0'), 'card', uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    c = T(*tz)
    B = Batch()
    def lathe(prof, c, n=30):
        v = [[c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), c[2] + z] for r, z in prof for k in range(n)]
        f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(prof) - 1) for k in range(n)]
        return v, f
    B.add(lathe([(.001, .001), (.034, .001), (.037, .004), (.037, .082), (.034, .086), (.035, .092), (.033, .092), (.032, .080), (.030, .02), (.001, .02)], c), '#cfd9d2')
    r_ = np.random.default_rng(6)
    for i, (cc, tip) in enumerate((('#d8a41e', 1), ('#b8402c', 1), ('#2f6f66', 1), ('#2a4a78', 1), ('#d8a41e', 1), ('#7a4a2a', 2), ('#1d1d22', 2), ('#c96a2c', 1))):
        a_ = i * .83 + .3; e = np.array([math.cos(a_), math.sin(a_), 0]); h_ = r_.uniform(.135, .178)
        p0 = c + e * -.016 + [0, 0, .02]; p1 = c + e * r_.uniform(.026, .040) + [0, 0, h_]; d_ = p1 - p0; d_ = d_ / np.linalg.norm(d_)
        B.add(tube([p0, p1], .0037, 6), cc)
        if tip == 1: B.add(tube([p1, p1 + d_ * .014], [.0036, .0012], 6), '#e9cba0'); B.add(tube([p1 + d_ * .013, p1 + d_ * .019], [.0014, .0004], 6), cc)
        else: B.add(tube([p1, p1 + d_ * .010], .0042, 6), '#c9ccca'); B.add(tube([p1 + d_ * .010, p1 + d_ * .020, p1 + d_ * .034], [.0042, .0058, .0006], 6), '#4a3426')
    B.done('mug', 'thermos', rough=.3)
    # pencils
    B = Batch()
    ox, oy = L['folder'][0][0] + .030, L['folder'][0][1] - .235
    for (u, v, a, c, l) in ((.105 + ox, .335 + oy, 2.45, '#d8a41e', .165), (.128 + ox, .315 + oy, 2.25, '#b8402c', .13)):
        d = rot(YAW + a) @ np.array([1, 0, 0]); q = T(u, v, .0045)
        B.add(tube([q - d * l / 2, q + d * (l / 2 - .02)], .0036, 6), c); B.add(tube([q + d * (l / 2 - .02), q + d * (l / 2 - .004)], [.0036, .0012], 6), '#e6c79a'); B.add(tube([q + d * (l / 2 - .005), q + d * l / 2], [.0013, .0004], 6), '#33302e')
    B.done('pencils', 'pencil', rough=.4)


# ---------------------------------------------------------------- light and eye
def light():
    sc = bpy.context.scene
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 7.4; s.color = (1, .80, .56); s.angle = .012
    o = bpy.data.objects.new('sun', s); sc.collection.objects.link(o)
    alt, az = math.radians(13.5), math.radians(102)
    d = np.array([math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt), math.sin(alt)])
    from mathutils import Vector
    o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    g = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, -math.pi / 2, 0)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (*srgb('#f4e2c0'), 1); e[1].position = 1; e[1].color = (*srgb('#3b78bd'), 1)
    for p, c in ((.10, '#dfe3dc'), (.22, '#a9cbe0'), (.45, '#6aa3d6')):
        q = e.new(p); q.color = (*srgb(c), 1)
    bg.inputs[1].default_value = 1.12


def eye(which, scale):
    v = VIEW[which]; sc = bpy.context.scene
    c = bpy.data.cameras.new('eye'); o = bpy.data.objects.new('eye', c); sc.collection.objects.link(o); sc.camera = o
    o.location = (0, 0, EYE); o.rotation_euler = (math.pi / 2, 0, 0)
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * v['f'] / v['w']
    c.shift_x = (v['w'] / 2 - v['hx']) / v['w']; c.shift_y = -(v['h'] / 2 - v['hy']) / v['w']
    c.clip_start = .05; c.clip_end = 5000
    sc.render.resolution_x = int(round(v['w'] * scale)); sc.render.resolution_y = int(round(v['h'] * scale)); sc.render.resolution_percentage = 100


def render(out, samples=24):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    vl = sc.view_layers[0]
    vl.use_pass_normal = True; vl.use_pass_object_index = True; vl.use_pass_position = True; vl.use_pass_diffuse_color = True
    sc.render.film_transparent = True
    im = sc.render.image_settings
    if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def build(which, skip=()):
    global NEAR, TOWN_AT
    if which == 'desk': NEAR = .96; TOWN_AT = (262., 470.)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build_land(VIEW[which], 1.0)
    build_town(); build_train(); build_sluice()
    P = build_pegs(which); build_rod(P); build_gauge(); build_table(which)
    try:
        import nora
        nora.build(sys.modules[__name__], which)
    except ImportError as e: print('no nora yet', e)
    light()


if __name__ == '__main__':
    which, scale, out = sys.argv[1], float(sys.argv[2]), os.path.abspath(sys.argv[3])
    build(which); eye(which, scale); render(out, int(sys.argv[4]) if len(sys.argv) > 4 else 16)
