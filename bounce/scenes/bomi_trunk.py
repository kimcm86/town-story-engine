"""Bomi's head for the trunk comparison (2026-12-29): one view a frame, same light, camera and calm shut smile as the
face pictures of all_friends.py.

    KIDS_AVATARS=<dir with that trunk's bomi> LOOK=toon3d python3 bounce/run.py bounce/scenes/bomi_trunk.py \
        --sheet-only --frames 1-5 --res 720x720 --quality final
    frame 1 front, 2 three-quarter, 3 side, 4 the slight turn of the face pictures, 5 blowing (head back, seen from the side front)
Then tools/bomi_trunk_sheet.py puts the columns together."""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import heights as HT  # noqa: E402

VIEWS = [("front", 0, 0, 0.0), ("threeq", -42, 0, 0.3), ("side", -90, 0, 0.7), ("slight", -16, 0, 0.0), ("blow", -62, -24, 0.5)]   # name, yaw, head.nod, camera to the side


def build():
    S = anim.Scene("bomi_trunk", duration=len(VIEWS) / 24, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    box = HT.head_box("bomi", HT.size_of("bomi"))
    tz = (box[0][2] - 0.55 + max(box[1][2], 4.7)) / 2 + 0.1
    for i, (n, yaw, nod, tx) in enumerate(VIEWS):
        a = S.actor(n, avatar=anim.sized("bomi", HT.size_of("bomi")), x=0.0, y=0.0, yaw=yaw)
        a.face(0, "happy")
        if nod:
            a.key(0, {"head.nod": nod})
        a.show(0, i == 0)
        if i:
            a.show(i / 24 - 1e-3, True)
        a.show((i + 1) / 24 - 1e-3, False)
        S.cut(max(0.0, i / 24 - 1e-3), tx=tx, ty=0.0, tz=tz + (0.25 if nod else 0.0), dist=20.0, az=0, el=3, fov=16.6)
    return S
