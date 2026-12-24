"""Whisker check in motion (2026-12-24): tavi and miso turn their heads, then run a few steps, in the snow.

    KIDS_AVATARS=<model dir> LOOK=toon3d python bounce/run.py bounce/scenes/film2_whisk.py --sheet-only \
        --fps 24 --res 540x960        36 frames (1.5 s); look at the frames enlarged for whiskers that flicker or break up
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import walk  # noqa: E402


def build():
    S = anim.Scene("film2_whisk", duration=1.5, set_name="kids_snow_hill")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    tavi = S.actor("tavi", avatar="tavi", x=1.6, y=-0.5, yaw=0)
    miso = S.actor("miso", avatar="miso", x=-1.6, y=-0.5, yaw=0)
    for a, sg in ((tavi, 1), (miso, -1)):
        a.face(0, "happy")
        a.key(0.0, {"head.turn": 0})
        a.key(0.3, {"head.turn": 38 * sg, "head.nod": 6})
        a.key(0.6, {"head.turn": -30 * sg, "head.nod": -6})
        a.key(0.8, {"head.turn": 0, "head.nod": 0})
        walk.walk(a, 0.8, sg * 1.6, 3.0, scene=S, gait="run", stop_at_end=False)
    S.cut(0.0, tx=0.0, ty=0.6, tz=2.9, dist=15.0, az=0, el=4, fov=40)
    return S
