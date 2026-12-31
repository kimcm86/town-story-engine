"""FILM 5 "Pipo's Tiny Puff": draws what moves/cloudplay.py put into the bake (data["cloud5"]). Runs inside Blender.

The clouds are the real plain shapes (cloudmesh.py, cloudshape.py). STAND-INS still: two dots for the little cloud's eyes (no face, no colour yet),
balls for the breaths, sticks for the rain, a half ring for the rainbow."""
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
           tulip=(0.85, 0.45, 0.55), stem=(0.45, 0.62, 0.45), dot=(0.10, 0.12, 0.18), white=(0.97, 0.97, 0.95), shade=(0.15, 0.22, 0.20), drop=(0.35, 0.52, 0.80), petal=(0.85, 0.45, 0.55),
           puff=(1.0, 1.0, 1.0), breath2=(1.0, 1.0, 1.0), breath3=(1.0, 1.0, 1.0), breath4=(1.0, 1.0, 1.0))
# THE CLOUDS' FACES IN THIS FILE ARE STAND-INS for the grey film only. The real face (colour film) is cloudmesh.face(), final since 29 Dec (kind 2). The stand-ins are in this table and in _smile(), _big_face().
# parts of the cloud's width (x) and height (z): eyes apart, eyes high, how far a look moves them, mouth under the eyes; then studs: eye (wide, high), smile (wide)
FACE = dict(x=0.12, z=0.57, look=(0.05, 0.03), mouth=0.17, eye=(0.12, 0.17), smile=0.42, shut=0.32, big=dict(x=0.12, z=0.56, mouth=0.15, eye=0.13, smile=0.13))
ALPHA = dict(breath=0.42, breath2=0.33, breath3=0.23, breath4=0.13, shade=0.35)      # in the grey film
SOFT = dict(puff=(0.88, 1.0), breath=(0.50, 0.9), breath2=(0.40, 0.9), breath3=(0.28, 0.9), breath4=(0.16, 0.9))      # in colour: how thick in the middle, how much of the ball its soft rim is
GREY = "--grey" in sys.argv         # the grey film keeps the stand-in faces (its renderer shows no drawn surface)
WIDE = 1.45                     # in colour a breath's ball is drawn so much wider: its outer part is hardly seen
TULIP = 0.77                    # the real tulips (cloudbits, 2.3 to 2.6 high) at the height of the approved grey film: 1.8 to 2.0
MAT = {}


def _mat(k):
    if k not in MAT:
        m = bpy.data.materials.new("lc5_" + k)
        m.diffuse_color = COL[k] + (ALPHA.get(k, 1.0),)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = COL[k] + (1.0,)
        if k in SOFT:                                      # a bit of cloud, not a bead: see-through toward its rim, its shaded side pale
            nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
            full, rim = SOFT[k]
            lw, mr = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
            lw.inputs["Blend"].default_value = 0.5         # "Facing" = 1 - cosine: 0 in the middle, 1 at the rim
            mr.interpolation_type = "SMOOTHSTEP"
            for n, v in (("From Min", 1.0 - rim), ("From Max", 0.78 if k == "puff" else 1.0), ("To Min", full), ("To Max", 0.0)):
                mr.inputs[n].default_value = v
            nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
            if k != "puff":                                # the friends' breath is air, not balls: no light and shade on it, and it melts away toward the rim: (1 - r2)^2
                inv, pw, mu = [nt.nodes.new("ShaderNodeMath") for _ in range(3)]
                inv.operation, pw.operation, mu.operation = "SUBTRACT", "POWER", "MULTIPLY"
                inv.inputs[0].default_value, pw.inputs[1].default_value, mu.inputs[1].default_value = 1.0, 4.0, min(1.0, 1.35 * full)
                nt.links.new(lw.outputs["Facing"], inv.inputs[1])
                nt.links.new(inv.outputs[0], pw.inputs[0])
                nt.links.new(pw.outputs[0], mu.inputs[0])
                nt.links.new(mu.outputs[0], b.inputs["Alpha"])
                b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            b.inputs["Roughness"].default_value = 1.0
            b.inputs["Specular IOR Level"].default_value = 0.0
            b.inputs["Emission Color"].default_value = (0.30, 0.48, 1.0, 1.0) if k == "puff" else (0.93, 0.96, 1.0, 1.0)      # (the puff in shadow: lavender like the cloud's underside, not grey)
            b.inputs["Emission Strength"].default_value = 0.28 if k == "puff" else 1.0
            m.surface_render_method = "BLENDED"
            m.use_backface_culling = True                  # its far side does not shine through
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


def _smile(name, parent, flip=False, n=14):
    """a bent line 1 wide, 0.32 deep: a smile, or (flip) a happily closed eye"""
    v, r = [], 0.075
    for i in range(n + 1):
        a = math.pi * i / n
        x, z = -0.5 * math.cos(a), 0.32 * math.sin(a) * (1 if flip else -1)
        for k in range(6):
            b = k * math.pi / 3
            v.append((x + r * math.cos(b) * math.cos(a), r * 0.6 * math.sin(b), z + r * math.cos(b) * math.sin(a) * (1 if flip else -1)))
    return _mesh(name, v, [(i * 6 + k, i * 6 + (k + 1) % 6, i * 6 + 6 + (k + 1) % 6, i * 6 + 6 + k) for i in range(n) for k in range(6)], "dot", parent)


def _front(P, x, z, r=0.16):
    """how far ahead the cloud's skin is at (x, z)"""
    near = np.hypot(P[:, 0] - x, P[:, 2] - z) < r
    return P[near, 1].max() if near.any() else P[:, 1].max()


def _big_face(o):
    """a big cloud sleeps with a smile: the little one's family"""
    P, g = np.array([v.co for v in o.data.vertices]), FACE["big"]
    lo, hi = P.min(0), P.max(0)
    w, h, cx = hi[0] - lo[0], hi[2] - lo[2], (lo[0] + hi[0]) / 2
    for x, z, s in ((-g["x"], g["z"], g["eye"]), (g["x"], g["z"], g["eye"]), (0, g["z"] - g["mouth"], g["smile"])):
        e = _smile("lc5_bigface", o)
        px, pz = cx + x * w, lo[2] + z * h
        e.location, e.scale = (px, _front(P, px, pz, 0.25) + 0.05, pz), (s * w,) * 3


def _stick(name, h, r, mt, parent):
    v = [(r * math.cos(q * math.pi / 3), r * math.sin(q * math.pi / 3), z) for z in (0, h) for q in range(6)]
    return _mesh(name, v, [(q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q) for q in range(6)], mt, parent)


def _drop(parent):
    """colour: a rain drop as long as the grey film's stick (0.6), slim, round below and pointed above, clear blue and light"""
    o = _ball("lc5_rain", "rain", parent, 12, 10)
    for v in o.data.vertices:
        u = 0.5 + 0.5 * v.co.z                                       # 0 below .. 1 above
        k = 0.062 * (1.0 - 0.75 * u * u)
        v.co = (v.co.x * k, v.co.y * k, 0.6 * u)
    b = _mat("rain").node_tree.nodes["Principled BSDF"]
    for n, c in (("Base Color", (0.30, 0.62, 0.98, 1.0)), ("Emission Color", (0.30, 0.62, 0.98, 1.0)), ("Emission Strength", 0.45)):
        b.inputs[n].default_value = c
    o.visible_shadow = False
    return o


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
    if "eye_z" in c:                                             # this shot's own height of the eye holes
        CS.EYES = tuple((x, c["eye_z"]) for x, _ in CS.EYES)
    root = bpy.data.objects.new("lc5_top", None)                 # the hilltop is 0
    bpy.context.scene.collection.objects.link(root)
    root.location = (*L.TOP, L.TOP_Z)
    a = math.radians(c["az"])
    turned = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))      # noqa: E731
    keyed = []
    if fr and "small" in fr[0]:
        from mathutils import Quaternion, Vector
        e = CM.little(root, eye_holes=False)
        peeps = [f["small"]["w"][-1] > 0.5 and f.get("peep", (0, 0, 0, 0))[3] >= 0.5 for f in fr]      # the same cloud with eye holes takes its place while Pipo peeps out
        h = CM.little(root, "little_cloud_holes") if any(peeps) else None
        dots = [_ball("lc5_dot", "dot", root, 12, 8) for _ in (0, 1)]
        shut, mouth = [_smile("lc5_shut", root, flip=True) for _ in (0, 1)], _smile("lc5_mouth", root)
        keyed += [e, mouth] + dots + shut + ([h] if h else [])
        base, *more = [np.array([v.co for v in kb.data]) for kb in e.data.shape_keys.key_blocks]      # normal, then CM.KEYS
        last = was = None
        for i, f in enumerate(fr):
            f = f["small"]
            q = Quaternion(f["q"])
            if last and last.dot(q) < 0:
                q.negate()
            last = q
            for o in (e, h):
                if o:
                    _key(o, i + 1, f["at"], f["sc"] if peeps[i] == (o is h) else (0.001,) * 3, q)
            if f["w"] != was or i == len(fr) - 1 or fr[i + 1]["small"]["w"] != f["w"]:
                for o in (e, h):
                    if o:
                        CM.pose(o, i + 1, dict(zip(CM.KEYS, f["w"])))
            was = f["w"]
            P = (base + sum(w * (m - base) for w, m in zip(f["w"], more) if w)) if any(f["w"]) else base
            sc, (ls, lu) = f["sc"], f["look"]
            z0, z1 = P[:, 2].min(), P[:, 2].max()
            wd = np.ptp(P[:, 0])
            put = lambda x, z, more: q @ Vector((x * sc[0], (_front(P, x, z) + more) * sc[1], z * sc[2])) + Vector(f["at"])      # noqa: E731
            none, open_ = (0.001,) * 3, f["lid"] >= 0.3
            if not GREY:                                       # the colour film: the real face, drawn in the cloud's own surface (cloudmesh.py)
                for o in (e, h):
                    if o:
                        CM.face(o, i + 1, look=(-ls, lu), lid=1.0 if open_ else 0.0, oh=f.get("oh", 0.0), on=f["lid"] > 0.01 and f["w"][-1] < 0.5)
                for o in dots + shut + [mouth]:
                    _key(o, i + 1, f["at"], none, q)
                continue
            ez = z0 + (FACE["z"] + FACE["look"][1] * lu) * (z1 - z0)
            for sd, o, c_ in zip((-1, 1), dots, shut):          # round dots on its front, not stretched with it; closed: two happy lines
                x = (FACE["x"] * sd - FACE["look"][0] * ls) * wd
                _key(o, i + 1, put(x, ez, 0), (FACE["eye"][0], 0.07, 0.02 + FACE["eye"][1] * f["lid"]) if open_ else none, q)
                _key(c_, i + 1, put(x, ez, 0.03), (FACE["shut"],) * 3 if 0.01 < f["lid"] < 0.3 else none, q)
            x, z = -FACE["look"][0] * ls * wd, ez - FACE["mouth"] * (z1 - z0)
            _key(mouth, i + 1, put(x, z, 0.03), (FACE["smile"],) * 3 if f["lid"] > 0.01 and f["w"][-1] < 0.5 else none, q)
    if fr and "big" in fr[0]:
        e = bpy.data.objects.new("lc5_big", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = root
        e.rotation_euler = (0, 0, a)
        for o in CM.big(e, faces=not GREY):
            if GREY:
                _big_face(o)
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
                o = pool[mt, k] = _drop(root) if mt == "drop" and not GREY else _ball("lc5_puff_" + mt, mt, root, *((24, 14) if mt in SOFT else (14, 8)))
                o.visible_shadow = mt not in SOFT
                _key(o, 1, (0, 0, -40), (0.001,) * 3)
                if i > 0:
                    _key(o, i, (0, 0, -40), (0.001,) * 3)          # still away in the frame before
                keyed.append(o)
            _key(pool[mt, k], i + 1, (x, y, z), (1.0,) * 3 if mt == "drop" and not GREY else (max(r * (WIDE if mt.startswith("breath") and not GREY else 1.0), 0.001),) * 3)
        for (mt, k), o in pool.items():
            if k > n.get(mt, 0):
                _key(o, i + 1, (0, 0, -40), (0.001,) * 3)
    if c.get("rain"):
        r_, (mx, my), top = random.Random(3), c["rain"]["at"], c["rain"]["top"]
        for k in range(44):                                          # a half ring as wide as her ears: beside and behind her, none before her face
            b = math.radians(2 + 176 * (k % 26) / 25)
            rr = 1.4 if k % 2 else 1.25
            dx, dy = turned(-rr * math.cos(b), -1.1 * rr * math.sin(b))
            o = _stick("lc5_rain", 0.6, 0.035, "rain", root) if GREY else _drop(root)
            keyed.append(o)
            low, ph, rank = L.ground(mx + dx, my + dy), r_.random(), r_.random()
            for i, f in enumerate(fr):
                u = (i / data["fps"] * 2.6 + ph) % 1.0
                on = f["rain"] > rank * 0.98
                _key(o, i + 1, (mx + dx, my + dy, top - 0.4 - u * (top - 0.4 - low)) if on else (0, 0, -40), (1, 1, 1 if on else 0.001))
    if fr and "shade" in fr[0]:
        o = _mesh("lc5_shade", [(math.cos(q * math.pi / 16), math.sin(q * math.pi / 16), 0.05) for q in range(32)], [tuple(range(32))], "shade", root)
        for i, f in enumerate(fr):
            _key(o, i + 1, f["shade"][:3], (f["shade"][3], f["shade"][3] * 0.7, 1))
        keyed.append(o)
    for o in keyed:
        if o.animation_data:
            _straight(o)
    if c.get("tulips") and not GREY:                                 # colour: the real tulips, as high as the stand-ins: below Pipo's chin
        import cloudbits
        got = cloudbits.tulips(root, L.TULIPS, L.ground, c["tulips"])
        for o in got["tulips"]:
            o.scale = (TULIP,) * 3
        for i, f in enumerate(fr) if fr and "petal" in fr[0] else ():
            cloudbits.petal(got, i + 1, f["petal"])
    for n in c.get("tulips", []) if GREY else ():
        dx, dy, h = ((-0.9, 0.1, 1.8), (0.0, -0.3, 1.95), (0.8, 0.2, 1.7))[n]         # below Pipo's chin
        x, y = L.TULIPS[0] + dx, L.TULIPS[1] + dy
        z = L.ground(x, y)
        o = _stick("lc5_stem", h - 0.4, 0.07, "stem", root)
        o.location = (x, y, z)
        o = _ball("lc5_tulip", "tulip", root)
        o.location, o.scale = (x, y, z + h - 0.35), (0.31, 0.31, 0.4)
    if c.get("bow"):
        R, w, n, z0 = L.BOW["r"], L.BOW["w"], 60, -L.TOP_Z - 0.3
        if not GREY:                                                 # colour: the soft, wide rainbow in our set's colours (cloudbits.py)
            import cloudbits
            cloudbits.rainbow(root, L.BOW["x"], L.BOW["y"], R, w, L.BOW["up"], z0)
        else:
            v = [(L.BOW["x"] - rr * math.cos(math.pi * q / n), L.BOW["y"], z0 + L.BOW["up"] * rr * math.sin(math.pi * q / n)) for rr in (R - w, R) for q in range(n + 1)]
            _mesh("lc5_bow", v, [(q, q + 1, n + 2 + q, n + 1 + q) for q in range(n)], "bow", root, smooth=False)
    if c.get("sky"):                                                 # high up: the same day sky as in the other shots and nothing else
        ours = {root, *root.children_recursive}
        for o in bpy.data.objects:
            if o not in ours and o.type not in ("LIGHT", "CAMERA"):
                o.hide_render = True
        if not GREY and os.environ.get("LC_SKY", "1") != "0":        # S18, S21: a clearer, deeper blue behind the white cloud and puff
            import cloudbits
            cloudbits.day_sky(root)
    for o in bpy.data.objects:                                       # the set's own clouds: away while ours are looked at
        if o.name.startswith(("kid_cloudpuff", "kid_cloudbank")):
            o.hide_render = True
            for ch in o.children_recursive:
                ch.hide_render = True
