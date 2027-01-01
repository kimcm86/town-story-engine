"""Grey pictures of some moments of some shots, on one sheet.  python3 studio/reviews/sparkly/look.py <sheet.jpg> <shot>[:t,t,..] ...
t = seconds of the shot (none given: 4 moments). Waits for the shared lock and does several shots in one hold. --full draws the finished look."""
import fcntl
import os
import subprocess
import sys
import time

from PIL import Image, ImageDraw
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import anim  # noqa: E402
import plan_story  # noqa: E402
SC = os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad")
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))
NUMS = [n for n in range(1, 27) if n != 21]
a = [v for v in sys.argv[1:] if v != "--full"]
full = "--full" in sys.argv
P = plan_story.Plan(os.path.join(W, "bounce", "clips", "sparkly_footprints"))
jobs = []
for q in a[1:]:
    n, _, ts = q.partition(":")
    data = plan_story.build_beat(P, NUMS.index(int(n))).bake(24)
    m = len(data["frames"])
    fr = [min(m, max(1, int(float(t) * 24) + 1)) for t in ts.split(",")] if ts else [1, m // 3, 2 * m // 3, m]
    o = os.path.join(SC, "sfv", "look_" + n)
    os.makedirs(o + "/f", exist_ok=True)
    anim.save(data, o + "/bake.json")
    for f in fr:
        if os.path.exists("%s/f/%04d.png" % (o, f)):
            os.remove("%s/f/%04d.png" % (o, f))
    jobs.append((n, o, fr))


def sheet():
    cells = [("S%s %.2f" % (n, (f - 1) / 24), "%s/f/%04d.png" % (o, f)) for n, o, fr in jobs for f in fr]
    c = 8
    im = Image.new("RGB", (c * 240, -(-len(cells) // c) * 427), "white")
    for i, (t, p) in enumerate(cells):
        if os.path.exists(p):
            im.paste(Image.open(p).convert("RGB").resize((240, 427)), (i % c * 240, i // c * 427))
        ImageDraw.Draw(im).text((i % c * 240 + 5, i // c * 427 + 4), t, fill=(200, 0, 0))
    im.save(a[0], quality=85)


k = 0
while k < len(jobs):                                         # one hold of the lock for several shots, at most about 5 minutes
    with open(os.path.join(SC, "asset_blender.lock"), "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        t0 = time.time()
        while k < len(jobs) and time.time() - t0 < 290:
            n, o, fr = jobs[k]
            r = subprocess.run(["nice", "-n", "19", "blender", "-b", "--python-exit-code", "3", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", o + "/bake.json", o + "/f",
                                "--res", "360x640", "--samples", "8" if full else "1", "--blur", "0", "--dof", "-1"] + (["--quality", "preview"] if full else ["--grey", "workbench"])
                               + ["--pick", ",".join(map(str, fr))], capture_output=True, text=True)
            k += 1
            log = r.stdout + r.stderr
            open(o + "/log.txt", "w").write(log)
            print(n, "%.0f s" % (time.time() - t0), flush=True)
            for ln in log.splitlines():
                if "EGL" not in ln and any(w_ in ln for w_ in ("Error", "SPARKLY", "NOSE", "BAG", "  File")):
                    print("  ", ln[:200], flush=True)
    sheet()
    time.sleep(2)
print("DONE", a[0])
