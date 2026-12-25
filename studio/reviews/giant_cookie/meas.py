"""What the camera really sees, measured on the posed meshes (no picture is drawn).

    python3 studio/reviews/giant_cookie/meas.py 14:2,18,60 17:5 ...     beat:frames (1 = first frame of the beat)

Per frame: every friend and the cookie: left / right / top / bottom edge in % of the picture (negative or over 100 = cut),
the height in %, width / height; for a friend the lowest point of hips and feet over the ground (0 = touches), and with
HAND=1 the distance from the held cookie piece / right hand to the mouth."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def outer():
    sys.path.insert(0, W)
    import settings
    tmp = tempfile.mkdtemp(prefix="meas_", dir=os.environ.get("TMPDIR"))
    f = os.path.join(tmp, "big.json")
    subprocess.run([sys.executable, os.path.join(HERE, "look.py"), f] + sys.argv[1:], env=dict(os.environ, BAKE_ONLY="1"), check=True)
    lock = os.environ.get("LOCK", os.path.join(os.path.dirname(W), "asset_blender.lock"))
    r = subprocess.run(["flock", lock, "nice", "-n", "19", settings.blender_exe(), "-b", "--python", os.path.abspath(__file__), "--", f, tmp,
                        "--res", "90x160", "--samples", "1", "--blur", "0", "--dof", "-1", "--grey", "workbench"], capture_output=True, text=True)
    out = [q[4:] for q in r.stdout.splitlines() if q.startswith("MES ")]
    print("\n".join(out) if out else r.stdout[-2500:] + r.stderr[-2500:])
    subprocess.run(["rm", "-rf", tmp])


def inner():
    f = os.path.join(W, "bounce", "render", "blender_render.py")
    g = {"__name__": "__main__", "__file__": f}
    exec(compile(open(f).read().split("\nif GREY:\n    _grey_setup()")[0], f, "exec"), g)
    import bpy
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    sys.path.insert(0, os.path.join(W, "bounce", "core"))
    import hillmap as H
    data, scene, rigs = g["data"], g["scene"], g["rigs"]
    label = data["label"]
    scene.render.resolution_x, scene.render.resolution_y = 90, 160
    cook = []
    for o in bpy.data.objects:
        q = o
        while q.parent:
            q = q.parent
        if o.type == "MESH" and "cookie" in q.name and "crumb" not in q.name and "piece" not in o.name + q.name and q.name.startswith("prop_"):
            cook.append((q.name, o))
    for i, fr in enumerate(data["frames"]):
        scene.frame_set(i + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        cam = scene.camera
        print("MES", label[i], flush=True)

        def box(P):
            V = [world_to_camera_view(scene, cam, Vector(p)) for p in P[:: max(1, len(P) // 2500)]]
            V = [v for v in V if v.z > 0.1]
            if not V:
                return None
            x, y = [v.x * 100 for v in V], [100 - v.y * 100 for v in V]
            return min(x), max(x), min(y), max(y)

        def mesh(o):
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            a = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get("co", a)
            a = a.reshape(-1, 3)
            M = np.array(e.matrix_world)
            a = a @ M[:3, :3].T + M[:3, 3]
            e.to_mesh_clear()
            return a
        for n, r in rigs.items():
            if not fr["actors"][n].get("vis", True):
                continue
            P, low = [], {}
            for o in r["collection"].objects:
                if o.type != "MESH" or not any(m.type == "ARMATURE" for m in o.modifiers):
                    continue
                a = mesh(o)
                P.append(a)
                names = [v.name for v in o.vertex_groups]
                if len(o.data.vertices) != len(a):
                    continue
                for v, p in zip(o.data.vertices, a):
                    if v.groups:
                        lab = names[max(v.groups, key=lambda q: q.weight).group]
                        lab = "foot" if "Foot" in lab or "Leg.lo" in lab else "hip" if lab == "Torso" else None
                        if lab:
                            z = p[2] - H.ground_z(p[0], p[1])
                            low[lab] = min(low.get(lab, 9), z)
            if not P:
                continue
            b = box(np.concatenate(P))
            if b:
                print("MES    %-7s x %4.0f..%4.0f  y %4.0f..%4.0f  high %3.0f%% (1/%.1f)  %s" % (
                    n, *b, b[3] - b[2], 100 / max(1, b[3] - b[2]), " ".join("%s %+.2f" % q for q in sorted(low.items()))), flush=True)
        by = {}
        for n, o in cook:
            if not o.hide_render:
                a = mesh(o)
                if a[:, 2].max() > -20:
                    by.setdefault(n, []).append(a)
        for n, a in by.items():
            b = box(np.concatenate(a))
            if b:
                print("MES    %-7s x %4.0f..%4.0f  y %4.0f..%4.0f  width/height %.2f" % ("COOKIE", *b, (b[1] - b[0]) * 0.5625 / max(1, b[3] - b[2])), flush=True)


if "--" in sys.argv:
    inner()
else:
    outer()
