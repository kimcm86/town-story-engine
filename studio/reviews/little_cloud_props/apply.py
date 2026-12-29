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

_lc = data["lc"]["frames"]
_white, _hole = CM.mats()
_wet = CM._mat("lc_rain", (0.36, 0.62, 0.96), alpha=0.9, emit=0.6)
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

# ---- the family of big clouds: "big" = where their lowest point (the low lobe) is
if any(f.get("big") for f in _lc):
    _bigs = CM.big()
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

# ---- rain no wider than one friend: streaks that fall from the cloud and stop on her head or on the grass
if any(f.get("rain") for f in _lc):
    _N, _V, _LEN, _HW, _GAP = 90, 7.5, 0.36, 0.034, 0.7
    _rs = np.random.RandomState(7)
    _rr, _aa = np.sqrt(_rs.rand(400)), _rs.rand(400) * 2 * np.pi
    _xy = np.c_[_rr * np.cos(_aa) * 1.50, _rr * np.sin(_aa) * 1.20]
    _xy = _xy[~((_xy[:, 1] > 0.55) & (np.abs(_xy[:, 0]) < 1.10))][:_N]
    _N = len(_xy)          # none in front of her face (her front is +y)
    _ph, _rank = _rs.rand(_N), (np.arange(_N) + 0.5) / _N
    _rain = _mesh("lc_rain", np.zeros((_N * 12, 3)), [(i * 12 + a, i * 12 + b, i * 12 + c, i * 12 + d) for i in range(_N) for a, b, c, d in
                                                      ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (8, 9, 10, 11))], [_wet])

    def _rain_frame(scn, *_):
        f = _lc[max(0, min(len(_lc) - 1, scn.frame_current - 1))].get("rain")
        _rain.hide_render = not f
        if not f:
            return
        top, yaw, t = f["top"], math.radians(f.get("yaw", 0.0)), f.get("t", 0.0)
        hz, hx, hy = f["head"]
        co = np.zeros((_N, 12, 3))
        for i, (x, y) in enumerate(_xy):
            q = 1.0 - (x / hx) ** 2 - (y / hy) ** 2
            land = f["ground"] + hz - (1.0 - math.sqrt(q)) * 1.2 if q > 0 else f["ground"]      # on her crown, or past her on the grass
            fall = top[2] - land
            s = (t * _V + _ph[i] * (fall + _GAP)) % (fall + _GAP)                 # how far it has fallen (then a short pause)
            if _rank[i] >= f.get("amount", 1.0):
                continue
            wx, wy = top[0] + x * math.cos(yaw) - y * math.sin(yaw), top[1] + x * math.sin(yaw) + y * math.cos(yaw)
            if s <= fall:
                z1 = top[2] - s
                z0 = min(top[2], z1 + _LEN)
                ring = [(-_HW, -_HW), (_HW, -_HW), (_HW, _HW), (-_HW, _HW)]
                co[i, :4] = [(wx + a, wy + b, z0) for a, b in ring]
                co[i, 4:8] = [(wx + a, wy + b, z1) for a, b in ring]
            else:                                                                  # a small flat splash where it landed
                r = 0.05 + 0.14 * (s - fall) / _GAP
                co[i, 8:] = [(wx + a * r, wy + b * r, land + 0.03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        _rain.data.vertices.foreach_set("co", co.ravel())
        _rain.data.update()

    bpy.app.handlers.frame_change_pre.append(_rain_frame)
print("[lc] clouds and rain built for", len(_lc), "frames", flush=True)
