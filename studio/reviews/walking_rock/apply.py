# exec'd inside blender_render.py after the friends are keyed: the test shell, Duru's joints on all fours, drum, neck, moss
import numpy as np
import rockrig as RR
import proplib as _pl
from mathutils import Quaternion as _Q


def _shell_mesh(who, spec):
    ob = bpy.data.objects["%s_shell" % who]
    me = ob.data
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    sh = RR.Shell(spec["k"], spec["h"], spec["p"])
    m = sh.map(v)
    rest = np.stack([m[:, 0], 0.80 - m[:, 2], 1.5 + m[:, 1]], 1)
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
    for g in list(ob.vertex_groups):
        if g.name == "Torso":
            g.add(range(n), 1.0, "REPLACE")
        else:
            ob.vertex_groups.remove(g)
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
        o.parent = rig["joints"]["Torso"]
        o.location = -Vector(rig["data"]["pivots"]["Torso"])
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
            q = [bm.verts.new((p[0], 0.80 - p[2], 1.5 + p[1])) for p in pts + [tip]]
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
    if _spec.get("no_vest", True):
        for _o in list(rigs[_who]["collection"].objects):
            if "_vest" in _o.name:
                bpy.data.objects.remove(_o)
    for _pn, _j in rigs[_who]["joints"].items():
        _j.animation_data_clear()
        _j.rotation_mode = "QUATERNION"
    for _i, _fr in enumerate(frames):
        for _pn, (_l, _q, _sc) in _fr["rock"][_who].items():
            _j = rigs[_who]["joints"][_pn]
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
for _o in [j for n in (data.get("rock") or {}) for j in rigs[n]["joints"].values()] + list(EXTRA.values()):
    for _layer in _o.animation_data.action.layers:
        for _st in _layer.strips:
            for _bag in _st.channelbags:
                for _fc in _bag.fcurves:
                    for _kp in _fc.keyframe_points:
                        _kp.interpolation = "LINEAR"
