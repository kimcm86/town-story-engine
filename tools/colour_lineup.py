"""Coloured line-up of built friends as they are (EEVEE): front, three-quarter, side.

    blender -b --python tools/colour_lineup.py -- <out prefix> <face> <dir>:<name> [<dir>:<name> ...]

Writes <out prefix>_<face>_front.png, _tq.png, _side.png, _back.png: 4.6 studs per friend, 6.2 studs high, 110 px per stud.
"""
import json
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
out, face, items = a[0], a[1], [x.rsplit(":", 1) for x in a[2:]]
SP, HT, PPU = float(os.environ.get("COL_SP", 4.6)), float(os.environ.get("COL_HT", 6.2)), int(os.environ.get("COL_PPU", 110))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender"))
import kids3d  # noqa: E402

rigs = []
for i, (d, n) in enumerate(items):
    rig = kids3d.load(d, n, json.load(open(os.path.join(d, "avatar.json"))))
    rig["face_ctl"].show(face)
    rig["root"].location = (-i * SP, 0, 0)
    rigs.append(rig)
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = max(SP * len(items), HT)
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (-(len(items) - 1) * SP / 2, 40, HT / 2 - 0.3)
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.camera = cam
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 2.6
sun_d.color = (1.0, 0.93, 0.82)                 # a warm key light, as in the show's looks
sun = bpy.data.objects.new("sun", sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(-62), 0, math.radians(200))
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.95, 0.93, 0.9, 1)
bg.inputs[1].default_value = 0.9
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 24
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = int(SP * len(items) * PPU), int(HT * PPU)
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
for vn, az in (("front", 0), ("tq", 38), ("side", 90), ("back", 180)):
    for rig in rigs:
        rig["root"].rotation_euler = (0, 0, math.radians(az))
    sc.render.filepath = "%s_%s_%s.png" % (out, face, vn)
    bpy.ops.render.render(write_still=True)
    print("[colour] saved", sc.render.filepath)
