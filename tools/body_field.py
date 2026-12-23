"""The bare body of a kids3d friend as numbers, without Blender (body-type studies).

    import body_field as bf
    b = bf.body("moko", new=True)        # prims with the head grown and placed, eye places, pivots
    D, xs, ys, zs = bf.grid(b["prims"], vox=0.04)
    front, side = bf.silhouettes(b, px_per_unit=36.9)      # head-less black shapes (bool arrays, feet on the last row)

It stubs bpy / mathutils and imports tools/kids_3d.py, so the shapes are the builder's own. new=True turns the
per-friend bodies on (K3D_BODY=1), new=False gives the shared frame (the model as it was).
Not here: the mouth, the eyes (only their places), clothes, skin weights.
"""
import math
import os
import sys
import types

import numpy as np

_K = None
HIDE = ("tail", "plate", "horn", "ear", "gill", "mane")         # tags hidden for the silhouette test (and every Head shape)


def K():
    global _K
    if _K is None:
        if "bpy" not in sys.modules:
            sys.modules["bpy"] = types.ModuleType("bpy")
            mu = types.ModuleType("mathutils")

            class Euler:
                def __init__(self, a, order="XYZ"):
                    self.a = a

                def to_matrix(self):
                    x, y, z = self.a
                    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
                    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
                    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
                    return rz @ ry @ rx
            mu.Euler, mu.Matrix, mu.Vector = Euler, object, object
            sys.modules["mathutils"] = mu
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        os.environ.setdefault("KIDS3D_EXTRA", "kids_3d_toon")       # mellow = the look team's head (mellow2)
        import kids_3d
        _K = kids_3d
    return _K


def body(name, new=True):
    k = K()
    old_env = os.environ.pop("K3D_BODY", None)
    if new:
        os.environ["K3D_BODY"] = "1"
    try:
        piv = k.set_frame(name)
        spec = k.CAST[name]()
        hs, HO, SH = k.grow_head(spec)
        fr = dict(k.FR)
    finally:
        os.environ.pop("K3D_BODY", None)
        if old_env is not None:
            os.environ["K3D_BODY"] = old_env
        k.set_frame(name)
    prims = [q for q in spec["prims"] if q.op in ("add", "sub")]
    e = spec["eyes"]
    eye = dict(x=e["x"] * hs, z=float((HO + (np.array([0, 0, e["z"]]) - HO) * hs + SH)[2]), r=e["r"] * hs * 1.2)
    head = [q for q in prims if q.part == "Head" and q.op == "add" and q.tag in ("head", "muzzle")]
    return dict(name=name, prims=prims, eye=eye, pivots=piv, frame=fr, hs=hs,
                chin=float(min(q.lo[2] for q in head)), top=float(max(q.hi[2] for q in head)))


def bare(b):
    """The shapes of the silhouette test: no head, ears, horns, gills, crest, tail; the neck stays."""
    return [q for q in b["prims"] if q.tag not in HIDE and (q.part != "Head" or q.tag == "neck")]


def grid(prims, vox=0.04):
    k = K()
    lo = np.min([q.lo for q in prims if q.op == "add"], 0)
    hi = np.max([q.hi for q in prims if q.op == "add"], 0)
    return k.grid_field(prims, lo, hi, vox)


def _resample(F, a0, a1, c0, c1, ppu, half_w, height):
    """A 2D field F on axes (a0 across, a1 up) -> a picture half_w*2 wide, `height` high, 0 across in the middle,
    up = 0 on the last row."""
    from scipy.ndimage import map_coordinates
    W, H = int(round(2 * half_w * ppu)), int(round(height * ppu))
    u = (np.arange(W) + 0.5) / ppu - half_w
    v = (H - np.arange(H) - 0.5) / ppu
    iu = (u - a0[0]) / (a0[1] - a0[0])
    iv = (v - a1[0]) / (a1[1] - a1[0])
    gu, gv = np.meshgrid(iu, iv)
    return map_coordinates(np.minimum(F, 1.0), [gu, gv], order=1, mode="constant", cval=1.0)


def cloth_grid(b, D, xs, ys, zs):
    """The same grid with the friend's clothes added (the builder's garment fields, fitted to this body)."""
    k = K()
    old_env = os.environ.pop("K3D_BODY", None)
    if b["frame"]:
        os.environ["K3D_BODY"] = "1"
    try:
        k.set_frame(b["name"])
        spec = k.CAST[b["name"]]()
        k.fit_clothes(spec)
        k.grow_head(spec)
        P = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)
        adds = [q for q in spec["prims"] if q.op == "add"]
        for g_ in spec.get("garments", []):
            sub = [q for q in adds if q.tag in g_["over"] or q.part in g_["over"]]
            th = g_.get("thick", 0.05)
            out = []
            for i in range(0, len(P), 400000):
                p = P[i:i + 400000]
                d = k.field(sub, p) - th if sub else np.full(len(p), 1e3)
                for q in g_.get("extra", []):
                    d = k.smin(d, q.fn(p), q.k)
                for q in g_.get("region", []):
                    d = k.smax(d, q.fn(p) if q.op == "add" else -q.fn(p), q.k)
                for q in g_.get("extra_after", []):
                    d = k.smin(d, q.fn(p), q.k)
                out.append(d)
            D = np.minimum(D, np.concatenate(out).reshape(D.shape))
    finally:
        os.environ.pop("K3D_BODY", None)
        if old_env is not None:
            os.environ["K3D_BODY"] = old_env
        k.set_frame(b["name"])
    return D


def silhouettes(b, ppu, vox=0.03, half_w=2.5, height=6.0, headless=True, cloth=False):
    """(front, side) bool pictures at ppu pixels per stud, the root axis in the middle column, the ground on the
    last row. The body is cut at the chin when headless. front: x across. side: y across (the friend looks right)."""
    key = ("proj", vox, headless, cloth)
    if key not in b:
        prims = bare(b) if headless else b["prims"]
        D, xs, ys, zs = grid(prims, vox)
        if cloth:
            D = cloth_grid(b, D, xs, ys, zs)
        if headless:
            D = np.where(zs[None, None, :] > b["chin"], 1.0, D)
        b[key] = (D.min(1), D.min(0), xs, ys, zs)
    F, S, xs, ys, zs = b[key]
    return (_resample(F, xs, zs, 0, 0, ppu, half_w, height) < 0, _resample(S, ys, zs, 0, 0, ppu, half_w, height) < 0)


def body_height(b, vox=0.03):
    """Height of the head-less body (ground to the chin cut or the top of the shoulders) in studs."""
    f, s = silhouettes(b, 100.0, vox)
    return (f.shape[0] - min(np.nonzero(f.any(1))[0].min(), np.nonzero(s.any(1))[0].min())) / 100.0


def fit(im, H, W):
    """Cut or pad a bool picture to H x W, keeping the ground row and the middle column."""
    out = np.zeros((H, W), bool)
    h, w = min(H, im.shape[0]), min(W, im.shape[1])
    x0, X0 = (im.shape[1] - w) // 2, (W - w) // 2
    out[H - h:, X0:X0 + w] = im[im.shape[0] - h:, x0:x0 + w]
    return out


def iou(a, c, shift=0):
    """Overlap of two bool pictures of the same size: shared area / joined area, at the best sideways shift
    of up to `shift` pixels (the strict reading: no hiding behind a different stance)."""
    best = 0.0
    for d in range(-shift, shift + 1):
        m = np.roll(c, d, 1)
        best = max(best, float((a & m).sum()) / max(1, float((a | m).sum())))
    return best


def overlaps(bodies, px=180, nubi_h=4.875, vox=0.03, shift=10, cloth=False):
    """{(a, b): dict(front_real, side_real, front_equal, side_equal)} for every pair. cloth: with their clothes on."""
    real = {b["name"]: silhouettes(b, px / nubi_h, vox, cloth=cloth) for b in bodies}
    eq = {b["name"]: tuple(fit(m_, px + 8, 3 * px) for m_ in silhouettes(b, px / body_height(b, vox), vox, cloth=cloth))
          for b in bodies}
    out = {}
    for i, a in enumerate(bodies):
        for c in bodies[i + 1:]:
            n, m = a["name"], c["name"]
            out[(n, m)] = dict(front_real=iou(real[n][0], real[m][0], shift), side_real=iou(real[n][1], real[m][1], shift),
                               front_equal=iou(eq[n][0], eq[m][0], shift), side_equal=iou(eq[n][1], eq[m][1], shift))
    return out


def _span(prims, vox, axis, z):
    """Width along axis (0 = x, 1 = y) of the given shapes at height z."""
    D, xs, ys, zs = grid(prims, vox)
    k = int(np.argmin(np.abs(zs - z)))
    occ = (D[:, :, k] < 0).any(1 - axis)
    return float(occ.sum() * vox)


def measure(b, vox=0.02):
    """Sizes of the bare body in studs. shoulder_w: across both arms at the shoulder joint. belly_w / depth: the
    torso alone (no arms) at its widest / deepest between hip and shoulder. hip_w: across the legs and hips at the
    hip joint. leg_len: ground to the crotch. leg / arm thickness: front-to-back at the middle of the limb.
    arm_len: shoulder joint to the fingertips. neck_len: shoulder top to the chin. total: ground to the top of the
    head (no ears, horns, crest)."""
    f, s = silhouettes(b, 100.0, vox)
    H, W = f.shape
    piv = b["pivots"]
    shz, hpz = piv["Right Arm"][2], piv["Right Leg"][2]
    wid = lambda z: float(f[H - 1 - int(round(z * 100))].sum()) / 100.0           # noqa: E731
    tors = [q for q in b["prims"] if q.part == "Torso" and q.tag in ("torso", "shoulder")]
    D, xs, ys, zs = grid(tors, vox)
    zi = (zs > hpz) & (zs < shz - 0.25)
    occ = D[:, :, zi] < 0
    mid = np.nonzero(f[:, W // 2])[0]
    crotch = (H - 1 - mid.max()) / 100.0
    leg = [q for q in b["prims"] if q.part == "Right Leg" and q.tag == "leg"]
    arm = [q for q in b["prims"] if q.part == "Right Arm"]
    Da, ax_, ay_, az_ = grid(arm, vox)
    arm_z = az_[(Da < 0).any((0, 1))]
    low = (Da[:, :, int(np.argmax((Da < 0).any((0, 1)))) + 2] < 0).any(1)          # the fingertips: how far out
    arm_l = float(np.hypot(shz - arm_z.min(), ax_[low].mean() - piv["Right Arm"][0]))
    sh_top = float(zs[(D < 0).any((0, 1))].max())
    low_b = [q for q in b["prims"] if q.tag in ("torso", "leg")]
    return dict(shoulder_w=wid(shz), belly_w=float(occ.any(1).sum(0).max() * vox), depth=float(occ.any(0).sum(0).max() * vox),
                hip_w=max(_span(low_b, vox, 0, z) for z in (hpz, hpz + 0.15, hpz + 0.3)), torso_len=sh_top - crotch, leg_len=crotch,
                leg_thick=_span(leg, vox, 1, (hpz + 0.3) / 2 + 0.05),
                arm_len=arm_l, arm_thick=_span([q for q in arm if q.tag in ("upperarm", "forearm")], vox, 1, shz - 0.45 * (shz - arm_z.min())),
                neck_len=max(0.0, b["chin"] - sh_top), head_h=b["top"] - b["chin"], total=b["top"])
