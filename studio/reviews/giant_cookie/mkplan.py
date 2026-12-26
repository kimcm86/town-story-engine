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


SHOW = lambda t: round(math.ceil(t * FPS - 1e-6) / FPS + 0.002, 4)      # a prop comes with the first frame of the new shot (not one before)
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
SET = lambda who, at=0, **ch: {"who": who, "do": "set", "at": at, "ch": {k.replace("_", ".", 1): v for k, v in ch.items()}}
ARMS = lambda sw=0, ra=0, el=0, sw2=None, ra2=None, el2=None: {"larm_swing": sw, "larm_raise": ra, "larm_elbow": el, "rarm_swing": sw if sw2 is None else sw2, "rarm_raise": ra if ra2 is None else ra2, "rarm_elbow": el if el2 is None else el2}
HOP = lambda who, at, face="happy", **k: dict({"who": who, "do": "hop", "at": at, "soft": True, "hop_face": face}, **k)


def ACC(who, i, words, amp=5.0, late=0.0):
    """Fine motion: the head gives a small nod on each spoken word and the chest follows two frames later; every
    second nod is smaller, and the head leans a little from side to side (nothing beats like a clock)."""
    nod, tor, tilt = [[0, 0]], [[0, 0]], [[0, 0]]
    for n, k in enumerate(words):
        t, a = max(0.07, wt(i, k) + late), amp * (1.0, 0.6, 0.85)[n % 3]
        if t - 0.06 <= nod[-1][0]:
            t = nod[-1][0] + 0.07
        nod += [[t - 0.06, -0.25 * a], [t + 0.05, a], [t + 0.17, 0.15 * a]]
        tor += [[t + 0.02, 0], [t + 0.13, 0.5 * a], [t + 0.24, 0]]
        tilt += [[t + 0.08, (2.4, -1.8, 1.4)[n % 3] * amp / 5.0]]
    fix = lambda ks: [[round(p, 3), v] for q, (p, v) in enumerate(ks) if q == 0 or p > max(z[0] for z in ks[:q]) + 0.01]
    return CURVE(who, 0, head_nod=fix(nod + [[nod[-1][0] + 0.2, 0]]), torso_pitch=fix(tor), head_tilt=fix(tilt + [[tilt[-1][0] + 0.35, 0]]))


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
    cuts = [0.0] + [q["at"] for q in shots[1:]] + [LEN[i]]           # no blink a quarter second round a cut
    for w in place:
        if not any(d["who"] == w and d.get("face") == "sleep" for d in do):
            do = do + [{"who": w, "do": "eyes_open", "at": round(max(0.0, c - 0.27), 3), "until": round(c + 0.27, 3)} for c in cuts if not (i == 14 and w == "mellow" and c == shots[1]["at"])]
    b["do"] = do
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
GAP = 4.42                                         # Mellow's middle to the cookie's middle when he bites
STOP = (REST[0] - DIR[0] * GAP, REST[1] - DIR[1] * GAP)
SIDE = HD                                          # camera az straight from the side of that last way

# ---- 0 Rumble! A giant cookie rolls down the hill!     Hook: the cookie fills the picture in the first second.
c0 = track([(0.0, 86.0), (0.4, 82.4), (0.9, 76.6), (1.3, 70.0), (2.3, 49.0)])
rumble = lambda t: 0.10 * abs(math.sin(9.5 * t)) * (1 if t < 1.2 else 0)
B(0, dict(tori=[93.6, -2.0, 72]),
  [F("tori", "wide"), LOOK("tori", "prop:cookie", 0), OPEN("tori", 0),
   POSE("tori", {"arms.swing": [38, 38], "arms.raise": [22, 22], "arms.elbow": [40, 40]}, 0.0),
   CURVE("tori", 0, torso_pitch=[[0, -5], [0.4, 4], [1.2, 8]], root_squash=[[0, 0], [0.16, 0.07], [0.42, 0.03], [0.6, -0.03], [0.85, 0]], head_tilt=[[0, 0], [0.3, -5], [0.8, 4], [1.3, 0]], larm_raise=[[0, 0], [0.2, 6], [0.5, 0]], rarm_swing=[[0, 0], [0.45, 0], [0.8, 16], [1.4, 12]], rarm_elbow=[[0, 0], [0.45, 0], [0.85, -18], [1.4, -12]])] + wake(0, "tori", c0, 0.02, 1.9, every=0.11, n=4, size=0.34),
  [sh(pt(80.0, z=3.0), "낮은 앞 옆 · 왕쿠키가 비탈을 굴러와 화면을 꽉 채우고 지나간다", "첫 1초에 가장 큰 그림", az=60, el=3, size=HI(11.5), cam="zoom_out", to_size=HI(12.5), over=1.2),
   sh(pt(61.0, z=4.2), "위에서 뒤따라 · 긴 언덕을 굴러 내려가는 쿠키", "down the hill: 갈 길이 얼마나 긴지", at=wt(0, 4) - 0.02, az=-62, el=13, size=HI(21))],
  [cookie(0, c0, lift=rumble, roll0=40.0)],
  feel="우르르!", act_ko="왕쿠키가 언덕 꼭대기에서 굴러와 화면을 가득 채우고 지나간다. 뒤에서 토리가 놀라 손을 뻗는다")

# ---- 1 "My cookie!" cries Tori. "Stop, cookie, stop!"
t_go = wt(1, 4) - 0.12
X1 = 94.0
B(1, dict(tori=[X1, lane(X1) + LANE["tori"], 42]),
  [F("tori", "wide", 0)] + talk(1, "tori", 0.04, we(1, 1), "외친다: My cookie!", face="surprise", rest="worried_open") + talk(1, "tori", wt(1, 4), we(1, 6), "외친다: Stop, cookie, stop!", face="worried_talk", rest="worried_open") +
  [POSE("tori", {"arms.swing": [30, 30], "arms.raise": [16, 16], "arms.elbow": [36, 36]}, 0.0),
   POSE("tori", {"rarm.swing": 78, "rarm.raise": 30, "rarm.elbow": 8, "larm.swing": 40, "larm.raise": 26, "larm.elbow": 40}, 0.12, dur=0.3),
   POSE("tori", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t_go - 0.1),
   CURVE("tori", 0, torso_pitch=[[0, 0], [0.14, 9], [0.5, 4], [0.62, 10], [1.0, 4], [1.6, 0]], root_squash=[[0, 0.07], [0.12, -0.04], [0.26, 0], [0.5, 0.06], [0.64, -0.03], [0.8, 0]]),
   ACC("tori", 1, [0, 1, 4, 5, 6], 5.0), LOOK("tori", "camera", 0, until=t_go), CURVE("tori", 0, head_nod=[[0, -9], [t_go - 0.1, -9], [t_go + 0.15, 0]]), LOOK("tori", [73, 10, 4.5], t_go), OPEN("tori", 1),
   {"who": "tori", "do": "run", "to": [X1 - 14, lane(X1 - 14) + LANE["tori"]], "at": t_go, "speed": 5.2, "through": True},
   puff(1, "tori", t_go + 0.16, X1 + 0.2, lane(X1) + LANE["tori"], n=6, spread=1.2, size=0.3, what="grass bits at the first push of Tori's feet, 0.4 s")],
  [sh("tori", "토리 앞 옆 가까이 · 천천히 다가감", "처음 말하는 친구의 얼굴", az=38, el=4, size=0.50, to_size=0.55, cam="zoom_in", side=-0.02),
   sh("tori", "토리 앞에서 물러나며 따라감 · 달리기 시작", "말하면서 바로 뛰기 시작한다", at=t_go - 0.06, az=70, el=6, size=0.34, follow="up", cam="track_front")],
  feel="내 쿠키!", act_ko="토리가 손을 뻗어 외치고, 바로 언덕 아래로 뛰기 시작한다")

SAY[1] += [["tori", "worried_open", we(1, 1), "end", "걱정: 입을 조금 연 채 (쿠키가 굴러간다)"]]
beats[-1]["mouths"] = SAY[1]

# ---- 2 Tori runs. Run, run, run!      side view (plan: line 3 from the side)
c2 = track([(0.0, 80.8), (0.9, 73.9), (2.0, 65.9)])
B(2, dict(tori=[87.2, lane(88) + LANE["tori"], RY]),
  [RUN("tori", [67, lane(67) + LANE["tori"]], speed=5.5), F("tori", "determined"), LOOK("tori", "prop:cookie", 0), OPEN("tori", 2), ACC("tori", 2, [2, 3, 4], 3.0)] + wake(2, "tori", c2, 0.05, 1.8, every=0.16),
  [sh("tori", "바로 옆에서 나란히 · 앞에는 멀어지는 쿠키", "토리는 왼쪽, 쿠키는 오른쪽: 못 따라잡는다", az=24, el=10, size=0.225, to_size=0.195, cam="zoom_out", follow="up", side=-0.31, face_y=0.50)],
  [cookie(2, c2)], feel="기다려!", act_ko="토리가 달리고, 쿠키는 더 빨리 굴러 앞으로 멀어진다")

# ---- 3 Whoosh! The cookie zooms past Somi.
SX = 54.0
c3 = track([(0.0, SX + 18.0), (0.6, SX + 9.0), (1.06, SX + 0.4), (1.6, SX - 11.5), (2.1, SX - 23.0)])
sy = lane(SX) + 5.0
B(3, dict(somi=[SX, sy, 34]),
  [F("somi", "happy"), LOOK("somi", "prop:cookie", 0.12, until=1.62), OPEN("somi", 3), F("somi", "wide", 0.34), F("somi", "surprise", 0.84), F("somi", "wide", 1.26),
   POSE("somi", {"arms.swing": [34, 34], "arms.raise": [20, 20], "arms.elbow": [70, 70]}, 0.72), POSE("somi", {"arms.swing": [8, 8], "arms.raise": [14, 14], "arms.elbow": [20, 20]}, 1.5),
   CURVE("somi", 0.72, torso_pitch=[[0, 0], [0.22, -8], [0.55, -6], [0.95, 3]], torso_roll=[[0, 0], [0.25, 4], [0.5, -5], [0.9, 0]], root_squash=[[0, 0], [0.12, 0.08], [0.3, -0.04], [0.5, 0]]),
   CURVE("somi", 0, head_tilt=[[0, 4], [0.3, -3], [0.66, 0], [0.92, 7], [1.2, -5], [1.6, 0]], torso_roll=[[0, 2], [0.35, -2], [0.7, 0]], larm_swing=[[0, 0], [0.95, 0], [1.12, 10], [1.4, 0]]),
   {"who": "somi", "do": "turn", "yaw": 60, "at": 1.14, "dur": 0.4},
   puff(3, "somi", 1.04, SX + 0.6, lane(SX), n=9, spread=2.2, size=0.42, dur=0.5, what="a wave of grass bits as the cookie passes Somi (low, behind her), 0.5 s")] + wake(3, "somi", c3, 0.05, 1.9, every=0.1, n=4, size=0.32),
  [sh(pt(SX + 0.6, sy - 2.0, 3.4), "소미 앞에서 · 쿠키가 왼쪽 위에서 와서 등 뒤로 쌩", "zooms past: 커졌다가 휙 사라진다", az=27, el=4, size=HI(13.0), side=0.05)],
  [cookie(3, c3)], feel="쌩!", act_ko="쿠키가 소미 등 뒤로 쌩 지나간다. 소미의 몸이 바람에 휘청하고 고개가 왼쪽에서 오른쪽으로 따라간다")
SAY.setdefault(3, []).append(["somi", "surprise", 0.84, 1.26, "헉: 쿠키가 지나가는 순간"])
beats[-1]["mouths"] = SAY[3]

# ---- 4 "I'll help!" says Somi. "Stop, cookie, stop!"
t4 = wt(4, 4) - 0.10
c4 = track([(0.0, SX + 1.0), (t4, SX - 12.4), (2.1, SX - 17.2), (2.9, SX - 23.4)])
xt = SX + 2.0 + 6.0 * t4 + 3.0                          # Tori comes from behind and is 5 behind when Somi starts
B(4, dict(somi=[SX, sy, 64], tori=[xt - 1.6, lane(xt) - 1.0, RY]),
  talk(4, "somi", 0.0, we(4, 1), "말한다: I'll help!") + talk(4, "somi", wt(4, 4), we(4, 6), "외친다: Stop, cookie, stop!", rest="determined") +
  talk(4, "tori", wt(4, 4) + 0.04, we(4, 6), "같이 외친다", rest="determined") +
  [F("tori", "determined", 0), POSE("somi", {"rarm.swing": 62, "rarm.raise": 34, "rarm.elbow": 62, "larm.raise": 12}, 0.0),
   POSE("somi", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t4 - 0.25), LOOK("somi", "camera", 0, until=0.6), LOOK("somi", [30, 6, 3], 0.7, until=t4 - 0.06), LOOK("somi", [SX - 34, sy + 48, 6], t4), LOOK("tori", [SX - 40, sy + 44, 6], t4 - 0.4), OPEN("somi", 4), OPEN("tori", 4),
   CURVE("somi", 0, root_squash=[[0, 0.08], [0.13, -0.05], [0.28, 0.0]], torso_pitch=[[0, 6], [0.16, -4], [0.45, 0]]),
   {"who": "somi", "do": "run", "to": [36, lane(36) + 4.0], "at": t4 + 0.08, "speed": SPEED["somi"], "through": True}, RUN("tori", [36, lane(36) - 0.4]),
   # their heads and shoulders turn to the camera's side: the calling mouths show
   CURVE("somi", t4 - 0.06, head_turn=[[0, 0], [0.12, -30], [2, -30]], torso_twist=[[0, 0], [0.16, -14], [2, -14]]), CURVE("tori", t4 - 0.3, head_turn=[[0, 0], [0.3, -20], [2, -20]], torso_twist=[[0, 0], [0.3, -12], [2, -12]]),
   puff(4, "somi", t4 + 0.16, SX, sy, n=6, spread=1.2, size=0.3, what="grass bits at Somi's first push, 0.4 s")] + wake(4, "somi", c4, t4, 2.6, every=0.16),
  [sh("somi", "소미 앞 옆 가까이 · 주먹 쥔 손", "돕겠다는 얼굴", az=68, el=4, size=0.50, to_size=0.54, cam="zoom_in"),
   sh("somi", "뒤쪽 비스듬히 따라가며 · 둘 앞에 쿠키가 굴러간다", "무엇을 쫓는지 보인다. 다음 줄은 앞모습", at=t4 - 0.05, az=-44, el=8, size=0.225, follow="up", cam="track_front", side=0.02, face_y=0.56)],
  [cookie(4, c4, show=SHOW(t4 - 0.05))],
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
B(5, dict(somi=[51.0, lane(51) + 3.6, RY], tori=[57.2, lane(57) + 3.0, RY], nubi=[NX, NY, 34]),
  [RUN("somi", [30, lane(30) + 3.6], speed=5.9), RUN("tori", [30, lane(30) + 3.0], speed=5.8), F("somi", "determined"), F("tori", "determined"), F("nubi", "happy"),
   LOOK("somi", [30, 2, 4], 0), LOOK("tori", [30, 2, 4], 0), LOOK("nubi", "prop:ball", 0), OPEN("somi", 5), OPEN("tori", 5)] + wake(5, "nubi", lambda t: c6(t - LEN[5]), t5, LEN[5], every=0.12),
  [sh("somi", "낮은 옆 앞에서 나란히 · 달리는 발이 보인다", "발이 바쁘게: 앞모습이 너무 많아서 바꿈", az=34, el=2, size=0.31, to_size=0.33, cam="track_front", follow="up", side=0.21, face_y=0.44),
   sh(pt(BX - 1.0, BY + 1.2, 3.4), "아래쪽 누비와 공 · 왼쪽에서 쿠키가 온다", "부딪히기 전에 공을 먼저 보여준다", at=t5, **S6)],
  [cookie(5, lambda t: c6(t - LEN[5]), show=SHOW(t5)), ball([(0, BX, BY, 0), (LEN[5] + 0.2, BX, BY, 0)])],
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
   CURVE("nubi", 0.1, head_tilt=[[0, 0], [0.2, 6], [0.6, 3], [1.0, -4], [1.4, 0]], larm_raise=[[0, 0], [0.12, 8], [0.4, 0]], rarm_raise=[[0, 0], [0.2, 8], [0.5, 0]]),
   POSE("nubi", {"arms.swing": [30, 30], "arms.raise": [12, 12], "arms.elbow": [66, 66]}, 0.1), POSE("nubi", {"arms.swing": [44, 44], "arms.raise": [10, 10], "arms.elbow": [40, 40]}, 0.8),
   CURVE("nubi", 0.06, torso_pitch=[[0, 0], [0.18, -7], [0.7, -5], [1.1, 2]], root_squash=[[0, 0], [0.1, 0.09], [0.26, -0.05], [0.44, 0]]),
   {"who": "nubi", "do": "turn", "yaw": 56, "at": 0.95, "dur": 0.45},
   puff(6, "nubi", HIT, BX + 0.2, BY, n=9, spread=1.7, size=0.36, dur=0.5, what="Bonk: grass bits round the touching point, the ball flies up 5.6 and bounces twice, the cookie hops 0.5"),
   puff(6, "nubi", HIT + 0.36, c6(HIT + 0.36), lane(c6(HIT + 0.36)), n=6, spread=1.4, size=0.3, what="grass bits where the cookie comes down again, 0.4 s"),
   puff(6, "nubi", HIT + FL1, BX - 0.6, BY + 1.6, n=5, spread=0.9, size=0.24, what="small grass bits at the ball's first bounce, 0.4 s")] + wake(6, "nubi", c6, 0.5, 1.3),
  [sh(pt(BX - 1.0, BY + 1.2, 3.4), "같은 자리 · 콩! 공이 높이 튀고 쿠키도 통", "부딪힘은 컷 없이 이어서 본다", to_size=HI(18.0), cam="zoom_out", over=0.9, **S6)],
  [cookie(6, c6, lift=hop6), ball(bp)], feel="콩!", act_ko="쿠키가 공을 콩 치고 살짝 튀어 오른다. 공은 높이 떴다가 두 번 튀고, 누비의 고개가 공을 따라간다")

# ---- 7 "I'll help!" says Nubi. "Stop, cookie, stop!"
t7 = wt(7, 4) - 0.10
xs, xt = NX + 6.0 * t7 + 8.0, NX + 6.0 * t7 + 11.6
B(7, dict(nubi=[NX, NY, 62], somi=[xs, lane(xs) + 1.6, RY], tori=[xt, lane(xt) + 3.6, RY]),
  talk(7, "nubi", 0.0, we(7, 1), "말한다: I'll help!") + talk(7, "nubi", wt(7, 4), we(7, 6), "외친다: Stop, cookie, stop!", rest="determined") +
  talk(7, "somi", wt(7, 4) + 0.05, we(7, 6), "같이 외친다", rest="determined") + talk(7, "tori", wt(7, 4) + 0.03, we(7, 6), "같이 외친다", rest="determined") +
  [F("somi", "determined", 0), F("tori", "determined", 0), SET("nubi", 0, larm_swing=50, larm_raise=34, larm_elbow=48, rarm_raise=12),
   POSE("nubi", {"arms.swing": [0, 0], "arms.raise": [0, 0], "arms.elbow": [0, 0]}, t7 - 0.25), LOOK("nubi", "camera", 0, until=0.7), LOOK("nubi", [10, 4, 3], 0.8), OPEN("nubi", 7),
   HOP("nubi", 0.10, "talk", arms=34), ACC("nubi", 7, [0, 1, 4, 5, 6], 4.5),
   {"who": "nubi", "do": "run", "to": [14, lane(14) + 4.6], "at": t7, "speed": SPEED["nubi"], "through": True},
   RUN("somi", [xs - 17, lane(xs) - 3.2], speed=6.1), RUN("tori", [14, lane(14) + 2.0], speed=5.8),
   puff(7, "nubi", t7 + 0.16, NX, NY, n=6, spread=1.2, size=0.3, what="grass bits at Nubi's landing and first push, 0.4 s")],
  [sh("nubi", "누비 앞 옆 가까이 · 폴짝", "돕겠다는 얼굴", az=46, el=4, size=0.46, to_size=0.50, cam="zoom_in", face_y=0.42),
   sh("nubi", "낮은 앞에서 물러나며 · 누비가 앞, 뒤에서 둘이 따라온다", "셋이 되는 순간", at=t7 - 0.05, az=78, el=3, size=0.29, follow="up", cam="track_front", side=-0.05)],
  feel="나도!", act_ko="누비가 폴짝 뛰며 말하고 달려나간다. 소미와 토리가 뒤에서 온다")

# ---- 8 Three friends run. Run, run, run!    SCENIC WIDE 1 (plan: far, from the side, the hill across the picture)
_c8 = track([(0.0, 28.0), (1.0, 18.2), (2.12, 7.0)])
c8 = lambda t: (_c8(t), lane(_c8(t)) - 3.0)            # three studs away from us: it rolls between Nubi and Somi and hides no face
WIDE1 = dict(az=71, el=28, fov=38, size=HI(42.0), to_size=HI(44.4), cam="zoom_out", side=0.0, to_on=pt(9.0, -5.0, 1.5))
N8 = dict(nubi=(31.5, -0.3), somi=(34.4, -7.6), tori=(37.6, -4.2))
B(8, dict(mellow=[*REST, MS], **{w: [x, lane(x) + y, RY] for w, (x, y) in N8.items()}),
  [RUN(w, [x - 20, lane(x - 20) + y], speed=v) for (w, (x, y)), v in zip(N8.items(), (6.0, 5.8, 6.0))] +
  [F(w, "determined") for w in ("nubi", "somi", "tori")] + [F("mellow", "sleep"), {"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}] + wake(8, "nubi", c8, 0.05, 2.0, every=0.11, n=4, size=0.4),
  [sh(pt(*w.pop("p")), "시험", "시험", at=0.12 * k, **w) for k, w in enumerate(json.loads(os.environ["WIDE"]))] if "WIDE" in os.environ else
  [sh(pt(5.2, -3.3, 1.5), "멀리 위에서 · 긴 언덕을 쿠키가 빠르게 내려오고 셋이 뒤쫓고, 아래 나무 밑에 멜로우", "셋이 한눈에. 아이가 멜로우를 먼저 발견한다", **WIDE1)],
  [cookie(8, c8)], feel="넓은 언덕", act_ko="쿠키가 언덕을 빠르게 굴러 내려오고 셋이 띄엄띄엄 뒤쫓는다. 언덕 아래 나무 밑에서 멜로우가 쉰다")

# ---- 9 Uh-oh! Mellow is resting down the hill!
c9 = track([(0.0, 10.8), (1.1, 6.0), (2.2, 1.2)])
B(9, dict(mellow=[*REST, MS]),
  [{"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}, F("mellow", "sleep"),
   POSE("mellow", {"arms.swing": [34, 34], "arms.raise": [4, 4], "arms.elbow": [48, 48]}, 0.0),
   CURVE("mellow", 0, torso_pitch=[[0, 0], [0.9, -3], [1.9, 0]], head_tilt=[[0, 5], [1.1, 9], [2.2, 5]], head_nod=[[0, 2], [1.0, 6], [2.0, 2]])] + wake(9, "mellow", c9, 0.05, 2.1, every=0.16, n=4, size=0.36),
  [sh(pt(-1.4, -3.0, 4.2), "멜로우는 오른쪽에서 눈 감고 쉬고, 왼쪽에서 쿠키가 굴러와 점점 커진다", "아이는 알고 멜로우는 모른다. 둘만 보인다", az=42, el=8, fov=58, size=HI(32.0), to_size=HI(30.6), to_on=pt(-1.4, -3.0, 4.2), cam="zoom_in", side=0.0)],
  [cookie(9, c9)], feel="앗, 어떡해!", act_ko="멜로우가 나무 아래 앉아 눈을 감고 웃으며 쉰다. 뒤 언덕에서 쿠키가 점점 커진다")

# ---- 10 "Look out, Mellow!" they all shout.
t10 = 1.32                                           # mouths open over "they all shout" too
do10 = []
for k, w in enumerate(("nubi", "somi", "tori")):
    do10 += talk(10, w, 0.03 * k, t10 + 0.05 * k, "함께 외친다: Look out, Mellow!", face="surprise", rest="concern") + [OPEN(w, 10), LOOK(w, [REST[0], REST[1], 3], 0)]
B(10, dict(nubi=[24.0, lane(24) + 4.6, RY], somi=[26.6, lane(27) - 2.6, RY], tori=[29.4, lane(29) + 0.9, RY]),
  do10 + [RUN("nubi", [2, lane(2) + 4.6]), RUN("somi", [2, lane(2) - 2.6], speed=5.9), RUN("tori", [2, lane(2) + 0.9]),
          ACC("nubi", 10, [0, 1, 2], 4.5), ACC("somi", 10, [0, 1, 2], 4.0, 0.03), ACC("tori", 10, [0, 1, 2], 4.0, 0.06),
          POSE("nubi", {"larm.swing": 74, "larm.raise": 26, "larm.elbow": 14}, 0.02, dur=0.5), POSE("tori", {"rarm.swing": 70, "rarm.raise": 28, "rarm.elbow": 14}, 0.06, dur=0.6)],
  [sh("nubi", "낮은 앞에서 · 셋이 달려오며 외친다", "셋의 얼굴과 벌린 입", az=80, el=4, size=0.285, to_size=0.30, cam="track_front", follow="up", side=-0.21)],
  feel="조심해!", act_ko="셋이 달리면서 손을 뻗고 외친다")

# ---- 11 Mellow looks up. "Mmm! What smells so good?"
r11 = wt(11, 4) - 0.02
B(11, dict(mellow=[*REST, MS]),
  [{"who": "mellow", "do": "sit", "on": "floor", "seated": True, "at": 0}, F("mellow", "sleep"), F("mellow", "wide", 0.26), F("mellow", "happy", 0.86)] +
  talk(11, "mellow", wt(11, 3), we(11, 3), "음~: Mmm!", face="happy_open") + talk(11, "mellow", wt(11, 4), we(11, 7), "묻는다: What smells so good?") +
  [POSE("mellow", {"arms.swing": [34, 34], "arms.raise": [4, 4], "arms.elbow": [48, 48]}, 0.0), LOOK("mellow", off(REST, 42, 20) + [6.5], 0.3), {"who": "mellow", "do": "eyes_open", "at": 0.0, "until": 4},
   CURVE("mellow", 0, head_nod=[[0, 9], [0.22, 3], [0.36, 5], [0.62, 0]], head_tilt=[[0, 5], [0.3, 6], [0.6, -3], [1.0, 0], [1.5, 4], [2.1, 0]], torso_pitch=[[0, 5], [0.5, 1], [r11 - 0.02, 0], [r11 + 0.18, 2], [r11 + 0.5, 0]]),
   CURVE("mellow", 0.7, head_nod=[[0, 0], [0.14, -7], [0.26, -3], [0.4, -9], [0.55, -4], [0.8, 0]], root_squash=[[0, 0], [0.14, -0.03], [0.26, 0.0], [0.4, -0.04], [0.55, 0]]),
   POSE("mellow", {"arms.swing": [12, 12], "arms.raise": [10, 10], "arms.elbow": [20, 20]}, r11), {"who": "mellow", "do": "rise", "at": r11, "dur": 0.6, "step": 0.2},
   # one foot first ("step"): the right sole is planted, then the left one, then the hips come up over them
   CURVE("mellow", r11, torso_roll=[[0, 0], [0.2, 2], [0.45, 0]])],
  [sh(pt(REST[0], REST[1], 2.7), "멜로우 앞 옆 가까이 · 눈 뜨고 코를 킁킁, 일어선다", "냄새를 맡는 얼굴", az=58, el=4, size=HI(10.4), to_size=HI(11.0), cam="zoom_out", side=0.0)],
  feel="무슨 냄새지?", act_ko="멜로우가 눈을 뜨고 올려다본다. 킁킁, 코를 두 번 들고 천천히 일어선다")

IN0 = -0.30                                          # the rim is this far inside the open mouth when line 14 starts
# ---- 12 Mellow opens up very, very wide...      the cookie rolls one whole turn into the bite (its bite sits right)
TURN = 2 * math.pi * R
q12 = track([(0.0, TURN), (0.7, TURN - 8.6), (1.4, TURN - 15.8), (LEN[12] - 0.34, 2.4), (LEN[12] - 0.05, 0.0), (LEN[12] + 0.04, IN0 - 0.25)])
way = lambda q: (STOP[0] - DIR[0] * q, STOP[1] - DIR[1] * q)
t12 = 1.50
S12 = dict(az=SIDE - 35, el=3, side=0.0)
MID = ((STOP[0] * 0.33 + REST[0] * 0.67), (STOP[1] * 0.33 + REST[1] * 0.67))
SAY[12] = [["mellow", "talk", wt(12, 1), wt(12, 3), "입을 벌리기 시작한다"], ["mellow", "joy_open", wt(12, 3), wt(12, 4), "더 크게"], ["mellow", "big_joy", wt(12, 4), LEN[12], "아주아주 크게 (이야기의 행동, 대표님이 허락하신 큰 입)"]]
B(12, dict(mellow=[*REST, MY + 38]),
  [F("mellow", "happy"), F("mellow", "talk", wt(12, 1)), F("mellow", "joy_open", wt(12, 3)), F("mellow", "big_joy", wt(12, 4)), OPEN("mellow", 12), LOOK("mellow", off(REST, MY + 10, 12) + [4.2], 0),
   POSE("mellow", {"arms.swing": [20, 20], "arms.raise": [16, 16], "arms.elbow": [30, 30]}, 0.0), POSE("mellow", {"arms.swing": [22, 22], "arms.raise": [44, 44], "arms.elbow": [30, 30]}, wt(12, 4) - 0.1),
   {"who": "mellow", "do": "turn", "yaw": MY + 8, "at": 0.86, "dur": 0.4},
   CURVE("mellow", 0.3, torso_pitch=[[0, 0], [0.5, -3], [0.95, -7], [1.36, -8], [1.60, 15], [1.71, 15]], head_nod=[[0, 0], [0.5, -3], [0.95, -5], [1.36, -5], [1.60, -12], [1.71, -12]], root_squash=[[0, 0], [0.5, -0.03], [1.0, -0.06], [1.34, 0.04], [1.60, 0.0], [1.71, 0.0]])] +
  wake(12, "mellow", lambda t: way(q12(t)), 1.0, LEN[12], every=0.14),
  [sh(pt(REST[0], REST[1], 3.35), "멜로우 얼굴 가까이 · 입이 커지고 커진다", "very, very wide: 입이 주인공", az=-46, el=1, size=HI(6.7), to_size=HI(5.6), to_on=pt(REST[0] + 0.16, REST[1] - 0.17, 3.45), cam="zoom_in"),
   sh(pt(MID[0], MID[1], 2.9), "바로 옆에서 · 왼쪽에서 쿠키가 굴러오고 오른쪽에 활짝 벌린 입", "만나기 직전: 앙! 까지 끊지 않는다", at=t12, size=HI(15.6), to_size=HI(14.6), cam="zoom_in", **S12)],
  [cookie(12, lambda t: way(q12(t)), yaw=180.0 + HD, show=SHOW(t12))], feel="더, 더 크게!", act_ko="멜로우가 입을 점점 크게 벌리고 두 팔을 벌려 기다린다. 쿠키가 천천히 굴러온다")

# ---- 13 CHOMP! The giant cookie stops!      the weight pushes him half a stud back, the cookie rocks and rests
push = track([(0.0, -IN0), (0.10, 0.52), (0.24, 0.66), (0.42, 0.50), (0.75, 0.0), (1.05, -0.14), (1.5, -0.10), (2.5, -0.10)])      # how far past the first touch
BITE = 2.0 / FPS                                   # the open mouth is on the rim until here, then it shuts and the mouthful is gone
at13 = lambda t: (STOP[0] + DIR[0] * push(t), STOP[1] + DIR[1] * push(t))
SAY[13] = [["mellow", "big_joy", 0.0, BITE + 0.08, "앙! 하고 다무는 순간 (대표님이 허락하신 큰 입의 끝)"]]
B(13, dict(mellow=[*REST, MY + 8]),
  [{"who": "mellow", "do": "flow_in", "dur": 0.2}, F("mellow", "big_joy", -0.6), F("mellow", "happy", BITE - 1.0 / FPS), OPEN("mellow", 13), LOOK("mellow", off(REST, MY + 10, 5) + [3.6], 0),
   POSE("mellow", {"arms.swing": [62, 62], "arms.raise": [18, 18], "arms.elbow": [16, 16]}, 0.04, dur=0.24),
   CURVE("mellow", 0, torso_pitch=[[0, 15], [0.10, 15], [0.28, 9], [0.50, 5], [0.80, -6], [1.05, -4]], head_nod=[[0, -12], [0.10, -6], [0.30, -9], [0.55, -4], [0.80, 2], [0.95, -2], [1.10, 3], [1.25, 0]],
         root_squash=[[0, 0], [0.08, 0.0], [0.17, 0.11], [0.33, -0.04], [0.5, 0.02], [0.65, 0]],
         root_x=[[0, 0], [0.24, DIR[0] * 0.55], [0.7, DIR[0] * 0.95], [1.5, DIR[0] * 0.95]], root_y=[[0, 0], [0.24, DIR[1] * 0.55], [0.7, DIR[1] * 0.95], [1.5, DIR[1] * 0.95]]),
   puff(13, "mellow", 0.04, REST[0] + DIR[0] * 0.5, REST[1] + DIR[1] * 0.5, n=8, spread=1.5, size=0.34, dur=0.5, what="CHOMP: grass bits at Mellow's braced heels (pushed back 0.5) and under the rim that stops"),
   puff(13, "mellow", 0.06, STOP[0], STOP[1], n=8, spread=1.6, size=0.34, dur=0.5)],
  [sh(pt(MID[0], MID[1], 2.9), "같은 옆모습 · 앙! 쿠키가 멈추고 멜로우가 살짝 밀린다", "행동의 답: 컷 없이", cam="zoom_out", size=HI(14.6), to_size=HI(18.0), over=0.7, to_on=pt(STOP[0] * 0.43 + REST[0] * 0.57, STOP[1] * 0.43 + REST[1] * 0.57, 2.9), **S12)],
  [cookie(13, at13, prop="giant_cookie", yaw=180.0 + HD, hide=SHOW(BITE)), cookie(13, at13, prop="giant_cookie_bitten", name="bitten cookie", yaw=180.0 + HD, show=SHOW(BITE))],
  feel="앙!", act_ko="멜로우가 크게 한입 문다. 무게에 반 발짝 밀리고, 쿠키는 조금 되돌아 흔들리다 선다. 한입 자국이 보인다")
FX[13].append("two or three small crumbs drop from the bite to the grass and stay (no storm)")
CR = []
for k, (dx, dy, t0, hh) in enumerate(((0.55, 0.5, 0.11, 2.7), (0.2, 0.9, 0.15, 2.5), (0.8, -0.6, 0.13, 2.9))):
    c = (REST[0] - DIR[0] * (1.5 + dx), REST[1] - DIR[1] * (1.5 + dx) + 0.55 * dy)
    g = H.ground_z(*c)
    keys = [[t0 + 0.38 * v / 8.0, c[0], c[1] + 0.5 * dy * v / 8.0, 40.0 * k + 25 * v, g + hh * (1 - (v / 8.0) ** 2), 30.0 * v] for v in range(9)]
    keys += [[t0 + 0.38 + 0.16 * v / 4.0, c[0] + 0.12 * v / 4, c[1] + 0.5 * dy + 0.1 * dy * v / 4.0, 40.0 * k + 200, g + 0.22 * 4 * (v / 4.0) * (1 - v / 4.0), 240 + 30.0 * v] for v in range(1, 5)]
    CR.append({"prop": "cookie", "name": "crumb%d" % k, "scale": 0.42, "pos": [c[0], c[1], g + hh], "path": [[round(q, 4) for q in kk] for kk in keys], "show": t0})
    c1 = keys[-1]
    CR[-1]["rest"] = [round(c1[1], 3), round(c1[2], 3), round(g, 3)]
beats[-1]["props"] += [{k: v for k, v in c.items() if k != "rest"} for c in CR]
CRUMBS = [{"prop": "cookie", "name": c["name"], "scale": 0.42, "pos": c["rest"], "yaw": 40 * k} for k, c in enumerate(CR)]

REST2 = (REST[0] + DIR[0] * 0.95, REST[1] + DIR[1] * 0.95)      # pushed back
STILL = (STOP[0] - DIR[0] * 0.10, STOP[1] - DIR[1] * 0.10)
BITTEN = {"prop": "giant_cookie_bitten", "name": "cookie", "pos": [*STILL, 0.0], "yaw": 180.0 + HD}

# ---- 14 Everyone stares. Mellow chews. "Yummy!"
t14 = wt(14, 2) - 0.08
ST = dict(somi=(7.2, -2.7), tori=(10.0, -0.9), nubi=(8.6, 3.0))       # where they stop: spread, 3/4 to the camera
CH = [round(t14 + 0.06 + 0.22 * k, 3) for k in range(3)]          # three soft chews with the lips shut, then a small swallow
SW = CH[-1] + 0.25
chew = [[0, 0]] + sum([[[c + 0.10, 5.0 - k], [c + 0.21, 0.0]] for k, c in enumerate(CH)], []) + [[SW + 0.09, -6.0], [SW + 0.20, 3.0], [SW + 0.32, 0.0]]
chew = [[round(q[0] - (0 if k == 0 else 0.0), 3), q[1]] for k, q in enumerate(chew)]
do14 = []
for k, (w, f_) in enumerate((("somi", 0.0), ("tori", 0.0), ("nubi", 0.0))):
    do14 += [F(w, "wide"), {"who": w, "do": "eyes_open", "at": 0, "until": t14 + 0.1}, LOOK(w, [REST[0] + 2, REST[1] + 1, 3.6], 0),
             {"who": w, "do": "run", "to": [round(ST[w][0], 2), round(ST[w][1], 2)], "at": 0, "speed": 4.4, "from": "moving"},
             puff(14, w, 0.42 + 0.06 * k, ST[w][0], ST[w][1], n=4, spread=0.9, size=0.24, what="grass bits at the braking feet of the three, 0.35 s" if not k else None),
             CURVE(w, 0.45 + 0.05 * k, torso_pitch=[[0, 0], [0.2, 7], [0.5, 5]]),
             # the run's stop throws the left arm 30 degrees forward in one frame: this takes the edge off
             CURVE(w, 15 / 24.0, larm_swing=[[0, 0], [1 / 24.0, 0], [2 / 24.0, -34], [3 / 24.0, -14], [5 / 24.0, 0]], rarm_swing=[[0, 0], [1 / 24.0, 0], [2 / 24.0, 11], [3 / 24.0, 4], [5 / 24.0, 0]])]
B(14, dict(mellow=[*REST2, MY + 32], **{w: [p[0] + 2.4, p[1], RY] for k, (w, p) in enumerate(ST.items())}),
  do14 + [F("mellow", "sleep"), {"who": "mellow", "do": "chew", "at": 0, "times": CH, "each": 0.21, "shut": True, "cheek": 1.0, "swallow": SW}, CURVE("mellow", 0, head_nod=chew, head_tilt=[[0, 0], [CH[0], 0]] + [[round(c + 0.11, 3), (5, -4, 4)[k]] for k, c in enumerate(CH)] + [[SW + 0.1, 0]], root_squash=[[0, 0], [CH[0], 0]] + sum([[[round(c + 0.10, 3), 0.025], [round(c + 0.20, 3), 0]] for c in CH], []) + [[round(SW + 0.08, 3), -0.03], [round(SW + 0.2, 3), 0]]),
          {"who": "mellow", "do": "turn", "yaw": MY + 46, "at": t14 + 0.25, "dur": 0.4}, LOOK("mellow", off(REST2, MY + 40, 12) + [3.8], 0), LOOK("mellow", "camera", t14 + 0.3), F("mellow", "happy", round(SW + 0.05, 3)), {"who": "mellow", "do": "lids", "lids": 0.55, "at": round(SW - 0.10, 3), "until": round(SW + 0.07, 3)}] +
  talk(14, "mellow", wt(14, 4), we(14, 4) + 0.12, "외친다: Yummy!", face="joy_open", rest="happy") +
  [POSE("mellow", {"arms.swing": [30, 30], "arms.raise": [10, 10], "arms.elbow": [60, 60]}, t14 - 0.4), CURVE("mellow", wt(14, 4) - 0.1, root_squash=[[0, 0], [0.1, 0.07], [0.24, -0.05], [0.4, 0]], arms_raise=[[0, 0], [0.2, 16], [0.6, 8]])],
  [sh(pt(9.3, -0.2, 3.9), "셋의 앞모습 · 미끄러지듯 멈춰 빤히", "Everyone stares: 셋의 동그란 눈", az=66, el=4, size=HI(23.6), to_size=HI(23.0), cam="zoom_in"),
   sh(pt(REST2[0], REST2[1], 3.5), "멜로우 볼 가까이 · 오물오물", "chews: 볼이 주인공 (14줄 옆모습에서 바꿈)", at=t14, az=-22, el=2, size=HI(8.4), to_size=HI(7.6), cam="zoom_in", side=0.06)],
  [BITTEN] + CRUMBS, feel="…어?", act_ko="셋이 멈춰 서서 눈을 동그랗게 뜬다. 멜로우는 눈을 감고 오물거리다 '맛있다!'")

# ---- 15 "Can we have some too?" asks Nubi.       over Mellow's shoulder
NP = (2.9, 1.9)                                    # clear of the place where the cookie lies down in line 17
YN = math.degrees(math.atan2(-(REST2[0] - NP[0]), REST2[1] - NP[1]))
t_ = we(15, 4)
B(15, dict(mellow=[*REST2, MY + 28], nubi=[*NP, YN + 6]),
  talk(15, "nubi", 0.0, t_, "묻는다: Can we have some too?") +
  [F("mellow", "happy"), LOOK("nubi", "mellow", 0), LOOK("mellow", "nubi", 0), OPEN("nubi", 15),
   {"who": "nubi", "do": "hands_together", "at": 0.05}, CURVE("nubi", 0, head_tilt=[[0, 0], [0.4, 8], [1.4, 8], [1.8, 3]], torso_pitch=[[0, 0], [0.3, 5], [1.2, 3]]),
   CURVE("mellow", 1.05, head_nod=[[0, 0], [0.18, 8], [0.36, 0], [0.54, 6], [0.75, 0]])],
  [sh(pt(-2.7, -1.5, 3.2), "멜로우 어깨 너머 누비 · 천천히 다가감", "부탁하는 얼굴과 듣는 친구를 함께", az=97, el=6, fov=34, size=HI(16.4), to_size=HI(15.6), cam="zoom_in")],
  [BITTEN] + CRUMBS, feel="나도 줄래?", act_ko="누비가 두 손을 모으고 고개를 갸웃하며 묻는다. 멜로우가 끄덕인다")

# ---- 16 "Yes! It's for all of us!" says Tori.      then the cookie wobbles and flops down like a table, away from the friends
NRM = (-math.sin(math.radians(HD)), math.cos(math.radians(HD)))      # the cookie's axis, toward the camera's side
HT = 0.43                                          # half its thickness
def tip(p):
    """[x, y, z] of the cookie when it leans p degrees toward the camera's side over its lower edge."""
    c, s_ = math.cos(math.radians(p)), math.sin(math.radians(p))
    e = (STILL[0] + NRM[0] * HT, STILL[1] + NRM[1] * HT)
    h = -HT * c + R * s_                           # its middle, sideways from that edge
    return e[0] + NRM[0] * h, e[1] + NRM[1] * h, HT * s_ + R * c - R
C18 = tip(90.0)[:2]                                # line 18 starts from that place
t16 = we(16, 5)
CUT16 = 26.95 / FPS                                  # "us!" is out: the wide picture
W16 = CUT16 + 0.09                                  # the wobble starts just after the cut
LAND = W16 + 0.66


def lean(t):
    q = t - W16
    if q <= 0.0:
        return 0.0
    if q < 0.32:                                   # it wobbles: to us, back, and to us again
        return 5.0 * math.sin(math.pi * q / 0.13) if q < 0.13 else -5.0 * math.sin(math.pi * (q - 0.13) / 0.13) if q < 0.26 else 5.0 * ((q - 0.26) / 0.06) ** 1.5
    if t < LAND:                                   # and goes over, slow first
        return 5.0 + 85.0 * ((q - 0.32) / (LAND - W16 - 0.32)) ** 1.8
    q = t - LAND                                   # one soft bounce of the far edge
    return 90.0 - 5.0 * math.sin(math.pi * q / 0.16) if q < 0.16 else 90.0 - 1.5 * math.sin(math.pi * (q - 0.16) / 0.1) if q < 0.26 else 90.0


FLOP = []
for q in range(int(round(LEN[16] * FPS)) + 3):
    x, y, z = tip(lean(q / FPS))
    FLOP.append([round(q / FPS, 5), round(x, 4), round(y, 4), 180.0 + HD, round(z, 4), round(lean(q / FPS), 3)])
FLOPPED = {"prop": "giant_cookie_bitten", "name": "cookie", "pos": [*STILL, 0.0], "yaw": 180.0 + HD, "path": FLOP}
CR16 = []
for k, (a, r0) in enumerate(((20, 3.2), (75, 3.3), (128, 3.2), (170, 3.3))):      # four crumbs hop out from under the rim
    ax, ay = math.cos(math.radians(a)), math.sin(math.radians(a))
    keys = [[round(LAND + 0.34 * v / 8.0, 4), round(C18[0] + ax * (r0 + 1.1 * v / 8.0), 4), round(C18[1] + ay * (r0 + 1.1 * v / 8.0), 4), 50.0 * k + 20 * v, round(0.7 * 4 * (v / 8.0) * (1 - v / 8.0), 4), 45.0 * v] for v in range(9)]
    CR16.append({"prop": "cookie", "name": "crumb%d" % (k + 5), "scale": 0.4, "pos": [keys[0][1], keys[0][2], 0.0], "path": keys, "show": SHOW(LAND)})
A17, B17 = 3.0, 64.0                                # the two cameras: close on Tori, then wide from more down the hill
TP, SP, NP17 = (4.08, 3.07), (8.8, -0.52), (9.54, 3.74)   # the three stand on the cookie's uphill side, Mellow at the bite: nobody where it lands
c16 = [*C18, 2.2]
WATCH = lambda w, t0, y: [LOOK(w, [STILL[0], STILL[1], 3.4], y), LOOK(w, c16, t0, until=LAND + 0.14), LOOK(w, "camera", LAND + 0.16)]
B(16, dict(tori=[*TP, 28], somi=[*SP, 58], nubi=[*NP17, 60], mellow=[*REST2, 30]),
  talk(16, "tori", 0.0, t16, "말한다: Yes! It's for all of us!", rest="wide") +
  [F("somi", "happy"), F("nubi", "happy"), F("mellow", "happy"), LOOK("tori", "camera", 0, until=0.5), LOOK("tori", [STILL[0], STILL[1], 3.4], 0.56, until=0.84), LOOK("tori", "camera", 0.86, until=t16),
   LOOK("tori", c16, t16 + 0.02, until=LAND + 0.14), LOOK("tori", "camera", LAND + 0.16), LOOK("somi", "tori", 0, until=t16), LOOK("nubi", "tori", 0, until=t16), LOOK("mellow", [*TP, 3.5], 0, until=t16)] +
  sum([[LOOK(w, c16, t16 + 0.04 + 0.03 * k, until=LAND + 0.14), LOOK(w, "camera", LAND + 0.17 + 0.02 * k), F(w, "wide", W16 + 0.04 * k), F(w, "joy_open", round(LAND + 0.05 + 0.03 * k, 3))] for k, w in enumerate(("somi", "nubi", "mellow"))], []) +
  [F("tori", "joy_open", round(LAND + 0.04, 3))] + [OPEN(w, 16) for w in ALL] +
  [SET("tori", 0, larm_swing=30, rarm_swing=30, larm_raise=14, rarm_raise=14, larm_elbow=44, rarm_elbow=44), POSE("tori", {"larm.swing": 24, "larm.raise": 72, "larm.elbow": 6, "rarm.swing": 30, "rarm.raise": 30, "rarm.elbow": 40}, wt(16, 1) - 0.12, dur=0.45),
   POSE("tori", {"arms.swing": [22, 22], "arms.raise": [8, 8], "arms.elbow": [40, 40]}, t16 - 0.14, dur=0.26),      # the hand is down before the cookie tips
   HOP("tori", 0.04, "talk", height=0.4, arms=None), HOP("somi", LAND - 0.04, "joy_open", height=0.4, arms=None),
   POSE("somi", {"arms.swing": [58, 58], "arms.raise": [44, 44], "arms.elbow": [26, 26]}, LAND - 0.10, dur=0.32),
   POSE("nubi", {"arms.swing": [30, 30], "arms.raise": [12, 12], "arms.elbow": [60, 60]}, LAND - 0.12, dur=0.3), POSE("mellow", {"arms.swing": [28, 28], "arms.raise": [18, 18], "arms.elbow": [50, 50]}, LAND - 0.08, dur=0.3),
   puff(16, "tori", 0.42, TP[0], TP[1], n=4, spread=0.8, size=0.22, what="tiny grass bits when Tori lands from the happy hop, 0.35 s"),
   puff(16, "tori", LAND, C18[0] + 2.2, C18[1] + 3.0, n=5, spread=1.3, size=0.30, dur=0.45, what="the cookie flops down like a table: one small puff of grass bits round its rim, 0.45 s, and four crumbs that hop out and lie still"),
   puff(16, "tori", LAND, C18[0] - 2.4, C18[1] + 2.9, n=5, spread=1.3, size=0.30, dur=0.45)],
  [sh(pt(1.69, 2.94, 3.3), "토리 가까이 · 오른쪽 쿠키를 가리킨다", "모두 거야: 이 이야기의 마음, 토리의 얼굴", az=A17, el=5, size=HI(20.0), to_size=HI(19.4), cam="zoom_in", over=1.1),
   sh(pt(-0.65, -1.07, 6.0), "넓게 · 넷이 보는 앞에서 쿠키가 흔들흔들하다 폭 눕는다", "쿠키가 식탁이 된다", at=CUT16, az=B17, el=18, size=HI(28.6), to_size=HI(28.2), cam="zoom_in")],
  [FLOPPED] + CR16, feel="다 같이!", act_ko="토리가 폴짝 뛰고 팔을 펴 쿠키를 가리킨 뒤 손을 내린다. 넓은 그림에서 쿠키가 흔들흔들하다가 폭신하게 눕고, 넷이 놀라며 웃는다")

# ---- 17 / 18 round the cookie: two behind it, two at its sides, all turned to us; the hill behind them
CA = 74.0
SPOT = dict(mellow=(154.5, 5.4, -9), tori=(-154.5, 5.4, 9), nubi=(-106, 5.3, 32), somi=(105, 5.7, -31))      # angle from the camera's side, distance, turn
SEAT = {w: [*off(C18, CA + a, d), CA + t] for w, (a, d, t) in SPOT.items()}
LYING = {"prop": "giant_cookie_shared", "name": "cookie", "pos": [*C18, 0.0], "yaw": 180.0 + HD}
SIT = [{"who": w, "do": "sit", "on": "floor", "seated": True, "at": 0} for w in ALL]
HELD = [{"who": w, "do": "hold", "item": "giant_cookie_piece", "at": 0, "carried": True} for w in ALL]
EATS = dict(tori=(80, 15, 12, 26), somi=(74, 15, 8, 32), nubi=(88, 8, 34, 44), mellow=(84, 10, 34, 34))      # swing, raise, elbow, twist (inward) of the eating arm
PIECE = lambda w, down=0.0: dict(rarm_swing=EATS[w][0] - down, rarm_raise=EATS[w][1], rarm_elbow=EATS[w][2], rarm_twist=EATS[w][3], larm_swing=26, larm_raise=10, larm_elbow=24)
FWD = dict(nubi=(-34, -12), mellow=(-32, -12), somi=(-6, 0), tori=(-6, 0))
LOW = lambda w: dict(PIECE(w, 36), rarm_elbow=EATS[w][2] + FWD[w][0], rarm_twist=EATS[w][3] + FWD[w][1])      # the piece held low, clear of the chin
CUT17 = 33.95 / FPS                                  # f925
_r = (-math.cos(math.radians(CA)), -math.sin(math.radians(CA)))      # to the right in the picture
FC = off(C18, CA + 180, 3.4)                        # the middle of the four faces
FA, FB = (FC[0] - 2.2 * _r[0], FC[1] - 2.2 * _r[1], 3.6), (FC[0] + 3.7 * _r[0], FC[1] + 3.7 * _r[1], 3.6)
END19 = HI(31.5)                                      # all four just inside the picture: the end of line 18 and the last picture
do17 = list(SIT) + list(HELD) + [SET(w, 0, **PIECE(w)) for w in ALL] + [LOOK(w, "camera", 0) for w in ALL]
sm = wt(17, 3)
for k, w in enumerate(("mellow", "nubi", "tori", "somi")):
    SAY.setdefault(17, []).append([w, "talk", 0.0, sm, "냠냠: 한입씩 (먹는 동작)"])
    do17 += [F(w, "talk")]                          # open BEFORE the piece touches the lips, shut while it is down (VP: 3 frames earlier)
    for n in range(3):
        t0 = wt(17, n) + 0.07 * k + 0.02
        do17 += ([F(w, "talk", round(t0 - 0.21, 3))] if n else []) + [F(w, "happy", round(t0 + 0.0, 3))]
    fwd = FWD[w]      # the hand goes out in front of the chin first, then down
    out_ = lambda amt: [[0, amt]] + sum([[[round(wt(17, n) + 0.07 * k + 0.03, 3), 0], [round(wt(17, n) + 0.07 * k + 0.04, 3), 0], [round(wt(17, n) + 0.07 * k + 0.11, 3), amt], [round(wt(17, n) + 0.07 * k + 0.26, 3), amt]] for n in range(3)], [])
    do17 += [CURVE(w, 0, rarm_elbow=out_(fwd[0]), rarm_twist=out_(fwd[1]))]
    do17 += [CURVE(w, 0, rarm_swing=[[0, -14]] + sum([[[round(wt(17, n) + 0.07 * k + 0.03, 3), 0], [round(wt(17, n) + 0.07 * k + 0.19, 3), -16]] for n in range(3)], []) + [[sm, -16], [sm + 0.4, -34]],
                   head_nod=[[0, 2]] + sum([[[round(wt(17, n) + 0.07 * k + 0.03, 3), 7], [round(wt(17, n) + 0.07 * k + 0.19, 3), 0]] for n in range(3)], []) + [[sm + 0.2, -3]])]
    do17 += [F(w, "joy_open", round(sm + 0.10 * k, 3)), LOOK(w, "camera", sm - 0.1), OPEN(w, 17, sm - 0.1)]
    SAY[17].append([w, "joy_open", round(sm + 0.10 * k, 3), "end", "Four very big smiles"])
B(17, dict(SEAT), do17,
  [sh(pt(C18[0] + 0.4, C18[1] - 0.2, 6.2), "넷과 쿠키 · 번갈아 한입씩, 아주 조금 다가간다", "이야기가 처음 쉰다", cam="zoom_in", az=CA, el=11, size=HI(25.7), to_size=HI(24.6), side=0.0),
   sh(pt(*FA), "낮고 가까이 · 누비와 토리에서 멜로우와 소미까지 넷의 얼굴을 따라 미끄러진다", "Four very big smiles: 웃음이 주인공", at=CUT17, cam="zoom_in", az=CA - 12, to_az=CA + 1, el=6, size=HI(17.8), to_size=HI(17.8), to_on=pt(*FB), side=0.0)],
  [LYING], feel="냠냠냠", act_ko="넷이 쿠키 둘레에 앉아 조각을 한입씩 먹고, 하나씩 활짝 웃는다")
FX.setdefault(17, []).append("no crumbs in the air; a few crumbs lie by the cookie (part of the prop)")
beats[-1]["effects_ko"] = FX[17]

# ---- 18 "Next time, a square cookie!" laughs Tori.
la = we(18, 4) + 0.05                               # they laugh as soon as the joke is out
SQ = [(0.34, (80, 34, 44, 26)), (0.56, (56, 30, 54, -7)), (0.77, (35, 29, 37, 9)), (0.98, (53, 28, 37, 39))]      # time, (swing, raise, elbow, twist)
REST18 = dict(swing=40, raise_=8, elbow=40, twist=10)      # Tori's hands in the lap: the piece lies on the cookie, both hands are free
do18 = list(SIT) + [h for h in HELD if h["who"] != "tori"] + [SET(w, 0, **LOW(w)) for w in ALL if w != "tori"] + [SET("tori", 0, **{s_ + "arm_" + c.strip("_"): v for s_ in "lr" for c, v in REST18.items()})] + talk(18, "tori", 0.0, we(18, 4), "말한다: Next time, a square cookie!", rest="happy")
for k, w in enumerate(("tori", "nubi", "somi", "mellow")):
    s_ = la + 0.05 * k
    SAY[18].append([w, "joy_open", round(s_, 3), "end", "토리의 농담에 웃는다"])
    do18 += [F(w, "joy_open", round(s_, 3)), {"who": w, "do": "laugh", "at": round(s_, 3), "until": LEN[18] + 0.4, "amp": 0.9}, OPEN(w, 18)]
    if w != "tori":
        do18 += [F(w, "happy"), LOOK(w, "tori", 0, until=0.86), LOOK(w, "camera", 0.88)]
do18 += [LOOK("tori", "camera", 0),
         # a square, both hands: together at the top, apart (top edge), down (the two sides), together again (bottom edge); a short stop
         # at every corner. Corners in studs from Tori's middle: 0.38 / 1.25 to the side, 1.6 / 0.8 high, 1.1 in front (hands.py)
         CURVE("tori", 0, head_nod=[[0, -8], [0.95, -8], [1.35, 0]], **{s_ + "arm_" + c.strip("_"): [[0, 0], [0.14, 0]] + [[t_ + h_, q[n] - REST18[c]] for t_, q in SQ for h_ in (0, 0.05)] + [[1.30, 0]]
                                                                for s_ in "lr" for n, c in enumerate(REST18)})]
ts = SEAT["tori"]
B(18, dict(SEAT), do18,
  [sh(pt(ts[0] - 0.4, ts[1], 2.15), "토리 앞모습에서 시작해 넷과 쿠키까지 살짝 물러난다", "농담하는 얼굴, 그리고 넷이 웃는 마지막 그림", cam="zoom_out", az=CA + 26, to_az=CA, el=3, to_el=11, size=HI(10.6), to_size=END19 * 0.9334,  # (the same last picture as before: the framed point starts lower)
     
      to_on=pt(C18[0] + 0.4, C18[1] - 0.2), to_z=3.05, lead_in=0.80, over=1.32)],
  [dict(LYING, name="shared"), {"prop": "giant_cookie_piece", "name": "Tori's piece", "pos": [*off(C18, CA + SPOT["tori"][0], 2.2), 0.88], "yaw": 40}], cam_fill=dict(energy=0.25, elev=10.0, side=16.0, color="#fff1e4", angle=40.0, back=4.0, front=0.85, spec=0.0),
  not_shown={"cookie": "Tori's square cookie is only drawn in the air; the round one lies in front and comes whole into the last picture"}, feel="다음엔 네모!", act_ko="토리가 손으로 네모를 그리며 말하고, 넷이 함께 웃는다")

plan = {"cast": {w: w for w in ALL}, "heights": True, "acting": True, "motion": "smooth", "kids_look": "toon3d", "look": "toon3d",
        "title": "Stop, Cookie, Stop!", "arm_table": True, "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
# ------------------------------------------------------------------ hand-placed sounds (sfx_extra.json): only step_grass, hit_soft_light, cloth and
# whoosh (studio/assets/licenses.md: passed). Steps, hops and landings come from foley.py by themselves. There is no rumble in the
# library: the rolling is a row of long quiet whooshes with light knocks where the cookie touches down.
SFX = []
snd = lambda i, t, *q: [SFX.append([round(T(i) + t, 3), n_, g_] + d_) for n_, g_, *d_ in q]
def rolling(i, t0, t1, g0, g1, every=0.36, knock=0.5):
    n_ = max(1, int((t1 - t0) / every))
    for k in range(n_):
        g = g0 + (g1 - g0) * k / max(1, n_ - 1)
        snd(i, t0 + every * k, ("whoosh", round(g, 2)), ("hit_soft_light", round(g * knock, 2)))
rolling(0, 0.0, 1.9, 0.42, 0.22, every=0.33, knock=0.9)
rolling(2, 0.05, 1.7, 0.20, 0.12)
snd(3, 0.30, ("whoosh", 0.25)), snd(3, 0.88, ("whoosh", 0.55))
rolling(4, t4, t4 + 1.0, 0.18, 0.12)
snd(6, HIT, ("hit_soft_light", 0.9), ("cloth", 0.25)), snd(6, HIT + 0.36, ("hit_soft_light", 0.4), ("step_grass", 0.3)), snd(6, HIT + FL1, ("hit_soft_light", 0.35)), snd(6, HIT + FL1 + FL2, ("hit_soft_light", 0.2))
rolling(8, 0.05, 2.0, 0.18, 0.26)
rolling(9, 0.05, 2.1, 0.22, 0.34)
snd(12, t12 - 0.05, ("whoosh", 0.2))
snd(13, BITE, ("step_grass", 0.7), ("hit_soft_light", 0.45)), snd(13, BITE + 0.05, ("step_grass", 0.4), ("cloth", 0.25))      # CHOMP: short and soft, a crunch and not a bang
for c in CH:
    snd(14, c + 0.08, ("step_grass", 0.16))
snd(16, W16, ("cloth", 0.15)), snd(16, LAND, ("cloth", 0.45), ("hit_soft_light", 0.5), ("step_grass", 0.35)), snd(16, LAND + 0.16, ("hit_soft_light", 0.18))
for n in range(3):
    snd(17, wt(17, n) + 0.03, ("step_grass", 0.24)), snd(17, wt(17, n) + 0.14, ("step_grass", 0.15))
json.dump(sorted(SFX), open(os.path.join(CLIP, "sfx_extra.json"), "w"))
if "num" in sys.argv:
    print("munch", [wt(17, n) for n in range(4)], "len", [round(v, 3) for v in LEN])
    print("cookie end 2 %.1f | start 3 %.1f | end 3 %.1f start 4b %.1f end 4b %.1f | start 5b %.1f | end 8 %.2f start 9 %.2f end 9 %.2f | 12b start %.2f" % (c2(LEN[2]), c3(0), c3(LEN[3]), c4(t4), c4(LEN[4]), c6(t5 - LEN[5]), c8(LEN[8]), c9(0), c9(LEN[9]), way(q12(t12))[0]))
if "fx" in sys.argv:
    for i in range(NB):
        for q in FX.get(i, []):
            print("line %d (%.2f s): %s" % (i + 1, T(i), q))
print("beats", len(beats), "shots", N[0])
