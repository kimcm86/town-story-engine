"""The picnic blanket in the air, film 7 shot 1: a small cloth calculation of our own. Pure numpy, no Blender, always the same result.

Tori and Mellow hold the two far corners, have just shaken the blanket up, bring it down and let go at RELEASE. A net of points with threads that
do not stretch (along, across, slanting), a little stiffness against sharp folds, more in the sewn hem; the air pushes against the face of the cloth,
so the middle stays up like a sail and the free edges come after.

    run(until)          -> (T, N, M, 3) places for t = 0, 1/FPS, ...   x, y = the blanket's own floor places (+y = toward the camera), z = height
    hand(side, t)       where the held corner is (side -1 = x low = Mellow's, +1 = x high = Tori's)
    fine(P, nx, ny)     one moment as a smooth finer net
"""
import functools
import math

import numpy as np

X, Y = 6.8, 4.4                  # wider than the one on the porch: it must be seen beside the basket
N, M = 69, 45                     # points along x and y
FPS = 24
PRE = 0.30                        # the shake before the first picture
RELEASE = 0.26
FLOOR = 0.05


def floor(x, y):
    """the lawn under it is never quite flat: the soft waves of the lying blanket (rainbits.blanket_flat)"""
    e = np.minimum(X / 2 - np.abs(x), Y / 2 - np.abs(y))
    wav = 0.045 * np.sin(x * 1.7 + y * 0.9 + 0.5) * np.sin(y * 1.5 - 0.7) + 0.034 * np.sin(x * 0.8 - y * 2.3 + 1.0)
    return FLOOR + np.maximum(wav, -0.02) * np.clip(e / 0.8, 0, 1) + 0.06 * np.clip(np.sin(x * 2.9 + y * 2.6) * 0.5 + 0.5, 0, 1) ** 3


def _sm(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def hand(side, t):
    """Both hands snap the far edge up before the film begins, then lead it down and a little back."""
    z = 1.60 + 0.38 * _sm(-PRE, -0.10, t) - 0.50 * _sm(-0.02, RELEASE + 0.04, t)
    y = -Y / 2 + 0.06 * _sm(-PRE, -0.1, t) + 0.02 * _sm(0.0, RELEASE, t)
    return side * (X / 2 - 0.44 + 0.16 * _sm(0.05, RELEASE, t)), y, z


def _groups():
    """threads as index pairs in sets that share no point -> [(a, b, rest length, softness)]"""
    idx = np.arange(N * M).reshape(N, M)
    hx, hy = X / (N - 1), Y / (M - 1)
    out = []
    for dx, dy, soft in ((1, 0, 0.0), (0, 1, 0.0), (1, 1, 4e-5), (1, -1, 4e-5), (2, 0, 3e-3), (0, 2, 3e-3), (5, 0, 3e-2), (0, 5, 3e-2)):
        a = idx[:N - dx, max(0, -dy):M - max(0, dy)]
        b = idx[dx:, max(0, dy):M + min(0, dy)]
        I, J = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[1]), indexing="ij")
        par = (I // dx) % 2 if dx else (J // abs(dy)) % 2
        for k in (0, 1):
            m = par == k
            aa, bb = a[m], b[m]
            s = np.full(len(aa), soft)
            if max(dx, abs(dy)) > 1:                                    # the hem is sewn double: it bends in wider waves
                i, j = aa // M, aa % M
                i2, j2 = bb // M, bb % M
                hem = ((j < 3) & (j2 < 3)) | ((j > M - 4) & (j2 > M - 4)) | ((i < 3) & (i2 < 3)) | ((i > N - 4) & (i2 > N - 4))
                s = np.where(hem, soft * 0.35, soft)
            out.append((aa, bb, math.hypot(dx * hx, dy * hy), s[:, None]))
    return out


def _normals(P):
    Q = P.reshape(N, M, 3)
    gx, gy = np.gradient(Q, axis=0), np.gradient(Q, axis=1)
    n = np.cross(gx, gy)
    return (n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-9)).reshape(-1, 3)


@functools.lru_cache(maxsize=4)
def run(until=1.6, sub=44):
    dt = 1.0 / FPS / sub
    u, v = np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, M), indexing="ij")
    w = (v + 1) / 2                                                      # 0 = the held far edge, 1 = the free near edge
    arch = np.sin(np.pi * np.clip(0.10 + 0.80 * w, 0, 1))
    P = np.stack([u * (X / 2 - 0.44 + 0.2 * w), -Y / 2 + w * Y * 0.84, 1.55 + 0.10 * w + 0.62 * (arch - 0.31) * (1 - 0.25 * u * u) + 0.10 * np.cos(5.5 * u + 0.25) * np.sin(4 * w + 0.6)], -1).reshape(-1, 3)
    V = np.zeros_like(P)
    V[:, 2] = (4.2 * w ** 0.7 + 2.0 * (1 - u ** 2) * arch).ravel()        # the shake runs out to the free edge
    gr = _groups()
    uu, ww = u.ravel(), w.ravel()
    c0, c1 = np.arange(N * M).reshape(N, M)[0, 0], np.arange(N * M).reshape(N, M)[-1, 0]
    pins0, pins1 = [c0, c0 + 1, c0 + M], [c1, c1 + 1, c1 - M]
    inv = np.ones(N * M)
    frames, steps = [], int(round((PRE + until) * FPS * sub))
    start = int(round(PRE * FPS * sub))
    for s in range(steps + 1):
        t = -PRE + s * dt
        if s >= start and (s - start) % sub == 0:
            frames.append(P.reshape(N, M, 3).copy())
        held = t < RELEASE
        inv[:] = 1.0
        if held:
            inv[pins0] = inv[pins1] = 0.0
        n = _normals(P)
        wind = np.zeros_like(P)                                          # a light breeze that is not the same everywhere: the ripple runs from the hands outward
        on = 1 - _sm(0.45, 0.75, t)
        wind[:, 2] = on * (3.0 * np.sin(5.2 * ww * 1.3 - 12.0 * t + 0.4 * uu) + 1.6 * np.cos(6.1 * uu) * np.cos(7.0 * t))
        rel = V - wind
        vn = (rel * n).sum(1, keepdims=True)
        V += dt * (np.array((0, 0, -27.0)) - (9.0 - 4.0 * _sm(RELEASE, RELEASE + 0.1, t)) * vn * n - 0.35 * V)
        low = P[:, 2] < floor(P[:, 0], P[:, 1]) + 0.03
        V[low, :2] *= 1 - min(1.0, 14 * dt)
        Q = P + V * dt
        if held:
            for pins, sd in ((pins0, -1), (pins1, 1)):
                h = np.array(hand(sd, t + dt))
                Q[pins[0]] = h
                Q[pins[1]] = h + (0, Y / (M - 1), -0.02)
                Q[pins[2]] = h + (-sd * X / (N - 1), 0, -0.01)
        for a, b, L, soft in (gr if s % 2 else gr[::-1]):
            d = Q[b] - Q[a]
            ln = np.sqrt((d * d).sum(1, keepdims=True)) + 1e-9
            wa, wb = inv[a][:, None], inv[b][:, None]
            lam = (ln - L) / (ln * (wa + wb + soft / (dt * dt) * 1e-3 + 1e-9))
            if soft.max() > 1e-4:
                lam = np.where(ln < L, lam, 0.0)                          # bending only pushes apart
            Q[a] += wa * lam * d
            Q[b] -= wb * lam * d
        Q[:, 2] = np.maximum(Q[:, 2], floor(Q[:, 0], Q[:, 1]))
        V = (Q - P) / dt
        G = V.reshape(N, M, 3)                                           # neighbours calm each other: no trembling threads
        H = np.pad(G, ((1, 1), (1, 1), (0, 0)), mode="edge")
        V = (0.72 * G + 0.28 * 0.25 * (H[2:, 1:-1] + H[:-2, 1:-1] + H[1:-1, 2:] + H[1:-1, :-2])).reshape(-1, 3)
        sp = np.linalg.norm(V, axis=1, keepdims=True)
        V *= np.minimum(1.0, 14.0 / (sp + 1e-9)) * (1 - 0.4 * dt)
        P = Q
    return np.array(frames)


def _basis(n, m):
    """cubic B-spline: m fine values from n coarse ones (ends straight on)"""
    B = np.zeros((m, n + 2))
    for k, x in enumerate(np.linspace(0, n - 1, m)):
        i = min(int(x), n - 2)
        f = x - i
        B[k, i:i + 4] += np.array([(1 - f) ** 3, 3 * f ** 3 - 6 * f ** 2 + 4, -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1, f ** 3]) / 6
    C = B[:, 1:-1].copy()
    C[:, 0] += 2 * B[:, 0]
    C[:, 1] -= B[:, 0]
    C[:, -1] += 2 * B[:, -1]
    C[:, -2] -= B[:, -1]
    return C


@functools.lru_cache(maxsize=4)
def _pair(nx, ny):
    return _basis(N, nx), _basis(M, ny)


def fine(P, nx, ny):
    A, B = _pair(nx, ny)
    return np.einsum("ai,bj,ijk->abk", A, B, P, optimize=True)


def at(t):
    F = run()
    x = min(max(t * FPS, 0.0), len(F) - 1.0)
    i = min(int(x), len(F) - 2)
    return F[i] * (1 - (x - i)) + F[i + 1] * (x - i)
