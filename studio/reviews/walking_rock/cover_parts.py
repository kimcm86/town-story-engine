"""The earth and moss cover as its own part, already cut into six big clumps that fit together without a gap (2026-12-26).

    python3 cover_parts.py <out.npz>

Every clump is a closed solid: the outside of cover.py, an inside that follows the shell, and walls of earth along the cuts.
Neighbours share their cut line point for point, so nothing shows while they lie on the shell; three clumps lie on each side
of his back, so they can slide off to the left and to the right (never toward the front or the friends on his back).
In front three pieces more, the plug: they fill the hole his head and front legs come out of, and pop off first (line 15).
The crust: a thin skin of earth on the shell's own edge and brow round that hole, so that no honey colour shows before line 16;
".g" is the same skin just under the shell's surface (when he shakes, it sinks from one to the other and the honey comes through).
Frame: the shell's own (rim plane z = 0). numpy only.
"""
import os
import sys

import numpy as np

import cover as CV

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
import rock_shell as RS  # noqa: E402
from rock_shell import shell_top  # noqa: E402

AX, AY, FOOT = 2.64, 2.376, -0.10                              # FOOT: the cover reaches this far under the rim (into the grass)
NAMES = ["left_front", "left_side", "left_back", "right_front", "right_side", "right_back"]          # his own left and right
SEEDS = np.array([(-1.35, 1.75), (-2.05, -0.10), (-1.05, -1.70), (1.55, 1.45), (1.95, -0.35), (1.25, -1.90)])


PLUG = ["plug_left", "plug_right", "plug_top"]
PLUG_SEEDS = np.array([(-0.85, 0.45), (0.95, 0.60), (0.15, 1.95)])                                    # across and up
HOLE = np.array([(-0.7, 2.00), (-0.1, 1.80), (0.5, 1.58), (1.05, 1.36), (1.6, 1.20), (1.95, 1.03), (2.2, 0.80), (2.36, 0.52), (2.45, 0.0)])      # height, half width


def in_hole(P, more=0.0):
    """> 0 inside the hole for the head, from the front; the number is about the way to its edge"""
    return np.where(P[:, 1] > 0.3, np.interp(P[:, 2], HOLE[:, 0], HOLE[:, 1], right=-0.5) + more - np.abs(P[:, 0]), -9.0)


def crust(nu=480):
    V, F, _ = RS.shell_mesh(lambda c: np.zeros(3), nu=nu)
    m = (len(V) - 2) // nu
    G = V[:-2].reshape(m, nu, 3)
    n = np.cross(np.roll(G, -1, 1) - np.roll(G, 1, 1), np.gradient(G, axis=0))
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=2))[:, :, None]
    if (n[60, :, 2] < 0).mean() > 0.5:
        n = -n
    e = in_hole(G.reshape(-1, 3), 0.30).reshape(m, nu)                       # 0.30 wider than the hole: its edge lies under the clumps
    k = np.arange(m)[:, None]
    n_out, n_brim = 124, 16
    e = np.where(k < n_out + 6, e, np.minimum(e, 0.02 * (n_out + n_brim + 26 - k)))   # under the edge and a little way up inside
    flat = G.reshape(-1, 3)
    d = 0.020 + 0.022 * np.clip(0.5 + 0.8 * CV.noise(flat, 61, 5.0) + 0.4 * CV.noise(flat, 63, 13.0), 0, 1).reshape(m, nu)
    d = np.where(e > 0, 0.006 + (d - 0.006) * np.clip(e / 0.10, 0, 1), 0.0)
    q = np.array([f for f in F if len(f) == 4])
    q = q[(e.ravel()[q] > 0).all(1)]
    used, inv = np.unique(q, return_inverse=True)
    on, off = (G + n * d[:, :, None]).reshape(-1, 3)[used], (G - n * 0.030).reshape(-1, 3)[used]
    g = np.clip(0.5 + 0.7 * CV.noise(on, 65, 4.0) + 0.5 * CV.noise(on, 67, 12.0), 0, 1)[:, None]
    c = np.array([0.150, 0.100, 0.062]) * (1 - g) + np.array([0.300, 0.235, 0.165]) * g
    nn = n.reshape(-1, 3)[used]
    print("[cover] crust %d points" % len(used))
    return {"crust.v": on.astype(np.float32), "crust.f": inv.reshape(q.shape).astype(np.int32), "crust.c": c.astype(np.float32), "crust.n": nn.astype(np.float32),
            "crust.g": off.astype(np.float32), "crust.outer": np.array(len(used)), "crust.gv": np.zeros((0, 3), np.float32), "crust.gc": np.zeros((0, 3), np.float32),
            "crust.gf": np.zeros((0, 4), np.int32)}


def smooth_cuts(P, I, Q, part, rounds=45, near=6):
    """The pieces are cut along the squares of the net, so the cut runs in little steps. Its points slide along the skin onto a smooth line
    (P outside, I inside). Neighbours share the points, so no gap opens; where three pieces meet, a point stays."""
    e = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    own = np.tile(part, 4)
    key = np.sort(e, 1)
    o = np.lexsort((key[:, 1], key[:, 0]))
    key, own = key[o], own[o]
    two = (key[1:] == key[:-1]).all(1)
    cut = key[1:][two & (own[1:] != own[:-1])]                 # lines between two pieces
    line = np.unique(key, axis=0)
    deg = np.bincount(cut.ravel(), minlength=len(P))
    band = deg > 0
    for _ in range(near):                                      # and the skin next to them goes along
        g = band.copy()
        g[line[:, 0]] |= band[line[:, 1]]
        g[line[:, 1]] |= band[line[:, 0]]
        band = g
    rim = np.zeros(len(P), bool)
    u, c = np.unique(key, axis=0, return_counts=True)
    rim[u[c == 1].ravel()] = True                              # the foot of the cover stays
    move, skin = (deg == 2) & ~rim, band & (deg == 0) & ~rim
    n = np.bincount(line.ravel(), minlength=len(P))
    P, I = P.copy(), I.copy()
    P0 = P.copy()
    for k in range(rounds):
        for X in (P, I):
            for ed, who, cnt, w in ((cut, move, deg, 0.5), (line, skin, n, 0.35)):
                sm = np.zeros_like(X)
                np.add.at(sm, ed[:, 0], X[ed[:, 1]])
                np.add.at(sm, ed[:, 1], X[ed[:, 0]])
                X[who] += w * (sm[who] / cnt[who][:, None] - X[who])
    d = np.linalg.norm(P - P0, axis=1)
    print("[cover] cut line: %d points, moved %.3f on average, %.3f at most" % (move.sum(), d[move].mean(), d.max()))
    return P, I


def build(nu=600, nv=220):
    P, Q, col, moss, n, _ = CV.build(nu, nv)
    C = np.array([0.0, 0.0, 0.45])
    G = P.reshape(nv, nu, 3)
    # the arch of the shell's front needs a little more earth: push the cover out where it is thinner than 0.07
    t = np.linspace(0.3, 1.2, 181)
    d = P - C
    deep = np.zeros(len(P))                                     # the last place on the ray that is still shell (share of the way)
    for u in t:
        q = C + d * u
        deep = np.where((q[:, 2] < shell_top(q[:, 0], q[:, 1])) & (q[:, 2] > -0.02), u, deep)
    L = np.linalg.norm(d, axis=1)
    need = np.clip(deep + 0.07 / L - 1, 0, None).reshape(nv, nu)
    raw = need.copy()
    for i in range(100):                                        # first spread wide, then smooth: a soft swelling, no steps
        e = np.concatenate([need[:1], need, need[-1:]])
        near = np.stack([need, np.roll(need, 1, 1), np.roll(need, -1, 1), e[2:], e[:-2]])
        need = near.max(0) if i < 12 else (4 * near[0] + 2 * near[1:].sum(0)) / 12
    print("[cover] earth over the shell before: %d points thinner than 0.07 (most %.2f)" % ((raw > 0).sum(), (raw.ravel() * L).max()))
    P = C + d * (1 + need.ravel())[:, None]
    if raw.max() > 0:
        G = P.reshape(nv, nu, 3)
        n = np.cross(np.roll(G, -1, 1) - np.roll(G, 1, 1), np.gradient(G, axis=0)).reshape(-1, 3)
        n /= np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
    # the foot: rows under FOOT are laid on it
    keep = P[:, 2] > FOOT - 0.12
    P[:, 2] = np.maximum(P[:, 2], FOOT)
    # inside of the clumps: 0.02 off the shell, never closer than 0.05 to the outside
    ti = np.zeros(len(P))
    d = P - C
    for u in np.linspace(0.3, 1.0, 211):
        q = C + d * u
        r = np.hypot(q[:, 0] / AX, q[:, 1] / AY)
        ins = (q[:, 2] < shell_top(q[:, 0], q[:, 1]) + 0.02) | (r < 1.075) & (q[:, 2] < 0.2)
        ti = np.where(ins, u, ti)
    I = C + d * np.minimum(ti + 0.008, 1 - 0.05 / np.linalg.norm(d, axis=1))[:, None]
    # which clump: the nearest seed, on a bent map, so that the cuts run like cracks
    m = P[Q].mean(1)
    w = np.stack([CV.noise(m, 41, 2.0) * 0.55 + CV.noise(m, 43, 6.0) * 0.16, CV.noise(m, 47, 2.0) * 0.55 + CV.noise(m, 49, 6.0) * 0.16], 1)
    D = np.linalg.norm((m[:, :2] + w)[:, None] - SEEDS[None], axis=2)
    part = D.argmin(1)
    hole = in_hole(m) + 0.07 * CV.noise(m, 51, 3.0) + 0.03 * CV.noise(m, 53, 9.0)
    wz = m[:, [0, 2]] + w * 0.5
    part = np.where(hole > 0, len(NAMES) + np.linalg.norm(wz[:, None] - PLUG_SEEDS[None], axis=2).argmin(1), part)
    names = NAMES + PLUG
    far = in_hole(P) > -0.1                                     # the plug leaves room for the crust on the shell behind it
    I = np.where(far[:, None], C + d * np.minimum(ti + 0.06 / np.linalg.norm(d, axis=1), 1 - 0.05 / np.linalg.norm(d, axis=1))[:, None], I)
    ok = keep[Q].all(1)
    earth = np.array([0.150, 0.098, 0.060])
    out = crust()
    P, I = smooth_cuts(P, I, Q[ok], part[ok])
    for k, nm in enumerate(names):
        q = Q[ok & (part == k)]
        e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
        key = np.sort(e, 1)
        _, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
        b = e[first[cnt == 1]]                                  # the cut line, running round the clump
        used, inv = np.unique(q, return_inverse=True)
        q2, nn = inv.reshape(q.shape), len(used)
        bi = np.searchsorted(used, b)
        V = [P[used], I[used]]
        F = [q2, q2[:, ::-1] + nn]
        K = [col[used], np.tile(earth, (nn, 1))]
        N = [n[used], -n[used]]
        # walls with their own points: outer edge, inner edge
        nb = len(b)
        V += [P[b[:, 0]], P[b[:, 1]], I[b[:, 1]], I[b[:, 0]]]
        o = 2 * nn
        F.append(np.stack([o + np.arange(nb) + nb, o + np.arange(nb), o + np.arange(nb) + 3 * nb, o + np.arange(nb) + 2 * nb], 1))
        wn = np.cross(P[b[:, 1]] - P[b[:, 0]], I[b[:, 0]] - P[b[:, 0]])
        wn = -wn / np.maximum(1e-9, np.linalg.norm(wn, axis=1))[:, None]
        ids, at = np.unique(b, return_inverse=True)              # soft light along the wall
        sm = np.zeros((len(ids), 3))
        at = at.reshape(b.shape)
        np.add.at(sm, at[:, 0], wn)
        np.add.at(sm, at[:, 1], wn)
        sm /= np.maximum(1e-9, np.linalg.norm(sm, axis=1))[:, None]
        wa, wb = [np.where((sm[at[:, i]] * wn).sum(1)[:, None] > 0.6, sm[at[:, i]], wn) for i in (0, 1)]
        N += [wa, wb, wb, wa]
        K += [np.tile(earth * 1.25, (nb, 1))] * 2 + [np.tile(earth, (nb, 1))] * 2
        out[nm + ".v"], out[nm + ".f"], out[nm + ".c"], out[nm + ".n"] = (np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32),
                                                                         np.concatenate(K).astype(np.float32), np.concatenate(N).astype(np.float32))
        out[nm + ".outer"] = np.array(nn)
        print("[cover] %-11s %6d points, outside %.1f x %.1f x %.1f, thickness %.2f to %.2f" % (
            (nm, len(out[nm + ".v"])) + tuple(np.ptp(P[used], axis=0)) + tuple(np.percentile(np.linalg.norm(P[used] - I[used], axis=1), (2, 98)))))
    # grass: every blade goes with the clump it grows on
    gv, gf, gc = CV.grass(P)
    gv = gv.copy()
    blade = np.arange(len(gv)) // 10
    base = gv[::10]
    low = base[:, 2] < 0.12
    gv[:, 2] += np.where(low, FOOT + 0.03, 0)[blade]
    qm = m[ok]
    own = part[ok][[int(np.argmin(np.linalg.norm(qm - p, axis=1))) for p in base]]
    for k, nm in enumerate(names):
        ids = np.where(own[blade] == k)[0]
        re = -np.ones(len(gv), int)
        re[ids] = np.arange(len(ids))
        f = [[int(re[i]) for i in p] for p in gf if own[blade[p[0]]] == k]
        out[nm + ".gv"], out[nm + ".gc"] = gv[ids].astype(np.float32), gc[ids].astype(np.float32)
        out[nm + ".gf"] = np.array([p + [-1] * (4 - len(p)) for p in f], np.int32).reshape(-1, 4)
    return out


if __name__ == "__main__":
    np.savez_compressed(sys.argv[1], **build())
