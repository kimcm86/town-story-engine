"""Kids-animation style, cast 3 (2026-12-20): sculpted 3D characters ("kids3d").

    /opt/blender/blender-gl -b --python tools/kids_3d.py -- [moko lolo mellow nubi | cast 4 names]

Why: cast 2 (tools/kids_cast2.py) stacked ellipsoids, so every joint showed a ball seam and the face was a
flat decal. Here each character is ONE continuous surface:

  * the body is a signed-distance field (ellipsoids and tapered capsules joined with a smooth union, so
    shapes melt into each other like clay), turned into a quad mesh (surface nets) and snapped back onto
    the field;
  * skin weights come from which shape a point belongs to, smoothed over the surface; bones match the six
    R6 joints, so every existing verb/camera/check keeps working;
  * the mouth is a real cavity with a tongue; shape keys close it, widen it, smile, frown, "o";
  * eyes are real spheres with a painted iris/pupil/highlights texture, upper and lower eyelid shells that
    rotate to blink, and eyebrow shapes;
  * colours are painted per vertex from the shapes (belly, muzzle, paw pads...); the fur/skin material adds
    fuzz rim light, sheen and a fine bump;
  * clothes are the same field pushed outwards and cut by a region, so they deform with the body.

Output per character: assets/avatars_classic/<name>/character.blend + avatar.json ("style": "kids3d").
Loaded by blender/kids3d.py (called from blender/rbx_import.import_avatar).
All four designs are original; names/looks were cleared earlier (studio/reviews/character-cast2.md).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("K3D_OUT") or os.path.join(ROOT, "assets", "avatars_classic")      # K3D_OUT: build elsewhere
SPECS = os.path.join(os.environ["K3D_OUT"], "_specs") if os.environ.get("K3D_OUT") else os.path.join(ROOT, "avatars_classic")
VOX = float(os.environ.get("K3D_VOX", 0.021))        # grid size in studs (smaller = finer, slower)
BIG = 1e3

# R6 joint pivots in root space (root at the feet, +Y forward, +Z up): same as cast 1/2
PIVOT = {"Torso": (0, 0, 3.0), "Head": (0, 0, 2.55), "Left Arm": (-0.68, 0, 2.2), "Right Arm": (0.68, 0, 2.2),
         "Left Leg": (-0.42, 0, 0.8), "Right Leg": (0.42, 0, 0.8)}
PARTS = list(PIVOT)

# ---- the body frame (2026-12-23): per friend. PIVOT and FRAME0 are the shared frame every friend had; BODY (further
# down, next to the friends) holds each friend's own numbers. FR is the frame of the friend being built: {} means
# the shared frame, and then every helper below returns exactly the old shapes and pivots.
FRAME0 = dict(sh_x=0.68, sh_z=2.2, hip_x=0.42, hip_z=0.8, head_z=2.55, top_z=3.0)
FR = {}


def set_frame(name):
    """Make name's body frame the current one and return its joint pivots (written to avatar.json).
    K3D_BODY=1 turns the per-friend bodies on (step 1: grey bodies only; clothes, paints and motion are step 2)."""
    global FR
    FR = BODY.get(name, {}) if os.environ.get("K3D_BODY") else {}
    return pivots()


def fv(key):
    return FR.get(key, FRAME0[key])


def pivots():
    if not FR:
        return PIVOT
    return {"Torso": (0, 0, fv("top_z")), "Head": (0, 0, fv("head_z")),
            "Left Arm": (-fv("sh_x"), 0, fv("sh_z")), "Right Arm": (fv("sh_x"), 0, fv("sh_z")),
            "Left Leg": (-fv("hip_x"), 0, fv("hip_z")), "Right Leg": (fv("hip_x"), 0, fv("hip_z"))}


def bp(p):
    """A point given in the shared body (tail root, back plate, later clothes) -> the same place on this friend's
    body: heights follow ground / hip / shoulder / neck, x and y follow the torso width and depth ("map")."""
    if not FR:
        return p
    m = FR.get("map", {})
    x, y, z = (float(v) for v in p)
    zs_, zn_ = [0.0, FRAME0["hip_z"], FRAME0["sh_z"], FRAME0["head_z"]], [0.0, fv("hip_z"), fv("sh_z"), fv("head_z")]
    z2 = float(np.interp(z, zs_, zn_)) if z <= zs_[-1] else z - zs_[-1] + zn_[-1]
    return (x * m.get("wx", 1.0), y * m.get("wy", 1.0) + m.get("y0", 0.0), z2)


def body_z(z):
    """A height of the shared body on this friend's body."""
    return bp((0.0, 0.0, z))[2]


def bp_inv(P):
    """bp() backwards for an array of points: a place on this friend's body -> the same place on the shared body."""
    m = FR.get("map", {})
    zs_, zn_ = [0.0, FRAME0["hip_z"], FRAME0["sh_z"], FRAME0["head_z"]], [0.0, fv("hip_z"), fv("sh_z"), fv("head_z")]
    z = np.where(P[:, 2] <= zn_[-1], np.interp(P[:, 2], zn_, zs_), P[:, 2] - zn_[-1] + zs_[-1])
    return np.stack([P[:, 0] / m.get("wx", 1.0), (P[:, 1] - m.get("y0", 0.0)) / m.get("wy", 1.0), z], 1)


def fit_shape(q):
    """A cloth shape, cut or paint drawn for the shared body -> the same on this friend's body (through bp()).
    The shape is read at the shared place of each point: its outline lands right, its distances stretch a little.
    Shapes of the head and the arms, and shapes marked q.own = True (already placed for this body), stay."""
    if not FR or getattr(q, "own", False) or q.part == "Head" or q.part.endswith("Arm"):
        return q
    q.fn = (lambda p, f0=q.fn: f0(bp_inv(p)))
    cr = np.array([bp((x_, y_, z_)) for x_ in (q.lo[0], q.hi[0]) for y_ in (q.lo[1], q.hi[1]) for z_ in (q.lo[2], q.hi[2])])
    q.lo, q.hi = cr.min(0), cr.max(0)
    q.own = True
    return q


def fit_clothes(spec):
    """Clothes, body paints and buttons of a design drawn on the shared body -> this friend's own body."""
    if not FR:
        return
    for q in spec.get("paints", []):
        fit_shape(q)
    for g_ in spec.get("garments", []):
        for k_ in ("extra", "extra_after", "region", "paints"):
            for q in g_.get(k_, []):
                fit_shape(q)
        if g_.get("box") and not g_.get("box_own"):
            cr = np.array([bp(c_) for c_ in g_["box"]])
            g_["box"], g_["box_own"] = (cr.min(0) - 0.1, cr.max(0) + 0.1), True
    for it in spec.get("rigid", []):
        if it.get("part", "Head") == "Torso" and not it.get("own"):
            it["pos"], it["own"] = bp(it["pos"]), True


def torso_of(default):
    """The torso shapes: this friend's own (FR["torso"]: centre, radii, blend) or the given shared ones."""
    if not FR.get("torso"):
        return default
    return [ell(c, r, part="Torso", k=k, tag="torso") for (c, r, k) in FR["torso"]]


def grow_head(spec):
    """Big-head proportions: everything that belongs to the head grows about the neck (HO), then moves with this
    friend's neck height (FR["head"]: scale on top of the design's own, shift). Returns (hs, HO, SH)."""
    hd_ = FR.get("head", {})
    hs, HO = spec.get("head_scale", 1.26) * hd_.get("scale", 1.0), np.array([0, 0, 2.62])
    SH = np.array(hd_.get("shift", (0.0, 0.0, 0.0)), float)
    qs = list(spec["prims"]) + list(spec.get("paints", []))
    for g_ in spec.get("garments", []):           # head wear (cast 4): garment shapes marked part="Head" grow with it
        qs += [q for k_ in ("extra", "extra_after", "region", "paints") for q in g_.get(k_, [])]
    for q in qs:
        if q.part == "Head":
            q.fn = (lambda p, f0=q.fn: hs * f0((p - SH - HO) / hs + HO))
            q.lo, q.hi = HO + (q.lo - HO) * hs + SH, HO + (q.hi - HO) * hs + SH
    return hs, HO, SH


def lin(h):
    """'#rrggbb' -> linear RGB (numpy)."""
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def side(sx):
    return "Right" if sx > 0 else "Left"


# ------------------------------------------------------------------ signed-distance shapes

class Prim:
    def __init__(self, fn, lo, hi, part="Torso", col=None, k=0.1, op="add", tag="", edge=0.03, alpha=1.0):
        self.fn, self.lo, self.hi = fn, np.array(lo, float), np.array(hi, float)
        self.part, self.col, self.k, self.op, self.tag = part, (lin(col) if isinstance(col, str) else col), k, op, tag
        self.edge, self.alpha = edge, alpha


def rotm(deg):
    return np.array(Euler([math.radians(a) for a in deg], "XYZ").to_matrix())


def ell(c, r, rot=(0, 0, 0), **kw):
    """Ellipsoid: centre, radii, euler degrees."""
    c, r, R = np.array(c, float), np.array(r, float), rotm(rot)

    def fn(p):
        q = (p - c) @ R
        k0 = np.linalg.norm(q / r, axis=1)
        k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-6, -r.min(), k0 * (k0 - 1.0) / np.maximum(k1, 1e-6))
    ext = np.abs(R) @ r
    return Prim(fn, c - ext, c + ext, **kw)


def cone(a, b, r1, r2, flat=None, **kw):
    """Round cone (tapered capsule) from a (radius r1) to b (radius r2). flat=(sx, sy, sz): squash about a."""
    a, b = np.array(a, float), np.array(b, float)
    s = np.array(flat if flat else (1, 1, 1), float)
    bb = a + (b - a) / s
    ba = bb - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2

    def fn(p):
        pa = (p - a) / s
        y = pa @ ba
        z = y - l2
        x2 = ((pa * l2 - np.outer(y, ba)) ** 2).sum(1)
        y2, z2 = y * y * l2, z * z * l2
        k = np.sign(rr) * rr * rr * x2
        d = (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1
        d = np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, d)
        d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2, d)
        return d * s.min()
    rm = max(r1, r2) * s.max()
    return Prim(fn, np.minimum(a, b) - rm, np.maximum(a, b) + rm, **kw)


def torus(c, R, r, rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    """Torus in the local x-y plane: major radius R, tube radius r."""
    c, M, s = np.array(c, float), rotm(rot), np.array(scale, float)

    def fn(p):
        q = ((p - c) @ M) / s
        return (np.hypot(np.hypot(q[:, 0], q[:, 1]) - R, q[:, 2]) - r) * s.min()
    e = (R + r) * s.max()
    return Prim(fn, c - e, c + e, **kw)


def box(c, half, r=0.05, rot=(0, 0, 0), **kw):
    """Rounded box: centre, half sizes, corner radius."""
    c, hs, R = np.array(c, float), np.array(half, float), rotm(rot)

    def fn(p):
        q = np.abs((p - c) @ R) - (hs - r)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    ext = np.abs(R) @ hs
    return Prim(fn, c - ext, c + ext, **kw)


def union(*ps, k=0.03, **kw):
    """Several shapes as one (for garment regions)."""
    def fn(p):
        d = ps[0].fn(p)
        for q in ps[1:]:
            d = smin(d, q.fn(p), k)
        return d
    return Prim(fn, np.min([q.lo for q in ps], 0), np.max([q.hi for q in ps], 0), **kw)


def leaf(pts, sx=1, width=((0, 0.14), (0.68, 0.33)), thick=(0.085, 0.05), phi=(10, 32), cup=0.1, lip=0.3,
         lip_at=0.35, n=90, m=13, shift=0.0, inset=0.0, grow=1.0, t_from=0.0, u_from=-1.0, wrap=0.0, name=None,
         **kw):
    """A thin soft flap (floppy ear): a sheet swept along a curve through pts (root -> tip).

    width: half width at the root, then (t, half width) of the widest place; the tip is a round end.
    thick: half thickness at the root and along the flap.  phi: how far the outer face turns to the front
    (degrees, root and flap).  cup: the edges bend toward the head; lip: the front edge curls outward again
    (both in half widths).  shift/inset/grow/t_from/u_from/wrap make the paint twin (the lighter inner side:
    pushed toward the head, kept off the rim, from u_from across the width, wrapped round the front edge).
    name: the flap gets its own vertex group and bone of that name (see build)."""
    P = np.array(pts, float)
    # Catmull-Rom through the points, resampled evenly along its length
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    fine = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for u in np.linspace(0, 1, 24, endpoint=False):
            fine.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    fine = np.array(fine + [P[-1]])
    seg = np.linalg.norm(np.diff(fine, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    length = float(s[-1])
    tt = np.linspace(0, 1, n + 1)
    C = np.stack([np.interp(tt * length, s, fine[:, i]) for i in range(3)], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    w0, (tw, w1) = width[0][1], width[1]
    wv = np.where(tt < tw, w0 + (w1 - w0) * smoothstep(0.0, tw, tt),
                  w1 * np.sqrt(np.maximum(1 - ((tt - tw) / (1 - tw)) ** 2, 0.0)))
    th = thick[1] + (thick[0] - thick[1]) * (1 - smoothstep(0.0, 0.4, tt))
    ph = np.radians(phi[0] + (phi[1] - phi[0]) * smoothstep(0.1, 0.5, tt))
    Wd = np.stack([-sx * np.sin(ph), np.cos(ph), np.zeros_like(ph)], 1)
    Wd -= (Wd * T).sum(1, keepdims=True) * T
    Wd /= np.linalg.norm(Wd, axis=1, keepdims=True)
    Nn = sx * np.cross(T, Wd)
    soft = smoothstep(0.08, 0.4, tt)                    # the root is a plain strap: cup and lip grow in below it
    us = np.linspace(-1, 1, m)
    A, B, R, TS = [], [], [], []
    for i in range(n + 1):
        if tt[i] < t_from:
            continue
        r_ = th[i] * grow
        half = max(wv[i] - th[i] - inset, 0.0)
        if wv[i] <= inset + 0.02 and inset > 0:
            continue
        bend = (-cup * us ** 2 + lip * np.maximum((us - lip_at) / (1 - lip_at), 0) ** 2) * soft[i] * wv[i]
        uu = us if u_from <= -1 else u_from + (us + 1) * 0.5 * (1 - u_from)
        if u_from > -1:
            bend = (-cup * uu ** 2 + lip * np.maximum((uu - lip_at) / (1 - lip_at), 0) ** 2) * soft[i] * wv[i]
        off = uu * half + (uu > 0.99) * (inset + wrap * th[i]) * soft[i]
        rib = C[i] + np.outer(off, Wd[i]) + np.outer(bend - shift * th[i], Nn[i])
        A += list(rib[:-1])
        B += list(rib[1:])
        R += [r_] * (m - 1)
        TS += [tt[i]] * (m - 1)
    A, B, R, TS = np.array(A), np.array(B), np.array(R), np.array(TS)
    BA = B - A
    L2 = np.maximum((BA * BA).sum(1), 1e-12)
    lo, hi = np.minimum(A, B).min(0) - R.max(), np.maximum(A, B).max(0) + R.max()
    MARG = 0.4

    def both(p):
        d = np.empty(len(p))
        t = np.zeros(len(p))
        q = np.maximum(np.maximum(lo - p, p - hi), 0.0)
        far = np.linalg.norm(q, axis=1)
        near = far < MARG
        d[~near] = far[~near]
        idx = np.nonzero(near)[0]
        for j in range(0, len(idx), 6000):
            ii = idx[j:j + 6000]
            pa = p[ii][:, None, :] - A[None]
            h = np.clip((pa * BA[None]).sum(2) / L2[None], 0, 1)
            dd = np.linalg.norm(pa - h[:, :, None] * BA[None], axis=2) - R[None]
            k_ = dd.argmin(1)
            d[ii] = dd[np.arange(len(ii)), k_]
            t[ii] = TS[k_]
        return d, t
    q = Prim(lambda p: both(p)[0], lo, hi, **kw)
    if name:
        q.flap = dict(name=name, tfn=lambda p: both(p)[1], pivot=C[0].copy(), spine=C.copy(), length=length)
    return q


def tube(pts, radii, n=64, name=None, t0=0.2, **kw):
    """A round tapering tube along a curve through pts (a tail): radii = (root, tip) or one per point."""
    P = np.array(pts, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    fine = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for u in np.linspace(0, 1, 24, endpoint=False):
            fine.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    fine = np.array(fine + [P[-1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    tt = np.linspace(0, 1, n + 1)
    C = np.stack([np.interp(tt * s[-1], s, fine[:, i]) for i in range(3)], 1)
    rr = np.interp(tt, np.linspace(0, 1, len(radii)), radii)
    A, B, R, TS = C[:-1], C[1:], 0.5 * (rr[:-1] + rr[1:]), 0.5 * (tt[:-1] + tt[1:])
    BA = B - A
    L2 = np.maximum((BA * BA).sum(1), 1e-12)
    lo, hi = C.min(0) - rr.max(), C.max(0) + rr.max()

    def both(p):
        d = np.empty(len(p))
        t = np.zeros(len(p))
        far = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0.0), axis=1)
        near = far < 0.4
        d[~near] = far[~near]
        idx = np.nonzero(near)[0]
        for j in range(0, len(idx), 20000):
            ii = idx[j:j + 20000]
            pa = p[ii][:, None, :] - A[None]
            h = np.clip((pa * BA[None]).sum(2) / L2[None], 0, 1)
            dd = np.linalg.norm(pa - h[:, :, None] * BA[None], axis=2) - R[None]
            k_ = dd.argmin(1)
            d[ii] = dd[np.arange(len(ii)), k_]
            t[ii] = TS[k_]
        return d, t
    q = Prim(lambda p: both(p)[0], lo, hi, **kw)
    if name:
        q.flap = dict(name=name, tfn=lambda p: both(p)[1], spine=C.copy(), t0=t0)
    return q


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def field(prims, p, upto=None):
    """Distance of points p (n,3) to the union of prims (in order; 'sub' prims carve)."""
    d = np.full(len(p), BIG)
    for q in prims[:upto]:
        if q.op == "add":
            d = smin(d, q.fn(p), q.k)
        elif q.op == "sub":
            d = smax(d, -q.fn(p), q.k)
    return d


def chunked(f, p, n=300000):
    return np.concatenate([f(p[i:i + n]) for i in range(0, len(p), n)]) if len(p) else np.zeros(0)


def grid_field(prims, lo, hi, h):
    """The field on a regular grid (symmetric in x); each shape is only evaluated near its own box."""
    nx = int(math.ceil(max(abs(lo[0]), abs(hi[0])) / h)) + 3
    xs = np.arange(-nx, nx + 1) * h
    ys = np.arange(math.floor(lo[1] / h) - 3, math.ceil(hi[1] / h) + 4) * h
    zs = np.arange(math.floor(lo[2] / h) - 3, math.ceil(hi[2] / h) + 4) * h
    D = np.full((len(xs), len(ys), len(zs)), BIG)
    for q in prims:
        if q.op not in ("add", "sub"):
            continue
        m = q.k + 4 * h
        sl = tuple(slice(max(0, np.searchsorted(ax, q.lo[i] - m) - 1), np.searchsorted(ax, q.hi[i] + m) + 1)
                   for i, ax in enumerate((xs, ys, zs)))
        gx, gy, gz = np.meshgrid(xs[sl[0]], ys[sl[1]], zs[sl[2]], indexing="ij")
        pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
        d = chunked(q.fn, pts).reshape(gx.shape)
        D[sl] = smin(D[sl], d, q.k) if q.op == "add" else smax(D[sl], -d, q.k)
    return D, xs, ys, zs


def grid_fn(f, lo, hi, h):
    """Any point function f on a regular grid."""
    nx = int(math.ceil(max(abs(lo[0]), abs(hi[0])) / h)) + 3
    xs = np.arange(-nx, nx + 1) * h
    ys = np.arange(math.floor(lo[1] / h) - 3, math.ceil(hi[1] / h) + 4) * h
    zs = np.arange(math.floor(lo[2] / h) - 3, math.ceil(hi[2] / h) + 4) * h
    gx, gy, gz = np.meshgrid(xs, ys, zs, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
    return chunked(f, pts).reshape(gx.shape), xs, ys, zs


def surface_nets(D, xs, ys, zs):
    """Quad mesh of the zero level: one vertex per cell the surface crosses, one quad per crossed grid edge."""
    ax = (xs, ys, zs)
    shp = np.array(D.shape) - 1
    ncell = int(shp.prod())
    acc = np.zeros((ncell, 3))
    cnt = np.zeros(ncell)
    quads = []

    def cid(c):
        return (c[:, 0] * shp[1] + c[:, 1]) * shp[2] + c[:, 2]
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[a], s1[a] = slice(0, -1), slice(1, None)
        A, B = D[tuple(s0)], D[tuple(s1)]
        cross = (A < 0) != (B < 0)
        idx = np.argwhere(cross)
        va, vb = A[cross], B[cross]
        t = va / (va - vb)
        pos = np.stack([ax[i][idx[:, i]] for i in range(3)], 1)
        pos[:, a] += t * (ax[a][idx[:, a] + 1] - ax[a][idx[:, a]])
        cells = []
        for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = idx.copy()
            c[:, u] += du
            c[:, v] += dv
            assert (c >= 0).all() and (c < shp).all(), "surface touches the grid edge"
            ci = cid(c)
            np.add.at(acc, ci, pos)
            np.add.at(cnt, ci, 1)
            cells.append(ci)
        q = np.stack(cells, 1)
        flip = va < 0
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    used = np.nonzero(cnt)[0]
    remap = np.full(ncell, -1)
    remap[used] = np.arange(len(used))
    return acc[used] / cnt[used, None], remap[quads]


def grad(f, p, e=2e-3):
    g = np.zeros_like(p)
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        g[:, i] = (f(p + d) - f(p - d)) / (2 * e)
    return g


def snap(f, p, iters=3):
    """Newton steps onto the zero level of f."""
    for _ in range(iters):
        g = grad(f, p)
        p = p - (f(p) / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
    return p


def edges_of(quads):
    e = np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]])
    e.sort(1)
    return np.unique(e, axis=0)


def nb_mean(vals, edges, n):
    acc = np.zeros_like(vals)
    cnt = np.zeros(n)
    for a, b in ((0, 1), (1, 0)):
        np.add.at(acc, edges[:, a], vals[edges[:, b]])
        np.add.at(cnt, edges[:, a], 1)
    return acc / np.maximum(cnt, 1)[:, None]


def mesh_of(f, D, xs, ys, zs, relax=3):
    V, Q = surface_nets(D, xs, ys, zs)
    E = edges_of(Q)
    V = snap(f, V)
    for _ in range(relax):                       # even out the quads, then back onto the surface
        V = snap(f, 0.5 * V + 0.5 * nb_mean(V, E, len(V)), 2)
    return V, Q, E


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ Blender helpers

def new_obj(name, V, Q, col, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], Q.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def fix_normals(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def set_attr(ob, V, C):
    me = ob.data
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).ravel())
    r = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    r.data.foreach_set("vector", np.asarray(V, float).ravel())


def set_weights(ob, W, names=None):
    for j, pn in enumerate(names or PARTS):
        vg = ob.vertex_groups.new(name=pn)
        for i in np.nonzero(W[:, j] > 0.004)[0]:
            vg.add([int(i)], float(W[i, j]), "REPLACE")


def uv_sphere(nu=40, nv=20):
    V, Q = [], []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            V.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    for j in range(nv):
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            Q.append((a, a + nu, b + nu, b))
    return np.array(V), np.array(Q)


def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return m, nt, b


def _set(b, **kw):
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            b.inputs[k].default_value = v


def _math(nt, op, a, b=None, clamp=False):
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


def _mix(nt, fac, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type, n.blend_type = "RGBA", blend
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        elif isinstance(v, (tuple, list)):
            n.inputs[i].default_value = tuple(v)
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[2]


def mat_surface(name, kind="fur", color=None):
    """fur: velvet fuzz (rim light + sheen + fine grain).  skin: smooth, soft, a little waxy.
    cloth/knit: fabric with a weave or rib bump.  color None = the mesh's painted 'Col' attribute."""
    m, nt, b = _nodes(name)
    if color is None:
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Col"
        base = a.outputs["Color"]
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = tuple(lin(color)) + (1,)
        base = rgb.outputs[0]
    rest = nt.nodes.new("ShaderNodeAttribute")
    rest.attribute_name = "rest"
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    noise = nt.nodes.new("ShaderNodeTexNoise")
    nt.links.new(rest.outputs["Vector"], noise.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    p = dict(fur=(0.5, 0.30, 140.0, 0.22, 0.012), skin=(0.22, 0.16, 60.0, 0.05, 0.006),
             cloth=(0.35, 0.2, 260.0, 0.35, 0.01), knit=(0.35, 0.22, 30.0, 0.3, 0.012),
             spine=(0.25, 0.07, 90.0, 0.12, 0.008))[kind]        # spine (cast 4): matte, almost no fuzz rim
    rim_tint, rim_amt, nscale, bstr, bdist = p
    noise.inputs["Scale"].default_value = nscale
    noise.inputs["Detail"].default_value = 3.0
    height = noise.outputs[0]
    if kind == "knit":                       # ribs: slanted waves along the garment
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 7.0
        wave.inputs["Distortion"].default_value = 1.2
        wave.inputs["Detail"].default_value = 1.0
        nt.links.new(rest.outputs["Vector"], wave.inputs["Vector"])
        height = wave.outputs[0]
    elif kind == "cloth":
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 70.0
        nt.links.new(rest.outputs["Vector"], vor.inputs["Vector"])
        height = vor.outputs["Distance"]
    bump.inputs["Strength"].default_value = bstr
    bump.inputs["Distance"].default_value = bdist
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    # soft colour variation + lighter fuzz toward the silhouette
    var = _math(nt, "MULTIPLY_ADD", noise.outputs[0], 0.14)
    var.node.inputs[2].default_value = 0.93
    c1 = _mix(nt, 1.0, base, var, "MULTIPLY")
    light = _mix(nt, rim_tint, c1, (1, 1, 1, 1))
    f = _math(nt, "MULTIPLY", _math(nt, "POWER", lw.outputs["Facing"], 1.6), rim_amt * 2.2, clamp=True)
    c2 = _mix(nt, f, c1, light)
    nt.links.new(c2, b.inputs["Base Color"])
    if kind == "fur":
        _set(b, Roughness=0.78, Sheen_Weight=0.9, Sheen_Roughness=0.45, Subsurface_Weight=0.12,
             Subsurface_Scale=0.08, Specular_IOR_Level=0.25)
    elif kind == "skin":
        _set(b, Roughness=0.42, Sheen_Weight=0.35, Sheen_Roughness=0.3, Subsurface_Weight=0.25,
             Subsurface_Scale=0.1, Coat_Weight=0.15, Coat_Roughness=0.3, Specular_IOR_Level=0.4)
    elif kind == "spine":
        _set(b, Roughness=0.62, Sheen_Weight=0.12, Sheen_Roughness=0.5, Specular_IOR_Level=0.3)
    else:
        _set(b, Roughness=0.85, Sheen_Weight=0.7, Sheen_Roughness=0.5, Specular_IOR_Level=0.2)
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.35)
    return m


def mat_gloss(name, color, rough=0.12):
    m, nt, b = _nodes(name)
    b.inputs["Base Color"].default_value = tuple(lin(color)) + (1,)
    _set(b, Roughness=rough, Coat_Weight=0.6, Coat_Roughness=0.08)
    return m


def eye_image(name, iris, RI=0.66, size=512):
    """Front view of the eyeball: white, iris with a dark rim and a bright lower glow, pupil; alpha = highlights."""
    c = lin(iris)
    v, u = np.mgrid[0:size, 0:size]
    u = (u + 0.5) / size * 2 - 1
    v = (v + 0.5) / size * 2 - 1                  # row 0 = bottom
    rho = np.hypot(u, v)
    k_ = RI / 0.66                                # the iris is smaller on a bigger, deeper eyeball
    RP = 0.36 * k_
    img = np.empty((size, size, 4))
    img[..., :3] = np.array([0.93, 0.93, 0.95]) * (1 - 0.25 * smoothstep(0.1, 1.0, v))[..., None]   # lid shadow
    t = rho / RI
    ang = np.arctan2(v, u)
    streak = 0.06 * np.sin(ang * 46) + 0.04 * np.sin(ang * 97 + 1.3)
    glow = smoothstep(0.75, -0.9, v / RI)         # brighter toward the bottom
    ir = c[None, None] * (0.28 + 1.25 * glow + streak * smoothstep(0.45, 0.9, t))[..., None] + 0.10 * (glow ** 3)[..., None]
    ir *= (1 - 0.72 * smoothstep(0.80, 1.0, t))[..., None]                 # dark limbal ring
    ir = ir * (1 - 0.55 * smoothstep(-0.1, 0.9, v / RI))[..., None]        # top in the lid's shadow
    m_iris = 1 - smoothstep(RI - 0.015, RI + 0.015, rho)
    img[..., :3] = img[..., :3] * (1 - m_iris[..., None]) + ir * m_iris[..., None]
    m_pup = 1 - smoothstep(RP - 0.02, RP + 0.02, rho)
    img[..., :3] = img[..., :3] * (1 - m_pup[..., None]) + c * 0.03 * m_pup[..., None]
    uu, vv = u / k_, v / k_
    hl = 1 - smoothstep(0.17, 0.2, np.hypot(uu + 0.24, vv - 0.27))         # big window highlight
    hl = np.maximum(hl, 1 - smoothstep(0.065, 0.085, np.hypot(uu - 0.22, vv + 0.25)))
    hl = np.maximum(hl, 0.55 * (1 - smoothstep(0.03, 0.045, np.hypot(uu - 0.33, vv + 0.12))))
    img[..., 3] = hl
    im = bpy.data.images.new(name, size, size, alpha=True)
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(img.astype(np.float32).ravel())
    im.pack()
    return im


def mat_eye(name, iris, RI=0.66):
    m, nt, b = _nodes(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = eye_image(name, iris, RI)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    em = _mix(nt, tex.outputs["Alpha"], _mix(nt, 0.55, tex.outputs["Color"], (0, 0, 0, 1)), (1, 1, 1, 1))
    nt.links.new(em, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    _set(b, Roughness=0.06, Coat_Weight=1.0, Coat_Roughness=0.03, Specular_IOR_Level=0.6)
    return m


def frame_from_normal(n):
    """Rotation matrix whose +Y is n and whose +X stays horizontal."""
    n = Vector(n).normalized()
    x = Vector((0, 0, 1)).cross(n) * -1
    x = Vector((n.y, -n.x, 0)) if x.length < 1e-4 else x
    x.normalize()
    z = x.cross(n)
    return Matrix((x, n, z)).transposed()


def frame_np(n):
    """frame_from_normal() without Blender: columns = x (horizontal), n, z."""
    n = np.array(n, float) / np.linalg.norm(n)
    x = -np.cross([0, 0, 1.0], n)
    if np.linalg.norm(x) < 1e-4:
        x = np.array([n[1], -n[0], 0.0])
    x /= np.linalg.norm(x)
    return np.stack([x, n, np.cross(x, n)], 1)


def eye_cover(head_f, eyes, eframes, r, eflat, iris_frac=0.58, gaze=0.3, reach=1.2):
    """Is any of the iris behind fur? For each eye: points over the iris disc on the front of the lens, and from
    each a ray to the camera of the front view, of the three-quarter view from the eye's own side (38 degrees; from
    the other side a muzzle may hide the far eye, as it should) and along the lens axis. A point counts as covered when the head (head_f = the head's field
    with the sockets cut, negative inside) lies on one of its rays. Returns {sx: (covered, points)}.
    Found on mellow 2026-12-23: the bridge of the muzzle stood in front of the inner third of both irises."""
    out = {}
    rr, th = np.meshgrid(np.linspace(0.08, 1.0, 9) * iris_frac, np.linspace(0, 2 * np.pi, 24, endpoint=False))
    u = np.stack([(rr * np.cos(th)).ravel(), np.zeros(rr.size), (rr * np.sin(th)).ravel()], 1)
    u[:, 1] = np.sqrt(np.maximum(0.0, 1 - u[:, 0] ** 2 - u[:, 2] ** 2))
    ts = np.linspace(0.02, reach, 60)
    for sx in (-1, 1):
        Lf = np.array(eframes[sx], float)[:3, :3]
        Rt = Lf.T                                  # the eyeball turns from the lens frame toward straight ahead
        ang = math.acos(max(-1.0, min(1.0, (np.trace(Rt) - 1) / 2)))
        Rg = np.eye(3)
        if ang > 1e-6:
            ax = np.array([Rt[2, 1] - Rt[1, 2], Rt[0, 2] - Rt[2, 0], Rt[1, 0] - Rt[0, 1]]) / (2 * math.sin(ang))
            Kx = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            Rg = np.eye(3) + math.sin(gaze * ang) * Kx + (1 - math.cos(gaze * ang)) * Kx @ Kx
        pl = (u @ Rg.T) * np.array([r, r * eflat, r])
        P = np.array(eyes[sx], float) + pl @ Lf.T
        bad = np.zeros(len(P), bool)
        s38, c38 = math.sin(math.radians(38)), math.cos(math.radians(38))
        for d in ((0, 1.0, 0), (sx * s38, c38, 0), Lf[:, 1]):
            d = np.array(d, float)
            Q = P[:, None, :] + ts[None, :, None] * d
            bad |= (head_f(Q.reshape(-1, 3)).reshape(len(P), len(ts)) < -0.004).any(1)
        out[sx] = (int(bad.sum()), len(P))
    return out


# ------------------------------------------------------------------ character assembly

RIM = None            # set by build(): see rim_kind


def rim_kind(name):
    """How the socket ring and the lower lid of this friend are made: the friend's own BODY["rim"], or K3D_RIM.
    K3D_RIM=under (every friend of this build) or K3D_RIM=bomi:under,tali:under (2026-12-29, CEO: "it looks like fat
    under the eyes"): BELOW the eye the ring lies nearly flush on the cheek and dives in at its end (the "wide"
    shape) and the lower lid is lit like the flat face, so no fold or pouch shows; beside and above the eye the ring
    is the first, proud one, point for point. Eyeball, lids' shape and place, lash and blink are not touched."""
    v = os.environ.get("K3D_RIM", "")
    if v and ":" not in v:
        return v
    return dict(x.split(":") for x in v.split(",") if x).get(name, FR.get("rim"))


def build(name):
    global RIM
    PIV = set_frame(name)
    RIM = rim_kind(name)
    spec = CAST[name]()
    if os.environ.get("K3D_NAKED"):               # the bare body: no clothes, no buttons (body studies)
        spec["garments"] = []
        spec["rigid"] = [it for it in spec.get("rigid", []) if it.get("part", "Head") == "Head"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("K3D")
    bpy.context.scene.collection.children.link(col)
    prims = list(spec["prims"])
    fit_clothes(spec)
    hs, HO, SH = grow_head(spec)
    # Arms baked SPREAD (2026-12-23, FR["limbs"]["spread"] in degrees): a wide belly and a hanging arm melt into one
    # skin (a web from wrist to thigh when the arm goes up), and a groove carved round the arm shows as a line and a
    # pit. So the body is meshed with the arms turned out about the shoulder, where arm and flank are far apart, and
    # the finished points are turned back down by their own arm weight (un_spread below). At rest the arm lies
    # against, or a little inside, the flank as a separate skin; raised, it comes away clean.
    SPREAD = {}
    if FR.get("limbs", {}).get("spread"):
        for sx_ in (-1, 1):
            an_ = math.radians(-sx_ * FR["limbs"]["spread"])
            Rs = np.array([[math.cos(an_), 0, math.sin(an_)], [0, 1, 0], [-math.sin(an_), 0, math.cos(an_)]])
            cs_ = np.array(PIV[side(sx_) + " Arm"], float)
            SPREAD[side(sx_) + " Arm"] = (cs_, Rs)
            qs_ = list(prims) + list(spec.get("paints", []))
            for g_ in spec.get("garments", []):
                qs_ += [q for k_ in ("extra", "extra_after", "region", "paints") for q in g_.get(k_, [])]
            for q in qs_:
                if q.part == side(sx_) + " Arm":
                    q.fn = (lambda p, f0=q.fn, c=cs_, R=Rs: f0((p - c) @ R + c))
                    cr = np.array([[x_, y_, z_] for x_ in (q.lo[0], q.hi[0]) for y_ in (q.lo[1], q.hi[1])
                                   for z_ in (q.lo[2], q.hi[2])])
                    cr = (cr - cs_) @ Rs.T + cs_
                    q.lo, q.hi = cr.min(0), cr.max(0)
                    if getattr(q, "axis", None) is not None:
                        q.axis = tuple((np.array(a_, float) - cs_) @ Rs.T + cs_ for a_ in q.axis[:2]) + (q.axis[2],)

    def un_spread(Pt, Wm):
        """Points meshed with the arms spread -> the rest pose (arms down), by each point's arm weight."""
        Pt = Pt.copy()
        for pn_, (c_, R_) in SPREAD.items():
            w_ = Wm[:, PARTS.index(pn_)][:, None]
            Pt += w_ * (((Pt - c_) @ R_ + c_) - Pt)
        return Pt

    def hp(p):
        return HO + (np.array(p, float) - HO) * hs + SH
    base_f = lambda p: field(prims, p)                                        # noqa: E731

    # the face is searched from in front of the head. The start was a fixed y = 2.2: a snout that reaches past it
    # (mellow's with a bigger head, 2.39) put the smile line and everything "on the surface" inside the head.
    y_far = max(2.2, max(float(q.hi[1]) for q in prims if q.part == "Head" and q.op == "add") + 0.1)

    def surf_y(x, z):
        ys = np.linspace(y_far, -0.2, 961)
        d = base_f(np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1))
        return float(ys[np.argmax(d < 0)])

    def face_y(x, z):                             # the same on the face before the mouth and sockets are cut
        ys = np.linspace(y_far, -0.2, 961)
        d = face_f(np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1))
        return float(ys[np.argmax(d < 0)])

    def surf_n(p):
        return grad(base_f, np.array([p], float))[0]

    # ---- face layout on the finished head shape
    e = dict(spec["eyes"])
    e["x"], e["r"], e["z"] = e["x"] * hs, e["r"] * hs * 1.2, hp((0, 0, e["z"]))[2]
    eyes, eframes = {}, {}
    EFLAT = e.get("flat", 0.22)
    EMBED = e.get("embed", 0.8)                   # how deep the eye sits (1 = its front is level with the face)
    for sx in (-1, 1):
        ex, ez, er = sx * e["x"], e["z"], e["r"]
        # a flattened eyeball lying against the face: its frame's +Y is the face normal there, its depth is
        # squashed (flat), so it does not bulge out of the profile; the centre sits behind the surface
        sp = np.array([ex, surf_y(ex, ez), ez])
        nrm = surf_n(sp)
        nrm = nrm / np.linalg.norm(nrm)
        nrm = nrm * e.get("follow", 1.0) + np.array([0, 1.0, 0]) * (1 - e.get("follow", 1.0))
        eframes[sx] = frame_from_normal(nrm)
        eyes[sx] = sp - np.array(eframes[sx].col[1]) * er * EFLAT * EMBED
    mo = dict(spec["mouth"])
    for k_ in ("W", "H", "D", "curve"):
        mo[k_] *= hs
    mo["z"] = hp((0, 0, mo["z"]))[2]
    mo["y0"] = surf_y(0, mo["z"]) + mo.get("push", 0.0)
    W, H, Dp, cv = mo["W"], mo["H"], mo["D"], mo["curve"]
    zc = mo["z"]

    def cav(p):                                   # mouth cavity: an ellipsoid bent into a smile
        q = p - np.array([0, mo["y0"], zc])
        q = np.stack([q[:, 0], q[:, 1], q[:, 2] - cv * (q[:, 0] / W) ** 2], 1)
        r = np.array([W, Dp, H])
        k0 = np.linalg.norm(q / r, axis=1)
        k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-6, -H, k0 * (k0 - 1.0) / np.maximum(k1, 1e-6))
    cav_p = Prim(cav, (-W, mo["y0"] - Dp, zc - H), (W, mo["y0"] + Dp, zc + H + cv), op="sub", k=0.035, part="Head")
    sockets = [ell(eyes[sx], (e["r"] * 1.10, e["r"] * 1.10 * EFLAT, e["r"] * 1.10),
                   rot=[math.degrees(a_) for a_ in eframes[sx].to_euler()], op="sub", k=0.02, part="Head")
               for sx in (-1, 1)]
    _hd = [q for q in prims if q.part == "Head"] + sockets
    for sx_, (bad_, n_) in eye_cover(lambda p: field(_hd, p), eyes, eframes, e["r"], EFLAT, e.get("iris_frac", 0.58),
                                     e.get("gaze", 0.3)).items():
        print("[k3d] %s eye %s: %d of %d iris points behind fur%s" % (name, "R" if sx_ > 0 else "L", bad_, n_,
                                                                      "  <-- WARNING" if bad_ else ""))
    # The tongue stays in the bowl of the mouth. Tried (2026-12-23): placing it behind the lower lip. There is
    # no hollow there (the bowl is cut from the front of the face), so it sank into the chin and vanished.
    tongue = ell((0, mo["y0"] - Dp * (0.45 + mo.get("tongue_back", 0.0)), zc - H * 0.62),     # (tongue_back: bomi, its tip showed past the lip from the side)
                 (W * 0.62, Dp * 0.5, H * 0.42), part="Head",
                 col="#FF8FA3", k=0.02, tag="tongue")
    n_base = len(prims)
    prims0 = list(prims)                                  # the face before sockets and mouth are cut
    face_f = lambda p: field(prims0, p)                                       # noqa: E731
    # the hinged mouth (2026-12-23, tools/k3d_hinge.py): opt-in. The friend's mouth carries "hinge" numbers and
    # K3D_HINGE names the friend (or is 1 = every friend that has the numbers). Off: nothing here changes.
    hm = None
    if "hinge" not in mo and name in HINGE:           # friends whose numbers live in the table (HINGE, below BODY)
        mo["hinge"] = dict(HINGE[name])
    if mo.get("hinge") is not None and os.environ.get("K3D_HINGE") and \
            (os.environ["K3D_HINGE"] == "1" or name in os.environ["K3D_HINGE"].split(",")):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import k3d_hinge
        prims += sockets
        shut_f = lambda p: field(prims, p)                                    # noqa: E731
        hm = k3d_hinge.Hinge(shut_f, mo, mo["hinge"], hs, hp)
        tongue = Prim(hm.tongue, hm.lo, hm.hi, part="Head", col="#FF8FA3", k=0.02, tag="tongue")
        S_MESH = 1.9                                      # meshed wide open (most room at the corners), posed after
        body_f = lambda p: hm.field(p, S_MESH)                                # noqa: E731
    else:
        prims += sockets + [cav_p, tongue]
        body_f = lambda p: field(prims, p)                                    # noqa: E731

    lo = np.min([q.lo for q in prims], 0)
    hi = np.max([q.hi for q in prims], 0)
    D, xs, ys, zs = grid_field(prims, lo, hi, VOX)
    if hm:
        sl_ = tuple(slice(max(0, np.searchsorted(ax_, hm.lo[i]) - 1), np.searchsorted(ax_, hm.hi[i]) + 1)
                    for i, ax_ in enumerate((xs, ys, zs)))
        gx_, gy_, gz_ = np.meshgrid(xs[sl_[0]], ys[sl_[1]], zs[sl_[2]], indexing="ij")
        D[sl_] = chunked(body_f, np.stack([gx_.ravel(), gy_.ravel(), gz_.ravel()], 1), 150000).reshape(gx_.shape)
    V, Q, E = mesh_of(body_f, D, xs, ys, zs)
    Vs, low_ = V, None                                    # Vs: where each point lies on the shut head
    if hm:
        Vs, low_, tg_d = hm.shut_of(V, S_MESH)
        V = hm.pose(Vs, low_, 1.0)                        # the rest shape is the open mouth, as before
        print("[k3d] %s hinged mouth: drop %.3f, %.1f deg, hinge y %.2f z %.2f, %d jaw points" % (
            name, hm.drop, math.degrees(hm.th0), hm.yh, hm.zh, int((np.abs(V - Vs).max(1) > 1e-4).sum())))
    print("[k3d] %s body: %d verts %d quads" % (name, len(V), len(Q)))

    # ---- skin weights: which shape a point belongs to, smoothed along the surface
    adds = [q for q in prims[:n_base] if q.op == "add"] + [tongue]
    dist = np.stack([q.fn(Vs) for q in adds], 1)
    if hm:
        dist[:, -1] = np.where(low_, tg_d, 1e3)           # the tongue belongs to the lower side only
    mem = np.exp(-(dist - dist.min(1, keepdims=True)) / 0.03)
    Wt = np.zeros((len(V), len(PARTS)))
    for i, q in enumerate(adds):
        Wt[:, PARTS.index(q.part)] += mem[:, i]
    Wt /= Wt.sum(1, keepdims=True)
    for _ in range(spec.get("weight_smooth", 16)):
        Wt = 0.5 * Wt + 0.5 * nb_mean(Wt, E, len(V))
    Wt[Wt < 0.01] = 0
    Wt /= Wt.sum(1, keepdims=True)
    def neck_rule(Pt, Wm):
        """A body with no neck (FR["neck_blend"] = (z0, z1), mellow 2026-12-23): head and trunk share their weight
        by HEIGHT alone, all trunk below z0, all head above z1. Every level turns as one slice, so skin and cloth at
        the same height always move together (no skin through the collar, no gap), and the turn is spread over the
        whole band instead of one crease. The band lies under the jumper; the collar is above it and goes with the head."""
        nb_ = FR.get("neck_blend")
        if not nb_:
            return Wm
        Wm = Wm.copy()
        jh_, jt_ = PARTS.index("Head"), PARTS.index("Torso")
        t_ = np.clip((Pt[:, 2] - nb_[0]) / (nb_[1] - nb_[0]), 0.0, 1.0)
        w_ = 0.5 * t_ + 0.5 * t_ * t_ * (3 - 2 * t_)          # half straight, half eased: the steepest place is gentler
        tot_ = Wm[:, jh_] + Wm[:, jt_]
        Wm[:, jh_], Wm[:, jt_] = tot_ * w_, tot_ * (1 - w_)
        lt_ = FR.get("leg_top")                    # (z all body, z leg as it was): no leg weight above the hem, so
        if lt_:                                    # all skin under the jumper is body and a leg never drags it
            f_ = smoothstep(lt_[0], lt_[1], Pt[:, 2])
            for pn_ in ("Left Leg", "Right Leg"):
                jl_ = PARTS.index(pn_)
                Wm[:, jt_] += Wm[:, jl_] * (1 - f_)
                Wm[:, jl_] *= f_
        return Wm
    Wt = neck_rule(Vs, Wt)
    arm_axes = [(q.axis, PARTS.index(q.part)) for q in adds if getattr(q, "axis", None) is not None]
    if not os.environ.get("K3D_OLD_HANDS"):
        # a narrow shoulder (2026-12-23): the smoothing above leaves a wide ring of half arm / half body skin.
        # The jointed rig skins with "preserve volume", and with the arm turned 110-150 degrees that ring swelled
        # into a big bubble under the arm. Half the width of the ring: no bubble.
        for ja in (PARTS.index("Left Arm"), PARTS.index("Right Arm")):
            new = smoothstep(0.3, 0.7, Wt[:, ja])
            rest = Wt.sum(1) - Wt[:, ja]
            sc = np.where(rest > 1e-9, (1 - new) / np.maximum(rest, 1e-9), 0.0)
            lone = rest <= 1e-9
            Wt[:, ja] = np.where(lone, 1.0, new)
            for j in range(Wt.shape[1]):
                if j != ja:
                    Wt[:, j] *= sc
    # arm_weights() is NOT applied (2026-12-23): on clothes it gave arm weight to the cloth of the flank and chest
    # that lies inside the hanging arm's radius, and raised arms tore the clothes. Clothes carry no arm weight.

    # ---- flaps (floppy ears): each gets its own vertex group, 0 at the root -> 1 at the tip, and a bone that
    # is a child of its part's bone. With the bone at rest the flap follows the head exactly as before.
    flaps, wnames, Wx = [], list(PARTS), Wt
    for i, q in enumerate(adds):
        fl = getattr(q, "flap", None)
        if not fl:
            continue
        inv = (lambda p: (p - SH - HO) / hs + HO) if q.part == "Head" else (lambda p: p)
        own = [i] + [k_ for k_, q2 in enumerate(adds) if getattr(q2, "flap_of", None) == fl["name"]]   # fins, tufts
        fw = mem[:, own].sum(1) / mem.sum(1) * smoothstep(fl.get("t0", 0.16), 1.0, fl["tfn"](inv(V)))
        for _ in range(6):
            fw = 0.5 * fw + 0.5 * nb_mean(fw[:, None], E, len(V))[:, 0]
        j = PARTS.index(q.part)
        fw = np.minimum(np.where(fw < 0.01, 0.0, fw), Wx[:, j])
        Wx = np.column_stack([Wx, fw])
        Wx[:, j] -= fw
        wnames.append(fl["name"])
        sp = hp(fl["spine"]) if q.part == "Head" else fl["spine"]
        sp = sp[int(round(fl.get("t0", 0.16) * (len(sp) - 1))):]          # the bone sits where the flap leaves the head
        flaps.append(dict(name=fl["name"], parent=q.part, pivot=[round(float(v), 4) for v in sp[0]],
                          tip=[round(float(v), 4) for v in sp[-1]],
                          length=round(float(np.linalg.norm(np.diff(sp, axis=0), axis=1).sum()), 4),
                          verts=int((fw > 0).sum())))
        print("[k3d] %s flap %s: %d verts, pivot %s" % (name, fl["name"], flaps[-1]["verts"], flaps[-1]["pivot"]))

    # ---- colours: each shape's own colour, then painted patches, then the mouth
    main = lin(spec["main"])
    cols = np.stack([q.col if q.col is not None else main for q in adds])

    def colour_at(Pt, dd=None):
        dd = np.stack([q.fn(Pt) for q in adds], 1) if dd is None else dd
        cm = np.exp(-(dd - dd.min(1, keepdims=True)) / 0.015)
        cm /= cm.sum(1, keepdims=True)
        Cc = cm @ cols
        for q in spec.get("paints", []):
            a_ = smoothstep(q.edge, -q.edge, q.fn(Pt)) * q.alpha
            Cc = Cc * (1 - a_[:, None]) + q.col * a_[:, None]
        return Cc
    C = colour_at(Vs, dist)
    if mo.get("clean_chin") and not hm:
        # the bowl mouth's tongue lies right behind the skin under the lips, and its pink came through as two faint
        # slanted lines on the chin (bomi, VP 2026-12-29): on the outer skin the tongue has no say in the colour.
        d2_ = dist.copy()
        d2_[(chunked(face_f, V) > -0.012) & (cav(V) > 0.0), -1] = 1e3       # (outside the bowl: the tongue itself stays pink)
        C = colour_at(Vs, d2_)
    if hm:                                        # inside = the points that are not on the shut head's skin
        f0_ = chunked(shut_f, Vs)
        tg_a = smoothstep(0.02, 0.0, tg_d) * low_
        mound_ = bool(mo["hinge"].get("mound"))   # tali (VP 2026-12-29): a full tongue with no pale rim, see below
        a = smoothstep(0.012, 0.03, -f0_) * (1 - (0.0 if mound_ else tg_a))
        near_ = np.abs(Vs[:, 0]) < hm.hi[0]
        a, tg_a = a * near_, tg_a * near_
        for _ in range(2):                        # a soft edge: the colour steps along the lip rim were saw teeth
            a = 0.5 * a + 0.5 * nb_mean(a[:, None], E, len(V))[:, 0]
            tg_a = 0.5 * tg_a + 0.5 * nb_mean(tg_a[:, None], E, len(V))[:, 0]
        a = a * (1 - tg_a)                        # (without "mound" the lining was thinned twice round the tongue, before and
        #                                           after the softening, and the skin's own colour showed there as a pale rim)
        pink_ = lin("#FF8FA3") * (1.0 - (0.2 * smoothstep(-0.035, 0.0, tg_d))[:, None] * mound_)    # a little darker at its foot
        C = C * (1 - tg_a[:, None]) + pink_ * tg_a[:, None]
        dt = np.where(low_, tg_d, 1.0)
    else:
        dc = cav(V)
        dt = tongue.fn(V)
        a = smoothstep(0.016, 0.006, dc) * smoothstep(-0.004, 0.006, dt)
        if mo.get("clean_chin"):                  # a soft lip edge: the colour steps along the rim were saw teeth at the corners
            for _ in range(2):
                a = 0.5 * a + 0.5 * nb_mean(a[:, None], E, len(V))[:, 0]
    C = C * (1 - a[:, None]) + lin(spec.get("mouth_col", "#8A1F33")) * a[:, None]
    deep = smoothstep(mo["y0"] - 0.05, mo["y0"] - Dp * 0.8, Vs[:, 1]) * a      # darker toward the throat
    C *= (1 - 0.45 * deep)[:, None]

    kind = spec.get("surface", "fur")
    m_body = mat_surface(name + "_body", kind)
    V_mesh = V
    if SPREAD:
        for pn_, (c_, R_) in SPREAD.items():                   # the test of "one skin": half-arm points far down the arm
            wa_ = Wx[:, PARTS.index(pn_)]
            far_ = np.linalg.norm(V - c_, axis=1) > 2.6 * FR["limbs"].get("arm_r", 0.235)
            print("[k3d] %s %s: %d points with half arm weight beyond the armpit (of %d arm points)"
                  % (name, pn_, int(((wa_ > 0.1) & (wa_ < 0.9) & far_).sum()), int((wa_ > 0.5).sum())))
        same_ = Vs is V
        V_mesh = V                                              # (as meshed, arms spread: clothes look their skin up here)
        V = un_spread(V, Wx)                                    # from here on the body is in its rest pose
        Vs = V if same_ else un_spread(Vs, Wx)                  # (the shut head of the hinged mouth too: arms came out spread)
        if FR["limbs"].get("web_in"):
            # The skin between arm and body (half arm weight) is stretched flat by the turn back down: on top of
            # the shoulder it is a band from the cheek to the arm that lies ON the sleeve at a flat angle (a
            # saw-toothed skin-coloured wedge). It is pulled in toward the arm's own line, under the cloth.
            for (ax_, ja_) in arm_axes:
                c_, R_ = SPREAD[PARTS[ja_]]
                a0_, a1_ = ((np.array(p_, float) - c_) @ R_ + c_ for p_ in ax_[:2])
                d_ = (a1_ - a0_) / np.linalg.norm(a1_ - a0_)
                w_ = Wx[:, ja_]
                m_ = (4 * w_ * (1 - w_))[:, None] * FR["limbs"]["web_in"]
                for P_ in ([V] if same_ else [V, Vs]):
                    t_ = np.clip((P_ - a0_) @ d_, -0.2, None)
                    r_ = a0_ + np.outer(t_, d_) - P_
                    P_ += m_ * r_ / np.maximum(np.linalg.norm(r_, axis=1, keepdims=True), 1e-6)
            if same_:
                Vs = V
    def cloth_field(g_):
        """A garment as a field: the shapes it lies over pushed out by its thickness, cut by its region."""
        sub = [q for q in prims[:n_base] if q.op == "add" and (q.tag in g_["over"] or q.part in g_["over"])]
        reg, extra, th = g_.get("region", []), g_.get("extra", []), g_.get("thick", 0.05)

        def gf(p):
            d = field(sub, p) - th if sub else np.full(len(p), BIG)
            if g_.get("taper"):                    # (z full, z under): toward its top edge the cloth thins and dives
                tz_ = g_["taper"]                  # under the skin: a clean line with no standing rim
                d = field(sub, p) - th * (1.3 * smoothstep(tz_[1], tz_[0], p[:, 2]) - 0.3)
            for q in extra:
                d = smin(d, q.fn(p), q.k)
            for q in reg:                          # 'add' region = keep inside it, 'sub' region = cut it away
                d = smax(d, q.fn(p) if q.op == "add" else -q.fn(p), q.k)
            for q in g_.get("extra_after", []):
                d = smin(d, q.fn(p), q.k)
            return d
        return gf
    for g_ in spec.get("garments", []):
        if g_.get("hide_skin"):
            # No skin under the cloth (mellow's jumper, 2026-12-23): the faces whose corners all lie deeper under the
            # cloth than hide_skin are left out (the points stay, so keys and weights keep their order). An arm
            # swung forward pushed its skin through the stretched cloth of the armpit; what is not there cannot.
            hid_ = chunked(cloth_field(g_), V_mesh) < -g_["hide_skin"]
            own_ = np.array([q.part for q in adds])[np.argmin(dist, 1)]      # (not the head's own skin: the cloth's
            arm_ = Wt[:, PARTS.index("Left Arm")] + Wt[:, PARTS.index("Right Arm")]      # (head skin that goes with an arm does go: it came through the shoulder seam)
            hid_ &= ((own_ != "Head") | (arm_ > 0.05)) & (Wt[:, PARTS.index("Left Leg")] + Wt[:, PARTS.index("Right Leg")] < 0.02)   # solid runs on inside the head)
            keep_ = ~np.all(hid_[Q], 1)
            print("[k3d] %s: %d of %d skin faces under the %s left out" % (name, int((~keep_).sum()), len(Q), g_["name"]))
            Q = Q[keep_]
    body = new_obj("body", V, Q, col, m_body)
    fix_normals(body)
    set_attr(body, V, C)
    set_weights(body, Wx, wnames)

    # ---- mouth shape keys (the mesh is built with the mouth open = "talk")
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    un = x / W
    prof = np.sqrt(np.maximum(0.0, 1 - un ** 2))
    zmid = zc + cv * np.minimum(un ** 2, 1.6)
    h = H * prof
    fy = smoothstep(mo["y0"] - Dp - 0.35, mo["y0"] - Dp - 0.05, y)
    bias = 0.45
    zline = zmid + bias * h
    dzr = z - zmid
    fall_up = 1 - smoothstep(0.0, 0.22, dzr - h)
    fall_dn = 1 - smoothstep(0.0, 0.42, -dzr - h)
    full = np.where(np.abs(dzr) <= h, zline - z, np.where(dzr > 0, -(1 - bias) * h * fall_up, (1 + bias) * h * fall_dn))
    full = full * fy                                                   # displacement that shuts the mouth
    g = np.exp(-((x / (1.7 * W)) ** 2 + ((z - zc) / 0.42) ** 2)) * fy
    # the jaw (2026-12-23): when the mouth opens wide the whole chin drops and swings back a little with the
    # lower lip (before, only the lip dropped and stood out as a lump in profile). At the lip itself the move
    # is the old one, so the lip shapes still meet.
    depth = np.maximum(-dzr - h, 0.0)
    h_jaw = h + (H * np.exp(-(x / (1.7 * W)) ** 2) - h) * smoothstep(0.0, 0.22, depth)
    jaw = (1 + bias) * h_jaw * (1 - smoothstep(0.08, 0.95, depth)) * fy
    old_mouth = bool(os.environ.get("K3D_OLD_MOUTH"))

    def open_dz(lo, up):
        if old_mouth:
            return np.where(dzr < 0, lo, up) * full, None
        low = dzr < -h
        dz_ = np.where(low, lo * jaw, np.where(dzr < 0, lo, up) * full)
        return dz_, np.where(dzr < 0, 0.45 * dz_, 0.0)      # the lower lip and chin swing back as they drop
    body.shape_key_add(name="Basis")

    def key(kname, dx=None, dz=None, dy=None):
        kb = body.shape_key_add(name=kname)
        P = V.copy()
        if dx is not None:
            P[:, 0] += dx
        if dy is not None:
            P[:, 1] += dy
        if dz is not None:
            P[:, 2] += dz
        kb.data.foreach_set("co", P.ravel())
        kb.slider_min, kb.slider_max = -1.0, 2.0
    if hm:
        # every pose is the shut head turned about the hinge: "close" is the shut head itself, "wide" and "o"
        # turn the jaw further. smile / sad / o move a point by where it lies on the SHUT face, so lips that
        # meet when shut still meet.
        xs_, ys_, zs_h = Vs[:, 0], Vs[:, 1], Vs[:, 2]
        fy_s = smoothstep(mo["y0"] - Dp - 0.35, mo["y0"] - Dp - 0.05, ys_)
        g_s = np.exp(-((xs_ / (1.7 * W)) ** 2 + ((zs_h - zc) / 0.42) ** 2)) * fy_s
        lift = np.where(low_, 0.0, (1 - bias) * H * np.sqrt(np.maximum(0.0, 1 - (xs_ / W) ** 2))
                        * (1 - smoothstep(0.0, 0.22, zs_h - hm.zline(xs_))) * (zs_h > hm.zline(xs_) - 0.02) * fy_s)

        def hkey(kname, P):
            kb_ = body.shape_key_add(name=kname)
            kb_.data.foreach_set("co", P.ravel())
            kb_.slider_min, kb_.slider_max = -1.0, 2.0
        Vc_ = Vs
        if mo.get("shut_under"):
            # the shut skin under the mouth patch sinks a little (mellow, 2026-12-23): at the ends of the tear
            # stand tiny folded faces, and the fur's rim light made them white dots beside the shut mouth
            mk_ = smoothstep(mo.get("cap_reach", 0.17) - 0.01, mo.get("cap_reach", 0.17) - 0.05, cav(Vs)) * fy_s
            ii_ = np.nonzero(mk_ > 0)[0]
            nn_ = grad(face_f, Vs[ii_])
            nn_ /= np.maximum(np.linalg.norm(nn_, axis=1, keepdims=True), 1e-9)
            Vc_ = Vs.copy()
            Vc_[ii_] -= nn_ * (mo["shut_under"] * mk_[ii_])[:, None]
        if mo.get("shut_relax"):
            # the ends of the tear, evened out (mellow, 2026-12-23): the last faces of the shut tear stand folded,
            # a column of points 0.02 off their neighbours, and the fur's rim light made them white dots beside the
            # shut mouth. Only the outer skin round the two ends moves, each point toward the mean of its neighbours.
            rr_ = mo["shut_relax"]
            E_ = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
            de_ = np.sqrt((np.abs(xs_) - W) ** 2 + (zs_h - hm.zline(xs_)) ** 2)
            wr_ = (1 - smoothstep(0.5 * rr_, rr_, de_)) * (ys_ > mo["y0"] - 0.12)
            ii_ = np.nonzero(wr_ > 0)[0]
            Vc_ = np.array(Vc_, float)
            cnt_ = np.zeros(len(Vs))
            np.add.at(cnt_, E_[:, 0], 1), np.add.at(cnt_, E_[:, 1], 1)
            for _ in range(30):
                sm_ = np.zeros_like(Vc_)
                np.add.at(sm_, E_[:, 0], Vc_[E_[:, 1]]), np.add.at(sm_, E_[:, 1], Vc_[E_[:, 0]])
                Vc_[ii_] += (0.6 * wr_[ii_])[:, None] * (sm_[ii_] / np.maximum(cnt_[ii_], 1)[:, None] - Vc_[ii_])
            # ... and the two rims of the tear closed on each other there: a rim point goes to the middle between
            # itself and the nearest point of the other rim (a hair's gap let the light of the mouth through).
            Ea_ = np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1)
            eu_, ec_ = np.unique(Ea_, axis=0, return_counts=True)
            rim_ = np.zeros(len(Vs), bool)
            rim_[eu_[ec_ == 1].ravel()] = True
            rim_ &= wr_ > 0
            ri_ = np.nonzero(rim_)[0]
            if len(ri_):
                from mathutils import kdtree as _kd
                nb_ = {}
                for a_, b_ in eu_[rim_[eu_[:, 0]] | rim_[eu_[:, 1]]]:
                    nb_.setdefault(int(a_), set()).add(int(b_)), nb_.setdefault(int(b_), set()).add(int(a_))
                for _ in range(3):
                    kt_ = _kd.KDTree(len(ri_))
                    for j_, i_ in enumerate(ri_):
                        kt_.insert(Vc_[i_], j_)
                    kt_.balance()
                    new_ = Vc_.copy()
                    for i_ in ri_:
                        for _c, j_, d_ in kt_.find_n(Vc_[i_], 8):
                            o_i = int(ri_[j_])
                            if o_i != i_ and o_i not in nb_.get(int(i_), ()) and d_ < 0.05:
                                new_[i_] = 0.5 * (Vc_[i_] + Vc_[o_i])
                                break
                    Vc_ = new_
            # ... and what still stands folded over (a face turned against its neighbours shines white in the fur's
            # rim light: one such face a side was left) is ironed out: its points and their neighbours go to the mean.
            win_ = (np.abs(xs_) < W + 0.3) & (np.abs(zs_h - zc) < 0.35) & (ys_ > mo["y0"] - 0.12)
            Qw_ = Q[np.all(win_[Q], 1)]
            for it_ in range(40):
                fn_ = np.cross(Vc_[Qw_[:, 2]] - Vc_[Qw_[:, 0]], Vc_[Qw_[:, 3]] - Vc_[Qw_[:, 1]])
                vn_ = np.zeros_like(Vc_)
                for k_ in range(4):
                    np.add.at(vn_, Qw_[:, k_], fn_)
                vn_ /= np.maximum(np.linalg.norm(vn_, axis=1, keepdims=True), 1e-12)
                fu_ = fn_ / np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-12)
                bad_ = (fu_[:, None, :] * vn_[Qw_]).sum(2).min(1) < 0.5
                if not bad_.any():
                    break
                mv_ = np.zeros(len(Vs), bool)
                mv_[Qw_[bad_].ravel()] = True
                mv_[E_[mv_[E_[:, 0]] | mv_[E_[:, 1]]].ravel()] = True
                mv_ &= win_
                sm_ = np.zeros_like(Vc_)
                np.add.at(sm_, E_[:, 0], Vc_[E_[:, 1]]), np.add.at(sm_, E_[:, 1], Vc_[E_[:, 0]])
                Vc_[mv_] = 0.3 * Vc_[mv_] + 0.7 * sm_[mv_] / np.maximum(cnt_[mv_], 1)[:, None]
            if bad_.any():                              # (what will not iron is drawn together into one point)
                for q_ in Qw_[bad_]:
                    Vc_[q_] = Vc_[q_].mean(0)
            print("[k3d] %s shut mouth: %d faces still folded after %d rounds, drawn together" % (name, int(bad_.sum()), it_))
            print("[k3d] %s shut mouth: %d points round the ends of the tear evened out, most %.3f" % (
                name, len(ii_), float(np.linalg.norm(Vc_ - Vs, axis=1).max())))
        hkey("close", Vc_)
        Pw = hm.pose(Vs, low_, 1.9)
        Pw[:, 0] += 0.06 * xs_ * g_s
        Pw[:, 2] += 0.3 * lift
        hkey("wide", Pw)
    # shut: squeeze the cavity onto the lip line, even out the folded quads, press a thin groove = the smile line
    Pc = V.copy()
    Pc[:, 2] += 0.95 * full
    reg = ((np.abs(full) > 0.002) | (a > 0.05)).astype(float)
    for _ in range(3):                                         # grow the region a few rings so its border is soft
        reg = np.maximum(reg, nb_mean(reg[:, None], E, len(V))[:, 0] > 0)
    soft = reg[:, None].copy()
    for _ in range(6):
        soft = 0.5 * soft + 0.5 * nb_mean(soft, E, len(V))
    corner = smoothstep(0.55, 0.95, np.abs(un))[:, None] * soft   # the corners get the most smoothing
    for it in range(40):
        w_ = soft if it < 12 else corner
        Pc = Pc * (1 - 0.5 * w_) + 0.5 * w_ * nb_mean(Pc, E, len(V))
    inner = np.clip(a, 0, 1)                                  # mouth-lining verts hide behind the lips
    Pc[:, 1] -= 0.16 * inner * fy
    groove = np.sqrt(prof) * np.exp(-((Pc[:, 2] - zline) / 0.022) ** 2) * fy * (np.abs(un) < 1)
    Pc[:, 1] -= mo.get("groove", 0.012) * groove
    if not hm:
        kb = body.shape_key_add(name="close")
        kb.data.foreach_set("co", Pc.ravel())
        kb.slider_min, kb.slider_max = -1.0, 2.0
        wz, wy = open_dz(-0.9, -0.12)
        key("wide", dz=wz, dy=wy, dx=0.06 * x * g)

    def mouth_move(kname, X, Zz, fyv=1.0):
        """(dx, dz) of the smile / sad / o shapes at any point: the body, the lip line and the shut-mouth patch
        all use this one rule, so they move together."""
        u_ = X / W
        g_ = np.exp(-((X / (1.7 * W)) ** 2 + ((Zz - zc) / 0.42) ** 2)) * fyv
        if kname == "smile" and mo.get("smile_z"):   # a small mouth on a painted patch: the smile stays near the lips
            g_ = np.exp(-((X / (1.7 * W)) ** 2 + ((Zz - zc) / mo["smile_z"]) ** 2)) * fyv
        if kname == "smile":
            return 0.16 * X * g_, 0.13 * g_ * (2.2 * np.tanh(u_ ** 2 / 2.2) - 0.3)
        if kname == "sad":                         # corners down and the middle up: a wide, soft frown (no chin fold)
            gs = np.exp(-((X / (1.6 * W)) ** 2 + ((Zz - zc) / 0.5) ** 2)) * fyv
            return -0.05 * X * gs, gs * (-(1.25 * cv + 0.08) * np.tanh(u_ ** 2 / 1.1) + 0.06 * hs * np.exp(-(u_ / 0.85) ** 2))
        return -0.42 * X * g_, 0 * g_              # "o"
    # "tuck": the tongue and the mouth lining pull back (used while the shut-mouth patch covers the lips)
    kb = body.shape_key_add(name="tuck")
    Pt_ = V.copy()
    if not hm:                                    # (the hinged mouth has nothing to tuck: the key stays empty)
        Pt_[:, 1] -= 0.4 * np.maximum(inner, smoothstep(0.03, 0.0, dt)) * fy
    kb.data.foreach_set("co", Pt_.ravel())
    for kn_ in ("smile", "sad"):
        dx_, dz_ = mouth_move(kn_, x, z, fy) if not hm else mouth_move(kn_, xs_, zs_h, fy_s)
        key(kn_, dx=dx_, dz=dz_)
    if hm:
        Po = hm.pose(Vs, low_, 1.35)
        Po[:, 0] += mouth_move("o", xs_, zs_h, fy_s)[0]
        Po[:, 2] += 0.6 * lift
        hkey("o", Po)
    else:
        oz, oy = open_dz(-0.35, -0.1)
        key("o", dx=mouth_move("o", x, z, fy)[0], dz=oz, dy=oy)
    for kn_, fn_ in (spec.get("keys") or {}).items():
        # shapes of the design's own (bomi's "blow": the trunk lifted and straightened). fn_ takes points in the
        # design's head coordinates and gives them back moved; what it leaves alone stays point for point.
        Pd_ = (V - SH - HO) / hs + HO
        kb = body.shape_key_add(name=kn_)
        D_ = hs * (fn_(Pd_) - Pd_)
        for _ in range((spec.get("key_smooth") or {}).get(kn_, 0)):      # the move evened out over the skin: in a pinched
            D_ = 0.5 * D_ + 0.5 * nb_mean(D_, E, len(V))                 # crease (inside bomi's curled tip) neighbours went
        kb.data.foreach_set("co", (V + D_).ravel())                      # different ways and the skin tore into nicks
        kb.slider_min, kb.slider_max = 0.0, 1.0
        kb.value = 0.0                            # (a new key is saved switched on; the film's engine only sets the keys it knows)
    if os.environ.get("K3D_JAW") and not hm:
        # the hinged jaw, first try (2026-12-23): a key that sets the lower lip, the floor of the mouth and the chin
        # BACK by as much as a jaw turning about a hinge under the ear would (set-back = jaw_back x the drop from
        # the shut lip line). blender/kids3d.py gives it (1 - close) and 0 while the shut-mouth patch shows, so
        # the shut face is the same mesh as before, point for point.
        low_ = np.where(dzr < -h, jaw, np.maximum(full, 0.0))
        key("jaw", dy=-mo.get("jaw_back", 0.7) * 0.95 * low_)
    # Tried and dropped (2026-12-23): moving lower lip, tongue and chin back in every open shape. The shut face
    # shows the open basis under the mouth patch, so the chin got a dent and a step; see studio/know-how.

    # ---- the closed-mouth line: a thin dark tapered tube on the lips (covers the folded slit, hidden when open)
    n_t, n_r = 49, 8
    TV, TQ = [], []
    lipc = lin(spec.get("line_col", spec.get("mouth_col", "#8A1F33"))) * 0.55
    for i in range(n_t):
        t = -1 + 2 * i / (n_t - 1)
        tx = t * W * mo.get("line_w", 1.1)
        hh = H * math.sqrt(max(0.0, 1 - min(1.0, abs(tx / W)) ** 2))
        tz = zc + cv * min((tx / W) ** 2, 1.6) + bias * hh
        if "line_tail" in mo and abs(tx) > W:     # past the corner the line runs back along the muzzle, rising gently
            tz = zc + cv + mo["line_tail"] * (abs(tx) / W - 1)
        ty = face_y(tx, tz) + mo.get("line_lift", 0.004)
        rad = mo.get("line_r", 0.016) * hs * max(0.0, 1 - t * t) ** 0.4
        for j in range(n_r):
            a_ = 2 * math.pi * j / n_r
            TV.append((tx, ty + rad * math.cos(a_), tz + rad * math.sin(a_)))
        if i:
            for j in range(n_r):
                k0, k1 = (i - 1) * n_r + j, (i - 1) * n_r + (j + 1) % n_r
                TQ.append((k0, k1, k1 + n_r, k0 + n_r))
    TV = np.array(TV)
    line = new_obj("mouthline", TV, np.array(TQ), col, mat_gloss(name + "_mouthline", "#000000", 0.5))
    line.active_material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(lipc) + (1,)
    line.parent = att_head = bpy.data.objects.new("att_Head", None)
    col.objects.link(att_head)
    line.shape_key_add(name="Basis")
    for kname in ("smile", "sad", "o"):
        dx, dz = mouth_move(kname, TV[:, 0], TV[:, 2])
        kb = line.shape_key_add(name=kname)
        Pk = TV.copy()
        Pk[:, 0] += dx
        Pk[:, 2] += dz
        kb.data.foreach_set("co", Pk.ravel())
        kb.slider_min, kb.slider_max = -1.0, 2.0
    kb = line.shape_key_add(name="hide")
    Pk = np.repeat(TV.reshape(n_t, n_r, 3).mean(1), n_r, 0)
    Pk[:, 1] -= 0.12
    kb.data.foreach_set("co", Pk.ravel())

    # ---- the shut mouth: a patch of the face as it was before the mouth was cut, lying just over the lips with
    # the face's own normals, so a closed mouth is smooth skin + the lip line (no folds at the corners).
    # blender/kids3d.py shows it while the mouth is fully shut and moves it with the same smile/sad/o shapes.
    mlo = np.array([-W - 0.3, mo["y0"] - Dp - 0.25, zc - H - 0.3])
    mhi = np.array([W + 0.3, mo["y0"] + 0.7, zc + H + cv + 0.3])
    Dm, mxs, mys, mzs = grid_fn(face_f, mlo, mhi, VOX)
    for ax_ in range(3):                           # close the field at the box walls (those faces are thrown away)
        sl_ = [slice(None)] * 3
        for e_ in (slice(0, 2), slice(-2, None)):
            sl_[ax_] = e_
            Dm[tuple(sl_)] = 1.0
    MV, MQ = surface_nets(Dm, mxs, mys, mzs)
    glo = np.array([mxs[0], mys[0], mzs[0]]) + 4 * VOX
    ghi = np.array([mxs[-1], mys[-1], mzs[-1]]) - 4 * VOX
    inside = np.all(MV > glo, 1) & np.all(MV < ghi, 1)
    MV = snap(face_f, MV)
    for _ in range(3):
        MV = snap(face_f, 0.5 * MV + 0.5 * nb_mean(MV, edges_of(MQ), len(MV)), 2)
    mdc = cav(MV)
    cr_ = mo.get("cap_reach", 0.17)                # how far the patch reaches past the mouth (a small mouth: less)
    keepv = (mdc < cr_) & inside
    MQ = MQ[np.all(keepv[MQ], 1)]
    used = np.unique(MQ)
    remap = -np.ones(len(MV), int)
    remap[used] = np.arange(len(used))
    MV, MQ, mdc = MV[used], remap[MQ], mdc[used]
    mn = grad(face_f, MV)
    mn /= np.linalg.norm(mn, axis=1, keepdims=True)
    MVl = MV + mn * (mo.get("cap_lift", 0.006) - (0.014 + mo.get("cap_lift", 0.006))
                     * smoothstep(cr_ - (0.10 if cr_ >= 0.17 else 0.4 * cr_), cr_ - 0.01, mdc))[:, None]      # the border dives under the skin
    if hm and mo.get("shut_relax"):
        # arrow-shaped quads round the mouth (mellow, 2026-12-23): where the tear's fan is stitched to the skin a quad
        # can have one corner inside the triangle of the other three. Its two halves then face opposite ways, and
        # the half that shows its back shone as a white dot beside the shut mouth. In the base and in every key
        # the inner corner goes just outside the line between its two neighbours.
        wq_ = (np.abs(V[:, 0]) < W + 0.3) & (np.abs(V[:, 2] - zc) < 0.5) & (V[:, 1] > mo["y0"] - 0.2)
        Qa_ = Q[np.all(wq_[Q], 1)]
        nfix_ = 0
        for kb_ in body.data.shape_keys.key_blocks:
            P_ = np.zeros(len(V) * 3)
            kb_.data.foreach_get("co", P_)
            P_ = P_.reshape(-1, 3)
            for _ in range(3):
                nq_ = np.cross(P_[Qa_[:, 2]] - P_[Qa_[:, 0]], P_[Qa_[:, 3]] - P_[Qa_[:, 1]])
                done_ = True
                for c_ in range(4):
                    a_, b_, d_ = Qa_[:, c_], Qa_[:, (c_ + 1) % 4], Qa_[:, (c_ - 1) % 4]
                    o_ = Qa_[:, (c_ + 2) % 4]
                    in_ = (np.cross(P_[b_] - P_[a_], P_[d_] - P_[a_]) * nq_).sum(1) < 0      # this corner points inward
                    if in_.any():
                        done_ = False
                        mid_ = 0.5 * (P_[b_[in_]] + P_[d_[in_]])
                        P_[a_[in_]] = mid_ + 0.25 * (mid_ - P_[o_[in_]])
                        nfix_ += int(in_.sum())
                if done_:
                    break
            kb_.data.foreach_set("co", P_.ravel())
        print("[k3d] %s mouth: %d arrow-shaped quads straightened (all keys)" % (name, nfix_))
    mcap = new_obj("mouthcap", MVl, MQ, col, m_body)
    fix_normals(mcap)
    dd_m = np.stack([q.fn(MV) for q in adds], 1)
    dd_m[:, -1] = 1e3                             # not the tongue's pink
    set_attr(mcap, MV, colour_at(MV, dd_m))
    mcap.data.normals_split_custom_set_from_vertices(mn.tolist())
    mcap.parent = att_head
    mcap.hide_render = True
    mcap.shape_key_add(name="Basis")
    for kname in ("smile", "sad", "o"):
        dx, dz = mouth_move(kname, MV[:, 0], MV[:, 2])
        kb = mcap.shape_key_add(name=kname)
        Pk = MVl.copy()
        Pk[:, 0] += dx
        Pk[:, 2] += dz
        if kname == "o":                           # the same lower-lip drop as the body's "o"
            un_m = MV[:, 0] / W
            h_m = H * np.sqrt(np.maximum(0.0, 1 - un_m ** 2))
            dzr_m = MV[:, 2] - (zc + cv * np.minimum(un_m ** 2, 1.6))
            full_m = np.where(np.abs(dzr_m) <= h_m, zc + cv * np.minimum(un_m ** 2, 1.6) + bias * h_m - MV[:, 2],
                              np.where(dzr_m > 0, -(1 - bias) * h_m * (1 - smoothstep(0.0, 0.22, dzr_m - h_m)),
                                       (1 + bias) * h_m * (1 - smoothstep(0.0, 0.42, -dzr_m - h_m))))
            Pk[:, 2] += np.where(dzr_m < 0, -0.35, -0.1) * full_m
        kb.data.foreach_set("co", Pk.ravel())
        kb.slider_min, kb.slider_max = -1.0, 2.0

    # ---- armature (bones = the six R6 joints, rest = identity rotation at the pivot)
    arm_d = bpy.data.armatures.new("rig")
    arm = bpy.data.objects.new("rig", arm_d)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for pn in PARTS:
        eb = arm_d.edit_bones.new(pn)
        eb.head = PIV[pn]
        eb.tail = Vector(PIV[pn]) + Vector((0, 0.3, 0))
        eb.matrix = Matrix.Translation(PIV[pn])
        if pn != "Torso":
            eb.parent = arm_d.edit_bones["Torso"]
    for fl in flaps:                              # flap bones: children of their part, rest = identity at the root
        eb = arm_d.edit_bones.new(fl["name"])
        eb.head = fl["pivot"]
        eb.tail = Vector(fl["pivot"]) + Vector((0, 0.3, 0))
        eb.matrix = Matrix.Translation(fl["pivot"])
        eb.parent = arm_d.edit_bones[fl["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pn in PARTS:
        mrest = arm_d.bones[pn].matrix_local
        assert max(abs(v) for r_ in (mrest.to_3x3() - Matrix.Identity(3)) for v in r_) < 1e-4, mrest
    arm.hide_render = True

    def skin(ob):
        ob.parent = arm
        md = ob.modifiers.new("rig", "ARMATURE")
        md.object = arm
    skin(body)

    # ---- attachment empties: rigid things follow a joint (set up by blender/kids3d.py at load time)
    att = {"Head": att_head, "Torso": bpy.data.objects.new("att_Torso", None)}
    col.objects.link(att["Torso"])

    # ---- eyes, lids, brows
    m_eye = mat_eye(name + "_eye", e["iris"], e.get("iris_frac", 0.58))
    m_lid = mat_surface(name + "_lid", kind)
    SV, SQ = uv_sphere(48, 24)
    eye_y = SV[:, [0, 2, 1]] * np.array([1, 1, -1])           # poles on the gaze axis (y) -> no pinch on the iris
    lash = lin(e.get("lash", "#2A1A1C"))
    lats = [0, 4, 6, 16, 28, 40, 52, 64, 76, 90]
    NU = 40
    for sx in (-1, 1):
        sd = "R" if sx > 0 else "L"
        c, r = eyes[sx], e["r"]
        ob = new_obj("eye_" + sd, eye_y, SQ[:, ::-1], col, m_eye)
        fix_normals(ob)
        uvl = ob.data.uv_layers.new(name="UVMap")
        co = np.array([v.co for v in ob.data.vertices])
        uv = np.stack([co[:, 0] * 0.5 + 0.5, co[:, 2] * 0.5 + 0.5], 1)
        uvl.data.foreach_set("uv", uv[[l.vertex_index for l in ob.data.loops]].ravel())
        Lm = eframes[sx]
        Lf = np.array(Lm)
        Lt = Lm                                    # "lid_tilt" (degrees): both lids rest turned a little the soft way (inner
        if FR.get("lid_tilt"):                     # end up). Seen from above (head 15 down) the lid edge slants inward by
            Lt = Lm @ Matrix.Rotation(math.radians(sx * FR["lid_tilt"]), 3, "Y")    # itself: happy looked stern, determined angry
        lframe = bpy.data.objects.new("lidframe_" + sd, None)
        col.objects.link(lframe)
        lframe.parent, lframe.location, lframe.rotation_euler = att["Head"], c, Lt.to_euler()
        lframe.scale = (r, r * EFLAT, r)
        ob.parent = lframe
        # gaze: the iris sits near the middle of the lens, turned a little toward straight ahead (0 = along the
        # lens, 1 = exactly forward, which on a turned lens slides the iris far to one side)
        ob.rotation_euler = (Lt.inverted().to_quaternion() @ Lm.to_quaternion()
                             @ Matrix.Identity(3).to_quaternion().slerp(Lm.inverted().to_quaternion(), e.get("gaze", 0.3))).to_euler()
        for up in (1, -1):
            LV, LQ, LC = [], [], []
            for ro in (1.045, 1.015):
                for la in lats:
                    for i in range(NU):
                        ph = 2 * math.pi * i / NU
                        cl = math.cos(math.radians(la))
                        LV.append((ro * cl * math.cos(ph), ro * cl * math.sin(ph), up * ro * math.sin(math.radians(la))))
                        LC.append((up > 0 and la <= 4, 0.94 if la <= 6 else 1.0))
            nl = len(lats)
            for s_ in (0, 1):
                o = s_ * nl * NU
                for j in range(nl - 1):
                    for i in range(NU):
                        a_, b_ = o + j * NU + i, o + j * NU + (i + 1) % NU
                        LQ.append((a_, b_, b_ + NU, a_ + NU))
            for i in range(NU):                                # rim between the outer and inner shell
                a_, b_ = i, (i + 1) % NU
                LQ.append((a_, a_ + nl * NU, b_ + nl * NU, b_))
            LV = np.array(LV)
            # the lid wears the face's own colours (taken on the face just in front of it)
            face_pts = c + ((LV / np.linalg.norm(LV, axis=1, keepdims=True) * np.array([1, EFLAT, 1])) @ Lf.T) * r * 1.1
            LCc = colour_at(face_pts)
            LC0 = LC
            LC = np.array([lash if is_l else LCc[i] * f_ for i, (is_l, f_) in enumerate(LC)])
            lid = new_obj("lid%s_%s" % ("U" if up > 0 else "D", sd), LV, np.array(LQ), col, m_lid)
            fix_normals(lid)
            if up < 0 and RIM in ("low", "wide", "under"):
                # film 2 friends: under their big eyes a wide strip of lower lid shows. Lit as a ball it read as a
                # pouch ("eye bags"): light it almost like the flat face around it, and no darker edge.
                ln0_ = LV / np.linalg.norm(LV, axis=1, keepdims=True)
                ln0_ = 0.3 * ln0_ + np.array([0.0, 0.7, 0.0])
                lid.data.normals_split_custom_set_from_vertices((ln0_ / np.linalg.norm(ln0_, axis=1, keepdims=True)).tolist())
                LC = np.array([lash if is_l else LCc[i] for i, (is_l, f_) in enumerate(LC0)])
            set_attr(lid, LV * r + c, LC)
            lid.parent = lframe
            if up < 0 and FR.get("lid_tilt"):       # only the upper lid is turned: the lower one keeps the plain frame
                lframe2 = bpy.data.objects.new("lidlow_" + sd, None)
                col.objects.link(lframe2)
                lframe2.parent, lframe2.location, lframe2.rotation_euler = att["Head"], c, Lm.to_euler()
                lframe2.scale = lframe.scale
                lid.parent = lframe2
            lid.rotation_mode = "XYZ"
        # the shut eye: a patch of the face as it was before the socket was cut (so it blends in with no ring or
        # dome) with one soft curved lash line on it. blender/kids3d.py swaps it in when the lids meet.
        fy_ = Lf[:, 1]
        rho = np.concatenate([[0.0], np.linspace(0.12, 1.42, 17)])
        CP = np.array([c + (Lf[:, 0] * math.cos(2 * math.pi * i / NU) + Lf[:, 2] * math.sin(2 * math.pi * i / NU)) * ro * r
                       for ro in rho[1:] for i in range(NU)] )
        CP = np.concatenate([c[None], CP])

        def onto_face(Pp):
            ts = np.linspace(1.6 * r, -0.8 * r, 241)
            dd = np.stack([face_f(Pp + fy_ * t_) for t_ in ts], 1)
            k_ = np.argmax(dd < 0, axis=1)
            k_ = np.clip(k_, 1, len(ts) - 1)
            d0, d1 = dd[np.arange(len(Pp)), k_ - 1], dd[np.arange(len(Pp)), k_]
            tt = ts[k_ - 1] + (ts[k_] - ts[k_ - 1]) * d0 / np.maximum(d0 - d1, 1e-9)
            return Pp + fy_[None] * tt[:, None]
        CS = onto_face(CP)
        rr_ = np.concatenate([[0.0], np.repeat(rho[1:], NU)])
        cn_ = grad(face_f, CS)
        cn_ /= np.linalg.norm(cn_, axis=1, keepdims=True)
        CS0 = CS
        lsc = min(1.0, max(0.85, r / 0.45))                        # lifts scale down with small eyes
        CS = CS + cn_ * (0.012 - 0.03 * smoothstep(1.1, 1.42, rr_))[:, None]   # the border dives under the skin
        # a very low lid mound, so the shut eye catches light like a lid and not like a flat sticker
        A_, s_ = 0.03, 0.62
        rad_ = np.concatenate([[np.zeros(3)], np.array([Lf[:, 0] * math.cos(2 * math.pi * i / NU) + Lf[:, 2] * math.sin(2 * math.pi * i / NU)
                                                       for _ro in rho[1:] for i in range(NU)])])
        eb_ = np.exp(-(rr_ / s_) ** 2)
        CS = CS + fy_[None] * (A_ * r * eb_)[:, None]
        cn_ = cn_ + rad_ * (2 * A_ * rr_ / s_ ** 2 * eb_)[:, None]
        cn_ /= np.linalg.norm(cn_, axis=1, keepdims=True)
        CQ = []
        CT = [(0, 1 + i, 1 + (i + 1) % NU) for i in range(NU)]
        for j in range(len(rho) - 2):
            for i in range(NU):
                a_, b_ = 1 + j * NU + i, 1 + j * NU + (i + 1) % NU
                CQ.append((a_, b_, b_ + NU, a_ + NU))
        me_ = bpy.data.meshes.new("cap_" + sd)
        me_.from_pydata(CS.tolist(), [], CT + CQ)
        me_.polygons.foreach_set("use_smooth", [True] * len(me_.polygons))
        me_.update()
        me_.materials.append(m_lid)
        cap = bpy.data.objects.new("cap_" + sd, me_)
        col.objects.link(cap)
        fix_normals(cap)
        capc = colour_at(CS0)
        lf_ = (CS0 - c) @ Lf / r                                      # soft shade along the lash line
        dl_ = lf_[:, 2] - (-0.3 + 0.24 * np.clip(lf_[:, 0] / 0.82, -1.15, 1.15) ** 2)
        capc = capc * (1 - 0.16 * np.exp(-(dl_ / 0.16) ** 2) * smoothstep(1.05, 0.8, np.abs(lf_[:, 0])))[:, None]
        set_attr(cap, CS0, capc)
        cap.data.normals_split_custom_set_from_vertices(cn_.tolist())   # shaded exactly like the face under it
        cap.parent = att["Head"]
        cap.hide_render = True
        # socket rim: a smooth skin ring laid over the cut edge of the socket (the voxel cut is saw-toothed in
        # close-ups). It lies on the face around the opening and rolls down into the socket onto the eye.
        NR = 96
        rdir = np.array([Lf[:, 0] * math.cos(2 * math.pi * i / NR) + Lf[:, 2] * math.sin(2 * math.pi * i / NR) for i in range(NR)])
        rs_ = np.linspace(0.4, 1.6, 97) if RIM == "wide" else np.linspace(0.4, 1.35, 77)
        allP = onto_face((c + rdir[:, None, :] * (rs_[None, :, None] * r)).reshape(-1, 3))
        qq = ((allP - c) @ Lf) / (1.10 * r * np.array([1, EFLAT, 1]))
        ins = (np.linalg.norm(qq, axis=1) < 1).reshape(NR, len(rs_))
        rstar = np.array([rs_[np.nonzero(row)[0].max()] if row.any() else 0.9 for row in ins])
        for _ in range(6):
            rstar = 0.5 * rstar + 0.25 * (np.roll(rstar, 1) + np.roll(rstar, -1))
        # (the ring also stands a little proud, like a soft lid edge, so in profile the eye stays inside the head line)
        prof_ = [(-0.13, -0.09), (-0.10, -0.04), (-0.075, -0.005 * lsc), (-0.05, 0.012 * lsc), (-0.025, 0.02 * lsc),
                 (0.02, 0.023 * lsc), (0.08, 0.021 * lsc), (0.16, 0.014 * lsc), (0.25, 0.004 * lsc), (0.31, -0.01), (0.38, -0.035)]
        if RIM == "low":                 # film 2 friends: a narrow, low ring. The wide proud one stood off their
            prof_ = [(-0.13, -0.09), (-0.10, -0.04), (-0.075, -0.005), (-0.05, 0.006), (-0.025, 0.01), (0.0, 0.011),   # faces and
                     (0.03, 0.009), (0.06, 0.005), (0.09, 0.0), (0.12, -0.01), (0.16, -0.03)]        # read as bags under the eyes
        if RIM == "wide":                # film 3 friends: as low, but reaching over the band where the body mesh is
            prof_ = [(-0.13, -0.09), (-0.10, -0.04), (-0.075, -0.005), (-0.05, 0.006), (-0.025, 0.01), (0.01, 0.011),  # crumpled
                     (0.08, 0.011), (0.16, 0.011), (0.25, 0.01), (0.3, -0.012), (0.34, -0.045)]     # by the socket cut (a row
            #                                        of "stitches" showed under the eyes in close-ups), then diving in steeply
        wd_ = np.ones(NR)                          # (wide only below the eye: beside and above, the two rings met on the forehead
        if RIM == "wide":                # as thin scratches)
            wd_ = 1.0 - 0.55 * smoothstep(-0.55, 0.0, np.sin(2 * math.pi * np.arange(NR) / NR))
        DRa = np.array([[dr_ * (wd_[i] if dr_ > 0 else 1.0) for i in range(NR)] for dr_, _l in prof_])     # (row of the ring, angle)
        LLa = np.array([[l_] * NR for _d, l_ in prof_])
        if RIM == "under":                         # below the eye the flush "wide" ring, beside and above the first one
            und_ = smoothstep(0.1, -0.4, np.sin(2 * math.pi * np.arange(NR) / NR))[None, :]
            pw_ = np.array([(-0.13, -0.09), (-0.10, -0.04), (-0.075, -0.005), (-0.05, 0.006), (-0.025, 0.01), (0.01, 0.011),
                            (0.08, 0.010), (0.16, 0.008), (0.25, 0.006), (0.3, -0.012), (0.34, -0.045)])      # (lower toward
            #                                        its outer edge than "wide": a faint round line still showed on tali, VP 2026-12-29)
            DRa = DRa * (1 - und_) + pw_[:, :1] * und_
            LLa = LLa * (1 - und_) + pw_[:, 1:] * und_
        RP = np.array([c + rdir[i] * (rstar[i] + DRa[j, i]) * r for j in range(len(prof_)) for i in range(NR)])
        RS0 = onto_face(RP)
        rn_ = grad(face_f, RS0)
        rn_ /= np.linalg.norm(rn_, axis=1, keepdims=True)
        rl_ = LLa.reshape(-1, 1)
        rin_ = np.repeat([d_ < 0 for d_, _l in prof_], NR)[:, None]
        RS = RS0 + np.where(rin_ & (rl_ < 0), fy_[None] * rl_, rn_ * rl_)      # up along the face normal, down into the socket
        RQ = [(j * NR + i, j * NR + (i + 1) % NR, (j + 1) * NR + (i + 1) % NR, (j + 1) * NR + i)
              for j in range(len(prof_) - 1) for i in range(NR)]
        ring = new_obj("rim_" + sd, RS, np.array(RQ), col, m_lid)
        fix_normals(ring)
        set_attr(ring, RS0, colour_at(RS0))
        ring.data.normals_split_custom_set_from_vertices(rn_.tolist())
        ring.parent = att["Head"]
        # lash line: a tapered tube lying on the patch, a gentle bowl shape
        n_t, n_r = 33, 8
        us = np.linspace(-1, 1, n_t)
        LP = np.array([c + (Lf[:, 0] * (u_ * 0.82) + Lf[:, 2] * (-0.3 + 0.24 * u_ * u_)) * r for u_ in us])
        LP = onto_face(LP)
        lr_ = np.linalg.norm(((LP - c) @ Lf)[:, [0, 2]], axis=1) / r
        ln_ = grad(face_f, LP)
        ln_ /= np.linalg.norm(ln_, axis=1, keepdims=True)
        LP = LP + ln_ * 0.016 + fy_[None] * (A_ * r * np.exp(-(lr_ / s_) ** 2))[:, None]
        tan = np.gradient(LP, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        nb_ = np.cross(tan, fy_[None])
        nb_ /= np.linalg.norm(nb_, axis=1, keepdims=True)
        TVl, TQl = [], []
        for i in range(n_t):
            rad = 0.045 * r * max(0.0, 1 - us[i] ** 2) ** 0.45
            for j in range(n_r):
                a_ = 2 * math.pi * j / n_r
                TVl.append(LP[i] + rad * (math.cos(a_) * nb_[i] + 0.6 * math.sin(a_) * fy_))
            if i:
                for j in range(n_r):
                    k0, k1 = (i - 1) * n_r + j, (i - 1) * n_r + (j + 1) % n_r
                    TQl.append((k0, k1, k1 + n_r, k0 + n_r))
        TVl = np.array(TVl)
        cl = new_obj("capline_" + sd, TVl, np.array(TQl), col, m_lid)
        fix_normals(cl)
        set_attr(cl, TVl, np.tile(lash, (len(TVl), 1)))
        cl.parent = att["Head"]
        cl.hide_render = True
        # eyebrow: a small soft bean lying on the forehead
        bw = dict(spec.get("brow", {}))
        bw["w"], bw["t"] = bw.get("w", 0.19) * hs, bw.get("t", 0.05) * hs
        # placed by walking up the eye's own frame and dropping onto the face (never misses the head)
        bp = onto_face(np.array([c + Lf[:, 2] * r * bw.get("up", 1.28) + Lf[:, 0] * sx * bw.get("dx", 0.0)]))[0]
        bp = bp + fy_ * 0.005
        BV = SV * np.array([bw["w"], 0.05, bw["t"]])
        BV[:, 2] -= 0.9 * BV[:, 0] ** 2 / bw["w"] * 0.35
        BV[:, 1] -= 1.2 * BV[:, 0] ** 2
        Rm = np.array(frame_from_normal(surf_n(bp)))
        brow = new_obj("brow_" + sd, BV @ Rm.T, SQ, col, mat_surface(name + "_brow_" + sd, "fur", bw.get("col", "#5A3A28")))
        fix_normals(brow)
        set_attr(brow, BV, np.ones((len(BV), 3)))
        brow.parent, brow.location = att["Head"], bp
        brow.rotation_mode = "XYZ"
        brow["base"] = [float(v) for v in bp]
        if RIM == "wide":                # film 3 friends: the brow slides up ALONG the forehead (its frame lies on it).
            lean_ = math.radians(FR.get("brow_lean", 0.0))
            fr_ = bpy.data.objects.new("browframe_" + sd, None)      # Lifted straight up it stood off the head like a small
            col.objects.link(fr_)                                    # horn, seen from the side
            fr_.parent, fr_.location, fr_.rotation_euler = att["Head"], bp, (
                Matrix(Rm.tolist()) @ Matrix.Rotation(math.radians(sx * 8), 3, "Y")
                @ Matrix.Rotation(-lean_, 3, "X")).to_euler()     # and rests a little softer
            # brow_lean: the way up leans off the forehead, the brow itself does not (Somi's fringe of wool swallowed a raised brow)
            brow.data.vertices.foreach_set("co", (BV @ np.array(Matrix.Rotation(lean_, 3, "X")).T).ravel())
            brow.data.update()
            fix_normals(brow)
            brow.parent, brow.location, brow["base"] = fr_, (0, 0.025, 0), [0.0, 0.025, 0.0]

    # ---- nose and other rigid head/torso pieces
    for k, it in enumerate(spec.get("rigid", [])):
        head_it = it.get("part", "Head") == "Head"
        p = hp(it["pos"]) if head_it else np.array(it["pos"], float)
        if it.get("on_surface"):
            p[1] = (face_y if it.get("uncut") else surf_y)(p[0], p[2]) + it.get("lift", 0.0)
        Rm = np.array(frame_from_normal(surf_n(p))) if it.get("align", True) else np.eye(3)
        if it.get("rot") is not None:              # a set direction (whiskers): euler degrees, the long axis is r[0]
            Rm = rotm(it["rot"])
        GV = SV * np.array(it["r"]) * (hs if head_it else 1.0)
        if it.get("hair"):                         # a whisker: root at pos, lies along the cheek and stands off toward the tip;
            sg_, bend_ = it["hair"]                # evenly thin, a fine tapered tip, a gentle curve. (side +1 / -1, bend share)
            t_ = np.clip(0.5 + 0.5 * SV[:, 0] / max(1e-9, float(np.abs(SV[:, 0]).max())), 0.0, 1.0)
            ln_, up_, th_ = 2 * it["r"][0] * hs, math.radians(it.get("up", 0.0)), it["r"][1] * hs
            ts_ = np.linspace(0.0, 1.0, 17)
            cx_ = p[0] + sg_ * math.cos(up_) * ln_ * ts_
            cz_ = p[2] + math.sin(up_) * ln_ * ts_ + bend_ * ln_ * ts_ ** 2
            cy_ = np.array([float(surf_y(x_, z_)) for x_, z_ in zip(cx_, cz_)]) + 0.4 * th_
            cy_[cy_ > y_far - 0.05] = -9.0             # past the edge of the head: no cheek there
            for i_ in range(1, len(ts_)):          # never dive after the cheek where it turns away: flare off the face
                cy_[i_] = max(cy_[i_], cy_[i_ - 1] - 0.5 * ln_ / 16)
            prof_ = np.sqrt(np.clip(1.0 - (2 * t_ - 1) ** 2, 0, 1))                   # the sphere's own profile
            want_ = np.minimum(1.0, 6.0 * t_ + 0.35) * (1.0 - smoothstep(0.5, 1.0, t_)) ** 0.8
            sc_ = np.where(prof_ > 1e-6, want_ / np.maximum(prof_, 1e-6), 0.0)
            GV = np.stack([np.interp(t_, ts_, cx_) - p[0], np.interp(t_, ts_, cy_) - p[1] + GV[:, 1] * sc_,
                           np.interp(t_, ts_, cz_) - p[2] + GV[:, 2] * sc_], 1)
            Rm = np.eye(3)
        if it.get("flower"):                       # five petals + a centre, flat on the surface
            pet, GQs, n0 = [], [], 0
            for j in range(6):
                a_ = j * 2 * math.pi / 5
                rr = it["flower"]
                part_v = SV * (np.array([rr * 0.75, rr * 0.3, rr * 0.75]) if j < 5 else np.array([rr * 0.5, rr * 0.42, rr * 0.5]))
                part_v = part_v + (np.array([math.cos(a_), 0, math.sin(a_)]) * rr if j < 5 else np.array([0, rr * 0.2, 0]))
                pet.append(part_v)
                GQs.append(SQ + n0)
                n0 += len(SV)
            GV = np.concatenate(pet) * hs
            cols_f = np.concatenate([np.tile(lin(it["col"]), (5 * len(SV), 1)), np.tile(lin(it["col2"]), (len(SV), 1))])
            ob = new_obj(it["name"], GV @ Rm.T, np.concatenate(GQs), col, mat_surface("%s_%s" % (name, it["name"]), "skin"))
            fix_normals(ob)
            set_attr(ob, GV, cols_f)
            ob.parent, ob.location = att[it.get("part", "Head")], p
            continue
        mt = mat_gloss("%s_%s" % (name, it["name"]), it["col"], it.get("rough", 0.15)) if it.get("gloss", True) \
            else mat_surface("%s_%s" % (name, it["name"]), it.get("kind", "fur"), it["col"])
        ob = new_obj(it["name"], GV @ Rm.T, SQ, col, mt)
        fix_normals(ob)
        set_attr(ob, GV, np.ones((len(GV), 3)))
        ob.parent, ob.location = att[it.get("part", "Head")], p

    # ---- clothes: the body field pushed out, cut by a region; skinned like the body under them
    for g_ in spec.get("garments", []):
        sub = [q for q in prims[:n_base] if q.op == "add" and (q.tag in g_["over"] or q.part in g_["over"])]
        reg = g_.get("region", [])
        extra = g_.get("extra", [])
        th = g_.get("thick", 0.05)

        gf = cloth_field(g_)
        allp = sub + extra + g_.get("extra_after", [])
        glo = np.min([q.lo for q in allp], 0) - th - 0.05
        ghi = np.max([q.hi for q in allp], 0) + th + 0.05
        if g_.get("box"):
            glo, ghi = np.maximum(glo, g_["box"][0]), np.minimum(ghi, g_["box"][1])
        Dg, gx, gy, gz = grid_fn(gf, glo, ghi, g_.get("vox", 0.03))
        GV, GQ, GE = mesh_of(gf, Dg, gx, gy, gz)
        mt = mat_surface("%s_%s" % (name, g_["name"]), g_.get("kind", "cloth"))
        ob = new_obj(g_["name"], GV, GQ, col, mt)
        fix_normals(ob)
        GC = np.tile(lin(g_["col"]), (len(GV), 1))
        for q in g_.get("paints", []):
            a = smoothstep(q.edge, -q.edge, q.fn(GV)) * q.alpha
            GC = GC * (1 - a[:, None]) + q.col * a[:, None]
        set_attr(ob, GV, GC)
        # weights like the body's: which of the garment's own source shapes a point belongs to
        # (never "nearest body point": a skirt hem is nearest to a hanging hand)
        src = sub + extra + g_.get("extra_after", [])
        gd = np.stack([q.fn(GV) for q in src], 1)
        gm = np.exp(-(gd - gd.min(1, keepdims=True)) / 0.03)
        GW = np.zeros((len(GV), len(PARTS)))
        for i, q in enumerate(src):
            GW[:, PARTS.index(g_.get("rigid") or q.part)] += gm[:, i]
        GW /= GW.sum(1, keepdims=True)
        for _ in range(10):
            GW = 0.5 * GW + 0.5 * nb_mean(GW, GE, len(GV))
        GW /= GW.sum(1, keepdims=True)
        if g_.get("weights") == "skin":
            # the cloth moves exactly as the skin under it (mellow's jumper, 2026-12-23): each cloth point takes the
            # joint weights of the nearest skin points, looked up in the pose the body was meshed in (arms spread:
            # the hem is far from the hand there). Own weights from the source shapes left skin-coloured slits at
            # the armpit, because cloth and skin drew the border between arm and body at different places.
            from mathutils import kdtree
            kd_ = kdtree.KDTree(len(V_mesh))
            for i_, v_ in enumerate(V_mesh):
                kd_.insert(v_, i_)
            kd_.balance()
            GWs = np.zeros_like(GW)
            gn_ = grad(gf, GV)                                   # look straight down through the cloth, not sideways:
            gn_ /= np.maximum(np.linalg.norm(gn_, axis=1, keepdims=True), 1e-9)   # in a crease the nearest skin is the wrong part
            for i_, v_ in enumerate(GV - gn_ * th):                 # (kd-tree in Blender's own maths: no scipy there)
                for _co, j_, d_ in kd_.find_n(v_, 3):
                    GWs[i_] += Wt[j_] / (d_ + 0.01)
            GW = GWs / GWs.sum(1, keepdims=True)
            GW0_ = None
            for i_ in range(g_.get("weight_smooth", 1)):
                GW = 0.5 * GW + 0.5 * nb_mean(GW, GE, len(GV))
                if i_ == 2:
                    GW0_ = GW.copy()                       # (three rounds: the three-neighbour lookup alone is ragged)
            if g_.get("weight_smooth_top") and GW0_ is not None:      # smooth weights (a round sleeve when the arm lifts: skin-true
                t_ = smoothstep(*g_["weight_smooth_top"], GV[:, 2])[:, None]      # weights folded the armpit) only below this
                GW = GW * (1 - t_) + GW0_ * t_              # height: at the collar the cloth must stay on the head's skin
            GW /= GW.sum(1, keepdims=True)
            GW = neck_rule(GV, GW)
        for pn_ in g_.get("not_with", []):                       # parts this garment never follows (a jumper's hem
            GW[:, PARTS.index("Torso")] += GW[:, PARTS.index(pn_)]      # stays on the body when a leg swings)
            GW[:, PARTS.index(pn_)] = 0.0
        if g_.get("skirt_legs"):                                 # a skirt's front rides up on the thighs (sitting)
            f_ = (g_["skirt_legs"] * smoothstep(body_z(1.5), body_z(1.02), GV[:, 2])
                  * smoothstep(-0.2, 0.4, GV[:, 1]))
            sL = smoothstep(0.14, -0.14, GV[:, 0])
            if g_.get("skirt_sym"):          # every hem point follows BOTH thighs equally: in a run (one leg forward,
                sL = 0.5 + 0.0 * sL          # one back) the two pulls cancel and the hem stays whole; sitting it rides up
            jt_, jl_, jr_ = PARTS.index("Torso"), PARTS.index("Left Leg"), PARTS.index("Right Leg")
            give = GW[:, jt_] * f_
            GW[:, jl_] += give * sL
            GW[:, jr_] += give * (1 - sL)
            GW[:, jt_] -= give
        if SPREAD:                                               # sleeves come down with their arms
            ob.data.vertices.foreach_set("co", un_spread(GV, GW).ravel())
            ob.data.update()
            fix_normals(ob)
        set_weights(ob, GW)
        skin(ob)
        print("[k3d] %s %s: %d verts" % (name, g_["name"], len(GV)))

    # ---- save
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    old = os.path.join(d, "avatar.json")
    if os.path.exists(old) and json.load(open(old)).get("style") == "kids":      # keep the cast-2 avatar beside it
        os.replace(old, os.path.join(d, "avatar_cast2.json"))

    def bbox(mask):
        P = V[mask]
        return [P.min(0).tolist(), P.max(0).tolist()]
    hand = V[(Wt[:, PARTS.index("Right Arm")] > 0.5)]
    hz = float(hand[:, 2].min())
    fist = hand[hand[:, 2] < hz + 0.3].mean(0)
    av = dict(name=name, rig="R6", height=1.0, style="kids3d", blend="character.blend", pivots=PIV,
              parts={}, accessories=[],
              boxes={pn: bbox(Wt[:, PARTS.index(pn)] > 0.5) for pn in PARTS},
              fist=[float(fist[0]), float(fist[1]), hz],
              face=dict(spec.get("face", {}), lid_scale=round(min(1.0, math.degrees(math.atan(1.0 / EMBED)) / 60.0), 3)))
    if FR.get("seat_in"):                         # the engine rests a sitting friend on the corners of the part boxes. Round
        sx_, sy_, sz_ = FR["seat_in"]             # legs and a round seat do not fill them: the friend hung in the air. So the
        bs_ = av["boxes"]                         # boxes are this much smaller: legs in x and y (behind), the torso below
        for pn in ("Left Leg", "Right Leg"):
            bs_[pn] = [[bs_[pn][0][0] + sx_, bs_[pn][0][1] + sy_, bs_[pn][0][2]], [bs_[pn][1][0] - sx_] + list(bs_[pn][1][1:])]
        bs_["Torso"][0][2] += sz_
    if hm:                                        # the engine keeps "close" on under the shut-mouth patch
        av["face"]["mouth"] = "hinge"
    if flaps:                                     # secondary-motion hooks: vertex group = bone name, child of "parent"
        av["flaps"] = {fl["name"]: {k_: v for k_, v in fl.items() if k_ != "name"} for fl in flaps}
    json.dump(av, open(old, "w"), indent=1)
    os.makedirs(SPECS, exist_ok=True)
    json.dump(dict(name=name, role=spec["role"], style="kids3d", height=1.0),
              open(os.path.join(SPECS, name + ".json"), "w"), indent=2)
    for blk in (bpy.data.objects, bpy.data.meshes):
        for o in list(blk):
            if o.users == 0:
                blk.remove(o)
    bpy.context.preferences.filepaths.save_version = 0            # no .blend1 backups
    if RIM == "under":                            # ... and the lower lids lit like the cheek under them (see rim_kind)
        try:
            import soft_lower_lid
            print("[k3d] %s lower lids lit like the cheek: %d" % (name, soft_lower_lid.lids_like_cheek()))
        except Exception as e_:                    # the friend is still built: the lids keep the flat light
            print("[k3d] %s lower lids NOT relit: %r" % (name, e_))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, "character.blend"), compress=True)
    print("[k3d] built", name, "-", spec["role"])


# ------------------------------------------------------------------ shared anatomy

ARM_GAP = 0.09       # clearance of the groove the hanging arm lies in


def limbs(arm_r=0.235, leg_r=0.34, hand=(0.24, 0.27, 0.26), foot=(0.31, 0.44, 0.19), col=None, hand_col=None,
          foot_col=None, arm_out=0.47, toes=0, toe_col=None, leg_x=0.45, arm_len=None):
    """Arms with soft closed hands (three fingers and a thumb that lies on them), short legs with feet.
    Rest pose: arms hang a little outward. arm_len 1.08 (2026-12-23): raised hands reach past the big head.
    K3D_OLD_HANDS=1 builds the first mitten hands and arm length."""
    old = bool(os.environ.get("K3D_OLD_HANDS"))
    o_ = FR.get("limbs", {})                 # this friend's own limbs win over the design's call
    arm_r, leg_r, hand, foot = o_.get("arm_r", arm_r), o_.get("leg_r", leg_r), o_.get("hand", hand), o_.get("foot", foot)
    arm_out, leg_x, arm_len = o_.get("arm_out", arm_out), o_.get("leg_x", leg_x), o_.get("arm_len", arm_len)
    ball, ball_in, ankle_z, leg_top = (o_.get("ball", (0.3, 0.27, 0.27)), o_.get("ball_in", 0.1), o_.get("ankle_z", 0.3),
                                       o_.get("leg_top", 0.1))
    al = arm_len or (1.0 if old else 1.08)
    out = []
    for sx in (-1, 1):
        A, L = side(sx) + " Arm", side(sx) + " Leg"
        sh = np.array([sx * fv("sh_x"), 0.0, fv("sh_z")])
        el = sh + np.array([sx * arm_out * 0.55, 0.03, -0.46]) * al
        wr = sh + np.array([sx * arm_out, 0.09, -0.86]) * al
        hd = wr + np.array([sx * 0.03, 0.03, -0.16])
        out.append(ell(sh + np.array([-sx * ball_in, 0, 0.0]), ball, part="Torso", col=col, k=0.12,
                       tag="shoulder"))
        if not old and not os.environ.get("K3D_ARM_FUSED") and o_.get("groove", True):
            # the arm lies in its own groove (2026-12-23): below the armpit the body is carved back a little
            # round the hanging arm, so arm and flank are two skins. Fused, the skin between them stretched
            # into a big web when the arm went up.
            g0 = sh + (el - sh) * 0.42
            out += [cone(g0, el, arm_r + ARM_GAP, arm_r + ARM_GAP, op="sub", k=0.03),
                    cone(el, hd, arm_r + ARM_GAP, max(hand[0], hand[1]) + ARM_GAP * 0.8, op="sub", k=0.03)]
        out += [cone(sh, el, arm_r * 1.05, arm_r, part=A, col=col, k=0.1, tag="upperarm"),
                cone(el, wr, arm_r, arm_r * 0.98, part=A, col=col, k=0.06, tag="forearm")]
        out[-2].axis = (sh, el, arm_r)                       # build() cleans the shoulder weights along this line
        if old:
            out += [ell(hd, hand, rot=(0, sx * 12, 0), part=A, col=hand_col or col, k=0.07, tag="hand"),
                    cone(hd + np.array([-sx * 0.1, 0.12, 0.04]), hd + np.array([-sx * 0.24, 0.22, -0.05]), 0.1, 0.085,
                         part=A, col=hand_col or col, k=0.045, tag="hand")]
        elif o_.get("mitten"):
            # a soft round mitten paw (mellow, 2026-12-23: three finger pads on a short thick arm read as claws):
            # one round paw and a low thumb bump melted into it, no grooves
            hx, hy, hz = (v_ * float(o_["mitten"]) for v_ in hand)       # (mitten = its size against the fist's)
            out += [ell(hd + np.array([0, 0, 0.02]), (hx, hy, hz), rot=(0, sx * 10, 0), part=A,
                        col=hand_col or col, k=0.09, tag="hand"),
                    ell(hd + np.array([-sx * hx * 0.66, hy * 0.42, 0.03]), (hx * 0.4, hy * 0.42, hz * 0.5),
                        rot=(10, -sx * 10, sx * 25), part=A, col=hand_col or col, k=0.11, tag="hand")]
        else:
            hx, hy, hz = hand
            # a soft fist: palm, a thumb lying along the front inner side, three finger pads round the lower
            # outer front (the grooves between them show from the front, three-quarter and side)
            out += [ell(hd + np.array([0, 0, 0.03]), (hx * 0.92, hy * 0.9, hz * 0.9), rot=(0, sx * 12, 0), part=A,
                        col=hand_col or col, k=0.07, tag="hand"),
                    ell(hd + np.array([-sx * hx * 0.62, hy * 0.52, 0.0]), (hx * 0.4, hy * 0.42, hz * 0.6),
                        rot=(18, -sx * 10, sx * 30), part=A, col=hand_col or col, k=0.05, tag="hand")]
            for deg in (2, 48, 94):
                a_ = math.radians(deg)
                c = hd + np.array([sx * math.sin(a_) * hx * 0.6, math.cos(a_) * hy * 0.58, -hz * 0.42])
                out.append(ell(c, (hx * 0.41, hy * 0.38, hz * 0.6), rot=(0, 0, -sx * deg), part=A, col=hand_col or col,
                               k=0.022, tag="finger"))
        hp = np.array([sx * fv("hip_x"), 0.0, fv("hip_z")])
        if FR:                                   # a thick leg's round end must not go through the ground
            ankle_z = max(ankle_z, leg_r * 0.86 + 0.01)
        an = np.array([sx * leg_x, 0.02, ankle_z])
        out += [cone(hp + np.array([0, 0, leg_top]), an, leg_r * 1.05, leg_r * 0.86, part=L, col=col, k=0.1, tag="leg"),
                ell(np.array([sx * (leg_x + 0.02), 0.2, foot[2]]), foot, rot=(0, 0, -sx * 8), part=L,
                    col=foot_col or col, k=0.1, tag="foot")]
        for t in range(toes):
            o = t - (toes - 1) / 2
            out.append(ell((sx * (leg_x + 0.06) + o * 0.19, 0.2 + foot[1] * 0.84 - abs(o) * 0.06, foot[2] * 0.75),
                           (0.1, 0.12, 0.105), part=L, col=toe_col or foot_col or col, k=0.04, tag="foot"))
    return out


def arm_weights(Pt, Wm, axes):
    """Shoulder clean-up (2026-12-23): an arm's weight belongs to the arm tube. Flank and chest skin (or cloth)
    that surface smoothing gave to the arm goes back to the body, the tube itself goes fully to the arm, so a
    raised arm does not drag a plate of body with it and a sleeve turns with its arm."""
    Wm = Wm.copy()
    jt = PARTS.index("Torso")
    for (sh, el, r), ja in axes:
        d = (el - sh) / np.linalg.norm(el - sh)
        v = Pt - sh
        sl = v @ d
        rho = np.linalg.norm(v - np.outer(sl, d), axis=1)
        tube = smoothstep(r * 1.9, r * 1.3, rho)
        geo = tube * smoothstep(-0.16, 0.14, sl)
        zone = smoothstep(0.62, 0.42, sl) * smoothstep(-0.7, -0.4, sl)        # only round the shoulder, not the hand
        new = np.clip(np.maximum(Wm[:, ja] * tube * smoothstep(-0.3, 0.0, sl), geo), 0, 1)
        new = zone * new + (1 - zone) * Wm[:, ja]
        rest = Wm.sum(1) - Wm[:, ja]
        Wm[:, jt] += np.maximum(Wm[:, ja] - new, 0)                           # what the arm gives up goes to the body
        Wm[:, ja] = new
        oth = [j for j in range(Wm.shape[1]) if j != ja]
        tot = Wm[:, oth].sum(1)
        sc = np.where(tot > 1e-9, np.maximum(1 - new, 0) / np.maximum(tot, 1e-9), 0)
        Wm[:, oth] *= sc[:, None]
        lone = (tot <= 1e-9) & (new < 1)
        Wm[lone, jt] = 1 - new[lone]
    return Wm


def neck(r=0.4, **kw):
    """A short thick neck so the head never sits on a stick."""
    o_ = FR.get("neck")
    if o_:                                        # this friend's own neck: (y, z) of both ends and the two radii
        return [cone((0, o_["y0"], o_["z0"]), (0, o_["y1"], o_["z1"]), o_["r0"], o_["r1"], part="Torso", k=o_.get("k", 0.15),
                     tag="neck", **kw)]
    return [cone((0, 0.0, 2.3), (0, 0.04, 2.9), r, r * 1.1, part="Torso", k=0.15, tag="neck", **kw)]


def blush(x, y, z, col="#FF8FA0", a=0.5, r=(0.2, 0.25, 0.13)):
    return [ell((sx * x, y, z), r, op="paint", col=col, edge=0.1, alpha=a, part="Head") for sx in (-1, 1)]


def hpaint(c, r, col, edge=0.05, alpha=1.0, rot=(0, 0, 0)):
    """A painted patch on the head (scaled together with it)."""
    return ell(c, r, rot=rot, op="paint", col=col, edge=edge, alpha=alpha, part="Head")


# ------------------------------------------------------------------ each friend's own body (K3D_BODY=1)
# Step 1 of the body types (2026-12-23, studio/study/2026-12-23-body-types.md): only the bare grey body is designed.
# Keys: sh_x sh_z (shoulder joint), hip_x hip_z (hip joint), head_z (neck joint), top_z; torso = (centre, radii, blend)
# shapes in place of the design's three; limbs / neck = values for limbs() and neck(); head = scale on top of the
# design's head scale and a shift; map = how wide and deep the torso is against the shared one (for bp()).
BODY = {
    # healthy middle: the frame, legs and hips stay (the run is approved); the belly sits a little less forward
    # and the chest is a little fuller
    "nubi": dict(
        torso=[((0, 0.02, 1.5), (0.7, 0.6, 0.8), 0.1), ((0, 0.10, 1.38), (0.6, 0.53, 0.55), 0.2),
               ((0, 0.03, 2.16), (0.53, 0.46, 0.44), 0.25)],
        limbs=dict(groove=False, spread=40)),          # arms baked spread like moko's (wings and torn bits at 90 / 150)
    # small chubby pear: narrow round shoulders, widest low at the hips, very short thick legs, feet wide apart
    "moko": dict(
        sh_x=0.51, sh_z=1.88, hip_x=0.50, hip_z=0.70, head_z=2.25,
        torso=[((0, 0.04, 1.10), (1.0, 0.84, 0.53), 0.1), ((0, 0.24, 1.12), (0.76, 0.72, 0.54), 0.3),
               ((0, 0.02, 1.54), (0.52, 0.5, 0.5), 0.4), ((0, 0.0, 1.88), (0.37, 0.33, 0.34), 0.25)],
        limbs=dict(arm_r=0.27, leg_r=0.43, hand=(0.26, 0.29, 0.27), foot=(0.37, 0.46, 0.2), arm_len=0.78, arm_out=0.72,
                   leg_x=0.54, ball=(0.28, 0.26, 0.26), groove=False, spread=50),
        neck=dict(y0=0.0, z0=1.98, y1=0.04, z1=2.58, r0=0.42, r1=0.46),
        head=dict(shift=(0, 0, -0.30)), map=dict(wx=1.25, wy=1.28),
        tail=dict(pts=((0, -0.5, 1.04), (0, -1.22, 0.62), (0, -1.66, 0.8)), r=(0.46, 0.28, 0.11),
                  plates=((1.92, 0.16), (1.64, 0.17), (1.34, 0.16)))),
    # smallest and slim: small sloping shoulders, fine arms and legs, feet together, leaning a little forward
    "lolo": dict(
        sh_x=0.42, sh_z=2.0, hip_x=0.31, hip_z=0.79, head_z=2.48,
        torso=[((0, 0.03, 1.40), (0.52, 0.46, 0.75), 0.1), ((0, 0.09, 1.18), (0.58, 0.5, 0.5), 0.25),
               ((0, 0.05, 2.0), (0.33, 0.31, 0.4), 0.3)],
        limbs=dict(arm_r=0.165, leg_r=0.235, hand=(0.19, 0.215, 0.21), foot=(0.25, 0.37, 0.165), arm_len=1.08,
                   arm_out=0.46, leg_x=0.32, ball=(0.2, 0.19, 0.2), ball_in=0.08, groove=False,
                   spread=40),
        neck=dict(y0=0.04, z0=2.1, y1=0.06, z1=2.8, r0=0.30, r1=0.33),
        head=dict(shift=(0, 0.04, -0.07)), map=dict(wx=0.74, wy=0.78), tail_scale=0.74, tail_move=(0, 0.06, 0.04), tail_yaw=30,
        cloth=dict(flare=0.88, skirt_legs=0.28, skirt_sym=True, hide_skin=0.04)),
    # long and lean: straight shoulders a little wider than the hips, long legs, long arms, the long neck
    "tali": dict(
        sh_x=0.58, sh_z=2.49, hip_x=0.30, hip_z=1.20, head_z=2.80,
        torso=[((0, 0.02, 1.85), (0.52, 0.45, 0.76), 0.1), ((0, 0.08, 1.69), (0.46, 0.42, 0.5), 0.2),
               ((0, 0.0, 2.47), (0.44, 0.36, 0.36), 0.25)],
        limbs=dict(arm_r=0.18, leg_r=0.26, hand=(0.2, 0.23, 0.22), foot=(0.26, 0.38, 0.18), arm_len=1.4, arm_out=0.34,
                   leg_x=0.31, ball=(0.24, 0.22, 0.22), ball_in=0.08),
        head=dict(shift=(0, 0, 0.14)), map=dict(wx=0.76, wy=0.76), neck_r=(0.36, 0.34, 0.31, 0.28),
        tail_move=(0, 0.06, 0.33), tail_side=True, mane=True, cloth=dict(flare=0.8, hem=-0.12, skirt_legs=0.28, skirt_sym=True, hide_skin=0.04)),
    # biggest round barrel: widest at the middle of the belly, broad sturdy shoulders, feet firmly under them
    "mellow": dict(
        sh_x=1.0, sh_z=2.30, hip_x=0.56, hip_z=0.78, head_z=2.77,
        torso=[((0, 0.04, 1.62), (1.14, 0.96, 0.98), 0.1), ((0, 0.10, 1.50), (1.06, 0.92, 0.72), 0.2),
               ((0, 0.03, 2.24), (1.0, 0.80, 0.62), 0.3)],
        limbs=dict(arm_r=0.32, leg_r=0.45, hand=(0.31, 0.34, 0.32), foot=(0.42, 0.54, 0.22), arm_len=1.13, arm_out=0.45,
                   leg_x=0.58, ball=(0.36, 0.33, 0.33), ball_in=0.12, groove=False, spread=45),
        neck=dict(y0=-0.08, z0=2.4, y1=-0.04, z1=3.0, r0=0.76, r1=0.78),
        head=dict(scale=1.14, shift=(0, 0.06, 0.22)), map=dict(wx=1.5, wy=1.5),
        face2=dict(eye_z=3.68, eye_x=0.58, eye_r=0.21, follow=1.0, flat=0.42, lid_drop=-6, bridge_w=0.26,
                   pad=(0.38, 0.3, 3.7, 0.44), flower=(0.3, 0, 4.0))),          # for the look team's head (tools/kids_3d_toon.py mellow2)
    # ---- film 2 "One Sled, Three Friends" (2026-12-24): three more body types, each unlike the five above
    # quick and sporty: shoulders wider than the hips, a short chest, long legs, a little taller than nubi
    "tavi": dict(
        sh_x=0.62, sh_z=2.36, hip_x=0.36, hip_z=1.0, head_z=2.7,
        torso=[((0, 0.02, 1.7), (0.6, 0.52, 0.7), 0.1), ((0, 0.09, 1.52), (0.5, 0.46, 0.46), 0.2),
               ((0, 0.03, 2.3), (0.52, 0.43, 0.4), 0.25)],
        limbs=dict(arm_r=0.2, leg_r=0.27, hand=(0.22, 0.25, 0.24), foot=(0.28, 0.42, 0.18), arm_len=1.18, arm_out=0.4,
                   leg_x=0.37, ball=(0.27, 0.25, 0.25), groove=False, spread=40),
        neck=dict(y0=0.0, z0=2.42, y1=0.04, z1=3.05, r0=0.35, r1=0.39),
        head=dict(shift=(0, 0, 0.15)), map=dict(wx=0.86, wy=0.88), rim="low"),
    # tiny round egg: one round body with no waist, thin legs right at the bottom, small low wings
    "pipo": dict(
        sh_x=0.52, sh_z=1.74, hip_x=0.3, hip_z=0.5, head_z=2.04,
        torso=[((0, 0.02, 1.12), (0.74, 0.68, 0.66), 0.1), ((0, 0.13, 1.0), (0.68, 0.62, 0.5), 0.2),
               ((0, 0.0, 1.7), (0.47, 0.42, 0.36), 0.25)],
        limbs=dict(arm_r=0.2, leg_r=0.15, foot=(0.28, 0.4, 0.15), arm_len=0.8, arm_out=0.62, leg_x=0.31,
                   ball=(0.25, 0.23, 0.23), ball_in=0.08, groove=False, spread=45),
        neck=dict(y0=0.0, z0=1.78, y1=0.04, z1=2.36, r0=0.4, r1=0.43),
        head=dict(scale=0.92, shift=(0, 0, -0.51)), map=dict(wx=1.02, wy=1.06), rim="low"),
    # small soft bean: narrow sloping shoulders, a long back, a little low belly, short legs
    "miso": dict(
        sh_x=0.5, sh_z=2.06, hip_x=0.36, hip_z=0.66, head_z=2.4,
        torso=[((0, 0.02, 1.36), (0.6, 0.52, 0.74), 0.1), ((0, 0.12, 1.14), (0.58, 0.52, 0.46), 0.25),
               ((0, 0.02, 2.04), (0.4, 0.36, 0.38), 0.3)],
        limbs=dict(arm_r=0.19, leg_r=0.3, hand=(0.21, 0.24, 0.23), foot=(0.29, 0.4, 0.18), arm_len=0.98, arm_out=0.44,
                   leg_x=0.38, ball=(0.23, 0.21, 0.22), ball_in=0.08, groove=False, spread=40),
        neck=dict(y0=0.0, z0=2.1, y1=0.04, z1=2.76, r0=0.33, r1=0.36),
        head=dict(shift=(0, 0, -0.15)), map=dict(wx=0.88, wy=0.9), rim="low"),
    # ---- film 3 "Stop, Cookie, Stop!" (2026-12-25): two more, each unlike the eight above
    # little sturdy block: small, broad shoulders as wide as the tummy, no waist, a low round seat, short legs, big feet;
    # the arched spiny back behind; arms long enough to bring food to the long snout
    "tori": dict(
        sh_x=0.7, sh_z=1.94, hip_x=0.38, hip_z=0.7, head_z=2.3,
        torso=[((0, -0.02, 1.36), (0.76, 0.58, 0.7), 0.1), ((0, 0.16, 1.24), (0.66, 0.5, 0.5), 0.25),
               ((0, -0.04, 0.86), (0.52, 0.5, 0.36), 0.2),         # a low round seat: it rests on the ground when he sits
               ((0, 0.0, 1.88), (0.66, 0.46, 0.44), 0.28)],
        limbs=dict(arm_r=0.21, leg_r=0.29, hand=(0.22, 0.25, 0.24), foot=(0.34, 0.46, 0.19), arm_len=1.18, arm_out=0.46,
                   leg_x=0.43, ball=(0.25, 0.23, 0.24), ball_in=0.08, groove=False, spread=45),
        neck=dict(y0=0.0, z0=2.0, y1=0.04, z1=2.62, r0=0.38, r1=0.41),
        head=dict(scale=0.95, shift=(0, 0, -0.27)), map=dict(wx=1.03, wy=0.97), rim="wide", lid_tilt=16, seat_in=(0.075, 0.09, 0.115)),
    # a cloud on slender legs: small narrow shoulders, everything wide is the wool round the hips, thin arms and legs
    "somi": dict(
        sh_x=0.5, sh_z=2.2, hip_x=0.32, hip_z=0.93, head_z=2.53,
        torso=[((0, 0.02, 1.55), (0.52, 0.47, 0.66), 0.1), ((0, 0.05, 1.32), (0.58, 0.53, 0.42), 0.25),
               ((0, 0.02, 2.14), (0.39, 0.35, 0.38), 0.28)],
        limbs=dict(arm_r=0.175, leg_r=0.225, hand=(0.205, 0.235, 0.225), foot=(0.27, 0.38, 0.18), arm_len=1.08, arm_out=0.8,
                   leg_x=0.34, ball=(0.22, 0.2, 0.21), ball_in=0.08, groove=False, spread=45),
        neck=dict(y0=0.0, z0=2.24, y1=0.04, z1=2.88, r0=0.33, r1=0.36),
        wool=dict(c=(0, -0.03, 1.38), r=(0.9, 0.86, 0.5), z=(-0.9, 0.46), bob=0.24, tail=(0, -1.12, 1.4)),
        head=dict(shift=(0, 0, -0.02)), map=dict(wx=0.84, wy=0.86), rim="wide", lid_tilt=16, brow_lean=30, seat_in=(0.02, 0.05, 0.085)),
}


# The hinged mouth (K3D_HINGE, tools/k3d_hinge.py) of the friends whose spec does not carry the numbers itself
# (nubi's are in its spec). hinge = (y, z) of the jaw's axis in design units, under the ear: as far above the lip
# line as 0.27 x the distance from the axis to the lips, like nubi's. Everything else is nubi's (build 2).
HINGE = dict(tali=dict(hinge=(0.0, 4.0), tongue=(0.52, 0.17, 0.085), mound=True),      # (her tongue was a flat disc: 0.15, 0.05)
             moko=dict(hinge=(0.0, 3.32)), mellow=dict(hinge=(0.0, 3.24)),
             lolo=dict(hinge=(0.0, 3.33)),
             tavi=dict(hinge=(0.0, 3.37)), miso=dict(hinge=(0.0, 3.28)),    # film 2 (pipo: in its spec)
             tori=dict(hinge=(0.0, 3.41)), somi=dict(hinge=(0.0, 3.28)))   # film 3
# (bomi: no hinge yet. Tried 2026-12-29 at (0.0, 3.19): two points of the tongue were tied to the underside of the trunk,
# a pink thread from the mouth to the trunk in every pose. He keeps the bowl mouth of his first model.)


# ------------------------------------------------------------------ the four friends

def nubi():
    """Cream puppy: floppy caramel ears, a caramel patch over one eye, red knitted scarf, mustard overall shorts."""
    cream, car, pad, white = "#F8E4C4", "#D08A52", "#F2B0A0", "#FCF2E2"
    P = torso_of([ell((0, 0.02, 1.5), (0.7, 0.6, 0.8), part="Torso", tag="torso"),
                  ell((0, 0.14, 1.38), (0.6, 0.55, 0.55), part="Torso", k=0.2, tag="torso"),
                  ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso")])
    P += [  # head: a wide soft skull, chubby cheeks, a short muzzle
         ell((0, 0.0, 3.46), (1.1, 0.98, 0.95), part="Head", k=0.1, tag="head"),
         ell((0, 0.2, 3.1), (0.95, 0.72, 0.56), part="Head", k=0.25, tag="head"),
         ell((0, 0.8, 3.1), (0.46, 0.4, 0.33), part="Head", k=0.22, tag="muzzle")]
    if os.environ.get("NUBI_MUZZLE") == "round":      # a trial, not the standard: see studio/reviews
        # the muzzle (2026-12-23): short, round and soft. Two pads under the nose make the upper lip, a small
        # round chin sits under and BEHIND them, and the mouth lies in the fold between (it was one wedge that
        # fell straight back to the neck, with the mouth cut into its underside).
        P[-1] = ell((0, 0.78, 3.13), (0.46, 0.4, 0.31), part="Head", k=0.16, tag="muzzle")
        P += [ell((sx * 0.17, 0.93, 3.04), (0.25, 0.27, 0.21), part="Head", k=0.1, tag="muzzle") for sx in (-1, 1)]
        P += [ell((0, 0.7, 2.8), (0.33, 0.3, 0.2), part="Head", k=0.12, tag="muzzle")]
    ear_in, ear_paints = "#EDB184", []
    EAR = {1: dict(pts=[(0.7, -0.08, 3.98), (0.89, -0.06, 4.07), (1.07, -0.02, 3.96), (1.2, 0.03, 3.71),
                        (1.27, 0.07, 3.42), (1.29, 0.1, 3.14), (1.26, 0.12, 2.9)],
                   kw=dict(width=((0, 0.23), (0.68, 0.37)), phi=(10, 45), cup=0.14, lip=0.08, lip_at=0.5)),
           -1: dict(pts=[(-0.7, -0.08, 3.97), (-0.9, -0.06, 4.05), (-1.08, -0.01, 3.93), (-1.22, 0.05, 3.68),
                         (-1.3, 0.1, 3.38), (-1.33, 0.14, 3.1), (-1.32, 0.17, 2.85)],
                    kw=dict(width=((0, 0.23), (0.7, 0.38)), phi=(10, 50), cup=0.13, lip=0.1, lip_at=0.5))}
    for sx in (-1, 1):
        P += [ell((sx * 0.62, 0.45, 3.02), (0.42, 0.4, 0.36), part="Head", k=0.22, tag="head"),     # cheeks
              ]
        if os.environ.get("NUBI_EARS") == "bun":          # the first ears (until 2026-12-22): two round drops
            P += [ell((sx * 0.86, -0.05, 4.02), (0.3, 0.3, 0.24), part="Head", col=car, k=0.14, tag="ear"),
                  ell((sx * 1.2, -0.02, 3.52), (0.2, 0.36, 0.62), rot=(4, sx * 13, sx * 8), part="Head", col=car,
                      k=0.16, tag="ear")]
            continue
        # CEO request (2026-12-22): natural floppy ears. A thin leaf grows out of the upper side of the head from
        # a soft low mound, lifts a little (the fold at the root), turns over and falls along the cheek; narrow
        # at the root, widest in the lower third, round tip, front edge curled out so the lighter inner side
        # shows. The left ear (x < 0) hangs a touch lower and more open than the right one.
        e_ = EAR[sx]
        P += [ell((sx * 0.9, -0.06, 4.0), (0.3, 0.255, 0.13), rot=(0, sx * 44, 0), part="Head", col=car, k=0.16,
                  tag="ear"),
              ell((sx * 1.1, -0.1, 3.86), (0.1, 0.2, 0.2), rot=(0, sx * 20, 0), part="Head", col=car, k=0.12,
                  tag="ear"),                                  # fills the gap under the fold (seen from behind)
              leaf(e_["pts"], sx=sx, part="Head", col=car, k=0.05, tag="ear", thick=(0.085, 0.058),
                   name="Right Ear" if sx > 0 else "Left Ear", **e_["kw"])]
        ear_paints.append(leaf(e_["pts"], sx=sx, part="Head", op="paint", col=ear_in, edge=0.012, alpha=0.95,
                               shift=0.6, inset=0.035, grow=0.78, t_from=0.26, u_from=-0.75, wrap=0.6,
                               **e_["kw"]))
    P += limbs(col=None) + neck(0.38)
    # the tail (2026-12-22): grows out of the back through the shorts, slim, tapering, curving up;
    # caramel from the root, set just under the waistband, leaning a little to one side. NUBI_TAIL=stick builds the first one (a straight brown cone)
    TAIL = [(0, -0.3, 1.36), (0, -0.6, 1.35), (0.06, -0.84, 1.43), (0.2, -0.97, 1.63), (0.36, -0.97, 1.84),
            (0.47, -0.88, 1.97)]
    TAIL = [bp(p_) for p_ in TAIL]
    if os.environ.get("NUBI_TAIL") == "stick":
        P += [cone((0, -0.5, 1.05), (0, -0.92, 1.5), 0.15, 0.1, part="Torso", col=car, k=0.1, tag="tail")]
    else:
        P += [tube(TAIL, (0.175, 0.16, 0.135, 0.115, 0.095, 0.07), part="Torso", col=car, k=0.05, tag="tail", name="Tail",
                   t0=0.3)]
    paints = [ell((0, 0.5, 1.42), (0.5, 0.4, 0.58), op="paint", col=white, edge=0.08, alpha=0.9),
              hpaint((0.5, 0.9, 3.56), (0.44, 0.5, 0.47), car, 0.11, 0.9, rot=(0, 15, 0)),            # eye patch
              hpaint((0, 1.0, 3.04), (0.5, 0.5, 0.36), white, 0.08, 0.9)]
    paints += blush(0.84, 0.82, 3.12) + ear_paints
    if os.environ.get("NUBI_TAIL") != "stick":            # caramel all round the root: no skin colour at the tail
        paints.append(tube(TAIL, (0.3, 0.27, 0.22, 0.2, 0.18, 0.15), op="paint", col=car, edge=0.02))
    for sx in (-1, 1):
        paints += [ell((sx * 0.47, 0.3, 0.0), (0.16, 0.2, 0.06), op="paint", col=pad, edge=0.02)]
    scarf = dict(name="scarf", kind="knit", col="#E2413C", over=[], vox=0.03,
                 extra=[torus((0, 0.02, 2.5), 0.47, 0.17, rot=(-6, 0, 0), scale=(1.0, 0.92, 0.95), k=0.0),
                        ell((-0.34, 0.5, 2.42), (0.17, 0.15, 0.16), k=0.06),
                        cone((-0.36, 0.56, 2.36), (-0.44, 0.66, 1.78), 0.15, 0.17, flat=(1, 0.5, 1), k=0.08),
                        cone((-0.3, 0.52, 2.38), (-0.12, 0.7, 2.0), 0.13, 0.15, flat=(1, 0.5, 1), k=0.06)],
                 paints=[ell((-0.44, 0.68, 1.72), (0.3, 0.3, 0.07), op="paint", col="#FFF3E0", edge=0.01),
                         ell((-0.12, 0.72, 1.95), (0.3, 0.3, 0.06), op="paint", col="#FFF3E0", edge=0.01)])
    # CEO request (2026-12-21): nubi gets clothes. Short mustard overall shorts with a round bib, a cream chest
    # pocket and two cream buttons (shorter and rounder than moko's blue overalls); the red scarf stays on top
    mustard, seam, pcream = "#E8B13A", "#C58F22", "#FFF4D6"
    shorts = dict(
        name="shorts", kind="cloth", col=mustard, over=["torso", "leg"], thick=0.055,
        region=[union(box((0, 0, 1.1), (1.2, 1.2, 0.5), 0.06),                                  # shorts + waist
                      box((0, 0.5, 1.8), (0.52, 0.5, 0.38), 0.24),                               # round bib
                      box((0, -0.5, 1.78), (0.3, 0.5, 0.26), 0.16),                              # back panel
                      box((0.34, 0.0, 2.25), (0.085, 1.2, 0.5), 0.04),                           # straps
                      box((-0.34, 0.0, 2.25), (0.085, 1.2, 0.5), 0.04), k=0.04, op="add"),
                box((0, 0, 0.34), (1.5, 1.5, 0.36), 0.02, op="sub", k=0.03),                     # short legs
                (cone((0, -0.42, 1.0), (0, -0.98, 1.56), 0.21, 0.17, op="sub", k=0.03)           # a hole for the tail
                 if os.environ.get("NUBI_TAIL") == "stick" else
                 tube(TAIL, (0.165, 0.15, 0.125, 0.105, 0.085, 0.06), op="sub", k=0.0))],   # the cloth closes on the tail
        extra_after=[box((0.13, 0.69, 1.74), (0.19, 0.08, 0.13), 0.05, k=0.03),                 # chest pocket (clear of the scarf end)
                     torus((0.0, -0.66, 1.36), 0.2, 0.05, rot=(90, 0, 0), k=0.07)],              # cloth gathered round the tail
        paints=[box((0.13, 0.8, 1.74), (0.21, 0.22, 0.15), 0.01, op="paint", col=pcream, edge=0.01),
                box((0, 0, 1.5), (1.2, 1.2, 0.03), 0.01, op="paint", col=seam, edge=0.01),
                box((0, 0, 0.74), (1.2, 1.2, 0.045), 0.01, op="paint", col=seam, edge=0.01)],
        box=((-1.3, -1.0, 0.4), (1.3, 1.2, 2.8)))
    rigid = [dict(name="nose", pos=(0, 0, 3.24), on_surface=True, lift=-0.02, r=(0.15, 0.09, 0.105), col="#2B1B1E")]
    rigid += [dict(name="button_%d" % i, pos=(sx * 0.33, 0.6, 2.0), on_surface=True, lift=0.07, r=(0.075, 0.035, 0.075),
                   col=pcream, part="Torso", rough=0.3) for i, sx in enumerate((-1, 1))]
    return dict(role="kids cast 3: cream puppy (bouncy, brave)", main=cream, surface="fur", prims=P, paints=paints,
                eyes=dict(x=0.52, z=3.56, r=0.31, iris="#2F7FD6"),
                brow=dict(col="#A9683A"),
                mouth=(dict(z=2.93, W=0.27, H=0.14, D=0.3, curve=0.1, hinge=dict(hinge=(0.0, 3.3)))     # hinge: K3D_HINGE
                       if os.environ.get("NUBI_MUZZLE") != "round" else
                       dict(z=2.9, W=0.3, H=0.11, D=0.3, curve=0.13, line_w=1.3)),
                rigid=rigid,
                garments=[shorts, scarf])


def moko():
    """Mint baby dinosaur: blunt snout, coral back plates, thick short tail, three-toed feet, blue overalls."""
    mint, coral, belly, dark = "#7FD8B4", "#FF8870", "#FFF2C2", "#4FB890"
    P = torso_of([ell((0, 0.02, 1.48), (0.74, 0.64, 0.8), part="Torso", tag="torso"),
                  ell((0, 0.2, 1.32), (0.64, 0.58, 0.56), part="Torso", k=0.2, tag="torso"),          # round tummy
                  ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso")])
    torso_f = (lambda p, T=list(P): field(T, p))                                # noqa: E731
    P += [  # head: tall dome, wide jaw, short blunt snout
         ell((0, -0.05, 3.52), (1.02, 0.95, 0.9), part="Head", k=0.1, tag="head"),
         ell((0, 0.25, 3.08), (0.92, 0.8, 0.55), part="Head", k=0.28, tag="head"),
         ell((0, 0.78, 3.08), (0.62, 0.5, 0.4), part="Head", k=0.25, tag="muzzle")]
    for sx in (-1, 1):
        P += [ell((sx * 0.6, 0.4, 3.0), (0.4, 0.42, 0.36), part="Head", k=0.22, tag="head"),
              # nostrils rise out of the top of the snout as two low mounds (they were two beads)
              ell((sx * 0.21, 1.1, 3.31), (0.15, 0.17, 0.11), part="Head", k=0.13, tag="muzzle")]
    # back plates (2026-12-23): one ridge from the crown to the tail tip. Each plate has a broad base that melts
    # into the next one over a low coral keel, and the sizes rise and fall along the line (no stuck-on cones)
    hc, hr = np.array([0, -0.05, 3.52]), np.array([1.02, 0.95, 0.9])
    for deg, hgt, r in ((4, 0.27, 0.19), (27, 0.36, 0.22), (50, 0.4, 0.23), (73, 0.36, 0.22), (95, 0.28, 0.19),
                        (114, 0.2, 0.16)):
        a_ = math.radians(deg)
        nrm = np.array([0, -math.sin(a_) / hr[1], math.cos(a_) / hr[2]])
        nrm /= np.linalg.norm(nrm)
        pt = hc + np.array([0, -math.sin(a_) * hr[1], math.cos(a_) * hr[2]])
        lean = np.array([0, -math.cos(a_), -math.sin(a_)]) * 0.07          # tips lean a little down the back
        P.append(cone(pt - nrm * 0.12, pt + nrm * hgt + lean, r, 0.06, flat=(0.4, 1, 1), part="Head", col=coral,
                      k=0.07, tag="plate"))
    for i_ in range(12):                                                   # the keel under the head plates
        a_ = math.radians(2 + i_ * 10.5)
        pt = hc + np.array([0, -math.sin(a_) * hr[1], math.cos(a_) * hr[2]])
        P.append(ell(pt, (0.06, 0.12, 0.12), part="Head", col=coral, k=0.08, tag="plate"))
    if FR.get("tail"):
        # his own body (2026-12-23): the back plates sit on the new back (found on the torso shapes), and the tail
        # grows thick out of the wide hips, low, and thins to the tip
        ys_ = np.linspace(0.0, -1.6, 321)
        for i_, (z, r) in enumerate(FR["tail"]["plates"]):
            y = float(ys_[np.argmax(torso_f(np.stack([np.zeros(321), ys_, np.full(321, z)], 1)) > 0)])
            P.append(cone((0, y + 0.12, z), (0, y - 0.3, z + (0.12, 0.07, 0.02)[min(i_, 2)]), r, 0.055, flat=(0.4, 1, 1),
                          part="Torso", col=coral, k=0.07, tag="plate"))
        (t0, t1, t2), (r0, r1, r2) = FR["tail"]["pts"], FR["tail"]["r"]
        t0, t1, t2 = np.array(t0, float), np.array(t1, float), np.array(t2, float)
        P += [cone(t0, t1, r0, r1, part="Torso", k=0.2, tag="tail"), cone(t1, t2, r1, r2, part="Torso", k=0.1, tag="tail")]
        for (seg, u, r) in (((t0, t1), 0.55, 0.15), ((t1, t2), 0.12, 0.12), ((t1, t2), 0.62, 0.09)):
            c = seg[0] + (seg[1] - seg[0]) * u
            rad = (r0 + (r1 - r0) * u) if seg[0] is t0 else (r1 + (r2 - r1) * u)
            P.append(cone(c + np.array([0, 0, rad - 0.08]), c + np.array([0, -0.14, rad + 0.2 * r / 0.15]), r, 0.045,
                          flat=(0.4, 1, 1), part="Torso", col=coral, k=0.06, tag="plate"))
    else:
        for (y, z, ty, tz, r) in ((-0.5, 2.22, -0.82, 2.36, 0.17), (-0.6, 1.9, -0.93, 1.98, 0.17),
                                  (-0.64, 1.58, -0.95, 1.6, 0.16)):
            P.append(cone((0, y, z), (0, ty, tz), r, 0.055, flat=(0.4, 1, 1), part="Torso", col=coral, k=0.07,
                          tag="plate"))
        P += [cone((0, -0.4, 1.05), (0, -1.05, 0.72), 0.36, 0.24, part="Torso", k=0.16, tag="tail"),
              cone((0, -1.05, 0.72), (0, -1.5, 0.92), 0.24, 0.1, part="Torso", k=0.1, tag="tail"),
              cone((0, -0.78, 1.0), (0, -0.92, 1.26), 0.15, 0.05, flat=(0.4, 1, 1), part="Torso", col=coral, k=0.07,
                   tag="plate"),
              cone((0, -1.08, 0.9), (0, -1.26, 1.1), 0.12, 0.045, flat=(0.4, 1, 1), part="Torso", col=coral, k=0.06,
                   tag="plate"),
              cone((0, -1.32, 0.9), (0, -1.46, 1.05), 0.09, 0.04, flat=(0.4, 1, 1), part="Torso", col=coral, k=0.05,
                   tag="plate")]
    P += limbs(arm_r=0.24, leg_r=0.35, foot=(0.33, 0.42, 0.2), toes=3, toe_col="#FFF6DC") + neck(0.4)
    paints = [ell((0, 0.55, 1.38), (0.52, 0.45, 0.62), op="paint", col=belly, edge=0.05)]
    paints += blush(0.86, 0.75, 3.08, "#FF8A9A", 0.42)
    for sx in (-1, 1):
        paints.append(hpaint((sx * 0.21, 1.22, 3.33), (0.04, 0.12, 0.032), "#2E7F66", 0.012))
        for (x, y, z, r) in ((0.72, 0.1, 4.12, 0.09), (0.5, 0.32, 4.3, 0.06), (0.9, -0.2, 3.95, 0.07)):
            paints.append(hpaint((sx * x, y, z), (r * 1.6,) * 3, dark, 0.015, 0.75))                  # freckle spots
        for (x, y, z, r) in ((0.55, -0.5, 2.0, 0.07), (0.66, -0.3, 1.2, 0.09)):
            paints.append(ell((sx * x, y, z), (r * 1.6,) * 3, op="paint", col=dark, edge=0.015, alpha=0.75))
    denim, stitch = "#4E79C9", "#F7C948"
    overalls = dict(
        name="overalls", kind="cloth", col=denim, over=["torso", "leg"], thick=0.055,
        region=[union(box((0, 0, 1.2), (1.2, 1.2, 0.62), 0.06),                                 # shorts + waist
                      box((0, 0.5, 1.95), (0.36, 0.5, 0.3), 0.1),                                # bib
                      box((0, -0.5, 1.9), (0.34, 0.5, 0.25), 0.1),                               # back panel
                      box((0.2 if FR else 0.3, 0.0, 2.3), (0.085, 1.2, 0.5), 0.04),              # straps over the shoulders
                      box((-0.2 if FR else -0.3, 0.0, 2.3), (0.085, 1.2, 0.5), 0.04), k=0.04, op="add"),   # (his own: narrower)
                box((0, 0, 0.2), (1.5, 1.5, 0.36), 0.02, op="sub", k=0.03)],
        extra_after=[box((0, 0.74, 1.74), (0.2, 0.08, 0.14), 0.05, k=0.03)],                   # pocket
        paints=[box((0, 0, 1.78), (1.2, 1.2, 0.035), 0.01, op="paint", col="#3B62AE", edge=0.01),
                box((0, 0, 0.6), (1.2, 1.2, 0.05), 0.01, op="paint", col="#3B62AE", edge=0.01)],
        box=((-1.3, -1.0, 0.4), (1.3, 1.2, 2.8)))
    if FR:      # his own body has no neck: the shared straps ended under the chin as two points. Here they run from
        # the bib's corners over the shoulder balls down to the back panel (own places, so not moved by fit_clothes)
        r0 = overalls["region"][0] = union(
            fit_shape(union(box((0, 0, 1.2), (1.2, 1.2, 0.62), 0.06), box((0, 0.5, 1.95), (0.36, 0.5, 0.3), 0.1),
                            box((0, -0.5, 1.9), (0.34, 0.5, 0.25), 0.1), k=0.04)),
            box((0.5, 0.0, 1.98), (0.085, 0.9, 0.43), 0.04), box((-0.5, 0.0, 1.98), (0.085, 0.9, 0.43), 0.04), k=0.04, op="add")
        r0.own = True
        overalls["over"] = ["torso", "leg", "shoulder", "upperarm"]   # (the neck fills everything inside the shoulders)
    rigid = [dict(name="button_%d" % i, pos=(sx * 0.27, 0.6, 2.1), on_surface=True, lift=0.07, r=(0.075, 0.035, 0.075),
                  col=stitch, part="Torso", rough=0.3) for i, sx in enumerate((-1, 1))]
    return dict(role="kids cast 3: mint baby dinosaur (big-hearted, clumsy)", main=mint, surface="skin", prims=P,
                paints=paints,
                eyes=dict(x=0.54, z=3.62, r=0.3, iris="#F0A21A", lash="#1F4A3C"),
                brow=dict(col="#3FA583", w=0.17),
                mouth=dict(z=2.92, W=0.36, H=0.14, D=0.34, curve=0.12),
                rigid=rigid, garments=[overalls])


# lolo's eyes were tried three ways for the CEO's note (smaller, more axolotl): see studio/reviews/img/cast3-lolo-eyes.jpg
LOLO_EYES = {
    "A": dict(x=0.74, z=3.5, r=0.19, iris="#4A2F86", lash="#6A2147"),                     # small eye, violet iris
    "B": dict(x=0.78, z=3.5, r=0.145, iris="#241538", iris_frac=0.86, lash="#3A1830"),    # dark bead eye
    "C": dict(x=0.7, z=3.5, r=0.26, iris="#2E1C4E", iris_frac=0.34, lash="#6A2147"),      # bigger eye, tiny dark iris
}


def lolo():
    """Pink axolotl: wide flat head, eyes far apart, three frilly gill stalks each side, a tail fin, lemon dress."""
    pink, gill, light, fin = "#FFB4CF", "#FF5F9E", "#FFE3EE", "#FF8FBC"
    P = torso_of([ell((0, 0.02, 1.52), (0.62, 0.54, 0.78), part="Torso", tag="torso"),
                  ell((0, 0.1, 1.36), (0.56, 0.5, 0.52), part="Torso", k=0.2, tag="torso"),
                  ell((0, 0.0, 2.2), (0.46, 0.4, 0.42), part="Torso", k=0.25, tag="torso")])
    P += [  # head: wide and a little flat, with a broad smiling snout and a soft chin
         ell((0, 0.0, 3.32), (1.34, 0.95, 0.74), part="Head", k=0.1, tag="head"),
         ell((0, 0.12, 2.98), (0.84, 0.7, 0.46), part="Head", k=0.25, tag="head"),
         ell((0, 0.5, 3.16), (0.86, 0.62, 0.48), part="Head", k=0.3, tag="muzzle")]
    for sx in (-1, 1):
        P.append(ell((sx * 0.7, 0.35, 3.05), (0.42, 0.42, 0.36), part="Head", k=0.22, tag="head"))
        P.append(ell((sx * 0.13, 1.13, 3.3), (0.035, 0.06, 0.03), part="Head", op="sub", k=0.03))    # nostril dimples
        # gill stalks: up, out, down; each a curved soft stalk with little frill buds
        for (a, ln) in ((52, 0.9), (12, 0.96), (-28, 0.8)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            fan = {52: -0.2, 12: 0.0, -28: 0.24}[a]              # the stalks fan out front to back (not one flat plate)
            b0 = np.array([sx * 1.14, -0.18 + fan * 0.35, 3.44 + 0.2 * sa])
            b1 = b0 + np.array([sx * ca * ln * 0.55, -0.12 + fan * 0.6, sa * ln * 0.55])
            b2 = b0 + np.array([sx * ca * ln, -0.36 + fan, sa * ln + 0.1])
            P += [cone(b0, b1, 0.15, 0.12, flat=(1, 0.6, 1), part="Head", col=gill, k=0.1, tag="gill"),
                  cone(b1, b2, 0.12, 0.07, flat=(1, 0.6, 1), part="Head", col=gill, k=0.05, tag="gill")]
            for t, o in ((0.3, 1), (0.45, -1), (0.62, 1), (0.78, -1), (0.92, 1)):                    # frill buds
                c = b0 + (b2 - b0) * t + np.array([-sx * sa, 0, ca]) * o * 0.12
                P.append(ell(c, (0.075, 0.05, 0.075), part="Head", col="#FF86B5", k=0.05, tag="gill"))
    P += limbs(arm_r=0.215, leg_r=0.31, hand=(0.22, 0.25, 0.24), foot=(0.29, 0.42, 0.18), toes=0) + neck(0.36)
    # the tail (2026-12-23): grows thick out of the hips and thins to the tip; a soft wavy fin runs along its top
    # and round the end (it was a flat paddle that showed as a thin line from behind)
    LTAIL = [(0, -0.3, 1.14), (0, -0.72, 1.04), (0.0, -1.12, 0.98), (0.03, -1.48, 1.08), (0.07, -1.74, 1.3)]
    ts_, to_ = FR.get("tail_scale", 1.0), np.array(FR.get("tail_move", (0.0, 0.0, 0.0)))   # her own body: a finer tail
    if FR:
        LTAIL = [tuple(np.array(LTAIL[0]) + to_ + (np.array(p_) - np.array(LTAIL[0])) * (1, ts_ ** 0.5, ts_ ** 0.5))
                 for p_ in LTAIL]
    yw_ = FR.get("tail_yaw", 0)                # her own body: the tail swings to one side and the fin is wider
    ca_, sa_ = math.cos(math.radians(yw_)), math.sin(math.radians(yw_))        # (from behind it was a stick on a ball)
    r0_ = np.array(LTAIL[0])

    def yaw_(p_, t_=1.0):
        d_ = np.array(p_, float) - r0_
        c_, s_ = math.cos(math.radians(yw_) * t_), math.sin(math.radians(yw_) * t_)
        return tuple(r0_ + np.array([d_[0] * c_ - d_[1] * s_, d_[0] * s_ + d_[1] * c_, d_[2]]))
    if yw_:
        LTAIL = [yaw_(p_) for p_ in LTAIL]
    P.append(tube(LTAIL, tuple(r_ * ts_ for r_ in (0.33, 0.29, 0.22, 0.15, 0.085)), part="Torso", k=0.14, tag="tail",
                  name="Tail", t0=0.25))
    for (y, z, ry, rz, tilt) in ((-0.86, 1.3, 0.2, 0.15, -8), (-1.16, 1.3, 0.2, 0.2, -4), (-1.46, 1.38, 0.19, 0.22, 14),
                                 (-1.74, 1.56, 0.15, 0.2, 34), (-1.84, 1.3, 0.12, 0.14, 80)):
        if FR:
            y, z = (np.array([0, -0.3, 1.14]) + to_ + (np.array([0, y, z]) - np.array([0, -0.3, 1.14])) * ts_ ** 0.5)[1:]
            ry, rz = ry * ts_ ** 0.5, rz * ts_ ** 0.5
        fc_ = (0.04, y, z)
        if yw_:
            fc_, ry, rz = yaw_((0.0, y, z + 0.04)), ry * 1.2, rz * 1.5
        P.append(ell(fc_, (0.085, ry, rz), rot=(tilt, 0, yw_), part="Torso", col=fin, k=0.07, tag="tail"))
        P[-1].flap_of = "Tail"
    paints = [(ell((0, 0.5, 1.58), (0.44, 0.4, 0.4), op="paint", col=light, edge=0.06) if FR else   # ends above the hem
               ell((0, 0.5, 1.4), (0.44, 0.4, 0.56), op="paint", col=light, edge=0.06)),
              hpaint((0, 0.9, 2.95), (0.6, 0.5, 0.26), light, 0.08, 0.8)]
    paints += blush(0.92, 0.7, 3.12, "#FF6F9C", 0.5)
    for sx in (-1, 1):
        for (x, z) in ((0.86, 3.3), (1.0, 3.24), (0.93, 3.4)):                                       # freckles
            paints.append(hpaint((sx * x, 0.75, z), (0.045, 0.3, 0.045), "#F0709E", 0.012, 0.8))
        paints.append(hpaint((sx * 0.13, 1.1, 3.3), (0.045, 0.12, 0.04), "#E0729B", 0.015))
    lemon = "#FFE06A"
    dress = dict(
        name="dress", kind="cloth", col=lemon, over=["torso", "shoulder"], thick=0.05,
        skirt_legs=FR.get("cloth", {}).get("skirt_legs", 0.3), skirt_sym=FR.get("cloth", {}).get("skirt_sym"),
        hide_skin=FR.get("cloth", {}).get("hide_skin"),     # no belly under the dress: it came through the front in a run
        extra=[cone((0, 0.02, 1.75), (0, 0.02, 0.98), 0.6, FR.get("cloth", {}).get("flare", 0.98), k=0.25)],   # flared skirt
        region=[box((0, 0, 1.8), (0.93, 1.6, 0.85), 0.05, op="add", k=0.04),                      # hem .. shoulders
                ell((0, 0.06, 2.62), (0.43, 0.44, 0.3), op="sub", k=0.04)],                       # neckline
        paints=[box((0, 0, 1.02), (1.6, 1.6, 0.07), 0.01, op="paint", col="#FFFDF2", edge=0.012),  # white hem band
                ell((0, 0.06, 2.6), (0.53, 0.54, 0.36), op="paint", col="#FFFDF2", edge=0.012)],  # collar
        box=((-1.3, -1.3, 0.8), (1.3, 1.3, 2.7)))
    rigid = [dict(name="dress_button_%d" % i, pos=(0, 0.6, z), on_surface=True, lift=0.06, r=(0.06, 0.03, 0.06),
                  col="#59C3C3", part="Torso", rough=0.3) for i, z in enumerate((2.0, 1.72))]
    return dict(role="kids cast 3: pink axolotl (curious, giggly)", main=pink, surface="skin", prims=P, paints=paints,
                eyes=LOLO_EYES[os.environ.get("K3D_LOLO", "B")],
                brow=dict(col="#E0649A", w=0.15, t=0.04),
                mouth=dict(z=2.98, W=0.5, H=0.12, D=0.32, curve=0.15),
                rigid=rigid, garments=[dress])


def mellow():
    """Caramel capybara: a soft bread-loaf head that runs forward into a long blunt snout, nostrils on top at the
    front (no nose pad), tiny round ears set high and back, small sleepy eyes high and wide apart, a barrel body,
    a moss-green knitted jumper and a daisy."""
    car, light, dark = "#C48D56", "#E2BF94", "#8E5E36"
    P = torso_of([ell((0, 0.02, 1.5), (0.88, 0.76, 0.86), part="Torso", tag="torso"),                     # barrel
                  ell((0, 0.12, 1.3), (0.8, 0.7, 0.6), part="Torso", k=0.2, tag="torso"),
                  ell((0, 0.0, 2.15), (0.66, 0.56, 0.48), part="Torso", k=0.3, tag="torso")])
    P += [  # head: a round skull flowing into a long, blunt, forward snout (all round shapes, no flat faces)
         ell((0, -0.2, 3.42), (0.9, 0.86, 0.66), part="Head", k=0.1, tag="head"),         # flat-topped
         box((0, 0.62, 3.2), (0.44, 0.8, 0.42), 0.3, part="Head", k=0.1, tag="muzzle"),          # long soft block
         ell((0, 0.25, 3.0), (0.7, 0.8, 0.38), part="Head", k=0.3, tag="head")]                   # soft jaw
    for sx in (-1, 1):
        P += [ell((sx * 0.6, -0.5, 3.92), (0.15, 0.1, 0.15), rot=(0, 0, sx * 25), part="Head", col=dark, k=0.06,
                  tag="ear")]
    P += limbs(arm_r=0.25, leg_r=0.36, foot=(0.33, 0.44, 0.19), hand_col=dark, foot_col=dark, arm_out=0.56,
               leg_x=0.47) + neck(0.5)
    paints = [ell((0, 0.6, 1.36), (0.6, 0.5, 0.62), op="paint", col=light, edge=0.12, alpha=0.85),
              hpaint((0, 0.95, 2.9), (0.6, 0.7, 0.36), light, 0.2, 0.7)]                         # pale chin, very soft edge
    paints.append(hpaint((0, 1.4, 3.47), (0.27, 0.17, 0.15), "#7A4E33", 0.04, 0.95))         # brown nose pad on the blunt end
    paints += blush(0.78, 0.5, 3.2, "#F58A7A", 0.4, r=(0.22, 0.4, 0.14))
    for sx in (-1, 1):
        paints.append(hpaint((sx * 0.6, -0.42, 3.92), (0.07, 0.1, 0.08), "#F2B7A0", 0.02))      # inner ear
        paints.append(hpaint((sx * 0.12, 1.42, 3.47), (0.04, 0.1, 0.055), "#2E1A10", 0.02))       # nostrils
    green = "#6FA868"
    jumper = dict(
        name="jumper", kind="knit", col=green, over=["torso", "shoulder", "upperarm"], thick=0.06,
        region=[(box((0, 0, 1.72), (1.8, 1.6, 0.82), 0.05, op="add", k=0.04) if FR else       # his own body: the hem
                 box((0, 0, 1.85), (1.8, 1.6, 0.68), 0.05, op="add", k=0.04)),                 # goes under the belly
                ell((0, 0.05, 2.62), (0.5, 0.5, 0.22), op="sub", k=0.04)]
        + [cone((sx * 1.04, 0.05, 1.62), (sx * 1.3, 0.1, 1.0), 0.4, 0.44, op="sub", k=0.04) for sx in (-1, 1)],
        paints=[box((0, 0, 0.98 if FR else 1.25), (1.8, 1.6, 0.07), 0.01, op="paint", col="#5A8F55", edge=0.012),
                ell((0, 0.05, 2.56), (0.66, 0.66, 0.16), op="paint", col="#5A8F55", edge=0.012),
                ell((0, 0.85, 1.75), (0.16, 0.3, 0.16), op="paint", col="#FFE27A", edge=0.012)],    # a yellow dot
        box=((-1.6, -1.1, 1.0), (1.6, 1.2, 2.7)))
    if FR:                                    # his own body: the jumper has a soft rolled collar round the thick neck
        cq = torus((0, -0.03, 2.83), 0.74, 0.13, scale=(1.0, 0.95, 0.9), k=0.06)
        cq.own = True
        nk = cone((0, -0.07, 2.2), (0, -0.03, 2.9), 1.05, 0.9, op="add", k=0.04)   # cloth up the neck to the collar
        nk.own = True
        whole = union(fit_shape(jumper["region"][0]), nk, k=0.04, op="add")   # 'add' regions cut to their inside: join, never append
        whole.own = True
        jumper["region"][0] = whole
        del jumper["region"][1]               # no neck hole: stretched to his width it bared the neck under the collar
        jumper["extra_after"] = [cq]
        jumper["box"], jumper["box_own"] = ((-2.4, -1.7, 0.6), (2.4, 1.8, 3.1)), True
    rigid = [dict(name="flower", pos=(0.42, 0, 3.95), on_surface=True, lift=0.02, r=(1, 1, 1), flower=0.1,
                  col="#FFF6FA", col2="#FFD84D")]
    return dict(role="kids cast 3: caramel capybara (calm, wise)", main=car, surface="fur", prims=P, paints=paints,
                eyes=dict(x=0.58, z=3.86, r=0.17, iris="#7A4A22", follow=0.85, flat=0.42),
                brow=dict(col="#7A4E2C", up=1.3, w=0.13, t=0.04),
                mouth=dict(z=2.98, W=0.26, H=0.1, D=0.28, curve=0.08),
                face=dict(lid_drop=30),
                rigid=rigid, garments=[jumper])


CAST = {"moko": moko, "lolo": lolo, "mellow": mellow, "nubi": nubi}

# cast 4 (ten more friends) lives in tools/kids_3d_cast4.py and uses the shapes and helpers above
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kids_3d_cast4  # noqa: E402

CAST.update(kids_3d_cast4.register(sys.modules[__name__]))
if os.environ.get("KIDS3D_ARCHIVED"):       # designs that left the cast (the koala hodu): only on request
    CAST.update(kids_3d_cast4.archived())

# cast 5 (the white rabbit) lives in tools/kids_3d_cast5.py
import kids_3d_cast5  # noqa: E402

CAST.update(kids_3d_cast5.register(sys.modules[__name__]))

# extra design files (tests, trials): KIDS3D_EXTRA=modname[,modname] adds tools/<modname>.py designs the same way
for _m in filter(None, os.environ.get("KIDS3D_EXTRA", "").split(",")):
    CAST.update(__import__(_m).register(sys.modules[__name__]))

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in (args or list(CAST)):
        build(n)
