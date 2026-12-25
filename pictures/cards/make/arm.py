# The bare arm: cut out of Blender Studio's CC0 human base meshes, its sculpted detail made real, saved with a low cage.
import bpy, sys, numpy as np, os
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def take(sex):
    p=HERE+'/assets/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
    bpy.ops.wm.open_mainfile(filepath=p)
    o=bpy.data.objects[f'GEO-body_{sex}_realistic']
    sc=bpy.context.scene
    for c in list(bpy.data.collections): pass
    m=[x for x in o.modifiers if x.type=='MULTIRES'][0]
    out={}
    for lev in (1,3):
        m.levels=lev; m.render_levels=lev; m.show_viewport=True
        # evaluate
        if o.name not in bpy.context.view_layer.objects: sc.collection.objects.link(o)
        o.hide_viewport=False; o.hide_set(False)
        dg=bpy.context.evaluated_depsgraph_get(); dg.update()
        e=o.evaluated_get(dg).to_mesh()
        n=len(e.vertices); co=np.empty(n*3,'f4'); e.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        f=np.empty(len(e.loops),'i4'); e.loops.foreach_get('vertex_index',f)
        tot=np.empty(len(e.polygons),'i4'); e.polygons.foreach_get('loop_total',tot)
        print(sex,lev,n,len(tot),set(tot),co.min(0),co.max(0))
        assert (tot==4).all()
        out[lev]=(co.copy(),f.reshape(-1,4).copy())
    np.savez(HERE+f'/work/body_{sex}.npz',c1=out[1][0],f1=out[1][1],c3=out[3][0],f3=out[3][1])
take('male'); take('female')
