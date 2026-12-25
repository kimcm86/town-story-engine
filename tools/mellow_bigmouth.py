"""mellow_bigmouth.py: ONE extra open-mouth pose ("big") for the accepted mellow, nothing else touched (2026-12-25,
film 3 line 13 "very, very wide"; a TEST until the CEO says yes).

    blender -b <accepted>/character.blend --python tools/mellow_bigmouth.py -- <dst dir> [to=2.395] [up=0.1] [wide=0.2] ...

It reads the accepted model, adds the shape key "big" to the body (and one to the drawn
smile line, driven by it, that hides the line) and saves a copy in <dst dir> (avatar.json is copied
byte for byte). No other object, key, colour or weight is written: tools/mellow_bigmouth_same.py proves it.

How the pose is made. It starts from the model's own clean open mouth ("wide" 1.1 with a little "smile") and stretches
the SPACE around it smoothly: skin, lips, tongue and mouth pocket all follow one smooth stretch, so the opening keeps its
soft shape and nothing folds or passes through anything. (Four earlier tries moved each point by how far the jaw moves
it: that gave flaps at the corners, a creased square chin and a tongue on a stalk.)
  * downwards: the collar's height (`floor`) stays, the lower lip goes from `lip` to `to`, the upper lip goes `up` a
    little at the middle and the two upper corners come down by `round` (a soft arch), the nostrils stay;
  * sideways: `wide` at the corners, `low` at the lower lip (a rounder U), nothing at the eyes and cheeks;
  * the back of the tongue goes down less (`tongue`): the jumper's collar is hidden inside the head just under it;
  * last, the skin fold under the chin and the edges of lips and tongue are smoothed a little.
The film shows it with close 0, wide 0, smile 0, big 1. The engine does not know the key: blender/kids3d.py is not changed."""
import os
import shutil
import sys

import numpy as np

PAR = dict(wide0=1.1, smile0=0.45, floor=2.25, lip=2.61, to=2.395, up=0.1, wide=0.2, low=0.55, back=0.05,
           tongue=0.55, round=0.0, line=2.93, fold=60, edge=6, inside=12, unfold=1)
# (the "aah" look, a soft arch instead of a smile: smile0=0.3 to=2.415 up=0.14 round=0.02 line=2.88)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def curve(kx, ky, x):
    """A smooth line through the knots that never overshoots (monotone cubic)."""
    kx, ky = np.array(kx, float), np.array(ky, float)
    h, s = np.diff(kx), np.diff(ky) / np.diff(kx)
    m = np.zeros(len(kx))
    for i in range(1, len(kx) - 1):
        if s[i - 1] * s[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / s[i - 1] + w2 / s[i])
    m[0] = 1.4 * s[0]                                      # (0 here squeezes the chin into a shelf)
    i = np.clip(np.searchsorted(kx, x) - 1, 0, len(h) - 1)
    t = (x - kx[i]) / h[i]
    return (ky[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + ky[i + 1] * t * t * (3 - 2 * t)
            + m[i + 1] * h[i] * t * t * (t - 1))


def big_mouth(W, E, col, **par):
    """W: the points of the starting mouth, E: edges (pairs), col: point colours (linear). Returns the new points."""
    p = dict(PAR)
    p.update(par)
    x, y, z = W.T
    ax = np.abs(x)
    skin = col[:, 1] > 0.12                                # not the dark red pocket
    inner = ~skin | (col[:, 2] > col[:, 1])                # the pocket and the pink tongue
    n = len(W)
    a_, b_ = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]
    deg = np.maximum(np.bincount(a_, minlength=n), 1)

    def mean(v):                                           # the average of each point's neighbours
        if v.ndim == 1:
            return np.bincount(a_, v[b_], n) / deg
        return np.stack([np.bincount(a_, v[b_, j], n) / deg for j in range(3)], 1)

    soft = inner.astype(float)                             # the same as a soft mask: half-pink points are not left behind
    for _ in range(8):
        soft = mean(soft)
    soft = np.clip(1.4 * soft, 0, 1)
    # up and down, as a function of height, with soft ends
    zz = np.linspace(p["floor"] - 0.26, 3.53, 1400)
    f = np.where((zz > p["floor"]) & (zz < 3.27), curve([p["floor"], p["lip"], p["line"], p["line"] + 0.1 - p["round"] / 2, 3.27],
                                                        [0, p["to"] - p["lip"], 0, p["up"], 0], np.clip(zz, p["floor"], 3.27)), 0.0)
    st = zz[1] - zz[0]
    g = np.exp(-0.5 * (np.arange(-180, 181) * st / 0.058) ** 2)
    fz = np.interp(z, zz, np.convolve(f, g / g.sum(), "same"), left=0.0, right=0.0)
    dz = np.where(fz > 0, fz * (1 - ss(0.02, 0.33, ax)), fz * (1 - ss(0.08, 0.6, ax)))
    dz = dz - p["round"] * ss(0.12, 0.27, ax) * (1 - ss(0.27, 0.42, ax)) * np.exp(-((z - 2.99) / 0.09) ** 2)   # softer upper corners
    sx = (p["wide"] + (p["low"] - p["wide"]) * (1 - ss(2.6, 2.95, z))) * (1 - ss(3.03, 3.17, z)) * ss(2.25, 2.6, z)
    dx = sx * x * (1 - ss(0.22, 0.48, ax))
    dy = -p["back"] * np.clip(-dz / (p["lip"] - p["to"]), 0, 1) * ss(1.0, 1.25, y)
    keep = 1 - p["tongue"] * (1 - ss(1.10, 1.32, y)) * (1 - ss(2.80, 2.95, z))
    dz = np.where(dz < 0, dz * (1 + soft * (keep - 1)), dz)
    dy = dy * (1 + soft * (ss(1.15, 1.35, y) - 1))
    P = W + np.c_[dx, dy, dz] * ss(0.45, 0.85, y)[:, None]

    # the fold under the chin (outside an oval round the lips, above the collar)
    x, y, z = P.T
    ax = np.abs(x)
    w = ss(0.75, 1.25, np.hypot(ax / 0.36, (z - 2.75) / 0.42)) * (1 - ss(2.75, 2.95, z))
    w *= ss(p["floor"] - 0.03, p["floor"] + 0.06, z) * (1 - ss(0.8, 1.0, ax)) * ss(0.6, 0.85, y) * skin
    for _ in range(int(p["fold"])):
        P = P + (0.6 * w)[:, None] * (mean(P) - P)
    # the little teeth on the lips' edge (smooth, then swell back so the edge does not shrink)
    x, y, z = P.T
    box = (y > 1.0) & (np.abs(x) < 0.42) & (z > 2.3) & (z < 3.15)
    e = mean(mean(mean((~skin).astype(float))))
    e = np.clip(4 * e * (1 - e), 0, 1) * box
    for _ in range(int(p["edge"])):
        P = P + (0.5 * e)[:, None] * (mean(P) - P)
        P = P - (0.52 * e)[:, None] * (mean(P) - P)
    # tongue and pocket, away from the lips
    q = 0.5 * ss(0.95, 1.0, soft) * ss(0.85, 0.95, y) * (z < 2.95)
    for _ in range(int(p["inside"])):
        P = P + q[:, None] * (mean(P) - P)
    return P


def unfold(P, E, quads):
    """A few hair-thin faces beside the lips are folded over: a white speck under the fur light. Put the two ends of such
    a face's shortest side on one spot: the sliver closes and the faces round it cover the place. (Smoothing round it,
    pushing its corners apart and levelling it were tried: each left a dent that still caught the light.)"""
    n = len(P)
    a_, b_ = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]

    def unit(v):
        return v / np.maximum(np.linalg.norm(v, axis=1), 1e-15)[:, None]

    def folded(P):
        a, b, c, d = (P[quads[:, i]] for i in range(4))    # quads are cut in two the way Blender cuts them
        o = ((np.cross(b - a, c - a) * np.cross(d - a, c - a)).sum(1) > 0)[:, None]
        T = np.r_[np.where(o, quads[:, [0, 1, 3]], quads[:, [0, 1, 2]]), np.where(o, quads[:, [1, 2, 3]], quads[:, [0, 2, 3]])]
        f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        M = unit(np.stack([np.bincount(T.ravel(), np.repeat(f[:, j], 3), n) for j in range(3)], 1))
        for _ in range(4):                                 # which way the skin looks, the slivers averaged out
            M = unit(M + np.stack([np.bincount(a_, M[b_, j], n) for j in range(3)], 1))
        c = P[T].mean(1)
        near = (np.abs(c[:, 0]) < 0.5) & (c[:, 1] > 1.0) & (c[:, 2] > 2.25) & (c[:, 2] < 2.95)     # (not the corners)
        return T[near & (np.linalg.norm(f, axis=1) > 2e-7) & ((unit(f) * M[T].sum(1)).sum(1) < 0)]

    first, P0 = len(folded(P)), P
    P = P.copy()
    for _ in range(10):
        T = folded(P)
        if not len(T):
            break
        t = T[0]
        k = min(range(3), key=lambda i: np.linalg.norm(P[t[i]] - P[t[(i + 1) % 3]]))
        P[[t[k], t[(k + 1) % 3]]] = (P[t[k]] + P[t[(k + 1) % 3]]) / 2
    mv = np.linalg.norm(P - P0, axis=1)
    print("[bigmouth] folded slivers beside the lips: %d -> %d (%d points moved, at most %.4f)" % (
        first, len(folded(P)), (mv > 0).sum(), mv.max()))
    return P


def main():
    import bpy
    a = sys.argv[sys.argv.index("--") + 1:]
    dst, par = a[0], dict(PAR)
    for kv in a[1:]:
        k, v = kv.split("=")
        assert k in par, k
        par[k] = float(v)
    src = os.path.dirname(bpy.data.filepath)
    assert os.path.abspath(dst) != os.path.abspath(src), "never over the accepted model"
    body = bpy.data.objects["body"]
    me = body.data
    kb = me.shape_keys.key_blocks

    def co(k):
        v = np.zeros(len(me.vertices) * 3)
        kb[k].data.foreach_get("co", v)
        return v.reshape(-1, 3)

    ed = np.zeros(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", ed)
    ca = me.color_attributes[0]
    assert ca.domain == "POINT"
    col = np.zeros(len(ca.data) * 4)
    ca.data.foreach_get("color", col)
    B = co("Basis")
    W = B + par["wide0"] * (co("wide") - B) + par["smile0"] * (co("smile") - B)
    P = big_mouth(W, ed.reshape(-1, 2), col.reshape(-1, 4), **par)
    if par["unfold"]:
        P = unfold(P, ed.reshape(-1, 2), np.array([list(f.vertices) for f in me.polygons], int))   # (all faces are quads)
    big = body.shape_key_add(name="big")
    big.data.foreach_set("co", P.ravel())
    big.slider_min, big.slider_max, big.value = 0.0, 1.0, 0.0
    # the drawn smile line goes away as soon as "big" starts (the engine lets it fade until 30 % open, so it floated in the
    # mouth): a second key with the same shape as the line's own "hide", driven only by "big". At big 0 it is exactly 0.
    line = bpy.data.objects["mouthline"]
    lk = line.data.shape_keys
    hd = np.zeros(len(line.data.vertices) * 3)
    lk.key_blocks["hide"].data.foreach_get("co", hd)
    lb = line.shape_key_add(name="big")
    lb.data.foreach_set("co", hd)
    lb.value = 0.0
    dr = lb.driver_add("value").driver
    dr.type = "SCRIPTED"
    for nm, key, path in (("b", me.shape_keys, "big"), ("h", lk, "hide")):
        v = dr.variables.new()
        v.name, v.type = nm, "SINGLE_PROP"
        v.targets[0].id_type, v.targets[0].id = "KEY", key
        v.targets[0].data_path = 'key_blocks["%s"].value' % path
    dr.expression = "max(0.0, min(1.0, b * 25.0) - h)"
    m = np.linalg.norm(P - W, axis=1) > 1e-6
    print("[bigmouth] %d of %d points stretched; x to %.2f, height %.2f to %.2f" % (
        m.sum(), len(P), np.abs(W[m, 0]).max(), W[m, 2].min(), W[m, 2].max()))
    os.makedirs(dst, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(dst, "character.blend"), copy=True)
    shutil.copyfile(os.path.join(src, "avatar.json"), os.path.join(dst, "avatar.json"))
    print("[bigmouth] saved", dst)


if __name__ == "__main__":
    main()
