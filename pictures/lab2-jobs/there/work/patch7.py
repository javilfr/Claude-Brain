import re
p='make/paint.py';s=open(p).read()
s=s.replace("np.array([1.14, 1.07, .98], np.float32), 0, 1) ** .82","np.array([1.19, 1.11, 1.0], np.float32), 0, 1) ** .78")
a=s.index("    'desk': [(2, 470, 214");b=s.index("]}",a)
s=s[:a]+"""    'desk': [(2, 590, 226, 64, 5), (4, 530, 246, 60, 9), (1, 664, 200, 58, 3), (10, 694, 246, 46, 0), (3, 748, 184, 54, -2), (12, 796, 218, 44, 4), (9, 842, 180, 44, 0), (11, 918, 164, 42, -4), (8, 896, 212, 37, 5), (13, 980, 188, 35, 0), (7, 1012, 154, 34, 4), (17, 1066, 170, 29, 0), (16, 620, 268, 36, 0),
             (14, 238, 378, 58, -4), (15, 334, 362, 42, 14), (3, 292, 344, 46, 10), (2, 168, 352, 48, 14), (17, 1106, 142, 28, 6), (13, 1150, 160, 27, 3)"""+s[b:]
s=s.replace("        todo.append((d, X, h,","        if X < -.27 * d: continue\n        todo.append((d, X, h,")
s=s.replace("def goose(p,",'''def island(p):
    """Fanoe across the flats: a low pale line of dunes, a little wood, the ferry harbour's lights are out"""
    if p.which != 'desk': return
    S, k, r, v = p.S, p.k, np.random.default_rng(61), p.v
    m = p.m('water') | (p.I == 0); H = v['hy'] * k
    for x in np.arange(-10, 232, 1.6):
        e = (1 - smooth(150, 232, x)) * smooth(-40, 20, x); h = (2.2 + 2.6 * max(0, fbm(np.array([x * .035]), np.array([.3]), 4, 88)[0] + .2)) * e
        if h < .4: continue
        c = hexc(r.choice(['#c9c3ae', '#d9cfb2', '#a9b3a4', '#93a39b'])) if x < 120 or r.random() < .7 else hexc('#7f9389')
        S.lay(x * k, H + .8 * k, (x + 1.2) * k, H - h * k, c, 2.0 * k, t0=0, t1=.3, op=.9, dry=0)


def goose(p,''',1)
s=s.replace("    do_sky(p); do_town(p)","    do_sky(p); island(p); do_town(p)")
open(p,'w').write(s)
p='make/scene.py';s=open(p).read()
s=s.replace("NEAR = 1.08","NEAR = .96")
a=s.index("    desk=dict(");b=s.index("\n",a)
s=s[:a]+"    desk=dict(folder=((.02, .385), .09), laptop=((.74, .53), -.24), photo=((1.02, .31), -.20), letters=((-.82, .56), .24), bridge=((-.66, .345), .13), card=((-.33, .635), .10), thermos=(-.32, .715), notes=((.345, .355), -.07), tram=((-.33, .365), -.06), table=(-1.08, 1.7)))"+s[b:]
s=s.replace(".6 * smooth(.05, .5, fbm(x * .35, y * .35, 4, 81))",".45 * smooth(.05, .5, fbm(x * .5, y * .5, 4, 81))")
open(p,'w').write(s)
p='make/nora.py';s=open(p).read()
s=s.replace("'desk': (-2.35, 6.5)","'desk': (-2.75, 7.6)");open(p,'w').write(s)
