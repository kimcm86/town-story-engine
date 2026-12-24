"""Plain grey line-up of built friends (Blender, Workbench): same camera, same scale, closed smile.

    blender -b --python tools/body_types_render.py -- <dir with <name>/character.blend> <out prefix> name [name ...]

Writes one strip per row: <out prefix>_front.png, _tq.png, _side.png, _back.png (standing), _arms.png (front, arms
out at 90 degrees), _sittq.png, _sitside.png (sitting on the ground, legs forward). 80 px per stud, 5.6 studs per
friend, 6.8 studs high: the whole snout, the gills and the raised arms stay in frame.
The poses turn the six plain joints only (no elbows, no knees): rough, for looking at the shapes.
Friends are loaded by blender/kids3d.py (so the joints come from each avatar.json). Everything is one grey except
the eyes (their own picture), brows and the smile line (dark).
"""
import json
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
src, out, names = a[0], a[1], a[2:]
SP, HT, PPU = float(os.environ.get("GREY_SP", 5.6)), float(os.environ.get("GREY_HT", 6.8)), int(os.environ.get("GREY_PPU", 80))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender"))
import kids3d  # noqa: E402  (the engine's own loader: joints from each friend's avatar.json, faces by FaceCtl)

rigs = []
for i, n in enumerate(names):
    data = json.load(open(os.path.join(src, n, "avatar.json")))
    rig = kids3d.load(os.path.join(src, n), n, data)
    rig["face_ctl"].show(os.environ.get("GREY_FACE", "proud"))     # the closed smile
    rig["root"].location = (-i * SP, 0, 0)
    rig["z0"] = rig["joints"]["Torso"].location.z
    rigs.append(rig)
COLOUR = bool(os.environ.get("GREY_COLOUR"))      # GREY_COLOUR=1: the built colours instead of grey (clothes checks)
for m in bpy.data.materials:
    nm = m.name.lower()
    if "eye" in nm or COLOUR:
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
sh.color_type = "VERTEX" if COLOUR else "TEXTURE"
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


if os.environ.get("GREY_SKIRT"):       # as blender/kids_joints.py KIDS_SKIRT_LEGS: this share of the built 0.95 hem follow stays
    keep_ = max(0.0, min(1.0, float(os.environ["GREY_SKIRT"]) / 0.95))
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name.split(".")[0] != "dress" or "Torso" not in ob.vertex_groups:
            continue
        legs_ = [ob.vertex_groups[n].index for n in ("Left Leg", "Right Leg") if n in ob.vertex_groups]
        for v in ob.data.vertices:
            for g in v.groups:
                if g.group in legs_ and g.weight > 1e-4:
                    mv = g.weight * (1 - keep_)
                    ob.vertex_groups[g.group].add([v.index], g.weight - mv, "REPLACE")
                    ob.vertex_groups["Torso"].add([v.index], mv, "ADD")


def pose(rig, kind):
    j, piv, bx = rig["joints"], rig["data"]["pivots"], rig["data"]["boxes"]
    for pn in ("Left Arm", "Right Arm", "Left Leg", "Right Leg"):
        j[pn].rotation_euler = (0, 0, 0)
    j["Torso"].location.z = rig["z0"]
    if kind == "raise":                           # both arms forward and up, near the limit
        for pn in ("Left Arm", "Right Arm"):
            j[pn].rotation_euler = (math.radians(150), 0, 0)
    if kind.startswith("arms"):
        deg = 80 if kind == "arms" else int(kind[4:])
        for pn in ("Left Arm", "Right Arm"):
            j[pn].rotation_euler = (0, math.radians(-deg if piv[pn][0] > 0 else deg), 0)
    if "Head" in j:
        j["Head"].rotation_euler = (math.radians({"lookup": 25, "lookdown": -25}.get(kind, 0)), 0, 0)
    if kind.startswith("run"):                    # the film's run seen from the torso: lean 20 + swing 42 -> thighs +62 / -22
        f_, b_ = (62, -22) if kind == "run" else (76, -30)        # "runx": a wider stride, for margin
        j["Left Leg"].rotation_euler = (math.radians(f_), 0, 0)
        j["Right Leg"].rotation_euler = (math.radians(b_), 0, 0)
    if kind == "sit":
        for pn in ("Left Leg", "Right Leg"):
            sx = 1 if piv[pn][0] > 0 else -1
            j[pn].rotation_euler = (math.radians(86), 0, math.radians(-8 * sx))
        half = 0.5 * min(bx["Left Leg"][1][0] - bx["Left Leg"][0][0], bx["Left Leg"][1][1] - bx["Left Leg"][0][1])
        j["Torso"].location.z = rig["z0"] - (piv["Left Leg"][2] - 0.8 * half)
        for pn in ("Left Arm", "Right Arm"):
            j[pn].rotation_euler = (math.radians(25), 0, 0)


ROWS = (("front", "stand", 0), ("tq", "stand", 38), ("side", "stand", 90), ("back", "stand", 180),
        ("arms45", "arms45", 0), ("arms60", "arms60", 0), ("arms", "arms", 0), ("raise", "raise", 0), ("raisetq", "raise", 38),
        ("arms90", "arms90", 0), ("arms110", "arms110", 0), ("sitfront", "sit", 0),
        ("runfront", "run", 0), ("runtq", "run", 38), ("runside", "run", 90), ("runxfront", "runx", 0), ("runxtq", "runx", 38),
        ("runxside", "runx", 90), ("sittq", "sit", 38), ("sitside", "sit", 90),
        ("arms120", "arms120", 0), ("arms120tq", "arms120", 38), ("upside", "lookup", 90), ("uptq", "lookup", 38),
        ("downside", "lookdown", 90), ("downtq", "lookdown", 38))
ONLY = os.environ.get("GREY_ROWS", "").split(",") if os.environ.get("GREY_ROWS") else None    # e.g. GREY_ROWS=arms60,raise
for vn, kind, az in ROWS:
    if ONLY and vn not in ONLY:
        continue
    for rig in rigs:
        pose(rig, kind)
        rig["root"].rotation_euler = (0, 0, math.radians(az))
    sc.render.filepath = "%s_%s.png" % (out, vn)
    bpy.ops.render.render(write_still=True)
    print("[grey] saved", sc.render.filepath)
