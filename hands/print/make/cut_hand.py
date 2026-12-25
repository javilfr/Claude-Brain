"""Two cuts whose outline I drew myself, because the model lost a hand and the piles."""
from cuts import *
def drawn(name,ph,box,up,polys,rects=(),lines=(),refine=0):
    """polygons/rectangles/lines in pixels of the crop enlarged `up` times; refine: pixels the edge may move to where the picture has one (GrabCut)"""
    a=photo(ph); x0,y0,x1,y1=box; c=cv2.resize(a[y0:y1,x0:x1],None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC); m=np.zeros(c.shape[:2],np.uint8)
    for p in polys: cv2.fillPoly(m,[np.array(p,np.int32)],1)
    for u0,u1,v0,v1 in rects: m[v0:v1,u0:u1]=1
    for p,q,w in lines: cv2.line(m,p,q,1,w)
    if refine:
        k=np.ones((refine,refine),np.uint8); g=np.where(m>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype(np.uint8); g[cv2.erode(m,k)>0]=cv2.GC_FGD; g[cv2.dilate(m,k)==0]=cv2.GC_BGD
        cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.uint8)
        n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype(np.uint8)
    save(name,c,cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2 if refine else .7))
if 1: drawn('woman','group2',(490,240,800,560),3,[[(205,215),(240,198),(270,205),(287,240),(285,265),(280,293),(300,288),(335,300),(355,320),(375,370),(395,430),(420,490),(434,550),(418,562),(400,545),(403,580),(412,605),(430,680),(455,770),(485,820),(480,835),(494,872),(465,887),(410,860),(418,840),(400,770),(365,690),(318,580),(280,650),(245,740),(235,800),(225,837),(190,846),(158,835),(170,798),(195,730),(210,640),(230,545),(237,510),(240,480),(225,420),(200,385),(165,410),(110,405),(62,390),(55,370),(10,350),(8,322),(30,316),(72,350),(130,358),(185,340),(190,300),(205,285),(202,250)]],refine=13)
if 1: drawn('hut','hut',(0,120,540,400),3,[[(330,145),(470,52),(1005,112),(1050,148),(1138,135),(1365,322),(1360,335),(1322,335),(1322,582),(880,592),(655,572),(655,550),(470,545),(300,522),(300,320),(262,312),(300,285),(345,150)]],
 [(297,330,520,600),(363,392,520,610),(392,410,540,636),(435,458,430,642),(537,603,550,636),(640,690,570,652),(690,706,570,650),(741,788,580,665),(790,803,580,655),(855,905,595,680),(935,965,590,650),(983,1010,590,656),(1043,1090,588,665),(1128,1146,588,660),(1165,1200,588,645),(1252,1272,584,660),(1284,1322,580,658),(1320,1500,527,558),(1320,1515,455,467),(1320,1500,488,500),(1362,1385,558,640),(1408,1430,460,655),(1480,1508,455,648),(70,440,430,442),(0,440,465,477),(0,300,508,521),(103,125,520,650),(135,160,432,655),(390,405,437,520)],[((465,560),(520,640),13),((570,570),(622,652),13)])
# the mountain and the larch slope before it are two pieces
a=np.asarray(Image.open(f'{R}/cut/margna.png')); m=a[...,3]/255.; h,w=m.shape
line=np.interp(np.arange(w),[0,160,400,640,800,1024],[258,236,206,212,212,222])-(photo('margna').shape[0]*0)
y=np.arange(h)[:,None]+(355-h+0)*0; off=355-h if h<355 else 0
s=(y+off>line).astype(np.float32); save('mt',a[...,:3],m*np.clip(1-(y+off>line+14),0,1),pad=0); save('slope',a[...,:3],m*s*(y+off<345),pad=0)
# the twig: needles by colour near the stem, the stem drawn
a=photo('twig'); f=a.astype(np.float32); hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV); m=((hsv[...,2]>138)&(f[...,0]-f[...,2]>50)&(hsv[...,1]>105)).astype(np.uint8)
p=np.zeros_like(m); cv2.fillPoly(p,[np.array([(0,0),(60,0),(290,180),(330,330),(520,420),(760,660),(900,840),(970,930),(800,1000),(650,870),(330,640),(90,450),(90,320),(0,210)])],1); m&=p
n,l,st,_=cv2.connectedComponentsWithStats(m); k=st[:,4]>18; k[0]=False; m=k[l].astype(np.uint8)
from scipy.interpolate import splprep,splev
P=np.array([(0,55),(70,150),(150,212),(196,275),(190,345),(215,420),(300,520),(430,615),(565,725),(700,850),(860,905)],float); X,Y=splev(np.linspace(0,1,200),splprep(P.T,s=300)[0])
for i in range(199): cv2.line(m,(int(X[i]),int(Y[i])),(int(X[i+1]),int(Y[i+1])),1,int(13-8*i/199),cv2.LINE_AA)
save('twig',a,m.astype(np.float32),pad=0)
# mountain and slope again: only what hangs together with the upper edge is sky; no squares
def skyless(ph,box,sky):
    a=photo(ph); x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; f=c.astype(np.float32); s=sky(f[...,0],f[...,2],f.max(2)/255).astype(np.uint8); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
    n,l=cv2.connectedComponents(s); keep=np.unique(l[0]); m=(~np.isin(l,keep[keep>0])).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m); return c,(l==1+st[1:,4].argmax()).astype(np.float32)
c,m=skyless('margna',(0,0,1024,355),lambda r,b,v:(b-r>45)&(v>.42)); m=(cv2.GaussianBlur(m,(0,0),1.5)>.5).astype(np.float32); y=np.arange(355)[:,None]
s=(y>line).astype(np.float32); save('mt',c,m*(y<line+30),pad=0); save('slope',c,m*s*(y<345),pad=0)
g=photo('granite'); v,u=np.mgrid[:768,:1024]; q=(np.abs((u-505)/492)**2.5+np.abs((v-372-.0*u)/(352+20*np.sin(u/160)))**2.3<1).astype(np.float32); save('st_granite',g,cv2.GaussianBlur(q,(0,0),1.5),pad=0)
# the true Margna with its flat summit, and the wooded peninsula Chaste before it, from the second photograph
a=photo('margna2'); f=a.astype(np.float32); sky=((f[...,2]-f[...,0]>38)&(f.max(2)>150)&(f[...,1]>120)).astype(np.uint8); sky=cv2.morphologyEx(sky,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); sky[:340]=1
n,l=cv2.connectedComponents(sky); m=(l!=l[0,300]).astype(np.uint8); m[:,1060:]=0; m[798:]=0; cv2.fillPoly(m,[np.array([(872,300),(872,551),(1000,668),(1060,722),(1060,300)])],0); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(1-m,connectivity=4); k=st[:,4]<4000; k[0]=False; m[k[l]]=1; save('mt2',a,m.astype(np.float32),pad=0)
p=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(p,[np.array([(0,592),(83,596),(161,600),(195,603),(230,620),(254,636),(312,645),(356,680),(390,692),(430,690),(469,698),(561,706),(659,706),(703,724),(745,765),(748,797),(0,800)])],1)
v=f.max(2); t=(((f[...,2]-f[...,0]<4)|(v<52))&(p>0)).astype(np.uint8); t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(t); t=(l==1+st[1:,4].argmax()).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(1-t,connectivity=4); k=st[:,4]<300; k[0]=False; t[k[l]]=1; save('chaste',a,t.astype(np.float32),pad=0)
g=photo('granite'); v,u=np.mgrid[:768,:1024]; q=(np.abs((u-500)/468)**2.4+np.abs((v-378+.05*(u-500))/335)**2.2<1).astype(np.float32); save('st_granite',g,cv2.GaussianBlur(q,(0,0),1.5),pad=0)
if not os.path.exists(f'{R}/cut/st_serp.png'): by_points('st_serp','mixed',(465,315,612,415),[(540,360),(505,345),(575,380)],up=6)
t=np.asarray(Image.open(f'{R}/cut/twig.png')); m=t[...,3]/255.; u,v=np.meshgrid(np.arange(t.shape[1]),np.arange(t.shape[0])); save('twig2',t[...,:3],m*(v>318),pad=0)
def quilt(name,out,cols,rows,over=230):
    '''a small photograph of stones -> a large one: turned and mirrored copies joined along the darkest way between the stones, so that no stone is cut'''
    a=photo(name); V=[a,a[::-1,::-1],a[:,::-1],a[::-1]]; V=[np.roll(v,0,0) for v in V]
    def seam(A,B,o):      # A left, B right, both H x W; joined over o columns
        d=(A[:,-o:].astype(np.float32).max(2)+B[:,:o].astype(np.float32).max(2))+.2*np.abs(A[:,-o:].astype(np.float32)-B[:,:o]).sum(2); d=cv2.GaussianBlur(d,(0,0),1.2)**1.5; c=d.copy()
        for y in range(1,len(c)):
            p=np.pad(c[y-1],1,constant_values=1e12); c[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
        x=int(c[-1].argmin()); M=np.zeros(d.shape,bool)
        for y in range(len(c)-1,-1,-1):
            M[y,:x]=True
            if y: x0=max(0,x-1); x=x0+int(c[y-1][x0:x+2].argmin())
        return np.concatenate([A[:,:-o],np.where(M[...,None],A[:,-o:],B[:,:o]),B[:,o:]],1)
    r=np.random.default_rng(3); L=[]; last=-1
    for j in range(rows):
        row=None
        for i in range(cols):
            k=[q for q in range(4) if q!=last][r.integers(3)]; last=k; s=int(r.integers(60,260)); tile=V[k][:,s if i else 0:]; row=tile if row is None else seam(row,tile,over)
        L.append(row)
    w=min(x.shape[1] for x in L); L=[x[:,-w:] if i%2 else x[:,:w] for i,x in enumerate(L)]; R_=L[0]
    for x in L[1:]: R_=seam(R_.transpose(1,0,2),x.transpose(1,0,2),over).transpose(1,0,2)
    cv2.imwrite(f'{R}/ph/{out}.jpg',R_[...,::-1]); print(out,R_.shape)
quilt('mixed','mixed_wide',7,4)

def rounded(name):
    '''a stone that a neighbour bit into: its convex outline, the bite filled with its own colour'''
    a=np.asarray(Image.open(f'{R}/cut/{name}.png')); m=(a[...,3]>127).astype(np.uint8); m=cv2.erode(m,np.ones((9,9),np.uint8)); c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len); q=np.zeros_like(m); cv2.fillPoly(q,[cv2.convexHull(c)],1)
    b=cv2.resize(cv2.inpaint(cv2.resize(a[...,:3],None,fx=.25,fy=.25),cv2.resize(((q>0)&(m==0)).astype(np.uint8),(int(a.shape[1]*.25),int(a.shape[0]*.25)),interpolation=cv2.INTER_NEAREST) if 0 else (cv2.resize(m,(round(a.shape[1]*.25),round(a.shape[0]*.25)))==0).astype(np.uint8),3,cv2.INPAINT_TELEA),(a.shape[1],a.shape[0]))
    save(name+'_r',np.where(m[...,None]>0,a[...,:3],b),cv2.GaussianBlur(q.astype(np.float32),(0,0),2),pad=0)
rounded('st_serp')
