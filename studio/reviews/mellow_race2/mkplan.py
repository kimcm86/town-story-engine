"""Storyboard + animatic plan of mellow_race2 ("Step, Step, Mellow!"), professional order steps 1-2.

    python3 studio/reviews/mellow_race2/mkplan.py     -> bounce/clips/mellow_race2/plan.json (+ a copy next to this file)

One beat per script line, all on kids_track. The race runs toward +y: start line y 0, low ribbon y 64, balloon arch
y 68. Lanes: nubi -8.25, moko -2.75, lolo 2.75, mellow 8.25; tali starts it from the infield side (14.5, 1.5).
The playground is on the infield (east) verge: puddle (18, 22), swing (20, 35.5), sandbox (18.5, 49.5).
Speeds are set by hand for the new running standard (branch run2): run 7-8.6 studs/s, Mellow's walk W.
Every shot carries "name" (shot number), "ko" (size / camera move) and "why" for the storyboard sheet.
Voice pauses (vice-president): pauses.py, run before this.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
L = [l for l in open(os.path.join(ROOT, "scripts", "mellow_race2.txt"), encoding="utf8").read().strip().split("\n")]
# beat 0 takes "Pop!" from line 2 so that ready -> pop -> burst is one unbroken beat
L[0], L[1] = L[0] + " Pop!", L[1].replace("Pop! ", "")

sys.path.insert(0, os.path.join(ROOT, "bounce", "moves"))
import flow  # noqa: E402  (read only: which running engine is installed)
JOINTED = hasattr(flow, "_jointed_layer")       # branch run2: elbows, knees, planted feet, slower ground speed
V = float(os.environ.get("RUN_V", 6.4 if JOINTED else 7.5))            # run, studs/s
# Mellow's walk. Old rigid walk: 3.0 = four small steps a second, the near foot lands on each spoken "step".
# Jointed walk: about two steps a second, one step per spoken "step".
W = float(os.environ.get("MELLOW_W", 2.0 if JOINTED else 3.0))
VK = V / 7.5
# where Mellow is when each of his beats starts (he only ever goes forward; cuts skip at most 2 studs)
MY = ({2: 4.0, 4: 12.0, 6: 20.5, 8: 31.5, 10: 45.5, 11: 48.6, 12: 54.0, 13: 57.6, 15: 61.2} if JOINTED else
      {2: 3.0, 4: 12.5, 6: 20.5, 8: 33.6, 10: 42.5, 11: 47.1, 12: 52.5, 13: 56.5, 15: 60.8})
PUD, SWG, SND = (18.0, 22.0), (20.0, 35.5), (18.5, 49.5)
LX = dict(nubi=-8.25, moko=-2.75, lolo=2.75, mellow=8.25)
FIN = dict(nubi=-5.4, moko=-1.85, mellow=1.85, lolo=5.4)       # side by side at the ribbon
TALI0 = [14.5, 1.5, 15]
TALI1 = [11.2, 67.2, 15]            # at the end: the same place in the picture as at the start
RIB = {"prop": "finish_ribbon_low", "name": "finish ribbon", "pos": [0, 64, 0], "scale": 1.6}
PUDDLE = {"prop": "puddle_kids", "name": "puddle", "pos": [PUD[0], PUD[1], 0]}
SWING = {"prop": "swing_set_kids", "name": "swing", "pos": [SWG[0], SWG[1], 0], "yaw": -90}
SAND = {"prop": "sandbox", "name": "sandbox", "pos": [SND[0], SND[1], 0]}
PLAY = [PUDDLE, SWING, SAND]
SEAT = (SWG[0], SWG[1] - 3.1)       # swing2 with yaw -90: the sitter faces east (the infield), the track is behind
MOKO_SW = [SEAT[0] - 1.5, SEAT[1], -90]
N = [0]
# the opening picture, used again for the last one (loop): tali big in front, the friends side by side behind
OPEN = dict(size=0.33, height="chest", az=-56, el=10, pass_by=True)


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_track", "life": [0, 0], "place": place, "do": flat(do), "shots": shots,
         "props": list(props)}
    b.update(kw)
    return b


def sh(on, ko, why, at=0, **k):
    N[0] += 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": why}
    d.update(k)
    return d


F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
def R(who, to, at=0, **k):
    d = {"who": who, "do": "run", "to": to, "at": at, "speed": V}
    d.update(k)
    if "speed" in k:
        d["speed"] = round(k["speed"] * VK, 2)
    return d

Wk = lambda who, to, at=0, **k: dict({"who": who, "do": "walk", "to": to, "at": at, "speed": W}, **k)
LOOK = lambda who, tg, at=0, **k: dict({"who": who, "do": "look_at", "target": tg, "at": at}, **k)


def FROM(frm, to, secs, speed=None, yaw=None):
    """Start place [x, y, yaw] on the line frm -> to, `secs` of running before `to` (never farther than frm)."""
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    L_ = math.hypot(dx, dy)
    d = min(L_, (speed or V) * secs)
    return [round(to[0] - dx / L_ * d, 2), round(to[1] - dy / L_ * d, 2),
            yaw if yaw is not None else round(-math.degrees(math.atan2(dx, dy)), 1)]


def plus(at, d):
    """at + d seconds ('w3-0.1' or a number)."""
    if isinstance(at, (int, float)):
        return round(at + d, 3)
    m = re.match(r"(w\d+)([+-][\d.]+)?$", at)
    return "%s%+.2f" % (m.group(1), float(m.group(2) or 0) + d)


def HOP(who, at, face="joy_open", **k):          # a hop / jump laughs with shut eyes by itself: open them
    verb = k.pop("do", "hop")
    return [dict({"who": who, "do": verb, "at": at}, **k)] + [F(who, face, plus(at, d)) for d in
                                                              ((0.06,) if verb == "hop" else (0.06, 0.3, 0.55, 0.8, 1.05))]


def flat(xs):
    out = []
    for x in xs:
        out += x if isinstance(x, list) else [x]
    return out


CONTACT = [["nubi", "moko", 0, "end"], ["moko", "mellow", 0, "end"], ["mellow", "lolo", 0, "end"]]
MV, TH = {"from": "moving"}, {"from": "moving", "through": True}
SWINGING = {"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "face": "joy_open"}

beats = [
 # 0 ------------------------------------------------------------------ act 1: the start
 B(0, {"moko": [LX["moko"], -1.7, 0], "lolo": [LX["lolo"], -1.7, 0], "mellow": [LX["mellow"], -1.9, 0],
       "nubi": [-13.6, -4.6, -64], "tali": TALI0},
   [R("nubi", [LX["nubi"], -1.7], 0, speed=9.0), {"who": "nubi", "do": "ready", "at": 0.85},
    HOP("moko", 0.02, "determined"), {"who": "moko", "do": "ready", "at": 0.6},
    HOP("lolo", 0.2, "grin_open"), {"who": "lolo", "do": "ready", "at": 0.8},
    F("nubi", "grin_open"), F("moko", "determined"), F("lolo", "grin_open"), F("mellow", "happy"),
    {"who": "mellow", "do": "wave", "at": 0.1, "face": "happy"},
    LOOK("mellow", "tali", 0.1), LOOK("moko", "ahead", 0.3), LOOK("lolo", "ahead", 0.3), LOOK("nubi", "ahead", 0.3),
    {"who": "tali", "do": "hold", "item": "party_popper", "at": 0}, F("tali", "grin_open"),
    LOOK("tali", "moko", 0.1), {"who": "tali", "do": "popper", "at": "w4"}, {"who": "tali", "do": "eyes_open", "at": "w3"},
    R("nubi", [LX["nubi"], 40], "w4", through=True), R("moko", [LX["moko"], 40], "w4+0.07", through=True, speed=7.2),
    R("lolo", [LX["lolo"], 40], "w4+0.13", through=True, speed=7.0),
    {"who": "mellow", "do": "eyes_open", "at": "w4-0.1"}, LOOK("mellow", "ahead", "w4+0.1"),
    Wk("mellow", [LX["mellow"], 30], "w4+0.12", through=True)],
   [sh(["tali", "moko"], "탈리와 폭죽통 앞에 크게 · 뒤에 나란한 친구들", "첫 장부터 움직인다: 누비가 늦게 뛰어들고, 모코와 로로는 폴짝 뛰고 웅크리고, 멜로만 느긋하게 손을 흔든다 = 이 편의 규칙이 한 장에",
       cam="zoom_in", to_size=0.38, **OPEN),
    sh("tali", "허리 위 · 아래에서 올려다봄 · 위쪽을 비워 둠", "팡!(1.90초) 종이가 얼굴 반대쪽 위로 퍼진다. 탈리는 눈을 뜨고 웃는다 (깜빡이지 않음)",
       at="w2", size=0.32, height="chest", az=18, el=-5, side=0.3, face_y=0.5, pass_by=True)],
   sfx=[["whoosh", "w4+0.05", 0.5]], acting={"listen": False}),
 # 1
 B(1, {"nubi": [LX["nubi"], 0.9, 0], "moko": [LX["moko"], 0.5, 0], "lolo": [LX["lolo"], 0.1, 0],
       "mellow": [LX["mellow"], -1.6, 0], "tali": TALI0},
   [R("nubi", [LX["nubi"], 60], 0, **TH), R("moko", [LX["moko"], 60], 0, speed=7.2, **TH),
    R("lolo", [LX["lolo"], 60], 0, speed=7.0, **TH),
    F("nubi", "joy_open"), F("moko", "grin_open"), F("lolo", "joy_open"), F("mellow", "happy"),
    {"who": "tali", "do": "hold", "item": "party_popper", "at": 0},
    {"who": "tali", "do": "popper", "at": 0, "age": 0.46, "act": False}, F("tali", "joy_open"),
    {"who": "tali", "do": "eyes_open", "at": 0},
    LOOK("tali", "mellow", 1.2), LOOK("mellow", "ahead", 0), {"who": "mellow", "do": "blink", "at": 0.9},
    Wk("mellow", [LX["mellow"], 30], 0, **TH)],
   [sh({"x": 5.0, "y": 4.0}, "앞 위에서 넓게 · 멈춘 카메라", "이 편의 규칙이 한 장에: 셋은 우리 쪽으로 휙 달려오고, 멜로는 걷고, 탈리 위로 종이가 아직 떨어진다",
       size=0.15, height="high", az=-12, el=16, pass_by=True, ok=["BACK", "EDGE", "TINY", "BLOCK"]),
    sh("moko", "얼굴 → 넓게 · 앞에서 물러나며 줌아웃", "달리는 얼굴(눈 뜬 웃음)에서 뒤로 빠지면 뒤에 혼자 남은 멜로가 드러난다: 누가 앞이고 누가 뒤인지",
       at="w1+0.25", cam="track_front", size=0.5, to_size=0.2, height="chest", az=-20, el=5, follow=True, pass_by=True, roll=3, to_roll=7)],
   acting={"listen": False}),
 # 2
 B(2, {"mellow": [LX["mellow"], MY[2], 0], "tali": [14.5, 1.5, 20]},
   [Wk("mellow", [LX["mellow"], 30], 0, **TH), F("mellow", "happy"),
    {"who": "tali", "do": "wave", "at": 0.15, "face": "joy_open"}, LOOK("tali", "mellow", 0),
    {"who": "mellow", "do": "blink", "at": 0.5}],
   [sh("mellow", "무릎 위 · 앞에서 함께 물러남", "혼자 남았는데도 편안한 얼굴. 뒤에서 탈리가 손을 흔들어 준다",
       cam="track_front", size=0.42, height="shoulder", az=28, follow=True, pass_by=True),
    sh("mellow", "발 아주 가까이 · 옆에서 따라감", "'스텝, 스텝, 스텝' 말마다 앞쪽 발이 땅을 딛는다 (이 편의 리듬)",
       at="w3-0.25", cam="track_side", part="feet", size=0.2, az=-78, el=2, follow=True, pass_by=True, ok=["BACK", "EDGE"])],
   acting={"listen": False}),
 # 3
 B(3, {"nubi": [LX["nubi"], 33.0, 180], "moko": [LX["moko"], 27.5, 0], "lolo": [LX["lolo"], 25.0, 0]},
   [R("moko", [LX["moko"], 70], 0, speed=7.2, **TH), R("lolo", [LX["lolo"], 70], 0, speed=7.0, **TH),
    {"who": "nubi", "do": "wave", "at": 0.05, "face": "joy_open"}, HOP("nubi", "w1-0.1"),
    {"who": "nubi", "do": "turn", "yaw": 0, "at": "w2+0.15"},
    R("nubi", [LX["nubi"], 70], "w3-0.05", through=True)],
   [sh("nubi", "가슴 위 · 정면 · 살짝 줌인", "앞서가던 누비가 돌아서서 폴짝 뛰며 부른다. 뒤로 모코와 로로는 계속 달려 풍선문 쪽으로 작아진다",
       cam="zoom_in", size=0.5, to_size=0.58, height="shoulder", az=200, side=-0.12, pass_by=True)],
   still_ok=True, acting={"listen": False}),
 # 4
 B(4, {"mellow": [LX["mellow"], MY[4], 0]},
   [Wk("mellow", [LX["mellow"], 40], 0, **TH), F("mellow", "happy"),
    F("mellow", "proud", "w1"), {"who": "mellow", "do": "nod", "at": "w1+0.1"},
    {"who": "mellow", "do": "eyes_open", "at": 0, "until": "w1"}],
   [sh("mellow", "얼굴 가까이 · 앞에서 함께 물러남", "서두르지 않는 마음: 빙그레 웃고 고개를 끄덕인다",
       cam="track_front", size=0.5, height="shoulder", az=14, follow=True, pass_by=True),
    sh("mellow", "온몸 · 낮게 · 옆에서 따라감", "발과 땅이 보인다. 작은 걸음이 또박또박, 트랙 줄이 천천히 지나간다",
       at="w2-0.25", cam="track_side", size=0.5, height="ground", az=-72, el=5, follow=True, pass_by=True, ok=["BACK"])]),
 # 5 ------------------------------------------------------------------ act 2: three little detours
 B(5, {"lolo": FROM([4.6, 9.6], [14.6, 20.2], 1.6)},
   [R("lolo", [14.6, 20.2], 0, **TH), F("lolo", "joy_open"),
    LOOK("lolo", "prop:puddle", "w2-0.1"), F("lolo", "wide", "w2"), F("lolo", "grin_open", "w4")],
   [sh("lolo", "얼굴 가까이 · 앞에서 물러남", "달리던 로로의 눈이 옆으로: 무엇을 봤을까?",
       cam="track_front", size=0.5, height="shoulder", az=-45, follow=True, pass_by=True),
    sh("prop:puddle", "웅덩이 앞에 크게 · 낮게 · 멈춘 카메라", "본 것을 보여 준다: 반짝이는 웅덩이, 로로가 그쪽으로 달려와 커진다",
       at="w3", size=0.34, height="ground", az=-55, el=9, pass_by=True)],
   props=[PUDDLE]),
 # 6  gag 1: low, the drops come at the lens
 B(6, {"lolo": [14.9, 20.4, -52], "mellow": [LX["mellow"], MY[6], 0]},
   [R("lolo", [16.2, 21.1], 0, **MV), {"who": "lolo", "do": "splash", "at": 0.22, "to": list(PUD), "height": 2.4},
    F("lolo", "joy_open"), {"who": "lolo", "do": "resolve", "at": 1.35, "face": "grin_open"},
    Wk("mellow", [LX["mellow"], 40], 0, **TH), F("mellow", "happy")],
   [sh({"x": PUD[0], "y": PUD[1]}, "온몸 · 아주 낮게 · 물방울이 렌즈 쪽으로", "웅크림 → 높이 뛰기 → 첨벙! 바로 한 번 더 할 자세. 멀리 뒤 트랙에 멜로가 지나간다",
       size=0.38, height="ground", az=-76, el=1, pass_by=True)],
   props=[PUDDLE], still_ok=True, acting={"listen": False}),
 # 7
 B(7, {"moko": FROM([6.0, 23.5], [15.2, 30.6], 1.4)},
   [R("moko", [15.2, 30.6], 0, **TH), F("moko", "grin_open"),
    LOOK("moko", "prop:swing", 0.1), F("moko", "wide", "w1"), F("moko", "joy_open", "w3")],
   [sh("moko", "뒤에서 · 멀어지며 작아짐", "모코의 눈으로 본다: 커다란 그네가 앞에 있고 모코가 그쪽으로 달려간다",
       cam="away", pass_by=True, cam_z=3.4)],
   props=[SWING]),
 # 8  gag 2: a still wide camera, moko swings out of the picture and back
 B(8, {"moko": MOKO_SW, "mellow": [LX["mellow"], MY[8], 0]},
   [{"who": "moko", "do": "swing", "on": "swing2", "at": 0.05, "face": "joy_open"},
    Wk("mellow", [LX["mellow"], 60], 0, **TH), F("mellow", "happy")],
   [sh({"x": SEAT[0], "y": SEAT[1]}, "멈춘 카메라 · 그네가 렌즈 쪽으로 왔다 갔다", "폴짝 앉아 민다. 모코가 화면 밖으로 휙 나갔다 들어온다. 뒤에서는 멜로가 또박또박",
       size=0.36, height="ground", az=-90, el=2, pass_by=True)],
   props=[SWING], still_ok=True, acting={"listen": False}),
 # 9
 B(9, {"nubi": FROM([0.0, 44.4], [10.5, 48.2], 1.45)},
   [R("nubi", [10.5, 48.2], 0, **TH), F("nubi", "joy_open"),
    LOOK("nubi", "prop:sandbox", "w1-0.1"), F("nubi", "wide", "w1"), F("nubi", "grin_open", "w3")],
   [sh("nubi", "가슴 위 → 얼굴 · 앞에서 물러나며 줌인", "맨 앞의 누비까지! 눈이 커지고 입꼬리가 올라간다",
       cam="track_front", size=0.42, to_size=0.56, height="shoulder", az=-62, follow=True, pass_by=True, roll=-4),
    sh("prop:sandbox", "모래밭 크게 (0.4초)", "본 것: 폭신한 모래밭", at="w3+0.1", size=0.5, height="ground", az=-70, el=10, pass_by=True)],
   props=[SAND]),
 # 10  gag 3: jump, only the ears over the rim, then the face
 B(10, {"nubi": [10.8, 48.3, -70], "mellow": [LX["mellow"], MY[10], 0]},
   [R("nubi", [13.3, 48.9], 0, **MV), {"who": "nubi", "do": "leap", "to": [SND[0] - 0.4, SND[1]], "at": 0.3, "height": 2.6},
    F("nubi", "joy_open"), Wk("mellow", [LX["mellow"], 60], 0, **TH), F("mellow", "happy")],
   [sh({"x": SND[0], "y": SND[1]}, "모래밭 턱 높이 · 멈춘 카메라", "달려와 폴짝 → 모래 턱 뒤로 귀만 쏙 → 얼굴이 쑥. 뒤 트랙에 멜로",
       size=0.34, height="ground", az=-105, el=0, pass_by=True)],
   props=[SAND], still_ok=True, acting={"listen": False}),
 # 11
 B(11, {"mellow": [LX["mellow"], MY[11], 0], "nubi": [SND[0] - 0.4, SND[1], 0]},
   [Wk("mellow", [LX["mellow"], 70], 0, **TH), F("mellow", "happy"),
    HOP("nubi", 0.3), HOP("nubi", 1.3),
    LOOK("mellow", "nubi", 0.15, until="w2", then="ahead"), {"who": "mellow", "do": "nod", "at": "w1"}],
   [sh("mellow", "무릎 위 · 앞에서 물러남", "신나게 노는 친구에게 고개만 끄덕, 걸음은 그대로",
       cam="track_front", size=0.4, height="shoulder", az=-32, follow=True, pass_by=True),
    sh("mellow", "발과 땅 · 낮게 · 옆에서 따라감", "다시 '스텝, 스텝, 스텝': 말마다 발이 딛는다. 뒤에서 누비는 모래에서 폴짝폴짝",
       at="w3-0.25", cam="track_side", size=0.34, height="ground", az=80, el=4, follow=True, pass_by=True, ok=["BACK"])],
   props=[SAND], acting={"listen": False}),
 # 12
 B(12, {"mellow": [7.4, MY[12], 16], "nubi": [SND[0] - 0.4, SND[1], 0], "moko": MOKO_SW, "lolo": [PUD[0], PUD[1], 0]},
   [Wk("mellow", [5.2, 60.0], 0, **TH), F("mellow", "proud"), SWINGING,
    HOP("nubi", 0.25), HOP("nubi", 1.15),
    {"who": "lolo", "do": "splash", "at": 0.3, "height": 1.8}, F("lolo", "joy_open")],
   [sh("mellow", "가슴 위 → 넓게 · 물러나며 줌아웃", "멜로 뒤로 모래밭의 누비, 그네의 모코, 웅덩이의 로로가 차례로 드러난다: 셋을 다 지나쳤다!",
       cam="track_front", size=0.46, to_size=0.21, height="shoulder", az=72, el=8, follow=True, pass_by=True)],
   props=PLAY, acting={"listen": False}),
 # 13 ------------------------------------------------------------------ act 3: the finish
 B(13, {"mellow": [4.6, MY[13], 22]},
   [Wk("mellow", [FIN["mellow"] + 0.3, 62.0], 0, **MV), F("mellow", "happy"), LOOK("mellow", "prop:finish ribbon", 0.5)],
   [sh("mellow", "멜로 뒤 낮게 · 풍선문 올려다봄 → 줌인", "'봐!': 커다란 풍선문과 리본 앞에 멜로 혼자. 결승이 어디이고 누가 먼저인지 한 장에",
       cam="zoom_in", size=0.24, to_size=0.33, height="ground", az=158, el=-6, pass_by=True, ok=["BACK"])],
   props=[RIB]),
 # 14
 B(14, {"nubi": [SND[0] - 0.4, SND[1], 52], "moko": MOKO_SW, "lolo": [PUD[0], PUD[1], 30]},
   [dict(SWINGING, amp=12, until=0.5, face="happy"),
    F("nubi", "joy_open"), {"who": "nubi", "do": "surprise", "at": 0.02, "then": "joy_open", "then_at": 0.75},
    {"who": "moko", "do": "surprise", "at": 0.5, "then": "joy_open", "then_at": 1.3},
    F("lolo", "joy_open"), {"who": "lolo", "do": "surprise", "at": 1.1, "then": "joy_open", "then_at": 1.75},
    {"who": "nubi", "do": "eyes_open", "at": 0}, {"who": "moko", "do": "eyes_open", "at": 0}, {"who": "lolo", "do": "eyes_open", "at": 0}],
   [sh("nubi", "얼굴 가까이 (0.6초)", "헉! 놀람 1: 눈꺼풀 → 큰 눈 → 입. 샘내지 않고 기뻐하는 놀람", cam="zoom_in", size=0.56, to_size=0.64, height="shoulder", az=52, pass_by=True),
    sh("moko", "얼굴 가까이 (0.6초)", "놀람 2: 그네가 느려지며", at=0.66, size=0.5, height="shoulder", az=-90, pass_by=True),
    sh("lolo", "가슴 위 (0.6초)", "놀람 3: 짧은 세 컷의 리듬으로 '멜로가 이긴다!'", at=1.27, size=0.58, height="shoulder", az=30, pass_by=True)],
   props=PLAY, acting={"listen": False},
   not_shown={"gasp": "the gasp is the acting kit's staged surprise (lids, eyes, brows, mouth), one friend after the other"}),
 # 15
 B(15, {"mellow": [FIN["mellow"] + 0.2, MY[15], 4]},
   [Wk("mellow", [FIN["mellow"], 62.3], 0, **MV), F("mellow", "happy"),
    LOOK("mellow", "prop:finish ribbon", 0.2, until="w6"), LOOK("mellow", [6.0, 40.0, 3.0], "w7+0.3"),
    {"who": "mellow", "do": "turn", "yaw": 180, "at": "w7+0.75"}, F("mellow", "concern", "w6"), F("mellow", "happy", "w7+0.6")],
   [sh("mellow", "온몸과 리본 · 아주 낮게 옆에서 · 멈춘 카메라", "한 걸음만 더 가면 1등. 그런데 발이 리본 앞에서 멈춘다",
       size=0.42, height="ground", az=66, el=3, pose_at=0.9, pass_by=True, ok=["BACK"]),
    sh("mellow", "얼굴 크게 · 리본 너머 정면 · 멈춘 카메라 1.7초", "조용한 쉼. 리본을 보다가 눈이 먼저, 고개가 다음, 몸이 마지막에 돌아선다: 기다리기로 한다",
       at="w3+0.05", size=0.5, height="shoulder", az=-10, pose_at="w4", pass_by=True),
    sh("mellow", "돌아서는 멜로 · 친구들 쪽에서", "뒤를 본 멜로가 우리 쪽(친구들 쪽)으로 돌아선다: 얼굴이 다시 보인다",
       at="w7+0.62", size=0.5, height="shoulder", az=172, pose_at="w7+1.3", pass_by=True, ok=["BACK"])],
   props=[RIB], still_ok=True),
 # 16
 B(16, {"mellow": [FIN["mellow"], 62.3, 180]},
   [{"who": "mellow", "do": "wave", "at": 0.05, "face": "joy_open"}, {"who": "mellow", "do": "reach", "to": [4.0, 45.0], "at": "w3"}],
   [sh("mellow", "얼굴 크게 · 천천히 줌인", "이 편의 마음: '같이 들어가자!' 손을 내민다. 따뜻한 얼굴을 가장 크게",
       cam="zoom_in", size=0.5, to_size=0.62, height="shoulder", az=172, pass_by=True)],
   props=[RIB], still_ok=True),
 # 17
 B(17, {"nubi": FROM([1.5, 44.5], [FIN["nubi"], 61.9], 2.25, 7.8 * VK), "moko": FROM([6.0, 43.0], [FIN["moko"], 61.9], 2.3, 8.4 * VK),
        "lolo": FROM([10.0, 41.5], [FIN["lolo"], 61.9], 2.3, 8.6 * VK), "mellow": [FIN["mellow"], 62.3, 180]},
   [R("nubi", [FIN["nubi"], 61.9], 0, speed=7.8, **MV), R("moko", [FIN["moko"], 61.9], 0, speed=8.4, **MV),
    R("lolo", [FIN["lolo"], 61.9], 0, speed=8.6, **MV),
    F("nubi", "joy_open"), F("moko", "grin_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    {"who": "mellow", "do": "wave", "at": 0.1, "face": "joy_open"}, {"who": "mellow", "do": "turn", "yaw": 0, "at": "w5"}],
   [sh("moko", "온몸 · 낮게 · 비스듬히 앞에서 따라감 · 기울임", "발이 땅을 차고 나간다. 세 친구가 앞뒤로 겹쳐 달린다 (눈 뜬 웃음)",
       cam="track_front", size=0.3, height="ground", az=-48, el=4, follow=True, pass_by=True, roll=4, to_roll=7, ok=["BACK", "EDGE", "BLOCK"]),
    sh(["nubi", "moko", "mellow", "lolo"], "멜로 쪽에서 · 달려와 커짐", "기다리는 멜로 쪽에서 본다: 친구들이 점점 커지며 도착해 나란히 선다",
       at="w3+0.1", size=0.3, height="shoulder", az=-58, el=5, pose_at="w6+0.3", pass_by=True, ok=["BACK", "BLOCK", "TINY", "EDGE"])],
   props=[RIB], acting={"listen": False}, contacts=CONTACT),
 # 18  one (crouch), two (deeper), three (jump!)
 B(18, {k: [FIN[k], 61.9, 0] for k in FIN},
   [{"who": k, "do": "nod", "at": "w0+%.2f" % o} for k, o in (("nubi", 0), ("moko", 0.05), ("mellow", 0.1), ("lolo", 0.03))] +
   [{"who": k, "do": "resolve", "at": "w1%+.2f" % o, "until": "w2-0.05"} for k, o in (("nubi", -0.05), ("moko", 0.0), ("mellow", 0.06), ("lolo", 0.02))] +
   [F("nubi", "grin_open"), F("moko", "joy_open"), F("lolo", "grin_open"), F("mellow", "happy"),
    LOOK("nubi", "mellow", 0.1, until="w1", then="ahead"), LOOK("lolo", "mellow", 0.2, until="w1", then="ahead")] +
   [HOP(k, "w2%+.2f" % o, do="jump", dy=3.8, height=h) for k, o, h in
    (("nubi", -0.04, 2.6), ("moko", 0.0, 2.4), ("lolo", -0.02, 2.3), ("mellow", 0.04, 1.9))] +
   [HOP(k, "w5%+.2f" % o) for k, o in (("nubi", 0.0), ("lolo", 0.2), ("moko", 0.35))],
   [sh(["nubi", "moko", "mellow", "lolo"], "넷이 비스듬히 나란히 · 가슴 위", "하나에 끄덕, 둘에 웅크림. 서로 눈을 맞춘다",
       size=0.36, height="shoulder", az=62, pass_by=True, ok=["BLOCK", "EDGE"]),
    sh(["nubi", "moko", "mellow", "lolo"], "온몸 · 아주 낮게 올려다봄 · 반대쪽 비스듬히", "셋! 넷이 함께 낮은 리본 위로. 멜로의 점프는 작지만 같이 넘는다",
       at="w2-0.12", size=0.3, height="ground", az=-42, el=-3, pose_at="w2+0.3", pass_by=True, ok=["BLOCK", "EDGE"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=CONTACT),
 # 19
 B(19, {"nubi": [FIN["nubi"], 65.7, 0], "moko": [FIN["moko"], 65.7, 0], "mellow": [FIN["mellow"], 65.7, 0], "lolo": [FIN["lolo"], 65.7, 0], "tali": [16.5, 65.5, 30]},
   [HOP("nubi", 0.05), HOP("lolo", 0.2),
    Wk("nubi", [FIN["moko"] - 1.2, 67.0], 0.7, speed=4.0), Wk("lolo", [FIN["mellow"] + 2.3, 65.9], 0.7, speed=3.0),
    {"who": "moko", "do": "hug", "to": "mellow", "at": "w3-0.15"}, {"who": "lolo", "do": "lean_in", "to": "mellow", "at": "w3"},
    F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    Wk("tali", TALI1[:2], 0, speed=4.2, **MV), F("tali", "joy_open")],
   [sh(["moko", "mellow", "lolo"], "붙은 화면 · 천천히 돌기", "폴짝 뛰고 꼭 안는다. 가운데 멜로의 얼굴이 가장 잘 보인다",
       cam="orbit", size=0.46, height="shoulder", az=26, orbit=-22, pass_by=True, ok=["BACK", "BLOCK", "EDGE"])],
   props=[RIB], acting={"listen": False}, contacts=CONTACT),
 # 20
 B(20, {"nubi": [FIN["nubi"], 65.7, 0], "moko": [FIN["moko"], 65.7, 0], "mellow": [FIN["mellow"], 65.7, 0], "lolo": [FIN["lolo"], 65.7, 0], "tali": TALI1},
   [F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "happy"), F("tali", "joy_open"),
    {"who": "mellow", "do": "wink", "side": "r", "at": 0.45},
    HOP("nubi", "w3"), HOP("moko", "w4"),
    {"who": "tali", "do": "wave", "at": "w3+0.1", "face": "joy_open"},
    LOOK("nubi", "mellow", "w7"), LOOK("moko", "mellow", "w7+0.1"), LOOK("lolo", "mellow", "w7+0.2"),
    LOOK("mellow", "lolo", "w7", until="w7+0.5", then="moko")],
   [sh("mellow", "얼굴 가까이", "멜로가 우리에게 윙크: 느려도 괜찮아", size=0.5, height="shoulder", az=10, pass_by=True),
    sh(["tali", "moko"], "첫 장면과 같은 구도 · 천천히 줌아웃", "앞에 탈리, 옆으로 나란한 친구들: 마지막 0.5초는 서로 바라본다. 다시 틀면 첫 장면으로 이어진다 (폭죽은 터뜨리지 않는다)",
       at="w3-0.1", cam="zoom_out", to_size=0.33, **dict(OPEN, size=0.4))],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=CONTACT),
]
assert len(beats) == len(L) == 21
# what the child feels / what happens, per beat (for the storyboard note and the sheet)
FEEL = ["두근두근: 곧 출발!", "신난다, 빠르다!", "어? 멜로는 왜 천천히 가지? (궁금함, 귀여움)", "빨리 와! (조급함, 응원)",
        "괜찮아, 내 걸음으로 (편안함)", "어, 저게 뭐지? (호기심)", "첨벙! 나도 하고 싶다 (웃음 1)", "이번엔 모코가? (기대)",
        "휙휙, 시원하다 (웃음 2)", "누비까지?! (웃음의 예고)", "폴짝, 푹! (웃음 3)", "멜로는 아직도 걷고 있네 (정이 든다)",
        "어? 멜로가 다 지나갔어! (알아챔)", "멜로가 1등이다! (놀람, 뿌듯함)", "헉! (기쁜 놀람)", "왜 멈추지? (조용한 궁금함)",
        "같이 가자고 기다려 줬구나 (뭉클함)", "달려간다! (반가움)", "하나, 둘, 셋! (함께 세는 즐거움)", "꼭 안아 주기 (따뜻함)",
        "함께라서 좋다. 한 번 더 보고 싶다"]
ACT = ["누비가 늦게 뛰어들어 웅크린다. 모코·로로는 폴짝 뛰고 웅크린다. 멜로는 손을 흔든다. 탈리가 폭죽통을 들고 1.90초에 팡! 셋이 튀어 나가고 멜로는 한 걸음",
       "셋이 달린다 (눈 뜬 웃음, 서로 다른 달리기). 종이가 떨어지는 가운데 멜로는 또박또박 걷기 시작",
       "멜로가 작은 걸음으로 걷는다. 탈리가 뒤에서 손을 흔든다. 말마다 오른발이 땅을 딛는다 (6.21 / 6.70 / 7.17초)",
       "누비가 돌아서서 손을 흔들고 폴짝 뛴 뒤 다시 달려간다. 모코와 로로가 옆을 지나쳐 달려간다",
       "멜로가 빙그레 웃고 끄덕인다. 걸음은 그대로 (10.43 / 10.92 / 11.43초에 오른발)",
       "달리던 로로의 눈이 웅덩이로 간다. 눈이 커지고, 트랙을 벗어나 웅덩이 쪽으로 달린다",
       "웅크림 → 높이 뛰기 → 첨벙 (물방울 왕관, 물결) → 바로 한 번 더 뛸 자세. 뒤 트랙으로 멜로가 지나간다",
       "모코가 그네를 보고 그쪽으로 달려간다", "폴짝 앉아 두 손으로 줄을 잡고 크게 흔든다 (다리 뻗기, 접기). 뒤로 멜로가 지나간다",
       "누비의 눈이 모래밭으로. 멜로 앞을 가로질러 달려간다", "달려와 구르고 날아올라 모래에 착지 (모래 튐) → 웅크렸다가 두 팔 번쩍. 뒤로 멜로",
       "멜로가 누비에게 고개만 끄덕이고 계속 걷는다 (22.74 / 23.25 / 23.74초에 왼발). 누비는 모래에서 폴짝폴짝",
       "멜로가 걸어오고, 뒤에서 세 친구는 아직 놀고 있다", "멜로가 리본 쪽으로 걸어가 풍선문 앞에 선다",
       "누비 → 모코 → 로로 차례로 놀란다 (눈꺼풀 → 큰 눈 → 입 → 몸). 그네가 느려진다",
       "리본 앞에서 발이 멈춘다. 리본을 본다. 0.7초 조용한 쉼. 눈 → 고개 → 몸 순서로 뒤돌아본다",
       "멜로가 손을 흔들고 친구들 쪽으로 손을 내민다", "세 친구가 달려와(발이 땅을 차는 것이 보임) 멜로 옆에 나란히 선다. 멜로가 앞을 향해 돈다",
       "하나에 끄덕, 둘에 웅크리고, 셋에 넷이 함께 낮은 리본을 넘는다. 착지 뒤 기뻐서 폴짝",
       "누비와 로로가 뛰고, 모코가 멜로를 안고, 로로가 기댄다. 탈리가 걸어온다",
       "멜로 윙크. 친구들이 손을 흔들고 뛴다. 마지막 0.5초는 모두 멜로를 본다 (첫 장면과 같은 구도, 폭죽 없음)"]
for b_, f_, a_ in zip(beats, FEEL, ACT):
    b_["feel"], b_["act_ko"] = f_, a_
plan = {"cast": {k: k for k in ("nubi", "moko", "lolo", "mellow", "tali")}, "heights": True, "acting": True,
        "motion": "smooth", "look": "kids_golden", "title": "Step, Step, Mellow!", "beats": beats}
for out in (os.path.join(ROOT, "bounce", "clips", "mellow_race2", "plan.json"), os.path.join(HERE, "plan.json")):
    json.dump(plan, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(beats), "beats,", N[0], "shots")
