"""Runs bounce/render/blender_render.py on a film-4 bake and measures cutting and contact in every frame before (or instead of) drawing.

    blender -b --python studio/reviews/walking_rock/hook4.py -- <bake.json> <outdir> [options of blender_render.py]
    ROCK_MEASURE=<out.json>  write the measured gaps;  ROCK_ONLY=1  measure, draw nothing
    ROCK_SEEN=<out.json>     count, frame by frame, how many points of the honey shell the camera sees through the cover
The easy way: bash studio/reviews/walking_rock/measure4.sh <beat>
"""
import os
import sys

RW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [os.path.join(RW, "bounce", "render"), os.path.join(RW, "bounce", "core"), os.path.join(RW, "blender")]
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = 'PICK = opt("--pick", None)'
assert _s.count(_mark) == 1
_s = _s.replace(_mark, "exec(compile(open(%r).read(), 'rock_measure', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "measure4.py") + _mark)
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p})
