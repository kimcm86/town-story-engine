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
SIT = {"lleg.swing": 88, "rleg.swing": 88, "lleg.raise": 9, "rleg.raise": 9, "larm.swing": 26, "rarm.swing": 26, "larm.raise": 9, "rarm.raise": 9}
CALM = {"larm.raise": 9, "rarm.raise": 9}
UP = {"head.nod": -4}
PLATES = [(-7.55, -15.6), (-11.65, -15.6), (-8.55, -18.0), (-10.65, -18.0)]     # the back pair closer together: all four stay free of each other from a low camera
BLANKET = (-9.6, -16.8)


def to(x, y, tx, ty):
    """the yaw with which somebody at (x, y) faces (tx, ty)"""
    return math.degrees(math.atan2(-(tx - x), ty - y))


def boat(kind, s, turn=0.0, d=0.0):
    x, y, h = R.at(s)
    a = math.radians(h)
    return dict(kind="lib", prop="leaf_boat" + ("_" + kind if kind else ""), pos=(x - d * math.cos(a), y - d * math.sin(a), R.WATER), yaw=h + turn)


def at_xy(kind, x, y, turn=0.0):
    return dict(boat(kind, R.station(x, y), turn), pos=(x, y, R.WATER))


def laid(full=("leaf_plate_full_big",) * 4, banana="banana"):
    """the picnic on the porch: blanket, four plates two by two, the banana in the middle"""
    out = [dict(kind="lib", prop="picnic_blanket_flat", pos=(*BLANKET, D), yaw=0.0)]
    out += [dict(kind="lib", prop=p, pos=(*q, D + 0.06), yaw=y) for p, q, y in zip(full, PLATES, (-16.0, 14.0, 10.0, -12.0))]
    return out + [dict(kind="lib", prop=banana, pos=(BLANKET[0], -15.7, D + 0.06), yaw=62.0)]


MEL = (-5.0, -14.25, D)                       # the heels stand 0.2 over the porch edge
LINE6 = ("strawberry", "slice", "banana", "slice", "strawberry", "slice")
GAP = (0.0, 2.3, 4.85, 7.4, 9.7, 12.0)                       # the banana's leaf is longer
FLEET = [boat(k, 27.6 - GAP[i], (8, -14, 5, 12, -10, 16)[i], (0.10, -0.12, 0.05, 0.16, -0.15, 0.1)[i]) for i, k in enumerate(LINE6)]
SHOTS = {
    "water": [
        dict(shot="10", cam=(-7.4, -14.2, 1.5, 8, 6, 17), props=[at_xy("strawberry", -5.3, -11.1, 14)],
             who=dict(mellow=(*MEL, 2, dict(SIT, **{"head.nod": 9, "head.turn": -2}), "happy"), tori=(-10.45, -16.2, D, 40, dict(CALM, **{"head.turn": 6}), "sad"),
                      nubi=(-7.3, -19.6, D, 14, dict(CALM), "happy"))),
        dict(shot="20 end", cam=(-4.0, -3.6, 0.9, -4, 17, 21), props=FLEET,
             who=dict(mellow=(*MEL, -4, dict(SIT, **{"head.nod": 2}), "happy"))),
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
        dict(shot="24 end", cam=(-9.4, -13.2, 1.2, -3, 42, 25), props=laid(),
             who=dict(tori=(-7.7, -7.6, 0, to(-7.7, -7.6, -9, -17), dict(CALM, **{"head.nod": 6}), "happy"), nubi=(-10.6, -7.4, 0, to(-10.6, -7.4, -9, -17), dict(CALM, **{"head.nod": 6}), "happy"),
                      pado=(-13.2, -7.9, 0, to(-13.2, -7.9, -9, -17), dict(CALM, **{"head.nod": 6}), "happy"),
                      mellow=(*MEL, 24, dict(SIT, **{"rarm.raise": 52, "rarm.swing": 40, "head.nod": -6, "head.turn": 4}), "happy"))),
        dict(shot="28", cam=(-8.8, -15.4, 1.9, 1, 15, 23.5), props=laid() + [at_xy("strawberry", -5.6, -12.75, 12)],
             who=dict(mellow=(-4.7, MEL[1], D, 4, dict(SIT, **{"head.nod": 8, "head.turn": 2}), "happy"), tori=(-7.35, -19.7, D, -8, dict(CALM, **{"rarm.swing": 70, "larm.swing": 20, "head.turn": -8}), "joy_open"),
                      nubi=(-10.35, -19.9, D, -10, dict(CALM, **{"larm.swing": 62}), "happy"), pado=(-13.2, -17.0, D, -26, dict(CALM, **{"larm.raise": 40, "rarm.raise": 40}), "happy"))),
    ],
}
LIST = SHOTS[GROUP]
if os.environ.get("RP_ONLY"):
    LIST = [LIST[int(i)] for i in os.environ["RP_ONLY"].split(",")]
HOLD = 1.0
CH = ("head.nod", "head.turn", "head.tilt", "torso.pitch", "torso.roll", "larm.raise", "rarm.raise", "larm.swing", "rarm.swing", "larm.twist", "rarm.twist",
      "lleg.swing", "rleg.swing", "lleg.raise", "rleg.raise")


def frame_of(i):
    return int((i + 0.85) * HOLD * FPS)


def build():
    import anim
    import fx
    import heights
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
            k = dict({c: 0.0 for c in CH}, **{"root.ground": 1.0, "root.x": x, "root.y": y, "root.z": z, "root.yaw": yaw}, **joints)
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
