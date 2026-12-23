"""Fast muzzle crop test of the hinged mouth: only the region round the mouth is meshed (full voxel size or finer),
with the real colours and material, and rendered large from the front, three-quarter and side.

    [K3D_VOX=0.021] blender -b --python tools/jaw_crop.py -- <name> <out dir> [states]

states: any of shut,half,open,o,laugh (default: all five). Writes crop_<state>_<view>.png (512 px = CROP_W studs,
default 1.7 x the mouth's width + 0.9: about twice the head sheets) and crop.jpg, the sheet. About 4 minutes; no
clothes, eyes or mouth patch; the drawn smile line shows in the shut row only. K3D_BODY=1 for the new bodies.
The field, the colours and the keys follow build() in tools/kids_3d.py step for step (the hinged branch): keep
them in step when that changes.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k3d_hinge as kh  # noqa: E402
import kids_3d as K  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
name, out = a[0], a[1]
STATES = (a[2] if len(a) > 2 else "shut,half,open,o,laugh").split(",")
os.makedirs(out, exist_ok=True)
VOX = K.VOX
K.set_frame(name)
spec = K.CAST[name]()
hs, HO, SH = K.grow_head(spec)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = bpy.data.collections.new("crop")
sc.collection.children.link(col)
SKIP = ("ear", "mane", "horn", "gill", "plate", "tail")
head = [q for q in spec["prims"] if q.op in ("add", "sub") and (q.tag in ("torso", "neck") or q.part == "Head" and q.tag not in SKIP)]
F = lambda p: K.field(head, p)                                               # noqa: E731
hp = lambda p: HO + (np.array(p, float) - HO) * hs + SH                      # noqa: E731
mo = dict(spec["mouth"])
for k_ in ("W", "H", "D", "curve"):
    mo[k_] *= hs
mo["z"] = hp((0, 0, mo["z"]))[2]
ysr = np.linspace(4.0, -0.2, 4201)


def surf_y(x, z):
    return float(ysr[np.argmax(F(np.stack([0 * ysr + x, ysr, 0 * ysr + z], 1)) < 0)])


mo["y0"] = surf_y(0, mo["z"]) + mo.get("push", 0.0)
hm = kh.Hinge(F, mo, mo.get("hinge") or K.HINGE.get(name) or {}, hs, hp)
print("[crop] %s hinge y %.2f z %.2f, drop %.3f, %.1f deg" % (name, hm.yh, hm.zh, hm.drop, math.degrees(hm.th0)))
S_MESH = 1.9
f_open = lambda p: hm.field(p, S_MESH)                                       # noqa: E731
BX = max(0.78 * hs, mo["W"] * 1.9)
lo = np.array([-BX, mo["y0"] - 0.8 * hs - 0.3 * (BX - 0.78 * hs), mo["z"] - 0.62 * hs - hm.drop])
hi = np.array([BX, mo["y0"] + 0.2 * hs, mo["z"] + 0.5 * hs])
D, xs, ys, zs = K.grid_fn(lambda p: K.chunked(f_open, p, 150000), lo, hi, VOX)
for ax_ in range(3):                                # close the field at the box walls (those faces are thrown away)
    sl_ = [slice(None)] * 3
    for e_ in (slice(0, 2), slice(-2, None)):
        sl_[ax_] = e_
        D[tuple(sl_)] = 1.0
V, Q = K.surface_nets(D, xs, ys, zs)
glo = np.array([xs[0], ys[0], zs[0]]) + 4 * VOX
ghi = np.array([xs[-1], ys[-1], zs[-1]]) - 4 * VOX
keep = np.all(V > glo, 1) & np.all(V < ghi, 1)
Q = Q[np.all(keep[Q], 1)]
used = np.unique(Q)
remap = -np.ones(len(V), int)
remap[used] = np.arange(len(used))
V, Q = V[used], remap[Q]
E = K.edges_of(Q)
V = K.snap(f_open, V)
for _ in range(3):
    V = K.snap(f_open, 0.5 * V + 0.5 * K.nb_mean(V, E, len(V)), 2)
print("[crop] %s: %d verts %d quads, vox %.4f" % (name, len(V), len(Q), VOX))
Vs, low, tg_d = hm.shut_of(V, S_MESH)
adds = [q for q in head if q.op == "add"]
main = K.lin(spec["main"])
cols = np.stack([q.col if q.col is not None else main for q in adds])
dd = np.stack([q.fn(Vs) for q in adds], 1)
cm = np.exp(-(dd - dd.min(1, keepdims=True)) / 0.015)
cm /= cm.sum(1, keepdims=True)
C = cm @ cols
for q in spec.get("paints", []):
    a_ = K.smoothstep(q.edge, -q.edge, q.fn(Vs)) * q.alpha
    C = C * (1 - a_[:, None]) + q.col * a_[:, None]
ss = K.smoothstep
f0 = K.chunked(F, Vs)
ta = ss(0.02, 0.0, tg_d) * low
la = ss(0.012, 0.03, -f0) * (1 - ta)
near = np.abs(Vs[:, 0]) < hm.hi[0]
la, ta = la * near, ta * near
for _ in range(2):
    la = 0.5 * la + 0.5 * K.nb_mean(la[:, None], E, len(V))[:, 0]
    ta = 0.5 * ta + 0.5 * K.nb_mean(ta[:, None], E, len(V))[:, 0]
la = la * (1 - ta)
C = C * (1 - ta[:, None]) + K.lin("#FF8FA3") * ta[:, None]
C = C * (1 - la[:, None]) + K.lin(spec.get("mouth_col", "#8A1F33")) * la[:, None]
deep = ss(mo["y0"] - 0.05, mo["y0"] - mo["D"] * 0.8, Vs[:, 1]) * la
C *= (1 - 0.45 * deep)[:, None]
W, H, zc, cv, bias, Dp = mo["W"], mo["H"], mo["z"], mo["curve"], mo.get("bias", 0.45), mo["D"]
x_, y_, z_ = Vs[:, 0], Vs[:, 1], Vs[:, 2]
fy = ss(mo["y0"] - Dp - 0.35, mo["y0"] - Dp - 0.05, y_)
g = np.exp(-((x_ / (1.7 * W)) ** 2 + ((z_ - zc) / 0.42) ** 2)) * fy
lift = np.where(low, 0.0, (1 - bias) * H * np.sqrt(np.maximum(0.0, 1 - (x_ / W) ** 2))
                * (1 - ss(0.0, 0.22, z_ - hm.zline(x_))) * (z_ > hm.zline(x_) - 0.02) * fy)


def mouth_move(kname, X, Zz, fyv=1.0):
    u_ = X / W
    g_ = np.exp(-((X / (1.7 * W)) ** 2 + ((Zz - zc) / 0.42) ** 2)) * fyv
    if kname == "smile":
        return 0.16 * X * g_, 0.13 * g_ * (2.2 * np.tanh(u_ ** 2 / 2.2) - 0.3)
    if kname == "sad":
        gs = np.exp(-((X / (1.6 * W)) ** 2 + ((Zz - zc) / 0.5) ** 2)) * fyv
        return -0.05 * X * gs, gs * (-(1.25 * cv + 0.08) * np.tanh(u_ ** 2 / 1.1) + 0.06 * hs * np.exp(-(u_ / 0.85) ** 2))
    return -0.42 * X * g_, 0 * g_


B = hm.pose(Vs, low, 1.0)
HK = dict(close=Vs)
Pw = hm.pose(Vs, low, 1.9)
Pw[:, 0] += 0.06 * x_ * g
Pw[:, 2] += 0.3 * lift
HK["wide"] = Pw
for kn in ("smile", "sad"):                         # as build(): these two are offsets on the open rest shape
    dx, dz = mouth_move(kn, x_, z_, fy)
    P = B.copy()
    P[:, 0] += dx
    P[:, 2] += dz
    HK[kn] = P
Po = hm.pose(Vs, low, 1.35)
Po[:, 0] += mouth_move("o", x_, z_, fy)[0]
Po[:, 2] += 0.6 * lift
HK["o"] = Po
body = K.new_obj("body", B, Q, col, K.mat_surface(name + "_body", spec.get("surface", "fur")))
K.fix_normals(body)
K.set_attr(body, B, C)
body.shape_key_add(name="Basis")
for kn in ("close", "wide", "smile", "sad", "o"):
    kb = body.shape_key_add(name=kn)
    kb.data.foreach_set("co", HK[kn].ravel())
    kb.slider_min, kb.slider_max = -1.0, 2.0
# the drawn smile line (as build())
TV, TQ = [], []
n_t, n_r = 49, 8
for i in range(n_t):
    t = -1 + 2 * i / (n_t - 1)
    tx = t * W * mo.get("line_w", 1.1)
    hh = H * math.sqrt(max(0.0, 1 - min(1.0, abs(tx / W)) ** 2))
    tz = zc + cv * min((tx / W) ** 2, 1.6) + bias * hh
    if "line_tail" in mo and abs(tx) > W:
        tz = zc + cv + mo["line_tail"] * (abs(tx) / W - 1)
    ty = surf_y(tx, tz) + mo.get("line_lift", 0.004)
    rad = mo.get("line_r", 0.016) * hs * max(0.0, 1 - t * t) ** 0.4
    for j in range(n_r):
        a_ = 2 * math.pi * j / n_r
        TV.append((tx, ty + rad * math.cos(a_), tz + rad * math.sin(a_)))
    if i:
        for j in range(n_r):
            k0, k1 = (i - 1) * n_r + j, (i - 1) * n_r + (j + 1) % n_r
            TQ.append((k0, k1, k1 + n_r, k0 + n_r))
TV = np.array(TV)
line = K.new_obj("mouthline", TV, np.array(TQ), col, K.mat_gloss(name + "_mouthline", "#000000", 0.5))
lipc = K.lin(spec.get("line_col", spec.get("mouth_col", "#8A1F33"))) * 0.55
line.active_material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(lipc) + (1,)
line.shape_key_add(name="Basis")
dx, dz = mouth_move("smile", TV[:, 0], TV[:, 2])
kb = line.shape_key_add(name="smile")
Pk = TV.copy()
Pk[:, 0] += dx
Pk[:, 2] += dz
kb.data.foreach_set("co", Pk.ravel())
kb.slider_min, kb.slider_max = -1.0, 2.0
root = bpy.data.objects.new("root", None)
col.objects.link(root)
PIVY = mo["y0"] - 0.3 * hs
body.parent, body.location = root, (0, -PIVY, 0)
line.parent, line.location = root, (0, -PIVY, 0)
for it in spec.get("rigid", []):                    # the nose, for scale
    if it.get("name") == "nose":
        z_ = hp(it["pos"])[2]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
        nose = bpy.context.active_object
        nose.scale = tuple(v * hs for v in it["r"])
        nose.parent, nose.location = root, (0, surf_y(0, z_) + it.get("lift", 0.0) - PIVY, z_)
        m = bpy.data.materials.new("nose")
        m.diffuse_color = tuple(K.lin(it["col"])) + (1,)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(K.lin(it["col"])) + (1,)
        nose.data.materials.append(m)
        bpy.ops.object.shade_smooth()
cam_d = bpy.data.cameras.new("cam")
cam_d.type, cam_d.ortho_scale = "ORTHO", float(os.environ.get("CROP_W", 1.7 * mo["W"] * 2 / 1.0 * 0.5 + 0.9))
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.location, cam.rotation_euler = (0, 40, mo["z"] + 0.02 * hs), (math.radians(90), 0, math.radians(180))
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
bg.inputs[0].default_value, bg.inputs[1].default_value = (0.9, 0.92, 0.95, 1), 0.9
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 24
except Exception:
    pass
sc.render.image_settings.file_format = "PNG"
sc.render.resolution_x = sc.render.resolution_y = 512
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
# close, wide, smile, sad, o (the engine's values for these faces)
FACES = dict(shut=(1.0, 0.0, 0.75, 0.0, 0.0), half=(0.5, 0.0, 0.6, 0.0, 0.0), open=(0.0, 0.35, 0.8, 0.0, 0.0),
             o=(0.0, 0.15, 0.1, 0.0, 0.9), laugh=(0.0, 0.75, 1.15, 0.0, 0.0))
kb = body.data.shape_keys.key_blocks
for st in STATES:
    for kn, v in zip(("close", "wide", "smile", "sad", "o"), FACES[st]):
        kb[kn].value = v
    line.hide_render = st != "shut"
    line.data.shape_keys.key_blocks["smile"].value = FACES[st][2]
    for vn, az in (("front", 0), ("tq", 38), ("side", 90)):
        root.rotation_euler = (0, 0, math.radians(az))
        sc.render.filepath = os.path.join(out, "crop_%s_%s.png" % (st, vn))
        bpy.ops.render.render(write_still=True)
try:
    from PIL import Image
    S = Image.new("RGB", (512 * 3, 512 * len(STATES)))
    for i, st in enumerate(STATES):
        for j, vn in enumerate(("front", "tq", "side")):
            S.paste(Image.open(os.path.join(out, "crop_%s_%s.png" % (st, vn))).convert("RGB"), (j * 512, i * 512))
    S.save(os.path.join(out, "crop.jpg"), quality=92)
except ImportError:
    pass
print("[crop] done", out)
