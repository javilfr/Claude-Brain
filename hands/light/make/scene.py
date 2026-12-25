"""scene.py: builds the lake in Blender and renders it.   python3 scene.py phone|desk scale samples out.hdr [crop x0 x1 y0 y1]
 Parts that serve another subject: Mat (node trees in one line), grid_mesh, scatter (instances with their own colour), rock_material, water_material, card (a cut-out photograph standing in the scene, seen in the mirror too), reeds."""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Euler,noise
HERE=os.path.dirname(os.path.abspath(__file__));W=HERE+'/../work/';CUT=HERE+'/../cut/'
sys.path.insert(0,HERE)
from world import Ground
import setting
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES'
LITE=bool(os.environ.get('LITE'))     # for parts where sky and fells are only mirrored: a third of the memory
PH=1/setting.EXPOSURE     # a photograph of brightness 1 comes out as 1
class Mat:
    """m=Mat('name'); m.n('ShaderNodeMath',operation='ADD',i={0:a,1:b},o=0) -> socket; numbers, tuples and sockets may be mixed"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear()
    def n(s,kind,i={},o=0,**k):
        x=s.t.nodes.new('ShaderNode'+kind)
        for a,b in k.items():setattr(x,a,b)
        for a,b in i.items():s.put(x.inputs[a],b)
        return x.outputs[o]
    def put(s,inp,b):
        if isinstance(b,bpy.types.NodeSocket):s.t.links.new(b,inp)
        elif isinstance(b,(tuple,list)) and inp.type=='RGBA' and len(b)==3:inp.default_value=(*b,1)
        else:inp.default_value=b
    def f(s,op,a,b=0.,c=0.,clamp=False):return s.n('Math',{0:a,1:b,2:c},operation=op,use_clamp=clamp)
    def mix(s,f,a,b,kind='MIX'):
        x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=kind;I=[q for q in x.inputs if q.enabled];
        s.put(x.inputs[0],f);s.put(x.inputs[6],a);s.put(x.inputs[7],b);return x.outputs[2]
    def ramp(s,v,a,b,lo=0.,hi=1.):return s.n('MapRange',{0:v,1:a,2:b,3:lo,4:hi},interpolation_type='SMOOTHSTEP')
    def grey(s,v):return s.n('CombineColor',{0:v,1:v,2:v})
    def img(s,path,vec=None,o=0,raw=False,ext='CLIP'):
        x=s.t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(os.path.abspath(path),check_existing=True);x.extension=ext;x.interpolation='Cubic'
        if raw:x.image.colorspace_settings.name='Non-Color'
        if vec is not None:s.put(x.inputs[0],vec)
        return x.outputs[o]
    def out(s,surf):s.t.links.new(surf,s.t.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return s.m
def obj(me,mat=None):
    o=bpy.data.objects.new(me.name,me);S.collection.objects.link(o)
    if mat:me.materials.append(mat)
    return o
def raw_mesh(name,v,f,smooth=True):
    """v (n,3), f (m,3|4) -> mesh, fast"""
    me=bpy.data.meshes.new(name);v=np.asarray(v,np.float32);f=np.asarray(f,np.int32);k=f.shape[1]
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*k)
    me.polygons.foreach_set('use_smooth',np.full(len(f),smooth));me.update(calc_edges=True);return me
def grid_mesh(name,V,keep=None,uv=False,**att):
    """V (h,w,3) -> mesh of quads; att: per-vertex arrays (h,w) or (h,w,3)"""
    h,w=V.shape[:2];i=np.arange(h*w).reshape(h,w);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    if keep is not None:k=keep.ravel();f=f[k[f].all(1)]
    me=raw_mesh(name,V.reshape(-1,3),f)
    for n,a in att.items():
        a=np.asarray(a,np.float32)
        if a.ndim==3:x=me.attributes.new(n,'FLOAT_VECTOR','POINT');x.data.foreach_set('vector',a.ravel())
        else:x=me.attributes.new(n,'FLOAT','POINT');x.data.foreach_set('value',a.ravel())
    if uv:
        u=me.uv_layers.new(name='UV');g=np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),-1).reshape(-1,2);u.data.foreach_set('uv',g[f.ravel()].astype(np.float32).ravel())
    return me
def ico(sub,seed,flat=0.,rough=.10,facet=.0):
    """a pebble of half axes 1: a ball pushed about by slow noise, its tops worn flat"""
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);r=np.random.default_rng(seed);o=Vector(r.uniform(-50,50,3))
    pl=[(Vector(r.normal(size=3)).normalized(),r.uniform(.70,.93)) for _ in range(int(facet))]
    for v in b.verts:
        p=v.co.copy();e=2.0+flat;q=(abs(p.x)**e+abs(p.y)**e+abs(p.z)**e)**(-1/e);p=p*(q*.6+.4)
        k=1+rough*1.6*noise.noise(p*.9+o)+rough*.8*noise.noise(p*2.1+o)+rough*.16*noise.noise(p*6+o)+rough*.05*noise.noise(p*15+o)
        p*=k
        for n,d in pl:
            t=p.dot(n)-d
            if t>0:p-=n*t*.82
        v.co=p
    me=bpy.data.meshes.new(f'peb{seed}');b.to_mesh(me);b.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));return me
def bottom(m,col,z,P):
    """what the water does to a colour that lies under it: wet edge, caustic light, depth"""
    under=m.f('SUBTRACT',0.,z)
    c=m.img(W+'caus.png',m.n('VectorMath',{0:P,1:(1/1.6,1/1.6,1.)},operation='MULTIPLY'),raw=True,ext='REPEAT')
    c=m.f('MULTIPLY',m.n('SeparateColor',{0:c}),255/64);k=m.f('MULTIPLY',m.ramp(under,.005,.10),m.ramp(under,1.0,.3,.25,1.))
    c=m.f('ADD',1.,m.f('MULTIPLY',m.f('SUBTRACT',c,.95),m.f('MULTIPLY',k,1.0)))
    col=m.mix(1.,col,m.grey(c),'MULTIPLY')
    d=m.f('MAXIMUM',under,0.);t=m.n('CombineColor',{0:m.f('EXPONENT',m.f('MULTIPLY',d,-3.6)),1:m.f('EXPONENT',m.f('MULTIPLY',d,-1.7)),2:m.f('EXPONENT',m.f('MULTIPLY',d,-1.9))})
    return m.mix(1.,m.mix(1.,col,t,'MULTIPLY'),m.mix(1.,(.020,.052,.050),m.n('Invert',{1:t}),'MULTIPLY'),'ADD')
def rock_material(name,inst=True,col=(.3,.3,.3),speck=0.,vein=0.,band=0.,scale=1.,rnd=.5,wetness=None,band_col=(.5,.4,.3),speck_col=(.05,.05,.05),bump=.0006):
    """one shader for all stones. inst: colour, kind and chance come from the instance; otherwise from the arguments"""
    m=Mat(name);P=m.n('NewGeometry',o='Position');z=m.n('SeparateXYZ',{0:P},o=2)
    if inst:
        A=lambda n,o:m.n('Attribute',attribute_type='INSTANCER',attribute_name=n,o=o)
        col=A('col',1);rnd=A('rnd',2);kind=A('kind',2);co=m.n('TexCoord',o='Object')
        co=m.n('VectorMath',{0:co,1:m.n('CombineXYZ',{0:m.f('MULTIPLY',rnd,91.),1:m.f('MULTIPLY',rnd,47.),2:m.f('MULTIPLY',rnd,17.)})},operation='ADD')
        is_=lambda k:m.f('COMPARE',kind,float(k),.4)
        speck=m.f('ADD',is_(0),m.f('ADD',m.f('MULTIPLY',is_(1),.8),m.f('MULTIPLY',is_(4),.4)))
        vein=m.f('MULTIPLY',m.f('ADD',is_(2),m.f('ADD',is_(3),is_(7))),m.f('GREATER_THAN',m.f('FRACT',m.f('MULTIPLY',rnd,7.)),.80))
        band=m.f('MULTIPLY',m.f('ADD',is_(5),is_(8)),.45);sc=1.
    else:co=m.n('TexCoord',o='Object');sc=scale
    N=lambda s,d,o=0,r=.55:m.n('TexNoise',{'Vector':co,'Scale':s*sc,'Detail':d,'Roughness':r},o=o)
    n1=N(1.3,4.);n2=N(7.,5.,r=.7);n3=N(26.,2.)
    c=m.mix(1.,col,m.grey(m.f('ADD',.45,m.f('ADD',m.f('MULTIPLY',n1,.65),m.f('MULTIPLY',n2,.45)))),'MULTIPLY')
    # granite: dark mica, pale feldspar
    wob=lambda a,s_:m.n('VectorMath',{0:co,1:m.n('VectorMath',{0:m.n('TexNoise',{'Vector':co,'Scale':s_*sc,'Detail':3.},o=1),1:(a,a,a)},operation='MULTIPLY')},operation='ADD')
    v=m.n('TexVoronoi',{'Vector':wob(.11,14.),'Scale':19.*sc},o='Color');v=m.n('SeparateColor',{0:v})
    g=m.mix(m.f('MULTIPLY',m.ramp(m.f('ADD',v,m.f('MULTIPLY',n3,.35)),1.0,1.08),.75),c,m.mix(.75,c,(.62,.54,.48)));g=m.mix(m.f('MULTIPLY',m.ramp(m.f('ADD',v,m.f('MULTIPLY',n3,.4)),.36,.29),.8),g,speck_col)
    c=m.mix(speck,c,g)
    # bedding: thin uneven layers, a few of them strong
    be=lambda q:m.n('TexNoise',{'Vector':m.n('VectorMath',{0:wob(.16,1.1),1:q},operation='MULTIPLY'),'Scale':sc if inst else sc*.5,'Detail':3.,'Roughness':.62})
    w=m.f('ADD',m.f('MULTIPLY',be((.35,5.,2.2)),.6),m.f('MULTIPLY',be((.6,14.,5.)),.4));c=m.mix(m.f('MULTIPLY',band,m.ramp(w,.46,.60)),c,m.mix(1.,c,(1.9,1.65,1.4),'MULTIPLY') if inst else band_col)
    q=m.n('SeparateXYZ',{0:co});y=m.n('SeparateXYZ',{0:co},o=1);l=m.f('ABSOLUTE',m.f('ADD',m.f('ADD',m.f('MULTIPLY',q,.8),m.f('MULTIPLY',y,.6)),m.f('MULTIPLY',m.f('SUBTRACT',n1,.5),1.1)))
    if inst:l=m.f('ABSOLUTE',m.f('SUBTRACT',m.f('FRACT',m.f('MULTIPLY',l,.55)),.5))
    c=m.mix(m.f('MULTIPLY',vein,m.ramp(m.f('ADD',l,m.f('MULTIPLY',m.f('SUBTRACT',n2,.5),.06)),.075,.045)),c,(.60,.57,.51))
    # water line: dark and shining below, pale and dull above
    wl=m.f('ADD',z,m.f('MULTIPLY',m.f('SUBTRACT',m.n('TexNoise',{'Vector':P,'Scale':5.,'Detail':3.}),.5),.05));wet=m.ramp(wl,.040,.018) if wetness is None else wetness
    dry=m.mix(.22,m.mix(1.,c,(1.45,1.42,1.38),'MULTIPLY'),(.34,.32,.29));wc=m.mix(1.,m.n('Gamma',{0:c,1:1.12}),(.92,.92,.92),'MULTIPLY');c=m.mix(wet,dry,wc)
    c=bottom(m,c,z,P)
    b=m.n('Bump',{'Strength':1.,'Distance':1.,'Height':m.f('MULTIPLY',m.f('ADD',m.f('ADD',n2,m.f('MULTIPLY',n3,.35)),m.f('MULTIPLY',N(70.,3.,r=.7),0. if inst else .30)),m.f('MULTIPLY',m.f('SUBTRACT',1.15,wet),bump))})
    return m.out(m.n('BsdfPrincipled',{'Base Color':c,'Roughness':m.f('ADD',.80,m.f('MULTIPLY',wet,-.58)),'Specular IOR Level':m.f('ADD',.25,m.f('MULTIPLY',wet,.35)),'Normal':b}))
def scatter(npz,mat,nvar=36):
    """instances of nvar different pebbles by geometry nodes: npz with pos, rot, scl, kind, col, rnd"""
    d=np.load(npz);n=len(d['pos']);c=bpy.data.collections.new('pebs')
    for k in range(nvar):
        me=ico(4,100+k,flat=[0,.5,1.2][k%3],rough=[.11,.15,.09,.13][k%4],facet=[0,2,4,1,3][k%5]);me.materials.append(mat);c.objects.link(bpy.data.objects.new(f'v{k:02d}',me))
    me=bpy.data.meshes.new('pts');me.vertices.add(n);me.vertices.foreach_set('co',d['pos'].ravel())
    r=np.random.default_rng(3)
    for a,t,k in [('rot','FLOAT_VECTOR','vector'),('scl','FLOAT_VECTOR','vector'),('col','FLOAT_VECTOR','vector')]:me.attributes.new(a,t,'POINT').data.foreach_set(k,d[a].astype(np.float32).ravel())
    me.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',d['rnd']);me.attributes.new('kind','FLOAT','POINT').data.foreach_set('value',d['kind'].astype(np.float32));me.attributes.new('var','INT','POINT').data.foreach_set('value',r.integers(0,nvar,n).astype(np.int32))
    o=obj(me);g=bpy.data.node_groups.new('sc','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes;L=g.links.new;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');p=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs[0].default_value=c;ci.inputs[1].default_value=True;ci.inputs[2].default_value=True
    def at(nm,t):
        x=N.new('GeometryNodeInputNamedAttribute');x.data_type=t;x.inputs[0].default_value=nm;return x.outputs[0]
    mp=N.new('GeometryNodeMeshToPoints');L(i.outputs[0],mp.inputs[0]);L(mp.outputs[0],p.inputs['Points']);L(ci.outputs[0],p.inputs['Instance']);p.inputs['Pick Instance'].default_value=True;L(at('var','INT'),p.inputs['Instance Index'])
    e=N.new('FunctionNodeEulerToRotation');L(at('rot','FLOAT_VECTOR'),e.inputs[0]);L(e.outputs[0],p.inputs['Rotation']);L(at('scl','FLOAT_VECTOR'),p.inputs['Scale']);L(p.outputs[0],u.inputs[0])
    o.modifiers.new('g','NODES').node_group=g;print('scatter',n,flush=True);return o
def water_material(rings=(),calm=1.):
    """a mirror and a window by the true law: refraction 1.333, small wind, rings=[(x,y,radius,width,height)]"""
    m=Mat('water');P=m.n('NewGeometry',o='Position');X=m.n('SeparateXYZ',{0:P});Y=m.n('SeparateXYZ',{0:P},o=1)
    no=lambda sx,sy,d,r=.5:m.f('SUBTRACT',m.n('TexNoise',{'Vector':m.n('VectorMath',{0:P,1:(sx,sy,1.)},operation='MULTIPLY'),'Scale':1.,'Detail':d,'Roughness':r}),.5)
    wind=m.ramp(m.n('TexNoise',{'Vector':m.n('VectorMath',{0:P,1:(.006,.020,1.)},operation='MULTIPLY'),'Scale':1.,'Detail':3.}),.50,.66)
    far=m.ramp(Y,30.,130.);near=m.ramp(Y,9.,3.)
    h=m.f('MULTIPLY',no(1.1,2.6,2.),m.f('MULTIPLY',m.f('ADD',.0042,m.f('MULTIPLY',far,.012)),calm))
    h=m.f('ADD',h,m.f('MULTIPLY',no(5.,9.,2.),m.f('ADD',.00055,m.f('MULTIPLY',near,.0006))))
    h=m.f('ADD',h,m.f('MULTIPLY',no(2.6,6.,2.),m.f('MULTIPLY',m.f('MULTIPLY',wind,far),.032)))
    for x,y,r,w,a in rings:
        q=m.f('SQRT',m.f('ADD',m.f('POWER',m.f('ABSOLUTE',m.f('SUBTRACT',X,x)),2.),m.f('POWER',m.f('ABSOLUTE',m.f('SUBTRACT',Y,y)),2.)))
        env=m.f('MULTIPLY',m.ramp(q,r,r*.75),m.ramp(q,0.,r*.35,.35,1.));h=m.f('ADD',h,m.f('MULTIPLY',m.f('MULTIPLY',m.f('SINE',m.f('MULTIPLY',q,6.2832/w)),env),a))
    b=m.n('Bump',{'Strength':1.,'Distance':1.,'Height':h});F=m.n('Fresnel',{0:1.333,1:b})
    s=m.n('MixShader',{0:F,1:m.n('BsdfRefraction',{'Color':(1,1,1),'Roughness':0.,'IOR':1.333,'Normal':b}),2:m.n('BsdfGlossy',{'Color':(1,1,1),'Roughness':0.,'Normal':b})})
    lp=m.t.nodes.new('ShaderNodeLightPath');t=m.f('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray'])
    return m.out(m.n('MixShader',{0:t,1:s,2:m.n('BsdfTransparent',{0:(.96,.97,.97)})}))
def card(png,x,y,z,h,tint=(1,1,1),gain=1.,sat=1.,haze=0.,flip=False,dark_foot=0.,name=None,yaw=0.):
    """a cut-out photograph h metres high, its foot at (x,y,z), facing the eye; gives its own light so that it keeps the light of its photograph; the mirror shows it too"""
    im=bpy.data.images.load(os.path.abspath(CUT+png),check_existing=True);w=h*im.size[0]/im.size[1]
    m=Mat('c_'+(name or png)+str(x));uv=m.n('TexCoord',o='UV')
    if flip:uv=m.n('VectorMath',{0:m.n('VectorMath',{0:uv,1:(-1,1,1)},operation='MULTIPLY'),1:(1,0,0)},operation='ADD')
    c=m.img(CUT+png,uv);a=m.img(CUT+png,uv,o=1)
    c=m.n('HueSaturation',{'Saturation':sat,'Value':1.,'Color':c});c=m.mix(1.,c,tint,'MULTIPLY')
    if dark_foot:c=m.mix(1.,c,m.grey(m.ramp(m.n('SeparateXYZ',{0:uv},o=1),0.,dark_foot,.35,1.)),'MULTIPLY')
    c=m.mix(haze,c,setting.HAZE)
    e=m.n('Emission',{0:c,1:gain*PH})
    ma=m.out(m.n('MixShader',{0:a,1:m.n('BsdfTransparent'),2:e}))
    me=grid_mesh('card',np.array([[[-w/2,0,0],[w/2,0,0]],[[-w/2,0,h],[w/2,0,h]]],np.float32),uv=True);o=obj(me,ma);o.location=(x,y,z);o.rotation_euler=(0,0,-math.atan2(x,y)+yaw);o.visible_diffuse=False
    return o
def reeds(places,seed=4):
    """common reed in autumn: places=[(x,y,z,height)]; stems, long bent leaves, a drooping plume of many threads, all as one mesh of ribbons"""
    r=np.random.default_rng(seed);V=[];F=[];C=[]
    def ribbon(p,wd,side,col):
        n=len(p);b=len(V);s=np.asarray(side)
        for i in range(n):V.append(p[i]-s*wd[i]);V.append(p[i]+s*wd[i]);C.append(col);C.append(col)
        for i in range(n-1):F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
    straw=np.array([.50,.36,.155]);
    for x,y,z,h in places:
        lean=r.normal(size=2)*.07+np.array([.05,0]);t=np.linspace(0,1,12)[:,None];base=np.array([x,y,z])
        st=base+np.hstack([lean[0]*h*t**1.8,lean[1]*h*t**1.8,h*t]);col=straw*r.uniform(.75,1.1)*np.array([1,r.uniform(.92,1.12),r.uniform(.8,1.1)])
        for sd in((1,0,0),(0,1,0)):ribbon(st,.0030*(1-.55*t[:,0]),sd,col*.9)
        for k in range(r.integers(5,8)):
            u=r.uniform(.22,.86);p0=base+np.array([lean[0]*h*u**1.8,lean[1]*h*u**1.8,h*u]);L=r.uniform(.22,.42);an=r.choice([0,np.pi])+r.normal()*.7+.25;dr=np.array([np.cos(an),np.sin(an),0]);up=r.uniform(.5,1.1);q=np.linspace(0,1,9)[:,None]
            pt=p0+dr*L*q*(.75+.0*q)+np.array([0,0,1])*(up*L*q-(up+r.uniform(.1,1.0))*L*q**2.2*.8);side=np.cross(dr,[0,0,1])*.5+np.array([0,0,1])*.75;side/=np.linalg.norm(side)
            ribbon(pt,.0068*np.sin(np.pi*np.clip(q[:,0]*.93+.07,0,1))**.6,side,(col*r.uniform(.75,1.15) if r.random()<.75 else np.array([.26,.27,.075])))
        top=st[-1];d0=np.array([lean[0]*4+.35,r.normal()*.2,0])
        for k in range(110):
            u=r.random();L=(.05+.10*(1-abs(u-.35)))*h/1.5;s0=top+np.array([d0[0]*.16*u**1.7,d0[1]*.16*u**1.7,.21*u-.045*u*u])*h/1.5-np.array([0,0,.03]);an=r.normal()*1.0;q=np.linspace(0,1,5)[:,None];sg=r.choice([-1,1])
            dr=np.array([np.cos(an)*sg*.42+.22,np.sin(an)*.4,.62*(1-.3*u)]);pt=s0+dr*L*q+np.array([.25,0,-.75])*L*q**2.3
            ribbon(pt,.0015*(1.25-q[:,0]),(.7,0,.7),np.array([.30,.20,.135])*r.uniform(.6,1.35))
    me=raw_mesh('reeds',V,F);me.attributes.new('c','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(C,np.float32).ravel())
    m=Mat('reed');c=m.n('Attribute',attribute_name='c',o=0);z=m.n('SeparateXYZ',{0:m.n('NewGeometry',o='Position')},o=2);c=m.mix(m.ramp(z,.10,.0,0.,.6),c,(.05,.04,.02));return obj(me,m.out(m.n('MixShader',{0:.38,1:m.n('BsdfDiffuse',{0:c}),2:m.n('BsdfTranslucent',{0:c})})))
def leaf(x,y,z,s,yaw,col,seed,tilt=(0,0)):
    """a small fallen birch leaf, curled"""
    r=np.random.default_rng(seed);n,k=15,9;V=np.zeros((n,k,3),np.float32);t=np.linspace(0,1,n);wd=np.interp(t,[0,.08,.3,.55,.8,1],[0,.20,.36,.27,.10,0])*(1+.10*(np.arange(n)%2)*(t>.1))
    for j in range(k):
        q=j/(k-1)*2-1;V[:,j,0]=wd*q;V[:,j,1]=t-.03*abs(q)*(np.arange(n)%2);V[:,j,2]=.16*abs(q)**1.5*wd*2+.22*(t-.5)**2*r.uniform(.3,1.2)+.05*np.sin(3*t+q*2+seed)
    o=obj(grid_mesh('leaf',V,e=np.abs(np.linspace(-1,1,k))[None]*np.ones((n,1))));m=Mat('leaf%d'%seed);co=m.n('TexCoord',o='Object');e=m.n('Attribute',attribute_name='e',o=2)
    c=m.mix(m.ramp(m.n('TexNoise',{'Vector':co,'Scale':6.,'Detail':4.}),.52,.72),col,tuple(q*.45 for q in col));c=m.mix(m.ramp(e,.10,.0),c,(.55,.38,.13))
    o.data.materials.append(m.out(m.n('MixShader',{0:.25,1:m.n('BsdfPrincipled',{'Base Color':c,'Roughness':.5}),2:m.n('BsdfTranslucent',{0:c})})));o.location=(x,y,z);o.scale=(s,)*3;o.rotation_euler=(tilt[0],tilt[1],yaw);return o
# ------------------------------------------------------------------ this lake
def build(cfg):
    G=Ground()
    # the sky one sees, and the light it gives
    d=np.load(W+'env.npy');im=bpy.data.images.new('env',d.shape[1],d.shape[0],float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.dstack([d[::-1],np.ones(d.shape[:2],np.float32)]).ravel())
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=im;t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=1.15
    H,TOP=58,52;a=np.radians(np.linspace(-H,H,90));el=np.radians(np.linspace(-1,TOP,50));A,E=np.meshgrid(a,el);R=40000.
    m=Mat('sky');c=m.img(W+('sky_lite.png' if LITE else 'sky.png'),m.n('TexCoord',o='UV'),raw=True,ext='EXTEND');c=m.n('Gamma',{0:c,1:2.2})
    c=m.mix(1.,c,setting.SKY_TINT,'MULTIPLY')
    o=obj(grid_mesh('sky',np.stack([np.sin(A)*np.cos(E)*R,np.cos(A)*np.cos(E)*R,np.sin(E)*R],-1),uv=True),m.out(m.n('Emission',{0:c,1:1.62})));o.visible_diffuse=False;o.visible_shadow=False
    l=bpy.data.lights.new('sun','SUN');l.energy=setting.SUN;l.color=(1,.86,.68);l.angle=math.radians(.6);o=bpy.data.objects.new('sun',l);S.collection.objects.link(o);o.rotation_euler=Vector(setting.SUN_FROM).to_track_quat('Z','Y').to_euler()
    # fells
    d=np.load(cfg['land']);m=Mat('fell');c=m.n('Attribute',attribute_name='c',o=0);h=m.n('Attribute',attribute_name='haze',o=2);P=m.n('NewGeometry',o='Position')
    nz=m.n('TexNoise',{'Vector':P,'Scale':.035,'Detail':7.,'Roughness':.68});c=m.mix(1.,c,m.grey(m.f('ADD',.45,m.f('MULTIPLY',nz,1.1))),'MULTIPLY')
    bd=26.
    if cfg.get('near_fell'):      # a hillside close by: patches of stone, grass and dark heather, broken small
        no=lambda sc,k,r=.72:m.n('TexNoise',{'Vector':P,'Scale':sc,'Detail':k,'Roughness':r})
        a=no(.017,9.);q=no(.06,8.,.78);c=m.mix(m.f('MULTIPLY',m.ramp(a,.50,.60),.75),c,(.105,.115,.035));c=m.mix(m.f('MULTIPLY',m.ramp(q,.545,.60),.8),c,(.21,.20,.19));c=m.mix(m.f('MULTIPLY',m.ramp(no(.22,6.,.8),.56,.62),.75),c,(.045,.045,.022));nz=q;bd=11.
    b=m.n('Bump',{'Strength':.8,'Distance':bd,'Height':nz})
    s=m.n('MixShader',{0:h,1:m.n('BsdfDiffuse',{0:c,'Normal':b}),2:m.n('Emission',{0:setting.HAZE,1:PH*1.02})})
    k=3 if LITE else 1;obj(grid_mesh('fell',d['v'][::k,::k],c=d['c'][::k,::k],haze=d['haze'][::k,::k]),m.out(s))
    # near wood: a low bank
    import cv2
    bs=cfg.get('bank_shift',0);xs=np.linspace(-75,14,420);ys=np.linspace(58,125,240);X,Y=np.meshgrid(xs,ys);edge=65.4+1.6*np.sin(X*.21)+.9*np.sin(X*.63+1)+np.clip((X-1.0)*.95,0,99)**1.55;q=Y-edge
    from world import fbm
    Z=np.where(q>0,.35+.11*q,.5*q)+.16*fbm(240,420,18,4,31)*np.clip(q+.5,0,1);Z=np.minimum(Z,4)
    if bs:Z=Z-6*np.clip((X-6.5)/7,0,1)**1.6      # in the wide picture the point is seen whole: let it run out into the lake
    m=Mat('bank');P=m.n('NewGeometry',o='Position');z=m.n('SeparateXYZ',{0:P},o=2);n=m.n('TexNoise',{'Vector':P,'Scale':1.2,'Detail':6.,'Roughness':.7});c=m.mix(m.ramp(n,.40,.62),(.13,.13,.035),(.24,.115,.035));c=m.mix(m.ramp(m.f('ADD',z,m.f('MULTIPLY',n,.35)),.50,.36),c,(.20,.18,.155))
    obj(grid_mesh('bank',np.stack([X+bs,Y,Z],-1).astype(np.float32)),m.out(m.n('BsdfDiffuse',{0:c,'Normal':m.n('Bump',{'Distance':.5,'Height':n})})))
    for c in cfg['cards']:card(**c)
    # water, bed, stones
    v=np.array([[[-30000,-5,0],[30000,-5,0]],[[-30000,30000,0],[30000,30000,0]]],np.float32);obj(grid_mesh('water',v),water_material(cfg['rings']))
    xs=np.linspace(-13,13,900);ys=np.concatenate([np.linspace(.2,8,420),np.linspace(8.05,17.9,200)]);X,Y=np.meshgrid(xs,ys);Z=G(X,Y)-.004+.004*fbm(620,900,8,3,32)
    m=Mat('bed');P=m.n('NewGeometry',o='Position');z=m.n('SeparateXYZ',{0:P},o=2);n=m.n('TexNoise',{'Vector':P,'Scale':130.,'Detail':3.});v=m.n('TexVoronoi',{'Vector':P,'Scale':160.},o='Color');v=m.grey(m.f('MULTIPLY',m.n('SeparateColor',{0:v}),.36));c=m.mix(m.f('ADD',.25,m.f('MULTIPLY',n,.4)),(.13,.115,.095),v);c=m.mix(.72,c,(.17,.14,.11));c=m.mix(m.ramp(z,.05,.02),c,m.mix(1.,c,(.5,.5,.5),'MULTIPLY'))
    obj(grid_mesh('bed',np.stack([X,Y,Z],-1).astype(np.float32)),m.out(m.n('BsdfDiffuse',{0:bottom(m,c,z,P),'Normal':m.n('Bump',{'Distance':.004,'Height':n})})))
    scatter(cfg['pebbles'],rock_material('peb'))
    reeds(cfg['reeds'])
    slab(cfg)
def slab(cfg):
    d=np.load(cfg['slab']);h,st,pad=d['h'],float(d['st']),int(d['pad']);H,Wd=h.shape;w=(Wd-2*pad)*st;l=(H-2*pad)*st
    yy,xx=np.mgrid[0:H,0:Wd];V=np.stack([(xx-pad)*st-w/2,(yy-pad)*st-l/2,h],-1).astype(np.float32)
    m=Mat('slate');co=m.n('TexCoord',o='Object');p=m.n('Attribute',attribute_name='paint',o=2);z=m.n('SeparateXYZ',{0:co},o=2)
    N=lambda s,k,r=.6,v=co:m.n('TexNoise',{'Vector':v,'Scale':s,'Detail':k,'Roughness':r})
    c=m.mix(m.ramp(N(5.,5.),.35,.68),(.082,.104,.100),(.125,.145,.132))
    bd=N(1.,5.,.6,m.n('VectorMath',{0:co,1:(4.,38.,38.)},operation='MULTIPLY'));c=m.mix(m.f('MULTIPLY',m.ramp(bd,.50,.72),.5),c,(.165,.185,.165))
    c=m.mix(m.f('MULTIPLY',m.ramp(N(9.,6.,.7),.60,.72),.55),c,(.19,.125,.075))       # rust
    c=m.mix(1.,c,m.grey(m.f('ADD',.38,m.f('ADD',m.f('MULTIPLY',N(420.,3.,.75),.80),m.f('MULTIPLY',N(75.,5.,.75),.50)))),'MULTIPLY')
    li=m.n('TexVoronoi',{'Vector':m.n('VectorMath',{0:co,1:m.n('VectorMath',{0:m.n('TexNoise',{'Vector':co,'Scale':60.,'Detail':3.},o=1),1:(.025,.025,.025)},operation='MULTIPLY')},operation='ADD'),'Scale':13.});c=m.mix(m.f('MULTIPLY',m.f('MULTIPLY',m.ramp(li,.20,.16),m.ramp(N(4.,1.),.60,.64)),m.ramp(N(210.,3.),.35,.6)),c,(.42,.44,.36))   # lichen
    side=m.ramp(z,-.004,-.009);lam=N(1.,4.,.7,m.n('VectorMath',{0:co,1:(9.,9.,420.)},operation='MULTIPLY'));c=m.mix(side,c,m.mix(m.ramp(lam,.38,.62),(.028,.034,.034),(.125,.14,.13)))
    c=m.mix(p,c,m.mix(1.,(.80,.755,.655),m.grey(m.f('ADD',.80,m.f('MULTIPLY',N(90.,4.),.35))),'MULTIPLY'))
    b=m.n('Bump',{'Strength':1.,'Distance':1.,'Height':m.f('MULTIPLY',m.f('ADD',N(420.,4.,.75),m.f('MULTIPLY',N(90.,5.,.7),1.6)),.00042)})
    o=obj(grid_mesh('slab',V,keep=d['keep'],paint=d['paint']),m.out(m.n('BsdfPrincipled',{'Base Color':c,'Roughness':m.f('ADD',.50,m.f('MULTIPLY',p,.25)),'Specular IOR Level':.38,'Normal':b})))
    o.location=cfg['slab_at'];o.rotation_euler=Euler(cfg['slab_rot'],'XYZ');bpy.context.view_layer.update();M=o.matrix_world
    # three throwing stones on it, each another rock
    R=[dict(col=(.36,.235,.19),speck=.85,scale=1.5,speck_col=(.05,.042,.04),bump=.0016),dict(col=(.085,.105,.135),vein=1.,scale=1.,bump=.0010),dict(col=(.33,.135,.075),band=.8,scale=2.6,band_col=(.47,.29,.18),bump=.0016)]
    for k,(x,y,a,b_,c_,yaw,sd,fac) in enumerate(cfg['three']):
        q=ico(6,sd,flat=[.35,.5,.2][k],rough=[.12,.10,.13][k],facet=fac);ob=obj(q,rock_material('t%d'%k,inst=False,wetness=[.12,.35,.0][k],**R[k]));zz=np.empty(len(q.vertices)*3,np.float32);q.vertices.foreach_get('co',zz);lo=zz[2::3].min()
        ob.scale=(a,b_,c_);ob.location=M@Vector((x,y,-lo*c_-.0008));ob.rotation_euler=(Euler((cfg['slab_rot'][0]+.13,0.02,0)).to_matrix()@Euler((0,0,yaw)).to_matrix()).to_euler();ob.location.z+=.13*b_*.55
    q=ico(3,77);ob=obj(q,rock_material('fly',inst=False,wetness=0.,col=(.10,.10,.11)));f=cfg['flying'];ob.location=f;ob.scale=(.050,.045,.017);ob.rotation_euler=(.1,.25,.4)
    for x,y,s,yaw,col,sd in cfg['slab_leaves']:
        L=leaf(0,0,0,s,yaw,col,sd);L.location=M@Vector((x,y,.0035));L.rotation_euler=(cfg['slab_rot'][0]+.05,.06,yaw)
    for x,y,s,yaw,col,sd in cfg['leaves']:
        z=max(0.002,float(G0(np.array([x]),np.array([y]))[0])+.03) if G0(np.array([x]),np.array([y]))[0]>0 else .0015
        leaf(x,y,z,s,yaw,col,sd)
G0=Ground()
def camera(cfg,scale,crop):
    w,h=cfg['size'];S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=int(round(scale*100))
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(cfg.get('x',0),0,cfg['eye']);o.rotation_euler=(math.pi/2,0,cfg.get('yaw',0))
    c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=24*cfg['f'];k=h/max(w,h);c.shift_y=-(.5-cfg['horizon'])*k if h>=w else -(.5-cfg['horizon'])
    c.clip_start=.05;c.clip_end=90000;c.dof.use_dof=True;c.dof.focus_distance=cfg['focus'];c.dof.aperture_fstop=cfg['fstop']
    if crop:S.render.use_border=True;S.render.use_crop_to_border=True;x0,x1,y0,y1=crop;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
def render(cfg,scale,spp,out,crop=None):
    camera(cfg,scale,crop);C=S.cycles;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.adaptive_min_samples=min(spp,8);C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_input_passes='RGB_ALBEDO_NORMAL'
    C.max_bounces=6;C.diffuse_bounces=2;C.glossy_bounces=3;C.transmission_bounces=4;C.transparent_max_bounces=24;C.caustics_reflective=False;C.caustics_refractive=True;C.sample_clamp_indirect=3.;C.sample_clamp_direct=12.;C.device='CPU'
    S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('THREADS','4'));S.render.use_persistent_data=False;S.view_settings.view_transform='Raw'
    S.render.image_settings.file_format='HDR';S.render.filepath=os.path.abspath(out);import time;t=time.time();bpy.ops.render.render(write_still=True);print('render s',round(time.time()-t),flush=True)
if __name__=='__main__':
    n,sc,spp,out=sys.argv[1:5];cfg=setting.CFG[n];crop=[float(v) for v in sys.argv[5:9]] if len(sys.argv)>8 else None
    build(cfg);render(cfg,float(sc),int(spp),out,crop)
