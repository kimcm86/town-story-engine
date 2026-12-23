"""Storyboard + animatic plan of mellow_race2 ("Step, Step, Mellow!"), professional order steps 1-2.

    python3 studio/reviews/mellow_race2/mkplan.py     -> bounce/clips/mellow_race2/plan.json (+ a copy next to this file)

One beat per script line, all on kids_track. The race runs toward +y: start line y 0, long ribbon y 64, balloon arch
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
V = float(os.environ.get("RUN_V", 6.0 if JOINTED else 7.5))            # run, studs/s
# Mellow's walk. Old rigid walk: 3.0 = four small steps a second, the near foot lands on each spoken "step".
# Jointed walk: about two steps a second, one step per spoken "step".
W = float(os.environ.get("MELLOW_W", 2.0 if JOINTED else 3.0))
VK = V / 7.5
# where Mellow is when each of his beats starts (he only ever goes forward; cuts skip at most 2 studs)
MY = ({2: 4.0, 4: 12.0, 6: 20.5, 8: 31.5, 10: 45.5, 11: 48.6, 12: 50.5, 13: 57.6, 15: 61.2} if JOINTED else
      {2: 3.0, 4: 12.5, 6: 20.5, 8: 33.6, 10: 42.5, 11: 47.1, 12: 52.5, 13: 56.5, 15: 60.8})
MY.update({int(k): MY[int(k)] + v for k, v in json.loads(os.environ.get("MY_D", "{}")).items()})
PUD, SWG, SND = (18.0, 22.0), (20.0, 35.5), (18.5, 49.5)
LX = dict(nubi=-8.25, moko=-2.75, lolo=2.75, mellow=8.25)
FIN = dict(moko=-4.35, nubi=-1.45, mellow=1.45, lolo=4.35)       # side by side at the ribbon (nubi beside mellow: he slips behind him for the piggyback without crossing anyone)
TALI0 = [16.5, -1.0, -15]          # turned down the track: the camera of S01 is on her left-front side, the popper arm on the far side
TALI_W = -15
TALI_IN = [10.7, 61.2, 75]          # where she is when the hug closes (outside the close shot S26)
TALI1 = [7.0, 61.8, 8]             # at the end: behind the ribbon, looking over between Mellow and Lolo
RIB = {"prop": os.environ.get("GATE", "finish_ribbon_long"), "name": "finish ribbon", "pos": [0, 64, 0]}
PUDDLE = {"prop": "puddle_kids", "name": "puddle", "pos": [PUD[0], PUD[1], 0]}
# SWING_V: when the motion team connects the body-wide seat (swing_set_kids_v / swing_seatv_*, the seat_prop line in
# bounce/moves/swing.py), switch the prop below to "swing_set_kids_v".
SWING = {"prop": "swing_set_kids", "name": "swing", "pos": [SWG[0], SWG[1], 0], "yaw": -90}
SAND = {"prop": "sandbox", "name": "sandbox", "pos": [SND[0], SND[1], 0]}
PLAY = [PUDDLE, SWING, SAND]
SEAT = (SWG[0], SWG[1] - 3.1)       # swing2 with yaw -90: the sitter faces east (the infield), the track is behind
MOKO_SW = [SEAT[0] - 1.5, SEAT[1], -90]
N = [0]
# the opening picture, used again for the last one (loop): tali big in front, the friends side by side behind
OPEN = dict(size=0.42, height="chest", az=-30, el=10, pass_by=True)


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_track", "life": [0, 0], "place": place, "do": flat(do), "shots": shots,
         "props": list(props)}
    b.update(kw)
    return b


def sh(on, ko, why, at=0, **k):
    N[0] += 0 if k.get("cont") else 1
    d = {"at": at, "on": on, "world_az": True, "cam": "hold", "name": "S%02d" % N[0], "ko": ko, "why": why}
    d.update(k)
    return d


F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
def R(who, to, at=0, **k):
    d = {"who": who, "do": "run", "to": to, "at": at, "speed": V}
    d.update(k)
    if "speed" in k:
        d["speed"] = min(6.0, round(k["speed"] * VK, 2)) if JOINTED else round(k["speed"] * VK, 2)
    return d

Wk = lambda who, to, at=0, **k: dict({"who": who, "do": "walk", "to": to, "at": at, "speed": W}, **k)
MPH = json.loads(os.environ.get("MPH", '{"2": [1.0, 1.45], "4": [1.0, 1.14], "11": [1.0, 1.2]}'))      # beat -> [studs, speed]: Mellow's first stretch, so a foot lands on "step"


def MW(i, y_to):
    """Mellow's walk of beat i along his lane: an opening stretch at its own speed (sets the step phase), then W."""
    if str(i) not in MPH:
        return [Wk("mellow", [LX["mellow"], y_to], 0, **TH)]
    return [Wk("mellow", [LX["mellow"], y_to], 0, **dict(TH, speed=MPH[str(i)][1]))]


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


CONTACT = [["moko", "nubi", 0, "end"], ["nubi", "mellow", 0, "end"], ["mellow", "lolo", 0, "end"]]
MV, TH = {"from": "moving"}, {"from": "moving", "through": True}
SWINGING = {"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "face": "joy_open"}

FINISH = [2.0, 62.0, 3.0]                  # where the friends look when Mellow is at the ribbon
MX = FIN["mellow"]
HUG = {"moko": [MX - float(os.environ.get("HGX", 2.7)), 65.9, -28], "lolo": [MX + float(os.environ.get("HGX", 2.7)), 65.9, 28], "nubi": [MX + float(os.environ.get("NBX", -0.1)), float(os.environ.get("NBY", 64.5)), 0], "mellow": [MX, 65.7, 0]}
ALLC = [[a_, b_, -1.0, "end"] for a_, b_ in (("nubi", "moko"), ("moko", "mellow"), ("mellow", "lolo"), ("nubi", "mellow"), ("nubi", "lolo"))]
ARMS = {"arms.swing": [88, 88], "arms.raise": [-30, -30], "arms.twist": [0, 0], "head.tilt": 8}
SWING_P = float(os.environ.get("SWING_P", 1.648))      # one full back-and-forth inside the swing shot
START_ON = eval(os.environ.get("ST_ON", "{'x': -2.5, 'y': 1.0}"))
START = dict(dict(size=0.22, height="ground", az=-18, el=9, side=0.0, pass_by=True, ok=["BACK", "EDGE", "BLOCK", "TINY"]), **eval(os.environ.get("ST", "{}")))
ROW = dict(size=float(os.environ.get("ROW_SIZE", 0.3)), height="ground", az=-32, el=-2, pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])
ROW_ON = ["nubi", "mellow"]
MOKO_ST, LOLO_ST = [18.6, 32.8, 28], [15.2, 29.6, 28]      # lolo 3.3 studs clear of the marker pole (12.9, 32)
NUBI_ED = eval(os.environ.get("NUBI_ED", "[6.0, 51.5, 30]"))   # behind Mellow, on the side his head turns to in S20
NB19 = [-1.9, 64.3, -70]

beats = [
 # 0 ------------------------------------------------------------------ act 1: the start
 B(0, {"moko": [LX["moko"], -1.7, 0], "lolo": [LX["lolo"], -1.7, 0], "mellow": [LX["mellow"], -1.9, 0],
       "nubi": [-11.6, -3.5, -64], "tali": TALI0},
   [R("nubi", [LX["nubi"], -1.7], 0, speed=float(os.environ.get("N0", 6.5))), {"who": "nubi", "do": "ready", "at": float(os.environ.get("NRD", 0.85))},
    HOP("moko", 0.02, "determined"), {"who": "moko", "do": "ready", "at": 0.6},
    HOP("lolo", 0.2, "grin_open"), {"who": "lolo", "do": "ready", "at": 0.8},
    F("nubi", "grin_open"), F("moko", "determined"), F("lolo", "grin_open"), F("mellow", "happy"),
    {"who": "mellow", "do": "wave", "at": 0.1, "face": "happy"},
    LOOK("mellow", "tali", 0.1), LOOK("moko", "ahead", 0.3), LOOK("lolo", "ahead", 0.3), LOOK("nubi", "ahead", 0.3),
    {"who": "tali", "do": "hold", "item": "party_popper", "at": 0, "carried": True}, F("tali", "grin_open"),
    LOOK("tali", [22.0, 14.0, 4.0], 0.0), LOOK("tali", "lolo", "w2+0.1"),
    {"who": "tali", "do": "popper", "at": "w4"}, {"who": "tali", "do": "eyes_open", "at": "w3"},
    R("nubi", [LX["nubi"], 40], os.environ.get("N0R", "w4"), through=True, **eval(os.environ.get("N0K", "{'start': 'stand'}"))), R("moko", [LX["moko"], 40], "w4+0.07", through=True, speed=7.2),
    R("lolo", [LX["lolo"], 40], "w4+0.13", through=True, speed=7.0),
    {"who": "mellow", "do": "eyes_open", "at": "w4-0.1"}, LOOK("mellow", "ahead", "w4+0.1"),
    Wk("mellow", [LX["mellow"], 30], "w4+0.12", through=True)],
   [sh(eval(os.environ.get("S1_ON", "'tali'")), "낮고 가깝게 · 출발선을 따라 비스듬히: 앞에서부터 멜로, 로로, 모코, 누비 · 탈리는 왼쪽", "",
       **eval(os.environ.get("S1", "dict(cam='zoom_in', size=0.3, to_size=0.32, height='chest', az=-56, el=5, side=-0.33)")), pass_by=True, ok=["EDGE", "BLOCK", "BACK", "TINY"]),
    sh(START_ON, "트랙 앞 낮게 · 정면 · 셋이 우리 쪽으로 달려와 커지고 멜로만 뒤에 남음 · 멈춘 카메라", "", at="w4+0.35", **START)],
   sfx=[["whoosh", "w4+0.05", 0.5]], acting={"listen": False}),
 # 1
 B(1, {"nubi": [LX["nubi"], 0.9, 0], "moko": [LX["moko"], 0.5, 0], "lolo": [LX["lolo"], 0.1, 0],
       "mellow": [LX["mellow"], -1.6, 0], "tali": TALI0[:2] + [TALI_W]},
   [R("nubi", [LX["nubi"], 60], 0, **TH), R("moko", [LX["moko"], 60], 0, speed=7.2, **TH),
    R("lolo", [LX["lolo"], 60], 0, speed=7.0, **TH),
    F("nubi", "joy_open"), F("moko", "grin_open"), F("lolo", "joy_open"), F("mellow", "happy"),
    {"who": "tali", "do": "hold", "item": "party_popper", "at": 0, "carried": True},
    {"who": "tali", "do": "popper", "at": 0, "age": 0.46, "act": False}, F("tali", "joy_open"),
    {"who": "tali", "do": "eyes_open", "at": 0},
    LOOK("tali", "mellow", 1.2), LOOK("mellow", "ahead", 0), {"who": "mellow", "do": "blink", "at": 0.9},
    Wk("mellow", [LX["mellow"], 30], 0, **TH)],
   [sh(START_ON, "(같은 컷이 이어짐)", "", cont=True, **START),
    sh("moko", "비스듬한 앞에서 함께 물러남 · 깃대 둘이 렌즈 앞을 스침 · 살짝 기울임", "",
       at="w1+0.25", **eval(os.environ.get("S3", "dict(cam='orbit', size=0.27, to_size=0.25, height='chest', az=-54, to_az=-44, el=-5, side=0.06, roll=3, to_roll=7, face_y=0.4)")), follow=True, pass_by=True, ok=["BACK", "EDGE", "BLOCK"])],
   acting={"listen": False}),
 # 2
 B(2, {"mellow": [LX["mellow"], MY[2], 0], "tali": [14.5, 1.5, 20]},
   [MW(2, 30), F("mellow", "happy"),
    {"who": "tali", "do": "wave", "at": 0.15, "face": "joy_open"}, LOOK("tali", "mellow", 0),
    {"who": "mellow", "do": "blink", "at": 0.5}],
   [sh("mellow", "온몸 · 앞에서 함께 물러남 (넓게)", "",
       cam="track_front", size=0.42, height="chest", az=-28, el=4, follow=True, pass_by=True),
    sh("mellow", "발 아주 가까이 · 옆에서 따라감", "",
       at="w3-0.25", cam="track_side", part="feet", size=0.17, az=-78, el=2, follow=True, pass_by=True, ok=["BACK", "EDGE"])],
   acting={"listen": False}),
 # 3
 B(3, {"nubi": [LX["nubi"], 33.0, 180], "moko": [LX["moko"], 27.5, 0], "lolo": [LX["lolo"], 25.0, 0]},
   [R("moko", [LX["moko"], 70], 0, speed=7.2, **TH), R("lolo", [LX["lolo"], 70], 0, speed=7.0, **TH),
    {"who": "nubi", "do": "wave", "at": 0.05, "face": "joy_open"}, HOP("nubi", "w1-0.1"),
    {"who": "nubi", "do": "turn", "yaw": 0, "at": os.environ.get("N3T", "w1+0.4")},
    R("nubi", [LX["nubi"], 70], os.environ.get("N3R", "w2+0.3"), through=True, speed=float(os.environ.get("N3", 4.0)))],
   [sh("nubi", "가슴 위 · 정면 · 살짝 줌인", "",
       cam="zoom_in", size=0.52, to_size=0.6, height="shoulder", az=200, el=9, side=-0.12, pass_by=True)],
   still_ok=True, acting={"listen": False}),
 # 4  one shot: the smile, then the camera swings round to the side and down to the feet
 B(4, {"mellow": [LX["mellow"], MY[4], 0]},
   [MW(4, 40), F("mellow", "happy"),
    F("mellow", "proud", "w1"), {"who": "mellow", "do": "nod", "at": "w1+0.1"},
    {"who": "mellow", "do": "eyes_open", "at": 0, "until": "w1"}],
   [sh("mellow", "얼굴 크게 → 옆으로 돌아 내려가 온몸과 발", "",
       cam="orbit", size=0.6, to_size=0.42, height="shoulder", to_height="chest", el=5, az=-14, to_az=-76, over=1.5,
       follow=True, pass_by=True, ok=["BACK"])]),
 # 5 ------------------------------------------------------------------ act 2: three little detours
 B(5, {"lolo": FROM([4.6, 9.6], [13.9, 16.5], 1.62)},
   [R("lolo", [13.9, 16.5], 0, **TH), F("lolo", "joy_open"),
    LOOK("lolo", "prop:puddle", "w2-0.1"), F("lolo", "wide", "w2"), F("lolo", "grin_open", "w4")],
   [sh("prop:puddle", "웅덩이 앞에 크게 · 낮게 · 멈춘 카메라", "",
       size=float(os.environ.get("S8", 0.26)), height="ground", az=-55, el=13, pass_by=True, ok=["TINY", "EDGE"])],
   props=[PUDDLE]),
 # 6  gag 1: low and close, the splash early
 B(6, {"lolo": [16.2, 19.6, -35], "mellow": [LX["mellow"], MY[6], 0]},
   [{"who": "lolo", "do": "splash", "at": float(os.environ.get("SPL_T", 0.0)), "to": list(PUD), "height": float(os.environ.get("SPL_H", 0.6))},
    F("lolo", "joy_open"), {"who": "lolo", "do": "resolve", "at": 1.0, "face": "grin_open"},
    Wk("mellow", [LX["mellow"], 40], 0, **TH), F("mellow", "happy")],
   [sh({"x": PUD[0], "y": PUD[1]}, "온몸 · 아주 낮고 가깝게 · 멈춘 카메라", "",
       size=0.54, height="ground", az=-76, el=1, pass_by=True)],
   props=[PUDDLE], still_ok=True, acting={"listen": False}),
 # 7
 B(7, {"moko": FROM([6.0, 24.5], [15.8, 30.0], 1.4)},
   [R("moko", [15.8, 30.0], 0, **TH), F("moko", "grin_open"),
    LOOK("moko", "prop:swing", 0.1), F("moko", "wide", "w1"), F("moko", "joy_open", "w3")],
   [sh(eval(os.environ.get("S10_ON", "{'x': 18.6, 'y': 33.2}")), "그네 너머에서 · 앞에 그네, 모코가 우리 쪽으로 달려와 커짐 · 멈춘 카메라", "", pass_by=True,
       **eval(os.environ.get("S7", "dict(size=0.4, height='chest', az=-52, el=3, ok=['BACK', 'EDGE', 'BLOCK', 'TINY'])")))],
   props=[SWING]),
 # 8  gag 2: seen from an angle, one full back-and-forth, forward = toward the lens
 B(8, {"moko": MOKO_SW, "mellow": [LX["mellow"], MY[8], 0]},
   [{"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "amp": 31, "period": SWING_P, "face": "joy_open"},
    Wk("mellow", [LX["mellow"], 60], 0, **TH), F("mellow", "happy")],
   [sh("moko", "비스듬한 앞 · 낮게 · 멈춘 카메라", "",
       size=float(os.environ.get("SW_S", 0.27)), height="chest", az=float(os.environ.get("SW_A", -74)), el=2, pose_at=float(os.environ.get("SW_T", 0.45)), pass_by=True, ok=["EDGE", "BACK", "BLOCK"])],
   props=[SWING], still_ok=True, acting={"listen": False}),
 # 9
 B(9, {"nubi": FROM([8.4, 40.5], [16.0, 47.2], 1.45)},
   [R("nubi", [16.0, 47.2], 0, **TH), F("nubi", "joy_open"),
    LOOK("nubi", "prop:sandbox", "w1-0.1"), F("nubi", "wide", "w1"), F("nubi", "grin_open", "w3")],
   [sh({"x": 17.0, "y": 49.3}, "모래밭 앞에 크게 · 낮게 · 멈춘 카메라", "",
       **eval(os.environ.get("S9", "dict(size=0.5, height='ground', az=-48, el=8)")), pass_by=True, ok=["TINY", "EDGE"])],
   props=[SAND]),
 # 10  gag 3: leap in, down into the sand (only the top of the head and the ears), pop up
 B(10, {"nubi": [16.2, 47.7, -50], "mellow": [LX["mellow"], MY[10], 0]},
   [{"who": "nubi", "do": "leap", "to": [SND[0] - 0.4, SND[1]], "at": float(os.environ.get("LP_T", 0.0)), "height": 1.7},
    {"who": "nubi", "do": "sink", "to": float(os.environ.get("SINK", 3.0)), "at": float(os.environ.get("SINK_T", 0.56)), "dur": float(os.environ.get("SINK_D", 0.3))},
    {"who": "nubi", "do": "pop", "at": float(os.environ.get("SINK_T", 0.56)) + float(os.environ.get("POP_O", 0.6)), "dur": float(os.environ.get("POP_D", 0.26))},
    F("nubi", "joy_open"), F("nubi", "joy_open", float(os.environ.get("SINK_T", 0.56)) + 0.62), F("nubi", "joy_open", float(os.environ.get("SINK_T", 0.56)) + 0.8),
    Wk("mellow", [LX["mellow"], 60], 0, **TH), F("mellow", "happy")],
   [sh({"x": SND[0], "y": SND[1]}, "모래 턱 높이 · 가깝게 · 멈춘 카메라", "",
       size=0.5, height="ground", az=-96, el=5, pass_by=True)],
   props=[SAND], still_ok=True, acting={"listen": False}),
 # 11  one shot: the nod, then down to the feet
 B(11, {"mellow": [LX["mellow"], MY[11], 0]},
   [MW(11, 70), F("mellow", "happy"), {"who": "mellow", "do": "nod", "at": "w5+0.1"}],
   [sh("mellow", "옆 낮게 발과 온몸 → 앞으로 돌아 올라가 얼굴", "",
       cam="orbit", size=0.5, to_size=0.5, height="ground", to_height="shoulder", el=3, az=-82, to_az=-22, over=1.6,
       follow=True, pass_by=True, ok=["BACK", "EDGE"])],
   acting={"listen": False}),
 # 12  from behind the puddle, high: the three playgrounds one above the other, Mellow far ahead at the arch
 B(12, {"mellow": [LX["mellow"], MY[12], 0], "nubi": [SND[0] - 0.4, SND[1], 60], "moko": MOKO_SW, "lolo": [PUD[0], PUD[1], 20]},
   [Wk("mellow", [LX["mellow"], 70], 0, **TH), F("mellow", "proud"), dict(SWINGING, amp=30, period=SWING_P),
    HOP("nubi", 0.2), HOP("nubi", 1.0),
    {"who": "lolo", "do": "splash", "at": 0.1, "height": 1.6}, F("lolo", "joy_open"), F("nubi", "joy_open")],
   [sh("mellow", "멜로 온몸 · 앞에서 함께 물러남 · 뒤 왼쪽에 놀이터의 세 친구가 멀어짐", "",
       **eval(os.environ.get("S15", "dict(cam='track_front', size=0.3, height='chest', az=26, el=6, side=0.2, follow=True)")),
       pass_by=True, ok=["BACK", "TINY", "EDGE", "BLOCK"])],
   props=PLAY, acting={"listen": False}),
 # 13 ------------------------------------------------------------------ act 3: the finish
 B(13, {"mellow": [4.6, MY[13], 22]},
   [Wk("mellow", [MX + 0.3, 62.0], 0, **MV), F("mellow", "happy"), LOOK("mellow", "prop:finish ribbon", 0.3, until="w6"),
    LOOK("mellow", [9.0, 72.0, 3.0], "w5+0.05"), F("mellow", "proud", "w7-0.1")],
   [sh("mellow", "멜로 뒤 낮게, 풍선문 → 옆 앞으로 돌아 얼굴 (한 컷)", "",
       **eval(os.environ.get("S13", "dict(cam='orbit', size=0.62, to_size=0.56, height='ground', to_height='chest', az=-168, to_az=-32, el=-6, over=1.1)")), follow=True, pass_by=True, ok=["BACK", "EDGE"])],
   props=[RIB]),
 # 14  the gasp: still playing -> freeze -> big eyes, round mouth -> then the smile
 B(14, {"nubi": [SND[0] - 0.4, SND[1], 52], "moko": MOKO_ST, "lolo": LOLO_ST},
   [F("moko", "determined"), F("lolo", "determined"),
    F("nubi", "determined"), LOOK("nubi", FINISH, 0.05),
    {"who": "nubi", "do": "surprise", "at": 0.05, "then": "joy_open", "then_at": 0.88},
    LOOK("moko", FINISH, 0.7), {"who": "moko", "do": "surprise", "at": 0.86, "then": "joy_open", "then_at": 1.84},
    LOOK("lolo", FINISH, 0.7),
    {"who": "lolo", "do": "surprise", "at": 0.92, "then": "joy_open", "then_at": 1.86},
    {"who": "nubi", "do": "eyes_open", "at": 0}, {"who": "moko", "do": "eyes_open", "at": 0}, {"who": "lolo", "do": "eyes_open", "at": 0}],
   [sh("nubi", "얼굴 가까이 (0.9초) · 살짝 줌인", "", cam="zoom_in", size=0.56, to_size=0.62, height="shoulder", az=52, el=9, pass_by=True),
    sh(eval(os.environ.get("G_ON", "{'x': 16.9, 'y': 31.2}")), "그네 앞에 선 모코와 로로 · 가슴 위 · 두 얼굴이 우리 쪽", "", at=0.9, size=float(os.environ.get("G_S", 0.36)), height="shoulder", az=float(os.environ.get("G_AZ", 2)), side=float(os.environ.get("G_SIDE", 0.0)),
       pass_by=True, ok=["BACK", "EDGE", "BLOCK"])],
   props=PLAY, acting={"listen": False},
   not_shown={"gasp": "the gasp is the acting kit's staged surprise (lids, eyes, brows, mouth)"}),
 # 15  looks at the ribbon -> the friends laugh and hop far behind him -> he looks back
 B(15, {"mellow": [MX + 0.2, MY[15], 4], "nubi": [11.5, 45.5, 36], "moko": MOKO_ST, "lolo": LOLO_ST},
   [Wk("mellow", [MX, 62.3], 0, **MV), F("mellow", "happy"),
    LOOK("mellow", "prop:finish ribbon", 0.2, until="w7+0.55"), F("mellow", "concern", "w6"),
    R("nubi", NUBI_ED[:2], 0.38), {"who": "nubi", "do": "wave", "at": "w7+0.1", "face": "joy_open"}, HOP("nubi", "w7+0.3"), HOP("nubi", "w7+0.85"), F("nubi", "joy_open"),
    LOOK("mellow", [NUBI_ED[0], NUBI_ED[1], 3.0], "w7+0.45"), {"who": "mellow", "do": "turn", "yaw": -75, "at": "w7+0.5"},
    {"who": "mellow", "do": "turn", "yaw": -140, "at": "w7+1.02"}, F("mellow", "happy", "w7+0.9")],
   [sh("mellow", "온몸과 리본 · 낮게 비스듬히 · 멈춘 카메라", "",
       size=0.4, height="ground", az=-28, el=2, pose_at=0.9, pass_by=True, ok=["BACK"]),
    sh("mellow", "가슴 위 · 리본 너머 · 왼쪽 뒤에 웃는 누비 · 멈춘 카메라", "",
       at="w6+0.2", **eval(os.environ.get("S20", "dict(size=0.44, height='shoulder', az=-14, side=0.24)")), pose_at="w7", pass_by=True, ok=["BACK", "EDGE", "BLOCK"])],
   props=[RIB] + PLAY, still_ok=True, acting={"listen": False}, sfx=[["amb_playground", "w7+0.25", 0.5]]),
 # 16  one shot: he turns round to us, waves, reaches out
 B(16, {"mellow": [MX, 62.3, -140]},
   [{"who": "mellow", "do": "turn", "yaw": 180, "at": 0.0}, F("mellow", "joy_open"),
    {"who": "mellow", "do": "wave", "at": 0.55, "face": "joy_open"}, {"who": "mellow", "do": "reach", "to": [4.0, 45.0], "at": "w3"}],
   [sh("mellow", "친구들 쪽에서 · 가슴 위 → 얼굴 · 천천히 줌인", "",
       cam="zoom_in", size=0.46, to_size=0.6, height="shoulder", az=172, pose_at=0.6, pass_by=True, ok=["BACK"])],
   props=[RIB], still_ok=True),
 # 17
 B(17, {"nubi": FROM([-2.0, 44.5], [FIN["nubi"], 61.9], 2.25, 7.6 * VK), "moko": FROM([-7.5, 44.5], [FIN["moko"], 61.9], 2.0, 7.8 * VK),
        "lolo": FROM([5.0, 43.5], [FIN["lolo"], 61.9], 2.3, 8.0 * VK), "mellow": [MX, 62.3, 180]},
   [R("nubi", [FIN["nubi"], 61.9], 0, speed=7.6, **MV), R("moko", [FIN["moko"], 61.9], 0, speed=7.8, **MV),
    R("lolo", [FIN["lolo"], 61.9], 0, speed=8.0, **MV),
    F("nubi", "joy_open"), F("moko", "grin_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    {"who": "mellow", "do": "wave", "at": 0.1, "face": "joy_open"}, {"who": "mellow", "do": "turn", "yaw": 0, "at": "w5"}],
   [sh("nubi", "달려오는 셋 · 비스듬한 앞 · 멈춘 카메라", "",
       **eval(os.environ.get("S22", "dict(cam='hold', size=0.23, height='chest', az=-60, el=10, side=float(os.environ.get('S22S', 0.1)), pose_at=0.35)")), pass_by=True, ok=["BACK", "EDGE", "BLOCK"]),
    sh(eval(os.environ.get("S23_ON", "{'x': 0.0, 'y': 60.5}")), "조금 위 정면 · 멜로는 가운데 오른쪽, 셋이 빈 자리로 들어옴 · 멈춘 카메라", "", at="w1+0.05", **eval(os.environ.get("S23", "dict(size=0.25, height='high', az=-3, el=18)")), pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])],
   props=[RIB], acting={"listen": False}, contacts=CONTACT),
 # 18  one shot, no cut: they look at each other and at the ribbon, bend the knees and jump over it together on "three"
 B(18, {k: [FIN[k], 61.9, 0] for k in FIN},
   [F("nubi", "proud"), F("moko", "proud"), F("lolo", "proud"), F("mellow", "proud"),
    LOOK("nubi", "mellow", 0.1, until="w1-0.1", then="prop:finish ribbon"), LOOK("lolo", "mellow", 0.2, until="w1", then="prop:finish ribbon"),
    LOOK("moko", "nubi", 0.15, until="w1-0.05", then="prop:finish ribbon"), LOOK("mellow", "lolo", 0.1, until="w0+0.3", then="nubi"),
    LOOK("mellow", "prop:finish ribbon", "w1+0.05")] +
   [HOP(k, "w2%+.2f" % o, do="jump", dy=3.8, height=h) for k, o, h in
    (("nubi", -0.04, 2.6), ("moko", 0.0, 2.4), ("lolo", -0.02, 2.3), ("mellow", 0.04, 1.9))] +
   [{"who": k, "do": "pose", "pose": {"torso.pitch": pch, "arms.raise": [55, 55], "arms.swing": [20, -20]}, "at": "w3%+.2f" % o}
    for k, o, pch in (("nubi", 0.0, 14), ("moko", 0.05, -10), ("lolo", 0.02, 12), ("mellow", 0.1, 9))] +
   [{"who": k, "do": "pose", "pose": "neutral", "at": "w3%+.2f" % (o + 0.3)} for k, o in (("nubi", 0.0), ("moko", 0.05), ("lolo", 0.02), ("mellow", 0.1))] +
   [LOOK("moko", "mellow", "w4"), LOOK("lolo", "mellow", "w4"), LOOK("nubi", "mellow", "w4"), LOOK("mellow", "moko", "w4", until="w6", then="lolo")] +
   ([Wk("nubi", NB19[:2], os.environ.get("NB_T", "w5"), speed=3.2)] if os.environ.get("NB_W", "0") == "1" else []),
   [sh({"x": 0.0, "y": 65.2}, "넷 온몸 · 정면 · 멈춘 카메라 (한 컷)", "", **eval(os.environ.get("S18", "dict(size=0.265, az=-8, height='chest', el=8, face_y=0.52, pose_at='w3+0.1')")), pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
 # 19  arms up, then the hug: Moko and Lolo from the sides, Nubi from behind
 B(19, {"nubi": NB19 if os.environ.get("NB_W", "0") == "1" else [FIN["nubi"], 65.7, 0], "moko": [FIN["moko"], 65.7, 0], "mellow": [MX, 65.7, 0], "lolo": [FIN["lolo"], 65.7, 0], "tali": [16.5, 60.5, 75]},
   [HOP("moko", 0.12, "proud", do="jump", dx=HUG["moko"][0] - FIN["moko"], dy=0.2, height=1.0), Wk("lolo", HUG["lolo"][:2], 0.1, speed=3.4), dict(R("nubi", HUG["nubi"][:2], 0.0, speed=float(os.environ.get("N19", 7.5))), **eval(os.environ.get("N19K", "{}"))),
    {"who": "moko", "do": "turn", "yaw": -28, "at": 1.0}, {"who": "lolo", "do": "turn", "yaw": 28, "at": 0.62}, {"who": "nubi", "do": "turn", "yaw": 0, "at": float(os.environ.get("CL_T", 1.0)) - 0.1},
    {"who": "nubi", "do": "climb", "to": float(os.environ.get("PIG", 1.9)), "dur": 0.3, "at": float(os.environ.get("CL_T", 1.0))}, LOOK("nubi", "ahead", 0.7)] +
   [{"who": k, "do": "pose", "pose": {"arms.raise": [24, 24]}, "at": 0.02} for k in ("mellow",)] +
   [{"who": k, "do": "pose", "pose": ARMS, "at": "w2%+.2f" % o} for k, o in (("moko", 0.0), ("lolo", 0.06), ("nubi", 0.2))] +
   [{"who": "mellow", "do": "pose", "pose": {"arms.raise": [38, 38], "head.tilt": -6}, "at": "w2+0.1"},
    F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    Wk("tali", TALI_IN[:2], 0, speed=4.2, **MV), F("tali", "joy_open")],
   [sh("mellow", "넷이 꼭 붙음 · 가슴 위 · 조금 위에서 · 천천히 돌기", "",
       cam="zoom_in", size=0.24, to_size=float(os.environ.get("HUG_S", 0.36)), height="shoulder", az=4, el=10, side=-0.07, pass_by=True, ok=["BACK", "BLOCK", "EDGE"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
 # 20
 B(20, dict(HUG, tali=TALI_IN),
   [{"who": k, "do": "pose", "pose": ARMS, "at": 0.0} for k in ("moko", "lolo", "nubi")] +
   [{"who": "nubi", "do": "climb", "to": float(os.environ.get("PIG", 1.9)), "dur": 0.0, "at": 0.0}] +
   [F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "happy"), F("tali", "joy_open"),
    {"who": "mellow", "do": "pose", "pose": {"head.tilt": 22, "head.nod": 6}, "at": 0.38},
    {"who": "mellow", "do": "wink", "side": "r", "at": 0.45},
    {"who": "mellow", "do": "pose", "pose": "neutral", "at": 1.0},
    Wk("tali", TALI1[:2], 0.95, speed=4.2), {"who": "tali", "do": "turn", "yaw": TALI1[2], "at": 1.9},
    {"who": "tali", "do": "wave", "at": 2.1, "face": "joy_open"},
    ],
   [sh("mellow", "얼굴 크게 · 조금 위에서 비스듬히", "", size=float(os.environ.get("S26", 0.38)), height="high", az=8, el=float(os.environ.get("WINK_E", 16)), pass_by=True, ok=["EDGE", "BLOCK"]),
    sh(eval(os.environ.get("S27_ON", "{'x': 3.1, 'y': 65.0}")), "다섯이 함께 · 정면 · 탈리는 리본 뒤에서 어깨 너머로 · 아주 천천히 줌인", "",
       at="w3-0.1", **eval(os.environ.get("S27", "dict(cam='zoom_in', size=0.25, to_size=0.262, height='chest', az=-6, el=7)")), pass_by=True, ok=["EDGE", "BLOCK", "BACK", "TINY"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
]
assert len(beats) == len(L) == 21
for b_ in beats:
    if RIB not in b_["props"]:
        b_["props"].append(RIB)
# what the child feels / what happens, per beat (for the storyboard note and the sheet)
FEEL = ["두근두근: 곧 출발!", "신난다, 빠르다!", "어? 멜로는 왜 천천히 가지? (궁금함, 귀여움)", "빨리 와! (조급함, 응원)",
        "괜찮아, 내 걸음으로 (편안함)", "어, 저게 뭐지? (호기심)", "첨벙! 나도 하고 싶다 (웃음 1)", "이번엔 모코가? (기대)",
        "휙휙, 시원하다 (웃음 2)", "누비까지?! (웃음의 예고)", "폴짝, 푹! (웃음 3)", "멜로는 아직도 걷고 있네 (정이 든다)",
        "어? 멜로가 다 지나갔어! (알아챔)", "멜로가 1등이다! (놀람, 뿌듯함)", "헉! (기쁜 놀람)", "왜 멈추지? (조용한 궁금함)",
        "같이 가자고 기다려 줬구나 (뭉클함)", "달려간다! (반가움)", "하나, 둘, 셋! (함께 세는 즐거움)", "꼭 안아 주기 (따뜻함)",
        "함께라서 좋다. 한 번 더 보고 싶다"]
ACT = ["출발선을 따라 비스듬히: 왼쪽 앞에 크게 탈리 (얼굴이 우리 쪽, 폭죽통은 얼굴 반대편 손에), 그 뒤로 멜로, 로로, 모코, 누비. 탈리만 말한다. 1.90초에 팡, 종이는 탈리 머리 왼쪽 위로 터진다. 2.25초에 컷",
       "트랙 앞 낮은 정면: 로로, 모코, 누비 셋이 우리 쪽으로 달려온다 (끝에 누비가 오른쪽으로 나간다). 이어서 비스듬한 앞에서 함께 달리는 카메라, 깃대 둘이 렌즈 앞을 스친다 (3.5~3.7초, 4.75~5.0초)",
       "멜로가 작은 걸음으로 걷는다 (입 다문 미소). 발 가까이: 말 6.21 / 6.70 / 7.17초에 발이 6.16 / 6.67 / 7.19초에 딛는다",
       "누비가 돌아서서 부른다 (이때만 입을 연다), 손을 흔들고 폴짝 뛴 뒤 다시 달려간다. 뒤에 풍선문과 리본",
       "멜로가 다문 미소로 끄덕이고, 'Step' 말에 입을 연다. 카메라가 옆으로 돌아 내려가 걷는 온몸과 발이 보인다",
       "앞에 큰 웅덩이. 로로가 깃대 옆을 지나 웅덩이 쪽으로 달려와 커진다 (머리는 끝까지 안에, 끝에 왼쪽 아가미가 가장자리에 걸린다)",
       "로로가 말하며 뛰어 14.2초쯤 착지, 물방울 왕관은 14.3~14.5초 ('splash' 말 안). 그 뒤 입을 다문다. 뒤 트랙으로 멜로가 지나간다",
       "그네 너머에서: 앞에 그네 틀과 자리, 모코가 트랙에서 우리 쪽으로 달려와 커진다. 카메라는 멈춰 있다",
       "모코가 그네에 앉아 말하며 뒤 → 앞(렌즈 쪽으로 커짐) → 뒤로 한 번 흔든다. 말이 끝나면 다문 미소",
       "앞에 모래밭. 누비가 깃대를 피해 비스듬히 달려와 커진다. 몸을 지나는 기둥이 없다 (모래밭 안의 삽이 발 앞에 서 있다)",
       "누비가 뛰어들어 모래 속으로 쑥 (약 21.0~21.3초에 머리 꼭대기와 눈만) → 모래를 튀기며 올라와 웃는다",
       "옆에서 걷는 멜로의 온몸 → 카메라가 앞으로 돌아 올라가 얼굴 (S07과 반대 방향). 발 22.66 / 23.23 / 23.80초",
       "멜로가 앞에서 우리 쪽으로 걸어온다. 뒤 왼쪽에 모래밭의 누비, 그네의 모코, 멀리 웅덩이의 로로. 25.3초부터 화면 아래에 리본과 바둑판 줄",
       "멜로의 뒷모습과 풍선문 → 카메라가 오른쪽으로 돌아 리본 앞의 멜로. 'first'(27.9초)에 얼굴이 우리 쪽으로 온다",
       "누비: 힘주던 얼굴 → 큰 눈과 동그란 입. 이어서 그네 앞에 선 모코와 로로가 우리 쪽을 보고 놀란다. 로로 옆에 기둥이 없다",
       "멜로가 리본 앞에서 멈춘다. 리본 너머 정면에서: 왼쪽 뒤로 누비가 달려와 손을 흔들고 폴짝 뛴다. 멜로가 고개를 왼쪽으로 (누비 쪽으로) 돌리고 몸도 돌린다",
       "멜로가 친구들 쪽을 보고 손을 흔든 뒤 한 손을 내민다. 'Come'에 이미 얼굴이 우리 쪽이다",
       "세 친구가 달려온다 (다문 입, 힘주는 얼굴). 이어서 조금 위 정면: 손 흔드는 멜로 옆으로 셋이 들어와 넷이 리본 앞에 나란히 선다. 처음부터 넷이 모두 보인다",
       "정면, 멈춘 카메라, 한 컷: 넷이 서로와 리본을 본다 (입 다문 미소) → 무릎을 굽힌다 → 'three'에 함께 리본을 뛰어넘으며 웃는다 → 착지 뒤 입을 다문다. 위에는 풍선문",
       "누비가 멜로 옆에서 뒤로 돌아 들어가 등에 업힌다 (그 전에 얼굴이 보인다). 모코는 옆에서 폴짝 뛰어 붙고 로로가 반대쪽에 붙는다. 누구도 남의 몸을 지나지 않는다",
       "붙어 선 넷 (첫 장부터 누비가 등 위, 네 친구의 눈이 모두 안에). 마지막: 정면, 풍선문 아래 넷과 왼쪽에 리본 뒤로 걸어 들어온 탈리. 다섯 얼굴이 모두 우리 쪽"]
# ---------------------------------------------------------------- mouths (CEO rule, 2026-12-23)
# A closed smile is the resting face. A mouth opens only while that friend speaks, for a real laugh or for a gasp,
# and closes again. Never all friends open at once, except the hop on "three" and its landing (beat 18).
# OPENS[beat] = [(who, face, from, to, reason)]; every other open-mouth cue of the plan is turned into a closed face.
OPEN_FACES = ("joy_open", "grin_open", "happy", "joy", "grin", "pop_joy", "talk", "surprise", "relief")
OPENS = {
    0: [("tali", "talk", 0.0, "w3+0.3", "says: Ready, set..."), ("nubi", "joy_open", "w4+0.1", "end", "laughs at the pop")],
    1: [("lolo", "joy_open", 0.3, 1.3, "laughs as they zoom off")],
    3: [("nubi", "grin_open", 0.0, "w2-0.05", "calls: Hurry, Mellow!")],
    4: [("mellow", "happy", "w2-0.08", "end", "says: Step, step, step")],
    6: [("lolo", "joy_open", 0.0, 0.95, "says: Just one splash!")],
    8: [("moko", "joy_open", 0.0, 0.9, "says: Just one swing!")],
    10: [("nubi", "joy_open", 0.0, 0.5, "says: Just one jump!"), ("nubi", "joy_open", 1.24, "end", "laughs as he pops out of the sand")],
    12: [("lolo", "joy_open", 0.75, 1.5, "laughs at her second splash")],
    14: [("nubi", "surprise", 0.05, 0.88, "gasp"), ("moko", "surprise", 0.86, "end", "gasp"), ("lolo", "surprise", 0.92, "end", "gasp")],
    15: [("nubi", "joy_open", "w7+0.3", "end", "laughs: the sound that makes Mellow look back")],
    16: [("mellow", "joy_open", 0.0, "end", "says: Come on, friends, let's finish together!")],
    18: [(k, "joy_open", "w2-0.02", "w3+0.35", "the shared hop on three and the landing") for k in ("nubi", "moko", "lolo", "mellow")],
    19: [("nubi", "joy_open", 0.0, 1.1, "cheers"), ("lolo", "joy_open", 0.1, 0.9, "cheers")],
}
REST = dict(mellow="proud", tali="proud", nubi="proud", moko="proud", lolo="proud")
TM = json.load(open(os.path.join(ROOT, "bounce", "clips", "mellow_race2", "timings.json")))
_wt = [t_[0] if isinstance(t_, list) else t_ for t_ in TM["times"]]
_n0 = [0]
for l_ in L:
    _n0.append(_n0[-1] + len(l_.split()))
_b0 = [_wt[k_] for k_ in _n0[:-1]] + [TM["duration"]]


def _sec(i, at):
    """Seconds from the start of beat i for a cue time (number, 'w3+0.1' or 'end')."""
    if isinstance(at, (int, float)):
        return float(at)
    if at == "end":
        return _b0[i + 1] - _b0[i]
    m_ = re.match(r"w(\d+)([+-][\d.]+)?$", at)
    return _wt[_n0[i] + int(m_.group(1))] - _b0[i] + float(m_.group(2) or 0)


def mouths():
    for i, b in enumerate(beats):
        wins = [(w, _sec(i, a), _sec(i, z)) for w, _f, a, z, _r in OPENS.get(i, [])]
        runs = {d["who"] for d in b["do"] if d.get("do") == "run"}
        rest = lambda w: "determined" if w in runs else REST[w]
        inside = lambda w, t: any(w == w_ and a - 0.02 <= t < z for w_, a, z in wins)
        out = []
        for d in b["do"]:
            w, t = d.get("who"), _sec(i, d.get("at", 0))
            if d.get("do") == "face":
                fw = [f_ for (w_, f_, a_, z_, _r) in OPENS.get(i, []) if w_ == w and _sec(i, a_) - 0.02 <= t < _sec(i, z_)]
                if fw:                                    # the open window owns the face here
                    if fw[0] == "surprise":
                        continue
                    d = dict(d, face=fw[0])
                    out.append(d)
                    continue
                if d["face"] in OPEN_FACES:
                    d = dict(d, face=rest(w))
            else:
                for k in ("face", "then", "face_after"):
                    if d.get(k) in OPEN_FACES and not (k == "face" and d.get("do") == "surprise") and not inside(w, t):
                        d = dict(d, **{k: rest(w)})
                if d.get("do") == "surprise" and "then" not in d:
                    d = dict(d, then=rest(w))
            out.append(d)
        for w, f, a, z, _r in OPENS.get(i, []):
            if f != "surprise":
                out.append(F(w, f, a))
            if z != "end":
                out.append(F(w, rest(w), z))
        b["do"] = out
        b["mouths"] = [[w, f, a, z, r] for w, f, a, z, r in OPENS.get(i, [])]


if os.environ.get("MOUTHS", "1") == "1":
    mouths()

for b_, f_, a_ in zip(beats, FEEL, ACT):
    b_["feel"], b_["act_ko"] = f_, a_
plan = {"cast": {k: k for k in ("nubi", "moko", "lolo", "mellow", "tali")}, "heights": True, "acting": True,
        "motion": "smooth", "look": "kids_golden", "title": "Step, Step, Mellow!", "beats": beats}
for out in (os.path.join(ROOT, "bounce", "clips", "mellow_race2", "plan.json"), os.path.join(HERE, "plan.json")):
    json.dump(plan, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(beats), "beats,", N[0], "shots")
