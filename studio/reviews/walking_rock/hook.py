"""Runs bounce/render/blender_render.py with the walking_rock test rig added (engine files stay untouched).

    blender -b --python studio/reviews/walking_rock/hook.py -- <bake.json> <outdir> [options of blender_render.py]
    ROCK_MEASURE=<out.json>  also write the measured gaps;  ROCK_ONLY=1  measure, draw nothing
"""
import os
import sys

RW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [os.path.join(RW, "studio", "reviews", "walking_rock"), os.path.join(RW, "blender")]
import kids3d  # noqa: E402

_N = kids3d.EXPR["neutral"]
kids3d.EXPR["yawn"] = (6, -20, -6, 0.09, -12, 0.0, 0.55, 0.0, 0.0, 0.9)       # test face: eyes nearly shut, a big round mouth
kids3d.EXPR["sleepy"] = (26, -44, -4, 0.03, -8, 1.0, 0.0, 0.8, 0.0, 0.0)
kids3d.EXPR["kind"] = (66, -44, -8, 0.10, -14, 1.0, 0.0, 1.0, 0.0, 0.0)       # the closed smile with the brows a little up and soft
if os.environ.get("ROCK_STILLS"):
    kids3d.NO_BLINK = tuple(kids3d.EXPR)
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = "bsets.build_effects(data)\n"
assert _s.count(_mark) == 1
_s = _s.replace(_mark, "exec(compile(open(%r).read(), 'rock_apply', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "apply.py") + _mark)
_mark2 = 'PICK = opt("--pick", None)'
assert _s.count(_mark2) == 1
_s = _s.replace(_mark2, "exec(compile(open(%r).read(), 'rock_measure', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "measure.py") + _mark2)
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p})
