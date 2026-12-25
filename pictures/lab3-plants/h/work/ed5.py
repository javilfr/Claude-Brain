p='make/things.py'; t=open(p).read()
def R(a,b):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
R("for _ in range(5): pts.append((q[j][0] + r.normal(0, 5.2), q[j][1] + r.normal(0, 5.2)))","for _ in range(3): pts.append((q[j][0] + r.normal(0, 5.6), q[j][1] + r.normal(0, 5.6)))")
R("for _ in range(46): a, z","for _ in range(40): a, z")
R("r.uniform(-.16, .16), 0, 1)\n        o, hh, mid = blade(a, b, r.uniform(8.5, 12.5), r.uniform(3.6, 5.2), d, r.uniform(-.2, .3), n=8)\n        L += [(o, None, pick(G, k)), (hh, None, pick(G, k - .2))]\n        if k > .5: L.append((mid, .5, pick(G, k + .35), .3))",
  "r.uniform(-.24, .24), .06, 1)\n        o, hh, mid = blade(a, b, r.uniform(11, 15.5), r.uniform(5, 6.6), d, r.uniform(-.2, .3), n=9)\n        L += [(np.concatenate([o, o[:1]]), 1.1, '#1f3a34'), (o, None, pick(G, k + .06)), (hh, None, pick(G, k - .22)), (mid, .6, pick(G, k + .34), .3)]")
R("q = curve(q, 5, True)\n        s.area(q + (6, 3)","q = curve((q - (X, Y)) * 1.14 + (X, Y + 1), 5, True)\n        s.area(q + (6, 3)")
R("'#7d5f4f' if d == 0 else '#8f705a', th * .4)","'#83694f' if d == 0 else '#8d9159', th * .4)")
R("l * w, 3.0 * w, 0, .085)","l * w, 2.6 * w, 0, .085)")
R("    def leaves(L, x, y, n, sp, k):\n        for _ in range(n):\n            o, h, m = blade(x + r.normal(0, sp), y + r.normal(0, sp * .8),","    def leaves(L, x, y, n, sp, k):\n        for _ in range(n):\n            o, h, m = blade(x + np.clip(r.normal(0, sp), -1.4 * sp, 1.4 * sp), y + np.clip(r.normal(0, sp * .8), -sp, sp),")
open(p,'w').write(t)
p='make/phone.py'; t=open(p).read()
R("caper(s, 332, 560, .92)","caper(s, 332, 566, .90)")
R("s.area(oval(330, 560, 5.5, 6.5)","s.area(oval(331, 564, 5.5, 6.5)")
open(p,'w').write(t)
