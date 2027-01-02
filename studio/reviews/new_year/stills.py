"""Draws the New Year pictures of bounce/scenes/newyear_layout.py.  python3 studio/reviews/new_year/stills.py <out dir> <shot>... [--res 540x960] [--samples 8] [--n 1]
--n 3 draws three pictures in one run and tells the seconds of each (the first one holds the loading of shaders). Waits for the shared lock, one shot a hold.
A name like film17@1.0 is a picture of the film itself: shot 17 at second 1.0, as plan.json (or the folder NY_CLIP) has it.
Each picture is graded like a finished kids film and also saved at 180x320 (<shot>_small.png)."""
import argparse
import fcntl
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))] + [os.path.join(W, "bounce", p) for p in ("scenes", "core", "moves", "tools")] + [W]
import anim  # noqa: E402
import grade  # noqa: E402
import newyear_layout as L  # noqa: E402

q = argparse.ArgumentParser()
q.add_argument("out")
q.add_argument("shots", nargs="+")
q.add_argument("--res", default="540x960")
q.add_argument("--samples", default="8")
q.add_argument("--n", type=int, default=1)
q.add_argument("--more", default="", help="more words for blender_render.py")
q = q.parse_args()
SC = os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad")
os.makedirs(q.out, exist_ok=True)
for s in q.shots:
    o = os.path.join(q.out, s)
    os.makedirs(o, exist_ok=True)
    nth = 1
    if s.startswith("film"):
        import sketch
        k, t = s[4:].split("@")
        b = sketch.scene(int(k))[1]
        nth = min(len(b["frames"]), int(float(t) * 24) + 1)
        anim.save(b, o + "/bake.json")
    else:
        L.SHOTS[s]["len"] = max(q.n, L.SHOTS[s].get("len", 1))
        anim.save(L.scene(s).bake(24), o + "/bake.json")
    with open(os.path.join(SC, "asset_blender.lock"), "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        t0 = time.time()
        r = subprocess.run(["nice", "-n", "10", "blender", "-b", "--python-exit-code", "3", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", o + "/bake.json", o, "--res", q.res,
                            "--samples", q.samples, "--blur", "0", "--dof", "-1", "--quality", "preview"] + (["--frames", "1-%d" % q.n] if q.n > 1 else ["--pick", str(nth)]) + q.more.split(),
                           capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS="4"))
    log = r.stdout + r.stderr
    open(o + "/log.txt", "w").write(log)
    if nth > 1 and os.path.exists("%s/%04d.png" % (o, nth)):
        os.replace("%s/%04d.png" % (o, nth), o + "/0001.png")
    ms = [os.path.getmtime("%s/%04d.png" % (o, i + 1)) for i in range(q.n) if os.path.exists("%s/%04d.png" % (o, i + 1))]
    print(s, q.res, q.samples, "whole run %.0f s, first picture after %.0f s, next ones %s s" % (time.time() - t0, (ms or [0])[0] - t0, " ".join("%.1f" % (b - a) for a, b in zip(ms, ms[1:]))), flush=True)
    for ln in log.splitlines():
        if "EGL" not in ln and any(w in ln for w in ("Error", "  File")):
            print("  ", ln[:220], flush=True)
    if ms:
        im = np.asarray(Image.open("%s/%04d.png" % (o, len(ms))).convert("RGB"), np.float32) / 255
        im = Image.fromarray((np.clip(grade.grade(im, grade.PRESETS["kids"]), 0, 1) * 255 + 0.5).astype("uint8"))
        im.save(os.path.join(q.out, s + ".png"))
        im.resize((180, 320), Image.LANCZOS).save(os.path.join(q.out, s + "_small.png"))
