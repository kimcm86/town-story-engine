"""Film 7 (rainy_picnic), Blender side: the rain stream, the leaf boats with their fruit, the leaf plates, the flat blanket, the porch.

Everything is made here from numbers, no outside files. Made by Opus 5.6 standing in for Fable (January 2027).

    props (proplib.BUILDERS, for plan.json "props" and scene scripts):
        leaf_boat, leaf_boat_strawberry, leaf_boat_slice, leaf_boat_banana     origin = the water under the middle of the leaf, +y = the way it sails
        leaf_plate, leaf_plate_full (strawberry + slice), leaf_plate_banana    origin = the floor under it
        strawberry, orange_slice, banana                                       origin = the lowest point
        picnic_blanket_flat                                                    6 x 4.4, origin = the floor
    set pieces, called by setlib/kids_meadow_rain.py: stream(), porch(), Rings, RoofDrops

Colours are painted per point (attribute "rp_col"). Every material here is marked as finished for the toon3d look ("toon"), so that
toonlib neither pales it like the set nor takes its shine: fruit and water are the stars of the film."""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import rainstream as R  # noqa: E402

_MATS, _MESH = {}, {}


# ------------------------------------------------------------------ small helpers

def lin(h):
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def sm(a, b, x):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def mix(a, b, f):
    f = np.asarray(f, float)[..., None]
    return a * (1 - f) + b * f


def painted(name, rough=0.6, spec=0.25, coat=0.0, glow=0.0, sss=0.0):
    """A surface that takes its colour from the painted points."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "rp_col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.25
    if glow:                                            # a little of its own colour, so that it stays fresh in the shade
        nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    m["toon"] = "3d"
    _MATS[name] = m
    return m


def mesh(name, v, quads, tris, mat, col, smooth=True):
    me = bpy.data.meshes.new(name)
    q = np.asarray(quads, np.int32).reshape(-1, 4)
    t = np.asarray(tris, np.int32).reshape(-1, 3)
    v = np.asarray(v, np.float32)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(q.size + t.size)
    me.loops.foreach_set("vertex_index", np.concatenate([q.ravel(), t.ravel()]))
    me.polygons.add(len(q) + len(t))
    me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(q)) * 4, q.size + np.arange(len(t)) * 3]).astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(q) + len(t), smooth))
    me.update(calc_edges=True)
    if col is not None:
        at = me.attributes.new("rp_col", "FLOAT_COLOR", "POINT")
        c = np.ones((len(v), 4), np.float32)
        c[:, :3] = col
        at.data.foreach_set("color", c.ravel())
    me.materials.append(mat)
    return me


def obj(name, me, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=None, shadow=True):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    if scale is not None:
        o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    o.visible_shadow = shadow
    return o


def grid_faces(nu, nv, wrap=False, flip=False):
    """Quads of a grid nu x nv (points run along v first). wrap: v closes."""
    q = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            k = (j + 1) % nv
            f = (i * nv + j, (i + 1) * nv + j, (i + 1) * nv + k, i * nv + k)
            q.append(f[::-1] if flip else f)
    return q


class Bag:
    """Many painted pieces in one mesh."""

    def __init__(self):
        self.v, self.q, self.t, self.c, self.n = [], [], [], [], 0

    def add(self, v, q, t, c):
        v = np.asarray(v, float)
        if len(q):
            self.q.append(np.asarray(q) + self.n)
        if len(t):
            self.t.append(np.asarray(t) + self.n)
        self.v.append(v)
        self.c.append(np.broadcast_to(c, v.shape))
        self.n += len(v)

    def mesh(self, name, mat):
        return mesh(name, np.vstack(self.v), np.vstack(self.q) if self.q else [], np.vstack(self.t) if self.t else [], mat, np.vstack(self.c))


def tube(pts, radii, segs=10, squash=None):
    """A closed round stick along points -> v, quads, tris."""
    pts = np.asarray(pts, float)
    radii = np.broadcast_to(radii, (len(pts),))
    tan = np.gradient(pts, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    ref = np.array((0, 0, 1.0)) if abs(tan[0][2]) < 0.8 else np.array((0, 1.0, 0))
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(a, tan)
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    k = np.ones(segs) if squash is None else squash(th)
    v = (pts[:, None] + (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None]) * (radii[:, None] * k[None])[..., None]).reshape(-1, 3)
    n = len(pts)
    q = grid_faces(n, segs, wrap=True)
    v = np.vstack([v, pts[0] - tan[0] * radii[0] * 0.5, pts[-1] + tan[-1] * radii[-1] * 0.5])
    t = [(n * segs, j, (j + 1) % segs) for j in range(segs)] + [(n * segs + 1, (n - 1) * segs + (j + 1) % segs, (n - 1) * segs + j) for j in range(segs)]
    return v, q, t


# ------------------------------------------------------------------ the leaf

LEAF_DK, LEAF, LEAF_LT, LEAF_EDGE, VEIN = [lin(c) for c in ("#3c9f45", "#52b84c", "#77cf58", "#c3ec8c", "#d5f2a6")]


def leaf_mesh(L=1.8, W=1.3, rim=0.2, thick=0.10, tip=1.0, curl=0.10, key="boat"):
    """A thick leaf like a small dish: +y is the tip, -y the stem. The flat middle lies at z = thick, the edge stands `rim` higher.
    Real ones show: a pointed tip, a middle vein with side veins that bend forward, an edge that turns up."""
    if key in _MESH:
        return _MESH[key]
    nr, na = 30, 108                                    # rings from the middle to the edge, points round
    th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    # outline: an egg with its point at the tip
    c, s = np.cos(th), np.sin(th)
    ex, ey = W / 2 * c, L / 2 * s
    u = (s + 1) / 2                                     # 0 stem .. 1 tip
    ex = ex * (1.0 + 0.10 * (1 - u) - 0.30 * tip * u ** 3)
    ey = ey + 0.10 * tip * L * np.exp(-(c / 0.16) ** 2) * (s > 0) - 0.02 * L * np.exp(-(c / 0.2) ** 2) * (s < 0) * -1
    wav = 1 + 0.012 * np.sin(5 * th + 0.5) + 0.01 * np.sin(8 * th + 2)
    ex, ey = ex * wav, ey * wav
    rr = np.linspace(0, 1, nr) ** 0.85
    x, y = rr[:, None] * ex[None], rr[:, None] * ey[None]
    lift = sm(0.50, 1.0, rr)[:, None] * (rim * (1 + 0.10 * np.sin(3 * th + 1.0))[None]) + curl * sm(0.7, 1.0, rr)[:, None] * np.exp(-(c / 0.3) ** 2)[None] * (s > 0)
    yy = y / (L / 2)
    # veins, drawn in the leaf's own plane: the middle one thick, the side ones bend toward the tip
    mid = np.exp(-(x / (0.040 * (1.25 - 0.55 * np.clip((yy + 1) / 2, 0, 1)))) ** 2)
    f = (yy - 1.15 * np.abs(x) / (W / 2) * 0.62 + 0.97) / 0.335
    d = np.abs(f - np.round(f)) * 0.335 * L / 2
    side = np.exp(-(d / 0.024) ** 2) * sm(0.03, 0.10, np.abs(x)) * (1 - sm(0.72, 0.92, rr))[:, None] * (np.round(f) >= 0)
    top = thick + lift + 0.022 * mid * (1 - sm(0.85, 1, rr))[:, None] - 0.012 * side
    under = lift * 1.0 - 0.0 + (1 - sm(0.0, 0.9, rr))[:, None] * 0.0
    edge = sm(0.86, 0.97, rr)[:, None] * np.ones_like(x)
    shade = 0.5 + 0.5 * np.sin(x * 5.0 + 1.3) * np.cos(y * 4.0)
    ct = mix(mix(LEAF, LEAF_LT, 0.45 * shade), LEAF_DK, 0.35 * (1 - sm(0.0, 0.5, rr))[:, None] * np.ones_like(x))
    ct = mix(ct, VEIN, np.clip(0.95 * mid + 0.62 * side, 0, 1))
    ct = mix(ct, LEAF_EDGE, 0.85 * edge)
    V, C, Q, T = [], [], [], []
    V.append(np.stack([x, y, top], -1).reshape(-1, 3))
    C.append(ct.reshape(-1, 3))
    Q += grid_faces(nr, na, wrap=True)
    n = nr * na
    # round edge: three rings from the upper to the lower side
    nx, ny = ex / np.hypot(ex, ey), ey / np.hypot(ex, ey)
    for k, (out, z) in enumerate(((0.035, 0.75), (0.045, 0.45), (0.025, 0.15))):
        V.append(np.stack([ex + nx * out, ey + ny * out, lift[-1] + thick * z], -1))
        C.append(np.broadcast_to(mix(LEAF_EDGE, LEAF, 0.25 + 0.3 * k), (na, 3)))
    Q += [tuple((nr - 1 + i) * na + (j + dj) % na for i, j, dj in ((a, j, 0), (a + 1, j, 0), (a + 1, j, 1), (a, j, 1))) for a in range(3) for j in range(na)]
    # underside
    base = (nr + 3) * na
    V.append(np.stack([x[::-1], y[::-1], under[::-1]], -1).reshape(-1, 3))
    C.append(np.broadcast_to(mix(LEAF, LEAF_DK, 0.5), (n, 3)))
    Q += [tuple((nr + 2) * na + k for k in (0,))] * 0
    for j in range(na):
        Q.append(((nr + 2) * na + j, base + j, base + (j + 1) % na, (nr + 2) * na + (j + 1) % na))
    Q += [tuple(base + k for k in f_) for f_ in grid_faces(nr, na, wrap=True)]
    # the short stem, growing out of the vein, a little up
    y0 = -L / 2
    sv, sq, st = tube([(0, y0 + 0.10, thick * 0.6 + rim * 0.72), (0.01, y0 - 0.02, thick * 0.5 + rim * 1.02), (0.03, y0 - 0.14, rim * 1.35 + thick * 0.4), (0.07, y0 - 0.25, rim * 1.75 + thick * 0.4)], [0.05, 0.055, 0.05, 0.058], 10)
    off = sum(len(a) for a in V)
    V.append(sv)
    C.append(np.broadcast_to(mix(VEIN, LEAF, 0.25), sv.shape))
    Q += [tuple(off + k for k in f_) for f_ in sq]
    T += [tuple(off + k for k in f_) for f_ in st]
    _MESH[key] = mesh("rp_leaf_" + key, np.vstack(V), Q, T, painted("rp_leaf", rough=0.42, spec=0.3, coat=0.12, glow=0.06), np.vstack(C))
    return _MESH[key]


# ------------------------------------------------------------------ fruit

RED, RED_LT, RED_DK, SEED = [lin(c) for c in ("#ee2f3a", "#ff6a5c", "#cf1730", "#ffe08a")]


def strawberry_mesh():
    """0.75 high, point down, green star on top. Axis = z, the point at z = 0."""
    if "straw" in _MESH:
        return _MESH["straw"]
    nt, na = 64, 96
    t = np.linspace(0, 1, nt)                            # 0 = point, 1 = shoulder's middle
    # profile: blunt point, belly high up, round shoulders
    a = t * np.pi
    zz = 0.66 * (0.5 - 0.5 * np.cos(a)) ** 0.92
    rad = 0.335 * np.sin(a) ** 0.80 * (0.62 + 0.52 * sm(0.0, 0.75, zz / 0.66) - 0.06 * sm(0.8, 1, zz / 0.66))
    th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    wob = 1 + 0.03 * np.cos(3 * th + 0.4) + 0.02 * np.cos(2 * th)
    P = np.stack([rad[:, None] * np.cos(th) * wob, rad[:, None] * np.sin(th) * wob, np.broadcast_to(zz[:, None], (nt, na))], -1)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    if (N[nt // 2] * P[nt // 2])[:, :2].sum() < 0:
        N = -N
    seeds, rows = [], 8
    for r in range(rows):                                # rows of seeds, each row shifted by half a step
        zf = 0.10 + 0.76 * r / (rows - 1)
        i = int(np.argmin(np.abs(zz / 0.66 - zf) + 10 * (np.arange(nt) > nt * 0.86)))
        k = max(4, int(round(rad[i] * 2 * np.pi / 0.168)))
        for j in range(k):
            seeds.append((i, int(round((j + 0.5 * (r % 2)) / k * na)) % na))
    col = np.broadcast_to(mix(RED, RED_DK, 0.45 * (1 - sm(0, 0.35, zz / 0.66))), (na, nt, 3)).transpose(1, 0, 2).copy()
    col = mix(col, RED_LT, 0.55 * sm(0.80, 1.0, zz / 0.66)[:, None] * np.ones((nt, na)))
    P0 = P.copy()
    for i, j in seeds:                                   # each seed sits in its own soft dimple
        d = np.linalg.norm(P0 - P0[i, j], axis=-1)
        P -= N * (0.016 * np.exp(-(d / 0.038) ** 2))[..., None]
        col = mix(col, RED_DK, 0.55 * np.exp(-(d / 0.040) ** 2))
    B = Bag()
    B.add(P.reshape(-1, 3), grid_faces(nt, na, wrap=True, flip=True), [], col.reshape(-1, 3))
    me = B.mesh("rp_strawberry", painted("rp_berry", rough=0.34, spec=0.35, coat=0.18, glow=0.10))
    S = Bag()
    th6 = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    for i, j in seeds:
        p, n = P0[i, j], N[i, j]
        up = np.array((0, 0, 1.0)) - n * n[2]
        up /= max(np.linalg.norm(up), 1e-6)
        sd = np.cross(up, n)
        ring = [p - n * 0.014 + (sd * math.cos(q) * 0.0165 + up * (math.sin(q) * 0.028 + 0.004 * (math.sin(q) > 0.9))) for q in th6]
        S.add(np.vstack([ring, p + n * 0.003]), [], [(8, k, (k + 1) % 8) for k in range(8)] + [(8, (k + 1) % 8, k) for k in range(8)], SEED)
    seeds_me = S.mesh("rp_seeds", painted("rp_seed", rough=0.5, spec=0.2, glow=0.15))
    # the star: seven pointed leaves that lie on the shoulders and curl up at their ends, and a stem
    G = Bag()
    for k in range(7):
        an = 2 * np.pi * k / 7 + 0.15 * math.sin(k * 2.3)
        ln = 0.29 * (1 + 0.14 * math.sin(k * 3.7))
        uu = np.linspace(0, 1, 9)
        ww = 0.088 * np.sin(np.pi * np.clip(uu * 0.86 + 0.14, 0, 1)) ** 0.8
        ht = 0.655 + 0.045 * np.sin(uu * 2.3) - 0.13 * uu ** 2 + 0.13 * uu ** 4
        e, f = np.array((math.cos(an), math.sin(an))), np.array((-math.sin(an), math.cos(an)))
        pts = []
        for u_, w_, h_ in zip(uu, ww, ht):
            for d, dz in ((-1, -0.012), (0, 0.016), (1, -0.012)):
                xy = e * ln * u_ + f * w_ * d
                pts.append((*xy, h_ + dz))
        g = grid_faces(9, 3)
        G.add(pts, g, [], mix(lin("#3f9e3f"), lin("#86d35c"), np.repeat(uu, 3) * 0.8))
    G.add(*tube([(0, 0, 0.64), (0.01, 0, 0.72), (0.045, 0.01, 0.80)], [0.034, 0.03, 0.036], 8), lin("#7cc653"))
    green_me = G.mesh("rp_star", painted("rp_green", rough=0.5, spec=0.2, glow=0.08))
    _MESH["straw"] = (me, seeds_me, green_me)
    return _MESH["straw"]


def slice_mesh():
    """One round orange slice, lying flat: 0.95 across, 0.22 thick, its underside at z = 0."""
    if "slice" in _MESH:
        return _MESH["slice"]
    R0, H, na, nr = 0.475, 0.22, 160, 40
    th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    r = np.concatenate([np.linspace(0, 0.395, nr - 8), np.linspace(0.403, 0.435, 8)])
    RR, TH = np.meshgrid(r, th, indexing="ij")
    seg = np.pi / 4
    off = (TH + 0.2) % seg
    dist = np.minimum(off, seg - off)                    # angle to the nearest skin between two segments
    sidew = RR * np.sin(np.clip(dist, 0, np.pi / 2))
    flesh = sm(0.010, 0.026, sidew) * sm(0.045, 0.075, RR) * (1 - sm(0.375, 0.395, RR))
    juice = 0.5 + 0.5 * np.sin(TH * 46 + 3 * np.sin(RR * 21)) * np.sin(RR * 40 + 2 * np.sin(TH * 9))
    cf = mix(lin("#ff9a1f"), lin("#ffbe4a"), 0.75 * juice * sm(0.06, 0.3, RR))
    cf = mix(cf, lin("#ff8a12"), 0.35 * sm(0.28, 0.38, RR))
    col = mix(np.broadcast_to(lin("#fff3d6"), cf.shape), cf, flesh)
    top = H + 0.014 * flesh - 0.004
    B = Bag()
    B.add(np.stack([RR * np.cos(TH), RR * np.sin(TH), top], -1).reshape(-1, 3), grid_faces(nr, na, wrap=True), [], col.reshape(-1, 3))
    B.add(np.stack([RR * np.cos(TH), RR * np.sin(TH), H - top], -1).reshape(-1, 3), grid_faces(nr, na, wrap=True, flip=True), [], col.reshape(-1, 3))
    prof = [(0.435, H - 0.004), (0.455, H - 0.012), (0.470, H - 0.040), (R0, H / 2), (0.470, 0.040), (0.455, 0.012), (0.435, 0.004)]
    cr = [lin("#fff0cf"), lin("#ffb44a"), lin("#ff9326"), lin("#ff8c1c"), lin("#ff8c1c"), lin("#ffb44a"), lin("#fff0cf")]
    B.add(np.vstack([np.stack([q * np.cos(th), q * np.sin(th), np.full(na, z)], -1) for q, z in prof]), grid_faces(len(prof), na, wrap=True), [], np.repeat(np.array(cr), na, axis=0))
    _MESH["slice"] = B.mesh("rp_slice", painted("rp_orange", rough=0.36, spec=0.35, coat=0.15, glow=0.12))
    return _MESH["slice"]


def banana_mesh():
    """1.7 long in its skin, lying on its side and curved in the ground plane: the middle bows to +x, its stem at +y."""
    if "banana" in _MESH:
        return _MESH["banana"]
    n, sg = 60, 30
    u = np.linspace(0, 1, n)
    an = (u - 0.5) * 1.35
    Rb = 1.22
    pts = np.stack([Rb * (np.cos(an) - math.cos(0.675)), Rb * np.sin(an), np.zeros(n)], -1)
    rad = 0.205 * (np.sin(np.pi * np.clip(u * 0.97 + 0.015, 0, 1)) ** 0.42)
    rad = np.where(u > 0.84, rad * (1 - sm(0.84, 0.94, u)) + 0.062 * sm(0.84, 0.94, u), rad)        # the neck and the stem
    rad = np.maximum(rad, 0.055)
    five = lambda a: 1 + 0.045 * np.cos(5 * a + 0.5)          # noqa: E731          real bananas have soft edges along them
    v, q, t = tube(pts, rad, sg, five)
    uu = np.append(np.repeat(u, sg), (0, 1))
    aa = np.append(np.tile(np.linspace(0, 2 * np.pi, sg, endpoint=False), n), (0, 0))
    c = mix(np.broadcast_to(lin("#ffd938"), v.shape), lin("#ffe873"), 0.5 + 0.5 * np.cos(aa))
    c = mix(c, lin("#f0bd22"), 0.45 * np.clip(np.cos(5 * aa + 0.5) - 0.6, 0, 1) / 0.4)
    c = mix(c, lin("#c9cf52"), 0.55 * sm(0.80, 0.90, uu))
    c = mix(c, lin("#7a5130"), sm(0.968, 0.98, uu) + (1 - sm(0.012, 0.035, uu)))
    v[:, 2] += 0.205
    v[:, 0] -= 0.13
    _MESH["banana"] = mesh("rp_banana", v, q, t, painted("rp_banana", rough=0.45, spec=0.28, coat=0.05, glow=0.08), c)
    return _MESH["banana"]


def strawberry(parent, loc=(0, 0, 0), yaw=0.0, lean=62.0, scale=1.0):
    """Lying a bit on its side: the axis leans `lean` degrees; its lowest point is at loc."""
    import mathutils
    rot = mathutils.Euler((math.radians(lean), 0, math.radians(yaw)))
    me = strawberry_mesh()
    co = np.empty(len(me[0].vertices) * 3, np.float32)
    me[0].vertices.foreach_get("co", co)
    M = np.array(rot.to_matrix())
    w = co.reshape(-1, 3) @ M.T * scale
    low = w[:, 2].min()
    mid = (w[:, :2].max(0) + w[:, :2].min(0)) / 2
    at = (loc[0] - mid[0], loc[1] - mid[1], loc[2] - low)
    for nm, m in zip(("berry", "seeds", "star"), me):
        obj("prop_rp_" + nm, m, parent, at, rot, scale, shadow=nm != "seeds")


# ------------------------------------------------------------------ boats, plates, blanket

FLOOR = 0.105                # where fruit lies on a leaf, above the leaf's own underside
FLOAT = -0.005               # the underside is just in the water


def _wake(parent, L, W):
    """Two soft light rings on the water round the leaf: it lies ON the water, and the water answers."""
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for k, (grow, w, a) in enumerate(((0.05, 0.085, 0.80), (0.27, 0.05, 0.42))):
        x, y = (W / 2 + grow) * np.cos(th), (L / 2 + grow * 1.15) * np.sin(th)
        y = y - 0.10 * k
        wv = w * (0.72 + 0.28 * np.sin(2 * th + 0.6 + k))
        nx, ny = np.cos(th), np.sin(th)
        v = np.vstack([np.stack([x, y, np.full(72, 0.014)], -1), np.stack([x + nx * wv, y + ny * wv, np.full(72, 0.014)], -1)])
        q = [(j, 72 + j, 72 + (j + 1) % 72, (j + 1) % 72) for j in range(72)]
        obj("prop_rp_wake", mesh("rp_wake", v, q, [], white_film("rp_wake%d" % k, a), None), parent, shadow=False)


def fresh(name, color, glow=0.45):
    """One clean colour that does not go grey in the shade (flower petals)."""
    if name not in _MATS:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*lin(color), 1)
        b.inputs["Emission Strength"].default_value = glow
        b.inputs["Roughness"].default_value = 0.8
        b.inputs["Specular IOR Level"].default_value = 0.05
        m["toon"] = "3d"
        _MATS[name] = m
    return _MATS[name]


def white_film(name, alpha, color="#f4fcff"):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mx, tr, em = [nt.nodes.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission")]
    em.inputs[0].default_value = (*lin(color), 1)
    mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = "BLENDED"
    m["no_haze"] = True
    m["toon"] = "3d"
    _MATS[name] = m
    return m


def leaf_boat(k, fruit=None, wake=True):
    lng = 1.25 if fruit == "banana" else 1.0
    L, W = 1.8 * lng, 1.3
    me = leaf_mesh(L=L, W=W, key="boat_long" if lng > 1 else "boat")
    obj("prop_rp_leaf", me, k.root, (0, 0, FLOAT))
    z = FLOAT + FLOOR
    if fruit == "strawberry":
        strawberry(k.root, (0.0, 0.02, z + 0.004), yaw=28.0, lean=58.0)
    elif fruit == "slice":
        obj("prop_rp_slice", slice_mesh(), k.root, (0.0, 0.0, z + 0.11), (math.radians(13), math.radians(-7), 0.3))
    elif fruit == "banana":
        obj("prop_rp_banana", banana_mesh(), k.root, (-0.06, 0.0, z + 0.01))
    if wake:
        _wake(k.root, L, W)


def leaf_plate(k, full=True, banana=False, size=1.5, berry=True, slice_=True):
    if banana:
        obj("prop_rp_leaf", leaf_mesh(L=2.1, W=1.25, rim=0.15, thick=0.08, key="plate_long"), k.root)
        obj("prop_rp_banana", banana_mesh(), k.root, (-0.06, 0.0, 0.10))
        return
    obj("prop_rp_leaf", leaf_mesh(L=size * 1.04, W=size, rim=0.13, thick=0.08, tip=0.7, curl=0.05, key="plate%.2f" % size), k.root)
    if full:
        s = size / 1.5
        if berry:
            strawberry(k.root, (0.27 * s, -0.10 * s, 0.10), yaw=-150.0, lean=40.0, scale=0.95)
        if slice_:
            obj("prop_rp_slice", slice_mesh(), k.root, (-0.30 * s, 0.02, 0.125), (math.radians(-16), math.radians(-14), 0.1), 0.92)


PEACH, PEACH_DK, PEACH_ST = [lin(c) for c in ("#ffc4ae", "#f79a85", "#fff4ea")]


def blanket_flat(k, X=6.0, Y=4.4):
    """Plain peach cloth lying on a floor: round corners, a deeper hem with a light running stitch, a few soft folds."""
    nx, ny = 150, 110
    x, y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny), indexing="ij")
    px, py = x * X / 2, y * Y / 2
    c = 0.45                                            # corner radius: pull the corners in
    dx, dy = np.maximum(np.abs(px) - (X / 2 - c), 0), np.maximum(np.abs(py) - (Y / 2 - c), 0)
    d = np.hypot(dx, dy)
    k_ = np.where((dx > 0) & (dy > 0) & (d > 0), np.maximum(dx, dy) / np.maximum(d, 1e-9), 1.0)
    px = np.where(dx > 0, np.sign(px) * (X / 2 - c + dx * k_), px)
    py = np.where(dy > 0, np.sign(py) * (Y / 2 - c + dy * k_), py)
    e = np.minimum(np.minimum(X / 2 - np.abs(x * X / 2), Y / 2 - np.abs(y * Y / 2)), 9)          # from the edge
    wav = 0.030 * np.sin(px * 1.7 + py * 0.9 + 0.5) * np.sin(py * 1.5 - 0.7) + 0.022 * np.sin(px * 0.8 - py * 2.3 + 1.0)
    z = 0.050 + np.maximum(wav, -0.02) * sm(0.0, 0.8, e) + 0.045 * (np.sin(px * 2.9 + py * 2.6) * 0.5 + 0.5) ** 3 * (1 - sm(0.1, 0.9, e))
    z *= 0.25 + 0.75 * sm(0.0, 0.10, e)
    hem = 1 - sm(0.235, 0.26, e)
    run = np.where(np.minimum(X / 2 - np.abs(x * X / 2), 9) < Y / 2 - np.abs(y * Y / 2), py, px)
    st = (np.abs(e - 0.165) < 0.030) * (np.sin(run * 2 * np.pi / 0.30) > -0.15)
    col = mix(np.broadcast_to(PEACH, px.shape + (3,)), PEACH_DK, 0.92 * hem)
    col = mix(col, PEACH_ST, 0.9 * st)
    v = np.stack([px, py, z], -1).reshape(-1, 3)
    obj("prop_rp_blanket", mesh("rp_blanket", v, grid_faces(nx, ny), [], painted("rp_cloth", rough=0.9, spec=0.05), col.reshape(-1, 3)), k.root)


def blanket_bundle(k, a=1.15, b=0.62, c=0.60):
    """The blanket gathered up in two arms, or dropped on the boards: a soft round bundle 2.3 wide with deep folds that run round it, one darker hem and a
    corner that hangs out. Its lowest point is at z = 0."""
    nu, nv = 120, 160
    u, th = np.meshgrid(np.linspace(0.02, np.pi - 0.02, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing="ij")
    x0 = np.cos(u)
    fold = 0.5 * np.sin(3 * th + 5.2 * x0 + 0.6 * np.sin(2.3 * x0 + th)) + 0.32 * np.sin(5 * th - 7.1 * x0 + 1.3) + 0.18 * np.sin(8 * th + 3.3 * x0)
    deep = np.sign(fold) * np.abs(fold) ** 0.75
    r = np.sin(u) ** 0.62 * (1 + 0.115 * deep)
    x, y, z = a * x0 * (1 + 0.05 * np.sin(3 * th)), b * r * np.cos(th), c * r * np.sin(th)
    z = np.maximum(z, -0.50) + 0.50
    way = (th / (2 * np.pi) + 0.22 * x0) % 1.0                                            # the hem winds round the bundle
    hem = np.exp(-((way - 0.30) / 0.035) ** 2)
    y, z = y * (1 + 0.05 * hem), z + 0.02 * hem
    col = mix(mix(np.broadcast_to(PEACH, x.shape + (3,)), PEACH_DK, 0.55 * np.clip(-deep, 0, 1)), PEACH_DK, 0.92 * np.clip(hem * 1.5, 0, 1))
    B = Bag()
    B.add(np.stack([x, y, z], -1).reshape(-1, 3), grid_faces(nu, nv, wrap=True), [], col.reshape(-1, 3))
    n = 24
    p, q = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, n), indexing="ij")          # the corner that hangs down in front
    wd = 0.52 * (1 - p) ** 0.8 + 0.05
    v = np.stack([0.42 + wd * q + 0.10 * p, 0.60 + 0.10 * np.sin(p * 3.0) + 0.05 * np.sin(q * 5 + p * 3), 0.62 - 0.60 * p + 0.03 * np.cos(q * 4)], -1)
    edge = np.clip((np.abs(q) * wd - (wd - 0.10)) / 0.02, 0, 1)
    B.add(v.reshape(-1, 3), grid_faces(n, n), [], mix(np.broadcast_to(PEACH, (n, n, 3)), PEACH_DK, 0.92 * edge).reshape(-1, 3))
    ob = obj("prop_rp_bundle", B.mesh("rp_bundle", painted("rp_cloth", rough=0.9, spec=0.05)), k.root)
    m = ob.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.035, -1.0


def strawberry_top(k):
    """What is left of a strawberry: the green star with its stem, lying flat like a small star. 0.85 across, a little larger than life so that it reads on a phone."""
    obj("prop_rp_top", strawberry_mesh()[2], k.root, loc=(0, 0, -0.655 * 1.45 + 0.19), scale=1.45)


# ------------------------------------------------------------------ cheeks full of air

CHEEK = {"pado": ((0.98, 0.98, 3.08), 0.74, 0.56)}             # friend: (middle of his right cheek in the model, how wide, how far out)


def cheeks(rig, v):
    """Both cheeks blown up by v (0..1): a shape of the skin, made when it is first needed (film 7, shot 8)."""
    if not rig:
        return
    if "_cheeks" not in rig:
        rig["_cheeks"] = []
        who = next((n for n in CHEEK if any(o.name.split(".")[0].endswith(n + "_body") for o in rig["collection"].objects)), None)
        for o in rig["collection"].objects if who else ():
            if o.type != "MESH" or not o.data.shape_keys or not o.name.split(".")[0].endswith(("_body", "_mouthcap", "_mouthline")):
                continue
            (cx, cy, cz), wide, out = CHEEK[who]
            n = len(o.data.vertices)
            co = np.zeros(n * 3)
            base = o.data.shape_keys.reference_key
            base.data.foreach_get("co", co)
            co = co.reshape(-1, 3)
            d = np.zeros_like(co)
            for sd in (1, -1):
                r = np.linalg.norm((co - (sd * cx, cy, cz)) / (1.0, 1.0, 0.85), axis=1) / wide
                w = np.clip(1 - r * r, 0, 1) ** 2
                n_ = np.array((sd * 0.80, 0.58, 0.10))
                d += w[:, None] * n_ / np.linalg.norm(n_) * out
            d[co[:, 2] < 2.35] *= 0.4
            kb = o.shape_key_add(name="cheeks", from_mix=False)
            kb.data.foreach_set("co", (co + d).ravel())
            rig["_cheeks"].append(kb)
    for kb in rig["_cheeks"]:
        kb.value = v


# ------------------------------------------------------------------ the picnic basket

WILLOW, WILLOW_LT, WILLOW_DK, SAGE, SAGE_DK = [lin(c) for c in ("#d99a55", "#eeb873", "#a3662f", "#b9d3a4", "#93b67f")]


def _oval(th, a, b, n=3.2):
    """a box with very round corners: half width a (x), half depth b (y)"""
    c, s = np.cos(th), np.sin(th)
    k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1.0 / n)
    return a * k * c, b * k * s


def _twist(B, pts, r, col, col2, turns, segs=10):
    """a fat rope of two willow strands along points"""
    v, q, t = tube(pts, r, segs)
    n = len(pts)
    i, j = np.meshgrid(np.arange(n), np.arange(segs), indexing="ij")
    w = np.abs(np.sin(np.pi * (i / (n - 1) * turns + j / segs)))
    mid = np.repeat(np.asarray(pts, float), segs, axis=0)
    v[:n * segs] = mid + (v[:n * segs] - mid) * (0.80 + 0.26 * w.reshape(-1, 1) ** 0.6)
    B.add(v, q, t, np.vstack([mix(col2, col, np.clip(w.reshape(-1) * 1.5, 0, 1)), [col, col]]))


def _weave(u, row, n):
    """over and under: how far a fat strand stands out (0..1) at angle number u in row number row (running, n rows), and its colour"""
    f = row - np.floor(row)
    bulge = np.sin(np.pi * np.clip(f, 0, 1)) ** 0.55
    over = 0.5 + 0.5 * np.cos(2 * np.pi * u + np.pi * np.floor(row))
    return bulge * (0.12 + 0.88 * over), bulge, over


LX, LY, HB = 1.0, 1.3, 1.50                # half sizes across (x) and along (y), height of the wicker; the long way is y
_FILL = (                                   # kind, x, y, z, turn: 6 strawberries, 4 slices, 1 banana, heaped over the rim
    ("slice", -0.42, 0.72, 1.20, (20, -24, 0)), ("slice", 0.44, 0.74, 1.24, (24, 26, 40)), ("slice", 0.50, -0.50, 1.30, (-28, 34, 10)), ("slice", -0.52, -0.16, 1.32, (-8, -38, 60)),
    ("berry", 0.02, 0.62, 1.34, (60, 30)), ("berry", 0.52, 0.14, 1.28, (50, 200)), ("berry", -0.40, -0.78, 1.22, (55, 120)), ("berry", 0.16, -0.86, 1.25, (48, -40)),
    ("berry", 0.55, 0.60, 1.52, (62, -60)), ("berry", -0.50, 0.36, 1.58, (40, 100)), ("banana", 0.02, -0.12, 1.50, (8, 0, 6)))


def basket(k, lid=142.0, full=True):
    """2.6 x 2.0 x 1.7, honey-brown willow, a sage-green cloth over the edge, two loops to pull. The long way is the prop's own y:
    +y = the lid's hinge, -y = the loop Pado pulls. With yaw -90 the hinge is on the left of the picture. lid: degrees open (0 = shut)."""
    wick = painted("rp_willow", rough=0.62, spec=0.18, glow=0.05)
    na, rows, per = 220, 8, 8
    th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    nz = rows * per + 1
    zz = np.linspace(0.0, HB, nz)
    row = zz / HB * rows
    bul, b1, over = _weave((np.arange(na) * 18 / na)[None, :], np.minimum(row, rows - 1e-6)[:, None], rows)
    grow = (0.86 + 0.10 * sm(0, 1, zz / HB))[:, None]
    ox, oy = _oval(th, LX, LY)
    nx, ny = ox / np.hypot(ox, oy), oy / np.hypot(ox, oy)
    B = Bag()
    P = np.stack([ox * grow + nx * (0.12 * bul - 0.03), oy * grow + ny * (0.12 * bul - 0.03), np.broadcast_to(zz[:, None], bul.shape)], -1)
    c = mix(mix(np.broadcast_to(WILLOW_DK, P.shape), WILLOW, np.clip(b1 * 1.5, 0, 1)), WILLOW_LT, 0.85 * np.clip(bul - 0.35, 0, 1) / 0.65)
    B.add(P.reshape(-1, 3), grid_faces(nz, na, wrap=True), [], c.reshape(-1, 3))
    iz = np.linspace(HB, 0.10, 30)                                                        # inside: the same strands, in the shade, and a woven floor
    bi, b2, _ = _weave((np.arange(na) * 18 / na)[None, :] + 0.5, np.minimum(iz / HB * rows, rows - 1e-6)[:, None], rows)
    gi = (0.80 + 0.10 * sm(0, 1, iz / HB))[:, None]
    P = np.stack([ox * gi - nx * 0.04 * bi, oy * gi - ny * 0.04 * bi, np.broadcast_to(iz[:, None], bi.shape)], -1)
    c = mix(np.broadcast_to(WILLOW_DK * 0.95, P.shape), WILLOW, 0.8 * np.clip(b2, 0, 1))
    B.add(P.reshape(-1, 3), grid_faces(30, na, wrap=True), [], c.reshape(-1, 3))
    rr = np.linspace(1, 0, 40)
    X, Y = ox[None] * 0.80 * rr[:, None], oy[None] * 0.80 * rr[:, None]
    chk = np.sin(X * 2 * np.pi / 0.46) * np.sin(Y * 2 * np.pi / 0.46)
    st = np.abs(np.sin(Y * np.pi / 0.115)) ** 0.5
    B.add(np.stack([X, Y, 0.10 + 0.03 * st + 0.02 * chk], -1).reshape(-1, 3), grid_faces(40, na, wrap=True), [], mix(mix(np.broadcast_to(WILLOW_DK, X.shape + (3,)), WILLOW, st), WILLOW_LT, 0.5 * np.clip(chk, 0, 1)).reshape(-1, 3))
    fx, fy = _oval(np.linspace(0, 2 * np.pi, 121), LX * 0.90, LY * 0.90)
    _twist(B, np.stack([fx, fy, np.full(121, 0.07)], -1), 0.10, WILLOW_LT, WILLOW_DK, 30)
    for sd in (-1, 1):                                                                   # the loops: out at both ends, a hand goes through
        a = np.linspace(-0.12, np.pi + 0.12, 36)
        _twist(B, np.stack([0.66 * np.cos(a), sd * (1.22 + 0.50 * np.clip(np.sin(a), 0, 1) ** 0.6), 1.30 + 0.22 * np.sin(a)], -1), 0.085, WILLOW_LT, WILLOW_DK, 9)
    obj("prop_rp_basket", B.mesh("rp_basket", wick), k.root)
    C = Bag()                                                                            # the cloth: up inside, over the edge, hanging outside in soft waves
    prof = [(0.84, 1.02, 0), (0.87, 1.30, 0), (0.885, 1.50, 0), (0.915, 1.60, 0.0), (0.965, 1.615, 0.1), (1.005, 1.58, 0.3), (1.03, 1.46, 0.7), (1.045, 1.30, 1.0), (1.05, 1.16, 1.25), (1.04, 1.15, 1.25)]
    wave = np.sin(th * 11 + 0.6 * np.sin(2 * th))
    V = np.stack([np.stack([ox * g + nx * 0.035 * w * wave + nx * 0.03, oy * g + ny * 0.035 * w * wave + ny * 0.03, z - 0.055 * max(w - 0.6, 0) * wave], -1) for g, z, w in prof])
    c = np.broadcast_to(SAGE, V.shape) * 1.0
    c = mix(c, SAGE_DK, np.clip(np.array([p[2] for p in prof])[:, None] * (0.5 - 0.5 * wave)[None] * 0.55, 0, 1))
    c[-3:-1] = mix(c[-3:-1], lin("#f4f8ea"), np.array([0.0, 1.0])[:, None] * np.ones((2, na)))
    C.add(V.reshape(-1, 3), grid_faces(len(prof), na, wrap=True, flip=True), [], c.reshape(-1, 3))
    if full:                                                                             # the cloth under the fruit
        rr = np.linspace(1, 0, 12)
        C.add(np.stack([ox[None] * 0.86 * rr[:, None], oy[None] * 0.86 * rr[:, None], np.broadcast_to(1.06 + 0.0 * rr[:, None], (12, na))], -1).reshape(-1, 3), grid_faces(12, na, wrap=True), [], SAGE_DK)
    obj("prop_rp_cloth", C.mesh("rp_basket_cloth", painted("rp_cloth", rough=0.9, spec=0.05)), k.root)
    if full:
        for kind, x, y, z, rt in _FILL:
            if kind == "berry":
                strawberry(k.root, (x, y, z - 0.26), yaw=rt[1], lean=rt[0], scale=0.92)
            else:
                obj("prop_rp_" + kind, slice_mesh() if kind == "slice" else banana_mesh(), k.root, (x, y, z), [math.radians(q) for q in rt], 0.95)
    # the flat lid
    hinge = bpy.data.objects.new("prop_rp_hinge", None)
    bpy.context.scene.collection.objects.link(hinge)
    hinge.parent = k.root
    hinge.location = (0, LY * 0.97, 1.66)
    hinge.rotation_euler = (math.radians(-lid), 0, 0)
    B = Bag()
    rr = np.linspace(0, 1, 60)
    X, Y = ox[None] * 1.03 * rr[:, None], oy[None] * 1.03 * rr[:, None]
    for top in (1, -1):
        rw = (Y + 5.0) / 0.20
        f = rw - np.floor(rw)
        bu = np.sin(np.pi * f) ** 0.55
        ov = 0.5 + 0.5 * np.cos(2 * np.pi * X / 0.52 + np.pi * np.floor(rw))
        h = bu * (0.12 + 0.88 * ov)
        c = mix(mix(np.broadcast_to(WILLOW_DK, X.shape + (3,)), WILLOW, np.clip(bu * 1.5, 0, 1)), WILLOW_LT, 0.85 * np.clip(h - 0.35, 0, 1) / 0.65)
        if top < 0:                                                                       # its inside has the same cloth, so an open lid is seen as a lid
            e = sm(0.84, 0.86, rr)[:, None] * np.ones_like(X)
            c, h = mix(np.broadcast_to(SAGE, X.shape + (3,)), c, e), h * e + 0.55 * (1 - e)
        B.add(np.stack([X, Y - LY * 0.97, top * (0.045 + 0.06 * h)], -1).reshape(-1, 3), grid_faces(60, na, wrap=True, flip=top < 0), [], c.reshape(-1, 3))
    fx, fy = _oval(np.linspace(0, 2 * np.pi, 121), LX * 1.05, LY * 1.05)
    _twist(B, np.stack([fx, fy - LY * 0.97, np.zeros(121)], -1), 0.115, WILLOW_LT, WILLOW_DK, 32)
    obj("prop_rp_lid", B.mesh("rp_lid", wick), hinge)


# ------------------------------------------------------------------ the blanket in the air (first second of the film)

def blanket_fly(k, X=6.8, Y=4.4):
    """The same cloth as picnic_blanket_flat, in motion (core/picnic_cloth.py: a calculated cloth). T0 = the second in the film at which it starts."""
    import picnic_cloth as C
    import sets
    blanket_flat(k, X, Y)
    ob = k.root.children[0]
    me = ob.data
    mod = ob.modifiers.new("thick", "SOLIDIFY")
    mod.thickness, mod.offset = 0.032, 0.0
    nx, ny = 150, 110
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    rest = co.reshape(nx, ny, 3)
    A, B = C._basis(C.N, 241), C._basis(C.M, 177)                         # the flat blanket's points (round corners) on the calculated net
    iu, iv = (rest[..., 0] / X + 0.5) * 240, (rest[..., 1] / Y + 0.5) * 176
    i0, j0 = np.clip(iu.astype(int), 0, 239), np.clip(iv.astype(int), 0, 175)
    fu, fv = (iu - i0)[..., None], (iv - j0)[..., None]

    def update(t, fr=None):
        P = np.einsum("ai,bj,ijk->abk", A, B, C.at(max(0.0, (t or 0.0) - T0[0])), optimize=True)
        v = (P[i0, j0] * (1 - fu) + P[i0 + 1, j0] * fu) * (1 - fv) + (P[i0, j0 + 1] * (1 - fu) + P[i0 + 1, j0 + 1] * fu) * fv
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.update()
    sets.SET_UPDATERS.append(update)


T0 = [0.0]


def _bigger(_, k, v):
    for o in k.root.children:
        o.location, o.scale = o.location * v, o.scale * v


class Drops:
    """A few single drops with a place of their own (film 7: one on Mellow's nose, two in Tori's palm): fr["rp"]["drops"] = [[x, y, z, radius, height : width], ...]"""
    N = 3

    def __init__(self):
        import bmesh
        self.obs = []
        m = painted("rp_one_drop", rough=0.08, spec=0.8, glow=0.35)
        m["no_haze"] = True
        for i in range(self.N):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
            me = bpy.data.meshes.new("rp_one_drop%d" % i)
            bm.to_mesh(me)
            bm.free()
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            me2 = mesh("rp_one_drop%d" % i, co, [tuple(p.vertices) for p in me.polygons if len(p.vertices) == 4], [tuple(p.vertices) for p in me.polygons if len(p.vertices) == 3], m, np.broadcast_to(lin("#bfe6ff"), co.shape).copy())
            self.obs.append(obj("rp_one_drop%d" % i, me2, shadow=False))

    def update(self, items):
        for i, o in enumerate(self.obs):
            x, y, z, r, k = items[i] if i < len(items) else (0, 0, -50, 1e-3, 1)
            o.location, o.scale = (x, y, z), (r, r, r * k)


BUILDERS = {
    "leaf_boat": lambda k: leaf_boat(k), "leaf_boat_strawberry": lambda k: leaf_boat(k, "strawberry"), "leaf_boat_slice": lambda k: leaf_boat(k, "slice"),
    "leaf_boat_banana": lambda k: leaf_boat(k, "banana"), "leaf_plate": lambda k: leaf_plate(k, False), "leaf_plate_full": lambda k: leaf_plate(k),
    "leaf_plate_full_big": lambda k: leaf_plate(k, size=1.8), "leaf_plate_full_xl": lambda k: leaf_plate(k, size=2.05), "leaf_plate_slice_xl": lambda k: leaf_plate(k, size=2.05, berry=False), "leaf_plate_berry_xl": lambda k: leaf_plate(k, size=2.05, slice_=False),      # the friend holds the other
    "leaf_plate_banana": lambda k: leaf_plate(k, banana=True), "strawberry": lambda k: strawberry(k.root),
    "orange_slice": lambda k: obj("prop_rp_slice", slice_mesh(), k.root), "banana": lambda k: obj("prop_rp_banana", banana_mesh(), k.root),
    "picnic_blanket_flat": blanket_flat, "picnic_blanket_fly": blanket_fly,
    "picnic_basket_open": lambda k: basket(k), "picnic_basket": lambda k: basket(k, lid=15.0), "picnic_basket_empty": lambda k: basket(k, full=False),
    "picnic_basket_lid95": lambda k: basket(k, lid=95.0), "picnic_basket_lid50": lambda k: basket(k, lid=50.0),      # the lid swings shut in shot 3
    "strawberry_held": lambda k: strawberry(k.root, lean=14.0, scale=1.12),                 # standing in a fist, the star up
    "orange_slice_held": lambda k: obj("prop_rp_slice", slice_mesh(), k.root, loc=(0, -0.11, 0.50), rot=(math.radians(-90), 0, 0), scale=1.06),      # standing on its rim, its face to the front
    "leaf_boat_strawberry_big": lambda k: _bigger(leaf_boat(k, "strawberry"), k, 1.3),       # shot 10: the child must see it first
    "picnic_blanket_bundle": blanket_bundle, "strawberry_top": strawberry_top}


# ------------------------------------------------------------------ the stream

def _ribbon(ss, ds, zs):
    """Points of a band along the stream: ds(s) -> distances to the side, zs(s) -> heights."""
    v = []
    for s in ss:
        x, y, h = R.at(s)
        a = math.radians(h)
        for d, z in zip(ds(s), zs(s)):
            v.append((x + d * -math.cos(a), y + d * -math.sin(a), z))
    return np.array(v)


def water_material():
    """One clear skin. Seen from above the pebbles show through; seen flat it takes the colour of the sky. On it, running with the
    water: short light glints, a fine net of light (what the sun draws in shallow water) and a pale line along the edge."""
    m = bpy.data.materials.new("rp_water")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda k, **kw: _node(nt, k, **kw)              # noqa: E731
    L = nt.links.new
    uv = N("UVMap")
    uv.uv_map = "flow"                                  # x = studs down the stream, y = side, -1 .. 1
    sep = N("SeparateXYZ")
    L(uv.outputs[0], sep.inputs[0])
    clock = N("Value")
    clock.name = clock.label = "rp_clock"

    def M(op, a, b=0.0, c=0.0, clamp=False):
        n = N("Math")
        n.operation, n.use_clamp = op, clamp
        for i, q in enumerate((a, b, c)):
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                L(q, n.inputs[i])
        return n.outputs[0]

    def step(x, lo, hi):
        n = N("MapRange")
        n.interpolation_type = "SMOOTHSTEP"
        L(x, n.inputs["Value"])
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
        return n.outputs["Result"]

    def vec(x, y, z=0.0):
        n = N("CombineXYZ")
        for i, q in enumerate((x, y, z)):
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                L(q, n.inputs[i])
        return n.outputs[0]

    def noise(v, scale, detail=1.0):
        n = N("TexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        L(v, n.inputs["Vector"])
        return n.outputs[0]

    s, side, t = sep.outputs[0], sep.outputs[1], clock.outputs[0]
    run = M("SUBTRACT", s, M("MULTIPLY", t, 2.0))
    wob = noise(vec(M("SUBTRACT", s, M("MULTIPLY", t, 0.9)), M("MULTIPLY", side, 1.1), M("MULTIPLY", t, 0.25)), 1.1)
    # glints: long thin light strokes, in the direction of the flow
    g = noise(vec(M("MULTIPLY", run, 0.62), M("ADD", M("MULTIPLY", side, 6.2), M("MULTIPLY", wob, 1.6)), M("MULTIPLY", t, 0.35)), 1.0, 1.0)
    glint = step(g, 0.655, 0.72)                          # (wide white patches looked like ice: thinner, and the water shows through)
    # net of light
    vo = N("TexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.15
    L(vec(M("ADD", M("MULTIPLY", M("SUBTRACT", s, M("MULTIPLY", t, 1.1)), 0.8), M("MULTIPLY", wob, 1.3)), M("ADD", M("MULTIPLY", side, 1.15), M("MULTIPLY", wob, 0.9)), M("MULTIPLY", t, 0.3)), vo.inputs["Vector"])
    net = M("SUBTRACT", 1.0, step(vo.outputs["Distance"], 0.015, 0.10))
    ab = M("ABSOLUTE", side)
    shore = M("MULTIPLY", step(M("ADD", ab, M("MULTIPLY", wob, 0.14)), 0.95, 1.01), 0.75)
    lw = N("LayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    flat = step(lw.outputs["Facing"], 0.60, 0.97)        # 0 from above, 1 along the water
    deep = M("SUBTRACT", 1.0, step(ab, 0.35, 1.0))
    col = N("Mix")
    col.data_type = "RGBA"
    L(flat, col.inputs[0])
    col.inputs[6].default_value = (*lin("#4bb9ea"), 1)
    col.inputs[7].default_value = (*lin("#a9def9"), 1)
    df, em, wh, tr, a1, mx, mw, out = [N(k) for k in ("BsdfDiffuse", "Emission", "Emission", "BsdfTransparent", "MixShader", "MixShader", "MixShader", "OutputMaterial")]
    L(col.outputs[2], df.inputs[0])
    L(col.outputs[2], em.inputs[0])
    wh.inputs[0].default_value = (*lin("#f6fdff"), 1)
    a1.inputs[0].default_value = 0.35
    L(df.outputs[0], a1.inputs[1])
    L(em.outputs[0], a1.inputs[2])
    alpha = M("ADD", M("ADD", 0.25, M("MULTIPLY", deep, 0.27)), M("MULTIPLY", flat, 0.34), clamp=True)
    L(alpha, mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(a1.outputs[0], mx.inputs[2])
    white = M("MAXIMUM", M("MAXIMUM", M("MULTIPLY", glint, 0.62), M("MULTIPLY", net, M("SUBTRACT", 0.40, M("MULTIPLY", flat, 0.16)))), shore, clamp=True)
    L(white, mw.inputs[0])
    L(mx.outputs[0], mw.inputs[1])
    L(wh.outputs[0], mw.inputs[2])
    L(mw.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    m["no_haze"] = True
    m["toon"] = "3d"
    return m, clock


def _node(nt, kind, **kw):
    return nt.nodes.new("ShaderNode" + kind)


def dome(c, r, yaw, lob, segs=12, rings=3):
    """The upper half of a smooth flat pebble -> v, q, t."""
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    w = 1 + lob[0] * np.cos(2 * th + lob[1]) + lob[2] * np.cos(3 * th + lob[3])
    v = []
    for k in range(rings):
        a = math.pi / 2 * k / rings
        rr, z = math.cos(a) ** 0.8, math.sin(a)
        x, y = r[0] * rr * w * np.cos(th), r[1] * rr * w * np.sin(th)
        v.append(np.stack([c[0] + x * math.cos(yaw) - y * math.sin(yaw), c[1] + x * math.sin(yaw) + y * math.cos(yaw), np.full(segs, c[2] + r[2] * z)], -1))
    v.append([(c[0], c[1], c[2] + r[2])])
    n = rings * segs
    return np.vstack(v), grid_faces(rings, segs, wrap=True, flip=True), [(n, n - segs + j, n - segs + (j + 1) % segs) for j in range(segs)]


STONES = [lin(c) for c in ("#fbf4e6", "#f1ece4", "#dfe3e6", "#f6e2c8", "#e6dbe6", "#cfd9df", "#f8ead6")]


def stream(grass, state="running"):
    """-> update(t). state: "dry" (pebbles in the grass) | "wet" (shining) | "running"."""
    rng = random.Random(77)
    end = R.LENGTH + R.POOL_HALF
    ss = list(np.arange(0.0, R.LENGTH, 0.25)) + list(np.linspace(R.LENGTH, end - 0.002, 9))
    # the bed: pale and clean, greener toward the edges where grass grows into the water
    nd = 13
    f = np.linspace(-1, 1, nd)
    v = _ribbon(ss, lambda s: f * (R.half(s) + 0.06), lambda s: 0.012 + 0.0 * f)
    hue = np.array([0.5 + 0.5 * math.sin(3.1 * p[0] + 1.0) * math.cos(2.7 * p[1]) for p in v])
    c = mix(mix(np.broadcast_to(lin("#d9ecdd"), v.shape), lin("#b9e0cd"), hue), lin("#8fd48b"), np.tile(sm(0.62, 1.0, np.abs(f)), len(ss)))
    obj("rp_bed", mesh("rp_bed", v, grid_faces(len(ss), nd), [], painted("rp_bed", rough=0.8, spec=0.1), c))
    # pebbles: close together, none on another
    B, placed = Bag(), []
    for k in range(3000):
        s = rng.uniform(0.2, end - 0.3)
        h = R.half(s)
        d = rng.uniform(-1, 1)
        r = rng.choice((0.10, 0.14, 0.19, 0.24, 0.29)) * rng.uniform(0.85, 1.15)
        if abs(d) * h > h - 0.35 * r:
            continue
        x, y, _ = R.at(s)
        a = math.radians(_)
        x, y = x - d * h * math.cos(a), y - d * h * math.sin(a)
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (0.93 * (r + q[2])) ** 2 for q in placed[-900:]) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (0.93 * (r + q[2])) ** 2 for q in placed[:-900]):
            continue
        placed.append((x, y, r))
        v, q, t = dome((x, y, 0.010), (r * 1.12, r * 0.92, min(0.062, 0.42 * r)), rng.uniform(0, 3.1), (0.07, rng.uniform(0, 6), 0.04, rng.uniform(0, 6)))
        col = mix(STONES[rng.randrange(len(STONES))], lin("#ffffff"), 0.0) * rng.uniform(0.90, 1.02)
        B.add(v, q, t, np.clip(mix(np.broadcast_to(col * 0.80, v.shape), col, sm(0.0, 1.0, (v[:, 2] - 0.010) / 0.05)), 0, 1))
    wet = state != "dry"
    obj("rp_pebbles", B.mesh("rp_pebbles", painted("rp_pebble", rough=0.28 if wet else 0.8, spec=0.5 if wet else 0.1)), shadow=False)
    # a few round stones at the edge, half in the water
    B = Bag()
    for s, sd, r in ((2.6, 1, 0.34), (3.4, -1, 0.3), (9.3, -1, 0.30), (9.75, -1, 0.20), (14.6, 1, 0.27), (17.3, -1, 0.33), (17.9, -1, 0.21), (22.4, 1, 0.30), (23.0, 1, 0.19), (26.9, -1, 0.28), (30.6, -1, 0.30), (31.1, -1, 0.2)):
        x, y, h = R.at(s)
        a, d = math.radians(h), sd * (R.half(s) + 0.10)
        v, q, t = dome((x - d * math.cos(a), y - d * math.sin(a), 0.0), (r * 1.2, r, r * 0.95), rng.uniform(0, 3), (0.08, 1.0, 0.05, 2.0), 20, 7)
        col = STONES[rng.randrange(len(STONES))]
        B.add(v, q, t, mix(np.broadcast_to(col * 0.72, v.shape), col, sm(0.05, 0.22, v[:, 2])))
    obj("rp_stones", B.mesh("rp_stones", painted("rp_stone", rough=0.5, spec=0.3)))
    # the grass edge on both sides: it stands up softly out of the meadow, rolls over and goes down into the water
    prof = ((-0.10, 0.004), (-0.03, 0.10), (0.03, 0.165), (0.12, 0.205), (0.24, R.LIP), (0.42, 0.175), (0.66, 0.085), (0.95, 0.0), (1.05, -0.02))
    for sd in (-1, 1):
        sl = [s for s in ss if s < R.LENGTH + 0.2]
        low = lambda s: float((0.35 + 0.65 * sm(0, 3, s)) * (1 - 0.75 * sm(R.LENGTH - 1.4, R.LENGTH - 0.2, s)))      # noqa: E731   low under the porch
        v = _ribbon(sl, lambda s: [sd * (R.half(s) + d + 0.03 * math.sin(s * 3.3 + sd) + 0.02 * math.sin(s * 7.1)) for d, _ in prof], lambda s: [z * low(s) if z > 0 else z for _, z in prof])
        obj("rp_lip", mesh("rp_lip", v, grid_faces(len(sl), len(prof), flip=sd < 0), [], grass, None))
    if state != "running":
        return None
    nd = 9
    f = np.linspace(-1, 1, nd)
    v = _ribbon(ss, lambda s: f * (R.half(s) + 0.05), lambda s: np.full(nd, R.WATER))
    m, clock = water_material()
    me = mesh("rp_water", v, grid_faces(len(ss), nd), [], m, None)
    uv = me.uv_layers.new(name="flow")
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    fl = np.stack([np.repeat(ss, nd), np.tile(f, len(ss))], -1).astype(np.float32)
    uv.data.foreach_set("uv", fl[li].ravel())
    obj("rp_water", me, shadow=False)

    def update(t):
        clock.outputs[0].default_value = (t or 0.0)
    return update


class Rings:
    """Rain rings on the stream's own surface (none in the grass, none under the porch roof), only near the picture."""

    def __init__(self, n=34, seg=20, life=0.75, every=1.15):
        self.n, self.seg, self.life, self.every = n, seg, life, every
        f = [(i * 2 * seg + 2 * j, i * 2 * seg + 2 * ((j + 1) % seg), i * 2 * seg + 2 * ((j + 1) % seg) + 1, i * 2 * seg + 2 * j + 1) for i in range(2 * n) for j in range(seg)]
        me = mesh("rp_rings", np.zeros((2 * n * 2 * seg, 3)), f, [], white_film("rp_ring", 0.85), None)
        self.ob = obj("rp_rings", me, shadow=False)
        r = np.random.default_rng(5)
        self.phase, self.slot = r.random(n) * every, np.arange(n)

    def update(self, t, fr, on=True):
        import fxlib
        n, seg = self.n, self.seg
        co = np.zeros((2 * n, seg, 2, 3), np.float32)
        co[..., 2] = -1.0
        cam = (fr or {}).get("cam")
        if on and cam:
            tt = (t or 0.0) + self.phase
            cyc = np.floor(tt / self.every).astype(np.int64)
            age = tt - cyc * self.every
            foc, span = R.station(cam["target"][0], cam["target"][1]), 26.0
            s = foc + np.mod(fxlib._hash01(self.slot, cyc, 1) * span - foc + span / 2, span) - span / 2
            d = (fxlib._hash01(self.slot, cyc, 2) * 2 - 1) * 0.72
            an = np.arange(seg) * 2 * np.pi / seg
            for i in range(n):
                if not 0.8 < s[i] < R.LENGTH + 0.5:
                    continue
                x, y, h = R.at(s[i])
                a, w = math.radians(h), R.half(s[i])
                x, y = x - d[i] * w * math.cos(a), y - d[i] * w * math.sin(a)
                if y < R.ROOF["front"] + 0.1:
                    continue
                room = w * (1 - abs(d[i]))                       # a ring stays on the water
                for k, late in enumerate((0.0, 0.16)):           # two rings, one after the other
                    u = (age[i] - late) / self.life
                    if not 0 < u < 1:
                        continue
                    rr = min(0.06 + (0.56 - 0.18 * k) * (1 - (1 - u) ** 2), room + 0.25)
                    ww = (0.075 - 0.02 * k) * (1 - u) ** 1.1
                    for j, q in enumerate((rr - ww / 2, rr + ww / 2)):
                        co[2 * i + k, :, j, 0] = x + q * np.cos(an)
                        co[2 * i + k, :, j, 1] = y + q * np.sin(an)
                        co[2 * i + k, :, j, 2] = R.WATER + 0.009
        self.ob.data.vertices.foreach_set("co", co.ravel())
        self.ob.data.update()


# ------------------------------------------------------------------ the porch

WOOD = [lin(c) for c in ("#ecd3b0", "#e5c9a3", "#f1dcbd", "#e9cea9")]
CREAM, HONEY = lin("#fff1dc"), [lin(c) for c in ("#f4c27d", "#efb56c", "#f8cf93", "#f1bb76")]


def _plank(B, x0, x1, y0, y1, z0, z1, col, rng, e=0.035):
    """A board with softly broken edges; grain as a few darker lines of points along it (y)."""
    nx, ny = 9, 14
    fx = np.array([0, e, *np.linspace(0.16, 0.84, nx - 4) * (x1 - x0), x1 - x0 - e, x1 - x0]) + x0
    fy = np.array([0, e, *np.linspace(0.06, 0.94, ny - 4) * (y1 - y0), y1 - y0 - e, y1 - y0]) + y0
    X, Y = np.meshgrid(fx, fy, indexing="ij")
    edge = ((X <= x0 + 1e-6) | (X >= x1 - 1e-6) | (Y <= y0 + 1e-6) | (Y >= y1 - 1e-6))
    Z = np.where(edge, z1 - e, z1)
    ph, am = rng.uniform(0, 6), rng.uniform(0.3, 0.8)
    g = 0.5 + 0.5 * np.sin((X - x0) / (x1 - x0) * 11 + ph + 0.8 * np.sin(Y * 0.55 + ph))
    c = mix(np.broadcast_to(col, X.shape + (3,)), col * np.array((0.90, 0.83, 0.74)), 0.45 * am * g)
    c = mix(c, col * np.array((0.80, 0.70, 0.60)), 0.8 * edge)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    B.add(v, grid_faces(nx, ny), [], np.clip(c, 0, 1).reshape(-1, 3))
    # sides
    for xs, ys, fl in ((fx, np.full(nx, y0), 0), (fx, np.full(nx, y1), 1), (np.full(ny, x0), fy, 1), (np.full(ny, x1), fy, 0)):
        n = len(xs)
        v = np.vstack([np.stack([xs, ys, np.full(n, z1 - e)], -1), np.stack([xs, ys, np.full(n, z0)], -1)])
        q = [(i, n + i, n + i + 1, i + 1) if fl else (i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        B.add(v, q, [], col * np.array((0.86, 0.77, 0.67)))


def _post(B, x, y, z0, z1, r, col):
    th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    prof = [(r * 1.55, z0), (r * 1.55, z0 + 0.24), (r * 1.35, z0 + 0.32), (r, z0 + 0.40), (r * 0.94, (z0 + z1) / 2), (r, z1 - 0.42), (r * 1.3, z1 - 0.34), (r * 1.3, z1 - 0.12), (r * 1.5, z1)]
    v = np.vstack([np.stack([x + q * np.cos(th), y + q * np.sin(th), np.full(20, z)], -1) for q, z in prof])
    B.add(v, grid_faces(len(prof), 20, wrap=True), [], col)


def _bar(B, a, b, w, h, col, up=(0, 0, 1)):
    """A straight beam from a to b, w wide, h high, soft edges."""
    a, b, up = np.array(a, float), np.array(b, float), np.array(up, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, up)
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    e = min(w, h) * 0.16
    pr = [(-w / 2 + e, h / 2), (w / 2 - e, h / 2), (w / 2, h / 2 - e), (w / 2, -h / 2 + e), (w / 2 - e, -h / 2), (-w / 2 + e, -h / 2), (-w / 2, -h / 2 + e), (-w / 2, h / 2 - e)]
    v = np.array([p + s * x + u * y for p in (a, b) for x, y in pr])
    n = len(pr)
    q = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    caps = [(0, 7, 2, 1), (7, 6, 3, 2), (6, 5, 4, 3)]
    q += caps + [tuple(n + k for k in c[::-1]) for c in caps]
    B.add(v, q, [], col)


def porch():
    """A plain wooden porch in front of the house: boards, four round posts (two seen), a simple shingle roof."""
    rng = random.Random(31)
    x0, y0, x1, y1 = R.PORCH
    z1 = R.DECK
    flat = lambda name, B, shadow=True, m=painted("rp_wood", rough=0.72, spec=0.12): _flat(obj(name, B.mesh(name, m), shadow=shadow))      # noqa: E731
    B = Bag()
    n = 12
    for k in range(n):
        a = x0 + (x1 - x0) * k / n
        _plank(B, a + 0.02, a + (x1 - x0) / n - 0.02, y0, y1, z1 - 0.15, z1, WOOD[(k * 3 + k // 4) % 4], rng)
    _bar(B, (x0 + 0.1, y1 - 0.22, 0.10), (x1 - 0.1, y1 - 0.22, 0.10), 0.2, 0.24, WOOD[1] * 0.72)
    for x in (x0 + 0.1, x1 - 0.1):
        _bar(B, (x, y0, 0.10), (x, y1 - 0.2, 0.10), 0.2, 0.24, WOOD[1] * 0.72)
    flat("rp_deck", B)
    under = [(x0 + 0.1, y0, 0.13), (x1 - 0.1, y0, 0.13), (x1 - 0.1, y1 - 0.15, 0.13), (x0 + 0.1, y1 - 0.15, 0.13)]
    obj("rp_deck_under", mesh("rp_deck_under", under, [(0, 1, 2, 3)], [], painted("rp_wood"), np.broadcast_to(WOOD[1] * 0.42, (4, 3))), shadow=False)
    B = Bag()
    rf = R.ROOF
    roof_z = lambda y: rf["z"] + (rf["front"] - y) * rf["rise"]                            # noqa: E731
    for px, py in R.POSTS:
        _post(B, px, py, z1, roof_z(py) - 0.62, 0.25, CREAM)
        _post(B, px, y0 + 0.45, z1, roof_z(y0 + 0.45) - 0.62, 0.25, CREAM)
    fr, bk = rf["front"], rf["back"]
    _bar(B, (rf["x0"] + 0.35, R.POSTS[0][1], roof_z(R.POSTS[0][1]) - 0.43), (rf["x1"] - 0.35, R.POSTS[0][1], roof_z(R.POSTS[0][1]) - 0.43), 0.34, 0.40, CREAM * 0.97)
    for k in range(7):                                                                       # rafters
        x = rf["x0"] + 0.5 + (rf["x1"] - rf["x0"] - 1.0) * k / 6
        _bar(B, (x, fr - 0.05, roof_z(fr) - 0.16), (x, bk, roof_z(bk) - 0.16), 0.2, 0.22, CREAM * 0.94)
    flat("rp_posts", B, shadow=False)                     # (their long shadows crossed the door and the friends; rain light is soft)
    B = Bag()
    nb = 9                                                                                    # the roof's wooden inside
    for k in range(nb):
        a, b = fr - (fr - bk) * k / nb, fr - (fr - bk) * (k + 1) / nb
        _bar(B, (rf["x0"] + 0.08, (a + b) / 2, roof_z((a + b) / 2)), (rf["x1"] - 0.08, (a + b) / 2, roof_z((a + b) / 2)), abs(a - b) * 0.985, 0.10, WOOD[2] * 1.02, up=(0, rf["rise"], 1))
    for x in (rf["x0"], rf["x1"]):
        _bar(B, (x, fr + 0.03, roof_z(fr) + 0.04), (x, bk, roof_z(bk) + 0.04), 0.16, 0.34, CREAM)
    _bar(B, (rf["x0"] - 0.08, fr + 0.05, roof_z(fr) + 0.02), (rf["x1"] + 0.08, fr + 0.05, roof_z(fr) + 0.02), 0.16, 0.34, CREAM)
    flat("rp_roof", B, shadow=False)
    # shingles: rows of round-ended slabs, each row lying on the one below it
    B = Bag()
    rows, wide = 9, 0.86
    step = (fr - bk) / rows
    for r in range(rows):
        cnt = int(round((rf["x1"] - rf["x0"]) / wide))
        w = (rf["x1"] - rf["x0"]) / cnt
        for k in range(-1 if r % 2 else 0, cnt):
            cx = rf["x0"] + w * (k + 0.5 + 0.5 * (r % 2))
            a = np.linspace(0, np.pi, 9)
            hw = w * 0.485
            out = np.vstack([np.stack([hw * np.cos(a), 0.34 * np.sin(a)], -1), [(-hw, -step * 1.12), (hw, -step * 1.12)]])
            px = np.clip(cx + out[:, 0], rf["x0"], rf["x1"])
            py = fr - step * r + out[:, 1] - 0.20
            lift = 0.085 + 0.10 * (1 + (out[:, 1] - 0.34) / (step * 1.12 + 0.34))
            top = np.stack([px, py, roof_z(py) + lift], -1)
            bot = top - np.array((0, 0, 0.10))
            m = len(out)
            col = HONEY[rng.randrange(4)]
            v = np.vstack([top, bot, top.mean(0, keepdims=True) + np.array((0, 0, 0.015))])
            c = np.broadcast_to(col, v.shape).copy()
            c[m:2 * m] *= 0.72
            B.add(v, [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], [(2 * m, i, (i + 1) % m) for i in range(m)], c)
    flat("rp_shingles", B, shadow=False, m=painted("rp_shingle", rough=0.75, spec=0.1))


def _flat(ob):
    """Sharp where boards have edges, smooth on round posts."""
    me = ob.data
    try:
        me.set_sharp_from_angle(angle=math.radians(38))
    except Exception:
        pass
    return ob


class RoofDrops:
    """Single drops that let go from the roof's front edge now and then."""
    G = 30.0

    def __init__(self, n=8):
        r = np.random.default_rng(12)
        self.n = n
        u = (np.arange(n) + 0.2 + 0.6 * r.random(n)) / n                # only at the two posts: in the middle they seemed to drip on plates and faces
        self.x = np.where(u < 0.5, R.ROOF["x0"] + 0.15 + 4.0 * u, R.ROOF["x1"] - 0.15 - 4.0 * (1 - u))
        self.every, self.ph = 1.3 + 0.9 * r.random(n), r.random(n) * 2
        B = Bag()
        th = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        pr = [(0.0, -0.09), (0.055, -0.07), (0.075, -0.015), (0.055, 0.05), (0.02, 0.13), (0.0, 0.17)]
        self.v = np.vstack([np.stack([q * np.cos(th), q * np.sin(th), np.full(10, z)], -1) for q, z in pr])
        for _ in range(n):
            B.add(self.v, grid_faces(len(pr), 10, wrap=True), [], lin("#d8f1ff"))
        m = painted("rp_drop", rough=0.15, spec=0.6, glow=0.45)
        m["no_haze"] = True
        self.ob = obj("rp_roofdrops", B.mesh("rp_roofdrops", m), shadow=False)

    def update(self, t, fr=None):
        u = np.mod((t or 0.0) + self.ph, self.every)
        z0 = R.ROOF["z"] - 0.17
        hang = 0.45                                                 # it gathers first, then it falls
        z = z0 - 0.5 * self.G * np.clip(u - hang, 0, None) ** 2
        k = np.where(u < hang, np.clip(u / hang, 0.15, 1), 1.0) * (z > 0.05)
        at = np.stack([self.x, np.full(self.n, R.ROOF["front"] + 0.12), z], -1)
        cam = np.array((fr or {}).get("cam", {}).get("pos", (0, 0, 1e4)), float)
        for h in ((fr or {}).get("heads") or {}).values():              # no drop in front of a face: it would look like a tear
            c = np.array(h[:3], float) - (0, 0, 1.0)
            d = (at - cam) / np.linalg.norm(at - cam, axis=1, keepdims=True)
            far = d @ (c - cam)
            k = k * np.where(far > np.linalg.norm(at - cam, axis=1) - 1, sm(1.5, 1.9, np.linalg.norm(c - cam - d * far[:, None], axis=1)), 1)
        v = self.v[None] * k[:, None, None] + at[:, None]
        self.ob.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.ob.data.update()
