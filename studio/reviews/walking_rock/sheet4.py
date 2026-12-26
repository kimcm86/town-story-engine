"""python3 sheet4.py <outdir of shoot4.sh>: the contact sheet and the walk clip of the film-4 Duru -> studio/reviews/img, studio/reviews/walking_rock"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

O = sys.argv[1]
H = os.path.dirname(os.path.abspath(__file__))
PICK = {t["id"]: t["pick"] for t in json.load(open(O + "/stills.json"))["tiles"]}
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
W, HH, B = 480, 400, 26


def row(items, w=W, h=HH):
    r = Image.new("RGB", (4 * W, h + B), "white")
    d = ImageDraw.Draw(r)
    for i, (k, lab) in enumerate(items):
        r.paste(Image.open("%s/stills/%04d.png" % (O, PICK[k])).convert("RGB").resize((w, h), Image.LANCZOS), (i * w, B))
        d.text((i * w + 8, 3), lab, fill="black", font=F)
    return r


V = (("front", "front"), ("45", "45 degrees"), ("side", "side"), ("back", "back"))
rows = [row([("rock_" + a, "asleep under the cover, " + b) for a, b in V]), row([("tuck_" + a, "the same, cover off: " + b) for a, b in V]),
        row([("awake_" + a, "awake, " + b) for a, b in V]),
        row([("face_asleep", "face: asleep"), ("face_sleepy", "face: sleepy"), ("face_yawn", "face: yawn"), ("face_kind", "face: awake smile")]),
        row([("wiggle", "wiggle"), ("rock_stand", "rock standing up"), ("step_45", "walking"), ("apart", "the six clumps, pulled apart")])]
s = Image.new("RGB", (4 * W, sum(r.height for r in rows)))
y = 0
for r in rows:
    s.paste(r, (0, y))
    y += r.height
s.save(H + "/../img/walking_rock-duru4-sheet.jpg", quality=88)
tmp = O + "/clip"
os.makedirs(tmp, exist_ok=True)
k = 0
for part, lab in (("rock", "1  rock: asleep, wiggle, stands up, walks"), ("awake", "2  awake Duru, no cover, walks")):
    n = len(json.load(open("%s/%s_side.json" % (O, part)))["frames"])
    for i in range(1, n + 1):
        f = Image.new("RGB", (1080, 430), "white")
        for j, c in enumerate(("side", "front")):
            f.paste(Image.open("%s/%s_%s/%04d.png" % (O, part, c, i)).convert("RGB"), (j * 540, 30))
        ImageDraw.Draw(f).text((8, 5), lab, fill="black", font=F)
        k += 1
        f.save("%s/%04d.jpg" % (tmp, k), quality=92)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-frames:v", str(k), "-c:v", "libx264", "-crf", "25",
                "-pix_fmt", "yuv420p", H + "/duru4-walk.mp4"], check=True)
print(k, "frames")
