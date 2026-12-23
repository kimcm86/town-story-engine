"""Look B proof on the track (2026-12-23): the five friends just past the finish gate.

    LOOK=toon3d python bounce/run.py bounce/scenes/lookproof_track.py --sheet-only --frames 25-26
        frame 25 = wide: nubi, mellow, lolo and tali in front, moko jumping behind, the gate banner above them
        frame 26 = close: mellow and lolo

Rules kept here: the gate is `finish_gate_track` (posts on the grass outside every lane); no raised arm crosses
the friend's own face, ears or gills (arms go out to the side, hands away from the head).
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import propinfo  # noqa: E402

T1 = 1.0
Y = 70.0
SIDE = {"larm.swing": 150, "larm.raise": -66, "rarm.swing": 148, "rarm.raise": -62}     # arms wide, clear of the head


def build():
    S = anim.Scene("lookproof_track", duration=T1 + 2 / 24, set_name="kids_track")
    S.look = os.environ.get("LOOK", "toon3d")
    S.fx_heads = S.look == "kids_golden"
    S.abs0 = 12.0
    S.props.append(dict(kind="lib", prop="finish_gate_track", name="gate", pos=(0.0, 64.0, 0.0), yaw=0,
                        size=propinfo.size("finish_gate_track")))
    nubi = S.actor("nubi", avatar="nubi", x=3.5, y=Y + 0.6, yaw=6)
    mellow = S.actor("mellow", avatar="mellow", x=1.0, y=Y, yaw=0)
    lolo = S.actor("lolo", avatar="lolo", x=-1.5, y=Y + 0.4, yaw=-4)
    moko = S.actor("moko", avatar="moko", x=2.3, y=Y - 3.4, yaw=3)
    tali = S.actor("tali", avatar="tali", x=-4.1, y=Y - 0.2, yaw=-10)
    nubi.key(0, dict(SIDE, **{"torso.roll": -6, "head.tilt": 8, "head.nod": -8, "lleg.swing": -20}))
    nubi.face(0, "joy_open")
    mellow.key(0, {"head.nod": -6, "head.tilt": -4, "rarm.swing": 150, "rarm.raise": -64, "larm.raise": 10, "torso.roll": 3})
    mellow.face(0, "happy")
    lolo.key(0, dict(SIDE, **{"rarm.swing": 40, "rarm.raise": 14, "root.z": 0.9, "root.ground": 0.0, "torso.roll": 6, "head.tilt": -8, "head.nod": -10,
                               "lleg.swing": -22, "rleg.swing": 14}))
    lolo.face(0, "joy_open")
    moko.key(0, dict(SIDE, **{"root.z": 2.6, "root.ground": 0.0, "head.nod": 2, "lleg.raise": 22, "rleg.raise": 18}))
    moko.face(0, "joy_open")
    tali.key(0, {"head.nod": 4, "head.tilt": 6, "larm.swing": 150, "larm.raise": -64, "rarm.raise": 10})
    tali.face(0, "happy")
    S.cut(0.0, tx=-0.35, ty=Y - 1.0, tz=4.2, dist=25.0, az=-3, el=9, fov=46)
    S.cut(T1 + 1 / 24 - 1e-4, tx=-0.25, ty=Y, tz=3.3, dist=12.0, az=5, el=4, fov=40)
    return S


if __name__ == "__main__":
    import shots as C
    S = build()
    S.prepare()
    for t in (T1, T1 + 1 / 24):
        c = S.camera_at(t).sample(t)
        print("t=%.3f" % t, "gate top", [round(v, 2) for v in C.project(c, (0, 64, 11.0))], "post", [round(v, 2) for v in C.project(c, (12.6, 64, 5))])
        for a in S.actors:
            b = a.bounds(t)
            print("  %-7s head (%.2f, %.2f)  feet v %.2f" % ((a.name,) + tuple(C.project(c, b["head"])[:2]) + (C.project(c, (b["head"][0], b["head"][1], b["min"][2]))[1],)))
