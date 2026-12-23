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
FIN = dict(nubi=-4.35, moko=-1.45, mellow=1.45, lolo=4.35)       # side by side at the ribbon
TALI0 = [16.5, -1.0, 40]
TALI1 = [8.6, 67.8, 15]            # at the end: the same place in the picture as at the start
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


CONTACT = [["nubi", "moko", 0, "end"], ["moko", "mellow", 0, "end"], ["mellow", "lolo", 0, "end"]]
MV, TH = {"from": "moving"}, {"from": "moving", "through": True}
SWINGING = {"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "face": "joy_open"}

FINISH = [2.0, 62.0, 3.0]                  # where the friends look when Mellow is at the ribbon
MX = FIN["mellow"]
HUG = {"moko": [MX - float(os.environ.get("HGX", 2.88)), 65.9, -28], "lolo": [MX + float(os.environ.get("HGX", 2.88)), 65.9, 28], "nubi": [MX + float(os.environ.get("NBX", -0.1)), float(os.environ.get("NBY", 64.5)), 0], "mellow": [MX, 65.7, 0]}
ALLC = [[a_, b_, -1.0, "end"] for a_, b_ in (("nubi", "moko"), ("moko", "mellow"), ("mellow", "lolo"), ("nubi", "mellow"), ("nubi", "lolo"))]
ARMS = {"arms.swing": [88, 88], "arms.raise": [-30, -30], "arms.twist": [0, 0], "head.tilt": 8}
SWING_P = float(os.environ.get("SWING_P", 1.648))      # one full back-and-forth inside the swing shot
START = dict(size=float(os.environ.get("ST_S", 0.24)), height="chest", az=float(os.environ.get("ST_A", -42)), el=0, side=float(os.environ.get("ST_SD", -0.34)), pass_by=True, ok=["BACK", "EDGE", "BLOCK", "TINY"])
ROW = dict(size=float(os.environ.get("ROW_SIZE", 0.3)), height="ground", az=-32, el=-2, pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])
ROW_ON = ["moko", "mellow"]
MOKO_ST, LOLO_ST = [18.6, 32.8, 28], [14.2, 30.6, 28]
NUBI_ED = [10.8, 52.0, 40]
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
    {"who": "tali", "do": "hold", "item": "party_popper", "at": 0}, F("tali", "grin_open"),
    LOOK("tali", "moko", 0.1), {"who": "tali", "do": "popper", "at": "w4"}, {"who": "tali", "do": "eyes_open", "at": "w3"},
    R("nubi", [LX["nubi"], 40], os.environ.get("N0R", "w4"), through=True, **eval(os.environ.get("N0K", "{'start': 'stand'}"))), R("moko", [LX["moko"], 40], "w4+0.07", through=True, speed=7.2),
    R("lolo", [LX["lolo"], 40], "w4+0.13", through=True, speed=7.0),
    {"who": "mellow", "do": "eyes_open", "at": "w4-0.1"}, LOOK("mellow", "ahead", "w4+0.1"),
    Wk("mellow", [LX["mellow"], 30], "w4+0.12", through=True)],
   [sh(eval(os.environ.get("S1_ON", "'lolo'")), "낮고 가깝게 · 출발선을 따라 비스듬히: 앞에서부터 멜로, 로로, 모코, 누비 · 탈리는 왼쪽", "",
       **eval(os.environ.get("S1", "dict(cam='zoom_in', size=0.175, to_size=0.18, height='chest', az=-62, el=5, side=0.17)")), pass_by=True, ok=["EDGE", "BLOCK", "BACK", "TINY"]),
    sh("tali", "탈리(왼쪽)와 출발선의 친구들 · 낮게 · 멈춘 카메라", "", at="w2", **START)],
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
   [sh("tali", "(같은 컷이 이어짐)", "", cont=True, **START),
    sh("moko", "얼굴 → 넓게 · 앞에서 물러나며 줌아웃 · 살짝 기울임", "",
       at="w1+0.25", cam="track_front", size=0.27, to_size=0.24, height="chest", az=-44, el=7, side=0.06, follow=True, pass_by=True, roll=3, to_roll=7)],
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
 B(5, {"lolo": FROM([4.6, 9.6], [14.6, 20.2], 1.62)},
   [R("lolo", [14.6, 20.2], 0, **TH), F("lolo", "joy_open"),
    LOOK("lolo", "prop:puddle", "w2-0.1"), F("lolo", "wide", "w2"), F("lolo", "grin_open", "w4")],
   [sh("prop:puddle", "웅덩이 앞에 크게 · 낮게 · 멈춘 카메라", "",
       size=0.26, height="ground", az=-55, el=9, pass_by=True, ok=["TINY", "EDGE"])],
   props=[PUDDLE]),
 # 6  gag 1: low and close, the splash early
 B(6, {"lolo": [15.6, 20.9, -60], "mellow": [LX["mellow"], MY[6], 0]},
   [{"who": "lolo", "do": "splash", "at": float(os.environ.get("SPL_T", 0.0)), "to": list(PUD), "height": float(os.environ.get("SPL_H", 0.6))},
    F("lolo", "joy_open"), {"who": "lolo", "do": "resolve", "at": 1.0, "face": "grin_open"},
    Wk("mellow", [LX["mellow"], 40], 0, **TH), F("mellow", "happy")],
   [sh({"x": PUD[0], "y": PUD[1]}, "온몸 · 아주 낮고 가깝게 · 멈춘 카메라", "",
       size=0.54, height="ground", az=-76, el=1, pass_by=True)],
   props=[PUDDLE], still_ok=True, acting={"listen": False}),
 # 7
 B(7, {"moko": FROM([6.0, 23.5], [15.2, 30.6], 1.4)},
   [R("moko", [15.2, 30.6], 0, **TH), F("moko", "grin_open"),
    LOOK("moko", "prop:swing", 0.1), F("moko", "wide", "w1"), F("moko", "joy_open", "w3")],
   [sh("moko", "얼굴 앞에서 → 등 뒤로 돌아 그네가 보임 (한 컷)", "", pass_by=True, **eval(os.environ.get("S7", "{'cam': 'orbit', 'size': 0.5, 'to_size': 0.4, 'az': -40, 'to_az': 150, 'over': 0.7, 'height': 'shoulder', 'to_height': 'chest', 'el': 6, 'follow': True, 'ok': ['BACK', 'EDGE', 'BLOCK']}")))],
   props=[SWING]),
 # 8  gag 2: seen from an angle, one full back-and-forth, forward = toward the lens
 B(8, {"moko": MOKO_SW, "mellow": [LX["mellow"], MY[8], 0]},
   [{"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "amp": 31, "period": SWING_P, "face": "joy_open"},
    Wk("mellow", [LX["mellow"], 60], 0, **TH), F("mellow", "happy")],
   [sh("moko", "비스듬한 앞 · 낮게 · 멈춘 카메라", "",
       size=float(os.environ.get("SW_S", 0.27)), height="chest", az=float(os.environ.get("SW_A", -74)), el=2, pose_at=float(os.environ.get("SW_T", 0.45)), pass_by=True, ok=["EDGE", "BACK", "BLOCK"])],
   props=[SWING], still_ok=True, acting={"listen": False}),
 # 9
 B(9, {"nubi": FROM([0.0, 44.4], [15.2, 49.2], 1.45)},
   [R("nubi", [15.2, 49.2], 0, **TH), F("nubi", "joy_open"),
    LOOK("nubi", "prop:sandbox", "w1-0.1"), F("nubi", "wide", "w1"), F("nubi", "grin_open", "w3")],
   [sh({"x": 17.0, "y": 49.3}, "모래밭 앞에 크게 · 낮게 · 멈춘 카메라", "",
       **eval(os.environ.get("S9", "dict(size=0.5, height='ground', az=-48, el=8)")), pass_by=True, ok=["TINY", "EDGE"])],
   props=[SAND]),
 # 10  gag 3: leap in, down into the sand (only the top of the head and the ears), pop up
 B(10, {"nubi": [15.7, 49.25, -84], "mellow": [LX["mellow"], MY[10], 0]},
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
    LOOK("mellow", [14.0, 63.5, 3.0], "w6+0.1"), F("mellow", "proud", "w7-0.1")],
   [sh("mellow", "멜로 뒤 낮게, 풍선문 → 옆 앞으로 돌아 얼굴 (한 컷)", "",
       **eval(os.environ.get("S13", "dict(cam='orbit', size=0.62, to_size=0.56, height='ground', to_height='chest', az=-168, to_az=-25, el=-6, over=1.25)")), follow=True, pass_by=True, ok=["BACK", "EDGE"])],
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
    sh(eval(os.environ.get("G_ON", "{'x': 16.4, 'y': 31.7}")), "그네 앞에 선 모코와 로로 · 가슴 위 · 두 얼굴이 우리 쪽", "", at=0.9, size=float(os.environ.get("G_S", 0.36)), height="shoulder", az=float(os.environ.get("G_AZ", 2)), side=float(os.environ.get("G_SIDE", 0.0)),
       pass_by=True, ok=["BACK", "EDGE", "BLOCK"])],
   props=PLAY, acting={"listen": False},
   not_shown={"gasp": "the gasp is the acting kit's staged surprise (lids, eyes, brows, mouth)"}),
 # 15  looks at the ribbon -> the friends laugh and hop far behind him -> he looks back
 B(15, {"mellow": [MX + 0.2, MY[15], 4], "nubi": NUBI_ED, "moko": MOKO_ST, "lolo": LOLO_ST},
   [Wk("mellow", [MX, 62.3], 0, **MV), F("mellow", "happy"),
    LOOK("mellow", "prop:finish ribbon", 0.2, until="w7+0.55"), F("mellow", "concern", "w6"),
    {"who": "nubi", "do": "wave", "at": "w7+0.1", "face": "joy_open"}, HOP("nubi", "w7+0.3"), HOP("nubi", "w7+0.85"), F("nubi", "joy_open"),
    LOOK("mellow", [NUBI_ED[0], NUBI_ED[1], 3.0], "w7+0.62"), F("mellow", "happy", "w7+0.9")],
   [sh("mellow", "온몸과 리본 · 낮게 비스듬히 · 멈춘 카메라", "",
       size=0.4, height="ground", az=-28, el=2, pose_at=0.9, pass_by=True, ok=["BACK"]),
    sh("mellow", "가슴 위 · 리본 너머 · 멀리 뒤에 놀이터 · 멈춘 카메라", "",
       at="w6+0.2", size=0.46, height="shoulder", az=58, pose_at="w7", pass_by=True, ok=["BACK"])],
   props=[RIB] + PLAY, still_ok=True, acting={"listen": False}, sfx=[["amb_playground", "w7+0.25", 0.5]]),
 # 16  one shot: he turns round to us, waves, reaches out
 B(16, {"mellow": [MX, 62.3, 4]},
   [{"who": "mellow", "do": "turn", "yaw": 180, "at": 0.0}, F("mellow", "joy_open"),
    {"who": "mellow", "do": "wave", "at": 0.55, "face": "joy_open"}, {"who": "mellow", "do": "reach", "to": [4.0, 45.0], "at": "w3"}],
   [sh("mellow", "친구들 쪽에서 · 가슴 위 → 얼굴 · 천천히 줌인", "",
       cam="zoom_in", size=0.46, to_size=0.6, height="shoulder", az=172, pose_at=0.6, pass_by=True, ok=["BACK"])],
   props=[RIB], still_ok=True),
 # 17
 B(17, {"nubi": FROM([1.5, 44.5], [FIN["nubi"], 61.9], 2.25, 7.6 * VK), "moko": FROM([6.0, 43.0], [FIN["moko"], 61.9], 2.3, 7.8 * VK),
        "lolo": FROM([10.0, 41.5], [FIN["lolo"], 61.9], 2.3, 8.0 * VK), "mellow": [MX, 62.3, 180]},
   [R("nubi", [FIN["nubi"], 61.9], 0, speed=7.6, **MV), R("moko", [FIN["moko"], 61.9], 0, speed=7.8, **MV),
    R("lolo", [FIN["lolo"], 61.9], 0, speed=8.0, **MV),
    F("nubi", "joy_open"), F("moko", "grin_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    {"who": "mellow", "do": "wave", "at": 0.1, "face": "joy_open"}, {"who": "mellow", "do": "turn", "yaw": 0, "at": "w5"}],
   [sh("moko", "셋이 달려와 커짐 · 낮게 · 멈춘 카메라", "",
       cam="hold", size=0.28, height="ground", az=float(os.environ.get("R_AZ", -36)), el=4, side=0.1, pose_at=0.3, pass_by=True, ok=["BACK", "EDGE", "BLOCK"]),
    sh({"x": 0.0, "y": 62.0}, "조금 위 비스듬한 앞 · 멜로는 가운데 오른쪽, 셋이 빈 자리로 들어옴 · 멈춘 카메라", "", at="w1+0.05", **eval(os.environ.get("S23", "dict(size=0.28, height='high', az=-5, el=18)")), pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])],
   props=[RIB], acting={"listen": False}, contacts=CONTACT),
 # COUNT3 (the returning ritual of every film: "one" nod, "two" crouch, "three" hop). Until the motion team's shared
 # move "count3" (driven by the three word times w0, w1, w2) is ready, it is built here from nod / resolve / jump:
 # replace the three list comprehensions below with one {"do": "count3"} per friend.
 # 18  one shot, no cut: one (nod), two (crouch), three (jump), wobble, laugh, go to Mellow
 B(18, {k: [FIN[k], 61.9, 0] for k in FIN},
   [{"who": k, "do": "nod", "at": "w0+%.2f" % o} for k, o in (("nubi", 0), ("moko", 0.05), ("mellow", 0.1), ("lolo", 0.03))] +
   [{"who": k, "do": "resolve", "at": "w1%+.2f" % o, "until": "w2-0.05"} for k, o in (("nubi", -0.05), ("moko", 0.0), ("mellow", 0.06), ("lolo", 0.02))] +
   [F("nubi", "grin_open"), F("moko", "joy_open"), F("lolo", "grin_open"), F("mellow", "happy"),
    LOOK("nubi", "mellow", 0.1, until="w1", then="ahead"), LOOK("lolo", "mellow", 0.2, until="w1", then="ahead")] +
   [HOP(k, "w2%+.2f" % o, do="jump", dy=3.8, height=h) for k, o, h in
    (("nubi", -0.04, 2.6), ("moko", 0.0, 2.4), ("lolo", -0.02, 2.3), ("mellow", 0.04, 1.9))] +
   [{"who": k, "do": "pose", "pose": {"torso.pitch": pch, "arms.raise": [55, 55], "arms.swing": [20, -20]}, "at": "w3%+.2f" % o}
    for k, o, pch in (("nubi", 0.0, 14), ("moko", 0.05, -10), ("lolo", 0.02, 12), ("mellow", 0.1, 9))] +
   [{"who": k, "do": "pose", "pose": "neutral", "at": "w3%+.2f" % (o + 0.3)} for k, o in (("nubi", 0.0), ("moko", 0.05), ("lolo", 0.02), ("mellow", 0.1))] +
   [LOOK("moko", "mellow", "w4"), LOOK("lolo", "mellow", "w4"), LOOK("nubi", "mellow", "w4"), LOOK("mellow", "moko", "w4", until="w6", then="lolo")] +
   ([Wk("nubi", NB19[:2], os.environ.get("NB_T", "w5"), speed=3.2)] if os.environ.get("NB_W", "0") == "1" else []),
   [sh(ROW_ON, "넷 온몸 · 비스듬한 앞 · 멈춘 카메라 (한 컷)", "", **eval(os.environ.get("S18", "dict(size=0.27, az=-8, height='chest', el=8, pose_at='w3+0.1')")), pass_by=True, ok=["BACK", "BLOCK", "EDGE", "TINY"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
 # 19  arms up, then the hug: Moko and Lolo from the sides, Nubi from behind
 B(19, {"nubi": NB19 if os.environ.get("NB_W", "0") == "1" else [FIN["nubi"], 65.7, 0], "moko": [FIN["moko"], 65.7, 0], "mellow": [MX, 65.7, 0], "lolo": [FIN["lolo"], 65.7, 0], "tali": [16.5, 65.5, 30]},
   [Wk("moko", HUG["moko"][:2], 0.05, speed=3.4), Wk("lolo", HUG["lolo"][:2], 0.1, speed=3.4), dict(R("nubi", HUG["nubi"][:2], 0.0, speed=float(os.environ.get("N19", 7.5))), **eval(os.environ.get("N19K", "{}"))),
    {"who": "moko", "do": "turn", "yaw": -28, "at": 0.6}, {"who": "lolo", "do": "turn", "yaw": 28, "at": 0.62}, {"who": "nubi", "do": "turn", "yaw": 0, "at": float(os.environ.get("CL_T", 1.0)) - 0.1},
    {"who": "nubi", "do": "climb", "to": float(os.environ.get("PIG", 1.9)), "dur": 0.3, "at": float(os.environ.get("CL_T", 1.0))}, LOOK("nubi", "ahead", 0.7)] +
   [{"who": k, "do": "pose", "pose": {"arms.raise": [24, 24]}, "at": 0.02} for k in ("mellow",)] +
   [{"who": k, "do": "pose", "pose": ARMS, "at": "w2%+.2f" % o} for k, o in (("moko", 0.0), ("lolo", 0.06), ("nubi", 0.2))] +
   [{"who": "mellow", "do": "pose", "pose": {"arms.raise": [38, 38], "head.tilt": -6}, "at": "w2+0.1"},
    F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "joy_open"),
    Wk("tali", TALI1[:2], 0, speed=4.2, **MV), F("tali", "joy_open")],
   [sh("mellow", "넷이 꼭 붙음 · 가슴 위 · 조금 위에서 · 천천히 돌기", "",
       cam="zoom_in", size=0.3, to_size=float(os.environ.get("HUG_S", 0.42)), height="shoulder", az=4, el=10, pass_by=True, ok=["BACK", "BLOCK", "EDGE"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
 # 20
 B(20, dict(HUG, tali=TALI1),
   [{"who": k, "do": "pose", "pose": ARMS, "at": 0.0} for k in ("moko", "lolo", "nubi")] +
   [{"who": "nubi", "do": "climb", "to": float(os.environ.get("PIG", 1.9)), "dur": 0.01, "at": -0.2}] +
   [F("nubi", "joy_open"), F("moko", "joy_open"), F("lolo", "joy_open"), F("mellow", "happy"), F("tali", "joy_open"),
    {"who": "mellow", "do": "pose", "pose": {"head.tilt": 22, "head.nod": 6}, "at": 0.38},
    {"who": "mellow", "do": "wink", "side": "r", "at": 0.45},
    {"who": "mellow", "do": "pose", "pose": "neutral", "at": 1.0},
    {"who": "tali", "do": "wave", "at": "w3+0.1", "face": "joy_open"},
    LOOK("nubi", "mellow", "w7"), LOOK("moko", "mellow", "w7+0.1"), LOOK("lolo", "mellow", "w7+0.2"),
    LOOK("mellow", "lolo", "w7", until="w7+0.5", then="moko")],
   [sh("mellow", "얼굴 크게 · 조금 위에서 비스듬히", "", size=0.5, height="high", az=8, el=float(os.environ.get("WINK_E", 16)), pass_by=True, ok=["EDGE", "BLOCK"]),
    sh("mellow", "첫 장면과 같은 쪽에서 · 앞 왼쪽에 탈리 · 천천히 줌아웃", "",
       at="w3-0.1", cam="zoom_in", to_size=float(os.environ.get("E_S", 0.255)), side=float(os.environ.get("E_SIDE", 0.2)), **dict(OPEN, size=float(os.environ.get("E_S", 0.255)) - 0.02), ok=["EDGE", "BLOCK", "BACK"])],
   props=[RIB], still_ok=True, acting={"listen": False}, contacts=ALLC),
]
assert len(beats) == len(L) == 21
# what the child feels / what happens, per beat (for the storyboard note and the sheet)
FEEL = ["두근두근: 곧 출발!", "신난다, 빠르다!", "어? 멜로는 왜 천천히 가지? (궁금함, 귀여움)", "빨리 와! (조급함, 응원)",
        "괜찮아, 내 걸음으로 (편안함)", "어, 저게 뭐지? (호기심)", "첨벙! 나도 하고 싶다 (웃음 1)", "이번엔 모코가? (기대)",
        "휙휙, 시원하다 (웃음 2)", "누비까지?! (웃음의 예고)", "폴짝, 푹! (웃음 3)", "멜로는 아직도 걷고 있네 (정이 든다)",
        "어? 멜로가 다 지나갔어! (알아챔)", "멜로가 1등이다! (놀람, 뿌듯함)", "헉! (기쁜 놀람)", "왜 멈추지? (조용한 궁금함)",
        "같이 가자고 기다려 줬구나 (뭉클함)", "달려간다! (반가움)", "하나, 둘, 셋! (함께 세는 즐거움)", "꼭 안아 주기 (따뜻함)",
        "함께라서 좋다. 한 번 더 보고 싶다"]
ACT = ["출발선을 따라 비스듬히: 왼쪽 앞에 탈리, 그 뒤로 멜로, 로로, 모코, 누비가 앞뒤로 겹쳐 모두 보인다. 탈리만 말하며 입을 연다. 1.90초에 팡",
       "같은 넓은 화면에서 종이가 흩날리고 셋이 달려 나간다. 멜로만 걷는다. 이어서 달리는 세 친구 (입은 다물고 힘주는 얼굴, 로로만 잠깐 웃음)",
       "멜로가 작은 걸음으로 걷는다 (입 다문 미소). 발 가까이: 말 6.21 / 6.70 / 7.17초에 발이 6.16 / 6.67 / 7.19초에 딛는다",
       "누비가 돌아서서 부른다 (이때만 입을 연다), 손을 흔들고 폴짝 뛴 뒤 다시 달려간다",
       "멜로가 다문 미소로 끄덕이고, 'Step' 말에 입을 연다. 카메라가 옆으로 돌아 내려가 걷는 온몸과 발이 보인다",
       "앞에 큰 웅덩이. 로로가 트랙에서 웅덩이 쪽으로 달려와 커진다 (큰 눈, 입은 다묾)",
       "로로가 말하며 뛰어 14.2초쯤 착지, 물방울 왕관은 14.3~14.5초 ('splash' 말 안). 그 뒤 입을 다문다. 뒤 트랙으로 멜로가 지나간다",
       "모코의 얼굴 앞에서 시작해 등 뒤로 돌면 그네가 보인다 (한 컷)",
       "모코가 그네에 앉아 말하며 뒤 → 앞(렌즈 쪽으로 커짐) → 뒤로 한 번 흔든다. 말이 끝나면 다문 미소",
       "앞에 모래밭. 누비가 달려와 화면 높이의 약 3분의 1까지 커진다. 얼굴 앞에 깃발이 없다",
       "누비가 뛰어들어 모래 속으로 쑥 (약 21.0~21.3초에 머리 꼭대기와 눈만) → 모래를 튀기며 올라와 웃는다. 카메라는 4판보다 가깝다",
       "옆에서 걷는 멜로의 온몸 → 카메라가 앞으로 돌아 올라가 얼굴 (S07과 반대 방향). 발 22.66 / 23.23 / 23.80초",
       "멜로가 앞에서 우리 쪽으로 걸어온다 (화면 높이의 약 4분의 1). 뒤 왼쪽에 모래밭의 누비, 그네의 모코, 멀리 웅덩이의 로로가 멀어진다",
       "멜로의 뒷모습과 풍선문 → 카메라가 오른쪽으로 돌아 리본 앞의 멜로 옆얼굴, 'first' 뒤에 비스듬한 앞 얼굴. 레인 위에 기둥이 없다",
       "누비: 힘주던 얼굴 → 큰 눈과 동그란 입. 이어서 그네 앞에 선 모코와 로로가 우리 쪽을 보고 놀란다 (모코의 동그란 입은 읽힌다. 로로는 입 모양이 넓어 웃음처럼 보인다)",
       "멜로가 리본 앞에서 멈춘다. 리본을 내려다본다. 뒤 트랙 가장자리에서 누비가 손을 흔들고 폴짝 뛰며 웃고, 멜로가 그쪽으로 고개를 돌린다",
       "멜로가 뒤로 돌아서 우리 쪽을 보고 손을 흔든 뒤 한 손을 내민다 (말하는 동안 입을 연다)",
       "세 친구가 달려와 커진다 (다문 입, 힘주는 얼굴). 이어서 조금 위 정면에서: 기다리는 멜로 옆으로 셋이 들어와 넷이 리본 앞에 나란히 선다",
       "정면, 멈춘 카메라, 한 컷: 넷의 온몸이 처음부터 끝까지 안에 있다. 하나에 끄덕, 둘에 웅크림 (입 다묾), 셋에 넷이 함께 리본을 넘으며 웃는다, 착지 뒤 입을 다물고 서로 본다. 위에는 풍선문, 리본 기둥은 화면 밖",
       "멜로가 팔을 조금 벌린다. 모코와 로로가 양옆에 붙고 누비가 뒤에서 달려와 멜로 등에 업힌다. 누비와 로로만 환호하며 입을 연다. 팔은 감싸지 않는다",
       "붙어 선 넷 (첫 장부터 누비가 등 위). 멜로가 고개를 기울인다 (윙크는 회색 그림에서 읽히지 않는다). 마지막: 왼쪽 앞에 탈리, 풍선문 아래 붙어 선 친구들, 모두 다문 미소"]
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
