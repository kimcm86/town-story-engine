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
# a real seat on the boards' edge: the bottom on the wood (the root is that much under the floor), the legs over the edge, toes just above the water
SIT = {"root.ground": 0.0, "lleg.swing": 78, "rleg.swing": 74, "lleg.raise": 7, "rleg.raise": 7, "larm.swing": 20, "rarm.swing": 20, "larm.raise": 14, "rarm.raise": 14}
CALM = {"larm.raise": 9, "rarm.raise": 9}
UP = {"head.nod": -4}
PLATES = [(-7.35, -15.75), (-10.65, -15.75), (-7.85, -18.15), (-10.15, -18.15)]     # the back pair closer together: all four stay free of each other from a low camera
BLANKET = (-9.0, -16.9)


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
    return out + [dict(kind="lib", prop=banana, pos=(BLANKET[0], -15.75, D + 0.06), yaw=20.0)]


MEL = (-5.0, -13.85, D - 0.53)                       # the heels stand 0.2 over the porch edge
LINE6 = ("strawberry", "slice", "banana", "slice", "strawberry", "slice")
GAP = (0.0, 2.3, 4.85, 7.4, 9.7, 12.0)                       # the banana's leaf is longer
FLEET = [boat(k, 28.4 - GAP[i], (8, -14, 5, 12, -10, 16)[i], (0.10, -0.12, 0.05, 0.16, -0.15, 0.1)[i]) for i, k in enumerate(LINE6)]
SHOTS = {
    "water": [
        dict(shot="10", cam=(-8.0, -14.2, 2.0, 8, 7, 18), props=[at_xy("strawberry", -5.3, -11.1, 14)],
             who=dict(mellow=(*MEL, 2, dict(SIT, **{"head.nod": 9, "head.turn": -2}), "curious"), tori=(-11.45, -16.6, D, 30, dict(CALM, **{"head.turn": 6}), "sad"),
                      nubi=(-7.2, -19.6, D, 14, dict(CALM), "kind"))),
        dict(shot="20 end", cam=(-4.0, -5.6, 0.2, -6, 17, 16.5), props=FLEET,
             who=dict(mellow=(*MEL, 6, dict(SIT, **{"head.nod": 4, "larm.raise": 50, "rarm.raise": 50}), "excited_talk"))),
        dict(shot="11", cam=(-5.8, -14.4, 1.4, 14, 8, 9.5), props=[at_xy("strawberry", -6.2, -12.75, 24)],
             who=dict(mellow=(*MEL, 12, dict(SIT, **{"head.nod": 2, "head.turn": 6}), "happy"), nubi=(-7.4, -19.3, D, 20, dict(CALM), "happy"))),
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
        dict(shot="24 end", cam=(-9.1, -11.4, 0.6, -2, 35, 19.4), props=laid(),
             who=dict(tori=(-7.5, -5.9, 0, to(-7.5, -5.9, -8.6, -17), dict(CALM, **{"head.nod": 6}), "surprise"), nubi=(-9.75, -5.4, 0, to(-9.75, -5.4, -9, -17), dict(CALM, **{"head.nod": 6}), "surprise"),
                      pado=(-11.9, -5.9, 0, to(-11.9, -5.9, -9.4, -17), dict(CALM, **{"larm.raise": 50, "rarm.raise": 50, "head.nod": 6}), "delight"),
                      mellow=(*MEL, 20, dict(SIT, **{"rarm.raise": 58, "rarm.swing": 30, "head.nod": -2, "head.turn": -4}), "gentle_talk"))),
        dict(shot="28", cam=(-8.95, -14.6, 3.5, 0, 14, 19.8), props=laid() + [at_xy("strawberry", -6.6, -11.9, 24)],
             who=dict(mellow=(-5.0, *MEL[1:], 14, dict(SIT, **{"head.nod": 8, "head.turn": -6}), "touched"), tori=(-7.7, -19.3, D, -4, dict(CALM, **{"rarm.swing": 60, "rarm.raise": 20, "head.turn": 6}), "amused_talk"),
                      nubi=(-10.3, -19.4, D, 4, dict(CALM, **{"larm.swing": 50}), "bright"), pado=(-12.95, -13.85, D - 0.64, -16, dict(SIT, **{"head.turn": 4, "head.nod": 4, "rarm.raise": 40}), "amused"))),
    ],
}

# ---- tests with movement: times in seconds from the start of the shot
BASKET = (1.8, 0.4)
_HOLD = {"root.y": 0.42, "root.yaw": -90.0, "larm.twist": 14, "rarm.twist": 14}
_PULL = [dict(_HOLD, **dict(zip(("torso.pitch", "root.x", "larm.swing", "rarm.swing", "larm.raise", "rarm.raise"), v)))        # both hands stay on the loop (solved with the arms' own lengths)
         for v in ((-10, -1.19, 38.0, 38.6, -27.4, -25.1), (-24, -1.42, 28.3, 27.6, -26.6, -23.7), (-33, -1.59, 23.2, 23.3, -25.7, -23.1))]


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


def _step(a, b, f):
    return {k: a[k] + (b[k] - a[k]) * f for k in a}


_LET = dict(_PULL[0], **{"torso.pitch": 0, "root.x": -1.65, "larm.swing": 24, "rarm.swing": 24, "larm.raise": 26, "rarm.raise": 26, "larm.twist": 0, "rarm.twist": 0})
SHOTS["basket"] = [dict(shot="8", dur=1.7, stills=(0.0, 0.42, 0.96, 1.5), cam=(-0.35, 0.2, 1.95, 10, 14, 11.9), who={},
    props=[dict(kind="lib", prop="picnic_basket", pos=(*BASKET, 0.0), yaw=-90.0, path=[(i / FPS, *BASKET, -90.0, 1.2 * math.sin(math.radians(_tip(i / FPS))), _tip(i / FPS)) for i in range(42)]),
           dict(kind="lib", prop="leaf_boat", pos=(0, 0, R.WATER), path=_leaf_path(0.0, 1.7, R.station(5.4, 4.6), v=4.4))],
    move=dict(pado=dict(
        keys=[(0.0, _PULL[1]), (0.34, _PULL[2]), (0.48, _PULL[2]), (0.62, dict(_PULL[1])), (0.80, _PULL[0]), (0.98, _LET), (1.7, _LET)],
        head=[(0.0, {"head.turn": 34, "head.nod": 6, "head.tilt": 0}), (0.34, {"head.turn": 40, "head.nod": -4, "head.tilt": -5}), (0.56, {"head.turn": 40, "head.nod": 4}), (0.76, {"head.turn": 46, "head.nod": 20, "head.tilt": 6}),
              (1.10, {"head.turn": 50, "head.nod": 20, "head.tilt": 6}), (1.32, {"head.turn": 36, "head.nod": 4, "head.tilt": -4}), (1.7, {"head.turn": 36, "head.nod": 2, "head.tilt": -4})],
        faces=[(0.0, "puffed_shut"), (0.20, "blushing"), (0.66, "curious"), (1.24, "bright")], look=[(0.0, [1.0, 0.5, 1.4]), (0.60, "leaf"), (1.22, [*BASKET, 1.6])])))]
_C = {c: 0.0 for c in ("torso.pitch", "head.nod", "head.turn", "larm.swing", "rarm.swing", "larm.raise", "rarm.raise")}
SHOTS["blanket"] = [dict(shot="1", dur=0.9, stills=(0.0, 0.167, 0.334, 0.5, 0.84), cam=(1.45, -2.6, 2.75, 0, 11, 17.4),
    who={}, props=[dict(kind="lib", prop="picnic_blanket_fly", pos=(1.5, -3.3, 0.0), yaw=0.0), dict(kind="lib", prop="picnic_basket_open", pos=(*BASKET, 0.0), yaw=-90.0)],
    move=dict(
        tori=dict(keys=[(0.0, dict(_C, **{"root.x": 5.8, "root.y": -6.55, "root.yaw": 0, "larm.swing": 101, "larm.raise": -9, "rarm.raise": 50, "rarm.swing": 20})), (0.13, dict(_C, **{"root.x": 5.75, "torso.pitch": 8, "larm.swing": 56, "larm.raise": 20, "rarm.raise": 50, "rarm.swing": 20})),
                        (0.26, dict(_C, **{"root.x": 5.6, "torso.pitch": 18, "larm.swing": 62, "larm.raise": -15, "rarm.raise": 40, "rarm.swing": 10})), (0.50, dict(_C, **{"torso.pitch": 4, "larm.raise": 24, "rarm.raise": 30, "larm.swing": 20, "rarm.swing": 20})), (0.74, dict(_C, **{"torso.pitch": -5, "larm.raise": 56, "rarm.raise": 56, "larm.swing": 20, "rarm.swing": 20, "head.nod": -4}))],
                  faces=[(0.0, "bright"), (0.58, "excited_talk")]),
        mellow=dict(keys=[(0.0, dict(_C, **{"root.x": -2.75, "root.y": -6.4, "root.yaw": 0, "rarm.swing": 97, "rarm.raise": -18, "larm.raise": 20})), (0.13, dict(_C, **{"torso.pitch": 8, "rarm.swing": 66, "rarm.raise": -12, "larm.raise": 20})), (0.26, dict(_C, **{"root.x": -2.6, "torso.pitch": 18, "rarm.swing": 64, "rarm.raise": -16, "larm.raise": 18})),
                          (0.52, dict(_C, **{"larm.raise": 12, "rarm.raise": 12, "head.nod": 6})), (0.8, dict(_C, **{"larm.raise": 10, "rarm.raise": 10, "head.turn": 14}))], faces=[(0.0, "touched")]),
        pado=dict(keys=[(0.0, dict(_C, **{"root.x": 2.95, "root.y": -7.7, "root.yaw": 0, "larm.raise": 58, "rarm.raise": 58})), (0.5, dict(_C, **{"larm.raise": 46, "rarm.raise": 46, "head.nod": 6})), (0.8, dict(_C, **{"larm.raise": 30, "rarm.raise": 30, "head.nod": 4, "head.turn": -10}))], faces=[(0.0, "joy_open"), (0.5, "amused")]),
        nubi=dict(keys=[(0.0, dict(_C, **{"root.x": 0.05, "root.y": -7.7, "root.yaw": 0, "larm.raise": 40, "rarm.raise": 40, "head.nod": -8})), (0.5, dict(_C, **{"larm.raise": 14, "rarm.raise": 14, "head.nod": 8})), (0.8, dict(_C, **{"larm.raise": 12, "rarm.raise": 12, "head.turn": -14}))], faces=[(0.0, "amazed"), (0.46, "bright")])))]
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
            A.look(t, [-0.8, 1.9, 0.2] if g == "leaf" else g, head=0.0, body=0.0)
    acting.finalize(S, act, listen=False)
    tx, ty, tz, az, el, h = sh["cam"]
    S.cut(0.0, tx=tx, ty=ty, tz=tz, az=az, el=el, fov=FOV, dist=h / 2 / math.tan(math.radians(FOV / 2)))
    S.props.extend(sh["props"])
    if GROUP == "basket" and RAIN:
        fx.add(S, {"type": "rain", "amount": "medium", "ripples": False}, abs0=S.abs0)
    return S


def build():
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
            x, y, z, yaw, joints, face = sh["who"][n]
            k = {**{c: 0.0 for c in CH}, "root.ground": 1.0, "root.x": x, "root.y": y, "root.z": z, "root.yaw": yaw, **joints}
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, face)
        a.floor_fn = lambda t, n=n: (LIST[min(len(LIST) - 1, int(t / HOLD))]["who"].get(n) or (0, 0, 0.0))[2]
    for i, sh in enumerate(LIST):
        tx, ty, tz, az, el, h = sh["cam"]
        S.cut(i * HOLD, tx=tx, ty=ty, tz=tz, az=az, el=el, fov=FOV, dist=h / 2 / math.tan(math.radians(FOV / 2)))
        for p in sh["props"]:
            S.props.append(dict(p, vis=[(0.0, i == 0)] + ([(i * HOLD, True)] if i else []) + ([((i + 1) * HOLD, False)] if i < len(LIST) - 1 else [])))
    if RAIN:
        fx.add(S, {"type": "rain", "amount": "medium", "ripples": False}, abs0=S.abs0)
    return S
