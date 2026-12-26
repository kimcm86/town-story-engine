"""python3 sheet6.py <outdir of shoot4.sh>: contact sheet and clip of the ride test (lines 1, 3, 19), the drum in line 14, and lines 15 to 17 again"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

O = sys.argv[1]
H = os.path.dirname(os.path.abspath(__file__))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
W, HH, B = 540, 400, 26
p = lambda part, n: "%s/%s/%04d.png" % (O, part, n)            # noqa: E731
hit = [i + 1 for i, f in enumerate(json.load(open(O + "/ride_shell_front.json"))["frames"]) if "sori right" in f["hit"]]
rows = [[(p("wake_side", 24), "15 Pop! dust, the pieces fly away"), (p("wake_side", 33), "15 the first step, head still low"), (p("wake_front", 24), "15 the same moment from the front")],
        [(p("wake_front", 74), "15/16 a long yawn"), (p("wake_front", 139), "16 the small crouch"), (p("wake_front", 142), "16 first swing: head turns, drum flies")],
        [(p("wake_front", 146), "16 other side, head before shell"), (p("wake_front", 157), "16 then the clumps go"), (p("wake_front", 172), "17 You are our rock!")],
        [(p("ride_cover_front", 25), "3 on the cover: stick on the skin"), (p("ride_cover_side", 25), "3 Pado from the side"), (p("ride_cover_back", 25), "3 from behind")],
        [(p("ride_shell_front", hit[2]), "19 walking: the stick lands with the foot"), (p("ride_shell_side", hit[2]), "19 Pado from the side"), (p("ride_shell_back", hit[2]), "19 from behind")]]
if os.path.isdir(O + "/ride_shell_front_colour"):
    c = sorted(os.listdir(O + "/ride_shell_front_colour"))[0]
    d_ = [("ride_shell_front_colour", "19 in colour"), ("ride_cover_side_colour", "3 in colour, from Pado's side"), ("wake_side_colour", "15 in colour: smooth cut faces")]
    rows.append([("%s/%s/%s" % (O, k, sorted(x for x in os.listdir(O + "/" + k) if x.endswith(".png"))[0]), t) for k, t in d_])
s = Image.new("RGB", (3 * W, len(rows) * (HH + B)), "white")
d = ImageDraw.Draw(s)
for j, r in enumerate(rows):
    for i, (f, lab) in enumerate(r):
        s.paste(Image.open(f).convert("RGB").resize((W, HH), Image.LANCZOS), (i * W, j * (HH + B) + B))
        d.text((i * W + 8, j * (HH + B) + 3), lab, fill="black", font=F)
s.save(H + "/../img/walking_rock-ride-sheet.jpg", quality=86)
tmp = O + "/clip"
os.makedirs(tmp, exist_ok=True)
k = 0
for part, cams, lab in (("wake", ["side", "front"], "1  lines 15 to 17"), ("rock", ["side", "front"], "2  line 14: the drum hops at every landing"),
                        ("ride_cover", ["front", "side", "back"], "3  lines 1 and 3: on the cover, then the first wiggle"), ("ride_shell", ["front", "side", "back"], "4  line 19: the band on his back")):
    n = len(json.load(open("%s/%s_%s.json" % (O, part, cams[0])))["frames"])
    for i in range(1, n + 1):
        f = Image.new("RGB", (1620, 430), "white")
        for j, c in enumerate(cams):
            f.paste(Image.open("%s/%s_%s/%04d.png" % (O, part, c, i)).convert("RGB"), (j * 540 + (270 if len(cams) == 2 else 0), 30))
        ImageDraw.Draw(f).text((8, 5), "%s   frame %d" % (lab, i), fill="black", font=F)
        k += 1
        f.save("%s/%04d.jpg" % (tmp, k), quality=88)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-frames:v", str(k), "-c:v", "libx264", "-crf", "27",
                "-pix_fmt", "yuv420p", H + "/ride-test.mp4"], check=True)
print(k, "frames")
