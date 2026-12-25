"""Film 3 "Stop, Cookie, Stop!": writes bounce/clips/giant_cookie/plan.json.   python3 studio/reviews/giant_cookie/mkplan.py

The hill (core/hillmap.py) falls toward -x, the camera stands on the +y side: the cookie goes from LEFT to RIGHT in
every shot (az between -90 and 90). u(az) = (-sin az, cos az) is where the camera stands; az 0 = straight from the side,
az 90 = from down the hill (faces of the runners), az -90 = from up the hill (their backs).
Heights are never written here: "ground": "hill" reads them (moves/hillplay.py), the cookie from hillmap.wheel_pos.
"""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(W, "bounce", "core"))
import hillmap as H  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "giant_cookie")
FPS = 24
TM = json.load(open(os.path.join(CLIP, "timings.json")))
L = ['Rumble! A giant cookie rolls down the hill!',
     '"My cookie!" cries Tori. "Stop, cookie, stop!"',
     'Tori runs. Run, run, run!',
     'Whoosh! The cookie zooms past Somi.',
     '"I\'ll help!" says Somi. "Stop, cookie, stop!"',
     'Two friends run. Run, run, run!',
     'Bonk! The cookie bumps Nubi\'s ball.',
     '"I\'ll help!" says Nubi. "Stop, cookie, stop!"',
     'Three friends run. Run, run, run!',
     'Uh-oh! Mellow is resting down the hill!',
     '"Look out, Mellow!" they all shout.',
     'Mellow looks up. "Mmm! What smells so good?"',
     'Mellow opens up very, very wide...',
     'CHOMP! The giant cookie stops!',
     'Everyone stares. Mellow chews. "Yummy!"',
     '"Can we have some too?" asks Nubi.',
     '"Yes! It\'s for all of us!" says Tori.',
     'Munch, munch, munch! Four very big smiles!',
     '"Next time, a square cookie!" laughs Tori.']
assert " ".join(L).split() == open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split(), "script words"
NB = len(L)
W0, _k = [], 0
for l_ in L:
    W0.append(_k)
    _k += len(l_.split())


def T(i):
    return TM["times"][W0[i]][0] if i else 0.0


def wt(i, k):
    """Time of word k in beat i, from the beat's start."""
    return round(TM["times"][W0[i] + k][0] - T(i), 3)


def we(i, k):
    """End of word k in beat i."""
    return round(TM["times"][W0[i] + k][1] - T(i), 3)


LEN = [(T(i + 1) if i < NB - 1 else TM["duration"]) - T(i) for i in range(NB)]
ALL = ("tori", "somi", "nubi", "mellow")
R = 3.3                                            # the cookie

# ------------------------------------------------------------------ small helpers


def u(az):
    return (-math.sin(math.radians(az)), math.cos(math.radians(az)))


def off(p, az, d):
    """d studs from p toward the camera side az."""
    v = u(az)
    return [round(p[0] + v[0] * d, 3), round(p[1] + v[1] * d, 3)]


def track(keys):
    """Smooth no-overshoot curve through [(t, v)]; starts and ends moving."""
    ts, vs = [k[0] for k in keys], [k[1] for k in keys]
    n, m = len(ts), []
    dl = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
    m = [dl[0]] + [0.0 if dl[i - 1] * dl[i] <= 0 else 2 * dl[i - 1] * dl[i] / (dl[i - 1] + dl[i]) for i in range(1, n - 1)] + [dl[-1]]

    def fn(t):
        if t <= ts[0]:
            return vs[0] + m[0] * (t - ts[0])
        if t >= ts[-1]:
            return vs[-1] + m[-1] * (t - ts[-1])
        i = max(k for k in range(n) if ts[k] <= t)
        h = ts[i + 1] - ts[i]
        q = (t - ts[i]) / h
        q2, q3 = q * q, q * q * q
        return ((2 * q3 - 3 * q2 + 1) * vs[i] + (q3 - 2 * q2 + q) * h * m[i] + (3 * q2 - 2 * q3) * vs[i + 1] + (q3 - q2) * h * m[i + 1])
    return fn


_SP = sorted((H.line_xy("slope", q / 200.0)[:2] for q in range(201)), key=lambda p: p[0])


def lane(x):
    """y of the cookie's way at x: the middle of the slope, then straight on over the flat foot."""
    if x <= _SP[0][0]:
        return _SP[0][1]
    for a, b in zip(_SP, _SP[1:]):
        if x <= b[0]:
            return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return _SP[-1][1]


def cookie(i, xy, prop="giant_cookie", yaw=180.0, lift=None, t1=None, **k):
    """The cookie of beat i: xy(t) -> x (on the lane) or (x, y); one key per frame, the rim on the ground; lift(t) = hop."""
    path = []
    n = int(round((t1 or LEN[i]) * FPS)) + 2
    for q in range(n + 1):
        t = q / FPS
        p = xy(t)
        x, y = p if isinstance(p, tuple) else (p, lane(p))
        px, py, pz = H.wheel_pos(x, y, R)
        path.append([round(t, 5), round(px, 4), round(py, 4), yaw, round(pz + (lift(t) if lift else 0.0), 4)])
    d = {"prop": prop, "name": "cookie", "pos": [path[0][1], path[0][2], path[0][4]], "yaw": yaw, "path": path, "roll": "slope"}
    d.update(k)
    return d


def ball(path, **k):
    """Nubi's ball: [(t, x, y, height over the grass)]."""
    p = [[round(t, 4), round(x, 4), round(y, 4), 0.0, round(H.ground_z(x, y) + z, 4)] for t, x, y, z in path]
    return dict({"prop": "soccer_ball", "name": "ball", "pos": [p[0][1], p[0][2], p[0][4]], "path": p, "roll": True}, **k)


N = [0]
FX = {}                                            # beat -> what flies up there (the list for the report)


def sh(on, ko, why, at=0, **k):
    N[0] += 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": why,
         "pass_by": True, "ok": ["EDGE", "BLOCK", "TINY", "BACK"]}
    if isinstance(on, dict):
        d["face_y"] = 0.5                          # a point sits in the middle of the picture
    d.update(k)
    return d


def pt(x, y=None, z=0.0):
    return {"x": round(x, 2), "y": round(lane(x) if y is None else y, 2), "z": round(z - 4.5, 2)}      # z = height over the grass of the picture's middle (4.5: the engine's stand-in head)


HI = lambda studs: round(5.65 / studs, 4)          # shot size on a point: this many studs from top to bottom
F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
LOOK = lambda who, tg, at=0, **k: dict({"who": who, "do": "look_at", "target": tg, "at": at}, **k)
POSE = lambda who, pose, at=0, **k: dict({"who": who, "do": "pose", "pose": pose, "at": at, "keep": True, "dur": 0.22}, **k)
CURVE = lambda who, at=0, **ch: {"who": who, "do": "curve", "at": at, "ch": {k.replace("_", "."): v for k, v in ch.items()}}
OPEN = lambda who, i, at=0: {"who": who, "do": "eyes_open", "at": at, "until": LEN[i] + 1}
RUN = lambda who, to, at=0, speed=5.8, **k: dict({"who": who, "do": "run", "to": to, "at": at, "speed": speed, "from": "moving", "through": True}, **k)
SAY = {}                                           # beat -> [who, face, from, to, why]: every open mouth


def talk(i, who, t0, t1, why, face="talk", rest="happy"):
    SAY.setdefault(i, []).append([who, face, round(t0, 3), round(t1, 3), why])
    return [F(who, face, round(t0, 3)), F(who, rest, round(t1, 3))]


def puff(i, who, at, x, y, n=4, spread=1.0, size=0.24, dur=0.42, what=None):
    if what:
        FX.setdefault(i, []).append(what)
    return {"who": who, "do": "puff", "at": round(at, 3), "pos": [round(x, 2), round(y, 2), 0.03], "n": int(round(n * 1.6)), "spread": spread, "size": round(size * 1.7, 3), "dur": dur}


def wake(i, who, fn, t0, t1, every=0.125, n=3, size=0.26, what="grass bits thrown up behind the rolling rim, both sides, 0.35 s each"):
    """Grass flies where the rim has just rolled."""
    out, t, k = [], t0, 0
    FX.setdefault(i, []).append(what)
    while t < t1:
        p = fn(t)
        x, y = p if isinstance(p, tuple) else (p, lane(p))
        out.append(puff(i, who, t, x + 0.5, y + (0.55, -0.55)[k % 2], n=n, spread=1.1, size=size, dur=0.36))
        t, k = t + every, k + 1
    return out


beats = []


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_hill", "life": [0, 0], "ground": "hill", "place": place, "do": do, "shots": shots,
         "props": list(props), "still_ok": True, "mouths": SAY.get(i, []), "effects_ko": FX.get(i, [])}
    if "cookie" in L[i].lower() and not any("cookie" in p["prop"] for p in props):
        b["not_shown"] = {"cookie": "they shout after it: it rolls on ahead, past the camera (seen in the line before and the line after)"}
    b.update(kw)
    for d in do:
        if d["do"] == "look_at" and "until" not in d:
            d["until"] = round(LEN[i] + 1.0, 2)
    beats.append(b)


# ------------------------------------------------------------------ who runs where: three rhythms, three lanes
LANE = dict(tori=1.7, somi=-2.9, nubi=6.0)          # from the cookie's lane; near the camera = +
SPEED = dict(tori=6.0, somi=5.9, nubi=5.9)
RY = 90.0                                          # they face down the hill

REST = (-6.0, -4.5)                                # Mellow under the big tree
MS = 72.0                                          # ... sitting half turned to us
HD = 17.0                                          # the last metres of the cookie's way turn this much toward him
DIR = (-math.cos(math.radians(HD)), -math.sin(math.radians(HD)))
MY = -90.0 + HD                                    # Mellow stands facing the cookie
GAP = 4.0                                         # Mellow's middle to the cookie's middle when he bites
STOP = (REST[0] - DIR[0] * GAP, REST[1] - DIR[1] * GAP)
SIDE = HD                                          # camera az straight from the side of that last way

# ---- 0 Rumble! A giant cookie rolls down the hill!     Hook: the cookie fills the picture in the first second.
c0 = track([(0.0, 86.0), (0.4, 82.4), (0.9, 76.6), (1.3, 70.0), (2.3, 49.0)])
rumble = lambda t: 0.10 * abs(math.sin(9.5 * t)) * (1 if t < 1.2 else 0)
B(0, dict(tori=[93.6, -2.0, 72]),
  [F("tori", "wide"), LOOK("tori", "prop:cookie", 0), OPEN("tori", 0),
   POSE("tori", {"arms.swing": [38, 38], "arms.raise": [22, 22], "arms.elbow": [40, 40]}, 0.0),
   CURVE("tori", 0, torso_pitch=[[0, -5], [0.4, 4], [1.2, 8]])] + wake(0, "tori", c0, 0.02, 1.9, every=0.11, n=4, size=0.34),
  [sh(pt(80.0, z=3.0), "낮은 앞 옆 · 왕쿠키가 비탈을 굴러와 화면을 꽉 채우고 지나간다", "첫 1초에 가장 큰 그림", az=60, el=3, size=HI(11.5), cam="zoom_out", to_size=HI(12.5), over=1.2),
   sh(pt(61.0, z=4.2), "위에서 뒤따라 · 긴 언덕을 굴러 내려가는 쿠키", "down the hill: 갈 길이 얼마나 긴지", at=wt(0, 4) - 0.02, az=-62, el=13, size=HI(21))],
  [cookie(0, c0, lift=rumble)],
  feel="우르르!", act_ko="왕쿠키가 언덕 꼭대기에서 굴러와 화면을 가득 채우고 지나간다. 뒤에서 토리가 놀라 손을 뻗는다")

# ---- 1 "My cookie!" cries Tori. "Stop, cookie, stop!"
t_go = wt(1, 4) - 0.12
B(1, dict(tori=[91.0, lane(91) + LANE["tori"], 62]),
  talk(1, "tori", 0.0, we(1, 1), "외친다: My cookie!") + talk(1, "tori", wt(1, 4), we(1, 6), "외친다: Stop, cookie, stop!", rest="determined") +
  [POSE("tori", {"arms.swing": [30, 30], "arms.raise": [16, 16], "arms.elbow": [36, 36]}, 0.0),
   POSE("tori", {"rarm.swing": 66, "rarm.raise": 20, "rarm.elbow": 12, "larm.swing": 40, "larm.raise": 14, "larm.elbow": 50}, 0.12),
   POSE("tori", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t_go - 0.1),
   CURVE("tori", 0, torso_pitch=[[0, 0], [0.14, 9], [0.5, 4], [0.62, 10], [1.0, 4], [1.6, 0]], root_squash=[[0, 0.07], [0.12, -0.04], [0.26, 0], [0.5, 0.06], [0.64, -0.03], [0.8, 0]]),
   LOOK("tori", [70, 5, 4.5], 0), OPEN("tori", 1),
   {"who": "tori", "do": "run", "to": [80, lane(80) + LANE["tori"]], "at": t_go, "speed": 6.0, "through": True},
   puff(1, "tori", t_go + 0.16, 91.2, lane(91) + LANE["tori"], n=6, spread=1.2, size=0.3, what="grass bits at the first push of Tori's feet, 0.4 s")],
  [sh("tori", "토리 앞 옆 가까이 · 천천히 다가감", "처음 말하는 친구의 얼굴", az=46, el=4, size=0.50, to_size=0.56, cam="zoom_in", side=-0.04),
   sh("tori", "토리 앞에서 물러나며 따라감 · 달리기 시작", "말하면서 바로 뛰기 시작한다", at=t_go - 0.06, az=64, el=6, size=0.34, follow="up", cam="track_front")],
  feel="내 쿠키!", act_ko="토리가 손을 뻗어 외치고, 바로 언덕 아래로 뛰기 시작한다")

# ---- 2 Tori runs. Run, run, run!      side view (plan: line 3 from the side)
c2 = track([(0.0, 72.6), (0.9, 66.0), (2.0, 58.6)])
B(2, dict(tori=[81.0, lane(81) + LANE["tori"], RY]),
  [RUN("tori", [60, lane(60) + LANE["tori"]]), F("tori", "determined"), LOOK("tori", "prop:cookie", 0), OPEN("tori", 2)] + wake(2, "tori", c2, 0.05, 1.8, every=0.16),
  [sh("tori", "바로 옆에서 나란히 · 앞에는 멀어지는 쿠키", "토리는 왼쪽, 쿠키는 오른쪽: 못 따라잡는다", az=10, el=5, size=0.205, to_size=0.185, cam="zoom_out", follow="up", side=-0.33, face_y=0.50)],
  [cookie(2, c2)], feel="기다려!", act_ko="토리가 달리고, 쿠키는 더 빨리 굴러 앞으로 멀어진다")

# ---- 3 Whoosh! The cookie zooms past Somi.
c3 = track([(0.0, 75.0), (0.6, 66.0), (1.06, 57.4), (1.6, 45.5), (2.1, 34.0)])
SX = 57.0
sy = lane(SX) + 5.0
B(3, dict(somi=[SX, sy, 34]),
  [F("somi", "happy"), LOOK("somi", "prop:cookie", 0.12, until=1.62), OPEN("somi", 3, 0.3), F("somi", "wide", 0.34), F("somi", "surprise", 0.84), F("somi", "wide", 1.26),
   POSE("somi", {"arms.swing": [34, 34], "arms.raise": [20, 20], "arms.elbow": [70, 70]}, 0.72), POSE("somi", {"arms.swing": [8, 8], "arms.raise": [14, 14], "arms.elbow": [20, 20]}, 1.5),
   CURVE("somi", 0.72, torso_pitch=[[0, 0], [0.22, -8], [0.55, -6], [0.95, 3]], torso_roll=[[0, 0], [0.25, 4], [0.5, -5], [0.9, 0]], root_squash=[[0, 0], [0.12, 0.08], [0.3, -0.04], [0.5, 0]]),
   {"who": "somi", "do": "turn", "yaw": 60, "at": 1.14, "dur": 0.4},
   puff(3, "somi", 1.04, SX + 0.6, lane(SX), n=9, spread=2.2, size=0.42, dur=0.5, what="a wave of grass bits as the cookie passes Somi (low, behind her), 0.5 s")] + wake(3, "somi", c3, 0.05, 1.9, every=0.1, n=4, size=0.32),
  [sh(pt(SX + 0.6, sy - 2.0, 3.4), "소미 앞에서 · 쿠키가 왼쪽 위에서 와서 등 뒤로 쌩", "zooms past: 커졌다가 휙 사라진다", az=27, el=4, size=HI(13.0), side=0.05)],
  [cookie(3, c3)], feel="쌩!", act_ko="쿠키가 소미 등 뒤로 쌩 지나간다. 소미의 몸이 바람에 휘청하고 고개가 왼쪽에서 오른쪽으로 따라간다")
SAY.setdefault(3, []).append(["somi", "surprise", 0.84, 1.26, "헉: 쿠키가 지나가는 순간"])
beats[-1]["mouths"] = SAY[3]

# ---- 4 "I'll help!" says Somi. "Stop, cookie, stop!"
t4 = wt(4, 4) - 0.10
xt = 59.0 + 6.0 * t4 + 3.6                          # Tori comes from behind and is 5 behind when Somi starts
B(4, dict(somi=[SX, sy, 64], tori=[xt, lane(xt) + LANE["tori"] - 3.0, RY]),
  talk(4, "somi", 0.0, we(4, 1), "말한다: I'll help!") + talk(4, "somi", wt(4, 4), we(4, 6), "외친다: Stop, cookie, stop!", rest="determined") +
  talk(4, "tori", wt(4, 4) + 0.04, we(4, 6), "같이 외친다", rest="determined") +
  [F("tori", "determined", 0), POSE("somi", {"rarm.swing": 62, "rarm.raise": 34, "rarm.elbow": 62, "larm.raise": 12}, 0.0),
   POSE("somi", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t4 - 0.25), LOOK("somi", "camera", 0, until=0.6), LOOK("somi", [30, 6, 3], 0.7), OPEN("somi", 4),
   CURVE("somi", 0, root_squash=[[0, 0.08], [0.13, -0.05], [0.28, 0.0]], torso_pitch=[[0, 6], [0.16, -4], [0.45, 0]]),
   {"who": "somi", "do": "run", "to": [40, lane(40) + 4.0], "at": t4 + 0.08, "speed": SPEED["somi"], "through": True}, RUN("tori", [40, lane(40) - 1.4]),
   puff(4, "somi", t4 + 0.16, SX, sy, n=6, spread=1.2, size=0.3, what="grass bits at Somi's first push, 0.4 s")],
  [sh("somi", "소미 앞 옆 가까이 · 주먹 쥔 손", "돕겠다는 얼굴", az=36, el=4, size=0.50, to_size=0.54, cam="zoom_in"),
   sh("somi", "앞에서 물러나며 · 소미가 뛰고 뒤에서 토리가 따라붙는다", "둘이 되는 순간", at=t4 - 0.05, az=66, el=7, size=0.32, follow="up", cam="track_front", side=-0.10)],
  feel="나도 도울게!", act_ko="소미가 주먹을 쥐고 말한 뒤 뛰어나가고, 토리가 바로 뒤에 온다")

# ---- 5 Two friends run. Run, run, run!    front, backing away; then ahead to Nubi and his ball (the cookie is coming)
BX = 36.0                                          # the ball lies here, in the cookie's way
BY = lane(BX)
HIT = 0.05                                          # Bonk: this long after beat 6 starts
TOUCH = 2.93                                        # middle of the cookie to middle of the ball, on the ground, when they touch
c6 = track([(-0.8, BX + TOUCH + 11.0), (HIT, BX + TOUCH), (0.35, BX + TOUCH - 3.0), (0.8, BX - 6.5), (1.4, BX - 18.0), (2.0, BX - 30)])
t5 = round(wt(5, 5) - 0.14, 3)
S6 = dict(az=14, el=5, size=HI(17.0), side=0.0)
NX, NY = BX - 3.6, BY + 2.7
B(5, dict(somi=[56.0, lane(56) + 3.6, RY], tori=[59.4, lane(59) - 1.0, RY], nubi=[NX, NY, 34]),
  [RUN("somi", [30, lane(30) + 3.6], speed=5.9), RUN("tori", [30, lane(30) - 1.0], speed=5.8), F("somi", "determined"), F("tori", "determined"), F("nubi", "happy"),
   LOOK("somi", [30, 2, 4], 0), LOOK("tori", [30, 2, 4], 0), LOOK("nubi", "prop:ball", 0), OPEN("somi", 5), OPEN("tori", 5)] + wake(5, "nubi", lambda t: c6(t - LEN[5]), t5, LEN[5], every=0.12),
  [sh("somi", "앞에서 물러나며 · 달려오는 두 얼굴", "앞 줄(옆모습)과 다르게 얼굴을 본다", az=74, el=6, size=0.33, to_size=0.35, cam="track_front", follow="up", side=-0.10),
   sh(pt(BX - 1.0, BY + 1.2, 3.4), "아래쪽 누비와 공 · 왼쪽에서 쿠키가 온다", "부딪히기 전에 공을 먼저 보여준다", at=t5, **S6)],
  [cookie(5, lambda t: c6(t - LEN[5]), show=t5), ball([(0, BX, BY, 0), (LEN[5] + 0.2, BX, BY, 0)])],
  feel="같이 달려!", act_ko="두 친구가 저마다의 걸음으로 달려온다. 아래에서는 누비가 공 옆에 서 있다")

# ---- 6 Bonk! The cookie bumps Nubi's ball.
FL1, FL2, FL3 = 1.02, 0.46, 0.30                     # the ball's flights: up high, a bounce, a small bounce
bp, x_ = [(0.0, BX, BY, 0.0), (HIT, BX, BY, 0.0)], BX
for t0, d_, h_, dx in ((HIT, FL1, 5.6, -0.6), (HIT + FL1, FL2, 1.5, 0.3), (HIT + FL1 + FL2, FL3, 0.5, 0.2)):
    for q in range(1, 13):
        v = q / 12.0
        bp.append((t0 + d_ * v, x_ + dx * v, BY + 1.6 * min(1.0, (t0 + d_ * v - HIT) / 0.22), 4 * h_ * v * (1 - v)))
    x_ += dx
hop6 = lambda t: 0.55 * 4 * max(0.0, min(1.0, (t - HIT) / 0.36)) * (1 - max(0.0, min(1.0, (t - HIT) / 0.36))) + \
    0.16 * 4 * max(0.0, min(1.0, (t - HIT - 0.36) / 0.22)) * (1 - max(0.0, min(1.0, (t - HIT - 0.36) / 0.22)))
SAY[6] = [["nubi", "surprise", 0.08, 0.62, "헉: 공이 튀어 오른다"]]
B(6, dict(nubi=[NX, NY, 34]),
  [F("nubi", "wide"), F("nubi", "surprise", 0.08), F("nubi", "wide", 0.62), OPEN("nubi", 6), LOOK("nubi", "prop:ball", 0.06),
   POSE("nubi", {"arms.swing": [30, 30], "arms.raise": [22, 22], "arms.elbow": [66, 66]}, 0.1), POSE("nubi", {"arms.swing": [44, 44], "arms.raise": [10, 10], "arms.elbow": [40, 40]}, 0.8),
   CURVE("nubi", 0.06, torso_pitch=[[0, 0], [0.18, -7], [0.7, -5], [1.1, 2]], root_squash=[[0, 0], [0.1, 0.09], [0.26, -0.05], [0.44, 0]]),
   {"who": "nubi", "do": "turn", "yaw": 56, "at": 0.95, "dur": 0.45},
   puff(6, "nubi", HIT, BX + 0.2, BY, n=9, spread=1.7, size=0.36, dur=0.5, what="Bonk: grass bits round the touching point, the ball flies up 5.6 and bounces twice, the cookie hops 0.5"),
   puff(6, "nubi", HIT + 0.36, c6(HIT + 0.36), lane(c6(HIT + 0.36)), n=6, spread=1.4, size=0.3, what="grass bits where the cookie comes down again, 0.4 s"),
   puff(6, "nubi", HIT + FL1, BX - 0.6, BY + 1.6, n=5, spread=0.9, size=0.24, what="small grass bits at the ball's first bounce, 0.4 s")] + wake(6, "nubi", c6, 0.5, 1.3),
  [sh(pt(BX - 1.0, BY + 1.2, 3.4), "같은 자리 · 콩! 공이 높이 튀고 쿠키도 통", "부딪힘은 컷 없이 이어서 본다", to_size=HI(18.0), cam="zoom_out", over=0.9, **S6)],
  [cookie(6, c6, lift=hop6), ball(bp)], feel="콩!", act_ko="쿠키가 공을 콩 치고 살짝 튀어 오른다. 공은 높이 떴다가 두 번 튀고, 누비의 고개가 공을 따라간다")

# ---- 7 "I'll help!" says Nubi. "Stop, cookie, stop!"
t7 = wt(7, 4) - 0.10
xs, xt = NX + 6.0 * t7 + 4.6, NX + 6.0 * t7 + 9.6
B(7, dict(nubi=[NX, NY, 62], somi=[xs, lane(xs) - 1.4, RY], tori=[xt, lane(xt) + 3.6, RY]),
  talk(7, "nubi", 0.0, we(7, 1), "말한다: I'll help!") + talk(7, "nubi", wt(7, 4), we(7, 6), "외친다: Stop, cookie, stop!", rest="determined") +
  talk(7, "somi", wt(7, 4) + 0.05, we(7, 6), "같이 외친다", rest="determined") + talk(7, "tori", wt(7, 4) + 0.03, we(7, 6), "같이 외친다", rest="determined") +
  [F("somi", "determined", 0), F("tori", "determined", 0), POSE("nubi", {"larm.swing": 60, "larm.raise": 30, "larm.elbow": 60, "rarm.raise": 12}, 0.0),
   POSE("nubi", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t7 - 0.25), LOOK("nubi", "camera", 0, until=0.7), LOOK("nubi", [10, 4, 3], 0.8), OPEN("nubi", 7),
   {"who": "nubi", "do": "hop", "at": 0.06, "hop_face": "talk"},
   {"who": "nubi", "do": "run", "to": [14, lane(14) + 4.6], "at": t7, "speed": SPEED["nubi"], "through": True},
   RUN("somi", [14, lane(14) - 1.4], speed=5.9), RUN("tori", [14, lane(14) + 2.0], speed=5.8),
   puff(7, "nubi", t7 + 0.16, NX, NY, n=6, spread=1.2, size=0.3, what="grass bits at Nubi's landing and first push, 0.4 s")],
  [sh("nubi", "누비 앞 옆 가까이 · 폴짝", "돕겠다는 얼굴", az=22, el=4, size=0.46, to_size=0.50, cam="zoom_in", face_y=0.42),
   sh("nubi", "낮은 앞에서 물러나며 · 누비가 앞, 뒤에서 둘이 따라온다", "셋이 되는 순간", at=t7 - 0.05, az=68, el=3, size=0.29, follow="up", cam="track_front", side=-0.05)],
  feel="나도!", act_ko="누비가 폴짝 뛰며 말하고 달려나간다. 소미와 토리가 뒤에서 온다")

# ---- 8 Three friends run. Run, run, run!    SCENIC WIDE 1 (plan: far, from the side, the hill across the picture)
c8 = track([(0.0, 31.0), (1.0, 25.0), (2.3, 18.0)])
WIDE1 = dict(az=70, el=10, fov=40, size=HI(42.0), to_size=HI(40.0), cam="zoom_in", side=0.0)
B(8, dict(nubi=[38.5, lane(36) + 3.4, RY], somi=[42.5, lane(42) - 4.6, RY], tori=[47.9, lane(47) + 0.2, RY], mellow=[*REST, MS]),
  [RUN("nubi", [10, lane(10) + 3.4], speed=5.9), RUN("somi", [10, lane(10) - 4.6], speed=5.9), RUN("tori", [10, lane(10) + 0.2], speed=5.7)] +
  [F(w, "determined") for w in ("nubi", "somi", "tori")] + [F("mellow", "sleep"), {"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}] + wake(8, "nubi", c8, 0.05, 2.0, every=0.16, n=4, size=0.4),
  [sh(pt(*w.pop("p")), "시험", "시험", at=0.12 * k, **w) for k, w in enumerate(json.loads(os.environ["WIDE"]))] if "WIDE" in os.environ else
  [sh(pt(10.0, -2.6, 4.6), "멀리 · 긴 언덕이 비스듬히, 쿠키와 셋, 아래 나무 밑에 멜로우", "셋이 한눈에. 아이가 멜로우를 먼저 발견한다", **WIDE1)],
  [cookie(8, c8)], feel="넓은 언덕", act_ko="쿠키가 앞서 구르고 셋이 띄엄띄엄 달린다. 언덕 아래 나무 밑에서 멜로우가 쉰다")

# ---- 9 Uh-oh! Mellow is resting down the hill!
c9 = track([(0.0, 25.5), (1.1, 20.5), (2.4, 14.5)])
B(9, dict(mellow=[*REST, MS], nubi=[34.5, lane(35) + 2.6, RY], somi=[38.0, lane(38) - 3.6, RY], tori=[42.5, lane(57) + 0.6, RY]),
  [RUN("nubi", [10, lane(10) + 2.6], speed=5.9), RUN("somi", [10, lane(10) - 3.6], speed=5.9), RUN("tori", [10, lane(10) + 0.6])] + [F(w, "determined") for w in ("nubi", "somi", "tori")] + [{"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}, F("mellow", "sleep"),
   POSE("mellow", {"arms.swing": [34, 34], "arms.raise": [4, 4], "arms.elbow": [48, 48]}, 0.0),
   CURVE("mellow", 0, torso_pitch=[[0, 0], [0.9, -3], [1.9, 0]], head_tilt=[[0, 5], [1.1, 9], [2.2, 5]], head_nod=[[0, 2], [1.0, 6], [2.0, 2]])] + wake(9, "mellow", c9, 0.05, 2.1, every=0.16, n=4, size=0.36),
  [sh(pt(REST[0] + 1.0, REST[1] + 2.3, 3.8), "멜로우는 오른쪽 앞에 눈 감고 쉬고, 왼쪽 뒤 언덕에서 쿠키가 온다", "아이는 알고 멜로우는 모른다", az=86, el=5, size=HI(15.5), to_size=HI(14.5), cam="zoom_in", side=0.0)],
  [cookie(9, c9)], feel="앗, 어떡해!", act_ko="멜로우가 나무 아래 앉아 눈을 감고 웃으며 쉰다. 뒤 언덕에서 쿠키가 점점 커진다")

# ---- 10 "Look out, Mellow!" they all shout.
t10 = we(10, 2)
do10 = []
for k, w in enumerate(("nubi", "somi", "tori")):
    do10 += talk(10, w, 0.03 * k, t10 + 0.05 * k, "함께 외친다: Look out, Mellow!", face="surprise", rest="wide") + [OPEN(w, 10), LOOK(w, [REST[0], REST[1], 3], 0)]
B(10, dict(nubi=[30.0, lane(30) + 4.6, RY], somi=[32.6, lane(33) - 2.6, RY], tori=[35.4, lane(37) + 0.9, RY]),
  do10 + [RUN("nubi", [8, 4.6]), RUN("somi", [8, -2.6], speed=5.9), RUN("tori", [8, 0.9]),
          POSE("nubi", {"larm.swing": 74, "larm.raise": 26, "larm.elbow": 14}, 0.02, dur=0.4), POSE("tori", {"rarm.swing": 70, "rarm.raise": 28, "rarm.elbow": 14}, 0.08, dur=0.4)],
  [sh("nubi", "낮은 앞에서 · 셋이 달려오며 외친다", "셋의 얼굴과 벌린 입", az=80, el=4, size=0.31, to_size=0.33, cam="track_front", follow="up", side=-0.25)],
  feel="조심해!", act_ko="셋이 달리면서 손을 뻗고 외친다")

# ---- 11 Mellow looks up. "Mmm! What smells so good?"
r11 = wt(11, 4) - 0.02
B(11, dict(mellow=[*REST, MS]),
  [{"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}, F("mellow", "sleep"), F("mellow", "wide", 0.26), F("mellow", "happy", 0.86)] +
  talk(11, "mellow", wt(11, 3), we(11, 3), "음~: Mmm!", face="happy_open") + talk(11, "mellow", wt(11, 4), we(11, 7), "묻는다: What smells so good?") +
  [POSE("mellow", {"arms.swing": [34, 34], "arms.raise": [4, 4], "arms.elbow": [48, 48]}, 0.0), LOOK("mellow", [-10, 14, 6.5], 0.3), {"who": "mellow", "do": "eyes_open", "at": 0.5, "until": 4},
   CURVE("mellow", 0.7, head_nod=[[0, 0], [0.14, -7], [0.26, -3], [0.4, -9], [0.55, -4], [0.8, 0]], root_squash=[[0, 0], [0.14, -0.03], [0.26, 0.0], [0.4, -0.04], [0.55, 0]]),
   POSE("mellow", {"arms.swing": [12, 12], "arms.raise": [10, 10], "arms.elbow": [20, 20]}, r11), {"who": "mellow", "do": "rise", "at": r11, "dur": 0.6},
   {"who": "mellow", "do": "turn", "yaw": 42, "at": r11 + 0.62, "dur": 0.4}],
  [sh(pt(REST[0], REST[1], 2.7), "멜로우 앞 옆 가까이 · 눈 뜨고 코를 킁킁, 일어선다", "냄새를 맡는 얼굴", az=58, el=4, size=HI(9.6), to_size=HI(10.4), cam="zoom_out", side=0.05)],
  feel="무슨 냄새지?", act_ko="멜로우가 눈을 뜨고 올려다본다. 킁킁, 코를 두 번 들고 천천히 일어선다")

# ---- 12 Mellow opens up very, very wide...      the cookie rolls one whole turn into the bite (its bite sits right)
TURN = 2 * math.pi * R
q12 = track([(0.0, TURN), (0.7, TURN - 8.6), (1.4, TURN - 15.8), (LEN[12] - 0.25, 2.25), (LEN[12], 0.0)])
way = lambda q: (STOP[0] - DIR[0] * q, STOP[1] - DIR[1] * q)
t12 = 1.30
S12 = dict(az=SIDE - 27, el=3, side=0.0)
MID = ((STOP[0] * 0.55 + REST[0] * 0.45), (STOP[1] * 0.55 + REST[1] * 0.45))
SAY[12] = [["mellow", "talk", wt(12, 1), wt(12, 3), "입을 벌리기 시작한다"], ["mellow", "joy_open", wt(12, 3), wt(12, 4), "더 크게"], ["mellow", "scream", wt(12, 4), LEN[12], "아주아주 크게 (이야기의 행동)"]]
B(12, dict(mellow=[*REST, MY + 38]),
  [F("mellow", "happy"), F("mellow", "talk", wt(12, 1)), F("mellow", "joy_open", wt(12, 3)), F("mellow", "scream", wt(12, 4)), OPEN("mellow", 12), LOOK("mellow", [STOP[0] + 6, STOP[1] + 2, 4.2], 0),
   POSE("mellow", {"arms.swing": [20, 20], "arms.raise": [16, 16], "arms.elbow": [30, 30]}, 0.0), POSE("mellow", {"arms.swing": [22, 22], "arms.raise": [44, 44], "arms.elbow": [30, 30]}, wt(12, 4) - 0.1),
   {"who": "mellow", "do": "turn", "yaw": MY + 8, "at": 0.86, "dur": 0.4},
   CURVE("mellow", 0.3, torso_pitch=[[0, 0], [0.5, -4], [1.1, -9], [1.5, -10], [1.71, 2]], head_nod=[[0, 0], [0.5, -5], [1.1, -11], [1.5, -11], [1.71, -4]], root_squash=[[0, 0], [0.6, -0.03], [1.2, -0.05], [1.5, 0.03], [1.71, 0.0]])] +
  wake(12, "mellow", lambda t: way(q12(t)), 1.0, LEN[12], every=0.14),
  [sh(pt(REST[0], REST[1], 3.1), "멜로우 얼굴 가까이 · 입이 커지고 커진다", "very, very wide: 입이 주인공", az=-46, el=1, size=HI(8.8), to_size=HI(7.6), cam="zoom_in"),
   sh(pt(MID[0], MID[1], 3.2), "바로 옆에서 · 왼쪽에서 쿠키가 굴러오고 오른쪽에 활짝 벌린 입", "만나기 직전: 앙! 까지 끊지 않는다", at=t12, size=HI(17.5), to_size=HI(16.6), cam="zoom_in", **S12)],
  [cookie(12, lambda t: way(q12(t)), yaw=180.0 + HD)], feel="더, 더 크게!", act_ko="멜로우가 입을 점점 크게 벌리고 두 팔을 벌려 기다린다. 쿠키가 천천히 굴러온다")

# ---- 13 CHOMP! The giant cookie stops!      the weight pushes him half a stud back, the cookie rocks and rests
push = track([(0.0, 0.0), (0.10, 0.34), (0.22, 0.52), (0.42, 0.40), (0.7, 0.22), (1.0, 0.28), (1.5, 0.26), (2.5, 0.26)])      # how far past the first touch
back = push
B(13, dict(mellow=[*REST, MY + 8]),
  [{"who": "mellow", "do": "flow_in", "dur": 0.2}, F("mellow", "joy_open"), F("mellow", "proud", 0.05), F("mellow", "happy", 0.62), OPEN("mellow", 13), LOOK("mellow", [STOP[0], STOP[1], 3.6], 0),
   POSE("mellow", {"arms.swing": [62, 62], "arms.raise": [18, 18], "arms.elbow": [16, 16]}, 0.05, dur=0.16),
   CURVE("mellow", 0, torso_pitch=[[0, 4], [0.08, 12], [0.22, 3], [0.42, -5], [0.7, 0], [1.0, 1]], head_nod=[[0, -4], [0.08, 3], [0.25, 0], [0.5, 2], [0.62, -2], [0.74, 3], [0.88, -2], [1.02, 2], [1.2, 0]],
         root_squash=[[0, 0], [0.09, 0.12], [0.26, -0.04], [0.45, 0.02], [0.6, 0]],
         root_x=[[0, 0], [0.22, DIR[0] * 0.68], [0.5, DIR[0] * 0.75], [1.5, DIR[0] * 0.75]], root_y=[[0, 0], [0.22, DIR[1] * 0.68], [0.5, DIR[1] * 0.75], [1.5, DIR[1] * 0.75]]),
   puff(13, "mellow", 0.04, REST[0] + DIR[0] * 0.5, REST[1] + DIR[1] * 0.5, n=8, spread=1.5, size=0.34, dur=0.5, what="CHOMP: grass bits at Mellow's braced heels (pushed back 0.5) and under the rim that stops"),
   puff(13, "mellow", 0.06, STOP[0], STOP[1], n=8, spread=1.6, size=0.34, dur=0.5)],
  [sh(pt(MID[0], MID[1], 3.2), "같은 옆모습 · 앙! 쿠키가 멈추고 멜로우가 살짝 밀린다", "행동의 답: 컷 없이", cam="zoom_out", size=HI(16.2), to_size=HI(17.0), over=0.3, **S12)],
  [cookie(13, lambda t: (STOP[0] + DIR[0] * push(t), STOP[1] + DIR[1] * push(t)), prop="giant_cookie_bitten", yaw=180.0 + HD)],
  feel="앙!", act_ko="멜로우가 크게 한입 문다. 무게에 반 발짝 밀리고, 쿠키는 조금 되돌아 흔들리다 선다. 한입 자국이 보인다")
FX[13].append("two or three small crumbs drop from the bite to the grass and stay (no storm)")
CR = []
for k, (dx, dy, t0, hh) in enumerate(((0.55, 0.5, 0.05, 2.7), (0.2, 0.9, 0.09, 2.5), (0.8, -0.6, 0.07, 2.9))):
    c = (REST[0] - DIR[0] * (1.5 + dx), REST[1] - DIR[1] * (1.5 + dx) + 0.55 * dy)
    g = H.ground_z(*c)
    keys = [[t0 + 0.38 * v / 8.0, c[0], c[1] + 0.5 * dy * v / 8.0, 40.0 * k + 25 * v, g + hh * (1 - (v / 8.0) ** 2), 30.0 * v] for v in range(9)]
    keys += [[t0 + 0.38 + 0.16 * v / 4.0, c[0] + 0.12 * v / 4, c[1] + 0.5 * dy + 0.1 * dy * v / 4.0, 40.0 * k + 200, g + 0.22 * 4 * (v / 4.0) * (1 - v / 4.0), 240 + 30.0 * v] for v in range(1, 5)]
    CR.append({"prop": "cookie", "name": "crumb%d" % k, "scale": 0.42, "pos": [c[0], c[1], g + hh], "path": [[round(q, 4) for q in kk] for kk in keys], "show": t0})
    c1 = keys[-1]
    CR[-1]["rest"] = [round(c1[1], 3), round(c1[2], 3), round(g, 3)]
beats[-1]["props"] += [{k: v for k, v in c.items() if k != "rest"} for c in CR]
CRUMBS = [{"prop": "cookie", "name": c["name"], "scale": 0.42, "pos": c["rest"], "yaw": 40 * k} for k, c in enumerate(CR)]

REST2 = (REST[0] + DIR[0] * 0.75, REST[1] + DIR[1] * 0.75)      # pushed back
STILL = (STOP[0] + DIR[0] * 0.26, STOP[1] + DIR[1] * 0.26)
BITTEN = {"prop": "giant_cookie_bitten", "name": "cookie", "pos": [*STILL, 0.0], "yaw": 180.0 + HD}

# ---- 14 Everyone stares. Mellow chews. "Yummy!"
t14 = wt(14, 2) - 0.08
ST = dict(somi=(8.8, -4.4), tori=(11.0, -0.5), nubi=(9.2, 3.4))       # where they stop: spread, 3/4 to the camera
chew = [[0, 0]] + [[0.16 * k, (4, -2)[k % 2]] for k in range(1, 8)] + [[1.4, 0]]
do14 = []
for k, (w, f_) in enumerate((("somi", 0.0), ("tori", 0.0), ("nubi", 0.0))):
    do14 += [F(w, "wide"), {"who": w, "do": "eyes_open", "at": 0, "until": t14 + 0.1}, LOOK(w, [REST[0] + 2, REST[1] + 1, 3.6], 0),
             {"who": w, "do": "run", "to": [round(ST[w][0], 2), round(ST[w][1], 2)], "at": 0, "speed": 4.6, "from": "moving"},
             puff(14, w, 0.42 + 0.06 * k, ST[w][0], ST[w][1], n=4, spread=0.9, size=0.24, what="grass bits at the braking feet of the three, 0.35 s" if not k else None),
             CURVE(w, 0.45 + 0.05 * k, torso_pitch=[[0, 0], [0.2, 7], [0.5, 5]])]
B(14, dict(mellow=[*REST2, MY], **{w: [p[0] + 2.2, p[1], RY] for k, (w, p) in enumerate(ST.items())}),
  do14 + [F("mellow", "proud"), CURVE("mellow", t14 - 0.1, head_nod=chew, head_tilt=[[0, 0], [0.5, 4], [1.0, -3], [1.5, 0]], root_squash=[[0, 0], [0.2, 0.02], [0.4, 0], [0.6, 0.02], [0.8, 0]]),
          {"who": "mellow", "do": "turn", "yaw": MY + 34, "at": 0.3, "dur": 0.4}, LOOK("mellow", "camera", t14 + 0.3), F("mellow", "blushing", t14 + 0.06), F("mellow", "happy", t14 + 0.62)] +
  talk(14, "mellow", wt(14, 4), we(14, 4) + 0.12, "외친다: Yummy!", face="joy_open", rest="happy") +
  [POSE("mellow", {"arms.swing": [30, 30], "arms.raise": [10, 10], "arms.elbow": [60, 60]}, t14 - 0.2), CURVE("mellow", wt(14, 4) - 0.1, root_squash=[[0, 0], [0.1, 0.07], [0.24, -0.05], [0.4, 0]], arms_raise=[[0, 0], [0.2, 16], [0.6, 8]])],
  [sh(pt(7.6, 0.0, 3.2), "셋의 앞모습 · 미끄러지듯 멈춰 빤히", "Everyone stares: 셋의 동그란 눈", az=66, el=4, size=HI(20.5), to_size=HI(19.5), cam="zoom_in"),
   sh(pt(REST2[0], REST2[1], 3.5), "멜로우 볼 가까이 · 오물오물", "chews: 볼이 주인공 (14줄 옆모습에서 바꿈)", at=t14, az=-22, el=2, size=HI(7.6), to_size=HI(6.8), cam="zoom_in", side=0.06)],
  [BITTEN] + CRUMBS, feel="…어?", act_ko="셋이 멈춰 서서 눈을 동그랗게 뜬다. 멜로우는 눈을 감고 오물거리다 '맛있다!'")

# ---- 15 "Can we have some too?" asks Nubi.       over Mellow's shoulder
NP = (-1.4, 0.0)
YN = math.degrees(math.atan2(-(REST2[0] - NP[0]), REST2[1] - NP[1]))
t_ = we(15, 4)
B(15, dict(mellow=[*REST2, MY + 62], nubi=[*NP, YN + 6], somi=[NP[0] + 6.0, NP[1] + 3.6, YN - 20]),
  talk(15, "nubi", 0.0, t_, "묻는다: Can we have some too?") +
  [F("mellow", "happy"), F("somi", "happy"), LOOK("nubi", "mellow", 0), LOOK("somi", "mellow", 0), LOOK("mellow", "nubi", 0), OPEN("nubi", 15),
   {"who": "nubi", "do": "hands_together", "at": 0.05}, CURVE("nubi", 0, head_tilt=[[0, 0], [0.4, 8], [1.4, 8], [1.8, 3]], torso_pitch=[[0, 0], [0.3, 5], [1.2, 3]]),
   CURVE("mellow", 1.05, head_nod=[[0, 0], [0.18, 8], [0.36, 0], [0.54, 6], [0.75, 0]])],
  [sh(pt(-3.0, -1.6, 3.0), "멜로우 어깨 너머 누비 · 천천히 다가감", "부탁하는 얼굴과 듣는 친구를 함께", az=104, el=7, size=HI(13.0), to_size=HI(12.0), cam="zoom_in")],
  [BITTEN] + CRUMBS, feel="나도 줄래?", act_ko="누비가 두 손을 모으고 고개를 갸웃하며 묻는다. 멜로우가 끄덕인다")

# ---- 16 "Yes! It's for all of us!" says Tori.
TP = (STILL[0] + 5.2, STILL[1] + 5.2)
B(16, dict(tori=[*TP, 34], somi=[TP[0] + 4.4, TP[1] + 2.7, 44]),
  talk(16, "tori", 0.0, we(16, 6), "말한다: Yes! It's for all of us!", rest="happy") +
  [F("somi", "happy"), LOOK("tori", "camera", 0, until=0.5), LOOK("tori", [REST2[0], REST2[1] + 4, 3.5], 0.6), LOOK("somi", "tori", 0), OPEN("tori", 16),
   POSE("tori", {"arms.swing": [36, 36], "arms.raise": [12, 12], "arms.elbow": [50, 50]}, 0.0), POSE("tori", {"arms.swing": [40, 40], "arms.raise": [58, 58], "arms.elbow": [18, 18]}, wt(16, 3) - 0.05),
   POSE("tori", {"arms.swing": [20, 20], "arms.raise": [16, 16], "arms.elbow": [40, 40]}, 1.62),
   {"who": "tori", "do": "hop", "at": 0.02, "hop_face": "talk"}, {"who": "somi", "do": "hop", "at": 1.12, "hop_face": "happy"},
   puff(16, "tori", 0.42, TP[0], TP[1], n=4, spread=0.8, size=0.22, what="tiny grass bits when Tori and Somi land from the happy hop, 0.35 s")] + [F("somi", "happy", 1.5)],
  [sh("tori", "토리 가까이 비스듬히 · 두 팔을 활짝", "쿠키 주인의 대답", az=58, el=5, size=0.47, to_size=0.44, cam="zoom_out", side=0.17, face_y=0.42)],
  [BITTEN] + CRUMBS, feel="다 같이!", act_ko="토리가 폴짝 뛰고 두 팔을 활짝 펴서 모두를 가리킨다. 소미도 뒤에서 폴짝")

# ---- 17 / 18 round the cookie: two behind it, two at its sides, all turned to us; the hill behind them
CA = 74.0
C18 = (-1.0, -2.0)
SPOT = dict(mellow=(150, 5.3, -10), tori=(-150, 5.3, 10), nubi=(-92, 5.4, 34), somi=(92, 5.4, -34))      # angle from the camera's side, distance, turn
SEAT = {w: [*off(C18, CA + a, d), CA + t] for w, (a, d, t) in SPOT.items()}
v_ = u(CA + 150)
LYING = {"prop": "giant_cookie_shared", "name": "cookie", "pos": [*C18, 0.0], "yaw": round(math.degrees(math.atan2(v_[1], v_[0])), 2)}
SIT = [{"who": w, "do": "sit", "on": "floor", "seated": True, "at": 0} for w in ALL]
HELD = [{"who": w, "do": "hold", "item": "giant_cookie_piece", "at": 0, "carried": True} for w in ALL]
do17 = list(SIT) + list(HELD) + [LOOK("mellow", "camera", 0)]
sm = wt(17, 3)
for k, w in enumerate(("mellow", "nubi", "tori", "somi")):
    SAY.setdefault(17, []).append([w, "talk", 0.0, sm, "냠냠: 한입씩 (먹는 동작)"])
    do17 += [F(w, "happy")]
    for n in range(3):
        t0 = wt(17, n) + 0.03 * k + 0.02
        do17 += [F(w, "talk", round(max(0.0, t0 - 0.10), 3)), F(w, "proud", round(t0 + 0.10, 3))]
    do17 += [CURVE(w, 0, rarm_swing=[[0, 18]] + sum([[[round(wt(17, n) + 0.03 * k + 0.03, 3), 44], [round(wt(17, n) + 0.03 * k + 0.19, 3), 26]] for n in range(3)], []) + [[sm, 6], [sm + 0.3, 0]],
                   head_nod=[[0, 2]] + sum([[[round(wt(17, n) + 0.03 * k + 0.03, 3), 7], [round(wt(17, n) + 0.03 * k + 0.19, 3), 0]] for n in range(3)], []) + [[sm + 0.2, -3]])]
    do17 += [F(w, "joy_open", round(sm + 0.10 * k, 3)), LOOK(w, "camera", sm - 0.1), OPEN(w, 17, sm - 0.1)]
    SAY[17].append([w, "joy_open", round(sm + 0.10 * k, 3), "end", "Four very big smiles"])
B(17, dict(SEAT), do17,
  [sh(pt(SEAT["mellow"][0], SEAT["mellow"][1], 3.0), "멜로우 미소에서 천천히 물러나 · 넷과 쿠키, 굴러온 언덕", "이야기가 처음 쉰다. 얼마나 멀리 왔는지", cam="zoom_out", az=CA - 24, to_az=CA, el=11, size=HI(11.0), to_size=HI(29.5), over=1.7, side=0.0, to_on=pt(C18[0] + 1.0, C18[1], 3.0))],
  [LYING], feel="냠냠냠", act_ko="넷이 쿠키 둘레에 앉아 조각을 한입씩 먹고, 하나씩 활짝 웃는다")
FX.setdefault(17, []).append("no crumbs in the air; a few crumbs lie by the cookie (part of the prop)")
beats[-1]["effects_ko"] = FX[17]

# ---- 18 "Next time, a square cookie!" laughs Tori.
la = wt(18, 5) - 0.05
do18 = list(SIT) + list(HELD) + talk(18, "tori", 0.0, we(18, 4), "말한다: Next time, a square cookie!", rest="happy")
for k, w in enumerate(("tori", "nubi", "somi", "mellow")):
    s_ = la + 0.05 * k
    SAY[18].append([w, "joy_open", round(s_, 3), "end", "토리의 농담에 웃는다"])
    do18 += [F(w, "joy_open", round(s_, 3)), {"who": w, "do": "laugh", "at": round(s_, 3), "until": LEN[18] + 0.4, "amp": 0.9}, OPEN(w, 18)]
    if w != "tori":
        do18 += [F(w, "happy"), LOOK(w, "tori", 0, until=la + 0.3), LOOK(w, "camera", la + 0.32)]
do18 += [LOOK("tori", "camera", 0), POSE("tori", {"larm.swing": 46, "larm.raise": 26, "larm.elbow": 40}, wt(18, 2)),
         CURVE("tori", wt(18, 3), larm_raise=[[0, 0], [0.16, 16], [0.32, 16], [0.48, -4], [0.64, 0]], larm_swing=[[0, 0], [0.16, 0], [0.32, -16], [0.48, -16], [0.64, 0]])]
ts = SEAT["tori"]
B(18, dict(SEAT), do18,
  [sh(pt(ts[0] - 0.4, ts[1], 2.9), "토리 앞모습에서 시작해 넷과 쿠키까지 살짝 물러난다", "농담하는 얼굴, 그리고 넷이 웃는 마지막 그림", cam="zoom_out", az=CA + 22, to_az=CA, el=8, size=HI(9.0), to_size=HI(31.5),
      to_on=pt(C18[0] + 1.0, C18[1], 3.0), lead_in=0.85, over=0.95)],
  [LYING], feel="다음엔 네모!", act_ko="토리가 손으로 네모를 그리며 말하고, 넷이 함께 웃는다")

plan = {"cast": {w: w for w in ALL}, "heights": True, "acting": True, "motion": "smooth", "kids_look": "toon3d", "look": "toon3d",
        "title": "Stop, Cookie, Stop!", "arm_table": True, "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
if "fx" in sys.argv:
    for i in range(NB):
        for q in FX.get(i, []):
            print("line %d (%.2f s): %s" % (i + 1, T(i), q))
print("beats", len(beats), "shots", N[0])
