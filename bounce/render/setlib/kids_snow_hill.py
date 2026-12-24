"""kids_snow_hill: daytime snowy hill for the kids-animation style (saved set; metadata in kids_snow_hill.json).

The winter partner of kids_meadow, same round-blob shapes. Actors stand on a flat packed-snow yard at the origin
(a slightly bluer oval, 11 x 7). Behind them (-y): a plain round snow house at (-9, -26) with a round door and one small warm
window (a whole wooden cross in front of the glass); a gentle sled slope that comes down from its top at (20, -33, z 6) to its foot near
(13, -15.5), with a smooth blue track and a flag line (poles, one sagging rope, half-moon cloth flags); a small frozen pond at (-22, -16);
round-crowned trees in frosty teal (a big ball with lobes, snow lying on each); low snow drifts, a footprint trail to the house and little ice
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

    def add(self, center, radii, material, segs=20, rings=12, axes=None):
        """axes = (ax, ay, az): three unit vectors the blob's own x, y, z point along (a round window that lies
        flat ON a curved wall, not across it)."""
        bm = self.parts.setdefault(material, bmesh.new())
        geom = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        for v in geom["verts"]:
            lx, ly, lz = v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]
            if axes is None:
                v.co.x, v.co.y, v.co.z = center[0] + lx, center[1] + ly, center[2] + lz
            else:
                v.co.x, v.co.y, v.co.z = (center[i] + lx * axes[0][i] + ly * axes[1][i] + lz * axes[2][i] for i in range(3))

    def bar(self, a, b, r, material, segs=8):
        """A round stick from a to b (window bars, the rope of the flag line)."""
        from mathutils import Vector
        bm = self.parts.setdefault(material, bmesh.new())
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        u = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        w = t.cross(u)
        rows = []
        for p, k in ((a - t * r * 0.6, 0.55), (a, 1.0), (b, 1.0), (b + t * r * 0.6, 0.55)):
            rows.append([bm.verts.new(p + (u * math.cos(2 * math.pi * i / segs) + w * math.sin(2 * math.pi * i / segs)) * r * k)
                         for i in range(segs)])
        for A, B_ in zip(rows, rows[1:]):
            for i in range(segs):
                bm.faces.new((A[i], A[(i + 1) % segs], B_[(i + 1) % segs], B_[i]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])

    def taper(self, base, zr, material, segs=16):
        """A round trunk whose radius changes smoothly: zr = [(z, r), ...] from the ground up (one skin, no joint)."""
        bm = self.parts.setdefault(material, bmesh.new())
        rows = [[bm.verts.new((base[0] + r * math.cos(2 * math.pi * i / segs), base[1] + r * math.sin(2 * math.pi * i / segs),
                               base[2] + z)) for i in range(segs)] for z, r in zr]
        for A, B_ in zip(rows, rows[1:]):
            for i in range(segs):
                bm.faces.new((A[i], A[(i + 1) % segs], B_[(i + 1) % segs], B_[i]))
        bm.faces.new(rows[-1])

    def fan(self, pts, material):
        """A flat piece: pts[0] is the middle, the rest go round it (cloth flags)."""
        bm = self.parts.setdefault(material, bmesh.new())
        vs = [bm.verts.new(p) for p in pts]
        for i in range(1, len(vs) - 1):
            bm.faces.new((vs[0], vs[i], vs[i + 1]))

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


def ground_kind(x, y):
    """sets.ground_kind: snow everywhere (the pond's ice too)."""
    return "snow"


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


def _drift(B, x, y, rx, rz, m, k):
    """A snow drift the wind left: wide and low, two or three soft mounds run together, straight on the snow
    (no darker dish under it: that made a bun on a plate)."""
    sg = 1 if k % 2 else -1
    B.add((x, y, 0.0), (rx * 1.3, rx * 1.0, rz * 0.62), m, segs=20, rings=10)
    B.add((x + sg * rx * 0.95, y + rx * 0.25, 0.0), (rx * 0.85, rx * 0.7, rz * 0.4), m, segs=16, rings=8)
    if k % 3:
        B.add((x - sg * rx * 0.8, y - rx * 0.3, 0.0), (rx * 0.7, rx * 0.55, rz * 0.3), m, segs=16, rings=8)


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
    # ONE warm window (two round yellow windows over the door made the house a staring face): small, lying flat
    # on the dome, a soft snow frame round it, a whole wooden cross IN FRONT of the glass, snow on the sill
    a = math.radians(47)
    wz = 3.3
    rho = 5.0 * math.sqrt(1 - (wz / 6.5) ** 2)
    nh, nz = rho / 25.0, wz / 42.25
    ln = math.hypot(nh, nz)
    nh, nz = nh / ln, nz / ln
    n_ = (nh * math.sin(a), nh * math.cos(a), nz)                                    # out of the wall
    t_ = (math.cos(a), -math.sin(a), 0.0)                                            # along the wall
    w_ = (-nz * math.sin(a), -nz * math.cos(a), nh)                                  # up the wall
    wc = (hx + rho * math.sin(a), hy + rho * math.cos(a), wz)
    at = lambda dn, dt=0.0, dw=0.0: tuple(wc[i] + n_[i] * dn + t_[i] * dt + w_[i] * dw for i in range(3))
    axes = (t_, n_, w_)
    B.add(at(0.0), (0.98, 0.34, 0.98), drift, segs=20, rings=10, axes=axes)          # soft snow frame
    B.add(at(0.12), (0.7, 0.3, 0.7), window, segs=20, rings=10, axes=axes)           # the glass
    B.bar(at(0.42, -0.62), at(0.42, 0.62), 0.065, door)                              # the cross, whole, in front
    B.bar(at(0.42, 0.0, -0.62), at(0.42, 0.0, 0.62), 0.065, door)
    B.add(at(0.3, 0.0, -0.95), (0.95, 0.42, 0.26), drift, segs=14, rings=6, axes=axes)   # snow on the sill

    # ---------------- sled slope, back right ----------------
    B.sheet(2.0, -50.0, 38.0, -11.0, 36, 39, lambda x, y: slope_z(x, y) - 0.04, drift)

    B.strip(lambda t, d: (TOP[0] + _DX * t - _UY * d, TOP[1] + _DY * t + _UX * d), -0.04, 1.06, -1.5, 1.5, 40, 4,
            lambda x, y: slope_z(x, y) + 0.05, shade)                                # the smooth sled track
    def _mix(c0, c1, u):
        h = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02X%02X%02X" % tuple(int(round(p + (q - p) * u)) for p, q in zip(h(c0), h(c1)))
    nb = 22                                              # run-out (2026-12-23): the packed track opens out and fades
    for kk in range(nb):                                 # into the ground snow's own tone, in 22 fine steps of one tone each: no rim, no dish, no stripes
        t0_, t1_ = 1.06 + 0.0098 * kk, 1.06 + 0.0098 * (kk + 1) + 0.0005
        wid = lambda t: 1.5 + 1.9 * ((t - 1.06) / (0.0098 * nb)) ** 1.4
        B.strip(lambda t, d: (TOP[0] + _DX * t - _UY * d * wid(t), TOP[1] + _DY * t + _UX * d * wid(t)), t0_, t1_, -1.0, 1.0,
                1, 6, lambda x, y: slope_z(x, y) + 0.05 - 0.0016 * (kk + 1),
                mat("snow_runout%d" % kk, _mix("#A3BBD9", "#B8CCE5", (kk + 1.0) / nb), 0.9))
    # a flag line beside the run (far side from the stage): three poles, ONE sagging rope from top to top, and
    # half-moon cloth flags hanging from the rope by their straight edge (the same line as on kids_track)
    poles = []
    for t in (0.0, 0.5, 1.0):
        px = TOP[0] + _DX * t + _UY * -5.0
        py = TOP[1] + _DY * t + _UX * 5.0
        pz = slope_z(px, py)
        B.cyl((px, py, pz - 0.3), 0.16, 3.5, trunk, segs=10)
        B.add((px, py, pz + 3.3), (0.3, 0.3, 0.3), drift, segs=10, rings=6)
        B.add((px, py, pz), (0.6, 0.6, 0.25), drift, segs=10, rings=6)                 # snow at the foot
        poles.append((px, py, pz + 3.0))
    k = 0
    for (ax, ay, az), (bx, by, bz) in zip(poles, poles[1:]):
        ln = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / ln, (by - ay) / ln
        rope = [(ax + (bx - ax) * i / 14, ay + (by - ay) * i / 14, az + (bz - az) * i / 14 - 0.9 * 4 * (i / 14) * (1 - i / 14))
                for i in range(15)]
        for p, q in zip(rope, rope[1:]):
            B.bar(p, q, 0.045, door, segs=5)
        for i in range(1, 7):
            u = i / 7
            cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u
            cz = az + (bz - az) * u - 0.9 * 4 * u * (1 - u) - 0.03
            slope_ = (bz - az) / ln - 0.9 * 4 * (1 - 2 * u) / ln                     # the rope's own tilt here
            r = 0.5
            B.fan([(cx, cy, cz)] + [(cx - dx * r * math.cos(th), cy - dy * r * math.cos(th) + 0.02 * math.sin(3 * th),
                                     cz - slope_ * r * math.cos(th) - r * 1.15 * math.sin(th))
                                    for th in [math.pi * j / 10 for j in range(11)]], flags[k % 2])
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
    import random as _random
    for k, (x, y) in enumerate(spots):                   # the meadow's tree in winter (2026-12-23; it was one ball on a
        s = rng.uniform(0.85, 1.2)                       # stick): a trunk that spreads at the foot, a crown of one big
        r2 = _random.Random(977 + k)                     # ball with lobes round it, snow lying on top of each
        lf = leaf[k % len(leaf)]
        B.taper((x, y, -0.1), [(0.0, 1.0 * s), (0.25 * s, 0.84 * s), (0.6 * s, 0.7 * s), (1.1 * s, 0.6 * s), (1.9 * s, 0.53 * s),
                               (3.2 * s, 0.49 * s), (6.0 * s, 0.45 * s)], trunk)      # one skin: wide at the root, slowly
                                                                                     # slimmer up to the crown (no joint)
        cz, r = 5.5 * s + 2.4 * s, 2.7 * s
        B.add((x, y, cz), (r, r, r * 0.93), lf, segs=40, rings=20)
        B.add((x, y, cz + 0.42 * r), (r * 0.88, r * 0.88, r * 0.62), drift, segs=40, rings=20)        # snow on the crown
        a0 = r2.uniform(0, 6.28)
        for j in range(5):                                # lobes round the middle, each with its own little snow cap
            a = a0 + 2 * math.pi * j / 5 + r2.uniform(-0.25, 0.25)
            rr = r * r2.uniform(0.5, 0.62)
            lx, ly, lz = x + math.cos(a) * r * 0.74, y + math.sin(a) * r * 0.74, cz + r * r2.uniform(-0.3, 0.12)
            B.add((lx, ly, lz), (rr, rr, rr * 0.92), lf, segs=24, rings=12)
            B.add((lx, ly, lz + 0.4 * rr), (rr * 0.86, rr * 0.86, rr * 0.6), drift, segs=24, rings=12)
        B.add((x, y, 0.0), (1.7 * s, 1.7 * s, 0.5 * s), drift, segs=14, rings=8)                      # snow at the foot

    # ---------------- front layer (y -6 .. -12): cameras circle the friends out to about 18 studs, so inside
    # that ring the snow only ripples (0.4 or lower, under a ground camera); real piles start outside it ----------
    # (the ripple at 14.6, -8.4 stood at 9.5, -9.0: in the lane of the sled, which ran through it)
    for x, y, rx in ((-13.0, -9.5, 2.4), (-6.0, -10.5, 1.9), (4.5, -11.0, 2.2), (14.6, -8.4, 1.6), (-15.5, -3.0, 1.8)):
        B.add((x, y, 0.0), (rx, rx * 0.8, 0.38), drift, segs=18, rings=6)
    for x, y, rx, rz in ((-21.0, -5.0, 2.0, 1.5), (21.0, -4.0, 2.2, 1.4), (22.5, -10.0, 1.6, 1.1),
                         (-17.5, -13.5, 1.8, 1.2), (4.0, -20.5, 2.2, 1.3), (-3.5, -21.0, 1.7, 1.0)):
        _drift(B, x, y, rx, rz, drift, int(x * 3 + y))
    # ---------------- drifts everywhere else (middle layer and sides) ----------------
    for k in range(34):
        a, r = rng.uniform(math.pi * 0.95, math.pi * 2.05), rng.uniform(14, 62)
        x, y = math.cos(a) * r * 1.3, math.sin(a) * r
        if not _free(x, y, 1.5) or math.hypot(x, y) < 22:
            continue
        s = rng.uniform(1.0, 2.1)
        _drift(B, x, y, 1.7 * s, 1.0 * s, drift, k)

    # ---------------- footprint trail from the yard to the snow house door ----------------
    n = 17
    for k in range(n):
        t = k / (n - 1)
        x = -1.5 + (hx + 0.2 + 1.5) * t + math.sin(t * math.pi * 2) * 1.6
        y = -7.6 + (hy + 8.0 + 7.6) * t
        side = 0.42 if k % 2 else -0.42
        B.add((x + side, y + (0.25 if k % 2 else 0.0), 0.0), (0.27, 0.42, 0.008), shade, segs=12, rings=4)   # flat prints, left / right in turn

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
