"""Grey pictures of chosen moments, straight from the plan.   python3 studio/reviews/walking_rock/look.py out.jpg 1:0,.5,1 3:.2,.4 ...

<line, from 1>:<seconds from the start of the line, comma> or 3:a-b/step. One Blender per line (10-25 s), one row per line.
A line whose bake did not change is not drawn again (TMPDIR/rock_look). RES=270x480, COLS=n wraps.   BLENDER_LOCK=<file>"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story  # noqa: E402
import settings  # noqa: E402

RES = os.environ.get("RES", "270x480")
OUT = os.path.join(os.environ.get("TMPDIR") or tempfile.gettempdir(), "rock_look")
FPS, SEG, frames_of, build = plan_story.load(os.path.join(W, "bounce", "clips", "walking_rock"))
rows = []
for a in sys.argv[2:]:
    ln, ts = a.split(":")
    i = int(ln) - 1
    d = json.loads(json.dumps(build(i).bake(FPS), default=float))
    n = len(d["frames"])
    F = []
    for q in ts.split(","):
        if "-" in q:
            r, _, s = q.partition("/")
            p0, p1 = map(float, r.split("-"))
            while p0 <= p1 + 1e-6:
                F.append(p0)
                p0 += float(s or 0.1)
        else:
            F.append(float(q))
    F = sorted({min(n, max(1, int(round(t * FPS)) + 1)) for t in F})
    s = json.dumps(d, sort_keys=True)
    o = os.path.join(OUT, "%02d-%s-%s" % (i, hashlib.md5(s.encode()).hexdigest()[:10], RES))
    os.makedirs(o, exist_ok=True)
    todo = [f for f in F if not os.path.exists(os.path.join(o, "%04d.png" % f))]
    if todo:
        json.dump(d, open(os.path.join(o, "bake.json"), "w"))
        cmd = ["nice", "-n", "19", settings.blender_exe(), "-b", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", os.path.join(o, "bake.json"), o,
               "--res", RES, "--samples", "1", "--blur", "0", "--dof", "-1", "--grey", "workbench", "--pick", ",".join(map(str, todo))]
        r = subprocess.run((["flock", os.environ["BLENDER_LOCK"]] if os.environ.get("BLENDER_LOCK") else []) + cmd, capture_output=True, text=True)
        os.remove(os.path.join(o, "bake.json"))
        if "RENDERED" not in r.stdout:
            print(r.stdout[-1500:], r.stderr[-1500:])
    rows.append([("L%s %.2f" % (ln, (f - 1) / FPS), os.path.join(o, "%04d.png" % f)) for f in F])
w, h = map(int, RES.split("x"))
C = int(os.environ.get("COLS", 0))
if C:
    q = [x for r in rows for x in r]
    rows = [q[k:k + C] for k in range(0, len(q), C)]
im = Image.new("RGB", (w * max(map(len, rows)), h * len(rows)), (20, 20, 20))
dr = ImageDraw.Draw(im)
for y, r in enumerate(rows):
    for x, (t, f) in enumerate(r):
        if os.path.exists(f):
            im.paste(Image.open(f).convert("RGB"), (x * w, y * h))
        dr.text((x * w + 4, y * h + 3), t, fill="red")
im.save(sys.argv[1], quality=88)
