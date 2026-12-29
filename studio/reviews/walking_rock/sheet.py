"""Overview sheet of the grey film.   python3 studio/reviews/walking_rock/sheet.py film.mp4 out.jpg line:sec,sec ...   (or line:a-b/step)"""
import importlib.util
import os
import subprocess
import sys

from PIL import Image, ImageDraw
import io

D = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("mk", os.path.join(D, "mkplan.py"))
mk = importlib.util.module_from_spec(sp)
sp.loader.exec_module(mk)
W_, C = int(os.environ.get("W", 216)), int(os.environ.get("COLS", 9))
H_ = W_ * 16 // 9
P = []
for a in sys.argv[3:]:
    n, ts = a.split(":")
    for q in ts.split(","):
        r, _, s = q.partition("/")
        if "-" in r:
            a0, a1 = map(float, r.split("-"))
            while a0 <= a1 + 1e-6:
                P.append((int(n), a0))
                a0 += float(s or 0.0833)
        else:
            P.append((int(n), float(r)))
im = Image.new("RGB", (W_ * min(C, len(P)), H_ * -(-len(P) // C)), (20, 20, 20))
dr = ImageDraw.Draw(im)
for k, (n, t) in enumerate(P):
    f = round((mk.T(n) + t) * 24)
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % (f / 24 + 0.01), "-i", sys.argv[1], "-frames:v", "1", "-vf", "scale=%d:%d" % (W_, H_), "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    x, y = k % C * W_, k // C * H_
    if b:
        im.paste(Image.open(io.BytesIO(b)).convert("RGB"), (x, y))
    dr.text((x + 4, y + 3), "%d  %.2f" % (n, t), fill="red")
im.save(sys.argv[2], quality=88)
