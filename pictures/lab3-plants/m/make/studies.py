"""Three small ones: there, from above, in the hand."""
import sys, os
sys.path.insert(0, os.environ['LOOK'] + '/hands')
import numpy as np, cv2
from crayon import *
from people import figure
W, H = 390, 844
INK = ['#f7cd46', '#cf2a80', '#8dd0e6', '#2a62b0', '#dc9670', '#2b2742']
def pot(s, x, y, w, c='#c8693c', soil='#5b3a2c', k=.9):
    h = w * k
    s.shadow([[x-w*.4,y],[x+w*.4,y],[x-w*.5,y-w*.35],[x-w*1.2,y-w*.35]], 3, .6)
    s.area([[x-w/2,y-h],[x+w/2,y-h],[x+w*.36,y],[x-w*.36,y]], c, along=88, round=4)
    s.area(oval(x, y-h, w/2, w*.16), tone(c,.3)); s.area(oval(x, y-h, w*.42, w*.12), soil)
def blob(s, pts, c, r=9, n=220, seed=1, cols=None):
    g = np.random.default_rng(seed); p = np.float32(pts); a, b = p.min(0), p.max(0)
    q = g.uniform(a, b, (n, 2)); q = q[inside(q, p)]; cs = cols or [c, tone(c, .3), tone(c, -.3)]
    s.area(p, tone(c, -.35), rough=.3, soft=2)
    s.strokes([(oval(u, v, g.uniform(.5, 1)*r, g.uniform(.4, .8)*r, 7, g.uniform(0, 180)), None, cs[g.integers(len(cs))]) for u, v in q])
def aloe(s, x, y, h, c='#7fae8c'):
    for a in (-160,-20,-145,-38,-125,-55,-105,-75,-90): 
        d = np.radians(a); L = h*(.75+.25*abs(np.sin(d)))
        s.line([[x,y],[x+np.cos(d)*L*.5,y+np.sin(d)*L*.62],[x+np.cos(d)*L*.8,y+np.sin(d)*L]], h*.13, tone(c, (a%3-1)*.2), .5)
BC = ['#c2307f','#d94f9b','#a3236f','#5a7a46']
def there():
    s = Sheet(W, H, px=1, seed=4, inks=INK, light=(-1, -.6))
    s.sky(0, 420, '#6fb4d6', '#f6e3c4')
    s.area([[0,400],[150,400],[150,470],[0,520]], '#f3ead9'); s.area([[0,372],[80,360],[150,380],[150,402],[0,402]], '#86a3b5')
    s.wall([[120,170],[300,170],[300,560],[120,560]], 'plaster', '#f7eedd'); s.wall([[300,170],[390,90],[390,690],[300,560]], 'plaster', '#e6dcd0')
    s.area([[0,640],[120,560],[300,560],[390,690],[390,844],[0,844]], '#cf7a4e', along=0)
    blob(s, [[105,140],[330,130],[345,300],[290,330],[270,470],[200,420],[125,480]], '#b52a78', 9, 600, cols=BC)
    s.area([[330,260],[378,240],[378,650],[330,592]], '#24443f'); blob(s, [[335,300],[374,300],[374,560],[335,540]], '#3f8a55', 12, 60)
    s.line([[0,470],[120,440]], 4, '#26343f'); s.strokes([([[x,470-x*.25],[x,620-x*.4]], 1.5, '#26343f', None) for x in range(4,120,11)])
    blob(s, [[140,380],[230,380],[230,480],[140,480]], '#4d8a3f', 9, 120); pot(s, 185, 590, 74); s.area(oval(214,470,8,10), '#f4c81c')
    aloe(s, 300, 650, 80); pot(s, 300, 690, 60, soil='#d9bd95')
    s.person(figure('water', 90, 720, 230, clothes={'shirt':'#e0b13c','jeans':'#3f5f86'}, hair='bun', flip=False))
    s.words('Not the Caper', 'Federo', 52, 195, 90, '#23324f', 'center'); s.words('Four are thirsty. Start with the aloe.', ('Josefin Sans',600), 16, 195, 118, '#23324f', 'center')
    return s.pull()
def above():
    s = Sheet(W, H, px=1, seed=5, inks=INK, light=(1, -.6))
    s.sky(0, 90, '#5fb0d8', '#f6ead2'); s.area([[0,90],[120,70],[260,92],[390,76],[390,190],[0,190]], '#8fae9d')
    s.strokes([(box(x, 120+(x*7)%40, 22, 16), None, '#fbf3e2') for x in range(0,390,17)])
    s.area([[-10,552],[100,354],[331,354],[390,552]], '#cf7a4e', along=0)
    s.wall([[100,168],[331,168],[331,354],[100,354]], 'plaster', '#fbf3e2')
    s.area(box(232,232,74,124), '#23443f'); blob(s, [[236,240],[302,240],[302,330],[236,330]], '#3f8a55', 11, 70)
    blob(s, [[-5,190],[60,130],[150,140],[210,172],[150,200],[110,240],[100,345],[40,440],[-5,470]], '#b52a78', 8, 700, cols=BC)
    s.area([[170,354],[322,354],[326,372],[164,372]], '#f1e2c8')
    aloe(s, 208, 345, 48); pot(s, 208, 367, 32, soil='#dcc19a')
    blob(s, [[95,290],[140,265],[185,290],[182,365],[100,370]], '#4d8a3f', 8, 140); pot(s, 138, 455, 58, soil='#dcc19a'); s.line([[138,415],[138,350]], 4, '#6b5138'); s.area(oval(176,352,6,8), '#f4c81c')
    pot(s, 252, 452, 34, soil='#7c3e28')
    s.line([[322,365],[322,170]], 5, '#7d9db0'); blob(s, [[312,200],[332,190],[334,350],[314,350]], '#4b8c4a', 6, 80)
    s.person(figure('reach', 356, 400, 118, flip=True, things=False, clothes={'shirt':'#e8b93a','jeans':'#3f5f86'}, hair='bun'))
    for a in range(-150,-20,14): d=np.radians(a); s.line([[40,490],[40+np.cos(d)*70,490+np.sin(d)*130]], 7, '#4f8f62', 2)
    pot(s, 40, 520, 56)
    s.wall([[0,552],[390,552],[390,844],[0,844]], 'plaster', '#fbf1dd'); s.line([[0,552],[390,552]], 7, '#e5cfaa')
    s.line([[70,474],[390,474]], 3.5, '#26343f'); s.strokes([([[x,474],[x,550]], 1.4, '#26343f', None) for x in range(72,390,12)])
    blob(s, [[165,425],[205,425],[205,455],[165,455]], '#a9b7a6', 5, 60); pot(s, 185, 476, 28); blob(s, [[318,420],[356,420],[356,455],[318,455]], '#d8301f', 6, 60, cols=['#d8301f','#4d8a3f','#ee5540']); pot(s, 337, 476, 28)
    s.words('Not the Caper', 'Federo', 54, 18, 622, '#1f4f8f'); s.words('Four are thirsty. Start with the aloe.', ('Josefin Sans',600), 15, 20, 648, '#1f4f8f')
    g = np.random.default_rng(3)
    s.strokes([([[318,662],[318+a*.5,650+b*.4],[318+a,670+b]], 1.6, '#6d5138', .4) for a, b in g.uniform((-60,-30),(66,90),(40,2))])
    return s.pull()
def hand():
    s = Sheet(W, H, px=1, seed=6, inks=INK, light=(1, -.6))
    s.wall(box(0,0,W,520), 'plaster', '#fbf1dd'); s.area([[0,500],[390,470],[390,844],[0,844]], '#cf7a4e', along=0)
    s.area([[0,250],[60,250],[60,500],[0,505]], '#23443f'); blob(s, [[300,120],[390,90],[390,380],[330,330]], '#b52a78', 11, 200, cols=BC)
    s.area(oval(195,765,130,30), '#b85c34'); aloe(s, 195, 540, 215); pot(s, 195, 760, 220, soil='#dcc19a')
    s.area([[250,230],[390,190],[390,330],[290,350]], '#8fb0bf', along=80); s.line([[262,300],[215,420],[180,440]], 15, '#8fb0bf'); s.area(oval(178,446,20,12,turn=30), '#6f94a6')
    s.line([[270,235],[320,160],[390,170]], 9, '#6f94a6'); s.line([[390,120],[345,165],[318,180]], 34, '#c98b62', 22)
    s.strokes([([[172+i*3,450],[180+i*4,540]], 1, '#7fb6d0', None) for i in range(-4,5)])
    s.words('Not the Caper', 'Federo', 52, 20, 96, '#1f4f8f'); s.words('Four are thirsty. Start with the aloe.', ('Josefin Sans',600), 15, 22, 122, '#1f4f8f')
    return s.pull()
if __name__ == '__main__':
    a = [np.asarray(f()) for f in (there, above, hand)]
    a = [(q*255).astype('uint8') if q.dtype != np.uint8 else q for q in a]
    g = np.full((H, 14, 3), 255, 'uint8')
    from PIL import Image; Image.fromarray(np.hstack([a[0], g, a[1], g, a[2]])).save(sys.argv[1], quality=92)
