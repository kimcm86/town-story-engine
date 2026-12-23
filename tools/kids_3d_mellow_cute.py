"""mellow, the cute redesign (2026-12-23): candidates for the CEO ("the capybara is far too ugly, not cute").

    K3D_BODY=1 KIDS3D_EXTRA=kids_3d_mellow_cute K3D_OUT=<dir> blender -b --python tools/kids_3d.py -- mellow_a

Each candidate is its own friend name (mellow_<key>) with its own BODY and HINGE entry, added here at import: the
approved mellow, kids_3d_toon.mellow2 and assets/avatars_classic are not touched. Fast look without Blender:
tools/mellow_prev.py. The jumper with the yellow dot and the daisy come from kids_3d.mellow().

The direction (CEO, 2026-12-23, from what many cute capybara drawings share; none of them is copied):
  1 the muzzle is small, short and low: mostly a soft darker-brown COLOUR PATCH (round-cornered square or oval) on
    an almost flat face, with two tiny nostrils and a tiny mouth on it
  2 eyes low, beside the upper half of the patch, much empty forehead above; a simple dark bead eye or a round
    shiny one, never half shut
  3 big pink blush beside / under the eyes
  4 head and body one soft loaf: no neck, wide low cheeks, the belly the widest place, stubby arms and legs,
    darker paws
  5 tiny round ears on the top corners, light warm caramel
  6 hardly any brows, no folds, no lines
"""
import copy
import os

import numpy as np

K = None
CAR, LIGHT = "#EDBB7E", "#F8DFB8"                 # light warm caramel (the approved coat was #C48D56)
PATCH, PAW, EARC, EARIN = "#B07642", "#AA7240", "#E2AE72", "#BC8350"

# a simple dark bead: it sits proud of the face like a button (embed 0.5; deeper, the lids' angles shrink with
# lid_scale and both lids cut the small eye to a tired lozenge) and its upper lid is fully up (lid_drop -30)
BEAD = dict(iris="#0E0806", iris_frac=0.99, lash="#1A100C", embed=0.5, lid_drop=-30)
SHINY = dict(iris="#8A5426", iris_frac=0.7)                                         # a round shiny eye (nubi's kind)

# The patch's corner radius stays small (0.11 of a half width near 0.3): at 0.2 the lower half is almost a half
# circle and reads as a pointed, beak-like end. A chin ellipse under the block was tried against that: no help,
# and a double chin from the front.
# ---- the ideas. Head numbers are design units (as nubi's: skull centre z about 3.45; the head grows about z 2.62).
#   skull: (centre, radii)   more / muzzle: [(centre, radii, blend)] mirrored when x != 0
#   eye: x, z, r    ear: (x, y, z, r)    mouth: z, W, curve    nost: (x, z)    patch: (z, half x, half z, corner r)
#   hs: head scale on top of 1.26, dz: head shift up, body: SOFT / BEAN + changes
IDEAS = dict(
    # A one loaf: head and body one round-cornered loaf, no neck, a dark bead eye, square patch on a short blunt
    #   muzzle block (closest to the direction)
    a=dict(skull=("box", (0, 0.0, 3.3), (0.92, 0.86, 0.92), 0.68),
           more=[((0, 0.1, 2.75), (0.84, 0.8, 0.5), 0.3)],
           muzzle=[("box", (0, 0.56, 2.96), (0.33, 0.5, 0.31), 0.28, 0.18)],
           eye=(0.49, 3.2, 0.12), eyes=BEAD, ear=(0.72, 0.0, 4.17, 0.14), mouth=(2.82, 0.12, 0.045), nost=(0.13, 3.15),
           patch=(2.96, 0.29, 0.29, 0.11), hs=1.1, dz=-0.02, body="BEAN"),
    # B loaf head: a wide flat-topped loaf on a soft pear body, bead eyes, square patch on a short blunt block
    #   (close to the direction)
    b=dict(skull=("box", (0, 0.0, 3.38), (1.2, 0.92, 0.84), 0.76),
           more=[((0.72, 0.3, 2.98), (0.5, 0.5, 0.4), 0.25)],
           muzzle=[("box", (0, 0.62, 3.0), (0.35, 0.52, 0.32), 0.28, 0.18)],
           eye=(0.64, 3.24, 0.14), eyes=BEAD, ear=(1.0, 0.0, 4.15, 0.14), mouth=(2.86, 0.13, 0.05), nost=(0.14, 3.2),
           patch=(3.0, 0.31, 0.3, 0.11), hs=1.08, dz=0.06, body="SOFT"),
    # C egg in one piece: a drop that widens from a small round crown into the belly, a round shiny eye
    c=dict(skull=((0, 0.0, 3.34), (0.88, 0.84, 0.9)),
           more=[((0, 0.1, 2.86), (0.98, 0.84, 0.6), 0.35), ((0, 0.42, 3.1), (0.7, 0.4, 0.4), 0.3)],
           muzzle=[((0, 0.64, 2.98), (0.37, 0.36, 0.33), 0.26)],
           eye=(0.47, 3.18, 0.2), eyes=SHINY, ear=(0.56, 0.0, 4.08, 0.135), mouth=(2.82, 0.12, 0.045), nost=(0.115, 3.13),
           patch=(2.97, 0.27, 0.29, 0.11), hs=1.12, dz=-0.02, body="BEAN",
           body_kw=dict(torso_top=((0, 0.03, 2.3), (1.0, 0.84, 0.7), 0.35))),
    # D nubi's sibling (the freest): nubi's own head recipe (skull, lower face, cheeks) a little flatter on top,
    #   big shiny eyes, the patch on a small soft muzzle, on the pear body
    d=dict(skull=((0, 0.0, 3.42), (1.16, 0.98, 0.86)),
           more=[((0, 0.2, 3.08), (1.0, 0.72, 0.56), 0.25), ((0.66, 0.42, 2.98), (0.44, 0.4, 0.35), 0.22)],
           muzzle=[((0, 0.76, 3.03), (0.4, 0.38, 0.33), 0.25)],
           eye=(0.6, 3.36, 0.26), eyes=SHINY, ear=(0.9, 0.0, 4.03, 0.14), mouth=(2.86, 0.14, 0.06), nost=(0.12, 3.2),
           patch=(3.03, 0.29, 0.3, 0.11), hs=1.06, dz=0.05, body="SOFT"),
)
ALIAS = {}
# Thrown away on the numpy sheets (2026-12-23, tools/mellow_prev.py, next to nubi):
#   first set, pale muzzle and nubi-style nostrils, before the CEO's direction: loaf, gumdrop, big soft nose, wide
#     bean, nubi's head, tall egg (the zoological head made short), baby ball, shelf muzzle
#   gumdrop (cheeks hung beside a narrow crown like bags), very wide bean head (a pig, and too near lolo), baby
#     ball (a bear cub), round soft nose ball (a bear's snout from three-quarter), tall loaf (a monolith, 5.3 high)
#   an oval patch with two holes in its middle is a pig's snout: the patch is a round-cornered square, the nostrils
#     tiny, high and apart, the mouth low on it. A round head with ears on top is a bear: the flat-topped loaf and
#     the long empty forehead are what says capybara.

# Bodies. SOFT: a pear: sloping shoulders closer in and a little lower than before, the belly the widest place,
# short arms; the neck hides under the head. BEAN: head and body one loaf (no neck), shoulders lower still, stubs.
BODIES = dict(
    SOFT=dict(sh_x=0.86, sh_z=2.22,
              torso=[((0, 0.04, 1.6), (1.14, 0.96, 0.98), 0.1), ((0, 0.10, 1.48), (1.06, 0.92, 0.72), 0.2),
                     ((0, 0.03, 2.2), (0.8, 0.74, 0.6), 0.35)],
              limbs=dict(arm_r=0.27, hand=(0.26, 0.29, 0.27), arm_len=0.86, arm_out=0.42, ball=(0.3, 0.29, 0.29)),
              neck=dict(y0=-0.06, z0=2.4, y1=-0.04, z1=2.95, r0=0.6, r1=0.6),
              collar=(2.84, 0.66, 0.13), cloth_neck=(0.95, 0.8, 2.9)),
    BEAN=dict(sh_x=0.94, sh_z=2.06, head_z=2.6,
              torso=[((0, 0.04, 1.56), (1.16, 0.98, 0.98), 0.1), ((0, 0.10, 1.46), (1.08, 0.94, 0.72), 0.2),
                     ((0, 0.03, 2.2), (1.04, 0.84, 0.66), 0.35)],
              limbs=dict(arm_r=0.28, hand=(0.26, 0.29, 0.27), arm_len=0.74, arm_out=0.5, ball=(0.3, 0.29, 0.29),
                         ball_in=0.2),
              neck=dict(y0=0.0, z0=2.3, y1=0.0, z1=3.1, r0=1.0, r1=1.0, k=0.35),
              collar=(2.66, 1.02, 0.1), cloth_neck=(1.2, 1.2, 2.66)),
)


def body_of(key):
    I = IDEAS[key]
    b = copy.deepcopy(K.BODY["mellow"])
    b.pop("face2", None)
    ch = copy.deepcopy(BODIES[I.get("body", "SOFT")])
    ch.update(I.get("body_kw", {}))
    if "torso_top" in ch:
        b["torso"] = list(ch.get("torso", b["torso"]))[:2] + [ch.pop("torso_top")]
        ch.pop("torso", None)
    for k_, v in ch.items():
        b[k_] = dict(b[k_], **v) if isinstance(v, dict) and isinstance(b.get(k_), dict) else v
    b["head"] = dict(scale=I["hs"], shift=(0, I.get("dy", 0.04), I["dz"]))
    return b


def cute(key):
    I = IDEAS[key]
    FR = K.FR
    s = K.mellow()
    car = I.get("car", CAR)
    old = K.lin("#C48D56")
    P = [q for q in s["prims"] if q.part != "Head"]
    for q in P:
        if q.tag in ("hand", "finger", "foot"):
            q.col = K.lin(I.get("paw", PAW))
    sk = I["skull"]
    P += [K.box(sk[1], sk[2], sk[3], part="Head", k=I.get("hk", 0.1), tag="head") if sk[0] == "box" else
          K.ell(sk[0], sk[1], part="Head", k=I.get("hk", 0.1), tag="head")]
    for tag, key_ in (("head", "more"), ("muzzle", "muzzle")):
        for it in I.get(key_, []):
            if it[0] == "box":                               # a blunt round-cornered block (centre, half, corner, blend)
                P += [K.box(it[1], it[2], it[3], part="Head", k=it[4], tag=tag)]
                continue
            c, r, k_ = it
            for sx in ((-1, 1) if c[0] else (1,)):
                P += [K.ell((sx * c[0], c[1], c[2]), r, part="Head", k=k_, tag=tag)]
    ex, ey, ez, er = I["ear"]
    for sx in (-1, 1):
        P += [K.ell((sx * ex, ey, ez), (er, er * 0.9, er), rot=(0, 0, sx * 20), part="Head", col=I.get("ear_col", EARC),
                    k=I.get("ear_k", 0.16), tag="ear")]
    paints = [q for q in s["paints"] if q.part != "Head"]
    for q in paints:                                         # the belly patch: lighter with the lighter coat
        if q.col is not None and np.allclose(q.col, K.lin("#E2BF94"), atol=1e-4):
            q.col = K.lin(LIGHT)
    pz, phx, phz, pr = I["patch"]
    pt = K.box((0, 1.6, pz), (phx, 1.5, phz), pr, op="paint", col=I.get("patch_col", PATCH), edge=0.02, alpha=1.0,
               part="Head")
    paints.append(pt)
    nx, nz = I["nost"]
    for sx in (-1, 1):
        paints.append(K.hpaint((sx * nx, 1.0, nz), I.get("nost_r", (0.03, 0.9, 0.044)), "#3E2414", 0.012, 1.0,
                               rot=(0, sx * I.get("nost_tilt", 14), 0)))
        paints.append(K.hpaint((sx * ex, ey + er * 0.5, ez), (er * 0.52, er * 0.4, er * 0.52), I.get("ear_in", EARIN),
                               0.03, 0.9))
    bx, bz = I.get("blush", (I["eye"][0] + 0.22, I["eye"][1] - 0.24))
    paints += K.blush(bx, 0.6, bz, "#FF8E9E", I.get("blush_a", 0.62), r=I.get("blush_r", (0.21, 0.5, 0.15)))
    fx, fz = I.get("flower", (ex * 0.74, ez - 0.16))
    rigid = [dict(name="flower", pos=(fx, 0, fz), on_surface=True, lift=0.02, r=(1, 1, 1), flower=I.get("flower_r", 0.115),
                  col="#FFF6FA", col2="#FFD84D")]
    # the jumper: body, shoulders, upper arms and the neck (the bare neck under the collar was the neck missing
    # from "over"); the sleeve belongs to the arm (as kids_3d_toon.mellow2), the collar sits where this body's
    # head begins
    g = dict(s["garments"][0])
    g["over"] = list(g["over"]) + ["neck"]
    bx0 = K.box((0, 0, 1.72), (1.8, 1.6, 0.82), 0.05, op="add", k=0.04)
    K.fit_shape(bx0)
    r0, r1, zt = FR.get("cloth_neck", (1.05, 0.9, 2.9))
    nk = K.cone((0, -0.05, 2.2), (0, -0.03, zt), r0, r1, op="add", k=0.04)
    whole = K.union(bx0, nk, k=0.04, op="add")
    whole.own = True
    cz, cR, cr = FR.get("collar", (2.83, 0.74, 0.13))
    top = K.box((0, 0, cz + 0.06 + 2.0), (3.0, 3.0, 2.0), 0.02, op="sub", k=0.03)   # no cloth inside the head
    top.own = True
    g["region"] = [whole, top]
    cq = K.torus((0, -0.02, cz), cR, cr, scale=(1.0, 0.9, 0.9), k=0.06)
    cq.own = True
    g["extra_after"] = [cq]
    g["extra"] = []
    lm = FR.get("limbs", {})
    for sx in (-1, 1):
        sh = np.array([sx * K.fv("sh_x"), 0.0, K.fv("sh_z")])
        el = sh + np.array([sx * lm.get("arm_out", 0.56) * 0.55, 0.03, -0.46]) * (lm.get("arm_len") or 1.08)
        ar = lm.get("arm_r", 0.25)
        g["extra"].append(K.cone(sh + 0.3 * (el - sh), el, ar + 0.09, ar + 0.1, part=K.side(sx) + " Arm", k=0.05))
    mz, mw, mc = I["mouth"]
    for q in P + paints:                                     # the body's coat: the light caramel
        if q.col is not None and np.allclose(q.col, old, atol=1e-4):
            q.col = K.lin(car)
    s.update(prims=P, paints=paints, rigid=rigid, garments=[g], main=car,
             role="kids cast 3: caramel capybara (calm, wise), cute redesign %s" % key,
             eyes=dict(x=I["eye"][0], z=I["eye"][1], r=I["eye"][2],
                       **{k_: v for k_, v in dict(I["eyes"], **I.get("eye_kw", {})).items() if k_ != "lid_drop"}),
             brow=dict(col=I.get("brow_col", "#C08A52"), **I.get("brow", dict(w=0.1, t=0.028, up=1.5))),
             mouth=dict(z=mz, W=mw, H=I.get("mouth_H", 0.08), D=I.get("mouth_D", 0.2), curve=mc,
                        **I.get("mouth_kw", {})),
             line_col=I.get("line_col", "#5A2A1C"),
             face=dict(lid_drop=I.get("lid_drop", I["eyes"].get("lid_drop", -14))))        # lids well up: never half shut
    return s


def register(k3d):
    global K
    K = k3d
    out = {}
    if os.environ.get("MELLOW_CUTE"):                        # tuning only: {"a": {"eye": [..], ...}} laid over IDEAS
        import json
        for k_, v in json.loads(os.environ["MELLOW_CUTE"]).items():
            IDEAS[k_] = dict(IDEAS[k_], **v)
    for key in list(IDEAS) + list(ALIAS):
        name = "mellow_" + key
        IDEAS.setdefault(key, IDEAS[ALIAS.get(key, key)])
        K.BODY[name] = body_of(key)
        I = IDEAS[key]
        # the hinged mouth later (tools/k3d_hinge.py): the axis as far above the lip line as 0.27 x the distance
        # from the axis to the lips (nubi's rule); the lips of these heads lie at about y 1.0 design units
        K.HINGE[name] = dict(hinge=(0.0, round(I["mouth"][0] + 0.27 * I.get("lip_y", 1.0), 2)))
        out[name] = (lambda key=key: cute(key))
    return out
