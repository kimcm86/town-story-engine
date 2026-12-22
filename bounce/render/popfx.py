"""The soft pop of a party popper (Blender side): paper petals and streamers. 배경·소품팀 2026-12-22.

Arrives as a bake["effects"] entry with kind "confetti":
    dict(t, pos=(x, y, z), aim=(dx, dy, dz), n=44, streamers=6, seed=7, dur=3.4, age=0.0, spread=36)
    pos = the popper's mouth, aim = the way it points; age = seconds the pop is already old when the segment
    starts (to carry a pop over a cut into the next beat with the same seed, pos and aim).
plan.json: {"who": "tali", "do": "popper", "at": "w0"} (tools/plan_story.py) or S.effect(t, "confetti", ...).

How it works (no physics, nothing simulated, nothing random at render time): every petal's place is a closed
formula of its age: it leaves the mouth inside a fan, slows down in the air (drag), then sinks at a slow steady
speed while it sways and tumbles. So any frame can be drawn alone and gives the same picture. Kids rules: no
flash, no light, no smoke, no bang shape; pieces grow in over 2 frames and shrink away at the end (no popping
out). One mesh per colour; corners are written with numpy each frame.
"""
import math
import random

import bpy
import numpy as np

COLORS = ("#ff9fc4", "#ffe08a", "#9fe0c0", "#9ccfff", "#cdb8f2")
DRAG = 3.0              # 1/s: how fast the burst slows down
RIB_N, RIB_DT = 12, 0.03        # streamer: points along it, seconds between them on the head's path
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


def build(data):
    del _FX[:]
    for ei, e in enumerate(x for x in data.get("effects", []) if x.get("kind") == "confetti"):
        rng = random.Random(int(e.get("seed", 7)) * 7919 + 13)
        n, ns = int(e.get("n", 44)), int(e.get("streamers", 6))
        dur = float(e.get("dur", 3.4))
        a, u, w = _basis(e.get("aim", (0, 0, 1)))
        spread = math.radians(e.get("spread", 36))
        P = dict(v=[], vt=[], life=[], delay=[], sway=[], f=[], ph=[], size=[], axis=[], spin=[], col=[])
        for i in range(n + ns):
            th, az = spread * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
            d = a * math.cos(th) + (u * math.cos(az) + w * math.sin(az)) * math.sin(th)
            rib = i >= n
            P["v"].append(d * (rng.uniform(10.0, 17.0) if rib else rng.uniform(7.0, 16.0)))
            P["vt"].append(rng.uniform(1.5, 2.1) if rib else rng.uniform(1.0, 1.7))
            P["life"].append(dur * rng.uniform(0.72, 1.0))
            P["delay"].append(rng.uniform(0.0, 0.07))
            P["sway"].append(rng.uniform(0.18, 0.42))
            P["f"].append(rng.uniform(0.55, 1.0))
            P["ph"].append(rng.uniform(0, 6.28))
            P["size"].append(rng.uniform(0.2, 0.3))
            ax = np.array([rng.uniform(-1, 1) for _ in range(3)])
            P["axis"].append(ax / (np.linalg.norm(ax) or 1.0))
            P["spin"].append(rng.uniform(2.5, 6.0) * rng.choice((-1, 1)))
            P["col"].append(i % len(COLORS))
        P = {k: np.array(v, float) for k, v in P.items()}
        mats = [_mat("pop_paper%d_%d" % (ei, c), col) for c, col in enumerate(COLORS)]
        th = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        petal = np.stack([np.cos(th), 0.72 * np.sin(th), 0.12 * np.cos(2 * th)], 1)          # a cupped round petal
        petal = np.vstack([[0.0, 0.0, -0.08], petal])
        groups = []
        for c in range(len(COLORS)):
            idx = [i for i in range(n) if i % len(COLORS) == c]
            faces = [(9 * j, 9 * j + 1 + k, 9 * j + 1 + (k + 1) % 8) for j in range(len(idx)) for k in range(8)]
            ridx = [i for i in range(n, n + ns) if i % len(COLORS) == c]
            rf = [(2 * RIB_N * j + 2 * k, 2 * RIB_N * j + 2 * k + 1, 2 * RIB_N * j + 2 * k + 3, 2 * RIB_N * j + 2 * k + 2)
                  for j in range(len(ridx)) for k in range(RIB_N - 1)]
            groups.append(dict(idx=np.array(idx, int), me=_mesh("pop_petals", 9 * len(idx), faces, mats[c]) if idx else None,
                               ridx=np.array(ridx, int),
                               rme=_mesh("pop_ribbons", 2 * RIB_N * len(ridx), rf, mats[c]) if ridx else None))
        _FX.append(dict(e=e, P=P, groups=groups, petal=petal, p0=np.array(e.get("pos", (0, 0, 4)), float), dur=dur,
                        ground=float(e.get("ground", 0.0))))
    return bool(_FX)


def _place(fx, idx, tau):
    """Centres of pieces idx at ages tau (array, seconds since each piece left the mouth; < 0 = not yet)."""
    P = fx["P"]
    t = np.maximum(tau, 0.0)
    g = (1.0 - np.exp(-DRAG * t)) / DRAG
    p = fx["p0"] + P["v"][idx] * g[:, None]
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
                f.write("%s mouth %s aim %s\n" % (ob.name, tuple(round(v, 3) for v in M @ __import__("mathutils").Vector((0, 0, 2.3))),
                                                  tuple(round(v, 3) for v in M.to_3x3().col[2].normalized())))


def update(frame, data, fr):
    import os
    if os.environ.get("POPFX_MEASURE") and frame == 1:
        _measure(os.environ["POPFX_MEASURE"])
    t = float(fr.get("t", (frame - 1) / data["fps"]))
    for fx in _FX:
        e, P = fx["e"], fx["P"]
        age = t - float(e["t"]) + float(e.get("age", 0.0))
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
                for j in range(RIB_N):
                    tau = age - P["delay"][ridx] - j * RIB_DT * (1.0 + 2.0 * np.minimum(np.maximum(age, 0.0), 1.0))
                    c = _place(fx, ridx, tau)
                    sc = _grow(fx, ridx, age - P["delay"][ridx])
                    wig = 2 * np.pi * (0.9 * j / RIB_N * 2.0 + 1.3 * np.maximum(age, 0.0)) + P["ph"][ridx]
                    side = np.stack([np.cos(wig), np.sin(wig), 0.35 * np.cos(2 * wig)], 1)
                    c = c + side * 0.14 * (j / RIB_N) * min(1.0, max(age, 0.0) * 2.0)
                    hw = side[:, [1, 0, 2]] * np.array((-1.0, 1.0, 0.6)) * (0.075 * sc)[:, None]
                    rows.append(np.stack([c - hw, c + hw], 1))
                co = np.stack(rows, 1).reshape(-1, 3)
                g["rme"].vertices.foreach_set("co", co.astype(np.float32).ravel())
                g["rme"].update()
