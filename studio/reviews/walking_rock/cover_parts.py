"""The earth and moss cover as its own part, already cut into six big clumps that fit together without a gap (2026-12-26).

    python3 cover_parts.py <out.npz>

Every clump is a closed solid: the outside of cover.py, an inside that follows the shell, and walls of earth along the cuts.
Neighbours share their cut line point for point, so nothing shows while they lie on the shell; three clumps lie on each side
of his back, so they can slide off to the left and to the right (never toward the front or the friends on his back).
Frame: the shell's own (rim plane z = 0). numpy only.
"""
import sys

import numpy as np

import cover as CV

AX, AY, FOOT = 2.64, 2.376, -0.10                              # FOOT: the cover reaches this far under the rim (into the grass)
NAMES = ["left_front", "left_side", "left_back", "right_front", "right_side", "right_back"]          # his own left and right
SEEDS = np.array([(-1.35, 1.75), (-2.05, -0.10), (-1.05, -1.70), (1.55, 1.45), (1.95, -0.35), (1.25, -1.90)])


def shell_top(x, y):
    """the arched shell of tools/kids_3d_rock.py from above (nothing outside its brim)"""
    r = np.hypot(x / AX, y / AY)
    up = 0.30 + 2.2 * (1 - np.minimum(1, r * 0.985) ** 2.8) ** 0.62
    up = np.where(r > 1, np.interp(r, [1, 1.066], [0.53, 0.18]), up)
    f = np.clip((y - 0.99) / 1.65, 0, 1)
    up = up + 1.15 * np.exp(-(x / 1.22) ** 4) * f * f * (3 - 2 * f) * (1 - np.clip(up / 1.9, 0, 1)) ** 1.5
    return np.where(r < 1.072, up, -9.0)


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
    ok = keep[Q].all(1)
    earth = np.array([0.150, 0.098, 0.060])
    out = {}
    for k, nm in enumerate(NAMES):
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
        N += [wn] * 4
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
    for k, nm in enumerate(NAMES):
        ids = np.where(own[blade] == k)[0]
        re = -np.ones(len(gv), int)
        re[ids] = np.arange(len(ids))
        f = [[int(re[i]) for i in p] for p in gf if own[blade[p[0]]] == k]
        out[nm + ".gv"], out[nm + ".gc"] = gv[ids].astype(np.float32), gc[ids].astype(np.float32)
        out[nm + ".gf"] = np.array([p + [-1] * (4 - len(p)) for p in f], np.int32).reshape(-1, 4)
    return out


if __name__ == "__main__":
    np.savez_compressed(sys.argv[1], **build())
