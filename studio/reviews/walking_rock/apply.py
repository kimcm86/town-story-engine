# exec'd inside blender_render.py after the friends are keyed: the test shell, Duru's joints on all fours, drum, neck, moss
import numpy as np
import rockrig as RR
import proplib as _pl
from mathutils import Matrix


BASE = {}


def _on_base(who, ob):
    """hangs a thing on the frame of the shell (its own empty, moved by the bake's "_base")"""
    if who not in BASE:
        e = bpy.data.objects.new(who + "_base", None)
        scene.collection.objects.link(e)
        e.parent = rigs[who]["joints"]["Torso"].parent
        BASE[who] = e
    ob.parent, ob.parent_type = BASE[who], "OBJECT"
    ob.matrix_parent_inverse = Matrix()
    ob.matrix_basis = Matrix()


def _painted(who, nm, V, F, C, like, normal=None):
    """a mesh with painted colours in the friend's own material"""
    mm = bpy.data.meshes.new(nm)
    mm.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist() if not isinstance(F, list) else F)
    a = mm.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).ravel())
    q = mm.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    q.data.foreach_set("vector", np.asarray(V, float).ravel())
    for f in mm.polygons:
        f.use_smooth = True
    mm.materials.append(like.data.materials[0])
    o = bpy.data.objects.new(nm, mm)
    rigs[who]["collection"].objects.link(o)
    _on_base(who, o)
    return o


def _shell_mesh(who, spec):
    ob = bpy.data.objects["%s_shell" % who]
    me = ob.data
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    sh = RR.Shell(spec["k"], spec["h"], spec["p"], spec.get("arch", 0.0), spec.get("dome"), spec.get("flare", 1.0))
    m = rest = sh.map(v)
    ca = me.color_attributes["Col"]
    c = np.empty(n * 4)
    ca.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    for a in ("custom_normal",):
        if a in me.attributes:
            me.attributes.remove(me.attributes[a])
    if me.shape_keys:
        ob.shape_key_clear()
    me.vertices.foreach_set("co", rest.ravel())
    ob.modifiers.clear()
    _on_base(who, ob)
    if spec.get("dome"):                                      # the approved colours, laid out for the round hill: honey, a darker brim, cream spots
        r0 = np.hypot(v[:, 0] / 1.2, (v[:, 2] - RR.SC_Z) / 1.08)
        out = v[:, 1] < -0.45
        med = lambda q: np.median(c[q, :3], axis=0)
        cream, honey, brim = med((r0 < 0.12) & out), med((r0 > 0.84) & (r0 < 0.88) & out), med(r0 > 1.10)
        x, y = m[:, 0] / (1.2 * spec["k"]), m[:, 1] / (1.08 * spec["k"])
        rr, an = np.hypot(x, y), np.arctan2(y, x)
        f = np.clip((rr - 0.955) / 0.035, 0, 1)[:, None]
        q = honey * (1 - f) + brim * f
        e = np.hypot(x / 0.24, y / 0.24)                      # the middle spot, and six long ones down to half the height of the sides
        for i in range(6):
            t = np.radians(i * 60 + 30)
            a_, b_ = rr * np.cos(an - t), rr * np.sin(an - t)
            e = np.minimum(e, np.hypot((a_ - 0.63) / 0.255, b_ / (0.13 + 0.17 * np.clip(a_, 0, 1))))
        f = np.clip((1.03 - e) / 0.06, 0, 1)[:, None] * (m[:, 2] > 0.35)[:, None]
        c[:, :3] = q * (1 - f) + cream * f
        ca.data.foreach_set("color", c.ravel())
    look = spec.get("look", "own")
    if look in ("stone", "mossy_stone"):                       # the same scute pattern in quiet stone colours (linear values)
        lum = c[:, :3] @ np.array([0.3, 0.59, 0.11])
        lo, hi = np.percentile(lum, 2), np.percentile(lum, 98)
        u = np.clip((lum - lo) / (hi - lo), 0, 1)[:, None]
        a, b = np.array(spec.get("dark", (0.235, 0.165, 0.110))), np.array(spec.get("light", (0.43, 0.33, 0.235)))
        c[:, :3] = a + (b - a) * u
        ca.data.foreach_set("color", c.ravel())
    me.update()
    return ob, me, m, rest


def _noise(P, seed, f):
    r = np.random.RandomState(seed)
    out = np.zeros(len(P))
    for i in range(7):
        d = r.normal(size=3)
        out += np.sin((P @ (d / np.linalg.norm(d))) * f * (0.7 + 0.25 * i) + r.uniform(0, 6.28))
    return out / 7


def _moss(who, me, m, rest, spec):
    """Moss = a soft layer lying on the shell (a lifted copy of its faces), tufts of grass at the rim, a few fallen leaves."""
    rig = rigs[who]
    amount = spec["moss"]
    n_ = np.empty(len(rest) * 3)
    me.vertices.foreach_get("normal", n_)
    n_ = n_.reshape(-1, 3)
    H_ = m[:, 2].max()
    f = _noise(m, 5, 1.5) + 0.75 * (m[:, 2] / H_ - 0.55)
    thr = np.quantile(f[m[:, 2] > 0.1], 1 - amount)
    lift = np.clip((f - thr) / 0.16, 0, 1)
    lift = 0.085 * lift ** 0.5
    keep = (f > thr) & (m[:, 2] > 0.02)
    bm = bmesh.new() if "bmesh" in globals() else None
    import bmesh as _b
    bm = _b.new()
    P = rest + n_ * (lift[:, None] + 0.004)
    vs = {}
    for pl in me.polygons:
        ids = list(pl.vertices)
        if all(keep[i] for i in ids):
            for i in ids:
                if i not in vs:
                    vs[i] = bm.verts.new(P[i])
            bm.faces.new([vs[i] for i in ids])

    def link(bm, nm, col, rough=0.9):
        mm = bpy.data.meshes.new(nm)
        bm.to_mesh(mm)
        bm.free()
        for q in mm.polygons:
            q.use_smooth = True
        mm.materials.append(bsets.mat(nm, col, rough))
        o = bpy.data.objects.new(nm, mm)
        rig["collection"].objects.link(o)
        _on_base(who, o)
        return o
    link(bm, who + "_moss", "#8fa56a")
    r = np.random.RandomState(3)
    bm = _b.new()
    sh = RR.Shell(spec["k"], spec["h"], spec["p"])

    def tuft(x, y, z, out, size):
        for j in range(5):
            a = r.uniform(-0.6, 0.6)
            base = np.array([x, y, z]) + r.uniform(-0.09, 0.09, 3) * [1, 1, 0]
            tip = base + size * np.array([out[0] * 0.35 + a * 0.4, out[1] * 0.35 + a * 0.3, r.uniform(0.75, 1.1)])
            w = 0.05 * size / 0.45
            pts = [base + [w, 0, 0], base + [-w, 0, 0], base + [0, w * 1.4, 0]]
            q = [bm.verts.new(tuple(p)) for p in pts + [tip]]
            for t in ((0, 1, 3), (1, 2, 3), (2, 0, 3)):
                bm.faces.new([q[i] for i in t])
    for a in np.linspace(0, 6.28, 15)[:-1]:
        a += r.uniform(-0.15, 0.15)
        x, y = 1.36 * spec["k"] * math.cos(a), 1.17 * spec["k"] * math.sin(a)
        if y > 0.75 * spec["k"] and abs(x) < 0.8 * spec["k"]:
            continue                                            # (not where the head comes out)
        tuft(x, y, 0.10, (math.cos(a), math.sin(a)), r.uniform(0.34, 0.5))
    for x, y in ((-0.7, 0.35), (0.85, -0.5), (0.1, -0.85)):
        x, y = x * spec["k"], y * spec["k"]
        tuft(x, y, float(sh.top(x, y)) - 0.02, (0, 0), 0.4)
    link(bm, who + "_tufts", "#7c9a58", 0.85)


for _who, _spec in (data.get("rock") or {}).items():
    _ob, _me, _m, _rest = _shell_mesh(_who, _spec)
    if _spec.get("moss"):
        _moss(_who, _me, _m, _rest, _spec)
    if _spec.get("cover"):
        import cover as CV
        _P, _Q, _c, _x, _x, _x = CV.build()
        _painted(_who, _who + "_cover", _P, _Q, _c, _ob)
        _painted(_who, _who + "_grass", *CV.grass(_P), _ob)
    if _spec.get("no_vest", True):
        for _o in list(rigs[_who]["collection"].objects):
            if "_vest" in _o.name:
                bpy.data.objects.remove(_o)
    for _pn, _j in rigs[_who]["joints"].items():
        _j.animation_data_clear()
        _j.rotation_mode = "QUATERNION"
    for _i, _fr in enumerate(frames):
        for _pn, (_l, _q, _sc) in _fr["rock"][_who].items():
            _j = BASE[_who] if _pn == "_base" else rigs[_who]["joints"][_pn]
            _j.rotation_mode = "QUATERNION"
            _j.location, _j.rotation_quaternion, _j.scale = _l, _q, (_sc,) * 3
            for _dp in ("location", "rotation_quaternion", "scale"):
                _j.keyframe_insert(_dp, frame=_i + 1)

EXTRA = {}
for _n, _kind in (data.get("extra") or {}).items():
    if _kind == "neck":
        _k = _pl.Kit(_n)
        _pl._lathe(_k, [(0.62, 0.0), (0.56, 0.35), (0.56, 0.7), (0.62, 1.0)], "#b7c76a", sides=28, rough=0.6)
        _r = _k.root
    else:
        _r = _pl.build(_kind)
    EXTRA[_n] = _r
    _r.rotation_mode = "QUATERNION"
    for _i, _fr in enumerate(frames):
        _v = _fr["extra"].get(_n)
        _r.location, _r.rotation_quaternion, _r.scale = _v if _v else ((3000, 3000, 0), (1, 0, 0, 0), (1, 1, 1))
        for _dp in ("location", "rotation_quaternion", "scale"):
            _r.keyframe_insert(_dp, frame=_i + 1)
for _o in [j for n in (data.get("rock") or {}) for j in rigs[n]["joints"].values()] + list(BASE.values()) + list(EXTRA.values()):
    for _layer in _o.animation_data.action.layers:
        for _st in _layer.strips:
            for _bag in _st.channelbags:
                for _fc in _bag.fcurves:
                    for _kp in _fc.keyframe_points:
                        _kp.interpolation = "LINEAR"

if data.get("no_dots") and "sori" in rigs:                    # test only: Sori's muzzle dots painted over with the skin beside them
    from mathutils.kdtree import KDTree as _KDT

    def _near(P, Q, k=1):
        t = _KDT(len(P))
        for i_, p_ in enumerate(P):
            t.insert(p_, i_)
        t.balance()
        r = [t.find_n(q_, k) for q_ in Q]
        return np.array([[c[2] for c in x] for x in r]), np.array([[c[1] for c in x] for x in r])
    _me = bpy.data.objects["sori_body"].data
    _n = len(_me.vertices)
    _co, _cl = np.empty(_n * 3), np.empty(_n * 4)
    _me.vertices.foreach_get("co", _co)
    _me.color_attributes["Col"].data.foreach_get("color", _cl)
    _co, _cl = _co.reshape(-1, 3), _cl.reshape(-1, 4)
    _z = (np.abs(_co[:, 0]) > 0.12) & (np.abs(_co[:, 0]) < 0.75) & (_co[:, 2] > 2.8) & (_co[:, 2] < 3.36) & (_co[:, 1] > 0.8)
    _lum = _cl[:, 1]                                          # green: skin and pink cheeks are light in it, the dots are not
    _bad = _z & (_cl[:, 0] < 0.93) & (_cl[:, 1] > 0.10) & (_cl[:, 1] < 0.62) & (_cl[:, 0] < 4 * _cl[:, 1]) & (np.abs(_co[:, 0]) < 0.6) & (np.abs(_co[:, 0]) > 0.17) & (_co[:, 2] > 2.95) & (_co[:, 1] > 1.0)    # light brown: not the red mouth, not the cheeks
    _bi = np.where(_bad)[0]
    if len(_bi):
        _wide = np.zeros(_n, bool)
        _zi = np.where(_z)[0]
        _wide[_zi] = _near(_co[_bad], _co[_zi])[0][:, 0] < 0.05
        _good = _z & ~_wide & (_cl[:, 1] > 0.75)
        _ii = _near(_co[_good], _co[_wide], 24)[1]
        _cl[_wide] = _cl[_good][_ii].mean(1)
        _me.color_attributes["Col"].data.foreach_set("color", _cl.ravel())
        _me.update()
    _dotp = _co[_bad]
    print("[dots] places", sorted({(round(float(a), 1), round(float(c), 1)) for a, _, c in _dotp}), flush=True)
    for _o in rigs["sori"]["collection"].objects:             # the mouth piece carries the same dots once more
        if "mouthcap" not in _o.name or _o.type != "MESH" or "Col" not in _o.data.color_attributes:
            continue
        _m = _o.data
        _k = len(_m.vertices)
        _p, _c = np.empty(_k * 3), np.empty(_k * 4)
        _m.vertices.foreach_get("co", _p)
        _m.color_attributes["Col"].data.foreach_get("color", _c)
        _p, _c = _p.reshape(-1, 3), _c.reshape(-1, 4)
        _w = _near(_dotp, _p)[0][:, 0] < 0.06
        _s = _c[:, 1] > 0.9 * np.percentile(_c[:, 1], 80)     # plain skin only (not the lip line, not a dot)
        _g = _s & ~_w
        if _w.any() and _g.any():
            _c[_w] = _c[_g][_near(_p[_g], _p[_w], 12)[1]].mean(1)
            _m.color_attributes["Col"].data.foreach_set("color", _c.ravel())
            _m.update()
        print("[dots]", _o.name, int(_w.sum()), "of", _k, flush=True)
    print("[dots] painted over", len(_bi), "points", np.round([_co[_bad].min(0), _co[_bad].max(0)], 2).tolist() if len(_bi) else "", flush=True)
