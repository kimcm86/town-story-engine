"""Is any friend's iris behind fur? The builder's own test (kids_3d.eye_cover), without Blender.

    python3 tools/eye_check.py [--old] [names...]        default: nubi moko lolo tali mellow, each on its own body

Places the eyes the way build() does (on the face, along the face normal), cuts the sockets, and counts iris points
whose view from the front, from 38 degrees on the eye's own side or along the lens axis is blocked by the head. Must be 0.
Exit 1 if any point is covered.
"""
import math
import sys

import numpy as np

import body_field as bf

k = bf.K()
args = [a for a in sys.argv[1:] if not a.startswith("--")]
new = "--old" not in sys.argv
fail = 0
for n in (args or ["nubi", "moko", "lolo", "tali", "mellow"]):
    import os
    old_env = os.environ.pop("K3D_BODY", None)
    if new:
        os.environ["K3D_BODY"] = "1"
    k.set_frame(n)
    spec = k.CAST[n]()
    hs, HO, SH = k.grow_head(spec)
    os.environ.pop("K3D_BODY", None)
    if old_env is not None:
        os.environ["K3D_BODY"] = old_env
    prims = list(spec["prims"])
    head = [q for q in prims if q.part == "Head"]
    base_f = lambda p: k.field(prims, p)                                      # noqa: E731
    y_far = max(2.2, max(float(q.hi[1]) for q in prims if q.part == "Head" and q.op == "add") + 0.1)

    def surf_y(x, z):
        ys = np.linspace(y_far, -0.2, 961)
        d = base_f(np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1))
        return float(ys[np.argmax(d < 0)])
    e = dict(spec["eyes"])
    e["x"], e["r"], e["z"] = e["x"] * hs, e["r"] * hs * 1.2, float((HO + (np.array([0, 0, e["z"]]) - HO) * hs + SH)[2])
    EFLAT, EMBED = e.get("flat", 0.22), e.get("embed", 0.8)
    eyes, eframes = {}, {}
    for sx in (-1, 1):
        sp = np.array([sx * e["x"], surf_y(sx * e["x"], e["z"]), e["z"]])
        nrm = k.grad(base_f, np.array([sp], float))[0]
        nrm = nrm / np.linalg.norm(nrm)
        nrm = nrm * e.get("follow", 1.0) + np.array([0, 1.0, 0]) * (1 - e.get("follow", 1.0))
        eframes[sx] = k.frame_np(nrm)
        eyes[sx] = sp - eframes[sx][:, 1] * e["r"] * EFLAT * EMBED
    socks = [k.ell(eyes[sx], (e["r"] * 1.10, e["r"] * 1.10 * EFLAT, e["r"] * 1.10),
                   rot=[math.degrees(a_) for a_ in k.euler_np(eframes[sx])] if hasattr(k, "euler_np") else (0, 0, 0),
                   op="sub", k=0.02, part="Head") for sx in (-1, 1)]
    for sx, q in zip((-1, 1), socks):              # the socket in the lens frame (no euler round trip)
        Lf, c, rad = eframes[sx], eyes[sx], np.array([e["r"] * 1.10, e["r"] * 1.10 * EFLAT, e["r"] * 1.10])

        def fn(p, Lf=Lf, c=c, rad=rad):
            ql = (p - c) @ Lf
            k0 = np.linalg.norm(ql / rad, axis=1)
            k1 = np.linalg.norm(ql / (rad * rad), axis=1)
            return np.where(k1 < 1e-9, -rad.min(), k0 * (k0 - 1.0) / np.maximum(k1, 1e-9))
        q.fn = fn
    res = k.eye_cover(lambda p: k.field(head + socks, p), eyes, eframes, e["r"], EFLAT, e.get("iris_frac", 0.58),
                      e.get("gaze", 0.3))
    whole = k.eye_cover(lambda p: k.field(head + socks, p), eyes, eframes, e["r"], EFLAT, 0.94, e.get("gaze", 0.3))
    yaw = math.degrees(math.atan2(eframes[1][0, 1], eframes[1][1, 1]))
    print("        whole eye (94 %% of the lens): %d of %d behind fur | lens turned %.0f degrees to the side, flat %.2f"
          % (whole[1][0], whole[1][1], yaw, EFLAT))
    half = max(abs(float(q.hi[0])) for q in head if q.tag in ("head", "muzzle"))
    print("%-7s iris points behind fur: L %d of %d, R %d of %d | eye outer edge x %.2f, head half width (design) %.2f"
          % (n, res[-1][0], res[-1][1], res[1][0], res[1][1], e["x"] + e["r"], half))
    fail += res[-1][0] + res[1][0]
sys.exit(1 if fail else 0)
