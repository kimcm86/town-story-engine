"""Runs bounce/render/blender_render.py on one frame of a bake, once per forced mouth (model files and engine stay untouched).
    MOUTHS=<json: [[label, who, [close, wide, smile, sad, o] or null, [12 talk values] or null], ...]> FRAME=<n>
    blender -b --python mhook.py -- <bake.json> <outdir> [options of blender_render.py]"""
import json
import os
import sys

RW = os.environ["RW"]
sys.path[:0] = [os.path.join(RW, "blender")]
import kids3d  # noqa: E402

FORCE = {}
_old = kids3d.FaceCtl.apply


def apply(self, i):
    f = FORCE.get(self.name)
    if not f or not self.track:
        return _old(self, i)
    v = list(self.track[max(0, min(len(self.track) - 1, i))])
    v += [0.0] * (14 - len(v))
    v = v[:14]
    if f[0]:
        v[5:10] = f[0]
    if f[1]:
        if self.small is None:
            import kids_talk
            self.small = kids_talk.add(self.obs)
        v += f[1]
    elif self.small:
        self.small.set([0.0] * 5, [1.0, 0, 0, 0, 0])
    self.apply_values(v)


kids3d.FaceCtl.apply = apply
kids3d.NO_BLINK = tuple(kids3d.EXPR)
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = 'PICK = opt("--pick", None)'
assert _s.count(_mark) == 1
_s = _s.replace(_mark, """
import json as _json
for _lab, _who, _m, _t in _json.loads(os.environ["MOUTHS"]):
    FORCE.clear()
    FORCE[_who] = (_m, _t)
    scene.frame_set(int(os.environ["FRAME"]) - 1)
    scene.frame_set(int(os.environ["FRAME"]))
    scene.render.filepath = os.path.join(outdir, _lab)
    bpy.ops.render.render(write_still=True)
    print("MOUTH", _lab, flush=True)
print("RENDERED mouths")
sys.exit(0)
""" + _mark)
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p, "FORCE": FORCE})
