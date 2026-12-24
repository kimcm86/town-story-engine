"""Plan of film 2, "One Sled, Three Friends" (bounce/clips/one_sled).

    python3 studio/reviews/one_sled/mkplan.py     -> bounce/clips/one_sled/plan.json

One beat per script line (20), all on kids_snow_hill. The camera side is +y. The sled run comes down from near the
top (18.95, -30.38, z 5.26) to the yard; the ride ends at REST (8, -3). The snowman stands at SNOW, west of the
yard. Friends: tavi (fox, slid first), pipo (chick, goes first in the end), miso (cat).
Seats: pipo 1 (front), miso 2, tavi 3 (longest muzzle sits last).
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

# ---- the sled run (STORY_PIPELINE 8, "Sled"): x, y, z, pitch from near the top down to the flat
RUN = [(18.95, -30.38, 5.26, -16.1), (17.9, -27.75, 4.38, -19.0), (16.85, -25.12, 3.39, -20.2),
       (15.8, -22.5, 2.37, -20.0), (14.75, -19.88, 1.41, -18.2), (13.7, -17.25, 0.64, -13.5),
       (12.65, -14.62, 0.23, -4.1), (11.6, -12.0, 0.05, 0.0)]
RY = 21.8                                      # yaw of the run (nose down the hill)
REST = (8.0, -3.0)                             # sled_end
FR = 1 / 24.0


def fwd(yaw):
    return (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))


def rgt(yaw):
    return (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))


def loc(c, yaw, x, y):
    """Prop-frame (x right, y ahead) -> world."""
    f, r = fwd(yaw), rgt(yaw)
    return [round(c[0] + x * r[0] + y * f[0], 2), round(c[1] + x * r[1] + y * f[1], 2)]


def hill(r):
    """Run coordinate r (studs up the hill from the foot, RUN[6]) -> (x, y, z)."""
    pts = [(2.83 * k, RUN[6 - k]) for k in range(7)]
    if r <= 0:
        u = fwd(RY)
        return (RUN[6][0] - r * u[0], RUN[6][1] - r * u[1], max(0.05, 0.23 + r * 0.064))
    if r >= pts[-1][0]:
        u = fwd(RY)
        d = r - pts[-1][0]
        return (RUN[0][0] - d * u[0], RUN[0][1] - d * u[1], RUN[0][2] + 0.26 * d)
    k = int(r / 2.83)
    a, b = pts[k][1], pts[k + 1][1]
    q = (r - pts[k][0]) / 2.83
    return tuple(a[i] + (b[i] - a[i]) * q for i in range(3))


SEAT = {1: 2.6, 2: -0.1, 3: -3.55}             # propinfo "sled" seats (y in the sled frame)
RIDE = dict(pipo=1, miso=2, tavi=3)
N = [0]


def sh(on, ko, at=0, **k):
    N[0] += 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": ""}
    d.update(k)
    return d


def pt(p):
    return {"x": round(p[0], 2), "y": round(p[1], 2)}


F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
LOOK = lambda who, tg, at=0, **k: dict({"who": who, "do": "look_at", "target": tg, "at": at}, **k)
POSE = lambda who, pose, at=0, **k: dict({"who": who, "do": "pose", "pose": pose, "at": at}, **k)
ALL = ("tavi", "pipo", "miso")


def talk(who, t0, t1, why, rest="happy"):
    """An open mouth has a reason and an end."""
    return [F(who, "talk", t0), F(who, rest, t1)], [who, "talk", t0, t1, why]


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_snow_hill", "life": [0, 0], "place": place, "do": do, "shots": shots,
         "props": list(props)}
    b.update(kw)
    return b


def sled(pos, yaw, z=0.05, pitch=0.0, kind="sled", **k):
    """A sled that lies still (a constant path, so that it can be tipped on the hill)."""
    d = {"prop": kind, "name": "sled", "pos": [pos[0], pos[1], z], "yaw": yaw}
    if pitch:
        d["path"] = [[0.0, pos[0], pos[1], yaw, z, pitch], [9.0, pos[0], pos[1], yaw, z, pitch]]
    d.update(k)
    return d


SNOW = (-15.0, -6.5)
SNOWMAN = {"prop": "snowman", "name": "snowman", "pos": [SNOW[0], SNOW[1], 0], "yaw": -70}
Y0 = 50.0                                      # the sled after tavi's ride: three-quarters to the camera
C0 = REST
C5, Y5 = (7.2, -2.4), 95.0                     # the sled in the tug: broadside, nose to the west
TUG = dict(pipo=[1.3, -1.6, -100], miso=[13.7, -2.6, 95], tavi=[7.4, -5.2, 5])
WAIT = dict(pipo=[2.9, -5.2, -45], miso=[14.3, -6.6, 50])     # beside the place where the sled stops
SLID = (-7.85, -6.3)                           # where the empty sled stops, nose at the snowman
YS = 99.0
beats = []

# ---- 0 Whoosh! Tavi slides down the snowy hill!
p0 = [[round(0.125 * k, 4), x, y, RY, z, pi] for k, (x, y, z, pi) in enumerate(RUN)]
p0 += [[1.5, 9.4, -6.3, 30.0, 0.05, 0], [1.875, C0[0], C0[1], Y0, 0.05, 0]]
beats.append(B(0, dict(tavi=[RUN[0][0], RUN[0][1], RY], **WAIT),
               [{"who": "tavi", "do": "sit", "on": "sled2", "seated": True, "at": 0}, F("tavi", "joy_open", 0),
                POSE("tavi", {"arms.raise": [60, 60]}, 0.02, keep=True),
                POSE("tavi", {"arms.raise": [20, 20]}, 1.9, keep=True),
                F("pipo", "happy"), F("miso", "happy"), LOOK("pipo", "tavi", 0), LOOK("miso", "tavi", 0),
                {"who": "pipo", "do": "hop", "at": 1.55}, F("pipo", "happy", 1.62)],
               [sh("tavi", "타비 정면 비스듬히 · 내려오는 썰매를 따라가며 줌아웃", cam="zoom_out", size=0.36, to_size=0.18,
                   az=4, el=7, follow=True, pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [dict(sled(RUN[0][:2], RY, RUN[0][2]), path=p0, smooth=True, **{"from": "moving"})],
               mouths=[["tavi", "joy_open", 0, "end", "laughs all the way down"]],
               feel="신난다!", act_ko="타비가 썰매를 타고 언덕을 쌩 내려와 마당에서 옆으로 미끄러지며 멈춘다. 피포와 미소가 기다리며 본다"))

# ---- 1 "Again, again!" laughs Tavi.
d, m = talk("tavi", 0, "w2", "says: Again, again!", rest="joy_open")
beats.append(B(1, dict(tavi=[C0[0], C0[1], Y0], **WAIT),
               [{"who": "tavi", "do": "sit", "on": "sled2", "seated": True, "at": 0}] + d +
               [F("tavi", "happy", "w3+0.3"),
                POSE("tavi", {"arms.raise": [78, 78]}, 0.05, keep=True), POSE("tavi", {"arms.raise": [40, 40]}, "w1-0.05", keep=True),
                POSE("tavi", {"arms.raise": [78, 78]}, "w1+0.12", keep=True), POSE("tavi", {"arms.raise": [0, 0]}, "w3", keep=True),
                F("pipo", "happy"), F("miso", "happy"),
                LOOK("pipo", "prop:sled", "w2"), LOOK("miso", "prop:sled", "w2+0.15"),
                LOOK("tavi", "pipo", "w2", then="miso", until="w3")],
               [sh("tavi", "타비 가슴 위 · 조금 낮게 · 천천히 줌인", cam="zoom_in", size=0.47, to_size=0.52, side=-0.06, az=8, el=3,
                   pass_by=True, ok=["EDGE", "BLOCK"])],
               [sled(C0, Y0)],
               mouths=[m, ["tavi", "joy_open", "w2", "w3+0.3", "laughs"]],
               feel="또 타고 싶어!", act_ko="타비가 썰매에 앉은 채 두 팔을 번쩍 들고 \"또, 또!\" 하며 웃는다"))

# ---- 2 But there is only one sled.
beats.append(B(2, dict(tavi=[C0[0], C0[1], Y0], **WAIT),
               [{"who": "tavi", "do": "sit", "on": "sled2", "seated": True, "at": 0}, F("tavi", "happy"),
                F("pipo", "happy"), F("miso", "happy"),
                {"who": "pipo", "do": "focus", "on": "prop:sled", "at": 0},
                {"who": "pipo", "do": "lean_in", "to": [C0[0], C0[1]], "at": "w3", "face": "wide"},
                {"who": "miso", "do": "lean_in", "to": [C0[0], C0[1]], "at": "w3+0.2", "face": "wide"},
                LOOK("tavi", "pipo", "w2", then="miso", until="w4"),
                {"who": "tavi", "do": "worry", "at": "w4", "hands": False}],
               [sh(pt((C0[0], C0[1] - 0.3)), "셋과 썰매 한 화면 · 조금 위에서 · 가운데 썰매 하나", size=0.2, height="high", az=24, el=16,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [sled(C0, Y0)], mouths=[],
               feel="어, 썰매가 하나뿐이네", act_ko="피포와 미소가 양쪽에서 썰매 쪽으로 몸을 기울여 본다. 타비는 둘을 번갈아 보고 조금 걱정한다"))

# ---- 3 "My turn!" says Pipo.
Y3, C3 = 72.0, (7.6, -2.7)
d, m = talk("pipo", 0, "w2", "says: My turn!", rest="determined")
beats.append(B(3, dict(tavi=[C0[0], C0[1], Y0], pipo=TUG["pipo"], miso=WAIT["miso"]),
               [{"who": "tavi", "do": "sit", "on": "sled2", "seated": True, "at": 0}, F("tavi", "wide"),
                LOOK("tavi", "pipo", 0), F("miso", "wide"), LOOK("miso", "pipo", 0.1)] + d +
               [POSE("pipo", {"arms.swing": [62, 62], "torso.pitch": 8}, 0.02, keep=True),
                POSE("pipo", {"arms.swing": [48, 48], "torso.pitch": -12}, 0.3, keep=True),
                LOOK("pipo", "tavi", 0)],
               [sh("pipo", "피포 가슴 위 · 썰매 앞머리를 잡아당김", size=0.42, az=-42, el=4, pass_by=True, ok=["EDGE", "BLOCK"])],
               [dict(sled(C0, Y0), path=[[0.0, C0[0], C0[1], Y0, 0.05, 0], [0.25, C0[0], C0[1], Y0, 0.05, 0],
                                         [0.625, C3[0], C3[1], Y3, 0.05, 0], [9, C3[0], C3[1], Y3, 0.05, 0]], smooth=True)],
               mouths=[m], feel="내 차례야!", act_ko="피포가 썰매 앞머리를 두 손으로 잡고 몸을 뒤로 젖혀 당긴다. 썰매가 피포 쪽으로 돌아간다"))

# ---- 4 "No, my turn!" says Miso.
d, m = talk("miso", 0, "w3", "says: No, my turn!", rest="determined")
beats.append(B(4, dict(tavi=[C3[0], C3[1], Y3], pipo=TUG["pipo"], miso=TUG["miso"]),
               [{"who": "tavi", "do": "sit", "on": "sled2", "seated": True, "at": 0}, F("tavi", "worried"),
                LOOK("tavi", "miso", 0), F("pipo", "determined"), LOOK("pipo", "miso", 0.1),
                POSE("pipo", {"arms.swing": [48, 48], "torso.pitch": -12}, 0, keep=True)] + d +
               [POSE("miso", {"arms.swing": [62, 62], "torso.pitch": 8}, 0.02, keep=True),
                POSE("miso", {"arms.swing": [48, 48], "torso.pitch": -12}, 0.45, keep=True),
                LOOK("miso", "pipo", 0)],
               [sh("miso", "미소 가슴 위 · 썰매 꼬리를 잡아당김", size=0.42, az=42, el=4, pass_by=True, ok=["EDGE", "BLOCK"])],
               [dict(sled(C3, Y3), path=[[0.0, C3[0], C3[1], Y3, 0.05, 0], [0.375, C3[0], C3[1], Y3, 0.05, 0],
                                         [0.75, C5[0], C5[1], Y5, 0.05, 0], [9, C5[0], C5[1], Y5, 0.05, 0]], smooth=True)],
               mouths=[m], feel="아니야, 내 차례야!", act_ko="미소가 썰매 꼬리를 잡아당긴다. 썰매가 다시 돌아간다. 가운데 타비는 난처하다"))

# ---- 5 Pull, pull, pull! Everyone pulls.
BACK = {"arms.swing": [46, 46], "torso.pitch": -14}
FRONT = {"arms.swing": [60, 60], "torso.pitch": 4}
do5 = [F(w, "determined") for w in ALL]
for who, off in (("pipo", 0.0), ("miso", 0.06), ("tavi", 0.03)):
    do5 += [POSE(who, FRONT, 0, keep=True)]
    for k, w in enumerate(("w0", "w1", "w2", "w3", "w4")):
        do5 += [POSE(who, BACK, "%s+%.2f" % (w, off), keep=True), POSE(who, FRONT, "%s+%.2f" % (w, off + 0.17), keep=True)]
do5 += [LOOK("pipo", "miso", 0), LOOK("miso", "pipo", 0), LOOK("tavi", "prop:sled", 0)]
wig = [[0.0, C5[0], C5[1], Y5, 0.05, 0]]
for k, (t, dx, dy, dyaw) in enumerate(((0.0, -0.35, 0.0, -3), (0.292, 0.35, 0.05, 3), (0.625, 0.0, -0.3, 0),
                                       (1.0, -0.4, 0.1, -4), (1.458, 0.4, -0.1, 4))):
    wig += [[round(t + 0.125, 3), C5[0] + dx, C5[1] + dy, Y5 + dyaw, 0.05, 0]]
wig += [[1.875, C5[0], C5[1], Y5, 0.05, 0]]
beats.append(B(5, dict(TUG), do5,
               [sh(pt((C5[0], C5[1] - 0.6)), "셋이 썰매를 서로 당김 · 조금 위 비스듬히", size=0.2, height="high", az=-24, el=15,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"]),
                sh("tavi", "낮게 다가가서 · 힘주는 타비 얼굴", at="w3", size=0.44, az=4, el=1,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [dict(sled(C5, Y5), path=wig, smooth=True)], mouths=[],
               contacts=[], still_ok=True,
               feel="내 거야, 내 거야!", act_ko="피포는 앞머리, 미소는 꼬리, 타비는 가운데 뒤에서 썰매를 당긴다. \"당겨\" 할 때마다 한 번씩 젖힌다. 썰매가 이리저리 흔들린다"))

# ---- 6 Oops! The sled slides away all by itself!
u6 = ((SLID[0] - C5[0]), (SLID[1] - C5[1]))
D6 = math.hypot(*u6)
at6 = lambda q: (C5[0] + u6[0] * q, C5[1] + u6[1] * q)
T6 = TM["times"][39][0] - TM["times"][31][0]          # length of beat 6 (Oops .. It)
q_cut = 0.5
do6 = []
for who, t in (("pipo", 0.05), ("miso", 0.1), ("tavi", 0.16)):
    do6 += [POSE(who, BACK, 0, keep=True), F(who, "determined", 0), F(who, "surprise", t),
            {"who": who, "do": "backwards", "dist": 1.3, "dur": 0.3, "at": t},
            {"who": who, "do": "sit", "on": "floor", "at": t + 0.24},
            F(who, "wide", "w2"), LOOK(who, "prop:sled", 0.6),
            {"who": who, "do": "stand", "at": "w4+%.2f" % (t * 2), "face": "worried"}]
beats.append(B(6, dict(TUG), do6,
               [sh(pt((C5[0] + 0.9, C5[1] - 1.0)), "셋이 엉덩방아 · 썰매가 쏙 빠져나감 · 조금 위", size=0.16, height="high", az=-12, el=15,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"]),
                sh("prop:sled", "혼자 미끄러지는 빈 썰매를 옆에서 따라감", at="w2", cam="track_side", size=0.085, az=22, el=9,
                   follow=True, pass_by=True, ok=["EDGE", "BLOCK", "TINY", "BACK"])],
               [dict(sled(C5, Y5), path=[[0.0, C5[0], C5[1], Y5, 0.05, 0], [0.125, C5[0], C5[1], Y5, 0.05, 0],
                                         [0.75, at6(0.12)[0], at6(0.12)[1], YS, 0.05, 0],
                                         [round(round(T6 * 24) / 24.0, 4), at6(q_cut)[0], at6(q_cut)[1], YS, 0.05, 0]],
                     smooth=True, through=True)],
               mouths=[[w, "surprise", 0, "w2", "Oops: the sled slips out of their hands"] for w in ALL],
               feel="앗! 놓쳤다!", act_ko="셋이 한꺼번에 손을 놓쳐 엉덩방아를 찧는다. 빈 썰매가 서쪽으로 혼자 미끄러져 간다. 셋이 눈이 커져서 본다"))

# ---- 7 It slides, slides, slides, right to the snowman.
AZG = 46.0                                     # the camera of beats 8-10: the three stand side by side for it
G8 = (0.0, -1.4)                               # pipo (west end, nearest the sled), then tavi, then miso
_p = (math.cos(math.radians(AZG)), math.sin(math.radians(AZG)))
GAP = 4.2
GRP = dict(pipo=[G8[0], G8[1], 80], tavi=[round(G8[0] + GAP * _p[0], 2), round(G8[1] + GAP * _p[1], 2), 84],
           miso=[round(G8[0] + (2 * GAP + 0.6) * _p[0], 2), round(G8[1] + (2 * GAP + 0.6) * _p[1], 2), 88])      # where they stop, looking after it
SAT = dict(pipo=[G8[0], G8[1], -100], miso=[15.0, -2.5, 95], tavi=[7.4, -6.5, 5])    # on their bottoms after the plop
do7 = []
for who, t, verb, v in (("tavi", 0.1, "run", 4.2), ("miso", 0.0, "run", 5.0)):
    do7 += [F(who, "worried", 0), {"who": who, "do": verb, "to": GRP[who][:2], "at": t, "speed": v, "start": "stand"},
            LOOK(who, "prop:sled", 0)]
do7 += [F("pipo", "worried", 0), LOOK("pipo", "prop:sled", 0), {"who": "pipo", "do": "turn", "yaw": GRP["pipo"][2], "dur": 0.5, "at": 0.2}]
beats.append(B(7, {w: SAT[w] for w in ALL}, do7,
               [sh("prop:sled", "빈 썰매를 앞에서 따라감 · 뒤에 셋이 일어남", cam="track_front", size=0.09, az=YS - 24, el=9,
                   follow=True, pass_by=True, ok=["EDGE", "BLOCK", "TINY", "BACK"]),
                sh(pt((SNOW[0] + 3.2, SNOW[1] + 0.4)), "눈사람 앞 · 썰매가 미끄러져 와서 멈춤", at="w4", size=0.26, az=38, el=6,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY", "BACK"])],
               [dict(sled(at6(q_cut), YS), path=[[0.0, at6(q_cut)[0], at6(q_cut)[1], YS, 0.05, 0],
                                                 [2.5, SLID[0], SLID[1], YS, 0.05, 0]], smooth=True, **{"from": "moving"}),
                SNOWMAN], mouths=[], still_ok=True,
               feel="어어, 저기까지 가네...", act_ko="빈 썰매가 쭉 미끄러져 눈사람 바로 앞에서 멈춘다. 뒤에서 셋이 일어나 몇 걸음 따라오다 멈춘다"))

# ---- 8 Now nobody can slide.
beats.append(B(8, dict(GRP),
               [F("pipo", "sad"), F("tavi", "worried"), F("miso", "worried")] +
               [LOOK(w, "prop:sled", 0) for w in ALL] +
               [{"who": "tavi", "do": "worry", "at": 0.1}, LOOK("miso", "tavi", "w1+0.2"), LOOK("tavi", "pipo", "w2")],
               [sh(pt(GRP["tavi"]), "셋의 얼굴 · 시무룩 · 가슴 위", size=0.24, az=AZG, el=4, pass_by=True, ok=["EDGE", "BLOCK"])],
               [sled(SLID, YS), SNOWMAN], mouths=[], still_ok=True,
               not_shown={"slide": "the sled they slide on has gone away to the snowman; the three stand without it"},
               feel="이제 아무도 못 타...", act_ko="셋이 나란히 서서 멀리 간 썰매를 본다. 어깨가 처진다"))

# ---- 9 Pipo sits down and feels sad.
beats.append(B(9, dict(GRP),
               [F("pipo", "sad"), {"who": "pipo", "do": "sit", "on": "floor", "at": "w1-0.1", "face": "sad"},
                POSE("pipo", {"head.nod": 14}, "w4", keep=True),
                F("tavi", "worried"), F("miso", "worried"), LOOK("tavi", "pipo", "w1"), LOOK("miso", "pipo", "w1+0.2")],
               [sh("pipo", "피포 크게 · 조금 위에서 · 천천히 줌인", cam="zoom_in", size=0.44, to_size=0.52, side=-0.17, height="high", az=AZG + 6, el=14,
                   pass_by=True, ok=["EDGE", "BLOCK"])],
               [sled(SLID, YS), SNOWMAN], mouths=[], still_ok=True,
               feel="속상해...", act_ko="피포가 눈 위에 털썩 앉아 고개를 숙인다. 타비와 미소가 피포를 본다"))

# ---- 10 "Sorry, Pipo," says Tavi. "You go first."
d1, m1 = talk("tavi", 0, "w2", "says: Sorry, Pipo", rest="concern")
d2, m2 = talk("tavi", "w4", "w6+0.5", "says: You go first")
beats.append(B(10, dict(GRP),
               [{"who": "pipo", "do": "sit", "on": "floor", "seated": True, "at": 0}, F("pipo", "sad"),
                F("miso", "concern"), LOOK("miso", "pipo", 0)] + d1 + d2 +
               [{"who": "tavi", "do": "lean_in", "to": "pipo", "at": 0.05}, LOOK("tavi", "pipo", 0),
                LOOK("pipo", "tavi", "w1"), F("pipo", "wide", "w5"),
                {"who": "tavi", "do": "reach", "to": "pipo", "at": "w4-0.1", "until": "w6+0.3", "amount": 0.6},
                {"who": "pipo", "do": "stand", "at": "w5+0.1"},
                F("pipo", "happy", "w6+0.3"), F("miso", "happy", "w6"), {"who": "miso", "do": "nod", "at": "w6+0.1"}],
               [sh(pt(((GRP["pipo"][0] + GRP["tavi"][0]) / 2, (GRP["pipo"][1] + GRP["tavi"][1]) / 2)), "타비와 피포 · 타비가 몸을 숙여 손을 내밂", size=0.36, side=0.04, az=AZG + 2, el=6,
                   pass_by=True, ok=["EDGE", "BLOCK"]),
                sh("pipo", "피포 얼굴 · 일어나며 밝아짐", at="w5+0.1", size=0.44, side=-0.13, az=AZG + 8, el=3, pass_by=True, ok=["EDGE", "BLOCK"])],
               [sled(SLID, YS), SNOWMAN], mouths=[m1, m2], still_ok=True,
               feel="미안해. 네가 먼저 타", act_ko="타비가 피포에게 몸을 숙여 사과하고, 손을 내밀어 일으켜 준다. 피포 얼굴이 밝아진다. 미소가 끄덕인다"))

# ---- 11 They all pull the sled up the hill.
SPOT = dict(pipo=(-1.6, 6.55, "r"), miso=(1.6, 6.55, "l"), tavi=(-1.6, 9.85, "r"))     # propinfo sled_pull pull_spots
LEAD = 0.9                                     # tavi walks this much further ahead (big heads: 3.3 apart overlapped)
C11 = (-4.5, -6.2)
H11 = (RUN[6][0] - C11[0], RUN[6][1] - C11[1])
Y11 = math.degrees(math.atan2(-H11[0], H11[1]))
V11 = float(os.environ.get("V11", 2.6))


def pull(c, yaw, v, T, climb=None, moving=True):
    """The three on the rope: places and walks (the sled is towed by tavi)."""
    place, do = {}, []
    f = fwd(yaw)
    for who, (sx, sy, hand) in SPOT.items():
        p = loc(c, yaw, sx - (0.3 if who == "tavi" else 0.0), sy + (LEAD if who == "tavi" else 0.0))
        place[who] = p + [round(yaw, 1)]
        if climb:
            do += [{"who": who, "do": "climb", "to": round(climb[who][0], 2), "dur": 0, "at": 0},
                   {"who": who, "do": "climb", "to": round(climb[who][1], 2), "at": 0.01}]
        w = {"who": who, "do": "walk", "to": [round(p[0] + f[0] * v * T, 2), round(p[1] + f[1] * v * T, 2)], "at": 0.02,
             "speed": v, "lean": 9, "through": True}
        if moving:
            w["from"] = "moving"
        do += [w, {"who": who, "do": "grab", "z": 1.19, "hand": hand, "at": 0.0}, F(who, "happy")]
    return place, do


pl, do = pull(C11, Y11, V11, 1.6)
beats.append(B(11, pl, do + [LOOK("pipo", "miso", 0.3), LOOK("miso", "pipo", 0.5), LOOK("tavi", "ahead", 0)],
               [sh("pipo", "셋이 줄을 잡고 썰매를 끎 · 앞에서 비스듬히 · 뒤에 눈사람", cam="track_front", size=0.27, az=round(Y11 + 62, 1), height="high", el=15,
                   follow=True, pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [{"prop": "sled_pull", "name": "sled", "pos": [C11[0], C11[1], 0.05], "yaw": round(Y11, 1), "tow": "tavi"},
                SNOWMAN], mouths=[], contacts=[["pipo", "miso", -1.0, "end"]], sun_az=round(Y11 + 62 - 38, 1),
               feel="같이 끌자!", act_ko="셋이 한 줄을 잡고 썰매를 언덕 쪽으로 끌고 간다. 타비가 앞, 피포와 미소가 나란히"))

# ---- 12 Pull, pull, pull! Together, it is easy!
YU = RY + 180.0 - 360.0                        # facing up the hill
R0, V12, T12 = 2.83, 2.6, 2.64
cl = {}
for who, (sx, sy, hand) in SPOT.items():
    k = 0.93                                   # the snow is 7 % lower 1.6 studs beside the middle of the run
    cl[who] = (hill(R0 + sy)[2] * k, hill(R0 + sy + V12 * T12)[2] * k)
h0 = hill(R0)
pl, do = pull(h0[:2], YU, V12, T12, climb=cl)
for who, off in (("tavi", 0.0), ("pipo", 0.05), ("miso", 0.1)):
    for w in ("w0", "w1", "w2"):
        do += [POSE(who, {"torso.pitch": 16}, "%s+%.2f" % (w, off)), POSE(who, {"torso.pitch": 6}, "%s+%.2f" % (w, off + 0.16))]
do += [F(w, "joy_open", "w3") for w in ALL] + [F(w, "happy", "w6+0.45") for w in ALL]
do += [LOOK("pipo", "miso", "w3"), LOOK("miso", "pipo", "w3+0.1"), LOOK("tavi", "ahead", 0)]
beats.append(B(12, pl, do,
               [sh("miso", "언덕 위에서 내려다봄 · 셋이 힘을 모아 올라옴", cam="track_front", size=0.26, az=round(YU + 60, 1), height="high", el=18,
                   follow=True, pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [{"prop": "sled_pull", "name": "sled", "pos": [h0[0], h0[1], round(h0[2], 2)], "yaw": round(YU, 1), "tow": "tavi",
                 "pitch": 19}], mouths=[[w, "joy_open", "w3", "w6+0.45", "Together it is easy: they laugh"] for w in ALL],
               contacts=[["pipo", "miso", -1.0, "end"]], sun_az=round(YU + 60 - 38, 1),
               feel="같이 하니까 쉽다!", act_ko="비탈에서 셋이 \"당겨\"에 맞춰 몸을 숙여 끈다. 썰매가 쑥쑥 올라온다. 서로 보며 웃는다"))

# ---- the sled at the top, ready (beats 13-15)
TOP = RUN[0]


def seat_xy(c, yaw, n):
    return loc(c, yaw, 0.0, SEAT[n])


def beside(n, side, d=2.1):
    """Standing on the hill beside seat n (side +1 = the sled's right); n may be a y in the sled frame."""
    sy = SEAT.get(n, n)
    p = loc(TOP[:2], RY, side * d, sy)
    r = 17.0 - sy
    return p + [RY], round(hill(r)[2] * 0.91, 2)


def stand_top(who, n, side, d=2.1, yaw=None):
    p, z = beside(n, side, d)
    if yaw is not None:
        p[2] = yaw
    return p, [{"who": who, "do": "climb", "to": z, "dur": 0, "at": 0}]


TOPSLED = sled(TOP[:2], RY, TOP[2], TOP[3])
pp, cp = stand_top("pipo", 1, -1, 1.5)
pm, cm = stand_top("miso", -1.3, 1, 2.6, yaw=RY - 60)        # level with their own seats, a step away from the sled
ptv, ct = stand_top("tavi", -4.9, 1, 2.4, yaw=RY - 50)
beats.append(B(13, dict(pipo=pp, miso=pm, tavi=ptv),
               cp + cm + ct + [F(w, "happy") for w in ALL] +
               [{"who": "pipo", "do": "sit", "on": "sled1", "at": 0.1}, LOOK("pipo", "ahead", 0),
                LOOK("pipo", "miso", "w6-0.15"), F("pipo", "wide", "w7"),
                LOOK("miso", "pipo", 0), LOOK("tavi", "pipo", 0)],
               [sh(pt(seat_xy(TOP[:2], RY, 2)), "언덕 꼭대기 · 피포가 썰매 맨 앞에 앉아 뒤를 돌아봄 · 뒤에 미소와 타비", size=0.24, height="high", az=RY - 26, el=13,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [TOPSLED], mouths=[], still_ok=True,
               feel="내가 먼저! 어? 뒤에 자리가...", act_ko="피포가 썰매 맨 앞자리에 앉는다. 그리고 뒤를 돌아본다. 뒤에 긴 빈자리가 있다"))

# ---- 14 "Look!" says Pipo. "Room for three!"
d1, m1 = talk("pipo", 0, "w1", "says: Look!", rest="joy_open")
d2, m2 = talk("pipo", "w3", "w5+0.5", "says: Room for three!")
s3 = seat_xy(TOP[:2], RY, 3)
beats.append(B(14, dict(pipo=seat_xy(TOP[:2], RY, 1) + [RY], miso=pm, tavi=ptv),
               cm + ct + [{"who": "pipo", "do": "sit", "on": "sled1", "seated": True, "at": 0}] + d1 + d2 +
               [F("pipo", "happy", "w1"), {"who": "pipo", "do": "point", "xy": s3, "at": 0.05},
                LOOK("pipo", "miso", 0, then="tavi", until="w3"),
                F("miso", "wide", "w3"), F("tavi", "wide", "w3+0.15"), F("miso", "happy", "w5+0.3"), F("tavi", "happy", "w5+0.4"),
                LOOK("miso", "prop:sled", "w3"), LOOK("tavi", "prop:sled", "w3+0.1"),
                {"who": "miso", "do": "nod", "at": "w5+0.2"}],
               [sh(pt(loc(TOP[:2], RY, 0.6, -0.4)), "위에서 내려다봄 · 긴 썰매의 빈자리 둘 · 피포가 가리킴", size=0.25, height="high", az=58, el=30,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY", "BACK"])],
               [TOPSLED], mouths=[m1, m2], still_ok=True,
               not_shown={"room": "room = the two empty seats on the sled, which the picture shows"},
               feel="봐! 셋이 탈 수 있어!", act_ko="피포가 뒤의 빈자리를 가리키며 외친다. 미소와 타비가 빈자리를 보고 눈이 커지고, 미소가 폴짝 뛴다"))

# ---- 15 Squeeze, squeeze, squeeze! One, two, three friends!
pm2, cm2 = stand_top("miso", 2, 1, 1.5)
pt2, ct2 = stand_top("tavi", 3, 1, 1.5)
do15 = cm + ct + [{"who": "pipo", "do": "sit", "on": "sled1", "seated": True, "at": 0},
                  {"who": "miso", "do": "sit", "on": "sled2", "at": 0.05}, {"who": "tavi", "do": "sit", "on": "sled3", "at": "w1-0.1"}]
do15 += [F(w, "happy") for w in ALL]
for who, w in (("pipo", "w3"), ("miso", "w4"), ("tavi", "w5")):
    do15 += [POSE(who, {"rarm.raise": 80}, w, keep=True), POSE(who, {"rarm.raise": 0}, w + "+0.5", keep=True)]
do15 += [LOOK(w, "ahead", "w3") for w in ALL]
beats.append(B(15, dict(pipo=seat_xy(TOP[:2], RY, 1) + [RY], miso=pm, tavi=ptv), do15,
               [sh(pt(seat_xy(TOP[:2], RY, 2)), "셋이 차례로 꼭꼭 앉음 · 앞 옆에서 · 세 얼굴이 줄줄이", size=0.3, az=RY + 34, el=6,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [TOPSLED], mouths=[], contacts=[["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"]], still_ok=True,
               feel="꼭, 꼭, 꼭! 다 탔다!", act_ko="미소가 피포 뒤에, 타비가 맨 뒤에 꼭 붙어 앉는다. \"하나, 둘, 셋\"에 맞춰 앞에서부터 한 손씩 든다"))

# ---- 16 Whoosh! They all slide down together!
T16 = TM["times"][106][0] - TM["times"][100][0]
ride = [dict(who=w, do="sit", on="sled%d" % n, seated=True, at=0) for w, n in RIDE.items()]
k0, dt = 6, 4                                   # frames: a short push-off, then 4 frames a piece
p16 = [[0.0, TOP[0], TOP[1], RY, TOP[2], TOP[3]]]
p16 += [[round((k0 + dt * k) * FR, 4), x, y, RY, z, pi] for k, (x, y, z, pi) in enumerate(RUN) if k]
tf = (k0 + dt * 7) * FR                         # on the flat
CUT16 = (9.21, -6.02)
Y2 = 40.0                                       # the last stop: three-quarters to the camera
p16 += [[round(round(T16 * 24) * FR, 4), CUT16[0], CUT16[1], RY + 6, 0.05, 0]]
beats.append(B(16, {w: seat_xy(TOP[:2], RY, n) + [RY] for w, n in RIDE.items()},
               ride + [F(w, "joy_open") for w in ALL] +
               [POSE(w, {"arms.raise": [70, 70]}, 0.3 + 0.08 * n, keep=True) for w, n in RIDE.items() if w != "pipo"],
               [sh("miso", "셋이 탄 썰매 · 앞 옆에서 따라가며 줌아웃 · 살짝 기울인 화면", cam="zoom_out", size=0.3, to_size=0.23, az=RY + 34,
                   el=9, follow=True, roll=-6, pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [dict(sled(TOP[:2], RY, TOP[2]), path=p16, smooth=True, through=True)],
               mouths=[[w, "joy_open", 0, "end", "whoosh: all three laugh on the ride"] for w in ALL],
               contacts=[["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"]],
               feel="쌩! 신난다!", act_ko="셋이 탄 썰매가 언덕을 쌩 내려온다. 미소와 타비는 두 팔을 든다"))

# ---- 17 They stop in soft snow and laugh.
C2 = REST
beats.append(B(17, {w: seat_xy(CUT16, RY + 6, n) + [RY + 6] for w, n in RIDE.items()},
               ride + [F(w, "joy_open") for w in ALL] + [F(w, "happy", "w2") for w in ALL] +
               [F(w, "joy", "w6+%.2f" % (0.05 * n)) for w, n in RIDE.items()] +
               [F(w, "joy_open", "w6+%.2f" % (0.6 + 0.05 * n)) for w, n in RIDE.items()] +
               [POSE(w, {"arms.raise": [0, 0]}, 0.3, keep=True) for w in ("miso", "tavi")],
               [sh(pt((C2[0], C2[1] + 0.3)), "썰매가 폭신한 눈에 멈춤 · 정면 옆에서", size=0.27, az=Y2 - 46, el=6,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"]),
                sh("miso", "세 얼굴 가까이 · 깔깔 웃음", at="w5+0.1", size=0.31, az=Y2 - 37, el=4, pass_by=True, ok=["EDGE", "BLOCK"])],
               [dict(sled(CUT16, RY + 6), path=[[0.0, CUT16[0], CUT16[1], RY + 6, 0.05, 0],
                                                [0.5833, C2[0], C2[1], Y2, 0.05, 0]], smooth=True, **{"from": "moving"})],
               mouths=[[w, "joy_open", 0, "w2", "still laughing as the sled stops"] for w in ALL] +
                      [[w, "joy", "w6", "end", "they laugh"] for w in ALL],
               contacts=[["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"]], still_ok=True,
               feel="하하하!", act_ko="썰매가 마당의 폭신한 눈에서 스르르 멈춘다. 셋이 마주 보고 깔깔 웃는다"))

# ---- 18 "Again, again!" they all cheer.
seats2 = {w: seat_xy(C2, Y2, n) + [Y2] for w, n in RIDE.items()}
do18 = list(ride)
for w, n in RIDE.items():
    o = 0.06 * (n - 1)
    do18 += [F(w, "talk", o), F(w, "joy_open", "w1+0.3"), F(w, "happy", "w3"),
             POSE(w, {"arms.raise": [80, 80]}, 0.04 + o, keep=True), POSE(w, {"arms.raise": [45, 45]}, "w1-0.08", keep=True),
             POSE(w, {"arms.raise": [80, 80]}, "w1+0.1", keep=True), POSE(w, {"arms.raise": [0, 0]}, "w3+0.2", keep=True)]
beats.append(B(18, seats2, do18,
               [sh(pt(seat_xy(C2, Y2, 2)), "셋이 썰매에 앉아 만세 · 낮게 올려다봄", size=0.3, az=Y2 - 48, el=1, pass_by=True,
                   ok=["EDGE", "BLOCK", "TINY"])],
               [sled(C2, Y2)], mouths=[[w, "talk", 0, "w3", "all cheer: Again, again!"] for w in ALL],
               contacts=[["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"]], still_ok=True,
               feel="또, 또!", act_ko="셋이 썰매에 앉은 채 두 팔을 들고 \"또, 또!\" 외친다"))

# ---- 19 Sharing makes every ride more fun!
do19 = list(ride) + [F(w, "happy") for w in ALL]
do19 += [POSE("miso", {"arms.swing": [40, 40], "head.tilt": 8}, 0.15, keep=True),
         POSE("tavi", {"arms.swing": [40, 40], "head.tilt": -8}, 0.25, keep=True),
         POSE("pipo", {"head.tilt": -6}, 0.2, keep=True)]
do19 += [F(w, "blushing", 0.45) for w in ALL] + [F(w, "happy", 1.4) for w in ALL]
do19 += [LOOK(w, "camera", 1.45) for w in ALL]
beats.append(B(19, seats2, do19,
               [sh(pt(seat_xy(C2, Y2, 2)), "셋이 꼭 붙어 앉아 안음 · 천천히 줌인", cam="zoom_in", size=0.31, to_size=0.36, az=Y2 - 42, el=5,
                   pass_by=True, ok=["EDGE", "BLOCK", "TINY"])],
               [sled(C2, Y2)], mouths=[],
               contacts=[["pipo", "miso", -1.0, "end"], ["miso", "tavi", -1.0, "end"]], still_ok=True,
               feel="같이 타니까 더 좋아", act_ko="미소가 피포를, 타비가 미소를 뒤에서 살며시 안는다. 셋이 눈을 감고 웃다가 우리를 본다"))

plan = {"cast": {w: w for w in ALL}, "heights": True, "acting": True, "motion": "smooth", "look": "toon3d",
        "title": "One Sled, Three Friends", "arm_table": True, "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("beats", len(beats), "shots", N[0])
