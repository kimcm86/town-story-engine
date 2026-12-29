"""Film 5's clouds as Blender meshes (the numbers are in cloudshape.py). Plain: no face, no final colour.
How to call each shape: studio/know-how/little-cloud-shapes.md

    ob = little(parent=None)          the little cloud: ONE mesh, shape keys sit, hat, beard, tiptoe, cover (none = normal)
    pose(ob, frame, {"hat": 1.0})     keys the shape on that frame (weights; all others 0)
    obs = big(parent=None)            the family of big clouds (4 meshes), their lowest point (the low lobe) at z 0
    mats()                            the plain materials: white, hole (the eye holes of "cover")
"""
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudshape as CS  # noqa: E402

KEYS = ("sit", "hat", "beard", "tiptoe", "cover")
_M = {}
_D = []


def _dirs():
    if not _D:
        _D.extend(CS.ball(40))
    return _D


def _mat(name, rgb, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["toon"] = True                                    # (the cartoon look leaves it as it is)
    m["no_haze"] = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = tuple(rgb) + (1.0,)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = tuple(rgb) + (1.0,)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        m.surface_render_method = "DITHERED"
    m.diffuse_color = tuple(rgb) + (alpha,)
    m["plain"] = list(rgb) + [alpha]                    # (the grey film sets diffuse_color back to this)
    return m


def _round_holes(m):
    """two clean round eye holes, cut per pixel: where the point's place in the shape "cover" (attribute "cv") is inside an eye
    circle on the front, and only while the cloud is the cover (object property "cover_w" over a half)"""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def math_(op, a, c):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "GEOMETRY", "cv"
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(at.outputs["Vector"], xyz.inputs[0])
    inside = None
    for ex, ez in CS.EYES:
        dx, dz = math_("SUBTRACT", xyz.outputs[0], ex), math_("SUBTRACT", xyz.outputs[2], ez)
        d2 = math_("ADD", math_("MULTIPLY", dx, dx), math_("MULTIPLY", dz, dz))
        one = math_("LESS_THAN", d2, (CS.EYE_R + 0.02) ** 2)
        inside = one if inside is None else math_("ADD", inside, one)
    ow = nt.nodes.new("ShaderNodeAttribute")
    ow.attribute_type, ow.attribute_name = "OBJECT", "cover_w"
    hole = math_("MULTIPLY", math_("MULTIPLY", inside, math_("GREATER_THAN", xyz.outputs[1], CS.SHAPES["cover"][0][1] + 0.3)),
                 math_("GREATER_THAN", ow.outputs["Fac"], 0.5))
    nt.links.new(math_("SUBTRACT", 1.0, hole), b.inputs["Alpha"])
    m.surface_render_method = "DITHERED"


def mats():
    if not _M:
        _M["white"] = _mat("lc_cloud", (0.80, 0.84, 0.90), emit=0.45)
        _round_holes(_M["white"])
        _M["hole"] = _mat("lc_hole", (1, 1, 1), alpha=0.0)
    return _M["white"], _M["hole"]


def mesh(name, P, faces, materials, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P], [], [tuple(int(v) for v in f) for f in faces])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.rotation_mode = "XYZ"
    return ob


def little(parent=None, name="little_cloud"):
    dirs, faces = _dirs()
    P = {k: CS.shape(dirs, k) for k in CS.SHAPES}
    P["tiptoe"] = CS.tiptoe(P["normal"])
    holes = CS.holes(dirs)
    nb = {}
    for q in faces:
        for a, b in zip(q, np.roll(q, 1)):
            nb.setdefault(int(a), set()).add(int(b))
            nb.setdefault(int(b), set()).add(int(a))
    for (patch, mid), (ex, ez) in zip(holes, CS.EYES):                 # a round rim: the outermost points of a patch go onto the circle
        ps = set(int(v) for v in patch)
        for v in ps:
            if not nb[v] <= ps:
                d = P["cover"][v, [0, 2]] - (ex, ez)
                P["cover"][v, [0, 2]] = (ex, ez) + d / max(np.linalg.norm(d), 1e-6) * CS.EYE_R
    inside = np.zeros(len(dirs), bool)
    for patch, mid in holes:                                           # (in every other shape a hole is one point)
        inside[patch] = True
        for k in P:
            if k != "cover":
                P[k][patch] = P[k][mid]
    cv = P["cover"].copy()
    ob = mesh(name, P["normal"], faces, list(mats()), parent)
    ob.data.attributes.new("cv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", cv.ravel())
    ob["cover_w"] = 0.0
    ob.data.polygons.foreach_set("material_index", [1 if inside[list(f)].all() else 0 for f in faces])
    ob.shape_key_add(name="Basis")
    for k in KEYS:
        ob.shape_key_add(name=k).data.foreach_set("co", P[k].ravel())
    return ob


def pose(ob, frame, weights=None):
    for k in ob.data.shape_keys.key_blocks[1:]:
        k.value = float((weights or {}).get(k.name, 0.0))
        k.keyframe_insert("value", frame=frame)
    ob["cover_w"] = float((weights or {}).get("cover", 0.0))
    ob.keyframe_insert('["cover_w"]', frame=frame)


def big(parent=None):
    dirs, faces = _dirs()
    low = CS.big_low(dirs)[0]
    return [mesh("big_cloud_%d" % j, CS.big(dirs, j) - (0, 0, low), faces, [mats()[0]], parent) for j in range(len(CS.BIG))]
