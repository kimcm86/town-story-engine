"""FILM 5 "Pipo's Tiny Puff": draws what moves/cloudplay.py put into the bake (data["cloud5"]). Runs inside Blender.

The clouds are the real plain shapes (cloudmesh.py, cloudshape.py). STAND-INS still: two dots for the little cloud's eyes (no face, no colour yet),
balls for the breaths, sticks for the rain, a half ring for the rainbow, two white plugs that close the eye holes until Pipo peeps out."""
import math
import os
import random
import sys

import bpy
import numpy as np

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(B, "scenes"))
import little_cloud_layout as L  # noqa: E402
import cloudmesh as CM  # noqa: E402
import cloudshape as CS  # noqa: E402

COL = dict(cloud=(1.0, 1.0, 1.0), big=(0.88, 0.91, 0.96), breath=(1.0, 1.0, 1.0), rain=(0.35, 0.52, 0.80), bow=(0.80, 0.62, 0.72), deep=(0.07, 0.20, 0.55),
           tulip=(0.85, 0.45, 0.55), stem=(0.45, 0.62, 0.45), dot=(0.10, 0.12, 0.18), white=(0.97, 0.97, 0.95), shade=(0.15, 0.22, 0.20), drop=(0.35, 0.52, 0.80), petal=(0.85, 0.45, 0.55))
ALPHA = dict(breath=0.42, shade=0.35)
MAT = {}


def _mat(k):
    if k not in MAT:
        m = bpy.data.materials.new("lc5_" + k)
        m.diffuse_color = COL[k] + (ALPHA.get(k, 1.0),)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = COL[k] + (1.0,)
        MAT[k] = m
    return MAT[k]


def grey():
    """after the renderer has made everything pale: our own plain colours, and a sky that white lumps show on"""
    for k, m in MAT.items():
        m.diffuse_color = COL[k] + (ALPHA.get(k, 1.0),)
    for m in bpy.data.materials:
        if m.get("plain"):
            m.diffuse_color = tuple(m["plain"])
        if "sky" in m.name.lower():
            m.diffuse_color = (0.42, 0.62, 0.84, 1.0)
    bpy.context.scene.world.color = (0.42, 0.62, 0.84)


def _mesh(name, verts, faces, mt, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(_mat(mt))
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def _ball(name, mt, parent, n=24, k=14):
    v = [(math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n), math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)]
    return _mesh(name, v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)], mt, parent)


def _stick(name, h, r, mt, parent):
    v = [(r * math.cos(q * math.pi / 3), r * math.sin(q * math.pi / 3), z) for z in (0, h) for q in range(6)]
    return _mesh(name, v, [(q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q) for q in range(6)], mt, parent)


def _key(ob, f, loc=None, sc=None, q=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if sc is not None:
        ob.scale = sc
        ob.keyframe_insert("scale", frame=f)
    if q is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = q
        ob.keyframe_insert("rotation_quaternion", frame=f)


def _straight(ob):
    for layer in ob.animation_data.action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def apply(data, rigs):
    c, fr = data["cloud5"], data["cloud5"]["frames"]
    root = bpy.data.objects.new("lc5_top", None)                 # the hilltop is 0
    bpy.context.scene.collection.objects.link(root)
    root.location = (*L.TOP, L.TOP_Z)
    a = math.radians(c["az"])
    turned = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))      # noqa: E731
    keyed = []
    if fr and "small" in fr[0]:
        from mathutils import Quaternion, Vector
        e = CM.little(root, eye_holes=any(f["small"]["w"][-1] > 0 for f in fr))
        dots = [_ball("lc5_dot", "dot", root, 12, 8) for _ in (0, 1)]
        keyed += [e] + dots
        base, *more = [np.array([v.co for v in kb.data]) for kb in e.data.shape_keys.key_blocks]      # normal, then CM.KEYS
        last = was = None
        for i, f in enumerate(fr):
            f = f["small"]
            q = Quaternion(f["q"])
            if last and last.dot(q) < 0:
                q.negate()
            last = q
            _key(e, i + 1, f["at"], f["sc"], q)
            if f["w"] != was or i == len(fr) - 1 or fr[i + 1]["small"]["w"] != f["w"]:
                CM.pose(e, i + 1, dict(zip(CM.KEYS, f["w"])))
            was = f["w"]
            P = (base + sum(w * (m - base) for w, m in zip(f["w"], more) if w)) if any(f["w"]) else base
            sc, (ls, lu) = f["sc"], f["look"]
            z0, z1 = P[:, 2].min(), P[:, 2].max()
            wd = np.ptp(P[:, 0])
            for sd, o in zip((-1, 1), dots):                     # round dots on its front, not stretched with it
                px, pz = (0.13 * sd - 0.057 * ls) * wd, z0 + (0.46 + 0.085 * lu) * (z1 - z0)
                near = np.hypot(P[:, 0] - px, P[:, 2] - pz) < 0.16
                fy = P[near, 1].max() if near.any() else P[:, 1].max()
                _key(o, i + 1, q @ Vector((px * sc[0], fy * sc[1], pz * sc[2])) + Vector(f["at"]), (0.13, 0.07, 0.02 + 0.15 * f["lid"]) if f["lid"] > 0.01 else (0.001,) * 3, q)
    if fr and "big" in fr[0]:
        e = bpy.data.objects.new("lc5_big", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = root
        e.rotation_euler = (0, 0, a)
        for o in CM.big(e):
            o.location = (-CS.LOW[0], -CS.LOW[1], 0) if c["bump"] else (0, 0, 0)      # shots 18 and 21: the low lobe hangs over the little one
        for i, f in enumerate(fr):
            _key(e, i + 1, f["big"])
        keyed.append(e)
    pool = {}
    for i, f in enumerate(fr):                                     # breaths, bits of fluff, drops: as many balls as are ever seen at once
        n = {}
        for mt, x, y, z, r in f["puffs"]:
            k = n[mt] = n.get(mt, 0) + 1
            if (mt, k) not in pool:
                o = pool[mt, k] = _ball("lc5_puff_" + mt, mt, root, 14, 8)
                _key(o, 1, (0, 0, -40), (0.001,) * 3)
                if i > 0:
                    _key(o, i, (0, 0, -40), (0.001,) * 3)          # still away in the frame before
                keyed.append(o)
            _key(pool[mt, k], i + 1, (x, y, z), (max(r, 0.001),) * 3)
        for (mt, k), o in pool.items():
            if k > n.get(mt, 0):
                _key(o, i + 1, (0, 0, -40), (0.001,) * 3)
    if c.get("rain"):
        r_, (mx, my), top = random.Random(3), c["rain"]["at"], c["rain"]["top"]
        for k in range(44):                                          # a half ring as wide as her ears: beside and behind her, none before her face
            b = math.radians(2 + 176 * (k % 26) / 25)
            rr = 1.4 if k % 2 else 1.25
            dx, dy = turned(-rr * math.cos(b), -1.1 * rr * math.sin(b))
            o = _stick("lc5_rain", 0.6, 0.035, "rain", root)
            keyed.append(o)
            low, ph, rank = L.ground(mx + dx, my + dy), r_.random(), r_.random()
            for i, f in enumerate(fr):
                u = (i / data["fps"] * 2.6 + ph) % 1.0
                on = f["rain"] > rank * 0.98
                _key(o, i + 1, (mx + dx, my + dy, top - 0.4 - u * (top - 0.4 - low)) if on else (0, 0, -40), (1, 1, 1 if on else 0.001))
    if fr and "peep" in fr[0]:
        ob = [_ball("lc5_plug", "cloud", root, 24, 14) for _ in (0, 1)]                   # the eye holes are shut till he peeps out: his own eyes show in them
        from mathutils import Quaternion, Vector
        front = [CS.shape(np.array([v / np.linalg.norm(v)]), "cover")[0] for v in (np.array([x, 1.35, z - 2.4]) for x, z in CS.EYES)]
        for i, f in enumerate(fr):
            q, op = Quaternion(f["peep"][2]), f["peep"][3] if f["small"]["w"][-1] > 0.5 else 1.0      # (no cover: no plugs)
            for o, at, p in zip(ob, f["peep"][:2], front):
                _key(o, i + 1, Vector(at) + q @ Vector((0, p[1] - 0.05, 0)), tuple(max(0.001, r * (1 - op)) for r in (0.44, 0.14, 0.44)), q)
        keyed += ob
    if fr and "shade" in fr[0]:
        o = _mesh("lc5_shade", [(math.cos(q * math.pi / 16), math.sin(q * math.pi / 16), 0.05) for q in range(32)], [tuple(range(32))], "shade", root)
        for i, f in enumerate(fr):
            _key(o, i + 1, f["shade"][:3], (f["shade"][3], f["shade"][3] * 0.7, 1))
        keyed.append(o)
    for o in keyed:
        if o.animation_data:
            _straight(o)
    for n in c.get("tulips", []):
        dx, dy, h = ((-0.9, 0.1, 2.3), (0.0, -0.3, 2.6), (0.8, 0.2, 2.2))[n]
        x, y = L.TULIPS[0] + dx, L.TULIPS[1] + dy
        z = L.ground(x, y)
        o = _stick("lc5_stem", h - 0.4, 0.07, "stem", root)
        o.location = (x, y, z)
        o = _ball("lc5_tulip", "tulip", root)
        o.location, o.scale = (x, y, z + h - 0.35), (0.31, 0.31, 0.4)
    if c.get("bow"):
        R, w, n, z0 = L.BOW["r"], L.BOW["w"], 60, -L.TOP_Z - 0.3
        v = [(L.BOW["x"] - rr * math.cos(math.pi * q / n), L.BOW["y"], z0 + L.BOW["up"] * rr * math.sin(math.pi * q / n)) for rr in (R - w, R) for q in range(n + 1)]
        _mesh("lc5_bow", v, [(q, q + 1, n + 2 + q, n + 1 + q) for q in range(n)], "bow", root, smooth=False)
    if c.get("deep"):
        v = [(*turned(-s, -60.0), z) for s, z in ((-200, -200), (200, -200), (200, 200), (-200, 200))]
        _mesh("lc5_deep", v, [(0, 1, 2, 3)], "deep", root, smooth=False)
    for o in bpy.data.objects:                                       # the set's own clouds: away while ours are looked at
        if o.name.startswith(("kid_cloudpuff", "kid_cloudbank")):
            o.hide_render = True
            for ch in o.children_recursive:
                ch.hide_render = True
