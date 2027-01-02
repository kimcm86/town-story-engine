"""python3 bounce/tools/rainy_sheet.py <sheet.jpg> <dir[:name,name]> ...   [--h 640] [--phone]: pictures of rainy_shoot.py side by side, with their names;
--phone adds a row at 180x320."""
import glob
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
H = int(args[args.index("--h") + 1]) if "--h" in args else 640
phone = "--phone" in args
args = [x for i, x in enumerate(args) if not x.startswith("--") and (i == 0 or args[i - 1] != "--h")]
ims = []
for d in args[1:]:
    d, _, only = d.partition(":")
    names = json.load(open(os.path.join(d, "names.json")))
    for f, n in sorted(names.items(), key=lambda q: int(q[0])):
        p = os.path.join(d, "frames", "%04d.png" % int(f))
        if os.path.exists(p) and (not only or n in only.split(",")):
            ims.append((n, Image.open(p).convert("RGB")))
W = [round(im.width * H / im.height) for _, im in ims]
top = 24
sh = Image.new("RGB", (sum(W) + 6 * (len(W) - 1), top + H + (330 if phone else 0)), "#222222")
dr = ImageDraw.Draw(sh)
ft = ImageFont.load_default(16)
x = 0
for (n, im), w in zip(ims, W):
    sh.paste(im.resize((w, H), Image.LANCZOS), (x, top))
    dr.text((x + 4, 3), n, fill="white", font=ft)
    if phone:
        sh.paste(im.resize((180, 320), Image.LANCZOS), (x + (w - 180) // 2, top + H + 6))
    x += w + 6
sh.save(args[0], quality=90)
print(args[0], sh.size)
