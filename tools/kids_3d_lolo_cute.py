"""Lolo the axolotl, cuter: three candidates for the CEO (2026-12-24: "can the axolotl friend be made cuter?").
    A  same head; soft pale pink, three full feather gills each side, soft brows
    B  A + a rounder head (round forehead, the snout drawn in: no jutting chin), eyes nearer the front
    C  B + bigger baby eyes, a shorter smile, plump cheeks, no brows
Nothing existing changes: load with KIDS3D_EXTRA=kids_3d_toon,kids_3d_lolo_cute. Names lolo_a, lolo_b, lolo_c
(previews, side by side); LOLO_CUTE=a|b|c also makes the name "lolo" itself build that candidate, so the film
finds it under her own name. Body, dress, tail and the eye drawing are lolo()'s own.
"""
import copy
import math
import os

import numpy as np

K = None
# the film look (toon3d) strengthens every colour (saturation x1.22, toon shade): these look pale here on purpose
PINK, GILL, LOBE, LIGHT, FIN = "#FFDCE6", "#FFC2D5", "#FFB4CB", "#FFF3F7", "#FFC9DA"
STEM, BARB = "#FF98B8", "#FFC8D9"
# barbs: (place along the stem, length as a share of the gill, radius); lean = degrees away from the stem
FEATHER = dict(barbs=((0.3, 0.2, 0.085), (0.47, 0.25, 0.09), (0.63, 0.23, 0.085), (0.78, 0.17, 0.075), (0.9, 0.1, 0.065)),
               lean=52, k=0.03, stem=(0.12, 0.075))
OLD = {"#FF5F9E": GILL, "#FF86B5": LOBE, "#FFE3EE": LIGHT, "#FF8FBC": FIN}

IDEAS = {
    "a": dict(gx=1.14, brow=dict(col="#F29DBB", w=0.12, t=0.026, up=1.45)),
    "b": dict(gx=1.03, gz=0.02,
              head=[((0, 0.0, 3.32), (1.22, 0.98, 0.84), 0.1), ((0, 0.1, 3.0), (0.84, 0.72, 0.5), 0.25)],
              muzzle=((0, 0.42, 3.14), (0.84, 0.6, 0.48), 0.3), cheek=((0.66, 0.34, 3.04), (0.42, 0.42, 0.38)),
              eye=dict(x=0.56, z=3.46, r=0.16), nost=(0.12, 1.0, 3.3), blush=(0.82, 0.7, 3.1), frk=-0.12,
              brow=dict(col="#F4A6C1", w=0.1, t=0.022, up=1.5)),
    "f": None,      # the CEO's choice (B) finished: feather gills, thin brows; filled in below
    "c": dict(gx=1.0, gz=0.04,
              head=[((0, 0.0, 3.34), (1.18, 1.0, 0.88), 0.1), ((0, 0.1, 3.0), (0.86, 0.74, 0.52), 0.25)],
              muzzle=((0, 0.4, 3.12), (0.84, 0.6, 0.5), 0.3), cheek=((0.7, 0.4, 3.0), (0.46, 0.46, 0.42)),
              eye=dict(x=0.56, z=3.42, r=0.2), nost=(0.1, 1.0, 3.26), blush=(0.84, 0.7, 3.04), frk=None,
              mouth=dict(z=2.96, W=0.36, H=0.12, D=0.32, curve=0.17),
              brow=dict(col=PINK, w=0.003, t=0.002, up=1.0)),
}

IDEAS["f"] = dict(IDEAS["b"], feather=True, brow=dict(col="#F7B2CA", w=0.1, t=0.015, up=1.55))


def gills(gx, gz=0.0, feather=False):
    """Three gills each side, fanning a little front to back. Candidates: a soft flat paddle with round lobes.
    feather (the chosen B, finished): a smooth tapered stem in the deeper pink with neat round barbs left and
    right in the paler pink, leaning to the tip and getting smaller to a soft end. Chunky on purpose (540x960)."""
    P = []
    for sx in (-1, 1):
        for (a, ln, fan) in ((58, 0.95, -0.16), (14, 1.05, 0.0), (-30, 0.88, 0.2)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d = np.array([sx * ca, -0.3, sa]); n = np.array([-sx * sa, 0, ca])
            b0 = np.array([sx * gx, -0.14 + fan * 0.4, 3.42 + gz + 0.2 * sa])
            tip = b0 + d * ln + np.array([0, fan * 0.6, 0])
            if feather:
                ax = (tip - b0) / np.linalg.norm(tip - b0)
                for t, bl, br in FEATHER["barbs"]:
                    for o in (-1, 1):
                        c0 = b0 + (tip - b0) * t
                        c1 = c0 + (n * o * math.sin(math.radians(FEATHER["lean"])) + ax * math.cos(math.radians(FEATHER["lean"]))) * bl * ln
                        P.append(K.cone(c0, c1, br, br * 0.9, flat=(1, 0.62, 1), part="Head", col=BARB, k=FEATHER["k"], tag="gill"))
                P.append(K.cone(b0, tip + ax * 0.04, FEATHER["stem"][0], FEATHER["stem"][1], flat=(1, 0.8, 1), part="Head", col=STEM, k=0.035, tag="gill"))
                continue
            P.append(K.cone(b0, tip, 0.2, 0.15, flat=(1, 0.55, 1), part="Head", col=GILL, k=0.1, tag="gill"))
            for t, w in ((0.34, 0.15), (0.6, 0.17), (0.86, 0.13)):
                for o in (-1, 1):
                    c = b0 + (tip - b0) * t + n * o * w + d * 0.05
                    P.append(K.ell(c, (0.15, 0.065, 0.15), part="Head", col=LOBE, k=0.1, tag="gill"))
            P.append(K.ell(tip + d * 0.1, (0.15, 0.07, 0.15), part="Head", col=LOBE, k=0.1, tag="gill"))
    return P


def cute(key):
    I = IDEAS[key]
    s = K.lolo()
    P = [q for q in s["prims"] if getattr(q, "tag", None) != "gill"]
    if I.get("head"):
        P = [q for q in P if not (q.part == "Head" and (getattr(q, "tag", None) in ("head", "muzzle") or q.op == "sub"))]
        H = [K.ell(c, r, part="Head", k=k, tag="head") for c, r, k in I["head"]]
        c, r, k = I["muzzle"]
        H.append(K.ell(c, r, part="Head", k=k, tag="muzzle"))
        (cx, cy, cz), cr = I["cheek"]
        nx, ny, nz = I["nost"]
        for sx in (-1, 1):
            H.append(K.ell((sx * cx, cy, cz), cr, part="Head", k=0.22, tag="head"))
            H.append(K.ell((sx * nx, ny + 0.03, nz), (0.035, 0.06, 0.03), part="Head", op="sub", k=0.03))
        P = H + P
    P += gills(I["gx"], I.get("gz", 0.0), I.get("feather", False))
    for q in P:
        for o_, n_ in OLD.items():
            if q.col is not None and np.allclose(q.col, K.lin(o_)):
                q.col = K.lin(n_)
    s["prims"], s["main"] = P, PINK
    belly = s["paints"][0]; belly.col = K.lin(LIGHT)
    bx, by, bz = I.get("blush", (0.92, 0.7, 3.12))
    paints = [belly, K.hpaint((0, 0.9, 2.95), (0.6, 0.5, 0.26), LIGHT, 0.08, 0.8)]
    paints += K.blush(bx, by, bz, "#FF8FB2", 0.5)
    nx, ny, nz = I.get("nost", (0.13, 1.1, 3.3))
    for sx in (-1, 1):
        if I.get("frk", 0.0) is not None:
            for (x, z) in ((0.86, 3.3), (1.0, 3.24), (0.93, 3.4)):
                paints.append(K.hpaint((sx * (x + I.get("frk", 0.0)), 0.75, z - 0.02), (0.045, 0.3, 0.045), "#F58FB3", 0.012, 0.8))
        paints.append(K.hpaint((sx * nx, ny, nz), (0.045, 0.12, 0.04), "#EE8FB0", 0.015))
    s["paints"] = paints
    s["eyes"] = dict(s["eyes"], **I.get("eye", {}))
    s["brow"] = I["brow"]
    if I.get("mouth"):
        s["mouth"] = dict(s["mouth"], **I["mouth"])
    s["line_col"] = s.get("line_col", "#C9517F")
    return s


def register(k3d):
    global K
    K = k3d
    out = {}
    if os.environ.get("LOLO_CUTE_J"):                        # tuning only: {"b": {"eye": {..}}} laid over IDEAS
        import json
        for k_, v in json.loads(os.environ["LOLO_CUTE_J"]).items():
            IDEAS[k_] = dict(IDEAS[k_], **v)
    for key in IDEAS:
        K.BODY["lolo_" + key] = copy.deepcopy(K.BODY["lolo"])
        K.HINGE["lolo_" + key] = dict(K.HINGE["lolo"])
        out["lolo_" + key] = (lambda key=key: cute(key))
    if os.environ.get("LOLO_CUTE"):
        out["lolo"] = (lambda: cute(os.environ["LOLO_CUTE"].lower()))
    return out
