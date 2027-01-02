"""Film 7: a shot as a pencil sketch WITHOUT Blender, and its numbers. For planning only: bodies are round blobs with the real sizes, joints, looks and cameras of the bake.

    python3 studio/reviews/rainy_picnic/sketch.py draw <folder> [shots, e.g. 3,4,13]     4 pictures a second of each shot -> <folder>/s03.png ...
    python3 studio/reviews/rainy_picnic/sketch.py check [shots]                          what hides what: mouth of the speaker, faces, hands, feet, edges
    python3 studio/reviews/rainy_picnic/sketch.py look <bake.json> <frame,frame> <out.png>      a bake that is already there
Needs KIDS_AVATARS (default: assets/avatars_film7). plan.json must be written first (mkplan.py)."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves", "camera", "tools")]
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film7"))
os.environ["RP"] = "porch"
import anim  # noqa: E402
import heights  # noqa: E402
import rainstream as R  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "rainy_picnic")
PW, PH = 216, 384


def ball(c, r, n=900, keep=None):
    """points on an egg"""
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, math.pi * (1 + 5 ** 0.5) * i
    q = np.sqrt(1 - z * z)
    d = np.stack([q * np.cos(a), q * np.sin(a), z], 1)
    if keep is not None:
        d = d[keep(d)]
    return d * r + c, d


def rod(a, b, r, n=500):
    a, b = np.array(a, float), np.array(b, float)
    u = np.arange(n) / n
    ax = (b - a) / max(1e-6, np.linalg.norm(b - a))
    e = np.cross(ax, (0.3, 0.9, 0.1))
    e /= np.linalg.norm(e)
    f = np.cross(ax, e)
    t = u * n * 2.399963
    d = np.cos(t)[:, None] * e + np.sin(t)[:, None] * f
    return a + (b - a) * u[:, None] + d * r, d


COL = dict(tori=(168, 142, 124), nubi=(238, 228, 190), mellow=(205, 170, 125), pado=(170, 205, 160))
# in the model (feet at 0, looks along +y): eye (x, y, z, r), nose (y, z, r), mouth (y, z, half width), skull (middle, radii)
FACE = dict(tori=dict(eye=(0.52, 0.72, 3.45, 0.30), nose=(1.72, 2.95, 0.19), mouth=(1.38, 2.68, 0.20), skull=((0, 0.05, 3.3), (1.02, 0.85, 0.95)), snout=((0, 0.95, 2.95), (0.42, 0.80, 0.34))),
            nubi=dict(eye=(0.53, 0.86, 3.72, 0.33), nose=(1.42, 3.38, 0.16), mouth=(1.18, 3.02, 0.26), skull=((0, 0.0, 3.6), (1.20, 1.02, 1.05)), snout=((0, 0.85, 3.2), (0.52, 0.55, 0.36))),
            mellow=dict(eye=(0.50, 1.02, 3.62, 0.25), nose=(1.40, 3.42, 0.11), mouth=(1.25, 3.05, 0.22), skull=((0, 0, 3.55), (1.28, 1.12, 1.30)), snout=((0, 0.9, 3.15), (0.50, 0.45, 0.36))),
            pado=dict(eye=(0.68, 0.62, 4.38, 0.33), nose=(1.30, 3.72, 0.03), mouth=(1.22, 3.22, 0.62), skull=((0, 0.08, 3.35), (1.45, 1.20, 0.90)), snout=None))
MODEL = {}


def model(n):
    """{part: [(points, normals, colour, tag)]} in the axes of the joint (its turning point at 0)"""
    if n in MODEL:
        return MODEL[n]
    f, col, d = FACE[n], COL[n], heights._data(n)
    s = heights.size_of(n)
    P = {k: [] for k in ("Torso", "Head")}

    def add(part, pn, c, tag):
        piv = np.array(d["pivots"][part], float)
        P[part].append(((pn[0] - piv) * s, pn[1], c, tag))
    lo, hi = d["boxes"]["Torso"]
    add("Torso", ball([(a + b) / 2 for a, b in zip(lo, hi)] if n != "nubi" else (0, 0, 1.6), ((hi[0] - lo[0]) / 2, 0.62 if n != "mellow" else 1.05, (hi[2] - lo[2]) / 2), 2500), tuple(int(v * 0.9) for v in col), "body")
    add("Head", ball(*f["skull"], 5000), col, "head")
    if f["snout"]:
        add("Head", ball(*f["snout"], 1500), tuple(min(255, int(v * 1.08)) for v in col), "head")
    if n == "tori":                                              # the spines: all round the back, open at the face
        r = np.random.default_rng(1)
        p, q = ball((0, -0.12, 3.38), (1.44, 1.08, 1.20), 11000, lambda v: (v[:, 1] < 0.18) & ((v[:, 2] > -0.55) | (v[:, 1] < -0.3)))
        p = (0, -0.12, 3.38) + (p - (0, -0.12, 3.38)) * (0.82 + 0.18 * r.random(len(p)))[:, None]
        add("Head", (p, q), (118, 92, 78), "spines")
    if n == "nubi":
        for sd in (-1, 1):
            add("Head", ball((sd * 1.42, 0.08, 3.65), (0.36, 0.26, 0.85), 1500), (214, 196, 150), "ear")
    if n == "mellow":
        for sd in (-1, 1):
            add("Head", ball((sd * 0.85, 0, 4.62), (0.26, 0.2, 0.26), 400), col, "ear")
    if n == "pado":
        for sd in (-1, 1):
            add("Head", ball((sd * 0.72, 0.15, 4.30), (0.56, 0.55, 0.58), 1500), col, "head")
    x, y, z, r = f["eye"]
    for sd in (-1, 1):
        add("Head", ball((sd * x, y, z), (r, 0.16 if n != "pado" else 0.14, r * 1.05), 900, lambda v: v[:, 1] > -0.1), (255, 255, 255), "eye")
    y, z, r = f["nose"]
    add("Head", ball((0, y, z), (r * 1.15, r, r), 350), (60, 35, 30) if n != "mellow" else (250, 240, 230), "nose")
    y, z, hw = f["mouth"]
    m = np.linspace(-1, 1, 41)
    for k in range(6):
        add("Head", (np.stack([m * hw, y + 0.03 - 0.25 * hw * m * m, z + 0.10 * m * m - 0.022 * k * (1 - m * m)], 1), np.tile((0, 0.8, -0.3), (41, 1))), (190, 40, 50), "mouth")
    MODEL[n] = P
    return P


def paint(items, cam, w=PW, h=PH):
    """items: [(points, normals, colour, label)] -> picture, label numbers, the labels"""
    pos, tar = np.array(cam["pos"]), np.array(cam["target"])
    f = (tar - pos) / np.linalg.norm(tar - pos)
    r = np.array((f[1], -f[0], 0.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = 0.5 / math.tan(math.radians(cam["fov"]) / 2) * h
    im = np.zeros((h, w, 3), np.uint8)
    im[:] = (214, 232, 244)
    zb, lab, names = np.full((h, w), 1e9), np.full((h, w), -1, int), []
    sun = np.array((0.3, 0.55, 0.78))
    for p, n, c, name in items:
        if name not in names:
            names.append(name)
        li = names.index(name)
        d = p - pos
        zz = d @ f
        ok = zz > 0.3
        zz = np.where(ok, zz, 1)
        x, y = w / 2 + d @ r * k / zz, h / 2 - d @ u * k / zz
        area = np.linalg.norm(p.max(0) - p.min(0)) if len(p) > 1 else 0.1
        gap = area * 1.6 / math.sqrt(max(4, len(p)))                     # how far its points lie apart
        g = max(1, min(14, int(math.ceil(gap * k / max(0.5, float(np.median(zz[ok])) if ok.any() else 1)))))
        sh = (0.72 + 0.28 * np.clip(n @ sun, -0.4, 1))[:, None] if n is not None else np.ones((len(p), 1))
        cc = np.clip(np.asarray(c, float) * sh, 0, 255).astype(np.uint8)
        if cc.shape[0] != len(p):
            cc = np.repeat(cc, len(p), 0)
        for a in range(g):
            for b in range(g):
                xi, yi = (x + a - (g - 1) / 2).astype(int), (y + b - (g - 1) / 2).astype(int)
                m = ok & (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
                xa, ya, za, ca = xi[m], yi[m], zz[m], cc[m]
                o = np.argsort(-za)
                xa, ya, za, ca = xa[o], ya[o], za[o], ca[o]
                q = za < zb[ya, xa] - 1e-4
                xa, ya, za, ca = xa[q], ya[q], za[q], ca[q]
                im[ya, xa], zb[ya, xa], lab[ya, xa] = ca, za, li
    return im, lab, names


def grid(x0, x1, y0, y1, z, s=0.12):
    X, Y = np.meshgrid(np.arange(x0, x1, s), np.arange(y0, y1, s))
    return np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)


_G = {}


def ground(state):
    if state in _G:
        return _G[state]
    out = []
    g = grid(-32, 30, -34, 16, 0.0, 0.16)
    st = np.array([R.at(s)[:2] + (R.half(s),) for s in np.arange(0, R.LENGTH + 1.4, 0.25)])
    near = np.min(np.hypot(g[:, None, 0] - st[None, :, 0], g[:, None, 1] - st[None, :, 1]) - st[None, :, 2], 1) if len(g) < 200000 else None
    wet = near < 0
    out.append((g[~wet], None, (150, 190, 140), "grass"))
    out.append((g[wet] + (0, 0, 0.08), None, (130, 175, 215) if state == "running" else (185, 185, 180), "water"))
    x0, y0, x1, y1 = R.PORCH
    out.append((grid(x0, x1, y0, y1, R.DECK, 0.1), None, (200, 170, 130), "deck"))
    ed = grid(x0, x1, 0, R.DECK, 0, 0.06)
    out.append((np.stack([ed[:, 0], np.full(len(ed), y1), ed[:, 1]], 1), None, (160, 130, 95), "deck"))
    for px, py in R.POSTS:
        p, n = rod((px, py, 0), (px, py, R.ROOF["z"]), 0.22, 1500)
        out.append((p, n, (235, 235, 230), "post"))
    q = grid(R.ROOF["x0"], R.ROOF["x1"], R.ROOF["back"], R.ROOF["front"], 0, 0.14)
    q[:, 2] = R.ROOF["z"] + (R.ROOF["front"] - q[:, 1]) * R.ROOF["rise"]
    out.append((q, None, (190, 120, 110), "roof"))
    p, n = rod((-9, -26, 0), (-9, -26, 7), 4.2, 9000)
    out.append((p, n, (235, 220, 200), "house"))
    _G[state] = out
    return out


def thing(kind, pos, yaw, tip=0.0):
    """a prop in the world"""
    L = []

    def B(c, r, col, n=500):
        L.append((*ball(c, r, n), col))
    if kind.startswith("leaf_boat"):
        k = 1.3 if kind.endswith("big") else 1.0
        B((0, 0, 0.08 * k), (0.62 * k, 0.9 * k, 0.16 * k), (110, 180, 90))
        if "strawberry" in kind:
            B((0, 0, 0.50 * k), (0.36 * k, 0.36 * k, 0.40 * k), (230, 60, 70))
        if "slice" in kind:
            B((0, 0, 0.30), (0.42, 0.42, 0.14), (250, 165, 60))
        if "banana" in kind:
            B((0, 0, 0.35), (0.3, 0.8, 0.2), (250, 220, 90))
    elif kind.startswith("leaf_plate"):
        B((0, 0, 0.05), (1.0, 1.05, 0.08), (110, 180, 90), 900)
        if "slice" not in kind:
            B((0.37, -0.14, 0.42), (0.34, 0.34, 0.38), (230, 60, 70))
        if "berry" not in kind:
            B((-0.4, 0.03, 0.2), (0.42, 0.42, 0.12), (250, 165, 60))
    elif kind in ("strawberry_held", "strawberry"):
        B((0, 0, 0.42), (0.36, 0.36, 0.43), (230, 60, 70))
    elif kind == "strawberry_top":
        B((0, 0, 0.16), (0.42, 0.42, 0.14), (40, 150, 60), 400)
    elif kind == "orange_slice_held":
        B((0, -0.11, 0.50), (0.44, 0.12, 0.44), (250, 165, 60))
    elif kind == "picnic_blanket_bundle":
        B((0, 0, 0.55), (1.15, 0.64, 0.58), (250, 190, 165), 2000)
    elif kind == "banana":
        B((0, 0, 0.2), (0.3, 0.8, 0.2), (250, 220, 90))
    elif kind == "picnic_blanket_flat":
        L.append((grid(-3, 3, -2.2, 2.2, 0.05, 0.08), None, (250, 190, 165)))
    elif kind == "path_flowers":
        for x, y, h, c in ((-0.42, 0.10, 0.62, (246, 182, 200)), (0.12, -0.12, 0.44, (255, 243, 218)), (0.46, 0.22, 0.70, (247, 196, 108))):
            L.append((*rod((x, y, 0), (x, y, h), 0.035, 80), (125, 179, 122)))
            B((x, y + 0.05, h + 0.05), (0.24, 0.1, 0.18), c, 150)
    elif kind.startswith("picnic_basket"):
        t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
        ox, oy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.6, 1.3 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.6
        for z in np.linspace(0, 1.6, 20):
            L.append((np.stack([ox * (0.86 + 0.09 * z), oy * (0.86 + 0.09 * z), np.full(90, z)], 1), np.stack([ox, oy / 1.3, 0 * ox], 1), (215, 155, 90)))
        L.append((np.concatenate([np.stack([ox * q, oy * q, np.full(90, 0.1 if "empty" in kind else 1.35)], 1) for q in np.linspace(0, 0.85, 16)]), None, (150, 100, 60) if "empty" in kind else (235, 110, 80)))
        lid = math.radians({"picnic_basket": 15, "picnic_basket_lid50": 50, "picnic_basket_lid95": 95}.get(kind, 142))
        for q in np.linspace(0, 1, 22):
            X, Y = ox * 1.05 * q, oy * 1.05 * q - 1.26
            L.append((np.stack([X, 1.26 + Y * math.cos(lid), 1.66 - Y * math.sin(lid)], 1), None, (230, 175, 110)))
    a, q = math.radians(yaw), math.radians(tip)
    X = np.array(((1, 0, 0), (0, math.cos(q), -math.sin(q)), (0, math.sin(q), math.cos(q))))
    out = []
    for p, n, c in L:
        p, n = p @ X.T, None if n is None else n @ X.T
        q = np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a), p[:, 2]], 1) + pos
        m = None if n is None else np.stack([n[:, 0] * math.cos(a) - n[:, 1] * math.sin(a), n[:, 0] * math.sin(a) + n[:, 1] * math.cos(a), n[:, 2]], 1)
        out.append((q, m, c, "prop:" + kind))
    return out


def body(n, st):
    """-> items, {named points in the world}"""
    av = anim.sized(n, heights.size_of(n))
    _c, parts, th = anim.body_shape(av)
    geo, bend, j = anim.limb_geo(av), st.get("bend") or {}, st["joints"]
    sq = 1.0 - st.get("squash", 0.0)
    T = np.array(anim._euler(j["Torso"]))
    ya = st["yaw"]
    Y = np.array(((math.cos(ya), -math.sin(ya), 0), (math.sin(ya), math.cos(ya), 0), (0, 0, 1)))

    def out(v):                                                  # torso axes -> world
        v = np.asarray(v, float) @ T.T + (0, 0, th)
        v = v * (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        return v @ Y.T + np.array(st["loc"])
    items, pt = [], {}
    M = model(n)
    for p, q, c, tag in M["Torso"]:
        items.append((out(p), q @ T.T @ Y.T, c, n + ":" + tag))
    H = np.array(anim.joint_matrix("Head", j["Head"]))
    hp = np.array(parts["Head"][0])
    HW = Y @ T @ H
    for p, q, c, tag in M["Head"]:
        items.append((out(p @ H.T + hp), q @ HW.T, c, n + ":" + tag))
    s, piv, f = heights.size_of(n), np.array(heights._data(n)["pivots"]["Head"], float), FACE[n]
    hd = lambda v: out(((np.array(v, float) - piv) * s) @ H.T + hp)      # noqa: E731
    act = st.get("act") or [70] * 13
    gr, gu = math.radians(act[11]), math.radians(act[12])
    lids = max(0.15, min(1.0, (act[0] + 10) / 75.0))
    shut = act[0] < 12
    for sd in (-1, 1):
        x, y, z, r = f["eye"]
        d = (math.sin(gr) * math.cos(gu), math.cos(gr) * math.cos(gu), math.sin(gu))
        c0 = np.array((sd * x + d[0] * r * 0.75, y + 0.15, z + d[2] * r * 0.75))
        if not shut:
            p, q = ball(c0, (r * 0.52, 0.05, r * 0.52 * lids), 250)
            items.append((hd(p), q @ HW.T, (40, 25, 30), n + ":eye"))
        else:
            p, q = ball((sd * x, y + 0.13, z), (r, 0.08, r * 0.95), 300)
            items.append((hd(p), q @ HW.T, COL[n], n + ":eye"))
        b = np.linspace(-1, 1, 15)
        tl = math.radians(act[4])
        items.append((hd(np.stack([sd * x + b * r * 0.75, np.full(15, y + 0.12), z + r * 1.22 + act[3] - sd * b * r * 0.75 * math.tan(-tl)], 1)), None, (120, 60, 20), n + ":brow"))
    pt["nose"], pt["mouth"], pt["eyes"] = hd((0, f["nose"][0], f["nose"][1])), hd((0, f["mouth"][0], f["mouth"][1])), hd((0, f["eye"][1], f["eye"][2]))
    pt["front"] = HW @ np.array((0, 1.0, 0))
    gz = HW @ np.array((math.sin(gr) * math.cos(gu), math.cos(gr) * math.cos(gu), math.sin(gu)))
    pt["gaze"] = gz
    nums = anim.body_nums(av)
    for nm, tag in (("Left Arm", "handL"), ("Right Arm", "handR"), ("Left Leg", "footL"), ("Right Leg", "footR")):
        seg = geo[nm]
        A, pv, bd = np.array(anim.joint_matrix(nm, j[nm])), np.array(parts[nm][0]), bend.get(nm, 0.0)
        ft = bend.get(nm.replace("Leg", "Foot"), 0.0)
        L = lambda q, **k: out(np.array(anim.limb_point(seg, tuple(q), bd, **k)) @ A.T + pv)      # noqa: E731
        if "Arm" in nm:
            tip = seg["tip"]
            h = L((tip[0], tip[1], tip[2] + nums["hand_r"]))
            a, b = L((0, 0, 0)), L(seg["mid"])
            for p0, p1 in ((a, b), (b, h)):
                p, q = rod(p0, p1, 0.19 * s, 350)
                items.append((p, q, COL[n], "%s:arm%s" % (n, tag[-1])))
            p, q = ball(h, 0.29 * s, 400)
            items.append((p, q, tuple(int(v * 0.95) for v in COL[n]), n + ":" + tag))
            pt[tag] = h
        else:
            a, b, e = L((0, 0, 0)), L(seg["mid"]), L(seg["end"])
            for p0, p1 in ((a, b), (b, e)):
                p, q = rod(p0, p1, 0.32 * s, 300)
                items.append((p, q, COL[n], n + ":leg"))
            hl, to = L(seg["heel"], foot=ft), L(seg["toe"], foot=ft)
            p, q = ball((hl + to) / 2 + (0, 0, 0.12), 0.34 * s, 350)
            items.append((p, q, tuple(int(v * 0.88) for v in COL[n]), n + ":" + tag))
            pt[tag] = (hl + to) / 2
    return items, pt


def picture(data, i, w=PW, h=PH, extra=()):
    fr = data["frames"][i]
    t = fr["t"] if "t" in fr else i / data["fps"]
    items, pts = list(ground((data.get("rainy") or {}).get("state", "running"))), {}
    for n, st in fr["actors"].items():
        if n in FACE and st.get("vis", True):
            it, pts[n] = body(n, st)
            items += it
    for p in data["props"]:
        on = True
        for tv, v in p.get("vis") or ():
            if tv <= t + 1e-6:
                on = v
        if not on:
            continue
        pos, yaw, tip = p["pos"], p.get("yaw", 0.0), 0.0
        if p.get("path"):
            q = min(p["path"], key=lambda v: abs(v[0] - t))
            pos, yaw = (q[1], q[2], q[4] if len(q) > 4 else 0.0), q[3]
            tip = q[5] if len(q) > 5 else 0.0
        pts["prop:" + p.get("name", p["prop"])] = np.array(pos, float)
        items += thing(p["prop"], np.array(pos, float), yaw, tip)
    for x, y, z, r, k in (fr.get("rp") or {}).get("drops", ()):
        items.append((*ball((x, y, z), (r, r, r * k), 150), (60, 120, 255), "drop"))
    im, lab, names = paint(items, fr["cam"], w, h)
    return im, lab, names, pts


def spot(cam, p):
    import sparkly_layout as L
    return L.project(dict(pos=cam["pos"], target=cam["target"], fov=cam["fov"]), tuple(p))


_P = []


def bake(n):
    import plan_story
    if not _P:
        _P.append(plan_story.Plan(CLIP))
    return plan_story.build_beat(_P[0], n - 1).bake(24)


def sheet(data, frames, label=""):
    cols = min(8, len(frames))
    out = Image.new("RGB", (cols * PW, ((len(frames) + cols - 1) // cols) * PH))
    for k, i in enumerate(frames):
        im = Image.fromarray(picture(data, i)[0])
        ImageDraw.Draw(im).text((3, 2), "%s %.2f" % (label, i / 24), fill=(0, 0, 0))
        out.paste(im, ((k % cols) * PW, (k // cols) * PH))
    return out


def alone(data, i, n):
    """labels of one friend as if nobody and nothing stood before him"""
    it, _ = body(n, data["frames"][i]["actors"][n])
    return paint(it, data["frames"][i]["cam"])


def floor_at(x, y):
    return R.DECK if R.in_porch(x, y, 0.1) else 0.0


def check(n, beat, words, every=3, say=print):
    """words: [(speaker, from, until)] in seconds of the shot"""
    data = bake(n)
    N = len(data["frames"])
    seen, gaps, over, feet, edge, looks, mouth = {}, {}, {}, {}, {}, {}, {}
    for i in range(0, N, every):
        fr, t = data["frames"][i], i / 24
        im, lab, names, pts = picture(data, i)
        box = {}
        for a in [q for q in fr["actors"] if q in FACE and fr["actors"][q].get("vis", True)]:
            _, l1, n1 = alone(data, i, a)
            for part in ("eye", "mouth", "nose", "handL", "handR", "footL", "footR"):
                nm = a + ":" + part
                mine = l1 == n1.index(nm) if nm in n1 else np.zeros_like(l1, bool)
                free = (lab == names.index(nm)) & mine if nm in names else np.zeros_like(mine)
                seen.setdefault((a, part), []).append((t, int(mine.sum()), int(free.sum())))
                if part in ("eye", "mouth", "nose"):
                    for li in np.unique(lab[mine]):
                        if li >= 0 and not names[li].startswith(a + ":") or li >= 0 and names[li].split(":")[1][:4] in ("hand", "armL", "armR"):
                            over.setdefault((names[li], a), []).append((t, int((lab[mine] == li).sum())))
            hd = np.isin(l1, [k for k, v in enumerate(n1) if v in (a + ":head", a + ":eye", a + ":nose", a + ":mouth")])
            if hd.any():
                ys, xs = np.nonzero(hd)
                box[a] = (xs.min() / PW, (xs.max() + 1) / PW, ys.min() / PH, (ys.max() + 1) / PH)
                if box[a][0] <= 0.005 or box[a][1] >= 0.995 or box[a][2] <= 0.003:
                    edge.setdefault(a, []).append(t)
                if box[a][3] > 0.73:
                    edge.setdefault(a + " under 73 %", []).append(t)
            for sd in ("footL", "footR"):
                p = pts[a][sd]
                feet.setdefault((a, sd), []).append((t, round(float(p[2] - floor_at(p[0], p[1])), 2), bool(R.in_water(p[0], p[1]))))
            for who, t0, t1 in words:
                if who == a and t0 - 0.05 <= t <= t1:
                    to_cam = np.array(fr["cam"]["pos"]) - pts[a]["mouth"]
                    mouth.setdefault(a, []).append((t, math.degrees(math.acos(float(np.clip(pts[a]["front"] @ to_cam / np.linalg.norm(to_cam), -1, 1))))))
            for d in beat["do"]:
                if d.get("do") == "look_at" and d["who"] == a and d["at"] + 0.28 <= t <= d["until"] - 0.02 and not isinstance(d["target"], dict):
                    later = [q for q in beat["do"] if q.get("do") == "look_at" and q["who"] == a and q["at"] > d["at"] and q["at"] <= t <= q["until"] + 0.25]
                    if later:
                        continue
                    g = d["target"]
                    p = np.array(fr["cam"]["pos"]) if g == "camera" else pts.get(g) if isinstance(g, str) and g.startswith("prop:") else pts[g]["eyes"] if isinstance(g, str) and g in pts else np.array(g) if not isinstance(g, str) else None
                    if p is not None:
                        v = p - pts[a]["eyes"]
                        looks.setdefault((a, str(g)), []).append((t, math.degrees(math.acos(float(np.clip(pts[a]["gaze"] @ v / np.linalg.norm(v), -1, 1))))))
        ks = sorted(box)
        for x, p in enumerate(ks):
            for q in ks[x + 1:]:
                A, B_ = box[p], box[q]
                if min(A[3], B_[3]) > max(A[2], B_[2]):
                    gaps.setdefault((p, q), []).append((round(max(A[0], B_[0]) - min(A[1], B_[1]), 3), t))
    say("shot %d, %.2f s" % (n, N / 24))
    for (a, b), v in gaps.items():
        say("   faces %s-%s: nearest %.1f %% at %.2f s%s" % (a, b, 100 * min(v)[0], min(v)[1], "   <-- under 4" if min(v)[0] < 0.04 else ""))
    for a, v in mouth.items():
        m = [(f / q if q else 0, t) for t, q, f in seen[(a, "mouth")] if any(w == a and t0 <= t <= t1 for w, t0, t1 in words)]
        e = [(f / q if q else 0, t) for t, q, f in seen[(a, "eye")] if any(w == a and t0 <= t <= t1 for w, t0, t1 in words)]
        say("   %s speaks: face %.0f to %.0f degrees off the camera, mouth free %.0f %% (least at %.2f), eyes free %.0f %%" % (a, min(q[1] for q in v), max(q[1] for q in v), 100 * min(m)[0], min(m)[1], 100 * min(e)[0]) if m else "")
    for (l, a), v in over.items():
        if max(q[1] for q in v) > 5:
            say("   %s lies over %s's face: %.2f to %.2f s, up to %d points" % (l, a, v[0][0], v[-1][0], max(q[1] for q in v)))
    for (a, sd), v in seen.items():
        if sd.startswith("hand"):
            hid = [t for t, q, f in v if q < 8 or f < 0.35 * q]
            if hid:
                say("   %s %s hidden or outside in %d of %d pictures (%.2f to %.2f)" % (a, sd, len(hid), len(v), hid[0], hid[-1]))
    for a, v in edge.items():
        say("   %s: %s, %.2f to %.2f s" % (a, "low" if "under" in a else "face at the edge", v[0], v[-1]))
    for (a, sd), v in feet.items():
        lo = min(q[1] for q in v)
        if lo < -0.06 or any(q[2] and q[1] < 0.3 for q in v):
            say("   %s %s: lowest %.2f over the floor%s" % (a, sd, lo, ", in the water" if any(q[2] for q in v) else ""))
    for (a, g), v in looks.items():
        m = sorted(q[1] for q in v)[len(v) // 2]
        if m > 18:
            say("   %s looks %.0f degrees beside %s (%.2f to %.2f s)" % (a, m, g, v[0][0], v[-1][0]))


def told(n):
    """who speaks when in shot n"""
    import mkplan as M
    out, a = [], M.CUT[n]
    for ln, who, _ in M.LINES:
        k0, m = M.W0[ln]
        ts = [M.TIMES[k] for k in range(k0, k0 + m) if a - 0.1 <= M.TIMES[k][0] < M.CUT[n + 1]]
        if ts:
            out += [(w_, ts[0][0] - a, ts[-1][1] - a) for w_ in ({"all": ("tori", "nubi", "pado")}.get(who, (who,)))]
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "check":
        plan = json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))
        for n in [int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, 29):
            check(n, plan["beats"][n - 1], told(n))
    if what == "look":
        sheet(json.load(open(sys.argv[2])), [int(v) for v in sys.argv[3].split(",")]).save(sys.argv[4])
    elif what == "draw":
        os.makedirs(sys.argv[2], exist_ok=True)
        for n in [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(1, 29):
            d = bake(n)
            sheet(d, list(range(0, len(d["frames"]), 6)), "%d" % n).save(os.path.join(sys.argv[2], "s%02d.png" % n))
