"""A tongue that is plain pink up to its edge (film 5, 2026-12-30: Tali's had a thin pale-brown rim, Bomi's a pale band along its back that
read as lower teeth).

Cause, read from the paint: the points round the tongue did not lie between the tongue's pink and the lining's dark red but carried a
third colour, the skin's (Tali: cream mixed in, so brown; Bomi: blue mixed in, so pale lilac), and the step from pink to dark was two
faces wide. Now every point inside the mouth that is not at the lips takes a colour on the straight line from the lining's dark to the
tongue's pink, and the step is a little narrower (under LO of the way it is all dark, over HI all pink).
Only paint changes, only inside the mouth; the lips and the shut face stay as they are.
    blender -b --python tools/plain_tongue.py -- <character.blend in> <character.blend out>          LO=0.15 HI=0.75
The middle part (plain) needs numpy only."""
import os
import sys

import numpy as np

LO, HI = float(os.environ.get("LO", "0.15")), float(os.environ.get("HI", "0.75"))


def ss(p, q, x):
    t = np.clip((x - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def plain(K, E, c, say=print):
    """K: {key: points} with "Basis" and "close"; E: edges; c: paint (n, 4) -> new paint"""
    V = K["Basis"]
    mv = np.linalg.norm(K["close"] - V, axis=1) > 0.02               # the mouth is where the key "close" moves the face
    l0, h0 = V[mv].min(0) - 0.05, V[mv].max(0) + 0.05
    l0[1] -= 1.0
    box = ((V > l0) & (V < h0)).all(1)
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    ins = box & (r > 1.6 * g) & (r > 1.15 * b)                       # red: lining and tongue (not skin of any colour)
    # the skin is the one large patch of points that are not red; small islands of it in the mouth are paint that ran
    idx = np.where(box & ~ins)[0]
    lab = np.full(len(V), -1)
    lab[idx] = idx
    e = E[(lab[E[:, 0]] >= 0) & (lab[E[:, 1]] >= 0)]
    for _ in range(2000):
        m = lab.copy()
        np.maximum.at(m, e[:, 0], lab[e[:, 1]])
        np.maximum.at(m, e[:, 1], lab[e[:, 0]])
        if np.array_equal(m, lab):
            break
        lab = m
    skin = lab == np.bincount(lab[idx]).argmax()

    def grow(m, k):
        for _ in range(k):
            hit = m[E[:, 0]] | m[E[:, 1]]
            m = m.copy()
            m[E[hit].ravel()] = True
        return m

    tong = ins & (b > 0.85 * g) & (r > 0.45) & ~grow(skin, 1)
    if tong.sum() < 20:
        say("[plain_tongue] no tongue found")
        return c
    pink = np.median(c[tong & (r > np.percentile(r[tong], 50))][:, :3], 0)
    isle = box & ~ins & ~skin                                        # (Bomi: the floor of the mouth behind the tongue, 0.2 deep, in dull blue)
    sel = (grow(tong, 3) | grow(isle, 1)) & box & ~skin
    dark = np.median(c[grow(tong, 6) & ins & ~isle & (r < 0.5 * pink[0])][:, :3], 0)
    d = pink - dark
    t = np.clip(((c[:, :3] - dark) @ d) / (d @ d), 0, 1)
    deg = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)
    for _ in range(2):                                               # the edge follows no single face: evened out along the tongue
        m = np.zeros(len(V))
        np.add.at(m, E[:, 0], t[E[:, 1]])
        np.add.at(m, E[:, 1], t[E[:, 0]])
        t = np.where(sel, 0.5 * t + 0.5 * m / deg, t)
    t2 = ss(LO, HI, t)
    new = c.copy()
    off = np.abs(c[:, :3] - (dark + t[:, None] * d)).max(1)
    on = sel & ((t > 0.05) | (off > 0.03)) & ~(grow(skin, 1) & (off < 0.03))
    new[on, :3] = dark + t2[on, None] * d
    ch = np.abs(new - c).max(1) > 0.02
    say("[plain_tongue] lining %s tongue %s; inside %d points, %d repainted (%d of them now all pink, %d all dark)"
        % (dark.round(3), pink.round(3), int(sel.sum()), int(ch.sum()), int((ch & (t2 > 0.99)).sum()), int((ch & (t2 < 0.01)).sum())))
    return new


if __name__ == "__main__":
    import bpy
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)
    me = bpy.data.objects["body"].data

    def get(d, k, m, t=float):
        q = np.empty(len(d) * m, dtype=t)
        d.foreach_get(k, q)
        return q.reshape(-1, m)

    K = {k.name: get(k.data, "co", 3) for k in me.shape_keys.key_blocks if k.name in ("Basis", "close")}
    c2 = plain(K, get(me.edges, "vertices", 2, np.int32), get(me.color_attributes["Col"].data, "color", 4))
    me.color_attributes["Col"].data.foreach_set("color", c2.ravel())
    me.update()
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
    print("[plain_tongue] saved", dst)
