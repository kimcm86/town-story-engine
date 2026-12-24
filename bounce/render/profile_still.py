"""Channel picture: the friends' heads arranged freely in front of the camera, on a clear background.

    blender -b --python bounce/render/profile_still.py -- <bake.json> <out.png> <layout.json> [--res 800x800]

The scene is built by blender_render.py (toon3d look, lights of the set); then every friend is placed by the layout
    {"cam": {"z": 4.5, "width": 9.0}, "who": {"nubi": {"x": 0, "z": 3.6, "y": 0.8, "roll": 0, "s": 1.0, "turn": 0,
                                                        "tilt": 0, "nod": 0}, ...}}
x, z = where the middle of the head lies in the picture plane (x to the right as seen), y = toward the camera,
roll = leaning in the picture plane (degrees, + to the right as seen), s = size, turn / tilt / nod = the head joint.
The set is hidden and the film is transparent: the background is painted afterwards (tools/profile5_sheet.py)."""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[sys.argv.index("--") + 1:]
BAKE, OUT, LAY = A[0], A[1], json.load(open(A[2]))
RES = A[A.index("--res") + 1] if "--res" in A else "800x800"
src = open(os.path.join(HERE, "blender_render.py"), encoding="utf8").read()
cut = src.index('\nPICK = opt("--pick"')
os.environ["KIDS_FOOT_SHADOW"] = "0"
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [BAKE, os.path.dirname(os.path.abspath(OUT)) + "/_p", "--res", RES,
                                                  "--samples", A[A.index("--samples") + 1] if "--samples" in A else "16",
                                                  "--blur", "0", "--dof", "-1"]
G = {"__name__": "__main__", "__file__": os.path.join(HERE, "blender_render.py")}
exec(compile(src[:cut], G["__file__"], "exec"), G)
scene, cam, rigs = G["scene"], G["cam"], G["rigs"]
scene.frame_set(1)
keep = set()
for name, rig in rigs.items():
    for ob in rig["collection"].objects:
        keep.add(ob.name)
for ob in bpy.data.objects:                       # the set goes; its lights stay
    if ob.type not in ("LIGHT", "CAMERA") and ob.name not in keep and ob.type != "EMPTY":
        ob.hide_render = True
for name, rig in rigs.items():
    L = LAY["who"].get(name)
    root = rig["root"]
    root.animation_data_clear()
    if L is None:
        for ob in rig["collection"].objects:
            ob.hide_render = True
        continue
    bx = rig["data"]["boxes"]["Head"]
    hh = L.get("h", 0.5 * (bx[0][2] + bx[1][2])) * L.get("s", 1.0)
    r = math.radians(L.get("roll", 0))
    # the camera looks along -y: picture right = world -x
    root.rotation_euler = (0, -r, 0)
    root.scale = (L.get("s", 1.0),) * 3
    root.location = (-L["x"] + hh * math.sin(r), L.get("y", 0.0), L["z"] - hh * math.cos(r))
    j = rig["joints"]["Head"]
    j.animation_data_clear()
    e = list(j.rotation_euler)
    j.rotation_mode = "XYZ"
    j.rotation_euler = (math.radians(L.get("nod", 0)), math.radians(L.get("tilt", 0)), math.radians(L.get("turn", 0)))
cam.animation_data_clear()
cam.data.animation_data_clear()
c = LAY["cam"]
D = 40.0
cam.location = (c.get("x", 0.0), D, c["z"])
cam.rotation_mode = "XYZ"
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
cam.data.shift_x = cam.data.shift_y = 0.0
cam.data.sensor_fit = "HORIZONTAL"
cam.data.angle = 2 * math.atan(0.5 * c["width"] / D)
cam.data.dof.use_dof = False
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
if "--nocomp" in A:
    scene.render.use_compositing = False
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("PROFILE saved", OUT)
