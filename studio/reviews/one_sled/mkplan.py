"""Plan of film 2, "One Sled, Three Friends" (bounce/clips/one_sled).

    python3 studio/reviews/one_sled/mkplan.py     -> bounce/clips/one_sled/plan.json

One beat per script line (20), all on kids_snow_hill. World: +y = the free camera side, screen left = the side
that is 90 degrees to the right of the sled when the lens looks at its nose. Everything about the sled is written in
the SLED'S OWN frame (x right, y ahead, nose curl at y 4.2) with loc(): friends stand and hold there.

The idea of the staging (2026-12-24, second plan):
  act 1  the sled stops with its nose to the camera; pipo and miso pull the curl from both sides, tavi sits behind
         it and holds on: three faces round one thing. It slips FORWARD, out from under tavi, past the lens.
  act 2  whoever looks after the sled looks at us: sad faces from the front, the hill behind them.
  act 3  up the hill from its free side (+x; the flag line stands on the other side), the empty seats toward us,
         and down again; the last pictures from the same side of the sled.
Friends: tavi (fox, slid first), pipo (chick, goes first in the end), miso (cat). Seats: pipo 1, miso 2, tavi 3.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CLIP = os.path.join(ROOT, "bounce", "clips", "one_sled")
L = ['Whoosh! Tavi slides down the snowy hill!', '"Again, again!" laughs Tavi.', 'But there is only one sled.',
     '"My turn!" says Pipo.', '"No, my turn!" says Miso.', 'Pull, pull, pull! Everyone pulls.',
     'Oops! The sled slides away all by itself!', 'It slides, slides, slides, right to the snowman.',
     'Now nobody can slide.', 'Pipo sits down and feels sad.', '"Sorry, Pipo," says Tavi. "You go first."',
     'They all pull the sled up the hill.', 'Pull, pull, pull! Together, it is easy!',
     'Pipo sits on the sled and looks back.', '"Look!" says Pipo. "Room for three!"',
     'Squeeze, squeeze, squeeze! One, two, three friends!', 'Whoosh! They all slide down together!',
     'They stop in soft snow and laugh.', '"Again, again!" they all cheer.', 'Sharing makes every ride more fun!']
TM = json.load(open(os.path.join(CLIP, "timings.json")))
assert " ".join(L).split() == open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split()

# ---- the hill (render/setlib/kids_snow_hill.py slope_z) and the sled lying on it
TOP_, FOOT_, H_ = (20.0, -33.0), (13.0, -15.5), 6.0
SL = math.hypot(FOOT_[0] - TOP_[0], FOOT_[1] - TOP_[1])
UX, UY = (FOOT_[0] - TOP_[0]) / SL, (FOOT_[1] - TOP_[1]) / SL
RY = 21.8                                      # yaw of the run (nose down the hill)
FPS = 24


def slope_z(x, y):
    px, py = x - TOP_[0], y - TOP_[1]
    t, d = (px * UX + py * UY) / SL, px * -UY + py * UX
    if t <= 0.0:
        a = math.exp(-((t * SL) / 6.5) ** 2)
    elif t < 1.0:
        a = 1.0 - (0.65 * t + 0.35 * t * t * (3 - 2 * t))
    else:
        a = 0.0
    return H_ * a * math.exp(-(d / 6.0) ** 2)


def on_run(s):
    return TOP_[0] + UX * s, TOP_[1] + UY * s


_REST = {}


def lie(s):
    """(z, pitch) of the 10 long sled lying on the run with its middle s studs below the top: both runner ends (or
    the middle, on the round top) touch the packed snow and nothing goes under it."""
    k = round(s * 20)
    if k not in _REST:
        s_ = k / 20.0
        f = lambda q: slope_z(*on_run(q)) + 0.05
        ys = [-4.85 + 0.25 * i for i in range(37)]
        best = None
        for p in range(-240, 10, 2):
            tp, cp = math.tan(math.radians(p / 10.0)), math.cos(math.radians(p / 10.0))
            z = max(f(s_ + y * cp) - y * cp * tp for y in ys)
            if best is None or z < best[0]:
                best = (z, p / 10.0)
        _REST[k] = best
    return _REST[k]


def ride(s):
    """(x, y, z, pitch) on the run, smooth between the measured places."""
    a = math.floor(s * 4) / 4.0
    q = (s - a) * 4
    (z0, p0), (z1, p1) = lie(a), lie(a + 0.25)
    x, y = on_run(s)
    return x, y, z0 + (z1 - z0) * q, p0 + (p1 - p0) * q


def fwd(yaw):
    return (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))


def rgt(yaw):
    return (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))


def loc(c, yaw, x, y):
    """Prop-frame (x right, y ahead) -> world."""
    f, r = fwd(yaw), rgt(yaw)
    return [round(c[0] + x * r[0] + y * f[0], 3), round(c[1] + x * r[1] + y * f[1], 3)]


def track(keys):
    """Smooth no-overshoot curve through [(t, v)] (the same as moves/sledplay.py)."""
    ts, vs = [k[0] for k in keys], [k[1] for k in keys]
    n = len(ts)
    m = [0.0] * n
    for i in range(1, n - 1):
        d0, d1 = (vs[i] - vs[i - 1]) / (ts[i] - ts[i - 1]), (vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i])
        m[i] = 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
    if n > 2:                                          # it may start and end moving
        m[0] = (vs[1] - vs[0]) / (ts[1] - ts[0])
        if abs(vs[-1] - vs[-2]) < 1e-9:
            m[-1] = 0.0

    def fn(t):
        if t <= ts[0]:
            return vs[0]
        if t >= ts[-1]:
            return vs[-1]
        i = max(k for k in range(n) if ts[k] <= t)
        h = ts[i + 1] - ts[i]
        u = (t - ts[i]) / h
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * h * m[i] + (3 * u2 - 2 * u3) * vs[i + 1]
                + (u3 - u2) * h * m[i + 1])
    return fn


SEAT = {1: 2.6, 2: -0.1, 3: -3.55}             # propinfo "sled" seats (y in the sled frame)
RIDE = dict(pipo=1, miso=2, tavi=3)
SNUG = dict(pipo=(-0.55, 0.3), miso=(0.02, 0.6), tavi=(0.66, 1.25))       # "squeeze": this far from the seat (x, y)
N = [0]


def T(i):
    return TM["times"][W0[i]][0]


W0, _k = [], 0
for l_ in L:
    W0.append(_k)
    _k += len(l_.split())
LEN = [(TM["times"][W0[i + 1]][0] if i < 19 else TM["duration"]) - (T(i) if i else 0.0) for i in range(20)]


def wt(i, k):
    """Time of word k in beat i, from the beat's start."""
    return TM["times"][W0[i] + k][0] - (T(i) if i else 0.0)


def sh(on, ko, at=0, **k):
    N[0] += 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": "",
         "pass_by": True, "ok": ["EDGE", "BLOCK", "TINY", "BACK"]}
    d.update(k)
    return d


def pt(p, z=0.0):
    return {"x": round(p[0], 2), "y": round(p[1], 2), "z": round(z, 2)}


F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
LOOK = lambda who, tg, at=0, **k: dict({"who": who, "do": "look_at", "target": tg, "at": at}, **k)
POSE = lambda who, pose, at=0, **k: dict({"who": who, "do": "pose", "pose": pose, "at": at, "keep": True}, **k)
CURVE = lambda who, at=0, **ch: {"who": who, "do": "curve", "at": at, "ch": {k.replace("_", "."): v for k, v in ch.items()}}
HOLD = lambda who, at=0, **k: dict({"who": who, "do": "hold_on", "at": at}, **k)
SITS = lambda who, n, **k: dict({"who": who, "do": "sit", "on": "sled%d" % n, "seated": True, "at": 0}, **k)
FLOOR = lambda who: {"who": who, "do": "sit", "on": "floor", "seated": True, "at": 0}
ALL = ("tavi", "pipo", "miso")


def talk(who, t0, t1, why, rest="happy", face="talk"):
    """An open mouth has a reason and an end."""
    return [F(who, face, t0), F(who, rest, t1)], [who, "talk", t0, t1, why]


CARRY = lambda who, dur=0.35: {"who": who, "do": "flow_in", "dur": dur}     # opens in the last pose of the beat before
CONT = [["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"], ["pipo", "tavi", -1.0, "end"]]     # meant touches


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_snow_hill", "life": [0, 0], "place": place, "do": do, "shots": shots,
         "props": list(props), "still_ok": True, "contacts": CONT}
    b.update(kw)
    do += [F(d["who"], d.get("after", "happy"), round(d["at"] + 0.4, 3)) for d in do if d["do"] == "hop"]     # a hop shuts the eyes: open again
    for d in do:
        if d["do"] == "sit" and d["on"].startswith("sled") and not d.get("seated"):
            for k_, e in enumerate(do):
                if e["do"] == "feet_tilt" and e["who"] == d["who"]:
                    do[k_] = dict(e, until=round(d["at"] + 0.12, 3))      # the seat carries the friend from here
    do += [{"who": d["who"], "do": "soft", "at": d["at"], "until": round(d["at"] + 0.75, 3)} for d in do if d["do"] == "sit" and not d.get("seated")]
    do += [{"who": d["who"], "do": "feet_off", "at": 0 if d.get("seated") else round(d["at"] + 0.2, 3), "until": d.get("shade", d.get("until", LEN[i] + 1))}
           for d in do if d["do"] == "sit" and d["on"].startswith("sled")]
    for d in do:                               # without an end the acting kit takes the look over at the next speaker
        if d["do"] == "look_at" and "until" not in d:
            d["until"] = round(LEN[i] + 1.0, 2)
    beats.append(b)


def sled(i, fn, kind="sled", **k):
    """The sled of beat i on its way: fn(t) = (x, y, yaw, z, pitch), one key per frame."""
    n = int(round(LEN[i] * FPS)) + 2
    path = [[round(q / FPS, 5)] + [round(v, 4) for v in fn(q / FPS)] for q in range(n + 1)]
    p = path[0]
    if all(all(abs(a - b) < 1e-4 for a, b in zip(p[1:], q[1:])) for q in path):
        path = [path[0], path[-1]]
    d = {"prop": kind, "name": "sled", "pos": [p[1], p[2], p[4]], "yaw": p[3], "path": path}
    d.update(k)
    return d


def head(c, az, dist, z):
    """A place to look at: from c, dist studs toward the camera direction az."""
    f = fwd(az)
    return [round(c[0] + f[0] * dist, 2), round(c[1] + f[1] * dist, 2), z]


def trail(who, fn, t0, t1, every=0.125, y=-3.5, size=0.5, n=4):
    """Loose snow flies up on both sides behind the runners while the sled runs: fn(t) = (x, y, yaw, z, pitch)."""
    out, t, k = [], t0, 0
    while t < t1:
        c = fn(t)
        out.append({"who": who, "do": "puff", "at": round(t, 3), "pos": loc(c[:2], c[2], (-1.25, 1.25)[k % 2], y) + [round(max(c[3] - 0.03, slope_z(*loc(c[:2], c[2], 0, y))), 2)],
                    "n": n, "spread": 0.9, "size": size, "dur": 0.42})
        t, k = t + every, k + 1
    return out


def plough(who, c, yaw, at, z=0.05):
    """The sled digs into the soft snow: a big soft wave on both sides of the nose."""
    return [{"who": who, "do": "puff", "at": round(at + q, 3), "pos": loc(c, yaw, x, y) + [z], "n": 9, "spread": 2.0, "size": sz, "dur": 0.75}
            for q, x, y, sz in ((0.0, 1.6, 3.8, 0.95), (0.03, -1.6, 3.8, 0.95), (0.10, 1.9, 1.5, 0.75), (0.12, -1.9, 1.5, 0.75))]


beats = []
YR = 40.0                                      # the sled at rest: nose to the camera
S_REST = math.hypot(12.0, 30.0)                # its place on the run line = (8, -3)
R = (8.0, -3.0)
CAM = 34.0                                     # the camera of act 1 and 2 looks up the run: hill behind the friends
WAIT = dict(pipo=loc(R, YR, -3.2, 3.6) + [YR - 48], miso=loc(R, YR, 3.35, 3.5) + [YR + 48])
CURL = (4.02, 1.24)                            # y, z of the cream roll on the curl: the grip
TP = dict(pipo=(-1.9, 4.25), miso=(1.75, 4.25))     # where they stand to pull it: beside it, half turned to us
TA = 40.0                                      # that much turned from the sled's nose direction
TUG = dict(pipo=loc(R, YR, *TP["pipo"]) + [YR - TA], miso=loc(R, YR, *TP["miso"]) + [YR + TA])
GRIP = dict(pipo=dict(right=["prop:sled", -1.0, CURL[0] + 0.14, CURL[1] + 0.17]), miso=dict(left=["prop:sled", 1.0, CURL[0] + 0.14, CURL[1] + 0.17]),      # the near hand, on top of the roll: in plain sight
            # beat 5: the hand next to the camera has the front rope in its fist, low before the belly (the rope: rope5.py)
            fist=dict(pipo=dict(left=["pipo", -0.36, 1.0, -0.62]), miso=dict(right=["miso", 0.50, 0.92, -0.66])),
            tavi=dict(left=["prop:sled", -0.86, 1.35, 1.08], right=["prop:sled", 0.86, 1.35, 1.08], front=False))      # on the knees
FWD = -1.9                                    # tavi alone sits this much behind seat 1 (three heads need room)


def rest(yaw=0.0, back=0.0):
    c = loc(R, YR, 0.0, back)
    return (c[0], c[1], YR + yaw, 0.05, 0.0)


# ---- 0 Whoosh! Tavi slides down the snowy hill!
BUMP = 25.8                                    # a low snow heap lies across the run here: a little hop
s0 = track([(0.0, 3.4), (0.5, 10.2), (0.875, 17.4), (1.125, 22.4), (1.292, 25.4), (1.5, 28.7), (1.75, 31.3), (2.0, S_REST), (2.4, S_REST)])


def slide(s, yaw_to, s_turn=27.5):
    x, y, z, pi = ride(s)
    b = max(0.0, 1.0 - abs(s - BUMP - 0.4) / 3.6)
    b = b * b * (3 - 2 * b)
    db = 6.0 * max(-1.0, min(1.0, (BUMP + 0.4 - s) / 2.0)) * (1.0 if abs(s - BUMP - 0.4) < 3.6 else 0.0) * min(1.0, 3 * b)
    q = max(0.0, min(1.0, (s - s_turn) / (S_REST - s_turn)))
    return (x, y, RY + (yaw_to - RY) * q * q * (3 - 2 * q), z + 0.42 * b, pi + db)


t_b = next(q / 240.0 for q in range(480) if s0(q / 240.0) > BUMP + 1.0)
B(0, dict(tavi=[*on_run(3.4), RY], **WAIT),
  [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, F("tavi", "joy_open", 0),
   POSE("tavi", {"arms.raise": [84, 84], "arms.swing": [22, 22]}, 0.0),
   HOLD("tavi", t_b - 0.05, ease=0.2, **GRIP["tavi"]),
   CURVE("tavi", 0, torso_pitch=[[0, -10], [0.6, -14], [t_b - 0.1, -6], [t_b + 0.05, 8], [1.62, 13], [2.0, -7], [2.3, 0]],
         head_nod=[[0, 8], [0.6, 11], [t_b, 0], [1.62, -5], [2.0, 4], [2.3, 0]],
         root_squash=[[0, 0], [t_b - 0.2, 0], [t_b - 0.06, -0.05], [t_b + 0.09, 0.10], [t_b + 0.26, -0.02], [t_b + 0.42, 0]],
         arms_raise=[[0, 0], [0.3, 9], [0.6, -5], [0.9, 8], [1.2, 0]]),
   F("pipo", "happy"), F("miso", "happy"), LOOK("pipo", "tavi", 0), LOOK("miso", "tavi", 0), LOOK("tavi", head(R, CAM, 20, 3.4), 0),
   {"who": "pipo", "do": "hop", "at": 1.5}] + trail("tavi", lambda t: slide(s0(t), YR), 0.25, 1.6) + plough("tavi", R, YR, 1.72),
  [sh("tavi", "타비 정면 비스듬히 · 내려오는 썰매 앞에서 물러나며 줌아웃", cam="zoom_out", size=0.40, to_size=0.235, az=RY + 14, to_az=CAM - 6, el=9,
      follow=True, over=1.75)],
  [sled(0, lambda t: slide(s0(t), YR))],
  mouths=[["tavi", "joy_open", 0, "end", "laughs all the way down"]],
  feel="신난다!", act_ko="타비가 두 팔을 벌리고 언덕을 쌩 내려와, 눈 둔덕에서 통 튀고, 앞을 잡으며 옆으로 돌아 멈춘다. 피포와 미소가 양쪽에서 기다린다")

# ---- 1 "Again, again!" laughs Tavi.
d, m = talk("tavi", 0, wt(1, 1) + 0.42, "says: Again, again!", rest="joy_open")
w1 = wt(1, 1)
B(1, dict(tavi=[*R, YR], **WAIT),
  [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}] + d +
  [F("tavi", "happy", 1.62), {"who": "tavi", "do": "laugh", "at": wt(1, 2) - 0.05, "until": 1.6, "amp": 1.0},
   POSE("tavi", {"arms.raise": [78, 78], "arms.swing": [30, 30]}, 0.0),
   POSE("tavi", {"arms.raise": [30, 30], "arms.swing": [30, 30]}, wt(1, 2) + 0.05),
   CURVE("tavi", 0, root_squash=[[0, 0.09], [0.14, -0.05], [0.28, 0.0], [w1 - 0.08, 0.10], [w1 + 0.1, -0.05], [w1 + 0.26, 0.0]],
         arms_raise=[[0, -34], [0.14, 14], [w1 - 0.08, -34], [w1 + 0.1, 14], [w1 + 0.4, 0]],
         torso_pitch=[[0, 8], [0.14, -7], [w1 - 0.08, 7], [w1 + 0.1, -8], [w1 + 0.4, 0]],
         head_nod=[[0, 0], [0.14, -4], [w1 - 0.08, 3], [w1 + 0.1, -5], [w1 + 0.4, 0]]),
   F("pipo", "happy"), F("miso", "happy"), LOOK("pipo", "tavi", 0), LOOK("miso", "tavi", 0),
   LOOK("pipo", "prop:sled", wt(1, 2)), LOOK("miso", "prop:sled", wt(1, 2) + 0.15),
   LOOK("tavi", head(R, CAM + 4, 14, 3.0), 0)],
  [sh("tavi", "타비 가슴 위 · 두 팔 번쩍 두 번 · 천천히 줌인", cam="zoom_in", size=0.42, to_size=0.46, az=CAM - 24, el=4, face_y=0.42)],
  [sled(1, lambda t: rest())],
  mouths=[m, ["tavi", "joy_open", wt(1, 1) + 0.42, 1.62, "laughs"]],
  feel="또 타고 싶어!", act_ko="타비가 썰매에 앉은 채 \"또, 또!\"에 맞춰 두 번 들썩이며 팔을 번쩍 들고 깔깔 웃는다")

# ---- 2 But there is only one sled.
B(2, dict(tavi=[*R, YR], **WAIT),
  [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, F("tavi", "happy"), F("pipo", "happy"), F("miso", "happy"),
   {"who": "pipo", "do": "walk", "to": TUG["pipo"][:2], "at": 0.12, "speed": 1.2, "start": "stand"},
   {"who": "miso", "do": "walk", "to": TUG["miso"][:2], "at": 0.2, "speed": 1.45, "start": "stand"},
   LOOK("pipo", "prop:sled", 0), LOOK("miso", "prop:sled", 0), LOOK("pipo", "miso", wt(2, 5)), LOOK("miso", "pipo", wt(2, 5) + 0.08),
   F("pipo", "wide", wt(2, 5)), F("miso", "wide", wt(2, 5) + 0.08), F("tavi", "wide", wt(2, 5) + 0.15),
   LOOK("tavi", "pipo", wt(2, 1), then="miso", until=wt(2, 4)),
   {"who": "pipo", "do": "turn", "at": wt(2, 5) - 0.02, "dur": 0.4, "yaw": TUG["pipo"][2]}, {"who": "miso", "do": "turn", "at": wt(2, 5) + 0.04, "dur": 0.4, "yaw": TUG["miso"][2]},
   HOLD("pipo", wt(2, 5) + 0.12, ease=0.3, **GRIP["pipo"]), HOLD("miso", wt(2, 5) + 0.2, ease=0.3, **GRIP["miso"]),
   POSE("tavi", {"arms.raise": [16, 16], "arms.swing": [30, 30]}, 0.0)],
  [sh(pt(loc(R, YR, 0, 1.6)), "셋과 썰매 하나 · 위에서 · 양쪽에서 썰매로 다가옴", size=0.38, az=CAM, el=14, face_y=0.40)],
  [sled(2, lambda t: rest())], mouths=[],
  feel="어, 썰매가 하나뿐이네", act_ko="피포와 미소가 양쪽에서 썰매로 다가온다. 그러다 서로를 보고 눈이 커진다. 타비는 둘을 번갈아 본다")

def FREE(who, keys, at=0):
    """The other arm goes out for balance."""
    g = "larm" if who == "pipo" else "rarm"
    return CURVE(who, at, **{g + "_raise": keys, g + "_elbow": [[0, 14]]})


# ---- 3 "My turn!" says Pipo.
d, m = talk("pipo", 0, wt(3, 2) + 0.05, "says: My turn!", rest="cross_awake", face="cross_awake_talk")
t3 = wt(3, 1)
y3 = track([(0.0, 0.0), (0.14, 0.0), (0.36, 4.6), (0.7, 3.4), (0.95, 3.6), (1.2, 5.4), (1.8, 4.5)])
B(3, dict(tavi=[*R, YR], **TUG),
  [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, F("tavi", "wide"), LOOK("tavi", "pipo", 0),
   F("miso", "wide"), LOOK("miso", "pipo", 0.1),
   {"who": "miso", "do": "tug", **GRIP["miso"], "aside": TA - 90, "at": 0, "on": True, "keys": [[0, 8, 6], [0.14, 8, 8], [0.4, 2, 6], [0.9, 6, 10], [1.2, 3, 8], [1.8, 9, 12]]}, CARRY("miso"), HOLD("miso", 0, **GRIP["miso"]),
   CURVE("tavi", 0, torso_roll=[[0, 0], [0.16, 0], [0.4, 9], [0.8, -3], [1.2, 5], [1.6, 0]]),
   {"who": "pipo", "do": "tug", **GRIP["pipo"], "aside": 90 - TA, "at": 0, "on": True, "lean": 13, "low": 14, "pulls": [0.14, 0.98], "more": 21, "dur": 0.5}, FREE("pipo", [[0, 10], [0.14, 14], [0.36, 50], [0.7, 26], [0.98, 24], [1.2, 50], [1.8, 34]]),
   CARRY("tavi"), HOLD("tavi", 0, **GRIP["tavi"]), CARRY("pipo"), HOLD("pipo", 0, **GRIP["pipo"])] + d +
  [LOOK("pipo", loc(R, YR, 1.2, 8.5) + [3.2], 0)],
  [sh(pt(loc(R, YR, -1.25, 3.9)), "피포 · 썰매 앞머리를 잡고 몸을 젖혀 당김", size=0.64, az=YR - 15, el=7, face_y=0.42)],
  [sled(3, lambda t: rest(y3(t)))], mouths=[m],
  feel="내 차례야!", act_ko="피포가 썰매 앞머리를 두 손으로 꽉 잡고 발을 버티며 온몸으로 젖혀 당긴다. 썰매가 타비를 태운 채 피포 쪽으로 돌아간다")

# ---- 4 "No, my turn!" says Miso.
d, m = talk("miso", 0, wt(4, 3) + 0.05, "says: No, my turn!", rest="cross", face="cross_talk")
t4 = wt(4, 1)
y4 = track([(0.0, 4.5), (0.14, 4.5), (0.42, -3.0), (0.62, -2.2), (0.86, -5.0), (1.2, -2.8), (1.9, -3.0)])
PULL4 = [[0, 12, 18]]                          # three pulls, far back; the last key is the pose beat 5 (approved) opens with
for k_, tp_ in enumerate((0.14, 0.62, 1.40)):
    PULL4 += [[tp_, 14, 17] if k_ == 1 else [tp_, 5, 13], [tp_ + 0.176, 34, 30]] + ([] if k_ == 0 else [[tp_ + 0.42, 22, 21] if k_ == 1 else [1.82, 17.5, 19.2]])
#   (no key between the first pull and the second: 22 -> 5 degrees in 0.06 s threw the whole body in one frame)
B(4, dict(tavi=[*R, YR], **TUG),
  [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, F("tavi", "worried"), LOOK("tavi", "miso", 0), {"who": "tavi", "do": "eyes_open", "at": 0, "until": 1.6},
   CURVE("tavi", 0, torso_roll=[[0, 0], [0.16, 0], [0.44, -10], [0.8, 3], [1.2, -5], [1.6, 0]]),
   F("pipo", "cross_awake"), LOOK("pipo", "miso", 0.1),
   {"who": "pipo", "do": "tug", **GRIP["pipo"], "aside": 90 - TA, "at": 0, "on": True, "lean": 4, "low": 12, "pulls": [1.25], "more": 7}, CARRY("tavi"), HOLD("tavi", 0, **GRIP["tavi"]), CARRY("pipo"),
   HOLD("pipo", 0, **GRIP["pipo"]),
   {"who": "miso", "do": "tug", **GRIP["miso"], "aside": TA - 90, "at": 0, "on": True, "keys": PULL4}, FREE("miso", [[0, 14], [0.14, 14], [0.34, 48], [0.6, 26], [0.84, 50], [1.4, 26], [1.62, 46], [1.9, 40]]), CARRY("miso"),
   HOLD("miso", 0, **GRIP["miso"])] + d +
  [LOOK("miso", loc(R, YR, -1.2, 8.5) + [3.4], 0)],
  [sh(pt(loc(R, YR, 0.55, 3.2)), "미소 · 반대쪽에서 앞머리를 잡아당김 · 뒤에 난처한 타비", size=0.42, az=YR + 10, el=12, face_y=0.41)],
  [sled(4, lambda t: rest(y4(t)))], mouths=[m],
  feel="아니야, 내 차례야!", act_ko="미소가 반대쪽에서 앞머리를 잡고 젖혀 당긴다. 썰매가 이번에는 미소 쪽으로 돈다. 피포도 놓지 않는다. 타비가 흔들흔들한다")

# ---- 5 Pull, pull, pull! Everyone pulls.
P5 = [wt(5, k) for k in range(3)] + [wt(5, 3), wt(5, 4)]
yk = [(0.0, -3.0)]
for k, t_ in enumerate(P5):                    # each pull swings the nose to the other side; the last ones shake it
    yk += [(max(t_ + 0.02, yk[-1][0] + 0.04), yk[-1][1]), (t_ + 0.27, (3.4, -4.4, 3.4, -4.2, 0.0)[k])]
yk += [(LEN[5] + 0.1, 0.0)]
y5 = track(yk)
bk = track([(0.0, 0.0)] + [q for t_ in P5 for q in ((t_ + 0.03, 0.0), (t_ + 0.16, -0.16))][:-1] + [(P5[-1] + 0.3, -0.3), (LEN[5] + 0.1, -0.3)])
ARMS4 = {"larm.swing": 14.0, "larm.raise": 38.0, "larm.twist": 0.0, "larm.elbow": 0.0, "rarm.swing": 14.0, "rarm.raise": 38.0, "rarm.twist": 0.0, "rarm.elbow": 0.0}      # beat 5 is approved: it opens with the arms it had (beat 4 has the hands on the knees now)
do5 = [F("tavi", "determined")] + [F(w, "pull_awake") for w in ("pipo", "miso")]
do5 += [SITS("tavi", 1), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, dict(CARRY("tavi", 0.3), keep=ARMS4), HOLD("tavi", 0.05, ease=0.2, **GRIP["tavi"]),
        CURVE("tavi", 0, torso_pitch=[[0, 4]] + [q for t_ in P5[:4] for q in ([t_ + 0.04, 6], [t_ + 0.17, -13])] + [[P5[4], -2], [P5[4] + 0.25, -17], [LEN[5], -16]],
              head_nod=[[0, 0]] + [q for t_ in P5[:4] for q in ([t_ + 0.04, 2], [t_ + 0.17, 8])] + [[P5[4] + 0.3, 10]])]
# tug of war: who pulls hangs far back, the other one is dragged forward; at the last word both hang back
for who, mine, far, near in (("pipo", (0, 2, 4), 50, 18), ("miso", (1, 3, 4), 50, 28)):
    ks = [[0, 4 if who == "pipo" else 20, 14]]
    for k, t_ in enumerate(P5):
        ks += [[max(t_, ks[-1][0] + 0.03), ks[-1][1], ks[-1][2]], [t_ + 0.27, far if k in mine else near, 58 if k in mine else 12]]
    ks += [[P5[4] + 0.38, far - 4, 40], [LEN[5] + 0.1, far - 3, 42]]
    do5 += [{"who": who, "do": "tug", **GRIP[who], "aside": (90 - TA) * (1 if who == "pipo" else -1), "at": 0, "on": True, "keys": [[round(a, 3), b, c] for a, b, c in ks]}, CARRY(who, 0.3), HOLD(who, 0, **GRIP[who]), HOLD(who, 0.06, ease=0.2, **GRIP["fist"][who]),
            {"who": who, "do": "eyes_open", "at": 0, "until": LEN[5]},
            CURVE(who, 0, torso_twist=[[0, 0], [0.25, 16 if who == "miso" else -16]], head_turn=[[0, 0], [0.25, -26 if who == "miso" else 26]])]
do5 += [LOOK("pipo", loc(R, YR, 1.6, 6.4) + [2.8], 0), LOOK("miso", loc(R, YR, -1.6, 6.6) + [2.8], 0), LOOK("tavi", loc(R, YR, 0, 7.5) + [2.4], 0)]


def rope5():
    """knot - pipo's fist - miso's fist - knot, frame by frame."""
    try:
        fist = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rope5.json")))
    except OSError:
        return []
    out = []
    kn_ = lambda t, x: (lambda c: loc(c[:2], c[2], x, 4.62) + [0.85])(rest(y5(t), bk(t)))
    n = min(len(v) for v in fist.values())
    for nm, ends, kind, ln, most in (("rope_p", lambda f: (kn_(f / 24.0, -1.22), fist["pipo"][f]), "sled_rope_s", 0.6, 4),
                                     ("rope_m", lambda f: (kn_(f / 24.0, 1.22), fist["miso"][f]), "sled_rope_s", 0.6, 4),
                                     ("rope_c", lambda f: (fist["pipo"][f], fist["miso"][f]), "sled_rope_m", 2.2, 3)):
        for k in range(most):                      # short stiff pieces that slide over each other: no piece is stretched
            path = []
            for f in range(n):
                a, b = ends(f)
                d = [b[i] - a[i] for i in range(3)]
                h, whole = math.hypot(d[0], d[1]), math.dist(a, b)
                yaw = math.degrees(math.atan2(-d[0], d[1]))
                if path:
                    yaw += 360.0 * round((path[-1][3] - yaw) / 360.0)
                u = max(0.0, whole - ln) * k / (most - 1) / whole
                path.append([round(f / 24.0, 5), round(a[0] + u * d[0], 4), round(a[1] + u * d[1], 4), round(yaw, 2), round(a[2] + u * d[2], 4), round(math.degrees(math.atan2(d[2], h)), 2)])
            out.append({"prop": kind, "name": "%s%d" % (nm, k), "pos": [path[0][1], path[0][2], path[0][4]], "yaw": path[0][3], "path": path})
    return out


ROPE5 = rope5()
B(5, dict(tavi=[*R, YR], **TUG), do5,
  [sh(pt(loc(R, YR, 0, 3.0)), "셋이 썰매 앞머리를 서로 당김 · 정면 · 천천히 다가감", cam="zoom_in", size=0.40, to_size=0.44, az=YR - 1, el=25, face_y=0.38)],
  [sled(5, lambda t: rest(y5(t), bk(t)), kind="sled_bare" if ROPE5 else "sled")] + ROPE5, mouths=[],
  feel="내 거야, 내 거야!", act_ko="피포는 왼쪽, 미소는 오른쪽에서, 타비는 앉은 채 뒤로. \"당겨\" 할 때마다 한 번씩 온몸을 젖힌다. 앞머리가 이쪽저쪽으로 흔들린다")

# ---- 6 Oops! The sled slides away all by itself!      7 It slides ... right to the snowman.
SLIP = 0.10
HIT = LEN[6] + wt(7, 7) + 0.02                 # the nose touches the snowman on the word
_v = track([(0.0, 0.0), (0.14, 5.9), (0.7, 6.1), (1.34, 6.8), (2.1, 9.2), (3.9, 8.8), (HIT - SLIP, 7.4)])      # one slide through all four shots
#                (2026-12-25, both reviews: it sprang back at two cuts): it starts by itself, gets faster, never goes back
_acc, _x = [0.0], 0.0
for q in range(int((HIT - SLIP) * 240) + 2):
    _x += _v(q / 240.0) / 240.0
    _acc.append(_x)
D_HIT = _acc[int((HIT - SLIP) * 240)]
D_REST = 29.8696                               # from beat 8 on the snowman and the sled stand here (behind the camera, and
#                                                small in S14); in beat 7 they are further off, so that the slide has room
out_ = track([(0.0, 0.0), (0.05, 0.06), (0.22, -0.32), (0.45, -0.26), (3.0, -0.26)])


C8, C9, C10 = wt(6, 4), LEN[6], LEN[6] + wt(7, 4) + 0.02      # the cuts to S08, S09, S10


def away(t):
    """The empty sled, t from the start of beat 6."""
    q = t - SLIP
    d = -0.3 if q <= 0 else (_acc[min(len(_acc) - 1, int(q * 240))] - 0.3 if t < HIT else D_HIT - 0.3 + out_(t - HIT))
    wig = 5.0 * math.sin(2 * math.pi * (q - 0.55) / 1.55) * max(0.0, min(1.0, (q - 0.55) / 0.5)) * max(0.0, min(1.0, (HIT - t) / 1.2)) if q > 0.55 else 0.0
    c = loc(R, YR, 0.0, d)
    return (c[0], c[1], YR + wig, 0.05, 0.0)


t_off = next(q / 240.0 for q in range(480) if _acc[q] > 2.6 + FWD + 5.0 + 0.15)      # the tail has passed under tavi
SP = loc(R, YR, 0.0, D_REST + 4.62 + 1.28)    # the snowman's place
SP7 = loc(R, YR, 0.0, D_HIT + 4.62 + 1.28)    # ... in beat 7
OUT = dict(pipo=YR + 112, miso=YR - 112)       # they fall outward
BK = lambda w, d: [TUG[w][0] + fwd(OUT[w])[0] * d, TUG[w][1] + fwd(OUT[w])[1] * d, TUG[w][2]]
SAT = dict(pipo=BK("pipo", 1.35), miso=BK("miso", 1.45),
           tavi=loc(R, YR, 0.0, 2.6 + FWD + 0.35) + [YR])
# the lowest point the bake counts with is not the drawn seat: that hung 0.3 to 0.4 above the snow (measured on the
# posed skin with floor.py). So much deeper, and the seat and the heels are a little in the snow.
DOWN = dict(tavi=0.38, miso=0.35, pipo=0.30)
do6 = [SITS("tavi", 1, shade=round(SLIP + t_off, 2)), {"who": "tavi", "do": "seat_at", "to": [0, FWD]}, HOLD("tavi", 0, until=SLIP, ease_out=0.06, **GRIP["tavi"]),
       CURVE("tavi", 0, torso_pitch=[[0, -16], [SLIP + 0.02, -17]]),
       {"who": "tavi", "do": "plop", "at": SLIP + 0.02, "off": round(t_off, 3), "h": 0.5, "drag": 0.35, "sink": DOWN["tavi"], "legs_down": -5, "legs_up": [30, 0.16]}]
for who, t_, dst in (("pipo", SLIP, 1.35), ("miso", SLIP + 0.03, 1.45)):
    do6 += [{"who": who, "do": "tug", **GRIP[who], "aside": (90 - TA) * (1 if who == "pipo" else -1), "at": 0, "on": True, "lean": 20 if who == "miso" else 22, "low": 22, "until": t_}, CARRY(who, 0.3),
            HOLD(who, 0, until=t_, ease_out=0.05, **GRIP[who]), HOLD(who, 0, until=t_, ease_out=0.12, **GRIP["fist"][who]), {"who": who, "do": "plop", "at": t_, "dist": dst, "air": 0.27, "dir": OUT[who], "sink": DOWN[who], "legs_down": -3 if who == "miso" else 0}]
for w, t_ in (("pipo", 0.05), ("miso", 0.09), ("tavi", 0.07)):
    do6 += [F(w, "determined" if w == "tavi" else "pull_awake", 0), F(w, "surprise", t_ + 0.04), F(w, "wide", 0.95), LOOK(w, "prop:sled", 0.35), {"who": w, "do": "eyes_open", "at": 0, "until": 2.6}]
do6 += [dict(q, quick=True) for q in trail("tavi", away, 0.4, LEN[6], every=0.08, size=0.65, n=4)]
for w in ALL:                                   # a soft dark spot in the snow under everyone who sits
    do6 += [{"who": w, "do": "seat_shade", "at": 0.3 if w != "tavi" else SLIP + t_off + 0.1, "r": 1.25, "ahead": 0.35, "z": 0.056, "dark": 0.55}, {"who": w, "do": "feet_off", "at": 0.3 if w != "tavi" else SLIP + t_off + 0.1}]      # one soft spot, not three on top of each other
B(6, dict(tavi=[*R, YR], **TUG), do6,
  [sh(pt(loc(R, YR, 0, 3.2)), "셋이 엉덩방아 · 썰매가 타비 밑에서 쏙 빠져 카메라 옆으로 지나감", cam="zoom_out", size=0.43, to_size=0.34, az=CAM - 12, el=10, face_y=0.38, over=0.7),
   sh(pt(loc(R, YR, 0.6, 11.5)), "빈 썰매가 카메라 옆을 쌩 지나감 · 뒤에 앉은 셋", at="w4", size=0.25, az=YR - 24, el=8, face_y=0.50)],
  [sled(6, away)],
  mouths=[[w, "surprise", 0, 0.95, "Oops: the sled slips out of their hands"] for w in ALL],
  **({"sun_az": float(os.environ["SUN6"])} if os.environ.get("SUN6") else {}),
  feel="앗! 놓쳤다!", act_ko="손이 미끄러진다. 피포와 미소는 양옆으로, 타비는 썰매가 엉덩이 밑에서 쏙 빠지며 제자리에 엉덩방아를 찧는다. 빈 썰매가 혼자 미끄러져 간다")

SNOWYAW = YR - 66.0                            # the snowman looks at us, the sled comes from behind its shoulder
kn = track([(0.0, 0.0), (0.10, -9.0), (0.30, 5.0), (0.52, -2.6), (0.75, 1.2), (1.0, 0.0), (4.0, 0.0)])
snowman = lambda wob=None: dict({"prop": "snowman", "name": "snowman", "pos": [SP[0], SP[1], 0.0], "yaw": SNOWYAW},
                                **({} if wob is None else {"path": wob}))
t7 = HIT - LEN[6]
wob7 = [[round(q / FPS, 5), SP7[0], SP7[1], SNOWYAW, 0.0, round(kn(q / FPS - t7) if q / FPS > t7 else 0.0, 3)] for q in range(int(LEN[7] * FPS) + 3)]
do7 = []
for w, t_ in (("pipo", 1.1), ("miso", 0.9), ("tavi", 1.0)):
    do7 += [FLOOR(w), CURVE(w, 0, root_z=[[0, 0.13 - DOWN[w]]]), F(w, "wide"), LOOK(w, "prop:sled", 0)]
do7 += trail("tavi", lambda t: away(t + LEN[6]), 0.0, t7 - 0.05, every=0.07, size=0.72, n=4)
do7 += [{"who": "tavi", "do": "puff", "at": round(t7, 3), "pos": loc(R, YR, x, D_HIT + 4.4) + [0.1], "n": 7, "spread": 1.5, "size": 0.6, "dur": 0.6} for x in (-1.2, 1.2)]
B(7, {w: SAT[w] for w in ALL}, do7,
  [sh("prop:sled", "빈 썰매 옆을 나란히 따라감 · 뒤 풍경이 휙휙 · 앞머리가 이리저리", follow=True, size=0.145, az=YR - 60, el=9, face_y=0.53),
   sh(pt(loc(SP7, YR, -0.6, -2.4)), "눈사람 · 썰매가 와서 톡 · 눈사람이 흔들", at="w4", size=0.42, az=YR - 38, el=8, face_y=0.36)],
  [sled(7, lambda t: away(t + LEN[6])), dict(snowman(wob7), prop="snowman_top"), {"prop": "snowman_heap", "name": "heap", "pos": [*SP7, 0.0], "yaw": SNOWYAW}], mouths=[],
  feel="어어, 저기까지 가네...", act_ko="빈 썰매가 이리저리 흔들리며 쭉 미끄러져 눈사람에 톡 닿는다. 눈사람이 뒤뚱 흔들린다. 셋은 멀리 앉아서 본다")

# ---- 8 Now nobody can slide.
G = loc(R, YR, 0.0, 3.0)                       # act 2: they stand where they fell, a little closer, all looking after it
GRP = dict(pipo=loc(G, CAM, -2.95, 0.45) + [CAM + 4], tavi=loc(G, CAM, 0.12, -1.1) + [CAM - 2], miso=loc(G, CAM, 3.1, 0.3) + [CAM - 6])
FAR = head(G, YR, 30, 1.5)
SLED8 = (*loc(R, YR, 0.0, D_REST - 0.3 - 0.26), YR, 0.05, 0.0)
B(8, dict(GRP),
  [F("pipo", "sad"), F("tavi", "worried"), F("miso", "worried")] + [LOOK(w, FAR, 0) for w in ALL] +
  [CURVE(w, o, torso_pitch=[[0, 0], [0.22, -4], [0.6, 11]], head_nod=[[0, 0], [0.22, -5], [0.62, 7]],
         arms_swing=[[0, 0], [0.6, 14]], root_squash=[[0, 0], [0.22, -0.015], [0.6, 0.035]]) for w, o in (("tavi", 0.30), ("pipo", 0.42), ("miso", 0.52))] +
  [LOOK("tavi", head(G, CAM, 7, 0.4), 0.75), LOOK("pipo", head(G, CAM, 6, 0.2), 1.0), LOOK("miso", "tavi", 1.05)],
  [sh(pt(G), "셋의 얼굴 · 시무룩 · 정면", size=0.365, az=CAM, el=6, face_y=0.40)],
  [sled(8, lambda t: SLED8), snowman()], mouths=[],
  not_shown={"slide": "the sled they slide on has gone away to the snowman; the three stand without it"},
  feel="이제 아무도 못 타...", act_ko="셋이 나란히 서서 멀리 간 썰매를 본다. 한숨과 함께 어깨가 툭 처진다")

# ---- 9 Pipo sits down and feels sad.
HANDS = dict(left=["pipo", -0.34, 0.86, -0.50], right=["pipo", 0.34, 0.86, -0.50])      # in the lap, ON the belly
TOES = 78.0                                   # seated: the feet lie flat ahead of the round belly (toes up, they were hidden behind it)
SAD = {"torso_pitch": [[0, 0], [0.5, 5]], "head_nod": [[0, 0], [0.5, -8]]}     # the shoulders sink, the face stays up: bowed, it looks cross
B(9, dict(GRP),
  [F("pipo", "sad"), {"who": "pipo", "do": "plop", "at": wt(9, 1) - 0.12, "dist": 0.55, "air": 0.31, "gentle": True, "sink": 0.2, "foot": TOES}, F("pipo", "sad_low", wt(9, 1)),
   {"who": "pipo", "do": "seat_shade", "at": wt(9, 1) + 0.15, "r": 1.25, "ahead": 0.35, "z": 0.056},
   HOLD("pipo", wt(9, 1) - 0.1, ease=0.30, **HANDS), CURVE("pipo", wt(9, 3), **SAD), LOOK("pipo", "ahead", 0), LOOK("pipo", dict(right=0, up=-24), wt(9, 1), only="eyes"),
   CURVE("tavi", -0.1, torso_pitch=[[0, 11]], head_nod=[[0, 7]], arms_swing=[[0, 14]]), CURVE("miso", -0.1, torso_pitch=[[0, 11]], head_nod=[[0, 7]], arms_swing=[[0, 14]]),
   F("tavi", "worried"), F("miso", "worried"), LOOK("tavi", loc(GRP["pipo"], CAM, 0.6, 2.2) + [1.8], wt(9, 1) + 0.1), LOOK("miso", "pipo", wt(9, 1) + 0.3)],
  [sh("pipo", "피포 크게 · 조금 위에서 · 천천히 줌인", cam="zoom_in", size=0.54, to_size=0.58, side=0.17, az=CAM - 4, el=3, face_y=0.42)],
  [sled(9, lambda t: SLED8), snowman()], mouths=[],
  feel="속상해...", act_ko="피포가 눈 위에 털썩 앉아 두 손을 무릎에 놓고 고개를 숙인다. 타비와 미소가 피포를 본다")

# ---- 10 "Sorry, Pipo," says Tavi. "You go first."
P10 = GRP["pipo"][:2]
T10 = loc(P10, CAM, 2.68, 0.05) + [CAM + 12]          # half a step beside pipo, turned to them, face three-quarters to us
M10 = loc(P10, CAM, 6.0, -1.3) + [CAM + 22]
d1, m1 = talk("tavi", 0, 0.86, "says: Sorry, Pipo", rest="concern")      # "Pipo" ends at 21.93 s in the corrected voice (captions.json)
d2, m2 = talk("tavi", wt(10, 4), wt(10, 6) + 0.42, "says: You go first")
up, RISE = wt(10, 6) - 0.02, 0.5                    # the hand is offered, taken (0.35 s before), then both come up together
JOIN = 1.42
THERE = LEN[10] - 0.78
AWAY = loc(P10, CAM + 48, 0.0, 14.0) + [2.6]      # to the lower right, where the sled left the picture in S08
HX = [loc(P10, CAM, 1.30, 0.62) + [1.45], loc(P10, CAM, 1.32, 0.95) + [1.72]]      # where the two hands meet; where they are when both stand
HW = lambda dx: ["world", [[0, *loc(HX[0], CAM, dx, 0), HX[0][2]], [up, *loc(HX[0], CAM, dx, 0), HX[0][2]], [up + RISE, *loc(HX[1], CAM, dx, 0), HX[1][2]]]]
B(10, dict(pipo=P10 + [CAM - 14], tavi=T10, miso=M10),
  [dict(FLOOR("pipo"), until=round(up, 3)), F("pipo", "sad_low"), LOOK("pipo", dict(right=0, up=-24), 0, only="eyes"), F("miso", "concern"), LOOK("miso", "pipo", 0)] + d1 + d2 +
  [CURVE("pipo", 0, **{k: [[0, v[-1][1]], [wt(10, 1), v[-1][1]], [wt(10, 2), 0.3 * v[-1][1]], [up, 0]] for k, v in SAD.items()}),
   CURVE("pipo", 0, root_z=[[0, -0.2], [up, -0.2], [up + 0.25, 0]]),
   CURVE("tavi", 0, torso_pitch=[[0, 4], [0.4, 9], [up - 0.05, 9], [up + RISE, 2], [LEN[10], 1]],
         legs_swing=[[0, 14], [0.4, 62], [up, 64], [up + RISE, 5], [LEN[10], 2]], legs_knee=[[0, 8], [0.4, 70], [up, 72], [up + RISE, 3], [LEN[10], 0]],
         legs_foot=[[0, 4], [0.4, -14], [up, -14], [up + RISE, 2], [LEN[10], 0]],
         head_nod=[[0, -14], [0.35, -20], [up, -20], [up + RISE, -10]], head_tilt=[[0, 0], [0.4, 9], [wt(10, 4), 4], [up + 0.5, 0]]),
   LOOK("tavi", loc(P10, CAM, 1.2, 4.0) + [2.2], 0), LOOK("tavi", loc(P10, CAM, 1.2, 4.0) + [3.2], up + 0.1), LOOK("pipo", loc(P10, CAM, 1.9, 2.6) + [3.4], wt(10, 1)),
   HOLD("pipo", 0, on=True, until=JOIN - 0.05, ease_out=0.3, right=HANDS["right"]), HOLD("pipo", 0, on=True, until=up, ease_out=0.4, left=HANDS["left"]),
   F("pipo", "wide", JOIN), F("pipo", "happy", wt(10, 4) + 0.1),
   HOLD("tavi", 0.10, until=up + RISE + 0.25, ease=0.36, ease_out=0.3, left=HW(0.10)),
   HOLD("pipo", JOIN, until=up + RISE + 0.25, ease=0.3, ease_out=0.3, right=HW(-0.10)),
   {"who": "pipo", "do": "rise", "at": up, "dur": RISE, "planted": True},
   CURVE("pipo", up, legs_foot=[[0, 0], [0.36, 0], [0.58, -TOES]]), CURVE("pipo", 0, legs_foot=[[0, TOES], [9, TOES]]),      # toes down until the feet are out below the belly
   F("miso", "happy", wt(10, 6)), {"who": "miso", "do": "nod", "at": wt(10, 6) + 0.1}] +
  # they are up: all look the way the sled went, pipo points there: that is where they go next
  [CURVE("pipo", up - 0.05, head_nod=[[0, 0], [0.15, -15], [0.4, -13], [0.7, 0]]), {"who": "tavi", "do": "eyes_open", "at": up - 0.25, "until": 9}] +
  [LOOK(w, AWAY, t_, head=h_, speed=1.6) for w, t_, h_ in (("pipo", THERE + 0.26, 1.0), ("tavi", THERE + 0.36, 0.3), ("miso", THERE + 0.40, 1.0))] +
  [HOLD("pipo", THERE + 0.16, ease=0.24, front=False, left=["world", [[0, *loc(P10, CAM, -2.1, 0.35), 1.72]]])],
  [sh(pt(loc(P10, CAM, 1.75, 0)), "타비와 피포 · 손을 내밂 · 손을 잡음 · 함께 일어남", cam="zoom_in", size=0.38, to_size=0.42, az=CAM - 2, el=7, face_y=0.40)],
  [sled(10, lambda t: SLED8), snowman()], mouths=[m1, m2],
  feel="미안해. 네가 먼저 타", act_ko="타비가 무릎을 굽혀 손을 내밀며 사과한다. 피포가 고개를 들고 그 손을 잡는다. 잡은 손 그대로 둘이 함께 천천히 일어선다")

# ---- 11 They all pull the sled up the hill.     12 Pull, pull, pull! Together, it is easy!
YU = RY - 180.0
V = 2.15
SPOT = dict(pipo=(1.14, 12.45), miso=(1.0, 9.02), tavi=(1.0, 5.85))     # beside the rope, all on its far side: the rope and
#                                                                             the hands on it are between us and them
LA, LB = 3.8, 3.5                             # rope pieces: knot (tavi) - knot (miso) - knot (pipo)
HANDS_ON = dict(tavi=dict(left=["prop:rope_a", 0, 0.45, 0]), miso=dict(left=["prop:rope_a", 0, LA, 0]), pipo=dict(left=["prop:rope_b", 0, LB, 0]))


def tilt(x, y):
    """How steep the snow goes up ahead of a walker (deg)."""
    f = fwd(YU)
    return math.degrees(math.atan2(slope_z(x + 0.5 * f[0], y + 0.5 * f[1]) - slope_z(x - 0.5 * f[0], y - 0.5 * f[1]), 1.0))


def snow_line(p, yaw, ln, step=0.5):
    """[x, y, yaw, step, heights of the snow] from p straight ahead (sledplay "feet_tilt")."""
    return [p[0], p[1], yaw, step, [round(slope_z(*loc(p, yaw, 0, q * step)) + 0.01, 3) for q in range(int(ln / step) + 2)]]


def wide():
    """S14: from above on the hill, in front of them and going up with them: the three and the whole sled on its rope, the
    snowman they fetched it from small behind."""
    return sh("miso", "언덕 위에서 내려다봄 · 셋이 썰매를 끌고 우리 쪽으로 올라옴 · 뒤에 눈사람", cam="track_front", size=0.36, to_size=0.38, side=-0.03, az=YU + 27, el=20, follow="up", face_y=0.40)


def hill_walk(i, s_a, bows, carry=False):
    """Beat i: the sled goes up from s_a at V studs a second, everybody on the snow under their own feet, the rope from
    fist to fist."""
    n = LEN[i] + 0.1
    pos = lambda t: ride(s_a - V * t)
    place, do = {}, []
    for who, (sx, sy) in SPOT.items():
        c = pos(0.0)
        p0, p1 = loc(c[:2], YU, sx, sy), loc(on_run(s_a - V * n), YU, sx, sy)
        place[who] = p0 + [YU]
        zs = lambda t: slope_z(*loc(on_run(s_a - V * t), YU, sx, sy)) + 0.02
        do += [{"who": who, "do": "climb", "to": round(zs(0), 3), "dur": 0, "at": 0}]
        q = 0.0
        while q < n:
            do += [{"who": who, "do": "climb", "to": round(zs(q + 0.125), 3), "dur": 0.125, "at": round(q + 0.001, 4)}]
            q += 0.125
        do += [{"who": who, "do": "walk", "to": p1, "at": 0.0, "speed": V, "lean": 11, "through": True, "from": "moving"},
               {"who": who, "do": "bow", "keys": [[round(a_, 3), b_ + 6] for a_, b_ in bows[who]]},
               *([CARRY(who, 0.1)] if carry else []),
               {"who": who, "do": "feet_tilt", "keys": [[q_ / 4.0, round(tilt(*loc(on_run(s_a - V * q_ / 4.0), YU, sx, sy - 0.3)), 2)] for q_ in range(int(n * 4) + 2)],
                "line": snow_line(loc(p0, YU, 0, -4.0), YU, V * n + 8.0)},
               HOLD(who, 0, front=False, **HANDS_ON[who]), F(who, "happy"),
               {"who": who, "do": "eyes_open", "at": 0, "until": round(n, 2)}]
    path = lambda t: (lambda c: (c[0], c[1], YU, c[2], -c[3]))(pos(t))

    def knot(t):
        x, y, _yw, z, pi = path(t)
        f, a = fwd(YU), math.radians(pi)
        d, h = 5.9 * math.cos(a) - 1.19 * math.sin(a), 5.9 * math.sin(a) + 1.19 * math.cos(a)
        return (x + f[0] * d, y + f[1] * d, z + h)

    def piece(a, ln, high):
        """From point a, ln long, straight up the hill, to `high` above the snow there -> (path tuple, its end)."""
        f = fwd(YU)
        el = 0.0
        for _ in range(12):
            d = ln * math.cos(el)
            el = math.asin(max(-0.9, min(0.9, (slope_z(a[0] + f[0] * d, a[1] + f[1] * d) + high - a[2]) / ln)))
        d = ln * math.cos(el)
        return (a[0], a[1], YU, a[2], math.degrees(el)), (a[0] + f[0] * d, a[1] + f[1] * d, a[2] + ln * math.sin(el))
    ra = lambda t: piece(knot(t), LA, 1.2)
    rb = lambda t: piece(ra(t)[1], LB, 1.1)
    props = [sled(i, path, kind="sled_yoke"), sled(i, lambda t: ra(t)[0], kind="sled_rope_a", name="rope_a"),
             sled(i, lambda t: rb(t)[0], kind="sled_rope_b", name="rope_b")]
    return place, do, props


LAG = dict(tavi=0.0, pipo=0.05, miso=0.03)
pl, do, rope = hill_walk(11, 20.7, {w: [[0, 8], [0.35 + o, 17], [0.75 + o, 7], [1.15 + o, 17], [1.55 + o, 8]] for w, o in LAG.items()})
do += [CURVE(w, 0, head_nod=[[0, -9]]) for w in ALL]
B(11, pl, do + [F(w, "determined", 0) for w in ALL] + [F(w, "happy", 0.75) for w in ALL] + [LOOK("miso", "pipo", 0.85)] + [LOOK(w, loc(on_run(6.0), YU, -9.0, 0.0) + [6.0], 0) for w in ("tavi", "pipo")],
  [wide()],
  rope + [snowman()], mouths=[], sun_az=round(YU + 62 - 38, 1),
  feel="같이 끌자!", act_ko="셋이 한 줄을 잡고 몸을 앞으로 기울여 썰매를 끌며 언덕을 오르기 시작한다")

P12 = [wt(12, k) for k in range(3)]
V = 2.1; pl, do, rope = hill_walk(12, 20.7 - 2.15 * LEN[11], {w: [[0, 8]] + [q for t_ in P12 for q in ([t_ + 0.03 + o, 4], [t_ + 0.2 + o, {"miso": 14, "tavi": 13, "pipo": 22}[w]])] + [[wt(12, 3), 2], [LEN[12], 0]] for w, o in LAG.items()}, carry=True)
do += [CURVE(w, 0, head_nod=[[0, -9], [0.2, -20 if w == "tavi" else -12], [wt(12, 3), 0]]) for w in ALL]
do += [F(w, "determined", 0) for w in ALL] + [F(w, "joy_open", wt(12, 3) + 0.05 * k) for k, w in enumerate(ALL)] + [F(w, "happy", wt(12, 6) + 0.42) for w in ALL]
do += [LOOK("miso", "pipo", wt(12, 3) + 0.1)] + [LOOK(w, loc(on_run(-3.0), YU, -11.0, 0.0) + [6.5], 0) for w in ("tavi", "pipo")]
B(12, pl, do,
  [sh("miso", "언덕 중턱 · 가까이 · 셋이 \"당겨\"에 맞춰 몸을 숙임 · 웃음", cam="track_front", size=0.28, to_size=0.30, side=-0.12, az=YU + 57, to_az=YU + 53, el=11, follow="up", face_y=0.50)],
  rope, mouths=[[w, "joy_open", wt(12, 3), wt(12, 6) + 0.42, "Together it is easy: they laugh"] for w in ALL],
  sun_az=round(YU + 62 - 38, 1),
  feel="같이 하니까 쉽다!", act_ko="비탈에서 셋이 \"당겨\"에 맞춰 한꺼번에 몸을 숙여 끈다. 썰매가 쑥쑥 올라온다. 서로 보며 웃는다")

# ---- the sled at the top, ready (beats 13-15): the camera on its free side
S_TOP = 3.4
TX, TY, TZ, TPI = ride(S_TOP)
TOP = (TX, TY)
topsled = lambda i: sled(i, lambda t: (TX, TY, RY, TZ, TPI))


def lie_yaw(off):
    """(z, pitch) of the sled at the top turned `off` deg away from the run."""
    best, f = None, fwd(RY + off)
    for p in range(-240, 60, 2):
        tp, cp = math.tan(math.radians(p / 10.0)), math.cos(math.radians(p / 10.0))
        z = max(slope_z(TX + f[0] * y * cp, TY + f[1] * y * cp) + 0.05 - y * cp * tp for y in [-4.85 + 0.25 * i for i in range(37)])
        if best is None or z < best[0]:
            best = (z, p / 10.0)
    return best


ROUND = 0.46                                  # beat 13 opens with the end of turning the sled round
turn_ = track([(0.0, -20.0), (0.2, -9.5), (0.36, -2.0), (ROUND, 0.0), (3.0, 0.0)])


def turning(t):
    off = turn_(t)
    k = max(0.0, min(1.0, -off / 20.0))
    z, pi = lie_yaw(-20.0)
    return (TX, TY, RY + off, TZ + (z - TZ) * k, TPI + (pi - TPI) * k)


C3 = RY - 58.0


def stand_top(who, x, y, yaw):
    p = loc(TOP, RY, x, y)
    f, r = fwd(yaw), rgt(yaw)
    dz = lambda d: math.degrees(math.atan2(slope_z(p[0] + 0.4 * d[0], p[1] + 0.4 * d[1]) - slope_z(p[0] - 0.4 * d[0], p[1] - 0.4 * d[1]), 0.8))
    return p + [yaw], [{"who": who, "do": "climb", "to": round(slope_z(*p) + 0.02, 2), "dur": 0, "at": 0},
                       {"who": who, "do": "feet_tilt", "keys": [[0, round(dz(f), 1)], [9, round(dz(f), 1)]], "line": snow_line(loc(p, yaw, 0, -3), yaw, 6.0), "side": round(dz(r), 1)}]


pm, cm = stand_top("miso", -3.05, -0.75, RY - 72)             # on the far side, by their own seats: the empty sled is in front
TV = (-2.55, -4.05)
ptv, ct = stand_top("tavi", *TV, RY - 80)                 # beside the tail: pushed it round, holds it while pipo gets on
pp, cp = stand_top("pipo", -3.3, 2.7, RY - 62)            # a good step off the sled
KEEPS = lambda bow0=16, r_at=0: [{"who": "tavi", "do": "bow", "keys": [[0, bow0], [0.4, 16], [9, 16]]}, CURVE("tavi", 0, head_nod=[[0, -12]]),
        HOLD("tavi", 0, left=["prop:sled", -1.36, -3.45, 0.74]), HOLD("tavi", r_at, ease=0.26, right=["prop:sled", -1.36, -4.6, 0.74])]
KEEP = KEEPS()
a_ = math.radians(-20.0)                       # tavi walks with the tail, pushing
PX = TV[0] - 0.2
PUSH = loc(TOP, RY, PX * math.cos(a_) - TV[1] * math.sin(a_), PX * math.sin(a_) + TV[1] * math.cos(a_) - 0.25)
B(13, dict(pipo=pp, miso=pm, tavi=PUSH + [RY - 80]),
  cp + cm + ct[1:] + [{"who": "tavi", "do": "climb", "to": round(slope_z(*PUSH) + 0.02, 2), "dur": 0, "at": 0}, {"who": "tavi", "do": "climb", "to": round(slope_z(*ptv[:2]) + 0.02, 2), "dur": ROUND, "at": 0.01},
   {"who": "tavi", "do": "walk", "to": ptv[:2], "at": 0, "speed": 4.2, "from": "moving"}, {"who": "tavi", "do": "turn", "at": ROUND + 0.04, "dur": 0.4, "yaw": RY - 80}, HOLD("tavi", 0.16, ease=0.3, right=["tavi", 0.55, 0.62, -0.30])] + KEEPS(4, ROUND + 0.42) + [F(w, "happy") for w in ALL] +
  [{"who": "pipo", "do": "sit", "on": "sled1", "at": 0.34}, LOOK("pipo", "prop:sled", 0, until=0.7), CURVE("pipo", 0.5, root_z=[[0, 0], [0.2, 0.95], [0.28, 0.9], [0.44, 0]]),
   F("pipo", "wide", 1.35), CURVE("pipo", 1.08, root_yaw=[[0, 0], [0.42, -20]], torso_twist=[[0, 0], [0.4, -56]], head_turn=[[0, 0], [0.36, -70]], head_nod=[[0, 0], [0.36, 4]]),
   LOOK("miso", "pipo", 0), LOOK("tavi", "pipo", 0)],
  [sh(pt(loc(TOP, RY, 0.2, -0.8), TZ), "언덕 꼭대기 · 피포가 맨 앞에 앉아 뒤를 돌아봄 · 빈자리 둘", size=0.29, az=RY - 76, el=10, side=0.03, face_y=0.42)],
  [sled(13, turning)], mouths=[],
  feel="내가 먼저! 어? 뒤에 자리가...", act_ko="피포가 폴짝 맨 앞자리에 앉는다. 그리고 어깨 너머로 뒤를 돌아본다. 뒤에 긴 빈자리가 있다")

# ---- 14 "Look!" says Pipo. "Room for three!"
d1, m1 = talk("pipo", 0, wt(14, 1) + 0.05, "says: Look!", rest="delight", face="delight_talk")
d2, m2 = talk("pipo", wt(14, 3), wt(14, 5) + 0.45, "says: Room for three!")
MS14 = {"torso_twist": [[0, -56], [0.24, -38], [LEN[14], -42]]}
B(14, dict(pipo=[*TOP, RY], miso=pm, tavi=ptv),
  [CURVE(w, wt(14, 3) - 0.2, head_nod=[[0, 0], [0.3, v], [LEN[14], v]]) for w, v in (("miso", -16), ("tavi", -16))] + [CURVE("pipo", 0, head_nod=[[0, -6], [0.3, -14], [LEN[14], -14]])] +      # chins up: seen from above the brows look cross
  cm + ct + KEEP + [SITS("pipo", 1)] + d1 + d2 +
  [CURVE("pipo", 0, root_squash=[[0, 0], [0.12, 0.05], [0.24, -0.04], [0.38, 0], [wt(14, 3), 0.05], [wt(14, 3) + 0.14, -0.04], [wt(14, 3) + 0.3, 0]], **MS14),
   LOOK("pipo", loc(TOP, RY, 8.0, -4.5) + [TZ + 2.4], 0), LOOK("pipo", loc(TOP, RY, 5.4, -5.4) + [TZ - 0.2], 0.50, head=0.62, speed=1.4), LOOK("pipo", loc(TOP, RY, 8.0, -4.5) + [TZ + 2.4], 0.92), CURVE("pipo", 0, head_turn=[[0, -62], [0.3, -38], [0.6, -6], [0.75, 0]]),
   HOLD("pipo", 0.02, ease=0.16, front=False, right=["world", [[0, *loc(TOP, RY, 1.4, 0.2), TZ + 1.7], [wt(14, 1) + 0.1, *loc(TOP, RY, 1.3, -0.4), TZ + 1.85], [wt(14, 3) - 0.1, *loc(TOP, RY, 1.3, -0.2), TZ + 1.65],
                                                              [wt(14, 3) + 0.15, *loc(TOP, RY, 0.8, 0.9), TZ + 1.15], [wt(14, 5), *loc(TOP, RY, 1.1, 0.9), TZ + 1.6]]]),
   {"who": "pipo", "do": "eyes_open", "at": 0, "until": wt(14, 3) + 0.3}, F("miso", "wide", wt(14, 3)), F("tavi", "wide", wt(14, 3) + 0.15), F("tavi", "happy", wt(14, 5) + 0.25),
   LOOK("miso", "pipo", 0), LOOK("tavi", "pipo", 0), LOOK("miso", loc(TOP, RY, 1.6, -0.4) + [TZ + 1.7], wt(14, 3) + 0.05), LOOK("tavi", loc(TOP, RY, 0.6, -3.2) + [TZ + 0.5], wt(14, 3) + 0.15),
   {"who": "miso", "do": "hop", "at": wt(14, 5) + 0.05, "after": "wide"}, {"who": "miso", "do": "eyes_open", "at": wt(14, 3), "until": 9}, {"who": "tavi", "do": "nod", "at": wt(14, 5) + 0.12}],
  [sh("pipo", "피포 얼굴 · 뒤를 가리키며 \"봐!\"", size=0.46, az=C3 - 42, el=7, side=0.10, face_y=0.44),
   sh(pt(loc(TOP, RY, 0.0, -0.8), TZ), "긴 썰매의 빈자리 둘 · 피포가 가리키고 둘이 좋아함", at="w3-0.05", size=0.32, az=C3 - 8, el=12, face_y=0.42)],
  [topsled(14)], mouths=[m1, m2],
  not_shown={"room": "room = the two empty seats on the sled, which the picture shows"},
  feel="봐! 셋이 탈 수 있어!", act_ko="피포가 몸을 돌려 뒤의 빈자리를 가리키며 외친다. 미소와 타비가 빈자리를 보고 눈이 커지고, 미소가 폴짝 뛴다")

# ---- 15 Squeeze, squeeze, squeeze! One, two, three friends!
SNUGD = lambda w: {"who": w, "do": "seat_at", "to": list(SNUG[w])}
ONE = [wt(15, 3), wt(15, 4), wt(15, 5)]
do15 = cm + ct + [SITS("pipo", 1), CARRY("pipo", 0.3), CARRY("miso", 0.16), CARRY("tavi", 0.24), {"who": "miso", "do": "sit", "on": "sled2", "at": 0.0}, {"who": "tavi", "do": "sit", "on": "sled3", "at": 0.1}]
do15 += [CURVE("miso", 0.06, root_z=[[0, 0], [0.17, 1.0], [0.27, 0.95], [0.44, 0]]), CURVE("tavi", 0.22, root_z=[[0, 0], [0.16, 1.1], [0.24, 1.0], [0.42, 0]]),
         HOLD("tavi", 0.04, until=0.5, ease=0.17, ease_out=0.3, left=["tavi", -0.55, 0.62, -0.05], right=["tavi", 0.6, 0.62, 0.05])]     # feet clear of the deck
do15 += [{"who": "miso", "do": "scoot", "at": wt(15, 1) + 0.12, "dur": 0.3, "to": list(SNUG["miso"])},
         {"who": "tavi", "do": "scoot", "at": 0.36, "dur": 0.4, "to": [SNUG["tavi"][0], 0.0], "hop": 0.0}, {"who": "tavi", "do": "scoot", "at": wt(15, 2) - 0.02, "dur": 0.34, "to": [0.0, SNUG["tavi"][1]]},
         CURVE("tavi", 0.35, torso_roll=[[0, 0], [0.35, 9], [1.5, 10], [2.0, 13]], head_tilt=[[0, 0], [0.35, 5], [1.5, 5], [2.0, 2]], head_nod=[[0, 0], [0.3, -10], [1.5, -8], [2.0, 0]]),
         LOOK("tavi", head(TOP, RY - 44, 12, 7.0), 0.3),
         {"who": "pipo", "do": "scoot", "at": 0.12, "dur": 0.34, "to": [SNUG["pipo"][0], 0.0], "hop": 0.06}, {"who": "pipo", "do": "scoot", "at": wt(15, 2) + 0.2, "dur": 0.26, "to": [0.0, SNUG["pipo"][1]], "hop": 0.1},
         # out of the way of miso's second eye while miso dips, and back to the end pose beat 16 opens with
         {"who": "pipo", "do": "scoot", "at": 0.5, "dur": 0.26, "to": [-0.28, 0.0], "hop": 0.0}, {"who": "pipo", "do": "scoot", "at": 1.5, "dur": 0.45, "to": [0.28, 0.0], "hop": 0.0},
         CURVE("miso", 0.5, torso_roll=[[0, 0], [0.4, 5]]), CURVE("pipo", 0.4, torso_roll=[[0, 0], [0.3, -10], [1.2, -10], [1.9, -5]], head_tilt=[[0, 0], [0.3, -8], [1.2, -8], [1.9, -3]])]
P15, Q15 = [[0, 0], [0.08, -3], [0.27, 6], [0.46, 0]], [[0, 0], [0.17, 13], [0.40, 0]]      # miso: the push and the bump over 4 frames, not in one
do15 += [CURVE("miso", 13 / 24, torso_pitch=[[0, 0], [1 / 24, 12], [2 / 24, 6.5], [3 / 24, 1.5], [4 / 24, 2], [5 / 24, -3], [6 / 24, -2], [8 / 24, 0]],
                       head_nod=[[0, 0], [1 / 24, 8], [2 / 24, 4], [3 / 24, 0]])]      # miso does not spring upright in one frame (f806->807): the bow opens over four
for k, (who, to) in enumerate((("miso", ("pipo",)), ("tavi", ("miso", "pipo")), ("tavi", ("miso", "pipo")))):      # one bump a word: who
    t_ = (wt(15, 0) + 0.30, wt(15, 1) + 0.16, wt(15, 2) + 0.14)[k]                    # comes from behind pushes, it runs forward through the row
    pk = P15 if who == "miso" else [[0, 0], [0.12, -7], [0.2, 9], [0.42, 0]]
    do15 += [CURVE(who, t_ - 0.14, torso_pitch=pk, root_squash=[[0, 0], [0.12, -0.04], [0.2, 0.09], [0.36, 0]])]
    do15 += [CURVE(w, t_ + 0.05 * j, torso_pitch=Q15 if w == "miso" else [[0, 0], [0.1, 15], [0.36, 0]], root_z=[[0, 0], [0.09, 0.15], [0.2, 0]], head_nod=[[0, 0], [0.1, -12], [0.3, 0]], arms_raise=[[0, 0], [0.1, 24], [0.4, 0]]) for j, w in enumerate(to)]
do15 += [F(w, "happy") for w in ALL] + [{"who": w, "do": "eyes_open", "at": 0.5, "until": LEN[15]} for w in ALL]
for who, t_ in zip(("pipo", "miso", "tavi"), ONE):
    do15 += [CURVE(who, t_ - 0.1, root_squash=[[0, 0], [0.08, 0.08], [0.22, -0.05], [0.36, 0.0]], arms_raise=[[0, 0], [0.08, -8], [0.24, 42], [0.75, 32]] if who != "tavi" else [[0, 0], [0.08, -6], [0.24, 6], [0.75, 4]],
                   head_nod=[[0, 0], [0.08, 6], [0.24, -6], [0.5, 0]])]
do15 += [CURVE(w, 0.5, head_nod=[[0, 0], [0.5, v], [LEN[15] - 0.535, v], [LEN[15] - 0.502, 0]]) for w, v in (("pipo", -18), ("miso", -17), ("tavi", -14))]      # chins up under the high camera (gone after the last drawn frame: beat 16 opens as before)
do15 += [LOOK("pipo", loc(TOP, RY, 6.0, 8.0) + [TZ + 2.4], 0), LOOK("pipo", head(TOP, RY - 30, 12, 7.0), ONE[0] - 0.2), LOOK("miso", loc(TOP, RY, 3.5, 7.0) + [TZ + 2.4], 0.2), LOOK("miso", head(TOP, RY - 34, 12, 7.0), ONE[1] - 0.25),
         LOOK("tavi", head(TOP, RY - 40, 12, 7.0), ONE[2] - 0.3)]
B(15, dict(pipo=[*TOP, RY], miso=pm, tavi=ptv), do15,
  [sh(pt(loc(TOP, RY, 0, 0.8), TZ), "셋이 차례로 꼭꼭 붙어 앉음 · 앞 옆에서", cam="zoom_in", size=0.36, to_size=0.40, az=RY - 44, el=16, face_y=0.42, over=1.5)],
  [topsled(15)], mouths=[],
  feel="꼭, 꼭, 꼭! 다 탔다!", act_ko="미소가 피포 뒤에, 타비가 맨 뒤에 앉아 \"꼭, 꼭\" 하며 엉덩이로 당겨 붙는다. \"하나, 둘, 셋\"에 맞춰 앞에서부터 들썩 하며 팔을 벌린다")

# ---- 16 Whoosh! They all slide down together!     17 They stop in soft snow and laugh.
s16 = track([(0.0, S_TOP), (0.17, S_TOP + 0.45), (0.6, 7.2), (1.0, 13.8), (1.3, 19.6), (1.6, 25.4), (1.8, 28.4), (2.0, 30.4), (2.25, 31.8), (2.6, S_REST), (6.0, S_REST)])
t_b = next(q / 240.0 for q in range(600) if s16(q / 240.0) > BUMP + 1.0)
trio = [SITS(w, n) for w, n in RIDE.items()] + [SNUGD(w) for w in RIDE]
down = []
for w, n in RIDE.items():
    o = 0.05 * (n - 1)
    down += [CURVE(w, 0, torso_pitch=[[0, 4], [0.2 + o, 7], [0.55 + o, -12], [1.2 + o, -14], [t_b - 0.05 + o, -7], [t_b + 0.12 + o, 9], [LEN[16] + 0.2, 6]],
                   head_nod=[[0, 0], [0.55 + o, 10], [1.2 + o, 11], [t_b + 0.1 + o, -2], [LEN[16] + 0.2, -3]],
                   root_squash=[[0, 0], [t_b - 0.2 + o, 0], [t_b - 0.05 + o, -0.05], [t_b + 0.09 + o, 0.10], [t_b + 0.26 + o, -0.02], [t_b + 0.4 + o, 0]],
                   torso_roll=[[0, 0], [0.5 + o, 5], [0.9 + o, -5], [1.3 + o, 4], [1.7 + o, 0]])]
B(16, {w: [*TOP, RY] for w in RIDE},
  trio + down + [CARRY(w, 0.22) for w in ALL] + trail("pipo", lambda t: slide(s16(t), YR), 0.45, LEN[16]) + [F(w, "joy_open") for w in ALL] + [CURVE("tavi", 0, torso_roll=[[0, 8], [LEN[16], 2]])] + [LOOK(w, head(R, RY - 62, 60, 3.0), 0) for w in ALL] +
  [POSE(w, {"arms.raise": [74, 74], "arms.swing": [0, 0]}, 0.22 + 0.08 * n) for w, n in RIDE.items()],
  [sh("miso", "셋이 탄 썰매 · 옆에서 낮게 나란히 달리는 카메라 · 비탈과 속도가 보임 · 끝에서 물러나 넓게", cam="zoom_out", size=0.285, to_size=0.225, az=RY - 70, el=3, fov=72, follow=True, side=0.03, face_y=0.44)],
  [sled(16, lambda t: slide(s16(t), YR))], mouths=[[w, "joy_open", 0, "end", "whoosh: all three laugh on the ride"] for w in ALL],
  feel="쌩! 신난다!", act_ko="셋이 탄 썰매가 언덕을 쌩 내려온다. 몸이 뒤로 젖혀지고 팔이 벌어지고, 눈 둔덕에서 함께 통 튄다")

C4 = YR - 32.0                                 # the last pictures
do17 = list(trio)
for w, n in RIDE.items():
    o = 0.05 * (n - 1)
    do17 += [CURVE(w, 0, torso_pitch=[[0, 6], [0.3 + o, 16], [0.62 + o, 12], [0.95 + o, -9], [1.3 + o, 0]], head_nod=[[0, -3], [0.4 + o, -8], [0.95 + o, 4], [1.3 + o, 0]]),
             F(w, "joy_open"), F(w, "happy", 0.62 + o), F(w, "joy", wt(17, 6) - 0.12 + o), F(w, "joy_open", wt(17, 6) + 0.40 + o),
             {"who": w, "do": "laugh", "at": wt(17, 6) - 0.22 + o, "until": LEN[17] + 1, "amp": 1.3},
             POSE(w, {"arms.raise": [74, 74], "arms.swing": [0, 0]}, 0.0), POSE(w, {"arms.raise": [26, 26], "arms.swing": [24, 24]}, 0.16 + o)]
do17 += [LOOK(w, head(R, YR - 50, 14, 3.4), 0) for w in ALL]
do17 += [CURVE(w, 0.45, head_nod=[[0, 0], [0.3, v], [LEN[17] - 0.45, v]]) for w, v in (("pipo", -13), ("miso", -12), ("tavi", -7))] + [{"who": w, "do": "eyes_open", "at": 0, "until": LEN[17] + 1} for w in ALL]      # its smile hides under the beak from above
do17 += [dict(q, quick=True, dur=0.62) for q in plough("pipo", R, YR, 0.10)]      # no lone round balls left at f925-929
BANK = dict(prop="snow_bank", name="bank", pos=loc(R, YR, 0.0, 5.25) + [0.0], yaw=YR)      # what the nose pushed up; it stays
BANK17 = dict(BANK, path=[[0, *BANK["pos"][:2], YR, -0.7], [0.2, *BANK["pos"][:2], YR, -0.7], [0.5, *BANK["pos"][:2], YR, 0.03], [0.62, *BANK["pos"][:2], YR, 0.0]])
C17 = YR - 58.0                                # from the side: three heads in a row, one beside the other
B(17, {w: [*R, YR] for w in RIDE}, do17,
  [sh(pt(loc(R, YR, 0, 0.9)), "썰매가 폭신한 눈에 푹 멈춤 · 앞 옆에서 · 다가감", cam="zoom_in", size=0.34, to_size=0.39, az=C17, el=10, face_y=0.41, lead_in=0.5)],
  [sled(17, lambda t: slide(s16(t + LEN[16]), YR)), BANK17],
  mouths=[[w, "joy_open", 0, 0.75, "still laughing as the sled stops"] for w in ALL] + [[w, "joy", wt(17, 6), "end", "they laugh"] for w in ALL],
  feel="하하하!", act_ko="썰매가 폭신한 눈에 푹 멈추며 셋이 앞으로 쏠렸다가 뒤로 돌아온다. 그리고 어깨를 들썩이며 깔깔 웃는다")

# ---- 18 "Again, again!" they all cheer.     The same side of the sled as before (nobody changes places on the
#      screen), but higher and more from the front; the three sit in a slanting line, so no face covers another.
LEAN = dict(pipo=(-0.72, 0.15, -5.0), miso=(0.0, 0.55, 0.0), tavi=(0.80, 1.35, 7.0))       # seat offset x, y; the body tips outward
BUNCH = [SITS(w, n) for w, n in RIDE.items()] + [{"who": w, "do": "seat_at", "to": list(v[:2])} for w, v in LEAN.items()]
TIP = lambda w, at=0, k=1.0: CURVE(w, at, torso_roll=[[0, k * LEAN[w][2]]], head_tilt=[[0, -0.4 * k * LEAN[w][2]]])
do18 = list(BUNCH) + [TIP(w) for w in ("pipo", "tavi")]
w1 = wt(18, 1)
CHEER = 104.0                                  # both arms up beside the head: the engine keeps each friend's own limit
for w, n in RIDE.items():
    o = 0.05 * (n - 1)
    do18 += [F(w, "talk", o), F(w, "joy_open", w1 + 0.4), F(w, "happy", wt(18, 4) + 0.2),
             POSE(w, {"arms.raise": [20, 20], "arms.swing": [CHEER] * 2} if w != "tavi" else {"arms.raise": [90, 90], "arms.swing": [8, 8]}, 0.0), {"who": w, "do": "eyes_open", "at": 0, "until": LEN[18] + 1}, POSE(w, {"arms.raise": [30, 30], "arms.swing": [26, 26]}, wt(18, 4) + 0.1 + o),
             CURVE(w, o, root_squash=[[0, 0.10], [0.14, -0.05], [0.28, 0.0], [w1 - 0.08, 0.10], [w1 + 0.1, -0.05], [w1 + 0.26, 0.0]],
                   **{"arms_raise" if w == "tavi" else "arms_swing": [[0, -50], [0.14, 10], [w1 - 0.08, -50], [w1 + 0.1, 10], [w1 + 0.4, 0]]},
                   torso_pitch=[[0, 7], [0.14, -6], [w1 - 0.08, 7], [w1 + 0.1, -7], [w1 + 0.4, 0]])]
C18 = YR - 34.0
PT = 20.0
do18 += [LOOK(w, head(R, C18, 14, 6.0), 0) for w in ALL] + [CURVE(w, 0, head_nod=[[0, -12]]) for w in ALL]
do18 += [CURVE("pipo", 0, head_turn=[[0, 0], [0.12, PT]], head_nod=[[0, 0], [0.6, -4], [0.75, -10], [LEN[18], -10]])]      # beak a little to the side: open, it shows
B(18, {w: [*R, YR] for w in RIDE}, do18,
  [sh(pt(loc(R, YR, 0, 1.0)), "셋이 썰매에 앉아 두 번 만세 · 앞 위에서 · 세 얼굴이 나란히", size=0.42, az=C18, el=21, face_y=0.40)],
  [sled(18, lambda t: slide(S_REST, YR)), BANK], mouths=[[w, "talk", 0, wt(18, 4) + 0.2, "all cheer: Again, again!"] for w in ALL],
  feel="또, 또!", act_ko="셋이 썰매에 앉은 채 \"또, 또!\"에 맞춰 함께 들썩이며 두 팔을 번쩍 든다")

# ---- 19 Sharing makes every ride more fun!    The hug: miso's near arm round pipo, tavi's round miso, pipo's hand on miso's.
C19 = YR - 44.0
do19 = list(BUNCH) + [TIP(w) for w in ("pipo", "tavi")] + [F(w, "happy") for w in ALL]
do19 += [{"who": "miso", "do": "scoot", "at": 0.06, "dur": 0.34, "to": [0.05, 0.95], "hop": 0.1}, {"who": "tavi", "do": "scoot", "at": 0.04, "dur": 0.24, "to": [0.32, 0.75], "hop": 0.06}, {"who": "tavi", "do": "scoot", "at": 0.24, "dur": 0.38, "to": [0.82, 1.62], "hop": 0.08},
         {"who": "pipo", "do": "scoot", "at": 0.0, "dur": 0.24, "to": [-0.25, 0.25], "hop": 0.04}]
do19 += [CURVE("miso", 0.1, torso_pitch=[[0, 0], [0.4, 4]], torso_twist=[[0, 0], [0.4, 20]], torso_roll=[[0, 0], [0.4, 3]], head_turn=[[0, 0], [0.4, -14]], head_nod=[[0, 0], [0.45, -10]], head_tilt=[[0, 0], [0.5, 6]]),
         CURVE("tavi", 0.0, torso_roll=[[0, 0], [0.25, 8], [0.5, 8], [0.85, 0]], head_tilt=[[0, 0], [0.25, 6], [0.5, 6], [0.85, 0]]),
         CURVE("tavi", 0.2, head_tilt=[[0, 0], [0.45, 5]], torso_pitch=[[0, 0], [0.45, 5]], torso_twist=[[0, 0], [0.45, -6]], torso_roll=[[0, 0], [0.45, 3]], head_turn=[[0, 0], [0.45, -14]], head_nod=[[0, 0], [0.5, -8]]),
         CURVE("pipo", 0.0, torso_pitch=[[0, 0], [0.45, -2]], torso_roll=[[0, 0], [0.24, -12], [0.6, -11]], head_tilt=[[0, 0], [0.24, -6], [0.6, -4]]),      # out of the way before miso comes forward
         HOLD("miso", 0.36, ease=0.34, front=False, right=["pipo", 0.80, -0.25, -0.55]),
         # the hand the camera sees on miso is tavi's LEFT one: the right arm is too short across the own chest and looked
         # like folded hands under the muzzle. No twist towards miso: it takes the left shoulder away
         HOLD("tavi", 0.06, ease=0.32, front=False, left=["tavi", -0.50, 1.15, -0.75]), HOLD("tavi", 0.36, ease=0.36, front=False, left=["miso", 0.62, 0.32, -0.42]), HOLD("tavi", 0.22, ease=0.45, front=True, right=["tavi", 0.60, 0.95, -0.80]),
         # the near wing is before the chest before miso's hand comes to pipo's side behind it, and stays there; both
         # wings lie ON the belly (y 0.8: with less the elbows sink in)
         HOLD("pipo", 0.04, ease=0.26, right=["pipo", 0.80, 0.80, -0.40]), HOLD("pipo", 0.4, ease=0.34, left=["pipo", -0.42, 0.86, -0.45])]
do19 += [F(w, "blushing", 0.50 + 0.05 * k) for k, w in enumerate(ALL)] + [F(w, "happy", 1.34) for w in ALL]
do19 += [CURVE("tavi", 1.25, torso_roll=[[0, 0], [0.35, 2]]), CURVE("pipo", 1.25, torso_roll=[[0, 0], [0.35, -5]])]
do19 += [LOOK(w, head(R, C19, 14, 4.6), 0) for w in ALL] + [LOOK(w, "camera", 1.36) for w in ALL] + [{"who": w, "do": "eyes_open", "at": 1.36, "until": LEN[19] + 1} for w in ALL]
B(19, {w: [*R, YR] for w in RIDE}, do19,
  [sh(pt(loc(R, YR, 0, 1.2)), "셋이 꼭 붙어 안음 · 앞 옆에서 · 천천히 줌인", cam="zoom_in", size=0.355, to_size=0.365, az=C19, el=12, side=0.02, face_y=0.41)],
  [sled(19, lambda t: slide(S_REST, YR)), BANK], mouths=[],
  feel="같이 타니까 더 좋아", act_ko="미소가 피포를, 타비가 미소를 뒤에서 꼭 안는다. 피포가 미소의 손 위에 손을 얹는다. 셋이 눈을 감고 웃다가 우리를 본다")

plan = {"cast": {w: w for w in ALL}, "heights": True, "acting": True, "motion": "smooth", "look": "toon3d",
        "title": "One Sled, Three Friends", "arm_table": True, "beats": beats}
# Snow dressing by the props maker (2026-12-25): world-space props of proplib, at the origin; the set stays as it is.
#   s14_snow      no longer used (S14 looks down the hill since the first colour review)
#   s14_peaks     far snow peaks: beat 12 (S15)
#   s15_track_cap the sled track carried over the hilltop: beats 11 to 13
for _bi, _add in ((11, [dict(prop="s15_track_cap", name="s15_cap")]),
                  
                  (12, [dict(prop="s14_peaks", name="s14_peaks"),
                        dict(prop="s15_track_cap", name="s15_cap")]),
                  (13, [dict(prop="s15_track_cap", name="s15_cap")])):
    _names = {"s14_snow", "s14_peaks", "s15_cap"}
    plan["beats"][_bi]["props"] = [q for q in plan["beats"][_bi].get("props", []) if q.get("name") not in _names] + [
        dict(q, pos=[0.0, 0.0, 0.0], yaw=0.0) for q in _add]
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("beats", len(beats), "shots", N[0])
