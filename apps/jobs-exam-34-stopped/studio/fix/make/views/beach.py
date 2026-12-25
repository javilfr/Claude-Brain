"""Nora's beach: Fanoe Bad, just after sunrise, seen straight down. 1 metre = 110 points.
One height map (points), one sun. sand(), sea(), nora(), crown() ... are called again for other views and for the night."""
import sys, math, random, time, copy
L='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/Claude-Brain/kits/look/hands'
sys.path.insert(0,L)
import numpy as np, cv2, crayon
from world import curve, ribbon, font, noise, rgb, mix
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
oval, box = crayon.oval, crayon.box
INKS=['#f9c766','#cf4f38','#93bcdc','#2b5f94','#ecc493','#2a2342']
NIGHT_INKS=['#f9b84e','#c8553c','#5f8fd0','#2c4796','#a8736a','#14163a']
_N={}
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
MATS=[n for n in RAMP if n not in ('sand','wet')]
class Beach:
    def __init__(s,w=390,h=844,px=1,seed=7,sun=(1,-.10),tan=.34,lamp=None):
        s.w,s.h,s.px,s.seed,s.tan,s.lamp=w,h,px,seed,tan,lamp
        s.k=max(2,px); s.W,s.H=int(round(w*s.k)),int(round(h*s.k))
        n=math.hypot(*sun); s.sun=(sun[0]/n,sun[1]/n)
        s.Y,s.X=np.mgrid[0:s.H,0:s.W].astype(np.float32)/s.k
        s.g=np.zeros((s.H,s.W),np.float32)      # what is drawn into the sand
        s.o=np.zeros((s.H,s.W),np.float32)      # what stands or lies on it: height
        s.m=np.zeros((s.H,s.W),np.uint8); s.extra=np.zeros((s.H,s.W),np.float32); s.up=np.zeros((s.H,s.W),bool)
        s.add=np.zeros((s.H,s.W),np.float32)    # light painted on: seams, folds
        s.wash=np.ones((s.H,s.W),np.float32); s.air=None; s.stain=None; s.rnd=random.Random(seed); s.edge=None
    win=None
    def n(s,scale,seed,o=2):
        """soft noise of this beach, always the same at the same place; reckoned once"""
        W,H=s.full if s.win else (s.W,s.H); key=(W,H,s.k,s.seed,scale,seed,o)
        if key not in _N: _N[key]=cv2.resize(np.float32(noise(H//2,W//2,scale*s.k/2,s.seed*31+seed,o)),(W,H),interpolation=cv2.INTER_LINEAR)
        return _N[key][s.win] if s.win else _N[key].copy()
    def crop(s,x0,y0,x1,y1):
        """a window of the beach in pixels: only this is reckoned when one thing has changed"""
        b=copy.copy(s); b.win=np.s_[y0:y1,x0:x1]; b.full=(s.W,s.H); b.off=(x0,y0)
        for n,a in vars(s).items():
            if isinstance(a,np.ndarray) and a.shape[:2]==(s.H,s.W): setattr(b,n,a[b.win])
        b.H,b.W=b.g.shape; return b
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
    def wind(s,still=(),amp=.5,wave=8.5):
        '''ripples in the dry sand; still: (x,y,r) or (x,y,rx,ry) where she smoothed it or words stand'''
        ph=(s.X*.95+s.Y*.30+9*s.n(46,71)+2.6*s.n(14,72))/wave*6.283; h=np.sin(ph)+.32*np.sin(2*ph+.9)
        m=np.clip(.62+.75*s.n(64,73),0,1)
        if s.edge is not None: m=m*np.clip((-s.wet-6)/40,0,1)
        for q in still:
            rx,ry=(q[2],q[2]) if len(q)==3 else q[2:]; D=np.sqrt(((s.X-q[0])/rx)**2+((s.Y-q[1])/ry)**2); m=m*np.clip((D-1)*min(rx,ry)/12,0,1)
        s.air=np.float32(h*m*amp)
    def tidelines(s,at,still=()):
        '''where earlier tides stopped: a thin line of foam dust and crumbs, in long bows. at: distances from the edge'''
        st=np.zeros((s.H,s.W),np.float32)
        for i,L_ in enumerate(at):
            e=-s.d+13*np.abs(s.n(58,81+i))+4*s.n(20,85+i)-L_; k=np.clip(.55+.8*s.n(26,88+i),0,1)
            st=np.maximum(st,np.exp(-(e/1.0)**2)*k*.75); st=np.maximum(st,np.clip(-e/26,0,1)*np.clip(e/60+1,0,1)*0+np.where((e<0)&(e>-22),(1+e/22)*.16,0)); s.g=s.g-.55*np.exp(-((e+1.2)/1.1)**2)*k
        for q in still:
            rx=q[2]; D=np.hypot(s.X-q[0],s.Y-q[1]); st=st*np.clip((D-rx)/5,0,1)
        s.stain=st
    def press(s,shape,d=2.2,berm=.55,edge=1.6):
        '''something heavy stood or knelt here'''
        a=np.zeros((s.H,s.W),np.uint8)
        for p in crayon.several(shape): cv2.fillPoly(a,[np.int32(np.float32(p)*s.k*16)],1,cv2.LINE_8,4)
        D=cv2.distanceTransform(a,cv2.DIST_L2,5)/s.k; E=cv2.distanceTransform(1-a,cv2.DIST_L2,5)/s.k
        s.g+=-d*np.clip(D/edge,0,1)+d*berm*np.exp(-((E-1.8)/1.7)**2)*(a==0)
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
        if on is not None: q=q*s.m.isin(on)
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
        if s.edge is not None:
            u=np.clip((s.d+7)/6,0,1)*np.clip((46-s.d)/20,0,1); g=g+cv2.GaussianBlur(s.g,(0,0),1.5*s.k)*.95*u
        if s.air is not None: g=g+s.air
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
            cast=np.where(o>0,0,s.extra); dx,dy=s.lamp[0]-s.X,s.lamp[1]-s.Y; D=np.sqrt(dx*dx+dy*dy)+6; sx,sy=dx/D,dy/D
        else: sx,sy=s.sun
        def lam(h,gain):
            gy,gx=np.gradient(cv2.GaussianBlur(h,(0,0),.42*s.k)); v=-(gx*sx+gy*sy)*s.k; return v*gain
        tone=np.where(o>0,.52+np.clip(lam(o,1.),-1.4,1.4)*.36,.63+np.clip(lam(g,1.),-1.3,1.3)*((.62+.75*np.exp(-(D/105)**2)) if s.lamp else .40))
        tone=np.where(o>0,tone,tone+np.clip(cv2.GaussianBlur(g,(0,0),.4*s.k),-3,0)*.125); return tone,cast
    def paint(s,sheet,tone=None,cast=None):
        if tone is None: tone,cast=s.light()
        t=tone+s.add; ground=s.o<=0
        t=np.where(ground,t+.030*s.n(70,1)+.012*s.n(11,2),t)
        t=np.clip(t,0,1); t=t if s.lamp else np.where(ground,np.minimum(t,1-.86*cast),t*(1-.62*cast))
        def ramp(name,v):
            c=np.float32([crayon.to_lab(rgb(q)) for q in RAMP[name]]); f=np.clip(v,0,1)*4
            f=np.floor(f)+np.clip((f-np.floor(f)-.5)*1.7+.5,0,1); f=np.clip(f,0,4); i=np.minimum(f.astype(int),3); u=(f-i)[...,None]
            return c[i]*(1-u)+c[i+1]*u
        C=ramp('sand',t)
        if s.edge is not None:
            w=np.clip(s.wet/7,0,1)[...,None]; C=C*(1-w)+ramp('wet',t)*w
            gl=np.clip((s.wet-6)/26,0,1)*np.clip(.55+.5*s.n(38,14),0,1)*(1-.75*cast)*.5              # the wet sand gives back the morning sky
            C=C*(1-gl[...,None])+crayon.to_lab(rgb('#e9cfc6'))*gl[...,None]
        if s.stain is not None: q=(s.stain*(1-.5*cast))[...,None]; C=C*(1-q)+crayon.to_lab(rgb('#8d7363'))*q
        frost=np.clip(.30+.34*s.n(60,21)+.30*s.n(4,22)+(.95*np.clip(-s.air,-.5,.6) if s.air is not None else 0),0,1)*(1-.8*cast)
        if s.edge is not None: frost*=np.clip(-s.wet/12,0,1)
        frost*=.55; C=C*(1-frost[...,None])+crayon.to_lab(rgb('#f1f4fa'))*frost[...,None]
        if s.edge is not None: C=s.sea(C,t,cast*0 if s.lamp else cast)
        for i_ in np.unique(s.m[~ground]) if (~ground).any() else []:
            q=(s.m==i_)&~ground; name=MATS[i_-1]; C[q]=ramp(name,t)[q]
        if hasattr(s,'ink'):
            a=(s.ink*(.0 if s.lamp else .93)*ground)[...,None]; C=C*(1-a)+(crayon.to_lab(rgb('#54305a'))*.8+C*.2)*a
        c=crayon.from_lab(C)
        if s.lamp: c=s.dark(c,cast)
        s.cast=cast
        if s.win: sheet.lay_ground(np.clip(c,0,1),s.win); return
        c=np.clip(cv2.resize(c,(sheet.W,sheet.H),interpolation=cv2.INTER_AREA) if (s.W,s.H)!=(sheet.W,sheet.H) else c,0,1)
        if hasattr(sheet,'lay_ground'): sheet.lay_ground(c)
        else: sheet.area(box(0,0,s.w,s.h),c,along=6,mark=.8,length=7,rough=.05)
    def dark(s,c,cast):
        '''the same things by the lantern on the sand, the full moon low in the west and the first blue in the sky'''
        a=np.power(np.clip(c,0,1),2.2); L=s.lamp; o=s.o
        D=np.sqrt((s.X-L[0])**2+(s.Y-L[1])**2); reach=L[3]
        I=(.62/(1+(D/(reach*.40))**2.2)+1.15/(1+(D/(reach*.135))**2.4))*np.clip(1.25-D/(reach*3.0),0,1)          # starts at the glass, falls off fast, a wide faint rest
        gy,gx=np.gradient(cv2.GaussianBlur(np.where(o>0,o,0),(0,0),.6*s.k)); face=np.clip(.62-(gx*(L[0]-s.X)+gy*(L[1]-s.Y))/(D+4)*s.k*.55,0,1.25)
        s.I=np.float32(I); I=np.where(o>6,I*np.maximum(face,.30),I); I=(I*(1-.9*cast))[...,None]
        moon=np.where(o>0,np.clip(.7+(gx*.9-gy*.3)*s.k*.5,.25,1.5),1.)[...,None]*.8
        g_=(a@np.float32([.3,.55,.15]))[...,None]; lin=(a*.35+g_*.65)*np.float32([.10,.18,.46])*moon+a*np.float32([2.7,1.46,.56])*I+np.float32([.005,.012,.042])
        return np.power(np.clip(lin/(1+.25*lin),0,1),1/2.2).astype(np.float32)
    def sea(s,C,t,cast):
        d=s.d; lab=lambda c: crayon.to_lab(rgb(c)); key=('sea',*(s.full if s.win else (s.W,s.H)),s.k,s.seed,float(s.edge.sum()))
        if key not in _N:
            ph=(d/7.5)+1.6*s.n(40,51)+1.2*s.n(15,52); near=np.clip(d/40,0,1)
            def lace(cell,sx,sy,seed):
                m=d>-6; u=((s.X*.8+s.Y*.6+5*s.n(30,seed))/sx)[m]; v=((-s.X*.6+s.Y*.8+5*s.n(30,seed+1))/sy)[m]; out=np.full(d.shape,9.,np.float32)
                if not m.any(): return out
                u0,u1,v0,v1=u.min()-3,u.max()+3,v.min()-3,v.max()+3
                p=np.random.default_rng(seed).uniform(0,1,(int((u1-u0)*(v1-v0)/cell**2)+9,2))*[u1-u0,v1-v0]+[u0,v0]
                D,_=cKDTree(p).query(np.stack([u,v],1),k=2,workers=-1); out[m]=(D[:,1]-D[:,0])/cell; return out
            f1,f2=lace(1,11,6.5,63),lace(1,5,3.4,65); B=[]
            for c,wid,back,seed,k in ((0,4.2,46,60,1),(62,6,60,80,.95),(140,7,70,90,.85),(230,8,80,95,.8),(330,8,80,98,.75)):
                n0=s.n(26,seed+7); x=d-c-(6*s.n(55,seed)+2*s.n(12,seed+1))*(1 if c else .0)
                roll=np.clip(1-np.abs(x-wid*.5)/np.maximum(.6,wid*(.55+.35*n0)),0,1)**.6
                th=np.clip(1-(x-wid)/back,0,1)*(x>0)*np.clip(.75+.6*n0,0,1.2)
                net=np.clip((th*.42-f1)/.10,0,1)*.9; net=np.maximum(net,np.clip((th**2*.40-f2)/.12,0,1)*.8)
                B.append((np.float32(np.maximum(roll,net)*k),np.float32(np.clip(1-np.abs(x+1.6)/2.4,0,1)*.5*k)))
            _N[key]=(np.float32(np.clip(np.sin(ph),0,1)**3*.30*near),np.float32(np.clip(-np.sin(ph+.7),0,1)**3*.28*near),B)
        r1,r2,B=_N[key]
        if s.win: r1,r2,B=r1[s.win],r2[s.win],[(f[s.win],q[s.win]) for f,q in B]
        deep=np.clip(d/150,0,1)[...,None]
        film=lab('#b7a19a')*(1-np.clip(d/26,0,1))[...,None]+lab('#7dadb5')*np.clip(d/26,0,1)[...,None]
        w=film*(1-deep)+lab('#1f5f7c')*deep
        w=w+(lab('#ffe6c6')-w)*(r1*(1-.8*cast))[...,None]+(lab('#24507f')-w)*r2[...,None]
        w=w+(lab('#2c3f78')-w)*(cast*.72)[...,None]
        a=np.clip(d/1.5,0,1)*np.clip(.38+d/52,0,.97); C=C*(1-a[...,None])+w*a[...,None]
        for f,sh in B:
            C=C+(lab('#3a4f86')-C)*(sh*(1-f)*.8)[...,None]
            white=lab('#fffaf0')*(1-cast[...,None])+lab('#a9b6dc')*cast[...,None]
            C=C+(white-C)*np.clip(f,0,1)[...,None]
        return C

class Print(crayon.Sheet):
    """the crayon sheet of this beach: one print for all pieces (the same stones, the same tooth), a window of it at will; by night colours are seen in the light of their place"""
    here=None
    def __init__(s,b,px,night=False): super().__init__(b.w,b.h,px=px,seed=3,inks=NIGHT_INKS if night else INKS,light=(1,-.1)); s.b,s.dark_=b,night
    def at(s,x,y): ox,oy=s.b.off if s.b.win else (0,0); s.here=float(s.b.I[min(s.b.H-1,max(0,int(y*s.b.k)-oy)),min(s.b.W-1,max(0,int(x*s.b.k)-ox))]) if s.dark_ else None
    def ink(s,c,glow=False):
        if s.here is not None and not glow:
            a=np.power(rgb(c),2.2); g=(a@np.float32([.3,.55,.15]))[...,None]; I=s.here
            c=np.power(np.clip((a*.35+g*.65)*np.float32([.10,.18,.46])+a*np.float32([2.7,1.46,.56])*I+np.float32([.005,.012,.042]),0,1),1/2.2)
        return super().ink(c,glow)
    lilac=None
    def seventh(s,shape,k=1.):
        '''a stone of its own for the one colour six inks cannot give: the lilac of the sea lavender'''
        s.area(shape,'#fdf6ee',rough=.0)
        if s.lilac is None: s.lilac=np.zeros((s.H,s.W),np.float32)
        m=s.mask(shape)
        if m: x,y,a=m; q=s.lilac[y:y+a.shape[0],x:x+a.shape[1]]; q+=a*(k-q)
    def lay_ground(s,c,win=None):
        key=('grain',s.W,s.H,s.px)
        if key not in _N: _N[key]=np.float32(s.grain((0,0,np.ones((s.H,s.W),np.float32)),6,.8,7,5)+.35*noise(s.H,s.W,14*s.px,77,2))
        W=win or np.s_[:,:]; T=s.ink(c); g=_N[key][W][...,None]; s.C[W]=np.float32(np.where(T>.03,np.clip(T+.035*g*np.clip(3*T,0,1)*(1.15-.75*np.clip(T,0,1)),0,1),T)); s.A[:]=0
    def pull(s,win=None):
        px,h,w,sd=s.px,s.H,s.W,s.seed*100+7; x0,y0,x1,y1=win or (0,0,w,h); W=np.s_[y0:y1,x0:x1]; key=('pull',w,h,px,sd,s.dark_)
        if key not in _N:
            wa=.24*px*min(1,px/2); f=lambda i: np.float32((noise(h,w,3*px,sd+i)+noise(h,w,13*px,sd+i+1))*wa*.7)
            r=np.random.default_rng(sd); size=max(.58,.295*px); L=[]
            for i in range(6):
                o=(0,0) if i==5 else tuple(r.uniform(-.38*px,.38*px,2)*min(1,px/2)*.45); N=1024-37*i
                q=np.tile(r.normal(size=(N,N)).astype(np.float32),(3,3))[N-32:2*N+32,N-32:2*N+32]; q=(cv2.GaussianBlur(q,(0,0),size)-cv2.GaussianBlur(q,(0,0),size*2.1))[32:-32,32:-32]
                L.append((o,np.float32(.05+.88*even(q/q.std())),np.float32(1+.05*noise(h,w,9*px,sd+20+i,3))))
            _N[key]=(f(1),f(3),L,np.float32(1+.010*noise(h,w,max(1,px),sd+5)))
        dx,dy,L,pap=_N[key]; Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32); C=np.clip(s.C[W],0,1)
        out=np.minimum(np.ones((y1-y0,x1-x0,3),np.float32)*rgb(s.paper)*pap[W][...,None],1)
        busy=np.clip((4*C*(1-C)).sum(-1)-1,0,2); film=np.clip((.40 if px>1.5 else .58)+.22*busy+(.36 if s.dark_ else .27),0,.93); soft=.30 if px>1.5 else .5
        for i,k in enumerate(s.inks):
            (ox,oy),t,u=L[i]; c=cv2.remap(s.C[...,i],np.float32(X+dx[W]+ox),np.float32(Y+dy[W]+oy),1,borderMode=cv2.BORDER_REPLICATE)
            if c.max()<.01: continue
            c=c*u[W]; N=t.shape[0]; tt=t[np.ix_(np.arange(y0,y1)%N,np.arange(x0,x1)%N)]
            a=np.clip((c-tt)/soft+.5,0,1)*np.clip(c*30,0,1); a=a*a*(3-2*a); a=film*np.clip(c,0,1)+(1-film)*a; out*=1-a[...,None]*(1-rgb(k))
        if s.lilac is not None:
            c=s.lilac[W]; t=L[1][1]; N=t.shape[0]; tt=t[np.ix_(np.arange(y0,y1)%N,np.arange(x0,x1)%N)]; a=np.clip((c-tt)/.5+.5,0,1)*np.clip(c*30,0,1); a=.6*c+.4*a; out*=1-a[...,None]*(1-rgb('#7d45c4'))
        return np.clip(out,0,1)
from world import even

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
    """a young birch as it stands, laid along direction d (unit), k = length of the shadow for one point of height: one stem, few clear branches"""
    q=random.Random(seed); n=(-d[1],d[0]); P=lambda a,u:(x+d[0]*u*k+n[0]*a,y+d[1]*u*k+n[1]*a); z=max(1.,h/26); out=[ribbon(curve([P(0,0),P(.5*z,h*.5),P(-.3*z,h)],5),2.1*z,.6*z)]
    for i in range(5):
        u=h*(.34+.125*i); sd=(-1)**i; l=h*(.33-.035*i)*q.uniform(.9,1.1); zb=min(z,1.7); out.append(ribbon(curve([P(0,u),P(sd*l*.42,u+l*.42),P(sd*l*.66,u+l*.95)],5),1.25*zb,.45*zb))
        if h>50:
            out.append(ribbon(curve([P(sd*l*.42,u+l*.42),P(sd*l*.95,u+l*.62)],3),.9*zb,.35)); out.append(ribbon(curve([P(sd*l*.56,u+l*.68),P(sd*l*.36,u+l*1.12)],3),.8*zb,.3)); out.append(ribbon(curve([P(sd*l*.68,u+l*.5),P(sd*l*1.0,u+l*.98)],3),.7*zb,.3))
    return out
def withy(b,x,y,h,seed):
    b.g+=1.5*np.exp(-(((b.X-x)**2+(b.Y-y)**2)/13)); b.g-=.9*np.exp(-((np.hypot(b.X-x,b.Y-y)-6.2)/1.3)**2)          # the small mound pressed round its foot
    d,k=b.way(x,y); b.shade(withy_shape(x,y,h,seed,d,min(1.75,max(.9,k))),.3,.85 if not b.lamp else .7)
    b.withies=getattr(b,'withies',[])+[(x,y,h,seed)]
def withy_top(s,b):
    """the twigs themselves, leaning a little towards the upper right, foot in the mound"""
    for x,y,h,q in getattr(b,'withies',[]):
        s.at(x,y); W=withy_shape(x,y,h*.62,q,(.42,-.91),1.)
        for w in W[1:]: s.area(w,'#6d3a3a',rough=.03)
        s.area(W[0],'#efe4d6',edge=.55,edge_colour='#4a2f3a',rough=.03); s.area(oval(x,y+.6,1.9,1.3),'#5b3a3c',rough=.03)
    s.here=None
def crown_big(b,x,y,r,seed,first=False,up=26):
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
        a0,a1=64,371; b.groove([lobed(x,y,r,seed,9,.085,a0,a1,off=-i*4.0) for i in range(4)],1.25,2.6)
        ty=y-up; A,B,C_=limbs(x-3,ty,x,y,r-13,seed,8,(168,372),3); b.groove(A,2.5,3.4); b.groove(B,1.6,2.5); b.groove(C_,1.0,1.8); b.groove([oval(x-3,ty,3,3)],3,3)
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
def nora(b,at,way,k=1.1,stir=0):
    """kneeling on both knees, bent forward over the twig she sets; soles of her boots turned up behind her. at: the sand between her knees"""
    n=math.hypot(*way); f=(way[0]/n,way[1]/n); r=(-f[1],f[0])
    P=lambda a,s_: (at[0]+(f[0]*a+r[0]*s_)*k, at[1]+(f[1]*a+r[1]*s_)*k)
    def cap(L,mat,**o):
        q=[]
        for a,b_ in L: q.append((*P(a[0],a[1]),a[2]*k,a[3]*k,*P(b_[0],b_[1]),b_[2]*k,b_[3]*k))
        return b.capsules(q,mat,thrown=True,**o)
    SO=[(-43,0),(-44,-4.2),(-49,-4.8),(-54,-3.6),(-60,-4.9),(-66,-5),(-71,-2.8),(-72.5,.4),(-70,3.6),(-64,4.8),(-58,4),(-53,3.3),(-48,4.4),(-44,3.8)]
    feet=[[P(a,s_*sg+16*sg) for a,s_ in SO] for sg in (-1,1)]
    for q in feet: b.press([cv2.convexHull(np.float32(q)).reshape(-1,2)],2.4,.35,1.)
    b.press([oval(*P(11,-20),11,11),oval(*P(11,20),11,11)],2.6,.35)
    cap([((8,-20,9,8.5),(-36,-16,9,6.8)),((8,20,9,8.5),(-36,16,9,6.8))],'jeans',crease=.4)                               # calves, folded under her
    cap([((-30,-16,9.5,7.6),(-46,-16,10,6.0)),((-30,16,9.5,7.6),(-46,16,10,6.0))],'boot')                                   # boot legs
    for q in feet: b.slab(q,17,'sole')
    cap([((11,-18,13,9),(-15,-9,40,12.5)),((11,18,13,9),(-15,9,40,12.5)),((-17,-7,44,13.5),(-17,7,44,13.5))],'jeans',smooth=.9,crease=.5)       # thighs, seat
    cap([((-9,-3,54,15),(18,0,74,15.5)),((-9,3,54,15),(18,0,74,15.5)),((21,-12,78,10),(21,12,78,10))],'coat',smooth=2.0,crease=.45,seed=3)
    cap([((21,-15,78,9.2),(41,-23,58,7.2)),((41,-23,58,7.2),(60,-6-stir,25,5.6)),((21,15,78,9.2),(44,25,60,7.2)),((44,25,60,7.2),(66,13-stir,33,5.6))],'coat',smooth=1.8,crease=.45,seed=5)
    cap([((20,-9,88,6),(12,0,90,7)),((12,0,90,7),(20,9,88,6))],'coat',smooth=1.2,crease=.3)                                # the hood on her back
    cap([((60,-6-stir,25,4.0),(65.5,-4-stir,20,4.1)),((66,13-stir,33,4.0),(71.5,10.5-stir,29,4.1))],'skin')
    cap([((33,0,97,9.8),(27,1,96,7.5)),((27,2,98,4.4),(14,5,99,3.8)),((14,5,99,3.8),(4,8,92,3.0)),((4,8,92,3.0),(-4,9,88,1.8))],'hair')
    cap([((37,0,100,11.4),(42,0,98,10.4))],'hat'); cap([((33.5,0,113,3.6),(34,.4,113,3.6))],'hat')
    S=lambda pts,w=.7,d=-.35,on=None: b.seam([P(*q) for q in (curve(pts,8) if len(pts)>2 else pts)],w,d,on); C=['coat']
    S([(-24,-15),(-22,0),(-24,15)],1.5,-.42,C); S([(-20,-16),(-18.6,0),(-20,16)],.5,-.25,C)                                # hem
    S([(-22,0),(-8,.6),(6,0)],.6,-.30,C); S([(12,-16),(7,-8),(6,0),(7,8),(12,16)],.7,-.32,C)
    S([(24,-7),(16,-9.5),(7.5,-5),(6,0),(7.5,5),(16,9.5),(24,7)],.9,-.42,C)                                              # rim of the hood
    S([(28,-9.5),(21,-14),(13,-19.5)],.8,-.42,C); S([(28,9.5),(21,14),(13,19.5)],.8,-.42,C)
    S([(56,-12.5-stir),(59,-2-stir)],1.6,-.40,C); S([(62,19-stir),(65,8-stir)],1.6,-.40,C)                                 # cuffs
    for q in ([(-14,-13),(-8,-7),(-1,-5)],[(-15,12),(-7,8),(0,8)],[(36,-27),(41,-23),(42,-17)],[(39,29),(44,25),(46,19)],[(3,-13),(-2,-9),(-4,-3)]): S(q,1.2,-.24,C)
    for q in ([(-14,-12),(-10,-13),(-5,-12)],[(18,3),(12,6),(8,11)],[(48,-19),(52,-14)],[(52,24),(57,19)]): S(q,1.1,.18,C)
    J=['jeans']; S([(-32,0),(-24,0)],.8,-.5,J)
    for sg in (-1,1):
        S([(-31,4*sg),(-25.5,4*sg),(-25.5,11.5*sg),(-30,12*sg)],.6,-.34,J); S([(4,26*sg),(8,17*sg)],.9,-.32,J); S([(-2,27*sg),(1,20*sg)],.8,-.26,J)
        so=['sole']; q=[(a,s_*sg+16*sg) for a,s_ in SO]; b.seam([P(*z) for z in q+q[:1]],1.5,-.50,so); S([(-50.6,11.6*sg),(-50.6,20*sg)],1.3,-.5,so)
        for i in range(5): S([(-55.5-i*3.1,(12.4)*sg),(-57-i*3.1,16*sg),(-55.5-i*3.1,19.6*sg)],.9,-.36,so)
        for i in range(2): S([(-45.6-i*2.4,12.8*sg),(-45.6-i*2.4,19.2*sg)],.8,-.36,so)
        S([(-33,10*sg),(-33,22*sg)],.9,-.42,['boot'])
    for i in range(-4,5): S([(30,i*2.6),(37,i*3.0),(51,i*2.0)],.5,-.24,['hat'])
    S([(47,-9),(49.8,0),(47,9)],.8,-.42,['hat'])
    for i in range(7): S([(26-i*4,-2+i*1.1),(24-i*4,1.8+i*1.1),(26-i*4,5.6+i*1.1)],.6,-.32,['hair'])
    b.grip=[(P(67,-3.6-stir),1),(P(73,10.4-stir),1)]; return P
def nora_twig(b,s,foot,lean,length=92,seed=5):
    """the birch she sets: its shade (s None), then stem, bark and branches, and her fingers closed round it"""
    lean=np.float32(lean)/np.hypot(*lean); W=withy_shape(*foot,length,seed,tuple(lean),1.); n=np.float32([-lean[1],lean[0]])
    if s is None:
        d,k=b.way(*foot); b.g+=2.4*np.exp(-(((b.X-foot[0])**2+(b.Y-foot[1])**2)/44)); b.g-=1.2*np.exp(-((np.hypot(b.X-foot[0],b.Y-foot[1])-10)/1.8)**2)
        b.shade([q+np.float32(d)*np.clip(((q-foot)@lean)[:,None]*.34*min(k,2.6),0,99) for q in W],.35,.9); return
    s.at(foot[0]+30,foot[1])
    for q in W[1:]: s.area(q,'#7a3a3a',rough=.03)
    s.area(W[0],'#f4e9da',edge=.8,edge_colour='#4a2f3a',rough=.03); r_=random.Random(3)
    for i in range(12): c=np.float32(foot)+lean*(9+i*6.2); a=r_.choice((-1,1)); s.line([c+n*a*1.9,c+n*a*(-.2)+lean*.8],1.0,'#2a2342')
    for (gx,gy),_ in b.grip:
        g=np.float32([gx,gy]); g=np.float32(foot)+lean*((g-foot)@lean); s.at(gx+6,gy+4)
        for i in range(4): c=g+lean*(i-1.5)*2.45; s.area(ribbon([c+n*3.6,c-n*2.7],2.5,2.1),'#e2a580',edge=.5,edge_colour='#6d3a3a',rough=.03); s.area(oval(*(c-n*2.2),.7,.6),'#f7d3b4',rough=.03)
        s.area(ribbon([g+n*4.4-lean*4.4,g+n*.4-lean*5.6],2.8,2.3),'#d8966f',edge=.5,edge_colour='#6d3a3a',rough=.03)
    s.here=None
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
    """a flowering sprig of sea lavender with its leaves; it grows along turn from its foot at x, y"""
    q=random.Random(seed); D=[]
    def go(px,py,a,l,g):
        e=(px+l*math.cos(a),py+l*math.sin(a)); m=((px+e[0])/2+q.uniform(-.6,.6),(py+e[1])/2+q.uniform(-.6,.6)); D.append(('l',[(px,py),m,e],(1.9,1.3,1.0)[g]))
        if g==2:
            for i in range(5): u=.18+i*.2; o=1.5; D.append(('f',(px+(e[0]-px)*u+math.sin(a)*o*(1 if math.sin(a)*0+a>0 else -1),py+(e[1]-py)*u-math.cos(a)*o*(1 if a>0 else -1)),a+(.6 if a<0 else -.6)))
        elif g==0:
            for u,sd,l2 in ((.55,-.85,12),(.72,.80,12),(1,-.42,11),(1,.36,12)): go(px+(e[0]-px)*u,py+(e[1]-py)*u,a+sd,l2,1)
        else:
            for sd in (-.55,.05,.6): go(*e,a+sd,q.uniform(7,9),2)
    go(0,0,0,20,0); f=lambda p: turned([p],x,y,turn,k)[0]; a0=math.radians(turn)
    leaf=[(0,0),(4,-2.4),(10,-3.4),(14.5,-2),(16.5,0),(14.5,2),(10,3),(4,1.6)]; LV=[(1,0,58),(2,0,-62),(0,0,22)]
    LS=[turned(curve([*turned(leaf,a,b_,c),turned(leaf,a,b_,c)[0]],4),x,y,turn,k) for a,b_,c in LV]
    if s is None:
        for d in D: d[0]=='l' and lies(b,ribbon([f(p) for p in d[1]],d[2]*k,d[2]*k*.8),1.2)
        lies(b,LS,1.2); return
    for i,l in enumerate(LS): s.area(l,('#5d8a52','#4b7546','#6f9a5c')[i],edge=.6,edge_colour='#2f4a3a',rough=.04); a,b_,c=LV[i]; s.line(turned(turned([(1,0),(14,0)],a,b_,c),x,y,turn,k),.7,'#b9cf96')
    s.strokes([([f(p) for p in d[1]],d[2]*k*.9,'#44663c',d[2]*.7*k) for d in D if d[0]=='l'])
    F=[d for d in D if d[0]=='f']
    for i,d in enumerate(F):
        o=oval(*f(d[1]),2.3*k,1.45*k,turn=math.degrees(d[2]+a0)); c=(1.,.62,.82,.45)[i%4]
        if hasattr(s,'seventh'): s.seventh(o,c)
        else: s.area(o,'#a064c8',rough=.0)
def rule(b,s,x,y,turn,k=1):
    """a folding rule, opened in three, with its figures"""
    P=[(-22,-17),(20,-19),(-20,3),(22,2),(-16,21)]; W=9.6
    for i in range(3):
        a,c=np.float32(P[i]),np.float32(P[i+1]); q=turned(ribbon([a,c],W),x,y,turn,k)
        if s is None: lies(b,q,2.4); continue
        s.area(q,('#ffd75c','#fff0bd','#ffd75c')[i],edge=.9,rough=.04); e=c-a; L_=np.hypot(*e); e/=L_; n=np.float32([-e[1],e[0]]); up=-1 if n[1]>0 else 1
        for j in range(1,19):
            c0=a+e*L_*j/19; h=(3.4 if j%5==0 else 1.9); s.line(turned([c0+n*up*W*.47,c0+n*up*(W*.47-h)],x,y,turn,k),.7,'#2a2342' if j%5 else '#c2352a')
        ang=math.degrees(math.atan2(e[1],e[0])); ang=ang-180 if ang>90 else ang+180 if ang<-90 else ang
        for u,tx in ((.28,('4','4','5')[i]+'0'),(.72,('4','4','5')[i]+'5')):
            tx=(('20','25'),('35','30'),('40','45'))[i][0 if u<.5 else 1]; m=turned([a+e*L_*u-n*up*1.0+[0,2.9]],x,y,turn,k)[0]; s.words(tx,('Josefin Sans',700),7.6*k,float(m[0]),float(m[1]),'#2a2342','middle',turn=ang+turn,tremble=0)
    if s is not None:
        for p in P[1:3]: s.area(oval(*turned([p],x,y,turn,k)[0],2*k,2*k),'#7f8fa8',edge=.6,rough=.03)
def ticket(b,s,x,y,turn,k=1):
    """a rail ticket out of Bremen: its route, stop by stop, and a hole where it was punched"""
    q=[(-26,-17),(26,-17),(26,-3),(24,0),(26,3),(26,17),(-26,17),(-26,3),(-24,0),(-26,-3)]
    if s is None: lies(b,turned(q,x,y,turn,k),1.2); return
    T=lambda p: turned(p,x,y,turn,k); s.area(T(q),'#fdf3da',edge=.9,rough=.03); s.area(T([(-26,-17),(26,-17),(26,-5),(-26,-5)]),'#c8402f',rough=.03)
    m=T([(0,-7.6)])[0]; s.words('Bremen',('Josefin Sans',700),10.5*k,float(m[0]),float(m[1]),'#fff4dc','middle',turn=turn,tremble=0)
    R=curve([(-20,5),(-10,5),(-4,.5),(6,.5),(12,6),(20,6)],5); s.line(T(R),1.6*k,'#2c5c90')
    for p in ((-20,5),(-10,5),(6,.5)): s.area(T(oval(*p,1.7,1.7)),'#fdf3da',edge=.9,edge_colour='#2c5c90',rough=.02)
    s.area(T(oval(20,6,2.7,2.7)),'#c8402f',edge=.8,rough=.02); s.line(T([(-20,12),(-4,12)]),1.1*k,'#8b98bf'); s.line(T([(1,12),(12,12)]),1.1*k,'#8b98bf')
def flask(b,s,x,y,turn,k=1):
    """tea from her own kitchen: a day at home"""
    q=[(-17,-5),(9,-5),(10,-3.6),(18,-3.6),(18,3.6),(10,3.6),(9,5),(-17,5)]; cup=(-9,14)
    if s is None: lies(b,[turned(q,x,y,turn,k),turned(oval(*cup,6,6),x,y,turn,k)],5); return
    T=lambda p: turned(p,x,y,turn,k)
    s.area(T(ribbon([(-17,0),(9,0)],10)),'#2f7a72',edge=.9,rough=.04); s.area(T(ribbon([(-16,2.4),(8.5,2.4)],2.4)),'#9ad2b4',rough=.03); s.area(T(ribbon([(-17,-3.4),(9,-3.4)],2.6)),'#1d4a56',rough=.03); s.area(T(ribbon([(-9,0),(-6.6,0)],10)),'#f3e6c8',rough=.03)
    s.area(T(ribbon([(9,0),(13,0)],8.4)),'#d3dce0',edge=.7,rough=.03); s.area(T(ribbon([(13,0),(18,0)],6.4)),'#c8402f',edge=.8,rough=.03)
    s.area(T(oval(*cup,6,6)),'#c8402f',edge=.9,rough=.03); s.area(T(oval(*cup,4.6,4.6)),'#f7e6d0',rough=.03); s.area(T(oval(*cup,4,4)),'#9a4a22',rough=.03); s.line(T([(-10.6,12.4),(-8.6,11.6)]),1.*k,'#f0b07a')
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

def lantern_side(b,x,y,turn=0,k=1.):
    """a storm lantern leaning back in a little mound of sand; x, y: its flame"""
    b.g+=2.6*np.exp(-(((b.X-x)/(17*k))**2+((b.Y-y-16*k)/(9*k))**2)); 
    if not b.lamp: lies(b,[turned([(-12,-8),(12,-8),(13,24),(-13,24)],x,y,turn,k),turned([(-8,-24),(8,-24),(9,-6),(-9,-6)],x,y,turn,k)],9*k)
def lantern_side_top(s,x,y,lit=False,turn=0,k=1.):
    T=lambda p: turned(p,x,y,turn,k); red,hi,dk=('#b23a30','#e0705a','#6d2030') if not lit else ('#a8402e','#ffb45e','#4a1c2c'); s.here=None; o=dict(rough=.03)
    tube=lambda sg: curve([(sg*5,-20),(sg*13,-15),(sg*14.5,0),(sg*13.5,13),(sg*9,17)],6)
    s.line(T(curve([(-12,-13),(-17,-27),(-8,-39),(8,-39),(17,-27),(12,-13)],8)),1.7*k,dk if not lit else '#d58a4a')
    if lit: s.area(T(oval(0,0,22,20)),'#ffd87c',soft=5*k,strength=.9,**o)
    for sg in (-1,1): s.line(T(tube(sg)),3.6*k,dk); s.line(T(np.float32(tube(sg))+[.5,-.2]),2.2*k,red if not lit else '#e07a40')
    glass=T(curve([(-6,-10),(-10.4,-2),(-9,7),(-5.6,11),(5.6,11),(9,7),(10.4,-2),(6,-10),(-6,-10)],6))
    s.area(glass,'#cfe3e2' if not lit else '#ffe9a0',edge=.8,edge_colour=dk,**o)
    if lit: s.area(T(oval(0,0,7,8)),'#fff8dc',soft=1.6*k,**o)
    s.area(T(curve([(0,-9 if lit else -5),(2.6,-1),(2.9,4),(0,7),(-2.9,4),(-2.6,-1),(0,-9 if lit else -5)],6)),'#ffb52e' if lit else '#f0c060',**o); s.area(T(curve([(0,-3),(1.4,2),(0,5.6),(-1.4,2),(0,-3)],5)),'#fffdf0',**o)
    s.line(T([(-6.8,-6),(-7.6,3)]),1.3*k,'#ffffff'); s.line(T([(-10,-1),(10,-1)]),.8*k,dk)
    s.area(T([(-8,11),(8,11),(11,15),(-11,15)]),red,edge=.6,**o); s.area(T(curve([(-14,15),(14,15),(15,24),(9,27.5),(-9,27.5),(-15,24),(-14,15)],3)),red,edge=.8,edge_colour=dk,**o); s.area(T([(-12,17),(12,17),(12.4,19.4),(-12.4,19.4)]),hi,**o); s.area(T(oval(9,16,2.5,1.8)),hi,edge=.6,**o)
    s.area(T([(-7,-10),(7,-10),(8.6,-15),(-8.6,-15)]),dk,**o); s.area(T([(-7,-15),(7,-15),(5.4,-22),(-5.4,-22)]),red,edge=.7,edge_colour=dk,**o); s.area(T(curve([(-8,-22),(8,-22),(5,-27),(0,-28.6),(-5,-27),(-8,-22)],4)),hi,edge=.7,edge_colour=dk,**o)
    for u in (-3.5,0,3.5): s.area(T(oval(u,-18.6,.9,1.5)),dk if not lit else '#ffdf90',**o)
def tracks(b,p,step=13,seed=2):
    q=random.Random(seed); p=np.float32(curve(p,12)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=[]
    for i in range(int(d[-1]/step)):
        u=i*step; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); x2,y2=np.interp(u+2,d,p[:,0]),np.interp(u+2,d,p[:,1]); a=math.atan2(y2-y,x2-x+1e-6); o=(-1)**i*2.2; x-=math.sin(a)*o; y+=math.cos(a)*o
        for sd in (-.62,0,.62): L.append([(x,y),(x+5.2*math.cos(a+sd),y+5.2*math.sin(a+sd))])
    b.groove(L,.75,1.7)

# ================= 34 trees of a planting plan, each kind by its own sign
def tree_plan(b,x,y,r,kind,species,seed):
    """kind: how far it is drawn. worth: finished; maybe: half raked; left: a seedling; way: a twig stands in it; over: smoothed by the tide"""
    q=random.Random(seed); G=lambda L,w,d,**k: L and b.groove(L,w,d,**k); P=lambda a,u: (x+u*math.cos(a),y+u*math.sin(a)); two=6.28318; ph=q.uniform(0,6)
    if kind=='over': b.groove([lobed(x,y,r,seed,q.choice((5,6,8)),.13)],2.0,1.25,berm=.15); b.groove([[P(ph+i*2.1,r*.15),P(ph+i*2.1+.2,r*.6)] for i in range(3)],1.6,.8,berm=.1); return
    if kind=='left':
        n=q.choice((4,5,6)); G([[P(ph+two*i/n,r*.25),P(ph+two*i/n+.25,r*q.uniform(.75,1.1))] for i in range(n)],.95,1.7); return
    if kind=='way': b.groove([lobed(x,y,r,seed,q.choice((6,7,8)),.12,ph*50,ph*50+q.uniform(250,345))],1.1,1.8); withy(b,x,y,24+q.random()*5,seed); return
    half=kind=='maybe'; s0=q.uniform(0,360); arc=(s0,s0+(205 if half else 360)); inn=lambda a: not half or ((math.degrees(a)-s0)%360)<205
    w,d=(1.05,1.8) if half else (1.3,2.4)
    if species=='oak':
        G([lobed(x,y,r,seed,7,.20,*arc)],w,d); A,B,C_=limbs(x,y,x,y,r*1.02,seed,5,deep=3); A,B,C_=[[l for l in Q if inn(math.atan2(l[-1][1]-y,l[-1][0]-x))] for Q in (A,B,C_)]; G(A,w*1.25,d*1.1); G(B,w*.8,d*.8); G(C_,w*.6,d*.6)
    elif species=='pine':
        n=22; G([[P(ph+two*i/n,r*(.24 if i%2 else .46)),P(ph+two*i/n+q.uniform(-.04,.04),r*(1.04 if i%2 else .84))] for i in range(n) if inn(ph+two*i/n)],w*.85,d); G([oval(x,y,r*.13,r*.13)],w,d)
    elif species=='birch':
        for i in range(8):
            a=ph+two*i/8
            if inn(a): G([np.float32([P(a+u,r*(.94+.09*math.sin(4.4*u+1.1))) for u in np.linspace(0,.56,7)])],w*.8,d*.8)
        A,B,_=limbs(x,y,x,y,r*.95,seed,4,deep=2); G(A+B,w*.7,d*.8); G([oval(*P(q.uniform(0,6.28),r*q.uniform(.35,.8)),.5,.5) for i in range(9)],w*.8,d*.8)
    elif species=='willow':
        n=15; G([np.float32([P(ph+two*i/n+u*u*1.25,r*(.16+.88*u)) for u in np.linspace(0,1,9)]) for i in range(n) if inn(ph+two*i/n)],w*.8,d*.95)
    elif species=='apple':
        G([lobed(x,y,r,seed,9,.10,*arc)],w,d); A,_,_=limbs(x,y,x,y,r,seed,4,deep=1); G(A,w,d)
        for i in range(6):
            a=ph+two*i/6
            if inn(a): G([oval(*P(a,r*.64),1.5,1.5)],w*.8,d)
    elif species=='lime':
        G([lobed(x,y,r,seed,11,.09,*arc),lobed(x,y,r*.74,seed+1,8,.10,*arc)],w,d*.95); G([lobed(x,y,r*.46,seed+2,6,.12,*arc)],w*.8,d*.8); G([oval(x,y,1,1)],w*1.3,d)
    elif species=='beech':
        G([lobed(x,y,r,seed,13,.06,*arc)],w,d)
        for i in range(-3,4):
            u=i*r*.25; h=math.sqrt(max(0,(r*.86)**2-u*u)); G([[(x+u-h*.35,y+h*.8),(x+u+h*.35,y-h*.8)]] if not half or i%2 else [],w*.7,d*.7)
    elif species=='alder':
        for a,c,k in ((-.42,-.3,.62),(.46,-.22,.56),(.0,.45,.60)): G([lobed(x+a*r,y+c*r,r*k,seed+int(k*50),6,.13,*arc)],w*.9,d*.9); G([oval(x+a*r,y+c*r,.8,.8)],w,d)
    elif species=='hedge':
        L_,h=r*1.02,r*.40; tn=q.uniform(-25,25); top=[(-L_+2*L_*i/12,-h+(-1)**i*1.3) for i in range(13)]; bot=[(L_-2*L_*i/12,h+(-1)**i*1.3) for i in range(13)]
        o=turned(top+bot,x,y,tn); G([np.vstack([o,o[:1]])[:(17 if half else 27)]],w,d); G([turned([(-L_*.85+L_*1.7*i/7,-h*.45),(-L_*.85+L_*1.7*(i+.5)/7,h*.45)],x,y,tn) for i in range(4 if half else 8)],w*.7,d*.8)
SPECIES=('oak','pine','birch','willow','apple','lime','beech','alder','hedge')
def grove(b,area,big,trail=None,counts=(10,6,6,7,5),over_at=None,sizes=(18,11.5,11.5,5.5,11.5),seed=12,tries=5000,gap=5):
    """34 different trees set close, like groves; area(x,y,r) says where one may stand"""
    rnd=random.Random(seed); pts=[]; out=[]; K=[]
    for kd,n,r in zip(('worth','way','maybe','left','over'),counts,sizes): K+=[(kd,r*(rnd.uniform(.80,1.22) if kd=='worth' else rnd.uniform(.88,1.14))) for _ in range(n)]
    order={'worth':0,'over':1,'way':2,'maybe':3,'left':4}; K.sort(key=lambda k:(order[k[0]],-k[1])); sp={'worth':['oak','willow','pine','lime','birch','apple','beech','alder','hedge','oak'],'maybe':['pine','oak','birch','willow','lime','apple']}; c={}
    x0,x1,y0,y1=area.box
    for i,(kd,r_) in enumerate(K):
        best=None
        for t_ in range(tries):
            if kd=='over' and over_at: x,y=rnd.uniform(*over_at[0]),rnd.uniform(*over_at[1])
            else: x,y=rnd.uniform(x0+r_,x1-r_),rnd.uniform(y0+r_,y1-r_)
            if not area(x,y,r_): continue
            if trail is not None and np.hypot(*(trail-[x,y]).T).min()<r_+10: continue
            g=[math.hypot(x-a,y-q)-r_-rr-(gap+2 if rr>40 else gap) for a,q,rr in list(big)+pts]
            if min(g)<0: continue
            sc=sum(sorted(g)[:3])+rnd.uniform(0,30)
            if best is None or sc<best[0]: best=(sc,x,y)
            if t_>1200 and best: break
        if best is None: print('no room for',kd); continue
        _,x,y=best; pts.append((x,y,r_)); j=c[kd]=c.get(kd,-1)+1; tree_plan(b,x,y,r_,kd,sp.get(kd,['oak'])[j%len(sp.get(kd,['oak']))],seed*10+i); out.append((x,y,r_,kd))
    return out
def boots(b,path,step=33,size=26,start=0,skip=()):
    """her prints, left and right in turn, along a way"""
    p=np.float32(curve(path,14)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; k=size/28
    for i in range(int((d[-1]-start)/step)+1):
        if i in skip: continue
        u=start+i*step; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); x2,y2=np.interp(u+4,d,p[:,0]),np.interp(u+4,d,p[:,1])
        if (x2,y2)==(x,y): x2,y2=2*x-np.interp(u-4,d,p[:,0]),2*y-np.interp(u-4,d,p[:,1])
        a=math.degrees(math.atan2(y2-y,x2-x)); sd=(-1)**i; T=lambda q: turned(np.float32(q)*[1,sd],x-math.sin(math.radians(a))*sd*4.6,y+math.cos(math.radians(a))*sd*4.6,a+sd*5,k)
        b.press([T(SOLE_BALL),T(SOLE_HEEL)],2.3,.4,1.2); b.groove([T([(-1+j*3.3,-3.2),(0+j*3.3,3)]) for j in range(4)]+[T([(-11.6+j*2.6,-2.4),(-11.6+j*2.6,2.4)]) for j in range(2)],.55,-.7,wob=0,berm=0)
SOLE_BALL=[(-4,-2.9),(0,-3.9),(5,-4.8),(9,-4.6),(12.6,-2.8),(13.8,0),(12.8,2.8),(9.5,4.2),(5,4.2),(0,3.2),(-4,2.6)]
SOLE_HEEL=[(-14,0),(-13,-2.7),(-10.5,-3.5),(-6.6,-3.2),(-6.6,3.0),(-10.5,3.4),(-13,2.7)]
# ================= the wrack line
def bladderwrack(b,s,x,y,turn,k=1,seed=1):
    q=random.Random(seed); D=[]
    def go(px,py,a,l,g):
        e=(px+l*math.cos(a),py+l*math.sin(a)); m=((px+e[0])/2+q.uniform(-1.4,1.4),(py+e[1])/2+q.uniform(-1.4,1.4)); D.append((g,[(px,py),m,e],a))
        if g<3:
            for sd in (-1,1): go(*e,a+sd*q.uniform(.42,.78),l*q.uniform(.72,.98),g+1)
    go(0,0,0,11,0); T=lambda p: turned(p,x,y,turn,k)
    if s is None:
        for g,l,a in D: lies(b,ribbon(T(l),(2.6,2.4,2.2,2.2)[g]*k,(2.2,2.2,2.2,1.2)[g]*k),1.2)
        return
    for g,l,a in D: s.area(ribbon(T(curve(l,4)),(2.6,2.5,2.4,2.6)[g]*k,(2.4,2.4,2.4,1.3)[g]*k),('#4a4426','#665c2a','#86762f','#a08f42')[g],rough=.05,edge=.45)
    for g,l,a in D:
        if g in (1,2): 
            for sd in (-1,1): c=(l[1][0]-math.sin(a)*1.5*sd,l[1][1]+math.cos(a)*1.5*sd); s.area(oval(*T([c])[0],1.5*k,1.25*k),'#cdb65c',rough=.04)
def mussel(b,s,x,y,turn,k=1,seed=1):
    o=T_=turned(curve([(-8,.6),(-5,-2.4),(1,-3.6),(6,-3),(8,0),(6,2.9),(0,2.6),(-8,.6)],5),x,y,turn,k)
    if s is None: lies(b,o,2.2); return
    s.area(o,'#2f3a63',edge=.6,rough=.05); s.area(turned(oval(2.4,-.4,4,1.9),x,y,turn,k),'#6f7fb0',rough=.05); s.line(turned([(-6,.4),(0,1.3),(6,1.2)],x,y,turn,k),.7,'#c9cfe6')
def razor(b,s,x,y,turn,k=1,seed=1):
    o=turned(ribbon(curve([(-15,0),(0,-1.6),(15,0)],6),5,4.6),x,y,turn,k)
    if s is None: lies(b,o,1.6); return
    s.area(o,'#c9a878',edge=.6,rough=.05); s.line(turned(curve([(-13,-1.2),(0,-2.7),(13,-1.2)],6),x,y,turn,k),1.1,'#f6ead0'); 
    for u in (-9,-2,5,11): s.line(turned([(u,-3),(u+1,1.8)],x,y,turn,k),.6,'#8d6b4c')
def cockle(b,s,x,y,turn,k=1,seed=1):
    o=turned(curve([(-5,2),(-4.4,-2.4),(0,-4.8),(4.4,-2.4),(5,2),(0,3.8),(-5,2)],5),x,y,turn,k)
    if s is None: lies(b,o,2.4); return
    s.area(o,'#f6ead6',edge=.6,rough=.05); [s.line(turned([(0,3.2),(u*4.2,-3.6+abs(u)*2.4)],x,y,turn,k),.55,'#c39a86') for u in (-.8,-.4,0,.4,.8)]

def sheet_lay(b,x,y,w=126,h=150):
    """her clipboard: board, sheet, clip"""
    q=lambda w_,h_,dy=0: [(x-w_/2,y-h_/2+dy),(x+w_/2,y-h_/2+dy),(x+w_/2,y+h_/2+dy),(x-w_/2,y+h_/2+dy)]
    if b.lamp: lies(b,q(w+8,h+10),2.6)
    b.slab(q(w+8,h+10),1.7,'board'); b.slab(q(w,h,3),.4,'paper',1.7); b.capsules([(x-17,y-h/2-1,5,3.4,x+17,y-h/2-1,5,3.4)],'iron'); b.capsules([(x-8,y-h/2-6,5,2.2,x+8,y-h/2-6,5,2.2)],'iron')
    u,v=b.X-(x-w/2-4),(y+h/2+5)-b.Y; nz=b.n(30,64)+.25*b.n(12,65); lft=u-(3.2+5.6*nz*np.clip((b.Y-y+h*.18)/(h*.4),0,1.4)); low=v-(2.6+4.6*(b.n(34,66)+.25*b.n(12,67))*np.clip((x+w*.18-b.X)/(w*.4),-.2,1.3))        # the wind has blown sand over its left and its lower edge
    e=np.minimum(lft+.8*b.n(5,68),low+.8*b.n(5,69)); on=(u>-1)&(v>-1)&(e<0)&(b.X<x+w/2+4)&(b.Y>y-h/2-5); b.o[on]=0; sm_=np.clip((e+.4)/3.5,0,1); b.extra=np.where((u>-9)&(v>-9)&(b.X<x+w/2+4)&(b.Y>y-h/2+14),b.extra*sm_,b.extra); b.g+=np.where((u>-7)&(v>-7)&(b.X<x+w/2+4)&(b.Y>y-h/2-3),1.9*np.exp(-((e+2.6)/3.2)**2),0)*np.clip((b.Y-y+h/2)/40,0,1)
def sheet_draw(s,state,x,y,w=126,h=150):
    """what the sheet carries in each state. The app writes the task into the upper part, x-w/2+23 .. x+w/2-3, five lines of 18 points from y-h/2+17"""
    X,Y=x-w/2,y-h/2+3; z_=random.Random(9)
    for i in range(120):                                       # single grains, thick at the drift, thin further in
        r_=z_.random()**2.6; a_,c_=((x-w/2+3+r_*30,y-h*.1+z_.random()*h*.58) if i%2 else (x-w/2+2+z_.random()*w*.72,y+h/2-1-r_*20)); s.area(oval(a_,c_,z_.uniform(.35,.8),z_.uniform(.35,.7)),('#c9a27c','#a67f6a','#e2c08e')[i%3],rough=0)
    T=lambda p: np.float32(p)+[X,Y]; L=lambda p,wd,c='#33416f',**k: s.line(T(p),wd,c,**k); q=random.Random(4); foot=h-44
    s.area(T(box(6,16,13,13)),'#fffbee',rough=.02); L([(6,16),(19,16),(19,29),(6,29)],2.3,'#cb3a2a',closed=True,smooth=False); L([(6.4,36),(6.4,foot-9)],2.2,'#cb3a2a')
    L([(8,foot-3),(w-8,foot-3.6)],.9,'#b9bdd6')
    if state=='form':
        for i,(a,c) in enumerate(((22,68),(22,58))):
            yy=foot+9+i*13; s.area(T(box(8,yy-5,9,9)),'#fffbee',edge=1.1,edge_colour='#33416f',rough=.02); L([(9.6,yy-1),(12.2,yy+2.6),(18.4,yy-6.4)],2.0,'#2a2342'); L([(a,yy+2.6),(c,yy+2.6)],1.0,'#8b98bf'); L([(a+1,yy-.4),(a+8,yy-4),(a+13,yy-.2),(a+21,yy-3.6),(a+29,yy-.6)],1.3,'#2c5c90')
        s.area(T(oval(97,foot+17,13,13)),'#f4d9cf',edge=1.5,edge_colour='#cb3a2a',rough=.05); L([(90,foot+19),(95,foot+12),(99,foot+20),(105,foot+13)],1.6,'#cb3a2a')
        L([(8,foot+36),(70,foot+36)],1.1,'#33416f')
    elif state=='sketch':
        g='#3a7550'; o=foot+1
        for a,c,r in ((16,12,10),(35,8,7),(14,33,7.5),(104,10,8)):
            s.area(T(oval(a,c+o,r,r)),'#cfe3b6',edge=1.2,edge_colour=g,rough=.04)
            for i in range(5): u=1.256*i+a; L([(a,c+o),(a+r*.72*math.cos(u),c+o+r*.72*math.sin(u))],.9,g)
        L([(28,25+o),(40,20+o),(52,24+o),(56,35+o)],3.2,'#a8683f'); s.area(T(curve([(34,33+o),(40,28+o),(48,31+o),(46,37+o),(37,38+o),(34,33+o)],4)),'#8fbad8',edge=1.,edge_colour='#2c5c90')
        L([(63,4+o),(93,4+o),(93,38+o),(63,38+o)],1.5,'#cb3a2a',closed=True,smooth=False); L([(63,21+o),(93,21+o)],1.2,'#cb3a2a'); s.line(T(oval(78,21+o,6,6)),1.2,'#cb3a2a',closed=True); s.area(T(oval(108,31+o,4,4)),'#e8913a',edge=1.)
    elif state=='letter':
        o=foot+2; s.area(T([(38,o),(114,o),(114,o+38),(38,o+38)]),'#f3dcae',edge=1.2,rough=.04); L([(38.6,o+.6),(76,o+22),(113.4,o+.6)],1.3,'#7a5a3c',smooth=False)
        s.area(T(box(98,o+20,12,14)),'#8fbad8',edge=1.,rough=.03); s.area(T(curve([(100,o+30),(104,o+26),(108,o+27),(105,o+31),(100,o+30)],3)),'#fffaf0',rough=.02); L([(48,o+27),(76,o+27)],1.3,'#33416f'); L([(48,o+32),(68,o+32)],1.3,'#33416f')
        L([(8,o+30),(12,o+18),(15,o+30),(19,o+20),(23,o+29),(31,o+24)],1.7,'#2a2342')
    else:                                                      # talk: her telephone, three people in it
        o=foot+1; c=T(crayon.box(22,o,78,39)); s.area(c,'#1f2745',edge=1.4,rough=.03)
        for i,(bg,hr,co) in enumerate((('#8fbad8','#4a2a2c','#cb4a36'),('#f0c98a','#8a6a4a','#2f7a72'),('#b9cfae','#2a2342','#e0a53a'))):
            x0=26+i*24.2; s.area(T(box(x0,o+4,21.8,31)),bg,rough=.03); cx=x0+10.9; s.area(T(curve([(cx-9,o+35),(cx-7.6,o+27),(cx,o+24),(cx+7.6,o+27),(cx+9,o+35)],4)),co,rough=.03)
            s.area(T(oval(cx,o+15.6,6,7.4)),hr,rough=.03); s.area(T(oval(cx+.3,o+17.4,4.6,5.6)),'#e9b48f',rough=.03)
def plan_lay(b,x,y,w=186,h=66):
    """a planting plan unrolled on the sand, a roll at each end"""
    q=[(x-w/2,y-h/2+2),(x+w/2,y-h/2-1),(x+w/2,y+h/2-1),(x-w/2,y+h/2+2)]
    if b.lamp: lies(b,q,5)
    b.slab(q,1.6,'paper'); b.capsules([(x+w/2,y-h/2-4,7,7.5,x+w/2,y+h/2+3,7,7.5)],'paper',thrown=True); b.capsules([(x-w/2,y-h/2,4,4.2,x-w/2,y+h/2+4,4,4.2)],'paper',thrown=True)
    for sg in (-1,1): e=(x+w/2,y-1+sg*(h/2+3.6)); b.seam(oval(*e,4.4,2),.9,-.5,['paper']); b.seam(oval(*e,2.2,1),.8,-.5,['paper'])
def plan_draw(s,x,y,w=186,h=66,lettering=True):
    T=lambda p: np.float32(p)+[x-w/2,y-h/2]; g='#3a7550'; q=random.Random(8)
    co=[(8,57),(17,52),(24,55),(29,48),(33,57),(41,54),(47,59),(55,53),(66,51),(72,56),(83,54),(88,59),(97,55),(110,50),(116,54),(121,47),(127,56),(139,54),(146,49),(157,51),(163,44),(170,47),(w-9,41)]; co=[(a*(w-9)/177,(51+(c-51)*.42+3*math.sin(a/31))*h/66) for a,c in co]
    s.area(T(co+[(w-9,h-3),(8,h+1)]),'#b5d3e2',rough=.04); s.line(T(co),1.4,'#2c5c90'); s.line(T(np.float32(co)+[0,4]),.8,'#7fa9c9'); [s.area(T(oval(a*(w/186),h-4,5,1.7,turn=-4)),'#f0e3c2',edge=.7,edge_colour='#2c5c90',rough=.03) for a in (52,78,104)]
    e=w/186
    for i,(a,c,r) in enumerate(((17,15,9.5),(35,11,6.5),(33,30,7.5),(14,36,5.5),(146,12,7.5),(163,17,8.5),(149,32,6.5),(166,35,4.5))):
        a=a*e; s.area(T(lobed(a,c,r,i,7,.14)),('#cfe3b6','#e2ebc2','#b9d6a4')[i%3],edge=1.1,edge_colour=g,rough=.04)
        for j in range(5): u=1.256*j+i; s.line(T([(a,c),(a+r*.7*math.cos(u),c+r*.7*math.sin(u))]),.85,g)
    if lettering: s.words('All 34',('Josefin Sans',700),30,x-w/2+w*.485,y+4,'#2a2342','middle')
def gull(b,s,x,y,turn,flap=0,k=.95,high=20):
    """a black-headed gull in its winter dress, from above, and its shadow on the water"""
    wing=lambda sg: curve([(9,3*sg),(13,12*sg),(17-flap*2,24*sg),(11-flap*5,(38-abs(flap)*4)*sg),(0-flap*9,(53-abs(flap)*7)*sg),(-3-flap*8,(48-abs(flap)*6)*sg),(1-flap*4,36*sg),(2,24*sg),(-4,12*sg),(-8,3*sg)],5)
    body=curve([(25,0),(22,-3.6),(15,-4.6),(6,-5.6),(-6,-4.8),(-16,-2.6),(-16,2.6),(-6,4.8),(6,5.6),(15,4.6),(22,3.6),(25,0)],5); tail=[(-14,-2.6),(-25,-5.4),(-26,0),(-25,5.4),(-14,2.6)]
    T=lambda p,dx=0,dy=0: turned(p,x+dx,y+dy,turn,k)
    if s is None:
        d,c=b.way(x,y) if not b.lamp else ((.82,-.57),1.2); b.shade([T(p,d[0]*high*c,d[1]*high*c) for p in (wing(1),wing(-1),body,tail)],1.3,.8 if not b.lamp else .30); return
    s.at(x,y)
    for sg in (1,-1):
        w=np.float32(wing(sg)); s.area(T(w),'#a9b9d0' if sg*turn<=0 else '#c3cfdf',edge=.7,edge_colour='#4a5a86',rough=.04); 
        tip=np.float32([p for p in w if abs(p[1])>40-abs(flap)*5]); len(tip)>3 and s.area(T(cv2.convexHull(tip).reshape(-1,2)),'#2a2c48',rough=.03)
        s.line(T(curve([(12.6-.0,13*sg),(15.4-flap*2,25*sg),(9.4-flap*5,(38-abs(flap)*4)*sg),(3-flap*8,(47-abs(flap)*6)*sg)],5)),3.0*k,'#fffaf0',end=1.2)
        for i in range(6): u=14+i*5; s.line(T([(-2+i*.7-flap*i*.6,u*sg),(6+i*.6-flap*i*.6,(u-1)*sg)]),.8,'#7f92b3')
        s.line(T(curve([(-7,5*sg),(-2.6,13*sg),(2.4,24*sg),(1.4-flap*4,35*sg)],5)),1.5*k,'#fffaf0')
    s.area(T(tail),'#fffaf0',edge=.7,edge_colour='#7f8fb0',rough=.03); s.area(T(body),'#fffaf0',edge=.7,edge_colour='#6f80a8',rough=.03); s.area(T(curve([(9,-3.6),(2,-4.8),(-10,-2.6),(-10,2.6),(2,4.8),(9,3.6),(9,-3.6)],4)),'#b5c3d8',rough=.04)
    s.area(T([(24,-1.5),(31,0),(24,1.5)]),'#c8352a',edge=.5,rough=.02); [s.area(T(oval(19.6,3.2*sg,1.4,1.1)),'#2a2c48',rough=.02) for sg in (-1,1)]
    s.here=None
def sanderlings(b,s,at,step=0,k=1.):
    """small waders that run before the foam: (x, y, direction) each"""
    for i,(x,y,a) in enumerate(at):
        z=random.Random(i*7+step*31); a=a+z.uniform(-9,9)*(step>0); x+=step*3.2*math.cos(math.radians(a))*(1 if i%2 else -.7); y+=step*3.2*math.sin(math.radians(a))*(1 if i%2 else -.7); T=lambda p: turned(p,x,y,a,k)
        k_=1.08*k; T=lambda p: turned(p,x,y,a,k_); hd=z.uniform(-.35,.35); H=lambda p: turned(p,8.2,0,math.degrees(hd))
        bird=curve([(12.6,0),(11.4,-2.5),(8.4,-2.9),(5.4,-3.6),(0,-5.3),(-6,-4.2),(-12,-1.7),(-17,-1.1),(-17,1.1),(-12,1.7),(-6,4.2),(0,5.3),(5.4,3.6),(8.4,2.9),(11.4,2.5),(12.6,0)],5); bill=H([(3.6,0),(9.6,.2)])
        if s is None:                                       # its shade shows what one does not see from above: the thin legs
            d,c=b.way(x,y); o=T([(-1,0)])[0]; q=np.float32(d)*9*c; b.shade([T(bird)*.94+o*.06+q,ribbon(T(bill)+q,1.6,.8),ribbon([o,o+q*.6],1.1),ribbon([o+[2.4,2.0],o+q*.62+[1,1]],1.1)],.45,.85); continue
        s.at(x,y); s.line(T(bill),1.8*k,'#2a2342',end=.9); s.area(T(bird),'#fffaf0',edge=.7,edge_colour='#5a6588',rough=.03)
        s.area(T(curve([(10.6,0),(8,-1.3),(4,-1.8),(0,-3.6),(-6,-3.0),(-12,-1.1),(-16.4,-.6),(-16.4,.6),(-12,1.1),(-6,3.0),(0,3.6),(4,1.8),(8,1.3),(10.6,0)],4)),'#aab5ca',rough=.04)
        for sg in (-1,1): s.line(T(curve([(1,3.0*sg),(-6,2.7*sg),(-14,.5*sg)],5)),1.2,'#4a5578',end=.6); s.line(T([(2,1.2*sg),(-5,1.3*sg)]),.8,'#7584a6')
        s.here=None
def rake_shade(b,head,to):
    if b.lamp: lies(b,ribbon([head,to],4),6)

# ================= seen from straight above, like all the rest (replaces the lantern and the sprig that stood in side view)
def lantern_lid(b,x,y,turn=24,k=1.):
    """a storm lantern standing in the sand, from above; x, y: its flame. Here its shadow, or by night only the little wall of sand it has pushed up"""
    D=np.hypot(b.X-x,b.Y-y); b.g+=1.7*np.exp(-((D-19.5*k)/2.3)**2)*(1+.35*b.n(9,61)); b.g-=1.2*np.exp(-(D/(17*k))**4)
    if not b.lamp:
        lies(b,[oval(x,y,16.5*k,16.5*k)],4*k); d,c=b.way(x,y); q=np.float32(d)*c; b.shade([oval(x,y,11*k,11*k)+q*8.5*k,cv2.convexHull(np.concatenate([oval(x,y,12*k,12*k)+q*4*k,oval(x,y,10*k,10*k)+q*8.5*k])).reshape(-1,2)],.4,.95)
        b.shade([ribbon(np.float32(turned(LANTERN_WIRE,x,y,turn,k))+q*1.0,1.5*k)],.3,.8)
LANTERN_WIRE=curve([(-15.5,0),(-20.5,-9),(-17,-21),(-6,-27.5),(6,-27.5),(17,-21),(20.5,-9),(15.5,0)],8)
def lantern_lid_top(s,x,y,lit=False,turn=24,k=1.):
    T=lambda p: turned(p,x,y,turn,k); s.here=None; o=dict(rough=.03); arc=lambda r,a,b_: [(r*math.cos(math.radians(u)),r*math.sin(math.radians(u))) for u in np.linspace(a,b_,12)]
    red,hi,dk=('#b5392d','#e8785c','#5a1c2e') if not lit else ('#a43a2b','#f08a4a','#431a2c')
    if lit: s.area(T(oval(0,0,25,25)),'#ffe08a',soft=6*k,strength=.85,**o)
    s.area(T(oval(0,0,16.8,16.8)),red,edge=.9,edge_colour=dk,**o); s.line(T(arc(15.7,-100,20)),1.5*k,hi); s.line(T(arc(15.7,95,190)),1.6*k,dk)          # the tank
    s.area(T(oval(0,0,14.3,14.3)),'#ffdf6c' if lit else '#bcd8dc',edge=.8,edge_colour=dk,**o)                                               # the glass, standing out round the lid
    if lit: s.area(T(oval(0,0,13.2,13.2)),'#fff6cc',soft=1.0*k,**o)
    else: s.line(T(arc(12.4,-80,5)),1.5*k,'#fffdf4'); s.line(T(arc(12.2,120,170)),1.2*k,'#6f9fb8'); s.line(T(arc(12.2,30,60)),1.2*k,'#f3c25a')
    for sg in (-1,1): s.area(T(ribbon([(sg*6,0),(sg*16.6,0)],3.6,4.4)),red,edge=.8,edge_colour=dk,**o); s.area(T(oval(sg*16.4,0,3.0,3.6)),hi,edge=.7,edge_colour=dk,**o)      # the two air pipes
    s.area(T(oval(0,0,8.8,8.8)),red,edge=.9,edge_colour=dk,**o); s.line(T(arc(7.6,-110,15)),1.3*k,hi)
    for i in range(10): a=36*i+18; c,z=math.cos(math.radians(a)),math.sin(math.radians(a)); s.area(T(oval(6.2*c,6.2*z,1.2,.8,turn=a)),'#ffe58c' if lit else '#3a1428',**o)      # its vents
    s.area(T(oval(0,0,4.3,4.3)),hi,edge=.8,edge_colour=dk,**o); s.area(T(oval(0,0,1.4,1.4)),dk,**o)
    s.area(T(oval(9.2,12.6,2.7,2.7)),hi,edge=.7,edge_colour=dk,**o); s.line(T([(7.8,12.0),(10.6,13.2)]),.8*k,dk)                                 # filler cap
    s.line(T(LANTERN_WIRE),2.3*k,dk); s.line(T(np.float32(LANTERN_WIRE)+[.2,-.3]),1.1*k,'#d9b27a' if lit else '#a7b4c4'); s.line(T(arc(27.2,-103,-77)),3.6*k,'#8f5634'); s.line(T(arc(27.6,-101,-79)),1.1*k,'#d79a62')

def lavender_flat(b,s,x,y,turn,k,seed=3):
    """a cut sprig of sea lavender lying on the sand: the stalk, its sprays pressed flat to both sides, one leaf beside it, its shadow right under it. foot at x, y; it lies along turn"""
    q=random.Random(seed); T=lambda p: turned(p,x,y,turn,k); st=curve([(0,0),(12,1.6),(26,.4),(40,-3.0),(52,-4.6)],6); S_=[(st,1.7)]; F=[]
    at=lambda u: np.float32([np.interp(u,np.linspace(0,1,len(st)),np.float32(st)[:,i]) for i in (0,1)])
    for u,sd,l in ((.36,1,17),(.46,-1,20),(.60,1,18),(.70,-1,16),(.82,1,13),(.90,-1,10),(1.0,0,7)):
        p=at(u); a=sd*q.uniform(.55,.78)-.08; e=p+[l*math.cos(a),l*math.sin(a)]; m=(p+e)/2+[-1.2*0,-sd*1.3*-1*.9]; S_.append((curve([p,m,e],5),1.0)); n=max(4,int(l/2.3))
        for i in range(n):
            v=.30+.72*i/(n-1); c=np.float32([(1-v)*(1-v)*p[j]+2*v*(1-v)*m[j]+v*v*e[j] for j in (0,1)]); o=(-1)**i*q.uniform(1.0,2.2); F.append((c+[-math.sin(a)*o,math.cos(a)*o],math.degrees(a)+(-1)**i*38,q.uniform(.85,1.15)))
    leaf=turned(curve([(0,0),(5,-2.5),(12,-3.1),(18,-1.2),(20,0),(17,1.7),(9,2.6),(0,0)],4),3,7.4,7)
    if s is None:
        d=b.way(x,y)[0]; o=np.float32(d)*1.9; b.shade([ribbon(T(p)+o,w*k*1.25) for p,w in S_]+[oval(*(T([c])[0]+o),2.5*k*z,1.8*k*z,turn=t+turn) for c,t,z in F]+[T(leaf)+o*.9],.35,.9); return
    s.area(T(leaf),'#6d9359',edge=.6,edge_colour='#2f4a3a',rough=.04); s.line(T(turned([(1,0),(17,0)],3,7.4,7)),.7,'#b9cf96')
    for p,w in S_: s.line(T(p),w*k,'#4c6b40',end=w*.6*k)
    s.area(oval(*T([(0,0)])[0],1.1*k,1.3*k),'#b9cf96',rough=.02)
    for i,(c,t,z) in enumerate(F):
        g=oval(*T([c])[0],2.35*k*z,1.5*k*z,turn=t+turn); v=(.95,.6,.8,.42)[i%4]
        if hasattr(s,'seventh'): s.seventh(g,v)
        else: s.area(g,('#8c6fbe','#a88fd0','#7a5cab','#cbb6e2')[i%4],rough=0)

# ================= the storm lantern, seen steeply from above and leaning back a little: its true shape in the round, looked at from 56 degrees
_LS,_LC=math.sin(math.radians(56)),math.cos(math.radians(56))
_LZ=25.                                                                       # how high the flame stands
def _lp(P,x,y,turn,k):
    c,s_=math.cos(math.radians(turn)),math.sin(math.radians(turn)); P=np.float32(P); X,Y,Z=P[:,0]*c-P[:,1]*s_,P[:,0]*s_+P[:,1]*c,P[:,2]; return np.stack([x+k*X,y+k*(Y*_LS-(Z-_LZ)*_LC)],1)
_ring=lambda r,z: [(r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,6.283,28)[:-1]]
_TUBE=lambda sg: [(sg*12,0,9),(sg*15.5,0,15),(sg*16.6,0,28),(sg*15.6,0,41),(sg*12.5,0,48),(sg*7,0,50)]
_BAIL=[(15.4,0,42),(17.5,-7,42),(16,-17,40),(9,-25,38),(0,-27.5,37),(-9,-25,38),(-16,-17,40),(-17.5,-7,42),(-15.4,0,42)]
_PROFILE=((15,0),(15,11),(11.5,14),(7,16),(7.6,19),(11,27),(8.6,38),(9.6,39),(9.2,45),(11.4,46),(8.5,52),(5.4,55),(5.4,59),(3,61.5))
def lantern(b,x,y,turn=28,k=1.,long=1.2):
    """x, y: its flame. Its shadow, low and long: base, glass between the two air pipes, cap, handle"""
    y0=y+_LZ*_LC*k; D=np.hypot(b.X-x,(b.Y-y0)*1.15); b.g+=1.5*np.exp(-((D-17*k)/2.2)**2)*(1+.35*b.n(9,61))
    if b.lamp: return
    d=b.way(x,y0)[0]; c,s_=math.cos(math.radians(turn)),math.sin(math.radians(turn)); n=(-d[1],d[0])
    f=lambda a,z: (x+d[0]*z*long*k+n[0]*a*k,y0+d[1]*z*long*k+n[1]*a*k)              # it falls as broad as it stands
    g=lambda P: [f(p[0],p[2]) for p in P]
    b.shade(oval(x+d[0]*2*k,y0+1,15.6*k,13.5*k),.4,.95)
    for (r0,z0),(r1,z1) in zip(_PROFILE,_PROFILE[1:]):
        if 19<=z0<38: continue
        b.shade([f(-r0,z0),f(r0,z0),f(r1,z1+.4),f(-r1,z1+.4)],.35,.95)
    b.shade([f(a*r,z) for a,L_ in ((-1,1),(1,-1)) for r,z in ((7.6,19),(11,27),(8.6,38))[::L_]],.35,.50)      # light comes through the glass
    for sg in (-1,1): b.shade(ribbon(curve(g(_TUBE(sg)),5),4.2*k),.35,.95)
    b.shade(ribbon(curve([f(15.4,42),f(19,50),f(15,64),f(5,71),f(-5,71),f(-15,64),f(-19,50),f(-15.4,42)],6),1.9*k),.35,.9)
def lantern_top(s,x,y,lit=False,turn=28,k=1.):
    T=lambda P: _lp(P,x,y,turn,k); H=lambda *R: cv2.convexHull(np.float32(np.concatenate([T(_ring(r,z)) for r,z in R]))).reshape(-1,2); o=dict(rough=.03); s.here=None
    red,hi,lo,dk=('#c23a2c','#ee8068','#8f2a30','#4f1a2c') if not lit else ('#a83a2a','#f59a52','#6a2230','#3a1628')
    side=lambda r,z,a,b_: [(r*math.cos(math.radians(u-turn)),r*math.sin(math.radians(u-turn)),z) for u in np.linspace(a,b_,12)]
    if lit: s.area(oval(x,y+2*k,27*k,25*k),'#ffe08a',soft=7*k,strength=.85,**o)
    L=curve(T(_BAIL),6); s.line(L,2.5*k,dk); s.line(np.float32(L)+[-.2,-.4],1.2*k,'#b4bfca' if not lit else '#e0b070'); w=T([(6,-26.6,37.6),(0,-27.5,37),(-6,-26.6,37.6)]); s.line(w,4.2*k,dk); s.line(w,2.8*k,'#a8683f')          # the handle, fallen back
    def tube(sg):
        L=curve(T(_TUBE(sg)),5); s.line(L,4.9*k,dk); s.line(L,3.4*k,red); s.line(np.float32(L)+[.7*k,-.2],1.0*k,hi)
    back,front=(1,-1) if math.sin(math.radians(turn))<0 else (-1,1)
    tube(back)
    s.area(H((15,0),(15,11)),red,edge=1.0,edge_colour=dk,**o); s.area(H((14.6,.8),(14.6,3.2)),lo,**o); s.area(T(_ring(15,11)),red,edge=.7,edge_colour=dk,**o); s.area(H((13.2,11.4),(7.6,15)),hi if lit else '#d9543f',**o)      # the tank
    s.line(T(side(15,5.5,20,80)),1.6*k,hi); s.area(oval(*T([(10.6,6,12.6)])[0],3.0*k,2.4*k),'#d9b06a',edge=.8,edge_colour=dk,**o)
    s.area(H((7.4,14.5),(7.6,19)),'#d9b06a' if not lit else '#f0b860',edge=.8,edge_colour=dk,**o)                                                      # the brass burner
    gl=H((7.6,19),(10.2,23),(11.2,27.5),(10.4,33),(8.6,38)); s.area(gl,'#d6ebea' if not lit else '#ffec9c',edge=1.0,edge_colour=dk,**o)
    if lit: s.area(oval(x,y+.5*k,8.4*k,8.4*k),'#fffbe4',soft=1.6*k,**o)
    fl=lambda q: [(x+a*k*q,y+v*k*q) for a,v in curve([(0,-8.5),(2.6,-2.6),(3.7,2.4),(2.3,6),(0,7),(-2.3,6),(-3.7,2.4),(-2.2,-2.6),(0,-8.5)],5)]
    s.area(fl(1.0),'#f59a1e',edge=.5,edge_colour='#c2561e',**o); s.area(np.float32(fl(.52))+[0,2.2*k],'#fff6c8',**o)
    s.line([(x-8.2*k,y-4.5*k),(x-9.0*k,y+1.*k),(x-7.4*k,y+5.4*k)],1.7*k,'#ffffff')                                                               # a light on the glass
    for z,r in ((23.5,11.0),(32,11.2)): s.line(T(side(r,z,8,172)),.9*k,dk)                                                                         # the wire guard
    tube(front)
    s.area(H((9.8,38.5),(9.2,45)),lo,edge=.8,edge_colour=dk,**o)
    for a in range(24,170,24): s.area(oval(*T(side(9.5,42,a,a+1)[:1])[0],1.05*k,1.35*k),'#ffd870' if lit else '#35122a',**o)                              # its vents
    s.area(H((11.6,45.4),(11.6,46.6),(8.5,52)),red,edge=1.0,edge_colour=dk,**o); s.area(H((8.7,51.4),(5.6,54.6)),'#d9543f' if not lit else '#b8482f',**o); s.area(H((5.4,54.5),(5.4,59),(3,61.4)),red,edge=.8,edge_colour=dk,**o); s.area(T(_ring(3.4,61.2)),hi,**o)
    s.line(T(side(10.4,48.4,20,75)),1.5*k,hi)
