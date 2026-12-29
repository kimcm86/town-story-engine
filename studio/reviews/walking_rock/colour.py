"""The colour preview shot by shot (540x960, 8 samples, as make_video.py preview): only the shots you name.

    python3 studio/reviews/walking_rock/colour.py S01 S02 S24:16-38 ...        S24:16-38 = only these frames of its beat (from 1)

Frames go to bounce/clips/walking_rock/segs/<beat>/frames, where story_render.py --only-post looks for them. Frames that are there are kept
(delete them to draw them again). BLENDER_LOCK=<file>: taken for CHUNK frames at a time, then given back, so others get their turn.
HOLD=<seconds>: keep the lock over several shots for that long, then give it back once (only when film work goes first).
KIDS_AVATARS: point it at a copy of the models, so that a repair in the middle of the run cannot get into half a shot."""
import fcntl
import json
import os
import subprocess
import sys
import time

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story  # noqa: E402
import settings  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
CHUNK = int(os.environ.get("CHUNK", "24"))
FPS, SEG, frames_of, build = plan_story.load(os.environ.get("DATA", CLIP))        # DATA=<a copy of the clip with other lips.json and audio/vo.wav>: new mouths, same staging
beats = json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))["beats"]


def parts(shot):
    """-> [(beat, first frame, last frame)], from 1; a shot can go on over the next line"""
    out = []
    for i, b in enumerate(beats):
        f0, f1 = frames_of(SEG[i][1], SEG[i][2])
        at = [s.get("at", 0) for s in b["shots"]] + [1e9]
        for s, a, z in zip(b["shots"], at, at[1:]):
            k = [k + 1 for k in range(f1 - f0) if a - 1e-3 <= k / FPS < z - 1e-3]
            if s["name"] == shot and k:
                out.append((i, k[0], k[-1]))
    return out


HOLD = float(os.environ.get("HOLD", "0"))
held = [None, 0.0]                                    # the open lock file, when it was taken


def hold():
    if held[0] and time.time() - held[1] > HOLD:
        held[0].close()
        held[0] = None
        print("%s lock given back once" % time.strftime("%H:%M"), flush=True)
        time.sleep(8)
    if held[0] is None:
        held[0] = open(os.environ["BLENDER_LOCK"], "a")
        fcntl.flock(held[0], fcntl.LOCK_EX)
        held[1] = time.time()
        print("%s lock taken" % time.strftime("%H:%M"), flush=True)


drawn = spent = 0
for a in sys.argv[1:]:
    shot, _, only = a.partition(":")
    for i, a0, a1 in parts(shot):
        if only:
            a0, a1 = [int(v) for v in only.split("-")]
        seg = os.path.join(CLIP, "segs", str(i))
        fd = os.path.join(seg, "frames")
        os.makedirs(fd, exist_ok=True)
        json.dump(build(i).bake(FPS), open(os.path.join(seg, "bake.json"), "w"), default=float)
        todo = [k for k in range(a0, a1 + 1) if not os.path.exists(os.path.join(fd, "%04d.png" % k))]
        while todo:
            n = 1
            while n < min(CHUNK, len(todo)) and todo[n] == todo[0] + n:
                n += 1
            st = os.statvfs(W)
            if st.f_bavail * st.f_frsize < 1.6e9:
                sys.exit("STOP: less than 1.6 GB of disk left")
            cmd = ["nice", "-n", os.environ.get("NICE", "19"), settings.blender_exe(), "-b", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", os.path.join(seg, "bake.json"), fd,
                   "--res", "540x960", "--samples", os.environ.get("SAMPLES", "8"), "--blur", "0", "--dof", "0", "--frames", "%d-%d" % (todo[0], todo[n - 1])]
            lock = os.environ.get("BLENDER_LOCK") if not HOLD else None
            if HOLD:
                hold()
            r = subprocess.run((["flock", lock] if lock else []) + cmd, capture_output=True, text=True)
            if "RENDERED" not in r.stdout:
                sys.exit("FAILED %s\n" % shot + r.stdout[-2500:] + r.stderr[-2500:])
            sec = [float(v.split()[1]) for v in r.stdout.splitlines() if v.startswith("RENDER_SECONDS")][0]
            drawn, spent = drawn + n, spent + sec
            print("%s %s beat %d frames %d-%d  %.1f s per frame   disk %.2f GB" % (time.strftime("%H:%M"), shot, i, todo[0], todo[n - 1], sec / n, st.f_bavail * st.f_frsize / 1e9), flush=True)
            todo = todo[n:]
            if not HOLD:
                time.sleep(4)
print("DRAWN %d frames, %.1f s per frame" % (drawn, spent / max(1, drawn)), flush=True)
