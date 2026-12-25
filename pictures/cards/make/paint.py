"""The hand: gouache laid stroke after stroke over the light of the scene.   python3 paint.py work/p1 phone.png [scale of the strokes]
Every kind of thing has its own way of being painted (WAY): widest and finest brush, how the strokes run, how far their colours wander.
Print, pips and letters are set on top with a pointed brush: only what differs from the bare ground they stand on."""
import numpy as np, cv2, sys, os, math, time
from numba import njit
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from exr import load, srgb, tone
#            widths            length  run       wander(value,hue) print
WAY={'baize':((46,26,15),       5.5,'round',   (.036,.040,.62),1),
 'leather':((34,19,10,6),        5.0,'round',   (.045,.030,.8),0),
 'card':((20,11),               4.5,'edge',    (.010,.008,.16),1),
 'plaque':((18,9),              4.5,'edge',    (.013,.012,.20),1),
 'print':((18,9),               4.5,'edge',    (.013,.010,.20),1),
 'bookcover':((20,10,6),        4.5,'edge',    (.040,.028,.7),1),
 'chip':((9,5),                 3.0,'form',    (.022,.016,.5),2),
 'chiprow':((7,4),              3.0,'form',    (.030,.018,.6),2),
 'skin':((24,14,8.5,5),         3.2,'form',    (.046,.062,1.15),0),
 'sleeve':((30,17,9,5),         4.5,'form',    (.050,.046,1.15),3),
 'cuff':((18,10,5),              4.0,'form',    (.045,.036,1.),0),
 'carpet':((16,8,4),            2.5,'form',    (.060,.040,1.),0),
 'wood':((12,7,4),              7.0,'form',    (.050,.030,1.),0)}
OTHER=((12,6,3.5),4.0,'form',(.030,.022,.7),0)
@njit(cache=True)
def lay(can,hei,T,ids,gid,th,mark,seeds,wid,lenk,wv,wh,bris,dens,tol,op,sid0,rough,wb):
    H,W=ids.shape; P=np.empty((96,2)); nb=bris.shape[1]; ns=bris.shape[2]; sid=sid0; laid=0
    for q in range(seeds.shape[0]):
        x0=seeds[q,0]; y0=seeds[q,1]; r1=seeds[q,2]; r2=seeds[q,3]; r3=seeds[q,4]; r4=seeds[q,5]
        ix=int(x0); iy=int(y0)
        if ix<0 or iy<0 or ix>=W or iy>=H: continue
        g=ids[iy,ix]
        w=wid*(.72+.56*r1); step=max(1.5,w*.28); 
        # is anything to be done here?
        e=0.; n=0; c0=T[iy,ix,0]; c1=T[iy,ix,1]; c2=T[iy,ix,2]; a0=0.;a1=0.;a2=0.
        rr=int(max(1,w*.4))
        for dy in range(-rr,rr+1,max(1,rr//2)):
            for dx in range(-rr,rr+1,max(1,rr//2)):
                yy=iy+dy; xx=ix+dx
                if yy<0 or xx<0 or yy>=H or xx>=W or ids[yy,xx]!=g: continue
                e+=abs(can[yy,xx,0]-T[yy,xx,0])+abs(can[yy,xx,1]-T[yy,xx,1])+abs(can[yy,xx,2]-T[yy,xx,2]); a0+=T[yy,xx,0];a1+=T[yy,xx,1];a2+=T[yy,xx,2]; n+=1
        if n==0: continue
        if e/n<tol and r2>dens: continue
        a0/=n;a1/=n;a2/=n
        # the way of the stroke, to both sides of its seed
        L=w*lenk*(.6+.8*r3); half=int(min(46,max(2,L/2/step))); cnt=0
        for sg in (-1,1):
            x=x0;y=y0; px=0.;py=0.; m=0
            tmp=np.empty((48,2))
            for k in range(half):
                jx=int(x); jy=int(y)
                if jx<0 or jy<0 or jx>=W or jy>=H or ids[jy,jx]!=g: break
                d=abs(T[jy,jx,0]-a0)+abs(T[jy,jx,1]-a1)+abs(T[jy,jx,2]-a2)
                if k>1 and d>.26: break
                tmp[m,0]=x; tmp[m,1]=y; m+=1
                t=th[jy,jx]+(r4-.5)*rough; vx=math.cos(t); vy=math.sin(t)
                if k==0:
                    if sg<0: vx=-vx; vy=-vy
                elif vx*px+vy*py<0: vx=-vx; vy=-vy
                if k>0: vx=.6*vx+.4*px; vy=.6*vy+.4*py
                z=math.sqrt(vx*vx+vy*vy)+1e-9; vx/=z; vy/=z; px=vx; py=vy; x+=vx*step; y+=vy*step
            if sg<0:
                for k in range(m-1,0,-1): P[cnt]=tmp[k]; cnt+=1
            else:
                for k in range(m): P[cnt]=tmp[k]; cnt+=1
        if cnt<2:
            if cnt==0: P[0,0]=x0; P[0,1]=y0
            t=th[iy,ix]; P[1,0]=P[0,0]+math.cos(t)*step; P[1,1]=P[0,1]+math.sin(t)*step; cnt=2
        # its colour: the mean of what lies under it, a little warmer or cooler, lighter or darker
        s0=0.;s1=0.;s2=0.;n=0
        for k in range(cnt):
            tx=P[min(k+1,cnt-1),0]-P[max(k-1,0),0]; ty=P[min(k+1,cnt-1),1]-P[max(k-1,0),1]; z=math.sqrt(tx*tx+ty*ty)+1e-9
            for o in (-.3,0.,.3):
                jx=int(P[k,0]-ty/z*o*w); jy=int(P[k,1]+tx/z*o*w)
                if jx<0 or jy<0 or jx>=W or jy>=H or ids[jy,jx]!=g: continue
                s0+=T[jy,jx,0];s1+=T[jy,jx,1];s2+=T[jy,jx,2];n+=1
        if n==0: s0=c0;s1=c1;s2=c2;n=1
        v=(r1+r3-1.)*wv; hu=(r2+r4-1.)*wh; lum=(s0+s1+s2)/(3*n); amp=.45+.9*lum
        s0=s0/n+(v+hu)*amp; s1=s1/n+(v+hu*.15)*amp; s2=s2/n+(v-hu*1.1)*amp
        sid+=1; laid+=1; bi=int(r1*997+r3*131)%bris.shape[0]; tot=(cnt-1)*step; acc=0.; hw=w*.5
        for k in range(cnt-1):
            ax=P[k,0];ay=P[k,1];bx=P[k+1,0];by=P[k+1,1]; dx=bx-ax;dy=by-ay; ll=math.sqrt(dx*dx+dy*dy)+1e-9; ux=dx/ll;uy=dy/ll
            m=hw+1.5; X0=int(max(0,min(ax,bx)-m)); X1=int(min(W-1,max(ax,bx)+m)); Y0=int(max(0,min(ay,by)-m)); Y1=int(min(H-1,max(ay,by)+m))
            for yy in range(Y0,Y1+1):
                for xx in range(X0,X1+1):
                    if mark[yy,xx]==sid or gid[yy,xx]!=g: continue
                    rx=xx-ax; ry=yy-ay; s=rx*ux+ry*uy; t=-rx*uy+ry*ux
                    lo=-hw*.55 if k==0 else -.6; hi=ll+(hw*.55 if k==cnt-2 else .6)
                    if s<lo or s>hi: continue
                    f=t/hw
                    if abs(f)>1.12: continue
                    S=(acc+s)/max(tot,1.); b=bris[bi,int((f*.44+.5)*(nb-1)),int(abs(acc+s)/w*14)%ns]
                    # round ends, frayed edges, a dry tail
                    cap=0.
                    if s<0 and k==0: cap=(-s/(hw*.55))
                    if s>ll and k==cnt-2: cap=((s-ll)/(hw*.55))
                    edge=math.sqrt(f*f+cap*cap); al=min(1.,max(0.,(1.04-edge+.16*(b-.5))*hw/1.3))
                    if S>.62: al*=min(1.,max(0.,(b+.55-(S-.62)*1.9)*3))
                    if al<=.004: continue
                    al*=op; mark[yy,xx]=sid; k1=(b-.5)*.055*(.5+lum)*wb
                    can[yy,xx,0]+=al*(s0+k1-can[yy,xx,0]); can[yy,xx,1]+=al*(s1+k1-can[yy,xx,1]); can[yy,xx,2]+=al*(s2+k1-can[yy,xx,2])
                    hei[yy,xx]+=al*((.45+.55*b+.35*math.exp(-((abs(f)-.86)/.10)**2))*min(1.,.35+w/22.)*wb-hei[yy,xx])
            acc+=ll
    return sid,laid
def bristles(rng,n=48,a=40,l=160):
    B=np.empty((n,a,l),'f4')
    for i in range(n):
        base=cv2.GaussianBlur(rng.normal(size=(a,1)).astype('f4'),(1,0),0) if 0 else rng.normal(size=(a,1)).astype('f4')
        base=.65*base+.35*np.roll(base,1,0); al=cv2.GaussianBlur(rng.normal(size=(a,l)).astype('f4'),(0,0),sigmaX=9,sigmaY=.7)*4.2
        b=base*.8+al*.7; B[i]=np.clip(.5+b*.22,0,1)
    return B
def noise(rng,H,W,s):
    q=rng.normal(size=(int(H/s)+4,int(W/s)+4)).astype('f4'); return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
def sat(x,k): g=x.mean(-1,keepdims=True); return g+(x-g)*k
def grade(x,baize):
    """the palette of the studio: full colours, shadows that go to blue and plum instead of black, lights that go to cream"""
    L=(x@np.array([.3,.55,.15],'f4'))[...,None]; y=sat(x,1.20); sh=np.clip((.30-L)/.30,0,1); y=y+sh*np.array([.012,.010,.050],'f4'); hi=np.clip((L-.72)/.28,0,1); y=y+hi*np.array([.018,.006,-.020],'f4')
    return np.clip(y,0,1)
def field(img,nrm,ids,sig):
    """how the forms run: across the change of light and of the surface, never over an edge"""
    H,W=ids.shape; J=np.zeros((H,W,3),'f4'); ok=np.ones((H,W),'f4')
    for dy,dx in ((0,1),(1,0),(0,2),(2,0)): ok*=(ids==np.roll(ids,(dy,dx),(0,1)))*(ids==np.roll(ids,(-dy,-dx),(0,1)))
    chans=[cv2.GaussianBlur(img.mean(-1),(0,0),1.5)*1.3]+[cv2.GaussianBlur(nrm[...,i],(0,0),1.5) for i in range(3)]
    for c in chans:
        gx=cv2.Sobel(c,cv2.CV_32F,1,0)*ok; gy=cv2.Sobel(c,cv2.CV_32F,0,1)*ok; J[...,0]+=gx*gx; J[...,1]+=gx*gy; J[...,2]+=gy*gy
    J=cv2.GaussianBlur(J,(0,0),sig); th=.5*np.arctan2(2*J[...,1],J[...,0]-J[...,2])+np.pi/2; coh=np.sqrt((J[...,0]-J[...,2])**2+4*J[...,1]**2)/(J[...,0]+J[...,2]+1e-6); return th.astype('f4'),coh.astype('f4')
def paint(src,out,k=1.,seed=7,grounds=None):
    t0=time.time(); d=load(src); rng=np.random.default_rng(seed); H,W=d['id'].shape; kinds=d['kinds']; ids=d['id'].astype('i4'); lin_=d['rgb']
    first={}; lut=np.arange(max(kinds)+1)   # cards on edge, leaves, stitches: one mass for the broad brush
    for i,v in kinds.items():
        if v[0] in('cardedge','leaves','thread'): lut[i]=first.setdefault((v[0],v[1]),i)
    ids=lut[ids].astype('i4')
    m=np.isin(ids,[i for i,v in kinds.items() if v[0]=='baize']); e=.172/np.percentile(lin_[m][:,1],60); lin_=lin_*e; print('light x',round(float(e),2))  # the same light on the cloth in every view
    kn=np.full(max(kinds)+1,-1); names=sorted({v[0] for v in kinds.values()}); 
    for i,v in kinds.items(): kn[i]=names.index(v[0])
    K=kn[ids]; mask=lambda n: (K==names.index(n)) if n in names else np.zeros((H,W),bool)
    T=grade(srgb(tone(lin_)).astype('f4'),None)
    T0=T.copy()
    # every thing in its own best light: paper is white, the cloth is green
    for i,(kd,nm) in kinds.items():
        if kd not in('card','plaque','print','baize','leaves','cardedge','chip','chiprow','cuff','sleeve'): continue
        m=ids==i
        if m.sum()<20: continue
        q=T[m]
        if kd=='baize': g_=np.median(d['color'][m],0); a_=np.clip(1.6-np.abs(d['color'][m]-g_).sum(1)/.09,0,1)[:,None]; T[m]=np.clip(sat(q,1.26)*np.array([.90,.99,1.02],'f4'),0,1)*a_+np.clip(q*np.where((d['color'][m][:,0]>d['color'][m][:,2])[:,None],np.where((d['color'][m][:,2]>.3*d['color'][m][:,0])[:,None],np.array([1.13,1.08,1.10],'f4'),np.array([1.27,1.05,.86],'f4')),np.array([.86,1.0,1.18],'f4')),0,1)*(1-a_); continue
        c=d['color'][m]; pale=c.min(1)>.55
        if pale.sum()<12: continue
        soft_=kd in('cuff','sleeve'); w=np.percentile(q[pale],88 if soft_ else 75,axis=0); want=np.array([.985,.962,.900],'f4')*(1. if 'SPLIT' not in nm else .79)*(.97 if soft_ else 1.); T[m]=np.clip(q*np.clip(want/w,.9,1.32 if soft_ or kd[:4]=='chip' else 1.45),0,1)
    mxm=T.max(-1,keepdims=True); st_=(mxm-T.min(-1,keepdims=True))/np.maximum(mxm,.05); T=np.where(T==mxm,T*(1-.13*np.clip(st_-.55,0,1)/.45),T)+.035*np.clip(st_-.6,0,1)*mxm   # no pigment is as loud as a lamp
    m=mask('ice'); T[m]=np.clip(.70*np.clip((T[m]-.55)*1.35+.66,0,1)*np.array([.98,1.0,1.03],'f4')+.30*np.array([.97,.80,.52],'f4'),0,.97); m=mask('glass')
    if m.any():   # clear glass shows the brass and the drink behind it, and two streaks of the lamp
        ys,xs=np.nonzero(m|mask('drink')|mask('ice')|mask('lemon')); cx,cy=xs.mean(),ys.mean(); yy,xx=np.mgrid[:H,:W]; an=np.degrees(np.arctan2(yy-cy,xx-cx)); st=sum(q_*np.exp(-(((an-a_+180)%360-180)/w_)**2) for a_,w_,q_ in ((-142,13,.62),(-112,5,.40),(38,9,.38),(158,6,.30)))
        see=T*.50+np.array([.80,.545,.27],'f4')*.50; T[m]=(see+(np.array([1.,.965,.88],'f4')-see)*st[...,None].astype('f4'))[m]
    # the bare ground under the print
    base=T.copy(); col=np.maximum(d['color'],1e-3)
    def bare(m,g):
        l=np.zeros_like(lin_); l[m]=lin_[m]/col[m]*np.array(g,'f4'); q=grade(srgb(tone(l)).astype('f4'),None); q[m]=q[m]*np.clip(np.median(T[m][col[m].min(1)>.55]/np.maximum(T0[m][col[m].min(1)>.55],.02),0) if (col[m].min(1)>.55).sum()>20 else 1.,.5,1.6) if not (kinds[i][0]=='baize') else np.clip(sat(q[m],1.26)*np.array([.90,.99,1.02],'f4'),0,1); 
        w=m*(np.clip((col/np.array(g,'f4')).min(-1),0,1)**3).astype('f4')+m*1e-5   # printed places say little about the paper: the paper round them says it
        num=np.zeros_like(q); den=np.zeros((H,W),'f4')
        for s,tr in ((2.2*k,1.),(7*k,.05),(22*k,.0012),(60*k,.00003)): num+=tr*cv2.GaussianBlur(q*w[...,None],(0,0),s); den+=tr*cv2.GaussianBlur(w,(0,0),s)
        base[m]=(num/np.maximum(den,1e-12)[...,None])[m]
    GR=grounds or {}
    for i,(kd,nm) in kinds.items():
        if kd in ('card','plaque','print','baize') or (kd=='bookcover' and nm=='board1'):
            m=ids==i
            if m.sum()<30: continue
            c=col[m]; lu=c.sum(1); 
            if kd=='baize' or kd=='bookcover': g=np.median(c,0)
            else: g=np.median(c[lu>=np.percentile(lu,70)],0) if nm not in('card_back','nextcard') else np.percentile(c,85,axis=0)
            bare(m,g)
            T[m]=np.clip(T[m]-base[m],-1,1)
            if kd in('card','plaque','print'):  # a shadow on white paper stays light
                w=np.percentile(base[m],80,axis=0); base[m]+=.55*np.clip(w-base[m],0,None)*np.array([1.05,1.03,.90],'f4')
            T[m]=T[m]+base[m]
    # which way
    th,coh=field(base,d['normal'],ids,5*k+2); yy,xx=np.mgrid[:H,:W].astype('f4')
    f=d['cam']['f']*H/d['size'][1]; ph=math.radians(d['cam']['phi']); u=(xx-W/2)/f; v=(H/2-yy)/f; dy_=math.cos(ph)+v*math.sin(ph); dz=-math.sin(ph)+v*math.cos(ph); t=-d['cam']['h']/np.minimum(dz,-.02); X=d['cam']['x']+u*t; Y=d['cam']['y']+dy_*t
    CE=(0,.70); R=np.hypot((X-CE[0])/.60,(Y-CE[1])/.852); gx=cv2.Sobel(R,cv2.CV_32F,1,0); gy=cv2.Sobel(R,cv2.CV_32F,0,1); rnd=np.arctan2(gy,gx)+np.pi/2
    m=mask('baize')|mask('leather'); th[m]=(rnd+.35*noise(rng,H,W,120*k)*mask('baize'))[m]; coh[m]=1
    for i,(kd,nm) in kinds.items():
        if WAY.get(kd,OTHER)[2]!='edge': continue
        m=(ids==i)
        if m.sum()<60: continue
        cs,_=cv2.findContours(m.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); (cx,cy),(a,b),an=cv2.minAreaRect(max(cs,key=len)); an=math.radians(an+(0 if a>b else 90)); th[m]=an+.10*noise(rng,H,W,40*k)[m]; coh[m]=1
    lo=coh<.25; th[lo]=th[lo]*.0+.6+.5*noise(rng,H,W,30*k)[lo]
    # edges as a hand draws them: the outline wanders by a pixel
    jx=.42*k*noise(rng,H,W,26*k)+.18*noise(rng,H,W,6); jy=.42*k*noise(rng,H,W,26*k)+.18*noise(rng,H,W,6); mx=np.clip(xx+jx,0,W-1); my=np.clip(yy+jy,0,H-1)
    gid=ids[np.rint(my).astype(int),np.rint(mx).astype(int)].astype('i4')
    can=np.zeros((H,W,3),'f4')+np.array([.30,.16,.12],'f4'); hei=np.zeros((H,W),'f4'); mark=np.zeros((H,W),'i4'); bris=bristles(rng); sid=0; total=0
    ways={}; 
    for n in names: ways.setdefault(WAY.get(n,OTHER),[]).append(names.index(n))
    ways.setdefault(OTHER,[]).append(-1)
    lum=base.mean(-1)
    for way,ks in ways.items():
        m=np.isin(K,ks); 
        if not m.any(): continue
        ys,xs=np.nonzero(m)
        for li,w0 in enumerate(way[0]):
            w=max(2.2,w0*k); sp=w*(.50 if li==0 else .46 if li<len(way[0])-1 else .55); n=int(len(ys)/sp**2*(2.2 if li==0 else 1.6)); p=rng.integers(0,len(ys),n)
            sd=np.c_[xs[p]+rng.random(n),ys[p]+rng.random(n),rng.random((n,4))]
            last=li==len(way[0])-1
            sid,l=lay(can,hei,base,ids,gid,th,mark,sd,w,way[1],way[3][0]*(1 if li<2 else .7),way[3][1]*(1 if li<2 else .7),bris,1. if li==0 else (.20 if li==1 else .06),.075 if li==1 else .055,.97 if li==0 else .90,sid,.5 if way[2]!='edge' else .16,way[3][2]); total+=l
    print('strokes',total,round(time.time()-t0),'s')
    # what no brush reached: thin things
    q=np.abs(can-base).sum(-1); m=(q>.30); a=cv2.GaussianBlur(m.astype('f4'),(0,0),.7)[...,None]*.8; Tb=cv2.remap(base,mx,my,cv2.INTER_LINEAR); can=can*(1-a)+Tb*a
    # the pointed brush: print, pips, letters
    Tw=cv2.remap(T,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC); Bw=cv2.remap(base,mx.astype('f4'),my.astype('f4'),cv2.INTER_LINEAR); D=Tw-Bw
    pr=np.zeros((H,W),'f4'); 
    for n in names:
        if WAY.get(n,OTHER)[4]==1: pr[(gid>0)&(kn[gid]==names.index(n))]=1
    load_=1+.030*noise(rng,H,W,14*k)+.025*noise(rng,H,W,4); a=np.clip(np.abs(D).max(-1)/.03-0.3,0,1)*pr; can=can+(D*np.clip(load_,.7,1.1)[...,None])*a[...,None]
    # chips, folds and other small forms: their sharpest accents once more
    pr[:]=0
    for n in names:
        s=WAY.get(n,OTHER)[4]
        if s!=1: pr[(gid>0)&(kn[gid]==names.index(n))]=.80 if s==2 else .26 if n in('skin','sleeve','leather','carpet','cuff') else .68
    D=Tw-can; e=np.clip((np.abs(D).max(-1)-.07)/.10,0,1); e=cv2.GaussianBlur(e,(0,0),.8); can=can+D*(e*pr)[...,None]
    # valleys: where flesh or cloth folds in, a warm dark touch; where it swells, a light one
    n_=d['normal']; cu=np.zeros((H,W),'f4'); c_,s_=math.cos(ph),math.sin(ph); nx=n_[...,0]; ny=n_[...,1]*s_+n_[...,2]*c_; same_=cv2.erode((ids==cv2.medianBlur(ids.astype('f4'),5).astype('i4')).astype('u1'),np.ones((3,3)))
    for sg_,w_ in ((1.6*k,1.),(4*k,.8)): cu+=w_*sg_*(cv2.Sobel(cv2.GaussianBlur(nx,(0,0),sg_),cv2.CV_32F,1,0)-cv2.Sobel(cv2.GaussianBlur(ny,(0,0),sg_),cv2.CV_32F,0,1))/8
    soft=mask('skin')|mask('sleeve')|mask('cuff'); inner=cv2.erode(soft.astype('u1'),np.ones((int(5*k)|1,)*2))*1.; val=np.clip(-cu-.05,0,.5)*1.5*inner; swell=np.clip(cu-.06,0,.4)*.35*inner
    can=can*(1-val[...,None]*np.where(mask('skin')[...,None],np.array([.45,.75,.80],'f4'),np.array([.34,.38,.30],'f4')))+swell[...,None]*np.array([.30,.24,.16],'f4')
    # contours in a dark, warm line, broken, heavier on the side away from the lamp
    z=d['z']; ed=np.zeros((H,W),'f4')
    for s,(dy,dx) in enumerate(((0,1),(1,0),(1,1),(1,-1))):
        o=np.roll(ids,(-dy,-dx),(0,1)); zz=np.roll(z,(-dy,-dx),(0,1)); dif=(o!=ids)
        near=(np.abs(zz-z)>.0045); same=(kn[o]==kn[ids])&~near
        ed=np.maximum(ed,(dif&~same)*(1. if near.any() else 1.))
    ed[mask('thread')|mask('ribbon')]*=.0
    ed[:2]=0; ed[-2:]=0; ed[:,:2]=0; ed[:,-2:]=0
    ln=cv2.GaussianBlur(ed,(0,0),1.05*k+.25)*2.3; wob=np.clip(.62+.42*noise(rng,H,W,34*k)+.12*noise(rng,H,W,7),0.05,1.1); ln=cv2.remap(np.clip(ln,0,1)*wob,mx.astype('f4'),my.astype('f4'),cv2.INTER_LINEAR)
    c=np.minimum(can,cv2.erode(cv2.GaussianBlur(can,(0,0),2*k),np.ones((3,3)))); dark=np.clip(c*np.array([.42,.34,.40],'f4')+np.array([.03,.01,.03],'f4'),0,1); can=can*(1-.72*ln[...,None])+dark*.72*ln[...,None]
    # the paint stands up a little: lamp from the upper left; paper tooth
    h=cv2.GaussianBlur(hei,(0,0),.8); sx=cv2.Sobel(h,cv2.CV_32F,1,0); sy=cv2.Sobel(h,cv2.CV_32F,0,1); rel=np.clip(-(sx*.6+sy*.8)*-.034,-.04,.04); tooth=.006*noise(rng,H,W,1.6)
    can=np.clip(can+(rel+tooth)[...,None]*(.5+can),0,1)
    cv2.imwrite(out,(can[...,::-1]*255+.5).astype('u1')); print('painted in',round(time.time()-t0),'s'); return can
if __name__=='__main__': paint(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1.)
