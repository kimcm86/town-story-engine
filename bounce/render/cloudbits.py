"""Film 5's small parts as Blender meshes: the visible breath, the three planted tulips with one loose petal, the narrow rain
with its tiny splashes. How to call them: studio/know-how/little-cloud-shapes.md

    m = air()                              the breath's material: pale, see-through, soft at the rim (no hard ball edge)
    ob = puff(parent)                      one soft puff of air, radius 1: move and scale it like the stand-in balls
    obs = tulips(parent, at, ground)       three tulips; obs["petal"] is the loose petal: petal(obs, frame, lift 0..1)
    rain(get)                              the rain; get(frame number - 1) -> dict or None (see rain())
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudmesh as CM  # noqa: E402

_M = {}
TULIPS = ((-0.9, 0.1, 2.3), (0.0, -0.3, 2.6), (0.8, 0.2, 2.2))      # x, y from their place, height (the layout's numbers)
PINK = ((0.95, 0.42, 0.55), (0.98, 0.60, 0.30), (0.93, 0.36, 0.48))


def air():
    """pale see-through air: thick in the middle, fading to nothing at the rim, so a breath is a soft shape, never a ball"""
    if "air" not in _M:
        m = CM._mat("lc_air", (0.93, 0.97, 1.0), alpha=0.5, emit=0.6)
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY_ADD"
        sq = nt.nodes.new("ShaderNodeMath")                # (squared: a softer rim)
        sq.operation = "POWER"
        sq.inputs[1].default_value = 2.0                     # alpha = (1 - facing) * strength, strength from the object's colour alpha
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(inv.outputs[0], sq.inputs[0])
        nt.links.new(sq.outputs[0], mu.inputs[0])
        nt.links.new(oi.outputs["Alpha"], mu.inputs[1])
        mu.inputs[2].default_value = 0.0
        nt.links.new(mu.outputs[0], b.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
        m["plain"] = [1.0, 1.0, 1.0, 0.45]
        _M["air"] = m
    return _M["air"]


def _ellipsoid(c, r, n=14, k=8, rot=None):
    v = np.array([(math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n),
                   math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)]) * np.array(r)
    if rot is not None:
        v = v @ np.array(rot).T
    f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)]
    return v + np.array(c), f


def _join(parts):
    V, F, I, n = [], [], [], 0
    for (v, f), mi in parts:
        V.append(v)
        F += [tuple(a + n for a in q) for q in f]
        I += [mi] * len(f)
        n += len(v)
    return np.concatenate(V), F, I


def _rx(a):
    return [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]


def _rz(a):
    return [[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]


def puff(parent=None, name="lc_puff", strength=0.3):
    """one soft puff, radius 1. ob.color[3] is how strong it is: key it down to 0 as the breath ends"""
    v, f = _ellipsoid((0, 0, 0), (1, 1, 1), 24, 14)
    ob = CM.mesh(name, v, f, [air()], parent)
    ob.color = (1, 1, 1, strength)
    ob.visible_shadow = False
    return ob


def tulips(parent=None, at=(0.0, 0.0), ground=lambda x, y: 0.0, which=(0, 1, 2), loose=1):
    """three tall planted tulips (heights 2.3, 2.6, 2.2: up to Pipo's chest). which: the ones to make (shots 1 and 3 leave one out).
    -> {"tulips": [objects], "petal": the loose petal of tulip `loose` (or None)}; `at` and `ground` in the parent's space"""
    if "stem" not in _M:
        _M["stem"] = CM._mat("lc_stem", (0.30, 0.62, 0.30))
        _M["petals"] = [CM._mat("lc_petal%d" % i, c, emit=0.15) for i, c in enumerate(PINK)]
    out = dict(tulips=[], petal=None)
    for n in which:
        dx, dy, h = TULIPS[n]
        hh, lean = h - 0.36, (0.05, -0.03, 0.04)[n]
        parts = []
        sv, sf = [], []                                    # the stem: one smooth slim tube, leaning a little
        for i in range(11):
            z = hh * i / 10
            sv += [(lean * (z / hh) ** 2 * hh + 0.055 * math.cos(q * math.pi / 4), 0.055 * math.sin(q * math.pi / 4), z) for q in range(8)]
            if i:
                sf += [((i - 1) * 8 + q, (i - 1) * 8 + (q + 1) % 8, i * 8 + (q + 1) % 8, i * 8 + q) for q in range(8)]
        parts.append(((np.array(sv), sf), 0))
        for sd, zl, ln in ((1, 0.10, 1.25), (-1, 0.06, 1.0)):                  # two long broad leaves from the foot
            a = sd * 0.30
            parts.append((_ellipsoid((sd * (0.06 + ln * 0.5 * math.sin(abs(a))), 0, zl + ln * 0.5 * math.cos(a)), (0.05, 0.21, ln * 0.5), 10, 8,
                                     rot=[[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), 0))
        top = (lean * hh, 0.0, hh)
        ob = None
        for k in range(6):                                 # the cup: three inner and three outer petals
            a, outer = 2 * math.pi * k / 6 + 0.4 * n, k % 2
            tilt = 0.20 if outer else 0.08
            R = np.array(_rz(a)) @ np.array(_rx(-tilt))
            c = np.array(top) + R @ np.array((0, 0.13 if outer else 0.10, 0.33))
            pt = (_ellipsoid((0, 0, 0), (0.19, 0.07, 0.36), 12, 8, rot=R), 1)
            if n == loose and k == 1:                      # the loose one: its own object, turning about its foot
                v, f = pt[0]
                foot = np.array(top) + R @ np.array((0, 0.10, 0.02))
                p_ob = CM.mesh("lc_tulip_petal", v + (c - foot), f, [_M["petals"][n]])
                p_ob["foot"], p_ob["out"] = [float(q) for q in foot], [float(q) for q in R @ np.array((1.0, 0, 0))]
                out["petal"] = p_ob
            else:
                parts.append(((pt[0][0] + c, pt[0][1]), 1))
        V, F, I = _join(parts)
        ob = CM.mesh("lc_tulip%d" % n, V, F, [_M["stem"], _M["petals"][n]], parent)
        ob.data.polygons.foreach_set("material_index", I)
        x, y = at[0] + dx, at[1] + dy
        ob.location = (x, y, ground(x, y) - 0.03)
        if n == loose and out["petal"] is not None:
            out["petal"].parent = ob
            out["petal"].location = out["petal"]["foot"]
            out["petal"].rotation_mode = "AXIS_ANGLE"
        out["tulips"].append(ob)
    return out


def petal(obs, frame, lift):
    """the loose petal lifts outward about its foot (lift 1 = 18 degrees: it barely moves) and falls back; it never comes off"""
    p = obs.get("petal")
    if p is None:
        return
    ax = p["out"]
    p.rotation_axis_angle = (-math.radians(18.0) * lift, ax[0], ax[1], ax[2])
    p.keyframe_insert("rotation_axis_angle", frame=frame)


def rain(get, n=90, speed=7.5, seed=7):
    """rain no wider than one friend. get(i) -> None or {"top": [x, y, z] under the cloud, "yaw" (deg, her facing), "ground": z of the
    grass, "head": [crown above the ground, half width, half depth], "amount" 0..1, "t" seconds}. Streaks stop on her head or pass her
    to the grass; where one lands three tiny beads hop out and are gone. None fall before her face (her front is +y)."""
    LEN, HW, GAP, BEAD = 0.36, 0.034, 0.5, 0.032
    if "wet" not in _M:
        _M["wet"] = CM._mat("lc_rain", (0.36, 0.62, 0.96), alpha=0.9, emit=0.6)
    rs = np.random.RandomState(seed)
    rr, aa = np.sqrt(rs.rand(400)), rs.rand(400) * 2 * np.pi
    xy = np.c_[rr * np.cos(aa) * 1.50, rr * np.sin(aa) * 1.20]
    xy = xy[~((xy[:, 1] > 0.55) & (np.abs(xy[:, 0]) < 1.10))][:n]
    n = len(xy)
    ph, rank, turn = rs.rand(n), (np.arange(n) + 0.5) / n, rs.rand(n) * 2 * np.pi
    NV = 8 + 3 * 4
    faces = []
    for i in range(n):
        o = i * NV
        faces += [(o + a, o + b, o + c, o + d) for a, b, c, d in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        for k in range(3):
            q = o + 8 + 4 * k
            faces += [(q, q + 1, q + 2), (q, q + 2, q + 3), (q, q + 3, q + 1), (q + 1, q + 3, q + 2)]
    ob = CM.mesh("lc_rain", np.zeros((n * NV, 3)), faces, [_M["wet"]])
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    tet = np.array([(0, 0, 1.2), (1, 0, -0.6), (-0.5, 0.87, -0.6), (-0.5, -0.87, -0.6)]) * BEAD

    def frame(scn, *_):
        f = get(scn.frame_current - 1)
        ob.hide_render = not f
        if not f:
            return
        top, yaw, t = f["top"], math.radians(f.get("yaw", 0.0)), f.get("t", 0.0)
        hz, hx, hy = f["head"]
        co = np.zeros((n, NV, 3))
        for i, (x, y) in enumerate(xy):
            q = 1.0 - (x / hx) ** 2 - (y / hy) ** 2
            land = f["ground"] + hz - (1.0 - math.sqrt(q)) * 1.2 if q > 0 else f["ground"]      # on her crown, or past her on the grass
            fall = top[2] - land
            s = (t * speed + ph[i] * (fall + GAP * speed * 0.2)) % (fall + GAP * speed * 0.2)
            if rank[i] >= f.get("amount", 1.0):
                continue
            wx, wy = top[0] + x * math.cos(yaw) - y * math.sin(yaw), top[1] + x * math.sin(yaw) + y * math.cos(yaw)
            if s <= fall:
                z1 = top[2] - s
                z0 = min(top[2], z1 + LEN)
                ring = [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)]
                co[i, :4] = [(wx + a, wy + b, z0) for a, b in ring]
                co[i, 4:8] = [(wx + a, wy + b, z1) for a, b in ring]
            else:                                                                  # the tiny splash: three beads hop out
                u = (s - fall) / (GAP * speed * 0.2)
                for k in range(3):
                    a = turn[i] + 2.1 * k
                    c = np.array((wx + math.cos(a) * 0.20 * u, wy + math.sin(a) * 0.20 * u, land + 0.04 + 0.5 * u * (1 - u)))
                    co[i, 8 + 4 * k:12 + 4 * k] = c + tet * (1.0 - 0.6 * u)
        ob.data.vertices.foreach_set("co", co.ravel())
        ob.data.update()

    bpy.app.handlers.frame_change_pre.append(frame)
    return ob


BOW = tuple(tuple((v / 255.0) ** 2.2 for v in c) for c in ((255, 150, 190), (255, 196, 146), (255, 232, 116), (160, 230, 168), (116, 176, 255), (184, 158, 246)))
#     outside to inside: pastel but clear, pink, yellow and blue must be named at phone size (VP). Colours as seen (0..255), turned into light
BOW_AT = (0.14, 0.32, 0.47, 0.62, 0.80, 0.97)              # where each is purest across the band: the soft rim must not eat the pink


def rainbow(parent=None, x=0.0, y=0.0, r=188.0, w=20.0, up=0.87, z0=0.0, strength=0.95, n=96, bands=24):
    """a soft, wide rainbow far out over the sea: half a ring standing at (x, y), outer radius r, band w wide, `up` = how much
    flatter than a circle, its feet at z0 (the water). The set's own soft colours melt into each other, the band fades at both rims
    and toward its feet, so it never looks like a solid arch and never comes down to a friend. ob.color[3] = how strong (key 0 to 1)."""
    if "bow" not in _M:
        m = CM._mat("lc_bow", (1, 1, 1), alpha=0.5, emit=1.0)
        nt = m.node_tree
        b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "GEOMETRY", "bow"
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        nt.links.new(at.outputs["Alpha"], mu.inputs[0])
        nt.links.new(oi.outputs["Alpha"], mu.inputs[1])
        nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])      # its own light only: lit as well, it bleaches to white
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Strength"].default_value = 0.85
        nt.links.new(mu.outputs[0], b.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
        m["plain"] = [0.80, 0.62, 0.72, 0.5]
        _M["bow"] = m
    V, F, C = [], [], []
    for j in range(bands + 1):
        t = j / bands                                       # 0 outside, 1 inside
        rr = r - w * t
        k = float(np.interp(t, BOW_AT, range(len(BOW))))
        i0 = min(int(k), len(BOW) - 2)
        c = [BOW[i0][q] + (BOW[i0 + 1][q] - BOW[i0][q]) * (k - i0) for q in range(3)]
        edge = min(1.0, math.sin(math.pi * t) / 0.38) ** 0.8                 # soft at both rims
        for i in range(n + 1):
            a = math.pi * i / n
            V.append((x - rr * math.cos(a), y, z0 + up * rr * math.sin(a)))
            foot = min(1.0, math.sin(a) / 0.22) ** 1.5      # melts away toward the water
            C.append(c + [edge * foot])
    for j in range(bands):
        for i in range(n):
            q = j * (n + 1) + i
            F.append((q, q + 1, q + n + 2, q + n + 1))
    ob = CM.mesh("lc_rainbow", np.array(V), F, [_M["bow"]], parent)
    ob.data.attributes.new("bow", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(C, dtype=np.float32).ravel())
    ob.color = (1, 1, 1, strength)
    ob.visible_shadow = False
    return ob


SKY = ((0.26, 0.53, 0.95), (0.15, 0.42, 0.90))      # the day sky high up, behind the clouds: soft clear blue low, deeper above


def day_sky(parent=None, r=900.0, low=SKY[0], high=SKY[1]):
    """for the shots high up among the clouds (S18, S21), where nothing but sky is seen: a clear, somewhat deeper soft blue all
    round, so that the white cloud, its underside and the white puff stand out. (The set's own sky is almost white in its lower
    half: fine over the sea, too pale behind white.) A big ball round `parent`, lit by nothing, the same from every side."""
    m = bpy.data.materials.new("lc_day_sky")
    m.use_nodes = True
    m["toon"], m["no_haze"] = True, True
    m["plain"] = [0.42, 0.62, 0.84, 1.0]
    nt = m.node_tree
    nt.nodes.clear()
    out, em, ramp = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeValToRGB")
    tc, xyz, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(tc.outputs["Object"], xyz.inputs[0])
    nt.links.new(xyz.outputs[2], mp.inputs[0])
    mp.inputs[1].default_value, mp.inputs[2].default_value = -0.35 * r, 0.9 * r
    nt.links.new(mp.outputs[0], ramp.inputs[0])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = tuple(low) + (1.0,), tuple(high) + (1.0,)
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    d, F = CM.CS.ball(12)
    ob = CM.mesh("lc_day_sky", np.array(d) * r, F, [m], parent)
    ob.visible_shadow = False
    for k in ("visible_diffuse", "visible_glossy"):
        setattr(ob, k, False)
    return ob
