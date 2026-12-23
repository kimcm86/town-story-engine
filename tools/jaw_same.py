"""Is the body of the open .blend the same as another build's, key by key? (the jaw key must change nothing else)

    blender -b <new character.blend> --python tools/jaw_same.py -- <old character.blend>
"""
import sys

import bpy
import numpy as np


def keys(ob):
    r = {}
    for kb in ob.data.shape_keys.key_blocks:
        c = np.zeros(len(kb.data) * 3)
        kb.data.foreach_get("co", c)
        r[kb.name] = c
    return r


new = {o.name: keys(o) for o in bpy.data.objects if o.name in ("body", "mouthcap", "mouthline")}
with bpy.data.libraries.load(sys.argv[sys.argv.index("--") + 1]) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("body", "mouthcap", "mouthline")]
for ob in dst.objects:
    nm = ob.name.split(".")[0]
    old = keys(ob)
    for k in sorted(set(old) | set(new[nm])):
        if k not in old or k not in new[nm]:
            print("SAME %s %s: only in %s" % (nm, k, "new" if k in new[nm] else "old"))
        elif len(old[k]) != len(new[nm][k]):
            print("SAME %s %s: vertex count differs %d %d" % (nm, k, len(old[k]) // 3, len(new[nm][k]) // 3))
        else:
            print("SAME %s %s: max difference %.6f" % (nm, k, float(np.abs(old[k] - new[nm][k]).max())))
for nm, ks in new.items():
    if "jaw" in ks:
        d = (ks["jaw"] - ks["Basis"]).reshape(-1, 3)
        print("SAME jaw key moves %d points, most %.3f back, x %.4f z %.4f" % ((np.abs(d).max(1) > 1e-5).sum(), -d[:, 1].min(), np.abs(d[:, 0]).max(), np.abs(d[:, 2]).max()))
