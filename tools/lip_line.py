"""A clean paint line round the open mouth (film 5, 2026-12-30: Tali's tongue had a thin pale-brown ragged rim and pink specks outside it).

Cause: the rim is the rolled edge of the lower lip. Several rows of its points carry paint half way between the skin and the mouth (cream
and red make brown), so the edge had a brown band of its own; single points of the skin beside it carried the tongue's pink.
Now a point near the line is either skin or mouth: which one is evened out along the lip (WIDE passes), specks go to the side they lie in,
and only the last step between the two is mixed (EDGE passes). Skin and mouth colours come from the nearest points that are clearly one of the two.
Only paint changes, only near the line. A friend whose skin is as red as the mouth (Pipo's beak) needs `inside` of lip_beak.py.
    blender -b --python tools/lip_line.py -- <character.blend in> <character.blend out>          WIDE=8 EDGE=1 AT=0.5
The middle part (line) needs numpy and scipy only; Blender's own Python has no scipy here, so it was run outside on a dump
(studio/reviews/bomi_trunk/film5b/tali_line.py) and the result written in with apply.py. The same goes for tools/soft_trunk_root.py."""
import os
import sys

import numpy as np

WIDE, EDGE, AT = int(os.environ.get("WIDE", "8")), int(os.environ.get("EDGE", "1")), float(os.environ.get("AT", "0.5"))


def inside(c):
    return np.clip((c[:, 0] / np.maximum(c[:, 1], 1e-4) - 1.25) / 1.0, 0, 1)


def line(K, E, c, inside=inside, say=print, reach=0.06, F=None):
    """K: {key: points} with "Basis", "close", "wide" and "smile"; E: edges; c: paint (n, 4); F: triangles -> new paint"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components, dijkstra
    V, n = K["Basis"], len(K["Basis"])
    mv = np.linalg.norm(K["close"] - V, axis=1) > 0.004
    t = inside(c)

    def parts(m):
        e = E[m[E].all(1)]
        k, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
        return l, np.bincount(l[m], minlength=k)
    red = mv & (t > AT)
    l, s = parts(red)
    core = red & (l == s.argmax())                                   # the mouth is one piece ...
    l, s = parts(mv & ~core)
    skin = mv & ~core & (l == s.argmax())                            # ... and the skin is one piece
    t = np.where(mv, np.where(core, np.maximum(t, 0.51), np.where(skin, np.minimum(t, 0.49), 1.0)), t)
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) + 1e-9
    G = coo_matrix((np.r_[L, L], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
    cut = E[(t[E[:, 0]] > 0.5) != (t[E[:, 1]] > 0.5)]
    cut = np.unique(cut[mv[cut].all(1)])
    near = dijkstra(G, indices=cut, min_only=True, limit=reach) < reach
    deg = np.maximum(np.bincount(E.ravel(), minlength=n), 1)

    def mean(x):
        q = np.zeros_like(x)
        np.add.at(q, E[:, 0], x[E[:, 1]])
        np.add.at(q, E[:, 1], x[E[:, 0]])
        return q / (deg[:, None] if x.ndim > 1 else deg)
    b = (t > 0.5).astype(float)
    for _ in range(WIDE):
        b = np.where(near, 0.5 * b + 0.5 * mean(b), b)
    b = (b > 0.5).astype(float)
    far = np.minimum(dijkstra(G, indices=np.where(b > 0.5)[0], min_only=True, limit=1.0), 1.0) + np.minimum(dijkstra(G, indices=np.where(b < 0.5)[0], min_only=True, limit=1.0), 1.0)
    raw = inside(c)
    pure_s, pure_m = near & (b < 0.5) & (raw < 0.12) & (far > 0.012), near & (b > 0.5) & (raw > 0.9) & (far > 0.006)
    out = c.copy()
    col = []
    for pure in (pure_s, pure_m):                                    # each side's own colour, carried up to and over the line
        _, _, src = dijkstra(G, indices=np.where(pure)[0], min_only=True, return_predecessors=True, limit=0.2)
        q = np.where((src >= 0)[:, None], c[np.maximum(src, 0), :3], c[:, :3])
        for _ in range(6):
            q = np.where((near & ~pure)[:, None], 0.5 * q + 0.5 * mean(q), q)
        col.append(q)
    for _ in range(EDGE):
        b = 0.5 * b + 0.5 * mean(b)
    w = near & (far < reach * 0.5)
    out[w, :3] = col[0][w] * (1 - b[w, None]) + col[1][w] * b[w, None]
    # the tongue's edge or the lining that comes out through the lip in an open or laughing mouth (specks of pink outside the
    # rim): those points are painted as the lip they come through
    if F is not None:
        from scipy.spatial import cKDTree
        T = np.zeros((n, 3))
        hit = np.zeros(n, bool)
        for wide, smile in ((0.7, 1.1), (1.0, 1.15), (1.5, 1.3), (0.35, 0.6)):
            P = V + wide * (K["wide"] - V) + smile * (K["smile"] - V)
            T[:] = 0.0
            fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            for k in range(3):
                np.add.at(T, F[:, k], fn)
            T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]
            lip, red_ = np.where(near & (b < 0.3))[0], np.where(mv & (b > 0.7))[0]
            d, i = cKDTree(P[lip]).query(P[red_], k=3)
            q = P[red_][:, None] - P[lip[i]]
            hit[red_[((q * T[lip[i]]).sum(2) > 0.0005).all(1) & (d[:, 2] < 0.02) & (T[lip[i[:, 0]]][:, 1] > -0.2)]] = True
        b2 = np.maximum(hit.astype(float), 0.7 * mean(hit.astype(float)))
        src = cKDTree(V[pure_s]).query(V)[1]
        out[:, :3] = out[:, :3] * (1 - b2[:, None]) + c[np.where(pure_s)[0][src], :3] * b2[:, None]
        say("[lip_line] %d points of the mouth that come out through the lip painted as the lip" % hit.sum())
    say("[lip_line] %d points on the line, %d near it, %d repainted" % (len(cut), w.sum(), (np.abs(out - c).max(1) > 0.02).sum()))
    return out


if __name__ == "__main__":
    import bpy
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)
    me = bpy.data.objects["body"].data

    def get(d, k, m, t=float):
        q = np.empty(len(d) * m, dtype=t)
        d.foreach_get(k, q)
        return q.reshape(-1, m)

    K = {k.name: get(k.data, "co", 3) for k in me.shape_keys.key_blocks if k.name in ("Basis", "close", "wide", "smile")}
    me.calc_loop_triangles()
    me.color_attributes["Col"].data.foreach_set("color", line(K, get(me.edges, "vertices", 2, np.int32), get(me.color_attributes["Col"].data, "color", 4),
                                                                      F=get(me.loop_triangles, "vertices", 3, np.int32)).ravel())
    me.update()
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
    print("[lip_line] saved", dst)
