"""Proof pictures of a friend's mouth, two builds (before, after), in colour and clothed, EEVEE.

    blender -b --python tools/jaw2_render.py -- <before dir> <after dir> <name> <out dir> [px] [parts]

Every picture shows before on the left and after on the right. Writes into <out dir>:
    head_<state>_<view>.png   large head pictures (state: shut half open o laugh; view: front tq side)
    phone_<state>_<view>.png  the whole friend at 180 x 320 each
    strip_<00..11>.png        the mouth opening and closing, from the side
    lip_<state>.png           the muzzle from the side, very large
(lip and strip are closer than a head is wide: they come as two pictures, ..._b.png and ..._a.png)
parts: any of head,lip,phone,strip (each picture takes about 15 s: keep one run under 10 minutes).
tools/jaw2_sheet.py puts them on sheets.
"""
import json
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
dirs, name, out = a[:2], a[2], a[3]
PX = int(a[4]) if len(a) > 4 else 512
SPAN = 3.5
PARTS = (a[5] if len(a) > 5 else "head,lip,phone,strip").split(",")
os.makedirs(out, exist_ok=True)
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
zhead = 0.5 * (bx[0][2] + bx[1][2])
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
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
sc.render.image_settings.file_format = "PNG"
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
E = kids3d.EXPR
# lids, brows, then close, wide, smile, sad, o
SHUT = E["neutral"]
OPEN = (60, -40, 0, 0.04, -4, 0.0, 0.35, 0.8, 0.0, 0.0)
FACES = dict(shut=SHUT, half=(60, -52, 0, 0.02, 0, 0.5, 0.0, 0.6, 0.0, 0.0), open=OPEN, o=E["surprise"],
             laugh=E["joy_open"])
VIEWS = (("front", 0), ("tq", 38), ("side", 90))


def shot(path, az, scale, z, rx, ry, dx=0.0):
    """Both builds in one picture: before on the left half, after on the right."""
    for i in (0, 1):
        rigs[i]["root"].rotation_euler = (0, 0, math.radians(az))
    if scale < 3.3:                                  # closer than a head is wide: one picture for each build
        rigs[1]["root"].location = (-12.0, 0, 0)
        for i, t in enumerate("ba"):
            cam_d.ortho_scale = scale
            cam.location = (-12.0 * i + dx, 40, z)
            sc.render.resolution_x, sc.render.resolution_y = rx, ry
            sc.render.filepath = os.path.join(out, path.replace(".png", "_%s.png" % t))
            bpy.ops.render.render(write_still=True)
        return
    rigs[1]["root"].location = (-scale, 0, 0)        # each half shows `scale` studs, one build in each
    cam_d.ortho_scale = 2 * scale
    cam.location = (-0.5 * scale + dx, 40, z)
    sc.render.resolution_x, sc.render.resolution_y = 2 * rx, ry
    sc.render.filepath = os.path.join(out, path)
    bpy.ops.render.render(write_still=True)


def faces(v):
    for r in rigs:
        r["face_ctl"].apply_values(v)


if "head" in PARTS:
    for st, v in FACES.items():
        faces(v)
        for vn, az in VIEWS:
            shot("head_%s_%s.png" % (st, vn), az, 3.5, zhead - 0.1, PX, PX)
if "lip" in PARTS:
    for st, v in FACES.items():
        faces(v)
        shot("lip_%s.png" % st, 90, 1.5, zhead - 0.75, PX, PX, dx=-1.0)
if "phone" in PARTS:
    for st in ("shut", "half", "open", "o", "laugh"):
        faces(FACES[st])
        for vn, az in VIEWS:
            shot("phone_%s_%s.png" % (st, vn), az, 3.375, 2.9, 180, 320)
if "strip" in PARTS:
    n = 12
    for f in range(n):                                # shut -> open -> shut, eased
        t = 0.5 - 0.5 * math.cos(2 * math.pi * f / n)
        faces(tuple(a_ + (b_ - a_) * t for a_, b_ in zip(SHUT, OPEN)))
        shot("strip_%02d.png" % f, 90, 2.2, zhead - 0.55, PX // 2, PX // 2, dx=-0.7)
print("[jaw2] done", out, PARTS)
