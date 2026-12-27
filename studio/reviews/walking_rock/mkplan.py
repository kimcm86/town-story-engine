"""Film 4 "The Walking Rock": writes bounce/clips/walking_rock/plan.json.   python3 studio/reviews/walking_rock/mkplan.py

Line numbers here count from 1, as in the script. Lines 1-13 play at the foot of the hill: the rock lies at (2, 3) and looks to +y, so
near [x, y] = the world minus (2, 3). A camera at az stands in the direction u(az) = (-sin az, cos az); az 0 = straight in front of the rock,
az > 0 = on Sori's side. Lines 14-20 play on the ridge: straight in front of Duru is az -101 there, his left side -11.
"""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(W, "bounce", "core"))
import hillmap as HM  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
FPS = 24
TM = json.load(open(os.path.join(CLIP, "timings.json")))
L = ['Boing! Sori jumps on a big round rock!', '"Music time! Best stage ever!" says Sori.', 'Pado jumps up too. Boing, boing!', 'Wiggle! The rock moves a little.',
     '"Did you move?" asks Sori. "No!" says Pado.', 'They put their drum on the rock.', 'Wiggle, wiggle! The drum goes boom.', '"Was that you?" asks Pado. "No!" says Sori.',
     'They both lean in very close.', "Snore... snore... Rocks don't snore!", 'Wiggle, wiggle, wiggle! The rock stands up!', 'It has feet! The rock walks away!',
     '"Come back, rock! That\'s our drum!"', 'Stomp, stomp, stomp! Then the rock yawns.', 'Pop! Out comes a sleepy green head!', '"Good morning!" says Duru. "Is it breakfast?"',
     '"Duru! You are our rock!" They all laugh.', '"Sorry we jumped on you," says Sori.', 'Now Duru carries the band for everyone!', 'Always look before you jump!']
assert " ".join(L).split() == open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split(), "script words"
W0, _k = [], 0
for _l in L:
    W0.append(_k)
    _k += len(_l.split())


def T(n):
    return TM["times"][W0[n - 1]][0] if n > 1 else 0.0


def wt(n, k):
    """start of word k (from 0) of line n, seconds from the line's start"""
    return round(TM["times"][W0[n - 1] + k][0] - T(n), 3)


def we(n, k):
    return round(TM["times"][W0[n - 1] + k][1] - T(n), 3)


LEN = {n: (T(n + 1) if n < 20 else TM["duration"]) - T(n) for n in range(1, 21)}
HI = lambda studs: round(5.65 / studs, 4)          # shot size on a point: so many studs from top to bottom
F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
LOOK = lambda who, tg, at=0, **k: dict({"who": who, "do": "look_at", "target": tg, "at": at}, **k)
CURVE = lambda who, at=0, **ch: {"who": who, "do": "curve", "at": at, "ch": {k.replace("_", "."): v for k, v in ch.items()}}
OPEN = lambda who, n, at=0: {"who": who, "do": "eyes_open", "at": at, "until": LEN[n] + 1}
POSE = lambda who, at=0, dur=0.22, **ch: {"who": who, "do": "pose", "pose": {k.replace("_", "."): v for k, v in ch.items()}, "at": at, "keep": True, "dur": dur}
JUMP = lambda who, at, to, height: {"who": who, "at": at, "to": to, "height": height}


def talk(who, t0, t1, face="talk", rest="happy"):
    return [F(who, face, round(t0, 3)), F(who, rest, round(t1, 3))]


def near(x, y, z=0.0):
    """a point beside the rock; z = height over the grass of the picture's middle (4.5: the engine's stand-in head)"""
    return {"near": [x, y], "z": round(z - 4.5, 2)}


def ACC(who, n, words, amp=4.0):
    """the head gives a small nod on each spoken word, the chest follows"""
    nod, tor = [[0, 0]], [[0, 0]]
    for q, k in enumerate(words):
        t, a = max(0.07, wt(n, k)), amp * (1.0, 0.6, 0.85)[q % 3]
        if t - 0.06 <= nod[-1][0]:
            t = nod[-1][0] + 0.07
        nod += [[t - 0.06, -0.25 * a], [t + 0.05, a], [t + 0.17, 0.15 * a]]
        tor += [[t + 0.02, 0], [t + 0.13, 0.5 * a], [t + 0.24, 0]]
    fix = lambda ks: [[round(p, 3), v] for q, (p, v) in enumerate(ks) if q == 0 or p > max(z[0] for z in ks[:q]) + 0.01]
    return CURVE(who, 0, head_nod=fix(nod + [[nod[-1][0] + 0.2, 0]]), torso_pitch=fix(tor))


SAID = {16: {"breakfast": "he only asks for it, half asleep"}, 17: {"laugh": "verb laugh + face joy_open, both friends"},
        18: {"jumped": "they say sorry for the jumps of lines 1 and 3"}, 20: {"jump": "the advice: Sori looks at the stone and does not jump"}}
PRE = 0.05
beats, N = [], [0]


def sh(on, ko, why, at=0, **k):
    N[0] += 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": why}
    if isinstance(on, dict):
        d["face_y"] = 0.5
    d.update(k)
    return d


def B(n, rock, do, shots, **kw):
    who = {d["who"] for d in do} | set(rock.get("near", {})) | set(rock.get("on", {})) | set(rock.get("riders", {}))
    do = do + [OPEN(w, n) for w in sorted(who - {"duru"})]
    for d in do:                                     # the first frame of a line may lie up to 0.04 s before its start: begin a little earlier
        if d.get("at") == 0 and d["do"] in ("curve", "run", "look_at", "pose"):
            d["at"] = -PRE
            if d["do"] == "curve":
                d["ch"] = {c: [[round(p + PRE, 4) if p > 0 else 0, v] for p, v in ks] for c, ks in d["ch"].items()}
        if d["do"] == "look_at" and "until" not in d:
            d["until"] = round(LEN[n] + 1.0, 2)
    b = {"text": L[n - 1], "set": "kids_hill_rock", "life": [0, 0], "ground": "hill", "place": {}, "rock": rock, "do": do, "shots": shots}
    if n in SAID:
        b["not_shown"] = SAID[n]
    b.update(kw)
    beats.append(b)


# ================================================================== the acts
DRUM = [-0.2, 6.7, 20]                             # where the drum waits in the grass (world), lines 1-5
rocks = {
    "sleep": {"kind": "rock", "at": [2, 3, 0], "wiggles": [["L4w0", 4], ["L7w0", 7], ["L7w5-0.06", 4], ["L11w0", 11]], "snores": [["L10w0", 0.70, 0.07], ["L10w1", 0.72, 0.07]],
              "up": "L11w5-0.1", "walk": {"start": "L12w4", "cycles": 2}, "drum": {"ground": DRUM, "set_down": ["L6w0", "L6w1", "L6w5", 0.42]}},
    "ridge": {"kind": "rock", "line": "ridge", "u": 0.30, "walk": {"beats": ["L14w0", "L14w1", "L14w2"], "first": 4, "cycles": 2}, "snores": [["L14w6-0.15", 0.85, 0.07]]},
    "wake": {"kind": "wake", "after": "ridge", "pop": "L15w0", "talk": [["L16w0", "L16w1e"], ["L16w4", "L16w6e"]]},
    "band": {"kind": "awake", "line": "ridge", "u": 0.45, "walk": {"start": "L19w0-1.3", "cycles": 2}},
    "end": {"kind": "awake", "after": "band"},
}
SIT = {"arms": "rest"}

# ================================================================== 1 Boing! Sori jumps on a big round rock!
B(1, {"act": "sleep", "near": {"sori": [-4.6, 0.0, -80]}, "jumps": [JUMP("sori", 0.0, {"rock": [-0.7, 0.2]}, 2.3)]},
  [F("sori", "happy"), F("sori", "joy_open", 0.26), F("sori", "happy", 1.75), LOOK("sori", "ahead", 0, until=0.95), LOOK("sori", "camera", 1.0),
   {"who": "sori", "do": "turn", "yaw": -30, "at": 0.40, "dur": 0.45},
   CURVE("sori", 0, torso_roll=[[0, 0], [1.05, 0], [1.3, 5], [1.65, -5], [2.0, 4], [2.3, 0]], arms_raise=[[0, 0], [1.1, 0], [1.4, 26], [1.4583, 24.5], [1.5, 38.5], [2.2, 20]])],
  [sh(near(-1.2, 0.6, 4.3), "낮은 앞 옆 · 소리가 풀밭에서 바위 위로 크게 뛰어오른다", "첫 1초에 큰 동작과 바위와 북이 다 보인다", az=-35, el=-1, size=HI(15.0), to_size=HI(13.6), cam="zoom_in", over=2.1)])

# ================================================================== 2 "Music time! Best stage ever!" says Sori.
B(2, {"act": "sleep", "riders": {"sori": {"arms": "free"}}},
  talk("sori", 0, we(2, 1), face="joy_open") + talk("sori", wt(2, 2), we(2, 4)) +
  [ACC("sori", 2, [0, 1, 2, 3, 4]), LOOK("sori", "camera"),
   POSE("sori", 0, arms_swing=[16, 16], arms_raise=[24, 24], arms_elbow=[60, 60]),
   POSE("sori", wt(2, 1) - 0.12, dur=0.24, arms_swing=[12, 12], arms_raise=[50, 50], arms_elbow=[24, 24]),
   POSE("sori", wt(2, 2) - 0.05, dur=0.3, arms_swing=[16, 16], arms_raise=[30, 30], arms_elbow=[55, 55]),
   POSE("sori", wt(2, 4) - 0.14, dur=0.24, arms_swing=[12, 12], arms_raise=[58, 58], arms_elbow=[12, 12]),
   POSE("sori", we(2, 4) + 0.3, dur=0.45, arms_swing=[20, 20], arms_raise=[8, 8], arms_elbow=[28, 28])],
  [sh(near(-1.75, -0.4, 4.7), "소리 가까이 · 눈높이, 앞 15도", "신난 얼굴: 여기가 무대다", az=15, el=1, size=HI(8.0), to_size=HI(7.2), cam="zoom_in")])

# ================================================================== 3 Pado jumps up too. Boing, boing!
ROOM = 5                                           # Sori leans aside: room for Pado
T3 = wt(3, 4) - 0.30 - 0.63                       # the first landing falls on "Boing,"
B(3, {"act": "sleep", "riders": {"sori": SIT}, "near": {"pado": [4.7, -1.2, 60]}, "jumps": [JUMP("pado", T3, {"rock": [2.0, 0.3]}, 2.3)] },
  [F("pado", "happy"), F("pado", "joy_open", T3 + 0.26), {"who": "pado", "do": "hop", "at": wt(3, 5) - 0.2, "soft": True, "hop_face": "joy_open"}, F("pado", "happy", 2.0), LOOK("pado", "ahead", 0, until=T3 + 0.9), LOOK("pado", "camera", T3 + 1.0),
   {"who": "pado", "do": "turn", "yaw": 22, "at": T3 + 0.36, "dur": 0.45},
   F("sori", "happy"), LOOK("sori", "pado", 0, until=1.4), LOOK("sori", "camera", 1.5),
   CURVE("sori", 0, torso_roll=[[0, 0], [T3 + 0.4, 0], [T3 + 0.8, ROOM]], head_tilt=[[0, 0], [T3 + 0.4, 0], [T3 + 0.8, ROOM]], torso_pitch=[[0, 0], [wt(3, 4), 0], [wt(3, 4) + 0.08, 4], [wt(3, 4) + 0.3, 0]])],
  [sh(near(0.25, 0.2, 3.7), "낮은 앞 · 파도가 반대쪽에서 뛰어올라 통통 두 번", "두 얼굴 사이에 틈이 보인다", az=8, el=-1, size=HI(17.2), to_size=HI(15.6), cam="zoom_in", over=2.0)])

# ================================================================== 4 Wiggle! The rock moves a little.
B(4, {"act": "sleep", "riders": {"sori": SIT, "pado": SIT}},
  [F("sori", "happy"), F("pado", "happy"), F("sori", "wide", 0.22), F("pado", "wide", 0.34), LOOK("sori", "camera"), LOOK("pado", "camera"), LOOK("sori", "prop:drum", 0.4), LOOK("pado", "prop:drum", 0.5)],
  [sh(near(-0.1, 0.4, 4.2), "바위 옆면 · 땅 가까이", "흔들리는 바위와 풀, 달랑이는 발", az=30, el=-1, size=HI(13.4), to_size=HI(12.4))])

# ================================================================== 5 "Did you move?" asks Sori. "No!" says Pado.
B(5, {"act": "sleep", "riders": {"sori": SIT, "pado": SIT}},
  [F("sori", "wide"), F("pado", "happy")] + talk("sori", 0.0, we(5, 2), rest="wide") + talk("pado", wt(5, 5), we(5, 5) + 0.1) +
  [LOOK("sori", "pado"), LOOK("pado", "sori", 0.25, until=1.35), LOOK("pado", "camera", 1.4), ACC("sori", 5, [0, 1, 2]),
   CURVE("pado", 0, head_turn=[[0, 0], [wt(5, 5) - 0.05, 0], [wt(5, 5) + 0.1, 11], [wt(5, 5) + 0.28, -11], [wt(5, 5) + 0.46, 8], [wt(5, 5) + 0.66, 0]])],
  [sh(near(0.1, 0, 4.6), "둘 가까이 · 파도 쪽 앞에서", "묻는 얼굴과 대답하는 얼굴", az=-14, el=5, size=HI(11.5), to_size=HI(10.0), cam="zoom_in")])

# ================================================================== 6 They put their drum on the rock.
B(6, {"act": "sleep", "riders": {"sori": {"arms": "hold"}, "pado": {"arms": "hold"}}},
  [F("sori", "happy"), F("pado", "happy"), LOOK("sori", "camera"), LOOK("pado", "camera"), CURVE("sori", 0, head_nod=[[0, 9], [0.9, 9], [1.3, 0]]), CURVE("pado", 0, head_nod=[[0, 6], [0.9, 6], [1.3, 0]])],
  [sh(near(-0.25, 0.2, 3.9), "위에서 · 네 손이 북을 가운데에 내려놓는다", "손과 북이 주인공", az=0, el=26, size=HI(12.0), to_size=HI(11.2), cam="zoom_in")])

# ================================================================== 7 Wiggle, wiggle! The drum goes boom.
B(7, {"act": "sleep"}, [],
  [sh(near(0, 0, 3.0), "북 아주 가까이 · 북 높이", "아무도 치지 않는데 북이 튄다", az=0, el=6, size=HI(6.0), to_size=HI(5.2), cam="zoom_in")], still_ok=True)

# ================================================================== 8 "Was that you?" asks Pado. "No!" says Sori.
B(8, {"act": "sleep", "riders": {"sori": SIT, "pado": SIT}},
  [F("pado", "wide"), F("sori", "wide")] + talk("pado", 0.0, we(8, 2), rest="wide") + talk("sori", wt(8, 5), we(8, 5) + 0.1, rest="wide") +
  [LOOK("pado", "sori"), LOOK("sori", "pado", 0.2), ACC("pado", 8, [0, 1, 2]),
   CURVE("sori", 0, head_turn=[[0, 0], [wt(8, 5) - 0.05, 0], [wt(8, 5) + 0.1, 11], [wt(8, 5) + 0.28, -11], [wt(8, 5) + 0.46, 8], [wt(8, 5) + 0.66, 0]])],
  [sh(near(0.1, 0, 4.4), "둘 가까이 · 소리 쪽 앞, 눈높이", "이번에는 파도가 묻는다: 5줄의 거울", az=4, el=3, size=HI(11.2), to_size=HI(10.4), cam="zoom_in")])

# ================================================================== 9 They both lean in very close.
A9 = {"sori": [-2.9, -3.4, -8], "pado": [2.9, -3.4, 4]}      # behind the rock: both faces look over it at us
LEAN = 22
TILT = {"sori": 13, "pado": -9}                      # the ear goes down to the rock
B(9, {"act": "sleep", "on": {"sori": [-2.1, -0.5, 0], "pado": [2.1, -0.5, 0]}, "jumps": [JUMP("sori", 0.0, {"near": A9["sori"][:2]}, 1.6), JUMP("pado", 0.08, {"near": A9["pado"][:2]}, 1.4)], "touch": ["sori", "pado"]},
  [F("sori", "wide"), F("pado", "wide")] + [{"who": w, "do": "turn", "yaw": A9[w][2], "at": 0.32, "dur": 0.42} for w in A9] +
  [CURVE(w, 0, torso_pitch=[[0, 0], [1.0 + d, 0], [1.4 + d, LEAN]], head_tilt=[[0, 0], [1.0 + d, 0], [1.45 + d, k]], arms_raise=[[0, 0], [1.375 + e, 0], [1.4167 + e, 14], [1.74, 8]]) for w, d, k, e in (("sori", 0, TILT["sori"], 0), ("pado", 0.1, TILT["pado"], 0.0417))],
  [sh(near(0, -1.0, 3.2), "위에서 비스듬히 · 바위 뒤로 뛰어내려 바위에 몸을 기울인다", "무엇을 듣는지 궁금하다", az=5, el=36, size=HI(19.0), to_size=HI(17.0), cam="zoom_in")])

# ================================================================== 10 Snore... snore... Rocks don't snore!
B(10, {"act": "sleep", "near": A9, "touch": ["sori", "pado"]},
  [F("sori", "happy"), F("pado", "happy"), F("sori", "wide", 0.35), F("pado", "wide", 0.5), F("sori", "surprise", wt(10, 2)), F("pado", "surprise", wt(10, 2) + 0.15), F("sori", "wide", wt(10, 4) + 0.3), F("pado", "wide", wt(10, 4) + 0.4)] +
  [CURVE(w, 0, torso_pitch=[[0, LEAN], [wt(10, 2) - 0.05 + d, LEAN], [wt(10, 2) + 0.2 + d, -4], [2.7, -2]], head_tilt=[[0, TILT[w]], [wt(10, 2) - 0.05 + d, TILT[w]], [wt(10, 2) + 0.2 + d, 0]]) for w, d in (("sori", 0), ("pado", 0.12))] +
  [LOOK("sori", "pado", wt(10, 4) + 0.3), LOOK("pado", "camera", wt(10, 2) + 0.1)],
  [sh(near(0.6, -1.0, 3.2), "가까이 · 부풀었다 꺼지는 바위와 두 얼굴", "바위가 숨을 쉰다", az=-15, el=15, size=HI(15.8), to_size=HI(14.6), cam="zoom_in")])

# ================================================================== 11 Wiggle, wiggle, wiggle! The rock stands up!
B(11, {"act": "sleep", "near": {"sori": [-3.9, -2.7, -40], "pado": [4.3, -1.2, 50]}},
  [F("sori", "wide"), F("pado", "wide"), F("sori", "surprise", wt(11, 5) - 0.05), F("pado", "surprise", wt(11, 5) + 0.05), LOOK("sori", "prop:rock"), LOOK("pado", "prop:rock")] +
  [q for w, t, dx, dy in (("sori", 0.50, -0.62, -0.35), ("pado", 0.64, 0.62, -0.15)) for q in
   ({"who": w, "do": "hop", "at": t, "soft": True, "height": 0.4, "hop_face": "wide"}, CURVE(w, t, root_x=[[0, 0], [0.08, 0], [0.38, dx]], root_y=[[0, 0], [0.08, 0], [0.38, dy]]))],
  [sh(near(-0.3, -0.4, 3.0), "넓게 · 땅 가까이", "바위 전체가 땅에서 일어난다. 발이 나온다", az=18, el=1, size=HI(25.5))])

# ================================================================== 12 It has feet! The rock walks away!
B(12, {"act": "sleep"}, [],
  [sh(near(0, 0.8, 1.1), "아주 가까이 · 땅 높이에서 네 발", "바위에 발이 있다! 끝에 한 걸음 나간다", az=38, el=2, size=HI(9.4))], still_ok=True)

# ================================================================== 13 "Come back, rock! That's our drum!"
RUN = lambda who, to, at=0, speed=5.6, **k: dict({"who": who, "do": "run", "to": to, "at": at, "speed": speed, "from": "moving", "through": True}, **k)
B(13, {"act": "sleep", "near": {"sori": [-2.9, -11.5, 0], "pado": [3.3, -12.6, 0]}},
  talk("sori", 0.0, we(13, 2), face="shout", rest="worried_open") + talk("pado", wt(13, 3), we(13, 5), face="shout", rest="worried_open") +
  [F("pado", "worried_open"), RUN("sori", {"near": [-2.9, 0]}, speed=4.6), RUN("pado", {"near": [3.3, 0]}, speed=4.8), POSE("sori", 0.0, dur=0.42, rarm_swing=84, rarm_raise=44, rarm_elbow=14), POSE("pado", 0.25, dur=0.4, larm_swing=84, larm_raise=44, larm_elbow=14), LOOK("sori", "prop:drum"), LOOK("pado", "prop:drum")],
  [sh(near(-0.3, 0.6, 3.2), "바위 앞 위에서 · 뒤에서 두 친구가 팔을 뻗고 달려온다", "앞에는 북, 뒤에는 부르는 두 얼굴", az=6, el=20, size=HI(17.6))])

# ================================================================== 14 Stomp, stomp, stomp! Then the rock yawns.
C14 = wt(14, 5)
B(14, {"act": "ridge", "near": {"sori": [-1.5, -13.4, 0], "pado": [1.6, -16.4, 0]}},
  [F("sori", "worried_open"), F("pado", "worried_open"), RUN("sori", {"near": [-1.5, 6]}, speed=3.8), RUN("pado", {"near": [1.6, 5]}, speed=3.8), LOOK("sori", "prop:drum"), LOOK("pado", "prop:drum")],
  [sh(near(0, -5.0, 4.4), "아주 넓게 · 언덕 등성이와 하늘", "쿵 쿵 쿵 걸어가는 바위, 튀는 북, 쫓아가는 둘", az=-6, el=3, size=HI(27.0)),
   sh(near(0, -0.6, 2.9), "바위 가까이 · 앞", "크게 부풀었다 꺼진다: 바위가 하품을 한다", at=C14, az=-100, el=23, size=HI(14.6))])

# ================================================================== 15 Pop! Out comes a sleepy green head!
A15 = {"sori": [4.6, 7.2, 100], "pado": [4.6, 10.6, 108]}      # across the path from the camera: we see their faces and his profile
B(15, {"act": "wake", "near": A15},
  [F("sori", "wide"), F("pado", "wide"), F("sori", "surprise", 0.1), F("pado", "surprise", 0.2), F("sori", "wide", 0.9), F("pado", "wide", 1.0), LOOK("sori", "duru"), LOOK("pado", "duru")] +
  [CURVE(w, 0, torso_pitch=[[0, 0], [0.12 + d, -9], [0.6 + d, -5], [1.4, 4]]) for w, d in (("sori", 0), ("pado", 0.08))],
  [sh(near(1.0, 5.9, 3.0), "옆모습 · 퐁! 먼지 속에서 졸린 머리가 나온다", "바위가 친구였다", az=-22, el=7, size=HI(19.5), to_size=HI(18.2), cam="zoom_in")])

# ================================================================== 16 "Good morning!" says Duru. "Is it breakfast?"
B(16, {"act": "wake"}, [LOOK("duru", "camera")],
  [sh("duru", "두루 가까이 · 앞, 조금 낮게", "하품 끝, 졸린 눈, 말하는 입", az=-82, size=0.75, height="chest")])

# ================================================================== 17 "Duru! You are our rock!" They all laugh.
C17 = wt(17, 5) - 0.06
B(17, {"act": "wake", "near": A15},
  [F("sori", "wide"), F("pado", "wide")] + [F("sori", "joy_open", 0.9), F("pado", "joy_open", 1.0)] +
  [{"who": w, "do": "laugh", "at": C17 + d, "until": LEN[17] + 0.4, "amp": 1.0} for w, d in (("sori", 0), ("pado", 0.1))] + [LOOK("sori", "duru", 0), LOOK("pado", "duru", 0)],
  [sh("duru", "두루 전체 · 젖은 강아지처럼 부르르", "흙이 날아가고 꿀색 등딱지가 나온다", az=-74, size=0.5),
   sh(near(2.4, 7.3, 3.0), "두루 옆에서 · 셋이 함께 웃는다", "우리 바위가 두루였다!", at=C17, az=-8, el=6, size=HI(16.2), to_size=HI(15.4), cam="zoom_in")])

# ================================================================== 18 "Sorry we jumped on you," says Sori.
C18 = we(18, 4) + 0.10
B(18, {"act": "wake", "near": {"sori": [4.4, 7.4, 98], "pado": [4.4, 10.9, 100]}},
  talk("sori", 0.0, we(18, 4), face="worried_talk", rest="concern") + [F("sori", "happy", 1.75), F("pado", "concern"), F("pado", "happy", 1.7), LOOK("pado", "duru"), {"who": "sori", "do": "hands_together", "at": 0.0}, ACC("sori", 18, [0, 2, 4])] +
  [CURVE(w, 0, torso_pitch=[[0, 0], [0.12 + d, 0], [0.45 + d, 13], [0.95 + d, 13], [1.35 + d, 0]]) for w, d in (("sori", 0), ("pado", 0.12))],
  [sh(near(3.2, 6.6, 3.5), "소리의 앞 옆 · 고개 숙여 사과한다", "진짜 미안한 얼굴", az=-42, el=4, size=HI(10.2), to_size=HI(9.4), cam="zoom_in"),
   sh("duru", "두루 가까이 · 다정한 눈", "괜찮아, 하고 웃는 두루", at=C18, az=-122, size=0.62, height="chest")])

# ================================================================== 19 Now Duru carries the band for everyone!
B(19, {"act": "band", "riders": {"sori": {"arms": "drum"}, "pado": {"arms": "drum"}}},
  [F("sori", "joy_open"), F("pado", "happy"), F("pado", "joy_open", 0.9), F("sori", "happy", 1.2)],
  [sh(["duru", "sori", "pado"], "넓게 따라감 · 앞, 소리 쪽 조금 위에서", "세 얼굴과 북, 꽃길과 버섯집: 행진", az=-78, el=13, size=0.59, follow=True)])

# ================================================================== 20 Always look before you jump!
def ridge_spot(x, y, root=(128.225, -6.039), yaw=-99.97):     # where "end" stands at the start of line 20
    a = math.radians(yaw)
    X, Y = root[0] + x * math.cos(a) - y * math.sin(a), root[1] + x * math.sin(a) + y * math.cos(a)
    return [round(X, 3), round(Y, 3), round(HM.ground_z(X, Y), 3)]


STONE = ridge_spot(-2.2, 5.6)
B(20, {"act": "end", "near": {"sori": [-4.2, 3.7, -8], "pado": [4.2, 3.5, 8]}},
  [F("sori", "happy"), F("pado", "happy"), F("sori", "joy_open", 0.86), F("pado", "joy_open", 0.98), LOOK("sori", STONE, 0, until=0.62), LOOK("pado", "sori", 0, until=0.6), LOOK("sori", "camera", 0.66), LOOK("pado", "camera", 0.7),
   CURVE("sori", 0, torso_pitch=[[0, 10], [0.42, 11], [0.75, 0]], torso_roll=[[0, -4], [0.45, -4], [0.8, 0]])] +
  [{"who": w, "do": "laugh", "at": 0.86 + d, "until": LEN[20] + 0.4, "amp": 0.9} for w, d in (("sori", 0), ("pado", 0.12))],
  [sh(near(0, 2.4, 2.9), "낮은 정면 · 셋이 함께", "마지막 웃음", az=-101, el=9, size=HI(21.6), to_size=HI(20.8), cam="zoom_in")],
  props=[{"prop": "small_stone", "name": "small stone", "pos": STONE, "yaw": 20, "scale": 1.3}])

plan = {"title": "The Walking Rock", "avatars": "assets/avatars_film4", "cast": {"sori": "sori", "pado": "pado", "duru": "duru_rock"}, "heights": True, "acting": True,
        "motion": "smooth", "kids_look": "toon3d", "look": "toon3d", "arm_table": True, "rocks": rocks, "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("lines", len(beats), "shots", N[0], "longest shot %.2f s" % max((b - a) for bt, n in zip(beats, range(1, 21)) for a, b in zip([q["at"] for q in bt["shots"]], [q["at"] for q in bt["shots"][1:]] + [LEN[n]])))
