"""The big round shell of the film-4 Duru, as numbers (numpy only): tools/kids_3d_rock.py builds it, the earth cover is fitted to it.

Frame: the middle of the rim plane is 0, x his right, y the way he walks, z up.
"""
import numpy as np

AX, AY = 2.64, 2.376                                  # half width and half length of the shell's rim line (the approved shell x 2.2)
DOME, ARCH, NOTCH = 2.5, 1.15, 0.36                   # NOTCH: over the neck the front edge also draws back, so the head has room
# the front edge over his neck, in the middle: a thick round roll (y, z), from the dome over the top, round the front and back inside
ROLL = np.array([(1.90, 1.40), (1.955, 1.335), (2.02, 1.325), (2.10, 1.335), (2.17, 1.310), (2.225, 1.260), (2.25, 1.19), (2.245, 1.12), (2.21, 1.06),
                 (2.155, 1.02), (2.09, 1.00), (2.02, 1.005), (1.95, 1.035), (1.89, 1.09), (1.845, 1.17), (1.80, 1.28)])


def ss(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def hill(r):
    return 0.30 + (DOME - 0.30) * (1 - np.minimum(1, r * 0.985) ** 2.8) ** 0.62


def arch(x, y, up):
    f = np.clip((y - 0.99) / 1.65, 0, 1)
    return up + ARCH * np.exp(-(x / 1.22) ** 4) * f * f * (3 - 2 * f) * (1 - np.clip(up / 1.9, 0, 1)) ** 1.5


def even(q, n):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1)


def round_off(q, n=6):
    for _ in range(n):
        q = np.concatenate([q[:1], (q[:-2] + 2 * q[1:-1] + q[2:]) / 4, q[-1:]])
    return q


def shell_mesh(lin, nu=480, thick=(0.055, 0.045)):
    """a hollow bowl: over the hill, round the brim, back up inside. -> points, faces, colours. lin: "#rrggbb" -> linear colour"""
    r1 = np.concatenate([np.linspace(0, 0.90, 100)[1:], np.linspace(0.90, 0.999, 26)[1:]])
    out = np.stack([r1, hill(r1)], 1)
    brim = np.array([(1.0, 0.53), (1.004, 0.449), (1.012, 0.41), (1.024, 0.372), (1.037, 0.342), (1.05, 0.30), (1.0605, 0.245), (1.066, 0.18), (1.062, 0.112),
                     (1.052, 0.062), (1.036, 0.022), (1.018, 0.003), (1.0, 0.0), (0.98, 0.0), (0.962, 0.006), (0.951, 0.02)])
    r2 = r1[::-1]
    ins = np.stack([r2 * (1 - thick[0]), hill(r2) * (1 - thick[1])], 1)
    prof = np.concatenate([out, brim, ins])
    n_out = len(out) + 10
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    R, A = np.meshgrid(prof[:, 0], a, indexing="ij")
    x, y = AX * R * np.cos(A), AY * R * np.sin(A)
    up = np.repeat(prof[:, 1][:, None], nu, 1)
    f = np.clip((y - 0.99) / 1.65, 0, 1)
    V = np.stack([x, y - NOTCH * np.exp(-(x / 1.25) ** 4) * f * f * (3 - 2 * f), arch(x, y, up)], 2)
    # the front edge gets thick and round: in the middle the roll above, softer down the two sides of the opening
    m, j = len(prof), nu // 4
    sec = V[:, j, 1:]
    i0 = int(np.argmax(sec[:, 0] > ROLL[0, 0]))                              # where the roll leaves the dome, and where it is back inside
    i1 = len(out) + len(brim) + int(np.argmax(sec[len(out) + len(brim):, 1] > ROLL[-1, 1]))
    D = np.zeros((m, 2))
    D[i0:i1 + 1] = round_off(even(np.concatenate([sec[i0:i0 + 1], ROLL[1:-1], sec[i1:i1 + 1]]), i1 - i0 + 1)) - sec[i0:i1 + 1]
    side = np.zeros((m, 2))
    b0, b1 = len(out), len(out) + len(brim)
    side[b0:b1, 0] = 0.055 * np.sin(np.pi * np.linspace(0, 1, b1 - b0)) ** 0.7       # the brim swells a little outward ...
    side[b1 - 5:b1 + 26, 0] -= 0.13 * np.sin(np.pi * np.linspace(0, 1, 31)) ** 0.8    # ... and the wall behind it is thicker
    ax = AX * np.cos(a)
    mid = np.exp(-(ax / 1.25) ** 4) * (np.sin(a) > 0)
    leg = np.clip(ss(0.30, 0.85, np.sin(a)) - mid, 0, None)
    d = D[:, None] * mid[None, :, None] + side[:, None] * leg[None, :, None]
    n = np.stack([np.cos(a) / AX, np.sin(a) / AY], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    V[:, :, :2] += d[:, :, :1] * n[None]
    V[:, :, 2] += d[:, :, 1]
    V = V.reshape(-1, 3)
    top, bot = len(V), len(V) + 1
    V = np.concatenate([V, [[0, 0, DOME], [0, 0, DOME * (1 - thick[1])]]])
    J, I = np.meshgrid(np.arange(m - 1), np.arange(nu), indexing="ij")
    p, q = J * nu + I, J * nu + (I + 1) % nu
    F = np.stack([p, p + nu, q + nu, q], 2).reshape(-1, 4).tolist()
    F += [[top, i, (i + 1) % nu] for i in range(nu)] + [[bot, (m - 1) * nu + (i + 1) % nu, (m - 1) * nu + i] for i in range(nu)]
    # colours: honey, a darker brim, one cream spot on top and six round it (the approved pattern)
    honey, brimc, petal = lin("#F6BC55"), lin("#E39A3A"), lin("#FFEDB0")
    X, Y = V[:, 0] / AX, V[:, 1] / AY
    rr, an = np.hypot(X, Y), np.arctan2(Y, X)
    f = np.maximum(ss(0.955, 0.990, rr), np.append((ss(i0, i0 + 6, np.arange(m))[:, None] * ss(0.35, 0.75, mid)[None]).ravel(), [0, 0]))[:, None]
    c = honey * (1 - f) + brimc * f
    e = np.hypot(X, Y) / 0.24
    for i in range(6):
        t = np.radians(i * 60 + 30)
        u, w = rr * np.cos(an - t), rr * np.sin(an - t)
        e = np.minimum(e, np.hypot((u - 0.63) / 0.255, w / (0.13 + 0.17 * np.clip(u, 0, 1))))
    f = ss(1.035, 0.965, e)[:, None]
    c = c * (1 - f) + petal * f
    c[n_out * nu:top] = np.array([0.055, 0.040, 0.030])                                       # inside: dark, no honey colour shows through the hole of line 15
    c[bot] = np.array([0.055, 0.040, 0.030])
    return V, F, c


_TOP = None


def shell_top(x, y):
    """the height of the shell over (x, y), read off the finished mesh (-9 outside its brim)"""
    global _TOP
    n, h = 301, 0.02
    if _TOP is None:
        V, F, _ = shell_mesh(lambda c: np.zeros(3), nu=960)
        G = V[:-2].reshape(-1, 960, 3)
        G = np.concatenate([G * (1 - t) + np.roll(G, -1, 0) * t for t in (0, 0.25, 0.5, 0.75)])
        P = np.concatenate([G.reshape(-1, 3), V[-2:]])
        ij = np.round(P[:, :2] / h).astype(int) + n // 2
        _TOP = np.full((n, n), -9.0)
        np.maximum.at(_TOP, (ij[:, 0], ij[:, 1]), P[:, 2])
        for _ in range(6):                                   # close the holes between the points
            e = np.pad(_TOP, 1, constant_values=-9.0)
            q = np.stack([e[2:, 1:-1], e[:-2, 1:-1], e[1:-1, 2:], e[1:-1, :-2]])
            _TOP = np.where((_TOP < -8) & ((q > -8).sum(0) >= 3), np.where(q > -8, q, 0).sum(0) / np.maximum(1, (q > -8).sum(0)), _TOP)
    i, j = np.asarray(x) / h + n // 2, np.asarray(y) / h + n // 2
    i0, j0 = np.clip(np.floor(i).astype(int), 0, n - 2), np.clip(np.floor(j).astype(int), 0, n - 2)
    u, v = np.clip(i - i0, 0, 1), np.clip(j - j0, 0, 1)
    c = [_TOP[i0, j0], _TOP[i0 + 1, j0], _TOP[i0, j0 + 1], _TOP[i0 + 1, j0 + 1]]
    s = c[0] * (1 - u) * (1 - v) + c[1] * u * (1 - v) + c[2] * (1 - u) * v + c[3] * u * v
    return np.where(np.min(c, axis=0) < -8, np.max(c, axis=0), s)
