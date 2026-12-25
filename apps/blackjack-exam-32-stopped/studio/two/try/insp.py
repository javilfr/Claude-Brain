import bpy
f='/tmp/cards/one/ref/hand/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(f) as (a,b):
    n=[o for o in a.objects if 'hand' in o.lower()]; b.objects=n; print([c for c in a.collections if 'and' in c])
for o in b.objects:
    if o.type!='MESH': print(o.name,o.type); continue
    print(o.name,o.type,len(o.data.vertices),len(o.data.polygons),[ (m.type,getattr(m,'total_levels',None),getattr(m,'levels',None)) for m in o.modifiers],[round(q,3) for q in o.dimensions],[u.name for u in o.data.uv_layers],[g.name for g in o.vertex_groups],list(o.data.attributes.keys())[:9])
