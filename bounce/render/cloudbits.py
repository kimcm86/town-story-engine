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
        m = CM._mat("lc_air", (0.93, 0.97, 1.0), alpha=0.5, emit=0.9)
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY_ADD"                     # alpha = (1 - facing) * strength, strength from the object's colour alpha
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(inv.outputs[0], mu.inputs[0])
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


def puff(parent=None, name="lc_puff", strength=0.55):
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
        for i in range(8):                                 # the stem: a slim chain, leaning a little
            z = hh * (i + 0.5) / 8
            parts.append((_ellipsoid((lean * (z / hh) ** 2 * hh, 0, z), (0.06, 0.06, hh / 13), 8, 4), 0))
        for sd, zl, ln in ((1, 0.18, 0.95), (-1, 0.12, 0.75)):                 # two long leaves from the foot
            a = sd * 0.42
            parts.append((_ellipsoid((sd * (0.10 + ln * 0.5 * math.sin(abs(a))), 0, zl + ln * 0.5 * math.cos(a)), (0.045, 0.16, ln * 0.5), 10, 6,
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
    """the loose petal lifts outward about its foot (lift 1 = 40 degrees) and falls back; it never comes off"""
    p = obs.get("petal")
    if p is None:
        return
    ax = p["out"]
    p.rotation_axis_angle = (-math.radians(40.0) * lift, ax[0], ax[1], ax[2])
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
