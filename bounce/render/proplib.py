"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import os
import random
import sys

import bmesh
import bpy

import sets as S

_CORE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core")
if _CORE not in sys.path:
    sys.path.insert(0, _CORE)
import cookie_chips as CC  # noqa: E402   core/: the giant cookie's hand-placed chips (pure python)

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


def _lathe(k, prof, color, loc=(0, 0, 0), rot=(0, 0, 0), sides=28, rough=0.6, emit=0.0):
    """A turned shape: prof = [(r, z), ...] from one end to the other, spun round z. r = 0 at an end closes it;
    a profile that goes up the outside and back down the inside makes a hollow pot (bucket, paper cone)."""
    bm = bmesh.new()
    rows = []
    for r, z in prof:
        if r <= 1e-6:
            rows.append([bm.verts.new((0, 0, z))])
        else:
            rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides), z))
                         for i in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, loc, rot, rough, emit, 0.0, True)


def _blob_disc(k, r_of, z, color, at=(0.0, 0.0), sc=(1.0, 1.0), rough=0.3, n=48, rim=None):
    """A flat patch with a wobbly outline, r = r_of(angle): water, wet sand. rim = (extra width, z of the outer
    edge): the patch gets a sloping edge down to the ground instead of a cut side."""
    bm = bmesh.new()
    c = bm.verts.new((at[0], at[1], z))
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = r_of(a)
        ring.append((a, r, bm.verts.new((at[0] + sc[0] * r * math.cos(a), at[1] + sc[1] * r * math.sin(a), z))))
    for i in range(n):
        bm.faces.new((c, ring[i][2], ring[(i + 1) % n][2]))
    if rim:
        out = [bm.verts.new((at[0] + sc[0] * (r + rim[0]) * math.cos(a), at[1] + sc[1] * (r + rim[0]) * math.sin(a), rim[1]))
               for a, r, _v in ring]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((ring[i][2], out[i], out[j], ring[j][2]))
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def _strip(k, pts, wid, color, rough=0.7):
    """A thin paper / cloth band: pts = [(x, y, z), ...] down its middle, wid = [(wx, wy, wz), ...] or one vector:
    half the band's width at each point. Seen from both sides."""
    bm = bmesh.new()
    if not isinstance(wid[0], (tuple, list)):
        wid = [wid] * len(pts)
    rows = [(bm.verts.new((p[0] - w[0], p[1] - w[1], p[2] - w[2])), bm.verts.new((p[0] + w[0], p[1] + w[1], p[2] + w[2])))
            for p, w in zip(pts, wid)]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def _chaikin(pts, times=2):
    """Round the corners of a line of points (the ends stay)."""
    for _ in range(times):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out.append(tuple(0.75 * u + 0.25 * v for u, v in zip(a, b)))
            out.append(tuple(0.25 * u + 0.75 * v for u, v in zip(a, b)))
        out.append(pts[-1])
        pts = out
    return pts


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def _cookie_wedge(k, a0, a1, off=0.0, r=0.28, h=0.12):
    """One slice of a round cookie between angles a0..a1 (degrees), pushed `off` out from the centre."""
    mid = math.radians((a0 + a1) / 2)
    ox, oy = math.cos(mid) * off, math.sin(mid) * off
    bm = bmesh.new()
    ring = [bm.verts.new((0, 0, 0))]
    n = 6
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    bm.faces.new(ring)
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    k._ob(bm, "#c98a4b", (ox, oy, 0), (0, 0, 0), 0.5, 0.0, 0.02, False)
    for j in range(2):                                                        # two choc chips per slice
        a = math.radians(a0 + (a1 - a0) * (0.33 + 0.34 * j))
        rr = r * (0.45 + 0.2 * j)
        k.box((0.06, 0.06, 0.04), (ox + rr * math.cos(a), oy + rr * math.sin(a), h + 0.01), "#3b2314", bevel=0.01)


def big_cookie(k):
    """A big round cookie (kids videos: reads clearly in a small hand)."""
    k.cyl(0.62, 0.18, (0, 0, 0.09), "#c98a4b", sides=28, bevel=0.05)
    rng = random.Random(5)
    for _ in range(9):
        a, r = rng.uniform(0, 6.283), rng.uniform(0.1, 0.48)
        k.box((0.1, 0.1, 0.05), (r * math.cos(a), r * math.sin(a), 0.19), "#3b2314", bevel=0.015)


def cookie_piece(k):
    """A quarter of a big cookie (after "break"; what each friend gets and eats)."""
    _cookie_wedge(k, -45, 45, r=0.6, h=0.18)


def cookie_pieces(k):
    """A big cookie just broken into four quarters, spread apart in the hand."""
    for q in range(4):
        _cookie_wedge(k, q * 90 + 3, q * 90 + 87, off=0.16, r=0.62, h=0.18)


# ---- the giant cookie (2026-12-25, giant_cookie film). No face, no limbs: it is only a cookie. -------------------
COOKIE_R, COOKIE_T = 3.3, 0.86          # rolling radius and thickness (a friend is about 5 tall: the cookie is bigger)
COOKIE_DOUGH, COOKIE_EDGE, COOKIE_CRUMB, COOKIE_CHIP = "#e3b06c", "#d9a25e", "#f3d9a4", "#5a3320"
# the rim: five tones in four small steps from the dough to the baked edge (half the first contrast: two clear
# wavy borders read as a map or a fried egg, VP 2026-12-25)
COOKIE_TONES = ["#e3b06c", "#e1ad69", "#dea965", "#dca662", "#d9a25e"]
COOKIE_GRAIN = "#ecc283"
_MELLOW_BITE = [(-6.0 + 9.5 * i, 0.5) for i in range(-2, 3)]        # five tooth scoops side by side = one big mouth


def _cookie_disc(k, R, T, bites=(), seed=3, chips=13, wobble=0.012, outline=None, up=True, both=True, cracks=0, chip_k=1.0,
                 chip_tab=None, dents=None, grains=None):
    """A baked cookie. Built lying (axis z, middle at z 0) then stood on its rim (plane x-z, axis y, lowest point at
    z 0) when up. The rim is truly round: its radius never passes R and touches R all the way round except inside a
    bite, so it rolls on roll_r = R. ONE closed mesh with four colours: dough, a blend tone, the baked rim (its width
    wanders, and it does not follow a bite), and pale crumb on the bitten wall, which is a real wall from the top
    face to the bottom face. The middle of each face is one flat piece (a pole of slivers shaded as a navel)."""
    rng = random.Random(seed)
    SEG, RINGS = 216, 22
    ph = [rng.uniform(0, 6.283) for _ in range(10)]

    def rho(a):                                                   # outline radius in direction a (star shaped)
        if outline:
            r = R * outline(a)
        else:
            r = R * (1.0 - wobble * (0.5 + 0.5 * math.sin(5 * a + ph[0])) * (0.5 + 0.5 * math.sin(9 * a + ph[1])))
        bit = False
        for (cx, cy, b) in bites:
            c = math.hypot(cx, cy)
            phi = a - math.atan2(cy, cx)
            sn = c * math.sin(phi)
            if abs(sn) < b and math.cos(phi) > 0:
                d = c * math.cos(phi) - math.sqrt(b * b - sn * sn)
                if d < r:
                    r, bit = d, True
        return r, bit

    def hump(x, y):
        w = min(1.0, max(0.0, (math.hypot(x, y) / R - 0.13) / 0.4))       # none in the middle: it is flat there
        w = w * w * (3 - 2 * w)
        return w * (0.05 * math.sin(1.7 * x / R * 3 + ph[2]) * math.sin(1.3 * y / R * 3 + ph[3])
                    + 0.035 * math.sin(3.1 * x / R * 3 + ph[4]) * math.cos(2.7 * y / R * 3 + ph[5])) * T

    def dent(x, y, sgn):                                          # a few very shallow hand-placed dents (no cracks)
        z = 0.0
        for (dx, dy, dr, dd) in (dents or {}).get(sgn, ()):
            u = math.hypot(x / R - dx, y / R - dy) / dr
            if u < 1.0:
                z -= dd * T * (1 - u * u) ** 2
        return z

    def half(u, bit, uu):                                         # half thickness; uu = r / the unbitten outline
        base = T * 0.5 * max(0.0, 1.0 - max(0.0, (uu - 0.3) / 0.7) ** 4) ** 0.42      # a baked edge is round
        if bit:
            return max(base, T * 0.12) if uu > 0.93 else base     # a bite through the round edge still has a wall
        return base

    out = [rho(2 * math.pi * j / SEG) for j in range(SEG)]
    full = [R * (outline(2 * math.pi * j / SEG) if outline else 1.0) for j in range(SEG)]

    NB = len(COOKIE_TONES) - 1                                    # colour borders

    def edges(a):                                                 # the borders, inner to outer (true radius): each
        e1 = 0.83 + 0.045 * math.sin(3 * a + ph[6]) + 0.03 * math.sin(7 * a + ph[7]) + 0.015 * math.sin(13 * a + ph[8])
        e0 = e1 - 0.13 - 0.05 * math.sin(4 * a + ph[9])           # wanders a little differently
        return [e0 + (e1 - e0) * i / (NB - 1) + 0.012 * math.sin((5 + 2 * i) * a + ph[i]) * (0 < i < NB - 1) for i in range(NB)]

    def tone(x, y):                                               # 0 dough ... NB baked rim: by the true radius
        a = math.atan2(y, x)
        rr = math.hypot(x, y) / (R * (outline(a) if outline else 1.0))
        return sum(1 for e in edges(a) if rr > e + 1e-4)

    def crumb_u(j):                                               # where the crumb begins on the top face in a bite:
        a = 2 * math.pi * j / SEG                                 # softly uneven, not a knife-straight line
        return 0.945 + 0.020 * math.sin(9 * a + ph[2]) + 0.010 * math.sin(15 * a + ph[3])     # slow, round waves (fast ones drew points)

    def rings(j):                                                 # rings run ALONG the colour borders, so the borders
        k0 = full[j] / max(out[j][0], 1e-6)                       # are smooth wavy lines, not steps of faces
        last = crumb_u(j) if out[j][1] else 0.965
        us, lo = [], 0.13
        for i, e in enumerate(edges(2 * math.pi * j / SEG)):
            lo = min(max(e * k0, lo + 0.006), last - 0.006 * (NB - i))
            us.append(lo)
        return [0.13] + [0.13 + (us[0] - 0.13) * (i / (RINGS - 3)) ** 0.85 for i in range(1, RINGS - 3)] + us + [last, 1.0]

    bm = bmesh.new()
    rims = {}
    for sgn in (1, -1):
        grid = []
        for j in range(SEG):
            a = 2 * math.pi * j / SEG
            r, bit = out[j]
            row = []
            for u in rings(j):
                x, y = r * u * math.cos(a), r * u * math.sin(a)
                uu = r * u / full[j] if bit else u                # unbitten: the edge closes to a line all the way round
                z = half(u, bit, uu) + ((hump(x, y) + dent(x, y, sgn)) * (1 - uu ** 4) if sgn > 0 or both else 0.0)
                row.append(bm.verts.new((x, y, sgn * z)))
            grid.append(row)
        rims[sgn] = [row[-1] for row in grid]
        f = bm.faces.new([grid[j][0] for j in range(SEG)][::sgn])  # the flat middle, one piece
        f.material_index = 0
        for j in range(SEG):
            j2 = (j + 1) % SEG
            for i in range(len(grid[j]) - 1):
                q = (grid[j][i], grid[j2][i], grid[j2][i + 1], grid[j][i + 1])
                try:
                    f = bm.faces.new(q if sgn > 0 else q[::-1])
                except ValueError:
                    continue
                f.material_index = tone(sum(v.co.x for v in q) / 4, sum(v.co.y for v in q) / 4)
                seg = 2 * math.pi * max(out[j][0], out[j2][0]) / SEG
                if out[j][1] and out[j2][1] and i == len(grid[j]) - 2:
                    f.material_index = NB + 1                     # the crumbly top edge of the bite
                elif max((q[0].co - q[1].co).length, (q[3].co - q[2].co).length) > 3.0 * seg + 0.02 * R:
                    f.material_index = NB + 1                     # a face stretched across the step into a bite is
                                                                  # part of the bitten wall (it drew dark saw-teeth)
    for j in range(SEG):                                          # the bitten wall, top rim to bottom rim: crumb
        j2 = (j + 1) % SEG
        a, b, c, d = rims[1][j], rims[1][j2], rims[-1][j2], rims[-1][j]
        if (a.co - d.co).length > 1e-4 or (b.co - c.co).length > 1e-4:
            try:
                f = bm.faces.new((a, d, c, b)) if (a.co - d.co).length > 1e-4 and (b.co - c.co).length > 1e-4 else \
                    bm.faces.new((a, d, c) if (b.co - c.co).length <= 1e-4 else (a, c, b))
                f.material_index = NB + 1 if (out[j][1] or out[j2][1]) else NB
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    rot = (90, 0, 0) if up else (0, 0, 0)
    loc = (0, 0, R) if up else (0, 0, T * 0.5)
    ob = k._ob(bm, COOKIE_DOUGH, loc, rot, 0.85, 0.0, 0.0, True)
    for c in COOKIE_TONES[1:]:
        ob.data.materials.append(_m(c, 0.85))
    ob.data.materials.append(_m(COOKIE_CRUMB, 0.9, 0.22))        # the inside glows a little: paler than the crust in any light
    for pl in ob.data.polygons:
        if pl.material_index == NB + 1:
            pl.use_smooth = False

    def put(x, y, z):                                             # lying coordinates -> prop space
        return (x, -z, y + R) if up else (x, y, z + T * 0.5)

    def surf(x, y, sgn=1):
        a = math.atan2(y, x)
        j = int(round(a / (2 * math.pi) * SEG)) % SEG
        uu = math.hypot(x, y) / full[j]
        return half(0.0, False, uu) + (hump(x, y) + dent(x, y, sgn)) * (1 - uu ** 4)

    def clear(x, y, m):
        r = math.hypot(x, y)
        if r > rho(math.atan2(y, x))[0] - m:
            return False
        return all(math.hypot(x - cx, y - cy) > b + m for (cx, cy, b) in bites)

    def in_row(x, y, done):                                       # would this chip stand in a line with two others?
        for i1 in range(len(done)):
            for i2 in range(i1 + 1, len(done)):
                (x1, y1, _), (x2, y2, _) = done[i1], done[i2]
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 1e-6 or max(math.hypot(x - x1, y - y1), math.hypot(x - x2, y - y2), L) > 0.62 * R:
                    continue
                if abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / L < 0.075 * R:
                    return True
        return False

    def chip(x, y, cr, kind, spin, sgn, squash=None):
        sc = ((1.0, squash or 0.86, 0.62), (1.25, 0.72, 0.55), (0.95, 0.9, 0.7))[kind]
        z = sgn * (surf(x, y, sgn) - cr * sc[2] * 0.5)            # sunk about half: only the top half shows
        erot = (math.radians(90), spin, 0.0) if up else (0.0, 0.0, spin)
        if kind == 2:                                             # a chunk: a soft-cornered block
            ob = k.box((cr * 1.5, cr * 1.35, cr * 1.1), put(x, y, z), COOKIE_CHIP, rough=0.55, bevel=cr * 0.4)
        else:
            ob = k.sphere(cr, put(x, y, z), COOKIE_CHIP, scale=sc, rough=0.55)
        ob.rotation_euler = erot

    for sgn in ((1, -1) if both else (1,)):
        done, tries = [], 0
        if chip_tab is not None:                                  # chips placed BY HAND (core/cookie_chips.py: no
            for (cx, cy, cs, kind, spin) in chip_tab.get(sgn, ()):    # faces at any angle); a bite takes its chips along
                x, y, cr = cx * R, cy * R, cs * R
                if clear(x, y, cr * 0.9):
                    done.append((x, y, cr))
                    chip(x, y, cr, kind, math.radians(spin), sgn)
        # (the old way, chips scattered by the seed: three kinds, half sunk, never three in a line. It kept making
        # faces at some angle, so no giant cookie uses it any more.)
        while chip_tab is None and len(done) < chips and tries < 6000:
            tries += 1
            a, r = rng.uniform(0, 6.283), R * math.sqrt(rng.uniform(0.09 if chips > 6 else 0.0, 0.72))
            x, y, cr = r * math.cos(a), r * math.sin(a), R * chip_k * rng.choice((0.058, 0.07, 0.07, 0.085, 0.1))
            if not clear(x, y, cr * 0.9) or any(math.hypot(x - px, y - py) < (cr + pr) * 1.6 for px, py, pr in done) \
                    or in_row(x, y, done):
                continue
            done.append((x, y, cr))
            chip(x, y, cr, len(done) % 3, rng.uniform(0, 3.14), sgn, squash=rng.uniform(0.78, 0.95))
        for (gx, gy, gr) in (grains or {}).get(sgn, ()):          # baked crumb grains: specks of the dough's own colour
            x, y, r = gx * R, gy * R, gr * R
            if clear(x, y, 0.06 * R) and all(math.hypot(x - px, y - py) > pr * 1.5 for px, py, pr in done):
                k.sphere(r, put(x, y, sgn * (surf(x, y, sgn) - r * 0.25)), COOKIE_GRAIN, scale=(1.0, 0.85, 0.6), rough=0.9)
        for _ in range(cracks):                                   # short baked cracks (off by default: beside two chips a crack reads as a brow or a mouth)
            a, r = rng.uniform(0, 6.283), R * rng.uniform(0.3, 0.7)
            x, y, d = r * math.cos(a), r * math.sin(a), rng.uniform(0, 6.283)
            pts, ok = [], True
            for i in range(5):
                px = x + (i - 2) * 0.048 * R * math.cos(d) + rng.uniform(-0.009, 0.009) * R
                py = y + (i - 2) * 0.048 * R * math.sin(d) + rng.uniform(-0.009, 0.009) * R
                ok = ok and clear(px, py, 0.03 * R) and all(math.hypot(px - cx, py - cy) > cr * 1.2 for cx, cy, cr in done)
                pts.append(put(px, py, sgn * (surf(px, py) - 0.006 * R)))
            if ok:
                _tube(k, pts, 0.011 * R, "#b87a3d", sides=5, rough=0.9)
    return rho


def _cookie_crumbs(k, spots, seed=1):
    """A few crumbs lying still on the ground by a bite (never flying)."""
    rng = random.Random(seed)
    for (x, y) in spots:
        for _ in range(3):
            r = rng.uniform(0.06, 0.13)
            k.sphere(r, (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), r * 0.55), rng.choice((COOKIE_CRUMB, COOKIE_DOUGH)),
                     scale=(1, rng.uniform(0.7, 1.0), 0.7), rough=0.9)


def _big_cookie(k, bites=(), up=True, both=True):
    """The one giant cookie of the story (whole, bitten, shared): the same hand-placed chips, dents and grains."""
    CC.check()
    return _cookie_disc(k, COOKIE_R, COOKIE_T, bites=bites, seed=3, up=up, both=both,
                        chip_tab={1: CC.BIG_FRONT, -1: CC.BIG_BACK}, dents={1: CC.DENTS_FRONT, -1: CC.DENTS_BACK},
                        grains={1: CC.grains(31, 16), -1: CC.grains(32, 16)})


def giant_cookie(k):
    """The giant cookie, whole, standing on its rim (bigger than a friend). Origin = the lowest point of the rim;
    it rolls along its local x (propinfo pivot = its centre, roll_r = its radius; plan: "roll": true, on a hill
    "roll": "slope")."""
    _big_cookie(k)


def giant_cookie_bitten(k):
    """The same cookie after Mellow's CHOMP: one mouthful out of the leading (+x) rim at mouth height. Same chips
    as giant_cookie, so it can replace it on a cut."""
    _big_cookie(k, bites=CC.bite(CC.BITTEN_ANG, **CC.MELLOW_BITE))


def giant_cookie_shared(k):
    """The cookie lying on the grass for the munching at the end: Mellow's big bite (+x) and three friend-size
    bites round the rim, one for each friend who sits there, and a few still crumbs."""
    bites = CC.bite(0.0, **CC.MELLOW_BITE) + CC.bite(100.0, 0.8, 0.9) + CC.bite(182.0, 0.8, 1.1) + CC.bite(265.0, 0.8, 0.9)
    _big_cookie(k, bites=bites, up=False, both=False)
    R = COOKIE_R
    _cookie_crumbs(k, [(R * 1.0 * math.cos(math.radians(a)), R * 1.0 * math.sin(math.radians(a))) for a in (0, 100, 182, 265)], seed=4)


def giant_cookie_piece(k):
    """A broken-off piece of the giant cookie for one hand (two hands for a small friend): a chunky lump with a
    baked top, a pale broken side and three chips in one bent row."""
    CC.check()
    R, T = 0.66, 0.36
    _cookie_disc(k, R, T, bites=[(R * 1.15, 0.0, R * 0.5), (-R * 1.2, R * 0.3, R * 0.55)], seed=8, outline=CC.piece_outline(),
                 up=False, both=False, chip_tab={1: CC.PIECE_FRONT}, grains={1: CC.grains(33, 5, 0.5)})

def toy_drum(k):
    """A small rope-tuned toy drum standing on its lower hoop (film "walking_rock"). The cord runs hoop to hoop through
    both hoops, and a leather ear draws its two strands together over every lower corner, as on a real one."""
    R, H, HR, n = 0.61, 0.96, 0.68, 8                       # shell radius, height, hoop radius, cord corners per hoop
    red, gold, cord, skin, worn, ear = "#e8584c", "#f7c350", "#fff6e2", "#fdf0d2", "#f3deb4", "#a9673a"
    hh = 0.165                                              # hoop height
    _lathe(k, [(R, 0.06), (R + 0.012, H * 0.5), (R, H - 0.06)], red, sides=48, rough=0.38)
    for z0, up in ((0.0, -1), (H - hh, 1)):                  # the hoops: wooden bands, a little wider than the shell
        a, b, t = R - 0.03, HR, 0.035
        _lathe(k, [(a, z0 + t), (a + t, z0), (b - t, z0), (b, z0 + t), (b, z0 + hh - t), (b - t, z0 + hh), (a + t, z0 + hh),
                   (a, z0 + hh - t), (a, z0 + t)], gold, sides=48, rough=0.42)
        zs = z0 + hh - 0.075 if up > 0 else z0 + 0.075       # the skin lies lower than the hoop's edge and sags a little
        prof = [(a + 0.02, zs + up * 0.012), (R * 0.86, zs), (R * 0.62, zs - up * 0.012), (R * 0.40, zs - up * 0.022)]
        _lathe(k, prof, skin, sides=48, rough=0.26)
        _lathe(k, [(R * 0.40, zs - up * 0.022), (R * 0.2, zs - up * 0.027), (0.0, zs - up * 0.029)], worn, sides=48, rough=0.3)
    zt, zb, ro = H - hh * 0.5, hh * 0.5, HR + 0.022
    at = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
    st = 2 * math.pi / n
    for i in range(n):
        a0 = i * st                                          # lower corner here, upper corners half a step to each side
        ze = 0.36                                            # the ear: the two strands run side by side below it
        for sd in (-1, 1):
            at_, ae = a0 + sd * st / 2, a0 + sd * 0.05
            pts = [at(ro, at_, zt), at(R + 0.065, at_ - sd * 0.02, H - hh - 0.02)]
            for u in (0.25, 0.5, 0.75):
                pts.append(at(R + 0.055, at_ + (ae - at_) * u, (H - hh - 0.02) + (ze - (H - hh - 0.02)) * u))
            pts += [at(R + 0.055, ae, ze), at(R + 0.055, ae, hh + 0.03), at(ro, a0 + sd * 0.03, zb)]
            _tube(k, pts, 0.026, cord, sides=8, rough=0.7)
        for a, z in ((a0, zb), (a0 + st / 2, zt)):           # the cord goes through the hoop: a small knot of cord in it
            k.sphere(0.045, at(HR + 0.004, a, z), cord, rough=0.7)
        k.box((0.085, 0.17, 0.15), at(R + 0.062, a0, ze - 0.01), ear, rot=(0, 0, math.degrees(a0)), rough=0.62, bevel=0.03)


def drum_stick(k):
    """One short wooden drumstick, the grip end at the root, the round tip up."""
    _lathe(k, [(0.0, 0.0), (0.055, 0.012), (0.072, 0.05), (0.07, 0.42), (0.05, 1.02), (0.046, 1.1)], "#e2b277", sides=16, rough=0.45)
    k.sphere(0.11, (0, 0, 1.18), "#f7c350", scale=(1, 1, 1.1), rough=0.35)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def swing_frame(k):
    """swing_set without the seats and ropes (the "swing" verb adds moving swing_seat_* props)."""
    wood = "#8b5a2b"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)


def _swing_seat(color, half):
    """One seat board hanging on two ropes. Origin = the pivot on the top bar (z 6.9 in swing_set space), so the
    prop's pitch swings it. half = half the distance between the ropes (wider than a kids head)."""
    def build_(k):
        rope = "#d6c4a8"
        for dx in (-half, half):
            k.cyl(0.06, 5.2, (dx, 0, -2.65), rope, sides=8)
            k.sphere(0.11, (dx, 0, -5.25), rope)                                        # knot under the board
        k.box((2 * half + 0.3, 0.6, 0.12), (0, 0, -5.3), color, bevel=0.04)
    return build_


def _swing_frame_kids(k):
    """The kids swing frame (2026-12-22): big enough for the friends (bar 9.9 up, 15 wide), round soft posts in a
    warm honey wood. Like a real swing: an A-frame at each end (two legs WIDE apart on the ground, meeting at the
    top), a brace across each A, the top bar lying on the two tops and reaching a little past them, a flat round
    foot under every leg."""
    wood, cap = "#d9a05b", "#f2c98a"
    for x in (-6.9, 6.9):
        for dy in (-2.6, 2.6):
            _tube(k, [(x, dy, 0.08), (x, dy * 0.5, 4.95), (x, 0.0, 9.86)], 0.3, wood, sides=14, rough=0.7)   # leg: foot out, top in
            k.sphere(0.56, (x, dy, 0.1), cap, scale=(1, 1, 0.4), rough=0.7)              # flat round foot under the leg
        k.sphere(0.48, (x, 0, 9.92), cap, rough=0.6)                                     # round cap where the legs meet
        half = 2.6 * (1 - 4.4 / 9.9)
        _tube(k, [(x, -half, 4.4), (x, half, 4.4)], 0.15, wood, sides=10, rough=0.7)     # the bar of the A
    k.cyl(0.26, 14.9, (0, 0, 9.9), wood, rot=(0, 90, 0), sides=14, rough=0.7)            # top bar, past both A tops
    for x in (-7.45, 7.45):
        k.sphere(0.3, (x, 0, 9.9), cap, scale=(0.7, 1, 1), rough=0.6)                    # round bar ends


def swing_frame_kids(k):
    """swing_set_kids without the seats and ropes (the "swing" verb adds moving swing_seatk_* props)."""
    _swing_frame_kids(k)


def swing_set_kids(k):
    """The kids swing standing still: frame + two seats (red, blue) on ropes 2 x 1.9 apart."""
    _swing_frame_kids(k)
    for x, col in ((-3.1, "#ef6a5e"), (3.1, "#4f9df0")):
        _swing_seat_kids(col, 1.9)(k, (x, 0, 9.9))


def _swing_seat_kids(color, half):
    """One kids seat: a rounded board on two thick ropes with knots. Origin = the pivot on the top bar (z 9.9 in
    swing_set_kids space). half = half the distance between the ropes."""
    def build_(k, at=(0, 0, 0)):
        rope = "#efe2c8"
        L = 9.9 - 1.66
        ox, oy, oz = at
        for dx in (-half, half):
            k.cyl(0.075, L + 0.1, (ox + dx, oy, oz - L / 2), rope, sides=8, rough=0.8)
            k.sphere(0.15, (ox + dx, oy, oz - L - 0.16), rope, rough=0.8)                # knot under the board
            k.torus(0.16, 0.05, (ox + dx, oy, oz - 0.12), "#b9c2cc", rot=(90, 0, 0), seg=14, ring=6)   # ring on the bar
        k.box((2 * half + 0.5, 0.75, 0.16), (ox, oy, oz - L - 0.08), color, bevel=0.07, rough=0.45)
    return build_


def _swing_seat_kids_v(color, half):
    """One kids seat with OPENING hangers (2026-12-23), like a real yoke swing: (1) a small board, 2.6 wide, only
    as wide as a bottom; (2) a stiff bent bow rises from each end of the board and opens out to +-half at 1.9 above
    the seat (a bow can hold that shape, a rope could not); (3) each bow ends in an eye and the rope is knotted
    into it; (4) the ropes go straight up to rings on the bar, so nothing crosses the big head; (5) the bow goes
    through the board and is held by a round nut under it. Origin = the pivot on the top bar (z 9.9); half = half
    the distance between the ropes (the same meaning and the same rope places as swing_seatk_*)."""
    def build_(k, at=(0, 0, 0)):
        rope, steel = "#efe2c8", "#b9c2cc"
        L = 9.9 - 1.66
        ox, oy, oz = at
        zs = oz - L                                                                      # seat top
        for s in (-1, 1):
            pts = []
            for i in range(13):                                                          # the bow: up, out, up again
                u = i / 12.0
                e = u * u * (3 - 2 * u)
                pts.append((ox + s * (1.05 + (half - 1.05) * e), oy, zs - 0.16 + (1.9 + 0.16) * u))
            _tube(k, pts, 0.1, steel, sides=10, rough=0.4)
            k.sphere(0.17, (ox + s * 1.05, oy, zs - 0.2), steel, scale=(1, 1, 0.7), rough=0.4)          # nut under the board
            k.torus(0.15, 0.055, (ox + s * half, oy, zs + 2.02), steel, rot=(90, 0, 0), seg=14, ring=6)  # eye on the bow
            k.sphere(0.15, (ox + s * half, oy, zs + 2.2), rope, rough=0.8)                             # rope knot in the eye
            Lr = L - 2.2
            k.cyl(0.075, Lr, (ox + s * half, oy, oz - Lr / 2), rope, sides=8, rough=0.8)
            k.torus(0.16, 0.05, (ox + s * half, oy, oz - 0.12), steel, rot=(90, 0, 0), seg=14, ring=6)   # ring on the bar
        k.box((2.6, 0.8, 0.16), (ox, oy, zs - 0.08), color, bevel=0.07, rough=0.45)
    return build_


def swing_set_kids_v(k):
    """The kids swing standing still with the yoke seats (board 2.6, ropes 2 x 1.9 apart above the bows)."""
    _swing_frame_kids(k)
    for x, col in ((-3.1, "#ef6a5e"), (3.1, "#4f9df0")):
        _swing_seat_kids_v(col, 1.9)(k, (x, 0, 9.9))


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def ball_old(k):
    """(Before 2026-12-22: a ball with 12 dark beads.) A small soccer ball for kids' hands (two hands, held in front, like big_cookie). 2026-12-20, nubi_ball."""
    r = 0.42
    k.sphere(r, (0, 0, 0), "#f8fafc", rough=0.4)
    for i in range(12):
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.085, (0.39 * x, 0.39 * y, 0.39 * z), "#111827", rough=0.4)



def ball(k):
    """A small soccer ball for kids' hands (two hands, held in front, like big_cookie): the classic pattern of
    soccer_ball at radius 0.42, centred on the root. 2026-12-20, nubi_ball; real panels 2026-12-22."""
    _soccer(k, 0.42, (0, 0, 0))


def big_tree(k):
    """A big soft lollipop tree for the kids meadow (somewhere to look behind). 2026-12-20, nubi_ball."""
    k.cyl(0.5, 4.0, (0, 0, 2.0), "#a47551", r2=0.4, sides=20, rough=0.9, bevel=0.0)
    k.sphere(2.4, (0, 0, 5.8), "#9fdcb6", scale=(1, 1, 0.9), rough=0.9)
    for (x, y, z, r) in ((-1.6, 0.4, 4.9, 1.3), (1.6, 0.2, 5.0, 1.25), (0.3, 1.2, 6.9, 1.2)):
        k.sphere(r, (x, y, z), "#b5e6c8", rough=0.9)


def _soccer_panels():
    """The classic ball pattern on the unit sphere: a truncated icosahedron, 12 pentagons + 20 hexagons, every
    corner where one pentagon and two hexagons meet. -> [(centre, [corners in order])], pentagons first."""
    g = (1 + 5 ** 0.5) / 2
    V = [(0, s1, s2 * g) for s1 in (-1, 1) for s2 in (-1, 1)]
    V = V + [(c, a, b) for (a, b, c) in V] + [(b, c, a) for (a, b, c) in V]          # icosahedron, edge 2

    def sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    def dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def unit(a):
        n = dot(a, a) ** 0.5
        return (a[0] / n, a[1] / n, a[2] / n)

    def cut(a, b):                                   # the point one third of the way from corner a to corner b
        return unit(tuple(V[a][i] * 2 / 3 + V[b][i] / 3 for i in range(3)))

    near = [[j for j in range(12) if j != i and abs(dot(sub(V[i], V[j]), sub(V[i], V[j])) - 4) < 1e-6]
            for i in range(12)]
    panels = []
    for i in range(12):                              # a pentagon around every corner of the icosahedron
        c = unit(V[i])
        u = unit(cross(c, (0.3, 0.5, 0.8)))
        w = cross(c, u)
        ring = sorted(near[i], key=lambda j: math.atan2(dot(V[j], w), dot(V[j], u)))
        panels.append((c, [cut(i, j) for j in ring]))
    for a in range(12):                              # a hexagon on every face
        for b in near[a]:
            for c in near[b]:
                if a < b < c and c in near[a]:
                    p, q = (b, c) if dot(cross(sub(V[b], V[a]), sub(V[c], V[a])), V[a]) > 0 else (c, b)
                    cen = unit(tuple(V[a][i] + V[p][i] + V[q][i] for i in range(3)))
                    panels.append((cen, [cut(a, p), cut(p, a), cut(p, q), cut(q, p), cut(q, a), cut(a, q)]))
    return panels


def _soccer(k, r, centre, white="#f7f5ee", black="#262a33", seam="#a2a3a6"):
    """One smooth mesh: every panel lies on the sphere, a thin shallow stitched groove (soft grey) runs along
    every panel edge and each panel puffs up a hair, so light shows the panels without bumps. No logo, no text;
    the generic 32-panel pattern only. About 4,300 faces."""
    from mathutils import Matrix, Vector
    SEG = 4                    # pieces along one panel edge
    SEAM = 0.024               # half width of the grey seam, in radii
    DEEP, PUFF = 0.016, 0.005  # groove depth and panel puff, in radii
    # the top of every panel is exactly at radius r (the ball touches the ground at r); grooves go inwards
    turn = Matrix.Rotation(math.radians(-58), 3, "X") @ Matrix.Rotation(math.radians(18), 3, "Z")
    bm = bmesh.new()

    def arc(a, b, n):
        return [(a.lerp(b, i / n)).normalized() for i in range(n)]

    for c, cs in _soccer_panels():
        c = turn @ Vector(c)
        cs = [turn @ Vector(p) for p in cs]
        penta = len(cs) == 5
        apo = (c - (cs[0] + cs[1]) / 2).length                       # centre to the middle of an edge
        rings = []
        for s, h in ((1.0, -DEEP - PUFF), (1 - SEAM / apo, -DEEP * 0.35 - PUFF), (1 - 2.1 * SEAM / apo, -PUFF * 0.55),
                     (1 - 4.2 * SEAM / apo, 0.0), (0.55, 0.0), (0.25, 0.0)):
            qs = [c.lerp(p, s).normalized() for p in cs]
            pts = []
            for i in range(len(qs)):
                pts += arc(qs[i], qs[(i + 1) % len(qs)], SEG)
            rings.append([bm.verts.new(p * (r * (1 + h))) for p in pts])
        mid = bm.verts.new(c * r)
        n = len(rings[0])
        for j in range(len(rings) - 1):
            for i in range(n):
                f = bm.faces.new((rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]))
                f.material_index = 2 if j == 0 else (1 if penta else 0)
        for i in range(n):
            f = bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], mid))
            f.material_index = 1 if penta else 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=r * 1e-4)       # panels share their edges: one skin
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(k.name)
    bm.to_mesh(me)
    bm.free()
    for col, rough in ((white, 0.42), (black, 0.5), (seam, 0.6)):   # soft satin, like a toy ball
        me.materials.append(_m(col, rough))
    ob = bpy.data.objects.new(k.name + "_part", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = centre
    return ob


def soccer_ball(k):
    """A classic soccer ball: 12 soft-black pentagons and 20 white hexagons, thin stitched seams. Radius 0.65,
    resting on the ground (root at the bottom; it turns about its centre: propinfo "pivot"; a plan path with
    "roll": true rolls it). 2026-12-22 (the ball with beads is soccer_ball_old)."""
    _soccer(k, 0.65, (0, 0, 0.65))


def soccer_ball_old(k):
    """(Before 2026-12-22.) A white ball with 12 dark beads: looked bumpy. Kept for old pictures."""
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    """A wooden sandbox with toys. Like a real one: four low boards with a round post at each corner, sand
    filling it almost to the top with low heaps of different sizes, a round pail (wider at the top, rolled rim,
    hoop handle) with the sand pie it made, a spade stuck in a heap (round blade, shaft, grip). The middle is
    kept free: friends jump in and lie there. Sand top 0.55."""
    wood, post, sand, damp = "#d9a05b", "#f2c98a", "#f6e2ae", "#ecd193"
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), wood, rough=0.8, bevel=0.14)
    for x in (-4.2, 4.2):
        for y in (-3.9, 3.9):
            k.cyl(0.52, 1.0, (x, y, 0.5), wood, sides=16, rough=0.8, bevel=0.1)          # corner posts
            k.sphere(0.52, (x, y, 1.0), post, scale=(1, 1, 0.35), rough=0.7)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), sand, rough=1.0, bevel=0.0)                       # sand
    for (x, y, r, h) in ((2.6, 2.1, 1.35, 0.4), (3.0, -2.75, 0.8, 0.3), (3.0, -0.9, 0.7, 0.26), (-0.6, 2.6, 0.8, 0.2)):
        k.sphere(r, (x, y, 0.5), "#e2bd78", scale=(1, 0.9, h / r), rough=1.0)            # low heaps of dug-up, damper
                                                                                          # sand: one step darker, all different
    # pail: wider at the top, hollow, rolled rim, hoop handle
    bx, by, bz = -2.7, 2.0, 0.5
    pail, pail_in, white = "#ff8a7a", "#ffb3a6", "#fff8ee"
    _lathe(k, [(0, 0.0), (0.4, 0.0), (0.6, 0.95), (0.54, 0.95), (0.36, 0.1), (0, 0.1)], pail, (bx, by, bz), rough=0.5)
    k.torus(0.585, 0.055, (bx, by, bz + 0.95), white, seg=24, ring=8)
    k.cyl(0.5, 0.04, (bx, by, bz + 0.7), sand, sides=20, rough=1.0, bevel=0.0)             # sand inside
    _tube(k, [(bx + 0.62 * math.cos(a), by, bz + 0.9 + 0.9 * math.sin(a)) for a in
              [math.pi * i / 10 for i in range(11)]], 0.06, "#ffd27a", sides=8)           # hoop handle, standing up
    _lathe(k, [(0.6, 0.0), (0.42, 0.8), (0, 0.84)], damp, (bx + 1.5, by - 0.5, 0.5), rough=1.0, sides=20)   # sand pie
    # spade stuck in the corner heap, leaning; out of the way of a friend who jumps in
    sx_, sy_, tilt, yaw = 3.05, -2.75, 22.0, 30.0
    spade, grip = "#5aa8f0", "#ffd27a"
    st, ct = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
    d = (st * math.cos(math.radians(yaw)), st * math.sin(math.radians(yaw)), ct)          # the way the shaft points
    q = lambda t: (sx_ + d[0] * t, sy_ + d[1] * t, 0.8 + d[2] * t)
    blade = k.sphere(0.42, q(0.25), spade, scale=(0.85, 0.14, 1.1), rough=0.45)            # round blade, half in the sand
    blade.rotation_euler = (0.0, math.radians(tilt), math.radians(yaw))
    _tube(k, [q(0.55), q(1.6)], 0.075, spade, sides=8)                                     # shaft
    k.torus(0.2, 0.065, q(1.78), grip, rot=(90, tilt, yaw), seg=16, ring=8)                # grip ring


def slide(k):
    """A playground slide. Like a real one: a deck on four posts that go on up as guard posts with a hand rail
    each side, a leaning ladder (two rails, six rungs that reach both rails), a chute with a raised wall each
    side that starts at the deck, runs down steep, then levels out to a low lip held by two short legs. Open
    under the deck (friends look under it). Deck top 5.15, chute end at y 5.7."""
    post, deck, chute, wall, cap = "#6fa8f5", "#ffd27a", "#ff8f80", "#f47a6c", "#fff8ee"
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), deck, bevel=0.1)                                # deck
    for x in (-1.4, 1.4):
        for y in (-4.4, -1.6):
            k.cyl(0.18, 6.3, (x, y, 3.15), post, sides=12)                                 # post: ground -> hand rail
            k.sphere(0.24, (x, y, 6.32), cap)
            k.sphere(0.3, (x, y, 0.06), post, scale=(1, 1, 0.35))
        _tube(k, [(x, -4.4, 6.1), (x, -1.6, 6.1)], 0.11, post, sides=8)                    # hand rail on its posts
        _tube(k, [(x, -4.4, 5.65), (x, -1.6, 5.65)], 0.08, post, sides=8)
    lad = lambda x, z: (x, -5.1 + 0.5 * z / 5.0, z)                                        # the ladder leans on the deck
    for x in (-1.05, 1.05):
        _tube(k, [lad(x, 0.05), lad(x, 5.1)], 0.13, post, sides=10)                        # two ladder rails
        k.sphere(0.17, lad(x, 5.14), cap)
    for i in range(6):
        z = 0.75 * (i + 1)
        _tube(k, [lad(-1.05, z), lad(1.05, z)], 0.1, cap, sides=8)                         # rungs reach both rails
    path = _chaikin([(-1.6, 5.2), (-0.9, 5.2), (0.2, 4.55), (3.5, 1.15), (4.5, 0.6), (5.7, 0.55)], 3)
    _sweep(k, path, 2.4, 0.22, chute)                                                      # chute bed
    for x in (-1.2, 1.2):
        _sweep(k, [(y, z + 0.33) for y, z in path], 0.22, 0.62, wall, x=x)                 # side walls
        k.cyl(0.13, 0.5, (x * 0.8, 5.2, 0.25), post, sides=10)                             # short legs under the lip
        k.sphere(0.2, (x * 0.8, 5.2, 0.04), post, scale=(1, 1, 0.35))


def jungle_gym(k):
    """A climbing frame of round bars: soft blue posts, butter rungs, a round cap on every bar end."""
    blue, yel, cap = "#6fa8f5", "#ffd27a", "#fff8ee"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
            k.sphere(0.2, (x, y, 5.02), cap)
            k.sphere(0.24, (x, y, 0.05), blue, scale=(1, 1, 0.35))
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
            for x in (-3.0, 3.0):
                k.sphere(0.15, (x, y, z), yel)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def _puddle_r(a, base=1.72):
    """The wobbly outline of the kids puddle (never a circle)."""
    return base * (1 + 0.15 * math.sin(2 * a + 0.6) + 0.10 * math.sin(3 * a + 2.1) + 0.05 * math.sin(5 * a + 0.9))


def puddle_kids(k):
    """A friendly light-blue puddle for kids scenes. Like a real one: a wobbly outline (never a circle), flat and
    thin, its edge running down to the ground (no rim, no side), a paler patch where the sky shows in it, two
    small white glints. No ring on still water: rings come from the "splash" effect. The water lies 0.10 up, so it is whole
    on the meadow path (0.07) and on the track as well as on flat ground. Same footprint as puddle (4.6 x 4.4)."""
    import kidfx
    # 2026-12-23 (film S08): the water was a flat sheet 0.10 up with a cut side: close and low it was a thick plate
    # lying on the grass. Now one skin: flat in the middle, and the last SHORE of it runs down in a soft curve to just
    # under the ground, so there is no side at all. On the path (0.07) and the track the shore simply goes under.
    SHORE, n, rings = 0.42, 96, 6
    bm = bmesh.new()
    c = bm.verts.new((0.0, 0.0, 0.1))
    loops = []
    for j_ in range(rings + 1):
        u = j_ / rings
        zz = 0.1 - 0.112 * (1 - math.cos(u * math.pi / 2))          # 0.10 -> -0.012, level where it leaves the middle
        loop = []
        for i_ in range(n):
            a = 2 * math.pi * i_ / n
            r = _puddle_r(a) - 0.02 - SHORE * (1 - u)
            loop.append(bm.verts.new((1.08 * r * math.cos(a), r * math.sin(a), zz)))
        loops.append(loop)
    for i_ in range(n):
        bm.faces.new((c, loops[0][i_], loops[0][(i_ + 1) % n]))
        for j_ in range(rings):
            bm.faces.new((loops[j_][i_], loops[j_ + 1][i_], loops[j_ + 1][(i_ + 1) % n], loops[j_][(i_ + 1) % n]))
    water = k._ob(bm, "#8ccbee", (0, 0, 0), (0, 0, 0), 0.14, 0.0, 0.0, True)
    water.data.materials.clear()                         # paler and see-through, so the ground's own colour shows in it
    wm = kidfx._water("puddle_kids_water", "#8ccbee", 0.62, emit=0.12, rough=0.14)
    try:
        wm.surface_render_method = "BLENDED"             # a smooth film (the dithered kind is grainy on a big flat patch)
    except Exception:
        pass
    water.data.materials.append(wm)
    water.visible_shadow = False
    _blob_disc(k, lambda a: 0.8 * (1 + 0.22 * math.sin(2 * a + 1.0) + 0.12 * math.sin(3 * a)), 0.106, "#c4e8fa",
               at=(0.0, -0.2), sc=(1.35, 0.8), rough=0.12, n=32)       # the sky in it: all of it over the flat middle
    _blob_disc(k, lambda a: 0.3, 0.112, "#ffffff", at=(0.8, 0.62), sc=(1.5, 0.55), rough=0.1, n=20)
    _blob_disc(k, lambda a: 0.13, 0.112, "#ffffff", at=(0.25, 0.9), sc=(1.4, 0.7), rough=0.1, n=14)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k, tape_z=2.7):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, tape_z), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def _tape(k, x0, x1, z_end, sag, w, color, n=28):
    """A thin cloth tape hanging between two posts: it sags in the middle, ripples a little, and is tied on with
    a small knot and two short tails at each end."""
    pts, wid = [], []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        pts.append((x, 0.035 * math.sin(7.0 * u * math.pi), z_end - sag * 4 * u * (1 - u)))
        tw = 0.22 * math.sin(3.0 * u * math.pi)                  # the cloth turns a little along its length
        wid.append((0.0, w / 2 * math.sin(tw), w / 2 * math.cos(tw)))
    _strip(k, pts, wid, color, rough=0.7)
    for x, s in ((x0, 1), (x1, -1)):
        k.sphere(w * 0.62, (x, 0, z_end), color, scale=(0.8, 1.0, 1.0), rough=0.7)
        for dy, ln in ((0.07, 0.55), (-0.07, 0.4)):
            _strip(k, [(x + s * 0.05, dy, z_end), (x + s * 0.12, dy * 1.6, z_end - ln * 0.5), (x + s * 0.08, dy * 2.2, z_end - ln)],
                   (w * 0.4, 0.0, 0.0), color, rough=0.7)


def _finish_post(k, x, h, color="#fff8ee", r=0.19):
    k.cyl(r, h, (x, 0, h / 2), color, sides=14, rough=0.5)
    k.sphere(r * 1.25, (x, 0, h + 0.02), "#ff8f80", rough=0.5)
    k.sphere(r * 2.0, (x, 0, 0.07), color, scale=(1, 1, 0.38), rough=0.5)


def finish_ribbon_low(k):
    """Kids finish line: a gate of two round posts with a chequered banner on top (the same from the front and
    from behind) and a thin red cloth tape at belly height (0.95 in the middle), sagging a little and tied to the
    posts with a knot. A friend can hop over it; a front camera sees the tape below the faces. The banner is 6.1 to
    6.9 up: above every friend at size 1, Tali's horns (5.94) too (2026-12-23; it was 3.75 to 4.75, across the eyes)."""
    for x in (-4.0, 4.0):
        _finish_post(k, x, 6.95)
    k.box((8.2, 0.2, 0.8), (0, 0, 6.5), "#6fd39b", rough=0.6, bevel=0.08)
    for x in range(-3, 4):                                         # through the board: both faces show the squares
        k.box((0.4, 0.26, 0.4), (x * 1.1, 0.0, 6.5), "#a58be0" if x % 2 else "#ffffff", rough=0.6, bevel=0.03)
    _tape(k, -3.86, 3.86, 1.17, 0.22, 0.24, "#ff6b6b")


def finish_ribbon_long(k):
    """The finish tape for the WHOLE kids track (four lanes, 22 wide): two short round posts well outside the lanes
    (x = +-13.6: the foot, radius 0.44, and the knot start at 13.13 or further out; the rule is 13.0) and one long
    red cloth tape (0.4 wide: it must read from across the track) between them, 0.95 up in the middle and 1.45 at
    the posts. Until 2026-12-23 the posts stood at +-12.0, their feet on the track's edge."""
    for x in (-13.6, 13.6):
        _finish_post(k, x, 1.75, r=0.22)
    _tape(k, -13.42, 13.42, 1.45, 0.5, 0.4, "#ff6b6b", n=54)


def finish_gate_track(k):
    """ONE finish gate for the whole kids track (kids_track.HALF = 11: four lanes, 22 wide, soft edge to 11.3).
    Like a real race finish: (1) the two posts stand on the GRASS outside the outermost lanes (x = +-13.6: the
    inside of post and foot is 13.0 or more, 1.7 of grass between it and the track edge; lesson props 1), nothing stands on a lane; (2) the chequered banner hangs high between the
    posts, held by a rail above and below it (8.9 to 11.0 up: Tali's horns 5.94 + a jump of 2 stay under it);
    (3) a 0.4 wide red cloth tape is tied to both posts at chest height (1.45 at the posts, 0.95 in the middle);
    (4) a chequered line lies on the ground from edge to edge under the banner (it covers the set's own line);
    (5) posts, banner and squares are sized for the 27 wide span (post r 0.42, squares 0.7)."""
    PX, H = 13.6, 11.3
    for x in (-PX, PX):
        k.cyl(0.42, H, (x, 0, H / 2), "#fff8ee", sides=18, rough=0.5)
        k.sphere(0.56, (x, 0, H + 0.05), "#ff8f80", rough=0.5)
        k.sphere(0.6, (x, 0, 0.1), "#ff8f80", scale=(1, 1, 0.4), rough=0.6)             # weighted round foot
        k.torus(0.44, 0.07, (x, 0, 1.45), "#ff6b6b", seg=16, ring=6)                     # the tape goes round the post
    n, rows, q = 38, 3, 0.7
    w = 2 * PX / n
    k.box((2 * PX, 0.2, rows * q), (0, 0, 9.95), "#ffffff", rough=0.6, bevel=0.03)       # the banner cloth
    for i in range(n):
        for j in range(rows):
            if (i + j) % 2:
                k.box((w, 0.26, q), (-PX + w * (i + 0.5), 0.0, 8.9 + q * (j + 0.5)), "#a58be0", rough=0.6, bevel=0.0)
    for z in (8.86, 11.04):                                                              # rails holding the banner
        k.cyl(0.13, 2 * PX, (0, 0, z), "#6fd39b", rot=(0, 90, 0), sides=10, rough=0.5)
    _tape(k, -PX + 0.42, PX - 0.42, 1.45, 0.5, 0.4, "#ff6b6b", n=48)
    n2 = 32                                                                              # ground line: 22.3 x 1.5, 2 rows
    w2 = 22.3 / n2
    for i in range(n2):
        for j in range(2):
            k.box((w2, 0.75, 0.02), (-11.15 + w2 * (i + 0.5), -0.375 + 0.75 * j, 0.08),
                  "#a58be0" if (i + j) % 2 else "#ffffff", rough=0.85, bevel=0.0)


def _pebble(k, r, h, loc, color, sq=1.0, yaw=0.0, rough=0.75, seg=28, rings=8, lob=0.0, side=None, pw=4):
    """A smooth flat-topped pebble: radius r (y squashed by sq), top at loc z + h, round shoulders, no edges.
    lob: how far the outline leaves a plain oval (every stone its own shape). side: a second colour for the flank
    below the shoulder (a separate part). pw: how flat the top is (4 = round, 6 = flat with a clear shoulder)."""
    bm = bmesh.new()
    top = bm.verts.new((0, 0, h))
    rows = []
    for j in range(1, rings + 1):
        u = math.sin(math.pi / 2 * j / rings)
        z = h * (1 - u ** pw) ** 0.5 if j < rings else -0.06
        rows.append([bm.verts.new((r * u * (1 + lob * math.sin(3 * 2 * math.pi * i / seg + 5 * r)) * math.cos(2 * math.pi * i / seg),
                                   r * sq * u * (1 + lob * math.sin(3 * 2 * math.pi * i / seg + 5 * r)) * math.sin(2 * math.pi * i / seg), z))
                     for i in range(seg)])
    for i in range(seg):
        bm.faces.new((top, rows[0][i], rows[0][(i + 1) % seg]))
    cut = rings - 3 if side else rings - 1                           # the flank starts just under the shoulder
    for j in range(cut):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][(i + 1) % seg], rows[j][(i + 1) % seg]))
    if side:
        bs = bmesh.new()
        co = [[bs.verts.new(v.co) for v in row] for row in rows[cut:]]
        for j in range(len(co) - 1):
            for i in range(seg):
                bs.faces.new((co[j][i], co[j + 1][i], co[j + 1][(i + 1) % seg], co[j][(i + 1) % seg]))
        k._ob(bs, side, loc, (0, 0, yaw), rough, 0.0, 0.0, True)
    return k._ob(bm, color, loc, (0, 0, yaw), rough, 0.0, 0.0, True)


STONE_TOP = 0.4                           # the flat top of every stepping stone (propinfo "spots" z)


def stepping_stones(k):
    """Five stepping stones in a gentle zigzag along x (hop across a puddle, count 1-5). Like real ones: a thick
    block that stands clear of the water (top 0.4: 0.3 above a kids puddle), a flat top WIDER than a friend's two
    feet (a friend's feet span 1.6 x 1.1; the flat part is at least 2.1 x 1.9), a round shoulder and a DARKER
    flank (so it reads as a block, not a grey patch), every stone its own outline and size, a dark wet band at the
    foot, a patch of moss at the rim. Stand ON them: the top is propinfo "spots" z (plan: {"do": "climb", "on":
    "stones3"}; a friend at z = 0 would sink in). Stones are 3.0 apart (2026-12-23; they were 2.2 and too small)."""
    cols = ("#B9BDC6", "#C4C1B5", "#B4BEC5")                                   # quiet greys on top (a foot's shadow shows)
    sides = ("#7E8494", "#8A887E", "#788791")                                  # the same stone in shade
    for i, (x, y, r, sq, yaw, mx, my, mr) in enumerate(((-6.0, 0.35, 1.28, 0.92, 20, 0.95, 0.5, 0.2),
                                                        (-3.0, -0.35, 1.34, 0.9, -35, -0.9, 0.62, 0.16),
                                                        (0.0, 0.35, 1.26, 0.96, 60, 0.7, -0.85, 0.2),
                                                        (3.0, -0.35, 1.36, 0.9, 10, -1.0, -0.45, 0.17),
                                                        (6.0, 0.35, 1.28, 0.94, -50, 0.3, 0.98, 0.19))):
        _pebble(k, r * 1.05, 0.1, (x, y, 0.0), "#5F6B7E", sq=sq, yaw=yaw, lob=0.05)              # wet band at the foot
        _pebble(k, r, STONE_TOP, (x, y, 0.0), cols[i % 3], sq=sq, yaw=yaw, lob=0.05, side=sides[i % 3], pw=10)
        k.sphere(mr, (x + mx, y + my, STONE_TOP - 0.03), "#A9DDB0", scale=(1.0, 0.8, 0.12), rough=0.95)   # moss at the rim


def small_stone(k):
    """A round grey stone as big as a friend's foot, half in the grass, with a moss patch (walking_rock, last line)."""
    _pebble(k, 0.46, 0.44, (0, 0, 0), "#B9BDC6", sq=0.86, yaw=25, lob=0.05, pw=3)
    k.sphere(0.17, (-0.12, 0.05, 0.40), "#A9DDB0", scale=(1.0, 0.8, 0.3), rough=0.95)


def path_flowers(k):
    """Three low flowers with a few leaves for an empty piece of path side (walking_rock, last line)."""
    for x, y, h, c, tulip in ((-0.42, 0.10, 0.62, "#F6B6C8", 0), (0.12, -0.12, 0.44, "#FFF3DA", 0), (0.46, 0.22, 0.70, "#F7C46C", 1)):
        k.cyl(0.035, h, (x, y, h / 2), "#7DB37A", sides=8, bevel=0.0)
        for sx in (-1, 1):
            k.sphere(0.15, (x + sx * 0.13, y, 0.10), "#86BF82", scale=(1.0, 0.45, 0.55), rough=0.95)
        if tulip:
            k.sphere(0.17, (x, y, h + 0.10), c, scale=(0.85, 0.85, 1.15), rough=0.9)
            continue
        for q in range(6):                                        # the heads look up and a little to the front (+y)
            a = math.radians(60 * q)
            k.sphere(0.10, (x + 0.14 * math.cos(a), y + 0.05 + 0.10 * math.sin(a), h + 0.04 - 0.07 * math.sin(a)), c, scale=(1.0, 0.85, 0.6), rough=0.9)
        k.sphere(0.085, (x, y + 0.07, h + 0.09), "#F7C46C", rough=0.9)


def _canopy(k, R, H, z0, color, flip=False, ribs=8, seg=48, rings=9, rough=0.55):
    """An open umbrella dome: rim at z0 (radius R), top at z0 + H, the rim lifts a little between the ribs."""
    bm = bmesh.new()
    top = bm.verts.new((0, 0, z0 + H))
    rows = []
    for j in range(1, rings + 1):
        t = j / rings
        ph = t * math.pi / 2
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            w = abs(math.sin(ribs * a / 2)) * t ** 3
            r = R * math.sin(ph) * (1 - 0.05 * w)
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z0 + H * math.cos(ph) + 0.14 * w)))
        rows.append(row)
    for i in range(seg):
        f = (top, rows[0][i], rows[0][(i + 1) % seg])
        bm.faces.new(f[::-1] if flip else f)
    for j in range(rings - 1):
        for i in range(seg):
            f = (rows[j][i], rows[j + 1][i], rows[j + 1][(i + 1) % seg], rows[j][(i + 1) % seg])
            bm.faces.new(f[::-1] if flip else f)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def _umbrella_handle(k):
    """The thick grip and J hook, the same on every umbrella."""
    coral = "#FF8A7A"
    k.cyl(0.14, 0.55, (0, 0, 0.60), coral, sides=16, bevel=0.06)                         # grip (the fist goes here)
    for i in range(25):                              # J hook: curls to +x = out to the holder's side, not at the face
        a = math.pi + math.pi * i / 24
        k.sphere(0.14, (0.2 + 0.2 * math.cos(a), 0, 0.34 + 0.2 * math.sin(a)), coral, rough=0.45)
    k.sphere(0.155, (0.4, 0, 0.4), coral, rough=0.45)                                    # round hook end


def _umbrella_parts(k, R, z0, H, br, shaft_r):
    """The first, SMOOTH-dome open umbrella (now only umbrella_down uses it): canopy radius R, rim at z0, dome
    height H, rim beads br; the grip and J hook never change."""
    yel, cream, coral = "#FFD24D", "#FFF3DF", "#FF8A7A"
    seg, rings = (64, 12) if R > 2 else (48, 9)
    _canopy(k, R, H, z0, yel, seg=seg, rings=rings)
    _canopy(k, R - 0.04, H - 0.04, z0 + 0.005, cream, flip=True, seg=seg, rings=rings, rough=0.8)    # the inside
    for i in range(8):                                                                   # a bead on every rib end
        a = 2 * math.pi * i / 8
        k.sphere(br, (R * math.cos(a), R * math.sin(a), z0), coral, rough=0.45)
    k.sphere(br + 0.02, (0, 0, z0 + H + 0.04), coral, rough=0.45)                        # top bead
    k.cyl(shaft_r, z0 + H - 0.8, (0, 0, (z0 + H + 0.8) / 2), coral, sides=12, bevel=0.0)  # shaft
    _umbrella_handle(k)


def _tube(k, pts, r, color, closed=False, sides=8, rough=0.5):
    """A round tube along the points (ribs, seams, hems). Open ends get a small cap."""
    from mathutils import Vector
    pts = [Vector(p) for p in pts]
    n = len(pts)
    bm = bmesh.new()
    rows = []
    for j, p in enumerate(pts):
        a, b = pts[(j - 1) % n if closed else max(j - 1, 0)], pts[(j + 1) % n if closed else min(j + 1, n - 1)]
        T = (b - a).normalized()
        # the side direction is carried along the tube (picking it afresh per point twisted and pinched the ribs)
        U = Vector((0, 0, 1)) if closed else (N if j else (Vector((0, 0, 1)) if abs(T.z) < 0.95 else Vector((1, 0, 0))))
        N = (U - U.dot(T) * T).normalized()
        Bn = T.cross(N)
        rows.append([bm.verts.new(p + r * (math.cos(2 * math.pi * i / sides) * N + math.sin(2 * math.pi * i / sides) * Bn))
                     for i in range(sides)])
    for j in range(n if closed else n - 1):
        A, Bq = rows[j], rows[(j + 1) % n]
        for i in range(sides):
            bm.faces.new((A[i], A[(i + 1) % sides], Bq[(i + 1) % sides], Bq[i]))
    if not closed:
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def _panel_pt(R, H, z0, a, t, lift, ribs=8):
    """A point on the ribbed canopy: the ribs follow the round dome, the cloth between two ribs is pulled FLAT
    (a straight chord, so it sits lower / further in than the dome) and the rim lifts between the rib tips."""
    half = math.pi / ribs
    u = (a + half) % (2 * half) - half                     # angle from the nearest rib, -half..half
    ph = t * math.pi / 2
    r = R * math.sin(ph) * math.cos(half) / math.cos(abs(u) - half)
    return (r * math.cos(a), r * math.sin(a), z0 + H * math.cos(ph) + lift * math.sin(abs(u) * ribs / 2) * t ** 3)


def _canopy_ribbed(k, R, H, z0, color, flip=False, ribs=8, per=8, rings=12, lift=0.30, rough=0.55):
    """An open umbrella canopy of flat-pulled panels: every panel is its own smooth piece, so the light breaks
    along every rib (a crease from the top to the rib tip) and the rim is scalloped."""
    bm = bmesh.new()
    for p in range(ribs):
        a0 = 2 * math.pi * p / ribs
        top = bm.verts.new((0, 0, z0 + H))
        rows = [[bm.verts.new(_panel_pt(R, H, z0, a0 + 2 * math.pi / ribs * i / per, j / rings, lift, ribs))
                 for i in range(per + 1)] for j in range(1, rings + 1)]
        for i in range(per):
            f = (top, rows[0][i], rows[0][i + 1])
            bm.faces.new(f[::-1] if flip else f)
            for j in range(rings - 1):
                f = (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])
                bm.faces.new(f[::-1] if flip else f)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def umbrella(k):
    """A BIG open sunflower-yellow umbrella to share (two or three friends fit under it), built to READ as an
    umbrella: eight cloth panels pulled flat between eight ribs (a crease and a soft raised seam along every rib,
    from the top cap to the bead tip), a scalloped, hemmed rim, and under it eight chunky ribs with short
    stretchers to a runner on the shaft. Bead tips (nothing pointed), chunky coral J handle. Plain, one colour,
    no print. Held overhead on a RAISED arm (propinfo hold_pose): the fist holds the thick grip just above the
    hook (z about 0.55). Where the friends stand: propinfo under_spots. Same size as the smooth dome before it."""
    R, z0, H, br, shaft_r = 3.08, 3.15, 2.0, 0.15, 0.09
    yel, cream, coral, seam = "#FFD24D", "#FFF3DF", "#FF8A7A", "#F2AE2E"     # seam: a deeper sunflower yellow
    lift = 0.30
    _canopy_ribbed(k, R, H, z0, yel, lift=lift)
    _canopy_ribbed(k, R - 0.04, H - 0.04, z0 + 0.005, cream, flip=True, lift=lift, rough=0.8)       # the inside
    for i in range(8):
        a = 2 * math.pi * i / 8
        ca, sa = math.cos(a), math.sin(a)
        k.sphere(br, (R * ca, R * sa, z0), coral, rough=0.45)                            # a bead on every rib end
        def rib(dr, t0, t1, n=14):
            return [((R + dr) * math.sin(t * math.pi / 2) * ca, (R + dr) * math.sin(t * math.pi / 2) * sa,
                     z0 + (H + dr) * math.cos(t * math.pi / 2)) for t in (t0 + (t1 - t0) * j / n for j in range(n + 1))]
        _tube(k, rib(0.0, 0.05, 1.0), 0.05, seam)                                        # raised seam on top
        _tube(k, rib(-0.075, 0.05, 1.0), 0.05, coral)                                    # the rib underneath
        tp = 0.33 * math.pi / 2                                                          # short stretcher
        _tube(k, [(0.12 * ca, 0.12 * sa, z0 + H - 0.85),
                  ((R - 0.09) * math.sin(tp) * ca, (R - 0.09) * math.sin(tp) * sa, z0 + (H - 0.09) * math.cos(tp))],
              0.05, coral)
    k.cyl(0.17, 0.24, (0, 0, z0 + H - 0.85), coral, sides=16, bevel=0.05)                # runner on the shaft
    _tube(k, [_panel_pt(R, H, z0, 2 * math.pi * i / 96, 1.0, lift) for i in range(96)], 0.04, seam, closed=True)  # rim hem
    k.sphere(0.36, (0, 0, z0 + H - 0.03), coral, scale=(1, 1, 0.32), rough=0.45)         # top cap
    k.sphere(br + 0.02, (0, 0, z0 + H + 0.04), coral, rough=0.45)                        # top bead
    k.cyl(shaft_r, z0 + H - 0.8, (0, 0, (z0 + H + 0.8) / 2), coral, sides=12, bevel=0.0)  # shaft
    _umbrella_handle(k)


def umbrella_down(k):
    """NOT REVIEWED, do not use in a video (catalog). A small (2.9 wide) umbrella set down on the grass, the cream
    inside toward +y: the first, small umbrella model, kept at its original size."""
    from mathutils import Matrix
    _umbrella_parts(k, 1.34, 2.15, 0.70, 0.11, 0.075)
    M = Matrix.Translation((0, 1.05, 2.86)) @ Matrix.Rotation(math.radians(149.6), 4, "X")
    for ob in k.root.children:
        ob.matrix_basis = M @ ob.matrix_basis


def party_popper(k):
    """A chunky paper party popper (kids). Like a real one: a paper cone with a narrow closed tip, wide and OPEN
    at the top (you look into a hollow, shaded inside); a rolled paper band round the mouth; two big curled
    ribbons and paper pieces that start INSIDE the cone and stick out over the rim. The friend's hand lies on
    the cone's SIDE a little above the tip (propinfo grip, 0.22 off the axis): hand and thumb show in front of
    the paper, the tip shows under the hand (2026-12-23: on the tip of the fist it read as a cone stuck on a ball). Paper only: no balls
    or cream shapes (not a treat), no handle, no string or tag (nothing is pulled), nothing gun-like. Held on a
    raised arm, mouth up and outward (propinfo hold_pose); the pop itself is the "confetti" effect
    (render/popfx.py; plan verb "popper"): at the pop the loose paper (parts marked pop_loose) leaves with it and
    only a few scraps stay deep inside. Mouth: z = propinfo "mouth_z"."""
    sky, lilac, white, pink = "#8cc8ff", "#c3a8f0", "#ffffff", "#ff8fbd"
    z0, z1, r0, r1 = 0.42, 2.2, 0.085, 0.62
    bands = (lilac, sky, white, lilac, white, sky, white)
    n = len(bands)
    rad = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    for i, c in enumerate(bands):                                    # the cone wall, in paper stripes (open top)
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        _lathe(k, [(rad(a), a), (rad(b), b + 0.005)], c, rough=0.8)
    _lathe(k, [(0, z0 - 0.07), (r0 * 0.75, z0 - 0.05), (r0, z0)], lilac, rough=0.8)                # closed round tip
    _lathe(k, [(r1 - 0.035, z1 + 0.02), (rad(1.25) - 0.03, 1.25), (0, 1.2)], "#8a74c9", rough=1.0)   # the hollow inside
    k.torus(r1 + 0.01, 0.06, (0, 0, z1), pink, seg=28, ring=8, rough=0.8)                          # rolled band round the mouth
    cols = ("#ff8fbd", "#ffd84d", "#7ddfb4", "#8cc8ff", "#c3a8f0", "#ff9a7a")
    loose = []
    for i in range(9):                                               # paper pieces standing in the mouth
        a = 2 * math.pi * i / 9 + 0.3
        rr = 0.12 + 0.26 * ((i * 5) % 3) / 2.0
        deep = i % 3 == 0                                            # every third one sits deep: it stays after the pop
        ob = k.box((0.26, 0.02, 0.5), (rr * math.cos(a), rr * math.sin(a), z1 - (0.42 if deep else 0.02) + 0.06 * (i % 2)),
                   cols[i % 6], rot=(12 + 9 * (i % 3), 10 * ((i % 5) - 2), math.degrees(a) + 35 * (i % 4)), rough=0.85,
                   bevel=0.0)
        if not deep:
            loose.append(ob)
    for j, (a0, col) in enumerate(((0.9, "#ffd84d"), (4.0, "#ff8fbd"))):    # two paper ribbons: each a loose corkscrew
        ca, sa = math.cos(a0), math.sin(a0)                                 # (small coil, long pitch) out of the mouth and
        pts, wid = [], []                                                   # over the rim. 2026-12-23: tight big coils read
        for i in range(49):                                                 # as a wire hoop from the front
            u = i / 48.0
            out = 0.16 + 0.85 * u
            up = z1 - 0.3 + 1.05 * u - 0.55 * u * u
            dx, dz = 0.85, 1.05 - 1.1 * u
            dl = math.hypot(dx, dz)
            dx, dz = dx / dl, dz / dl
            tw = 2 * math.pi * 1.6 * u + 1.7 * j
            cr = 0.13 * min(1.0, u * 4.0)
            c, s_ = cr * math.cos(tw), cr * math.sin(tw)
            pts.append(((out - dz * c) * ca - s_ * sa, (out - dz * c) * sa + s_ * ca, up + dx * c))
            wid.append((0.08 * (-math.sin(tw) * -dz * ca - math.cos(tw) * sa), 0.08 * (-math.sin(tw) * -dz * sa + math.cos(tw) * ca),
                        0.08 * -math.sin(tw) * dx))                  # the band lies flat on the coil (width across the turn)
        loose.append(_strip(k, pts, wid, col, rough=0.85))
    for ob in loose:
        ob["pop_loose"] = 1


def _sweep(k, pts, w, th, color, x=0.0, cr=None, rough=0.6, n=5):
    """A rounded-rectangle bar (w wide along x, th thick) swept along pts = [(y, z), ...] in the y-z plane:
    smooth, closed with flat caps, no sharp edge (corner radius cr, default 45 % of the thinner side)."""
    cr = min(w, th) * 0.45 if cr is None else cr
    sec = []
    for cx, cn, a0 in ((w / 2 - cr, th / 2 - cr, 0), (-w / 2 + cr, th / 2 - cr, 90), (-w / 2 + cr, -th / 2 + cr, 180),
                       (w / 2 - cr, -th / 2 + cr, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            sec.append((cx + cr * math.cos(a), cn + cr * math.sin(a)))
    bm = bmesh.new()
    rows = []
    for i, (y, z) in enumerate(pts):
        y0, z0 = pts[max(i - 1, 0)]
        y1, z1 = pts[min(i + 1, len(pts) - 1)]
        d = math.hypot(y1 - y0, z1 - z0) or 1.0
        ny, nz = -(z1 - z0) / d, (y1 - y0) / d                      # normal of the path (up on a level run)
        rows.append([bm.verts.new((x + sx, y + ny * sn, z + nz * sn)) for sx, sn in sec])
    m = len(sec)
    for i in range(len(rows) - 1):
        for j in range(m):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % m], rows[i + 1][(j + 1) % m], rows[i + 1][j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)


def _rope(k, pts, r, color, step=0.07):
    """A soft thick rope through pts = [(x, y, z), ...]: a chain of overlapping little balls (no ends, no edges)."""
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        d = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2)
        for i in range(max(1, int(d / step))):
            u = i / max(1, int(d / step))
            k.sphere(r, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u), color, rough=0.85)
    k.sphere(r, pts[-1], color, rough=0.85)


SLED_ANCHOR = (1.22, 4.62, 0.80)          # where the rope is tied on, each side of the curl (x mirrored)


def _sled_body(k):
    """The long wooden toboggan without its rope: deck top at z 0.45 from y -5.0 to 4.2, then the deck curls up
    and back in a round scroll (top 1.4); two chubby runners; cream edge band, cream roll on the curl, six round
    side bumps (one pair by each seat). No metal, no blade, nothing pointed."""
    wood, deep, cream = "#C6A07C", "#A47F5F", "#FFF3DF"
    cy, cz, R = 4.2, 0.325 + 0.42, 0.42
    arc = [(cy + R * math.cos(math.radians(a)), cz + R * math.sin(math.radians(a))) for a in range(-90, 101, 10)]
    line = [(-5.0 + 0.2 * i, 0.325) for i in range(46)] + arc[1:]
    _sweep(k, line, 2.6, 0.25, wood)                                              # deck + curl, one piece
    _sweep(k, line, 2.74, 0.11, cream, rough=0.7)                                 # cream band along its edge
    for sx in (-0.45, 0.45):                                                      # two plank lines, curl included
        _sweep(k, line, 0.07, 0.262, deep, x=sx, cr=0.03, n=2)
    ty, tz = arc[-1]
    k.cyl(0.2, 2.74, (0, ty - 0.03, tz), cream, rot=(0, 90, 0), sides=20, rough=0.7, bevel=0.08)   # roll on the curl tip
    Rr = cz - 0.1
    run = [(-4.85 + 0.25 * i, 0.1) for i in range(37)] + \
          [(cy + Rr * math.cos(math.radians(a)), cz + Rr * math.sin(math.radians(a))) for a in range(-80, 11, 10)]
    for sx in (-1, 1):
        _sweep(k, run, 0.34, 0.2, deep, x=sx * 0.92)                              # runners (wood, round)
        k.sphere(0.2, (sx * 0.92, run[-1][0], run[-1][1]), deep, rough=0.6)       # round runner tips
        k.sphere(0.17, (sx * 0.92, -4.85, 0.1), deep, scale=(1.0, 1.0, 0.6), rough=0.6)
        for sy in (2.6, -0.1, -3.4):                                              # a round bump beside every seat
            k.sphere(0.2, (sx * 1.34, sy + 0.2, 0.36), cream, scale=(0.7, 1.5, 0.8), rough=0.7)
        k.sphere(0.115, (sx * SLED_ANCHOR[0], SLED_ANCHOR[1], SLED_ANCHOR[2]), cream, rough=0.8)   # rope knots


def sled(k):
    """A long wooden toboggan for THREE friends in a row (seats: propinfo "seats", front to back), honey wood with
    a cream edge, the front curled up in a round scroll (top 1.4: far below a rider's face). Its thick cream rope
    hangs in a short swag across the front. Rope pulled out to walk with it: sled_pull."""
    _sled_body(k)
    ax, ay, az = SLED_ANCHOR
    _rope(k, [(-ax + 2 * ax * i / 16, ay + 0.55 * math.sin(math.pi * i / 16), az - 0.42 * math.sin(math.pi * i / 16))
              for i in range(17)], 0.085, "#FFF3DF")


SLED_GRIPS = (6.7, 10.0)                  # y of the two grip knots on the pulled-out rope
SLED_GRIP_Z = 1.19                        # rope height there: a kid's fist with the arm held 22 deg out


def sled_pull(k):
    """The same sled with its rope pulled out straight ahead (+y), level at fist height: two big grip knots and a
    round end knob. Friends walk beside the rope, the near fist on a knot: two at the first knot (one each
    side), one at the second (propinfo "pull_spots", "pull_pose"). Swap with sled by show / hide (same origin)."""
    _sled_body(k)
    cream = "#FFF3DF"
    ax, ay, az = SLED_ANCHOR
    gz = SLED_GRIP_Z
    for sx in (-1, 1):
        _rope(k, [(sx * ax, ay, az), (0.0, 5.9, gz)], 0.085, cream)
    _rope(k, [(0.0, 5.9, gz), (0.0, SLED_GRIPS[-1] + 0.5, gz)], 0.085, cream, step=0.1)
    for gy in SLED_GRIPS:
        k.sphere(0.125, (0, gy, gz), cream, scale=(1.0, 1.25, 1.0), rough=0.8)
    k.sphere(0.13, (0, SLED_GRIPS[-1] + 0.55, gz), cream, rough=0.8)


def _ball(k, r, loc, color, scale=(1, 1, 1), rough=0.9, seg=40, rings=24):
    """A big smooth ball (more faces than Kit.sphere: round outline even close up)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return k._ob(bm, color, loc, (0, 0, 0), rough, 0.0, 0.0, True)


def snowman(k):
    """A chubby TWO-ball snowman, a prop and not a character (it never moves or talks): pebble eyes and a wide
    pebble smile (both clear of the hat and the scarf), a short round-ended carrot nose, a coral knit hat that
    covers the whole crown, with a rolled cream brim and a cream pom, a lilac scarf whose end lies on the body,
    round coral mittens for arms. No buttons, no stick arms, no top hat, no pipe, no broom. Face toward +y.
    4.53 tall: a friend's eye height."""
    snow, shade, coral, cream = "#F7FBFF", "#DCEAF7", "#FF8A7A", "#FFF3DF"
    lilac, nose, peb = "#B9A5EC", "#FFA552", "#6B5B53"
    bz, br, bs, hr = 1.2, 1.32, 0.94, 0.93                                        # body centre, radius, squash; head
    _ball(k, 1.5, (0, 0, 0.0), shade, scale=(1.0, 1.0, 0.1))                      # a little heap of snow under it
    _ball(k, br, (0, 0, bz), snow, scale=(1.0, 1.0, bs))                          # body
    hz = 2.98
    _ball(k, hr, (0, 0, hz), snow)                                               # head

    def body_r(z):                                                                # body surface radius at height z
        return br * math.sqrt(max(0.0, 1.0 - ((z - bz) / (br * bs)) ** 2))

    # scarf: a soft ring low on the shoulders (top 2.39: under the smile), a round knot, and one end that lies ON
    # the body (it follows the surface, 0.08 out) a little to one side, with a round tip
    k.torus(0.84, 0.22, (0, 0, 2.17), lilac, seg=40, ring=14, rough=0.9)
    ta = 22.0                                                                     # the end hangs 22 deg to +x
    tail = [(0.86, 2.22), (0.99, 2.10)] + [(body_r(z) + 0.08, z) for z in (1.98, 1.86, 1.74, 1.62, 1.50, 1.40)]
    ob = _sweep(k, tail, 0.46, 0.2, lilac, rough=0.9)
    ob.rotation_euler = (0, 0, -math.radians(ta))
    sa, ca = math.sin(math.radians(ta)), math.cos(math.radians(ta))
    ty, tz = tail[-1]
    k.cyl(0.23, 0.2, (ty * sa, ty * ca, tz), lilac, rot=(90, 0, -ta), sides=24, rough=0.9, bevel=0.08)   # round tip
    k.sphere(0.21, (1.02 * sa, 1.02 * ca, 2.16), lilac, scale=(1.15, 0.8, 0.95), rough=0.9)              # knot
    # face: two pebble eyes, a seven-pebble smile, a SHORT carrot with a round end (not a long cone, not a ball)
    for sx in (-1, 1):
        ez = hz + 0.12
        ey = math.sqrt(hr ** 2 - 0.32 ** 2 - (ez - hz) ** 2)
        k.sphere(0.12, (sx * 0.32, ey - 0.01, ez), peb, scale=(1.0, 0.6, 1.1), rough=0.6)
    for i in range(7):
        a = math.radians(-60 + 20 * i)
        mx, mz = 0.37 * math.sin(a), hz - 0.05 - 0.37 * math.cos(a)
        my = math.sqrt(max(0.0, hr ** 2 - mx ** 2 - (mz - hz) ** 2))
        k.sphere(0.06, (mx, my - 0.005, mz), peb, scale=(1.0, 0.6, 1.0), rough=0.6)
    k.cyl(0.19, 0.5, (0, 1.10, hz - 0.03), nose, rot=(-90, 0, 0), r2=0.12, sides=20, rough=0.7, bevel=0.0)
    k.sphere(0.125, (0, 1.34, hz - 0.03), nose, rough=0.7)
    # knit hat: a tall round cap over the whole crown (top 1.09 above the head centre, the head ends at 0.93),
    # a rolled cream brim high on the forehead (its lower edge is above the eyes), a cream pom on top
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=0.96)
    bmesh.ops.scale(bm, vec=(1.0, 1.0, 1.115), verts=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.42], context="VERTS")
    k._ob(bm, coral, (0, 0, hz + 0.02), (0, 0, 0), 0.9, 0.0, 0.0, True)
    k.torus(0.86, 0.13, (0, 0, hz + 0.50), cream, seg=40, ring=12, rough=0.9)
    k.sphere(0.27, (0, 0, hz + 1.28), cream, rough=0.95)
    # arms: two round mittens resting on the body, each with a small round thumb
    for sx in (-1, 1):
        k.sphere(0.36, (sx * 1.26, 0.25, 1.62), coral, scale=(0.75, 1.0, 1.15), rough=0.9)
        k.sphere(0.15, (sx * 1.22, 0.55, 1.78), coral, rough=0.9)
        k.torus(0.25, 0.09, (sx * 1.2, 0.2, 1.25), cream, rot=(0, sx * 12, 0), seg=20, ring=8, rough=0.9)   # cuff


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie big_cookie cookie_piece cookie_pieces giant_cookie giant_cookie_bitten giant_cookie_shared giant_cookie_piece toy_drum drum_stick pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball soccer_ball_old ball ball_old big_tree cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon finish_ribbon_low "
    "stepping_stones umbrella umbrella_down sled sled_pull snowman swing_frame swing_frame_kids swing_set_kids "
    "puddle_kids party_popper finish_ribbon_long finish_gate_track swing_set_kids_v small_stone path_flowers").split()}
for _cn, _cc in (("red", "#ef4444"), ("blue", "#3b82f6")):
    for _h in (55, 100, 150, 190):
        BUILDERS["swing_seat_%s_%d" % (_cn, _h)] = _swing_seat(_cc, _h / 100.0)
for _cn, _cc in (("red", "#ef6a5e"), ("blue", "#4f9df0")):
    for _h in range(120, 150, 10):                        # narrow ropes for own body types (moves/swing.py)
        BUILDERS["swing_seatk_%s_%d" % (_cn, _h)] = _swing_seat_kids(_cc, _h / 100.0)
    for _h in range(150, 261, 10):
        BUILDERS["swing_seatk_%s_%d" % (_cn, _h)] = _swing_seat_kids(_cc, _h / 100.0)
        BUILDERS["swing_seatv_%s_%d" % (_cn, _h)] = _swing_seat_kids_v(_cc, _h / 100.0)


def build(name, parent=None):
    if name not in BUILDERS:                              # film 7: leaf boats, fruit, blanket (render/rainbits.py)
        import rainbits
        BUILDERS.update(rainbits.BUILDERS)
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
