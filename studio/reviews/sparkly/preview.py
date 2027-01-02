"""Film 6: draw the whole film in short turns of the shared lock; stop and start again at any time.
  python3 studio/reviews/sparkly/preview.py [--res 540x960] [--samples 8] [--turn 280] [--shots 18,15,...] [--join] [--dry]

The numbers here are PLACES in the film, 1 to 25 (shot 22 is 21, 26 is 25). Every picture lands in bounce/clips/sparkly_footprints/segs/<shot - 1>/frames, where story_render.py --only-post looks for it.
A turn draws the missing pictures of one shot with TWO Blenders at once (one leaves half of the computer idle, three are slower, four fill
the memory; the size of the picture hardly matters, the samples do) and is stopped after --turn seconds; whole pictures stay, a torn one is drawn again.
A shot whose bake, size or samples changed is drawn anew, the others stay. A change of the drawing code or a model is NOT noticed: delete
that shot's folder. Stops by itself under 2 GB of free disk, or when a shot gets no further in two turns. --join: sound, captions, out.mp4
at the end (no Blender). --dry: bakes in memory and says what is missing; nothing is written."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes", "render")] + [W]
import plan_story  # noqa: E402
from PIL import Image  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", default="8")
ap.add_argument("--turn", type=int, default=280)
ap.add_argument("--shots", default="1")
ap.add_argument("--join", action="store_true")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
CLIP = os.path.join(W, "bounce", "clips", "sparkly_footprints")
LOCK = os.path.join(os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad"), "asset_blender.lock")
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))
P = plan_story.Plan(CLIP)
first = [int(v) for v in a.shots.split(",")]
order = first + ([n for n in range(1, 26) if n not in first] if a.shots == ap.get_default("shots") else [])


def say(*v):
    print(time.strftime("%H:%M:%S"), *v, flush=True)


def whole(p):
    try:
        with Image.open(p) as im:
            im.load()
            return "%dx%d" % im.size == a.res
    except Exception:
        return False


def missing(d, n):
    return [k for k in range(1, n + 1) if not whole(os.path.join(d, "frames", "%04d.png" % k))]


def near(a, b, tol=0.0011):
    """equal but for the last digit of a rounded number: the time of a word written another way moves it, nobody sees it"""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(near(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(near(x, y, tol) for x, y in zip(a, b))
    if type(a) in (int, float) and type(b) in (int, float):
        return abs(a - b) <= tol
    return a == b


for n in order:
    d = os.path.join(CLIP, "segs", str(n - 1))
    data = plan_story.build_beat(P, n - 1).bake(24)
    _, t0, t1 = plan_story.load(CLIP)[1][n - 1][:3]
    f0, f1 = plan_story.frames_of(t0, t1)
    count = min(len(data["frames"]), f1 - f0)                               # a bake can be one picture longer than its shot
    text = json.dumps(data)
    key = hashlib.sha256((text + a.res + a.samples).encode()).hexdigest()
    kf = os.path.join(d, "key")
    same = os.path.exists(kf) and open(kf).read() == key
    if not same and os.path.exists(kf):                                      # the drawn bake is kept when the new one is the same to the eye
        old = open(os.path.join(d, "bake.json")).read()
        same = open(kf).read() == hashlib.sha256((old + a.res + a.samples).encode()).hexdigest() and near(json.loads(old), json.loads(text))
    if a.dry:
        say("shot", n, "missing", len(missing(d, count)) if same else count, "of", count)
        continue
    if not same:
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(os.path.join(d, "frames"))
        open(os.path.join(d, "bake.json"), "w").write(text)
        open(kf, "w").write(key)
    todo, stuck = missing(d, count), 0
    while todo:
        if shutil.disk_usage(CLIP).free < 2e9:
            sys.exit("under 2 GB of free disk: stopped, everything drawn is kept")
        with open(LOCK, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)                                 # one hold for both Blenders; the lock goes when they are done
            t = time.time()
            jobs = [subprocess.Popen(["nice", "-n", "10", "timeout", "-k", "5", str(a.turn), "blender", "-b", "--python", os.path.join(W, "bounce", "render", "blender_render.py"),
                                      "--", os.path.join(d, "bake.json"), os.path.join(d, "frames"), "--res", a.res, "--samples", a.samples, "--blur", "0", "--dof", "0",
                                      "--quality", "preview", "--pick", ",".join(map(str, part))],
                                     stdout=open(os.path.join(d, "log%d" % k), "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, pass_fds=(lock.fileno(),),
                                     env=dict(os.environ, OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1"))
                    for k, part in enumerate(p for p in (todo[0::2], todo[1::2]) if p)]
            for q in jobs:
                q.wait()
            took = time.time() - t
        left = missing(d, count)
        say("shot", n, "drew", len(todo) - len(left), "left", len(left), "in %d s" % took)
        stuck = stuck + 1 if len(left) == len(todo) else 0
        if stuck == 2:
            sys.exit("shot %d gets no further: see %s/log0" % (n, d))
        todo = left
        time.sleep(3)                                                        # the others in the queue get their turn
    say("shot", n, "whole") if not a.dry else None
if a.join and not a.dry:
    sys.exit(subprocess.run([sys.executable, os.path.join(W, "bounce", "tools", "story_render.py"), CLIP, "--only-post", "--music-db", "12", "--caption-y", "0.77"]).returncode)
