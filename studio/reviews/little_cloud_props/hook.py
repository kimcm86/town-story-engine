"""Runs bounce/render/blender_render.py with film 5's test clouds added (engine files stay untouched).
    LC_DIR=<this folder> blender -b --python hook.py -- <bake.json> <outdir> [options of blender_render.py]"""
import os

H = os.environ["LC_DIR"]
RW = os.path.abspath(os.path.join(H, "..", "..", ".."))
_p = os.path.join(RW, "bounce", "render", "blender_render.py")
_s = open(_p).read()
_mark = "bsets.build_effects(data)\n"
assert _s.count(_mark) == 1
_s = _s.replace(_mark, _mark + "exec(compile(open(%r).read(), 'lc_apply', 'exec'))\n" % os.path.join(H, "apply.py"))
_g = "if GREY:\n    _grey_setup()\n"
assert _s.count(_g) == 1
_s = _s.replace(_g, _g + """    for _m in bpy.data.materials:
        if _m.get("plain"):
            _m.diffuse_color = tuple(_m["plain"])
        elif "sky" in _m.name.lower():
            _m.diffuse_color = (0.42, 0.62, 0.84, 1.0)
    scene.world.color = (0.42, 0.62, 0.84)
""")
exec(compile(_s, _p, "exec"), {"__name__": "__main__", "__file__": _p})
