"""The five friends standing in a row with the resting smile: raw material for the channel picture
(bounce/render/profile_still.py places them itself)."""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402


def build():
    S = anim.Scene("profile5", duration=2 / 24, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "toon3d")
    for i, n in enumerate(os.environ.get("FIVE", "nubi,lolo,moko,tali,mellow").split(",")):
        a = S.actor(n, avatar=n, x=(i - 2) * 7.0, y=0.0, yaw=0)
        a.face(0, os.environ.get("FACE_" + n.upper(), "happy"))
    S.cut(0.0, tx=0.0, ty=0.0, tz=3.0, dist=30.0, az=0, el=0, fov=30)
    return S
