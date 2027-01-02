"""Draws the skin under a shirt inward, so that it never pokes through when an arm folds over the chest (Bomi, shots 7 and 8). Indices, weights and all shapes stay.
    blender -b --python studio/reviews/new_year/skin_under_shirt.py -- <character.blend> <out.blend> [depth 0.09] [shirt object "tee"]
Only skin that lies well under the cloth moves: nothing within 0.05 of an opening (neck, sleeves, hem), the full depth from 0.20 on."""
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

arg = sys.argv[sys.argv.index("--") + 1:]
depth, cloth = float(arg[2]) if len(arg) > 2 else 0.09, arg[3] if len(arg) > 3 else "tee"
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(arg[0]) as (src, dst):
    dst.objects = list(src.objects)
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
body, tee = bpy.data.objects["body"], bpy.data.objects[cloth]
me = body.data
T = BVHTree.FromPolygons([v.co[:] for v in tee.data.vertices], [p.vertices[:] for p in tee.data.polygons])
head = {g.index for g in body.vertex_groups if g.name.startswith("Head")}
covered, bare = [], []
for v in me.vertices:
    if sum(g.weight for g in v.groups if g.group in head) > 0.5:
        continue
    hit = T.ray_cast(v.co - v.normal * 0.06, v.normal, 0.36)         # from a little under the skin outward: cloth over it?
    (covered if hit[0] is not None else bare).append(v.index)
kd = KDTree(len(bare))
for i in bare:
    kd.insert(me.vertices[i].co, i)
kd.balance()
move = np.zeros((len(me.vertices), 3))
for i in covered:
    v = me.vertices[i]
    u = min(1.0, max(0.0, (kd.find(v.co)[2] - 0.05) / 0.15))
    move[i] = -np.array(v.normal) * depth * u * u * (3 - 2 * u)
for block in [me.vertices] + [k.data for k in me.shape_keys.key_blocks]:
    co = np.zeros(len(me.vertices) * 3)
    block.foreach_get("co", co)
    block.foreach_set("co", co + move.ravel())
me.update()
print("SKIN covered %d, bare %d, moved %d, most %.3f" % (len(covered), len(bare), int((np.abs(move).sum(1) > 1e-4).sum()), np.linalg.norm(move, axis=1).max()))
bpy.data.libraries.write(arg[1], set(dst.objects), compress=True)
