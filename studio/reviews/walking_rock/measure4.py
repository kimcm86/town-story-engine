# exec'd inside blender_render.py before drawing (hook4.py): film 4 in numbers (ROCK_MEASURE=<out.json>), every frame of a beat's bake
import json as _json
import numpy as np
from mathutils.bvhtree import BVHTree as _BVH
import hillmap as _HM
import rockfx as _RF
COVER, DRUM = _RF.COVER, _RF.DRUM[0]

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
    for n in _FEET:                                          # with riders in the scene the limbs are split at elbows, knees and ankles
        W[n] = W[n] + sum(W.get(k, 0) for k in (n + ".lo", n.replace("Leg", "Foot") if "Leg" in n else ""))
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
    for i in hit:
        out[s["part"][s["bf"][i][0]]] += 1
    vt = _BVH.FromPolygons(_pts(s["vest"], dg).tolist(), s["vf"])
    out["vest"] = len({a for a, _ in vt.overlap(st)})
    return out


_who = [n for n in data["rock4"]]
_S = {n: _setup(n) for n in _who}

if os.environ.get("ROCK_SEEN"):                                # is any honey of the shell seen while the cover lies on it? points of its outside, seen from the camera
    _sh = bpy.data.objects[_who[0] + "_shell"]
    _k = np.arange(0, 141 * 480, 7)                            # the outside and the brim (tools/rock_shell.py)
    _res = {}
    for _i in range(len(frames)):
        scene.frame_set(_i + 1)
        _dg = bpy.context.evaluated_depsgraph_get()
        _c = scene.camera.matrix_world.translation.copy()
        _n = 0
        for _p in _pts(_sh, _dg)[_k]:
            _d = type(_c)(_p) - _c
            _ok, _loc, _, _, _ob, _ = scene.ray_cast(_dg, _c, _d.normalized(), distance=_d.length + 0.05)
            _n += bool(_ok and _ob.name == _sh.name and (_loc - _c).length > _d.length - 0.03)
        _res[_i + 1] = _n
    print("[seen]", _json.dumps(_res), flush=True)
    _json.dump(_res, open(os.environ["ROCK_SEEN"], "w"))
    sys.stdout.flush()
    os._exit(0)
_out = {}
if True:
    _s = _S[_who[0]]
    _tr = {n: [] for n in _FEET}
    _cr, _in, _bad = {}, 0, {}
    _obs = {o.name: o for o in bpy.data.objects}
    _cov = {k: _obs["%s_%s_earth" % (_who[0], k)] for k in COVER.get(_who[0], {})}
    _cf = {k: _faces(o) for k, o in _cov.items()}
    _fri = {n: (_obs[n + "_body"], _faces(_obs[n + "_body"])) for n in frames[0]["actors"] if n not in _who and not n.startswith("_")}      # "_spot2" = the point a camera looks at
    _dr = [o for o in DRUM.children_recursive if o.type == "MESH"] + ([DRUM] if DRUM.type == "MESH" else []) if DRUM else []
    _df = [_faces(o) for o in _dr]
    _deep, _gap, _ear = {}, {}, {}
    _rid = {}
    if data.get("seats"):                                      # the riders (moves/rock_ride.py): seat, legs, drum, hands, in every frame
        for n in data["seats"]:
            o = _obs[n + "_body"]
            gi = {g.index: g.name for g in o.vertex_groups}
            W = {k: np.zeros(len(o.data.vertices)) for k in gi.values()}
            for v in o.data.vertices:
                for g in v.groups:
                    W[gi[g.group]][v.index] = g.weight
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            arm = {q: W[q + " Arm"] + W.get(q + " Arm.lo", 0) for q in ("Left", "Right")}
            leg = sum(W.get(q + x, 0) for q in ("Left ", "Right ") for x in ("Leg", "Leg.lo", "Foot"))
            _rid[n] = dict(o=o, f=_faces(o), seat=np.where((W["Torso"] > 0.5) & (np.hypot(co[:, 0], co[:, 1]) < 0.55) & (co[:, 2] < 0.85) | (leg > 0.5) & (co[:, 2] > 0.62) & (co[:, 1] < -0.10))[0],
                           leg=np.where(leg > 0.5)[0], heel=np.where((W.get("Left Foot", 0) + W.get("Right Foot", 0) > 0.98))[0], head=np.where(W["Head"] > 0.5)[0],
                           hand={q: np.where((a > 0.9) & (co[:, 2] < 1.42))[0] for q, a in arm.items()}, arm={q: np.where((a > 0.5))[0] for q, a in arm.items()},
                           cloth=[(_obs[n + k], _faces(_obs[n + k])) for k in ("_smock", "_vest") if n + k in _obs], rows=[], ref=None, part=[max(W, key=lambda k: W[k][j]) for j in range(len(co))])
            hs = set(_rid[n]["head"].tolist())
            hf = [f for f in _rid[n]["f"] if all(a in hs for a in f)]
            ar = {a for q, a_ in arm.items() for a in np.where((a_ > 0.9) & (co[:, 2] < 1.95))[0].tolist()}
            af = [f for f in _rid[n]["f"] if all(a in ar for a in f)]
            _rid[n]["face"] = lambda v, hf=hf, af=af: float(len({a for a, _ in _BVH.FromPolygons(v.tolist(), af).overlap(_BVH.FromPolygons(v.tolist(), hf))}))
        _stick = [o for o in HELD["sori"][0][0] if o.type == "MESH"] if HELD.get("sori") and "sori" in _rid else []

    def _riders(i, fr, dg, sv, st, bt, clumps):
        """clumps = the cover's trees (or None: they sit on the bare shell)"""
        G = _BVH.FromPolygons(np.concatenate([v for v, _ in clumps]).tolist(), [tuple(a + k for a in p) for k, fs in zip(np.cumsum([0] + [len(v) for v, _ in clumps])[:-1].tolist(), [f for _, f in clumps]) for p in fs]) if clumps else st
        MD, MS = np.array(DRUM.matrix_world.inverted()), np.array(rigs[_who[0]]["joints"]["Shell"].matrix_world.inverted())
        up = np.array(rigs[_who[0]]["joints"]["Shell"].matrix_world)[:3, 2]
        up = up / np.linalg.norm(up)
        V = {n: _pts(r["o"], dg) for n, r in _rid.items()}
        skin = lambda d: np.interp(d, [0, 0.12, 0.24, 0.38, 0.52, 0.56], [0.856, 0.858, 0.863, 0.873, 0.885, 0.897])      # noqa: E731
        dl = _pts(_dr[0], dg) @ MS[:3, :3].T + MS[:3, 3]
        for n, r in _rid.items():
            v, row = V[n], {}

            def gap(ids):                                       # along the shell's own up: + over it, - in it
                out = []
                for p in v[ids]:
                    h = G.ray_cast(tuple(p + up * 3.0), tuple(-up), 6.0)
                    if h[0] is not None:
                        out.append(h[3] - 3.0)
                return np.array(out)
            g = gap(r["seat"][::12])                             # what he sits on: the bottom and the thighs under it
            row["seat"], row["seat area"] = float(g.min()), float((g < 0.02).mean())
            row["legs"] = float(gap(r["leg"][::25]).min())
            hl = v[r["heel"][::9]] @ MS[:3, :3].T + MS[:3, 3]
            r["ref"] = hl if r["ref"] is None else r["ref"]
            row["slide"] = float(np.linalg.norm(hl - r["ref"], axis=1).max())
            row["feet"] = float(gap(r["heel"][::9]).min())
            for q, ids in r["hand"].items():
                w = v[ids] @ MD[:3, :3].T + MD[:3, 3]
                d = np.hypot(w[:, 0], w[:, 1])
                if (d < 0.70).any():                          # skin or hoop, whichever lies under each point
                    m = d < 0.70
                    row["hand " + q] = float((w[m][:, 2] - np.where(d[m] < 0.56, skin(d[m]), 0.96)).min())
                w = v[r["arm"][q]] @ MD[:3, :3].T + MD[:3, 3]
                d = np.hypot(w[:, 0], w[:, 1])
                b = (d > 0.57) & (d < 0.68) & (w[:, 2] > 0.5)
                row["arm over hoop " + q] = float((w[b][:, 2] - 0.96).min()) if b.any() else 9.0
            row["own arm in the face"] = r["face"](v)
            t = _BVH.FromPolygons(v.tolist(), r["f"])
            for m, dt in zip(_dr, _dt_now):
                _hit("%s / drum" % n, i, len(t.overlap(dt)))
            _hit("%s / Duru" % n, i, len(t.overlap(bt)))
            for o, f in r["cloth"]:
                ct = _BVH.FromPolygons(_pts(o, dg).tolist(), f)
                _hit("%s clothes / drum" % n, i, sum(len(ct.overlap(dt)) for dt in _dt_now))
            r["t"] = t
            r["rows"].append(row)
        if len(_rid) == 2:
            _q = _rid["sori"]["t"].overlap(_rid["pado"]["t"])
            if _q:
                def _deep_in(n, other, faces):                    # how far the points of these faces lie under the other's skin
                    ids = {v for f in faces for v in _rid[n]["f"][f]}
                    out = 0.0
                    for v in ids:
                        c, nor, _, _ = _rid[other]["t"].find_nearest(tuple(V[n][v]))
                        d = float(np.dot(np.array(c) - V[n][v], np.array(nor)))
                        out = max(out, d)
                    return out
                _hit("sori / pado", i, len(_q), round(max(_deep_in("sori", "pado", {a for a, _ in _q}), _deep_in("pado", "sori", {b for _, b in _q})), 3))
                print("[touch]", i, {(_rid["sori"]["part"][_rid["sori"]["f"][a][0]], _rid["pado"]["part"][_rid["pado"]["f"][b][0]]) for a, b in _q}, flush=True)
            for n in _rid:
                k = {a for dt in _dt_now for a, _ in _rid[n]["t"].overlap(dt)}
                if k:
                    print("[drum]", i, n, {_rid[n]["part"][_rid[n]["f"][a][0]] for a in k}, flush=True)
            a, b = V["sori"][_rid["sori"]["head"]][::40], _rid["pado"]["t"]
            _rid["sori"]["rows"][-1]["to pado"] = min(b.find_nearest(tuple(p))[3] for p in a)
        lo = dl[dl[:, 2] < dl[:, 2].min() + 0.04]
        next(iter(_rid.values()))["rows"][-1]["drum at"] = [float(x) for x in (dl[:, 0].mean(), dl[:, 1].mean(), dl[:, 2].min())]
        if not _stick:
            return
        s_ = np.concatenate([_pts(o, dg) for o in _stick])
        w = s_ @ MD[:3, :3].T + MD[:3, 3]
        d = np.hypot(w[:, 0], w[:, 1])
        _rid["sori"]["rows"][-1]["stick"] = float((w[d < 0.5][:, 2] - skin(d[d < 0.5])).min()) if (d < 0.5).any() else 9.0
        b = (d > 0.57) & (d < 0.69) & (w[:, 2] > 0.5)
        _rid["sori"]["rows"][-1]["stick over hoop"] = float((w[b][:, 2] - 0.96).min()) if b.any() else 9.0
        for o in _stick:
            t = _BVH.FromPolygons(_pts(o, dg).tolist(), _faces(o))
            for n in _rid:
                k = len({q for _, q in t.overlap(_rid[n]["t"]) if n == "pado" or _rid[n]["f"][q][0] not in _handset})
                _hit("stick / %s (not her hand)" % n, i, k)

    def _hit(what, i, k, more=None):
        if k:
            _bad.setdefault(what, {})[i] = k if more is None else (k, more)

    def _box(a, b, m=0.02):
        return bool(np.all(a.min(0) < b.max(0) + m) and np.all(b.min(0) < a.max(0) + m))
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
        for k, c in _cross(_s, _dg).items():                    # every frame
            _cr[k] = max(_cr.get(k, 0), c)
            _hit(k + " / shell", _i + 1, c)
        if _cov or _rid or _dr:
            _vb = _pts(_s["body"], _dg)
            _sv = _pts(_s["shell"], _dg)
            _bt = _BVH.FromPolygons(_vb.tolist(), _s["bf"])
            _st = _BVH.FromPolygons(_sv.tolist(), _s["sf"])
            _dv = [_pts(o, _dg) for o in _dr]
            _dt = [_BVH.FromPolygons(v.tolist(), f) for v, f in zip(_dv, _df)]
            _fv = {n: _pts(o, _dg) for n, (o, _) in _fri.items()}
            for k, o in _cov.items():
                _pv = _pts(o, _dg)
                _pt = _BVH.FromPolygons(_pv.tolist(), _cf[k])
                _c = {}
                for a, _ in _bt.overlap(_pt):
                    _c.setdefault(_s["part"][_s["bf"][a][0]], set()).add(a)
                for q, h in _c.items():
                    _hit("%s / %s" % (q, "crust" if k == "crust" else "plug" if "plug" in k else "clump"), _i + 1, len(h))
                if k != "crust":
                    _x = {b for _, b in _pt.overlap(_st)}
                    if _x:                                     # how deep: points of the clump under the shell's skin
                        _w = _pv[np.unique([v for a, _ in _pt.overlap(_st) for v in _cf[k][a]])]
                        _hit("%s / shell" % ("plug" if "plug" in k else "clump"), _i + 1, len(_x), round(max(_st.find_nearest(tuple(p))[3] for p in _w[::4]), 3))
                    for _t in _dt:
                        _hit("drum / cover", _i + 1, len(_t.overlap(_pt)))
                    for n, v in _fv.items():
                        if n not in _rid and _box(v, _pv):
                            _ov = _BVH.FromPolygons(v.tolist(), _fri[n][1]).overlap(_pt)
                            _dp = 0.0                          # how deep: points of those faces under the earth's skin
                            for j in {j for a, _ in _ov for j in _fri[n][1][a]}:
                                c, nor, _, _ = _pt.find_nearest(tuple(v[j]))
                                _dp = max(_dp, float(np.dot(np.array(c) - v[j], np.array(nor))))
                            if _dp > 0.02:
                                _hit("%s / earth" % n, _i + 1, len(_ov), round(_dp, 3))
                    _hit("piece under the grass", _i + 1, int((_pv[:, 2].min() < -0.35) and 1), round(float(_pv[:, 2].min()), 2))
            if _rid:
                _dt_now = _dt
                _handset = set(_rid["sori"]["arm"]["Right"].tolist()) if "sori" in _rid else set()
                _riders(_i + 1, _fr, _dg, _sv, _st, _bt, [(_pts(o, _dg), _cf[k]) for k, o in _cov.items() if k != "crust"])
            for n, v in _fv.items():                            # friends who stand near him or on him
                if n in _rid:
                    continue
                _ft = _BVH.FromPolygons(v.tolist(), _fri[n][1])
                _hit("%s / Duru" % n, _i + 1, len(_ft.overlap(_bt)))
                _hit("%s / shell" % n, _i + 1, 0 if _cov else len(_ft.overlap(_st)))
                for _t in _dt:
                    _hit("%s / drum" % n, _i + 1, len(_ft.overlap(_t)))
            _ft = {n: _BVH.FromPolygons(v.tolist(), _fri[n][1]) for n, v in _fv.items() if n not in _rid and _fr["actors"][n].get("vis", True)}
            _all = dict(_ft)                                   # real distance between the skins, not between boxes
            if not _cov:
                _all["Duru"] = _BVH.FromPolygons(np.concatenate([_vb, _sv]).tolist(), [tuple(q) for q in _s["bf"]] + [tuple(k + len(_vb) for k in q) for q in _s["sf"]])
            for n in _ft:
                for m, t in _all.items():
                    if n != m and (m not in _ft or n < m):
                        _g2 = min((q for q in (t.find_nearest(tuple(p), 2.0)[3] for p in _fv[n][::20]) if q is not None), default=2.0)      # 2.0 = two studs or more
                        _key = "%s - %s" % (n, m)
                        if _g2 < _gap.get(_key, (9e9, 0))[0]:
                            _gap[_key] = (round(_g2, 3), _i + 1)
                if _cov:                                       # the head and the rock: how near does the ear come
                    _h2 = 2.0
                    if _i % 4 == 0:
                        _ct = [_BVH.FromPolygons(_pts(o, _dg).tolist(), _cf[k]) for k, o in _cov.items() if k != "crust"]
                        _up = _fv[n][_fv[n][:, 2] > np.percentile(_fv[n][:, 2], 45)][::25]
                        _h2 = min((q for t in _ct for q in (t.find_nearest(tuple(p), 1.0)[3] for p in _up) if q is not None), default=1.0)
                    _ear.setdefault(n, []).append(round(_h2, 2))
            for _t, _q in zip(_dt, _dv):
                _hit("drum / shell", _i + 1, len(_t.overlap(_st)))
                _hit("drum / head", _i + 1, len(_t.overlap(_bt)))
            if _dv and _i % 12 == 0:
                _lo = np.concatenate(_dv)
                _lo = _lo[_lo[:, 2] < _lo[:, 2].min() + 0.05]
                print("[drum]", _i + 1, "nearest to the shell", round(min(_st.find_nearest(tuple(p))[3] for p in _lo[::9]), 3), flush=True)
            _hc = _vb[_s["part"] == "head"]
            if _rid:
                print("[ride]", _i + 1, _fr.get("hit"), {n: {k: (round(q, 3) if isinstance(q, float) else 0) for k, q in r["rows"][-1].items()} for n, r in _rid.items()}, flush=True)
            print("[f]", _i + 1, "chin %.2f" % _hc[:, 2].min(), "head front %.2f" % _hc[:, 1].max(), {k: v[_i + 1] for k, v in _bad.items() if _i + 1 in v}, flush=True)
    for n, tk in _tr.items():
        _sl, _st0, _air = [], None, []
        for xy, low, med, touch, fl in tk:
            if not fl:
                _st0 = None
                _air.append(med)
                continue
            _st0 = xy if _st0 is None else _st0
            _sl.append(float(np.linalg.norm(xy - _st0, axis=1).max()))           # the point of the sole that moved most since it was put down
        if not _sl:                                            # this foot never stands (asleep)
            _out[n] = dict(frames_standing=0)
            continue
        _fl = [q for q in tk if q[4]]
        _out[n] = dict(slide_max=round(max(_sl), 4), deepest=round(min(q[1] for q in tk), 3), standing_gap=[round(min(q[2] for q in _fl), 3), round(max(q[2] for q in _fl), 3)],
                       sole_touching=round(float(np.mean([q[3] for q in _fl])), 2), lifted=round(max(_air, default=0.0), 2), frames_standing=len(_fl))
    for n, r in _rid.items():
        ks = sorted({k for q in r["rows"] for k in q} - {"drum at"})
        _out[n] = {k: [round(min(q.get(k, 9.0) for q in r["rows"]), 3), round(max(q.get(k, -9.0) for q in r["rows"]), 3)] for k in ks}
        for w in sorted({w for f in frames for w in f.get("hit", []) if w.startswith(n)}):
            k = "stick" if n == "sori" else "hand " + ("Right" if "right" in w else "Left")
            g = [q.get(k, 9.0) for q, f in zip(r["rows"], frames) if w in f.get("hit", [])]
            _out[n]["%s hits: %d, height over the skin" % (w, len(g))] = [round(min(g), 3), round(max(g), 3)]
    if _rid:
        d = np.array([q["drum at"] for q in next(iter(_rid.values()))["rows"]])
        _out["drum in the shell's frame, moved by (x, y, up)"] = np.ptp(d, axis=0).round(4).tolist()
    _out["faces through the shell (most in any frame)"] = _cr
    _out["nearest skins {pair: (studs, frame)}"] = _gap
    _out["upper body to the rock, every 4th frame"] = {n: v[::4] for n, v in _ear.items()}
    _out["frames measured"] = len(frames)
    _out["cuts: {what: {frame: faces, or (faces, how deep)}}"] = _bad
print("[duru4]", _json.dumps(_out), flush=True)
_json.dump(_out, open(os.environ["ROCK_MEASURE"], "w"), indent=0)
if os.environ.get("ROCK_ONLY"):
    sys.stdout.flush()
    os._exit(0)
