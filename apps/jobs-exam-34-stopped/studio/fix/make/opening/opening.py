"""The first screen. python3 opening.py <phone|desk> [night] [--px n] [--pieces] [--only a,b] [--out folder]
The ground is printed once; each piece is printed on that same ground and lifted off it; the whole picture is ground and pieces laid together."""
import sys, os, copy; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from beach import *
A=sys.argv[1:]; FORM=A[0] if A and A[0] in ('phone','desk') else 'phone'; NIGHT='night' in A
opt=lambda n,d: A[A.index(n)+1] if n in A else d
PX=float(opt('--px','2')); PX=int(PX) if PX==int(PX) else PX; OUT=opt('--out','/tmp/nora/fix'); ONLY=opt('--only','').split(',') if '--only' in A else None
FONT='Josefin Sans'; J=lambda w:(FONT,w); INK='#33203f'; CREAM='#ffeecb'
if FORM=='phone':
    V=dict(w=390,h=844,u=1,name=(195,90,57),line=(195,117),
        C1=(216,462,131),C2=(70,246,66),C3=(320,214,66),
        tide=[(-30,392),(12,424),(38,478),(74,522),(128,540),(152,562),(132,590),(104,616),(98,680),(108,734),(134,776),(158,812),(178,860)],
        lines=(66,196),still=[(195,94,210,52)],
        nora=((168,668),(.05,-1)),foot=(150,601),lean=(1,-.17),lantern=(233,690),lk=.92,long=.86,rake=((345,487),(410,592)),
        sheet=(321,666),plan=(288,798),gull=(78,790,-34),birds=[(46,446,-100),(62,484,-58),(94,520,-130)],
        trail=[(322,276),(286,316),(236,326),(188,306),(150,276),(132,256)],trail2=[(96,304),(112,330),(150,344)],
        wrack=[(bladderwrack,(344,372,-140,1.25,3)),(mussel,(336,402,20,.9)),(razor,(365,392,62,.95)),(cockle,(352,410,10,.95)),(mussel,(104,404,-28,.9)),(cockle,(372,346,-30,.85)),(mussel,(238,744,-40,.95)),(razor,(196,768,-20,.9))])
else:
    from desk import V
V['state']=opt('--state','form'); u=V['u']; w,h=V['w'],V['h']; PO=PX; PX=PX*u; LAMP=V['lantern']; C1,C2,C3=V['C1'],V['C2'],V['C3']
FINDS=dict(water=(lavender_flat,(-60,92,-112,1.0)),home=(flask,(-36,60,-90,1.45)),money=(rule,(17,60,0,1.0)),ticket=(ticket,(72,48,-6,.95)))
STATES=dict(sheet=('form','sketch','letter','talk'))
BASE=[]
def world():
    if BASE:
        b=copy.copy(BASE[0]); [setattr(b,n,getattr(BASE[0],n).copy()) for n in ('g','o','m','extra','add','up')]; b.withies=[]; return b
    b=Beach(w,h,PX,lamp=(LAMP[0],LAMP[1],34,V.get('reach',300)) if NIGHT else None); b.tide(V['tide'],V.get('wet',34))
    big=[C1,C2,C3]; b.wind([(x,y,r+4) for x,y,r in big]+V['still']+V.get('calm',[])); b.tidelines(V['lines'],[(x,y,r+3) for x,y,r in big]+V.get('calm3',[]))
    BASE.append(b); return world()
def ground_pre(b):
    big=[C1,C2,C3]; tr=np.float32(curve(V['trail'],14)); a_=V.get('area')
    def area(x,y,r):
        if a_: return a_(x,y,r)
        if y>332 and not (x+r<92 and y<396): return False
        if np.interp(x,[0,20,60,120],[388,392,470,520])-r<y+6: return False
        return not (y-r<143)
    area.box=V.get('abox',(6,384,143,400)); trees=grove(b,area,big,tr,over_at=V.get('over_at',((8,112),(300,392))),seed=V.get('seed',12),gap=V.get('gap',4.2),sizes=V.get('sizes',(16.6,11,10.6,5.4,10.8)))
    print('trees',len(trees)); boots(b,V['trail'],start=8); boots(b,V['trail2'])
    for f,a in V['wrack']: f(b,None,*a)
    lantern(b,*LAMP,k=V.get('lk',1.),long=V.get('long',1.7))
def ground_post(b,s):
    withy_top(s,b)
    for f,a in V['wrack']: s.at(a[0],a[1]); f(b,s,*a)
    s.here=None; lantern_top(s,*LAMP,NIGHT,k=V.get('lk',1.))
def name_pre(b): x,y,z=V['name']; b.carve("Nora's search",J(700),z,x,y,align=V.get('align','middle'))
def name_post(b,s): x,y,z=V['name']; s.words("Nora's search",J(700),z,x,y,'#33203f' if not NIGHT else '#ffe3a8',V.get('align','middle'))
def first_pre(b):
    crown_big(b,*C1,11,True,up=62); r_=V['rake']; rake(b,*r_); rake_shade(b,*r_)
def find(n): f,(x,y,*a)=FINDS[n]; return (lambda b: f(b,None,C1[0]+x,C1[1]+y,*a)),(lambda b,s: (s.at(C1[0]+x+8,C1[1]+y),f(b,s,C1[0]+x,C1[1]+y,*a)))
def nora_pre(i): return lambda b: (nora(b,*V['nora'],stir=(0,1.1,-.8)[i]),nora_twig(b,None,V['foot'],(V['lean'][0],V['lean'][1]+(0,-.035,.03)[i])))
def nora_post(i): return lambda b,s: nora_twig(b,s,V['foot'],(V['lean'][0],V['lean'][1]+(0,-.035,.03)[i]))
def gull_(i): x,y,t=V['gull']; a=(x,y+(0,-1,1)[i],t,(.0,.55,-.45)[i]); return (lambda b: gull(b,None,*a)),(lambda b,s: gull(b,s,*a))
no=lambda b,s: None
PARTS={'name.there':(name_pre,name_post),'first.there':(first_pre,no),'second.there':(lambda b: crown_big(b,*C2,21),no),'third.there':(lambda b: crown_big(b,*C3,31),no)}
for n in FINDS: PARTS[n+'.yes']=find(n)
for st in STATES['sheet']: PARTS['sheet.'+st]=((lambda b: sheet_lay(b,*V['sheet'])),(lambda b,s,st=st: (s.at(V['sheet'][0]-30,V['sheet'][1]-20),sheet_draw(s,st,*V['sheet']))))
PARTS['all.there']=((lambda b: plan_lay(b,*V['plan'])),(lambda b,s: (s.at(V['plan'][0]-30,V['plan'][1]-20),plan_draw(s,*V['plan']))))
for i in range(3):
    e='' if i==0 else f'.{i+1}'; PARTS['nora.there'+e]=(nora_pre(i),nora_post(i)); PARTS['gull.flying'+e]=gull_(i)
    PARTS['birds.there'+e]=((lambda b,i=i: sanderlings(b,None,V['birds'],i)),(lambda b,s,i=i: sanderlings(b,s,V['birds'],i)))
OVER=['name','third','second','first','water','home','money','ticket','all','sheet','birds','nora','gull']
SHADE=np.float32(rgb('#2f4a82' if not NIGHT else '#0d1230'))
SX,SY=V['sheet'][0]-63,V['sheet'][1]-75
# name: x, baseline, size, weight, align, width of the box
WORDS=dict(line=(*V['line'],18,700,V.get('align','middle'),V.get('linew',358)))
WORDS.update({'first-town':(C1[0],C1[1]-10,44,700,'middle',204),'first-town-long':(C1[0],C1[1]-12,35,700,'middle',216),'first-day':(C1[0],C1[1]+15,22,700,'middle',190),
    'second-town':(C2[0],C2[1]+9,17.5,700,'middle',110),'second-day':(C2[0],C2[1]+27,16,600,'middle',104),'third-town':(C3[0],C3[1]+9,17.5,700,'middle',110),'third-day':(C3[0],C3[1]+27,16,600,'middle',104),
    'task':(SX+25,SY+33,16.5,600,'left',99)})
LEAD=1.09
TODAY={'line':'Lübeck first. It closes on Sunday.','first-town':'Lübeck','first-day':'by Sunday','second-town':'Hamburg','second-day':'by Monday','third-town':'Bremen','third-day':'by Tuesday','task':'Fill in the forms for Lübeck.'}
SAYS={'name':"Nora's search, drawn into the sand",'first':'the first thing for today, a tree raked into the sand, the tide already at its rim','second':'the second thing for today, a tree raked into the sand','third':'the third thing for today, a tree raked into the sand',
 'water':'a sprig of sea lavender: it is by the water','home':'a flask of tea: days at home','money':'a folding rule: the pay is long enough','ticket':'a rail ticket: there is a train','all':'a planting plan unrolled on the sand: the way to all 34',
 'sheet':'her clipboard with what is to be done next','birds':'three sanderlings running before the foam','nora':'Nora kneels on the sand and sets a young birch','gull':'a black-headed gull over the water'}
def set_words(im,say=TODAY):
    """the real text as the app sets it: the same font, plain"""
    k=im.width/w; d=ImageDraw.Draw(im)
    for n,(x,y,z,wt,al,wide) in WORDS.items():
        F=ImageFont.truetype(font(FONT,wt),round(z*k)); dark=not NIGHT or n.startswith('first') or n=='task'; rows=['']
        for q in say.get(n,'').split():
            if rows[-1] and F.getlength(rows[-1]+' '+q)>wide*k: rows.append(q)
            else: rows[-1]=(rows[-1]+' '+q).strip()
        for i,q in enumerate(rows): d.text((x*k,(y+i*z*LEAD)*k),q,fill=INK if dark else CREAM,font=F,anchor=('ms' if al=='middle' else 'ls'))
    return im
def note():
    """pieces/pieces.json, this form's part of it"""
    import json; p=OUT+'/pieces/pieces.json'; os.makedirs(OUT+'/pieces',exist_ok=True); o=json.load(open(p)) if os.path.exists(p) else {}
    o.setdefault('keep',{})[FORM]={'phone':[32,732],'desk':[50,836]}[FORM]; W=o.setdefault('words',{})
    for i,n in enumerate(OVER): o[n]={'says':SAYS[n],'over':i+1,'first':None if n=='water' else {'sheet':'form','gull':'flying'}.get(n,'yes' if n in FINDS else 'there')}
    for n,(x,y,z,wt,al,wide) in WORDS.items():
        e=W.setdefault(n,{'font':FONT,'weight':wt,'size':z,'lead':LEAD,'colour':INK,'night':INK if n.startswith('first') or n=='task' else CREAM,'align':'center' if al=='middle' else 'left'})
        left=x-wide/2 if al=='middle' else x; e[FORM]=[round(left*u,1),round((y-z*(LEAD/2+.25))*u,1),round(wide*u,1),round(z*u,2)]
    json.dump(o,open(p,'w'),ensure_ascii=False,indent=1)
def main():
    t0=time.time(); b=world(); ground_pre(b); pre_g,pre_e,wt=b.g.copy(),b.extra.copy(),list(b.withies)
    s0=Print(b,PX,NIGHT); b.paint(s0); s0.b=b; ground_post(b,s0); s0.here=None; C0,A0,cast0,o0,G=s0.C.copy(),s0.A.copy(),b.cast,b.o.copy(),s0.pull(); H_,W_=G.shape[:2]; print('ground',round(time.time()-t0,1),flush=True)
    os.makedirs(OUT+'/ground',exist_ok=True); tag=FORM+('-night' if NIGHT else ''); wr=lambda f,a: cv2.imwrite(f,a,[cv2.IMWRITE_PNG_COMPRESSION,4])
    wr(f'{OUT}/ground/{tag}.png',np.uint8(G[...,::-1]*255+.5))
    folder=f'{OUT}/pieces/{tag}'; os.makedirs(folder,exist_ok=True); absent=set(V.get('absent',('water',))); done={}
    names=[n for n in PARTS if ONLY is None or n.split('.')[0] in ONLY]
    if '--pieces' not in A: names=[n for n in names if len(n.split('.'))==2 and not (n.startswith('sheet') and n!='sheet.'+V.get('state','form'))]
    for n in names:
        b=world(); b.g=pre_g.copy(); b.extra=pre_e.copy(); PARTS[n][0](b)
        gr=np.abs(b.g-pre_g)*b.wash>.05; ch=gr|(b.o>0)|(np.abs(b.extra-pre_e)>.01); s=Print(b,PX,NIGHT); s.C[:]=C0
        probe=Print(b,PX,NIGHT); probe.C[:]=0; probe.at=lambda x,y: None; PARTS[n][1](b,probe); ch|=probe.A>.02          # how far the chalk reaches
        ys,xs=np.where(ch); top=float(np.where(b.up,0,b.o).max()); long_=0 if NIGHT else int((top/b.tan+4)*b.k); m=int(12*b.k)
        x0,y0,x1,y1=max(0,xs.min()-long_-m),max(0,ys.min()-m-long_//10),min(W_,xs.max()+m),min(H_,ys.max()+m+long_//10); W=np.s_[y0:y1,x0:x1]
        c=b.crop(x0,y0,x1,y1); c.paint(s); s.b=c; obj=c.o>0; a0=A0[W]
        s.C[W]=np.where((a0[...,None]>.02)&~obj[...,None],C0[W]*a0[...,None]+s.C[W]*(1-a0[...,None]),s.C[W]); s.A[:]=0                     # lantern, twigs and wrack stay above what is only drawn or thrown there
        PARTS[n][1](b,s); s.here=None; drawn=s.A[W]>.05; solid=(gr[W]|obj|drawn)&~((a0>.35)&~obj&~drawn)
        sh=np.clip(np.maximum(0,c.cast-cast0[W]),0,1)*(a0<.35); g=G[W]; P=s.pull((x0,y0,x1,y1)); a1=np.clip(cv2.GaussianBlur(cv2.dilate(np.float32(solid),np.ones((3,3),np.uint8)),(0,0),.55*PX)*1.25,0,1)
        # shade alone: a glaze of one blue, as thick as the print is darker there
        sm=lambda z: cv2.GaussianBlur(z,(0,0),2.2*PX); wgt=sm(np.clip(sh*4,0,1)*(~solid)); g_s,p_s=(sm(z*(np.clip(sh*4,0,1)*(~solid))[...,None])/np.maximum(wgt,.02)[...,None] for z in (g,P)); v=g_s-SHADE
        a2=np.clip(((g_s-p_s)*v).sum(-1)/np.maximum((v*v).sum(-1),.004),0,.97)*np.clip(sh*1.6,0,1)
        v1=g-SHADE; raw=np.clip(((g-P)*v1).sum(-1)/np.maximum((v1*v1).sum(-1),.01),0,.97)*np.clip(sh*4,0,1); a2=.72*raw+.28*a2
        al=a1+(1-a1)*a2; q=(P*a1[...,None]+SHADE*((1-a1)*a2)[...,None])/np.maximum(al,1e-4)[...,None]; al=np.where(al<.012,0,al)
        px4=np.dstack([np.clip(q,0,1)*255+.5,al*255+.5]).astype(np.uint8); done[n]=(W,px4)
        if '--pieces' in A: im=np.zeros((H_,W_,4),np.uint8); im[W]=px4[...,[2,1,0,3]]; wr(f'{folder}/{n}.png',im)
    im=Image.fromarray(np.uint8(np.clip(G,0,1)*255+.5)).convert('RGBA'); say=TODAY if '--long' not in A else {'line':'Nothing is due. Read the one from Ribe again.','first-town-long':'Copenhagen','first-day':'by 9 January','second-town':'Copenhagen','second-day':'by 9 January','third-town':'Rotterdam','third-day':'this week','task':'Ask Mette about Nordhavn Studio.'}
    for o in OVER:
        n={'sheet':'sheet.'+V.get('state','form')}.get(o) or next((k for k in done if k.split('.')[0]==o),None)
        n=n or next((q for q in PARTS if q.split('.')[0]==o),None)
        if (o in absent and '--long' not in A): continue
        if n not in done and ONLY and os.path.exists(f'{folder}/{n}.png'): im.alpha_composite(Image.open(f'{folder}/{n}.png').convert('RGBA')); continue   # printed before
        if n not in done: continue
        W,c=done[n]; im.alpha_composite(Image.fromarray(c),(W[1].start,W[0].start))
    im=im.convert('RGB'); set_words(im,say); im.save(f'{OUT}/{tag}.png',compress_level=4); print(tag,im.size,round(time.time()-t0,1),flush=True)
if __name__=='__main__': note() if '--note' in A else main()
