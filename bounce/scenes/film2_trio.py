"""Film 2's three friends in the snow, portrait, all in focus (2026-12-24): tavi, pipo, miso in look B.

    KIDS_AVATARS=<model dir> FACE=happy LOOK=toon3d python bounce/run.py bounce/scenes/film2_trio.py \
        --sheet-only --frames 25-25 --res 540x960          FACE=happy: mouths closed, FACE=joy_open: mouths open
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402

T1 = 1.0


def build():
    S = anim.Scene("film2_trio", duration=T1 + 1 / 24, set_name="kids_snow_hill")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0                                   # everyone sharp
    S.abs0 = 12.0
    f = os.environ.get("FACE", "happy")
    for n, x, y, yaw in (("tavi", 2.4, 0.0, 8), ("pipo", 0.0, 0.3, 0), ("miso", -2.4, 0.0, -8)):
        a = S.actor(n, avatar=n, x=x, y=y, yaw=yaw)
        a.face(0, f)
    S.cut(0.0, tx=0.0, ty=0.0, tz=2.6, dist=float(os.environ.get("DIST", 21.0)), az=0, el=4, fov=40)
    return S
