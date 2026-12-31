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
SIT = dict(mellow=0.26, tori=0.14, nubi=0.29, somi=0.09)      # seat over the ground in the engine's sit (measured on the
SIT_LEG = dict(mellow=10.0, tori=6.0, nubi=9.0, somi=-4.0)  # meshes, tools: reviews/giant_cookie/meas.py); legs up again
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


def _calm(q, ch, meas, goal, was):
    """A leg on the slope by one direct rule (plan key "hill_legs": "calm"): the sole lies along the grass, the knee bends as far as
    the lift asks (at most to 100 degrees) and the thigh goes half of it, so the foot stays under the hip. Nothing is searched, so
    the leg never flips between a straight and a folded knee from one picture to the next; a foot out of reach sinks a hair into
    the grass. -> channel values"""
    def at(v):
        for cc, x in zip(ch, v):
            q[cc] = x
        return meas(q)
    m = at(was)
    long_ = max(0.2, math.hypot(0.5 * (at([was[0], was[1], was[2] + 5.0, was[3]])[2] - at([was[0], was[1], was[2] - 5.0, was[3]])[2]) / math.sin(math.radians(5.0)), 0.0))
    tilt = math.degrees(math.atan2((goal[2] - goal[1]) - (m[2] - m[1]), long_))      # > 0: toes up
    tilt = 26.0 * math.tanh(tilt / 26.0)

    def leg(k):
        return [was[0] + 0.5 * k, was[1] + k, was[2] - 0.5 * k - tilt, was[3]]

    def lift(k):
        n = at(leg(k))
        return 0.5 * (n[1] + n[2])
    want = 0.5 * (goal[1] + goal[2])
    lo, hi = -min(was[1], 30.0), max(0.0, 100.0 - was[1])
    a, b = lo, hi
    for _ in range(14):
        k = 0.5 * (a + b)
        if lift(k) < want:
            a = k
        else:
            b = k
    return leg(0.5 * (a + b))


def feet_on(a, calm=False):
    """The post step: feet from the flat floor onto the slope. Put it after the legs and before the hands."""
    k = a.size
    hip0 = [anim.body_shape(a.avatar)[1][n][0] for n, _l in LEGS]

    def pts(p):
        return anim.foot_points(anim.joint_eulers(p), a.avatar, anim.bends(p))

    def _fit(actor, t, p):
        sit = _s((min(p["lleg.swing"], p["rleg.swing"]) - 45.0) / 40.0) if min(p["lleg.knee"], p["rleg.knee"]) < 40 else 0.0
        if sit > 0:                                                  # sits: the seat itself touches the grass, the heels too
            p["root.z"] -= sit * SIT.get(a.avatar, 0.24) * k
            for _n, leg in LEGS:
                p[leg + ".swing"] += sit * SIT_LEG.get(a.avatar, 10.0)
        if p["torso.pitch"] < -12 and p["lleg.swing"] > 60 or sit > 0.5:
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
        hips, press = getattr(a, "hill_sink", None) or (0.0, 0.0)      # beat key "hill_sink": {who: [hips lower, soles deeper]}: round soles stand IN the grass
        dz = -(DROP * (1.0 - _s((v_ - 2.0) / 3.0)) * min(1.0, abs(up) / 0.3) + (0.04 if calm else 0.11) * min(1.2, abs(side) / 0.3) + hips) * k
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
                hh[q] = f[q][2] + d_ - press
                top = max(top, d_)
            near += (1.0 - near) * _s(top / 0.12)                    # (higher grass is always cleared)
            goal = (f["toe"][1] + back / k, hh["heel"], hh["toe"], f["toe"][0])

            def meas(q):
                m = pts(q)[name]
                return (m["toe"][1], m["heel"][2], m["toe"][2], m["toe"][0])
            W = (1.0, 0.5, 1.0, 1.0)                                 # out of reach: the heel gives first
            q, ch = p, (leg + ".swing", leg + ".knee", leg + ".foot", leg + ".raise")
            best, ra0, was = None, q[ch[3]], [q[cc] for cc in ch]
            if calm:
                for cc, v, v0 in zip(ch, _calm(q, ch, meas, goal, was), was):
                    q[cc] = v0 + (v - v0) * near
                continue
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

    def seat(w):                                                     # (x, y, z, radius) of the shadow under a sitting body
        if min(w["eul"][n][0] for n, _l in LEGS) < 0.9:              # (both legs forward: never in a run)
            return None
        x, y, _z = w["loc"]
        return [round(x, 4), round(y, 4), round(ground(x, y), 4), round(1.02 * k, 3)]
    a.seat_shadow = seat
    a.feet_tilt = lambda t: 0.0                                      # (the bake reads the slope under each foot)
    a.feet_across = True                                             # and the slope across it: who stands sideways on the hill


def lift_effects(S, n0=0):
    """Effects thrown at floor height start on the grass."""
    for e in S.effects[n0:]:
        if e.get("pos") is not None and not e.get("_hill"):
            x, y = e["pos"][0], e["pos"][1]
            e["pos"] = (x, y, (e["pos"][2] if len(e["pos"]) > 2 else 0.0) + ground(x, y))


def soft_hop(a, t, scene, face=None, arms=46.0, height=0.5):
    """A happy hop for small children's films: up 4 frames, down 4, the arms rise in 6 and sink in 8 frames (no arm
    turns more than 25 degrees in a frame). The arms start from and return to where they were."""
    F = 1.0 / 24
    h = height * a.size
    if face:
        a.face(max(0.0, t - F), face)
    r0 = {c: a.ch[c].sample(t) for c in ("larm.raise", "rarm.raise")}
    a.key(t, {"root.z": 0.0})
    a.ch["root.z"].key(t + 4 * F, h, "out")
    a.ch["root.z"].key(t + 5 * F, h * 0.97, "smooth")
    tl = t + 9 * F
    a.ch["root.z"].key(tl, 0.0, "in")
    a.event(t + 4 * F, "takeoff", small=True)
    a.event(tl, "land", heavy=0.5)
    if arms is not None:                              # None: the arms do something else (a pose is keyed on them)
        a.nospring("larm.raise", t, tl + 9 * F)
        a.nospring("rarm.raise", t, tl + 9 * F)
        a.move(t - 1 * F, 6 * F, {c: max(v, arms) for c, v in r0.items()}, ease="smooth")
        a.move(t + 6 * F, 9 * F, r0, ease="smooth")
    a.move(t, 4 * F, {"torso.pitch": -4.0}, ease="smooth")
    a.move(tl - F, 3 * F, {"torso.pitch": 3.0}, ease="smooth")
    a.move(tl + 2 * F, 5 * F, {"torso.pitch": 0.0}, ease="smooth")
    scene.effect(tl, "dust", pos=(a.value("root.x", tl), a.value("root.y", tl), 0.0), spread=1.0, n=7, size=0.36, dur=0.4)
