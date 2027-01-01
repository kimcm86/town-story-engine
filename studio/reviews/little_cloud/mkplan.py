"""Film 5 "Pipo's Tiny Puff": writes bounce/clips/little_cloud/plan.json (and captions.json).   python3 studio/reviews/little_cloud/mkplan.py

One beat = one shot, 1 to 24 as in the storyboard. Places, cameras and first poses are the ones the VP passed on the still board
(bounce/scenes/little_cloud_layout.py, SHOTS); here they move. Every time hangs on a spoken word of timings.json: w(line, word) and e(line, word)
are seconds of the film, at(...) turns them into seconds of the shot. New voices: run this file again, nothing else.
Places are studs from the hilltop. A friend's right is the left side of the picture when he faces us; turn + = to the right of the picture."""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves")]
import little_cloud_layout as L  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "little_cloud")
FPS, PRE = 24, 0.05
TM = json.load(open(os.path.join(CLIP, "timings.json"), encoding="utf8"))
WORDS, TIMES, LINES = TM["words"], TM["times"], ["" if ln.get("off") else ln["text"] for ln in json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"]]
WHO = [ln["who"] for ln in json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"]]
W0, _k = [], 0
for _l in LINES:
    W0.append(_k)
    _k += len(_l.split())
assert _k == len(WORDS), "script words"
# The CEO took the narrator's "Plop!" and "Up, up, up" out (2027-01-01: a real sound, and nothing said three times). The picture was drawn to these old
# word times and keeps them; captions and beat starts take the words as spoken now.
PIC = {(1, 0): 0.15, (7, 0): 12.415, (7, 1): 12.835, (7, 2): 13.115, (7, 3): 13.695, (21, 0): 39.031, (21, 1): 39.471, (21, 2): 39.771, (21, 3): 40.141}
spoken = lambda n, k: TIMES[W0[n - 1] + k][0]                 # noqa: E731
w = lambda n, k: PIC.get((n, k)) or spoken(n, k)              # noqa: E731
e = lambda n, k=-1: TIMES[(W0[n - 1] + k) if k >= 0 else W0[n - 1] + len(LINES[n - 1].split()) - 1][1]      # noqa: E731
BY = {s["shot"]: s for s in L.SHOTS}

# ------------------------------------------------------------------ the cuts: seconds of the film, always from a word
CUT = {1: 0.0, 2: w(3, 1) - 0.30, 3: w(4, 0) - 0.40, 4: w(4, 4) - 0.08, 5: w(6, 0) - 0.33, 6: w(7, 0) - 0.42, 7: w(8, 0) - 0.20, 8: w(10, 0) - 0.02,
       9: w(11, 0) - 0.42, 10: w(12, 0) - 0.02, 11: w(13, 0) - 0.30, 12: w(14, 0) - 0.55, 13: w(15, 0) - 0.32, 14: w(16, 0) - 0.20, 15: w(17, 0) - 0.22,
       16: w(18, 0) - 0.20, 17: e(18) + 0.14, 18: w(19, 0) - 0.42, 19: w(19, 1) + 0.04, 20: w(20, 0) - 0.02, 21: w(21, 0) - 0.18, 22: w(22, 0) - 0.20,
       23: w(23, 0) - 0.24, 24: w(24, 0) - 0.14, 25: TM["duration"]}
CUT = {n: round(round(t * FPS) / FPS, 4) for n, t in CUT.items()}      # on drawn frames
# the words that start in each shot: (line, first word, last word)
beats, NAMES = [], ("pipo", "bomi", "miso", "tali")


class Shot:
    def __init__(self, n):
        self.n, self.t0, self.len = n, CUT[n], CUT[n + 1] - CUT[n]
        self.w = lambda ln, k: round(w(ln, k) - self.t0, 3)
        self.e = lambda ln, k=-1: round(e(ln, k) - self.t0, 3)


def F(who, face, at=0.0):
    return {"who": who, "do": "face", "face": face, "at": round(at, 3)}


def LOOK(who, target, at=0.0, until=None, **k):
    if isinstance(target, tuple):
        target = [round(target[0] + L.TOP[0], 3), round(target[1] + L.TOP[1], 3), round(target[2] + L.TOP_Z, 3)]
    return dict({"who": who, "do": "look_at", "target": target, "at": round(at, 3), "until": round(until if until is not None else 9.0, 3)}, **k)


def EYES(who, right, up, at=0.0, until=None):
    """only the eyes (degrees; right of the picture, up)"""
    return LOOK(who, {"right": right, "up": up}, at, until, only="eyes")


def MOVE(who, **ch):
    """extra motion on top of the first pose: channel (head_nod ...) = [[t, value], ...], smooth between the keys"""
    out = {}
    for c, ks in ch.items():
        got = []
        for t, v in ks:
            t = round(t + PRE, 4) if t > 0 else 0
            if len(got) > 1 and t < got[-1][0]:                   # two words closer than the move between them: the later word wins
                print("  tight: %s %s at %.2f s" % (who, c, t))
                while len(got) > 1 and t < got[-1][0]:
                    got.pop()
            if not got or t > got[-1][0]:
                got.append([t, round(v, 3)])
        out[c.replace("_", ".")] = got
    return {"who": who, "do": "curve", "at": -PRE, "ch": out}


def OPEN(who, a=0.0, b=9.0):
    return {"who": who, "do": "eyes_open", "at": round(a, 3), "until": round(b, 3)}


def CLOUD_AT(x, y, z):
    return (x, y, z)


def cam(sh, **over):
    """the solved camera of a shot of the board, in the set"""
    c = L.camera(dict(BY[sh] if isinstance(sh, str) else sh, **over))
    return {k: round(v, 4) for k, v in dict(c, tx=c["tx"] + L.TOP[0], ty=c["ty"] + L.TOP[1], tz=c["tz"] + L.TOP_Z).items()}


def closer(c, k, **d):
    """the same picture k times as near (below 1 = in), moved by d"""
    c = dict(c, dist=round(c["dist"] * k, 4))
    for q, v in d.items():
        c[q] = round(c[q] + v, 4)
    return c


def steps(who, t, dur, dx, dy, yaw, n=2, lift=0.16, lead=0):
    """n small steps from (dx, dy) away to the place the friend stands in: the foot that carries stays where it is.
    dx, dy: where he comes from, studs from his place. yaw: the way he faces (degrees)."""
    leg = 0.95                                              # hip over the grass (these friends have short legs)
    a = math.radians(yaw)
    fwd, side = -dx * -math.sin(a) + -dy * math.cos(a), -dx * math.cos(a) + -dy * math.sin(a)      # how far ahead and to his right he goes
    m = 24
    body = lambda u: L_s(u)                                 # noqa: E731
    keys = {c: [] for c in ("root.x", "root.y", "lleg.swing", "rleg.swing", "lleg.knee", "rleg.knee", "lleg.raise", "rleg.raise")}
    for q in range(m + 1):
        u = q / m
        b = body(u)
        T = t + dur * u
        keys["root.x"].append([T, dx * (1 - b)])
        keys["root.y"].append([T, dy * (1 - b)])
        for i, lg in enumerate(("lleg", "rleg")):
            mine = [k for k in range(n) if (k + lead) % 2 == i]      # the steps this foot makes; each one carries it to where the body ends
            pos = 0.0
            up = 0.0
            for c, k in enumerate(mine):
                g = min(1.0, (k + 2) / n) if k + 2 < n + 1 else 1.0
                goal = 1.0 if c == len(mine) - 1 else g
                v = max(0.0, min(1.0, u * n - k))
                pos += (goal - pos) * L_s(v)
                up += math.sin(math.pi * v) if 0 < v < 1 else 0.0
            r = pos - b
            keys[lg + ".swing"].append([T, math.degrees(math.atan2(fwd * r, leg)) + 14 * up])
            keys[lg + ".raise"].append([T, (-1 if i == 0 else 1) * math.degrees(math.atan2(side * r, leg))])
            keys[lg + ".knee"].append([T, 30 * up])
    return MOVE(who, **{c.replace(".", "_"): ([[0, ks[0][1]]] if ks[0][0] > 0 else []) + ks for c, ks in keys.items()})


def hop_to(who, t, dur, dx, dy, h=0.55):
    """one proud two-footed hop from (dx, dy) away to the place he stands in: load, air (a true arc), soft landing. Feet move in the air only."""
    up, down = t + 0.28 * dur, t + 0.86 * dur                      # leaves and meets the grass
    air = [q / 10 for q in range(11)]
    T = lambda q: up + (down - up) * q                             # noqa: E731
    way = lambda c: [[0, c], [up, c]] + [[T(q), c * (1 - q)] for q in air[1:]]      # noqa: E731
    leg = [[0, 0], [up, 0], [T(0.45), 30], [T(0.85), 4], [down, 0]]
    return MOVE(who, root_x=way(dx), root_y=way(dy), root_z=[[0, 0], [up, 0]] + [[T(q), 4 * h * q * (1 - q)] for q in air[1:]],
                lleg_knee=leg, rleg_knee=leg)


def trunk(*blow_, puff=()):
    """Bomi blows through his trunk (model shapes): "blow" 0 = curled .. 1 = straight up, "puff" = a little air in the cheeks.
    A puff (VP): the tip dips while he breathes in, swings up as the air leaves, kicks back a little and stands again."""
    return [{"who": "bomi", "do": "shape", "shape": n, "keys": [[round(t, 3), v] for t, v in ks]} for n, ks in (("blow", blow_), ("puff", puff)) if ks]


def kick(t, back=0.12):
    """the air leaves at t: the tip swings up to straight, kicks back, stands"""
    return (t + 0.05, 1.0), (t + 0.13, 1.0 - back), (t + 0.27, 1.0)


def pic(az, right, toward, up):
    """a way in the picture (to the right, toward the camera, up) as studs of the set"""
    x, y = L.place({"az": az}, right, toward)
    return [round(x, 3), round(y, 3), round(up, 3)]


def aside(p, az, right):
    """moves a friend's place to the right in the picture (studs)"""
    dx, dy, _z = pic(az, right, 0, 0)
    p[0], p[1] = round(p[0] + dx, 3), round(p[1] + dy, 3)


PUFF_R = 0.28                                                # PIPO'S PUFF looks the same in 15, 20 and 21: one round ball and two tiny ones after it


def tiny(who_at, way, life, size=1.0, az=0, tail=True, beak=0.0):
    """one puff from the tip of Pipo's beak at who_at: way(u) -> (right, toward, up) in the picture for u 0..1 of its life; grows at once, fades at the end"""
    out = []
    for late, k in ((0.0, 1.0), (0.07, 0.42), (0.13, 0.26)) if tail else ((0.0, 1.0),):
        ks = []
        for q in range(13):
            u = q / 12
            grow = min(1.0, 0.35 + u * life / 0.10 * 0.65) * (min(1.0, (1 - u) / 0.25) if life < 0.5 else 1.0)
            ks.append([round(who_at + late + u * life, 3)] + pic(az, *way(max(0.0, u - late * 0.4))) + [round(max(0.02, size * k * grow), 3)])
        out.append({"r": PUFF_R, "line": True, "beak": {"who": "pipo", "at": round(who_at + beak, 3)}, "keys": ks})
    return out


SINK = {"bomi": [0.15, 0.08]}                                # his round soles stood on their middle and the lower leg did not reach: hips lower, soles a little in the grass


def L_s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def first(sh, start=None, drop=()):
    """the first pose of a shot of the board: who stands where, turned how -> (place, do)"""
    s, place, do = BY[sh], {}, []
    for n, (x, y) in L.people(s).items():
        if n in drop:
            continue
        x, y = (start or {}).get(n, (x, y))
        turn, joints, face = s["who"].get(n, L.HAPPY)
        place[n] = [round(x + L.TOP[0], 3), round(y + L.TOP[1], 3), round(s["az"] + turn, 2)]
        j = {k: v for k, v in joints.items() if not k.endswith(".raise")}
        if j:
            do.append(MOVE(n, **{k.replace(".", "_"): [[0, v]] for k, v in j.items()}))
    return place, do


# a lean turns the whole friend round a place above his hips: studs his hips go for one degree (forward or back, sideways); measured on the models
HIPS = dict(pipo=(0.040, 0.0435), bomi=(0.0435, 0.0445), miso=(0.035, 0.0405), tali=(0.031, 0.0315))


def shot(n, words, view, do, place, cloud, ko, why, faces=None, quiet=(), **kw):
    s = Shot(n)
    text = " ".join(" ".join(WORDS[W0[a - 1] + p:W0[a - 1] + q + 1]) for a, p, q in words)
    faces = faces or {}
    for who in place:
        mine = sorted(faces.get(who, [(0.0, "happy")]))
        do = do + [F(who, f, t) for t, f in mine]
        if who not in quiet:
            do = do + [OPEN(who)]
    for d in [d for d in do if d["do"] == "curve" and d["who"] in place]:      # a lean bends at the hips: the legs turn back and the hips stay over the feet
        a = math.radians(place[d["who"]][2])
        for c, legs, gain, way in (("torso.pitch", (("lleg.swing", 1), ("rleg.swing", 1)), HIPS[d["who"]][0], (-math.sin(a), math.cos(a))),
                                   ("torso.roll", (("lleg.raise", -1), ("rleg.raise", 1)), HIPS[d["who"]][1], (math.cos(a), math.sin(a)))):
            if c in d["ch"]:
                ks = d["ch"][c]
                ch = {lg: [[t, round(k * v, 3)] for t, v in ks] for lg, k in legs}
                ch.update({r: [[t, round(gain * v * q, 4)] for t, v in ks] for r, q in zip(("root.x", "root.y"), way)})
                do = do + [{"who": d["who"], "do": "curve", "at": d["at"], "ch": ch}]
    lim = {"name": "S%02d" % n, "ko": ko, "why": why, "at": 0, "view": [[round(t, 3), c] for t, c in view], "on": list(place)[:1] if n not in (18, 21) else [], "ok": ["BACK", "EDGE", "TINY", "BLOCK", "CLOSE", "HEAD"]}
    first_w = "w0" if words else "prev"
    ref = spoken(words[0][0], words[0][1]) if words else e(18)
    b = {"text": text, "start": "%s%+.4f" % (first_w, s.t0 - ref), "set": "kids_hill_cloud", "life": [0, 0], "ground": "hill", "hill_legs": "calm", "place": place, "do": do, "shots": [lim], "cloud": cloud}
    if n in (5, 12, 14, 16, 22, 23, 24):                      # the shots with a gap over 0.05 stud under a sole (meshfeet.py)
        b["hill_sink"] = {k: [0.20, 0.13] if n == 5 else v for k, v in SINK.items() if k in place}
    b.update(kw)
    if "home" in text:
        b["not_shown"] = {"home": "the big clouds are the home"}
    beats.append(b)


def blow(who, a, b, sound="u"):
    return {"who": who, "at": round(a, 3), "until": round(b, 3), "sound": sound}


BIG = {"at": list(L.OVER["at"]), "low": L.BIG_LOW}
SKY = {"at": list(L.SKY["at"]), "low": L.SKY["low"]}
GB, GC, GD, GE = (L.GROUPS[k] for k in "BCDE")

# ================================================================== 1  (plop: a real sound) ... Is it night already?
s = Shot(1)
P, D = first("1")
c1 = closer(cam("1"), 1.0, tz=-0.85)
land = s.w(1, 0)
wob = [s.w(2, 1), s.w(2, 3), s.w(2, 5)]
out1 = s.w(2, 5) + 0.04                                       # "already?": the eyes pop out (VP: not sooner, or the joke breaks)
tip = s.w(2, 0) - 0.15                                        # "W-what happened?": both wing tips feel their way out of the fluff
shot(1, [(2, 0, 5), (3, 0, 0)], [(0, c1), (s.len, closer(c1, 0.95))],
     D + [MOVE("pipo", head_nod=[[0, 13], [land, 13], [land + 0.12, 22], [land + 0.5, 0]], root_squash=[[0, 0], [land, 0], [land + 0.08, 0.10], [land + 0.30, -0.02], [land + 0.46, 0]],
               torso_roll=[[0, 0], [wob[0] - 0.12, 0], [wob[0] + 0.18, -8], [wob[1] - 0.05, -7], [wob[1] + 0.35, 8], [wob[2] - 0.05, 7], [wob[2] + 0.35, -4], [wob[2] + 0.75, 0]],
               lleg_swing=[[0, 0], [wob[0], 0], [wob[0] + 0.13, 20], [wob[0] + 0.3, 0], [wob[2], 0], [wob[2] + 0.13, 18], [wob[2] + 0.3, 0]],
               lleg_knee=[[0, 0], [wob[0], 0], [wob[0] + 0.13, 38], [wob[0] + 0.3, 0], [wob[2], 0], [wob[2] + 0.13, 34], [wob[2] + 0.3, 0]],
               rleg_swing=[[0, 0], [wob[1], 0], [wob[1] + 0.13, 20], [wob[1] + 0.3, 0]], rleg_knee=[[0, 0], [wob[1], 0], [wob[1] + 0.13, 38], [wob[1] + 0.3, 0]],
               arms_raise=[[0, 0], [tip, 0], [tip + 0.16, 82], [tip + 0.40, 70], [tip + 0.62, 84], [tip + 0.84, 70], [tip + 1.06, 82], [out1 - 0.25, 78], [out1 - 0.02, 78], [out1 + 0.12, 90], [out1 + 0.4, 80], [9, 80]],
               arms_swing=[[0, 0], [tip, 0], [tip + 0.3, 14], [tip + 0.52, -12], [tip + 0.74, 14], [tip + 0.96, -10], [out1, 0]]),
          EYES("pipo", 0, -10, 0, out1), EYES("pipo", -16, 0, out1 + 0.02, out1 + 0.38), EYES("pipo", 16, 3, out1 + 0.42)], P,
     {"az": -15, "tulips": [1, 2], "small": {"keys": [{"t": 0, "on": "pipo", "kind": "normal", "d": [0, 0, 1.35]}, {"t": land, "on": "pipo", "kind": "normal", "d": [0, 0, 0.1], "ease": "fall"},
                                                       {"t": land + 0.17, "on": "pipo", "kind": "cover", "ease": "line"},
                                                       # a hair up while the eyes look to the side: no lower lid in the holes
                                                       {"t": out1 - 0.02, "on": "pipo", "kind": "cover"}, {"t": out1 + 0.13, "on": "pipo", "kind": "cover", "d": [0, 0, 0.05]},
                                                       {"t": out1 + 0.28, "on": "pipo", "kind": "cover", "d": [0, 0, 0.05]}, {"t": out1 + 0.48, "on": "pipo", "kind": "cover"}], "lag": 0.0,
                                               "sq": [[land + 0.13, 0.12]], "look": [[0, 0, 0], [land, 0, 0], [land + 0.12, 0, 2.2]], "lids": [[0, 0.12], [out1 - 0.02, 0.12], [out1, 0]]},
      "peep": {"who": "pipo", "z": 3.10, "lids": -80, "keys": [[0, 0, 0], [out1, 0, 0], [out1 + 0.07, 1, 0], [out1 + 0.10, 1, -1], [out1 + 0.24, 1, -1], [out1 + 0.32, 1, 1], [9, 1, 1]]}},
     "가슴 높이, 조금 왼쪽 · 아주 천천히 다가간다", "하늘에서 쏙: 주황 발만 보인다. 누구지?")

# ================================================================== 2  "That's a cloud!"
s = Shot(2)
P, D = first("2")
hop = s.w(3, 3) + 0.06
aside(P["tali"], 12, 0.55)      # clear of Bomi's cheek
sat = hop + 0.42
shot(2, [(3, 1, 3)], [(0, cam("2"))],
     D + [MOVE("tali", torso_pitch=[[0, -6], [0.32, 1], [0.5, 0]], head_nod=[[0, -12], [0.36, 2], [0.55, 0]], torso_roll=[[0, -3], [0.36, 1], [0.55, 0]]),
          MOVE("pipo", head_nod=[[0, 1], [hop, 1], [hop + 0.16, 0], [sat, 0], [sat + 0.08, 5], [sat + 0.3, 0]],
               root_squash=[[0, 0], [hop - 0.01, 0], [hop + 0.09, 0.04], [hop + 0.26, 0]]),
          LOOK("tali", "pipo", 0, head=0.3, body=0), EYES("pipo", 14, 0, 0, hop + 0.1), EYES("pipo", 0, 22, hop + 0.14)], P,
     {"az": 12, "tulips": [0, 1, 2], "small": {"lag": 0.0, "keys": [{"t": 0, "on": "pipo", "kind": "cover"}, {"t": hop, "on": "pipo", "kind": "cover"}, {"t": hop + 0.20, "on": "pipo", "kind": "normal", "d": [0, 0, 3.0], "ease": "rise"},
                                                         {"t": sat, "on": "pipo", "kind": "sit", "ease": "fall"}],
                                                "sq": [[sat - 0.02, 0.25]], "oh": [[hop, sat + 0.06]], "lids": [[0, 0], [hop + 0.02, 0], [hop + 0.05, 1.2], [sat + 0.3, 1]], "look": [[0, 0, 0.6], [hop, 0, 0.6], [hop + 0.2, 0, 0.3], [sat + 0.1, 0, 0], [sat + 0.25, 0, -1]]},
      "peep": {"who": "pipo", "keys": [[0, 1, 1], [hop - 0.012, 1, 1], [hop + 0.004, 0, 1]]}},
     "앞 · 둘 · 가만히", "탈리가 알려 주고, 구름이 놀라 머리 위로 올라앉는다", lids_low={"pipo": [round(hop + 0.05, 3), -52]}, faces={"pipo": [(0, "wide"), (sat + 0.45, "happy")], "tali": [(0, "happy"), (s.w(3, 1), "talk"), (s.e(3), "happy")]})

# ================================================================== 3  "Oh... is that your"
s = Shot(3)
P, D = first("3")
up = s.w(4, 1) - 0.10
shot(3, [(4, 0, 3)], [(0, cam("3")), (s.len, closer(cam("3"), 0.97))],
     D + [MOVE("pipo", head_nod=[[0, 4], [up - 0.05, 4], [up + 0.4, 0]], head_turn=[[0, -6], [up, -6], [up + 0.4, 0]], arms_raise=[[0, 0], [up, 0], [up + 0.35, 14]]),
          EYES("pipo", 0, 24, 0, up), EYES("pipo", 14, 12, up + 0.02)], P,
     {"az": -20, "tulips": [1, 2], "small": {"keys": [{"t": 0, "on": "pipo", "kind": "sit"}], "look": [[0, 0, -0.6], [0.12, 0, -0.6], [0.36, 0.7, 1], [9, 0.7, 1]], "swell": [[0.10, 0.10], [s.w(4, 2), 0.05]]}},
     "가까이, 아래에서 위로", "구름이 올려다보고, 피포도 따라 올려다본다", faces={"pipo": [(0, "happy"), (s.w(4, 0), "talk")]}, speech={"ask": 0})      # raised brows came through the hat

# ================================================================== 4  "family?" "That's SO high!"
s = Shot(4)
P, D = first("4")
c4 = closer(cam("4"), 1, tz=-0.35)                             # (Bomi's trunk well over the captions)
so, hi = s.w(5, 1), s.w(5, 2)
D += [MOVE(n, head_nod=[[0, 26], [t, 26], [t + 0.42, -2], [t + 0.6, 0]] + tail) for n, t, tail in
      (("pipo", 0.0, []), ("tali", 0.10, []), ("miso", 0.20, []), ("bomi", 0.30, [[s.len - 0.42, 0], [s.len - 0.02, 26]]))]
shot(4, [(4, 4, 4), (5, 0, 2)], [(0, closer(c4, 1, tz=-1.3)), (hi + 0.25, c4)],
     D + [MOVE("tali", root_squash=[[0, 0], [so - 0.12, 0], [so - 0.02, 0.05], [so + 0.22, -0.07], [hi + 0.3, -0.06], [hi + 0.5, 0.04], [hi + 0.68, 0]],
               lleg_foot=[[0, 0], [so, 0], [so + 0.22, -22], [hi + 0.3, -20], [hi + 0.46, 0]], rleg_foot=[[0, 0], [so, 0], [so + 0.22, -22], [hi + 0.3, -20], [hi + 0.46, 0]],
               arms_raise=[[0, 0], [so, 0], [so + 0.25, 24], [hi + 0.3, 22], [hi + 0.6, 4]], torso_pitch=[[0, 0], [so, 0], [so + 0.22, -4], [hi + 0.3, -4], [hi + 0.5, 0]])]
     + [LOOK(n, "ahead", 0) for n in NAMES], P,
     {"az": 0, "tulips": [0, 1, 2], "small": {"keys": [{"t": 0, "on": "pipo", "kind": "sit"}], "look": [[0, 0, 1], [9, 0, 1]], "swell": [[so, 0.08]]}, "big": BIG},
     "뒤 아래에서 · 넓게 · 천천히 올려다본다", "가족은 저렇게 높이 있다", faces={"pipo": [(0, "talk"), (s.e(4), "happy")], "tali": [(0, "happy"), (s.w(5, 0), "talk"), (s.e(5), "happy")]})

# ================================================================== 5  "Um... can we blow you home?"   (no push in; Bomi and Tali leave for their next places)
s = Shot(5)
P, D = first("5")
um, can, home, done = s.w(6, 0), s.w(6, 1), s.w(6, 5), s.e(6)
P["tali"][2] += 22; P["tali"][0] = round(P["tali"][0] - 0.12, 3)          # her muzzle clear of Bomi's ear
go = done - 0.12
shot(5, [(6, 0, 5)], [(0, cam("5"))],
     D + [MOVE("bomi", head_nod=[[0, 14], [0.12, 16], [um + 0.18, 6], [um + 0.42, 14], [can - 0.05, 14], [can + 0.25, 0], [home, 0], [home + 0.2, -9], [go + 0.25, -4]], head_turn=[[0, 16], [can - 0.05, 16], [can + 0.25, 0]],
               torso_roll=[[0, 3], [um, 3], [um + 0.4, -2], [can + 0.2, 0]],
               rleg_swing=[[0, 6], [0.16, 16], [0.34, 2], [0.54, 16], [0.74, 2], [0.92, 14], [1.08, 0]], rleg_knee=[[0, 8], [0.92, 10], [1.08, 0]]),
          EYES("bomi", 0, -16, 0, can - 0.02), LOOK("bomi", "pipo", can, head=0.25, body=0),
          LOOK("tali", "bomi", 0.25, only="eyes"), LOOK("pipo", "bomi", 0.1, head=0.3, body=0),
          MOVE("tali", torso_roll=[[0, 0], [go - 0.1, 0], [go + 0.4, 4]], root_squash=[[0, 0], [go - 0.05, 0], [go + 0.12, 0.04], [go + 0.4, -0.02]]),          # she stays: a walk that starts with a 130 degree turn swaps her feet in one picture
          {"who": "bomi", "do": "walk", "to": [L.TOP[0] + GB["bomi"][0], L.TOP[1] + GB["bomi"][1]], "at": round(go, 3), "speed": 3.0}], P,
     {"az": 22, "tulips": [0, 1, 2], "small": {"keys": [{"t": 0, "on": "pipo", "kind": "sit"}], "look": [[0, 0.8, 0], [home + 0.25, 0.8, 0], [home + 0.4, 1, 0.5]], "swell": [[home + 0.30, 0.22]]}},
     "앞 · 가만히", "보미의 수줍은 생각. 끝에 보미가 앞으로 걷기 시작하고 탈리가 눈으로 따라간다", faces={"bomi": [(0, "happy"), (um, "talk"), (done, "happy")]})

# ================================================================== 6  Up it goes... (plop: a real sound)
s = Shot(6)
P, D = first("6")
P["bomi"][2] += -16                                           # over 30 degrees to the side, toward the cloud: from the front the lifted trunk is a horn (VP)
u1, u2, u3, plop = (s.w(7, k) for k in range(4))
drop = plop - 0.26
out6 = [0.28, u2 - 0.13, u3 - 0.13]                       # the air leaves three times, a little before each "up"
end6 = u3 + 0.20
gx, gy = GB["bomi"]
air = lambda t, top, ease="rise", kind="normal": {"t": round(t, 3), "at": [gx, gy], "top": top, "ease": ease, "kind": kind}      # noqa: E731
nod3 = lambda q: [[0, 14 * q], [u1 - 0.05, 14 * q], [u1 + 0.22, 9 * q], [u2, 9 * q], [u2 + 0.2, 4 * q], [u3, 4 * q], [u3 + 0.2, 0], [drop + 0.03, 0], [plop + 0.06, 20 * q], [plop + 0.3, 17 * q]]      # noqa: E731
shot(6, [(7, 0, 2)], [(0, cam("6"))],
     D + [MOVE("pipo", head_nod=nod3(1.0)), MOVE("miso", head_nod=nod3(0.9)), MOVE("tali", head_nod=nod3(1.0)),
          MOVE("bomi", torso_pitch=[[0, 0], [out6[0] - 0.06, -6], [out6[0] + 0.12, 3], [out6[1] - 0.05, 0], [out6[1] + 0.1, 3], [out6[2] - 0.03, 1], [out6[2] + 0.1, 3], [drop - 0.05, 2], [drop + 0.15, 0]], head_nod=[[0, 12], [0.25, 0], [plop - 0.04, -2], [plop + 0.07, 26], [plop + 0.4, 18]],
               root_squash=[[0, 0], [out6[0] - 0.06, -0.05], [out6[0] + 0.14, 0.02], [plop - 0.02, 0.0], [plop + 0.07, 0.09], [plop + 0.26, -0.02], [plop + 0.42, 0]])]
     + [LOOK(n, "ahead", 0) for n in NAMES]
     + trunk((0, 0.30), (0.12, 0.20), *kick(out6[0]), (out6[1] - 0.04, 0.90), *kick(out6[1], 0.09), (out6[2] - 0.01, 0.92), *kick(out6[2], 0.09), (end6, 1.0), (plop - 0.05, 0.0),
             puff=((0, 0), (out6[0] - 0.05, 0.2), (out6[0] + 0.06, 1.0), (end6 - 0.05, 0.8), (end6 + 0.15, 0.0))), P,
     {"az": 60, "tulips": [0, 1, 2], "big": BIG, "breaths": [{"who": "bomi", "kind": "wide", "at": round(q, 3), "until": round(z, 3)} for q, z in zip(out6, (out6[0] + 0.28, out6[1] + 0.22, end6 - 0.06))],
      "small": {"keys": [{"t": 0, "on": "pipo", "kind": "sit"}, {"t": round(out6[0] + 0.04, 3), "on": "pipo", "kind": "sit"}, {"t": round(out6[0] + 0.25, 3), "at": [gx + 2.0, gy + 1.2], "top": 7.7, "ease": "fall", "kind": "normal"}, air(u1 + 0.29, 8.3), air(out6[1] + 0.06, 8.2), air(u2 + 0.2, 9.9), air(out6[2] + 0.06, 9.85), air(u3 + 0.22, 11.5), air(drop, 11.4),
                         {"t": plop, "on": "bomi", "kind": "hat", "ease": "fall", "off": [0, 0, 0.28]}],
                "sq": [[plop - 0.02, 0.38]], "look": [[0, 0, 0], [u1, 0, 1], [drop - 0.16, 0, 1], [drop - 0.06, 0, -1], [plop, 0, -1], [plop + 0.3, 0, 0]], "lids": [[0, 1], [drop - 0.1, 1], [drop, 1.3], [plop, 0.2], [plop + 0.3, 1]]},
      },
     "옆 아래에서 · 가만히 · 큰 구름 밑까지 다 보인다", "세 번 올라가지만 아직 한참 멀다")

# ================================================================== 7  "Nice hat, Bomi." "Oh... thank you."
s = Shot(7)
P, D = first("7", drop=("tali", "pipo"))
aside(P["miso"], 35, 0.35)      # her whiskers off Bomi's cheek
oh, ty = s.w(9, 0), s.w(9, 1)
shot(7, [(8, 0, 2), (9, 0, 2)], [(0, cam("7"))],
     D + [LOOK("miso", (gx, gy, 5.6), 0, s.w(8, 2) - 0.02, head=0.08, body=0), LOOK("miso", "bomi", s.w(8, 2) + 0.02, head=0.1, body=0),
          MOVE("miso", head_nod=[[0, 0], [s.w(8, 1) - 0.08, 0], [s.w(8, 1) + 0.10, 8], [s.w(8, 1) + 0.36, 0]], head_tilt=[[0, 0], [oh, 0], [oh + 0.4, -4]]),
          {"who": "miso", "do": "blink", "at": round(s.e(9, 1) + 0.02, 3), "dur": 0.18},
          MOVE("bomi", head_nod=[[0, 0], [oh - 0.1, 0], [oh + 0.15, -5], [oh + 0.45, -4], [ty, 8], [ty + 0.6, 6]], head_tilt=[[0, 0], [ty, 0], [ty + 0.32, 10], [9, 10]], torso_roll=[[0, 0], [ty, 0], [ty + 0.4, 3]]),
          LOOK("bomi", "miso", 0.1, oh - 0.12, only="eyes"), EYES("bomi", 0, 24, oh - 0.08, ty), EYES("bomi", 6, -14, ty + 0.04, s.e(9) + 0.05),
          {"who": "bomi", "do": "hands_together", "at": round(ty + 0.02, 3), "z": 1.7}], P,
     {"az": 35, "small": {"keys": [{"t": 0, "on": "bomi", "kind": "hat", "off": [0, 0, 0.28]}], "lag": 0.17,      # (0.28 up: clear of lifted eyes)
       "look": [[0, 0, 0], [0.4, 0.8, -0.2], [oh, 0, -0.8], [ty + 0.3, 0, 0]], "swell": [[ty + 0.42, 0.06]]}},
     "앞 · 둘 · 가만히", "미소의 진심 어린 칭찬: 모자가 되었다", quiet=("miso",),
     faces={"miso": [(0, "happy"), (s.w(8, 0), "talk"), (s.e(8), "happy")], "bomi": [(0, "wide"), (oh, "talk"), (s.e(9), "shy")]})

# ================================================================== 8  "My turn!"
s = Shot(8)
P, D = first("8", drop=("pipo", "miso", "bomi"))
turn = s.w(10, 1)
br, bl = s.e(10) - 0.10, s.len - 0.40
front = [-4.3, -2.0]
shot(8, [(10, 0, 1)], [(0, cam("8")), (br, cam("8")), (bl, closer(cam("8"), 1.03))],
     D + [MOVE("tali", torso_pitch=[[0, 4], [0.2, 0], [br, 0], [bl - 0.06, -9], [bl + 0.10, 6], [s.len, 3]], root_squash=[[0, 0], [0.10, 0.045], [0.24, -0.04], [0.36, 0.045], [0.50, -0.04], [br, 0], [bl - 0.05, -0.06], [bl + 0.1, 0.05], [bl + 0.35, 0]],
               head_nod=[[0, 12], [0.25, 6], [br, 4], [bl - 0.05, -8], [bl + 0.1, 0], [s.len, -8]], arms_raise=[[0, 10], [turn, 26], [br, 18], [bl - 0.05, 34], [bl + 0.12, 8]], arms_swing=[[0, 0], [bl - 0.05, 0], [bl + 0.12, -24]]),
          LOOK("tali", {"right": -22, "up": -6}, 0, turn - 0.04, head=0.4, body=0), LOOK("tali", "camera", turn, br - 0.05, head=0.3, body=0), LOOK("tali", "ahead", br)], P,
     {"az": 20, "small": {"keys": [{"t": 0, "at": [1.0, 0.6], "low": 4.9, "kind": "hat"}, {"t": bl - 0.52, "at": [1.0, 0.6], "low": 4.9, "kind": "hat"}, {"t": bl - 0.26, "at": [-2.6, -1.1], "low": 5.6, "ease": "rise"},
                                   {"t": bl - 0.06, "at": front, "low": 3.95, "ease": "fall"}, {"t": bl + 0.05, "at": front, "low": 3.95},      # it hops over from Bomi's head
                                   {"t": bl + 0.26, "at": front, "low": 15.0, "ease": "fall"}], "sq": [[bl - 0.07, 0.14]],
                          "look": [[0, 1, 0], [bl, 0, -1]], "lids": [[0, 1], [bl - 0.1, 1.3]], "swell": [[bl + 0.02, -0.25]]},
      "breaths": [{"who": "tali", "kind": "huge", "at": round(bl, 3), "until": round(s.len, 3), "to": [-5.0, -2.5, 9.0], "seen": 0.42, "by": [pic(20, -0.25, 0.3, -0.50), pic(20, -1.25, 0.3, -0.75), pic(20, -2.1, 0.0, 0.2)], "size": [0.4, 0.9]}]},
     "아래에서 · 크게", "탈리의 바람은 아주 세다: 구름이 화면 밖으로 날아간다", faces={"tali": [(0, "talk"), (s.e(10), "happy")]}, blow=[blow("tali", br + 0.02, bl - 0.08, "ʌ"), blow("tali", bl, s.len - 0.06)])

# ================================================================== 9  "Look! I'm a grandpa!"
s = Shot(9)
P, D = first("9", drop=("pipo", "miso", "bomi"))
tx, ty_ = GB["tali"]
nose, chin, gp = 0.14, 0.38, s.w(11, 3)                       # on his chin before "Look!": the mouth is free (VP)
shot(9, [(11, 0, 3)], [(0, cam("9"))],
     D + [MOVE("tali", head_nod=[[0, -20], [nose - 0.02, -20], [nose + 0.07, -12], [chin, -5], [chin + 0.15, 0], [gp - 0.1, -4], [gp + 0.14, 11], [gp + 0.36, -3], [gp + 0.6, 8], [gp + 0.8, 0]],
               root_squash=[[0, 0], [nose, 0], [nose + 0.07, 0.05], [nose + 0.25, 0], [gp - 0.25, 0], [gp, -0.035], [9, -0.03]], torso_pitch=[[0, 0], [gp - 0.25, 0], [gp, -5], [9, -5]]),
          LOOK("tali", "ahead", 0, 0.45), LOOK("tali", "camera", 0.5, gp + 0.35, head=0.4, body=0), LOOK("tali", {"right": -26, "up": 0}, gp + 0.38, head=0.5, body=0.1)], P,
     {"az": 35, "small": {"keys": [{"t": 0, "on": "tali", "size": [1.9, 1.4], "off": [0, 2.0, 3.6]}, {"t": 0.02, "on": "tali", "size": [1.9, 1.4], "off": [0, 2.0, 3.2]}, {"t": nose, "on": "tali", "size": [1.8, 1.15], "off": [0, 1.9, -2.2], "ease": "fall"},
                                   {"t": nose + 0.09, "on": "tali", "size": [1.8, 1.1], "off": [0, 1.8, -2.35]}, {"t": chin, "on": "tali", "kind": "beard", "ease": "smooth"}],
                          "sq": [[nose - 0.02, 0.30], [chin - 0.02, 0.12]], "lag": 0.0, "lids": [[0, 1], [nose, 1], [nose + 0.06, 0.12], [9, 0.12]], "look": [[0, 0, -1], [chin, 0, 0], [chin + 0.25, 1, 0.2], [gp + 0.5, 1, 0.2], [gp + 0.7, -1, 0.2]]},
      },
     "앞 · 가슴 높이 · 가만히", "구름이 코에 떨어져 턱에 붙는다: 할아버지 수염!", faces={"tali": [(0, "happy"), (nose, "blushing"), (nose + 0.12, "wide"), (s.w(11, 0), "talk"), (s.e(11), "happy")]})

# ================================================================== 10  "Hi, Grandpa Tali!"
s = Shot(10)
P, D = first("10", drop=("tali",))
wave = [[0, 40], [0.22, 75]]
q = 0.22
elb = [[0, 10]]
while q < s.len + 0.2:
    elb += [[q, 6], [q + 0.17, 46]]
    q += 0.34
h1, h2 = s.w(12, 1) - 0.12, s.w(12, 2) - 0.08
shot(10, [(12, 0, 2)], [(0, cam("10"))],
     D + [MOVE("pipo", arms_raise=wave, arms_elbow=elb, head_nod=[[0, 4], [0.25, 0]]), {"who": "pipo", "do": "hop", "soft": True, "at": round(h1, 3), "hop_face": "talk", "arms": None, "height": 0.38}, {"who": "pipo", "do": "hop", "soft": True, "at": round(h2, 3), "hop_face": "talk", "arms": None, "height": 0.38},
          {"who": "pipo", "do": "laugh", "at": 0.15, "until": round(s.len, 3), "amp": 0.5}, {"who": "bomi", "do": "laugh", "at": 0.3, "until": round(s.len, 3), "amp": 0.8},
          LOOK("pipo", tuple([*GB["tali"], 4.0]), 0, head=0.06, body=0), LOOK("bomi", tuple([*GB["tali"], 4.0]), 0.12, head=0.08, body=0),
          LOOK("miso", tuple([*GB["tali"], 4.0]), 0.2, head=0.4, body=0)], P,
     {"az": 35, "tulips": [0, 1, 2]},
     "앞 · 둘 · 가만히", "피포가 크게 인사한다", faces={"pipo": [(0, "talk"), (s.e(12), "joy_open")], "bomi": [(0, "happy")], "miso": [(0, "happy")]})

# ================================================================== 11  "Easy."   (VP: Tali at (-2.3, 0.0), her head bent a stud toward Miso; Miso looks up at the beard, then blows)
s = Shot(11)
SIDE = 56                                                     # from the side, low: her cheeks, the beard and the rising cloud in one picture (VP)
P, D = first("11", start={"tali": (-2.25, 0.05)}, drop=("bomi",))
mx, my = GC["miso"]
done, tb = s.e(13), s.e(13) + 0.03                            # she blows right after "Easy."
D = [d for d in D if d["who"] not in ("miso", "tali")]
over = {"at": [mx, my], "low": 6.2}
P["miso"][2], P["tali"][2] = SIDE + 48, SIDE - 46
aside(P["miso"], SIDE, -0.18)                                 # the gap between the two faces: over 4 % of the picture's width all through (VP, colour stills; gap.py)
aside(P["tali"], SIDE, 0.10)
shot(11, [(13, 0, 0)], [(0, cam(dict(BY["11"], az=SIDE, el=2, hp=12.4, mid=1.55, feet=0.80)))],
     D + [MOVE("tali", torso_pitch=[[0, 5], [tb + 0.08, 5], [tb + 0.35, -3]], head_nod=[[0, 6], [tb + 0.06, 6], [tb + 0.36, -16]]),
          MOVE("miso", head_nod=[[0, -8], [done - 0.12, -8], [tb - 0.03, -12], [tb + 0.06, -4], [tb + 0.24, -6], [tb + 0.5, -22]], head_turn=[[0, -30], [done - 0.16, -30], [tb - 0.02, 6], [9, 6]],
               torso_pitch=[[0, 0], [tb - 0.18, 0], [tb - 0.03, -5], [tb + 0.07, 6], [tb + 0.34, 0]], root_squash=[[0, 0], [tb - 0.16, 0], [tb - 0.03, -0.04], [tb + 0.08, 0.04], [tb + 0.34, 0]]),
          LOOK("miso", "ahead", 0), LOOK("tali", "ahead", 0)], P,
     {"az": SIDE, "small": {"keys": [{"t": 0, "on": "tali", "kind": "beard"}, {"t": tb + 0.07, "on": "tali", "kind": "beard"}, {"t": tb + 0.32, "at": [-1.45, 1.35], "low": 4.7, "ease": "rise"}, {"t": tb + 0.60, "ease": "smooth", **over}], "lag": 0.0,
                            "swell": [[tb + 0.03, -0.12]], "look": [[0, 0, 0], [tb + 0.5, 0, 1]], "lids": [[0, 0.12], [tb + 0.05, 0.12], [tb + 0.09, 1.2]]},
      "breaths": [{"who": "miso", "kind": "cat", "at": round(tb, 3), "until": round(tb + 0.24, 3), "by": [pic(SIDE, 0.8, 0.2, 0.0), pic(SIDE, 1.1, 0.2, 0.9)]}]},
     "옆 낮은 곳에서 · 가만히", "미소는 한 번 가볍게: 볼, 수염, 떠오르는 구름이 한 그림에 보인다", faces={"miso": [(0, "happy"), (s.w(13, 0), "talk"), (done, "happy")]}, blow=[blow("miso", tb - 0.02, tb + 0.28)])

# ================================================================== 12  "It's raining. Only on me."
s = Shot(12)
P, D = first("12")
aside(P["bomi"], 22, -0.45)                                    # his trunk away from Miso (VP)
me = s.w(14, 4)
shot(12, [(14, 0, 4)], [(0, cam("12"))],
     D + [MOVE("miso", head_nod=[[0, -20], [0.12, -20], [0.42, 2], [s.len, 1]], torso_pitch=[[0, 0], [0.2, 0], [0.4, 2]], head_tilt=[[0, 0], [me, 0], [me + 0.35, 5]]), LOOK("miso", "camera", 0.15, me + 0.4, head=0.2, body=0), LOOK("miso", tuple([mx, my + 1, 8]), me + 0.55, head=0.3, body=0),
          {"who": "miso", "do": "blink", "at": round(me + 0.06, 3), "dur": 0.2},
          LOOK("bomi", tuple([mx, my, 7.0]), 0, 0.75, head=0.5, body=0), LOOK("bomi", "miso", 0.8, s.w(14, 2), head=0.3, body=0), LOOK("bomi", "tali", s.w(14, 2) + 0.1, head=0.3, body=0),
          LOOK("tali", tuple([mx, my, 7.0]), 0, 0.95, head=0.5, body=0), LOOK("tali", "miso", 1.0, s.w(14, 2) + 0.2, head=0.3, body=0), LOOK("tali", "bomi", s.w(14, 2) + 0.3, head=0.3, body=0)], P,
     {"az": 22, "small": {"keys": [dict(t=0, **over)], "bob": 0.05, "shake": [[0, 0.5, 0.05]], "look": [[0, 0, -0.5], [9, 0, -0.5]], "lids": [[0, 0.7], [9, 0.7]]}, "rain": {"at": [mx, my], "from": 6.3, "amount": [[0, 0], [0.12, 0.1], [0.5, 1], [9, 1]]}},
     "앞 · 셋 · 완전히 멈춘 카메라", "비는 미소에게만 온다", quiet=("miso",), faces={"miso": [(0, "wide"), (0.35, "happy"), (s.w(14, 0), "talk"), (s.e(14), "happy")], "bomi": [(0, "wide")], "tali": [(0, "wide")]})

# ================================================================== 13  "Too high, huh?"
s = Shot(13)
P, D = first("13", drop=("bomi",))
huh = s.w(15, 2)
shot(13, [(15, 0, 2)], [(0, cam("13")), (s.len, closer(cam("13"), 0.95))],
     D + [MOVE("miso", head_nod=[[0, 14], [0.05, 14], [0.4, 0]], head_tilt=[[0, 0], [huh - 0.1, 0], [huh + 0.25, -6]], root_squash=[[0, 0], [0.1, 0], [0.5, -0.045], [9, -0.045]], torso_pitch=[[0, 0], [0.1, 0], [0.5, 5]]), LOOK("miso", tuple([mx, my + 0.6, 7.2]), 0, s.len - 0.24, only="eyes"), EYES("miso", -20, 0, s.len - 0.2)], P,
     {"az": -30, "small": {"keys": [dict(t=0, **over), dict(t=huh + 0.06, **over), dict(t=huh + 0.2, d=[0, 0, -0.3], **over), dict(t=huh + 0.36, **over), dict(t=huh + 0.5, d=[0, 0, -0.25], **over), dict(t=huh + 0.66, **over)], "bob": 0.04,
                           "look": [[0, 0, -0.4], [0.3, 0, -0.4], [0.5, 0, 1], [huh - 0.15, 0, 1], [huh, 0, -1]], "lids": [[0, 0.7], [0.5, 1]]},
      "rain": {"at": [mx, my], "from": 6.3, "amount": [[0, 1], [0.3, 0.8], [huh, 0.12], [huh + 0.12, 0]]},
      "balls": [{"r": 0.10, "mat": "drop", "keys": [[s.len - 0.47, mx + 0.55, my + 1.35, 5.45], [s.len - 0.30, mx + 0.62, my + 1.42, 4.4]]}]},
     "볼 옆 가까이 · 천천히 다가간다", "미소가 알아준다: 너무 높지?", faces={"miso": [(0, "happy"), (s.w(15, 0), "talk"), (s.e(15), "happy")]},
     speech={"smile": {"miso": 0.3}, "ask": 0.5, "mouth": {"miso": {"shut": 0.5, "swap": {"AH": "OH", "EH": "EE"}}}})      # she comforts: a small soft mouth, no grin

# ================================================================== 14  "Pipo?"
s = Shot(14)
P, D = first("14")
shot(14, [(16, 0, 0)], [(0, closer(cam("14"), 1.08))],
     D + [MOVE(n, head_turn=[[0, 24], [t, 24], [t + 0.24, -2], [t + 0.36, 0]], torso_twist=[[0, 6], [t + 0.05, 6], [t + 0.35, 0]]) for n, t in (("tali", 0.0), ("bomi", 0.15), ("miso", 0.30))]
     + [EYES(n, 0, 0, 0, t) for n, t in (("bomi", 0.12), ("miso", 0.27))] + [LOOK(n, {"right": -20, "up": 0}, t, head=0.15, body=0) for n, t in (("tali", 0.0), ("bomi", 0.13), ("miso", 0.28))], P,
     {"az": 8, "small": {"keys": [dict(t=0, **over)], "bob": 0.08, "look": [[0, 0, -0.3], [0.25, 0, -0.3], [0.45, -1, 0]]}},
     "앞 · 셋 · 가만히", "셋이 피포를 찾아 본다", faces={"tali": [(0, "happy"), (s.w(16, 0), "talk"), (s.e(16), "happy")]})

# ================================================================== 15  "My puff is too little."
s = Shot(15)
P, D = first("15")
px, py = L.GROUPS["C"]["pipo"]
pf, too = s.w(17, 1), s.w(17, 3)
yaw = P["pipo"][2]
puffs15 = [s.e(17, 1) - 0.02 + q for q in (0.0, 0.15, 0.29)]       # three small round ones, from the beak down to the middle tulip: one petal barely moves (VP)
shot(15, [(17, 0, 4)], [(0, cam("15")), (s.len, closer(cam("15"), 1.05))],
     D + [steps("pipo", 0.0, 0.34, 0.35 * -math.sin(math.radians(yaw)), 0.35 * math.cos(math.radians(yaw)), yaw),
          MOVE("pipo", head_nod=[[0, -8], [pf - 0.12, -8], [pf + 0.12, 1], [too - 0.05, 2], [too + 0.35, 10], [9, 10]], head_turn=[[0, 0], [pf - 0.1, 0], [pf + 0.10, 8], [too - 0.1, 8], [too + 0.3, -4]], arms_swing=[[0, 0], [too - 0.1, 0], [too + 0.35, -30]], arms_raise=[[0, 0], [too + 0.35, 5]],
               torso_roll=[[0, 0], [too, 0], [too + 0.5, 3]]),
          LOOK("pipo", "ahead", 0, pf - 0.12), EYES("pipo", -12, -20, pf - 0.1, too - 0.05), EYES("pipo", 0, -22, too, s.len - 0.16), EYES("pipo", 16, 4, s.len - 0.14)], P,
     {"az": -20, "tulips": [0, 1, 2], "balls": [b for i, t in enumerate(puffs15) for b in tiny(t, lambda u, i=i: (-0.03 - 0.34 * u, 0.30, -0.10 - (0.92 + 0.05 * i) * u), 0.40, (0.55, 0.70, 0.5)[i], az=-20, tail=False)],
      "petal": [[puffs15[0] + 0.28, 0], [puffs15[0] + 0.40, 1], [puffs15[0] + 0.56, 0.35], [puffs15[0] + 0.68, 0.8], [puffs15[0] + 0.95, 0]], "slim": "pipo:0.05"},
     "눈높이 · 천천히 멀어진다", "혼자 있는 피포: 내 바람은 너무 작아", faces={"pipo": [(0, "concern"), (s.w(17, 0), "worried_talk"), (s.e(17), "concern")]}, blow=[blow("pipo", s.e(17, 1) - 0.02, s.w(17, 2) - 0.10)])

# ================================================================== 16  "Maybe... all together?"
s = Shot(16)
P, D = first("16")
aside(P["bomi"], 15, -0.70)                                    # his trunk away from Miso (VP)
tg = s.w(18, 2)
inh = s.e(18) - 0.24
MID = (-0.5, -1.0)
D16 = []
for n in ("bomi", "miso", "tali"):
    yaw = P[n][2]
    a = math.radians(yaw)
    D16.append(MOVE(n, root_squash=[[0, 0], [inh - 0.16, 0], [inh, 0.05], [s.len, -0.04]], torso_pitch=[[0, 0], [inh, 2], [s.len, -6]], head_nod=[[0, 0], [inh, 0], [s.len, -12]], arms_raise=[[0, 0], [inh, 4], [s.len, 20]],
                    root_y=[[0, 0], [s.len - 0.20, 0], [s.len + 0.25, 0.5]], rleg_swing=[[0, 0], [s.len - 0.22, 0], [s.len + 0.02, 26]], rleg_knee=[[0, 0], [s.len - 0.22, 0], [s.len + 0.02, 30]],
                    lleg_swing=[[0, 0], [s.len - 0.20, 0], [s.len + 0.25, -16]]))
shot(16, [(18, 0, 2)], [(0, cam("16"))],
     D + D16 + [MOVE("miso", head_nod=[[0, 0], [tg + 0.10, 0], [tg + 0.22, 9], [tg + 0.36, 0]]), MOVE("tali", head_nod=[[0, 0], [tg + 0.18, 0], [tg + 0.3, 9], [tg + 0.44, 0]]),
                LOOK("bomi", "miso", 0, s.w(18, 1) - 0.08, head=0.4, body=0), LOOK("bomi", "tali", s.w(18, 1) - 0.04, tg, head=0.5, body=0), LOOK("bomi", {"right": -28, "up": 0}, tg + 0.04, inh, head=0.6, body=0.2),
                LOOK("miso", "bomi", 0.1, inh, head=0.3, body=0), LOOK("tali", "bomi", 0.18, inh, head=0.3, body=0)] + [LOOK(n, "ahead", inh + 0.02) for n in ("bomi", "miso", "tali")], P,
     {"az": 15, "small": {"keys": [dict(t=0, **over)], "bob": 0.06, "look": [[0, -1, -0.5], [0.4, -1, -0.5], [0.6, 0, -1], [0.95, 0, -1], [1.15, 1, -0.5]]}},
     "앞 · 셋", "보미의 큰 생각: 다 같이! 셋이 숨을 들이쉬며 한 걸음 나간다", faces={"bomi": [(0, "happy"), (s.w(18, 0), "talk"), (s.e(18), "happy")]}, blow=[blow(n, inh + 0.04, s.len + 0.1, "ʌ") for n in ("miso", "tali")])

# ================================================================== 17  three breaths, no words
s = Shot(17)
BY["17"] = dict(BY["17"], group="B", hp=BY["6"]["hp"])         # the places of 6: from the left Pipo, Bomi, Miso, Tali, as in 16 (VP)
P, D = first("17")
P["bomi"][2] += 27                                           # over 30 degrees to the side, toward the cloud: from the front the lifted trunk is a horn (VP)
top17 = L.BIG_LOW - 0.8
tw = 0.30                                                     # a breath in of 0.3 s, then all three blow
aside(P["tali"], 60, 0.25)                                    # room for her breath between her and Miso
D17 = []
for n in ("bomi", "miso", "tali"):
    yaw = P[n][2]
    a = math.radians(yaw)
    D17 += [steps(n, 0.0, 0.24, 0.45 * math.sin(a), -0.45 * math.cos(a), yaw, n=2, lead=1),
            MOVE(n, torso_pitch=[[0, -6], [tw - 0.04, -6], [tw + 0.12, 5], [9, 5]], root_squash=[[0, -0.03], [tw, -0.03], [tw + 0.14, 0.03], [9, 0.04]], head_nod=[[0, 10], [tw, 8], [s.len - 0.1, 0]], arms_swing=[[0, 0], [tw, 0], [tw + 0.2, -18]])]
FAINT = {"pale": True, "under": 1.8, "spread": 0.6}          # smaller and paler on the way up, gone one ball below the cloud: only Pipo's puff ever touches it (VP)
shot(17, [], [(0, cam("17"))],
     D + D17 + [MOVE("pipo", head_nod=[[0, 14], [0.12, 14], [0.45, 4], [0.62, 26], [0.86, 26], [1.1, 2]]), EYES("pipo", 0, -20, 0.52, 0.92)] + [LOOK(n, "ahead", 0) for n in ("bomi", "miso", "tali")] + [LOOK("pipo", "ahead", 0, 0.5)]
     + trunk((0, 0.86), (0.15, 0.70), (tw - 0.06, 0.70), *kick(tw), puff=((0, 0.3), (tw - 0.04, 0.3), (tw + 0.08, 1.0))), P,
     {"az": 60, "tulips": [0, 1, 2], "tuft": [[tw + 0.10, 0.6], [tw + 0.42, 0.45]], "big": BIG, "breaths": [dict(FAINT, who="bomi", kind="wide", at=tw, until=round(s.len, 3), size=[1.0, 0.42]), {**FAINT, "who": "tali", "kind": "huge", "at": tw, "until": round(s.len, 3), "seen": 0.0, "by": [pic(60, -1.15, 0.3, -0.35), pic(60, -1.55, 0.0, 1.3), pic(60, -2.0, -0.5, 3.6)], "size": [0.9, 0.30]}, dict(FAINT, who="miso", kind="thin", at=tw, until=round(s.len, 3), size=[1.0, 0.8])],
      "small": {"keys": [{"t": 0, "at": list(MID), "low": 6.4}, {"t": tw - 0.02, "at": list(MID), "low": 6.3}, {"t": round(s.len - 0.08, 3), "at": list(MID), "top": top17, "ease": "rise"}], "look": [[0, 0, -0.5], [tw, 0, 1]], "lids": [[0, 1]]}},
     "옆 아래에서 · 6번과 똑같은 그림", "셋이 함께 불면 거의 다 올라간다", blow=[blow(n, tw - 0.02, s.len + 0.1) for n in ("miso", "tali")])

# ================================================================== 18  "Almost..."   the gap
s = Shot(18)
sink = s.len - 0.24
c18 = cam(dict(BY["18"], hp=7.2, tz=14.05))                    # the cloud stands over the captions, room under it for the puff (21 is the same picture)
tall = lambda t, top, h=2.15, ease="smooth": {"t": round(t, 3), "at": list(MID), "top": round(top, 3), "size": [2.6, h], "ease": ease}      # noqa: E731
shot(18, [(19, 0, 0)], [(0, c18)], [], {},
     {"az": 20, "sky": True, "big": dict(BIG, bump=True), "small": {"keys": [{"t": 0, "at": list(MID), "top": top17 - 0.35}, tall(0.22, top17), tall(sink, top17), tall(s.len + 0.1, top17 - 0.45, 1.95, "fall")], "shake": [[0.25, sink, 0.05]],
                                                                      "look": [[0, 0, 1], [sink - 0.16, 0, 1], [sink, 0, -1]], "lids": [[0, 1.2], [9, 1.2]]}},
     "구름 옆 · 가만히", "딱 한 뼘이 모자란다")

# ================================================================== 19  "one... tiny... puff!"
s = Shot(19)
ti, pu = s.w(19, 2), s.w(19, 3)
A19 = 60                                                      # from the same side as 17: Bomi, Miso, Tali from the left
BY["19"] = dict(BY["19"], group="B", az=A19, hide=("pipo",), hp=16.4, mid=-2.35)
P, D = first("19", start={"tali": (-4.7, -1.9), "miso": (-1.9, -1.2), "bomi": (1.5, 0.0)})
aside(P["tali"], A19, 1.25)                                   # clear of Miso's eyes
P["bomi"][2] += 34                                            # his head goes over 30 degrees to the side: from the front the lifted trunk is a horn (VP)
out19 = 0.34                                                  # the end of the big blow; then his trunk comes slowly down (VP: into 20)
gasp = [ti - 0.24, pu - 0.22]
shot(19, [(19, 1, 3)], [(0, cam("19"))],
     D + [MOVE("tali", root_squash=[[0, 0.02], [gasp[0], 0.03], [ti - 0.05, 0.0], [ti + 0.3, 0.08], [gasp[1], 0.08], [pu - 0.05, -0.01], [pu + 0.3, 0.12]], torso_pitch=[[0, 2], [gasp[0], 3], [ti - 0.05, -5], [ti + 0.3, 9], [gasp[1], 9], [pu - 0.05, -4], [pu + 0.3, 13]],
               head_nod=[[0, 2], [gasp[0], 8], [ti - 0.05, -5], [ti + 0.3, 7], [gasp[1], 8], [pu - 0.05, -5], [pu + 0.3, 9]], arms_raise=[[0, 10], [0.3, 1], [gasp[0], 1], [ti - 0.05, 7], [ti + 0.3, 0], [gasp[1], 0], [pu - 0.05, 7], [pu + 0.3, 0]],
               arms_swing=[[0, 0], [0.3, 14], [ti - 0.05, 6], [ti + 0.3, 20], [gasp[1], 20], [pu - 0.05, 8], [pu + 0.3, 24], [9, 24]]),
          LOOK("tali", "camera", 0, ti - 0.1, head=0.3, body=0), LOOK("tali", {"right": -16, "up": -2}, ti, head=0.5, body=0),
          MOVE("miso", torso_pitch=[[0, 4], [out19, 4], [out19 + 0.4, 0]], head_nod=[[0, 0], [out19, 0], [out19 + 0.4, 6]]), LOOK("miso", "ahead", 0, out19), LOOK("miso", "tali", out19 + 0.1, head=0.35, body=0), LOOK("bomi", "ahead", 0, out19 + 0.1), LOOK("bomi", "tali", out19 + 0.35, only="eyes"),
          MOVE("bomi", torso_pitch=[[0, 4], [out19, 4], [out19 + 0.5, 0]], root_squash=[[0, 0.02], [out19, 0.03], [out19 + 0.3, 0.05], [out19 + 0.8, 0.0]])]
     + trunk((0, 1.0), (out19, 1.0), (out19 + 0.45, 0.62), (out19 + 0.95, 0.12), (out19 + 1.15, 0.0), puff=((0, 1.0), (out19, 0.8), (out19 + 0.2, 0.0))), P,
     {"az": A19, "breaths": [{"who": "bomi", "kind": "wide", "at": 0, "until": round(out19 - 0.04, 3), "to": [-0.5, -1.0, 14], "reach": 0.8}]},
     "앞 가까이 · 가만히", "탈리는 숨이 다 찼다. 한 번만 더, 아주 작은 바람이면 된다", faces={"tali": [(0, "puffed_talk"), (s.e(19, 1) + 0.02, "puffed_shut"), (gasp[0], "puffed_talk"), (s.e(19, 2) + 0.02, "puffed_shut"), (gasp[1], "puffed_talk"), (s.e(19) + 0.02, "puffed")]},
     blow=[blow("miso", -0.1, out19 - 0.02), blow("tali", gasp[0], ti - 0.07, "o"), blow("tali", gasp[1], pu - 0.07, "o")], speech={"smile": {"tali": 0.2}, "mouth": {"tali": {"shut": 0.9, "swap": {"S": "rest"}}}}, lips_clean={"shut": ["pipo", "bomi", "tali"]})      # out of breath, but her shut mouth smiles (VP)

# ================================================================== 20  "Tiny? I've got tiny!" ... Pfff!
s = Shot(20)
x0, y0 = 3.07, 4.35                                           # the hop is straight toward us: the room between him and Bomi is there from the first picture (VP)
P, D = first("20", start={"pipo": (3.3, 5.2)}, drop=("miso", "tali"))
P["pipo"][2] = -15 + 38
D = [d for d in D if d["who"] != "pipo"]
aside(P["bomi"], -15, -1.0)      # clear of Pipo's curl
ive = s.w(20, 1)
# the punchline is said to us (coordinator, 2026-12-29): "Tiny?" - one proud hop toward us in the pause - "I've got tiny!" chest out, face and beak to us - puff
x1, y1 = 3.3, 5.2
run0, arr = s.e(20, 0) + 0.04, ive - 0.10
pfff = round(38.25 - s.t0, 3)                                 # THE puff of the film: together with the beak in the picture for half a second (VP)
said = s.e(20)
c20a = cam(dict(BY["20"], move=dict(pipo=(x0, y0)), mid=-1.05, hp=11.0))
c20b = cam(dict(BY["20"], move=dict(pipo=(x1, y1)), mid=-1.05, hp=11.0))
shot(20, [(20, 0, 3)], [(0, c20a), (run0, c20a), (arr + 0.12, c20b)],
     D + [MOVE("pipo", head_nod=[[0, 14], [0.02, 14], [0.2, -8], [0.4, 0], [arr + 0.05, 0], [ive + 0.02, -7], [said - 0.24, -5], [said - 0.12, 3], [said + 0.02, -4], [pfff - 0.18, -24], [pfff - 0.05, -30], [pfff + 0.06, -18], [pfff + 0.3, -22], [9, -26]],
               root_squash=[[0, 0.03], [0.05, 0.03], [0.2, -0.05], [0.34, 0], [run0 + 0.02, 0.02], [run0 + 0.12, 0.09], [run0 + 0.2, -0.05], [arr - 0.12, -0.02], [arr, 0.08], [arr + 0.12, -0.035], [ive + 0.10, -0.03], [said - 0.24, -0.03], [said - 0.12, 0.02], [said, -0.03], [pfff - 0.1, -0.05], [pfff + 0.05, 0.03], [pfff + 0.22, -0.02], [9, 0]],
               torso_pitch=[[0, 0], [arr + 0.08, 0], [ive + 0.06, -7], [said, -7], [said + 0.10, -3], [pfff - 0.08, -7], [pfff + 0.06, 3], [9, 1]], arms_raise=[[0, 0], [0.1, 0], [0.22, 34], [run0, 10], [run0 + 0.12, 4], [run0 + 0.3, 38], [arr, 24], [ive + 0.08, 20], [said, 20], [said + 0.14, 8], [pfff - 0.08, 24], [pfff + 0.06, 6]],
               arms_swing=[[0, 0], [arr + 0.08, 0], [ive + 0.08, -14], [said, -14], [said + 0.14, 0], [pfff - 0.05, 0], [pfff + 0.08, -28]]),
          hop_to("pipo", run0, arr - run0, x0 - x1, y0 - y1),
          LOOK("pipo", "camera", 0, said + 0.06, head=0.7, body=0), LOOK("pipo", {"right": 20, "up": 0}, said + 0.1, head=0.9, body=0),
          LOOK("bomi", "pipo", 0, head=0.6, body=0), MOVE("bomi", head_nod=[[0, 4], [pfff, 4], [pfff + 0.35, -10]])], P,
     {"az": -15, "tulips": [0, 1, 2], "tuft": [[pfff + 0.02, 0.8]], "balls": tiny(pfff, lambda u: (0.81 + 0.15 * (1 - (1 - u) ** 6), 0.35 + 0.2 * u, -0.16 + 2.95 * u ** 1.6), s.len - pfff + 0.04, 1.0, az=-15, tail=False, beak=0.07)},
     "피포에게서 시작해 조금 따라간다", "가슴을 펴고 우리에게 말한다: 작은 바람이라면 나한테 있어!", faces={"pipo": [(0, "wide"), (s.w(20, 0) + 0.02, "talk"), (s.e(20, 0) + 0.04, "happy"), (ive - 0.04, "talk"), (s.e(20), "happy")], "bomi": [(0, "happy")]},
     blow=[blow("pipo", pfff - 0.26, pfff - 0.05, "ʌ"), blow("pipo", pfff, pfff + 0.30)])

# ================================================================== 21  Up it goes... home!
s = Shot(21)
u = [s.w(21, k) for k in range(4)]
low = lambda t, gap, ease="rise", h=2.0: {"t": round(t, 3), "at": list(MID), "top": round(L.BIG_LOW - gap, 3), "size": [2.6, h], "ease": ease}      # noqa: E731
home = u[3] + 0.06                                            # the puff bursts here
back = 960 / FPS - s.t0                                      # the two clouds meet: the camera draws back at once, so the family's faces are seen for over half a second (VP)
touch = u[0]                                                 # the boing sounds here

# Our cloud never blows (rule of film 5): Pipo's puff comes up from the picture's lower edge, touches once, spreads to the sides and is gone; nothing stays under the cloud.
gone = 0.28
puff21 = [{"r": PUFF_R, "line": True, "under": True, "keys": [[round(touch * q / 5, 3), 0, 0, round(-3.6 * (1 - q / 5) ** 1.15 - PUFF_R + 0.05, 3), 1.0] for q in range(6)] + [[round(touch + 0.06, 3), 0, 0, -0.18, 0.62], [round(touch + 0.125, 3), 0, 0, -0.10, 0.05]]}]
for sd, far, k in ((-1, 1.75, 0.62), (1, 1.75, 0.62), (-1, 1.15, 0.5), (1, 1.15, 0.5)):
    ks = []
    for q in range(8):
        o = 1 - (1 - q / 7) ** 2
        ks.append([round(touch + 0.03 + (gone - 0.03) * q / 7, 3)] + [round(float(v), 3) for v in pic(20, sd * (0.25 + (far - 0.25) * o), 0.35, -0.16 + 0.45 * o * o)] + [round(k * (1 - 0.95 * (q / 7) ** 1.6), 3)])
    puff21.append({"r": PUFF_R, "line": True, "under": True, "keys": ks})
# one push, then a glide that slows down, like a balloon after a nudge (it never climbs by itself): a slow sway to the side, wide surprised eyes; the family comes down to meet it on "home" and folds round it
climb = []
for q in range(25):
    v = q / 24
    k = low(touch + (home + 0.10 - touch) * v, 1.05 - 0.85 * (1 - (1 - v) ** 2.3))
    k["at"] = [round(float(m + d), 3) for m, d in zip(MID, pic(20, 0.13 * math.sin(math.pi * 1.6 * v) * (1 - v), 0, 0))]
    climb.append(dict(k, ease="line"))
shot(21, [(21, 0, 3)], [(0, c18), (back, c18), (back + 0.375, closer(c18, 1.34, tz=0.55)), (s.len, closer(c18, 1.38, tz=0.6))], [], {},
     {"az": 20, "sky": True, "big": dict(BIG, bump=True, move=[[0, 0, 0, 0], [home - 0.55, 0, 0, 0], [back, 0, 0, -0.17], [back + 0.29, *pic(20, 0, -1.3, -1.25)], [s.len + 0.3, *pic(20, 0, -1.3, -1.25)]]),
      "small": {"keys": [low(0, 1.05)] + climb + [low(home + 0.36, 0.24, "smooth"), low(s.len, 0.23, "smooth")],
                "sq": [[touch + 0.01, 0.20, "soft"], [home + 0.04, 0.05, "soft"]], "look": [[0, 0, -1], [touch + 0.10, 0, -1], [touch + 0.40, 0, 1]],
                "lids": [[0, 1], [touch, 1], [touch + 0.09, 1.3], [touch + 0.6, 1.3], [touch + 0.85, 1.05], [back + 0.09, 1.05], [back + 0.19, 0.12], [9, 0.12]]},
      "balls": puff21},
     "18번과 똑같은 그림에서 천천히 멀어진다", "작은 바람이 톡! 그 힘으로 집까지 올라간다")

# ================================================================== 22  "Ooh! A rainbow!"
s = Shot(22)
over22 = dict(BY["22"])
P, D = first("22", start={"tali": (-5.2, -2.8)})
P["tali"][2] -= 8                                             # sideways: the eye and the mouth that says "Ooh! A rainbow!" are seen (VP), the head a little back to us
c22 = cam("22")
D22 = []
for n, t in (("tali", 0.0), ("miso", 0.34), ("bomi", 0.46), ("pipo", 0.26)):
    end = P[n][2]
    P[n][2] = 10 + {"tali": -40, "miso": -8, "bomi": 14, "pipo": 4}[n]
    D22 += [{"who": n, "do": "turn", "yaw": end, "at": round(t + 0.02, 3), "dur": 0.62, "steps": 4, "lead": 0.06, **({"side": "r"} if n in ("miso",) else {})},
            MOVE(n, head_nod=[[0, -26], [t, -26], [t + 0.35, -10 if n == "tali" else -4], [9, -10 if n == "tali" else -6]])]
D22 += [MOVE("tali", head_turn=[[0, 0], [0.1, 0], [0.55, 42], [9, 42]]), MOVE("tali", arms_raise=[[0, 0], [s.w(22, 1) - 0.1, 0], [s.w(22, 1) + 0.2, 52], [9, 48]], root_squash=[[0, 0], [s.w(22, 2) - 0.1, 0], [s.w(22, 2), 0.04], [s.w(22, 2) + 0.18, -0.05], [s.w(22, 2) + 0.4, 0]])]
drift = [[0, 0, 0, 0], [s.len, 0, -0.5, 0]]
shot(22, [(22, 0, 2)], [(0, c22), (s.len, closer(c22, 1.05))], D22 + [LOOK(n, "ahead", 0) for n in NAMES] + [EYES("tali", -20, 8, 0.45)], P,
     {"az": 10, "tulips": [0, 1, 2], "bow": True, "big": dict(SKY, move=drift), "small": {"keys": [{"t": 0, "at": [1.0, -4.2], "low": 13.3}, {"t": s.len, "at": [1.0, -4.3], "low": 13.3, "d": [0, -0.3, 0]}], "lids": [[0, 0.12], [0.75, 0.12], [0.88, 1]], "look": [[0, 0, -1], [0.6, 0, -1], [0.9, 1, 0]], "bob": 0.08}},
     "앞에서 넓게 · 천천히 멀어진다", "바다 위의 무지개: 넷이 돌아본다", faces={"tali": [(0, "happy"), (s.w(22, 0), "talk"), (s.e(22), "joy_open")]})

# ================================================================== 23  "We needed you, Pipo."
s = Shot(23)
# Bomi's new trunk is 0.35 longer: 3 % of the picture stays free between its tip and Pipo's face (VP: picture 13 high, Pipo 0.5 to the right)
P, D = first("23", start={"pipo": (GE["pipo"][0] - 0.72, GE["pipo"][1] - 0.13)}, drop=("miso", "tali"))
c23 = cam("23", hp=13.6, mid=-1.2)
sh_, nm = s.w(23, 2), s.w(23, 3)                              # "you", "Pipo"
shot(23, [(23, 0, 3)], [(0, c23), (s.len, closer(c23, 0.98))],
     D + [MOVE("bomi", root_squash=[[0, 0], [0.08, 0], [0.42, 0.07], [9, 0.07]], head_nod=[[0, -8], [0.08, -8], [0.42, 0]], torso_pitch=[[0, 0], [0.42, 5], [9, 5]]),
          MOVE("pipo", head_nod=[[0, 0], [sh_ - 0.1, 0], [sh_ + 0.15, 10], [nm, 10], [nm + 0.22, -4], [9, -3]], root_squash=[[0, 0], [nm - 0.05, 0.02], [nm + 0.16, -0.05], [nm + 0.32, 0.03], [nm + 0.48, -0.04], [9, -0.03]], arms_raise=[[0, 0], [nm, 0], [nm + 0.2, 34], [nm + 0.34, 20], [nm + 0.48, 34], [9, 28]], head_tilt=[[0, 0], [sh_ - 0.1, 0], [sh_ + 0.25, -4], [s.e(23), -2]], torso_roll=[[0, 0], [sh_, 0], [sh_ + 0.4, 2]]),
          LOOK("bomi", "pipo", 0, head=0.35, body=0), LOOK("pipo", "bomi", 0, head=0.35, body=0), EYES("pipo", 0, -11, sh_ - 0.05, nm - 0.02), OPEN("pipo")], P,
     {"az": 12, "bow": True},
     "가까이 · 둘 · 아주 천천히 다가간다", "보미가 눈높이를 맞추고 말한다", faces={"bomi": [(0, "happy"), (s.w(23, 0), "talk"), (s.e(23), "happy")], "pipo": [(0, "happy"), (nm + 0.04, "delight")]},
     speech={"mouth": {"bomi": {"shut": 1.0, "open": 1.0, "swap": {"OO": "EE", "OH": "EH", "S": "EE"}}}})      # warm, not worried (VP): corners up all through

# ================================================================== 24  "So even a tiny puff helps! Bye-bye!"
s = Shot(24)
P, D = first("24 start")
bye, hp = s.w(24, 6), s.w(24, 5)
a24, b24 = cam("24 start"), cam("24 end")


def waving(t0, hz, up_, a=22):
    ks, t, k = [[0, 0], [t0, 0]], t0 + 0.24, 0
    while t < s.len + 0.3:
        ks.append([t, up_ + (a if k % 2 else -a * 0.3)])
        t, k = t + 0.5 / hz, k + 1
    return ks


shot(24, [(24, 0, 6)], [(0, a24), (0.30, a24), (bye + 0.1, b24)],
     D + [MOVE("pipo", larm_raise=waving(bye - 0.12, 2.0, 74, 18), head_nod=[[0, 6], [0.4, 0], [hp - 0.05, 0], [hp + 0.12, -7], [hp + 0.3, 2], [hp + 0.45, -4], [9, -4]], head_tilt=[[0, 0], [0.5, 5], [hp, -4], [bye, 0], [bye + 0.5, -4], [bye + 1.1, 4], [9, 0]],
               rarm_raise=[[0, 0], [s.w(24, 3), 0], [s.w(24, 3) + 0.2, 20], [hp + 0.3, 6]]),
          {"who": "pipo", "do": "hop", "soft": True, "at": round(hp - 0.05, 3), "hop_face": "talk", "arms": None, "height": 0.35},
          MOVE("bomi", rarm_raise=waving(bye + 0.05, 1.6, 96, 16)), MOVE("miso", rarm_raise=waving(bye + 0.16, 1.4, 84, 12)), MOVE("tali", larm_raise=waving(bye + 0.10, 1.9, 100, 18)),
          LOOK("pipo", {"right": 8, "up": 10}, 0, 0.45, head=0.3, body=0), LOOK("pipo", "camera", 0.5, head=0.4, body=0)]
     + [x for i, n in enumerate(("bomi", "miso", "tali")) for x in (LOOK(n, "pipo", 0.1 * i, bye - 0.1 + 0.1 * i, head=0.3, body=0), LOOK(n, "camera", bye - 0.06 + 0.1 * i, head=0.4, body=0))], P,
     {"az": 10, "bow": True, "big": dict(SKY, move=[[0, 0, -0.5, 0], [s.len, 0, -1.2, 0]]),
      "small": {"keys": [{"t": 0, "at": [1.0, -4.2], "low": 13.3}, {"t": s.len, "at": [1.0, -4.2], "low": 13.3, "d": [0, -0.3, 0]}], "bob": 0.08, "look": [[0, 0, -1], [9, 0, -1]]}},
     "피포에서 시작해 넷과 바다와 무지개까지 멀어진다", "작은 바람도 도움이 된다. 안녕!", faces={"pipo": [(0, "talk"), (s.e(24), "beam")], "bomi": [(0, "happy"), (s.e(24) + 0.3, "joy_open")], "miso": [(0, "happy"), (s.e(24) + 0.4, "joy_open")], "tali": [(0, "happy"), (s.e(24) + 0.2, "joy_open")]})

plan = {"title": "Pipo's Tiny Puff", "avatars": "assets/avatars_film5", "cast": {n: n for n in NAMES}, "heights": True, "acting": {"listen": False}, "motion": "smooth", "lips": "lips.json", "lips_clean": {"shut": ["pipo", "bomi"]}, "lids_low": {"pipo": -52, "miso": -42}, "kids_look": "toon3d", "look": "toon3d", "arm_table": True, "beats": beats}
assert " ".join(b["text"] for b in beats).split() == WORDS, "every word in one shot"
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
# captions: a word goes with its shot (VP): an empty word from the cut on, when the next one is still to come
cw, ct = [], []
for q, (wd_, t_) in enumerate(zip(WORDS, TIMES)):
    cw.append(wd_)
    ct.append([0.92, t_[1]] if q == W0[1] else t_)                 # Pipo's stuttered "W-" is heard 0.47 s before the word's own time
    nxt = TIMES[q + 1][0] if q + 1 < len(TIMES) else TM["duration"] + 9
    c_ = [t for t in CUT.values() if t_[0] + 0.25 < t < nxt - 0.02 and t < TM["duration"]]
    if q == W0[6] + 2:                                       # "goes..." is gone before the real plop comes
        cw.append("")
        ct.append([round(t_[1] + 0.30, 3), nxt])
    if c_:
        cw.append("")
        ct.append([round(c_[0] - 0.01, 4), nxt])
json.dump({"about": "timings.json with empty words: no caption stays over a cut", "words": cw, "times": ct}, open(os.path.join(CLIP, "captions.json"), "w"), indent=0)
print("plan: %d shots, %.2f s" % (len(beats), TM["duration"]), " ".join("%d:%.2f" % (n, CUT[n + 1] - CUT[n]) for n in range(1, 25)))
