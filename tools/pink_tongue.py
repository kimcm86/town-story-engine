"""Paints a friend's tongue pink (sori's was nearly the colour of the fur and looked like a lump on the chin when the mouth opened). Only
colours inside the mouth change, nothing of the shut face.
    blender -b --python tools/pink_tongue.py -- <character.blend in> <character.blend out>
    LIP=own   the lowest front edge keeps the colour it has (a friend whose muzzle is not the colour of the skin round it: pado)"""
import os
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
PINK, RED = np.array([0.62, 0.085, 0.16]), np.array([0.25, 0.01, 0.03])
bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects["body"]
n = len(o.data.vertices)


def get(d, k, m):
    q = np.empty(n * m)
    d.foreach_get(k, q)
    return q.reshape(-1, m)


kb = o.data.shape_keys.key_blocks
V, T = get(kb["Basis"].data, "co", 3), get(kb["tuck"].data, "co", 3)
c = get(o.data.color_attributes["Col"].data, "color", 4)
t = V[:, 1] - T[:, 1]                                               # 0.4 on tongue and lining, 0 on the skin
skin = np.median(c[(t < 0.001) & (V[:, 1] > V[t > 0.3][:, 1].min()) & (np.abs(V[:, 0]) < 0.3) & (np.abs(V[:, 2] - V[t > 0.3][:, 2].mean()) < 0.3)][:, :3], 0)
deep = (t > 0.3) & (c[:, 1] > 0.3)
print("KK skin", skin, "tongue", np.median(c[deep][:, :3], 0), deep.sum())
fur = np.clip((c[:, 1] - RED[1]) / (skin[1] - RED[1]), 0, 1)        # how much fur colour a point has
w = np.clip((t - 0.10) / 0.12, 0, 1) * np.clip(fur / 0.5, 0, 1)
zt = V[deep][:, 2]
top = np.clip((V[:, 2] - (zt.min() + 0.045)) / 0.02, 0, 1) * np.clip((t - 0.22) / 0.10, 0, 1)           # its lowest front edge becomes the lower lip, in the colour of the skin
lip = c[:, :3].copy() if os.environ.get("LIP") == "own" else skin                                        # pado: his lip is the cream of his muzzle, not the green round it
new = lip * (1 - top[:, None]) + PINK * top[:, None]
print("KK tongue from", zt.min(), "to", zt.max())
c[:, :3] = c[:, :3] * (1 - w[:, None]) + new * w[:, None]
print("KK painted", (w > 0.02).sum())
o.data.color_attributes["Col"].data.foreach_set("color", c.ravel())
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True, copy=True)
