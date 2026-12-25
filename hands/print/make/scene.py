"""Stones: Lej da Segl (Silsersee) with Piz da la Margna, an October afternoon.   scene.py phone|desk scale out.png"""
import sys,time
from things import *
from PIL import ImageFont,ImageDraw
FONT='/usr/share/fonts/X11/Type1/c0632bt_.pfb'
C={}
def got(name,kind,S,**k):
    key=(name,kind,S,tuple(sorted(k.items())))
    if key not in C: C[key]=thing(name,kind,S,**k)
    return C[key]
def tone_cut(tone,levels,S,along=(1,0),amp=.35,gap=3.,length=60.,least=3.,facet=.3,smooth=.4,wave=0.,seed=3):
    """a made tone (0 dark..1 light) -> blocks, for skies and water: levels = [(ink, below)]; strokes run `along`, bent by `wave` radians"""
    h,w=tone.shape; a=np.arctan2(along[1],along[0])+wave*cv2.resize(noise(h//8+1,w//8+1,16*S,seed),(w,h)); G=gouges(np.cos(a).astype(np.float32),np.sin(a).astype(np.float32),gap*S,length*S,seed)
    return {k:knife(tone+amp*G<b,least*S*S,facet*S,smooth*S) for k,b in levels}
def letters(p,text,size,x,y,S,ink=None,font=FONT,jitter=0.,facet=.0,seed=5,centre=False):
    """words cut out of the plates (bare paper) or printed in `ink`; every letter by itself, with facets and a slight tilt; y = baseline; gives the width"""
    r=np.random.default_rng(seed); q=4; f=ImageFont.truetype(font,int(size*S*q)); 
    if centre: x-=f.getlength(text)/S/q/2
    m=np.zeros((p.h,p.w),np.float32); cx=x
    for i,ch in enumerate(text):
        adv=(f.getlength(text[:i+1])-f.getlength(text[:i]))/S/q
        if ch!=' ':
            im=Image.new('L',(int(f.getlength(ch)+size*S*q*.6),int(size*S*q*1.7))); ImageDraw.Draw(im).text((size*S*q*.3,size*S*q*1.2),ch,font=f,fill=255,anchor='ls')
            if jitter: im=im.rotate(r.normal(0,jitter),resample=Image.BICUBIC)
            b=(np.asarray(im)>127).astype(np.uint8); cs,_=cv2.findContours(b,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=np.zeros_like(b)
            cv2.fillPoly(o,[cv2.approxPolyDP(c,facet*S*q,True) for c in cs],255); o=cv2.resize(o,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA).astype(np.float32)/255
            u,v=int((cx-size*.3)*S),int((y-size*1.2)*S); H,W=o.shape; a,b0=max(u,0),max(v,0); a1,b1=min(p.w,u+W),min(p.h,v+H)
            m[b0:b1,a:a1]=np.maximum(m[b0:b1,a:a1],o[b0-v:b1-v,a-u:a1-u])
        cx+=adv
    for k in ORDER: p.P[k]*=1-m
    if ink: p.P[ink]=np.maximum(p.P[ink],m)
    return cx-x
def ground(name,w,h,S,y0,horizon,size,flat=.62,at=(0,0)):
    """a photograph of stones seen from above, laid down as a beach: rows y0..y0+h (points), stones `size` points per photo pixel at the lowest row"""
    a=cut_photo(name); d=np.arange(int(h*S))/S+y0-horizon; k=size/d[-1]; sx=1/(k*d); sy=np.cumsum(1/(k*d*flat))/S
    X=(np.arange(int(w*S))/S-w/2)[None]*sx[:,None]+a.shape[1]/2+at[0]; Y=np.repeat((sy[-1]-sy)[:,None]*-1,int(w*S),1)+a.shape[0]+at[1]
    H,W=a.shape[:2]; tri=lambda v,n:np.abs((v+n)%(2*n)-n).clip(0,n-1)      # beyond the photograph: mirrored
    return cv2.remap(a,tri(X,W).astype(np.float32),tri(Y,H).astype(np.float32),cv2.INTER_AREA)
def cut_photo(n): return cv2.cvtColor(cv2.imread(f'{R}/ph/{n}.jpg'),cv2.COLOR_BGR2RGB)
def ring(p,x,y,w,S,ink=None,thick=1.7,seed=0):
    """one ring on the water: an ellipse of tapered cuts, bare paper"""
    h=w*.2; H,W=int((h+8)*S),int((w+8)*S); v,u=np.mgrid[:H,:W].astype(np.float32); u=(u-W/2)/(w*S/2); v=(v-H/2)/(h*S/2); a=np.arctan2(v,u); r=np.hypot(u,v)
    t=thick/(w/2)*(1.2+1.2*np.sin(a))*(1+.6*np.sin(3*a+seed))+.012; m=(np.abs(r-1)*np.hypot(np.cos(a),np.sin(a)*.35)<np.maximum(t*.6,0)).astype(np.float32)
    m=knife(m,.5*S*S,.15*S,.2*S); p.lay({ink:m} if ink else {},m,x-W/S/2,y-H/S/2,rim=0)

DOTS=dict(goos=[(0,.206,.158,.017,None),(0,.206,.158,.0095,'night')])      # the eye: place and radius as parts of the thing
def scene(L,S):
    W,H,hz=L['w'],L['h'],L['horizon']; p=Press(W,H,S); w,h=p.w,p.h; say=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
    yy=(np.arange(h)/S)[:,None]*np.ones((1,w)); xx=(np.arange(w)/S)[None]*np.ones((h,1))
    # sky: blue above, opened by long gouges towards the mountains
    n=int((hz+4)*S); a,b=L['sky']; t=((yy[:n]-a)/(b-a)).astype(np.float32)+.10*noise(n,w,70*S,2)
    sky=tone_cut(t,[('blue',.5)],S,amp=.42,gap=3.4,length=90,wave=.10,least=4); sky['night']=tone_cut((yy[:n]/L['zenith']).astype(np.float32),[('night',.16)],S,amp=.42,gap=3.0,length=80,wave=.08,least=3,seed=8)['night']; sky['pale']=np.ones((n,w),np.float32)
    def far(q,dy=0):
        for nm,kd,x,y,wd,k in L['far']: b,e=got(nm,kd,S,width=wd,**k); q.lay(b,e,x,y,rim=.7)
        for nm,kd,x,base,ht,k in L['shore']:
            b,e=got(nm,kd,S,height=ht,**k); q.lay(b,e,x,(base if not (dy and base>hz+4) else hz+2)-e.shape[0]/S,rim=.25 if nm=='hut' else .55)
    p.lay(sky,np.ones((n,w),np.float32),0,0,rim=0); far(p); say('above the water')
    x0,x1=L['bank']; gb=gouges(np.ones((n,w),np.float32),np.zeros((n,w),np.float32),1.6*S,9*S,33); top=hz-3.2-2.2*np.clip((xx[:n]-x0)/40,0,1)+1.6*noise(8,w,15*S,31)[:1]
    ln=knife(((yy[:n]>top)&(yy[:n]<hz+1.5)&(xx[:n]>x0)&(xx[:n]<x1)).astype(np.float32),S*S,.2*S,.3*S); bk={'gold':ln,'red':ln*(gb>.1),'night':ln*((gb>.55)|(yy[:n]>hz-.2))}
    glim=knife((np.abs(yy-(hz+1.6+.5*noise(8,w,40*S,34)[:1]))<.28+.5*noise(8,w,9*S,32)[:1]).astype(np.float32),.6*S*S,.15*S,.2*S)
    p.lay(bk,ln,0,0,rim=.3)
    # what the water gives back: the same blocks upside down, drawn out by ripples and slit by the water
    m=Press(W,hz,S); m.lay({k:v[:m.h] for k,v in sky.items()},np.ones((m.h,w),np.float32),0,0,rim=0); far(m,1); m.lay({k:v[:m.h] for k,v in bk.items()},ln[:m.h],0,0,rim=0)
    d=(np.arange(h-int(hz*S))/S)[:,None]; hh=len(d); X=np.arange(w,dtype=np.float32)[None]; r=noise(hh,8,2.2*S,8)[:,:1]*1.0
    amp=(.4+d*.035)*S; sx=(X+r*amp+amp*1.2*cv2.resize(noise(hh//2+2,w//24+2,2*S,9),(w,hh))).astype(np.float32); sy=np.repeat((m.h-2-d*S/L.get('drawn',.9)).astype(np.float32),w,1)
    ref={k:cv2.remap(m.P[k],sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for k in ORDER}
    bare=1-np.max([ref[k] for k in ORDER],0); ref['pale']=np.maximum(ref['pale'],bare); ref['blue']*=1
    G=gouges(np.ones((hh,w),np.float32),np.zeros((hh,w),np.float32),2.1*S,34*S,11); deep=np.clip(d/L['mirror'],0,1.6)
    slit=(G>1.08-.85*deep).astype(np.float32); ref={k:v*(1-slit) for k,v in ref.items()}; ref['blue']=np.maximum(ref['blue'],slit)
    ref={k:knife(v,1.6*S*S,.25*S,.35*S) if v.any() else v for k,v in ref.items()}
    p.lay(ref,np.ones((hh,w),np.float32),0,hz,rim=0)
    front=[q for q in L['shore'] if q[3]>hz+8]; p.lay({},glim,0,0,rim=0)
    for nm,kd,x,base,ht,k in front: b,e=got(nm,kd,S,height=ht,**k); p.lay(b,e,x,base-e.shape[0]/S,rim=.25)
    say('water')
    # shallow water and beach: one ground of stones, cut twice
    sh=L['shoreline'](xx[0]); y0=L['ground']; gh=H-y0; g=ground('mixed_wide',W,gh,S,y0,L.get('ground_horizon',hz),L['stone_size'],at=L.get('ground_at',(0,0))); full=np.ones(g.shape[:2],np.float32); yg=yy[-g.shape[0]:]; below=(yg-sh[None]).astype(np.float32)
    beach,_=block_cut(g,full,K['beach']['kinds'],S,**{k:v for k,v in K['beach'].items() if k!='kinds'})
    under,_=block_cut(g,full,K['under']['kinds'],S,**{k:v for k,v in K['under'].items() if k!='kinds'}); say('stones')
    depth=np.clip(-below/L['shallow'],0,1.3); G=gouges(np.ones_like(depth),.12*noise(*depth.shape,40*S,6),2.6*S,44*S,12)
    see=knife((depth+.42*G<.62),3*S*S,.3*S,.4*S); p.lay({k:v*see for k,v in under.items()},see,0,y0,rim=0)
    glint=knife((G>.93-.25*np.exp(-((depth-.35)/.3)**2)),1.2*S*S,.2*S,.3*S)*(below<-4); p.lay({'pale':glint},glint,0,y0,rim=0)
    land=knife(below+1.2*noise(*below.shape,14*S,7)>0,20*S*S,.5*S,.6*S); wet=knife((below/16+.5*G<.55),2*S*S,.25*S,.35*S)*land
    foam=cv2.dilate(land,np.ones((int(2.0*S)|1,1),np.uint8)); p.lay({},foam,0,y0,rim=0)
    for k in beach: beach[k]=beach[k]*land
    beach['stone']=np.maximum(beach.get('stone',0*land),wet); p.lay(beach,land,0,y0,rim=0)
    for i,(x,y,wd) in enumerate(L['rings']): ring(p,x,y,wd,S,seed=i); ring(p,x,y,wd*.5,S,seed=i+2) if wd>22 else None
    say('beach')
    for nm,kd,x,y,wd,k in L['near']:
        b,e=got(nm,kd,S,width=wd,**k); hw=e.shape[0]/S
        if nm.startswith('st_') or nm=='woman':      # shadow on the ground, cut in strokes, sun from the left
            hh_,ww=e.shape; pad=int((.5*wd if nm!='woman' else hw*.95)*S); Q=cv2.copyMakeBorder(e,pad,pad,pad,pad,cv2.BORDER_CONSTANT)
            if nm=='woman': A=np.float32([[1,.62,-.62*(pad+hh_)],[0,-.24,(pad+hh_)*1.24-3*S]])      # she stands: laid out on the ground, turned over
            else: A=np.float32([[1,0,-.045*ww],[0,.9,.1*(pad+hh_)+.085*hh_]])
            Q=cv2.warpAffine(Q,A,(Q.shape[1],Q.shape[0])); g0=gouges(np.ones_like(Q),np.zeros_like(Q),1.8*S,18*S,9); Q=knife(cv2.GaussianBlur(Q,(0,0),1.6*S)+.33*g0>.5,1.5*S*S,.3*S,.35*S); p.lay({'night':Q,'stone':Q},Q,x-pad/S,y-pad/S,rim=0)
        p.lay(b,e,x,y,rim=.9)
        for kk,u0,v0,r0,ink in DOTS.get(nm,()):      # what the knife adds from memory
            q=np.zeros((int(12*S),)*2,np.float32); cv2.circle(q,(q.shape[0]//2,)*2,max(1,int(round(r0*wd*S))),1,-1); p.lay({ink:q} if ink else {},q,x+u0*wd-6,y+v0*hw-6,rim=0)
        if nm=='goos':       # it sits in the water: its colours below it, slit
            f={k:cv2.resize(v[::-1],(v.shape[1],int(v.shape[0]*.8))) for k,v in b.items()}; q=next(iter(f.values())); G2=gouges(np.ones_like(q),np.zeros_like(q),2*S,26*S,5)
            v=np.linspace(0,1,q.shape[0])[:,None]; s=knife(cv2.resize(e[::-1],(q.shape[1],q.shape[0]))*(G2>-.55+1.5*v),1*S*S,.2*S,.3*S); p.lay({k:a*s for k,a in f.items()},s,x,y+hw-1.2,rim=0)
    for nm,kd,x,y,wd,k in L['front']: b,e=got(nm,kd,S,width=wd,**k); p.lay(b,e,x,y,rim=.8)
    for a in L['words']: letters(p,S=S,**a)
    say('laid'); return p
K['beach']=dict(kinds=[((140,100,92),[('gold',.30),('stone',.36),('night',.05)]),((105,125,128),[('pale',.62),('stone',.36),('night',.05)]),((165,160,155),[('stone',.32),('night',.05)])],amp=.10,gap=1.6,length=8,least=1.6,facet=.25,calm=1.2,smooth=.4)
K['under']=dict(kinds=[(None,[('pale',9),('green',.52),('blue',.20)])],amp=.14,gap=1.8,length=12,least=1.8,facet=.3,calm=1.1,smooth=.45,along=(1,0),pull=.4)
PHONE=dict(w=390,h=844,horizon=430,zenith=66,sky=(190,440),mirror=150,ground=560,stone_size=.36,shallow=95,bank=(188,392),
 shoreline=lambda x:652+66/(1+np.exp(-(x-190)/60))+3*np.sin(x/23)+2*np.sin(x/9.5),
 far=[('cloudL','cloud',202,206,262,{}),('cloudA','cloud',-84,262,170,{}),('mt2','mt2',-14,226,440,{'squash':1.08}),('chaste','chaste',-70,356,268,{'squash':1.12})],
 shore=[('t_spruceA','dark',182,434,124,{}),('t_birch','birch',228,434,92,{}),('t_arveA','dark',283,434,72,{}),('t_spruceA','dark',312,434,92,{'flip':True}),('t_larchE','larch',344,435,128,{}),('hut','hut',216,450,72,{})],
 near=[('woman','woman',16,508,118,{}),('goos','goos',258,560,104,{}),('st_red','st_red',10,752,124,{}),('st_slate','st_slate',139,768,118,{'turn':-76}),('st_serp_r','st_serp',258,750,122,{'turn':14})],
 front=[('twig2','twig',274,196,156,{'flip':True,'turn':8})],rings=[(188,560,46),(240,531,32),(284,509,22),(318,493,14)],
 words=[dict(text='Stones',size=100,x=195,y=132,centre=True,jitter=.7,facet=.8),dict(text='Flick one low and flat.',size=21,x=195,y=167,centre=True,facet=.1)])
if __name__=='__main__':
    T0=time.time(); which,S,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    im=scene(dict(phone=PHONE)[which] if which=='phone' else __import__('desk').DESK,S).pull(); Image.fromarray(im).save(out); print('seconds',round(time.time()-T0,1),im.shape)
