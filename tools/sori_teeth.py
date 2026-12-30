"""Two real little front teeth for Sori the rabbit (CEO 2026-12-30: the two white eggs looked like go stones).

  blender -b --python tools/sori_teeth.py -- <character.blend in> <character.blend out>

Only the pieces "tooth_0" and "tooth_1" get a new mesh, material, origin and two drivers; everything else in the model stays as it is.
Each tooth is a small rounded tile that starts well inside the upper lip and hangs down behind its edge, so the lip itself cuts it
off along its own curve. Both have their origin at one point on the middle line, inside the lip:
blender/kids3d.py grows the teeth about their origin, so they slide out of the lip side by side, never part, and a
tooth at a fifth of its size (small talking mouths) is still all inside the lip.
The material is marked "toon": the film look (bounce/render/toonlib.py) leaves it as it is made here, soft gloss and all."""
import math
import sys

import bpy
import numpy as np

ORIGIN = (0.0, 1.375, 3.205)          # inside the lip: its edge is at z 3.07 (barely open) to 3.155 (round "oh"), its skin at y 1.46
#        half width at the lip / near the tip, z of the tip, height of the rounded end, how square the tip is, outer corner raised
SPEC = dict(w0=0.055, w1=0.063, tip=2.976, end=0.080, sq=2.75, up=0.012)       # the CEO's choice of two (the other was shorter)
DEPTH = 0.030                         # half thickness
IVORY, SHADE = (1.0, 0.93, 0.80), (0.66, 0.44, 0.36)       # linear
GLOW = 0.16
NA, NZ = 64, 40


def _s(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tooth(sp, side):
    """-> points (from ORIGIN), faces, colours"""
    top = ORIGIN[2] + 0.035
    th = np.linspace(0, 2 * math.pi, NA, endpoint=False)
    cu, su = np.cos(th), np.sin(th)
    ux, uy = np.sign(cu) * np.abs(cu) ** (2 / 3.4), np.sign(su) * np.abs(su) ** (2 / 2.6)       # flat front, soft edges
    a = np.linspace(0, math.pi / 2, NZ)[:-1]
    z1 = sp["tip"] + sp["end"]
    lv = [(top, 1.0, 1.0)] + [(z, 1.0, 1.0) for z in np.linspace(top, z1, 14)[1:-1]]
    for q in np.sin(a):
        lv.append((z1 - sp["end"] * q, (1 - q ** sp["sq"]) ** (1 / sp["sq"]), (1 - q ** 2.2) ** (1 / 2.2)))
    P, C = [], []
    for z, kw, kd in lv:
        w = sp["w0"] + (sp["w1"] - sp["w0"]) * _s(3.16, z1, z) if z1 < 3.16 else sp["w0"]
        u = kw * ux
        x = side * (sp["w1"] + 0.0008) + w * u
        out = np.clip(side * u, 0, 1)
        zz = z + sp["up"] * out ** 2 * _s(top, z1, z)
        y = DEPTH * kd * uy - 0.9 * x * x                                       # the row follows the round muzzle
        P.append(np.c_[x, y + ORIGIN[1], zz])
        shade = 0.75 * _s(3.075, 3.165, zz)                                     # under the lip
        shade = np.maximum(shade, 0.55 * _s(0.80, 1.0, -side * ux) * _s(0.55, 1.0, kw))        # the fine line between the two
        shade = np.maximum(shade, 0.8 * (uy < -0.2))
        C.append(np.array(IVORY) + (np.array(SHADE) - IVORY) * shade[:, None])
    n = len(P)
    P, C = np.concatenate(P), np.concatenate(C)
    tip = P[-NA:].mean(0) + (0, 0, -0.0002)
    P, C = np.r_[P, [tip]], np.r_[C, [IVORY]]
    F = [(i * NA + k, i * NA + (k + 1) % NA, (i + 1) * NA + (k + 1) % NA, (i + 1) * NA + k) for i in range(n - 1) for k in range(NA)]
    F += [((n - 1) * NA + k, (n - 1) * NA + (k + 1) % NA, n * NA) for k in range(NA)] + [tuple(range(NA))[::-1]]
    return P - ORIGIN, [f[::-1] for f in F], C


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["toon"] = "3d"
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    at = m.node_tree.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    m.node_tree.links.new(at.outputs["Color"], b.inputs["Base Color"])
    m.node_tree.links.new(at.outputs["Color"], b.inputs["Emission Color"])       # the lip's shadow turned them grey
    b.inputs["Emission Strength"].default_value = GLOW
    b.inputs["Roughness"].default_value = 0.34
    b.inputs["Specular IOR Level"].default_value = 0.4
    m.diffuse_color = IVORY + (1.0,)
    return m


def follow(ob, keys):
    """The lips draw back while the mouth is only half open, and at a round "oh": there a tooth that stays put stands before the lip,
    outside the mouth. Two drivers on the place of the piece (stored in the model, nothing in the drawing code; kids3d.py sets
    only its size) draw it back with the lip, and up into the lip while the mouth is less than about 60 % open. Wide open they are 0."""
    up = "min(max((c-0.25)/0.17,0),1)"
    for axis, ex in ((1, "%.4f-0.03*min(max(o,0),1)-0.045*min(max(c,0)/0.2,1)-0.04*%s" % (ORIGIN[1], up)), (2, "%.4f+0.16*%s" % (ORIGIN[2], up))):
        d = ob.driver_add("location", axis).driver
        d.type, d.expression = "SCRIPTED", ex
        for nm, key in (("c", "close"), ("o", "o")):
            if nm == "o" and axis == 2:
                continue
            v = d.variables.new()
            v.name = nm
            v.targets[0].id_type = "KEY"
            v.targets[0].id = keys
            v.targets[0].data_path = 'key_blocks["%s"].value' % key


def replace():
    for i, side in enumerate((-1, 1)):
        ob = bpy.data.objects["tooth_%d" % i]
        old, mats = ob.data, [m for m in ob.data.materials]
        P, F, C = tooth(SPEC, side)
        me = bpy.data.meshes.new(old.name + "_new")
        me.from_pydata(P.tolist(), [], F)
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel())
        nm = mats[0].name
        ob.data, ob.location, ob.rotation_euler = me, ORIGIN, (0, 0, 0)
        mn = old.name
        bpy.data.meshes.remove(old)
        me.name = mn
        for m in mats:
            bpy.data.materials.remove(m)
        me.materials.append(material(nm))
        me.update()
        follow(ob, bpy.data.objects["body"].data.shape_keys)
        vol = sum(p.center.dot(p.normal) * p.area for p in me.polygons)
        assert vol > 0, "faces look inward"


if __name__ == "__main__":
    src, dst = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.open_mainfile(filepath=src)
    replace()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True, copy=True)
    print("saved", dst)
