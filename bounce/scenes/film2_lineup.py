"""Film 2 friends in the snow (2026-12-24): tavi, pipo and miso beside mellow for size, look B (toon3d).

    KIDS_AVATARS=<dir with tavi, pipo, miso, mellow> LOOK=toon3d python bounce/run.py bounce/scenes/film2_lineup.py \
        --sheet-only --frames 25-26 --res 960x540
        frame 25 = all four standing, frame 26 = closer on the three, tavi with both arms out to the side
"""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402

T1 = 1.0


def build():
    S = anim.Scene("film2_lineup", duration=T1 + 2 / 24, set_name="kids_snow_hill")
    S.look = os.environ.get("LOOK", "toon3d")
    S.abs0 = 12.0
    mellow = S.actor("mellow", avatar="mellow", x=4.4, y=0.0, yaw=8)
    tavi = S.actor("tavi", avatar="tavi", x=1.3, y=0.0, yaw=4)
    pipo = S.actor("pipo", avatar="pipo", x=-1.3, y=0.2, yaw=-4)
    miso = S.actor("miso", avatar="miso", x=-3.8, y=0.0, yaw=-10)
    mellow.face(0, "happy")
    tavi.key(0, {"larm.swing": 150, "larm.raise": -66, "rarm.swing": 148, "rarm.raise": -62, "head.tilt": 5})
    tavi.face(0, "joy_open")
    pipo.key(0, {"head.nod": -6})
    pipo.face(0, "happy_open")
    miso.key(0, {"head.tilt": -6})
    miso.face(0, "happy")
    S.cut(0.0, tx=0.3, ty=0.0, tz=2.7, dist=12.5, az=0, el=5, fov=40)
    S.cut(T1 + 1 / 24 - 1e-4, tx=-1.2, ty=0.0, tz=2.7, dist=8.5, az=4, el=4, fov=40)
    return S
