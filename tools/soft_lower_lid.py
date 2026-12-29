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

def lids_like_cheek():
    """The lower lids lit like the cheek right under them (UNDER, and the builder's K3D_RIM=under): every lid point takes
    the normal of the nearest ring point below the eye (the ring wears the face's own normals), turned into the lid's own
    frame as the lid stands in an open eye (LID_OPEN degrees, -40 by default = the calm smile). So lid, ring and cheek
    fall into the same band of the cartoon shading and no crescent shows. The ring throws no shadow onto the lid.
    Returns how many lids were done."""
    n_r = 0
    lo_deg = float(os.environ.get("LID_OPEN", -40.0)) * 0.856
    obs = {(o.name.split("_", 1)[-1] if not o.name.startswith(("lidD_", "rim_")) else o.name): o for o in bpy.data.objects if o.type == "MESH"}
    for sd in "LR":
        lid, rim = obs.get("lidD_" + sd), obs.get("rim_" + sd)
        if lid is None or rim is None or len(rim.data.vertices) != 96 * 11:
            continue
        rim.visible_shadow = False
        rot0 = tuple(lid.rotation_euler)
        lid.rotation_euler = (np.radians(lo_deg), rot0[1], rot0[2])
        bpy.context.view_layer.update()
        ML, MR = np.array(lid.matrix_world), np.array(rim.matrix_world)
        lid.rotation_euler = rot0
        rc = np.zeros(len(rim.data.vertices) * 3)
        rim.data.vertices.foreach_get("co", rc)
        rc = rc.reshape(-1, 3) @ MR[:3, :3].T + MR[:3, 3]
        ln = np.zeros(len(rim.data.loops) * 3)
        rim.data.corner_normals.foreach_get("vector", ln)
        li = np.zeros(len(rim.data.loops), int)
        rim.data.loops.foreach_get("vertex_index", li)
        rn = np.zeros((len(rc), 3))
        np.add.at(rn, li, ln.reshape(-1, 3))
        rn = rn @ MR[:3, :3].T
        rn /= np.linalg.norm(rn, axis=1, keepdims=True) + 1e-12
        idx = np.arange(len(rc))
        pick = ((idx // 96) >= 5) & ((idx // 96) <= 8) & (np.sin(2 * np.pi * (idx % 96) / 96) < 0.05)
        pc, pn = rc[pick], rn[pick]
        lc = np.zeros(len(lid.data.vertices) * 3)
        lid.data.vertices.foreach_get("co", lc)
        lw = lc.reshape(-1, 3) @ ML[:3, :3].T + ML[:3, 3]
        near = np.array([np.argmin(((pc - q) ** 2).sum(1)) for q in lw])
        RL = ML[:3, :3] / np.linalg.norm(ML[:3, :3], axis=0, keepdims=True)
        nl = pn[near] @ RL                                       # world -> the lid's own frame
        lid.data.normals_split_custom_set_from_vertices((nl / np.linalg.norm(nl, axis=1, keepdims=True)).tolist())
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
