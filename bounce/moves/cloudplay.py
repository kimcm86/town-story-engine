"""CLOUD PLAY (film 5 "Pipo's Tiny Puff"): the little cloud, the breaths that lift it, the big clouds, rain, tulips, rainbow.

A beat with the key "cloud" gets data["cloud5"] in its bake; render/cloudfx.py draws it. Nothing here runs for other films.
All places are studs from the hilltop (scenes/little_cloud_layout.py): x, y, and z over the grass of the top. Times are like in "do".

"cloud": {
  "az": 12,                                 the way the little cloud looks when it is not on a friend
  "small": {
     "keys": [{"t": 0, "on": "pipo", "kind": "sit"},                         sits on that friend and follows the head
              {"t": 1.2, "at": [1.0, 0.6], "top": 7.5, "ease": "rise"}, ...],   or hangs at a place ("top" | "low" edge)
                kind: normal cover sit hat beard (scenes/little_cloud_layout.py SIZE, ON); "size": [w, h] instead;
                "ease" = how it gets to this key: smooth | rise (fast, then slow) | fall (slow, then fast) | line;
                "d": [x, y, z] moved by so much
     "sq":  [[t, amount], ...]              a landing: flat, up again, still (amount 0.3 = a third flatter)
     "swell": [[t, amount], ...]            one soft swell and back
     "shake": [[t0, t1, amount], ...]       trembles;  "bob": 0.06  hangs softly in the air
     "look": [[t, right, up], ...]          where its two dots look, -1..1 (stand-in for the face);  "lids": [[t, 0..1], ...]  1 = open, 0 = no eyes at all
     "lag": 0.08}                           follows the head so much later
  "big": {"at": [x, y], "low": 16.5, "bump": false, "move": [[t, dx, dy, dz], ...]},
  "breaths": [{"who" | "from": [x, y, z], "kind": "wide" | "huge" | "thin" | "round", "at", "until", "to": [x, y, z] (else: the cloud)}],
  "balls": [{"r": 0.25, "keys": [[t, x, y, z(, size)], ...], "mat": "cloud"}],      Pipo's round puff, a drop, a petal
  "fluff": [[t, n], ...]                    soft bits fly from the little cloud's sides
  "rain": {"at": [x, y], "from": 6.2, "amount": [[t, 0..1], ...]},
  "peep": {"who": "pipo", "keys": [[t, open, right], ...]},   two eyes in the fluff (shots 1, 2)
  "shade": [[t, x, y, r], ...],             a soft shadow on the grass
  "tulips": [0, 1, 2], "bow": true, "deep": true}"""
import math
import os
import random
import sys

import numpy as np

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in ("core", "scenes"):
    if os.path.join(B, _p) not in sys.path:
        sys.path.insert(0, os.path.join(B, _p))
import anim  # noqa: E402
import little_cloud_layout as L  # noqa: E402

SIZE = {k: (w, h, 1.9 * 2.8 if k == "cover" else w) for k, (w, h) in L.SIZE.items()}      # wide, high, deep
SIZE["beard"] = (1.75, 1.4, 1.5)            # VP: top 3/4 of her face wide (the taper is in the lumps)
ON = dict(L.ON)
LIFE = dict(wide=0.38, huge=0.26, thin=0.30, round=0.4)
BALL = dict(wide=(0.20, 0.9), huge=(0.22, 1.1), thin=(0.13, 0.16), round=(0.25, 0.25))      # radius at the mouth, at the end
RATE = dict(wide=1, huge=3, thin=2, round=1)
MOUTH = dict(pipo=(1.35, 2.75), tali=(1.25, 3.10), miso=(1.25, 3.05), bomi=(1.75, 3.15))      # in front of the middle, over the feet (model size 1)


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


EASE = dict(smooth=_s, line=lambda u: u, rise=lambda u: 1 - (1 - u) ** 2.2, fall=lambda u: u * u)


def track(keys, at):
    ks = [(at(k[0]), [float(v) for v in k[1:]]) for k in keys]

    def f(t):
        if t <= ks[0][0]:
            return ks[0][1]
        for (a, p), (b, q) in zip(ks, ks[1:]):
            if t < b:
                u = _s((t - a) / max(1e-6, b - a))
                return [x + (y - x) * u for x, y in zip(p, q)]
        return ks[-1][1]
    return f


def rz(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


def head(a, t):
    """(turn of the head in the set, fn(x right, y ahead, z over the feet) -> place): the friend's head and what sits on it"""
    w, k, av = a.world(t), a.size, str(a.avatar)
    _, parts, th = anim.body_shape(av)
    T, H = np.array(anim._euler(w["eul"]["Torso"])), np.array(anim._euler(w["eul"]["Head"]))
    R = rz(math.degrees(w["yaw"]))
    n = np.array(parts["Head"][0])
    loc = np.array(w["loc"]) - np.array([L.TOP[0], L.TOP[1], L.TOP_Z])
    q = R @ T @ H
    neck = loc + R @ (np.array([0, 0, th]) + T @ n) * k
    return q, lambda p: neck + q @ (np.array(p) / k - np.array([0, 0, th]) - n) * k


def quat(M):
    """matrix -> (w, x, y, z)"""
    w = math.sqrt(max(0.0, 1 + M[0, 0] + M[1, 1] + M[2, 2])) / 2
    if w > 1e-3:
        return np.array([w, (M[2, 1] - M[1, 2]) / 4 / w, (M[0, 2] - M[2, 0]) / 4 / w, (M[1, 0] - M[0, 1]) / 4 / w])
    x = math.sqrt(max(0.0, 1 + M[0, 0] - M[1, 1] - M[2, 2])) / 2
    y = math.sqrt(max(0.0, 1 - M[0, 0] + M[1, 1] - M[2, 2])) / 2
    z = math.sqrt(max(0.0, 1 - M[0, 0] - M[1, 1] + M[2, 2])) / 2
    return np.array([0.0, x, math.copysign(y, M[0, 1] or 1), math.copysign(z, M[0, 2] or 1)])


def mix(p, q, u):
    q = -q if float(p @ q) < 0 else q
    r = p + (q - p) * u
    return r / np.linalg.norm(r)


class Small:
    def __init__(self, cfg, az, actors, at):
        self.c, self.az, self.ac = cfg, az, actors
        self.keys = sorted((dict(k, t=at(k["t"])) for k in cfg["keys"]), key=lambda k: k["t"])
        tr = lambda n, d: track(cfg.get(n) or [[0] + d], at)      # noqa: E731
        self.look, self.lids = tr("look", [0, 0]), tr("lids", [1])
        self.sq = [(at(t), a) for t, a in cfg.get("sq", [])]
        self.swell = [(at(t), a) for t, a in cfg.get("swell", [])]
        self.shake = [(at(a), at(b), v) for a, b, v in cfg.get("shake", [])]

    def state(self, k, t):
        """where key k has the cloud at time t: middle, size, turn, how much a beard"""
        kind = k.get("kind", "normal")
        size = np.array(SIZE[kind] if "size" not in k else tuple(k["size"]) + (k["size"][0],), float)
        d = np.array(k.get("d", (0, 0, 0)), float)
        if "on" in k:
            q, at = head(self.ac[k["on"]], max(0.0, t - self.c.get("lag", 0.05)))
            low, fwd = ON.get(kind, ON["sit"])
            if kind == "beard":
                low, fwd = 3.7 - size[1], 1.15
            return at((0.0, fwd, low + size[1] / 2)) + d, size, quat(q), float(kind == "beard")
        x, y = k["at"]
        z = k["top"] - size[1] / 2 if "top" in k else k["low"] + size[1] / 2
        return np.array([x, y, z]) + d, size, quat(rz(self.az)), 0.0

    def __call__(self, t):
        a = [k for k in self.keys if k["t"] <= t + 1e-6][-1:] or self.keys[:1]
        a = a[0]
        p, s, q, bd = self.state(a, t)
        nx = [k for k in self.keys if k["t"] > max(t, a["t"]) + 1e-6][:1]
        if nx and t > a["t"]:
            b = nx[0]
            u = EASE[b.get("ease", "smooth")]((t - a["t"]) / (b["t"] - a["t"]))
            p2, s2, q2, b2 = self.state(b, t)
            p, s, q, bd = p + (p2 - p) * u, s + (s2 - s) * u, mix(q, q2, u), bd + (b2 - bd) * u
        f = 0.0
        for t0, v in self.sq:                                # flat at once, a little too tall, still
            if t >= t0:
                f += v * math.exp(-6.5 * (t - t0)) * math.cos(2 * math.pi * 2.6 * (t - t0)) * min(1.0, (t - t0) / 0.045 + 0.35)
        for t0, v in self.swell:
            f -= v * math.sin(math.pi * max(0.0, min(1.0, (t - t0) / 0.24)))
        low = p[2] - s[2 - 1] / 2                                # a flat cloud keeps its lower edge where it is
        s = s * np.array([1 + 0.55 * f, max(0.35, 1 - f), 1 + 0.55 * f])
        if a.get("on") or (nx and nx[0].get("on")):
            p = np.array([p[0], p[1], low + s[1] / 2]) if f else p
        for t0, t1, v in self.shake:
            if t0 < t < t1:
                g = _s((t - t0) / 0.12) * _s((t1 - t) / 0.12) * v
                p = p + rz(self.az) @ np.array([g * math.sin(2 * math.pi * 7 * t), 0, 0.3 * g * math.sin(2 * math.pi * 9 * t)])
        if self.c.get("bob") and "on" not in a:
            p = p + np.array([0, 0, self.c["bob"] * math.sin(2 * math.pi * 0.55 * t)])
        return p, s, q, bd


def stage(cfg, S, actors, at):
    """called by tools/plan_story.build_beat: wraps the scene's bake"""
    az = cfg.get("az", 0)
    small = Small(cfg["small"], az, actors, at) if cfg.get("small") else None
    big = cfg.get("big")
    big_way = track(big.get("move") or [[0, 0, 0, 0]], at) if big else None
    rain = cfg.get("rain")
    amount = track(rain["amount"], at) if rain else None
    balls = [(b.get("mat", "cloud"), b["r"], track(b["keys"], at), at(b["keys"][0][0]), at(b["keys"][-1][0])) for b in cfg.get("balls", [])]
    peep = cfg.get("peep")
    peep_way = track(peep["keys"], at) if peep else None
    shade = track(cfg["shade"], at) if cfg.get("shade") else None
    up = np.array([0, 0, 1.0])

    def spawn(fps):
        """every ball of breath and fluff: (material, born, life, from, to(t), radius from, radius to)"""
        out = []
        for n, br in enumerate(cfg.get("breaths", [])):
            r, kd = random.Random(n + 5), br["kind"]
            t0, t1, life = at(br["at"]), at(br["until"]), LIFE[kd]
            gap = 1.37 / fps / (RATE[kd] if kd != "wide" else 0.5)            # not in step with the pictures, or the stream seems to stand still
            for f in range(int((t1 - t0) / gap) + 1):
                for m in (0,):
                    t = t0 + f * gap
                    if br.get("who"):
                        a = actors[br["who"]]
                        fwd, z = MOUTH[br["who"]]
                        p = head(a, t)[1]((0, fwd * a.size, z * a.size))
                    else:
                        p = np.array(br["from"], float)
                    sp = dict(wide=0.75, huge=0.95, thin=0.05).get(kd, 0.5)
                    off = np.array([r.uniform(-sp, sp), r.uniform(-sp, sp), 0])
                    to = (lambda tt, o=off: small(min(tt, S.duration))[0] - up * 0.9 + o) if "to" not in br else (lambda tt, o=off, q=np.array(br["to"], float): q + o)
                    reach = br.get("reach", 1.0)
                    out.append(("breath", t, life, (lambda tt, q=p: q), (lambda tt, q=p, w=to, k=reach: q + (w(tt) - q) * k), *BALL[kd]))
        for n, (t, m) in enumerate(cfg.get("fluff", [])):
            t, r = at(t), random.Random(n + 50)
            c, s, _q, _b = small(t)
            for i in range(m):
                sd = 1 if i % 2 else -1
                p = c + rz(az) @ np.array([sd * s[0] * 0.5, 0.3, -0.25 * s[1]])
                e = p + rz(az) @ np.array([sd * r.uniform(0.6, 1.3), r.uniform(-0.3, 0.3), 0]) + up * r.uniform(-0.5, 0.5)
                out.append(("cloud", t, r.uniform(0.35, 0.5), (lambda tt, q=p: q), (lambda tt, q=e: q), 0.17, 0.02))
        return out

    old = S.bake

    def bake(fps=30):
        data = old(fps)
        sp = spawn(fps)
        r4 = lambda v: [round(float(x), 4) for x in v]      # noqa: E731
        out = []
        for i in range(len(data["frames"])):
            t = i / fps
            f = {}
            if small:
                p, s, q, bd = small(t)
                f["small"] = r4(p) + r4(q) + r4(s) + [round(bd, 3)] + r4(small.look(t)) + r4(small.lids(t))
            if big:
                f["big"] = r4([big["at"][0] + big_way(t)[0], big["at"][1] + big_way(t)[1], big["low"] + big_way(t)[2]])
            f["puffs"] = []
            for mt, t0, life, a, b, r0, r1 in sp:
                u = (t - t0) / life
                if 0 <= u < 1:
                    e = 1 - (1 - u) ** 1.6
                    p = a(t) + (b(t) - a(t)) * e
                    rr = (r0 + (r1 - r0) * e) * min(1.0, u / 0.12 + 0.3) * min(1.0, (1 - u) / 0.25)
                    f["puffs"].append([mt] + r4([*p, rr]))
            for mt, rad, way, t0, t1 in balls:
                if t0 - 1e-6 <= t <= t1:
                    v = way(t)
                    f["puffs"].append([mt] + r4([*v[:3], rad * (v[3] if len(v) > 3 else 1.0)]))
            if rain:
                f["rain"] = round(max(0.0, amount(t)[0]), 3)
            if peep:
                v = peep_way(t)
                a = actors[peep["who"]]
                q, w = head(a, t)
                f["peep"] = [r4(w((sd * 0.62, 2.35, 3.0))) for sd in (-1, 1)] + [r4(quat(q)), round(v[0], 3), round(v[1], 3)]
            if shade:
                x, y, rr = shade(t)
                f["shade"] = r4([x, y, L.ground(x, y), rr])
            out.append(f)
        st = {k: cfg[k] for k in ("tulips", "bow", "deep") if k in cfg}
        st.update(az=az, bump=bool(big and big.get("bump")), rain=dict(at=rain["at"], top=rain["from"]) if rain else None)
        data["cloud5"] = dict(st, frames=out)
        return data
    S.bake = bake
