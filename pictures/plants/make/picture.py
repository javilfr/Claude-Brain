"""Not the Caper: the terrace on a December morning. python3 picture.py phone|desk [pixels per point] [supersampling] [out.png]"""
import sys, time, numpy as np, cv2
from core import Scene, Eye, Sun, unit, F, M, turn
import place as T, plants as G, paint as W, figures as Fg
t0 = time.time()
def log(*a): print(f'{time.time() - t0:6.1f}s', *a, flush=True)
def town(sc, r, view):
    """houses over the hill, the nearest roofs just under the railing"""
    P = []
    def free(x, y, rad): return all((x - a) ** 2 + (y - b) ** 2 > (rad + c) ** 2 for a, b, c in P)
    near = [(9.5, -17, 10, 8, 4.6, .15, 1), (-4, -20, 11, 9, 3.4, -.1, 0), (-17, -25, 10, 8, 5.4, .2, 1), (4, -34, 11, 8, 5.4, .05, 0), (-9, -40, 10, 8, 6.4, -.12, 1), (-24, -46, 12, 9, 5.6, .1, 0), (15, -42, 11, 8, 6, .2, 1), (-38, -52, 11, 9, 6, 0, 1), (22, -28, 10, 8, 4.5, 0, 0)]
    for x, y, w, d, h, a, fl in near: T.house(sc, x, y, w, d, h, a, r, fl, near=True); P.append((x, y, 6))
    n = 0; tr = 0
    while n < 330 and tr < 24000:
        tr += 1; k = r.random()
        if k < .74: x, y = r.normal(-58, 42), r.normal(-236, 36)
        elif k < .92: x, y = r.uniform(-120, 40), r.uniform(-190, -60)
        else: x, y = r.normal(70, 45), r.normal(-420, 40)
        if y > -56 or not free(x, y, 3.9): continue
        w, d = r.uniform(7, 12), r.uniform(6, 9); T.house(sc, x, y, w, d, r.choice([3.2, 5.6, 6.2, 8.4]), r.uniform(.0, .46) + (PI2 if r.random() < .25 else 0), r, r.random() < .45, haze=min(.30, -y / 1500)); P.append((x, y, 3.9)); n += 1
    x, y = -50, -258; z = T.ground(x, y) + 1; hw = ('#fff6e2', '#f2dfc4', '#a9add0'); p = sc.pieces(8, 'house', *hw, .5, lc='#4c4a63')   # the church above it all
    for k, (o, a, b, n_) in enumerate([((x - 3, y + 3, z - 2), (6, 0, 0), (0, 0, 24), (0, 1, 0)), ((x + 3, y + 3, z - 2), (0, -6, 0), (0, 0, 24), (1, 0, 0)), ((x + 3, y - 14, z - 2), (0, 16, 0), (0, 0, 12), (1, 0, 0)), ((x - 16, y + 1, z - 2), (13, 0, 0), (0, 0, 13), (0, 1, 0))]): sc.sheet(o, a, b, p + k, n=n_)
    for o in ((x - 1, y + 3.05, z + 15), ): sc.sheet(o, (2, 0, 0), (0, 0, 4), sc.pieces(1, 'plain', '#5b6680', '#46506a', '#363f58', .3), n=(0, 1, 0))
    sc.sheet((x + 3.05, y + 1, z + 15), (0, -2, 0), (0, 0, 4), sc.pieces(1, 'plain', '#5b6680', '#46506a', '#363f58', .3), n=(1, 0, 0)); q = sc.pieces(1, 'roof', '#f0a878', '#dd8a5a', '#8d5a6c', .5, lc='#5a3f50', par=(1, 1, 0, 0)); a = np.array([x, y, z + 28]); c = [np.array([x + i * 3.3, y + j * 3.3, z + 22]) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4): V = np.array([c[i], c[(i + 1) % 4], a]); nn = unit(np.cross(V[1] - V[0], V[2] - V[0])); nn = nn if nn[2] > 0 else -nn; sc.add(V, [[0, 1, 2]], np.array([[0, 0], [6, 0], [3, 6]]), np.repeat(nn[None], 3, 0), q)
    for h_ in (13.4, 20.6): sc.box((x - 3.3, y - 3.3, z + h_), (x + 3.3, y + 3.3, z + h_ + .5), int(p + 4), 'YXZ')
    sc.lathe([(1.0, 0), (1.0, .2)], (x - 9, y + 1.1, z + 6), sc.pieces(1, 'plain', '#5b6680', '#46506a', '#363f58', .3), 12); sc.sheet((x - 9.8, y + 1.06, z - 1), (1.7, 0, 0), (0, 0, 3.4), sc.pieces(1, 'plain', '#7a5a48', '#5d4038', '#40303c', .3), n=(0, 1, 0)); sc.tube([(x, y, z + 27.8), (x, y, z + 30.2)], .10, sc.pieces(1, 'iron', '#3a3f55', '#3a3f55', '#2a2f45', .3), 5); sc.tube([(x - .6, y, z + 29.4), (x + .6, y, z + 29.4)], .10, sc.pieces(1, 'iron', '#3a3f55', '#3a3f55', '#2a2f45', .3), 5)
    sc.sheet((x - 16.3, y + 1.3, z + 11), (13.5, 0, 0), (0, -7, 4), q, n=(0, .5, .85))
    for k in range(150):  # garden walls and steps between the houses
        a, b, _ = P[r.integers(9, len(P))]; a, b = a + r.uniform(-7, 3), b + r.uniform(3, 6)
        if b > -56 or np.hypot(a + 58, (b + 235) * .8) > 62: continue
        L_ = r.uniform(4, 9); q = r.normal(.1, .35); e = np.array([np.cos(q), np.sin(q), 0]) * L_; za, zb_ = T.ground(a, b), T.ground(a + e[0], b + e[1]); hz = min(.3, -b / 1500); c_ = [np.array(x_) * (1 - hz) + hz * np.array([.80, .85, .93]) for x_ in ((1, .98, .94), (.96, .92, .85), (.74, .78, .90))]; i_ = sc.pieces(2, 'house', *c_, .38, lc='#4c4a63'); sc.sheet((a, b, za - 1.5), e + [0, 0, zb_ - za], (0, 0, 2.7), i_, n=(-np.sin(q), np.cos(q), 0)); sc.sheet((a, b, za + 1.2), e + [0, 0, zb_ - za], (0, -.6, 0), i_ + 1, n=(0, 0, 1))
    X, Y = np.r_[r.normal(-58, 48, 420), r.uniform(-120, 60, 160)], np.r_[r.normal(-228, 45, 420), r.uniform(-190, -60, 160)]; ok = np.array([free(a, b, .8) for a, b in zip(X, Y)]) & (Y < -56); X, Y = X[ok], Y[ok]; kd = r.choice(['olive', 'olive', 'cypress', 'pine'], len(X), p=[.5, .25, .15, .10]); T.trees(sc, np.stack([X, Y, T.ground(X, Y)], -1), list(kd), np.where(kd == 'cypress', r.uniform(6, 9, len(X)), r.uniform(3.2, 6.5, len(X))), r, haze=.10)
    N = 900; X = np.concatenate([r.uniform(-420, 420, N), r.uniform(-60, 60, 90)]); Y = np.concatenate([-r.uniform(60, 1000, N), -r.uniform(24, 90, 90)]); ok = np.array([free(a, b, 3.0) for a, b in zip(X, Y)]); clump = np.sin(X * .021 + 1) * np.sin(Y * .017) + .4 * np.sin(X * .07) * np.cos(Y * .05); ok &= (clump + r.normal(0, .35, len(X)) > .12); X, Y = X[ok], Y[ok]; Z = T.ground(X, Y); kd = r.choice(['pine', 'olive', 'olive', 'olive', 'cypress', 'olive'], len(X)); sz = np.where(kd == 'cypress', r.uniform(7, 11, len(X)), np.where(kd == 'pine', r.uniform(8, 12, len(X)), r.uniform(5, 8, len(X)))); o = Y < -330
    for s, hz in ((~o, .06), (o, .28)): T.trees(sc, np.stack([X, Y, Z], -1)[s], list(kd[s]), sz[s], r, haze=hz)
PI2 = np.pi / 2
def terrace(view):
    v = view; sc = Scene(); sc.eye = np.array(v['eye']); r = np.random.default_rng(21); G.cutouts(sc); T.silhouettes(sc); g = lambda n: setattr(sc, 'group', n)
    a, b, h = v['door']; ztop, wtop = 3.2, 3.45
    g(1); T.floor(sc, 8., v['step'], 9.0); g(2); sc.glass = T.westwall(sc, -.24, 9.0, wtop, door=(a, b, h), r=r, step=v['step']); T.parapet(sc, 8., r=r)
    g(3); T.drainpipe(sc, (.075, v['pipe']), wtop); T.can(sc, *v['can']); 
    L = v['ledge']; f = np.array([-np.sin(np.radians(v['yaw'])), -np.cos(np.radians(v['yaw']))]); o = np.array([*(np.array(v['eye'][:2]) + f * L['d']), 0]); xf = turn(v['yaw'], o); pt = lambda x: -(x - v['cx']) / v['f'] * L['d']   # x of a point on the sheet, along the ledge
    sc.xf = xf; g(4); T.ledge(sc, -5, 5, L['h'], -.6, r, L.get('deep', .30)); top = top_ = L['h'] + .034; T.shortrail(sc, pt(L['rail']), 4.9, -.13, top); T.empty_pot(sc, (pt(v['empty']), -L.get('deep', .30) / 2, top), r); T.tools(sc, pt(v.get('tools', 330)), -.16, top, r); sc.xf = None
    g(11); G.aloe(sc, v['aloe'], np.random.default_rng(3)); g(12); G.strelitzia(sc, v['strelitzia'], np.random.default_rng(8)); g(13); G.lemon(sc, v['lemon'], np.random.default_rng(4), fruit_dir=v['fruit'])
    g(14); G.monstera(sc, v['monstera'], np.random.default_rng(6), leaves=[(-.40, .52, .42, -.5), (.40, .66, .42, .5), (-.05, .80, .46, .1), (-.42, 1.04, .46, -.35), (.38, 1.16, .46, .4), (-.06, 1.30, .50, .0), (-.38, 1.55, .44, -.3)]); g(15); x, y, z = v['lavender']; G.lavender(sc, (x, y, z), np.random.default_rng(2)); T.ring(sc, x, y, z + .15, .125); g(16); x, y, z = v['geranium']; G.geranium(sc, (x, y, z), np.random.default_rng(9)); T.ring(sc, x, y, z + .14, .118)
    g(17); G.passion(sc, v['passion'], (.075, v['pipe']), 2.62, np.random.default_rng(10)); g(18); sc.xf = xf; G.caper(sc, (pt(v['caper'][0]), 0, v['caper'][1]), np.random.default_rng(14), size=v['caper'][2]); sc.xf = None
    top = lambda y: 3.62 + .20 * np.sin(y * 2.3 + .5) + .10 * np.sin(y * 6.1)
    def clear(y, z): return (a - .10 < y < b + .34 and z < h + .20) or (abs(y - v['pipe']) < .24 + .05 * np.sin(z * 5) and z < 2.45) or z < v['hem'](y)
    g(19); G.bougainvillea(sc, v['bougain'], np.random.default_rng(16), top, clear, -.15, v['bend'], ztop, boughs=v['boughs'])
    fr = np.random.default_rng(31); fx = np.c_[np.abs(fr.normal(0, .55, 60)) + .08, v['bougain'][1] + fr.normal(-.1, .75, 60)]; fx = fx[(np.hypot(fx[:, 0] - v['bougain'][0], fx[:, 1] - v['bougain'][1]) > .42) & (fx[:, 1] > .1) & (fx[:, 1] < v['step'] - .1)]; G.fallen(sc, fx, fr)
    g(20); Fg.kneeling(sc, *v['person']); g(21); b = v['bird']; Fg.redstart(sc, np.array([pt(b[0]), -.15 + b[1], b[2] + top_]) @ xf[0] + xf[1], *b[3:])
    g(30); T.far(sc, np.random.default_rng(17)); town(sc, np.random.default_rng(18), v)
    g(40); x, y, h0 = v['shade']; hd = sc.pieces(1, 'plain', '#ffffff', '#ffffff', '#ffffff', 0); sc.box((x, y, -1), (x + 5, y + 14, h0), hd, 'xyXYZ')   # the neighbour's house behind us: only its shadow is seen
    return sc
BLUE = (.13, .25, .55)
PHONE = dict(W=390, H=844, eye=(3.6, 6.35, 3.0), yaw=26.4, f=480, cx=195, hy=176, door=(2.08, 3.04, 2.12), step=3.42, pipe=1.78, can=((.62, 3.04, 0), .12), aloe=(1.42, 2.98, 0), strelitzia=(.98, .98, 0), lemon=(2.30, 1.55, 0), fruit=(-.62, .70), monstera=(-.58, 2.20, 0), lavender=(1.66, .09, .87), geranium=(2.52, .09, .88), passion=(.24, 1.73, 0), bougain=(.44, 1.13, 0), hem=lambda y: 1.22 + .22 * np.sin(y * 4 + 1), bend=4.8, boughs=1050, shade=(5.0, 2.6, 5.),
             ledge=dict(d=2.24, h=.80, rail=70), empty=150, caper=(54, .60, .80), person=((2.90, 2.02, 0), 42, ((-.03, .56, .52), (.10, .58, .50))), bird=(56, .02, .272, 75, 1.6),
             words=[dict(text='Not the Caper', x=135, y=738, xh=20.7, w=.235, flat=.40, angle=32, col=BLUE, seed=3, track=.075), dict(text='Four are thirsty.', x=137, y=772, xh=8.6, w=.17, flat=.7, col=BLUE, seed=4, dry=.15), dict(text='Start with the aloe.', x=137, y=793, xh=8.6, w=.17, flat=.7, col=BLUE, seed=5, dry=.15)])
DESK = dict(W=1440, H=900, eye=(4.7, 7.9, 3.0), yaw=22.0, f=900, cx=720, hy=226, door=(1.92, 2.92, 2.12), step=3.02, pipe=1.60, can=((1.52, 2.56, 0), .12), aloe=(2.42, 2.36, 0), strelitzia=(1.28, .92, 0), lemon=(3.28, 1.22, 0), fruit=(-.62, .74, -.31), monstera=(-.58, 2.08, 0), lavender=(2.35, .09, .87), geranium=(4.75, .09, .88), passion=(.24, 1.55, 0), bougain=(.46, .98, 0), hem=lambda y: 1.22 + .22 * np.sin(y * 4 + 1), bend=6.4, boughs=1500, shade=(6.6, 2.9, 5.),
            ledge=dict(d=4.0, h=.80, rail=322, deep=.24), empty=1040, caper=(200, .60, .90), person=((3.98, 1.80, 0), 42, ((-.03, .56, .52), (.10, .58, .50))), bird=(292, .02, .272, 75, 1.6), tools=1240,
            words=[dict(text='Not the Caper', x=452, y=814, xh=46, w=.235, flat=.40, angle=32, col=BLUE, seed=3, track=.075), dict(text='Four are thirsty. Start with the aloe.', x=456, y=872, xh=14, w=.165, flat=.7, col=BLUE, seed=4, dry=.15)])
SUN = (146, 25)
def make(view, ppt, ss, out, words=True):
    v = view; S = ppt * ss; eye = Eye(v['eye'], v['yaw'], v['f'], v['cx'], v['hy'], v['W'], v['H'], S); sc = terrace(v).done(); log('pieces', sc.np, 'triangles', len(sc.P)); res = 6000 if S >= 3 else 3000
    im, bf = W.draw(sc, eye, Sun(*SUN), ((-4, -.6, -.2), (8, 7.5, 3.9), res), ((-260, -420, -40), (260, 0, 30), res), log=log, glass=sc.glass)
    if words: im = W.words(im, S, v)
    im = W.onpaper(im, S); im = cv2.resize(im, (int(v['W'] * ppt), int(v['H'] * ppt)), interpolation=cv2.INTER_AREA); cv2.imwrite(out, (im[..., ::-1] * 255 + .5).astype(np.uint8)); log('saved', out)
def closeup(which, out, ppt=8):
    """one thing alone on the table, large, to look at"""
    sc = Scene(); G.cutouts(sc); T.silhouettes(sc); sc.eye = np.array([0, 3., 1.2]); r = np.random.default_rng(3); T.floor(sc, 8., 9, 9.2); f = 480 if which != 'bird' else 2300; yw = 0; dict(bird=lambda: (Fg.redstart(sc, (.0, 0, .55), 75, 1.), sc.tube([(-1, 0, .54), (1, 0, .54)], .01, sc.pieces(1, 'iron', '#6f8a94', '#2c434d', '#1c2a38', 1, par=(.2, 0, 0, 0)))), aloe=lambda: G.aloe(sc, (0, 0, 0), np.random.default_rng(3)), monstera=lambda: G.monstera(sc, (0, 0, 0), np.random.default_rng(6), face=(.2, 1, .35), away=(-.5, 0)), person=lambda: Fg.kneeling(sc, (0, 0, 0), 20, ((-.03, .56, .52), (.10, .58, .50))), lemon=lambda: G.lemon(sc, (0, 0, 0), np.random.default_rng(4)), strelitzia=lambda: G.strelitzia(sc, (0, 0, 0), np.random.default_rng(8)), geranium=lambda: G.geranium(sc, (0, 0, .5), np.random.default_rng(9)), lavender=lambda: G.lavender(sc, (0, 0, .5), np.random.default_rng(9)))[which]()
    eye = Eye((0., 3., 1.2), 0, f, 60, 40 if which != 'bird' else -370, 120, 160, ppt); sc.done(); im, _ = W.draw(sc, eye, Sun(150, 28), ((-3, -2, -.2), (3, 3, 3), 4000), ((-50, -50, -10), (50, 10, 30), 1000), log=lambda *a: 0); cv2.imwrite(out, (W.onpaper(im, ppt)[..., ::-1] * 255).astype(np.uint8))
if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'one': closeup(sys.argv[2], f'../trial/one-{sys.argv[2]}.png'); sys.exit()
    ppt, ss = float(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 2
    make(dict(phone=PHONE, desk=DESK)[which], ppt, ss, sys.argv[4] if len(sys.argv) > 4 else f'../{which}.png')
