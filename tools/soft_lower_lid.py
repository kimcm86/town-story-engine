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
        n_r += lids_like_cheek()
    print("[soft_lower_lid] lower lids %d, rings %d" % (n_l, n_r))
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)


if __name__ == "__main__":
    main()
