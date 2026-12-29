"""The final of "The Walking Rock" in one command: draws every frame new, then joins picture, captions and sound.

    BLENDER_LOCK=<file> NICE=5 python3 studio/reviews/walking_rock/final.py out.mp4

It goes on where it stopped when it is started again. Its frames lie in bounce/clips/walking_rock/final/<fingerprint>/, never in segs/ (the preview).
The fingerprint is made of plan, lips, drawing code, models, size and samples: with new models or new code a new, empty folder begins, so nothing old
is kept, and a change in the middle of a run stops it (one film, one state). The lock is taken for under 5 minutes at a time and given back.
    --close 16|8      samples of the close shots CLOSE (S28 has 16 always); the rest has 8
    --res 720x1280    --dry      only say what is to be drawn        --only 18:3,40    only these frames of a beat (from 0)
    --still 17:90     one picture at 1080x1920 (or --res), into final/stills
KIDS_AVATARS: other models than assets/avatars_film4. WORDS, MIX: caption times and sound (default: those of the preview)."""
import argparse
import fcntl
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story  # noqa: E402
import settings  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
CLOSE = ("S02", "S05", "S06", "S10", "S13", "S21", "S26", "S27")
FINE = ("S28",)                                          # grey grain under Sori's hanging ear with 8
LOCKED = 280                                             # seconds a job may hold the lock
ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?")
ap.add_argument("--res")
ap.add_argument("--close", type=int, default=16)
ap.add_argument("--dry", action="store_true")
ap.add_argument("--only")
ap.add_argument("--still")
A = ap.parse_args()
RES = A.res or ("1080x1920" if A.still else "720x1280")
MODELS = os.path.abspath(os.environ.get("KIDS_AVATARS") or os.path.join(W, "assets", "avatars_film4"))
os.environ["KIDS_AVATARS"] = MODELS


def files():
    out = [os.path.join(CLIP, n) for n in ("plan.json", "lips.json", "timings.json", "audio/vo.wav")]
    for d in ("bounce/core", "bounce/moves", "bounce/camera", "bounce/tools", "bounce/render", "blender"):
        out += glob.glob(os.path.join(W, d, "**", "*.py"), recursive=True)
    out += [p for p in glob.glob(os.path.join(MODELS, "**", "*"), recursive=True) if os.path.isfile(p)]
    return sorted(p for p in out if os.path.exists(p))


def stamp():
    return [(p, os.stat(p).st_mtime_ns, os.stat(p).st_size) for p in files()]


def fingerprint():
    h = hashlib.sha256(("%s %d" % (RES, A.close)).encode())
    for p in files():
        h.update(os.path.relpath(p, MODELS if p.startswith(MODELS) else W).encode())
        with open(p, "rb") as f:
            h.update(hashlib.sha256(f.read()).digest())
    return h.hexdigest()[:10]


def whole(p):
    """a picture that was cut off when a run was stopped does not count"""
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        return False
    with open(p, "rb") as f:
        f.seek(-12, 2)
        return f.read()[4:8] == b"IEND"


def draw(bake, out, res, samples, sel):
    """in the lock -> (seconds in all, frames that came out)"""
    lk = open(os.environ["BLENDER_LOCK"], "a") if os.environ.get("BLENDER_LOCK") else None
    if lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
    t = time.time()
    r = subprocess.run(["nice", "-n", os.environ.get("NICE", "5"), settings.blender_exe(), "-b", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", bake, out,
                        "--res", res, "--samples", str(samples), "--blur", "0", "--dof", "0", "--pick", ",".join(map(str, sel))], capture_output=True, text=True)
    s = time.time() - t
    if lk:
        lk.close()
    if not all(whole(os.path.join(out, "%04d.png" % k)) for k in sel):
        sys.exit("FAILED\n" + r.stdout[-2500:] + r.stderr[-2500:])
    return s


STAMP, KEY = stamp(), fingerprint()
FPS, SEG, frames_of, build = plan_story.load(CLIP)
beats = json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))["beats"]
ROOT = os.path.join(CLIP, "final", KEY)


def bake(i, d):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "bake.json")
    if not os.path.exists(p):
        json.dump(build(i).bake(FPS), open(p + ".new", "w"), default=float)
        os.replace(p + ".new", p)
    return p


if A.still:
    i, k = map(int, A.still.split(":"))
    d = os.path.join(CLIP, "final", "stills", "%s_%d" % (KEY, i))
    s = draw(bake(i, d), d, RES, 16, [k])
    sys.exit(print("still ->", os.path.join(d, "%04d.png" % k), "%.0f s" % s))

todo, n = [], 0
for i, b in enumerate(beats):
    f0, f1 = frames_of(SEG[i][1], SEG[i][2])
    at = [s.get("at", 0) for s in b["shots"]]
    for k in range(1, f1 - f0 + 1):
        shot = [s["name"] for s, a in zip(b["shots"], at) if a - 1e-3 <= (k - 1) / FPS or a == at[0]][-1]
        smp = 16 if shot in FINE else A.close if shot in CLOSE else 8
        n += 1
        if not whole(os.path.join(ROOT, str(i), "frames", "%04d.png" % k)):
            todo.append((i, smp, k))
if A.only:
    i, ks = A.only.split(":")
    todo = [t for t in todo if t[0] == int(i) and str(t[2]) in ks.split(",")]
print("%s  %s  %d frames in the film, to draw: %d with 8 samples, %d with 16" % (KEY, RES, n, sum(t[1] == 8 for t in todo), sum(t[1] == 16 for t in todo)), flush=True)
if A.dry:
    sys.exit()
cost = {8: 40.0, 16: 65.0}                               # seconds a frame, corrected as it goes
while todo:
    if stamp() != STAMP:
        sys.exit("STOP: plan, code or a model was changed during the run. Start again: it begins a new film.")
    st = os.statvfs(W)
    if st.f_bavail * st.f_frsize < 1.6e9:
        sys.exit("STOP: less than 1.6 GB of disk left")
    i, smp, _ = todo[0]
    m = max(1, int((LOCKED - 25) / cost[smp]))
    part = [t for t in todo[:m] if t[:2] == (i, smp)]
    part = part[:next((j for j, t in enumerate(part) if t != todo[j]), len(part))]
    d = os.path.join(ROOT, str(i))
    s = draw(bake(i, d), os.path.join(d, "frames"), RES, smp, [t[2] for t in part]) if os.makedirs(os.path.join(d, "frames"), exist_ok=True) is None else 0
    c = s / len(part)
    cost[smp] = max(c, 0.5 * (cost[smp] + c))
    todo = todo[len(part):]
    print("%s beat %d frames %d-%d  %d samples  %.1f s per frame, %.0f s in the lock   %d to go   disk %.2f GB" % (time.strftime("%H:%M"), i, part[0][2], part[-1][2], smp, c, s, len(todo), st.f_bavail * st.f_frsize / 1e9), flush=True)
    time.sleep(8)                                        # somebody else's turn
if A.out and not A.only:
    env = dict(os.environ, SEGS=ROOT, WORDS=os.environ.get("WORDS", os.path.join(HERE, "colour1", "caption_words.json")), JOIN_DIR=os.environ.get("JOIN_DIR", "/dev/shm/film4_final"))
    os.makedirs(env["JOIN_DIR"], exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, "join.py"), os.environ.get("MIX", os.path.join(HERE, "colour1", "full_mix_warm.wav")), A.out], env=env, check=True)
