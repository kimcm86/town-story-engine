"""Look extras for the bounce renderer (Blender side): things a look can ask for beyond sun / ambient / haze.
Lighting and air R&D 2026-12-22 (look "kids_golden" in sets.py LOOKS). A look opts in with these keys:

    cam_rim   dict(energy, elev, side, color, angle)   a thin warm edge of light on heads, ears and shoulders
    cam_fill  dict(energy, elev, side, color, angle, back=0.6, front=0.6)   soft light from the camera side: faces stay bright
    air       dict(amount=1.0, wind=(x, y, z) studs/s)  a few slow drifting seeds and petals
    fg_plants dict(max_h=16.0, top=(0.07, 0.15), depth=(0.13, 0.20))   soft blurred grass in front of the lens

How it works
  - cam_rim / cam_fill are shadowless sun lights that follow the camera around the subject (the key sun never
    moves: it alone gives the direction and the shadows). They light the friends only (light linking: receiver =
    the actors' collections), so the ground and the set keep the sun's own light and shade. The rim comes from
    behind the subject on the sun's side of the picture; the side is chosen once per shot, so it never flips
    inside a shot. When the camera looks toward the sun the rim is turned down (the sun is the rim there) and
    the fill is turned up by `back` (the faces are on the shadow side); with the sun behind the camera the fill
    is turned down by `front`.
  - air: the same idea as fxlib snow. Every piece is a point of a seeded lattice that fills the world and moves
    as a pure function of the absolute story time (bake "abs0" + frame time), so cuts and separately rendered
    beats show the same air. Three depth layers; the near one is big and soft. Sparse on purpose. A piece
    between the camera and a friend's head shrinks to nothing near the head on screen (bake "heads"; without
    them the camera target is used).
  - fg_plants: for medium and close shots (framed height under max_h) that are not looking down, one or two
    clumps of tall grass with a flower stand close to the lens at the bottom corners. They are fixed in the
    world for the whole shot (so a moving camera gives parallax, and on a travelling shot more clumps sweep
    past), chosen from the shot's first frame and the camera path, the same in every run. The look's own depth
    of field blurs them: no extra pass. A clump that would come near a head in any frame of the shot is left out.
Everything is deterministic and nothing is simulated. Cost: see studio/reviews/look-kids_golden.md.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import sets as S

_ST = {}


def _basis(c):
    pos = np.array(c["pos"], dtype=np.float64)
    fwd = np.array(c["target"], dtype=np.float64) - pos
    D = float(np.linalg.norm(fwd))
    fwd /= max(1e-9, D)
    right = np.cross(fwd, (0.0, 0.0, 1.0))
    right = right / np.linalg.norm(right) if np.linalg.norm(right) > 1e-6 else np.array((1.0, 0.0, 0.0))
    up = np.cross(right, fwd)
    if c.get("roll"):
        cr, sr = math.cos(math.radians(c["roll"])), math.sin(math.radians(c["roll"]))
        right, up = cr * right + sr * up, -sr * right + cr * up
    return pos, fwd, right, up, D


def _smooth(lo, hi, x):
    u = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def _hash(*k):
    """Deterministic 0..1 from a few integers (Python's own hash() changes between runs)."""
    x = 0x9E3779B97F4A7C15
    for v in k:
        x = ((x ^ (int(v) & 0xFFFFFFFF)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        x ^= x >> 29
    return (x >> 11) / float(1 << 53)


# ------------------------------------------------------------------ lights that follow the camera

def _sun_dir(az, elev):
    a, e = math.radians(az), math.radians(elev)
    return Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def _cam_light(name, spec, receivers):
    L = bpy.data.lights.new(name, "SUN")
    L.energy = spec["energy"]
    L.angle = math.radians(spec.get("angle", 20.0))
    L.color = S.hexcol(spec["color"])[:3]
    L.use_shadow = False
    L.specular_factor = spec.get("spec", 1.0)      # low: no wide grey reflection of these lights in the eyes
    ob = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    if receivers is not None:
        try:
            ob.light_linking.receiver_collection = receivers
        except Exception:
            pass
    return ob


def _aim(ob, d):
    ob.rotation_quaternion = Vector(d).to_track_quat("Z", "Y")


def _lights_update(fr):
    st = _ST
    pos, fwd, right, up, D = _basis(fr["cam"])
    fh = np.array((fwd[0], fwd[1], 0.0))
    n = np.linalg.norm(fh)
    fh = fh / n if n > 1e-6 else np.array((0.0, -1.0, 0.0))
    rh = np.array((fh[1], -fh[0], 0.0))                      # screen right, on the ground
    sh = st["sun_h"]
    cut = fr.get("cut", 0)
    if cut not in st["side"]:                                # once per shot: which side of the picture the sun is on
        s = float(rh @ sh)
        st["side"][cut] = (1.0 if s >= 0 else -1.0) if abs(s) > 0.05 else (1.0 if _hash(cut, 5) > 0.5 else -1.0)
    side = st["side"][cut]
    back = max(0.0, float(fh @ sh))                          # 1 = the camera looks straight toward the sun
    rim, fill = st.get("rim"), st.get("fill")
    if rim:
        ob, sp = rim
        a, e = math.radians(sp.get("side", 38.0)), math.radians(sp.get("elev", 32.0))
        d = (fh * math.cos(a) + rh * side * math.sin(a)) * math.cos(e) + np.array((0, 0, math.sin(e)))
        _aim(ob, d)
        ob.data.energy = sp["energy"] * (1.0 - sp.get("back", 0.5) * back - sp.get("front", 0.0) * max(0.0, -float(fh @ sh)))
    if fill:
        ob, sp = fill
        a, e = math.radians(sp.get("side", 28.0)), math.radians(sp.get("elev", 14.0))
        d = (-fh * math.cos(a) - rh * side * math.sin(a)) * math.cos(e) + np.array((0, 0, math.sin(e)))
        _aim(ob, d)
        front = max(0.0, -float(fh @ sh))                    # 1 = the sun is behind the camera: faces are sunlit already
        ob.data.energy = sp["energy"] * (1.0 + sp.get("back", 0.6) * back - sp.get("front", 0.0) * front)


# ------------------------------------------------------------------ air: drifting seeds and petals

# d = depth range from the camera (studs); n = pieces in view on average at the usual lens; r = radius (studs);
# soft = how far in the soft edge reaches (0.5 = all of it)
# 2026-12-22 (audit + vice-president): the seeds read as snow. Half as many, three quarters the size, butter
# yellow instead of white, and none drawn in front of a running track (see _air_update).
AIR_LAYERS = [dict(d=(1.6, 4.5), n=0.65, r=0.045, soft=0.5),
              dict(d=(4.5, 12.0), n=1.5, r=0.07, soft=0.36),
              dict(d=(12.0, 30.0), n=3.5, r=0.1, soft=0.32)]
AIR_KINDS = [("seed", "#fff1c2", "#ffdc8a", 1.0), ("petal", "#ffe3ee", "#ffb9d4", 1.0)]
FOV_REF, FOV_MAX, HEAD_R = 50.0, 80.0, 2.0
FACE_R = 1.15           # studs around a head centre that a foreground plant never reaches


def _air_build(data, spec):
    import fxlib
    scn = bpy.context.scene
    aspect = scn.render.resolution_x / float(scn.render.resolution_y)
    amount = float(spec.get("amount", 1.0))
    layers = []
    for li, ly in enumerate(AIR_LAYERS):
        d0, d1 = ly["d"]
        P = d1 * max(1.3, 1.45 * math.tan(math.radians(FOV_MAX) / 2) / math.tan(math.radians(FOV_REF) / 2))
        n = max(4, int(round(ly["n"] * amount * P ** 3 / fxlib._slab_volume(d0, d1, aspect))))
        rng = np.random.default_rng([int(spec.get("seed", 11)), li, 3])
        kind = (rng.random(n) < 0.3).astype(np.int32)                  # 0 seed (most), 1 petal
        obs = []
        for ki, (kname, core, rim, strength) in enumerate(AIR_KINDS):
            m = fxlib._soft_mat("air_%s_%d" % (kname, li), core, rim, 0.92 if li else 0.6, strength)
            for nd in m.node_tree.nodes:
                if nd.type == "MAP_RANGE":
                    nd.inputs["From Max"].default_value = 0.5 - ly["soft"]
            obs.append(fxlib._quad_mesh("air_%s_%d" % (kname, li), n, m))
        layers.append(dict(obs=obs, n=n, P=P, d0=d0, d1=d1, r=ly["r"], base=rng.random((n, 3)) * P, kind=kind,
                           size=0.7 + 0.6 * rng.random(n), ph=rng.random((n, 4)) * 2 * math.pi,
                           fq=0.5 + 0.5 * rng.random((n, 4)), sp=0.7 + 0.6 * rng.random(n), rank=rng.random(n)))
    _ST["air"] = dict(layers=layers, wind=np.array(spec.get("wind", (0.55, -0.18, -0.07)), dtype=np.float64))


def _air_update(t, fr):
    air = _ST["air"]
    c = fr["cam"]
    pos, fwd, right, up, D = _basis(c)
    scn = bpy.context.scene
    aspect = scn.render.resolution_x / float(scn.render.resolution_y)
    th = 2 * math.tan(math.radians(c["fov"]) / 2)
    sx, sy = c.get("sx", 0.0), c.get("sy", 0.0)
    wide = math.tan(math.radians(c["fov"]) / 2) / math.tan(math.radians(FOV_REF) / 2)
    keep = min(1.0, 1.0 / (wide * wide))
    heads = []
    hs = list((fr.get("heads") or {}).values()) or [c["target"]]
    for h in hs:
        rel = np.array(h, dtype=np.float64) - pos
        z = float(rel @ fwd)
        if z > 0.5:
            heads.append((float(rel @ right) / (z * th) - sx, float(rel @ up) / (z * th) - sy, z, HEAD_R / (z * th)))
    ta = 0.0 if t is None else t
    for ly in air["layers"]:
        n, P = ly["n"], ly["P"]
        p = ly["base"] + air["wind"][None, :] * (ly["sp"] * ta)[:, None]
        p[:, 2] += 0.30 * np.sin(ly["fq"][:, 0] * 0.9 * ta + ly["ph"][:, 0])          # slow bob and sway
        p[:, 0] += 0.25 * np.sin(ly["fq"][:, 1] * 0.7 * ta + ly["ph"][:, 1])
        p[:, 1] += 0.25 * np.sin(ly["fq"][:, 2] * 0.6 * ta + ly["ph"][:, 2])
        centre = pos + fwd * (ly["d0"] + ly["d1"]) / 2
        p = centre + np.mod(p - centre + P / 2, P) - P / 2
        rel = p - pos
        z = rel @ fwd
        zs = np.maximum(z, 0.1)
        xs = (rel @ right) / (zs * th) - sx
        ys = (rel @ up) / (zs * th) - sy
        s = ly["size"] * (1.0 - _smooth(keep, keep + 0.06, ly["rank"]))
        edge = 0.2 * (ly["d1"] - ly["d0"])
        s = s * _smooth(ly["d0"], ly["d0"] + edge, z) * (1.0 - _smooth(ly["d1"] - edge, ly["d1"], z))
        s = np.where((np.abs(xs) < 0.5 * aspect + 0.1) & (np.abs(ys) < 0.6), s, 0.0)
        s = s * _smooth(0.02, 0.35, p[:, 2])                                        # nothing under the ground
        if getattr(S._SET_MOD, "ground_kind", None):                                # a plain blue track behind a pale
            for i in np.nonzero((s > 0) & (rel[:, 2] < -1e-3))[0]:                  # seed makes it a snowflake: none there
                g = pos + rel[i] * (p[i, 2] / -rel[i, 2] + 1.0)
                if S.ground_kind(float(g[0]), float(g[1])) == "track":
                    s[i] = 0.0
        for hx, hy, hz, hr in heads:                                                # keep faces clear
            rho = np.hypot(xs - hx, ys - hy)
            s = s * np.where(z < hz + 1.0, _smooth(hr * 1.05, hr * 1.8, rho), 1.0)
        th_ = ly["fq"][:, 3] * 0.8 * ta + ly["ph"][:, 3]                            # petals turn slowly
        flat = np.where(ly["kind"] == 1, 0.35 + 0.65 * np.abs(np.cos(0.7 * th_ + 1.3)), 1.0)
        ca, sa = np.cos(th_), np.sin(th_)
        a = (right[None, :] * ca[:, None] + up[None, :] * sa[:, None]) * (ly["r"] * s)[:, None]
        b = (-right[None, :] * sa[:, None] + up[None, :] * ca[:, None]) * (ly["r"] * s * flat)[:, None]
        for ki, ob in enumerate(ly["obs"]):
            m = (ly["kind"] == ki)[:, None]
            aa, bb = np.where(m, a, 0.0), np.where(m, b, 0.0)
            co = np.empty((n, 4, 3), dtype=np.float32)
            co[:, 0] = p - aa - bb
            co[:, 1] = p + aa - bb
            co[:, 2] = p + aa + bb
            co[:, 3] = p - aa + bb
            ob.data.vertices.foreach_set("co", co.reshape(-1))
            ob.data.update()


# ------------------------------------------------------------------ foreground plants (blurred by the look's dof)

def _mat(name, color, rough=0.85):
    """Own materials (made after the haze pass; a little glow so a backlit clump is never a dark shape)."""
    return bpy.data.materials.get(name) or S.mat(name, color, rough, emit=0.16)


def _clump_mesh(name, seed, flowers=True):
    """Tall grass blades (curved tapered ribbons) fanning up from the origin to about z = 1, plus one or two
    round flower heads. Unit height; the object is scaled per shot."""
    rng = np.random.default_rng([seed, 17])
    mats = [_mat("fg_blade_a", "#6fc777"), _mat("fg_blade_b", "#9ade84"), _mat("fg_blade_c", "#84d38b"),
            _mat("fg_fl_pink", "#ffbcd6", 0.6), _mat("fg_fl_yellow", "#ffe89a", 0.6), _mat("fg_fl_white", "#fff6ea", 0.6)]
    vs, fs, mi = [], [], []
    nb = 9
    for k in range(nb):
        h = 0.55 + 0.45 * rng.random()
        yaw = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.05, 0.3) * h
        w = rng.uniform(0.05, 0.085)
        x0, y0 = rng.uniform(-0.22, 0.22), rng.uniform(-0.1, 0.1)
        seg = 4
        b0 = len(vs)
        for j in range(seg + 1):
            u = j / seg
            cx, cy = x0 + math.cos(yaw) * lean * u * u, y0 + math.sin(yaw) * lean * u * u
            ww = w * (1.0 - 0.85 * u)
            z = -1.6 + (h + 1.6) * u                              # roots go far below the frame
            vs += [(cx - ww, cy, z), (cx + ww, cy, z)]
        for j in range(seg):
            fs.append((b0 + 2 * j, b0 + 2 * j + 1, b0 + 2 * j + 3, b0 + 2 * j + 2))
            mi.append(k % 3)
    if flowers:
        for k in range(int(rng.integers(1, 3))):
            cx, cz = rng.uniform(-0.25, 0.25), rng.uniform(0.72, 0.98)
            r = rng.uniform(0.07, 0.095)
            m_ = 3 + int(rng.integers(0, 3))
            b0 = len(vs)
            vs += [(cx - 0.012, 0.0, -1.6), (cx + 0.012, 0.0, -1.6), (cx + 0.012, 0.0, cz), (cx - 0.012, 0.0, cz)]
            fs.append((b0, b0 + 1, b0 + 2, b0 + 3))
            mi.append(0)
            b0 = len(vs)
            nseg = 10
            vs.append((cx, 0.0, cz))
            for j in range(nseg):
                a = 2 * math.pi * j / nseg
                vs.append((cx + r * math.cos(a), 0.0, cz + r * math.sin(a)))
            for j in range(nseg):
                fs.append((b0, b0 + 1 + j, b0 + 1 + (j + 1) % nseg))
                mi.append(m_)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.update()
    return me


def _fg_build(data, spec):
    frames = data["frames"]
    scn = bpy.context.scene
    aspect = scn.render.resolution_x / float(scn.render.resolution_y)
    cuts = {}
    for i, fr in enumerate(frames):
        cuts.setdefault(fr.get("cut", 0), []).append(i)
    abs0 = float(data.get("abs0", 0.0))
    top0, top1 = spec.get("top", (0.07, 0.15))
    dep0, dep1 = spec.get("depth", (0.13, 0.20))
    meshes = [_clump_mesh("fg_clump_%d" % k, k) for k in range(4)]
    shots = {}
    for cut, idx in cuts.items():
        c0 = frames[idx[0]]["cam"]
        pos, fwd, right, up, D = _basis(c0)
        cm = frames[idx[len(idx) // 2]]["cam"]                                 # the shot's size: its middle frame
        h = 2 * _basis(cm)[4] * math.tan(math.radians(cm["fov"]) / 2)
        if h > spec.get("max_h", 16.0) or fwd[2] < -0.42 or D < 2.0:          # wides and high shots: none
            continue
        key = int(round((abs0 + frames[idx[0]].get("t", idx[0] / data["fps"])) * 4))   # the same shot -> the same plants
        cands = []                                                             # (frame index, screen x, k)
        mode = _hash(key, 1)
        sides = (-1, 1) if mode < 0.45 else ((-1,) if mode < 0.72 else (1,))
        for sgn in sides:
            cands.append((idx[0], sgn * (0.36 + 0.14 * _hash(key, sgn + 3)), len(cands)))
        rh = np.array((fwd[1], -fwd[0], 0.0))
        rh /= max(1e-6, np.linalg.norm(rh))
        d_ref = D * (dep0 + dep1) / 2
        W = d_ref * 2 * math.tan(math.radians(c0["fov"]) / 2) * aspect         # frame width at the plants' depth
        nxt = 0.55 * W
        for i in idx[1:]:                                                      # a travelling camera: more plants ahead
            trav = float((np.array(frames[i]["cam"]["pos"]) - pos) @ rh)
            if abs(trav) >= nxt:
                cands.append((i, (1 if trav > 0 else -1) * (0.5 + 0.25 * _hash(key, len(cands), 9)), len(cands)))
                nxt += (0.8 + 0.7 * _hash(key, len(cands), 7)) * W
        objs = []
        for (i, sxn, k) in cands[:10]:
            c = frames[i]["cam"]
            p_, f_, r_, u_, D_ = _basis(c)
            th = 2 * math.tan(math.radians(c["fov"]) / 2)
            d = max(0.9, D_ * (dep0 + (dep1 - dep0) * _hash(key, k, 2)))
            topf = top0 + (top1 - top0) * _hash(key, k, 4)
            hgt = 0.27 * d * th                                                # clump height (studs)
            tip = p_ + f_ * d + r_ * ((sxn * aspect + c.get("sx", 0.0)) * d * th) + u_ * ((topf - 0.5 + c.get("sy", 0.0)) * d * th)
            ok = True
            for j in idx[:: max(1, len(idx) // 24)] + idx[-1:]:                # never near a head, in any frame of the shot
                cj = frames[j]["cam"]
                pj, fj, rj, uj, _D = _basis(cj)
                thj = 2 * math.tan(math.radians(cj["fov"]) / 2)
                rel = tip - pj
                z = float(rel @ fj)
                if z < 0.6:
                    continue
                tx, ty = float(rel @ rj) / (z * thj) - cj.get("sx", 0.0), float(rel @ uj) / (z * thj) - cj.get("sy", 0.0)
                cr = 0.32 * hgt / (z * thj)                                  # the clump's half width on screen
                for hd in (frames[j].get("heads") or {"_": cj["target"]}).values():
                    rl = np.array(hd, dtype=np.float64) - pj
                    hz = float(rl @ fj)
                    if hz <= z:
                        continue
                    hr = FACE_R / (hz * thj)
                    hx, hy = float(rl @ rj) / (hz * thj) - cj.get("sx", 0.0), float(rl @ uj) / (hz * thj) - cj.get("sy", 0.0)
                    if math.hypot(tx - hx, ty - hy) < hr + cr:
                        ok = False
            if not ok:
                continue
            ob = bpy.data.objects.new("fg_plant", meshes[int(_hash(key, k, 6) * len(meshes)) % len(meshes)])
            scn.collection.objects.link(ob)
            ob.visible_shadow = False
            ob.location = tuple(tip - np.array((0.0, 0.0, hgt)))
            ob.scale = (hgt, hgt, hgt)
            yaw = math.atan2(f_[1], f_[0]) - math.pi / 2                       # the ribbons face the camera
            ob.rotation_euler = (0.0, 0.0, yaw)
            ob.hide_render = True
            objs.append((ob, yaw, 2 * math.pi * _hash(key, k, 8)))
        shots[cut] = objs
        print("LOOKLIB fg cut", cut, "h %.1f" % h, "candidates", len(cands), "kept", len(objs))
    _ST["fg"] = shots
    _ST["fg_cut"] = None


def _fg_update(t, fr):
    cut = fr.get("cut", 0)
    if _ST.get("fg_cut") != cut:
        for cu, objs in _ST["fg"].items():
            for ob, _y, _p in objs:
                ob.hide_render = cu != cut
        _ST["fg_cut"] = cut
    if t is not None:
        for ob, yaw, ph in _ST["fg"].get(cut, []):                             # a slow sway
            ob.rotation_euler = (math.radians(2.2) * math.sin(2 * math.pi * t / 6.0 + ph),
                                 math.radians(1.5) * math.sin(2 * math.pi * t / 3.0 + 1.7 * ph), yaw)


# ------------------------------------------------------------------ entry points (sets.build_effects / update_effects)

def build(data, lk):
    _ST.clear()
    _ST["on"] = True
    if lk.get("cam_rim") or lk.get("cam_fill"):
        recv = None
        cols = [bpy.data.collections.get(n) for n in data.get("actors", {})]
        cols = [c for c in cols if c is not None]
        if cols:
            recv = bpy.data.collections.new("look_actor_lights")
            for c in cols:
                recv.children.link(c)
        sh = _sun_dir(lk["sun"]["az"], lk["sun"]["elev"])
        sh = np.array((sh[0], sh[1], 0.0))
        _ST["sun_h"] = sh / max(1e-6, np.linalg.norm(sh))
        _ST["side"] = {}
        if lk.get("cam_rim"):
            _ST["rim"] = (_cam_light("look_rim", lk["cam_rim"], recv), lk["cam_rim"])
        if lk.get("cam_fill"):
            _ST["fill"] = (_cam_light("look_fill", lk["cam_fill"], recv), lk["cam_fill"])
    if lk.get("air"):
        _air_build(data, lk["air"])
    if lk.get("fg_plants") and bpy.context.scene.camera and bpy.context.scene.camera.data.dof.use_dof \
            and os.environ.get("KIDS_FG") != "0":        # KIDS_FG=0: none (a motion proof must show the feet)
        _fg_build(data, lk["fg_plants"])
    return True


def update(frame, data, fr):
    if not _ST.get("on"):
        return
    t = None
    if S.set_motion_on(data):
        t = float(data.get("abs0", 0.0)) + float(fr.get("t", (frame - 1) / data["fps"]))
    if "sun_h" in _ST:
        _lights_update(fr)
    if "air" in _ST:
        _air_update(t if t is not None else float(data.get("abs0", 0.0)), fr)
    if "fg" in _ST:
        _fg_update(t, fr)
