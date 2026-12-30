"""head pictures of several friends in one run: F5_VIEWS="friend/face/yaw/set ..." (model folder = friend; others by KIDS_AVATARS)"""
import math, os, sys
B = "/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/bounce"
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, heights as HT
VIEWS = [v.split("/") for v in os.environ["F5_VIEWS"].split()]
def build():
    S = anim.Scene("multi", duration=len(VIEWS) / 24, set_name="kids_meadow"); S.look = "toon3d"; S.dof = -1.0; S.abs0 = 12.0
    for i, (fr, face, yaw) in enumerate(VIEWS):
        yaw = float(yaw); box = HT.head_box(fr, HT.size_of(fr)); tz = (box[0][2] - 0.55 + max(box[1][2], 4.7)) / 2 + 0.1
        a = S.actor("v%d" % i, avatar=anim.sized(fr, HT.size_of(fr)), x=0.0, y=0.0, yaw=yaw); a.face(0, face); a.show(0, i == 0)
        if i: a.show(i / 24 - 1e-3, True)
        a.show((i + 1) / 24 - 1e-3, False)
        tx = (0.43 if yaw < -30 else 0.0) * (0.7 if fr == "bomi" else 0.3)
        S.cut(max(0.0, i / 24 - 1e-3), tx=tx, ty=0, tz=tz, dist=20.0, az=0, el=3, fov=16.6)
    return S
