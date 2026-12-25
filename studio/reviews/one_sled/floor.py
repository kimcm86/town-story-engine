"""How high the posed skin is over the snow (z 0 on the flat): lowest point of body, legs and feet of every friend.
    KIDS_AVATARS=... python3 studio/reviews/one_sled/floor.py 6:20,33,60 9:40      (beat:frames, no picture is drawn)"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if "--" not in sys.argv:
    sys.path.insert(0, W)
    import settings
    tmp = tempfile.mkdtemp(prefix="floor_", dir=os.environ.get("TMPDIR"))
    f = os.path.join(tmp, "big.json")
    subprocess.run([sys.executable, os.path.join(HERE, "look.py"), f] + sys.argv[1:], env=dict(os.environ, BAKE_ONLY="1"), check=True)
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.abspath(__file__), "--", f, tmp, "--res", "90x160", "--samples", "1",
                        "--blur", "0", "--dof", "-1", "--grey", "workbench"], capture_output=True, text=True)
    out = [q[4:] for q in r.stdout.splitlines() if q.startswith("FLR ")]
    print("\n".join(out) if out else r.stdout[-2000:] + r.stderr[-2000:])
    subprocess.run(["rm", "-rf", tmp])
else:
    f = os.path.join(W, "bounce", "render", "blender_render.py")
    g = {"__name__": "__main__", "__file__": f}
    exec(compile(open(f).read().split("\nif GREY:\n    _grey_setup()")[0], f, "exec"), g)
    import bpy
    data, scene = g["data"], g["scene"]
    for k, lab in enumerate(data["label"]):
        scene.frame_set(k + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        for n, r in g["rigs"].items():
            low = {}
            for o in r["collection"].objects:
                if o.type != "MESH" or not any(m.type == "ARMATURE" for m in o.modifiers):
                    continue
                names = [q.name for q in o.vertex_groups]
                e = o.evaluated_get(dg)
                me = e.to_mesh()
                same = len(me.vertices) == len(o.data.vertices)
                for i, v in enumerate(me.vertices):
                    gr = v.groups if len(v.groups) else (o.data.vertices[i].groups if same else ())
                    part = names[max(gr, key=lambda q: q.weight).group] if len(gr) else o.name
                    if "Arm" in part or part == "Head":
                        continue
                    z = (o.matrix_world @ v.co)
                    if part not in low or z.z < low[part][0]:
                        low[part] = (round(z.z, 2), round(z.x, 1), round(z.y, 1))
                e.to_mesh_clear()
            print("FLR", lab, n, low, flush=True)
