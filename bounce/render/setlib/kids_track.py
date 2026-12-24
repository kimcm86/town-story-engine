"""kids_track: soft pastel sports field with a running track, kids-animation style (saved set; kids_track.json).

Coordinates (studs). The origin is the middle of the START LINE; the friends run toward +y (toward the default
camera, faces visible). The track is a four-lane oval ("stadium" shape):

  race straight   x -11 .. 11, y -8 .. 72. Lanes 5.5 wide, centres x = -8.25, -2.75, 2.75, 8.25 (lolo, the widest
                  friend, is 5.4). Start line y = 0 (four pastel lane dots behind it at y = -1.6), chequered finish
                  line y = 64 (63.3 .. 64.7): a 64-stud run. Sky-blue surface with a fine crumb (pink lolo and caramel mellow would
                  sink into a brick-red one), cream lines, no text, no numbers.
  oval            the far straight is centred on x = 50; the bends turn round (25, -8) and (25, 72). Infield
                  grass x 11 .. 39 (28 wide).
  camera band     x -23.5 .. 31 along the whole straight (west verge + track + most of the infield): nothing taller
                  than 0.5 except six slim marker flags at x = +-13.3 (2.7 high; feet from 13.06 out), so cameras can track from either
                  side, low or high, and back away in front of the runners (x -11 .. 11 is clear up to y 110).
                  The side props (puddle, swing_set, sandbox) stand here: json "places" side_west_1..3, side_in_1..3.
                  The starter stands at (14.5, 1.5): her popper arm then points away from the lanes.
  passing by      things at different distances that slide past a tracking camera (json "pass_by_things"): marker flags
                  and edge grass, saplings at the band's edges, small trees, bushes and a low flag line at the
                  east end of the infield (x 32 .. 38), bushes, benches, poles, ferns and the hedge in the west.
  finish arch     a round balloon arch over the track at y = 68 (feet x = +-14.3, inner edge 13.05, about 9 high inside).
  west side       two low two-step benches (x -26.6 / -28.2; y 12 .. 26 and 38 .. 52), bunting on bead-topped
                  poles (x -29.8, y 8 .. 56: not beside the start or the finish), a round hedge (x -32).
  infield         a low three-step podium near the north bend (25, 77), round bollards on the inside of the bends.
  corners         a tub of balls and cushions by bench 1, a towel on bench 2, a watering can by the hedge.
  start           the line is 1.2 wide; four waving flags beside it (west x -13.4 .. -13.8, infield x 18.6 .. 20.8),
                  low bushes and flowers outside the south bend behind it (under 1.2 high).
  slopes          ten low grassy mounds (2.6 .. 4.4 high) outside the oval, a low hedge round both bends.
  around          clustered-crown trees, bushes, flowers and grass like kids_meadow, but none in the corridors
                  straight behind the start (south) and the finish (north): only hills there (lessons 7, 26).
  far             near mounds, middle hills with tiny trees, a ring of blue-lilac hills all round (no world edge
                  from any side or from high up), puffy clouds.
  motion          grass, flowers, trees, balloons and flags sway, clouds drift, two butterflies (they shrink away
                  near a friend, the camera or the shot's subject). A pure function of the story time (bake "abs0"
                  + frame time): separate Blender runs match. Off: SET_MOTION=0 or "set_motion": false.
"""
import math
import os

import bpy
import numpy as np

import sets as S
from sets import mat

SWAY_T = 6.0            # seconds: one sway loop
LOOP_T = 18.0           # butterflies and cloud bobbing come back

# ---- helpers shared with kids_meadow (copied 2026-12-22 from its upgraded version, same shapes and level of
# detail; Geo.raw also takes a negative sway height = things that hang, like flags) ----
_SPH = {}
_DAISY = None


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
            w = np.clip((verts[:, 2] - z0) / (h if abs(h) > 1e-3 else 1e-3), 0.0, 1.4) ** 1.5 * amp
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

    def build(self):
        """-> the meshes that sway: [(mesh, rest N x 3, weight N, phase N)]. All objects: self.objects."""
        sways = []
        for (_mn, shadow, swaying), p in self.parts.items():
            v = np.vstack(p["v"])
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
            if not shadow:
                ob.visible_shadow = False
            self.objects.append(ob)
            if swaying:
                sways.append((me, v.copy(), np.concatenate(p["aw"]), np.concatenate(p["ph"])))
        return sways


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


def _tree(G, rng, x, y, s, tones, trunk, extra=None, extra_mat=None, detail=1.0, sway=True):
    """A lollipop tree with a clustered crown. tones = [base, light, dark]."""
    h = 5.5 * s
    top = h + 2.4 * s
    sw = (0.0, top + 2.6 * s, 0.26 * s, 0.13 * x + 0.09 * y) if sway else None
    lean = rng.uniform(-0.25, 0.25) * s
    G.tube([(x, y, -0.1), (x + lean * 0.3, y, h * 0.35), (x + lean * 0.8, y, h * 0.75), (x + lean, y, h + 0.9 * s)],
           [0.78 * s, 0.56 * s, 0.48 * s, 0.42 * s], trunk, segs=10 if detail >= 1 else 6, sway=sw, cap=None)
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
            G.blob((x + math.cos(a) * math.cos(el) * 1.55 * s, y + math.sin(a) * math.cos(el) * 1.38 * s,
                    0.45 * s + math.sin(el) * 1.15 * s), (0.2 * s, 0.2 * s, 0.17 * s), extra_mat, 8, 5)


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


def _smooth(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ the track's shape

HALF = 11.0             # half the track width (4 lanes x 5.5)
R = 25.0                # the bends' middle radius; the far straight is centred on x = 2R
Y0, Y1 = -8.0, 72.0     # the straights
START_Y, FINISH_Y, ARCH_Y = 0.0, 64.0, 68.0
ARCH_HX = 14.3          # the arch's feet: pot radius 1.25, so its inner edge is 13.05 (rule: 13.0 or more; it was 13.2 -> 11.95)
LANES = (-8.25, -2.75, 2.75, 8.25)
CX, CY = R, (Y0 + Y1) / 2          # the middle of the oval
LOW = (-23.5, 31.0)     # camera band (x) along the race straight
START_FLAGS = [(-13.4, 0.0), (-13.8, -5.0), (20.8, -2.0), (18.6, -7.6)]     # waving flags beside the start line
MARKERS = [(-13.3, 24.0), (-13.3, 40.0), (-13.3, 52.0), (13.3, 20.0), (13.3, 32.0), (13.3, 48.0)]   # slim marker flags
SPINE = [(34.5, 8.0, 0.62), (37.3, 19.0, 0.5), (33.8, 29.0, 0.55), (37.5, 41.0, 0.66), (34.0, 53.0, 0.52), (37.0, 63.0, 0.6)]  # small infield trees
WEST_SMALL = [(-36.5, 3.0, 0.6), (-37.5, 29.0, 0.7), (-36.0, 61.0, 0.62), (-38.0, 80.0, 0.7)]
IN_POLES_Y = (22.0, 34.0, 46.0)
SAPLINGS = [(-24.2, 13.0), (-24.4, 61.0), (32.0, 23.5), (32.4, 39.5), (31.8, 57.0), (-24.3, 84.0), (32.2, 3.0)]
BENCHES = ((12.0, 26.0), (38.0, 52.0))
POLES_Y = (8.0, 20.0, 32.0, 44.0, 56.0)
PLACES = [(-16.5, 20.0), (-18.0, 36.0), (-17.0, 52.0), (17.5, 20.0), (19.0, 36.0), (18.0, 52.0)]
PODIUM = (25.0, 77.0)


def track_d(x, y):
    """Signed distance from the oval's centre line: negative = toward the infield, positive = outside."""
    if Y0 <= y <= Y1:
        return abs(x - R) - R
    return math.hypot(x - R, y - (Y0 if y < Y0 else Y1)) - R


def ground_kind(x, y):
    """sets.ground_kind: the rubber track (feet kick up nothing there, no air seeds drawn over it) or grass."""
    return "track" if abs(track_d(x, y)) <= HALF + 0.6 else "grass"


def _centre(n_arc=44):
    """The centre line of the bends and the far straight, from the north end of the race straight round to its
    south end: [(x, y, nx, ny)] with (nx, ny) = the outward normal."""
    pts = []
    for k in range(n_arc + 1):
        a = math.pi - math.pi * k / n_arc
        pts.append((R + R * math.cos(a), Y1 + R * math.sin(a), math.cos(a), math.sin(a)))
    for k in range(1, 10):
        pts.append((2 * R, Y1 + (Y0 - Y1) * k / 10, 1.0, 0.0))
    for k in range(n_arc + 1):
        a = -math.pi * k / n_arc
        pts.append((R + R * math.cos(a), Y0 + R * math.sin(a), math.cos(a), math.sin(a)))
    return pts


def _bands():
    """Cross-section of the track: [(d0, d1, kind)] from the infield side to the outside."""
    e = [-HALF - 0.45, -HALF - 0.15]
    for k in range(5):
        c = -HALF + 5.5 * k
        e += [c + 0.15, (c + 5.5 - 0.15) if k < 4 else HALF + 0.45]
    out = []
    for i in range(len(e) - 1):
        out.append((e[i], e[i + 1], "line" if i % 2 == 1 else "run"))
    return out


def _track(G, run, line, check, edge):
    Z, SK = 0.06, 0.3
    bands = _bands()
    # ---- bends + far straight: ribbons along the centre line
    pts = _centre()
    for d0, d1, kind in bands:
        v, q = [], []
        for x, y, nx, ny in pts:
            v += [(x + nx * d0, y + ny * d0, Z), (x + nx * d1, y + ny * d1, Z)]
        for i in range(len(pts) - 1):
            q.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        G.raw(v, q, None, line if kind == "line" else run, shadow=False)
    for d, s in ((bands[0][0], -1), (bands[-1][1], 1)):                 # soft sloping edge down to the grass
        v, q = [], []
        for x, y, nx, ny in pts:
            v += [(x + nx * d, y + ny * d, Z), (x + nx * (d + s * SK), y + ny * (d + s * SK), 0.0)]
        for i in range(len(pts) - 1):
            q.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        G.raw(v, q, None, edge, shadow=False)
    # ---- race straight: a grid, so the start line and the chequered finish are part of the surface (no layers)
    xs = {-b[0] for b in bands} | {-b[1] for b in bands} | {-HALF + 0.6875 * k for k in range(33)}
    xs = sorted(xs)
    ys = sorted({Y0, START_Y - 0.6, START_Y + 0.6, FINISH_Y - 0.7, FINISH_Y, FINISH_Y + 0.7, Y1}
                | {float(y) for y in range(-4, 72, 8)})
    cells = {}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            xc, yc = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            d = -xc
            m = run
            for d0, d1, kind in bands:
                if d0 < d < d1 and kind == "line":
                    m = line
            if abs(xc) < HALF + 0.15:
                if abs(yc - START_Y) < 0.6:
                    m = line
                elif abs(yc - FINISH_Y) < 0.7:
                    kx = int((xc + HALF) / 0.6875)
                    m = check if (kx + (yc > FINISH_Y)) % 2 else line
            cells.setdefault(m.name, (m, []))[1].append((xs[i], ys[j], xs[i + 1], ys[j + 1]))
    for m, cs in cells.values():
        v, q = [], []
        for k, (x0, y0, x1, y1) in enumerate(cs):
            v += [(x0, y0, Z), (x1, y0, Z), (x1, y1, Z), (x0, y1, Z)]
            q.append((4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3))
        G.raw(v, q, None, m, shadow=False)
    for s in (-1, 1):
        x0 = s * (HALF + 0.45)
        G.raw([(x0, Y0, Z), (x0 + s * SK, Y0, 0.0), (x0 + s * SK, Y1, 0.0), (x0, Y1, Z)], [(0, 1, 2, 3)], None, edge,
              shadow=False)


def _lawn(G, m):
    """The infield: a lighter, mown oval of grass (reads as an oval from high up)."""
    pts = _centre(36)
    d = -HALF - 2.0
    ring = [(x + nx * d, y + ny * d) for x, y, nx, ny in pts]
    ring += [(HALF + 2.0, Y0 + (Y1 - Y0) * k / 10) for k in range(1, 10)]
    v = [(CX, CY, 0.035)] + [(x, y, 0.035) for x, y in ring]
    n = len(ring)
    G.raw(v, None, [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)], m, shadow=False)


def _rbox(G, c, half, r, material, segs=12, rings=8, shadow=True, sway=None):
    """A box with round edges and corners."""
    v, q, t = _sphere(segs, rings)
    inner = np.maximum(np.array(half, np.float32) - r, 0.0)
    p = np.sign(v) * inner + v * r
    G.raw(p + np.array(c, np.float32), q, t, material, shadow, sway)


def _bench(G, y0, y1, M):
    yc, hl = (y0 + y1) / 2, (y1 - y0) / 2
    for x, top, m in ((-26.6, 1.45, M["seat"]), (-28.2, 2.35, M["seat2"])):
        _rbox(G, (x, yc, top - 0.14), (0.62, hl, 0.14), 0.13, m, 12, 8)
        for k in range(4):
            y = y0 + 0.9 + (y1 - y0 - 1.8) * k / 3
            _rbox(G, (x, y, (top - 0.28) / 2), (0.2, 0.2, (top - 0.28) / 2 + 0.02), 0.16, M["leg"], 8, 6)
    for k, (dy, m) in enumerate(((-4.2, M["c1"]), (-3.0, M["c2"]), (3.8, M["c3"]))):     # round cushions left on the bench
        G.blob((-26.6, yc + dy, 1.62), (0.5, 0.5, 0.2), m, 12, 7)


def _drape(G, path, y0, y1, th, material, round_y=0.12):
    """A cloth lying over something: path = [(x, z), ...] is its middle line across, it runs from y0 to y1 and is
    th thick, with soft long edges."""
    path = np.asarray(path, np.float32)
    tan = np.gradient(path, axis=0)
    tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
    nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)
    ys = [(y0, 0.0), (y0 + round_y, 1.0), (y1 - round_y, 1.0), (y1, 0.0)]
    v, q = [], []
    for (px, pz), (nx, nz) in zip(path, nrm):
        for sgn in (1.0, -1.0):
            order = ys if sgn > 0 else ys[::-1]
            for y, full in order:
                h = th / 2 * (0.25 + 0.75 * full) * sgn
                v.append((px + nx * h, y, pz + nz * h))
    m = 2 * len(ys)
    for i in range(len(path) - 1):
        for j in range(m):
            q.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    last = (len(path) - 1) * m
    tris = [(0, j + 1, j) for j in range(1, m - 1)] + [(last, last + j, last + j + 1) for j in range(1, m - 1)]
    G.raw(v, q, tris, material)


def _ball(G, c, r, m, band):
    """A play ball with a stripe round its middle (a plain ball reads as a scoop of ice cream)."""
    G.blob(c, (r, r, r), m, 14, 9)
    R = _rot(0.5 + c[0] % 1.0, c[1] % 3.0)
    th = np.linspace(0, 2 * np.pi, 21)
    v = [(math.cos(t) * math.cos(e) * r * 1.02, math.sin(t) * math.cos(e) * r * 1.02, math.sin(e) * r * 1.02)
         for t in th for e in (-0.24, 0.0, 0.24)]                      # a band of the ball's own skin, a hair bigger
    q = [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(20) for j in range(2)]
    G.raw(np.array(v, np.float32) @ R.T + np.array(c, np.float32), q, None, band, shadow=False)


def _corner_details(G, M, pastel):
    """Small lived-in things in the corners (never in the lanes or the camera band): a basket of balls by the
    first bench, a towel left over the second, a watering can by the hedge flowers.
    Basket: wide and low (wider than it is high), a rolled rim, a handle each side, striped balls heaped in it.
    Towel: a thin cloth that follows the seat (flat on top, hanging down the front and the back), a stripe near
    each end, clear of the cushions."""
    bx, by = -26.3, 28.6
    G.tube([(bx, by, 0.0), (bx, by, 0.72)], [1.0, 1.22], M["c1"], segs=18, cap=0.05)           # wide low basket
    ring = [(bx + 1.24 * math.cos(t), by + 1.24 * math.sin(t), 0.74) for t in np.linspace(0, 2 * np.pi, 25)]
    G.tube(ring, 0.1, M["seat"], segs=6, cap=None)                                             # rolled rim
    G.blob((bx, by, 0.6), (1.12, 1.12, 0.12), M["seat2"], 16, 5, shadow=False)                 # the inside
    for s in (-1, 1):                                                                          # a handle each side
        G.tube([(bx + 0.42 * math.cos(t), by + s * 1.33, 0.72 - 0.3 * math.sin(t)) for t in np.linspace(0, math.pi, 9)],
               0.065, M["seat"], segs=5)
    for k, (dx, dy, dz) in enumerate(((-0.5, -0.3, 0.86), (0.45, -0.35, 0.84), (0.05, 0.45, 0.88), (0.0, -0.05, 1.3))):
        _ball(G, (bx + dx, by + dy, dz), 0.44, pastel[(3, 5, 2, 4)[k]], M["pole"])
    _ball(G, (bx + 2.1, by + 0.9, 0.44), 0.44, pastel[1], M["pole"])                            # one rolled out
    ty = 46.2                                                                                  # towel over bench 2
    xs0, xs1, top = -25.98, -27.22, 1.45
    path = [(xs0 + 0.05, 0.72), (xs0 + 0.05, top - 0.12), (xs0 - 0.08, top + 0.03), (-26.6, top + 0.035),
            (xs1 + 0.08, top + 0.03), (xs1 - 0.05, top - 0.12), (xs1 - 0.05, 1.08)]
    path = [path[0]] + [tuple(p) for p in np.array(path[1:-1])] + [path[-1]]
    _drape(G, path, ty - 0.75, ty + 0.75, 0.07, pastel[3])
    for yy in (ty - 0.5, ty + 0.5):                                                            # a stripe near each end
        _drape(G, [(x + (0.012 if i < 2 else -0.012 if i > 4 else 0.0), z + (0.012 if 1 < i < 5 else 0.0)) for i, (x, z) in enumerate(path)],
               yy - 0.09, yy + 0.09, 0.075, M["pole"], round_y=0.03)
    wx, wy = -29.6, 62.6                                                                       # watering can
    G.tube([(wx, wy, 0.0), (wx, wy, 0.85)], [0.46, 0.4], pastel[2], segs=12, cap=0.25)
    G.tube([(wx + 0.38, wy, 0.3), (wx + 0.95, wy, 0.95)], [0.11, 0.08], pastel[2], segs=6)
    G.blob((wx + 1.0, wy, 1.0), (0.17, 0.17, 0.12), M["seat"], 8, 5)
    G.tube([(wx - 0.35, wy, 0.75), (wx - 0.75, wy, 0.55), (wx - 0.4, wy, 0.2)], 0.07, pastel[2], segs=6)


def _cloth_flag(G, x, y, z_top, L, H, d, m, sway, ph=0.0, nu=12, nv=6):
    """A cloth flag: one whole edge on the pole at (x, y), z_top down to z_top - H; it reaches L out along d =
    (dx, dy), ripples like cloth in a light wind, droops a little, and its two free corners are round."""
    px, py = -d[1], d[0]
    v, q = [], []
    for i in range(nu + 1):
        u = i / nu
        e = max(0.0, (u - 0.72) / 0.28)
        half = H / 2 * (1.0 - 0.55 * e ** 2.2)                       # round free corners
        rip = 0.11 * L * u * math.sin(2 * math.pi * 1.15 * u + ph)
        for j in range(nv + 1):
            w = 2.0 * j / nv - 1.0
            z = z_top - H / 2 - w * half - 0.16 * L * u * u + 0.05 * H * math.sin(2 * math.pi * u + ph) * w
            v.append((x + d[0] * L * u + px * rip, y + d[1] * L * u + py * rip, z))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            q.append((a, a + nv + 1, a + nv + 2, a + 1))
    G.raw(v, q, None, m, shadow=False, sway=sway)


def _bunting(G, x, M, flags, rng, ys=POLES_Y, top=7.0):
    """Bead-topped poles, a sagging rope and half-moon flags (nothing pointed). Flags hang, so they sway from the rope."""
    tops = []
    for y in ys:
        G.tube([(x, y, -0.1), (x, y, top)], [0.2, 0.15], M["pole"], segs=8, cap=None)
        G.blob((x, y, top + 0.1), (0.32, 0.32, 0.32), M["bead"], 10, 7)
        G.blob((x, y, 0.0), (0.5, 0.5, 0.22), M["pole"], 10, 6)
        tops.append((x, y, top - 0.25))
    th = np.linspace(0, math.pi, 9)
    k = 0
    for (ax, ay, az), (bx, by, bz) in zip(tops, tops[1:]):
        rope = []
        for i in range(13):
            u = i / 12
            rope.append((ax, ay + (by - ay) * u, az - 1.0 * 4 * u * (1 - u)))
        G.tube(rope, 0.05, M["pole"], segs=4, shadow=False, cap=None)
        for i in range(1, 9):
            u = i / 9
            y, z = ay + (by - ay) * u, az - 1.0 * 4 * u * (1 - u) - 0.04
            r = 0.56
            v = [(x, y, z)] + [(x + 0.02 * math.sin(3 * t), y - r * math.cos(t), z - r * 1.15 * math.sin(t)) for t in th]
            G.raw(v, None, [(0, 1 + j, 2 + j) for j in range(8)], flags[k % len(flags)], shadow=False,
                  sway=(z, -r * 1.15, 0.16, 0.5 * y + rng.uniform(-0.4, 0.4)))
            k += 1


def _marker(G, x, y, M, m, rng):
    """A slim marker flag beside the track: things like this sweep past a tracking camera. 2.6 high, a small
    cloth flag (one edge on the pole, round free corners)."""
    sw = (0.3, 2.4, 0.07, 0.4 * y)
    G.tube([(x, y, -0.05), (x, y, 2.5)], [0.085, 0.07], M["pole"], segs=6, sway=sw, cap=0.8)
    G.blob((x, y, 0.0), (0.24, 0.24, 0.12), M["pole"], 8, 5)
    _cloth_flag(G, x, y + 0.06, 2.46, 0.78, 0.62, (0.0, 1.0), m, sw, ph=0.3 * y)
    G.blob((x, y, 2.6), (0.13, 0.13, 0.13), M["bead"], 8, 6, sway=sw)


def _start_flag(G, x, y, M, m, m2, rng, h=4.3):
    """A taller flag beside the start line (both sides): a pole on a round foot with one cloth flag (one edge on
    the pole, round free corners, a stripe in a second colour) that waves clearly, so the opening shot is alive.
    Outside the lanes and the starter's place; nothing over a head."""
    sw = (0.4, h, 0.2, 0.9 * x + 0.4 * y)
    G.tube([(x, y, -0.05), (x, y, h)], [0.11, 0.085], M["pole"], segs=8, sway=sw, cap=0.8)
    G.blob((x, y, 0.0), (0.34, 0.34, 0.16), M["pole"], 10, 5)
    side = 1.0 if x > 0 else -1.0
    _cloth_flag(G, x + side * 0.08, y, h - 0.08, 1.25, 1.2, (side, 0.0), m, sw, ph=0.7 * x)
    _cloth_flag(G, x + side * 0.08, y - 0.012, h - 0.08 - 0.42, 1.24, 0.36, (side, 0.0), m2, sw, ph=0.7 * x)   # the stripe
    _cloth_flag(G, x + side * 0.08, y + 0.012, h - 0.08 - 0.42, 1.24, 0.36, (side, 0.0), m2, sw, ph=0.7 * x)
    G.blob((x, y, h + 0.1), (0.17, 0.17, 0.17), M["bead"], 8, 6, sway=sw)


def _arch(G, balloons, pot, rng):
    """The finish arch: a chain of pastel balloons over the track, in two soft pots. It sways a little."""
    n = 31
    hx, hz = ARCH_HX, 10.6
    for k in range(n):
        a = math.pi * k / (n - 1)
        x, z = -hx * math.cos(a), 0.9 + hz * max(0.0, math.sin(a)) ** 0.85
        r = 0.9 + 0.08 * math.sin(k * 2.3)                               # neighbours touch and press a little, no more
        sw = (0.0, 12.0, 0.14, 0.2 * x)
        by_ = ARCH_Y + 0.25 * math.sin(k * 1.9)
        # the balloons cast no shadow: it lay on the friends' faces at the finish line
        G.blob((x, by_, z), (r, r, r * 1.08), balloons[k % len(balloons)], 14, 9, shadow=False, sway=sw)
        ix, iz = math.cos(a), -max(0.25, math.sin(a))                    # the tied end points into the arch
        il = math.hypot(ix, iz)
        G.blob((x + ix / il * r * 1.0, by_, z + iz / il * r * 1.05), (0.17, 0.17, 0.17), balloons[k % len(balloons)], 8, 5,
               shadow=False, sway=sw)
        if k % 2 == 0:                                                   # a smaller one tucked in front
            a2 = a + 0.05
            G.blob((-hx * math.cos(a2) * 0.985, ARCH_Y - 0.85, 0.9 + hz * max(0.0, math.sin(a2)) ** 0.85 - 0.1), (0.6, 0.6, 0.64),
                   balloons[(k + 2) % len(balloons)], 10, 7, shadow=False, sway=sw)
    for s in (-1, 1):
        G.tube([(s * hx, ARCH_Y, -0.1), (s * hx, ARCH_Y, 0.75)], [1.25, 1.05], pot, segs=14, cap=0.3)


def _podium(G, M):
    x, y = PODIUM
    for dx, h, m in ((0.0, 1.15, M["c2"]), (-2.3, 0.8, M["c1"]), (2.3, 0.5, M["c3"])):
        _rbox(G, (x + dx, y, h / 2), (1.12, 1.1, h / 2 + 0.03), 0.22, m, 12, 8)
        G.blob((x + dx, y - 1.115, h * 0.55), (0.3, 0.035, 0.3), M["seat"], 12, 4, shadow=False)   # a flat round badge, no number


# ------------------------------------------------------------------ where things may stand

def _in_band(x, y, pad=0.0):
    """The camera band beside and on the race straight."""
    return LOW[0] - pad < x < LOW[1] + pad and Y0 - 30 < y < Y1 + 30


def _on_track(x, y, pad=0.0):
    return abs(track_d(x, y)) < HALF + 0.8 + pad


def _corridor(x, y):
    """Straight behind the start (south) and behind the finish (north): no trees, only hills (lessons 7, 26)."""
    return (y < -30 and abs(x) < 30 + 0.12 * (-30 - y)) or (y > 90 and abs(x) < 26 + 0.1 * (y - 90))


def _near_thing(x, y, pad=0.0):
    if any(math.hypot(x - px, y - py) < 7.0 + pad for px, py in PLACES):
        return True
    if -34.0 - pad < x < -24.4 + pad and 4.0 - pad < y < 64.5 + pad:       # benches, poles, hedge
        return True
    if any(math.hypot(x - px, y - py) < 1.0 + pad for px, py in MARKERS + SAPLINGS + START_FLAGS):
        return True
    if any(math.hypot(x - px, y - py) < 2.2 * s_ + pad for px, py, s_ in SPINE + WEST_SMALL):
        return True
    if math.hypot(x - PODIUM[0], y - PODIUM[1]) < 4.6 + pad:
        return True
    if abs(y - ARCH_Y) < 2.5 + pad and abs(abs(x) - ARCH_HX) < 2.2 + pad:
        return True
    # the start and the finish, beside the lanes: bare short grass (the starter stands here, low cameras sit here)
    return LOW[0] < x < LOW[1] and (abs(y - START_Y) < 11.0 or abs(y - FINISH_Y) < 8.0)


# ------------------------------------------------------------------ build

def build(rng, lk):
    scene = bpy.context.scene
    _plain_sky(scene)
    S.plane("trk_ground", -900, -900, 900, 900, 0.0, _ground_mat())
    run = S._noise_mat("trk_run", "#9fbff3", "#92b4ee", scale=3.0, rough=0.9, speck="#aecaf6", speck_scale=120.0, bump=0.0, detail=2)   # soft rubber crumb
    line = mat("trk_line", "#fff8ee", 0.85)
    check = mat("trk_check", "#a58be0", 0.85)
    edge = mat("trk_edge", "#8fb0e6", 0.9)
    lawn = S._noise_mat("trk_lawn", "#a3e08f", "#96da88", scale=1.2, rough=0.9, bump=0.0, detail=2)
    leaf = [_tones("trk_leaf_mint", "#8fdcb4", "#b3ecc9", "#74c9a3"), _tones("trk_leaf_peach", "#ffc6a8", "#ffdcc4", "#f5ac90"),
            _tones("trk_leaf_lilac", "#cdb8f2", "#e0d2fa", "#b7a0e6"), _tones("trk_leaf_green", "#7fcf8a", "#a5e19d", "#68bd7f")]
    trunk = mat("trk_trunk", "#c8946a", 0.8)
    blades = [mat("trk_blade_a", "#6fc777", 0.9), mat("trk_blade_b", "#9ade84", 0.9), mat("trk_blade_c", "#84d38b", 0.9)]
    stem_g = mat("trk_fl_stem", "#79c97b", 0.85)
    petals = [mat("trk_fl_pink", "#ff9fc4", 0.6), mat("trk_fl_yellow", "#ffe066", 0.6), mat("trk_fl_white", "#ffffff", 0.6),
              mat("trk_fl_blue", "#9ccfff", 0.6), mat("trk_fl_lilac", "#d3b4f5", 0.6), mat("trk_fl_coral", "#ffab91", 0.6)]
    centre = mat("trk_fl_centre", "#ffb347", 0.6)
    pebble = [mat("trk_pebble_a", "#e6dfd6", 0.8), mat("trk_pebble_b", "#d3cde6", 0.8), mat("trk_pebble_c", "#ecd6c3", 0.8)]
    apple, berry = [mat("trk_apple", "#ff8f8a", 0.5), mat("trk_apple_b", "#ffb56b", 0.5)], mat("trk_berry", "#f58bb0", 0.5)
    bloss = [mat("trk_blossom", "#fff3f8", 0.6), mat("trk_blossom_b", "#ffc9de", 0.6)]
    hill_near = [mat("trk_hill_n1", "#93d893", 0.95), mat("trk_hill_n2", "#a6df98", 0.95)]
    hill_mid = [mat("trk_hill_a", "#9fdc9c", 0.95), mat("trk_hill_b", "#b5e6a4", 0.95), mat("trk_hill_c", "#8fd3a9", 0.95)]
    hill_far = [mat("trk_hill_f1", "#a8d8c4", 0.95), mat("trk_hill_f2", "#b4cfe6", 0.95), mat("trk_hill_f3", "#c3c6ee", 0.95)]
    cloud = [mat("trk_cloud", "#fbfaff", 1.0, emit=0.3), mat("trk_cloud_lt", "#ffffff", 1.0, emit=0.36),
             mat("trk_cloud_dk", "#e9ecfb", 1.0, emit=0.32)]
    for m_ in cloud:
        m_["no_haze"] = True
    pastel = [mat("trk_butter", "#ffe08a", 0.55), mat("trk_coral", "#ffab91", 0.55), mat("trk_mint", "#9fe0c0", 0.55),
              mat("trk_sky", "#9ccfff", 0.55), mat("trk_lilac", "#cdb8f2", 0.55), mat("trk_pink", "#ffb3cf", 0.55)]
    M = dict(seat=S._noise_mat("trk_seat", "#fff3df", "#f1dcbf", scale=7.0, rough=0.75, bump=0.0, detail=1),      # pale wood
             seat2=S._noise_mat("trk_seat2", "#ffe9c9", "#efd3ae", scale=7.0, rough=0.75, bump=0.0, detail=1), leg=mat("trk_leg", "#ffb9a3", 0.7),
             pole=mat("trk_pole", "#fff6e8", 0.7), bead=pastel[1], c1=pastel[0], c2=pastel[1], c3=pastel[2])
    for m_ in (run, line, check, edge, lawn):             # the oval stays clear in the high shot of the whole field
        m_["no_haze"] = True
    G = Geo("kids_track")
    _track(G, run, line, check, edge)
    _lawn(G, lawn)

    # ---- start: a soft pastel dot in every lane, just behind the line (no numbers)
    for k, x in enumerate(LANES):
        G.blob((x, START_Y - 1.7, 0.06), (1.25, 1.0, 0.035), pastel[(0, 5, 2, 4)[k]], 20, 4, shadow=False)
    # ---- finish arch, benches, bunting, podium, bollards on the inside of the bends
    _arch(G, pastel, M["seat"], rng)
    for y0, y1 in BENCHES:
        _bench(G, y0, y1, M)
    _bunting(G, -29.8, M, pastel, rng)
    _podium(G, M)
    _corner_details(G, M, pastel)
    for k, (x, y) in enumerate(MARKERS):
        _marker(G, x, y, M, pastel[(1, 0, 4, 2, 5, 3)[k]], rng)
    _bunting(G, 36.0, M, pastel[::-1], rng, ys=IN_POLES_Y, top=4.6)       # a low line of flags in the infield
    for k, (x, y) in enumerate(START_FLAGS):              # waving flags on both sides of the start line
        _start_flag(G, x, y, M, pastel[(0, 3, 1, 4)[k]], pastel[(2, 5, 4, 0)[k]], rng, 4.3 if k % 2 == 0 else 3.6)
    # ---- small trees and bushes at different distances beside the straight (a side camera sees them slide past)
    for k, (x, y, s_) in enumerate(SPINE):
        if k in (1, 4):                                   # two spreading trees among the round ones
            _fork_tree(G, rng, x, y, s_ * 1.05, leaf[(k + 1) % 4], trunk, apple if k == 1 else None)
            continue
        _tree(G, rng, x, y, s_, leaf[(k + 1) % 4], trunk, "blossom" if k % 3 == 0 else ("fruit" if k % 3 == 1 else None),
              bloss if k % 3 == 0 else apple)
    for k, (x, y) in enumerate(SAPLINGS):                 # slim young trees at the band's edges: they sweep past
        _sapling(G, rng, x, y, 0.8 + 0.08 * (k % 3), leaf[(k * 3 + 1) % 4], trunk)
    ferns = [mat("trk_fern_a", "#63bf7d", 0.85), mat("trk_fern_b", "#7fd08c", 0.85)]
    for k, y in enumerate((1.0, 5.5, 29.5, 35.5, 58.5, 67.0, 74.0, 83.0, -6.0)):
        _fern(G, rng, -30.2 + 0.5 * (k % 2), y, 0.75 + 0.1 * (k % 3), ferns)
    for k, (x, y, s_) in enumerate(WEST_SMALL):
        _tree(G, rng, x, y, s_, leaf[(k + 2) % 4], trunk, "fruit" if k % 2 else None, apple)
    for k, (x, y, s_) in enumerate(((33.0, 14.0, 0.8), (37.6, 26.0, 0.9), (36.0, 58.0, 0.9), (33.2, 46.5, 0.7), (37.8, 50.0, 0.8),
                                    (-24.9, 31.0, 0.7), (-25.2, 33.6, 0.55), (-24.8, 57.5, 0.7), (-25.0, 6.5, 0.6),
                                    (-24.6, 66.0, 0.8), (-25.5, 76.0, 1.0), (-24.8, -9.0, 0.8))):
        _bush(G, rng, x, y, s_, leaf[k % 4], berry if k % 3 == 0 else (bloss[1] if k % 3 == 1 else None))
    for k, (x, y, nx, ny) in enumerate(_centre(16)):
        if Y0 <= y <= Y1:
            continue
        d = -HALF - 1.5
        G.blob((x + nx * d, y + ny * d, 0.12), (0.42, 0.42, 0.42), pastel[k % 5], 10, 6)

    # ---- hedges: a round green wall behind the benches, and one beyond the far straight
    for hx, ya, yb in ((-32.0, -14.0, 96.0), (2 * R + HALF + 6.5, -6.0, 70.0)):
        y = ya
        k = 0
        while y < yb:
            s = rng.uniform(1.25, 1.55)
            _bush(G, rng, hx + rng.uniform(-0.3, 0.3), y, s, leaf[3 if k % 3 else 0], bloss[k % 2] if k % 4 == 1 else
                  (berry if k % 7 == 3 else None))
            y += 2.5 * s
            k += 1

    # ---- a low round hedge follows the outside of both bends (middle layer; open straight behind start and finish)
    for k, (x, y, nx, ny) in enumerate(_centre(22)):
        if Y0 <= y <= Y1:
            continue
        d = HALF + 4.6 + 0.5 * math.sin(k * 1.7)
        bx, by = x + nx * d, y + ny * d
        if abs(bx) < 14.0 or bx < LOW[0] + 1.0 or _near_thing(bx, by, 1.5):
            continue
        _bush(G, rng, bx, by, 0.72 + 0.12 * (k % 3), leaf[(3, 0, 3, 2)[k % 4]], bloss[k % 2] if k % 3 == 0 else None)
        if k % 2 == 0:
            for j in range(4):
                fx, fy = bx - nx * 2.2 + rng.gauss(0, 0.8), by - ny * 2.2 + rng.gauss(0, 0.8)
                if _near_thing(fx, fy, 1.0) or _on_track(fx, fy, 0.4):
                    continue
                _flower(G, rng, fx, fy, "daisy" if k % 4 else "tulip", petals[(k + j) % 6], centre, stem_g, 0.34, 0.5)

    # ---- behind the start, outside the south bend: low bushes and flowers (under 1.2: nothing behind a head)
    for k, (x, y, nx, ny) in enumerate(_centre(40)):
        if y >= Y0:
            continue
        d = HALF + 3.6 + 1.6 * (k % 3) + 0.6 * math.sin(k * 2.3)
        bx, by = x + nx * d, y + ny * d
        if abs(bx) >= 14.0:
            continue
        _bush(G, rng, bx, by, 0.5 + 0.08 * (k % 3), leaf[(0, 3, 2, 3)[k % 4]], (bloss[k % 2], berry, None)[k % 3])
        for j in range(5):
            fx, fy = bx - nx * (1.6 + 0.5 * j) + rng.gauss(0, 0.9), by - ny * (1.6 + 0.5 * j) + rng.gauss(0, 0.9)
            if _on_track(fx, fy, 0.5):
                continue
            _flower(G, rng, fx, fy, ("daisy", "tulip", "daisy")[(k + j) % 3], petals[(k + 2 * j) % 6], centre, stem_g,
                    0.4, 0.75)

    # ---- trees all round the oval (none in the corridors behind the start and the finish)
    spots = []
    for k in range(150):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(1.0, 1.9)
        x, y = CX + math.cos(a) * 62 * rr, CY + math.sin(a) * 92 * rr ** 0.8
        if track_d(x, y) < HALF + 10 or _corridor(x, y) or (LOW[0] - 12 < x < 2 * R + HALF + 9 and Y0 - 36 < y < Y1 + 36):
            continue
        if any(math.hypot(x - px, y - py) < 9.0 for px, py in spots):
            continue
        spots.append((x, y))
    for k, (x, y) in enumerate(spots):
        near = track_d(x, y) < 42
        kind = k % 4
        extra, em = None, None
        if near and kind in (0, 3) and k % 3 == 0:
            extra, em = "fruit", apple
        elif near and kind == 2:
            extra, em = "blossom", bloss
        _tree(G, rng, x, y, rng.uniform(0.9, 1.3), leaf[kind], trunk, extra, em, detail=1.0 if near else 0.5,
              sway=track_d(x, y) < 60)

    # ---- bushes between and in front of the trees
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.85, 1.6)
        x, y = CX + math.cos(a) * 58 * rr, CY + math.sin(a) * 86 * rr ** 0.8
        s = rng.uniform(1.0, 2.1)
        if track_d(x, y) < HALF + 7 or _in_band(x, y, 6.0) or any(math.hypot(x - px, y - py) < 3.0 + s for px, py in spots):
            continue
        if _corridor(x, y):
            s = min(s, 1.1)
            if abs(x) < 16:
                continue
        _bush(G, rng, x, y, s, leaf[(k + 1) % 4], berry if k % 4 == 0 else (bloss[0] if k % 4 == 2 else None))

    # ---- hills: near mounds, the middle range with tiny trees, far blue hills all the way round
    def hill(x, y, z, rx, ry, rz, m, segs=32, rings=12):
        G.blob((x, y, z), (rx, ry, rz), m, segs, rings, shadow=False)

    for k in range(14):
        a = 2 * math.pi * (k + rng.uniform(0.2, 0.8)) / 14
        hill(CX + math.cos(a) * 150, CY + math.sin(a) * 165, -9, rng.uniform(36, 50), rng.uniform(26, 36),
             rng.uniform(16, 22), hill_near[k % 2])
    for x, y, rx, ry, rz in ((-58.0, 10.0, 22.0, 34.0, 3.2), (-62.0, 70.0, 24.0, 30.0, 4.0), (88.0, 20.0, 22.0, 36.0, 3.6),
                             (92.0, 82.0, 26.0, 28.0, 4.4), (-4.0, -66.0, 34.0, 20.0, 3.4), (52.0, -70.0, 30.0, 22.0, 4.2),
                             (-30.0, -58.0, 20.0, 18.0, 2.6), (2.0, 132.0, 36.0, 22.0, 3.8), (58.0, 128.0, 28.0, 20.0, 4.4),
                             (-40.0, 112.0, 24.0, 20.0, 3.0)):
        hill(x, y, -0.4, rx, ry, rz, hill_near[int(abs(x)) % 2], 28, 8)   # gentle slopes: trees stand on and behind them
    mids = []
    for k in range(16):
        a = 2 * math.pi * (k + rng.uniform(0.2, 0.8)) / 16
        rr = 196.0 if k % 2 else 246.0
        x, y = CX + math.cos(a) * rr, CY + math.sin(a) * (rr + 10.0)
        rx, ry, rz = rng.uniform(48, 66), rng.uniform(40, 54), rng.uniform(28, 40)
        hill(x, y, -10, rx, ry, rz, hill_mid[k % 3])
        mids.append((x, y, rx, ry, rz))
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        r = rng.uniform(318, 338) if k % 2 else rng.uniform(420, 450)     # near / far in turn: the front hill rounds
        big = 1.0 if k % 2 else 1.3                                       # off in front of the back one, no straight seam
        hill(CX + math.cos(a) * r, CY + math.sin(a) * r, -25, rng.uniform(85, 120) * big, rng.uniform(70, 95) * big,
             (rng.uniform(64, 84) if k % 2 else rng.uniform(96, 124)), hill_far[(k // 2 + k) % 3], 36, 12)
    for k in range(48):                                   # tiny lollipop trees on the middle hills
        x, y, rx, ry, rz = mids[k % len(mids)]
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0.25, 0.75)
        dx, dy = math.cos(a) * d, math.sin(a) * d
        if math.hypot(x + dx * rx - CX, y + dy * ry - CY) > math.hypot(x - CX, y - CY):   # the side that faces the field
            dx, dy = -dx, -dy
        z = -10 + rz * math.sqrt(max(0.05, 1 - dx * dx - dy * dy))
        px, py = x + dx * rx, y + dy * ry
        s = rng.uniform(1.6, 2.6)
        if abs(px) < 0.45 * abs(py - CY) + 20:               # not straight behind the heads at the start / finish
            continue
        G.tube([(px, py, z - 1), (px, py, z + 2.2 * s)], [0.4 * s, 0.3 * s], trunk, segs=5, shadow=False, cap=None)
        G.blob((px, py, z + 3.2 * s), (1.5 * s, 1.5 * s, 1.5 * s), leaf[k % 4][0], 10, 7, shadow=False)

    # ---- grass tufts: tall outside, low in the camera band, none on the track or where things stand
    def free(x, y, pad=0.0):
        return not (_on_track(x, y, pad) or _near_thing(x, y) or any(math.hypot(x - px, y - py) < 1.4 for px, py in spots))

    for k in range(330):
        gx, gy = rng.uniform(-70, 120), rng.uniform(-80, 150)
        if track_d(gx, gy) > 70:
            continue
        for j in range(rng.randint(2, 5)):
            x, y = gx + rng.gauss(0, 1.1), gy + rng.gauss(0, 0.9)
            if not free(x, y, 0.2):
                continue
            low = _in_band(x, y, 3.0) or track_d(x, y) < HALF + 8
            _tuft(G, rng, x, y, rng.uniform(0.2, 0.3) if low else rng.uniform(0.5, 0.95), blades,
                  sway=abs(x) < 60 and -50 < y < 110)
    for s in (-1, 1):                                     # a soft fringe along both edges of the race straight
        for k in range(52):
            x, y = s * (HALF + 1.2) + rng.uniform(-0.25, 0.4) * s, Y0 + 2 + (Y1 - Y0 - 4) * k / 51 + rng.uniform(-0.5, 0.5)
            if free(x, y, 0.0) and abs(y - START_Y) > 3.5 and abs(y - FINISH_Y) > 3.0:
                _tuft(G, rng, x, y, rng.uniform(0.18, 0.28), blades)

    # ---- flowers in natural groups: the verge and infield (low), by the hedge and benches, and all round
    kinds = ("daisy", "daisy", "tulip", "daisy", "clover")
    groups = [(22.0, 26.0), (27.0, 44.0), (24.0, 62.0), (-13.6, 9.0), (-14.5, 28.0), (-13.4, 44.0), (-15.0, 59.0), (13.6, 12.0), (14.2, 28.5), (13.5, 44.0), (14.5, 60.0),
              (-21.0, 70.0), (22.0, 6.0), (30.0, 28.0), (33.0, 46.0), (31.0, 62.0), (-20.0, -12.0), (16.0, -6.0)]
    groups += [(-30.4, y) for y in (2.0, 10.0, 31.0, 34.0, 57.0, 64.0, 72.0)]
    for k in range(60):
        groups.append((rng.uniform(-70, 120), rng.uniform(-80, 150)))
    for gi, (gx, gy) in enumerate(groups):
        if track_d(gx, gy) > 62:
            continue
        kind = kinds[gi % len(kinds)]
        c1, c2 = petals[gi % len(petals)], petals[(gi * 5 + 2) % len(petals)]
        if kind == "clover":
            c1 = c2 = petals[2]
        for j in range(rng.randint(5, 9)):
            x, y = gx + rng.gauss(0, 1.0), gy + rng.gauss(0, 1.1)
            if not free(x, y, 0.3):
                continue
            low = _in_band(x, y, 3.0)
            _flower(G, rng, x, y, kind, c1 if j % 3 else c2, centre if c1 is not petals[1] else petals[2], stem_g,
                    rng.uniform(0.2, 0.26) if low else rng.uniform(0.32, 0.44), 0.26 if low else rng.uniform(0.5, 0.8))
            if j % 3 == 0:
                tx, ty = x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5)
                if free(tx, ty, 0.2):
                    _tuft(G, rng, tx, ty, rng.uniform(0.2, 0.3) if low else rng.uniform(0.3, 0.42), blades)

    # ---- pebbles in little families
    for px, py in [(-12.9, 16.0), (13.0, 33.0), (-13.1, 50.0), (12.8, 66.5), (-22.0, 3.0), (-23.0, 62.0), (28.0, 14.0),
                   (34.0, 56.0), (-13.0, -6.0), (20.0, -1.0), (-34.5, 20.0), (-35.0, 48.0)]:
        for j in range(rng.randint(2, 4)):
            x, y = px + rng.gauss(0, 0.45), py + rng.gauss(0, 0.4)
            if not free(x, y, 0.1):
                continue
            r = rng.uniform(0.16, 0.34)
            G.blob((x, y, r * 0.3), (r * rng.uniform(1.0, 1.4), r, r * 0.62), pebble[(j + int(px)) % 3], 10, 6,
                   rot=_rot(0, rng.uniform(0, 3.1)))

    sways = G.build()

    # ---- things that move as objects: clouds and two butterflies
    clouds = []
    for k in range(26):
        a = 2 * math.pi * (k + rng.uniform(0.1, 0.9)) / 26
        r = rng.uniform(380, 520)
        x, y, z = math.cos(a) * r * 1.3, CY + math.sin(a) * r, (150, 250, 340)[k % 3] + rng.uniform(-25, 25)
        clouds.append((_cloud(rng, cloud, "trk_cloudpuff%02d" % k, rng.uniform(0.75, 1.2)), x, y, z))
    body = mat("trk_bfly_body", "#b79a8c", 0.8)
    flies = []
    for k, (wing, spot, c, amp, ph) in enumerate((
            ("#ffe58a", "#fff8d6", (-29.5, 32.5), (1.6, 3.2), 0.0), ("#c9b6ff", "#efe8ff", (31.0, 40.0), (3.0, 4.0), 2.4))):
        root, wings = _butterfly("trk_bfly%d" % k, mat("trk_bfly_w%d" % k, wing, 0.7, emit=0.12),
                                 mat("trk_bfly_s%d" % k, spot, 0.7, emit=0.12), body)
        flies.append((root, wings, c, amp, ph))

    w1 = 2 * math.pi / SWAY_T
    state = dict(off=False)

    def update(t, fr=None):
        """Pose everything for story time t (seconds). t None = motion switched off: the rest pose."""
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
        cam = (fr or {}).get("cam") or {}
        cp, tg = cam.get("pos"), cam.get("target")
        for root, wings, (cx, cy), (ax, ay), ph in flies:
            u = 2 * math.pi * t / LOOP_T + ph
            x, y = cx + ax * math.sin(2 * u), cy + ay * math.sin(u)
            z = 1.75 + 0.45 * math.sin(3 * u + 0.7)
            vx, vy = 2 * ax * math.cos(2 * u), ay * math.cos(u)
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
                    g = min(g, _smooth(4.0, 7.0, math.degrees(math.acos(max(-1.0, min(1.0, cosang))))))
            root.scale = (g, g, g)

    if os.environ.get("SET_MOTION", "1").lower() in ("0", "off", "false"):
        update(None)
    else:
        update(0.0)
        if hasattr(S, "SET_UPDATERS"):
            S.SET_UPDATERS.append(update)
