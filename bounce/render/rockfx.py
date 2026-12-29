"""FILM 4 "The Walking Rock" (2026-12-26): draws what moves/rockplay.py put into the bake (data["rock4"]). Runs inside Blender.

    apply(data, rigs)     called once by blender_render.py after the friends are keyed, only when the bake has "rock4"
keys Duru's own joints (Shell, Tail, feet), builds the earth cover from cover.npz (six clumps, three plug pieces, the thin crust with grass),
the drum, the small see-through puffs of earth and the grass that swings on his back.
"""
import math
import os
import random

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIZE = 0.97
COVER = {}                                     # friend -> {piece: empty}
DRUM = [None]


def _model(avatar, name):
    alt = os.environ.get("KIDS_AVATARS")
    for d in ([alt] if alt else []) + [os.path.join(ROOT, "assets", "avatars_film4")]:
        fn = os.path.join(d, avatar, name)
        if os.path.exists(fn):
            return fn
    raise FileNotFoundError("%s of %s: set KIDS_AVATARS or keep it in assets/avatars_film4" % (name, avatar))


def _straight(ob):
    for layer in ob.animation_data.action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"


def _way(ob, vals):
    """key place, turn and size on every frame"""
    ob.rotation_mode = "QUATERNION"
    last = None
    for i, (l_, q, sc) in enumerate(vals):
        if last and sum(a * b for a, b in zip(last, q)) < 0:
            q = [-a for a in q]
        last = q
        ob.location, ob.rotation_quaternion, ob.scale = l_, q, sc
        for dp in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(dp, frame=i + 1)
    _straight(ob)


def _shape(ob, name, co, vals):
    """a second shape of the mesh, keyed"""
    ob.shape_key_add(name="Basis", from_mix=False)
    k = ob.shape_key_add(name=name, from_mix=False)
    k.data.foreach_set("co", np.asarray(co, float).ravel())
    k.slider_min, k.slider_max = -1.0, 1.0
    for i, v in enumerate(vals):
        k.value = v
        k.keyframe_insert("value", frame=i + 1)


def _cover(who, avatar, rig, frames):
    d = np.load(_model(avatar, "cover.npz"))
    like = bpy.data.objects[who + "_shell"].data.materials[0]
    moved = bool(frames[0].get("pieces"))       # line 15 on: every piece has its own way (else all hang on the shell)
    for nm in sorted({k.split(".")[0] for k in d.files}):
        e = bpy.data.objects.new("%s_cover_%s" % (who, nm), None)
        rig["collection"].objects.link(e)
        if moved and nm != "crust":
            _way(e, [(p, q, [SIZE * v for v in sc]) for p, q, sc in (fr["pieces"][nm] for fr in frames)])
        else:
            e.parent = rig["joints"]["Shell"]
        COVER.setdefault(who, {})[nm] = e
        for t, v, f, c in (("earth", ".v", ".f", ".c"), ("grass", ".gv", ".gf", ".gc")):
            if not len(d[nm + v]):
                continue
            me = bpy.data.meshes.new("%s_%s_%s" % (who, nm, t))
            me.from_pydata(d[nm + v].tolist(), [], [[i for i in p if i >= 0] for p in d[nm + f].tolist()])
            a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", np.concatenate([d[nm + c], np.ones((len(d[nm + c]), 1))], 1).ravel())
            q = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
            q.data.foreach_set("vector", d[nm + v].astype(float).ravel())
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.materials.append(like)
            if t == "earth":
                me.normals_split_custom_set_from_vertices(d[nm + ".n"].tolist())
            o = bpy.data.objects.new(me.name, me)
            rig["collection"].objects.link(o)
            o.parent = e
            if t == "earth" and nm == "crust" and "crust" in frames[0]:
                _shape(o, "gone", d["crust.g"], [fr["crust"] for fr in frames])
            if t == "grass" and "sway" in frames[0]:
                g = d[nm + v].astype(float).copy()
                h = np.clip(g[:, 2] - np.repeat(g[::10, 2], 10)[:len(g)], 0, None)
                g[:, 1] += 0.9 * h ** 1.3
                g[:, 0] += 0.35 * h ** 1.3
                _shape(o, "sway", g, [max(-1, min(1, fr.get("sway_plug", fr["sway"]) if "plug" in nm else fr["sway"])) for fr in frames])


def _joints(who, joints, frames):
    for x in joints.values():
        x.animation_data_clear()
        x.rotation_mode = "QUATERNION"
    last = {}
    for i, fr in enumerate(frames):
        for pn, (p, q, sc) in fr["rock"][who].items():
            o = last.get(pn)
            if o and sum(a * b for a, b in zip(o, q)) < 0:
                q = [-a for a in q]
            last[pn] = q
            x = joints[pn]
            x.location, x.rotation_quaternion, x.scale = p, q, (sc,) * 3
            for dp in ("location", "rotation_quaternion", "scale"):
                x.keyframe_insert(dp, frame=i + 1)
    for x in joints.values():
        _straight(x)


def _puffs(puffs):
    """small soft puffs of earth, low and quick"""
    import kidfx
    m = kidfx._water("earth_puff", "#d8c6a4", 0.38, emit=0.2, rough=1.0)      # see-through: a haze of dust, no balls
    m["no_haze"] = True
    for p in puffs:
        r = random.Random(p["f"] * 31 + int(p["pos"][0] * 100))
        n, dur = p["n"] * 2, 11
        for i in range(n):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
            o = bpy.context.object
            o.name = "earth_puff"
            bpy.ops.object.shade_smooth()
            o.data.materials.append(m)
            o.visible_shadow = False
            a = 2 * math.pi * i / n + r.uniform(-0.35, 0.35)
            z, far, up = r.uniform(0.7, 1.15), r.uniform(0.75, 1.2), r.uniform(0.15, 0.5)
            for f, u in [(p["f"] - 1, 0.0)] + [(p["f"] + k, (k + 1) / (dur + 1)) for k in range(dur + 1)]:
                g = 1 - (1 - u) ** 2.2
                d = 0.20 + (0.4 + 0.6 * (i % 2)) * 3.2 * p["size"] * g * far
                o.location = (p["pos"][0] + math.cos(a) * d, p["pos"][1] + math.sin(a) * d, p["pos"][2] + p["size"] * (0.5 + 2.2 * up * g))
                q = 1.35 * p["size"] * z * min(1.0, u / 0.18) * (1.0 if u < 0.4 else max(0.0, 1 - (u - 0.4) / 0.6) ** 1.2)
                o.scale = (max(q, 0.0005), max(q, 0.0005), max(0.75 * q, 0.0005))
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("scale", frame=f)
            _straight(o)


def apply(data, rigs):
    frames = data["frames"]
    for who, covered in data["rock4"].items():
        if covered:
            _cover(who, data["actors"][who], rigs[who], frames)
        _joints(who, rigs[who]["joints"], frames)
    if frames and "drum" in frames[0]:
        import proplib
        DRUM[0] = proplib.build("toy_drum")
        _way(DRUM[0], [(p, q, [SIZE * v for v in sc]) for p, q, sc in (fr["drum"] for fr in frames)])
    if data.get("puffs"):
        _puffs(data["puffs"])
