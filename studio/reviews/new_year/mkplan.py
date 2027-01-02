"""New Year special "The Big New Year Hug!": writes bounce/clips/new_year/plan.json and picture_events.tsv, and checks the layout in numbers.
    python3 studio/reviews/new_year/mkplan.py [--check]                 --check bakes every shot without Blender: hands, feet, jumps of the body
    python3 studio/reviews/new_year/mkplan.py --voices <clip folder>    THE SWAP: takes timings.json, lips.json, voice_lines.json, script.txt and audio/ from there
One beat = one shot, numbered as in studio/storyboards/new_year/shots.md; words = the end of dialogue.md. Every cut and every move hangs on a spoken
word: w(line, "word") = the second it begins, e(line, "word") where it ends, s.w / s.e = the same in seconds of the shot. Until the voices lie in the
clip folder the words have estimated times ("provisional": true).

Places are studs of the set new_year_square (+x = LEFT of the picture, y toward the camera at az 0; the clock stands at 0, 0). When a friend faces us his
LEFT arm is on screen RIGHT: HANDS(who, (t, (left, right))). Faces: a list [(second, face)] for everybody (studio/know-how/faces.md).
Everybody who stands is "planted" (bounce/moves/nyplay.py): his feet do not slide. BODY = {who: dict(feet=, hips=, jumps=, yaw=)} adds steps and jumps."""
import json
import math
import os
import re
import shutil
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves", "camera", "tools")]
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_newyear"))
import newyear as N  # noqa: E402
import newyear_layout as L  # noqa: E402
import nyplay  # noqa: E402
import anim  # noqa: E402

CLIP = os.environ.get("NY_CLIP") or os.path.join(W, "bounce", "clips", "new_year")
FPS, PRE = 24, 0.05
ALL = L.ALL
LINES = [(1, "all", "Three!"), (2, "all", "Two!"), (3, "all", "Whoaaa?"), (4, "pado", "Huh? The clock stopped!"), (5, "miso", "Will New Year still come?"),
         (6, "wobi", "Don't worry! I'll pull it! Oof! It's stuck!"), (7, "bomi", "Let's try together! Ready? Push!"), (8, "moko", "Hmm... maybe it wants to dance!"),
         (9, "somi", "Wait... look! It's frozen!"), (10, "tavi", "Poor clock, you're cold! Hey! It's melting!"), (11, "somi", "It likes hugs! Let's all hug it! We can make New Year come!"),
         (12, "tali", "I'll get the top!"), (13, "mellow", "Hm? It's moving!"), (14, "all", "One!"), (15, "all", "Happy New Year!")]
# estimated times until the voices are there: line -> [(word, second)] where a part of the line begins; between them 0.33 s a word at most
BEGIN = {1: [(0, 0.0)], 2: [(0, 0.95)], 3: [(0, 1.80)], 4: [(0, 3.70), (1, 4.25)], 5: [(0, 5.75)], 6: [(0, 7.45), (2, 8.35), (5, 10.05), (6, 11.05)], 7: [(0, 13.25), (3, 14.55), (4, 15.35)],
         8: [(0, 18.05), (1, 18.65)], 9: [(0, 23.55), (1, 24.30), (2, 25.0)], 10: [(0, 26.55), (2, 27.25), (4, 29.55), (5, 30.15)], 11: [(0, 31.35), (3, 32.45), (7, 33.95)],
         12: [(0, 38.45)], 13: [(0, 42.85), (1, 43.45)], 14: [(0, 45.05)], 15: [(0, 47.65)]}
LENGTH = 54.3
bare = lambda q: re.sub(r"[^a-z0-9']", "", q.lower())      # noqa: E731


def provisional():
    words, times = [], []
    for n, _, text in LINES:
        ws, marks = text.split(), BEGIN[n] + [(None, None)]
        for (k, t), (k2, t2) in zip(marks, marks[1:]):
            m = (k2 if k2 is not None else len(ws)) - k
            step = min(0.33, (t2 - t - 0.08) / m) if t2 else 0.33
            for q in range(m):
                words.append(ws[k + q])
                times.append([round(t + q * step, 3), round(t + (q + 1) * step - 0.03, 3)])
        if n == 3:
            times[-1][1] = 3.0
    return dict(provisional=True, about="estimated times, no voice yet (studio/reviews/new_year/mkplan.py)", words=words, times=times, duration=LENGTH)


os.makedirs(CLIP, exist_ok=True)
if "--voices" in sys.argv:
    src = os.path.abspath(sys.argv[sys.argv.index("--voices") + 1])
    for f in ("timings.json", "lips.json", "voice_lines.json", "script.txt", "captions.json", "audio"):
        p, q = os.path.join(src, f), os.path.join(CLIP, f)
        if os.path.isdir(p):
            shutil.copytree(p, q, dirs_exist_ok=True)
        elif os.path.exists(p):
            shutil.copy(p, q)
        elif f in ("timings.json", "lips.json", "audio"):
            sys.exit("no %s in %s: nothing swapped" % (f, src))
_p = os.path.join(CLIP, "timings.json")
TM = json.load(open(_p, encoding="utf8")) if os.path.exists(_p) else {"provisional": True}
if TM.get("provisional"):
    TM = provisional()
    json.dump(TM, open(_p, "w"), indent=0)
WORDS, TIMES = TM["words"], TM["times"]
W0, _k = {}, 0                                                   # line -> (number of its first word in timings.json, [its words])
for _n, _, _t in LINES:
    ws_ = []
    for q in (bare(v) for v in _t.split()):
        while _k < len(WORDS) and not bare(WORDS[_k]):           # a "..." that counts as a word of its own belongs to the line, nobody hangs on it
            if ws_:
                ws_.append("")
            else:
                raise SystemExit("line %d begins with %r" % (_n, WORDS[_k]))
            _k += 1
        assert _k < len(WORDS) and bare(WORDS[_k]) == q, "line %d: %r is spoken, the plan waits for %r (new words? change LINES)" % (_n, WORDS[_k:_k + 1], q)
        ws_.append(q)
        _k += 1
    W0[_n] = (_k - len(ws_), ws_)
assert _k == len(WORDS), "more words in timings.json than in LINES: %r" % WORDS[_k:]


def _no(n, k):
    ws = W0[n][1]
    return W0[n][0] + (ws.index(bare(k)) if isinstance(k, str) else k if k >= 0 else len(ws) + k)


w = lambda n, k=0: TIMES[_no(n, k)][0]                        # noqa: E731
e = lambda n, k=-1: TIMES[_no(n, k)][1]                       # noqa: E731
END = TM["duration"]
# the cuts: each one holds on to a word; silent shots share the room between two lines
_a, _b = e(8), w(9)
_d = e(11)
_g = e(12)
CUT = {1: 0.0, 2: w(3) + 0.72, 3: w(4) - 0.08, 4: w(5) - 0.14, 5: max(w(6, "pull") + 0.10, min(e(6, "it") + 0.14, w(6, "oof") - 1.10)), 6: w(6, "stuck") - 0.50, 7: w(7) - 0.20, 8: e(7) + 0.14, 9: w(8) - 0.14, 10: _a + 0.10, 11: _b - 0.24, 12: w(9, "frozen") - 0.34,
       13: w(10) - 0.42, 14: e(10, "cold") + 0.20, 15: w(11) - 0.18, 16: w(11, "we") - 0.14, 17: _d - 0.20, 18: w(12) - 0.12, 19: max(_g + 1.05, w(13) - 2.15), 20: w(13) - 0.50, 21: w(14) - 0.60, 22: w(15) - 0.14, 23: END}
CUT = {n: round(round(t * FPS) / FPS, 4) for n, t in CUT.items()}
LEAST = {2: 0.8, 5: 1.0, 8: 1.4, 10: 2.6, 13: 1.2, 14: 1.8, 17: 2.0, 18: 2.0, 19: 0.9, 20: 1.8, 21: 2.2, 22: 6.0}
for _q in range(1, 23):
    _len = CUT[_q + 1] - CUT[_q]
    assert _len > 0.45, "shot %d is only %.2f s long" % (_q, _len)
    if _len < LEAST.get(_q, 0.9):
        print("SHORT: shot %d has %.2f s, its acting needs %.1f" % (_q, _len, LEAST.get(_q, 0.9)))
beats, EVENTS, CHECK, WISH = [], [], {}, {}


class Shot:
    def __init__(self, n):
        self.n, self.t0, self.len = n, CUT[n], CUT[n + 1] - CUT[n]
        self.w = lambda ln, k=0: round(w(ln, k) - self.t0, 3)
        self.e = lambda ln, k=-1: round(e(ln, k) - self.t0, 3)

    def ev(self, t, what, sound):
        """a picture event that wants a sound: t in seconds of the shot"""
        EVENTS.append((round(self.t0 + t, 3), self.n, what, sound))


# ------------------------------------------------------------------ small words for moves (as in films 6 and 7)
def LOOK(who, target, at=0.0, until=9.0, **k):
    if isinstance(target, tuple):
        target = [round(v, 3) for v in target]
    if target != "camera" and "only" not in k:                    # a third of the way with the head, the rest with the eyes: the face stays open to us
        k = dict(dict(head=0.34, body=0.06), **k)
    return dict({"who": who, "do": "look_at", "target": target, "at": round(max(0.0, at), 3), "until": round(until, 3)}, **k)


def EYES(who, right, up, at=0.0, until=9.0):
    return LOOK(who, {"right": right, "up": up}, at, until, only="eyes")


def MOVE(who, **ch):
    """extra motion on the first pose: channel (head_nod ...) = [[t, value], ...]"""
    out = {}
    for c, ks in ch.items():
        got = []
        for t, v in ks:
            t = round(t + PRE, 4) if t > 0 else 0
            while len(got) > 1 and t < got[-1][0]:
                print("  tight: %s %s at %.2f s" % (who, c, t))
                got.pop()
            if not got or t > got[-1][0]:
                got.append([t, round(v, 4)])
        out[c.replace("_", ".")] = got
    return {"who": who, "do": "curve", "at": -PRE, "ch": out}


# one arm: (swing forward, raise outward, twist inward, elbow), looked at on the friends of films 6 and 7; hands beside or under the face, never on it
ARMS = dict(rest=(4, 10, 0, 14), chin=(62, 0, 30, 75), cheeks=(68, 6, 0, 76), shrug=(30, 42, -40, 70), think=(70, 0, 25, 95), hold=(25, 0, 40, 60), me=(50, 0, 34, 100), belly=(40, 0, 40, 60),
            shy=(30, 0, 45, 45), open=(45, 45, 0, 15), give=(58, 8, 0, 18), up=(8, 84, 0, 6), droop=(8, 0, 20, 4), run=(20, 14, 0, 50), fists=(46, 6, 18, 92), wide=(12, 50, 0, 10), point=(20, 56, 0, 4), stop=(64, 22, -8, 34),
            clock=(8, 55, 0, 10), tummy=(40, 0, 40, 60), wave=(16, 52, -6, 26), heart=(66, 4, 34, 62), flap=(0, 66, 0, 4), flapd=(4, 16, 0, 8), clap=(64, 10, 12, 30), clapo=(60, 34, 0, 20), tovw=(78, 4, 0, 6))


def HANDS(who, *keys):
    """(second, pose[, seconds it takes]); pose = a name of ARMS or (left, right). Starts a little the other way, goes a little too far and settles"""
    both = lambda q: [ARMS[v] if isinstance(v, str) else v for v in ((q, q) if isinstance(q, str) else q)]      # noqa: E731
    part = ("swing", "raise", "twist", "elbow")
    now = both(keys[0][1])
    ch = {"%s_%s" % (a, c): [[0, now[i][k]]] for i, a in enumerate(("larm", "rarm")) for k, c in enumerate(part)}
    for t, pose, *d in keys[1:]:
        d, new = d[0] if d else 0.28, both(pose)
        for i, a in enumerate(("larm", "rarm")):
            for k, c in enumerate(part):
                u, v, ks = now[i][k], new[i][k], ch["%s_%s" % (a, c)]
                while len(ks) > 1 and ks[-1][0] > t - 0.11:
                    ks.pop()
                ks += [[max(0.02, t - 0.09), u], [max(0.04, t), u - 0.05 * (v - u)], [t + d, v + 0.07 * (v - u)], [t + d + 0.16, v]]
        now = new
    return MOVE(who, **ch)


def NOD(who, t, v=8.0, rest=0.0):
    """one clear nod on a stressed word"""
    return MOVE(who, head_nod=[[0, rest], [max(0.02, t - 0.10), rest - 0.3 * v], [t + 0.08, rest + v], [t + 0.30, rest]])


def HOP(who, t, h=0.05):
    """a little lift of the whole body: joy"""
    return MOVE(who, root_squash=[[0, 0], [max(0.02, t - 0.10), h], [t + 0.06, -h], [t + 0.24, 0]])


def RUN(who, way, at=0.0, pace=1.0, moving=True, through=True, verb="run"):
    out = [dict({"who": who, "do": verb, "to": [round(x, 3), round(y, 3)], "at": round(at, 3), "pace": pace}) for x, y in way]
    if moving:
        out[0]["from"] = "moving"
    if through:
        out[-1]["through"] = True
    return out


def TOUCH(who, l=None, r=None, at=0.0, until=9.0, on=None, **k):
    """hands that lie on a place of the world: a point, or [(t, point), ...]"""
    way = lambda q: None if q is None else [[round(t, 3), *(round(v, 3) for v in p)] for t, p in (q if isinstance(q, list) else [(0.0, q)])]      # noqa: E731
    return dict({"who": who, "do": "reach_for", "at": round(at, 3), "until": round(until, 3), "l": way(l), "r": way(r), "on": at <= 0.0 if on is None else on}, **k)


def ON(deg, z, off=0.0):
    """a flat hand on the clock's body: degrees round it (0 = front, + = right of the picture), height; off = away from the wood"""
    a, r = math.radians(deg), N.body_r(z) + 0.24 + off
    return -math.sin(a) * r, math.cos(a) * r, z


def RIM(deg, y=0.45, off=0.0):
    """a hand on the round edge of the dial: degrees clockwise from twelve"""
    a, r = math.radians(deg), N.DIAL_R + 0.22 + off
    return -math.sin(a) * r, y, N.DIAL_Z + math.cos(a) * r


def DIAL(deg, r, off=0.0):
    """a hand flat on the front of the dial"""
    a = math.radians(deg)
    return -math.sin(a) * r, N.DIAL_Y + 0.34 + off, N.DIAL_Z + math.cos(a) * r


def to(x, y, tx=0.0, ty=0.0):
    """the yaw with which somebody at (x, y) faces (tx, ty)"""
    return round(math.degrees(math.atan2(-(tx - x), ty - y)), 2)


FOV = 28.0


def cam(c):
    """(tx, ty, tz, az, el, height of the picture[, field of view]) -> the numbers of the camera kit"""
    f = c[6] if len(c) > 6 else FOV
    return {k: round(v, 4) for k, v in dict(tx=c[0], ty=c[1], tz=c[2], dist=c[5] / 2 / math.tan(math.radians(f) / 2), az=c[3], el=c[4], fov=f).items()}


def floor(x, y):
    """the height of the ground under a friend: the clock stands on a stone foot"""
    return N.BASE_H if math.hypot(x, y) < N.BASE_R - 0.15 else 0.0


# how each line is said: (smile of the shut lips in it, smile of the open sounds). Brows lift and heads nod a little on every stressed word
MOUTH = {1: (0.9, 1.1), 2: (0.9, 1.1), 5: (0.4, 0.6), 6: (0.8, 0.9), 7: (0.9, 1.1), 8: (0.8, 1.0), 9: (0.4, 0.6), 10: (0.5, 0.7), 11: (1.0, 1.2), 12: (1.0, 1.15), 13: (0.7, 0.9), 14: (1.0, 1.2), 15: (1.0, 1.25)}


def SPEAK(words, place):
    out = {"lift": {}, "nods": 1.5, "mouth": {}}
    for n in words:
        who = LINES[n - 1][1]
        for a in (place if who == "all" else [who] if who in place else []):
            out["lift"][a] = 0.03
            if n in MOUTH:
                out["mouth"][a] = dict(zip(("shut", "open"), MOUTH[n]))
    if len(out["lift"]) > 3:
        out["nods"] = 0.6
    return out


ASK = lambda t, v=1.8, until=None: [[0, 0], [max(0.01, t - 0.15), 0], [max(0.10, t + 0.06), v]] + ([[until, v], [until + 0.2, 0]] if until else [])      # noqa: E731
SNOW = [{"type": "snow", "amount": "light"}]
sys.path.insert(0, os.path.join(W, "blender"))
import acting  # noqa: E402
EXPR = acting.EXPR


def shot(s, lines, view, place, faces, do=(), ny=None, body=None, ko="", why="", off=(), free=(), wish=(), fx=SNOW, **kw):
    """place: who -> (x, y, yaw[, first pose, "z" = floor]). view: [(t, camera tuple)]. lines: whose words are heard. body: who -> steps, hips, jumps.
    off: no face in the picture. free: not planted (runs, flies, sits). wish: what the picture must show (for the checks)"""
    n, flat, body = s.n, [], dict(body or {})
    for d in do:
        flat += d if isinstance(d, list) else [d]
    pose, pl, plants = [], {}, []
    for who, (x, y, yaw, *j) in place.items():
        j = {k.replace("_", "."): v for k, v in (j[0] if j else {}).items()}
        z = j.pop("z", None)
        on_stone, z = z is None, floor(x, y) if z is None else z
        pl[who] = [round(x, 3), round(y, 3), round(yaw, 2)]
        runs = any(d["who"] == who and d["do"] in ("run", "walk") for d in flat)
        if who in free or runs:
            if z and not runs:
                j["root.z"] = z
        else:
            plants.append(dict({"who": who, "do": "plant", "at": 0.0}, **({"stone": [N.BASE_R, N.BASE_H]} if on_stone else {"z": z}), **body.get(who, {})))
        if j:
            pose.append(MOVE(who, **{k.replace(".", "_"): [[0, v]] for k, v in j.items()}))
    for who in place:
        assert who in faces or who in off, "shot %d: %s has no face" % (n, who)
        fs = sorted(faces.get(who, [(0.0, "happy")]), key=lambda q: q[0])
        while len(fs) > 1 and fs[1][0] < 0.20:                       # a face needs 0.25 s to be seen: the one before the words was in the shot before
            fs = [(0.0, fs[1][1])] + fs[2:]
        for t, f in fs:
            assert f in EXPR, f
            if t < s.len:
                pose.append({"who": who, "do": "face", "face": f, "at": round(max(0.0, t), 3)})
        pose.append({"who": who, "do": "eyes_open", "at": 0, "until": 0.3})
    # the words that begin in this shot
    ks = [k for k, (a, _b2) in enumerate(TIMES) if s.t0 - 1e-6 <= a + 0.045 < s.t0 + s.len]
    text = " ".join(WORDS[k] for k in ks)
    if ks:
        start = "w0%+.4f" % (s.t0 - TIMES[ks[0]][0])
        last = TIMES[ks[-1]][1]
    else:
        start, last = "prev%+.4f" % (s.t0 - PREV[0]), PREV[0]
    PREV[0] = last
    b = {"text": text, "start": start, "set": "new_year_square", "life": [0, 0], "place": pl, "do": pose + plants + [d for d in flat if d["do"] != "reach_for"] + [d for d in flat if d["do"] == "reach_for"],
         "props": [], "fx": list(fx), "newyear": ny or {},
         "shots": [{"name": "S%02d" % n, "ko": ko, "why": why, "at": 0, "view": [[round(t, 3), cam(c)] for t, c in view], "on": list(place)[:1], "ok": ["BACK", "EDGE", "TINY", "BLOCK", "CLOSE", "HEAD"]}]}
    sp = SPEAK(lines, place)
    if sp["lift"]:
        b["speech"] = sp
    b.update(kw)
    beats.append(b)
    CHECK[n], WISH[n] = (view, place, off), list(wish)
    return s


PREV = [0.0]


def layout_place(name, more=()):
    """the friends of a picture of newyear_layout.py -> {who: (x, y, yaw, {"z"})}"""
    return {n: (-v["at"][0], v["at"][1], v["yaw"]) for n, v in L.SHOTS[name]["who"].items()}


def layout_cam(name, **d):
    c = dict(L.SHOTS[name]["cam"], **d)
    return (-c.get("s", 0.0), c.get("d", 0.0), c["z"], c.get("az", 0.0), c["el"], c["hp"], c["fov"])


exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots.py"), encoding="utf8").read(), "shots.py", "exec"))


# ------------------------------------------------------------------ write
if __name__ == "__main__":
    plan = {"title": "The Big New Year Hug!", "avatars": "assets/avatars_newyear", "cast": {n: n for n in ALL}, "heights": True, "acting": {"listen": False}, "motion": "smooth",
            "kids_look": "toon3d", "look": L.NIGHT, "dof": -1, "arm_table": True, "beats": beats}
    if os.path.exists(os.path.join(CLIP, "lips.json")):
        plan.update(lips="lips.json", lips_clean={"shut": []})
    got = " ".join(b["text"] for b in beats).split()
    assert got == WORDS, [(i, a, b) for i, (a, b) in enumerate(zip(got, WORDS)) if a != b][:3]
    json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    open(os.path.join(CLIP, "story.py"), "w").write('import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))\nimport plan_story  # noqa: E402\n\nFPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n')
    # the word captions: as spoken (captions.json of the voices), but none in the last shot: the big letters say it there
    cp = os.path.join(CLIP, "captions.json")
    cap = json.load(open(cp, encoding="utf8")) if os.path.exists(cp) else {}
    if True:                                                                        # always from timings.json: an old captions.json once left the words at estimated times
        cap = {"words": WORDS, "times": TIMES}
    cap = dict(cap, words=[v if k < W0[15][0] else "" for k, v in enumerate(cap["words"])])
    json.dump(cap, open(cp, "w", encoding="utf8"), ensure_ascii=False, indent=0)
    with open(os.path.join(CLIP, "picture_events.tsv"), "w") as fh:
        fh.write("time_s\tshot\tpicture event\tsound it wants\n" + "".join("%.3f\t%d\t%s\t%s\n" % v for v in sorted(EVENTS)))
    print("plan: %d shots, %.2f s%s |" % (len(beats), END, ", estimated times (no voices yet)" if TM.get("provisional") else ""), " ".join("%d:%.2f" % (n, CUT[n + 1] - CUT[n]) for n in range(1, 23)))
    if "--check" in sys.argv:
        import sketch
        sketch.numbers(range(1, 23))
