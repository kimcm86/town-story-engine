"""Runs bounce/render/blender_render.py with the film-4 Duru's cover and drum (his extra joints and faces are in blender/kids3d.py).

    blender -b --python studio/reviews/walking_rock/hook4.py -- <bake.json> <outdir> [options of blender_render.py]
    ROCK_SEEN=<out.json>     count, frame by frame, how many points of the honey shell the camera sees
    ROCK_MEASURE=<out.json>  also write the measured gaps;  ROCK_ONLY=1  measure, draw nothing
"""
import os
import sys

RW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [os.path.join(RW, "bounce", "render"), os.path.join(RW, "studio", "reviews", "walking_rock"), os.path.join(RW, "blender")]
import kids3d  # noqa: E402

_a, _b = kids3d.EXPR["asleep"], kids3d.EXPR["yawn"]             # test faces only (the film's acting kit makes its own steps): a yawn that opens
for _i in range(11):                                           # slowly, and speech with heavy lids
    kids3d.EXPR["yawn%02d" % _i] = tuple(p + (q - p) * _i / 10 for p, q in zip(_a, _b))
kids3d.EXPR["sleepy_talk"] = kids3d.EXPR["sleepy"][:5] + (0.10, 0.0, 0.45, 0.0, 0.15)
if os.environ.get("ROCK_STILLS"):
    kids3d.NO_BLINK = tuple(kids3d.EXPR)
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = "bsets.build_effects(data)\n"
assert _s.count(_mark) == 1
_s = _s.replace(_mark, "exec(compile(open(%r).read(), 'rock_apply', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "apply4.py") + _mark)
_mark2 = 'PICK = opt("--pick", None)'
assert _s.count(_mark2) == 1
if os.environ.get("ROCK_MEASURE") or os.environ.get("ROCK_SEEN"):
    _s = _s.replace(_mark2, "exec(compile(open(%r).read(), 'rock_measure', 'exec'))\n" % os.path.join(RW, "studio", "reviews", "walking_rock", "measure4.py") + _mark2)
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p})
