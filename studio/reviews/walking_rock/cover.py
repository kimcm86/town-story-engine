"""The earth and stone cover that hides Duru's shell while he sleeps (test shape, 2026-12-26). numpy only.

python3 cover.py <out.png>   quick look: outline in black and a shaded view from the front, 3/4, the side and the back.
Units and frame: the rock's own (rockrig.py), z = 0 on the ground. Seen in real mossy boulders: broad flat faces that meet
in soft edges, a lower shoulder on one side, creases where blocks meet, no brim: the foot goes straight into the grass;
moss lies on what looks up and hangs over the edges, the steep faces stay bare.
"""
import sys

import numpy as np

import rockrig as RR

SHELL = dict(k=2.2, dome=2.5, flare=0.4)
# blocks: middle, half sizes, seed of its faces, number of faces. The first one is the seat, the others are the bumps
BLOCKS = [((0.05, 0.0, 0.55), (3.02, 2.66, 2.75), 11, 22),
          ((1.95, 0.45, 0.05), (1.45, 1.80, 1.85), 5, 15),              # high shoulder, his right
          ((-2.05, -0.15, -0.05), (1.45, 1.80, 1.35), 23, 14),          # low broad foot, his left
          ((-0.80, 1.75, -0.05), (1.65, 1.15, 1.60), 8, 13),            # lump in front (hides where the head is)
          ((0.80, -1.85, 0.10), (1.80, 1.10, 1.85), 31, 14),            # behind
          ((-1.45, -1.45, 1.20), (1.40, 1.05, 1.72), 3, 15)]            # the hump: breaks the flat top line
TOP = 2.66


def smax(a, k, axis):
    m = a.max(axis)
    return m + k * np.log(np.exp((a - np.expand_dims(m, axis)) / k).sum(axis))


def faces(seed, n):
    """n face directions spread over the ball, with a little disorder, and how far out each face stands"""
    r = np.random.RandomState(seed)
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    a = np.pi * (1 + 5 ** 0.5) * i + r.uniform(0, 6.28)
    d = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1) + r.normal(0, 0.16, (n, 3))
    return d / np.linalg.norm(d, axis=1)[:, None], r.uniform(0.84, 0.97, n)


def block(P, b):
    c, r, seed, n = b
    q = (P - np.array(c)) / np.array(r)
    d, o = faces(seed, n)
    return (smax(q @ d.T - o, 0.055, 1)) * min(r)


def sdf(P):
    D = np.stack([block(P, b) for b in BLOCKS], 1)
    D[:, 0] = smax(np.stack([D[:, 0], P[:, 2] - TOP - 0.05 * P[:, 0] * 0.6], 1), 0.05, 1)     # the seat: nearly flat, leaning a little
    k = 0.13
    m = D.min(1)
    d = m - k * np.log(np.exp(-(D - m[:, None]) / k).sum(1))
    s = np.sort(D, 1)
    return d, s[:, 1] - s[:, 0], D.argmin(1)


def noise(P, seed, f):
    r = np.random.RandomState(seed)
    o = np.zeros(len(P))
    for i in range(9):
        d = r.normal(size=3)
        o += np.sin((P @ (d / np.linalg.norm(d))) * f * (0.6 + 0.2 * i) + r.uniform(0, 6.28))
    return o / 9


def ss(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def build(nu=720, nv=260):
    """-> verts, quads, colours (linear rgb), moss amount. Rays from inside the seat, from under the ground up to the top."""
    C = np.array([0.0, 0.0, 0.45])
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(-0.42, np.pi / 2 - 0.004, nv)
    U, W = np.meshgrid(u, v)
    d = np.stack([np.cos(W) * np.cos(U), np.cos(W) * np.sin(U), np.sin(W)], 2).reshape(-1, 3)
    sh = RR.Shell(**SHELL)

    def inside(P):                                             # in the stone, or in the shell with 0.09 of earth on it
        r = np.hypot(P[:, 0] / 2.82, P[:, 1] / 2.54)
        q = P * [1 / 1.035, 1 / 1.04, 1]
        return (sdf(P)[0] < 0) | (P[:, 2] < sh.top(q[:, 0], q[:, 1]) + 0.09) & (r < 1.04) & (P[:, 2] < 2.7) & ((r < 0.95) | (P[:, 2] < 0.5))
    lo, hi = np.full(len(d), 0.3), np.full(len(d), 6.0)
    for _ in range(26):
        t = (lo + hi) / 2
        ins = inside(C + d * t[:, None])
        lo, hi = np.where(ins, t, lo), np.where(ins, hi, t)
    P = C + d * lo[:, None]
    stone = float((np.abs(sdf(P)[0]) < 0.01).mean())
    P += d * (0.030 * noise(P, 2, 2.6) + 0.012 * noise(P, 4, 7.0))[:, None]

    def normals(P):
        G = P.reshape(nv, nu, 3)
        a = np.roll(G, -1, 1) - np.roll(G, 1, 1)
        b = np.gradient(G, axis=0)
        n = np.cross(a, b)
        return (n / np.maximum(1e-9, np.linalg.norm(n, axis=2))[:, :, None]).reshape(-1, 3)
    n = normals(P)
    _, gap, which = sdf(P)
    crease = 1 - ss(0.02, 0.30, gap)
    f = n[:, 2] + 0.26 * noise(P, 7, 1.7) + 0.09 * noise(P, 9, 5.0) + 0.16 * crease
    moss = ss(0.60, 0.72, f) * ss(0.25, 0.7, P[:, 2] + 0.3 * noise(P, 13, 1.2))
    # small lone patches go: a dot over a band looks like an eye over a mouth
    on, seen = moss.reshape(nv, nu) > 0.6, np.zeros((nv, nu), bool)
    for j0, i0 in zip(*np.where(on)):
        if seen[j0, i0]:
            continue
        seen[j0, i0], todo, k = True, [(j0, i0)], 0
        while k < len(todo):
            j, i = todo[k]
            k += 1
            for b, a in ((j + 1, i), (j - 1, i), (j, (i + 1) % nu), (j, (i - 1) % nu)):
                if 0 <= b < nv and on[b, a] and not seen[b, a]:
                    seen[b, a] = True
                    todo.append((b, a))
        if k < 0.012 * nu * nv:
            q = P[[j * nu + i for j, i in todo]]
            c = q.mean(0)
            print("[moss] patch of", k, "points at", c.round(2), "removed" if k < 0.006 * nu * nv else "kept")
            if k < 0.006 * nu * nv:                          # with its soft edge
                moss *= ss(1.0, 1.5, np.linalg.norm(P - c, axis=1) / max(0.05, np.linalg.norm(q - c, axis=1).max()))
    bare, seen = moss.reshape(nv, nu) < 0.6, np.zeros((nv, nu), bool)       # and small bare holes in the moss close
    for j0, i0 in zip(*np.where(bare)):
        if seen[j0, i0]:
            continue
        seen[j0, i0], todo, k = True, [(j0, i0)], 0
        while k < len(todo):
            j, i = todo[k]
            k += 1
            for b, a in ((j + 1, i), (j - 1, i), (j, (i + 1) % nu), (j, (i - 1) % nu)):
                if 0 <= b < nv and bare[b, a] and not seen[b, a]:
                    seen[b, a] = True
                    todo.append((b, a))
        if k < 0.02 * nu * nv:
            print("[moss] bare hole of", k, "points at", P[[j * nu + i for j, i in todo]].mean(0).round(2), "closed")
            moss[[j * nu + i for j, i in todo]] = 1.0
    g = moss.reshape(nv, nu)                                   # soft, rounded edge: no steps along the grid
    for _ in range(14):
        e = np.concatenate([g[:1], g, g[-1:]])
        g = (4 * g + 2 * (np.roll(g, 1, 1) + np.roll(g, -1, 1) + e[2:] + e[:-2])) / 12
    moss = ss(0.18, 0.82, g).ravel()
    P = P + n * (0.10 * moss + 0.014 * moss * noise(P, 17, 11.0))[:, None]
    n = normals(P)
    # colours, linear
    dark, mid, light = np.array([0.19, 0.158, 0.118]), np.array([0.35, 0.312, 0.245]), np.array([0.56, 0.52, 0.43])
    tone = np.clip(0.46 + 0.45 * noise(P, 21, 1.1) + 0.32 * n[:, 2] + 0.22 * noise(P, 23, 6.0), 0, 1)[:, None]
    col = np.where(tone < 0.5, dark * 0.35 + mid * 0.65 + (mid - dark) * 0.35 * tone * 2, mid + (light - mid) * (tone - 0.5) * 2)
    earth = np.clip(0.85 * crease + (1 - ss(0.0, 0.55, P[:, 2] + 0.25 * noise(P, 27, 2.3))), 0, 1)[:, None]
    col = col * (1 - 0.75 * earth) + np.array([0.185, 0.130, 0.085]) * 0.75 * earth
    g = np.clip(0.5 + 0.5 * noise(P, 31, 2.2) + 0.25 * noise(P, 33, 9.0), 0, 1)[:, None]
    mc = np.array([0.170, 0.270, 0.060]) * (1 - g) + np.array([0.360, 0.480, 0.120]) * g
    col = col * (1 - moss[:, None]) + mc * moss[:, None]
    i, j = np.arange(nu), np.arange(nv - 1)
    J, I = np.meshgrid(j, i, indexing="ij")
    a, b = J * nu + I, J * nu + (I + 1) % nu
    Q = np.stack([a, b, b + nu, a + nu], 2).reshape(-1, 4)
    return P, Q, col, moss, n, stone


def height(P, x, y):
    """top of the cover over (x, y)"""
    q = np.hypot(P[:, 0] - x, P[:, 1] - y)
    return float(P[q < 0.12, 2].max())


def grass(P, seed=4):
    """tufts at the foot and a few in the moss: bent blades, thick enough to read. -> verts, faces, colours"""
    r = np.random.RandomState(seed)
    V, F, K = [], [], []

    def blade(b, out, h, w):
        a = r.uniform(0, 6.28)
        side = np.array([np.cos(a), np.sin(a), 0]) * w
        n = np.cross(side, [0, 0, 1.0]) * 0.6
        i0 = len(V)
        for j, u in enumerate((0, 0.35, 0.7, 1.0)):
            c = b + np.array([out[0] * u * u * 0.5, out[1] * u * u * 0.5, u - 0.16 * u * u]) * h
            q = (1 - u) ** 0.7
            V.extend([c + side * q, c - side * q, c + n * q] if j < 3 else [c])
            K.extend([(np.array([0.10, 0.20, 0.035]) * (1 - u) + np.array([0.25, 0.42, 0.08]) * u)] * (3 if j < 3 else 1))
        for j in range(2):
            for e in range(3):
                F.append([i0 + 3 * j + e, i0 + 3 * j + (e + 1) % 3, i0 + 3 * j + 3 + (e + 1) % 3, i0 + 3 * j + 3 + e])
        for e in range(3):
            F.append([i0 + 6 + e, i0 + 6 + (e + 1) % 3, i0 + 9])

    def tuft(b, d, h, n):
        for _ in range(n):
            o = np.append(d * 0.5 + r.normal(0, 0.45, 2), 0)
            blade(b + np.append(r.uniform(-0.13, 0.13, 2), -0.05), o, h * r.uniform(0.65, 1.1), r.uniform(0.045, 0.065))
    foot = P[(np.abs(P[:, 2]) < 0.06)]
    a = np.arctan2(foot[:, 1], foot[:, 0])
    for t in np.arange(0, 6.28, 6.28 / 15) + r.uniform(-0.17, 0.17, 15):
        q = foot[np.argmin(np.abs(np.angle(np.exp(1j * (a - t)))))]
        d = np.array([np.cos(t), np.sin(t)])
        tuft(np.array([q[0] + d[0] * 0.05, q[1] + d[1] * 0.05, 0.0]), d, r.choice([0.42, 0.55, 0.75]), r.randint(4, 8))
    for x, y in ((-1.75, -1.45), (1.9, 0.9), (-0.9, 1.25)):
        tuft(np.array([x, y, height(P, x, y)]), np.array([x, y]) * 0.2, 0.42, 5)
    return np.array(V), F, np.array(K)


def look(out):
    from PIL import Image
    P, Q, col, moss, n, stone = build()
    print("size", np.ptp(P[P[:, 2] > 0], axis=0).round(2), "part of the surface made by the blocks themselves:", round(stone, 3))
    for x, y in ((1.5, -0.5), (-1.5, -0.5), (0, 0.8)):
        print("top over", (x, y), round(height(P, x, y), 2))
    ims = []
    q = P[Q].mean(1)
    # every quad as 9 points
    w = [(a, b) for a in (0.1, 0.35, 0.6, 0.85) for b in (0.1, 0.35, 0.6, 0.85)]
    c4 = P[Q]
    pts = np.concatenate([(c4[:, 0] * (1 - a) + c4[:, 1] * a) * (1 - b) + (c4[:, 3] * (1 - a) + c4[:, 2] * a) * b for a, b in w])
    cc, nn = np.tile(col[Q[:, 0]], (len(w), 1)), np.tile(n[Q[:, 0]], (len(w), 1))
    for az in (0, 32, 90, 180, 270):
        a, e = np.radians(az), np.radians(8)
        f = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])
        r = np.array([-np.cos(a), np.sin(a), 0])
        up = np.cross(r, f) * -1
        up = up if up[2] > 0 else -up
        W, H, s = 380, 210, 52
        X, Y, Z = (W / 2 + pts @ r * s).astype(int), (H - 35 - pts @ up * s).astype(int), pts @ f
        ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H) & (pts[:, 2] > 0)
        o = np.argsort(Z[ok])
        im, bl = np.full((H, W, 3), 235.0), np.full((H, W, 3), 255.0)
        L = np.clip(nn @ (np.array([0.1, 0.5, 0.85]) * 0.9 - r * -0.45), 0, 1)
        sh = (np.clip(cc * (0.35 + 0.95 * L[:, None]), 0, 1) ** (1 / 2.2) * 255)[ok][o]
        im[Y[ok][o], X[ok][o]] = sh
        bl[Y[ok][o], X[ok][o]] = 0
        ims.append(np.concatenate([bl, im]))
    Image.fromarray(np.concatenate(ims, 1).astype(np.uint8)).save(out)


if __name__ == "__main__":
    look(sys.argv[1])
