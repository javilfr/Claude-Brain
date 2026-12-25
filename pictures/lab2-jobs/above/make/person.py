"""Nora: the MakeHuman base mesh (CC0), made a young woman, bent into a pose, the clothes cut from her own surface."""
import json, os, numpy as np
MH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ref', 'mh')
def load():
    V, F, G = [], [], []; g = ''
    for l in open(MH + '/base.obj'):
        if l[:2] == 'v ': V.append([float(a) for a in l.split()[1:4]])
        elif l[:2] == 'g ': g = l.split()[1]
        elif l[:2] == 'f ': F.append([int(a.split('/')[0]) - 1 for a in l.split()[1:]]); G.append(g)
    V = np.array(V)
    for t, k in (('caucasian-female-young', 1.), ('universal-female-young-averagemuscle-averageweight', 1.)):
        for l in open(f'{MH}/{t}.target'):
            if l[0] != '#' and l.strip():
                a = l.split(); V[int(a[0])] += k * np.array([float(x) for x in a[1:4]])
    return V, F, G
def rot(axis, deg):
    a = np.radians(deg); x, y, z = np.array(axis, float) / np.linalg.norm(axis); c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
def pose(V, turns, aims):
    """turns: bone -> [(axis, degrees)] on top of the parent's; aims: bone -> direction it shall point to in the end (x left of her, y up, z forward)."""
    sk = json.load(open(MH + '/default.mhskel')); W = json.load(open(MH + '/default_weights.mhw'))['weights']
    J = {k: V[v].mean(0) for k, v in sk['joints'].items()}; B = sk['bones']; M = {}
    def get(b):
        if b in M: return M[b]
        P = get(B[b]['parent']) if B[b]['parent'] else np.eye(4)
        h, t = J[B[b]['head']], J[B[b]['tail']]; R = np.eye(3)
        for ax, d in turns.get(b, []): R = rot(ax, d) @ R
        if b in aims:
            d0 = P[:3, :3] @ (t - h); d0 /= np.linalg.norm(d0); d1 = np.array(aims[b], float); d1 /= np.linalg.norm(d1)
            ax = np.cross(d0, d1); s = np.linalg.norm(ax); Q = rot(ax, np.degrees(np.arctan2(s, d0 @ d1))) if s > 1e-6 else np.eye(3)
            R = np.linalg.inv(P[:3, :3]) @ Q @ P[:3, :3]
        L = np.eye(4); L[:3, :3] = R; L[:3, 3] = h - R @ h; M[b] = P @ L; return M[b]
    out = np.zeros_like(V); s = np.zeros(len(V)); H = np.c_[V, np.ones(len(V))]
    for b, ws in W.items():
        if not ws: continue
        m = get(b); i = np.array([int(a[0]) for a in ws]); w = np.array([a[1] for a in ws]); out[i] += (H[i] @ m.T)[:, :3] * w[:, None]; s[i] += w
    ok = s > 0; out[ok] /= s[ok, None]; out[~ok] = V[~ok]
    tip = {b: ((get(b) @ np.r_[J[B[b]['head']], 1])[:3], (get(b) @ np.r_[J[B[b]['tail']], 1])[:3]) for b in B}
    return out, tip, W
