"""How high the posed skin is over the DRAWN ground (a ray down onto the ground mesh at that very place, so it works on a
slope too): body, legs and feet of every friend, each with the point that is nearest to the ground.
    KIDS_AVATARS=... python3 studio/reviews/giant_cookie/floor.py 8:20 12:30      (beat:frames, no picture is drawn)"""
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
    from mathutils import Vector
    data, scene = g["data"], g["scene"]
    skin = {o.name for r in g["rigs"].values() for o in r["collection"].objects}
    memo = {}

    def under(x, y, z, dg):
        """Height of the ground mesh there (props, plants and friends are looked through)."""
        key = (round(x * 5), round(y * 5))
        if key not in memo:
            top, best = Vector((x, y, z + 1.5)), None
            for _ in range(30):
                ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, top, (0, 0, -1), distance=6)
                if not ok:
                    break
                q = ob
                while q.parent:
                    q = q.parent
                if ob.name not in skin and not q.name.startswith("prop_") and "footsh" not in ob.name and max(ob.dimensions) > 15:
                    best = (loc.z, ob.name)
                    break
                top = loc - Vector((0, 0, 0.002))
            memo[key] = best
        return memo[key]
    for k, lab in enumerate(data["label"]):
        scene.frame_set(k + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        for n, r in g["rigs"].items():
            low, pts = {}, {}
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
                    if i % 7 == 0:
                        pts.setdefault(part, []).append(z.copy())
                e.to_mesh_clear()
            for part, L in pts.items():
                part = {"Torso": "seat"}.get(part, part.replace("Left ", "L ").replace("Right ", "R "))
                for z in sorted(L, key=lambda v: v.z)[:400:4]:
                    gd = under(z.x, z.y, z.z, dg)
                    if gd and (part not in low or z.z - gd[0] < low[part][0]):
                        low[part] = (round(z.z - gd[0], 2), gd[1][:14])
            print("FLR", lab, n, low, flush=True)
