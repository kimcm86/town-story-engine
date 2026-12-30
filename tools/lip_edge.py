"""A clean lip edge for sori, pado and duru (a proposal for the character team, 2026-12-29: tried on copies, no model in assets was changed). Cause of the torn red edge: skin and the inside of the mouth meet inside ONE triangle of a coarse
mesh, coloured point by point. In the key "close" these triangles are pulled 7 to 10 times longer, so every one of them becomes a red spike on the lip.
  1. the faces round that edge are cut finer (every edge in 3), all face keys go along;
  2. "how far inside" is evened out over the mesh; skin and inside are laid on anew along its smooth middle line; the border of the tongue is softened;
  3. the edge itself is evened out, the same way in every face key.
Only the band round the lip edge changes. The shut face is the patch "mouthcap" and is not touched.
    blender -b --python tools/lip_edge.py -- <character.blend in> <character.blend out>      SMOOTH=20 passes, AT=0.5 where the edge lies (higher: more skin)"""
import os
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
SMOOTH, AT, W = int(os.environ.get("SMOOTH", "20")), float(os.environ.get("AT", "0.5")), float(os.environ.get("WIDE", "0.10"))
bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects["body"]


def get(d, k, m, t=float):
    q = np.empty(len(d) * m, dtype=t)
    d.foreach_get(k, q)
    return q.reshape(-1, m) if m > 1 else q


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def inside(c):
    return np.clip((c[:, 0] / np.maximum(c[:, 1], 1e-4) - 1.15) / 0.45, 0, 1)


def rings(E, mask, k):
    for _ in range(k):
        hit = mask[E[:, 0]] | mask[E[:, 1]]
        mask = mask.copy()
        mask[E[hit].ravel()] = True
    return mask


def state():
    me = o.data
    K = {k.name: get(k.data, "co", 3) for k in me.shape_keys.key_blocks}
    c = get(me.color_attributes["Col"].data, "color", 4)
    E = get(me.edges, "vertices", 2, np.int32)
    V = K["Basis"]
    t = np.clip((V[:, 1] - K["tuck"][:, 1]) / 0.4, 0, 1)             # 1 on tongue and lining, 0 on the skin
    if not (t > 0.75).any():
        # a friend whose shut mouth does not draw the lining back (Duru: "tuck" is empty): tongue and lining are the
        # inside-coloured points where the mouth is, and the mouth is where the key "close" moves the face
        mv = np.linalg.norm(K["close"] - V, axis=1) > 0.02
        l0, h0 = V[mv].min(0) - 0.05, V[mv].max(0) + 0.05
        l0[1] -= 1.0                                                 # (the lining lies deeper than the lips, along y)
        t = inside(c) * ((V > l0) & (V < h0)).all(1)
    m = t > 0.75
    lo, hi = V[m].min(0) - 0.10, V[m].max(0) + 0.10
    box = ((V > lo) & (V < hi)).all(1)
    return me, K, c, E, t, box, inside(c) * box * rings(E, t > 0, 2)


# 1. finer faces round the edge
me, K, c, E, t, box, a0 = state()
n0 = len(c)
edge = np.zeros(n0, bool)
for f in (a0, t * box):
    x = np.abs(f[E[:, 0]] - f[E[:, 1]]) > 0.10
    edge[E[x].ravel()] = True
reg = rings(E, edge, 4)
ls, lt, lv = get(me.polygons, "loop_start", 1, np.int32), get(me.polygons, "loop_total", 1, np.int32), get(me.loops, "vertex_index", 1, np.int32)
sel = np.add.reduceat(reg[lv].astype(int), ls) == lt
me.polygons.foreach_set("select", sel)
me.vertices.foreach_set("select", np.zeros(n0, bool))
me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_mode(type="FACE")
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.object.mode_set(mode="OBJECT")
me, K, c, E, t, box, a0 = state()
n = len(c)
print("KK faces cut finer:", int(sel.sum()), "points", n0, "->", n)
deg = np.bincount(E.ravel(), minlength=n).astype(float)
edge = np.zeros(n, bool)
for f in (a0, t * box):
    x = np.abs(f[E[:, 0]] - f[E[:, 1]]) > 0.05
    edge[E[x].ravel()] = True
reg = rings(E, edge, 9)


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


# 2. skin and inside anew along a smooth line
am = spread(a0, reg, 14)
af = ss(AT - W, AT + W, am)
skin = spread(c[:, :3], reg & (a0 > 0.01), 150)                     # the skin's own colour, carried in from the rim
core = spread(c[:, :3], reg & (a0 < 0.99), 150)                     # the colours of the inside, carried out to the edge
core = spread(core, reg & (am > 0.05), 5)                           # and the border of tongue and lining a little softer
new = skin * (1 - af[:, None]) + core * af[:, None]
c[reg, :3] = new[reg]
me.color_attributes["Col"].data.foreach_set("color", c.ravel())

# 3. the edge itself, in every key the same way (a pass in, a pass out: nothing shrinks)
tm = spread(t, reg, 6)
band = rings(E, reg & (((am > 0.03) & (am < 0.97)) | ((tm > 0.03) & (tm < 0.97))), 2) & reg
for name, X in K.items():
    if name == "tuck":                                              # the shut mouth hides behind the patch: moved, its skin came through as white specks
        continue
    Y = X.copy()
    for _ in range(SMOOTH):
        X[band] += 0.5 * (mean(X) - X)[band]
        X[band] -= 0.53 * (mean(X) - X)[band]
    print("KK", name, "moved at most %.3f" % np.abs(X - Y).max())
    me.shape_keys.key_blocks[name].data.foreach_set("co", X.ravel())
me.vertices.foreach_set("co", K["Basis"].ravel())
me.update()
print("KK coloured anew:", int(reg.sum()), "points; evened out:", int(band.sum()))
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True, copy=True)
