"""python3 scene.py <phone|desk> <scale 0..1> <samples> [out]  -> work/<out>.exr (light, colour, normals, distance, which thing) and .png"""
import sys, os, json, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build2 import *
import cloth, art
view=sys.argv[1]; SC=float(sys.argv[2]); SPP=int(sys.argv[3]); OUT=sys.argv[4] if len(sys.argv)>4 else view
SKIP=set((os.environ.get('SKIP') or '').split(','))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
W_,H_=(390,844) if view=='phone' else (1440,900)
CAM=dict(phone=dict(f=597,h=.339,y=-.227,phi=45,x=0),desk=dict(f=1000,h=.62,y=-.62,phi=38,x=0))[view]
ph=math.radians(CAM['phi'])
def at(px,py,z=0):
    """the point of the table (or of a height z above it) that is seen at px,py of the picture, in points"""
    u=(px-W_/2)/CAM['f']; v=(H_/2-py)/CAM['f']; d=np.array([u,math.cos(ph)+v*math.sin(ph),-math.sin(ph)+v*math.cos(ph)]); t=(z-CAM['h'])/d[2]; return CAM['x']+u*t, CAM['y']+d[1]*t
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); C().objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.lens=24*CAM['f']/H_; cam.clip_start=.01
co.location=(CAM['x'],CAM['y'],CAM['h']); co.rotation_euler=(math.pi/2-ph,0,0)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'layout_{view}.py')).read())
# ---------------------------------------------------------------- light
def area(name,loc,to,size,power,col,shape='DISK',sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.shape=shape; l.size=size; l.energy=power; l.color=lin(col)[:3]; l.spread=math.radians(115 if name=='lamp' else 180)
    if sy: l.size_y=sy
    o=bpy.data.objects.new(name,l); C().objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
for a in LIGHTS: area(*a)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=lin(WORLD[0]); bg.inputs[1].default_value=WORLD[1]
# ---------------------------------------------------------------- render
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=10; cy.transmission_bounces=10; cy.transparent_max_bounces=12; cy.caustics_refractive=False; cy.caustics_reflective=False; cy.sample_clamp_indirect=4
sc.render.resolution_x=int(W_*3*SC) if view=='phone' else int(W_*2*SC); sc.render.resolution_y=int(H_*3*SC) if view=='phone' else int(H_*2*SC); sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','2'))
sc.view_settings.view_transform='Standard'
vl=sc.view_layers[0]; vl.use_pass_normal=vl.use_pass_z=vl.use_pass_object_index=vl.use_pass_diffuse_color=True
st=sc.render.image_settings
st.media_type='MULTI_LAYER_IMAGE'; st.file_format='OPEN_EXR_MULTILAYER'; st.color_depth='16'; st.use_exr_interleave=True
sc.render.filepath=HERE+f'/work/{OUT}.exr'; t=time.time(); bpy.ops.render.render(write_still=True)
json.dump({'kinds':KIND,'size':[W_,H_],'cam':CAM},open(HERE+f'/work/{OUT}.json','w')); print('rendered in',round(time.time()-t),'s')
