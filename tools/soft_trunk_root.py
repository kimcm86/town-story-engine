"""Bomi's new trunk (B): the crease along the side of its root.

Cause (from the mesh): where the trunk was joined to the face the surface turns by 20 to 70 degrees from one point
to the next (a line of 500 edges on each side, |x| 0.22 to 0.50, z 3.4 to 4.2); the light from one side drew it as a
thin line beside the trunk. The shape is right, only the shading broke there. So the points stay where they are and
the normals near that line are evened out over a band (NEAR to FAR from the line), the same on both sides.

    blender -b in.blend --python tools/soft_trunk_root.py -- out.blend
"""
import sys

import numpy as np

TURN, NEAR, FAR, PASSES = 12.0, 0.035, 0.08, 60
RING0, RING1 = 0.04, 0.09                                # no change nearer than this to an eye ring; full from there
BOX = ((0.15, 0.52), (1.00, 1.50), (3.38, 4.25))        # |x|, y, z of the joint (rest shape)


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def soften(P, E, N, keep=None, say=print):
    """P points (rest), E edges, N normals a point; keep: points of the eye rings (the face stays as it is under
    and beside them: they are lit as the face they lie on) -> new normals"""
    from scipy.spatial import cKDTree
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    a = np.degrees(np.arccos(np.clip((N[E[:, 0]] * N[E[:, 1]]).sum(1), -1, 1)))
    mid = P[E].mean(1)
    box = np.ones(len(E), bool)
    for i, (lo, hi) in enumerate(BOX):
        v = np.abs(mid[:, i]) if i == 0 else mid[:, i]
        box &= (v > lo) & (v < hi)
    sp = np.unique(E[box & (a > TURN)])
    if len(sp) < 20:
        say("[soft_trunk_root] no sharp joint found: nothing done")
        return None
    d = cKDTree(P[sp]).query(P, distance_upper_bound=FAR * 1.01)[0]
    w = 1.0 - ss(NEAR, FAR, np.minimum(d, FAR))
    if keep is not None and len(keep):
        w *= ss(RING0, RING1, cKDTree(keep).query(P, distance_upper_bound=RING1 * 1.01)[0].clip(0, RING1))
    idx = np.where(w > 0)[0]
    loc = -np.ones(len(P), int)
    loc[idx] = np.arange(len(idx))
    e = E[(loc[E] >= 0).all(1)]
    M = N.copy()
    deg = np.zeros(len(P))
    np.add.at(deg, e[:, 0], 1)
    np.add.at(deg, e[:, 1], 1)
    for _ in range(PASSES):
        S = np.zeros_like(M)
        np.add.at(S, e[:, 0], M[e[:, 1]])
        np.add.at(S, e[:, 1], M[e[:, 0]])
        S[idx] /= np.maximum(deg[idx], 1)[:, None]
        M[idx] = M[idx] * (1 - 0.5 * w[idx, None]) + S[idx] * (0.5 * w[idx, None])
        M[idx] /= np.maximum(np.linalg.norm(M[idx], axis=1), 1e-12)[:, None]
    a2 = np.degrees(np.arccos(np.clip((M[E[:, 0]] * M[E[:, 1]]).sum(1), -1, 1)))
    say("[soft_trunk_root] joint: %d points on the line, %d normals evened; greatest turn from point to point %.0f -> %.0f degrees"
        % (len(sp), len(idx), a[box].max(), a2[box].max()))
    return M


def main():
    import bpy
    out = sys.argv[sys.argv.index("--") + 1]
    ob = bpy.data.objects["body"]
    me = ob.data
    n = len(me.vertices)
    P = np.zeros(n * 3, np.float32)
    (me.shape_keys.key_blocks["Basis"].data if me.shape_keys else me.vertices).foreach_get("co", P)
    E = np.zeros(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", E)
    ln = np.zeros(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", ln)
    li = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    N = np.zeros((n, 3))
    np.add.at(N, li, ln.reshape(-1, 3))
    keep = []
    for nm in ("rim_L", "rim_R"):
        r = bpy.data.objects.get(nm)
        if r is not None:
            q = np.zeros(len(r.data.vertices) * 3, np.float32)
            r.data.vertices.foreach_get("co", q)
            Mr = np.array(r.matrix_world)
            keep.append(q.reshape(-1, 3) @ Mr[:3, :3].T + Mr[:3, 3])
    M = soften(P.reshape(-1, 3).astype(float), E.reshape(-1, 2), N, np.vstack(keep) if keep else None)
    if M is not None:
        me.normals_split_custom_set_from_vertices(M.tolist())
        me.update()
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("[soft_trunk_root] saved", out)


if __name__ == "__main__":
    main()
