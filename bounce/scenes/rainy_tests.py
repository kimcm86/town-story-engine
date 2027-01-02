"""Film 7 (rainy_picnic): picture tests on the real set. Stills, toon3d.

    RP=<group> KIDS_AVATARS=<film 3 models + Pado's clean eyes> ; bake build(), draw frames frame_of(i) with blender_render.py --pick
    (bounce/tools/rainy_shoot.py does both and makes the sheets)

GROUPS: water (test 1), porch (test 2), look (close pictures of the props). Cameras, sizes and places are those of
studio/storyboards/rainy_picnic/shots.md. Camera: (tx, ty, tz, az, el, height of the picture), field of view 50."""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [p for p in (os.path.join(B, "core"), os.path.join(B, "moves")) if p not in sys.path]
import rainstream as R  # noqa: E402

GROUP = os.environ.get("RP", "water")
FPS, FOV = 24, 50.0
RAIN = os.environ.get("RP_RAIN", "1") != "0"
D = R.DECK
# a real seat on the boards: the bottom on the wood, the legs straight forward and a little apart so that both soles are seen, the heels just over the edge
SIT = {"root.ground": 1.0, "torso.pitch": -5, "lleg.swing": 86, "rleg.swing": 82, "lleg.raise": 15, "rleg.raise": 15, "larm.swing": 24, "rarm.swing": 24, "larm.raise": 15, "rarm.raise": 15}
CALM = {"larm.raise": 9, "rarm.raise": 9}
UP = {"head.nod": -4}
PLATES = [(-7.5, -15.5), (-10.5, -15.5), (-7.75, -17.65), (-10.25, -17.65)]     # the back pair closer together: all four stay free of each other from a low camera
BLANKET = (-9.0, -16.6)


def to(x, y, tx, ty):
    """the yaw with which somebody at (x, y) faces (tx, ty)"""
    return math.degrees(math.atan2(-(tx - x), ty - y))


def boat(kind, s, turn=0.0, d=0.0):
    x, y, h = R.at(s)
    a = math.radians(h)
    return dict(kind="lib", prop="leaf_boat" + ("_" + kind if kind else ""), pos=(x - d * math.cos(a), y - d * math.sin(a), R.WATER), yaw=h + turn)


def at_xy(kind, x, y, turn=0.0):
    return dict(boat(kind, R.station(x, y), turn), pos=(x, y, R.WATER))


def laid(full=("leaf_plate_full_xl",) * 4, banana="banana"):
    """the picnic on the porch: blanket, four plates two by two, the banana in the middle"""
    out = [dict(kind="lib", prop="picnic_blanket_flat", pos=(*BLANKET, D), yaw=0.0)]
    out += [dict(kind="lib", prop=p, pos=(*q, D + 0.06), yaw=y) for p, q, y in zip(full, PLATES, (-16.0, 14.0, 10.0, -12.0))]
    return out + [dict(kind="lib", prop=banana, pos=(BLANKET[0], -15.7, D + 0.06), yaw=8.0)]


MSIT = dict(SIT, **{"torso.pitch": -9, "lleg.swing": 96, "rleg.swing": 92, "lleg.raise": 26, "rleg.raise": 26})      # Mellow: short legs, round belly: the feet higher and wider apart, so that both soles are seen
MEL = (-5.0, -14.75, D - 0.22)                              # the heels lie 0.1 over the porch edge; 0.22 lower than his lifted feet ask for: his round bottom rests on the boards
LINE6 = ("strawberry", "slice", "banana", "slice", "strawberry", "slice")
GAP = (0.0, 2.3, 4.85, 7.4, 9.7, 12.0)                       # the banana's leaf is longer
FLEET = [boat(k, 28.4 - GAP[i], (8, -14, 5, 12, -10, 16)[i], (0.10, -0.12, 0.05, 0.16, -0.15, 0.1)[i]) for i, k in enumerate(LINE6)]
SHOTS = {
    "water": [
        dict(shot="10", cam=(-7.9, -14.2, 1.7, 8, 9, 18), props=[at_xy("strawberry", -5.5, -10.9, 14)],
             who=dict(mellow=(*MEL, 22, dict(MSIT, **{"head.nod": 7, "head.turn": -2}), "curious", (-5.5, -10.9, 0.5)), tori=(-11.3, -16.6, D, 24, dict(CALM, **{"head.turn": 4}), "sad", (-20, -2, 2)),
                      nubi=(-7.9, -19.4, D, -6, dict(CALM, **{"larm.swing": 34, "rarm.swing": 34, "larm.raise": -12, "rarm.raise": -12, "head.turn": 24, "head.tilt": 7}), "feel_with", (-11.3, -16.6, 3.2)))),
        dict(shot="20 end", cam=(-4.0, -5.6, 0.2, -6, 17, 16.5), props=FLEET,
             who=dict(mellow=(*MEL, 6, dict(MSIT, **{"head.nod": 4, "larm.raise": 50, "rarm.raise": 50}), "excited_talk"))),
        dict(shot="11", cam=(-5.8, -14.4, 1.4, 14, 8, 9.5), props=[at_xy("strawberry", -6.2, -12.75, 24)],
             who=dict(mellow=(*MEL, 12, dict(MSIT, **{"head.nod": 2, "head.turn": 6}), "happy"), nubi=(-7.4, -19.3, D, 20, dict(CALM), "happy"))),
        dict(shot="20 start", cam=(0.4, 2.1, 0.4, 8, 20, 9.5), props=[boat(k, 17.0 - GAP[i], (8, -14, 5, 12, -10, 16)[i], (0.10, -0.12, 0.05, 0.16, -0.15, 0.1)[i]) for i, k in enumerate(LINE6)], who={}),
    ],
    "look": [
        dict(shot="strawberry boat", cam=(0.9, 2.65, 0.45, 20, 30, 4.2), props=[at_xy("strawberry", 0.9, 2.65, 10)], who={}),
        dict(shot="slice boat", cam=(-2.5, 1.25, 0.45, 10, 30, 4.2), props=[at_xy("slice", -2.5, 1.25, 30)], who={}),
        dict(shot="banana boat", cam=(-4.5, -5.6, 0.45, 20, 30, 4.8), props=[at_xy("banana", -4.5, -5.6, 30)], who={}),
        dict(shot="plates", cam=(-9.0, -16.8, 0.6, 0, 40, 6.4), props=laid(), who={}),
        dict(shot="porch", cam=(-9.0, -15.0, 3.0, 24, 12, 26), props=laid(), who={}),
        dict(shot="5 wide", cam=(-5.5, -9.5, 4.2, 14, 13, 32), props=[], who={}),
    ],
    "porch": [
        dict(shot="6", cam=(-7.8, -16.2, 2.6, 10, 7, 18.5), props=[],
             who=dict(nubi=(-4.95, -16.6, D, 26, {"larm.swing": 58, "rarm.swing": 58, "larm.twist": 10, "rarm.twist": -10, "head.nod": 8}, "happy"),
                      tori=(-10.75, -15.6, D, -34, dict(CALM, **{"larm.raise": 32, "rarm.raise": 32, "larm.swing": 30, "rarm.swing": 30}), "talk"), mellow=(-7.3, -19.9, D, 12, dict(CALM, **{"head.turn": 14}), "happy"))),
        dict(shot="24 end", cam=(-7.85, -10.8, -0.25, -2, 35, 18.8, 34), props=laid(), clear=[(-8.0, -16.0, 0.8), (-10.2, -16.4, 0.8)],
             who=dict(tori=(-5.75, -1.9, 0, to(-5.75, -1.9, -8.6, -17), dict(CALM, **{"head.nod": 4}), "surprise"), nubi=(-7.95, -6.7, 0, to(-7.95, -6.7, -9, -17), dict(CALM, **{"head.nod": 4}), "surprise"),
                      pado=(-9.3, -1.9, 0, to(-9.3, -1.9, -9.2, -17), dict(CALM, **{"larm.raise": 24, "rarm.raise": 24, "head.nod": 4}), "delight"),
                      mellow=(-5.0, *MEL[1:], 28, dict(MSIT, **{"larm.raise": 24, "larm.swing": 66, "larm.twist": -20, "head.nod": -4, "head.turn": -14}), "gentle_talk", (-8.2, -5, 3.5)))),
        dict(shot="28", cam=(-9.05, -14.6, 4.35, 0, 11, 20.6, 44), clear=[(-8.0, -16.0, 0.8), (-10.2, -16.4, 0.8), (-6.3, -12.3, 0.4)], props=laid(("leaf_plate_slice_xl", "leaf_plate_slice_xl", "leaf_plate_berry_xl", "leaf_plate_full_xl")) + [at_xy("strawberry", -6.3, -12.3, 24)],
             who=dict(mellow=(-5.35, *MEL[1:], 30, dict(MSIT, **{"head.nod": 6, "head.turn": -22}), "touched", (-6.3, -12.3, 0.5)),
                      tori=(-7.35, -19.2, D, -6, dict(CALM, **{"larm.swing": 84, "larm.raise": 2, "larm.twist": 14, "larm.elbow": 34, "head.turn": 8}), "proud_talk", (-9, 0, 4)),
                      nubi=(-10.3, -19.2, D, 6, dict(CALM, **{"rarm.swing": 80, "rarm.raise": 2, "rarm.twist": 14, "rarm.elbow": 34, "head.tilt": -5}), "laugh_open", (-9, 0, 4)),
                      pado=(-12.75, MEL[1], D, -18, dict(SIT, **{"rarm.raise": 30, "larm.swing": 72, "larm.raise": 6, "larm.twist": 10, "larm.elbow": 40, "head.turn": -6, "head.nod": 2}), "amused", (-7.4, -18, 3.5))),
             hold=[("tori", -1, "strawberry"), ("nubi", 1, "orange_slice"), ("pado", -1, "strawberry")]),
    ],
}

# ---- Mellow's face near, one picture per face and side (the marks between eye and nose)
_MF = [("curious", 9, -2, 2), ("touched", 2, 6, 12), ("gentle_talk", 0, 25, 10), ("amused", 0, -25, 10), ("blink50", 4, 0, 10), ("amazed", -4, 12, 20)]
SHOTS["mellow"] = [dict(shot=f, cam=(-5.0, -13.9, 2.9, 8, 7, 5.6), props=[], who=dict(mellow=(*MEL, yaw, dict(MSIT, **{"head.nod": nod, "head.turn": turn}), f))) for f, nod, turn, yaw in _MF]

# ---- tests with movement: times in seconds from the start of the shot
BASKET = (1.8, 0.4)
def _tip(t):
    """degrees the basket tips toward him: a hair, and back"""
    return 3.6 * math.sin(math.pi * min(max((t - 0.16) / 0.40, 0), 1)) if t < 0.56 else 0.5 * math.sin(min((t - 0.56) / 0.12, 1) * math.pi)


def _leaf_path(t0, t1, s0, v=4.2, d=0.0):
    out = []
    for i in range(int((t1 - t0) * FPS) + 1):
        t = t0 + i / FPS
        q = boat(None, s0 + v * (t - t0), turn=8 * math.sin(2.2 * t + 0.5), d=d)
        out.append((t, q["pos"][0], q["pos"][1], q["yaw"], R.WATER + 0.012 * math.sin(7 * t), 2.0 * math.sin(6 * t)))
    return out


def _loop(side, t):
    """the place on the basket's loop for his hand (side 1 = right, the far one)"""
    return BASKET[0] - 1.70 - 1.5 * math.sin(math.radians(_tip(t))), BASKET[1] - 0.30 * side, 1.50


def _heave(t):
    """(how far he hangs back, knees) : one long pull, a little tremble at its height, the basket wins, he comes upright on his own feet"""
    k = [(-0.3, 12, 14), (0.0, 16, 16), (0.16, 18, 22), (0.36, 24, 26), (0.56, 25, 24), (0.70, 20, 16), (0.90, 5, 10), (1.02, -2, 6), (1.16, 0, 3), (1.26, 0, 9), (1.38, -2, 0), (1.56, 0, 1), (3.0, 0, 1)]
    i = max(j for j in range(len(k) - 1) if k[j][0] <= t)
    u = (t - k[i][0]) / (k[i + 1][0] - k[i][0])
    u = u * u * (3 - 2 * u)
    shake = 0.9 * math.sin(2 * math.pi * 8.5 * t) * max(0.0, 1 - abs(t - 0.44) / 0.26)
    return k[i][1] + (k[i + 1][1] - k[i][1]) * u + shake, k[i][2] + (k[i + 1][2] - k[i][2]) * u


LETGO = 0.94
_ARM = ("larm.swing", "rarm.swing", "larm.raise", "rarm.raise", "larm.elbow", "rarm.elbow")
SHOTS["basket"] = [dict(shot="8", dur=2.0, stills=(0.0, 0.46, 0.80, 1.08, 1.42, 1.90), cam=(0.05, 0.2, 2.0, 1, 13, 12.2), who={},
    props=[dict(kind="lib", prop="picnic_basket", pos=(*BASKET, 0.0), yaw=-90.0, path=[(i / FPS, *BASKET, -90.0, 1.2 * math.sin(math.radians(_tip(i / FPS))), _tip(i / FPS)) for i in range(50)]),
           dict(kind="lib", prop="leaf_boat", name="leaf", pos=(0, 0, R.WATER), path=_leaf_path(0.0, 2.1, R.station(5.4, 4.6) - 1.1, v=4.2))],
    pull=dict(who="pado", at=(-0.10, 0.40, -80.0), cheeks=[(0.0, 0.75), (0.36, 1.0), (0.60, 1.0), (0.84, 0.0)]),
    move=dict(pado=dict(
        keys=[(0.0, dict(zip(_ARM, (30, 30, 10, 10, 20, 20)))), (1.16, dict(zip(_ARM, (16, 16, 16, 16, 24, 24)))), (1.30, dict(zip(_ARM, (16, 16, 18, 18, 30, 30)))), (1.44, dict(zip(_ARM, (44, 44, 40, 40, 78, 78)))), (2.0, dict(zip(_ARM, (40, 40, 36, 36, 74, 74))))],
        head=[(0.0, {"head.turn": 38, "head.nod": 0, "head.tilt": 0}), (0.40, {"head.turn": 42, "head.nod": -6, "head.tilt": -6}), (0.60, {"head.turn": 42, "head.nod": -6, "head.tilt": -4}), (0.90, {"head.turn": 40, "head.nod": 4, "head.tilt": 0}),
              (1.10, {"head.turn": 40, "head.nod": 12, "head.tilt": 5}), (1.28, {"head.turn": 40, "head.nod": 13, "head.tilt": 5}), (1.42, {"head.turn": 42, "head.nod": -9, "head.tilt": -3}), (1.62, {"head.turn": 36, "head.nod": -5, "head.tilt": -5}), (2.0, {"head.turn": 34, "head.nod": -4, "head.tilt": -5})],
        faces=[(0.0, "heave"), (0.66, "phew"), (1.00, "curious"), (1.30, "idea_open"), (1.74, "bright")], look=[(0.0, [1.0, 2.6, 3.0]), (0.98, "prop:leaf"), (1.62, [*BASKET, 1.8])])))]
CLOTH = (0.75, -3.45)
_C = {c: 0.0 for c in ("torso.pitch", "head.nod", "head.turn", "larm.swing", "rarm.swing", "larm.raise", "rarm.raise", "larm.elbow", "rarm.elbow")}


def _put(x, y, **k):
    return dict(_C, **{"root.x": x, "root.y": y, "root.yaw": k.pop("yaw", 0.0)}, **{a.replace("_", "."): v for a, v in k.items()})


_TX, _MX, _BACK, _FAR = 4.80, -3.18, -6.25, -9.3
SHOTS["blanket"] = [dict(shot="1", dur=1.25, stills=(0.0, 0.125, 0.25, 0.375, 0.5, 0.667, 1.1), cam=(0.85, -2.9, 2.55, 0, 11, 19.0),
    who={}, props=[dict(kind="lib", prop="picnic_blanket_fly", pos=(*CLOTH, 0.0), yaw=0.0), dict(kind="lib", prop="picnic_basket_open", pos=(*BASKET, 0.0), yaw=-90.0)],
    corners=dict(tori=1, mellow=-1),
    move=dict(
        tori=dict(keys=[(0.0, _put(_TX, _BACK, rarm_raise=12, rarm_swing=14, larm_raise=12)), (0.30, _put(_TX, _BACK, torso_pitch=6, rarm_raise=12, rarm_swing=10, head_nod=-6)), (0.50, _put(_TX, _BACK, torso_pitch=5, larm_raise=12, rarm_raise=12)),
                        (0.72, _put(_TX, _BACK, torso_pitch=-5, larm_raise=30, rarm_raise=30, larm_swing=34, rarm_swing=34, larm_elbow=46, rarm_elbow=46, head_nod=-4)), (1.25, _put(_TX, _BACK, torso_pitch=-4, larm_raise=28, rarm_raise=28, larm_swing=32, rarm_swing=32, larm_elbow=46, rarm_elbow=46, head_nod=-3))],
                  faces=[(0.0, "bright"), (0.56, "excited_talk")], look=[(0.0, [0.75, -3.5, 1.4]), (0.46, [1, 16, 5])]),
        mellow=dict(keys=[(0.0, _put(_MX, _BACK + 0.17, rarm_raise=10, larm_raise=10)), (0.30, _put(_MX, _BACK + 0.17, torso_pitch=6, larm_raise=10, head_nod=-6)), (0.54, _put(_MX, _BACK + 0.17, torso_pitch=2, larm_raise=12, rarm_raise=12)), (0.95, _put(_MX, _BACK + 0.17, larm_raise=10, rarm_raise=10, head_turn=-22, head_tilt=4))],
                    faces=[(0.0, "curious"), (0.74, "touched")], look=[(0.0, [0.75, -3.5, 1.4]), (0.70, "tori")]),
        pado=dict(keys=[(0.0, _put(2.40, _FAR, larm_raise=34, rarm_raise=34, larm_elbow=50, rarm_elbow=50)), (0.5, _put(2.40, _FAR, larm_raise=26, rarm_raise=26, head_nod=6, larm_elbow=30, rarm_elbow=30)), (0.9, _put(2.40, _FAR, larm_raise=18, rarm_raise=18, head_turn=14))],
                  faces=[(0.0, "joy_open"), (0.52, "amused")], look=[(0.0, [0.75, -3.5, 1.6]), (0.62, "tori")]),
        nubi=dict(keys=[(0.0, _put(-0.72, _FAR, larm_raise=16, rarm_raise=16, head_nod=-3)), (0.5, _put(-0.72, _FAR, larm_raise=12, rarm_raise=12, head_nod=5)), (0.95, _put(-0.72, _FAR, larm_raise=10, rarm_raise=10, head_turn=14, head_tilt=5))],
                  faces=[(0.0, "amazed"), (0.70, "bright")], look=[(0.0, [0.75, -3.5, 1.6]), (0.68, "tori")])))]
MOVING = GROUP in ("basket", "blanket")
LIST = SHOTS[GROUP]
if os.environ.get("RP_ONLY"):
    LIST = [LIST[int(i)] for i in os.environ["RP_ONLY"].split(",")]
HOLD = 1.0
CH = ("head.nod", "head.turn", "head.tilt", "torso.pitch", "torso.roll", "larm.raise", "rarm.raise", "larm.swing", "rarm.swing", "larm.twist", "rarm.twist",
      "lleg.swing", "rleg.swing", "lleg.raise", "rleg.raise")


def frame_of(i):
    return int((i + 0.85) * HOLD * FPS)


def stills():
    """[(frame, name)] of the pictures to draw"""
    if MOVING:
        return [(int(round(t * FPS)) + 1, "%s  %.2f s" % (sh["shot"], t)) for sh in LIST for t in sh["stills"]]
    return [(frame_of(i), sh["shot"]) for i, sh in enumerate(LIST)]


def lens(c):
    """(tx, ty, tz, az, el, height of the picture[, field of view]) -> a camera for Scene.cut"""
    tx, ty, tz, az, el, h = c[:6]
    fov = c[6] if len(c) > 6 else FOV
    return dict(tx=tx, ty=ty, tz=tz, az=az, el=el, fov=fov, dist=h / 2 / math.tan(math.radians(fov / 2)))


def in_hand(a, side, t, lift=0.05, ahead=0.22):
    """where a fruit sits that the friend holds up (side 1 = right hand)"""
    import acting
    w = a.world(t)
    x, y, z = acting._hand_point(a, (w["loc"], w["yaw"], 0, 0, w["eul"]), side)
    return x - ahead * math.sin(w["yaw"]), y + ahead * math.cos(w["yaw"]), z + lift


def seat(a, z):
    x, y, yw = a["loc"][0], a["loc"][1], a["yaw"]
    a["feet"] = [[round(x + sx * math.cos(yw) - 0.12 * math.sin(yw), 4), round(y + sx * math.sin(yw) + 0.12 * math.cos(yw), 4), 0.0, 1.0, z] for sx in (-0.42, 0.42)]


def extras(data):
    """what the set moves itself: {frame: "rp": {...}} (render/setlib/kids_meadow_rain.py)"""
    pull = LIST[0].get("pull") if MOVING else None
    for i, fr in enumerate(data["frames"] if not MOVING else ()):                # who sits has his soft contact shadow under the bottom, not under the lifted feet
        for n, v in LIST[min(len(LIST) - 1, int(i / FPS / HOLD))]["who"].items():
            if v[4].get("lleg.swing", 0) > 60 and n in fr["actors"]:
                seat(fr["actors"][n], R.DECK)
    for i, fr in enumerate(data["frames"] if not MOVING else ()):                # no streak of rain in front of the food
        for k, q in enumerate(LIST[min(len(LIST) - 1, int(i / FPS / HOLD))].get("clear", ())):
            if "heads" in fr:
                fr["heads"]["_food%d" % k] = list(q)
    if pull:
        ks = pull["cheeks"]
        for i, fr in enumerate(data["frames"]):
            t = i / FPS
            j = max([q for q in range(len(ks)) if ks[q][0] <= t] or [0])
            a, b = ks[j], ks[min(j + 1, len(ks) - 1)]
            u = 0.0 if a is b else min(1.0, (t - a[0]) / (b[0] - a[0]))
            fr["rp"] = {"cheeks": {pull["who"]: round(a[1] + (b[1] - a[1]) * u * u * (3 - 2 * u), 3)}}
    return data


def build_moving():
    import acting
    import anim
    import fx
    import heights
    sh = LIST[0]
    S = anim.Scene("rainy_" + GROUP, duration=sh["dur"], set_name="kids_meadow_rain")
    S.look, S.dof = "toon3d", -1.0
    if GROUP == "basket":
        S.abs0 = 12.6
    act = {}
    for n, m in sh["move"].items():
        a = act[n] = S.actor(n, avatar=anim.sized(n, heights.size_of(n)))
        for c in ("root", "root.z", "root.yaw", "torso", "lleg", "rleg", "larm", "rarm", "head"):
            a.spring[c] = None
        a.lag = {k: 0.0 for k in a.lag}
        for t, k in m["keys"]:
            a.key(t, dict(k, **{"root.ground": 1.0}) if t == 0 else k)
        for t, k in m.get("head", ()):
            a.key(t, k)
        A = acting.get(a)
        A.auto_blink = False
        for i, (t, f) in enumerate(m["faces"]):
            A.stage(t, f, lid=0.0, brow=0.0, mouth=0.04, d=(0.10, 0.12, 0.14)) if i else a.face(t, f)
        for t, g in m.get("look", ()):
            A.look(t, g, head=0.0, body=0.0)
        if sh.get("pull", {}).get("who") == n:
            import sledplay
            px, py, yaw = sh["pull"]["at"]
            a.key(0, {"root.x": px, "root.y": py, "root.yaw": yaw})
            sledplay.tug(a, 0.0, 9.0, on=True, keys=[(i / 48.0, *_heave(i / 48.0)) for i in range(-2, 120)])      # feet nailed from the first to the last frame
            sledplay.hold_on(a, 0.0, LETGO, left=lambda t: _loop(-1, t), right=lambda t: _loop(1, t), ease_out=0.16, on=True)
        sd = sh.get("corners", {}).get(n)
        if sd:
            import picnic_cloth
            import sledplay
            at = lambda t, sd=sd: (CLOTH[0] + picnic_cloth.hand(sd, t)[0], CLOTH[1] + picnic_cloth.hand(sd, t)[1], picnic_cloth.hand(sd, t)[2])      # noqa: E731
            sledplay.hold_on(a, 0.0, picnic_cloth.RELEASE, **{"left" if sd > 0 else "right": at}, ease_out=0.20, on=True)
    acting.finalize(S, act, listen=False)
    S.cut(0.0, **lens(sh["cam"]))
    S.props.extend(sh["props"])
    if GROUP == "basket" and RAIN:
        fx.add(S, {"type": "rain", "amount": "medium", "ripples": False}, abs0=S.abs0)
    return S


def build():
    import acting
    import anim
    import fx
    import heights
    if MOVING:
        return build_moving()
    S = anim.Scene("rainy_" + GROUP, duration=len(LIST) * HOLD, set_name="kids_meadow_rain")
    S.look, S.dof, S.abs0 = "toon3d", -1.0, 30.0
    for n in ("tori", "nubi", "mellow", "pado"):
        if not any(n in sh["who"] for sh in LIST):
            continue
        a = S.actor(n, avatar=anim.sized(n, heights.size_of(n)))
        for i, sh in enumerate(LIST):
            a.show(i * HOLD, n in sh["who"])
            if n not in sh["who"]:
                continue
            x, y, z, yaw, joints, face = sh["who"][n][:6]
            A = acting.get(a)
            A.auto_blink = False
            A.look(i * HOLD, sh["who"][n][6] if len(sh["who"][n]) > 6 else {"turn": joints.get("head.turn", 0.0), "up": -0.6 * (joints.get("head.nod", 0.0) + joints.get("torso.pitch", 0.0))}, head=0.0, body=0.0, speed=60)
            k = {**{c: 0.0 for c in CH}, "root.ground": 1.0, "root.x": x, "root.y": y, "root.z": z, "root.yaw": yaw, **joints}
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, face)
        a.floor_fn = lambda t, n=n: (LIST[min(len(LIST) - 1, int(t / HOLD))]["who"].get(n) or (0, 0, 0.0))[2]
    act = {a.name: a for a in S.actors}
    for i, sh in enumerate(LIST):
        for n, side, kind in sh.get("hold", ()):
            act[n].prepare(S.duration + 0.5)
            sh["props"].append(dict(kind="lib", prop=kind, pos=in_hand(act[n], side, (i + 0.5) * HOLD), yaw=180.0))
    acting.finalize(S, act, listen=False)
    for i, sh in enumerate(LIST):
        S.cut(i * HOLD, **lens(sh["cam"]))
        for p in sh["props"]:
            S.props.append(dict(p, vis=[(0.0, i == 0)] + ([(i * HOLD, True)] if i else []) + ([((i + 1) * HOLD, False)] if i < len(LIST) - 1 else [])))
    if RAIN:
        fx.add(S, {"type": "rain", "amount": "medium", "ripples": False}, abs0=S.abs0)
    return S
