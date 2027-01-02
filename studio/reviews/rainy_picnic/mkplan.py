"""Film 7 "The Picnic Came by Boat!": writes bounce/clips/rainy_picnic/plan.json and picture_events.tsv, and checks the layout in numbers.
    python3 studio/reviews/rainy_picnic/mkplan.py [--check]
One beat = one shot, numbered as in studio/storyboards/rainy_picnic/shots.md. Every cut and every move hangs on a spoken word: w(line, k) = the
second at which word k of a line begins, e(line, k) where it ends, s.w / s.e = the same in seconds of the shot.
Until the voices arrive (branch rainy_picnic_voices: bounce/clips/rainy_picnic/timings.json + voice_lines.json, made like film 6) the words
have the times of the shot plan; such a file carries "provisional": true and is written here. When the real files lie there, they are used and nothing else changes.

Places are studs of the set (+x = LEFT of the picture, y toward the camera at az 0). Faces: every friend in a shot has a list [(second, face)]:
the speaker changes 0.1 to 0.2 s before the first word, has another face after the last one, and the listeners answer 0.2 to 0.4 s after the key word,
each with a face of his own (studio/know-how/faces.md). Nobody keeps the plain "talk" face."""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves", "camera", "tools")]
os.environ["RP"] = "porch"
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film7"))
import rainstream as R  # noqa: E402
import rainy_tests as T  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "rainy_picnic")
FPS, PRE, D = 24, 0.05, R.DECK
LINES = [(1, "tori", "Picnic time!"), (2, "mellow", "My nose is wet."), (3, "tori", "Rain! Under the roof!"), (4, "pado", "Hooray! Rain!"), (5, "tori", "Where's the basket?"),
         (6, "nubi", "Um... I saved the blanket!"), (7, "tori", "No picnic today..."), (8, "mellow", "Tori. That strawberry has a boat."), (9, "tori", "Who sent it?"),
         (10, "pado", "Me! The basket's too heavy. The rain helps!"), (11, "tori", "Pado, can I send one?"), (12, "tori", "Coming, Mellow?"), (13, "mellow", "I'll wait here."),
         (14, "narrator", "Sail home, little boats!"), (15, "nubi", "Wait... who has the food?"), (16, "all", "Mellow!"), (17, "mellow", "The picnic is ready."),
         (18, "tori", "You saved some for us!"), (19, "mellow", "I only ate one."), (20, "tori", "I hope it rains next time!")]
# the shot plan's own times: line -> [(word, second)] where a part of the line begins; between them 2.3 words a second at most
BEGIN = {1: [(0, 0.8)], 2: [(0, 2.3)], 3: [(0, 4.2), (1, 4.95), (3, 5.65)], 4: [(0, 6.1), (1, 6.85)], 5: [(0, 8.6)], 6: [(0, 10.2), (1, 11.05)], 7: [(0, 14.3)], 8: [(0, 16.8), (1, 17.55)], 9: [(0, 19.8)],
         10: [(0, 21.3), (1, 21.85), (5, 23.55)], 11: [(0, 25.1), (1, 25.75), (4, 26.95)], 12: [(0, 29.2)], 13: [(0, 30.3)], 14: [(0, 32.0)], 15: [(0, 34.8), (1, 35.7)], 16: [(0, 37.4)], 17: [(0, 39.2)], 18: [(0, 41.3)],
         19: [(0, 43.9)], 20: [(0, 46.2), (4, 48.0)]}
LENGTH = 50.7


def provisional():
    words, times = [], []
    for n, _, text in LINES:
        ws, marks = text.split(), BEGIN[n] + [(None, None)]
        for (k, t), (k2, t2) in zip(marks, marks[1:]):
            m = (k2 if k2 is not None else len(ws)) - k
            step = min(0.40, (t2 - t - 0.08) / m) if t2 else 0.40
            for q in range(m):
                words.append(ws[k + q])
                times.append([round(t + q * step, 3), round(t + (q + 1) * step - 0.03, 3)])
    return dict(provisional=True, about="times of the shot plan, no voice yet (studio/reviews/rainy_picnic/mkplan.py)", words=words, times=times, duration=LENGTH)


os.makedirs(CLIP, exist_ok=True)
_p = os.path.join(CLIP, "timings.json")
TM = json.load(open(_p, encoding="utf8")) if os.path.exists(_p) else {"provisional": True}
if TM.get("provisional"):
    TM = provisional()
    json.dump(TM, open(_p, "w"), indent=0)
WORDS, TIMES = TM["words"], TM["times"]
W0, _k = {}, 0
for _n, _, _t in LINES:
    W0[_n] = (_k, len(_t.split()))
    _k += len(_t.split())
assert _k == len(WORDS), "script words"
w = lambda n, k=0: TIMES[W0[n][0] + k][0]                     # noqa: E731
e = lambda n, k=-1: TIMES[W0[n][0] + (k if k >= 0 else W0[n][1] - 1)][1]      # noqa: E731
# the cuts: each one holds on to a word. Behind it what the shot plan says
CUT = {1: 0.0, 2: w(2) - 0.44, 3: w(3) - 0.30, 4: w(3, 3) - 0.05, 5: w(4, 1) - 0.05, 6: w(5) - 0.45, 7: w(6) - 0.10, 8: w(7) - 2.05, 9: w(7) - 0.10, 10: w(8) - 0.90, 11: w(8, 1) - 0.25, 12: w(9) - 0.36,
       13: w(10) - 0.10, 14: w(10, 5) - 0.05, 15: w(11) - 0.10, 16: w(11, 4) - 0.05, 17: w(12) - 1.50, 18: w(12) - 0.02, 19: w(13) - 0.10, 20: w(14) - 0.02, 21: w(15) - 0.10, 22: w(15, 1) - 0.20,
       23: w(16) - 0.10, 24: w(17) - 0.20, 25: w(18) - 0.10, 26: w(19) - 0.20, 27: w(20) - 0.10, 28: w(20, 4) - 0.10, 29: TM["duration"]}
CUT = {n: round(round(t * FPS) / FPS, 4) for n, t in CUT.items()}
for _a in range(1, 29):
    assert CUT[_a + 1] - CUT[_a] > 0.45, ("shot %d is only %.2f s long" % (_a, CUT[_a + 1] - CUT[_a]))
beats, EVENTS, CHECK = [], [], {}


class Shot:
    def __init__(self, n):
        self.n, self.t0, self.len = n, CUT[n], CUT[n + 1] - CUT[n]
        self.w = lambda ln, k=0: round(w(ln, k) - self.t0, 3)
        self.e = lambda ln, k=-1: round(e(ln, k) - self.t0, 3)

    def ev(self, t, what, sound):
        """a picture event that wants a sound: t in seconds of the shot"""
        EVENTS.append((round(self.t0 + t, 3), self.n, what, sound))


# ------------------------------------------------------------------ small words for moves (as in film 6)
def LOOK(who, target, at=0.0, until=9.0, **k):
    if isinstance(target, tuple):
        target = [round(v, 3) for v in target]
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


# one arm: (swing forward, raise outward, twist inward, elbow). The first rows were looked at on film 6's friends (studio/know-how/faces.md); hands beside or under the face, never on it
ARMS = dict(rest=(4, 10, 0, 14), chin=(62, 0, 30, 75), cheeks=(68, 6, 0, 76), shrug=(30, 42, -40, 70), think=(70, 0, 25, 95), hold=(25, 0, 40, 60), me=(50, 0, 34, 100), belly=(40, 0, 40, 60),
            shy=(30, 0, 45, 45), open=(45, 45, 0, 15), give=(58, 8, 0, 18), up=(8, 84, 0, 6), droop=(8, 0, 20, 4),
            carry=(56, 2, 22, 62), fruit=(84, 2, 14, 34), lift=(86, 20, 0, 44), palm=(74, 6, -30, 12), pat=(40, 30, 0, 10), run=(20, 14, 0, 50))      # film 7: the blanket in both arms, a fruit before the chest and held high, drops in a palm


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
    """runs along way [(x, y), ...]: a chain of real steps of the walking kit, in the middle of a stride in the first picture"""
    out = [dict({"who": who, "do": verb, "to": [round(x, 3), round(y, 3)], "at": round(at, 3), "pace": pace}) for x, y in way]
    if moving:
        out[0]["from"] = "moving"
    if through:
        out[-1]["through"] = True
    return out


# ------------------------------------------------------------------ the things
BK = T.BASKET
BASKET = lambda kind="picnic_basket", **k: dict({"prop": kind, "pos": [*BK, 0.0], "yaw": -90.0}, **k)      # noqa: E731
LAID = lambda **k: [dict(prop=p["prop"], pos=[round(v, 3) for v in p["pos"]], yaw=p["yaw"]) for p in T.laid(**k)]      # noqa: E731
BUNDLE = {"prop": "picnic_blanket_bundle", "pos": [-9.4, -18.0, D], "yaw": 20.0}      # 9 to 16: on the boards behind Tori's feet
st = R.station


def BOAT(kind, keys, name=None, turn=0.0, d=0.0, wobble=True):
    """a leaf boat along the stream. keys [[t, studs down the stream, degrees of turn], ...]: soft between two keys, straight on at the ends"""
    out, n = [], int(round((keys[-1][0] - keys[0][0]) * FPS))
    for i in range(n + 1):
        t = keys[0][0] + i / FPS
        j = max(0, min(len(keys) - 2, sum(1 for k in keys if k[0] <= t) - 1))
        a, b = keys[j], keys[j + 1]
        u = min(1.0, max(0.0, (t - a[0]) / (b[0] - a[0])))
        u = u if len(a) > 3 else u * u * (3 - 2 * u)                       # a 4th value: even speed up to the next key
        q = T.boat(None, a[1] + (b[1] - a[1]) * u, turn + a[2] + (b[2] - a[2]) * u, d)
        k = 1.0 if wobble else 0.0
        out.append([round(t, 4), round(q["pos"][0], 4), round(q["pos"][1], 4), round(q["yaw"] + 3 * k * math.sin(2.2 * t + len(beats)), 3), round(R.WATER + 0.012 * k * math.sin(7 * t), 4), round(2.0 * k * math.sin(6 * t), 3)])
    return {"prop": "leaf_boat" + ("_" + kind if kind else ""), "name": name or "boat_" + (kind or "leaf"), "pos": [out[0][1], out[0][2], R.WATER], "yaw": out[0][3], "path": out}


def AT(kind, x, y, turn=0.0, name=None):
    q = T.at_xy(kind, x, y, turn)
    return {"prop": "leaf_boat_" + kind, "name": name or "boat_" + kind, "pos": [round(x, 3), round(y, 3), R.WATER], "yaw": round(q["yaw"], 2)}


# ------------------------------------------------------------------ one shot
def to(x, y, tx, ty):
    return round(T.to(x, y, tx, ty), 2)


def cam(c, **d):
    """(tx, ty, tz, az, el, height of the picture[, field of view]) -> the numbers of the camera kit"""
    q = dict(T.lens(c))
    for k, v in d.items():
        q[k] += v
    return {k: round(v, 4) for k, v in q.items()}


# how each line is said: (smile of the shut lips in it, smile of the open sounds); no entry = the mouth of his face, no added smile. Brows lift and heads nod a little on every stressed word
MOUTH = {1: (1.0, 1.2), 3: (0.9, 1.1), 4: (1.0, 1.25), 6: (0.8, 1.0), 8: (0.6, 0.7), 10: (0.9, 1.2), 11: (0.6, 0.9), 12: (1.0, 1.1), 13: (0.8, 0.8), 16: (1.0, 1.2), 17: (0.8, 1.0), 18: (0.8, 1.1), 19: (0.6, 0.8), 20: (1.0, 1.25)}


def SPEAK(words):
    out = {"lift": {}, "nods": 1.5, "mouth": {}}
    for n, *_ in words:
        for who in {"all": ("tori", "nubi", "pado"), "narrator": ()}.get(LINES[n - 1][1], (LINES[n - 1][1],)):
            out["lift"][who] = 0.03
            if n in MOUTH:
                out["mouth"][who] = dict(zip(("shut", "open"), MOUTH[n]))
    return out


ASK = lambda t, v=1.8, until=None: [[0, 0], [max(0.01, t - 0.15), 0], [max(0.10, t + 0.06), v]] + ([[until, v], [until + 0.2, 0]] if until else [])      # noqa: E731   one brow up from t on
RAIN = [{"type": "rain", "amount": "medium", "ripples": False}]


FRONT = [(-9.5, -6.1, 10), (-10.3, -7.5, -25), (-11.4, -10.2, 110), (-13.2, 1.4, 20), (-11.9, 1.9, -15)]
KEEP = (2, 8, 11, 18, 19, 20)                                   # the vice-president's GO: not drawn again (10 and 14 are, for the flowers only)


def flowers(n, view):
    """the front flowers that this shot can see; one that a kept shot would see must not exist"""
    import sparkly_layout as L
    out = []
    for x, y, yaw in FRONT:
        uv = [L.project(L.cam_dict(cam(c)), (x, y, 0.5)) for _, c in view]
        front = [(x - c["pos"][0]) * (c["target"][0] - c["pos"][0]) + (y - c["pos"][1]) * (c["target"][1] - c["pos"][1]) > 0 for c in (L.cam_dict(cam(v)) for _, v in view)]
        if any(f and -0.15 < u < 1.15 and -0.1 < v < 1.15 for f, (u, v) in zip(front, uv)):
            if n in KEEP:
                print("  flower (%.1f, %.1f) would be seen in the kept shot %d" % (x, y, n), [tuple(round(q, 2) for q in p) for p in uv])
            else:
                out.append({"prop": "path_flowers", "name": "front%d" % len(out), "pos": [x, y, 0.0], "yaw": yaw})
    return out


def shot(n, words, view, place, faces, do=(), props=(), state="running", ko="", why="", rainy=None, rain=True, off=(), **kw):
    """place: who -> (x, y, yaw, first pose). view: [(t, camera tuple)]. off: friends who are in the shot without a face in the picture"""
    s, flat = Shot(n), []
    for d in do:
        flat += d if isinstance(d, list) else [d]
    pose, pl = [], {}
    for who, (x, y, yaw, *j) in place.items():
        j, z = dict(j[0]) if j else {}, D if R.in_porch(x, y, 0.25) else 0.0
        pl[who] = [round(x, 3), round(y, 3), round(yaw, 2)]
        j.pop("root.ground", None)
        if who == "mellow" and j.get("lleg.swing", 0) > 60:
            z = T.MEL[2]                                          # his round bottom rests on the boards
        if z and not any(d["who"] == who and d["do"] in ("run", "walk") for d in flat):
            j["root.z"] = z
        if j:
            pose.append(MOVE(who, **{k.replace(".", "_"): [[0, v]] for k, v in j.items()}))
    for who in place:
        assert who in faces or who in off, "shot %d: %s has no face" % (n, who)
        fs = sorted(faces.get(who, [(0.0, "happy")]))
        while len(fs) > 1 and fs[1][0] < 0.20:                       # a face needs 0.25 s to be seen: the one before the words was in the shot before
            fs = [(0.0, fs[1][1])] + fs[2:]
        for t, f in fs:
            assert f in EXPR, f
            pose.append({"who": who, "do": "face", "face": f, "at": round(max(0.0, t), 3)})
        pose.append({"who": who, "do": "eyes_open", "at": 0, "until": 0.4})
    text = " ".join(" ".join(WORDS[W0[a][0] + p:W0[a][0] + q + 1]) for a, p, q in words)
    if words:
        start = "w0%+.4f" % (s.t0 - w(words[0][0], words[0][1]))
        last = e(words[-1][0], words[-1][2])
    else:
        start, last = "prev%+.4f" % (s.t0 - PREV[0]), PREV[0]
    PREV[0] = last
    b = {"text": text, "start": start, "set": "kids_meadow_rain", "life": [0, 0], "place": pl, "do": pose + flat, "props": list(props) + flowers(n, view), "fx": RAIN if rain else [],
         "shots": [{"name": "S%02d" % n, "ko": ko, "why": why, "at": 0, "view": [[round(t, 3), cam(c)] for t, c in view], "on": list(place)[:1], "ok": ["BACK", "EDGE", "TINY", "BLOCK", "CLOSE", "HEAD"]}],
         "rainy": dict({"state": state, "seated": [n_ for n_, v in place.items() if len(v) > 3 and v[3].get("lleg.swing", 0) > 60]}, **(rainy or {}))}
    if words and SPEAK(words)["lift"]:
        b["speech"] = SPEAK(words)
    b.update(kw)
    beats.append(b)
    CHECK[n] = (view, place, props)
    return s


sys.path.insert(0, os.path.join(W, "blender"))
_src = open(os.path.join(W, "blender", "kids3d.py"), encoding="utf8").read()
import re  # noqa: E402
EXPR = set(re.findall(r'^\s+"?(\w+)"?\s*[:=]\s*(?:dict|\()', _src[_src.index("EXPR"):_src.index("EXPR") + 30000], re.M))
PREV = [0.0]
SIT = {k: v for k, v in T.MSIT.items() if k != "root.ground"}
MEL = T.MEL[:2]
sit = lambda yaw, **j: (*MEL, yaw, dict(SIT, **{k.replace("_", "."): v for k, v in j.items()}))      # noqa: E731
NUBI_DOOR = (-7.6, -19.3)                                       # 9 to 15: never switched off, a new face in every shot

# ================================================================== 1  "Picnic time!"   (picture test 4: same cloth, places and camera)
t1 = T.SHOTS["blanket"][0]
s = Shot(1)
pt = s.w(1, 0)
CL, C1 = (0.35, -3.45), (0.45, -2.9, 3.15, 0, 13, 20.5)                   # the blanket is 6.8 wide here, so that much of it lies beside the basket
shot(1, [(1, 0, 1)], [(0, C1)],
     {"tori": (T._TX, T._BACK, 0), "mellow": (-4.1, T._BACK + 0.17, 0), "pado": (2.07, T._FAR - 0.4, 0), "nubi": (-1.16, T._FAR - 0.4, 0)},
     {"tori": [(0, "bright"), (pt - 0.18, "excited_talk"), (s.e(1) + 0.04, "bright")], "mellow": [(0, "curious"), (pt + 0.25, "touched")],
      "pado": [(0, "joy_open"), (0.55, "amused"), (pt + 0.35, "joy_open"), (s.e(1) + 0.3, "amused")], "nubi": [(0, "amazed"), (pt + 0.20, "bright"), (s.e(1) + 0.08, "happy_open")]},
     [HANDS("tori", (0, "rest"), (pt - 0.20, "chin", 0.24), (pt + 0.34, "open", 0.30)), MOVE("tori", torso_pitch=[[0, 0], [0.30, 6], [0.50, 5], [pt, -5], [s.len, -4]], head_nod=[[0, 0], [0.3, -6], [pt, -4], [s.len, -3]]), NOD("tori", pt + 0.02, 6), HOP("tori", pt + 0.34),
      HANDS("pado", (0, "belly"), (0.5, "shy", 0.3), (pt + 0.35, "belly", 0.28)), HANDS("nubi", (0, "rest"), (pt + 0.30, "cheeks", 0.3)), HANDS("mellow", (0, "rest"), (1.0, "shy", 0.35)),
      HOP("pado", pt + 0.40), MOVE("mellow", head_turn=[[0, 0], [0.7, 0], [1.0, -8], [s.len - 0.3, -7], [s.len, -4]], head_nod=[[0, 0], [s.len - 0.25, 0], [s.len, -8]], head_tilt=[[0, 0], [1.1, 4]]),
      MOVE("nubi", head_turn=[[0, 0], [0.68, 0], [0.95, 20]], head_tilt=[[0, 0], [0.95, -5]]), MOVE("pado", head_turn=[[0, 0], [0.62, 0], [0.9, 14]]),
      LOOK("tori", (0.35, -3.5, 1.4), 0, pt - 0.25, only="eyes"), LOOK("tori", "camera", pt - 0.22)] + [LOOK(n, (0.35, -3.5, 1.5), 0, q, only="eyes") for n, q in (("mellow", 0.66), ("pado", 0.58), ("nubi", 0.62))]
     + [LOOK(n, "tori", q, only="eyes") for n, q in (("mellow", 0.70), ("pado", 0.62), ("nubi", 0.66))],
     [{"prop": "picnic_blanket_fly", "pos": [*CL, 0.0], "yaw": 0.0}, dict(BASKET("picnic_basket_open"), pos=[2.0, 1.1, 0.0])], "dry", "낮게, 앞 · 가만히", "돗자리가 펄럭 내려오고 네 친구와 바구니가 보인다",
     dict(corners=dict(cloth=list(CL), who=t1["corners"])), rain=False)
s.ev(0.0, "the blanket is up in the air", "big cloth whoosh"), s.ev(0.5, "it lies down", "soft flop")

# ================================================================== 2  "My nose is wet."
s = Shot(2)
n0 = s.w(2, 0)
shot(2, [(2, 0, 3)], [(0, (-2.9, -5.0, 2.75, -22, 6, 7.5))], {"mellow": (-2.9, -6.0, 22)},
     {"mellow": [(0, "curious"), (0.13, "gasp"), (n0 - 0.02, "gentle_talk"), (s.w(2, 3) + 0.1, "amused_talk"), (s.e(2) + 0.04, "amused"), (s.len - 0.30, "curious")]},
     [MOVE("mellow", head_nod=[[0, -8], [0.12, -8], [0.24, -1], [n0, 0], [s.e(2), 3], [s.len - 0.3, 2], [s.len, -8]], head_tilt=[[0, 0], [n0 + 0.2, 0], [s.w(2, 3), 7], [s.len, 5]]), NOD("mellow", s.w(2, 3), 5), HANDS("mellow", (0, "rest"), (s.w(2, 1) - 0.1, ("rest", "me"), 0.3)),
      EYES("mellow", 0, -7, 0.07, n0), LOOK("mellow", "camera", n0 + 0.02, s.len - 0.3), EYES("mellow", 0, 14, s.len - 0.28), {"who": "mellow", "do": "blink", "at": round(s.e(2) + 0.12, 3)}],
     [], "dry", "얼굴 가까이 · 가만히", "멜로우 코에 빗방울이 톡", dict(nose_drop={"mellow": [0.13, s.len]}), rain=False)
s.ev(0.13, "one fat drop lands on his nose", "one clear water drop (main)")

# ================================================================== 3  "Rain! Under the"
s = Shot(3)
ra, un = s.w(3, 0), s.w(3, 1)
shot(3, [(3, 0, 2)], [(0, (1.25, -2.9, 4.0, 14, 14, 22.4)), (s.len, (1.25, -2.9, 4.0, 14, 14, 21.9))],
     {"tori": (5.1, -0.9, 16, {"torso.pitch": 10}), "nubi": (-3.3, -2.9, 6), "pado": (4.5, -9.7, 0), "mellow": (0.77, -9.5, 40)},
     {"tori": [(0, "curious"), (ra - 0.14, "amazed_talk"), (un - 0.36, "bright"), (un - 0.12, "excited_talk")], "nubi": [(0, "happy"), (ra + 0.25, "gasp"), (un + 0.2, "bright")],
      "pado": [(0, "bright"), (ra + 0.22, "delight")], "mellow": [(0, "curious"), (ra + 0.30, "amazed"), (un + 0.35, "happy")]},
     [HANDS("tori", (0, ("pat", "rest")), (ra - 0.10, "cheeks", 0.24), (un - 0.34, ((6, 86, 0, 4), "me"), 0.28)), MOVE("tori", torso_pitch=[[0, 10], [0.12, 12], [ra + 0.04, -4], [un, 0], [s.len, 4]], torso_yaw=[[0, 0], [un - 0.36, 0], [un - 0.08, 10]], torso_roll=[[0, 0], [un - 0.36, 0], [un - 0.08, 7]], head_nod=[[0, 3], [ra - 0.1, 2], [ra + 0.14, -12], [un - 0.3, -8], [s.len, -6]]), HOP("tori", ra),
      LOOK("tori", (1.8, 0.4, 1.6), 0, ra - 0.12), EYES("tori", 0, 16, ra - 0.1, ra + 0.3), LOOK("tori", "camera", ra + 0.3), EYES("tori", -14, 2, un - 0.3),
      HANDS("nubi", (0, "carry")), LOOK("nubi", "tori", ra + 0.2, un + 0.2), LOOK("nubi", (-9, -18, 3), un + 0.3), EYES("pado", 0, 18, 0.2), MOVE("pado", head_nod=[[0, 0], [0.3, -10]]), RUN("pado", [(4.5, -8.6)], 0.0, 0.4, moving=True, through=True, verb="walk"),
      LOOK("mellow", "tori", ra + 0.25, un + 0.3), LOOK("mellow", (-9, -18, 3), un + 0.35), {"who": "mellow", "do": "turn", "yaw": 120, "at": round(un + 0.3, 3)}],
     [dict(BASKET("picnic_basket_open"), name="basket", hide=0.14), dict(BASKET("picnic_basket_lid95"), name="basket2", show=0.14, hide=0.22), dict(BASKET("picnic_basket_lid50"), name="basket3", show=0.22, hide=0.30), dict(BASKET(), name="basket4", show=0.30)], "dry",
     "비스듬히 · 천천히 다가간다", "비! 토리가 뚜껑을 덮고 집을 가리킨다", dict(fruit=[dict(who="nubi", side=0, prop="picnic_blanket_bundle", lift=-0.85, ahead=0.30)]))
s.ev(0.0, "rain begins", "light rain, stays to the end"), s.ev(0.30, "the lid is shut", "basket lid, soft creak"), s.ev(0.5, "Nubi lifts the blanket", "cloth rustle")

# ================================================================== 4  "roof!" "Hooray!"
s = Shot(4)
ho = s.w(4, 0)
shot(4, [(3, 3, 3), (4, 0, 0)], [(0, (1.2, -4.3, 1.6, -8, 36, 16.5)), (s.len, (2.8, -3.2, 2.1, -8, 36, 12.0))],
     {"pado": (3.8, -5.5, 0), "mellow": (-0.2, -7.4, 130), "nubi": (-3.0, -7.8, 130), "tori": (-4.6, -5.2, 130)},
     {"pado": [(0, "delight"), (ho - 0.14, "joy_open"), (ho + 0.12, "excited_talk")]},
     [RUN("pado", [(3.6, -3.0)], 0.0, 1.0, through=False, verb="walk"), HANDS("pado", (0, "run"), (ho - 0.10, "up", 0.24)), MOVE("pado", head_nod=[[0, 0], [ho - 0.12, 4], [ho + 0.12, -16], [s.len, -14]]), HOP("pado", ho), HOP("pado", ho + 0.32), EYES("pado", 0, 14, ho),
      RUN("mellow", [(-7.5, -13.2)]), RUN("nubi", [(-9.5, -13.6)]), RUN("tori", [(-11.0, -12.0)]), HANDS("nubi", (0, "carry"))],
     [BASKET()], "wet", "위에서 36도 · 파도에게 다가간다", "셋은 뛰고, 파도는 비를 안는다", dict(fruit=[dict(who="nubi", side=0, prop="picnic_blanket_bundle", lift=-0.85, ahead=0.30)]), off=("mellow", "nubi", "tori"))
s.ev(0.0, "three run away", "running steps in wet grass, quieter and quieter"), s.ev(ho + 0.1, "drops hop off his hands", "two tiny drops")

# ================================================================== 5  "Rain!"  the scenic wide
s = Shot(5)
shot(5, [(4, 1, 1)], [(0, (-5.6, -9.5, 7.0, 14, 13, 28.0)), (s.len, (-8.0, -10.4, 7.0, 14, 13, 28.0))],
     {"mellow": (-1.4, -6.0, 130), "nubi": (-4.4, -9.0, 130), "tori": (-6.6, -12.2, 150)}, {"mellow": [(0, "happy"), (0.8, "joy_open")], "nubi": [(0, "grin_open"), (0.6, "bright")], "tori": [(0, "bright"), (0.9, "joy_open")]},
     [RUN("mellow", [(-2.6, -10.2), (-5.2, -14.9)]), RUN("nubi", [(-6.4, -13.2), (-7.9, -16.8)]), RUN("tori", [(-8.2, -14.4), (-10.2, -15.8)]), HANDS("nubi", (0, "carry"))], [], "wet", "옆에서 높이 · 천천히 따라간다", "초록 들판과 은빛 비, 작은 집으로 뛰는 세 친구", dict(fruit=[dict(who="nubi", side=0, prop="picnic_blanket_bundle", lift=-0.85, ahead=0.30)]))
s.ev(s.len - 0.2, "Tori's first foot on wood", "one wooden step")

# ================================================================== 6  "Where's the basket?"
s = Shot(6)
bk = s.w(5, 2)
shot(6, [(5, 0, 2)], [(0, (-8.3, -16.2, 3.6, 10, 7, 18.8))], {"nubi": (-4.6, -16.6, 26), "tori": (-11.4, -15.6, -14), "mellow": (-7.05, -19.9, 12)},
     {"tori": [(0, "phew"), (s.w(5) - 0.02, "curious_talk"), (bk - 0.05, "amazed_talk"), (s.e(5) + 0.03, "curious")], "nubi": [(0, "happy"), (bk + 0.25, "gasp"), (bk + 0.70, "worried")], "mellow": [(0, "happy"), (bk + 0.35, "curious")]},
     [HANDS("tori", (0, "droop"), (s.w(5) - 0.12, "shrug", 0.28)), NOD("tori", bk, 7), MOVE("tori", torso_pitch=[[0, 4], [0.3, 0], [bk, 5]], head_tilt=[[0, 0], [s.w(5) - 0.1, 0], [s.w(5) + 0.2, 13], [s.e(5) + 0.1, 13], [s.e(5) + 0.35, 4]], root_squash=[[0, 0.05], [0.15, -0.02], [0.3, 0.07], [s.w(5) + 0.1, -0.04], [s.w(5) + 0.3, 0]]), HANDS("nubi", (0, "carry")), HANDS("mellow", (0, "rest"), (bk + 0.4, ("hold", "think"), 0.3)),
      LOOK("tori", "nubi", 0, s.w(5) - 0.12), LOOK("tori", "camera", s.w(5) - 0.08, s.e(5) + 0.1), LOOK("tori", "nubi", s.e(5) + 0.14), LOOK("nubi", "tori", 0, bk + 0.25), EYES("nubi", 0, -12, bk + 0.28), LOOK("mellow", "tori", 0, bk + 0.3), LOOK("mellow", "nubi", bk + 0.35),
      MOVE("nubi", head_nod=[[0, 0], [bk + 0.25, 0], [bk + 0.5, 9]], root_squash=[[0, 0.04], [0.2, -0.02], [0.4, 0.03], [0.6, 0]])],
     [], ko="앞 · 가만히", why="지붕 밑은 안 젖는다. 누비 팔에는 돗자리뿐", rainy=dict(one_brow={"tori": ASK(s.w(5), 1.8, bk - 0.1), "mellow": ASK(bk + 0.4, -1.6)}, fruit=[dict(who="nubi", side=0, prop="picnic_blanket_bundle", lift=-0.85, ahead=0.30)]))
s.ev(0.0, "last steps", "steps on wood stop")

# ================================================================== 7  "Um... I saved the blanket!"
s = Shot(7)
um, ii, bl = s.w(6, 0), s.w(6, 1), s.w(6, 4)
shot(7, [(6, 0, 4)], [(0, (-4.95, -16.4, 2.75, -10, -4, 8.5))], {"nubi": (-4.95, -16.6, 4)},
     {"nubi": [(0, "worried"), (um - 0.02, "shy_talk"), (ii - 0.16, "proud_talk"), (bl - 0.12, "excited_talk"), (s.e(6) + 0.04, "joy_open")]},
     [HANDS("nubi", (0, ((48, 0, 40, 60), (48, 0, 40, 60))), (ii - 0.14, ((52, 0, 40, 60), (52, 0, 40, 60)), 0.34), (bl - 0.10, ((54, 0, 40, 64), (54, 0, 40, 64)), 0.28)), MOVE("nubi", torso_pitch=[[0, 12], [ii - 0.14, 12], [ii + 0.24, -5], [bl, -6], [s.len, -4]], root_squash=[[0, 0.10], [ii - 0.14, 0.12], [ii + 0.16, -0.04], [ii + 0.4, 0]], head_nod=[[0, 2], [ii + 0.2, -4]],
           head_tilt=[[0, 0], [s.e(6), 0], [s.e(6) + 0.3, 9]]), NOD("nubi", bl, 7), EYES("nubi", -16, 0, um + 0.10, um + 0.34), EYES("nubi", 16, 0, um + 0.36, um + 0.62), EYES("nubi", 0, -10, um + 0.66, ii + 0.05), LOOK("nubi", (-10.2, -15.4, 3.4), ii + 0.1, only="eyes")],
     [], ko="가까이, 조금 아래에서 · 가만히", why="돗자리 뒤에서 쏙. 자랑스럽다", rainy=dict(fruit=[dict(who="nubi", side=0, prop="picnic_blanket_bundle", lift=-0.85, ahead=0.30)]))
s.ev(ii - 0.1, "he comes up behind the blanket", "cloth rustle")

# ================================================================== 8  no words: the basket is too heavy   (picture test 3, 2.0 s)
t8 = T.SHOTS["basket"][0]
s = Shot(8)
m8 = t8["move"]["pado"]
px, py, pyaw = t8["pull"]["at"]
ch8 = {}
for t, j in m8["keys"] + m8["head"]:
    for c, v in j.items():
        ch8.setdefault(c.replace(".", "_"), []).append([t, v])
shot(8, [], [(0, t8["cam"])], {"pado": (px, py, pyaw)}, {"pado": m8["faces"]},
     [MOVE("pado", **{c: sorted(k) for c, k in ch8.items()}), LOOK("pado", (1.0, 2.6, 3.0), 0, 0.96, only="eyes"), LOOK("pado", (-2.6, 2.3, 0.3), 0.98, 1.60, only="eyes"), LOOK("pado", (*BK, 1.8), 1.62, only="eyes")],
     [dict(BASKET(), path=[list(q) for q in t8["props"][0]["path"]]), {"prop": "leaf_boat", "name": "leaf", "pos": [0, 0, R.WATER], "path": [list(q) for q in t8["props"][1]["path"]]}],
     ko="몸 전체 · 가만히", why="꿈쩍도 안 한다. 잎이 지나가고, 아하!", rainy=dict(cheeks={"pado": [list(q) for q in t8["pull"]["cheeks"]]}, pull=dict(who="pado", until=T.LETGO, back=[1.0, 0.40, 0.42], heave=[[i / 24.0, *T._heave(i / 24.0)] for i in range(0, 60)], loop=[*T._loop(0, 0.0)])))
s.ev(0.10, "the basket tips a hair", "willow creak"), s.ev(0.15, "heels dig in", "heels in wet grass"), s.ev(0.7, "a leaf sails past", "small trickle"), s.ev(1.42, "his idea", "tiny pluck, if the music wants it")

# ================================================================== 9  "No picnic today..."
s = Shot(9)
td = s.w(7, 2)
shot(9, [(7, 0, 2)], [(0, (-9.6, -15.4, 3.0, -8, 4, 11.4))], {"tori": (-10.9, -15.4, 22, {"torso.pitch": 3}), "nubi": (*NUBI_DOOR, -8)},
     {"tori": [(0, "letdown_talk"), (s.e(7) + 0.02, "letdown")], "nubi": [(0, "concern"), (td, "feel_with")]},
     [HANDS("tori", (0, "shy"), (td, "droop", 0.5)), MOVE("tori", head_turn=[[0, 8], [0.5, 14], [s.len, 14]], root_squash=[[0, 0], [td, 0.01], [td + 0.5, 0.05]], head_nod=[[0, 2], [td + 0.4, 6]]), LOOK("tori", (-20, -3, 2.5), 0, only="eyes"), LOOK("nubi", "tori", 0), MOVE("nubi", head_tilt=[[0, 0], [td, 0], [td + 0.4, 8]])],
     [BUNDLE], ko="얼굴 가까이 · 가만히", why="토리가 비를 본다. 어깨가 내려간다")
s.ev(0.4, "drops from the roof's edge", "two single drops, near")

# ================================================================== 10  "Tori."   the child sees it first
s = Shot(10)
x10 = T.SHOTS["water"][0]
nm, s10 = s.w(8, 0), st(-5.0, -9.3)
shot(10, [(8, 0, 0)], [(0, (-6.9, -13.0, 3.0, 0, 12, 18.4)), (s.len, (-7.1, -13.2, 3.0, 0, 12, 18.0))],
     {"mellow": sit(22, head_turn=-2), "tori": (-11.1, -16.6, 24, {"head.turn": 4}), "nubi": (-7.85, -19.3, -6)},
     {"mellow": [(0, "happy"), (0.50, "curious"), (nm - 0.14, "gentle_talk"), (s.e(8, 0) + 0.05, "curious")], "tori": [(0, "letdown"), (s.e(8, 0) + 0.1, "curious")], "nubi": [(0, "feel_with"), (s.e(8, 0), "curious")]},
     [LOOK("mellow", (-13, -8, 3), 0, 0.5), LOOK("mellow", "prop:boat_strawberry", 0.52, nm - 0.05), LOOK("mellow", "tori", nm), LOOK("tori", (-20, -2, 2), 0, only="eyes"), LOOK("nubi", "tori", 0), HANDS("nubi", (0, "shy")), MOVE("nubi", head_tilt=[[0, 7]]), MOVE("mellow", head_nod=[[0, 0], [0.5, 0], [0.75, 7], [nm - 0.05, 7], [nm + 0.15, 0]])],
     [BUNDLE, BOAT("strawberry_big", [[0, s10 - 5.4, 0, 1], [s.len, s10, 14]], name="boat_strawberry", d=0.15)], rainy=dict(clear=["boat_strawberry"]), ko="물을 따라 낮게 · 잎 배 뒤를 따라간다", why="딸기가 토리 등 뒤로 온다. 아이가 먼저 본다")
s.ev(0.0, "the boat sails in", "small trickling water")

# ================================================================== 11  "That strawberry has a boat."
s = Shot(11)
be, bo = s.w(8, 2), s.w(8, 5)
shot(11, [(8, 1, 5)], [(0, (-5.8, -14.4, 1.4, 14, 8, 9.9)), (s.len, (-5.8, -14.4, 1.4, 14, 8, 9.3))], {"mellow": sit(12, head_turn=6), "nubi": (*NUBI_DOOR, 20)},
     {"mellow": [(0, "gentle_talk"), (be - 0.1, "gentle_talk"), (bo - 0.15, "amused_talk"), (s.e(8) + 0.04, "amused")], "nubi": [(0, "curious"), (bo + 0.3, "amazed")]},
     [LOOK("mellow", (-10.4, -15.4, 3.4), 0, be - 0.1), LOOK("mellow", "prop:boat_strawberry", be - 0.05, bo + 0.15), LOOK("mellow", (-10.4, -15.4, 3.4), bo + 0.2), NOD("mellow", bo, 8), HANDS("mellow", (0, "rest"), (bo - 0.12, ("rest", "pat"), 0.3)), LOOK("nubi", (-10.4, -15.4, 3), 0, bo + 0.2), LOOK("nubi", "prop:boat_strawberry", bo + 0.25)],
     [BUNDLE, BOAT("strawberry", [[0, st(-6.0, -12.2), 14], [0.35, st(-6.2, -12.75), 24], [s.len, st(-6.2, -12.75), 20]])], rainy=dict(clear=["boat_strawberry"]), ko="낮고 가까이 · 천천히 다가간다", why="아무렇지도 않게: 딸기가 배 타고 왔어")
s.ev(0.12, "the leaf touches the boards", "soft leaf bump on wood")

# ================================================================== 12  "Who sent it?"
s = Shot(12)
wh, se = s.w(9, 0), s.w(9, 1)
shot(12, [(9, 0, 2)], [(0, (-8.0, -14.2, 2.8, 0, 12, 15.6))], {"tori": (-10.55, -14.8, -12), "mellow": sit(14), "nubi": (-7.85, -19.45, 0)},
     {"tori": [(0, "letdown"), (0.20, "gasp"), (wh - 0.02, "amazed_talk"), (se + 0.1, "curious_talk"), (s.e(9) + 0.03, "amazed")], "mellow": [(0, "happy"), (wh + 0.3, "touched")], "nubi": [(0, "curious"), (wh + 0.35, "bright")]},
     [LOOK("tori", "prop:boat_strawberry", 0, wh + 0.05, only="eyes"), LOOK("tori", "camera", wh + 0.1, se + 0.1), LOOK("tori", (-3.0, 3.0, 2.6), se + 0.14), HANDS("tori", (0, "shy"), (0.09, "cheeks", 0.24), (se - 0.14, "shrug", 0.28)), MOVE("tori", head_nod=[[0, 3], [0.04, 4], [0.28, -9], [se, -6], [s.len, -5]], torso_pitch=[[0, 6], [0.04, 7], [0.28, -6], [se, -4], [se + 0.3, 3]], head_tilt=[[0, 0], [se - 0.12, 0], [se + 0.18, 13]]), HOP("tori", 0.18, 0.08),
      LOOK("mellow", "tori", 0), LOOK("nubi", "prop:boat_strawberry", 0, wh + 0.5), LOOK("nubi", "tori", wh + 0.55)],
     [BUNDLE, AT("strawberry", -6.2, -12.75, 20)], rainy=dict(one_brow={"tori": ASK(se + 0.1, 1.6)}, clear=[(-6.2, -12.75, 0.5)]), ko="위에서 28도 · 가만히", why="토리 얼굴이 활짝 열린다: 누가 보냈지?")
s.ev(0.10, "her face brightens", "one light bell (main)")

# ================================================================== 13  "Me! The basket's too heavy."
s = Shot(13)
me, he = s.w(10, 0), s.w(10, 4)
shot(13, [(10, 0, 4)], [(0, (-0.3, -1.1, 2.1, 90, 8, 13.0)), (s.len, (-0.3, -1.1, 2.1, 90, 8, 12.2))], {"pado": (0.0, -1.95, 92)},
     {"pado": [(0, "joy_open"), (me + 0.02, "excited_talk"), (s.w(10, 1) - 0.06, "amused_talk"), (he - 0.14, "puffed_talk"), (s.e(10, 4) + 0.03, "laugh_open")]},
     [HANDS("pado", (0, ((6, 84, -80, 18), "rest")), (me + 0.24, ((6, 66, -80, 4), "rest"), 0.16), (me + 0.44, ((6, 84, -80, 18), "rest"), 0.16), (s.w(10, 1) - 0.06, ("rest", (-16, 50, 0, 6)), 0.28), (s.w(10, 3) - 0.10, "droop", 0.28), (s.e(10, 4) - 0.02, "shrug", 0.28)), MOVE("pado", torso_roll=[[0, 0], [s.w(10, 1) - 0.06, 0], [s.w(10, 1) + 0.24, -6], [s.w(10, 3) - 0.1, -6], [he, 0]], torso_pitch=[[0, -4], [s.w(10, 3) - 0.1, 0], [he + 0.05, 13], [s.e(10, 4) - 0.02, 12], [s.e(10, 4) + 0.26, -5]], root_squash=[[0, 0], [s.w(10, 3) - 0.1, 0], [he + 0.05, 0.10], [s.e(10, 4) - 0.02, 0.10], [s.e(10, 4) + 0.2, -0.03], [s.e(10, 4) + 0.36, 0]], head_tilt=[[0, 4], [he, 0], [s.e(10, 4), 0], [s.e(10, 4) + 0.28, 10]]), NOD("pado", he, 8), HOP("pado", me + 0.05),
      LOOK("pado", (-9, -8, 3), 0), LOOK("pado", (*BK, 1.7), s.w(10, 1) + 0.02, s.w(10, 3) - 0.1, only="eyes")],
     [BASKET("picnic_basket_open"), AT("strawberry", *[round(v, 3) for v in R.at(st(-3.0, 1.0))[:2]], 10)], ko="집 쪽에서 · 천천히 다가간다", why="나야! 바구니가 너무 무거워서")
s.ev(s.w(10, 2) + 0.1, "he pats the basket", "one pat on willow")

# ================================================================== 14  "The rain helps!"
s = Shot(14)
ht = s.w(10, 7)
s14 = st(-2.6, 1.2)
shot(14, [(10, 5, 7)], [(0, (-2.9, -4.2, 1.9, -20, 22, 20.0))], {"pado": (0.9, 1.0, 168, {"torso.pitch": 8}), "mellow": sit(-10), "tori": (-11.3, -14.1, -30), "nubi": (-9.9, -18.5, -10)},
     {"pado": [(0, "proud_talk"), (ht, "excited_talk"), (s.e(10) + 0.03, "beam")], "mellow": [(0, "happy"), (ht + 0.40, "touched")], "tori": [(0, "amazed"), (ht + 0.25, "delight")], "nubi": [(0, "amazed"), (ht + 0.45, "bright")]},
     [HANDS("pado", (0, ("give", "rest")), (ht - 0.06, "open", 0.28)), HANDS("tori", (0, "shy"), (ht + 0.2, "cheeks", 0.28)), LOOK("pado", "prop:boat_strawberry", 0), LOOK("tori", "pado", 0), LOOK("mellow", "pado", 0), LOOK("nubi", "pado", 0), HOP("tori", ht + 0.3)],
     [BOAT("strawberry", [[0, s14, 0], [0.20, s14 + 0.1, 0], [s.len, s14 + 4.6, -14, 1]])], ko="파도 어깨 너머 · 가만히", why="빗물이 잎 배를 집까지 데려간다")
s.ev(0.2, "the leaf slides off", "soft slide into the water")

# ================================================================== 15  "Pado, can I send..."   the turn
s = Shot(15)
ca, sd = s.w(11, 1), s.w(11, 3)
dr = max(ca + 0.15, min(0.90, s.len - 0.9)) - 0.15
shot(15, [(11, 0, 3)], [(0, (-9.1, -14.6, 2.85, -24, 5, 12.0)), (s.len, (-9.1, -14.6, 2.85, -24, 5, 11.6))], {"tori": (-9.9, -14.3, -26), "nubi": (*NUBI_DOOR, -14)},
     {"tori": [(0, "excited_talk"), (ca - 0.30, "curious_talk"), (dr + 0.08, "amazed_talk"), (dr + 0.38, "bright")], "nubi": [(0, "curious"), (dr + 0.15, "delight")]},
     [HOP("tori", 0.10), HANDS("tori", (0, ((8, 84, 0, 8), "rest")), (ca - 0.52, ((62, 34, 0, 8), "rest"), 0.34), (dr + 0.30, ((62, 34, 0, 14), "me"), 0.28)), MOVE("tori", torso_pitch=[[0, 2], [ca + 0.2, 6], [s.len - 0.3, 5], [s.len, 11]], head_tilt=[[0, 0], [dr + 0.1, 0], [dr + 0.4, 12]]), LOOK("tori", (-4, 2.5, 3), 0), EYES("tori", -20, -10, dr - 0.25, dr + 0.5),
      LOOK("nubi", "tori", 0)], [BUNDLE], ko="가까이 · 아주 천천히 다가간다", why="손바닥에 빗방울 둘. 저절로 웃는다", rainy=dict(palm_drops=[["tori", -1, [dr, dr + 0.2]]], one_brow={"tori": ASK(ca, -1.6, dr - 0.1)}))
s.ev(dr, "a drop in her hand", "drop on a palm"), s.ev(dr + 0.2, "and another", "second drop")

# ================================================================== 16  "one?"   feet
s = Shot(16)
shot(16, [(11, 4, 4)], [(0, (-9.3, -13.3, 0.35, 74, 6, 3.3))], {"tori": (-9.5, -14.5, -6)}, {},
     [HANDS("tori", (0, "chin")), RUN("tori", [(-9.2, -11.9)], 0.0, 0.8, moving=True, verb="walk")], [BUNDLE], ko="발만, 땅 가까이 · 가만히", why="마른 나무에서 젖은 풀로 한 걸음", off=("tori",))
s.ev(0.15, "first wet step", "first small wet step (main)"), s.ev(0.4, "more steps", "quick light steps")

# ================================================================== 17  no words: her first boat
s = Shot(17)
go = 0.50
b17 = st(4.0, 3.7)
shot(17, [], [(0, (3.95, 2.7, 1.9, 8, 20, 11.0))], {"tori": (4.75, 2.95, -38, {"torso.pitch": 20})}, {"tori": [(0, "curious"), (go - 0.05, "bright"), (go + 0.35, "beam")]},
     [HANDS("tori", (0, ((52, 0, 30, 4), (52, 0, 30, 4))), (go - 0.02, "give", 0.2), (go + 0.34, "chin", 0.3)), MOVE("tori", torso_pitch=[[0, 20], [go, 21], [go + 0.35, -2]], head_nod=[[0, -6], [go, -6], [go + 0.4, -3], [s.len, -3]]), HOP("tori", go + 0.4), LOOK("tori", "prop:boat_slice", 0)],
     [BASKET("picnic_basket_open"), BOAT("slice", [[0, b17, 8], [go, b17, 0], [s.len, b17 + 2.6, 6, 1]], d=0.6), BOAT("strawberry", [[0, b17 + 4.4, 0, 1], [s.len, b17 + 8.4, 10]])], ko="위에서 20도 · 가만히", why="토리의 첫 배가 떠난다")
s.ev(go, "she lets the leaf go", "soft slide of the leaf")

# ================================================================== 18  "Coming, Mellow?"
s = Shot(18)
ml = s.w(12, 1)
shot(18, [(12, 0, 1)], [(0, (4.3, 2.4, 2.85, 105, 5, 8.0))], {"tori": (4.9, 2.6, 103)}, {"tori": [(0, "excited_talk"), (ml - 0.12, "kind_talk"), (s.e(12) + 0.03, "bright")]},
     [HANDS("tori", (0, ("rest", (52, 30, 20, 96))), (ml + 0.1, ("open", (52, 30, 20, 96)), 0.26)), NOD("tori", ml, -7), MOVE("tori", head_tilt=[[0, 0], [ml, 0], [ml + 0.25, 9]]), LOOK("tori", (-5, -14.9, 3), 0)], [], ko="집 쪽에서, 가까이 · 가만히", why="너도 올래?")

# ================================================================== 19  "I'll wait here."
s = Shot(19)
bump = max(s.e(13) + 0.05, s.len - 0.62)
p19 = st(-5.6, -12.9)
shot(19, [(13, 0, 2)], [(0, (-5.4, -14.5, 1.5, 16, 8, 8.5))], {"mellow": sit(-6)},
     {"mellow": [(0, "kind"), (s.w(13) - 0.02, "gentle_talk"), (bump + 0.02, "curious"), (bump + 0.32, "amused")]},
     [LOOK("mellow", (4.9, 2.6, 3), 0, bump), LOOK("mellow", "prop:boat_strawberry", bump + 0.04, bump + 0.20, only="eyes"), LOOK("mellow", "camera", bump + 0.22), HANDS("mellow", (0, "rest"), (s.w(13, 2) - 0.1, ("pat", "rest"), 0.28)), NOD("mellow", s.w(13, 1), 5), MOVE("mellow", head_tilt=[[0, 0], [bump + 0.2, 0], [bump + 0.4, 6]], lleg_foot=[[0, 0], [bump, 0], [bump + 0.08, -10], [bump + 0.3, 0]])],
     [{"prop": "leaf_boat_strawberry", "name": "kept", "pos": [-7.2, -14.6, D + 0.02], "yaw": 60.0}, BOAT("strawberry", [[0, p19 - 2.6, 0], [bump, p19, 12], [s.len, p19 - 0.15, 20]])], ko="낮고 가까이 · 가만히", why="난 기다릴게. 배가 발에 톡, 우리를 본다")
s.ev(bump, "the boat bumps his heel", "soft leaf bump (main)")

# ================================================================== 20  "Sail home, little boats!"
s = Shot(20)
C20 = T.SHOTS["water"][3]["cam"]
C20 = C20[:2] + (round(C20[2] + 0.13 * C20[5], 2),) + C20[3:]          # less empty grass under the boats
a20, v20 = 17.0, (28.4 - 17.0) / s.len
turns = (8, -14, 5, 12, -10, 16)
shot(20, [(14, 0, 3)], [(0, C20), (0.35, C20), (s.len - 0.1, T.SHOTS["water"][1]["cam"])], {"mellow": sit(6)}, {"mellow": [(0, "happy"), (0.9, "curious"), (1.45, "delight"), (2.1, "joy_open")]},
     [LOOK("mellow", "prop:boat0", 0), MOVE("mellow", torso_pitch=[[0, 0], [1.3, 4], [1.6, -3]]), HANDS("mellow", (0, "rest"), (1.5, "open", 0.35), (2.2, "chin", 0.3))],
     [BOAT(k, [[0, a20 - T.GAP[i], turns[i], 1], [s.len, a20 - T.GAP[i] + v20 * s.len, turns[i] - 6]], name="boat%d" % i, d=(0.10, -0.12, 0.05, 0.16, -0.15, 0.1)[i]) for i, k in enumerate(T.LINE6)], ko="배 옆을 낮게 따라가다 위로", why="여섯 배가 굽이를 돌아 집으로")
s.ev(0.6, "the first boat meets a pebble", "one tiny bump, trickle with glints, music lifts")

# ================================================================== 21  "Wait..."   the empty basket
s = Shot(21)
US = {"tori": (4.05, 1.55, to(4.05, 1.55, *BK)), "nubi": (2.0, -2.45, 0), "pado": (-0.75, 1.15, to(-0.75, 1.15, *BK))}
shot(21, [(15, 0, 0)], [(0, (*BK, 0.9, 0, 70, 6.2))], {n: (*v, {"torso.pitch": 0}) for n, v in {"tori": (5.9, 1.9, to(5.9, 1.9, *BK)), "nubi": (1.8, -5.6, 0), "pado": (-2.5, 1.5, to(-2.5, 1.5, *BK))}.items()}, {"nubi": [(0, "curious"), (s.w(15) - 0.05, "confused")]}, [HANDS(n, (0, "give")) for n in US] + [LOOK(n, (*BK, 0.5), 0) for n in US],
     [BASKET("picnic_basket_empty")], ko="바로 위에서 · 가만히", why="텅 비었다", off=("tori", "pado"))
s.ev(0.05, "hands on the rim", "basket creak, music stops")

# ================================================================== 22  "who has the food?"
s = Shot(22)
wo, fo = s.w(15, 1), s.w(15, 4)
al = s.len - 0.30
shot(22, [(15, 1, 4)], [(0, (-0.2, -1.2, 3.0, 22, 8, 17.0))], {"tori": (4.3, -3.9, 14, {"torso.pitch": 8}), "nubi": (0.5, -3.7, 20, {"torso.pitch": 8}), "pado": (-2.9, -3.3, 30, {"torso.pitch": 8})},
     {"nubi": [(0, "confused"), (wo - 0.06, "curious_talk"), (wo + 0.25, "amazed_talk"), (al + 0.05, "delight")], "tori": [(0, "blank"), (wo + 0.25, "curious"), (al + 0.04, "amazed")], "pado": [(0, "amazed"), (wo + 0.35, "confused"), (al + 0.09, "amused")]},
     [LOOK("nubi", (*BK, 0.8), 0, wo - 0.1, only="eyes"), LOOK("nubi", "camera", wo, fo), LOOK("tori", "nubi", wo + 0.1, al, only="eyes"), LOOK("pado", "nubi", wo + 0.25, al)] + [LOOK(n, (-7, -14, 3), al + q) for n, q in (("nubi", 0.0), ("tori", 0.04), ("pado", 0.08))]
     + [HANDS("nubi", (0, "give"), (wo - 0.05, ("hold", "think"), 0.28)), HANDS("tori", (0, "give"), (wo + 0.3, "shrug", 0.26)), HANDS("pado", (0, "give"), (wo + 0.4, "shrug", 0.26)), NOD("nubi", wo, -7), MOVE("nubi", head_tilt=[[0, -6], [wo + 0.1, 8]])], [BASKET("picnic_basket_empty")],
     rainy=dict(one_brow={"nubi": ASK(wo, 1.8, al), "tori": ASK(wo + 0.3, -1.6, al)}), ko="바구니 너머 낮게 · 가만히", why="그럼... 누구한테 다 갔지?")

# ================================================================== 23  "Mellow!"   they run
s = Shot(23)
ca = s.w(16, 0)
b23 = st(-2.2, 1.4)
shot(23, [(16, 0, 0)], [(0, (-3.0, -2.8, 5.2, 115, 9, 18.8)), (0.45, (-3.0, -2.8, 5.2, 115, 9, 18.8)), (s.len, (-3.55, -5.05, 4.9, 115, 9, 19.3))], {"tori": (-0.9, 2.6, 115), "nubi": (1.2, -0.9, 115), "pado": (0.6, -4.6, 115)},
     {"tori": [(0, "delight"), (ca - 0.05, "laugh_open"), (s.e(16) + 0.1, "joy_open")], "nubi": [(0, "amazed"), (ca, "excited_talk"), (s.e(16) + 0.15, "grin_open")], "pado": [(0, "amused"), (ca - 0.02, "joy_open"), (s.e(16) + 0.25, "happy_open")]},
     [HANDS("tori", (0, "rest"), (ca - 0.08, "up", 0.22), (0.50, "run", 0.24)), HANDS("nubi", (0, "belly"), (ca - 0.02, "shrug", 0.26), (0.56, "run", 0.24)), HANDS("pado", (0, "rest"), (ca + 0.04, "open", 0.24), (0.56, "run", 0.24)), HOP("tori", ca + 0.06, 0.07), HOP("nubi", ca + 0.14, 0.06), HOP("pado", ca + 0.2, 0.06),
      RUN("tori", [(-2.5, -0.4), (-4.4, -3.4)], 0.45, 0.6, moving=False), RUN("nubi", [(-0.4, -4.0), (-2.4, -7.0)], 0.50, 0.40, moving=False), RUN("pado", [(-1.0, -7.4), (-3.0, -10.4)], 0.50, 0.46, moving=False)] + [LOOK(n, (-5, -14.9, 3), 0) for n in ("tori", "nubi", "pado")],
     [BOAT("strawberry", [[0, b23, 0, 1], [s.len, b23 + 0.9, 150]], name="late")], ko="집 쪽에서 · 앞서 물러난다", why="멜로우! 셋이 웃으며 뛴다. 늦은 딸기 배가 빙글 돈다")
for q, c in zip((1.15, 1.35, 1.65), ("first", "second", "third")):
    s.ev(min(q, s.len - 0.1), "the %s foot in the water" % c, "light splash")

# ================================================================== 24  "The picnic is ready."   four plates   (picture test)
s = Shot(24)
x24 = T.SHOTS["porch"][1]
pi, rd = s.w(17, 1), s.w(17, 3)
up = 0.85                                                       # all four plates are free from here: at least 1.2 s
low = (x24["cam"][0], x24["cam"][1], 1.1, -4, 19, 20.5, 34)
bk24 = {n: tuple(x24["who"][n][:2]) + (x24["who"][n][3],) for n in ("tori", "nubi", "pado")}
shot(24, [(17, 0, 3)], [(0, low), (up, x24["cam"]), (s.len, x24["cam"])], dict({n: (*v, {"head.nod": 4}) for n, v in bk24.items()}, mellow=(-5.0, MEL[1], x24["who"]["mellow"][3], SIT)),
     {"mellow": [(0, "kind"), (s.w(17) - 0.03, "gentle_talk"), (rd - 0.12, "kind_talk"), (s.e(17) + 0.04, "touched")], "tori": [(0, "joy_open"), (0.5, "gasp"), (0.95, "bright")], "nubi": [(0, "joy_open"), (0.6, "amazed")], "pado": [(0, "joy_open"), (0.7, "delight")]},
     [HANDS("mellow", (0, "rest"), (pi - 0.08, ((62, 20, -20, 0), "rest"), 0.34)), LOOK("mellow", "tori", 0, pi), LOOK("mellow", (-8.2, -5, 3.5), pi + 0.05), NOD("mellow", rd, 6)]
     + [LOOK(n, (-9, -16.6, 0.6), 0) for n in bk24] + [MOVE(n, torso_pitch=[[0, -9], [0.16, 5], [0.36, 0]], root_squash=[[0, 0.02], [0.14, 0.07], [0.34, 0]]) for n in bk24] + [HANDS("tori", (0, "run"), (up - 0.1, "cheeks", 0.3)), HANDS("nubi", (0, "run"), (up, "rest", 0.3)), HANDS("pado", (0, "run"), (up + 0.05, "open", 0.3))],
     LAID(), rainy=dict(clear=[list(q) for q in x24.get("clear", ())]), ko="셋의 뒤에서 위로 올라간다", why="접시가 넷! 멜로우가 다 차려 놓았다")
s.ev(0.1, "the steps stop", "three steps stop"), s.ev(up, "all four plates are seen", "one warm chord (main)")

# ================================================================== 25  "You saved some for us!"
s = Shot(25)
yo, us = s.w(18, 0), s.w(18, 4)
sm25 = min(us + 0.42, s.len - 0.45)
shot(25, [(18, 0, 4)], [(0, (-7.0, -15.2, 2.35, 10, 9, 13.8))], {"tori": (-8.7, -18.9, -42), "mellow": sit(20, head_turn=6)},
     {"tori": [(0, "amazed"), (yo - 0.02, "amazed_talk"), (s.w(18, 1), "touched"), (us - 0.14, "excited_talk"), (s.e(18) + 0.04, "touched")], "mellow": [(0, "happy"), (s.w(18, 1) + 0.3, "shy_smile"), (sm25, "touched")]},
     [HANDS("tori", (0, "open"), (s.w(18, 1) - 0.1, ((42, 0, 40, 78), (42, 0, 40, 78)), 0.3)), NOD("tori", us, 8), MOVE("tori", torso_pitch=[[0, 4], [us, 4], [us + 0.2, 8]], head_tilt=[[0, 0], [us + 0.2, 7]]), LOOK("tori", (-7.5, -15.5, 0.6), 0, yo + 0.25), LOOK("tori", "mellow", yo + 0.3), LOOK("mellow", "tori", 0), MOVE("mellow", head_tilt=[[0, 0], [sm25 - 0.05, 0], [sm25 + 0.3, -10]])],
     LAID(), ko="두 얼굴 · 가만히", why="우리 것도 다 챙겨 놨네! 멜로우가 가만히 웃는다")

# ================================================================== 26  "I only ate one."
s = Shot(26)
on1 = s.w(19, 3)
shot(26, [(19, 0, 3)], [(0, (-5.25, -14.4, 2.75, 18, 5, 7.0))], {"mellow": sit(-14)},
     {"mellow": [(0, "shy_smile"), (s.w(19) - 0.02, "shy_talk"), (on1 - 0.10, "gentle_talk"), (s.e(19) + 0.05, "shy_smile"), (s.e(19) + 0.55, "amused"), (s.len - 0.35, "laugh_open")]},
     [HANDS("mellow", (0, ("rest", "belly")), (on1 - 0.42, ((44, 50, -60, 30), "belly"), 0.32)), MOVE("mellow", head_tilt=[[0, 4], [s.w(19, 2), 4], [on1 + 0.1, 14]], head_nod=[[0, 3], [on1 + 0.1, 1]], root_squash=[[0, 0], [s.w(19, 2), 0], [on1, 0.05], [s.e(19) + 0.5, 0.05], [s.e(19) + 0.7, 0]]), LOOK("mellow", "camera", 0, on1 - 0.26), EYES("mellow", -18, -8, on1 - 0.24, on1 + 0.26), LOOK("mellow", "camera", on1 + 0.28), MOVE("mellow", head_turn=[[0, 0], [on1 - 0.26, 0], [on1 - 0.02, 24], [on1 + 0.28, 24], [on1 + 0.52, 0]])],
     LAID(), ko="얼굴과 손 가까이 · 가만히", why="손을 펴니 딸기 꼭지 하나", rainy=dict(fruit=[dict(who="mellow", side=-1, lift=0.30, ahead=0.34, tip=-58.0, prop="strawberry_top", **{"from": on1 - 0.28})]))
s.ev(on1, "the hand opens", "tiny soft tap"), s.ev(s.len - 0.5, "the others laugh beside the picture", "short warm laugh without words")

# ================================================================== 27  "I hope it rains"
s = Shot(27)
rn = s.w(20, 3)
shot(27, [(20, 0, 3)], [(0, (-7.3, -18.6, 3.0, -16, 4, 9.2)), (s.len, (-7.3, -18.6, 3.0, -16, 4, 8.5))], {"tori": (-7.5, -19.5, 10)}, {"tori": [(0, "laugh_open"), (s.w(20) - 0.02, "proud_talk"), (rn - 0.12, "excited_talk"), (s.e(20, 3) + 0.04, "beam")]},
     [HANDS("tori", (0, ("carry", "rest")), (s.w(20, 1) - 0.05, ((52, 30, 0, 36), "me"), 0.34)), MOVE("tori", root_squash=[[0, 0], [s.w(20, 1), 0.04], [s.w(20, 1) + 0.2, -0.03], [rn + 0.3, 0]], head_tilt=[[0, 0], [s.w(20, 1), 0], [s.w(20, 1) + 0.3, 8], [rn, 3]]), NOD("tori", rn, 8), LOOK("tori", "camera", 0, rn - 0.1), LOOK("tori", (-9.0, -6, 5), rn - 0.05, s.e(20, 3) + 0.05)],
     LAID(full=("leaf_plate_slice_xl", "leaf_plate_slice_xl", "leaf_plate_berry_xl", "leaf_plate_full_xl")), ko="가까이 · 천천히 다가간다", why="또 비 오면 좋겠다", rainy=dict(fruit=[dict(who="tori", side=-1, prop="strawberry_held")]))

# ================================================================== 28  "next time!"   the last picture   (picture test)
s = Shot(28)
x28 = T.SHOTS["porch"][2]
nx, ti = s.w(20, 4), s.w(20, 5)
bp = min(ti + 0.95, s.len - 1.3)                                # the last boat; after it 1.3 s of happy faces
c28 = x28["cam"]
c28 = c28[:2] + (5.0, 0, 8) + c28[5:]
near28 = c28[:5] + (c28[5] - 1.2,) + c28[6:]
W28 = {n: tuple(v[:2]) + (v[3], {k: q for k, q in v[4].items() if k != "root.ground" and not k.startswith(("larm", "rarm"))}) for n, v in x28["who"].items()}
for _n, _dx in (("mellow", 0.10), ("nubi", -0.04), ("pado", -0.10)):      # 4 % between all the faces
    W28[_n] = (round(W28[_n][0] + _dx, 3),) + W28[_n][1:]
p28 = st(-6.0, -12.75)
shot(28, [(20, 4, 5)], [(0, near28), (s.len - 0.5, c28)], W28,
     {"tori": [(0, "excited_talk"), (ti - 0.05, "proud_talk"), (s.e(20) + 0.04, "beam"), (bp + 0.30, "amazed"), (bp + 0.62, "laugh_open")], "nubi": [(0, "happy_open"), (ti + 0.2, "laugh_open"), (bp + 0.38, "curious"), (bp + 0.72, "joy_open")],
      "pado": [(0, "amused"), (ti + 0.3, "joy_open"), (bp + 0.32, "gasp"), (bp + 0.66, "amused")], "mellow": [(0, "touched"), (bp + 0.08, "gasp"), (bp + 0.50, "kind"), (bp + 0.85, "amused")]},
     [HANDS("tori", (0, ((48, 24, 0, 40), "rest")), (ti - 0.12, ((60, 26, 0, 40), "rest"), 0.28)), HANDS("nubi", (0, "hold")), HANDS("pado", (0, ((72, 6, 10, 40), "rest")), (ti + 0.2, ("lift", "rest"), 0.28)), HANDS("mellow", (0, "rest"), (bp + 0.5, ("rest", "chin"), 0.3)),
      HOP("pado", ti + 0.25), HOP("tori", ti), HOP("nubi", ti + 0.2), LOOK("tori", "camera", 0, bp + 0.25), LOOK("nubi", "tori", 0, ti + 0.5, only="eyes"), LOOK("nubi", "camera", ti + 0.55, bp + 0.3), LOOK("pado", "tori", 0, bp + 0.25), LOOK("mellow", "tori", 0, bp, only="eyes"), LOOK("mellow", "prop:boat_strawberry", bp + 0.05, bp + 0.7), LOOK("mellow", "camera", bp + 0.75),
      MOVE("mellow", lleg_foot=[[0, 0], [bp, 0], [bp + 0.08, -10], [bp + 0.3, 0]])] + [LOOK(n, "mellow", bp + 0.28) for n in ("tori", "nubi", "pado")] + [NOD(n, bp + q, -6) for n, q in (("tori", 0.75), ("nubi", 0.85), ("pado", 0.80))],
     [dict(prop=p["prop"], pos=[round(v, 3) for v in p["pos"]], yaw=p["yaw"]) for p in x28["props"] if "boat" not in p["prop"]] + [BOAT("strawberry", [[0, p28 - 4.2, -40], [bp, p28, 20], [s.len, p28 - 0.1, 26]])], ko="앞 · 천천히 물러난다", why="넷이 과일을 들고, 마지막 딸기 배가 발에 톡",
     rainy=dict(clear=[list(q) for q in x28.get("clear", ())], fruit=[dict(who="tori", side=-1, prop="strawberry_held"), dict(who="nubi", side=0, prop="orange_slice_held", lift=-0.15, ahead=0.12), dict(who="pado", side=-1, prop="strawberry_held")]))
s.ev(bp, "the last boat bumps Mellow's heel", "soft leaf bump, last notes over the rain")


# ------------------------------------------------------------------ write and check
def layout():
    """the faces' places in the first and the last camera of every shot, in parts of the picture: cut off, touching, too low?"""
    import heights
    import sparkly_layout as L
    wide = dict(tori=1.12, nubi=1.12, mellow=1.38, pado=1.5)
    bad = []
    for b, n in zip(beats, CHECK):
        if n in (4, 5, 16, 21, 23):                              # runs, feet, straight down: looked at in the drawn film
            continue
        view, place, _ = CHECK[n]
        c = L.cam_dict(cam(view[-1][1]))
        box = {}
        for who, (x, y, yaw, *j) in place.items():
            lo, hi = heights.head_box(who, 1.0)
            z = (D if R.in_porch(x, y, 0.25) else 0.0) - (0.9 if j and "lleg.swing" in j[0] and j[0]["lleg.swing"] > 60 else 0.0)
            a = math.radians(cam(view[-1][1])["az"])
            u, v = zip(*[L.project(c, (x + s_ * wide[who] * math.cos(a), y + s_ * wide[who] * math.sin(a), z + h)) for s_ in (-1, 1) for h in (lo[2], hi[2] * 0.97)])
            box[who] = (min(u), max(u), min(v), max(v))
            if not (0.015 < box[who][0] and box[who][1] < 0.985) and not (n in (9, 11, 12, 15) and who == "nubi"):
                bad.append("%d: %s's face is cut (%.2f to %.2f)" % (n, who, *box[who][:2]))
            if box[who][3] > 0.73 and n not in (24,):
                bad.append("%d: %s's chin is low (%.2f)" % (n, who, box[who][3]))
        ns = sorted(box)
        for i, p in enumerate(ns):
            for q in ns[i + 1:]:
                A, B_ = box[p], box[q]
                if max(A[0], B_[0]) - min(A[1], B_[1]) < 0.035 and min(A[3], B_[3]) > max(A[2], B_[2]):
                    bad.append("%d: %s and %s %.3f apart" % (n, p, q, max(A[0], B_[0]) - min(A[1], B_[1])))
    return bad


if __name__ == "__main__":
    plan = {"title": "The Picnic Came by Boat!", "avatars": "assets/avatars_film7", "cast": {n: n for n in ("tori", "nubi", "mellow", "pado")}, "heights": True, "acting": {"listen": False}, "motion": "smooth",
            "kids_look": "toon3d", "look": "toon3d", "dof": -1, "arm_table": True, "beats": beats}
    if os.path.exists(os.path.join(CLIP, "lips.json")):
        plan.update(lips="lips.json", lips_clean={"shut": []})
    got = " ".join(b["text"] for b in beats).split()
    assert got == WORDS, [(i, a, b) for i, (a, b) in enumerate(zip(got, WORDS)) if a != b][:3]
    json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    with open(os.path.join(CLIP, "picture_events.tsv"), "w") as fh:
        fh.write("time_s\tshot\tpicture event\tsound it wants\n" + "".join("%.3f\t%d\t%s\t%s\n" % v for v in sorted(EVENTS)))
    print("plan: %d shots, %.2f s%s" % (len(beats), TM["duration"], ", times of the shot plan (no voices yet)" if TM.get("provisional") else ""), " ".join("%d:%.2f" % (n, CUT[n + 1] - CUT[n]) for n in range(1, 29)))
    import propinfo
    miss = sorted({p["prop"] for b in beats for p in b["props"] + b["rainy"].get("fruit", []) if p["prop"] not in propinfo.PROPS})
    print("props still to make:", ", ".join(miss) or "none")
    print("\n".join(layout()) or "layout: every face whole and apart")
    if "--check" in sys.argv:                                     # bakes every shot once without Blender
        import plan_story
        P = plan_story.Plan(CLIP)
        for i in range(len(beats)):
            d = plan_story.build_beat(P, i).bake(FPS)
            print("  shot %d: %d frames" % (i + 1, len(d["frames"])), flush=True)
