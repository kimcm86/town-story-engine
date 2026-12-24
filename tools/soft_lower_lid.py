"""Repair of a built friend without rebuilding it: the lower lid no longer reads as a bag under the eye.

    blender -b <in>/character.blend --python tools/soft_lower_lid.py -- <out>/character.blend

The same as BODY rim="soft"/"low" does at build time (2026-12-24, film 2's tavi and pipo, then film 1's mellow):
  * lower lids (lidD_*): lit almost like the flat face around them instead of like a ball, and the darker edge
    strip (x 0.94) is taken back;
  * only with SOFT_RIM=1: socket rings (rim_*), the part that stands proud of the face is lowered to 45 %.
    NOT for mellow: there the skin came through the lowered ring and a ring showed all round the eye.
Nothing else in the file is touched.
"""
import os
import sys

import bpy
import numpy as np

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
print("[soft_lower_lid] lower lids %d, rings %d" % (n_l, n_r))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
