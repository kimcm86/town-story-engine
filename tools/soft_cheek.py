"""Takes the sharp upright fold beside the corners of a hinged mouth away (film 4's duru_rock: a yellowish square right of the mouth).

    blender -b --python tools/soft_cheek.py -- <in character.blend> <out character.blend>

The jaw's way down stopped dead at the width of the mouth. Here that way ("open" minus "shut") is evened out over the cheek beside and
below the corners; the lips' edge and the mouth inside stay. The shut face is untouched: what the open one gains, the key "close" gives back."""
import sys

import bpy
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=src)
me = bpy.data.objects["body"].data
n, kb = len(me.vertices), me.shape_keys.key_blocks


def get(k):
    a = np.zeros(n * 3)
    kb[k].data.foreach_get("co", a)
    return a.reshape(-1, 3)


def put(k, v):
    kb[k].data.foreach_set("co", v.ravel())


B, C = get("Basis"), get("close")
E = np.zeros(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", E)
E = E.reshape(-1, 2)
col = np.zeros(n * 4)
me.color_attributes[0].data.foreach_get("color", col)
col = col.reshape(-1, 4)
way = B - C                                                    # shut -> open
moved = np.linalg.norm(way, axis=1) > 0.01
inside = (col[:, 0] < 0.40) & (col[:, 1] < 0.12) & (B[:, 1] > 2.5) | (col[:, 0] > 2.2 * col[:, 1]) & (B[:, 1] > 2.5) & moved      # dark mouth, tongue
near = inside.copy()                                           # and two rows of skin around it: the lips' edge
for _ in range(2):
    near[E[near[E].any(1)].ravel()] = True
cx = np.abs(B[inside, 0]).max()                                # the corner
cz = B[inside][np.abs(B[inside, 0]) > cx - 0.03][:, 2].mean()
s = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))      # noqa: E731
m = s((0.36 - np.abs(np.abs(B[:, 0]) - cx)) / 0.16) * s((cz + 0.16 - B[:, 2]) / 0.10) * s((B[:, 2] - cz + 0.52) / 0.16) * (B[:, 1] > 2.5) * ~near
w = way.copy()
deg = np.bincount(E.ravel(), minlength=n)[:, None]
for _ in range(2500):
    a = np.zeros_like(w)
    for c in range(3):
        a[:, c] = np.bincount(E[:, 0], w[E[:, 1], c], n) + np.bincount(E[:, 1], w[E[:, 0], c], n)
    w += (0.6 * m)[:, None] * (a / np.maximum(deg, 1) - w)
d = w - way
print("corner at x %.2f z %.2f; %d points moved, most %.3f; mouth points moved: %d" % (cx, cz, (np.linalg.norm(d, axis=1) > 1e-4).sum(), np.linalg.norm(d, axis=1).max(), (np.linalg.norm(d[near], axis=1) > 0).sum()))
for k in [k.name for k in kb]:
    if k != "close":                                           # (keys are kept as whole shapes: all but the shut one move along)
        put(k, get(k) + d)
me.vertices.foreach_set("co", (B + d).ravel())
me.update()
assert np.abs(get("close") - C).max() < 1e-6
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
