"""CLOUD PLAY (film 5 "Pipo's Tiny Puff"): the little cloud, the breaths that lift it, the big clouds, rain, tulips, rainbow.

A beat with the key "cloud" gets data["cloud5"] in its bake; render/cloudfx.py draws it. Nothing here runs for other films.
All places are studs from the hilltop (scenes/little_cloud_layout.py): x, y, and z over the grass of the top. Times are like in "do".

"cloud": {
  "az": 12,                                 the way the little cloud looks when it is not on a friend
  "small": {
     "keys": [{"t": 0, "on": "pipo", "kind": "sit"},                         sits on that friend and follows the head
              {"t": 1.2, "at": [1.0, 0.6], "top": 7.5, "ease": "rise"}, ...],   or hangs at a place ("top" | "low" edge)
                kind: normal tiptoe cover sit hat beard (render/cloudshape.py; places: AT); "size": [w, h] stretches it;
                "ease" = how it gets to this key: smooth | rise (fast, then slow) | fall (slow, then fast) | line;
                "d": [x, y, z] moved by so much;  "off": the same in the friend's own directions (right, ahead, up)
     "sq":  [[t, amount(, "soft")], ...]    a landing: flat, up again, still (amount 0.3 = a third flatter); "soft" = back without a swing
     "swell": [[t, amount], ...]            one soft swell and back
     "shake": [[t0, t1, amount], ...]       trembles;  "bob": 0.06  hangs softly in the air
     "look": [[t, right, up], ...]          where its two dots look, -1..1 (stand-in for the face);  "lids": [[t, 0..1], ...]  1 = open, 0 = no eyes at all
     "oh": [[t0, t1]]                       a short surprise: the small round mouth. ONLY without any breath in the shot (it stops otherwise)
     "lag": 0.08}                           follows the head so much later
  "big": {"at": [x, y], "low": 16.5, "bump": false, "move": [[t, dx, dy, dz], ...]},
  "breaths": [{"who" | "from": [x, y, z], "kind": "wide" | "huge" | "thin" | "round", "at", "until", "to": [x, y, z] (else: the cloud),
                "seen": 0..1 (drawn from that part of its way on), "by": [[x, y, z], ...] (goes through these places, studs from the mouth, before its goal), "size": [1.0, 1.0] (times as big at the mouth, at the end), "under": 0.9 (its goal, so far below the cloud's middle), "pale": true (paler on its way)}],
  "balls": [{"r": 0.25, "keys": [[t, x, y, z(, size)], ...], "mat": "puff"}],      a drop, or Pipo's round puff with
           "beak": {"who": "pipo", "at": t}   the keys are studs from the tip of his beak as it is at that time, or
           "under": true                      studs from the little cloud's underside (it goes along with the cloud);  "line": true = straight between the keys
  "fluff": [[t, n], ...]                    soft bits fly from the little cloud's sides
  "rain": {"at": [x, y], "from": 6.2, "amount": [[t, 0..1], ...]},
  "peep": {"who": "pipo", "keys": [[t, open, right], ...]},   two eyes in the fluff (shots 1, 2);
           "z": height of the holes (3.17), "lids": the lower lid's angle behind them, so that no yellow shows under the eye
  "shade": [[t, x, y, r], ...],             a soft shadow on the grass
  "tuft": [[t, amount], ...]                a breath of air on Pipo's head feather: it leans back and swings out (it follows her head by itself)
  "petal": [[t, 0..1], ...]                 the middle tulip's loose petal lifts (1 = 18 degrees) and falls back
  "slim": "pipo:0.05"                       KIDS_SLIM_SHADOW for this shot: no dotted lines above the lids
  "tulips": [0, 1, 2], "bow": true, "sky": true (only the sky behind the clouds: the hill and the sea are away)}"""
import math
import os
import random
import sys

import numpy as np

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in ("core", "scenes", "render"):
    if os.path.join(B, _p) not in sys.path:
        sys.path.insert(0, os.path.join(B, _p))
import anim  # noqa: E402
import cloudshape as CS  # noqa: E402
import little_cloud_layout as L  # noqa: E402

KINDS = ("sit", "hat", "beard", "tiptoe", "cover")      # the shapes besides the normal one (render/cloudmesh.py KEYS)
SIZE = dict(normal=(2.75, 1.94), tiptoe=(2.61, 2.13), sit=(2.75, 1.56), hat=(3.17, 1.36), beard=(1.72, 1.47), cover=(4.24, 4.25))      # wide, high
# on a friend: height of the origin over the feet (the underside; a beard hangs from it), how far ahead (know-how/little-cloud-shapes.md)
AT = dict(cover=(0.15, 0.10), beard=(3.70, 1.00), pipo=(3.85, 0.10), bomi=(4.62, 0.25), tali=(4.75, 0.15), miso=(4.4, 0.10))
SWITCH = 0.125                              # the cover comes and goes in 3 pictures: a half-way cover tears
LIFE = dict(wide=0.38, huge=0.26, thin=0.30, round=0.4, cat=0.34)
BALL = dict(wide=(0.20, 0.9), huge=(0.22, 1.1), thin=(0.13, 0.16), round=(0.25, 0.25), cat=(0.13, 0.30))      # radius at the mouth, at the end
RATE = dict(wide=1, huge=3, thin=2, round=1, cat=2)
BEAK = (1.62, 2.66)                         # the tip of pipo's beak: ahead, up (model size 1)
MOUTH = dict(pipo=(1.35, 2.75), tali=(1.85, 4.12), miso=(1.25, 3.05), bomi=(1.75, 3.15))      # in front of the middle, over the feet (model size 1)

# Bomi's trunk (tools/kids_3d_cast4.py BOMI_TRUNKS["b"], bomi_blow): forward, up, radius along its middle line, before the head is grown
TRUNK = ((0.72, 3.44, 0.28), (1.05, 3.41, 0.255), (1.32, 3.34, 0.22), (1.52, 3.26, 0.18), (1.69, 3.24, 0.15), (1.82, 3.31, 0.13), (1.84, 3.43, 0.12), (1.77, 3.52, 0.11))
TRUNK_UP, TRUNK_DROOP, HEAD_GROWN = 58.0, 20.0, 1.26


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


EASE = dict(smooth=_s, line=lambda u: u, rise=lambda u: 1 - (1 - u) ** 2.2, fall=lambda u: u * u)


def through(q, u):
    """a soft line through all the places q, u 0..1 (Catmull-Rom)"""
    n = len(q) - 1
    i = min(n - 1, int(u * n))
    f = u * n - i
    a, b, c, d = q[max(0, i - 1)], q[i], q[i + 1], q[min(n, i + 2)]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def track(keys, at, line=False):
    ks = [(at(k[0]), [float(v) for v in k[1:]]) for k in keys]

    def f(t):
        if t <= ks[0][0]:
            return ks[0][1]
        for (a, p), (b, q) in zip(ks, ks[1:]):
            if t < b:
                u = (t - a) / max(1e-6, b - a)
                u = u if line else _s(u)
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


def shape_at(a, name, t):
    """value of a model shape of the friend (anim.Actor.shape) at time t"""
    g = 0.0
    for t0, v, dur in getattr(a, "shape_keys", {}).get(name, []):
        if t < t0:
            break
        g = v if t >= t0 + dur else g + (v - g) * _s((t - t0) / dur)
    return g


def trunk(a, t, n=36):
    """(places, radii) along the middle of Bomi's trunk in the set, root to tip, curled or lifted as his shape "blow" says"""
    c = np.array(TRUNK)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    pts = []
    for q in np.linspace(0, len(c) - 3, n + 1):
        i = min(int(q), len(c) - 4)
        u, (p0, p1, p2, p3) = q - i, c[i:i + 4]
        pts.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    pts = np.array(pts)
    d = np.gradient(pts[:, :2], axis=0)
    rest = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    ds = np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1)
    x = np.concatenate([[0.0], np.cumsum(ds)]) / ds.sum()
    u = np.clip((x - 0.04) / 0.5, 0, 1)
    up = rest[0] + (math.radians(TRUNK_UP) - rest[0]) * u * u * (3 - 2 * u) - math.radians(TRUNK_DROOP) * x ** 2
    th = rest + shape_at(a, "blow", t) * (up - rest)
    way = np.stack([np.cos(th), np.sin(th)], 1)
    yz = pts[0, :2] + np.concatenate([[[0.0, 0.0]], np.cumsum(0.5 * (way[1:] + way[:-1]) * ds[:, None], axis=0)])
    h, k = head(a, t)[1], a.size
    return np.array([h((0, y * HEAD_GROWN * k, (2.62 + (z - 2.62) * HEAD_GROWN) * k)) for y, z in yz]), pts[:, 2] * HEAD_GROWN * k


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
        self.sq = [(at(q[0]), q[1], len(q) > 2) for q in cfg.get("sq", [])]
        self.swell = [(at(t), a) for t, a in cfg.get("swell", [])]
        self.oh = [(at(a), at(b)) for a, b in cfg.get("oh", [])]
        self.shake = [(at(a), at(b), v) for a, b, v in cfg.get("shake", [])]

    def state(self, k, t):
        """where key k has the cloud at time t: origin, stretch (wide, high), turn, weights of KINDS"""
        kind = k.get("kind", "normal")
        w = np.array([float(n == kind) for n in KINDS])
        wide, high = SIZE[kind]
        sc = np.ones(2)
        if "size" in k:
            if kind == "normal" and k["size"][1] > high:            # taller than itself: on tiptoe
                w[3] = min(1.0, (k["size"][1] - high) / 0.19)
                wide, high = wide - 0.14 * w[3], high + 0.19 * w[3]
            sc = np.array([k["size"][0] / wide, k["size"][1] / high])
        d = np.array(k.get("d", (0, 0, 0)), float)
        if "on" in k:
            q, at = head(self.ac[k["on"]], max(0.0, t - self.c.get("lag", 0.05)))
            low, fwd = AT.get(kind) or AT[k["on"]]
            lx, ly, lz = k.get("off", (0, 0, 0))
            return at((lx, fwd + ly, low + lz)) + d, sc, quat(q), w
        x, y = k["at"]
        z = k["top"] - high * sc[1] if "top" in k else k["low"]
        return np.array([x, y, z]) + d, sc, quat(rz(self.az)), w

    def __call__(self, t):
        """-> middle, (wide, high) as seen, turn, origin, stretch (x, y, z), weights"""
        a = ([k for k in self.keys if k["t"] <= t + 1e-6][-1:] or self.keys[:1])[0]
        p, s, q, w = self.state(a, t)
        nx = [k for k in self.keys if k["t"] > max(t, a["t"]) + 1e-6][:1]
        if nx and t > a["t"]:
            b = nx[0]
            span = b["t"] - a["t"]
            u = EASE[b.get("ease", "smooth")]((t - a["t"]) / span)
            p2, s2, q2, w2 = self.state(b, t)
            v = u if (a.get("kind") == "cover") == (b.get("kind") == "cover") else min(1.0, (t - a["t"]) / min(SWITCH, span))
            p, s, q, w = p + (p2 - p) * u, s + (s2 - s) * u, mix(q, q2, u), w + (w2 - w) * v
        f = 0.0
        for t0, v, soft in self.sq:                          # flat at once, a little too tall, still ("soft": back without a swing)
            if t >= t0 and soft:
                f += v * math.exp(-5.0 * (t - t0)) * min(1.0, (t - t0) / 0.045 + 0.35)
            elif t >= t0:
                f += v * math.exp(-6.5 * (t - t0)) * math.cos(2 * math.pi * 2.6 * (t - t0)) * min(1.0, (t - t0) / 0.045 + 0.35)
        for t0, v in self.swell:
            f -= v * math.sin(math.pi * max(0.0, min(1.0, (t - t0) / 0.24)))
        sc = np.array([s[0] * (1 + 0.55 * f), s[0] * (1 + 0.55 * f), s[1] * max(0.35, 1 - f)])      # round its origin: the underside stays where it is
        for t0, t1, v in self.shake:
            if t0 < t < t1:
                g = _s((t - t0) / 0.12) * _s((t1 - t) / 0.12) * v
                p = p + rz(self.az) @ np.array([g * math.sin(2 * math.pi * 7 * t), 0, 0.3 * g * math.sin(2 * math.pi * 9 * t)])
        if self.c.get("bob") and "on" not in a:
            p = p + np.array([0, 0, self.c["bob"] * math.sin(2 * math.pi * 0.55 * t)])
        r = 1 - float(w.sum())
        wide, high = (r * SIZE["normal"][i] + sum(w[j] * SIZE[k][i] for j, k in enumerate(KINDS)) for i in (0, 1))
        half = 0.5 * (r * SIZE["normal"][1] + sum(w[j] * SIZE[k][1] * (-1 if k == "beard" else 1) for j, k in enumerate(KINDS)))
        M = turn_of(q)
        return p + M @ np.array([0, 0, half * sc[2]]), np.array([wide * sc[0], high * sc[2]]), q, p, sc, w


def turn_of(q):
    """(w, x, y, z) -> matrix"""
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def stage(cfg, S, actors, at):
    """called by tools/plan_story.build_beat: wraps the scene's bake"""
    az = cfg.get("az", 0)
    small = Small(cfg["small"], az, actors, at) if cfg.get("small") else None
    if small and small.oh and (cfg.get("breaths") or cfg.get("balls") or cfg.get("sky")):
        raise ValueError("the cloud's round surprised mouth never with a breath in the shot, and not high up (it would look as if it blew)")
    gust = [(at(t), v) for t, v in cfg.get("tuft", [])]
    big = cfg.get("big")
    big_way = track(big.get("move") or [[0, 0, 0, 0]], at) if big else None
    rain = cfg.get("rain")
    amount = track(rain["amount"], at) if rain else None
    balls = [(b.get("mat", "puff"), b["r"], track(b["keys"], at, b.get("line")), at(b["keys"][0][0]), at(b["keys"][-1][0]), b) for b in cfg.get("balls", [])]
    peep = cfg.get("peep")
    peep_way = track(peep["keys"], at) if peep else None
    leaf = track(cfg["petal"], at) if cfg.get("petal") else None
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
                        if getattr(a, "shape_keys", None):              # through the trunk: the breath starts just off its tip
                            line, _r = trunk(a, t)
                            p = line[-1] + (line[-1] - line[-4]) / np.linalg.norm(line[-1] - line[-4]) * 0.3
                    else:
                        p = np.array(br["from"], float)
                    sp = dict(wide=0.75, huge=0.95, thin=0.05).get(kd, 0.5)
                    off = np.array([r.uniform(-sp, sp), r.uniform(-sp, sp), 0]) * br.get("spread", 1.0)
                    to = (lambda tt, o=off: small(min(tt, S.duration))[0] - up * br.get("under", 0.9) + o) if "to" not in br else (lambda tt, o=off, q=np.array(br["to"], float): q + o)
                    reach = br.get("reach", 1.0)
                    mid = None
                    if br.get("by"):                                    # out of the mouth and past the face first, then toward the cloud
                        mid = [p + np.array(q_, float) for q_ in br["by"]]
                    out.append(("breath*" if br.get("pale") else "breath", t, life, (lambda tt, q=p: q), (lambda tt, q=p, w=to, k=reach: q + (w(tt) - q) * k), *(v * q_ for v, q_ in zip(BALL[kd], br.get("size", (1.0, 1.0)))), br.get("seen", 0.3 if kd == "huge" else 0), mid))
        for n, (t, m) in enumerate(cfg.get("fluff", [])):
            t, r = at(t), random.Random(n + 50)
            c, s = small(t)[:2]
            for i in range(m):
                sd = 1 if i % 2 else -1
                p = c + rz(az) @ np.array([sd * s[0] * 0.5, 0.3, -0.25 * s[1]])
                e = p + rz(az) @ np.array([sd * r.uniform(0.6, 1.3), r.uniform(-0.3, 0.3), 0]) + up * r.uniform(-0.5, 0.5)
                out.append(("cloud", t, r.uniform(0.35, 0.5), (lambda tt, q=p: q), (lambda tt, q=e: q), 0.17, 0.02, 0, None))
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
                c_, _s2, q, p, sc, w_ = small(t)
                f["small"] = dict(at=r4(p), q=r4(q), sc=r4(sc), w=r4(w_), look=r4(small.look(t)), lid=round(small.lids(t)[0], 4), mid=r4(c_))
                if small.oh:
                    f["small"]["oh"] = round(max(_s((t - a_) / 0.05 + 1) * _s((b_ - t) / 0.05 + 1) for a_, b_ in small.oh), 3)
            if big:
                f["big"] = r4([big["at"][0] + big_way(t)[0], big["at"][1] + big_way(t)[1], big["low"] + big_way(t)[2]])
            f["puffs"] = []
            for mt, t0, life, a, b, r0, r1, seen, mid in sp:
                u = (t - t0) / life
                if seen <= u < 1:          # (the huge breath is seen once it has left the face)
                    e = 1 - (1 - u) ** 1.6
                    p = a(t) + (b(t) - a(t)) * e if mid is None else through([a(t)] + mid + [b(t)], e)
                    rr = (r0 + (r1 - r0) * e) * min(1.0, u / 0.12 + 0.3) * min(1.0, (1 - u) / 0.25)
                    f["puffs"].append([mt if mt[-1] != "*" else mt[:-1] + ("", "2", "3", "4")[min(3, int(u * 4))]] + r4([*p, rr]))
            for mt, rad, way, t0, t1, bl in balls:
                if t0 - 1e-6 <= t <= t1:
                    v = list(way(t))
                    o = np.zeros(3)
                    if "beak" in bl:
                        a_ = actors[bl["beak"]["who"]]
                        o = head(a_, at(bl["beak"]["at"]))[1]((0, BEAK[0] * a_.size, BEAK[1] * a_.size))
                    elif bl.get("under"):
                        o = small(t)[3]
                    v[:3] = [p_ + q_ for p_, q_ in zip(v[:3], o)]
                    f["puffs"].append([mt] + r4([*v[:3], rad * (v[3] if len(v) > 3 else 1.0)]))
            if rain:
                f["rain"] = round(max(0.0, amount(t)[0]), 3)
            if peep:
                v = peep_way(t)
                a = actors[peep["who"]]
                q, w = head(a, t)
                act = data["frames"][len(out)]["actors"][peep["who"]].get("act")
                if act and "lids" in peep and v[0] >= 0.5 and act[1] <= -39:      # not in a blink
                    act[1] = peep["lids"]
                f["peep"] = [r4(w((ex, AT["cover"][1], AT["cover"][0] + peep.get("z", ez)))) for ex, ez in CS.EYES] + [r4(quat(q)), round(v[0], 3), round(v[1], 3)]
            if leaf:
                f["petal"] = round(leaf(t)[0], 3)
            if shade:
                x, y, rr = shade(t)
                f["shade"] = r4([x, y, L.ground(x, y), rr])
            out.append(f)
        st = {k: cfg[k] for k in ("tulips", "bow", "sky") if k in cfg}
        st.update(az=az, bump=bool(big and big.get("bump")), rain=dict(at=rain["at"], top=rain["from"]) if rain else None)
        if peep and "z" in peep:
            st["eye_z"] = peep["z"]
        data["cloud5"] = dict(st, frames=out)
        if cfg.get("slim"):
            data["slim_shadow"] = cfg["slim"]
        if "pipo" in data["actors"]:                       # her head feather is soft (blender/kids_joints.py TUFTS)
            data["soft_tuft"] = True
            for i, fr in enumerate(data["frames"]):
                g = sum(v * _s((i / fps - t0) / 0.06) * math.exp(-7.0 * max(0.0, i / fps - t0)) for t0, v in gust if i / fps > t0)
                w_ = out[i]["small"]["w"][KINDS.index("cover")] if small else 0.0
                if w_ > 0.005 and "pipo" in fr["actors"]:      # the cloud lies on it: small under the cover, up again as the cloud hops off
                    fr["actors"]["pipo"]["tuft_press"] = w_
                if g > 0.005 and "pipo" in fr["actors"]:
                    fr["actors"]["pipo"]["gust"] = [round(0.1 * g, 4), round(-0.32 * g, 4), 0.0]
        return data
    S.bake = bake
