"""Film 6 "The Sparkly Footprints": writes bounce/clips/sparkly_footprints/plan.json, captions.json and picture_events.tsv.
    python3 studio/reviews/sparkly/mkplan.py [folder]      a folder: the same files there, the film's own plan stays (tests while the preview draws)
One beat = one shot, numbered as in the storyboard (21 is out). Every time hangs on a spoken word of timings.json: w(line, word) and e(line, word) are
seconds of the film (line numbers of dialogue.md, 2..23), s.w / s.e seconds of the shot. In the picture s = studs to the right, d = toward the camera,
from the shot's org point; yaw 0 faces the camera, + turns to the right of the picture (scenes/sparkly_layout.py)."""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves")]
os.environ.pop("SPARK", None)
import sparkly as SP  # noqa: E402
import sparkly_layout as L  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "sparkly_footprints")
OUT = os.path.abspath(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else CLIP
FPS, PRE = 24, 0.05
TM = json.load(open(os.path.join(CLIP, "timings.json"), encoding="utf8"))
VL = json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"]
WORDS, TIMES = TM["words"], TM["times"]
W0, _k = {}, 0
for _l in VL:
    W0[_l["line"]] = (_k, len(_l["text"].split()))
    _k += len(_l["text"].split())
assert _k == len(WORDS), "script words"
w = lambda n, k=0: TIMES[W0[n][0] + k][0]                     # noqa: E731
e = lambda n, k=-1: TIMES[W0[n][0] + (k if k >= 0 else W0[n][1] - 1)][1]      # noqa: E731
NUMS = [n for n in range(1, 27) if n != 21]
CUT = {1: 0.0, 2: e(2) + 0.25, 3: e(3) + 0.17, 4: w(4, 2) - 0.16, 5: w(5, 3) - 0.15, 6: w(6) - 0.10, 7: e(6) + 0.09, 8: w(7) - 0.05, 9: w(8) - 0.11, 10: w(9) - 0.27,
       11: e(9) + 0.43, 12: e(10) + 0.17, 13: w(12) - 0.60, 14: w(13) - 0.07, 15: w(14, 1) - 0.07, 16: w(15) - 0.39, 17: e(15) + 0.20, 18: w(17) - 0.04, 19: w(18) - 0.13,
       20: w(19) - 0.13, 22: w(20) - 0.16, 23: e(20) + 0.54, 24: w(21, 3) - 0.14, 25: e(22, 1) - 0.16, 26: w(23) - 0.07, 27: TM["duration"]}
CUT = {n: round(round(t * FPS) / FPS, 4) for n, t in CUT.items()}
END = {n: CUT[m] for n, m in zip(NUMS, NUMS[1:] + [27])}
BELLS = (0.25, 0.917, 1.583)                                 # seconds of the three opening bells = the three lights
RINGS = (41.75, 42.083, 42.417, 42.75)                       # the tree's four rings (tree bells)
beats, EVENTS = [], []
HIP = 0.042                                                  # a lean turns the whole friend: studs his hips go for one degree


class Shot:
    def __init__(self, n):
        self.n, self.t0, self.len = n, CUT[n], END[n] - CUT[n]
        self.f = lambda t: round(t - self.t0, 3)
        self.w = lambda ln, k=0: round(w(ln, k) - self.t0, 3)
        self.e = lambda ln, k=-1: round(e(ln, k) - self.t0, 3)

    def ev(self, t, what, sound):
        """a picture event that wants a sound: t in seconds of the shot"""
        EVENTS.append((round(self.t0 + t, 3), self.n, what, sound))


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def F(who, face, at=0.0):
    return {"who": who, "do": "face", "face": face, "at": round(at, 3)}


def LOOK(who, target, at=0.0, until=9.0, **k):
    if isinstance(target, tuple):
        target = [round(v, 3) for v in target]
    return dict({"who": who, "do": "look_at", "target": target, "at": round(at, 3), "until": round(until, 3)}, **k)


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


# what the two hands do: (swing forward, raise outward, twist inward, elbow) of one arm; seen on all four friends, hands beside or under the face, never on it
ARMS = dict(
    rest=(4, 10, 0, 14),
    chin=(62, 0, 30, 75),                                     # both hands together under the chin: touched, asking nicely
    cheeks=(68, 6, 0, 76),                                   # a hand at each cheek: "ooh!", "oh dear!"
    shrug=(30, 42, -40, 70),                                  # open palms at the sides: "where?", "who?"
    ask=(38, 50, 0, 12),                                      # Tavi's shrug: bent elbows (70, and 45 too) push his skin through the sleeves
    think=(70, 0, 25, 95),                                    # one hand under the chin (the other one: hold)
    hold=(25, 0, 40, 60),                                     # the forearm across the belly
    me=(50, 0, 34, 100),                                      # a hand on his own chest
    belly=(40, 0, 40, 60),                                    # both hands on the belly: a laugh; for Tavi also "chin" (his long snout covers hands held higher)
    shy=(30, 0, 45, 45),                                      # hands together low before him: caught
    open=(45, 45, 0, 15),                                     # arms wide open to the front: "look!", "for you!"
    give=(58, 8, 0, 18),                                      # one arm forward, palm open
    up=(8, 84, 0, 6),                                         # thrown out and up at the sides: a cheer (from 100 on the hands touch the cheeks)
    droop=(8, 0, 20, 4))                                      # hanging, shoulders in: let down


def HANDS(who, *keys):
    """the hands of a friend for a whole shot: (second, pose[, seconds it takes]); pose = a name of ARMS or (left, right), each a name or four numbers.
    Every change starts with a small move the other way, goes a little too far and settles"""
    both = lambda q: [ARMS[v] if isinstance(v, str) else v for v in ((q, q) if isinstance(q, str) else q)]      # noqa: E731
    now = both(keys[0][1])
    ch = {"%s_%s" % (a, c): [[0, now[i][k]]] for i, a in enumerate(("larm", "rarm")) for k, c in enumerate(("swing", "raise", "twist", "elbow"))}
    for t, pose, *d in keys[1:]:
        d, new = d[0] if d else 0.28, both(pose)
        for i, a in enumerate(("larm", "rarm")):
            for k, c in enumerate(("swing", "raise", "twist", "elbow")):
                u, v = now[i][k], new[i][k]
                ks = ch["%s_%s" % (a, c)]
                while len(ks) > 1 and ks[-1][0] > t - 0.11:          # the next pose starts before this one has settled
                    ks.pop()
                ks += [[max(0.02, t - 0.09), u], [max(0.04, t), u - 0.05 * (v - u)], [t + d, v + 0.07 * (v - u)], [t + d + 0.16, v]]
        now = new
    return MOVE(who, **ch)


def WALK(who, sh, to, at=0.0, **k):
    x, y = L.place(sh, *to)
    return dict({"who": who, "do": "walk", "to": [round(x, 3), round(y, 3)], "at": round(at, 3)}, **k)


def xy(sh, s, d):
    """a way in the picture as studs of the set"""
    a = math.radians(sh["az"])
    return -math.cos(a) * s - math.sin(a) * d, -math.sin(a) * s + math.cos(a) * d


SETTLE = {}                                                  # who -> steps whose lower sole is brought down to the snow (settle())


def legs_to(who, sh, yaw, keys, n, t, dur, leg=0.95, lead=0, lift=34):
    """small real steps (up to about 0.8 studs in two; a walk verb needs more room to stop and pops when it lets go): the body goes along keys [(u, s, d)] = ways from his place, n steps; the foot that carries stays where it is.
    Made for feet seen close. yaw: the way he faces in the set"""
    a = math.radians(yaw)
    P = [xy(sh, s, d) for _, s, d in keys]

    def body(u):
        for (u0, *_), (u1, *_), p, q in zip(keys, keys[1:], P, P[1:]):
            if u <= u1:
                k = ease((u - u0) / (u1 - u0))
                return p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k
        return P[-1]
    m, out = 32, {c: [] for c in ("root.x", "root.y", "lleg.swing", "rleg.swing", "lleg.knee", "rleg.knee", "lleg.raise", "rleg.raise", "lleg.foot", "rleg.foot")}
    for q in range(m + 1):
        u = q / m
        bx, by = body(u)
        out["root.x"].append([t + dur * u, bx])
        out["root.y"].append([t + dur * u, by])
        for i, lg in enumerate(("lleg", "rleg")):
            mine = [k for k in range(n) if (k + lead) % 2 == i]
            px, py, up = *body(0.0), 0.0
            for c, k in enumerate(mine):
                gx, gy = body(1.0 if c == len(mine) - 1 else min(1.0, (k + 2) / n))
                v = max(0.0, min(1.0, u * n - k))
                px, py = px + (gx - px) * ease(v), py + (gy - py) * ease(v)
                up += math.sin(math.pi * v) if 0 < v < 1 else 0.0
            rx, ry = px - bx, py - by
            fwd, side = -math.sin(a) * rx + math.cos(a) * ry, math.cos(a) * rx + math.sin(a) * ry
            out[lg + ".swing"].append([t + dur * u, math.degrees(math.atan2(fwd, leg)) + 30 * up])
            out[lg + ".raise"].append([t + dur * u, (-1 if i == 0 else 1) * math.degrees(math.atan2(side, leg))])
            out[lg + ".knee"].append([t + dur * u, lift * up])
            out[lg + ".foot"].append([t + dur * u, out[lg + ".swing"][-1][1] * up - lift * up])      # the lifted sole stays level
    SETTLE.setdefault(who, []).append((sh, t, t + dur))
    return MOVE(who, **{c.replace(".", "_"): ([[0, ks[0][1]]] if t > 0 and ks[0][0] > 0 else []) + ks for c, ks in out.items()})


def hops(who, sh, spots, lands, h=0.42, air=0.24, knee0=14):
    """two-footed hops: stands on spots[0] (s, d from his place), lands on spots[i] at lands[i - 1]; a true arc, a soft knee before and after.
    Feet move in the air only."""
    x, y, z, kn, sq = [], [], [], [[0, knee0]], [[0, 0.03 if knee0 else 0]]
    dip = -0.045 if knee0 else -0.02                                                 # bent knees lift the round soles a little: into the print
    p = xy(sh, *spots[0])
    x.append([0, p[0]]), y.append([0, p[1]]), z.append([0, dip])
    for to, t in zip(spots[1:], lands):
        q, up = xy(sh, *to), t - air
        x.append([up, p[0]]), y.append([up, p[1]]), z.append([up, dip])
        for k in range(1, 9):
            u = k / 8
            x.append([up + air * u, p[0] + (q[0] - p[0]) * u]), y.append([up + air * u, p[1] + (q[1] - p[1]) * u]), z.append([up + air * u, dip + 4 * h * u * (1 - u)])
        kn += [[up - 0.03, 22], [up + 0.06, 4], [t - 0.03, 10], [t + 0.07, 30]]
        sq += [[up - 0.02, 0.05], [up + 0.07, -0.05], [t - 0.02, -0.02], [t + 0.06, 0.08]]
        p = q
    clean = lambda ks: [k for i, k in enumerate(ks) if i == 0 or k[0] > ks[i - 1][0]]      # noqa: E731
    return MOVE(who, root_x=x, root_y=y, root_z=z, lleg_knee=clean(kn), rleg_knee=clean(kn), lleg_swing=[[t, v * 0.5] for t, v in clean(kn)],
                rleg_swing=[[t, v * 0.5] for t, v in clean(kn)], root_squash=clean(sq))


def cam(sh, k=1.0, **d):
    """the picture of sh in numbers; k < 1 = nearer, d = moved by"""
    c = L.camera(sh)
    c["dist"] *= k
    for q, v in d.items():
        c[q] += v
    return {q: round(v, 4) for q, v in c.items()}


def ON(t, v=1.0, rise=0.08):
    """a light that comes on at t: full within two pictures"""
    return [[0, 0.0], [round(max(0.001, t - 0.02), 3), 0.0], [round(t + 0.02, 3), v * 0.85], [round(t + rise, 3), v]]


def UP(t):
    """a lamp of the tree: starts with its bell and grows softly"""
    return [[0, 0.0], [round(t - 0.01, 3), 0.0], [round(t + 0.06, 3), 0.35], [round(t + 0.20, 3), 0.85], [round(t + 0.36, 3), 1.0]]


def shot(n, words, sh, do, spark, ko, why, view=None, faces=None, free=(), **kw):
    """sh: a layout shot of scenes/sparkly_layout.py (its "who" gives first places, turns, joints)"""
    s, place, pose = Shot(n), {}, []
    for who, v in L.people(sh).items():
        x, y, yaw, joints, face, z = v
        place[who] = [round(x, 3), round(y, 3), round(yaw, 2)]
        j = {k: q for k, q in joints.items() if k != "root.ground"}
        if z:
            j["root.z"] = z
        if "root.ground" in joints:
            j["root.ground"] = joints["root.ground"] - 1.0
        if j:
            pose.append(MOVE(who, **{k.replace(".", "_"): [[0, q]] for k, q in j.items()}))
    do = pose + do
    for who in place:
        for t, f in sorted((faces or {}).get(who, [(0.0, "happy")])):
            do.append(F(who, f, t))
        do.append({"who": who, "do": "eyes_open", "at": 0, "until": 9})
    free = set(free) | {d["who"] for d in do if d["do"] == "walk"}                  # a walk plants the feet itself, whatever the body does
    for d in [d for d in do if d["do"] == "curve" and d["who"] not in free]:      # a lean bends at the hips: legs turn back, hips stay over the feet
        a = math.radians(place[d["who"]][2])
        for c, lg, way in (("torso.pitch", (("lleg.swing", 1), ("rleg.swing", 1)), (-math.sin(a), math.cos(a))),
                           ("torso.roll", (("lleg.raise", -1), ("rleg.raise", 1)), (math.cos(a), math.sin(a)))):
            if c in d["ch"]:
                ch = {q: [[t, round(k * v, 3)] for t, v in d["ch"][c]] for q, k in lg}
                ch.update({r: [[t, round(HIP * v * q, 4)] for t, v in d["ch"][c]] for r, q in zip(("root.x", "root.y"), way)})
                do = do + [{"who": d["who"], "do": "curve", "at": d["at"], "ch": ch}]
    text = " ".join(" ".join(WORDS[W0[a][0] + p:W0[a][0] + q + 1]) for a, p, q in words)
    if words:
        start = "w0%+.4f" % (s.t0 - w(words[0][0], words[0][1]))
    else:
        start = "prev%+.4f" % (s.t0 - PREV[0])
    if words:
        PREV[0] = e(words[-1][0], words[-1][2])
    view = view or [(0, cam(sh))]
    spark = dict(spark, org=[round(v, 3) for v in sh["org"]], az=sh["az"], tree=sh.get("tree", True), branch=sh.get("branch", True), wood=sh.get("wood", True))
    if sh.get("heaps"):
        spark["heaps"] = [list(h) for h in sh["heaps"]]
    b = {"text": text, "start": start, "set": "sparkly_snow", "life": [0, 0], "place": place, "do": do,
         "shots": [{"name": "S%02d" % n, "ko": ko, "why": why, "at": 0, "view": [[round(t, 3), c] for t, c in view], "on": list(place)[:1], "ok": ["BACK", "EDGE", "TINY", "BLOCK", "CLOSE", "HEAD"]}],
         "sparkly": spark}
    if spark.get("evening"):
        b["look"] = L.EVE
    if n in (4, 7, 20, 23):                                  # feet, a far walk, backs: her brows are not seen, the drawn pictures stay
        b["brow_gain"] = {}
    b.update(kw)
    beats.append(b)
    LAYOUT[n] = sh
    STEPPED[n] = dict(SETTLE)
    SETTLE.clear()


UP_ = lambda who, v=0.03: {"lift": {who: v}}                 # noqa: E731   his brows lift a little on every stressed word (core/lipsync.py)
SOFT = lambda *who, **k: {"soft": dict({n: [[0, 1.0]] for n in who}, **k)}      # noqa: E731   brows up, inner ends highest (vice-president: nobody looks stern or sly)
RG = lambda *v: [[[0, q]] for q in v]                          # noqa: E731
HOLE = 0.135                                                 # the bag's hole where the story needs to see it
PREV, LAYOUT, STEPPED = [0.0], {}, {}
TR = SP.trail()
TR[8]["dent"] = True
P9 = TR[8]
L.P9 = P9
PETALS = SP.petals()
LEAVE_OUT = (11, 25, 35, 77, 125, 167)                        # these crossed the next print (pale rings cut through the gold): one of each pair is left out, its neighbours share the room
ROOM = 0.125                                                 # free snow between two prints of the flower: both rims (0.05 each) fit in


def _outline(p):
    a, m = math.radians(p["yaw"]), -1 if p["left"] else 1
    return [(p["x"] + x * m * math.cos(a) - y * math.sin(a), p["y"] + x * m * math.sin(a) + y * math.cos(a)) for x, y in SP.FEET[p["who"]]["outline"][::2]]


def spread(ps, out):
    """prints that stand too close in one row move apart along the row, a little each"""
    ps = [dict(p) for i, p in enumerate(ps) if i not in out]
    near = [(i, j) for i in range(len(ps)) for j in range(i + 1, len(ps)) if ps[i]["left"] == ps[j]["left"] and ps[i]["who"] == ps[j]["who"] and math.dist((ps[i]["x"], ps[i]["y"]), (ps[j]["x"], ps[j]["y"])) < 1.5]
    for _ in range(80):
        worst = 9.0
        O = [_outline(p) for p in ps]
        for i, j in near:
            g = min(math.dist(u, v) for u in O[i] for v in O[j])
            worst = min(worst, g)
            if g < ROOM:
                d = math.dist((ps[i]["x"], ps[i]["y"]), (ps[j]["x"], ps[j]["y"]))
                for c in "xy":
                    k = (ps[j][c] - ps[i][c]) / d * (ROOM + 0.01 - g) * 0.35
                    ps[i][c] -= k
                    ps[j][c] += k
        if worst >= ROOM - 0.005:
            break
    print("petals: nearest prints %.3f apart" % worst)
    return [dict(p, x=round(p["x"], 4), y=round(p["y"], 4)) for p in ps]


PETALS = spread(PETALS, LEAVE_OUT)
DAY = lambda lit=1.0, **k: dict({"prints": {"trail": TR}, "lit": {"trail": {"all": [[0, lit]]}}}, **k)      # noqa: E731
WOOD = dict(sun_az=178.0)                                      # looking back along the trail: the sun stands behind the camera
base = lambda g, i: dict(L.SHOTS[g][i])                        # noqa: E731
at_ = lambda p, sh, s, d: L.place(dict(org=p, az=sh["az"]), s, d)      # noqa: E731


def on(org, az, el, hp, feet, mid, who, fov=30, **k):
    return dict(org=org, az=az, el=el, fov=fov, hp=hp, feet=feet, mid=mid, who=who, **k)


# ================================================================== 1  three bells, "Ooh! Sparkly footprints!"
s = Shot(1)
sh = dict(base("prints1", 2), lit=1.0, hp=4.62, feet=0.765)
sh["who"] = dict(tavi=(-0.66, -3.45, 14, {"torso.pitch": 40, "head.nod": -24, "head.tilt": 7, "root.ground": 0.0, "lleg.swing": 40, "rleg.swing": 40, "lleg.knee": 80, "rleg.knee": 80}, "happy", -1.0))      # crouching: his face stays upright
PR1 = [dict(p) for p in TR[5:8]]
b3, up = BELLS[2], 2.14                                      # the nose comes in from the side, slowly: 0.8 s
S0 = xy(sh, -3.1, 0.4)
S1 = xy(sh, -0.95, 0.5)
shot(1, [(2, 0, 2)], sh,
     [MOVE("tavi", **{"root_" + q: [[0, S0[i]], [b3 - 0.25, S0[i]]] + [[b3 - 0.25 + (up - b3 + 0.25) * u / 8, S0[i] * (1 - ease(u / 8))] for u in range(1, 9)] for i, q in enumerate("xy")},
           head_turn=[[0, 20], [b3 + 0.25, 20], [up + 0.1, 0], [s.w(2, 1), 0], [s.w(2, 1) + 0.3, -9], [s.w(2, 2) + 0.15, 8], [s.len, 4]],
           head_tilt=[[0, 0], [s.w(2, 1) - 0.1, 0], [s.w(2, 1) + 0.25, 6], [s.w(2, 2), 5], [s.w(2, 2) + 0.35, -3], [s.len, -4]],
           head_nod=[[0, 3], [up, 3], [s.w(2, 0) - 0.06, 7], [s.w(2, 0) + 0.18, -2], [s.w(2, 1) - 0.12, 0], [s.w(2, 1) + 0.05, 2], [s.w(2, 1) + 0.25, 4], [s.w(2, 2), 8], [s.w(2, 2) + 0.25, 3], [s.len, 4]]),
      HANDS("tavi", (0, "rest"), (s.w(2, 0) - 0.05, "cheeks", 0.22), (s.w(2, 1) - 0.1, "chin", 0.3)),
      LOOK("tavi", (TR[7]["x"], TR[7]["y"], 0.0), 0, 2.72, only="eyes")],
     {"prints": {"trail": PR1}, "lit": {"trail": {str(q): ON(b) for q, b in enumerate(BELLS)}}, "no_spots": True,
      "burst": [[b, p["x"], p["y"], 0.05, 12, 0.8] for b, p in zip(BELLS, PR1)], "soft": {"tavi": [[0, 0.45]]}},
     "낮게, 발자국 길을 되돌아본다 · 가만히", "빈 눈밭. 종이 울릴 때마다 발자국이 하나씩 켜지고, 타비가 쏙", faces={"tavi": [(0, "amazed"), (s.w(2) - 0.08, "amazed_talk"), (s.w(2, 1) - 0.16, "excited_talk"), (s.e(2) + 0.02, "bright")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6, "mouth": {"tavi": {"shut": 1.0, "open": 1.2}}}, free=("tavi",), **WOOD)
for q, b in enumerate(BELLS):
    s.ev(b, "print %d lights, glitter" % (q + 1), "opening bell %d (main)" % (q + 1))
s.ev(up, "Tavi's face pops in", "quick breath, small snow puff")

# ================================================================== 2  "Moko! Lolo! Look!"
s = Shot(2)
sh = on((TR[7]["x"], TR[7]["y"]), -20, 7, 16.0, 0.80, 0.15, dict(tavi=(0.75, -1.9, -16, {}, "talk"), moko=(-3.0, -9.2, 10, {}, "happy"), lolo=(3.3, -12.5, -6, {}, "happy")))
shot(2, [(3, 0, 2)], sh,
     [MOVE("tavi", larm_raise=[[0, 40], [0.14, 92]] + [[0.14 + 0.19 * k, 92 if k % 2 == 0 else 66] for k in range(1, 9)] + [[s.w(3, 2) + 0.10, 40], [s.w(3, 2) + 0.26, 44]], larm_swing=[[0, 0], [s.w(3, 2) - 0.14, -6], [s.w(3, 2) + 0.12, 50], [s.w(3, 2) + 0.28, 46]], larm_elbow=[[0, 20], [0.2, 34], [s.w(3, 2) + 0.1, 4]],
           rarm_raise=[[0, 10], [s.w(3, 2) - 0.10, 20], [s.w(3, 2) + 0.14, 16]], rarm_swing=[[0, 0], [s.w(3, 2) - 0.10, 6], [s.w(3, 2) + 0.14, -14]], rarm_elbow=[[0, 12], [9, 12]],
           torso_roll=[[0, 0], [0.3, -6], [0.8, 5], [1.3, -5], [s.w(3, 2), 0]], torso_pitch=[[0, 0], [s.w(3, 2) - 0.14, -5], [s.w(3, 2) + 0.12, 10], [s.len, 8]], head_nod=[[0, 0], [s.w(3, 2) - 0.12, 0], [s.w(3, 2) + 0.12, -11], [s.len, -9]], head_tilt=[[0, 0], [s.w(3, 2) - 0.05, 0], [s.w(3, 2) + 0.2, 4], [s.len, 4]], root_squash=[[0, 0.06], [0.12, -0.05], [0.28, 0], [s.w(3, 1), 0.06], [s.w(3, 1) + 0.14, -0.05], [s.w(3, 1) + 0.3, 0], [s.w(3, 2) - 0.1, 0.06], [s.w(3, 2) + 0.06, -0.05], [s.w(3, 2) + 0.24, 0]]),
      LOOK("tavi", "moko", 0, s.w(3, 1)), LOOK("tavi", "lolo", s.w(3, 1), s.w(3, 2) - 0.03), LOOK("tavi", "camera", s.w(3, 2)),
      dict(WALK("moko", sh, (-3.3, -3.9), 0.0, through=True, pace=1.25), **{"from": "moving"}), dict(WALK("lolo", sh, (3.6, -7.4), 0.0, through=True, pace=0.9), **{"from": "moving"}),
      MOVE("lolo", head_nod=[[0, -20], [1.3, -24], [s.w(3, 2), -8], [s.w(3, 2) + 0.2, 0]], head_turn=[[0, -10], [1.0, 12], [1.6, 0]])],
     DAY(branch_side=-1), "가슴 높이 · 넓게 · 천천히 다가간다", "눈 숲이 보인다. 모코는 쿵쿵, 로로는 나무 꼭대기를 보며 온다",
     view=[(0, cam(sh)), (s.len, cam(sh, 0.94))], faces={"tavi": [(0, "excited_talk"), (s.e(3), "joy_open")],
     "moko": [(0, "happy"), (0.35, "bright"), (s.w(3, 2) + 0.1, "gasp")], "lolo": [(0, "happy"), (s.w(3, 1) + 0.35, "curious")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6, "mouth": {"tavi": {"shut": 1.0, "open": 1.2}}}, brow_gain={"tavi": [0.8, 0.3], "lolo": [1.7, 1.6]})
s.ev(0.1, "Moko's steps, nearer and nearer", "heavy crunch for each step; Lolo light and slow")

# ================================================================== 3  "Me? Haha!"
s = Shot(3)
sh = on((P9["x"], P9["y"]), 113.6 - 14, 9, 14.6, 0.82, 0.16, dict(moko=(-1.95, -1.1, 6, {}, "happy"), tavi=(2.55, -2.5, -8, {"torso.pitch": 8}, "happy")), tree=False)
land, me, ha = 0.62, s.w(4, 0), s.w(4, 1)
foot = P9
dx, dy = xy(sh, -0.5, -1.7)
shot(3, [(4, 0, 1)], sh,
     [legs_to("moko", sh, sh["az"] + 6, [(0, -0.05, -0.85), (1, 0, 0)], 2, 0.0, land, lift=70),
      MOVE("moko", root_squash=[[0, 0], [land - 0.03, 0], [land + 0.08, 0.10], [land + 0.26, -0.02], [land + 0.4, 0]],
           head_nod=[[0, 4], [land, 6], [land + 0.16, 15], [me - 0.02, 16], [me + 0.18, -5], [ha - 0.42, -2], [ha - 0.18, 16], [ha - 0.06, 15], [ha + 0.10, -12], [ha + 0.2, -6], [ha + 0.3, -12], [s.len, -8]],
                      torso_pitch=[[0, 2], [land, 4], [land + 0.15, 9], [me - 0.02, 9], [me + 0.22, -7], [ha - 0.42, -5], [ha - 0.18, 11], [ha - 0.06, 10], [ha + 0.1, -9], [s.len, -7]], torso_roll=[[0, 0], [ha, 0], [ha + 0.1, 4], [ha + 0.24, -4], [s.len, 2]]),
      HANDS("moko", (0, "rest"), (me - 0.10, ("rest", "me"), 0.22), (ha - 0.36, "belly", 0.26)),
      MOVE("moko", root_squash=[[0, 0], [ha - 0.34, 0], [ha - 0.14, 0.09], [ha + 0.06, -0.05], [ha + 0.16, 0.03], [ha + 0.26, -0.03], [s.len, 0.02]]),
      HANDS("tavi", (0, "rest"), (ha + 0.06, "belly", 0.24)),
      EYES("moko", 13, -7, land, me), LOOK("moko", "tavi", me, ha - 0.35, head=0.25, body=0), EYES("moko", 13, -7, ha - 0.35, ha - 0.02),
      MOVE("tavi", head_nod=[[0, 6], [land + 0.1, 14], [me, 10], [me + 0.25, 2], [s.len, 6]], head_turn=[[0, -8], [me, -8], [me + 0.3, -26]]), LOOK("tavi", (P9["x"], P9["y"], 1.5), 0, me, only="eyes"), LOOK("tavi", "moko", me + 0.05, only="eyes"),
      MOVE("moko", head_tilt=[[0, 0], [me - 0.1, 0], [me + 0.2, 16], [ha - 0.40, 14], [ha - 0.12, 0]]), MOVE("tavi", head_tilt=[[0, 0], [me + 0.3, 0], [me + 0.6, -10], [ha + 0.05, -10], [ha + 0.35, 8]])],
     DAY(burst=[], soft={"moko": [[0, 1.0], [me - 0.1, 1.0], [me + 0.1, 0.3], [s.len, 0.3]], "tavi": [[0, 2.3], [me, 2.3], [me + 0.4, 1.9]]}, one_brow={"moko": [[0, 0], [land + 0.1, 0], [land + 0.3, 1.1], [ha - 0.3, 1.1], [ha - 0.1, 0]], "tavi": [[0, 0]]}), "앞 · 가슴 높이 · 가만히", "내 건가? 모코가 쿵 서서 자기를 가리키고, 웃는다",
     faces={"moko": [(0, "happy"), (land + 0.1, "curious"), (me - 0.14, "curious_talk"), (ha - 0.34, "amused"), (ha - 0.06, "joy")], "tavi": [(0, "happy"), (me + 0.3, "curious"), (ha + 0.06, "joy_open")]}, speech={"lift": {"moko": 0.03}, "nods": 1.5, "mouth": {"moko": {"shut": 0.9, "open": 1.3}}}, **WOOD)
s.ev(land, "Moko stops with a stomp", "big stomp into snow (main)")

# ================================================================== 4  "Too big!"  "Mine has no"   feet only
s = Shot(4)
sh = on((P9["x"], P9["y"]), 113.6, 35, 3.1, 0.60, -0.30, dict(moko="on", lolo="beside"), fov=20, tree=False)
big = s.w(4, 3) + 0.02
off = s.f(9.80)                                              # the foot starts to rise, only the leg: 0.38 s
go4 = off + 0.20                                             # now the body springs back out of the picture, both feet in the air: 8 pictures (it was 3)
lo1 = s.f(10.44)                                             # Lolo's foot stands beside the print until the cut at 11.08
mine, other = ("lleg", "rleg") if P9["left"] else ("rleg", "lleg")
PL4 = L.people(sh)
away = (-1 if (PL4["lolo"][0] - P9["x"]) * xy(sh, 1, 0)[0] + (PL4["lolo"][1] - P9["y"]) * xy(sh, 1, 0)[1] > 0 else 1)      # the side Lolo does not stand on
MV = [(0.0, 0, 0, 0), (go4, 0, 0, 0)] + [(go4 + 1.25 * t, a * away, b, c) for t, a, b, c in ((0.06, 0.10, -0.16, 0.30), (0.12, 0.35, -0.55, 0.70), (0.18, 0.80, -1.15, 1.05), (0.24, 1.40, -1.95, 1.30), (0.30, 2.10, -2.90, 1.45), (0.36, 2.90, -3.80, 1.45), (0.44, 3.6, -4.6, 1.3))] + [(9, 3.6 * away, -4.6, 1.3)]
IN4, WAY4 = 0.38, -1.45 * away                               # Lolo steps in sideways: 8 pictures, the foot we see is lifted and comes down beside the print (it slid in flat in 3)
ST4 = [(k / 12, WAY4 * (1 - math.sin(math.pi / 2 * k / 12))) for k in range(13)]
shot(4, [(4, 2, 3), (5, 0, 2)], sh,
     [MOVE("moko", **{mine + "_swing": [[0, -34], [0.10, -36], [big - 0.20, 34], [big - 0.02, 2], [big, 0], [off, 0], [off + 0.20, 16]],
                      mine + "_knee": [[0, 62], [0.10, 64], [big - 0.20, 46], [big - 0.02, 4], [big, 0], [off, 0], [off + 0.10, 50], [off + 0.24, 112]],
                      mine + "_foot": [[0, 0], [off, 0], [off + 0.14, 16], [off + 0.24, 20]],
                      other + "_knee": [[0, 0], [go4 - 0.10, 0], [go4, 14], [go4 + 0.08, 0], [go4 + 0.20, 40]], other + "_swing": [[0, 0], [go4 - 0.10, 0], [go4, 7], [go4 + 0.08, 0], [go4 + 0.20, 24]]},
           root_squash=[[0, 0], [big - 0.01, 0], [big + 0.07, 0.07], [big + 0.25, 0]],
           root_x=[[t, xy(sh, a, b)[0]] for t, a, b, _ in MV], root_y=[[t, xy(sh, a, b)[1]] for t, a, b, _ in MV], root_z=[[t, c] for t, _, _, c in MV]),
      MOVE("lolo", **{"root_" + q: [[0, xy(sh, WAY4 * 1.6, 0)[i]], [lo1 - IN4 - 0.01, xy(sh, WAY4 * 1.6, 0)[i]]] + [[lo1 - IN4 + IN4 * u, xy(sh, a, 0)[i]] for u, a in ST4] for i, q in enumerate("xy")},
           root_z=[[0, 0], [lo1 - IN4, 0.06], [lo1 - 0.16, 0.16], [lo1 - 0.05, 0.05], [lo1, 0]],
           lleg_swing=[[0, 34], [lo1 - 0.20, 44], [lo1 - 0.08, 28], [lo1, 0]], lleg_knee=[[0, 54], [lo1 - 0.20, 66], [lo1 - 0.08, 30], [lo1, 0]], lleg_foot=[[0, -14], [lo1 - 0.20, -14], [lo1 - 0.06, -10], [lo1, 0]],
           root_squash=[[0, 0], [lo1 - 0.02, 0], [lo1 + 0.07, 0.05], [lo1 + 0.24, 0]])],
     DAY(no_spots=True, dent=[[0, ""], [round(big - 0.02, 3), "flat"], [round(off + 0.06, 3), "dent"]], burst=[[round(big + 0.02, 3), P9["x"], P9["y"], 0.05, 8, 1.3]]),
     "발만, 위에서 35도 · 가만히", "모코 발은 발자국을 다 덮는다. 로로 발은 동그랗고 발가락이 없다", faces={"moko": [(0, "joy_open")], "lolo": [(0, "happy")]}, free=("moko", "lolo"), **WOOD)
s.ev(off, "Moko's foot comes up, the small print is still there", "soft crunch, a tiny ting")
s.ev(big, "Moko's foot covers the print", "flat heavy crunch")
s.ev(lo1, "Lolo's foot beside the print", "one soft crunch")

# ================================================================== 5  "toes."
s = Shot(5)
pl = L.people(LAYOUT[4])["lolo"]
sh = on((pl[0], pl[1]), 113.6 - 16, 8, 11.6, 0.88, 0.0, dict(lolo=(0.0, 0.0, 14, {}, "happy")))
shot(5, [(5, 3, 3)], sh,
     [MOVE("lolo", head_nod=[[0, 22], [0.08, 24], [s.w(5, 3) + 0.16, -6], [s.len, -4]], head_tilt=[[0, 4], [s.w(5, 3), 4], [s.w(5, 3) + 0.3, -9], [s.len, -12]], torso_pitch=[[0, 7], [0.08, 8], [s.w(5, 3) + 0.16, -5], [s.len, -3]], root_squash=[[0, 0.03], [0.1, 0.05], [s.w(5, 3) + 0.1, -0.04], [s.w(5, 3) + 0.3, 0]]),
      HANDS("lolo", (0, "rest"), (0.06, "cheeks", 0.26)),
      LOOK("lolo", "camera", 0.16)],
     DAY(dent=[[0, "dent"]], clean_eyes=0.014), "앞 · 로로 얼굴 · 가만히", "자기 발을 처음 본 듯 놀라워한다", faces={"lolo": [(0, "amazed"), (s.w(5, 3) - 0.1, "amazed_talk"), (s.e(5) + 0.02, "amazed")]}, speech=UP_("lolo"), brow_gain={"lolo": [0.45, 1.4]}, **WOOD)

# ================================================================== 6  "Three toes... who is it?"
s = Shot(6)
sh = base("six", 0)
for n in ("tavi", "moko", "lolo"):
    v = list(sh["who"][n]); v[3] = {} if n != "tavi" else {"torso.pitch": 24}; sh["who"] = dict(sh["who"], **{n: tuple(v)})
who_ = s.w(6, 2)
shot(6, [(6, 0, 4)], sh,
     [MOVE("tavi", head_nod=[[0, 6], [s.w(6, 0) + 0.1, 2], [s.w(6, 1), 6], [s.w(6, 1) + 0.15, 1], [who_ - 0.18, 6], [who_ + 0.10, -4], [s.len, 0]], head_tilt=[[0, 0], [who_ - 0.14, -3], [who_ + 0.16, 15], [s.len, 14]], root_squash=[[0, 0], [who_ - 0.1, 0.04], [who_ + 0.12, -0.03], [who_ + 0.3, 0]]),
      HANDS("tavi", (0, ("hold", "give")), (who_ - 0.2, ("hold", (54, 0, 30, 88)), 0.26)), HANDS("moko", (0, "rest"), (who_ + 0.06, "shrug", 0.26)), HANDS("lolo", (0, "rest"), (who_ + 0.0, "cheeks", 0.28)),
      MOVE("moko", head_tilt=[[0, 0], [who_, 0], [who_ + 0.3, 10]]), MOVE("lolo", head_tilt=[[0, 0], [who_ + 0.05, 0], [who_ + 0.35, -10]]),
      LOOK("tavi", (TR[11]["x"], TR[11]["y"], 0.0), 0, who_ - 0.05, only="eyes"), EYES("tavi", 6, 4, who_),
      MOVE("moko", head_nod=[[0, 9], [who_ - 0.1, 9], [who_ + 0.2, 1]], head_turn=[[0, 4], [who_ + 0.02, 4], [who_ + 0.3, 24]]), MOVE("lolo", head_nod=[[0, 9], [who_, 8], [who_ + 0.3, 1]], head_turn=[[0, -4], [who_ + 0.12, -4], [who_ + 0.4, -24]])],
     DAY(soft={"tavi": [[0, 2.3], [who_ - 0.1, 2.3], [who_ + 0.1, 0.5]]}, one_brow={"tavi": [[0, 0], [who_ - 0.2, 0], [who_ + 0.02, 2.0]], "moko": [[0, 0], [s.w(6, 1) + 0.25, 0], [s.w(6, 1) + 0.45, 1.6]], "lolo": [[0, 0], [who_ + 0.35, 0], [who_ + 0.5, -1.6]]}), "조금 위에서 · 발자국이 크게 앞에 · 아주 천천히 다가간다", "발가락이 세 개. 누구 걸까?", view=[(0, cam(sh)), (s.len, cam(sh, 0.965))],
     faces={"tavi": [(0, "curious_talk"), (s.e(6), "curious")], "moko": [(0, "happy"), (s.w(6, 1) + 0.25, "curious")], "lolo": [(0, "happy"), (who_ + 0.1, "amazed")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.5}, dof=-1, **WOOD)      # no blur: he speaks the whole line (VP 2027-01-02)

# ================================================================== 7  the walk
s = Shot(7)
HEAD = 113.6                                                 # the way the trail runs
sh = on((TR[5]["x"], TR[5]["y"]), HEAD - 66, 7, 22.4, 0.82, 0.55, {})
go = 2.1 * s.len
sh["who"] = {n: (k - go / 2 * 0.91, -1.7 + (k - go / 2 * 0.91) * 0.445, 66, j, f) for n, k, j, f in (("tavi", 3.5, {}, "happy"), ("moko", -0.35, {}, "happy"), ("lolo", -4.25, {}, "happy"))}
go_s, go_d = go * 0.9135, go * 0.4067
lit7 = {str(q): [[0, 1.0]] for q in range(12)}
shot(7, [], sh,
     [dict(WALK(n, sh, (v[0] + go_s, v[1] + go_d), 0.0, through=True, pace=p), **{"from": "moving"}) for (n, v), p in zip(sh["who"].items(), (1.15, 1.15, 1.15))]
     + [MOVE("tavi", torso_pitch=[[0, 14]], head_nod=[[0, 2], [0.4, 6], [0.8, 2]]), MOVE("lolo", head_nod=[[0, -6], [0.5, -10]])],
     DAY(), "옆에서 함께 간다 · 넓게", "셋이 발자국을 따라간다", view=[(0, cam(sh, tx=-xy(sh, go_s, 0)[0] / 2, ty=-xy(sh, go_s, 0)[1] / 2)), (s.len, cam(sh, tx=xy(sh, go_s, 0)[0] / 2, ty=xy(sh, go_s, 0)[1] / 2))], free=("tavi",))
s.ev(0.05, "three friends walk, prints pass", "crunch crunch, a small ting for each print they pass")

# ================================================================== 8  "I found it!"
s = Shot(8)
OWN0 = L.place(dict(org=(TR[9]["x"], TR[9]["y"]), az=20), -0.3, 4.3)
sh8 = on(OWN0, 20, 33, 10.9, 0.66, 0.15, dict(tavi=(-0.60, -0.85, 8, {}, "talk")))
own_yaw = 20 + 8
OWN = [dict(who="tavi", x=round(x, 4), y=round(y, 4), yaw=own_yaw + k, left=lf, scale=1.02) for (x, y), k, lf in
       ((L.place(sh8, 0.62, 0.15), 0, True), (L.place(sh8, 1.75, -2.35), 4, False), (L.place(sh8, 1.45, -4.9), 6, True))]
OP = OWN[0]
DAY8 = lambda lit=1.0, **k: dict(DAY(), prints={"trail": TR, "own": OWN}, lit={"trail": {"all": [[0, 1.0]]}, "own": {"all": [[0, lit]]}}, dent=[[0, "dent"]], **k)      # noqa: E731
fo = s.w(7, 1)
shot(8, [(7, 0, 2)], sh8,
     [MOVE("tavi", larm_swing=[[0, 0], [fo - 0.16, 60], [fo + 0.02, 50], [fo + 0.12, 45], [s.len, 47]], larm_raise=[[0, 8], [fo - 0.16, 60], [fo + 0.02, 8], [fo + 0.12, 13], [s.len, 11]], larm_elbow=[[0, 12], [fo - 0.16, 60], [fo + 0.02, 0]],
           rarm_raise=[[0, 10], [0.08, 6], [fo - 0.08, 20], [fo + 0.22, 84], [fo + 0.36, 78], [s.len, 76]], rarm_elbow=[[0, 20], [fo - 0.05, 30], [fo + 0.2, 6]], head_tilt=[[0, 0], [s.w(7, 2) + 0.05, 0], [s.w(7, 2) + 0.35, 12], [s.len, 12]], torso_roll=[[0, 0], [fo - 0.16, 3], [fo + 0.04, -17], [s.len, -15]],
           torso_pitch=[[0, 0], [fo - 0.14, -5], [fo + 0.06, 12], [s.len, 10]], head_nod=[[0, -2], [fo + 0.05, 0], [s.w(7, 2) + 0.1, 0], [s.w(7, 2) + 0.34, -12], [s.len, -11]],
           root_squash=[[0, 0.03], [fo - 0.12, 0.08], [fo + 0.04, -0.06], [fo + 0.2, 0], [s.w(7, 2) + 0.06, 0.06], [s.w(7, 2) + 0.24, -0.05], [s.w(7, 2) + 0.42, 0]]),
      LOOK("tavi", (OP["x"], OP["y"], 0.0), 0.1, s.w(7, 2) + 0.1, only="eyes"), LOOK("tavi", "camera", s.w(7, 2) + 0.15)],
     DAY8(soft={"tavi": [[0, 0.2], [fo - 0.1, 0.2], [fo + 0.05, 2.0], [s.w(7, 2) + 0.1, 2.0], [s.w(7, 2) + 0.35, 0.3]]}, burst=[[round(fo + 0.05, 3), OP["x"], OP["y"], 0.05, 9, 0.9]]), "위에서 33도 · 가만히", "찾았다! 그런데 발가락이 없다: 자기 발자국이다",
     faces={"tavi": [(0, "excited_talk"), (s.w(7, 2) - 0.02, "proud_talk"), (s.e(7), "joy_open")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6, "mouth": {"tavi": {"shut": 1.0, "open": 1.2}}})
s.ev(fo, "he points at his own print, glitter", "small proud ting")

# ================================================================== 9  "Tavi... that's your foot."
s = Shot(9)
sh = on(OWN0, 5, 9, 13.4, 0.84, 0.1, dict(moko=(1.65, -0.9, -22, {}, "happy"), lolo=(-2.05, -4.2, 10, {}, "happy")))
yo = s.w(8, 2)
TAVI_AT = L.people(sh8)["tavi"]
shot(9, [(8, 0, 3)], sh,
     [MOVE("moko", head_nod=[[0, 6], [s.w(8, 0) + 0.3, 0], [s.w(8, 1), 5], [yo, 6], [yo + 0.15, 0], [s.w(8, 3) + 0.1, 4], [s.len, 0]], head_tilt=[[0, 0], [s.w(8, 0), 0], [s.w(8, 0) + 0.3, -8], [s.w(8, 1), -8], [yo + 0.1, -4], [s.w(8, 3), -4], [s.w(8, 3) + 0.3, -10], [s.len, -10]], torso_pitch=[[0, 0], [s.w(8, 0) - 0.08, -2], [s.w(8, 0) + 0.28, 7], [s.w(8, 3), 7], [s.w(8, 3) + 0.3, 4], [s.len, 3]]),
      HANDS("moko", (0, "rest"), (s.w(8, 0) - 0.06, "hold", 0.28), (yo - 0.14, ("hold", (40, 10, 0, 10)), 0.28)), HANDS("lolo", (0, "rest"), (s.w(8, 3) + 0.04, "chin", 0.26)),
      EYES("moko", -14, -6, 0, s.w(8, 0)), EYES("moko", -18, 2, s.w(8, 0), s.w(8, 1)), EYES("moko", -14, -6, s.w(8, 1), yo), EYES("moko", -18, 2, yo + 0.03),
      MOVE("lolo", head_nod=[[0, 2], [s.w(8, 3) - 0.05, 2], [s.w(8, 3) + 0.15, 20], [s.w(8, 3) + 0.42, -3]], head_turn=[[0, 4], [s.len, 6]]), EYES("lolo", 8, -4), MOVE("lolo", head_tilt=[[0, 0], [yo + 0.35, 0], [yo + 0.65, 12], [s.len, 12]])],
     DAY8(branch_side=-1, moko_skin=["armpit"], soft={"moko": [[0, 0.5], [s.w(8, 1), 0.5], [yo, 1.3], [s.w(8, 3) + 0.1, 1.3], [s.w(8, 3) + 0.35, 0.5]]}), "앞 · 모코와 로로 · 가만히", "비밀처럼 살짝 알려 준다", faces={"moko": [(0, "touched"), (s.w(8, 0) - 0.1, "gentle_talk"), (s.e(8, 0) - 0.04, "touched"), (s.w(8, 1) - 0.14, "gentle_talk"), (s.e(8), "touched")], "lolo": [(0, "happy"), (s.w(8, 1) - 0.1, "curious"), (s.w(8, 3) - 0.05, "kind")]}, speech={"lift": {"moko": 0.02}, "nods": 1.5, "mouth": {"moko": {"shut": 1.0, "open": 1.2}}})

# ================================================================== 10  "Oh. This way!"
s = Shot(10)
sh = on(OWN0, 20, 8, 12.0, 0.82, 0.05, dict(tavi=(-0.60, -0.85, 8, {}, "wide")))
oh, th, go = s.w(9, 0), s.w(9, 1), s.w(9, 2) + 0.16
TO = L.place(sh, 9.0, 0.4)
shot(10, [(9, 0, 2)], sh,
     [MOVE("tavi", rleg_swing=[[0, 22], [oh - 0.06, 54], [oh + 0.28, 50], [th - 0.06, 0]], rleg_knee=[[0, 20], [oh - 0.06, 34], [oh + 0.28, 30], [th - 0.06, 0]], rleg_foot=[[0, 0], [oh - 0.06, -24], [oh + 0.28, -22], [th - 0.06, 0]],
           head_nod=[[0, 20], [oh, 20], [oh + 0.16, 12], [oh + 0.34, -6], [th, -4], [th + 0.15, 3], [s.len, 0]], head_tilt=[[0, 0], [oh + 0.02, 0], [oh + 0.26, 15], [th - 0.10, 15], [th + 0.12, -5], [go, 0]], torso_pitch=[[0, 4], [oh - 0.02, 5], [oh + 0.2, -5], [th - 0.1, 3], [th + 0.12, -4], [go - 0.02, 0]], root_squash=[[0, 0], [oh + 0.02, 0], [oh + 0.26, 0.05], [th - 0.06, 0.07], [th + 0.1, -0.05], [th + 0.3, 0]]),
      HANDS("tavi", (0, "rest"), (oh - 0.02, "shy", 0.24), (th - 0.10, ((24, 72, 0, 2), "me"), 0.24), (go + 0.02, "rest", 0.3)),
      LOOK("tavi", "camera", oh + 0.25, th - 0.04),
      {"who": "tavi", "do": "walk", "to": [round(TO[0], 3), round(TO[1], 3)], "at": round(go, 3), "pace": 1.5, "through": True}],
     DAY8(burst=[[round(oh - 0.1, 3), *L.place(sh, -0.9, -0.3), 0.9, 8, 0.5]]), "앞 · 타비 · 가만히", "머쓱하게 웃고는 바로 씩씩하게 간다", faces={"tavi": [(0, "amazed"), (oh - 0.02, "shy_talk"), (oh + 0.33, "shy_smile"), (th - 0.12, "excited_talk"), (s.e(9), "joy_open")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6, "mouth": {"tavi": {"shut": 1.0, "open": 1.2}}})
s.ev(oh - 0.1, "sparkles fall off his sole", "tiny tings")
s.ev(go, "he marches off, friends laugh off screen", "crunch steps")

# ================================================================== 11  "Where did it go?"
s = Shot(11)
sh = base("blocks", 2)
LT = (TR[-1]["x"], TR[-1]["y"])
W11 = dict(lolo=(3.3, -8.4))                                 # where shot 12 finds her (accepted shot: do not move)
sh.update(hp=21.0, feet=0.71, mid=1.3, el=25)
sh["who"] = dict(tavi=(1.9, -3.3, 0, {}, "talk"), moko=(-2.35, -4.9, 0, {}, "wide"), lolo=(5.35, -6.0, 0, {}, "happy"))      # beside the trail: it runs between Moko and Tavi and ends before them
back = dict(tavi=1.5, moko=1.7, lolo=0.75)                    # Lolo has short legs: small steps, or her foot slips
arr = dict(tavi=0.62, moko=0.78, lolo=0.90)
wh, go = s.w(10, 0), s.w(10, 3)
shot(11, [(10, 0, 3)], sh,
     [legs_to(n, sh, sh["az"], [(0, 0, -back[n]), (1, 0, 0)], 3, 0.0, arr[n], lead=i % 2, lift=58) for i, n in enumerate(back)]
     + [MOVE("tavi", torso_pitch=[[0, 2], [arr["tavi"], 2], [arr["tavi"] + 0.14, -5], [wh - 0.06, 6], [wh + 0.16, -4], [s.len, -2]], head_tilt=[[0, 0], [wh - 0.06, 0], [wh + 0.2, 13], [go - 0.02, 12], [go + 0.24, -12], [s.len, -12]], root_squash=[[0, 0], [wh - 0.16, 0], [wh - 0.02, 0.06], [wh + 0.16, -0.04], [wh + 0.34, 0]], head_nod=[[0, -8], [arr["tavi"] - 0.1, -12], [wh - 0.04, -8], [wh + 0.16, -20], [go, -20], [s.len, -20]],
             head_turn=[[0, 0], [wh - 0.05, 0], [wh + 0.16, -15], [go - 0.04, -10], [go + 0.2, 16], [s.len, 10]]),
        MOVE("moko", torso_pitch=[[0, 2], [arr["moko"], 2], [arr["moko"] + 0.1, 9], [arr["moko"] + 0.3, 2], [wh, 9]], head_nod=[[0, 0], [arr["moko"], -4], [arr["moko"] + 0.2, 3], [wh + 0.2, 2]], head_turn=[[0, 0], [wh, 14], [wh + 0.5, -8], [s.len, 12]], head_tilt=[[0, 0], [arr["moko"], 0], [arr["moko"] + 0.25, -13]]),
        MOVE("lolo", torso_pitch=[[0, 0], [arr["lolo"], 0], [wh, 7]], head_nod=[[0, -4], [arr["lolo"], 0], [wh, 9], [s.len, 7]], head_turn=[[0, 0], [wh, -12], [wh + 0.6, 2]], head_tilt=[[0, 0], [wh + 0.2, 0], [wh + 0.5, 11]]),
        HANDS("tavi", (0, "rest"), (wh - 0.22, "ask", 0.26)), HANDS("moko", (0, "rest"), (arr["moko"] + 0.08, ("hold", "think"), 0.28)), HANDS("lolo", (0, "rest"), (wh + 0.22, "cheeks", 0.28)),
        LOOK("tavi", (*LT, 0.0), 0.2, wh, only="eyes"), EYES("tavi", -14, -10, wh + 0.1, go), EYES("tavi", 14, -8, go + 0.08)],
     DAY(soft={"moko": [[0, 0.5]], "tavi": [[0, 0.6], [wh, 0.6], [wh + 0.2, 0.2]]}, one_brow={"tavi": [[0, 0], [wh - 0.15, 0], [wh + 0.05, 1.8]], "moko": [[0, 0], [s.f(19.90), 0], [s.f(20.08), -1.8]], "lolo": [[0, 0], [9, 0]]}), "나무 쪽에서 되돌아본다 · 가만히", "발자국이 뚝 끝났다", view=[(0, cam(sh))],
     faces={"tavi": [(0, "happy"), (arr["tavi"] + 0.05, "puffed"), (wh - 0.1, "curious_talk"), (s.e(10), "curious")], "moko": [(0, "happy"), (s.f(19.93), "curious_talk"), (s.f(20.35), "curious"), (s.w(10, 3) + 0.22, "amazed")], "lolo": [(0, "happy"), (wh + 0.3, "amazed")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.5}, free=(), **WOOD)
s.ev(arr["tavi"], "Tavi stops, heaps of snow pushed", "marching steps that stop all at once")

# ================================================================== 12  "Maybe... up?"
s = Shot(12)
lx, ly = L.place(dict(org=LT, az=sh["az"]), W11["lolo"][0], W11["lolo"][1])
sh = on((lx, ly), 113.6 - 9, 7, 11.4, 0.87, 0.0, dict(lolo=(0, 0, 7, {}, "happy")), tree=False)
hit, upw = 0.27, s.w(11, 1)
ya = math.radians(sh["az"] + 7)
NZ = (lx - 1.55 * math.sin(ya), ly + 1.55 * math.cos(ya))
shot(12, [(11, 0, 1)], sh,
     [MOVE("lolo", head_nod=[[0, 10], [hit - 0.02, 8], [hit + 0.05, 2], [s.w(11, 0), 2], [s.w(11, 0) + 0.25, 7], [upw - 0.16, 10], [upw + 0.16, -24], [s.len, -27]], head_tilt=[[0, 0], [s.w(11, 0) - 0.08, 0], [s.w(11, 0) + 0.24, 15], [upw - 0.2, 14], [upw + 0.1, 0], [s.len, 0]], torso_roll=[[0, 0], [s.w(11, 0) - 0.08, 0], [s.w(11, 0) + 0.24, 4], [upw - 0.2, 4], [upw + 0.1, 0]], root_squash=[[0, 0], [hit, 0], [hit + 0.05, -0.03], [hit + 0.3, 0], [upw - 0.24, 0], [upw - 0.1, 0.07], [upw + 0.12, -0.05], [upw + 0.3, -0.01]]),
      HANDS("lolo", (0, "rest"), (s.w(11, 0) - 0.14, ("hold", "think"), 0.28), (upw - 0.16, "open", 0.26), (s.e(11) - 0.16, ((22, 22, 0, 20), (22, 22, 0, 20)), 0.30)),
      EYES("lolo", 0, -12, 0, hit), EYES("lolo", 0, -6, hit, s.w(11, 0) + 0.3), EYES("lolo", 0, 20, s.w(11, 0) + 0.45)],
     DAY(clean_eyes=0.014, one_brow={"lolo": [[0, 0], [s.w(11, 0) - 0.15, 0], [s.w(11, 0) + 0.1, 2.0], [upw - 0.25, 2.0], [upw - 0.05, 0]]}, star=[{"from": 0, "until": 9, "at": [NZ[0], NZ[1], 8.4], "land": hit}]),
     "앞 · 로로 · 가만히", "반짝이가 코에 톡. 로로만 위를 본다", faces={"lolo": [(0, "happy"), (hit, "amazed"), (s.w(11, 0) - 0.18, "curious_talk"), (upw - 0.16, "amazed_talk"), (s.e(11), "amazed")]}, brow_gain={"lolo": [0.3, 1.4]}, **WOOD)
s.ev(hit, "one sparkle lands on Lolo's nose", "tiny ting")

# ================================================================== 13  "Oh dear! Don't look!"
s = Shot(13)
sh = base("blocks", 5)
ow, dr, dn, lk = s.w(12, 0), s.w(12, 1), s.w(12, 2), s.w(12, 3)
FC = round(round((ow + 0.15) * FPS) / FPS, 4)                # from the soles to his face: one clean jump (a move would turn the picture upside down)
v = sh["who"]["wobi"]
sh.update(org=(-4.3, 0.75), az=-35)                          # the branch grows to the other side since the vice-president's review: in 14 the friends look up to the right
sh["who"] = dict(wobi=(0.0, 0.45, -6, {"root.ground": 0.0, "lleg.swing": 55, "rleg.swing": 47}, "wide", v[5] - 0.45))
sh.update(mid=-0.75, hp=12.4)
# the riddle's answer: under his two soles, from behind, so that the toes point down as in the prints of 1, 4 and 6 and his legs go up into the leaves (no roll: snow and sky stand the right way)
feetcam = {"dist": 4.7, "az": 145, "el": -62, "fov": 42, "tx": -3.282, "ty": 1.957, "tz": 10.60, "roll": 0}
fc = L.cam_dict({k: v for k, v in feetcam.items() if k != "roll"})
fv = [(b_ - a_) / feetcam["dist"] for a_, b_ in zip(fc["pos"], fc["target"])]
fr = [fv[1] / math.hypot(*fv[:2]), -fv[0] / math.hypot(*fv[:2]), 0.0]
fu = [fr[1] * fv[2] - fr[2] * fv[1], fr[2] * fv[0] - fr[0] * fv[2], fr[0] * fv[1] - fr[1] * fv[0]]
LEAF = []                                                    # he sits in the leaves: only the two feet stick out (without them the picture was mostly his belly and seat)
def _leaf(a_, b_, c_, r_):
    """a clump of leaves in the feet's picture: a right, b up, c away from us (studs from the feet)"""
    LEAF.append([round(feetcam["t" + "xyz"[q]] + fv[q] * c_ + fr[q] * a_ + fu[q] * b_, 3) for q in range(3)] + [round(r_, 3)])


for j_ in range(4):
    for i_ in range(-3, 4):
        r_ = 0.36 + 0.06 * math.sin(5 * i_ + 3 * j_)
        _leaf(i_ * 0.50 + 0.25 * (j_ % 2) - 0.10, 0.97 + j_ * 0.40 + 0.07 * math.sin(4 * i_ + j_), -0.45 + 0.26 * j_ + 0.10 * math.sin(2 * i_ - 7 * j_), r_)
for a_, b_, c_, r_ in ((-0.02, 0.60, -0.15, 0.31), (-0.01, 0.37, 0.10, 0.20), (1.10, 0.80, 0.30, 0.42), (1.45, 0.62, 0.55, 0.36), (-1.12, 0.78, 0.35, 0.40), (-1.50, 0.60, 0.55, 0.36),
                       (-0.33, 0.75, -0.32, 0.15), (-0.17, 1.57, -0.25, 0.27), (0.23, 1.25, -0.42, 0.20), (0.16, 0.81, -0.32, 0.12)):      # between and beside his legs: nothing of his belly, tail or wings
    _leaf(a_, b_, c_, r_)
LIGHT13 = [round(fv[q] * 0.72 + fr[q] * 0.42 - fu[q] * 0.55, 4) for q in range(3)]      # daylight thrown up by the snow: from the picture's upper left onto soles and leaves
shot(13, [(12, 0, 3)], sh,
     [MOVE("wobi", lleg_foot=[[0, 60], [0.14, 60], [0.26, 50], [0.38, 64], [0.50, 60], [FC, 60], [FC + 0.05, 0]], rleg_foot=[[0, 60], [FC, 60], [FC + 0.05, 0]],
           lleg_swing=[[0, -8], [FC, -8], [FC + 0.05, 4], [dn, 0], [dn + 0.3, 6]], rleg_swing=[[0, 0], [FC, 0], [FC + 0.05, 0], [dn + 0.1, -6]],
           lleg_raise=[[0, -17], [ow + 0.2, -17], [ow + 0.5, 0]], rleg_raise=[[0, -17], [ow + 0.2, -17], [ow + 0.5, 0]],
           torso_pitch=[[0, -12], [ow, -12], [ow + 0.24, 14], [dn - 0.1, 12], [dn + 0.14, 18], [s.len, 16]], head_nod=[[0, -10], [ow, -10], [ow + 0.20, -4], [dr + 0.1, 4], [dn - 0.1, 15], [dn + 0.14, 2], [s.len, 4]],
           torso_roll=[[0, 0], [dn - 0.12, 0], [dn + 0.12, -16], [lk, -13], [lk + 0.2, -18], [s.len, -16]],
           root_x=[[0, 0], [dn - 0.10, 0], [dn + 0.12, 1.2], [s.len, 1.2]], root_y=[[0, 0], [dn - 0.10, 0], [dn + 0.12, 1.5], [s.len, 1.5]], root_z=[[0, 0], [dn - 0.10, 0], [dn + 0.01, 0.35], [dn + 0.12, 0.05], [s.len, 0.05]],
           head_turn=[[0, 0], [dr, 0], [dr + 0.2, -12], [dn - 0.1, -10], [dn + 0.1, 13], [lk, -11], [lk + 0.2, 9], [s.len, -4]], head_tilt=[[0, 0], [ow, 0], [ow + 0.24, 11], [dn - 0.1, 12], [dn + 0.14, -10]],
           arms_raise=[[0, 10], [ow + 0.05, 12], [ow + 0.3, 8], [dn - 0.14, 6], [dn + 0.08, 86], [dn + 0.18, 80], [lk, 70], [lk + 0.14, 88], [s.len, 82]],
           arms_swing=[[0, 0], [ow + 0.05, 4], [ow + 0.27, 70], [dn - 0.14, 66], [dn + 0.08, 0], [s.len, 0]], arms_elbow=[[0, 0], [ow + 0.05, 10], [ow + 0.27, 78], [dn - 0.14, 80], [dn + 0.08, 0]])],
     DAY(branch_side=-1, rings=RG(1, 0, 0, 0), hide_tail=True, sole_gold=True, leaves={"balls": LEAF, "up": [round(v_, 4) for v_ in fu], "light": LIGHT13, "until": round(FC - 0.02, 3)}, bag={"turn": [[0, 180]], "swing": [[0, 0, 0], [ow, 0, 0], [ow + 0.2, 14, -4], [ow + 0.6, -6, 2], [dn + 0.2, 8, -3], [s.len, 0, 0]]}, fall=[{"keys": [[dn + 0.1, *L.place(sh, 1.2, 1.2), 10.6, 0.07], [dn + 0.9, *L.place(sh, 1.3, 1.3), 5.0, 0.07]]}]),
     "아래에서 위로 · 발에서 얼굴로", "주황 발, 발가락 세 개! 워비다. 나무를 가리려고 날개를 쫙", view=[(0, feetcam), (FC - 0.021, feetcam), (FC, dict(cam(sh), roll=0))],
     faces={"wobi": [(0, "happy"), (ow - 0.05, "amazed_talk"), (dr + 0.05, "shy_talk"), (dn - 0.14, "amazed_talk"), (lk - 0.02, "shy_talk"), (s.e(12) - 0.02, "shy_smile")]}, speech={"lift": {"wobi": 0.02}, "nods": 1.5}, brow_gain={"wobi": [0.45, 1.2]}, free=("wobi",), **{"sun_az": -35.0 - 38})
s.ev(0.15, "a toe wiggles", "-")
s.ev(dn + 0.08, "wings out before the tree, the branch nods, sparkles fall", "rustle of snow and feathers")

# ================================================================== 14  "Wobi! It's you!"   the glide
s = Shot(14)
sh = base("blocks", 3)
G0, G1 = 0.45, 1.25
sh["who"] = dict(tavi=(-2.15, 2.3, 38, {}, "talk"), lolo=(-5.45, 0.2, 34, {}, "happy"), moko=(-9.85, 1.4, 34, {}, "happy"), wobi=(2.3, 4.6, -35, {"root.ground": 0.0}, "happy"))
sh.update(mid=-2.65, hp=34.0, feet=0.735)
L.PATH = ((-3.8, 1.0, 10.45), (-4.0, 6.0, 11.3), (-3.1, 7.0, 6.6), (-1.9, 4.7, -0.10))      # from the branch on the right, out before the crown, down in front of the friends
end14 = L.people(sh)["wobi"]
fl = [(q / 48, L.fly(q / 48)) for q in range(int(s.len * 48) + 3)]
look = [[0, -34], [G0 + 0.1, -34], [G0 + 0.35, -28], [G1 - 0.1, -8], [G1 + 0.05, -2], [s.len, -2]]
turn = [[0, 26], [G0, 26], [G1, 4], [s.len, 2]]
sit = dict(torso_pitch=14, head_nod=10, larm_raise=34, rarm_raise=30, lleg_swing=62, rleg_swing=56, root_yaw=12)
KF = [(0.0, {}), (0.18, {}), (G0 - 0.05, dict(torso_pitch=30, head_nod=4, larm_raise=92, rarm_raise=92, lleg_swing=30, rleg_swing=26)),
      (G0 + 0.22, dict(torso_pitch=40, head_nod=-18, larm_raise=99, rarm_raise=99, lleg_swing=-18, rleg_swing=-24, root_yaw=16)),
      (G1 - 0.20, dict(torso_pitch=20, head_nod=-8, larm_raise=97, rarm_raise=97, lleg_swing=24, rleg_swing=18, root_yaw=8)),
      (G1 - 0.02, dict(torso_pitch=0, head_nod=4, larm_raise=84, rarm_raise=84, lleg_swing=0, rleg_swing=0, root_yaw=0)),
      (G1 + 0.10, dict(torso_pitch=0, head_nod=12, larm_raise=60, rarm_raise=60, lleg_swing=0, rleg_swing=0, root_yaw=0)),
      (G1 + 0.30, dict(torso_pitch=0, head_nod=-2, larm_raise=24, rarm_raise=24, lleg_swing=0, rleg_swing=0, root_yaw=0))]
ch, cur = {k: [] for k in sit}, dict(sit)
for t, p in KF:
    cur.update(p)
    for k in sit:
        ch[k].append([t, cur[k]])
SW = L._bag_swing()
shot(14, [(13, 0, 2), (14, 0, 0)], sh,
     [MOVE("wobi", root_x=[[t, p[0] - end14[0]] for t, p in fl], root_y=[[t, p[1] - end14[1]] for t, p in fl], root_z=[[t, p[2] - 0.45 * (1 - ease((t - 0.2) / 0.25))] for t, p in fl], root_squash=[[0, 0], [G1 - 0.01, 0], [G1 + 0.07, 0.10], [G1 + 0.26, 0]], **ch),
      MOVE("tavi", head_nod=look, head_turn=turn, larm_raise=[[0, 50], [0.14, 84], [s.w(13, 2) - 0.12, 62], [s.w(13, 2) + 0.12, 86], [G1, 80], [s.len, 74]], larm_elbow=[[0, 40], [0.14, 0]], rarm_raise=[[0, 10], [0.14, 30], [s.w(13, 2) - 0.12, 26], [s.w(13, 2) + 0.14, 44], [G1, 42], [s.len, 40]], rarm_swing=[[0, 0], [s.w(13, 2) - 0.12, 0], [s.w(13, 2) + 0.14, 62]], rarm_elbow=[[0, 30], [s.w(13, 2) - 0.12, 40], [s.w(13, 2) + 0.12, 4]],
           root_squash=[[0, 0.09], [0.12, -0.07], [0.3, 0.03], [s.w(13, 2) - 0.12, 0.09], [s.w(13, 2) + 0.06, -0.07], [s.w(13, 2) + 0.26, 0.05], [s.w(13, 2) + 0.42, -0.04], [s.w(13, 2) + 0.58, 0]]),
      MOVE("lolo", head_nod=look, head_turn=turn, root_squash=[[0, 0], [0.5, 0], [0.64, 0.06], [0.8, -0.05], [1.0, 0]]), MOVE("moko", head_nod=[[t + 0.06 if t else 0, v] for t, v in look], head_turn=turn, root_squash=[[0, 0], [0.34, 0], [0.48, 0.08], [0.64, -0.06], [0.84, 0.03], [1.0, 0]]), HANDS("moko", (0, "rest"), (0.38, "up", 0.32)), HANDS("lolo", (0, "rest"), (0.34, "chin", 0.28))]
     + [LOOK(n, "wobi", 0, head=0, body=0) for n in ("tavi", "lolo", "moko")],
     DAY(branch_side=-1, rings=RG(1, 0, 0, 0), star=[{"from": 0, "until": 9, "size": 1.8}], soft={"moko": [[0, 0.5]], "tavi": [[0, 0.5]]}, bag={"swing": [[round(q / 24, 4), *[round(v, 2) for v in SW[min(len(SW) - 1, q * 10)]]] for q in range(int(s.len * 24) + 2)]}, burst=[]),
     "옆에서 · 나무 전체 · 가만히", "워비가 부드럽게 한 번 내려온다", faces={"tavi": [(0, "amazed_talk"), (s.w(13, 1) - 0.05, "excited_talk"), (s.e(13), "joy_open")], "moko": [(0, "happy"), (0.28, "gasp"), (0.7, "joy_open"), (s.w(14) - 0.1, "excited_talk")], "lolo": [(0, "curious"), (0.40, "gasp"), (1.0, "bright")], "wobi": [(0, "amazed"), (0.42, "touched"), (1.1, "bright")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6, "mouth": {"tavi": {"shut": 1.0, "open": 1.2}}}, free=("wobi",))
beats[-1]["do"].append({"who": "wobi", "do": "puff", "at": round(G1, 3), "until": round(G1 + 0.6, 3), "pos": [round(end14[0], 3), round(end14[1], 3), 0.1], "n": 9, "spread": 2.0, "size": 0.7, "dur": 0.6})
s.ev(G0, "wings open, he leaves the branch", "one soft glide")
s.ev(G1, "Wobi's feet touch the snow", "puff of snow (main)")
WB = (end14[0], end14[1])

# ================================================================== 15  "bag has a hole!"
s = Shot(15)
sh = on(WB, 12, 17, 12.7, 0.70, 0.03, dict(wobi=(1.62, 0.0, -8, {}, "happy"), moko=(-2.1, -0.9, 22, {}, "talk")))
WB15 = L.place(sh, 1.62, 0.0)
sh["org"] = (2 * WB[0] - WB15[0], 2 * WB[1] - WB15[1])            # Wobi stands where he landed
hole = s.w(14, 4)
W15 = L.people(sh)["wobi"]
FP = dict(SP.under_foot("wobi", *W15[:3], False), scale=SP.RIDDLE)      # the print under his right foot, the one below the bag
FT = L.place(sh, 1.62 - 0.60, 0.48)                          # where the stream lands: on his toes
up15 = hole + 0.34                                           # he lifts the foot: the shining print is under it
shot(15, [(14, 1, 4)], sh,
     [MOVE("moko", head_nod=[[0, 4], [0.3, 9], [hole - 0.05, 11], [hole + 0.16, -3], [s.len, 2]], head_turn=[[0, 8], [s.len, 10]], head_tilt=[[0, 0], [hole - 0.05, 0], [hole + 0.25, -11], [s.len, -11]], torso_pitch=[[0, 0], [0.28, 11], [hole - 0.05, 13], [hole + 0.17, -5], [s.len, 0]], root_squash=[[0, 0], [hole - 0.22, 0], [hole - 0.05, 0.08], [hole + 0.1, -0.06], [hole + 0.3, 0]]),
      HANDS("moko", (0, ((20, 20, 0, 40), "rest")), (0.08, ((58, 30, 0, 2), "rest"), 0.22), (hole - 0.10, ((58, 30, 0, 2), "cheeks"), 0.24)),
      EYES("moko", 14, -14, 0),
      MOVE("wobi", head_nod=[[0, 2], [0.25, 4], [0.55, 16], [hole + 0.3, 18], [hole + 0.55, 24], [s.len, 22]], head_turn=[[0, -24], [0.25, -20], [0.55, 10], [s.len, 10]], torso_pitch=[[0, 0], [0.5, 4]], rarm_raise=[[0, 40], [0.4, 62], [s.len, 66]], larm_raise=[[0, 12], [0.6, 14]], larm_swing=[[0, 0], [hole + 0.30, 0], [hole + 0.56, 68]], larm_elbow=[[0, 10], [hole + 0.30, 10], [hole + 0.56, 76]], head_tilt=[[0, 0], [hole + 0.3, 0], [hole + 0.6, -8]],
           rleg_swing=[[0, 0], [up15, 0], [up15 + 0.22, -26], [s.len, -24]], rleg_knee=[[0, 0], [up15, 0], [up15 + 0.22, 48], [s.len, 46]]),
      EYES("wobi", 8, -14, 0.5)],
     dict(DAY(no_spots=True, moko_skin=["armpit"], bag={"swing": [[0, 5, 2], [0.25, -2, -1], [0.5, 0, 0]], "lift": [[0, 0.42]]}, hole_r=HOLE, flow={"at": [*FT, 0.16], "keys": [[-0.4, 9]]}, rings=RG(1, 0, 0, 0), soft={"moko": [[0, 0.5], [hole - 0.05, 0.5], [hole + 0.15, 0]], "wobi": [[0, 1.5], [hole + 0.25, 1.5], [hole + 0.4, 1.2]]}, one_brow={"wobi": [[0, 0], [0.42, 0], [0.6, 1.8], [hole + 0.25, 1.8], [hole + 0.4, 0]]},
              glitter=[{"at": [round(v, 3) for v in FT], "r": [1.0, 0.72], "in": 0.55, "az": 12, "n": 60, "keys": [[0, 0.1], [0.5, 0.45], [s.len, 1.0]]}]),
          prints={"trail": TR, "own": [dict(FP, new=True)]}, lit={"trail": {"all": [[0, 1.0]]}, "own": {"all": [[0, -1], [round(up15 - 0.06, 3), -1], [round(up15 - 0.059, 3), 0.9], [round(up15 + 0.1, 3), 1.0]]}}), "앞 · 천천히 가방 쪽으로", "가방 구멍에서 반짝이가 줄줄, 워비 발 밑 발자국이 빛난다",
     view=[(0, cam(sh)), (s.len, cam(sh, 0.97))], faces={"moko": [(0, "excited_talk"), (hole - 0.14, "amazed_talk"), (s.e(14), "amazed")], "wobi": [(0, "happy"), (0.42, "curious"), (hole + 0.24, "gasp"), (s.len - 0.45, "amazed")]}, speech={"lift": {"moko": 0.03}, "nods": 1.6, "mouth": {"moko": {"swap": {"EH": "AH"}}}})
s.ev(0.0, "sparkles stream out of the hole onto his foot", "bright trickle, like fine sand")
s.ev(up15 + 0.1, "he lifts his foot, the print under it shines", "warm ting")

# ================================================================== 16  "Ah. That's why."   one eye through the hole
s = Shot(16)
AZ16 = 2.0                                                    # as accepted
org = L.place(dict(org=WB, az=AZ16), 0.0, 2.6)
EYE = (-0.66, 3.75)                                            # his eye in the picture: to the side of his middle, height (measured on the grey picture)
sh = on(org, AZ16, 0, 3.0, 0.5, 0.0, dict(wobi=(-EYE[0], -2.6, 0, {}, "wide")), fov=20, tz=EYE[1], tree=False)
ah = s.w(15, 0)
r_ = xy(sh, 1, 0)
t_ = xy(sh, 0, 1)
I0, I1 = xy(sh, 1.9, -0.3), xy(sh, 0.0, 0.0)
IN = [(0.0, 1.0)] + [(0.04 + (ah + 0.10) * u / 8, 1 - ease(u / 8)) for u in range(1, 9)]      # comes in softly, with half shut, smiling eyes
shot(16, [(15, 0, 2)], sh,
     [MOVE("wobi", root_x=[[t, I0[0] * v] for t, v in IN], root_y=[[t, I0[1] * v] for t, v in IN], head_tilt=[[0, 0], [s.len, 0]]),
      EYES("wobi", 0, 0, 0, ah + 0.40), EYES("wobi", -14, -2, ah + 0.42, ah + 0.62), EYES("wobi", 14, -2, ah + 0.64, ah + 0.86), EYES("wobi", 0, 0, ah + 0.9)],
     {"prints": {"trail": []}, "lit": {}, "cloth": {"at": [round(org[0] - 0.75 * t_[0], 3), round(org[1] - 0.75 * t_[1], 3), EYE[1]], "right": [round(v, 4) for v in r_] + [0], "up": [0, 0, 1], "toward": [round(v, 4) for v in t_] + [0], "hole": 0.50, "half": 2.6}},
     "아주 가까이 · 가만히", "구멍으로 커다란 눈이 쏙: 아하!", faces={"wobi": [(0, "happy"), (ah - 0.05, "amazed_talk"), (s.w(15, 1) - 0.1, "excited_talk"), (s.e(15) - 0.12, "bright")]}, speech={"nods": 0}, free=("wobi",), lids_low={"wobi": -40})
for d_ in beats[-1]["do"]:
    if d_["do"] == "eyes_open":
        d_["at"] = round(ah + 0.55, 3)
beats[-1]["do"].append({"who": "wobi", "do": "lids", "lids": 0.20, "at": 0, "until": round(ah + 0.45, 3)})
s.ev(ah - 0.1, "the eye slides into the hole", "small pop")

# ================================================================== 17  "The tree was a surprise..."
s = Shot(17)
sh = on(WB, -20, 6, 10.4, 0.86, 0.15, dict(wobi=(0, 0, 8, {}, "happy")))
tr, su = s.w(16, 1), s.w(16, 4)
shot(17, [(16, 0, 4)], sh,
     [MOVE("wobi", head_turn=[[0, 0], [tr - 0.15, 0], [tr + 0.10, -44], [su - 0.25, -40], [su + 0.1, 0]], head_nod=[[0, 2], [tr + 0.10, -16], [su - 0.25, -14], [su + 0.35, 11], [s.len, 12]], head_tilt=[[0, 0], [tr, 0], [tr + 0.2, -6], [su - 0.1, -5], [su + 0.45, 14], [s.len, 15]],
           torso_pitch=[[0, 0], [tr - 0.1, 2], [tr + 0.15, -4], [su - 0.1, -3], [su + 0.45, 10], [s.len, 11]], root_squash=[[0, 0], [tr - 0.12, 0.03], [tr + 0.1, -0.03], [su - 0.1, -0.02], [su + 0.45, 0.09], [s.len, 0.10]]),
      HANDS("wobi", (0, "rest"), (tr - 0.14, ("rest", (30, 84, 0, 6)), 0.32), (su - 0.14, "shy", 0.45)),
      EYES("wobi", -12, 8, tr - 0.1, su - 0.25), EYES("wobi", 0, -7, su + 0.1)],
     DAY(rings=RG(1, 0, 0, 0), hole_r=HOLE, soft={"wobi": [[0, 0.2], [0.2, 0.2], [0.4, 0.0], [su, 0.0], [su + 0.3, 0.3]]}, bag={"swing": [[0, 10, 4], [0.3, -4, -2], [0.6, 2, 1], [1.0, 0, 0]], "lift": [[0, 0.25], [0.3, 0]]}), "앞 · 아주 천천히 다가간다", "맨 아래 가지만 반짝인다. 깜짝 놀래 주고 싶었는데",
     view=[(0, cam(sh)), (s.len, cam(sh, 0.95))], faces={"wobi": [(0, "touched"), (s.w(16, 0) - 0.14, "gentle_talk"), (su - 0.12, "letdown_talk"), (s.e(16), "letdown")]}, brow_gain={"wobi": [0.35, 1.0]})

# ================================================================== 18  "I am VERY surprised."
s = Shot(18)
sh = on(L.place(dict(org=WB, az=-20), 0.0, 4.3), 128, 8, 12.0, 0.83, 0.0, dict(lolo=(0.45, 0.0, -18, {}, "wide")), tree=False)
a_ = math.radians(128)
rel = (WB[0] - sh["org"][0], WB[1] - sh["org"][1])
# the camera stands behind Wobi: Lolo in front of him, he at the left edge
sh["org"] = L.place(dict(org=WB, az=128), 3.0, -3.6)
sh["who"]["wobi"] = (-2.5, 1.5, 62, {}, "concern")          # from the side: eye, beak and smile are seen
sh["who"]["lolo"] = (1.95, -0.4, -4, {}, "wide")
sh.update(hp=14.4, mid=0.12)
ve, hoo = s.w(17, 2), s.f(35.19)
shot(18, [(17, 0, 3)], sh,
     [MOVE("lolo", head_tilt=[[0, 6], [ve - 0.1, 6], [ve + 0.16, 0], [s.e(17) - 0.1, 0], [s.e(17) + 0.25, -14], [s.len, -14]], head_nod=[[0, 3], [s.w(17, 0), 5], [ve - 0.06, 15], [ve + 0.15, -10], [s.w(17, 3) - 0.02, -6], [s.w(17, 3) + 0.14, 6], [s.w(17, 3) + 0.35, -4], [s.len, 2]],
           torso_pitch=[[0, 3], [ve - 0.06, 9], [ve + 0.15, -6], [s.w(17, 3) + 0.3, -3], [s.e(17) + 0.2, 6], [s.len, 6]], root_squash=[[0, 0], [ve - 0.18, 0], [ve - 0.05, 0.08], [ve + 0.12, -0.06], [s.w(17, 3) + 0.05, 0.03], [s.w(17, 3) + 0.3, -0.02], [s.len, 0]]),
      HANDS("lolo", (0, ("rest", "me")), (ve - 0.14, "cheeks", 0.27), (s.e(17) - 0.12, "chin", 0.3)),
      LOOK("lolo", "wobi", 0, head=0.25, body=0), MOVE("wobi", head_nod=[[0, 24], [ve, 24], [ve + 0.45, 2], [s.f(35.0), -6], [s.len, -8]], head_turn=[[0, -10], [s.len, -14]], torso_pitch=[[0, 6], [ve, 6], [ve + 0.5, 0]], arms_raise=[[0, 6], [ve + 0.3, 8], [s.f(34.85), 10], [s.f(35.10), 70]], root_squash=[[0, 0.07], [ve, 0.07], [ve + 0.5, -0.02], [s.len, -0.03]]), EYES("wobi", 0, -10, 0, ve), EYES("wobi", -4, 2, ve + 0.1)],
     DAY(clean_eyes=0.014, hole_r=HOLE, soft={"wobi": [[0, 0.5]]}, star=[{"from": 0, "until": round(s.e(17) + 0.05, 3)}], bag={}), "워비 어깨너머로 로로 · 가만히", "진심으로 놀랐다고 말해 준다",
     faces={"lolo": [(0, "gentle_talk"), (ve - 0.14, "amazed_talk"), (s.e(17), "touched")], "wobi": [(0, "letdown"), (ve + 0.20, "gasp"), (ve + 0.66, "touched"), (hoo - 0.22, "joy_open")]},
     speech={"lift": {"lolo": 0.03}, "nods": 1.6, "mouth": {"lolo": {"swap": {k: "OH" for k in ("EH", "AH", "S", "EE")}}}})      # she says it with a round, amazed mouth
s.ev(s.e(17) + 0.05, "the sparkle drops off her nose", "tiny ting")

# ================================================================== 19  "Can we help?"
s = Shot(19)
sh = base("blocks", 4)
sh["who"] = dict(wobi=(-5.25, 1.0, 26, {}, "happy"), lolo=(-1.6, -2.6, 0, {}, "happy"), tavi=(2.25, 1.0, -22, {}, "talk"), moko=(5.9, -2.2, -14, {}, "happy"))
sh.update(hp=27.0, mid=0.25, feet=0.73)
he, nod = s.w(18, 2), s.e(18) - 0.08
pt = L.place(sh, -5.45, 2.0)
shot(19, [(18, 0, 2)], sh,
     [MOVE("tavi", torso_pitch=[[0, 0], [0.08, -3], [0.34, 9], [he - 0.05, 9], [he + 0.15, 6], [s.len, 5]], head_nod=[[0, 0], [he - 0.08, 2], [he + 0.12, -9], [s.len, -7]], head_turn=[[0, 15]], head_tilt=[[0, 0], [he - 0.05, 0], [he + 0.18, 11]], root_squash=[[0, 0], [he - 0.06, 0.05], [he + 0.1, -0.05], [he + 0.28, 0]]),
      HANDS("tavi", (0, "rest"), (0.06, "open", 0.24)), HANDS("moko", (0, "rest"), (0.34, "chin", 0.28)), HANDS("lolo", (0, "rest"), (0.52, "chin", 0.28)),
      MOVE("wobi", head_nod=[[0, 0], [nod, 0], [nod + 0.10, 20], [nod + 0.21, -5], [nod + 0.32, 20], [nod + 0.43, -2], [nod + 0.5, -4]], root_squash=[[0, 0], [nod, 0], [nod + 0.10, 0.07], [nod + 0.21, -0.03], [nod + 0.32, 0.07], [nod + 0.43, 0]], arms_raise=[[0, 12], [nod, 10], [nod + 0.30, 86], [s.len, 80]]),
      MOVE("moko", head_nod=[[0, 0], [0.3, 6], [s.len, 2]], torso_pitch=[[0, 0], [0.4, 9]], head_turn=[[0, -6]], head_tilt=[[0, 0], [0.34, 0], [0.64, 11]]), MOVE("lolo", torso_pitch=[[0, 0], [0.5, 6]], head_turn=[[0, -8]], head_tilt=[[0, 0], [0.5, 0], [0.8, -12]])]
     + [LOOK(n, "wobi", 0, head=0.3, body=0) for n in ("tavi", "moko", "lolo")] + [LOOK("wobi", "tavi", 0, head=0.3, body=0)],
     DAY(rings=RG(1, 0, 0, 0), bag={"swing": [[0, 0, 0], [nod, 0, 0], [nod + 0.1, 12, 0], [nod + 0.25, -10, 0], [nod + 0.4, 8, 0]], "lift": [[0, 0.35]]}, branch_side=-1, hole_r=HOLE, flow={"at": [round(v, 3) for v in pt] + [0.04], "keys": [[-0.4, 9]]}, soft={"tavi": [[0, 0.7]], "moko": [[0, 0.4]], "wobi": [[0, 0.9]]},
         glitter=[{"at": [round(v, 3) for v in pt], "r": [1.25, 0.75], "az": 0, "n": 46, "seed": 8, "keys": [[0, 0.0], [0.25, 0.05], [s.len, 1.0]]}]),
     "앞 · 넷이 모인다 · 천천히 다가간다", "우리도 같이 해도 돼? 워비가 온몸으로 끄덕", view=[(0, cam(sh)), (s.len, cam(sh, 0.97))], faces={"tavi": [(0, "gentle_talk"), (s.e(18), "touched"), (s.e(18) + 0.3, "joy_open")], "wobi": [(0, "curious"), (he - 0.02, "gasp"), (s.f(35.85), "joy_open")], "moko": [(0, "happy"), (0.45, "bright")], "lolo": [(0, "happy"), (0.5, "touched")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.5, "mouth": {"tavi": {"shut": 1.0, "open": 1.0, "swap": {"EH": "AH"}}}})
s.ev(nod + 0.1, "Wobi nods, sparkles run into a pool of light", "trickle and a few tings")

# ================================================================== 20  "Big feet! Little feet!"   evening, feet only
s = Shot(20)
AZ20 = 0
ORG20 = (-3.0, 15.0)
sh = on(ORG20, AZ20, 32, 4.5, 0.55, 0.0, {}, fov=20, tree=False, wood=False)      # 1.47 times nearer than the first grey film
A20, HOP20 = -0.60, 1.18                                     # first landing (left of the middle), then one more at the right, then out
T20 = dict(moko=(s.w(19, 0) + 0.02, s.w(19, 1) - 0.02), lolo=(s.w(19, 2) - 0.02, s.w(19, 2) + 0.30), tavi=(s.w(19, 3) + 0.06, s.w(19, 3) + 0.36), wobi=(s.w(19, 3) + 0.62, s.w(19, 3) + 0.92))
LANE = dict(moko=-4.45, lolo=-2.95, tavi=-1.45, wobi=0.05)     # depth: one after the other, each nearer to us, so nobody's body or tail hides a foot that lands
PS, LI, DO = [], {}, []
for n, d in LANE.items():
    spots = [(A20 - (1.15 if n == "moko" else 2.9), d), (A20, d), (A20 + HOP20, d), (A20 + HOP20 + 4.8, d)]
    t1, t2 = T20[n]
    far = [] if n == "moko" else [(A20 - 6.8, d)]            # the others wait farther out: nobody peeks in before his turn
    sh["who"][n] = ((far or spots)[0][0], d, 72, {}, "happy")
    px, py, yaw = L.people(sh)[n][:3]
    DO.append(hops(n, sh, [(a - (far or spots)[0][0], 0) for a, _ in far + spots], [t1 - 0.31] * len(far) + [t1, t2, t2 + 0.33], h=0.42, air=0.25, knee0=0))
    for k, t in ((1, t1), (2, t2)):
        x, y = L.place(sh, *spots[k])
        for lf in (True, False):
            LI[str(len(PS))] = [[0, -1], [round(t - 0.001, 3), -1], [round(t, 3), 0.9], [round(t + 0.1, 3), 1.0]]
            PS.append(dict(SP.under_foot(n, x, y, yaw, lf), scale=1.02, new=True))
DO.append(MOVE("wobi", head_turn=[[0, 48]], head_nod=[[0, -8]], arms_raise=[[0, 46]], arms_swing=[[0, -34]]))
DO.append(MOVE("moko", head_turn=[[0, 55]], head_nod=[[0, -12]]))          # the nearest one looks away from us: no eye is cut by the top edge
EVEN = lambda **k: dict({"evening": True}, **k)                # noqa: E731
shot(20, [(19, 0, 3)], sh, DO, EVEN(no_spots=True, prints={"steps": PS}, lit={"steps": LI}, burst=[[round(t, 3), *L.place(sh, A20 + HOP20 * k, LANE[n]), 0.05, 6 if n != "moko" else 10, 1.2] for n in LANE for k, t in enumerate(T20[n])]),
     "발만 · 위에서 32도 · 발을 따라 천천히 내려온다", "큰 발은 쿵, 작은 발은 콩: 네 친구의 발자국이 차례로 켜진다", free=tuple(LANE),
     view=[(t, dict(cam(sh), ty=round(cam(sh)["ty"] + LANE[n_] + k, 3))) for t, n_, k in ((0, "moko", 0), (T20["moko"][1] + 0.05, "moko", 0), (T20["lolo"][0] - 0.02, "lolo", 0), (T20["lolo"][1] + 0.04, "lolo", 0),
                                                                                       (T20["tavi"][0] - 0.02, "tavi", 0), (T20["tavi"][1] + 0.04, "tavi", 0), (T20["wobi"][0] - 0.02, "wobi", 0), (s.len, "wobi", 0))])      # every friend lands on the same line, a little under the middle
for n in LANE:
    for k, t in enumerate(T20[n]):
        s.ev(t, "%s lands, print lights" % n, "crunch and a bell, %s" % ("low" if n == "moko" else "high"))

# ================================================================== 22  "Wobi! Light it up!"
s = Shot(22)
sh = on((-5.55, 8.35), 15, 8, 16.0, 0.82, 0.0, dict(moko=(1.9, 0.3, -18, {}, "talk"), wobi=(-2.1, -1.0, 22, {}, "happy")), branch=False)
li, up_ = s.w(20, 1), s.f(41.08)
fin = lambda g=1.0: {"prints": {"trail": TR0, "petals": PETALS}, "lit": {"trail": {"all": [[0, 0.8]]}, "petals": {"all": [[0, g]]}}}      # noqa: E731
TR0 = [dict(p, dent=None) for p in TR]
TR0 = [{k: v for k, v in p.items() if k != "dent"} for p in TR0]
JZ = [[0, 0], [up_, 0]] + [[up_ + 0.03 * k, 0.5 * 76 * (0.03 * k) ** 2 + 5 * 0.03 * k] for k in range(1, 20)]
shot(22, [(20, 0, 3)], sh,
     [MOVE("moko", head_nod=[[0, -2], [0.1, 4], [0.3, -12], [li, -8], [s.w(20, 2), 0], [s.w(20, 3) - 0.06, 8], [s.w(20, 3) + 0.16, -18], [up_ + 0.1, -18], [up_ + 0.35, -34]], head_tilt=[[0, 0], [li, 0], [li + 0.25, 8], [s.w(20, 3) - 0.06, 6], [s.w(20, 3) + 0.15, 0]],
           torso_pitch=[[0, 0], [0.1, 3], [0.3, 7], [li, 7], [s.w(20, 3) - 0.06, 12], [s.w(20, 3) + 0.16, -6], [s.len, -5]], root_squash=[[0, 0], [0.1, 0.07], [0.3, -0.05], [0.5, 0], [s.w(20, 2), 0], [s.w(20, 3) - 0.05, 0.10], [s.w(20, 3) + 0.12, -0.07], [s.w(20, 3) + 0.35, 0]]),
      HANDS("moko", (0, "rest"), (0.08, "open", 0.26), (s.w(20, 3) - 0.30, ((8, 74, 0, 6), (8, 74, 0, 6)), 0.28)),
      LOOK("moko", "wobi", 0, up_, head=0.3, body=0), LOOK("wobi", "moko", 0, li + 0.3, head=0.3, body=0), MOVE("wobi", head_tilt=[[0, 0], [0.45, 0], [0.75, 13], [li - 0.05, 12], [li + 0.2, 0]]),
      MOVE("wobi", head_nod=[[0, 0], [li + 0.05, 0], [li + 0.17, 20], [li + 0.34, 0], [up_ - 0.2, -4], [up_ - 0.04, 10], [up_ + 0.1, -18]],
           arms_raise=[[0, 12], [0.5, 12], [0.78, 46], [up_ - 0.50, 20], [up_ - 0.39, 94], [up_ - 0.28, 30], [up_ - 0.17, 94], [up_ - 0.03, 26], [up_ + 0.07, 96], [up_ + 0.17, 20], [up_ + 0.28, 90]],
           lleg_knee=[[0, 0], [up_ - 0.22, 0], [up_ - 0.05, 48], [up_ + 0.06, 0]], rleg_knee=[[0, 0], [up_ - 0.22, 0], [up_ - 0.05, 48], [up_ + 0.06, 0]], lleg_swing=[[0, 0], [up_ - 0.22, 0], [up_ - 0.05, 24], [up_ + 0.06, -6]], rleg_swing=[[0, 0], [up_ - 0.22, 0], [up_ - 0.05, 24], [up_ + 0.06, -6]],
           root_z=JZ, root_squash=[[0, 0], [up_ - 0.2, 0], [up_ - 0.04, 0.10], [up_ + 0.06, -0.08], [s.len, -0.05]])],
     EVEN(soft={"wobi": [[0, 0.9]]}, moko_skin=["armpit"], bag={"swing": [[0, 0, 0], [up_ - 0.4, 0, 0], [up_ - 0.2, 6, 2], [up_, -6, -2]]}, rings=RG(0, 0, 0, 0), **fin()), "앞 · 가만히", "이제 켜 줘! 워비가 날갯짓 두 번에 휙",
     faces={"moko": [(0, "excited_talk"), (s.e(20), "joy_open")], "wobi": [(0, "happy"), (s.w(20, 0) + 0.34, "bright"), (li + 0.3, "amused"), (up_ - 0.2, "joy_open")]}, speech={"lift": {"moko": 0.03}, "nods": 1.6, "mouth": {"moko": {"shut": 1.0, "open": 1.2}}})
beats[-1]["do"].append({"who": "wobi", "do": "puff", "at": round(up_ + 0.03, 3), "until": round(up_ + 0.6, 3), "pos": [round(v, 3) for v in L.place(sh, -2.1, -1.0)] + [0.1], "n": 8, "spread": 1.8, "size": 0.6, "dur": 0.5})
s.ev(up_ - 0.4, "two flaps", "flap, flap")
s.ev(up_, "Wobi jumps out of the picture", "whoosh, snow puff")

# ================================================================== 23  the tree lights up, "From up here..."
s = Shot(23)
sh = dict(base("evening", 2), branch=False)
sh["who"] = {n: (v[0] * 0.92 + dict(moko=0.2, lolo=-0.30).get(n, 0), v[1] + dict(moko=0.4, lolo=-0.75).get(n, 0), v[2] - (18 if n == "moko" else 0), {}, "happy") for n, v in sh["who"].items()}      # room between her gill and his crest: he stands nearer, she farther (sideways there is none: 4 pixels to the edge); counted: no pink before green in any picture
nn = lambda d: [[0, -12 + d], [0.35, -14], [1.2, -30], [s.len, -32]]      # noqa: E731
shot(23, [(21, 0, 2)], sh, [MOVE(n, head_nod=nn(d), arms_raise=[[0, 12], [0.6 + 0.1 * i, 14], [0.9 + 0.1 * i, 40], [s.len, 34]]) for i, (n, d) in enumerate((("moko", 0), ("lolo", -4), ("tavi", 3)))]
     + [MOVE("moko", head_turn=[[0, 0], [0.75, 0], [1.0, -48], [1.35, -46], [1.62, 0]]), MOVE("lolo", head_turn=[[0, 0], [0.95, 0], [1.2, 32], [1.45, 30], [1.7, 0]])],
     EVEN(moko_skin=["tail"], brow_z=dict(moko=-0.16, lolo=-0.16, tavi=-0.16), rings=[UP(s.f(t)) for t in RINGS], rain=[[0.0, 1.2, 46]], **fin()), "낮게 · 나무 아래에서 위로", "아래에서 위로 불이 켜진다", view=[(0, cam(sh, 0.93, tz=-0.9)), (0.15, cam(sh, 0.93, tz=-0.9)), (s.f(RINGS[3]) + 0.25, cam(sh))])
s.ev(0.05, "sparkles rain down", "two shakes of the bag, off screen")
for q, t in enumerate(RINGS):
    s.ev(s.f(t), "ring %d of the tree lights" % (q + 1), "tree bell %d, rising (main)" % (q + 1))

# ================================================================== 24  "it's a flower!"  "A flower?"
s = Shot(24)
sh = dict(base("flower", 1), branch=False, org=(2.2 * math.cos(math.radians(SP.STEM)), 2.2 * math.sin(math.radians(SP.STEM))))
SH24 = [round(1.12 * f(math.radians(SP.STEM)) + k, 3) for f, k in ((math.cos, 0.06), (math.sin, -0.14))]      # the crown sits in the middle of the four petals
sh["who"] = {n: (9.0 * sx * math.sin(math.radians(45)), 9.0 * sy * math.cos(math.radians(45)) - 2.2, 0, {}, "happy_open") for n, sx, sy in (("moko", 1, -1), ("lolo", 1, 1), ("tavi", -1, 1))}
fl_ = s.w(21, 5)
P24 = []                                                     # the same free snow between the crown and every petal: its heaps are uneven, so each petal moves out or in a little (this shot only)
for p_ in PETALS:
    o_ = dict(wobi=0.40, moko=0.10, tavi=0.20, lolo=-0.65)[p_["who"]] / 100 * sh["hp"]
    PETAL_C = math.radians(dict(SP.PETALS)[p_["who"]])      # a whole petal moves together (some of Lolo's pairs were pushed into each other)
    P24.append(dict(p_, x=round(p_["x"] + o_ * math.cos(PETAL_C), 4), y=round(p_["y"] + o_ * math.sin(PETAL_C), 4)))
ring = [[0, 1]]
shot(24, [(21, 3, 5), (22, 0, 1)], sh, [MOVE(n, head_nod=[[0, -52]], torso_pitch=[[0, -14]], arms_raise=[[0, 30]] if n == "tavi" else [[0, 30], [fl_ - 0.05, 30], [fl_ + 0.25, 100], [s.len, 92]]) for n in sh["who"]] + [MOVE("tavi", head_turn=[[0, 0], [s.w(22, 0), 0], [s.w(22, 0) + 0.22, 24], [s.w(22, 1) + 0.05, 20], [s.w(22, 1) + 0.38, -24], [s.len, -24]], head_tilt=[[0, 0], [s.w(22, 0), 0], [s.w(22, 0) + 0.25, 12], [s.len, 12]], arms_raise=[[0, 0], [s.w(22, 0) - 0.05, 0], [s.w(22, 0) + 0.22, 62], [s.len, 58]], arms_elbow=[[0, 0], [s.w(22, 0) - 0.05, 0], [s.w(22, 0) + 0.22, 30]])],
     EVEN(tree_shift=SH24, soft={"moko": [[0, 0.5]], "tavi": [[0, 0.5]], "lolo": [[0, 0.5]]}, rings=[ring] * 4, prints={"trail": TR0, "petals": P24}, lit={"trail": {"all": [[0, 0.7]]}, "petals": {"all": [[0, 0.72], [round(fl_, 3), 0.72], [round(fl_ + 0.25, 3), 1.0]]}}), "곧장 위에서 · 가만히", "친구들 발자국이 커다란 꽃이 되었다",
     faces={"moko": [(0, "beam"), (s.w(22, 1), "bright")], "lolo": [(0, "happy_open"), (fl_ + 0.25, "beam"), (s.w(22, 1) + 0.12, "bright")], "tavi": [(0, "bright"), (s.w(22, 0) - 0.15, "amazed_talk")]}, speech={"lift": {"tavi": 0.03}, "nods": 1.6})
s.ev(fl_, "all petals glow stronger", "soft shimmer")

# ================================================================== 25  "Where?"
s = Shot(25)
TP = (9.0 * math.cos(math.radians(SP.STEM - 45)), 9.0 * math.sin(math.radians(SP.STEM - 45)))
AZ25 = -56                                                    # round the tree that stood before Moko at -60; the two behind stay in their petals
def _turned(s_, d):
    x, y = L.place(dict(org=TP, az=-60), s_, d)
    o = L.place(dict(org=TP, az=AZ25), 0, 0)
    a, b = L.place(dict(org=TP, az=AZ25), 1, 0), L.place(dict(org=TP, az=AZ25), 0, 1)
    return tuple(round(sum((q[i] - o[i]) * ((x, y)[i] - o[i]) for i in (0, 1)), 3) for q in (a, b))
sh = on(TP, AZ25, 30, 15.0, 0.72, -0.15, dict(tavi=(0.25, 0.6, 0, {}, "talk"), moko=(*_turned(-3.25, -7.4), 14, {}, "happy"), lolo=(*_turned(2.5, -8.2), -12, {}, "happy")), branch=False)
wr, lf = s.w(22, 2), s.e(22) - 0.10
shot(25, [(22, 2, 2)], sh,
     [MOVE("tavi", head_turn=[[0, -6], [0.14, -38], [0.32, -38], [0.50, 36], [0.56, 34], [0.71, 4], [s.len, 2]], torso_yaw=[[0, 0], [0.14, -12], [0.32, -12], [0.52, 12], [0.58, 10], [0.72, 0]], head_nod=[[0, 2], [0.56, 3], [0.66, 5], [0.73, 5], [0.90, -12], [s.len, -13]], torso_pitch=[[0, 0], [0.73, 2], [0.87, -5]],
           rleg_swing=[[0, 0], [lf - 0.02, 0], [lf + 0.15, 50], [s.len, 46]], rleg_knee=[[0, 0], [lf - 0.02, 0], [lf + 0.15, 24], [s.len, 22]], root_squash=[[0, 0], [lf - 0.08, 0.07], [lf + 0.1, -0.05], [lf + 0.3, 0]], head_tilt=[[0, 9], [0.32, 9], [0.52, -11], [0.64, -8], [0.86, 13], [s.len, 14]]),
      HANDS("tavi", (0, "ask")),
      MOVE("moko", head_nod=[[0, 2], [s.f(45.54), 2], [s.f(45.64), -9], [s.f(45.76), 0], [s.f(45.88), -8], [s.f(46.0), 0], [s.f(46.12), -6]], root_squash=[[0, 0], [s.f(45.54), 0], [s.f(45.66), 0.05], [s.f(45.78), 0], [s.f(45.9), 0.05], [s.f(46.02), 0]]),
      HANDS("lolo", (0, "rest"), (0.36, "chin", 0.28)), HANDS("moko", (0, "rest"), (0.16, "belly", 0.28)), MOVE("lolo", head_tilt=[[0, 0], [0.36, 0], [0.7, 11]])]
     + [LOOK(n, "tavi", 0, head=0.3, body=0) for n in ("moko", "lolo")],
     EVEN(rings=[ring] * 4, burst=[[round(lf + 0.08, 3), *L.place(sh, -0.45, 0.4), 0.4, 8, 0.7]], **fin(), brow_z=dict(tavi=-0.07), soft={"tavi": [[0, 0.9], [0.5, 0.9], [0.62, 0.9], [0.74, 0.9], [0.87, 0.3]]}, one_brow={"tavi": [[0, 1.2], [0.5, 1.2], [0.66, 0], [0.76, 0], [0.92, 1.6]]}), "위에서 27도 · 가만히", "어디? 자기 꽃잎 한가운데 서 있다",
     faces={"tavi": [(0, "amazed_talk"), (0.62, "amazed"), (0.80, "curious")], "moko": [(0, "bright"), (0.30, "amused"), (s.f(45.54), "joy")], "lolo": [(0, "bright"), (0.52, "amused"), (s.f(45.87), "happy_open")]})
s.ev(lf + 0.08, "sparkles under his foot", "tiny tings")

# ================================================================== 26  "You made it prettier!"
s = Shot(26)
sh = dict(base("evening", 0), branch=False, wood=False, org=TP, az=-111.4, el=13, fov=58, hp=24.2, feet=0.68, mid=-0.05)      # Tavi's own petal lies before them
sh["who"] = dict(wobi=(-4.85, -1.0, 16, {}, "talk"), lolo=(-2.2, -8.4, -4, {}, "happy"), tavi=(2.05, -1.4, -10, {}, "happy"), moko=(6.3, -5.9, -14, {}, "happy"))
pr, ahh = s.w(23, 3), s.f(47.57)
LAST = min(range(len(PETALS)), key=lambda i: (PETALS[i]["x"] - L.place(sh, 2.9, 0.6)[0]) ** 2 + (PETALS[i]["y"] - L.place(sh, 2.9, 0.6)[1]) ** 2)
LP = (PETALS[LAST]["x"], PETALS[LAST]["y"])
ting = s.f(48.00)                                            # earlier since the second review: after it his happy face is held to the end
laugh = lambda t: [[t - 0.05, 0], [t + 0.12, -10], [t + 0.5, -8], [t + 0.8, 0]]      # noqa: E731
shot(26, [(23, 0, 3)], sh,
     [MOVE("wobi", head_turn=[[0, 20], [s.w(23, 1) + 0.1, 30], [pr + 0.1, 22], [s.len, 10]], head_nod=[[0, 2], [s.w(23, 0) + 0.1, 6], [s.w(23, 1) + 0.15, -2], [pr - 0.04, 11], [pr + 0.2, -8]] + [[t, v] for t, v in laugh(ahh + 0.1)], head_tilt=[[0, 0], [pr - 0.05, 0], [pr + 0.25, 14], [ahh, 12], [ahh + 0.25, 0]],
           torso_pitch=[[0, 0], [s.w(23, 0), -2], [s.w(23, 0) + 0.26, 8], [pr - 0.04, 10], [pr + 0.2, -3], [s.len, 0]], root_squash=[[0, 0], [pr - 0.04, 0.07], [pr + 0.14, -0.05], [pr + 0.34, 0]]),
      HANDS("wobi", (0, "rest"), (s.w(23, 0) - 0.04, "open", 0.26), (pr - 0.06, "chin", 0.28), (ahh + 0.02, "up", 0.34), (ting + 0.45, ((8, 60, 0, 12), (8, 60, 0, 12)), 0.4)),
      HANDS("tavi", (0, "rest"), (s.w(23, 1) + 0.12, "belly", 0.28), (ahh - 0.02, "rest", 0.24)), HANDS("moko", (0, "rest"), (pr + 0.10, ("rest", "me"), 0.26), (ahh - 0.02, "up", 0.34), (ting + 0.5, ((8, 60, 0, 12), (8, 60, 0, 12)), 0.4)), HANDS("lolo", (0, "rest"), (pr - 0.02, "cheeks", 0.28), (ahh + 0.06, "up", 0.34), (ting + 0.55, ((8, 60, 0, 12), (8, 60, 0, 12)), 0.4)),
      MOVE("tavi", head_turn=[[0, -8], [s.w(23, 1), -10], [s.w(23, 1) + 0.35, -24], [pr + 0.3, -24], [ahh + 0.02, -6], [ahh + 0.20, 20], [ting + 0.06, 22], [ting + 0.24, 2], [s.len, 0]], head_nod=[[0, 0], [ahh + 0.02, 0], [ahh + 0.20, 14], [ting + 0.06, 15], [ting + 0.21, -13], [ting + 0.42, -9], [ting + 0.58, -12], [s.len, -10]],
           torso_pitch=[[0, 0], [ahh + 0.02, 0], [ahh + 0.20, 6], [ting + 0.06, 6], [ting + 0.24, -2]], arms_raise=[[0, 0], [ting + 0.04, 0], [ting + 0.28, 76], [s.len, 70]], head_tilt=[[0, 0], [s.w(23, 1) + 0.12, 0], [s.w(23, 1) + 0.42, -12], [ahh - 0.05, -12], [ahh + 0.2, 0]], root_squash=[[0, 0], [ting + 0.02, 0.03], [ting + 0.18, -0.05], [ting + 0.36, 0], [s.len, 0]]),
      MOVE("lolo", head_nod=[[0, 0]] + laugh(ahh + 0.06), head_tilt=[[0, 0], [pr, 0], [pr + 0.3, -12], [ahh, -12], [ahh + 0.3, 0]]), MOVE("moko", head_nod=[[0, 0]] + laugh(ahh + 0.02), head_tilt=[[0, 0], [pr + 0.1, 0], [pr + 0.4, 11], [ahh, 11], [ahh + 0.25, 0]],
                                                                                                                              root_squash=[[0, 0], [ahh, 0.05], [ahh + 0.14, -0.05], [ahh + 0.34, 0]])]
     # the film's last 1.3 s (0.8 s longer since 2027-01-01: room for the last bell): all happy, breathing, swaying a little, one blink each
     + [MOVE(n, head_tilt=[[0, 0], [ting + 0.35, 0], [ting + 0.35 + 0.55 * q, 3.5 * q], [s.len, -3.0 * q]], root_squash=[[ting + 0.45, 0], [ting + 0.80, 0.018], [ting + 1.15, -0.008], [s.len, 0.012]], torso_roll=[[0, 0], [ting + 0.4, 0], [ting + 0.95, 1.6 * q], [s.len, -0.8 * q]]) for n, q in (("wobi", 0.9), ("moko", 1.0), ("lolo", 0.75), ("tavi", 0.8))]
     + [LOOK(n, "wobi", pr - 0.3, ahh + 0.1, head=0.3, body=0) for n in ("tavi", "moko", "lolo")] + [EYES("tavi", 8, -14, ahh + 0.12, ting + 0.10), LOOK("tavi", "camera", ting + 0.14, only="eyes")],
     EVEN(rings=[ring] * 4, brow_z=dict(tavi=-0.04), bag={"swing": [[0, 0, 0]]}, prints=fin()["prints"], lit={"trail": {"all": [[0, 0.8]]}, "petals": {"all": [[0, 1.0]], str(LAST): ON(ting)}}, soft={"moko": [[0, 0.5]], "wobi": [[0, 0.9]], "tavi": [[0, 0.5], [ting + 0.06, 0.5], [ting + 0.16, 0.0]]}, burst=[[round(ting, 3), PETALS[LAST]["x"], PETALS[LAST]["y"], 0.05, 10, 0.9]]),
     "앞 · 워비에서 넷으로 물러난다", "너희랑 같이 해서 더 예쁘다", view=[(0, cam(sh, 0.965)), (0.4, cam(sh, 0.965)), (ahh + 0.25, cam(sh))],
     faces={"wobi": [(0, "gentle_talk"), (pr - 0.14, "excited_talk"), (s.e(23), "touched"), (ahh, "joy_open"), (s.f(48.5), "happy")], "tavi": [(0, "happy"), (s.w(23, 1) + 0.25, "touched"), (ahh + 0.12, "amazed"), (ting + 0.06, "beam"), (s.f(48.5), "happy")],
            "moko": [(0, "happy"), (pr + 0.25, "bright"), (ahh + 0.02, "joy_open"), (s.f(48.5), "happy")], "lolo": [(0, "happy"), (pr - 0.02, "amazed"), (ahh + 0.04, "happy_open"), (s.f(48.6), "happy")]}, speech={"lift": {"wobi": 0.03}, "nods": 1.6, "mouth": {"wobi": {"shut": 1.0, "open": 1.2}}}, sun_az=-111.4 - 38)
for d_ in beats[-1]["do"]:
    if d_["do"] == "eyes_open" and d_["who"] != "tavi":      # the others blink once, one after the other; his eyes stay open
        d_["until"] = round(ting + 0.3, 3)
beats[-1]["do"] += [{"who": n, "do": "blink", "at": round(ting + q, 3)} for n, q in (("lolo", 0.55), ("wobi", 0.8), ("moko", 1.05))]
s.ev(ahh, "all four are happy together", "ahh!")
s.ev(ting, "the last print lights up", "last single bell (main)")

# ------------------------------------------------------------------ write
if __name__ == "__main__":
    plan = {"title": "The Sparkly Footprints", "avatars": "assets/avatars_film6", "cast": {n: n for n in ("tavi", "moko", "lolo", "wobi")}, "heights": True, "acting": {"listen": False}, "motion": "smooth",
            "lips": "lips.json", "brow_gain": {"lolo": [1.7, 1.6]}, "lips_clean": {"shut": []}, "kids_look": "toon3d", "look": "toon3d", "arm_table": True, "beats": beats}
    got = " ".join(b["text"] for b in beats).split()
    assert got == WORDS, [(i, a, b) for i, (a, b) in enumerate(zip(got, WORDS)) if a != b][:3]
    os.makedirs(OUT, exist_ok=True)
    for q in ("timings.json", "lips.json", "voice_lines.json", "audio", "takes"):      # audio: how loud a word is opens the mouth
        if not os.path.exists(os.path.join(OUT, q)):
            os.symlink(os.path.join(CLIP, q), os.path.join(OUT, q))

    def save():                                              # in one go: a running preview opens plan.json at every shot (for the times) and never meets half a file
        with open(os.path.join(OUT, "plan.json.new"), "w", encoding="utf8") as fh_:
            json.dump(plan, fh_, ensure_ascii=False, indent=1)
        os.replace(os.path.join(OUT, "plan.json.new"), os.path.join(OUT, "plan.json"))
    save()
    sys.path[:0] = [os.path.join(W, "bounce", "camera"), os.path.join(W, "bounce", "tools"), W]
    os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))
    import plan_story
    for n, who in STEPPED.items():                           # steps: the lower sole lies on the snow in every picture (measured on the bake)
        for m, parts in who.items():
            i = NUMS.index(n)
            F = plan_story.build_beat(plan_story.Plan(OUT), i).bake(24)["frames"]
            low = [min(f["actors"][m]["feet"][q][2] for q in (0, 1)) for f in F]
            on_ = [any(t0 - 0.05 <= k / 24 <= t1 + 0.05 for _, t0, t1 in parts) for k in range(len(F))]
            beats[i]["do"].append({"who": m, "do": "curve", "at": 0, "ch": {"root.z": [[round(k / 24, 4), round(-v, 4) if o else 0.0] for k, (v, o) in enumerate(zip(low, on_))]}})
    save()
    cw, ct = [], []
    for q, (wd_, t_) in enumerate(zip(WORDS, TIMES)):
        cw.append(wd_), ct.append(t_)
        nxt = TIMES[q + 1][0] if q + 1 < len(TIMES) else TM["duration"] + 9
        c_ = [t for t in CUT.values() if t_[0] + 0.25 < t < nxt - 0.02 and t < TM["duration"]]
        if q + 1 == len(TIMES):
            c_ = [t_[1] + 0.7]                                # the last word does not stand under the long ending
        if c_:
            cw.append(""), ct.append([round(c_[0] - 0.01, 4), nxt])
    json.dump({"about": "timings.json with empty words: no caption stays over a cut", "words": cw, "times": ct, "low": [[round(t, 3) for t in (CUT[n] - (0.5 if n == 5 else 0), END[n])] for n in (5, 22)]}, open(os.path.join(OUT, "captions.json"), "w"), indent=0)
    with open(os.path.join(OUT, "picture_events.tsv"), "w") as fh:
        fh.write("time_s\tshot\tpicture event\tsound it wants\n" + "".join("%.3f\t%d\t%s\t%s\n" % v for v in sorted(EVENTS)))
    print("plan: %d shots, %.2f s" % (len(beats), TM["duration"]), " ".join("%d:%.2f" % (n, END[n] - CUT[n]) for n in NUMS))
