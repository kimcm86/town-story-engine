"""kids_hill: one green hill for the kids-animation style (saved set; metadata in kids_hill.json; the same hill with
the far sea switched on is the set "kids_hill_sea").

The same world as kids_meadow: its grass, flowers, trees, bushes, mushroom house, clouds and colours are used as
they are (this file loads kids_meadow.py for them and builds nothing of its own kind twice). What is new is the
LAND: here the ground is a real hill that friends stand, walk and roll things on.

The lie of the land (studs; the default camera is on the +y side looking toward -y, so +x is screen LEFT). The
heights are in bounce/core/hillmap.py (pure python): hillmap.ground_z(x, y) is exactly the drawn surface.
  foot         flat ground (z 0) round the origin, about 14 each way: the resting place. The big round tree
               stands behind it at (-9, -10); the shade spot under it is "rest" (-6, -4.5)
  long slope   from the foot at (12, 0) up to (96, 0, z 22): 84 long, 15 degrees (18 in the middle). Open grass, 7
               studs each side of the line: a thing as big as a friend can roll here. The hill falls away on both
               sides, so a camera at the side has the runners against sky and far hills
  ridge path   a sandy path on the crest from the slope's top (96, 0) to (162, -12, z 27), flowers along both
               sides, nearly level with a small dip in the middle; sky behind it from either side
  hilltop      a round top at (180, -14, z 31), the path ends there: the view. Low hills in layers all round
  round it     low grassy rises; the mushroom house on one at (56, -64), seen from the ridge
  far          the meadow's middle hills (tiny trees) and blue far hills on every side, clouds low and high
  sea          only in "kids_hill_sea" (or HILL_SEA=1): a strip of pale blue water beyond the low hills on the -y
               side, from about y -300 to the horizon, a sand edge, three far islands, glints that twinkle. In that
               set the far blue hills leave a gap on the -y side; the land in front is the same in both sets

Kept free: nothing stands within 7 studs of the walking line (foot to top) or on the foot's flat ground; out to 16
studs only low grass and flowers (0.6 or lower). Trees stand 20 or more from the line on the far (-y) side and 36
or more on the camera (+y) side. Nothing sharp, nothing dark, no text.

Places (json "places", hillmap.places()): foot, rest, tree, slope_foot, slope_mid, slope_top, ridge_a, ridge_mid,
ridge_b, top, house_door. Lines: hillmap.line_xy("slope" | "ridge" | "spine", t).

Motion like kids_meadow: plants sway, clouds drift, two butterflies at the foot, chimney smoke, sea glints; a pure
function of the story time. Off: SET_MOTION=0 or "set_motion": false. Plants within reach of the lens shrink on
the spot when the camera comes close (objects named kids_meadow_fg), as in the meadow.
"""
import importlib.util
import math
import os
import random
import sys

import bpy
import numpy as np

import sets as S
from sets import mat

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "core"))
import hillmap as H  # noqa: E402

CENTRE = (85.0, -10.0)          # the far hills and the clouds stand round this point (the middle of the hill)
REST_TREE = (-9.0, -10.0)
# trees by hand: (x, y, size, kind 0 mint / 1 peach / 2 lilac / 3 green, "fork" | "tree", extra)
TREES = [(8, -30, 1.1, 3, "tree", "fruit"), (-26, -24, 1.0, 1, "tree", None), (-34, 2, 1.15, 0, "fork", None),
         (30, -27, 1.0, 2, "tree", "blossom"), (52, -31, 1.2, 0, "tree", None), (74, -27, 0.95, 1, "fork", None),
         (93, -30, 1.1, 3, "tree", "fruit"), (114, -33, 1.0, 2, "tree", "blossom"), (139, -36, 1.15, 0, "fork", None),
         (158, -41, 1.0, 1, "tree", None), (197, -40, 1.1, 3, "tree", None), (207, -8, 1.0, 2, "tree", "blossom"),
         (28, 42, 1.1, 1, "tree", None), (58, 66, 1.0, 3, "fork", None), (104, 44, 1.2, 0, "tree", "fruit"),
         (150, 40, 1.0, 2, "tree", "blossom"), (192, 30, 1.1, 1, "tree", None), (-22, 30, 1.0, 3, "tree", None),
         (-48, -18, 1.2, 2, "tree", "blossom"), (102, -74, 1.0, 0, "tree", None), (139, -72, 1.1, 1, "fork", None)]
SAPLINGS = [(24, 16), (84, -16), (106, 14.5), (124, -22), (142, 9), (166, 6), (-17, 14), (17, -16)]


def _kit():
    """kids_meadow.py as a kit of pieces (its trees, plants, house, clouds): loaded once, nothing of it is built."""
    name = "setlib_kids_meadow_kit"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kids_meadow.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


ground_z = H.ground_z            # sets / staging: the height of the grass at (x, y)


def _path_d(x, y):
    """Distance from the middle of the ridge path (it runs on from the ridge's end to the hilltop)."""
    return float(np.sqrt(np.min((_PATH[:, 0] - x) ** 2 + (_PATH[:, 1] - y) ** 2)))


def _path_pts():
    sp = H._spine_pts()
    i0 = int(np.argmin(np.hypot(sp[:, 0] - 97.0, sp[:, 1])))
    return sp[i0:len(sp) - 5, :2].copy()


_PATH = _path_pts()


def ground_kind(x, y):
    """sets.ground_kind: sand on the ridge path, grass everywhere else."""
    return "sand" if _path_d(x, y) < 1.5 else "grass"


def _foot(x, y, pad=0.0):
    return math.hypot(x, y) < 14.0 + pad


def _play(x, y):
    """Where friends walk, run and roll things: nothing may stick up."""
    return _foot(x, y) or H.spine_d(x, y) < 7.0


# sight lanes (2026-12-25, VP review): from a wide camera of the camera plan to the friends it watches. Inside a
# lane no bush, fern or rock stands, and flowers near the walking line stay out (they hid feet in W1 / W1b).
LANES = [((82.4, 25.9), (54.0, 0.8), (30.5, 0.0)), ((73.5, 53.0), (67.5, 1.0), (45.6, 0.5))]
CLUMPS = [(139.5, 0.6), (181.5, -4.3)]      # one big flower clump each for the plain lower corner of W4 and W6


def _lane(x, y, pad=2.5):
    for (c, a, b) in LANES:
        d1 = (a[0] - c[0]) * (y - c[1]) - (a[1] - c[1]) * (x - c[0])
        d2 = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        d3 = (c[0] - b[0]) * (y - b[1]) - (c[1] - b[1]) * (x - b[0])
        l1, l2, l3 = math.dist(c, a), math.dist(a, b), math.dist(b, c)
        e = (d1 / l1, d2 / l2, d3 / l3)
        if all(v > -pad for v in e) or all(v < pad for v in e):
            return True
    return False


# a film's own sight lanes and bare places (a set made from this one fills them: kids_hill_cloud). Inside a film lane no
# tree, sapling, bush, clump, fern or rock stands; in a bare place (x, y, radius) no flower either. Empty: nothing changes.
FILM_LANES = []
FILM_BARE = []
FILM_NO_FLOWER = ()      # kinds of flowers left out ("clover": from far a white ball without a stem)


def _film(x, y, pad=2.5):
    global LANES
    if not FILM_LANES:
        return False
    keep, LANES = LANES, FILM_LANES
    try:
        return _lane(x, y, pad)
    finally:
        LANES = keep


def _bare(x, y):
    return any(math.hypot(x - bx, y - by) < br for bx, by, br in FILM_BARE)


def _low(x, y):
    """Beside the walking line, where cameras sit: only low things."""
    return _foot(x, y, 9.0) or H.spine_d(x, y) < 16.0


def _near(x, y, pts, r):
    return any(math.hypot(x - p[0], y - p[1]) < r for p in pts)


def _terrain(G, material):
    """The hill itself: hillmap's 1-stud grid as one smooth skin (flat parts are left to the big ground plane)."""
    xs, ys, Z = H.grid()
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    zz = np.where(Z > 0.012, Z, -0.03).astype(np.float32)
    v = np.stack([X.ravel(), Y.ravel(), zz.ravel()], 1).astype(np.float32)
    idx = np.arange(nx * ny).reshape(nx, ny)
    q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    hi = np.maximum(np.maximum(Z[:-1, :-1], Z[1:, :-1]), np.maximum(Z[1:, 1:], Z[:-1, 1:])).ravel()
    q = q[hi > 0.012]
    used = np.unique(q)
    remap = -np.ones(nx * ny, np.int64)
    remap[used] = np.arange(len(used))
    G.raw(v[used], remap[q], None, material, shadow=True)


def _ground_hi_lo(x, y):
    """(highest, lowest) the DRAWN grass can be at (x, y): the ground is a 1-stud grid of quads and the renderer may
    split a quad along either diagonal, which differs from hillmap.ground_z (the smooth in-between) by up to 0.06
    near the top, where the ground twists. A thin strip lying on the grass must clear the highest of them."""
    xs, ys, Z = H.grid()
    i = min(max(int(math.floor(x - xs[0])), 0), len(xs) - 2)
    j = min(max(int(math.floor(y - ys[0])), 0), len(ys) - 2)
    u, v = min(max(x - xs[i], 0.0), 1.0), min(max(y - ys[j], 0.0), 1.0)
    z00, z10, z01, z11 = float(Z[i, j]), float(Z[i + 1, j]), float(Z[i, j + 1]), float(Z[i + 1, j + 1])
    a = z00 + (z10 - z00) * u + (z11 - z10) * v if u >= v else z00 + (z01 - z00) * v + (z11 - z01) * u
    b = z00 + (z10 - z00) * u + (z01 - z00) * v if u + v <= 1.0 else z11 + (z01 - z11) * (1 - u) + (z10 - z11) * (1 - v)
    c = H.ground_z(x, y)
    return max(a, b, c), min(a, b, c)


PATH_EDGE = False                                    # film 5's set turns it on; older films keep their picture


def _ridge_path(G, sand, rim):
    """The sandy path on the crest: it lies on the grass (every point clears the drawn ground, _ground_hi_lo).
    A fine strip (a point every third of a stud, 13 across): with the walking line's own 1-stud points and 7 across,
    the grass came up through the rim on both sides just below the top (torn notches, VP 2026-12-25)."""
    k3 = np.linspace(0.0, len(_PATH) - 1.0, (len(_PATH) - 1) * 3 + 1)
    pts = np.stack([np.interp(k3, np.arange(len(_PATH)), _PATH[:, 0]), np.interp(k3, np.arange(len(_PATH)), _PATH[:, 1])], 1)
    n = len(pts)
    tan = np.gradient(pts, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    side = np.stack([-tan[:, 1], tan[:, 0]], 1)
    for half, lift, material in ((lambda u: 1.35 + 0.16 * math.sin(u * 31.0) + 0.09 * math.sin(u * 77.0), 0.085, sand),
                                 (lambda u: 1.8 + 0.16 * math.sin(u * 31.0) + 0.09 * math.sin(u * 77.0), 0.045, rim)):
        v, q = [], []
        cols = [float(c) for c in np.linspace(-1.0, 1.0, 13)]
        if PATH_EDGE:                                # the strip goes down into the grass in its last 1.5 %: its seen edge is its own smooth
            cols = [-1.0, -0.985] + cols[1:-1] + [0.985, 1.0]      # line, not the line where a long slope meets the grass's triangles (notches)
        nc = len(cols)
        for i in range(n):
            u = i / (n - 1)
            w = half(u)                              # full width to the very end; the ends are round caps (below)
            for c in cols:
                x, y = pts[i, 0] + side[i, 0] * w * c, pts[i, 1] + side[i, 1] * w * c
                hi, lo = _ground_hi_lo(x, y)
                v.append((x, y, hi + lift if abs(c) < 0.999 else lo - 0.03))
        for i in range(n - 1):
            for j in range(nc - 1):
                q.append((i * nc + j, (i + 1) * nc + j, (i + 1) * nc + j + 1, i * nc + j + 1))
        G.raw(v, q, None, material, shadow=False)
        for i, sg in ((0, -1.0), (n - 1, 1.0)):            # a half-round cap on each end (a taper to a point looked
            w = half(i / (n - 1))                          # torn where its thin edge crossed the grass: VP, 2026-12-25)
            cx, cy = pts[i]
            v, t = [(float(cx), float(cy), _ground_hi_lo(cx, cy)[0] + lift)], []
            NA = 14
            rings = ((0.45, lift), (0.8, lift)) + (((0.985, lift),) if PATH_EDGE else ()) + ((1.0, -0.03),)
            for ring, (rr, dz) in enumerate(rings):
                for j in range(NA + 1):
                    a = math.pi * j / NA - math.pi / 2
                    dx = (tan[i, 0] * math.cos(a) * sg + side[i, 0] * math.sin(a)) * w * rr
                    dy = (tan[i, 1] * math.cos(a) * sg + side[i, 1] * math.sin(a)) * w * rr
                    hi, lo = _ground_hi_lo(cx + dx, cy + dy)
                    v.append((cx + dx, cy + dy, (hi + dz) if dz > 0 else (lo + dz)))
            qd = []
            for j in range(NA):
                t.append((0, 1 + j, 2 + j) if sg > 0 else (0, 2 + j, 1 + j))
                for ring in range(len(rings) - 1):
                    b0, b1 = 1 + ring * (NA + 1) + j, 1 + (ring + 1) * (NA + 1) + j
                    qd.append((b0, b1, b1 + 1, b0 + 1) if sg > 0 else (b0, b0 + 1, b1 + 1, b1))
            G.raw(v, qd, t, material, shadow=False)


def _sea(G, M, rng):
    """The far strip of sea on the -y side: water from a wavy shore out past the horizon, a paler band near the
    shore, a sand edge, three far islands. -> the glints (mesh, rest, centre, phase) for the twinkle."""
    shore = lambda x: -300.0 - 22.0 * math.sin(x / 95.0) - 10.0 * math.sin(x / 41.0 + 1.0)     # noqa: E731
    xs = np.arange(-2600.0, 2601.0, 20.0)
    v = []
    for x in xs:
        ys_ = shore(x)
        v += [(x, ys_ + 8.0, 0.16), (x, ys_ + 1.5, 0.2), (x, ys_, 0.3), (x, ys_ - 55.0, 0.3), (x, min(ys_ - 56.0, -520.0), 0.3), (x, -1150.0, 0.3), (x, -3200.0, 0.3)]
    v = np.array(v, np.float32)
    n = len(xs)
    band = lambda j: [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(n - 1)]     # noqa: E731
    G.raw(v, band(0), None, M["sand"], shadow=False)
    G.raw(v, band(1), None, M["sea_lt"], shadow=False)
    G.raw(v, band(2), None, M["sea_lt"], shadow=False)
    G.raw(v, band(3), None, M["sea"], shadow=False)
    G.raw(v, band(4), None, M["sea_far"], shadow=False)
    G.raw(v, band(5), None, M["sea_hz"], shadow=False)           # the last band: pale, nearly the sky at the horizon
    wv, wf = [], []                                                # wave lines: long thin pale strokes, fewer far out
    for k in range(26):
        y = -335.0 - 620.0 * (k / 25.0) ** 1.5
        x0 = 180.0 + rng.uniform(-420.0, 420.0) * (1.0 + (-y - 300.0) / 500.0)
        ln, w = rng.uniform(60.0, 170.0) * (1.0 + (-y - 300.0) / 400.0), 0.0045 * (-y - 14.0)
        if y > shore(x0) - 16.0 or y > shore(x0 + ln) - 16.0:
            continue
        b = len(wv)
        for i in range(9):
            xx = x0 + ln * i / 8.0
            hw = 0.5 * w * math.sin(math.pi * i / 8.0) + 0.02
            yy = y + 0.35 * w * math.sin(i * 1.3 + k)
            wv += [(xx, yy - hw, 0.33), (xx, yy + hw, 0.33)]
        wf += [(b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1) for i in range(8)]
    if wf:
        G.raw(np.array(wv, np.float32), wf, None, M["sea_lt"], shadow=False)
    for x, y, rx, ry, rz, k in ((-170.0, -820.0, 120.0, 60.0, 38.0, 0), (250.0, -980.0, 150.0, 70.0, 46.0, 1), (560.0, -860.0, 100.0, 60.0, 30.0, 2)):
        G.blob((x, y, -4.0), (rx, ry, rz), M["isle"][k % 2], 28, 10, shadow=False)
    # glints: small flat ovals lying on the water, more of them in the sun's path straight out from the hilltop
    gv, gt, gc, gp = [], [], [], []
    th = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    for k in range(420):
        y = -330.0 - 900.0 * rng.random() ** 1.6
        spread = 60.0 + 0.55 * (-y - 300.0)
        x = 180.0 + rng.gauss(0.0, spread) if k % 3 else rng.uniform(-700.0, 1000.0)
        if y > shore(x) - 14.0:
            continue
        dist = math.hypot(x - 180.0, y + 14.0)
        w = dist * rng.uniform(0.0035, 0.0075)                       # the same small size in the picture near and far
        c = np.array((x, y, 0.36), np.float32)
        ring = np.stack([w * np.cos(th), 0.42 * w * np.sin(th), np.zeros(8)], 1).astype(np.float32) + c
        b = len(gv)
        gv.append(c)
        gv += list(ring)
        gt += [(b, b + 1 + i, b + 1 + (i + 1) % 8) for i in range(8)]
        gc += [c] * 9
        gp += [rng.uniform(0, 6.28)] * 9
    me = bpy.data.meshes.new("kid_sea_glints")
    me.from_pydata([tuple(map(float, p)) for p in gv], [], gt)
    me.materials.append(M["glint"])
    ob = bpy.data.objects.new("kid_sea_glints", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return me, np.array(gv, np.float32), np.array(gc, np.float32), np.array(gp, np.float32)


def build(rng, lk, sea=None):
    KM = _kit()
    Geo, _tones, _rot = KM.Geo, KM._tones, KM._rot
    if sea is None:
        sea = os.environ.get("HILL_SEA", "0").lower() in ("1", "on", "true")
    scene = bpy.context.scene
    KM._plain_sky(scene)
    ground = KM._ground_mat()
    S.plane("kid_ground", -1500, -1500, 1500, 1500, 0.0, ground)
    sand = S._noise_mat("kid_path", "#fbe9c8", "#f6dfb9", scale=22.0, rough=0.88, bump=0.0, detail=2)
    rim = S._noise_mat("kid_path_rim", "#f0cfa3", "#e9c596", scale=22.0, rough=0.88, bump=0.0, detail=2)
    leaf = [_tones("kid_leaf_mint", "#8fdcb4", "#b3ecc9", "#74c9a3"), _tones("kid_leaf_peach", "#ffc6a8", "#ffdcc4", "#f5ac90"),
            _tones("kid_leaf_lilac", "#cdb8f2", "#e0d2fa", "#b7a0e6"), _tones("kid_leaf_green", "#7fcf8a", "#a5e19d", "#68bd7f")]
    trunk = S._noise_mat("kid_trunk", "#cf9c72", "#b98558", scale=150.0, rough=0.85, bump=0.0, detail=3)
    blades = [mat("kid_blade_a", "#6fc777", 0.9), mat("kid_blade_b", "#9ade84", 0.9), mat("kid_blade_c", "#84d38b", 0.9)]
    stem_g = mat("kid_fl_stem", "#79c97b", 0.85)
    petals = [mat("kid_fl_pink", "#ff9fc4", 0.6), mat("kid_fl_yellow", "#ffe066", 0.6),
              mat("kid_fl_white", "#ffffff", 0.6), mat("kid_fl_blue", "#9ccfff", 0.6), mat("kid_fl_lilac", "#d3b4f5", 0.6),
              mat("kid_fl_coral", "#ffab91", 0.6)]
    centre = mat("kid_fl_centre", "#ffb347", 0.6)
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
             petals=petals, leaf=mat("kid_box_leaf", "#79c97b", 0.85), fl_centre=centre)
    smoke_m = mat("kid_smoke", "#fbf7ff", 1.0, emit=0.25)
    ferns = [mat("kid_fern_a", "#63c79a", 0.85), mat("kid_fern_b", "#7ad3a0", 0.85)]
    rock = [mat("kid_rock_a", "#d8d2e2", 0.85), mat("kid_rock_b", "#e4dccf", 0.85), mat("kid_rock_c", "#c9cfe6", 0.85)]
    G = Geo("kids_meadow")                                 # the meadow's own object names: looks treat both sets alike
    groups_lens = []

    def lens_group(x, y, rad):
        g = Geo("kids_meadow_fg")
        groups_lens.append((g, x, y, rad))
        return g

    VOID = Geo("kid_void")       # never built. What a sight lane takes out is still made, into here, so the random
    _terrain(G, ground)          # order (and with it every other plant of the reviewed set) stays as it was
    _ridge_path(G, sand, rim)

    # ---- the resting tree at the foot: the biggest tree of the set, one wide round crown with apples, its lowest
    # leaves well above a friend's head (crown from about 8 up), so there is shade to sit in
    tx, ty = REST_TREE
    KM._tree(G, rng, tx, ty, 1.6, leaf[3], trunk, "fruit", apple)
    for a, d, r in ((0.5, 3.4, 0.55), (2.6, 3.0, 0.4)):    # two round stones at its foot
        G.blob((tx + math.cos(a) * d, ty + math.sin(a) * d * 0.8, r * 0.3), (r * 1.3, r, r * 0.7), rock[int(d) % 3], 12, 8)

    # ---- trees by hand (far side of the line: crowns over the skyline; camera side: few and far)
    for k, (x, y, s, kind, shape, extra) in enumerate(TREES):
        Gk, G = G, (VOID if _film(x, y, 6.0) else G)
        G.dz = H.ground_z(x, y) - 0.25                     # a little into the slope: the foot never hangs out
        if shape == "fork":
            KM._fork_tree(G, rng, x, y, s, leaf[kind], trunk, apple if kind in (0, 3) else None, sway=H.spine_d(x, y) < 60)
        else:
            KM._tree(G, rng, x, y, s, leaf[kind], trunk, extra, apple if extra == "fruit" else bloss)
        G = Gk
    for k, (x, y) in enumerate(SAPLINGS):                  # slim young trees: they sweep past a camera that follows
        g = VOID if _film(x, y, 6.0) else lens_group(x, y, 1.8)
        g.dz = H.ground_z(x, y) - 0.15
        KM._sapling(g, rng, x, y, rng.uniform(0.9, 1.1), leaf[(k * 3 + 1) % 4], trunk)
    stand = [(t[0], t[1]) for t in TREES] + SAPLINGS + [REST_TREE]
    for k in range(54):                                    # simple trees over the rises and the meadow round the hill
        x, y = rng.uniform(H.X0 + 6, H.X1 - 6), rng.uniform(H.Y0 + 6, H.Y1 - 6)
        d = H.spine_d(x, y)
        if d < (46.0 if y > 0 else 34.0) or math.hypot(x, y) < 40 or _near(x, y, stand, 9.0) or math.hypot(x - H.HOUSE[0], y - H.HOUSE[1]) < 16:
            continue
        stand.append((x, y))
        Gk, G = G, (VOID if _film(x, y, 6.0) else G)
        G.dz = H.ground_z(x, y) - 0.25
        KM._tree(G, rng, x, y, rng.uniform(0.9, 1.4), leaf[k % 4], trunk, detail=0.5, sway=False)
        G = Gk
    G.dz = 0.0
    for k in range(40):                                    # and on the flat land beyond, as far as the middle hills
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(150, 235)
        x, y = CENTRE[0] + math.cos(a) * r * 1.2, CENTRE[1] + math.sin(a) * r
        if H.X0 < x < H.X1 and H.Y0 < y < H.Y1:
            continue
        KM._tree(G, rng, x, y, rng.uniform(1.1, 1.7), leaf[(k + 2) % 4], trunk, detail=0.5, sway=False)

    # ---- the mushroom house on its rise (the meadow's own house, a little smaller)
    hx, hy = H.HOUSE
    hz = H.ground_z(hx, hy)
    old_house = KM.HOUSE
    KM.HOUSE = (hx, hy)
    G.xf, G.dz = (hx, hy, 0.9), hz
    chimney = KM._house(G, rng, M)
    KM.HOUSE = old_house
    chimney = (hx + (chimney[0] - hx) * 0.9, hy + (chimney[1] - hy) * 0.9, hz + chimney[2] * 0.9)
    G.xf = None
    for a, s in ((-1.15, 1.0), (1.2, 0.85)):
        bx, by = hx + math.sin(a) * 6.6, hy + math.cos(a) * 6.6
        G.dz = H.ground_z(bx, by) - 0.1
        KM._bush(G, rng, bx, by, s, leaf[3 if a < 0 else 0], bloss[1] if a < 0 else None)
    stand.append((hx, hy))

    # ---- bushes
    for k in range(120):
        if k < 70:                                         # near the line, both sides
            t = rng.random()
            px, py, _z = H.line_xy("spine", t)
            off = rng.uniform(12.0, 44.0) * (1 if rng.random() < 0.42 else -1)
            x, y = px + rng.uniform(-5, 5), py + off
        else:
            x, y = rng.uniform(H.X0 + 6, H.X1 - 6), rng.uniform(H.Y0 + 6, H.Y1 - 6)
        s = rng.uniform(0.9, 2.0)
        d = H.spine_d(x, y)
        if d < 11.5 or _foot(x, y, 4.0) or _near(x, y, stand, 3.0 + s) or math.hypot(x - hx, y - hy) < 10.5 or (-18 < x < 18 and 8 < y < 60):
            continue
        if _lane(x, y, 4.0) or _near(x, y, CLUMPS, 5.0) or _film(x, y, 4.0):
            KM._bush(VOID, rng, x, y, min(s, 0.95) if _low(x, y) else (min(s, 1.0) if d < 26.0 and k < 70 and off > 0 else s),
                     leaf[(k + 1) % 4], berry if k % 4 == 0 else (bloss[0] if k % 4 == 2 else None))
            continue
        if _low(x, y):
            s = min(s, 0.95)
        elif d < 26.0 and k < 70 and off > 0:              # camera side of the line: low, a camera there looks over them
            s = min(s, 1.0)
        Gb = lens_group(x, y, 1.8 * s) if d < 46 else G
        Gb.dz = H.ground_z(x, y) - 0.12 * s
        KM._bush(Gb, rng, x, y, s, leaf[(k + 1) % 4], berry if k % 4 == 0 else (bloss[0] if k % 4 == 2 else None))
        stand.append((x, y))
    st = rng.getstate()
    for ci, (x, y) in enumerate(CLUMPS):                   # a big flowering clump: a leafy mound full of blossom
        Gb = VOID if _film(x, y, 3.0) else lens_group(x, y, 3.0)
        for j, (dx, dy, s) in enumerate(((0.0, 0.0, 1.15), (1.5, 0.5, 0.8), (-1.3, 0.8, 0.7))):
            Gb.dz = H.ground_z(x + dx, y + dy) - 0.12 * s
            KM._bush(Gb, rng, x + dx, y + dy, s, leaf[(ci + j) % 4], bloss[(ci + j) % len(bloss)])
    rng.setstate(st)
    G.dz = 0.0

    # ---- hills in layers round the whole hill: near mounds, the middle range with tiny trees, far blue hills
    def hill(x, y, z, rx, ry, rz, m, segs=32, rings=12):
        G.blob((x, y, z), (rx, ry, rz), m, segs, rings, shadow=False)

    cx0, cy0 = CENTRE
    in_gap = lambda a: sea and abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < 0.6     # noqa: E731
    mids = []
    for k in range(18):                                    # near mounds: a soft green ring behind everything
        a = 2 * math.pi * (k + rng.uniform(0.2, 0.8)) / 18
        r = rng.uniform(168, 196)
        x, y = cx0 + math.cos(a) * r * 1.25, cy0 + math.sin(a) * r
        low = 0.6 if in_gap(a) else 1.0
        hill(x, y, -9, rng.uniform(34, 46), rng.uniform(18, 24), rng.uniform(15, 21) * low, hill_near[k % 2])
    for k in range(22):                                    # the middle range
        a = 2 * math.pi * (k + rng.uniform(0.2, 0.8)) / 22
        r = rng.uniform(225, 262)
        x, y = cx0 + math.cos(a) * r * 1.2, cy0 + math.sin(a) * r
        rx, ry, rz = rng.uniform(42, 62), rng.uniform(24, 34), rng.uniform(26, 38) * (0.55 if in_gap(a) else 1.0)
        if in_gap(a):
            y = max(y, -262.0)
        hill(x, y, -10, rx, ry, rz, hill_mid[k % 3])
        mids.append((x, y, rx, ry, rz))
    for k in range(24):                                    # the far ring: big soft blue-lilac hills
        a = 2 * math.pi * (k + 0.5) / 24
        r = rng.uniform(400, 470)
        rz = rng.uniform(70, 120)
        if in_gap(a):
            continue                                       # the sea shows between them
        hill(cx0 + math.cos(a) * r * 1.15, cy0 + math.sin(a) * r, -25, rng.uniform(110, 150), rng.uniform(75, 100), rz, hill_far[k % 3], 36, 12)
    spots = []
    for k in range(60):                                    # tiny lollipop trees on the middle hills, on the near side
        x, y, rx, ry, rz = mids[k % len(mids)]
        a = math.atan2(cy0 - y, cx0 - x) + rng.uniform(-1.1, 1.1)
        d = rng.uniform(0.25, 0.7)
        dx, dy = math.cos(a) * d, math.sin(a) * d
        px, py = x + dx * rx, y + dy * ry
        s = rng.uniform(1.7, 2.6)
        if _near(px, py, spots, 7.5 * s / 2 + 5):
            continue
        spots.append((px, py))
        z = -10 + rz * math.sqrt(max(0.05, 1 - dx * dx - dy * dy))
        G.tube([(px, py, z - 1), (px, py, z + 2.2 * s)], [0.4 * s, 0.3 * s], trunk, segs=5, shadow=False, cap=None)
        G.blob((px, py, z + 3.2 * s), (1.5 * s, 1.5 * s, 1.5 * s), leaf[k % 4][0], 10, 7, shadow=False)

    # ---- grass tufts: thick beside the walking line and round the foot, thinner further out, none on the line
    def free_ground(x, y):
        return not (_play(x, y) and (H.spine_d(x, y) < 4.2 or _foot(x, y, -1.0))) and _path_d(x, y) > 2.3 \
            and not _near(x, y, stand, 1.1) and math.hypot(x - hx, y - hy) > 5.0

    for k in range(1500):
        if k < 900:
            px, py, _z = H.line_xy("spine", rng.random())
            off = rng.gauss(0.0, 15.0)
            gx, gy = px + rng.uniform(-3, 3), py + off
        elif k < 1080:
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(11.0, 36.0)
            gx, gy = math.cos(a) * r * 1.1, math.sin(a) * r
        else:
            gx, gy = rng.uniform(H.X0, H.X1), rng.uniform(H.Y0, H.Y1)
        far_ = H.spine_d(gx, gy) > 48 and math.hypot(gx, gy) > 50
        for j in range(rng.randint(2, 4)):
            x, y = gx + rng.gauss(0, 1.1), gy + rng.gauss(0, 0.9)
            if not free_ground(x, y):
                continue
            hmax = rng.uniform(0.26, 0.4) if _play(x, y) else (rng.uniform(0.34, 0.5) if _low(x, y) else rng.uniform(0.55, 1.0))
            G.dz = H.ground_z(x, y) - 0.03
            KM._tuft(G, rng, x, y, hmax * (1.5 if far_ else 1.0), blades, sway=not far_)
    G.dz = 0.0

    # ---- tall grass, ferns and rocks in natural families
    fams = []
    for k in range(60):
        px, py, _z = H.line_xy("spine", (k + rng.random()) / 60)
        off = rng.uniform(13.0, 40.0) * (1 if k % 2 else -1)
        fams.append((px + rng.uniform(-4, 4), py + off))
    fams += [(-17.0, -8.0), (16.0, -13.0), (-13.0, 15.5), (19.0, 17.0), (173.0, -27.0), (190.0, -5.0), (187.0, -27.0)]
    for fi, (fx, fy) in enumerate(fams):
        Gf0 = lens_group(fx, fy, 3.6)
        for j in range(rng.randint(4, 6)):
            x, y = fx + rng.gauss(0, 1.5), fy + rng.gauss(0, 1.2)
            if _play(x, y) or H.spine_d(x, y) < 9.0 or _near(x, y, stand, 1.4) or math.hypot(x - hx, y - hy) < 8.5:
                continue
            Gf = VOID if _lane(x, y) or _film(x, y) else Gf0
            Gf.dz = H.ground_z(x, y) - 0.04
            near = _low(x, y)
            kind = (j + fi) % 3
            if kind == 0:
                KM._fern(Gf, rng, x, y, rng.uniform(0.55, 0.7) if near else rng.uniform(0.9, 1.3), ferns)
            elif kind == 1:
                KM._tuft(Gf, rng, x, y, rng.uniform(0.5, 0.6) if near else rng.uniform(1.2, 1.9), blades)
            else:
                r = rng.uniform(0.3, 0.45) if near else rng.uniform(0.55, 1.1)
                Gf.blob((x, y, r * 0.2), (r * rng.uniform(1.0, 1.35), r, r * 0.7), rock[(j + fi) % 3], 12, 8, rot=_rot(0, rng.uniform(0, 3.1)))
                Gf.blob((x + r * 1.05, y + r * 0.3, r * 0.1), (r * 0.5, r * 0.45, r * 0.36), rock[(j + fi + 1) % 3], 10, 6)

    # ---- flowers in natural groups: a line of them along both sides of the ridge path (the flower path), groups
    # beside the slope and round the foot, more over the hill
    kinds = ("daisy", "daisy", "tulip", "daisy", "clover")
    groups = []
    n_path = len(_PATH)
    for i in range(3, n_path - 2, 3):                      # the flower path
        tx_, ty_ = _PATH[min(i + 1, n_path - 1)] - _PATH[i - 1]
        ln = math.hypot(tx_, ty_) or 1.0
        s = 1 if (i // 3) % 2 else -1
        off = rng.uniform(3.0, 5.2)
        groups.append((_PATH[i, 0] - ty_ / ln * off * s, _PATH[i, 1] + tx_ / ln * off * s, "path"))
    for k in range(90):                                    # beside the slope and the ridge, further out
        px, py, _z = H.line_xy("spine", rng.random())
        groups.append((px + rng.uniform(-3, 3), py + rng.uniform(8.0, 30.0) * (1 if k % 2 else -1), "side"))
    for k in range(16):                                    # round the foot and under the tree
        a = 2 * math.pi * k / 16 + rng.uniform(-0.15, 0.15)
        groups.append((math.cos(a) * rng.uniform(15.0, 21.0) * 1.1, math.sin(a) * rng.uniform(13.5, 18.0), "foot"))
    for k in range(10):                                    # on the hilltop, round the flat middle
        a = 2 * math.pi * k / 10 + 0.3
        groups.append((180.0 + math.cos(a) * rng.uniform(9.5, 14.0), -14.0 + math.sin(a) * rng.uniform(9.5, 14.0), "side"))
    for k in range(70):
        groups.append((rng.uniform(H.X0 + 20, H.X1 - 20), rng.uniform(H.Y0 + 20, H.Y1 - 20), "far"))
    for (x, y) in CLUMPS:
        for k in range(5):
            a = 2 * math.pi * k / 5
            groups.append((x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), "clump"))
    st2 = None
    for gi, (gx, gy, where) in enumerate(groups):
        if where == "clump" and st2 is None:
            st2 = rng.getstate()
        kind = kinds[gi % len(kinds)]
        c1, c2 = petals[gi % len(petals)], petals[(gi * 5 + 2) % len(petals)]
        if kind == "clover":
            c1 = c2 = petals[2]
        for j in range(rng.randint(4, 7) if where == "path" else rng.randint(5, 9)):
            x, y = gx + rng.gauss(0, 0.6 if where == "path" else 1.25), gy + rng.gauss(0, 0.6 if where == "path" else 1.0)
            if where == "clump":
                if H.spine_d(x, y) < 7.2:
                    continue
            elif (where != "path" and _play(x, y)) or _path_d(x, y) < 2.4 or _foot(x, y) or _near(x, y, stand, 1.0) or math.hypot(x - hx, y - hy) < 5.0:
                continue
            low = _low(x, y)
            Gk, G = G, (VOID if (where != "path" and H.spine_d(x, y) < 14.0 and _lane(x, y)) or _bare(x, y) else G)
            G.dz = VOID.dz = H.ground_z(x, y) - 0.02
            KM._flower(VOID if kind in FILM_NO_FLOWER else G, rng, x, y, kind, c1 if j % 3 else c2, centre if c1 is not petals[1] else petals[2], stem_g,
                       rng.uniform(0.42, 0.52) if where == "clump" else (rng.uniform(0.26, 0.34) if low else rng.uniform(0.34, 0.46)),
                       rng.uniform(0.6, 0.85) if where == "clump" else ((0.5 if where == "path" else 0.38) if low else rng.uniform(0.5, 0.8)))
            if where == "path" and j % 2 == 0:
                tx_, ty_ = x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5)
                if _path_d(tx_, ty_) > 2.3:
                    G.dz = H.ground_z(tx_, ty_) - 0.03
                    KM._tuft(G, rng, tx_, ty_, rng.uniform(0.36, 0.5), blades)
            G = Gk
    if st2 is not None:
        rng.setstate(st2)
    G.dz = 0.0
    VOID.dz = 0.0

    glint = None
    if sea:
        Ms = dict(sand=sand, sea=mat("kid_sea", "#86cdf0", 0.3, spec=0.5), sea_lt=mat("kid_sea_lt", "#aee2f6", 0.3, spec=0.5),
                  sea_far=mat("kid_sea_far", "#9fd6f2", 0.35, spec=0.4),
                  sea_hz=mat("kid_sea_hz", "#c3e7f7", 0.4, spec=0.3), isle=[hill_far[1], hill_far[2]],
                  glint=mat("kid_sea_glint", "#ffffff", 0.3, emit=1.6))
        Ms["glint"]["no_haze"] = True
        glint = _sea(G, Ms, random.Random(4242))

    sways = G.build()
    lens = []
    for g, x, y, rad in groups_lens:
        if g.parts:
            sways += g.build(origin=(x, y, H.ground_z(x, y)))
            lens.append((g.objects, x, y, rad, [1.0]))

    # ---- things that move as objects: clouds, smoke, butterflies
    clouds = []
    for k in range(50):                                    # all round, low and high: every camera has some sky life
        a = 2 * math.pi * (k + rng.uniform(0.1, 0.9)) / 50
        r = rng.uniform(430, 600)
        x, y, z = cx0 + math.cos(a) * r * 1.3, cy0 + math.sin(a) * r, (120, 250, 180, 340, 215)[k % 5] + rng.uniform(-22, 22)
        root = KM._cloud(rng, cloud, "kid_cloudpuff%02d" % k, rng.uniform(0.8, 1.3))
        root.rotation_euler = (0.0, 0.0, a + math.pi / 2)
        clouds.append((root, x, y, z))
    for k in range(9):                                     # big soft cloud banks low behind the far hills
        a = math.pi * (1.02 + 0.96 * (k + rng.uniform(0.2, 0.8)) / 9)
        root = KM._cloud(rng, cloud, "kid_cloudbank%02d" % k, rng.uniform(2.2, 3.0))
        root.rotation_euler = (0.0, 0.0, a + math.pi / 2)
        clouds.append((root, cx0 + math.cos(a) * 760 * 1.3, cy0 + math.sin(a) * 760, rng.uniform(100, 140)))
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
            ("#ffe58a", "#fff8d6", (-13.0, -15.0), (2.0, 1.2), 0.0), ("#c9b6ff", "#efe8ff", (13.5, -15.5), (2.0, 1.5), 2.4))):
        root, wings = KM._butterfly("kid_bfly%d" % k, mat("kid_bfly_w%d" % k, wing, 0.7, emit=0.12),
                                    mat("kid_bfly_s%d" % k, spot, 0.7, emit=0.12), body)
        flies.append((root, wings, c, amp, ph))

    w1 = 2 * math.pi / KM.SWAY_T
    state = dict(off=False)
    WRAP = 1000.0

    def smoke(t):
        for k, ob in enumerate(puffs):
            u = (t / KM.SWAY_T + k / len(puffs)) % 1.0
            s = 0.75 * math.sin(math.pi * u) ** 0.7 * (0.55 + 0.6 * u)
            ob.location = (chimney[0] + 1.6 * u * u + 0.25 * math.sin(2 * math.pi * u + k), chimney[1], chimney[2] + 0.2 + 4.6 * u)
            ob.scale = (s * 0.9,) * 3

    def twinkle(t):
        if glint is None:
            return
        me, rest, cen, ph = glint
        k = 0.55 + 0.45 * np.sin(2 * math.pi * (t if t is not None else 0.0) / (KM.SWAY_T / 4.0) + ph)   # 1.5 s, loops with the sway
        co = cen + (rest - cen) * k[:, None]
        me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        me.update()

    def update(t, fr=None):
        """Pose everything for story time t (seconds). t None = motion switched off: the rest pose."""
        cam = (fr or {}).get("cam") or {}
        cp, tg = cam.get("pos"), cam.get("target")
        if cp:                                             # plants never fill the lens: they shrink on the spot near it
            for objs, x, y, rad, cur in lens:
                g = KM._smooth(rad + 2.0, rad + 5.5, math.hypot(cp[0] - x, cp[1] - y))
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
                twinkle(None)
            return
        for me, rest, aw, ph in sways:
            co = rest.copy()
            co[:, 0] += aw * (0.7 * np.sin(w1 * t + ph) + 0.3 * np.sin(2 * w1 * t + 2.1 * ph + 1.0))
            co[:, 1] += aw * 0.35 * np.sin(w1 * t + ph + 1.3)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
        for k, (root, x, y, z) in enumerate(clouds):
            xx = (x - cx0 + WRAP + 2.2 * t) % (2 * WRAP) - WRAP
            g = KM._smooth(0.0, 90.0, WRAP - abs(xx))                    # grows in / out at the far ends: no pop
            root.location = (cx0 + xx, y, z + 3.0 * math.sin(2 * math.pi * t / KM.LOOP_T + k))
            root.scale = (g, g, g)
        smoke(t)
        twinkle(t)
        for root, wings, (bx, by), (ax, ay), ph in flies:
            u = 2 * math.pi * t / KM.LOOP_T + ph
            x, y = bx + ax * math.sin(u), by + ay * math.sin(2 * u)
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
                    g = min(g, KM._smooth(3.0, 5.0, math.hypot(x - st["loc"][0], y - st["loc"][1])))
            if cp:
                d = [x - cp[0], y - cp[1], z - cp[2]]
                dist = math.sqrt(sum(v * v for v in d))
                g = min(g, KM._smooth(7.0, 10.0, dist))                  # never big in the lens
                if tg:
                    e = [tg[i] - cp[i] for i in range(3)]
                    el = math.sqrt(sum(v * v for v in e)) or 1.0
                    cosang = sum(d[i] * e[i] for i in range(3)) / (dist * el + 1e-6)
                    g = min(g, KM._smooth(4.0, 7.0, math.degrees(math.acos(max(-1.0, min(1.0, cosang))))))
            root.scale = (g, g, g)

    update(None if os.environ.get("SET_MOTION", "1").lower() in ("0", "off", "false") else 0.0)
    state["off"] = False
    if hasattr(S, "SET_UPDATERS"):
        S.SET_UPDATERS.append(update)
