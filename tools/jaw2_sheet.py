"""Sheets from the pictures of tools/jaw2_render.py (each: before left, after right):

    python3 tools/jaw2_sheet.py <picture dir> <out prefix>

<prefix>-head-<view>.jpg  shut, half, open, o, laugh;  <prefix>-lip.jpg  the muzzle from the side, very large;
<prefix>-phone.jpg  180 x 320;  <prefix>-strip.jpg  12 frames of opening and closing (before row over after row).
"""
import os
import sys

from PIL import Image, ImageDraw

src, pre = sys.argv[1:3]
ST = ("shut", "half", "open", "o", "laugh")


def im(n):
    return Image.open(os.path.join(src, n)).convert("RGB")


def grid(rows, labels, path, pad=6, top=18):
    w, h = rows[0][0].size
    S = Image.new("RGB", (len(rows[0]) * (w + pad) + pad, len(rows) * (h + pad + top) + pad), (255, 255, 255))
    d = ImageDraw.Draw(S)
    for r, row in enumerate(rows):
        for c, p in enumerate(row):
            x, y = pad + c * (w + pad), pad + r * (h + pad + top) + top
            S.paste(p, (x, y))
            d.text((x + 2, y - top + 3), labels[r][c], fill=(0, 0, 0))
    S.save(path, quality=92)
    print("sheet", path, S.size)


def have(n):
    return os.path.exists(os.path.join(src, n))


for v in ("front", "tq", "side"):
    if have("head_shut_%s.png" % v):
        grid([[im("head_%s_%s.png" % (s, v))] for s in ST], [["%s, %s: BEFORE | AFTER" % (s, v)] for s in ST],
             "%s-head-%s.jpg" % (pre, v))
if have("lip_shut_a.png"):
    grid([[im("lip_%s_%s.png" % (s, t)) for s in ST] for t in "ba"],
         [["%s %s, muzzle from the side" % ("BEFORE" if t == "b" else "AFTER", s) for s in ST] for t in "ba"], pre + "-lip.jpg")
if have("phone_shut_front.png"):
    grid([[im("phone_%s_%s.png" % (s, v)) for v in ("front", "tq", "side")] for s in ("shut", "open", "laugh")],
         [["%s %s: BEFORE | AFTER" % (s, v) for v in ("front", "tq", "side")] for s in ("shut", "open", "laugh")], pre + "-phone.jpg")
if have("strip_00_a.png"):
    grid([[im("strip_%02d_%s.png" % (f, t)) for f in range(12)] for t in "ba"],
         [["%s f%d" % ("BEFORE" if t == "b" else "AFTER", f) for f in range(12)] for t in "ba"], pre + "-strip.jpg")
