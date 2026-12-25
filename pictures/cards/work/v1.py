import bpy, numpy as np, sys
from mathutils import Vector
def mesh(name,co,f):
    me=bpy.data.meshes.new(name); me.from_pydata(co.tolist(),[],f.tolist()); 
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def cut(d,lev):
    c=d[f'c{lev}'];f=d[f'f{lev}']
    k=(c[:,0]>0.25)&(c[:,2]>0.55)
    # arm region: beyond a slanted line from shoulder
    fk=k[f].all(1); f=f[fk]; u,inv=np.unique(f,return_inverse=True)
    return c[u],inv.reshape(-1,4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
for i,s in enumerate(('male','female')):
    d=np.load(f'work/body_{s}.npz'); c,f=cut(d,3); print(s,c.min(0),c.max(0),len(c)); 
    for j,(vx) in enumerate((0,1)):
        c2=c-np.array([.38,0,.85]); 
        if j: c2=c2*[1,-1,1]; f2=f[:,::-1]
        else: f2=f
        # j=0 front? view from +x (outer) 
        o=mesh(s+str(j),c2,f2); o.rotation_euler=(0,0,(1.2,-1.6)[j]); o.location=(i*.5+j*.24,0,0)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=1.0; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(.36,-3,0); co.rotation_euler=(1.5708,0,0); sc.camera=co
l=bpy.data.lights.new('l','SUN'); l.energy=4; l.angle=.1; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo); lo.rotation_euler=(1.0,0.6,0.2)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.35,.5,1)
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=1400; sc.render.resolution_y=900; sc.render.filepath='work/v1.png'; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=2
bpy.ops.render.render(write_still=True)
