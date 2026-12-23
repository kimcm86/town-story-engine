"""Kids effects drawn in Blender (2026-12-22). Called from render/sets.py build_effects.

    splash(e, f0, fps, rng)     puddle jump: a little crown of translucent light-blue drops that rise and fall on
                                arcs, a low water sheet that opens under them, tiny droplets, a wide first ripple
                                and a second small ripple a moment later.

    grass_bits(e, f0, fps, rng) a "dust" effect on grass (sets.ground_kind): a few small flat blades that hop up and
                                out from the foot and tumble down again. No cloud: grass makes no dust.

Materials are DITHERED (never BLENDED: studio lesson 24, blended is slow without a graphics card).
"""
import math

import bmesh
import bpy
from mathutils import Vector

_M = {}


def _water(name, color, alpha, emit=0.35, rough=0.12):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = tuple(int(color[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    c = tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)
    b.inputs["Base Color"].default_value = c + (1.0,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    try:
        b.inputs["Specular IOR Level"].default_value = 0.8
    except KeyError:
        pass
    b.inputs["Emission Color"].default_value = c + (1.0,)
    b.inputs["Emission Strength"].default_value = emit
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    m["no_haze"] = True
    _M[name] = m
    return m


def _life(ob, f0, f1):
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=max(0, f0 - 1))
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f0)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=f1 + 1)


def _drop_mesh():
    """A teardrop along +z (round bottom, pointed top), unit size."""
    me = bpy.data.meshes.get("kid_drop")
    if me:
        return me
    me = bpy.data.meshes.new("kid_drop")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
    for v in bm.verts:
        if v.co.z > 0:
            k = v.co.z
            v.co.x *= 1 - 0.75 * k * k
            v.co.y *= 1 - 0.75 * k * k
            v.co.z *= 1.9
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _sheet_mesh(n=10):
    """The crown's water sheet: an open ring wall that flares outward, its top edge cut into `n` soft points."""
    me = bpy.data.meshes.get("kid_crown")
    if me:
        return me
    me = bpy.data.meshes.new("kid_crown")
    seg = n * 6
    vs, fs = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        tip = 0.72 + 0.28 * (0.5 + 0.5 * math.cos(n * a))        # scalloped top edge
        vs.append((0.78 * math.cos(a), 0.78 * math.sin(a), 0.0))
        vs.append((0.92 * math.cos(a), 0.92 * math.sin(a), 0.5 * tip))
        vs.append((1.12 * math.cos(a), 1.12 * math.sin(a), tip))
    for i in range(seg):
        j = (i + 1) % seg
        fs.append((3 * i, 3 * j, 3 * j + 1, 3 * i + 1))
        fs.append((3 * i + 1, 3 * j + 1, 3 * j + 2, 3 * i + 2))
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    return me


def _add(me, mat):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if not me.materials:
        me.materials.append(mat)
    ob.visible_shadow = False
    return ob


def splash(e, f0, fps, rng):
    n = max(8, int(e.get("n", 14)))
    spread, hgt = e.get("spread", 2.6), e.get("height", 2.4)
    dur = max(8, int(round(e.get("dur", 0.7) * fps)))
    pos = Vector(e["pos"])
    drop_m = _water("kid_water_drop", e.get("color", "#6cc2f7"), 0.8, emit=0.3)
    sheet_m = _water("kid_water_sheet", "#7fcdf8", 0.5, emit=0.3)
    ring_m = _water("kid_water_ring", "#d6f1ff", 0.9, emit=0.5, rough=0.3)
    dm = _drop_mesh()
    # ---- the crown: a ring of drops thrown up and out, every other one higher; a second, smaller ring inside
    crown = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.12, 0.12)
        big = i % 2 == 0
        crown.append((a, spread * rng.uniform(0.72, 0.85) * (1.0 if big else 0.8),
                      hgt * (rng.uniform(0.8, 1.0) if big else rng.uniform(0.45, 0.6)),
                      rng.uniform(0.25, 0.32) if big else rng.uniform(0.16, 0.21), 0, int(dur * rng.uniform(0.8, 1.0))))
    for i in range(max(5, n // 2)):
        a = 2 * math.pi * (i + 0.5) / max(5, n // 2) + rng.uniform(-0.3, 0.3)
        crown.append((a, spread * rng.uniform(0.3, 0.42), hgt * rng.uniform(0.3, 0.5), rng.uniform(0.13, 0.17),
                      max(2, dur // 5), int(dur * 0.6)))
    for i in range(n):                                             # tiny fast droplets
        a = 2 * math.pi * rng.random()
        crown.append((a, spread * rng.uniform(0.9, 1.3), hgt * rng.uniform(0.25, 0.7), rng.uniform(0.07, 0.11), 0,
                      int(dur * rng.uniform(0.55, 0.8))))
    for a, out, top, sz, delay, life in crown:
        ob = _add(dm, drop_m)
        fs = f0 + delay
        _life(ob, fs, fs + life)
        prev = None
        for f in range(fs, fs + life + 1):
            u = (f - fs) / life
            r_ = 1.0 + out * u                                      # starts outside the feet, not on the body
            p = pos + Vector((math.cos(a) * r_, math.sin(a) * r_, top * 4 * u * (1 - u) + 0.08))
            ob.location = p
            vz = top * 4 * (1 - 2 * u)                              # the point of the drop trails behind it
            tilt = math.atan2(out, vz if abs(vz) > 1e-6 else 1e-6)
            ob.rotation_euler = (0, tilt if vz > 0 else tilt - math.pi, a)
            s_ = sz * (0.5 + 0.5 * min(1.0, u / 0.12)) * (1.0 if u < 0.75 else max(0.2, 1 - (u - 0.75) / 0.25))
            ob.scale = (s_, s_, s_)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
            prev = p
    # ---- the water sheet under the crown: opens fast, stands for a moment, sinks back
    ob = _add(_sheet_mesh(), sheet_m)
    ob.location = pos + Vector((0, 0, 0.04))
    life = max(6, int(dur * 0.55))
    _life(ob, f0, f0 + life)
    for f in range(f0, f0 + life + 1):
        u = (f - f0) / life
        r_ = 0.95 + 0.75 * spread * 0.5 * (1 - (1 - u) ** 2)
        h_ = hgt * 0.42 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8
        ob.scale = (r_, r_, max(0.02, h_))
        ob.keyframe_insert("scale", frame=f)
    # ---- ripples: one wide ring at once, a second small one a moment later
    for j, (delay, reach, thick) in enumerate(((0, 1.05, 0.05), (max(3, int(0.28 * fps)), 0.6, 0.04))):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=thick, major_segments=44, minor_segments=6)
        ob = bpy.context.object
        ob.data.materials.append(ring_m)
        ob.visible_shadow = False
        ob.location = pos + Vector((0, 0, 0.035))
        fs = f0 + delay
        life = int(dur * (1.0 if j == 0 else 0.8))
        _life(ob, fs, fs + life)
        for f in range(fs, fs + life + 1):
            u = (f - fs) / life
            r_ = 0.45 + spread * reach * (1 - (1 - u) ** 2.2)
            ob.scale = (r_, r_, max(0.05, 1.5 * (1 - u)))
            ob.keyframe_insert("scale", frame=f)


def _blade_mesh():
    """A small flat grass blade (a leaf shape lying in x-y, 1 long)."""
    me = bpy.data.meshes.get("kid_blade")
    if me:
        return me
    me = bpy.data.meshes.new("kid_blade")
    v = [(-0.5, 0.0, 0.0), (-0.2, 0.13, 0.02), (0.2, 0.11, 0.03), (0.5, 0.0, 0.0), (0.2, -0.11, 0.03), (-0.2, -0.13, 0.02)]
    me.from_pydata(v, [], [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4)])
    for p in me.polygons:
        p.use_smooth = True
    return me


def grass_bits(e, f0, fps, rng, far=1.0):
    """Dust on grass. A running step: 2-3 small blades (never bigger than a toe). A LANDING (n >= 5): 7-8 broad
    blades about a hand long, darker and lighter than the lawn, thrown knee-high in a ring, so the landing reads at
    phone size. Little arcs, tumbling, gone in about half a second. No cloud. far: the camera's distance / 10
    (1 .. 2.2): in a wide shot the blades are that much bigger, or the landing shows nothing (2026-12-23). The
    blades start AT the feet, all round, and stay below the knee."""
    import sets as S
    land = e.get("n", 7) >= 5
    n = max(9, min(10, int(e.get("n", 7)) + 1)) if land else max(2, min(3, int(round(e.get("n", 7) * 0.5))))
    far = max(1.0, min(2.2, far)) if land else 1.0
    big = (1.35 * far if land else 1.0) * max(0.6, min(1.3, e.get("size", 0.55) / 0.45))
    wide = 1.7 if land else 1.0
    spread = e.get("spread", 2.0) * (0.8 if land else 0.55)
    dur = max(5, int(round(min(e.get("dur", 0.45) * (1.3 if land else 1.0), 0.6) * fps)))
    mats = []
    for nm, col in (("kid_bit_c", "#3f9c50"), ("kid_bit_d", "#e4f7a8")) if land else (("kid_bit_a", "#8fd47e"), ("kid_bit_b", "#b4e58e")):
        m = bpy.data.materials.get(nm) or S.mat(nm, col, 0.9, emit=0.15)
        m["no_haze"] = True
        mats.append(m)
    for i in range(n):
        ob = bpy.data.objects.new("grass_bit", _blade_mesh().copy())
        ob.data.materials.append(mats[i % 2])
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False
        a = 2 * math.pi * i / n + rng.uniform(-0.25, 0.25) if land else 2 * math.pi * i / n + rng.uniform(-0.6, 0.6)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        p0 = Vector(e["pos"]) + d * (0.75 if land else 0.35) + Vector((0, 0, 0.12))     # just outside the two feet
        reach, top = spread * rng.uniform(0.5, 1.0), rng.uniform(0.3, 0.7) * far ** 0.5 if land else rng.uniform(0.45, 0.95) * big
        ln = rng.uniform(0.26, 0.4) * big
        r0 = Vector((rng.uniform(0, 6.3), rng.uniform(0, 6.3), a))
        spin = Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(-5, 5)))
        _life(ob, f0, f0 + dur)
        for f in range(f0, f0 + dur + 1):
            u = (f - f0) / dur
            ob.location = p0 + d * reach * (1 - (1 - u) ** 2) + Vector((0, 0, top * 4 * u * (1 - u)))
            ob.rotation_euler = tuple(r0 + spin * u)
            s = ln * min(1.0, 0.4 + u / 0.15 * 0.6) * (1.0 if u < 0.7 else max(0.0, (1 - u) / 0.3))
            ob.scale = (s, s * wide, s)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
