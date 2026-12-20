"""Test design (Opus 5.5, 2026-12-20): one rabbit in the kids3d style, for a model comparison only.

    KIDS3D_EXTRA=kids_3d_test_opus /opt/blender/blender-gl -b --python tools/kids_3d.py -- rabbit_opus

  rabbit_opus  cocoa-brown bunny, cream muzzle / tummy / cotton tail, tall ears with the left one folded over,
               two little front teeth, big feet, an aqua knitted jumper with a carrot patch.
               Personality: a busy little gardener, bouncy and quick to cheer; the folded ear is her "thinking" ear.

Original design (not based on any existing rabbit character). Same method and proportions as cast 3 / cast 4.
"""
import math

import numpy as np

K = None


def register(k3d):
    global K
    K = k3d
    return {"rabbit_opus": rabbit_opus}


def paint(c, r, col, edge=0.03, alpha=1.0, rot=(0, 0, 0), head=False):
    return K.ell(c, r, rot=rot, op="paint", col=col, edge=edge, alpha=alpha, part="Head" if head else "Torso")


def torso(w=0.7, d=0.6, h=0.8):
    return [K.ell((0, 0.02, 1.5), (w, d, h), part="Torso", tag="torso"),
            K.ell((0, 0.14, 1.38), (w - 0.1, d - 0.05, 0.55), part="Torso", k=0.2, tag="torso"),
            K.ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso")]


def fib(n):
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.399963
        out.append(np.array([r * math.cos(a), r * math.sin(a), z]))
    return out


def rabbit_opus():
    cocoa, cream, pink, dark = "#B98263", "#FFF1E2", "#F6A3B5", "#7E5440"
    P = torso(0.68, 0.58)
    # head: a round skull a little taller than wide, chubby cheeks, two puffy whisker pads under the nose
    P += [K.ell((0, 0.0, 3.48), (1.06, 0.95, 0.96), part="Head", k=0.1, tag="head"),
          K.ell((0, 0.2, 3.1), (0.92, 0.72, 0.56), part="Head", k=0.25, tag="head")]
    for sx in (-1, 1):
        P += [K.ell((sx * 0.62, 0.45, 3.04), (0.42, 0.4, 0.36), part="Head", k=0.22, tag="head"),
              K.ell((sx * 0.17, 0.86, 3.07), (0.25, 0.22, 0.21), part="Head", k=0.14, tag="muzzle")]
    # ears: tall flat spoons, wider near the tip. Right ear (+x) stands up; left ear folds over at the middle.
    P += [K.cone((0.34, -0.12, 4.05), (0.52, -0.2, 4.85), 0.2, 0.29, flat=(1, 0.42, 1), part="Head", k=0.1, tag="ear"),
          K.cone((0.52, -0.2, 4.85), (0.64, -0.22, 5.45), 0.29, 0.2, flat=(1, 0.42, 1), part="Head", k=0.06, tag="ear"),
          K.cone((-0.34, -0.12, 4.05), (-0.5, -0.2, 4.86), 0.2, 0.28, flat=(1, 0.42, 1), part="Head", k=0.1, tag="ear"),
          K.cone((-0.52, -0.2, 4.9), (-1.12, -0.06, 4.58), 0.27, 0.19, flat=(1, 0.42, 1), part="Head", k=0.06,
                 tag="ear")]
    P += K.limbs(arm_r=0.215, leg_r=0.31, hand_col=cream, foot=(0.32, 0.64, 0.19), foot_col=cream) + K.neck(0.37)
    # cotton tail: a cluster of small soft balls
    tc = np.array([0, -0.72, 1.12])
    P.append(K.ell(tc, (0.22, 0.2, 0.22), part="Torso", col=cream, k=0.08, tag="tail"))
    for n in fib(14):
        if n[1] < 0.3:
            P.append(K.ell(tc + n * np.array([0.2, 0.17, 0.2]), (0.12, 0.12, 0.12), part="Torso", col=cream, k=0.05,
                           tag="tail"))
    paints = [paint((0, 0.55, 1.42), (0.48, 0.42, 0.6), cream, 0.07, 0.95),
              paint((0, 1.0, 3.0), (0.46, 0.5, 0.3), cream, 0.07, head=True)]               # muzzle pads and chin
    paints += K.blush(0.84, 0.8, 3.14, "#FF8FA0", 0.55)
    # pink inside the ears (front faces)
    paints += [K.cone((0.37, 0.1, 4.2), (0.6, 0.0, 5.32), 0.1, 0.16, op="paint", col=pink, edge=0.03, part="Head"),
               K.cone((-0.37, 0.1, 4.2), (-0.5, 0.0, 4.84), 0.1, 0.16, op="paint", col=pink, edge=0.03, part="Head"),
               K.cone((-0.54, 0.1, 4.88), (-1.02, 0.14, 4.6), 0.16, 0.1, op="paint", col=pink, edge=0.03, part="Head")]
    for sx in (-1, 1):
        for (x, z) in ((0.2, 3.12), (0.3, 3.06), (0.21, 3.0)):                              # whisker dots
            paints.append(paint((sx * x, 1.1, z), (0.028, 0.2, 0.028), dark, 0.008, 0.85, head=True))
        for o in (-1, 0, 1):                                                                 # toe lines on the big feet
            paints.append(paint((sx * 0.47 + o * 0.11, 0.82, 0.16), (0.012, 0.1, 0.07), "#E2C9B0", 0.01))
    aqua, aqua_d = "#4CC3BE", "#35A39F"
    jumper = dict(
        name="jumper", kind="knit", col=aqua, over=["torso", "shoulder", "upperarm"], thick=0.06,
        region=[K.box((0, 0, 1.85), (1.8, 1.6, 0.68), 0.05, op="add", k=0.04),
                K.ell((0, 0.05, 2.62), (0.5, 0.5, 0.22), op="sub", k=0.04)]
        + [K.cone((sx * 1.04, 0.05, 1.62), (sx * 1.3, 0.1, 1.0), 0.4, 0.44, op="sub", k=0.04) for sx in (-1, 1)],
        paints=[K.box((0, 0, 1.25), (1.8, 1.6, 0.07), 0.01, op="paint", col=aqua_d, edge=0.012),
                K.ell((0, 0.05, 2.56), (0.66, 0.66, 0.16), op="paint", col=aqua_d, edge=0.012),
                # carrot patch on the chest: orange root, two green leaves
                K.cone((-0.26, 0.62, 2.06), (-0.33, 0.62, 1.52), 0.14, 0.04, op="paint", col="#FF8A2B", edge=0.012),
                K.ell((-0.2, 0.62, 2.24), (0.06, 0.4, 0.13), rot=(0, -25, 0), op="paint", col="#3E9B3A", edge=0.01),
                K.ell((-0.31, 0.62, 2.24), (0.06, 0.4, 0.13), rot=(0, 25, 0), op="paint", col="#3E9B3A", edge=0.01)],
        box=((-1.6, -1.1, 1.0), (1.6, 1.2, 2.7)))
    rigid = [dict(name="nose", pos=(0, 0, 3.25), on_surface=True, lift=-0.02, r=(0.135, 0.08, 0.095), col="#EE7C95",
                  rough=0.3)]
    rigid += [dict(name="tooth_%d" % i, pos=(sx * 0.064, 0, 2.94), on_surface=True, uncut=True, lift=0.012,
                   r=(0.06, 0.03, 0.085), col="#FFFFFA", rough=0.35) for i, sx in enumerate((-1, 1))]
    return dict(role="test: cocoa bunny with a folded ear (busy little gardener, bouncy)", main=cocoa, surface="fur",
                prims=P, paints=paints,
                eyes=dict(x=0.52, z=3.6, r=0.31, iris="#3F8F5A", lash="#3A2218"),
                brow=dict(col="#7A4A34"),
                mouth=dict(z=2.92, W=0.24, H=0.12, D=0.28, curve=0.1),
                rigid=rigid, garments=[jumper])
