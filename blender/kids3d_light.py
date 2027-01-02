"""Lighter copies of friends for pictures with many of them (one film friend has 150 000 - 250 000 faces; at 15 in a picture each is a hand wide).

    blender -b --python blender/kids3d_light.py -- <avatars folder> <out folder> [share=0.25] [friend ...]
Every mesh over 4000 faces is thinned with Blender's collapse. All points that a face shape moves (mouth, cheeks, trunk) and those close to them stay exactly where they
are, with their shape offsets; a mesh whose moved points do not all come through is refused and kept whole. Skin weights, colours and UVs go with the thinning. avatar.json and the rest are linked.
Use: KIDS_AVATARS=<out folder> for the shots with everybody; close shots keep the film models."""
import os
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = os.path.abspath(a[0]), os.path.abspath(a[1])
MOVES = 0.004                                                 # studs: a smaller push is not seen at the size these copies are for
SHARE = float(a[2]) if len(a) > 2 else 0.25
WHO = a[3:] or sorted(os.listdir(SRC))


def co(d):
    v = np.empty(len(d) * 3, np.float32)
    d.foreach_get("co", v)
    return v.reshape(-1, 3)


def light(ob):
    me, n0 = ob.data, len(ob.data.polygons)
    base = co(me.vertices)
    keys = []
    if me.shape_keys:
        ref = co(me.shape_keys.reference_key.data)
        keys = [(k.name, k.slider_min, k.slider_max, k.relative_key.name, co(k.data) - ref) for k in me.shape_keys.key_blocks]
        base = ref
    moved = np.zeros(len(base), bool)
    for k in keys:
        moved |= np.abs(k[4]).max(1) > MOVES
    keep = moved.copy()                                         # two rings round them stay too
    for ca in me.color_attributes:                              # and the painted seams, collars, buttons: thinned, a clean colour edge becomes a smudge
        n = len(ca.data)
        col = np.empty(n * 4, np.float32)
        ca.data.foreach_get("color", col)
        col = col.reshape(-1, 4)[:, :3]
        lo, hi = np.full((len(base), 3), 9.0), np.full((len(base), 3), -9.0)
        at = np.arange(len(base))
        if ca.domain == "CORNER":
            at = np.empty(n, np.int64)
            me.loops.foreach_get("vertex_index", at)
        np.minimum.at(lo, at, col)
        np.maximum.at(hi, at, col)
        ed = np.empty(len(me.edges) * 2, np.int64)
        me.edges.foreach_get("vertices", ed)
        ed = ed.reshape(-1, 2)
        jump = (np.maximum(hi[ed[:, 0]], hi[ed[:, 1]]) - np.minimum(lo[ed[:, 0]], lo[ed[:, 1]])).max(1) > 0.04
        keep[ed[jump].ravel()] = True
    e = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    for _ in range(2):
        t = keep[e].any(1)
        keep[e[t].ravel()] = True
    if keep.mean() > 0.9:
        return n0, n0, "all moved"
    new = me.copy()                                             # a copy without shapes, thinned
    tmp = bpy.data.objects.new("tmp", new)
    bpy.context.scene.collection.objects.link(tmp)
    if new.shape_keys:
        tmp.shape_key_clear()
    new.vertices.foreach_set("co", base.ravel())
    for g in ob.vertex_groups:
        tmp.vertex_groups.new(name=g.name)
    g = tmp.vertex_groups.new(name="_thin")
    g.add([int(i) for i in np.nonzero(~keep)[0]], 1.0, "REPLACE")
    m = tmp.modifiers.new("d", "DECIMATE")
    faces_kept = int((~np.array([any(not keep[v] for v in p.vertices) for p in me.polygons])).sum()) if len(me.polygons) < 400000 else 0
    m.ratio = min(1.0, (faces_kept + SHARE * (n0 - faces_kept)) / n0)
    m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = "_thin", 1000.0, False
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(tmp)
    P = co(out.vertices)
    idx = np.nonzero(moved)[0]
    src = np.full(len(P), -1)
    if len(idx):
        kd = KDTree(len(P))
        for i, p in enumerate(P):
            kd.insert(p, i)
        kd.balance()
        miss = 0
        for i in idx:
            hits = [h for h in kd.find_range(base[i], 2e-5) if src[h[1]] < 0]
            if not hits:
                miss += 1
                continue
            src[hits[0][1]] = i
        if miss > 0.002 * len(idx):
            bpy.data.meshes.remove(out)
            return n0, n0, "%d of %d moved points lost" % (miss, len(idx))
    name = me.name
    ob.vertex_groups.new(name="_thin") if "_thin" not in ob.vertex_groups else None
    if keys:
        ob.shape_key_clear()
    me.name = name + "_old"
    out.name = name
    ob.data = out
    for kn, lo, hi, rel, d in keys:
        kb = ob.shape_key_add(name=kn, from_mix=False)
        q = P.copy()
        t = src >= 0
        q[t] += d[src[t]]
        kb.data.foreach_set("co", q.ravel())
        kb.slider_min, kb.slider_max = lo, hi
    for kn, lo, hi, rel, d in keys:
        kb = ob.data.shape_keys.key_blocks
        kb[kn].relative_key = kb[rel]
    ob.vertex_groups.remove(ob.vertex_groups["_thin"])
    return n0, len(out.polygons), ""


for n in WHO:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(SRC, n, "character.blend")) as (s, d):
        d.objects = list(s.objects)
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    tot = [0, 0]
    for o in d.objects:
        if o.type != "MESH":
            continue
        r = light(o) if len(o.data.polygons) > 4000 else (len(o.data.polygons),) * 2 + ("",)
        tot[0] += r[0]
        tot[1] += r[1]
        if r[2]:
            print("LIGHT  kept whole:", n, o.name, r[2], flush=True)
    o_ = os.path.join(OUT, n)
    os.makedirs(o_, exist_ok=True)
    for f in os.listdir(os.path.join(SRC, n)):
        if f != "character.blend" and not os.path.lexists(os.path.join(o_, f)):
            os.symlink(os.path.realpath(os.path.join(SRC, n, f)), os.path.join(o_, f))
    bpy.data.libraries.write(os.path.join(o_, "character.blend"), set(d.objects), compress=True)
    print("LIGHT %s %d -> %d faces, %.1f MB" % (n, *tot, os.path.getsize(os.path.join(o_, "character.blend")) / 1e6), flush=True)
