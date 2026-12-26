"""The skins of the two riders as numbers, for bounce/moves/rock_ride.py (nothing is changed or drawn).
    blender -b --python skin_dump.py -- <outdir>      -> <outdir>/sori.npz, pado.npz (they live in assets/avatars_film4/_skins): every 4th point and joint weights of the body at rest"""
import os
import sys

import bpy
import numpy as np

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
G = ["Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
for who in ("sori", "pado"):
    bpy.ops.wm.open_mainfile(filepath="%s/assets/avatars_classic/%s/character.blend" % (R, who))
    o = bpy.data.objects["body"]
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", v)
    w = np.zeros((len(o.data.vertices), 6))
    at = {g.index: G.index(g.name) for g in o.vertex_groups if g.name in G}
    for p in o.data.vertices:
        for g in p.groups:
            if g.group in at:
                w[p.index, at[g.group]] = g.weight
    np.savez_compressed(os.path.join(sys.argv[-1], who + ".npz"), **{"body.v": v.reshape(-1, 3)[::4].astype(np.float32), "body.w": w[::4].astype(np.float32), "body.g": np.array(G)})
    print("[skin]", who, len(w))
