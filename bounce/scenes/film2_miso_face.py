"""Miso's whole face twice (front and three-quarter) in the snow, look B: for showing a face change.

    KIDS_AVATARS=<model dir> FACE=happy LOOK=toon3d python bounce/run.py bounce/scenes/film2_miso_face.py \\
        --sheet-only --frames 25-25 --res 960x540
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402


def build():
    S = anim.Scene("film2_miso_face", duration=1.0 + 1 / 24, set_name="kids_snow_hill")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    for i, (x, yaw) in enumerate(((1.7, 0), (-1.7, float(os.environ.get("YAW", 38))))):
        a = S.actor("miso%d" % i, avatar=os.environ.get("WHO", "miso"), x=x, y=0.0, yaw=yaw)
        a.face(0, os.environ.get("FACE", "happy"))
    S.cut(0.0, tx=0.0, ty=0.0, tz=float(os.environ.get("TZ", 3.45)), dist=float(os.environ.get("DIST", 8.5)), az=0, el=2, fov=40)
    return S
