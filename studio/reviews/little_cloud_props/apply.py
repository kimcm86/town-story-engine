"""Draws film 5's test clouds and the narrow rain from the bake key "lc" (run inside blender_render.py by hook.py).

data["lc"]["frames"][i] = {"cloud": {"loc", "yaw" (deg), "w": {shape: weight}, "scale"}, "big": [x, y, z of the underside],
                           "rain": {"top": [x, y, z], "yaw", "ground", "head": [z of the crown, half width, half depth], "amount", "t"}}
Everything is plain grey-white: no face, no final colour."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.environ["LC_DIR"])
import cloudshape as CS  # noqa: E402

_lc = data["lc"]["frames"]
_col = scene.collection


def _mat(name, rgb, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["toon"] = True                                    # (the cartoon look leaves it as it is)
    m["no_haze"] = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = tuple(rgb) + (1.0,)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = tuple(rgb) + (1.0,)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        m.surface_render_method = "DITHERED"
    m.diffuse_color = tuple(rgb) + (alpha,)
    return m


_white = _mat("lc_cloud", (0.80, 0.84, 0.90), emit=0.45)
_hole = _mat("lc_hole", (1, 1, 1), alpha=0.0)
_wet = _mat("lc_rain", (0.36, 0.62, 0.96), alpha=0.9, emit=0.6)
_dirs, _faces = CS.ball(40)


def _mesh(name, P, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P], [], [tuple(int(v) for v in f) for f in faces])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    _col.objects.link(ob)
    ob.rotation_mode = "XYZ"
    return ob


# ---- the little cloud: one mesh, a shape key per shape, eye holes that are a point everywhere but in "cover"
if any(f.get("cloud") for f in _lc):
    _P = {k: CS.shape(_dirs, k) for k in CS.SHAPES}
    _holes = CS.holes(_dirs)
    _nb = {}
    for q in _faces:
        for a, b in zip(q, np.roll(q, 1)):
            _nb.setdefault(int(a), set()).add(int(b))
            _nb.setdefault(int(b), set()).add(int(a))
    for (patch, mid), (ex, ez) in zip(_holes, CS.EYES):                 # a round rim: the outermost points of a patch go onto the circle
        ps = set(int(v) for v in patch)
        for v in ps:
            if not _nb[v] <= ps:
                d = _P["cover"][v, [0, 2]] - (ex, ez)
                _P["cover"][v, [0, 2]] = (ex, ez) + d / max(np.linalg.norm(d), 1e-6) * CS.EYE_R
    for k, P in _P.items():
        if k != "cover":
            for patch, mid in _holes:
                P[patch] = P[mid]
    _lit = _mesh("little_cloud", _P["normal"], _faces, [_white, _hole])
    _in = np.zeros(len(_dirs), bool)
    for patch, mid in _holes:
        _in[patch] = True
    _lit.data.polygons.foreach_set("material_index", [1 if _in[list(f)].all() else 0 for f in _faces])
    _lit.shape_key_add(name="Basis")
    for k, P in _P.items():
        if k != "normal":
            _lit.shape_key_add(name=k).data.foreach_set("co", P.ravel())
    _kb = _lit.data.shape_keys.key_blocks
    for i, f in enumerate(_lc):
        c = f.get("cloud")
        _lit.hide_render = not c
        _lit.keyframe_insert("hide_render", frame=i + 1)
        if c:
            _lit.location = c["loc"]
            _lit.rotation_euler = (0, 0, math.radians(c.get("yaw", 0.0)))
            _lit.scale = c.get("scale", (1, 1, 1))
            for dp in ("location", "rotation_euler", "scale"):
                _lit.keyframe_insert(dp, frame=i + 1)
        for k in _kb[1:]:
            k.value = (c or {}).get("w", {}).get(k.name, 0.0)
            k.keyframe_insert("value", frame=i + 1)

# ---- the family of big clouds
if any(f.get("big") for f in _lc):
    _bigs = [_mesh("big_cloud_%d" % j, CS.big(_dirs, j), _faces, [_white]) for j in range(len(CS.BIG))]
    _low = min(float(np.min([v.co.z for v in b.data.vertices])) for b in _bigs[:1] + _bigs[2:])
    for i, f in enumerate(_lc):
        for b in _bigs:
            b.hide_render = not f.get("big")
            b.keyframe_insert("hide_render", frame=i + 1)
            if f.get("big"):
                b.location = (f["big"][0], f["big"][1], f["big"][2] - _low)
                b.rotation_euler = (0, 0, math.radians(f.get("big_yaw", 0.0)))
                b.keyframe_insert("location", frame=i + 1)
                b.keyframe_insert("rotation_euler", frame=i + 1)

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
