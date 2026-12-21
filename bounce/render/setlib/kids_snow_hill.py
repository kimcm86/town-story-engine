"""kids_snow_hill: daytime snowy hill for the kids-animation style (saved set; metadata in kids_snow_hill.json).

The winter partner of kids_meadow, same round-blob shapes. Actors stand on a flat packed-snow yard at the origin
(a slightly bluer oval, 11 x 7). Behind them (-y): a plain round snow house with a round door and two warm yellow
windows at (-9, -26); a gentle sled slope that comes down from its top at (20, -33, z 6) to its foot near
(13, -15.5), with a smooth blue track and a line of round apricot flags; a small frozen pond at (-22, -16);
lollipop trees in frosty teal wearing snow caps; low snow drifts, a footprint trail to the house and little ice
pebbles; far behind, round lilac and sky-blue snow hills. Nothing sharp, nothing dark. The camera side (+y) stays
open, and inside a ring of about 19 studs round the
stage (where cameras circle) the snow only ripples, 0.4 studs or lower.

Places for staging (also in the json "places"): sled_top (20, -33, z 6), sled_end (8, -3), snowman (-8, -5).
"""
import math

import bmesh
import bpy

import sets as S
from sets import mat, _noise_mat, plane


class Blobs:
    """Smooth ellipsoids merged into one mesh per material (soft, round set pieces)."""

    def __init__(self, name):
        self.name = name
        self.parts = {}

    def add(self, center, radii, material, segs=20, rings=12):
        bm = self.parts.setdefault(material, bmesh.new())
        geom = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        for v in geom["verts"]:
            v.co.x = center[0] + v.co.x * radii[0]
            v.co.y = center[1] + v.co.y * radii[1]
            v.co.z = center[2] + v.co.z * radii[2]

    def cyl(self, base, r, h, material, segs=14):
        bm = self.parts.setdefault(material, bmesh.new())
        geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r * 0.92, depth=h)
        for v in geom["verts"]:
            v.co.x += base[0]
            v.co.y += base[1]
            v.co.z += base[2] + h / 2

    def sheet(self, x0, y0, x1, y1, nx, ny, zfn, material, keep=None):
        """A smooth height-field patch: z = zfn(x, y); keep(x, y) -> False drops a face (centre test)."""
        bm = self.parts.setdefault(material, bmesh.new())
        vs = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny,
                             zfn(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny)))
               for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                cx, cy = x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny
                if keep is None or keep(cx, cy):
                    bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)

    def strip(self, xy, t0, t1, d0, d1, nt, nd, zfn, material):
        """A ribbon laid on a height field: xy(t, d) -> (x, y); z = zfn(x, y)."""
        bm = self.parts.setdefault(material, bmesh.new())
        vs = []
        for i in range(nt + 1):
            row = []
            for j in range(nd + 1):
                x, y = xy(t0 + (t1 - t0) * i / nt, d0 + (d1 - d0) * j / nd)
                row.append(bm.verts.new((x, y, zfn(x, y))))
            vs.append(row)
        for i in range(nt):
            for j in range(nd):
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))

    def build(self, shadows=True):
        obs = []
        for m, bm in self.parts.items():
            me = bpy.data.meshes.new(self.name)
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(m)
            ob = bpy.data.objects.new(self.name, me)
            bpy.context.scene.collection.objects.link(ob)
            if not shadows:
                ob.visible_shadow = False
            obs.append(ob)
        return obs


# ---- the sled slope: top T, foot E (toward the stage's right back corner) ----
TOP, END, SLOPE_H = (20.0, -33.0), (13.0, -15.5), 6.0
_DX, _DY = END[0] - TOP[0], END[1] - TOP[1]
SLOPE_LEN = math.hypot(_DX, _DY)                      # about 18.8 studs -> about 18 degrees; the foot stays outside the camera ring
_UX, _UY = _DX / SLOPE_LEN, _DY / SLOPE_LEN


def _slope_td(x, y):
    """(t along the run: 0 at the top, 1 at the foot; d: signed distance across the run, studs)."""
    px, py = x - TOP[0], y - TOP[1]
    return (px * _UX + py * _UY) / SLOPE_LEN, px * -_UY + py * _UX


def slope_z(x, y):
    """Height of the sled hill at (x, y): a soft ridge falling from the top to the foot, zero around it."""
    t, d = _slope_td(x, y)
    if t <= 0.0:                                      # round back of the hill
        along = math.exp(-((t * SLOPE_LEN) / 6.5) ** 2)
    elif t < 1.0:                                     # the run: mostly straight, eased at both ends
        sm = t * t * (3 - 2 * t)
        along = 1.0 - (0.65 * t + 0.35 * sm)
    else:
        along = 0.0
    return SLOPE_H * along * math.exp(-(d / 6.0) ** 2)


def _on_slope(x, y, pad=0.0):
    t, d = _slope_td(x, y)
    return -0.75 - pad / SLOPE_LEN < t < 1.12 + pad / SLOPE_LEN and abs(d) < 10.5 + pad


def _clear(x, y):
    """Keep the stage and the camera side open."""
    return not (-16 < x < 16 and -9 < y < 60)


HOUSE, POND = (-9.0, -26.0), (-22.0, -16.0)


def _free(x, y, pad=0.0):
    """True where a tree or a drift may stand: not on the stage side, the house, the slope or the pond."""
    if not _clear(x, y) or _on_slope(x, y, pad):
        return False
    if math.hypot(x - HOUSE[0], y - HOUSE[1]) < 7.5 + pad:
        return False
    if ((x - POND[0]) / (8.0 + pad)) ** 2 + ((y - POND[1]) / (5.6 + pad)) ** 2 < 1.0:
        return False
    return True


def build(rng, lk):
    # ---------------- materials (brief palette; snow is a blue white, never pure white) ----------------
    snow = _noise_mat("snow_ground", "#BFD2E8", "#B1C7E2", scale=5.0, rough=0.92, bump=0.0, detail=2)
    plane("snow_ground", -900, -900, 900, 900, 0.0, snow)
    yard = mat("snow_yard", "#B5CAE4", 0.9)                 # packed snow under the friends (a step darker than fur)
    drift = mat("snow_drift", "#D3E1F1", 0.9)               # fresh snow: piles, caps, the hill, the house
    shade = mat("snow_shade", "#A3BBD9", 0.9)               # snow in shade: footprints, sled track, pile bases
    dome = mat("snow_house", "#D9E5F3", 0.85)
    hill = [mat("snow_hill_lilac", "#C4BEE6", 0.95), mat("snow_hill_sky", "#B2C9E6", 0.95),
            mat("snow_hill_pale", "#CCCEEE", 0.95)]
    ice = mat("snow_ice", "#BFE3EE", 0.25, spec=0.5)
    ice_hi = mat("snow_ice_hi", "#DDF1F6", 0.3, spec=0.5)
    leaf = [mat("snow_leaf_teal", "#9CCFC4", 0.8), mat("snow_leaf_mint", "#A9D8CB", 0.8),
            mat("snow_leaf_deep", "#8FC4C0", 0.8)]
    trunk = mat("snow_trunk", "#C8946A", 0.8)
    window = mat("snow_window", "#FFE2A0", 0.4, emit=0.4)
    door, knob = mat("snow_door", "#C8946A", 0.7), mat("snow_knob", "#FFE2A0", 0.5)
    flags = [mat("snow_flag_apricot", "#FFC6A8", 0.7), mat("snow_flag_butter", "#FFE2A0", 0.7)]
    pebble = [ice, mat("snow_pebble_lilac", "#CFC8EE", 0.5), drift]
    B = Blobs("kids_snow_hill")

    # ---------------- stage: packed-snow yard (flat oval) ----------------
    B.add((0, 0, 0.0), (11.0, 7.0, 0.06), yard, segs=40, rings=6)

    # ---------------- landmark: round snow house, back left ----------------
    hx, hy = HOUSE
    B.add((hx, hy, 0.0), (5.0, 5.0, 6.5), dome, segs=32, rings=16)                  # plain dome, no pattern
    B.add((hx, hy, 0.0), (5.9, 5.9, 0.9), drift, segs=28, rings=8)                  # snow banked round the foot
    B.add((hx + 0.2, hy + 4.3, 0.0), (2.5, 2.3, 4.1), dome, segs=22, rings=12)      # round porch
    B.add((hx + 0.2, hy + 6.2, 0.0), (1.55, 0.5, 3.5), door, segs=18, rings=12)     # round door, 3.5 high
    B.add((hx + 0.95, hy + 6.62, 1.7), (0.17, 0.12, 0.17), knob, segs=10, rings=6)
    for sx in (-1, 1):                                                              # warm windows
        a = math.radians(47) * sx
        wx, wy = hx + 4.15 * math.sin(a), hy + 4.15 * math.cos(a)
        B.add((wx, wy, 3.5), (1.15, 0.42, 1.15), drift, segs=16, rings=10)             # soft snow frame
        nx, ny = math.sin(a), math.cos(a)
        B.add((wx + 0.12 * nx, wy + 0.12 * ny, 3.5), (0.95, 0.5, 0.95), window, segs=16, rings=10)
        cx, cy = wx + 0.5 * nx, wy + 0.5 * ny                                           # round window bars + sill snow
        B.add((cx, cy, 3.5), (0.11, 0.2, 0.92), dome, segs=8, rings=8)
        B.add((cx, cy, 3.5), (0.92 * abs(ny) + 0.11, 0.92 * abs(nx) + 0.11, 0.11), dome, segs=10, rings=6)
        B.add((cx, cy, 2.5), (1.25 * abs(ny) + 0.3, 1.25 * abs(nx) + 0.3, 0.3), drift, segs=12, rings=6)

    # ---------------- sled slope, back right ----------------
    B.sheet(2.0, -50.0, 38.0, -11.0, 36, 39, lambda x, y: slope_z(x, y) - 0.04, drift)

    B.strip(lambda t, d: (TOP[0] + _DX * t - _UY * d, TOP[1] + _DY * t + _UX * d), -0.04, 1.06, -1.5, 1.5, 40, 4,
            lambda x, y: slope_z(x, y) + 0.05, shade)                                # the smooth sled track
    B.add((END[0] + _UX * 2.0, END[1] + _UY * 2.0, 0.0), (1.7, 1.9, 0.05), shade, segs=20, rings=6)   # run-out
    # a line of round flags beside the run (far side from the stage)
    poles = []
    for t in (0.0, 0.5, 1.0):
        px = TOP[0] + _DX * t + _UY * -5.0
        py = TOP[1] + _DY * t + _UX * 5.0
        pz = slope_z(px, py)
        B.cyl((px, py, pz - 0.3), 0.16, 3.5, trunk, segs=10)
        B.add((px, py, pz + 3.3), (0.3, 0.3, 0.3), drift, segs=10, rings=6)
        poles.append((px, py, pz + 3.0))
    k = 0
    for (ax, ay, az), (bx, by, bz) in zip(poles, poles[1:]):
        for i in range(1, 7):
            u = i / 7
            sag = 0.9 * 4 * u * (1 - u)
            B.add((ax + (bx - ax) * u, ay + (by - ay) * u, az + (bz - az) * u - sag - 0.3),
                  (0.34, 0.12, 0.4), flags[k % 2], segs=10, rings=6)
            k += 1

    # ---------------- frozen pond, left ----------------
    px, py = POND
    B.add((px, py, 0.0), (7.0, 4.7, 0.05), shade, segs=32, rings=6)
    B.add((px, py, 0.0), (6.3, 4.1, 0.09), ice, segs=32, rings=6)
    B.add((px - 1.6, py + 0.6, 0.05), (2.2, 0.55, 0.06), ice_hi, segs=16, rings=6)
    B.add((px + 2.0, py - 1.0, 0.05), (1.4, 0.4, 0.06), ice_hi, segs=16, rings=6)
    for i in range(9):                                                              # soft snow rim behind it
        a = math.pi * (0.15 + 0.9 * i / 8)
        s = rng.uniform(0.8, 1.3)
        B.add((px + 7.2 * math.cos(a), py - 4.9 * math.sin(a), 0.0), (1.3 * s, 1.1 * s, 0.7 * s), drift, segs=14, rings=8)

    # ---------------- lollipop trees with snow caps ----------------
    # no tree in the fan straight behind the stage (|x| < 0.35 |y|): only low hills behind the heads (lesson 7)
    spots = [(-19, -37), (-31, -27), (-35, -7), (-24, -52), (33, -14), (29, -8), (38, -30), (42, -3), (30, -50),
             (-34, -50), (26, -58), (-45, -41), (48, -46)]
    for k, (x, y) in enumerate(spots):
        s = rng.uniform(0.85, 1.2)
        B.cyl((x, y, 0.0), 0.55 * s, 5.5 * s, trunk)
        cz = 5.5 * s + 2.4 * s
        B.add((x, y, cz), (3.0 * s, 3.0 * s, 2.8 * s), leaf[k % len(leaf)], segs=22, rings=12)
        B.add((x, y, cz + 1.25 * s), (2.55 * s, 2.55 * s, 1.75 * s), drift, segs=20, rings=10)       # snow cap
        B.add((x, y, 0.0), (1.5 * s, 1.5 * s, 0.5 * s), drift, segs=14, rings=8)                      # snow at the foot

    # ---------------- front layer (y -6 .. -12): cameras circle the friends out to about 18 studs, so inside
    # that ring the snow only ripples (0.4 or lower, under a ground camera); real piles start outside it ----------
    for x, y, rx in ((-13.0, -9.5, 2.4), (-6.0, -10.5, 1.9), (4.5, -11.0, 2.2), (9.5, -9.0, 1.6), (-15.5, -3.0, 1.8)):
        B.add((x, y, 0.0), (rx, rx * 0.8, 0.38), drift, segs=18, rings=6)
    for x, y, rx, rz in ((-21.0, -5.0, 2.0, 1.5), (21.0, -4.0, 2.2, 1.4), (22.5, -10.0, 1.6, 1.1),
                         (-17.5, -13.5, 1.8, 1.2), (4.0, -20.5, 2.2, 1.3), (-3.5, -21.0, 1.7, 1.0)):
        B.add((x, y, 0.0), (rx * 1.12, rx * 0.95, 0.3), shade, segs=18, rings=6)
        B.add((x, y, 0.0), (rx, rx * 0.8, rz), drift, segs=18, rings=10)
    # ---------------- drifts everywhere else (middle layer and sides) ----------------
    for k in range(34):
        a, r = rng.uniform(math.pi * 0.95, math.pi * 2.05), rng.uniform(14, 62)
        x, y = math.cos(a) * r * 1.3, math.sin(a) * r
        if not _free(x, y, 1.5) or math.hypot(x, y) < 22:
            continue
        s = rng.uniform(1.0, 2.1)
        B.add((x, y, 0.0), (1.9 * s, 1.6 * s, 0.3), shade, segs=16, rings=6)
        B.add((x, y, 0.0), (1.7 * s, 1.4 * s, 1.0 * s), drift, segs=16, rings=10)

    # ---------------- footprint trail from the yard to the snow house door ----------------
    n = 17
    for k in range(n):
        t = k / (n - 1)
        x = -1.5 + (hx + 0.2 + 1.5) * t + math.sin(t * math.pi * 2) * 1.6
        y = -7.6 + (hy + 8.0 + 7.6) * t
        side = 0.42 if k % 2 else -0.42
        B.add((x + side, y, 0.0), (0.3, 0.44, 0.035), shade, segs=10, rings=6)

    # ---------------- little ice pebbles and snow lumps (none on the yard or right before the camera) -------------
    for k in range(150):
        x, y = rng.uniform(-60, 60), rng.uniform(-60, 30)
        if (x / 11.6) ** 2 + (y / 7.6) ** 2 < 1.0:
            continue
        if -9 < x < 9 and y > 4:
            continue
        if _on_slope(x, y) and slope_z(x, y) > 0.05 or math.hypot(x - hx, y - hy) < 6.5:
            continue
        if ((x - px) / 7.2) ** 2 + ((y - py) / 4.9) ** 2 < 1.0:
            continue
        m = pebble[k % len(pebble)]
        r = rng.uniform(0.22, 0.42)
        B.add((x, y, 0.05), (r, r * 0.9, r * 0.6), m, segs=8, rings=5)

    # ---------------- far layer: round snow hills in lilac and sky blue ----------------
    for k in range(9):
        x = -170 + k * 42 + rng.uniform(-8, 8)
        y = rng.uniform(-150, -110)
        B.add((x, y, -10), (rng.uniform(40, 60), rng.uniform(22, 32), rng.uniform(22, 34)), hill[k % 3], segs=24)
    for side in (-1, 1):
        B.add((side * 120, -40, -12), (50, 70, 26), hill[1], segs=24)
    for k in range(5):                                   # a few far hills on the camera side too (reverse shots)
        B.add((-150 + k * 75 + rng.uniform(-10, 10), rng.uniform(150, 175), -10),
              (rng.uniform(45, 60), 26, rng.uniform(18, 26)), hill[(k + 1) % 3], segs=24)
    B.build()
