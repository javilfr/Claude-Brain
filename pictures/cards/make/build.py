"""The things on the table, each a function that puts one thing into the Blender scene. Metres; z up; y away from you."""
import bpy, math, numpy as np, os, sys
from mathutils import Matrix, Vector
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE+'/make'); TEX=HERE+'/work/tex/'
import hands
C=lambda: bpy.context.scene.collection
KIND={}   # pass index -> kind of thing; the painter asks for it
def reg(o,kind,name=None):
    i=len(KIND)+1; KIND[i]=(kind,name or o.name); o.pass_index=i; return o
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in v)+(1,)
def mat(name,col='#ffffff',rough=.6,tex=None,metal=0,trans=0,ior=1.45,coat=0,sheen=0,bump=None,sss=0,uv=True,emit=0,tint=None,alpha=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(col); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12; I['Sheen Weight'].default_value=sheen
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.35,.2); I['Subsurface Scale'].default_value=.004
    if emit: I['Emission Color'].default_value=lin(col); I['Emission Strength'].default_value=emit
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex if '/' in tex else TEX+tex+'.png',check_existing=True); t.interpolation='Cubic'; t.extension='EXTEND'; nt.links.new(t.outputs[0],I['Base Color'])
    if bump:
        sc,st,dist=bump; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=4; g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'],n.inputs['Vector']); u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=dist; nt.links.new(n.outputs[0],u.inputs['Height']); nt.links.new(u.outputs[0],I['Normal'])
    return m
def mesh(name,v,f,mats=(),smooth=True,uv=None,mi=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',list(map(int,mi)))
    if uv is not None:
        l=me.uv_layers.new(name='uv'); vi=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,'f4')[vi].ravel())
    o=bpy.data.objects.new(name,me); C().objects.link(o); return o
def sharp(o,ang=35):
    me=o.data; me.set_sharp_from_angle(angle=math.radians(ang)); return o
def place(o,x,y,z=0,rz=0,rx=0,ry=0,s=1): 
    o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(rx),4,'X')@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Scale(s,4); return o
def bevel(o,w,seg=3,ang=40):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); return o
def box(name,sx,sy,sz,m,bev=0,at=(0,0,0)):
    v=[(at[0]+a*sx/2,at[1]+b*sy/2,at[2]+c*sz) for a in(-1,1) for b in(-1,1) for c in(0,1)]
    o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=bool(bev))
    if bev: bevel(o,bev)
    return o
def knit(name='knit',a='#e2a430',b='#a9661a',ribs=44):
    m=M(name,col=a,rough=.95,sheen=.4)
    if 'done' in m: return m
    m['done']=1; nt=m.node_tree; b_=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeUVMap'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0],sp.inputs[0])
    def ma(op,x,y): n=nt.nodes.new('ShaderNodeMath'); n.operation=op; nt.links.new(x,n.inputs[0]); n.inputs[1].default_value=y; return n.outputs[0]
    s=ma('SINE',ma('MULTIPLY',sp.outputs[0],ribs*2*math.pi),0); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.15; r.color_ramp.elements[0].color=lin(b); r.color_ramp.elements[1].position=.55; r.color_ramp.elements[1].color=lin(a)
    nt.links.new(ma('ADD',ma('MULTIPLY',s,.5),.5),r.inputs[0]); nt.links.new(r.outputs[0],b_.inputs['Base Color']); return m
def lathe(name,prof,m,n=96,mi=None):
    v=[];f=[]; 
    for r,z in prof: v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    ms=[]
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); ms.append(mi[j] if mi else 0)
    return sharp(mesh(name,v,f,m,mi=ms if mi else None),50)
def tube(name,path,r,m,n=10,closed=False):
    path=np.asarray(path,float); N=len(path); v=[];f=[]; r=np.broadcast_to(r,(N,)) if np.ndim(r)==0 else np.asarray(r)
    t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; up=np.array([0,0,1.])
    for i in range(N):
        a=np.cross(t[i],up); a=a if np.linalg.norm(a)>1e-3 else np.cross(t[i],(1,0,0)); a/=np.linalg.norm(a); b=np.cross(a,t[i])
        v+=[path[i]+r[i]*(math.cos(2*math.pi*k/n)*a+math.sin(2*math.pi*k/n)*b) for k in range(n)]
    for i in range(N-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+=[tuple(range(n)),tuple(range((N-1)*n,N*n))[::-1]]; return mesh(name,v,f,m)
# ---------------------------------------------------------------- cards, chips
_m={}
def M(key,**k):
    if key not in _m or _m[key].name not in bpy.data.materials: _m[key]=mat(key,**k)
    return _m[key]
CW,CH=.0635,.0889
def card(tex,kind='card',bend=.0009,seed=0,s=1,back='back',thick=.0004,name=None):
    r=np.random.default_rng(seed); n=26; m=34; R=.0033; pts=[]
    for q,(cx,cy) in enumerate(((CW/2-R,CH/2-R),(-CW/2+R,CH/2-R),(-CW/2+R,-CH/2+R),(CW/2-R,-CH/2+R))):
        for i in range(7): a=math.pi/2*(q+i/6); pts.append((cx+R*math.cos(a),cy+R*math.sin(a)))
    # a grid pressed into the round-cornered outline
    X=np.linspace(-1,1,n);Y=np.linspace(-1,1,m); V=[];UV=[]
    ph=r.uniform(-1,1,3)
    for y in Y:
        for x in X:
            px,py=x*CW/2,y*CH/2; ex,ey=abs(px)-(CW/2-R),abs(py)-(CH/2-R)
            if ex>0 and ey>0:
                d=math.hypot(ex,ey); 
                if d>R: px=math.copysign(CW/2-R+ex*R/d,px); py=math.copysign(CH/2-R+ey*R/d,py)
            z=bend*(y*y*(1+.3*ph[0])+.35*x*x+.25*ph[1]*x*y); V.append((px,py,z)); UV.append((px/CW+.5,py/CH+.5))
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]; k=len(V)
    V+= [(a,b,c-thick) for a,b,c in V]; UV+=[(1-u,v) for u,v in UV]; F2=[(d+k,c+k,b+k,a+k) for a,b,c,d in F]; mi=[0]*len(F)+[1]*len(F2)
    rim=[i for i in range(n)]+[j*n+n-1 for j in range(1,m)]+[(m-1)*n+i for i in range(n-2,-1,-1)]+[j*n for j in range(m-2,0,-1)]
    F3=[(rim[i],rim[i]+k,rim[(i+1)%len(rim)]+k,rim[(i+1)%len(rim)]) for i in range(len(rim))]; mi+=[2]*len(F3)
    f=M('card_'+tex,tex=tex,rough=.38,coat=.25); b=M('card_'+back,tex=back,rough=.38,coat=.25); e=M('card_edge',col='#efe6cf',rough=.7)
    o=mesh(name or 'card_'+tex,V,F+F2+F3,[f,b,e],uv=UV,mi=mi); sharp(o,30); o.scale=(s,s,s); return reg(o,kind)
def chip(col,kind='chip',name=None,r=.0195,h=.0033):
    n=64; b=.0004; V=[(0,0,h)]; UV=[(.5,.5)]; F=[];mi=[]
    prof=[(r*.97,h),(r,h-b),(r,b),(r*.97,0)]
    for q,z in prof:
        for i in range(n+1): 
            a=2*math.pi*i/n; V.append((q*math.cos(a),q*math.sin(a),z)); UV.append((.5+.5*q/r*math.cos(a),.5+.5*q/r*math.sin(a)))
    N=n+1
    for i in range(n): F.append((0,1+i,1+i+1)); mi.append(0)
    for i in range(n): F.append((1+i,1+N+i,1+N+i+1,1+i+1)); mi.append(0)
    k=len(V)
    for z in (h-b,b):
        for i in range(n+1): a=2*math.pi*i/n; V.append((r*math.cos(a),r*math.sin(a),z)); UV.append((i/n,1 if z>b*2 else 0))
    for i in range(n): F.append((k+i,k+N+i,k+N+i+1,k+i+1)); mi.append(1)
    for i in range(n): F.append((1+2*N+i,1+3*N+i,1+3*N+i+1,1+2*N+i+1)); mi.append(0)
    V.append((0,0,0)); UV.append((.5,.5)); z=len(V)-1
    for i in range(n): F.append((z,1+3*N+i+1,1+3*N+i)); mi.append(0)
    me=mesh(name or 'chip_'+col,V,F,[M('chipf_'+col,tex='chip_'+col,rough=.42,coat=.15),M('chipe_'+col,tex='edge_'+col,rough=.45,coat=.1)],uv=UV,mi=mi); sharp(me,25); return me
def stack(cols,x,y,seed=0,z=0,kind='chip',s=1):
    r=np.random.default_rng(seed); out=[]
    for i,c in enumerate(cols):
        o=chip(c); place(o,x+r.normal(0,.0006),y+r.normal(0,.0006),z+i*.0033*s,rz=r.uniform(0,360),s=s); out.append(o); reg(o,kind)
    return out
# ---------------------------------------------------------------- tray, shoe, holder
def group(name,at,rz=0,s=1):
    e=bpy.data.objects.new(name,None); C().objects.link(e); e.location=at; e.rotation_euler=(0,0,math.radians(rz)); e.scale=(s,s,s); return e
def under(e,*os):
    for o in os: 
        for q in (o if isinstance(o,list) else [o]): q.parent=e
    return e
def tray(rows,length=.155,pitch=.0415,seed=4):
    """rows: colours of every row from left to right, as [(colour, how many), ...] from the dealer's side to yours"""
    n=len(rows); W=n*pitch+.022; D=length+.026; rr=np.random.default_rng(seed); e=group('tray',(0,0,0)); parts=[]
    # the trough: a sheet with round valleys
    V=[];F=[]; seg=14; xs=[]
    for i in range(n):
        for j in range(seg+1): a=math.pi*j/seg; xs.append((-n*pitch/2+pitch*(i+.5)-.0203*math.cos(a),.0215-.0180*math.sin(a)))
    for y in (-length/2,length/2):
        V+=[(x,y,z+(.012 if y>0 else 0)) for x,z in xs]
    N=len(xs); F=[(i,i+1,N+i+1,N+i) for i in range(N-1)]
    o=mesh('tray_bed',V,F,M('traybed',col='#241a18',rough=.55,sheen=.3)); parts.append(reg(o,'traybed'))
    wood=M('traywood',col='#6d2f18',rough=.28,coat=.6); brass=M('brass',col='#d9a441',rough=.25,metal=1)
    for nm,sx,sy,x,y,h in (('l',.011,D,-W/2+.0055,0,.030),('r',.011,D,W/2-.0055,0,.030),('f',W,.013,0,-D/2+.0065,.026),('b',W,.013,0,D/2-.0065,.040)):
        parts.append(reg(box('tray_'+nm,sx,sy,h,wood,.0025,at=(x,y,0)),'wood'))
    for x in (-1,1):
        for y in (-1,1): 
            q=lathe('screw',[(.0001,.0016),(.0026,.0012),(.0032,0)],brass,20); q.location=(x*(W/2-.0055),y*(D/2-.0065),.0262 if y<0 else .0402); parts.append(reg(q,'brass'))
    for i,row in enumerate(rows):
        y=length/2-.004
        for col,k in row:
            for _ in range(k):
                o=chip(col); a=math.degrees(math.atan2(.012,length)); 
                o.matrix_world=Matrix.Translation((-n*pitch/2+pitch*(i+.5)+rr.normal(0,.0002),y,.0232+.012*(y+length/2)/length))@Matrix.Rotation(math.radians(90-a+rr.normal(4,1.2)),4,'X')@Matrix.Rotation(rr.uniform(0,6.28),4,'Z'); y-=.00352; parts.append(reg(o,'chiprow'))
    under(e,parts); return e
def clear(name='acryl',tint='#f4fbfa',rough=.02): return M(name,col=tint,rough=rough,trans=1,ior=1.3)
def holder(w=.072,d=.098,h=.105):
    """the discard holder: a foot, a back and two sides of clear plastic, open to the front and above"""
    e=group('holder',(0,0,0)); a=clear(); t=.0035; edge=M('acryledge',col='#bfeee6',rough=.15,emit=.10); p=[]
    p.append(reg(box('hold_base',w,d,.007,M('holdfoot',col='#8e1f1c',rough=.35,coat=.4),.0015),'plastic')); 
    p.append(reg(box('hold_l',t,d,h,a,at=(-w/2+t/2,0,.007)),'clear')); p.append(reg(box('hold_r',t,d,h,a,at=(w/2-t/2,0,.007)),'clear')); p.append(reg(box('hold_b',w-2*t,t,h,a,at=(0,d/2-t/2,.007)),'clear'))
    # polished edges catch the lamp
    z=h+.007; r=.0009
    for P0,P1 in (((-w/2+t/2,-d/2,z),(-w/2+t/2,d/2,z)),((w/2-t/2,-d/2,z),(w/2-t/2,d/2,z)),((-w/2,d/2-t/2,z),(w/2,d/2-t/2,z)),((-w/2+t/2,-d/2,.007),(-w/2+t/2,-d/2,z)),((w/2-t/2,-d/2,.007),(w/2-t/2,-d/2,z)),((-w/2,d/2,.007),(-w/2,d/2,z)),((w/2,d/2,.007),(w/2,d/2,z))):
        p.append(reg(tube('hold_e',[P0,((np.array(P0)+P1)/2),P1],r*1.5,edge,6),'edge'))
    return under(e,p)
def shoe(n=308,cut=66,seed=2,w=.080,lean=38):
    """six decks lying back against the slope, their edges to be seen from above; mouth towards -y"""
    e=group('shoe',(0,0,0)); p=[]; r=np.random.default_rng(seed); L=.255; blk=M('shoeblack',col='#1b1a20',rough=.22,coat=.6); a=clear('smoke',tint='#d8e4ea'); t=.004
    side=[(-L/2,.0),(L/2,0),(L/2,.098),(-.020,.098),(-L/2,.030)]
    for sg in (-1,1):
        V=[(sg*w/2+dx,y,z) for dx in (-t/2,t/2) for y,z in side]; k=len(side); F=[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
        p.append(reg(mesh('shoe_side',V,F,blk if sg>0 else a,smooth=False),'plastic' if sg>0 else 'clear'))
    for sg in (-1,1):
        path=[(sg*w/2,y,z) for y,z in side[2:]]; 
        for q0,q1 in zip(path[:-1],path[1:]): p.append(reg(tube('shoe_rim',[q0,(np.array(q0)+q1)/2,q1],.0028,M('shoerim',col='#b5201c',rough=.25,coat=.6),8),'plastic'))
    p.append(reg(box('shoe_floor',w,L,.006,blk),'plastic')); p.append(reg(box('shoe_back',w,.006,.098,blk,.001,at=(0,L/2-.003,0)),'plastic'))
    p.append(reg(tube('shoe_rimb',[(-w/2,L/2,.098),(0,L/2,.098),(w/2,L/2,.098)],.0028,M('shoerim',col='#b5201c',rough=.25,coat=.6),8),'plastic'))
    # the front plate with the mouth: the thumb's round window
    la=math.radians(lean); 
    def T(u,v,d): # u across, v up the slope, d depth into the pack
        y=-L/2+.012+v*math.cos(la)*1.0+d*math.sin(la)*1.0; z=.010+v*math.sin(la)-d*math.cos(la)*0; return (u,y+0*d,z)
    # cards stand on their long edge and lean back
    up=np.array([0,math.cos(math.radians(62)),math.sin(math.radians(62))]); nrm=np.array([0,math.sin(math.radians(62)),-math.cos(math.radians(62))])
    base=np.array([0,-L/2+.028,.008]); step=.158/n
    for i in range(n):
        c0=base+np.array([0,1,0])*(i*step/ math.sin(math.radians(62))*.98); hgt=CW; jx=r.normal(0,.0005); jz=abs(r.normal(0,.0005)); col='cut' if i==n-cut else 'c%d'%(i%3)
        ww=CH*.80
        if col=='cut': jz=.0075; jx=.0028
        A=c0+up*jz; q=[A+np.array([-ww/2+jx,0,0]),A+np.array([ww/2+jx,0,0]),A+np.array([ww/2+jx,0,0])+up*hgt,A+np.array([-ww/2+jx,0,0])+up*hgt]; th=np.array([0,1,0])*step*(.78 if col!='cut' else 3.0)
        V=q+[b+th for b in q]; F=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
        m={'cut':M('cutcard',col='#ffc400',rough=.35),'c0':M('sc0',col='#fdf7e6',rough=.6),'c1':M('sc1',col='#e9dfc6',rough=.6),'c2':M('sc2',col='#f6eed9',rough=.6)}[col]
        p.append(reg(mesh('shoecard',V,F,m,smooth=False),'cutcard' if col=='cut' else 'cardedge','shoecards'))
    # the plate in front, and the next card in the mouth
    f=base+np.array([0,-.004,0]); q=[(-w/2+.001,f[1]-.002,.030),(w/2-.001,f[1]-.002,.030)]; tp=up*.052
    V=[(-w/2+.001,*(f+up*.021)[1:]),(w/2-.001,*(f+up*.021)[1:]),(w/2-.001,*(f+up*.040)[1:]),(-w/2+.001,*(f+up*.040)[1:])]; th=np.array([0,-.004,.0]); V=[np.array(v) for v in V]; V+=[v+th for v in V]
    p.append(reg(mesh('shoe_plate',V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],blk,smooth=False),'plastic'))
    fc=card('back',seed=8,bend=.0002,name='frontcard'); fc.data.materials[0]=M('card_back'); fc.matrix_world=Matrix.Translation(tuple(base+np.array([0,-.0012,0])+up*(CW/2)))@Matrix.Rotation(math.radians(62),4,'X')@Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Scale(.80,4); p.append(fc)
    nx=card('Kd',seed=9,bend=.0004,name='nextcard'); nx.data.materials[0]=M('card_back',tex='back',rough=.38,coat=.25)
    nx.matrix_world=Matrix.Translation((0,-L/2+.004,.0115))@Matrix.Rotation(math.radians(20),4,'X')@Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Scale(.86,4); p.append(nx)
    return under(e,p)
# ---------------------------------------------------------------- hands and sleeves
SKIN=dict(a=('#dba07e',.45),b=('#8c5638',.42),c=('#e3ad8b',.45))
def skin(k):
    c,r=SKIN[k]; m=M('skin_'+k,col=c,rough=r,sss=.12); 
    if 'done' in m: return m
    m['done']=1; nt=m.node_tree; b=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='col'; nt.links.new(at.outputs[0],b.inputs['Base Color']); return m
def arm(name,pose,side,sex,at,yaw,pitch=0,roll=0,z=None,s=1,tone='a',sleeve=None,floor=0.0):
    """at: where the middle knuckle is, seen from above; yaw: where the fingers point (0 = to the right, 90 = away from you); palm down"""
    P=hands.POSES[pose] if isinstance(pose,str) else pose; v,f=hands.hand(sex,P,side); v0=hands.rest(sex)[0]/100
    p0,_,jt,_=hands.rest(sex); sg=-1 if side=='R' else 1; k=jt['middle'][0]/100*np.array([1,sg,1])
    R=np.array(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(-pitch),3,'Y')@Matrix.Rotation(math.radians(roll),3,'X'))@np.diag([1,-1,-1.])
    q=(v-k)@R.T*s; q[:,:2]+=np.array(at)
    hp=v0[:,0]>.05
    dz=(z if z is not None else floor)-q[hp,2].min(); q[:,2]+=dz
    o=mesh(name,q,f,skin(tone)); reg(o,'skin')
    # colour of the skin: knuckles and tips redder, nails paler, veins cooler
    base=np.array(lin(SKIN[tone][0])[:3]); x=v0; c=np.tile(base,(len(q),1)); 
    def spot(j,r,col,a):
        d=np.linalg.norm(p0/100-j/100,axis=1); w=np.exp(-(d/r)**2)*a; c[:]=c*(1-w[:,None])+np.array(col)*w[:,None]
    red=base*np.array([1.05,.62,.55])
    for n in hands.F+('thumb',):
        for i in range(4): spot(jt[n][i]+np.array([0,0,-.7 if i<3 else 0]),.011 if i<3 else .010,red,.5 if i<3 else .55)
    for n in hands.F+('thumb',):
        j2,j3=jt[n][2]/100,jt[n][3]/100; dd=(j3-j2)/np.linalg.norm(j3-j2); up=np.array([0,0,-1.]) if n!='thumb' else np.array([-.30,.45,-.72]); up=up-dd*(up@dd); up/=np.linalg.norm(up); lat=np.cross(dd,up)
        r_=p0/100-j2; L_=np.linalg.norm(j3-j2); t_=(r_@dd)/L_; h_=r_@up; w_=r_@lat; k_=1.15 if n=='thumb' else .85 if n=='pinky' else 1.
        e=np.maximum(np.abs(w_)/(.0050*k_),np.abs(t_-.80)/.25); near=(np.linalg.norm(r_-dd*np.clip(r_@dd,0,L_)[:,None],axis=1)<.014)&(h_>.0015)&(t_>.3)
        nail=near&(e<1); rim=near&(e>=1)&(e<1.28); dk=base[0]<.4; c[nail]=base*np.array([1.05,.98,1.0])*(.78 if dk else .5)+np.array([.95,.60,.50])*(.22 if dk else .5); tip=nail&(t_>.985); c[tip]=np.array([.95,.84,.72])*(.55 if dk else 1); c[rim]=base*np.array([.62,.42,.36])
        if n!='thumb':  # the folds over the middle joints
            for q_,wd in ((1,.0052),(2,.0036)):
                jj=jt[n][q_]/100; d2=(jt[n][q_+1]-jt[n][q_-1]); d2=d2/np.linalg.norm(d2); r2=p0/100-jj; s2=r2@d2; ok=(np.abs(s2)<wd)&((r2@np.array([0,0,-1.]))>.002)&(np.linalg.norm(r2,axis=1)<.014); c[ok]*=(1-.30*np.cos(s2[ok]/wd*3*math.pi).clip(0,1))[:,None]*np.array([1,.9,.88])+0
    a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(c,0,1),np.ones(len(c))].astype('f4').ravel())
    # the middle line of the forearm, for the sleeve
    T0=None; ax=[]
    for X in np.linspace(.030,-.17,14):
        w=np.abs(v0[:,0]-X)<.004; ax.append((q[w].mean(0),np.linalg.norm(q[w]-q[w].mean(0),axis=1).mean()))
    return o,ax
def sleeve(name,ax,mats,start=.02,ease=1.28,fold=1,seed=0,beyond=None,cuff=True,cuffmat=None,frames=46,stripe=None,crush=1.16,n=72,m=96,arm=None,link=True):
    """a sleeve of real cloth, let fall over the arm: pinned at the cuff and at its far end, a little too long for its way"""
    P=np.array([a for a,_ in ax]); R=np.array([r for _,r in ax])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    pts=list(P); rad=list(R)
    if beyond is not None:
        for b,rr in beyond: pts.append(np.array(b,float)); rad.append(rr)
    pts=np.array(pts); rad=np.array(rad); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    # smooth the way
    u=np.linspace(start,d[-1],m); 
    from scipy.interpolate import PchipInterpolator as PI
    path=PI(d,pts)(u); r=PI(d,rad)(u)*ease+.002; r[:3]=r[0]
    rng=np.random.default_rng(seed); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    V=[];UV=[]; up=np.array([0,0,1.])
    for i in range(m):
        a=np.cross(t[i],up); a/=np.linalg.norm(a); b=np.cross(a,t[i])
        for k in range(n):
            th=2*math.pi*k/n; w=1+.035*math.sin(3*th+u[i]*60+seed)+.03*math.sin(5*th-u[i]*95+2*seed)+rng.normal(0,.006); q=path[i]+r[i]*w*(math.cos(th)*a+math.sin(th)*b); q[2]=max(q[2],.0025); V.append(q); UV.append((k/n,u[i]))
    F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]
    import hashlib; key=hashlib.md5(np.round(np.array(V),4).tobytes()+repr((fold,crush,frames)).encode()).hexdigest()[:12]; kept=HERE+f'/work/sleeve_{key}.npy'
    done=os.path.exists(kept)
    o=mesh(name,np.load(kept) if done else V,F,mats,uv=UV); reg(o,'sleeve')
    if done: finish(o)
    else: o['kept']=kept
    if not done:
        g=o.vertex_groups.new(name='pin'); g.add(list(range(0,2*n))+list(range((m-2)*n,m*n)),1,'REPLACE')
        c=o.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=5; s.mass=.18; s.tension_stiffness=18; s.compression_stiffness=18; s.shear_stiffness=6; s.bending_stiffness=.05*fold; s.vertex_group_mass='pin'; s.shrink_min=1-crush; s.time_scale=1.0
        c.collision_settings.collision_quality=2; c.collision_settings.distance_min=.0012; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.0012
        c.point_cache.frame_start=1; c.point_cache.frame_end=frames
    if cuff:
        # a stiff double band round the wrist, with its button
        i0=0; a=path[0]; tt=t[0]; ra=r[0]*1.05; A=np.cross(tt,up); A/=np.linalg.norm(A); B=np.cross(A,tt); prof=[(-.018,1.0),(-.0195,1.035),(-.018,1.07),(.014,1.13),(.0155,1.10),(.014,1.05)]; V=[];F=[]
        for dd,k in prof:
            for j in range(64): th=2*math.pi*j/64; q=a+tt*dd+ra*k*(math.cos(th)*A+math.sin(th)*B); q[2]=max(q[2],.0008+.001*k); V.append(q)
        for i in range(len(prof)-1):
            for j in range(64): F.append((i*64+j,i*64+(j+1)%64,(i+1)*64+(j+1)%64,(i+1)*64+j))
        co=mesh(name+'_cuff',V,F,cuffmat or mats,uv=[(j/64,i/len(prof)*.06) for i in range(len(prof)) for j in range(64)]); sharp(co,60); reg(co,'cuff')
    return o
def finish(o):
    s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.0009
def settle(frames=46,colliders=()):
    if not any(m.type=='CLOTH' for o in bpy.data.objects for m in o.modifiers): return
    real=colliders; colliders=[]
    for o in real: # a lighter copy of the arm is enough for the cloth to lie on
        q=bpy.data.objects.new('low',o.data.copy()); C().objects.link(q); m=q.modifiers.new('d','DECIMATE'); m.ratio=.05; dg=bpy.context.evaluated_depsgraph_get(); q.data=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); colliders.append(q)
    for o in colliders: 
        if not any(m.type=='COLLISION' for m in o.modifiers): o.modifiers.new('col','COLLISION'); o.collision.thickness_outer=.0015; o.collision.damping=.9
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.objects):
        if any(m.type=='CLOTH' for m in o.modifiers):
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.modifiers.clear(); o.data=me; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); np.save(o['kept'],v.reshape(-1,3)); finish(o)
    for o in colliders: bpy.data.objects.remove(o)
