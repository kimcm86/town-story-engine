"""How near do two faces come in the picture, and does a puff cross a face? Loads the real models, draws nothing (about 20 s in the lock).
  flock <lock> blender -b --python studio/reviews/little_cloud/gap.py -- <bake.json> <out folder> --res 720x1280 --blur 0 --dof 0 --faces miso,tali
  ... --faces pipo        puffs of the shot against this face
Distances in per cent of the picture's width; heads only (with ears; whiskers apart when they are parts of their own)."""
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
src = os.path.join(W, "bounce", "render", "blender_render.py")
WHO = sys.argv[sys.argv.index("--faces") + 1].split(",")
code = open(src, encoding="utf8").read()
head = code[:code.index('PICK = opt("--pick"')]
g = {"__name__": "gap", "__file__": src}
exec(compile(head, src, "exec"), g)                                        # the scene, exactly as it is drawn

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

sc, rigs, data = g["scene"], g["rigs"], g["data"]
asp = sc.render.resolution_y / sc.render.resolution_x


def flat(P):
    cam = sc.camera
    a = np.array([world_to_camera_view(sc, cam, Vector(p)) for p in P])
    return np.stack([a[:, 0], a[:, 1] * asp, 0 * a[:, 0]], 1) * 100


def face(who):
    dg, out = bpy.context.evaluated_depsgraph_get(), []
    for ob in rigs[who]["collection"].objects:
        if ob.type != "MESH" or not ob.name.split(".")[0].endswith("_body"):
            continue
        e = ob.evaluated_get(dg)
        me = e.to_mesh()
        v = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        gi = ob.vertex_groups.get("Head")
        if gi is not None and len(ob.data.vertices) == len(v):
            v = v[[any(q.group == gi.index and q.weight > 0.6 for q in p.groups) for p in ob.data.vertices]]
        M = np.array(e.matrix_world)
        out.append((v @ M[:3, :3].T + M[:3, 3])[::5])
        e.to_mesh_clear()
    return flat(np.vstack(out))


def tree(P):
    k = KDTree(len(P))
    for i, p in enumerate(P):
        k.insert(p, i)
    k.balance()
    return k


print("PARTS", {w: sorted(o.name for o in rigs[w]["collection"].objects if o.type == "MESH") for w in WHO})
for f in range(1, len(data["frames"]) + 1):
    sc.frame_set(f)
    A = face(WHO[0])
    k = tree(A)
    if len(WHO) > 1:
        B = face(WHO[1])
        d, p = min((k.find(b)[2], tuple(b[:2])) for b in B)
        print("GAP %3d  %.1f %%  at x %.0f, %.0f from below | %s x %.1f-%.1f  %s x %.1f-%.1f" % (f, d, *p, WHO[0], A[:, 0].min(), A[:, 0].max(), WHO[1], B[:, 0].min(), B[:, 0].max()))
    else:
        row = []
        for q in data["cloud5"]["frames"][f - 1].get("puffs", []):
            at = Vector(q[1:4]) + bpy.data.objects["lc5_top"].location
            c = flat([at])[0]
            r = q[4] / (sc.camera.matrix_world.inverted() @ at).length * (sc.render.resolution_y / sc.render.resolution_x) * 100 / (2 * np.tan(sc.camera.data.angle_y / 2))
            row.append("%s at %.0f,%.0f r %.1f edge to face %.1f" % (q[0], c[0], c[1], r, k.find(c)[2] - r))
        if row:
            print("PUFF %3d  %s | face x %.1f-%.1f" % (f, "; ".join(row), A[:, 0].min(), A[:, 0].max()))
