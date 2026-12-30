"""Kids-animation style, cast 4 (2026-12-20): ten more sculpted animal friends, built by tools/kids_3d.py.

    /opt/blender/blender-gl -b --python tools/kids_3d.py -- tali miso pipo tori bomi tavi wobi pado somi duru

Same method, proportions, eye style and materials as cast 3 (moko, lolo, mellow, nubi): one continuous
distance-field body on the six R6 joints, real eyes with lids, a mouth cavity with shape keys, fur/skin/cloth
shaders, one outfit each. This file only holds the ten designs; kids_3d.py calls register() and adds them to CAST.

  tali  giraffe   sand yellow, chestnut patches, a long neck that bends with the head, teal dotted dress + neckerchief
  miso  cat       slate tuxedo cat with white muzzle, chest and socks, sunflower vest
  pipo  chick     pale lemon, small pointed orange beak, one soft head curl, coral romper, blue backpack
  tori  hedgehog  cream face and tummy, long snout, brown spines round the face and down the back, tan limbs, mint shirt + raspberry apron
  bomi  elephant  periwinkle blue, raised trunk, big pink-lined ears, striped tee + tangerine shorts
  tavi  fox       orange, long white muzzle and chin, big white tail tip, dark socks, navy hoodie
  wobi  owl       plum with a cream face disc, ear tufts, wings, apricot knitted vest + yellow bow tie
  pado  frog      lime green, eyes on top of the head, wide mouth, plain sky-blue vest with a lily-pad pocket
  somi  lamb      white wool cloud around a peach face, droopy ears, lavender capelet + ribbon
  duru  turtle    olive skin, honey shell with a caramel rim and a cream flower of scutes, open blue vest

CEO changes 2026-12-21: the koala (hodu) left the cast (its design stays below, in ARCHIVED, and its files stay in
assets/avatars_classic/hodu); the turtle duru joined; tali, pipo, tori, bomi, wobi and somi got real outfits.
All designs are original (see studio/reviews/character-cast4.md).
"""
import os
import math

import numpy as np

K = None            # the kids_3d module (set by register)


def register(k3d):
    global K
    K = k3d
    return {"tali": tali, "miso": miso, "pipo": pipo, "tori": tori, "bomi": bomi, "tavi": tavi, "wobi": wobi,
            "pado": pado, "somi": somi, "duru": duru}


def archived():
    """Designs that left the cast (not built by default, not in CAST). To rebuild one for an old picture:
    KIDS3D_ARCHIVED=1 blender -b --python tools/kids_3d.py -- hodu"""
    return {"hodu": hodu}


# ------------------------------------------------------------------ shared pieces

def torso(w=0.7, d=0.6, h=0.8, col=None):
    return [K.ell((0, 0.02, 1.5), (w, d, h), part="Torso", tag="torso", col=col),
            K.ell((0, 0.14, 1.38), (w - 0.1, d - 0.05, 0.55), part="Torso", k=0.2, tag="torso", col=col),
            K.ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso", col=col)]


def skull(w=1.1, d=0.98, h=0.95, z=3.46, jaw=(0.95, 0.72, 0.56), cheek=0.42):
    """A wide soft skull, a jaw under it and chubby cheeks (the cast 3 head)."""
    P = [K.ell((0, 0.0, z), (w, d, h), part="Head", k=0.1, tag="head"),
         K.ell((0, 0.2, z - 0.36), jaw, part="Head", k=0.25, tag="head")]
    if cheek:
        for sx in (-1, 1):
            P.append(K.ell((sx * 0.62, 0.45, z - 0.44), (cheek, cheek - 0.02, cheek - 0.06), part="Head", k=0.22,
                           tag="head"))
    return P


def limbs(wing=False, leg_col=None, arm_col=None, shoulder_col=None, **kw):
    """kids_3d.limbs with a few extras: wings (flat hand, no thumb), own colours for arms / legs / shoulders."""
    L = K.limbs(**kw)
    out, seen = [], 0
    for q in L:
        if q.tag == "finger" and wing:          # wings have no fingers
            continue
        if q.tag == "hand":
            seen += 1
            if wing and seen % 2 == 0:          # the second 'hand' shape of each side is the thumb
                continue
        if q.tag == "leg" and leg_col:
            q.col = K.lin(leg_col)
        if q.tag in ("upperarm", "forearm") and arm_col:
            q.col = K.lin(arm_col)
        if q.tag == "shoulder" and shoulder_col:
            q.col = K.lin(shoulder_col)
        out.append(q)
    return out


def paint(c, r, col, edge=0.03, alpha=1.0, rot=(0, 0, 0), head=False):
    return K.ell(c, r, rot=rot, op="paint", col=col, edge=edge, alpha=alpha, part="Head" if head else "Torso")


def pbox(c, half, col, edge=0.012, head=False):
    return K.box(c, half, 0.01, op="paint", col=col, edge=edge, part="Head" if head else "Torso")


def fib(n):
    """n directions spread evenly over the sphere."""
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.399963
        out.append(np.array([r * math.cos(a), r * math.sin(a), z]))
    return out


def on_ell(c, r, n, f=1.0):
    """The point of the ellipsoid (centre c, radii r) in direction n, times f."""
    n = np.asarray(n, float)
    return np.asarray(c, float) + n * f / math.sqrt(float(((n / np.asarray(r, float)) ** 2).sum()))


def sleeve_cuts(top=1.56, x0=1.08, x1=1.3, r0=0.3, r1=0.34):
    """Cuts a sleeve off below the elbow (kept clear of the side of the body, or it bites a hole under the arm)."""
    return [K.cone((sx * x0, 0.05, top), (sx * x1, 0.1, 1.0), r0, r1, op="sub", k=0.04) for sx in (-1, 1)]


# ------------------------------------------------------------------ the ten friends

def tp(p):
    """A tail point drawn for the shared body -> this friend's own body (K.bp; unchanged on the shared body)."""
    return tuple(K.bp(p)) if K.FR else p


def whiskers(rows, col, thick=0.042):
    """Whiskers (2026-12-24, CEO wish for miso and tavi; CEO: the first ones were "too thick"): three fine strokes on
    each cheek, outside the mouth corners and below the eyes, fanned a little. Each lies along the cheek and stands
    off the face toward the tip (a straight stick from the cheek dived into the head and vanished): evenly thin, a fine tapered tip, a gentle upward curve. Fixed to the head.
    rows: (root x, root z, length, tip up in degrees). K3D_WHISK = thickness as a share of the first build (0.042); CEO chose 30 %."""
    th = thick * float(os.environ.get("K3D_WHISK", 0.30))
    out = []
    for sx in (-1, 1):
        for i, (x, z, ln, up) in enumerate(rows):
            out.append(dict(name="whisker_%s%d" % ("L" if sx > 0 else "R", i), pos=(sx * x, 0, z), on_surface=True,
                            lift=0.0, r=(ln / 2, th, th), up=up, hair=(sx, 0.08),
                            col=col, gloss=False, kind="skin"))
    return out


def tali():
    """Giraffe: the neck is part of the head joint, so it bends from the shoulders like a real neck."""
    sand, patch, cream, hoof, pink = "#F6CC78", "#C4803F", "#FCE9C2", "#8A5A36", "#F7B7A3"
    P = K.torso_of(torso(0.66, 0.58))
    nr_ = K.FR.get("neck_r", (0.42, 0.4, 0.34, 0.31))                 # her own body: a finer neck
    P += [K.cone(K.bp((0, 0.0, 2.2)), K.bp((0, 0.02, 2.62)), nr_[0], nr_[1], part="Torso", k=0.15, tag="neck"),
          K.cone((0, 0.0, 2.45), (0, 0.1, 3.62), nr_[2], nr_[3], part="Head", k=0.12, tag="neck"),
          K.ell((0, 0.12, 4.14), (1.0, 0.9, 0.84), part="Head", k=0.12, tag="head"),
          K.ell((0, 0.3, 3.84), (0.8, 0.66, 0.5), part="Head", k=0.25, tag="head"),
          K.ell((0, 0.84, 3.78), (0.56, 0.5, 0.38), part="Head", k=0.22, tag="muzzle")]
    for sx in (-1, 1):
        P += [K.ell((sx * 0.56, 0.5, 3.78), (0.36, 0.36, 0.32), part="Head", k=0.22, tag="head"),
              K.cone((sx * 0.3, 0.02, 4.82), (sx * 0.37, -0.02, 5.20), 0.1, 0.085, part="Head", k=0.06, tag="horn"),
              K.ell((sx * 0.375, -0.02, 5.26), (0.145, 0.145, 0.13), part="Head", col=patch, k=0.03, tag="horn"),
              K.ell((sx * 1.04, -0.05, 4.52), (0.36, 0.11, 0.19), rot=(0, -sx * 18, 0), part="Head", k=0.1, tag="ear")]
    # mane (2026-12-23): a short upright brush down the back of the neck (it was a row of beads like a rope)
    if K.FR.get("mane"):
        # her own body (2026-12-23): a rounded brush that follows the back of the neck, fullest behind the head and
        # thinning away to nothing at the shoulders (the slab below stopped with a square end)
        MN = [((0, -0.17, 3.84), 0.1), ((0, -0.24, 3.5), 0.17), ((0, -0.27, 3.1), 0.15), ((0, -0.3, 2.7), 0.1),
              ((0, -0.3, 2.42), 0.03)]
        for (a_, ra), (b_, rb) in zip(MN[:-1], MN[1:]):
            P.append(K.cone(a_, b_, ra, rb, flat=(0.42, 1, 1), part="Head", col=patch, k=0.05, tag="mane"))
    else:
        P.append(K.cone((0, -0.33, 2.74), (0, -0.31, 3.86), 0.16, 0.15, flat=(0.42, 1, 1), part="Head", col=patch,
                        k=0.05, tag="mane"))
    # tail (2026-12-23): a thin stem out of the back of the dress that hangs down to a dark tuft
    TT = [(0, -0.3, 1.4), (0, -0.78, 1.42), (0.02, -1.06, 1.32), (0.05, -1.2, 1.08), (0.08, -1.24, 0.82)]
    tm_ = np.array(K.FR.get("tail_move", (0.0, 0.0, 0.0)))            # her own body: the tail root follows the hips
    tuft_, trot_ = np.array((0.09, -1.25, 0.66)) + tm_, (6, 0, 0)
    if K.FR:
        TT = [tuple(np.array(p_) + tm_) for p_ in TT]
    if K.FR.get("tail_side"):      # her own body: the tail swings out to one side and the tuft turns up (it hung between the legs)
        TT = [tuple(np.array(p_) + tm_) for p_ in ((0, -0.3, 1.4), (0.1, -0.7, 1.36), (0.4, -0.93, 1.2), (0.7, -0.98, 1.2),
                                                    (0.9, -0.95, 1.42))]
        tuft_, trot_ = np.array((0.96, -0.94, 1.58)) + tm_, (0, 20, 0)
    P += [K.tube(TT, (0.1, 0.085, 0.07, 0.06, 0.055), part="Torso", k=0.06, tag="tail", name="Tail", t0=0.3),
          K.ell(tuft_, (0.12, 0.13, 0.2), rot=trot_, part="Torso", col=patch, k=0.05,
                tag="tail")]
    P[-1].flap_of = "Tail"
    P += limbs(arm_r=0.215, leg_r=0.3, foot=(0.29, 0.4, 0.19), foot_col=hoof)
    paints = [paint((0, 0.55, 1.4), (0.46, 0.4, 0.56), cream, 0.08, 0.9),
              paint((0, 1.0, 3.74), (0.62, 0.5, 0.42), cream, 0.15, 0.95, head=True)]     # soft cream muzzle (edge 0.1: its top edge was bumpy under the eyes)
    for (x, y, z, r) in ((0.55, 0.25, 1.95, 0.22), (-0.6, 0.05, 1.55, 0.2), (0.3, -0.5, 1.6, 0.26), (-0.3, -0.5, 2.05, 0.2),
                         (0.62, -0.2, 1.15, 0.2), (-0.35, -0.45, 1.1, 0.2), (0.0, -0.6, 1.25, 0.15),
                         (1.0, 0.0, 1.85, 0.15), (-1.02, 0.0, 1.8, 0.16), (-0.5, 0.1, 0.6, 0.15), (0.48, -0.15, 0.55, 0.15)):
        paints.append(paint((x, y, z), (r, r, r), patch, 0.025))
    for (x, y, z, r) in ((0.3, 0.2, 2.86, 0.16), (-0.3, -0.05, 3.1, 0.17), (0.12, -0.3, 2.85, 0.15), (-0.2, 0.28, 3.3, 0.13),
                         (0.3, -0.15, 3.32, 0.14), (0.7, -0.45, 4.42, 0.26), (-0.55, -0.6, 4.12, 0.24), (0.0, -0.8, 4.47, 0.24),
                         (-0.75, -0.15, 4.62, 0.17), (0.1, -0.3, 4.94, 0.2), (0.5, -0.7, 3.82, 0.2), (-0.2, -0.75, 3.72, 0.15),
                         (0.05, 0.3, 3.05, 0.12), (-0.28, 0.1, 3.52, 0.12), (0.25, 0.22, 3.5, 0.1)):
        paints.append(paint((x, y, z), (r, r, r), patch, 0.025, head=True))
    paints += K.blush(0.8, 0.82, 3.86, "#FF8FA0", 0.45)
    for sx in (-1, 1):
        paints += [paint((sx * 1.06, 0.06, 4.52), (0.24, 0.1, 0.11), pink, 0.02, head=True, rot=(0, -sx * 18, 0)),
                   paint((sx * 0.18, 1.2, 3.98), (0.045, 0.1, 0.04), "#9A6A3E", 0.015, head=True)]
    teal = "#2FA7A0"
    kerchief = dict(name="kerchief", kind="cloth", col=teal, over=[], vox=0.03,
                    extra=[K.torus((0, 0.02, 2.5), 0.45, 0.13, rot=(-8, 0, 0), scale=(1.0, 0.95, 0.9), k=0.0),
                           K.cone((0, 0.5, 2.42), (0, 0.6, 1.96), 0.3, 0.05, flat=(1, 0.4, 1), k=0.08)],
                    paints=[paint((x, 0.62, z), (0.055, 0.3, 0.055), "#FFFDF2", 0.01)
                            for (x, z) in ((-0.14, 2.42), (0.14, 2.42), (0.0, 2.24), (-0.28, 2.58), (0.28, 2.58), (0.0, 2.6),
                                           (0.0, 2.04))])
    # CEO loop (2026-12-21): a real outfit. A teal dress with white dots (the kerchief stays: it hides the neck seam)
    dots = [(x, y, z) for z, n, o in ((1.9, 8, 0.0), (1.55, 9, 0.5), (1.22, 10, 0.0))
            for (x, y) in [(math.sin((i + o) * 2 * math.pi / n), math.cos((i + o) * 2 * math.pi / n)) for i in range(n)]]
    cl_ = K.FR.get("cloth", {})                    # her own body: a straighter, slightly shorter dress
    dress = dict(name="dress", kind="cloth", col=teal, over=["torso", "shoulder"], thick=0.05,
                 skirt_legs=cl_.get("skirt_legs", 0.3), skirt_sym=cl_.get("skirt_sym"), hide_skin=cl_.get("hide_skin"),
                 extra=[K.cone((0, 0.02, 1.75), (0, 0.02, 1.0 + cl_.get("hem", 0)), 0.6, cl_.get("flare", 0.96), k=0.25)],
                 region=[K.box((0, 0, 1.8 + 0.5 * cl_.get("hem", 0)), (0.93, 1.6, 0.85 - 0.5 * cl_.get("hem", 0)), 0.05,
                               op="add", k=0.04),
                         K.ell((0, 0.03, 2.62), (0.5, 0.5, 0.3), op="sub", k=0.04),
                         K.tube(TT, (0.09, 0.075, 0.06, 0.05, 0.045), op="sub", k=0.0)],        # closes on the tail
                 paints=[pbox((0, 0, 1.02 + cl_.get("hem", 0)), (1.6, 1.6, 0.06), "#FFFDF2")]
                 + [K.cone((x * 0.3, y * 0.3, z), (x * 1.3, y * 1.3, z), 0.075, 0.075, op="paint", col="#FFFDF2",
                           edge=0.012, part="Torso") for (x, y, z) in dots],
                 box=((-1.3, -1.3, 0.8), (1.3, 1.3, 2.7)))
    dress["region"][2].own = bool(K.FR)            # the tail hole is already at her own tail
    return dict(role="kids cast 4: sand-yellow giraffe (gentle, tall helper)", main=sand, surface="fur", prims=P,
                paints=paints, head_scale=1.2,
                eyes=dict(x=0.51, z=4.36, r=0.27, iris="#7A4A22", lash="#3A2416"),
                brow=dict(col="#B37A3A"),
                mouth=dict(z=3.6, W=0.3, H=0.11, D=0.28, curve=0.1),
                garments=[dress, kerchief])


def miso():
    """Tuxedo cat: slate fur, white muzzle / blaze / chest / socks / tail tip, pointed ears, long curled tail."""
    slate, white, pink = "#4A5268", "#FDFBF6", "#F4A9B8"
    P = K.torso_of(torso(0.68, 0.58)) + skull(1.08, 0.96, 0.94)
    P.append(K.ell((0, 0.78, 3.08), (0.42, 0.36, 0.3), part="Head", k=0.22, tag="muzzle"))
    for sx in (-1, 1):
        P.append(K.cone((sx * 0.62, -0.05, 4.02), (sx * 0.88, -0.1, 4.7), 0.36, 0.08, flat=(1, 0.5, 1), part="Head",
                        k=0.1, tag="ear"))
    P += limbs(hand_col=white, foot_col=white) + K.neck(0.38)
    P += [K.cone(tp((0, -0.5, 1.0)), tp((0, -1.0, 0.9)), 0.15, 0.14, part="Torso", k=0.1, tag="tail"),
          K.cone(tp((0, -1.0, 0.9)), tp((0, -1.32, 1.35)), 0.14, 0.13, part="Torso", k=0.06, tag="tail"),
          K.cone(tp((0, -1.32, 1.35)), tp((0, -1.24, 1.9)), 0.13, 0.12, part="Torso", k=0.06, tag="tail"),
          K.ell(tp((0, -1.22, 2.0)), (0.145, 0.145, 0.16), part="Torso", col=white, k=0.04, tag="tail")]
    paints = [paint((0, 0.5, 1.6), (0.42, 0.4, 0.62), white, 0.06),
              paint((0, 1.0, 3.02), (0.56, 0.5, 0.4), white, 0.08, head=True),
              paint((0, 0.95, 3.5), (0.15, 0.5, 0.5), white, 0.06, head=True)]
    paints += K.blush(0.84, 0.82, 3.1, "#FF8FA8", 0.6)
    for sx in (-1, 1):
        paints.append(paint((sx * 0.74, 0.12, 4.28), (0.17, 0.12, 0.27), pink, 0.03, head=True))
        # whisker dots: only on the classic model. Own body: none, the muzzle is plain cream (CEO, 2026-12-25; before
        # that the third dot lay on the mouth corner of the hinged mouth and smeared as the mouth opened)
        for (x, z) in (() if K.FR else ((0.24, 3.1), (0.34, 3.02), (0.22, 2.98))):
            paints.append(paint((sx * x, 1.12, z), (0.028, 0.2, 0.028), "#8A8FA3", 0.008, head=True))
    yellow = "#FFCB3D"
    vest = dict(name="vest", kind="cloth", col=yellow, over=["torso", "shoulder"], thick=0.06,
                region=[K.box((0, 0, 1.85), (0.95, 1.6, 0.72), 0.08, op="add", k=0.04),
                        K.ell((0, 0.1, 2.68), (0.44, 0.46, 0.3), op="sub", k=0.04)],
                extra_after=[K.box((0.32, 0.6, 1.42), (0.17, 0.08, 0.12), 0.05, k=0.03)],
                paints=[pbox((0, 0.6, 1.8), (0.022, 0.7, 0.9), "#D99A16"),
                        pbox((0, 0, 1.16), (1.6, 1.6, 0.055), "#F2B21E"),
                        pbox((0.32, 0.72, 1.52), (0.19, 0.2, 0.03), "#F2B21E")],
                box=((-1.3, -1.1, 1.0), (1.3, 1.2, 2.7)))
    rigid = [dict(name="nose", pos=(0, 0, 3.2), on_surface=True, lift=-0.02, r=(0.1, 0.07, 0.07), col="#F28BA0",
                  rough=0.3)]
    rigid += [dict(name="vest_button_%d" % i, pos=(0.13, 0.6, z), on_surface=True, lift=0.075, r=(0.065, 0.03, 0.065),
                   col="#FFFDF2", part="Torso", rough=0.3) for i, z in enumerate((2.05, 1.7))]
    if K.FR:
        rigid += whiskers(((0.5, 3.13, 0.56, 12), (0.52, 3.03, 0.62, 0), (0.5, 2.94, 0.52, -14)), white)
    return dict(role="kids cast 4: tuxedo cat (clever, a little shy)", main=slate, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.52, z=3.56, r=0.31, iris="#6DBB3C", lash="#1E2230"),
                brow=dict(col="#9AA1B8"),
                mouth=dict(z=2.93, W=0.24, H=0.12, D=0.28, curve=0.1),
                rigid=rigid, garments=[vest])


def pipo():
    """Chick: round and lemon yellow, an orange beak that opens (it is the mouth), feather tuft, wings, thin legs."""
    # review loop 1: paler lemon (away from tali's sand yellow), a small pointed beak, one soft curl + a short one
    yellow, orange, tuft, light = "#FFF38C", "#FF9838", "#FFE352", "#FFFCE2"
    P = K.torso_of([K.ell((0, 0.02, 1.48), (0.76, 0.68, 0.8), part="Torso", tag="torso"),
                    K.ell((0, 0.16, 1.34), (0.66, 0.6, 0.56), part="Torso", k=0.2, tag="torso"),
                    K.ell((0, 0.0, 2.2), (0.5, 0.42, 0.42), part="Torso", k=0.25, tag="torso")])
    P += skull(1.06, 0.98, 0.96, z=3.44, jaw=(0.95, 0.74, 0.56))
    # own body + hinged beak: the tip sits 0.04 higher and the lip line 0.02 lower, so the tip belongs to the upper
    # beak (with the old numbers the tear ran above the tip and the lower beak stood out 0.15 past the upper one)
    tipz, lipz = (3.08, 3.05) if K.FR else (3.04, 3.07)
    P.append(K.cone((0, 0.86, 3.13), (0, 1.36, tipz), 0.2, 0.03, flat=(1, 1, 0.82), part="Head", col=orange, k=0.04,
                    tag="muzzle"))
    curl = [((0.02, -0.05, 4.28), 0.18), ((0.05, -0.1, 4.56), 0.16), ((0.22, -0.12, 4.74), 0.13), ((0.42, -0.1, 4.66), 0.08)]
    for (a, ra), (b, rb) in zip(curl, curl[1:]):
        P.append(K.cone(a, b, ra, rb, part="Head", col=tuft, k=0.05, tag="tuft"))
    P.append(K.cone((-0.12, -0.05, 4.28), (-0.3, -0.1, 4.5), 0.14, 0.07, part="Head", col=tuft, k=0.05, tag="tuft"))
    P += limbs(wing=True, leg_col=orange, arm_r=0.22, leg_r=0.2, hand=(0.19, 0.3, 0.3), foot=(0.3, 0.42, 0.16),
               toes=3, foot_col=orange, toe_col=orange) + K.neck(0.38)
    P.append(K.cone(tp((0, -0.55, 1.0)), tp((0, -0.95, 1.26)), 0.2, 0.07, part="Torso", k=0.1, tag="tail"))
    paints = [paint((0, 0.55, 1.4), (0.5, 0.42, 0.58), light, 0.08, 0.85)]
    paints += K.blush(0.84, 0.82, 3.1, "#FF8A70", 0.5)
    blue = "#3D8FE0"
    # CEO loop (2026-12-21): a real outfit. A sleeveless coral romper with a white collar and pocket
    coral = "#FF7A62"
    romper = dict(name="romper", kind="cloth", col=coral, over=["torso"], thick=0.05,
                  region=[K.box((0, 0, 1.52), (1.2, 1.2, 0.8), 0.1, op="add", k=0.04),
                          K.ell((0, 0.08, 2.64), (0.45, 0.47, 0.3), op="sub", k=0.04)],
                  extra_after=[K.box((0, 0.74, 1.3), (0.22, 0.08, 0.13), 0.05, k=0.03)],
                  paints=[pbox((0, 0, 0.78), (1.4, 1.4, 0.07), "#E85F4A"),
                          pbox((0, 0.86, 1.3), (0.24, 0.2, 0.15), "#FFFDF2")]
                  + [paint((sx * 0.27, 0.4, 2.36), (0.3, 0.4, 0.19), "#FFFDF2", 0.012, rot=(0, sx * 16, 0)) for sx in (-1, 1)],
                  box=((-1.2, -1.1, 0.6), (1.2, 1.2, 2.75)))
    backpack = dict(name="backpack", kind="cloth", col=blue, over=["torso", "shoulder"], thick=0.095,
                    region=[K.union(K.box((0.34, 0, 2.0), (0.08, 1.3, 0.8), 0.03), K.box((-0.34, 0, 2.0), (0.08, 1.3, 0.8), 0.03),
                                    k=0.02, op="add"),
                            K.box((0, 0, 0.95), (1.5, 1.5, 0.3), 0.02, op="sub", k=0.03)],
                    extra_after=[K.box((0, -0.8, 1.85), (0.44, 0.25, 0.44), 0.16, k=0.04),
                                 K.box((0, -1.03, 1.7), (0.27, 0.08, 0.18), 0.06, k=0.03)],
                    paints=[pbox((0, -1.1, 1.7), (0.29, 0.12, 0.2), "#7FC0F5"),
                            pbox((0, -0.8, 2.12), (0.6, 0.4, 0.03), "#2A6FBF")],
                    box=((-1.2, -1.3, 1.1), (1.2, 1.0, 2.75)))
    return dict(role="kids cast 4: lemon chick (tiny, brave, loud)", main=yellow, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.52, z=3.58, r=0.3, iris="#4A2E1C", lash="#5A3A12"),
                brow=dict(col="#D9B02A"),
                mouth=dict(z=lipz, W=0.13, H=0.06, D=0.2, curve=0.03,
                           # the beak is thin: a shallow pocket and a thin tongue, or the floor comes out under it
                           hinge=dict(hinge=(0.0, 3.44), down=0.03, up=0.05, tongue=(0.52, 0.12, 0.02))),
                mouth_col="#B33A2A", line_col="#B4561A",
                garments=[romper, backpack])


def tori():
    """Hedgehog: cream face and tummy; a hood of soft, chunky brown spines over the head and down the back."""
    # review loop 1 (it read as a human baby): a longer pointed snout with a big nose, spines that go on round the
    # face edge (a ruff, not a fringe), light-brown arms and legs
    cream, spine, paw, limb = "#F5DFC3", "#7E5840", "#A97F60", "#C69A78"
    P = K.torso_of(torso(0.7, 0.6)) + skull(1.04, 0.95, 0.93)
    sn = 0.1 if K.FR else 0.0                        # own body: the snout a touch shorter, so food in the hand reaches the mouth
    P += [K.ell((0, 0.9 - sn / 2, 3.08), (0.4, 0.7 - sn / 2, 0.32), part="Head", k=0.22, tag="muzzle"),
          K.ell((0, 1.5 - sn, 3.19), (0.18, 0.17, 0.16), part="Head", k=0.1, tag="muzzle")]
    # the spines are their own mesh (a "garment") with a matte material: on fur, the fuzz rim light turned every
    # spine that points at the camera into a pale ring
    hc, hr = (0, -0.3, 3.56), (1.2, 0.95, 1.02)
    S, tips = [K.ell(hc, hr, part="Head", k=0.08),
               K.ell((0, -0.12, 3.12), (1.2, 0.72, 0.66), part="Head", k=0.1)], []          # the ruff behind the cheeks
    for i, n in enumerate(fib(86)):
        if K.FR and i == 51:                         # own body: it sat on a spine of the face ring (a double bump from the
            n = np.array([-0.9771, -0.16, -0.14])    # side); moved back into the empty patch beside it
        if K.FR and i == 55:                         # the same on the other side of the head
            n = np.array([0.9114, -0.18, -0.37])
        if n[1] < 0.2 and n[2] > -0.42:
            tip = on_ell(hc, hr, n, 1.0) + n * 0.3
            S.append(K.cone(on_ell(hc, hr, n, 0.82), tip, 0.2, 0.05, part="Head", k=0.05))
            tips.append(paint(tip, (0.13, 0.13, 0.13), "#D9B48C", 0.05, head=True))
    for i in range(15):                              # a ring of spines round the face, leaning forward (not at the ears)
        a = math.radians(-133 + i * 19)
        if 62 < abs(math.degrees(a)) < 88:
            continue
        if K.FR and abs(i - 7) == 7:                 # own body: the lowest two came through the jaw as two loose dots,
            continue                                 # and the low ones point outward, not into the cheek
        t = math.radians(6 if K.FR and abs(math.degrees(a)) > 88 else 24)
        n = np.array([math.sin(a) * math.cos(t), math.sin(t), math.cos(a) * math.cos(t)])
        tip = on_ell(hc, hr, n, 1.0) + n * 0.3
        S.append(K.cone(on_ell(hc, hr, n, 0.8), tip, 0.2, 0.05, part="Head", k=0.05))
        tips.append(paint(tip, (0.13, 0.13, 0.13), "#D9B48C", 0.05, head=True))
    bc, br = ((0, -0.28, 1.5), (0.8, 0.6, 0.92)) if K.FR else ((0, -0.28, 1.55), (0.8, 0.6, 0.86))
    S.append(K.ell(bc, br, part="Torso", k=0.1))
    for n in fib(64):
        if n[1] < -0.22 and -0.8 < n[2] < 0.6:
            tip = on_ell(bc, br, n, 1.0) + n * 0.27
            S.append(K.cone(on_ell(bc, br, n, 0.8), tip, 0.2, 0.05, part="Torso", k=0.05))
            tips.append(paint(tip, (0.16, 0.16, 0.16), "#D9B48C", 0.06))
    spines = dict(name="spines", kind="spine", col=spine, over=[], vox=0.024, extra=S, paints=tips)
    for sx in (-1, 1):
        P.append(K.ell((sx * 0.99, 0.3, 3.78), (0.2, 0.12, 0.2), part="Head", col=paw, k=0.06, tag="ear"))
    P += limbs(hand_col=paw, foot_col=paw, arm_col=limb, leg_col=limb,
               shoulder_col=cream if K.FR else limb)      # (own body: brown shoulder skin showed as two slits at the collar)
    P += K.neck(0.38)
    paints = [paint((0, 0.55, 1.4), (0.5, 0.42, 0.6), "#FFF3E0", 0.08, 0.9)]
    paints += K.blush(0.84, 0.8, 3.12, "#FF8FA0", 0.5)
    for sx in (-1, 1):
        paints.append(paint((sx * 1.0, 0.4, 3.78), (0.1, 0.1, 0.1), "#F2B7A0", 0.02, head=True))
    berry = "#D9537F"
    # CEO loop (2026-12-21): a real outfit. A mint shirt with sleeves under the apron
    mint = "#9FDDC6"
    shirt = dict(name="shirt", kind="cloth", col=mint, over=["torso", "shoulder", "upperarm"], thick=0.045,
                 region=[K.box((0, 0, 1.6), (1.8, 1.6, 0.86), 0.05, op="add", k=0.04),
                         K.ell((0, 0.05, 2.64), (0.47, 0.47, 0.2), op="sub", k=0.04)] + sleeve_cuts(x0=1.12, x1=1.34),
                 paints=[pbox((0, 0, 0.8), (1.8, 1.6, 0.06), "#74C7AB")],
                 box=((-1.6, -1.1, 0.55), (1.6, 1.2, 2.8)))
    sy, sh_ = (0.42, 0.48) if K.FR else (0.3, 0.6)   # own body: the straps end on the shoulders (a red speck showed at the back collar)
    apron = dict(name="apron", kind="cloth", col=berry, over=["torso"], thick=0.1,
                 region=[K.union(K.box((0, 0.6, 1.45), (0.5, 0.6, 0.55), 0.12), K.box((0, 0, 1.56), (1.2, 1.2, 0.07), 0.03),
                                 K.box((0.27, sy, 2.2), (0.055, sh_, 0.4), 0.02), K.box((-0.27, sy, 2.2), (0.055, sh_, 0.4), 0.02),
                                 k=0.03, op="add")],
                 extra_after=[K.box((0, 0.74, 1.32), (0.25, 0.08, 0.15), 0.05, k=0.03)],
                 paints=[pbox((0, 0.86, 1.32), (0.27, 0.2, 0.17), "#FFF6EA"),
                         pbox((0, 0.6, 0.93), (0.6, 0.6, 0.04), "#FFF6EA")],
                 box=((-1.2, -1.0, 0.8), (1.2, 1.2, 2.7)))
    if K.FR:
        shirt["weights"], shirt["hide_skin"] = "skin", 0.03         # sleeves as mellow's jumper: move with the skin
        apron["weights"], apron["vox"] = "skin", 0.02
        shirt["not_with"] = apron["not_with"] = ["Left Leg", "Right Leg"]      # the hem stays on the tummy when a leg swings
    rigid = [dict(name="nose", pos=(0, 0, 3.21), on_surface=True, lift=-0.04, r=(0.19, 0.15, 0.16), col="#3A2620")]
    return dict(role="kids cast 4: hedgehog (careful, kind, loves snacks)", main=cream, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.51, z=3.6, r=0.3, iris="#A85A26", lash="#3A2416"),
                brow=dict(col="#8A6248"),
                mouth=dict(z=2.95, W=0.24, H=0.1, D=0.26, curve=0.09),
                rigid=rigid, garments=[shirt, apron, spines])


# Bomi's trunk (2026-12-29). The first one read from the front as "a short tube with a lid" and touched an eye when he
# turned (VP); of two proposals the CEO chose the long one, "b". BOMI_TRUNK=old builds the first trunk, a the short one.
# Middle line in the head's mirror plane as (y forward, z up, radius): a root under the eye line that melts into the
# face, forward and down while it thins, the tip curled up. Seen from the front the tip ends a little above the line
# of the happy smile, and the part that stands out stays under the middle of the eyes, so it covers neither.
BOMI_TRUNKS = {
    "a": [(0.72, 3.45, 0.30), (1.02, 3.41, 0.26), (1.25, 3.33, 0.215), (1.40, 3.25, 0.175), (1.52, 3.23, 0.15), (1.60, 3.30, 0.13)],
    # (VP: the root 15 % narrower at eye height than in the proposal, so the inner whites of both eyes show)
    "b": [(0.72, 3.44, 0.28), (1.05, 3.41, 0.255), (1.32, 3.34, 0.22), (1.52, 3.26, 0.18), (1.69, 3.24, 0.15), (1.82, 3.31, 0.13),
          (1.84, 3.43, 0.12), (1.77, 3.52, 0.11)],
}
BOMI_BLOW = 58.0         # the "blow" shape: the trunk points this far above level, its end toward the cloud
BOMI_DROOP = 20.0        # ... and its end leans this much forward again (slightly curved, not a stick)


def bomi_line(which, fine=1):
    """The trunk's middle line as points (y, z, radius): a Catmull-Rom curve through the table's points
    (fine: that many times more points, for the blow shape)."""
    c = np.array(BOMI_TRUNKS[which], float)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    segs, n = len(c) - 3, (2 * len(c) - 5) * fine
    pts = []
    for t in np.linspace(0, segs, n + 1):
        i = min(int(t), segs - 1)
        u = t - i
        p0, p1, p2, p3 = c[i:i + 4]
        pts.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    return np.array(pts)


def bomi_frames(yz):
    """Along a line of (y, z) points: place along it (0..length), unit tangents and normals (the trunk's upper side)."""
    d = np.gradient(yz, axis=0)
    T = d / np.linalg.norm(d, axis=1, keepdims=True)
    S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(yz, axis=0), axis=1))])
    return S, T, np.stack([-T[:, 1], T[:, 0]], 1)


def bomi_trunk(which):
    """The trunk as a chain of round cones along the middle line."""
    pts = bomi_line(which)
    return [K.cone((0, pts[i][0], pts[i][1]), (0, pts[i + 1][0], pts[i + 1][1]), pts[i][2], pts[i + 1][2], part="Head",
                   k=0.22 if i == 0 else 0.07, tag="muzzle") for i in range(len(pts) - 1)]


def bomi_trunk_paints(which, dark):
    """So the front view reads as a trunk and not as a lump (VP): three soft folds across its upper side (short arcs
    that fade out, no ring round it), the last bit a shade darker, and a darker nostril on the very end."""
    pts = bomi_line(which)
    S, T, N = bomi_frames(pts[:, :2])
    out = []
    for f in (0.30, 0.43, 0.56):
        s = f * S[-1]
        y, z, r = (np.interp(s, S, pts[:, k]) for k in range(3))
        t = np.array([np.interp(s, S, T[:, k]) for k in range(2)])
        n = np.array([-t[1], t[0]])
        tilt = math.degrees(math.atan2(t[1], t[0]))               # the thin side of the patch lies along the trunk
        out.append(paint((0, y + n[0] * r * 0.8, z + n[1] * r * 0.8), (r * 0.95, 0.03, r * 0.55), dark, 0.045, 0.34, rot=(tilt, 0, 0), head=True))      # (thinner than the mesh: they broke up into dashes when the trunk stretched)
    e, te = pts[-1], T[-1]
    out.append(paint((0, e[0], e[1]), (0.19, 0.19, 0.19), dark, 0.1, 0.65, head=True))          # (0.3: from the front the tip was still one lump with the root)
    out.append(paint((0, e[0] + te[0] * e[2] * 0.95, e[1] + te[1] * e[2] * 0.95), (0.062, 0.062, 0.062), "#5871B0", 0.025, 0.9, head=True))
    return out


def bomi_puff(P):
    """The "puff" shape key: both cheeks fill with a little air (he blows through the trunk with a shut mouth).
    Sideways only: pushed forward, the far cheek stood in front of the mouth like a second nose (VP 2026-12-29)."""
    out = P.copy()
    for sx in (-1, 1):
        d = P - np.array([sx * 0.9, 0.62, 2.98])
        w = 0.05 * np.exp(-(d * d).sum(1) / (2 * 0.22 ** 2))
        u = np.clip((3.2 - P[:, 2]) / 0.2, 0, 1)             # nothing under the eye rings: they do not move, and the
        out[:, 0] += sx * w * u * u * (3 - 2 * u)            # cheek came through them as a row of stitches
    return out


def bomi_blow(which, amount=1.0):
    """The "blow" shape key (film 5: he blows the little cloud home): the trunk lifts and the curled tip straightens,
    so its end points up and forward. Every point keeps its place along and around the trunk; the root does not move."""
    pts = bomi_line(which, fine=6)            # (15 points: the skin creased across the trunk at every joint of the line)
    yz, R = pts[:, :2], pts[:, 2]
    S, T, N = bomi_frames(yz)
    L = S[-1]
    th0 = math.atan2(T[0][1], T[0][0])
    u = np.clip((S / L - 0.04) / 0.5, 0, 1)
    th1 = th0 + (math.radians(BOMI_BLOW) - th0) * u * u * (3 - 2 * u)
    th1 = th1 - math.radians(BOMI_DROOP) * (S / L) ** 2        # not a straight stick: the end leans forward a little
    th_rest = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
    th = th_rest + amount * (th1 - th_rest)                    # (amount < 1: the in-between shapes blow_a, blow_b; the angle
    #                                                            along the line is blended, so the trunk keeps its length)
    T2 = np.stack([np.cos(th), np.sin(th)], 1)
    yz2 = yz[0] + np.concatenate([[[0.0, 0.0]], np.cumsum(0.5 * (T2[1:] + T2[:-1]) * np.diff(S)[:, None], axis=0)])
    N2 = np.stack([-T2[:, 1], T2[:, 0]], 1)

    def fn(P):
        out = P.copy()
        near = np.nonzero((np.abs(P[:, 0]) < 0.5) & (P[:, 1] > 0.7) & (P[:, 2] > 2.8) & (P[:, 2] < 4.0))[0]
        if not len(near):
            return out
        q = P[near, 1:3]
        best, sb = np.full(len(q), 1e9), np.zeros(len(q))
        for i in range(len(yz) - 1):                       # the nearest place on the middle line
            ab = yz[i + 1] - yz[i]
            t = np.clip(((q - yz[i]) @ ab) / (ab @ ab), 0, 1)
            d = np.linalg.norm(q - (yz[i] + t[:, None] * ab), axis=1)
            d = d / (R[i] + t * (R[i + 1] - R[i]))             # in trunk widths: where the curled tip comes close to the thick
            m = d < best                                       # part, a skin point belongs to the part whose skin it is
            best[m], sb[m] = d[m], S[i] + t[m] * (S[i + 1] - S[i])   # (a small piece of the tip stayed behind, VP 2026-12-29)
        at = lambda A: np.stack([np.interp(sb, S, A[:, k]) for k in range(2)], 1)          # noqa: E731
        c, t_, n_ = at(yz), at(T), at(N)
        a, b = ((q - c) * n_).sum(1), ((q - c) * t_).sum(1)
        r = np.interp(sb, S, R)
        dist = np.sqrt(a * a + b * b + P[near, 0] ** 2)
        e = np.clip((1.6 * r + 0.10 - dist) / (0.4 * r + 0.07), 0, 1)                    # 1 on the trunk, 0 on the face
        f = np.clip((sb / L - 0.05) / 0.4, 0, 1)                                          # 0 at the root
        w = e * e * (3 - 2 * e) * f * f * (3 - 2 * f)
        q2 = at(yz2) + at(N2) * a[:, None] + at(T2) * b[:, None]
        out[near, 1:3] = q + w[:, None] * (q2 - q)
        return out
    return fn


def bomi():
    """Baby elephant: periwinkle blue, a trunk that comes down and curls up at the tip, big ears lined with pink."""
    blue, dark, pink, light = "#A3BCEB", "#7089C4", "#F7B6C6", "#D2DFF8"
    P = torso(0.76, 0.66) + skull(1.06, 0.96, 0.95)
    trunk = os.environ.get("BOMI_TRUNK", "b").lower()            # b = the CEO's choice; old = the first trunk
    if trunk != "old":
        P += bomi_trunk(trunk)
    else:
        P += [K.cone((0, 0.62, 3.3), (0, 1.22, 3.22), 0.34, 0.2, part="Head", k=0.2, tag="muzzle"),
              K.cone((0, 1.22, 3.22), (0, 1.55, 3.5), 0.2, 0.155, part="Head", k=0.06, tag="muzzle")]
    for sx in (-1, 1):
        P.append(K.ell((sx * 1.38, -0.12, 3.52), (0.6, 0.15, 0.72), rot=(0, 0, sx * 15), part="Head", k=0.12, tag="ear"))
    # the tail starts above the waistband (review loop 1: it used to poke through the shorts)
    P += [K.cone((0, -0.55, 1.66), (0, -0.92, 1.5), 0.11, 0.075, part="Torso", k=0.1, tag="tail"),
          K.ell((0, -0.99, 1.45), (0.13, 0.14, 0.15), part="Torso", col=dark, k=0.05, tag="tail")]
    P += limbs(arm_r=0.26, leg_r=0.37, hand=(0.25, 0.27, 0.25), foot=(0.35, 0.42, 0.22), arm_out=0.52, leg_x=0.47)
    P += K.neck(0.42)
    paints = [paint((0, 0.6, 1.4), (0.55, 0.45, 0.6), light, 0.1, 0.85)]
    if trunk == "old":                             # the dark end ("lid") and the three rings of the first trunk
        paints.append(paint((0, 1.63, 3.61), (0.1, 0.1, 0.08), dark, 0.03, head=True))
        for y in (1.0, 1.14, 1.28):
            paints.append(paint((0, y, 3.25), (0.45, 0.014, 0.45), dark, 0.012, 0.45, head=True))
    else:
        paints += bomi_trunk_paints(trunk, dark)
    paints += K.blush(0.84, 0.8, 3.1, "#FF8FA0", 0.45)
    for sx in (-1, 1):
        paints.append(paint((sx * 1.43, 0.08, 3.5), (0.42, 0.14, 0.54), pink, 0.04, head=True, rot=(0, 0, sx * 15)))
        for o in (-1, 0, 1):
            paints.append(paint((sx * 0.49 + o * 0.2, 0.62 - abs(o) * 0.05, 0.1), (0.085, 0.06, 0.08), "#FFFDF5", 0.015))
    orange = "#FF9F45"
    shorts = dict(name="shorts", kind="cloth", col=orange, over=["torso", "leg"], thick=0.055,
                  region=[K.box((0, 0, 1.0), (1.3, 1.3, 0.45), 0.06, op="add", k=0.04),
                          K.box((0, 0, 0.2), (1.5, 1.5, 0.36), 0.02, op="sub", k=0.03)],
                  paints=[pbox((0, 0, 1.4), (1.3, 1.3, 0.04), "#E8822A"), pbox((0, 0, 0.6), (1.3, 1.3, 0.045), "#E8822A")],
                  box=((-1.3, -1.1, 0.4), (1.3, 1.2, 2.8)))
    # CEO loop (2026-12-21): a real outfit. A cream tee with tangerine stripes over the shorts (the strap is gone)
    tee = dict(name="tee", kind="cloth", col="#FFF4D6", over=["torso", "shoulder"], thick=0.075,
               region=[K.box((0, 0, 1.9), (1.04, 1.6, 0.62), 0.08, op="add", k=0.04),
                       K.ell((0, 0.05, 2.64), (0.5, 0.5, 0.22), op="sub", k=0.04)],
               paints=[pbox((0, 0, z), (1.8, 1.6, 0.055), orange) for z in (1.4, 1.68, 1.96, 2.24)]
               + [K.torus((0, 0.05, 2.5), 0.52, 0.07, scale=(1, 1, 1.4), op="paint", col="#E8822A", edge=0.012, part="Torso")],
               box=((-1.4, -1.1, 1.0), (1.4, 1.25, 2.8)))
    rigid = []
    return dict(role="kids cast 4: periwinkle baby elephant (strong, soft-hearted)", main=blue, surface="skin", prims=P,
                paints=paints,
                eyes=dict(x=0.57, z=3.64, r=0.3, iris="#3D5FA8", lash="#2C3A66"),
                brow=dict(col="#6F86BF"),
                mouth=dict(z=2.8, W=0.25, H=0.1, D=0.26, curve=0.1, clean_chin=True, tongue_back=0.2),
                rigid=rigid, garments=[shorts, tee], keys={} if trunk == "old" else {"blow_a": bomi_blow(trunk, 1 / 3), "blow_b": bomi_blow(trunk, 2 / 3),
                                                "blow": bomi_blow(trunk), "puff": bomi_puff},
                key_smooth={"blow_a": 8, "blow_b": 8, "blow": 8})


def tavi():
    """Fox: orange, long muzzle (white below), tall dark-tipped ears, big bushy tail with a white tip, dark socks."""
    orange, white, dark = "#F28A3C", "#FFF6EA", "#5B3A2E"
    # review loop 1 (it read as a red panda): a long muzzle, a face that narrows down to it (narrow jaw, small
    # cheeks, orange cheek tufts high up), white only on the muzzle, chin and chest, a big white tail tip to one side
    P = K.torso_of(torso(0.66, 0.58)) + skull(1.04, 0.95, 0.92, jaw=(0.74, 0.7, 0.58), cheek=0)
    P += [K.ell((0, 0.92, 3.04), (0.37, 0.72, 0.28), part="Head", k=0.22, tag="muzzle"),
          K.ell((0, 1.46, 3.12), (0.19, 0.18, 0.15), part="Head", k=0.1, tag="muzzle")]
    for sx in (-1, 1):
        P += [K.ell((sx * 0.5, 0.5, 3.04), (0.3, 0.3, 0.27), part="Head", k=0.22, tag="head"),
              K.cone((sx * 0.82, 0.2, 3.34), (sx * 1.3, 0.08, 3.2), 0.3, 0.06, flat=(1, 0.55, 1), part="Head",
                     k=0.14, tag="head"),
              K.cone((sx * 0.6, -0.05, 4.0), (sx * 0.94, -0.12, 4.86), 0.4, 0.08, flat=(1, 0.5, 1), part="Head",
                     k=0.1, tag="ear")]
    P += limbs(arm_r=0.22, leg_r=0.31, hand_col=dark, foot_col=dark) + K.neck(0.37)
    P += [K.cone(tp((0, -0.45, 1.05)), tp((0.5, -0.95, 1.28)), 0.2, 0.36, part="Torso", k=0.12, tag="tail"),
          K.cone(tp((0.5, -0.95, 1.28)), tp((1.08, -1.05, 1.88)), 0.36, 0.46, part="Torso", k=0.12, tag="tail"),
          K.cone(tp((1.12, -1.05, 1.95)), tp((1.42, -1.0, 2.5)), 0.46, 0.2, part="Torso", col=white, k=0.08, tag="tail")]
    paints = [paint((0, 0.5, 1.62), (0.42, 0.4, 0.46), white, 0.06) if K.FR else       # own body: no white between the legs when he sits
              paint((0, 0.5, 1.5), (0.42, 0.4, 0.6), white, 0.06),
              paint((0, 1.2, 2.86), (0.42, 0.75, 0.3), white, 0.05, head=True),           # muzzle sides and under
              paint((0, 0.62, 2.68), (0.46, 0.45, 0.26), white, 0.06, head=True)]         # chin
    paints += K.blush(0.76, 0.74, 3.14, "#FF8FA0", 0.5)
    for sx in (-1, 1):
        paints += [paint((sx * 0.93, -0.12, 4.86), (0.27, 0.3, 0.3), dark, 0.06, head=True),
                   paint((sx * 0.72, 0.14, 4.28), (0.17, 0.12, 0.3), "#FFE1C4", 0.03, head=True)]
    navy = "#34558B"
    hoodie = dict(name="hoodie", kind="cloth", col=navy, over=["torso", "shoulder", "upperarm"], thick=0.06,
                  region=[K.box((0, 0, 1.85), (1.8, 1.6, 0.68), 0.05, op="add", k=0.04),
                          K.ell((0, 0.05, 2.64), (0.48, 0.48, 0.2), op="sub", k=0.04)] + sleeve_cuts(),
                  extra_after=[K.ell((0, -0.5, 2.36), (0.52, 0.3, 0.24), k=0.1),
                               K.box((0, 0.7, 1.45), (0.3, 0.08, 0.14), 0.06, k=0.03)],
                  paints=[pbox((0, 0, 1.24), (1.8, 1.6, 0.065), "#28446F"),
                          pbox((0, 0.84, 1.45), (0.32, 0.2, 0.16), "#28446F")]
                  + [paint((sx * 0.13, 0.62, 2.2), (0.03, 0.3, 0.17), "#FFFDF5", 0.008) for sx in (-1, 1)],
                  box=((-1.6, -1.1, 1.0), (1.6, 1.2, 2.8)))
    rigid = [dict(name="nose", pos=(0, 0, 3.14), on_surface=True, lift=-0.03, r=(0.16, 0.12, 0.125), col="#2B1B1E")]
    if K.FR:
        hoodie["weights"], hoodie["hide_skin"] = "skin", 0.03       # sleeves as mellow's jumper: move with the skin
        rigid += whiskers(((0.4, 3.1, 0.48, 12), (0.43, 3.0, 0.54, -2), (0.4, 2.9, 0.44, -16)), dark)
    return dict(role="kids cast 4: orange fox (quick, full of ideas)", main=orange, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.5, z=3.58, r=0.29, iris="#C9891B", lash="#3A2014"),
                brow=dict(col="#B85F1F"),
                mouth=dict(z=2.9, W=0.23, H=0.11, D=0.28, curve=0.09),
                rigid=rigid, garments=[hoodie])


def wobi():
    """Owl: plum, cream face disc and tummy, ear tufts, wings, a small beak that opens, orange feet."""
    plum, dark, cream, beak = "#8F74C8", "#6E55A8", "#FBEFD5", "#FF9A3C"
    P = torso(0.84, 0.7) + skull(1.12, 0.96, 0.94)
    P.append(K.ell((0, 1.0, 3.08), (0.24, 0.27, 0.2), part="Head", col=beak, k=0.05, tag="muzzle"))
    for sx in (-1, 1):
        P += [K.cone((sx * 0.8, -0.05, 4.0), (sx * 1.42, -0.12, 4.4), 0.3, 0.1, flat=(1, 0.55, 1), part="Head",
                     col=dark, k=0.1, tag="ear"),
              K.cone((sx * 0.95, -0.05, 3.95), (sx * 1.5, -0.12, 4.08), 0.22, 0.08, flat=(1, 0.55, 1), part="Head",
                     col=dark, k=0.08, tag="ear")]
    P += limbs(wing=True, leg_col=beak, arm_col=dark, arm_r=0.23, leg_r=0.22, hand=(0.2, 0.3, 0.32), hand_col=dark,
               foot=(0.3, 0.42, 0.16), toes=3, foot_col=beak, toe_col=beak) + K.neck(0.4)
    for sx in (-1, 1):                                                           # feather tips on the wings
        for (dx, dy, dz) in ((0.0, 0.14, -0.2), (0.02, 0.0, -0.26), (0.0, -0.14, -0.2)):
            P.append(K.cone((sx * 1.18, 0.12, 1.2), (sx * 1.18 + sx * dx, 0.12 + dy, 1.2 + dz), 0.13, 0.07,
                            part=K.side(sx) + " Arm", col=dark, k=0.05, tag="hand"))
    P.append(K.cone((0, -0.52, 1.12), (0, -0.86, 0.8), 0.27, 0.13, flat=(1, 0.5, 1), part="Torso", col=dark, k=0.1, tag="tail"))
    paints = [paint((0, 0.6, 1.45), (0.55, 0.45, 0.66), cream, 0.06)]
    for sx in (-1, 1):
        paints.append(paint((sx * 0.5, 0.85, 3.6), (0.56, 0.5, 0.56), cream, 0.05, head=True))
    for (x, z) in ((-0.22, 1.8), (0.0, 1.8), (0.22, 1.8), (-0.11, 1.58), (0.11, 1.58), (0.0, 1.36), (-0.22, 1.36), (0.22, 1.36)):
        paints.append(paint((x, 0.7, z), (0.07, 0.4, 0.035), "#E3C48E", 0.012))
    paints += K.blush(0.9, 0.8, 3.16, "#FF8FA0", 0.5)
    bow = "#FFC93C"
    bowtie = dict(name="bowtie", kind="cloth", col=bow, over=[], vox=0.025,
                  extra=[K.ell((0, 0.6, 2.36), (0.09, 0.09, 0.09), k=0.0)]
                  + [K.cone((sx * 0.05, 0.6, 2.36), (sx * 0.36, 0.54, 2.36), 0.05, 0.18, flat=(1, 0.5, 1), k=0.03)
                     for sx in (-1, 1)],
                  paints=[paint((0, 0.6, 2.36), (0.1, 0.2, 0.1), "#F2A51E", 0.01)])
    # CEO loop (2026-12-21): a real outfit. A sleeveless apricot knitted vest with a V neck under the bow tie
    apricot, trim = "#FFB07A", "#F08A4B"
    vneck = K.cone((0, 0.75, 2.75), (0, 0.75, 1.95), 0.36, 0.05, op="sub", k=0.04)
    knitvest = dict(name="knitvest", kind="knit", col=apricot, over=["torso"], thick=0.06,
                    region=[K.box((0, 0, 1.6), (1.3, 1.6, 0.86), 0.08, op="add", k=0.04), vneck],
                    paints=[pbox((0, 0, 0.82), (1.8, 1.6, 0.075), trim),
                            K.cone((0, 0.75, 2.75), (0, 0.75, 1.95), 0.44, 0.13, op="paint", col=trim, edge=0.012,
                                   part="Torso")],
                    box=((-1.3, -1.1, 0.55), (1.3, 1.25, 2.8)))
    return dict(role="kids cast 4: plum owl (thoughtful, asks why)", main=plum, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.5, z=3.62, r=0.34, iris="#F2B01E", lash="#2E2050"),
                brow=dict(col="#5A4390", up=1.22),
                mouth=dict(z=3.06, W=0.17, H=0.075, D=0.2, curve=0.03),
                mouth_col="#B33A2A", line_col="#B4561A",
                garments=[knitvest, bowtie])


def pado():
    """Frog: lime green, a wide flat head with the eyes in two domes on top, a very wide smile, big feet."""
    green, dark, belly = "#8ED150", "#5FA838", "#F4F7C5"
    P = torso(0.7, 0.62)
    P += [K.ell((0, 0.0, 3.3), (1.2, 0.95, 0.78), part="Head", k=0.1, tag="head"),
          K.ell((0, 0.18, 3.02), (1.0, 0.78, 0.5), part="Head", k=0.25, tag="head"),
          K.ell((0, 0.5, 3.14), (0.86, 0.6, 0.44), part="Head", k=0.3, tag="muzzle")]
    for sx in (-1, 1):
        P += [K.ell((sx * 0.7, 0.35, 3.02), (0.42, 0.42, 0.34), part="Head", k=0.22, tag="head"),
              K.ell((sx * 0.6, 0.12, 3.93), (0.52, 0.5, 0.5), part="Head", k=0.12, tag="head")]
    P += limbs(arm_r=0.21, leg_r=0.3, hand=(0.25, 0.27, 0.24), foot=(0.36, 0.5, 0.17), toes=3) + K.neck(0.38)
    paints = [paint((0, 0.5, 1.4), (0.46, 0.4, 0.56), belly, 0.06),
              paint((0, 0.9, 2.86), (0.75, 0.5, 0.24), belly, 0.08, 0.85, head=True)]
    paints += K.blush(0.92, 0.7, 3.1, "#FF8A9A", 0.45)
    for sx in (-1, 1):
        paints.append(paint((sx * 0.14, 1.08, 3.4), (0.04, 0.12, 0.035), "#4F8F2E", 0.015, head=True))
        for (x, y, z, r) in ((0.95, -0.3, 3.7, 0.13), (0.6, -0.6, 3.85, 0.1), (0.25, -0.5, 4.0, 0.12)):
            paints.append(paint((sx * x, y, z), (r,) * 3, dark, 0.02, 0.8, head=True))
        for (x, y, z, r) in ((0.4, -0.5, 1.9, 0.12), (0.5, -0.4, 1.3, 0.14)):
            paints.append(paint((sx * x, y, z), (r,) * 3, dark, 0.02, 0.8))
    # copyright loop (2026-12-21): no red, no stripes (the red-and-white striped tee was too close to a famous frog)
    sky, hem, pad = "#7CC8F0", "#4FA3D8", "#3F9A4A"
    vest = dict(name="vest", kind="cloth", col=sky, over=["torso", "shoulder"], thick=0.055,
                region=[K.box((0, 0, 1.8), (0.97, 1.6, 0.72), 0.08, op="add", k=0.04),
                        K.ell((0, 0.05, 2.62), (0.48, 0.48, 0.22), op="sub", k=0.04)],
                paints=[pbox((0, 0, 1.15), (1.8, 1.6, 0.065), hem),
                        paint((0.3, 0.7, 1.62), (0.3, 0.4, 0.26), pad, 0.01),                    # lily-pad pocket
                        paint((0.3, 0.7, 1.62), (0.22, 0.42, 0.18), "#6CC56A", 0.01),
                        K.cone((0.34, 0.3, 1.68), (0.62, 0.3, 1.96), 0.02, 0.1, flat=(1, 0.1, 1), op="paint", col=sky,
                               edge=0.008, part="Torso")],                                         # its notch
                box=((-1.3, -1.1, 0.95), (1.3, 1.25, 2.8)))
    return dict(role="kids cast 4: lime frog (jumpy, cheerful, loves rain)", main=green, surface="skin", prims=P,
                paints=paints,
                eyes=dict(x=0.6, z=3.98, r=0.25, iris="#E0861E", lash="#2E5E1E"),
                brow=dict(col="#4F9A2E", up=1.12, w=0.16),
                mouth=dict(z=2.98, W=0.52, H=0.11, D=0.3, curve=0.14),
                garments=[vest])


def somi():
    """Lamb: a cloud of white wool around a peach face and over the body, droopy ears, a lavender ribbon."""
    wool, face, hoof, pink = "#FFFAF0", "#F6D2BC", "#9A7466", "#F2A9B4"
    P = K.torso_of(torso(0.66, 0.56, col=wool))
    for q in P:
        q.col = K.lin(wool)
    w_ = K.FR.get("wool", {}) if K.FR else {}                       # her own body: the wool is a cloud round the hips
    tc, tr, (z0, z1), bob = (w_.get("c", (0, 0.02, 1.5)), w_.get("r", (0.7, 0.6, 0.78)), w_.get("z", (-0.86, 0.2)),
                             w_.get("bob", 0.25))
    if w_:
        P.append(K.ell(tc, tr, part="Torso", col=wool, k=0.1, tag="wool"))
    for n in fib(46):                               # wool bobbles (CEO loop: only below the capelet)
        if z0 < n[2] < z1:
            P.append(K.ell(on_ell(tc, tr, n, 0.93), (bob, bob, bob), part="Torso", col=wool, k=0.05, tag="wool"))
    P += skull(1.02, 0.94, 0.92)
    P.append(K.ell((0, 0.8, 3.08), (0.42, 0.36, 0.3), part="Head", k=0.22, tag="muzzle"))
    hc, hr = (0, -0.25, 3.6), (1.08, 0.9, 0.93)
    P.append(K.ell(hc, hr, part="Head", col=wool, k=0.08, tag="wool"))
    for n in fib(48):
        if n[1] < 0.45 and n[2] > -0.5:
            P.append(K.ell(on_ell(hc, hr, n, 0.95), (0.3, 0.3, 0.3), part="Head", col=wool, k=0.05, tag="wool"))
    for (x, y, z) in ((0, 0.5, 4.28), (0.42, 0.42, 4.2), (-0.42, 0.42, 4.2)):                      # fringe
        P.append(K.ell((x, y, z), (0.27, 0.25, 0.25), part="Head", col=wool, k=0.05, tag="wool"))
    for sx in (-1, 1):
        P.append(K.ell((sx * 1.3, 0.2, 3.52), (0.38, 0.14, 0.2), rot=(0, sx * 22, 0), part="Head", k=0.1, tag="ear"))
    P.append(K.ell(w_.get("tail", (0, -0.74, 1.15)), (0.25, 0.25, 0.25), part="Torso", col=wool, k=0.06, tag="tail"))
    P += limbs(arm_r=0.215, leg_r=0.3, col=face, hand_col=hoof, foot_col=hoof, shoulder_col=wool)
    P += K.neck(0.38, col=wool)
    for sx in (-1, 1):                              # CEO loop: woolly cuffs at the wrists and ankles
        cw, cwr, ca, car = (1.15, 0.09, 1.38), (0.29, 0.29, 0.17), (0.45, 0.03, 0.47), (0.38, 0.38, 0.19)
        if K.FR:                                    # they sit on her own wrists and ankles (same points as K.limbs)
            l_ = K.FR["limbs"]
            cw = (K.fv("sh_x") + l_["arm_out"] * l_["arm_len"], 0.09 * l_["arm_len"], K.fv("sh_z") - 0.86 * l_["arm_len"] + 0.05)
            cwr, ca, car = (0.25, 0.25, 0.15), (l_["leg_x"], 0.02, 0.45), (0.3, 0.3, 0.165)
        P += [K.ell((sx * cw[0], cw[1], cw[2]), cwr, part=K.side(sx) + " Arm", col=wool, k=0.05, tag="cuff"),
              K.ell((sx * ca[0], ca[1], ca[2]), car, part=K.side(sx) + " Leg", col=wool, k=0.05, tag="cuff")]
    paints = K.blush(0.82, 0.82, 3.12, "#FF8FA0", 0.5)
    for sx in (-1, 1):
        paints.append(paint((sx * 1.32, 0.3, 3.5), (0.26, 0.1, 0.12), pink, 0.02, head=True, rot=(0, sx * 22, 0)))
    lav = "#B79CE8"
    ribbon = dict(name="ribbon", kind="cloth", col=lav, over=[], vox=0.025, rigid="Head",
                  extra=[K.ell((0.5, 0.42, 4.5), (0.1, 0.1, 0.1), part="Head", k=0.0),
                         K.cone((0.55, 0.42, 4.5), (0.9, 0.36, 4.56), 0.06, 0.2, flat=(1, 0.5, 1), part="Head", k=0.03),
                         K.cone((0.45, 0.42, 4.5), (0.12, 0.4, 4.6), 0.06, 0.2, flat=(1, 0.5, 1), part="Head", k=0.03)],
                  paints=[paint((0.5, 0.42, 4.5), (0.11, 0.2, 0.11), "#9A7DD6", 0.01, head=True)])
    # CEO loop (2026-12-21): a real outfit. A lavender capelet over the shoulders with two cream pom-poms
    cape = dict(name="capelet", kind="cloth", col=lav, over=["torso", "shoulder", "upperarm"], thick=0.085,
                region=[K.cone((0, 0, 2.75), (0, 0, 1.5), 0.45, 1.42, op="add", k=0.04),
                        K.box((0, 0, 2.2), (2.0, 2.0, 0.72), 0.03, op="add", k=0.04),
                        K.ell((0, 0.05, 2.66), (0.45, 0.45, 0.2), op="sub", k=0.04)],
                extra_after=[K.ell((sx * 0.13, 0.52, 2.2 - 0.06 * (sx > 0)), (0.115, 0.115, 0.115), k=0.02) for sx in (-1, 1)],
                paints=[K.torus((0, 0.05, 2.5), 0.5, 0.07, scale=(1, 1, 1.4), op="paint", col="#9A7DD6", edge=0.012, part="Torso")]
                + [paint((sx * 0.13, 0.58, 2.2 - 0.06 * (sx > 0)), (0.13, 0.13, 0.13), "#FFFAF0", 0.01) for sx in (-1, 1)],
                box=((-1.7, -1.2, 1.1), (1.7, 1.3, 2.85)))
    if K.FR:
        cape["weights"], cape["hide_skin"] = "skin", 0.03
        cape["region"] = cape["region"][1:]                         # the round cape cut left a sharp point under each arm:
        l_ = K.FR["limbs"]                                          # soft short sleeves, cut square to the arm (part = arm:
        for sx in (-1, 1):                                          # the cut turns with the arm that is meshed spread out)
            sh = np.array([sx * K.fv("sh_x"), 0, K.fv("sh_z")])
            d_ = np.array([sx * l_["arm_out"] * 0.55, 0.03, -0.46]) * l_["arm_len"]
            cape["region"].append(K.cone(sh + d_ * 1.3, sh + d_ * 2.6, 0.36, 0.5, part=K.side(sx) + " Arm", op="sub", k=0.04))
    rigid = [dict(name="nose", pos=(0, 0, 3.2), on_surface=True, lift=-0.02, r=(0.095, 0.06, 0.065), col="#E88FA0",
                  rough=0.3)]
    if K.FR:                                                        # clean edges: finer cloth, the pom-poms as their own balls
        cape["vox"], cape["paints"], cape["extra_after"] = 0.02, [], []        # (painted, their edge was ragged)
        rigid += [dict(name="pompom_%d" % (sx > 0), pos=(sx * 0.15, 0.6, 2.2 - 0.06 * (sx > 0)), on_surface=True, lift=0.11,
                       r=(0.1, 0.09, 0.1), col="#FFFAF0", part="Torso", gloss=False, kind="fur") for sx in (-1, 1)]
    return dict(role="kids cast 4: woolly lamb (cuddly, shares everything)", main=face, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.5, z=3.56, r=0.29, iris="#7A68B8", lash="#5A4038"),
                brow=dict(col="#C49A84"),
                mouth=dict(z=2.93, W=0.22, H=0.11, D=0.26, curve=0.09),
                rigid=rigid, garments=[cape, ribbon])


def duru():
    """Turtle (CEO loop 2026-12-21): olive skin, a round smooth head, a cream tummy plate with seams, a big honey
    shell on the back whose caramel rim shows all round the body from the front, a cream flower of scutes on the
    back, an open berry-pink vest."""
    olive, dark, cream, seam = "#B7C76A", "#8FA44C", "#FFF1BE", "#E2C678"
    P = torso(0.72, 0.62) + skull(1.02, 0.95, 0.92, cheek=0.4)
    P.append(K.ell((0, 0.74, 3.1), (0.56, 0.46, 0.36), part="Head", k=0.25, tag="muzzle"))       # short blunt snout
    P += limbs(arm_r=0.245, leg_r=0.35, foot=(0.33, 0.42, 0.2)) + K.neck(0.4)
    P.append(K.cone((0, -0.6, 0.72), (0, -1.28, 0.5), 0.17, 0.05, part="Torso", k=0.1, tag="tail"))
    paints = [paint((0, 0.55, 1.45), (0.52, 0.45, 0.7), cream, 0.03),
              paint((0, 0.95, 2.86), (0.62, 0.55, 0.26), cream, 0.1, 0.85, head=True)]             # pale chin
    paints += [pbox((0, 0.6, z), (0.6, 0.4, 0.02), seam) for z in (1.22, 1.55, 1.88)]             # tummy plate seams
    paints.append(pbox((0, 0.6, 1.5), (0.02, 0.4, 0.75), seam))
    paints += K.blush(0.84, 0.8, 3.1, "#FF8F9A", 0.5)
    for sx in (-1, 1):
        paints.append(paint((sx * 0.15, 1.2, 3.3), (0.04, 0.1, 0.035), "#6F8338", 0.012, head=True))     # nostrils
        for (x, y, z, r) in ((1.02, 0.0, 1.9, 0.13), (1.2, 0.1, 1.5, 0.11), (0.62, 0.1, 0.55, 0.13), (0.3, 0.2, 0.42, 0.1)):
            paints.append(paint((sx * x, y, z), (r,) * 3, dark, 0.02, 0.8))                        # scale spots on the limbs
        for (x, y, z, r) in ((0.55, -0.35, 4.2, 0.15), (0.2, -0.1, 4.36, 0.11), (0.85, -0.5, 3.9, 0.12)):
            paints.append(paint((sx * x, y, z), (r,) * 3, dark, 0.02, 0.7, head=True))             # and on the crown
    honey, rim, petal = "#F6BC55", "#E39A3A", "#FFEDB0"
    sc = (0, -0.6, 1.58)
    scutes = [paint((0, -1.3, 1.58), (0.3, 0.4, 0.3), petal, 0.015)]
    for i in range(6):
        a = math.radians(i * 60 + 30)
        scutes.append(paint((0.66 * math.cos(a), -1.1, 1.58 + 0.62 * math.sin(a)), (0.25, 0.5, 0.25), petal, 0.015))
    shell = dict(name="shell", kind="spine", col=rim, over=[], vox=0.028,
                 extra=[K.ell(sc, (1.2, 0.72, 1.08), k=0.0),                                         # the dome
                        K.ell((0, -0.44, 1.58), (1.4, 0.17, 1.2), k=0.06)],                          # the rim
                 paints=[paint((0, -0.84, 1.58), (1.17, 0.64, 1.05), honey, 0.02)] + scutes)
    # review loop 4 (2026-12-21): berry pink, not blue (a green head over a blue top read as pado at phone size)
    blue, hem = "#C8508C", "#FFF4D6"
    opening = K.cone((0, 0.6, 2.75), (0, 0.6, 0.95), 0.2, 0.5, op="sub", k=0.04)
    vest = dict(name="vest", kind="cloth", col=blue, over=["torso", "shoulder"], thick=0.06,
                region=[K.box((0, 0, 1.78), (0.98, 1.6, 0.72), 0.08, op="add", k=0.04),
                        K.ell((0, 0.05, 2.64), (0.47, 0.47, 0.22), op="sub", k=0.04), opening],
                paints=[pbox((0, 0, 1.13), (1.8, 1.6, 0.06), hem),
                        K.cone((0, 0.6, 2.75), (0, 0.6, 0.95), 0.26, 0.56, op="paint", col=hem, edge=0.01, part="Torso")],
                box=((-1.3, -1.1, 0.95), (1.3, 1.25, 2.8)))
    rigid = [dict(name="vest_button_%d" % i, pos=(sx * 0.5, 0.6, 1.62), on_surface=True, lift=0.075,
                  r=(0.07, 0.035, 0.07), col="#FFF4D6", part="Torso", rough=0.3) for i, sx in enumerate((-1, 1))]
    return dict(role="kids cast 4: olive turtle (slow and steady, collects pretty pebbles, never gives up)", main=olive,
                surface="skin", prims=P, paints=paints,
                eyes=dict(x=0.53, z=3.6, r=0.3, iris="#9A5A1E", lash="#3D4A1E"),
                brow=dict(col="#8C9A45"),
                mouth=dict(z=2.9, W=0.34, H=0.12, D=0.3, curve=0.12),
                rigid=rigid, garments=[vest, shell])


# ------------------------------------------------------------------ archived (left the cast 2026-12-21, see archived())

def hodu():
    """Koala: soft grey, big round fluffy ears, a big dark oval nose, calm eyes, a eucalyptus-leaf hair clip.
    (Copyright loop 2026-12-21: renamed from its first name, and the star nightcap is gone.)"""
    grey, white, nose, paw = "#A7ADBA", "#F7F5F0", "#3B3340", "#8A90A0"
    P = torso(0.74, 0.64) + skull(1.1, 0.97, 0.93)
    P.append(K.ell((0, 0.75, 3.1), (0.44, 0.36, 0.32), part="Head", k=0.25, tag="muzzle"))
    for sx in (-1, 1):
        ec = np.array([sx * 1.14, -0.1, 4.0])
        P.append(K.ell(ec, (0.52, 0.26, 0.52), part="Head", k=0.1, tag="ear"))
        for a in range(-30, 211, 20):                                                    # fluffy rim
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.append(K.ell(ec + np.array([sx * ca * 0.46, 0.03, sa * 0.46]), (0.16, 0.16, 0.16), part="Head", k=0.1,
                           tag="ear"))
    P += limbs(arm_r=0.245, leg_r=0.35, hand_col=paw, foot_col=paw) + K.neck(0.42)
    paints = [paint((0, 0.55, 1.5), (0.5, 0.42, 0.62), white, 0.08, 0.9),
              paint((0, 0.95, 2.88), (0.5, 0.5, 0.3), white, 0.1, 0.85, head=True)]
    paints += K.blush(0.86, 0.8, 3.12, "#FF8FA0", 0.5)
    for sx in (-1, 1):
        paints.append(paint((sx * 1.16, 0.16, 4.0), (0.36, 0.18, 0.36), white, 0.07, head=True))
    leaf, vein = "#6FB79A", "#BFE6CF"
    base = (0.3, 0.5, 4.18)
    L = []
    for mid, tip in (((0.13, 0.49, 4.55), (0.02, 0.45, 4.92)), ((0.6, 0.49, 4.46), (0.88, 0.45, 4.74))):   # a V of two
        L += [K.cone(base, mid, 0.04, 0.15, flat=(1, 0.35, 1), part="Head", k=0.02),
              K.cone(mid, tip, 0.15, 0.025, flat=(1, 0.35, 1), part="Head", k=0.02)]
    clip = dict(name="leafclip", kind="cloth", col=leaf, over=[], vox=0.02, rigid="Head", extra=L,
                paints=[K.cone(base, tip, 0.02, 0.015, op="paint", col=vein, edge=0.01, part="Head")
                        for tip in ((0.05, 0.47, 4.8), (0.8, 0.47, 4.66))])
    rigid = [dict(name="nose", pos=(0, 0, 3.3), on_surface=True, lift=-0.05, r=(0.2, 0.13, 0.26), col=nose, rough=0.25),
             dict(name="clip", pos=(0.3, 0, 4.18), on_surface=True, lift=0.04, r=(0.1, 0.07, 0.1), col="#FFD24A", rough=0.3)]
    return dict(role="kids cast 4: cuddly koala (calm, loves leaves and big hugs)", main=grey, surface="fur", prims=P,
                paints=paints,
                eyes=dict(x=0.57, z=3.62, r=0.29, iris="#4A342A", lash="#2E2A33"),
                brow=dict(col="#7E8594"),
                mouth=dict(z=2.86, W=0.2, H=0.09, D=0.24, curve=0.08),
                face=dict(lid_drop=6),
                rigid=rigid, garments=[clip])
