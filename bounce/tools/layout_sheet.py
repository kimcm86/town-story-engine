"""Block layouts of film 5: real captions, placement numbers and the contact sheet (scenes/little_cloud_layout.py).

    KIDS_AVATARS=<approved models> python3 bounce/tools/layout_sheet.py <dir with frames/> <sheet.jpg> <numbers.json>
    ONLY=6,12 ...      just these shots

Heights and widths are each friend's model boxes (feet, head) put through the shot's camera, in %
of the picture from the top and from the left. The caption is drawn by tools/post.py exactly as the film does it."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "tools"), os.path.join(B, "scenes")]
import little_cloud_layout as L  # noqa: E402
import post  # noqa: E402

work, sheet, numbers = sys.argv[1:4]
post.STYLES["word"]["base"] = 0.77                          # tools/story_render.py: the line for kids films
FACE_LOW, FEET = 72.0, 80.0
pct = lambda v: round(100 * v, 1)                           # noqa: E731


def turned(p):
    return dict(x=pct(p[0]), y=pct(p[1]))


ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
out, tiles = [], []
for i, sh in enumerate(L.SHOTS):
    if ONLY and sh["shot"] not in ONLY:
        continue
    im = Image.open(os.path.join(work, "frames", "%04d.png" % L.frame_of(i))).convert("RGBA")
    W, H = im.size
    c = L.camera(sh)
    cam = L.cam_dict(c)
    word = sh["word"].lower()
    e = dict(shot=sh["shot"], line=sh["line"], group=sh["group"], picture_height=sh["hp"],
             camera=dict({k: round(v, 2) for k, v in c.items()}, height=round(cam["pos"][2], 1)), friends={})
    if word:
        lines, base = post._layout(im, word, "word")
        capw = post._advances(lines[0][3], lines[0][0], lines[0][4])[1]
        h_ = lines[0][3].getbbox(word, anchor="ls")
        e["caption"] = dict(word=word, top=pct((base + h_[1]) / H), bottom=pct((base + h_[3]) / H), left=pct((W - capw) / 2 / W), right=pct((W + capw) / 2 / W))
        post._draw_caps(im, [(-1.0, 1.0, word, "word")], 0.0, 24)
    for n, b in sorted(L.measure(sh).items(), key=lambda q: q[1]["left"]):
        e["friends"][n] = dict(face=b["face"], face_seen=pct(b["seen"]), size=round(b["feet"] - b["top"], 3), head_top=pct(b["top"]), chin=pct(b["chin"]), feet=pct(b["feet"]),
                               left=pct(b["left"]), right=pct(b["right"]), left_with_ears=pct(b["ear_left"]), right_with_ears=pct(b["ear_right"]),
                               place=[round(v, 1) for v in b["at"]], grass=round(b["grass"], 1))
    if sh.get("hide"):
        e["left_out"] = list(sh["hide"])
    if sh.get("cloud"):
        (x, y, z), (wd, hg) = L.cloud_at(sh)
        e["little_cloud"] = dict(kind=sh["cloud"].get("kind", "normal"), top=pct(L.project(cam, (x, y, z + hg / 2))[1]), bottom=pct(L.project(cam, (x, y, z - hg / 2))[1]))
        for m in sh.get("steps", ()):
            e["little_cloud"]["top at %.1f studs" % m] = pct(L.project(cam, (x, y, m))[1])
    b = sh.get("big")
    if b:
        e["big_clouds_lower_edge"] = pct(L.project(cam, (*b["at"], b["low"]))[1])
        if sh.get("cloud"):
            e["gap_percent"] = round(e["little_cloud"]["top"] - e["big_clouds_lower_edge"], 1)
    if sh.get("rainbow"):
        z0 = -L.TOP_Z - 0.3
        e["rainbow"] = {k: turned(L.project(cam, (L.BOW["x"] + s * L.BOW["r"], L.BOW["y"], z0 + up))) for k, s, up in (("left_end", 1, 0), ("top", 0, L.BOW["r"] * L.BOW["up"]), ("right_end", -1, 0))}
    out.append(e)
    im = im.convert("RGB")
    if sh["shot"] == "18":
        im.resize((180, 320), Image.LANCZOS).save(os.path.join(work, "shot_18_180x320.png"))
    d = ImageDraw.Draw(im)
    for v, colr in ((FACE_LOW, (220, 60, 60)), (FEET, (40, 120, 60))):            # guide ticks at the edges only
        for a in (0, W - 18):
            d.line((a, H * v / 100, a + 18, H * v / 100), fill=colr, width=4)
    for m in sh.get("steps", ()):                            # the lower steps of a climb: where the cloud's top stops
        x_, y_ = L.project(cam, (x, y, m), W, H)
        for q in range(-60, 60, 20):
            d.line((x_ + q, y_, x_ + q + 11, y_), fill=(60, 60, 90), width=3)
    tiles.append((sh, im))
json.dump(dict(film="little_cloud", what="block layouts of all shots, % of the picture from the top / left; a face is counted without ears; place = studs from the hilltop (180, -14)",
               shots=out), open(numbers, "w"), indent=1)

TW, TH, G, HEAD, COLS = 360, 640, 14, 56, 5
fonts = [ImageFont.truetype(os.path.join(os.path.dirname(B), "assets", "fonts", "Fredoka-var.ttf"), v) for v in (22, 17)]
for f_ in fonts:
    f_.set_variation_by_axes([500, 100])
PER = 13
pages = [tiles[k:k + PER] for k in range(0, len(tiles), PER)]
for pg, page in enumerate(pages):
    rows = (len(page) + COLS - 1) // COLS
    A = Image.new("RGB", (min(COLS, len(page)) * (TW + G) + G, rows * (TH + HEAD + G) + G), "white")
    d = ImageDraw.Draw(A)
    for k, (sh, im) in enumerate(page):
        x, y = G + (k % COLS) * (TW + G), G + (k // COLS) * (TH + HEAD + G)
        d.text((x, y), "%s   az %d, %g studs" % (sh["shot"], sh["az"], sh["hp"]), font=fonts[0], fill=(30, 30, 40))
        size = 17
        while fonts[1].getlength(sh["line"]) * size / 17 > TW:
            size -= 1
        f_ = fonts[1].font_variant(size=size)
        f_.set_variation_by_axes([500, 100])
        d.text((x, y + 29), sh["line"], font=f_, fill=(70, 70, 90))
        A.paste(im.resize((TW, TH), Image.LANCZOS), (x, y + HEAD))
    A.save(sheet if len(pages) == 1 else sheet.replace(".jpg", "-%d.jpg" % (pg + 1)), quality=88)
bad = 0
for e in out:
    for n, b in e["friends"].items():
        w = [q for q, v in (("face cut by the edge", b["face"] == "cut"), ("chin below 72", b["face"] == "in" and b["chin"] > FACE_LOW), ("face covered, %d%% seen" % b["face_seen"], b["face"] == "in" and b["face_seen"] < 90)) if v]
        if w:
            bad += 1
            print("shot", e["shot"], n, ", ".join(w), "chin %.1f x %.1f..%.1f" % (b["chin"], b["left"], b["right"]))
    print(e["shot"], {k: e[k] for k in ("little_cloud", "big_clouds_lower_edge", "gap_percent", "rainbow") if k in e})
print("marks missed:", bad)
