p='make/things.py'; t=open(p).read()
def R(a,b):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
R("(.05, .22, .22)[d]","(.04, .16, .16)[d]")
R("    order = r.permutation(len(pts))","    pts = [(a, b) for a, b in pts if a > x - R * .80]\n    order = r.permutation(len(pts))")
R("(.54, .58, .34, .12, .36)","(.42, .60, .34, .12, .36)")
R("leaves = [(17, .88, 26, 23, -50, .34), ","leaves = [")
R("(24, .66, 30, 27, 8, .32), (-3, .97, 27, 23, -96, .42)","(20, .60, 30, 27, 10, .36), (0, .90, 27, 23, -66, .44)")
a=t.index("    # the new leaf, still rolled"); b=t.index("def aloe")
t=t[:a]+'''    # the new leaf, still rolled, on the side away from the light
    X, Y = x + 13 * h / 200, y - h * .74
    s.line([(x + 1, y - h * .60), (x + 7, y - h * .68), (X, Y)], 2.0, '#9fc463', 1.7)
    q = turn([(0, -1.6), (9, -3.6), (22, -2.6), (36, .2), (23, 2.5), (9, 2.9), (0, 1.5)], -74, X, Y)
    s.area(q, '#cfe36c', edge=.7); s.strokes([(turn([(2, 1.4), (14, -.8), (30, .1)], -74, X, Y), 1.0, '#6f9d3f', .3), (turn([(5, -1.6), (18, -1.7)], -74, X, Y), .8, '#eef6b0', .3)])


'''+t[b:]
a=t.index("def redstart"); b=t.index("# ------------------------------------------------------------- the place")
t=t[:a]+'''def redstart(s, x, y, w):
    """after photograph 56: a sooty cock, ash cap, white in the wing, the rust tail; x, y its feet"""
    a = cutout(os.path.join(HERE, 'redstart.webp')).copy(); h_, w_ = a.shape[:2]; h = w * h_ / w_
    a[..., :3] = np.clip(a[..., :3] ** .78 * 1.04, 0, 1)
    X, Y = x - w * .60, y - h * .93
    s.strokes([([(X + w * .46, Y + h * .74), (X + w * .60, Y + h * .93)], .9, '#2b2740'), ([(X + w * .56, Y + h * .72), (X + w * .70, Y + h * .92)], .9, '#2b2740')])
    s.after(a, X, Y, w, tones=9, detail=.34, contrast=1.05, colour=1.15, line=.5, still=.6)
    s.strokes([([(X + w * .60, Y + h * .098), (X + w * .47, Y + h * .072)], w * .045, '#1f1d30', .3), (oval(X + w * .755, Y + h * .058, w * .030, w * .030, 9), None, '#15131f'), (oval(X + w * .745, Y + h * .052, w * .011, w * .011, 7), None, '#f6f3e6')])


'''+t[b:]
open(p,'w').write(t)
p='make/phone.py'; t=open(p).read()
R("262, 300, 350, 392], [214, 196, 176, 164, 188, 206, 194, 190, 200]","262, 290, 350, 392], [214, 196, 176, 164, 186, 198, 181, 176, 184]")
R("strelitzia(s, 31,","strelitzia(s, 29,")
R("    # ---- the railing with its rings","    # ---- the railing with its rings\n    s.calm(box(-60, 370, 510, 210)); s.calm(box(250, 120, 170, 360))")
R("redstart(s, 93, 74, 29)","redstart(s, 95, 72, 31)")
open(p,'w').write(t)
