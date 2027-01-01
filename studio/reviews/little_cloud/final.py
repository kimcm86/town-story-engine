"""The final of film 5 "Pipo's Tiny Puff" in one command: draws what is missing, then joins picture, captions and sound.

    python3 studio/reviews/little_cloud/final.py --start        (detached; the log is bounce/clips/little_cloud/final/log.txt)

720x1280, 24 fps, 16 samples, KIDS_SLIM_SHADOW=pipo:0.05 (no dotted lines over Pipo's lids). Two Blenders at once in one hold of asset_blender.lock,
about LOCKED seconds (12 minutes), then a short pause for others. It goes on where it stopped when it is started again; `--stop` ends it cleanly.
If this script dies, its Blenders die with it, and whole pictures stay. The result is final/film5_final.mp4; the preview (out.mp4, segs/) is never touched.

Which finished pictures stay valid. Every shot has its own folder final/<size>/<shot>/<key>/. The key is its motion (the whole bake), size, samples and slim shadow.
Beside the pictures lies files.json: the files THIS shot's own drawings opened (code, models, textures; Blender reports them) with their hashes.
A shot is good while its own files are unchanged. A file that only a later shot opens is written into that shot's list and touches no other shot.
At the start: if more than MUCH finished pictures no longer fit, it says why and stops. Then either
    --keep S02,S05 --because "only the rainbow's code changed"      these shots stay (written into the log), or
    --redraw                                                       they are drawn anew.
A file that changes while it runs stops the run; the pictures drawn meanwhile with that file are deleted, nothing else.

    --dry             state of every shot, nothing is drawn
    --only S24:3,S19,S15:16+38   only these shots (:3 = their first 3 pictures, :16+38 = these two), no join; they are final pictures and stay
    --join-test F     joins the preview's pictures (segs/) with today's captions and sound into F: proves the last step, no Blender"""
import argparse
import ctypes
import fcntl
import glob
import hashlib
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOTION = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes", "render")]
sys.path[:0] = MOTION + [W]
sys.dont_write_bytecode = True
import plan_story  # noqa: E402
import settings  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "little_cloud")
FINAL = os.path.join(CLIP, "final")
RES, SAMPLES, SLIM = "720x1280", 16, "pipo:0.05"
FIRST = ("S22", "S08")                                   # changed after the preview: seen first
LOCK = os.environ.get("BLENDER_LOCK", "/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock")
LOCKED = int(os.environ.get("LOCKED", "720"))            # seconds a turn may hold the lock
AT_ONCE = 2                                              # never more: three are slower, four fill the memory
SETUP = 60                                               # seconds Blender needs before its first picture
MUCH = 60
DISK = 1.5e9                                             # stops below this much free disk
JOIN = os.environ.get("JOIN_DIR", "/dev/shm/film5_final")      # the graded copies (about 1.4 GB) stay off the disk
RENDER = os.path.join(W, "bounce", "render", "blender_render.py")
MODELS = os.path.join(W, "assets", "avatars_film5")
os.environ.update(KIDS_AVATARS=MODELS, KIDS_SLIM_SHADOW=SLIM)

ap = argparse.ArgumentParser()
for f in ("--start", "--stop", "--dry", "--redraw"):
    ap.add_argument(f, action="store_true")
for f in ("--only", "--keep", "--because", "--join-test"):
    ap.add_argument(f)
A = ap.parse_args()
if bool(A.keep) != bool(A.because):
    sys.exit("--keep and --because go together")
os.makedirs(FINAL, exist_ok=True)
RUNNING, LOG = os.path.join(FINAL, "running"), os.path.join(FINAL, "log.txt")


def log(s):
    print(s, flush=True)
    with open(LOG, "a", encoding="utf8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + s + "\n")


if A.stop:
    with open(RUNNING, "a+") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            sys.exit("final.py is not running")
        except OSError:
            f.seek(0)
            os.kill(int(f.read()), signal.SIGTERM)
            sys.exit(print("told to stop"))
if A.start:                                              # the same command again, in a session of its own
    p = subprocess.Popen([sys.executable, os.path.abspath(__file__)] + [x for x in sys.argv[1:] if x != "--start"], stdin=subprocess.DEVNULL,
                         stdout=open(os.path.join(FINAL, "stdout.txt"), "w"), stderr=subprocess.STDOUT, start_new_session=True, cwd=W)
    time.sleep(3)
    sys.exit("started, process %d; log: %s" % (p.pid, LOG) if p.poll() is None else "ended at once: " + open(os.path.join(FINAL, "stdout.txt")).read()[-3000:])
one = open(RUNNING, "a+")
if not A.dry:
    try:
        fcntl.flock(one, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("final.py is running already")
    one.truncate(0)
    one.write(str(os.getpid()))
    one.flush()

# ------------------------------------------------------------------ files and their hashes
_h = {}                                                  # path -> (time and size, hash)


def sha(p):
    if not os.path.isfile(p):
        return "none"
    st = os.stat(p)
    k = (st.st_mtime_ns, st.st_size)
    if p not in _h or _h[p][0] != k:
        with open(p, "rb") as f:
            _h[p] = (k, hashlib.sha256(f.read()).hexdigest()[:16])
    return _h[p][1]


def short(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12]


def load(p, other=None):
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else other


def save(p, o):
    json.dump(o, open(p + ".new", "w", encoding="utf8"), indent=1)
    os.replace(p + ".new", p)


def whole(p):
    """a picture that was cut off when a run was stopped does not count"""
    if not os.path.exists(p) or os.path.getsize(p) < 200:
        return False
    with open(p, "rb") as f:
        f.seek(-12, 2)
        return f.read()[4:8] == b"IEND"


# Blender reports before every picture is written which files it has opened so far: also what its own C code reads (pictures, model files, fonts)
HOOK = """
import sys, os, bpy
def _setup():
    seen, out = set(), os.environ["FINAL_READS"]
    def hook(e, a):
        if e == "open" and isinstance(a[0], (str, bytes)) and (a[1] is None or "r" in str(a[1])):
            seen.add(os.path.abspath(os.fsdecode(a[0])))
    sys.addaudithook(hook)
    def tell(*_a):
        for m in list(sys.modules.values()):
            f = getattr(m, "__file__", None)
            if f:
                seen.add(os.path.abspath(f))
        for c in (bpy.data.images, bpy.data.libraries, bpy.data.fonts, bpy.data.sounds):
            for x in c:
                if x.filepath and x.filepath != "<builtin>":
                    seen.add(os.path.abspath(bpy.path.abspath(x.filepath)))
        with open(out + ".new", "w") as f:
            f.write("\\n".join(sorted(seen)))
        os.replace(out + ".new", out)
    bpy.app.handlers.render_post.append(bpy.app.handlers.persistent(tell))
_setup()
"""

# ------------------------------------------------------------------ the shots
FPS, SEG, frames_of, build = plan_story.load(CLIP)
exe = settings.blender_exe()
BLENDER = [exe, sha(os.path.realpath(shutil.which(exe) or exe))]
SOURCES = [os.path.join(CLIP, n) for n in ("plan.json", "captions.json", "timings.json", "lips.json", "sfx_extra.json", "audio/vo.wav")] + [q for d in MOTION[:4] for q in glob.glob(d + "/*.py")]
source = lambda: {os.path.relpath(p, W): sha(p) for p in SOURCES}      # noqa: E731
SOURCE = source()


class Shot:
    def __init__(self, i):
        self.i, self.id = i, "S%02d" % (i + 1)
        self.B = json.loads(json.dumps(build(i).bake(FPS), default=float))
        self.f0, f1 = frames_of(SEG[i][1], SEG[i][2])
        self.frames = list(range(1, f1 - self.f0 + 1))
        self.key = short([self.B, RES, SAMPLES, SLIM, BLENDER])
        self.home = os.path.join(FINAL, RES, self.id)
        self.find()

    def find(self):
        """its folder: one with this key whose files are all as they were; else a new one"""
        self.old, n = None, 0
        for d in sorted(glob.glob(os.path.join(self.home, self.key + "*")), key=os.path.getmtime, reverse=True):
            self.dir = d
            self.absorb()
            if not self.changed():
                return
            self.old, n = self.old or d, n + 1
        self.dir = os.path.join(self.home, self.key + ("_%d" % (n + 1) if n else ""))

    def png(self, k):
        return os.path.join(self.dir, "%04d.png" % k)

    def missing(self):
        return [k for k in self.frames if not whole(self.png(k))]

    def files(self):
        return load(os.path.join(self.dir, "files.json"), {})

    def changed(self):
        return sorted(n for n, h in self.files().items() if sha(os.path.join(W, n)) != h)

    def absorb(self):
        """adds what the last turn's drawings opened to files.json. Pictures of that turn that cannot be vouched for are deleted -> the files that changed under it"""
        tp = os.path.join(self.dir, "turn.json")
        turn = load(tp)
        if not turn or A.dry:                            # --dry may be asked while a run is drawing: it touches nothing
            return []
        known, bad = self.files(), []
        for n, mine in enumerate(turn["parts"]):
            rd = os.path.join(self.dir, "opened%d.txt" % n)
            got = set(open(rd).read().split("\n")) if os.path.exists(rd) else set()
            ours = set()
            for p in got:
                if p.endswith(".pyc"):
                    try:
                        p = importlib.util.source_from_cache(p)
                    except ValueError:
                        pass
                if p.startswith(W + os.sep) and not p.startswith(CLIP + os.sep) and os.path.isfile(p):
                    ours.add(p)
            late = [p for p in ours if os.path.getmtime(p) > turn["t0"] or known.get(os.path.relpath(p, W), sha(p)) != sha(p)]
            bad += late
            if late or not got:
                for k in mine:
                    if os.path.exists(self.png(k)):
                        os.remove(self.png(k))
            else:
                known.update({os.path.relpath(p, W): sha(p) for p in ours})
            if os.path.exists(rd):
                os.remove(rd)
        if known:
            save(os.path.join(self.dir, "files.json"), dict(sorted(known.items())))
        os.remove(tp)
        return sorted({os.path.relpath(p, W) for p in bad})

    def state(self):
        m = len(self.missing())
        if not m:
            return "finished"
        why = "%d of %d to draw" % (m, len(self.frames))
        if self.lost():
            why += "; %d finished ones no longer fit: %s" % (self.lost(), self.why())
        return why

    def others(self):
        return [d for d in glob.glob(os.path.join(self.home, "*")) if d != self.dir and any(whole(p) for p in glob.glob(d + "/*.png"))]

    def lost(self):
        """finished pictures lying in older folders that this film can no longer use"""
        return max([0] + [sum(whole(os.path.join(d, "%04d.png" % k)) for k in self.missing()) for d in self.others()])

    def why(self):
        if self.old:
            f = load(os.path.join(self.old, "files.json"), {})
            return "changed " + ", ".join(sorted(n for n, h in f.items() if sha(os.path.join(W, n)) != h))
        return "its motion, size, samples or Blender changed"


shots = [Shot(i) for i in range(len(SEG))]
if A.keep:
    for n in A.keep.split(","):
        s = next((s for s in shots if s.id == n), None) or sys.exit("no shot " + n)
        if not s.old:
            sys.exit("--keep %s refused: only a change of files can be kept, not another motion, size or samples" % n)
        f = load(os.path.join(s.old, "files.json"))
        ch = [x for x in f if sha(os.path.join(W, x)) != f[x]]
        if A.dry:
            print("would keep", n, "although changed:", ch)
            continue
        save(os.path.join(s.old, "files.json"), {x: sha(os.path.join(W, x)) for x in f})
        s.find()
        log("KEPT %s although changed: %s. Because: %s" % (n, ", ".join(ch), A.because))
pick = {}
for x in (A.only or "").split(","):
    n, _, k = x.partition(":")
    if n:
        pick[n] = set(map(int, k.split("+"))) if "+" in k else set(range(1, int(k or 9999) + 1))


def left():
    first = list(pick) or FIRST
    o = sorted(shots, key=lambda s: (first.index(s.id) if s.id in first else 99, s.i))
    return [(s, k) for s in o for k in s.missing() if not pick or k in pick.get(s.id, ())]


# ------------------------------------------------------------------ drawing
jobs = []


def child():
    os.nice(5)
    ctypes.CDLL("libc.so.6").prctl(1, signal.SIGKILL)            # the Blenders die with this script, even when it is killed


def end(sig, _f):
    for j in jobs:
        if j.poll() is None:
            j.kill()
    log("STOPPED by a signal; whole pictures stay, start it again to go on")
    os._exit(4)


for sg in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
    signal.signal(sg, end)


def draw(s, part):
    """one turn of the lock -> seconds"""
    global jobs
    os.makedirs(s.dir, exist_ok=True)
    save(os.path.join(s.dir, "bake.json"), s.B)
    with open(LOCK, "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        t = time.time()
        parts = [p for p in (part[j::AT_ONCE] for j in range(AT_ONCE)) if p]
        save(os.path.join(s.dir, "turn.json"), dict(t0=t, parts=parts))
        jobs = [subprocess.Popen([exe, "-b", "--python-expr", HOOK, "--python", RENDER, "--", os.path.join(s.dir, "bake.json"), s.dir, "--res", RES, "--samples", str(SAMPLES),
                                  "--blur", "0", "--dof", "0", "--quality", "preview", "--pick", ",".join(map(str, p))], preexec_fn=child, stdin=subprocess.DEVNULL,
                                 stdout=open(os.path.join(FINAL, "blender%d.txt" % n), "w"), stderr=subprocess.STDOUT,
                                 env=dict(os.environ, FINAL_READS=os.path.join(s.dir, "opened%d.txt" % n), OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")) for n, p in enumerate(parts)]
        for j in jobs:
            try:
                j.wait(LOCKED * 3)
            except subprocess.TimeoutExpired:                    # hangs: whole pictures stay
                j.kill()
                j.wait()
        return time.time() - t


# ------------------------------------------------------------------ the last step
def join(png, out):
    """story_render.py --only-post in a clip folder of its own, so that the preview stays as it is; png(shot, k) = the picture"""
    shutil.rmtree(JOIN, ignore_errors=True)
    os.makedirs(JOIN + "/audio")
    for n in ("plan.json", "captions.json", "timings.json", "lips.json", "voice_lines.json", "sfx_extra.json"):
        shutil.copy(os.path.join(CLIP, n), JOIN)
    for p in [os.path.join(CLIP, "audio", "vo.wav")] + glob.glob(os.path.join(CLIP, "audio", "music.*")):
        shutil.copy(p, JOIN + "/audio")
    with open(JOIN + "/story.py", "w") as f:
        f.write("import sys\nsys.path.insert(0, %r)\nimport plan_story\nFPS, SEGMENTS, frames_of, build = plan_story.load(%r)\n" % (MOTION[3], JOIN))
    for s in shots:
        d = "%s/segs/%d/frames" % (JOIN, s.i)
        os.makedirs(d)
        save(os.path.dirname(d) + "/bake.json", s.B)
        for k in s.frames:
            os.symlink(os.path.abspath(png(s, k)), "%s/%04d.png" % (d, k))
    r = subprocess.run([sys.executable, os.path.join(W, "bounce", "tools", "story_render.py"), JOIN, "--only-post", "--music-db", "15"], env=dict(os.environ, SFX_PHONE="1"), capture_output=True, text=True)
    if r.returncode:
        log("the join FAILED: " + (r.stdout + r.stderr)[-2500:])
        return 1
    a, b = JOIN + "/audio/final_audio.wav", os.path.join(FINAL, "preview_audio.wav")
    log("sound: " + ("the same as in the preview, sample for sample" if sha(a) == sha(b) else "DIFFERENT from the preview's (%s): look before anybody sees the film" % b))
    shutil.copy(JOIN + "/out.mp4", out + ".new")
    os.replace(out + ".new", out)
    shutil.rmtree(JOIN, ignore_errors=True)
    log("film joined: %s" % out)
    return 0


if A.join_test:
    sys.exit(join(lambda s, k: os.path.join(CLIP, "segs", str(s.i), "frames", "%04d.png" % k), os.path.abspath(A.join_test)))

for s in shots:
    print("%s  film pictures %4d-%4d  %s" % (s.id, s.f0 + 1, s.f0 + len(s.frames), s.state()), flush=True)
todo, total = left(), sum(len(s.frames) for s in shots)
lost = sum(s.lost() for s in shots if not pick or s.id in pick)
(print if A.dry else log)("%d pictures in the film, %d to draw now" % (total, len(todo)))
if A.dry:
    sys.exit()
if lost > MUCH and not A.redraw:
    log("STOP: %d finished pictures would be drawn again. Look at the list (--dry), then --keep SHOTS --because WHY, or --redraw." % lost)
    sys.exit(3)
cost, used, drawn, idle = 45.0, 0.0, 0, 0                # seconds a picture
while todo:
    if shutil.disk_usage(W).free < DISK:
        log("STOP: less than %.1f GB of disk left; everything drawn is kept" % (DISK / 1e9))
        sys.exit(3)
    now = source()
    ch = [n for n in now if now[n] != SOURCE[n]] + sorted({n for s in shots for n in s.changed()})
    if ch:
        log("STOP: changed during the run: %s. Start again: shots that do not use it stay." % ", ".join(ch))
        sys.exit(3)
    s = todo[0][0]
    part = [k for q, k in todo if q is s][:max(2, int((LOCKED - SETUP) / cost))]
    sec = draw(s, part)
    ch = s.absorb()
    if ch:
        log("STOP: changed while %s was drawn: %s. The pictures of this turn are deleted." % (s.id, ", ".join(ch)))
        sys.exit(3)
    was, todo = len(todo), left()
    n = was - len(todo)
    idle = idle + 1 if not n else 0
    if n < len(part):
        log("%s: only %d of %d pictures came out; end of Blender's log: %s" % (s.id, n, len(part), " | ".join(open(os.path.join(FINAL, "blender0.txt"), errors="replace").read().strip().split("\n")[-4:])[-600:]))
    if idle == 2:
        log("STOP: %s gets no further. Blender dead within 20 s without a message: move ~/.cache/mesa_shader_cache aside, start again" % s.id)
        sys.exit(1)
    if n:
        used, drawn = used + sec, drawn + n
        cost = max(15.0, max(5.0, sec - SETUP) / n)
        rate = used / drawn
        log("%s  %d drawn, %.1f s each (all so far %.1f)   done %d of %d   left %d, about %.1f h, end about %s   disk %.2f GB" % (
            s.id, n, sec / n, rate, total - sum(len(q.missing()) for q in shots), total, len(todo), len(todo) * rate / 3600, time.strftime("%d %b %H:%M", time.localtime(time.time() + len(todo) * rate)), shutil.disk_usage(W).free / 1e9))
    time.sleep(8)                                        # somebody else's turn
if not pick:
    sys.exit(join(lambda s, k: s.png(k), os.path.join(FINAL, "film5_final.mp4")))
