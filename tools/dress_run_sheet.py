"""Before / after sheet of a dress in the run and sitting poses (hems enlarged).
    dress_run_sheet.py <before prefix> <after prefix> <out.jpg> [names = lolo tali]
The prefixes are those of tools/body_types_render.py pictures made with the same GREY_ROWS, friends side by side."""
import sys

from PIL import Image, ImageDraw

B, A, OUT = sys.argv[1:4]
N = sys.argv[4:] or ["lolo", "tali"]
POSES = [("run", "run: thighs +62 / -22 from the torso"), ("runx", "wider: +76 / -30"), ("sit", "sitting")]
VIEWS = ["front", "tq", "side"]
im0 = Image.open("%s_runfront.png" % A)
cw, ch = im0.width // len(N), im0.height
y0 = {"lolo": 0.50, "tali": 0.42}
hh = int(0.5 * ch)
sh = Image.new("RGB", (cw * 6, (hh + 22) * len(POSES) * len(N)), "white")
d = ImageDraw.Draw(sh)
r = 0
for i, n in enumerate(N):
    for pk, pt in POSES:
        for c, v in enumerate(VIEWS):
            for k, (pre, lab) in enumerate(((B, "BEFORE"), (A, "AFTER"))):
                im = Image.open("%s_%s%s.png" % (pre, pk, v)).convert("RGB")
                t = int(y0.get(n, 0.45) * ch)
                x, y = (2 * c + k) * cw, r * (hh + 22)
                sh.paste(im.crop((i * cw, t, (i + 1) * cw, t + hh)), (x, y + 22))
                d.text((x + 6, y + 5), "%s  %s  %s, %s" % (lab, n, pt, v), fill=(0, 0, 0) if k else (150, 0, 0))
        r += 1
sh.save(OUT, quality=90)
print(sh.size)
