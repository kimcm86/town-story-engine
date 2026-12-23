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
BASE = None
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
# The finished mellow (2026-12-23): the CEO chose C. Friend name "mellow". Everything of C stays (egg, eyes, brows,
# lids, colours, blush, daisy, jumper); only the faults are repaired, each by a key read in cute():
#   ear2      small flat round ears that grow out of the crown (wide blend), a shallow dish in front, darker inside
#   patch     a little narrower beside the eyes, a softer edge
#   mitten    round mitten paws (kids_3d.limbs mitten), the dark tint fades in along the forearm (paw_fade)
#   hem       the jumper ends lower, the pale belly ends above the hem; dot = a true circle seen from the front
#   skin_w    the jumper takes the skin's joint weights (no skin-coloured slits at the armpit)
#   mouth     the hinged mouth: W 0.16 (0.12 shows nothing from the side), the smile line as short as C's
IDEAS["m"] = dict(
    IDEAS["c"], final=True,
    ear2=dict(c=(0.59, -0.02, 4.0), r=(0.145, 0.105, 0.15), tilt=22, k=0.2, dish=(0.085, 0.05, 0.09), dish_y=0.125),
    patch=(2.97, 0.255, 0.29, 0.11), patch_edge=0.034,
    mitten=True, paw_fade=0.16, spread=28, web_in=0.08, seam=-0.05, jaw=dict(z_fade=(0.14, 0.5)), cloth_smooth=14, cloth_smooth_top=(1.95, 2.25), under=(0.86, 0.5, 0.27, "#E9A860"),
    hem=0.90, dot=(0.0, 1.70, 0.2), skin_w=True,
    mouth=(2.82, 0.16, 0.08), mouth_kw=dict(line_w=0.83, smile_z=0.17, cap_reach=0.1, cap_lift=0.011, shut_relax=0.18), neck_blend=(1.98, 2.68), mouth_col="#C4455A",
    flower=(0.414, 3.92),
)
ALIAS = {}
NAMES = {"m": "mellow"}                           # key -> friend name (the others are mellow_<key>)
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
    b = copy.deepcopy(BASE)
    b.pop("face2", None)
    ch = copy.deepcopy(BODIES[I.get("body", "SOFT")])
    ch.update(I.get("body_kw", {}))
    if "torso_top" in ch:
        b["torso"] = list(ch.get("torso", b["torso"]))[:2] + [ch.pop("torso_top")]
        ch.pop("torso", None)
    for k_, v in ch.items():
        b[k_] = dict(b[k_], **v) if isinstance(v, dict) and isinstance(b.get(k_), dict) else v
    b["head"] = dict(scale=I["hs"], shift=(0, I.get("dy", 0.04), I["dz"]))
    if I.get("mitten"):
        b["limbs"] = dict(b["limbs"], mitten=I["mitten"])
    if I.get("spread"):
        b["limbs"] = dict(b["limbs"], spread=I["spread"], web_in=I.get("web_in", 0.0))
    if I.get("neck_blend"):
        b["neck_blend"] = I["neck_blend"]
        b["leg_top"] = (I["hem"] + 0.1, I["hem"] - 0.04)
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
        if q.tag == "hand" and I.get("paw_fade"):            # the paw's tint is painted along the arm instead (below)
            q.col = K.lin("#C48D56")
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
    E2 = I.get("ear2")
    for sx in (-1, 1):
        if E2:                                               # a flat round ear leaning out, grown from the crown
            (cx, cy, cz), rr = E2["c"], E2["r"]
            P += [K.ell((sx * cx, cy, cz), rr, rot=(0, sx * E2["tilt"], 0), part="Head", k=E2["k"], tag="ear"),
                  K.ell((sx * (cx + 0.02), cy + E2["dish_y"], cz + 0.035), E2["dish"], rot=(0, sx * E2["tilt"], 0),
                        part="Head", op="sub", k=0.05)]
            continue
        P += [K.ell((sx * ex, ey, ez), (er, er * 0.9, er), rot=(0, 0, sx * 20), part="Head", col=I.get("ear_col", EARC),
                    k=I.get("ear_k", 0.16), tag="ear")]
    paints = [q for q in s["paints"] if q.part != "Head"]
    for q in paints:                                         # the belly patch: lighter with the lighter coat
        if q.col is not None and np.allclose(q.col, K.lin("#E2BF94"), atol=1e-4):
            q.col = K.lin(LIGHT)
    pz, phx, phz, pr = I["patch"]
    pt = K.box((0, 1.6, pz), (phx, 1.5, phz), pr, op="paint", col=I.get("patch_col", PATCH),
               edge=I.get("patch_edge", 0.02), alpha=1.0, part="Head")
    paints.append(pt)
    nx, nz = I["nost"]
    for sx in (-1, 1):
        paints.append(K.hpaint((sx * nx, 1.0, nz), I.get("nost_r", (0.03, 0.9, 0.044)), "#3E2414", 0.012, 1.0,
                               rot=(0, sx * I.get("nost_tilt", 14), 0)))
        if E2:                                               # the dish of the ear: darker, a soft edge
            (cx, cy, cz), dd = E2["c"], E2["dish"]
            paints.append(K.hpaint((sx * (cx + 0.02), cy + E2["dish_y"], cz + 0.035), (dd[0] * 1.0, dd[1] * 1.2, dd[2] * 1.0),
                                   I.get("ear_in", EARIN), 0.03, 1.0, rot=(0, sx * E2["tilt"], 0)))
            continue
        paints.append(K.hpaint((sx * ex, ey + er * 0.5, ez), (er * 0.52, er * 0.4, er * 0.52), I.get("ear_in", EARIN),
                               0.03, 0.9))
    bx, bz = I.get("blush", (I["eye"][0] + 0.22, I["eye"][1] - 0.24))
    paints += K.blush(bx, 0.6, bz, "#FF8E9E", I.get("blush_a", 0.62), r=I.get("blush_r", (0.21, 0.5, 0.15)))
    if I.get("paw_fade"):
        # the dark paw fades in evenly along the forearm: a painted ramp across the arm's own axis (the shapes'
        # own colours meet in a narrow, wavy band and the finger pads made stripes)
        lm = FR.get("limbs", {})
        al, ao, ed = lm.get("arm_len") or 1.08, lm.get("arm_out", 0.56), I["paw_fade"]
        for sx in (-1, 1):
            sh = np.array([sx * K.fv("sh_x"), 0.0, K.fv("sh_z")])
            wr = sh + np.array([sx * ao, 0.09, -0.86]) * al
            hd = wr + np.array([sx * 0.03, 0.03, -0.16])
            d = (hd - sh) / np.linalg.norm(hd - sh)
            p0 = wr - d * I.get("paw_at", 0.02)

            def fn(p, p0=p0, d=d, hd=hd):
                return np.maximum(-(p - p0) @ d, np.linalg.norm(p - hd, axis=1) - 0.75)
            paints.append(K.Prim(fn, hd - 0.8, hd + 0.8, part=K.side(sx) + " Arm", col=I.get("paw", PAW), op="paint",
                                 edge=ed, alpha=1.0))
    if I.get("hem"):                                         # the pale belly ends above the hem
        for q in paints:
            if q.part == "Torso" and q.col is not None and np.allclose(q.col, K.lin(LIGHT), atol=1e-4):
                q.fn = (lambda p, f0=q.fn, z0=I["hem"] + 0.3: np.maximum(f0(p), z0 - p[:, 2]))
    if I.get("under"):
        # under the hem, between the legs: the underside of the belly turns away from the eye and the fur's sheen
        # made it a pale patch (the paint there was the coat's colour all along). Painted a little deeper, it reads
        # as the legs' colour.
        uz, ux, uzr, uc = I["under"]
        paints.append(K.ell((0, 0, uz), (ux, 3.0, uzr), part="Torso", op="paint", col=uc, edge=0.12))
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
    if I.get("hem"):                                         # the finished one: the hem at its own height
        hz_ = I["hem"]
        bx0 = K.box((0, 0, hz_ + 1.5), (2.6, 2.2, 1.5), 0.05, op="add", k=0.04)
        bx0.own = True
        band = K.box((0, 0, hz_ + 0.03), (2.6, 2.2, 0.1), 0.01, op="paint", col="#5A8F55", edge=0.02)
        band.own = True
        dx_, dz_, dr_ = I["dot"]
        dot = K.ell((dx_, 0.9, dz_), (dr_, 1.2, dr_), op="paint", col="#FFE27A", edge=0.022)
        dot.own = True
        g["paints"] = [band, dot]                            # (the old collar band is under the rolled collar)
        # the hem lies over the tops of the legs; the head too: where the cheek melts into the shoulder the skin
        # belongs to the head, and cloth made only over body and arm lay UNDER that skin (the skin-coloured wedge
        # on top of each shoulder). The cut at the collar keeps the cloth off the face.
        g["over"] = g["over"] + ["leg"] + (["head"] if I.get("taper") else [])
        if I.get("taper"):                                   # tried: cloth over the head too, thinned to nothing at a
            g["taper"] = I["taper"]                          # collar line. A clean line, but not C's seam under the cheeks
        g["vox"] = 0.024
        g["box"], g["box_own"] = ((-2.6, -1.9, hz_ - 0.2), (2.6, 2.0, 3.2)), True
        if I.get("skin_w"):
            g["weights"], g["weight_smooth"] = "skin", I.get("cloth_smooth", 1)
            if I.get("cloth_smooth_top"):
                g["weight_smooth_top"] = I["cloth_smooth_top"]
            g["hide_skin"] = 0.035
            g["not_with"] = ["Left Leg", "Right Leg"]
    r0, r1, zt = FR.get("cloth_neck", (1.05, 0.9, 2.9))
    nk = K.cone((0, -0.05, 2.2), (0, -0.03, zt), r0, r1, op="add", k=0.04)
    whole = K.union(bx0, nk, k=0.04, op="add")
    whole.own = True
    cz, cR, cr = FR.get("collar", (2.83, 0.74, 0.13))
    top = K.box((0, 0, cz + (0.16 if I.get("taper") else 0.06) + 2.0), (3.0, 3.0, 2.0), 0.02, op="sub", k=0.03)   # no cloth inside the head
    top.own = True
    g["region"] = [whole, top]
    if I.get("seam"):
        # no cloth deep inside the head (seam < 0: deeper than that under the head's skin). The jumper is a solid
        # that runs on up inside the head, and the open mouth's pocket cut into it: a green stripe on the tongue.
        # (seam > 0, the cloth stopping short of the head's skin, was tried against the shoulder wedge: no help.)
        hq = [q for q in P if q.part == "Head" and q.op == "add" and q.tag in ("head", "muzzle")]

        def hf(p, hq=hq, m=I["seam"]):
            return K.field(hq, p) - m
        cut = K.Prim(hf, (-3, -3, 0), (3, 3, 6), op="sub", k=0.03)
        cut.own = True
        g["region"].append(cut)
    cq = K.torus((0, -0.02, cz), cR, cr, scale=(1.0, 0.9, 0.9), k=0.06)
    cq.own = True
    g["extra_after"] = [] if (I.get("taper") or I.get("seam")) else [cq]   # (the collar torus lies inside the head)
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
             role="kids cast 3: caramel capybara (calm, wise)" + ("" if I.get("final") else ", cute redesign %s" % key),
             eyes=dict(x=I["eye"][0], z=I["eye"][1], r=I["eye"][2],
                       **{k_: v for k_, v in dict(I["eyes"], **I.get("eye_kw", {})).items() if k_ != "lid_drop"}),
             brow=dict(col=I.get("brow_col", "#C08A52"), **I.get("brow", dict(w=0.1, t=0.028, up=1.5))),
             mouth=dict(z=mz, W=mw, H=I.get("mouth_H", 0.08), D=I.get("mouth_D", 0.2), curve=mc,
                        **I.get("mouth_kw", {})),
             line_col=I.get("line_col", "#5A2A1C"), **({"mouth_col": I["mouth_col"]} if I.get("mouth_col") else {}),
             face=dict(lid_drop=I.get("lid_drop", I["eyes"].get("lid_drop", -14))))        # lids well up: never half shut
    return s


def register(k3d):
    global K, BASE
    K = k3d
    out = {}
    if BASE is None:
        BASE = copy.deepcopy(K.BODY["mellow"])               # the barrel body the candidates start from
    if os.environ.get("MELLOW_CUTE"):                        # tuning only: {"a": {"eye": [..], ...}} laid over IDEAS
        import json
        for k_, v in json.loads(os.environ["MELLOW_CUTE"]).items():
            IDEAS[k_] = dict(IDEAS[k_], **v)
    for key in list(IDEAS) + list(ALIAS):
        name = NAMES.get(key, "mellow_" + key)
        IDEAS.setdefault(key, IDEAS[ALIAS.get(key, key)])
        K.BODY[name] = body_of(key)
        I = IDEAS[key]
        # the hinged mouth later (tools/k3d_hinge.py): the axis as far above the lip line as 0.27 x the distance
        # from the axis to the lips (nubi's rule); the lips of these heads lie at about y 1.0 design units
        K.HINGE[name] = dict(hinge=(0.0, round(I["mouth"][0] + 0.27 * I.get("lip_y", 1.0), 2)), **I.get("jaw", {}))
        out[name] = (lambda key=key: cute(key))
    return out
