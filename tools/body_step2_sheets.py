"""Sheets of the step-2 proof run (tools/body_step2.sh).   body_step2_sheets.py <work dir> <out dir>"""
import os
import sys

from PIL import Image, ImageDraw

W, O = sys.argv[1], sys.argv[2]
N = ["nubi", "moko", "lolo", "tali", "mellow"]
views = [("front", "front"), ("tq", "three-quarter"), ("side", "side"), ("back", "back")]
ims = [Image.open(os.path.join(W, "c_proud_%s.png" % k)).convert("RGB") for k, _ in views]
w, h = ims[0].size
s = Image.new("RGB", (w, h * 4), "white")
for i, im in enumerate(ims):
    s.paste(im, (0, i * h))
    ImageDraw.Draw(s).text((8, i * h + 6), views[i][1] + "    " + " | ".join(N) + "   (true relative size, closed smile)", fill=(0, 0, 0))
s.save(os.path.join(O, "step2-lineup.jpg"), quality=90)
s.crop((0, 0, w, 2 * h)).save(os.path.join(O, "step2-lineup-front-tq.jpg"), quality=90)
s.crop((0, 2 * h, w, 4 * h)).save(os.path.join(O, "step2-lineup-side-back.jpg"), quality=90)
cw = w // 5
# faces, enlarged: front and three-quarter of each friend
fz = Image.new("RGB", (5 * 520, 2 * 520), "white")
for r in range(2):
    for i in range(5):
        c = ims[r].crop((i * cw, 0, (i + 1) * cw, h))
        bb = c.point(lambda v: 255 if v < 225 else 0).convert("L").getbbox() or (0, 0, cw, h)
        top = bb[1]
        side = int(0.56 * (bb[3] - bb[1]))
        cx = (bb[0] + bb[2]) // 2
        fz.paste(c.crop((cx - side // 2, top - 10, cx + side // 2, top - 10 + side)).resize((520, 520), Image.LANCZOS), (i * 520, r * 520))
fz.save(os.path.join(O, "step2-faces.jpg"), quality=92)
# phone size: the front line-up as it would be 320 px high
ph = ims[0].resize((int(w * 320 / h), 320), Image.LANCZOS)
ph.save(os.path.join(O, "step2-phone.png"))
rows = [("arms60", "arms out 60"), ("arms", "arms out 90"), ("raise", "arms raised (150), front"), ("raisetq", "arms raised, three-quarter"),
        ("sittq", "sitting, three-quarter"), ("sitside", "sitting, side")]
pm = [Image.open(os.path.join(W, "p_%s.png" % k)).convert("RGB") for k, _ in rows]
pw, phh = pm[0].size
p = Image.new("RGB", (pw, phh * len(pm)), "white")
for i, im in enumerate(pm):
    p.paste(im, (0, i * phh))
    ImageDraw.Draw(p).text((8, i * phh + 6), rows[i][1] + "    " + " | ".join(N) + "   (built colours, plain shading)", fill=(0, 0, 0))
p.save(os.path.join(O, "step2-poses.jpg"), quality=88)
p.crop((0, 0, pw, 3 * phh)).save(os.path.join(O, "step2-poses-arms.jpg"), quality=88)
p.crop((0, 3 * phh, pw, 6 * phh)).save(os.path.join(O, "step2-poses-sit.jpg"), quality=88)
print("sheets saved")
