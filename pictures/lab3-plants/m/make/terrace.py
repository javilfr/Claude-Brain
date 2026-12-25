"""Not the Caper, the first screen: the terrace as the redstart sees it from the air to the south, a December noon.
LOOK=<kit> python3 terrace.py out.png [px]"""
from plants import *
from people import figure
W, HH = 390, 844
YH, HC, FO, D0, CX, EC = 84, 4.5, 567.3, 5.4545, 250, 2.5
def K(N): return FO/(D0+N)
def P(E, N, z=0): k = K(N); return F([CX+(E-EC)*k, YH+(HC-z)*k])
def quad(*q): return F([P(*a) for a in q])
def cast(o, E, N, k, x, y, dE=0., dN=1.6):
    """the shadow of an outline standing at E, N: over the floor, then up the house wall"""
    e, z = (F(o)[:, 0]-x)/k, np.maximum(0, (y-F(o)[:, 1])/k); n = N+dN*z; q = []
    for a, b, c in zip(e, z, n): q.append(P(E+a+dE*b, c) if c <= 4 else P(E+a+dE*(4-N)/dN, 4, b-(4-N)/dN))
    return F(q)

def far(s):
    s.sky(0, 100, '#4fa9d6', '#fbe9cc', along=-8)
    s.area(curve([[-5,92],[60,80],[150,86],[215,74],[262,82],[318,70],[362,80],[395,76],[395,130],[-5,130]], 5), '#9dbfd0', along=6, rough=.07)
    s.area(curve([[-5,108],[120,98],[205,102],[290,92],[395,100],[395,175],[-5,175]], 5), '#a9c29a', along=4, rough=.12)
    r = R(4); L = []
    for _ in range(170):                                           # olive groves, in rows
        x, y = r.uniform(150, 392), r.uniform(106, 160); L.append((oval(x, y, 1.0+(y-100)*.03, .8+(y-100)*.02, 8), None, tone('#7f9d74', r.uniform(-.25, .2))))
    s.strokes(L)
def cube(x, y, w, h, r, near=1.):
    """one white house seen from above: front, side, roof"""
    d = w*.34; c = tone('#fdf3e0', -.04*r.random()); rf = r.choice(['#dba07c', '#cf8560', '#e6bd9c', '#f0dcc4'])
    L = [(F([[x,y-h],[x+w,y-h],[x+w,y],[x,y]]), None, c), (F([[x,y-h],[x-d,y-h-d*.55],[x-d,y-d*.55],[x,y]]), None, '#b9bfd6'), (F([[x,y-h],[x+w,y-h],[x+w-d,y-h-d*.55],[x-d,y-h-d*.55]]), None, rf)]
    n = max(1, int(w/(5*near)))
    if near > 1.4:                                                 # near enough for tiles, a door, a parapet, a line of washing
        if r.random() < .68:
            c2 = r.choice(['#cf7f58', '#d99068', '#c4744f'])
            L += [(F([[x-1,y-h+1],[x+w+1,y-h+1],[x+w-d+1,y-h-d*.55-1],[x-d-1,y-h-d*.55-1]]), None, c2)]
            L += [([[x+i,y-h+1],[x+i-d,y-h-d*.55-1]], .75, tone(c2, r.choice([-.4, .35, -.25])), .5) for i in np.arange(1, w, 2.0)]+[([[x-1,y-h+1.3],[x+w+1,y-h+1.3]], .8, '#7c4a4c')]
        else:
            L += [(F([[x+1.5-d*.1,y-h-1],[x+w-1.5-d*.1,y-h-1],[x+w-d*.9,y-h-d*.5],[x-d*.9+1,y-h-d*.5]]), None, '#a9654a'), (F([[x-d*.5,y-h-d*.2],[x-d*.5+w*.3,y-h-d*.2],[x-d*.5+w*.3,y-h-d*.2-h*.3],[x-d*.5,y-h-d*.2-h*.3]]), None, '#fffaf0')]
        L += [(box(x, y-1.8, w, 1.8), None, r.choice(['#8fb7cf', '#e3bd8c', '#c9b6a6'])), (box(x+w*r.uniform(.42,.5), y-h*.40, w*.14, h*.40), None, r.choice(['#3f7d86', '#8a5a44', '#4a6a94']))]
        for i in (.16, .74):
            a, b, c3 = x+w*i, y-h*.74, w*.13; L += [(box(a-.6, b-.6, c3+1.2, h*.24+1.2), None, '#e8cfae'), (box(a, b, c3, h*.24), None, '#51708e'), ([[a+c3/2,b],[a+c3/2,b+h*.24]], .35, '#f4ead8'), ([[a-.8,b+h*.27],[a+c3+.8,b+h*.27]], .7, '#b9a6b4')]
        return L
    for i in range(n):
        if r.random() < .8: a = x+w*(i+.5)/n; L.append((box(a-.55*near, y-h*.68, 1.1*near, 1.9*near), None, r.choice(['#5b7690', '#6a5a70', '#4d8291'])))
    return L
def town(s, seed=7):
    r = R(seed); A = []
    for _ in range(52):                                            # the village on its ridge
        x = r.uniform(222, 392); y = 118+abs(x-318)*.09+r.uniform(-6, 20); A.append((y, x, r.uniform(7, 13), r.uniform(5, 8.5), .8))
    L = []
    for y, x, w, h, n in sorted(A): L += cube(x, y, w, h, r, n)
    L += [(box(312, 96, 8, 20), None, '#fdf3e0'), (box(309.5, 96, 2.5, 20), None, '#b9bfd6'), (F([[309,96],[321,96],[316,89]]), None, '#cf8560'), (box(314.6, 100, 2.6, 4), None, '#5b7690')]
    s.strokes(L); L = []
    s.area(box(326, 160, 70, 220), '#9fb584', rough=.2)
    for y, h in ((176,13),(196,17),(222,20),(250,22),(282,26),(318,28),(356,30)):   # nearer, down the slope, east of the house
        x = 340-r.uniform(0, 12)
        while x < 400:
            w = h*r.uniform(.85, 1.35)
            if r.random() < .82: L += cube(x, y+r.uniform(-4, 4), w, h*r.uniform(.75, 1.05), r, 1+h/22)
            else: L += [(oval(x+w*.3+r.normal(0,3), y-h*.3+r.normal(0,3), h*.22, h*.24, 9), None, tone('#6f9663', r.uniform(-.3,.3))) for _ in range(7)]
            x += w+h*r.uniform(.25, .55)
    s.strokes(L)
    s.area(box(326, 150, 70, 240), '#fbeedb', strength=.24, rough=.03)

def floor(s):
    s.area(quad((0,0),(4.45,0),(4.45,4),(0,4)), '#e6b892', rough=.06); r = R(12); L = []; t = .30
    n = noise(20, 20, 5, 3, 2)
    for i in range(15):
        for j in range(14):
            a, b = i*t+.012, j*t*.96+.012
            if b > 4: continue
            q = quad((a,b),(a+t-.024,b),(a+t-.024,min(4,b+t*.96-.024)),(a,min(4,b+t*.96-.024)))
            L.append((q, None, tone('#d98459', float(np.clip(n[i,j]*.16+r.normal(0,.085), -.3, .3)))))
    s.strokes(L)
    s.area(quad((0,0),(4.45,0),(4.45,4),(0,4)), '#d98459', along=0, rough=.5, strength=.16, over=False)

def house(s):
    top, foot = P(0,4,3.05)[1], P(0,4)[1]; x0, x1 = 60, P(3.85,4)[0]
    o = box(x0, top, x1-x0, foot-top); lime(s, o, seed=3)
    s.area(box(x0, foot-13, x1-x0, 13), '#8fb7cf', along=2, rough=.12); s.line([[x0,foot-13],[x1,foot-13]], .5, '#5d86a5')
    s.area(box(x0, top, x1-x0, 7), '#a9a3c0', over=True, strength=.55, soft=1.2)
    r = R(2); L = [(box(x0, top-4, x1-x0+4, 4), None, '#f3e3cb')]
    for x in np.arange(x0, x1+4, 6.2):                             # the edge of the roof: one curved tile beside the other
        c = tone('#cf7a52', r.uniform(-.2, .3)); L += [(F([[x,top-9],[x+5.8,top-9],[x+5.8,top-3],[x,top-3]]), None, tone(c, -.35)), (np.concatenate([oval(x+2.9, top-3, 2.9, 3.4, 16)[8:], [[x+5.8,top-3]]]), None, c), (oval(x+2.9, top-2.4, 1.7, 1.8, 10), None, '#5a2c38')]
        L.append(([[x+3.8, top-9],[x+3.8, top-5]], .7, tone(c, .4)))
    s.strokes(L)

def door(s, x=233, w=74):
    y1 = P(0,4,.16)[1]; h = 2.2*60; y0 = y1-h
    s.area(box(x-4, y0-4, w+8, h+4), '#f0dfc6'); s.area(box(x, y0, w, h), lambda X, Y: mix('#20353f', '#4a5350', np.clip((Y-y0)/h, 0, 1)), rough=.1)
    s.area([[x,y1],[x+w,y1],[x+w,y1-17],[x,y1-17]], '#8f6a52', along=0); s.area([[x+w*.35,y1],[x+w*.98,y1],[x+w*.7,y1-17],[x+w*.25,y1-17]], '#d9a578', rough=.1)
    monstera(s, x+w*.47, y1-7, 60)
    c = '#2f7f86'                                                  # two glazed leaves, the right one open towards us
    s.strokes([([[x+1.2,y0],[x+1.2,y1]], 3, c), ([[x,y0+1.2],[x+w,y0+1.2]], 3, c), ([[x+w-1.2,y0],[x+w-1.2,y1]], 3, c), ([[x-1,y1],[x+w,y1]], 1.6, '#c9875f')])
    e = x+w; o = F([[e,y0-1],[e+13,y0+3],[e+13,y1+9],[e,y1]]); s.area(o, c, along=88, edge=.5); s.area([[e+3,y0+5],[e+10.5,y0+8],[e+10.5,y1-3],[e+3,y1-8]], lambda X, Y: mix('#d3ecec', '#7fb3bd', np.clip((Y-y0)/h, 0, 1)), along=-60)
    s.line([[e+3,y0+h*.37],[e+10.5,y0+h*.40]], 1.4, c, smooth=False); s.line([[e+4.2,y0+h*.53],[e+4.2,y0+h*.58]], 1.4, '#e8c25a')

def step(s, a=1.15, b=3.62):
    s.area(quad((a,3.45,.16),(b,3.45,.16),(b,4,.16),(a,4,.16)), '#f6e4c8', along=0, rough=.08); s.area(quad((a,3.45),(b,3.45),(b,3.45,.16),(a,3.45,.16)), '#d3b8ac', along=0, rough=.1)
    r = R(5); L = []                                              # its riser: small painted tiles
    for i, e in enumerate(np.arange(a+.01, b-.1, .155)):
        q = quad((e,3.45,.01),(e+.145,3.45,.01),(e+.145,3.45,.145),(e,3.45,.145)); m = q.mean(0); L += [(q, None, '#fbf4e4'), (oval(*m, 2.9, 2.9, 4), None, ('#3f7fb4', '#e0a93c')[i%2]), (oval(*m, 1.2, 1.2, 8), None, '#fbf4e4')]
    s.strokes(L); s.line([P(a,3.45,.16), P(b,3.45,.16)], 1.0, '#c9875f')

def rail(s, x0=73, x1=392):
    yt, yb = P(0,0,.75)[1], P(0,0)[1]; c = '#22424e'
    s.strokes([([[x,yt],[x,yb]], 1.5, c) for x in np.arange(x0+9, x1, 13.2)]+[([[x+1,yt],[x+1,yb]], .35, '#7fa4ac') for x in np.arange(x0+9, x1, 13.2)])
    s.strokes([([[x0,yb-7],[x1,yb-7]], 1.8, c), ([[x0,yt+10],[x1,yt+10]], 1.4, c), ([[x0,yt],[x1,yt]], 3.6, c), ([[x0,yt-.9],[x1,yt-.9]], .8, '#8fb4ba'), ([[x0,yt-5],[x0,yb]], 4, c), (oval(x0,yt-7,3.4,3.4,14), None, c)])
    L = []
    for x in np.arange(x0+9, x1-13, 26.4): L.append((oval(x+6.6, yt+5, 3.4, 3.4, 18), .9, c))
    s.strokes(L)

def chimney(s, x, y):
    """the neighbour's: whitewashed, a little roof of tiles over its smoke holes"""
    s.area([[x-17,y-78],[x-40,y-62],[x-40,y-20],[x-17,y-20]], '#b3a8cc', over=True, strength=.5, soft=1)
    lime(s, box(x-17,y-56,34,56), '#fffaf0', '#f3e6d2', seed=4); s.area(box(x-17,y-56,9,56), '#a9a6cc', over=True, strength=.5, soft=.5)
    s.area(box(x-20,y-59,40,5), '#f8ecd8', edge=.4); s.strokes([(box(x-14+i*10.2,y-68,7.4,9.5), None, '#5b4258') for i in range(3)]+[(box(x-17.5+i*10.2,y-69,3.6,11), None, '#fbf1de') for i in range(4)])
    s.strokes([(F([[x-23,y-69],[x+23,y-69],[x+11,y-83],[x-11,y-83]]), None, '#a8523c')]+[([[x-20+i*6.7,y-69.4],[x-9.5+i*3.2,y-82.5]], 5, tone('#d57f56', (-.2,.1,.25,0,.3,.15,.05)[i]), 2.6) for i in range(7)]+[(oval(x-20+i*6.7,y-69,1.6,1.5,10), None, '#5a2c38') for i in range(7)]+[([[x-11,y-83],[x+11,y-83]], 3.2, '#e09a70')])
    s.edge(box(x-17,y-56,34,56), .5, '#8a7a90')
def outside(s):
    y = P(0,0)[1]
    lime(s, [[-2,y+6],[392,y+6],[392,846],[-2,846]], '#fdf6e6', '#f0dfc6', seed=8, k=.9)
    r = R(6); L = []
    for x in np.arange(-6, 392, 28.5): L += [(F([[x,y-3],[x+27.6,y-3],[x+27.6,y+6],[x,y+6]]), None, tone('#d0794f', r.uniform(-.15,.2))), (F([[x,y-3],[x+27.6,y-3],[x+27.6,y-1],[x,y-1]]), None, '#eeb48c')]
    s.strokes(L); s.area(box(-2, y+6, 394, 5), '#9a93b8', over=True, strength=.6, soft=1)
    L = []                                                         # the neighbour's roof below
    for j in range(5):
        yy = 806+j*13
        for x in np.arange(-10+(j%2)*7, 400, 14.):
            c = tone(r.choice(['#d07a50','#c86e4a','#dd9468','#c98a62']), r.uniform(-.2,.2)); L += [(np.concatenate([oval(x+7, yy, 7, 7, 20)[10:], [[x+14,yy],[x+14,yy+16],[x,yy+16]]]), None, tone(c,-.45)), (np.concatenate([oval(x+8, yy, 5.4, 5.6, 20)[10:], [[x+13.2,yy],[x+13.2,yy+16],[x+2.8,yy+16]]]), None, c), ([[x+10,yy-3],[x+10,yy+9]], 1.4, tone(c,.45), .3)]
    s.area([[-2,800],[392,800],[392,846],[-2,846]], '#6d3a48'); s.strokes(L); chimney(s, 74, 822)

def draw(px=1, seed=5):
    s = Sheet(W, HH, px=px, seed=seed, inks=INK, light=(.5, -.86))
    far(s); town(s); floor(s); house(s); step(s)
    # west wall and its shade, then what the sun throws
    wl = quad((0,0),(0,4),(0,4,3.3),(0,0,3.3)); lime(s, wl, '#f4e6d6', '#dccbd0', seed=5)
    s.area([P(0,1),P(0,4),P(.45,4),P(.38,2.6),P(.5,1)], '#7a3a52', over=True, strength=.55, soft=1.5)
    door(s)
    lx, ly = P(1.0,1.75); lk = K(1.75); g = R(3); blobs = []
    for _ in range(150):                                           # the lemon tree's shade, dappled, on step and wall
        a, d = g.uniform(0, 360), math.sqrt(g.random()); q = u(a)*d; blobs.append(cast(oval(lx+q[0]*.50*lk, ly-(1.42+q[1]*.48)*lk, .075*lk, .05*lk, 9, g.uniform(0,180)), 1.0, 1.75, lk, lx, ly))
    s.area(blobs, '#9a92c0', over=True, strength=.55, soft=.4)
    s.area(cast([[lx-24,ly],[lx+24,ly],[lx+26,ly-42],[lx-26,ly-42]], 1.0, 1.75, lk, lx, ly), '#6b2f3c', over=True, strength=.7, soft=.8)
    s.area(quad((.22,2.0),(.86,2.0),(.86,2.62),(.22,2.62)), '#c9b29c'); s.area(quad((.27,2.06),(.81,2.06),(.81,2.56),(.27,2.56)), '#8a5a44'); s.area(quad((.33,2.11),(.77,2.11),(.77,2.51),(.33,2.51)), '#ecd6ae', rough=.2, length=2)
    b = P(.52,2.32); s.strokes([([b, b+F(v)], .8, '#8a5a44', .2) for v in ((12,3),(-11,5),(4,9),(9,-6))])
    size = lambda x, y: 3.5+1.9*np.clip((110-x)/110, 0, 1)
    bougainvillea(s, curve([[-8,150],[24,120],[62,106],[104,118],[140,132],[176,146],[214,160],[226,176],[204,190],[172,196],[150,214],[128,236],[118,268],[104,300],[96,330],[70,352],[44,372],[16,396],[-8,410]], 4),
        [(10,160,30),(46,136,28),(86,136,26),(122,150,22),(160,164,20),(196,172,16),(22,208,32),(66,186,30),(104,190,24),(138,196,18),(8,262,30),(48,242,30),(88,238,26),(112,230,16),(20,312,30),(60,296,28),(92,284,18),(8,366,26),(42,342,24),(74,326,20)],
        trunk=[([b, b+F([3,-22]), b+F([-5,-48]), b+F([2,-90])], 9, 5), ([b+F([1,-14]), b+F([-16,-44]), b+F([-30,-84])], 6, 3), ([b+F([2,-10]), b+F([14,-36]), b+F([10,-80])], 4.5, 2.5)], size=size,
        sprays=[([[196,168],[226,164],[244,176],[250,196]], 3), ([[120,240],[136,252],[142,272]], 3), ([[52,112],[70,92],[96,88]], 3.1), ([[100,304],[112,322],[114,342]], 2.8), ([[160,146],[182,130],[206,132]], 2.9)])
    r = R(8); L = []                                               # bracts it has let fall
    for _ in range(46): p = P(abs(r.normal(.55,.5)), r.uniform(1.3,3.7)); L += [(q[0], None, q[2]) for q in bracts(*p, 2.0, BG[r.integers(1,4)], r)[:2]]
    s.strokes(L)
    passion(s, 324, P(0,3.8)[1], 170, 62)
    aloe(s, 214, P(0,3.72,.16)[1], 78); s.area([oval(214+a,b,5,3,9,c) for a,b,c in ((-26,316,20),(-18,326,60),(-12,340,10),(-24,336,120),(-14,352,30))], '#7f86b8', over=True, strength=.45, soft=.5)
    can(s, 244, P(0,2.28)[1], 88)
    # east railing, the person at the vine
    q = [P(4.3,n) for n in np.linspace(1.2,4,12)]; q2 = [P(4.3,n,.85) for n in np.linspace(1.2,4,12)]
    s.strokes([([a,b_], 1.1, '#22424e') for a, b_ in zip(q, q2)]+[(q2, 2.4, '#22424e', 1.8), ([a-F([0,5]) for a in q], 1.2, '#22424e')])
    px_, py = 350, P(0,2.95)[1]
    s.area(cast([[px_-14,py],[px_+14,py],[px_+12,py-104],[px_-14,py-104]], 3.97, 2.95, 67, px_, py), '#6b2f3c', over=True, strength=.6, soft=1)
    s.person(figure('reach', px_, py, 118, flip=True, things=False, clothes={'shirt': '#f0b93a', 'jeans': '#3f6a98', 'hat': '#f0d9a0'}, hair='bun', light=(.5,-.86)))
    hx, hy = px_-18, 241                                           # the shoot in the hand
    s.strokes([(curve([[325,262],[328,250],[hx,hy],[hx+3,hy-13],[hx+1,hy-24]], 6), 1.1, '#5f7a3c', .5)]+[z for a, b, w in ((hx+3,hy-13,-20),(hx+2,hy-19,200),(hx+1,hy-24,-80)) for j in (-1.6,1.6,-.8,.8,0) for z in leaf(a, b, 8-abs(j), 2.6, w+j*40, '#4a8a45', fold=.25)])
    lemon(s, lx, ly, lk)
    ex, ey = P(3.36,2.05); s.area(cast(box(ex-15,ey-28,30,28), 3.36,2.05, K(2.05), ex, ey), '#6b2f3c', over=True, strength=.6, soft=.8); pot(s, ex, ey, 36, 32, .6, state='empty', saucer=False, seed=9, salt=1.4)
    outside(s)
    s.area(quad((-.2,-.02),(.80,-.02),(.80,-.02,.34),(-.2,-.02,.34)), '#fbf0dc', along=80, rough=.06); s.area(quad((-.2,-.02,.34),(.80,-.02,.34),(.80,.6,.34),(-.2,.6,.34)), '#dd9468', along=0, edge=.4)
    rail(s); strelitzia(s, 34, P(0,.28,.34)[1], 100)
    yr = P(0,0,.75)[1]
    lavender(s, 190, yr+17, 112); ring(s, 190, yr, 33); geranium(s, 338, yr+17, 112); ring(s, 338, yr, 33)
    redstart(s, 266, yr-1.6, 17)
    s.words('Not the Caper', 'Federo', 55, 17, 621, '#1f4f8f', width=340); s.words('Four are thirsty. Start with the aloe.', ('Josefin Sans', 600), 16, 19, 649.5, '#1f4f8f')
    caper(s, 358, 672, 108, crack=[[371,564],[366,590],[371,612],[362,640],[358,672],[364,700],[357,728]])
    return s
if __name__ == '__main__':
    draw(float(sys.argv[2]) if len(sys.argv) > 2 else 1).save(sys.argv[1])
