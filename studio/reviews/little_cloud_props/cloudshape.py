"""Film 5's clouds as plain numbers (numpy only, no Blender): one round mesh, many shapes.

Every shape of the little cloud is the same ball of points, pushed out along the same directions until it meets a
lump made of soft balls. So all shapes share their points and faces, and one shape flows into another by sliding points
(Blender: shape keys). Sizes in studs. Origin: the middle of the underside (beard: the middle of its top, where it hangs).

    dirs, faces = ball(n)                 unit directions and quads of a cube-ball
    P = shape(dirs, "normal")             points of one shape
    SHAPES                                the lumps: normal, sit, hat, beard, tall, cover
    holes(dirs)                           the two patches that open as eye holes in "cover" (a point in every other shape)
"""
import numpy as np

K = 2.6                      # how softly the balls melt into each other


def ball(n=40):
    """cube-ball: 6 faces of n x n quads -> unit directions (N, 3), quads (M, 4)"""
    u = np.tan(np.linspace(-np.pi / 4, np.pi / 4, n + 1))
    idx, pts, faces = {}, [], []

    def vid(p):
        k = tuple(np.round(p, 6))
        if k not in idx:
            idx[k] = len(pts)
            pts.append(p)
        return idx[k]
    for ax in range(3):
        for sg in (-1.0, 1.0):
            g = np.empty((n + 1, n + 1), dtype=int)
            for i in range(n + 1):
                for j in range(n + 1):
                    p = np.zeros(3)
                    p[ax], p[(ax + 1) % 3], p[(ax + 2) % 3] = sg, u[i], u[j]
                    g[i, j] = vid(p / np.linalg.norm(p))
            for i in range(n):
                for j in range(n):
                    q = (g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1])
                    faces.append(q if sg > 0 else q[::-1])
    return np.array(pts), np.array(faces)


def _ring(n, r, z, size, y_squash=1.0, phase=0.0, sizes=None):
    out = []
    for i in range(n):
        a = phase + 2 * np.pi * i / n
        out.append((r * np.cos(a), r * np.sin(a) * y_squash, z, size * (sizes[i % len(sizes)] if sizes else 1.0)))
    return out


# name: (centre the points are pushed out from, balls (x, y, z, radius), flat underside at this z or None)
SHAPES = {
    # 2.8 wide, 1.9 high: six big smooth bumps and one soft tip on top
    "normal": ((0, 0, 0.85), [(0, 0, 0.80, 0.80)] + _ring(6, 0.88, 0.62, 0.56, 0.72, 0.3, (1.0, 0.86, 1.08, 0.9, 1.0, 0.84))
               + [(0.05, 0, 1.32, 0.50), (0.12, 0, 1.68, 0.24)], None),
    # sitting on a head: lower and wider, the underside nearly flat
    "sit": ((0, 0, 0.62), [(0, 0, 0.55, 0.80)] + _ring(6, 0.90, 0.48, 0.54, 0.74, 0.3, (1.0, 0.86, 1.08, 0.9, 1.0, 0.84))
            + [(0.05, 0, 0.98, 0.50), (0.12, 0, 1.30, 0.22)], 0.0),
    # hat: 3.2 wide, 1.3 high, a low brim of bumps and a round crown with the tip
    "hat": ((0, 0, 0.45), [(0, 0, 0.42, 0.80)] + _ring(6, 1.20, 0.30, 0.46, 0.80, 0.3, (1.0, 0.9, 1.05, 0.92, 1.0, 0.88))
            + [(0.0, 0, 0.78, 0.52), (0.10, 0, 1.10, 0.20)], 0.0),
    # beard: 2.2 wide at the top, 1.4 long, thin, tapering to one soft tip; hangs down from the origin
    "beard": ((0, 0, -0.50), [(-0.66, 0, -0.32, 0.40), (0.66, 0, -0.32, 0.40), (0, 0.02, -0.40, 0.50), (-0.34, 0, -0.68, 0.42),
                              (0.34, 0, -0.68, 0.42), (0, 0, -0.95, 0.38), (0.03, 0, -1.20, 0.22)], None),
    # stretched upward (reaching for the big clouds)
    "tall": ((0, 0, 1.3), [(0, 0, 0.75, 0.72)] + _ring(6, 0.60, 0.60, 0.48, 0.75, 0.3, (1.0, 0.86, 1.08, 0.9, 1.0, 0.84))
             + [(0.03, 0, 1.45, 0.62), (0.06, 0, 2.10, 0.50), (0.10, 0, 2.62, 0.30)], None),
    # covering Pipo: 4 wide, 4.3 high, from just above her feet; hollow (nothing inside), two eye holes
    "cover": ((0, 0.1, 2.4), [(0, 0.1, 1.60, 1.55), (0, 0.1, 2.90, 1.45)] + _ring(6, 1.25, 1.20, 0.95, 0.9, 0.3, (1.0, 0.9, 1.05, 0.92, 1.0, 0.88))
              + _ring(5, 0.95, 3.10, 0.85, 0.9, 0.9) + [(0.08, 0.1, 3.90, 0.62), (0.16, 0.1, 4.33, 0.30)], 0.42),
}
EYES = ((-0.50, 3.45), (0.50, 3.45))     # pipo's eyes in the cover (x, z), seen from the front (+y)
EYE_R = 0.36


def shape(dirs, name, steps=220, K=K):
    c, balls, flat = SHAPES[name]
    c = np.array(c, float)
    B = np.array(balls, float)
    reach = float(np.max(np.linalg.norm(B[:, :3] - c, axis=1) + B[:, 3])) * 1.25
    t = np.linspace(0.0, reach, steps)
    best = np.zeros(len(dirs))
    prev = np.full(len(dirs), np.inf)
    for k, tk in enumerate(t):                      # the farthest place along each direction that is still inside the lump
        p = c + dirs * tk
        f = np.zeros(len(dirs))
        for bx, by, bz, br in B:
            f += np.exp(-K * (((p - (bx, by, bz)) ** 2).sum(1) / br ** 2 - 1.0))
        if k:
            cross = (prev >= 1.0) & (f < 1.0)
            w = (prev[cross] - 1.0) / np.maximum(prev[cross] - f[cross], 1e-9)
            best[cross] = t[k - 1] + w * (tk - t[k - 1])
        prev = f
    P = c + dirs * best[:, None]
    if flat is not None:                             # a flat underside
        z = P[:, 2]
        P[:, 2] = np.maximum(z, flat)
    return P


def holes(dirs):
    """(patch of point numbers, number of the middle point) for the two eye holes of "cover" """
    c = np.array(SHAPES["cover"][0], float)
    P = shape(dirs, "cover")
    out = []
    for ex, ez in EYES:
        front = P[:, 1] > c[1]
        d = np.hypot(P[:, 0] - ex, P[:, 2] - ez)
        patch = np.nonzero(front & (d < EYE_R))[0]
        out.append((patch, int(patch[np.argmin(d[patch])])))
    return out


# the family of big clouds: (offset x, y, z of the cloud, balls); together about 14 wide; the second has the low bump
def _big(seed, w, h, d, n, low=None):
    rs = np.random.RandomState(seed)
    balls = [(0, 0, 0.55 * h, 0.5 * h)]
    for i in range(n):
        x = (i / (n - 1) - 0.5) * (w - h * 0.9)
        r = h * (0.36 + 0.16 * np.sin(np.pi * i / (n - 1)) + 0.05 * rs.rand())
        balls.append((x, (rs.rand() - 0.5) * d * 0.35, r * 0.95, r))
        if i % 2 == 0:
            balls.append((x * 0.8, (rs.rand() - 0.5) * d * 0.3, h * 0.62 + 0.1 * h * rs.rand(), h * 0.30))
    if low:
        balls += [(low[0], 0.0, low[1], low[2])]
    return balls


BIG = [((-4.6, 0.6, 0.3), _big(3, 5.2, 2.6, 3.0, 5)),
       ((0.0, 0.0, 0.0), _big(5, 6.4, 3.3, 3.4, 6, low=(-0.5, 0.15, 1.25))),
       ((4.9, -0.5, 0.5), _big(8, 4.8, 2.4, 2.8, 5)),
       ((1.6, 1.9, 1.5), _big(11, 3.6, 2.0, 2.4, 4))]


def big(dirs, i, steps=260):
    off, balls = BIG[i]
    B = np.array(balls, float)
    c = np.array((0.0, 0.0, float(np.average(B[:, 2], weights=B[:, 3] ** 3))))
    SHAPES["_big"] = (tuple(c), balls, None)
    P = shape(dirs, "_big", steps, K=4.0)
    del SHAPES["_big"]
    lowz = min(z - r for _, _, z, r in balls)
    flat = 0.12 * (P[:, 2].max() - lowz)             # smooth underside: the lowest tenth is pressed nearly flat
    z0 = P[:, 2].min()
    P[:, 2] = np.where(P[:, 2] < z0 + flat * 2, z0 + flat + (P[:, 2] - z0 - flat) * 0.35, P[:, 2]) if i != 1 else P[:, 2]
    return P + np.array(off)


if __name__ == "__main__":
    d, f = ball(40)
    for k in SHAPES:
        P = shape(d, k)
        print("%-7s wide %.2f deep %.2f high %.2f (z %.2f to %.2f)" % (k, np.ptp(P[:, 0]), np.ptp(P[:, 1]), np.ptp(P[:, 2]), P[:, 2].min(), P[:, 2].max()))
    print("holes", [(len(p), m) for p, m in holes(d)])
    allp = np.concatenate([big(d, i) for i in range(len(BIG))])
    print("big clouds: wide %.1f deep %.1f, z %.2f to %.2f; low bump reaches %.2f" % (np.ptp(allp[:, 0]), np.ptp(allp[:, 1]), allp[:, 2].min(), allp[:, 2].max(), big(d, 1)[:, 2].min()))


def gap_bump(dirs):
    """how far the low bump of the big clouds hangs under the undersides of the others"""
    return float(min(big(dirs, i)[:, 2].min() for i in (0, 2, 3)) - big(dirs, 1)[:, 2].min())
