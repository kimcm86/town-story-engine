"""Sheets for the cuter lolo candidates: python3 tools/lolo_cute_sheet.py <work dir> <out dir>
<work dir>/sheet/<today|A|B|C>/frames/0001.png (closed smile), 0030.png (laugh); <work dir>/still/<..>/frames/0042.png
-> lolo-cute-faces.jpg (rows today, A, B, C; front and three-quarter; mouth shut | open)
   lolo-cute-film.jpg  (the same film picture four times, and the friends enlarged)"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, O = sys.argv[1], sys.argv[2]
N = ["today", "A", "B", "C"]
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    F = ImageFont.load_default()


def tag(im, t):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 26 + 19 * len(t), 44), fill=(255, 255, 255))
    d.text((10, 5), t, fill=(30, 30, 30), font=F)
    return im


cw, ch = 800, 444
sh = Image.new("RGB", (cw * 2, ch * 4), (240, 238, 232))
for i, n in enumerate(N):
    for j, f in enumerate(("0001", "0030")):
        p = os.path.join(W, "sheet", n, "frames", f + ".png")
        if os.path.exists(p):
            sh.paste(Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS), (j * cw, i * ch))
    tag(sh, n) if i == 0 else ImageDraw.Draw(sh).rectangle((0, i * ch, 26 + 19 * len(n), i * ch + 44), fill=(255, 255, 255))
    ImageDraw.Draw(sh).text((10, i * ch + 5), n, fill=(30, 30, 30), font=F)
sh.save(os.path.join(O, "lolo-cute-faces.jpg"), quality=90)

fw, fh = 405, 720
box = (0, 395, 540, 665)                       # the friends in beat 19 frame 42
zw, zh = fw * 4 // 2, int((box[3] - box[1]) * (fw * 2 / 540))
fl = Image.new("RGB", (fw * 4, fh + zh * 2), (240, 238, 232))
for i, n in enumerate(N):
    p = os.path.join(W, "still", n, "frames", "0042.png")
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGB")
    fl.paste(tag(im.resize((fw, fh), Image.LANCZOS), n), (i * fw, 0))
    fl.paste(tag(im.crop(box).resize((zw, zh), Image.LANCZOS), n), ((i % 2) * zw, fh + (i // 2) * zh))
fl.save(os.path.join(O, "lolo-cute-film.jpg"), quality=90)
print("ok")
