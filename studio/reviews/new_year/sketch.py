"""New Year special: every shot as a picture WITHOUT Blender, and its numbers. The friends are the points of their real models (cloud.py), with the joints,
looks and cameras of the bake; the clock is simple. For planning: no ears that swing, no mouth shapes.

    python3 studio/reviews/new_year/sketch.py draw <folder> [shots, e.g. 3,4,13] [--step 6]     4 pictures a second of each shot -> <folder>/s03.png ...
    python3 studio/reviews/new_year/sketch.py check [shots]        faces apart and free, speaker's mouth, hands on the side they should be, hands on their
                                                                   contact, feet that slide or sink, jumps of a joint, edges
NY_CLOUD = the points (default: <scratch>/nya/cloud.npz; made once by cloud.py). plan.json must be written first (mkplan.py)."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "scenes", "moves", "camera", "tools")]
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_newyear"))
import anim  # noqa: E402
import heights  # noqa: E402
import newyear as N  # noqa: E402

CLIP = os.environ.get("NY_CLIP") or os.path.join(W, "bounce", "clips", "new_year")
CLOUD = np.load(os.environ.get("NY_CLOUD", os.path.join(os.path.dirname(W), "nya", "cloud.npz")))
PW, PH = 216, 384
NAMES = sorted({k[:-2] for k in CLOUD.files})
JO = ("Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg")
TAG = {0: "head", 1: "eye", 2: "mouth", 3: "brow"}


def ball(c, r, n=900, keep=None):
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, math.pi * (1 + 5 ** 0.5) * i
    q = np.sqrt(1 - z * z)
    d = np.stack([q * np.cos(a), q * np.sin(a), z], 1)
    if keep is not None:
        d = d[keep(d)]
    return d * r + c, d


_M = {}


def model(n, most=9000):
    """points of one friend by joint: {joint: [(points from its pivot (sized), normals, colours, tag)]}"""
    if n in _M:
        return _M[n]
    P, Nn, C, J, T = (CLOUD[n + "_" + k] for k in "PNCJT")
    d, s = heights._data(n), heights.size_of(n)
    r = np.random.default_rng(1)
    keep = (T != 5) & ((T == 2) | (T == 3) | (T == 1) | (r.random(len(P)) < most / len(P)))
    P, Nn, C, J, T = P[keep], Nn[keep], C[keep].astype(float), J[keep], T[keep]
    out = {}
    for j, nm in enumerate(JO):
        piv = np.array(d["pivots"][nm], float)
        m = J == j
        for t in np.unique(T[m]):
            q = m & (T == t)
            out.setdefault(nm, []).append(((P[q] - piv) * s, Nn[q], C[q], "body" if nm == "Torso" and t == 0 else TAG.get(int(t), "head") if nm == "Head" else nm))
    e = CLOUD[n + "_P"][CLOUD[n + "_T"] == 1]
    hp = np.array(d["pivots"]["Head"], float)
    eyes = []
    for sd in (-1, 1):
        v = e[np.sign(e[:, 0]) == sd]
        eyes.append((v.mean(0), np.ptp(v, 0) / 2, v[:, 1].max()))
    mo = CLOUD[n + "_P"][CLOUD[n + "_T"] == 2].mean(0)
    _M[n] = (out, dict(eyes=eyes, mouth=(mo - hp) * s, mid=((eyes[0][0] + eyes[1][0]) / 2 - hp) * s, hp=hp, s=s))
    return _M[n]


def _bend(seg, P, b, ft):
    """anim.limb_point for many points"""
    P = P.copy()
    mid = np.array(seg["mid"])
    if seg.get("end") is not None and ft:
        e, f = np.array(seg["end"]), math.radians(-ft)
        m = P[:, 2] <= e[2]
        y, z = P[m, 1] - e[1], P[m, 2] - e[2]
        P[m, 1], P[m, 2] = e[1] + y * math.cos(f) - z * math.sin(f), e[2] + y * math.sin(f) + z * math.cos(f)
    if b:
        a = math.radians(b if seg["kind"] == "arm" else -b)
        w = np.clip((mid[2] - P[:, 2]) / 0.16 + 0.5, 0, 1) * a
        y, z = P[:, 1] - mid[1], P[:, 2] - mid[2]
        P[:, 1], P[:, 2] = mid[1] + y * np.cos(w) - z * np.sin(w), mid[2] + y * np.sin(w) + z * np.cos(w)
    return P


def body(n, st, points=True):
    """-> items, {named points in the world}"""
    av = anim.sized(n, heights.size_of(n))
    _c, parts, th = anim.body_shape(av)
    geo, bend, j = anim.limb_geo(av), st.get("bend") or {}, st["joints"]
    sq = 1.0 - st.get("squash", 0.0)
    T = np.array(anim._euler(j["Torso"]))
    ya = st["yaw"]
    Y = np.array(((math.cos(ya), -math.sin(ya), 0), (math.sin(ya), math.cos(ya), 0), (0, 0, 1)))
    neck = (st.get("shapes") or {}).get("neck", 0.0)

    def out(v):
        v = np.asarray(v, float) @ T.T + (0, 0, th)
        v = v * (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        return v @ Y.T + np.array(st["loc"])
    M, F = model(n)
    items, pt = [], {}
    H = np.array(anim.joint_matrix("Head", j["Head"]))
    hp = np.array(parts["Head"][0]) + (0, 0, neck)
    HW = Y @ T @ H
    if points:
        for p, q, c, tag in M["Torso"]:
            items.append((out(p), q @ T.T @ Y.T, c, n + ":body"))
        for p, q, c, tag in M["Head"]:
            items.append((out(p @ H.T + hp), q @ HW.T, c, n + ":" + tag))
        if neck > 0.05:
            u = np.linspace(0, 1, 40)[:, None, None]
            a = np.linspace(0, 2 * math.pi, 40)[None, :, None]
            q = np.concatenate([0.42 * np.cos(a) * np.ones_like(u), 0.42 * np.sin(a) * np.ones_like(u), (u - 0.1) * (neck + 0.2) * np.ones_like(a)], 2).reshape(-1, 3)
            items.append((out(q + np.array(parts["Head"][0])), None, (235, 190, 110), n + ":body"))
    act = st.get("act") or [70] * 13
    gr, gu = math.radians(act[11]), math.radians(act[12])
    d = np.array((math.sin(gr) * math.cos(gu), math.cos(gr) * math.cos(gu), math.sin(gu)))
    if points:
        for k, (c, r, y1) in enumerate(F["eyes"]):
            shut = act[0] < 12 or (len(act) > 10 and ((act[10] > 0.5 and k == 1) or (act[10] < -0.5 and k == 0)))
            q = ((c + (d[0] * r[0] * 0.8, 0, d[2] * r[2] * 0.8)) - F["hp"]) * F["s"]
            q[1] = (y1 - F["hp"][1]) * F["s"] + 0.02
            if shut:
                p, v = ball((c - F["hp"]) * F["s"] + (0, r[1] * 0.3, 0), (r[0] * F["s"], r[1] * F["s"], r[2] * F["s"]), 500)
                items.append((out(p @ H.T + hp), v @ HW.T, (190, 150, 120), n + ":eye"))
            else:
                if n != "lolo":
                    p, v = ball(q, (r[0] * 0.5, 0.04, r[2] * 0.55), 200)
                    items.append((out(p @ H.T + hp), v @ HW.T, (30, 22, 30), n + ":eye"))
    pt["mouth"], pt["eyes"] = out(F["mouth"] @ H.T + hp), out(F["mid"] @ H.T + hp)
    pt["front"], pt["gaze"] = HW @ np.array((0, 1.0, 0)), HW @ d
    nums = anim.body_nums(av)
    for nm, tag in (("Left Arm", "handL"), ("Right Arm", "handR"), ("Left Leg", "footL"), ("Right Leg", "footR")):
        seg = geo[nm]
        A, pv, bd = np.array(anim.joint_matrix(nm, j[nm])), np.array(parts[nm][0]), bend.get(nm, 0.0)
        ft = bend.get(nm.replace("Leg", "Foot"), 0.0)
        L = lambda q, **k: out(np.array(anim.limb_point(seg, tuple(q), bd, **k)) @ A.T + pv)      # noqa: E731
        if points:
            for p, q, c, _ in M[nm]:
                v = _bend(seg, p, bd, ft)
                items.append((out(v @ A.T + pv), None, c, n + ":" + (tag if "Arm" in nm else "leg")))
        if "Arm" in nm:
            tip = seg["tip"]
            pt[tag] = L((tip[0], tip[1], tip[2] + nums["hand_r"]))
        else:
            hl, to = L(seg["heel"], foot=ft), L(seg["toe"], foot=ft)
            pt[tag], pt[tag + "low"] = (hl + to) / 2, min(hl[2], to[2])
    return items, pt


def paint(items, cam, w=PW, h=PH, back=True):
    """items: [(points, normals, colour, label)] -> picture, label numbers, the labels"""
    pos, tar = np.array(cam["pos"]), np.array(cam["target"])
    f = (tar - pos) / np.linalg.norm(tar - pos)
    r = np.array((f[1], -f[0], 0.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = 0.5 / math.tan(math.radians(cam["fov"]) / 2) * h
    im = np.zeros((h, w, 3), np.uint8)
    im[:] = (60, 86, 160)
    zb, lab, names = np.full((h, w), 1e9), np.full((h, w), -1, int), []
    sun = np.array((0.3, 0.55, 0.78))
    for p, n, c, name in items:
        if not len(p):
            continue
        if name not in names:
            names.append(name)
        li = names.index(name)
        d = p - pos
        zz = d @ f
        ok = zz > 0.3
        zz = np.where(ok, zz, 1)
        x, y = w / 2 + d @ r * k / zz, h / 2 - d @ u * k / zz
        area = np.linalg.norm(p.max(0) - p.min(0)) if len(p) > 1 else 0.1
        gap = area * 1.25 / math.sqrt(max(4, len(p)))
        g = max(1, min(14, int(math.ceil(gap * k / max(0.5, float(np.median(zz[ok])) if ok.any() else 1)))))
        if name.endswith(("eye", "mouth", "brow")):
            g = min(g, 2)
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


def disc(c, r, n, y):
    i = np.arange(n) + 0.5
    q, a = r * np.sqrt(i / n), math.pi * (1 + 5 ** 0.5) * i
    return np.stack([c[0] + q * np.cos(a), np.full(n, y), c[1] + q * np.sin(a)], 1)


def turned(z0, z1, r, n):
    """a round body: radius r(z)"""
    i = np.arange(n) + 0.5
    z, a = z0 + (z1 - z0) * i / n, math.pi * (1 + 5 ** 0.5) * i
    R = np.array([r(v) for v in z])
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    return d * R[:, None] + np.stack([0 * z, 0 * z, z], 1), d


_S = []


def clock(f, t, cfg):
    if not _S:
        g = grid(-30, 30, -40, 18, 0.0, 0.17)
        g = g[np.hypot(g[:, 0], g[:, 1]) > N.BASE_R]
        _S.append((g, None, (205, 216, 240), "snow"))
        a = disc((0, 0), N.BASE_R, 5000, 0)[:, (0, 2, 1)]
        _S.append((a + (0, 0, N.BASE_H), None, (170, 170, 190), "stone"))
        p, q = turned(0.34, 3.3, N.body_r, 7000)
        _S.append((p, q, (176, 116, 66), "clock"))
        p, q = ball((0, 0, N.DIAL_Z), (N.DIAL_R, N.DIAL_Y, N.DIAL_R), 7000)
        _S.append((p, q, (150, 96, 54), "clock"))
        _S.append((disc((0, N.DIAL_Z), N.DIAL_R - 0.28, 6000, N.DIAL_Y + 0.02), None, (255, 238, 196), "dial"))
        for k in range(1, 12):
            b = math.radians(30 * k)
            _S.append((disc((-math.sin(b) * 1.5, N.DIAL_Z + math.cos(b) * 1.5), 0.10, 60, N.DIAL_Y + 0.08), None, (150, 96, 54), "dial"))
        q = np.linspace(0, 2 * math.pi, 60)
        for s in np.linspace(0, 1, 14):
            r = N.STAR_R * (0.72 + 0.28 * np.cos(5 * q)) * s
            _S.append((np.stack([-np.sin(q) * r, np.full(60, N.DIAL_Y * 0.5), N.STAR_Z + np.cos(q) * r], 1), None, (255, 205, 70), "star"))
        for h, y, hw in N.STEPS:
            _S.append((grid(-hw, hw, y - 1.0, y, h, 0.12), None, (150, 150, 175), "stone"))
            v = grid(-hw, hw, 0, h, 0, 0.12)
            _S.append((np.stack([v[:, 0], np.full(len(v), y), v[:, 1]], 1), None, (130, 130, 155), "stone"))
        p, q = turned(0.0, N.KEY_Z - 0.3, lambda z: 0.42, 900)
        _S.append((p + (N.KEY[0], N.KEY[1], 0), q, (150, 150, 170), "stone"))
    out = list(_S)
    a = math.radians(f["hand"])
    for r1, wd, ang in ((N.MINUTE, 0.11, a), (N.HOUR, 0.15, a * 0.1)):
        u = np.linspace(-0.2, r1, 60)
        for o in np.linspace(-wd, wd, 7):
            out.append((np.stack([-np.sin(ang) * u + np.cos(ang) * o, np.full(60, N.HAND_Y), N.DIAL_Z + np.cos(ang) * u + np.sin(ang) * o], 1), None, (70, 50, 90), "hand"))
    if f["ice"] > 0.03:
        for r, w_ in ((1.38, 0.30), (1.0, 0.24)):
            p, q = ball((-math.sin(a) * r, N.HAND_Y + 0.05, N.DIAL_Z + math.cos(a) * r), (w_ * f["ice"] ** 0.4, 0.15, w_ * f["ice"] ** 0.4), 500)
            out.append((p, q, (140, 205, 255), "ice"))
    k = math.radians(f["key"])
    for sd in (-1, 1):
        q = np.linspace(0, 2 * math.pi, 50)
        for s in np.linspace(0.72, 1.05, 7):
            x, z = sd * (N.KEY_R + 0.62 * s * np.cos(q)), N.KEY_Z + N.KEY_HZ * s * np.sin(q)
            out.append((np.stack([N.KEY[0] + np.cos(k) * x, N.KEY[1] + np.sin(k) * x, z], 1), None, (220, 170, 70), "key"))
    for d in cfg.get("drops", ()):
        s = t - d[0]
        if 0 <= s:
            z = d[2] - 12 * s * s
            if z > 0:
                out.append((*ball((-d[1], N.HAND_Y + 0.9, z), (0.11, 0.11, 0.16), 90), (90, 190, 255), "drop"))
    for t0, x, y, z0, z1 in cfg.get("lumps", ()):
        if t0 <= t < t0 + 1.0:
            out.append((*ball((x, y, max(z1, z0 - 14 * (t - t0) ** 2)), (0.5, 0.5, 0.3), 200), (250, 252, 255), "lump"))
    for h in cfg.get("hearts", ()):
        u = (t - h["t"]) / h.get("dur", 1.6)
        if 0 <= u <= 1:
            p = np.array(h["from"]) * (1 - u) + np.array(h["to"]) * u
            out.append((*ball(p, (h.get("size", 0.5) * 0.8,) * 3, 200), (255, 110, 150), "heart"))
    for w_ in cfg.get("winks", ()):
        if w_[0] <= t < w_[0] + 0.5:
            out.append((*ball(w_[1:4], (0.16,) * 3, 80), (255, 240, 120), "twinkle"))
    for b in cfg.get("fireworks", ()):
        u = t - b["t"]
        if 0 <= u < 2.2:
            p, _q = ball(b["at"], (b["r"] * min(1, 0.3 + u),) * 3, 260)
            out.append((p, None, ((255, 120, 150), (255, 205, 90), (120, 220, 255), (190, 150, 255), (140, 240, 160))[b.get("color", 0)], "burst"))
    ti = cfg.get("title")
    if ti and t >= ti["t"]:
        h, sc = ti["h"], ti.get("scale", [1.0] * len(ti["lines"]))
        rows = [h * s for s in sc]
        tot = sum(rows) * 1.14
        z = ti["at"][2] + tot / 2
        for ln, hh in zip(ti["lines"], rows):
            F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
            x0, y0, x1, y1 = F.getbbox(ln)
            im = Image.new("L", (x1 - x0, y1 - y0))
            ImageDraw.Draw(im).text((-x0, -y0), ln, font=F, fill=255)
            yy, xx = np.nonzero(np.array(im) > 128)
            k_ = hh / (y1 - y0)
            z -= hh * 0.57
            out.append((np.stack([ti["at"][0] - (xx - (x1 - x0) / 2) * k_, np.full(len(xx), ti["at"][1]), z + hh / 2 - yy * k_], 1), None, (255, 225, 130), "title"))
            z -= hh * 0.57
    return out


def picture(data, i, w=PW, h=PH, who=None):
    fr, t = data["frames"][i], i / data["fps"]
    ny = data.get("newyear") or {"frames": [dict(hand=-15, ice=0, glow=0, key=35)] * (i + 1)}
    items, pts = list(clock(ny["frames"][i], t, ny)), {}
    for n, st in fr["actors"].items():
        if st.get("vis", True):
            it, pts[n] = body(n, st)
            items += it
    im, lab, names = paint(items, fr["cam"], w, h)
    return im, lab, names, pts


_P = []


def scene(n):
    import plan_story
    if not _P:
        _P.append(plan_story.Plan(CLIP))
    S = plan_story.build_beat(_P[0], n - 1)
    return S, S.bake(24)


def sheet(data, frames, label="", cols=8):
    cols = min(cols, len(frames))
    out = Image.new("RGB", (cols * PW, ((len(frames) + cols - 1) // cols) * PH))
    for k, i in enumerate(frames):
        im = Image.fromarray(picture(data, i)[0])
        d = ImageDraw.Draw(im)
        d.text((3, 2), "%s %.2f" % (label, i / 24), fill=(255, 255, 255))
        d.line((0, PH * 0.73, 6, PH * 0.73), fill=(255, 80, 80))
        out.paste(im, ((k % cols) * PW, (k // cols) * PH))
    return out


def numbers(shots, say=print):
    """no pictures: contacts, feet, jumps of a joint"""
    bad = 0
    plan = json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))
    for n in shots:
        S, data = scene(n)
        N_, msg = len(data["frames"]), []
        for a in S.actors if not isinstance(S.actors, dict) else S.actors.values():
            for h in getattr(a, "_holds", ()):
                g = [(q, t) for t, q in h["open"] if h["t0"] + 0.2 <= t <= min(h["t1"], N_ / 24) - 0.05 or (h["t0"] <= 0 and t <= min(h["t1"], N_ / 24))]
                if g and max(g)[0] > 0.12:
                    msg.append("%s: a hand stays %.2f short of its place at %.2f s" % (a.name, *max(g)))
            if getattr(a, "_plant", None):
                g = [(q, t) for t, q in a._plant["open"] if t <= N_ / 24]
                if g and max(g)[0] > 0.06:
                    msg.append("%s: a leg is %.2f too short at %.2f s" % (a.name, *max(g)))
        runs = {d["who"] for d in plan["beats"][n - 1]["do"] if d["do"] in ("run", "walk")}
        last = {}
        for i, fr in enumerate(data["frames"]):
            for who, st in fr["actors"].items():
                _, p = body(who, st, points=False)
                j = {k: np.degrees(v) for k, v in st["joints"].items()}
                j.update({k + ".bend": np.array([v]) for k, v in (st.get("bend") or {}).items()})
                z = lambda q: N.BASE_H if math.hypot(q[0], q[1]) < N.BASE_R - 0.15 else 0.0      # noqa: E731
                for sd in ("footL", "footR"):
                    low = p[sd + "low"] - z(p[sd])
                    if low < -0.10 and p[sd][2] < 1.0:
                        msg.append("%s %s %.2f under the floor at %.2f" % (who, sd, low, i / 24))
                    if who in last and who not in runs and low < 0.05 and last[who][0][sd + "low"] - z(p[sd]) < 0.05:
                        v = float(np.hypot(*(p[sd] - last[who][0][sd])[:2]))
                        if v > 0.065:
                            msg.append("%s %s slides %.2f in a frame at %.2f" % (who, sd, v, i / 24))
                if who in last:
                    for sd in ("handL", "handR", "eyes"):
                        v = float(np.linalg.norm(p[sd] - last[who][0][sd]))
                        if v > (0.78 if sd != "eyes" else 0.5):
                            msg.append("%s %s jumps %.2f in a frame at %.2f" % (who, sd, v, i / 24))
                last[who] = (p, j)
        one = {}
        for m in msg:
            one.setdefault(" ".join(q for q in m.split(" ") if not q.replace(".", "").replace("-", "").isdigit()), []).append(m)
        bad += len(one)
        say("  shot %d: %d frames%s" % (n, N_, "" if one else "  good"))
        for k, v in one.items():
            say("      %s%s" % (v[0], "  (%d times, last %s)" % (len(v), v[-1].rsplit(" ", 1)[-1]) if len(v) > 1 else ""))
    return bad


def check(n, words, every=4, say=print):
    """words: [(speaker, from, until)] in seconds of the shot"""
    _s, data = scene(n)
    N_ = len(data["frames"])
    seen, gaps, over, edge, mouth = {}, {}, {}, {}, {}
    for i in range(0, N_, every):
        fr, t = data["frames"][i], i / 24
        im, lab, names, pts = picture(data, i)
        box = {}
        for a in pts:
            it, _ = body(a, fr["actors"][a])
            _, l1, n1 = paint(it, fr["cam"])
            for part in ("eye", "mouth", "handL", "handR"):
                nm = a + ":" + part
                mine = l1 == n1.index(nm) if nm in n1 else np.zeros_like(l1, bool)
                free = mine & np.isin(lab, [k for k, v in enumerate(names) if v.startswith(a + ":") and (part[:4] == "hand" or ":hand" not in v)])      # what nobody else, nothing and no own hand covers
                seen.setdefault((a, part), []).append((t, int(mine.sum()), int(free.sum())))
            ey = np.isin(l1, [k for k, v in enumerate(n1) if v in (a + ":eye", a + ":mouth")])
            if ey.any():
                ys, xs = np.nonzero(ey)
                cx, hw = (xs.min() + xs.max()) / 2 / PW, max((xs.max() - xs.min()) / 2 / PW * 1.32, 0.01)      # the skull is about 1.3 times as wide as the eyes
                box[a] = (cx - hw, cx + hw, ys.min() / PH - 0.02, ys.max() / PH + 0.02)
                if box[a][0] < 0.01 or box[a][1] > 0.99 or box[a][2] < 0.01:
                    edge.setdefault(a + " at the edge", []).append(t)
                if box[a][3] > 0.74:
                    edge.setdefault(a + " under 74 %", []).append(t)
                for li in np.unique(lab[ey]):
                    if li >= 0 and (not names[li].startswith(a + ":") or names[li].split(":")[1][:4] == "hand"):
                        over.setdefault((names[li], a), []).append((t, int((lab[ey] == li).sum()) / int(ey.sum())))
            for who, t0, t1 in words:
                if who == a and t0 - 0.05 <= t <= t1:
                    v = np.array(fr["cam"]["pos"]) - pts[a]["mouth"]
                    mouth.setdefault(a, []).append((t, math.degrees(math.acos(float(np.clip(pts[a]["front"] @ v / np.linalg.norm(v), -1, 1))))))
        ks = sorted(box)
        for x, p in enumerate(ks):
            for q in ks[x + 1:]:
                A, B = box[p], box[q]
                if min(A[3], B[3]) - max(A[2], B[2]) > 0.4 * min(A[3] - A[2], B[3] - B[2]):
                    gaps.setdefault((p, q), []).append((round(max(A[0], B[0]) - min(A[1], B[1]), 3), t))
    say("shot %d, %.2f s" % (n, N_ / 24))
    for (a, b), v in gaps.items():
        if min(v)[0] < 0.04:
            say("   faces %s-%s: nearest %.1f %% at %.2f s" % (a, b, 100 * min(v)[0], min(v)[1]))
    for a, v in mouth.items():
        m = [(f / q, t) for t, q, f in seen[(a, "mouth")] if q > 2 and any(w == a and t0 - 0.05 <= t <= t1 for w, t0, t1 in words)]
        if m and (max(q[1] for q in v) > 50 or min(m)[0] < 0.7):
            say("   %s speaks: face %.0f to %.0f degrees off the camera, mouth free %.0f %% (least at %.2f)" % (a, min(q[1] for q in v), max(q[1] for q in v), 100 * min(m)[0], min(m)[1]))
    for (l, a), v in over.items():
        if max(q[1] for q in v) > 0.12:
            say("   %s lies over %s's face: %.2f to %.2f s, up to %.0f %% of eyes and mouth" % (l, a, v[0][0], v[-1][0], 100 * max(q[1] for q in v)))
    for a, v in edge.items():
        say("   %s: %.2f to %.2f s" % (a, v[0], v[-1]))


def told(n):
    """who speaks when in shot n"""
    import mkplan as M
    out, a = [], M.CUT[n]
    for ln, who, _ in M.LINES:
        k0, ws = M.W0[ln]
        ts = [M.TIMES[k] for k in range(k0, k0 + len(ws)) if a - 0.1 <= M.TIMES[k][0] < M.CUT[n + 1]]
        if ts:
            out += [(w_, ts[0][0] - a, ts[-1][1] - a) for w_ in (NAMES if who == "all" else (who,))]
    return out


if __name__ == "__main__":
    step = int(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 6
    args = [v for k, v in enumerate(sys.argv[1:], 1) if not v.startswith("--") and sys.argv[k - 1] != "--step"]
    shots = [int(v) for v in args[-1].split(",")] if args[-1].replace(",", "").isdigit() else range(1, 23)
    if args[0] == "check":
        for n in shots:
            check(n, told(n))
    elif args[0] == "numbers":
        sys.exit(min(1, numbers(shots)))
    elif args[0] == "draw":
        os.makedirs(args[1], exist_ok=True)
        for n in shots:
            d = scene(n)[1]
            sheet(d, list(range(0, len(d["frames"]), step)), "%d" % n).save(os.path.join(args[1], "s%02d.png" % n))
