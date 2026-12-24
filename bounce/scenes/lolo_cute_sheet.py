"""Lolo in the film look (2026-12-24), on the track. Three camera set-ups, one picture each is enough:

    KIDS_AVATARS=<dir with lolo> python bounce/run.py bounce/scenes/lolo_cute_sheet.py --sheet-only --res 900x500 --frames N-N
        frame  1  front and three-quarter, resting face (closed smile);  frame 20  the same, open laugh
        frame 30  side and back, resting face;  frame 42  the same, open laugh
        frame 54  head turned 60 and nodding down / head tilted 22 / arms up at 120 and head down;  frame 64  eyes shut
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402

F = 1 / 24.0


def build():
    S = anim.Scene("lolo_cute_sheet", duration=66 * F, set_name="kids_track")
    S.look = os.environ.get("LOOK", "toon3d")
    a = S.actor("front", avatar="lolo", x=2.8, y=61.0, yaw=0)
    b = S.actor("tq", avatar="lolo", x=-2.8, y=61.0, yaw=38)
    c = S.actor("side", avatar="lolo", x=22.8, y=61.0, yaw=90)
    d = S.actor("back", avatar="lolo", x=17.2, y=61.0, yaw=180)
    e = S.actor("turn", avatar="lolo", x=45.0, y=61.0, yaw=0)
    f = S.actor("tilt", avatar="lolo", x=40.0, y=61.0, yaw=0)
    g = S.actor("arms", avatar="lolo", x=35.0, y=61.0, yaw=20)
    for q in (a, b, c, d, e, f, g):
        q.face(0, "happy")
    for q in (a, b):
        q.face(4 * F, "joy_open")
    for q in (c, d):
        q.face(32 * F, "joy_open")
    for q in (e, f, g):
        q.face(56 * F, "sleep")
    e.key(0, {"head.turn": 60, "head.nod": 18})
    f.key(0, {"head.tilt": 22})
    g.key(0, {"arms.raise": 120, "head.nod": 20})
    S.cut(0.0, tx=0.0, ty=61.0, tz=2.9, dist=11.3, az=0, el=3, fov=40)
    S.cut(26 * F, tx=20.0, ty=61.0, tz=2.9, dist=11.3, az=0, el=3, fov=40)
    S.cut(50 * F, tx=40.0, ty=61.0, tz=2.9, dist=14.5, az=0, el=3, fov=40)
    return S
