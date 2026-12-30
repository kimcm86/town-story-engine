"""The lower edge of the wide-open eye was ragged on Pipo and Miso (raised brows, film 5, 2026-12-30).

Cause: the face patch round the open eye ("cap_skin_*", tools/soft_lower_lid.py) ends inside the eye ring. With the eye wide open the lower
lid goes down past the patch's coarse inner edge, and the teeth of that edge stood out over the white of the eye.
Here the patch ends on the ring's own line on the face: its points inside the line are drawn out to it, faces wholly inside are taken away.
The line comes from the film's own ring code at the widest lid angle (studio/reviews/bomi_trunk/film5b/lid_line.py, run outside Blender).
Run it LAST (after tools/fine_face_patch.py).
    blender -b --python tools/clear_lid_line.py -- <in.blend> <out.blend> <line.pkl>"""
import pickle
import sys

import bmesh
import bpy
import numpy as np


def get(d, k, m, t=float):
    q = np.empty(len(d) * m, dtype=t)
    d.foreach_get(k, q)
    return q.reshape(-1, m) if m > 1 else q


def snap(V, n, L, cen):
    """V, n: patch points and normals; L: the line; cen: middle of the eye's opening -> new points, which of them moved"""
    ax = n.mean(0) / np.linalg.norm(n.mean(0))
    u = np.cross([0, 0, 1], ax)
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)

    def pol(X):
        x, y = (X - cen) @ u, (X - cen) @ v
        return np.arctan2(y, x), np.hypot(x, y), (X - cen) @ ax
    a, r, h = pol(L)
    o = np.argsort(a)
    a, r, h = np.r_[a[o] - 2 * np.pi, a[o], a[o] + 2 * np.pi], np.tile(r[o], 3), np.tile(h[o], 3)
    av, rv, _ = pol(V)
    R, H = np.interp(av, a, r), np.interp(av, a, h)
    ins = rv < R
    q = cen + u * (R * np.cos(av))[:, None] + v * (R * np.sin(av))[:, None] + ax * H[:, None]
    return np.where(ins[:, None], q, V), ins


if __name__ == "__main__":
    src, dst, line = sys.argv[sys.argv.index("--") + 1:][:3]
    lines = pickle.load(open(line, "rb"))
    bpy.ops.wm.open_mainfile(filepath=src)
    for nm, (L, cen) in lines.items():
        me = bpy.data.objects[nm].data
        V = get(me.vertices, "co", 3)
        n = np.zeros_like(V)
        np.add.at(n, get(me.loops, "vertex_index", 1, np.int32), get(me.corner_normals, "vector", 3))
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        ca = me.color_attributes["Col"]
        C = get(ca.data, "color", 4)
        V2, ins = snap(V, n, L, cen)
        C2, n2 = C.copy(), n.copy()
        for i in np.where(ins)[0]:                                   # paint and light of the place it was drawn out to
            d2 = ((V - V2[i]) ** 2).sum(1)
            j = np.argpartition(d2, 3)[:3]
            w = 1 / (d2[j] + 1e-9)
            C2[i], n2[i] = w @ C[j] / w.sum(), w @ n[j] / w.sum()
        n2 /= np.linalg.norm(n2, axis=1, keepdims=True) + 1e-12
        me.vertices.foreach_set("co", V2.ravel())
        ca.data.foreach_set("color", C2.ravel())
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        idx = bm.verts.layers.int.new("old_i")
        for x in bm.verts:
            x[idx] = x.index
        gone = [f for f in bm.faces if all(ins[x.index] for x in f.verts)]
        k = len(gone)
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        old = get(me.attributes["old_i"].data, "value", 1, np.int32)
        me.attributes.remove(me.attributes["old_i"])
        me.normals_split_custom_set_from_vertices(n2[old].tolist())
        me.update()
        print("[clear_lid_line] %s: %d points drawn out by up to %.3f, %d faces away, %d points left"
              % (nm, ins.sum(), np.linalg.norm(V2 - V, axis=1)[np.unique(old)].max(), k, len(me.vertices)))
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
    print("[clear_lid_line] saved", dst)
