"""Channel picture: paint the background behind the transparent renders and make the choice sheet.
    python3 tools/profile5_sheet.py <dir with A_800x800.png, B_800x800.png> [res tag = 800x800]
-> profile_A.png, profile_B.png (800x800) and profile5.jpg (each as a circle at 500, 96 and 48 px; labels 1번, 2번).
A: warm butter light behind the huddle. B: soft sky, and a white cloud in front that the five peek over
(B.json's camera: 10.8 studs wide, middle at z 4.45)."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else "800x800"
N = 800
yy, xx = np.mgrid[0:N, 0:N] / (N - 1.0)


def grad(c0, c1, t):
    t = np.clip(t, 0, 1)[..., None]
    return Image.fromarray((np.array(c0) * (1 - t) + np.array(c1) * t).astype(np.uint8), "RGB").convert("RGBA")


def friends(n):
    return Image.open(os.path.join(D, "%s_%s.png" % (n, TAG))).convert("RGBA").resize((N, N), Image.LANCZOS)


# A: a warm glow, lighter behind the heads
a = grad((255, 244, 214), (255, 214, 170), np.hypot(xx - 0.5, yy - 0.45) / 0.62)
a.alpha_composite(friends("A"))
a.convert("RGB").save(os.path.join(D, "profile_A.png"))

# B: soft sky from blue to mint, the friends, then a cloud they peek over
b = grad((176, 222, 255), (214, 244, 232), yy * 1.1)
b.alpha_composite(friends("B"))
W, CZ = 10.8, 4.45
px = lambda x, z: (N / 2 + x * N / W, N / 2 - (z - CZ) * N / W)          # noqa: E731
cl = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(cl)
sh = Image.new("RGBA", (N, N), (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for x, z, r in ((-5.6, 0.25, 1.5), (-4.2, 0.3, 1.3), (-2.9, 0.75, 1.3), (-1.5, 1.45, 1.3), (0.0, 1.7, 1.4), (1.5, 1.45, 1.3),
                (2.9, 0.75, 1.3), (4.2, 0.3, 1.3), (5.6, 0.25, 1.5)):
    cx, cy = px(x, z)
    R = r * N / W
    ds.ellipse((cx - R, cy - R - 8, cx + R, cy + R - 8), fill=(150, 190, 225, 110))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255, 255))
d.rectangle((0, px(0, 0.5)[1], N, N), fill=(255, 255, 255, 255))
b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
b.alpha_composite(cl)
b.convert("RGB").save(os.path.join(D, "profile_B.png"))

F = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 44)
sheet = Image.new("RGB", (1400, 640), (246, 246, 248))
ds = ImageDraw.Draw(sheet)
for i, (n, lab) in enumerate((("A", "1번"), ("B", "2번"))):
    im = Image.open(os.path.join(D, "profile_%s.png" % n)).convert("RGB")
    x0 = 30 + i * 700
    ds.text((x0, 18), lab, fill=(30, 30, 30), font=F)
    for s, (ox, oy) in ((500, (0, 90)), (96, (530, 200)), (48, (554, 340))):
        c = im.resize((s * 4, s * 4), Image.LANCZOS)
        m = Image.new("L", (s * 4, s * 4), 0)
        ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
        c.putalpha(m)
        c = c.resize((s, s), Image.LANCZOS)
        sheet.paste(c, (x0 + ox, oy), c)
sheet.save(os.path.join(D, "profile5.jpg"), quality=93)
print("ok")
