#!/bin/bash
# Film 7, repair round after the vice-president's 72 points: draw ONLY the grey shots whose bake changed, then join the film.
#   nohup bash studio/reviews/rainy_picnic/redraw_grey.sh > <log> 2>&1 &
#   bash studio/reviews/rainy_picnic/redraw_grey.sh --list      only say what would be drawn (no Blender, nothing written)
# One shot per turn at the shared Blender lock. Stopped or broken off: start it again, finished shots stay.
# Stops (code 3) under 1.5 GB of free disk. Makes rainy_picnic_grey2.mp4 and grey2_sheet_XX.jpg beside this file;
# the last line is always "GREY7 EXIT <code>" (0 good, 2 a shot that had the GO would change, 3 disk, 4 already running).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
export KIDS_AVATARS="${KIDS_AVATARS:-$ROOT/assets/avatars_film7}"
export BLENDER_LOCK="${BLENDER_LOCK:-/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock}"
export CLIP="${CLIP:-$ROOT/bounce/clips/rainy_picnic}" OUT="${OUT:-$HERE}" MIN_MB="${MIN_MB:-1536}"
export PYTHONDONTWRITEBYTECODE=1 ROOT LIST="$1"
trap 'c=$?; echo "GREY7 EXIT $c"' EXIT
child=
trap '[ -n "$child" ] && kill "$child" 2>/dev/null && wait "$child"; exit 143' TERM INT HUP
cd "$ROOT" || exit 1
python3 -u - <<'PY' &
import fcntl, glob, hashlib, os, shutil, signal, subprocess, sys, tempfile, time
signal.signal(signal.SIGTERM, lambda *a: sys.exit(143))          # an exception: subprocess.run then stops its Blender
ROOT, CLIP, OUT, LIST = (os.environ[k] for k in ("ROOT", "CLIP", "OUT", "LIST"))
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import grey_video as G
SIZE, ENGINE = "360x640", "workbench"
KEEP = (2, 8, 11, 18, 19, 20)                                    # the vice-president's GO: must stay as they are


def room():
    mb = min(shutil.disk_usage(p).free for p in (CLIP, OUT)) // 2 ** 20
    if mb < int(os.environ["MIN_MB"]):
        print("only %d MB free, under %s: stopped. Make room and start again." % (mb, os.environ["MIN_MB"]))
        sys.exit(3)
    return mb


if LIST != "--list":
    own = open(os.path.join(CLIP, "grey", "redraw.lock"), "a")
    try:
        fcntl.flock(own, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another redraw of this film is running")
        sys.exit(4)
    room()
story = G._story(CLIP)
todo = []
for i, sg in enumerate(story.SEGMENTS):
    seg = os.path.join(CLIP, "grey", "segs", "%02d" % i)
    f0, f1 = story.frames_of(sg[1], sg[2])
    with tempfile.TemporaryDirectory() as t:
        _d, h, _s = G._bake(story, i, t)
    tag = "%s %s %s" % (h, SIZE, ENGINE)
    dp = os.path.join(seg, "done")
    if len(glob.glob(os.path.join(seg, "frames", "*.png"))) != f1 - f0 or not os.path.exists(dp) or open(dp).read() != tag:
        todo.append((i, seg, tag, f1 - f0))
print("to draw: shots %s, %d frames" % (" ".join(str(q[0] + 1) for q in todo) or "none", sum(q[3] for q in todo)))
bad = [q[0] + 1 for q in todo if q[0] + 1 in KEEP]
if bad:
    print("shots %s had the GO and would change: stopped" % bad)
    sys.exit(2)
if LIST == "--list":
    sys.exit(0)
for k, (i, seg, tag, n) in enumerate(todo):
    room()
    with G._Lock():
        mb = room()                                              # again: the wait for the lock can be long
        if os.path.exists(os.path.join(seg, "done")):
            os.remove(os.path.join(seg, "done"))
        for f in glob.glob(os.path.join(seg, "frames", "*.png")):
            os.remove(f)
        _d, h, _s = G._bake(story, i, seg)
        if h != tag.split()[0]:
            sys.exit("shot %d: the plan changed while this was running, start again" % (i + 1))
        t0 = time.time()
        G._draw(seg, SIZE, ENGINE, [])
    got = len(glob.glob(os.path.join(seg, "frames", "*.png")))
    if got != n:
        sys.exit("shot %d: %d of %d frames" % (i + 1, got, n))
    open(os.path.join(seg, "bake.md5"), "w").write(h)
    open(os.path.join(seg, "done"), "w").write(tag)
    print("shot %d drawn (%d of %d): %d frames, %.0f s, %d MB free" % (i + 1, k + 1, len(todo), n, time.time() - t0, mb))
room()


def no_draw(*a):
    sys.exit("the join wanted to draw: start again")


G._draw = no_draw
film = G.grey(CLIP, size=SIZE, engine=ENGINE)                    # every shot is there: only labels, captions, voices, sheets
for f in glob.glob(os.path.join(OUT, "grey2_sheet_*.jpg")):
    os.remove(f)
for f in sorted(glob.glob(os.path.join(CLIP, "grey", "sheet_*.jpg"))):
    shutil.copy(f, os.path.join(OUT, "grey2_" + os.path.basename(f)))
new = os.path.join(OUT, "rainy_picnic_grey2.mp4")
shutil.copy(film, new + ".part")
os.replace(new + ".part", new)
kinds = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "csv=p=0", new],
                       capture_output=True, text=True, check=True).stdout.split()
print("film:", new, *kinds)
if "audio" not in kinds or "video" not in kinds:
    sys.exit("the film has no voice or no picture")
PY
child=$!
wait "$child"
exit $?
