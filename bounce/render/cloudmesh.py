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


INK = (0.07, 0.09, 0.20)          # the face's lines: a deep blue, not black
IRIS = ((0.50, 0.42, 0.92), (0.16, 0.62, 0.80), (0.07, 0.09, 0.20))     # the round eyes' colours: violet (kind 0), sea green-blue (kind 1)
KIND = 2        # the eyes every cloud gets unless told otherwise. 2 = the look of the sheet the CEO saw (29 Dec): tall deep blue
#                 eyes with one glint, no brows. 0, 1 = the round eyes with iris, shine and brows (little_cloud-face-sheet-round.jpg),
#                 ready in case the copyright check asks for them: change this one number.


def _face(m):
    """The clouds' face, drawn in the surface itself, so it lies on the cloud from every angle and bends with every shape.
    Seen from the front (object x, z), only on skin that faces the front. All of it is steered by properties of the object
    (see face()). Our own design, like our friends' eyes: ROUND eyes with a coloured iris, a dark pupil and two shines, set
    high; small brows; a tiny smile. Kind 0: a white eye with a thin rim and the iris in it; kind 1: one big iris, no white.
    Never: tall black oval eyes, a blowing mouth, puffed cheeks, marks under the eyes."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def M(op, a, c=0.0, d=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, c) if d is None else (a, c, d)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def P(name):
        n = nt.nodes.new("ShaderNodeAttribute")
        n.attribute_type, n.attribute_name = "OBJECT", name
        return n.outputs["Fac"]
    sq = lambda a: M("MULTIPLY", a, a)                                       # noqa: E731
    both = lambda a, c: M("MULTIPLY", a, c)                                  # noqa: E731
    either = lambda a, c: M("MAXIMUM", a, c)                                 # noqa: E731
    inv = lambda a: M("SUBTRACT", 1.0, a)                                    # noqa: E731
    dist = lambda du, dv: M("SQRT", M("ADD", sq(du), sq(dv)))               # noqa: E731
    lt, gt = (lambda a, c: M("LESS_THAN", a, c)), (lambda a, c: M("GREATER_THAN", a, c))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], xyz.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "OBJECT"
    nt.links.new(geo.outputs["Normal"], vt.inputs[0])
    nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vt.outputs[0], nrm.inputs[0])
    s = M("MAXIMUM", P("face_s"), 0.01)
    u = M("DIVIDE", M("SUBTRACT", xyz.outputs[0], P("face_x")), s)
    v = M("DIVIDE", M("SUBTRACT", xyz.outputs[2], P("face_z")), s)
    oh, lid, sleep, kind = P("oh"), P("lid"), P("sleep"), P("eye_kind")
    k0, k2 = lt(kind, 0.5), gt(kind, 1.5)
    rnd = lt(kind, 1.5)
    E, MZ, R = 0.30, -0.27, 0.10                                             # eyes apart (half), mouth under the eyes, the smile's circle
    au = M("SUBTRACT", M("ABSOLUTE", u), E)                                  # (the eyes' own place: the same for both eyes)
    is_open = gt(lid, 0.5)
    d_eye = dist(au, v)
    RE = M("MULTIPLY_ADD", oh, 0.010, 0.118)                                 # the white eye (kind 0), a little wider in a surprise
    white = both(both(lt(d_eye, RE), is_open), k0)
    rim = both(both(lt(M("ABSOLUTE", M("SUBTRACT", d_eye, RE)), 0.011), is_open), k0)
    iris = pupil = shine = irim = None
    for sd in (-1.0, 1.0):                                                   # the iris looks about inside the eye
        iu = M("SUBTRACT", M("SUBTRACT", u, sd * E), M("MULTIPLY", P("look_x"), 0.030))
        iv = M("SUBTRACT", v, M("MULTIPLY", P("look_y"), 0.026))
        d = dist(iu, iv)
        ri = M("MULTIPLY_ADD", kind, 0.018, 0.092)                           # kind 1: one big iris
        one = (lt(d, ri), lt(M("ABSOLUTE", M("SUBTRACT", d, ri)), M("MULTIPLY_ADD", kind, 0.005, 0.005)), lt(d, M("MULTIPLY_ADD", kind, 0.010, 0.040)),
               either(lt(dist(M("ADD", iu, 0.030), M("SUBTRACT", iv, 0.034)), 0.026), lt(dist(M("SUBTRACT", iu, 0.030), M("ADD", iv, 0.030)), 0.012)))
        iris, irim, pupil, shine = [o if w is None else either(w, o) for w, o in zip((iris, irim, pupil, shine), one)]
    iris, irim, pupil, shine = [both(both(w, is_open), rnd) for w in (iris, irim, pupil, shine)]
    # kind 2: two tall eyes in the lines' deep blue with one glint each, a little further apart
    ou, ov = M("SUBTRACT", u, M("MULTIPLY", P("look_x"), 0.04)), M("SUBTRACT", v, M("MULTIPLY", P("look_y"), 0.03))
    oau = M("SUBTRACT", M("ABSOLUTE", ou), E + 0.02)
    rx, ry = M("MULTIPLY_ADD", oh, 0.012, 0.085), M("MULTIPLY_ADD", oh, 0.022, 0.125)
    oval = both(both(lt(M("ADD", sq(M("DIVIDE", oau, rx)), sq(M("DIVIDE", ov, ry))), 1.0), is_open), k2)
    for gx in (E + 0.02 - 0.030, -E - 0.02 - 0.030):
        shine = either(shine, both(both(lt(dist(M("SUBTRACT", ou, gx), M("SUBTRACT", ov, 0.050)), 0.030), is_open), k2))

    def arc(du, dv, r, th, upper, cut=0.012):                                # half a ring round (du, dv) = (0, 0)
        ring = lt(M("ABSOLUTE", M("SUBTRACT", dist(du, dv), r)), th)
        return both(ring, gt(dv, cut) if upper else lt(dv, -cut))
    happy = both(arc(au, M("ADD", v, 0.035), 0.085, 0.016, True), both(inv(is_open), inv(sleep)))
    sleepy = both(arc(au, M("SUBTRACT", v, 0.045), 0.085, 0.016, False), sleep)
    brow = arc(au, M("SUBTRACT", v, M("MULTIPLY_ADD", oh, 0.030, 0.075)), 0.130, 0.013, True, cut=0.112)      # a small brow over each eye
    brow = both(brow, rnd)
    mv = M("SUBTRACT", v, MZ + R)
    smile = both(both(arc(u, mv, R, 0.014, False), lt(M("ABSOLUTE", u), 0.078)), lt(oh, 0.5))
    # a small surprise: a small open mouth with a flat top, wider than high. NOT a round blowing mouth, no puffed cheeks
    # (this cloud never blows: only the friends' breath lifts it)
    top = M("SUBTRACT", v, MZ + 0.085)
    o_ = both(both(lt(M("ADD", sq(M("DIVIDE", u, 0.060)), sq(M("DIVIDE", top, 0.070))), 1.0), lt(top, 0.0)), rnd)
    # kind 2 (final): the small round mouth of the sheet. ONLY for a short surprise (S02); never while a breath is on screen
    o_ = either(o_, both(lt(M("ADD", sq(M("DIVIDE", u, 0.040)), sq(M("DIVIDE", M("SUBTRACT", v, MZ + 0.035), 0.050))), 1.0), k2))
    o_ = both(o_, gt(oh, 0.5))
    ink = either(either(either(rim, irim), either(either(pupil, oval), happy)), either(either(sleepy, brow), either(smile, o_)))
    here = both(both(gt(P("face_on"), 0.5), lt(P("cover_w"), 0.5)), both(gt(nrm.outputs[1], 0.05), gt(xyz.outputs[1], P("face_y"))))
    col = tuple(b.inputs["Base Color"].default_value)
    ic = nt.nodes.new("ShaderNodeCombineColor")
    for i, k in enumerate(("iris_r", "iris_g", "iris_b")):
        nt.links.new(P(k), ic.inputs[i])
    last = None
    for mask, c in ((white, (1.0, 1.0, 1.0, 1.0)), (iris, ic.outputs[0]), (ink, INK + (1.0,)), (shine, (1.0, 1.0, 1.0, 1.0))):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(both(mask, here), mx.inputs[0])
        if last is None:
            mx.inputs[6].default_value = col
        else:
            nt.links.new(last, mx.inputs[6])
        if isinstance(c, tuple):
            mx.inputs[7].default_value = c
        else:
            nt.links.new(c, mx.inputs[7])
        last = mx.outputs[2]
    nt.links.new(last, b.inputs["Base Color"])
    nt.links.new(last, b.inputs["Emission Color"])


def face(ob, frame=None, look=(0.0, 0.0), lid=1.0, oh=0.0, sleep=0.0, on=True, at=None, kind=None):
    """the face of a cloud on one frame. look: -1..1 right, up; lid 1 = eyes open, 0 = closed and happy; oh 1 = a small
    surprise (wider eyes, a small open mouth with a flat top; never a blowing mouth); sleep 1 = the family's sleepy eyes. at = (x, eye height z, y, size): where
    it lies (the little cloud's own place follows its shape: pose() sets it)"""
    vals = dict(face_on=1.0 if on else 0.0, look_x=look[0], look_y=look[1], lid=lid, oh=oh, sleep=sleep)
    if at is not None:
        vals.update(face_x=at[0], face_z=at[1], face_y=at[2], face_s=at[3])
    if kind is not None or "eye_kind" not in ob:                     # which of the two eye designs (0 or 1) and its colour
        kind = KIND if kind is None else int(kind)
        vals.update(eye_kind=kind, iris_r=IRIS[kind][0], iris_g=IRIS[kind][1], iris_b=IRIS[kind][2])
    for k, v in vals.items():
        ob[k] = float(v)
        if frame is not None:
            ob.keyframe_insert('["%s"]' % k, frame=frame)


def mats():
    if not _M:
        _M["white"] = _mat("lc_cloud", (0.80, 0.84, 0.90), emit=0.45)
        _face(_M["white"])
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


def little(parent=None, name="little_cloud", eye_holes=True):
    """eye_holes=False: for shots in which it never covers Pipo (a closed hole leaves a small star in the surface)"""
    dirs, faces = _dirs()
    P = {k: CS.shape(dirs, k) for k in CS.SHAPES}
    P["tiptoe"] = CS.tiptoe(P["normal"])
    holes = CS.holes(dirs) if eye_holes else []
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
    cut = []                                                           # a square with one corner outside the hole is cut in two, or the rim gets teeth
    for f in faces:
        f = [int(v) for v in f]
        out = [i for i, v in enumerate(f) if not inside[v]]
        if len(f) == 4 and len(out) == 1:
            f = f[out[0]:] + f[:out[0]]
            cut += [(f[0], f[1], f[3]), (f[1], f[2], f[3])]
        else:
            cut.append(tuple(f))
    faces = cut
    cv = P["cover"].copy()
    ob = mesh(name, P["normal"], faces, list(mats()), parent)
    ob.data.attributes.new("cv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", cv.ravel())
    ob["cover_w"], ob["holes"] = 0.0, bool(eye_holes)
    face(ob, on=False, at=(0.0,) + CS.FACE["normal"][:1] + (CS.FACE["normal"][2], CS.FACE["normal"][1]))
    ob.data.polygons.foreach_set("material_index", [1 if inside[list(f)].all() else 0 for f in faces])
    ob.shape_key_add(name="Basis")
    for k in KEYS:
        ob.shape_key_add(name=k).data.foreach_set("co", P[k].ravel())
    return ob


def pose(ob, frame, weights=None):
    for k in ob.data.shape_keys.key_blocks[1:]:
        k.value = float((weights or {}).get(k.name, 0.0))
        k.keyframe_insert("value", frame=frame)
    w = weights or {}
    ob["cover_w"] = float(w.get("cover", 0.0)) if ob.get("holes", True) else 0.0
    rest = max(0.0, 1.0 - sum(w.get(k, 0.0) for k in CS.FACE))                       # where the face lies in this mix of shapes
    fz, fs, fy = (sum(w.get(k, rest if k == "normal" else 0.0) * CS.FACE[k][i] for k in CS.FACE) / max(1e-6, rest + sum(w.get(k, 0.0) for k in CS.FACE if k != "normal"))
                  for i in range(3))
    ob["face_z"], ob["face_s"], ob["face_y"] = fz, fs, fy
    for k in ("cover_w", "face_z", "face_s", "face_y"):
        ob.keyframe_insert('["%s"]' % k, frame=frame)


def big(parent=None, faces=False, kind=None):
    """faces=True: each sleeps with a smile on its biggest lobe (the little one's family)"""
    dirs, fq = _dirs()
    low = CS.big_low(dirs)[0]
    out = []
    for j, (off, balls) in enumerate(CS.BIG):
        ob = mesh("big_cloud_%d" % j, CS.big(dirs, j) - (0, 0, low), fq, [mats()[0]], parent)
        if faces:
            x, y, z, r = max(balls, key=lambda q: q[3] - 0.4 * abs(q[1]) - (9 if q[1] < -0.2 else 0))
            awake = False                                  # the whole family asleep and smiling, as on the sheet
            face(ob, lid=1.0 if awake else 0.0, sleep=0.0 if awake else 1.0, look=(0.0, -1.0), kind=kind, at=(off[0] + x, off[2] + z - low + 0.12 * r, off[1] + y + 0.25 * r, r * 1.05))
        out.append(ob)
    return out
