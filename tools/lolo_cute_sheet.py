"""Sheets for the cuter lolo candidates: python3 tools/lolo_cute_sheet.py <work dir> <out dir>
<work dir>/sheet/<today|A|B|C>/frames/0001.png (closed smile), 0030.png (laugh); <work dir>/still/<..>/frames/0042.png
-> lolo-cute-faces.jpg (rows today, A, B, C; front and three-quarter; mouth shut | open)
   lolo-cute-film.jpg  (the same film picture four times, and the friends enlarged)"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, O = sys.argv[1], sys.argv[2]
N = sys.argv[3].split(",") if len(sys.argv) > 3 else ["today", "A", "B", "C"]      # folders
LAB = sys.argv[4].split(",") if len(sys.argv) > 4 else N                              # their labels
PRE = sys.argv[5] if len(sys.argv) > 5 else "lolo-cute"
FRAMES = [f for f in ("0001", "0030") if os.path.exists(os.path.join(W, "sheet", N[-1], "frames", f + ".png"))] if len(sys.argv) > 3 else ["0001", "0030"]
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    F = ImageFont.load_default()


def tag(im, t):
    d = ImageDraw.Draw(im)
    if not t:
        return im
    d.rectangle((0, 0, 26 + 19 * len(t), 44), fill=(255, 255, 255))
    d.text((10, 5), t, fill=(30, 30, 30), font=F)
    return im


cw, ch = 800, 444
one = len(FRAMES) == 1                # one picture per friend: two columns of friends
sh = Image.new("RGB", (cw * 2, ch * (2 if one else 4)), (240, 238, 232))
for i, n in enumerate(N):
    for j, f in enumerate(FRAMES):
        p = os.path.join(W, "sheet", n, "frames", f + ".png")
        if os.path.exists(p):
            xy = ((i % 2) * cw, (i // 2) * ch) if one else (j * cw, i * ch)
            sh.paste(tag(Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS), LAB[i] if (one or j == 0) else ""), xy)
sh.save(os.path.join(O, PRE + "-faces.jpg"), quality=90)

fw, fh = 405, 720
box = (0, 395, 540, 665)                       # the friends in beat 19 frame 42
zw, zh = fw * 4 // 2, int((box[3] - box[1]) * (fw * 2 / 540))
fl = Image.new("RGB", (fw * 4, fh + zh * 2), (240, 238, 232))
for i, n in enumerate(N):
    p = os.path.join(W, "still", n, "frames", "0042.png")
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGB")
    fl.paste(tag(im.resize((fw, fh), Image.LANCZOS), LAB[i]), (i * fw, 0))
    fl.paste(tag(im.crop(box).resize((zw, zh), Image.LANCZOS), LAB[i]), ((i % 2) * zw, fh + (i // 2) * zh))
fl.save(os.path.join(O, PRE + "-film.jpg"), quality=90)
print("ok")
