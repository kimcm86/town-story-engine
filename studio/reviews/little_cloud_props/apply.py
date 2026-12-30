"""Draws film 5's test clouds and the narrow rain from the bake key "lc" (run inside blender_render.py by hook.py).

data["lc"]["frames"][i] = {"cloud": {"loc", "yaw" (deg), "w": {shape: weight}, "scale"}, "big": [x, y, z of the lowest point], "deep": 4 corners,
                           "rain": {"top": [x, y, z], "yaw", "ground", "head": [z of the crown, half width, half depth], "amount", "t"}}
Everything is plain grey-white: no face, no final colour."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.environ["LC_DIR"], "..", "..", "..", "bounce", "render"))
import cloudmesh as CM  # noqa: E402
import cloudbits as CB  # noqa: E402
sys.path.insert(0, os.path.join(os.environ["LC_DIR"], "..", "..", "..", "bounce", "core"))

_lc = data["lc"]["frames"]
_white, _hole = CM.mats()
_mesh = CM.mesh

# ---- the little cloud: one mesh, a shape key per shape
if any(f.get("cloud") for f in _lc):
    _lit = CM.little()
    for i, f in enumerate(_lc):
        c = f.get("cloud")
        _lit.hide_render = not c
        _lit.keyframe_insert("hide_render", frame=i + 1)
        if c:
            _lit.location = c["loc"]
            _lit.rotation_euler = (math.radians(c.get("tilt", 0.0)), 0, math.radians(c.get("yaw", 0.0)))
            _lit.scale = c.get("scale", (1, 1, 1))
            for dp in ("location", "rotation_euler", "scale"):
                _lit.keyframe_insert(dp, frame=i + 1)
        CM.pose(_lit, i + 1, (c or {}).get("w"))
        _f = (c or {}).get("face")
        CM.face(_lit, i + 1, on=_f is not None, **(_f or {}))

# ---- the family of big clouds: "big" = where their lowest point (the low lobe) is
if any(f.get("big") for f in _lc):
    _bigs = CM.big(faces=any(f.get("big_faces") for f in _lc), kind=data["lc"].get("kind"))
    for i, f in enumerate(_lc):
        for b in _bigs:
            b.hide_render = not f.get("big")
            b.keyframe_insert("hide_render", frame=i + 1)
            if f.get("big"):
                b.location = f["big"]
                b.rotation_euler = (0, 0, math.radians(f.get("big_yaw", 0.0)))
                b.keyframe_insert("location", frame=i + 1)
                b.keyframe_insert("rotation_euler", frame=i + 1)

# ---- a deep plain blue sky behind the high shots ("deep" = corners of a wall), and the set's own clouds away
if any(f.get("deep") for f in _lc):
    _blue = CM._mat("lc_deep", (0.10, 0.30, 0.78), emit=1.0)
    _wall = _mesh("lc_deep", next(f["deep"] for f in _lc if f.get("deep")), [(0, 1, 2, 3)], [_blue])
    for i, f in enumerate(_lc):
        _wall.hide_render = not f.get("deep")
        _wall.keyframe_insert("hide_render", frame=i + 1)
        for o in bpy.data.objects:
            if o.name.startswith(("kid_cloudpuff", "kid_cloudbank")):
                for q in [o] + list(o.children_recursive):
                    q.hide_render = bool(f.get("deep"))
                    q.keyframe_insert("hide_render", frame=i + 1)

# ---- rain no wider than one friend, with tiny splashes (render/cloudbits.py)
if any(f.get("rain") for f in _lc):
    CB.rain(lambda i: _lc[max(0, min(len(_lc) - 1, i))].get("rain"))

# ---- breath: "puffs" = [[x, y, z, radius, strength], ...] soft puffs of air
_np = max(len(f.get("puffs") or []) for f in _lc)
_pool = [CB.puff(name="lc_puff%d" % k) for k in range(_np)]
for i, f in enumerate(_lc):
    pf = f.get("puffs") or []
    for k, o in enumerate(_pool):
        o.hide_render = k >= len(pf)
        o.keyframe_insert("hide_render", frame=i + 1)
        if k < len(pf):
            o.location, o.scale, o.color = pf[k][:3], (pf[k][3],) * 3, (1, 1, 1, pf[k][4] if len(pf[k]) > 4 else 0.3)
            for dp in ("location", "scale", "color"):
                o.keyframe_insert(dp, frame=i + 1)

# ---- the planted tulips: "tulips" = {"at": [x, y], "which": [0, 1, 2], "lift": 0..1 of the loose petal}
_tf = next((f["tulips"] for f in _lc if f.get("tulips")), None)
if _tf:
    import hillmap as _H
    _tul = CB.tulips(None, _tf["at"], _H.ground_z, _tf.get("which", (0, 1, 2)))
    for i, f in enumerate(_lc):
        CB.petal(_tul, i + 1, (f.get("tulips") or {}).get("lift", 0.0))
        for o in _tul["tulips"] + ([_tul["petal"]] if _tul["petal"] else []):
            o.hide_render = not f.get("tulips")
            o.keyframe_insert("hide_render", frame=i + 1)

# ---- the rainbow far over the sea: "rainbow" = {"x", "y", "r", "w", "up", "z0", "strength"}
_rb = next((f["rainbow"] for f in _lc if f.get("rainbow")), None)
if _rb:
    _bow = CB.rainbow(None, **{k: v for k, v in _rb.items() if k != "strength"})
    for i, f in enumerate(_lc):
        _bow.hide_render = not f.get("rainbow")
        _bow.keyframe_insert("hide_render", frame=i + 1)
        _bow.color = (1, 1, 1, (f.get("rainbow") or {}).get("strength", 0.7))
        _bow.keyframe_insert("color", frame=i + 1)

print("[lc] clouds and rain built for", len(_lc), "frames", flush=True)
