"""Screen effects for the bounce renderer (Blender side): weather that fills the camera's view. 효과제작팀 2026-12-21.

    snow   big round soft flakes drifting down with a slow sway
    rain   short soft pastel streaks + small ripple rings on the ground where drops land

Used from plan.json per beat ("fx": [{"type": "snow", "amount": "light"}], see STORY_PIPELINE "Screen effects")
or from a scene script (core/fx.py: fx.add(S, "snow")). They arrive here as bake["effects"] entries with
kind "snow" | "rain": dict(t, dur, amount, abs0, seed, ground).

How it works (no physics, nothing baked, nothing simulated):
  - Every particle is a fixed point of a seeded lattice that repeats through the whole world (period P per
    layer) and moves as a pure function of the ABSOLUTE story time (abs0 = the beat's start in the video). So
    two beats rendered in separate Blender runs show the same snowfall, and re-rendering gives the same picture.
  - On every frame the lattice copy around the camera's view is taken and only the points inside the view volume
    are drawn (3 depth layers: near / mid / far, each its own size, count and fall speed). Everything else is
    collapsed to a point: nothing exists outside the picture.
  - Faces stay clear: a particle between the camera and a friend's head shrinks smoothly to nothing as it gets
    near the head on screen (bake frames carry "heads"; core/anim.py Scene.bake writes them when fx is used).
  - Particles are camera-facing quads of ONE mesh per layer (numpy writes the corners each frame): about 1 ms per
    frame. Soft round edges come from the material (alpha falls off from the quad's centre); no textures.
  - Kids rules: no lightning, no flashing, no darkening. Sizes change smoothly (fade in/out 0.6 s when an effect
    starts or stops in the middle of a beat), nothing pops.
"""
import math

import bpy
import numpy as np

KINDS = ("snow", "rain")

# layer: (d0, d1) = depth range from the camera in studs; n = how many are in view on average ("light");
# r = flake radius / streak half width (studs); v = fall speed (studs / s)
SNOW = dict(
    layers=[dict(d=(6.0, 11.0), n=5, r=0.15, v=2.3),
            dict(d=(11.0, 21.0), n=15, r=0.19, v=1.9),
            dict(d=(21.0, 42.0), n=30, r=0.25, v=1.6)],
    amount=dict(light=1.0, medium=2.0),
    core="#ffffff", rim="#cfe2ff", alpha=0.95, strength=1.0)
RAIN = dict(
    layers=[dict(d=(6.0, 11.0), n=7, r=0.035, v=13.0, length=0.45),
            dict(d=(11.0, 21.0), n=20, r=0.055, v=11.0, length=0.65),
            dict(d=(21.0, 42.0), n=38, r=0.085, v=9.5, length=0.9)],
    amount=dict(light=1.0, medium=1.8),
    core="#e3f1ff", rim="#a9d0ff", alpha=0.8, strength=1.0,
    slant=(0.12, 0.05),                 # the drops lean a little (x, y per unit of fall): a soft breeze
    ripples=dict(n=36, area=22.0, life=0.6, every=1.1, r0=0.15, r1=0.85, width=0.13, seg=16,
                 color="#f3faff", alpha=0.85))
FOV_MAX = 80.0          # the widest lens the lattice is sized for (shots use 50; low "ground" shots 72): the repeat box
                        # must be bigger than the view at this angle, or pieces pop at the box's edge inside the picture
FOV_REF = 50.0          # the counts and sizes above are for this vertical field of view (the usual shot); wider
                        # shots thin the lattice and grow the pieces so the picture keeps the same amount and size
METHOD = "dithered"
FADE = 0.6              # seconds to grow in / shrink out when an effect starts or stops inside a beat
HEAD_R = 2.0            # studs around a head centre that stay clear (kids heads are about 1.5 wide each way)

_FX = []                # built effects (see build)


def _hex(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c] + [1.0]


def _method(m):
    """How the see-through edge is drawn. FX_METHOD=blended|dithered (test knob; the default is the measured
    cheaper one on this CPU-only machine, see studio/reviews/asset-build-fx.md)."""
    import os
    try:
        m.surface_render_method = "BLENDED" if os.environ.get("FX_METHOD", METHOD) == "blended" else "DITHERED"
    except Exception:
        pass


def _soft_mat(name, core, rim, alpha, strength, streak=False):
    """Emission with a soft edge: alpha falls from the quad's centre (uv 0.5, 0.5) to nothing at its border."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links.new
    out = N.new("ShaderNodeOutputMaterial")
    uv = N.new("ShaderNodeUVMap")
    sub = N.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    L(uv.outputs[0], sub.inputs[0])
    ln = N.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L(sub.outputs[0], ln.inputs[0])
    mr = N.new("ShaderNodeMapRange")                 # distance 0.5 (edge) -> 0, inside -> 1, smooth
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 0.5
    mr.inputs["From Max"].default_value = 0.4 if streak else 0.36      # mostly solid, a soft rim
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    L(ln.outputs["Value"], mr.inputs["Value"])
    col = N.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[6].default_value = _hex(rim)
    col.inputs[7].default_value = _hex(core)
    L(mr.outputs["Result"], col.inputs[0])
    em = N.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    L(col.outputs[2], em.inputs["Color"])
    al = N.new("ShaderNodeMath")
    al.operation = "MULTIPLY"
    al.inputs[1].default_value = alpha
    L(mr.outputs["Result"], al.inputs[0])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    L(al.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    _method(m)
    m["no_haze"] = True
    return m


def _flat_mat(name, color, alpha):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links.new
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = _hex(color)
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    _method(m)
    m["no_haze"] = True
    return m


def _quad_mesh(name, n, material):
    """n separate quads (4 verts each, uv 0..1), all at the origin until the first update."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0.0, 0.0, 0.0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype=np.float32), n))
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob


def _ring_mesh(name, n, seg, material):
    me = bpy.data.meshes.new(name)
    faces = []
    for i in range(n):
        b = i * 2 * seg
        for j in range(seg):
            k = (j + 1) % seg
            faces.append((b + 2 * j, b + 2 * k, b + 2 * k + 1, b + 2 * j + 1))
    me.from_pydata([(0.0, 0.0, 0.0)] * (2 * seg * n), [], faces)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob


def _slab_volume(d0, d1, aspect):
    k = (2 * math.tan(math.radians(FOV_REF) / 2)) ** 2 * aspect
    return k * (d1 ** 3 - d0 ** 3) / 3.0


def _hash01(a, b, salt):
    """Deterministic 0..1 numbers from two integer arrays (ripple slot, cycle)."""
    x = (a.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15) + b.astype(np.uint64) * np.uint64(0xC2B2AE3D27D4EB4F)
         + np.uint64(salt) * np.uint64(0x165667B19E3779F9))
    x ^= x >> np.uint64(31)
    x *= np.uint64(0xBF58476D1CE4E5B9)
    x ^= x >> np.uint64(29)
    x *= np.uint64(0x94D049BB133111EB)
    x ^= x >> np.uint64(32)
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def build(data):
    """Make the meshes for every snow / rain effect in the bake (called once from sets.build_effects)."""
    scn = bpy.context.scene
    aspect = scn.render.resolution_x / float(scn.render.resolution_y)
    for k, e in enumerate(data.get("effects", [])):
        kind = e.get("kind")
        if kind not in KINDS:
            continue
        spec = SNOW if kind == "snow" else RAIN
        mult = spec["amount"].get(e.get("amount", "light"), 1.0)
        seed = int(e.get("seed", 7))
        mat = _soft_mat("fx_" + kind, spec["core"], spec["rim"], spec["alpha"], spec["strength"], streak=kind == "rain")
        layers = []
        for li, ly in enumerate(spec["layers"]):
            d0, d1 = ly["d"]
            # lattice period: bigger than the view slab even at FOV_MAX. One fixed size for every beat (it must not
            # depend on this beat's cameras, or two beats would show two different snowfalls)
            P = d1 * max(1.3, 1.45 * math.tan(math.radians(FOV_MAX) / 2) / math.tan(math.radians(FOV_REF) / 2))
            n = max(4, int(round(ly["n"] * mult * P ** 3 / _slab_volume(d0, d1, aspect))))
            rng = np.random.default_rng([seed, li, 1 if kind == "snow" else 2])
            layers.append(dict(
                ob=_quad_mesh("fx_%s_%d_%d" % (kind, k, li), n, mat), n=n, P=P, d0=d0, d1=d1, v=ly["v"], r=ly["r"],
                length=ly.get("length", 0.0), base=rng.random((n, 3)) * P, size=0.75 + 0.5 * rng.random(n),
                ph=rng.random((n, 2)) * 2 * math.pi, rank=rng.random(n), fq=0.5 + 0.5 * rng.random((n, 2)), sp=0.85 + 0.3 * rng.random(n)))
        fx = dict(kind=kind, e=e, layers=layers, abs0=float(e.get("abs0", 0.0)), spec=spec)
        rp = spec.get("ripples")
        if rp and e.get("ripples", True):
            n = int(round(rp["n"] * mult))
            rng = np.random.default_rng([seed, 99])
            fx["rip"] = dict(ob=_ring_mesh("fx_ripple_%d" % k, n, rp["seg"], _flat_mat("fx_ripple", rp["color"], rp["alpha"])),
                             n=n, phase=rng.random(n) * rp["every"], slot=np.arange(n), z=float(e.get("ground", 0.0)) + 0.05)
        _FX.append(fx)
    return len(_FX)


def _dry_boxes():
    """Boxes (x0, y0, z0, x1, y1, z1) where no snow or rain is drawn: a saved set may have DRY = [...] (kids_meadow_rain: the porch)."""
    import sets
    return getattr(sets._SET_MOD, "DRY", None) or ()


def _gain(e, t, dur_all):
    """0..1 size factor: grows in / shrinks out over FADE when the effect starts or stops inside the beat."""
    t0 = float(e.get("t", 0.0))
    t1 = t0 + float(e["dur"]) if e.get("dur") is not None else None
    g = 1.0
    if t0 > 0.07:                                  # a start / stop within a frame or two of a cut is the cut itself
        g = min(g, max(0.0, (t - t0) / FADE))
    if t1 is not None and t1 < dur_all - 0.07:
        g = min(g, max(0.0, (t1 - t) / FADE))
    g = max(0.0, min(1.0, g))
    return g * g * (3 - 2 * g)


def _smooth(lo, hi, x):
    u = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def update(frame, data, fr):
    """Move every effect to this frame (called from sets.update_effects on every frame change)."""
    if not _FX:
        return
    fps = data["fps"]
    t = (frame - 1) / fps
    dur_all = len(data["frames"]) / fps
    c = fr["cam"]
    pos = np.array(c["pos"], dtype=np.float64)
    fwd = np.array(c["target"], dtype=np.float64) - pos       # same basis as camera/shots.py _basis
    fwd /= max(1e-9, np.linalg.norm(fwd))
    right = np.cross(fwd, (0.0, 0.0, 1.0))
    right = right / np.linalg.norm(right) if np.linalg.norm(right) > 1e-6 else np.array((1.0, 0.0, 0.0))
    up = np.cross(right, fwd)
    if c.get("roll"):
        cr, sr = math.cos(math.radians(c["roll"])), math.sin(math.radians(c["roll"]))
        right, up = cr * right + sr * up, -sr * right + cr * up
    scn = bpy.context.scene
    aspect = scn.render.resolution_x / float(scn.render.resolution_y)
    th = 2 * math.tan(math.radians(c["fov"]) / 2)          # frame height per stud of depth
    sx, sy = c.get("sx", 0.0), c.get("sy", 0.0)
    wide = math.tan(math.radians(c["fov"]) / 2) / math.tan(math.radians(FOV_REF) / 2)
    keep = min(1.0, 1.0 / (wide * wide))                   # wide lens: show this share of the lattice ...
    grow = max(0.8, min(1.7, wide))                        # ... and draw the pieces this much bigger
    heads = []
    for h in (fr.get("heads") or {}).values():             # head centres -> screen position, depth, radius
        rel = np.array(h, dtype=np.float64) - pos
        z = float(rel @ fwd)
        if z > 0.5:
            heads.append((float(rel @ right) / (z * th) - sx, float(rel @ up) / (z * th) - sy, z, HEAD_R / (z * th)))
    for fx in _FX:
        e, spec = fx["e"], fx["spec"]
        g = _gain(e, t, dur_all)
        ta = fx["abs0"] + t
        for ly in fx["layers"]:
            n, P = ly["n"], ly["P"]
            p = ly["base"].copy()
            if fx["kind"] == "snow":
                p[:, 2] -= ly["v"] * ly["sp"] * ta
                p[:, 0] += 0.45 * np.sin(ly["fq"][:, 0] * 1.3 * ta + ly["ph"][:, 0])       # slow sway
                p[:, 1] += 0.35 * np.sin(ly["fq"][:, 1] * 1.1 * ta + ly["ph"][:, 1])
            else:
                fall = ly["v"] * ly["sp"] * ta
                p[:, 2] -= fall
                p[:, 0] += spec["slant"][0] * fall
                p[:, 1] += spec["slant"][1] * fall
            centre = pos + fwd * (ly["d0"] + ly["d1"]) / 2
            p = centre + np.mod(p - centre + P / 2, P) - P / 2                   # the lattice copy around the view
            rel = p - pos
            z = rel @ fwd
            zs = np.maximum(z, 0.1)
            xs = (rel @ right) / (zs * th) - sx
            ys = (rel @ up) / (zs * th) - sy
            s = ly["size"] * g * grow * (1.0 - _smooth(keep, keep + 0.06, ly["rank"]))
            edge = (0.3 if fx["kind"] == "rain" else 0.15) * (ly["d1"] - ly["d0"])   # soft layer ends (rain is fast)
            s = s * _smooth(ly["d0"], ly["d0"] + edge, z)
            s = s * (1.0 - _smooth(ly["d1"] - edge, ly["d1"], z))
            inview = (np.abs(xs) < 0.5 * aspect + 0.08) & (np.abs(ys) < 0.58)
            s = np.where(inview, s, 0.0)
            for hx, hy, hz, hr in heads:                                         # keep faces clear
                rho = np.hypot(xs - hx, ys - hy)
                clear = _smooth(hr, hr * 1.7, rho)
                s = s * np.where(z < hz + 1.0, clear, 1.0)
            for x0, y0, z0, x1, y1, z1 in _dry_boxes():                          # a set with a roof: nothing falls under it
                s = np.where((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1) & (p[:, 2] > z0) & (p[:, 2] < z1), 0.0, s)
            if fx["kind"] == "snow":
                a = right[None, :] * (ly["r"] * s)[:, None]
                b = up[None, :] * (ly["r"] * s)[:, None]
            else:
                ax = np.array([spec["slant"][0], spec["slant"][1], -1.0])
                ax /= np.linalg.norm(ax)
                side = np.cross(ax, fwd)
                side /= max(1e-6, np.linalg.norm(side))
                a = side[None, :] * (ly["r"] * s)[:, None]
                b = ax[None, :] * (ly["length"] / 2 * s)[:, None]
            co = np.empty((n, 4, 3), dtype=np.float32)
            co[:, 0] = p - a - b
            co[:, 1] = p + a - b
            co[:, 2] = p + a + b
            co[:, 3] = p - a + b
            me = ly["ob"].data
            me.vertices.foreach_set("co", co.reshape(-1))
            me.update()
        rip = fx.get("rip")
        if rip:
            rp = spec["ripples"]
            n, seg = rip["n"], rp["seg"]
            tt = ta + rip["phase"]
            cyc = np.floor(tt / rp["every"]).astype(np.int64)
            u = (tt - cyc * rp["every"]) / rp["life"]                             # 0..1 alive, > 1 waiting
            A = rp["area"]
            foc = np.array([c["target"][0], c["target"][1]])
            xy = np.stack([_hash01(rip["slot"], cyc, 1), _hash01(rip["slot"], cyc, 2)], axis=1) * A
            xy = foc + np.mod(xy - foc + A / 2, A) - A / 2
            live = (u < 1.0)
            uu = np.clip(u, 0.0, 1.0)
            rad = rp["r0"] + (rp["r1"] - rp["r0"]) * (1 - (1 - uu) ** 2)          # quick out, then slower
            wid = rp["width"] * (1 - uu) ** 1.2 * g * live                         # thins away to nothing
            ang = np.arange(seg) * (2 * math.pi / seg)
            cs, sn = np.cos(ang), np.sin(ang)
            co = np.empty((n, seg, 2, 3), dtype=np.float32)
            for j, rr in enumerate((rad - wid / 2, rad + wid / 2)):
                rr = np.where(wid > 1e-5, rr, 0.0)
                co[:, :, j, 0] = xy[:, 0:1] + rr[:, None] * cs[None, :]
                co[:, :, j, 1] = xy[:, 1:2] + rr[:, None] * sn[None, :]
                co[:, :, j, 2] = rip["z"]
            me = rip["ob"].data
            me.vertices.foreach_set("co", co.reshape(-1))
            me.update()
