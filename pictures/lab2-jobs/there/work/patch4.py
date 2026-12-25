p='make/art.py';s=open(p).read()
s=s.replace("; A.text('Grünflächen', 690, 180, 92, 'Caveat.ttf', '#a8432e')","").replace("A.text('Lübeck', 150, 190, 215,","A.text('Lübeck', 150, 200, 250,")
s=s.replace("base = [(.83, .66, .46), (.79, .61, .41), (.86, .70, .50), (.77, .59, .40), (.84, .67, .47), (.80, .62, .43)]","base = [(.90, .76, .57), (.87, .72, .53), (.92, .79, .61), (.86, .71, .52), (.91, .77, .58), (.88, .73, .55)]")
s=s.replace("(1 - .20 * g[..., None] + .035","(1 - .10 * g[..., None] + .028").replace("(1 - .55 * dark","(1 - .42 * dark")
s=s.replace("# ------------------------------------------------------------------ the table: six","""# ------------------------------------------------------------------ her notes, open where Ribe stands
def notes():
    A = Art(1600, 1130, '#fbf6e8'); ink = '#1f3f66'
    for x0 in (0, 800):
        for i in range(17): A.line(x0 + 60, 150 + i * 58, x0 + 740, 150 + i * 58, '#b9cfd6', 2.4, .8)
    A.grad([(700, 0), (900, 0), (900, 1130), (700, 1130)], [(0, '#fbf6e8'), (.5, '#c9bfa6'), (1, '#fbf6e8')], (700, 0), (900, 0))
    t = lambda q, x, y, s, c=ink: A.text(q, x, y, s, 'Caveat.ttf', c)
    t('Marsk, Ribe', 70, 140, 128, '#b8402c')
    for i, q in enumerate(('Wetlands,', 'two days at home.')): t(q, 74, 258 + i * 116, 104)
    t('Read this one twice.', 74, 510, 104); A.line(74, 530, 690, 524, '#b8402c', 7); A.line(80, 544, 640, 540, '#b8402c', 4)
    t('until 18 January', 74, 670, 88)
    # what she drew under it: the creek, the dike, the tower
    A.curve([(90, 1040), (250, 1000), (330, 930), (240, 870), (420, 830), (560, 820)], '#5f9fc0', .8, w=20)
    A.curve([(70, 830), (300, 800), (520, 806), (730, 790)], ink, .9, w=5); A.poly([(560, 800), (560, 700), (596, 700), (596, 800)], '#b8553c', .9); A.poly([(616, 800), (616, 724), (632, 684), (648, 724), (648, 800)], '#8a7a6c', .9)
    for i in range(7): A.poly([(450 + i * 14 + (i > 6) * 90, 800), (450 + i * 14, 780), (457 + i * 14, 770), (464 + i * 14, 780), (464 + i * 14, 800)], '#c4553a', .9)
    for i in range(40): x = R.uniform(80, 700); y = R.uniform(860, 1070); A.line(x, y, x - 6, y - R.uniform(14, 34), '#8a9a52', 4, .8)
    t('Blau Grün Partner', 870, 140, 112, '#b8402c')
    for i, q in enumerate(('Rain gardens.', 'Same tram as now.')): t(q, 874, 258 + i * 116, 104)
    t('Kystnær', 870, 610, 112, '#b8402c'); t('Tuesday, 10:00', 874, 726, 104); t('Three people.', 874, 842, 104)
    A.save('notes.png')


# ------------------------------------------------------------------ Bremen: the tram beside a rain garden, a water-colour of her street
def tram():
    A = Art(1500, 1060, '#fbf7ec'); A.c.save(); A.c.clipRect(skia.Rect.MakeXYWH(50, 50, 1400, 960))
    A.grad([(0, 0), (1500, 0), (1500, 700), (0, 700)], [(0, '#86b9d6'), (.6, '#cfe3e2'), (1, '#f6ead0')], (0, 0), (0, 560))
    # the old houses of the quarter: narrow, white and cream, with steps up to the door
    x = 20
    for i, c in enumerate(('#efe3c8', '#f4efe2', '#d9b98c', '#f1e6cf', '#c98f73', '#f5f0e4', '#e3cfa4')):
        w = R.uniform(196, 226); top = R.uniform(150, 200)
        A.rect(x, top, w, 520, c); A.poly([(x - 6, top), (x + 26, top - 92), (x + w - 26, top - 92), (x + w + 6, top)], R.choice(['#5a5458', '#a8523c', '#6b5550'])); A.rect(x + w / 2 - 26, top - 74, 52, 62, '#f7f2e6'); A.rect(x + w / 2 - 16, top - 60, 32, 42, '#3f5563')
        A.rect(x, top, w, 13, '#ffffff', .9); A.rect(x, top + 160, w, 9, '#ffffff', .7)
        for r in range(3):
            for q in range(3):
                wx = x + 20 + q * (w - 40 - 38) / 2; wy = top + 36 + r * 150
                A.rect(wx - 6, wy - 7, 50, 106, '#ffffff'); A.rect(wx, wy, 38, 92, '#46606e'); A.line(wx + 19, wy, wx + 19, wy + 92, '#ffffff', 4); A.line(wx, wy + 32, wx + 38, wy + 32, '#ffffff', 4)
        x += w + 3
    A.rect(0, 610, 1500, 80, '#cfc6b4')
    # the tram, low-floor, four parts
    x0, x1, y0, y1 = 150, 1330, 372, 618
    A.rect(x0 + 10, y1 + 4, x1 - x0 - 20, 24, '#4a4648', .5)
    A.curve([(x0, y1), (x0 + 4, y0 + 110), (x0 + 58, y0 + 16), (x0 + 110, y0), (x1 - 110, y0), (x1 - 58, y0 + 16), (x1 - 4, y0 + 110), (x1, y1)], '#f6f3ea', 1, close=True)
    A.poly([(x0 + 2, y1), (x0 + 3, y1 - 76), (x1 - 3, y1 - 76), (x1 - 2, y1)], '#d0342a'); A.curve([(x0, y1), (x0 + 4, y0 + 110), (x0 + 58, y0 + 16), (x0 + 118, y0), (x0 + 96, y0 + 90), (x0 + 88, y1)], '#d0342a', 1, close=True); A.curve([(x1, y1), (x1 - 4, y0 + 110), (x1 - 58, y0 + 16), (x1 - 118, y0), (x1 - 96, y0 + 90), (x1 - 88, y1)], '#d0342a', 1, close=True)
    A.poly([(x0 + 14, y0 + 132), (x0 + 62, y0 + 30), (x0 + 96, y0 + 30), (x0 + 84, y0 + 140)], '#27343e'); A.poly([(x1 - 14, y0 + 132), (x1 - 62, y0 + 30), (x1 - 96, y0 + 30), (x1 - 84, y0 + 140)], '#27343e')
    A.rect(x0 + 112, y0 + 34, x1 - x0 - 224, 104, '#2c3c48')
    for q in range(4):
        jx = x0 + 112 + (q + .5) * (x1 - x0 - 224) / 4; A.rect(jx - 44, y0 + 30, 88, 200, '#e9e5da'); A.rect(jx - 38, y0 + 36, 36, 186, '#33454f'); A.rect(jx + 2, y0 + 36, 36, 186, '#33454f'); A.rect(jx - 44, y1 - 24, 88, 8, '#f2c230')
    for q in (1, 2, 3): jx = x0 + 112 + q * (x1 - x0 - 224) / 4; A.rect(jx - 11, y0 + 4, 22, 238, '#5c5a5c')
    for q in range(26): wx = x0 + 126 + q * 36.5; A.line(wx, y0 + 40, wx + 14, y0 + 132, '#6d8b9a', 5, .45)
    for q in range(5):
        cx = (240, 470, 740, 1010, 1240)[q]
        for d in (-26, 26): A.c.drawCircle(cx + d, y1 - 2, 17, A.P('#2a2a2c'))
    A.rect(x0 + 330, y0 - 18, 200, 20, '#b9b6ac'); A.rect(x0 + 700, y0 - 18, 180, 20, '#b9b6ac'); A.poly([(720, y0 - 16), (770, y0 - 66), (700, y0 - 112)], '#4a4a4c', 1, w=6, close=False); A.line(0, 256, 1500, 262, '#4a4a4c', 3.5)
    A.line(0, 634, 1500, 634, '#6a625c', 6); A.line(0, 652, 1500, 652, '#6a625c', 6)
    # the rain garden before it: a shallow bed that holds water, irises, rushes, stones, a kerb with gaps
    A.poly([(0, 690), (1500, 690), (1500, 1060), (0, 1060)], '#9c8f6c'); A.curve([(40, 800), (260, 742), (700, 730), (1150, 742), (1440, 800), (1400, 930), (1000, 985), (420, 985), (90, 920)], '#6f8f55', 1, close=True)
    A.curve([(300, 860), (520, 812), (840, 808), (1090, 836), (1130, 890), (860, 930), (520, 926), (320, 900)], '#7db4cc', 1, close=True)
    for i in range(9): a = R.uniform(340, 1000); A.line(a, R.uniform(836, 910), a + R.uniform(40, 120), R.uniform(836, 910) * 0 + 830 + i * 9, '#e6f1f0', 5, .55)
    for i in range(12): A.rect(i * 128 - 10, 676, 108, 24, '#ddd5c4'); A.rect(i * 128 - 10, 694, 108, 8, '#8d8472', .7)
    for i in range(330):
        t_ = R.uniform(0, 6.28); cx, cy = 720 + 640 * math.cos(t_) * R.uniform(.72, 1.02), 866 + 124 * math.sin(t_) * R.uniform(.72, 1.02); h = R.uniform(50, 150) * (.7 + .5 * (cy - 740) / 250); l = R.normal(0, .18) * h
        A.curve([(cx, cy), (cx + l * .4, cy - h * .6), (cx + l, cy - h)], R.choice(['#4f7a45', '#7fa04e', '#3f6a4a', '#a8b45c', '#c9b05e']), 1, w=R.uniform(4, 8))
        if i % 9 == 0: A.c.drawOval(skia.Rect.MakeXYWH(cx + l - 15, cy - h - 16, 30, 24), A.P(R.choice(['#5b62b4', '#e6c233', '#7a52a4']))); A.c.drawOval(skia.Rect.MakeXYWH(cx + l - 6, cy - h - 12, 12, 26), A.P('#f3e6a8'))
        if i % 13 == 0: A.line(cx + l, cy - h, cx + l, cy - h - 34, '#6a4428', 14)
    for i in range(26): t_ = R.uniform(0, 6.28); a, b, z = 720 + 430 * math.cos(t_), 868 + 70 * math.sin(t_), R.uniform(12, 30); A.c.drawOval(skia.Rect.MakeXYWH(a, b, z * 1.6, z), A.P(R.choice(['#b9b2a4', '#8f8b84', '#d8cfbc'])))
    A.c.restore(); A.save('tram.png')


# ------------------------------------------------------------------ the table: six""")
s=s.replace("letters, men, wood)","letters, men, notes, tram, wood)")
open(p,'w').write(s)

p='make/land.py';s=open(p).read()
s=s.replace("(-14, 184), (-70, 190), (-180, 180), (-420, 230)], 3000)","(-14, 184), (-70, 190), (-130, 214), (-176, 300), (-214, 450), (-270, 800)], 3000)")
s=s.replace("def dike_dist(x, y):",'''def shore(x, y):
    """metres of foreland left before the open flats, which lie to the north-west: negative where the sea is"""
    e = np.interp(y, [0, 25, 60, 110, 200, 300, 450, 800, 1500], [-34, -36, -52, -86, -168, -214, -250, -306, -420])
    return x - e - 5 * vnoise(y * .06, x * .02, 77) - 2.2 * vnoise(y * .22, x * .05, 78)


def dike_dist(x, y):''')
s=s.replace("    on_dike = smooth(9.9, 9.0, dd)\n","    on_dike = smooth(9.9, 9.0, dd)\n    sh = shore(x, y); z = z * smooth(-6, 3, sh) - 1.7 * smooth(2.5, -5, sh)\n")
s=s.replace("bank=np.maximum(bank, sb), dd=dd)","bank=np.maximum(np.maximum(bank, sb), smooth(3, -.5, sh)), dd=dd, shore=sh)")
open(p,'w').write(s)

p='make/scene.py';s=open(p).read()
s=s.replace("GAUGE_AT = (2.75, 19.0)","GAUGE_AT = (1.86, 18.6)").replace("x, y = p['x'] - .34, p['y'] + .10","x, y = p['x'] + .33, p['y'] + .10")
s=s.replace("a = p['turn'] - .9 if i else .35","fallen += 1; a = (.16, -.12, .34)[fallen % 3]").replace("    for i, p in enumerate(P):\n        x, y = p['x'], p['y']","    fallen = -1\n    for i, p in enumerate(P):\n        x, y = p['x'], p['y']")
s=s.replace("[[-200, 5, -.95], [200, 5, -.95], [200, 175, -.95], [-200, 175, -.95]]","[[-3000, 5, -.95], [120, 5, -.95], [120, 172, -.95], [-3000, 172, -.95]]")
s=s.replace("m, 'water')\n\n","m, 'water')\n    mesh('sea', [[-6000, 172, -.95], [-120, 172, -.95], [-150, 4000, -.95], [-6000, 4000, -.95]], [[0, 1, 2, 3]], m, 'water')\n\n",1)
s=s.replace("nu, nv = int(1100 * dens), int(1300 * dens)","nu, nv = int(1100 * dens * max(1, view['w'] / 700)), int(1300 * dens)")
s=s.replace("behind = smooth(-1, 1, Y - np.interp(X,","behind = smooth(-1, 1, X + 150 + .0 * Y) * smooth(-1, 1, Y - np.interp(X,") if False else s
# the table of the wide picture stands a little farther off
s=s.replace("return np.array([u * c - v * s, .80 + u * s + v * c, TABLE_Z + h])","return np.array([u * c - v * s, NEAR + u * s + v * c, TABLE_Z + h])").replace("YAW = math.radians(-3.5)\n","YAW = math.radians(-3.5)\nNEAR = .80\n")
a=s.index("    desk=dict(");b=s.index("\n\ndef build_table")
s=s[:a]+"""    desk=dict(folder=((.02, .345), .09), laptop=((.60, .50), -.20), photo=((.90, .20), -.16), letters=((-.80, .56), .24), bridge=((-.62, .30), .13), card=((-.30, .635), .10), thermos=(-.29, .715), notes=((.315, .30), -.07), tram=((-.335, .33), -.06), table=(-1.08, 1.7)))
"""+s[b:]
s=s.replace("    # laptop\n","""    # one of the forms looks out from under the cover
    (du, dv) = (.016, .036); q_ = at(du, dv)
    sheet('form', (.210, .297), q_, a - .085, A('form.png'), 'folder', lift=h - .0005, seed=31)
    # laptop
""",1)
s=s.replace("    # a pebble holds them","""    if 'notes' in L: (p, a) = L['notes']; sheet('notes', (.29, .205), p, a, A('notes.png'), 'bridge', lift=.010, bend=.006, seed=40)
    if 'tram' in L: (p, a) = L['tram']; sheet('tram', (.25, .177), p, a, A('tram.png'), 'photo', lift=.002, bend=.004, curl=.010, seed=44)
    (p, a) = L['letters']
    # a pebble holds them""")
s=s.replace("    for (u, v, a, c, l) in ((.105, .335, 2.45, '#d8a41e', .165), (.128, .315, 2.25, '#b8402c', .13)):","    ox, oy = L['folder'][0][0] + .045, L['folder'][0][1] - .235\n    for (u, v, a, c, l) in ((.105 + ox, .335 + oy, 2.45, '#d8a41e', .165), (.128 + ox, .315 + oy, 2.25, '#b8402c', .13)):")
s=s.replace("def build(which, skip=()):\n","def build(which, skip=()):\n    global NEAR, TOWN_AT\n    if which == 'desk': NEAR = 1.04; TOWN_AT = (262., 470.)\n")
s=s.replace("(520, 9, 2.6), (-20, y, 1.9)","(720, 9, 2.6), (245, y, 1.9)").replace("(520, 3, .35), (-20, y, 3.3)","(720, 3, .35), (245, y, 3.3)")
open(p,'w').write(s)
p='make/nora.py';s=open(p).read()
s=s.replace("'desk': (-.98, 4.0)","'desk': (-1.75, 4.6)")
open(p,'w').write(s)
p='make/pegs.py';s=open(p).read()
s=s.replace("(226, 536), (243, 551), (214, 556)","(228, 524), (222, 538), (232, 553)").replace("'desk': []}\nNEAR","'desk': []}\nNEAR")
open(p,'w').write(s)
p='make/paint.py';s=open(p).read()
s=s.replace("(8, 284, 212, 26, 5)","(8, 350, 224, 23, 5)").replace("(12, 232, 222, 29, 4), (9, 256, 200, 29, 0)","(12, 230, 222, 29, 4), (9, 258, 199, 29, 0)")
open(p,'w').write(s)
