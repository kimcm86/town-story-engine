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

# speed studs/s; step s per step (k/24 s at full speed); lean, pb (pitch bob), roll, twist, arm, arm_fwd,
# arm_raise, head (constant nod) in deg; bounce studs; amax = largest leg angle on the ground; accel / decel s
GAITS = dict(
    run=dict(speed=18.0, step=4 / 24.0, lean=13.0, bounce=0.8, pb=3.5, roll=3.5, twist=11.0, arm=80.0,
             arm_fwd=22.0, arm_raise=16.0, knee=24.0, head=-9.0, amax=50.0, accel=0.30, decel=0.34, squash=0.06),
    walk=dict(speed=4.5, step=5 / 24.0, lean=3.0, bounce=0.05, pb=1.2, roll=3.5, twist=6.0, arm=26.0,
              arm_fwd=2.0, arm_raise=5.0, head=-1.0, amax=50.0, accel=0.28, decel=0.32, squash=0.012),
    scurry=dict(speed=11.0, step=3 / 24.0, lean=9.0, bounce=0.16, pb=2.0, roll=2.0, twist=6.0, arm=30.0,
                arm_fwd=20.0, arm_raise=10.0, head=-5.0, amax=45.0, accel=0.2, decel=0.26, squash=0.02),
)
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


def traits(name):
    """Per-friend variation (stable, from the name)."""
    s = zlib.crc32(("flow:" + name).encode())
    r = [((s >> k) & 255) / 255.0 for k in (0, 8, 16, 24)]
    tr = dict(phase=2.0 * r[0], cad=0.95 + 0.10 * r[1], bounce=0.85 + 0.35 * r[2], arm=0.85 + 0.30 * r[3],
              arm_fwd=-8.0 + 16.0 * r[1], lag=0.05 + 0.15 * r[2], knee=0.85 + 0.3 * r[0], raise_=0.0, roll=1.0,
              lean=0.0, tilt=0.0)
    tr.update(STYLES.get(name, {}))
    return tr


# Run styles of the regular friends (on top of the per-name variation): each one reads differently at phone size.
STYLES = dict(
    nubi=dict(arm=1.15, knee=1.15, bounce=1.0, lean=2.0),                  # sprinter: big pumping arms, high knees
    moko=dict(arm=0.85, raise_=16.0, bounce=1.3, roll=1.8, knee=0.9),      # bouncy stomper: elbows out, rocks
    lolo=dict(arm=0.6, arm_fwd=-46.0, raise_=22.0, bounce=0.8, lean=5.0, tilt=5.0, knee=1.0),  # arms back, glides
    mellow=dict(arm=0.9, bounce=0.9, knee=0.8),
)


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


def abs_phase(name, gait, T):
    """Stride phase of friend `name` at story time T while running at the gait's full speed."""
    tr = traits(name)
    return tr["phase"] + tr["cad"] / GAITS[gait]["step"] * T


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
    tr = traits(a.name)
    L = leg_len(a.avatar)
    size = getattr(a, "size", 1.0)                   # plan "heights": bounce and leap height grow with the friend
    x0, y0, yaw0 = a.value("root.x", t0), a.value("root.y", t0), a.value("root.yaw", t0)
    legs = [dict(lg) for lg in legs]
    for lg in legs:
        lg.setdefault("gait", "run")
        lg["G"] = GAITS[lg["gait"]]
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
        p_start = abs_phase(a.name, legs[0]["gait"], T0 + t0)
    else:
        p_start = float(int(tr["phase"]))              # which foot starts differs per friend
    if i_free == 0:
        base, span = 0.0, ph[-1]
    else:
        base, span = ph[i_free], ph[-1] - ph[i_free]
    if through:
        want = abs_phase(a.name, legs[-1]["gait"], T0 + t_end) - p_start - base
        m = round((span - want) / 2.0)
        want += 2 * m
    else:
        want = max(1.0, round(p_start + base + span)) - p_start - base
        if want < 0.5:
            want += 1.0
    kappa = want / span if span > 1e-6 else 1.0
    if not 0.6 <= kappa <= 1.6:                        # too short a trip to steer the phase: leave it
        kappa = 1.0 if through else max(0.6, min(1.6, kappa))
    for i in range(i_free, n):
        ph[i] = base + (ph[i] - base) * kappa
    ph = [p_start + v for v in ph]
    d_first = 0.0 if start != "moving" else vs[0] * DT / max(1e-9, ph[1] - ph[0])
    d_last = 0.0 if not through else vs[-2] * DT / max(1e-9, ph[-1] - ph[-2])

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
    idx = list(range(step, n, step))
    if idx[-1] != n - 1:
        idx.append(n - 1)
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

    # footfall events (foley) and dust
    c = math.ceil(ph[0] + 1e-6)
    while c <= ph[-1]:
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
        if not through and not leaps and Gn is GAITS["run"] and vs[max(0, n - int(0.3 / DT))] > 6:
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


# A leap that ends the trip: the friend HOLDS the landing (soft, deep squash, arms out for balance, head down
# then up), then a happy little bounce-up with both arms thrown up, and settles. Times in s after the landing.
STICK = dict(sink=0.10, hold=0.34, up=0.50, air=0.30, end=1.12, squash=0.17, hop=0.8)


def _stick_landing(a, t_land, size=1.0):
    S_ = STICK
    t_hop = t_land + S_["up"]                          # feet leave the ground
    t_down = t_hop + S_["air"]

    @a.layer
    def _stick(actor, tt):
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

    @a.layer
    def _ready(actor, tt):
        t1 = getattr(actor, "_flow_ready", (t, rel))[1]
        k = _smooth((tt - t) / d) * (1 - _smooth((tt - t1) / 0.16))
        if k <= 0:
            return {}
        wob = math.sin(2 * math.pi * (tt - t) / 0.5)
        pitch = 24.0 * k
        return {"torso.pitch": pitch, "head.nod": -20.0 * k, "larm.swing": 46.0 * k, "rarm.swing": -40.0 * k,
                "arms.raise": 8.0 * k, "lleg.swing": pitch + 14.0 * k, "rleg.swing": pitch - 12.0 * k,
                "root.squash": (0.07 + 0.012 * wob) * k, "torso.roll": 1.2 * wob * k}
    return t + d
