"""kids_meadow: soft pastel meadow for the kids-animation style (saved set; metadata in kids_meadow.json).

Actors on a round cream clearing at the origin with a winding path; behind them (-y) a red-capped mushroom house,
lollipop trees in mint / peach / lilac, rolling pastel hills and round bushes; flowers dotted everywhere. Nothing
sharp, nothing dark: every piece is a smooth blob. The camera side (+y) stays open.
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
        vs = [g for g in geom["verts"]]
        for v in vs:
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


def _clear(x, y):
    """Keep the stage and the camera side open."""
    return not (-16 < x < 16 and -9 < y < 60)


def build(rng, lk):
    grass = _noise_mat("kid_grass", "#7fd07c", "#95da86", scale=6.0, rough=0.9, bump=0.0, detail=2)
    plane("kid_ground", -900, -900, 900, 900, 0.0, grass)
    path = mat("kid_path", "#fbe9c8", 0.85)
    leaf = [mat("kid_leaf_mint", "#8fdcb4", 0.8), mat("kid_leaf_peach", "#ffc6a8", 0.8),
            mat("kid_leaf_lilac", "#cdb8f2", 0.8), mat("kid_leaf_green", "#7fcf8a", 0.8)]
    trunk = mat("kid_trunk", "#c8946a", 0.8)
    hill = [mat("kid_hill_a", "#9fdc9c", 0.95), mat("kid_hill_b", "#b5e6a4", 0.95), mat("kid_hill_c", "#8fd3a9", 0.95)]
    petals = [mat("kid_fl_pink", "#ff9fc4", 0.6), mat("kid_fl_yellow", "#ffe066", 0.6),
              mat("kid_fl_white", "#ffffff", 0.6), mat("kid_fl_blue", "#9ccfff", 0.6)]
    centre = mat("kid_fl_centre", "#ffb347", 0.6)
    cap, dots = mat("kid_cap", "#ff7b7b", 0.55), mat("kid_dots", "#fffaf2", 0.6)
    stem, door = mat("kid_stem", "#fff3df", 0.7), mat("kid_door", "#b8875f", 0.7)
    window = mat("kid_window", "#ffe9a8", 0.4, emit=0.4)
    B = Blobs("kids_meadow")
    # the clearing and a winding path toward the house (flat discs, slightly raised so they read)
    B.add((0, 0, 0.0), (11.0, 7.0, 0.06), path, segs=40, rings=6)
    for k in range(9):
        t = k / 8
        B.add((math.sin(t * 2.6) * 3.0, -7.5 - t * 16.0, 0.0), (2.6, 2.4, 0.05), path, segs=24, rings=6)
    # mushroom house behind the stage, a little left
    hx, hy = -9.0, -26.0
    B.cyl((hx, hy, 0.0), 4.2, 7.5, stem, segs=24)
    B.add((hx, hy, 7.4), (7.2, 7.2, 4.6), cap, segs=28, rings=14)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        B.add((hx + 5.6 * math.cos(a), hy + 5.6 * math.sin(a), 9.6 + 0.6 * math.sin(a * 2)), (1.1, 1.1, 0.7), dots)
    B.add((hx, hy, 12.0), (1.4, 1.4, 0.8), dots)
    B.add((hx + 0.2, hy + 4.05, 2.0), (1.3, 0.25, 2.0), door, segs=16, rings=10)
    B.add((hx - 2.4, hy + 3.6, 5.0), (0.9, 0.25, 0.9), window, segs=16, rings=10)
    B.add((hx + 2.6, hy + 3.6, 5.0), (0.9, 0.25, 0.9), window, segs=16, rings=10)
    # lollipop trees around (never on stage or the camera side)
    spots = [(16, -14), (24, -24), (12, -34), (-26, -14), (-22, -40), (30, -6), (-32, -2), (36, -40), (4, -46),
             (-40, -26), (44, -18), (-14, -52), (20, -56)]
    for k, (x, y) in enumerate(spots):
        s = rng.uniform(0.85, 1.25)
        B.cyl((x, y, 0.0), 0.55 * s, 5.5 * s, trunk)
        B.add((x, y, 5.5 * s + 2.4 * s), (3.0 * s, 3.0 * s, 2.8 * s), leaf[k % len(leaf)], segs=22, rings=12)
    # round bushes
    for k in range(26):
        a, r = rng.uniform(math.pi * 0.95, math.pi * 2.05), rng.uniform(13, 60)
        x, y = math.cos(a) * r * 1.3, math.sin(a) * r
        if not _clear(x, y):
            continue
        s = rng.uniform(1.0, 2.2)
        B.add((x, y, 0.4 * s), (1.6 * s, 1.4 * s, 1.1 * s), leaf[(k + 1) % len(leaf)], segs=16, rings=10)
    # rolling hills far behind and to the sides
    for k in range(9):
        x = -170 + k * 42 + rng.uniform(-8, 8)
        y = rng.uniform(-150, -110)
        B.add((x, y, -10), (rng.uniform(40, 60), rng.uniform(22, 32), rng.uniform(22, 34)), hill[k % 3], segs=24)
    for side in (-1, 1):
        B.add((side * 120, -40, -12), (50, 70, 26), hill[1], segs=24)
    # flowers: small round heads on the grass (none on the clearing)
    for k in range(140):
        x, y = rng.uniform(-60, 60), rng.uniform(-60, 30)
        if (x / 11.5) ** 2 + (y / 7.5) ** 2 < 1.0 or abs(x) < 4 and -26 < y < -7:
            continue
        if -9 < x < 9 and y > 4:                 # keep right in front of the camera clean
            continue
        p = petals[k % len(petals)]
        B.add((x, y, 0.35), (0.32, 0.32, 0.18), p, segs=10, rings=6)
        B.add((x, y, 0.45), (0.12, 0.12, 0.08), centre, segs=8, rings=5)
    B.build()

