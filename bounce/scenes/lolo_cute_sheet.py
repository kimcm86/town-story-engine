"""Lolo candidates in the film look (2026-12-24): one lolo from the front and one three-quarter, on the track.

    KIDS_AVATARS=<dir with lolo> python bounce/run.py bounce/scenes/lolo_cute_sheet.py --sheet-only --res 900x500
        frame 1 = resting face (closed smile), frame 30 = open laugh
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402


def build():
    S = anim.Scene("lolo_cute_sheet", duration=1.25, set_name="kids_track")
    S.look = os.environ.get("LOOK", "toon3d")
    a = S.actor("front", avatar="lolo", x=2.8, y=61.0, yaw=0)
    b = S.actor("tq", avatar="lolo", x=-2.8, y=61.0, yaw=38)
    for f in (a, b):
        f.face(0, "happy")
        f.face(0.5, "joy_open")
    S.cut(0.0, tx=0.0, ty=61.0, tz=2.9, dist=11.3, az=0, el=3, fov=40)
    return S
