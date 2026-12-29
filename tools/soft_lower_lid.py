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
    c = None
    ca = me.color_attributes.get("Col")
    if ca is not None and ca.domain == "POINT":
        c = np.zeros(len(me.vertices) * 4)
        ca.data.foreach_get("color", c)
        c = c.reshape(-1, 4)
    return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], n, c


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
        rot0 = tuple(lid.rotation_euler)
        lid.rotation_euler = (np.radians(lo_deg), rot0[1], rot0[2])
        bpy.context.view_layer.update()
        ML = np.array(lid.matrix_world)
        lid.rotation_euler = rot0
        if cap is not None:
            pc, pn, pcol = _world(cap)
        elif len(rim.data.vertices) == 96 * 11:
            rc, rn, _c = _world(rim)
            idx = np.arange(len(rc))
            pick = ((idx // 96) >= 5) & ((idx // 96) <= 8) & (np.sin(2 * np.pi * (idx % 96) / 96) < 0.05)
            pc, pn, pcol = rc[pick], rn[pick], None
        else:
            continue
        lc = np.zeros(len(lid.data.vertices) * 3)
        lid.data.vertices.foreach_get("co", lc)
        lw = lc.reshape(-1, 3) @ ML[:3, :3].T + ML[:3, 3]
        nrm, colr = np.zeros((len(lw), 3)), (None if pcol is None else np.zeros((len(lw), 4)))
        for i_, q in enumerate(lw):                              # the three nearest points of the face, nearer counts more
            d2 = ((pc - q) ** 2).sum(1)
            k3 = np.argpartition(d2, 3)[:3]
            w3 = 1.0 / (d2[k3] + 1e-8)
            nrm[i_] = (pn[k3] * w3[:, None]).sum(0)
            if colr is not None:
                colr[i_] = (pcol[k3] * w3[:, None]).sum(0) / w3.sum()
        RL = ML[:3, :3] / np.linalg.norm(ML[:3, :3], axis=0, keepdims=True)
        nl = nrm @ RL                                            # world -> the lid's own frame
        lid.data.normals_split_custom_set_from_vertices((nl / (np.linalg.norm(nl, axis=1, keepdims=True) + 1e-12)).tolist())
        ca = lid.data.color_attributes.get("Col")
        if colr is not None and ca is not None and ca.domain == "POINT":
            c0 = np.zeros(len(lw) * 4)
            ca.data.foreach_get("color", c0)
            c0 = c0.reshape(-1, 4)
            skin = np.median(c0[:, :3], axis=0)                  # (the lash edge keeps its dark colour)
            is_skin = np.abs(c0[:, :3] - skin).max(1) < 0.06
            c0[is_skin, :3] = colr[is_skin, :3]
            ca.data.foreach_set("color", c0.ravel())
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
