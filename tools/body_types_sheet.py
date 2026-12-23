"""Body types, grey sheets without Blender (step 1): the builder's own shapes, shaded in numpy.

    python3 tools/body_types_sheet.py [--vox 0.04] [--px 110] [--out DIR] [--rows new|both] [names...]

Writes into DIR (default: studio/reviews/img):
  body-types-grey.jpg        the friends side by side, same camera and scale: front, three-quarter, side, with heads
  body-types-sil.png         black bodies without heads (no ears, horns, gills, crest, tail), nubi = 180 px high:
                             front old / front new / side old / side new, then the same at equal height (180 px each)
  body-types-phone.jpg       both of the above the size they have on a phone
--blender DIR: body-types-grey.jpg is put together from Blender pictures in DIR (tools/body_types_final.sh) and the
numpy one goes to body-types-grey-numpy.jpg.
--vox 0.05 takes seconds (searching); 0.021 is the builder's own grid (last sheet).
The eyes are only dark marks at their places; mouth, colours and clothes are not drawn.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_field as bf  # noqa: E402

FIVE = ["nubi", "moko", "lolo", "tali", "mellow"]
NUBI_H = 4.875            # nubi's height in studs (the scale of the 180 px test)


def shade(b, az, vox, ppu, half_w=2.3, height=6.0, el=0.0):
    """One grey picture of the whole friend from azimuth az (0 = front, 90 = his left side, he looks right)."""
    if ("vol", vox) not in b:
        D, xs, ys, zs = bf.grid(b["prims"], vox)
        D = np.minimum(D, 2.0)
        b[("vol", vox)] = (D, xs, ys, zs, np.gradient(D, xs[1] - xs[0]))
    D, xs, ys, zs, G = b[("vol", vox)]
    h = xs[1] - xs[0]
    a = math.radians(az)
    d = np.array([-math.sin(a), -math.cos(a), 0.0])
    right = np.array([-math.cos(a), math.sin(a), 0.0])
    up = np.array([0, 0, 1.0])
    W, H = int(2 * half_w * ppu), int(height * ppu)
    u = (np.arange(W) + 0.5) / ppu - half_w
    v = (H - np.arange(H) - 0.5) / ppu - 0.15
    U, Vv = np.meshgrid(u, v)
    O = U[..., None] * right + Vv[..., None] * up - d * 4.0
    O = O.reshape(-1, 3)
    t = np.zeros(len(O))
    org = np.array([xs[0], ys[0], zs[0]])

    def samp(A, p):
        return map_coordinates(A, ((p - org) / h).T, order=1, mode="nearest")
    live = np.ones(len(O), bool)
    hit = np.zeros(len(O), bool)
    for _ in range(140):
        idx = np.nonzero(live)[0]
        if not len(idx):
            break
        p = O[idx] + t[idx, None] * d
        dd = samp(D, p)
        hnow = dd < 0.004
        hit[idx[hnow]] = True
        live[idx[hnow]] = False
        t[idx] += np.clip(dd * 0.85, 0.004, 0.2)
        live[idx[t[idx] > 8.0]] = False
    img = np.full((len(O), 3), 0.93)
    if hit.any():
        p = O[hit] + t[hit, None] * d
        n = np.stack([samp(g, p) for g in G], 1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        key = right * -0.45 + up * 0.62 - d * 0.64
        key /= np.linalg.norm(key)
        fill = right * 0.7 + up * 0.1 - d * 0.5
        fill /= np.linalg.norm(fill)
        lam = 0.30 + 0.56 * np.clip(n @ key, 0, 1) + 0.14 * np.clip(n @ fill, 0, 1)
        rim = np.clip(1 + n @ d, 0, 1) ** 3 * 0.10
        c = np.clip(0.80 * lam + rim, 0, 1)
        col = np.repeat(c[:, None], 3, 1)
        e = b["eye"]                                          # eye marks: a dark disc at each eye place
        for sx in (-1, 1):
            m = ((p[:, 0] - sx * e["x"]) ** 2 + (p[:, 2] - e["z"]) ** 2 < (e["r"] * 0.86) ** 2) & (p[:, 1] > 0.2)
            col[m] = 0.16
            m2 = ((p[:, 0] - sx * e["x"] + 0.3 * e["r"]) ** 2 + (p[:, 2] - e["z"] - 0.3 * e["r"]) ** 2
                  < (e["r"] * 0.26) ** 2) & (p[:, 1] > 0.2)
            col[m2] = 0.95
        img[hit] = col
    img = img.reshape(H, W, 3)
    g0 = H - int(round(0.15 * ppu))
    img[g0:g0 + 2][(img[g0:g0 + 2] > 0.9).all(-1)] = 0.6
    return (img * 255).astype(np.uint8)


def crop_w(im, w):
    x0 = (im.shape[1] - w) // 2
    if x0 < 0:
        return np.pad(im, ((0, 0), (-x0, w - im.shape[1] + x0)))
    return im[:, x0:x0 + w]


def grey_sheet(bodies, vox, ppu, views=(("front", 0), ("three-quarter", 38), ("side", 90)), label=""):
    rows = []
    for vn, az in views:
        cells = []
        for b in bodies:
            hw = 2.05 if az != 90 else 2.45
            cells.append(shade(b, az, vox, ppu, half_w=hw, height=6.6))
        rows.append(np.concatenate(cells, 1))
    wmax = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, wmax - r.shape[1]), (0, 0)), constant_values=237) for r in rows]
    im = Image.fromarray(np.concatenate(rows, 0))
    dr = ImageDraw.Draw(im)
    cw = im.width // len(bodies)
    for i, (vn, az) in enumerate(views):
        dr.text((6, i * rows[0].shape[0] + 4), "%s %s" % (label, vn), fill=(0, 0, 0))
    for j, b in enumerate(bodies):
        dr.text((j * (rows[0].shape[1] // len(bodies)) + 70, 4), b["name"], fill=(0, 0, 0))
    return im


def sil_pictures(bodies, vox, equal=False, px=180):
    """Head-less black shapes: list of (front, side). Real size: nubi is px high. equal: every body px high."""
    return [bf.silhouettes(b, px / (bf.body_height(b, vox) if equal else NUBI_H), vox) for b in bodies]


def sil_sheet(old, new, vox, px=180):
    rows, labels = [], []
    for equal in (False, True):
        so, sn = sil_pictures(old, vox, equal, px), sil_pictures(new, vox, equal, px)
        for k, vn in ((0, "front"), (1, "side")):
            for lab, S in (("old", so), ("new", sn)):
                hh = int((0.72 if not equal else 1.04) * px)
                cells = [crop_w(pic[k][-hh:], int(px * (0.8 if not equal else 1.5))) for pic in S]
                rows.append(np.concatenate(cells, 1))
                labels.append("%s %s, %s" % (vn, lab, "every body %d px high" % px if equal else "real size (nubi with head = %d px)" % px))
    wmax = max(r.shape[1] for r in rows)
    pad = 16
    H = sum(r.shape[0] + pad for r in rows)
    im = Image.new("L", (wmax, H), 255)
    dr = ImageDraw.Draw(im)
    y = 0
    for r, lab in zip(rows, labels):
        dr.text((4, y + 2), lab, fill=0)
        im.paste(Image.fromarray(np.where(r, 0, 255).astype(np.uint8)), (0, y + pad))
        dr.line([(0, y + pad + r.shape[0] - 1), (wmax, y + pad + r.shape[0] - 1)], fill=150)
        y += r.shape[0] + pad
    return im


if __name__ == "__main__":
    a = sys.argv[1:]

    def opt(k, dflt):
        if k in a:
            i = a.index(k)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return dflt
    vox, ppu = float(opt("--vox", 0.04)), float(opt("--px", 110))
    out = opt("--out", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studio", "reviews", "img"))
    rows = opt("--rows", "new")
    opt2 = opt("--blender", None)
    names = a or FIVE
    os.makedirs(out, exist_ok=True)
    new = [bf.body(n, True) for n in names]
    old = [bf.body(n, False) for n in names]
    bl = opt2
    if bl:                                        # pictures from Blender (tools/body_types_render.py): old front, new x 3
        rows = [("before: the shared body (bare, front)", os.path.join(bl, "old_front.png")),
                ("new bodies, front", os.path.join(bl, "new_front.png")),
                ("new bodies, three-quarter", os.path.join(bl, "new_tq.png")),
                ("new bodies, side", os.path.join(bl, "new_side.png"))]
        ims = [Image.open(p_).convert("RGB") for _, p_ in rows]
        g = Image.new("RGB", (ims[0].width, sum(i_.height for i_ in ims)), "white")
        y = 0
        for (lab, _), im in zip(rows, ims):
            g.paste(im, (0, y))
            dr = ImageDraw.Draw(g)
            dr.text((8, y + 6), lab, fill=(0, 0, 0))
            for k_, n_ in enumerate(names):
                dr.text((int((k_ + 0.5) * im.width / len(names)) - 14, y + 22), n_, fill=(0, 0, 0))
            y += im.height
        grey_sheet(new, vox, ppu, label="new").save(os.path.join(out, "body-types-grey-numpy.jpg"), quality=88)
    else:
        g = grey_sheet(new, vox, ppu, label="new")
        if rows == "both":
            go = grey_sheet(old, vox, ppu, label="old")
            both = Image.new("RGB", (g.width, g.height + go.height), "white")
            both.paste(go, (0, 0))
            both.paste(g, (0, go.height))
            g = both
    g.save(os.path.join(out, "body-types-grey.jpg"), quality=90)
    s = sil_sheet(old, new, min(vox, 0.03))
    s.save(os.path.join(out, "body-types-sil.png"))
    ph = Image.new("RGB", (360, 0))
    g2 = g.resize((360, round(g.height * 360 / g.width)), Image.LANCZOS)
    s2 = s.convert("RGB").resize((360, round(s.height * 360 / s.width)), Image.LANCZOS)
    ph = Image.new("RGB", (360, g2.height + s2.height), "white")
    ph.paste(g2, (0, 0))
    ph.paste(s2, (0, g2.height))
    ph.save(os.path.join(out, "body-types-phone.jpg"), quality=90)
    print("saved", out)
