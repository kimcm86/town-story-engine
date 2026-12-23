"""Plain grey line-up of built friends (Blender, Workbench): same camera, same scale, closed smile.

    blender -b --python tools/body_types_render.py -- <dir with <name>/character.blend> <out prefix> name [name ...]

Writes <out prefix>_front.png, _tq.png, _side.png (100 px per stud, 4.6 studs per friend, 6.8 studs high).
Friends are loaded by blender/kids3d.py (so the joints come from each avatar.json). Everything is one grey except the eyes (their own picture), brows and the smile line (dark).
"""
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
src, out, names = a[0], a[1], a[2:]
SP, HT, PPU = 4.6, 6.8, 100
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender"))
import json  # noqa: E402

import kids3d  # noqa: E402  (the engine's own loader: joints from each friend's avatar.json, faces by FaceCtl)

holders = []
for i, n in enumerate(names):
    rig = kids3d.load(os.path.join(src, n), n, json.load(open(os.path.join(src, n, "avatar.json"))))
    rig["face_ctl"].show("proud")                 # the closed smile
    rig["root"].location = (-i * SP, 0, 0)
    holders.append(rig["root"])
for m in bpy.data.materials:
    nm = m.name.lower()
    if "eye" in nm:
        continue
    m.use_nodes = False
    m.diffuse_color = (0.05, 0.05, 0.05, 1) if ("brow" in nm or "mouthline" in nm) else (0.58, 0.58, 0.58, 1)
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = max(SP * len(names), HT)
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (-(len(names) - 1) * SP / 2, 40, HT / 2 - 0.2)
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = int(SP * len(names) * PPU), int(HT * PPU)
sc.render.resolution_percentage = 100
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"
sh.color_type = "TEXTURE"
sh.show_shadows = False
sh.show_cavity = True
sh.cavity_type = "BOTH"
sh.show_object_outline = False
sh.show_specular_highlight = False
sc.display.render_aa = "8"
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = False
w.color = (0.93, 0.93, 0.93)
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
for vn, az in (("front", 0), ("tq", 38), ("side", 90)):
    for h in holders:
        h.rotation_euler = (0, 0, math.radians(az))
    sc.render.filepath = "%s_%s.png" % (out, vn)
    bpy.ops.render.render(write_still=True)
    print("[grey] saved", sc.render.filepath)
