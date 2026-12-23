"""kids_meadow: soft pastel meadow for the kids-animation style (saved set; metadata in kids_meadow.json).

Layout (unchanged since the first version): actors on a round cream clearing at the origin (about 11 x 7) with a
winding sand path going back (-y); the red-capped mushroom house at (-9, -26); lollipop trees in mint / peach /
lilac / green at the same 13 spots; the camera side (+y) stays open.

Upgrade 2026-12-22 (CEO: "more detail, and it must move"; varied camera framing, studio/camera-guide.md):
  ground   three soft greens in big patches + small light freckles (shader only), grass tufts in clumps, flowers
           in natural groups (daisies, tulip cups, clover dots), pebbles, a path with a soft two-tone edge and a
           branch to the house door
  trees    three kinds: lollipop trees whose crowns are clusters of round lobes in three tones with small leaf
           bunches (light on the sun side, dark below), spreading trees whose trunk forks into three real
           branches with a leafy cluster each, and slim young trees (SAPLINGS) beside the running strip; apples on
           some, blossoms on others; bushes the same way, some with berries
  plants   tall grass, ferns and round rocks in natural families with open running space between them
  depth    three layers. Front: low grass and flower clumps and the slim young trees beside the play strip (wide
           and travelling shots catch them at the frame edges; they sweep past a camera that follows a run).
           Middle: trees, bushes, house, garden, also to the sides and beside the camera side. Far: the ground
           itself rises in gentle slopes outside the flat middle (ground_z: flat within about 46 studs, 56 toward
           the camera side), then near mounds, middle hills with tiny trees and a ring of blue-lilac hills on
           every side (no visible edge of the world from any side, from high up or along a run), puffy modelled
           clouds high and low and big cloud banks behind the hills; the painted noise clouds are taken off
  house    a little smaller and softer in tone than before (it used to read as a hat behind a friend at the
           origin, lessons 7 and 26), door with a frame, knob and steps, round windows with frames and flower
           boxes, a chimney with smoke, a round-topped garden fence with a gap for the path
  motion   grass, flowers and trees sway a little, clouds drift, two butterflies, chimney smoke. Everything is a
           pure function of the story time (bake "abs0" + frame time), so two beats rendered in separate Blender
           runs show the same picture at the same time. Period 18 s (sway and smoke 6 s). Butterflies shrink away
           near a friend, near the camera, and when they would sit close to the shot's subject on screen.
           Switch off: SET_MOTION=0 in the environment, or "set_motion": false in the bake / plan.

Kept free: nothing stands inside the play zone (the clearing, and the strip |x| < 9.5 from y = -14.5 to 26 where
friends run and props stand); around it, up to about 20 studs, only low grass and small flowers (0.6 studs or
lower), so cameras can circle. Nothing sharp, nothing dark, no text.

Hiding: this set registers no occluders (sets.occluder), so the engine never hides any of its pieces: the young
trees and front clumps stay in the picture and may pass in front of the lens on a travelling shot. That is wanted.
If a shot must not have them in front of a friend, move the camera (they stand at SAPLINGS, 17 studs or more out).
The set looks after the lens itself: bushes, plant families and young trees within 46 studs shrink on the spot
when the camera comes closer than about 4 to 8 studs (objects named kids_meadow_fg), so nothing fills the lens.
"""
import math
import os

import bpy
import numpy as np

import sets as S
from sets import mat

HOUSE = (-9.0, -26.0)
TREES = [(16, -14), (24, -24), (12, -34), (-26, -14), (-22, -40), (30, -6), (-32, -2), (36, -40), (4, -46),
         (-40, -26), (44, -18), (-14, -52), (20, -56)]
SIDE_TREES = [(-38, 20), (40, 24), (-52, 44), (54, 50), (-30, 46), (33, 52), (-62, 8), (64, 10), (-24, 70), (22, 74),
              (-58, -44), (60, -50), (-70, 70), (74, 66), (-6, 92), (46, 96), (-44, 98)]
HOUSE_K = 0.9           # the house is 0.9 of its drawn size (smaller behind a friend's head; lessons 7 and 26)
SAPLINGS = [(-16.5, 17.5), (17.0, 20.0), (-21.5, 8.5), (22.0, 7.5), (-15.5, 30.0), (16.0, 33.0)]
SWAY_T = 6.0            # seconds: one sway loop (the second wave is exactly twice as fast, so it loops too)
LOOP_T = 18.0           # butterflies come back to the same place
_SPH = {}


def _sphere(segs, rings):
    """Unit sphere template: (verts N x 3, quads, tris)."""
    key = (segs, rings)
    if key not in _SPH:
        th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
        ph = np.linspace(0, np.pi, rings + 1)[1:-1]
        v = [(0.0, 0.0, 1.0)]
        for p in ph:
            for t in th:
                v.append((math.sin(p) * math.cos(t), math.sin(p) * math.sin(t), math.cos(p)))
        v.append((0.0, 0.0, -1.0))
        q, tr = [], []
        nr = rings - 1
        for s in range(segs):
            s2 = (s + 1) % segs
            tr.append((0, 1 + s, 1 + s2))
            for r in range(nr - 1):
                a, b = 1 + r * segs, 1 + (r + 1) * segs
                q.append((a + s, b + s, b + s2, a + s2))
            last = 1 + (nr - 1) * segs
            tr.append((len(v) - 1, last + s2, last + s))
        _SPH[key] = (np.array(v, np.float32), np.array(q, np.int32), np.array(tr, np.int32))
    return _SPH[key]


def _smooth(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def _rot(tilt_x=0.0, yaw_z=0.0):
    cx, sx, cz, sz = math.cos(tilt_x), math.sin(tilt_x), math.cos(yaw_z), math.sin(yaw_z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], np.float32)
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], np.float32)
    return rz @ rx


class Geo:
    """Soft round pieces gathered into ONE mesh per (material, shadow, sway): cheap to draw, cheap to sway."""

    def __init__(self, name):
        self.name = name
        self.parts = {}
        self.objects = []
        self.xf = None          # (cx, cy, k): scale the next pieces about (cx, cy, 0)
        self.dz = 0.0           # lift the next pieces (the ground height where they stand)

    def raw(self, verts, quads, tris, material, shadow=True, sway=None):
        """sway = (z0, H, amp, phase): the piece leans in the wind, more the higher it is above z0."""
        p = self.parts.setdefault((material.name, shadow, sway is not None),
                                  dict(m=material, v=[], q=[], t=[], aw=[], ph=[], n=0))
        verts = np.array(verts, np.float32)
        if self.xf:
            verts = (verts - np.array((self.xf[0], self.xf[1], 0), np.float32)) * self.xf[2] + np.array((self.xf[0], self.xf[1], 0), np.float32)
        if quads is not None and len(quads):
            p["q"].append(np.asarray(quads, np.int32) + p["n"])
        if tris is not None and len(tris):
            p["t"].append(np.asarray(tris, np.int32) + p["n"])
        p["v"].append(verts)
        p["n"] += len(verts)
        if sway is not None:
            z0, h, amp, phase = sway
            w = np.clip((verts[:, 2] - z0) / max(h, 1e-3), 0.0, 1.4) ** 1.5 * amp
            p["aw"].append(w.astype(np.float32))
            p["ph"].append(np.full(len(verts), phase, np.float32))
        if self.dz:
            verts[:, 2] += self.dz

    def blob(self, c, r, material, segs=14, rings=9, shadow=True, sway=None, rot=None, under=1.0):
        """under < 1 flattens the lower half (a dome: mushroom cap, cloud lumps)."""
        v, q, t = _sphere(segs, rings)
        v = v * np.array(r, np.float32)
        if under != 1.0:
            v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * under, v[:, 2])
        if rot is not None:
            v = v @ rot.T
        self.raw(v + np.array(c, np.float32), q, t, material, shadow, sway)

    def tube(self, pts, radii, material, segs=8, shadow=True, sway=None, cap=0.6):
        """A round stick along a line of points (trunks, branches, stems, fence rails). cap: how round the ends are."""
        pts = np.asarray(pts, np.float32)
        n = len(pts)
        radii = np.broadcast_to(np.asarray(radii, np.float32), (n,))
        tan = np.gradient(pts, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
        ref = np.array((0.0, 1.0, 0.0), np.float32) if abs(tan[0][2]) > 0.8 else np.array((0.0, 0.0, 1.0), np.float32)
        a = np.cross(tan, ref)
        a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)
        b = np.cross(tan, a)
        th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
        ring = (np.cos(th)[None, :, None] * a[:, None, :] + np.sin(th)[None, :, None] * b[:, None, :])
        v = (pts[:, None, :] + ring * radii[:, None, None]).reshape(-1, 3)
        q = []
        for i in range(n - 1):
            for s in range(segs):
                s2 = (s + 1) % segs
                q.append((i * segs + s, i * segs + s2, (i + 1) * segs + s2, (i + 1) * segs + s))
        tr = []
        if cap is not None:
            v = np.vstack([v, pts[0] - tan[0] * radii[0] * cap, pts[-1] + tan[-1] * radii[-1] * cap])
            c0, c1 = n * segs, n * segs + 1
            for s in range(segs):
                s2 = (s + 1) % segs
                tr.append((c0, s2, s))
                tr.append((c1, (n - 1) * segs + s, (n - 1) * segs + s2))
        self.raw(v, q, tr, material, shadow, sway)

    def build(self, origin=None):
        """-> the meshes that sway: [(mesh, rest N x 3, weight N, phase N)]. All objects: self.objects.
        origin: put the objects' own centre there (so they can shrink on the spot)."""
        sways = []
        for (_mn, shadow, swaying), p in self.parts.items():
            v = np.vstack(p["v"])
            if origin is not None:
                v = v - np.array(origin, np.float32)
            q = np.vstack(p["q"]) if p["q"] else np.zeros((0, 4), np.int32)
            t = np.vstack(p["t"]) if p["t"] else np.zeros((0, 3), np.int32)
            me = bpy.data.meshes.new(self.name)
            me.vertices.add(len(v))
            me.vertices.foreach_set("co", v.ravel())
            me.loops.add(len(q) * 4 + len(t) * 3)
            me.loops.foreach_set("vertex_index", np.concatenate([q.ravel(), t.ravel()]))
            me.polygons.add(len(q) + len(t))
            starts = np.concatenate([np.arange(len(q)) * 4, len(q) * 4 + np.arange(len(t)) * 3]).astype(np.int32)
            me.polygons.foreach_set("loop_start", starts)
            try:
                me.polygons.foreach_set("loop_total", np.concatenate([np.full(len(q), 4), np.full(len(t), 3)]).astype(np.int32))
            except Exception:
                pass
            me.polygons.foreach_set("use_smooth", np.ones(len(q) + len(t), bool))
            me.update(calc_edges=True)
            me.materials.append(p["m"])
            ob = bpy.data.objects.new(self.name, me)
            bpy.context.scene.collection.objects.link(ob)
            if origin is not None:
                ob.location = origin
            if not shadow:
                ob.visible_shadow = False
            self.objects.append(ob)
            if swaying:
                sways.append((me, v.copy(), np.concatenate(p["aw"]), np.concatenate(p["ph"])))
        return sways


# ------------------------------------------------------------------ where things may stand

def _in_clearing(x, y, pad=0.0):
    return (x / (11.6 + pad)) ** 2 + (y / (7.6 + pad)) ** 2 < 1.0


def ground_kind(x, y):
    """sets.ground_kind: sand on the clearing and the paths, grass everywhere else."""
    return "sand" if _in_clearing(x, y, 0.3) or _on_path(x, y, -0.3) else "grass"


def _play(x, y):
    """The play zone: friends run here and props stand here. Nothing may stick up."""
    return _in_clearing(x, y, 0.6) or (abs(x) < 9.5 and -14.5 < y < 26.0)


def _low(x, y):
    """Around the play zone, where cameras circle: only low things."""
    return (x / 20.0) ** 2 + (y / 16.0) ** 2 < 1.0 or (abs(x) < 14.0 and -9.0 < y < 34.0)


def _clear(x, y):
    """Keep the stage and the camera side open (trees, bushes)."""
    return not (-16 < x < 16 and -9 < y < 60)


def ground_z(x, y):
    """Height of the ground: flat (0) in the middle, where every staging spot is (about 46 studs each way, 56
    toward the camera side), then gentle soft slopes of a few studs further out."""
    d = math.hypot(x / 46.0, y / (56.0 if y > 0 else 46.0)) - 1.0
    if d <= 0.0:
        return 0.0
    rise = _smooth(0.0, 1.1, d) * _smooth(0.0, 40.0, 236.0 - max(abs(x), abs(y)))
    wave = 0.5 + 0.5 * math.sin(0.043 * x + 1.0) * math.cos(0.051 * y + 2.0)
    return rise * (1.0 + 3.4 * wave + 0.6 * math.sin(0.11 * x + 0.07 * y))


def path_xy(t):
    """Centre line of the path from the clearing (t = 0) to its end behind (t = 1)."""
    return math.sin(t * 2.6) * 3.0, -7.5 - t * 16.0


DOOR = (HOUSE[0] + 0.2, HOUSE[1] + 4.3)
_B0, _B1 = path_xy(0.6), (-2.5, -15.6)


def branch_xy(u):
    """The little path from the main path (u = 0) to the door steps (u = 1)."""
    x0, y0 = _B0
    x2, y2 = DOOR[0] + 0.3, DOOR[1] + 1.2
    x1, y1 = _B1
    return ((1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2)


def _on_path(x, y, pad=0.0):
    for k in range(25):
        px, py = path_xy(-0.1 + k * 1.2 / 24)
        if (x - px) ** 2 + (y - py) ** 2 < (2.9 + pad) ** 2:
            return True
    for k in range(13):
        px, py = branch_xy(k / 12)
        if (x - px) ** 2 + (y - py) ** 2 < (1.9 + pad) ** 2:
            return True
    return False


def _near_house(x, y, r=9.6):
    return math.hypot(x - HOUSE[0], y - HOUSE[1]) < r


def _near_tree(x, y, r=1.6):
    return any(math.hypot(x - tx, y - ty) < r for tx, ty in TREES + SIDE_TREES + SAPLINGS)


# ------------------------------------------------------------------ materials

def _ground_mat():
    """Grass: two greens in big soft patches, warmer and cooler patches on top, small light freckles."""
    m = bpy.data.materials.new("kid_grass")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def noise(scale, detail):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def ramp(fac, p0, c0, p1, c1):
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = p0, p1
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = c0, c1
        nt.links.new(fac, r.inputs[0])
        return r.outputs[0]

    def mix(fac, a, colour):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        nt.links.new(fac, n.inputs[0])
        nt.links.new(a, n.inputs[6])
        n.inputs[7].default_value = S.hexcol(colour)
        return n.outputs[2]

    black = (0, 0, 0, 1)
    col = ramp(noise(0.06, 2.0), 0.35, S.hexcol("#7fd07c"), 0.65, S.hexcol("#95da86"))
    col = mix(ramp(noise(0.21, 1.0), 0.50, black, 0.72, (0.55, 0.55, 0.55, 1)), col, "#b4e27a")     # sunny patches
    col = mix(ramp(noise(0.33, 1.0), 0.56, black, 0.74, (0.5, 0.5, 0.5, 1)), col, "#66c486")       # cool clover
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1.15
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    col = mix(ramp(vor.outputs["Distance"], 0.10, (0.42, 0.42, 0.42, 1), 0.24, black), col, "#b9eba6")  # freckles
    nt.links.new(col, b.inputs["Base Color"])
    return m


def _tones(name, base, light, dark, rough=0.82):
    return [mat(name, base, rough), mat(name + "_lt", light, rough), mat(name + "_dk", dark, rough)]


def _plain_sky(scene):
    """Take the painted noise clouds off the sky (this set has modelled clouds): gradient only."""
    try:
        nt = scene.world.node_tree
        bg = [n for n in nt.nodes if n.type == "BACKGROUND" and n.inputs["Color"].is_linked][0]
        mixn = bg.inputs["Color"].links[0].from_node
        src = mixn.inputs[6].links[0].from_socket
        nt.links.new(src, bg.inputs["Color"])
    except Exception:
        pass


# ------------------------------------------------------------------ pieces

def _tree(G, rng, x, y, s, tones, trunk, extra=None, extra_mat=None, detail=1.0, sway=True):
    """A lollipop tree with a clustered crown. tones = [base, light, dark]."""
    h = 5.5 * s
    top = h + 2.4 * s
    sw = (0.0, top + 2.6 * s, 0.26 * s, 0.13 * x + 0.09 * y) if sway else None
    lean = rng.uniform(-0.25, 0.25) * s
    G.tube([(x, y, -0.15), (x, y, 0.12 * s), (x + lean * 0.05, y, 0.55 * s), (x + lean * 0.3, y, h * 0.35),
            (x + lean * 0.8, y, h * 0.75), (x + lean, y, h + 0.9 * s)],
           [1.25 * s, 1.0 * s, 0.74 * s, 0.56 * s, 0.48 * s, 0.42 * s], trunk, segs=14 if detail >= 1 else 6, sway=sw, cap=None)   # the foot spreads into the ground
    cx, cy, cz, r = x + lean, y, top, 2.75 * s
    if detail >= 1:
        for a in (rng.uniform(0.4, 1.2), rng.uniform(2.2, 3.0)):        # two branches into the crown
            G.tube([(x + lean * 0.8, y, h * 0.72), (cx + math.cos(a) * 1.5 * s, cy + 0.5 * s, h + 0.7 * s)],
                   [0.3 * s, 0.2 * s], trunk, segs=6, sway=sw)
    sg, rg = (20, 12) if detail >= 1 else (12, 8)
    lg, lr = (14, 9) if detail >= 1 else (10, 6)
    G.blob((cx, cy, cz), (r, r, r * 0.93), tones[0], sg, rg, sway=sw)
    n = 6 if detail >= 1 else 3
    a0 = rng.uniform(0, 6.28)
    for k in range(n):                                                   # lobes round the middle
        a = a0 + 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        rr = r * rng.uniform(0.50, 0.64)
        zz = cz + r * rng.uniform(-0.28, 0.35)
        G.blob((cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72, zz), (rr, rr, rr * 0.92),
               tones[0] if k % 3 else tones[2 if zz < cz else 1], lg, lr, sway=sw)
    # light lobes on the sun side (the key light comes from the front right, high), dark ones underneath
    for k in range(3 if detail >= 1 else 1):
        a = rng.uniform(0.3, 1.7)
        rr = r * rng.uniform(0.44, 0.56)
        G.blob((cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.5, cz + r * rng.uniform(0.45, 0.68)),
               (rr, rr, rr * 0.85), tones[1], lg, lr, sway=sw)
    for k in range(2 if detail >= 1 else 0):
        a = rng.uniform(3.4, 5.6)
        rr = r * rng.uniform(0.46, 0.56)
        G.blob((cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.55, cz - r * rng.uniform(0.45, 0.6)),
               (rr, rr, rr * 0.85), tones[2], lg, lr, sway=sw)
    if detail >= 1:
        _leafy(G, rng, (cx, cy, cz), r * 1.02, tones, 12, sw)
    if extra:                                                            # apples or blossoms on the crown
        n = 11 if extra == "fruit" else 16
        for k in range(n):
            a = rng.uniform(0, 6.28)
            el = rng.uniform(-0.5, 0.75) if extra == "fruit" else rng.uniform(-0.2, 1.2)
            d = r * 1.02
            px, py, pz = cx + math.cos(a) * math.cos(el) * d, cy + math.sin(a) * math.cos(el) * d, cz + math.sin(el) * d * 0.93
            rr = 0.36 * s if extra == "fruit" else 0.3 * s
            G.blob((px, py, pz), (rr, rr, rr * (1.0 if extra == "fruit" else 0.7)), extra_mat[k % len(extra_mat)], 8, 6, sway=sw)


def _leafy(G, rng, c, r, tones, n, sw, seg=(8, 6)):
    """Small round leaf bunches on a crown's surface: a leafy, bumpy outline instead of a plain ball."""
    for k in range(n):
        a, el = rng.uniform(0, 6.28), rng.uniform(-0.5, 1.35)
        rr = r * rng.uniform(0.2, 0.3)
        G.blob((c[0] + math.cos(a) * math.cos(el) * r * 0.9, c[1] + math.sin(a) * math.cos(el) * r * 0.9, c[2] + math.sin(el) * r * 0.86),
               (rr, rr, rr * 0.9), tones[1 if el > 0.5 else (2 if el < -0.1 else 0)], seg[0], seg[1], sway=sw)


def _fork_tree(G, rng, x, y, s, tones, trunk, extra_mat=None, sway=True):
    """A spreading tree: the trunk forks into three real branches, each carrying its own leafy cluster."""
    h = 4.2 * s
    sw = (0.0, h + 6.5 * s, 0.3 * s, 0.13 * x + 0.09 * y) if sway else None
    G.tube([(x, y, -0.1), (x + 0.1 * s, y, h * 0.5), (x, y, h)], [0.8 * s, 0.58 * s, 0.5 * s], trunk, segs=10, sway=sw, cap=None)
    a0 = rng.uniform(0, 6.28)
    for k in range(3):
        a = a0 + k * 2.09 + rng.uniform(-0.3, 0.3)
        out, up = s * rng.uniform(2.3, 3.1), s * rng.uniform(2.6, 4.3) + (1.2 * s if k == 0 else 0)
        ex, ey, ez = x + math.cos(a) * out, y + math.sin(a) * out, h + up
        G.tube([(x, y, h - 0.4 * s), (x + math.cos(a) * out * 0.45, y + math.sin(a) * out * 0.45, h + up * 0.35), (ex, ey, ez)],
               [0.42 * s, 0.32 * s, 0.22 * s], trunk, segs=7, sway=sw)
        r = s * rng.uniform(1.75, 2.2)
        G.blob((ex, ey, ez + r * 0.45), (r, r, r * 0.88), tones[0], 16, 10, sway=sw)
        G.blob((ex + r * 0.35, ey + r * 0.3, ez + r * 0.95), (r * 0.6, r * 0.6, r * 0.5), tones[1], 12, 8, sway=sw)
        G.blob((ex - r * 0.4, ey - r * 0.2, ez + r * 0.05), (r * 0.6, r * 0.6, r * 0.5), tones[2], 12, 8, sway=sw)
        _leafy(G, rng, (ex, ey, ez + r * 0.45), r, tones, 7, sw)
        if extra_mat:
            for j in range(4):
                b, el = rng.uniform(0, 6.28), rng.uniform(-0.4, 0.6)
                G.blob((ex + math.cos(b) * math.cos(el) * r, ey + math.sin(b) * math.cos(el) * r, ez + r * 0.45 + math.sin(el) * r * 0.88),
                       (0.34 * s, 0.34 * s, 0.34 * s), extra_mat[j % len(extra_mat)], 8, 6, sway=sw)


def _sapling(G, rng, x, y, s, tones, trunk):
    """A slim young tree: a thin bending stem and a small high crown. Stands where a camera travelling beside a
    run passes, so it sweeps through the front of the picture."""
    h = 5.2 * s
    sw = (0.0, h + 2.0 * s, 0.34 * s, 0.13 * x + 0.09 * y)
    b = rng.uniform(-0.5, 0.5)
    G.tube([(x, y, -0.1), (x + b * 0.4, y, h * 0.4), (x + b, y, h * 0.8), (x + b * 1.2, y, h)], [0.3 * s, 0.24 * s, 0.19 * s, 0.15 * s],
           trunk, segs=7, sway=sw)
    G.tube([(x + b * 0.9, y, h * 0.72), (x + b + 0.9 * s, y + 0.3, h * 0.92)], [0.13 * s, 0.09 * s], trunk, segs=5, sway=sw)
    c = (x + b * 1.2, y, h + 0.7 * s)
    r = 1.35 * s
    G.blob(c, (r, r, r * 0.9), tones[0], 14, 9, sway=sw)
    G.blob((x + b + 1.0 * s, y + 0.3, h * 0.95), (r * 0.5, r * 0.5, r * 0.45), tones[1], 10, 7, sway=sw)
    _leafy(G, rng, c, r, tones, 8, sw)


def _fern(G, rng, x, y, s, mats):
    """Arching fronds from one point: each a soft leaf-shaped ribbon with a round tip."""
    n = rng.randint(6, 8)
    a0 = rng.uniform(0, 6.28)
    ph = 0.13 * x + 0.09 * y + rng.uniform(-0.5, 0.5)
    m = mats[rng.randrange(len(mats))]
    for k in range(n):
        a = a0 + 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        ln, up = s * rng.uniform(1.1, 1.6), s * rng.uniform(0.8, 1.25)
        ca, sa = math.cos(a), math.sin(a)
        v, q = [], []
        steps = 6
        for i in range(steps + 1):
            u = i / steps
            d = ln * u
            z = up * (1.0 - (2 * u - 1.0) ** 2 * 0.55) * (0.15 + 0.85 * min(1.0, u * 2.2))
            w = 0.34 * s * math.sin(math.pi * min(1.0, u * 0.9 + 0.1)) ** 0.8 + 0.03
            for sd, zz in ((-1, 0.0), (0, 0.07 * s), (1, 0.0)):
                v.append((x + ca * d - sa * w * sd, y + sa * d + ca * w * sd, z + zz))
        for i in range(steps):
            for j in range(2):
                q.append((i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1))
        G.raw(v, q, None, m, shadow=False, sway=(0.0, up, 0.14 * s, ph))


def _terrain(G, material):
    """The sloping ground further out: a soft height field round the flat middle (the big flat plane lies under it)."""
    n, half = 96, 240.0
    xs = np.linspace(-half, half, n + 1)
    z = np.array([[ground_z(x, y) for y in xs] for x in xs], np.float32)
    idx = -np.ones((n + 1, n + 1), np.int64)
    v, q = [], []
    for i in range(n):
        for j in range(n):
            if max(z[i, j], z[i + 1, j], z[i + 1, j + 1], z[i, j + 1]) < 0.004:
                continue
            quad = []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                if idx[a, b] < 0:
                    idx[a, b] = len(v)
                    v.append((xs[a], xs[b], z[a, b] if z[a, b] > 0.004 else -0.03))
                quad.append(idx[a, b])
            q.append(quad)
    G.raw(v, q, None, material, shadow=False)


def _bush(G, rng, x, y, s, tones, extra_mat=None):
    G.blob((x, y, 0.45 * s), (1.6 * s, 1.4 * s, 1.15 * s), tones[0], 16, 10)
    a0 = rng.uniform(0, 6.28)
    for k in range(3):
        a = a0 + k * 2.1 + rng.uniform(-0.3, 0.3)
        rr = s * rng.uniform(0.75, 0.95)
        G.blob((x + math.cos(a) * 1.05 * s, y + math.sin(a) * 0.9 * s, 0.35 * s + rr * 0.35), (rr, rr * 0.92, rr * 0.82),
               tones[0] if k else tones[2], 12, 8)
    G.blob((x + 0.35 * s, y + 0.3 * s, 1.15 * s), (0.85 * s, 0.8 * s, 0.6 * s), tones[1], 12, 8)
    _leafy(G, rng, (x, y, 0.45 * s), 1.45 * s, tones, 6, None)
    if extra_mat:
        for k in range(8):
            a, el = rng.uniform(0, 6.28), rng.uniform(0.25, 1.2)
            bx_, by_, bz_ = (x + math.cos(a) * math.cos(el) * 1.55 * s, y + math.sin(a) * math.cos(el) * 1.38 * s,
                             0.45 * s + math.sin(el) * 1.15 * s)
            for dx_, dz_ in ((0.0, 0.0), (0.17 * s, -0.06 * s), (0.07 * s, 0.15 * s)):      # small berries in threes
                G.blob((bx_ + dx_, by_, bz_ + dz_), (0.115 * s, 0.115 * s, 0.11 * s), extra_mat, 8, 5)


def _tuft(G, rng, x, y, hmax, mats, sway=True):
    """A clump of soft rounded grass blades leaning outwards."""
    n = rng.randint(5, 7)
    a0 = rng.uniform(0, 6.28)
    ph = 0.13 * x + 0.09 * y + rng.uniform(-0.5, 0.5)
    m = mats[rng.randrange(len(mats))]
    for k in range(n):
        a = a0 + 2 * math.pi * k / n + rng.uniform(-0.35, 0.35)
        h = hmax * rng.uniform(0.55, 1.0)
        out = h * rng.uniform(0.25, 0.6)
        w = 0.085 + 0.09 * h
        ca, sa = math.cos(a), math.sin(a)
        bx, by = x + ca * 0.1, y + sa * 0.1
        v, q, t = [], [], []
        for u, ww in ((0.0, 1.0), (0.4, 0.92), (0.78, 0.62)):
            cx_, cy_, cz_ = bx + ca * out * u * u, by + sa * out * u * u, h * u
            for dx, dy in ((1, 0), (0, 0.4), (-1, 0), (0, -0.4)):        # flat rounded cross-section
                v.append((cx_ + (-sa * dx + ca * dy) * w * ww, cy_ + (ca * dx + sa * dy) * w * ww, cz_))
        v.append((bx + ca * out, by + sa * out, h))
        for i in range(2):
            for s_ in range(4):
                s2 = (s_ + 1) % 4
                q.append((i * 4 + s_, i * 4 + s2, (i + 1) * 4 + s2, (i + 1) * 4 + s_))
        for s_ in range(4):
            t.append((8 + s_, 8 + (s_ + 1) % 4, 12))
        G.raw(v, q, t, m, shadow=False, sway=(0.0, hmax, 0.2 * hmax, ph) if sway else None)


_DAISY = None


def _daisy():
    """A five-petal flower head: a lobed disc (centre raised a little)."""
    global _DAISY
    if _DAISY is None:
        n = 20
        th = np.linspace(0, 2 * np.pi, n, endpoint=False)
        r = 0.66 + 0.34 * np.abs(np.cos(2.5 * th)) ** 0.7
        v = np.zeros((n + 1, 3), np.float32)
        v[1:, 0], v[1:, 1], v[1:, 2] = r * np.cos(th), r * np.sin(th), -0.12
        v[0, 2] = 0.1
        _DAISY = (v, np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], np.int32))
    return _DAISY


def _flower(G, rng, x, y, kind, petal, centre, stem, size, hmax):
    h = hmax * rng.uniform(0.7, 1.0)
    ph = 0.13 * x + 0.09 * y + rng.uniform(-0.5, 0.5)
    sw = (0.0, h + 0.2, 0.09, ph)
    lx, ly = rng.uniform(-0.08, 0.08), rng.uniform(-0.02, 0.1)
    if kind == "clover":                                 # low white dots in the grass
        G.blob((x, y, 0.13), (size * 0.5, size * 0.5, 0.13), petal, 8, 5, shadow=False)
        return
    G.tube([(x, y, 0.0), (x + lx, y + ly, h)], [0.05, 0.04], stem, segs=4, shadow=False, sway=sw, cap=None)
    if kind == "tulip":
        G.blob((x + lx, y + ly, h + size * 0.55), (size * 0.62, size * 0.62, size * 0.8), petal, 8, 6, shadow=False, sway=sw)
        return
    v, t = _daisy()
    R = _rot(rng.uniform(0.5, 0.95), rng.uniform(-0.9, 0.9))          # heads look up and a little to the camera side
    G.raw((v * size) @ R.T + np.array((x + lx, y + ly, h), np.float32), None, t, petal, shadow=False, sway=sw)
    c = np.array((0, 0, 0.1 * size), np.float32) @ R.T
    G.blob((x + lx + c[0], y + ly + c[1], h + c[2]), (size * 0.3, size * 0.3, size * 0.22), centre, 8, 5, shadow=False,
           sway=sw, rot=R)


def _path(G, sand, rim):
    """The clearing and the paths: a flat top with a soft sloping edge, on a wider, warmer rim."""
    n = 96
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    wob = 1.03 + 0.03 * np.sin(3 * th + 1.0) + 0.022 * np.sin(5 * th + 2.0) + 0.012 * np.sin(9 * th)
    ex, ey = 11.0 * wob * np.cos(th), 7.0 * wob * np.sin(th)
    nrm = np.stack([np.cos(th) / 11.0, np.sin(th) / 7.0], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)

    def rings(offsets, zs, material):
        v = [(0.0, 0.0, zs[0])]
        for off, z in zip(offsets, zs):
            v += [(ex[k] + nrm[k, 0] * off, ey[k] + nrm[k, 1] * off, z) for k in range(n)]
        tr = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        q = []
        for r in range(len(offsets) - 1):
            a, b = 1 + r * n, 1 + (r + 1) * n
            q += [(a + k, b + k, b + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
        G.raw(v, q, tr, material, shadow=False)

    rings((-0.35, 0.0, 0.3), (0.07, 0.07, 0.0), sand)
    rings((0.45, 0.75, 1.0), (0.035, 0.035, 0.0), rim)

    def ribbon(fn, t0, t1, steps, half, material, z, skirt, taper=0.12):
        pts = np.array([fn(t0 + (t1 - t0) * i / steps) for i in range(steps + 1)], np.float32)
        tan = np.gradient(pts, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        side = np.stack([-tan[:, 1], tan[:, 0]], 1)
        v, q = [], []
        for i in range(steps + 1):
            u = i / steps
            w = half(u) * min(1.0, math.sin(min(1.0, (1.0 - u) / taper) * math.pi / 2) + 0.02)   # round end
            for d, zz in ((-w - skirt, 0.0), (-w, z), (0.0, z), (w, z), (w + skirt, 0.0)):
                v.append((pts[i, 0] + side[i, 0] * d, pts[i, 1] + side[i, 1] * d, zz))
        for i in range(steps):
            for j in range(4):
                q.append((i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1))
        G.raw(v, q, None, material, shadow=False)

    hw = lambda u: 2.35 + 0.22 * math.sin(u * 9.0) + 0.12 * math.sin(u * 23.0)      # noqa: E731
    ribbon(path_xy, -0.12, 1.14, 44, hw, sand, 0.07, 0.3)
    ribbon(path_xy, -0.12, 1.16, 44, lambda u: hw(u) + 0.5, rim, 0.035, 0.3)
    bw = lambda u: 1.25 + 0.12 * math.sin(u * 11.0)                               # noqa: E731
    ribbon(branch_xy, 0.0, 1.0, 20, bw, sand, 0.07, 0.25, taper=0.01)
    ribbon(branch_xy, 0.0, 1.0, 20, lambda u: bw(u) + 0.42, rim, 0.035, 0.25, taper=0.01)


def _house(G, rng, M):
    """The mushroom house at HOUSE. Returns the chimney mouth (x, y, z) for the smoke."""
    hx, hy = HOUSE

    def P(a, du, z, r):
        """A point on / near the round wall: a = angle from the front (+y), du = sideways, r = distance out."""
        return (hx + math.sin(a) * r + math.cos(a) * du, hy + math.cos(a) * r - math.sin(a) * du, z)

    # stem: a soft pot shape (wider at the foot)
    prof = [(-0.2, 3.9), (0.4, 4.05), (1.6, 4.0), (3.2, 3.7), (4.8, 3.45), (6.3, 3.35)]
    G.tube([(hx, hy, z) for z, _r in prof], [r for _z, r in prof], M["stem"], segs=28, cap=None)
    G.tube([(hx, hy, -0.1), (hx, hy, 0.55)], [4.25, 4.18], M["stem_dk"], segs=28, cap=None)          # base band
    # cap, a touch smaller and softer than the first version; pale underside
    G.blob((hx, hy, 6.5), (6.25, 6.25, 4.05), M["cap"], 32, 16, under=0.3)
    G.blob((hx, hy, 5.7), (5.6, 5.6, 0.75), M["gill"], 28, 8)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        zz = 8.35 + 0.5 * math.sin(a * 2)
        G.blob((hx + 4.85 * math.cos(a), hy + 4.85 * math.sin(a), zz), (0.98, 0.98, 0.6), M["dots"], 12, 7)
    G.blob((hx - 0.5, hy + 0.6, 10.45), (1.25, 1.25, 0.6), M["dots"], 12, 7)
    # door: frame, door leaf, little round window, knob, two steps
    R0 = 3.95
    G.blob(P(0.05, 0, 2.35, R0 - 0.05), (1.62, 0.34, 2.3), M["frame"], 16, 10)
    G.blob(P(0.05, 0, 2.3, R0 + 0.12), (1.3, 0.3, 2.0), M["door"], 16, 10)
    G.blob(P(0.05, 0, 3.15, R0 + 0.36), (0.42, 0.1, 0.42), M["window"], 10, 6)
    G.blob(P(0.05, 0.75, 2.05, R0 + 0.42), (0.17, 0.17, 0.17), M["knob"], 8, 6)
    G.blob(P(0.05, 0, 0.12, R0 + 1.2), (2.1, 1.25, 0.34), M["stone"], 16, 8)
    G.blob(P(0.05, 0, 0.42, R0 + 0.65), (1.6, 0.85, 0.32), M["stone_lt"], 16, 8)
    # two round windows with a frame, a cross and a flower box
    flat = np.diag([1.0, 0.3, 1.0]).astype(np.float32)
    for a in (-0.66, 0.74):
        rw = 3.62
        G.blob(P(a, 0, 4.35, rw), (0.92, 0.92, 0.92), M["window"], 14, 9, rot=_rot(0, -a) @ flat)
        ring = [P(a, 0.98 * math.cos(t), 4.35 + 0.98 * math.sin(t), rw + 0.2) for t in np.linspace(0, 2 * np.pi, 17)]
        G.tube(ring, 0.17, M["frame"], segs=6, cap=None)
        G.tube([P(a, -0.95, 4.35, rw + 0.24), P(a, 0.95, 4.35, rw + 0.24)], 0.085, M["frame"], segs=5)
        G.tube([P(a, 0, 3.4, rw + 0.24), P(a, 0, 5.3, rw + 0.24)], 0.085, M["frame"], segs=5)
        G.tube([P(a, -1.0, 3.12, rw + 0.38), P(a, 1.0, 3.12, rw + 0.38)], 0.27, M["door"], segs=8)
        dv, dt = _daisy()                                 # real little flowers in the box: stem, leaves, a daisy head
        for k, du in enumerate((-0.72, -0.24, 0.26, 0.74)):
            top = 3.62 + 0.14 * (k % 2)
            G.tube([P(a, du, 3.25, rw + 0.4), P(a, du, top, rw + 0.5)], 0.035, M["leaf"], segs=4, shadow=False, cap=None)
            G.blob(P(a, du - 0.1, 3.42, rw + 0.46), (0.16, 0.1, 0.07), M["leaf"], 8, 4, shadow=False, rot=_rot(0.5, -a))
            G.blob(P(a, du + 0.12, 3.4, rw + 0.5), (0.15, 0.1, 0.07), M["leaf"], 8, 4, shadow=False, rot=_rot(-0.4, -a))
            R = _rot(1.0, math.pi - a)                    # the heads look out from the wall and a little up
            c = np.array(P(a, du, top, rw + 0.52), np.float32)
            G.raw((dv * 0.26) @ R.T + c, None, dt, M["petals"][(k + (a > 0)) % 4], shadow=False)
            G.blob(tuple(c + np.array((0, 0, 0.03), np.float32) @ R.T), (0.085, 0.085, 0.06), M["fl_centre"], 8, 5, shadow=False, rot=R)
    # chimney on the cap (back right, so it never sits over the door)
    c0, c1 = (hx + 3.3, hy - 1.2, 8.6), (hx + 3.75, hy - 1.3, 11.15)
    G.tube([c0, c1], [0.8, 0.72], M["chim"], segs=12, cap=None)
    G.tube([(c1[0] - 0.03, c1[1], c1[2] - 0.2), (c1[0] + 0.04, c1[1], c1[2] + 0.28)], [0.95, 0.95], M["chim_lt"], segs=12, cap=0.25)
    G.blob((c1[0] + 0.04, c1[1], c1[2] + 0.3), (0.6, 0.6, 0.12), M["chim_in"], 10, 5)
    return (c1[0] + 0.05, c1[1], c1[2] + 0.4)


def _fence(G, M, gap):
    """A low round-topped fence round the front garden, open where the little path comes in."""
    hx, hy = HOUSE
    r = 8.3
    a, runs, run = -1.75, [], []
    while a <= 1.75:
        if abs(a - gap) > 0.27:
            run.append(a)
        elif run:
            runs.append(run)
            run = []
        a += 0.105
    if run:
        runs.append(run)
    for run in runs:
        for a in run:
            x, y = hx + math.sin(a) * r, hy + math.cos(a) * r
            G.tube([(x, y, -0.05), (x, y, 1.42)], [0.17, 0.17], M["fence"], segs=6, cap=0.3)
            G.blob((x, y, 1.47), (0.22, 0.22, 0.2), M["fence"], 8, 6)             # a round head on every post
        if len(run) > 2:
            for z in (0.5, 1.02):
                G.tube([(hx + math.sin(a) * r, hy + math.cos(a) * r, z) for a in run], 0.085, M["fence_dk"], segs=5)
        for a in (run[0], run[-1]):                                       # round post heads at the ends
            G.blob((hx + math.sin(a) * r, hy + math.cos(a) * r, 1.62), (0.27, 0.27, 0.27), M["fence"], 8, 6)


def _cloud(rng, tones, name, sx=1.0):
    """One puffy cloud as its own object (it drifts): a few round lumps with flat-ish undersides."""
    G = Geo(name)
    n = rng.randint(4, 6)
    w = 24.0 * sx
    for k in range(n):
        u = (k + 0.5) / n - 0.5
        r = (15.0 + 9.0 * math.cos(u * 3.0) + rng.uniform(-2, 2)) * sx ** 0.5
        G.blob((u * 2 * w, rng.uniform(-5, 5), r * 0.3), (r * 1.2, r * 1.05, r * 0.8), tones[0], 16, 10, shadow=False, under=0.45)
        if k % 2 == 0:
            G.blob((u * 2 * w + r * 0.3, rng.uniform(-3, 6), r * 0.9), (r * 0.7, r * 0.65, r * 0.5), tones[1], 12, 8, shadow=False)
    G.build()
    root = bpy.data.objects.new(name + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in G.objects:
        o.parent = root
    return root


def _butterfly(name, wing, spot, body):
    """Body + two wing objects that flap round the body's long axis (+y is forward)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_mode = "XYZ"
    G = Geo(name + "_body")
    G.blob((0, 0, 0), (0.07, 0.3, 0.07), body, 8, 6, shadow=False)
    G.blob((0, 0.3, 0.02), (0.085, 0.085, 0.085), body, 8, 5, shadow=False)
    G.build()
    for o in G.objects:
        o.parent = root
    wings = []
    for side in (-1, 1):
        W = Geo("%s_wing" % name)
        W.blob((side * 0.36, 0.16, 0), (0.36, 0.3, 0.025), wing, 12, 6, shadow=False)
        W.blob((side * 0.27, -0.2, 0), (0.26, 0.22, 0.025), wing, 12, 6, shadow=False)
        W.blob((side * 0.4, 0.17, 0.012), (0.15, 0.13, 0.03), spot, 8, 4, shadow=False)
        W.build()
        hinge = bpy.data.objects.new(name + "_hinge", None)
        bpy.context.scene.collection.objects.link(hinge)
        hinge.parent = root
        hinge.rotation_mode = "XYZ"
        for o in W.objects:
            o.parent = hinge
        wings.append((hinge, side))
    return root, wings


# ------------------------------------------------------------------ build

def build(rng, lk):
    scene = bpy.context.scene
    _plain_sky(scene)
    ground = _ground_mat()
    S.plane("kid_ground", -900, -900, 900, 900, 0.0, ground)
    sand = S._noise_mat("kid_path", "#fbe9c8", "#f6dfb9", scale=22.0, rough=0.88, bump=0.0, detail=2)
    rim = S._noise_mat("kid_path_rim", "#f0cfa3", "#e9c596", scale=22.0, rough=0.88, bump=0.0, detail=2)
    leaf = [_tones("kid_leaf_mint", "#8fdcb4", "#b3ecc9", "#74c9a3"), _tones("kid_leaf_peach", "#ffc6a8", "#ffdcc4", "#f5ac90"),
            _tones("kid_leaf_lilac", "#cdb8f2", "#e0d2fa", "#b7a0e6"), _tones("kid_leaf_green", "#7fcf8a", "#a5e19d", "#68bd7f")]
    trunk = S._noise_mat("kid_trunk", "#cf9c72", "#b98558", scale=150.0, rough=0.85, bump=0.0, detail=3)   # blotchy bark
    knot = mat("kid_trunk_knot", "#ad7a52", 0.85)
    dapple = mat("kid_dapple", "#74c880", 0.92, spec=0.1)             # soft leaf-shadow patches on the grass
    toy = dict(ball=mat("kid_toy_ball", "#ffd76a", 0.45), band=mat("kid_toy_band", "#8fc7ff", 0.45),
               pail=mat("kid_toy_pail", "#9ad8e6", 0.5), wood=mat("kid_toy_wood", "#e0b78c", 0.8), wood_lt=mat("kid_toy_wood_lt", "#f3d9b5", 0.8))
    blades = [mat("kid_blade_a", "#6fc777", 0.9), mat("kid_blade_b", "#9ade84", 0.9), mat("kid_blade_c", "#84d38b", 0.9)]
    stem_g = mat("kid_fl_stem", "#79c97b", 0.85)
    petals = [mat("kid_fl_pink", "#ff9fc4", 0.6), mat("kid_fl_yellow", "#ffe066", 0.6),
              mat("kid_fl_white", "#ffffff", 0.6), mat("kid_fl_blue", "#9ccfff", 0.6), mat("kid_fl_lilac", "#d3b4f5", 0.6),
              mat("kid_fl_coral", "#ffab91", 0.6)]
    centre = mat("kid_fl_centre", "#ffb347", 0.6)
    pebble = [mat("kid_pebble_a", "#e6dfd6", 0.8), mat("kid_pebble_b", "#d3cde6", 0.8), mat("kid_pebble_c", "#ecd6c3", 0.8)]
    apple, berry = [mat("kid_apple", "#ff8f8a", 0.5), mat("kid_apple_b", "#ffb56b", 0.5)], mat("kid_berry", "#f58bb0", 0.5)
    bloss = [mat("kid_blossom", "#fff3f8", 0.6), mat("kid_blossom_b", "#ffc9de", 0.6)]
    hill_near = [mat("kid_hill_n1", "#93d893", 0.95), mat("kid_hill_n2", "#a6df98", 0.95)]
    hill_mid = [mat("kid_hill_a", "#9fdc9c", 0.95), mat("kid_hill_b", "#b5e6a4", 0.95), mat("kid_hill_c", "#8fd3a9", 0.95)]
    hill_far = [mat("kid_hill_f1", "#a8d8c4", 0.95), mat("kid_hill_f2", "#b4cfe6", 0.95), mat("kid_hill_f3", "#c3c6ee", 0.95)]
    cloud = [mat("kid_cloud", "#fbfaff", 1.0, emit=0.3), mat("kid_cloud_lt", "#ffffff", 1.0, emit=0.36)]
    for m_ in cloud:
        m_["no_haze"] = True
    M = dict(cap=mat("kid_cap", "#ff9a90", 0.6), dots=mat("kid_dots", "#fffaf2", 0.6), gill=mat("kid_gill", "#ffe3cf", 0.8),
             stem=mat("kid_stem", "#fff3df", 0.7), stem_dk=mat("kid_stem_dk", "#f6dfc3", 0.75),
             door=mat("kid_door", "#c2916a", 0.7), frame=mat("kid_frame", "#e9bf93", 0.7),
             window=mat("kid_window", "#ffe9a8", 0.4, emit=0.4), knob=mat("kid_knob", "#ffd76a", 0.4),
             stone=mat("kid_stone", "#d9d3e4", 0.85), stone_lt=mat("kid_stone_lt", "#e8e3ee", 0.85),
             chim=mat("kid_chim", "#f0c9a6", 0.8), chim_lt=mat("kid_chim_lt", "#fff0dc", 0.8), chim_in=mat("kid_chim_in", "#b98f78", 0.9),
             fence=mat("kid_fence", "#fff6e8", 0.7), fence_dk=mat("kid_fence_dk", "#f3dcc0", 0.7), petals=petals,
             leaf=mat("kid_box_leaf", "#79c97b", 0.85), fl_centre=centre)
    smoke_m = mat("kid_smoke", "#fbf7ff", 1.0, emit=0.25)
    G = Geo("kids_meadow")
    groups_lens = []                                       # (Geo, x, y, radius): plants that duck away from the lens

    def lens_group(x, y, rad):
        g = Geo("kids_meadow_fg")
        groups_lens.append((g, x, y, rad))
        return g

    _path(G, sand, rim)
    _terrain(G, ground)
    ferns = [mat("kid_fern_a", "#63c79a", 0.85), mat("kid_fern_b", "#7ad3a0", 0.85)]
    rock = [mat("kid_rock_a", "#d8d2e2", 0.85), mat("kid_rock_b", "#e4dccf", 0.85), mat("kid_rock_c", "#c9cfe6", 0.85)]

    # ---- mushroom house, fence
    hx, hy = HOUSE
    G.xf = (hx, hy, HOUSE_K)
    chimney = _house(G, rng, M)
    chimney = (hx + (chimney[0] - hx) * HOUSE_K, hy + (chimney[1] - hy) * HOUSE_K, chimney[2] * HOUSE_K)
    G.xf = None
    gap = 0.0
    for k in range(41):                                   # the fence opens where the little path crosses it
        bx, by = branch_xy(k / 40)
        if math.hypot(bx - hx, by - hy) <= 8.3:
            gap = math.atan2(bx - hx, by - hy)
            break
    _fence(G, M, gap)

    # ---- trees at the 13 spots (same places as before), clustered crowns
    for k, (x, y) in enumerate(TREES):
        s = rng.uniform(0.85, 1.25)
        kind = k % len(leaf)
        extra, em = None, None
        if kind in (0, 3) and k in (0, 3, 4, 7):          # apples on a few mint / green trees
            extra, em = "fruit", apple
        elif kind == 2 and k != 10 or k == 5:             # blossoms on the lilac ones and one peach
            extra, em = "blossom", bloss
        G.dz = ground_z(x, y)
        if k in (1, 6, 8, 11):                             # every third or so is a spreading tree with real branches
            _fork_tree(G, rng, x, y, s, leaf[kind], trunk, apple if k in (1, 8) else None)
        else:
            _tree(G, rng, x, y, s, leaf[kind], trunk, extra, em)
    for k, (x, y) in enumerate(TREES + SIDE_TREES[:8] + SAPLINGS):   # bark knots and soft leaf-shadow patches
        G.dz = 0.0
        if k < len(TREES):
            for j in range(2):
                a = rng.uniform(0.9, 2.3)
                G.blob((x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, rng.uniform(1.3, 3.4)), (0.17, 0.05, 0.25), knot, 10, 6,
                       shadow=False, rot=_rot(0, a - math.pi / 2))     # a flat knot in the bark, not a bean stuck on
        if ground_z(x, y) > 0:
            continue
        for j in range(4 if k >= len(TREES) + 8 else 9):
            a, d = rng.uniform(0, 6.28), rng.uniform(1.6, 5.2) * (0.6 if k >= len(TREES) + 8 else 1.0)
            px, py = x + 1.2 + math.cos(a) * d, y - 0.4 + math.sin(a) * d * 0.8
            if _in_clearing(px, py, 1.4) or _on_path(px, py, 1.0) or _near_house(px, py, 6.0):
                continue
            r = rng.uniform(0.45, 1.1)
            th = np.linspace(0, 2 * np.pi, 14, endpoint=False) + rng.uniform(0, 3.1)
            rr = r * (1.0 + 0.18 * np.sin(3 * th + j))
            v = np.zeros((15, 3), np.float32)
            v[1:, 0], v[1:, 1] = px + rr * 1.25 * np.cos(th), py + rr * np.sin(th)
            v[0, 0], v[0, 1] = px, py
            v[:, 2] = 0.02
            G.raw(v, None, [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)], dapple, shadow=False)
    # ---- "someone plays here": a ball and a pail in the garden, a log seat and a stump under the apple tree
    G.blob((hx - 4.9, hy + 4.9, 0.62), (0.62, 0.62, 0.62), toy["ball"], 14, 9)
    G.blob((hx - 4.9, hy + 4.9, 0.62), (0.64, 0.64, 0.2), toy["band"], 14, 5)
    bx, by = hx - 3.3, hy + 6.5
    G.tube([(bx, by, 0.0), (bx, by, 0.75)], [0.34, 0.45], toy["pail"], segs=12, cap=0.15)
    G.tube([(bx + 0.45 * math.cos(t), by, 0.72 + 0.5 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], 0.05, toy["wood_lt"], segs=5)
    G.tube([(18.0, -11.3, 0.55), (20.4, -10.6, 0.55)], [0.55, 0.55], toy["wood"], segs=12, cap=0.12)
    for ex, ey in ((17.93, -11.32), (20.47, -10.58)):
        G.blob((ex, ey, 0.55), (0.1, 0.44, 0.44), toy["wood_lt"], 10, 6, rot=_rot(0, 0.28))
    G.tube([(21.6, -12.4, 0.0), (21.6, -12.4, 0.6)], [0.62, 0.55], toy["wood"], segs=12, cap=0.1)
    G.blob((21.6, -12.4, 0.62), (0.46, 0.46, 0.06), toy["wood_lt"], 12, 4)
    G.blob((21.5, -12.3, 0.95), (0.3, 0.3, 0.3), apple[0], 10, 7)
    for k, (x, y) in enumerate(SIDE_TREES):               # the sides and beside the camera side: runs and turned cameras
        G.dz = ground_z(x, y)
        if k % 3 == 1:
            _fork_tree(G, rng, x, y, rng.uniform(0.9, 1.2), leaf[(k + 1) % 4], trunk, sway=math.hypot(x, y) < 60)
        else:
            _tree(G, rng, x, y, rng.uniform(0.9, 1.3), leaf[(k + 1) % 4], trunk, detail=0.5, sway=math.hypot(x, y) < 60)
    for k in range(16):                                   # smaller, simpler trees further back
        a = rng.uniform(math.pi * 1.02, math.pi * 1.98)
        r = rng.uniform(64, 96)
        x, y = math.cos(a) * r * 1.25, math.sin(a) * r
        G.dz = ground_z(x, y)
        _tree(G, rng, x, y, rng.uniform(1.0, 1.5), leaf[(k + 2) % 4], trunk, detail=0.5, sway=False)
    for k, (x, y) in enumerate(SAPLINGS):                  # slim young trees beside the running strip
        _sapling(lens_group(x, y, 1.8), rng, x, y, rng.uniform(0.9, 1.1), leaf[(k * 3 + 1) % 4], trunk)

    # ---- bushes: behind, at the sides, and a few far beside the camera side
    for k in range(44):
        if k < 26:
            a, r = rng.uniform(math.pi * 0.95, math.pi * 2.05), rng.uniform(13, 60)
        else:
            a, r = rng.uniform(math.pi * 0.05, math.pi * 0.95), rng.uniform(24, 70)
        x, y = math.cos(a) * r * 1.3, math.sin(a) * r
        s = rng.uniform(1.0, 2.2)
        if not _clear(x, y) or _on_path(x, y, 2.0 * s) or _near_house(x, y, 10.5 + s) or _near_tree(x, y, 2.5 + s):
            continue
        if k >= 26 and abs(x) < 22:
            continue
        if _low(x, y):
            s = min(s, 1.0)
            if (x / 17.0) ** 2 + (y / 13.0) ** 2 < 1.0:
                continue
        Gb = lens_group(x, y, 1.8 * s) if math.hypot(x, y) < 46 else G
        Gb.dz = ground_z(x, y)
        _bush(Gb, rng, x, y, s, leaf[(k + 1) % 4], berry if k % 4 == 0 else (bloss[0] if k % 4 == 2 else None))
    G.dz = 0.0
    for a, s in ((-1.25, 1.0), (1.2, 0.85)):               # two garden bushes inside the fence
        _bush(G, rng, hx + math.sin(a) * 6.3, hy + math.cos(a) * 6.3, s, leaf[3 if a < 0 else 0], bloss[1] if a < 0 else None)

    # ---- hills: near mounds, the middle range (with tiny trees), far blue hills, and a ring all round
    def hill(x, y, z, rx, ry, rz, m, segs=32, rings=12):
        G.blob((x, y, z), (rx, ry, rz), m, segs, rings, shadow=False)

    for k in range(6):
        x = -150 + k * 60 + rng.uniform(-10, 10)
        hill(x, rng.uniform(-88, -74), -9, rng.uniform(34, 46), rng.uniform(16, 22), rng.uniform(15, 20), hill_near[k % 2])
    mids = []
    for k in range(9):
        x = -170 + k * 42 + rng.uniform(-8, 8)
        y = rng.uniform(-150, -112)
        rx, ry, rz = rng.uniform(40, 60), rng.uniform(22, 32), rng.uniform(26, 38)
        hill(x, y, -10, rx, ry, rz, hill_mid[k % 3])
        mids.append((x, y, rx, ry, rz))
    for side in (-1, 1):
        hill(side * 120, -40, -12, 50, 70, 26, hill_mid[1])
        hill(side * 135, 60, -12, 46, 60, 22, hill_mid[0])
        hill(side * 70, 150, -12, 60, 40, 22, hill_mid[2])
        mids += [(side * 120, -40, 50, 70, 26), (side * 135, 60, 46, 60, 22)]
    hill(0, 170, -12, 70, 36, 19, hill_mid[1])
    for k in range(20):                                   # the far ring: big soft blue-lilac hills on every side
        a = 2 * math.pi * (k + 0.5) / 20
        r = rng.uniform(270, 330)
        hill(math.cos(a) * r * 1.15, math.sin(a) * r, -25, rng.uniform(85, 120), rng.uniform(60, 85),
             rng.uniform(60, 105) * (1.0 if math.sin(a) < 0.3 else 0.75), hill_far[k % 3], 36, 12)
    placed = []
    for k in range(36):                                   # tiny lollipop trees on the middle hills
        x, y, rx, ry, rz = mids[k % len(mids)]
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0.25, 0.75)
        s = None
        for _try in range(30):                            # two crowns never overlap (2026-12-23): a tree that would
            dx, dy = math.cos(a) * d, math.sin(a) * d     # touch another is moved round its hill (no extra random
            if math.hypot(x + dx * rx, y + dy * ry) > math.hypot(x, y):       # numbers: the rest of the set stays)
                dx, dy = -dx, -dy                         # only on the side that faces the meadow
            z = -10 + rz * math.sqrt(max(0.05, 1 - dx * dx - dy * dy))
            px, py = x + dx * rx, y + dy * ry
            if s is None:
                s = rng.uniform(1.6, 2.6)
            az_, ds_ = math.atan2(py, px), math.hypot(px, py)
            el_, rr_ = (z + 3.2 * s - 3.0) / ds_, 1.65 * s / ds_          # as the play zone sees it: where its crown is
            dz_ = lambda q: abs((az_ - q + math.pi) % (2 * math.pi) - math.pi)      # in the sky and how big
            ok_ = all(dz_(qa) > rr_ + qr or not (-(rr_ + qr) - 2.0 * qr < el_ - qe < rr_ + qr)
                      and not (-(rr_ + qr) - 2.0 * rr_ < qe - el_ < rr_ + qr) for qa, qe, qr in placed) and \
                all(dz_(math.atan2(ty, tx)) > 4.6 / math.hypot(tx, ty) + rr_
                    or el_ - rr_ > 11.5 / math.hypot(tx, ty) for tx, ty in TREES + SIDE_TREES)
            if ok_:
                break                                     # no crown on another crown or on its trunk, none on or
            a += 0.8                                      # behind a tree of the set
            d = 0.25 + (d - 0.25 + 0.17) % 0.5
        if not ok_:
            continue                                      # no free place on this hill: one tree fewer
        placed.append((az_, el_, rr_))
        G.tube([(px, py, z - 1), (px, py, z + 2.2 * s)], [0.4 * s, 0.3 * s], trunk, segs=5, shadow=False, cap=None)
        G.blob((px, py, z + 3.2 * s), (1.5 * s, 1.5 * s, 1.5 * s), leaf[k % 4][0], 10, 7, shadow=False)

    # ---- grass tufts: clumps of clumps; low near the play zone, none in it
    def free_ground(x, y, pad=0.0):
        return not (_play(x, y) or _on_path(x, y, pad) or _near_house(x, y, 4.9) or _near_tree(x, y, 1.1))

    for k in range(190):
        r = 12.0 + 58.0 * rng.random() ** 1.5
        a = rng.uniform(0, 2 * math.pi)
        gx, gy = math.cos(a) * r * 1.15, math.sin(a) * r * 0.95 - 4.0
        for j in range(rng.randint(2, 5)):
            x, y = gx + rng.gauss(0, 1.1), gy + rng.gauss(0, 0.9)
            if not free_ground(x, y, 0.3):
                continue
            hmax = rng.uniform(0.3, 0.45) if _low(x, y) else rng.uniform(0.5, 0.95)
            G.dz = ground_z(x, y)
            _tuft(G, rng, x, y, hmax, blades, sway=math.hypot(x, y) < 48)
    G.dz = 0.0
    # tall grass, ferns and rocks in natural families (outside the low ring), with open running space between
    fams = [(-23.0, -9.0), (22.5, -19.0), (-18.5, -31.0), (27.0, 3.0), (-27.5, 9.0), (-19.0, 20.5), (19.5, 23.0), (9.5, -27.5),
            (-33, -34), (34, -30), (-36, 26), (38, 34), (2, -38), (-12, 40), (14, 43), (-44, -8), (47, -4), (-5, -60), (26, -47)]
    for fi, (fx, fy) in enumerate(fams):
        Gf = lens_group(fx, fy, 3.6)
        for j in range(rng.randint(4, 6)):
            x, y = fx + rng.gauss(0, 1.5), fy + rng.gauss(0, 1.2)
            if not free_ground(x, y, 0.8) or _low(x, y) and (x / 17.5) ** 2 + (y / 13.5) ** 2 < 1.0 or _near_house(x, y, 9.0):
                continue
            Gf.dz = ground_z(x, y)
            near = _low(x, y)
            kind = (j + fi) % 3
            if kind == 0:
                _fern(Gf, rng, x, y, rng.uniform(0.55, 0.7) if near else rng.uniform(0.9, 1.3), ferns)
            elif kind == 1:
                _tuft(Gf, rng, x, y, rng.uniform(0.5, 0.6) if near else rng.uniform(1.2, 1.9), blades)
            else:
                r = rng.uniform(0.3, 0.45) if near else rng.uniform(0.55, 1.1)
                Gf.blob((x, y, r * 0.28), (r * rng.uniform(1.0, 1.35), r, r * 0.7), rock[(j + fi) % 3], 12, 8, rot=_rot(0, rng.uniform(0, 3.1)))
                Gf.blob((x + r * 1.05, y + r * 0.3, r * 0.14), (r * 0.5, r * 0.45, r * 0.36), rock[(j + fi + 1) % 3], 10, 6)
    G.dz = 0.0
    for k in range(64):                                   # a soft fringe along the sides of the clearing
        a = 2 * math.pi * k / 64
        x, y = 12.6 * math.cos(a) + rng.uniform(-0.4, 0.4), 8.6 * math.sin(a) + rng.uniform(-0.4, 0.4)
        if free_ground(x, y, 0.2):
            _tuft(G, rng, x, y, rng.uniform(0.26, 0.4), blades)
    for k in range(40):                                   # and along the path behind
        px, py = path_xy(0.45 + 0.7 * k / 40)
        x, y = px + (1 if k % 2 else -1) * rng.uniform(3.0, 3.7), py + rng.uniform(-0.3, 0.3)
        if free_ground(x, y, 0.05):
            _tuft(G, rng, x, y, rng.uniform(0.35, 0.6), blades)

    # ---- flowers in natural groups (one kind and one or two colours per group)
    kinds = ("daisy", "daisy", "tulip", "daisy", "clover")
    groups = [(-17.0, -11.0), (15.5, -11.5), (-7.0, -17.3), (8.6, -17.8), (-20.0, 3.0), (20.5, 2.0), (-14.5, 12.0), (15.0, 13.0)]
    for k in range(40):
        r = 14.0 + 48.0 * rng.random() ** 1.3
        a = rng.uniform(0, 2 * math.pi)
        groups.append((math.cos(a) * r * 1.1, math.sin(a) * r * 0.9 - 6.0))
    for k in range(-3, 4):                                # the front garden, inside the fence
        a = k * 0.42 + 0.1
        groups.append((hx + math.sin(a) * 6.9, hy + math.cos(a) * 6.9))
    # the front layer: low clumps just beside the play strip, where wide shots catch them at the frame edges
    front = [(s * rng.uniform(10.6, 13.0), y + rng.uniform(-1, 1)) for y in (9.5, 14.0, 18.5, 23.0, 28.0) for s in (-1, 1)]
    for gi, (gx, gy) in enumerate(groups + front):
        kind = kinds[gi % len(kinds)]
        c1, c2 = petals[gi % len(petals)], petals[(gi * 5 + 2) % len(petals)]
        if kind == "clover":
            c1 = c2 = petals[2]
        garden = _near_house(gx, gy, 8.0)
        is_front = gi >= len(groups)
        for j in range(3 if garden else rng.randint(5, 9)):
            x, y = gx + rng.gauss(0, 0.45 if garden else (0.7 if is_front else 1.25)), gy + rng.gauss(0, 0.3 if garden else 1.0)
            if _play(x, y) or _on_path(x, y, 0.2) or _near_tree(x, y, 1.0) or math.hypot(x - hx, y - hy) < 4.9:
                continue
            low = _low(x, y)
            G.dz = ground_z(x, y)
            _flower(G, rng, x, y, kind, c1 if j % 3 else c2, centre if c1 is not petals[1] else petals[2], stem_g,
                    rng.uniform(0.26, 0.34) if low else rng.uniform(0.32, 0.44),
                    (0.5 if is_front else 0.36) if low else rng.uniform(0.5, 0.8))
            if is_front and j % 2 == 0:
                tx, ty = x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5)
                if not _play(tx, ty):
                    _tuft(G, rng, tx, ty, rng.uniform(0.45, 0.6), blades)

    G.dz = 0.0
    # ---- pebbles: little families beside the path and here and there
    spots = [path_xy(t) + (s,) for t in (0.5, 0.62, 0.78, 0.9, 1.02, 1.1) for s in (-1, 1)]
    pts = [(px + s * rng.uniform(3.2, 3.8), py + rng.uniform(-0.6, 0.6)) for px, py, s in spots]
    pts += [branch_xy(t)[0:1] + (branch_xy(t)[1] + s * 2.0,) for t, s in ((0.35, 1), (0.6, -1), (0.85, 1))]
    pts += [(-13.5, -6.5), (13.8, -5.0), (-15.5, 6.5), (16.0, 7.5), (-24, -8), (26, -15), (-12, -19), (19, -28), (-30, -22),
            (-12.5, 17.0), (12.0, 21.0), (-22, 24), (26, 30)]
    for px, py in pts:
        for j in range(rng.randint(2, 4)):
            x, y = px + rng.gauss(0, 0.45), py + rng.gauss(0, 0.4)
            if _play(x, y) or _on_path(x, y, -1.0):
                continue
            r = rng.uniform(0.16, 0.38) * (0.8 if _low(x, y) else 1.0)
            G.blob((x, y, r * 0.3), (r * rng.uniform(1.0, 1.4), r, r * 0.62), pebble[(j + int(px)) % 3], 10, 6,
                   rot=_rot(0, rng.uniform(0, 3.1)))

    sways = G.build()
    lens = []
    for g, x, y, rad in groups_lens:
        if g.parts:
            sways += g.build(origin=(x, y, 0.0))
            lens.append((g.objects, x, y, rad, [1.0]))

    # ---- things that move as objects: clouds, smoke, butterflies
    clouds = []
    for k in range(26):                                   # all round, low and high, so every camera has some sky life
        a = 2 * math.pi * (k + rng.uniform(0.1, 0.9)) / 26
        r = rng.uniform(380, 520)
        x, y, z = math.cos(a) * r * 1.3, math.sin(a) * r, (150, 250, 340)[k % 3] + rng.uniform(-25, 25)
        root = _cloud(rng, cloud, "kid_cloudpuff%02d" % k, rng.uniform(0.75, 1.2))
        root.rotation_euler = (0.0, 0.0, a + math.pi / 2)           # the long side faces the meadow
        clouds.append((root, x, y, z))
    for k in range(7):                                    # big soft cloud banks low behind the far hills
        a = math.pi * (1.08 + 0.84 * (k + rng.uniform(0.2, 0.8)) / 7)
        root = _cloud(rng, cloud, "kid_cloudbank%02d" % k, rng.uniform(2.2, 3.0))
        root.rotation_euler = (0.0, 0.0, a + math.pi / 2)
        clouds.append((root, math.cos(a) * 620 * 1.3, math.sin(a) * 620, rng.uniform(95, 130)))
    puffs = []
    for k in range(8):
        Gp = Geo("kid_smoke%d" % k)
        Gp.blob((0, 0, 0), (1.0, 1.0, 0.9), smoke_m, 12, 8, shadow=False)
        Gp.blob((0.55, 0.1, 0.35), (0.62, 0.62, 0.58), smoke_m, 10, 6, shadow=False)
        Gp.build()
        puffs.append(Gp.objects[0])
    body = mat("kid_bfly_body", "#b79a8c", 0.8)
    flies = []
    for k, (wing, spot, c, amp, ph) in enumerate((
            ("#ffe58a", "#fff8d6", (-11.0, -19.0), (2.0, 1.2), 0.0), ("#c9b6ff", "#efe8ff", (8.4, -18.0), (2.0, 1.5), 2.4))):
        root, wings = _butterfly("kid_bfly%d" % k, mat("kid_bfly_w%d" % k, wing, 0.7, emit=0.12),
                                 mat("kid_bfly_s%d" % k, spot, 0.7, emit=0.12), body)
        flies.append((root, wings, c, amp, ph))

    w1 = 2 * math.pi / SWAY_T
    state = dict(off=False)

    def smoke(t):
        for k, ob in enumerate(puffs):
            u = (t / SWAY_T + k / len(puffs)) % 1.0
            s = 0.75 * math.sin(math.pi * u) ** 0.7 * (0.55 + 0.6 * u)
            ob.location = (chimney[0] + 1.6 * u * u + 0.25 * math.sin(2 * math.pi * u + k), chimney[1],
                           chimney[2] + 0.2 + 4.6 * u)
            ob.scale = (s * HOUSE_K,) * 3

    def update(t, fr=None):
        """Pose everything for story time t (seconds). t None = motion switched off: the rest pose."""
        cam = (fr or {}).get("cam") or {}
        cp, tg = cam.get("pos"), cam.get("target")
        if cp:                                            # plants never fill the lens: they shrink on the spot near it
            for objs, x, y, rad, cur in lens:
                g = _smooth(rad + 2.0, rad + 5.5, math.hypot(cp[0] - x, cp[1] - y))
                if abs(g - cur[0]) > 1e-4:
                    cur[0] = g
                    for o in objs:
                        o.scale = (g, g, g)
        if t is None:
            if not state["off"]:
                state["off"] = True
                for me, rest, _aw, _ph in sways:
                    me.vertices.foreach_set("co", rest.ravel())
                    me.update()
                for root, *_ in flies:
                    root.scale = (0, 0, 0)
                for root, x, y, z in clouds:
                    root.location, root.scale = (x, y, z), (1, 1, 1)
                smoke(0.0)
            return
        for me, rest, aw, ph in sways:
            co = rest.copy()
            co[:, 0] += aw * (0.7 * np.sin(w1 * t + ph) + 0.3 * np.sin(2 * w1 * t + 2.1 * ph + 1.0))
            co[:, 1] += aw * 0.35 * np.sin(w1 * t + ph + 1.3)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
        for k, (root, x, y, z) in enumerate(clouds):
            xx = (x + 750.0 + 2.2 * t) % 1500.0 - 750.0
            g = _smooth(0.0, 90.0, 750.0 - abs(xx))                     # grows in / out at the far ends: no pop
            root.location = (xx, y, z + 3.0 * math.sin(2 * math.pi * t / LOOP_T + k))
            root.scale = (g, g, g)
        smoke(t)
        for root, wings, (cx, cy), (ax, ay), ph in flies:
            u = 2 * math.pi * t / LOOP_T + ph
            x, y = cx + ax * math.sin(u), cy + ay * math.sin(2 * u)
            z = 1.75 + 0.45 * math.sin(3 * u + 0.7)
            vx, vy = ax * math.cos(u), 2 * ay * math.cos(2 * u)
            root.location = (x, y, z)
            root.rotation_euler = (0.25, 0.0, math.atan2(vy, vx) - math.pi / 2)
            flap = 0.15 + 0.85 * math.sin(2 * math.pi * 2.6 * t + ph)
            for hinge, side in wings:
                hinge.rotation_euler = (0.0, -side * flap, 0.0)
            g = 1.0
            for st in ((fr or {}).get("actors") or {}).values():         # never near a friend
                if st.get("vis", True):
                    g = min(g, _smooth(3.0, 5.0, math.hypot(x - st["loc"][0], y - st["loc"][1])))
            if cp:
                d = [x - cp[0], y - cp[1], z - cp[2]]
                dist = math.sqrt(sum(v * v for v in d))
                g = min(g, _smooth(7.0, 10.0, dist))                     # never big in the lens
                if tg:
                    e = [tg[i] - cp[i] for i in range(3)]
                    el = math.sqrt(sum(v * v for v in e)) or 1.0
                    cosang = sum(d[i] * e[i] for i in range(3)) / (dist * el + 1e-6)
                    g = min(g, _smooth(4.0, 7.0, math.degrees(math.acos(max(-1.0, min(1.0, cosang))))))  # nor by the subject
            root.scale = (g, g, g)

    update(None if os.environ.get("SET_MOTION", "1").lower() in ("0", "off", "false") else 0.0)
    state["off"] = False
    if hasattr(S, "SET_UPDATERS"):                        # sets.update_effects calls it every frame (t None = motion off)
        S.SET_UPDATERS.append(update)
