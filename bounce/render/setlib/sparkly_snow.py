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

RIM, DEEP = 0.05, 0.05                 # the raised rim round a print, the depth of its bottom (studs)
R_IN = 25.0                            # the fine snow with the hollows; outside it one big flat ring
WOOD = [(16.5, -4.0, 1.0), (20.5, -1.5, 0.95), (25.0, 1.5, 1.1), (30.0, 4.0, 1.0), (17.0, -11.0, 1.15), (23.5, -7.0, 1.2),
        (29.5, -3.5, 1.1), (35.5, 1.0, 1.15), (27.5, 21.5, 1.0), (34.0, 16.0, 1.1)]
SHADE = ((26.0, 11.6), (2.5, 1.35))    # the line the wood's shade lies along
COL = dict(snow="#BFD2E8", shade="#8DAEDD", deep="#1E3C93", gold="#FFC545", teal="#8FC4C0", cap="#D3E1F1", bark="#C8946A",
           bag="#F6DE8C", strap="#E8C46A", dot="#FFE9D2")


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
    """a print: the snow outside, a gold line at the edge, deep blue inside, gold dust at the bottom; light = object colour"""
    m = mat(name, COL["snow"], 0.9, spec=0.1)
    nt, ma, step, mix = _nodes(m)
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "sd"                                  # signed distance to the outline, + outside
    sd = at.outputs["Fac"]
    info = nt.nodes.new("ShaderNodeObjectInfo")
    sc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(info.outputs["Color"], sc.inputs[0])
    lit = sc.outputs[0]
    inside = step(sd, 0.008, -0.012)
    k = ma("MULTIPLY", lit, lit)
    # the gold line: from just outside the edge to 0.05 inside by day; at full light it runs all over the bottom
    low = ma("SUBTRACT", -0.016, ma("MULTIPLY", step(lit, 0.6, 1.0), 0.45))
    line = ma("MULTIPLY", step(sd, 0.030, 0.016), step(sd, ma("SUBTRACT", low, 0.014), low))
    nz = nt.nodes.new("ShaderNodeTexNoise")                   # the dust
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 26.0, 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    dust = ma("MULTIPLY", step(nz.outputs[0], 0.72, 0.78), step(sd, -0.09, -0.14))
    gold = ma("MULTIPLY", ma("MAXIMUM", line, ma("MULTIPLY", dust, 0.8)), step(lit, 0.0, 0.25))
    col = mix(inside, _snow_colour(m, day), hexcol(COL["deep"]))
    col = mix(gold, col, hexcol(COL["gold"]))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    warm = ma("MULTIPLY", step(sd, 0.10, 0.0), ma("MULTIPLY", k, 0.10))         # a breath of gold on the rim
    em = mix(gold, mix(inside, mix(warm, (0, 0, 0, 1), hexcol(COL["gold"])), tuple(0.22 * v for v in hexcol(COL["deep"])[:3]) + (1,)), hexcol(COL["gold"]))
    nt.links.new(em, b.inputs["Emission Color"])
    nt.links.new(ma("ADD", ma("MULTIPLY", gold, ma("MULTIPLY", lit, 0.75)), ma("SUBTRACT", 1.0, gold)), b.inputs["Emission Strength"])
    m["toon"] = "3d"                                          # toonlib leaves it alone: the gold keeps its strength
    return m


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


def _height(sd):
    sm = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((sd - a) / (b - a), 0, 1))      # noqa: E731
    bowl = -DEEP * (1 - sm(-0.035, 0.0))
    rim = 0.012 * np.clip(1 - np.abs(sd - 0.03) / 0.04, 0, 1)
    return bowl + rim


class Shape:
    """one foot: the bowl mesh and the loop that is cut out of the snow"""
    N = 180

    def __init__(self, who, left, scale):
        loops = [np.array(o) * scale * ((-1, 1) if left else (1, 1)) for o in SP.FEET[who].get("parts") or [SP.FEET[who]["outline"]]]
        whole = np.array(SP.FEET[who]["outline"]) * scale * ((-1, 1) if left else (1, 1))
        th = np.linspace(0, 2 * np.pi, self.N, endpoint=False)
        D = np.c_[np.cos(th), np.sin(th)]
        lo, hi = np.zeros(self.N), np.full(self.N, 1.2)           # the loop: RIM outside the outline
        for _ in range(24):
            mid = (lo + hi) / 2
            out = _sd(D * mid[:, None], whole) > RIM
            lo, hi = np.where(out, lo, mid), np.where(out, mid, hi)
        self.loop = D * lo[:, None]
        f = np.r_[np.linspace(0.08, 0.5, 6), np.linspace(0.53, 1.0, 40)]
        V = [(0.0, 0.0)] + [tuple(p) for r in f for p in self.loop * r]
        F = [(0, 1 + i, 1 + (i + 1) % self.N) for i in range(self.N)]
        for k in range(len(f) - 1):
            a, b = 1 + k * self.N, 1 + (k + 1) * self.N
            F += [(a + i, b + i, b + (i + 1) % self.N, a + (i + 1) % self.N) for i in range(self.N)]
        V = np.array(V)
        sd = np.min([_sd(V, q) for q in loops], 0)               # the toes may be pads of their own
        z = _height(sd)
        z[-self.N:] = 0.0
        self.me = bpy.data.meshes.new("print_%s_%s" % (who, "l" if left else "r"))
        self.me.from_pydata([(x, y, h) for (x, y), h in zip(V, z)], [], F)
        a = self.me.attributes.new("sd", "FLOAT", "POINT")
        a.data.foreach_set("value", sd.astype(np.float32))
        self.me.polygons.foreach_set("use_smooth", [True] * len(self.me.polygons))


def _snow(prints, shapes, m):
    """the ground: a fine disc with a hole for every print, and a flat ring out to the hills"""
    pts, edges, loops = [], [], []
    nb = 160
    pts += [Vector((R_IN * math.cos(2 * math.pi * i / nb), R_IN * math.sin(2 * math.pi * i / nb))) for i in range(nb)]
    edges += [(i, (i + 1) % nb) for i in range(nb)]
    for p in prints:
        a = math.radians(p["yaw"])
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        q = shapes[(p["who"], p["left"], p["scale"])].loop @ R.T + (p["x"], p["y"])
        loops.append(q)
        k = len(pts)
        pts += [Vector(v) for v in q]
        edges += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]
    cen = np.array([(p["x"], p["y"]) for p in prints]) if prints else np.zeros((0, 2))
    for i in range(-25, 26):
        for j in range(-25, 26):
            x, y = i * 1.0 + 0.013 * (j % 7), j * 1.0 + 0.011 * (i % 5)
            if math.hypot(x, y) < R_IN - 0.5 and (len(cen) == 0 or np.hypot(*(cen - (x, y)).T).min() > 0.85):
                pts.append(Vector((x, y)))
    V, _, F, ov, _, _ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    if len(V) != len(pts):
        print("SPARKLY: %d print edges cross (%d points became %d)" % (abs(len(V) - len(pts)), len(pts), len(V)))
    V = np.array([tuple(v) for v in V])
    C = np.array([V[list(f)].mean(0) for f in F])
    keep = np.ones(len(F), bool)
    for q in loops:
        near = np.where(np.hypot(*(C - q.mean(0)).T) < 0.9)[0]
        keep[near[_sd(C[near], q) < 0]] = False
    F = [f for f, k in zip(F, keep) if k]
    me = bpy.data.meshes.new("snow_ground_fine")
    n = len(V)
    big = [(900 * math.cos(2 * math.pi * i / nb), 900 * math.sin(2 * math.pi * i / nb), 0) for i in range(nb)]
    me.from_pydata([(x, y, 0) for x, y in V] + big, [], [tuple(f) for f in F] + [(i, (i + 1) % nb, n + (i + 1) % nb, n + i)[::-1] for i in range(nb)])
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("snow_ground_fine", me))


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


def crown(z):
    """half the width of the big tree's crown at a height (the block: an egg, 13 high, 7 wide)"""
    u = (z - L.CROWN["mid"]) / L.CROWN["up" if z > L.CROWN["mid"] else "down"]
    return L.CROWN["r"] * math.sqrt(max(0.0, 1 - u * u))


def _big_tree(mod, m):
    """BLOCK: round crown, trunk, one branch; nothing finished"""
    B = mod.Blobs("sp_tree")
    B.taper((0, 0, -0.1), [(0.0, 1.35), (0.35, 1.1), (0.9, 0.9), (1.7, 0.78), (3.0, 0.7), (6.5, 0.6)], m["bark"])
    C = L.CROWN
    B.add((0, 0, C["mid"]), (C["r"] * 0.93, C["r"] * 0.93, C["up"]), m["teal"], segs=40, rings=20)
    B.add((0, 0, C["mid"]), (C["r"] * 0.93, C["r"] * 0.93, C["down"]), m["teal"], segs=40, rings=20)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.35
        B.add((math.cos(a) * C["r"] * 0.52, math.sin(a) * C["r"] * 0.52, C["mid"] - 0.7), (1.68, 1.68, 1.6), m["teal"], segs=24, rings=12)
    B.add((0, 0, C["mid"] + C["up"] * 0.36), (C["r"] * 0.80, C["r"] * 0.80, C["up"] * 0.68), m["cap"], segs=40, rings=20)
    B.add((0, 0, 0.0), (2.1, 2.1, 0.5), m["cap"], segs=20, rings=8)
    obs = B.build()
    B = mod.Blobs("sp_branch")
    (x0, y0, z0), (x1, y1, z1) = L.BRANCH
    B.bar((x0, y0, z0), (x1, y1, z1), 0.26, m["bark"], segs=12)
    B.add((x1, y1, z1), (0.3, 0.3, 0.3), m["bark"], segs=12, rings=8)
    obs += B.build()
    # lights: four rings, white and peach by turns; the top is several separate dots, never one
    rings = []
    me = bpy.data.meshes.new("sp_dot")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.17)
    bm.to_mesh(me)
    bm.free()
    for q, (z, n) in enumerate(L.RINGS):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (q % 2)) / n
            r = crown(z) * 0.99 + (0.1 if z < 10 else 0.0)
            ob = bpy.data.objects.new("sp_dot_%d_%02d" % (q, k), me.copy())
            ob.data.materials.append(m["dot_w"] if k % 2 else m["dot_p"])
            ob.location = (r * math.cos(a), r * math.sin(a), z + 0.18 * math.sin(k * 2.4))
            bpy.context.scene.collection.objects.link(ob)
            ob.visible_shadow = False
            rings.append((ob, q))
    return obs, rings


# ------------------------------------------------------------------ the bag (BLOCK)
class Bag:
    """a soft yellow block at Wobi's side on a thin strap. It hangs from a point on the strap and swings by shot["swing"]
    (degrees: forward, sideways); the strap is a ring laid round his body, a little off it, the head left out."""

    def __init__(self, mod, m):
        B = mod.Blobs("sp_bag")
        B.add((0, 0, -0.42), (0.40, 0.25, 0.46), m["bag"], segs=24, rings=14)
        B.add((0, 0.01, 0.0), (0.27, 0.17, 0.12), m["strap"], segs=18, rings=8)
        B.add((0.05, 0.20, -0.62), (0.085, 0.06, 0.085), m["hole"], segs=14, rings=8)
        self.obs = B.build()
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
        sp = self.cu.splines.new("POLY")
        sp.use_cyclic_u = True
        sp.points.add(len(self.ring) - 1)
        for q, p in zip(sp.points, self.ring):
            q.co = (*p, 1.0)
        self.ready = True

    def place(self, rig, swing, size):
        T = rig["joints"]["Torso"]
        rest = Matrix.Translation(-Vector(rig["data"]["pivots"]["Torso"]))
        M = T.matrix_world @ rest
        self.strap.matrix_world = M
        p = M @ self.at
        yaw = rig["root"].matrix_world.to_euler("XYZ").z
        # it hangs straight down by its own weight; the swing is added
        self.root.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(-swing[0]), 4, "X") @ Matrix.Rotation(math.radians(swing[1]), 4, "Y") @ Matrix.Scale(size, 4)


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
                return                                        # no heap where the trail, the flower and the cameras are
            super().add(center, radii, material, **kw)
    plain = mod.Blobs
    mod.Blobs, mod.plane = Blobs, lambda *a, **k: None
    mod.build(rng, lk)
    mod.Blobs = plain
    m = dict(teal=mat("snow_leaf_teal2", COL["teal"], 0.8), cap=mat("snow_cap2", COL["cap"], 0.9), bark=mat("snow_bark2", COL["bark"], 0.8),
             bag=mat("sp_bag", COL["bag"], 0.8), strap=mat("sp_strap", COL["strap"], 0.8), hole=mat("sp_hole", "#7A5A2C", 0.9),
             dot_w=S.emit_mat("sp_dot_w", "#FFF6E8", 1.0), dot_p=S.emit_mat("sp_dot_p", "#FFC9A0", 1.0))
    W = plain("sp_wood")
    leaf = [mat("snow_leaf_w%d" % i, c, 0.8) for i, c in enumerate(("#9CCFC4", "#A9D8CB", "#8FC4C0"))]
    for k, (x, y, s) in enumerate(WOOD):
        _tree(W, x, y, s, leaf[k % 3], m["cap"], m["bark"], k)
    wood = W.build()
    tree, dots = _big_tree(mod, m)

    sets_ = L.PRINTS
    prints = [p for k in sets_ for p in sets_[k]]
    shapes = {}
    pm = _print_mat("print_gold", day)
    for p in prints:
        key = (p["who"], p["left"], p["scale"])
        if key not in shapes:
            shapes[key] = Shape(*key)
            shapes[key].me.materials.append(pm)
    _snow(prints, shapes, _snow_mat("snow_ground", day))
    lamps = []
    for grp, ps in sets_.items():
        for i, p in enumerate(ps):
            ob = bpy.data.objects.new("print_%s_%02d" % (grp, i), shapes[(p["who"], p["left"], p["scale"])].me)
            ob.location = (p["x"], p["y"], 0.0)
            ob.rotation_euler = (0, 0, math.radians(p["yaw"]))
            bpy.context.scene.collection.objects.link(ob)
            lamps.append((ob, grp, i))
    bag = Bag(mod, m)

    def now(scn, *_):
        sh, t = L.shot_at(scn.frame_current)
        for ob, grp, i in lamps:
            v = L.light(sh, grp, i, t)
            ob.color = (v, v, v, 1.0)
        for o in tree:
            o.hide_render = not sh.get("tree", True)
        for o, q in dots:
            o.hide_render = q not in sh.get("lights", ())
        for o in wood:
            o.hide_render = not sh.get("wood", True)
        rigs = getattr(sys.modules["__main__"], "rigs", {})
        on = "wobi" in sh.get("who", {}) and sh.get("bag", False) and "wobi" in rigs
        for o in bag.obs + [bag.strap]:
            o.hide_render = not on
        if on:
            bpy.context.view_layer.update()
            sz = L.size_of("wobi")
            if not bag.ready:
                bag.fit(rigs["wobi"], sz)
            bag.place(rigs["wobi"], L.swing(sh, t), sz)
    bpy.app.handlers.frame_change_post.append(now)
