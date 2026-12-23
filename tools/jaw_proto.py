"""Cheap look at the hinged mouth: coarse voxels, ortho ray pictures (front, 3/4, side) for several openings."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
WT = "/tmp/claude-0/s/391583893702/scratchpad/jaw_wt"
sys.path.insert(0, WT + "/tools")
import body_field as bf
import k3d_hinge as kh
K = bf.K()
VOX = float(os.environ.get("PVOX", 0.025))
PAR = json.loads(os.environ.get("PAR", "{}"))
OUT = sys.argv[1]
b = bf.body("nubi", new=False)
hs = b["hs"]
keep = [q for q in b["prims"] if q.tag in ("head", "muzzle", "torso", "neck") or q.part == "Head" and q.tag != "ear"]
F = lambda p: K.field(keep, p)
HO = np.array([0, 0, 2.62])
hp = lambda p: HO + (np.array(p, float) - HO) * hs
mo = dict(z=2.93, W=0.27, H=0.14, D=0.3, curve=0.1)
for k_ in ("W", "H", "D", "curve"):
    mo[k_] *= hs
mo["z"] = hp((0, 0, mo["z"]))[2]
ys_ = np.linspace(2.6, -0.2, 1401)
mo["y0"] = float(ys_[np.argmax(F(np.stack([0 * ys_, ys_, 0 * ys_ + mo["z"]], 1)) < 0)])
hm = kh.Hinge(F, mo, PAR, hs, hp)
print("hs %.2f y0 %.3f zc %.3f W %.3f H %.3f drop %.3f th0 %.1f deg hinge %.2f %.2f box %s %s" % (
    hs, mo["y0"], mo["z"], mo["W"], mo["H"], hm.drop, math.degrees(hm.th0), hm.yh, hm.zh, hm.lo.round(2), hm.hi.round(2)))
lo, hi = np.array([-1.25, 0.1, 2.15]), np.array([1.25, 1.75, 3.95])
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

def view(D, az, s, ppu=110, half=1.3, z0=2.2, z1=3.9):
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
    c = np.array([0, 0.75, 0.0])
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
SS = [float(v) for v in os.environ.get("SS", "0,0.5,1,1.35,1.9").split(",")]
prof = {}
for s in SS:
    D = K.chunked(lambda p: hm.field(p, s), G, 150000).reshape(len(xs), len(ys), len(zs))
    rows.append(np.concatenate([view(D, az, s) for az in (0, 38, 90)], 1))
    # side outline numbers: furthest-forward y of the upper lip, the lower lip and of the notch between
    iy = np.argmax((D < 0)[:, ::-1, :], 1)
    any_ = (D < 0).any(1)
    yfront = np.where(any_, ys[::-1][iy], -9).max(0)            # silhouette y(z)
    zl = hm.zline(0.0)
    up = yfront[(zs > zl) & (zs < zl + 0.12)].max()
    band = (zs < zl + 0.01) & (zs > zl - s * hm.drop - 0.16)
    print("s=%.2f silhouette y(z) under the lip line:" % s, " ".join("%.2f" % v for v in yfront[band][::-1][::2]), "| upper lip %.2f" % up)
img = np.concatenate(rows, 0)
im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
d = ImageDraw.Draw(im)
for i, s in enumerate(SS):
    d.text((6, 6 + i * im.height // len(SS)), "s=%.2f (front, 3/4, side)" % s, fill=(0, 0, 0))
im.save(OUT, quality=90)
print("saved", OUT, im.size)
