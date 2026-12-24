"""One still in two looks for a comparison (2026-12-24, CEO: "how would our friends look in a rich cinema 3D style?").

    blender -b --python bounce/render/cinema_still.py -- <bake.json> <out.png> --mode toon|cinema [--res 720x1280]
            [--samples 96] [--fstop 1.2] [--focus mellow] [--fur mellow,nubi]

The scene is built by blender_render.py itself (same set, friends, poses, camera, faces, and the toon3d shapes and
colours); this file only stops before its render loop and then
    toon    renders frame 1 as the film does (EEVEE), and prints the seconds;
    cinema  swaps light, material and renderer, nothing else:
            - Cycles on the CPU with denoising;
            - a warm low sun from the front left, a warm rim sun from behind, a weaker sky (the bounce is real);
            - skin (smooth friends): light under the skin (subsurface), a soft highlight;
            - short fur (the friends named in --fur): fine strands grown on the posed body, coloured from the
              body's own paint, none under clothes, on the eyes, in the mouth; shorter round the eyes;
            - cloth: the weave bump back at full strength, a fuzzy edge (sheen);
            - shallow focus on one friend's head.
Own code only: the strands are plain triangles made here (no particle system, no downloaded assets).
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[sys.argv.index("--") + 1:]


def arg(name, default):
    return A[A.index(name) + 1] if name in A else default


BAKE, OUT = A[0], A[1]
MODE = arg("--mode", "cinema")
RES = arg("--res", "720x1280")
SAMPLES = int(arg("--samples", 96))
FSTOP = float(arg("--fstop", 0.6))
FOCUS = arg("--focus", "mellow")
FUR = [n for n in arg("--fur", "mellow,nubi").split(",") if n]
T0 = time.time()

# ---- the film's own scene, up to (not including) its render loop
src = open(os.path.join(HERE, "blender_render.py"), encoding="utf8").read()
cut = src.index('\nPICK = opt("--pick"')
outdir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_" + MODE)
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [BAKE, outdir, "--res", RES, "--samples", "8", "--blur", "0", "--dof", "-1"]
if MODE != "toon":
    os.environ["KIDS_FOOT_SHADOW"] = "0"       # the painted blob shadows under the feet: real shadows now
G = {"__name__": "__main__", "__file__": os.path.join(HERE, "blender_render.py")}
exec(compile(src[:cut], G["__file__"], "exec"), G)
scene, cam, rigs, data = G["scene"], G["cam"], G["rigs"], G["data"]
scene.frame_set(1)
bpy.context.view_layer.update()
T_BUILD = time.time() - T0
print("CINE scene built in %.1f s, engine %s" % (T_BUILD, scene.render.engine), flush=True)


def render(tag):
    scene.render.filepath = OUT
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("CINE_SECONDS %s render %.1f build %.1f res %s" % (tag, time.time() - t, T_BUILD, RES), flush=True)


if MODE == "toon":
    render("toon3d-eevee")
    sys.exit(0)

# ================================================================== cinema look
RNG = np.random.default_rng(7)
dg = bpy.context.evaluated_depsgraph_get()


def world_mesh(ob):
    """The posed mesh in world space: points, point normals, triangles, point colours (or None)."""
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    n = len(me.vertices)
    V = np.empty(n * 3)
    me.vertices.foreach_get("co", V)
    Nn = np.empty(n * 3)
    try:
        me.vertices.foreach_get("normal", Nn)
    except (AttributeError, TypeError):
        me.vertex_normals.foreach_get("vector", Nn)
    T = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    C = None
    a = me.attributes.get("Col")
    if a is not None and a.domain == "POINT" and len(a.data) == n:
        C = np.empty(n * 4)
        a.data.foreach_get("color", C)
        C = C.reshape(n, 4)[:, :3]
    M = np.array(ev.matrix_world)
    V = V.reshape(n, 3) @ M[:3, :3].T + M[:3, 3]
    Nn = Nn.reshape(n, 3) @ np.linalg.inv(M[:3, :3])
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
    ev.to_mesh_clear()
    return V, Nn, T.reshape(-1, 3), C


def principled(m):
    if m is None or not m.use_nodes:
        return None
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def put(b, **kw):
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            try:
                b.inputs[k].default_value = v
            except (TypeError, ValueError):
                pass


def bump_of(m):
    return [n for n in m.node_tree.nodes if n.type == "BUMP"]


def is_cloth(m):
    return any(n.type in ("TEX_VORONOI", "TEX_WAVE") for n in m.node_tree.nodes)


def grow_fur(name, rig, length=0.06, count=330000, width=0.013):
    """Fine strands on the posed body: one thin triangle each, leaning out and a little down."""
    obs = {ob.name[len(name) + 1:]: ob for ob in rig["collection"].objects if ob.name.startswith(name + "_") and ob.type == "MESH"}
    body = obs.get("body")
    if body is None:
        print("CINE fur: no body for", name)
        return
    V, Nn, T, C = world_mesh(body)
    if C is None:
        print("CINE fur: no point colours on", name, "-> skipped")
        return
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    count = int(min(count, area.sum() * 7000))
    ti = RNG.choice(len(T), size=count, p=area / area.sum())
    u, v = RNG.random(count), RNG.random(count)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    w = np.stack([1 - u - v, u, v], 1)
    P = (V[T[ti]] * w[:, :, None]).sum(1)
    N = (Nn[T[ti]] * w[:, :, None]).sum(1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    Cc = (C[T[ti]] * w[:, :, None]).sum(1)
    keep = np.ones(count, bool)
    L = np.full(count, length) * (0.75 + 0.5 * RNG.random(count))
    # the mouth's inside (dark red) grows no fur
    keep &= ~((Cc[:, 1] < 0.25 * Cc[:, 0]) & (Cc[:, 2] < 0.4 * Cc[:, 0]))
    # eyes: shorter round the eye; none where a strand would stand in front of it (ray test below)
    EV, ET = [], []
    for k_, ob in obs.items():
        if k_.startswith("eye_"):
            bb = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box])
            c0, r0 = bb.mean(0), 0.5 * (bb.max(0) - bb.min(0)).max()
            d = np.linalg.norm(P - c0, axis=1)
            L = np.where(d < 1.5 * r0, L * 0.45, L)
            Vo, _, To, _ = world_mesh(ob)
            To = To + sum(len(v_) for v_ in EV)
            EV.append(Vo)
            ET.append(To)
    # anything lying on the body (clothes, lids, nose, buttons, the mouth line): no fur under or through it
    others = [ob for k_, ob in obs.items() if k_ != "body" and not k_.startswith(("eye_", "lid", "rim_", "capline_", "mouthcap"))
              and not ob.hide_render]         # (open lids lie folded round the eye: they left a bare ring)
    PV, PT, LV, LT = [], [], [], []
    for ob in others:
        try:
            Vo, _, To, _ = world_mesh(ob)
        except Exception as e:                                # one odd part must not stop the picture
            print("CINE fur: part", ob.name, "left out of the cover test:", repr(e))
            continue
        tgt = (LV, LT) if "mouthline" in ob.name else (PV, PT)
        off = sum(len(v_) for v_ in tgt[0])
        tgt[0].append(Vo)
        tgt[1].append(To + off)

    def tree(vs, ts):
        if not vs:
            return None
        vs, ts = np.concatenate(vs), np.concatenate(ts)
        return BVHTree.FromPolygons([Vector(p) for p in vs], [tuple(int(i) for i in t) for t in ts])
    cover, lips, eyes_t = tree(PV, PT), tree(LV, LT), tree(EV, ET)
    reach = length * 2.2
    for i in np.nonzero(keep)[0]:
        p, n = Vector(P[i]), Vector(N[i])
        if cover is not None and (cover.ray_cast(p - n * 0.01, n, reach)[0] is not None
                                  or cover.find_nearest(p, 0.012)[0] is not None):
            keep[i] = False
        elif lips is not None and lips.find_nearest(p, 0.03)[0] is not None:
            keep[i] = False
        elif eyes_t is not None and (eyes_t.ray_cast(p - n * 0.01, n, reach)[0] is not None
                                     or eyes_t.find_nearest(p, 0.02)[0] is not None):
            keep[i] = False
    P, N, Cc, L = P[keep], N[keep], Cc[keep], L[keep]
    n = len(P)
    jit = RNG.normal(0, 1, (n, 3))
    D = N + 0.45 * jit + np.array([0, 0, -0.4])
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    D = np.where(((D * N).sum(1) < 0.15)[:, None], N, D)        # never into the body
    Tn = np.cross(D, RNG.normal(0, 1, (n, 3)))
    Tn /= np.maximum(np.linalg.norm(Tn, axis=1, keepdims=True), 1e-9)
    root = P - N * 0.004
    VV = np.empty((n, 3, 3))
    VV[:, 0], VV[:, 1], VV[:, 2] = root - Tn * width * 0.5, root + Tn * width * 0.5, P + D * L[:, None]
    tone = (0.94 + 0.12 * RNG.random(n))[:, None]
    CC = np.empty((n, 3, 4))
    CC[:, :, 3] = 1.0
    CC[:, 0, :3] = CC[:, 1, :3] = Cc * tone * 1.0
    CC[:, 2, :3] = np.clip(Cc * tone * 1.14 + 0.01, 0, 1)
    me = bpy.data.meshes.new(name + "_fur")
    me.from_pydata(VV.reshape(-1, 3).tolist(), [], np.arange(n * 3).reshape(n, 3).tolist())
    me.update()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", CC.ravel())
    m = bpy.data.materials.new(name + "_fur")
    m.use_nodes = True
    b = principled(m)
    if b is None:
        b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        o_ = next((n_ for n_ in m.node_tree.nodes if n_.type == "OUTPUT_MATERIAL"), None) or m.node_tree.nodes.new("ShaderNodeOutputMaterial")
        m.node_tree.links.new(b.outputs[0], o_.inputs["Surface"])
    at = m.node_tree.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Col"
    m.node_tree.links.new(at.outputs["Color"], b.inputs["Base Color"])
    put(b, Roughness=0.62, Sheen_Weight=0.35, Sheen_Roughness=0.4, Specular_IOR_Level=0.25, Subsurface_Weight=0.0)
    me.materials.append(m)
    ob = bpy.data.objects.new(name + "_fur", me)
    scene.collection.objects.link(ob)
    ob.visible_shadow = False                  # strands shading each other turned the coat two steps darker
    print("CINE fur %s: %d strands (of %d tried), length %.3f" % (name, n, count, length), flush=True)


# ---- materials of the friends
for name, rig in rigs.items():
    if (rig.get("data") or {}).get("style") != "kids3d":
        continue
    avatar = data["actors"].get(name, name)
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        part = ob.name[len(name) + 1:] if ob.name.startswith(name + "_") else ob.name
        for sl in ob.material_slots:
            m = sl.material
            b = principled(m)
            if b is None or m.get("cine"):
                continue
            m["cine"] = 1
            if part.startswith(("eye_", "lid", "rim_", "capline_", "mouthline", "tooth")):
                continue
            if part in ("body", "mouthcap"):
                if avatar in FUR:                             # under the strands: matt, with the velvet edge
                    put(b, Roughness=0.9, Sheen_Weight=0.5, Sheen_Roughness=0.5, Specular_IOR_Level=0.15)
                else:                                         # smooth skin: light travels a little under it
                    put(b, Roughness=0.42, Specular_IOR_Level=0.45, Subsurface_Weight=0.4, Subsurface_Scale=0.14,
                        Subsurface_Radius=(1.0, 0.45, 0.35), Sheen_Weight=0.05, Coat_Weight=0.06, Coat_Roughness=0.35)
                for bn in bump_of(m):
                    bn.inputs["Strength"].default_value = 0.12 if avatar in FUR else 0.05
            elif is_cloth(m):                                 # woven or knitted: the weave back, a fuzzy edge
                put(b, Roughness=0.88, Sheen_Weight=0.55, Sheen_Roughness=0.45, Specular_IOR_Level=0.2)
                for bn in bump_of(m):
                    bn.inputs["Strength"].default_value = 0.7
                    bn.inputs["Distance"].default_value = max(bn.inputs["Distance"].default_value, 0.02)
            elif part.startswith("brow_"):
                put(b, Roughness=0.8, Sheen_Weight=0.3)
            else:                                             # nose, buttons, bow, flower: a little gloss
                put(b, Roughness=0.35, Specular_IOR_Level=0.5, Coat_Weight=0.2)
for name, rig in rigs.items():
    if data["actors"].get(name, name) in FUR and not rig["root"].hide_render:
        try:
            grow_fur(name, rig)
        except Exception as e:
            print("CINE fur failed for", name, repr(e))

# ---- light: warm low sun from the front left, rim from behind, weaker sky
M = cam.matrix_world
fwd = -(M.to_3x3() @ Vector((0, 0, 1)))
right = M.to_3x3() @ Vector((1, 0, 0))
up = Vector((0, 0, 1))
fwd.z = 0
fwd.normalize()
suns = [ob for ob in bpy.data.objects if ob.type == "LIGHT" and ob.data.type == "SUN"]
key_e = max([s.data.energy for s in suns] + [3.0])
for ob in bpy.data.objects:
    if ob.type == "LIGHT":
        ob.data.energy *= 0.25                                # the look's own lights become a faint fill


def sun(nm, travel, energy, colour, angle):
    L = bpy.data.lights.new(nm, "SUN")
    L.energy, L.color, L.angle = energy, colour, math.radians(angle)
    ob = bpy.data.objects.new(nm, L)
    scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(travel).normalized().to_track_quat("-Z", "Y")
    return ob


KEY_E = float(arg("--key", 0.72)) * key_e
sun("cine_key", fwd * 0.62 + right * 0.72 - up * 0.36, KEY_E, (1.0, 0.86, 0.68), 5.0)
sun("cine_rim", -fwd * 0.8 - right * 0.5 - up * 0.42, KEY_E * float(arg("--rim", 1.6)), (1.0, 0.8, 0.58), 3.0)
if scene.world and scene.world.use_nodes:
    for n in scene.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            if not n.inputs["Strength"].is_linked:
                n.inputs["Strength"].default_value *= float(arg("--sky", 0.85))

# ---- camera: shallow focus on one friend's head
fo = rigs.get(FOCUS)
if fo is not None:
    head = Vector(fo["root"].location) + Vector((0, 0, 3.3))
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = (Vector(M.translation) - head).length - 0.9      # on the face, not the skull's middle
    cam.data.dof.aperture_fstop = FSTOP

# ---- renderer
scene.render.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
cy.samples = SAMPLES
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.03
cy.use_denoising = True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 6, 3, 3, 4, 8
cy.sample_clamp_indirect = 4.0
scene.render.use_persistent_data = False
for vl in scene.view_layers:
    try:
        vl.cycles.denoising_store_passes = False
    except AttributeError:
        pass
render("cinema-cycles-%d" % SAMPLES)
