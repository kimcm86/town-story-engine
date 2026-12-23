"""Cheap look at the hinged mouth without Blender: coarse voxels, ortho ray pictures for several openings.

    [PNAME=tali PNEW=1] [SS=0,1,1.5] [AZ=0,38,90] [PVOX=0.025] [PAR='{"hinge": [0, 3.3]}'] python3 tools/jaw_proto.py out.jpg

Prints the hinge, the opening angle, the fold value (1 + d.grad w: under 0 the chin skin folds), how far back the
mouth corners lie, and for each opening the side outline with the VP's pass tests (dark wedge, straight edge).
Shapes only: no eyes, nose, ears, clothes; the smile / sad / o keys are not in it."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
WT = os.environ.get("JAW_WT", "/tmp/claude-0/s/391583893702/scratchpad/jaw_wt")
sys.path.insert(0, WT + "/tools")
import body_field as bf
import k3d_hinge as kh
K = bf.K()
VOX = float(os.environ.get("PVOX", 0.025))
PAR = json.loads(os.environ.get("PAR", "{}"))
OUT = sys.argv[1]
NAME = os.environ.get("PNAME", "nubi")              # any friend; PNEW=1: on the new body (K3D_BODY)
if os.environ.get("PNEW"):
    os.environ["K3D_BODY"] = "1"
K.set_frame(NAME)
spec = K.CAST[NAME]()
hs, HO, SH = K.grow_head(spec)
os.environ.pop("K3D_BODY", None)
SKIP = ("ear", "mane", "horn", "gill", "plate", "tail")
keep = [q for q in spec["prims"] if q.op in ("add", "sub") and (q.tag in ("torso", "neck") or q.part == "Head" and q.tag not in SKIP)]
F = lambda p: K.field(keep, p)
hp = lambda p: HO + (np.array(p, float) - HO) * hs + SH
mo = dict(spec["mouth"])
zd = mo["z"] + kh.BIAS * mo["H"]                      # the lip line's height in design units
for k_ in ("W", "H", "D", "curve"):
    mo[k_] *= hs
mo["z"] = hp((0, 0, mo["z"]))[2]
ys_ = np.linspace(4.0, -0.2, 2101)
mo["y0"] = float(ys_[np.argmax(F(np.stack([0 * ys_, ys_, 0 * ys_ + mo["z"]], 1)) < 0)])
PAR = dict(mo.get("hinge") or {}, **PAR)
if "hinge" not in PAR:                               # a first place for the hinge: as far above the lip line as
    PAR["hinge"] = (0.0, round(float(zd + 0.27 * (mo["y0"] - SH[1]) / hs), 2))      # nubi's (set-back = 0.27 x the drop)
    print("%s: no hinge numbers yet, proposing hinge=dict(hinge=%s)" % (NAME, PAR["hinge"]))
hm = kh.Hinge(F, mo, PAR, hs, hp)
print("hs %.2f y0 %.3f zc %.3f W %.3f H %.3f drop %.3f th0 %.1f deg hinge %.2f %.2f box %s %s" % (
    hs, mo["y0"], mo["z"], mo["W"], mo["H"], hm.drop, math.degrees(hm.th0), hm.yh, hm.zh, hm.lo.round(2), hm.hi.round(2)))
lo = np.array([-1.0 * hs, mo["y0"] - 1.35, mo["z"] - 0.86])
hi = np.array([1.0 * hs, mo["y0"] + 0.31, mo["z"] + 0.94])
YC = mo["y0"] - 0.69
for un in (1.0, kh.DEFAULT.get("ext", 1.0)):                  # how far behind the middle of the lip the mouth corner lies
    x_ = un * mo["W"]
    z_ = float(hm.zline(np.array([x_]))[0])
    print("corner at %.2f W: %.3f behind the middle of the lip" % (un, mo["y0"] - float(
        ys_[np.argmax(F(np.stack([0 * ys_ + x_, ys_, 0 * ys_ + z_], 1)) < 0)])))
xs, ys, zs = (np.arange(lo[i], hi[i] + VOX, VOX) for i in range(3))
G = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)

# fold check: 1 + d . grad(w) near the surface, at the widest pose
def fold(s):
    m = np.abs(F(G)) < 0.05
    P = G[m]
    wl = hm.weights(P)[0]
    e = 1e-3
    gy = (hm.weights(P + [0, e, 0])[0] - hm.weights(P - [0, e, 0])[0]) / (2 * e)
    gz = (hm.weights(P + [0, 0, e])[0] - hm.weights(P - [0, 0, e])[0]) / (2 * e)
    dy, dz = s * hm.th0 * (P[:, 2] - hm.zh), -s * hm.th0 * (P[:, 1] - hm.yh)
    ev = 1 + dy * gy + dz * gz
    i = np.argmin(ev)
    return ev.min(), ev.max(), P[i]
for s in (1.0, 1.9):
    print("fold s=%.1f: min %.2f max %.2f at %s" % ((s,) + (lambda r: (r[0], r[1], r[2].round(2)))(fold(s))))

def view(D, az, s, ppu=110, half=1.3):
    z0, z1 = lo[2] + 0.05, lo[2] + 1.75
    a = math.radians(az)
    right = np.array([math.cos(a), -math.sin(a), 0.0]) * (1 if az == 0 else 1)      # screen right
    fwd = np.array([-math.sin(a), -math.cos(a), 0.0])                               # into the screen
    if az == 0:
        right = np.array([-1.0, 0, 0])                                              # front: friend's right on screen left
    else:
        right = np.array([-math.cos(a), math.sin(a), 0]); fwd = np.array([-math.sin(a), -math.cos(a), 0])
    Wp, Hp = int(2 * half * ppu), int((z1 - z0) * ppu)
    u = (np.arange(Wp) + 0.5) / ppu - half
    v = z1 - (np.arange(Hp) + 0.5) / ppu
    U, Vv = np.meshgrid(u, v)
    c = np.array([0, YC, 0.0])
    org = c + U[..., None] * right + np.array([0, 0, 1.0]) * Vv[..., None] - fwd * 2.2
    def samp(Darr, P):
        idx = [(P[..., i] - lo[i]) / VOX for i in range(3)]
        return map_coordinates(Darr, idx, order=1, mode="constant", cval=1.0)
    st = VOX * 0.5
    hit = np.full(U.shape, np.nan)
    prev = samp(D, org)
    done = np.zeros(U.shape, bool)
    for i in range(1, int(4.4 / st)):
        cur = samp(D, org + fwd * (i * st))
        cr = (~done) & (prev > 0) & (cur <= 0)
        hit[cr] = (i - 1 + prev[cr] / (prev[cr] - cur[cr])) * st
        done |= cr
        prev = cur
    img = np.ones(U.shape + (3,)) * np.array([0.9, 0.92, 0.95])
    m = done
    P = org[m] + fwd * hit[m][:, None]
    n = K.grad(lambda p: samp(D, p), P, e=VOX)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    L = np.array([0.35, 0.6, 0.72]); L = L / np.linalg.norm(L)
    Lv = -fwd * 0.55 + np.array([0, 0, 0.6]) + right * (-0.35); Lv /= np.linalg.norm(Lv)
    sh = 0.38 + 0.62 * np.clip(n @ Lv, 0, 1)
    q, low, tg = hm.shut_of(P, s)
    f0 = F(q)
    col = np.tile(np.array([0.97, 0.89, 0.77]), (len(P), 1))
    inner = kh.ss(0.010, 0.022, -f0)
    col = col * (1 - inner[:, None]) + np.array([0.42, 0.10, 0.16]) * inner[:, None]
    tgm = kh.ss(0.012, 0.0, tg)
    col = col * (1 - tgm[:, None]) + np.array([1.0, 0.56, 0.64]) * tgm[:, None]
    img[m] = col * sh[:, None]
    return img

rows = []
AZ = [int(v) for v in os.environ.get("AZ", "0,38,90").split(",")]
SS = [float(v) for v in os.environ.get("SS", "0,0.5,1,1.35,1.9").split(",")]
prof = {}
for s in SS:
    D = K.chunked(lambda p: hm.field(p, s), G, 150000).reshape(len(xs), len(ys), len(zs))
    rows.append(np.concatenate([view(D, az, s) for az in AZ], 1))
    # side outline numbers: furthest-forward y of the upper lip, the lower lip and of the notch between
    iy = np.argmax((D < 0)[:, ::-1, :], 1)
    any_ = (D < 0).any(1)
    yfront = np.where(any_, ys[::-1][iy], -9).max(0)            # silhouette y(z)
    zl = hm.zline(0.0)
    up = yfront[(zs > zl) & (zs < zl + 0.12)].max()
    band = (zs < zl + 0.01) & (zs > zl - s * hm.drop - 0.16)
    print("s=%.2f silhouette y(z) under the lip line:" % s, " ".join("%.2f" % v for v in yfront[band][::-1][::2]), "| upper lip %.2f" % up)
    # pass tests (VP 2026-12-23), measured on the side view: dark wedge, lip overhang, longest straight vertical edge
    NOSE = 2 * 0.105 * hs                                    # nubi's nose
    sv = rows[-1][:, -2 * int(1.3 * 110):]                       # the side picture of this row
    dark = (sv[..., 0] < 0.5) & (sv[..., 1] < 0.25)
    dark[:, :int((0.3 + 1.3) * 110)] = False            # only the muzzle (y > 1.05), not the cut through the head
    dz_ = np.nonzero(dark.any(1))[0]
    dy_ = np.nonzero(dark.any(0))[0]
    wedge = (len(dy_) / 110.0, len(dz_) / 110.0) if len(dz_) else (0, 0)
    zz = zs[(zs < zl) & (zs > zl - s * hm.drop - 0.75)]
    yy = yfront[(zs < zl) & (zs > zl - s * hm.drop - 0.75)]
    best = 0.0
    for i in range(len(zz)):
        for j in range(i + 1, len(zz)):
            if yy[i:j + 1].max() - yy[i:j + 1].min() <= 0.03:
                best = max(best, zz[j] - zz[i])
    print("   side: dark wedge %.2f deep x %.2f high (%d px) | straight vertical edge %.2f = %.1f nose heights" % (
        wedge[0], wedge[1], dark.sum(), best, best / NOSE))
img = np.concatenate(rows, 0)
im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
d = ImageDraw.Draw(im)
for i, s in enumerate(SS):
    d.text((6, 6 + i * im.height // len(SS)), "%s s=%.2f (views %s)" % (NAME, s, AZ), fill=(0, 0, 0))
im.save(OUT, quality=90)
print("saved", OUT, im.size)
