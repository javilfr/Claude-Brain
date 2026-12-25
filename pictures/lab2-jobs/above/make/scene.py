"""The world: dike, marsh, creek, coast, town, the planks and what lies on them. Gives passes (colour, light, shade, place, normal, thing) to paint.py.
   python3 make/scene.py phone|desk <scale 0.33..1> [samples]      writes tmp/<view>.exr and tmp/<view>.json"""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import person, land
from views import VIEWS
view, scale = sys.argv[1], float(sys.argv[2]); spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48
v = VIEWS[view]; land.look(v); TMP = HERE + '/../tmp'; os.makedirs(TMP, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
ids = {}; rng = np.random.default_rng(7)

# ---------- materials ----------
def mat(name, col, tex=None, attr=None, mirror=False, emit=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial')
    if mirror:
        g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; g.inputs['Color'].default_value = (.93, .95, .97, 1); l.new(g.outputs[0], o.inputs[0]); return m
    d = n.new('ShaderNodeBsdfDiffuse'); c = list(col) + [1]; d.inputs['Color'].default_value = c
    if tex:
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(tex)); t.interpolation = 'Cubic'; l.new(t.outputs[0], d.inputs['Color'])
    if attr:
        t = n.new('ShaderNodeVertexColor'); t.layer_name = attr; l.new(t.outputs[0], d.inputs['Color'])
    l.new(d.outputs[0], o.inputs[0]); return m
def lin(h):
    a = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return tuple(np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4))
MATS = {}
def M(h):
    if h not in MATS: MATS[h] = mat(h, lin(h))
    return MATS[h]
def add(ob, name, m=None, smooth=False):
    S.collection.objects.link(ob); ob.pass_index = ids.setdefault(name, len(ids) + 1)
    if m: ob.data.materials.append(m)
    if smooth: ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
    return ob
def mesh(name, V, F, m=None, smooth=False, colours=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], [list(map(int, f)) for f in F]); me.validate()
    if colours is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[colours, np.ones(len(colours))].astype('f').ravel())
    if uv is not None:
        u = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', np.asarray(uv, 'f')[li].ravel())
    return add(bpy.data.objects.new(name, me), name, m, smooth)
def box(name, c, size, m, turn=0, tilt=(0, 0)):
    x, y, z = np.array(size) / 2; V = np.array([[a, b, d] for a in (-x, x) for b in (-y, y) for d in (-z, z)])
    R = np.array((Matrix.Rotation(turn, 3, 'Z') @ Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y')))
    return mesh(name, V @ R.T + c, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def tube(name, P, r, m, n=12, cap=True, smooth=True):
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); V = []; F = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, [0, 0, 1] if abs(t[2]) < .9 else [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(t, a)
        for k in range(n): an = 2 * math.pi * k / n; V.append(p + r[i] * (math.cos(an) * a + math.sin(an) * b))
    for i in range(len(P) - 1):
        for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if cap: F += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
    return mesh(name, V, F, m, smooth)
def sheet(name, at, w, h, turn, tex, z=.004, curl=None, thick=0, side='#e9e2d0', seed=0):
    """a sheet of paper on the planks: w along its own x, h along its own y; curl(u,v) -> height"""
    n = 24; u, q = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); u, q = u.ravel(), q.ravel(); r = np.random.default_rng(seed)
    H = z + thick + (curl(u, q) if curl else 0 * u); X = (u - .5) * w; Y = (q - .5) * h; c, s = math.cos(turn), math.sin(turn)
    V = np.c_[at[0] + c * X - s * Y, at[1] + s * X + c * Y, (at[2] if len(at) > 2 else 0) + H]
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    if thick: box(name + '_side', (at[0], at[1], (at[2] if len(at) > 2 else 0) + z + thick / 2 - .001), (w * .985, h * .985, thick - .002), M(side), turn)
    m = mat('t_' + name, (1, 1, 1), tex=f'{HERE}/../tmp/tex/{tex}.png'); return mesh(name, V, F, m, True, uv=np.c_[u, q])

# ---------- the land ----------
cam = np.array(v['cam']); f = v['f']
def ground():
    ny, nx = v['mesh']; hw = v['size'][0] / 2 / f * 1.25
    n0 = ny // 4; d = np.r_[np.linspace(1.2, 14, n0, endpoint=False), 1 / np.linspace(1 / 14, 1 / 1500, ny - n0)]; s = np.linspace(-hw, hw, nx) + v.get('shift', 0)
    D, Q = np.meshgrid(d, s, indexing='ij'); X = cam[0] + Q * D; Y = cam[1] + D
    Z, C = land.ground(X, Y)
    i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('ground'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype('f').ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.update()
    a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C.reshape(-1, 3), np.ones(nx * ny)].astype('f').ravel())
    add(bpy.data.objects.new('ground', me), 'ground', mat('ground', (1, 1, 1), attr='c'), True)
    w = 3000; mesh('water', [(-w, -20, land.WATER), (w, -20, land.WATER), (w, w, land.WATER), (-w, w, land.WATER)], [(0, 1, 2, 3)], mat('water', (0, 0, 0), mirror=True))
ground()

# ---------- pegs, rod, gauge ----------
def gz(x, y): return float(land.ground(np.array([[x]], float), np.array([[y]], float))[0][0, 0])
WOOD, OLD = '#e7bf7e', '#8f7d68'
def peg(i, x, y, state, worth=False, today=False):
    """a squared stake of larch, pointed below, its head painted by its state"""
    r = np.random.default_rng(i + 40); z = gz(x, y); h = 1.15 + r.uniform(-.08, .1); a = r.uniform(0, 1.2); lean = r.normal(0, .035, 2); w = .15 * (1 + (y - 27) / 90); h *= 1 + (y - 27) / 75; n = f'peg{i}'
    if state == 'no': h = .62
    if state in ('missed', 'closed'): lean = np.array([.42, -.3]) if state == 'missed' else np.array([-.5, .1])
    wood = OLD if state in ('no', 'missed') else WOOD
    head = {'new': '#f3dfae', 'sent': '#f7f3e6', 'talk': '#f2b41c', 'no': '#b5a48c', 'missed': '#7b6d5c', 'closed': '#c98f63'}[state]
    ax = np.array([lean[0], lean[1], 1]); ax /= np.linalg.norm(ax); b = np.array([x, y, z - .1]); k = h * .74
    box(n, b + ax * (k + .1) / 2, (w, w, k + .1), M(wood), a, (-lean[1], lean[0])); box(n, b + ax * (k + .1 + (h - k) / 2), (w * 1.02, w * 1.02, h - k), M(head), a, (-lean[1], lean[0]))
    if worth: box(n, b + ax * (k + .02), (w * 1.12, w * 1.12, .13), M('#1f63b5'), a, (-lean[1], lean[0]))
    if state == 'sent': box(n, b + ax * (k - .12), (w * 1.05, w * 1.05, .1), M('#f7f3e6'), a, (-lean[1], lean[0]))
    if state == 'talk':  # a yellow ribbon in the wind
        t = np.linspace(0, 1, 9); q = b + ax * (k + .12); V = []
        for s in t: V += [q + [-.1 - s * .75, .05 * math.sin(6 * s), -.05 - .16 * s + .06 * math.sin(7 * s)], q + [-.1 - s * .75, .05 * math.sin(6 * s) + .02, .1 - .2 * s + .06 * math.sin(7 * s + .4)]]
        mesh(n, V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], M('#f2b41c'))
    return b + ax * h
PEGS = land.PEGS; tops = []
for i, p in enumerate(PEGS): tops.append(peg(i, p['x'], p['y'], p['state'], p['worth']))
def rod(x, y):
    z = gz(x, y)
    for k in range(4): tube('rod', [(x + .02 * k, y, z + k * .55), (x + .02 * (k + 1), y, z + (k + 1) * .55)], .062, M('#d8241c' if k % 2 else '#fbf7ee'), 10)
rod(*land.ROD)
def gauge(x, y):
    zb = land.WATER - .5; box('gauge', (x, y + .09, zb + 1.45), (.17, .17, 2.9), M('#7c6248'))
    box('gauge', (x, y - .02, zb + 1.6), (.46, .05, 2.5), M('#fbf8ee')); z = zb + .4
    for k in range(24):
        if k % 2 == 0: box('gauge', (x + (-.13 if (k // 2) % 2 else .09) , y - .05, z + k * .1 + .05), (.18, .02, .1), M('#17212b'))
        if k % 10 == 0: box('gauge', (x + .02, y - .052, z + k * .1), (.44, .02, .035), M('#c5281c'))
gauge(*land.GAUGE)

# ---------- far things ----------
def house(name, x, y, z, w, d, h, roof, wall, turn, tilt=1.0):
    c, s = math.cos(turn), math.sin(turn); P = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, -d/2, h), (w/2, -d/2, h), (w/2, d/2, h), (-w/2, d/2, h), (-w/2, 0, h + d/2 * tilt), (w/2, 0, h + d/2 * tilt)]
    V = np.array([(x + c * a - s * b, y + s * a + c * b, z + e) for a, b, e in P])
    mesh(name, V, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7)], M(wall)); o = .06; R = V.copy(); R[8:10, 2] += .15; mesh(name + '_roof', R, [(4, 5, 9, 8), (6, 7, 8, 9)], M(roof))
def ribe():
    x0, y0, k = land.RIBE; r = np.random.default_rng(3); z = land.MARSH + 1.5
    roofs = ['#c9532f', '#d8623a', '#b9452b', '#d06a41', '#a83e2a', '#c25a38', '#8a3a2c']; walls = ['#f2e6cc', '#c0674a', '#ece0c8', '#e8c886', '#b55b42', '#f6efe0', '#d9a07a']
    for row in range(5):
        x = -34 + r.uniform(0, 3)
        while x < 40:
            w = r.uniform(3.6, 7.5); far = row * 7.
            if not (row < 5 and -7 < x < 8 and row in (3,)): house('ribe', x0 + (x + w / 2) * k, y0 + far, z + (row * 1.05 + 1.2) * k * 1.3 + 3.2, w * k, r.uniform(4.5, 6) * k, r.uniform(2.2, 3.4) * k, roofs[r.integers(7)], walls[r.integers(7)], r.choice([0, 0, 0, math.pi / 2, .2, -.25]), r.uniform(.95, 1.25))
            x += w * r.uniform(.92, 1.15)
    # the cathedral: the brick Commoners' Tower, flat on top, the west tower with its spire, nave under green copper
    b, c = '#a8543c', '#c9b699'; g = '#6fae9a'; Y = y0 + 22; q = k * 1.12; Z = z + 4
    def B(dx, w, h, m, dy=0, zz=0): box('dom', (x0 + dx * q, Y + dy, Z + (zz + h / 2) * q), (w * q, w * q, h * q), M(m))
    B(-5.5, 8.2, 27, b); B(-5.5, 8.9, 1, '#8c4433', zz=27)
    for e in (-3.9, -1.3, 1.3, 3.9): box('dom', (x0 + (-5.5 + e) * q, Y - 4.2 * q, Z + 28.6 * q), (1.3 * q, 1 * q, 1.5 * q), M('#97493a'))
    for zz in (9, 16, 21.5):
        for e in (-1.9, 1.9): box('dom', (x0 + (-5.5 + e) * q, Y - 4.15 * q, Z + zz * q), (1.1 * q, .2, 3.4 * q), M('#4d2a28'))
    house('dom', x0 + 5 * q, Y - 1, Z, 17 * q, 9 * q, 10 * q, g, c, 0, 1.1); B(16.5, 5.4, 19, c)
    for zz in (11, 15): 
        for e in (-1.2, 1.2): box('dom', (x0 + (16.5 + e) * q, Y - 2.75 * q, Z + zz * q), (.9 * q, .2, 2.4 * q), M('#5b4a42'))
    n = 4; V = [(x0 + (16.5 + a * 3) * q, Y + b2 * 3 * q, Z + 19 * q) for a, b2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x0 + 16.5 * q, Y, Z + 30 * q)]; mesh('dom', V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M('#7a4a3c'))
    tube('dom', [(x0 + 16.5 * q, Y, Z + 29 * q), (x0 + 16.5 * q, Y, Z + 33 * q)], .12, M('#5b4a42'), 5)
if not v.get('no_town'): ribe()
def train():
    x, y, k = land.TRAIN; z = land.TRAINZ; wide = 3.4 * k
    for c in range(2):
        L = 20 * k; X = x + c * (L + .5 * k); box('train', (X, y, z + 2.0 * k), (L, wide, 2.7 * k), M('#f3f1ea')); box('train', (X, y - .02, z + 2.45 * k), (L * .93, wide + .05, 1.0 * k), M('#22313f'))
        box('train', (X, y - .03, z + 1.0 * k), (L, wide + .08, .75 * k), M('#1fa3a0')); box('train', (X, y, z + 3.5 * k), (L * .8, wide * .7, .35 * k), M('#b9bdbd'))
        for e in (-.25, .25): box('train', (X + e * L, y - .05, z + 1.95 * k), (1.5 * k, wide + .12, 2.1 * k), M('#d23a2a' if 0 else '#f3f1ea'))
        for e in (-.36, .36): box('train', (X + e * L, y, z + .35 * k), (3 * k, wide * .8, .7 * k), M('#2f2d2d'))
    e = x - 10 * k; V = [(e, y - wide/2, z + .65*k), (e, y + wide/2, z + .65*k), (e, y + wide/2, z + 3.35*k), (e, y - wide/2, z + 3.35*k), (e - 2.1*k, y - wide*.4, z + .7*k), (e - 2.1*k, y + wide*.4, z + .7*k), (e - 1.3*k, y + wide*.4, z + 2.*k), (e - 1.3*k, y - wide*.4, z + 2.*k)]
    mesh('train', V, [(0, 4, 7, 3), (4, 5, 6, 7), (1, 2, 6, 5)], M('#1fa3a0')); mesh('train', np.array(V)[[7, 6, 2, 3]] + [-.02, 0, 0], [(0, 1, 2, 3)], M('#22313f'))
    box('rail', (x + 5 * k, y, z - .5), (3000, 5, 1), M('#8b8069'))
train()
def men():
    """four white seated men, upright, hands on the knees, all looking out to sea: one body, set very straight"""
    x, y, k = land.MEN; Vb, F, G = person.load(); up = (0, 1, 0)
    aims = {b + e: d for e, q in ((".L", 1), (".R", -1)) for b, d in {'upperleg01': (.1 * q, .02, 1), 'upperleg02': (.1 * q, .02, 1), 'lowerleg01': (0, -1, .02), 'lowerleg02': (0, -1, 0), 'upperarm01': (.32 * q, -1, .12), 'upperarm02': (.22 * q, -1, .2), 'lowerarm01': (-.02 * q, -.2, 1), 'lowerarm02': (-.08 * q, -.16, 1), 'wrist': (0, -.1, 1)}.items()}
    P, _, _ = person.pose(Vb, {}, aims); fs = [f for f, g in zip(F, G) if g == 'body']; n = 13380; P = P[:n]; P = P - [0, P[:, 1].min(), 0]; P[:, 0] *= 1.2; h = P[:, 1].max(); a = math.radians(122)
    for i in range(4):
        X = x + i * 7.4 * k; Y = y + i * 1.5; z = gz(X, Y) - .2; q = P * (9 * k / h); c, s = math.cos(a), math.sin(a)
        ob = mesh('men', np.c_[X - q[:, 0] * c - q[:, 2] * s, Y - q[:, 0] * s + q[:, 2] * c, z + q[:, 1]], fs, M('#fffdf6'), True); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        for t, kw in (('SOLIDIFY', dict(thickness=.14 * k, offset=1.)), ('REMESH', dict(mode='VOXEL', voxel_size=.08 * k)), ('SMOOTH', dict(factor=.5, iterations=3))):
            m = ob.modifiers.new('m', t); [setattr(m, u, w) for u, w in kw.items()]; bpy.ops.object.modifier_apply(modifier=m.name)
        ob.select_set(False); box('men', (X, Y + .8 * k * 0, z + 1.4 * k), (2.2 * k, 2.2 * k, 2.9 * k), M('#f2efe4'), a)
men()

# ---------- the planks ----------
def deck():
    r = np.random.default_rng(11); x0, x1, y0, y1 = v['deck']; y = y0; i = 0; tones = ['#b9a98f', '#c3b397', '#ad9c84', '#c9b99c', '#a79a87', '#bba98a', '#b2a493']
    while y < y1 - .05:
        w = r.uniform(.155, .2); seams = sorted(r.uniform(x0 + .8, x1 - .5, 1)) if r.random() < .45 else []; xs = [x0 + r.uniform(-.05, .06)] + list(seams) + [x1 + r.uniform(-.05, .05)]
        for a, b in zip(xs[:-1], xs[1:]):
            box('deck', ((a + b) / 2, y + w / 2, -.02 + r.uniform(-.004, .003)), (b - a - .008, w - .014, .04), M(tones[r.integers(7)]), r.normal(0, .0012), (r.normal(0, .004), 0)); i += 1
        y += w
    for X in np.arange(x0 + .25, x1, 1.6): box('under', (X, (y0 + y1) / 2, -.13), (.14, y1 - y0 - .1, .16), M('#6e5f50'))
    for X in np.arange(x0 + .25, x1, 1.6): tube('under', [(X, y1 - .1, -1.4), (X, y1 - .1, -.05)], .09, M('#6e5f50'))
deck()

# ---------- Nora ----------
def nora(at, head):
    Vb, F, G = person.load()
    fing = {}
    for s in 'LR':
        for a in (2, 3, 4, 5): fing[f'finger{a}-1.{s}'] = [((0, 0, 1), (-38 if s == 'L' else 38))]; fing[f'finger{a}-2.{s}'] = [((0, 0, 1), (-45 if s == 'L' else 45))]
    turns = {'spine04': [((1, 0, 0), 10)], 'spine03': [((1, 0, 0), 12)], 'spine02': [((1, 0, 0), 12)], 'spine01': [((1, 0, 0), 8)], 'neck01': [((1, 0, 0), 8)], 'neck02': [((1, 0, 0), 8)], 'head': [((1, 0, 0), 14), ((0, 1, 0), -10)]}
    aims = {'upperleg01.L': (.62, .06, .78), 'upperleg02.L': (.62, .02, .78), 'lowerleg01.L': (-.88, -.18, .28), 'lowerleg02.L': (-.9, -.18, .2), 'foot.L': (-.7, -.3, .6),
            'upperleg01.R': (-.62, .06, .78), 'upperleg02.R': (-.62, .02, .78), 'lowerleg01.R': (.9, -.18, -.05), 'lowerleg02.R': (.9, -.18, -.1), 'foot.R': (.7, -.3, .5),
            'upperarm01.R': (-.35, -.75, .62), 'upperarm02.R': (-.32, -.7, .7), 'lowerarm01.R': (.12, -.36, .95), 'lowerarm02.R': (.14, -.34, .95), 'wrist.R': (.2, -.35, .9),
            'upperarm01.L': (.42, -.8, .45), 'upperarm02.L': (.4, -.78, .5), 'lowerarm01.L': (-.1, -.52, .85), 'lowerarm02.L': (-.14, -.5, .85), 'wrist.L': (-.15, -.3, .95)}
    P, tip, W = person.pose(Vb, {**turns}, aims); seat = min(P[[i for i in range(13380)], 1].min(), 9); P[:, 1] -= seat - .25
    tip = {k: (a - [0, seat - .25, 0], b - [0, seat - .25, 0]) for k, (a, b) in tip.items()}
    c, s = math.cos(head), math.sin(head)
    def world(Q): Q = np.atleast_2d(Q) * .098; X, Y, Z = -Q[:, 0], Q[:, 2], Q[:, 1]; return np.c_[at[0] + c * X - s * Y, at[1] + s * X + c * Y, Z]
    dom = np.full(len(P), '', object); best = np.zeros(len(P))
    for b, ws in W.items():
        for i, w in ws:
            if w > best[int(i)]: best[int(i)] = w; dom[int(i)] = b
    def part(test, g=('body',)): return [f for f, q in zip(F, G) if q in g and all(test(dom[i]) for i in f)]
    def cut(name, faces, m, out=0., vox=None, fold=0, seed=0, smooth=0):
        idx = sorted({i for f in faces for i in f}); r = {i: k for k, i in enumerate(idx)}; ob = mesh(name, world(P[idx]), [[r[i] for i in f] for f in faces], m, True); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        def mod(t, **k):
            q = ob.modifiers.new('m', t)
            for a, b in k.items(): setattr(q, a, b)
            bpy.ops.object.modifier_apply(modifier=q.name)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        if vox:
            mod('SOLIDIFY', thickness=out, offset=1.0, use_even_offset=False); mod('REMESH', mode='VOXEL', voxel_size=vox); mod('SMOOTH', factor=.6, iterations=smooth or 6)
            if fold:
                co = np.empty(len(ob.data.vertices) * 3, 'f'); no = co.copy(); ob.data.vertices.foreach_get('co', co); ob.data.vertices.foreach_get('normal', no); co = co.reshape(-1, 3); no = no.reshape(-1, 3)
                n = land.folds(co, seed); ob.data.vertices.foreach_set('co', (co + no * (n * fold)[:, None]).astype('f').ravel()); ob.data.update(); mod('SMOOTH', factor=.5, iterations=2)
        elif out: mod('DISPLACE', strength=out, mid_level=0)
        ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons)); ob.select_set(False); return ob
    arm = ('upperarm', 'lowerarm', 'shoulder', 'clavicle'); tor = ('spine', 'breast', 'root', 'pelvis')
    cut('skin', part(lambda b: b.startswith(('wrist', 'finger', 'metacarpal', 'neck', 'head', 'jaw', 'oris', 'ris', 'lev', 'orb', 'ocu', 'temp', 'spec', 'eye'))), M('#e2a883'))
    coat = cut('coat', part(lambda b: b.startswith(arm + tor + ('upperleg01',))), M('#1d5f7c'), .062, .011, .018, 1, 34)
    cut('trousers', part(lambda b: b.startswith(('upperleg', 'lowerleg', 'pelvis', 'foot'))), M('#6a5141'), .02, .011, .013, 2, 5)
    cut('boots', part(lambda b: b.startswith(('foot', 'toe', 'lowerleg02'))), M('#7a3f25'), .018, .011)
    hd, ht = tip['head']; ax = (ht - hd) / np.linalg.norm(ht - hd); C = hd + ax * .78 + np.array([0, 0, .12]); fw = np.array([0, 0, 1.]) - ax * ax[2]; fw /= np.linalg.norm(fw); sd = np.cross(ax, fw)
    # a knitted hat: ribs round the head, a turned-up edge
    V = []; F2 = []; n = 88; K = np.linspace(0, 1, 26); 
    for j, t in enumerate(K):
        e = t * math.pi / 2; rr = 1.1 * (1.0 * math.cos(e) ** .75 if t < 1 else .02); hh = 1.5 * math.sin(e) ** 1.0; roll = 1.12 if t < .2 else 1.0
        for q in range(n):
            an = 2 * math.pi * q / n; rib = 1 + (.035 if q % 4 < 2 else -.035) * (1 - t * .6); V.append(C + ax * (hh - .02 + (.0 if t > .2 else 0)) + (fw * math.cos(an) * 1.08 + sd * math.sin(an) * .92) * rr * rib * roll * .98 - fw * .12 * t * 1.6)
    for j in range(25):
        for q in range(n): F2.append((j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q))
    mesh('hat', world(np.array(V)), F2, M('#f3e6c8'), True)
    A = np.linspace(0, 2 * math.pi, 49); cuff = [C + ax * .14 + fw * (math.cos(q) * 1.17 - .02) + sd * math.sin(q) * 1.02 for q in A]; tube('cuff', world(np.array(cuff)), .022, M('#c9502f'), 10)
    r_ = np.random.default_rng(4); pc = world(C + ax * 1.62 - fw * .2)[0]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.045, location=pc); o = bpy.context.object; o.pass_index = ids.setdefault('pompon', len(ids) + 1); o.data.materials.append(M('#c9502f'))
    for q in o.data.vertices: q.co *= r_.uniform(.88, 1.12)
    # hair below the hat and one plait down the back
    back = tip['neck01'][0]; th = [C - ax * .1 - fw * .85, C - ax * .65 - fw * .98, back - fw * .95 + [0, .1, -.2], back + np.array([.12, -.7, -2.1]), back + np.array([.2, -1.7, -2.85]), back + np.array([.12, -2.75, -3.15])]
    t = np.linspace(0, 1, 6); tt = np.linspace(0, 1, 34); th = np.array(th); from scipy.interpolate import CubicSpline; Q = CubicSpline(t, th)(tt)
    for i, q in enumerate(Q):
        z = 1 - .45 * tt[i]; e = (i % 2) * 2 - 1; V = []; 
        if i > 6: q = q + sd * e * .13 * z
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1, location=world(q)[0]); o = bpy.context.object; sz = .034 * z if i > 6 else .05; o.scale = (sz, sz, .036 * z if i > 6 else .05); o.rotation_euler = (0, e * .7 if i > 6 else 0, head); o.pass_index = ids.setdefault('hair', len(ids) + 1); o.data.materials.append(M('#7a3b1e')); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    tube('band', world(Q[[-3, -2]]), .024, M('#c5281c'), 10)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=30, ring_count=18, radius=1, location=world(C - ax * .3 - fw * .2)[0]); o = bpy.context.object; o.scale = (.092, .098, .1); o.rotation_euler = (0, 0, head); o.pass_index = ids['hair']; o.data.materials.append(M('#7a3b1e')); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    # a scarf, wound once
    a = np.linspace(0, 2 * math.pi, 40); N = tip['neck02'][0]; R = np.array([N + (np.array([1, 0, 0]) * math.cos(q) * .95 + np.array([0, -.25, 1]) * math.sin(q) * .95) + [0, .1 * math.sin(2 * q) - .35, -.02] for q in a]); tube('scarf', world(R), .042 + .008 * np.sin(a * 5), M('#e8dcc4'), 14)
    # a folded felt under her, the pencil in her hand
    h = world((tip['finger2-3.R'][1] + tip['finger1-3.R'][1]) / 2)[0]; hv = np.array([-.05, -.03, .13]); tube('pencil', [h - hv * .45, h + hv * .8], .0065, M('#c5281c'), 8)
    return dict(hand=h.tolist(), left=world(tip['finger3-3.L'][1])[0].tolist(), head=world(C)[0].tolist())
NORA = nora(v['nora'][:2], v['nora'][2])
box('felt', (v['nora'][0], v['nora'][1], .012), (.62, .52, .024), M('#8c3b33'), v['nora'][2])

# ---------- what lies on the planks ----------
def things():
    T = v['things']; wave = lambda a, b, h: (lambda u, q: h * np.clip(a * (u - .5) + b * (q - .5), 0, 1) ** 2 * 4)
    for n, t in T.items():
        x, y, w, h, a = t[:5]
        if n == 'folder':
            sheet('folder', (x, y), w, h, a, 'folder', thick=.05, side='#efe8d6', curl=lambda u, q: .010 * np.sin(u * 3.1) + .012 * (1 - q) * u)
            r = np.random.default_rng(2)
            for k in range(7): c, s = math.cos(a), math.sin(a); o = r.uniform(-.012, .012, 2) + (0, -.012); box('folder_side', (x + c * o[0] - s * o[1], y + s * o[0] + c * o[1], .009 + k * .0065), (w * (1.03 if k in (2, 4) else .97), h * (1.03 if k in (1, 4) else .985), .0035), M(['#fbf8ee', '#f1ead6', '#dfe9ea', '#fbf8ee', '#f3dcb0', '#fbf8ee', '#e9e2d0'][k]), a + r.normal(0, .022))
            for k, q in enumerate(('#d8412a', '#2f7fb5', '#e8b02c')): o = (w * (.16 + .11 * k), -h * .53); box('folder_tab', (x + c * o[0] - s * o[1], y + s * o[0] + c * o[1], .02 + .008 * k), (.045, .05, .003), M(q), a)
        elif n == 'sketch':
            box('board', (x, y, .015), (w * 1.1, h * 1.14, .03), M('#d9b27c'), a); sheet('sketch', (x, y), w, h, a, 'sketch', z=.034, curl=wave(1.2, 1.2, .02))
        elif n == 'laptop':
            c, s = math.cos(a), math.sin(a); box('laptop', (x, y, .011), (w, h, .018), M('#5e656c'), a); sheet('keys', (x, y), w * .97, h * .96, a, 'keys', z=.0215)
            th = math.radians(18); u = np.array([[-w/2, 0], [w/2, 0], [w/2, 1], [-w/2, 1]]); H = h * 1.0
            def L(p, d=0): X, q = p; Y = h / 2 + q * H * math.sin(th) + d * math.cos(th); Z = .02 + q * H * math.cos(th) - d * math.sin(th); return (x + c * X - s * Y, y + s * X + c * Y, Z)
            mesh('laptop', [L(p, .008) for p in u] + [L(p, 0) for p in u], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M('#4a5057'))
            mesh('screen', [L((p[0] * .955, .04 + p[1] * .92), -.002) for p in u], [(0, 1, 2, 3)], mat('t_screen', (1, 1, 1), tex=f'{HERE}/../tmp/tex/screen.png'), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        elif n == 'letters':
            r = np.random.default_rng(9); c, s = math.cos(a), math.sin(a)
            for k, (o, da) in enumerate((((-.05, .06), .34), ((.05, .02), -.22), ((-.01, -.05), .06))): sheet(f'letter{k}', (x + c * o[0] - s * o[1], y + s * o[0] + c * o[1], k * .006), w, h, a + da, f'letter{k}', curl=lambda u, q: .02 * np.abs(q - .36) ** 1.0 + .01 * u * q)
        elif n == 'bridge':
            R = .045; sheet('bridge', (x, y), w, h, a, 'bridge', z=.006, curl=lambda u, q: .05 * np.clip((.1 - u) / .1, 0, 1) ** 1.7 + .02 * np.clip((u - .9) / .1, 0, 1) ** 2)
            c, s = math.cos(a), math.sin(a); p = [(x - c * (w/2 + .01) - s * e, y - s * (w/2 + .01) + c * e, R) for e in (-h/2, h/2)]; tube('bridge_roll', p, R, M('#eef2f2'), 18, cap=False); tube('bridge_roll', p, R * .72, M('#cfd9dc'), 18, cap=False)
        elif n == 'photo': th = math.radians(38); sheet('photo', (x, y), w, h * math.cos(th), a, 'photo', curl=lambda u, q: q * h * math.sin(th) + .006 * np.sin(u * 3))   # it leans on the mug
        elif n == 'tram': sheet('tram', (x, y), w, h, a, 'tram', curl=wave(-1.2, 1.2, .02))
        elif n == 'ruler': box('ruler', (x, y, .046), (w, h, .012), M('#f0c878'), a); sheet('ruler', (x, y), w, h, a, 'ruler', z=.053)
        elif n == 'mug':
            t = np.linspace(0, 1, 8); tube('mug', [(x, y, .002), (x, y, .085)], .042, M('#f4f1e6'), 28); tube('mug', [(x, y, .084), (x, y, .09)], .0435, M('#274c77'), 28, cap=False); tube('tea', [(x, y, .080), (x, y, .0865)], .037, M('#8a4a1c'), 28)
            tube('mug', [(x + .04 + .035 * math.sin(math.pi * q), y - .01, .018 + .055 * q) for q in t], .006, M('#f4f1e6'), 8)
        elif n == 'stone':
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y, .03)); o = bpy.context.object; o.scale = (w, h, .028); o.rotation_euler = (0, 0, a); o.pass_index = ids.setdefault('stone', len(ids) + 1); o.data.materials.append(M('#6f7780')); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        elif n == 'case': box('case', (x, y, .022), (w, h, .044), M('#3f6b52'), a)
        elif n.startswith('pen'): c, s = math.cos(a), math.sin(a); tube(n, [(x - c * w/2, y - s * w/2, .006), (x + c * w/2, y + s * w/2, .006)], .0055, M(t[5]), 8); 
things()
for o in S.objects:   # the low sun would lay the dike's own shadow over the whole marsh: the ground and the planks give none
    if o.name.split('.')[0] in ('ground', 'deck', 'under', 'water'): o.visible_shadow = False

# ---------- light, eye, passes ----------
az, el = math.radians(land.SUN[0]), math.radians(land.SUN[1]); sd = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2 / max(.3, 1); sun.angle = math.radians(.9); sun.color = (1, .86, .66); so = bpy.data.objects.new('sun', sun); so.rotation_euler = sd.to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(so)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); geo = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); e = ramp.color_ramp.elements; e[0].position = 0; e[0].color = (*lin('#f8dcae'), 1); e[1].position = .75; e[1].color = (*lin('#2f6fae'), 1)
for p, c in ((.06, '#f3e2c0'), (.16, '#bcd6dc'), (.34, '#6fa9cf')): q = e.new(p); q.color = (*lin(c), 1)
o = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = 1.
C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); S.collection.objects.link(co); S.camera = co; co.location = cam; co.rotation_euler = (math.radians(90 - v['pitch']), 0, -math.radians(v.get('yaw', 0)))
w, h = v['size']; C.sensor_fit = 'HORIZONTAL'; C.sensor_width = 36; C.lens = f / w * 36; C.clip_start = .05; C.clip_end = 9000
S.render.resolution_x = round(w * v['px'] * scale); S.render.resolution_y = round(h * v['px'] * scale); S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = spp; cy.use_denoising = False; cy.max_bounces = 3; cy.pixel_filter_type = 'BOX'; cy.filter_width = 1.; S.render.threads_mode = 'FIXED'; S.render.threads = 2; S.view_settings.view_transform = 'Raw'
L = S.view_layers[0]; L.use_pass_diffuse_direct = L.use_pass_diffuse_indirect = L.use_pass_diffuse_color = L.use_pass_normal = L.use_pass_position = L.use_pass_object_index = True
I = S.render.image_settings
try: I.media_type = 'MULTI_LAYER_IMAGE'
except Exception as ex: print(ex)
I.file_format = 'OPEN_EXR_MULTILAYER'; I.exr_codec = 'ZIP'; I.color_depth = '32'; S.render.filepath = f'{TMP}/{view}.exr'; S.render.use_file_extension = False
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as wc
P2 = lambda p: (lambda q: [q.x * w, (1 - q.y) * h])(wc(S, co, Vector(p)))
json.dump(dict(ids=ids, nora=NORA, tops=[P2(t) for t in tops], pegs=PEGS, view=view), open(f'{TMP}/{view}.json', 'w'))
bpy.ops.render.render(write_still=True)
