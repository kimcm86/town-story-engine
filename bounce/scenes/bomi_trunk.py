"""One friend's head for model checks (first made for Bomi's trunk, 2026-12-29): one view a frame, same light, camera
and calm shut smile as the face pictures of all_friends.py.

    FRIEND=bomi KIDS_AVATARS=<dir with that model> LOOK=toon3d python3 bounce/run.py bounce/scenes/bomi_trunk.py \
        --sheet-only --frames 1-9 --res 720x720 --quality final
    frame 1 front, 2 three-quarter, 3 side, 4 the slight turn of the face pictures, 5 talking, 6 mouth wide open,
    7 laughing with shut eyes, 8 eyes closed, 9 lids half down, 10 and 11 blowing (with KIDS_SHAPE=blow=1,puff=1: Bomi's trunk and cheeks), 12 talking and 13 wide open from the side,
    14 to 17 a blink (a quarter, half, three quarters, shut), 18 sleepy eyes, 19 surprised wide eyes;
    KIDS_GAZE="<deg right>,<deg up>" turns the eyeballs in every frame
Then tools/bomi_trunk_sheet.py puts pictures together."""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import heights as HT  # noqa: E402

FRIEND = os.environ.get("FRIEND", "bomi")
SIDE = dict(bomi=0.7).get(FRIEND, 0.3)                      # the camera goes with the trunk in the side views
# name, yaw, head.nod, camera to the side (share of SIDE), face
VIEWS = [("front", 0, 0, 0.0, "happy"), ("threeq", -42, 0, 0.43, "happy"), ("side", -90, 0, 1.0, "happy"),
         ("slight", -16, 0, 0.0, "happy"), ("talk", 0, 0, 0.0, "talk"), ("open", -42, 0, 0.43, "joy_open"),
         ("laugh", 0, 0, 0.0, "joy"), ("closed", 0, 0, 0.0, "sleep"), ("half", -42, 0, 0.43, "smug"),
         ("blow", -62, -24, 0.7, "happy"), ("blowfront", -20, -12, 0.0, "happy"),
         ("talkside", -90, 0, 1.0, "talk"), ("openside", -90, 0, 1.0, "joy_open"),
         ("blink25", 0, 0, 0.0, "blink25"), ("blink50", 0, 0, 0.0, "blink50"), ("blink75", 0, 0, 0.0, "blink75"),
         ("blink100", 0, 0, 0.0, "blink100"), ("sleepy", -42, 0, 0.43, "sleepy"), ("surprise", -16, 0, 0.0, "surprise")]


def build():
    S = anim.Scene("bomi_trunk", duration=len(VIEWS) / 24, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    box = HT.head_box(FRIEND, HT.size_of(FRIEND))
    tz = (box[0][2] - 0.55 + max(box[1][2], 4.7)) / 2 + 0.1
    hy = (box[0][1] + box[1][1]) / 2 if abs(box[0][1] + box[1][1]) > 1.0 else 0.0     # a head far in front of the feet (duru_rock on four legs)
    if hy:
        tz = (box[0][2] + box[1][2]) / 2
    for i, (n, yaw, nod, tx, face) in enumerate(VIEWS):
        a = S.actor(n, avatar=anim.sized(FRIEND, HT.size_of(FRIEND)), x=0.0, y=0.0, yaw=yaw)
        a.face(0, face)
        if nod:
            a.key(0, {"head.nod": nod})
        a.show(0, i == 0)
        if i:
            a.show(i / 24 - 1e-3, True)
        a.show((i + 1) / 24 - 1e-3, False)
        S.cut(max(0.0, i / 24 - 1e-3), tx=tx * SIDE - math.sin(math.radians(yaw)) * hy, ty=math.cos(math.radians(yaw)) * hy, tz=tz + (0.25 if nod else 0.0), dist=20.0, az=0, el=3, fov=16.6)
    return S
