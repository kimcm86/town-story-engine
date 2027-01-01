import bpy,sys,os,json
R=os.getcwd()
import numpy as np
out={}
for n,p in (("wobi","avatars_film6"),("moko","avatars_classic"),("lolo","avatars_classic"),("tavi","avatars_classic")):
    bpy.ops.wm.open_mainfile(filepath=f"{R}/assets/{p}/{n}/character.blend")
    print("##",n,[(o.name,o.type,len(o.data.vertices) if o.type=="MESH" else 0,[round(v,2) for v in o.location]) for o in bpy.data.objects][:40])
    b=next(o for o in bpy.data.objects if o.type=="MESH" and o.name.split(".")[0].endswith("body"))
    me=b.data; M=np.array(b.matrix_world)
    v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t)
    ca=me.color_attributes
    print([ (c.name,c.domain) for c in ca],[g.name for g in b.vertex_groups][:30], v.min(0),v.max(0),me.materials[:])
    c=np.zeros(len(ca[0].data)*4,np.float32); ca[0].data.foreach_get("color",c)
    np.savez(f"{os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('--python')+1]))}/{n}.npz",v=v,t=t.reshape(-1,3),c=c.reshape(-1,4),dom=ca[0].domain)
