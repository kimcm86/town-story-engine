"""SWINGING on a swing_set (kids style, 2026-12-22). plan.json: {"who": "moko", "do": "swing", "on": "swing1"}.

    swing(a, t, seat, scene, T0=0.0, until=None, going=False, amp=26.0, period=1.5) -> dict(theta=fn, half=, t_sit=)

The friend hops back onto the seat with both hands going up to the ropes, the landing nudges the swing backward,
and from there it really swings: pumping legs (straight out in front on the way forward, tucked under on the way
back), the body leaning back and forward against the ropes, the head a little late, the arc growing from a third
to the full `amp` over the first two swings. `going=True` starts the beat already seated at full swing (the beat
after a cut). The swing angle is a pure function of story time once it is going, so a cut lands on the same
swing.

How it works
- The seat, both ropes and the friend turn together about the top bar: plan_story swaps the beat's swing_set
  prop for a still frame (swing_frame) plus one moving seat-with-ropes prop per seat (swing_seat_*), keyed on
  every frame with the same angle theta(t) this move returns.
- While seated one layer owns the whole body (absolute pose, "lowest point on the floor" rule off): the torso
  centre is placed from the seat point, the lean and theta; legs, head follow the pump phase.
- Hands: for every lean the arm angles are solved so the fist lies ON the rope (the rope is a line from the seat
  end to the bar), so the hands stay on the ropes while the body leans.
- Ropes are set wider than the friend's head (`half` = half the distance between the two ropes) so a big kids
  head never cuts through them; the seat board is as wide as the ropes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402

BAR_Z = 6.9          # swing_set: pivot bar height and seat top (prop space, x scale)
SEAT_Z = 1.66
HALVES = (0.55, 1.0, 1.5, 1.9)     # rope half-distances that exist as props (render/proplib.py swing_seat_*)
# The kids swing (prop swing_set_kids, 2026-12-22): a frame sized for big-headed friends. The bar is higher (longer
# ropes = a slower, wider arc), the seats are further apart, and the ropes go where a straight arm reaches them a
# little below the shoulder, outside the cheeks, so BOTH hands show on the ropes from the front and from 3/4.
KINDS = {
    "swing_set": dict(bar=BAR_Z, seat=SEAT_Z, halves=HALVES, frame="swing_frame", seat_prop="swing_seat_%s_%d",
                      seats=((-2.2, 0.0), (2.2, 0.0)), low_grip=False, amp=26.0, period=1.5, hang=0.0),
    "swing_set_kids": dict(bar=9.9, seat=1.66, halves=tuple(h / 100.0 for h in range(150, 261, 10)),
                           frame="swing_frame_kids", seat_prop="swing_seatk_%s_%d",
                           seats=((-3.1, 0.0), (3.1, 0.0)), low_grip=True, amp=27.0, period=2.0, hang=0.2),
}
# The yoke seat (prop swing_set_kids_v, 2026-12-23): the same frame and rope places, but a small board (2.6) with a
# stiff bow from each board end (x 1.05) opening out to the rope at 1.9 above the seat. Below the eye the hand
# holds the BOW, which is further in than the rope: bow = (x at the board, height of the eye, sink under the board).
KINDS["swing_set_kids"]["halves_own"] = tuple(h / 100.0 for h in range(120, 261, 10))   # own bodies (2026-12-23)
KINDS["swing_set_kids_v"] = dict(KINDS["swing_set_kids"], seat_prop="swing_seatv_%s_%d", bow=(1.05, 1.9, 0.16))


# Own body types on the plain kids swing (2026-12-23): sit on the thighs, hold ONE point of each rope (the elbow
# takes up the distance), lean only as far as the arm reaches, pump with the knees when the legs are long.
OWN = dict(sit_y=0.12,        # seat point -> torso centre, forward, x arm length (the ropes are beside the hips)
           grip_down=0.50,    # the hand this x (rope distance from the shoulder) below the shoulder: about 62 deg
           lean=13.0,         # most lean either way (deg); less when the arm does not reach
           reach=0.96)


def hanger_x(K, half_prop, lam):
    """Distance from the seat middle to the thing a hand can hold at height lam above the seat top (prop units):
    the rope, or the bow of a yoke seat below its eye."""
    bow = K.get("bow")
    if not bow or lam >= bow[1]:
        return half_prop
    u = max(0.0, (lam + bow[2]) / (bow[1] + bow[2]))
    return bow[0] + (half_prop - bow[0]) * u * u * (3 - 2 * u)


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _shape(avatar):
    """(torso pivot height, torso bottom z rel. the pivot, parts table, fist rel. the right arm pivot, head half
    width) for kids avatars, or the block body."""
    sh = anim.body_shape(avatar)
    if sh:
        corners, parts, th = sh
        import json
        import joints
        d = json.load(open(joints.avatar_file(avatar)))
        pv = d["pivots"]["Right Arm"]
        fist = d.get("fist")
        f0 = (fist[0] - pv[0], fist[1] - pv[1], fist[2] - pv[2]) if fist else (0.45, 0.1, -1.3)
        head = d["boxes"]["Head"][1][0]
        k = getattr(avatar, "size", 1.0)                 # plan "heights" (body_shape is already scaled)
        if k != 1.0:
            f0, head = tuple(v * k for v in f0), head * k
        return th, min(c[2] for c in corners), parts, f0, head
    return anim.TORSO_H, -1.0, anim.PARTS, (0.5, 0.0, -1.5), 0.6


def _cheek(avatar):
    """Half the width of the head where a rope passes it (ears, gills and horns may cross a rope: the smaller of
    half the head box width and half its depth, like the hug's cheek), avatar.json "body": {"cheek"} wins."""
    import joints
    d = joints.avatar_data(avatar)
    lo, hi = d["boxes"]["Head"]
    c = (d.get("body") or {}).get("cheek", min((hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2))
    return c * getattr(avatar, "size", 1.0)


def rope_half(avatar, scale=1.0, kind=None):
    K = KINDS[kind or "swing_set"]
    th, _tb, parts, f0, head = _shape(avatar)
    want = (head + 0.2) / scale                       # the prop is scaled with the swing set
    B = anim.body_nums(avatar)
    if K["low_grip"] and B and B["own"]:              # own body: the narrowest ropes that clear the cheeks; a short
        cheek = _cheek(avatar)                        # arm then holds them at about 60 deg (OWN_ARM), not level
        reach = B["sh_x"] + 0.90 * B["arm"]
        hs = [h for h in K.get("halves_own", K["halves"]) if h * scale >= cheek + 0.1]
        ok = [h for h in hs if h * scale <= reach]
        return ok[0] if ok else min(K.get("halves_own", K["halves"]), key=lambda h: abs(h * scale - reach + 0.1))
    if K["low_grip"]:                                 # where a straight arm, a little below level, meets the rope
        sx = abs(parts["Right Arm"][0][0])
        La = math.sqrt(sum(v * v for v in f0))
        want = (sx + 0.78 * La) / scale               # arm out and about 35 deg down: fists under the cheeks
        want = max(want, min(head + 0.08, sx + 0.92 * La) / scale)   # ... and outside a wide head when the arm reaches
        return min(K["halves"], key=lambda h: abs(h - want))
    for h in K["halves"]:
        if h >= want - 1e-6:
            return h
    return K["halves"][-1]


def _torso(pitch):
    p = {c: 0.0 for c in anim.ALL}
    p["torso.pitch"] = pitch
    return anim._euler(anim.joint_eulers(p)["Torso"])


def _solve_arm(side, target, f0, sw0=40):
    """(swing, raise) deg of the arm so that its fist (f0 from the shoulder, right-arm values) points at `target`
    (shoulder -> point, torso frame)."""
    name = "Left Arm" if side == "l" else "Right Arm"
    g = "larm" if side == "l" else "rarm"
    f = (-f0[0], f0[1], f0[2]) if side == "l" else f0
    L = math.sqrt(sum(v * v for v in f))
    tl = math.sqrt(sum(v * v for v in target)) or 1.0
    tgt = [v / tl * L for v in target]

    def err(sw, ra):
        p = {c: 0.0 for c in anim.ALL}
        p[g + ".swing"], p[g + ".raise"] = sw, ra
        M = anim.joint_matrix(name, anim.joint_eulers(p)[name])
        q = anim._mv(M, f)
        return sum((q[k] - tgt[k]) ** 2 for k in range(3))
    best = (1e9, 150.0, 20.0)
    for sw in range(sw0, 211, 10):
        for ra in range(-30, 111, 10):
            e = err(sw, ra)
            if e < best[0]:
                best = (e, float(sw), float(ra))
    e, sw, ra = best
    step = 5.0
    while step > 0.2:
        moved = False
        for ds, dr in ((step, 0), (-step, 0), (0, step), (0, -step)):
            e2 = err(sw + ds, ra + dr)
            if e2 < e - 1e-9:
                e, sw, ra, moved = e2, sw + ds, ra + dr, True
        if not moved:
            step /= 2
    return sw, ra


def swing(a, t, seat, scene=None, T0=0.0, until=None, going=False, amp=None, period=None, scale=1.0, kind=None, legs=None,
          lead=0.2, up=0.9, push=None, tail=0.0, max_lean=None, tuck=None):
    """seat: dict(x, y, yaw) of the seat middle (propinfo.seat). Returns dict(theta=fn(t) deg (+ = forward),
    half=rope half-distance, t_sit=time the friend is on the seat). kind: the swing prop (KINDS).
    Getting on (going=False): lead = crouch before the hop (s), up = how high the hop is, push="forward" = the friend
    comes from behind the seat with speed, so the swing goes forward first and at once wide. tail = degrees the tail is
    held up while seated (a tail at seat height hangs through / under the board when the body leans back);
    max_lean = the most the body leans back / forward (deg), for the same reason. tuck = (swing, raise, elbow, from, to):
    the hands stay in front of the chest during the hop, so the arms pass between the ropes, and take hold of them
    from `from` to `to` (s after sitting down)."""
    K = KINDS[kind or "swing_set"]
    BAR_Z, SEAT_Z = K["bar"], K["seat"]
    amp = K["amp"] if amp is None else amp
    period = K["period"] if period is None else period
    hang = K["hang"]                                  # > 0: lingers at each end of the arc, quick through the middle
    dur = scene.duration if scene is not None else 4.0
    until = dur + 1.0 if until is None else until
    th, tb, parts, f0, _head = _shape(a.avatar)
    half_prop = rope_half(a.avatar, scale, kind)
    half = half_prop * scale                          # world distance from the seat middle to a rope
    Lr = (BAR_Z - SEAT_Z) * scale                     # seat top -> bar
    v0 = (0.0, 0.45 * getattr(a, "size", 1.0), -tb)   # seat point -> torso centre, torso frame (sits forward)
    BN = anim.body_nums(a.avatar)
    own = bool(BN and BN["own"] and K["low_grip"] and (anim.limb_geo(a.avatar) or {}).get("Right Leg"))
    if own:                                           # an own body sits on its THIGHS: the seat top is one thigh
        gl = anim.limb_geo(a.avatar)["Right Leg"]     # radius under the hip joint, the ropes beside the hips
        bx = dict(gl["boxes"])["up"][0]
        r_th = (bx[1] - bx[0]) / 2
        v0 = (0.0, OWN["sit_y"] * BN["arm"], th - (BN["hip_z"] - r_th))
        thigh = BN["hip_z"] - BN["knee_z"]
        k_long = max(0.0, min(1.0, (BN["hip_z"] - 0.8 * getattr(a, "size", 1.0)) / 0.4))    # 0 short legs .. 1 tali
    arm_piv = {"l": parts["Left Arm"][0], "r": parts["Right Arm"][0]}
    sx, sy, syaw = seat["x"], seat["y"], seat.get("yaw", 0.0)
    yw = math.radians(syaw)
    cy, sn = math.cos(yw), math.sin(yw)
    t1 = -1.0 if going else t + lead                  # hop starts
    t2 = -1.0 if going else t1 + 0.36                 # on the seat
    om = 2 * math.pi / period
    if going:
        psi0, om_ = om * T0, om
    else:                                             # stretch the period a little so the beat ends on the
        end = om * (T0 + dur)                         # story-time swing (the next beat can carry on)
        p0_ = math.pi if push == "forward" else 0.0    # (theta = -sin psi: from pi on it goes forward first)
        n = round((end - p0_ - om * (dur - t2)) / (2 * math.pi))
        om_ = (end - p0_ - 2 * math.pi * n) / max(0.3, dur - t2)
        if not 0.75 * om <= om_ <= 1.3 * om:
            om_ = om
        psi0 = p0_ - om_ * t2
    fade = 1.2
    k0 = 0.8 if push == "forward" else 0.34

    def amp_at(tt):
        if going:
            k = 1.0
        else:
            k = 0.0 if tt < t2 else k0 + (1 - k0) * _smooth((tt - t2) / (1.6 * period))
        if until < dur - 0.3:
            k *= 1.0 - _smooth((tt - (until - fade)) / fade)
        return amp * k

    def psi(tt):
        p_ = psi0 + om_ * tt
        return p_ + hang * math.sin(2 * p_) if hang else p_      # slow near +-90 deg (the ends), fast at the bottom

    def theta(tt):
        return -amp_at(tt) * math.sin(psi(tt))

    def pump(tt):                                     # +1 = legs out and leaning back, -1 = tucked, leaning forward
        k = amp_at(tt) / amp if amp else 0.0
        return -math.sin(psi(tt) + 0.6) * min(1.0, 0.45 + 0.55 * k) * (1.0 if (going or tt >= t2) else 0.0)

    arm_cache = {}
    seg_arm = (anim.limb_geo(a.avatar) or {}).get("Right Arm")
    bow_grip = None
    if K.get("bow"):                                  # the grip: on the bow, 0.3 arm lengths under the shoulder of
        T7 = _torso(7)                                # the neutral seat, never above the eye
        sh7 = anim._mv(T7, arm_piv["r"])
        z7 = anim._mv(T7, v0)[2] + sh7[2]
        lam_g = max(0.5, min(K["bow"][1] * scale - 0.15, z7 - 0.3 * math.sqrt(sum(v * v for v in f0))))
        bow_grip = (lam_g, hanger_x(K, half_prop, lam_g / scale) * scale)
    grip = {}                                         # side -> (x, height above the seat, reach / arm length)
    pitch0, lean = 7.0, 13.0
    own_grip = None
    if own:
        hr = BN["hand_r"]
        fc = (f0[0], f0[1], f0[2] + hr)               # the middle of the hand holds the rope
        La = math.sqrt(sum(v * v for v in fc))

        def sh_at(pitch):
            T = _torso(pitch)
            c = anim._mv(T, v0)
            sh = anim._mv(T, arm_piv["r"])
            return (c[0] + sh[0], c[1] + sh[1], c[2] + sh[2])
        best = None
        for p0 in range(-8, 9):                       # the upright pose that keeps the shoulder nearest the rope
            s_ = sh_at(p0)
            if best is None or abs(s_[1]) < best[0]:
                best = (abs(s_[1]), float(p0))
        pitch0 = best[1] + 2.0
        s0 = sh_at(pitch0)
        dx = half - s0[0]
        lam_g = s0[2] - max(OWN["grip_down"] * dx, 0.2 * La)
        if dx * dx + (s0[2] - lam_g) ** 2 > (OWN["reach"] * La) ** 2:      # short arm: as low as it still reaches
            lam_g = s0[2] - math.sqrt(max(0.0, (OWN["reach"] * La) ** 2 - dx * dx))
        lean = OWN["lean"]

        def far(pitch):
            s_ = sh_at(pitch)
            return math.sqrt((half - s_[0]) ** 2 + s_[1] ** 2 + (lam_g - s_[2]) ** 2)
        while lean > 3.0 and max(far(pitch0 - lean), far(pitch0 + lean)) > 0.995 * La:
            lean -= 0.5
        if max_lean is not None:
            lean = min(lean, max_lean)
        own_grip = (lam_g, fc, La)

    def arms_for(pitch):
        key = round(pitch)
        if key not in arm_cache:
            T = _torso(key)
            c = anim._mv(T, v0)                       # torso centre in the seat frame (origin = seat point)
            Tt = [[T[j][i] for j in range(3)] for i in range(3)]
            res = {}
            for side, sgn in (("l", -1.0), ("r", 1.0)):
                sh = anim._mv(T, arm_piv[side])
                shw = (c[0] + sh[0], c[1] + sh[1], c[2] + sh[2])
                Lf = math.sqrt(sum(v * v for v in f0)) * 0.97
                # rope: (sgn*half, 0, lam); the point at arm's length from the shoulder, upper one
                hx = half
                fb, el = f0, 0.0
                if K.get("bow") or own_grip:          # a yoke seat: the hand stays on ONE point of the bow, at
                    if own_grip:                      # chest height, and the elbow takes up the distance
                        lam, hx = own_grip[0], half   # (own body: one point of the rope, held in the hand's middle)
                        f0_, Lf = own_grip[1], own_grip[2]
                        fb = f0_
                    else:
                        lam, hx = bow_grip
                        f0_ = f0
                    dd_ = math.sqrt((sgn * hx - shw[0]) ** 2 + shw[1] ** 2 + (lam - shw[2]) ** 2)
                    if seg_arm is not None and dd_ < Lf:
                        lo_, hi_ = 0.0, 150.0
                        for _it in range(18):
                            el = 0.5 * (lo_ + hi_)
                            fb = anim.limb_point(seg_arm, f0_, el)
                            if math.sqrt(sum(v * v for v in fb)) * (1.0 if own_grip else 0.97) > dd_:
                                lo_ = el
                            else:
                                hi_ = el
                else:
                    dx, dy = sgn * hx - shw[0], -shw[1]
                    rr = Lf * Lf - dx * dx - dy * dy
                    if K["low_grip"]:                 # the lower point: hands out to the sides under the cheeks
                        lam = shw[2] - (math.sqrt(rr) if rr > 0 else 0.0)
                    else:
                        lam = shw[2] + (math.sqrt(rr) if rr > 0 else 0.35)
                    lam = max(0.4, min(Lr - 0.2, lam))
                tw = (sgn * hx - shw[0], -shw[1], lam - shw[2])
                grip[(side, key)] = (round(sgn * hx, 3), round(lam, 3), round(math.sqrt(max(0.0, sum(v * v for v in tw))) / Lf, 3))
                res[side] = tuple(_solve_arm(side, anim._mv(Tt, tw), fb, -60 if K["low_grip"] else 40)) + (el,)
            arm_cache[key] = res
        return arm_cache[key]

    def arms_at(pitch):
        lo = math.floor(pitch)
        k = pitch - lo
        a0, a1 = arms_for(lo), arms_for(lo + 1)
        return {s: tuple(a0[s][i] * (1 - k) + a1[s][i] * k for i in range(3)) for s in "lr"}

    def seated(tt):
        """Absolute pose + torso centre (world) on the swing at tt."""
        k = pump(tt)
        thd = theta(tt)
        pitch = pitch0 - lean * k                     # body against the rope
        ar = arms_at(pitch)
        wig = math.sin(psi(tt) * 2 + 1.0)
        p = {c: 0.0 for c in anim.ALL}
        if own:                                       # thighs stay on the board; long legs pump with the knees
            kl = k if legs != "low" else -0.3 + 0.15 * k      # plan "legs": "low": the feet hang forward-down all
            ls = 84.0 + pitch + (26.0 - 16.0 * k_long) * kl - 6.0 * (1 - k_long)   # the way (legs straight at the
            kn = (1 - kl) / 2                         # camera are two round lumps). 0 legs out .. 1 tucked under
            knee = (8.0 + 88.0 * kn) * (0.35 + 0.65 * k_long)
            p.update({"lleg.knee": knee + 5.0 * wig, "rleg.knee": knee - 5.0 * wig,
                      "lleg.foot": -14.0 + 34.0 * kn, "rleg.foot": -14.0 + 34.0 * kn})
        else:
            ls = 66.0 + 34.0 * k
        p.update({"torso.pitch": pitch - thd, "root.yaw": syaw,
                  "lleg.swing": ls + 4.0 * wig, "rleg.swing": ls - 4.0 * wig,
                  "lleg.raise": 4.0, "rleg.raise": 4.0,
                  "larm.swing": ar["l"][0], "larm.raise": ar["l"][1],
                  "rarm.swing": ar["r"][0], "rarm.raise": ar["r"][1],
                  "larm.elbow": ar["l"][2], "rarm.elbow": ar["r"][2],
                  "head.nod": -0.5 * (pitch - pitch0 - theta(tt - 0.09)) + 2.0,      # the face stays up, a little late
                  "head.tilt": 2.0 * math.sin(psi(tt) * 0.5)})
        T = _torso(pitch)
        c = anim._mv(T, v0)
        y_, z_ = c[1], c[2] - Lr                      # about the bar
        r = math.radians(thd)
        y2 = y_ * math.cos(r) - z_ * math.sin(r)
        z2 = y_ * math.sin(r) + z_ * math.cos(r) + Lr
        # seat frame (x right, y forward) -> world
        wx = sx + c[0] * cy - y2 * sn
        wy = sy + c[0] * sn + y2 * cy
        return p, (wx, wy, SEAT_Z * scale + z2)   # (BAR_Z, SEAT_Z: this swing kind's own)

    cache = {}

    def start_state(actor):
        key = id(actor._sim)
        if key not in cache:
            cache.clear()
            w = actor.world(t1)
            cache[key] = (dict(w["pose"]), (w["loc"][0], w["loc"][1], w["loc"][2] + th))
        return cache[key]

    @a.layer
    def _swing(actor, tt):
        if not going and tt <= t1:
            if tt <= t:
                return {}
            u = math.sin(math.pi * (tt - t) / (t1 - t) * 0.5) ** 2       # anticipation: squash, arms start up
            return {"root.squash": 0.1 * u, "arms.swing": 40.0 * u, "arms.raise": 14.0 * u, "torso.pitch": 8.0 * u}
        p, c = seated(max(tt, t2))
        sq = 0.0
        if not going and tt < t2:
            p0, c0 = start_state(actor)
            u = (tt - t1) / (t2 - t1)
            e = _smooth(u)
            y0 = p0["root.yaw"]
            p = {k_: p0.get(k_, 0.0) + (p[k_] - p0.get(k_, 0.0)) * e for k_ in p}
            p["root.yaw"] = y0 + (((syaw - y0 + 180) % 360) - 180) * e
            eh = 0.7 * u + 0.3 * u * u if push == "forward" else e        # flies on into the swing, no stop on the way
            c = tuple(c0[i] + (c[i] - c0[i]) * (eh if i < 2 else e) for i in range(3))
            c = (c[0], c[1], c[2] + up * 4 * u * (1 - u))
            sq = 0.1 * (1 - u) - 0.06 * math.sin(math.pi * u)
        elif not going and tt < t2 + 0.4:
            u = (tt - t2) / 0.4
            sq = 0.12 * math.exp(-5 * u) * math.cos(8 * u) * (1 - u)
        if tuck and not going and tt < t2 + tuck[4]:
            p0 = start_state(actor)[0]
            grip_ = seated(max(tt, t2))[0]
            ui, uo = _smooth((tt - t1) / (0.45 * (t2 - t1))), _smooth((tt - t2 - tuck[3]) / (tuck[4] - tuck[3]))
            for g_ in ("larm", "rarm"):
                for ch_, v_ in (("swing", tuck[0]), ("raise", tuck[1]), ("elbow", tuck[2])):
                    k_ = g_ + "." + ch_
                    b_ = p0.get(k_, 0.0) + (v_ - p0.get(k_, 0.0)) * ui
                    p[k_] = b_ + (grip_[k_] - b_) * uo
        p["root.x"], p["root.y"], p["root.z"] = c[0], c[1], c[2] - th
        p["root.ground"], p["root.pivot"] = 0.0, 0.0
        out = {k_: v - actor._raw(k_, tt) for k_, v in p.items()}
        if abs(sq) > 1e-4:
            out["root.squash"] = sq
        return out

    if tail:                                          # (the tail rises with the hop)
        a.tail_up = lambda tt: tail * (1.0 if going else _smooth((tt - t1) / max(0.05, t2 - t1)))
    if not going:
        a.event(t1, "takeoff")
        a.event(t2, "sit")
    a._swing = dict(theta=theta, grip=grip, half=half_prop, t_sit=max(0.0, t2), seat=(sx, sy, syaw), scale=scale, kind=kind)
    return a._swing


def seat_path(info, dur, fps=24, bar=None):
    """Per-frame keys (t, x, y, yaw, z, pitch) of a swing_seat_* prop that follows theta(t)."""
    sx, sy, syaw = info["seat"]
    z = KINDS[info.get("kind") or "swing_set"]["bar"] * info.get("scale", 1.0)
    n = int(math.ceil((dur + 0.2) * fps)) + 1
    return [(i / fps, sx, sy, syaw, z, info["theta"](i / fps)) for i in range(n)]
