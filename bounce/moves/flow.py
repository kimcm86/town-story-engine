"""FLOW: smooth, continuous walking and running (kids style, 2026-12-22). Opt-in from plan.json with
"motion": "smooth" (plan or beat) or "smooth": true on a walk / run verb. Old plans keep moves/walk.py.

    chain(a, legs, scene, T0=0.0, start="stand", through=False)   one unbroken trip through all the legs
    ready(a, t, until)                                            crouch at a start line (then start="burst")
    estimate(a, t, legs)                                          rough arrival time (plan_story splits chains)

Why a second walk engine: walk.py is the snappy Roblox walk (per-step sprung arm keys with holds, every walk has
its own speed-up, slow-down and stop pose). Kids episodes need the opposite: one curve from the first step to the
last, also across a cut.

How it works
- One trip = a polyline through every "to" point with rounded corners. Speed is one smooth curve along it: ease in
  from standing (or already at full speed: start="moving"), each leg at its own speed blended over a short
  distance, ease out to a stop (or none: through=True runs on past the last point until the beat ends).
- root.x / root.y / root.yaw are KEYED (48 keys a second), so cameras, effects and other verbs that read
  a.value() see the real path. Everything else is ONE additive layer of continuous curves driven by the stride
  phase: legs, arms, torso lean / bob / roll / twist, head, body height and a little squash.
- Stride phase p: whole numbers = a foot under the body (even = left, odd = right). While a foot is near its whole
  number it is locked to the ground distance (it moves back exactly as fast as the body moves forward: no
  sliding); between two of its turns it swings forward on a smooth curve that leaves and lands at ground speed.
  Short legs (kids, 0.8 stud) cannot cover a fast run on the ground, so the locked part gets shorter and the rest
  is a flight with a bounce, as in a real run.
- The phase of a runner at full speed is a pure function of story time (T0 + t) and the name, so a beat that
  starts with start="moving" continues the stride of the beat before the cut. Trips that start standing or end
  in a stop stretch their strides a little (up to ~20 %) so that they start and end with the feet together and
  still meet that story-time phase where they run through a cut.
- Per friend (from the name): stride phase, cadence +-5 %, bounce, arm reach and arm height differ, so friends
  running together are never in step.
- leap legs (kind="leap"): the body keeps its speed through the air on an arc; push-off squash, split legs and
  arms up in the air, landing squash. Used for the sandbox jump and run -> jump -> run.
"""
import bisect
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402

F = 1 / 30.0
DT = 1 / 240.0
G_AIR = 45.0         # leap gravity (studs/s2): height 2 -> 0.6 s in the air

# ---- jointed friends (kids3d: knees, ankles, elbows; bounce/core/joints.py). Measured standard:
# studio/quality-guide.md "달리기 기준": 3.2-3.8 steps a second, a foot planted at least half of each step,
# small vertical motion with the weight on the contact, elbows bent, steady head.
# speed studs/s; cad = steps a second at that speed (cad_max = the most, a sprint); front / back = how far ahead
# of / behind the hip a planted foot lands / leaves, x the hip height; hip = hip height while moving (x standing);
# bob = half the up-down travel wanted (x hip height; + = lowest with the foot under the body: a run, - = highest
# there: a walk); lift = how high the free foot comes (x hip height); heel / toe = foot pitch (deg) at the landing /
# at the push-off; flat = the part of the contact with the whole sole down; lean, pb (pitch bob), roll, twist,
# arm (shoulder swing each way), arm_fwd, arm_raise, arm_twist, elbow, elbow_var, head (deg); accel / decel s.
GAITS = dict(
    # APPROVED RUN (CEO, 2026-12-23, run_v4, commit 5331b98): rhythm, bounce, lean, planting of the run cycle.
    # Do not change speed, cad, front, back, hip, bob, bob_up, lift, kick, heel, toe, lean, pb, roll, sway, twist,
    # squash, arm or elbow without a new approval. (brake only acts in a stop.)
    run=dict(speed=6.0, cad=3.45, cad_max=4.0, front=0.36, back=0.86, hip=0.95, bob=0.085, bob_up=0.24, lift=0.40, kick=0.22,
             heel=14.0, toe=58.0, flat=0.5, lean=11.0, pb=1.4, roll=3.2, sway=0.07, twist=8.0, squash=0.05, arm=34.0,
             arm_fwd=-6.0, arm_raise=2.0, arm_twist=18.0, elbow=88.0, elbow_var=16.0, head=-2.0, accel=0.36,
             decel=0.50, brake=12.0, head_ride=0.8),
    walk=dict(speed=1.9, cad=2.3, cad_max=3.0, front=0.42, back=0.72, hip=1.0, bob=-0.17, lift=0.2, heel=16.0,
              toe=36.0, flat=0.6, lean=3.0, pb=1.2, roll=4.2, sway=0.16, twist=5.0, arm=20.0, arm_fwd=0.0, arm_raise=0.0,
              arm_twist=6.0, elbow=24.0, elbow_var=12.0, head=-0.5, accel=0.42, decel=0.50, brake=3.0, head_ride=0.15),
    scurry=dict(speed=4.2, cad=3.9, cad_max=4.0, front=0.30, back=0.60, hip=0.93, bob=0.03, lift=0.2, heel=8.0,
                toe=34.0, flat=0.5, lean=6.0, pb=1.0, roll=1.2, twist=3.0, arm=16.0, arm_fwd=-4.0, arm_raise=4.0,
                arm_twist=20.0, elbow=96.0, elbow_var=8.0, head=-1.0, accel=0.26, decel=0.34, brake=4.0),
)
for _g in GAITS.values():
    _g["step"] = 1.0 / _g["cad"]
# ---- rigid avatars (no elbows / knees: Roblox blocks): the first smooth engine, unchanged.
# speed studs/s; step s per step (k/24 s at full speed); lean, pb (pitch bob), roll, twist, arm, arm_fwd,
# arm_raise, head (constant nod) in deg; bounce studs; amax = largest leg angle on the ground; accel / decel s
GAITS_RIGID = dict(
    run=dict(speed=18.0, step=4 / 24.0, lean=13.0, bounce=0.8, pb=3.5, roll=3.5, twist=11.0, arm=80.0,
             arm_fwd=22.0, arm_raise=16.0, knee=24.0, head=-9.0, amax=50.0, accel=0.30, decel=0.34, squash=0.06),
    walk=dict(speed=4.5, step=5 / 24.0, lean=3.0, bounce=0.05, pb=1.2, roll=3.5, twist=6.0, arm=26.0,
              arm_fwd=2.0, arm_raise=5.0, head=-1.0, amax=50.0, accel=0.28, decel=0.32, squash=0.012),
    scurry=dict(speed=11.0, step=3 / 24.0, lean=9.0, bounce=0.16, pb=2.0, roll=2.0, twist=6.0, arm=30.0,
                arm_fwd=20.0, arm_raise=10.0, head=-5.0, amax=45.0, accel=0.2, decel=0.26, squash=0.02),
)
DMIN = 0.44          # a leg never folds shorter than this x its length (knee about 105 deg)
SETTLE = 0.30        # s after a stop: the last foot comes in beside the other, the body settles with an overshoot
CORNER = 1.6         # corner rounding: the path is averaged over +- this many studs
BURST = dict(accel=0.14, lean=16.0, time=0.5)      # start="burst": extra lean that fades over `time`


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _near(yaw, cur):
    while yaw - cur > 180:
        yaw -= 360
    while yaw - cur < -180:
        yaw += 360
    return yaw


CAD_LEG = 0.45       # own body types: steps a second x (leg length against the shared frame) ^ -this, so short legs
                     # step quicker and long legs slower at the same speed (a race shot: all friends at 6 studs/s)


def traits(name, avatar=None):
    """Per-friend variation (stable, from the name). avatar: the friend's body numbers join in (step rate by leg
    length); a friend on the shared body frame gets exactly the name's values."""
    s = zlib.crc32(("flow:" + name).encode())
    r = [((s >> k) & 255) / 255.0 for k in (0, 8, 16, 24)]
    tr = dict(phase=2.0 * r[0], cad=0.97 + 0.06 * r[1], bounce=0.9 + 0.2 * r[2], arm=0.9 + 0.2 * r[3],
              arm_fwd=-8.0 + 16.0 * r[1], lag=0.05 + 0.15 * r[2], knee=0.85 + 0.3 * r[0], raise_=0.0, roll=1.0,
              lean=0.0, tilt=0.0, sink=1.0, lift=0.9 + 0.2 * r[0], elbow=0.0, asym=-0.08 + 0.16 * r[3],
              twist=1.0)
    tr.update(STYLES.get(name, {}))
    B = anim.body_nums(str(avatar)) if avatar is not None else None
    if B and B["own"]:
        tr["cad"] *= B["k_leg"] ** -CAD_LEG
    return tr


# Personalities (on top of the per-name variation), through amplitude and timing, never through faster legs:
# cad = x the gait's steps a second, bounce = x the up-down travel, sink = x how deep the knee gives on a landing,
# lift = x how high the free foot comes, arm = x the shoulder swing, raise_ = elbows out (deg), elbow = + deg bend,
# roll = x the side-to-side rock, lean = + deg, tilt = head tilt (deg).
STYLES = dict(
    nubi=dict(cad=1.03, arm=1.15, lift=1.15, bounce=1.0, lean=2.0, sink=1.0),             # eager: leans in, pumps
    moko=dict(cad=0.96, arm=0.9, lift=0.95, bounce=1.15, sink=1.3, roll=1.7, raise_=8.0),  # bouncy and heavy, rocks
    lolo=dict(cad=1.05, arm=0.75, lift=0.9, bounce=0.72, sink=0.7, raise_=5.0, tilt=4.0, elbow=10.0),  # light, tidy
    mellow=dict(cad=0.95, arm=0.8, lift=0.8, bounce=0.8, sink=1.3, roll=1.4, lean=-1.5),    # slow and heavy
    tali=dict(cad=0.96, arm=0.95, lift=1.1, bounce=0.95, sink=0.9, twist=1.2),             # long legs, long steps
    pipo=dict(cad=1.16, arm=0.85, lift=0.9, bounce=0.8, sink=0.8, elbow=6.0),              # quick little steps
)


def _cadence(G, tr, v):
    """Steps a second at speed v: slower steps when slow, a little quicker when fast, never over the gait's
    cad_max (a sprint gets longer flights instead of faster legs)."""
    r = max(v, 1e-6) / G["speed"]
    return min(G["cad_max"], tr["cad"] * G["cad"] * (r ** 0.5 if r < 1.0 else r ** 0.35))


def _noise(name, k, salt=0):
    """-1..1, fixed for friend `name` and step number k: tiny step-to-step differences."""
    return (zlib.crc32(("n%d:%s:%d" % (salt, name, k)).encode()) & 0xffff) / 32767.5 - 1.0


def _vary(name, pc, salt=0):
    k = math.floor(pc)
    u = _smooth(pc - k)
    return _noise(name, k, salt) * (1 - u) + _noise(name, k + 1, salt) * u


def leg_len(avatar):
    shape = anim.body_shape(avatar)
    if shape:
        _c, parts, th = shape
        if "Left Leg" in parts:
            return max(0.4, parts["Left Leg"][0][2] + th)
    return 2.0


def _rest_low(avatar):
    p = {c: 0.0 for c in anim.ALL}
    return anim.lowest_point(anim.joint_eulers(p), avatar)


def _leg_lows(eul, avatar):
    """Height (root space, 0 when standing) of the middle of the left and the right sole in this pose."""
    shape = anim.body_shape(avatar)
    T = anim._euler(eul["Torso"])
    if shape:
        _c, parts, th = shape
    else:
        parts, th = anim.PARTS, anim.TORSO_H
    out = []
    for name in ("Left Leg", "Right Leg"):
        piv, half, cen = parts[name]
        M = anim._mm(T, anim.joint_matrix(name, eul[name]))
        pw = anim._mv(T, piv)
        out.append(anim._mv(M, (cen[0], 0.0, cen[2] - half[2]))[2] + pw[2] + th)     # the sole's middle
    return out


def abs_phase(name, gait, T, table=None, avatar=None):
    """Stride phase of friend `name` at story time T while running at the gait's full speed."""
    tr = traits(name, avatar)
    G = (table or GAITS)[gait]
    return tr["phase"] + min(G.get("cad_max", 99.0), tr["cad"] / G["step"]) * T


def estimate(a, t, legs):
    """Rough arrival time of a trip that starts standing at t (plan_story uses it to decide whether the next
    walk / run verb continues this trip or is a new one after a pause)."""
    x, y = a.value("root.x", t), a.value("root.y", t)
    tt = t + 0.15
    for lg in legs:
        G = GAITS[lg.get("gait", "run")]
        v = lg.get("speed") or G["speed"] * lg.get("pace", 1.0)
        d = math.hypot(lg["to"][0] - x, lg["to"][1] - y)
        tt += d / max(0.5, v)
        x, y = lg["to"]
    return tt


class _Path:
    def __init__(self, pts):
        self.pts = pts
        self.cum = [0.0]
        for p, q in zip(pts, pts[1:]):
            self.cum.append(self.cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        self.S = self.cum[-1]

    def raw(self, s):
        s = max(0.0, min(self.S, s))
        k = min(len(self.pts) - 2, max(0, bisect.bisect_right(self.cum, s) - 1))
        L = self.cum[k + 1] - self.cum[k]
        u = (s - self.cum[k]) / L if L > 1e-9 else 0.0
        p, q = self.pts[k], self.pts[k + 1]
        return p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u

    def pos(self, s):
        r = min(CORNER, s, self.S - s)
        if r < 1e-3 or len(self.pts) < 3:
            return self.raw(s)
        n = 8
        xs = ys = 0.0
        for i in range(n + 1):
            w = 0.5 if i in (0, n) else 1.0
            px, py = self.raw(s - r + 2 * r * i / n)
            xs, ys = xs + w * px, ys + w * py
        return xs / n, ys / n

    def heading(self, s):
        e = 0.25
        a, b = self.pos(max(0.0, s - e)), self.pos(min(self.S, s + e))
        if abs(b[0] - a[0]) + abs(b[1] - a[1]) < 1e-9:
            a, b = self.raw(max(0.0, s - e)), self.raw(min(self.S, s + e))
        return math.degrees(math.atan2(-(b[0] - a[0]), (b[1] - a[1])))


def _lerp(arr, f):
    i = int(math.floor(f))
    if i < 0:
        return arr[0]
    if i >= len(arr) - 1:
        return arr[-1]
    k = f - i
    return arr[i] * (1 - k) + arr[i + 1] * k


def chain(a, legs, scene=None, T0=0.0, start="stand", through=False, dur=None, bits=True):
    """One unbroken trip. legs: [dict(t=, to=(x, y), gait="run"|"walk"|"scurry", speed= studs/s or pace= x,
    kind="leap" with height= for a leap that lands on `to`)], in time order; legs[0]["t"] is the start.
    start: "stand" (ease in), "burst" (explosive, after ready()), "moving" (already at full speed in mid-stride).
    through: no slow-down, runs on past the last point until the beat ends.
    A later leg's t is met by running the leg before it a little faster or slower (0.6-1.5 x); there is never a
    stop between legs. Returns the time the trip ends (the stop, or the end of the beat)."""
    dur = scene.duration if (dur is None and scene is not None) else (dur or 4.0)
    t0 = max(0.0, legs[0]["t"])
    tr = traits(a.name, a.avatar)
    L = leg_len(a.avatar)
    size = getattr(a, "size", 1.0)                   # plan "heights": bounce and leap height grow with the friend
    x0, y0, yaw0 = a.value("root.x", t0), a.value("root.y", t0), a.value("root.yaw", t0)
    geo = anim.limb_geo(a.avatar)
    jointed = bool(geo and "Left Leg" in geo and "Right Leg" in geo and anim.body_shape(a.avatar))
    TAB = GAITS if jointed else GAITS_RIGID
    legs = [dict(lg) for lg in legs]
    for lg in legs:
        lg.setdefault("gait", "run")
        lg["G"] = TAB[lg["gait"]]
        lg["v"] = float(lg.get("speed") or lg["G"]["speed"] * lg.get("pace", 1.0))
    if legs[0].get("kind") == "leap":                # a leap needs a run-up: the first 40 % of the way
        tx, ty = legs[0]["to"]
        up = dict(legs[0], kind="run", to=(x0 + (tx - x0) * 0.4, y0 + (ty - y0) * 0.4), pace=0.6)
        up["v"] = up["G"]["speed"] * 0.6
        legs[0]["v"] = up["v"]
        legs.insert(0, up)
    if legs[-1].get("kind") == "leap" and not through:   # after the landing: two small steps to a stop
        px, py = (legs[-2]["to"] if len(legs) > 1 else (x0, y0))
        tx, ty = legs[-1]["to"]
        d = math.hypot(tx - px, ty - py) or 1.0
        stick = legs[-1].get("land", "stick") != "steps"       # default: hold the landing (soft squash, happy
        k = (0.45 if stick else max(0.7, 0.1 * legs[-1]["v"])) / d    # bounce-up); "land": "steps" = two small steps
        legs.append(dict(legs[-1], kind="run", to=(tx + (tx - px) * k, ty + (ty - py) * k), _after=True,
                         _stick=stick))
    pts = [(x0, y0)] + [tuple(lg["to"]) for lg in legs]
    if through:
        (px, py), (qx, qy) = pts[-2], pts[-1]
        d = math.hypot(qx - px, qy - py) or 1.0
        ext = (dur - t0 + 1.0) * max(lg["v"] for lg in legs) * 1.6
        pts[-1] = (qx + (qx - px) / d * ext, qy + (qy - py) / d * ext)
    path = _Path(pts)
    if path.S < 0.05:
        return t0
    # leg speeds: meet the next leg's start time where a 0.6-1.5 x speed change can do it
    t_arr = t0 + (0.0 if start == "moving" else legs[0]["G"]["accel"] * 0.5)
    for k, lg in enumerate(legs):
        Lk = path.cum[k + 1] - path.cum[k]
        if lg.get("kind") == "leap":
            v_in = legs[k - 1]["v"]
            air = max(0.38, min(0.8, Lk / max(1.0, v_in)))      # keeps the run-up speed through the air
            if not lg.get("height"):
                lg["height"] = G_AIR * air * air / 8
            lg["air"], lg["v"] = air, Lk / air
            t_arr += air
            continue
        if lg.get("_after"):
            lg["v"] = legs[k - 1]["v"]
            t_arr += Lk / lg["v"]
            continue
        nxt = legs[k + 1] if k + 1 < len(legs) else None
        if nxt is not None and not nxt.get("_after") and not (through and k == len(legs) - 1):
            avail = nxt["t"] - t_arr
            if avail > 0.05:
                lg["v"] = max(0.6 * lg["v"], min(1.5 * lg["v"], Lk / avail))
            else:
                lg["v"] *= 1.5
        t_arr += Lk / lg["v"]
    def leg_at(s):
        return min(len(legs) - 1, max(0, bisect.bisect_right(path.cum, s) - 1))

    def v_target(s):
        k = leg_at(s)
        v = legs[k]["v"]
        if legs[k].get("kind") == "leap":
            return v
        w = 1.2                                         # blend distance into the next / from the previous leg
        if k + 1 < len(legs) and path.cum[k + 1] - s < w:     # (all the way when the next leg is a leap)
            v += (legs[k + 1]["v"] - v) * (1.0 if legs[k + 1].get("kind") == "leap" else 0.5) \
                * _smooth(1 - (path.cum[k + 1] - s) / w)
        if k > 0 and s - path.cum[k] < w:
            v += (legs[k - 1]["v"] - v) * (1.0 if legs[k - 1].get("kind") == "leap" else 0.5) \
                * _smooth(1 - (s - path.cum[k]) / w)
        return v

    # ---- integrate speed, distance and stride phase
    G0, Gn = legs[0]["G"], legs[-1]["G"]
    acc = BURST["accel"] if start == "burst" else G0["accel"]
    ts, ss, vs, ph, gi = [], [], [], [], []
    s, t, p = 0.0, t0, 0.0
    t_stop = dur + 0.6
    leaps = []                                         # [i0, i1, height]
    cur_leap = None
    while t < t_stop and s < path.S - 1e-4:
        k = leg_at(s)
        lg = legs[k]
        v = v_target(s)
        if start != "moving":
            v *= 0.04 + 0.96 * _smooth((t - t0) / acc)
        if not through and lg.get("kind") != "leap":
            vn = legs[-1]["v"]
            dec = vn / Gn["decel"]
            v = min(v, math.sqrt(0.35 ** 2 + 2 * dec * max(0.0, path.S - s)))
        if lg.get("kind") == "leap":
            if cur_leap is None or cur_leap[3] != k:
                cur_leap = [len(ts), len(ts), lg["height"], k]
                leaps.append(cur_leap)
            cur_leap[1] = len(ts)
        ts.append(t)
        ss.append(s)
        vs.append(v)
        ph.append(p)
        gi.append(k)
        G = lg["G"]
        if jointed:
            p += DT * _cadence(G, tr, v)
        else:
            p += DT * tr["cad"] / G["step"] * math.sqrt(max(v, 1e-6) / G["speed"])
        s += v * DT
        t += DT
    ts.append(t)
    ss.append(min(s, path.S))
    vs.append(0.0 if not through else vs[-1])
    ph.append(p)
    gi.append(gi[-1])
    n = len(ts)
    t_end = ts[-1]
    # leaps: the phase glides to the next whole number, so the landing is a footfall
    for lp in leaps:
        i0, i1 = lp[0], min(lp[1] + 1, n - 1)
        tgt = math.ceil(ph[i0] + 0.75)
        old = ph[i1]
        for i in range(i0, i1 + 1):
            ph[i] = ph[i0] + (tgt - ph[i0]) * (i - i0) / max(1, i1 - i0)
        for i in range(i1 + 1, n):
            ph[i] += tgt - old
    # phase ends: start standing = a whole number; stop = a whole number; through = the story-time phase
    i_free = min(n - 1, leaps[-1][1] + 2) if leaps else 0
    if start == "moving":
        p_start = abs_phase(a.name, legs[0]["gait"], T0 + t0, TAB, a.avatar)
    else:
        p_start = float(int(tr["phase"]))              # which foot starts differs per friend
    if i_free == 0:
        base, span = 0.0, ph[-1]
    else:
        base, span = ph[i_free], ph[-1] - ph[i_free]
    if through:
        want = abs_phase(a.name, legs[-1]["gait"], T0 + t_end, TAB, a.avatar) - p_start - base
        m = round((span - want) / 2.0)
        want += 2 * m
    else:
        want = max(1.0, round(p_start + base + span)) - p_start - base
        if want < 0.5:
            want += 1.0
    kappa = want / span if span > 1e-6 else 1.0
    k_lo, k_hi = (0.93, 1.07) if jointed else (0.6, 1.6)   # (knees: the step rate must stay natural)
    if not k_lo <= kappa <= k_hi:                      # too short a trip to steer the phase: leave it
        kappa = 1.0 if through else max(k_lo, min(k_hi, kappa))
    for i in range(i_free, n):
        ph[i] = base + (ph[i] - base) * kappa
    ph = [p_start + v for v in ph]
    n_run = n                                          # samples up to the stop
    if jointed and not through and not (leaps and legs[-1].get("_stick")):
        k_set = int(SETTLE / DT)                       # after the stop: the free foot comes in and plants
        for k in range(1, k_set + 1):
            ts.append(t_end + k * DT)
            ss.append(ss[n_run - 1])
            vs.append(0.0)
            ph.append(ph[n_run - 1] + 0.5 * _smooth(k / k_set))
            gi.append(gi[-1])
        n = len(ts)
    t_fin = ts[-1]
    d_first = 0.0 if start != "moving" else vs[0] * DT / max(1e-9, ph[1] - ph[0])
    d_last = 0.0 if not through else vs[n_run - 2] * DT / max(1e-9, ph[n_run - 1] - ph[n_run - 2])

    def s_of_phase(c):
        if c <= ph[0]:
            return ss[0] + (c - ph[0]) * d_first
        if c >= ph[-1]:
            return ss[-1] + (c - ph[-1]) * d_last
        i = bisect.bisect_right(ph, c) - 1
        dp = ph[i + 1] - ph[i]
        u = (c - ph[i]) / dp if dp > 1e-12 else 0.0
        return ss[i] + (ss[i + 1] - ss[i]) * u

    # ---- keyed root path (cameras and other verbs read these)
    for c in ("root.x", "root.y", "root.yaw"):
        a.hold(t0, [c])
    lin = anim.E.get("linear")
    kx = [k_ for k_ in a.ch["root.x"].keys if k_[0] <= t0 + 1e-9]
    ky = [k_ for k_ in a.ch["root.y"].keys if k_[0] <= t0 + 1e-9]
    kw = [k_ for k_ in a.ch["root.yaw"].keys if k_[0] <= t0 + 1e-9]
    step = int(round(1 / 48.0 / DT))
    yaw_prev = yaw0
    turn_t = 0.0 if start == "moving" else 0.22
    idx = list(range(step, n_run, step))
    if idx[-1] != n_run - 1:
        idx.append(n_run - 1)
    for i in idx:
        px, py = path.pos(ss[i])
        hd = _near(path.heading(ss[i]), yaw_prev)
        if turn_t and ts[i] - t0 < turn_t:
            y0n = yaw0
            hd = y0n + (_near(hd, y0n) - y0n) * _smooth((ts[i] - t0) / turn_t)
        yaw_prev = hd
        kx.append((ts[i], px, lin))
        ky.append((ts[i], py, lin))
        kw.append((ts[i], hd, lin))
    if start == "moving":                              # already facing the way it runs on the first frame
        h0 = _near(path.heading(0.0), yaw0)
        kw = [(k_[0], h0, k_[2]) if k_[0] <= t0 + 1e-9 else k_ for k_ in kw]
        a.ch["root.yaw"].default = h0
    a.ch["root.x"].keys, a.ch["root.y"].keys, a.ch["root.yaw"].keys = kx, ky, kw
    a.spring["root.yaw"] = (7 * F, 1.0)
    burst_t = t0 if start == "burst" else None
    a.event(t0, "flow_start", start=start)

    # footfall events (foley) and dust (jointed friends: at the real contacts, see _jointed_layer)
    c = math.ceil(ph[0] + 1e-6)
    while c <= ph[-1] and not jointed:
        i = bisect.bisect_left(ph, c)
        if 0 < i < n and vs[i] > 0.8 and not any(lp[0] <= i <= lp[1] for lp in leaps):
            a.event(ts[i], "step", gait=legs[gi[i]]["gait"])
            if bits and scene is not None and vs[i] > 9.0 and ts[i] < dur:   # running feet kick up grass bits
                bx, by = path.pos(max(0.0, ss[i] - 0.5))
                scene.effect(ts[i] + 0.03, "dust", pos=(bx, by, 0.0), n=2, spread=0.75, size=0.17, dur=0.3,
                             color="#bfe8a0")
        c += 1
    if scene is not None:
        if start == "burst":
            scene.effect(t0 + 0.06, "dust", pos=(x0, y0, 0.0), n=6, spread=1.5, size=0.45)
        if not jointed and not through and not leaps and Gn is TAB["run"] and vs[max(0, n - int(0.3 / DT))] > 6:
            ex, ey = path.pos(path.S)
            scene.effect(t_end - 0.08, "dust", pos=(ex, ey, 0.0), n=5, spread=1.4, size=0.4)
    for lp in leaps:                                   # landing on something higher (sand in a sandbox)
        rise = legs[lp[3]].get("land_z")
        if rise:
            ta_, tb_ = ts[lp[0]], ts[min(n - 1, lp[1] + 1)]
            a.hold(ta_, ["root.z"])
            a.ch["root.z"].key(tb_, a.value("root.z", ta_) + rise, "smooth")
            a.nospring("root.z", ta_ - 0.02, tb_ + 0.1)
    for lp in leaps:
        a.event(ts[lp[0]], "takeoff")
        a.event(ts[min(n - 1, lp[1] + 1)], "land", heavy=1.0)
    a._flow_leaps = getattr(a, "_flow_leaps", []) + [
        dict(t0=ts[lp[0]], t1=ts[min(n - 1, lp[1] + 1)], pos=path.pos(ss[min(n - 1, lp[1] + 1)])) for lp in leaps]
    lead_t = 0.10                                      # the pose starts changing this long before take-off
    stick_t = None                                     # landing time of a leap that ends the trip and is held
    if leaps and not through and legs[-1].get("_stick"):
        stick_t = ts[min(n - 1, leaps[-1][1] + 1)]

    win_cache = {}

    def window(cn, lim):
        """How far (in phase) foot turn cn stays on the ground before / after its whole number: until the foot
        would be `lim` studs behind / ahead of the hip, at most 0.62 (so a slow walk overlaps both feet)."""
        key = (cn, round(lim, 3))
        if key not in win_cache:
            sc = s_of_phase(cn)
            res = []
            for sgn in (-1.0, 1.0):
                if abs(s_of_phase(cn + sgn * 0.62) - sc) <= lim:
                    res.append(0.62)
                    continue
                lo, hi = 0.0, 0.62
                for _ in range(18):
                    mid = (lo + hi) / 2
                    if abs(s_of_phase(cn + sgn * mid) - sc) < lim:
                        lo = mid
                    else:
                        hi = mid
                res.append(max(0.04, lo))
            win_cache[key] = (res[0], res[1], sc)
        return win_cache[key]

    def slope(pp):
        return (s_of_phase(pp + 0.04) - s_of_phase(pp - 0.04)) / 0.08

    def foot(pc, parity):
        """Offset of the foot ahead of the hip (studs): locked to the ground near this foot's whole numbers,
        a smooth swing (leaving and landing at ground speed) between them."""
        lim = L * math.sin(math.radians(amax))
        j = int(round((pc - parity) / 2.0)) * 2 + parity      # this foot's own nearest turn
        wb, wf, sc = window(j, lim)
        if -wb <= pc - j <= wf:
            return sc - s_of_phase(pc), 1.0, 0.0
        c0, c1 = (j, j + 2) if pc > j else (j - 2, j)
        _b0, wf0, s0 = window(c0, lim)
        wb1, _f1, s1 = window(c1, lim)
        pa, pb_ = c0 + wf0, c1 - wb1
        oa = s0 - s_of_phase(pa)
        ob = s1 - s_of_phase(pb_)
        u = (pc - pa) / max(1e-6, pb_ - pa)
        m0, m1 = -slope(pa) * (pb_ - pa), -slope(pb_) * (pb_ - pa)    # leaves and lands at ground speed
        m0, m1 = max(m0, -0.6 * L), max(m1, -0.6 * L)
        u2, u3 = u * u, u * u * u
        off = (2 * u3 - 3 * u2 + 1) * oa + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * ob + (u3 - u2) * m1
        return off, 0.0, u

    amax = 50.0
    if jointed:
        C = dict(a=a, tr=tr, geo=geo, legs=legs, ts=ts, ss=ss, vs=vs, ph=ph, gi=gi, n=n, n_run=n_run, t0=t0,
                 t_end=t_end, t_fin=t_fin, through=through, start=start, leaps=leaps, s_of_phase=s_of_phase,
                 burst_t=burst_t, lead_t=lead_t, stick_t=stick_t, size=size, scene=scene, dur=dur, bits=bits,
                 path=path)
        a.layer(_jointed_layer(C))
        if stick_t:
            _stick_landing(a, stick_t, size)
            return max(t_end, stick_t + STICK["end"])
        return t_end

    def _flow(actor, tt):
        nonlocal amax
        if tt < t0 - 1e-9 or (tt > t_end + 1e-9 and not through):
            return {}
        f = (tt - t0) / DT
        v = _lerp(vs, f)
        pc = _lerp(ph, f)
        i = max(0, min(n - 1, int(f)))
        G = legs[gi[i]]["G"]
        if legs[gi[i]].get("kind") == "leap" and gi[i] > 0:
            G = legs[gi[i] - 1]["G"]
        amax = G["amax"]
        vn = legs[gi[i]]["v"] if legs[gi[i]].get("kind") != "leap" else G["speed"]
        W = _smooth(v / (0.55 * max(1.0, min(vn, G["speed"]))))
        if not through:
            W *= _smooth((t_end - tt) / 0.12)
        run_k = _smooth((v - 6.0) / 8.0)               # 0 = walk-like, 1 = a real run (bounce, big arms)
        out = {}
        # ---- torso
        pb = G["pb"] * W * math.cos(2 * math.pi * (pc - 0.08))
        lean = (G["lean"] + tr["lean"] * run_k) * W * min(1.3, v / max(1.0, G["speed"]))
        if legs[gi[i]].get("lean"):                    # "lean": deg on the verb: pulling or pushing something
            lean += legs[gi[i]]["lean"] * W
        if burst_t is not None and tt - burst_t < BURST["time"]:
            lean += BURST["lean"] * W * (1 - _smooth((tt - burst_t) / BURST["time"]))
        pitch = lean + pb
        roll = -G["roll"] * tr["roll"] * W * math.cos(math.pi * pc)
        tw = -G["twist"] * W * math.sin(math.pi * pc)
        # ---- leap weight
        q = 0.0
        hz = 0.0
        sq = G["squash"] * W * math.cos(2 * math.pi * pc) * run_k
        for lp in leaps:
            ta, tb = ts[lp[0]], ts[min(n - 1, lp[1] + 1)]
            if ta - 0.2 <= tt <= tb + 0.4:
                if tt < ta:
                    u = (tt - (ta - 0.2)) / 0.2
                    sq += 0.13 * math.sin(math.pi * u) ** 2 * (1 - 0.5 * u)   # push-off squash
                    q = max(q, _smooth((tt - (ta - lead_t)) / lead_t) * 0.5)
                elif tt <= tb:
                    u = (tt - ta) / (tb - ta)
                    hz = lp[2] * 4 * u * (1 - u)
                    q = max(q, min(1.0, 0.5 + u / 0.15 * 0.5) * (1.0 - _smooth((u - 0.82) / 0.18)))
                    sq += -0.07 * math.sin(math.pi * min(1.0, u / 0.5)) * (1 - u)   # stretch on the way up
                elif not stick_t or abs(tb - stick_t) > 1e-6:
                    u = (tt - tb) / 0.4
                    sq += 0.17 * math.exp(-5.0 * u) * math.cos(7.0 * u) * (1 - u)   # landing squash + rebound
        pitch = pitch * (1 - q) + q * 4.0
        raw_pitch = actor._raw("torso.pitch", tt)
        tot_pitch = raw_pitch + pitch
        out["torso.pitch"] = pitch
        out["torso.roll"] = roll * (1 - q)
        out["torso.twist"] = tw * (1 - q)
        # ---- legs
        ang = []
        for parity in (0, 1):
            off, _c, us = foot(pc, parity)
            aa = math.degrees(math.asin(max(-0.985, min(0.985, off / L))))
            if abs(aa) > 58:
                aa = math.copysign(58 + 10 * math.tanh((abs(aa) - 58) / 10), aa)
            if us > 0:                                 # knee lift: the free leg comes through high and early
                aa += G.get("knee", 0.0) * tr["knee"] * run_k * math.sin(math.pi * us) ** 2
            ang.append(aa)
        Wl = min(1.0, W * 2.5)
        al, ar = ang[0] * Wl, ang[1] * Wl
        lead_l = math.sin(math.pi * pc) < 0            # the leg that is in front leads the leap
        al = al * (1 - q) + q * (58.0 if lead_l else -46.0)
        ar = ar * (1 - q) + q * (-46.0 if lead_l else 58.0)
        out["lleg.swing"] = al + tot_pitch
        out["rleg.swing"] = ar + tot_pitch
        out["lleg.twist"] = out["torso.twist"]
        out["rleg.twist"] = -out["torso.twist"]
        # ---- height: the foot under the body rests on the ground (weights swap smoothly from foot to foot,
        # so no kink), the run bounce and the leap arc go on top
        wl = 0.5 + 0.5 * math.cos(math.pi * pc)
        h = G["bounce"] * tr["bounce"] * W * (0.5 - 0.5 * math.cos(2 * math.pi * pc)) * (1 - q) \
            * min(1.2, v / max(1.0, G["speed"]))
        h += hz
        if size != 1.0:
            h *= size
        # ---- arms (an arm that another move holds up keeps out of the swing)
        ph_a = pc - tr["lag"]
        A = G["arm"] * tr["arm"] * W * min(1.15, 0.5 + 0.5 * v / max(1.0, G["speed"]))
        fwd = (G["arm_fwd"] + tr["arm_fwd"] * run_k) * W
        for g_, sgn in (("larm", 1.0), ("rarm", -1.0)):
            busy = abs(actor._raw(g_ + ".swing", tt)) + abs(actor._raw(g_ + ".raise", tt))
            ka = 1.0 - _smooth((busy - 15.0) / 35.0)
            hold_ = getattr(actor, "_arm_hold", None)  # a hand on a rope ("grab"): no swing at all in that arm
            if hold_ and g_ in hold_ and hold_[g_][0] <= tt <= hold_[g_][1]:
                ka *= 1.0 - _smooth((tt - hold_[g_][0]) / 0.2)
            sw = fwd + sgn * A * math.sin(math.pi * ph_a)
            ra = (G["arm_raise"] + tr["raise_"] * run_k) * W \
                + 4.0 * W * run_k * (0.5 + 0.5 * math.cos(2 * math.pi * ph_a))
            sw = sw * (1 - q) + q * (150.0 if (g_ == "larm") == lead_l else 120.0)
            ra = ra * (1 - q) + q * 24.0
            out[g_ + ".swing"] = sw * ka
            out[g_ + ".raise"] = ra * ka
        # ---- head: stays level and looks where it goes, bobs a little late
        out["head.nod"] = (G["head"] * W * min(1.2, v / max(1.0, G["speed"])) - 0.7 * pb
                           + 2.0 * W * math.cos(2 * math.pi * (pc - 0.3))) * (1 - q) - 10.0 * q
        out["head.turn"] = -0.8 * out["torso.twist"]
        out["head.tilt"] = -0.5 * out["torso.roll"] + tr["tilt"] * W * run_k
        # ---- body height: replace the "lowest point on the floor" rule while moving
        p = {c: actor._raw(c, tt) for c in anim.ALL}
        for c_, v_ in out.items():
            p[c_] = p.get(c_, 0.0) + v_
        g = max(0.0, min(1.0, p["root.ground"]))
        eul = anim.joint_eulers(p)
        low = anim.lowest_point(eul, actor.avatar)
        lo_l, lo_r = _leg_lows(eul, actor.avatar)
        Wz = max(W, min(1.0, q * 2), 1.0 if hz > 0 else 0.0)
        out["root.z"] = Wz * (h - (wl * lo_l + (1 - wl) * lo_r) + g * low)
        if abs(sq) > 1e-4:
            out["root.squash"] = sq
        return out

    a.layer(_flow)
    if stick_t:
        _stick_landing(a, stick_t, size)
        return max(t_end, stick_t + STICK["end"])
    return t_end


# ====================================================================== jointed friends: planted feet, weight

def _rot2(y, z, ang):
    """Turn (y, z) by ang (rad) the way a hanging limb swings forward."""
    c, s_ = math.cos(ang), math.sin(ang)
    return y * c - z * s_, y * s_ + z * c


def _softmin(x, y, k=0.03):
    h = max(0.0, min(1.0, 0.5 + 0.5 * (y - x) / k))
    return y + (x - y) * h - k * h * (1 - h)


def _xzy(M):
    """Rotation matrix -> (a, b, c) with M = Ry(b) Rz(c) Rx(a): the limb joints' own order (anim.JOINT_ORDER)."""
    c = math.asin(max(-1.0, min(1.0, M[1][0])))
    return math.atan2(-M[1][2], M[1][1]), math.atan2(-M[2][0], M[0][0]), c


FRONT_LEG = 0.8 / 0.512   # own body types: a foot lands at most gait front x this x the leg (hip to ankle) ahead of the
                          # hip: the shared frame's own proportion (hip height 0.8, leg 0.512)
TALL_BOB = 0.3        # own body types with hips above the shared 0.8: this share of the extra hip height bobs
SWAY_MAX = 0.16       # own body types: the hips sway at most this x the hip height to each side
STOP_BACK = 6.0       # degrees the torso leans back on the bracing step of a stop


def _jointed_layer(C):
    """The walk / run of a friend with knees and ankles. Classic key poses, driven by the stride phase:
    CONTACT (the foot lands a little ahead of the hip, heel first), DOWN (whole sole on the ground, the knee
    gives, the body sinks: weight), PASSING (the other leg comes through with the heel folded back), UP / PUSH-OFF
    (the heel lifts, the toes stay planted and push, the body rises). A planted foot is nailed to its ground spot:
    the ankle is placed from that spot (rolling over the heel, the flat sole, then the toes) and the hip, knee
    and ankle angles are solved from it, so it cannot slide; the body height is what the planted leg allows."""
    a, tr, geo, legs = C["a"], C["tr"], C["geo"], C["legs"]
    ts, ss, vs, ph, gi, n = C["ts"], C["ss"], C["vs"], C["ph"], C["gi"], C["n"]
    t0, t_end, t_fin, through, start = C["t0"], C["t_end"], C["t_fin"], C["through"], C["start"]
    leaps, s_of_phase, burst_t, stick_t = C["leaps"], C["s_of_phase"], C["burst_t"], C["stick_t"]
    n_run, size, scene = C["n_run"], C["size"], C["scene"]
    _corners, parts, th = anim.body_shape(a.avatar)
    seg = {0: geo["Left Leg"], 1: geo["Right Leg"]}
    leg_name = {0: "Left Leg", 1: "Right Leg"}
    grp = {0: "lleg", 1: "rleg"}
    sL = seg[0]
    U = sL["piv"][2]                                   # hip height (root space)
    floor = U + sL["tip"][2]                           # the sole in root space when standing
    m_, e_ = sL["mid"], sL["end"]
    l1, l2 = math.hypot(m_[1], m_[2]), math.hypot(e_[1] - m_[1], e_[2] - m_[2])
    a1, a2 = math.atan2(m_[1], -m_[2]), math.atan2(e_[1] - m_[1], m_[2] - e_[2])
    Lrest = math.hypot(e_[1], e_[2])                   # hip -> ankle with a straight leg
    h_a = e_[2] - sL["tip"][2]                         # ankle above the sole
    bh, bt = e_[1] - sL["heel"][1], sL["toe"][1] - e_[1]
    Hs = U - floor                                     # hip above the ground, standing
    # own body types (2026-12-23): the stride (front / back reach) stays in hip heights, but everything that goes
    # up and down (bob, hip drop, foot lift, heel kick, start and stop crouch) is measured in LEG lengths, and the
    # hips sway by their own width. On the shared frame Uv = Us = U and kv = 1.0: the approved run is untouched.
    B_ = anim.body_nums(a.avatar)
    if B_ and B_["own"]:
        Uv = Lrest / 0.64                              # (shared frame: leg 0.512 = 0.64 x hip height 0.8)
        Us = U * (B_["hip_x"] / B_["hip_z"]) / (0.42 / 0.8)
    else:
        Uv = Us = U
    kv = Uv / U
    Ug = max(U, Uv)                                    # stride unit: long legs under a short body reach further
    Ub = min(U, Uv)                                    # bob unit: ... but do not bounce higher for it
    if B_ and B_["own"]:                               # high hips (tali 1.2): only TALL_BOB of the extra height goes
        U0 = 0.8 * getattr(a, "size", 1.0)             # into the bob, or a long-legged friend heaves up and down
        if Ub > U0:
            Ub = U0 + TALL_BOB * (Ub - U0)
    own = bool(B_ and B_["own"])
    clear = own                                        # (the free-foot rules below: own body types only, so the
                                                       # approved motion of friends on the shared frame is identical)
    k_toe = min(1.0, Uv / (bt / 0.45)) if own else 1.0     # a long foot on a short leg points less in the swing
    pivs = {k: parts[leg_name[k]][0] for k in (0, 1)}  # hips relative to the torso middle
    ph0, ph1 = ph[0], ph[-1]
    moving = start == "moving"

    def kin(f):
        i = max(0, min(n - 1, int(f)))
        lg = legs[gi[i]]
        G = lg["G"]
        if lg.get("kind") == "leap" and gi[i] > 0:
            G = legs[gi[i] - 1]["G"]
        v = _lerp(vs, f)
        vn = lg["v"] if lg.get("kind") != "leap" else G["speed"]
        W = _smooth(v / (0.55 * max(0.5, min(vn, G["speed"]))))
        return i, lg, G, v, vn, W

    def brake(i):
        """0..1: how hard the friend is slowing down around sample i (leans back, lands the feet further ahead)."""
        if through or i >= n_run:
            return 0.0
        k = int(0.1 / DT)
        i0, i1 = max(0, i - k), min(n_run - 1, i)
        if i1 <= i0:
            return 0.0
        acc = (vs[i1] - vs[i0]) / ((i1 - i0) * DT)
        lg = legs[gi[i]]
        return max(0.0, min(1.0, -acc / (max(1.0, lg["v"]) / lg["G"]["decel"])))

    B_END = brake(n_run - 1)

    def lean_at(f, tt):
        """The steady forward lean (deg): into the speed, a little ahead of it at a start, back while braking."""
        i, lg, G, v, vn, W = kin(f)
        run_k = _smooth((v - 3.0) / 3.0)
        lean = (G["lean"] + tr["lean"] * run_k) * W * min(1.3, v / max(1.0, G["speed"]))
        if lg.get("lean"):
            lean += lg["lean"] * W
        if not moving:                                 # weight shift: the body tips forward before the speed comes
            u = (tt - t0) / max(0.05, legs[0]["G"]["accel"])
            lean += (0.6 * legs[0]["G"]["lean"] + 2.0) * math.sin(math.pi * max(0.0, min(1.0, u))) ** 2 * (1 - 0.5 * u if u < 1 else 0)
        if burst_t is not None and tt - burst_t < BURST["time"]:
            lean += BURST["lean"] * W * (1 - _smooth((tt - burst_t) / BURST["time"]))
        if not through:                                # the stop: the body leans BACK against the bracing foot
            ub = tt - t_brace[0]                       # for 3-4 frames (vice-president, 2026-12-23)
            lean -= STOP_BACK * max(0.5, B_END) * _smooth((ub - 0.04) / 0.09) * (1 - _smooth((ub - 0.16) / 0.25))
        if tt <= t_end:
            lean -= G["brake"] * brake(i)
        elif not through:                              # the stop: the lean swings forward past upright and settles
            u = tt - t_end
            lean -= G["brake"] * B_END * math.exp(-6.0 * u) * math.cos(2 * math.pi * u / 0.44)
        return lean

    def hip_y(pitch_deg, k):
        T = anim._euler((math.radians(-pitch_deg), 0.0, 0.0))
        return anim._mv(T, pivs[k])[1]

    def f_of_phase(c):
        if c <= ph0:
            return 0.0
        if c >= ph1:
            return float(n - 1)
        i = bisect.bisect_right(ph, c) - 1
        dp = ph[i + 1] - ph[i]
        return i + ((c - ph[i]) / dp if dp > 1e-12 else 0.0)

    def reach(cn, sgn, lim, cap):
        sc = s_of_phase(cn)
        if abs(s_of_phase(cn + sgn * cap) - sc) <= lim:
            return cap
        lo, hi = 0.0, cap
        for _ in range(18):
            mid = (lo + hi) / 2
            if abs(s_of_phase(cn + sgn * mid) - sc) < lim:
                lo = mid
            else:
                hi = mid
        return max(0.03, lo)

    path = C["path"]

    def wpos(sv):
        """World point and heading (deg) of the path at distance sv, also before its start / past its end."""
        sc_ = max(0.0, min(path.S, sv))
        x, y = path.pos(sc_)
        hd = path.heading(sc_)
        if sv != sc_:
            x, y = x - math.sin(math.radians(hd)) * (sv - sc_), y + math.cos(math.radians(hd)) * (sv - sc_)
        return x, y, hd

    turns = {}
    caps = {}

    def back_cap(G):
        """Own body types: how far behind the hip the ankle's ground spot can be at the push-off (the heel is up
        by the gait's toe angle, the leg nearly straight)."""
        if id(G) not in caps:
            f_ = math.radians(G["toe"])
            az_ = bt * math.sin(f_) + h_a * math.cos(f_)            # the ankle above the ground on the toes
            dz_ = max(0.0, Hs * (1 - (1 - G["hip"]) * kv) - az_)
            caps[id(G)] = 0.92 * (math.sqrt(max(0.0, Lrest * Lrest - dz_ * dz_)) + bt + h_a * math.sin(f_) - bt * math.cos(f_))
        return caps[id(G)]

    def turn(cn):
        """One contact of one foot (cn = the stride phase with this foot under the hip)."""
        if cn not in turns:
            f = f_of_phase(cn)
            i, lg, G, v, vn, W = kin(f)
            be = brake(i)
            vary = 1.0 + 0.06 * _noise(a.name, cn, 3)
            lf = G["front"] * U * (1 + 0.4 * be) * vary
            lb = G["back"] * U * (1 - 0.3 * be)
            if own:                                    # a short leg cannot land as far ahead of the hip as the
                lf0 = min(G["front"] * Ug, FRONT_LEG * G["front"] * Lrest)    # shared legs do (the hips would
                lf = lf0 * (1 + 0.4 * be) * vary                             # fall onto the ankle): the same
                lb = min((G["front"] + G["back"]) * Ug - lf0, back_cap(G)) * (1 - 0.3 * be)   # contact, more of it
                                                       # behind, as far as the leg reaches over the planted toes
            wb, wf = reach(cn, -1.0, lf, 0.5), reach(cn, 1.0, lb, 0.62)
            pa, pb = cn - wb, cn + wf
            sc = s_of_phase(cn)
            k = int(cn) % 2
            A = sc + e_[1]                             # (the hips ride on the path: see _legs)
            pa_c, pb_c = (pa if moving else max(pa, ph0 - 1e-9)), (pb if through else min(pb, ph1 + 1e-9))
            travel = s_of_phase(pb_c) - s_of_phase(pa_c) if pb_c > pa_c else 0.0
            amp = max(0.0, min(1.0, travel / (0.55 * (G["front"] + G["back"]) * U)))
            wx, wy, hd = wpos(sc)
            hr = math.radians(hd)
            Pw = (wx - math.sin(hr) * e_[1] + math.cos(hr) * pivs[k][0],
                  wy + math.cos(hr) * e_[1] + math.sin(hr) * pivs[k][0])        # the ankle's spot in the world
            turns[cn] = dict(cn=cn, pa=pa, pb=pb, A=A, G=G, amp=amp, k=k, sc=sc, lf=lf, lb=lb, Pw=Pw)
        return turns[cn]

    def planted(tj, pc, us):
        """Ankle (y ahead of the root, z above the ground) and foot pitch (deg, + = toes down) of a planted
        foot: rolls over the heel, lies flat, then lifts the heel over the planted toes."""
        G = tj["G"]
        sp = s_of_phase(pc)
        X = tj["A"] - sp
        us = max(0.0, min(1.0, (sp - tj["sc"] + tj["lf"]) / (tj["lf"] + tj["lb"])))   # by where the hip is
        uh, ut = 0.16, G["flat"]
        if own:                                        # the heel lifts when the ankle is as far behind the hip, in
            fb_ = (G["flat"] * (G["front"] + G["back"]) - G["front"]) * FRONT_LEG      # leg lengths, as on the
            ut = max(uh + 0.06, min(ut, (tj["lf"] + fb_ * Lrest) / (tj["lf"] + tj["lb"])))   # shared frame
        if us < uh:
            phi = -G["heel"] * tj["amp"] * (1 - _smooth(us / uh))
            dy, dz = _rot2(-bh, -h_a, math.radians(-phi))
            return X - bh - dy, -dz, phi
        if us > ut:
            phi = G["toe"] * tj["amp"] * _smooth((us - ut) / (1 - ut))
            dy, dz = _rot2(bt, -h_a, math.radians(-phi))
            return X + bt - dy, -dz, phi
        return X, h_a, 0.0

    def foot(pc, k):
        """-> (ankle y, ankle z, foot pitch, planted 0/1, progress 0..1) of foot k (0 left, 1 right)."""
        j = int(round((pc - k) / 2.0)) * 2 + k
        tj = turn(j)
        pa = tj["pa"] if (moving or j > ph0 + 0.5) else -1e9
        pb = tj["pb"] if (through or j < ph1 - 0.6) else 1e9
        if pa <= pc <= pb:
            us = (pc - tj["pa"]) / (tj["pb"] - tj["pa"])
            y, z, phi = planted(tj, pc, max(0.0, min(1.0, us)))
            return y, z, phi, 1.0, max(0.0, min(1.0, us)), ((tj, 1.0),)
        j0, j1 = (j, j + 2) if pc > j else (j - 2, j)
        t0_, t1_ = turn(j0), turn(j1)
        qa, qb = t0_["pb"], t1_["pa"]
        if not moving:
            qa = max(qa, ph0)
        if not through:
            qb = min(qb, ph1)
        if qb - qa < 1e-6:
            y, z, phi = planted(t1_, pc, 0.0)
            return y, z, phi, 1.0, 0.0, ((t1_, 1.0),)
        u = max(0.0, min(1.0, (pc - qa) / (qb - qa)))
        us0 = max(0.0, min(1.0, (qa - t0_["pa"]) / (t0_["pb"] - t0_["pa"])))
        us1 = max(0.0, min(1.0, (qb - t1_["pa"]) / (t1_["pb"] - t1_["pa"])))
        y0, z0, p0 = planted(t0_, qa, us0)
        y1, z1, p1 = planted(t1_, qb, us1)
        e = 0.02
        ya, _z, _p = planted(t0_, qa - e, max(0.0, us0 - e / (t0_["pb"] - t0_["pa"])))
        yb, _z, _p = planted(t1_, qb + e, min(1.0, us1 + e / (t1_["pb"] - t1_["pa"])))
        m0, m1 = (y0 - ya) / e * (qb - qa), (yb - y1) / e * (qb - qa)
        m0, m1 = max(m0, -1.2 * U), max(m1, -1.2 * U)
        u2, u3 = u * u, u * u * u
        y = (2 * u3 - 3 * u2 + 1) * y0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * y1 + (u3 - u2) * m1
        G = t1_["G"]
        ground = abs(t1_["A"] - t0_["A"])
        kl = max(0.0, min(1.0, ground / (1.2 * U)))
        lift = G["lift"] * Uv * tr["lift"] * (0.35 + 0.65 * kl) * min(1.0, ground / (0.15 * U)) \
            * (1.0 + 0.10 * _noise(a.name, j1, 1))
        kick = G.get("kick", 0.0) * Uv * tr["lift"] * kl * math.sin(math.pi * min(1.0, u / 0.62)) ** 2    # heel folds up behind
        z = z0 + (z1 - z0) * _smooth(u) + lift * math.sin(math.pi * u ** 0.8) ** 2 + kick * (1 - u)
        phi = p0 * (1 - _smooth(u / 0.5)) + (10.0 + 90.0 * G.get("kick", 0.0)) * k_toe * kl * math.sin(math.pi * min(1.0, u / 0.7)) ** 2 \
            + p1 * _smooth((u - 0.55) / 0.45)
        if clear:                                      # the free foot clears the ground with heel and toes
            lowest = z + min(_rot2(-bh, -h_a, math.radians(-phi))[1], _rot2(bt, -h_a, math.radians(-phi))[1])
            z += max(0.0, 0.07 * Uv * min(1.0, 8.0 * u * (1 - u)) - lowest)
        return y, z, phi, 0.0, u, ((t0_, 1.0 - _smooth(u)), (t1_, _smooth(u)))

    # ---- step sounds exactly on the contacts, a small puff on a push-off only now and then
    t_brace = [t_end]                    # the last contact before a stop: the foot that braces
    c = math.ceil(ph0 - 0.6)
    k_step = 0
    while c <= ph1 + 0.6:
        tj = turn(c)
        if ph0 + 1e-6 < tj["pa"] < ph1 - 1e-6:
            f = f_of_phase(tj["pa"])
            i = int(f)
            if not any(lp[0] <= i <= lp[1] for lp in leaps) and (vs[i] > 0.25 or i >= n_run):
                gait = legs[gi[i]]["gait"]
                a.event(ts[i], "step", gait=gait, foot="lr"[int(c) % 2])
                k_step += 1
                t_brace[0] = ts[i]
        c += 1
    if scene is not None and start == "burst":
        x0_, y0_ = C["path"].pos(0.0)
        scene.effect(t0 + 0.06, "dust", pos=(x0_, y0_, 0.0), n=4, spread=1.2, size=0.3)

    cache = {}

    def _flow(actor, tt):
        if tt < t0 - 1e-9 or (tt > t_fin + 0.9 and not through):
            return {}
        key = round(tt, 6)
        if key in cache:
            return cache[key][0]
        f = (min(tt, t_fin) - t0) / DT
        i, lg, G, v, vn, W = kin(f)
        pc = _lerp(ph, f)
        run_k = _smooth((v - 3.0) / 3.0)               # 0 = walking pace, 1 = a real run
        raw = {c_: actor._raw(c_, tt) for c_ in anim.ALL}
        out = {}
        # ---- leap: 0..1 while in the air (split legs, arms up); squash before and after
        q, hz, sq = 0.0, 0.0, 0.0
        for lp in leaps:
            ta, tb = ts[lp[0]], ts[min(n - 1, lp[1] + 1)]
            if ta - 0.2 <= tt <= tb + 0.4:
                if tt < ta:
                    u = (tt - (ta - 0.2)) / 0.2
                    sq += 0.10 * math.sin(math.pi * u) ** 2 * (1 - 0.5 * u)
                elif tt <= tb:
                    u = (tt - ta) / (tb - ta)
                    hz = lp[2] * 4 * u * (1 - u)
                    q = max(q, _smooth(u / 0.16) * (1.0 - _smooth((u - 0.80) / 0.20)))
                    sq += -0.07 * math.sin(math.pi * min(1.0, u / 0.5)) * (1 - u)
                elif not stick_t or abs(tb - stick_t) > 1e-6:
                    u = (tt - tb) / 0.4
                    sq += 0.12 * math.exp(-5.0 * u) * math.cos(7.0 * u) * (1 - u)
        cq = math.cos(2 * math.pi * (pc - 0.10))       # weight: squash right after the landing, stretch in the air
        sq += G.get("squash", 0.0) * W * run_k * tr["sink"] * (cq if cq > 0 else 0.55 * cq) * (1 - q)
        # ---- torso: lean into the speed, a small nod into each landing, rock toward the planted foot
        lean = lean_at(f, tt)
        var_b = 1.0 + 0.10 * _vary(a.name, pc, 2)
        pb = G["pb"] * W * math.cos(2 * math.pi * (pc - 0.10)) * var_b
        pitch = (lean + pb) * (1 - q) + q * 4.0
        roll = -G["roll"] * tr["roll"] * W * math.cos(math.pi * pc) * (1 - q)
        tw = -G["twist"] * tr["twist"] * W * math.sin(math.pi * pc) * (1 - q)
        out["torso.pitch"], out["torso.roll"], out["torso.twist"] = pitch, roll, tw
        # ---- head: stays level and keeps looking where it goes
        out["head.nod"] = (-0.9 * pitch + G["head"] * W + 1.5 * W * _vary(a.name, pc, 6)) * (1 - q) - 10.0 * q
        out["head.turn"] = -0.9 * tw
        out["head.tilt"] = -0.85 * roll + tr["tilt"] * W * run_k
        # ---- arms: elbows bent, a small swing from the shoulder, the forearm a beat behind
        ph_a = pc - 0.5 * tr["lag"]
        var_a = 1.0 + 0.08 * _vary(a.name, pc, 4)
        A = G["arm"] * tr["arm"] * W * (0.6 + 0.4 * min(1.2, v / max(1.0, G["speed"]))) * var_a
        lead_l = math.sin(math.pi * pc) < 0
        for g_, sgn in (("larm", 1.0), ("rarm", -1.0)):
            busy = abs(raw[g_ + ".swing"]) + abs(raw[g_ + ".raise"])
            ka = 1.0 - _smooth((busy - 15.0) / 35.0)
            hold_ = getattr(actor, "_arm_hold", None)  # a hand on a rope ("grab"): no swing at all in that arm
            if hold_ and g_ in hold_ and hold_[g_][0] <= tt <= hold_[g_][1]:
                ka *= 1.0 - _smooth((tt - hold_[g_][0]) / 0.2)
            sw = G["arm_fwd"] * W + sgn * A * (1 + sgn * tr["asym"]) * math.sin(math.pi * ph_a)
            el = (G["elbow"] + tr["elbow"]) * W + sgn * G["elbow_var"] * W * math.sin(math.pi * (ph_a - 0.16))
            ra = (G["arm_raise"] + tr["raise_"] * run_k) * W
            tw_a = G["arm_twist"] * W
            if not through and tt > t_end - 0.05:      # the stop: the arms carry on, swing through and settle late
                u_ = tt - (t_end - 0.05)
                k_ = math.exp(-3.6 * u_) * (1 - _smooth((u_ - 0.75) / 0.25))
                sw += sgn * 20.0 * k_ * math.cos(2 * math.pi * u_ / 0.52) + 10.0 * k_
                el += 46.0 * k_
            if not moving and 0 < tt - t0 < 0.4:       # the start: fists come up while the body crouches
                k_ = _smooth((tt - t0) / 0.12) * (1 - _smooth((tt - t0 - 0.2) / 0.2))
                el += 50.0 * k_ * (1 - W)
                sw += -sgn * 14.0 * k_ * (1 - W)
            sw = sw * (1 - q) + q * (150.0 if (g_ == "larm") == lead_l else 120.0)
            ra = ra * (1 - q) + q * 24.0
            el = el * (1 - q) + q * 25.0
            out[g_ + ".swing"], out[g_ + ".raise"] = sw * ka, ra * ka
            out[g_ + ".elbow"], out[g_ + ".twist"] = el * ka, tw_a * (1 - q) * ka
        if len(cache) > 400:
            cache.clear()
        cache[key] = (out, dict(f=f, pc=pc, q=q, hz=hz, sq=sq, lead_l=lead_l, W=W, G=G, var_b=var_b))
        return out

    fcache = {}

    def _legs(actor, tt, p):
        """After every other layer: the legs and the body height, solved from the finished torso pose p, so a
        planted foot stays planted whatever else leans or turns the body (acting, looks, gestures)."""
        if tt < t0 - 1e-9 or (tt > t_fin + 0.9 and not through):
            return
        key = round(tt, 6)
        if key not in cache:
            _flow(actor, tt)
        st = cache[key][1]
        pc, q, hz, sq, lead_l, W, G, var_b = (st[k_] for k_ in ("pc", "q", "hz", "sq", "lead_l", "W", "G", "var_b"))
        T = anim._euler(anim.joint_eulers(p)["Torso"])
        hips = {k: anim._mv(T, pivs[k]) for k in (0, 1)}            # (x, y, z) from the torso middle
        hzl = {k: hips[k][2] + th for k in (0, 1)}                  # hip height in root space
        # the HIPS ride on the path (the torso's own pivot is up at the neck: a lean would swing the hips back
        # and forth under a still head). The root is moved so the middle of the hips stays put and the head
        # is what leans; eased in and out where the trip starts or ends standing.
        wr = 1.0
        if not moving:
            wr *= _smooth((tt - t0) / 0.2)
        if not through:
            wr *= 1.0 - _smooth((tt - (t_fin + 0.5)) / 0.4)
        mx, my = (hips[0][0] + hips[1][0]) / 2 * wr, (hips[0][1] + hips[1][1]) / 2 * wr
        yw = math.radians(p["root.yaw"])
        ox, oy = p["root.x"], p["root.y"]                           # the path point the hips ride on
        s_now = s_of_phase(pc)
        p["root.x"] -= mx * math.cos(yw) - my * math.sin(yw)
        p["root.y"] -= mx * math.sin(yw) + my * math.cos(yw)
        swx = -G.get("sway", 0.0) * Us * W * math.cos(math.pi * pc) * tr["roll"] * (1 - q) * wr   # over the planted foot
        if own:                                                     # (a leg has no sideways ankle: more sway than
            swx = max(-SWAY_MAX * U, min(SWAY_MAX * U, swx))        # this tips the sole on its edge)
        p["root.x"] += swx * math.cos(yw)
        p["root.y"] += swx * math.sin(yw)
        hips = {k: (hips[k][0] - mx + swx, hips[k][1] - my, hips[k][2]) for k in (0, 1)}
        # ---- feet
        ft = {}
        for k in (0, 1):                                            # feet are nailed to WORLD spots: seen from
            ya, za, phi, con, u_, tw_ = foot(pc, k)                 # the body as it stands and faces right now
            xr = cy_ = 0.0
            for tj, w_ in tw_:
                dxw, dyw = tj["Pw"][0] - ox, tj["Pw"][1] - oy
                xr += w_ * (dxw * math.cos(yw) + dyw * math.sin(yw))
                cy_ += w_ * ((-dxw * math.sin(yw) + dyw * math.cos(yw)) - (tj["A"] - s_now))
            ft[k] = (ya + cy_, za, phi, con, u_, xr)
        # ---- hip height: what the gait wants, but never more than a planted leg can reach
        cosv = math.cos(2 * math.pi * (pc - 0.05))
        bob = G["bob"] * Ub * W * var_b
        if G["bob"] > 0:
            bob *= tr["sink"] if cosv > 0 else tr["bounce"] * G.get("bob_up", G["bob"]) / G["bob"]
        H = Hs * (1 - W * (1 - G["hip"]) * kv) - bob * cosv
        dip = 0.0
        if not moving:                                              # start: 3-4 frames of crouch, then the push
            u = tt - t0
            if 0 < u < 0.5:                                         # (0.34 U: the head comes down 9 %; 0.17 was not seen; 0.40 slides a foot)
                dip += 0.34 * Ub * _smooth(u / 0.15) * (1 - _smooth((u - 0.17) / 0.10))
        if not through and tt > t_brace[0] - 0.13:                  # stop: the weight shows AFTER the bracing foot
            u = tt - t_brace[0] + 0.13                              # lands: lowest 2-3 frames later, up again in 9
            dip = max(dip, 0.26 * Ub * max(0.5, B_END) * _smooth(u / 0.1) * (1 - _smooth((u - 0.2) / 0.40)))   # (a
            # two-step run starts and stops at once: the deeper of the two, never both)
        H -= dip
        Lm = Lrest * (1 - 0.015 * W)
        Zr = H - (hzl[0] + hzl[1]) / 2
        for k in (0, 1):
            dy = ft[k][0] - hips[k][1]
            room = ft[k][1] + math.sqrt(max(1e-6, Lm * Lm - min(dy * dy, Lm * Lm * 0.98))) - hzl[k]
            if own:                                                 # a leg that also reaches sideways (hips that
                c_ = math.cos(math.atan2(ft[k][5] - hips[k][0], max(0.3 * U, H)))     # sway wide over the foot) is
                room = ft[k][1] - h_a + (room + hzl[k] - ft[k][1] + h_a) * c_ - hzl[k]   # shorter straight down
            if ft[k][3] < 0.5:                                      # a free foot lets go of the hips: just after the
                u_ = ft[k][4]                                       # push-off and until it reaches for the ground
                room += U * (_smooth(u_ / 0.2) * (1 - _smooth((u_ - 0.72) / 0.28)))
            Zr = _softmin(Zr, room, 0.02 * U * W + 1e-5)
            if ft[k][3] > 0.5 and G["bob"] < 0:                     # (walk only: the approved run is untouched)
                Zr = min(Zr, room)                                  # (a planted sole never lifts off)
        if dip > 0:                                                 # a start / stop crouch never folds a planted
            for k in (0, 1):                                        # leg past its limit (the foot would slide):
                if ft[k][3] > 0.5:                                  # the hips stay that far above the ankle
                    dy = ft[k][0] - hips[k][1]
                    dmin = DMIN * (l1 + l2) * 1.03
                    if abs(dy) < dmin:
                        lo_ = ft[k][1] + math.sqrt(dmin * dmin - dy * dy) - hzl[k]
                        Zr = max(Zr, min(lo_, Zr + dip))
        Z0 = Hs * (1 - W * (1 - G["hip"]) * kv) - (hzl[0] + hzl[1]) / 2   # head: rides the bob at a third
        p["head.lift"] = p.get("head.lift", 0.0) + max(-0.2, min(0.2, -G.get("head_ride", 0.8) * (Zr - Z0) / max(1e-6, size))) * W * (1 - q)
        # ---- legs: hip, knee and ankle angles from where the ankle has to be
        tot_pitch = p["torso.pitch"]
        low_feet = []
        for k in (0, 1):
            ya, za, phi, con, _u, xr = ft[k]
            hy, hzw = hips[k][1], Zr + hzl[k]
            if con < 0.5:                                           # a free foot never comes up to the hip:
                top = hzw - 0.42 * Lrest                            # the knee stays below it, the shank folds
                if za > top:
                    za = top - 0.5 * (za - top) / (1.0 + (za - top) / (0.1 * U)) * 0 + 0.0 if False else top + 0.06 * U * math.tanh((za - top) / (0.06 * U))
                if clear:                                           # ... and never drags its toes or heel through
                    need = 0.05 * Uv * min(1.0, 6.0 * _u * (1 - _u))    # the ground: under a crouching body (start,
                    low_ = lambda z_, f_: z_ + min(_rot2(-bh, -h_a, math.radians(-f_))[1], _rot2(bt, -h_a, math.radians(-f_))[1])
                    for _ in range(14):                             # stop) the foot flattens first, then the knee
                        if low_(za, phi) >= need:                   # folds as far as it can
                            break
                        phi *= 0.7
                    if low_(za, phi) < need:
                        za = min(za + need - low_(za, phi), max(za, hzw - DMIN * (l1 + l2)))
            dx = xr - hips[k][0]                                    # the foot stays on its spot, also sideways
            dy, dz = ya - hy, hzw - za
            psi = math.atan2(dx, max(0.3 * U, hzw))                  # (the sole, not the ankle, stays put)
            if own:                                                 # (exactly: the sole is h_a below the ankle
                dz = (dz + h_a) / math.cos(psi) - h_a               # along the leaning leg)
            else:
                dz = dz / math.cos(psi)
            d = math.hypot(dy, dz)
            dd = max(DMIN * (l1 + l2), min(Lm, d))
            if d > 1e-9 and abs(dd - d) > 1e-9:
                dy, dz = dy * dd / d, dz * dd / d
            al = math.atan2(dy, dz)
            be = math.acos(max(-1.0, min(1.0, (l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd))))
            D1 = al + be
            ky, kz = l1 * math.sin(D1), -l1 * math.cos(D1)
            D2 = math.atan2(dy - ky, kz + dz)
            theta = D1 - a1
            knee = max(0.0, math.degrees(D1 - a1 + a2 - D2))
            fa = math.degrees(theta) - knee + phi                   # ankle: the sole keeps its own pitch
            M = anim._mm(tuple(zip(*T)), anim._mm(anim._ry(-psi), anim._rx(theta)))
            ea, eb, ec = _xzy(M)
            sw, rz, tz = math.degrees(ea), math.degrees(eb), math.degrees(ec)
            if k == 0:
                rz_ch, tw_ch = rz, -tz
            else:
                rz_ch, tw_ch = -rz, tz
            lead = (k == 0) == lead_l
            sw = sw * (1 - q) + q * ((58.0 if lead else -46.0) + tot_pitch)
            knee = knee * (1 - q) + q * (62.0 if lead else 28.0)
            fa = fa * (1 - q) + q * (10.0 if lead else 30.0)
            g_ = grp[k]
            p[g_ + ".swing"] = sw
            p[g_ + ".raise"] = rz_ch * (1 - q)
            p[g_ + ".twist"] = tw_ch * (1 - q)
            p[g_ + ".knee"] = knee
            p[g_ + ".foot"] = fa
            # sole height above the ground (for the contact shadow): heel or toes, whichever is lower
            hh = za + _rot2(-bh, -h_a, math.radians(-phi))[1]
            tt_ = za + _rot2(bt, -h_a, math.radians(-phi))[1]
            low_feet.append((xr + mx, ya + my + 0.25 * bt, max(0.0, min(hh, tt_)) + hz * size, con))
        # ---- body height: this layer sets it (the "lowest point on the floor" rule is taken out again)
        g = max(0.0, min(1.0, p["root.ground"]))
        low = anim.lowest_point(anim.joint_eulers(p), actor.avatar, anim.bends(p))
        p["root.z"] = p["root.z"] + Zr + hz * size + g * low
        if abs(sq) > 1e-4:
            p["root.squash"] = p.get("root.squash", 0.0) + sq
        if len(fcache) > 400:
            fcache.clear()
        fcache[key] = low_feet

    a.post.append(_legs)
    a._flow_wins = getattr(a, "_flow_wins", []) + [(t0, t_fin, moving, through)]   # for moves that lean a standing body (carry.py)

    def feet(tt):
        """[(x, y, sole height, planted)] of both feet in root space at tt (contact shadows, checks)."""
        if tt < t0 - 1e-9 or (tt > t_fin + 0.9 and not through):
            return None
        return fcache.get(round(tt, 6))

    a.feet_fns = getattr(a, "feet_fns", []) + [feet]
    return _flow


# A leap that ends the trip: the friend HOLDS the landing (soft, deep squash, arms out for balance, head down
# then up), then a happy little bounce-up with both arms thrown up, and settles. Times in s after the landing.
STICK = dict(sink=0.10, hold=0.34, up=0.50, air=0.30, end=1.12, squash=0.17, hop=0.8)


def jointed(a):
    """True for a friend with elbows and knees (kids3d: core/joints.py)."""
    return anim.limb_geo(getattr(a, "avatar", a)) is not None


def crouch(th, out=None):
    """Knees give by th degrees with the soles flat and the feet under the hips (thighs forward, shanks back);
    the body comes down by itself (ground rule). Added to a layer's pose dict."""
    out = {} if out is None else out
    for g_ in ("lleg", "rleg"):
        out[g_ + ".swing"] = out.get(g_ + ".swing", 0.0) + th
        out[g_ + ".knee"] = out.get(g_ + ".knee", 0.0) + 2 * th
        out[g_ + ".foot"] = out.get(g_ + ".foot", 0.0) - th
    return out


def elbows(l, r=None, out=None):
    out = {} if out is None else out
    out["larm.elbow"] = out.get("larm.elbow", 0.0) + l
    out["rarm.elbow"] = out.get("rarm.elbow", 0.0) + (l if r is None else r)
    return out


def _stick_landing(a, t_land, size=1.0):
    S_ = STICK
    t_hop = t_land + S_["up"]                          # feet leave the ground
    t_down = t_hop + S_["air"]
    jn = jointed(a)

    @a.layer
    def _stick(actor, tt):
        out = _stick0(actor, tt)
        if not out or not jn:
            return out
        u = tt - t_land                                # knees and elbows: the legs take the landing
        if u < S_["up"]:
            k = _smooth(u / S_["sink"]) * (1.0 - 0.25 * _smooth((u - S_["hold"]) / (S_["up"] - S_["hold"])))
            out["root.squash"] *= 0.5
            return elbows(38.0 * k, out=crouch(24.0 * k, out))
        if u < S_["up"] + S_["air"]:
            v = (u - S_["up"]) / S_["air"]
            thr = min(1.0, v / 0.25)
            out["lleg.knee"] = 48.0 * (1 - thr) + 46.0 * math.sin(math.pi * v)
            out["rleg.knee"] = 48.0 * (1 - thr) + 30.0 * math.sin(math.pi * v)
            out["lleg.foot"] = out["rleg.foot"] = 24.0 * thr * (1 - v)          # toes point as the feet leave
            return elbows(38.0 * (1 - thr) + 16.0 * thr, out=out)
        w = (u - S_["up"] - S_["air"]) / (S_["end"] - S_["up"] - S_["air"])
        e = max(0.0, math.exp(-4.0 * w) * math.cos(7.5 * w) * (1 - w))
        out["root.squash"] *= 0.5
        return elbows(16.0 * (1 - _smooth(w / 0.8)), out=crouch(16.0 * e, out))

    def _stick0(actor, tt):
        u = tt - t_land
        if u <= 0 or u >= S_["end"]:
            return {}
        if u < S_["up"]:                               # sink in fast, hold soft, start to push
            k = _smooth(u / S_["sink"]) * (1.0 - 0.25 * _smooth((u - S_["hold"]) / (S_["up"] - S_["hold"])))
            breathe = 0.02 * math.sin(2 * math.pi * (u - S_["sink"]) / 0.5) if u > S_["sink"] else 0.0
            pitch = 15.0 * k
            return {"root.squash": (S_["squash"] + breathe) * k, "torso.pitch": pitch, "lleg.swing": pitch,
                    "rleg.swing": pitch, "legs.raise": 5.0 * k, "head.nod": 16.0 * k * (1 - _smooth(u / S_["hold"])) - 6.0 * k * _smooth(u / S_["hold"]),
                    "arms.raise": 52.0 * k, "arms.swing": 18.0 * k}
        if u < S_["up"] + S_["air"]:                   # the happy bounce-up: stretch, arms up
            v = (u - S_["up"]) / S_["air"]
            z = S_["hop"] * size * 4 * v * (1 - v)
            thr = min(1.0, v / 0.25)
            return {"root.z": z, "root.squash": 0.18 * (1 - thr) - 0.1 * math.sin(math.pi * v),
                    "torso.pitch": 11.0 * (1 - thr) - 4.0 * math.sin(math.pi * v),
                    "lleg.swing": 11.0 * (1 - thr) - 4.0 * math.sin(math.pi * v) + 10.0 * math.sin(math.pi * v),
                    "rleg.swing": 11.0 * (1 - thr) - 4.0 * math.sin(math.pi * v) - 8.0 * math.sin(math.pi * v),
                    "legs.raise": 5.0 * (1 - thr) + 8.0 * math.sin(math.pi * v),
                    "head.nod": -6.0 * (1 - thr) - 10.0 * thr,
                    "arms.swing": 18.0 + (150.0 - 18.0) * _smooth(v / 0.3),      # a wide V beside the big head
                    "arms.raise": 52.0 + (58.0 - 52.0) * _smooth(v / 0.3)}
        w = (u - S_["up"] - S_["air"]) / (S_["end"] - S_["up"] - S_["air"])      # small landing, arms come down
        e = math.exp(-4.0 * w) * math.cos(7.5 * w) * (1 - w)
        d = 1 - _smooth(w / 0.8)
        return {"root.squash": 0.1 * e, "torso.pitch": 5.0 * e, "lleg.swing": 5.0 * e, "rleg.swing": 5.0 * e,
                "head.nod": -10.0 * d + 6.0 * e, "arms.swing": 150.0 * d * d, "arms.raise": 58.0 * d + 14.0 * e}

    a.event(t_hop, "takeoff")
    a.event(t_down, "land", heavy=0.4)


def ready(a, t, until=None, scene=None):
    """"Ready" at a start line: crouch forward, one arm ahead and one back, a small squash, head up. Holds until
    the friend's next smooth run (use "start": "burst" on it) or `until`."""
    rel = until if until is not None else 1e9
    a._flow_ready = (t, rel)
    d = 0.22
    jn = jointed(a)

    @a.layer
    def _ready(actor, tt):
        t1 = getattr(actor, "_flow_ready", (t, rel))[1]
        k = _smooth((tt - t) / d) * (1 - _smooth((tt - t1) / 0.16))
        if k <= 0:
            return {}
        wob = math.sin(2 * math.pi * (tt - t) / 0.5)
        pitch = 24.0 * k
        out = {"torso.pitch": pitch, "head.nod": -20.0 * k, "larm.swing": 46.0 * k, "rarm.swing": -40.0 * k,
               "arms.raise": 8.0 * k, "lleg.swing": pitch + 14.0 * k, "rleg.swing": pitch - 12.0 * k,
               "root.squash": (0.07 + 0.012 * wob) * k, "torso.roll": 1.2 * wob * k}
        if jn:                                         # knees bent over the toes, fists up: a sprinter's set
            out["root.squash"] *= 0.4
            out["larm.swing"], out["rarm.swing"] = 30.0 * k, -34.0 * k
            out["lleg.swing"] += 20.0 * k
            out["lleg.knee"], out["lleg.foot"] = 44.0 * k, -22.0 * k
            out["rleg.swing"] += 12.0 * k
            out["rleg.knee"], out["rleg.foot"] = 52.0 * k, -8.0 * k
            elbows(78.0 * k, 70.0 * k, out)
        return out
    return t + d
