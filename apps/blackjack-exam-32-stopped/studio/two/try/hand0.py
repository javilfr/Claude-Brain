import sys; sys.path.insert(0,'/tmp/cards/two/make')
from things import *
import things as t
f='/tmp/cards/one/ref/hand/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
t.reset(); sc=t.sc
with bpy.data.libraries.load(f) as (a,b): b.objects=['Hand  - Realistic']
o=b.objects[0]; sc.collection.objects.link(o); o.scale=(100,)*3; o.location=(0,0,0); 
bpy.context.view_layer.update()
bb=[o.matrix_world@Vector(c) for c in o.bound_box]; print([tuple(round(q,1) for q in v) for v in bb])
for m in o.modifiers: m.render_levels=1; m.levels=1
o.modifiers.new('s','SUBSURF').render_levels=2
m=mat('skin','#c98f6e',rough=.45,sss=.3); o.data.materials.clear(); o.data.materials.append(m)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=32
mid=sum(bb,Vector())/8
lamp(-300,300,300,200,200,9000,aim=(0,0)); air('#8d7a6c',.6)
sc.render.resolution_x=700; sc.render.resolution_y=1000
for i,d in enumerate(((0,-1,0),(0,1,0))):
    co.location=mid+Vector(d)*60; co.rotation_euler=(mid-co.location).to_track_quat('-Z','Y').to_euler(); shoot(f'/tmp/cards/two/try/hand0_{i}.png',24)
