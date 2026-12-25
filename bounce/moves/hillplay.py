"""HILL PLAY (2026-12-25, film "Stop, Cookie, Stop!", opt-in): friends and things on a real hill.

Beat (or plan) key  "ground": "hill"  = every height of the beat is read from core/hillmap.py on every frame:
  - each friend rides on ground_z(x, y) under the body (one layer on root.z), so walk, run, jump, hop, sit and look
    are the approved moves, untouched; a hop is as high over the slope as it is over the meadow;
  - after the legs are solved on flat ground, every foot is put on the grass that is really under it: same spot in
    the world, same height over the ground, sole along the slope (hips and knees give way). Uphill, downhill, across;
  - effects of the beat ("dust", "impact" ...) and shot points {"x", "y", "z"} count from the grass, too;
  - "follow": "up" shots go down the hill with the runner.
Things on the hill bring their own path (hillmap.wheel_pos for a wheel).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
import anim  # noqa: E402
import hillmap as H  # noqa: E402

LEGS = (("Left Leg", "lleg"), ("Right Leg", "rleg"))
BACK = 0.55            # share of the hill's tilt the RUNNING body takes over (0 = hips straight over the feet)
DROP = 0.06            # the hips ride this much lower than on flat ground, at 17 degrees (0.11 when the friend stands across the hill)


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ground(x, y):
    return H.ground_z(x, y)


def soft_ground(x, y, r=0.8):
    """The ground under the hips: a little averaged, so the 1-stud grid is not felt as a rattle."""
    return (2 * H.ground_z(x, y) + H.ground_z(x + r, y) + H.ground_z(x - r, y) + H.ground_z(x, y + r) + H.ground_z(x, y - r)) / 6.0


def floor(a, t):
    return soft_ground(a.value("root.x", t), a.value("root.y", t))


def stand_on(a):
    """The layer: the friend's own floor is the hill."""
    a.on_hill = True

    @a.layer
    def _hill(actor, t):
        return {"root.z": floor(actor, t)}
    a.floor_fn = lambda t, _a=a: floor(_a, t)


def _solve4(J, r, lam):
    A = [[sum(J[i][n] * J[j][n] for n in range(4)) + (lam if i == j else 0.0) for j in range(4)] +
         [sum(J[i][n] * r[n] for n in range(4))] for i in range(4)]
    for i in range(4):
        pv = max(range(i, 4), key=lambda n: abs(A[n][i]))
        A[i], A[pv] = A[pv], A[i]
        for n in range(4):
            if n != i:
                f = A[n][i] / A[i][i]
                A[n] = [u - f * v for u, v in zip(A[n], A[i])]
    return [A[i][4] / A[i][i] for i in range(4)]


def feet_on(a):
    """The post step: feet from the flat floor onto the slope. Put it after the legs and before the hands."""
    k = a.size
    hip0 = [anim.body_shape(a.avatar)[1][n][0] for n, _l in LEGS]

    def pts(p):
        return anim.foot_points(anim.joint_eulers(p), a.avatar, anim.bends(p))

    def _fit(actor, t, p):
        if p["torso.pitch"] < -12 and p["lleg.swing"] > 60:          # sits on the ground
            return
        fl = floor(a, t)
        g = max(0.0, min(1.0, p["root.ground"]))
        if g:                                                        # "lowest point on the floor" becomes a number
            p["root.z"] -= g * anim.lowest_point(anim.joint_eulers(p), a.avatar, anim.bends(p))
            p["root.ground"] = 0.0
        eul = anim.joint_eulers(p)
        T = anim._euler(eul["Torso"])
        px, py = a._pivot_point(T, p.get("root.pivot", 0.0)) if p.get("root.pivot", 0.0) else (0.0, 0.0)
        c, s = math.cos(math.radians(p["root.yaw"])), math.sin(math.radians(p["root.yaw"]))

        def world(u, v):
            u, v = (px + u) * k, (py + v) * k
            return p["root.x"] + u * c - v * s, p["root.y"] + u * s + v * c
        f0 = pts(p)
        hp = [0.5 * (m + n) for m, n in zip(*(anim._mv(T, q) for q in hip0))]
        wx, wy = world(hp[0], hp[1])
        e = 0.7                                                      # slope along the way the friend faces
        up = (ground(wx - s * e, wy + c * e) - ground(wx + s * e, wy - c * e)) / (2 * e)
        side = (ground(wx + c * e, wy + s * e) - ground(wx - c * e, wy - s * e)) / (2 * e)
        steep = math.hypot(up, side)
        if steep < 0.012:
            return
        dt = 0.04
        v_ = math.hypot(a.value("root.x", t + dt) - a.value("root.x", t - dt),
                        a.value("root.y", t + dt) - a.value("root.y", t - dt)) / (2 * dt)
        back = BACK * _s((v_ - 0.4) / 1.8) * 0.8 * k * up            # > 0 uphill: feet a bit ahead ... downhill behind
        dz = -(DROP * (1.0 - _s((v_ - 2.0) / 3.0)) * min(1.0, abs(up) / 0.3) + 0.11 * min(1.2, abs(side) / 0.3)) * k
        p["root.z"] += dz
        for name, leg in LEGS:
            f = f0[name]
            hh, top = {}, 0.0
            low = min(f["heel"][2], f["toe"][2]) - f0["floor"] + (p["root.z"] - dz - fl) / k
            near = 1.0 - _s((low - 0.05) / 0.17)                     # 1 on the ground .. 0 = a free foot: it does not
            for q in ("heel", "toe"):                                # stretch down for the lower grass before it lands
                X, Y = world(f[q][0], f[q][1])
                X, Y = X - s * back, Y + c * back
                d_ = (ground(X, Y) - fl - dz) / k
                hh[q] = f[q][2] + d_
                top = max(top, d_)
            near += (1.0 - near) * _s(top / 0.12)                    # (higher grass is always cleared)
            goal = (f["toe"][1] + back / k, hh["heel"], hh["toe"], f["toe"][0])

            def meas(q):
                m = pts(q)[name]
                return (m["toe"][1], m["heel"][2], m["toe"][2], m["toe"][0])
            W = (1.0, 0.5, 1.0, 1.0)                                 # out of reach: the heel gives first
            q, ch = p, (leg + ".swing", leg + ".knee", leg + ".foot", leg + ".raise")
            best, ra0, was = None, q[ch[3]], [q[cc] for cc in ch]
            if q[ch[1]] < 14.0 and top > 0.02:                       # a straight leg has no way to go: start with a bent knee
                q[ch[1]] += 24.0
                q[ch[0]] += 12.0
                q[ch[2]] -= 12.0
            for _ in range(18):
                m0 = meas(q)
                r = [w * (goal[i] - m0[i]) for i, w in enumerate(W)]
                e_ = sum(v * v for v in r)
                if best is None or e_ < best[0]:
                    best = (e_, [q[cc] for cc in ch])
                if max(map(abs, r)) < 0.0012:
                    break
                J = []
                for cc in ch:
                    o = q[cc]
                    q[cc] = o + 1.5
                    m2 = meas(q)
                    q[cc] = o
                    J.append([w * (m2[i] - m0[i]) / 1.5 for i, w in enumerate(W)])
                d = _solve4(J, r, 3e-7)
                for i, cc in enumerate(ch):
                    q[cc] += max(-15.0, min(15.0, d[i]))
                m_ = 80.0 - 54.0 * max(_s((low - 0.16) / 0.12), _s((was[1] - 108.0) / 18.0))
                if m_ < 79.9:                                        # a free foot keeps the shape of its run: a little help only
                    for i in range(3):
                        q[ch[i]] = max(was[i] - m_, min(was[i] + m_, q[ch[i]]))
                q[ch[1]] = max(0.0, min(150.0, q[ch[1]]))
                q[ch[3]] = max(ra0 - 32.0, min(ra0 + 32.0, q[ch[3]]))
            for cc, v, v0 in zip(ch, best[1], was):                  # out of reach: the closest it came
                q[cc] = v0 + (v - v0) * near
        a._hill_dz = dz
    _fit.__name__ = "_hill_feet"
    # after the last leg solver, before the hands that hold something
    i = len(a.post)
    for n, fn in enumerate(a.post):
        if getattr(fn, "__name__", "") == "_hands":
            i = n
            break
    a.post.insert(i, _fit)
    a.foot_ground = ground
    a.feet_tilt = lambda t: 0.0                                      # (the bake reads the slope under each foot)


def lift_effects(S, n0=0):
    """Effects thrown at floor height start on the grass."""
    for e in S.effects[n0:]:
        if e.get("pos") is not None and not e.get("_hill"):
            x, y = e["pos"][0], e["pos"][1]
            e["pos"] = (x, y, (e["pos"][2] if len(e["pos"]) > 2 else 0.0) + ground(x, y))
