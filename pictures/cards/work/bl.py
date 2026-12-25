import bpy
p='assets/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
bpy.ops.wm.open_mainfile(filepath=p)
for o in bpy.data.objects:
    if o.type=='MESH' and ('hand' in o.name.lower() or 'body' in o.name.lower()): print(o.name,len(o.data.vertices),[(m.type,getattr(m,'total_levels','')) for m in o.modifiers],tuple(round(x,3) for x in o.dimensions),[g.name for g in o.vertex_groups][:5], o.asset_data and o.asset_data.license)
