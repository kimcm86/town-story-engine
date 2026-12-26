# exec'd inside blender_render.py after the friends are keyed: the film-4 Duru's joints, his cover (six clumps, three plug pieces,
# the crust), the drum, small earth puffs, the grass that swings
import numpy as np
from mathutils import Matrix

COVER, DRUM = {}, None
_moved = bool(frames and frames[0].get("pieces"))               # line 15 on: every piece has its own way (else all hang on the shell)


def _straight(ob):
    for _layer in ob.animation_data.action.layers:
        for _st in _layer.strips:
            for _bag in _st.channelbags:
                for _fc in _bag.fcurves:
                    for _kp in _fc.keyframe_points:
                        _kp.interpolation = "LINEAR"


def _way(ob, vals):
    """key place, turn and size on every frame"""
    ob.rotation_mode = "QUATERNION"
    last = None
    for _i, (_l, _q, _sc) in enumerate(vals):
        if last and sum(a * b for a, b in zip(last, _q)) < 0:
            _q = [-a for a in _q]
        last = _q
        ob.location, ob.rotation_quaternion, ob.scale = _l, _q, _sc
        for _dp in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(_dp, frame=_i + 1)
    _straight(ob)


def _shape(ob, name, co, vals):
    """a second shape of the mesh, keyed"""
    ob.shape_key_add(name="Basis", from_mix=False)
    _k = ob.shape_key_add(name=name, from_mix=False)
    _k.data.foreach_set("co", np.asarray(co, float).ravel())
    _k.slider_min, _k.slider_max = -1.0, 1.0
    for _i, _v in enumerate(vals):
        _k.value = _v
        _k.keyframe_insert("value", frame=_i + 1)


for _who, _covered in data["rock4"].items():
    _j = rigs[_who]["joints"]
    if _covered:
        _d = np.load(os.path.join(os.environ["KIDS_AVATARS"], "duru_rock", "cover.npz"))
        _like = bpy.data.objects[_who + "_shell"].data.materials[0]
        for _nm in sorted({k.split(".")[0] for k in _d.files}):
            _e = bpy.data.objects.new("%s_cover_%s" % (_who, _nm), None)      # every clump hangs on its own empty (the slide of line 16 will move these)
            rigs[_who]["collection"].objects.link(_e)
            if _moved and _nm != "crust":
                _way(_e, [(_l, _q, [0.97 * q for q in _sc]) for _l, _q, _sc in (_fr["pieces"][_nm] for _fr in frames)])
            else:
                _e.parent = _j["Shell"]
            COVER.setdefault(_who, {})[_nm] = _e
            for _t, _v, _f, _c in (("earth", ".v", ".f", ".c"), ("grass", ".gv", ".gf", ".gc")):
                if not len(_d[_nm + _v]):
                    continue
                _me = bpy.data.meshes.new("%s_%s_%s" % (_who, _nm, _t))
                _me.from_pydata(_d[_nm + _v].tolist(), [], [[i for i in p if i >= 0] for p in _d[_nm + _f].tolist()])
                _a = _me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
                _a.data.foreach_set("color", np.concatenate([_d[_nm + _c], np.ones((len(_d[_nm + _c]), 1))], 1).ravel())
                _q = _me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
                _q.data.foreach_set("vector", _d[_nm + _v].astype(float).ravel())
                _me.polygons.foreach_set("use_smooth", [True] * len(_me.polygons))
                _me.materials.append(_like)
                if _t == "earth":
                    _me.normals_split_custom_set_from_vertices(_d[_nm + ".n"].tolist())
                _o = bpy.data.objects.new(_me.name, _me)
                rigs[_who]["collection"].objects.link(_o)
                _o.parent = _e
                if _t == "earth" and _nm == "crust" and "crust" in frames[0]:
                    _shape(_o, "gone", _d["crust.g"], [_fr["crust"] for _fr in frames])
                if _t == "grass" and "sway" in frames[0]:
                    _g = _d[_nm + _v].astype(float).copy()
                    _h = np.clip(_g[:, 2] - np.repeat(_g[::10, 2], 10)[:len(_g)], 0, None)
                    _g[:, 1] += 0.9 * _h ** 1.3
                    _g[:, 0] += 0.35 * _h ** 1.3
                    _shape(_o, "sway", _g, [max(-1, min(1, _fr.get("sway_plug", _fr["sway"]) if "plug" in _nm else _fr["sway"])) for _fr in frames])
    for _t in data.get("tiles") or []:
        for _nm, _e in COVER.get(_who, {}).items():
            _e.location = (0, 0, 0)
            if _t["id"] == "apart" and _nm != "crust":
                _e.location = ((-1 if "left" in _nm else 0 if "top" in _nm else 1) * 0.75, 1.3 if "plug" in _nm else {"front": 0.55, "side": 0, "back": -0.55}[_nm.split("_")[1]], 0)
            for _f in (_t["pick"] - 2, _t["pick"] + 1):
                _e.keyframe_insert("location", frame=_f)
    for _x in _j.values():
        _x.animation_data_clear()
        _x.rotation_mode = "QUATERNION"
    _last = {}
    for _i, _fr in enumerate(frames):
        for _pn, (_l, _q, _sc) in _fr["rock"][_who].items():
            _p = _last.get(_pn)
            if _p and sum(a * b for a, b in zip(_p, _q)) < 0:
                _q = [-a for a in _q]
            _last[_pn] = _q
            _x = _j[_pn]
            _x.location, _x.rotation_quaternion, _x.scale = _l, _q, (_sc,) * 3
            for _dp in ("location", "rotation_quaternion", "scale"):
                _x.keyframe_insert(_dp, frame=_i + 1)
    for _x in _j.values():
        _straight(_x)
if frames and "drum" in frames[0]:
    import proplib as _pl
    DRUM = _pl.build("toy_drum")
    _way(DRUM, [(_l, _q, [0.97 * q for q in _sc]) for _l, _q, _sc in (_fr["drum"] for _fr in frames)])
_pm = None
for _p in data.get("puffs") or []:                             # a small soft puff of earth, low and quick
    import random as _rnd
    _r = _rnd.Random(_p["f"] * 31 + int(_p["pos"][0] * 100))
    if _pm is None:
        import kidfx as _kf
        _pm = _kf._water("earth_puff", "#d8c6a4", 0.38, emit=0.2, rough=1.0)      # see-through: a haze of dust, no balls
        _pm["no_haze"] = True
    _n, _dur = _p["n"] * 2, 11
    for _i in range(_n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        _o = bpy.context.object
        _o.name = "earth_puff"
        bpy.ops.object.shade_smooth()
        _o.data.materials.append(_pm)
        _o.visible_shadow = False
        _a = 2 * math.pi * _i / _n + _r.uniform(-0.35, 0.35)
        _z, _far, _up = _r.uniform(0.7, 1.15), _r.uniform(0.75, 1.2), _r.uniform(0.15, 0.5)
        for _f, _u in [(_p["f"] - 1, 0.0)] + [(_p["f"] + k, (k + 1) / (_dur + 1)) for k in range(_dur + 1)]:
            _g = 1 - (1 - _u) ** 2.2
            _d = 0.20 + (0.4 + 0.6 * (_i % 2)) * 3.2 * _p["size"] * _g * _far
            _o.location = (_p["pos"][0] + math.cos(_a) * _d, _p["pos"][1] + math.sin(_a) * _d, _p["pos"][2] + _p["size"] * (0.5 + 2.2 * _up * _g))
            _q = 1.35 * _p["size"] * _z * min(1.0, _u / 0.18) * (1.0 if _u < 0.4 else max(0.0, 1 - (_u - 0.4) / 0.6) ** 1.2)
            _o.scale = (max(_q, 0.0005), max(_q, 0.0005), max(0.75 * _q, 0.0005))
            _o.keyframe_insert("location", frame=_f)
            _o.keyframe_insert("scale", frame=_f)
        _straight(_o)
