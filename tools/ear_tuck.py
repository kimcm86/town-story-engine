"""Tuck the head skin under a floppy ear (nubi, 2026-12-25).

A floppy ear is grown onto the head along its front edge. When it swings back, the stretched skin between head and ear
dips a little below the round head, and head skin that is hidden at rest came through it as a pale "tooth". This tool
works on a finished model: it swings the ears over their range, finds the hidden head points that stand outside the
ear's outer sheet, and sinks them (a soft hollow, a few hundredths of a stud) until none does. Weights, colours and
everything a camera sees at rest from the front half (80 degrees to either side) stay as they are.

  blender -b --python tools/ear_tuck.py -- <avatar folder> <out character.blend> [part name in the flops, default Ear]

Tried before and thrown away: holding the ear's weight back beside the seam (tooth gone, but the ear turned into a wide
flat web with a hard edge), painting the tooth in the ear's colour (a brown smudge when the ear swings forward).
"""
import json
import os
import sys

import numpy as np

BACK = [(f, o) for f in (-30, -24, -18) for o in (-3, 0, 5)]     # (to the front, out) degrees: blender/kids_joints limits
FADE, SEEN, MOST = 0.05, 8, 0.05     # studs over which the hollow starts; pixels that count as seen; deepest hollow


def rot(ef, eo, sx):
    a, b = np.radians(ef), np.radians(-sx * eo)
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    return X @ np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])


def swing(P, ears, ef, eo):
    Q = P.copy()
    for w, pv in ears:
        i = np.where(w > 0)[0]
        Q[i] += w[i, None] * ((P[i] - pv) @ rot(ef, eo, 1 if pv[0] > 0 else -1).T + pv - P[i])
    return Q


def faces_seen(P, F, az, box, ppu):
    """The face on every pixel of a flat (orthographic) view from az (0 = front); -1 = nothing."""
    a = np.radians(az)
    fw, rt = np.array([np.sin(a), np.cos(a), 0.0]), np.array([-np.cos(a), np.sin(a), 0.0])
    x0, x1, z0, z1 = box
    w, h = int((x1 - x0) * ppu), int((z1 - z0) * ppu)
    T, fid = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), np.r_[np.arange(len(F)), np.arange(len(F))]
    x, y, D = ((P @ rt - x0) * ppu)[T], ((z1 - P[:, 2]) * ppu)[T], P @ fw
    A = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
    ok = (x.max(1) > 0) & (x.min(1) < w) & (y.max(1) > 0) & (y.min(1) < h) & (np.abs(A) > 1e-9)
    T, fid, x, y, A = T[ok], fid[ok], x[ok], y[ok], A[ok]
    bx, by = np.floor(x.min(1)).astype(int), np.floor(y.min(1)).astype(int)
    sz = np.maximum(np.ceil(x.max(1)).astype(int) - bx, np.ceil(y.max(1)).astype(int) - by) + 1
    out = []
    for S in np.unique(sz):
        k, g, st = np.where(sz == S)[0], np.arange(S), max(1, 2000000 // (S * S))
        for c0 in range(0, len(k), st):
            q = k[c0:c0 + st]
            gx = bx[q, None, None] + g[None, None, :] + np.zeros((1, S, 1), int)
            gy = by[q, None, None] + g[None, :, None] + np.zeros((1, 1, S), int)
            u, v = gx + 0.5 - x[q, 0][:, None, None], gy + 0.5 - y[q, 0][:, None, None]
            ex = [(x[q, i] - x[q, 0])[:, None, None] for i in range(3)]
            ey = [(y[q, i] - y[q, 0])[:, None, None] for i in range(3)]
            b1 = (u * ey[2] - v * ex[2]) / A[q][:, None, None]
            b2 = (v * ex[1] - u * ey[1]) / A[q][:, None, None]
            b0 = 1 - b1 - b2
            m = (b0 >= 0) & (b1 >= 0) & (b2 >= 0) & (gx >= 0) & (gx < w) & (gy >= 0) & (gy < h)
            t = q[np.where(m)[0]]
            out.append((gy[m] * w + gx[m], (D[T[t]] * np.stack([b0[m], b1[m], b2[m]], 1)).sum(1), fid[t]))
    pix, d, f = (np.concatenate([o[i] for o in out]) for i in range(3))
    o = np.lexsort((d, pix))
    pix, f = pix[o], f[o]
    last = np.r_[pix[1:] != pix[:-1], True]
    fb = np.full(h * w, -1)
    fb[pix[last]] = f[last]
    return fb


def ray(o, d, X, far):
    """First triangle of X (n, 3, 3) on a ray: (distance, index) or None."""
    e1, e2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    a = np.where(np.abs(a) < 1e-14, 1e-14, a)
    s = o - X[:, 0]
    q = np.cross(s, e1)
    u, v, t = (s * h).sum(1) / a, (q @ d) / a, (e2 * q).sum(1) / a
    ok = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.0005) & (t < far))[0]
    return (t[ok].min(), ok[t[ok].argmin()]) if len(ok) else None


def tuck(P, F, ears):
    """The move of every point: inward along its normal, 0 for most."""
    n = len(P)
    w = sum(e[0] for e in ears)
    N = np.zeros_like(P)
    fn = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]])
    for k in range(4):
        np.add.at(N, F[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0)
    E = E[E[:, 0] != E[:, 1]]
    cnt = np.maximum(np.bincount(E.ravel(), minlength=n), 1)

    def mean(x):
        return (np.bincount(E[:, 0], x[E[:, 1]], n) + np.bincount(E[:, 1], x[E[:, 0]], n)) / cnt

    def ring(x):
        y = x.copy()
        np.maximum.at(y, E[:, 0], x[E[:, 1]])
        np.maximum.at(y, E[:, 1], x[E[:, 0]])
        return y
    ear = P[w > 0.05]
    zlo, zhi = ear[:, 2].min(), ear[:, 2].max()
    big = np.abs(P[w > 0.0]).max(0)[:2].max() + 0.3
    box = (-big, big, zlo - 0.3, zhi + 0.3)

    # head skin that lies under the ear at rest
    Tr = np.vstack([F[w[F].max(1) > 0.03][:, [0, 1, 2]], F[w[F].max(1) > 0.03][:, [0, 2, 3]]])
    T = np.vstack([F[w[F].max(1) > 0.05][:, [0, 1, 2]], F[w[F].max(1) > 0.05][:, [0, 2, 3]]])
    lo, hi = ear.min(0) - 0.4, ear.max(0) + 0.4
    cand = np.where((w < 0.35) & np.all((P > lo) & (P < hi), 1) & (np.abs(P[:, 0]) > 0.6 * np.abs(ear[:, 0]).min()))[0]

    def near(Q, X, c, r, far):
        return np.where(np.linalg.norm(c - Q, axis=1) < far + r)[0]
    X = P[Tr]
    c, r = X.mean(1), np.linalg.norm(X - X.mean(1)[:, None], axis=2).max(1)
    under = np.zeros(n, bool)
    for i in cand:
        m = near(P[i], X, c, r, 0.5)
        under[i] = len(m) > 0 and ray(P[i], N[i], X[m], 0.5) is not None
    can = under[F].all(1) & (w[F].max(1) < 0.3)

    # ... and how far it lies (over the surface) from skin a camera sees at rest
    px = np.zeros(n)
    for az in range(-80, 81, 10):
        fb = faces_seen(P, F, az, box, 200)
        px += np.bincount(F[fb[fb >= 0]].ravel(), minlength=n)
    far = np.where((px < SEEN) & np.all((P > lo) & (P < hi), 1), 1e9, 0.0)
    L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    for _ in range(25):
        np.minimum.at(far, E[:, 0], far[E[:, 1]] + L)
        np.minimum.at(far, E[:, 1], far[E[:, 0]] + L)
    fade = np.clip(far / FADE, 0, 1) * (1 - np.clip((w - 0.2) / 0.3, 0, 1))

    def teeth(P_):
        need = np.zeros(n)
        for ef, eo in BACK:
            Q = swing(P_, ears, ef, eo)
            pts = set()
            for az in (35, 60, 85, 110, -35, -60, -85, -110):
                fb = faces_seen(Q, F, az, box, 110)
                fb = np.unique(fb[fb >= 0])
                pts.update(np.unique(F[fb[can[fb]]]).tolist())
            X = Q[T]
            c, r = X.mean(1), np.linalg.norm(X - X.mean(1)[:, None], axis=2).max(1)
            for i in pts:
                if w[i] < 0.3:
                    m = near(Q[i], X, c, r, 0.15)
                    hit = ray(Q[i], -N[i], X[m], 0.15) if len(m) else None
                    if hit:                                    # the first ear skin below it faces out = its outer sheet
                        t3 = X[m[hit[1]]]
                        if np.cross(t3[1] - t3[0], t3[2] - t3[0]) @ N[i] > 0:
                            need[i] = max(need[i], hit[0])
        return need
    need = teeth(P)
    print("[tuck] %d points come through the ear when it swings back, deepest %.3f" % ((need > 0).sum(), need.max()))
    aim, g = np.where(need > 0, need + 0.006, 0), np.zeros(n)
    for it in range(6):
        g = ring(aim)
        for _ in range(40):
            g = np.maximum(0.4 * g + 0.6 * mean(g), aim * 0.9)
        for _ in range(14):
            g = 0.5 * g + 0.5 * mean(g)
        g = np.minimum(g, MOST) * fade
        left = teeth(P - N * g[:, None])
        print("[tuck] round %d: %d points moved, most %.3f; %d still come through, deepest %.3f"
              % (it + 1, (g > 1e-4).sum(), g.max(), (left > 0).sum(), left.max()))
        if not (left > 0).any():
            break
        aim = np.where(left > 0, np.maximum(aim, g) + left + 0.003, aim)
    return -np.where(g > 1e-4, g, 0)[:, None] * N


if __name__ == "__main__":
    import bpy
    a = sys.argv[sys.argv.index("--") + 1:]
    src, out, word = a[0], a[1], (a[2] if len(a) > 2 else "Ear")
    flaps = json.load(open(os.path.join(src, "avatar.json")))["flaps"]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, "character.blend"))
    ob = bpy.data.objects["body"]
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    names = [k for k in flaps if word in k]
    W = {k: np.zeros(n) for k in names}
    gi = {ob.vertex_groups[k].index: k for k in names}
    for v in me.vertices:
        for g_ in v.groups:
            if g_.group in gi:
                W[gi[g_.group]][v.index] = g_.weight
    F = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[2]] for p in me.polygons])
    move = tuck(co + np.array(ob.location), F, [(W[k], np.array(flaps[k]["pivot"], float)) for k in names])
    me.vertices.foreach_set("co", (co + move).ravel())
    for kb in (me.shape_keys.key_blocks if me.shape_keys else []):
        q = np.empty(n * 3)
        kb.data.foreach_get("co", q)
        kb.data.foreach_set("co", (q.reshape(-1, 3) + move).ravel())
    me.update()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
    print("[tuck] saved", out)
