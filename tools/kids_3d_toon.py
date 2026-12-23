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
    return {"mellow": mellow2}


def mellow2():
    """mellow, second design (CEO chose look B, 2026-12-23; the first cartoon head read as a bear).
    Capybara = a BOX: flat crown, flat face, and a muzzle that is a deep square block almost as wide as the head,
    its top just under the eyes, nostrils far apart on its top front edge, no nose pad and no pale bear patch.
    Small round ears on the back top corners. The flower sits beside the ear, not on the brow."""
    s = K.mellow()                                           # body, limbs, jumper: the approved ones
    car, light, dark = "#C48D56", "#E2BF94", "#8E5E36"
    P = [q for q in s["prims"] if q.part != "Head"]
    P += [K.box((0, -0.12, 3.46), (0.9, 0.84, 0.7), 0.62, part="Head", k=0.12, tag="head"),        # loaf skull, flat crown
          K.box((0, 0.6, 2.98), (0.66, 0.6, 0.38), 0.3, part="Head", k=0.3, tag="muzzle"),          # deep blunt block, soft joins
          K.ell((0, 0.5, 3.36), (0.3, 0.55, 0.26), part="Head", k=0.3, tag="muzzle"),               # bridge: brow to nose in one line
          K.ell((0, 0.3, 2.9), (0.76, 0.78, 0.36), part="Head", k=0.25, tag="head")]                # soft jaw
    for sx in (-1, 1):
        P += [K.ell((sx * 0.64, -0.56, 4.12), (0.16, 0.11, 0.16), rot=(0, 0, sx * 25), part="Head", col=dark, k=0.1,
                    tag="ear")]
    paints = [q for q in s["paints"] if q.part != "Head"]
    paints.append(K.hpaint((0, 0.9, 2.66), (0.62, 0.62, 0.2), light, 0.14, 0.6))                     # under the chin only
    paints.append(K.hpaint((0, 1.16, 3.3), (0.4, 0.2, 0.1), "#8A5936", 0.08, 0.6))                 # darker top front edge
    paints += K.blush(0.74, 0.6, 3.2, "#F58A7A", 0.4, r=(0.2, 0.4, 0.16))
    for sx in (-1, 1):
        paints.append(K.hpaint((sx * 0.64, -0.48, 4.12), (0.075, 0.1, 0.075), "#F2B7A0", 0.02))          # inner ear
        paints.append(K.hpaint((sx * 0.27, 1.2, 3.27), (0.05, 0.1, 0.04), "#2E1A10", 0.012, rot=(0, sx * 30, 0)))  # nostrils
    rigid = [dict(name="flower", pos=(0.86, -0.3, 3.9), on_surface=True, lift=0.02, r=(1, 1, 1), flower=0.1,
                  col="#FFF6FA", col2="#FFD84D")]
    # the jumper's sleeve was cut by a fat cone that also bit a hole into the side under the arm ("torn"): the
    # sleeve now simply ends round at the elbow
    g = dict(s["garments"][0])
    g["region"] = [q for q in g["region"] if not (q.op == "sub" and abs(0.5 * (q.lo[0] + q.hi[0])) > 0.5)]
    s.update(prims=P, paints=paints, rigid=rigid, garments=[g],
             role="kids cast 3: caramel capybara (calm, wise)",
             eyes=dict(x=0.46, z=3.6, r=0.215, iris="#6A3C18", follow=0.9, flat=0.3),
             brow=dict(col="#7A4E2C", up=1.42, w=0.15, t=0.045),
             mouth=dict(z=2.9, W=0.28, H=0.1, D=0.26, curve=0.08),
             face=dict(lid_drop=27))
    return s
