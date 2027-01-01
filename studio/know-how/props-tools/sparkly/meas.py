# the renderer, then: every friend's lowest sole point, and how deep the bag is inside Wobi (wing, body, feet)
import sys,os,json
import __main__
__main__.__file__="bounce/render/blender_render.py"
exec(compile(open(__main__.__file__).read(),__main__.__file__,"exec"),__main__.__dict__)
import numpy as np
from mathutils.bvhtree import BVHTree
out={}
for f in [int(v) for v in PICK.split(",")]:
    scene.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); r={}
    def pts(o):
        e=o.evaluated_get(dg); me=e.to_mesh(); v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); M=np.array(e.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        me.calc_loop_triangles(); t=[tuple(q.vertices) for q in me.loop_triangles] if o.name.startswith("wobi") else None; e.to_mesh_clear(); return v,t
    for n,rig in rigs.items():
        b=next(o for o in rig["collection"].objects if o.type=="MESH" and o.name.split(".")[0].endswith("_body"))
        if b.hide_render: continue
        v,t=pts(b); r[n]=round(float(v[:,2].min()),3)
        bags=[o for o in bpy.data.objects if o.name.startswith("sp_bag") and o.type=="MESH" and not o.hide_render]
        if n=="wobi" and bags:
            T=BVHTree.FromPolygons(v.tolist(),t); deep=0.; cnt=0; tot=0
            bag=[o for o in bags if o.material_slots[0].material.name.startswith("sp_bag")]
            for o in bag:
                w,_=pts(o)
                for p in w[::3]:
                    co,nr,_,d=T.find_nearest(p.tolist()); tot+=1
                    if co is not None and (np.array(p)-np.array(co))@np.array(nr)<0: cnt+=1; deep=max(deep,d)
            r["bag_in"]=[round(deep,3),round(cnt/tot,3)]
    out[f]=r
json.dump(out,open(os.path.join(os.path.dirname(outdir),"meas.json"),"w"))
