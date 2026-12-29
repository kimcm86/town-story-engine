"""Takes the painted whisker dots off a finished friend (CEO 2026-12-25: no whisker dots on anybody). Only colours change.
    blender -b --python tools/plain_muzzle.py -- <in character.blend> <out character.blend> x,z [x,z ...]      dots, right side; the left is mirrored"""
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
dots = [(s * float(p.split(",")[0]), float(p.split(",")[1])) for p in a[2:] for s in (1, -1)]
for nm in ("body", "mouthcap"):
    o = bpy.data.objects[nm]
    me = o.data
    n = len(me.vertices)
    co, c = np.empty(n * 3), np.empty(n * 4)
    (me.attributes["rest"].data if "rest" in me.attributes else me.vertices).foreach_get("vector" if "rest" in me.attributes else "co", co)
    me.color_attributes["Col"].data.foreach_get("color", c)
    co, c = co.reshape(-1, 3), c.reshape(-1, 4)
    front = co[:, 1] > 0.4
    d = np.min([np.hypot(co[:, 0] - x, co[:, 2] - z) for x, z in dots], axis=0)
    spot = np.where(front & (d < 0.06) & (c[:, 0] > 0.6) & (c[:, 2] < 0.84))[0]      # brown or brownish; the red inside of the mouth stays
    ring = np.where(front & (d >= 0.04) & (d < 0.16) & (c[:, 2] > 0.84))[0]            # clean fur round it
    near = front & (d < 0.16)
    print("KK", nm, near.sum(), np.percentile(c[near][:, 2], [1, 10, 30, 50, 90]).round(2) if near.any() else "", len(spot), len(ring), c[spot].min(0) if len(spot) else "", c[ring].mean(0) if len(ring) else "")
    if not len(spot) or not len(ring):
        continue
    t = KDTree(len(ring))
    for i in ring:
        t.insert(co[i], int(i))
    t.balance()
    new = {}
    for i in spot:
        q = t.find_n(co[i], 40)
        w = np.array([1 / (r + 0.01) for _, _, r in q])
        new[i] = (c[[k for _, k, _ in q]] * w[:, None]).sum(0) / w.sum()
    for i, v in new.items():
        c[i] = v
    me.color_attributes["Col"].data.foreach_set("color", c.ravel())
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True, copy=True)
