"""Film 5, inside Blender, nothing is drawn: the real gap between each friend's skin and the drawn grass (studs).
  blender -b --python studio/reviews/little_cloud/meshfeet.py -- <bake.json> <out folder> --pick 5,20     (pictures count from 1)
For each foot: how high the middle of its sole (0.5 stud long) is over the grass right under it. Over 0.05 shows in the picture on the hill's edge."""
import os
import sys

import bpy
import numpy as np

R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "bounce", "render")
sys.path[:0] = [R, os.path.join(R, "..", "core")]
import hillmap as H  # noqa: E402


def measure(**_k):
    G = globals()
    dg = bpy.context.evaluated_depsgraph_get()
    f = bpy.context.scene.frame_current
    for who, rig in G["rigs"].items():
        st = G["frames"][f - 1]["actors"].get(who)
        if not st or not st["vis"]:
            continue
        V = []
        for ob in rig["collection"].objects:
            if ob.type == "MESH" and not ob.hide_render and not ob.name.endswith("_shadow"):
                e = ob.evaluated_get(dg)
                me = e.to_mesh()
                v = np.empty(len(me.vertices) * 3)
                me.vertices.foreach_get("co", v)
                M = np.array(e.matrix_world)
                V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
                e.to_mesh_clear()
        V = np.concatenate(V)
        x, y, z = st["loc"]
        V = V[(V[:, 2] < z + 0.9) & (np.hypot(V[:, 0] - x, V[:, 1] - y) < 2)]
        gap = V[:, 2] - np.array([H.ground_z(*p) for p in V[:, :2]])
        rt = (V[:, 0] - x) * np.cos(st["yaw"]) + (V[:, 1] - y) * np.sin(st["yaw"])
        fw = -(V[:, 0] - x) * np.sin(st["yaw"]) + (V[:, 1] - y) * np.cos(st["yaw"])
        ok = fw > -0.45                                                       # (his tail hangs behind him)
        V, gap, rt, fw = V[ok], gap[ok], rt[ok], fw[ok]
        if os.environ.get("FEET_ROWS"):
            for px, py in ((x, y), (x + 1, y + 1), (x - 1, y + 1)):
                o, seen = (px, py, z + 1.5), []
                for _ in range(12):
                    hit = bpy.context.scene.ray_cast(dg, o, (0, 0, -1))
                    if not hit[0] or hit[4].name.startswith("kids_meadow"):
                        break
                    o = (px, py, hit[1][2] - 0.001)
                print("   drawn", hit[4] and hit[4].name, round(hit[1][2], 3), "map", round(H.ground_z(px, py), 3))
            for sd, side in zip("LR", (rt < 0, rt >= 0)):
                print("   ", sd, " ".join("%.1f:%.2f" % (q, gap[side & (fw >= q) & (fw < q + 0.1)].min()) for q in np.arange(-0.4, 1.0, 0.1) if (side & (fw >= q) & (fw < q + 0.1)).any()))
        out = []
        for side in (rt < 0, rt >= 0):
            P, g = V[side], gap[side]
            if not len(g):
                continue
            rows = [g[(F >= q) & (F < q + 0.1)].min() for F in (fw[side],) for q in (-0.1, 0.0, 0.1, 0.2, 0.3) if ((F >= q) & (F < q + 0.1)).any()]
            out.append("%5.2f" % np.median(rows))                             # (the middle one: a stray corner of a leg does not count)
        print("FEET %d %s  L %s" % (f, who, "  R ".join(out)), flush=True)


src = open(os.path.join(R, "blender_render.py")).read().replace("bpy.ops.render.render(", "measure(")
__file__ = os.path.join(R, "blender_render.py")
exec(compile(src, __file__, "exec"), globals())
