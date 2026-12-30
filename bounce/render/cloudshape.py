"""Film 5's clouds as plain numbers (numpy only, no Blender): one round mesh, many shapes.

Every shape of the little cloud is the same ball of points, pushed out along the same directions until it meets a
lump made of soft balls. So all shapes share their points and faces, and one shape flows into another by sliding points
(Blender: shape keys). Sizes in studs. Origin: the middle of the underside (beard: the middle of its top, where it hangs).

    dirs, faces = ball(n)                 unit directions and quads of a cube-ball
    P = shape(dirs, "normal")             points of one shape
    SHAPES                                the lumps: normal, sit, hat, beard, cover; tiptoe(P) stretches the normal one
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


_B6 = (1.0, 0.84, 1.10, 0.90, 1.06, 0.80)          # the six bumps are not quite alike
_PH = 1.0472                                     # two bumps flank the front like cheeks, the face lies on the dome between and above them
# name: (centre the points are pushed out from, balls (x, y, z, radius), flat underside at this z or None)
SHAPES = {
    # 2.8 wide, 1.9 high: six clear soft bumps round a body, a round dome and one small soft tip (the hat's bumps are the model)
    "normal": ((0, 0, 0.80), [(0, 0, 0.72, 0.72)] + _ring(6, 0.93, 0.50, 0.47, 0.84, _PH, _B6)
               + [(-0.04, 0.14, 1.12, 0.74), (0.14, 0.06, 1.74, 0.19), (0.17, 0.05, 1.86, 0.10)], None),
    # sitting on a head: lower and wider, the underside flat
    "sit": ((0, 0, 0.55), [(0, 0, 0.46, 0.74)] + _ring(6, 0.95, 0.36, 0.47, 0.84, _PH, _B6)
            + [(-0.04, 0.14, 0.82, 0.70), (0.14, 0.06, 1.38, 0.18), (0.17, 0.05, 1.49, 0.10)], 0.0),
    # hat: 3.2 wide, 1.3 high, a low brim of bumps and a round crown with the tip
    "hat": ((0, 0, 0.45), [(0, 0, 0.42, 0.80)] + _ring(6, 1.14, 0.30, 0.46, 0.84, _PH, _B6)
            + [(0.0, 0, 0.78, 0.52), (0.10, 0, 1.10, 0.20)], 0.0),
    # beard on Tali: the top three quarters of her face wide (1.7), narrowing to ONE round tip, 1.4 long, thin; the two top
    # corners lie back and up along her jaw, so it grows from the chin from the side too. Hangs down from the origin (the chin)
    "beard": ((0, 0, -0.55), [(0, -0.12, -0.46, 0.44), (-0.53, -0.28, -0.22, 0.33), (0.53, -0.28, -0.22, 0.33), (0, 0.10, -0.24, 0.34),
                              (-0.29, 0.02, -0.62, 0.32), (0.29, 0.02, -0.62, 0.32), (0, 0.06, -0.93, 0.30), (0.04, 0.04, -1.16, 0.17)], None),
    # covering Pipo: 4 wide, 4.3 high, from just above her feet; hollow (nothing inside), two eye holes; a slim waist at
    # shoulder height, so that his wing tips (1.7 out) can feel their way out
    "cover": ((0, 0.1, 2.3), [(0, 0.1, 1.36, 1.20), (0, 0.1, 3.03, 1.40), (0, 0.95, 2.42, 1.02)] + _ring(6, 1.24, 1.00, 0.82, 0.9, 0.3, (1.0, 0.9, 1.05, 0.92, 1.0, 0.88))
              + _ring(5, 0.95, 3.15, 0.85, 0.9, 0.9) + [(0.08, 0.1, 3.90, 0.62), (0.16, 0.1, 4.33, 0.30)], 0.42),
}
EYES = ((-0.58, 3.13), (0.58, 3.13))     # pipo's eyes in the cover (x, z), seen from the front (+y), the cover hanging 0.15 up
EYE_R = 0.29                             # only her eyes: no brow, no cheek, no lower lid


# the face on each shape: (eye height z, size, nothing of the face further back than this y). Eyes rather high. cover: no face
FACE = dict(normal=(1.32, 1.15, 0.30), tiptoe=(1.45, 1.15, 0.30), sit=(1.05, 0.98, 0.30), hat=(1.04, 0.80, 0.12), beard=(-0.20, 0.68, -0.15))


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
    if name == "beard":                              # thin, like hair on a chin
        P[:, 1] *= 0.78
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


def tiptoe(P):
    """the normal cloud on tiptoe (reaching for the big clouds): 10 % taller, a little slimmer, the same cloud"""
    return P * (0.95, 0.95, 1.10)


# the family of big clouds, seen from the front (x to the right, z up): each a row of round lobes on a flat-ish underside.
# (offset x, y, z of the cloud, balls (x, y, z, r)); together about 14 wide. The second has the low lobe the little one reaches for.
BIG = [((-4.7, 0.6, 0.5), [(-1.55, 0, 1.00, 1.00), (-0.15, 0.2, 1.40, 1.40), (1.45, 0, 1.05, 1.05), (0.55, -0.5, 2.15, 0.90)]),
       ((0.0, 0.0, 0.0), [(-2.30, 0, 1.10, 1.10), (-0.75, 0.3, 1.65, 1.65), (1.05, 0, 1.45, 1.45), (2.45, 0.2, 0.95, 0.95), (0.25, -0.4, 2.75, 1.10),
                          (-1.55, -0.3, 2.35, 0.85)]),
       ((4.9, -0.5, 0.7), [(-1.35, 0, 0.90, 0.90), (0.0, 0.2, 1.30, 1.30), (1.40, 0, 0.95, 0.95), (-0.5, -0.4, 1.95, 0.80)]),
       ((1.7, 2.2, 2.2), [(-0.95, 0, 0.80, 0.80), (0.20, 0, 1.10, 1.10), (1.15, 0, 0.75, 0.75)])]
LOW = (-0.5, 0.0, 1.25, 1.1)      # the low lobe under the second cloud: x, y, radius, how far it hangs under the flat underside


def big(dirs, i, steps=260):
    off, balls = BIG[i]
    balls = list(balls)
    if i == 1:
        balls.append((LOW[0], LOW[1], LOW[2] - LOW[3] + 0.45, LOW[2]))
    B = np.array(balls, float)
    c = np.array((float(np.average(B[:, 0], weights=B[:, 3] ** 3)), 0.0, float(np.average(B[:, 2], weights=B[:, 3] ** 3))))
    SHAPES["_big"] = (tuple(c), balls, None)
    P = shape(dirs, "_big", steps, K=7.0)
    del SHAPES["_big"]
    zf = 0.45                                         # flat-ish underside: all that hangs under this is pressed to a quarter
    press = np.full(len(P), 0.25)
    if i == 1:                                        # (but not the low lobe)
        r = np.hypot(P[:, 0] - LOW[0], P[:, 1] - LOW[1]) / (LOW[2] * 1.15)
        t = np.clip((1.0 - r) / 0.35, 0.0, 1.0)
        press = 0.25 + 0.75 * t * t * (3 - 2 * t)
    P[:, 2] = np.where(P[:, 2] < zf, zf + (P[:, 2] - zf) * press, P[:, 2])
    return P + np.array(off)


def big_low(dirs):
    """z of the lowest point of the family (the low lobe) and of the flat undersides beside it"""
    return float(big(dirs, 1)[:, 2].min()), float(min(big(dirs, i)[:, 2].min() for i in (0, 2, 3)))


if __name__ == "__main__":
    d, f = ball(40)
    for k in SHAPES:
        P = shape(d, k)
        print("%-7s wide %.2f deep %.2f high %.2f (z %.2f to %.2f)" % (k, np.ptp(P[:, 0]), np.ptp(P[:, 1]), np.ptp(P[:, 2]), P[:, 2].min(), P[:, 2].max()))
    print("holes", [(len(p), m) for p, m in holes(d)])
    allp = np.concatenate([big(d, i) for i in range(len(BIG))])
    P = tiptoe(shape(d, "normal"))
    print("tiptoe  wide %.2f high %.2f" % (np.ptp(P[:, 0]), np.ptp(P[:, 2])))
    P = shape(d, "beard")
    for z in (-0.15, -0.35, -0.6, -0.9, -1.2):
        s_ = P[abs(P[:, 2] - z) < 0.05]
        print("  beard at z %.2f: wide %.2f, y %.2f to %.2f" % (z, np.ptp(s_[:, 0]), s_[:, 1].min(), s_[:, 1].max()))
    print("big clouds: wide %.1f deep %.1f, z %.2f to %.2f; lowest, undersides" % (np.ptp(allp[:, 0]), np.ptp(allp[:, 1]), allp[:, 2].min(), allp[:, 2].max()), big_low(d))
