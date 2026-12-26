# exec'd inside blender_render.py after the friends are keyed: the film-4 Duru's joints, his cover in six clumps
import numpy as np
from mathutils import Matrix

COVER = {}
for _who, _covered in data["rock4"].items():
    _j = rigs[_who]["joints"]
    if _covered:
        _d = np.load(os.path.join(os.environ["KIDS_AVATARS"], "duru_rock", "cover.npz"))
        _like = bpy.data.objects[_who + "_shell"].data.materials[0]
        for _nm in sorted({k.split(".")[0] for k in _d.files}):
            _e = bpy.data.objects.new("%s_cover_%s" % (_who, _nm), None)      # every clump hangs on its own empty (the slide of line 16 will move these)
            rigs[_who]["collection"].objects.link(_e)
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
    for _t in data.get("tiles") or []:
        for _nm, _e in COVER.get(_who, {}).items():
            _e.location = (0, 0, 0)
            if _t["id"] == "apart":
                _e.location = ((-1 if "left" in _nm else 1) * 0.75, {"front": 0.55, "side": 0, "back": -0.55}[_nm.split("_")[1]], 0)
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
        for _layer in _x.animation_data.action.layers:
            for _st in _layer.strips:
                for _bag in _st.channelbags:
                    for _fc in _bag.fcurves:
                        for _kp in _fc.keyframe_points:
                            _kp.interpolation = "LINEAR"
