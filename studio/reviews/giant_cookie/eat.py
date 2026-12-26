"""The eating pose of the seated friends: where the fist and the mouth are, how the piece must sit in the hand, and
pictures from the front, three-quarter and side.

    KIDS_AVATARS=... python3 studio/reviews/giant_cookie/eat.py out.jpg 17:9 [17:14 ...]        (beat:frames)
    SOLVE=1    turns the piece so that its long way runs from the fist to the mouth and prints the grip for propinfo
    ENGINE=toon SAMPLES=8    in the film look;  WHO=tori,somi,nubi   RES=300x340   AZ=0,40,90
Distances: fist = middle of the hand's skin, mouth = the lip line; gap = nearest skin point of the hand to the piece,
bite = nearest point of the piece to the lip line (negative numbers do not exist: 0.00 = touches or inside)."""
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
    tmp = tempfile.mkdtemp(prefix="eat_", dir=os.environ.get("TMPDIR"))
    f = os.path.join(tmp, "big.json")
    subprocess.run([sys.executable, os.path.join(HERE, "look.py"), f] + sys.argv[2:], env=dict(os.environ, BAKE_ONLY="1"), check=True)
    cmd = [settings.blender_exe(), "-b", "--python", os.path.abspath(__file__), "--", f, tmp, "--res", os.environ.get("RES", "300x340"),
           "--samples", os.environ.get("SAMPLES", "1"), "--blur", "0", "--dof", "-1"]
    if os.environ.get("ENGINE") != "toon":
        cmd += ["--grey", "workbench"]
    lock = os.environ.get("LOCK", os.path.join(os.path.dirname(W), "asset_blender.lock"))
    r = subprocess.run(["flock", lock, "nice", "-n", "19"] + cmd, capture_output=True, text=True)
    out = [q[4:] for q in r.stdout.splitlines() if q.startswith("EAT ")]
    print("\n".join(out) if out else r.stdout[-3000:] + r.stderr[-3000:])
    from PIL import Image, ImageDraw
    pics = sorted(q for q in os.listdir(tmp) if q.startswith("e_"))
    if pics:
        cols = len(os.environ.get("AZ", "0,40,90").split(","))
        ims = []
        for q in pics:
            im = Image.open(os.path.join(tmp, q)).convert("RGB")
            ImageDraw.Draw(im).text((5, 4), q[6:-4].replace("_", " "), fill=(200, 0, 0))
            ims.append(im)
        cols *= int(os.environ.get("BLOCKS", 1))
        w, h = ims[0].size
        sheet = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
        for k, im in enumerate(ims):
            sheet.paste(im, (k % cols * w, k // cols * h))
        sheet.save(sys.argv[1], quality=90)
        print(sys.argv[1], sheet.size)
    subprocess.run(["rm", "-rf", tmp])
else:
    f = os.path.join(W, "bounce", "render", "blender_render.py")
    out = sys.argv[sys.argv.index("--") + 2]
    g = {"__name__": "__main__", "__file__": f}
    src = open(f).read()
    if "--grey" in sys.argv:                       # with the grey look switched on, but nothing drawn
        head, tail = src.split("\nif GREY:\n    _grey_setup()")
        src = head + "\nif GREY:\n    _grey_setup()\n"
    else:
        src = src.split("\nif GREY:\n    _grey_setup()")[0]
    exec(compile(src, f, "exec"), g)
    import math

    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    data, scene, rigs, HELD = g["data"], g["scene"], g["rigs"], g["HELD"]
    cd = bpy.data.cameras.new("eat")
    cd.type, cd.ortho_scale, cd.clip_end = "ORTHO", float(os.environ.get("ZOOM", 4.6)), 200
    cam = bpy.data.objects.new("eat", cd)
    scene.collection.objects.link(cam)

    def verts(o, dg):
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        a = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", a)
        a = a.reshape(-1, 3)
        M = np.array(e.matrix_world)
        e.to_mesh_clear()
        return a @ M[:3, :3].T + M[:3, 3]
    shot = 0
    for i, lab in enumerate(data["label"]):
        scene.frame_set(i + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        for who in os.environ.get("WHO", "tori,somi,nubi,mellow").split(","):
            if not data["frames"][i]["actors"][who].get("vis", True) or who not in HELD:
                continue
            r = rigs[who]
            obs = {o.name.split("_", 1)[-1]: o for o in r["collection"].objects}
            body = next(o for o in r["collection"].objects if o.type == "MESH" and "body" in o.name)
            line = next(o for o in r["collection"].objects if o.type == "MESH" and "mouthline" in o.name)
            P = verts(body, dg)
            names = [v.name for v in body.vertex_groups]
            if not hasattr(body, "_x"):
                want = [k for k, v in enumerate(names) if v == "Right Arm.lo"] or [k for k, v in enumerate(names) if v == "Right Arm"]
                hand = [v.index for v in body.data.vertices if v.groups and max(v.groups, key=lambda q: q.weight).group in want]
            H = P[hand]
            root = min(HELD[who], key=lambda x: max(x[1] - i / data["fps"], i / data["fps"] - x[2]))[0][0]
            par = root.parent
            Mp = par.matrix_world
            loc = np.array([(Mp.inverted() @ Vector(p)) for p in H])
            zmin = loc[:, 2].min()
            H = H[loc[:, 2] < zmin + 0.55]
            fist = Vector(H.mean(0))
            mouth = Vector(verts(line, dg).mean(0))
            yaw = data["frames"][i]["actors"][who]["yaw"] if "yaw" in data["frames"][i]["actors"][who] else 0.0
            hb = r["joints"]["Head"].matrix_world
            front = Vector((hb @ Vector((0, 1, 0))) - (hb @ Vector((0, 0, 0))))
            front.z = 0
            front.normalize()
            if os.environ.get("SOLVE"):
                tilt = math.radians(float(os.environ.get("TILT", 38)))
                n = Vector((0, 0, math.cos(tilt))) + front * math.sin(tilt)
                a = (mouth - fist - n * float(os.environ.get("ON", 0.22)))      # it lies ON the fist (the fist is under and behind it)
                a.normalize()
                n = (n - a * n.dot(a)).normalized()
                y = n.cross(a)
                c = mouth - a * (0.66 - float(os.environ.get("IN", 0.16))) - n * float(os.environ.get("LIP", 0.12))
                M = Matrix((a, y, n)).transposed().to_4x4()
                M.translation = c
                L = Mp.inverted() @ M
                root.matrix_local = L
                root.matrix_parent_inverse = Matrix()
                e = root.matrix_basis.to_euler()
                print("EAT GRIP %s loc (%.3f, %.3f, %.3f) rot (%.1f, %.1f, %.1f)" % (who, *root.matrix_basis.translation, *(math.degrees(v) for v in e)))
                bpy.context.view_layer.update()
                dg = bpy.context.evaluated_depsgraph_get()
            Q = np.concatenate([verts(o, dg) for o in root.children_recursive if o.type == "MESH"])
            near = lambda A, B: min(np.sqrt(((B - p) ** 2).sum(1).min()) for p in A[:: max(1, len(A) // 400)])
            LN = verts(line, dg)
            # how deep the piece is inside the skin of the head (a nearest distance alone hides it: VP, 2026-12-25)
            be = body.evaluated_get(dg)
            heads = [k for k, v in enumerate(names) if v == "Head"]
            if who not in g.setdefault("_hd", {}):
                g["_hd"][who] = {v.index for v in body.data.vertices if v.groups and max(v.groups, key=lambda q: q.weight).group in heads}
            inv, deep, where = body.matrix_world.inverted(), 0.0, None
            for q in Q:
                lp = inv @ Vector(q)
                ok, co, no, fi = be.closest_point_on_mesh(lp, distance=0.8)
                if ok and (lp - co).dot(no) < 0 and all(v in g["_hd"][who] for v in be.data.polygons[fi].vertices):
                    d_ = (body.matrix_world @ co - Vector(q)).length
                    if d_ > deep:
                        deep, where = d_, tuple(round(c, 2) for c in Vector(q) - mouth)
            mo = body.data.shape_keys.key_blocks
            print("EAT %s %-6s DEPTH %.3f at mouth%s  mouth open %.2f" % (lab, who, deep, where, 1 - mo["close"].value + mo["wide"].value), flush=True)
            print("EAT %s %-6s fist-mouth %.2f  gap hand-piece %.2f  piece-lips %.2f  fist %s mouth %s front %.0f" % (
                lab, who, (mouth - fist).length, near(H, Q), near(LN, Q), tuple(round(v, 2) for v in fist), tuple(round(v, 2) for v in mouth),
                math.degrees(math.atan2(-front.x, front.y))), flush=True)
            hid = []
            for w2, r2 in rigs.items():
                if w2 != who:
                    for o in list(r2["collection"].objects) + [o for q in HELD.get(w2, []) for o in q[0]]:
                        hid.append((o, o.hide_render))
                        o.hide_render = True
            top = P[:, 2].max()
            hs = list(bpy.app.handlers.frame_change_pre)       # (the film's own handler would show them again)
            bpy.app.handlers.frame_change_pre.clear()
            for az in os.environ.get("AZ", "0,40,90").split(","):
                d = Vector((front.x, front.y, 0))
                d.rotate(Matrix.Rotation(math.radians(float(az)), 3, "Z"))
                mid = Vector((mouth.x, mouth.y, mouth.z)) - front * 0.7
                mid.z = top - 0.5 * cd.ortho_scale + 0.25
                cam.location = mid + d * 9 + Vector((0, 0, 0.9))
                cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
                scene.camera = cam
                scene.render.filepath = os.path.join(out, "e_%03d_%s_%s_%s.png" % (shot, lab.replace("/", "of"), who, az))
                scene.render.image_settings.file_format = "PNG"
                bpy.ops.render.render(write_still=True)
                shot += 1
            bpy.app.handlers.frame_change_pre.extend(hs)
            for o, h in hid:
                o.hide_render = h
