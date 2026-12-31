"""The final of "The Walking Rock" in one command: draws what is missing, then joins picture, captions and sound.

    BLENDER_LOCK=<file> NICE=5 python3 studio/reviews/walking_rock/final.py out.mp4

It goes on where it stopped when it is started again. The shots of FIRST are drawn first and joined as out_first.mp4 (with sound) while the rest goes on.
The lock is taken for about LOCKED seconds (12 minutes) at a time and given back.

Which finished frames stay valid. Every shot of a line has a folder of its own in bounce/clips/walking_rock/final/<size>/ and a fingerprint of all it uses:
    motion    what happens in its line, frame by frame (plan, lips, motion code: whatever they do to the picture is in here), and its own camera
    models    every file of the friends in it        set   other files the drawing opens, textures, props        settings  size, samples, Blender
    code      the drawing code
While all five are the same the frames stay. If one changes, that shot is drawn anew in a new folder; the others stay. The whole line counts, because ears,
faces and dust go on moving over a cut. Which files the drawing opens is not guessed: Blender reports them, and a file that was not known is added.
Changed drawing code cannot be judged by a program: every shot is drawn anew, unless you say
    --keep S02,S05 --because "only the rock's dust was changed"        keep these finished shots although the drawing code changed (nothing else may have)
That is written into final/log.txt and shown at every start; the list of all shots with their state lies beside the film (out.mp4.shots.txt).
A file that changes during a run stops it.

    --dry             only say which shots are finished and why the others are not
    --close 16|8      samples of the close shots CLOSE (S28 has 16 always); the rest: --wide 16|8
    --res 720x1280    --only S24:3,S19      only these shots (:3 = their first 3 frames), no join (a shot that runs over two lines: 10_S15 = one part)
    --still 17:90     one picture at 1080x1920 (or --res) of a beat (from 0) and frame, into final/stills
    --clean           delete folders of shots that this film no longer uses
KIDS_AVATARS: other models than assets/avatars_film4. WORDS, MIX: caption times and sound (default: the mix with the yawn, sound2/, and the times of the preview)."""
import argparse
import fcntl
import glob
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOTION = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")]
sys.path[:0] = MOTION + [W]
import plan_story  # noqa: E402
import settings  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
FINAL = os.path.join(CLIP, "final")
FIRST = ("S24", "S25")                                   # the VP wants to see these before the rest is finished
CLOSE = ("S02", "S05", "S06", "S10", "S13", "S21", "S26", "S27")
FINE = ("S28",)                                          # grey grain under Sori's hanging ear with 8
LOCKED = int(os.environ.get("LOCKED", "720"))            # seconds a job may hold the lock
AT_ONCE = int(os.environ.get("AT_ONCE", "2"))             # drawings at the same time
SETUP = 110                                              # seconds Blender needs before its first frame: counted apart, else slow jobs get ever smaller
MIX = os.environ.get("MIX", os.path.join(HERE, "sound2", "full_mix_yawn.wav"))                # with Duru's own yawn (35.84 to 36.46 s)
WORDS = os.environ.get("WORDS", os.path.join(HERE, "colour1", "caption_words.json"))
RENDER = os.path.join(W, "bounce", "render", "blender_render.py")
ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?")
ap.add_argument("--res")
ap.add_argument("--close", type=int, default=16)
ap.add_argument("--wide", type=int, default=16)            # 8 left grain on sleeves and arms (seen in S01)
ap.add_argument("--dry", action="store_true")
ap.add_argument("--only")
ap.add_argument("--still")
ap.add_argument("--keep")
ap.add_argument("--because")
ap.add_argument("--clean", action="store_true")
A = ap.parse_args()
if bool(A.keep) != bool(A.because):
    sys.exit("--keep and --because go together")
if A.out and not (os.path.exists(MIX) and os.path.exists(WORDS)):
    sys.exit("no sound or no caption times: %s, %s" % (MIX, WORDS))
RES = A.res or ("1080x1920" if A.still else "720x1280")
MODELS = os.path.abspath(os.environ.get("KIDS_AVATARS") or os.path.join(W, "assets", "avatars_film4"))
os.environ["KIDS_AVATARS"] = MODELS
os.makedirs(FINAL, exist_ok=True)
one = open(os.path.join(FINAL, "running"), "a")
try:
    fcntl.flock(one, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    sys.exit("final.py is running already")


def log(s):
    print(s, flush=True)
    with open(os.path.join(FINAL, "log.txt"), "a", encoding="utf8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + s + "\n")


# ------------------------------------------------------------------ files and their hashes
_h = {}                                                  # path -> (time and size, hash)


def sha(p):
    if not os.path.exists(p):
        return "none"
    st = os.stat(p)
    k = (st.st_mtime_ns, st.st_size)
    if p not in _h or _h[p][0] != k:
        with open(p, "rb") as f:
            _h[p] = (k, hashlib.sha256(f.read()).hexdigest()[:16])
    return _h[p][1]


def short(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=float).encode()).hexdigest()[:12]


def name(p):
    return "models/" + os.path.relpath(p, MODELS) if p.startswith(MODELS + os.sep) else os.path.relpath(p, W)


def path(n):
    return os.path.join(MODELS, n[7:]) if n.startswith("models/") else os.path.join(W, n)


READS = os.path.join(FINAL, "reads.json")                # what the drawing opens, reported by Blender itself (HOOK)
reads = set(json.load(open(READS))) if os.path.exists(READS) else {name(RENDER)}
HOOK = """
import sys, os, atexit
_seen = set()
def _hook(e, a):
    if e == "open" and isinstance(a[0], (str, bytes)) and (a[1] is None or "r" in str(a[1])):
        _seen.add(os.path.abspath(os.fsdecode(a[0])))
sys.addaudithook(_hook)
def _tell():
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f:
            _seen.add(os.path.abspath(f))
    with open(os.environ["FINAL_READS"], "w") as f:
        f.write("\\n".join(sorted(_seen)))
atexit.register(_tell)
"""


def model_files(avatar):
    """all files that can belong to a friend, wherever the renderer looks for them"""
    d = [os.path.join(MODELS, avatar)] + glob.glob(os.path.join(W, "assets", "avatars*", avatar)) + glob.glob(os.path.join(W, "assets", "avatars*", avatar + "_toon"))
    f = [p for q in d for p in glob.glob(os.path.join(q, "**", "*"), recursive=True) if os.path.isfile(p)]
    return sorted(set(f + glob.glob(os.path.join(MODELS, "_skins", avatar + ".*"))))


def of_model(n):
    return n.startswith("models/") or n.startswith("assets/avatars")


def code_files():
    return {n: sha(path(n)) for n in sorted(reads) if n.endswith(".py")}


def set_files():
    f = [p for d in ("textures", "models", "generated") for p in glob.glob(os.path.join(W, "assets", d, "**", "*"), recursive=True) if os.path.isfile(p)]
    return {n: sha(path(n)) for n in sorted(set(map(name, f)) | {n for n in reads if not n.endswith(".py") and not of_model(n)})}


# ------------------------------------------------------------------ the shots
source = lambda: {name(p): sha(p) for p in [os.path.join(CLIP, n) for n in ("plan.json", "lips.json", "timings.json", "audio/vo.wav")] + [q for d in MOTION for q in glob.glob(d + "/*.py")]}      # noqa: E731
SOURCE = source()
FPS, SEG, frames_of, build = plan_story.load(CLIP)
beats = json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))["beats"]
exe = settings.blender_exe()
BLENDER = [exe, sha(shutil.which(exe) or exe)]


def bake(i):
    return json.loads(json.dumps(build(i).bake(FPS), default=float))


class Shot:
    """one camera of one line"""

    def __init__(self, i, cut, shot, B, frames, f0):
        self.i, self.name, self.B, self.frames, self.f0 = i, shot, B, frames, f0
        self.id = "%02d_%s" % (i, shot)
        self.samples = 16 if shot in FINE else A.close if shot in CLOSE else A.wide
        self.motion = short([{k: v for k, v in B.items() if k != "frames"}, [f if f.get("cut", 0) == cut else {k: v for k, v in f.items() if k != "cam"} for f in B["frames"]]])
        self.models = sorted(set(B["actors"].values()))

    def parts(self):
        P = {"motion": self.motion, "models": short({name(p): sha(p) for a in self.models for p in model_files(a)}), "set": short(SETF), "code": short(CODEF),
             "settings": "%s, %d samples, %s" % (RES, self.samples, BLENDER)}
        return P

    def place(self):
        """its folder for the state of now -> path; a kept one if somebody said so"""
        P = self.parts()
        k = KEPT.get(self.id)
        if k and k["parts"] == P:
            return os.path.join(ROOT, self.id, k["folder"])
        return os.path.join(ROOT, self.id, short(P))

    def png(self, k):
        return os.path.join(self.dir, "%04d.png" % k)

    def missing(self):
        return [k for k in self.frames if not whole(self.png(k))]

    def older(self):
        """[(folder, its parts, frames finished)], newest first"""
        out = []
        for p in glob.glob(os.path.join(ROOT, self.id, "*", "parts.json")):
            d = os.path.dirname(p)
            out.append((os.path.getmtime(p), d, json.load(open(p)), sum(whole(os.path.join(d, "%04d.png" % k)) for k in self.frames)))
        return [o[1:] for o in sorted(out, key=lambda o: -o[0])]


def whole(p):
    """a picture that was cut off when a run was stopped does not count"""
    if not os.path.exists(p) or os.path.getsize(p) < 200:
        return False
    with open(p, "rb") as f:
        f.seek(-12, 2)
        return f.read()[4:8] == b"IEND"


def draw(bk, out, res, samples, sel):
    """in the lock -> seconds in all. Every file the drawing opened is known afterwards: -> the new ones"""
    lk = open(os.environ["BLENDER_LOCK"], "a") if os.environ.get("BLENDER_LOCK") else None
    if lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
    t = time.time()
    # one Blender leaves about half of the four cores idle (vertex work is one thread), so AT_ONCE of them share the frames
    jobs = []
    for n, mine in enumerate(m for m in (sel[j::AT_ONCE] for j in range(AT_ONCE)) if m):
        rd = os.path.join(FINAL, "opened%d.txt" % n)
        if os.path.exists(rd):
            os.remove(rd)
        tx = open(os.path.join(FINAL, "blender%d.txt" % n), "w+")
        jobs.append((rd, tx, subprocess.Popen(["nice", "-n", os.environ.get("NICE", "5"), exe, "-b", "--python-expr", HOOK, "--python", RENDER, "--", bk, out,
                     "--res", res, "--samples", str(samples), "--blur", "0", "--dof", "0", "--pick", ",".join(map(str, mine))], stdout=tx, stderr=subprocess.STDOUT, env=dict(os.environ, FINAL_READS=rd))))
    for j in jobs:
        j[2].wait()
    s = time.time() - t
    if lk:
        lk.close()
    if not all(whole(os.path.join(out, "%04d.png" % k)) for k in sel) or not all(os.path.exists(j[0]) for j in jobs):
        sys.exit("FAILED\n" + "\n".join(open(j[1].name).read()[-2500:] for j in jobs))
    new = set()
    for p in "\n".join(open(j[0]).read() for j in jobs).split("\n"):
        if p.endswith(".pyc"):
            try:
                p = importlib.util.source_from_cache(p)
            except ValueError:
                pass
        if (p.startswith(W + os.sep) or p.startswith(MODELS + os.sep)) and os.path.isfile(p) and not p.startswith(CLIP + os.sep):
            new.add(name(p))
    return s, new - reads


if A.still:
    i, k = map(int, A.still.split(":"))
    d = os.path.join(FINAL, "stills", time.strftime("%m%d_%H%M%S"))
    os.makedirs(d)
    json.dump(bake(i), open(os.path.join(d, "bake.json"), "w"))
    s, _ = draw(os.path.join(d, "bake.json"), d, RES, 16, [k])
    sys.exit(print("still ->", os.path.join(d, "%04d.png" % k), "%.0f s" % s))

ROOT = os.path.join(FINAL, RES)
KEPTF = os.path.join(FINAL, "kept_%s.json" % RES)
KEPT = json.load(open(KEPTF)) if os.path.exists(KEPTF) else {}
CODEF, SETF = code_files(), set_files()
shots = []
for i, b in enumerate(beats):
    f0, f1 = frames_of(SEG[i][1], SEG[i][2])
    B = bake(i)
    cuts = [f.get("cut", 0) for f in B["frames"][:f1 - f0]]
    ids = sorted(set(cuts))
    if len(ids) != len(b["shots"]):
        sys.exit("line %d: %d shots in the plan, %d in the bake" % (i + 1, len(b["shots"]), len(ids)))
    for c, s in zip(ids, b["shots"]):
        shots.append(Shot(i, c, s["name"], B, [k + 1 for k, x in enumerate(cuts) if x == c], f0))


def refresh():
    global CODEF, SETF
    CODEF, SETF = code_files(), set_files()
    for s in shots:
        s.dir = s.place()


refresh()
if A.keep:
    names = A.keep.split(",")
    if set(names) - {n for s in shots for n in (s.name, s.id)}:
        sys.exit("--keep: no such shot: %s" % (set(names) - {n for s in shots for n in (s.name, s.id)}))
    todo_ = []
    for s in shots:
        if (s.name in names or s.id in names) and s.missing():
            P = s.parts()
            fit = [(d, q) for d, q, n in s.older() if n == len(s.frames) and {k: v for k, v in q["parts"].items() if k != "code"} == {k: v for k, v in P.items() if k != "code"}]
            if not fit:
                sys.exit("--keep %s: refused. There is no finished shot that differs only in the drawing code (see --dry). Nothing was kept." % s.id)
            d, q = fit[0]
            ch = sorted(n for n in set(q["code_files"]) | set(CODEF) if q["code_files"].get(n) != CODEF.get(n))
            todo_.append((s, d, P, ch))
    for s, d, P, ch in todo_:
        KEPT[s.id] = dict(folder=os.path.basename(d), parts=P, changed=ch, because=A.because, when=time.strftime("%Y-%m-%d %H:%M"))
        (print if A.dry else log)("KEPT %s from older drawing code (%s), %d frames. Changed since: %s. Because: %s" % (s.id, os.path.basename(d), len(s.frames), ", ".join(ch), A.because))
    if not A.dry:                                        # --dry only shows what would be kept
        json.dump(KEPT, open(KEPTF, "w"), indent=1)
    refresh()


def state(s):
    m = len(s.missing())
    k = KEPT.get(s.id)
    if k and s.dir.endswith(k["folder"]) and k["parts"] == s.parts():
        return "KEPT from older drawing code (%s): %s" % (k["when"], k["because"])
    if not m:
        return "finished"
    why = "%d of %d frames to draw" % (m, len(s.frames))
    old = [o for o in s.older() if o[0] != s.dir and o[2]]
    if old and m == len(s.frames):
        q, P = old[0][1], s.parts()
        d = [n for n in P if q["parts"].get(n) != P[n]]
        why += ", because of a change in: " + ", ".join(d)
        if "code" in d:
            why += " (%s)" % ", ".join(sorted(n for n in set(q["code_files"]) | set(CODEF) if q["code_files"].get(n) != CODEF.get(n)))
    return why


def table():
    return "\n".join("%s  film frames %d-%d  %2d samples  %s" % (s.id, s.f0 + s.frames[0], s.f0 + s.frames[-1], s.samples, state(s)) for s in shots)


print(table(), flush=True)
if A.clean:
    used = {s.dir for s in shots}
    for d in glob.glob(os.path.join(ROOT, "*", "*")):
        if d not in used:
            shutil.rmtree(d)
            log("deleted, not used by this film: %s" % os.path.relpath(d, FINAL))
pick = {}
for x in (A.only or "").split(","):
    if x:
        n, _, k = x.partition(":")
        pick[n] = int(k or 9999)


def left():
    """what is to be drawn, FIRST first -> [(shot, frame)]"""
    o = sorted(shots, key=lambda s: (s.name not in FIRST, s.i, s.frames[0]))
    return [(s, k) for s in o for k in s.missing() if not pick or k in s.frames[:pick.get(s.id, pick.get(s.name, 0))]]


def join(out, part=None):
    """-> the running join of the whole film, or of film frames part = (first, last), from 1"""
    d = os.environ.get("JOIN_DIR", "/dev/shm/film4_final") + ("_first" if part else "")
    os.makedirs(d, exist_ok=True)
    fr = {s.f0 + k: s.png(k) for s in shots for k in s.frames if not part or part[0] <= s.f0 + k <= part[1]}
    json.dump(fr, open(os.path.join(d, "frames.json"), "w"))
    env = dict(os.environ, FRAMES=os.path.join(d, "frames.json"), WORDS=WORDS, JOIN_DIR=d)
    with open(out + ".shots.txt", "w", encoding="utf8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M") + "  " + RES + "\n" + "\n".join("%s  %s" % (os.path.relpath(s.dir, FINAL), state(s)) for s in shots if not part or part[0] <= s.f0 + s.frames[0] <= part[1]) + "\n")
    return subprocess.Popen([sys.executable, os.path.join(HERE, "join.py"), MIX, out], env=env)


def changed():
    """the files that are not what they were at the start"""
    now = source()
    a = [n for n in now if now[n] != SOURCE.get(n)] + [n for n, h in code_files().items() if CODEF.get(n) != h] + [n for n, h in set_files().items() if SETF.get(n) != h]
    return a + [s.id + ": a model" for s in shots if s.place() != s.dir and not a]


todo = left()
print("%s  %d frames in the film, to draw now: %d with 8 samples, %d with 16" % (RES, sum(len(s.frames) for s in shots), sum(s.samples == 8 for s, _ in todo), sum(s.samples == 16 for s, _ in todo)), flush=True)
if A.dry:
    sys.exit()
if A.out:
    A.out = os.path.abspath(A.out)
early = None
size = eval(RES.replace("x", "*")) / (720 * 1280)
low = {8: 25 * size / AT_ONCE, 16: 50 * size / AT_ONCE}
cost = dict(low)                                         # seconds a frame; grows with slow frames, never under what a wide shot took: the next shot may be a slow one


def first_clip():
    global early
    f = [s for s in shots if s.name in FIRST]
    if A.out and early is None and not pick and not any(s.missing() for s in f):
        out = os.path.splitext(A.out)[0] + "_first.mp4"
        log("%s are finished: joining %s, the rest goes on" % (" and ".join(FIRST), out))
        early = join(out, (min(s.f0 + s.frames[0] for s in f), max(s.f0 + s.frames[-1] for s in f)))


while todo:
    first_clip()
    st = os.statvfs(W)
    if st.f_bavail * st.f_frsize < 1.6e9:
        sys.exit("STOP: less than 1.6 GB of disk left")
    ch = changed()
    if ch:
        log("STOP: changed during the run: %s. Start again: shots that do not use it stay." % ", ".join(ch))
        sys.exit(3)
    s = todo[0][0]
    part = [k for q, k in todo if q is s][:max(1, int((LOCKED - SETUP) / cost[s.samples]))]
    os.makedirs(s.dir, exist_ok=True)
    bk = os.path.join(s.dir, "bake.json")
    json.dump(s.B, open(bk, "w"))
    json.dump(dict(parts=s.parts(), code_files=CODEF, set_files=SETF), open(os.path.join(s.dir, "parts.json"), "w"))
    sec, new = draw(bk, s.dir, RES, s.samples, part)
    ch = changed()
    if ch or new:                                        # these frames do not belong to the fingerprint of their folder
        for k in part:
            os.remove(s.png(k))
    if ch:
        log("STOP: changed while %s was drawn: %s. Its last %d frames are deleted. Start again: shots that do not use it stay." % (s.id, ", ".join(ch), len(part)))
        sys.exit(3)
    if new:
        reads |= new
        json.dump(sorted(reads), open(READS, "w"), indent=1)
        log("the drawing opened %d files that were not in the fingerprint yet: added, %d frames are drawn again" % (len(new), len(part)))
        refresh()
        was, todo = len(todo), left()
        if len(todo) > was + 60:                         # finished shots never opened this file: keep them, do not draw the film again
            sys.exit("STOP: %d finished frames would be drawn again because of new files: %s. Look, then keep the shots that did not open them." % (len(todo) - was, ", ".join(sorted(new))))
        continue
    c = max(10.0, sec - SETUP) / len(part)
    cost[s.samples] = max(low[s.samples], c, 0.5 * (cost[s.samples] + c))
    todo = todo[len(part):]
    print("%s %s frames %d-%d  %d samples  %.1f s per frame, %.0f s in the lock   %d to go   disk %.2f GB" % (time.strftime("%H:%M"), s.id, part[0], part[-1], s.samples, c, sec, len(todo), st.f_bavail * st.f_frsize / 1e9), flush=True)
    time.sleep(float(os.environ.get("TURN", "8")))                                        # somebody else's turn
first_clip()
bad = early.wait() if early else 0
if A.out and not pick:
    print(table(), flush=True)
    bad = join(A.out).wait() or bad
    log("film joined: %s" % A.out if not bad else "the join FAILED")
sys.exit(1 if bad else 0)
