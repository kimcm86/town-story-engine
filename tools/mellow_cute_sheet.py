"""Sheets of the mellow candidates from tools/mellow_cute_render.py pictures (nubi first, then A, B, ...).

    python3 tools/mellow_cute_sheet.py <render prefix> <out dir> <label,label,...> [PPU]

Writes mellow-cute-front-tq.jpg (fronts and three-quarters large), mellow-cute-side.jpg, mellow-cute-faces.jpg
(each face enlarged, front / three-quarter / side) and mellow-cute-phone.jpg (180 x 320 each, as on a phone).
"""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

pre, out, labels = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
PPU = int(sys.argv[4]) if len(sys.argv) > 4 else 200
SP, HT = 4.6, 6.2
n = len(labels)
BG = (242, 238, 232)


def font(sz):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def load(v):
    im = Image.open("%s_%s.png" % (pre, v)).convert("RGB")
    return ImageEnhance.Color(im).enhance(1.2)          # as the step-2 sheets (+20 % saturation)


V = {v: load(v) for v in ("front", "tq", "side")}
cw = int(SP * PPU)


def cell(v, i, box=None):
    im = V[v].crop((i * cw, 0, (i + 1) * cw, V[v].height))
    return im.crop(box) if box else im


def bbox(im):
    """The friend's own box in a cell (anything that is not the background)."""
    import numpy as np
    a = np.asarray(im).astype(int)
    m = (abs(a - a[2, 2]).sum(2) > 24)
    ys, xs = m.any(1).nonzero()[0], m.any(0).nonzero()[0]
    return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1


def label(d, xy, t, sz=44):
    d.text(xy, t, fill=(40, 30, 25), font=font(sz))


# 1: fronts and three-quarters, large
s = 0.62
w, h = int(cw * s * 0.92), int(V["front"].height * s)
S = Image.new("RGB", (w * n, h * 2 + 70), BG)
d = ImageDraw.Draw(S)
for r, v in enumerate(("front", "tq")):
    for i in range(n):
        c = cell(v, i).resize((int(cw * s), h), Image.LANCZOS)
        x0 = (c.width - w) // 2
        S.paste(c.crop((x0, 0, x0 + w, h)), (i * w, 70 + r * h))
for i, t in enumerate(labels):
    label(d, (i * w + 20, 12), t)
S.save(out + "/mellow-cute-front-tq.jpg", quality=92)
# 2: sides
S = Image.new("RGB", (w * n, h + 70), BG)
d = ImageDraw.Draw(S)
for i, t in enumerate(labels):
    c = cell("side", i).resize((int(cw * s), h), Image.LANCZOS)
    x0 = (c.width - w) // 2
    S.paste(c.crop((x0, 0, x0 + w, h)), (i * w, 70))
    label(d, (i * w + 20, 12), t)
S.save(out + "/mellow-cute-side.jpg", quality=92)
# 3: faces enlarged (the top 48 % of each friend's own box, square)
F = 520
S = Image.new("RGB", (F * n, F * 3 + 70), BG)
d = ImageDraw.Draw(S)
for r, v in enumerate(("front", "tq", "side")):
    for i in range(n):
        c = cell(v, i)
        x0, y0, x1, y1 = bbox(c)
        hh = int((y1 - y0) * 0.52)
        cx = (x0 + x1) // 2
        b = (cx - hh // 2 - hh // 8, y0 - hh // 12, cx + hh // 2 + hh // 8, y0 + hh + hh // 6)
        cv = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), c.getpixel((2, 2)))      # (a tall friend: no black bar)
        cv.paste(c, (-b[0], -b[1]))
        S.paste(cv.resize((F, F), Image.LANCZOS), (i * F, 70 + r * F))
for i, t in enumerate(labels):
    label(d, (i * F + 16, 12), t)
S.save(out + "/mellow-cute-faces.jpg", quality=92)
# 4: phone size: each friend standing in a 180 x 320 frame (6.2 studs = 320 px), front row and three-quarter row
S = Image.new("RGB", (180 * n, 320 * 2 + 26), BG)
d = ImageDraw.Draw(S)
for i, t in enumerate(labels):
    for r, v in enumerate(("front", "tq")):
        c = cell(v, i)
        c = c.resize((int(c.width * 320 / c.height), 320), Image.LANCZOS)
        x0 = (c.width - 180) // 2
        S.paste(c.crop((x0, 0, x0 + 180, 320)), (i * 180, 26 + r * 320))
    d.text((i * 180 + 6, 4), t, fill=(40, 30, 25), font=font(16))
S.save(out + "/mellow-cute-phone.jpg", quality=92)
print("sheets in", out)
