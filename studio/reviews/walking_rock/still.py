"""Colour pictures of chosen moments, with the film's own light, surface and soft grade.   python3 studio/reviews/walking_rock/still.py outdir 17:2.6 18:3.8 ...

<line, from 1>:<seconds from the start of the line>. RES=720x1280, SAMPLES=12 (as make_video.py final --mid).   BLENDER_LOCK=<file>"""
import json
import os
import subprocess
import sys
import tempfile

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import grade  # noqa: E402
import plan_story  # noqa: E402
import settings  # noqa: E402

FPS, SEG, frames_of, build = plan_story.load(os.path.join(W, "bounce", "clips", "walking_rock"))
out = os.path.abspath(sys.argv[1])
os.makedirs(out, exist_ok=True)
for a in sys.argv[2:]:
    ln, t = a.split(":")
    f = int(round(float(t) * FPS)) + 1
    with tempfile.TemporaryDirectory() as o:
        json.dump(build(int(ln) - 1).bake(FPS), open(os.path.join(o, "bake.json"), "w"), default=float)
        cmd = ["nice", "-n", "19", settings.blender_exe(), "-b", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", os.path.join(o, "bake.json"), o,
               "--res", os.environ.get("RES", "720x1280"), "--samples", os.environ.get("SAMPLES", "12"), "--quality", "preview", "--blur", "0", "--dof", os.environ.get("DOF", "0"), "--pick", str(f)]
        r = subprocess.run((["flock", os.environ["BLENDER_LOCK"]] if os.environ.get("BLENDER_LOCK") else []) + cmd, capture_output=True, text=True)
        if "RENDERED" not in r.stdout:
            sys.exit(r.stdout[-2500:] + r.stderr[-2500:])
        p = os.path.join(out, "line%s_%.2f.png" % (ln, float(t)))
        grade.grade_files([(os.path.join(o, "%04d.png" % f), p)], "kids", 1)
        print("still ->", p, flush=True)
