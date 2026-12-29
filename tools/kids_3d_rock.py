"""Duru for film 4 "walking_rock" ONLY (2026-12-26; the CEO said yes to the big shell for this film).

    K3D_OUT=<folder> blender -b --python tools/kids_3d_rock.py          (always its own folder; the approved duru is never written)

duru_rock is a separate friend: face, green, vest and colours are taken from the approved design (kids_3d_cast4.duru), point for
point for the head. New are the body (built standing on four legs, that is its rest pose), a real neck, longer hind legs with
flat soles, the big round hollow shell with an arched front, and the hinged mouth.

Root frame: x his right, y the way he walks, z up, soles on z = 0. Joints: the six of every friend, and two more
(avatar.json "extra_bones"): "Shell" (the shell, the tummy plate and the hips hang on it; what lies on the shell too) and "Tail".
Chest, vest, neck, head and front legs hang on Torso, so they can draw back into the shell while the shell stays.
Limb weights rise from the hip or shoulder down to the ankle: the foot joint is moved, the sole stays flat, the leg bends.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kids_3d as K  # noqa: E402
from rock_shell import AX, AY, shell_mesh  # noqa: E402

NAME = "duru_rock"
O = np.array([0.0, 0.0, 0.88])                        # the middle of the shell's rim, standing
NECK = np.array([0.0, 3.38, 1.47])                    # the neck joint
LEAN = 19.0                                           # the chest leans up out of the shell by this much
REST = np.array([0.0, 0.0, 2.55])                     # the neck joint of the approved, upright Duru
_a = math.radians(-90 + LEAN)
RR = np.array([[1, 0, 0], [0, math.cos(_a), -math.sin(_a)], [0, math.sin(_a), math.cos(_a)]])
PIV = {"Torso": tuple(O), "Head": tuple(NECK), "Left Arm": (-0.74, 2.86, 1.36), "Right Arm": (0.74, 2.86, 1.36),
       "Left Leg": (-1.15, -0.62, 1.40), "Right Leg": (1.15, -0.62, 1.40)}
EXTRA = {"Shell": dict(pivot=tuple(O), parent="Torso"), "Tail": dict(pivot=(0.0, -1.9, 0.86), parent="Shell")}


def turn(q):
    """a shape of the approved upright body -> the same shape on the chest that leans out of the shell"""
    f0 = q.fn
    q.fn = lambda p: f0((p - NECK) @ RR + REST)
    c = np.array([[x, y, z] for x in (q.lo[0], q.hi[0]) for y in (q.lo[1], q.hi[1]) for z in (q.lo[2], q.hi[2])], float)
    c = (c - REST) @ RR.T + NECK
    q.lo, q.hi = c.min(0), c.max(0)
    q.own = True
    return q


def own(q):
    q.own = True
    return q


def ss(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def bend(a, b, x):
    """how much of a limb point follows the foot: rises evenly from the hip to the ankle, so that no place is pinched"""
    return 0.6 * np.clip((x - a) / (b - a), 0, 1) + 0.4 * ss(a, b, x)


def duru_rock():
    s = K.CAST["duru"]()                               # the approved design (upright, shared frame)
    olive, dark, cream, seam = "#B7C76A", "#8FA44C", "#FFF1BE", "#E2C678"
    P = [q for q in s["prims"] if q.part == "Head"]
    P += [turn(q) for q in s["prims"] if q.part == "Torso" and q.tag in ("torso", "shoulder")]
    P += [K.cone((0, 2.55, 1.30), (0, 3.24, 1.85), 0.50, 0.56, part="Torso", k=0.22, tag="neck"),
          K.ell((0, -0.10, 1.30), (1.80, 1.80, 0.36), part="Torso", k=0.16, tag="plate", col=cream),            # the tummy plate, inside the rim
          K.cone((0, -1.90, 0.78), (0, -2.82, 0.58), 0.18, 0.07, part="Torso", k=0.1, tag="tail")]
    for sx in (-1, 1):
        A, L = K.side(sx) + " Arm", K.side(sx) + " Leg"
        P += [K.cone((sx * 0.72, 2.80, 1.38), (sx * 1.00, 2.88, 0.85), 0.27, 0.255, part=A, k=0.12, tag="upperarm"),
              K.cone((sx * 1.00, 2.88, 0.85), (sx * 1.20, 3.00, 0.28), 0.255, 0.25, part=A, k=0.08, tag="forearm"),
              K.ell((sx * 1.25, 3.12, 0.17), (0.32, 0.40, 0.22), rot=(0, 0, -sx * 14), part=A, k=0.10, tag="hand"),
              K.cone((sx * 1.15, -0.62, 1.42), (sx * 1.40, -0.74, 0.82), 0.41, 0.39, part=L, k=0.12, tag="leg"),
              K.cone((sx * 1.40, -0.74, 0.82), (sx * 1.55, -0.86, 0.34), 0.39, 0.37, part=L, k=0.08, tag="leg"),
              K.ell((sx * 1.60, -0.68, 0.19), (0.39, 0.52, 0.25), rot=(0, 0, -sx * 16), part=L, k=0.10, tag="foot")]
    flat = K.box((0, 0.6, -0.5), (3.0, 4.6, 0.5), 0.02, op="sub", k=0.05, part="Torso")                         # flat soles
    flat.lo, flat.hi = np.array([-2.3, -3.0, -0.05]), np.array([2.3, 3.7, 0.0])
    P.append(flat)
    for q in P:
        if q.part != "Head":
            q.own = True
    paints = [q if q.part == "Head" else turn(q) for q in s["paints"]
              if q.part == "Head" or (abs(q.lo[0] + q.hi[0]) < 1e-6)]                    # face paint; cream front and its seams (limb spots: below)
    for sx in (-1, 1):
        for (x, y, z, r) in ((1.24, 2.86, 0.80, 0.13), (1.00, 2.66, 1.02, 0.10), (1.80, -0.84, 0.72, 0.15), (1.52, -1.20, 0.60, 0.12)):
            paints.append(own(K.ell((sx * x, y, z), (r,) * 3, op="paint", col=dark, edge=0.02, alpha=0.8, part="Torso")))
    for y in (-1.1, -0.35, 0.4, 1.1):                                                    # seams of the tummy plate
        paints.append(own(K.box((0, y, 0.95), (1.7, 0.02, 0.12), 0.01, op="paint", col=seam, edge=0.012, part="Torso")))
    vest = next(g for g in s["garments"] if g["name"] == "vest")
    for k_ in ("region", "paints"):
        for q in vest[k_]:
            turn(q)
    lo, hi = np.array(vest["box"][0], float), np.array(vest["box"][1], float)
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    c = (c - REST) @ RR.T + NECK
    vest["vox"] = 0.02
    vest["box"], vest["box_own"] = (c.min(0), c.max(0)), True
    # the two buttons, on the vest as on the approved one: straight out of the approved front, onto the turned chest
    body = [q for q in P if q.tag in ("torso", "shoulder")]
    rigid = []
    for i, sx in enumerate((-1, 1)):
        ys = np.linspace(1.4, 0.0, 561)
        L_ = (np.stack([np.full_like(ys, sx * 0.5), ys, np.full_like(ys, 1.62)], 1) - REST) @ RR.T + NECK
        p = L_[np.argmax(K.field(body, L_) < 0)] + RR @ np.array([0, 0.075, 0])
        rigid.append(dict(name="vest_button_%d" % i, pos=p, own=True, align=False, rot=(-90 + LEAN, 0, 0), r=(0.07, 0.035, 0.07), col="#FFF4D6", part="Torso", rough=0.3))
    m = dict(s["mouth"], hinge=dict(hinge=(0.0, 3.28), y_fade=(0.3 + SHIFT[1] / 1.26, 0.95 + SHIFT[1] / 1.26)))
    return dict(s, role="film 4 only: Duru with the big round shell, on four legs", prims=P, paints=paints, garments=[vest], rigid=rigid, mouth=m,
                eyes=dict(s["eyes"], r=s["eyes"]["r"] * 1.05))      # the picture grows the approved eye by 1.05 (toon.json default); here it is built in


SHIFT = NECK - REST
K.BODY[NAME] = dict(head=dict(shift=tuple(SHIFT)), rim="wide")       # rim: the clean ring round the eyes of the film 3 friends (no lines under the eyes)
K.CAST[NAME] = duru_rock
_frame, _weights = K.set_frame, K.set_weights


def set_frame(name):
    p = _frame(name)
    return dict(PIV) if name == NAME else p


def set_weights(ob, W, names=None):
    if ob.name != "body":
        return _weights(ob, W, names)
    names = list(names or K.PARTS)
    V = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    x, y, z = V.T
    W = np.column_stack([W, np.zeros((len(W), 2))])
    T, S, TL = names.index("Torso"), len(names), len(names) + 1
    for sd in ("Left", "Right"):
        a, l_ = names.index(sd + " Arm"), names.index(sd + " Leg")
        g = bend(1.52, 0.36, z)
        W[:, T] += W[:, a] * (1 - g)
        W[:, a] *= g
        g = bend(1.52, 0.38, z)
        W[:, S] += W[:, l_] * (1 - g)
        W[:, l_] *= g
    rear = ss(0.9, 0.0, y)                              # the front of the tummy plate draws back with the chest
    W[:, S] += W[:, T] * rear
    W[:, T] *= 1 - rear
    t = ss(-1.80, -2.10, y) * (np.abs(x) < 0.6)
    W[:, TL] = W[:, S] * t
    W[:, S] *= 1 - t
    return _weights(ob, W, names + ["Shell", "Tail"])


K.set_frame, K.set_weights = set_frame, set_weights


# ------------------------------------------------------------------ the shell

RIM = [0.25, 0.252, 0.252, 0.252, 0.252, 0.252, 0.25, 0.252, 0.252, 0.252, 0.252, 0.252, 0.252, 0.254, 0.254, 0.254, 0.256, 0.256,
       0.256, 0.258, 0.258, 0.261, 0.264, 0.267, 0.27, 0.27, 0.274, 0.278, 0.28, 0.286, 0.292, 0.296, 0.302, 0.308, 0.316, 0.322,
       0.332, 0.338, 0.346, 0.356, 0.366, 0.376, 0.39, 0.4, 0.414, 0.426, 0.438, 0.452, 0.466, 0.48, 0.472, 0.444, 0.408, 0.374,
       0.35, 0.326, 0.306, 0.292, 0.278, 0.266, 0.258, 0.248, 0.242, 0.236, 0.23, 0.228, 0.222, 0.218, 0.216, 0.214, 0.212, 0.212,
       0.212]


def egg_mouth(P, skin):
    """the yawning mouth with round ends: the open mouth (P, seen from the front) pulled into an egg, the skin round it follows.
    RIM: how far its edge lies from the middle, every 2.5 degrees from straight down to straight up."""
    z0, a, up, dn, q = 1.80, 0.335, 0.285, 0.262, 2.15
    x, z = np.abs(P[:, 0]), P[:, 2] - z0
    r = np.hypot(x, z) + 1e-9
    th = np.degrees(np.arctan2(z, x))
    rim = np.interp(th, np.arange(-90, 91, 2.5), RIM)
    t = np.radians(th)
    egg = (np.abs(np.cos(t) / a) ** q + np.abs(np.sin(t) / np.where(z > 0, up, dn)) ** q) ** (-1 / q)
    rn = np.where(r < rim, r * (1 + (egg / rim - 1) * np.minimum(1, r / rim) ** 3), r + (egg - rim) * (1 - ss(0, 0.5, r - rim)))
    Q = P.copy()
    Q[:, 0], Q[:, 2] = np.sign(P[:, 0]) * x * rn / r, z0 + z * rn / r
    s = skin & (r > rim + 0.03) & (r < rim + 0.45)              # the face as a smooth surface: points slide along it
    T = lambda A: np.stack([np.abs(A[:, 0]) ** i * (A[:, 2] - z0) ** j for i in range(5) for j in range(5) if i + j <= 5 and i != 1], 1)      # noqa: E731
    w = np.linalg.lstsq(T(P[s]), P[s, 1], rcond=None)[0]
    m = r < rim + 0.5
    Q[m, 1] += (T(Q[m]) - T(P[m])) @ w
    return Q


def yawn_key():
    """one more mouth shape, "yawn": blender/kids3d.py turns it on together with wide 0.9 and o 0.35"""
    me = bpy.data.objects["body"].data
    kb = me.shape_keys.key_blocks

    def co(k):
        a = np.empty(len(me.vertices) * 3)
        k.data.foreach_get("co", a)
        return a.reshape(-1, 3)
    B = co(kb["Basis"])
    Y = B + 0.9 * (co(kb["wide"]) - B) + 0.35 * (co(kb["o"]) - B)
    c = np.empty(len(me.vertices) * 4)
    me.color_attributes["Col"].data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    m = (np.abs(B[:, 0]) < 0.9) & (B[:, 1] > 4.2) & (B[:, 2] > 1.3) & (B[:, 2] < 3)
    dark = (c[:, 1] < 0.10) & (c[:, 0] < 0.75) & (c[:, 1] < 0.45 * c[:, 0])
    D = np.zeros_like(B)
    D[m] = egg_mouth(Y[m], ~dark[m]) - Y[m]
    k = bpy.data.objects["body"].shape_key_add(name="yawn", from_mix=False)
    k.data.foreach_set("co", (B + D).ravel())
    k.value = 0.0
    print("[k3d] yawn mouth: points move at most", np.linalg.norm(D, axis=1).max().round(3))


def finish(d):
    """shell, the two more bones, the yawn mouth, avatar.json"""
    col = bpy.data.collections["K3D"]
    V, F, C = shell_mesh(K.lin)
    V = V + O
    me = bpy.data.meshes.new("shell")
    me.from_pydata(V.tolist(), [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(K.mat_surface(NAME + "_shell", "spine"))
    ob = bpy.data.objects.new("shell", me)
    col.objects.link(ob)
    K.fix_normals(ob)
    K.set_attr(ob, V, C)
    vg = ob.vertex_groups.new(name="Shell")
    vg.add(list(range(len(V))), 1.0, "REPLACE")
    arm = bpy.data.objects["rig"]
    arm.hide_viewport = False
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    from mathutils import Matrix, Vector
    for n, e in EXTRA.items():
        eb = arm.data.edit_bones.new(n)
        eb.head = e["pivot"]
        eb.tail = Vector(e["pivot"]) + Vector((0, 0.3, 0))
        eb.matrix = Matrix.Translation(e["pivot"])
        eb.parent = arm.data.edit_bones[e["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.parent = arm
    ob.modifiers.new("rig", "ARMATURE").object = arm
    yawn_key()
    p = os.path.join(d, "avatar.json")
    av = json.load(open(p))
    av["extra_bones"] = EXTRA
    av["pivots"] = {k: [float(q) for q in v] for k, v in PIV.items()}
    av["film"] = "walking_rock only"
    json.dump(av, open(p, "w"), indent=1)
    json.dump({"toon3d": {"eye": 1.0}}, open(os.path.join(d, "toon.json"), "w"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, "character.blend"), compress=True)
    print("[k3d] duru_rock finished:", len(V), "shell points")


if __name__ == "__main__":
    assert os.environ.get("K3D_OUT") and "avatars_classic" not in os.environ["K3D_OUT"], "K3D_OUT = a folder of its own"
    os.environ["K3D_BODY"] = os.environ["K3D_HINGE"] = "1"
    K.build(NAME)
    finish(os.path.join(K.OUT, NAME))
