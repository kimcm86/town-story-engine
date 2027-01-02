"""Draw picture tests of film 7 and put them on a sheet.   python3 bounce/tools/rainy_shoot.py <group> <outdir> [--res 360x640] [--samples 6] [--quality preview] [--only 0,2] [--grey]

Holds the studio's shared Blender lock while it draws (one Blender, nice). Prints the seconds of every picture."""
import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = "/tmp/claude-0/s/391583893702/scratchpad"
ap = argparse.ArgumentParser()
ap.add_argument("group")
ap.add_argument("out")
ap.add_argument("--res", default="360x640")
ap.add_argument("--samples", default="6")
ap.add_argument("--quality", default="preview")
ap.add_argument("--only")
ap.add_argument("--twice", action="store_true", help="two neighbouring frames of each: the second one is the honest time")
ap.add_argument("--movie", action="store_true", help="every frame")
ap.add_argument("--grey", action="store_true")
a = ap.parse_args()
os.environ["RP"] = a.group
if a.group == "blanket":
    os.environ["RP_STATE"] = "dry"                        # before the rain: only pebbles in the grass
if a.only:
    os.environ["RP_ONLY"] = a.only
os.environ.setdefault("KIDS_AVATARS", SCR + "/rp_avatars")
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "scenes")]
import anim  # noqa: E402
import rainy_tests as T  # noqa: E402

os.makedirs(a.out, exist_ok=True)
bake = os.path.join(a.out, "bake.json")
anim.save(T.extras(T.build().bake(T.FPS)), bake)
pick = [f for g, _ in T.stills() for f in ([g, g + 1] if a.twice else [g])]
cmd = ["nice", "-n", "12", "timeout", "-k", "5", "900", "blender", "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--", bake, os.path.join(a.out, "frames"),
       "--res", a.res, "--samples", a.samples, "--blur", "0", "--dof", "0", "--quality", a.quality, *([] if a.movie else ["--pick", ",".join(map(str, pick))])] + (["--grey", "workbench"] if a.grey else [])
with open(SCR + "/asset_blender.lock", "a") as lock:
    t0 = time.time()
    fcntl.flock(lock, fcntl.LOCK_EX)
    print("waited %.0f s for the lock" % (time.time() - t0), flush=True)
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, close_fds=True)
    print("blender %.0f s" % (time.time() - t0))
open(os.path.join(a.out, "log.txt"), "w").write(p.stdout + "\n==ERR==\n" + p.stderr)
for ln in (p.stdout + p.stderr).splitlines():
    if re.search(r"Error|Traceback|error:|Time: \d.*Saving|line \d+, in", ln):
        print(ln[:300])
fr = os.path.join(a.out, "frames")
ts = [(f, os.path.getmtime(os.path.join(fr, "%04d.png" % f))) for f in pick if os.path.exists(os.path.join(fr, "%04d.png" % f))]
print("seconds between pictures:", [(f, round(t - u, 1)) for (f, t), (_, u) in zip(ts[1:], ts)])
json.dump({str(f): n for f, n in T.stills()}, open(os.path.join(a.out, "names.json"), "w"))
