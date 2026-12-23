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
    """mellow, second design (CEO chose look B, 2026-12-23). Third pass after the coordinator's notes: the loaf
    with a wide low muzzle read as a hippo or a bear from the front.
    Capybara: a LONG head whose muzzle is narrow but DEEP (a tall blunt block, box-like from the side), its top
    running level from between the eyes to the nose with no stop and no bump; nose and nostrils at the very front
    and high; eyes beside the muzzle top, high, turned a little out but both seen from the front; small round ears
    far back; a dry grey-brown coat. Calm open eyes with soft brows (half lids + raised brows read as smug).
    The flower lies on the crown in front of the ear."""
    s = K.mellow()                                           # body, limbs, jumper: the approved ones
    old = dict(car="#C48D56", light="#E2BF94", dark="#8E5E36")
    car, light, dark = "#A98866", "#CDB496", "#74593F"       # drier, greyer brown
    swap = [(K.lin(old[k]), K.lin(v)) for k, v in (("car", car), ("light", light), ("dark", dark))]

    def recol(q):
        if q.col is not None:
            for a, b in swap:
                if np.allclose(q.col, a, atol=1e-4):
                    q.col = b
        return q
    f2 = K.FR.get("face2", {})                               # on his own body (K3D_BODY=1): eyes lower, muzzle narrower
    mhx = f2.get("muzzle_hx", 0.56)
    P = [recol(q) for q in s["prims"] if q.part != "Head"]
    P += [K.ell((0, -0.15, 3.45), (0.88, 0.92, 0.74), part="Head", k=0.1, tag="head"),              # long round skull
          K.box((0, 0.62, 3.08), (mhx, 0.62, 0.46), 0.2, part="Head", k=0.2, tag="muzzle"),        # narrow, DEEP, blunt
          K.ell((0, 0.3, 2.86), (0.66, 0.78, 0.34), part="Head", k=0.25, tag="head")]                # soft jaw
    for sx in (-1, 1):
        P += [K.ell((sx * 0.6, -0.72, 4.0), (0.16, 0.11, 0.16), rot=(0, 0, sx * 25), part="Head", col=dark, k=0.1,
                    tag="ear")]
    paints = [recol(q) for q in s["paints"] if q.part != "Head"]
    paints.append(K.hpaint((0, 0.9, 2.62), (0.56, 0.62, 0.2), light, 0.14, 0.6))                     # under the chin only
    paints.append(K.hpaint((0, 1.26, 3.4), (0.34, 0.14, 0.13), "#5E4636", 0.05, 0.85))              # nose: front, high
    paints += K.blush(0.7, 0.62, 3.12, "#F0907C", 0.36, r=(0.18, 0.4, 0.15))
    for sx in (-1, 1):
        paints.append(K.hpaint((sx * 0.6, -0.64, 4.0), (0.075, 0.1, 0.075), "#E8B5A0", 0.02))            # inner ear
        paints.append(K.hpaint((sx * 0.2, 1.28, 3.4), (0.055, 0.1, 0.045), "#2A1A12", 0.012, rot=(0, sx * 25, 0)))  # nostrils
    rigid = [dict(name="flower", pos=f2.get("flower", (0.5, 0, 4.06)), on_surface=True, lift=0.02, r=(1, 1, 1), flower=0.1,
                  col="#FFF6FA", col2="#FFD84D")]
    # Sleeve (the "torn" side and the arm that came out of the sleeve like a beak when raised): the builder gives a
    # garment vertex to the NEAREST source shape; the underside of the sleeve is nearest to the barrel torso and
    # to the shoulder ball (both "Torso"), so it stayed on the body while the arm turned. Fix here, in the design:
    # the sleeve is its own shape that belongs to the arm (a short puffed sleeve), and the cone that cut the old
    # sleeve end (and bit a hole into the side under the arm) is gone.
    g = dict(s["garments"][0])
    g["region"] = [q for q in g["region"] if not (q.op == "sub" and abs(0.5 * (q.lo[0] + q.hi[0])) > 0.5)]
    g["extra"] = []
    for sx in (-1, 1):
        if K.FR:                                             # his own body: the sleeve follows his shoulder and arm
            lm = K.FR.get("limbs", {})
            sh = np.array([sx * K.fv("sh_x"), 0.0, K.fv("sh_z")])
            el = sh + np.array([sx * lm.get("arm_out", 0.56) * 0.55, 0.03, -0.46]) * (lm.get("arm_len") or 1.08)
            ar = lm.get("arm_r", 0.25)
            g["extra"].append(K.cone(sh + 0.3 * (el - sh), el, ar + 0.09, ar + 0.1, part=K.side(sx) + " Arm", k=0.05))
            continue
        sh = np.array([sx * 0.68, 0.0, 2.2])
        el = sh + np.array([sx * 0.56 * 0.55, 0.03, -0.46])
        g["extra"].append(K.cone(sh + 0.3 * (el - sh), el, 0.34, 0.35, part=K.side(sx) + " Arm", k=0.05))
    s.update(prims=P, paints=paints, rigid=rigid, garments=[g], main=car,
             role="kids cast 3: caramel capybara (calm, wise)",
             eyes=dict(x=f2.get("eye_x", 0.6), z=f2.get("eye_z", 3.68), r=0.2, iris="#5A3A20", follow=0.9, flat=0.34),
             brow=dict(col="#6A4E38", up=1.3, w=0.13, t=0.04),
             mouth=dict(z=2.86, W=0.26, H=0.1, D=0.26, curve=0.08),
             face=dict(lid_drop=19))
    return s
