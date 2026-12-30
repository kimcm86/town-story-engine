"""Bomi's trunk in motion (2026-12-29, for the VP before film 5's shot 6): the trunk uncurls and lifts, he blows with a
shut mouth and slightly full cheeks, the trunk curls back. Two views of the same move: from the side and near the front.

    KIDS_AVATARS=<dir with the new bomi> python3 bounce/run.py bounce/scenes/bomi_blow_test.py --curves --out <dir>
    blender -b --python bounce/render/blender_render.py -- <dir>/bake.json <dir>/frames --res 960x540 --grey workbench
The middle of the move must not kink or thin out."""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import heights as HT  # noqa: E402

UP, BLOW, DOWN, END = 0.5, 1.2, 2.3, 3.2          # the trunk starts up, is up (he blows), starts down, the end


def build():
    S = anim.Scene("bomi_blow_test", duration=END, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    box = HT.head_box("bomi", HT.size_of("bomi"))
    tz = (box[0][2] - 0.55 + max(box[1][2], 4.7)) / 2 + 0.45
    for n, x, yaw in (("side", 1.45, -72), ("front", -1.5, -16)):
        a = S.actor(n, avatar=anim.sized("bomi", HT.size_of("bomi")), x=x, y=0.0, yaw=yaw)
        a.face(0, "happy")
        a.move(UP - 0.1, 0.5, {"head.nod": -20})            # the head goes back a little ahead of the trunk
        a.shape(UP, "blow", 1.0, BLOW - UP)
        a.shape(BLOW - 0.15, "puff", 1.0, 0.25)
        a.shape(DOWN - 0.1, "puff", 0.0, 0.3)
        a.shape(DOWN, "blow", 0.0, 0.7)
        a.move(DOWN + 0.1, 0.6, {"head.nod": 0})
    S.cut(0.0, tx=0.0, ty=0.0, tz=tz, dist=20.0, az=0, el=3, fov=17.5)
    return S
