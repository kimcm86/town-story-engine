"""Kids-animation style, cast 5 (2026-12-20): one more sculpted animal friend, built by tools/kids_3d.py.

    /opt/blender/blender-gl -b --python tools/kids_3d.py -- sori

  sori  rabbit  warm white with honey-dipped ear tips, one ear up and one ear folded over ("always listening"),
                two little front teeth, pink nose and inner ears, pom tail, big feet,
                sunflower smock with a round lilac collar and a sprout growing in the pocket

Same method and proportions as cast 3 / cast 4 (see kids_3d_cast4.py). The design started as the model trial in
kids_3d_test_fable.py (lilac); the CEO picked it and asked for a white rabbit. Original design: no blue jacket,
no flat minimal face, no x-mouth, no orange dress, no hood, no bow between the ears, no carrot.
"""
import numpy as np

K = None            # the kids_3d module (set by register)


def register(k3d):
    global K
    K = k3d
    return {"sori": sori}


def paint(c, r, col, edge=0.03, alpha=1.0, rot=(0, 0, 0), head=False):
    return K.ell(c, r, rot=rot, op="paint", col=col, edge=edge, alpha=alpha, part="Head" if head else "Torso")


def pbox(c, half, col, edge=0.012, head=False):
    return K.box(c, half, 0.01, op="paint", col=col, edge=edge, part="Head" if head else "Torso")


def sori():
    """Rabbit: warm white, honey ear tips, one tall ear and one folded ear, buck teeth, pom tail, yellow smock."""
    fur, white, pink, honey, shade = "#F6EBDC", "#FFFCF7", "#F7A3BA", "#F1C294", "#EFCFC6"
    P = [K.ell((0, 0.02, 1.5), (0.69, 0.59, 0.8), part="Torso", tag="torso"),
         K.ell((0, 0.14, 1.38), (0.6, 0.55, 0.55), part="Torso", k=0.2, tag="torso"),
         K.ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso"),
         # head: a wide soft skull, a jaw, extra chubby low cheeks, a short round muzzle
         K.ell((0, 0.0, 3.46), (1.07, 0.97, 0.94), part="Head", k=0.1, tag="head"),
         K.ell((0, 0.2, 3.1), (0.95, 0.72, 0.56), part="Head", k=0.25, tag="head"),
         K.ell((0, 0.8, 3.1), (0.43, 0.37, 0.3), part="Head", k=0.22, tag="muzzle")]
    for sx in (-1, 1):
        P.append(K.ell((sx * 0.66, 0.44, 3.0), (0.46, 0.42, 0.39), part="Head", k=0.22, tag="head"))
    # ears: broad and flat. +x stands tall; -x goes up, then folds over to the side like a question mark
    fl = (1, 0.46, 1)
    P += [K.cone((0.4, -0.1, 4.12), (0.56, -0.2, 4.86), 0.2, 0.35, flat=fl, part="Head", k=0.12, tag="ear"),
          K.cone((0.56, -0.2, 4.86), (0.64, -0.24, 5.42), 0.35, 0.18, flat=fl, part="Head", k=0.1, tag="ear"),
          K.cone((-0.4, -0.1, 4.12), (-0.6, -0.2, 4.74), 0.2, 0.33, flat=fl, part="Head", k=0.12, tag="ear"),
          K.cone((-0.62, -0.14, 4.8), (-1.2, 0.14, 4.2), 0.32, 0.2, flat=(1, 0.5, 1), part="Head", k=0.1, tag="ear")]
    P += K.limbs(arm_r=0.225, leg_r=0.33, hand_col=white, foot=(0.33, 0.53, 0.19), foot_col=white) + K.neck(0.38)
    # pom tail: one white ball with a few small ones melted on
    P.append(K.ell((0, -0.76, 1.08), (0.3, 0.28, 0.29), part="Torso", col=white, k=0.06, tag="tail"))
    for (x, y, z) in ((0.16, -0.9, 1.2), (-0.17, -0.9, 1.16), (0.0, -0.98, 0.98), (0.02, -0.82, 1.32)):
        P.append(K.ell((x, y, z), (0.16, 0.16, 0.16), part="Torso", col=white, k=0.05, tag="tail"))
    paints = [paint((0, 0.5, 1.5), (0.44, 0.4, 0.62), white, 0.07),
              paint((0, 1.0, 3.03), (0.55, 0.5, 0.4), white, 0.08, head=True),                 # muzzle
              # honey-dipped ear tips (the ears read against a pale sky), soft warm shade round the eyes
              paint((0.64, -0.24, 5.4), (0.36, 0.3, 0.34), honey, 0.14, 0.88, head=True),
              paint((-1.18, 0.14, 4.22), (0.36, 0.3, 0.34), honey, 0.14, 0.95, head=True)]
    for sx in (-1, 1):
        paints.append(paint((sx * 0.52, 0.9, 3.57), (0.43, 0.4, 0.43), shade, 0.16, 0.42, head=True))
    paints += K.blush(0.86, 0.8, 3.1, "#FF8FA8", 0.55)
    # inner ears (front side only)
    paints += [paint((0.5, 0.0, 4.6), (0.15, 0.16, 0.36), pink, 0.03, head=True, rot=(0, 12, 0)),
               paint((0.6, -0.04, 5.02), (0.19, 0.16, 0.36), pink, 0.03, head=True, rot=(0, 7, 0)),
               paint((-0.52, 0.0, 4.52), (0.15, 0.16, 0.32), pink, 0.03, head=True, rot=(0, -14, 0))]
    for sx in (-1, 1):
        for (x, z) in ((0.25, 3.12), (0.35, 3.03), (0.23, 2.98)):                              # whisker dots
            paints.append(paint((sx * x, 1.12, z), (0.027, 0.2, 0.027), "#D2B29C", 0.008, head=True))
        paints.append(paint((sx * 0.47, 0.3, 0.0), (0.15, 0.22, 0.06), pink, 0.02))            # foot pads
    yellow, band, cream = "#FFCB45", "#A98BE0", "#B79CE8"
    smock = dict(name="smock", kind="cloth", col=yellow, over=["torso", "shoulder"], thick=0.06,
                 region=[K.box((0, 0, 1.78), (0.97, 1.6, 0.76), 0.08, op="add", k=0.04),
                         K.ell((0, 0.1, 2.68), (0.45, 0.47, 0.3), op="sub", k=0.04)],
                 extra_after=[K.box((0, 0.7, 1.38), (0.27, 0.08, 0.15), 0.06, k=0.03),         # pocket
                              K.cone((0, 0.76, 1.5), (0, 0.78, 1.66), 0.035, 0.03, k=0.02)]    # sprout stem, two leaves
                 + [K.cone((0, 0.78, 1.66), (sx * 0.17, 0.8, 1.8), 0.035, 0.095, flat=(1, 0.5, 1), k=0.02)
                    for sx in (-1, 1)],
                 paints=[pbox((0, 0, 1.1), (1.8, 1.6, 0.07), band),
                         pbox((0, 0.82, 1.5), (0.29, 0.2, 0.03), band),
                         K.box((0, 0.8, 1.74), (0.32, 0.062, 0.19), 0.01, op="paint", col="#58B947", edge=0.008)]
                 # round lilac collar: two petals at the front
                 + [paint((sx * 0.3, 0.42, 2.4), (0.34, 0.4, 0.21), cream, 0.012, rot=(0, sx * 16, 0)) for sx in (-1, 1)],
                 box=((-1.3, -1.1, 0.95), (1.3, 1.25, 2.8)))
    rigid = [dict(name="nose", pos=(0, 0, 3.22), on_surface=True, lift=-0.02, r=(0.105, 0.07, 0.075), col="#F2809A",
                  rough=0.3)]
    # front teeth: blender/kids3d.py FaceCtl shows pieces named "tooth_*" only while the mouth is open (review loop 1:
    # on a shut mouth they sat on top of the mouth line)
    rigid += [dict(name="tooth_%d" % i, pos=(sx * 0.056, 0, 2.985), on_surface=True, uncut=True, lift=0.008,
                   r=(0.054, 0.033, 0.066), col="#FFFFFF", rough=0.25) for i, sx in enumerate((-1, 1))]
    rigid += [dict(name="button", pos=(0, 0.6, 2.02), on_surface=True, lift=0.075, r=(0.075, 0.035, 0.075),
                   col="#FF7A5C", part="Torso", rough=0.3)]
    return dict(role="kids cast 5: white rabbit (gentle listener and little gardener; shy first, then hops for joy)", main=fur,
                surface="fur", prims=P, paints=paints,
                eyes=dict(x=0.52, z=3.57, r=0.31, iris="#8C5026", lash="#3A2620"),
                brow=dict(col="#C9A183"),
                mouth=dict(z=2.92, W=0.23, H=0.12, D=0.27, curve=0.1),
                rigid=rigid, garments=[smock])
