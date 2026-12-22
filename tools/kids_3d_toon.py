"""Cartoon-look variants of friends whose SHAPE changes in the cartoon looks (toon3d / toon2d). 2026-12-22.

    KIDS3D_EXTRA=kids_3d_toon blender -b --python tools/kids_3d.py -- mellow_toon

Output: assets/avatars_classic/<name>_toon/ beside the approved <name>/ (which is not touched). The renderer uses
the _toon folder only when the look has "toon" (bounce/render/blender_render.py); every other look shows the
approved friend.

mellow_toon (CEO 2026-12-22: "aren't the eyes set too high?"; he read as a horse, not a capybara):
  a capybara is a BLOCK: a deep, square, blunt head that is almost as tall at the nose as at the brow.
  The approved head is a round skull with a long snout pushed out of it, eyes high on the skull: a horse.
  Here: the skull and the muzzle are one deep rounded block, the muzzle short, wide and low with a flat blunt
  front; the eyes sit on the FRONT of the face at about mid height, bigger, both seen from the front; small
  round ears high on the head and melted into it (thicker, no blade edge); nose pad and nostrils on the upper
  front of the block. Sleepy lids, caramel colours, moss-green jumper and the daisy stay.
"""
import numpy as np

K = None


def register(k3d):
    global K
    K = k3d
    return {"mellow_toon": mellow_toon}


def mellow_toon():
    s = K.mellow()                                           # body, limbs, jumper, flower: the approved ones
    car, light, dark = "#C48D56", "#E2BF94", "#8E5E36"
    P = [q for q in s["prims"] if q.part != "Head"]
    P += [K.ell((0, -0.08, 3.44), (0.98, 0.9, 0.8), part="Head", k=0.1, tag="head"),               # deep skull
          K.box((0, 0.42, 3.16), (0.5, 0.56, 0.44), 0.3, part="Head", k=0.16, tag="muzzle"),       # short blunt block
          K.ell((0, 0.2, 2.96), (0.78, 0.74, 0.4), part="Head", k=0.3, tag="head")]                 # soft jaw
    for sx in (-1, 1):
        P += [K.ell((sx * 0.6, 0.3, 3.04), (0.4, 0.42, 0.36), part="Head", k=0.24, tag="head"),      # cheeks
              K.ell((sx * 0.62, -0.3, 4.08), (0.21, 0.15, 0.2), rot=(0, 0, sx * 20), part="Head", col=dark, k=0.12,
                    tag="ear")]
    paints = [q for q in s["paints"] if q.part != "Head"]
    paints.append(K.hpaint((0, 0.8, 2.86), (0.62, 0.6, 0.34), light, 0.14, 0.75))                    # pale chin
    paints.append(K.hpaint((0, 0.98, 3.4), (0.26, 0.2, 0.15), "#7A4E33", 0.03, 0.95))                # nose pad
    paints += K.blush(0.82, 0.6, 3.14, "#F58A7A", 0.4, r=(0.2, 0.3, 0.13))
    for sx in (-1, 1):
        paints.append(K.hpaint((sx * 0.62, -0.2, 4.08), (0.1, 0.1, 0.1), "#F2B7A0", 0.02))           # inner ear
        paints.append(K.hpaint((sx * 0.11, 1.0, 3.42), (0.04, 0.1, 0.05), "#2E1A10", 0.015))          # nostrils
    rigid = [dict(name="flower", pos=(0.46, 0, 4.0), on_surface=True, lift=0.02, r=(1, 1, 1), flower=0.1,
                  col="#FFF6FA", col2="#FFD84D")]
    s.update(prims=P, paints=paints, rigid=rigid,
             role="cartoon-look variant of mellow: capybara block head, eyes mid-face and forward",
             eyes=dict(x=0.47, z=3.56, r=0.215, iris="#6A3C18", follow=0.9, flat=0.3),
             brow=dict(col="#7A4E2C", up=1.42, w=0.15, t=0.045),
             mouth=dict(z=2.92, W=0.28, H=0.1, D=0.26, curve=0.08),
             face=dict(lid_drop=20))
    return s
