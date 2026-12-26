"""python3 sheet5.py <outdir of shoot4.sh>: contact sheet and grey clip of the wake-up test (lines 15 to 17) and the heavier walk"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

O = sys.argv[1]
H = os.path.dirname(os.path.abspath(__file__))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
PICK = {t["id"]: t["pick"] for t in json.load(open(O + "/stills.json"))["tiles"]}
W, HH, B = 600, 444, 26
wake = lambda n: "%s/wake_front_colour/%04d.png" % (O, n)      # noqa: E731
still = lambda k: "%s/stills/%04d.png" % (O, PICK[k])          # noqa: E731
rows = [[(wake(8), "line 14/15: the rock stands"), (wake(23), "15 Pop! the plug goes, small dust"), (wake(27), "15 the head comes out low")],
        [(wake(56), "15 then up, two small steps"), (wake(84), "16 stretch and yawn"), (wake(116), "16 drum hops, clumps slide sideways")],
        [(wake(150), "17 the honey shell"), (still("awake_side"), "the thicker front lip, side"), (still("awake_45"), "the front lip, 45 degrees")],
        [(still("face_yawn"), "yawn: round corners"), (still("yawn_side"), "yawn, side"), (still("apart"), "six clumps and three plug pieces")]]
s = Image.new("RGB", (3 * W, len(rows) * (HH + B)), "white")
d = ImageDraw.Draw(s)
for j, r in enumerate(rows):
    for i, (p, lab) in enumerate(r):
        m = Image.open(p).convert("RGB")
        k = max(W / m.width, HH / m.height)
        m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
        s.paste(m.crop(((m.width - W) // 2, (m.height - HH) // 2, (m.width + W) // 2, (m.height + HH) // 2)), (i * W, j * (HH + B) + B))
        d.text((i * W + 8, j * (HH + B) + 3), lab, fill="black", font=F)
s.save(H + "/../img/walking_rock-wake-sheet.jpg", quality=88)
tmp = O + "/clip"
os.makedirs(tmp, exist_ok=True)
k = 0
for part, cams, lab in (("wiggle", ["front"], "1  the wiggle grows: line 4, line 7, line 11"), ("rock", ["side", "front"], "2  line 14: heavier, faster steps"),
                        ("awake", ["side"], "3  line 19: the calm walk"), ("wake", ["side", "front"], "4  lines 15 to 17")):
    n = len(json.load(open("%s/%s_%s.json" % (O, part, cams[0])))["frames"])
    for i in range(1, n + 1):
        f = Image.new("RGB", (1080, 430), "white")
        for j, c in enumerate(cams):
            f.paste(Image.open("%s/%s_%s/%04d.png" % (O, part, c, i)).convert("RGB"), (j * 540 if len(cams) > 1 else 270, 30))
        ImageDraw.Draw(f).text((8, 5), "%s   frame %d" % (lab, i), fill="black", font=F)
        k += 1
        f.save("%s/%04d.jpg" % (tmp, k), quality=90)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-frames:v", str(k), "-c:v", "libx264", "-crf", "26",
                "-pix_fmt", "yuv420p", H + "/wake-test.mp4"], check=True)
print(k, "frames")
