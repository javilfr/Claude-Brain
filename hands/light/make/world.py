"""world.py: numbers for the scene, no Blender. Each function takes numbers and gives arrays (cached in work/).
 pack_pebbles   lays stones of many sizes on a height field, each into the lowest of a few places it was offered
 caustics       light net of a rippled surface on the bottom, by sending a grid of rays through it
 carve          height field + paint mask of a slab with V-cut lettering
 polar_terrain  a real landscape as a grid seen from one point, with colours and haze
 sky_patch      part of a 16k sky as a picture for a dome, and the whole sky without its sun as the light"""
import numpy as np,cv2,sys,os
from PIL import Image,ImageDraw,ImageFont
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work/');SRC=W+'../src/'
# the water's edge: land lies below / right of this line (metres; x right, y away from the eye)
SHORE=[(-14,3.6),(-6,2.5),(-3,2.1),(-1.2,1.86),(-.4,1.78),(.1,1.84),(.42,2.05),(.8,2.7),(1.35,3.8),(1.95,5.5),(2.5,7.5),(2.5,9),(1.7,10.2),(.75,11.0),(.35,11.6),(.9,12.5),(2.6,13.5),(6,15),(14,18),(14,-3),(-14,-3)]
def fbm(h,w,cell,oct=5,seed=0,gain=.5):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1
    for k in range(oct):
        c=max(1,cell/2**k);n=r.normal(size=(int(h/c)+3,int(w/c)+3)).astype(np.float32)
        o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);a*=gain
    return o/o.std()
class Ground:
    """height of the beach and the lake bed: Ground()(x,y) -> z, water at 0"""
    def __init__(s,step=.02):
        s.x0,s.y0,s.step=-14,-3,step;w,h=int(28/step),int(21/step)
        m=Image.new('L',(w,h),0);ImageDraw.Draw(m).polygon([((x-s.x0)/step,(y-s.y0)/step) for x,y in SHORE],fill=1);m=np.asarray(m)
        d=(cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5))*step
        d=cv2.GaussianBlur(d,(0,0),.06/step)+.05*fbm(h,w,.5/step,4,3)
        s.z=np.where(d>0,.30*(1-np.exp(-d*.070/.30)),-1.5*(1-np.exp(d*.10/1.5))).astype(np.float32)
    def __call__(s,x,y):
        return cv2.remap(s.z,((np.atleast_2d(x)-s.x0)/s.step).astype(np.float32),((np.atleast_2d(y)-s.y0)/s.step).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(np.shape(x))
KINDS=np.array([[.36,.215,.165],[.42,.30,.24],[.175,.184,.172],[.13,.15,.17],[.27,.245,.215],[.26,.165,.115],[.50,.46,.40],[.075,.078,.08],[.206,.217,.19]])
WT=np.array([.17,.13,.17,.14,.16,.06,.05,.06,.06])
def pack_pebbles(out,slab=None,half=lambda y:.27*y+.25,y0=.5,y1=7.,step=.004,seed=1,dens=1.):
    """slab=(cx,cy,w,l) kept free. Gives npz: pos, rot, scl (half axes), kind, rnd"""
    r=np.random.default_rng(seed);G=Ground();X=half(y1);half_=half;w,h=int(2*X/step),int((y1-y0)/step)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);H=G(xx*step-X,yy*step+y0).astype(np.float32);B=H.copy()
    no=np.zeros((h,w),bool)
    if slab:
        cx,cy,sw,sl=slab;no=(abs(xx*step-X-cx)<sw/2-.012)&(yy*step+y0-cy<sl/2-.012)&(yy*step+y0-cy>-sl/2+.006)
    P=[]
    def lay(n,smin,smax,K,p):
        for _ in range(n):
            y=y0+(y1-y0)*r.random()**.8*1.;  a=smin*(smax/smin)**(r.random()**p);a*=1+.10*max(0,y-2)
            b=a*r.uniform(.62,.95);c=b*r.uniform(.38,.78);yaw=r.uniform(0,np.pi);R=int(a/step)+1
            q=np.arange(-R,R+1)*step;u,v=np.meshgrid(q,q);cs,sn=np.cos(yaw),np.sin(yaw);rho=((u*cs+v*sn)/a)**2+((v*cs-u*sn)/b)**2
            m=rho<1;s=c*np.sqrt(np.maximum(0,1-rho));best=None
            for k in range(K):
                yk=y+r.normal()*.12;X1=half(yk)
                i=int((yk-y0)/step);j=int((r.uniform(-X1,X1)+X)/step)
                if i<R or j<R or i>=h-R or j>=w-R:continue
                sl=np.s_[i-R:i+R+1,j-R:j+R+1]
                if (no[sl]&m).sum()>0 or (slab and yk<slab[1]-slab[3]/2+.01 and a>.015+.007*r.random()):continue
                z=np.max(np.where(m,H[sl]+s*.86,-9));e=z-c-B[i,j]
                if best is None or e<best[0]:best=(e,z,i,j,sl)
            if best is None or best[0]>.05:continue
            e,z,i,j,sl=best;H[sl]=np.maximum(H[sl],np.where(m,z+s*.9,-9))
            P.append((j*step-X,i*step+y0,z,r.normal()*.10,r.normal()*.10,yaw,a,b,c))
    area=2*X*(y1-y0)*.6
    lay(int(60*area*dens),.028,.055,2,1.3);lay(int(330*area*dens),.014,.034,5,1.);lay(int(900*area*dens),.007,.017,6,1.)
    if slab:   # fine gravel right in front of the slab
        y_,Y_=y0,y1;y1=y0+.62;lay(5200,.0045,.0125,5,1.2);y1=Y_
    # the far spit and the deeper bed: thrown down without packing
    n=9000;y=r.uniform(y1-.4,15,n);x=r.uniform(-1,1,n)*(half(y)+.6);a=.022*(3.2**(r.random(n)**1.6));z=G(x,y)
    for k in range(n):P.append((x[k],y[k],z[k]+a[k]*.2,r.normal()*.15,r.normal()*.15,r.uniform(0,3.1),a[k],a[k]*.8,a[k]*.5))
    P=np.array(P,np.float32);k=r.choice(len(WT),len(P),p=WT/WT.sum())
    col=KINDS[k]*r.uniform(.72,1.28,(len(P),1))*r.uniform(.93,1.07,(len(P),3))
    np.savez(out,pos=P[:,:3],rot=P[:,3:6],scl=P[:,6:],kind=k,col=col.astype(np.float32),rnd=r.random(len(P)).astype(np.float32));print('pebbles',len(P),flush=True)
def caustics(out,n=1024,size=1.6,depth=.22,seed=2):
    """tile of size metres -> 8 bit picture, 1.0 = 64"""
    r=np.random.default_rng(seed);N=n*3;g=np.arange(N)/N*size;x,y=np.meshgrid(g,g);dx=np.zeros_like(x);dy=np.zeros_like(x)
    for k in range(46):
        kx,ky=r.integers(-13,14,2)
        if kx==0 and ky==0:continue
        q=2*np.pi*np.array([kx,ky])/size;L=np.hypot(*q);amp=.045/np.sqrt(46)*2.2*(L/ (2*np.pi*6/size))**-.4;ph=r.uniform(0,6.28);s=amp*np.cos(q[0]*x+q[1]*y+ph);dx+=s*q[0]/L;dy+=s*q[1]/L
    X=((x+dx*depth*1.0)/size*n).astype(int)%n;Y=((y+dy*depth*1.0)/size*n).astype(int)%n
    c=np.bincount((Y*n+X).ravel(),minlength=n*n).reshape(n,n)/9.;c=cv2.GaussianBlur(np.tile(c,(3,3)),(0,0),1.6)[n:2*n,n:2*n]
    cv2.imwrite(out,np.clip(c*64,0,255).astype(np.uint8));print('caustics',c.min(),c.max(),flush=True)
def carve(out,w,l,lines,nx=1500,seed=5,vee=.0042):
    """slab w x l metres; lines=[(text,font,cap size in m,centre x,baseline y from the front edge,embolden m)] -> npz with h, paint, keep"""
    st=w/nx;pad=int(.008/st);ny=int(l/st);H,Wd=ny+2*pad,nx+2*pad;S=4
    r=np.random.default_rng(seed)
    # outline: a riven slab with one broken corner
    def edge(n,a,s):return a*np.interp(np.linspace(0,1,n),np.linspace(0,1,34),np.random.default_rng(s).normal(size=34).cumsum()*.35-np.linspace(0,1,34)*0)
    cs=lambda n,s:cv2.GaussianBlur(fbm(1,n,n/9,6,s),(0,0),1)[0]
    yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32);xm=(xx-pad)*st;ym=(yy-pad)*st   # ym: 0 front
    L=.004+.0022*cs(H,1);R=.004+.0024*cs(H,2);F=.004+.0018*cs(Wd,3);K=.006+.0030*cs(Wd,4)
    d=np.minimum(np.minimum(xm-L[:,None],w-xm-R[:,None]),np.minimum(ym-F[None],l-ym-K[None]))
    cut=((w-xm)*.8+(l-ym)*1.0)/1.28-.030-.0015*cs(Wd,8)[None];d=np.minimum(d,cut)
    cut=((xm)*1.0+(ym)*.7)/1.22-.012;d=np.minimum(d,cut)
    d=cv2.GaussianBlur(d,(0,0),1.2)
    riven=fbm(H,Wd,.16/st,7,11,.52)*.00085;bed=fbm(H,Wd,.09/st,4,12);fine=fbm(H,Wd,.030/st,5,17,.6);steps=.0010*np.tanh(26*(bed+.10*fine-.95))-.0011*np.tanh(26*(bed+.10*fine+1.3))
    line=np.exp(-((ym-.074)/.020)**2);riven=(riven+steps)*(1-.72*line)+fine*.00016+fbm(H,Wd,.004/st,4,13,.6)*.00009
    chip=np.maximum(0,.007+.0025*fbm(H,Wd,.012/st,3,14)-d);h=riven-chip**1.4*7*.12
    h=np.where(d<0,-.002+np.maximum(d*14,-.045)+riven,h)
    big=Image.new('L',(Wd*S//2,H*S//2),0);D=ImageDraw.Draw(big);q=S//2;paint=np.zeros((H,Wd),np.float32);vd=paint.copy()
    for t,f,size,cx,by,emb in lines:
        im=Image.new('L',(Wd*2,H*2),0);D=ImageDraw.Draw(im);F_=ImageFont.truetype(f,int(size/st*2));tw=D.textlength(t,font=F_)
        D.text((((cx)/st+pad)*2-tw/2,H*2-((by/st+pad)*2)),t,font=F_,fill=255,anchor='ls')
        g=np.asarray(im)[::-1]>127
        if emb:g=cv2.distanceTransform((~g).astype(np.uint8),cv2.DIST_L2,5)*st/2<emb
        dt=cv2.distanceTransform(g.astype(np.uint8),cv2.DIST_L2,5)*st/2
        v=np.minimum(dt*1.15,vee);vd=np.maximum(vd,cv2.resize(v,(Wd,H),interpolation=cv2.INTER_AREA));paint=np.maximum(paint,cv2.resize(g.astype(np.float32),(Wd,H),interpolation=cv2.INTER_AREA))
    worn=fbm(H,Wd,.004/st,4,15);h=h-vd
    np.savez(out,h=h.astype(np.float32),paint=(paint*np.clip(1.12+.12*worn,.55,1)).astype(np.float32),keep=d>-.004,st=st,pad=pad);print('slab',h.shape,flush=True)
def polar_terrain(out,cx=530,cy=1925,az0=42.3,squeeze=.8,lift=1.32,half=19,nth=1100,nr=2000,r0=70.,r1=13500.):
    """dem.npy (5.555 m a pixel) seen from (cx,cy). squeeze<1 = a wider lens for the distance, lift = heights x lift"""
    D=np.load(W+'dem.npy');S=np.asarray(Image.open(W+'sat.png').convert('RGB')).astype(np.float32)/255;L=61.01;m=5.555
    th=np.radians(np.linspace(-half,half,nth));r=np.exp(np.linspace(np.log(r0),np.log(r1),nr))
    a=np.radians(az0)+th/squeeze;X=(cx+np.sin(a)[None]*r[:,None]/m).astype(np.float32);Y=(cy-np.cos(a)[None]*r[:,None]/m).astype(np.float32)
    z=cv2.remap(D,X,Y,cv2.INTER_CUBIC)-L;s=cv2.remap(S,X,Y,cv2.INTER_CUBIC)
    gy,gx=np.gradient(cv2.GaussianBlur(D,(0,0),1.2),m);sl=cv2.remap(np.hypot(gx,gy).astype(np.float32),X,Y,cv2.INTER_LINEAR)
    n1=cv2.remap(fbm(*D.shape,40,6,21,.6),X,Y,cv2.INTER_LINEAR);n2=cv2.remap(fbm(*D.shape,5,3,22,.7),X,Y,cv2.INTER_LINEAR)
    lake=z<1.0;zz=z+np.clip(z/20,0,1)*np.clip(sl,0,1.2)*(5*n1+4.0*n2)*np.clip(r/900,.25,1)[:,None]
    zz=np.where(lake,-4,zz*lift)
    e=lambda a,b,v:np.clip((v-a)/(b-a),0,1)[...,None]
    grass=np.array([.115,.125,.035]);brack=np.array([.265,.120,.036]);heath=np.array([.125,.090,.052]);rock=np.array([.17,.165,.165]);scree=np.array([.215,.195,.185])
    sg=np.clip(s,0,1)**2.2;lum=sg.mean(2);green=e(.0,.03,sg[...,1]-sg[...,0])
    green=np.clip(green+.45*e(.35,1.3,n1+.5*n2),0,1);c=brack*(1-green*.75)+grass*green*.75
    c=c+(heath-c)*e(260,520,z+60*n1);c=c+(rock-c)*e(.62,.95,sl+.10*n1+.10*n2)*.85
    c=c+(scree-c)*(e(.52,.72,sl+.06*n1)*e(330,120,z+50*n2))*.55
    c=c*(1+.55*np.clip((lum/cv2.GaussianBlur(lum,(0,0),25)-1),-.8,1.2))[...,None]*(1+.13*n2+.10*n1)[...,None]
    c=np.where((z<4)[...,None]&~lake[...,None],np.array([.24,.205,.165])*(1+.25*n2)[...,None],c)
    # walls and fields of the valley floor stay green
    haze=1-np.exp(-(r/24000.)**1.0)[:,None]*np.ones_like(z)
    V=np.stack([np.sin(th)[None]*r[:,None],np.cos(th)[None]*r[:,None],zz],-1)
    np.savez(out,v=V.astype(np.float32),c=np.clip(c,.004,1).astype(np.float32),haze=haze.astype(np.float32));print('terrain',V.shape,zz.max(),flush=True)
def sky_patch(hdr16k,out,view=113.,half=58,top=52,mirror=True):
    """view = azimuth in the sky picture that shall stand ahead"""
    h=cv2.imread(hdr16k,cv2.IMREAD_UNCHANGED)
    if mirror:h=h[:,::-1];view=360-view
    n=h.shape[1];px=n/360
    s=h[int((90-top)*px):int(91*px),int((view-half)*px):int((view+half)*px)]
    cv2.imwrite(out,(np.clip(s/1.5,0,1)**(1/2.2)*65535).astype(np.uint16));print('sky',s.shape,np.percentile(s,[5,50,99]),flush=True)
    e=cv2.resize(h,(1024,512),interpolation=cv2.INTER_AREA);e=np.minimum(e,2.5);e=np.roll(e,int(round((.25-view/360)*1024)),1);np.save(W+'env.npy',e[...,::-1].astype(np.float32))
if __name__=='__main__':
    os.environ.setdefault('OMP_NUM_THREADS','1');cv2.setNumThreads(1);j=sys.argv[1:]
    F=SRC+'font/Marcellus-Regular.ttf'
    if 'sky' in j:sky_patch(SRC+'hdr/sunflowers_puresky_16k.hdr',W+'sky.png')
    if 'caus' in j:caustics(W+'caus.png')
    if 'land' in j:polar_terrain(W+'land.npz')
    if 'slab' in j:carve(W+'slab.npz',.445,.40,[('Stones',F,.144,.2225,.112,.0013),('Pick a stone. Flick it low and flat.',F,.0258,.2225,.056,.00032)])
    if 'dslab' in j:carve(W+'dslab.npz',.445,.40,[('Stones',F,.144,.2225,.112,.0013),('Pick a stone. Flick it low and flat.',F,.0258,.2225,.056,.00032)],nx=1050)
    if 'dland' in j:polar_terrain(W+'dland.npz',half=44,nth=1500,nr=950,az0=41,lift=1.25)
    if 'dpeb' in j:pack_pebbles(W+'dpeb.npz',(-.30,1.06,.445,.40),half=lambda y:.86*y+.2,y1=6.2,seed=7)
    if 'peb' in j:pack_pebbles(W+'peb.npz',(0,1.06,.445,.40))
