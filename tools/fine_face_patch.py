"""A soft edge of the paint round the eyes (Miso, film 5, 2026-12-30: the edge of the white fur along the bridge of the nose and above
the muzzle was streaky and rough in the new model, soft in the present one).

Cause: since tools/soft_lower_lid.py the face round the open eye is drawn by the outer part of the shut-eye patch ("cap_skin_*"), and the
ring and the lower lid take their paint from that patch. The patch has 681 points for the whole eye, its faces are 0.04 to 0.06 wide
(9 to 13 pixels in a close shot), three times coarser than the face under it, and paint goes point by point: a soft edge of fur that
crosses such faces comes out as streaks and steps. The present model shows the fine face itself there.
    1. both patches (cap_* and cap_skin_*) are cut finer (every edge in CUTS + 1), same shape: flat faces stay flat;
    2. their paint is the face's own where the face lies right under the patch (nearer than NEAR), further in over the socket the
       patch's old paint, evened out; the two patches get the same paint at the same place;
    3. the ring's rows on the face and the lower lid take their paint from the finer patch (as soft_lower_lid.py did from the coarse one).
Eyes, lids and ring keep their shape and place; the patch too, but for its border (step 0).
    blender -b <character.blend> --python tools/fine_face_patch.py -- <out.blend>          CUTS=2 NEAR=0.03 FAR=0.07"""
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CUTS, NEAR, FAR = int(os.environ.get("CUTS", "2")), float(os.environ.get("NEAR", "0.03")), float(os.environ.get("FAR", "0.07"))


def get(d, k, m, t=float):
    q = np.empty(len(d) * m, dtype=t)
    d.foreach_get(k, q)
    return q.reshape(-1, m) if m > 1 else q


def vnormals(me):
    n = np.zeros((len(me.vertices), 3))
    np.add.at(n, get(me.loops, "vertex_index", 1, np.int32), get(me.corner_normals, "vector", 3))
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def near3(P, Q, k=3):
    """for the points Q: the k nearest of P -> (index (n, k), weight (n, k), nearest distance)"""
    I, Wt, D = np.zeros((len(Q), k), int), np.zeros((len(Q), k)), np.zeros(len(Q))
    for s in range(0, len(Q), 150):
        d2 = ((Q[s:s + 150, None, :] - P[None]) ** 2).sum(2)
        i = np.argpartition(d2, k, axis=1)[:, :k]
        dd = np.take_along_axis(d2, i, 1)
        I[s:s + 150], Wt[s:s + 150], D[s:s + 150] = i, 1.0 / (dd + 1e-9), np.sqrt(dd.min(1))
    return I, Wt / Wt.sum(1, keepdims=True), D


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def finer(ob):
    me = ob.data
    V0, N0 = get(me.vertices, "co", 3), vnormals(me)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=CUTS, use_grid_fill=True)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    V = get(me.vertices, "co", 3)
    i, w, _ = near3(V0, V)
    N = (N0[i] * w[:, :, None]).sum(1)
    E = get(me.edges, "vertices", 2, np.int32)
    return V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12), E


def mean(X, E):
    s, n = np.zeros_like(X), np.zeros(len(X))
    for a, b in ((0, 1), (1, 0)):
        np.add.at(s, E[:, a], X[E[:, b]])
        np.add.at(n, E[:, a], 1.0)
    return s / np.maximum(n, 1.0)[:, None]


def border_way(me, V, E):
    """way along the patch from its border to each point"""
    n = np.zeros(len(me.edges), int)
    np.add.at(n, get(me.loops, "edge_index", 1, np.int32), 1)
    d = np.full(len(V), 9.0)
    d[E[n == 1].ravel()] = 0.0
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    for _ in range(400):
        o = d.copy()
        np.minimum.at(d, E[:, 0], o[E[:, 1]] + L)
        np.minimum.at(d, E[:, 1], o[E[:, 0]] + L)
        if np.array_equal(o, d):
            break
    return d


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    body = bpy.data.objects["body"]
    Mb = np.array(body.matrix_world)
    Bw = get(body.data.vertices, "co", 3) @ Mb[:3, :3].T + Mb[:3, 3]
    Bc = get(body.data.color_attributes["Col"].data, "color", 4)
    done = 0
    for sd in "LR":
        cap, skin, rim = (bpy.data.objects.get(n + sd) for n in ("cap_", "cap_skin_", "rim_"))
        if cap is None or skin is None or len(cap.data.vertices) > 2000:
            continue
        n0 = len(cap.data.vertices)
        V, N, E = finer(cap)
        M = np.array(cap.matrix_world)
        Vw = V @ M[:3, :3].T + M[:3, 3]
        V0w = Vw.copy()
        box = ((Bw > Vw.min(0) - 0.15) & (Bw < Vw.max(0) + 0.15)).all(1)
        # 0. the patch bridged the hollow above the muzzle: its border hung up to 0.04 over the face and showed as scallops.
        #    Near the border it is laid down on the face, the border itself a little under it (the open socket: no change)
        Bn = (vnormals(body.data) @ np.linalg.inv(Mb[:3, :3]))[box]
        db = border_way(cap.data, Vw, E)
        for _ in range(3):
            i, w, d = near3(Bw[box], Vw, 6)
            nb = (Bn[i] * w[:, :, None]).sum(1)
            nb /= np.linalg.norm(nb, axis=1, keepdims=True) + 1e-12
            h = (((Vw[:, None] - Bw[box][i]) * Bn[i]).sum(2) * w).sum(1)
            low = np.maximum(0.0, h - (0.003 - 0.013 * (1 - ss(0.0, 0.035, db)))) * (1 - ss(0.05, 0.10, db)) * (1 - ss(0.05, 0.08, d))
            for _ in range(3):
                low = 0.5 * low + 0.5 * mean(low[:, None], E)[:, 0]
            Vw = Vw - nb * low[:, None]
        print("[fine_face_patch] %s: %d points laid down on the face, by up to %.3f" % (cap.name, int((np.linalg.norm(Vw - V0w, axis=1) > 0.002).sum()), np.linalg.norm(Vw - V0w, axis=1).max()))
        V = (Vw - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
        cap.data.vertices.foreach_set("co", V.ravel())
        i, w, d = near3(Bw[box], Vw)
        face = (Bc[box][i] * w[:, :, None]).sum(1)
        ca = cap.data.color_attributes["Col"]
        own = get(ca.data, "color", 4)
        for _ in range(2 * CUTS):                                    # the old paint, evened out (no kinks at the old faces' borders)
            own[n0:] += 0.5 * (mean(own, E) - own)[n0:]
        f = ss(NEAR, FAR, d)[:, None]
        C = own.copy()
        C[:, :3] = face[:, :3] * (1 - f) + own[:, :3] * f
        ca.data.foreach_set("color", C.ravel())
        # near its border the patch sinks into the face: lit there as the face too, or its border shows as small scallops
        nb = (Bn[i] * w[:, :, None]).sum(1)
        nb /= np.linalg.norm(nb, axis=1, keepdims=True) + 1e-12
        h = np.abs(((Vw - (Bw[box][i] * w[:, :, None]).sum(1)) * nb).sum(1))
        g = (1 - ss(0.003, 0.012, h)) * (1 - ss(NEAR, FAR, d))
        for _ in range(4):
            g = 0.5 * g + 0.5 * mean(g[:, None], E)[:, 0]
        N = N * (1 - g[:, None]) + (nb @ M[:3, :3]) * g[:, None]
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        cap.data.normals_split_custom_set_from_vertices(N.tolist())
        cap.data.update()
        # the part that stays on the open face: the same points, paint and directions
        Vs, Ns, Es = finer(skin)
        Ms = np.array(skin.matrix_world)
        j, wj, dj = near3(V0w, Vs @ Ms[:3, :3].T + Ms[:3, 3], 1)
        cs = skin.data.color_attributes["Col"]
        Cs = get(cs.data, "color", 4)
        same = dj < 1e-4
        Cs[same] = C[j[same, 0]]
        Ns[same] = N[j[same, 0]]
        Vs[same] = (Vw[j[same, 0]] - Ms[:3, 3]) @ np.linalg.inv(Ms[:3, :3]).T
        skin.data.vertices.foreach_set("co", Vs.ravel())
        cs.data.foreach_set("color", Cs.ravel())
        skin.data.normals_split_custom_set_from_vertices(Ns.tolist())
        skin.data.update()
        # the ring's rows on the face: painted as the patch under them
        if rim is not None and len(rim.data.vertices) == 96 * 11 and "rest" in rim.data.attributes:
            Mr = np.array(rim.matrix_world)
            R = get(rim.data.attributes["rest"].data, "vector", 3) @ Mr[:3, :3].T + Mr[:3, 3]
            cr = rim.data.color_attributes["Col"]
            Cr = get(cr.data, "color", 4)
            k, wk, _ = near3(Vw, R[6 * 96:])
            Cr[6 * 96:, :3] = (C[k] * wk[:, :, None]).sum(1)[:, :3]
            cr.data.foreach_set("color", Cr.ravel())
            rim.data.update()
        print("[fine_face_patch] %s: %d -> %d points, face paint on %d, old paint on %d; cap_skin %d points, %d as the patch"
              % (cap.name, n0, len(V), int((f < 0.5).sum()), int((f >= 0.5).sum()), len(Vs), int(same.sum())))
        done += 1
    if done:
        import soft_lower_lid
        print("[fine_face_patch] lower lids painted anew:", soft_lower_lid.lids_like_cheek())
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("[fine_face_patch] saved", out, "patches", done)


if __name__ == "__main__":
    main()
