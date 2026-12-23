"""Coloured close-ups of one friend's mouth, two builds side by side (left = before, right = after), EEVEE.

    blender -b --python tools/jaw_render.py -- <before dir> <after dir> <name> <out prefix>

Writes <out prefix>_<state>_<view>.png for state in shut, half, open and view in front, tq, side.
Each picture is 2 x 640 px wide; the same faces are set on both through the engine's FaceCtl.
"""
import json
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
dirs, name, out = a[:2], a[2], a[3]
PX, SPAN = 640, 4.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender"))
import kids3d  # noqa: E402

rigs = []
for i, d in enumerate(dirs):
    data = json.load(open(os.path.join(d, "avatar.json")))
    rig = kids3d.load(d, "%s%d" % (name, i), data)
    rig["root"].location = (-i * SPAN, 0, 0)
    rigs.append(rig)
bx = rigs[0]["data"]["boxes"]["Head"]
zmid = 0.5 * (bx[0][2] + bx[1][2])
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = 2 * SPAN
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (-SPAN / 2, 40, zmid)
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.camera = cam
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 2.6
sun = bpy.data.objects.new("sun", sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(-62), 0, math.radians(200))
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.9, 0.92, 0.95, 1)
bg.inputs[1].default_value = 0.9
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 24
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2 * PX, PX, 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
# lids, brows, then close, wide, smile, sad, o
FACES = dict(shut=(60, -58, 0, 0.0, 0, 1.0, 0.0, 0.75, 0.0, 0.0),
             half=(60, -52, 0, 0.02, 0, 0.5, 0.0, 0.6, 0.0, 0.0),
             open=(60, -40, 0, 0.04, -4, 0.0, 0.35, 0.8, 0.0, 0.0))
for st, v in FACES.items():
    for rig in rigs:
        rig["face_ctl"].apply_values(v)
    for vn, az in (("front", 0), ("tq", 38), ("side", 90)):
        for rig in rigs:
            rig["root"].rotation_euler = (0, 0, math.radians(az))
        sc.render.filepath = "%s_%s_%s.png" % (out, st, vn)
        bpy.ops.render.render(write_still=True)
        print("[jaw] saved", sc.render.filepath)
