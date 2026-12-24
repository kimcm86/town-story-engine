"""What goes THROUGH what, measured on the real posed meshes (ears, tails, clothes, rope, sled), every beat.

    KIDS_AVATARS=... python3 studio/reviews/one_sled/pierce.py [beats, default all] [STEP=2] [MIN=0.10]

One Blender start for all beats, no picture is drawn. Every line: beat, "part of A > part of B it is inside of", how
deep at worst (studs), in which frames (1 = first frame of the beat, as look.py counts). Skin that presses a little
into skin (a hug, a hand on a grip) is normal up to about 0.25; a limb, ear, tail or rope deeper than that is a fault.
`deck` = under the top of the sled's boards. Same friend twice = the own hand in the own head.
GAP=miso:snout:pipo:backpack adds the free distance between two parts, frame by frame (0 = they touch)."""
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def outer():
    sys.path.insert(0, W)
    import settings
    beats = [a for a in sys.argv[1:] if a.isdigit()] or [str(k) for k in range(20)]
    opt = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    tmp = tempfile.mkdtemp(prefix="pierce_", dir=os.environ.get("TMPDIR"))
    f = os.path.join(tmp, "big.json")
    subprocess.run([sys.executable, os.path.join(HERE, "look.py"), f] + ["%s:1-999" % b for b in beats],
                   env=dict(os.environ, BAKE_ONLY="1"), check=True)
    r = subprocess.run(["nice", "-n", "15", settings.blender_exe(), "-b", "--python", os.path.abspath(__file__), "--", f, tmp, "--res",
                        "90x160", "--samples", "1", "--blur", "0", "--dof", "-1", "--grey", "workbench"],
                       capture_output=True, text=True, env=dict(os.environ, PIERCE_STEP=opt.get("STEP", "2"), PIERCE_MIN=opt.get("MIN", "0.10"), PIERCE_GAP=opt.get("GAP", "")))
    out = [q[4:] for q in r.stdout.splitlines() if q.startswith("PRC ")]
    print("\n".join(out) if out else r.stdout[-2500:] + r.stderr[-2500:])
    subprocess.run(["rm", "-rf", tmp])


def spans(fr, step):
    out = []
    for f in fr:
        if out and f - out[-1][1] <= step:
            out[-1][1] = f
        else:
            out.append([f, f])
    return ",".join("%d-%d" % (a, b) if b > a else "%d" % a for a, b in out)


def inner():
    f = os.path.join(W, "bounce", "render", "blender_render.py")
    g = {"__name__": "__main__", "__file__": f}
    exec(compile(open(f).read().split("\nif GREY:\n    _grey_setup()")[0], f, "exec"), g)
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    data, scene, rigs = g["data"], g["scene"], g["rigs"]
    step, low = int(os.environ["PIERCE_STEP"]), float(os.environ["PIERCE_MIN"])
    solid = {}                                      # friend -> [(object, kind)]
    for n, r in rigs.items():
        for o in r["collection"].objects:
            if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
                arm = [m for m in o.modifiers if m.type == "ARMATURE"]
                for m in arm:
                    m.show_viewport = False
                m_ = o.modifiers.new("dec", "DECIMATE")
                m_.ratio = min(1.0, 7000.0 / max(1, len(o.data.polygons)))
                dg = bpy.context.evaluated_depsgraph_get()
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
                o.modifiers.remove(m_)
                o.data = me
                for m in arm:
                    m.show_viewport = True
                kind = o.name.split("_", 1)[1]
                names = [q.name for q in o.vertex_groups]
                P = np.array([v.co[:] for v in me.vertices])
                lab = [names[max(v.groups, key=lambda q: q.weight).group] if v.groups else "Torso" for v in me.vertices]
                if kind == "body":
                    hd = np.array([q == "Head" for q in lab])
                    mid = hd & (np.abs(P[:, 0]) < 0.12)
                    top = P[mid, 2].max()
                    fr = P[hd, 1].max()
                    back = P[[q == "Torso" for q in lab], 1]
                    for i, q in enumerate(lab):
                        if q == "Head" and P[i, 2] > top - 0.10 and abs(P[i, 0]) > 0.3:
                            lab[i] = "ear"
                        elif q == "Head" and P[i, 1] > fr - 0.45:
                            lab[i] = "snout"
                        elif q == "Torso" and P[i, 1] < -0.85:
                            lab[i] = "tail"
                    print("SIZE", n, "crown", round(float(top), 2), "front", round(float(fr), 2), "back", round(float(back.min()), 2), flush=True)
                elif kind == "backpack":
                    lab = ["backpack"] * len(lab)
                short = {"Left Arm": "arm L", "Right Arm": "arm R", "Left Arm.lo": "hand L", "Right Arm.lo": "hand R", "Left Leg": "leg L", "Right Leg": "leg R",
                         "Left Leg.lo": "leg L", "Right Leg.lo": "leg R", "Left Foot": "foot L", "Right Foot": "foot R", "Head": "head", "Torso": "body"}
                solid.setdefault(n, []).append((o, kind, [short.get(q, q) for q in lab], [tuple(p.vertices) for p in me.polygons]))
    props = {}
    for o in bpy.data.objects:
        q = o
        while q.parent:
            q = q.parent
        if o.type == "MESH" and q.name.startswith("prop_") and any(k in q.name for k in ("sled", "snowman")):
            props.setdefault(q.name.split("prop_")[1], []).append((o, [tuple(p.vertices) for p in o.data.polygons]))
    for r in props:
        print("PROP", r, len(props[r]), flush=True)
    worst = {}

    def note(b, key, f, d):
        if d > low:
            worst.setdefault((b, key), []).append((f, d))

    DIRS = {None: [(0.31, 0.2, 0.93), (-0.83, 0.3, 0.47), (0.21, -0.9, 0.38), (0.75, 0.55, -0.36), (-0.35, -0.5, -0.79)],
            "head": [(0.31, 0.2, 0.93), (-0.35, 0.3, 0.88), (0.1, -0.5, 0.86)]}       # a head alone is open at the neck

    def inside(tree, p, own):
        """Rays that cross the skin an odd number of times start inside it: the majority of the rays decides."""
        ds = DIRS[own]
        odd = 0
        for d in ds:
            d, q, k = Vector(d).normalized(), p.copy(), 0
            while k < 40:
                h = tree.ray_cast(q, d)
                if h[0] is None:
                    break
                k += 1
                q = h[0] + d * 1e-4
            odd += k % 2
        return odd * 2 > len(ds)

    def deep(V, idx, tree, flab, own=None):
        """{(label of the vertex, label of the skin it is under): depth}"""
        out = {}
        for i in idx:
            hit = tree.find_nearest(Vector(V[i]), 1.6)
            if hit[0] is None:
                continue
            if hit[3] > low and (own is None or (Vector(V[i]) - hit[0]).dot(hit[1]) < 0) and inside(tree, Vector(V[i]), own):
                k = (int(i), flab[hit[2]])
                out[k] = hit[3]
        return out
    n_fr = len(data["frames"])
    for fr in range(1, n_fr + 1):
        b, loc = data["label"][fr - 1].split(" ")
        b, loc = int(b[1:]), int(loc[1:].split("/")[0])
        if (loc - 1) % step:
            continue
        scene.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        G = {}
        for n, obs in solid.items():
            parts = []
            for o, kind, lab, faces in obs:
                e = o.evaluated_get(dg)
                m = e.to_mesh()
                V = np.empty(len(m.vertices) * 3)
                m.vertices.foreach_get("co", V)
                M = np.array(e.matrix_world)
                V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
                e.to_mesh_clear()
                parts.append((kind, V, lab, faces))
            G[n] = parts
        R = {}
        for r, obs in props.items():
            Vs, Fs, k = [], [], 0
            for o, faces in obs:
                M = np.array(o.matrix_world)
                V = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]
                Vs.append(V)
                Fs += [tuple(i + k for i in q) for q in faces]
                k += len(V)
            V = np.concatenate(Vs)
            if V[:, 2].max() > -20:
                R[r] = (V, Fs)
        trees = {}
        for n, parts in G.items():
            for kind, V, lab, faces in parts:
                if kind in ("body", "backpack"):
                    trees[n, kind] = (BVHTree.FromPolygons(V.tolist(), faces), [lab[q[0]] for q in faces], V.min(0), V.max(0))
            kind, V, lab, faces = next(q for q in parts if q[0] == "body")
            for part, want in (("head", ("head", "ear", "snout")),):
                fs = [q for q in faces if lab[q[0]] in want]
                trees[n, "own " + part] = (BVHTree.FromPolygons(V.tolist(), fs), [part] * len(fs), V.min(0), V.max(0))
        if os.environ.get("PIERCE_GAP"):
            a, pa, c, pc = os.environ["PIERCE_GAP"].split(":")
            A = np.concatenate([V[[q == pa for q in lab]] for _, V, lab, _ in G[a] if pa in lab])
            fs = [(V, [q for q in faces if lab[q[0]] == pc]) for _, V, lab, faces in G[c] if pc in lab]
            d = min(BVHTree.FromPolygons(V.tolist(), q).find_nearest(Vector(p))[3] for V, q in fs for p in A)
            print("PRC gap beat %d f%d %.2f" % (b, loc, d), flush=True)
        for n, parts in G.items():
            for kind, V, lab, faces in parts:
                for (m, k2), (tree, flab, lo, hi) in trees.items():
                    if m == n and not (k2.startswith("own") and kind == "body"):
                        continue
                    if m != n and k2.startswith("own"):
                        continue
                    ok = np.all((V > lo) & (V < hi), axis=1)
                    if m == n:
                        ok &= np.array([q.startswith("hand") for q in lab])
                    best = {}
                    for (i, fl), d in deep(V, np.nonzero(ok)[0], tree, flab, "head" if m == n else None).items():
                        la = lab[i] if kind in ("body", "backpack") else lab[i] + "*"
                        key = "%s %s > %s %s" % (n, la, m, fl)
                        best[key] = max(best.get(key, 0), d)
                    for key, d in best.items():
                        note(b, key, loc, d)
        for r, (V, Fs) in R.items():
            for (n, kind), (tree, flab, lo, hi) in trees.items():
                if kind.startswith("own"):
                    continue
                best = {}
                for (i, fl), d in deep(V, np.nonzero(np.all((V > lo) & (V < hi), axis=1))[0], tree, flab).items():
                    best[fl] = max(best.get(fl, 0), d)
                for fl, d in best.items():
                    note(b, "%s > %s %s" % (r, n, fl), loc, d)
            if r in ("sled", "sled_yoke", "sled_pull"):              # under the boards
                root = props[r][0][0]
                while root.parent:
                    root = root.parent
                Mi = np.array(root.matrix_world.inverted())
                for n, parts in G.items():
                    for kind, V, lab, faces in parts:
                        q = V @ Mi[:3, :3].T + Mi[:3, 3]
                        ok = np.nonzero((np.abs(q[:, 0]) < 1.4) & (q[:, 1] > -4.9) & (q[:, 1] < 4.4) & (q[:, 2] < 0.40) & (q[:, 2] > -1.0))[0]
                        best = {}
                        for i in ok:
                            best[lab[i]] = max(best.get(lab[i], 0), 0.40 - q[i, 2])
                        for la, d in best.items():
                            note(b, "%s %s > deck" % (n, la), loc, d)
    for (b, key), v in sorted(worst.items(), key=lambda q: (q[0][0], -max(d for _, d in q[1]))):
        f_, d_ = max(v, key=lambda q: q[1])
        print("PRC beat %2d  %-34s %.2f at f%-3d in %s" % (b, key, d_, f_, spans([q[0] for q in v], step)), flush=True)
    print("PRC frames looked at: %d" % sum(1 for q in data["label"] if (int(q.split(" f")[1].split("/")[0]) - 1) % step == 0))


if "--" in sys.argv:
    inner()
else:
    outer()
