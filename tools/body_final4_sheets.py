"""Sheets of the last build of the four friends (tools/body_final4.sh).   body_final4_sheets.py <work dir> <out dir>"""
import os
import sys

from PIL import Image, ImageDraw

W, O = sys.argv[1], sys.argv[2]
N = ["nubi", "moko", "lolo", "tali"]
V = [("front", "front"), ("tq", "three-quarter"), ("side", "side"), ("back", "back")]


def load(face, k):
    return Image.open(os.path.join(W, "c_%s_%s.png" % (face, k))).convert("RGB")


def stack(ims, labels, path, scale=1.0, q=90):
    w, h = ims[0].size
    s = Image.new("RGB", (w, h * len(ims)), "white")
    for i, im in enumerate(ims):
        s.paste(im, (0, i * h))
    if scale != 1.0:
        s = s.resize((int(s.width * scale), int(s.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(s)
    for i, t in enumerate(labels):
        d.text((8, int(i * h * scale) + 6), t + "    " + " | ".join(N), fill=(0, 0, 0))
    s.save(path, quality=q)


rest = {k: load("happy", k) for k, _ in V}
w, h = rest["front"].size
cw = w // len(N)
tag = "  (true relative size, resting face: open eyes, closed smile)"
stack([rest["front"], rest["tq"]], ["front" + tag, "three-quarter" + tag], os.path.join(O, "final4-lineup-front-tq.jpg"), 0.7)
stack([rest["side"], rest["back"]], ["side" + tag, "back" + tag], os.path.join(O, "final4-lineup-side-back.jpg"), 0.7)
ph = rest["front"].resize((int(w * 320 / h), 320), Image.LANCZOS)
ph.save(os.path.join(O, "final4-phone.png"))


HEAD = dict(nubi=0.55, moko=0.6, lolo=0.5, tali=0.42)      # the head's share of the figure's height


def head_box(c):
    bb = c.point(lambda v: 255 if v < 225 else 0).convert("L").getbbox() or (0, 0) + c.size
    return bb


def faces(face_views, path, frac=0.5, size=440):
    """Enlarged heads: one row per (face, view), one column per friend. The crop is the top part of the figure."""
    fz = Image.new("RGB", (len(N) * size, len(face_views) * size), "white")
    d = ImageDraw.Draw(fz)
    for r, (face, k) in enumerate(face_views):
        im = load(face, k)
        for i in range(len(N)):
            c = im.crop((i * cw, 0, (i + 1) * cw, h))
            bb = head_box(c)
            fh = bb[3] - bb[1]
            side = int(HEAD[N[i]] * 1.12 * fh)
            cx, top = (bb[0] + bb[2]) // 2, max(0, bb[1] - 6)
            if N[i] == "tali":                                  # past the horns
                top += int(0.07 * fh)
            if k == "side":                                     # the face is at the right edge (tails reach left)
                cx = bb[2] + 8 - side // 2
            elif k == "tq":
                cx += int(0.05 * fh)
            fz.paste(c.crop((cx - side // 2, top, cx + side // 2, top + side)).resize((size, size), Image.LANCZOS), (i * size, r * size))
        d.text((6, r * size + 4), "%s, %s" % (face, k), fill=(0, 0, 0))
    fz.save(path, quality=92)


faces([("happy", "front"), ("happy", "tq"), ("happy", "side")], os.path.join(O, "final4-faces-rest.jpg"))
faces([("happy_open", "front"), ("happy_open", "tq"), ("happy_open", "side"),
       ("joy_open", "front"), ("joy_open", "tq"), ("joy_open", "side")], os.path.join(O, "final4-faces-mouths.jpg"))
# the smile corners, very large: the lower middle of the head from the front and three-quarter (resting face)
sz = 520
sm = Image.new("RGB", (len(N) * sz, 2 * sz // 2), "white")
for r, k in enumerate(("front", "tq")):
    for i in range(len(N)):
        c = rest[k].crop((i * cw, 0, (i + 1) * cw, h))
        bb = head_box(c)
        fh = bb[3] - bb[1]
        hh = HEAD[N[i]] * fh
        t0 = bb[1] + (0.07 * fh if N[i] == "tali" else 0)
        cx = (bb[0] + bb[2]) // 2 + (int(0.1 * fh) if k == "tq" else 0)
        y0, bw = int(t0 + 0.56 * hh), int(0.8 * hh)
        sm.paste(c.crop((cx - bw // 2, y0, cx + bw // 2, y0 + bw // 2)).resize((sz, sz // 2), Image.LANCZOS), (i * sz, r * sz // 2))
sm.save(os.path.join(O, "final4-smile-corners.jpg"), quality=93)
rows = [("arms60", "arms out 60"), ("arms90", "arms out 90"), ("arms110", "arms out 110"), ("sitfront", "sitting, front"),
        ("sittq", "sitting, three-quarter"), ("sitside", "sitting, side")]
pm = [Image.open(os.path.join(W, "p_%s.png" % k)).convert("RGB") for k, _ in rows]
stack(pm[:3], [t + "   (built colours, plain shading)" for _, t in rows[:3]], os.path.join(O, "final4-poses-arms.jpg"), 1.0, 88)
stack(pm[3:], [t + "   (built colours, plain shading)" for _, t in rows[3:]], os.path.join(O, "final4-poses-sit.jpg"), 1.0, 88)
print("sheets saved")
