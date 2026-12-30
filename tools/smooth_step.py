"""The small scallops at the upper edge of Miso's muzzle (film 5, 2026-12-30).

Cause (drawn from the mesh): the body is carved into a dish round each eye, and the dish cuts the white muzzle in a jagged step. The face
patch ("cap_skin_*") covers the dish but meets the muzzle just at that step, so its teeth stood out over the patch, lit from above.
Here the step over the muzzle is evened out into a soft slope (PASSES, full to NEAR from its edge, none from FAR), and a little lower.
Only below the middle of the eyes; all shape keys move alike.
    blender -b --python tools/smooth_step.py -- <character.blend in> <character.blend out>
The middle part (smooth) needs numpy only."""
import sys

import numpy as np

TURN, NEAR, FAR, PASSES = 0.45, 0.03, 0.09, 60


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def smooth(B, E, N, eye, say=print, r=(0.36, 0.72)):
    """B, E, N: body points, edges, normals; eye: middle of one eye -> moved B"""
    q = B - eye
    rho = np.hypot(q[:, 0], q[:, 2])
    box = (rho > r[0]) & (rho < r[1]) & (q[:, 2] < -0.20) & (B[:, 1] > eye[1] - 0.25)
    e = E[box[E].all(1)]
    turn = (N[e[:, 0]] * N[e[:, 1]]).sum(1) < 1 - TURN
    st = np.unique(e[turn])
    w = np.zeros(len(B))
    near = np.where((rho < r[1] + FAR) & (B[:, 1] > eye[1] - 0.4))[0]
    w[near] = 1 - ss(NEAR, FAR, np.concatenate([np.sqrt(((B[st][None] - B[near][j:j + 2000][:, None]) ** 2).sum(2)).min(1) for j in range(0, len(near), 2000)]))
    w *= 1 - ss(-0.24, -0.14, q[:, 2])
    k = E[(w[E] > 0).any(1)]
    deg = np.maximum(np.bincount(k.ravel(), minlength=len(B)), 1)[:, None]
    B2 = B.copy()
    for _ in range(PASSES):
        s = np.zeros_like(B2)
        np.add.at(s, k[:, 0], B2[k[:, 1]])
        np.add.at(s, k[:, 1], B2[k[:, 0]])
        B2 += (0.5 * w)[:, None] * np.where(w[:, None] > 0, s / deg - B2, 0)
    say("[smooth_step] %d points on the step, %d evened, by up to %.3f" % (len(st), (w > 0).sum(), np.linalg.norm(B2 - B, axis=1).max()))
    return B2


if __name__ == "__main__":
    import bpy
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)

    def get(d, k, m, t=float):
        q = np.empty(len(d) * m, dtype=t)
        d.foreach_get(k, q)
        return q.reshape(-1, m) if m > 1 else q

    me = bpy.data.objects["body"].data
    B0, E = get(me.vertices, "co", 3), get(me.edges, "vertices", 2, np.int32)
    N = np.zeros_like(B0)
    np.add.at(N, get(me.loops, "vertex_index", 1, np.int32), get(me.corner_normals, "vector", 3))
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    B = B0.copy()
    for sd in "LR":
        B = smooth(B, E, N, np.array(bpy.data.objects["lidframe_" + sd].matrix_world.translation))
    for kb in me.shape_keys.key_blocks:
        kb.data.foreach_set("co", (get(kb.data, "co", 3) + B - B0).ravel())
    me.vertices.foreach_set("co", B.ravel())
    me.update()
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
    print("[smooth_step] saved", dst)
