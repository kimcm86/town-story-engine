"""Look comparison (CEO 2026-12-22: "ours is close to 3D; try a more cartoon-like style and compare").

The SAME moments in the SAME framing for every look (LOOK=kids_golden | toon3d | toon2d):

    LOOK=toon3d python bounce/run.py bounce/scenes/lookcompare.py --sheet-only --frames 25-26 ...
        frame 25 = moment 1: four friends outdoors, happily calling and waving at the camera
        frame 26 = moment 2: close-up, nubi surprised and delighted at the ball
        frame 27 = mellow from the front and three-quarter (his cartoon-look head, CEO 2026-12-22)
        frame 28 = mellow's smile, surprise and wink side by side (to be judged at 180x320)
    CLIP=1 LOOK=toon2d python bounce/run.py bounce/scenes/lookcompare.py ...
        a 2.5 s test: nubi waves and hops with joy (no running), to judge outline flicker and render time

Poses are keyed by hand here (line of action first: one curve from the planted foot to the raised hand).
python bounce/scenes/lookcompare.py prints where every head lands in the frame (no Blender needed).
"""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import shots as C  # noqa: E402

T1, T2 = 1.0, 1.0 + 1 / 24          # the two stills (springs have settled by then)
BALL = (1.75, 2.1)                  # the ball of moment 2 (far from moment 1's frame: at x = 40)
X2 = 40.0                           # moment 2 is played 40 studs to the side, so the two never share a frame


def _const(a, **vals):
    @a.layer
    def _fn(actor, t):
        return vals
    return _fn


def _group(S):
    """Moment 1. Portrait frame, so the four friends stand in a diamond (one in front, two in the middle, one
    jumping behind) under a high camera: four big faces stacked up the frame instead of a small row.
    Each friend calls in their own way: nubi reaches for us, lolo cups her hands and shouts, mellow gives one
    slow big wave, moko jumps with everything he has. (+x is the LEFT of the picture.)"""
    nubi = S.actor("nubi", avatar="nubi", x=0.1, y=4.3, yaw=-4)
    lolo = S.actor("lolo", avatar="lolo", x=2.3, y=0.4, yaw=8)
    mellow = S.actor("mellow", avatar="mellow", x=-2.2, y=0.2, yaw=-9)
    moko = S.actor("moko", avatar="moko", x=-0.1, y=-3.3, yaw=3)
    # nubi: one curve from the planted right foot up through the body into the waving right hand; the left hand
    # reaches toward the camera, the left leg kicks back; chin up into the lens.
    nubi.key(0, {"torso.pitch": 14, "torso.roll": -9, "torso.twist": 8, "head.nod": -22, "head.tilt": 10, "head.turn": 4,
                 "rarm.swing": 158, "rarm.raise": -58, "rarm.twist": 6, "larm.swing": 62, "larm.raise": 34, "larm.twist": -12,
                 "lleg.swing": -38, "lleg.raise": 10, "rleg.swing": 8})
    nubi.face(0, "joy_open")
    # lolo: a little hop, both hands cupped beside the mouth, head thrown to one side: "he-e-ey!"
    lolo.key(0, {"root.z": 1.15, "root.ground": 0.0, "torso.pitch": 8, "torso.roll": 8, "head.nod": -22, "head.tilt": -12,
                 "head.turn": 0, "larm.swing": 150, "larm.raise": -66, "larm.twist": -8, "rarm.swing": 146, "rarm.raise": -62,
                 "rarm.twist": 8, "lleg.swing": -24, "rleg.swing": 16, "legs.raise": 6})
    lolo.face(0, "joy_open")
    _const(lolo, **{"root.squash": -0.06})
    # mellow: both feet on the ground, weight on one leg, one slow wide wave, the other hand on his tummy.
    mellow.key(0, {"root.z": 0.55, "root.ground": 0.0, "torso.roll": 7, "torso.pitch": 2, "torso.twist": 0, "head.tilt": 9, "head.nod": -15, "head.turn": 0,
                   "rarm.swing": 160, "rarm.raise": -60, "rarm.twist": 8, "larm.swing": 46, "larm.raise": 8, "larm.twist": -52,
                   "rleg.raise": 8, "lleg.raise": 3})
    mellow.face(0, "happy")
    # moko: the top of a big jump, arms flung wide, legs apart, stretched long.
    moko.key(0, {"root.z": 3.0, "root.ground": 0.0, "torso.roll": -6, "torso.pitch": -5, "head.tilt": 7, "head.nod": 6,
                 "larm.swing": 168, "larm.raise": -60, "rarm.swing": 162, "rarm.raise": -52,
                 "lleg.raise": 28, "rleg.raise": 20, "lleg.swing": 16, "rleg.swing": -20})
    moko.face(0, "joy_open")
    _const(moko, **{"root.squash": -0.1})
    cam = S.cut(0.0, tx=0.3, ty=0.3, tz=3.9, dist=19.2, az=-2, el=21, fov=46)
    return [nubi, lolo, moko, mellow], cam


def _close(S):
    """Moment 2. Nubi has just found the ball: leaning in over it, hands flung up, eyes wide, laughing mouth."""
    n2 = S.actor("nubi2", avatar="nubi", x=X2 - 0.75, y=0.0, yaw=-33)
    n2.key(0, {"torso.pitch": 17, "torso.roll": 8, "torso.twist": -8, "head.nod": 7, "head.tilt": -11, "head.turn": -6,
               "larm.swing": 112, "larm.raise": -64, "larm.twist": -10, "rarm.swing": 126, "rarm.raise": -50, "rarm.twist": -6,
               "rleg.swing": -32, "rleg.raise": 8, "lleg.swing": 12})
    n2.face(0, "pop_joy")
    _const(n2, **{"root.squash": -0.04})
    S.props.append(dict(kind="lib", prop="soccer_ball", name="ball", pos=(X2 + BALL[0], BALL[1], 0.0), yaw=25,
                        size=(1.3, 1.3, 1.3)))
    cam = S.cut(T2 - 1e-4, tx=X2 + 0.25, ty=0.9, tz=2.55, dist=9.9, az=-17, el=10, fov=40)
    return n2, cam


def _mellow(S):
    """Moment 3 (CEO: mellow's eyes): mellow from the front and three-quarter, calm, a small wave."""
    T3 = T2 + 1 / 24
    m1 = S.actor("mellow_f", avatar="mellow", x=-34.0 + 1.75, y=8.0, yaw=4)
    m2 = S.actor("mellow_q", avatar="mellow", x=-34.0 - 1.75, y=8.3, yaw=-42)
    m1.key(0, {"head.tilt": 5, "head.nod": -3, "rarm.swing": 150, "rarm.raise": -62, "larm.raise": 8})
    m2.key(0, {"head.tilt": -4, "head.nod": -2, "arms.raise": (8, 8), "torso.roll": -2})
    m1.face(0, "happy")
    m2.face(0, "neutral")
    S.cut(T3 - 1e-4, tx=-34.0, ty=8.1, tz=3.2, dist=16.0, az=0, el=5, fov=40)


def _faces(S):
    """Moment 4 (study lesson: judge a face small, at 180x320): mellow smiling, surprised and winking."""
    T4 = T2 + 2 / 24
    for k, (face, wink) in enumerate((("happy", 0), ("surprise", 0), ("happy", 1))):
        m = S.actor("mellow_e%d" % k, avatar="mellow", x=-34.0 + 2.6 * (1 - k), y=-14.0, yaw=0)
        m.key(0, {"head.nod": -3})
        m.face(0, face)
        if wink:
            import acting
            acting.get(m).wink(T4 - 0.17, "r", 0.34)
            acting.finalize(S, {m.name: m}, listen=False)
    S.cut(T4 - 1e-4, tx=-34.0, ty=-14.0, tz=3.5, dist=11.5, az=0, el=3, fov=40)


def _clip(S):
    """Motion test (2.5 s): nubi waves, then two joyful hops on the spot. Camera: medium, a slow push."""
    import kidjump
    import act as A
    nubi = S.actor("nubi", avatar="nubi", x=0.0, y=0.8, yaw=-6)
    nubi.face(0, "happy")
    A.wave(nubi, 0.12, side="r", n=2, face="grin_open")
    nubi.face(1.02, "joy_open")
    kidjump.splash_jump(nubi, 1.05, height=1.5, splash=False)
    kidjump.splash_jump(nubi, 1.05 + 0.30 + kidjump.air_time(1.5) + 0.16, height=1.0, splash=False)
    S.props.append(dict(kind="lib", prop="soccer_ball", name="ball", pos=(2.3, 1.6, 0.0), yaw=25, size=(1.3, 1.3, 1.3)))
    cam = S.cut(0.0, tx=0.35, ty=0.8, tz=3.0, dist=13.5, az=-10, el=7, fov=42)
    cam.move(0.0, 2.5, ease="linear", dist=12.6)
    return nubi, cam


def build():
    clip = bool(os.environ.get("CLIP"))
    S = anim.Scene("lookcompare", duration=2.5 if clip else T2 + 4 / 24, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "kids_golden")
    S.fx_heads = True
    S.abs0 = 12.0
    if clip:
        _clip(S)
    else:
        _group(S)
        _close(S)
        _mellow(S)
        _faces(S)
    return S


if __name__ == "__main__":
    S = build()
    S.prepare()
    for t in (T1, T2):
        c = S.camera_at(t).sample(t)
        print("t=%.3f cam pos %s fov %s" % (t, [round(v, 2) for v in c["pos"]], c["fov"]))
        print("  ball", [round(v, 2) for v in C.project(c, (X2 + BALL[0], BALL[1], 0.65))])
        for a in S.actors:
            b = a.bounds(t)
            u, v, d = C.project(c, b["head"])
            u0, v0, _ = C.project(c, (b["min"][0], b["head"][1], b["max"][2]))
            u1, v1, _ = C.project(c, (b["max"][0], b["head"][1], b["min"][2]))
            print("  %-7s head (%.2f, %.2f) d=%.1f   box u %.2f..%.2f v %.2f..%.2f" % (a.name, u, v, d, u0, u1, v0, v1))
