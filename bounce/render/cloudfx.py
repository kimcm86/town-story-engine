"""FILM 5 "Pipo's Tiny Puff": draws what moves/cloudplay.py put into the bake (data["cloud5"]). Runs inside Blender.

STAND-INS for the grey film: round lumps for the clouds, two dots for the little cloud's eyes (no face, no colour yet), balls for the breaths,
sticks for the rain, a half ring for the rainbow. The real little cloud comes from branch little_cloud_props: it needs the same numbers a frame
("small": place, turn (quaternion), width, height, depth, how much a beard, look right, look up, lids)."""
import math
import os
import random
import sys

import bpy

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(B, "scenes"))
import little_cloud_layout as L  # noqa: E402

COL = dict(cloud=(1.0, 1.0, 1.0), big=(0.88, 0.91, 0.96), breath=(1.0, 1.0, 1.0), rain=(0.35, 0.52, 0.80), bow=(0.80, 0.62, 0.72), deep=(0.07, 0.20, 0.55),
           tulip=(0.85, 0.45, 0.55), stem=(0.45, 0.62, 0.45), dot=(0.10, 0.12, 0.18), white=(0.97, 0.97, 0.95), shade=(0.15, 0.22, 0.20), drop=(0.35, 0.52, 0.80), petal=(0.85, 0.45, 0.55))
ALPHA = dict(breath=0.42, shade=0.35)
# lumps (x, y ahead, z, radius) of a cloud 2.8 wide, 1.9 high; the same six as a beard: a wide top, one round end
SMALL = [(0, 0, 0.10, 0.85), (-0.72, 0.05, -0.25, 0.68), (0.72, 0.05, -0.25, 0.68), (-0.35, 0.35, -0.35, 0.60), (0.38, 0.35, -0.35, 0.60), (0, -0.4, -0.2, 0.70)]
BEARD = [(0, 0.05, 0.08, 0.86), (-0.80, -0.05, 0.26, 0.60), (0.80, -0.05, 0.26, 0.60), (-0.42, 0.10, -0.08, 0.60), (0.42, 0.10, -0.08, 0.60), (0, 0.10, -0.42, 0.55)]
BIG = [(-5.2, 0, 1.7, 1.7), (-3.0, 0.6, 2.4, 2.4), (0.0, 0, 2.9, 2.9), (3.1, 0.5, 2.3, 2.3), (5.3, 0, 1.6, 1.6), (-1.6, -0.8, 4.2, 2.4), (1.8, -0.8, 4.3, 2.3)]
BUMP = [(0, 0, 1.5, 1.5), (-2.3, 0, 3.0, 2.0), (2.3, 0, 3.1, 2.0), (0, -0.5, 3.6, 2.6)]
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
        e = bpy.data.objects.new("lc5_small", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = root
        lumps = [_ball("lc5_lump", "cloud", e) for _ in SMALL]
        dots = [_ball("lc5_dot", "dot", root, 12, 8) for _ in (0, 1)]
        keyed += [e] + lumps + dots
        last = None
        from mathutils import Quaternion, Vector
        for i, f in enumerate(fr):
            x, y, z, qw, qx, qy, qz, w, h, d, bd, ls, lu, lid = f["small"]
            q = Quaternion((qw, qx, qy, qz))
            if last and last.dot(q) < 0:
                q.negate()
            last = q
            k = (w / 2.8, d / 2.8, h / 1.9)
            _key(e, i + 1, (x, y, z), k, q)
            if i == 0 or fr[i - 1]["small"][10] != bd:
                for o, p0, p1 in zip(lumps, SMALL, BEARD):
                    v = [m + (n - m) * bd for m, n in zip(p0, p1)]
                    _key(o, i + 1, v[:3], (v[3],) * 3)
            big_ = min(k[0], 1.25)
            for sd, o in zip((-1, 1), dots):                     # round dots, not stretched with the cloud, on its front
                px, pz = (0.36 * sd - 0.16 * ls) * k[0], (0.02 + 0.16 * lu) * k[2]
                fy = max((n * k[1] + r * k[1] * math.sqrt(max(0.0, 1 - ((px / k[0] - m) / r) ** 2 - ((pz / k[2] - o_) / r) ** 2)) for m, n, o_, r in
                          ([[s0 + (s1 - s0) * bd for s0, s1 in zip(p0, p1)] for p0, p1 in zip(SMALL, BEARD)]) if ((px / k[0] - m) / r) ** 2 + ((pz / k[2] - o_) / r) ** 2 < 1), default=0.8 * k[1])
                v = q @ Vector((px, fy, pz)) + Vector((x, y, z))
                _key(o, i + 1, v, (0.13 * big_, 0.07, (0.02 + 0.15 * lid) * big_) if lid > 0.01 else (0.001,) * 3, q)
    if fr and "big" in fr[0]:
        e = bpy.data.objects.new("lc5_big", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = root
        e.rotation_euler = (0, 0, a)
        for x, y, z, r in (BUMP if c["bump"] else BIG):
            o = _ball("lc5_bigball", "big", e, 32, 20)
            o.location, o.scale = (x, y, z), (r,) * 3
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
        ob = [(_ball("lc5_eye", "white", root, 16, 10), _ball("lc5_pupil", "dot", root, 12, 8)) for _ in (0, 1)]
        from mathutils import Quaternion, Vector
        for i, f in enumerate(fr):
            q, op, rt = Quaternion(f["peep"][2]), f["peep"][3], f["peep"][4]
            for (w, p), at in zip(ob, f["peep"][:2]):
                _key(w, i + 1, at, (0.36 * min(1, 9 * op) + 0.001, 0.16 * min(1, 9 * op) + 0.001, max(0.001, 0.42 * op)), q)
                _key(p, i + 1, Vector(at) + q @ Vector((-0.16 * rt, 0.12, 0)), (0.19 * min(1, 9 * op) + 0.001, 0.08 * min(1, 9 * op) + 0.001, max(0.001, 0.24 * op)), q)
        keyed += [o for t in ob for o in t]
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
