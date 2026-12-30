"""face_fit.py [segments, default 2,7,8 = S03, S08, S09]: MEASURES, without Blender, that the cloud's face lies wholly on its
surface in every picture of those segments of the film's plan: every point of the eyes (the widest, looking furthest), the
closed eyes and the mouth must fall on skin that faces the front and is drawn (cloudmesh._face's own rule). Prints the
smallest free rim in studs per segment; below 0 = something of the face would be cut off at the edge."""
import json, os, sys
import numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes", "render")] + [W]
import cloudshape as CS  # noqa: E402
import plan_story  # noqa: E402

KEYS = ("sit", "hat", "beard", "tiptoe", "cover")
d, F = CS.ball(40)
SH = {k: (CS.tiptoe(CS.shape(d, "normal")) if k == "tiptoe" else CS.shape(d, k)) for k in ("normal",) + KEYS}
RES = 0.01


def mask(P, fy):
    q = P[F]
    n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    if (n * (q.mean(1) - P.mean(0))).sum() < 0:
        n = -n
    x0, z0 = P[:, 0].min() - 0.1, P[:, 2].min() - 0.1
    M = np.zeros((int((np.ptp(P[:, 2]) + 0.2) / RES) + 2, int((np.ptp(P[:, 0]) + 0.2) / RES) + 2), bool)
    t = np.linspace(0, 1, 9)
    u, v = [a.ravel()[:, None, None] for a in np.meshgrid(t, t)]
    for i in np.nonzero(n[:, 1] > 0.05)[0]:
        p = ((q[i, 0] * (1 - u) + q[i, 1] * u) * (1 - v) + (q[i, 3] * (1 - u) + q[i, 2] * u) * v).reshape(-1, 3)
        p = p[p[:, 1] > fy]
        M[((p[:, 2] - z0) / RES).astype(int), ((p[:, 0] - x0) / RES).astype(int)] = True
    return M, x0, z0


def rim(M, x0, z0, pts):
    """the smallest distance from the face's points to skin that is not drawn (negative: that far outside)"""
    from scipy.ndimage import distance_transform_edt as edt
    din, dout = edt(M) * RES, edt(~M) * RES
    j, i = ((pts[:, 1] - z0) / RES).astype(int), ((pts[:, 0] - x0) / RES).astype(int)
    ok = (j >= 0) & (j < M.shape[0]) & (i >= 0) & (i < M.shape[1])
    if not ok.all():
        return -9.0
    return float(np.where(M[j, i], din[j, i], -dout[j, i]).min())


def face_pts(fz, fs):
    a = np.linspace(0, 2 * np.pi, 48)
    pts = []
    for sd in (-1, 1):
        for lx in (-1, 1):                                   # the tall eyes at their widest, looking furthest either way
            for ly in (-1, 1):
                pts.append(np.c_[sd * 0.32 + lx * 0.04 + 0.097 * np.cos(a), ly * 0.03 + 0.147 * np.sin(a)])
        pts.append(np.c_[sd * 0.30 + 0.101 * np.cos(a), -0.035 + 0.101 * np.sin(a)])      # closed, happy
    pts.append(np.c_[0.092 * np.cos(a), -0.18 + 0.115 * np.sin(a)])                       # the smile and the small mouth
    p = np.concatenate(pts)
    return np.c_[p[:, 0] * fs, fz + p[:, 1] * fs]


def main(segs):
    FPS, SEG, frames_of, build = plan_story.load(os.path.join(W, "bounce", "clips", "little_cloud"))
    worst = 9.0
    for s in segs:
        fr = json.loads(json.dumps(build(s).bake(FPS), default=float))["cloud5"]["frames"]
        ws = sorted({tuple(f["small"]["w"]) for f in fr if "small" in f and f["small"]["lid"] > 0.01 and f["small"]["w"][-1] < 0.5})
        low = 9.0
        for w in ws:
            wd = dict(zip(KEYS, w))
            P = SH["normal"] + sum(v * (SH[k] - SH["normal"]) for k, v in wd.items() if v)
            rest = max(0.0, 1.0 - sum(wd.get(k, 0.0) for k in CS.FACE))
            fz, fs, fy = (sum(wd.get(k, rest if k == "normal" else 0.0) * CS.FACE[k][i] for k in CS.FACE)
                          / max(1e-6, rest + sum(wd.get(k, 0.0) for k in CS.FACE if k != "normal")) for i in range(3))
            low = min(low, rim(*mask(P, fy), face_pts(fz, fs)))
        print("segment b%02d (%.2f to %.2f s): %d pictures, %d shape mixes with a face, smallest free rim %.2f studs" % (s, SEG[s][1], SEG[s][2], len(fr), len(ws), low))
        worst = min(worst, low)
    print("FACE ON THE SURFACE EVERYWHERE" if worst > 0 else "FACE CUT AT THE EDGE SOMEWHERE")


main([int(a) for a in (sys.argv[1].split(",") if len(sys.argv) > 1 else "2,7,8".split(","))])
