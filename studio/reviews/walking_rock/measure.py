# exec'd inside blender_render.py before drawing: puts riders down on the shell ("settle") and measures (ROCK_MEASURE)
import json as _json
import numpy as np
from mathutils.bvhtree import BVHTree as _BVH


def _tris(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, k = [], [], 0
    for o in obs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        M = np.array(e.matrix_world)
        V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        F += [[i + k for i in p.vertices] for p in me.polygons]
        k += len(me.vertices)
        e.to_mesh_clear()
    V = np.concatenate(V)
    return V, _BVH.FromPolygons(V.tolist(), F)


def _part(who, words, skip=("mouthcap", "capline", "cap_", "proxy")):
    return [o for o in rigs[who]["collection"].objects if o.type == "MESH" and len(o.data.vertices) > 8
            and any(w in o.name for w in words) and not any(s in o.name for s in skip)]


ROCKM = []
_T = data.get("tiles") or []
for _t in _T:
    if not (_t.get("settle") or os.environ.get("ROCK_MEASURE")):
        continue
    scene.frame_set(_t["pick"])
    _res = dict(id=_t["id"])
    _rock = _t.get("on")
    _tr = {}
    if _rock:
        _sv, _sb = _tris(_part(_rock, ("_shell",)))
        _res["shell_size"] = np.ptp(_sv, axis=0).round(2).tolist()
        _res["shell_top_z"] = round(float(_sv[:, 2].max()), 2)
    for _w in _t.get("settle", []):
        _v, _b = _tris(_part(_w, ("_body", "_vest", "_smock")))
        _sub = _v[::5]
        _gap, _at = 9.0, None
        for _p in _sub:
            _h = _sb.ray_cast(Vector((_p[0], _p[1], 60.0)), Vector((0, 0, -1)))
            if _h[0] is not None and _p[2] - _h[0].z < _gap:
                _gap, _at = _p[2] - _h[0].z, _p
        _dz = -_gap - _t.get("sink", 0.05)
        _r = rigs[_w]["root"]
        for _f in range(_t["f0"], _t["f1"] + 1):
            scene.frame_set(_f)
            _r.location.z += _dz
            _r.keyframe_insert("location", frame=_f)
        scene.frame_set(_t["pick"])
        _cx, _cy = _r.location.x, _r.location.y
        _near = _v[(np.hypot(_v[:, 0] - _cx, _v[:, 1] - _cy) < 0.45 * SIZES.get(_w, 1))]
        _low = float(_near[:, 2].min()) + _dz
        _h = _sb.ray_cast(Vector((_cx, _cy, 60.0)), Vector((0, 0, -1)))
        _head = _v[:, 2].max() + _dz
        _res[_w] = dict(moved=round(_dz, 3), gap_under_middle=round(_low - _h[0].z, 3) if _h[0] is not None else None, top_z=round(float(_head), 2))
    if os.environ.get("ROCK_MEASURE") and _t.get("pairs"):
        scene.frame_set(_t["pick"])
        _tree = {}
        for _w in {q for p in _t["pairs"] for q in p}:
            if _w in EXTRA:
                _obs = [o for o in EXTRA[_w].children_recursive if o.type == "MESH"]
            elif _w.endswith(":shell"):
                _obs = _part(_w[:-6], ("_shell",))
            elif _w.endswith(":head"):
                _obs = [bpy.data.objects[_w[:-5] + "_body"]]
            else:
                _obs = _part(_w, ("_body", "_vest", "_smock"))
            _tree[_w] = _tris(_obs)
        for _a, _bq in _t["pairs"]:
            _hits = len(_tree[_a][1].overlap(_tree[_bq][1]))
            _d = min((_tree[_bq][1].find_nearest(Vector(p))[3] for p in _tree[_a][0][::9]), default=9)
            _res["%s-%s" % (_a, _bq)] = dict(crossing_faces=_hits, nearest=round(_d, 3))
    ROCKM.append(_res)
    print("[rock]", _json.dumps(_res), flush=True)
if os.environ.get("ROCK_FEET"):                            # motion: does a standing foot slide? (the drawn sole, every frame)
    import hillmap as _HM
    _bo = bpy.data.objects["duru_c_body"]
    _me = _bo.data
    _co = np.empty(len(_me.vertices) * 3)
    _me.vertices.foreach_get("co", _co)
    _co = _co.reshape(-1, 3)
    _gi = {g.index: g.name for g in _bo.vertex_groups}
    _own = {n: [v.index for v in _me.vertices if any(_gi[g.group] == n and g.weight > 0.95 for g in v.groups)] for n in RR.TIP}
    _sole = {n: [i for i in ids if np.linalg.norm(_co[i] - (np.array(RR.PIV[n]) + RR.TIP[n])) < 0.22] for n, ids in _own.items()}
    print("[feet] sole points", {n: len(v) for n, v in _sole.items()}, flush=True)
    _trk = {n: [] for n in _sole}
    _shz = []
    for _i, _fr in enumerate(frames):
        scene.frame_set(_i + 1)
        _dg = bpy.context.evaluated_depsgraph_get()
        _e = _bo.evaluated_get(_dg)
        _m = _e.to_mesh()
        _v = np.empty(len(_m.vertices) * 3)
        _m.vertices.foreach_get("co", _v)
        _M = np.array(_e.matrix_world)
        _v = _v.reshape(-1, 3) @ _M[:3, :3].T + _M[:3, 3]
        _e.to_mesh_clear()
        assert len(_v) == len(_co), (len(_v), len(_co))
        for _n in _sole:
            _q = _v[_sole[_n]]
            _low = min(p[2] - _HM.ground_z(p[0], p[1]) for p in _v[_own[_n]])
            _trk[_n].append((_q.mean(0), _low, _fr["flat"][_n]))
        _sv, _x = _tris(_part("duru_c", ("_shell",)))
        _shz.append(min(p[2] - _HM.ground_z(p[0], p[1]) for p in _sv[::7]))
    _out = {}
    for _n, _tk in _trk.items():
        _sl, _acc, _st0 = [], 0.0, None
        for _p, _low, _fl in _tk:
            if not _fl:
                _st0 = None
                continue
            _st0 = _p if _st0 is None else _st0
            _sl.append(float(np.linalg.norm((_p - _st0)[:2])))
        _g = [l for _, l, f in _tk if f]
        _out[_n] = dict(slide_max=round(max(_sl), 3), lowest_point_over_ground=[round(min(_g), 3), round(max(_g), 3)])
    _out["shell_over_ground"] = dict(asleep=[round(float(v), 2) for v in _shz[:3]], walking_min=round(float(min(_shz[40:100])), 2))
    print("[feet]", _json.dumps(_out), flush=True)
    _json.dump(_out, open(os.environ["ROCK_FEET"], "w"))
if os.environ.get("ROCK_MEASURE"):
    _json.dump(ROCKM, open(os.environ["ROCK_MEASURE"], "w"), indent=0)
if os.environ.get("ROCK_ONLY"):
    print("ROCK_ONLY", flush=True)
    sys.stdout.flush()
    os._exit(0)
