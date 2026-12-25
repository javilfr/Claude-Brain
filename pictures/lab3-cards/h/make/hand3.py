"""Human hands and forearms: the MakeHuman base mesh (CC0), its fingers posed by our own skinning.

  v, f, info = arm(side='R', pose={...}, to=(x, y, z), aim=(dx, dy, dz), palm=(…), bend=…)
A pose gives degrees of curl for each joint: 'f2': (mcp, pip, dip), 'f1': thumb …, 'spread': degrees between the fingers.
"""
import json, os, numpy as np
MH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'mh')
_c = {}
def base():
    if _c: return _c
    V, F, g = [], [], ''
    for l in open(os.path.join(MH, 'base.obj')):
        if l.startswith('v '): V.append([float(t) for t in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f ') and g == 'body': F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:]])
    V = np.array(V) * 10.0                                     # decimetres -> cm
    sk = json.load(open(os.path.join(MH, 'default.mhskel'))); w = json.load(open(os.path.join(MH, 'default_weights.mhw')))['weights']
    J = {k: V[i].mean(0) for k, i in sk['joints'].items()}
    B = {k: (J[b['head']], J[b['tail']], b['parent']) for k, b in sk['bones'].items()}
    _c.update(V=V, F=F, B=B, W=w); return _c
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def about(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
FINGERS = {'f1': ('finger1-1', 'finger1-2', 'finger1-3'), 'f2': ('finger2-1', 'finger2-2', 'finger2-3'), 'f3': ('finger3-1', 'finger3-2', 'finger3-3'),
           'f4': ('finger4-1', 'finger4-2', 'finger4-3'), 'f5': ('finger5-1', 'finger5-2', 'finger5-3')}
CARPAL = {'f2': 'metacarpal1', 'f3': 'metacarpal2', 'f4': 'metacarpal3', 'f5': 'metacarpal4'}
def hand(pose, wrist, fwd, back, side='R', forearm=None, size=1.0, thick=1.0):
    """The forearm and hand as a mesh. pose: curl of the joints in degrees (more = bent), {'f2': (10, 20, 15), ..., 'spread': 6, 'thumb': (out, down)}.
    wrist: where the wrist is; fwd: where the middle finger's root points from it; back: the way the back of the hand looks;
    forearm: where the forearm comes from, as a direction from the wrist (default straight behind)."""
    c = base(); B, V = c['B'], c['V']
    W0 = B['wrist.R'][0]; k = {f: B[n[0] + '.R'][0] for f, n in FINGERS.items()}
    X = k['f3'] * .5 + k['f4'] * .5 - W0; X /= np.linalg.norm(X); Y = k['f2'] - k['f5']; Y -= X * (Y @ X); Y /= np.linalg.norm(Y); Z = np.cross(X, Y)
    tip = B['finger3-3.R'][1]; Z = Z if (tip - k['f3']) @ Z < 0 else -Z                       # Z: out of the back of the hand
    axis = np.cross(X, -Z); axis = axis if True else axis                                     # turning about it brings X towards the palm
    M = {}
    def up(n): return M.get(n, np.eye(4))
    for f, names in FINGERS.items():
        P = up(CARPAL.get(f, 'wrist') + '.R'); d = B[names[1] + '.R'][0] - B[names[0] + '.R'][0]; d /= np.linalg.norm(d)
        ax = np.cross(d, -Z); ax /= np.linalg.norm(ax)
        if f == 'f1':
            ax = np.cross(d, (k['f5'] - k['f1']) / np.linalg.norm(k['f5'] - k['f1'])); ax /= np.linalg.norm(ax)
        for j, n in enumerate(names):
            h = B[n + '.R'][0]; R = rot(ax, pose.get(f, (0, 0, 0))[j])
            if j == 0:
                if f != 'f1': R = rot(Z, pose.get('spread', 0) * {'f2': 1, 'f3': .15, 'f4': -.7, 'f5': -1.6}[f] * pose.get('sign', 1)) @ R
                else: o, dn = pose.get('thumb', (0, 0)); R = rot(Z, o) @ rot(X, dn) @ R
            P = P @ about(h, R); M[n + '.R'] = P
    ks = [b for b in c['W'] if b.endswith('.R') and (b[:-2] in ('lowerarm01', 'lowerarm02', 'wrist', 'upperarm02') or 'metacarpal' in b or 'finger' in b)]
    w = np.zeros((len(V), len(ks)))
    for i, b in enumerate(ks): a = np.array(c['W'][b]); w[a[:, 0].astype(int), i] = a[:, 1]
    part = {i for i, b in enumerate(ks) if 'upperarm' not in b}; keep = w[:, sorted(part)].sum(1) > .35
    w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    old = np.stack([X, Y, Z]); fw = np.array(fwd, float); fw /= np.linalg.norm(fw); bk = np.array(back, float); bk -= fw * (bk @ fw); bk /= np.linalg.norm(bk)
    s = np.sign(np.linalg.det(old)); ys = s * np.cross(bk, fw) * (1 if side == 'R' else -1); new = np.stack([fw, ys, bk])
    A = new.T @ old                                                                           # a reflection for the left hand
    a0 = (B['lowerarm01.R'][0] - W0); a0 = A @ (a0 / np.linalg.norm(a0)); fa = np.array(forearm if forearm is not None else -fw, float); fa /= np.linalg.norm(fa)
    ax = np.cross(a0, fa); an = np.degrees(np.arctan2(np.linalg.norm(ax), a0 @ fa)); F = rot(ax, an) if an > 1e-3 else np.eye(3)
    Hm = np.concatenate([V, np.ones((len(V), 1))], 1); out = np.zeros_like(V)
    for i, b in enumerate(ks):
        q = (Hm @ M.get(b, np.eye(4)).T)[:, :3] - W0; q = q @ A.T
        if 'arm' in b: q = q @ F.T
        out += w[:, i:i + 1] * q
    out = out * size + np.array(wrist, float)
    ix = -np.ones(len(V), int); ix[keep] = np.arange(keep.sum()); faces = [[ix[i] for i in f] for f in c['F'] if all(keep[i] for i in f)]
    if np.linalg.det(A) < 0: faces = [f[::-1] for f in faces]
    J = {n: (A @ ((M.get(n, np.eye(4)) @ np.append(B[n][1], 1))[:3] - W0)) * size + np.array(wrist, float) for n in ks if 'finger' in n}
    return out[keep], faces, dict(elbow=np.array(wrist, float) + fa * 25 * size, tips=J, fa=fa)
POSES = {'rest': dict(f1=(4, 6, 8), f2=(-14, 2, -6), f3=(-16, 4, -4), f4=(-16, 4, -4), f5=(-12, 4, -2), spread=5),
         'ease': dict(f1=(6, 10, 10), f2=(-4, 12, 4), f3=(0, 14, 6), f4=(4, 16, 8), f5=(6, 16, 8), spread=3),
         'point': dict(f1=(16, 14, 22), f2=(-16, 6, 0), f3=(22, 42, 22), f4=(36, 52, 26), f5=(40, 50, 24), spread=3)}
