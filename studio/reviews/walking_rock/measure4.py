# exec'd inside blender_render.py before drawing: the film-4 Duru in numbers (ROCK_MEASURE=<out.json>)
import json as _json
import numpy as np
from mathutils.bvhtree import BVHTree as _BVH
import hillmap as _HM

_FEET = ("Left Arm", "Right Arm", "Left Leg", "Right Leg")


def _pts(o, dg):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    M = np.array(e.matrix_world)
    e.to_mesh_clear()
    return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def _faces(o):
    return [tuple(p.vertices) for p in o.data.polygons]


def _setup(who):
    bo, ve, sh = (bpy.data.objects["%s_%s" % (who, n)] for n in ("body", "vest", "shell"))
    gi = {g.index: g.name for g in bo.vertex_groups}
    W = {n: np.zeros(len(bo.data.vertices)) for n in gi.values()}
    for v in bo.data.vertices:
        for g in v.groups:
            W[gi[g.group]][v.index] = g.weight
    co = np.empty(len(bo.data.vertices) * 3)
    bo.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    part = np.full(len(co), "chest", dtype=object)          # by place on the resting body
    part[(co[:, 1] < 1.6)] = "plate"
    part[(W["Head"] > 0.5)] = "head"
    part[(W["Head"] <= 0.5) & (W["Head"] > 0.02) | (co[:, 1] > 2.55) & (co[:, 2] > 1.45) & (W["Head"] <= 0.5)] = "neck"
    x = np.abs(co[:, 0])
    part[(co[:, 1] > 1.6) & (x > 0.80) & (co[:, 2] < 1.35)] = "front leg"
    part[(co[:, 1] < 0.2) & (x > 1.05) & (co[:, 2] < 0.98)] = "hind leg"
    f = _faces(bo)
    return dict(body=bo, vest=ve, shell=sh, W=W, co=co, part=part, bf=f, vf=_faces(ve), sf=_faces(sh),
                own={n: np.where(W[n] > 0.95)[0] for n in _FEET}, sole={n: np.where((W[n] > 0.95) & (co[:, 2] < 0.012))[0] for n in _FEET})


def _cross(s, dg):
    """faces of the body that go through the shell, per part"""
    st = _BVH.FromPolygons(_pts(s["shell"], dg).tolist(), s["sf"])
    bt = _BVH.FromPolygons(_pts(s["body"], dg).tolist(), s["bf"])
    out = {k: 0 for k in ("head", "neck", "chest", "front leg", "hind leg", "plate")}
    hit = {a for a, _ in bt.overlap(st)}
    q = np.array([s["co"][s["bf"][i][0]] for i in hit if s["part"][s["bf"][i][0]] == "plate"])
    if len(q):
        print("[plate]", q.min(0).round(2), q.max(0).round(2), flush=True)
    for i in hit:
        out[s["part"][s["bf"][i][0]]] += 1
    vt = _BVH.FromPolygons(_pts(s["vest"], dg).tolist(), s["vf"])
    out["vest"] = len({a for a, _ in vt.overlap(st)})
    return out


_who = [n for n in data["rock4"]]
_S = {n: _setup(n) for n in _who}
_out = {}
if data.get("tiles"):
    for _t in data["tiles"]:
        if not _t["measure"]:
            continue
        scene.frame_set(_t["pick"])
        _dg = bpy.context.evaluated_depsgraph_get()
        _s = _S[_t["who"]]
        _v = _pts(_s["body"], _dg)
        _out[_t["id"]] = dict(cross=_cross(_s, _dg), lowest={n: round(float(_v[_s["own"][n]][:, 2].min()), 3) for n in _FEET},
                              sole={n: np.ptp(_v[_s["sole"][n]][:, :2], axis=0).round(2).tolist() for n in _FEET},
                              chin=round(float(_v[_s["W"]["Head"] > 0.95][:, 2].min()), 2), top=round(float(_v[:, 2].max()), 2),
                              shell=np.ptp(_pts(_s["shell"], _dg), axis=0).round(2).tolist())
else:
    _s = _S[_who[0]]
    _tr = {n: [] for n in _FEET}
    _cr, _rim, _in = {}, [], 0
    for _i, _fr in enumerate(frames):
        scene.frame_set(_i + 1)
        _dg = bpy.context.evaluated_depsgraph_get()
        _v = _pts(_s["body"], _dg)
        for n in _FEET:
            _q = _v[_s["own"][n]]
            _h = min(p[2] - _HM.ground_z(p[0], p[1]) for p in _q[_q[:, 2] < _q[:, 2].min() + 0.25][::3])
            _so = _v[_s["sole"][n]]
            _g = np.array([p[2] - _HM.ground_z(p[0], p[1]) for p in _so[::3]])
            _tr[n].append((_so[:, :2].copy(), _h, float(np.median(_g)), float(np.mean(np.abs(_g) < 0.03)), _fr["flat"][n]))
        if _i % 3 == 0:
            for k, c in _cross(_s, _dg).items():
                _cr[k] = max(_cr.get(k, 0), c)
                if c:
                    print('[cross]', _i + 1, k, c, flush=True)
    for n, tk in _tr.items():
        _sl, _st0, _air = [], None, []
        for xy, low, med, touch, fl in tk:
            if not fl:
                _st0 = None
                _air.append(med)
                continue
            _st0 = xy if _st0 is None else _st0
            _sl.append(float(np.linalg.norm(xy - _st0, axis=1).max()))           # the point of the sole that moved most since it was put down
        _fl = [q for q in tk if q[4]]
        _out[n] = dict(slide_max=round(max(_sl), 4), deepest=round(min(q[1] for q in tk), 3), standing_gap=[round(min(q[2] for q in _fl), 3), round(max(q[2] for q in _fl), 3)],
                       sole_touching=round(float(np.mean([q[3] for q in _fl])), 2), lifted=round(max(_air), 2), frames_standing=len(_fl))
    _out["faces through the shell (most in any frame)"] = _cr
print("[duru4]", _json.dumps(_out), flush=True)
_json.dump(_out, open(os.environ["ROCK_MEASURE"], "w"), indent=0)
if os.environ.get("ROCK_ONLY"):
    sys.stdout.flush()
    os._exit(0)
