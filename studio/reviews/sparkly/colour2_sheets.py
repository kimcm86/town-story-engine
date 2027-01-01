"""Old stills beside the new ones (look.py --final), one sheet per group of fixed shots.   python3 studio/reviews/sparkly/colour2_sheets.py <folder with the old stills n.png>
-> colour2/*.jpg; small pictures under a pair: the moments before and after, drawn small (look.py n!:t,t); 7-phone-size.jpg = 180x320"""
import glob
import os
import sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
SC = os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad")
OLD = sys.argv[1]
GROUPS = {"1-shot-13": (13,), "2-shots-11-25": (11, 25), "3-shots-3-9-15": (3, 9, 15), "4-shots-23-26": (23, 26), "5-shots-5-12-14-18": (5, 12, 14, 18), "6-shots-20-22-24": (20, 22, 24)}
new = lambda n: max(glob.glob("%s/sfv/fin_%d/*_graded.png" % (SC, n)), key=os.path.getmtime)      # noqa: E731
os.makedirs(os.path.join(H, "colour2"), exist_ok=True)


def put(im, p, x, y, w, t):
    im.paste(Image.open(p).convert("RGB").resize((w, w * 16 // 9), Image.LANCZOS), (x, y + 18))
    ImageDraw.Draw(im).text((x + 4, y + 3), t, fill=(0, 0, 0))


for name, ns in GROUPS.items():
    w, sm = 480, 236
    im = Image.new("RGB", (len(ns) * (2 * w + 24), 20 + w * 16 // 9 + 24 + sm * 16 // 9), "white")
    for i, n in enumerate(ns):
        x = i * (2 * w + 24)
        put(im, os.path.join(OLD, "%d.png" % n), x, 0, w, "shot %d  OLD" % n)
        t = (int(os.path.basename(new(n))[:4]) - 1) / 24
        put(im, new(n), x + w + 4, 0, w, "shot %d  NEW  %.2f s" % (n, t))
        few = sorted(glob.glob("%s/sfv/col_%d/f/*.png" % (SC, n)))
        few = few if len(few) <= 4 else [few[k * (len(few) - 1) // 3] for k in range(4)]
        for k, p in enumerate(few):
            put(im, p, x + k * (sm + 4), 20 + w * 16 // 9 + 4, sm, "new, small, %.2f s" % ((int(os.path.basename(p)[:4]) - 1) / 24))
    im.save(os.path.join(H, "colour2", name + ".jpg"), quality=88)
ns = sorted(n for g in GROUPS.values() for n in g)
im = Image.new("RGB", (len(ns) * 184, 2 * 342), "white")
for i, n in enumerate(ns):
    put(im, os.path.join(OLD, "%d.png" % n), i * 184, 0, 180, "%d old" % n)
    put(im, new(n), i * 184, 342, 180, "%d new" % n)
im.save(os.path.join(H, "colour2", "7-phone-size.jpg"), quality=90)
