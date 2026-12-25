"""Nora's beach: Fanoe Bad, just after sunrise, seen straight down. 1 metre = 110 points.
One height map (points), one low winter sun. Called again for other views and for the night.
b = Beach(w, h, px, lamp=None or (x, y, height, reach))   the sand;  b.tide(edge) the sea;  b.groove(lines, width, depth), b.carve(text), b.press(shape) draw into it;  b.ripple()
crown_big(b, x, y, r, seed, first)   tree(b, x, y, r, kind, finish, seed)   prints(b, path)   nora(b, at, way, k)
what lies on it is called twice, f(b, None, ...) for its shade before b.paint(s), f(b, s, ...) for itself after:
lavender key rule ticket (the four finds), flask, clipboard, paper(s, state ...), roll, lantern, twig, wrack, mussel, razor, gull, sanderling
one call: b=Beach(390,844,1); tree(b,100,200,18,'oak','worth',3); s=Lit(390,844,px=1,inks=INKS); b.paint(s); s.save('t.png')"""
import sys, math, random, time
L='WORK/wt-lean3/kits/look/hands'
sys.path.insert(0,L)
import numpy as np, cv2, crayon
from world import curve, ribbon, font, noise, rgb, mix
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
oval, box = crayon.oval, crayon.box
INKS=['#f7c65c','#cf4f38','#9cc0de','#2f6296','#e9cfac','#2a2342']
RAMP={ # dark (shade, blue) .. light (sun)
 'sand': ['#5d74ad','#98a5cc','#d9bf9f','#edd8b8','#fcf3e1'],
 'wet':  ['#40589a','#7382b4','#bb9880','#d3b192','#f3d9ba'],
 'coat': ['#7a4a3a','#b5732c','#e09a22','#f7bd35','#ffe07a'],
 'hat':  ['#5a1f3a','#8f2a35','#c23c33','#df5a41','#f58a62'],
 'hair': ['#2e1c2c','#4a2a2c','#6f3f30','#96573a','#c47e4e'],
 'jeans':['#1d2450','#2a3a6c','#3a5488','#5577a8','#86a5c8'],
 'boot': ['#123038','#1c4a4e','#2a6a66','#46897c','#83b59c'],
 'sole': ['#173a44','#24564f','#3a7a62','#66a27c','#a8cfa0'],
 'glass':['#7a4a3a','#c2832f','#f2b63f','#ffd974','#fff3c4'],
 'skin': ['#7a4448','#b0705c','#dc9c78','#f0bb95','#ffdcb8'],
 'wood': ['#4a2c3a','#7a4a3c','#a86d44','#cf9458','#f0c283'],
 'iron': ['#262a4a','#3e466a','#61708c','#8fa0b0','#d3dce0'],
 'board':['#4c4468','#7c5a50','#a97a52','#c99a68','#e8c08a'],
 'paper':['#8a92bd','#b9bdd6','#ece4d4','#fbf3de','#fffbee'],
 'stone':['#3a3c62','#5d5d80','#84808f','#aba19c','#d8cbb8'],
}
class Beach:
    def __init__(s,w=390,h=844,px=1,seed=7,sun=(1,-.16),tan=.30,lamp=None):
        s.w,s.h,s.px,s.seed,s.tan,s.lamp=w,h,px,seed,tan,lamp
        s.k=max(2,px); s.W,s.H=w*s.k,h*s.k
        n=math.hypot(*sun); s.sun=(sun[0]/n,sun[1]/n)
        s.Y,s.X=np.mgrid[0:s.H,0:s.W].astype(np.float32)/s.k
        s.g=np.zeros((s.H,s.W),np.float32)      # what is drawn into the sand
        s.o=np.zeros((s.H,s.W),np.float32)      # what stands or lies on it: height
        s.m=np.full((s.H,s.W),'',dtype='<U5'); s.extra=np.zeros((s.H,s.W),np.float32); s.up=np.zeros((s.H,s.W),bool)
        s.add=np.zeros((s.H,s.W),np.float32)    # light painted on: seams, folds
        s.wash=np.ones((s.H,s.W),np.float32); s.rnd=random.Random(seed); s.edge=None
    KEPT={}
    def n(s,scale,seed,o=2):
        key=(s.W,s.H,s.seed,scale,seed,o)
        if key not in s.KEPT: s.KEPT[key]=cv2.resize(noise(s.H//2,s.W//2,scale*s.k/2,s.seed*31+seed,o),(s.W,s.H),interpolation=cv2.INTER_LINEAR)
        return s.KEPT[key]
    def win(s,pts,m):
        '''the window of the picture round these points, m points wider'''
        p=np.concatenate([np.float32(q).reshape(-1,2) for q in pts]); a=np.floor((p.min(0)-m)*s.k).astype(int); c=np.ceil((p.max(0)+m)*s.k).astype(int)
        return slice(max(0,a[1]),max(0,min(s.H,c[1]))),slice(max(0,a[0]),max(0,min(s.W,c[0])))
    # ---------- drawn into the sand
    def groove(s,lines,w,d,wob=.6,berm=.38):
        lines=[np.float32(p) for p in lines if len(p)>1]
        if not lines: return
        ys,xs=s.win(lines,5*w+2); h,l=ys.stop-ys.start,xs.stop-xs.start
        if h<2 or l<2: return
        im=np.full((h,l),255,np.uint8); o=np.float32([xs.start,ys.start])
        for p in lines: cv2.polylines(im,[np.int32(np.round((p*s.k-o)*16))],False,0,1,cv2.LINE_8,4)
        D=cv2.distanceTransform(im,cv2.DIST_L2,5)/s.k
        ww=w*(1+.18*s.n(9,int(w*7))[ys,xs]) if wob else w
        s.g[ys,xs]+=-d*np.exp(-1.25*(D/ww)**2)+berm*d*np.exp(-((D-1.75*ww)/(.62*ww))**2)
    def carve(s,text,fnt,size,x,y,d=4.2,align='middle',spread=1.0):
        F=ImageFont.truetype(font(*fnt),int(size*s.k)); im=Image.new('L',(s.W,s.H),0); l=F.getlength(text)
        ImageDraw.Draw(im).text((x*s.k-(l/2 if align=='middle' else l if align=='right' else 0),y*s.k),text,255,F,anchor='ls')
        a=np.asarray(im); a=np.uint8(a>110)
        D=cv2.distanceTransform(a,cv2.DIST_L2,5)/s.k; E=cv2.distanceTransform(1-a,cv2.DIST_L2,5)/s.k
        q=np.clip(D/(size*.035),0,1)
        s.g+=-d*(1-(1-q)**2)*spread+d*.36*np.exp(-((E-1.6)/1.5)**2)*(a==0); s.ink=np.maximum(getattr(s,'ink',0),cv2.GaussianBlur(np.float32(a),(0,0),.35*s.k))
        return l/s.k
    # ---------- the sea: edge = the foam line, from left to right / top to bottom, water at its left and below
    def tide(s,edge,last=34):
        e=np.float32(curve(edge,14)); s.edge=e
        poly=np.concatenate([e,[[e[-1,0],s.h+200],[-200,s.h+200],[-200,e[0,1]]]]).astype(np.float32)
        m=np.zeros((s.H,s.W),np.uint8); cv2.fillPoly(m,[np.int32(poly*s.k)],1)
        d=cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5); d/=s.k
        d+=1.5*s.n(13,5)+.7*s.n(4,6); s.d=cv2.GaussianBlur(d,(0,0),.5*s.k)            # >0 under water
        wet=s.d+last+9*s.n(60,9)+3*s.n(17,10); s.wet=wet
        s.wash=np.clip((-s.d+4)/20,0,1)*np.float32(.72)+.28*np.clip(-wet/8+.5,0,1)
        s.wash=np.maximum(s.wash,.0)+.10*(s.d>-4)*(s.d<40)
    # ---------- things with a height
    def solid(s,z,mat,where=None):
        """z: height picture (nan or <=0 where there is nothing) laid over what is there"""
        q=(z>s.o)&(z>0); s.o=np.where(q,z,s.o); s.m[q]=mat
    def capsules(s,P,mat,smooth=0,crease=0,seed=0,thrown=False):
        """P: (x0,y0,z0,r0,x1,y1,z1,r1) in points; smooth: they melt like cloth"""
        Z=None
        if thrown:
            im=np.zeros((s.H,s.W),np.uint8); c=1/s.tan
            for x0,y0,z0,r0,x1,y1,z1,r1 in P:
                hull=[]
                for i in range(9):
                    u=i/8; x,y,z,rr=(p_+(q_-p_)*u for p_,q_ in ((x0,x1),(y0,y1),(z0,z1),(r0,r1))); a=np.linspace(0,6.283,20)
                    if s.lamp:
                        X_,Y_,Z_=s.lamp[:3]; f=Z_/(Z_-z) if z<Z_*.88 else 9.; c0=np.stack([x+np.cos(a)*rr,y+np.sin(a)*rr],1); q=np.concatenate([[X_,Y_]+(c0-[X_,Y_])*f]+([c0] if z<30 else []))
                    else:
                        e_=np.cos(a)*rr*c*1.05; f_=np.sin(a)*rr
                        q=np.stack([x-s.sun[0]*(z*c)+s.sun[0]*e_-s.sun[1]*f_,y-s.sun[1]*(z*c)+s.sun[1]*e_+s.sun[0]*f_],1)
                    hull.append(q)
                for i in range(8): cv2.fillConvexPoly(im,cv2.convexHull(np.int32(np.concatenate(hull[i:i+2])*s.k*8)),255,cv2.LINE_AA,3)
            s.extra=np.maximum(s.extra,cv2.GaussianBlur(np.float32(im)/255,(0,0),.7*s.k))
        ys,xs=s.win([[(q[0],q[1]),(q[4],q[5])] for q in P],max(max(q[3],q[7]) for q in P)+4); X_,Y_=s.X[ys,xs],s.Y[ys,xs]
        if X_.size==0: return np.zeros((s.H,s.W),bool)
        for x0,y0,z0,r0,x1,y1,z1,r1 in P:
            dx,dy=x1-x0,y1-y0; l=dx*dx+dy*dy+1e-6
            t=np.clip(((X_-x0)*dx+(Y_-y0)*dy)/l,0,1); r=r0+(r1-r0)*t
            q=r*r-(X_-x0-t*dx)**2-(Y_-y0-t*dy)**2
            z=np.where(q>0,z0+(z1-z0)*t+np.sqrt(np.maximum(q,0)),-60.)
            Z=z if Z is None else (np.maximum(Z,z) if not smooth else np.where((Z>-50)&(z>-50),smooth*np.logaddexp(Z/smooth,z/smooth),np.maximum(Z,z)))
        if crease: Z=np.where(Z>-50,Z+crease*s.n(7,seed+40)[ys,xs],Z)
        full=np.full((s.H,s.W),-60.,np.float32); full[ys,xs]=Z; Z=full
        s.solid(Z.astype(np.float32),mat)
        if thrown: s.up|=Z>0
        return Z>0
    def slab(s,quad,h,mat,z=0):
        m=np.zeros((s.H,s.W),np.uint8); cv2.fillPoly(m,[np.int32(np.round(np.float32(quad)*s.k))],1)
        s.solid(np.where(m>0,h+z,0).astype(np.float32),mat)
    def seam(s,p,w=.7,dark=-.35,on=None):
        im=np.zeros((s.H,s.W),np.uint8); cv2.polylines(im,[np.int32(np.float32(p)*s.k*16)],False,255,max(1,int(round(w*s.k))),cv2.LINE_AA,4)
        q=np.float32(im)/255*dark
        if on is not None: q=q*np.isin(s.m,on)
        s.add+=q
    # ---------- shadows that no height throws: withies, geese, small finds
    def shade(s,shape,soft=.6,k=1.):
        im=np.zeros((s.H,s.W),np.uint8)
        for p in crayon.several(shape): cv2.fillPoly(im,[np.int32(np.float32(p)*s.k*16)],255,cv2.LINE_AA,4)
        s.extra=np.maximum(s.extra,cv2.GaussianBlur(np.float32(im)/255,(0,0),soft*s.k)*k)
    def way(s,x,y):
        '''where a shadow falls from this spot, and how long it is for one point of height'''
        if not s.lamp: return (-s.sun[0],-s.sun[1]),1/s.tan
        dx,dy=x-s.lamp[0],y-s.lamp[1]; D=math.hypot(dx,dy)+1e-6; return (dx/D,dy/D),min(2.6,D/s.lamp[2])
    # ---------- the light
    def ripple(s,still=(),wave=8.5,high=.42):
        '''small waves the wind left, across the wind, in patches; still: boxes where words stand'''
        u=(s.X*.34+s.Y*.94+7*s.n(70,61)+1.6*s.n(16,62))/wave; f=u-np.floor(u); v=np.where(f<.68,f/.68,(1-f)/.32)-.5
        m=np.clip(.35+1.1*s.n(80,63),0,1)
        if s.edge is not None: m*=np.clip(-s.wet/16,0,1)
        for x,y,w,h in still: m*=1-.85*np.exp(-np.maximum(0,np.maximum(np.maximum(x-s.X,s.X-x-w),np.maximum(y-s.Y,s.Y-y-h)))/9)
        busy=cv2.GaussianBlur(np.float32(np.abs(s.g)>.25),(0,0),6*s.k); m*=np.clip(1-3.2*busy,0,1)
        s.g+=high*v*m
    def press(s,shape,d=2.2,rim=1.6,wide=3.2):
        '''something heavy stands here: the sand gives way and rises round it'''
        P=[np.float32(p) for p in crayon.several(shape)]; ys,xs=s.win(P,4*wide); h,l=ys.stop-ys.start,xs.stop-xs.start
        if h<2 or l<2: return
        im=np.zeros((h,l),np.uint8)
        for p in P: cv2.fillPoly(im,[np.int32((p*s.k-[xs.start,ys.start])*16)],1,cv2.LINE_8,4)
        E=cv2.distanceTransform(1-im,cv2.DIST_L2,5)/s.k; I=cv2.distanceTransform(im,cv2.DIST_L2,5)/s.k
        s.g[ys,xs]+=np.where(im>0,-d*np.clip(I/1.6+.3,0,1),rim*np.exp(-((E-wide*.55)/(wide*.5))**2))
    # ---------- the light
    def light(s):
        """-> tone 0..1 of every spot under the low sun, and the cast shadow"""
        g=s.g*s.wash; o=s.o
        H=np.where(s.up,0,o)+np.where(o>0,0,g)
        q=2 if s.k>2 else 1; S=cv2.resize(H,(s.W//q,s.H//q),interpolation=cv2.INTER_AREA); kk=s.k/q
        top=np.full_like(S,-99.); n=int(300*kk)
        for i in range(1,n,1 if n<700 else 2):
            t=i/kk
            if S.max()-t*s.tan<-4: break
            M=np.float32([[1,0,-s.sun[0]*i],[0,1,-s.sun[1]*i]])
            np.maximum(top,cv2.warpAffine(S,M,(S.shape[1],S.shape[0]),flags=cv2.INTER_LINEAR,borderValue=0)-t*s.tan,out=top)
        e=cv2.resize(top-S,(s.W,s.H),interpolation=cv2.INTER_LINEAR)
        cast=np.clip(e/1.1,0,1); cast=np.maximum(cv2.GaussianBlur(cast,(0,0),.45*s.k)*(~s.up),s.extra*(~s.up)*(o<=0))
        if s.lamp:
            cast=np.maximum(0,s.extra*(~s.up)*(o<=0)); dx,dy=s.lamp[0]-s.X,s.lamp[1]-s.Y; D=np.sqrt(dx*dx+dy*dy)+6; sx,sy=dx/D,dy/D
        else: sx,sy=s.sun
        def lam(h,gain):
            gy,gx=np.gradient(cv2.GaussianBlur(h,(0,0),.42*s.k)); v=-(gx*sx+gy*sy)*s.k; return v*gain
        tone=np.where(o>0,.52+np.clip(lam(o,1.),-1.4,1.4)*.36,.63+np.clip(lam(g,1.),-1.3,1.3)*(.62 if s.lamp else .40))
        tone=np.where(o>0,tone,tone+np.clip(cv2.GaussianBlur(g,(0,0),.4*s.k),-3,0)*.125); return tone,cast
    def paint(s,sheet,tone=None,cast=None):
        if tone is None: tone,cast=s.light()
        t=tone+s.add; ground=s.o<=0
        t=np.where(ground,t+.035*s.n(70,1)+.016*s.n(11,2),t)
        t=np.clip(t,0,1); t=t if s.lamp else np.where(ground,np.minimum(t,1-.80*cast),t*(1-.55*cast))
        def ramp(name,v):
            c=np.float32([crayon.to_lab(rgb(q)) for q in RAMP[name]]); f=np.clip(v,0,1)*4
            f=np.floor(f)+np.clip((f-np.floor(f)-.5)*1.7+.5,0,1); f=np.clip(f,0,4); i=np.minimum(f.astype(int),3); u=(f-i)[...,None]
            return c[i]*(1-u)+c[i+1]*u
        C=ramp('sand',t)
        if s.edge is not None:
            w=np.clip(s.wet/7,0,1)[...,None]; C=C*(1-w)+ramp('wet',t)*w
            gl=np.clip((s.wet-6)/26,0,1)*np.clip(.55+.5*s.n(38,14),0,1)*(1-.75*cast)*.5              # the wet sand gives back the morning sky
            C=C*(1-gl[...,None])+crayon.to_lab(rgb('#f3d3bd'))*gl[...,None]
        frost=np.clip(.34+.55*s.n(64,21)+.20*s.n(6,22),0,1)*np.clip((s.h*.62-s.Y)/200,0,1)*(1-cast)
        if s.edge is not None: frost*=np.clip(-s.wet/12,0,1)
        frost*=.55; C=C*(1-frost[...,None])+crayon.to_lab(rgb('#fbf6ec'))*frost[...,None]
        if s.edge is not None: C=s.sea(C,t,cast*0 if s.lamp else cast)
        for name in np.unique(s.m[~ground]) if (~ground).any() else []:
            q=(s.m==name)&~ground; C[q]=ramp(name,t)[q]
        if hasattr(s,'ink'):
            a=(s.ink*(.0 if s.lamp else .93)*ground)[...,None]; C=C*(1-a)+(crayon.to_lab(rgb('#54305a'))*.8+C*.2)*a
        c=crayon.from_lab(C)
        if s.lamp: c=s.dark(c,cast)
        if s.k!=s.px: c=cv2.resize(c,(s.w*s.px,s.h*s.px),interpolation=cv2.INTER_AREA)
        sheet.area(box(0,0,s.w,s.h),np.clip(c,0,1),along=6,mark=.8,length=7,rough=.05)
    def dark(s,c,cast):
        '''the same things by the lantern on the sand, the full moon low in the west and the first blue in the sky'''
        a=np.power(np.clip(c,0,1),2.2); L=s.lamp; o=s.o
        D=np.sqrt((s.X-L[0])**2+(s.Y-L[1])**2); reach=L[3]
        I=1.0/(1+(D/(reach*.46))**2.3)*np.clip(1.25-D/(reach*3.0),0,1)
        gy,gx=np.gradient(cv2.GaussianBlur(np.where(o>0,o,0),(0,0),.6*s.k)); face=np.clip(.45-(gx*(L[0]-s.X)+gy*(L[1]-s.Y))/(D+4)*s.k*.55,0,1.25)
        plain=I; free=np.where(o>12,I*face,I); I=(free*(1-.9*cast))[...,None]
        moon=np.where(o>0,np.clip(.7+(gx*.9-gy*.3)*s.k*.5,.25,1.5),1.)[...,None]*.92
        hy,hx=np.gradient(cv2.GaussianBlur(s.g*s.wash,(0,0),.5*s.k)); moon=moon*np.where(o>0,1,np.clip(1.12+(hx*.55+hy*.85)*s.k*1.35+np.clip(s.g,-3,0)*.12,.32,3.4))[...,None]
        g_=(a@np.float32([.3,.55,.15]))[...,None]; s.I=plain; lin=(a*.35+g_*.65)*np.float32([.075,.150,.40])*moon+a*np.float32([2.1,1.18,.50])*I+np.float32([.005,.012,.042])
        return np.power(np.clip(lin/(1+.25*lin),0,1),1/2.2).astype(np.float32)
    def sea(s,C,t,cast):
        d=s.d; lab=lambda c: crayon.to_lab(rgb(c))
        deep=np.clip(d/150,0,1)[...,None]
        film=lab('#c79a92')*(1-np.clip(d/26,0,1))[...,None]+lab('#6fa5ab')*np.clip(d/26,0,1)[...,None]
        w=film*(1-deep)+lab('#1f6480')*deep
        sw=s.n(1,1)*0; Yq=s.Y*3.0+s.X*1.0; 
        r=np.sin((s.d/7.5)+1.6*s.n(40,51)+1.2*s.n(15,52)); r=np.clip(r,0,1)**3                          # ripples that follow the shore
        w=w+(lab('#ffd9b0')-w)*(r*.30*np.clip(d/40,0,1)*(1-.8*cast))[...,None]+(lab('#24507f')-w)*(np.clip(-np.sin((s.d/7.5)+1.6*s.n(40,51)+1.2*s.n(15,52)+.7),0,1)**3*.28*np.clip(d/40,0,1))[...,None]
        w=w+(lab('#2c3f78')-w)*(cast*.62)[...,None]
        a=np.clip(d/1.5,0,1)*np.clip(.42+d/46,0,.97); C=C*(1-a[...,None])+w*a[...,None]
        # lace: walls between bubbles, drawn out along the way the water runs, thinning to the back
        sd=np.random.default_rng(s.seed+3)
        def lace(cell,sx,sy,seed):
            u=(s.X*.8+s.Y*.6+5*s.n(30,seed))/sx; v=(-s.X*.6+s.Y*.8+5*s.n(30,seed+1))/sy
            p=np.random.default_rng(seed).uniform(-1,1,(int((1600/sx)*(1600/sy)/cell**2)+9,2))*[800/sx,800/sy]
            q=(s.d>-8)&(s.d<240); out=np.full(u.shape,9.,np.float32); D,_=cKDTree(p).query(np.stack([u[q],v[q]],1),k=2,workers=2); out[q]=(D[:,1]-D[:,0])/cell; return out
        def bore(c,wid,back,seed,k):
            key=('bore',s.W,s.H,c,seed,float(s.edge.sum()))
            if key not in s.KEPT: s.KEPT[key]=bore_(c,wid,back,seed,k)
            return s.KEPT[key]
        def bore_(c,wid,back,seed,k):
            n0=s.n(26,seed+7); x=d-c-6*s.n(55,seed)-2*s.n(12,seed+1)
            roll=np.clip(1-np.abs(x-wid*.5)/np.maximum(.6,wid*(.55+.35*n0)),0,1)**.6
            f=lace(1,11,6.5,seed+3); f2=lace(1,5,3.4,seed+5)
            th=np.clip(1-(x-wid)/back,0,1)*(x>0)*np.clip(.75+.6*n0,0,1.2)
            net=np.clip((th*.42-f)/.10,0,1)*.9; net=np.maximum(net,np.clip((th**2*.40-f2)/.12,0,1)*.8)
            sh=np.clip(1-np.abs(x+1.6)/2.4,0,1)*.5
            return np.maximum(roll,net)*k,sh*k
        for c,wid,back,seed,k in ((0,4.2,46,60,1),(62,6,60,80,.95),(140,7,70,90,.85)):
            f,sh=bore(c,wid,back,seed,k)
            C=C+(lab('#3a4f86')-C)*(sh*(1-f)*.8)[...,None]
            white=lab('#fffaf0')*(1-cast[...,None])+lab('#a9b6dc')*cast[...,None]
            C=C+(white-C)*np.clip(f,0,1)[...,None]
        return C

# ================= drawings of a planting plan
def lobed(x,y,r,seed,n=9,deep=.075,a0=0,a1=360,off=0):
    q=random.Random(seed); cuts=np.cumsum([q.uniform(.75,1.3) for _ in range(n)]); cuts=cuts/cuts[-1]; ph=q.random()
    a=np.radians(np.linspace(a0,a1,max(24,int(abs(a1-a0)/2)))); u=((a/6.28318+ph)%1)
    i=np.searchsorted(cuts,u); lo=np.r_[0,cuts][i]; f=(u-lo)/(cuts[np.minimum(i,n-1)]-lo+1e-9)
    b=np.sin(np.pi*np.clip(f,0,1))**.55; rr=(r+off)*(1-deep)+r*deep*b
    return np.stack([x+rr*np.cos(a),y+rr*np.sin(a)],1)
def limbs(x,y,cx,cy,r,seed,n=7,span=(0,360),deep=3):
    """a tree seen from above: limbs leave the trunk, fork, and end at the crown"""
    q=random.Random(seed); A,B,C_=[],[],[]
    for i in range(n):
        a=math.radians(span[0]+(span[1]-span[0])*(i+.5)/n+q.uniform(-9,9))
        dx,dy=math.cos(a),math.sin(a); bx,by=x-cx,y-cy                     # way to the rim from here
        b=bx*dx+by*dy; l=-b+math.sqrt(max(1,b*b-(bx*bx+by*by-(r*.86)**2)))
        def go(px,py,a,l,g):
            bend=q.uniform(-.28,.28); m=(px+l*.5*math.cos(a+bend*.5),py+l*.5*math.sin(a+bend*.5)); e=(px+l*math.cos(a+bend*.2),py+l*math.sin(a+bend*.2))
            (A if g==0 else B if g==1 else C_).append(np.float32(curve([(px,py),m,e],6)))
            if g<deep-1:
                for sd in ((-1,1) if g else (-1,1,q.choice((-.2,.2)))):
                    go(*e,a+sd*q.uniform(.30,.55),l*q.uniform(.52,.72)*(1 if g else .82),g+1)
        go(x,y,a,l*.52,0)
    return A,B,C_
def withy_shape(x,y,h,seed,d,k):
    """a slim birch as it stands, laid along direction d (unit), k = length of the shadow for one point of height"""
    q=random.Random(seed); n=(-d[1],d[0]); P=lambda a,u:(x+d[0]*u*k+n[0]*a,y+d[1]*u*k+n[1]*a); out=[ribbon([P(0,0),P(.6,h*.5),P(0,h)],max(1,h*.05),.4)]
    for i in range(9):
        u=h*(.42+.055*i); sd=(-1)**i; l=h*(.26-.014*i)*q.uniform(.8,1.2); out.append(ribbon([P(0,u),P(sd*l*.45,u+l*.55),P(sd*l*.62,u+l*1.05)],.8,.3))
    return out
def withy(b,x,y,h,seed):
    d,k=b.way(x,y); b.shade(withy_shape(x,y,h,seed,d,max(.7,k)),.35,.95 if not b.lamp else .8)
    b.withies=getattr(b,'withies',[])+[(x,y,h,seed)]
def crown_big(b,x,y,r,seed,first=False,a0=104,a1=384):
    """a tree of today. first: five raked lines from a1 back to a0, a gap where she still draws, its limbs above the finds and the words"""
    k=max(1,r/140)
    if first:
        b.groove([lobed(x,y,r,seed,9,.085,a0+i*1.5,a1-i*.4,off=-i*4.2*k) for i in range(5)],1.3*k,3.5)
        ty=y-r*.40; A,B,C_=limbs(x,ty,x,y,r-15*k,seed,8,(178,362),3); b.groove(A,2.3*k,3.8); b.groove(B,1.5*k,3.); b.groove(C_,1.*k,2.2); b.groove([oval(x,ty,2.6*k,2.6*k)],2.6*k,2.8)
    else:
        k=max(1,r/75); n=8 if seed%2 else 12
        b.groove([lobed(x,y,r,seed,n,.075,off=-i*3.4*k) for i in range(2)],1.2*k,2.3)
        ty=y-r*.36; A,B,C_=limbs(x-1,ty,x,y,r-6*k,seed,7,(180,360),2 if seed%2 else 3); b.groove(A,1.3*k,2.2); b.groove(B,.9*k,1.6); b.groove(C_,.6*k,1.2); b.groove([oval(x-1,ty,1.6*k,1.6*k)],1.7*k,2.3)

# ================= what lies on the sand, drawn with the same chalk after the ground is printed; each throws its shade first
def turned(pts,x,y,a,k=1):
    c,s_=math.cos(math.radians(a))*k,math.sin(math.radians(a))*k; p=np.float32(pts); return np.stack([x+p[:,0]*c-p[:,1]*s_,y+p[:,0]*s_+p[:,1]*c],1)
def lies(b,shape,h):                                   # the shade of a low thing: its outline drawn out to the left
    for p in crayon.several(shape):
        p=np.float32(p); d_,k_=b.way(*p.mean(0)); d=-np.float32(d_)*h*k_; b.shade(cv2.convexHull(np.concatenate([p,p-d])).reshape(-1,2),.35,.95)
from things import *      # nora(), lantern(), tree(), wrack() ... : every single thing, each drawn after its photograph
