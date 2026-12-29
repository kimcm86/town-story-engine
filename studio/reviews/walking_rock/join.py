"""Join the colour frames of bounce/clips/walking_rock/segs into one film: soft grade, word captions, the finished sound mix.

    python3 studio/reviews/walking_rock/join.py studio/reviews/walking_rock/sound1/full_mix.wav out.mp4

FRAMES=<json {film frame from 1: picture}>: these (final.py) instead of segs/; only a part of the film is joined when it holds only a part.
WORDS=<timings.json>: word times for the captions only, when a voice was replaced and the cuts stay.
Same steps as bounce/tools/story_render.py --only-post, but with the given mix instead of a new automatic one."""
import glob
import json
import os
import shutil
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import grade  # noqa: E402
import plan_story  # noqa: E402
import post  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
mix, out = [os.path.abspath(p) for p in sys.argv[1:3]]
FPS, SEG, frames_of, build = plan_story.load(CLIP)
fdir = os.path.join(os.environ.get("JOIN_DIR", CLIP), "frames")          # about 0.9 GB: JOIN_DIR=/dev/shm/film4 keeps it off the disk
shutil.rmtree(fdir, ignore_errors=True)
os.makedirs(fdir)
pairs, missing = [], []
given = {int(k): v for k, v in json.load(open(os.environ["FRAMES"])).items()} if os.environ.get("FRAMES") else None
for n, p in sorted((given or {}).items()):
    (pairs if os.path.exists(p) else missing).append((p, os.path.join(fdir, "%04d.png" % n)))
for i, s in enumerate(SEG if given is None else []):
    f0, f1 = frames_of(s[1], s[2])
    for k in range(f1 - f0):
        p = os.path.join(CLIP, "segs", str(i), "frames", "%04d.png" % (k + 1))
        (pairs if os.path.exists(p) else missing).append((p, os.path.join(fdir, "%04d.png" % (f0 + k + 1))))
if missing:
    sys.exit("missing %d frames, first %s" % (len(missing), missing[0][0]))
grade.grade_files(pairs, "kids")
tm = json.load(open(os.environ.get("WORDS", os.path.join(CLIP, "timings.json")), encoding="utf8"))
caps = []
DONE = {16, 85}                                        # "boing!" and "rock!": everybody laughs afterwards, so the word goes 0.3 s after it is said
for k, w in enumerate(tm["words"]):
    text = w.strip('".,!?;:¿¡').lower()
    if text:
        end = tm["times"][k + 1][0] if k + 1 < len(tm["words"]) else tm["duration"]
        caps.append([tm["times"][k][0], min(end, tm["times"][k][1] + 0.3) if k in DONE else end, text, "word", 0.77])
for base in sorted({c[4] for c in caps}):
    post.STYLES["word"]["base"] = base
    post.captions(fdir, dict(fps=FPS, captions=[c[:4] for c in caps if c[4] == base], effects=[]))
silent = os.path.join(os.path.dirname(fdir), "silent.mp4")
n0 = min(given) if given else 1
if n0 > 1:                                             # a part: numbered from 1 for the film file, its sound from the same place
    for n in sorted(given):
        os.rename(os.path.join(fdir, "%04d.png" % n), os.path.join(fdir, "%04d.png" % (n - n0 + 1)))
post.encode(fdir, silent, FPS)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-ss", "%.4f" % ((n0 - 1) / FPS), "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k", "-shortest", out], check=True)
print("film ->", out, len(pairs), "frames")
