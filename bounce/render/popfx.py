"""The soft pop of a party popper (Blender side): paper petals and streamers. 배경·소품팀 2026-12-22.

Arrives as a bake["effects"] entry with kind "confetti":
    dict(t, pos=(x, y, z), aim=(dx, dy, dz), n=220, streamers=6, seed=7, dur=6.0, age=0.0, spread=44,
         speed=1.0, size=1.0, holder="tali", mouth_z=2.2, lift=0.35, side_only=0.9, away=0.32)
    pos = the popper's mouth, aim = the way it points; age = seconds the pop is already old when the segment
    starts (to carry a pop over a cut into the next beat with the same seed, pos and aim).
    holder: when the pop happens inside this segment, the mouth and the aim are READ from the party_popper that
    friend holds, at the pop's own frame (hand position, arm pose and the friend's height scale all count); pos /
    aim are then only the fall-back. aim = the cone's axis lifted toward the sky by `lift`.
plan.json: {"who": "tali", "do": "popper", "at": "w0"} (tools/plan_story.py) or S.effect(t, "confetti", ...).

How it works (no physics, nothing simulated, nothing random at render time): every petal's place is a closed
formula of its age: it leaves the mouth inside a fan, slows down in the air (drag), then sinks at a slow steady
speed while it sways and tumbles. So any frame can be drawn alone and gives the same picture. Kids rules: no
flash, no light, no smoke, no bang shape; pieces grow in over 2 frames and shrink away at the end (no popping
out). One mesh per colour; corners are written with numpy each frame.

2026-12-22 (audit + vice-president): the paper comes OUT OF the cone. Every piece starts inside the mouth and
they leave one after another over 0.16 s, so in the first frames the paper is one stream that still touches the
mouth; from the pop on, the popper's own loose paper (proplib parts marked pop_loose) is gone, so the cone is
left almost empty. Pieces are small (a third of a friend's ear, twice as many), flat and round-cornered, and
they stay in the air longer (default 6 s, slower fall), so the next shot still has paper coming down.
"""
import math
import random

import bpy
import numpy as np

COLORS = ("#ff9fc4", "#ffe08a", "#9fe0c0", "#9ccfff", "#cdb8f2")
DRAG = 3.0              # 1/s: how fast the burst slows down
NV = 12                 # corners of one paper piece (round at close range)
SIZE = (0.15, 0.22)     # half-width of a piece, studs, at "size" 1 (was 0.32 .. 0.48: bigger than a friend's ear)
OUT_T = 0.16            # seconds over which the pieces leave the mouth, one after another
RIB_N, RIB_LEN = 26, 2.3         # streamer: points along it, its length along the path (studs)
RIB_R, RIB_TURNS = 0.34, 2.5      # a curled paper ribbon: coil radius (studs), turns along its length
_FX = []


def _mat(name, color):
    import sets as S
    m = S.mat(name, color, 0.85, emit=0.22)
    m["no_haze"] = True
    return m


def _mesh(name, nverts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0.0, 0.0, -50.0)] * nverts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return me


def _basis(aim):
    a = np.array(aim, float)
    a /= np.linalg.norm(a) or 1.0
    u = np.cross(a, (0.0, 0.0, 1.0))
    if np.linalg.norm(u) < 1e-3:
        u = np.array((1.0, 0.0, 0.0))
    u /= np.linalg.norm(u)
    return a, u, np.cross(u, a)


def _held_mouth(e, data):
    """Where the paper comes out and which way. With "holder" and a pop inside this segment: read from the held
    party_popper at the pop frame (the rig is keyframed already), so any friend at any height works."""
    pos, aim = e.get("pos", (0, 0, 4)), e.get("aim", (0, 0, 1))
    fps = data["fps"]
    f = int(round(1 + float(e["t"]) * fps))
    if not e.get("holder") or float(e.get("age", 0.0)) > 0 or not (1 <= f <= len(data["frames"])):
        return pos, aim
    from mathutils import Vector
    scn = bpy.context.scene
    keep = scn.frame_current
    scn.frame_set(f)
    bpy.context.view_layer.update()
    st = data["frames"][f - 1]["actors"].get(e["holder"])
    best = None
    for ob in bpy.data.objects:
        if ob.name.startswith("prop_party_popper") and ob.type == "EMPTY" and ob.parent is not None:
            M = ob.matrix_world
            d = (M.translation - Vector(st["loc"])).length if st else (M.translation - Vector(pos)).length
            if best is None or d < best[0]:
                best = (d, M.copy(), ob.name)
    scn.frame_set(keep)
    if best is None or best[0] > 12.0:
        return pos, aim
    M = best[1]
    e["_root"] = best[2]
    axis = M.to_3x3().col[2].normalized()
    s = M.to_scale()[2]
    mouth = M @ Vector((0.0, 0.0, float(e.get("mouth_z", 2.2))))
    up = axis + Vector((0.0, 0.0, float(e.get("lift", 0.35))))
    if st:                                   # mostly up and to the holder's side: little toward the front (the
        fw = Vector((-math.sin(st["yaw"]), math.cos(st["yaw"]), 0.0))      # camera and the friends are there)
        up -= fw * (up.dot(fw) * float(e.get("side_only", 0.9)))
        up += Vector((math.cos(st["yaw"]), math.sin(st["yaw"]), 0.0)) * float(e.get("away", 0.32))   # away from the head
    up.normalize()
    msg = "[popfx] %s mouth %s aim %s scale %.2f (frame %d)" % (e["holder"], tuple(round(v, 2) for v in mouth),
                                                              tuple(round(v, 2) for v in up), s, f)
    print(msg)
    import os
    if os.environ.get("POPFX_LOG"):          # tests: keep the measured mouth
        with open(os.environ["POPFX_LOG"], "a") as fh:
            fh.write(msg + "\n")
    return tuple(mouth), tuple(up)


def build(data):
    del _FX[:]
    for ei, e in enumerate(x for x in data.get("effects", []) if x.get("kind") == "confetti"):
        rng = random.Random(int(e.get("seed", 7)) * 7919 + 13)
        n, ns = int(e.get("n", 220)), int(e.get("streamers", 6))
        dur = float(e.get("dur", 6.0))
        p0, aim = _held_mouth(e, data)
        a, u, w = _basis(aim)
        root = bpy.data.objects.get(e.pop("_root", "")) if e.get("_root") else None
        loose = [o for o in (root.children_recursive if root else bpy.data.objects)       # the popper's own loose paper
                 if o.get("pop_loose") and (root or o.name.startswith("prop_party_popper"))]
        spread = math.radians(e.get("spread", 44))
        spd, big = float(e.get("speed", 1.0)), float(e.get("size", 1.0))
        P = dict(v=[], vt=[], life=[], delay=[], sway=[], f=[], ph=[], size=[], axis=[], spin=[], col=[], off=[])
        for i in range(n + ns):
            th, az = spread * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
            d = a * math.cos(th) + (u * math.cos(az) + w * math.sin(az)) * math.sin(th)
            rib = i >= n
            P["v"].append(d * spd * (rng.uniform(16.0, 27.0) if rib else rng.uniform(10.0, 25.0)))
            P["vt"].append(rng.uniform(1.2, 1.7) if rib else rng.uniform(0.7, 1.3))
            P["life"].append(dur * rng.uniform(0.72, 1.0))
            P["delay"].append(rng.uniform(0.0, 0.07) if rib else OUT_T * rng.random() ** 1.5)
            ra, rr = rng.uniform(0, 2 * math.pi), 0.42 * big * math.sqrt(rng.random())      # starts inside the mouth
            P["off"].append((u * math.cos(ra) + w * math.sin(ra)) * rr - a * (0.3 * big * rng.random()))
            P["sway"].append(rng.uniform(0.18, 0.42))
            P["f"].append(rng.uniform(0.55, 1.0))
            P["ph"].append(rng.uniform(0, 6.28))
            P["size"].append(big * rng.uniform(*SIZE))
            ax = np.array([rng.uniform(-1, 1) for _ in range(3)])
            P["axis"].append(ax / (np.linalg.norm(ax) or 1.0))
            P["spin"].append(rng.uniform(2.5, 6.0) * rng.choice((-1, 1)))
            P["col"].append(i % len(COLORS))
        P = {k: np.array(v, float) for k, v in P.items()}
        mats = [_mat("pop_paper%d_%d" % (ei, c), col) for c, col in enumerate(COLORS)]
        th = np.linspace(0, 2 * np.pi, NV, endpoint=False)
        sq = lambda v: np.sign(v) * np.abs(v) ** 0.6                                          # a round-cornered paper slip,
        petal = np.stack([sq(np.cos(th)), 0.7 * sq(np.sin(th)), 0.1 * np.cos(th) ** 2], 1)      # bent a little along its length
        petal = np.vstack([[0.0, 0.0, 0.0], petal])
        groups = []
        for c in range(len(COLORS)):
            idx = [i for i in range(n) if i % len(COLORS) == c]
            V1 = NV + 1
            faces = [(V1 * j, V1 * j + 1 + k, V1 * j + 1 + (k + 1) % NV) for j in range(len(idx)) for k in range(NV)]
            ridx = [i for i in range(n, n + ns) if i % len(COLORS) == c]
            rf = [(2 * RIB_N * j + 2 * k, 2 * RIB_N * j + 2 * k + 1, 2 * RIB_N * j + 2 * k + 3, 2 * RIB_N * j + 2 * k + 2)
                  for j in range(len(ridx)) for k in range(RIB_N - 1)]
            groups.append(dict(idx=np.array(idx, int), me=_mesh("pop_petals", V1 * len(idx), faces, mats[c]) if idx else None,
                               ridx=np.array(ridx, int),
                               rme=_mesh("pop_ribbons", 2 * RIB_N * len(ridx), rf, mats[c]) if ridx else None))
        _FX.append(dict(e=e, P=P, groups=groups, petal=petal, p0=np.array(p0, float), dur=dur, big=big, loose=loose,
                        ground=float(e.get("ground", 0.0))))
    return bool(_FX)


def _place(fx, idx, tau):
    """Centres of pieces idx at ages tau (array, seconds since each piece left the mouth; < 0 = not yet)."""
    P = fx["P"]
    t = np.maximum(tau, 0.0)
    g = (1.0 - np.exp(-DRAG * t)) / DRAG
    p = fx["p0"] + P["off"][idx] * np.exp(-6.0 * t)[:, None] + P["v"][idx] * g[:, None]
    p[:, 2] -= P["vt"][idx] * (t - g)                                    # sinks at a slow steady speed once it has slowed
    ramp = 1.0 - np.exp(-2.0 * t)
    s = P["sway"][idx] * ramp
    ang = 2 * np.pi * P["f"][idx] * t + P["ph"][idx]
    p[:, 0] += s * np.sin(ang)
    p[:, 1] += s * np.cos(0.83 * ang + 1.0)
    p[:, 2] += 0.35 * s * np.sin(2 * ang)
    p[:, 2] = np.maximum(p[:, 2], fx["ground"] + 0.04)                   # rests on the grass
    return p


def _grow(fx, idx, tau):
    P = fx["P"]
    u = np.clip(tau / 0.09, 0.0, 1.0)
    o = np.clip((P["life"][idx] - tau) / 0.6, 0.0, 1.0)
    return (u * u * (3 - 2 * u)) * (o * o * (3 - 2 * o))


def _measure(path):
    """POPFX_MEASURE=<file>: write where every held party_popper's mouth is and where it points (world space), to
    fill propinfo "mouth" / "aim" after changing the prop or its hold pose."""
    bpy.context.view_layer.update()
    with open(path, "a") as f:
        for ob in bpy.data.objects:
            if ob.name.startswith("prop_party_popper") and ob.type == "EMPTY":
                M = ob.matrix_world
                f.write("%s mouth %s aim %s\n" % (ob.name, tuple(round(v, 3) for v in M @ __import__("mathutils").Vector((0, 0, 2.2))),
                                                  tuple(round(v, 3) for v in M.to_3x3().col[2].normalized())))


def update(frame, data, fr):
    import os
    if os.environ.get("POPFX_MEASURE") and frame == 1:
        _measure(os.environ["POPFX_MEASURE"])
    t = float(fr.get("t", (frame - 1) / data["fps"]))
    for fx in _FX:
        e, P = fx["e"], fx["P"]
        age = t - float(e["t"]) + float(e.get("age", 0.0))
        for ob in fx["loose"]:                   # the loose paper leaves with the pop; a few scraps stay deep inside
            try:
                ob.scale = (0.0, 0.0, 0.0) if age >= 0.0 else (1.0, 1.0, 1.0)
            except ReferenceError:
                pass
        for g in fx["groups"]:
            idx = g["idx"]
            if g["me"] is not None:
                tau = age - P["delay"][idx]
                c = _place(fx, idx, tau)
                sc = _grow(fx, idx, tau) * P["size"][idx]
                ang = P["spin"][idx] * np.maximum(tau, 0.0)
                k = P["axis"][idx]                                       # Rodrigues: spin the petal about its own axis
                v = fx["petal"][None, :, :] * sc[:, None, None]
                kk = k[:, None, :]
                ca, sa = np.cos(ang)[:, None, None], np.sin(ang)[:, None, None]
                rot = v * ca + np.cross(np.broadcast_to(kk, v.shape), v) * sa + kk * (kk * v).sum(2, keepdims=True) * (1 - ca)
                co = (c[:, None, :] + rot).reshape(-1, 3)
                g["me"].vertices.foreach_set("co", co.astype(np.float32).ravel())
                g["me"].update()
            ridx = g["ridx"]
            if g["rme"] is not None:
                rows = []
                tau0 = age - P["delay"][ridx]
                v0 = P["v"][ridx]
                d = v0 / np.maximum(np.linalg.norm(v0, axis=1), 1e-6)[:, None]          # the coil's axis: the way it flew out
                e1 = np.cross(d, np.array((0.0, 0.0, 1.0)))
                e1 = e1 / np.maximum(np.linalg.norm(e1, axis=1), 1e-6)[:, None]
                e2 = np.cross(d, e1)
                vn = np.maximum(np.linalg.norm(v0, axis=1), 1e-6)
                e0 = np.exp(-DRAG * np.maximum(tau0, 0.0))
                sc = _grow(fx, ridx, tau0)
                open_ = min(1.0, max(age, 0.0) * 5.0)                                   # the coil springs open as it leaves
                for j in range(RIB_N):                                                  # a fixed length of ribbon behind its head
                    u = j / (RIB_N - 1.0)
                    back = u * RIB_LEN * fx["big"]                                     # this far behind the head, measured ALONG
                    tb = -np.log(np.minimum(e0 + back * DRAG / vn, 1.0)) / DRAG           # the path (flight, then the slow fall):
                    c = _place(fx, ridx, np.maximum(tb, tau0 - back / P["vt"][ridx]))    # never a line back to the mouth
                    wig = 2 * np.pi * (RIB_TURNS * u + 0.45 * max(age, 0.0)) + P["ph"][ridx]
                    rad = RIB_R * fx["big"] * (0.55 + 0.45 * u) * open_ * sc
                    c = c + (e1 * np.cos(wig)[:, None] + e2 * np.sin(wig)[:, None]) * rad[:, None]
                    hw = d * (0.13 * fx["big"] * sc)[:, None]                            # the band's width lies along the coil's axis
                    rows.append(np.stack([c - hw, c + hw], 1))
                co = np.stack(rows, 1).reshape(-1, 3)
                g["rme"].vertices.foreach_set("co", co.astype(np.float32).ravel())
                g["rme"].update()
