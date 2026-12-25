"""Nora's beach: Fanoe Bad, just after sunrise, seen straight down. 1 metre = 110 points.
One height map (points), one sun. sand(), sea(), nora(), crown() ... are called again for other views and for the night."""
import sys, math, random, time
L='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/Claude-Brain/kits/look/hands'
sys.path.insert(0,L)
import numpy as np, cv2, crayon
from world import curve, ribbon, font, noise, rgb, mix
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
oval, box = crayon.oval, crayon.box
INKS=['#f9c766','#cf4f38','#93bcdc','#2b5f94','#ecc493','#2a2342']
RAMP={ # dark (shade, blue) .. light (sun)
 'sand': ['#3d5590','#7a82b4','#d2a67f','#efca97','#fff0cc'],
 'wet':  ['#354a86','#62699f','#b3866c','#d3a175','#f8d3a0'],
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
    def __init__(s,w=390,h=844,px=1,seed=7,sun=(1,-.12),tan=.42,lamp=None):
        s.w,s.h,s.px,s.seed,s.tan,s.lamp=w,h,px,seed,tan,lamp
        s.k=max(2,px); s.W,s.H=w*s.k,h*s.k
        n=math.hypot(*sun); s.sun=(sun[0]/n,sun[1]/n)
        s.Y,s.X=np.mgrid[0:s.H,0:s.W].astype(np.float32)/s.k
        s.g=np.zeros((s.H,s.W),np.float32)      # what is drawn into the sand
        s.o=np.zeros((s.H,s.W),np.float32)      # what stands or lies on it: height
        s.m=np.full((s.H,s.W),'',dtype='<U5'); s.extra=np.zeros((s.H,s.W),np.float32); s.up=np.zeros((s.H,s.W),bool)
        s.add=np.zeros((s.H,s.W),np.float32)    # light painted on: seams, folds
        s.wash=np.ones((s.H,s.W),np.float32); s.rnd=random.Random(seed); s.edge=None
    def n(s,scale,seed,o=2):
        q=noise(s.H//2,s.W//2,scale*s.k/2,s.seed*31+seed,o); return cv2.resize(q,(s.W,s.H),interpolation=cv2.INTER_LINEAR)
    # ---------- drawn into the sand
    def groove(s,lines,w,d,wob=.6,berm=.38):
        im=np.full((s.H,s.W),255,np.uint8)
        for p in lines:
            p=np.float32(p)
            cv2.polylines(im,[np.int32(np.round(p*s.k*16))],False,0,1,cv2.LINE_8,4)
        D=cv2.distanceTransform(im,cv2.DIST_L2,5)/s.k
        ww=w*(1+.18*s.n(9,int(w*77))) if wob else w
        s.g+=-d*np.exp(-1.25*(D/ww)**2)+berm*d*np.exp(-((D-1.75*ww)/(.62*ww))**2)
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
        for x0,y0,z0,r0,x1,y1,z1,r1 in P:
            dx,dy=x1-x0,y1-y0; l=dx*dx+dy*dy+1e-6
            t=np.clip(((s.X-x0)*dx+(s.Y-y0)*dy)/l,0,1); r=r0+(r1-r0)*t
            q=r*r-(s.X-x0-t*dx)**2-(s.Y-y0-t*dy)**2
            z=np.where(q>0,z0+(z1-z0)*t+np.sqrt(np.maximum(q,0)),-60.)
            Z=z if Z is None else (np.maximum(Z,z) if not smooth else np.where((Z>-50)&(z>-50),smooth*np.logaddexp(Z/smooth,z/smooth),np.maximum(Z,z)))
        if crease: Z=np.where(Z>-50,Z+crease*s.n(7,seed+40),Z)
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
        cast=np.clip(e/1.1,0,1); cast=np.maximum(cv2.GaussianBlur(cast,(0,0),.45*s.k)*(~s.up),s.extra*(~s.up))
        if s.lamp:
            cast=np.maximum(0,s.extra*(~s.up)); dx,dy=s.lamp[0]-s.X,s.lamp[1]-s.Y; D=np.sqrt(dx*dx+dy*dy)+6; sx,sy=dx/D,dy/D
        else: sx,sy=s.sun
        def lam(h,gain):
            gy,gx=np.gradient(cv2.GaussianBlur(h,(0,0),.42*s.k)); v=-(gx*sx+gy*sy)*s.k; return v*gain
        tone=np.where(o>0,.52+np.clip(lam(o,1.),-1.4,1.4)*.36,.63+np.clip(lam(g,1.),-1.3,1.3)*(.62 if s.lamp else .40))
        tone=np.where(o>0,tone,tone+np.clip(cv2.GaussianBlur(g,(0,0),.4*s.k),-3,0)*.125); return tone,cast
    def paint(s,sheet,tone=None,cast=None):
        if tone is None: tone,cast=s.light()
        t=tone+s.add; ground=s.o<=0
        t=np.where(ground,t+.035*s.n(70,1)+.016*s.n(11,2),t)
        t=np.clip(t,0,1); t=t if s.lamp else np.where(ground,np.minimum(t,1-.86*cast),t*(1-.62*cast))
        def ramp(name,v):
            c=np.float32([crayon.to_lab(rgb(q)) for q in RAMP[name]]); f=np.clip(v,0,1)*4
            f=np.floor(f)+np.clip((f-np.floor(f)-.5)*1.7+.5,0,1); f=np.clip(f,0,4); i=np.minimum(f.astype(int),3); u=(f-i)[...,None]
            return c[i]*(1-u)+c[i+1]*u
        C=ramp('sand',t)
        if s.edge is not None:
            w=np.clip(s.wet/7,0,1)[...,None]; C=C*(1-w)+ramp('wet',t)*w
            gl=np.clip((s.wet-6)/26,0,1)*np.clip(.55+.5*s.n(38,14),0,1)*(1-.75*cast)*.5              # the wet sand gives back the morning sky
            C=C*(1-gl[...,None])+crayon.to_lab(rgb('#f0b48c'))*gl[...,None]
        frost=np.clip(.30+.75*s.n(46,21)+.28*s.n(6,22),0,1)*np.clip((s.h*.62-s.Y)/200,0,1)*(1-cast)
        if s.edge is not None: frost*=np.clip(-s.wet/12,0,1)
        frost*=.34; C=C*(1-frost[...,None])+crayon.to_lab(rgb('#fbf4e6'))*frost[...,None]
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
        I=np.where(o>6,I*face,I)*(1-.9*cast); I=I[...,None]
        moon=np.where(o>0,np.clip(.7+(gx*.9-gy*.3)*s.k*.5,.25,1.5),1.)[...,None]*.8
        g_=(a@np.float32([.3,.55,.15]))[...,None]; s.I=I[...,0]; lin=(a*.35+g_*.65)*np.float32([.075,.150,.40])*moon+a*np.float32([2.1,1.18,.50])*I+np.float32([.005,.012,.042])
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
            D,_=cKDTree(p).query(np.stack([u.ravel(),v.ravel()],1),k=2,workers=-1); return (D[:,1]-D[:,0]).reshape(u.shape).astype(np.float32)/cell
        def bore(c,wid,back,seed,k):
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
def crown_small(b,x,y,r,kind,seed):
    q=random.Random(seed)
    if kind=='worth':
        b.groove([lobed(x,y,r,seed,6,.13)],1.25,2.0); A,B,_=limbs(x,y,x,y,r,seed,5,deep=2); b.groove(A,1.15,1.9); b.groove(B,.8,1.3)
    elif kind=='maybe': b.groove([lobed(x,y,r,seed,6,.13)],1.2,1.9)
    elif kind=='left': b.groove([oval(x,y,1.4,1.4)],1.7,2.4)
    elif kind=='way': b.groove([lobed(x,y,r,seed,6,.13)],1.1,1.5); withy(b,x,y,20+q.random()*6,seed)
    elif kind=='over': b.groove([lobed(x,y,r,seed,6,.13)],1.9,1.5,berm=.2)
def withy_shape(x,y,h,seed,d,k):
    """a slim birch as it stands, laid along direction d (unit), k = length of the shadow for one point of height"""
    q=random.Random(seed); n=(-d[1],d[0]); P=lambda a,u:(x+d[0]*u*k+n[0]*a,y+d[1]*u*k+n[1]*a); out=[ribbon([P(0,0),P(.6,h*.5),P(0,h)],max(1,h*.05),.4)]
    for i in range(9):
        u=h*(.42+.055*i); sd=(-1)**i; l=h*(.26-.014*i)*q.uniform(.8,1.2); out.append(ribbon([P(0,u),P(sd*l*.45,u+l*.55),P(sd*l*.62,u+l*1.05)],.8,.3))
    return out
def withy(b,x,y,h,seed):
    d,k=b.way(x,y); b.shade(withy_shape(x,y,h,seed,d,max(.7,k)),.35,.95 if not b.lamp else .8)
    b.withies=getattr(b,'withies',[])+[(x,y,h,seed)]
def crown_big(b,x,y,r,seed,first=False):
    """the tree of today. first: raked round, with a gap where the rake still lies"""
    def leaves(n,ro,sz,keep,sd):
        q=random.Random(sd); L=[]
        for i in range(n):
            a=6.283*(i+q.uniform(-.25,.25))/n; rr=r*q.uniform(*ro); px,py=x+rr*math.cos(a),y+rr*math.sin(a)
            if abs(math.sin(a))<keep: continue
            for sd_ in (-1,0,1):                      # three small bows, open to the middle, as one draws leaves
                c=a+sd_*sz/rr*1.5; cx,cy=x+(rr-abs(sd_)*sz*.25)*math.cos(c),y+(rr-abs(sd_)*sz*.25)*math.sin(c); u=np.linspace(c-1.5,c+1.5,9); L.append(np.stack([cx+sz*.8*np.cos(u),cy+sz*.8*np.sin(u)],1))
        return L
    if first:
        a0,a1=66,382; b.groove([lobed(x,y,r,seed,9,.085,a0,a1,off=-i*4.2) for i in range(5)],1.25,2.6)
        ty=y-26; A,B,C_=limbs(x-3,ty,x,y,r-13,seed,8,(164,376),3); b.groove(A,2.5,3.4); b.groove(B,1.6,2.5); b.groove(C_,1.0,1.8); b.groove([oval(x-3,ty,3,3)],3,3)
    else:
        b.groove([lobed(x,y,r,seed,8,.075,off=-i*3.4) for i in range(2)],1.2,2.3)
        A,B,C_=limbs(x-1,y-r*.37,x,y,r-6,seed,7,(176,364),2); b.groove(A,1.4,2.3); b.groove(B,.95,1.6); b.groove([oval(x-1,y-r*.37,1.6,1.6)],1.8,2.4); return
        q=random.Random(seed); tw=[]
        for i in range(15):
            a=6.283*(i+q.random()*.5)/15; ri,ro=r*.70,r*.84
            if abs(math.sin(a))<.42: ri=r*.80
            tw+= [np.float32(curve([(x+ri*math.cos(a),y+ri*math.sin(a)),(x+ro*math.cos(a+.05),y+ro*math.sin(a+.05))],4)),np.float32(curve([(x+ri*1.05*math.cos(a),y+ri*1.05*math.sin(a)),(x+ro*math.cos(a+.17),y+ro*math.sin(a+.17))],4))]
        b.groove(tw,.95,1.6)

# ================= Nora, kneeling, seen from straight above; cm, f forward, s to her right, z up
def nora(b,at,way,k=1.1):
    n=math.hypot(*way); f=(way[0]/n,way[1]/n); r=(-f[1],f[0])
    P=lambda a,s_: (at[0]+(f[0]*a+r[0]*s_)*k, at[1]+(f[1]*a+r[1]*s_)*k)
    def cap(L,mat,**o):
        q=[]
        for a,b_ in L: q.append((*P(a[0],a[1]),a[2]*k,a[3]*k,*P(b_[0],b_[1]),b_[2]*k,b_[3]*k))
        return b.capsules(q,mat,thrown=True,**o)
    cap([((-34,-13,8,6.5),(-58,-15,7,5)),((-34,14,8,6.5),(-59,18,7,5))],'boot'); 
    cap([((-46,-14.5,10,5.6),(-62,-15.5,9,4.6)),((-46,16,10,5.6),(-63,18.5,9,4.6))],'sole')
    cap([((0,-13,8,8),(-34,-13,9,7)),((0,13,8,8),(-34,14,9,7)),((2,-13,10,8.5),(-20,-10,40,12)),((2,13,10,8.5),(-20,10,40,12))],'jeans',smooth=1.5,crease=.8)
    cap([((-26,-9,44,14),(-26,9,44,14)),((-24,0,50,17),(20,0,74,17)),((22,-15,78,10),(22,15,78,10)),
         ((22,-18,78,9.5),(44,-30,56,7.5)),((44,-30,56,7.5),(64,-13,22,6)),
         ((22,18,78,9.5),(50,25,60,7.5)),((50,25,60,7.5),(71,13,34,6))],'coat',smooth=2.2,crease=.7,seed=3)
    cap([((24,-9,87,7),(17,0,90,8)),((17,0,90,8),(24,9,87,7))],'coat',smooth=1.5,crease=.5)            # the hood lies on her back
    cap([((64,-13,22,4.2),(71,-6,16,4)),((71,13,34,4.2),(79,12,28,3.8))],'skin')
    cap([((71,-7,18,1.6),(77,-2,18,1.4)),((69,-4,18,1.6),(75,0,18,1.4)),((79,13,30,1.6),(84,18,30,1.4)),((77,15,30,1.6),(82,20,30,1.4)),((80,10,31,1.6),(86,14,31,1.4))],'skin')
    cap([((36,0,96,9.5),(30,1,96,7.5)),((30,2,97,4.2),(15,6,97,3.6)),((15,6,97,3.6),(4,9,90,2.6)),((4,9,90,2.6),(-3,10,86,1.6))],'hair')
    cap([((40,0,99,11.6),(45,0,97,10.5))],'hat')
    cap([((37,0,112,3.4),(37.5,.4,112,3.4))],'hat')
    S=lambda pts,w=.7,d=-.35,on=None: b.seam([P(*q) for q in curve(pts,8)],w,d,on)
    C=['coat']
    S([(-38,0),(-20,1),(0,0),(12,0)],.7,-.30,C); S([(14,-17),(4,-15),(0,0),(4,15),(14,17)],.6,-.26,C)
    S([(23,-12),(17,-17),(15,-25)],.7,-.4,C); S([(23,12),(17,17),(17,26)],.7,-.4,C)
    for s_,(a0,a1) in ((-1,(60,-16)),(1,(67,15))): S([(a0,a1-6.5),(a0+1.5,a1+6.5)],1.0,-.40,C)
    for q in ([(-32,-20),(-22,-13),(-18,-6)],[(-33,18),(-24,12),(-14,9)],[(4,-13),(-6,-7),(-14,-6)],[(38,-34),(44,-30),(46,-25)],[(46,30),(50,25),(50,18)],[(8,14),(0,10),(-4,4)]): S(q,1.1,-.20,C)
    for i in range(-4,5): S([(33,i*2.6),(40,i*3.0),(54,i*2.0)],.45,-.22,['hat'])
    S([(49.5,-9.5),(52,0),(49.5,9.5)],.7,-.4,['hat'])
    for i in range(7): S([(28-i*4,-1.6+i*1.2),(26-i*4,2+i*1.2),(28-i*4,5.6+i*1.2)],.5,-.28,['hair'])
    for sx,x0 in ((-15,-47),(17.5,-47)):
        for i in range(6): S([(x0-i*2.9,sx-4),(x0-i*2.9-.8,sx+4)],.6,-.34,['sole'])
    return P
def goose(x,y,span,turn,flap,seed=0):
    """a brent goose from below: long neck, narrow pointed wings, short tail. turn 0 flies to the right"""
    w=lambda a,b_: (a-.10*flap*max(0,b_-.12),b_)
    h=[(.385,0),(.375,.013),(.345,.025),(.315,.026),(.285,.019),(.22,.021),(.165,.040),(.108,.066),(.122,.14),(.128,.215),(.095,.31),(.045,.41),(.012,.475),(-.004,.480),(-.012,.41),(-.020,.33),(-.036,.25),(-.060,.16),(-.072,.09),(-.11,.064),(-.150,.043),(-.200,.046),(-.206,.0)]
    h=[w(*q) for q in h]; h2=[(a+.05*flap*(b_>.12)*b_*4,-b_*(1-.22*abs(flap))) for a,b_ in h]
    p=np.float32(h+h2[::-1])*span; a=math.radians(turn); return p@np.float32([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+[x,y]
def rake(b,head,to,half=12,k=5):
    d=np.float32(to)-np.float32(head); l=np.hypot(*d); d/=l; n=np.float32([-d[1],d[0]]); h=np.float32(head)
    b.capsules([(*(h-n*half),4,2.3,*(h+n*half),4,2.3)],'iron')
    for i in range(k): p=h+n*half*(i/(k-1)*2-1); b.capsules([(*p,4,1.,*(p-d*4.5),1.5,.8)],'iron')
    b.capsules([(*h,3,1.5,*(h+d*10),2.5,1.8)],'iron'); b.capsules([(*(h+d*9),2.6,2.7,*(h+d*l),2.6,2.8)],'wood')

# ================= what lies on the sand, drawn with the same chalk after the ground is printed; each throws its shade first
def turned(pts,x,y,a,k=1):
    c,s_=math.cos(math.radians(a))*k,math.sin(math.radians(a))*k; p=np.float32(pts); return np.stack([x+p[:,0]*c-p[:,1]*s_,y+p[:,0]*s_+p[:,1]*c],1)
def lies(b,shape,h):                                   # the shade of a low thing: its outline drawn out to the left
    for p in crayon.several(shape):
        p=np.float32(p); d_,k_=b.way(*p.mean(0)); d=-np.float32(d_)*h*k_; b.shade(cv2.convexHull(np.concatenate([p,p-d])).reshape(-1,2),.35,.95)
def lavender(b,s,x,y,turn,k,seed=1):
    q=random.Random(seed); D=[]
    def go(px,py,a,l,g):
        e=(px+l*math.cos(a),py+l*math.sin(a)); m=((px+e[0])/2+q.uniform(-1,1),(py+e[1])/2+q.uniform(-1,1)); D.append(('l',[(px,py),m,e],(1.7,1.1,.8)[g]))
        if g==2:
            for i in range(5): u=.35+i*.17; o=(-1)**i*1.5; D.append(('f',(px+(e[0]-px)*u-math.sin(a)*o,py+(e[1]-py)*u+math.cos(a)*o),a+(-1)**i*.5))
        else:
            for sd in ((-1.0,-.35,.3,.95) if g==0 else (-.8,0,.8)): go(*e,a+sd*q.uniform(.75,1.0),l*q.uniform(.55,.8)*(1 if g==0 else .8),g+1)
    go(0,0,0,17,0); f=lambda p: turned([p],x,y,turn,k)[0]; a0=math.radians(turn)
    if s is None:
        for d in D: d[0]=='l' and lies(b,ribbon([f(p) for p in d[1]],d[2]*k,d[2]*k*.8),1.4)
        return
    s.strokes([([f(p) for p in d[1]],d[2]*k,'#47663a',d[2]*.7*k) for d in D if d[0]=='l'])
    for d in D:
        if d[0]=='f': p=f(d[1]); s.area(oval(*p,1.9*k,1.1*k,turn=math.degrees(d[2]+a0)),q.choice(('#74308f','#8f3fa6','#a852b8','#d08ada')),rough=.0)
def rule(b,s,x,y,turn,k=1):
    P=[(0,0),(25,5),(1,12),(27,19)]
    for i in range(3):
        q=turned(ribbon([P[i],P[i+1]],4.2),x,y,turn,k)
        if s is None: lies(b,q,2); continue
        s.area(q,('#ffd45a','#fbe9a8','#ffd45a')[i],edge=.7,rough=.05)
        for j in range(1,10): u=j/10; n=np.float32(P[i+1])-P[i]; n/=np.hypot(*n); c=np.float32(P[i])+(np.float32(P[i+1])-P[i])*u; s.line(turned([c+[n[1]*2,-n[0]*2],c+[n[1]*(.2 if j!=5 else -1.6),-n[0]*(.2 if j!=5 else -1.6)]],x,y,turn,k),.55,'#4a2433' if j!=5 else '#c2452e')
    if s is not None:
        for p in P[1:3]: s.area(oval(*turned([p],x,y,turn,k)[0],1.2*k,1.2*k),'#61708c')
def ticket(b,s,x,y,turn,k=1):
    q=turned([(-17,-8),(17,-8),(17,8),(-17,8)],x,y,turn,k)
    if s is None: lies(b,q,.9); return
    s.area(q,'#fdf3da',edge=.7,rough=.04); s.area(turned([(-17,-8),(17,-8),(17,-4),(-17,-4)],x,y,turn,k),'#cf4f38',rough=.04)
    for i,(a,c) in enumerate(((-13,2),(-13,-2),(-13,6))): s.line(turned([(a,-.6+i*3),(c,-.6+i*3)],x,y,turn,k),.9,'#4a5b86')
    s.area(turned(box(8,-1,5.5,5.5),x,y,turn,k),'#2a2342'); 
def flask(b,s,x,y,turn,k=1):
    q=[(-17,-5),(9,-5),(10,-3.6),(18,-3.6),(18,3.6),(10,3.6),(9,5),(-17,5)]
    if s is None: lies(b,turned(q,x,y,turn,k),6); return
    s.area(turned(ribbon([(-17,0),(9,0)],10),x,y,turn,k),'#2f7a72',edge=.8,rough=.05); s.area(turned(ribbon([(-16,-2.6),(8.5,-2.6)],2.6),x,y,turn,k),'#8fc9ae',rough=.05); s.area(turned(ribbon([(-17,3.4),(9,3.4)],2.8),x,y,turn,k),'#1d4a56',rough=.05)
    s.area(turned(ribbon([(10,0),(18,0)],7.4),x,y,turn,k),'#cf4f38',edge=.8); s.area(turned(ribbon([(10.5,-1.8),(17.5,-1.8)],2),x,y,turn,k),'#f3a07a',rough=.05); s.area(turned(ribbon([(9,-4.6),(9,4.6)],1.6),x,y,turn,k),'#d3dce0')
def paper(s,state,x,y,turn,w=58,h=76):
    """the paper of today's first thing: 'form' 'sketch' 'letter' 'video'"""
    T=lambda pts: turned(np.float32(pts)-[w/2,h/2],x,y,turn); L=lambda pts,wd,c='#3b4a80',**k: s.line(T(pts),wd,c,**k); q=random.Random(4)
    if state=='form':
        L([(6,8),(34,8)],2.6,'#cf4f38'); L([(6,14),(24,14)],1.1)
        for i in range(5):
            yy=23+i*9.2; s.area(T(box(6,yy-3,5.4,5.4)),'#fffbee',edge=.9,edge_colour='#3b4a80'); L([(15,yy+2),(15+(33,27,35,22,30)[i],yy+2)],.9,'#8b98bf')
            if i<3: L([(7,yy-.6),(8.6,yy+1.6),(12.4,yy-4.2)],1.5,'#2a2342'); L([(16,yy),(20,yy-2),(24,yy),(29+i*3,yy-1.4)],1.1,'#2b5f94')
        L([(26,70),(52,70)],1.0); L([(27,68),(24,68)],1.4,'#cf4f38')
    elif state=='sketch':
        g='#3f7a55'
        for a,c,r in ((12,14,7),(26,11,5.5),(46,16,8),(11,33,5),(49,60,6)): s.area(T(oval(a,c,r,r)),'#cfe2b4',edge=.9,edge_colour=g,rough=.05); s.area(T(oval(a,c,1,1)),g)
        L([(20,27),(36,25),(44,32),(42,42)],2.6,'#a86d44'); s.area(T(oval(28,38,8,5)),'#93bcdc',edge=.7,edge_colour='#2b5f94')
        L([(7,50),(38,50),(38,71),(7,71)],1.1,'#cf4f38',closed=True,smooth=False); L([(22.5,50),(22.5,71)],.9,'#cf4f38'); s.line(T(oval(22.5,60.5,4,4)),.9,'#cf4f38',closed=True)
    elif state=='letter':
        L([(6,10),(10,6),(13,11),(18,8),(24,10)],1.5,'#2a2342')
        for i in range(7): e=(50,47,51,44,50,30,0)[i]; e and L([(6+j*3.2,20+i*6.6+((-1)**j)*q.uniform(.4,1.3)) for j in range(int((e-6)/3.2)+1)],.95,'#2b5f94')
        L([(30,68),(34,63),(38,69),(44,65),(51,66)],1.5,'#2a2342')

def lantern(b,x,y,turn=24):
    """a square brass lantern from straight above: four roof plates, chimney, handle; at night the light comes out under the eaves"""
    if not b.lamp:
        sq=lambda k: turned([(-k,-k),(k,-k),(k,k),(-k,k)],x,y,turn); d_,k_=b.way(x,y); far=np.float32(d_)*26*k_
        b.shade(cv2.convexHull(np.concatenate([sq(10),sq(10)*.86+np.float32([x,y])*.14+far])).reshape(-1,2),.6,.95)
def lantern_top(s,x,y,lit=False,turn=24):
    K=[(-1,-1),(1,-1),(1,1),(-1,1)]; T=lambda k,o=0: turned(np.float32(K)*k,x,y,turn); a=T(10.5); c=T(3.4)
    if lit: s.area(T(15),'#ffd06a',soft=1.8,rough=.03); s.area(T(12.2),'#fff3c0',rough=.03)
    cols=('#b98238','#f0c46a','#dca34a','#7f5436') if not lit else ('#5a3a34','#8a5a3a','#6d4636','#3a2836')
    for i in range(4): s.area([a[i],a[(i+1)%4],c[(i+1)%4],c[i]],cols[i],rough=.05,edge=.6)
    s.area(c,'#4a2f34' if not lit else '#ffcf70',edge=.7,rough=.04); s.line([a[3]*.5+a[0]*.5,(x-4,y-13),(x+9,y-13),a[1]*.5+a[2]*.5],1.3,'#4a2f34' if not lit else '#e0a850')
def tracks(b,p,step=13,seed=2):
    q=random.Random(seed); p=np.float32(curve(p,12)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=[]
    for i in range(int(d[-1]/step)):
        u=i*step; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); x2,y2=np.interp(u+2,d,p[:,0]),np.interp(u+2,d,p[:,1]); a=math.atan2(y2-y,x2-x+1e-6); o=(-1)**i*2.2; x-=math.sin(a)*o; y+=math.cos(a)*o
        for sd in (-.62,0,.62): L.append([(x,y),(x+5.2*math.cos(a+sd),y+5.2*math.sin(a+sd))])
    b.groove(L,.75,1.7)
