"""An even lip for a friend whose open mouth looks torn (Duru, film 4, 2026-12-30): small pale flecks and dark notches down the sides of the lower lip.

Cause (seen by drawing the posed mesh itself, large, from the film's camera): the band round the lip was cut finer twice (tools/lip_edge.py), but a cut
face stays as flat as it was. The resting lip has folds across it below the corners of the mouth, and every face key still moves each old coarse face
(0.02 wide, 5 pixels in a close shot) as a flat tile with a kink at its border. Two keys at once (a smile that is a little shut) kink it different ways:
the lip folds into steps, the paint line between skin and mouth, which itself ran in scallops, crosses them as teeth, and the light catches the folds
as flecks. Evening out the resting shape alone, the keys alone or the paint alone leaves the other two.
    1. how far each key moves a point is evened out over the fine band (KEYS passes), the resting shape a little (REST passes), the lip's rim and the
       skin just outside it more (SKIN passes): no steps in any mix of keys;
    2. the line between skin and mouth is drawn anew through its own middle, the paint follows it by distance, and the skin beside it is evened out.
Only the fine band changes, fading out to its rim; the lining deeper than IN and the tongue stay as they are. Every key keeps its name and its meaning.
    blender -b --python tools/lip_even.py -- <character.blend in> <character.blend out>          KEYS=300 REST=30 SKIN=100 IN=0.04 BLUR=0.012 SOFT=0.003
The middle part (even) needs numpy only, so a test can run it without Blender."""
import os
import sys

import numpy as np

KEYS, REST, SKIN = int(os.environ.get("KEYS", "300")), int(os.environ.get("REST", "30")), int(os.environ.get("SKIN", "100"))
IN, BLUR, SOFT = float(os.environ.get("IN", "0.04")), float(os.environ.get("BLUR", "0.012")), float(os.environ.get("SOFT", "0.003"))
FINE, FADE = 0.012, 0.03


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def inside(c):
    return np.clip((c[:, 0] / np.maximum(c[:, 1], 1e-4) - 1.15) / 0.45, 0, 1)


def far(E, L, d, ok):
    """distance along the edges `ok` from the points where d is 0 (d: inf elsewhere)"""
    i, j, l = np.r_[E[ok, 0], E[ok, 1]], np.r_[E[ok, 1], E[ok, 0]], np.r_[L[ok], L[ok]]
    for _ in range(4000):
        n = d.copy()
        np.minimum.at(n, i, d[j] + l)
        if np.array_equal(n, d):
            break
        d = n
    return d


def even(K, E, c, say=print):
    """K: {key name: points}, with "Basis"; E: edges; c: paint (n, 4) -> new K, new c, how much of each point changes (0..1)"""
    B = K["Basis"]
    n = len(B)
    L = np.linalg.norm(B[E[:, 0]] - B[E[:, 1]], axis=1)
    # the fine band round the mouth: the largest patch of short edges
    fe = L < FINE
    lab = np.arange(n)
    for _ in range(4000):
        m = lab.copy()
        np.minimum.at(m, E[fe, 0], lab[E[fe, 1]])
        np.minimum.at(m, E[fe, 1], lab[E[fe, 0]])
        m = m[m]
        if np.array_equal(m, lab):
            break
        lab = m
    fv = np.zeros(n, bool)
    fv[E[fe].ravel()] = True
    band = fv & (lab == np.bincount(lab[fv]).argmax())
    eb = band[E[:, 0]] & band[E[:, 1]]
    a = inside(c)
    x = eb & ((a[E[:, 0]] > 0.5) != (a[E[:, 1]] > 0.5))
    d = np.full(n, np.inf)
    d[E[x].ravel()] = 0.0
    u = np.where(a > 0.5, 1, -1) * np.minimum(far(E, L, d, eb), 1.0)             # + into the mouth, - out on the skin
    d = np.full(n, np.inf)
    d[~band] = 0.0
    rim = np.minimum(far(E, L, d, band[E[:, 0]] | band[E[:, 1]]), 1.0)           # how far from the coarse faces
    f = ss(0.0, FADE, rim) * (1 - ss(IN * 0.5, IN, u)) * band
    tongue = (c[:, 0] > 0.6) & (a > 0.99)
    say("KK band %d points, %d on the line, %d change, tongue points among them %d (left alone)" % (band.sum(), x.sum(), (f > 0).sum(), (tongue & (f > 0)).sum()))
    if os.environ.get("TONGUE", "keep") != "soft":                               # soft (Pipo): the few tongue points at the lip go along with it;
        f[tongue] = 0.0                                                          # held still they stood out of the evened lip as spikes
    on = f > 0
    ef = on[E[:, 0]] | on[E[:, 1]]
    i, j = np.r_[E[ef, 0], E[ef, 1]], np.r_[E[ef, 1], E[ef, 0]]
    deg = np.maximum(np.bincount(i, minlength=n), 1).astype(float)

    def mean(X):
        s = np.zeros_like(X)
        np.add.at(s, i, X[j])
        return s / (deg[:, None] if X.ndim > 1 else deg)

    def calm(X, k, w=f):
        X = X.copy()
        ww = w[:, None] if X.ndim > 1 else w
        for _ in range(k):
            X += ww * (mean(X) - X)
        return X

    # 1. the resting shape, a little
    B2 = calm(B, REST)
    # 2. the paint line: where it crosses the edges now, drawn through its own middle
    x = np.where(eb & ((a[E[:, 0]] > 0.5) != (a[E[:, 1]] > 0.5)) & on[E[:, 0]] & on[E[:, 1]])[0]
    t = ((0.5 - a[E[x, 0]]) / (a[E[x, 1]] - a[E[x, 0]]))[:, None]
    P = B2[E[x, 0]] * (1 - t) + B2[E[x, 1]] * t
    near = np.where(on)[0]
    V = B2[near]

    def chunks(m, k=400):
        return [slice(q, min(q + k, m)) for q in range(0, m, k)]

    S = np.zeros_like(P)                                             # at each point of the line: which way the mouth lies
    for q in chunks(len(P), 100):
        D = V[None] - P[q, None]
        S[q] = ((np.exp(-(D ** 2).sum(-1) / (2 * 0.012 ** 2)) * (a[near] - 0.5)[None])[..., None] * D).sum(1)
    S /= np.maximum(np.linalg.norm(S, axis=1), 1e-12)[:, None]
    T = np.zeros_like(P)
    for _ in range(3):
        Q = P.copy()
        for q in chunks(len(P)):
            D = P[None] - P[q, None]
            w = np.exp(-(D ** 2).sum(-1) / (2 * BLUR ** 2)) * np.clip(S[q] @ S.T, 0, 1) ** 2     # (not the other lip's line at a corner)
            w /= w.sum(1)[:, None]
            m = (w[..., None] * D).sum(1)
            C = np.einsum("ij,ijk,ijl->ikl", w, D - m[:, None], D - m[:, None])
            T[q] = np.linalg.eigh(C)[1][:, :, 2]
            Q[q] = P[q] + m - T[q] * (m * T[q]).sum(1)[:, None]      # onto the straight line through its neighbours
        say("KK the line moves by up to %.4f" % np.linalg.norm(Q - P, axis=1).max())
        P = Q
    S -= T * (S * T).sum(1)[:, None]
    S /= np.maximum(np.linalg.norm(S, axis=1), 1e-12)[:, None]
    def across():
        d, kk = np.zeros(len(near)), np.zeros(len(near), int)
        for q in chunks(len(near), 2000):
            D = B2[near[q], None] - P[None]
            k = (D ** 2).sum(-1).argmin(1)
            D = D[np.arange(len(k)), k]
            A = D - T[k] * (D * T[k]).sum(1)[:, None]
            d[q], kk[q] = np.sign((A * S[k]).sum(1)) * np.linalg.norm(A, axis=1), k
        return d, kk

    # 3. the lip's rim and the skin just outside the line, more: dents and folds cross the lip below the corners of the mouth and catch the light
    d, k = across()
    g = np.zeros(n)
    g[near] = ss(-0.008, 0.004, -d) * (1 - ss(0.04, 0.055, -d))
    g *= f * (u < 0.012)
    B1 = B2.copy()
    B2 = calm(B2, SKIN, g)
    say("KK the skin outside the line moves by up to %.4f" % np.abs(B2 - B1).max())
    # 4. the keys: how far each moves a point, evened out
    K2 = {"Basis": B2}
    for name, X in K.items():
        if name != "Basis":
            K2[name] = B2 + calm(X - B, KEYS)
            say("KK %-6s moves a point by up to %.4f (rest: %.4f)" % (name, np.abs(K2[name] - X).max(), np.abs(B2 - B).max()))
    # 5. the paint, by the distance to the line (never sharper than the faces there are wide)
    d, k = across()
    el = np.zeros(n)
    np.add.at(el, i, np.linalg.norm(B2[i] - B2[j], axis=1))
    soft = np.maximum(SOFT, 0.8 * (el / deg)[near])
    af = (a > 0.5).astype(float)
    af[near] = ss(-1, 1, d / soft)
    free = on & (rim > 0) & (np.abs(u) < IN)
    def carry(known):
        """the colour of the `known` points, carried over the others: only known colour counts, never the other side's"""
        v, g = c[:, :3] * known[:, None], known.astype(float)
        fr = (free & ~known).astype(float)
        for _ in range(80):
            v, g = v + fr[:, None] * (mean(v) - v), g + fr * (mean(g) - g)
        return np.where(g[:, None] > 1e-6, v / np.maximum(g, 1e-6)[:, None], c[:, :3])

    skin = carry(a < 0.01)                                                       # the skin's own colour, carried in from outside
    core = carry((a > 0.99) & ~tongue)                                           # the mouth's, carried out to the line
    c2 = c.copy()
    new = skin * (1 - af[:, None]) + core * af[:, None]
    k = (f * (1 - ss(IN * 0.6, IN * 0.9, np.abs(u))))[:, None] * free[:, None]
    c2[:, :3] = c[:, :3] * (1 - k) + new * k
    # the skin beside the line had pale ticks of its own (left by the old line): the skin's paint evened out there, skin with skin only
    sk = (af < 0.02).astype(float)
    wk = f * sk * (rim > 0) * (u < 0.0) * (1 - ss(0.03, 0.05, -u))
    for _ in range(40):
        den = mean(sk)
        c2[:, :3] += (wk * (den > 0))[:, None] * (mean(c2[:, :3] * sk[:, None]) / np.maximum(den, 1e-6)[:, None] - c2[:, :3])
    say("KK paint: %d points repainted, the line moved over %d points" % ((np.abs(c2 - c).max(1) > 0.02).sum(), ((af > 0.5) != (a > 0.5))[free].sum()))
    return K2, c2, f


if __name__ == "__main__":
    import bpy
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)
    me = bpy.data.objects["body"].data

    def get(d, k, m, t=float):
        q = np.empty(len(d) * m, dtype=t)
        d.foreach_get(k, q)
        return q.reshape(-1, m)

    kb = me.shape_keys.key_blocks
    K = {k.name: get(k.data, "co", 3) for k in kb}
    K2, c2, f = even(K, get(me.edges, "vertices", 2, np.int32), get(me.color_attributes["Col"].data, "color", 4))
    for k in kb:
        k.data.foreach_set("co", K2[k.name].ravel())
    me.vertices.foreach_set("co", K2["Basis"].ravel())
    me.color_attributes["Col"].data.foreach_set("color", c2.ravel())
    me.update()
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
    print("KK saved", dst)
