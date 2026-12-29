"""Block layouts of film 5: real captions, placement numbers and the contact sheet (scenes/little_cloud_layout.py).

    KIDS_AVATARS=<approved models> python3 bounce/tools/layout_sheet.py <dir with bake.json and frames/> <sheet.jpg> <numbers.json>

Heights and widths are the drawn corners of each friend's model boxes (feet, head) put through the shot's camera, in %
of the picture from the top and from the left. The caption is drawn by tools/post.py exactly as the film does it."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "tools"), os.path.join(B, "scenes")]
import heights as HT  # noqa: E402
import little_cloud_layout as L  # noqa: E402
import post  # noqa: E402

work, sheet, numbers = sys.argv[1:4]
post.STYLES["word"]["base"] = 0.77                          # tools/story_render.py: the line for kids films
FACE_LOW, FEET = 72.0, 80.0
bake = json.load(open(os.path.join(work, "bake.json")))
pct = lambda v: round(100 * v, 1)                           # noqa: E731


def boxes(sh, n, cam, st):
    """head box and feet of a standing friend in the picture"""
    lo, hi = HT.head_box(n, HT.size_of(n))
    c, s = math.cos(st["yaw"]), math.sin(st["yaw"])
    x0, y0, z0 = st["loc"]
    w = lambda x, y, z: (x0 + x * c - y * s, y0 + x * s + y * c, z0 + z)          # noqa: E731
    pts = [L.project(cam, w(x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    # chin and crown at the middle of the head (the box corners nearer the lens would say too low)
    mid = [L.project(cam, w(0, hi[1] * 0.6, z))[1] for z in (lo[2], hi[2])]
    # sideways the head is round: an ellipse, not its box
    k = [L.project(cam, w(0.5 * (lo[0] + hi[0]) + 0.5 * (hi[0] - lo[0]) * math.cos(a), 0.5 * (lo[1] + hi[1]) + 0.5 * (hi[1] - lo[1]) * math.sin(a), 0.5 * (lo[2] + hi[2])))[0]
         for a in [i * math.pi / 18 for i in range(36)]]
    del pts
    return dict(left=min(k), right=max(k), top=mid[1], chin=mid[0], feet=L.project(cam, w(0, 0, 0))[1],
                near=-math.dist(cam["pos"], (x0, y0, z0 + 3)))


out, tiles = [], []
for i, sh in enumerate(L.SHOTS):
    f = L.frame_of(i)
    fr = bake["frames"][f - 1]
    cam = fr["cam"]
    im = Image.open(os.path.join(work, "frames", "%04d.png" % f)).convert("RGBA")
    W, H = im.size
    word = sh["word"].lower()
    lines, base = post._layout(im, word, "word")
    capw = post._advances(lines[0][3], lines[0][0], lines[0][4])[1]
    h_ = lines[0][3].getbbox(word, anchor="ls")
    cap = dict(word=word, top=(base + h_[1]) / H, bottom=(base + h_[3]) / H, left=(W - capw) / 2 / W, right=(W + capw) / 2 / W)
    post._draw_caps(im, [(-1.0, 1.0, word, "word")], 0.0, 24)
    e = dict(shot=sh["shot"], line=sh["line"], camera=dict(az=sh["az"], el=sh["el"], fov=sh["fov"], distance=round(math.dist(cam["pos"], cam["target"]), 1),
             picture_height=sh["hp"], camera_height=round(cam["pos"][2], 1)), caption={k: (v if k == "word" else pct(v)) for k, v in cap.items()}, friends={})
    bx = {n: boxes(sh, n, cam, fr["actors"][n]) for n in sh["friends"]}
    for n, b in sorted(bx.items(), key=lambda q: q[1]["left"] + q[1]["right"]):
        x, y, z = fr["actors"][n]["loc"]
        hide = [(max(b["left"], o["left"]), min(b["right"], o["right"])) for m, o in bx.items() if m != n and o["near"] > b["near"] and o["top"] < b["chin"] and o["chin"] > b["top"]]
        cov = max([max(0.0, q - p) for p, q in hide] or [0.0]) / (b["right"] - b["left"])
        e["friends"][n] = dict(size=round(b["feet"] - b["top"], 3), head_top=pct(b["top"]), chin=pct(b["chin"]), feet=pct(b["feet"]), left=pct(b["left"]), right=pct(b["right"]),
                               face_above_72=b["chin"] * 100 <= FACE_LOW, head_width_covered=pct(cov), inside=b["left"] >= 0 and b["right"] <= 1,
                               place=[round(x, 1), round(y, 1)], from_middle=round(math.hypot(x, y), 1), grass=round(z, 1))
    c = sh.get("cloud")
    if c:
        x, y = L.place(sh, c["s"], c["d"])
        z = L.cloud_mid(c)
        t, b = L.project(cam, (x, y, z + 0.95))[1], L.project(cam, (x, y, z - 0.95))[1]
        e["little_cloud"] = dict(top=pct(t), bottom=pct(b), above_grass=[round(z - 0.95, 1), round(z + 0.95, 1)])
        for m in sh.get("steps", ()):
            e["little_cloud"]["top at %.1f studs" % m] = pct(L.project(cam, (x, y, m))[1])
    b = sh.get("big")
    if b:
        x, y = L.place(sh, b["s"], b["d"])
        e["big_clouds_lower_edge"] = pct(L.project(cam, (x, y, L.BIG_LOW))[1])
        if b.get("bump"):
            e["gap"] = dict(studs=0.8, of_picture=pct(L.project(cam, (x, y, L.BIG_LOW - 0.8))[1] - L.project(cam, (x, y, L.BIG_LOW))[1]))
            e["gap"]["pixels_at_180x320"] = round(e["gap"]["of_picture"] * 3.2, 1)
    out.append(e)
    im = im.convert("RGB")
    im.save(os.path.join(work, "shot_%s.png" % sh["shot"].replace(" ", "_")))
    if sh.get("deep"):
        small = im.resize((180, 320), Image.LANCZOS)
        small.save(os.path.join(work, "shot_18_180x320.png"))
    d = ImageDraw.Draw(im)
    for v, colr in ((FACE_LOW, (220, 60, 60)), (FEET, (40, 120, 60))):            # guide ticks at the edges only
        for a in (0, W - 26):
            d.line((a, H * v / 100, a + 26, H * v / 100), fill=colr, width=4)
    for m in sh.get("steps", ()):                            # the lower steps of a climb: where the cloud's top stops
        y = H * L.project(cam, (*L.place(sh, c["s"], c["d"]), m))[1]
        x = W * L.project(cam, (*L.place(sh, c["s"], c["d"]), m))[0]
        for q in range(-60, 60, 20):
            d.line((x + q, y, x + q + 11, y), fill=(60, 60, 90), width=3)
    tiles.append((sh, im))
json.dump(dict(film="little_cloud", what="block layouts, % of the picture from the top / left; place = studs from the hilltop (180, -14); chin must be above 72, feet about 80",
               shots=out), open(numbers, "w"), indent=1)

TW, TH, G, HEAD = 432, 768, 16, 40
font = ImageFont.truetype(os.path.join(os.path.dirname(B), "assets", "fonts", "Fredoka-var.ttf"), 26)
cols = 4
rows = (len(tiles) + cols - 1) // cols
A = Image.new("RGB", (cols * (TW + G) + G, rows * (TH + HEAD + G) + G), "white")
d = ImageDraw.Draw(A)
for k, (sh, im) in enumerate(tiles):
    x, y = G + (k % cols) * (TW + G), G + (k // cols) * (TH + HEAD + G)
    d.text((x, y), "Shot %s   az %d" % (sh["shot"], sh["az"]) + ("   real phone size" if sh.get("deep") else ""), font=font, fill=(30, 30, 40))
    if sh.get("deep"):                                       # the gap: exactly 180 x 320 pixels when the sheet is seen 1:1
        A.paste(small, (x, y + HEAD))
        A.paste(im.resize((TW - 196, (TW - 196) * 16 // 9), Image.LANCZOS), (x + 196, y + HEAD))
    else:
        A.paste(im.resize((TW, TH), Image.LANCZOS), (x, y + HEAD))
A.save(sheet, quality=90)
for e in out:
    print(e["shot"], e["caption"], {k: e[k] for k in ("little_cloud", "big_clouds_lower_edge", "gap") if k in e})
    for n, b in e["friends"].items():
        print("   %-5s size %.2f head %5.1f chin %5.1f feet %5.1f x %5.1f..%5.1f cover %3.0f%% place %s r %.1f" % (n, b["size"], b["head_top"], b["chin"], b["feet"], b["left"], b["right"], b["head_width_covered"], b["place"], b["from_middle"]))
