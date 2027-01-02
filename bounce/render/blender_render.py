"""Blender side of the bounce engine: renders a baked scene (JSON from core/anim.py Scene.bake) to PNG frames.

    blender -b --python bounce/render/blender_render.py -- <bake.json> <outdir> [--res 540x960] [--samples 16]
            [--frames a-b] [--blur 0.5] [--dof 0] [--quality auto|preview|final] [--look day|night|interior]

Uses the project's R6 avatars (assets/avatars/<name>, real Roblox meshes) through blender/rbx_import.py.
EEVEE, Standard view transform, Roblox "Future"-like look (render/sets.py LOOKS): sun with a 2 deg penumbra,
blue-violet ambient, compositor bloom + saturation/contrast grade, distance haze, auto depth of field.

--dof   0 (default) = automatic from the look: background blur by shot size (framed height at the camera
          target): wides sharp, mediums ~3 px, close-ups ~6 px by day; night 5/8.5/11 px (at 540 wide).
        >0 = fixed physical f-stop (old behaviour), <0 = off.
--quality  preview (fast, ~0.2 s/frame at 540x960) | final (more shadow rays, raytraced GI, AO). auto = final
          when the width is >= 1080 or --samples >= 32.
--look  override the set's look. bake.json may also carry "look": "<name>" or {key: value} overrides.
--grey  workbench | eevee: the fast grey video for judging motion (make_video.py grey): flat colours, no textures,
          no look extras, no compositor, no blur, a contact shadow under every foot. workbench is the quick one.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, HERE)
import rbx_import  # noqa: E402
import sets as bsets  # noqa: E402  (bounce/render/sets.py)

argv = sys.argv[sys.argv.index("--") + 1:]
bake_path, outdir = os.path.abspath(argv[0]), os.path.abspath(argv[1])


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


RES = [int(v) for v in opt("--res", "540x960").split("x")]
SAMPLES = int(opt("--samples", 16))
BLUR = float(opt("--blur", 0.5))
DOF = float(opt("--dof", 0))          # 0 = auto from the look, >0 fixed f-stop, <0 off
FR = opt("--frames", None)
QUALITY = opt("--quality", "auto")
if QUALITY == "auto":
    QUALITY = "final" if (RES[0] >= 1080 or SAMPLES >= 32) else "preview"
FACES = os.path.join(ROOT, "assets", "generated", "faces")

data = json.load(open(bake_path))
frames = data["frames"]
# per-joint euler order (limbs "XZY" = Roblox CFrame.Angles(raise, twist, swing)); old bakes: all "XYZ"
JOINT_ORDER = data.get("joint_order", {})
SET_NAME = data.get("set", "baseplate")
GREY = opt("--grey", None)             # fast grey video: the set's plain look (no air, no foreground plants)
LOOK = bsets.look_for(SET_NAME, opt("--look", None) or (None if GREY else data.get("look")))
if data.get("sun_az") is not None:     # plan beat "sun_az": this shot looks against the sun, so the sun moves round
    LOOK = dict(LOOK, sun=dict(LOOK["sun"], az=float(data["sun_az"])))
if GREY:
    BLUR, DOF = 0.0, -1.0
    LOOK = dict(LOOK)
    for _k in ("air", "fg_plants", "cam_rim", "cam_fill", "sun_glow", "dof", "bloom"):
        LOOK.pop(_k, None)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.fps = data["fps"]
scene.frame_start, scene.frame_end = 1, len(frames)
if FR:
    FR, _step = (FR.split(":") + ["1"])[:2]      # "a-b" or "a-b:3" (every 3rd frame, for quick staging tests)
    a, b = FR.split("-")
    scene.frame_start, scene.frame_end = int(a), int(b)
    scene.frame_step = max(1, int(_step))
ee = scene.eevee
ee.taa_render_samples = SAMPLES
final = QUALITY == "final"
for attr, val in (("use_shadows", True), ("use_raytracing", final), ("shadow_ray_count", 3 if final else 1),
                  ("shadow_step_count", 12 if final else 6), ("use_fast_gi", True),
                  ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0 if final else 0.5),
                  ("bokeh_max_size", 60.0), ("gi_diffuse_bounces", 2)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.render.use_motion_blur = BLUR > 0
if BLUR > 0:
    scene.render.motion_blur_shutter = BLUR
    try:
        ee.motion_blur_steps = 2
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
try:
    bpy.context.preferences.system.anisotropic_filter = "FILTER_16"   # keeps the stud grid crisp to the horizon
except Exception:
    pass
scene.render.film_transparent = False

# ------------------------------------------------------------------ camera (first: billboards track it)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.clip_start = 0.1
cam.data.clip_end = 5000
cam.rotation_mode = "QUATERNION"

# ------------------------------------------------------------------ set
SET = bsets.build(SET_NAME, scene, LOOK)
for p in data.get("props", []):
    bsets.prop(p, data["fps"])
bsets.finish(LOOK)

# ------------------------------------------------------------------ actors
SIZES = {n_: float(v_) for n_, v_ in (data.get("sizes") or {}).items()}
# elbows / knees / ankles and soft ears and tails (blender/kids_joints.py): only for a bake that bends them
# (smooth motion kit), so every other bake loads and renders the six rigid bones exactly as before.
# KIDS_JOINTS=1 forces them on (test: a rest pose must match the picture without them), =0 forces them off.
BENDY = any("bend" in st_ for fr_ in frames for st_ in fr_["actors"].values())
if os.environ.get("KIDS_JOINTS"):
    BENDY = os.environ["KIDS_JOINTS"] != "0"
if BENDY:
    import kids3d as _kids3d
    _kids3d.JOINTS = "noflop" if os.environ.get("KIDS_FLOP") == "0" else True
if data.get("skirt_legs") is not None and "KIDS_SKIRT_LEGS" not in os.environ:    # plan "skirt_legs" (kids_joints.add)
    os.environ["KIDS_SKIRT_LEGS"] = str(data["skirt_legs"])
if data.get("soft_tuft"):                                                            # film 5: Pipo's head feather swings a little (kids_joints.TUFTS)
    os.environ.setdefault("KIDS_TUFT", "1")
if data.get("cloud5"):
    os.environ.setdefault("TOON_NOSHADOW", "cap,lid,rim,eye,brow")                   # film 5: the thin parts round the eyes throw no shadow on the face:
#                                                                                      it came out as faint dotted lines under the eyes (S15, S23)
if data.get("rim_low"):                                                              # film 6, Lolo seen near: the ring round the eyes a hair higher (render/toonlib.py _flat_rim)
    os.environ.setdefault("TOON_RIM_LOW", str(data["rim_low"]))
rigs = {}
for name, avatar in data["actors"].items():
    cdir = os.path.join(ROOT, "assets", "avatars_classic", avatar)      # real catalogue shirts/pants
    if LOOK.get("toon") and os.path.isdir(cdir + "_toon") and not os.environ.get("TOON_NO_VARIANT"):              # cartoon looks: a friend's own shape variant
        cdir += "_toon"
    adir = cdir if os.path.isdir(cdir) and not os.environ.get("PAINTED") else os.path.join(ROOT, "assets", "avatars", avatar)
    _alt = os.environ.get("KIDS_AVATARS")           # models that are not in assets/ yet (test bodies): looked in first
    if _alt and os.path.exists(os.path.join(_alt, avatar, "avatar.json")):
        adir = os.path.join(_alt, avatar)
    rig = rbx_import.import_avatar(adir, name)
    rig["root"].rotation_mode = "XYZ"
    s_ = rig["data"].get("render_scale", 1.0)       # opt-in: a smaller body (e.g. "grandma as a kid"); root is at the feet
    if name in SIZES:                               # plan "heights" (core/heights.py): scaled about the feet
        s_ = rig["data"]["render_scale"] = s_ * SIZES[name]
    if s_ != 1.0:
        rig["root"].scale = (s_, s_, s_)
    rigs[name] = rig
    for ob in rig["collection"].objects:
        if ob.type == "MESH":
            ob.visible_shadow = True

# KIDS_SLIM_SHADOW=pipo:0.05  a friend's own skin throws faint dotted lines on itself (above Pipo's upper lids, film 5 S15): instead of the skin
# an unseen copy, slimmer by so many studs, throws the shadow. 0.05 is clean; 0.10 dirties the beak. Off: nothing changes.
if data.get("slim_shadow"):
    os.environ.setdefault("KIDS_SLIM_SHADOW", data["slim_shadow"])
for part_ in [x for x in os.environ.get("KIDS_SLIM_SHADOW", "").split(",") if x]:
    who_, slim_ = part_.split(":")
    if who_ in rigs:
        skin_ = next(o for o in rigs[who_]["collection"].objects if o.name.split(".")[0].endswith("_body"))
        copy_ = skin_.copy()                                  # (the same mesh and shape keys: it follows the face)
        skin_.users_collection[0].objects.link(copy_)
        copy_.name = who_ + "_shadow"
        m_ = copy_.modifiers.new("slim", "DISPLACE")
        m_.strength, m_.mid_level = -float(slim_), 0.0
        copy_.visible_camera, skin_.visible_shadow = False, False

# hand props (phone / camera) on the right hand, shown in their windows; belly shell for heavy characters
HELD = {}
BELLY = {}


def _hand_item(kind, arm, who=None):
    import bmesh  # noqa
    def bx(name, size, loc, color, emit=0.0):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(bsets.emit_mat(name, color, emit) if emit else bsets.mat(name, color, 0.35))
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        return ob
    if kind not in ("phone", "camera"):           # prop library item, gripped per core/propinfo.py
        import proplib
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
        import propinfo
        loc, rot = propinfo.grip(kind, who)
        own = who in propinfo.PROPS.get(kind, {}).get("grip_by", {})      # measured on this very friend
        zmin = min(c[2] for c in arm.bound_box)          # fist end along the arm (-z); Roblox arms: -1.0
        if zmin > -0.9 and not own:                                  # short (kids) arms: keep the item at the fist
            loc = (loc[0], loc[1], zmin + (loc[2] + 1.0) * 0.55)
        print("[hand]", arm.name, kind, "zmin %.2f" % zmin, "loc", tuple(round(v, 2) for v in loc))
        root = proplib.build(kind, parent=arm)
        k_ = SIZES.get(who, 1.0)
        if k_ != 1.0:                                    # a bigger / smaller friend ("heights"): the item keeps
            if not own:
                loc = (loc[0] / k_, loc[1] / k_, zmin + (loc[2] - zmin) / k_)    # its own size, on the fist
            root.scale = (1.0 / k_,) * 3
        root.location = loc
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        return [root] + list(root.children_recursive)
    if kind == "phone":       # held at the hand, screen toward the face
        return [bx("phone", (0.55, 0.12, 0.95), (0, 0.18, -1.2), "#15161a"),
                bx("phone_screen", (0.45, 0.03, 0.8), (0, 0.11, -1.2), "#7dd3fc", 1.2),
                bx("phone_case", (0.58, 0.06, 0.98), (0, 0.26, -1.2), "#f472b6")]
    return [bx("camera_body", (1.0, 0.6, 0.65), (-0.3, 0.45, -1.15), "#2b2d33"),
            bx("camera_lens", (0.45, 0.45, 0.45), (-0.3, 0.9, -1.15), "#111111"),
            bx("camera_ring", (0.5, 0.06, 0.5), (-0.3, 1.12, -1.15), "#c0c4cc"),
            bx("camera_flash", (0.3, 0.1, 0.18), (-0.55, 0.78, -0.8), "#f8fafc", 0.6)]


for aname, items in (data.get("held") or {}).items():
    arm = rigs[aname]["parts"].get("Right Arm")
    if arm is None:
        continue
    for kind, t0, t1 in items:
        HELD.setdefault(aname, []).append((_hand_item(kind, arm, aname), t0, t1))

for aname, rig in rigs.items():
    if any("girth" in fr["actors"].get(aname, {}) for fr in frames[:: max(1, len(frames) // 40)] + frames[-1:]):
        tor = rig["parts"]["Torso"]
        shell = bpy.data.objects.new(tor.name + "_belly", tor.data)      # same mesh + shirt texture, widened
        scene.collection.objects.link(shell)
        shell.parent = rig["joints"]["Torso"]
        shell.location = tor.location
        shell.rotation_euler = tor.rotation_euler
        shell.hide_render = True
        BELLY[aname] = shell
        rig["collection"].objects.link(shell) if shell.name not in rig["collection"].objects else None

# cooties bug kit (baked "bug" 0..3): green spots climb the body (0-1), antennae pop out (2), wings flap (3)
BUGS = {}


def _bug_kit(aname, rig):
    import bmesh
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 7919)
    spot_m = bsets.mat("cootie_spot", "#5fd13f", 0.45)
    dark_m = bsets.mat("cootie_spot_dk", "#3c9a2a", 0.5)
    me = bpy.data.meshes.new("cootie_spot")                         # one shared flattened-sphere mesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(spot_m)
    spots = []
    plan = [("Left Arm", 0.00, 0.40, 8), ("Torso", 0.25, 0.70, 10), ("Right Arm", 0.40, 0.80, 7),
            ("Left Leg", 0.50, 0.85, 5), ("Right Leg", 0.55, 0.90, 5), ("Head", 0.70, 1.00, 6)]
    for part, u0, u1, n in plan:
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        for k in range(n):
            fz = (k + rng.uniform(0.1, 0.9)) / n                    # bottom -> top, so they "climb"
            if part == "Head":
                fz = 0.25 + 0.5 * fz
            z = lo.z + (hi.z - lo.z) * (0.06 + 0.88 * fz)
            face = rng.choice(("front", "front", "left", "right", "back")) if part != "Head" else rng.choice(("left", "right", "back", "front_side"))
            fx, fy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
            x = lo.x + (hi.x - lo.x) * fx
            y = lo.y + (hi.y - lo.y) * fy
            r = rng.uniform(0.11, 0.2) * (0.8 if part == "Head" else 1.0)
            sc = [r, r, r]
            if face in ("front", "front_side"):
                y, sc[1] = hi.y + 0.01, r * 0.3
                if face == "front_side":
                    x = lo.x + (hi.x - lo.x) * rng.choice((0.12, 0.88))
            elif face == "back":
                y, sc[1] = lo.y - 0.01, r * 0.3
            elif face == "left":
                x, sc[0] = lo.x - 0.01, r * 0.3
            else:
                x, sc[0] = hi.x + 0.01, r * 0.3
            s = bpy.data.objects.new("%s_spot" % aname, me)
            s.data = me
            scene.collection.objects.link(s)
            s.parent = ob
            s.location = (x, y, z)
            s.scale = sc
            if rng.random() < 0.3:                                  # a few darker spots (per-object material)
                s.material_slots[0].link = "OBJECT"
                s.material_slots[0].material = dark_m
            s.hide_render = True
            spots.append((s, u0 + (u1 - u0) * fz))
    head = rig["parts"].get("Head")
    ant = []
    if head is not None:
        bb = [_V(c) for c in head.bound_box]
        top = max(c.z for c in bb)
        cy = (min(c.y for c in bb) + max(c.y for c in bb)) / 2
        stem_m, tip_m = bsets.mat("cootie_ant", "#1f2937", 0.5), bsets.mat("cootie_tip", "#5fd13f", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_antpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = head
            piv.location = (sx * 0.35, cy + 0.1, top - 0.15)
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 22), 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.5, location=(0, 0, 0.75))
            st = bpy.context.active_object
            st.data.materials.append(stem_m)
            st.parent = piv
            st.location = (0, 0, 0.75)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.2, location=(0, 0, 1.55))
            tp = bpy.context.active_object
            tp.data.materials.append(tip_m)
            tp.parent = piv
            tp.location = (0, 0, 1.55)
            for o in (st, tp):
                o.hide_render = True
            ant.append((piv, [st, tp]))
    tor = rig["parts"].get("Torso")
    wings = []
    if tor is not None:
        bb = [_V(c) for c in tor.bound_box]
        back = min(c.y for c in bb)
        ztop = max(c.z for c in bb)
        wing_m = bsets.emit_mat("cootie_wing", "#d9f7ff", 0.35)
        vein_m = bsets.mat("cootie_vein", "#7dd3fc", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_wingpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = tor
            piv.location = (sx * 0.25, back - 0.15, ztop - 0.35)
            parts = []
            for j, (L, Wd, dz) in enumerate(((2.6, 1.3, 0.35), (1.9, 0.9, -0.75))):   # big upper + small lower wing
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.5)   # oval wing
                w = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                w.scale = (L, 0.05, Wd)
                w.location = (sx * (L / 2 + 0.1), 0, dz)
                w.rotation_euler = (0, math.radians(sx * (-18 if j == 0 else 15)), 0)
                w.data.materials.append(wing_m)
                w.parent = piv
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                v = bpy.context.active_object
                v.scale = (L * 0.9, 0.07, 0.07)
                v.location = w.location
                v.rotation_euler = w.rotation_euler
                v.data.materials.append(vein_m)
                v.parent = piv
                parts += [w, v]
            for o in parts:
                o.hide_render = True
            wings.append((piv, parts, sx))
    BUGS[aname] = dict(spots=spots, ant=ant, wings=wings)


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("bug", 0) > 0 for fr in frames):
        _bug_kit(aname, rig)


def _bug_update(name, st, vis, t_now):
    k = BUGS[name]
    g = st.get("bug", 0.0)
    for s, thr in k["spots"]:
        s.hide_render = (not vis) or min(g, 1.0) < thr + 1e-3 or g <= 0.0
    a = max(0.0, min(1.0, (g - 1.4) / 0.5))                          # antennae grow out (with a little overshoot)
    for piv, objs in k["ant"]:
        sc = a * (1.0 + 0.25 * math.sin(math.pi * a)) if a < 1 else 1.0
        piv.scale = (1.0, 1.0, max(0.001, sc))
        for o in objs:
            o.hide_render = (not vis) or a <= 0.02
    w = max(0.0, min(1.0, (g - 2.4) / 0.5))
    for piv, objs, sx in k["wings"]:
        flap = 28.0 * math.sin(t_now * 2 * math.pi * 7.0)              # buzz
        piv.rotation_euler = (0, math.radians(sx * flap), math.radians(sx * 35))
        piv.scale = (max(0.001, w), 1.0, max(0.001, w))
        for o in objs:
            o.hide_render = (not vis) or w <= 0.02


# holes: anyone below the floor stands in a visible pit (dark hole + cracked rim chunks) that follows them
HOLES = {}
KIDS = {n for n, r in rigs.items() if r["data"].get("style") in ("kids", "kids3d")}
HOLE_MIN = {n: (99.0 if n in KIDS else 0.08) for n in rigs}  # kids: never a hole (a floor sit drops the root ~1 stud: nubi_ball)


def _make_hole(aname):
    import random as _r
    rng = _r.Random(hash(aname) & 0xffff)
    root = bpy.data.objects.new(aname + "_hole", None)
    scene.collection.objects.link(root)
    pit = bpy.data.meshes.new("pit")
    n, R = 20, 1.0
    vs = [(0.0, 0.0, 0.0)] + [(R * math.cos(2 * math.pi * k / n) * rng.uniform(0.9, 1.1),
                                R * math.sin(2 * math.pi * k / n) * rng.uniform(0.9, 1.1), 0.0) for k in range(n)]
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    pit.from_pydata(vs, [], fs)
    pit.materials.append(bsets.mat("pit_soft", "#6f8f5e", 0.95) if aname in KIDS else bsets.mat("pit", "#1b1512", 0.95))
    po = bpy.data.objects.new("pit", pit)
    scene.collection.objects.link(po)
    po.parent = root
    po.location = (0, 0, 0.03)
    objs = [po]
    rim = [bsets.mat("rim_a", "#8a7f78", 0.85), bsets.mat("rim_b", "#5c534d", 0.85)]
    for k in range(0 if aname in KIDS else 14):           # broken floor chunks tilted around the edge (not for kids)
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        me = bpy.data.meshes.new("chunk")
        sx, sy, sz = rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.22), rng.uniform(0.06, 0.12)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(rng.choice(rim))
        c = bpy.data.objects.new("chunk", me)
        scene.collection.objects.link(c)
        c.parent = root
        r = 1.05 + rng.uniform(-0.05, 0.12)
        c.location = (r * math.cos(a), r * math.sin(a), 0.07)
        c.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)
        objs.append(c)
    HOLES[aname] = (root, objs)


for aname in rigs:
    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -HOLE_MIN[aname] for fr in frames):
        _make_hole(aname)

GROUND = {}      # (round x, round y) -> top of the floor there (sidewalks and paths sit above z = 0)


FLOOR_AT = {}


def _floor_at(x, y, z0):
    """Height of whatever a foot at (x, y) stands on, near the height z0 it is said to stand at: a ray straight
    down through the friend's own body (a raised path, a stone, a step). None when nothing is there."""
    key = (round(x * 8), round(y * 8), round(z0 * 8))
    if key not in FLOOR_AT:
        dg = bpy.context.evaluated_depsgraph_get()
        rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
        z, best = z0 + 0.45, None
        for _ in range(8):
            ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x, y, z), (0, 0, -1), distance=z - (z0 - 0.35))
            if not ok or ob is None:
                break
            if ob.name not in rig_objs and "_footsh_" not in ob.name and not ob.name.startswith(("pit", "chunk")):
                best = loc[2]
                break
            z = loc[2] - 0.002
        FLOOR_AT[key] = best
    return FLOOR_AT[key]


def _ground_z(x, y):
    """Height of the walkable surface around (x, y): rays straight down at the hole's rim (outside the body),
    ignoring characters; the highest floor hit below 0.6 wins. Cached per 0.25 stud."""
    key = (round(x * 4), round(y * 4))
    if key in GROUND:
        return GROUND[key]
    dg = bpy.context.evaluated_depsgraph_get()
    rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
    best = 0.0
    for dx, dy in ((1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
        ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, 0.6), (0, 0, -1), distance=1.2)
        if ok and ob is not None and ob.name not in rig_objs and not ob.name.startswith(("pit", "chunk")) \
                and "_footsh_" not in ob.name:
            best = max(best, loc[2])
    GROUND[key] = best
    return best

# contact shadows (smooth motion kit): a dark soft spot under each foot of a walking / running friend, strongest
# while the sole is on the ground, fading and shrinking as the foot lifts. Baked "feet": [[x, y, sole height,
# planted], ...] per friend and frame (bounce/moves/flow.py). KIDS_FOOT_SHADOW=0 switches them off.
FOOT_SH = {}


def _slope_euler(ft_, yaw):
    """Rotation that lays a flat disc on ground rising ft_[5] degrees ahead and ft_[6] degrees to the right."""
    q_ = math.tan(math.radians(ft_[6]))
    return (math.atan(math.tan(math.radians(ft_[5])) / math.sqrt(1.0 + q_ * q_)), -math.atan(q_), yaw)


def _foot_shadow_mat():
    m = bpy.data.materials.get("foot_contact")
    if m:
        return m
    m = bpy.data.materials.new("foot_contact")
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0.004, 0.006, 0.02, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.1
    L = nt.links.new
    L(tc.outputs["Object"], gr.inputs["Vector"])
    L(gr.outputs["Fac"], pw.inputs[0])
    L(pw.outputs[0], mul.inputs[0])
    L(oi.outputs["Alpha"], mul.inputs[1])
    L(mul.outputs[0], mix.inputs["Fac"])
    L(tr.outputs[0], mix.inputs[1])
    L(df.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return m


def _foot_shadows(aname):
    me = bpy.data.meshes.get("foot_contact")
    if me is None:
        me = bpy.data.meshes.new("foot_contact")
        n_ = 20
        vs_ = [(0.0, 0.0, 0.0)] + [(math.cos(2 * math.pi * k / n_), math.sin(2 * math.pi * k / n_), 0.0) for k in range(n_)]
        me.from_pydata(vs_, [], [(0, 1 + k, 1 + (k + 1) % n_) for k in range(n_)])
        me.materials.append(_foot_shadow_mat())
    obs_ = []
    for k in range(2):
        ob = bpy.data.objects.new("%s_footsh_%d" % (aname, k), me)
        scene.collection.objects.link(ob)
        ob.visible_shadow = False
        ob.rotation_mode = "XYZ"
        obs_.append(ob)
    FOOT_SH[aname] = obs_


if os.environ.get("KIDS_FOOT_SHADOW") != "0":
    for aname in rigs:
        if any("feet" in fr["actors"].get(aname, {}) for fr in frames):
            _foot_shadows(aname)
SEAT_SH = {}                               # a sitting friend's own soft spot under the hips (bake "seat")
if os.environ.get("KIDS_FOOT_SHADOW") != "0":
    for aname in rigs:
        if any("seat" in fr["actors"].get(aname, {}) for fr in frames):
            keep_ = FOOT_SH.get(aname)
            _foot_shadows(aname)
            SEAT_SH[aname] = FOOT_SH[aname][0]
            bpy.data.objects.remove(FOOT_SH[aname][1])
            if keep_ is None:
                FOOT_SH.pop(aname)
            else:
                FOOT_SH[aname] = keep_

# face swaps: one image node per head material, swapped by a frame handler
face_nodes = {}
for name, rig in rigs.items():
    head = rig["parts"]["Head"]
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                face_nodes[name] = (n, n.image)
face_imgs = {}


def face_image(fname, actor=None):
    """An avatar's own faces/<fname>.png (kids style) before the shared Roblox faces."""
    own = os.path.join(ROOT, "assets", "avatars_classic", data["actors"].get(actor, ""), "faces", fname + ".png")
    key = own if actor and os.path.exists(own) else fname
    if key not in face_imgs:
        p = own if key == own else os.path.join(FACES, fname + ".png")
        face_imgs[key] = bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
    return face_imgs[key]


# ------------------------------------------------------------------ compositor: bloom + grade


def build_compositor(lk):
    """Exposure -> bloom (glare) -> to sRGB -> saturation, contrast, lift -> back to linear.
    Grading in display space matches Roblox ColorCorrection (contrast pivots on mid grey)."""
    ng = bpy.data.node_groups.new("bounce_comp", "CompositorNodeTree")
    try:
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception:
        pass
    N, L = ng.nodes, ng.links.new
    rl = N.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if lk.get("exposure"):
        ex = N.new("CompositorNodeExposure")
        ex.inputs["Exposure"].default_value = lk["exposure"]
        L(cur, ex.inputs["Image"])
        cur = ex.outputs["Image"]
    if lk.get("bloom"):
        g = N.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        try:
            g.inputs["Quality"].default_value = "High" if final else "Medium"
        except Exception:
            pass
        g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
        g.inputs["Smoothness"].default_value = 0.25
        g.inputs["Strength"].default_value = lk["bloom"]
        g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
        L(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    to = N.new("CompositorNodeConvertColorSpace")
    to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
    L(cur, to.inputs["Image"])
    cur = to.outputs["Image"]
    if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
        hs = N.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = lk["sat"]
        L(cur, hs.inputs["Image"])
        cur = hs.outputs["Image"]
    if abs(lk.get("contrast", 0.0)) > 1e-3:
        bc = N.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
        L(cur, bc.inputs["Image"])
        cur = bc.outputs["Image"]
    lift = lk.get("lift") or (0, 0, 0)
    if any(abs(v) > 1e-4 for v in lift):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        L(cur, mx.inputs[6])
        mx.inputs[7].default_value = (lift[0], lift[1], lift[2], 1.0)
        cur = mx.outputs[2]
    back = N.new("CompositorNodeConvertColorSpace")
    back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
    L(cur, back.inputs["Image"])
    out = N.new("NodeGroupOutput")
    L(back.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
    try:
        scene.render.use_compositing = True
    except Exception:
        pass


if not GREY:
    build_compositor(LOOK)


# ------------------------------------------------------------------ DOF


def cam_quat(pos, target, roll):
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    return q


def _interp(table, h):
    """table: ((framed_height, px), ...) descending heights."""
    if h >= table[0][0]:
        return table[0][1]
    for (h0, p0), (h1, p1) in zip(table, table[1:]):
        if h >= h1:
            u = (h0 - h) / (h0 - h1)
            return p0 + (p1 - p0) * u
    return table[-1][1]


def auto_fstop(D, fov_deg, px540, behind=12.0):
    """f-stop that blurs a background `behind` studs past the focus plane by px540 px (at 540 wide)."""
    if px540 <= 0.05:
        return 0.0
    f = 12.0 / math.tan(math.radians(fov_deg) / 2)     # mm, 24 mm sensor height
    Dm, Db = D * 1000.0, (D + behind) * 1000.0
    coc_mm = px540 * (RES[0] / 540.0) / RES[1] * 24.0
    N = f * f * (Db - Dm) / (coc_mm * Db * max(Dm - f, 1.0))
    return max(0.02, min(64.0, N))


if data.get("dof") is not None and DOF == 0:      # the plan's own choice for this beat ({"dof": -1})
    DOF = float(data["dof"])
dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF

# ------------------------------------------------------------------ keyframes (one per frame for everything)
if BENDY:
    import kids_joints as _kids_joints
dof_log = []
SQUASHY = {n_ for fr_ in frames for n_, st_ in fr_["actors"].items() if "squash" in st_}
for i, fr in enumerate(frames):
    f = i + 1
    c = fr["cam"]
    cam.location = c["pos"]
    cam.rotation_quaternion = cam_quat(c["pos"], c["target"], c["roll"])
    cam.data.angle = math.radians(c["fov"])
    cam.data.shift_x, cam.data.shift_y = c["sx"], c["sy"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.keyframe_insert("shift_x", frame=f)
    cam.data.keyframe_insert("shift_y", frame=f)
    if use_dof:
        D = (Vector(c["pos"]) - Vector(c["target"])).length
        cam.data.dof.focus_distance = D
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if DOF == 0:
            h = 2 * D * math.tan(math.radians(c["fov"]) / 2)
            px = _interp(dof_table, h)
            N = auto_fstop(D, c["fov"], px)
            cam.data.dof.aperture_fstop = N if N > 0 else 64.0
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            dof_log.append((f, round(h, 1), round(px, 1), round(N, 2)))
    for name, st in fr["actors"].items():
        rig = rigs[name]
        r = rig["root"]
        r.location = st["loc"]
        r.rotation_euler = (0, 0, st["yaw"])
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        r.hide_render = not st.get("vis", True)
        r.keyframe_insert("hide_render", frame=f)
        if name in SQUASHY:                    # squash and stretch from the feet, volume kept (moves/flow.py)
            q_ = 1.0 - st.get("squash", 0.0)
            b_ = rig["data"].get("render_scale", 1.0)
            r.scale = (b_ / math.sqrt(q_), b_ / math.sqrt(q_), b_ * q_)
            r.keyframe_insert("scale", frame=f)
        for part, e in st["joints"].items():
            j = rig["joints"][part]
            j.rotation_mode = JOINT_ORDER.get(part, "XYZ")
            j.rotation_euler = e
            j.keyframe_insert("rotation_euler", frame=f)
        if rig.get("bend"):
            _kids_joints.key_bends(rig, st.get("bend"), f)
        if name in SEAT_SH:
            ob_, s_ = SEAT_SH[name], st.get("seat")
            on_ = bool(s_) and st.get("vis", True)
            ob_.location = (s_[0], s_[1], s_[2] + 0.014) if on_ else (0, 0, -50)
            ob_.scale = (s_[3] * 1.12, s_[3], 1.0) if on_ else (0.001, 0.001, 1.0)
            ob_.rotation_euler = (0, 0, st["yaw"])
            ob_.color = (1, 1, 1, (s_[4] if len(s_) > 4 else 0.95) if on_ else 0.0)      # 5th value: softer
            for dp_ in ("location", "scale", "rotation_euler", "color"):
                ob_.keyframe_insert(dp_, frame=f)
        if name in FOOT_SH:
            k_ = rig["data"].get("render_scale", 1.0)
            for ob_, ft_ in zip(FOOT_SH[name], st.get("feet") or [None, None]):
                if ft_ is None or not st.get("vis", True):
                    ob_.color = (1, 1, 1, 0.0)
                    ob_.scale = (0.001, 0.001, 1.0)
                else:
                    near = max(0.0, 1.0 - max(0.0, ft_[2] - 0.04 * k_) / (0.22 * k_))   # (a standing sole reads 0.02-0.05)
                    #        # 1 on the ground .. 0 well above it
                    z0_ = ft_[4] if len(ft_) > 4 else 0.0               # on a stone, a step, a hill, a raised
                    zf_ = _floor_at(ft_[0], ft_[1], z0_)                 # path: the shadow lies on that surface
                    if zf_ is None:
                        zf_ = max(_ground_z(ft_[0], ft_[1]), z0_)
                    ob_.location = (ft_[0], ft_[1], zf_ + 0.012)
                    ob_.rotation_euler = (math.radians(ft_[5]) if len(ft_) > 5 else 0, 0, st["yaw"])      # 6th value: lies on the slope
                    if len(ft_) > 6:                                    # 7th: also across it (else the disc's uphill side sinks in)
                        ob_.rotation_euler = _slope_euler(ft_, st["yaw"])
                        ob_.location[2] += 0.010 * min(1.0, math.hypot(ft_[5], ft_[6]) / 3.0)      # (nothing on flat ground)
                    ob_.scale = (0.56 * k_ * (0.75 + 0.25 * near), 0.80 * k_ * (0.75 + 0.25 * near), 1.0)
                    ob_.color = (1, 1, 1, 0.95 * near ** 3)             # darkest at contact, a little wider than the
                                                                        # foot, gone a hand's breadth above the ground
                for dp_ in ("location", "rotation_euler", "scale", "color"):
                    ob_.keyframe_insert(dp_, frame=f)
if any("neck" in (st.get("shapes") or {}) for fr in frames for st in fr["actors"].values()):      # a neck that grows (moves/nyplay.py)
    import kids_neck
    kids_neck.key(rigs, frames)
for name, rig in rigs.items():           # kids3d: expressions drive eyelids/brows/mouth shape keys (blender/kids3d.py)
    if rig.get("face_ctl"):
        _act = [fr["actors"].get(name, {}).get("act") for fr in frames]      # acting kit (core/acting.py), opt-in
        rig["face_ctl"].prepare([fr["actors"].get(name, {}).get("face") for fr in frames], data["fps"],
                                **({"act": _act} if any(_act) else {}))
        rig["face_ctl"].shapes = [fr["actors"].get(name, {}).get("shapes") for fr in frames]      # Actor.shape (Bomi's "blow")
for name, rig in rigs.items():           # soft parts (ears, tail, gills) follow a beat late
    if rig.get("flop"):
        _kids_joints.flop_keys(rig, frames, name, data["fps"], JOINT_ORDER, rig["data"].get("render_scale", 1.0))
if dof_log:
    print("DOF (frame, framed h, px, f-stop):", dof_log[:: max(1, len(dof_log) // 8)])


# visibility of children follows root via a handler (hide_render does not inherit)
def _apply_frame(scn, *_):
    i = max(0, min(len(frames) - 1, scn.frame_current - 1))
    fr = frames[i]
    for name, st in fr["actors"].items():
        vis = st.get("vis", True)
        for ob in rigs[name]["collection"].objects:
            ob.hide_render = not vis
        t_now = (scn.frame_current - 1) / data["fps"]
        for objs, t0, t1 in HELD.get(name, []):
            show = vis and t0 <= t_now <= t1
            for o in objs:
                o.hide_render = not show
        if name in HOLES:
            root, objs = HOLES[name]
            depth = -st["loc"][2]
            show = vis and depth > HOLE_MIN[name]
            for o in objs:
                o.hide_render = not show
            if show:
                rad = 1.35 + 0.25 * min(1.0, depth / 2.0) + 0.25 * st.get("girth", 0.0)
                root.location = (st["loc"][0], st["loc"][1], HOLE_Z.get((name, scn.frame_current), 0.0))
                root.scale = (rad, rad, 1.0)
        if name in BUGS:
            _bug_update(name, st, vis, t_now)
        if name in BELLY:
            g = st.get("girth", 0.0)
            BELLY[name].hide_render = (not vis) or g < 0.03
            BELLY[name].scale = (1.0 + 0.22 * g, 1.0 + 1.25 * g, 0.92 - 0.05 * g)   # x wide, y = belly out
        fn = st.get("face")
        if rigs[name].get("face_ctl"):            # kids3d
            rigs[name]["face_ctl"].apply(i)
            if not vis:                         # the face sets hide_render of eyes/lids itself: a hidden friend
                for ob in rigs[name]["collection"].objects:     # showed two floating eyes (tali, S26)
                    ob.hide_render = True
        if name in face_nodes:
            node, orig = face_nodes[name]
            node.image = (face_image(fn, name) if fn else None) or orig   # None = the avatar's own face
    bsets.update_effects(scn.frame_current, data, fr)
    bsets.update_cutaways(fr["cam"]["pos"], fr["cam"].get("target"))
    bsets.apply_shot_hides(fr.get("cut", 0), (scn.frame_current - 1) / data["fps"])   # per shot, never mid-shot


if data.get("rock4"):               # film 4: Duru as the rock, his cover, drum and dust (render/rockfx.py)
    import rockfx
    rockfx.apply(data, rigs)
if data.get("cloud5"):              # film 5: the little cloud and all that belongs to it (render/cloudfx.py)
    import cloudfx
    cloudfx.apply(data, rigs)
bsets.build_effects(data)
if LOOK.get("toon"):                # cartoon looks (render/toonlib.py): surfaces, eyes, outlines; opt-in only
    import toonlib
    toonlib.apply(LOOK, rigs, data, cam)
bsets.PASS_BY = set(data.get("pass_by", []))
bsets.precompute_shot_hides(frames, data["fps"])
HOLE_Z = {}                         # (actor, frame) -> floor height under that actor's hole
for _fi, _fr in enumerate(frames):
    for _n in HOLES:
        _st = _fr["actors"].get(_n)
        if _st and _st["loc"][2] < -HOLE_MIN[_n]:
            HOLE_Z[(_n, _fi + 1)] = _ground_z(_st["loc"][0], _st["loc"][1])
bpy.app.handlers.frame_change_pre.append(_apply_frame)

# linear interpolation between the per-frame keys (motion blur samples between frames)
for ob in list(bpy.data.objects) + [cam.data]:
    ad = getattr(ob, "animation_data", None)
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    continue
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "hide_render":
                                for kp in fc.keyframe_points:
                                    kp.interpolation = "CONSTANT"
                                continue
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"



def _grey_setup():
    """Fast grey video: Workbench solid shading (or the lightest EEVEE). Every material becomes one flat colour:
    friends keep their own colour so they can be told apart, the set goes pale so the friends and the ground lines
    read; Workbench adds a soft shadow and cavity lines, so feet on the ground are easy to judge."""
    FRIEND = dict(nubi=(0.93, 0.85, 0.62), moko=(0.35, 0.80, 0.66), lolo=(0.96, 0.56, 0.72), mellow=(0.70, 0.46, 0.24),
                  tali=(0.97, 0.78, 0.25), tavi=(0.95, 0.52, 0.22), pipo=(0.98, 0.84, 0.30), miso=(0.55, 0.58, 0.68),
                  tori=(0.62, 0.47, 0.36), somi=(0.80, 0.70, 0.93))                  # used when a friend's material gives no plain colour
    mat_owner = {}
    for n_, rig in rigs.items():
        for ob in rig["collection"].objects:
            for sl in getattr(ob, "material_slots", []):
                if sl.material:
                    mat_owner[sl.material.name] = n_

    def colour_of(sock, depth=0):
        """The plain colour that feeds a socket (walks back through mixes, ramps and pictures)."""
        if depth > 6:
            return None
        if not sock.is_linked:
            v = sock.default_value
            return list(v)[:3] if hasattr(v, "__len__") and len(v) >= 3 else None
        nd = sock.links[0].from_node
        if nd.type == "RGB":
            return list(nd.outputs[0].default_value)[:3]
        if nd.type == "VALTORGB":
            els = [list(e.color)[:3] for e in nd.color_ramp.elements]
            return [sum(c[j] for c in els) / len(els) for j in range(3)]
        if nd.type == "TEX_IMAGE" and nd.image and nd.image.size[0]:
            try:
                import numpy as np
                px = np.array(nd.image.pixels[:], dtype=np.float32).reshape(-1, 4)
                px = px[px[:, 3] > 0.5] if (px[:, 3] > 0.5).any() else px
                return [float(v) for v in px[:: max(1, len(px) // 4000), :3].mean(0)]
            except Exception:
                return None
        cands = [i_ for i_ in nd.inputs if i_.type == "RGBA"]
        if nd.type in ("MIX", "MIX_RGB") and len(cands) >= 2:
            cands = cands[:1] + cands[1:]
        for i_ in cands:
            c_ = colour_of(i_, depth + 1)
            if c_ is not None:
                return c_
        return None

    for m in bpy.data.materials:
        col = None
        if m.use_nodes and m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == "BSDF_PRINCIPLED":
                    col = colour_of(nd.inputs["Base Color"])
                    break
                if nd.type == "EMISSION":
                    col = colour_of(nd.inputs["Color"])
        if col is None:
            col = list(m.diffuse_color)[:3]
        who = mat_owner.get(m.name)
        if who is None:                                     # the set: 60 % toward a pale grey
            g_ = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
            col = [0.4 * c + 0.6 * (0.62 + 0.3 * g_) for c in col]
        elif max(col) - min(col) < 0.22 and max(col) > 0.3 and who in FRIEND:
            col = [0.8 * f_ + 0.2 * c for f_, c in zip(FRIEND[who], col)]   # pale / grey answer: the friend's own colour
        m.diffuse_color = (col[0], col[1], col[2], 1.0)
        # eyes keep their picture (pupil, white, glint), so "eyes open" and the gaze can be judged in grey: Workbench
        # draws the ACTIVE picture node of a material; every other material gets none and stays flat
        if m.use_nodes and m.node_tree and os.environ.get("KIDS_GREY_EYES", "1") != "0":
            tex = [nd for nd in m.node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image]
            eye = who is not None and "eye" in m.name.lower() and tex
            m.node_tree.nodes.active = tex[0] if eye else None
            for nd in tex:
                nd.select = bool(eye)
            if tex and not eye:                              # (a picture node left active would be drawn)
                for nd in tex:
                    nd.image = nd.image if eye else None
    if GREY == "eevee":
        ee.taa_render_samples = 1
        for attr, val in (("use_raytracing", False), ("use_fast_gi", False), ("shadow_ray_count", 1),
                          ("shadow_step_count", 2), ("shadow_resolution_scale", 0.25), ("use_volumetric_shadows", False)):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
        return
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE" if os.environ.get("KIDS_GREY_EYES", "1") != "0" else "MATERIAL"
    sh.show_shadows = True
    sh.shadow_intensity = 0.3
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    sh.show_specular_highlight = False
    sh.show_backface_culling = False
    scene.display.light_direction = (0.25, 0.35, 0.9)      # high light: the shadow sits right under the feet
    scene.display.shadow_focus = 0.6
    # measured here (software GL, 360x640): Workbench with its own shadows 6.5 s a frame, without 0.6 s; 5-sample
    # anti-aliasing x 3; EEVEE at its lightest 3.5-4.7 s. So: no Workbench shadows, one-pass FXAA, and a dark
    # contact spot under every foot instead (it shrinks and fades as the foot leaves the ground).
    sh.show_shadows = False
    scene.display.render_aa = os.environ.get("GREY_AA", "FXAA")
    if not (data.get("sparkly") or {}).get("no_spots"):       # film 6: shots of feet beside shining prints
        _foot_spots()
    w_ = scene.world or bpy.data.worlds.new("w")
    scene.world = w_
    w_.use_nodes = False
    w_.color = (0.84, 0.90, 0.96)
    scene.view_settings.exposure = 0.45
    try:
        scene.render.use_compositing = False
    except Exception:
        pass


def _foot_spots():
    """Grey video: a dark round spot on the ground under each sole, from the baked joints (the same maths as the
    foot lock in moves/flow.py). Full size when the sole is down, small and pale when it is in the air."""
    sys.path.insert(0, os.path.join(BOUNCE, "core"))
    import anim as _anim
    import bmesh
    me = bpy.data.meshes.new("foot_spot")
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    mats = []
    for k_ in range(4):                                   # darkest = on the ground
        m_ = bpy.data.materials.new("foot_spot_%d" % k_)
        g_ = 0.16 + 0.17 * k_
        m_.diffuse_color = (g_, g_, g_ + 0.03, 1.0)
        mats.append(m_)
        me.materials.append(m_)
    spots = {}
    for n_ in rigs:
        for leg in ("Left Leg", "Right Leg"):
            ob = bpy.data.objects.new("spot_%s_%s" % (n_, leg[0]), me.copy())
            scene.collection.objects.link(ob)
            spots[(n_, leg)] = ob
    shapes = {}
    for n_, av in data["actors"].items():
        sz = SIZES.get(n_, 1.0)
        shp = _anim.body_shape(str(av).split("@")[0])
        if shp:
            _c, parts, th = shp
        else:
            parts, th = _anim.PARTS, _anim.TORSO_H
        shapes[n_] = (parts, th, sz)

    def _spots(scn, *_):
        fr = frames[max(0, min(len(frames) - 1, scn.frame_current - 1))]
        for (n_, leg), ob in spots.items():
            st = fr["actors"].get(n_)
            if not st or not st.get("vis", True) or leg not in st["joints"] or st.get("feet_off"):
                ob.hide_render = True
                ob.location = (0.0, 0.0, -60.0)                   # hide_render alone is not seen in the middle of a render
                continue
            parts, th, sz = shapes[n_]
            q_ = 1.0 - st.get("squash", 0.0)
            T = _anim._euler(st["joints"]["Torso"], JOINT_ORDER.get("Torso", "XYZ"))
            piv, half, cen = parts[leg]
            M = _anim._mm(T, _anim.joint_matrix(leg, st["joints"][leg]))
            pw = _anim._mv(T, piv)
            v = _anim._mv(M, (cen[0], 0.0, cen[2] - half[2]))
            lx, ly, lz = (v[0] + pw[0]) * sz, (v[1] + pw[1]) * sz, (v[2] + pw[2] + th) * sz * q_
            cy, sy_ = math.cos(st["yaw"]), math.sin(st["yaw"])
            x = st["loc"][0] + lx * cy - ly * sy_
            y = st["loc"][1] + lx * sy_ + ly * cy
            h = max(0.0, st["loc"][2] + lz)
            gz = 0.0
            ob.hide_render = False
            k_ = 0 if h < 0.08 else (1 if h < 0.35 else (2 if h < 0.9 else 3))
            for pl in ob.data.polygons:
                pl.material_index = k_
            r_ = 0.8 * sz / (1.0 + 0.9 * h)
            ob.location = (x, y, max(0.0, gz) + 0.035)
            ob.scale = (r_, r_ * 1.25, 1.0)
            ob.rotation_euler = (0.0, 0.0, st["yaw"])
            ft_ = st.get("feet")
            if ft_ and len(ft_[0]) > 5:                       # on a hill (sledplay "feet_tilt"): under the baked sole
                q = ft_[0 if leg[0] == "L" else 1]
                ob.location = (q[0], q[1], q[4] + 0.04)
                ob.rotation_euler = _slope_euler(q, st["yaw"]) if len(q) > 6 else (math.radians(q[5]), 0.0, st["yaw"])
    bpy.app.handlers.frame_change_pre.append(_spots)


if GREY:
    _grey_setup()
    if data.get("cloud5"):
        cloudfx.grey()
    if data.get("sparkly"):                # film 6: light and snow keep plain colours of their own (setlib/sparkly_snow.py "plain")
        for m_ in bpy.data.materials:
            if m_.get("plain"):
                m_.diffuse_color = tuple(m_["plain"])
os.makedirs(outdir, exist_ok=True)
scene.render.filepath = os.path.join(outdir, "")
scene.render.use_file_extension = True
print("LOOK", LOOK["name"], "quality", QUALITY, "dof", "auto" if DOF == 0 else DOF)
if GREY and os.environ.get("GREY_BENCH"):          # measure the options on this computer (software GL differs a lot)
    import time as _time
    sh_ = scene.display.shading
    scene.render.filepath = os.path.join(outdir, "bench")
    def _time_it(tag):
        ts = []
        for _f in (3, 4, 5):
            scene.frame_set(_f)
            _t = _time.time()
            bpy.ops.render.render(write_still=True)
            ts.append(_time.time() - _t)
        print("BENCH %-34s %.2f s per frame" % (tag, min(ts)), flush=True)
    for aa in ("5", "OFF"):
        for shd in (True, False):
            for cav in (True, False):
                scene.display.render_aa = aa
                sh_.show_shadows, sh_.show_cavity = shd, cav
                _time_it("workbench aa=%s shadow=%d cavity=%d" % (aa, shd, cav))
    sh_.show_object_outline = False
    _time_it("workbench bare, no outline")
    sh_.light = "FLAT"
    _time_it("workbench bare flat")
    scene.render.engine = "BLENDER_EEVEE"
    ee.taa_render_samples = 1
    for attr, val in (("use_raytracing", False), ("use_fast_gi", False), ("shadow_ray_count", 1),
                      ("shadow_step_count", 2), ("shadow_resolution_scale", 0.25)):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass
    _time_it("eevee lightest (1 sample)")
    for l_ in bpy.data.lights:
        l_.use_shadow = False
    _time_it("eevee lightest, no shadows")
    _t = _time.time()
    scene.frame_set(8)
    print("BENCH frame_set only %.2f" % (_time.time() - _t), flush=True)
    sys.exit(0)
PICK = opt("--pick", None)              # "3,17,40": only these frames (storyboard pictures)
if PICK:
    import time as _time
    for _f in [int(v) for v in PICK.split(",")]:
        scene.frame_set(_f)
        scene.render.filepath = os.path.join(outdir, "%04d" % _f)
        bpy.ops.render.render(write_still=True)
else:
    import time as _time
    _t0 = _time.time()
    bpy.ops.render.render(animation=True)
    print("RENDER_SECONDS %.2f FRAMES %d" % (_time.time() - _t0, len(range(scene.frame_start, scene.frame_end + 1, scene.frame_step))))
print("RENDERED", scene.frame_start, scene.frame_end, "->", outdir)
