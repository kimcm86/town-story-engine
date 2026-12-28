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
sys.path.insert(0, os.path.join(W, "bounce", "moves"))
import kidjump as KJ  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "walking_rock")
FPS = 24
TM = json.load(open(os.path.join(CLIP, "timings.json")))
L = TM["lines"]                                    # the words of every beat; who says what: voice_lines.json (audio_tools/dialogue.py makes the voice and the times)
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


def lands(n, who, at, height):
    """when the feet come down from a jump that starts at `at` in line n (on a drawn frame, as moves/rockplay.py does it)"""
    size = {"sori": 0.95, "pado": 0.94}[who]
    return round((T(n) + at + KJ.CROUCH + KJ.air_time(height * size)) * FPS) / FPS - round(T(n) * FPS) / FPS


def talk(who, t0, t1, face="talk", rest="happy"):
    return [F(who, face, round(t0, 3)), F(who, rest, round(t1, 3))]


# Who says which words of a line: (who, first word, last word, face while talking, face after it). The mouths themselves come from lips.json (the
# voice); the faces here give the eyes, the brows and the resting mouth. All other times hang on words (wt, we) or on the length of the line (LEN).
SPEAK = {
    2: [("sori", 0, 3, "joy_open", "happy"), ("sori", 4, 6, "talk", "happy")],
    3: [("pado", 0, 2, "joy_open", "joy_open")],
    5: [("sori", 0, 3, "talk", "wide"), ("pado", 4, 5, "talk", "happy")],
    6: [("pado", 0, 4, "talk", "happy")],
    8: [("pado", 0, 2, "talk", "wide"), ("sori", 3, 5, "talk", "wide"), ("sori", 6, 6, "wide", "wide")],
    9: [("sori", 0, 0, "wide", "wide")],
    13: [("sori", 0, 2, "worried_talk", "concern"), ("pado", 3, 5, "worried_talk", "concern")],
    18: [("sori", 0, 5, "worried_talk", "concern")],
}


def says(n, before=None, nod=False, late=0.0):
    """faces of everybody who talks in line n (nods: core/lipsync.py gives one on every stressed word; nod=True adds more). before {who: face}: until the first word of that friend; left out when they talk from the start"""
    out, seen = [], set()
    for who, a, b, face, rest in SPEAK[n]:
        t0 = wt(n, a)
        if who not in seen and t0 > 0.05 and who in (before or {}):
            out.append(F(who, before[who]))
        out += talk(who, t0, we(n, b) + (late if a == b else 0.0), face, rest)
        seen.add(who)
    if nod:
        out += [ACC(w, n, [k for v, a, b, _, _ in SPEAK[n] if v == w for k in range(a, b + 1)]) for w in sorted(seen) if sum(b - a for v, a, b, _, _ in SPEAK[n] if v == w) > 0]
    return out + [F(w, f) for w, f in (before or {}).items() if w not in seen]


def no(who, t, amp=11):
    """shakes the head: "No!" at t"""
    return CURVE(who, 0, head_turn=[[0, 0], [t - 0.05, 0], [t + 0.10, amp], [t + 0.28, -amp], [t + 0.46, 0.75 * amp], [t + 0.66, 0]])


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


SAID = {16: {"breakfast": "he only asks for it, half asleep"}, 
        18: {"jumped": "Sori says sorry for the jumps of lines 1 and 3"}, 20: {"jump": "the advice: Sori looks at the stone and does not jump"}}
PRE = 0.05


def answer(n):
    """when the second voice of line n starts: the cut to its face, a little before the word"""
    return round(wt(n, next(a for w, a, *_ in SPEAK[n] if w != SPEAK[n][0][0])) - 0.10, 3)


FACE17 = max(we(17, 0) + 0.04, 0.58)                  # line 17: Sori's surprised face ("Duru!"), then he shakes himself, then the three laugh
SHAKE17 = FACE17 + 0.03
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
    faces = set()
    for d in do:                                     # the first frame of a line may lie up to 0.04 s before its start: begin a little earlier
        if d.get("at") == 0 and d["do"] in ("curve", "run", "look_at", "pose"):
            d["at"] = -PRE
            if d["do"] == "curve":
                d["ch"] = {c: [[round(p + PRE, 4) if p > 0 else 0, v] for p, v in ks] for c, ks in d["ch"].items()}
        if d["do"] == "face":                        # two faces at one moment: only one of them is ever seen
            assert (d["who"], round(d["at"], 2)) not in faces, "line %d: two faces of %s at %.2f s" % (n, d["who"], d["at"])
            faces.add((d["who"], round(d["at"], 2)))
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
    "sleep": {"kind": "rock", "at": [2, 3, 0], "wiggles": [["L4w0", 4], ["L7w0", 7], ["L11w0", 11]], "throws": [["L7w2", 0.80, 0.56]], "snores": [["L10w0", 0.56, 0.07], ["L10w1", 0.70, 0.07]],
              "up": "L11w5-0.1", "walk": {"start": "L12w2+0.15", "cycles": 2}, "drum": {"ground": DRUM, "set_down": ["L6w0", "L6w1", "L6w4", 0.42]}},
    "ridge": {"kind": "rock", "line": "ridge", "u": 0.30, "walk": {"beats": ["L14w0", "L14w1", "L14w2"], "first": 4, "cycles": 2}, "snores": [["L14w4e+0.02", 1.0, 0.12]]},
    "wake": {"kind": "wake", "after": "ridge", "pop": "L15w0", "shake": "L17w0+%.3f" % SHAKE17, "yawn": "L16w0-1.05", "yawn1": "L16w0-0.05"},
    "band": {"kind": "awake", "line": "ridge", "u": 0.45, "walk": {"start": "L19w0-1.3", "cycles": 2}},
    "end": {"kind": "awake", "after": "band"},
}
SIT = {"arms": "rest"}

# ================================================================== 1 Boing! Sori jumps on a big round rock!
B(1, {"act": "sleep", "near": {"sori": [-4.6, 0.0, -80]}, "jumps": [JUMP("sori", 0.0, {"rock": [-0.7, 0.2]}, 2.3)]},
  [F("sori", "happy"), LOOK("sori", "ahead", 0, until=0.95), LOOK("sori", "camera", 1.0),
   {"who": "sori", "do": "turn", "yaw": -30, "at": 0.40, "dur": 0.45},
   CURVE("sori", 0, torso_roll=[[0, 0], [1.05, 0], [1.3, 5], [1.65, -5], [2.0, 4], [2.3, 0]], arms_raise=[[0, 0], [1.1, 0], [1.4, 26], [1.4583, 24.5], [1.5, 38.5], [2.2, 20]])],
  [sh(near(-1.2, 0.6, 4.3), "낮은 앞 옆 · 소리가 풀밭에서 바위 위로 크게 뛰어오른다", "첫 1초에 큰 동작과 바위와 북이 다 보인다", az=-35, el=-1, size=HI(15.0), to_size=HI(13.6), cam="zoom_in", over=2.1)])

# ================================================================== 2 "Music time! Best stage ever!" says Sori.
B(2, {"act": "sleep", "riders": {"sori": {"arms": "free"}}},
  says(2) +
  [LOOK("sori", "camera", 0, until=wt(2, 4) - 0.12), LOOK("sori", {"near": [6.0, 2.5]}, wt(2, 4) - 0.10, head=0.38, body=0.1),
   POSE("sori", 0, arms_swing=[12, 12], arms_raise=[48, 48], arms_elbow=[28, 28]),
   POSE("sori", wt(2, 1) - 0.05, dur=0.3, arms_swing=[16, 16], arms_raise=[30, 30], arms_elbow=[55, 55]),
   POSE("sori", wt(2, 3) - 0.10, dur=0.24, arms_swing=[12, 12], arms_raise=[56, 56], arms_elbow=[14, 14]),
   POSE("sori", wt(2, 4) - 0.16, dur=0.26, arms_swing=[18, 40], arms_raise=[10, 48], arms_twist=[0, -20], arms_elbow=[28, 5])] +      # waves Pado over: the hand comes in before the chest twice
  [POSE("sori", round(wt(2, 4) + 0.12 + 0.22 * q, 3), dur=0.22, arms_swing=[18, 36 if q % 2 == 0 else 40], arms_raise=[10, 30 if q % 2 == 0 else 48], arms_twist=[0, 20 if q % 2 == 0 else -20], arms_elbow=[28, 66 if q % 2 == 0 else 5]) for q in range(5)],
  [sh(near(-1.75, -0.4, 4.7), "소리 가까이 · 눈높이, 앞 15도", "신난 얼굴: 여기가 무대다", az=15, el=1, size=HI(6.6), to_size=HI(6.0), cam="zoom_in")])

# ================================================================== 3 Pado jumps up too. Boing, boing!
ROOM = 5                                           # Sori leans aside: room for Pado
T3 = wt(3, 1) + 0.02 - 0.30 - 0.63                # the first landing falls on the first "boing": he is already leaving the grass when we cut to him ("Coming!")
B(3, {"act": "sleep", "riders": {"sori": SIT}, "near": {"pado": [4.7, -1.2, 60]}, "jumps": [dict(JUMP("pado", T3, {"rock": [2.15, 0.3]}, 2.3), spread=0.4)] },
  says(3) + [{"who": "pado", "do": "hop", "at": wt(3, 2) - 0.28, "soft": True, "hop_face": "joy_open"}, LOOK("pado", "ahead", 0, until=T3 + 0.9), LOOK("pado", "camera", T3 + 1.0),
   {"who": "pado", "do": "turn", "yaw": 22, "at": T3 + 0.36, "dur": 0.45},
   F("sori", "happy"), LOOK("sori", "pado", 0, until=1.4), LOOK("sori", "camera", 1.5),
   CURVE("sori", 0, torso_roll=[[0, 0], [0.12, 0], [0.5, ROOM]], head_tilt=[[0, 0], [0.12, 0], [0.5, ROOM]], torso_pitch=[[0, 0], [wt(3, 1), 0], [wt(3, 1) + 0.08, 4], [wt(3, 1) + 0.3, 0]])],
  [sh(near(0.25, 0.2, 3.7), "낮은 앞 · 파도가 반대쪽에서 뛰어올라 통통 두 번", "두 얼굴 사이에 틈이 보인다", az=8, el=-1, size=HI(17.2), to_size=HI(15.6), cam="zoom_in", over=2.0)])

# ================================================================== 4 Wiggle! The rock moves a little.
GASP4 = we(4, 5) + 0.20                             # both at once
B(4, {"act": "sleep", "riders": {"sori": SIT, "pado": SIT}},
  [F("sori", "happy"), F("pado", "happy"), F("sori", "wide", 0.22), F("pado", "wide", 0.34), F("sori", "surprise", GASP4), F("pado", "surprise", GASP4), LOOK("sori", "camera", 0, until=0.35), LOOK("pado", "camera"), LOOK("sori", "prop:rock", 0.4, until=0.85), 
   LOOK("sori", "pado", 0.9)],
  [sh(near(0.15, 0.0, 4.4), "바위 옆면 · 땅 가까이", "흔들리는 바위와 풀, 달랑이는 발", az=-24, el=-1, size=HI(12.8), to_size=HI(12.0))])

# ================================================================== 5 "Did you move?" asks Sori. "No!" says Pado.
B(5, {"act": "sleep", "riders": {"sori": SIT, "pado": SIT}},
  says(5, {"pado": "happy"}) + [LOOK("sori", "pado"), LOOK("pado", "sori", 0.25, until=wt(5, 5) - 0.12), LOOK("pado", "camera", wt(5, 5) - 0.10), no("pado", wt(5, 5), 15)],
  [sh(near(-1.42, -0.5, 4.75), "소리 얼굴 가까이", "묻는 얼굴", az=-6, el=3, size=HI(6.4), to_size=HI(6.0), cam="zoom_in"),
   sh(near(1.55, -0.3, 4.35), "파도 얼굴 가까이", "아니라고 고개를 젓는다", at=answer(5), az=26, el=9, size=HI(6.2), to_size=HI(5.8), cam="zoom_in")])

# ================================================================== 6 They put their drum on the rock.
B(6, {"act": "sleep", "riders": {"sori": {"arms": "hold"}, "pado": {"arms": "hold"}}},
  says(6) + [F("sori", "happy"), LOOK("sori", "camera"), LOOK("pado", "camera"), CURVE("sori", 0, head_nod=[[0, 9], [wt(6, 4), 9], [wt(6, 4) + 0.4, 0]]), CURVE("pado", 0, head_nod=[[0, 2], [wt(6, 2), 6], [wt(6, 4), 6], [wt(6, 4) + 0.4, 0]])],
  [sh(near(0.12, 0.2, 3.9), "위에서 · 네 손이 북을 가운데에 내려놓는다", "손과 북이 주인공", az=0, el=26, size=HI(12.8), to_size=HI(12.0), cam="zoom_in")])

# ================================================================== 7 Wiggle, wiggle! The drum goes boom.
B(7, {"act": "sleep"}, [],
  [sh(near(0, 0, 3.0), "북 아주 가까이 · 북 높이", "아무도 치지 않는데 북이 튄다", az=0, el=6, size=HI(6.0), to_size=HI(5.2), cam="zoom_in")], still_ok=True)

# ================================================================== 8 "Was that you?" "No! Not me!" "Shh...
NO8 = wt(8, 3)
DOWN8 = we(8, 5) + 0.04                             # nobody did it: both slowly look down
SHH = round(wt(8, 6) - 0.12, 3)                     # the cut to Sori: a finger up, beside the mouth
B(8, {"act": "sleep", "riders": {"sori": {"arms": "free"}, "pado": SIT}},
  says(8, {"sori": "wide"}) +
  [LOOK("pado", "sori", 0, until=DOWN8 - 0.05, head=0.45, body=0.2), LOOK("sori", "pado", 0.2, until=DOWN8 - 0.05, head=0.45, body=0.2), LOOK("pado", "prop:drum", DOWN8 + 0.05, head=0.9, body=0.0), LOOK("sori", "prop:drum", DOWN8, until=SHH - 0.24, head=0.9, body=0.0), LOOK("sori", "camera", SHH - 0.22), {"who": "pado", "do": "hide", "at": SHH - 0.02},
   POSE("sori", 0, arms_swing=[20, 20], arms_raise=[8, 8], arms_elbow=[28, 28]), POSE("sori", SHH - 0.14, dur=0.28, arms_swing=[20, 55], arms_raise=[8, 36], arms_twist=[0, 12], arms_elbow=[28, 58]),
   no("sori", NO8, 14), CURVE("pado", 0, head_nod=[[0, 0], [DOWN8 + 0.05, 0], [DOWN8 + 0.45, 8]]), CURVE("sori", 0, head_nod=[[0, 0], [DOWN8, 0], [DOWN8 + 0.38, 8], [SHH - 0.22, 8], [SHH, 0]]),
   CURVE("pado", 0, torso_pitch=[[0, 0], [0.10, 0], [0.42, 6], [we(8, 2) + 0.35, 6], [we(8, 2) + 0.8, 0]], torso_roll=[[0, 0], [0.10, 0], [0.42, -5], [we(8, 2) + 0.35, -5], [we(8, 2) + 0.8, 0]]),
   CURVE("sori", 0, torso_roll=[[0, 0], [0.30, 0], [0.62, -5], [NO8 - 0.12, -5], [NO8 + 0.12, 3], [NO8 + 0.6, 0]], torso_pitch=[[0, 0], [0.30, 0], [0.62, -4], [NO8 - 0.12, -4], [NO8 + 0.10, 5], [NO8 + 0.6, 0]])],
  [sh(near(-0.2, 0, 4.4), "둘 가까이 · 소리 쪽 앞, 눈높이", "이번에는 파도가 묻는다: 5줄의 거울", az=4, el=3, size=HI(11.2), to_size=HI(10.4), cam="zoom_in"),
   sh(near(-1.75, -0.4, 4.7), "소리 얼굴 아주 가까이 · 앞 옆 20도", "쉿! 손가락 하나, 우리에게", at=SHH, az=20, el=2, size=HI(6.0), to_size=HI(5.5), cam="zoom_in")])

# ================================================================== 9 ... listen."
A9 = {"sori": [-3.5, -2.2, 6], "pado": [2.85, -2.3, -6]}      # beside the rock: they bend to it sideways (a bend to the front is not seen from the front), both faces look at us
EAR = {w: dict(torso_roll=26 * k, torso_pitch=10, head_tilt=24 * k) for w, k in (("sori", 1), ("pado", -1))}      # an ear on the rock
H9 = {"sori": 1.9, "pado": 1.7}                        # how high they jump down; we cut to them as they land
J9 = {w: round(q - KJ.CROUCH - KJ.air_time(H9[w] * {"sori": 0.95, "pado": 0.94}[w]), 3) for w, q in (("sori", 0.08), ("pado", 0.16))}
B(9, {"act": "sleep", "on": {"sori": [-2.1, -0.5, 0], "pado": [2.1, -0.5, 0]}, "jumps": [JUMP(w, J9[w], {"near": A9[w][:2]}, H9[w]) for w in ("sori", "pado")], "touch": ["sori", "pado"]},
  says(9) + [F("pado", "wide")] + [{"who": w, "do": "turn", "yaw": A9[w][2], "at": 0.0, "dur": 0.20} for w in A9] +
  [CURVE(w, 0, **{c: [[0, 0], [0.20 + d, 0], [0.60 + d, v]] for c, v in EAR[w].items()}) for w, d in (("sori", 0), ("pado", 0.08))],
  [sh(near(-0.3, -1.0, 3.2), "위에서 비스듬히 · 바위 뒤로 뛰어내려 바위에 귀를 댄다", "무엇을 듣는지 궁금하다", az=5, el=36, size=HI(23.8), to_size=HI(23.0), cam="zoom_in")])

# ================================================================== 10 Snore... snore... Rocks don't snore!
A10 = {"sori": [-3.9, -2.2, 18], "pado": [0.6, -4.0, 2]}
C10 = wt(10, 2) - 0.10                                # his head is up again: now his words
UP10 = wt(10, 1) + 0.30                              # the second snore: the heads come up
EAR10 = {"sori": dict(torso_roll=26, torso_pitch=10, head_tilt=24), "pado": dict(torso_pitch=16, head_nod=-6, head_tilt=-12)}
B(10, {"act": "sleep", "near": A10, "touch": ["sori", "pado"]},
  [F("sori", "wide"), F("pado", "wide"), F("pado", "worried_talk", wt(10, 2)), F("pado", "wide", we(10, 5))] +
  [CURVE(w, 0, **{c: [[0, v], [UP10 - 0.05 + d, v], [UP10 + 0.25 + d, {"torso_pitch": -4, "torso_roll": -7}.get(c, 0)]] for c, v in EAR10[w].items()}) for w, d in (("sori", 0), ("pado", 0.12))] +
  [LOOK("sori", "camera", UP10), LOOK("pado", "camera", UP10 + 0.1)],
  [sh(near(-2.8, -2.0, 3.3), "바위 옆 가까이 · 거의 눈높이", "바위가 숨을 쉰다", az=22, el=14, size=HI(11.2), to_size=HI(10.6), cam="zoom_in"),
   sh(near(0.7, -3.7, 3.9), "파도 얼굴 가까이", "바위가 코를 골아?", at=C10, az=-24, el=4, size=HI(6.4), to_size=HI(6.0), cam="zoom_in")])

# ================================================================== 11 Wiggle, wiggle, wiggle! The rock stands up!
C11 = we(11, 6) + 0.45                               # after the gasp: the feet; line 12 goes on in the same picture
FEET = lambda **k: sh(near(0, 0.8, 1.1), "아주 가까이 · 땅 높이에서 네 발", "바위에 발이 있다! 끝에 한 걸음 나간다", az=38, el=2, size=HI(9.4), **k)
B(11, {"act": "sleep", "near": {"sori": [-3.9, -2.7, -40], "pado": [4.3, -1.2, 50]}},
  [F("sori", "wide"), F("pado", "wide"), F("sori", "surprise", we(11, 6) + 0.05), F("pado", "surprise", we(11, 6) + 0.05), LOOK("sori", "prop:rock"), LOOK("pado", "prop:rock")] +
  [q for w, t, dx, dy in (("sori", 0.50, -0.62, -0.35), ("pado", 0.64, 0.62, -0.15)) for q in
   ({"who": w, "do": "hide", "at": C11 - 0.02}, {"who": w, "do": "hop", "at": t, "soft": True, "height": 0.4, "hop_face": "wide"}, CURVE(w, t, root_x=[[0, 0], [0.08, 0], [0.38, dx]], root_y=[[0, 0], [0.08, 0], [0.38, dy]]))],
  [sh(near(-0.3, -0.4, 3.0), "넓게 · 땅 가까이", "바위 전체가 땅에서 일어난다. 발이 나온다", az=18, el=1, size=HI(25.5)), FEET(at=C11)])

# ================================================================== 12 It has feet! The rock walks away!
B(12, {"act": "sleep"}, [],
  [FEET(name="S%02d" % N[0])], still_ok=True)

# ================================================================== 13 "Come back, rock! That's our drum!"
RUN = lambda who, to, at=0, speed=5.6, **k: dict({"who": who, "do": "run", "to": to, "at": at, "speed": speed, "from": "moving", "through": True}, **k)
REACH = lambda who, at: [POSE(who, at, dur=0.26, arms_swing=[36, 36], arms_raise=[14, 14], arms_elbow=[62, 62]), POSE(who, round(at + 0.24, 3), dur=0.36, arms_swing=[56, 56], arms_raise=[5, 5], arms_elbow=[8, 8])]      # both arms go forward in two steps: no flick (over 57 degrees the engine opens the arms to the sides)
B(13, {"act": "sleep", "near": {"sori": [-7.3, -13.0, 0], "pado": [-3.5, -14.6, 0]}},
  says(13, {"pado": "concern"}, nod=False) +
  [RUN("sori", {"near": [-7.3, 2]}, speed=4.6), RUN("pado", {"near": [-3.5, 2]}, speed=4.8), LOOK("sori", "prop:drum"), LOOK("pado", "prop:drum")] + REACH("sori", 0.0) + REACH("pado", 0.12),
  [sh(near(-6.0, -11.5, 3.2), "앞에서 낮게 · 두 친구가 팔을 뻗고 우리 쪽으로 달려온다", "부르는 두 얼굴, 발까지 다 보인다", az=15, el=7, size=HI(14.4), to_size=HI(14.8), cam="track", to_on={"near": [-5.3, -3.2]}, over=LEN[13] - 0.2)])

# ================================================================== 14 Stomp, stomp, stomp! Then the rock yawns.
C14 = we(14, 4) + 0.02
B(14, {"act": "ridge", "near": {"sori": [1.0, -6.3, 0], "pado": [-1.2, -9.0, 0]}},
  [F("sori", "concern"), F("pado", "concern"), RUN("sori", {"near": [1.0, 6]}, speed=2.2), RUN("pado", {"near": [-1.2, 5]}, speed=2.2), LOOK("sori", "prop:drum"), LOOK("pado", "prop:drum"), {"who": "sori", "do": "hide", "at": C14 - 0.02}, {"who": "pado", "do": "hide", "at": C14 - 0.02}],
  [sh(near(0, -2.3, 3.2), "옆에서 넓게 · 바위를 따라간다", "쿵 쿵 쿵 걸어가는 바위, 튀는 북, 쫓아가는 둘", az=-11, el=8, size=HI(24.8)),
   sh(near(0, 0.3, 2.2), "바위만 · 낮게 가까이, 앞 옆 30도", "크게 부풀었다 꺼진다: 바위가 하품을 한다", at=C14, az=-71, el=7, size=HI(13.0))])

# ================================================================== 15 Pop! Out comes a sleepy green head!
BACK15 = {"sori": [0.9, -4.9, 0], "pado": [-2.4, -5.5, -10]}      # they come running from behind (line 14): small, over his back
A15 = {"sori": [4.6, 7.2, 100], "pado": [4.6, 10.6, 108]}      # line 17: beside his head, across the path from the camera
B(15, {"act": "wake", "near": BACK15},
  [F("sori", "wide"), F("pado", "wide"), F("sori", "surprise", 0.1), F("pado", "surprise", 0.2), F("sori", "wide", 0.9), F("pado", "wide", 1.0), LOOK("sori", "duru"), LOOK("pado", "duru"), LOOK("duru", "camera", 0.85, head=0.6)] +
  [CURVE(w, 0, torso_pitch=[[0, 0], [0.12 + d, -9], [0.6 + d, -5], [1.4, 4]]) for w, d in (("sori", 0), ("pado", 0.08))],
  [sh(near(-0.5, -0.5, 4.0), "앞 옆 37도 · 퐁! 먼지 속에서 졸린 머리가 나온다", "감은 눈, 그리고 하품: 바위가 친구였다", az=-78, el=8, size=HI(19.4), to_size=HI(17.8), cam="zoom_in")])

# ================================================================== 16 "Good morning!" says Duru. "Is it breakfast?"
B(16, {"act": "wake"}, [LOOK("duru", "camera")],
  [sh("duru", "두루 가까이 · 앞, 조금 낮게", "하품 끝, 졸린 눈, 말하는 입", az=-86, size=0.78, height="chest")])

# ================================================================== 17 "Duru! You are our rock!" They all laugh.
C17 = SHAKE17 + 1.02
B(17, {"act": "wake", "near": A15},
  [F("sori", "surprise"), F("pado", "wide"), F("sori", "joy_open", C17 - 0.15), F("pado", "joy_open", C17 - 0.05)] +
  [{"who": w, "do": "laugh", "at": C17 + d, "until": LEN[17] + 0.4, "amp": 1.0} for w, d in (("sori", 0), ("pado", 0.1))] + [LOOK("sori", "duru", 0, head=0.5, body=0.0), LOOK("pado", "duru", 0)],
  [sh(near(4.4, 7.2, 4.0), "소리 얼굴 가까이", "두루잖아!", az=-8, el=3, size=HI(6.8), to_size=HI(6.4), cam="zoom_in"),
   sh(near(0, 1.6, 3.4), "두루 전체 · 젖은 강아지처럼 부르르", "흙이 날아가고 꿀색 등딱지가 나온다", at=FACE17, az=-70, el=7, size=HI(17.5)),
   sh(near(1.6, 6.5, 3.2), "두루 옆에서 · 셋이 함께 웃는다", "우리 바위가 두루였다!", at=C17, az=-26, el=6, size=HI(19.4), to_size=HI(18.6), cam="zoom_in")])

# ================================================================== 18 "Sorry we jumped on you," says Sori.
C18 = round(wt(18, 6) - 0.10, 3)
SORRY = wt(18, 1) - 0.08
B(18, {"act": "wake", "near": {"sori": [4.4, 7.4, 98], "pado": [4.4, 10.9, 100]}},
  says(18, {"pado": "concern"}) + [F("sori", "happy", C18 + 0.05), F("pado", "happy", C18), LOOK("pado", "duru"), LOOK("sori", {"near": [-0.5, 9.4]}, 0, head=0.5, body=0.0), CURVE("sori", 0, head_nod=[[0, -7], [LEN[18], -7]]), {"who": "sori", "do": "hands_together", "at": 0.0, "z": 1.5}] +
  [CURVE(w, 0, torso_pitch=[[0, 0], [SORRY + d, 0], [SORRY + 0.33 + d, 9], [SORRY + 0.8 + d, 9], [SORRY + 1.2 + d, 0]]) for w, d in (("sori", 0), ("pado", 0.12))],
  [sh(near(4.1, 7.2, 3.4), "소리의 앞 옆 · 고개 숙여 사과한다", "진짜 미안한 얼굴", az=-42, el=4, size=HI(8.0), to_size=HI(7.4), cam="zoom_in"),
   sh("duru", "두루 가까이 · 다정한 눈", "괜찮아, 하고 웃는 두루", at=C18, az=-122, size=0.70, height="chest")])

# ================================================================== 19 Now Duru carries the band for everyone!
B(19, {"act": "band", "riders": {"sori": {"arms": "drum"}, "pado": {"arms": "drum"}}},
  [F("sori", "joy_open"), F("pado", "happy"), F("pado", "joy_open", 0.9), F("sori", "happy", 1.2), LOOK("sori", "prop:drum", 0, until=0.4, head=0.3, body=0.0), LOOK("sori", "pado", 0.45, until=1.15, head=0.4, body=0.0), LOOK("sori", "camera", 1.2)],
  [sh(["duru", "sori", "pado"], "넓게 따라감 · 앞, 소리 쪽 조금 위에서", "세 얼굴과 북, 꽃길과 버섯집: 행진", az=-78, el=13, size=0.53, follow=True, face_y=0.36)])

# ================================================================== 20 Always look before you jump!
STONE = {"near": [-2.5, 7.7]}                         # just in front of Sori
UP20 = round(0.55 * LEN[20], 2)                       # Sori has looked: up again, and they laugh
B(20, {"act": "end", "near": {"sori": [-3.2, 5.4, -14], "pado": [3.2, 5.4, 8]}},
  [F("sori", "happy"), F("pado", "happy"), F("sori", "joy_open", UP20 + 0.05), F("pado", "joy_open", UP20 + 0.17), LOOK("sori", STONE, 0, until=UP20 - 0.19, head=0.4, body=0.0), LOOK("pado", "sori", 0, until=UP20 - 0.2), LOOK("sori", "camera", UP20 - 0.15), LOOK("pado", "camera", UP20 - 0.1),
   CURVE("sori", 0, torso_pitch=[[0, 23], [UP20 - 0.35, 23], [UP20, 0]])] +
  [{"who": w, "do": "laugh", "at": UP20 + 0.05 + d, "until": LEN[20] + 0.4, "amp": 0.9} for w, d in (("sori", 0), ("pado", 0.12))],
  [sh(near(0, 3.6, 2.5), "낮은 정면 · 셋이 함께", "마지막 웃음", az=-101, el=9, size=HI(17.8), to_size=HI(17.2), cam="zoom_in")],
  props=[{"prop": "small_stone", "name": "small stone", "pos": STONE, "yaw": 20, "scale": 2.0}])

plan = {"title": "The Walking Rock", "avatars": "assets/avatars_film4", "cast": {"sori": "sori", "pado": "pado", "duru": "duru_rock"}, "heights": True, "acting": True,
        "motion": "smooth", "lips": "lips.json", "kids_look": "toon3d", "look": "toon3d", "arm_table": True, "rocks": rocks, "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("lines", len(beats), "shots", N[0], "longest shot %.2f s" % max((b - a) for bt, n in zip(beats, range(1, 21)) for a, b in zip([q["at"] for q in bt["shots"]], [q["at"] for q in bt["shots"][1:]] + [LEN[n]])))
