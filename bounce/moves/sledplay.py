"""SLED PLAY (2026-12-24, film "One Sled", opt-in verbs): hands that really hold, bodies that really pull.

Every verb below is a function of the FINISHED pose (a.post) or a small extra layer, so walking, sitting, looking
and breathing stay as they are. Hold points are given in the thing's own frame and follow it on every frame.

  {"who", "do": "hold_on", "at", "until", "left": P, "right": P, "ease": 0.15}
        that fist goes to the point P and stays there. P = ["prop:sled", x, y, z] (prop frame: x right, y ahead)
        or ["world", [[time, x, y, z], ...]], or ["pipo", x, y, z] (that friend's torso frame, from the shoulder line's middle, x right, y ahead, z up; the friend's
        own name = a place on the own body, a hand on the lap).
        An arm that cannot reach points at P, stretched.
  {"who", "do": "tug", "at", "until", "lean": 12, "low": 14, "pulls": ["w0", "w1"], "more": 9, "dur": 0.34}
        standing pull: feet nailed where the friend stands, heels dug in, the whole body hangs back `lean` degrees
        from the feet, knees give `low`; at each pull `more` degrees further back (quick), then half way up again.
        "keys": [[time, lean, low], ...] instead: lean < 0 = dragged forward by the others. End it with "until"
        and follow it with "plop" when the grip is lost.
        "left", "right": the same points as in hold_on: then the friend never leans further than the arms reach (the
        sled that swings away drags the friend along).
  {"who", "do": "plop", "at", "dist": 1.2, "on": height the friend falls from}
        lands on the bottom: thrown back by the lost grip, arms up, snow puff, squash, a small second bounce.
        Stays seated. For a friend on a sled seat ("off": seconds until the sled is gone from under): stays in the
        air of the seat until then, and drops.
  {"who", "do": "scoot", "at", "dur", "to": [dx, dy]}    a seated friend shuffles that far on the seat (seat frame)
  {"who", "do": "seat_at", "to": [dx, dy]}               the same offset from the first frame (the next beats)
  {"who", "do": "curve", "at", "ch": {"torso.pitch": [[0, 0], [0.2, -8], [0.5, 0]]}}    extra motion, added; times
        from "at"; smooth between the keys; held after the last key
  {"who", "do": "puff", "at", "pos": [x, y, z], "n": 6, "spread": 1.4, "size": 0.6, "dur": 0.5}   snow flies up there
  {"who", "do": "soft", "at", "until", "pitch": 18, "nod": 10}   body and head never bow further than this (a sit from
        a small height threw a big head 77 deg forward for one frame)
  {"who", "do": "laugh", "at", "until", "amp": 1.0}      shaking shoulders and belly, head back
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
import anim  # noqa: E402

VERBS = ("hold_on", "tug", "plop", "scoot", "seat_at", "curve", "laugh", "puff", "soft")


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _track(keys):
    """[(t, v)] -> smooth curve through the keys (each piece eases in and out only where the direction turns)."""
    ks = sorted((float(t), float(v)) for t, v in keys)
    ts, vs = [k[0] for k in ks], [k[1] for k in ks]
    n = len(ks)
    m = [0.0] * n
    for i in range(1, n - 1):
        d0, d1 = (vs[i] - vs[i - 1]) / (ts[i] - ts[i - 1]), (vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i])
        m[i] = 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)

    def fn(t):
        if t <= ts[0]:
            return vs[0]
        if t >= ts[-1]:
            return vs[-1]
        i = max(k for k in range(n) if ts[k] <= t)
        h = ts[i + 1] - ts[i]
        u = (t - ts[i]) / h
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * h * m[i] + (3 * u2 - 2 * u3) * vs[i + 1]
                + (u3 - u2) * h * m[i + 1])
    return fn


# ------------------------------------------------------------------ arms: the fist on a point

def arm_to(avatar, side, g, tw=0.0, front=True):
    """Arm channels that put the middle of the hand on g (torso axes, from the shoulder pivot, studs).
    -> ({swing, raise, twist, elbow}, distance left open). Exact: the elbow gives the length, swing and raise the
    direction; tw turns the elbow out. front (a grip ahead of the body): swing and twist give the direction, the
    elbow stays under the hand; without it swing and raise (a grip beside the body)."""
    seg = anim.limb_geo(avatar)["Right Arm" if side > 0 else "Left Arm"]
    hr = anim.body_nums(avatar)["hand_r"]
    tip = seg["tip"]
    hand = (tip[0], tip[1], tip[2] + hr)
    want = math.sqrt(sum(v * v for v in g)) or 1e-6
    ln = lambda e: math.sqrt(sum(v * v for v in anim.limb_point(seg, hand, e)))
    lo, hi = 0.0, 130.0
    if want >= ln(0.0):
        e = 4.0
    elif want <= ln(hi):
        e = hi
    else:
        for _ in range(30):
            mid = (lo + hi) / 2
            if ln(mid) > want:
                lo = mid
            else:
                hi = mid
        e = (lo + hi) / 2
    h = anim.limb_point(seg, hand, e)
    r = ln(e)
    q = [v * r / want for v in g]                     # the reachable point in that direction
    R0 = math.hypot(h[1], h[2]) or 1e-6
    if front and abs(q[2]) < R0:                      # z of Rx(s) h = hy sin s + hz cos s = R0 sin(s + b)
        b = math.atan2(h[2], h[1])
        k = math.asin(max(-1.0, min(1.0, q[2] / R0)))
        s = min(((v - b + math.pi) % (2 * math.pi) - math.pi for v in (k, math.pi - k)), key=lambda v: abs(v - 0.6))
        v = anim._mv(anim._rx(s), h)
        a = (math.atan2(q[1], q[0]) - math.atan2(v[1], v[0]) + math.pi) % (2 * math.pi) - math.pi
        return ({"swing": math.degrees(s), "raise": 0.0, "twist": math.degrees(a if side > 0 else -a), "elbow": e},
                abs(want - r))
    a = math.radians(tw if side > 0 else -tw)
    # y of Rz(a) Rx(sw) h = sin(a) hx + cos(a) (hy cos sw - hz sin sw) = q_y
    R = math.hypot(h[1], h[2]) or 1e-6
    if abs(math.sin(a) * h[0] - q[1]) > abs(math.cos(a)) * R:      # straight ahead: the arm hangs a little outward,
        o = math.acos(max(-1.0, min(1.0, abs(q[1]) / r)))
        f0 = math.atan2(h[0], R) if q[1] >= 0 else -math.atan2(h[0], R)
        a = min((f0 + o, f0 - o), key=lambda v: abs(v - a))
    c = (q[1] - math.sin(a) * h[0]) / math.cos(a)
    base = math.atan2(-h[2], h[1])                    # hy cos s - hz sin s = R cos(s - base)
    k = max(-1.0, min(1.0, c / R))
    best = None
    for s in (base + math.acos(k), base - math.acos(k)):
        s = (s + math.pi) % (2 * math.pi) - math.pi
        v = anim._mv(anim._mm(anim._rz(a), anim._rx(s)), h)
        ra = math.atan2(q[0], q[2]) - math.atan2(v[0], v[2])
        ra = (ra + math.pi) % (2 * math.pi) - math.pi
        cost = abs(ra) + 0.3 * abs(s)
        if best is None or cost < best[0]:
            best = (cost, s, ra)
    _c, s, ra = best
    M = anim._mm(anim._ry(ra), anim._mm(anim._rz(a), anim._rx(s)))
    p = anim._mv(M, h)
    out = {"swing": math.degrees(s), "raise": math.degrees(-ra if side > 0 else ra), "twist": math.degrees(a if side > 0 else -a), "elbow": e}
    return out, math.sqrt(sum((p[i] - g[i]) ** 2 for i in range(3)))


def _frame(a, p):
    """(torso matrix, x, y, z of the torso pivot in the world, yaw) of the pose p as Actor.world() places it."""
    eul = anim.joint_eulers(p)
    T = anim._euler(eul["Torso"])
    x, y = p["root.x"], p["root.y"]
    yw = math.radians(p["root.yaw"])
    pv = p.get("root.pivot", 0.0)
    if pv:
        dx, dy = a._pivot_point(T, pv)
        dx, dy = dx * a.size, dy * a.size
        x += dx * math.cos(yw) - dy * math.sin(yw)
        y += dx * math.sin(yw) + dy * math.cos(yw)
    g = max(0.0, min(1.0, p["root.ground"]))
    z = p["root.z"] - (g * anim.lowest_point(eul, a.avatar, anim.bends(p)) if g else 0.0)
    th = anim.body_shape(a.avatar)[2]
    return T, x, y, z + th * (1.0 - p.get("root.squash", 0.0)), yw


def _to_world(T, x, y, z, yw, v):
    q = anim._mv(T, v)
    c, s = math.cos(yw), math.sin(yw)
    return (x + q[0] * c - q[1] * s, y + q[0] * s + q[1] * c, z + q[2])


def _to_torso(T, x, y, z, yw, w):
    d = (w[0] - x, w[1] - y, w[2] - z)
    c, s = math.cos(yw), math.sin(yw)
    r = (d[0] * c + d[1] * s, -d[0] * s + d[1] * c, d[2])
    return anim._mv(tuple(zip(*T)), r)


def hold_on(a, t0, t1, left=None, right=None, ease=0.15, ease_out=0.12, tw=0.0, on=False, front=True):
    """left / right: fn(t) -> world point or None."""
    a._holds = getattr(a, "_holds", [])
    rec = dict(t0=t0, t1=t1, open=[], left=left, right=right)
    a._holds.append(rec)

    def _hands(actor, t, p):
        w = (1.0 if on else _s((t - t0) / ease + 0.0)) * (1.0 - _s((t - t1) / ease_out))
        if w <= 0.0 or (t < t0 - 1e-9 and not on):
            return
        T, x, y, z, yw = _frame(actor, p)
        parts = anim.body_shape(actor.avatar)[1]
        for side, fn, g_ in ((-1, left, "larm"), (1, right, "rarm")):
            if fn is None:
                continue
            q = fn(t)
            q = q[1] if q[0] == "self" else _to_torso(T, x, y, z, yw, q)
            piv = parts["Right Arm" if side > 0 else "Left Arm"][0]
            ch, gap = arm_to(actor.avatar, side, tuple(q[i] - piv[i] for i in range(3)), tw, front)
            rec["open"].append((t, gap))
            for c, v in ch.items():
                p[g_ + "." + c] = p[g_ + "." + c] * (1 - w) + v * w
    a.post.append(_hands)


# ------------------------------------------------------------------ the standing pull

def tug(a, t0, t1, lean=12.0, low=14.0, pulls=(), more=9.0, dur=0.34, on=False, floor=0.0, keys=None, grip=None):
    """The body hangs back from planted feet. Everything is solved from the ankles, so nothing slides."""
    x0, y0, yaw0 = a.value("root.x", t0), a.value("root.y", t0), a.value("root.yaw", t0)
    ks = [(t0, lean if on else 0.0)] + ([] if on else [(t0 + 0.22, lean)])
    lo = [(t0, low if on else 0.0)] + ([] if on else [(t0 + 0.18, low)])
    for k, tp in enumerate(sorted(pulls)):
        if tp <= ks[-1][0] + 0.02:
            tp = ks[-1][0] + 0.03
        ks += [(tp, lean - 0.45 * more), (tp + 0.42 * dur, lean + more), (tp + dur, lean + 0.5 * more)]
        lo += [(tp, low * 0.7), (tp + 0.42 * dur, low * 1.7), (tp + dur, low * 1.2)]
    kx = lambda q: _track([(t, v) for i, (t, v) in enumerate(q) if i == 0 or t > q[i - 1][0] + 1e-4])
    fl, fk = kx(ks), kx(lo)
    if keys:                                          # [[time, lean, low], ...]: the whole to and fro by hand
        fl, fk = _track([k[:2] for k in keys]), _track([(k[0], k[2]) for k in keys])

    def ankle(p):
        eul = anim.joint_eulers(p)
        f = anim.foot_points(eul, a.avatar, anim.bends(p))
        m = [0.5 * (f["Left Leg"]["ankle"][i] + f["Right Leg"]["ankle"][i]) for i in range(3)]
        return m

    def solve(actor, t, p, L):
        k = fk(t)
        q = dict(p)
        for c in ("raise", "twist"):
            q["lleg." + c] = 7.0 if c == "raise" else 0.0
            q["rleg." + c] = 7.0 if c == "raise" else 0.0
        q["torso.pitch"] = -L + 0.35 * k + 0.25 * p["torso.pitch"]
        # legs go on in the line of the body, knees give: the hips sit down behind the heels
        for i, g_ in enumerate(("lleg", "rleg")):
            st = 7.0 if i == 0 else -5.0              # one foot a little ahead
            wld = 1.15 * L + k + st                   # thigh against the vertical, forward +
            q[g_ + ".swing"] = wld + q["torso.pitch"]
            q[g_ + ".knee"] = 1.3 * k
            q[g_ + ".foot"] = 0.55 * (wld - 1.3 * k)      # heel in, toes a little up
        q["head.nod"] = p["head.nod"] * 0.5 + 0.45 * L
        q["root.pivot"], q["root.ground"], q["root.squash"] = 0.0, 1.0, 0.0
        an = ankle(q)
        q["root.yaw"] = yaw0
        yw = math.radians(yaw0)
        q["root.x"] = x0 - (an[0] * math.cos(yw) - an[1] * math.sin(yw))
        q["root.y"] = y0 - (an[0] * math.sin(yw) + an[1] * math.cos(yw))
        q["root.z"] = floor
        return q

    def far(actor, t, q):
        """How much longer than the arms the way to the grip is (> 0 = the hands could not hold)."""
        T, x, y, z, yw = _frame(actor, q)
        parts, arm = anim.body_shape(actor.avatar)[1], 0.95 * anim.body_nums(actor.avatar)["arm"]
        out = -9.0
        for g_, side in ((0, "Left Arm"), (1, "Right Arm")):
            if grip[g_] is not None:
                g = _to_torso(T, x, y, z, yw, grip[g_](t))
                out = max(out, math.dist(g, parts[side][0]) - arm)
        return out

    def _pull(actor, t, p):
        if (t < t0 - 1e-9 and not on) or t > t1 + 0.1:
            return
        w = 1.0 - _s((t - t1) / 0.1)
        L = fl(t)
        q = solve(actor, t, p, L)
        if grip and far(actor, t, q) > 0:              # the thing pulls the friend along: lean as far as the arms say
            best, hi_, lo_ = (far(actor, t, q), L), L, None
            for k_ in range(1, 16):
                m_ = L - 3.0 * k_
                d_ = far(actor, t, solve(actor, t, p, m_))
                if d_ < 0:
                    lo_ = m_
                    break
                best, hi_ = min(best, (d_, m_)), m_
            if lo_ is None:                            # out of reach whatever the lean: the nearest pose
                lo_ = best[1]
            else:
                for _ in range(7):
                    mid = (lo_ + hi_) / 2
                    if far(actor, t, solve(actor, t, p, mid)) > 0:
                        hi_ = mid
                    else:
                        lo_ = mid
            q = solve(actor, t, p, lo_)
        for c, v in q.items():
            p[c] = p.get(c, 0.0) * (1 - w) + v * w if w < 1.0 else v
    a.post.append(_pull)
    a._tug_lean = fl
    return t1


# ------------------------------------------------------------------ down on the bottom

SEATED = {"torso.pitch": 6.0, "lleg.swing": 88.0, "rleg.swing": 88.0, "lleg.raise": 16.0, "rleg.raise": 16.0,
          "lleg.knee": 0.0, "rleg.knee": 0.0, "lleg.foot": -8.0, "rleg.foot": -8.0, "lleg.twist": 0.0, "rleg.twist": 0.0}


def plop(a, t, dist=1.2, scene=None, off=None, h=0.0, air=0.26, drag=0.0, dirn=None):
    """Falls back `dist` studs onto the bottom. off: seated on a sled that slides away: stays at the seat height
    h until t + off (dragged `drag` studs ahead), then drops. Seated until the end of the beat."""
    memo = {}
    t_land = t + (air if off is None else off + 0.13)
    lean = _track([(t, 0.0), (t + 0.10, -16.0), (t_land - 0.02, -20.0 if off is None else -13.0), (t_land + 0.07, 10.0),
                   (t_land + 0.24, 2.0), (t_land + 0.42, 7.0)])
    arms = _track([(t, 0.0), (t + 0.11, 1.0), (t_land, 0.85), (t_land + 0.09, 0.25), (t_land + 0.3, 0.12)])
    legs = _track([(t, 0.0), (t + 0.12, 0.35), (t_land - 0.03, 1.12), (t_land + 0.06, 1.0), (t_land + 0.14, 1.12), (t_land + 0.28, 1.0)])
    sq = _track([(t_land - 0.03, 0.0), (t_land + 0.05, 0.16), (t_land + 0.17, -0.03), (t_land + 0.32, 0.0)])
    head = _track([(t, 0.0), (t + 0.1, -10.0), (t_land, 6.0), (t_land + 0.09, 7.0), (t_land + 0.3, 0.0)])

    def _fall(actor, tt, p):
        if tt < t:
            return
        key = (id(actor._sim), len(actor.layers), len(actor.post))     # (the acting kit adds layers after us)
        if key not in memo:
            q = actor.sample(t - 1e-6)                 # where the last pose before the fall stood
            T, wx, wy, wz, yw = _frame(actor, q)
            hip = anim.body_nums(actor.avatar)["hip_z"] - anim.body_shape(actor.avatar)[2]
            memo.clear()
            memo[key] = (q, _to_world(T, wx, wy, wz, yw, (0, 0, hip)))
        p0, (x0, y0, hipz) = memo[key]
        yaw0 = p0["root.yaw"]
        u = (tt - t) / max(1e-6, t_land - t)
        w = _s((tt - t) / 0.09)
        out = dict(p)
        for c, v in SEATED.items():
            if c.startswith("torso"):
                continue
            s = legs(tt) if (c.endswith("swing")) else _s(u * 1.3)
            out[c] = p0.get(c, 0.0) * (1 - min(1.0, s)) + v * s if off is None else v * (1 if not c.endswith("swing") else 0.9 + 0.1 * s)
        out["torso.pitch"] = p0["torso.pitch"] * (1 - w) + (lean(tt)) * (w if off is None else 1.0)
        out["torso.roll"] = p["torso.roll"] * 0.4
        ar = arms(tt)
        for g_ in ("larm", "rarm"):
            out[g_ + ".swing"] = p0[g_ + ".swing"] * (1 - w) + w * (52 * ar + 6)
            out[g_ + ".raise"] = p0[g_ + ".raise"] * (1 - w) + w * (58 * ar + 20)
            out[g_ + ".elbow"] = p0[g_ + ".elbow"] * (1 - w) + w * 24 * ar
            out[g_ + ".twist"] = p0[g_ + ".twist"] * (1 - w)
        out["head.nod"] = 0.5 * p["head.nod"] + head(tt)
        out["root.pivot"], out["root.squash"] = 1.0, max(-0.05, sq(tt))
        if dirn is not None:                           # the fall direction (yaw), default straight back
            f = (math.sin(math.radians(dirn)) * -1, math.cos(math.radians(dirn)))
        else:
            f = (math.sin(math.radians(yaw0)), -math.cos(math.radians(yaw0)))
        d = dist * _s(u) if off is None else -drag * _s((tt - t) / max(0.1, off))
        out["root.x"], out["root.y"], out["root.yaw"] = x0 + f[0] * d, y0 + f[1] * d, yaw0
        # height: from where the hips were down to the floor (the lowest point rule), with a small second bounce
        low = anim.lowest_point(anim.joint_eulers(out), actor.avatar, anim.bends(out))
        hip = anim.body_nums(actor.avatar)["hip_z"]
        if off is None:
            q = max(0.0, hipz - (hip - low))
            z = q * (1 - min(1.0, u) ** 2)
        else:
            q = min(1.0, max(0.0, (tt - t - off) / 0.13))
            z = h * (1 - q * q)
        if tt > t_land:
            b = (tt - t_land - 0.10) / 0.16
            z = 0.10 * 4 * b * (1 - b) if 0 < b < 1 else 0.0
        out["root.ground"], out["root.z"] = 1.0, z
        p.update(out)
    a.post.append(_fall)
    a.event(t_land, "land", heavy=0.5)
    if scene is not None:
        a._plop = (t_land, dist)
        yw = math.radians(a.value("root.yaw", t))
        fx = a.value("root.x", t) + (math.sin(yw) * dist if off is None else 0.0)
        fy = a.value("root.y", t) - (math.cos(yw) * dist if off is None else 0.0)
        scene.effect(t_land, "dust", pos=(fx, fy, 0.0), n=10, spread=2.4, size=0.85, dur=0.6)
        scene.effect(t_land, "sfx", name="hit_soft_light", gain=0.5)
    return t_land + 0.45


# ------------------------------------------------------------------ small layers

def scoot(a, t, dur, dx, dy, yaw_fn, hop=0.14, start=(0.0, 0.0)):
    """Seated: moves (dx, dy) in the seat's frame with a little lift and a wiggle; the offset stays."""
    @a.layer
    def _scoot(actor, tt):
        u = 1.0 if dur <= 0 else _s((tt - t) / dur)
        if u <= 0:
            return {}
        yw = math.radians(yaw_fn(tt))
        ox, oy = dx * u, dy * u
        out = {"root.x": ox * math.cos(yw) - oy * math.sin(yw), "root.y": ox * math.sin(yw) + oy * math.cos(yw)}
        if 0 < u < 1:
            k = math.sin(math.pi * (tt - t) / dur)
            out["root.z"] = hop * k
            out["torso.roll"] = 8.0 * math.sin(2 * math.pi * (tt - t) / dur)
            out["torso.pitch"] = 9.0 * k
        return out


def curve(a, t, ch):
    fns = {c: _track(ks) for c, ks in anim._expand({c: v for c, v in ch.items() if not c.startswith(("arms", "legs"))}).items()}
    for c, ks in ch.items():
        for pre, pair in (("arms", ("larm", "rarm")), ("legs", ("lleg", "rleg"))):
            if c.startswith(pre + "."):
                for g_ in pair:
                    fns[g_ + c[4:]] = _track(ks)

    @a.layer
    def _curve(actor, tt):
        if tt < t:
            return {}
        return {c: fn(tt - t) for c, fn in fns.items()}


def laugh(a, t0, t1, amp=1.0):
    """Ha-ha-ha: quick soft bounces of the belly and shoulders (5.2 a second), in groups that swell and fade, the
    head a little back. Each friend has an own rhythm."""
    ph = (sum(map(ord, a.name)) % 7) / 7.0
    hz = 4.7 + 0.8 * ph

    @a.layer
    def _laugh(actor, tt):
        w = _s((tt - t0) / 0.18) * (1.0 - _s((tt - t1) / 0.25))
        if w <= 0:
            return {}
        g = 0.62 + 0.38 * math.sin(2 * math.pi * ((tt - t0) / 1.15 + ph))
        b = abs(math.sin(math.pi * hz * (tt - t0) + ph))
        return {"root.squash": amp * w * g * 0.045 * (1 - b), "torso.pitch": amp * w * (-4.0 + 3.2 * g * b),
                "head.nod": amp * w * (-6.0 + 4.5 * g * (1 - b)), "torso.roll": amp * w * 3.0 * math.sin(2 * math.pi * 0.8 * (tt - t0) + 6 * ph),
                "arms.raise": amp * w * 5.0 * g * b, "arms.swing": amp * w * 6.0 * b}


def soft(a, t0, t1, pitch=18.0, nod=10.0):
    """Upper limits with a soft knee on the bow of the body and the nod."""
    def lim(v, m):
        k = 0.7 * m
        return v if v <= k else k + (m - k) * (1.0 - math.exp(-(v - k) / (m - k)))

    def _soft(actor, t, p):
        if t0 <= t <= t1:
            p["torso.pitch"], p["head.nod"] = lim(p["torso.pitch"], pitch), lim(p["head.nod"], nod)
    a.post.insert(0, _soft)
