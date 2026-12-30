"""Repair of a built friend without rebuilding it: the lower lid no longer reads as a bag under the eye.

    blender -b <in>/character.blend --python tools/soft_lower_lid.py -- <out>/character.blend

The same as BODY rim="soft"/"low" does at build time (2026-12-24, film 2's tavi and pipo, then film 1's mellow):
  * lower lids (lidD_*): lit almost like the flat face around them instead of like a ball, and the darker edge
    strip (x 0.94) is taken back;
  * only with SOFT_RIM=1: socket rings (rim_*), the part that stands proud of the face is lowered to 45 %.
    NOT for mellow: there the skin came through the lowered ring and a ring showed all round the eye.
  * only with UNDER=1 (UNDER=lid: the lid part alone, for a friend built with K3D_RIM=under) (2026-12-29, CEO: "it looks like fat under the eyes"; the repair twin of the builder's
    K3D_RIM=under): socket rings, BELOW the eye only: the proud part is lowered to 48 %, so it lies nearly flush on
    the cheek. Beside and above the eye the ring stays point for point.
Nothing else in the file is touched.
"""
import os
import sys

import bpy
import numpy as np

LID_ANGLES = (-75.0, -60.0, -48.0, -40.0, -32.0, -24.0, -16.0, -8.0, 0.0, 10.0)


def _world(ob):
    """Points, point normals and point colours of a mesh, in the world."""
    M = np.array(ob.matrix_world)
    me = ob.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    ln = np.zeros(len(me.loops) * 3)
    me.corner_normals.foreach_get("vector", ln)
    li = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    n = np.zeros((len(me.vertices), 3))
    np.add.at(n, li, ln.reshape(-1, 3))
    n = n @ M[:3, :3].T
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    c = _get_col(me)
    return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], n, c


def _col_attr(me):
    ca = me.color_attributes.get("Col")
    if ca is None and len(me.color_attributes):
        ca = me.color_attributes[0]
    return ca


def _get_col(me):
    """The paint of a mesh, one colour for each point (whether it is kept by point or by face corner)."""
    ca = _col_attr(me)
    if ca is None:
        return None
    c = np.zeros(len(ca.data) * 4)
    ca.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    if ca.domain == "POINT":
        return c
    li = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    out, n = np.zeros((len(me.vertices), 4)), np.zeros(len(me.vertices))
    np.add.at(out, li, c)
    np.add.at(n, li, 1.0)
    return out / np.maximum(n, 1.0)[:, None]


def _set_col(me, c):
    ca = _col_attr(me)
    if ca.domain != "POINT":
        li = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        c = c[li]
    ca.data.foreach_set("color", np.ascontiguousarray(c).ravel())


def seat_rings():
    """The ring round each eye is set down on the face as it really is (VP 2026-12-29: a faint wavy line under the
    open eyes of Sori and Duru along the top of the muzzle, a soft crease under Pado's; gone with the eyes shut).
    The ring carries "the face under each of its points" ("rest"), but on these friends that was the face before
    the eye's hollow was carved: up to 0.02 over the skin that is drawn, so the band stood on a step that ended in a
    line. Now each spoke is lowered onto the body (the nearest point of its surface), its rows on the face take the
    body's own direction and paint there. Returns how many rings were seated."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bd = next((o for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[-1] == "body"), None)
    if bd is None:
        return 0
    dg = bpy.context.evaluated_depsgraph_get()
    em = bd.evaluated_get(dg).to_mesh()
    bv = np.zeros(len(em.vertices) * 3)
    em.vertices.foreach_get("co", bv)
    bv = bv.reshape(-1, 3)
    bn = np.zeros(len(em.vertices) * 3)
    em.vertices.foreach_get("normal", bn)
    bn = bn.reshape(-1, 3)
    bc = _get_col(em)
    bvh = BVHTree.FromPolygons([tuple(v) for v in bv], [tuple(p.vertices) for p in em.polygons])
    polys = [tuple(p.vertices) for p in em.polygons]
    n = 0
    for rim in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("rim_")]:
        me = rim.data
        if len(me.vertices) != 96 * 11 or "rest" not in me.attributes or me.get("seated"):
            continue
        M = bd.matrix_world.inverted() @ rim.matrix_world
        Mi = M.inverted()
        P = np.zeros(96 * 11 * 3)
        me.vertices.foreach_get("co", P)
        P = P.reshape(11, 96, 3)
        R = np.zeros(96 * 11 * 3)
        me.attributes["rest"].data.foreach_get("vector", R)
        R = R.reshape(11, 96, 3)
        ln = np.zeros(len(me.corner_normals) * 3)
        me.corner_normals.foreach_get("vector", ln)
        li = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        N = np.zeros((96 * 11, 3))
        np.add.at(N, li, ln.reshape(-1, 3))
        N = (N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)).reshape(11, 96, 3)
        C = _get_col(me)
        C = None if C is None else C.reshape(11, 96, 4)
        R3 = np.array(Mi.to_3x3())
        D = np.zeros((11, 96, 3))
        ok = np.zeros((11, 96), bool)
        for j in range(6, 11):
            for i in range(96):
                loc, nor, idx, dist = bvh.find_nearest(M @ Vector(R[j, i]))
                if loc is None or dist > 0.06:
                    continue
                ok[j, i] = True
                D[j, i] = np.array(Mi @ loc) - R[j, i]
                iv = list(polys[idx])
                w = 1.0 / (np.linalg.norm(bv[iv] - np.array(loc), axis=1) + 1e-5)
                nn = (bn[iv] * w[:, None]).sum(0) @ R3.T
                N[j, i] = nn / (np.linalg.norm(nn) + 1e-12)
                if C is not None and bc is not None:
                    C[j, i, :3] = (bc[iv, :3] * w[:, None]).sum(0) / w.sum()
        for _ in range(2):                                           # (evened out along the ring: no step from spoke to spoke)
            D[6:] = 0.5 * D[6:] + 0.25 * (np.roll(D[6:], 1, 1) + np.roll(D[6:], -1, 1))
        D[:6] = D[6][None]                                           # the lip comes down with the band it stands on
        P += D
        R += D
        me.vertices.foreach_set("co", P.ravel())
        me.attributes["rest"].data.foreach_set("vector", R.ravel())
        if C is not None:
            _set_col(me, C.reshape(-1, 4))
        me.normals_split_custom_set_from_vertices(N.reshape(-1, 3).tolist())
        me["seated"] = 1
        me.update()
        print("[soft_lower_lid] ring", rim.name, "seated on the body: moved at most %.4f, points off the body %d" % (np.abs(D[6:]).max(), int((~ok[6:]).sum())))
        n += 1
    return n


def fill_hollow():
    """The face round the open eye is the face of the shut eye (VP 2026-12-29: with open eyes a faint wavy line under
    Sori's and Duru's eyes along the top of the muzzle, a soft crease under Pado's; with the eyes shut the face is
    smooth there). The body is carved in round each eye, up to 0.02 deep and wider than the ring that should cover
    it: where the ring ends over the hollow its edge stood in the air, and beyond it the rim of the hollow showed.
    The shut-eye patch (cap) is the face before it was carved. So the body is filled up to that patch again, from
    the ring's first row on the face outward (inside it the socket stays), in every face key alike.
    Returns how many eyes were done."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bd = bpy.data.objects.get("body")
    if bd is None or bd.type != "MESH" or bd.data.get("hollow_filled"):
        return 0
    me = bd.data
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    Mb = np.array(bd.matrix_world)
    Vw = V @ Mb[:3, :3].T + Mb[:3, 3]
    D = np.zeros_like(V)
    n = 0
    for sd in "LR":
        rim, cap = bpy.data.objects.get("rim_" + sd), bpy.data.objects.get("cap_" + sd)
        if rim is None or cap is None or len(rim.data.vertices) != 96 * 11 or "rest" not in rim.data.attributes:
            continue
        R = np.zeros(96 * 11 * 3)
        rim.data.attributes["rest"].data.foreach_get("vector", R)
        Mr = np.array(rim.matrix_world)
        Rw = R.reshape(-1, 3) @ Mr[:3, :3].T + Mr[:3, 3]
        row = np.arange(96 * 11) // 96
        cen = Rw[:96].mean(0)
        rad = np.linalg.norm(Rw[10 * 96:] - cen, axis=1).max()
        cand = np.where(np.linalg.norm(Vw - cen, axis=1) < rad * 1.8)[0]
        cc, cn, _c = _world(cap)
        bvh = BVHTree.FromPolygons([tuple(v) for v in cc], [tuple(p.vertices) for p in cap.data.polygons])
        moved = 0
        for i in cand:
            p = Vector(Vw[i])
            loc, nor, idx, dist = bvh.find_nearest(p)
            if loc is None or dist > 0.05 or dist < 1e-5:
                continue
            d = np.array(loc - p)
            if d @ np.array(nor) < 0.92 * dist:                      # not straight under the patch: beside it, or over it
                continue
            d2 = ((Rw - Vw[i]) ** 2).sum(1)
            k = np.argpartition(d2, 3)[:3]
            w3 = 1.0 / (d2[k] + 1e-9)
            r_ = float((row[k] * w3).sum() / w3.sum())               # which row of the ring lies over this point
            w = min(1.0, max(0.0, (r_ - 5.6) / 1.2))
            w = w * w * (3 - 2 * w)
            if w <= 0.0:
                continue
            D[i] = w * (d - np.array(nor) * min(0.0015, dist))
            moved += 1
        print("[soft_lower_lid] hollow round eye", sd, "filled: points %d, at most %.4f" % (moved, np.abs(D[cand]).max() if len(cand) else 0.0))
        n += 1
    if not n:
        return 0
    Dl = D @ np.linalg.inv(Mb[:3, :3]).T
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            q = np.zeros(len(kb.data) * 3)
            kb.data.foreach_get("co", q)
            kb.data.foreach_set("co", (q.reshape(-1, 3) + Dl).ravel())
    me.vertices.foreach_set("co", (V + Dl).ravel())
    me["hollow_filled"] = 1
    me.update()
    return n


def soften_hollow_edge(passes=None):
    """No line under the open eye along the top of the muzzle (VP 2026-12-29, Sori, Duru, Pado, Pipo: a faint wavy,
    dotted line there, gone with the eyes shut). The body is carved into a shallow dish round each eye; the ring of
    skin round the eye lies in it. Above and beside the eye the dish runs out softly, but where it cuts the muzzle
    it ends in a sharp, jagged step just outside the ring, and that step is the line. The shut-eye patch hides it.
    Here the body is evened out in a band from the ring's outer rows to a little beyond its edge, in every face key
    alike, so the step becomes the same soft run-out as everywhere else. Returns how many eyes were done."""
    bd = bpy.data.objects.get("body")
    if bd is None or bd.type != "MESH" or bd.data.get("hollow_soft"):
        return 0
    passes = int(os.environ.get("SOFT_PASSES", 60)) if passes is None else passes
    me = bd.data
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    Mb = np.array(bd.matrix_world)
    Vw = V @ Mb[:3, :3].T + Mb[:3, 3]
    E = np.zeros(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", E)
    E = E.reshape(-1, 2)
    W = np.zeros(len(V))
    n = 0
    for sd in "LR":
        rim = bpy.data.objects.get("rim_" + sd)
        if rim is None or len(rim.data.vertices) != 96 * 11 or "rest" not in rim.data.attributes:
            continue
        R = np.zeros(96 * 11 * 3)
        rim.data.attributes["rest"].data.foreach_get("vector", R)
        Mr = np.array(rim.matrix_world)
        Rw = (R.reshape(-1, 3) @ Mr[:3, :3].T + Mr[:3, 3]).reshape(11, 96, 3)
        cen = Rw[0].mean(0)
        band = float(np.linalg.norm(Rw[10] - Rw[5], axis=1).mean())
        out = float(os.environ.get("SOFT_OUT", 1.3))
        cand = np.where(np.linalg.norm(Vw - cen, axis=1) < np.linalg.norm(Rw[10] - cen, axis=1).max() + band * (out + 0.2))[0]
        if not len(cand):
            continue
        P = Vw[cand]
        d7 = np.sqrt(((P[:, None, :] - Rw[7][None]) ** 2).sum(2))
        i7 = d7.argmin(1)
        rv = np.linalg.norm(P - cen, axis=1)                         # how far out, against the ring's rows on that spoke
        r6, r8, r10 = (np.linalg.norm(Rw[j] - cen, axis=1)[i7] for j in (6, 8, 10))
        a_ = np.clip((rv - r6) / np.maximum(r8 - r6, 1e-6), 0, 1)
        b_ = np.clip((r10 + band * out - rv) / (band * 0.5), 0, 1)
        w = (a_ * a_ * (3 - 2 * a_)) * (b_ * b_ * (3 - 2 * b_))
        near = d7.min(1) < band * (out + 1.5)                        # (not the back of the head behind the eye)
        W[cand] = np.maximum(W[cand], w * near)
        n += 1
    reg = W > 0
    if not n or not reg.any():
        return 0
    ee = E[reg[E[:, 0]] | reg[E[:, 1]]]
    deg = np.bincount(ee.ravel(), minlength=len(V)).astype(float)
    X = V.copy()
    for _ in range(passes):
        s_ = np.zeros_like(X)
        np.add.at(s_, ee[:, 0], X[ee[:, 1]])
        np.add.at(s_, ee[:, 1], X[ee[:, 0]])
        m = s_[reg] / deg[reg][:, None]
        X[reg] += 0.5 * W[reg][:, None] * (m - X[reg])
    D = X - V
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            q = np.zeros(len(kb.data) * 3)
            kb.data.foreach_get("co", q)
            kb.data.foreach_set("co", (q.reshape(-1, 3) + D).ravel())
    me.vertices.foreach_set("co", X.ravel())
    me["hollow_soft"] = 1
    me.update()
    print("[soft_lower_lid] the dish round the eyes runs out softly: points %d, moved at most %.4f" % (int(reg.sum()), np.abs(D).max()))
    return n


def widen_rings():
    """The ring of skin round each eye reaches over the edge of the dish it lies in (VP 2026-12-29, Sori, Duru, Pado,
    Pipo: a faint wavy, dotted line under the open eyes along the top of the muzzle, gone with the eyes shut).
    The body is a shallow dish round each eye, and where the dish cuts the muzzle it ends in a sharp, jagged step.
    The ring ended just inside that step, on a height of its own ("rest", up to 0.02 over the dish), so its edge
    stood in the air and the step showed beyond it. Now the rows that lie on the face (6 to 8) are spread out to
    beyond the old outer edge and laid on the body as it really is (found from above, so the dish inside the step
    and the face outside it), with the body's own direction and paint; the foot dives under beyond the step.
    Returns how many rings were done."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bd = bpy.data.objects.get("body")
    if bd is None or bd.type != "MESH":
        return 0
    dg = bpy.context.evaluated_depsgraph_get()
    em = bd.evaluated_get(dg).to_mesh()
    bv = np.zeros(len(em.vertices) * 3)
    em.vertices.foreach_get("co", bv)
    bv = bv.reshape(-1, 3)
    bn = np.zeros(len(em.vertices) * 3)
    em.vertices.foreach_get("normal", bn)
    bn = bn.reshape(-1, 3)
    bc = _get_col(em)
    polys = [tuple(p.vertices) for p in em.polygons]
    bvh = BVHTree.FromPolygons([tuple(v) for v in bv], polys)
    out = float(os.environ.get("WIDE_OUT", 0.6))
    n = 0
    for rim in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("rim_")]:
        me = rim.data
        if len(me.vertices) != 96 * 11 or "rest" not in me.attributes or me.get("wide"):
            continue
        M = bd.matrix_world.inverted() @ rim.matrix_world
        Mi = M.inverted()
        M3, R3 = np.array(M.to_3x3()), np.array(Mi.to_3x3())
        P = np.zeros(96 * 11 * 3)
        me.vertices.foreach_get("co", P)
        P = P.reshape(11, 96, 3)
        R = np.zeros(96 * 11 * 3)
        me.attributes["rest"].data.foreach_get("vector", R)
        R = R.reshape(11, 96, 3)
        ln = np.zeros(len(me.corner_normals) * 3)
        me.corner_normals.foreach_get("vector", ln)
        li = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        N = np.zeros((96 * 11, 3))
        np.add.at(N, li, ln.reshape(-1, 3))
        N = (N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)).reshape(11, 96, 3)
        C = _get_col(me)
        C = None if C is None else C.reshape(11, 96, 4)
        H = ((P - R) * N).sum(2)
        R2, N2 = R.copy(), N.copy()
        miss = 0
        for i in range(96):
            e = R[10, i] - R[6, i]
            band = np.linalg.norm(R[10, i] - R[5, i])
            e /= np.linalg.norm(e) + 1e-12
            far = R[10, i] + e * band * out
            nr = N[7, i]
            for j in (6, 7, 8):
                q = R[6, i] + (far - R[6, i]) * (j - 6) / 2.0
                o_ = M @ Vector(q + nr * 0.12)
                d_ = Vector(M3 @ (-nr)).normalized()
                loc, nor, idx, dist = bvh.ray_cast(o_, d_, 0.3)
                if loc is None:
                    miss += 1
                    R2[j, i] = q
                    continue
                R2[j, i] = np.array(Mi @ loc)
                iv = list(polys[idx])
                w = 1.0 / (np.linalg.norm(bv[iv] - np.array(loc), axis=1) + 1e-5)
                nn = (bn[iv] * w[:, None]).sum(0) @ R3.T
                N2[j, i] = nn / (np.linalg.norm(nn) + 1e-12)
                if C is not None and bc is not None:
                    C[j, i, :3] = (bc[iv, :3] * w[:, None]).sum(0) / w.sum()
        for _ in range(2):                                           # (evened out from spoke to spoke)
            R2[6:9] = 0.5 * R2[6:9] + 0.25 * (np.roll(R2[6:9], 1, 1) + np.roll(R2[6:9], -1, 1))
            N2[6:9] = 0.5 * N2[6:9] + 0.25 * (np.roll(N2[6:9], 1, 1) + np.roll(N2[6:9], -1, 1))
        N2 /= np.linalg.norm(N2, axis=2, keepdims=True) + 1e-12
        e8 = R2[8] - R2[7]
        e8 /= np.linalg.norm(e8, axis=1, keepdims=True) + 1e-12
        P2 = P.copy()
        for j, h in ((6, 0.005), (7, 0.004), (8, 0.0025)):
            P2[j] = R2[j] + N2[j] * np.minimum(np.maximum(H[j], 0.0015), h)[:, None]
        for j, dz in ((9, 0.02), (10, 0.045)):
            R2[j] = R2[8] + e8 * 0.003 * (j - 8)
            N2[j] = N2[8]
            P2[j] = R2[j] - N2[8] * dz
            if C is not None:
                C[j] = C[8]
        d6 = R2[6] - R[6]                                            # the lip comes down with the band it stands on
        P2[:6] = P[:6] + d6[None]
        R2[:6] = R[:6] + d6[None]
        me.vertices.foreach_set("co", P2.ravel())
        me.attributes["rest"].data.foreach_set("vector", R2.ravel())
        if C is not None:
            _set_col(me, C.reshape(-1, 4))
        me.normals_split_custom_set_from_vertices(N2.reshape(-1, 3).tolist())
        me["wide"] = 1
        me.update()
        print("[soft_lower_lid] ring", rim.name, "laid on the body and widened: lip moved at most %.4f, rays that met nothing %d" % (np.abs(d6).max(), miss))
        n += 1
    return n


def skin_patches():
    """The face round the open eye is the same smooth face as with the eye shut (VP 2026-12-29, Sori, Duru, Pado,
    Pipo: a faint wavy, dotted line under the open eyes along the top of the muzzle, gone with the eyes shut).
    The body is carved into a dish round each eye, and where the dish cuts the muzzle it ends in a sharp, jagged
    step; the ring of skin ends just inside it. The shut-eye patch ("cap_*": the face before the dish was carved)
    covers all of it, which is why the shut face is clean. So the part of that patch that lies outside the ring
    stays on the face all the time, as "cap_skin_*", exactly where the shut-eye patch lies (the same points, paint
    and material, so the two cannot be told apart where both are drawn; a hair lower and the body's step showed
    through again at the patch's edge); the ring's outer rows lie on it and hide its inner edge. Returns how many were made."""
    n, made = 0, []
    off = float(os.environ.get("PATCH_OFF", 0.0))
    for sd in "LR":
        cap, rim = bpy.data.objects.get("cap_" + sd), bpy.data.objects.get("rim_" + sd)
        if cap is None or rim is None or bpy.data.objects.get("cap_skin_" + sd) is not None:
            continue
        if len(rim.data.vertices) != 96 * 11 or "rest" not in rim.data.attributes:
            continue
        me = cap.data
        nv = len(me.vertices)
        V = np.zeros(nv * 3)
        me.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        ln = np.zeros(len(me.corner_normals) * 3)
        me.corner_normals.foreach_get("vector", ln)
        li = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        N = np.zeros((nv, 3))
        np.add.at(N, li, ln.reshape(-1, 3))
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        C = _get_col(me)
        R = np.zeros(96 * 11 * 3)
        rim.data.attributes["rest"].data.foreach_get("vector", R)
        M = np.array(cap.matrix_world.inverted() @ rim.matrix_world)
        R = (R.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).reshape(11, 96, 3)
        cen = R[0].mean(0)
        # where the patch begins, in ring rows (7.0: on Duru the old line under the eye showed through at the patch's
        # inner edge as a row of pale dots; 5.6: a notch in his eye white from three-quarter)
        cut = float(os.environ.get("PATCH_CUT", 6.1))
        j0 = int(cut)
        Rc = R[j0] + (R[min(j0 + 1, 10)] - R[j0]) * (cut - j0)
        i7 = np.sqrt(((V[:, None, :] - Rc[None]) ** 2).sum(2)).argmin(1)
        outside = np.linalg.norm(V - cen, axis=1) > np.linalg.norm(Rc - cen, axis=1)[i7]
        faces = [tuple(p.vertices) for p in me.polygons if any(outside[v] for v in p.vertices)]
        used = np.zeros(nv, bool)
        for f in faces:
            used[list(f)] = True
        idx = np.where(used)[0]
        new = -np.ones(nv, int)
        new[idx] = np.arange(len(idx))
        m2 = bpy.data.meshes.new("cap_skin_" + sd)
        m2.from_pydata((V[idx] - N[idx] * off).tolist(), [], [tuple(int(new[v]) for v in f) for f in faces])
        for mt in me.materials:
            m2.materials.append(mt)
        m2.polygons.foreach_set("use_smooth", [True] * len(m2.polygons))
        if C is not None:
            m2.color_attributes.new(_col_attr(me).name, "FLOAT_COLOR", "POINT")
            m2.color_attributes.active_color = m2.color_attributes[0]
            m2.color_attributes[0].data.foreach_set("color", np.ascontiguousarray(np.asarray(C).reshape(nv, -1)[idx]).ravel())
        m2.normals_split_custom_set_from_vertices(N[idx].tolist())
        m2.update()
        ob = bpy.data.objects.new("cap_skin_" + sd, m2)
        for col in cap.users_collection:
            col.objects.link(ob)
        ob.parent, ob.parent_type, ob.parent_bone = cap.parent, cap.parent_type, cap.parent_bone
        ob.matrix_parent_inverse = cap.matrix_parent_inverse.copy()
        ob.location, ob.rotation_euler, ob.scale = cap.location.copy(), cap.rotation_euler.copy(), cap.scale.copy()
        ob.visible_shadow = False
        ob.hide_render = False
        print("[soft_lower_lid] face patch", ob.name, "points %d of %d, faces %d" % (len(idx), nv, len(faces)))
        Mc = np.array(cap.matrix_world)
        made.append((ob, V[idx] - N[idx] * off, [tuple(int(new[v]) for v in f) for f in faces],
                     R.reshape(-1, 3) @ Mc[:3, :3].T + Mc[:3, 3]))
        # the ring's rows on the face are lit and painted exactly as the patch under them (their own directions and
        # paint were a shade apart: where the ring met the body's step that showed as a row of pale dots)
        rme = rim.data
        rl = np.zeros(len(rme.corner_normals) * 3)
        rme.corner_normals.foreach_get("vector", rl)
        ri = np.zeros(len(rme.loops), int)
        rme.loops.foreach_get("vertex_index", ri)
        RN = np.zeros((96 * 11, 3))
        np.add.at(RN, ri, rl.reshape(-1, 3))
        RN /= np.linalg.norm(RN, axis=1, keepdims=True) + 1e-12
        RC = _get_col(rme)
        Rf = R.reshape(-1, 3)
        for k in range(6 * 96, 11 * 96):
            d2 = ((V - Rf[k]) ** 2).sum(1)
            j3 = np.argpartition(d2, 3)[:3]
            w3 = 1.0 / (d2[j3] + 1e-10)
            nn = ((N[j3] * w3[:, None]).sum(0)) @ M[:3, :3]              # (into the ring's own frame)
            RN[k] = nn / (np.linalg.norm(nn) + 1e-12)
            if C is not None and RC is not None:
                RC[k, :3] = (np.asarray(C).reshape(nv, -1)[j3, :3] * w3[:, None]).sum(0) / w3.sum()
        if C is not None and RC is not None:
            _set_col(rme, RC)
        # ... and they lie ON the patch. The builder had laid them on the body, in the dish (up to 0.02 under the
        # patch on the lower spokes): there the patch's inner edge stood free over the ring, a pale jagged streak.
        Pr = np.zeros(96 * 11 * 3)
        rme.vertices.foreach_get("co", Pr)
        Pr = Pr.reshape(-1, 3)
        Rr = np.zeros(96 * 11 * 3)
        rme.attributes["rest"].data.foreach_get("vector", Rr)
        Rr = Rr.reshape(-1, 3)
        up = float(os.environ.get("PATCH_RING", 0.004))
        k = slice(6 * 96, 9 * 96)
        h = ((Pr[k] - Rr[k]) * RN[k]).sum(1)
        Pr[k] += RN[k] * np.maximum(0.0, up - h)[:, None]
        rme.vertices.foreach_set("co", Pr.ravel())
        print("[soft_lower_lid] ring", rim.name, "rows 6 to 8 lifted onto the patch: lowest was %.4f under it" % float(-h.min()))
        rme.normals_split_custom_set_from_vertices(RN.tolist())
        rme["skin_patch"] = 1
        rme.update()
        n += 1
    if made and os.environ.get("PATCH_UNDER", "0") == "1":      # (off: tried twice, it drew lines of its own)
        _body_under(made)
    return n


def _body_under(made, gap=None):
    """Under the ring the body stays under the face patch. The body's jagged step at the edge of the dish runs right
    through the ring's rows on the face and stood a few thousandths over them (a row of pale dots along the top of
    Duru's muzzle). Body points under the ring's rows 6 to 9 that lie over the patch, or less than `gap` under it,
    are set `gap` under it, in every face key alike. Only there: further out the body rises over the patch as it
    does over the shut-eye patch, which shows nothing (done all over the patch, it drew the patch's border).
    """
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bd = bpy.data.objects.get("body")
    if bd is None or bd.type != "MESH":
        return
    gap = float(os.environ.get("PATCH_GAP", 0.002)) if gap is None else gap
    me = bd.data
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    keys = [V]
    if me.shape_keys:
        keys = []
        for kb in me.shape_keys.key_blocks:
            q = np.zeros(len(kb.data) * 3)
            kb.data.foreach_get("co", q)
            keys.append(q.reshape(-1, 3))
    Mb = np.array(bd.matrix_world)
    Mi = np.linalg.inv(Mb[:3, :3])
    row = np.arange(96 * 11) // 96
    for ob, pv, pf, Rw in made:
        Mp = np.array(ob.matrix_world)
        pw = pv @ Mp[:3, :3].T + Mp[:3, 3]
        bvh = BVHTree.FromPolygons([tuple(v) for v in pw], pf)
        cen, rad = pw.mean(0), np.linalg.norm(pw - pw.mean(0), axis=1).max()
        moved, most = 0, 0.0
        for K in keys:
            Kw = K @ Mb[:3, :3].T + Mb[:3, 3]
            for i in np.where(np.linalg.norm(Kw - cen, axis=1) < rad + 0.02)[0]:
                loc, nor, idx, dist = bvh.find_nearest(Vector(Kw[i]), 0.03)
                if loc is None:
                    continue
                d = Kw[i] - np.array(loc)
                nn = np.array(nor)
                h = float(d @ nn)
                if np.linalg.norm(d - h * nn) > 2e-4 or h < -gap or h > 0.03:   # beside the patch, or well under it
                    continue
                d2 = ((Rw - Kw[i]) ** 2).sum(1)
                k3 = np.argpartition(d2, 3)[:3]
                w3 = 1.0 / (d2[k3] + 1e-9)
                if float((row[k3] * w3).sum() / w3.sum()) > float(os.environ.get("PATCH_ROW", 9.6)):
                    continue                                         # beyond the ring
                K[i] += (-(h + gap) * nn) @ Mi.T
                moved += 1
                most = max(most, h + gap)
        print("[soft_lower_lid] body kept under", ob.name, ": points (all keys) %d, lowered at most %.4f" % (moved, most))
    if me.shape_keys:
        for kb, K in zip(me.shape_keys.key_blocks, keys):
            kb.data.foreach_set("co", K.ravel())
        me.vertices.foreach_set("co", keys[0].ravel())
    else:
        me.vertices.foreach_set("co", V.ravel())
    me.update()


def lids_like_cheek():
    """The lower lids lit and painted as the face itself (UNDER, and the builder's K3D_RIM=under).
    The lower lid is a piece of the eye's round shell that shows as skin from the edge of the eye white down to the
    cut edge of the socket. Lit as a ball it was a pouch under the eye; lit flat it still was a patch of its own shade
    with a line where it met the cheek. Every friend carries the face as it was before the socket was cut: the
    shut-eye patch cap_L / cap_R. Every lid point takes the direction (and, where it is skin, the paint) of that
    face at its own place, turned into the lid's own frame as the lid stands in an open eye (LID_OPEN degrees, -40 by
    default = the calm smile). So from the eye white to the cheek the light runs on as on one skin. Without a cap
    the ring under the eye is used, as before. The ring throws no shadow. Returns how many lids were done."""
    n_r = 0
    lo_deg = float(os.environ.get("LID_OPEN", -40.0)) * 0.856
    obs = {(o.name.split("_", 1)[-1] if not o.name.startswith(("lidD_", "rim_", "cap_")) else o.name): o for o in bpy.data.objects if o.type == "MESH"}
    for sd in "LR":
        lid, rim, cap = obs.get("lidD_" + sd), obs.get("rim_" + sd), obs.get("cap_" + sd)
        if lid is None or (rim is None and cap is None):
            continue
        if rim is not None:
            rim.visible_shadow = False
        if cap is not None:
            pc, pn, pcol = _world(cap)
            if rim is not None and len(rim.data.vertices) == 96 * 11:      # beyond the patch the ring carries the face
                rc, rn, rcol = _world(rim)                                 # (rows 6.. lie on it, lit and painted as it)
                if rcol is not None and pcol is not None:
                    pc, pn, pcol = np.vstack([pc, rc[6 * 96:]]), np.vstack([pn, rn[6 * 96:]]), np.vstack([pcol, rcol[6 * 96:]])
        elif len(rim.data.vertices) == 96 * 11:
            rc, rn, _c = _world(rim)
            idx = np.arange(len(rc))
            pick = ((idx // 96) >= 5) & ((idx // 96) <= 8) & (np.sin(2 * np.pi * (idx % 96) / 96) < 0.05)
            pc, pn, pcol = rc[pick], rn[pick], None
        else:
            continue
        # paint: from the face skin itself where it is near (the lid stands a little out of the face just under the
        # eye, and the paint changes over a short way there: cream muzzle, cheek spot), else from patch and ring
        qc, qcol = pc, pcol
        body = obs.get("body")
        if body is not None and pcol is not None:
            bc_, _bn, bcol_ = _world(body)
            if bcol_ is not None:
                ctr_ = np.array(lid.matrix_world.translation)
                near = ((bc_ - ctr_) ** 2).sum(1) < (2.2 * max(lid.matrix_world.to_scale())) ** 2
                qc, qcol = np.vstack([pc, bc_[near]]), np.vstack([pcol, bcol_[near]])
        me = lid.data
        lc = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", lc)
        lc = lc.reshape(-1, 3)
        c0 = _get_col(me)
        sk = me.attributes.get("skin")                           # which points are skin (the lash edge keeps its colour):
        if sk is None and c0 is not None:                        # found once, on the lid as it was built
            skin = np.median(c0[:, :3], axis=0)
            sk = me.attributes.new("skin", "FLOAT", "POINT")
            sk.data.foreach_set("value", (c0[:, :3].max(1) > 0.5 * skin.max()).astype(float))   # (lashes are dark; the
                                                                 # skin may be of two paints, as Tali's yellow and cream)
        is_skin = None
        if sk is not None:
            is_skin = np.zeros(len(me.vertices))
            sk.data.foreach_get("value", is_skin)
            is_skin = is_skin > 0.5
        rot0 = tuple(lid.rotation_euler)
        # The lid turns as the eye opens and shuts, and the face under it is another one at every angle: the face's
        # direction and paint are stored for a row of angles (fn_<k>, fc_<k>; "fn_angles" on the object), and the
        # face control (blender/kids3d.py) blends them for the angle of each frame. Fixed at one angle, the lid was
        # a patch of its own shade whenever it stood at another (VP 2026-12-29).
        for k_, deg in enumerate(LID_ANGLES + (lo_deg,)):
            lid.rotation_euler = (np.radians(deg), rot0[1], rot0[2])
            bpy.context.view_layer.update()
            ML = np.array(lid.matrix_world)
            lw = lc @ ML[:3, :3].T + ML[:3, 3]
            nrm, colr = np.zeros((len(lw), 3)), (None if pcol is None else np.zeros((len(lw), 4)))
            for i_, q in enumerate(lw):                          # the three nearest points of the face, nearer counts more
                d2 = ((pc - q) ** 2).sum(1)
                k3 = np.argpartition(d2, 3)[:3]
                w3 = 1.0 / (d2[k3] + 1e-8)
                nrm[i_] = (pn[k3] * w3[:, None]).sum(0)
                if colr is not None:
                    d2 = ((qc - q) ** 2).sum(1)
                    k3 = np.argpartition(d2, 3)[:3]
                    w3 = 1.0 / (d2[k3] + 1e-8)
                    colr[i_] = (qcol[k3] * w3[:, None]).sum(0) / w3.sum()
            nl = nrm @ ML[:3, :3]                                # world -> the lid's own frame (the frame is flattened
            nl /= np.linalg.norm(nl, axis=1, keepdims=True) + 1e-12     # front to back: a direction goes back by the transpose)
            cc = None
            if colr is not None and c0 is not None and is_skin is not None:
                cc = c0.copy()
                cc[is_skin, :3] = colr[is_skin, :3]
            if k_ < len(LID_ANGLES):
                a_ = me.attributes.get("fn_%d" % k_) or me.attributes.new("fn_%d" % k_, "FLOAT_VECTOR", "POINT")
                a_.data.foreach_set("vector", nl.ravel())
                if cc is not None:
                    a_ = me.attributes.get("fc_%d" % k_) or me.attributes.new("fc_%d" % k_, "FLOAT_COLOR", "POINT")
                    a_.data.foreach_set("color", cc.ravel())
            else:                                                # as the file stands: the calm open eye
                me.normals_split_custom_set_from_vertices(nl.tolist())
                if cc is not None:
                    _set_col(me, cc)
        lid.rotation_euler = rot0
        lid["fn_angles"] = [float(v) for v in LID_ANGLES]
        print("[soft_lower_lid] lid", lid.name, "face paint" if pcol is not None else "NO face paint", "skin points", None if is_skin is None else int(is_skin.sum()))
        n_r += 1
    return n_r


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    n_l = n_r = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        base = ob.name.split("_", 1)[-1] if not ob.name.startswith(("lidD_", "rim_")) else ob.name
        me = ob.data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        if base.startswith("lidD_"):
            rr = np.linalg.norm(co, axis=1, keepdims=True)
            nn = 0.3 * co / rr + np.array([0.0, 0.7, 0.0])
            me.normals_split_custom_set_from_vertices((nn / np.linalg.norm(nn, axis=1, keepdims=True)).tolist())
            la = np.degrees(np.arcsin(np.clip(np.abs(co[:, 2]) / rr[:, 0], 0, 1)))
            a = me.color_attributes["Col"]
            c = np.zeros(len(me.vertices) * 4)
            a.data.foreach_get("color", c)
            c = c.reshape(-1, 4)
            c[la <= 6.5, :3] /= 0.94
            a.data.foreach_set("color", c.ravel())
            n_l += 1
        elif os.environ.get("SOFT_RIM") and base.startswith("rim_") and len(co) == 96 * 11 and "rest" in me.attributes:
            r0 = np.zeros(len(co) * 3)
            me.attributes["rest"].data.foreach_get("vector", r0)
            r0 = r0.reshape(-1, 3)
            row = np.arange(len(co)) // 96
            m = (row >= 3) & (row <= 8)
            co[m] = r0[m] + (co[m] - r0[m]) * 0.45
            me.vertices.foreach_set("co", co.ravel())
            me.update()
            n_r += 1
        elif os.environ.get("UNDER") == "1" and base.startswith("rim_") and len(co) == 96 * 11 and "rest" in me.attributes:
            r0 = np.zeros(len(co) * 3)
            me.attributes["rest"].data.foreach_get("vector", r0)
            r0 = r0.reshape(-1, 3)
            row, ang = np.arange(len(co)) // 96, np.arange(len(co)) % 96
            t = np.clip((0.1 - np.sin(2 * np.pi * ang / 96)) / 0.5, 0, 1)
            und = (t * t * (3 - 2 * t))[:, None] * ((row >= 2) & (row <= 8))[:, None]
            co = r0 + (co - r0) * (1 - 0.52 * und)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
            n_r += 1
    if os.environ.get("UNDER"):
        if os.environ.get("PATCH", "1") != "0":
            skin_patches()
        if os.environ.get("WIDE", "0") == "1":
            widen_rings()
        if os.environ.get("SOFT", "0") == "1":
            soften_hollow_edge()
        if os.environ.get("FILL", "0") == "1":
            fill_hollow()
        if os.environ.get("SEAT", "0") == "1":
            seat_rings()
        n_r += lids_like_cheek()
    print("[soft_lower_lid] lower lids %d, rings %d" % (n_l, n_r))
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)


if __name__ == "__main__":
    main()
