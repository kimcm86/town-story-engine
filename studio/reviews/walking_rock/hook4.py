"""Runs bounce/render/blender_render.py with the film-4 Duru's two extra joints and his cover (engine files stay untouched).

    blender -b --python studio/reviews/walking_rock/hook4.py -- <bake.json> <outdir> [options of blender_render.py]
    ROCK_MEASURE=<out.json>  also write the measured gaps;  ROCK_ONLY=1  measure, draw nothing
"""
import os
import sys

RW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [os.path.join(RW, "studio", "reviews", "walking_rock"), os.path.join(RW, "blender")]
import kids3d  # noqa: E402

_N = kids3d.EXPR["neutral"]
kids3d.EXPR["yawn"] = (-22, -17, -6, 0.10, -16, 0.0, 0.9, 0.0, 0.0, 0.35)      # eyes shut, brows up, a round open mouth
kids3d.EXPR["asleep"] = (-22, -19, 0, 0.05, -10, 1.0, 0.0, 0.5, 0.0, 0.0)      # "sleep" with the brows on the forehead
kids3d.EXPR["sleepy"] = (11, -42, -10, 0.09, -22, 1.0, 0.0, 0.45, 0.0, 0.0)      # heavy lids, soft brows, mouth shut
kids3d.EXPR["kind"] = (66, -44, -8, 0.10, -14, 1.0, 0.0, 1.0, 0.0, 0.0)       # the closed smile with the brows a little up and soft
_load = kids3d.load


def load(d, name, av):
    """the extra joints of avatar.json ("Shell", "Tail"): an empty each, their bones follow like the other six"""
    rig = _load(d, name, av)
    arm = next(o for o in rig["collection"].objects if o.type == "ARMATURE")
    piv = {**av["pivots"], **{k: e["pivot"] for k, e in av.get("extra_bones", {}).items()}}
    for n, e in av.get("extra_bones", {}).items():
        j = kids3d.bpy.data.objects.new("%s_%s_joint" % (name, n), None)
        rig["collection"].objects.link(j)
        j.parent = rig["joints"][e["parent"]]
        j.location = kids3d.Vector(piv[n]) - kids3d.Vector(piv[e["parent"]])
        rig["joints"][n] = j
        arm.pose.bones[n].constraints.new("COPY_TRANSFORMS").target = j
    return rig


kids3d.load = load
if os.environ.get("ROCK_STILLS"):
    kids3d.NO_BLINK = tuple(kids3d.EXPR)
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = "bsets.build_effects(data)\n"
assert _s.count(_mark) == 1
_s = _s.replace(_mark, "exec(compile(open(%r).read(), 'rock_apply', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "apply4.py") + _mark)
_mark2 = 'PICK = opt("--pick", None)'
assert _s.count(_mark2) == 1
if os.environ.get("ROCK_MEASURE"):
    _s = _s.replace(_mark2, "exec(compile(open(%r).read(), 'rock_measure', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "measure4.py") + _mark2)
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p})
