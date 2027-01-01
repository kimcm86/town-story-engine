"""Film 6 picture tests -> one contact sheet: pictures in a row with the film's caption, guide ticks and a label.

    SPARK=<group> python3 bounce/tools/sparkly_sheet.py <dir with frames/> <sheet.jpg> [--w 270] [--also 180] [--no-caption]
        [--pick 0,2,3] [--frames 2,8,10 (plain film frames, for the glide)] [--crop x0,y0,x1,y1]
--also 180: a second row with the same pictures at the size of a small phone picture (180 x 320)."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, k) for k in ("core", "moves", "tools", "scenes")]
import post  # noqa: E402
import sparkly_layout as L  # noqa: E402

work, sheet = sys.argv[1:3]
opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d      # noqa: E731
W, also = int(opt("--w", 270)), int(opt("--also", 0))
font = ImageFont.load_default(13)
post.STYLES["word"]["base"] = 0.77                          # the line for kids films (tools/story_render.py)
tiles = []
if opt("--frames"):
    for f in opt("--frames").split(","):
        tiles.append(("%.2f s" % ((int(f) - 1) / L.FPS), Image.open(os.path.join(work, "frames", "%04d.png" % int(f))).convert("RGB")))
else:
    for i, sh in enumerate(L.LIST):
        if opt("--pick") and str(i) not in opt("--pick").split(","):
            continue
        im = Image.open(os.path.join(work, "frames", "%04d.png" % L.frame_of(i))).convert("RGBA")
        if sh["word"] and "--no-caption" not in sys.argv:
            post._draw_caps(im, [(-1.0, 1.0, sh["word"], "word")], 0.0, 24)
            d = ImageDraw.Draw(im)
            for a in (0, im.width - 14):
                d.line((a, im.height * 0.72, a + 14, im.height * 0.72), fill=(220, 40, 40), width=3)
        tiles.append(("shot " + sh["shot"], im.convert("RGB")))
if opt("--crop"):
    c = [float(v) for v in opt("--crop").split(",")]
    tiles = [(n, im.crop((int(c[0] * im.width), int(c[1] * im.height), int(c[2] * im.width), int(c[3] * im.height)))) for n, im in tiles]
per = int(opt("--per", len(tiles)))
rows = [(tiles[k:k + per], W) for k in range(0, len(tiles), per)] + ([(tiles, also)] if also else [])
hs = [round(w * r[0][1].height / r[0][1].width) for r, w in rows]
out = Image.new("RGB", (max(len(r) * (w + 6) for r, w in rows), sum(h + 22 for h in hs)), (250, 250, 250))
y = 0
for (r, w), h in zip(rows, hs):
    for k, (n, im) in enumerate(r):
        ImageDraw.Draw(out).text((k * (w + 6) + 3, y + 3), n + ("  at %d x %d" % (w, h) if w == also else ""), fill=(20, 20, 20), font=font)
        out.paste(im.resize((w, h), Image.LANCZOS), (k * (w + 6), y + 19))
    y += h + 22
os.makedirs(os.path.dirname(os.path.abspath(sheet)), exist_ok=True)
out.save(sheet, quality=86)
print(sheet, out.size)
