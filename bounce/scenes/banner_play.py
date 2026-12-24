"""Eight friends at play, one still: raw poses for the channel banner (bounce/render/banner_still.py places them)."""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402

RUN = {"larm.swing": 55, "rarm.swing": -45, "arms.raise": (14, 14), "larm.elbow": 60, "rarm.elbow": 55,
       "rleg.swing": 48, "rleg.knee": 50, "lleg.swing": -38, "lleg.knee": 55, "torso.pitch": 8}
POSE = {
    "tali": ("happy", dict(RUN, **{"larm.swing": 95, "rarm.swing": 85, "larm.elbow": 8, "rarm.elbow": 8})),
    "tavi": ("joy_open", dict(RUN, **{"larm.swing": 0, "rarm.swing": 0, "arms.raise": (95, 95), "larm.elbow": 10,
                                      "rarm.elbow": 10, "head.tilt": 6})),
    "nubi": ("joy_open", dict(RUN)),
    "moko": ("happy", {"rleg.swing": 58, "rleg.knee": 12, "lleg.swing": -8, "arms.raise": (62, 62), "torso.pitch": -8}),
    "pipo": ("joy_open", {"arms.raise": (72, 72), "lleg.raise": 18, "rleg.raise": 18, "lleg.knee": 35, "rleg.knee": 35}),
    "lolo": ("happy", {"larm.swing": 150, "larm.raise": -20, "rarm.raise": 35, "head.tilt": 8, "head.nod": -6}),
    "mellow": ("happy", {"lleg.swing": 88, "rleg.swing": 88, "legs.raise": (12, 12), "arms.raise": (24, 24), "head.tilt": 6}),
    "miso": ("joy_open", {"arms.raise": (98, 98), "head.tilt": -8, "lleg.swing": 25, "lleg.knee": 50, "rleg.swing": -10, "rleg.knee": 40}),
}


def build():
    S = anim.Scene("banner_play", duration=2 / 24, set_name="kids_meadow")
    S.look = "toon3d"
    for i, (n, (face, pose)) in enumerate(POSE.items()):
        a = S.actor(n, avatar=n, x=(i - 4) * 7.0, y=0.0, yaw=0)
        a.key(0, pose)
        a.face(0, os.environ.get("FACE_" + n.upper(), face))
    S.props.append(dict(kind="lib", prop="soccer_ball", name="ball", pos=(1.95, 1.6, 0.5), yaw=25, size=(1.4, 1.4, 1.4)))
    S.cut(0.0, tx=0.0, ty=0.0, tz=3.0, dist=30.0, az=0, el=0, fov=30)
    return S
