"""Sheets of the film 2 friends from the pictures of tools/body_film2.sh:  body_film2_sheets.py <work dir> <out dir>"""
import glob
import os
import sys

from PIL import Image, ImageDraw

W, O = sys.argv[1], sys.argv[2]
N = ["tavi", "pipo", "miso"]
HEAD = dict(tavi=0.56, pipo=0.62, miso=0.6)          # share of the friend's height that shows the whole head


def col(path, i):
    im = Image.open(path).convert("RGB")
    w = im.size[0] // len(N)
    return im.crop((i * w, 0, (i + 1) * w, im.size[1]))


def head(path, i, n, size):
    im = col(path, i)
    bg = im.getpixel((2, 2))
    px = im.load()
    ys = [y for y in range(0, im.size[1], 2) if any(sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 30 for x in range(0, im.size[0], 4))]
    xs = [x for x in range(0, im.size[0], 2) if any(sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 30 for y in range(0, im.size[1], 4))]
    y0, y1 = ys[0], ys[0] + int((ys[-1] - ys[0]) * HEAD[n])
    cx, side = (xs[0] + xs[-1]) // 2, y1 - y0 + 20
    c = im.crop((cx - side // 2, y0 - 10, cx + side // 2, y1 + 10))
    return c.resize(size, Image.LANCZOS)


def sheet(n, i):
    rows = [[("front", col("%s/c_happy_front.png" % W, i)), ("three-quarter", col("%s/c_happy_tq.png" % W, i)),
             ("side", col("%s/c_happy_side.png" % W, i)), ("back", col("%s/c_happy_back.png" % W, i))]]
    tw, th = rows[0][0][1].size
    rows.append([(lab, head("%s/h_%s_%s.png" % (W, f, v), i, n, (tw, tw))) for lab, f, v in
                 (("mouth shut", "happy", "front"), ("mouth open", "joy_open", "front"),
                  ("open, three-quarter", "joy_open", "tq"), ("open, side", "joy_open", "side"))])
    rows.append([(lab, col("%s/p_%s.png" % (W, k), i)) for lab, k in
                 (("seated front", "sitfront"), ("seated three-quarter", "sittq"), ("seated side", "sitside"),
                  ("both arms forward and up", "raisetq"))])
    rows.append([(lab, col("%s/p_%s.png" % (W, k), i)) for lab, k in
                 (("arms +60 from rest", "arms60"), ("arms +90", "arms90"), ("arms +120", "arms120"), ("head down 25", "downtq"))])
    rows.append([(lab, col("%s/p_%s.png" % (W, k), i)) for lab, k in (("head up 25, side", "upside"), ("head down 25, side", "downside"))])
    H = sum(max(im.size[1] for _, im in r) for r in rows)
    s = Image.new("RGB", (tw * 4, H), "white")
    d, y = ImageDraw.Draw(s), 0
    for r in rows:
        for k, (lab, im) in enumerate(r):
            s.paste(im, (k * tw, y))
            d.text((k * tw + 6, y + 4), lab, fill=(20, 20, 20))
        y += max(im.size[1] for _, im in r)
    s.save(os.path.join(O, "film2-%s.jpg" % n), quality=88)
    print(n, s.size)


for i, n in enumerate(N):
    sheet(n, i)
fr = sorted(glob.glob(os.path.join(W, "lineup", "frames", "*")))[-2:]
ims = [Image.open(f).convert("RGB") for f in fr]
s = Image.new("RGB", (ims[0].size[0], sum(im.size[1] for im in ims)), "white")
y = 0
for im in ims:
    s.paste(im, (0, y))
    y += im.size[1]
s.save(os.path.join(O, "film2-lineup-snow.jpg"), quality=90)
phone = ims[1].crop((ims[1].size[0] // 2 - 152, 0, ims[1].size[0] // 2 + 152, 540))
phone.save(os.path.join(O, "film2-lineup-phone.png"))
print("lineup", s.size)
