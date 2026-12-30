# blender -b <in.blend> --python tuck_deeper.py -- <out.blend> [factor]: the mouth lining hidden behind the shut-mouth patch goes further back
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
F = float(a[1]) if len(a) > 1 else 1.35
o = bpy.data.objects["body"]; kb = o.data.shape_keys.key_blocks
g = lambda k: (lambda q: (k.data.foreach_get("co", q), q.reshape(-1, 3))[1])(np.zeros(len(k.data) * 3))
B, T = g(kb["Basis"]), g(kb["tuck"])
d = T - B
m = np.abs(d).max(1) > 1e-5
print("TUCK moved points", int(m.sum()), "max", np.abs(d).max(0), "factor", F)
T[m] = B[m] + d[m] * F
kb["tuck"].data.foreach_set("co", T.ravel())
bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=True, copy=True)
