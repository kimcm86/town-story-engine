"""Blender, once: every friend of assets/avatars_newyear as a cloud of points (for sketch.py: pictures and checks without Blender).
    blender -b --python studio/reviews/new_year/cloud.py -- <out.npz>
Per friend: P (points, rest pose, feet at 0, looks along +y), N, C (colour 0..255), J (0 torso, 1 head, 2 left arm, 3 right arm, 4 left leg, 5 right leg), T (0 body, 1 eye, 2 mouth, 3 brow, 4 pupil)"""
import os
import sys

import bpy
import numpy as np

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
AV = os.path.join(W, "assets", "avatars_newyear")
out, log = {}, []
JO = ("Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg")
for n in sorted(os.listdir(AV)):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(AV, n, "character.blend"))
    dg = bpy.context.evaluated_depsgraph_get()
    rng, got = np.random.default_rng(3), []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not len(ob.data.polygons):
            continue
        low = ob.name.lower()
        log.append((n, ob.name, len(ob.data.vertices), [m.name for m in ob.data.materials if m][:3], sorted(ob.vertex_groups.keys())[:12], ob.parent.name if ob.parent else None, [k.name for k in ob.data.shape_keys.key_blocks][:20] if ob.data.shape_keys else None, ob.hide_render))
        if any(w in low for w in ("lidframe", "capline", "cap_", "mouthcap", "tongue", "rim_")):
            continue
        e = ob.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        nv = len(me.vertices)
        V, VN = np.zeros(nv * 3), np.zeros(nv * 3)
        me.vertices.foreach_get("co", V), me.vertices.foreach_get("normal", VN)
        M = np.array(ob.matrix_world)
        V, VN = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], VN.reshape(-1, 3) @ M[:3, :3].T
        VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-9
        T = np.zeros(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get("vertices", T)
        T = T.reshape(-1, 3)
        mi = np.zeros(len(T), int)
        me.loop_triangles.foreach_get("material_index", mi)
        cols = np.array([list(m.diffuse_color)[:3] if m else (0.7,) * 3 for m in me.materials] or [(0.7,) * 3])
        for k, m in enumerate(me.materials):
            if m and m.use_nodes:
                b = next((q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None)
                if b and not b.inputs["Base Color"].is_linked:
                    cols[k] = list(b.inputs["Base Color"].default_value)[:3]
        ca = me.color_attributes.get("Col")
        C = None
        if ca is not None and ca.domain == "POINT" and len(ca.data) == nv:
            C = np.zeros(nv * 4)
            ca.data.foreach_get("color", C)
            C = C.reshape(-1, 4)[:, :3]
        gn, J = [g.name for g in ob.vertex_groups], np.full(nv, 1)
        if any(g in JO for g in gn):
            ids = [JO.index(g) if g in JO else -1 for g in gn]
            for i, v in enumerate(ob.data.vertices):
                w = [(g.weight, ids[g.group]) for g in v.groups if ids[g.group] >= 0]
                J[i] = max(w)[1] if w else 0
        A = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2
        big = A.sum()
        k = int(min(24000, max(300, big * 420)))
        t = rng.choice(len(T), k, p=A / big)
        u = rng.random((k, 2))
        fl = u.sum(1) > 1
        u[fl] = 1 - u[fl]
        u = np.c_[1 - u.sum(1), u]
        f = lambda Q: (Q[T[t]] * u[:, :, None]).sum(1)      # noqa: E731
        c = f(C) if C is not None else cols[np.clip(mi[t], 0, len(cols) - 1)]
        c = np.where(c <= 0.0031, 12.92 * c, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
        tag = 1 if low.startswith("eye_") else 3 if low.startswith("brow") else 2 if "mouth" in low else 5 if low.startswith("lid") else 0
        got.append((f(V), f(VN), c * 255, J[T[t][:, 0]], np.full(k, tag)))
        e.to_mesh_clear()
    for nm, q in zip("PNCJT", zip(*got)):
        q = np.concatenate(q)
        out[n + "_" + nm] = q.astype(np.float32 if nm in "PN" else np.uint8) if nm != "C" else np.clip(q, 0, 255).astype(np.uint8)
o = sys.argv[sys.argv.index("--") + 1]
np.savez_compressed(o, **out)
open(o + ".log", "w").write("\n".join(map(str, log)))
print("CLOUD DONE", len(out) // 5)
