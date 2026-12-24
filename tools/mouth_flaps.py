"""Repair of a built friend: tiny skin flaps beside the open mouth (pale specks at the mouth corner in a laugh).

    blender -b <dir>/character.blend --python tools/mouth_flaps.py -- <out blend> <x half width> <z low> <z high>

Where the torn mouth's fan is stitched to the skin a few skin faces fold over when the mouth opens wide; the fur's
rim light makes them white. Found the way the film sees them: rays from the front in three open-mouth poses; a
SKIN-coloured face of the body that turns away from the camera (normal y < 0.35) inside the window is a flap. Each
flap is drawn together into one point, in the base and in every shape key (no hole: the neighbours share its points).
"""
import sys

import bpy
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out, xw, z0, z1 = a[0], float(a[1]), float(a[2]), float(a[3])
sc = bpy.context.scene
body = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[-1] == "body"][0]
keep = {o.name: o.hide_viewport for o in bpy.data.objects}
for o in bpy.data.objects:
    o.hide_viewport = o.hide_render or (o.type == "MESH" and o is not body)
kb = body.data.shape_keys.key_blocks
col = np.zeros(len(body.data.vertices) * 4)
body.data.color_attributes["Col"].data.foreach_get("color", col)
col = col.reshape(-1, 4)
POSES = ((0.0, 0.75, 1.15), (0.0, 1.05, 1.45), (0.3, 0.0, 1.0))


def probe():
    odd = set()
    for close, wide, smile in POSES:
        for k_, v_ in (("close", close), ("wide", wide), ("smile", smile)):
            kb[k_].slider_max = max(kb[k_].slider_max, 2.0)
            kb[k_].value = v_
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        n = 500
        for ix in range(n):
            for iz in range(n):
                x, z = -xw + 2 * xw * ix / n, z0 + (z1 - z0) * iz / n
                ok, loc, nor, idx, ob, _m = sc.ray_cast(dg, Vector((x, 30.0, z)), Vector((0, -1, 0)))
                if ok and ob.name == body.name and nor.y < 0.35:
                    vs = list(body.data.polygons[idx].vertices)
                    c = col[vs, :3].mean(0)
                    if c[0] < 3.0 * c[1] and c[2] < 0.8 * c[1]:          # skin (the snout is 2.4), not the inside of the mouth (5 and more)
                        odd.add(idx)
    return odd


odd = probe()
print("[mouth_flaps] flaps found:", len(odd))
for idx in odd:
    vs = list(body.data.polygons[idx].vertices)
    for k in kb:
        m = sum((k.data[v].co for v in vs), Vector()) / len(vs)
        for v in vs:
            k.data[v].co = m
    m = sum((body.data.vertices[v].co for v in vs), Vector()) / len(vs)
    for v in vs:
        body.data.vertices[v].co = m
body.data.update()
print("[mouth_flaps] left after the repair:", len(probe()))
for k_ in ("close", "wide", "smile"):
    kb[k_].value = 0.0
for o in bpy.data.objects:
    o.hide_viewport = keep[o.name]
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
