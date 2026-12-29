"""Puts the pictures of bounce/scenes/bomi_trunk.py together for a phone screen:

    python3 tools/bomi_trunk_sheet.py compare <out.jpg> <frames now> <frames A> <frames B>     columns now / A / B, rows front / three-quarter / side
    python3 tools/bomi_trunk_sheet.py blow <out.jpg> <frames A lifted> <frames B lifted>       frame 5 of each, side by side
    python3 tools/bomi_trunk_sheet.py grid <out.jpg> <columns> <x0,y0,x1,y1 crop as shares> [label=]picture ...   any pictures, in rows"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = os.environ.get("KO_FONT", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")
G = 10                                                     # white between the pictures


def label(im, text, x, y, size):
    """a small white plate with dark letters, top left at (x, y)"""
    k = 3
    f = ImageFont.truetype(FONT, size * k)
    w, h = int(f.getlength(text) + size * k * 1.1), int(size * k * 1.6)
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 236))
    d.text((w / 2, h / 2), text, font=f, fill=(35, 35, 45), anchor="mm", stroke_width=k // 2, stroke_fill=(35, 35, 45))
    p = p.resize((w // k, h // k), Image.LANCZOS)
    im.paste(p, (x, y), p)


def cell(folder, frame, crop):
    f = Image.open(os.path.join(folder, "%04d.png" % frame)).convert("RGB")
    w, h = f.size
    return f.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))


kind, out, dirs = sys.argv[1], sys.argv[2], sys.argv[3:]
if kind == "grid":
    cols, crop = int(dirs[0]), [float(v) for v in dirs[1].split(",")]
    items = [(x.split("=", 1) if "=" in x else ("", x)) for x in dirs[2:]]
    ims = []
    for lab, f in items:
        im = Image.open(f).convert("RGB")
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        if lab:
            label(im, lab, 14, 14, im.width // 18)
        ims.append(im)
    cw, ch = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    W = Image.new("RGB", (cols * cw + (cols + 1) * G, rows * ch + (rows + 1) * G), "white")
    for i, im in enumerate(ims):
        last = len(ims) - (rows - 1) * cols if i // cols == rows - 1 else cols          # a short last row sits in the middle
        W.paste(im, (G + (i % cols) * (cw + G) + (cols - last) * (cw + G) // 2, G + (i // cols) * (ch + G)))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    W.save(out, quality=92)
    print(out, W.size)
    sys.exit()
if kind == "compare":
    names, frames, crop = ["지금", "A", "B"], [1, 2, 3], (0.0, 0.05, 1.0, 0.89)
else:
    names, frames, crop = ["A", "B"], [5], (0.0, 0.0, 1.0, 0.9)
first = cell(dirs[0], frames[0], crop)
cw, ch = first.size
W = Image.new("RGB", (len(dirs) * cw + (len(dirs) + 1) * G, len(frames) * ch + (len(frames) + 1) * G), "white")
for c, d in enumerate(dirs):
    for r, fr in enumerate(frames):
        im = cell(d, fr, crop)
        if r == 0:
            label(im, names[c], 14, 14, cw // 18)
        W.paste(im, (G + c * (cw + G), G + r * (ch + G)))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
W.save(out, quality=92)
print(out, W.size)
