"""The table on which the terrace stands: pieces in metres, a pair of eyes, the sun, and the rasteriser that puts each piece in its place.
World: X east (from the west wall), Y north (from the parapet), Z up. Everything is made of single pieces; each knows its colours and its line."""
import ctypes, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for s in ('raster', 'brush'):
    c, so = f'{HERE}/{s}.c', f'{HERE}/{s}.so'
    if os.path.exists(c) and (not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c)):
        assert os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {c} -o {so} -lm') == 0
R = ctypes.CDLL(f'{HERE}/raster.so')
B = ctypes.CDLL(f'{HERE}/brush.so') if os.path.exists(f'{HERE}/brush.so') else None
def ptr(a): return None if a is None else a.ctypes.data_as(ctypes.c_void_p)
F = np.float32
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def col(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
# materials, the same numbers as in brush.c
M = dict(plain=0, leaf=1, wall=2, floor=3, clay=4, soil=5, roof=6, wood=7, iron=8, bract=9, water=10, bark=11, hill=12, image=13, monstera=14,
         geranium=15, house=16, enamel=17, passion=19, aloe=20, petal=21, cloth=22, dark=23, tileband=24, lemon=25, sky=26, strelitzia=27, room=28)
TS = 256
class Cutouts:
    def __init__(s): s.a = []; s.n = {}
    def add(s, name, mask):  # mask TS x TS uint8, 255 inside, soft edge
        s.n[name] = len(s.a); s.a.append(np.ascontiguousarray(mask.astype(np.uint8))); return s.n[name]
    def poly(s, name, pts, holes=(), ss=4):  # points in 0..1 (u across, v along)
        import cv2
        im = np.zeros((TS * ss, TS * ss), np.uint8); f = lambda p: np.round(np.asarray(p) * TS * ss).astype(np.int32)
        cv2.fillPoly(im, [f(pts)], 255)
        for h in holes: cv2.fillPoly(im, [f(h)], 0)
        im[:ss * 2] = 0; im[-ss * 2:] = 0; im[:, :ss * 2] = 0; im[:, -ss * 2:] = 0
        return s.add(name, cv2.GaussianBlur(cv2.resize(im, (TS, TS), interpolation=cv2.INTER_AREA), (3, 3), 0))
class Scene:
    def __init__(s):
        s.P, s.U, s.N, s.I, s.T = [], [], [], [], []; s.np = 1; s.pr = [dict(n=1, a=np.zeros((1, 22), F))]; s.cut = Cutouts(); s.images = []; s.group = 0; s.xf = None
    def pieces(s, n, mat, L, Mi, D, lw=1., lc='#2b2330', par=(0, 0, 0, 0), rng=None, var=0., grp=None):
        """n pieces with a light, a middle and a dark wash, a line weight in points of a 390 screen x3, its ink, and four numbers for the material"""
        a = np.zeros((n, 22), F); a[:, 0] = M[mat]
        def c(x): x = col(x) if isinstance(x, str) else np.asarray(x, float); return np.broadcast_to(x, (n, 3))
        l, m, d = c(L).copy(), c(Mi).copy(), c(D).copy()
        if var and rng is not None:
            k = rng.normal(0, var, (n, 1)); h = rng.normal(0, var * .6, (n, 3))
            for q in (l, m, d): q *= 1 + k + h
        a[:, 1:4], a[:, 4:7], a[:, 7:10] = np.clip(l, 0, 1), np.clip(m, 0, 1), np.clip(d, 0, 1)
        a[:, 10] = lw; a[:, 11:14] = c(lc)
        for i, p in enumerate(par): a[:, 14 + i] = p
        a[:, 18] = np.arange(n) * 7.31 + s.np * 1.77; a[:, 19] = s.group if grp is None else grp
        s.pr.append(dict(n=n, a=a)); i0 = s.np; s.np += n; return i0
    def add(s, V, Fc, UV, Nn, pid, tex=-1):
        """V (n,3), faces (m,3), UV (n,2), normals (n,3), pid per face or one"""
        if s.xf is not None: V, Nn = np.asarray(V, float) @ s.xf[0] + s.xf[1], np.asarray(Nn, float) @ s.xf[0]
        V, UV, Nn = np.asarray(V, F), np.asarray(UV, F), np.asarray(Nn, F); Fc = np.asarray(Fc)
        s.P.append(V[Fc].reshape(-1, 9)); s.U.append(UV[Fc].reshape(-1, 6)); s.N.append(Nn[Fc].reshape(-1, 9))
        s.I.append(np.broadcast_to(np.asarray(pid, np.int32), (len(Fc),)).copy()); s.T.append(np.broadcast_to(np.asarray(tex, np.int32), (len(Fc),)).copy())
    def grids(s, V, UV, Nn, pid, tex=-1):
        """V (n,a,b,3): n little sheets of a by b points; pid (n,)"""
        n, a, b = V.shape[:3]; g = np.arange(a * b).reshape(a, b)
        f = np.concatenate([np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:]], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 3)])
        fc = (f[None] + np.arange(n)[:, None, None] * a * b).reshape(-1, 3); m = len(f)
        UV = np.broadcast_to(UV, (n, a, b, 2)).reshape(-1, 2)
        s.add(V.reshape(-1, 3), fc, UV, Nn.reshape(-1, 3), np.repeat(np.broadcast_to(pid, (n,)), m), np.repeat(np.broadcast_to(tex, (n,)), m))
    # ---- how leaves, stems, pots and boxes are built
    def blades(s, base, d, up, L, W, outline, pid, bend=0., fold=0., ns=6, bow=1., tex=-1, mass=None, massw=0., roll=0., nx=3):
        """n leaves: base, direction, face, length, width; outline(t) gives the half width along it; bend lowers the tip, fold closes it along the midrib"""
        base, d = np.atleast_2d(np.asarray(base, float)), unit(np.atleast_2d(d)); n = max(len(d), len(base)); d = np.broadcast_to(d, (n, 3)).copy(); base = np.broadcast_to(base, (n, 3)); up = np.broadcast_to(np.atleast_2d(up), (n, 3))
        b = np.cross(d, up); bad = np.linalg.norm(b, axis=1) < 1e-4; b[bad] = np.cross(d[bad], [.3, .8, .52]); b = unit(b); u0 = np.cross(b, d)
        if np.any(roll): r = np.broadcast_to(roll, (n,))[:, None]; b, u0 = b * np.cos(r) + u0 * np.sin(r), u0 * np.cos(r) - b * np.sin(r)
        q = lambda x: np.broadcast_to(np.asarray(x, float), (n,))[:, None, None]
        t = np.linspace(0, 1, ns); th = q(bend) * (t ** bow)[None, :, None]
        T = d[:, None] * np.cos(th) - u0[:, None] * np.sin(th); Nm = u0[:, None] * np.cos(th) + d[:, None] * np.sin(th)
        st = np.concatenate([np.zeros((n, 1, 3)), np.cumsum((T[:, 1:] + T[:, :-1]) / 2, 1)], 1) * q(L) / (ns - 1)
        C = base[:, None] + st; o = np.asarray(outline(t) if callable(outline) else outline, float); o = o[None, :, None] if o.ndim == 1 else o[..., None]
        x = np.linspace(-1, 1, nx); V = np.zeros((n, ns, nx, 3)); Nn = V.copy(); fo = q(fold)
        for j, xx in enumerate(x):
            a = xx * o * q(W) / 2
            V[:, :, j] = C + b[:, None] * a * np.cos(fo) + Nm * np.abs(a) * np.sin(fo)
            Nn[:, :, j] = Nm * np.cos(fo) - b[:, None] * np.sign(xx) * np.sin(fo) * (1 if xx else 0) + b[:, None] * xx * .28
        if mass is not None: Nn = Nn * (1 - massw) + np.asarray(mass)[:, None, None] * massw
        UV = np.stack(np.broadcast_arrays((x[None] + 1) / 2, t[:, None]), -1)
        s.grids(V, UV, Nn, pid, tex); return C, Nm
    def tube(s, path, rad, pid, sides=7, vlen=None):
        p = np.asarray(path, float); k = len(p); r = np.broadcast_to(np.asarray(rad, float), (k,))
        t = unit(np.gradient(p, axis=0)); u = np.cross(t[0], [.31, .17, .93]); u = unit(u); fr = []
        for i in range(k): u = unit(u - t[i] * (u @ t[i])); fr.append((u, np.cross(t[i], u)))
        a = np.linspace(0, 2 * np.pi, sides + 1); N = np.array([[np.cos(x) * f[0] + np.sin(x) * f[1] for x in a] for f in fr]); V = p[:, None] + N * r[:, None, None]
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        UV = np.stack(np.broadcast_arrays(a[None] / (2 * np.pi), l[:, None]), -1); s.grids(V[None], UV, N[None], np.array([pid]))
    def tubes(s, A, Bp, r, pid, sides=5):
        """n straight little stems at once"""
        A, Bp = np.asarray(A, float), np.asarray(Bp, float); n = len(A); t = unit(Bp - A); u = unit(np.cross(t, [.31, .17, .93])); w = np.cross(t, u); a = np.linspace(0, 2 * np.pi, sides + 1)
        N = np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]; r = np.broadcast_to(r, (n,))[:, None, None]
        V = np.stack([A[:, None] + N * r, Bp[:, None] + N * r], 1); UV = np.stack(np.broadcast_arrays(a[None] / (2 * np.pi), np.array([[0.], [1.]])), -1)
        s.grids(V, UV, np.stack([N, N], 1), pid)
    def lathe(s, prof, c, pid, seg=48, ex=1., ey=1., rot=0., flip=False, wob=0., seed=0):
        """a pot: its outline (radius, height) turned on the wheel; wob: the hand that turned it"""
        p = np.asarray(prof, float); a = np.linspace(0, 2 * np.pi, seg + 1); d = np.gradient(p, axis=0); nr, nz = d[:, 1], -d[:, 0]
        if flip: nr, nz = -nr, -nz
        w = 1 + wob * (np.sin(2 * a + seed) + .6 * np.sin(3 * a + seed * 2.1))
        ca, sa = np.cos(a + rot), np.sin(a + rot); X = p[:, :1] * ca * w; Y = p[:, :1] * sa * w
        V = np.stack([X * ex + c[0], Y * ey + c[1], np.broadcast_to(p[:, 1:2] + c[2], X.shape)], -1)
        N = np.stack([nr[:, None] * ca / ex, nr[:, None] * sa / ey, np.broadcast_to(nz[:, None], X.shape)], -1); N = unit(N)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); UV = np.stack(np.broadcast_arrays(a[None] / (2 * np.pi), l[:, None]), -1)
        s.grids(V[None], UV, N[None], np.array([pid]))
    def disc(s, c, r, pid, rin=0., seg=40, ex=1., ey=1., dome=0.):
        k = np.linspace(rin, r, 5); a = np.linspace(0, 2 * np.pi, seg + 1); X, Y = k[:, None] * np.cos(a), k[:, None] * np.sin(a)
        V = np.stack([X * ex + c[0], Y * ey + c[1], c[2] + dome * (1 - (k[:, None] / r) ** 2) * np.ones_like(X)], -1); N = np.zeros_like(V); N[..., 2] = 1
        s.grids(V[None], np.stack([X, Y], -1)[None], N[None], np.array([pid]))
    def sheet(s, o, a, b, pid, na=1, nb=1, uv=None, n=None, tex=-1, bump=None):
        """a flat piece: corner o, sides a and b; uv in metres unless given"""
        o, a, b = [np.asarray(x, float) for x in (o, a, b)]; i, j = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb + 1)); V = o + i[..., None] * a + j[..., None] * b
        nn = unit(np.cross(a, b)) if n is None else unit(n)
        if bump is not None: V = V + nn * bump(i, j)[..., None]
        la, lb = (np.linalg.norm(a), np.linalg.norm(b)) if uv is None else (1, 1); UV = np.stack([i * la, j * lb], -1)
        if uv is not None: UV = np.asarray(uv[0]) + UV * (np.asarray(uv[1]) - np.asarray(uv[0]))
        s.grids(V[None], UV[None], np.broadcast_to(nn, V.shape)[None], np.array([pid]), tex)
    def box(s, lo, hi, pids, faces='xXyYZ', rot=None, piv=None):
        """a box; pids one number or one for each face named"""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); d = hi - lo; X, Y, Z = np.diag(d)
        f = dict(x=(lo + Y, -Y, Z), X=(lo + X, Y, Z), y=(lo, X, Z), Y=(lo + X + Y, -X, Z), z=(lo + Y, X, -Y), Z=(lo + Z, X, Y))
        for k, c in enumerate(faces):
            o, a, b = f[c]
            if rot is not None: o = piv + rot @ (o - piv); a = rot @ a; b = rot @ b
            s.sheet(o, a, b, pids if np.isscalar(pids) else pids[k])
    def done(s):
        s.P, s.U, s.N = [np.ascontiguousarray(np.concatenate(x), F) for x in (s.P, s.U, s.N)]; s.I, s.T = [np.ascontiguousarray(np.concatenate(x), np.int32) for x in (s.I, s.T)]
        s.table = np.ascontiguousarray(np.concatenate([p['a'] for p in s.pr]), F); s.atlas = np.ascontiguousarray(np.stack(s.cut.a)) if s.cut.a else np.zeros((1, TS, TS), np.uint8); return s
def turn(yaw, at):
    """rows: where x, y, z of a thing go; y points to the one who looks (yaw as in Eye)"""
    y = np.radians(yaw); return np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1.]]), np.asarray(at, float)
class Eye:
    """where somebody stands: verticals stay upright (the paper is held upright), so the horizon is a height on the sheet"""
    def __init__(s, pos, yaw, f, cx, hy, W, H, S): s.pos = np.asarray(pos, float); s.yaw = np.radians(yaw); s.f, s.cx, s.hy, s.W, s.H, s.S = f, cx, hy, W, H, S
    def basis(s): y = s.yaw; return np.array([-np.cos(y), np.sin(y), 0]), np.array([-np.sin(y), -np.cos(y), 0])
    def see(s, P):
        r, f = s.basis(); q = np.asarray(P, float).reshape(-1, 3) - s.pos; z = q @ f; z = np.where(z < .05, -1, z); k = s.f * s.S / z
        return np.stack([s.cx * s.S + (q @ r) * k, s.hy * s.S - q[:, 2] * k, 1 / z], -1)
    def look(s, sc, sel=None):
        W, H = s.W * s.S, s.H * s.S; W, H = int(round(W)), int(round(H)); P = s.see(sc.P); ok = (P[:, 2] > 0).reshape(-1, 3).all(1)
        if sel is not None: ok &= sel
        P = np.ascontiguousarray(P.reshape(-1, 9)[ok], F); zb = np.zeros((H, W), F); pb = np.zeros((H, W), np.int32); ub = np.zeros((H, W, 2), F); nb = np.zeros((H, W, 3), np.int8)
        U, N, I, T = [np.ascontiguousarray(x[ok]) for x in (sc.U, sc.N, sc.I, sc.T)]
        R.raster(len(P), ptr(P), ptr(U), ptr(N), ptr(I), ptr(T), ptr(sc.atlas), TS, W, H, 1, ptr(zb), ptr(pb), ptr(ub), ptr(nb)); return zb, pb, ub, nb
class Sun:
    def __init__(s, az, alt):
        a, h = np.radians(az), np.radians(alt); s.d = np.array([np.sin(a) * np.cos(h), np.cos(a) * np.cos(h), np.sin(h)]); s.r = unit(np.cross([0, 0, 1], s.d)); s.u = np.cross(s.d, s.r)
    def map(s, sc, lo, hi, res, sel=None):
        """what the sun sees, drawn once: everything it does not see lies in shadow"""
        c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float); a, b = c @ s.r, c @ s.u; x0, y0 = a.min(), b.min(); k = res / max(a.max() - x0, b.max() - y0)
        P = sc.P.reshape(-1, 3).astype(float); Q = np.stack([(P @ s.r - x0) * k, (P @ s.u - y0) * k, P @ s.d + 1000], -1).astype(F).reshape(-1, 9)
        if sel is not None: Q, T, U = Q[sel], sc.T[sel], sc.U[sel]
        else: T, U = sc.T, sc.U
        Q, T, U = [np.ascontiguousarray(x) for x in (Q, T, U)]; zb = np.zeros((res, res), F)
        R.raster(len(Q), ptr(Q), ptr(U), None, None, ptr(T), ptr(sc.atlas), TS, res, res, 0, ptr(zb), None, None, None); return dict(z=zb, x0=x0, y0=y0, k=k, res=res)
