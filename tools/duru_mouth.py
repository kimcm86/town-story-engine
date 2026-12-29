"""Duru's open mouth for close-ups (film 4, 2026-12-29): a clean lip edge and a tongue that is a soft mound behind the lower lip.

The mouth of duru_rock was coloured point by point on a coarse, irregular mesh: where skin met the dark lining the edge was
ragged with orange and dark specks, and the tongue was a flat pink disc on the floor of the mouth with a brown rim.
  1. the faces in and round the mouth are cut finer (every edge in 3), all face keys go along;
  2. "how far inside" is evened out over the mesh, and skin and lining are laid on anew along its smooth middle line;
     the saw-toothed lip edge itself is evened out, the same way in every face key;
  3. the floor of the mouth rises into a mound (nothing in the key "close": a shut or nearly shut mouth has the old flat floor,
     so nothing can come through the lips), pink, a little darker at its foot.
Nothing outside the mouth is touched. The shut face is the patch "mouthcap" and is not changed.
    blender -b --python tools/duru_mouth.py -- <character.blend in> <character.blend out>     H=<height of the mound, 0.09>"""
import os
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
H = float(os.environ.get("H", "0.09"))
SMOOTH = int(os.environ.get("SMOOTH", "20"))
TOP, FOOT = np.array([1.0, 0.27, 0.37]), np.array([0.72, 0.11, 0.20])
bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects["body"]
me = o.data
kb = me.shape_keys.key_blocks


def get(d, k, m, t=float):
    q = np.empty(len(d) * m, dtype=t)
    d.foreach_get(k, q)
    return q.reshape(-1, m) if m > 1 else q


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def inside(c):
    return np.clip((c[:, 0] / np.maximum(c[:, 1], 1e-4) - 1.15) / 0.45, 0, 1)


def rings(n, pairs, mask, k):
    for _ in range(k):
        hit = mask[pairs[:, 0]] | mask[pairs[:, 1]]
        mask = mask.copy()
        mask[pairs[hit].ravel()] = True
    return mask


# 1. finer faces in and round the mouth
V = get(kb["Basis"].data, "co", 3)
c = get(me.color_attributes["Col"].data, "color", 4)
box = (np.abs(V[:, 0]) < 0.75) & (V[:, 1] > 4.1) & (V[:, 2] > 1.55) & (V[:, 2] < 2.25)
E = get(me.edges, "vertices", 2, np.int32)
reg = rings(len(V), E, box & (inside(c) > 0.02), 3) & box
ls, lt, lv = get(me.polygons, "loop_start", 1, np.int32), get(me.polygons, "loop_total", 1, np.int32), get(me.loops, "vertex_index", 1, np.int32)
sel = np.add.reduceat(reg[lv].astype(int), ls) == lt
n0 = len(V)
me.polygons.foreach_set("select", sel)
me.vertices.foreach_set("select", np.zeros(n0, bool))
me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_mode(type="FACE")
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.object.mode_set(mode="OBJECT")
me = o.data
kb = me.shape_keys.key_blocks
K = {k.name: get(k.data, "co", 3) for k in kb}
V = K["Basis"]
n = len(V)
c = get(me.color_attributes["Col"].data, "color", 4)
E = get(me.edges, "vertices", 2, np.int32)
print("KK faces cut finer:", int(sel.sum()), "points", n0, "->", n)
box = (np.abs(V[:, 0]) < 0.75) & (V[:, 1] > 4.1) & (V[:, 2] > 1.55) & (V[:, 2] < 2.25)
a0 = inside(c) * box
reg = rings(n, E, a0 > 0.02, 4) & box
deg = np.bincount(E.ravel(), minlength=n).astype(float)


def mean(f):
    s = np.zeros_like(f)
    np.add.at(s, E[:, 0], f[E[:, 1]])
    np.add.at(s, E[:, 1], f[E[:, 0]])
    return s / (deg if f.ndim == 1 else deg[:, None])


def spread(f, free, k):
    f = f.copy()
    for _ in range(k):
        f[free] = mean(f)[free]
    return f


# 2. skin and lining anew along a smooth line
am = spread(a0, reg, 10)
af = ss(0.38, 0.62, am)
skin = spread(c[:, :3], reg & (a0 > 0.02), 150)                     # the skin's own colour, carried in from the rim
pure = (a0 > 0.98) & (c[:, 0] < 0.3)
lining = spread(c[:, :3], reg & ~pure, 150)                         # the lining's own dark reds, carried over the old tongue
lining[reg & (lining[:, 1] > 0.02)] = np.array([0.14, 0.006, 0.018])       # (points the lining never reached)

# the lip edge itself was a saw (the old mesh runs in columns that end on it in steps): the points of the band where skin
# meets lining are evened out along the surface, the same way in every face key (a pass in, a pass out: nothing shrinks)
band = rings(n, E, reg & (am > 0.02) & (am < 0.98), 3) & reg
for name, X in K.items():
    for _ in range(SMOOTH):
        X[band] += 0.5 * (mean(X) - X)[band]
        X[band] -= 0.53 * (mean(X) - X)[band]
V = K["Basis"]
print("KK lip edge evened out:", int(band.sum()), "points")

# 3. the tongue: a mound on the floor of the mouth
ls, lt, lv = get(me.polygons, "loop_start", 1, np.int32), get(me.polygons, "loop_total", 1, np.int32), get(me.loops, "vertex_index", 1, np.int32)
tri = np.concatenate([np.c_[lv[ls[lt > j]], lv[ls[lt > j] + j - 1], lv[ls[lt > j] + j]] for j in range(2, int(lt.max()))])


def normals(X):
    fn = np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]])
    nn = np.zeros_like(X)
    for j in range(3):
        np.add.at(nn, tri[:, j], fn)
    for _ in range(6):                                              # an even push: the normals of a wide neighbourhood
        nn[reg] = mean(nn)[reg]
    return nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]


N = normals(V)
floor = reg & (am > 0.9) & (N[:, 2] > 0.25)
xb = np.round(np.abs(V[:, 0]) / 0.02).astype(int)
nb = xb[floor].max() + 1
yf, yb = np.full(nb, np.nan), np.full(nb, np.nan)
for i in range(nb):
    y = V[floor & (xb == i), 1]
    if len(y) > 5:
        yf[i], yb[i] = y.max(), y.min()
ok = ~np.isnan(yf)
xs = np.arange(nb)[ok] * 0.02
pf, pb = np.polyfit(xs ** 2, yf[ok], 2), np.polyfit(xs ** 2, yb[ok], 2)
x = np.abs(V[:, 0])
half = float(xs.max())
A = min(0.30, 0.72 * half)
front, back = np.polyval(pf, np.minimum(x, half) ** 2), np.polyval(pb, np.minimum(x, half) ** 2)
v = (V[:, 1] - back) / np.maximum(front - back, 1e-3)
r2 = (x / A) ** 2 + ((v - 0.53) / 0.44) ** 2
h = np.where(floor | (reg & (am > 0.5) & (N[:, 2] > 0.0)), np.clip(1 - r2, 0, 1) ** 0.6, 0.0)
print("KK floor of the mouth: half width %.2f, at the middle from y %.2f to %.2f; tongue half width %.2f, %d points" % (half, back[np.argmin(x)], front[np.argmin(x)], A, (h > 0).sum()))
for name, X in K.items():
    if name == "close" or not h.any():
        continue
    X += (H * h)[:, None] * (N if name == "Basis" else normals(X))
    kb[name].data.foreach_set("co", X.ravel())
me.vertices.foreach_set("co", K["Basis"].ravel())
pink = ss(0.0, 0.10, h)[:, None]
tongue = FOOT + (TOP - FOOT) * ss(0.15, 0.75, h)[:, None]
inner = lining * (1 - pink) + tongue * pink
new = skin * (1 - af[:, None]) + inner * af[:, None]
c[reg, :3] = new[reg]
me.color_attributes["Col"].data.foreach_set("color", c.ravel())
me.update()
print("KK coloured anew:", int(reg.sum()), "points")

bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True, copy=True)
