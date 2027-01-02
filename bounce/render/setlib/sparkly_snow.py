"""sparkly_snow: kids_snow_hill for film 6 "The Sparkly Footprints" (saved set; metadata in sparkly_snow.json).

kids_snow_hill itself is not touched: its own build() runs with the bluish yard, the old footprint trail and the ground
plane left out. New here:
  * clean snow with REAL hollows: every print of core/sparkly.py is cut out of the ground mesh and filled with a little
    bowl (rim, wall, bottom). Inside deep blue, a warm gold line round the edge, gold dust at the bottom. ONE number per
    print, 0..1 (the red of the object's colour), is its light: 0 = a plain blue hollow, 1 = the gold runs all over it.
  * the blue shade of the wood over the trail (painted into the snow by place: it never falls on a face)
  * a wood along the trail, and plain BLOCK stand-ins for the tree, its branch and lights and for Wobi's bag.

What a frame shows comes from the scene script: bake "sparkly" is not needed, the module scenes/sparkly_layout.py is
read (SHOTS, shot_at(frame)). Keys of a shot: prints ("trail", "petals", ...), lit, tree, lights, wood, bag, glow."""
import importlib.util
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import sets as S
from sets import hexcol, mat

HERE = os.path.dirname(os.path.abspath(__file__))
B_ = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(B_, "core"), os.path.join(B_, "scenes")]
import sparkly as SP  # noqa: E402
import sparkly_layout as L  # noqa: E402

FILM = (getattr(sys.modules.get("__main__"), "data", None) or {}).get("sparkly")      # a shot of the film: moves/sparklyplay.py put its state there
GREY = bool(getattr(sys.modules.get("__main__"), "GREY", None))
if FILM:
    import types
    L = types.SimpleNamespace(**vars(L))
    L.EVENING, L.PRINTS, L.SKY = bool(FILM.get("evening")), FILM.get("prints", {}), FILM.get("sky", L.SKY)
    _sh = dict(shot="film", org=FILM.get("org", (0, 0)), az=FILM.get("az", 0), heaps=FILM.get("heaps", ()), tree=FILM.get("tree", True),
               branch=FILM.get("branch", True), wood=FILM.get("wood", True), who={"wobi": 1})
    L.LIST = [_sh]
    L.shot_at = lambda fr: (dict(_sh, **FILM["frames"][max(0, min(len(FILM["frames"]) - 1, fr - 1))]), (fr - 1) / 24)
    L.light = lambda sh, grp, i, t: sh["lit"][grp][i]
    L.swing = lambda sh, t: sh.get("swing", (0.0, 0.0))

FILM_KEYS = {k for f in (FILM or {}).get("frames", ())[:1] for k in f}
RIM, DEEP = 0.05, 0.085                # how far the cut reaches round a small (petal) print; the depth of a hollow (studs)
SOFT = L.SOLE_SOFT                           # how softly the toes grow onto the sole
RIM_BIG = 0.15                         # the same round a print of the trail: room for the pushed-up snow
DENT = (0.47, 0.61, 0.062)             # the wide soft dent Moko's foot leaves round the print: half width, half length, depth
CROWN_SNOW = 11.0                       # evening: the snow on the big tree lies above this height (wavy)
SUN_FILTER = 2.0      # 4.0 (the film look's own) left loose grains in every shadow; the cure is the New Year special's (commit ed03771)
R_IN = 25.0                            # the fine snow with the hollows; outside it one big flat ring
WOOD = [(16.5, -4.0, 1.0), (20.5, -1.5, 0.95), (25.0, 1.5, 1.1), (30.0, 4.0, 1.0), (17.0, -11.0, 1.15), (23.5, -7.0, 1.2),
        (29.5, -3.5, 1.1), (35.5, 1.0, 1.15), (27.5, 21.5, 1.0), (34.0, 16.0, 1.1)]
SHADE = ((26.0, 11.6), (2.5, 1.35))    # the line the wood's shade lies along
COL = dict(snow="#BFD2E8", shade="#8DAEDD", deep="#8580C6", wall="#5F58A8", lip="#E3EBFC", gold="#FFC24A" if not L.EVENING else "#FFBC3C", teal="#8FC4C0", cap="#D3E1F1", bark="#C8946A",
           bag="#F8E08A", strap="#E3BE62", dot="#FFE9D2")
if L.EVENING:                          # peach-pink where the sun reaches, a fresher tree
    COL.update(snow="#F6E7E0", teal="#6FCFC4", cap="#FFF1E6", bark="#CF8E66")


def _base():
    """kids_snow_hill as a module of our own, so that changing it here changes it nowhere else"""
    sp = importlib.util.spec_from_file_location("snow_hill_for_sparkly", os.path.join(HERE, "kids_snow_hill.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _quick(mod):
    """kids_snow_hill's Blobs with the same balls made by numpy: bmesh's sphere maker walks the whole growing mesh for
    every ball (57 s for this hill, now under 1 s). Same shape, same rings."""
    class Quick(mod.Blobs):
        def add(self, center, radii, material, segs=20, rings=12, axes=None):
            th = np.pi * np.arange(1, rings) / rings
            ph = 2 * np.pi * np.arange(segs) / segs
            V = np.vstack([[(0, 0, 1)], np.c_[np.outer(np.sin(th), np.cos(ph)).ravel(), np.outer(np.sin(th), np.sin(ph)).ravel(), np.repeat(np.cos(th), segs)], [(0, 0, -1)]])
            V = V * np.array(radii, float)
            V = (V if axes is None else V @ np.array(axes, float)) + np.array(center, float)
            i, n = np.arange(segs), len(V) - 1
            j = (i + 1) % segs
            tri = np.r_[np.c_[np.zeros(segs, int), 1 + i, 1 + j], np.c_[np.full(segs, n), n - segs + j, n - segs + i]]
            k = (1 + segs * np.arange(rings - 2))[:, None]
            quad = np.stack([k + i, k + segs + i, k + segs + j, k + j], -1).reshape(-1, 4)
            self.__dict__.setdefault("balls", {}).setdefault(material, []).append((V, tri, quad))

        def build(self, shadows=True):
            obs = super().build(shadows)
            for m, parts in self.__dict__.get("balls", {}).items():
                o = np.cumsum([0] + [len(p[0]) for p in parts])
                F = [f for p, k in zip(parts, o) for f in (p[1] + k).tolist() + (p[2] + k).tolist()]
                me = bpy.data.meshes.new(self.name)
                me.from_pydata(np.vstack([p[0] for p in parts]).tolist(), [], F)
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
                me.materials.append(m)
                ob = bpy.data.objects.new(self.name, me)
                bpy.context.scene.collection.objects.link(ob)
                ob.visible_shadow = shadows
                obs.append(ob)
            return obs
    return Quick


# ------------------------------------------------------------------ materials
def _nodes(m):
    nt = m.node_tree

    def math_(op, a, b=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def step(x, lo, hi):
        """0 at lo, 1 at hi, smooth between (lo > hi turns it round); the limits may be sockets"""
        t = math_("DIVIDE", math_("SUBTRACT", x, lo), math_("SUBTRACT", hi, lo) if not (isinstance(lo, (int, float)) and isinstance(hi, (int, float))) else hi - lo, clamp=True)
        return math_("MULTIPLY", math_("MULTIPLY", t, t), math_("SUBTRACT", 3.0, math_("MULTIPLY", t, 2.0)))

    def mix(f, a, b):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[2]
    return nt, math_, step, mix


def _snow_colour(m, day):
    """the snow's own colour at a place: clean snow, and the wood's blue shade with a soft wavy edge over the trail"""
    nt, ma, step, mix = _nodes(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    (ax, ay), (bx, by) = SHADE
    ln = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    px, py = ma("SUBTRACT", sep.outputs[0], ax), ma("SUBTRACT", sep.outputs[1], ay)
    t = ma("ADD", ma("MULTIPLY", px, ux), ma("MULTIPLY", py, uy))
    t = ma("MINIMUM", ma("MAXIMUM", t, 0.0), ln)
    qx, qy = ma("SUBTRACT", px, ma("MULTIPLY", t, ux)), ma("SUBTRACT", py, ma("MULTIPLY", t, uy))
    d = ma("SQRT", ma("ADD", ma("MULTIPLY", qx, qx), ma("MULTIPLY", qy, qy)))
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.42, 1.0
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    d = ma("ADD", d, ma("MULTIPLY", ma("SUBTRACT", nz.outputs[0], 0.5), 3.4))
    return mix(ma("MULTIPLY", step(d, 3.9, 3.1), 1.0 if day else 0.0), hexcol(COL["snow"]), hexcol(COL["shade"]))


def _snow_mat(name, day):
    m = mat(name, COL["snow"], 0.92, spec=0.1)
    c = _snow_colour(m, day)
    m.node_tree.links.new(c, m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _print_mat(name, day):
    """a footprint pressed into snow: the hollow is the snow's own shade turned violet, its wall near the sun in shadow, a
    bright lip on the far side; light lies in the bottom (object colour = how much), strongest in the middle, never a line"""
    m = mat(name, COL["snow"], 0.9, spec=0.05)
    nt, ma, step, mix = _nodes(m)
    b = nt.nodes["Principled BSDF"]

    def attr(n):
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = n
        return at.outputs["Fac"]
    sd, dn = attr("sd"), attr("dn")                           # signed distance to the sole's edge (+ outside); 1 in the wide dent
    info = nt.nodes.new("ShaderNodeObjectInfo")
    sc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(info.outputs["Color"], sc.inputs[0])
    lit = sc.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    a = math.radians(L.SKY)
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    dot.inputs[1].default_value = (-math.sin(a), math.cos(a), 0.0)
    side = dot.outputs["Value"]                               # + the slope looks at the sun, - away from it
    hollow = step(sd, 0.005, -0.05)
    hs = nt.nodes.new("ShaderNodeHueSaturation")              # the same step the film look gives the snow beside it
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = (0.88, 0.97) if day else (1.0, 1.0)
    nt.links.new(_snow_colour(m, day), hs.inputs["Color"])
    col = mix(ma("MULTIPLY", dn, 0.42), hs.outputs[0], hexcol(COL["deep"]))
    col = mix(ma("MULTIPLY", hollow, 0.92), col, hexcol(COL["deep"]))
    deep_ = ma("ADD", 0.35, ma("MULTIPLY", hollow, 0.65))
    col = mix(ma("MULTIPLY", step(side, -0.06, -0.60), ma("MULTIPLY", deep_, 0.90)), col, hexcol(COL["wall"]))
    col = mix(ma("MULTIPLY", step(side, 0.06, 0.60), ma("MULTIPLY", deep_, 0.60)), col, hexcol(COL["lip"]))
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def noise(scale):
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 0.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        return nz.outputs[0]
    pool = ma("MULTIPLY", ma("ADD", ma("MULTIPLY", step(sd, -0.004, -0.055), 0.66), ma("MULTIPLY", step(sd, -0.05, -0.20), 0.34)), ma("ADD", 0.55, ma("MULTIPLY", noise(6.0), 0.75)), clamp=True)
    glow = ma("MULTIPLY", pool, step(lit, 0.0, 0.7))
    glint = ma("MULTIPLY", ma("MULTIPLY", step(noise(24.0), 0.73, 0.78), step(sd, -0.04, -0.08)), step(lit, 0.1, 0.5))
    col = mix(ma("MULTIPLY", glow, 0.80), col, hexcol(COL["gold"]))
    nt.links.new(col, b.inputs["Base Color"])
    warm = ma("MULTIPLY", step(sd, 0.12, -0.02), ma("MULTIPLY", lit, 0.07))           # a breath of warmth on the walls and the rim
    power = ma("ADD", ma("MULTIPLY", glow, ma("ADD", 0.16, ma("MULTIPLY", lit, 0.34))), warm)
    nt.links.new(mix(glint, hexcol(COL["gold"]), hexcol("#FFF6D8")), b.inputs["Emission Color"])
    if L.EVENING:                                            # the friends' own prints, seen small and low: lit up to the edge
        flat = ma("MULTIPLY", step(sd, 0.012, -0.03), step(lit, 0.2, 0.8))
        col = mix(ma("MULTIPLY", flat, 0.9), col, hexcol(COL["gold"]))
        nt.links.new(col, b.inputs["Base Color"])
        power = ma("ADD", ma("MULTIPLY", power, 0.55), ma("MULTIPLY", flat, 0.34))
    nt.links.new(ma("ADD", power, ma("MULTIPLY", glint, 0.9)), b.inputs["Emission Strength"])
    m["toon"] = "3d"                                          # toonlib leaves it alone: the light keeps its strength
    return m


def _crown_mat(name):
    """the big tree's crown in the evening: one cover of snow over its top with a soft, wavy lower edge. (Every clump had a cap of its own: the caps
    ended in straight lines, with green above them)"""
    m = mat(name, COL["teal"], 0.85)
    nt, ma, step, mix = _nodes(m)
    geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    z = sep.outputs[2]
    for scale, much in ((0.42, 2.3), (1.3, 0.8)):
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 0.0
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        z = ma("ADD", z, ma("MULTIPLY", ma("SUBTRACT", nz.outputs[0], 0.5), much))
    nt.links.new(mix(step(z, CROWN_SNOW - 0.07, CROWN_SNOW + 0.07), hexcol(COL["teal"]), hexcol(COL["cap"])), nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _moko_repairs(rig):
    """Moko's own skin, for the shots that ask ("moko_skin"): "armpit" = the bare side between strap and arm becomes cloth (with the arms up it hung over
    the overalls as a green tip); "tail" = no crest inside the tail's opening: its flat red rest and two small spikes read as a smear"""
    ob = {o.name.split(".")[0]: o for o in rig["collection"].objects if o.type == "MESH"}
    me, cloth = ob["moko_body"].data, ob["moko_overalls"].data
    n = len(me.vertices)
    R, C, K = np.empty(n * 3), np.empty(n * 4, np.float32), np.empty(4 * len(cloth.vertices), np.float32)
    me.vertices.foreach_get("co", R)
    at, ca = me.color_attributes["Col"].data, cloth.color_attributes["Col"].data
    at.foreach_get("color", C)
    ca.foreach_get("color", K)
    ed = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)
    R, C, blue = R.reshape(-1, 3), C.reshape(-1, 4), np.median(K.reshape(-1, 4), 0)
    if "armpit" in FILM["moko_skin"]:
        names = [g.name for g in ob["moko_body"].vertex_groups]
        tor = np.zeros(n)
        near = (np.abs(R[:, 0]) > 0.34) & (R[:, 1] > -0.15) & (R[:, 2] > 1.2) & (R[:, 2] < 1.80)
        for k in np.where(near)[0]:
            tor[k] = sum(g.weight for g in me.vertices[k].groups if names[g.group] in ("Torso", "Left Leg", "Right Leg"))
        side = tor > 0.5
        for _ in range(3):                                   # and the arm's first rings: the edge lies on the arm, where nothing is stretched into teeth
            hit = side[ed[:, 0]] | side[ed[:, 1]]
            side[ed[hit].ravel()] = True
            side &= (np.abs(R[:, 0]) > 0.34) & (R[:, 1] > -0.18) & (R[:, 2] < 1.84)
        C[side] = blue
    if "tail" in FILM["moko_skin"]:
        free = (C[:, 0] > 0.75 * C[:, 1]) & (R[:, 1] < -0.6) & (R[:, 2] < 1.52)
        for _ in range(4):                                   # its foot too
            hit = free[ed[:, 0]] | free[ed[:, 1]]
            free[ed[hit].ravel()] = True
        free &= R[:, 2] < 1.55
        ed = np.r_[ed, ed[:, ::-1]]
        ed = ed[free[ed[:, 0]]]
        idx = np.where(free)[0]
        where = np.zeros(n, np.int64)
        where[idx] = np.arange(len(idx))
        cnt = np.bincount(where[ed[:, 0]], minlength=len(idx))[:, None]
        sk = me.shape_keys
        for q in [None] + (list(sk.key_blocks) if sk else []) + ["colour"]:
            if q == "colour":
                V = C.astype(float)
            else:
                V = np.empty(n * 3)
                (q.data if q else me.vertices).foreach_get("co", V)
                V = V.reshape(-1, 3)
            for _ in range(3000):                            # the skin is stretched flat over the gap, its colour runs in from the edge
                V[idx] = np.stack([np.bincount(where[ed[:, 0]], V[ed[:, 1], c], minlength=len(idx)) for c in range(V.shape[1])], 1) / cnt
            if q == "colour":
                green = np.median(C[(R[:, 1] < -0.6) & (R[:, 2] < 1.5) & ~free], 0)
                C[idx] = np.where(R[idx, 2:3] < 1.5, green, V[idx])
            else:
                (q.data if q else me.vertices).foreach_set("co", V.ravel())
    at.foreach_set("color", C.ravel())
    me.update()


# ------------------------------------------------------------------ prints
def _sd(P, Q):
    """signed distance of the points P (n, 2) to the closed line Q (m, 2); inside < 0"""
    A, B = Q, np.roll(Q, -1, 0)
    AB = B - A
    AP = P[:, None] - A[None]
    t = np.clip((AP * AB).sum(2) / (AB * AB).sum(1), 0, 1)
    d = np.sqrt(((AP - t[..., None] * AB) ** 2).sum(2)).min(1)
    c = ((A[None, :, 1] > P[:, None, 1]) != (B[None, :, 1] > P[:, None, 1])) & (P[:, None, 0] < (B - A)[None, :, 0] * (P[:, None, 1] - A[None, :, 1]) / np.where(AB[:, 1] == 0, 1e-9, AB[:, 1])[None] + A[None, :, 0])
    return np.where(c.sum(1) % 2 == 1, -d, d)


def _sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _wobble(P, seed):
    """-1..1, slow and uneven, so that no edge is a clean line"""
    r = np.random.default_rng(seed)
    return sum(np.sin(P @ r.normal(0, f, 2) + r.uniform(0, 6.28)) for f in (6, 9, 13, 18)) / 4


def sole(who, P, scale, left):
    """signed distance to a friend's sole. Wobi's: ONE sole, longer than wide, with three toes grown onto it"""
    mir = np.array((-1, 1) if left else (1, 1))
    if "parts" not in SP.FEET[who]:
        return _sd(P, np.array(SP.FEET[who]["outline"]) * scale * mir)
    q, out = P * mir / scale, None
    for k, part in enumerate(L.SOLE):
        t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        cx, cy, a, b, rot = part
        c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        x, y = a * np.cos(t), b * np.sin(t)
        x = x * (1 + (L.SOLE_TAPER if k == 0 else 0.06) * np.sin(t))       # the heel is narrower than the ball of the foot
        d = _sd(q, np.c_[cx + x * c - y * s_, cy + x * s_ + y * c])
        if out is None:
            out = d
        else:
            h = np.clip(0.5 + 0.5 * (out - d) / SOFT, 0, 1)
            out = out * (1 - h) + d * h - SOFT * h * (1 - h)
    return out * scale


class Shape:
    """one foot: the bowl mesh and the loop that is cut out of the snow. big = a print of the trail (room for its rim);
    dent = None, or room for Moko's wide dent ("room"), or the dent itself ("dent")"""
    N = 240

    def __init__(self, who, left, scale, dent=None):
        big = scale > 1.0
        rim = RIM_BIG if big else RIM

        def far(P):
            d = sole(who, P, scale, left)
            if dent:
                d = np.minimum(d, (np.hypot(P[:, 0] / DENT[0], P[:, 1] / DENT[1]) - 1) * DENT[0])
            return d
        th = np.linspace(0, 2 * np.pi, self.N, endpoint=False)
        D = np.c_[np.cos(th), np.sin(th)]
        lo, hi = np.zeros(self.N), np.full(self.N, 1.3)           # the loop: rim outside the outline
        for _ in range(24):
            mid = (lo + hi) / 2
            out = far(D * mid[:, None]) > rim
            lo, hi = np.where(out, lo, mid), np.where(out, mid, hi)
        k = np.ones(9) / 9                                        # no corner between the toes
        lo = np.convolve(np.r_[lo[-4:], lo, lo[:4]], k, "valid")
        self.loop = D * lo[:, None]
        f = np.r_[np.linspace(0.06, 0.4, 7), np.linspace(0.42, 1.0, 54 if big else 36)]
        V = [(0.0, 0.0)] + [tuple(p) for r in f for p in self.loop * r]
        F = [(0, 1 + i, 1 + (i + 1) % self.N) for i in range(self.N)]
        for k in range(len(f) - 1):
            a, b = 1 + k * self.N, 1 + (k + 1) * self.N
            F += [(a + i, b + i, b + (i + 1) % self.N, a + (i + 1) % self.N) for i in range(self.N)]
        V = np.array(V)
        sd = sole(who, V, scale, left)
        seed = 5 if left else 11
        w = _wobble(V, seed)
        z = -(DEEP if big else 0.035) * (1 - _sm(-0.060, 0.006, sd)) + 0.005 * w * (sd < 0)
        dn = np.zeros(len(V))
        if big and dent not in ("dent", "flat"):                                 # snow pushed up round the foot: small and uneven
            z += (0.011 + 0.015 * w) * np.exp(-((sd - 0.045 - 0.02 * w) / 0.050) ** 2)
        if dent == "flat":                                         # while the big foot stands in it nothing of the print shows
            z, sd = 0.0 * z, 0.0 * sd + 1.0
        if dent in ("dent", "flat"):                                         # pressed flat and wide by a bigger foot, its own soft rim outside
            e = (np.hypot(V[:, 0] / DENT[0], V[:, 1] / DENT[1]) - 1) * DENT[0]
            dn = 1 - _sm(-0.16, 0.01, e + 0.012 * w)
            z = z - DENT[2] * dn + (0.007 + 0.012 * w) * np.exp(-((e - 0.045 - 0.02 * w) / 0.045) ** 2)
        edge = np.repeat(np.r_[0, f], [1] + [self.N] * len(f))
        z = z * (1 - _sm(0.90, 1.0, edge))
        z[-self.N:] = 0.0
        self.me = bpy.data.meshes.new("print_%s_%s" % (who, "l" if left else "r"))
        self.me.from_pydata([(x, y, h) for (x, y), h in zip(V, z)], [], F)
        for n, val in (("sd", sd), ("dn", dn)):
            a = self.me.attributes.new(n, "FLOAT", "POINT")
            a.data.foreach_set("value", val.astype(np.float32))
        self.me.polygons.foreach_set("use_smooth", [True] * len(self.me.polygons))


def _key(p):
    return (p["who"], p["left"], p["scale"], "room" if p.get("dent") else None)


def _snow(prints, shapes, m, name="snow_ground_fine"):
    """the ground: a fine disc with a hole for every print, and a flat ring out to the hills"""
    pts, edges, loops = [], [], []
    nb = 160
    pts += [Vector((R_IN * math.cos(2 * math.pi * i / nb), R_IN * math.sin(2 * math.pi * i / nb))) for i in range(nb)]
    edges += [(i, (i + 1) % nb) for i in range(nb)]
    for p in prints:
        a = math.radians(p["yaw"])
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        q = shapes[_key(p)].loop @ R.T + (p["x"], p["y"])
        loops.append(q)
        k = len(pts)
        pts += [Vector(v) for v in q]
        edges += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]
    cen = np.array([(p["x"], p["y"]) for p in prints]) if prints else np.zeros((0, 2))
    for i in range(-25, 26):
        for j in range(-25, 26):
            x, y = i * 1.0 + 0.013 * (j % 7), j * 1.0 + 0.011 * (i % 5)
            if math.hypot(x, y) < R_IN - 0.5 and (len(cen) == 0 or np.hypot(*(cen - (x, y)).T).min() > 0.95):
                pts.append(Vector((x, y)))
    V, _, F, ov, _, _ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    if len(V) != len(pts):
        print("SPARKLY: %d print edges cross (%d points became %d)" % (abs(len(V) - len(pts)), len(pts), len(V)))
    V = np.array([tuple(v) for v in V])
    C = np.array([V[list(f)].mean(0) for f in F])
    keep = np.ones(len(F), bool)
    for q in loops:
        near = np.where(np.hypot(*(C - q.mean(0)).T) < 1.1)[0]
        keep[near[_sd(C[near], q) < 0]] = False
    F = [f for f, k in zip(F, keep) if k]
    me = bpy.data.meshes.new("snow_ground_fine")
    n = len(V)
    big = [(900 * math.cos(2 * math.pi * i / nb), 900 * math.sin(2 * math.pi * i / nb), 0) for i in range(nb)]
    me.from_pydata([(x, y, 0) for x, y in V] + big, [], [tuple(f) for f in F] + [(i, (i + 1) % nb, n + (i + 1) % nb, n + i)[::-1] for i in range(nb)])
    me.materials.append(m)
    if name:
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
    return me


# ------------------------------------------------------------------ blocks
def _tree(B, x, y, s, lf, cap, trunk, k):
    """kids_snow_hill's own round tree (the same numbers)"""
    r2 = random.Random(1977 + k)
    B.taper((x, y, -0.1), [(0.0, 1.0 * s), (0.25 * s, 0.84 * s), (0.6 * s, 0.7 * s), (1.1 * s, 0.6 * s), (1.9 * s, 0.53 * s), (3.2 * s, 0.49 * s), (6.0 * s, 0.45 * s)], trunk)
    cz, r = 7.9 * s, 2.7 * s
    B.add((x, y, cz), (r, r, r * 0.93), lf, segs=32, rings=16)
    B.add((x, y, cz + 0.42 * r), (r * 0.88, r * 0.88, r * 0.62), cap, segs=32, rings=16)
    a0 = r2.uniform(0, 6.28)
    for j in range(5):
        a = a0 + 2 * math.pi * j / 5 + r2.uniform(-0.25, 0.25)
        rr = r * r2.uniform(0.5, 0.62)
        lx, ly, lz = x + math.cos(a) * r * 0.74, y + math.sin(a) * r * 0.74, cz + r * r2.uniform(-0.3, 0.12)
        B.add((lx, ly, lz), (rr, rr, rr * 0.92), lf, segs=20, rings=10)
        B.add((lx, ly, lz + 0.4 * rr), (rr * 0.86, rr * 0.86, rr * 0.6), cap, segs=20, rings=10)
    B.add((x, y, 0.0), (1.7 * s, 1.7 * s, 0.5 * s), cap, segs=14, rings=8)


def _big_tree(mod, m):
    """the big round tree: a crown of many uneven leafy heaps with snow on the upper ones, limbs that fork from the trunk, and
    one side branch that grows out of it; lights scattered over the crown, none on the top"""
    from mathutils.bvhtree import BVHTree
    C, rr, m0 = L.CROWN, random.Random(61), m
    T = mod.Blobs("sp_tree")
    T.taper((0, 0, -0.1), [(0.0, 1.45), (0.3, 1.12), (0.9, 0.9), (1.8, 0.78), (3.2, 0.72), (5.2, 0.74), (7.5, 0.5)], m["bark"])
    for a, q in ((0.5, 0.42), (2.5, 0.36), (3.9, 0.40), (5.5, 0.34)):      # roots
        T.bar((0.7 * math.cos(a), 0.7 * math.sin(a), 0.55), (1.75 * math.cos(a), 1.75 * math.sin(a), 0.0), q, m["bark"], segs=12)
    obs = T.build()

    def limb(pts, name="sp_tree_limb"):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", 1.0, 5, 10
        sp = cu.splines.new("NURBS")
        sp.points.add(len(pts) - 1)
        sp.order_u, sp.use_endpoint_u = 3, True
        for p, (x, y, z, r) in zip(sp.points, pts):
            p.co, p.radius = (x, y, z, 1.0), r
        cu.use_fill_caps = True
        cu.materials.append(m["bark"])
        ob = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
        return ob
    limb([(0, 0, 3.2, 0.5), (0.7, 0.3, 4.6, 0.42), (1.5, 0.6, 6.0, 0.34), (2.0, 0.8, 7.2, 0.28)])
    limb([(0, 0, 3.9, 0.45), (-0.6, 0.3, 5.0, 0.38), (-1.5, 0.5, 6.1, 0.30), (-2.0, 0.6, 7.2, 0.24)])
    if not m.get("day", True):
        m = dict(m, teal=_crown_mat("snow_leaf_crown"), cap=_crown_mat("snow_cap_crown"))
    heaps = []                                                     # centre, radius
    lf = mod.Blobs("sp_tree_leaf")
    lf.add((0, 0, C["mid"] - 0.1), (C["r"] * 0.78, C["r"] * 0.78, C["up"] * 0.80), m["teal"], segs=40, rings=20)
    n = 23
    for k in range(n):
        uz = 1 - 2 * (k + 0.5) / n
        a = k * 2.39996 + rr.uniform(-0.35, 0.35)
        h = math.sqrt(1 - uz * uz)
        r = rr.uniform(1.15, 2.05) * (0.85 if uz > 0.75 else 1.0)
        out = rr.uniform(0.92, 1.04)
        hz = C["up"] if uz > 0 else C["down"]
        c = ((C["r"] * out - r) * h * math.cos(a), (C["r"] * out - r) * h * math.sin(a), C["mid"] + (hz * out - r) * uz)
        heaps.append((c, r, uz))
        lf.add(c, (r, r, r * 0.93), m["teal"], segs=28, rings=14)
        if uz > 0.12:
            lf.add((c[0], c[1], c[2] + 0.30 * r), (r * 0.90, r * 0.90, r * 0.70), m["cap"], segs=28, rings=14)
    lf.add((0.2, -0.1, C["mid"] + C["up"] * 0.42), (2.3, 2.2, 1.95), m["cap"], segs=36, rings=18)
    lf.add((0, 0, 0.0), (2.3, 2.1, 0.42), m0["cap"], segs=24, rings=8)
    leaf = lf.build()
    obs += leaf
    m = m0
    # the side branch: out of the trunk, up through the crown, thinner toward its end, with a twig, leaves and snow
    sd_ = (FILM or {}).get("branch_side", 1)                         # -1: it grows to the other side (shots 13, 14, 19: the friends look up to the right)
    bra = [limb([(sd_ * v[0], *v[1:]) for v in q_], "sp_branch") for q_ in (L.BRANCH_LINE, [(3.2, 0.5, 10.55, 0.15), (3.7, 0.2, 11.2, 0.11), (3.9, 0.0, 11.75, 0.07)])]
    tu = mod.Blobs("sp_branch")
    for (x, y, z), r in (((5.95, 1.0, 11.35), 0.56), ((6.35, 0.85, 11.0), 0.40), ((5.6, 0.75, 11.5), 0.36), ((3.95, -0.05, 11.95), 0.46), ((3.65, 0.1, 11.8), 0.34), ((4.2, -0.2, 11.7), 0.32)):
        x *= sd_
        tu.add((x, y, z), (r, r, r * 0.9), m["teal"], segs=18, rings=10)
        tu.add((x, y, z + 0.3 * r), (r * 0.88, r * 0.88, r * 0.68), m["cap"], segs=18, rings=10)
    bra += tu.build()
    for o in bra:
        if o not in obs:
            obs.append(o)
    # lights: thrown over the crown, apart from each other, no rows; the rings of the bells go upward by height
    bvh = []
    for o in leaf:
        o.data.calc_loop_triangles()
        bvh.append(BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles]))

    def skin(a, z):
        d = Vector((-math.cos(a), -math.sin(a), 0))
        o = Vector((0, 0, z)) - d * 9
        hit = [h for h in (b.ray_cast(o, d) for b in bvh) if h[0] is not None]
        if not hit:
            return None
        h = min(hit, key=lambda q: q[3])
        return h[0], (h[1] if h[1].dot(d) < 0 else -h[1])
    pts = []
    while len(pts) < L.N_LIGHTS:
        best = None
        for _ in range(7):
            h = skin(rr.uniform(0, 6.283), C["mid"] + rr.uniform(-0.80 * C["down"], 0.66 * C["up"]))
            if h is None or math.hypot(h[0].x, h[0].y) < 1.3:
                continue
            g = min([(h[0] - q[0]).length for q in pts] or [9.0])
            if best is None or g > best[0]:
                best = (g, h)
        if best:
            pts.append(best[1])
    import bmesh

    def ball(r, mt):
        me = bpy.data.meshes.new("sp_dot")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(mt)
        return me
    core = [ball(0.15, m["dot_w"]), ball(0.15, m["dot_p"])]
    halo = [ball(0.50, m["halo_w"]), ball(0.50, m["halo_p"])]
    dots = []
    order = sorted(range(len(pts)), key=lambda i: pts[i][0].z)
    for rank, i in enumerate(order):
        p, nr = pts[i]
        for me, off in ((core[i % 2], 0.07), (halo[i % 2], 0.10)):
            ob = bpy.data.objects.new("sp_dot_%02d" % i, me)
            ob.location = p + nr * off
            bpy.context.scene.collection.objects.link(ob)
            ob.visible_shadow = False
            dots.append((ob, 4 * rank // len(order)))
    # what they throw on the snow round the trunk
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        la = bpy.data.lights.new("sp_tree_light", "POINT")
        la.energy, la.color, la.shadow_soft_size, la.use_shadow = L.TREE_LIGHT, hexcol("#FFB877")[:3], 1.2, False
        ob = bpy.data.objects.new("sp_tree_light", la)
        ob.location = (3.3 * math.cos(a), 3.3 * math.sin(a), 3.4)
        bpy.context.scene.collection.objects.link(ob)
        dots.append((ob, 0))
    return obs, dots, bra


def _halo(name, colour, k):
    """a soft ball of light round a lamp: clear at its edge"""
    m = S.emit_mat(name, colour, 1.0, alpha=0.5)
    nt = m.node_tree
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.5
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation = "POWER"
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    nt.links.new(inv.outputs[0], ma.inputs[0])
    ma.inputs[1].default_value = 2.6
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = k
    nt.links.new(ma.outputs[0], mu.inputs[0])
    mix = next(n for n in nt.nodes if n.type == "MIX_SHADER")
    nt.links.new(mu.outputs[0], mix.inputs[0])
    return m


def _dim(m):
    """a lamp's strength hangs on the red of its object's colour: the tree's lights grow softly instead of jumping on"""
    nt = m.node_tree
    info = nt.nodes.new("ShaderNodeObjectInfo")
    sc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(info.outputs["Color"], sc.inputs[0])

    def times(sock):
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        nt.links.new(sc.outputs[0], mu.inputs[0])
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket, mu.inputs[1])
        else:
            mu.inputs[1].default_value = sock.default_value
        nt.links.new(mu.outputs[0], sock)
    mix = next((n for n in nt.nodes if n.type == "MIX_SHADER"), None)
    if mix:
        times(mix.inputs[0])
    else:
        times(next(n for n in nt.nodes if n.type == "EMISSION").inputs["Strength"])
    return m


# ------------------------------------------------------------------ the bag
class Bag:
    """a plain soft yellow cloth bag at Wobi's side on a thin strap: gathered at the neck, one round hole low down. It hangs from a point on the strap and swings by shot["swing"]
    (degrees: forward, sideways); the strap is a ring laid round his body, a little off it, the head left out."""

    def __init__(self, mod, m):
        # half width and height, from the sagging bottom to the ruffle above the cord
        prof = [(0.0, -0.95), (0.13, -0.945), (0.26, -0.91), (0.37, -0.83), (0.43, -0.71), (0.435, -0.58), (0.39, -0.44), (0.31, -0.31), (0.225, -0.20),
                (0.155, -0.12), (0.125, -0.07), (0.13, -0.03), (0.175, 0.03), (0.235, 0.10), (0.265, 0.155), (0.245, 0.165), (0.17, 0.09), (0.09, 0.0), (0.0, -0.04)]
        u = np.linspace(0, len(prof) - 1, 73)
        Q = np.array([prof[0]] + prof + [prof[-1]])
        k_ = np.minimum(u.astype(int), len(prof) - 2)
        w_ = (u - k_)[:, None]
        c0, c1, c2, c3 = Q[k_], Q[k_ + 1], Q[k_ + 2], Q[k_ + 3]         # a smooth line through the points
        pr, pz = (0.5 * (2 * c1 + (c2 - c0) * w_ + (2 * c0 - 5 * c1 + 4 * c2 - c3) * w_ ** 2 + (3 * c1 - c0 - 3 * c2 + c3) * w_ ** 3)).T
        pr = np.maximum(pr, 0.0)
        n = 96
        ph = 2 * np.pi * np.arange(n) / n
        fold = 0.55 * np.cos(9 * ph + 0.6 * np.sin(2 * ph)) + 0.45 * np.cos(5 * ph + 1.3 + 0.8 * np.sin(ph))
        V, F = [], []
        for r, z, q in zip(pr, pz, u):
            amp = 0.16 * float(_sm(4.0, 9.0, np.array(q))) + 0.07 * float(_sm(10.5, 13.5, np.array(q))) + 0.012
            rr = r * (1 + amp * fold)
            sag = 0.03 * math.sin(3.1 * max(0.0, -z))                 # a full bag leans a little
            V += [(a_ + sag, b_, z + 0.03 * f * (z > 0.05)) for a_, b_, f in zip(rr * np.cos(ph), rr * np.sin(ph) * 0.74, fold)]
        for i in range(len(u) - 1):
            F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]

        def obj(name, V, F, mt):
            me = bpy.data.meshes.new(name)
            me.from_pydata([tuple(map(float, v)) for v in V], [], F)
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.materials.append(mt)
            ob = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(ob)
            return ob

        def ring(name, at, ex, ey, r, thick, mt, wob=0.0):
            V, F = [], []
            for i in range(48):
                a_ = 2 * math.pi * i / 48
                d = ex * math.cos(a_) + ey * math.sin(a_)
                nn = ex.cross(ey)
                for j in range(10):
                    c_ = 2 * math.pi * j / 10
                    V.append(at + d * (r + thick * math.cos(c_)) + nn * thick * math.sin(c_) + nn * wob * math.cos(2 * a_))
            for i in range(48):
                F += [(i * 10 + j, ((i + 1) % 48) * 10 + j, ((i + 1) % 48) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10) for j in range(10)]
            return obj(name, V, F, mt)
        self.obs = [obj("sp_bag", V, F, m["bag"])]
        from mathutils.bvhtree import BVHTree
        bv = BVHTree.FromPolygons(V, F)
        o_ = Vector((0.06, 3.0, -0.78))
        hit, nr, _, _ = bv.ray_cast(o_, Vector((0, -1, 0)))
        nr = nr if nr.y > 0 else -nr
        ex = Vector((1, 0, 0)).cross(nr).normalized()
        ey = nr.cross(ex).normalized()
        rh = (FILM or {}).get("hole_r", 0.085)
        D = [hit + nr * 0.008] + [bv.find_nearest(hit + (ex * math.cos(t) + ey * math.sin(t)) * rh)[0] + nr * 0.010 for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
        self.hole = [obj("sp_bag_hole", D, [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)], m["hole"]),
                     ring("sp_bag_hem", hit + nr * 0.006, ex, ey, rh + 0.008, 0.017, m["bag"])]
        X, Y = Vector((1, 0, 0)), Vector((0, 0.74, 0))
        self.obs += self.hole + [ring("sp_bag_cord", Vector((0, 0, -0.06)), X, Y, 0.135, 0.034, m["strap"]), ring("sp_bag_cord", Vector((0, 0, -0.10)), X, Y, 0.142, 0.030, m["strap"])]
        self.root = bpy.data.objects.new("sp_bag_root", None)
        bpy.context.scene.collection.objects.link(self.root)
        for o in self.obs:
            o.parent = self.root
        cu = bpy.data.curves.new("sp_strap", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.045, 3
        cu.materials.append(m["strap"])
        self.cu = cu
        self.strap = bpy.data.objects.new("sp_strap", cu)
        bpy.context.scene.collection.objects.link(self.strap)
        self.ready = False

    def fit(self, rig, size):
        """the strap's ring, once, on the standing body (in the torso's own frame)"""
        from mathutils.bvhtree import BVHTree
        body = next(o for o in rig["collection"].objects if o.type == "MESH" and o.name.split(".")[0].endswith("_body"))
        me = body.data
        g = {v.index: v.name for v in body.vertex_groups}
        tor = np.array([sum(e.weight for e in v.groups if g.get(e.group) == "Torso") > 0.5 for v in me.vertices])
        me.calc_loop_triangles()
        F = [tuple(t.vertices) for t in me.loop_triangles if all(tor[i] for i in t.vertices)]
        obs = [(me, F)]
        for o in rig["collection"].objects:                       # his knitted vest lies over the body
            if o.type == "MESH" and "vest" in o.name:
                o.data.calc_loop_triangles()
                obs.append((o.data, [tuple(t.vertices) for t in o.data.loop_triangles]))
        trees = [BVHTree.FromPolygons([tuple(v.co) for v in me_.vertices], F_) for me_, F_ in obs]
        hip, top = Vector(L.BAG["hip"]), Vector(L.BAG["shoulder"])
        mid = (hip + top) / 2
        mid.y = 0.0
        e1 = (top - hip).normalized()
        e2 = (Vector((0, 1, 0)) - e1 * e1.y).normalized()
        pts = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            d = e1 * math.cos(a) + e2 * math.sin(a)
            hit = [t.ray_cast(mid + d * 4.0, -d) for t in trees]
            r = max([(h[0] - mid).length for h in hit if h[0] is not None] or [0.6])
            pts.append([a, min(r, 1.35), d])
        r = np.array([p[1] for p in pts])
        for _ in range(3):
            r = np.maximum(r, (np.roll(r, 1) + r + np.roll(r, -1)) / 3)
        self.ring = [mid + p[2] * float(q + 0.06) for p, q in zip(pts, r)]
        hang = max(self.ring, key=lambda p: -p.z + 0.5 * p.y + 0.6 * p.x)
        out = Vector((hang.x, hang.y, 0)).normalized()
        self.at = hang + out * L.BAG["off"]
        print("BAG hangs at", tuple(round(v, 2) for v in self.at))
        h = self.ring.index(hang)                                 # the strap leaves the body there and runs through the bag's cord
        n_ = len(self.ring)
        for sg in (-1, 1):
            far = self.ring[(h + 5 * sg) % n_]
            for q in range(5):
                w_ = 1 - q / 5
                self.ring[(h + sg * q) % n_] = far.lerp(self.at + Vector((0, 0, 0.02)), w_)
        sp = self.cu.splines.new("POLY")
        sp.use_cyclic_u = True
        sp.points.add(len(self.ring) - 1)
        for q, p in zip(sp.points, self.ring):
            q.co = (*p, 1.0)
        self.ready = True

    def place(self, rig, swing, size, turn=0.0):
        T = rig["joints"]["Torso"]
        rest = Matrix.Translation(-Vector(rig["data"]["pivots"]["Torso"]))
        M = T.matrix_world @ rest
        self.strap.matrix_world = M
        p = M @ self.at
        yaw = rig["root"].matrix_world.to_euler("XYZ").z
        # it hangs straight down by its own weight; the swing is added
        self.root.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(-swing[0]), 4, "X") @ Matrix.Rotation(math.radians(swing[1]), 4, "Y") @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(size, 4)


# ------------------------------------------------------------------ the film: sparkles, pool of light, cloth; prints in grey video
LEVELS = 9
SOLE_PADS = ((-0.040, -0.120, 0.172, 0.252, 4), (0.004, 0.292, 0.058, 0.078, 0), (-0.188, 0.212, 0.050, 0.074, 18), (0.212, 0.228, 0.058, 0.078, -22))      # gold on his soles (13): middle, half axes, turn, film studs from the middle of the foot (+x side)
STAR_X, STAR_Z, STAR_R = -0.34, 4.27, 0.155                                  # Lolo's twinkle: to one side and height on her resting head, length of a point


def _film(shapes, lamps, m):
    """what only moving shots need -> fn(state, t, bag, rigs), called every frame"""
    gold = S.emit_mat("sp_bit", "#FFC044", 1.0)                # stronger, and it burns out to lemon yellow
    gold["plain"] = (1.0, 0.70, 0.12, 1.0)
    m["bag"]["plain"], m["strap"]["plain"], m["hole"]["plain"] = (0.97, 0.84, 0.42, 1), (0.80, 0.62, 0.24, 1), (0.35, 0.24, 0.12, 1)
    for k in ("dot_w", "dot_p"):
        m[k]["plain"] = (1.0, 0.93, 0.70, 1) if k == "dot_w" else (1.0, 0.74, 0.50, 1)
    if GREY:                                                     # Workbench knows no shader: the hollow's faces get a colour for how much they shine
        snow = bpy.data.objects["snow_ground_fine"].data.materials[0]      # (the base set has a "snow_ground" of its own)
        steps = []
        for q in range(LEVELS):
            u, a = q / (LEVELS - 1), (0.50, 0.46, 0.74)
            g = bpy.data.materials.new("sp_level_%d" % q)
            g["plain"] = tuple(a_ + (b_ - a_) * u for a_, b_ in zip(a, (1.0, 0.70, 0.14))) + (1.0,)
            steps.append(g)
        for sp in shapes.values():
            me = sp.me
            sd = np.empty(len(me.vertices), np.float32)
            me.attributes["sd"].data.foreach_get("value", sd)
            me.materials.clear()
            me.materials.append(snow)
            me.materials.append(steps[0])
            for pl in me.polygons:
                pl.material_index = int(np.mean([sd[v] for v in pl.vertices]) < 0.0)
    N = max([90] + [len(f.get("bits", ())) + 150 for f in FILM["frames"] if "flow" in f or "glit" in f])
    V, F = [], []
    for j in range(7):
        for i in range(10):
            a, b = 2 * math.pi * i / 10, math.pi * j / 6
            V.append((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
    for j in range(6):
        F += [(j * 10 + i, (j + 1) * 10 + i, (j + 1) * 10 + (i + 1) % 10, j * 10 + (i + 1) % 10) for i in range(10)]
    V_ball, F_ball = V, F
    me = bpy.data.meshes.new("sp_bit")
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(gold)
    TV, TF = [(0, 0, 0.3), (0, 0, -0.3)], []
    for i in range(8):
        a, r_ = math.pi * i / 4, 1.0 if i % 2 == 0 else 0.24
        TV.append((r_ * math.cos(a), r_ * math.sin(a), 0))
    for i in range(8):
        TF += [(0, 2 + i, 2 + (i + 1) % 8), (1, 2 + (i + 1) % 8, 2 + i)]
    tw = bpy.data.meshes.new("sp_twinkle")
    tw.from_pydata(TV, [], TF)
    pale = S.emit_mat("sp_twinkle", "#FFEFC0", 1.25)
    pale["plain"] = (1.0, 0.86, 0.45, 1.0)
    tw.materials.append(pale)
    pool = []
    for i in range(N):
        o = bpy.data.objects.new("sp_bit_%02d" % i, tw if i % 4 == 1 else me)       # every fourth grain is a tiny pale star that twinkles
        o.rotation_mode = "QUATERNION"
        bpy.context.scene.collection.objects.link(o)
        o.visible_shadow = False
        pool.append(o)
    disc = None
    if any("patch" in f for f in FILM["frames"]):
        pm = bpy.data.meshes.new("sp_patch")
        rnd = random.Random(4)
        ph = [rnd.uniform(0, 6.283) for _ in range(3)]
        ring = [(math.cos(a) * (1 + 0.07 * math.sin(3 * a + ph[0]) + 0.05 * math.sin(5 * a + ph[1])), 0.72 * math.sin(a) * (1 + 0.06 * math.sin(4 * a + ph[2])), 0.0) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)]
        pm.from_pydata(ring, [], [tuple(range(64))])
        pm.materials.append(gold)
        disc = bpy.data.objects.new("sp_patch", pm)
        bpy.context.scene.collection.objects.link(disc)
    c = FILM.get("cloth")
    if c:                                                        # cloth right before the lens: a sheet with a round hole, a hem and soft folds
        rh, half = c["hole"], c["half"]
        rs, n = [rh, rh * 1.04] + [float(v) for v in np.linspace(rh * 1.12, half * 1.5, 44)], 144
        ex, ez, nr = Vector(c["right"]), Vector(c["up"]), Vector(c["toward"])
        P, Q = [], []
        for r in rs:
            for i in range(n):
                a = 2 * math.pi * i / n
                x, z = r * math.cos(a), r * math.sin(a)
                fold = (0.060 * math.sin(2.6 * x + 1.1 * z + 0.8 * math.sin(1.7 * z)) + 0.030 * math.sin(4.3 * x - 1.9 * z)) * min(1.0, max(0.0, r - rh) / 0.9) + 0.016 * math.sin(11 * a + 1.3 * math.sin(3 * a)) * max(0.0, 1 - abs(r - rh * 1.5) / (rh * 0.9))
                P.append(Vector(c["at"]) + ex * x + ez * z + nr * fold)
        for j in range(len(rs) - 1):
            Q += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        cm = bpy.data.meshes.new("sp_cloth")
        cm.from_pydata([tuple(p) for p in P], [], Q)
        cm.polygons.foreach_set("use_smooth", [True] * len(cm.polygons))
        cm.materials.append(m["bag"])
        hm_v, hm_f = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(8):
                b = 2 * math.pi * j / 8
                hm_v.append(tuple(Vector(c["at"]) + (ex * math.cos(a) + ez * math.sin(a)) * (rh + 0.035 * math.cos(b)) + nr * 0.045 * math.sin(b)))
            hm_f += [(i * 8 + j, ((i + 1) % n) * 8 + j, ((i + 1) % n) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for j in range(8)]
        hm = bpy.data.meshes.new("sp_hem")
        hm.from_pydata(hm_v, [], hm_f)
        hm.polygons.foreach_set("use_smooth", [True] * len(hm.polygons))
        hm.materials.append(m["strap"])
        for q in (cm, hm):
            o = bpy.data.objects.new(q.name, q)
            o.visible_shadow = False                         # daylight falls through the thin cloth onto his eye
            bpy.context.scene.collection.objects.link(o)
    star = None
    if any(f.get("star") for f in FILM["frames"]):               # four long thin points, a little thick in the middle: a twinkle, no bead
        V, F = [(0, 0, 0.22), (0, 0, -0.22)], []
        for i in range(8):
            a, r = math.pi * i / 4, 1.0 if i % 2 == 0 else 0.20
            V.append((r * math.cos(a), r * math.sin(a), 0))
        for i in range(8):
            F += [(0, 2 + i, 2 + (i + 1) % 8), (1, 2 + (i + 1) % 8, 2 + i)]
        sm = bpy.data.meshes.new("sp_star")
        sm.from_pydata(V, [], F)
        sm.materials.append(S.emit_mat("sp_star_pale", "#FFF0BE", 1.35))
        star = bpy.data.objects.new("sp_star", sm)
        star.rotation_mode = "QUATERNION"
        star.visible_shadow = False
        bpy.context.scene.collection.objects.link(star)
        gm_ = bpy.data.meshes.new("sp_star_glow")               # its soft light on her skin: half a ball of glow, clear at the edge
        gm_.from_pydata([tuple(v) for v in V_ball], [], F_ball)
        gm_.polygons.foreach_set("use_smooth", [True] * len(gm_.polygons))
        gm_.materials.append(_halo("sp_halo_star", "#FFE7A0", 0.55))
        glow = bpy.data.objects.new("sp_star_glow", gm_)
        glow.visible_shadow = False
        bpy.context.scene.collection.objects.link(glow)
    curtain = []
    if FILM.get("leaves"):
        lv = sys.modules["snow_hill_quick"].Blobs("sp_leaves") if "snow_hill_quick" in sys.modules else None
        for x, y, z, r in FILM["leaves"]["balls"]:
            lv.add((x, y, z), (r, r, r * 0.95), m["teal"], segs=48, rings=24)
            if "up" in FILM["leaves"]:                       # snow on every clump, toward the top of the picture
                u_ = FILM["leaves"]["up"]
                lv.add([c_ + 0.44 * r * q_ for c_, q_ in zip((x, y, z), u_)], (r * 0.86,) * 3, m["cap"], segs=48, rings=24)
        curtain += lv.build()
        if FILM["leaves"].get("light"):                      # light from below onto soles and leaves: round, lit clumps and orange skin, no flat wall
            sl = bpy.data.lights.new("sp_leaf_sun", "SUN")
            sl.energy, sl.angle, sl.color = FILM["leaves"].get("power", 1.7), math.radians(12), (1.0, 0.94, 0.86)
            sl.use_shadow = False                            # (the snowy ground lies between)
            so = bpy.data.objects.new("sp_leaf_sun", sl)
            so.rotation_mode = "QUATERNION"
            so.rotation_quaternion = Vector(FILM["leaves"]["light"]).to_track_quat("-Z", "Y")
            bpy.context.scene.collection.objects.link(so)
            curtain.append(so)
    brow_ = {}

    def brow_at(rigs):
        """a place on Lolo's forehead, over and between her eyes, found once with a ray on the resting head"""
        rig = rigs["lolo"]
        if "p" not in brow_:
            from mathutils.bvhtree import BVHTree
            best = None
            for o in rig["collection"].objects:
                if o.type == "MESH" and o.name.split(".")[0].endswith("_body"):
                    o.data.calc_loop_triangles()
                    h = BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles]).ray_cast(Vector((STAR_X, 6, STAR_Z)), Vector((0, -1, 0)))
                    if h[0] is not None and (best is None or h[0].y > best.y):
                        best = h[0]
            brow_["p"] = best + Vector((0, 0.05, 0.0))
            print("STAR sits at", tuple(round(v, 2) for v in brow_["p"]))
        return rig["joints"]["Head"].matrix_world @ Matrix.Translation(-Vector(rig["data"]["pivots"]["Head"])) @ brow_["p"]
    soles = {}

    def sole_skin(rigs):
        """gold light on his soles, toes too: a thin skin over the soles themselves with a soft edge, and a few tiny stars that twinkle. It moves with the feet"""
        ob = next(o for o in rigs["wobi"]["collection"].objects if o.type == "MESH" and o.name.split(".")[0].endswith("_body"))
        if not soles:
            me_ = ob.data
            co = np.array([tuple(v.co) for v in me_.vertices])
            no = np.array([tuple(v.normal) for v in me_.vertices])
            arm = {g.index for g in ob.vertex_groups if "Leg" in g.name or "Foot" in g.name}
            leg = np.array([sum(e.weight for e in v.groups if e.group in arm) > 0.5 for v in me_.vertices]) if arm else np.ones(len(co), bool)
            ok = (co[:, 2] < 0.30) & (no[:, 2] < -0.05) & leg
            F = [tuple(p.vertices) for p in me_.polygons if all(ok[i] for i in p.vertices)]
            used = sorted({i for p in F for i in p})
            new = {i: k for k, i in enumerate(used)}
            sm = bpy.data.meshes.new("sp_sole")
            sm.from_pydata([tuple(co[i]) for i in used], [], [tuple(new[i] for i in p) for p in F])
            sm.polygons.foreach_set("use_smooth", [True] * len(sm.polygons))
            k_ = L.size_of("wobi")                           # the gold lies inside the heel and inside each toe, as in his prints: his own orange stays all round
            cx, cy = SP.FEET["wobi"]["foot_centre"]
            px, py = np.abs(co[used, 0]) * k_ - cx, co[used, 1] * k_ - cy
            pad = np.full(len(used), 9.0)
            for x_, y_, a_, b_, w_ in SOLE_PADS:
                c_, s_ = math.cos(math.radians(w_)), math.sin(math.radians(w_))
                u_, v_ = (px - x_) * c_ + (py - y_) * s_, -(px - x_) * s_ + (py - y_) * c_
                pad = np.minimum(pad, (np.hypot(u_ / a_, v_ / b_) - 1) * min(a_, b_))
            for n, val in (("down", -no[used, 2]), ("rx", co[used, 0]), ("ry", co[used, 1]), ("pad", 1 - _sm(-0.030, 0.008, pad))):
                sm.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", val.astype(np.float32))
            gm = S.emit_mat("sp_sole", "#FFC24A", 1.0, alpha=0.5)
            gm["plain"] = (1.0, 0.78, 0.30, 1.0)
            nt, ma, step, mix = _nodes(gm)

            def attr(n):
                at = nt.nodes.new("ShaderNodeAttribute")
                at.attribute_name = n
                return at.outputs["Fac"]
            xyz = nt.nodes.new("ShaderNodeCombineXYZ")
            nt.links.new(attr("rx"), xyz.inputs[0]), nt.links.new(attr("ry"), xyz.inputs[1])

            def noise(scale):
                nz = nt.nodes.new("ShaderNodeTexNoise")
                nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 0.0
                nt.links.new(xyz.outputs[0], nz.inputs["Vector"])
                return nz.outputs[0]
            pool = ma("MULTIPLY", attr("pad"), ma("ADD", 0.78, ma("MULTIPLY", noise(5.0), 0.40)), clamp=True)
            mx = next(n for n in nt.nodes if n.type == "MIX_SHADER")
            nt.links.new(ma("MULTIPLY", pool, 0.90), mx.inputs[0])
            em = next(n for n in nt.nodes if n.type == "EMISSION")
            nt.links.new(mix(step(noise(3.0), 0.40, 0.70), hexcol("#FFB93C"), hexcol("#FFD978")), em.inputs["Color"])
            sm.materials.append(gm)
            o = bpy.data.objects.new("sp_sole", sm)
            o.visible_shadow = False
            bpy.context.scene.collection.objects.link(o)
            V, Q = [(0, 0, 0.18), (0, 0, -0.18)], []
            for i in range(8):
                a_, r_ = math.pi * i / 4, 1.0 if i % 2 == 0 else 0.17
                V.append((r_ * math.cos(a_), r_ * math.sin(a_), 0))
            for i in range(8):
                Q += [(0, 2 + i, 2 + (i + 1) % 8), (1, 2 + (i + 1) % 8, 2 + i)]
            st = bpy.data.meshes.new("sp_glint")
            st.from_pydata(V, [], Q)
            st.materials.append(S.emit_mat("sp_glint", "#FFF6DC", 1.9))
            rnd, stars = random.Random(5), []
            flat = [k for k, i in enumerate(used) if no[i, 2] < -0.9 and pad[k] < -0.03]
            for k in range(8):
                best = max((rnd.choice(flat) for _ in range(40)), key=lambda c: min([math.dist(co[used[c]], co[used[q[1]]]) for q in stars] or [9]))
                g = bpy.data.objects.new("sp_glint_%d" % k, st)
                g.rotation_mode, g.visible_shadow = "QUATERNION", False
                bpy.context.scene.collection.objects.link(g)
                stars.append((g, best, rnd.uniform(0.05, 0.085), rnd.uniform(0, 6.28)))
            soles.update(ob=o, used=used, stars=stars)
            print("SPARKLY soles", len(used), "points")
        return ob

    def sole_move(rigs, t):
        ob = sole_skin(rigs)
        bpy.context.view_layer.update()
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        em, M = ev.to_mesh(), ob.matrix_world
        R = M.to_3x3().normalized()
        P = [M @ em.vertices[i].co + (R @ em.vertices[i].normal) * 0.007 for i in soles["used"]]
        N_ = [R @ em.vertices[i].normal for i in soles["used"]]
        ev.to_mesh_clear()
        soles["ob"].data.vertices.foreach_set("co", [c for p in P for c in p])
        soles["ob"].data.update()
        rot = bpy.context.scene.camera.matrix_world.to_quaternion()
        for g, k, r, ph in soles["stars"]:
            g.location = P[k] + N_[k] * 0.03
            g.scale = (r * (0.25 + 0.75 * max(0.0, math.sin(5.5 * t + ph)) ** 2),) * 3
            g.rotation_quaternion = rot
        for o in [soles["ob"]] + [q[0] for q in soles["stars"]]:
            o.hide_render = t > FILM["leaves"]["until"]

    def frame(sh, t, bag, rigs):
        if GREY:
            for ob, grp, i, p in lamps:
                sl = ob.material_slots[1]
                sl.link = "OBJECT"
                sl.material = snow if L.light(sh, grp, i, t) < 0 else steps[int(round(min(1.0, L.light(sh, grp, i, t)) * (LEVELS - 1)))]
        bits = [list(b) for b in sh.get("bits", ())]
        if sh.get("drip") and sh.get("bag"):                     # a thin line out of the hole, down to the snow
            since, over = sh["drip"]
            M = bag.root.matrix_world
            o = M @ Vector((0.06, 0.34, -0.86))
            for i in range(16):
                late = i * 0.055
                age = (since - late) % 0.88
                if since < late or (over > 0 and age < over):
                    continue
                rnd = random.Random(i * 3 + int((since - late) / 0.88))
                f = M.to_3x3().normalized() @ Vector((rnd.uniform(-0.14, 0.14), 0.28 + rnd.uniform(-0.06, 0.10), 0))
                z = o.z - 4.2 * age * age
                if z > 0.03:
                    bits.append([o.x + f.x * age, o.y + f.y * age, z, 0.065 * rnd.uniform(0.7, 1.15)])
        if sh.get("flow") and sh.get("bag"):                     # a clear stream: out of the hole, down onto one place (his foot), no gap in it
            since, over, tx, ty, tz = sh["flow"]
            M = bag.root.matrix_world
            o = M @ Vector((0.06, 0.36, -0.80))
            T_ = math.sqrt(max(0.05, o.z - tz) / 5.0)
            n_ = 30                                          # mixed sizes, a little scattered: glitter, no string of beads
            for i in range(n_):
                age = (since - i * T_ / n_) % T_ if since >= i * T_ / n_ else -1.0
                if age < 0 or (over > 0 and age < over):
                    continue
                rnd = random.Random(i * 7 + 1)
                u = age / T_
                j = 0.115 * (0.30 + u)
                bits.append([o.x + (tx - o.x) * u + rnd.uniform(-j, j), o.y + (ty - o.y) * u + rnd.uniform(-j, j), o.z + (tz - o.z) * u * u, rnd.uniform(0.022, 0.034) if i % 3 else rnd.uniform(0.038, 0.050)])
        bits += [list(b) for b in sh.get("glit", ())]
        for o in curtain:
            o.hide_render = t > FILM["leaves"]["until"]
        if star:
            s_ = sh.get("star")
            star.hide_render = glow.hide_render = not s_
            if s_:
                bpy.context.view_layer.update()
                u = s_[0]
                star.location = Vector(s_[1:4]).lerp(brow_at(rigs), u)
                star.scale = (STAR_R * s_[4],) * 3
                glow.location, glow.scale = star.location, (STAR_R * 1.9 * (0.6 + 0.4 * s_[4]),) * 3
                star.rotation_quaternion = bpy.context.scene.camera.matrix_world.to_quaternion() @ Matrix.Rotation(math.radians(20 + s_[5]), 4, "Z").to_quaternion()
        if FILM.get("sole_gold") and "wobi" in rigs:
            sole_move(rigs, t)
        eye_ = bpy.context.scene.camera.matrix_world.to_quaternion()
        for i, o in enumerate(pool):
            o.hide_render = i >= len(bits)
            if i < len(bits):
                x, y, z, r = bits[i]
                if i % 4 == 1:
                    r *= 1.9 + 0.5 * math.sin(13 * t + i)
                    o.rotation_quaternion = eye_
                o.location, o.scale = (x, y, z), (r, r, r)
        if disc:
            x, y, r = sh.get("patch", (0, 0, 0))
            disc.hide_render = r < 0.02
            disc.location, disc.scale = (x, y, 0.02), (max(r, 0.01), max(r, 0.01), 1)
    return frame


# ------------------------------------------------------------------ build
def ground_kind(x, y):
    return "snow"


def build(rng, lk):
    day = not L.EVENING
    mod = _base()
    mod.Blobs = _quick(mod)

    class Blobs(mod.Blobs):
        def add(self, center, radii, material, **kw):
            n = material.name
            if n.startswith("snow_yard") or (n.startswith("snow_shade") and abs(radii[2] - 0.008) < 1e-6):
                return                                        # the bluish oval, the old trail
            if n.startswith(("snow_drift", "snow_pebble", "snow_ice")) and center[1] > -14 and math.hypot(center[0], center[1]) < 26:
                return
            if not day and n.startswith(("snow_pebble", "snow_ice")):
                return                                        # no heap where the trail, the flower and the cameras are
            super().add(center, radii, material, **kw)
        def strip(self, xy, t0, t1, d0, d1, nt, nd, zfn, material):
            """the sled track: its run-out of 22 stripes lay on the snow as a hatched triangle (26, 8); the track now sinks into the snow at the foot of the hill"""
            if material.name.startswith("snow_runout"):
                return
            super().strip(xy, t0, t1, d0, d1, nt, nd, lambda x, y: zfn(x, y) - 0.14 * float(_sm(0.80, 0.98, np.array(mod._slope_td(x, y)[0]))), material)
    plain = mod.Blobs
    mod.Blobs, mod.plane = Blobs, lambda *a, **k: None
    mod.build(rng, lk)
    mod.Blobs = plain
    sys.modules["snow_hill_quick"] = mod
    m = dict(teal=mat("snow_leaf_teal2", COL["teal"], 0.8), cap=mat("snow_cap2", COL["cap"], 0.9), bark=mat("snow_bark2", COL["bark"], 0.8),
             crumb=mat("snow_crumb", "#9DBBE6" if day else COL["cap"], 0.92), heap=mat("snow_heap", "#A9C3E6" if day else COL["cap"], 0.92), bag=mat("sp_bag", COL["bag"], 0.8), strap=mat("sp_strap", COL["strap"], 0.8), hole=mat("sp_hole", "#7A5A2C", 0.9),
             dot_w=S.emit_mat("sp_dot_w", "#FFFBF0", 1.7), dot_p=S.emit_mat("sp_dot_p", "#FFD9B4", 1.5),
             halo_w=_halo("sp_halo_w", "#FFF3D2", 0.62), halo_p=_halo("sp_halo_p", "#FFC48E", 0.62))
    if not day:                                                # the far snow and the hills: warm where the sun reaches them
        for q in bpy.data.materials:
            bs = q.node_tree.nodes.get("Principled BSDF") if q.use_nodes and q.name.startswith("snow_") else None
            if bs is None or q in m.values() or bs.inputs["Base Color"].is_linked:
                continue
            c = bs.inputs["Base Color"].default_value
            if c[2] >= c[0] and min(c[:3]) > 0.35:
                k = hexcol(COL["snow"])
                bs.inputs["Base Color"].default_value = tuple(0.35 * a_ + 0.65 * b_ for a_, b_ in zip(c[:3], k[:3])) + (1,)
    if FILM:
        for k in ("dot_w", "dot_p", "halo_w", "halo_p"):
            _dim(m[k])
    W = plain("sp_wood")
    leaf = [mat("snow_leaf_w%d" % i, c, 0.8) for i, c in enumerate(("#9CCFC4", "#A9D8CB", "#8FC4C0"))]
    for k, (x, y, s) in enumerate(WOOD):
        _tree(W, x, y, s, leaf[k % 3], m["cap"], m["bark"], k)
    wood = W.build()
    tree, dots, branch = _big_tree(mod, dict(m, day=day))
    for q in bpy.data.objects:
        if q.type == "LIGHT" and q.data.type == "SUN" and q.data.use_shadow and FILM:
            q.data.shadow_filter_radius = min(q.data.shadow_filter_radius, SUN_FILTER)
    if FILM and FILM.get("tree_shift"):
        for o in list(tree) + [q[0] for q in dots]:
            o.location = o.location + Vector((*FILM["tree_shift"], 0.0))

    sets_ = L.PRINTS
    prints = [p for k in sets_ for p in sets_[k]]
    shapes = {}
    pm = _print_mat("print_gold", day)
    for p in prints:
        key = _key(p)
        if key not in shapes:
            shapes[key] = Shape(*key)
            shapes[key].me.materials.append(pm)
        if p.get("dent") and "dent" not in shapes:
            for q in ("dent", "flat"):
                shapes[q] = Shape(*key[:3], q)
                shapes[q].me.materials.append(pm)
    _snow(prints, shapes, _snow_mat("snow_ground", day))
    lamps = []
    for grp, ps in sets_.items():
        for i, p in enumerate(ps):
            ob = bpy.data.objects.new("print_%s_%02d" % (grp, i), shapes[_key(p)].me)
            ob.location = (p["x"], p["y"], 0.0)
            ob.rotation_euler = (0, 0, math.radians(p["yaw"]))
            bpy.context.scene.collection.objects.link(ob)
            lamps.append((ob, grp, i, p))
    more = _film(shapes, lamps, m) if FILM else None
    grounds = {}                                                 # shot 20: for every moment a snow in which only the prints made so far are cut

    def pressed(sh):
        """prints marked "new" come one by one: clean, whole snow until the foot has been there"""
        on_ = tuple(k for k, (ob, grp, i, p) in enumerate(lamps) if not p.get("new") or L.light(sh, grp, i, 0) >= 0)
        if on_ not in grounds:
            grounds[on_] = _snow([lamps[k][3] for k in on_], shapes, bpy.data.objects["snow_ground_fine"].data.materials[0], None)
        bpy.data.objects["snow_ground_fine"].data = grounds[on_]
        for k, q in enumerate(lamps):
            q[0].hide_render = k not in on_
    some_new = any(p.get("new") for p in prints)
    cr, rc = plain("sp_crumbs"), random.Random(3)              # crumbs of snow thrown out by the steps of the trail
    for p in sets_.get("trail", ()):
        a = math.radians(p["yaw"])
        for _ in range(13):
            t, d = rc.uniform(0, 6.283), rc.uniform(1.13, 1.55) * (1.25 if p.get("dent") else 1.0)
            u, v, r = 0.36 * d * math.cos(t), 0.49 * d * math.sin(t), rc.uniform(0.008, 0.026)
            cr.add((p["x"] + u * math.cos(a) - v * math.sin(a), p["y"] + u * math.sin(a) + v * math.cos(a), r * 0.45), (r * rc.uniform(1, 1.5), r, r * 0.8), m["crumb"], segs=10, rings=6)
    cr.build()
    bag = Bag(mod, m)
    heaps = []
    for sh in L.LIST:                                              # a low heap of snow that hides something (a friend's feet)
        for s_, d, rx, ry, rz in sh.get("heaps", ()):
            H = plain("sp_heap")
            x, y = L.place(sh, s_, d)
            a = math.radians(sh["az"])
            ax = ((-math.cos(a), -math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1))
            for q, (ds, k) in enumerate(((0, 1.0), (0.62 * rx, 0.66), (-0.66 * rx, 0.58))):
                H.add((x - math.cos(a) * ds, y - math.sin(a) * ds, -0.05), (rx * k, ry * k, rz * k), m["heap"], segs=36, rings=18, axes=ax)
            heaps.append((H.build(), sh["shot"]))

    def now(scn, *_):
        sh, t = L.shot_at(scn.frame_current)
        for ob, grp, i, p in lamps:
            if p.get("dent"):
                ob.data = shapes[sh.get("dent") or _key(p)].me
            v = L.light(sh, grp, i, t)
            ob.color = (max(v, 0.0),) * 3 + (1.0,)
        if some_new:
            pressed(sh)
        if FILM and FILM.get("no_spots"):                        # feet beside shining prints: no disc under the sole that covers the print while it lifts
            for o in scn.objects:
                if "_footsh_" in o.name:
                    o.hide_render = True
        for o in tree:
            o.hide_render = not sh.get("tree", True)
        for o, q in dots:
            o.hide_render = q not in sh.get("lights", ()) or (GREY and o.type == "MESH" and o.data.materials[0].name.startswith("sp_halo"))
            if FILM and sh.get("ring"):
                u = min(1.0, max(0.0, sh["ring"][q] if q < len(sh["ring"]) else 0.0))
                if o.type == "MESH":
                    glow_ = o.data.materials[0].name.startswith("sp_halo")
                    k_ = u if glow_ else 1.0                     # the lamp itself grows from a point (a weak lamp would be a dark ball), its halo fades up
                    o.color = (k_, k_, k_, 1.0)
                    o.scale = (1.0 if glow_ else max(0.02, u) ** 0.6,) * 3
                else:
                    o.data.energy = L.TREE_LIGHT * (sum(sh["ring"]) / len(sh["ring"]) if L.EVENING else u)
        for o in branch:
            o.hide_render = not (sh.get("tree", True) and sh.get("branch", True))
        if FILM and FILM.get("leaves") and t <= FILM["leaves"]["until"]:      # he is in the leaves: they stand for the whole crown
            for o in list(tree) + list(branch) + [q[0] for q in dots]:
                o.hide_render = True
        for obs, tag in heaps:
            for o in obs:
                o.hide_render = tag != sh["shot"]
        for o in wood:
            o.hide_render = not sh.get("wood", True)
        rigs = getattr(sys.modules["__main__"], "rigs", {})
        fc = rigs.get("tavi", {}).get("face_ctl")
        if fc is not None and not hasattr(fc, "_quirk"):            # one brow up: curious, never cross
            fc._quirk, plain_ = None, fc.apply_values

            def values(v, fc=fc, plain_=plain_):
                plain_(v)
                for sd, q in (fc._quirk or {}).items():
                    b = fc.obs["brow_" + sd]
                    b.location[2] += q[0]
                    b.rotation_euler = (0, math.radians(-(1 if sd == "R" else -1) * q[1]), 0)
            fc.apply_values = values
        if fc is not None:
            k_ = sh.get("brow", 0.0)
            fc._quirk = sh.get("brows") or ({q: (v[0] * k_, v[1] * k_) for q, v in L.CURIOUS.items()} if k_ else None)
        if FILM and FILM.get("hide_tail") and "wobi" in rigs and not rigs["wobi"].get("_tucked"):
            rigs["wobi"]["_tucked"] = True
            for o in rigs["wobi"]["collection"].objects:
                if o.type == "MESH" and o.name.split(".")[0].endswith("_body"):
                    sets = [o.data.vertices] + ([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [])
                    tor_ = {g.index for g in o.vertex_groups if g.name == "Torso"}
                    rest = [tuple(v.co) if sum(e.weight for e in v.groups if e.group in tor_) > 0.5 else (0.0, 0.0, 9.0) for v in o.data.vertices]      # never the legs
                    for vs in sets:
                        for (x, y, z), v in zip(rest, vs):
                            if y < -0.10 and z < 1.25 and abs(x) < 0.6:
                                u = float(_sm(0.10, 0.45, np.array(-y)))
                                v.co = Vector((x * (1 - 0.3 * u), y, z)).lerp(Vector((x * 0.7, -0.35, 1.25)), u)
                    o.data.update()
        if FILM and FILM.get("moko_skin") and "moko" in rigs and not rigs["moko"].get("_repaired"):
            rigs["moko"]["_repaired"] = True
            _moko_repairs(rigs["moko"])
        for n_, rg in rigs.items():                                 # "soft": a friend's brows up, their inner ends highest: curious, never stern from above
            fs = rg.get("face_ctl")
            if fs is None or "soft" not in FILM_KEYS:
                continue
            if not hasattr(fs, "_soft"):
                fs._soft, under = 0.0, fs.apply_values

                def softer(v, fs=fs, under=under):
                    if fs._soft:
                        v = list(v)
                        v[3], v[4] = v[3] + 0.07 * fs._soft, min(v[4], 0.0) - 17.0 * fs._soft
                    under(v)
                fs.apply_values = softer
            fs._soft = sh.get("soft", {}).get(n_, 0.0)
        for n_, rg in rigs.items() if "one_brow" in FILM_KEYS else ():      # "one_brow": one brow higher than the other, on top of his face: curious, wondering
            fb = rg.get("face_ctl")
            if fb is None:
                continue
            if not hasattr(fb, "_one"):
                fb._one, below = 0.0, fb.apply_values

                def asking(v, fb=fb, below=below):
                    below(v)
                    if fb._one:
                        k_, hi_ = abs(fb._one), "R" if fb._one > 0 else "L"
                        fb.obs["brow_" + hi_].location[2] += 0.085 * k_
                        fb.obs["brow_" + ("L" if hi_ == "R" else "R")].location[2] -= 0.035 * k_
                fb.apply_values = asking
            fb._one = sh.get("one_brow", {}).get(n_, 0.0)
        for n_, dz_ in (FILM.get("brow_z") or {}).items() if FILM else ():
            fs = rigs.get(n_, {}).get("face_ctl")
            if fs is not None and not hasattr(fs, "_brow_z"):
                fs._brow_z, under_ = dz_, fs.apply_values

                def moved(v, fs=fs, under_=under_):
                    under_(v)
                    for sd in "LR":
                        fs.obs["brow_" + sd].location[2] += fs._brow_z
                fs.apply_values = moved
        on = "wobi" in sh.get("who", {}) and sh.get("bag", False) and "wobi" in rigs and not (FILM and FILM.get("leaves") and t <= FILM["leaves"]["until"])
        for o in bag.obs + [bag.strap]:
            o.hide_render = not on
        if on:
            bpy.context.view_layer.update()
            sz = L.size_of("wobi")
            if not bag.ready:
                bag.fit(rigs["wobi"], sz)
            bag.place(rigs["wobi"], L.swing(sh, t), sz, sh.get("bagturn", 0.0))
            if sh.get("baglift"):
                bag.root.matrix_world = Matrix.Translation((0, 0, sh["baglift"])) @ bag.root.matrix_world
        if more:
            more(sh, t, bag, rigs)

    def safe(scn, *a):                                       # Blender swallows errors in handlers: the pictures would freeze half-way, unnoticed
        try:
            now(scn, *a)
        except Exception:
            import os
            import traceback
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(4)
    bpy.app.handlers.frame_change_post.append(safe if FILM else now)
