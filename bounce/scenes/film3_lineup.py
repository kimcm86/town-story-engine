"""Film 3 friends side by side (2026-12-25): tori, somi, nubi and mellow for size and body type, in the film look.

    KIDS_AVATARS=<dir with the four> LOOK=toon3d python bounce/run.py bounce/scenes/film3_lineup.py \
        --sheet-only --frames 23-24 --res 1280x720
        frame 23 = from the front, frame 24 = three-quarter
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402

T1 = 23 / 24


def build():
    S = anim.Scene("film3_lineup", duration=1.0, set_name=os.environ.get("SET", "kids_meadow"))
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0                                   # everyone sharp
    S.abs0 = 12.0
    for n, x in (("tori", 6.0), ("somi", 2.0), ("nubi", -2.0), ("mellow", -6.0)):
        a = S.actor(n, avatar=n, x=x, y=0.0, yaw=0)
        a.key(T1 - 1e-3, {"root.yaw": 0})
        a.key(T1, {"root.yaw": -38})
        a.nospring(["root.yaw"], 0, 2)
        a.face(0, "happy")
    S.cut(0.0, tx=0.0, ty=0.0, tz=2.6, dist=15.5, az=0, el=4, fov=40)
    return S
