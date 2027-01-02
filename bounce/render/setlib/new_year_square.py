"""new_year_square: the village square of the New Year special, a bright cosy blue night (saved set; metadata in new_year_square.json).

Film 6's snow village (kids_snow_hill: its round house, trees, hills) in night colours, without the sled run; new: five snowy cottages with
warm windows, two lamps with a string of bulbs, and the CLOCK: a low wide stone foot with stairs behind it, a plump raspberry body with a gold
heart, a round cream dial with four numbers, three notches before twelve, a gold star on the top, a big winding key beside it.
Everything that moves is in the plan key "newyear" (moves/newyearplay.py); the measures are in core/newyear.py."""
import importlib.util
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

import fxlib
import sets as S
from sets import hexcol, mat

HERE = os.path.dirname(os.path.abspath(__file__))
B_ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(B_, "core"))
import newyear as N  # noqa: E402

DATA = (getattr(sys.modules.get("__main__"), "data", None) or {}).get("newyear") or {}
fxlib.SNOW = dict(fxlib.SNOW, layers=[dict(ly, n=n, r=r_) for ly, n, r_ in zip(fxlib.SNOW["layers"], (2, 8, 24), (0.028, 0.055, 0.10))])      # small flakes: big ones lay on letters and faces
GREY = bool(getattr(sys.modules.get("__main__"), "GREY", None))
REST = dict(hand=-15.0, ice=0.0, glow=0.0, key=35.0)
LAMPS = ((7.9, -6.5), (-8.3, -6.5))
PARTY = ("#FF7FB2", "#FFC93E", "#5FE39A", "#5FB4FF", "#B894FF")
POOLS = [(0.0, 3.0, 17.0, 0.50, "#C9D8F4")] + [(x, y, 9.0, 0.80) for x, y in LAMPS] + [(-8.8, -17.5, 6.0, 0.7), (9.5, -13.5, 6.0, 0.7), (0.5, -24.0, 6.0, 0.6)]      # warm light on the snow: x, y, radius, how much


def _night(c, k=1.0):
    """a day colour of film 6's hill as it looks in the blue night"""
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    v = (0.55 * r + 0.02, 0.66 * g + 0.02, 0.92 * b + 0.02)
    return "#%02X%02X%02X" % tuple(int(255 * min(1, max(0, q * k))) for q in v)


def _hill():
    sp = importlib.util.spec_from_file_location("snow_hill_for_new_year", os.path.join(HERE, "kids_snow_hill.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)

    def nmat(name, color, rough=0.6, emit=0.0, spec=0.35):
        if name == "snow_window":
            q = mat(name, "#FFD27A", 0.5, emit=1.5)
            q["toon"] = "3d"
            return q
        if name.startswith("snow_hill"):                            # one colour: where two far hills met a hard line stood in the sky
            color = "#BCC4EA"
        return mat(name, _night(color), rough, emit, spec)
    m.mat = nmat
    m._noise_mat = m.plane = lambda *a, **k: None
    m.slope_z = lambda x, y: 0.0
    m._on_slope = lambda x, y, pad=0.0: False

    class Quick(m.Blobs):
        """the same balls made by numpy (bmesh walks the whole growing mesh for every ball)"""
        def add(self, center, radii, material, segs=20, rings=12, axes=None):
            n = material.name
            if n.startswith(("snow_yard", "snow_shade", "snow_pebble", "snow_ice")):
                return
            if n.startswith("snow_drift") and self.name == "kids_snow_hill" and center[1] > -13 and math.hypot(center[0], center[1]) < 21:
                return
            if n.startswith("snow_hill"):                           # lower, more night sky for the fireworks
                radii = (radii[0], radii[1], radii[2] * 0.5)
            th = np.pi * np.arange(1, rings) / rings
            ph = 2 * np.pi * np.arange(segs) / segs
            V = np.vstack([[(0, 0, 1)], np.c_[np.outer(np.sin(th), np.cos(ph)).ravel(), np.outer(np.sin(th), np.sin(ph)).ravel(), np.repeat(np.cos(th), segs)], [(0, 0, -1)]])
            V = V * np.array(radii, float)
            V = (V if axes is None else V @ np.array(axes, float)) + np.array(center, float)
            i, e = np.arange(segs), len(V) - 1
            j = (i + 1) % segs
            tri = np.r_[np.c_[np.zeros(segs, int), 1 + i, 1 + j], np.c_[np.full(segs, e), e - segs + j, e - segs + i]]
            k = (1 + segs * np.arange(rings - 2))[:, None]
            quad = np.stack([k + i, k + segs + i, k + segs + j, k + j], -1).reshape(-1, 4)
            self.__dict__.setdefault("balls", {}).setdefault(material, []).append((V, tri, quad))

        def strip(self, *a, **k):
            return

        def sheet(self, *a, **k):
            return

        def fan(self, pts, material):
            return

        def build(self, shadows=True):
            obs = super().build(shadows)
            for m_, parts in self.__dict__.get("balls", {}).items():
                o = np.cumsum([0] + [len(p[0]) for p in parts])
                F = [f for p, k in zip(parts, o) for f in (p[1] + k).tolist() + (p[2] + k).tolist()]
                obs.append(_obj(self.name, np.vstack([p[0] for p in parts]).tolist(), F, m_, shadows))
            return obs
    m.Blobs = Quick
    return m


def _empty(name, at=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.parent = at, parent
    return e


def _obj(name, V, F, m, shadows=True, smooth=True, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(f) for f in F])
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = shadows
    ob.parent = parent
    return ob


def _outward(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _own(name, color, rough=0.75, emit=0.0, spec=0.12):
    """a colour that stays as written (the film look makes the set's other colours paler)"""
    m = mat("ny_" + name, color, rough, emit=emit, spec=spec)
    m["toon"], m["no_haze"] = "3d", True
    return m


def _lamp(name, color, strength):
    m = S.emit_mat("ny_" + name, color, strength)
    m["toon"], m["no_haze"] = "3d", True
    return m


def _lathe(name, prof, m, segs=56, axis="z", at=(0, 0, 0), parent=None, closed=False):
    """a round body: prof = [(along, radius), ...]; axis "y": it looks at the camera"""
    V, F, n = [], [], len(prof)
    for z, r in prof:
        for i in range(segs):
            a = 2 * math.pi * i / segs
            V.append((r * math.cos(a), r * math.sin(a), z) if axis == "z" else (r * math.cos(a), z, -r * math.sin(a)))
    for j in range(n if closed else n - 1):
        for i in range(segs):
            F.append((j * segs + i, j * segs + (i + 1) % segs, ((j + 1) % n) * segs + (i + 1) % segs, ((j + 1) % n) * segs + i))
    ob = _outward(_obj(name, V, F, m, parent=parent))
    ob.location = at
    return ob


def _round_prof(h0, h1, r, soft, n=5):
    """a disc from h0 to h1 with soft edges"""
    out = [(h0, 0.001), (h0, r - soft)]
    out += [(h0 + soft * (1 - math.cos(a)), r - soft + soft * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(1, n + 1))]
    out += [(h1 - soft * (1 - math.cos(a)), r - soft + soft * math.sin(a)) for a in (math.pi / 2 * (n - i) / n for i in range(n + 1))]
    return out + [(h1, 0.001)]


def _ring(name, R, q, m, axis="y", at=(0, 0, 0), flat=1.0, parent=None, segs=64):
    return _lathe(name, [(q * flat * math.sin(a), R + q * math.cos(a)) for a in (2 * math.pi * i / 14 for i in range(14))], m, segs, axis, at, parent, closed=True)


def _plate(name, pts, y0, y1, m, soft=0.05, parent=None, puff=0.0):
    """a flat shape (x, z) as a soft-edged plate between y0 and y1; puff: its front is a cushion"""
    P = np.array(pts, float)
    c = P.mean(0)
    rows, n = [], len(P)
    for y, k in ((y0, 1.0), (y1 - soft, 1.0), (y1 - 0.3 * soft, 1 - 0.3 * soft), (y1, 1 - soft)) + (((y1 + 0.6 * puff, 0.66), (y1 + puff, 0.3)) if puff else ()):
        rows += [(c[0] + (x - c[0]) * k, y, c[1] + (z - c[1]) * k) for x, z in P]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) // n - 1) for i in range(n)]
    k = len(rows)
    rows += [(c[0], y0, c[1]), (c[0], y1 + 1.1 * puff, c[1])]
    F += [(k, (i + 1) % n, i) for i in range(n)] + [(k + 1, k - n + i, k - n + (i + 1) % n) for i in range(n)]
    return _outward(_obj(name, rows, F, m, parent=parent))


def _star(r, r2=0.56, n=5, soft=5):
    """a plump star: its corners are rounded"""
    c = [(-(r if i % 2 == 0 else r * r2) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * r2) * math.cos(math.pi * i / n)) for i in range(2 * n)]
    out = []
    for i, p in enumerate(c):
        a, b = c[i - 1], c[(i + 1) % len(c)]
        k = 0.34 if i % 2 == 0 else 0.2
        p0, p1 = [(p[j] + (a[j] - p[j]) * k) for j in (0, 1)], [(p[j] + (b[j] - p[j]) * k) for j in (0, 1)]
        for q in range(soft + 1):
            u = q / soft
            out.append(tuple((1 - u) ** 2 * p0[j] + 2 * u * (1 - u) * p[j] + u * u * p1[j] for j in (0, 1)))
    return out


def _heart(k, n=48):
    """outline (x, z) of a heart, 32 k wide"""
    return [(-16 * math.sin(a) ** 3 * k, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * k) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def _capsule(w0, w1, z0, z1, n=10):
    """outline (x, z) of a round-ended bar that gets wider (w0 -> w1)"""
    return [(w0 * math.cos(a), z0 + w0 * math.sin(a)) for a in (math.pi + math.pi * i / n for i in range(n + 1))] + [(w1 * math.cos(a), z1 + w1 * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))]


def _rbox(w, h, r=0.16, n=5):
    return [(-w, -0.1), (w, -0.1)] + [(w - r + r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))] + [(-w + r - r * math.sin(a), h - r + r * math.cos(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]


def _text(s, at, h, m, parent=None, offset=0.014, depth=0.02, bevel=0.0, name="ny_num"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = s, h, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(B_), "assets", "fonts", "Fredoka-var.ttf"), check_existing=True)
    cu.offset, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = offset, depth, bevel, 3, 8
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler, ob.parent = at, (math.pi / 2, 0, math.pi), parent
    return ob


def _by_object(m, emit_color, power):
    """the material shines as strongly as the red of its object's colour says"""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    inf, sep, k = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = power
    nt.links.new(inf.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], k.inputs[0])
    b.inputs["Emission Color"].default_value = hexcol(emit_color)
    nt.links.new(k.outputs[0], b.inputs["Emission Strength"])
    return m


def _halo(name, color, strength=1.0, add=False):
    """a soft disc of light without an edge (object colour red = how much)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m["no_haze"], m["toon"] = True, "3d"
    nt = m.node_tree
    nt.nodes.clear()
    new, L = nt.nodes.new, nt.links.new
    tc, g, pw, inf, sep, mul = new("ShaderNodeTexCoord"), new("ShaderNodeTexGradient"), new("ShaderNodeMath"), new("ShaderNodeObjectInfo"), new("ShaderNodeSeparateColor"), new("ShaderNodeMath")
    g.gradient_type, pw.operation, mul.operation = "SPHERICAL", "POWER", "MULTIPLY"
    pw.inputs[1].default_value = 2.0
    tr, em, mx, out = new("ShaderNodeBsdfTransparent"), new("ShaderNodeEmission"), new("ShaderNodeMixShader"), new("ShaderNodeOutputMaterial")
    em.inputs[0].default_value, em.inputs[1].default_value = hexcol(color), strength
    L(tc.outputs["Object"], g.inputs[0]), L(g.outputs["Fac"], pw.inputs[0]), L(inf.outputs["Color"], sep.inputs[0])
    L(pw.outputs[0], mul.inputs[0]), L(sep.outputs[0], mul.inputs[1]), L(mul.outputs[0], mx.inputs[0])
    if add:                                                           # light on light: it brightens what is behind it
        ad = new("ShaderNodeAddShader")
        L(mul.outputs[0], em.inputs[1]), L(tr.outputs[0], ad.inputs[0]), L(em.outputs[0], ad.inputs[1]), L(ad.outputs[0], out.inputs[0])
        return m
    L(tr.outputs[0], mx.inputs[1]), L(em.outputs[0], mx.inputs[2]), L(mx.outputs[0], out.inputs[0])
    return m


def _streak(name, color):
    """two materials of a burst's streaks: the bright thread (pale at its head) and the soft glow round it"""
    out = []
    for glow in (False, True):
        m = bpy.data.materials.new(name + ("_glow" if glow else ""))
        m.use_nodes = True
        m["no_haze"], m["toon"] = True, "3d"
        nt = m.node_tree
        nt.nodes.clear()
        new, L = nt.nodes.new, nt.links.new
        at, mx, em, o = new("ShaderNodeAttribute"), new("ShaderNodeMix"), new("ShaderNodeEmission"), new("ShaderNodeOutputMaterial")
        at.attribute_name, mx.data_type = "head", "RGBA"
        c = np.array(hexcol(color)[:3])
        mx.inputs[6].default_value, mx.inputs[7].default_value = (*c, 1), (*(c + (np.array((1.0, 0.96, 0.86)) - c) * (0.10 if glow else 0.60)), 1)
        pw = new("ShaderNodeMath")
        pw.operation, pw.inputs[1].default_value = "POWER", 2.2
        L(at.outputs["Fac"], pw.inputs[0]), L(pw.outputs[0], mx.inputs[0]), L(mx.outputs[2], em.inputs[0])
        em.inputs[1].default_value = 1.25
        if glow:
            m.surface_render_method, m.use_backface_culling = "BLENDED", True
            lw, p2, inf, sep, k1, k2, tr, ad = (new("ShaderNode" + q) for q in ("LayerWeight", "Math", "ObjectInfo", "SeparateColor", "Math", "Math", "BsdfTransparent", "AddShader"))
            lw.inputs[0].default_value = 0.5
            p2.operation, k1.operation, k2.operation = "SUBTRACT", "POWER", "MULTIPLY"
            p2.inputs[0].default_value, k1.inputs[1].default_value = 1.0, 2.5
            L(lw.outputs["Facing"], p2.inputs[1]), L(p2.outputs[0], k1.inputs[0]), L(inf.outputs["Color"], sep.inputs[0])
            L(k1.outputs[0], k2.inputs[0]), L(sep.outputs[0], k2.inputs[1]), L(k2.outputs[0], em.inputs[1])
            L(tr.outputs[0], ad.inputs[0]), L(em.outputs[0], ad.inputs[1]), L(ad.outputs[0], o.inputs[0])
        else:
            L(em.outputs[0], o.inputs[0])
        out.append(m)
    return out


def _disc(name, r, m, at):
    V = [(0, 0, 0)] + [(math.cos(a), 0, math.sin(a)) for a in (2 * math.pi * i / 32 for i in range(32))]
    ob = _obj(name, V, [(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)], m, shadows=False)
    ob.scale, ob.location = (r, r, r), at
    return ob


def _ground():
    """one wide plane: blue snow, warm pools of light where the lamps and the windows are"""
    m = mat("ny_snow_ground", "#6E93CE", 0.95, spec=0.05)
    m["toon"] = "3d"
    nt = m.node_tree
    new, L = nt.nodes.new, nt.links.new
    geo, nz, mx = new("ShaderNodeNewGeometry"), new("ShaderNodeTexNoise"), new("ShaderNodeMix")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.16, 1.0
    L(geo.outputs["Position"], nz.inputs["Vector"])
    mx.data_type = "RGBA"
    L(nz.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = hexcol("#7FA0DA"), hexcol("#A4C2EE")
    col = mx.outputs[2]
    for x, y, r, k, *c in POOLS:
        d, mr, q = new("ShaderNodeVectorMath"), new("ShaderNodeMapRange"), new("ShaderNodeMix")
        d.operation = "DISTANCE"
        L(geo.outputs["Position"], d.inputs[0])
        d.inputs[1].default_value = (x, y, 0)
        mr.interpolation_type = "SMOOTHERSTEP"
        mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0.0, r, k, 0.0
        L(d.outputs["Value"], mr.inputs[0])
        q.data_type = "RGBA"
        L(mr.outputs[0], q.inputs[0]), L(col, q.inputs[6])
        q.inputs[7].default_value = hexcol(c[0] if c else "#F2CFA6")
        col = q.outputs[2]
    L(col, nt.nodes["Principled BSDF"].inputs["Base Color"])
    _obj("ny_snow_ground", [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], m, smooth=False)


def _cottage(B, x, y, yaw, s, wall, m, door=True):
    """a small house with round edges, a thick pillow of snow on its roof and warm windows that look toward the square"""
    a = math.radians(yaw)
    ux, fw = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    P = lambda u, f, z: (x + s * (ux[0] * u + fw[0] * f), y + s * (ux[1] * u + fw[1] * f), s * z)      # noqa: E731
    w, d, h, top = 3.1, 2.3, 3.5, 6.2

    def block(name, prof, f0, f1, mm, bev):
        V = [P(u, f, z) for f in (f0, f1) for u, z in prof]
        n = len(prof)
        ob = _outward(_obj(name, V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mm))
        q = ob.modifiers.new("soft", "BEVEL")
        q.width, q.segments, q.limit_method = bev * s, 4, "ANGLE"
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    block("ny_house", [(-w, -0.2), (w, -0.2), (w, h), (0, top - 0.25), (-w, h)], -d, d, wall, 0.28)
    t = 0.75
    block("ny_roof", [(-w - 0.75, h - 0.75), (0, top - 0.1), (w + 0.75, h - 0.75), (w + 0.75, h - 0.75 + t), (0, top + t + 0.1), (-w - 0.75, h - 0.75 + t)], -d - 0.55, d + 0.55, m["cap"], 0.33)
    block("ny_chimney", [(1.2, 4.0), (2.1, 4.0), (2.1, 7.0), (1.2, 7.0)], -0.9, 0.0, m["stone"], 0.15)
    B.add(P(1.65, -0.45, 7.05), (0.75 * s, 0.7 * s, 0.32 * s), m["cap"], segs=18, rings=8)
    ax = ((ux[0], ux[1], 0), (fw[0], fw[1], 0), (0, 0, 1))
    for u, z, r in [(1.55, 2.1, 0.8), (0, 4.35, 0.55)] + ([] if door else [(-1.55, 2.1, 0.8)]):
        B.add(P(u, d, z), (r * 1.16 * s, 0.16 * s, r * 1.16 * s), m["wood"], segs=24, rings=10, axes=ax)
        B.add(P(u, d + 0.07, z), (r * s, 0.14 * s, r * s), m["window"], segs=24, rings=10, axes=ax)
        B.bar(P(u - r * 0.93, d + 0.22, z), P(u + r * 0.93, d + 0.22, z), 0.055 * s, m["wood"])
        B.bar(P(u, d + 0.22, z - r * 0.93), P(u, d + 0.22, z + r * 0.93), 0.055 * s, m["wood"])
        B.add(P(u, d + 0.15, z - r * 1.08), (r * 1.1 * s, 0.34 * s, 0.17 * s), m["cap"], segs=16, rings=8, axes=ax)
    if door:
        B.add(P(-1.3, d, 0.0), (0.95 * s, 0.2 * s, 2.5 * s), m["wood"], segs=24, rings=14, axes=ax)
        B.add(P(-1.3, d + 0.05, 0.0), (0.78 * s, 0.2 * s, 2.25 * s), m["door"], segs=24, rings=14, axes=ax)
        B.add(P(-0.85, d + 0.28, 1.05), (0.1 * s,) * 3, m["window"], segs=10, rings=6)
    for i in range(7):
        B.add(P(-w - 0.5 + (2 * w + 1.0) * i / 6, d + 0.25, 0.0), (0.85 * s, 0.6 * s, (0.34 + 0.16 * (i % 2)) * s), m["cap"], segs=16, rings=8)


# ------------------------------------------------------------------ the clock
class Clock:
    def __init__(self, m, Blobs):
        self.m = m
        y1, hy, dial = N.DIAL_Y, N.HAND_Y, (0, 0, N.DIAL_Z)
        gold, body, stone = m["gold"], m["body"], m["stone"]
        _lathe("ny_foot", [(-0.1, 0.001), (-0.1, N.BASE_R), (0.16, N.BASE_R), (0.27, N.BASE_R - 0.05), (N.BASE_H, N.BASE_R - 0.2), (N.BASE_H, 0.001)], stone)
        B = Blobs("ny_clock_snow")
        for k in range(22):                                          # snow lies round the edge of the foot, it does not cover it
            a = 2 * math.pi * k / 22
            if -0.1 < math.sin(a) < 0.6 and math.cos(a) < 0:         # free where the winding key's tongue leaves
                continue
            r = 0.30 + 0.13 * ((k * 7) % 5) / 4
            B.add((N.BASE_R * 1.03 * math.cos(a), N.BASE_R * 1.03 * math.sin(a), 0.02), (r * 1.35, r * 1.35, r * 0.62), m["cap"], segs=14, rings=8)
        for h, y, w in N.STEPS:
            _plate("ny_step", _rbox(w, h), y - 0.62, y + 0.62, stone)
            B.add((w * 0.72, y - 0.1, h), (0.5, 0.35, 0.12), m["cap"], segs=14, rings=6)
            B.add((-w * 0.78, y + 0.05, h), (0.42, 0.33, 0.11), m["cap"], segs=14, rings=6)
        self.body = _lathe("ny_body", [(z, N.body_r(z)) for z in np.linspace(0.34, 3.3, 24)], body)
        for z, q in ((0.50, 0.12), (2.96, 0.10)):
            _ring("ny_band", N.body_r(z) + 0.02, q, gold, "z", (0, 0, z))
        self.heart = _plate("ny_heart", [(x, z + 1.72) for x, z in _heart(0.036)], N.body_r(1.7) - 0.5, N.body_r(1.7) + 0.02, m["gold_glow"], 0.06, puff=0.14)
        self.drum = _lathe("ny_drum", _round_prof(-y1, y1, N.DIAL_R, 0.24, 6), body, 72, "y", dial)
        _ring("ny_rim", N.DIAL_R - 0.17, 0.17, gold, "y", (0, y1 - 0.02, N.DIAL_Z), 0.8, segs=80)
        self.face = _lathe("ny_face", [(y1 + 0.03, 0.001), (y1 + 0.03, N.DIAL_R - 0.22)], m["cream"], 72, "y", dial)
        for s, a in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
            q, r = math.radians(a), 1.36 if a else 1.42
            _text(s, (-math.sin(q) * r, y1 + 0.05, N.DIAL_Z + math.cos(q) * r), 0.60 if a else 0.70, m["navy"])
        for h in (1, 2, 4, 5, 7, 8):
            q = math.radians(30 * h)
            _lathe("ny_dot", _round_prof(0, 0.05, 0.085, 0.03, 3), gold, 16, "y", (-math.sin(q) * 1.45, y1 + 0.02, N.DIAL_Z + math.cos(q) * 1.45))
        for k in (-3, -2, -1):                                       # the notches the big hand jumps over
            e = _empty("ny_notch", dial)
            e.rotation_euler = (0, -math.radians(k * N.NOTCH), 0)
            _plate("ny_notch", _capsule(0.07, 0.07, 1.42, 1.70), y1 + 0.02, y1 + 0.10, m["coral"], 0.03, parent=e)
        self.hands = []
        for name, L, w, y, mm in (("small", N.HOUR, 0.19, hy - 0.10, m["navy"]), ("big", N.MINUTE, 0.115, hy, m["coral"])):
            e = _empty("ny_hand_" + name, dial)
            tip = w * 1.9
            _plate("ny_hand", _capsule(w * 0.95, w * 0.95, -0.28, L - 2.4 * tip), y - 0.05, y + 0.05, mm, 0.03, parent=e)
            _plate("ny_hand", [(x, z + L - 1.45 * tip) for x, z in _star_tip(tip)], y - 0.05, y + 0.06, mm, 0.05, parent=e)
            self.hands.append(e)
        _lathe("ny_hub", _round_prof(0, 0.22, 0.20, 0.09, 4), gold, 24, "y", (0, hy - 0.08, N.DIAL_Z))
        _lathe("ny_cap", [(0, 0.43), (0.10, 0.41), (0.18, 0.27), (0.3, 0.16), (0.5, 0.14)], gold, 24, at=(0, 0, N.DIAL_Z + N.DIAL_R - 0.04))
        st = _empty("ny_star_top", (0, 0, N.STAR_Z))
        self.stars = []
        for sg in (1, -1):
            o = _plate("ny_star", _star(N.STAR_R), 0.0, 0.10, m["star"], 0.08, parent=st, puff=0.16)
            o.scale = (1, sg, 1)
            self.stars.append(o)
        for a, rr in ((28, 0.44), (-31, 0.40), (47, 0.34), (-50, 0.36), (62, 0.25), (-66, 0.25)):   # snow on the shoulders of the dial
            q = math.radians(a)
            B.add((-math.sin(q) * (N.DIAL_R - 0.03), -0.05, N.DIAL_Z + math.cos(q) * (N.DIAL_R - 0.03)), (rr * 1.25, 0.50, rr * 0.45), m["cap"], segs=18, rings=10,
                  axes=((math.cos(q), 0, math.sin(q)), (0, 1, 0), (-math.sin(q), 0, math.cos(q))))
        B.build()
        self._key()
        self._ice()
        self.halo = _disc("ny_halo", 5.2, _halo("ny_halo_warm", "#FFC56B"), (0, -0.75, N.DIAL_Z))
        L = bpy.data.lights.new("ny_glow", "POINT")
        L.color, L.use_shadow, L.shadow_soft_size = hexcol("#FFC27A")[:3], False, 1.5
        self.light = bpy.data.objects.new("ny_glow", L)
        bpy.context.scene.collection.objects.link(self.light)
        self.light.location = (0, 2.6, 4.4)

    def _key(self):
        m, (kx, ky), n = self.m, N.KEY, 20
        ang, L = math.atan2(ky, kx), math.hypot(kx, ky)               # the stone tongue: from under the foot to a round end below the key
        ux, uy = math.cos(ang), math.sin(ang)
        out = [(1.0, 0.95)] + [(L + 0.95 * math.sin(a), 0.95 * math.cos(a)) for a in (math.pi * i / n for i in range(n + 1))] + [(1.0, -0.95)]
        V = []
        for z, k in ((-0.1, 1.0), (0.17, 1.0), (0.25, 0.97), (0.29, 0.90)):
            V += [(ux * u - uy * w * k, uy * u + ux * w * k, z) for u, w in ((L + (u - L) * k if u > L else u, w) for u, w in out)]
        q = len(out)
        _outward(_obj("ny_tongue", V, [(j * q + i, (j + 1) * q + i, (j + 1) * q + (i + 1) % q, j * q + (i + 1) % q) for j in range(3) for i in range(q)] + [tuple(range(3 * q, 4 * q))], m["stone"]))
        _lathe("ny_socket", [(0.2, 0.62), (0.42, 0.60), (0.52, 0.5), (0.58, 0.34), (0.95, 0.30), (1.02, 0.22), (1.02, 0.001)], m["body"], 32, at=(kx, ky, 0))
        _ring("ny_band", 0.60, 0.07, m["gold"], "z", (kx, ky, 0.34), segs=32)
        e = self.key = _empty("ny_key", (kx, ky, 0))
        _lathe("ny_shaft", [(0.9, 0.15), (N.KEY_Z + 0.35, 0.15), (N.KEY_Z + 0.48, 0.10), (N.KEY_Z + 0.52, 0.001)], m["gold"], 20, parent=e)
        for sg in (1, -1):                                           # two loops, flat to the front and the back: room for two hands each
            V, F, nu, nv = [], [], 48, 12
            for i in range(nu):
                a = 2 * math.pi * i / nu
                cx, cz = 0.70 * math.cos(a), N.KEY_HZ * (1.0 + 0.12 * math.cos(a)) * math.sin(a)
                nx, nz = math.cos(a) / 0.70, math.sin(a) / N.KEY_HZ
                ln = math.hypot(nx, nz)
                for j in range(nv):
                    b = 2 * math.pi * j / nv
                    V.append((sg * (0.82 + cx + 0.17 * math.cos(b) * nx / ln), 0.14 * math.sin(b), N.KEY_Z + cz + 0.17 * math.cos(b) * nz / ln))
            F = [(i * nv + j, i * nv + (j + 1) % nv, ((i + 1) % nu) * nv + (j + 1) % nv, ((i + 1) % nu) * nv + j) for i in range(nu) for j in range(nv)]
            _outward(_obj("ny_wing", V, F, m["gold"], parent=e))

    def _ice(self):
        m, r = self.m, random.Random(5)
        small, big = self.hands
        self.cicles, self.frost, self.glints = [], [], []

        def cicle(x, y, z, L, w, parent=None, late=0.0):
            ob = _lathe("ny_icicle", [(0.06, w * 0.7), (0.0, w), (-0.18 * L, w * 0.86), (-0.45 * L, w * 0.55), (-0.75 * L, w * 0.28), (-0.95 * L, w * 0.10), (-L, 0.001)], m["ice"], 12, at=(x, y, z), parent=parent)
            ob.visible_shadow = False
            self.cicles.append((ob, late))
        for k in range(17):                                          # a fringe along the lower half of the rim
            a, R = math.radians(98 + 164 * k / 16), N.DIAL_R - 0.10
            cicle(-math.sin(a) * R, N.DIAL_Y + 0.02 + 0.05 * (k % 2), N.DIAL_Z + math.cos(a) * R, r.uniform(0.38, 0.55) + 0.42 * (k % 3 == 1), r.uniform(0.10, 0.145), late=r.random())
        for par, L, w in ((big, N.MINUTE, 0.20), (small, N.HOUR, 0.21)):
            V, nu, nv = [], 30, 14                                    # a lumpy coat of ice round the hand, a little see-through
            y = N.HAND_Y if par is big else N.HAND_Y - 0.10
            for i in range(nu + 1):
                u = i / nu
                q = w * (0.80 + 0.75 * u) * (1 + 0.14 * math.sin(19 * u + 1) + 0.08 * math.sin(37 * u)) * min(1, 3.0 * math.sqrt(max(1e-4, u * (1 - u))))
                V += [(q * math.cos(b), y + 0.62 * q * math.sin(b), -0.34 + (L + 0.44) * u) for b in (2 * math.pi * j / nv for j in range(nv))]
            o = _outward(_obj("ny_ice_coat", V, [(i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j) for i in range(nu) for j in range(nv)], m["ice_coat"], shadows=False, parent=par))
            self.frost.append((o, y))
        for z, L, sg in ((1.12, 0.42, 1), (1.05, 0.34, -1), (0.86, 0.30, 1), (0.60, 0.40, -1), (0.50, 0.34, 1), (0.28, 0.26, -1)):
            cicle(sg * 0.15, N.HAND_Y + 0.05, z, L, 0.08, parent=big, late=r.random())
        for k in range(9):                                           # frost flowers on the dial near the rim
            a = math.radians((k * 41 + 200) % 360)
            o = _plate("ny_frost", _star(0.17 + 0.05 * (k % 3), 0.34, 6, 3), 0, 0.02, m["frost"], 0.02)
            o.location = (-math.sin(a) * 1.68, N.DIAL_Y + 0.05, N.DIAL_Z + math.cos(a) * 1.68)
            self.cicles.append((o, 0.5 + 0.5 * r.random()))
        for k, (x, z, s, par) in enumerate(((0.02, 1.28, 0.34, big), (-0.18, 0.72, 0.22, big), (0.16, 0.95, 0.20, big), (1.55, -1.15, 0.26, None), (-1.72, -0.72, 0.28, None), (0.5, -1.85, 0.22, None), (-0.05, 0.45, 0.2, small))):
            g = [((1.0 if i % 2 == 0 else 0.16) * math.sin(math.pi * i / 4), 0, (1.0 if i % 2 == 0 else 0.16) * math.cos(math.pi * i / 4)) for i in range(8)]
            o = _obj("ny_glint", [(0, 0, 0)] + g, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], m["glint"], shadows=False, smooth=False, parent=par)
            o.location = (x, N.HAND_Y + 0.27, z if par else N.DIAL_Z + z)
            self.glints.append((o, s, k))

    def set(self, f, t):
        small, big = self.hands
        big.rotation_euler = (0, -math.radians(f["hand"]), 0)
        small.rotation_euler = (0, -math.radians(f["hand"] * 0.1), 0)
        self.key.rotation_euler = (0, 0, math.radians(f["key"]))
        ice, glow = min(1.0, max(0.0, f["ice"])), min(1.0, max(0.0, f["glow"]))
        for o, late in self.cicles:
            u = min(1.0, max(0.0, ice * 1.5 - 0.5 * late))
            o.hide_render = u < 0.03
            o.scale = (0.45 + 0.55 * u, 0.45 + 0.55 * u, max(0.02, u)) if o.name.startswith("ny_icicle") else (max(0.02, u),) * 3
        for o, y in self.frost:
            o.hide_render = ice < 0.03
            k = 0.55 + 0.45 * ice
            o.scale, o.location = (k, k, 0.9 + 0.1 * ice), (0, y * (1 - k), 0)
            o.color = (1, 1, 1, min(1.0, 1.6 * ice))
        for o, s, k in self.glints:
            v = max(0.0, math.sin(2.1 * t + 1.9 * k)) ** 3 * min(1.0, 1.5 * ice)
            o.hide_render = v < 0.05
            o.scale = (s * (0.35 + v),) * 3
        for o in (self.face, self.heart, self.body, self.drum, *self.stars):
            q = 0.28 + 0.72 * glow                                 # never quite dark: the dial stays cream and readable in the blue night
            o.color = (q, q, q, 1)
        self.halo.color, self.halo.hide_render = (0.75 * glow,) * 3 + (1,), glow < 0.02 or GREY
        self.light.data.energy = 90.0 + 470.0 * glow


def _star_tip(tip):
    """the big drop-shaped end of a hand, its point up"""
    out = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        z = math.cos(a)
        out.append((1.12 * tip * math.sin(a) * (1 - 0.42 * max(0, z)), tip * (1.35 * z if z > 0 else 0.95 * z)))
    return out


# ------------------------------------------------------------------ the sky: fireworks, letters; a heart
def _ball(n=8, r=5):
    th, ph = np.pi * np.arange(1, r) / r, 2 * np.pi * np.arange(n) / n
    V = np.vstack([[(0, 0, 1)], np.c_[np.outer(np.sin(th), np.cos(ph)).ravel(), np.outer(np.sin(th), np.sin(ph)).ravel(), np.repeat(np.cos(th), n)], [(0, 0, -1)]])
    F, e = [], len(V) - 1
    for i in range(n):
        j = (i + 1) % n
        F += [(0, 1 + i, 1 + j), (e, e - n + j, e - n + i)] + [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + j, 1 + k * n + j) for k in range(r - 2)]
    return V, F


def _smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


class Trails:
    """glowing streaks: each a thin tube along the way its head has flown, thick at the pale head and thin at the coloured tail; a wide soft copy round it is its glow"""
    M, K = 9, 5

    def __init__(self, n, m, glow):
        self.n, M, K = n, self.M, self.K
        F = []
        for i in range(n):
            o = i * (M * K + 1)
            F += [(o + r * K + j, o + r * K + (j + 1) % K, o + (r + 1) * K + (j + 1) % K, o + (r + 1) * K + j) for r in range(M - 1) for j in range(K)]
            F += [(o + M * K, o + (j + 1) % K, o + j) for j in range(K)]
        self.obs = []
        for mm in (m, glow):
            ob = _obj("ny_trails", [(0, 0, -60)] * (n * (M * K + 1)), F, mm, shadows=False)
            h = np.append(np.repeat(1 - np.arange(M) / (M - 1), K), 1.0)
            ob.data.attributes.new("head", "FLOAT", "POINT").data.foreach_set("value", np.tile(h, n).astype(np.float32))
            self.obs.append(ob)

    def put(self, P, w, k):
        """P[n, M, 3] from head to tail, w[n] half widths, k = how bright the glow is"""
        on = bool(np.any(w > 1e-3))
        T = np.gradient(P, axis=1)
        T /= np.linalg.norm(T, axis=2)[..., None] + 1e-6
        A = np.cross(T, (0.0, 1.0, 0.0))
        A /= np.linalg.norm(A, axis=2)[..., None] + 1e-6
        B = np.cross(T, A)
        ph = 2 * np.pi * np.arange(self.K) / self.K
        ring = A[:, :, None] * np.cos(ph)[:, None] + B[:, :, None] * np.sin(ph)[:, None]
        u = np.arange(self.M) / (self.M - 1)
        for ob, wide in zip(self.obs, (1.0, 3.6)):
            r = w[:, None] * wide * (1 - u) ** 0.75
            V = P[:, :, None] + ring * r[..., None, None]
            tip = P[:, 0] - T[:, 0] * (w * wide * 0.8)[:, None]
            ob.data.vertices.foreach_set("co", np.concatenate([V.reshape(self.n, -1, 3), tip[:, None]], 1).astype(np.float32).ravel())
            ob.data.update()
            ob.hide_render = not on or (wide > 1 and GREY)
            ob.color = (k,) * 3 + (1,)


def _shape(kind, n, r):
    """the ways the heads of a burst fly: a ball, or the outline of a heart or a star that looks at the camera"""
    if kind in ("heart", "star"):
        a = np.array(_heart(1 / 17, 96) if kind == "heart" else _star(1.0, 0.5, 5, 6), float)[:, :2]
        a = np.vstack([a, a[:1]])
        q = np.append(0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1)))
        v = np.linspace(0, q[-1], n, endpoint=False)
        return np.c_[np.interp(v, q, a[:, 0]), r.normal(0, 0.02, n), np.interp(v, q, a[:, 1])]
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, i * 2.39996 + r.uniform(0, 6)
    h = np.sqrt(1 - z * z)
    return (np.c_[h * np.cos(a), 0.55 * h * np.sin(a), z] + r.normal(0, 0.03, (n, 3))) * r.uniform(0.92, 1.06, (n, 1))


class Burst:
    """a splendid soft burst: streaks fly out of a warm bright heart, slow down, and their heads sink slowly with trails behind them. No flash, no smoke"""
    LIFE = 3.2

    def __init__(self, e, mats, halo, core):
        self.e, r = e, np.random.default_rng(int(e.get("seed", 1)) * 101 + 3)
        col, self.kind = int(e.get("color", 0)) % 5, e.get("kind", "round")
        shaped = self.kind in ("heart", "star")
        self.drag, self.sink = (2.3, 0.035) if shaped else (1.75, 0.11)
        self.parts = []
        for shell, n, c, big in (((1.0, 40, col, 1.25), (0.60, 22, col, 0.9)) if shaped else ((1.0, 44, col, 1.0), (0.62, 22, (col + 1) % 5, 0.9))):
            self.parts.append((Trails(n, *mats[c]), _shape(self.kind, n, r) * shell, big * r.uniform(0.85, 1.15, n), r.uniform(0.80, 1.0, n)))
        self.halo, self.core = _disc("ny_halo_fw", 1.0, halo[col], e["at"]), _disc("ny_core_fw", 1.0, core, e["at"])
        self.col, self.shaped, self.light = col, shaped, 0.0

    def set(self, t):
        a, R, c = t - float(self.e.get("t", 0)), float(self.e.get("r", 4.0)), np.array(self.e["at"], float)
        live, D = 0 <= a < self.LIFE, self.drag
        for tr, d, big, life in self.parts:
            if not live:
                for ob in tr.obs:
                    ob.hide_render = True
                continue
            lag = min(a, 0.30 + 0.22 * a if self.shaped else 0.52 + 0.40 * a)
            b = a - lag * np.arange(tr.M) / (tr.M - 1)                        # the ages of the places the trail goes through
            g = 1 - np.exp(-D * b)
            P = c + R * d[:, None, :] * g[None, :, None] + np.array((0, 0, -self.sink * R)) * ((b - g / D) * (1 + 0.35 * b))[None, :, None]
            out = 1 - _smooth((a - 0.36 * self.LIFE * life) / (0.52 * self.LIFE * life))
            tr.put(P, (0.027 if self.shaped else 0.023) * R * big * _smooth(a / 0.15) * out, float(0.5 * (1 - _smooth((a - 1.3) / 1.8))))
        k = 0.0 if not live else float(_smooth(a / 0.30) * (1 - _smooth((a - 0.5) / 2.0)))
        h = 0.0 if not live else float(_smooth(a / 0.22) * (1 - _smooth((a - 0.35) / 1.25)))
        self.light = k * R
        self.halo.hide_render, self.halo.color, self.halo.scale = k < 0.01 or GREY, (0.50 * k,) * 3 + (1,), (R * 1.45,) * 3
        self.core.hide_render, self.core.color, self.core.scale = h < 0.01, (0.9 * h,) * 3 + (1,), (R * (0.16 + 0.16 * h),) * 3


class FireLight:
    """the colours of the bursts on snow and faces: one soft light without shadows, changing slowly"""
    def __init__(self):
        L = bpy.data.lights.new("ny_fire", "SUN")
        L.use_shadow, L.specular_factor, L.angle = False, 0.0, 1.0
        self.ob = bpy.data.objects.new("ny_fire", L)
        bpy.context.scene.collection.objects.link(self.ob)
        self.ob.rotation_euler = (math.radians(-38), 0, 0)                     # from above and a little from the front (the camera stands at +y)
        self.cols = [np.array(hexcol(c)[:3]) for c in PARTY]

    def set(self, bursts):
        w = sum(b.light for b in bursts)
        self.ob.hide_render = w < 0.01
        if w >= 0.01:
            c = sum(self.cols[b.col] * b.light for b in bursts) / w
            self.ob.data.color = tuple((c / c.max()) ** 1.8)                       # mixed colours go grey: this keeps them a colour
            self.ob.data.energy = 1.25 * (1 - math.exp(-w / 9.0))


class Title:
    """big soft letters, each an own object: a warm glossy body, a navy edge behind it (readable before any burst), snow on its upper edges"""
    def __init__(self, e, m):
        self.e, h, self.parts = e, float(e.get("h", 3.0)), []
        lines = e.get("lines", ["HAPPY", "NEW YEAR", "2027"])
        scale = e.get("scale") or [1.0] * len(lines)
        x0, y0, z0 = e["at"]
        size = h / 0.70                                              # Fredoka's capitals are 0.70 of the size
        zs, tot = [], sum(scale) * h + (len(lines) - 1) * 0.30 * h
        z = tot / 2
        for s in scale:
            zs.append(z - s * h / 2)
            z -= s * h + 0.30 * h
        no = 0
        for li, (ln, s) in enumerate(zip(lines, scale)):
            wd = []
            for c in ln:                                             # widths of the letters, measured one by one
                if c == " ":
                    wd.append(0.24 * size * s)
                    continue
                o = _text(c, (0, 0, 0), size * s, m["title0"], name="ny_measure")
                bpy.context.view_layer.update()
                wd.append(o.dimensions[0] + 0.155 * size * s)
                bpy.data.objects.remove(o)
            u = -sum(wd) / 2
            for c, w in zip(ln, wd):
                if c != " ":
                    p = _empty("ny_letter", (x0 - (u + w / 2), y0, z0 + zs[li]))
                    q = size * s
                    col = m["title%d" % (li if li == 2 else 0)]
                    made = [_text(c, (0, 0, 0), q, col, p, 0.030 * q, 0.07 * q, 0.035 * q, "ny_title"),
                            _text(c, (0, -0.14 * q, -0.012 * q), q, m["title_edge"], p, 0.085 * q, 0.02 * q, 0.02 * q, "ny_title_edge"),
                            _text(c, (0, -0.035 * q, 0.042 * q), q, m["title_snow"], p, 0.030 * q, 0.07 * q, 0.030 * q, "ny_title_snow")]
                    for o in made:                                   # each letter stands on its own middle
                        bpy.context.view_layer.update()
                        bb = [v[0] for v in o.bound_box]
                        o.location[0] += (min(bb) + max(bb)) / 2
                        o.visible_shadow = False
                    self.parts.append((p, no, li))
                    no += 1
                u += w

    def set(self, t):
        t0, out = float(self.e.get("t", 0)), 1 - float(_smooth((t - float(self.e.get("until", 99))) / 0.4))
        for p, k, li in self.parts:
            a = t - t0 - 0.05 * k
            v = 0.0 if a <= 0 else 1 - math.exp(-9 * a) * math.cos(13 * a)      # up with a little bounce, then still, breathing a hair
            v *= out * (1 + 0.012 * math.sin(2.2 * t - 0.5 * k))
            p.scale = (max(0.001, v),) * 3
            for o in p.children:
                o.hide_render = v < 0.01


def _stars(m):
    """a few soft stars"""
    r, V, F = np.random.default_rng(8), [], []
    for _ in range(150):
        az, el, D = math.radians(r.uniform(-60, 60)), 4 + 50 * r.random() ** 1.3, 59.0
        c = np.array((D * math.sin(az), -D * math.cos(az), el))
        s, k = D * r.choice((0.0012, 0.0019, 0.0030), p=(0.6, 0.3, 0.1)), len(V)
        V += [c] + [c + s * np.array((math.cos(a), 0, math.sin(a))) for a in (math.pi * i / 4 for i in range(8))]
        F += [(k, k + 1 + i, k + 1 + (i + 1) % 8) for i in range(8)]
    _obj("ny_stars", V, F, m, shadows=False, smooth=False)


def _backdrop():
    """low soft hills close behind the houses, and the deep night sky right above them: from a high camera the far snow looked like a sea"""
    az = np.radians(np.linspace(-125, 125, 126))
    def wall(name, R, z, m):
        V = [(R * math.sin(a), -R * math.cos(a), h) for h_ in z for a, h in zip(az, h_)]
        n = len(az)
        return _obj(name, V, [(r * n + i + 1, r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1) for r in range(len(z) - 1) for i in range(n - 1)], m, shadows=False)
    top = lambda p, a, b: a + b * (0.6 * np.sin(5.0 * az + p) + 0.4 * np.sin(11.0 * az + 2 * p))      # noqa: E731
    for i, (R, a, b, c) in enumerate(((52.0, 2.0, 0.9, "#8EA8E4"), (55.0, 3.9, 1.3, "#6C86CC"))):
        t = top(1.3 + 2.1 * i, a, b)
        wall("ny_far_hill%d" % i, R, [0 * az - 1, t * 0.7, t], _own("far_hill%d" % i, c, 0.95))
    m = S.emit_mat("ny_night", "#FFFFFF", 1.0)
    m["toon"], m["no_haze"] = "3d", True
    nt = m.node_tree
    geo, sep, mr, ramp = (nt.nodes.new("ShaderNode" + q) for q in ("NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB"))
    mr.inputs[2].default_value = 40.0
    nt.links.new(geo.outputs["Position"], sep.inputs[0]), nt.links.new(sep.outputs[2], mr.inputs[0]), nt.links.new(mr.outputs[0], ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position, el[0].color, el[1].position, el[1].color = 0.05, hexcol("#4560C4"), 1.0, hexcol("#141C5C")
    for p, c in ((0.20, "#2F46A6"), (0.45, "#1F2F84")):
        el.new(p).color = hexcol(c)
    for n in nt.nodes:
        if n.type == "EMISSION":
            nt.links.new(ramp.outputs[0], n.inputs[0])
    wall("ny_night", 60.0, [0 * az - 1, 0 * az + 30, 0 * az + 90], m)


def ground_kind(x, y):
    return "snow"


def build(rng, lk):
    mod = _hill()
    Blobs = mod.Blobs
    mod.build(rng, lk)
    _ground()
    m = dict(cap=_own("cap", "#B9D0F2", 0.95), stone=_own("stone", "#8C93BE", 0.9), wood=_own("wood", "#6B4A4E", 0.85), door=_own("door", "#C9566B"),
             window=_own("window", "#FFD27A", 0.5, emit=1.5), body=_own("body", "#D9486A", 0.55, spec=0.25), gold=_own("gold", "#FFC24A", 0.45, spec=0.3), cream=_own("cream", "#FFF3DC", 0.9),
             navy=_own("navy", "#2B3670", 0.7), coral=_own("coral", "#F0603A", 0.6), pole=_own("pole", "#4A4F86", 0.8), gold_glow=_own("gold_glow", "#FFC24A", 0.45, spec=0.3),
             star=_own("star", "#FFC93C", 0.45, spec=0.3), ice=_own("ice", "#BFEFFF", 0.15, emit=0.28, spec=0.6), ice_coat=_own("ice_coat", "#C6F2FF", 0.12, emit=0.30, spec=0.6),
             frost=_own("frost", "#D8F6FF", 0.8, emit=0.35), glint=_lamp("glint", "#FFFFFF", 1.5), title0=_own("title0", "#FFB02E", 0.22, emit=0.42, spec=0.5),
             title2=_own("title2", "#FF6F7D", 0.22, emit=0.42, spec=0.5), title_edge=_own("title_edge", "#232A66", 0.9), title_snow=_own("title_snow", "#F4F9FF", 0.9, emit=0.35),
             heart=_own("kiss", "#FF5C8A", 0.3, emit=0.5, spec=0.4))
    for k, c, p in (("gold_glow", "#FFC24A", 0.75), ("star", "#FFD45C", 0.95), ("cream", "#FFDFA0", 0.32), ("body", "#FF6A5A", 0.20)):
        _by_object(m[k], c, p)
    nt = m["ice_coat"].node_tree
    m["ice_coat"].surface_render_method, m["ice_coat"].use_backface_culling = "BLENDED", True
    inf, k_ = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeMath")
    k_.operation, k_.inputs[1].default_value = "MULTIPLY", 0.30
    nt.links.new(inf.outputs["Alpha"], k_.inputs[0])
    nt.links.new(k_.outputs[0], nt.nodes["Principled BSDF"].inputs["Alpha"])
    H = Blobs("ny_houses")
    walls = [_own("wall%d" % i, c, 0.9) for i, c in enumerate(("#7F6FB8", "#5F86B8", "#A0658F", "#6C7FC2"))]
    for i, (x, y, yaw, s, d) in enumerate(((9.6, -18.0, 16, 1.25, True), (1.6, -31.0, 4, 1.35, False), (-19.5, -24.0, -22, 1.3, True), (21.5, -27.0, 24, 1.35, False), (-5.5, -44.0, -4, 1.4, False))):
        _cottage(H, x, y, yaw, s, walls[i % 4], m, d)
    bulb = [_lamp("bulb%d" % i, c, 1.35) for i, c in enumerate(("#FFD98A", "#FFB38A", "#FFE9B8"))]
    lamp, glow = _lamp("lamp", "#FFE0A0", 1.45), _halo("ny_halo_lamp", "#FFC47A")
    for x, y in LAMPS:
        H.taper((x, y, 0), [(0.0, 0.42), (0.25, 0.36), (0.45, 0.17), (6.6, 0.13), (6.75, 0.34), (6.9, 0.34)], m["pole"])
        H.add((x, y, 7.45), (0.66, 0.66, 0.72), lamp, segs=24, rings=14)
        H.add((x, y, 8.12), (0.72, 0.72, 0.28), m["cap"], segs=20, rings=8)
        H.add((x, y, 0.0), (0.9, 0.9, 0.32), m["cap"], segs=16, rings=8)
        _disc("ny_halo_l", 2.6, glow, (x, y + 0.7, 7.45)).color = (0.42,) * 3 + (1,)
    (ax, ay), (bx, by) = LAMPS

    def rope(u):
        return ax + (bx - ax) * u, ay + (by - ay) * u - 0.25, 6.65 - 1.55 * (1 - (2 * u - 1) ** 2)
    for k in range(26):                                              # the string of bulbs between the lamps, behind the clock
        H.bar(rope(k / 26), rope((k + 1) / 26), 0.035, m["pole"], segs=5)
        if k % 2:
            q = rope(k / 26)
            H.add((q[0], q[1], q[2] - 0.24), (0.17, 0.17, 0.22), bulb[(k // 2) % 3], segs=12, rings=8)
    H.build()
    _stars(_lamp("star_sky", "#DCE6FF", 0.9))
    _backdrop()
    clock = Clock(m, Blobs)
    sky, fire = [], None
    if DATA.get("fireworks"):
        spark, hm, core = [_streak("ny_spark%d" % i, c) for i, c in enumerate(PARTY)], [_halo("ny_halo_s%d" % i, c, add=True) for i, c in enumerate(PARTY)], _halo("ny_core", "#FFF1CC", add=True)
        sky, fire = [Burst(e, spark, hm, core) for e in DATA["fireworks"]], FireLight()
    bursts = list(sky)
    sky += ([Title(DATA["title"], m)] if DATA.get("title") else [])
    drops = [(_lathe("ny_drop", [(-0.13, 0.001), (-0.11, 0.07), (-0.04, 0.115), (0.04, 0.10), (0.14, 0.045), (0.24, 0.001)], m["ice"], 16), *q) for q in DATA.get("drops", [])]
    hearts = [(_plate("ny_kiss", _heart(1 / 32), -0.06, 0.06, m["heart"], 0.08, puff=0.12), e) for e in DATA.get("hearts", [])]
    lump_m, kiss_m = _own("lump", "#E9F2FF", 0.95), _lamp("wink", "#FFF0B0", 1.5)
    lumps = []
    for q in DATA.get("lumps", []):
        r = random.Random(int(q[0] * 100) + int(q[1] * 10))
        V, F = _ball(16, 9)
        V = V * (1 + 0.07 * np.sin(4 * V[:, :1] + 2) + 0.06 * np.cos(5 * V[:, 1:2]))
        whole = _obj("ny_lump", V, F, lump_m)
        bits = [(_obj("ny_crumb", V, F, lump_m), 6.28 * i / 9 + r.uniform(-0.3, 0.3), r.uniform(0.7, 1.5), r.uniform(1.0, 2.4), r.uniform(0.09, 0.19)) for i in range(9)]
        lumps.append((q, whole, bits))
    winks = [(_plate("ny_wink", _star(1.0, 0.42, 4, 4), 0, 0.06, kiss_m, 0.05), q) for q in DATA.get("winks", [])]
    frames, fps = DATA.get("frames") or [REST], getattr(sys.modules["__main__"], "data", {}).get("fps", 24)

    def now(scn, *_):
        i = max(0, min(len(frames) - 1, scn.frame_current - 1))
        t = i / fps
        clock.set(dict(REST, **frames[i]), t)
        for q in sky:
            q.set(t)
        if fire:
            fire.set(bursts)
        for o, t0, x, z in drops:
            s = t - t0
            o.hide_render = not (-0.4 < s and z - 13 * max(0, s) ** 2 > 0.3)
            o.location = (-x, N.HAND_Y + 0.25, z - 13 * max(0.0, s) ** 2)
            o.scale = (min(1.0, max(0.05, (s + 0.4) / 0.35)),) * 3
        for o, e in hearts:
            u = (t - float(e.get("t", 0))) / float(e.get("dur", 1.6))
            o.hide_render = not 0 <= u < 1
            a, b = np.array(e["from"], float), np.array(e["to"], float)
            o.location = a + (b - a) * (1 - (1 - min(1, max(0, u))) ** 1.6) + np.array((0.25 * math.sin(5 * u), 0, 0.5 * math.sin(math.pi * min(1, max(0, u)))))
            o.scale = (float(e.get("size", 0.5)) * float(_smooth(u / 0.15) * (1 - _smooth((u - 0.8) / 0.2))) + 1e-3,) * 3
            o.rotation_euler = (0, 0.2 * math.sin(6 * u), 0)
        for (t0, x, y, z0, z1), whole, bits in lumps:
            s, fall = t - t0, math.sqrt(max(0.0, z0 - z1) / 9.0)       # falls slower than a stone: soft
            whole.hide_render = not 0 <= s < fall + 0.45
            hit = max(0.0, s - fall)
            k = float(_smooth(hit / 0.45))
            whole.location = (x, y, max(z1 + 0.12, z0 - 9.0 * max(0.0, s) ** 2) - 0.10 * k)
            whole.scale = (0.46 * (1 + 0.35 * min(1, hit / 0.1)) * (1 - 0.95 * k), 0.42 * (1 + 0.35 * min(1, hit / 0.1)) * (1 - 0.95 * k), 0.34 * (1 - 0.35 * min(1, hit / 0.1)) * (1 - 0.95 * k))
            for o, a, v, up, size in bits:
                u = hit / 0.75
                o.hide_render = not 0 < u < 1
                o.location = (x + math.cos(a) * (0.25 + v * hit), y + math.sin(a) * (0.25 + v * hit), z1 + 0.1 + up * hit - 4.5 * hit * hit)
                o.scale = (size * (1 - float(_smooth((u - 0.5) / 0.5))) + 1e-3,) * 3
        for o, (t0, x, y, z) in winks:
            u = (t - t0) / 0.5
            o.hide_render = not 0 < u < 1
            o.location, o.scale, o.rotation_euler = (x, y, z), (0.34 * math.sin(math.pi * min(1, max(0, u))) + 1e-3,) * 3, (0, 0.9 * u, 0)
    bpy.app.handlers.frame_change_pre.append(now)
    now(bpy.context.scene)
