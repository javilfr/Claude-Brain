"""The pocket card, near.  python card.py <px> <out> [desk] [piece,piece|ground]"""
from views import *
import views
HEAD=('Find your hand, go across','to the dealer’s card.')
SAMPLE=('Hard 16 against a 10','The worst hand at the table: eight cards in thirteen break it, and a 10 makes 17 or more 77 times in 100. Save half.','16: stand against 2 to 6, surrender to 9, 10 and ace, hit 7 and 8.')
W0=100.  # the card's true width in mm: a postcard's, made for the pocket
FORM={'phone':dict(size=(390,844),x=8,y=62,w=374,h=567,L=dict(x0=47,cw=32.2,rh=16.25,z=11.2,y=28,head=14.5,gap=12.4,small=8.8,title=11.5,tx=11,ty=20,sub=8.6,key=9.2,keyy=12.5,ksp=9)),
      'desk':dict(size=(1440,900),x=262,y=18,w=676,h=820,L=dict(x0=84,cw=57.6,rh=23.3,z=16.5,y=46,head=23,gap=19.5,small=13,title=19,tx=20,ty=34,sub=14,key=13.2,keyy=21,ksp=11,one=True))}
LINES={'phone':dict(head=(20,652,350,19,800,CREAM,False,1),text=(20,673,350,16,500,CREAM,False,3),rule=(20,736,350,15,500,GOLD,True,2),deal=(20,783,200,15,700,CREAM,False,1),next=(374,805,200,15,600,CREAM,False,1)),
       'desk':dict(head=(984,276,420,32,800,CREAM,False,1),text=(984,316,410,22,500,CREAM,False,5),rule=(984,470,410,20,500,GOLD,True,3),deal=(984,566,300,21,700,CREAM,False,1),next=(1412,812,300,19,600,CREAM,False,1))}
SAY_={'head':SAMPLE[0],'text':SAMPLE[1],'rule':SAMPLE[2],'deal':'Deal me this one','next':NEXT['card']}
def scene(px,form='phone',parts=None,words=True):
    t.reset(); on=lambda n:parts is None or n in parts; G=FORM[form]; s=G['w']/W0; E=Eye(*G['size'],90,900*s,900); E.put(px); w=Words(E); ph=form=='phone'
    def printing(c):
        if ph: w(c,HEAD[0],17.2,117,25,800); w(c,HEAD[1],17.2,117,46,800)
        else:
            for i,q in enumerate(('Find your hand,','go across to the','dealer’s card.')): w(c,q,46,982,88+i*54,900,track=-.4)
    x0,v1=E.at(-12,-12); x1,v0=E.at(G['size'][0]+12,G['size'][1]+12); c=flat.Cloth(x0,x1,v0,v1,px=17 if ph else 12); t.cloth(c,c.make(printing))
    a,cells=pocket(G['w'],G['h'],G['L'],5.4 if ph else 3.6); t.mat('pocket',tex=t.img('pocket',a),rough=.85,spec=.12); t.paper('pocket',a,W0,G['h']/s,*E.at(G['x']+G['w']/2,G['y']+G['h']/2),0,r=2.8,bend=.35,rough=.42)
    json.dump({k:[round(q,2) for q in (v[0]+G['x'],v[1]+G['y'],v[2],v[3])] for k,v in cells.items()},open(ROOT+'/try/cells-%s.json'%form,'w')); print('grid',G['y']+G['L']['y'],G['y']+G['L']['end'],G['x']+G['L']['x0']+10*G['L']['cw'])
    if ph: pencil(*E.at(34,828),-1.2); reg('back','rest',back(E,56,29))
    else:
        pencil(*E.at(1000,672),-4.5,length=92); pencil(*E.at(1064,734),2.2,colour='#b3221f',lead='#c0221c',length=88); reg('back','rest',back(E,96,50,152,65))
        pile([25]*3+[100]*2,*E.at(112,330),seed=5,turn=12); pile([5]*4,*E.at(58,596),seed=8,turn=-20); pile([25,25],*E.at(126,772),seed=11,turn=30)
    light(.62 if ph else .86,0 if ph else 12,14 if ph else 6,warm=1.12); return E
def marks(form,name,px):
    """tick, ring, here: drawn flat on the square of hard 16 against a 10"""
    G=FORM[form]; cells=json.load(open(ROOT+'/try/cells-%s.json'%form)); x,y,w,h=cells['h16:10']; W_,H_=G['size']; a,sf,c=canvas(int(W_*px),int(H_*px)); c.scale(px,px); u=h/16.25; r=np.random.default_rng(4)
    from world import curve
    def stroke(pts,wd,col,al,n=3):
        for k in range(n):
            q=curve(np.array(pts)+r.normal(0,.16*u,(len(pts),2)),9); [c.drawLine(*map(float,q[i]),*map(float,q[i+1]),P(col,al*float(r.uniform(.72,1)),wd*(.75+.5*i/len(q))*float(r.uniform(.8,1.1)),cap=True)) for i in range(len(q)-1)]
    if name=='tick': 
        p=[(x+w-7.8*u,y+h*.26),(x+w-5.6*u,y+h*.52),(x+w-3.*u,y+h*.16),(x+w+1.6*u,y-.2*h)]; stroke(p,3.*u,'#fbf5e6',.30,1); stroke(p,1.5*u,'#20202a',.62)
    if name=='ring':
        q=[(x+w/2+(w/2+4.2*u+.9*u*math.sin(3*i/22+1))*math.cos(-2.2+i*2*math.pi/22),y+h/2+(h/2+3.9*u+.7*u*math.cos(i/5))*math.sin(-2.2+i*2*math.pi/22)) for i in range(25)]; stroke(q,3.4*u,'#fff6e2',.42,1); stroke(q,1.75*u,'#b30d1d',.62)
    if name=='here':
        R=lambda g:skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x-g*u,y-g*u,x+w+g*u,y+h+g*u),2.6*u,2.6*u)
        c.save(); c.translate(1.2*u,1.7*u); c.drawRRect(R(1.4),P('#0a0f24',.5,3.2*u,1.3*u)); c.restore(); c.drawRRect(R(1.4),P('#6d4a17',1,3.3*u)); c.drawRRect(R(1.5),P('#d9a441',1,2.4*u)); c.drawRRect(R(1.9),P('#ffe7a6',.9,.7*u))
    sf.flushAndSubmit(); return straight(a)
FLAT=('here','tick','ring'); FIRST={'here':'rest','tick':None,'ring':None}; OVER={'here':4,'tick':2,'ring':3}
