"""kids_meadow_rain: the approved kids_meadow dressed for film 7 "The Picnic Came by Boat!" (saved set; metadata in kids_meadow_rain.json).

The same meadow, house, trees and hills. kids_meadow.py itself is not touched: this file works on a private copy of it. Differences:
  - the sand disc of the clearing is grass (rain on sand looks like mud); the sand path starts beside the porch and goes back as before
  - the garden fence, the front steps and every low thing inside the porch floor or the stream are left out
  - a wooden porch in front of the house and the rain stream (render/rainbits.py, numbers in bounce/core/rainstream.py)
  - no rain under the porch roof (DRY, read by render/fxlib.py); rain rings only on the stream, drops from the roof's edge

RP_STATE=dry|wet|running (environment or STATE) = the three states of the water in the film; running is the default.
RP_RINGS=0 leaves out rings and roof drops."""
import importlib.util
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (os.path.dirname(HERE), os.path.join(os.path.dirname(os.path.dirname(HERE)), "core")) if p not in sys.path]
import rainstream as R  # noqa: E402

STATE = ((getattr(sys.modules.get("__main__"), "data", None) or {}).get("rainy") or {}).get("state") or os.environ.get("RP_STATE", "running")      # a shot of the film: moves/rainyplay.py
DRY = R.DRY
BARE = [(1.8, 0.4, 2.1), (1.5, -3.3, 3.4)]                    # the basket and the blanket of shot 1: only bare grass


def _base():
    name = "setlib_kids_meadow_rain_base"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "kids_meadow.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def ground_z(x, y):
    return _base().ground_z(x, y)


def ground_kind(x, y):
    """ "track" = the feet throw up nothing (dry boards)."""
    if R.in_porch(x, y):
        return "track"
    if R.in_water(x, y):
        return "water"
    return "sand" if _on_path(x, y) else "grass"


def _on_path(x, y):
    m = _base()
    return y < -15.0 and m._on_path(x, y, -0.3)


def _taken(x, y, pad=0.0):
    return R.in_porch(x, y, 0.5 + pad) or R.in_water(x, y, 0.75 + pad)


def _patch(m):
    """Work on the private copy: what stands in the porch or the stream is not drawn. The random numbers run on as before, so
    everything else of the meadow stays exactly where it is."""
    raw = m.Geo.raw
    m._rp_raw = raw

    def raw2(self, verts, quads, tris, material, shadow=True, sway=None):
        v = np.asarray(verts, np.float32)
        n = material.name
        if self.xf:
            if n.startswith("kid_stone"):                     # the door steps: the porch floor lies there
                return
        elif not n.startswith(("kid_path", "kid_grass")) and v[:, 2].max() < 3.0:
            if _taken(float(v[:, 0].mean()), float(v[:, 1].mean())):
                return
        raw(self, verts, quads, tris, material, shadow, sway)
    m.Geo.raw = raw2
    void = m.Geo("rp_left_out")
    for fn, pad in (("_bush", 1.3), ("_tuft", 0.0), ("_flower", 0.0), ("_fern", 0.5)):
        def wrap(G, rng, x, y, *a, _f=getattr(m, fn), _p=pad, **k):
            return _f(void if _taken(x, y, _p) else G, rng, x, y, *a, **k)
        setattr(m, fn, wrap)
    m._fence = lambda *a, **k: None
    path = m._path

    def path2(G, sand, rim):
        """Without the clearing; the way begins softly beside the porch, runs to its side and back to the hills."""
        keep = m.Geo("rp_path_tmp")
        xy, n = m.path_xy, [0]
        m.path_xy = lambda t: xy(0.50 + (t + 0.12) / 1.26 * 0.64)
        pr = keep.raw

        def only_ways(v, q, t, mt, shadow=True, sway=None):
            n[0] += 1
            if n[0] <= 2:                                     # the two discs of the clearing
                return
            v = np.array(v, np.float32)
            if n[0] in (3, 4):                                # a round beginning instead of a straight cut
                k = v.reshape(-1, 5, 3)
                for i in range(min(8, len(k))):
                    mid = k[i, 2].copy()
                    k[i] = mid + (k[i] - mid) * math.sin((i + 0.15) / 8.0 * math.pi / 2) * (1, 1, 1)
                    k[i, :, 2] = v.reshape(-1, 5, 3)[i, :, 2]
                v = k.reshape(-1, 3)
            pr(v, q, t, mt, shadow, sway)
        keep.raw = only_ways
        keep.parts = G.parts
        try:
            path(keep, sand, rim)
        finally:
            m.path_xy = xy
    m._path = path2


def build(rng, lk):
    import rainbits as B
    import sets as S
    m = _base()
    if not getattr(m, "_rain", False):
        m._rain = True
        _patch(m)
    m.build(rng, lk)
    import bpy
    _rain_sky(bpy.context.scene)
    grass = bpy.data.materials["kid_grass"]
    r2 = random.Random(41)
    G = m.Geo("kids_meadow_rain")
    G.raw = lambda *a, **k: m._rp_raw(G, *a, **k)            # (this grass may stand at the water)
    blades = [bpy.data.materials[n] for n in ("kid_blade_a", "kid_blade_b", "kid_blade_c")]
    lush = S.mat("kid_blade_rain", "#58b866", 0.9)
    # grass leaning over the stream's edge, in groups with open places between them
    for sd in (-1, 1):
        s = 0.3
        while s < R.LENGTH - 1.0:
            s += r2.uniform(0.28, 0.62)
            if math.sin(s * 1.15 + 2.0 * sd) < -0.45:
                continue
            x, y, h = R.at(s)
            a, d = math.radians(h), sd * (R.half(s) + r2.uniform(0.16, 0.62))
            x, y = x - d * math.cos(a), y - d * math.sin(a)
            if R.in_porch(x, y, 0.7):
                continue
            G.dz = 0.12
            _tuft(m, G, r2, x, y, r2.uniform(0.26, 0.46), blades + [lush])
    G.dz = 0.0
    stem, centre = bpy.data.materials["kid_fl_stem"], B.fresh("rp_fl_centre", "#ffcf45", 0.3)
    pet = [B.fresh("rp_fl_" + k, c) for k, c in (("white", "#fffaf0"), ("pink", "#ff9ec0"), ("white", ""), ("white", ""))]
    spots = [(6.6, 7.6), (7.1, 7.2), (1.2, 4.9), (0.7, 4.6), (-5.9, 1.2), (-6.2, 0.7), (-6.9, -5.2), (-7.1, -5.7), (-2.2, -7.6), (-1.9, -8.1), (9.4, 4.3), (9.0, 4.0)]
    for k in range(150):                                      # the old clearing: short grass and a few small flowers
        an, q = r2.uniform(0, 6.28), math.sqrt(r2.random())
        x, y = 12.0 * q * math.cos(an), 8.2 * q * math.sin(an)
        if _taken(x, y, 0.1) or any(math.hypot(x - bx, y - by) < br for bx, by, br in BARE) or _on_path(x, y):
            continue
        _tuft(m, G, r2, x, y, r2.uniform(0.16, 0.30), blades)
        if k % 15 == 0:
            spots.append((x + 0.3, y + 0.2))
    rot, m._rot = m._rot, lambda a, b: rot(1.12, b * 0.5)        # seen from low cameras: these flowers look at us, not at the sky
    for k, (x, y) in enumerate(spots):
        if not _taken(x, y, -0.3):
            m._flower(G, r2, x, y, "daisy", pet[k % 4], centre, stem, r2.uniform(0.24, 0.32), 0.42)
    m._rot = rot
    for x, y, h, sz, pt in [(x, y, h * 0.85, sz * 0.78, pt) for x, y, h, sz, pt in BIG]:                                # a few big soft flowers where the pictures would show only grass
        _big_flower(m, G, x, y, h, sz, pet[pt], centre, stem, blades)
    sways = G.build()
    flow = B.stream(grass, STATE)
    B.porch()
    on = os.environ.get("RP_RINGS", "1") != "0" and STATE == "running"
    rings, drops = (B.Rings(), B.RoofDrops()) if on else (None, None)
    single = B.Drops()
    w1 = 2 * math.pi / m.SWAY_T
    fly = bpy.data.objects.get("kid_bfly0")                   # the yellow butterfly flew about on the porch like a paper ornament: now over the grass right of it

    def update(t, fr=None):
        if fly:
            fly.location.x -= 7.5
            fly.location.y += 9.0
        for who, v in ((fr or {}).get("rp") or {}).get("cheeks", {}).items():
            B.cheeks(getattr(sys.modules["__main__"], "rigs", {}).get(who), v)
        asks = ((fr or {}).get("rp") or {}).get("one_brow", {})       # one brow higher than the other, on top of his face: wondering (as in sparkly_snow.py)
        for who, rig in getattr(sys.modules["__main__"], "rigs", {}).items():
            fb = rig.get("face_ctl") if hasattr(rig, "get") else None
            if fb is None or (who not in asks and not hasattr(fb, "_one")):
                continue
            if not hasattr(fb, "_one"):
                def asking(v, fb=fb, below=fb.apply_values):
                    below(v)
                    if fb._one:
                        k, hi = abs(fb._one), "R" if fb._one > 0 else "L"
                        fb.obs["brow_" + hi].location[2] += 0.085 * k
                        fb.obs["brow_" + ("L" if hi == "R" else "R")].location[2] -= 0.035 * k
                fb.apply_values = asking
            fb._one = asks.get(who, 0.0)
        single.update(((fr or {}).get("rp") or {}).get("drops", ()))
        if flow:
            flow(t)
        if rings:
            rings.update(t, fr, RAINING[0])
            drops.update(t, fr)
        for me, rest, aw, ph in sways:
            co = rest.copy()
            if t is not None:
                co[:, 0] += aw * (0.7 * np.sin(w1 * t + ph) + 0.3 * np.sin(2 * w1 * t + 2.1 * ph + 1.0))
                co[:, 1] += aw * 0.35 * np.sin(w1 * t + ph + 1.3)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
    S.SET_UPDATERS.append(update)


RAINING = [True]
BIG = [(-10.9, -3.4, 0.85, 0.50, 0), (-12.1, -2.7, 0.65, 0.42, 1), (-9.8, -2.5, 0.55, 0.38, 0), (-1.4, 4.2, 0.60, 0.42, 1), (-2.4, 4.9, 0.80, 0.48, 0), (-9.3, -9.3, 0.60, 0.40, 1),
       (-10.3, -10.0, 0.75, 0.46, 0), (-12.9, -9.6, 0.65, 0.42, 1), (-1.9, -10.6, 0.75, 0.46, 0), (-1.0, -11.4, 0.55, 0.38, 1)]


def _big_flower(m, G, x, y, h, size, petal, centre, stem, blades):
    """Six round petals and a button, turned to the camera side; three leaves at the foot."""
    import rainbits as B
    G.tube([(x, y, 0.0), (x + 0.03, y + 0.02, h * 0.55), (x, y + 0.06, h)], [0.055, 0.05, 0.045], stem, segs=8, shadow=False, cap=None)
    c, tl = np.array((x, y + 0.10, h)), math.radians(62)
    up, side, out = np.array((0, -math.cos(tl), math.sin(tl))), np.array((1.0, 0, 0)), np.array((0, math.sin(tl), math.cos(tl)))
    for k in range(6):
        a = math.pi / 3 * k + 0.26
        d, e = side * math.cos(a) + up * math.sin(a), -side * math.sin(a) + up * math.cos(a)
        G.blob(tuple(c + d * size * 0.58), (size * 0.47, size * 0.33, size * 0.13), petal, 16, 9, shadow=False, rot=np.stack([d, e, out], 1).astype(np.float32))
    G.blob(tuple(c + out * size * 0.07), (size * 0.28, size * 0.28, size * 0.18), centre, 16, 9, shadow=False, rot=np.stack([side, up, out], 1).astype(np.float32))
    _tuft(m, G, random.Random(int(x * 10)), x, y, 0.42, blades)


def _rain_sky(scene):
    """A soft, light grey-blue sky with friendly white clouds, gentler sun and shadows. No smoke: it read as a string of marshmallows."""
    import bpy
    import sets as S
    cols = [(0.0, "#f4f6f8"), (0.07, "#e6edf3"), (0.3, "#cad8e4"), (1.0, "#b2c6d7")]
    for n in scene.world.node_tree.nodes:
        if n.type == "VALTORGB" and len(n.color_ramp.elements) == 4:
            for e, (q, c) in zip(n.color_ramp.elements, cols):
                e.position, e.color = q, S.hexcol(c)
            break
    for o in bpy.data.objects:
        if o.name.startswith("kid_smoke"):
            o.hide_render = o.hide_viewport = True
        if o.type == "LIGHT" and o.data.type == "SUN" and o.data.use_shadow:
            o.data.angle = max(o.data.angle, math.radians(14))


def _tuft(m, G, rng, x, y, h, mats):
    m._tuft(G, rng, x, y, h, mats)
