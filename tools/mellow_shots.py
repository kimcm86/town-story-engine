"""One friend in many poses and faces, one picture per shot (EEVEE colours, or ENGINE=wb for the fast plain one).

    SHOTS="label|pose|az|face|zoom;..." PPU=260 [ENGINE=wb] [HIDE=jumper] blender -b --python tools/mellow_shots.py -- <out prefix> <dir> <name>

pose: stand, arms<deg> (out to the sides), raise<deg> (forward and up), sit, run, and head moves joined with "+":
      turn<deg> (to the friend's left; negative = right), nod<deg> (down; negative = up), tilt<deg>
      e.g. "stand+turn40", "arms90+nod20", "run+turn-40"; soft ears: earout<deg> (out from the head; negative = in),
      earfb<deg> (to the front; negative = back)
az:   camera turn (0 front, 38 three-quarter, 90 side, 180 back);  face: a name from blender/kids3d.py EXPR, or "blink"
zoom: empty = the whole friend (4.8 x 7.4 studs) or "cx,cz,h" = a window h studs high centred there (close-ups)
The poses turn the six plain joints only (as tools/body_types_render.py): for looking at seams, not for acting.
"""
import json
import math
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
out, src, name = a[0], a[1], a[2]
PPU, WD, HT = int(os.environ.get("PPU", 260)), 4.8, 7.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender"))
import kids3d  # noqa: E402

data = json.load(open(os.path.join(src, "avatar.json")))
if "ear" in os.environ.get("SHOTS", ""):           # soft ears: the bones kids_joints adds (earout / earfb below)
    kids3d.JOINTS = True
rig = kids3d.load(src, name, data)
z0 = rig["joints"]["Torso"].location.z
for ob in bpy.data.objects:                        # HIDE=jumper: look at the skin under the clothes
    if os.environ.get("HIDE") and ob.name.split("_")[-1] in os.environ["HIDE"].split(","):
        ob.hide_render = True
        ob.scale = (0, 0, 0)                       # (the engine shows the mouth's cover again by itself)
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.camera = cam
WB = os.environ.get("ENGINE") == "wb"
w = bpy.data.worlds.new("w")
sc.world = w
if WB:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "VERTEX", False, True
    sh.cavity_type, sh.show_object_outline, sh.show_specular_highlight = "BOTH", False, False
    sc.display.render_aa = "8"
    w.use_nodes = False
    w.color = (0.93, 0.93, 0.93)
else:
    sun_d = bpy.data.lights.new("sun", "SUN")
    sun_d.energy = 2.6
    sun_d.color = (1.0, 0.93, 0.82)
    sun = bpy.data.objects.new("sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(-62), 0, math.radians(200))
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.95, 0.93, 0.9, 1)
    bg.inputs[1].default_value = 0.9
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 24
    except Exception:
        pass
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
R = math.radians


def pose(kind):
    j, piv, bx = rig["joints"], data["pivots"], data["boxes"]
    for pn in j:
        j[pn].rotation_euler = (0, 0, 0)
    j["Torso"].location.z = z0
    hx = hy = hz = 0.0
    for k in kind.split("+"):
        if k.startswith("arms"):
            for pn in ("Left Arm", "Right Arm"):
                j[pn].rotation_euler = (0, R(-int(k[4:]) if piv[pn][0] > 0 else int(k[4:])), 0)
        elif k.startswith("raise"):
            for pn in ("Left Arm", "Right Arm"):
                j[pn].rotation_euler = (R(int(k[5:])), 0, 0)
        elif k == "sit":
            for pn in ("Left Leg", "Right Leg"):
                sx = 1 if piv[pn][0] > 0 else -1
                j[pn].rotation_euler = (R(86), 0, R(-8 * sx))
            half = 0.5 * min(bx["Left Leg"][1][0] - bx["Left Leg"][0][0], bx["Left Leg"][1][1] - bx["Left Leg"][0][1])
            j["Torso"].location.z = z0 - (piv["Left Leg"][2] - 0.8 * half)
            for pn in ("Left Arm", "Right Arm"):
                j[pn].rotation_euler = (R(25), 0, 0)
        elif k == "run":                           # a stride: the body leans, opposite arm and leg forward
            j["Torso"].rotation_euler = (R(-10), 0, 0)
            j["Left Leg"].rotation_euler, j["Right Leg"].rotation_euler = (R(48), 0, 0), (R(-34), 0, 0)
            j["Left Arm"].rotation_euler, j["Right Arm"].rotation_euler = (R(-50), 0, 0), (R(62), 0, 0)
            hx += 8
        elif k.startswith("turn"):
            hz += float(k[4:])
        elif k.startswith("nod"):
            hx -= float(k[3:])
        elif k.startswith("tilt"):
            hy += float(k[4:])
    j["Head"].rotation_euler = (R(hx), R(hy), R(hz))
    eo = sum(float(k[6:]) for k in kind.split("+") if k.startswith("earout"))      # earout26: both ears out from the
    ef = sum(float(k[5:]) for k in kind.split("+") if k.startswith("earfb"))       # head; earfb30: to the front (- back)
    for fl in rig.get("flop") or []:
        if "Ear" in fl["name"]:
            from mathutils import Quaternion
            sx = 1 if fl["root"].x > 0 else -1
            fl["joint"].rotation_quaternion = Quaternion((1, 0, 0), R(ef)) @ Quaternion((0, 1, 0), R(-sx * eo))


for s in os.environ["SHOTS"].split(";"):
    f = (s.split("|") + ["", "", "", ""])[:5]
    label, kind, az, face, zoom = f[0], f[1] or "stand", float(f[2] or 0), f[3] or "neutral", f[4]
    pose(kind)
    rig["face_ctl"].show(face)
    if face == "blink":                            # the middle of a blink on the resting face
        rig["face_ctl"].apply_values((-8, -5) + tuple(kids3d.EXPR["neutral"][2:]))
    rig["root"].rotation_euler = (0, 0, R(az))
    if zoom:
        cx, cz, h = (float(v) for v in zoom.split(","))
        wd = h
    else:
        cx, cz, h, wd = 0.0, HT / 2 - 0.3, HT, WD
    sc.render.resolution_x, sc.render.resolution_y = int(wd * PPU * HT / h), int(HT * PPU)
    cam_d.ortho_scale = max(wd, h)
    cam.location = (-cx, 40, cz)
    if os.environ.get("PROBE"):                    # PROBE=x,z,half: what lies there, seen from the front (ray casts)
        from mathutils import Vector
        px_, pz_, pr_ = (float(v) for v in os.environ["PROBE"].split(","))
        dg_ = bpy.context.evaluated_depsgraph_get()
        dg_.update()
        seen_ = {}
        n_ = 400
        for ix in range(n_):
            for iz in range(n_):
                x_, z_ = px_ - pr_ + 2 * pr_ * ix / n_, pz_ - pr_ + 2 * pr_ * iz / n_
                ok_, loc_, nor_, idx_, ob_, _m = sc.ray_cast(dg_, Vector((x_, 30.0, z_)), Vector((0, -1, 0)))
                if ok_ and (nor_.y < 0.35 or ob_.name.split("_")[-1] not in ("body", "mouthcap")):
                    k_ = (ob_.name, idx_)
                    if k_ not in seen_:
                        seen_[k_] = (round(x_, 4), round(loc_.y, 4), round(z_, 4), tuple(round(c, 2) for c in nor_))
        print("[probe]", len(seen_), "odd faces")
        for k_, v_ in list(seen_.items())[:40]:
            print("[probe]", k_, v_)
    sc.render.filepath = "%s_%s.png" % (out, label)
    bpy.ops.render.render(write_still=True)
    print("[shots] saved", sc.render.filepath, flush=True)
