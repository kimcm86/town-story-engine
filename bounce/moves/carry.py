"""PIGGYBACK (2026-12-23, opt-in): one friend carries another on the back.

    piggyback(carrier, rider, t, scene=None, on=False) -> time the rider sits
        t..t+0.2 the rider crouches behind the carrier, hops (0.36 s) onto the back; the carrier gives in the
        knees, leans forward and holds the rider's legs. From then on the rider follows the carrier's back in
        every frame (walk, run, turn, jump), so the carrier can use any other verb. on=True: already riding at t.

Every place comes from the two bodies' own numbers (core/joints.py body(), avatar.json boxes): the rider's belly
sits high on the carrier's back (the chin a quarter under the top of the carrier's head: lower, a big head hides
the rider), the legs come forward over the shoulders, the rider's hands go to the back of the carrier's head,
the carrier's hands to the rider's feet. It lasts to the end of
the beat (no climbing down yet).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
import anim  # noqa: E402
import joints  # noqa: E402

HOP = 0.36            # s in the air on the way up
READY = 0.2           # s crouch before the hop
LEAN = 12.0           # deg the carrier leans forward under the load
RIDER_LEAN = 8.0      # deg the rider leans onto the carrier's back, on top of the carrier's own lean
SEAT = 0.34           # the rider's hips: at least this far from the carrier's hip to the shoulder
SEAT_TOP = 0.3        # ... and at most this far above the carrier's shoulders (x the carrier's size)
HIGH_IN = 0.02        # plan "high": true (a hug picture): the rider's chin just over the carrier's head, mouth in view
HIGH_TOP = 1.6        # ... with the hips up to this far above the carrier's shoulders
HEAD_IN = 0.25        # the rider's chin: this share of the carrier's head height under its top
KNEE = 38.0           # the rider's knees
ARMS = ("swing", "raise", "twist", "elbow")


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _point(avatar, part, key, pose):
    """A limb point ("tip" = fist or sole, "mid" = elbow or knee) in the friend's own space for a pose."""
    _c, parts, th = anim.body_shape(avatar)
    seg = anim.limb_geo(avatar)[part]
    p = {c: 0.0 for c in anim.ALL}
    p.update(pose)
    eul = anim.joint_eulers(p)
    T = anim._euler(eul["Torso"])
    M = anim._mm(T, anim.joint_matrix(part, eul[part]))
    pw = anim._mv(T, parts[part][0])
    g = {"Left Arm": "larm.elbow", "Right Arm": "rarm.elbow", "Left Leg": "lleg.knee", "Right Leg": "rleg.knee"}[part]
    v = anim._mv(M, anim.limb_point(seg, seg[key], p[g]))
    return (v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th)


def _reach(avatar, side, point, base, rest, lim):
    """Arm channels that bring the fist closest to `point` (own space) on top of the pose `base`."""
    arm = "rarm" if side > 0 else "larm"
    part = "Right Arm" if side > 0 else "Left Arm"

    def cost(q):
        f = _point(avatar, part, "tip", dict(base, **{arm + "." + k: q[i] for i, k in enumerate(ARMS)}))
        d = math.sqrt(sum((f[i] - point[i]) ** 2 for i in range(3)))
        return d + 0.0012 * sum(abs(q[i] - rest[i]) for i in range(4)), d
    best = None
    grid = [[lo + (hi - lo) * k / 3.0 for k in range(4)] for lo, hi in lim]
    for sw in grid[0]:
        for ra in grid[1]:
            for tw in grid[2]:
                for el in grid[3]:
                    c = cost((sw, ra, tw, el))
                    if best is None or c[0] < best[0][0]:
                        best = (c, [sw, ra, tw, el])
    step = 10.0
    while step > 0.9:
        moved = False
        for i in range(4):
            for sg in (1, -1):
                q = list(best[1])
                q[i] = max(lim[i][0], min(lim[i][1], q[i] + sg * step))
                c = cost(q)
                if c[0] < best[0][0] - 1e-6:
                    best, moved = (c, q), True
        if not moved:
            step /= 2
    return best[0][1], {arm + "." + k: best[1][i] for i, k in enumerate(ARMS)}


def _torso(pitch):
    p = {c: 0.0 for c in anim.ALL}
    p["torso.pitch"] = pitch
    return anim._euler(anim.joint_eulers(p)["Torso"])


def fit(carrier_av, rider_av, high=False):
    """The numbers of the pair: dict(vc= seat point on the carrier's back (torso frame, from the torso pivot),
    vr = the rider's belly point (same, rider), rider= the rider's pose on the back, carrier= the carrier's arms,
    left=(rider hand to shoulder, carrier hand to knee) distances that stay open, in studs)."""
    Bc, Br = anim.body_nums(carrier_av), anim.body_nums(rider_av)
    kc, kr = getattr(carrier_av, "size", 1.0), getattr(rider_av, "size", 1.0)
    tc = joints.avatar_data(carrier_av)["boxes"]["Torso"]
    tr = joints.avatar_data(rider_av)["boxes"]["Torso"]
    thc, thr = 3.0 * kc, 3.0 * kr
    hc = joints.avatar_data(carrier_av)["boxes"]["Head"]
    hr = joints.avatar_data(rider_av)["boxes"]["Head"]
    back = max(tc[0][1] * kc, -1.3 * Bc["torso_half"])                 # the back, not the tail
    back = min(back, 0.75 * hc[0][1] * kc)                             # ... and clear of the back of the big head
    belly = min(tr[1][1] * kr, 1.3 * Br["torso_half"]) * 0.75
    # how high: the heads are as wide as the bodies are long, so a rider at waist height hides behind the
    # carrier's head. The rider's chin comes to a quarter under the top of the carrier's head, the hips at most
    # SEAT_TOP above the carrier's shoulders.
    top = hc[1][2] * kc - (HIGH_IN if high else HEAD_IN) * (hc[1][2] - hc[0][2]) * kc
    hip = min(top - hr[0][2] * kr + Br["hip_z"], Bc["sh_z"] + (HIGH_TOP if high else SEAT_TOP) * kc)
    hip = max(hip, Bc["hip_z"] + SEAT * (Bc["sh_z"] - Bc["hip_z"]))
    vc = (0.0, back, hip - thc)
    vr = (0.0, belly, Br["hip_z"] + 0.15 * (Br["sh_z"] - Br["hip_z"]) - thr)
    # the rider's legs come forward over the carrier's shoulders
    thigh = Br["hip_z"] - Br["knee_z"]
    out = math.degrees(math.asin(max(0.0, min(0.77, (0.9 * Bc["sh_x"] - Br["hip_x"]) / max(0.2, 2.2 * thigh)))))
    rider = {"torso.pitch": LEAN + RIDER_LEAN, "lleg.swing": 86.0, "rleg.swing": 86.0, "lleg.raise": out, "rleg.raise": out,
             "lleg.knee": KNEE, "rleg.knee": KNEE, "head.nod": -(LEAN + RIDER_LEAN) * 0.7}
    carrier = {"torso.pitch": LEAN}
    Tc, Tr = _torso(LEAN), _torso(LEAN + RIDER_LEAN)
    a_c = anim._mv(Tc, vc)                                             # seat point, carrier space (z from thc)
    b_r = anim._mv(Tr, vr)

    def to_rider(q):                                                   # carrier space -> rider space
        return (q[0], q[1] - a_c[1] + b_r[1], q[2] - (a_c[2] + thc) + (b_r[2] + thr))

    def to_carrier(q):
        return (q[0], q[1] + a_c[1] - b_r[1], q[2] + (a_c[2] + thc) - (b_r[2] + thr))
    left = [0.0, 0.0]
    for side, arm, leg in ((1, "Right Arm", "Right Leg"), (-1, "Left Arm", "Left Leg")):
        sh = anim._mv(Tc, (side * 0.5 * Bc["torso_half"], 0.5 * hc[0][1] * kc, 0.6 * hc[1][2] * kc + 0.4 * Bc["head_z"] - thc))
        if high:                                                       # both hands on top of the carrier's head,
            sh = anim._mv(Tc, (side * 0.45 * Bc["head_half"], 0.15 * hc[1][1] * kc, hc[1][2] * kc - thc))   # in view
        tgt = to_rider((sh[0], sh[1], sh[2] + thc))                    # on the back of the carrier's head, each side
        d, ch = _reach(rider_av, side, tgt, rider, (80.0, 10.0, 10.0, 30.0), ((40, 110), (0, 40), (-30, 50), (5, 80)))
        rider.update(ch)
        left[0] = max(left[0], d)
        foot = to_carrier(_point(rider_av, leg, "tip", rider))        # the hand holds the rider's foot or shin where
        hold = (side * max(abs(foot[0]), 0.9 * Bc["sh_x"]), max(foot[1], 0.6 * back), foot[2])   # it comes
        d, ch = _reach(carrier_av, side, hold, carrier, (30.0, 20.0, 0.0, 90.0),    # over the carrier's shoulder
                       ((-40, 95), (0, 50), (-50, 60), (20, 105)))     # (higher, the shoulder skin creases)
        carrier.update(ch)
        left[1] = max(left[1], d)
    return dict(vc=vc, vr=vr, rider=rider, carrier=carrier, left=tuple(left), thc=thc, thr=thr)


def piggyback(carrier, rider, t, scene=None, on=False, hold=True, high=False):
    F_ = fit(carrier.avatar, rider.avatar, high)
    t0 = -1.0 if on else t + READY
    t1 = -1.0 if on else t0 + HOP
    vc, vr, thc, thr = F_["vc"], F_["vr"], F_["thc"], F_["thr"]
    carrier._carries = dict(rider=rider.name, t=t1, fit=F_)
    rider._rides = dict(carrier=carrier.name, t=t1)

    def seat_world(tt):
        """The rider's root (x, y, z, yaw deg) and torso pitch on the carrier's back at tt."""
        w = carrier.world(tt)
        Tc = anim._euler(w["eul"]["Torso"])
        q = anim._mv(Tc, vc)
        pitch = w["pose"]["torso.pitch"] + RIDER_LEAN
        b = anim._mv(_torso(pitch), vr)
        lx, ly, lz = q[0] - b[0], q[1] - b[1], q[2] + thc - b[2] - thr
        c, s = math.cos(w["yaw"]), math.sin(w["yaw"])
        return (w["loc"][0] + lx * c - ly * s, w["loc"][1] + lx * s + ly * c, w["loc"][2] + lz,
                math.degrees(w["yaw"]), pitch)

    def _ride(actor, tt, out):
        if tt <= t0 and not on:
            if tt > t:                                             # ready: knees give, arms come up
                u = _smooth((tt - t) / READY)
                for g in ("lleg", "rleg"):
                    out[g + ".swing"] += 22 * u
                    out[g + ".knee"] += 44 * u
                    out[g + ".foot"] -= 22 * u
                out["arms.swing"] = out.get("arms.swing", 0.0)
                out["larm.swing"] += 40 * u
                out["rarm.swing"] += 40 * u
            return
        x, y, z, yaw, pitch = seat_world(tt)
        w = 1.0 if on else _smooth((tt - t0) / HOP)
        tgt = dict(F_["rider"])
        tgt["torso.pitch"] = pitch
        tgt["head.nod"] = -pitch * 0.7 + out.get("head.nod", 0.0) * 0.5
        keep = ("head.turn", "head.tilt")
        if w < 1.0:
            eul = anim.joint_eulers(out)
            zs = out["root.z"] - anim.lowest_point(eul, actor.avatar, anim.bends(out))
            u = (tt - t0) / HOP
            arc = 0.7 * getattr(actor, "size", 1.0) * 4 * u * (1 - u)
            for c in anim.ALL:
                if c.startswith("root.") or c in keep:
                    continue
                out[c] = out[c] * (1 - w) + tgt.get(c, 0.0) * w
            y0 = out["root.yaw"]
            out["root.yaw"] = y0 + (((yaw - y0 + 180) % 360) - 180) * w
            out["root.x"] += (x - out["root.x"]) * w
            out["root.y"] += (y - out["root.y"]) * w
            out["root.z"] = zs + (z - zs) * w + arc
        else:
            for c in anim.ALL:
                if c.startswith("root.") or c in keep:
                    continue
                out[c] = tgt.get(c, 0.0)
            out["root.x"], out["root.y"], out["root.z"], out["root.yaw"] = x, y, z, yaw
        out["root.ground"], out["root.pivot"], out["root.squash"] = 0.0, 0.0, 0.0

    def _carry(actor, tt, out):
        if tt <= t0 and not on:
            return
        w = 1.0 if on else _smooth((tt - t0 - 0.5 * HOP) / (0.5 * HOP + 0.1))     # takes the load as the rider lands
        for c, v in F_["carrier"].items():
            if c != "torso.pitch" and hold:                            # hold=False: the carrier's arms stay free
                out[c] = out[c] * (1 - w) + v * w
        # standing: the lean turns about the hips (the torso's own pivot is at the chest), legs plumb, feet where
        # they were. A smooth walk or run does the same itself (flow._legs), so this fades out where one is on.
        wr, legs = 0.0, 1.0
        for f0, f1, moving, through in getattr(actor, "_flow_wins", ()):
            if tt < f0 - 1e-9 or (tt > f1 + 0.9 and not through):
                continue
            k, legs = 1.0, 0.0                                         # (inside, the walk places the legs)
            if not moving:
                k *= _smooth((tt - f0) / 0.2)
            if not through:
                k *= 1.0 - _smooth((tt - (f1 + 0.5)) / 0.4)
            wr = max(wr, k)
        ws = 1.0 - wr
        if ws > 1e-4:
            T = anim._euler(anim.joint_eulers(out)["Torso"])
            m = anim._mv(T, (0.0, 0.0, hip_c))
            yw = math.radians(out["root.yaw"])
            out["root.x"] -= ws * (m[0] * math.cos(yw) - m[1] * math.sin(yw))
            out["root.y"] -= ws * (m[0] * math.sin(yw) + m[1] * math.cos(yw))
            out["lleg.swing"] += legs * out["torso.pitch"]
            out["rleg.swing"] += legs * out["torso.pitch"]
        if not on:
            k = math.exp(-5.0 * max(0.0, tt - t1)) * _smooth((tt - t1 + 0.04) / 0.08) * (1.0 if tt > t1 - 0.04 else 0.0)
            out["root.squash"] = out.get("root.squash", 0.0) + 0.07 * k   # the weight arrives
    hip_c = anim.body_nums(carrier.avatar)["hip_z"] - thc             # the hips from the torso pivot

    @carrier.layer
    def _lean(actor, tt):                                             # a layer: a walk's planted feet see it
        if tt <= t0 and not on:
            return {}
        w = 1.0 if on else _smooth((tt - t0 - 0.5 * HOP) / (0.5 * HOP + 0.1))
        return {"torso.pitch": LEAN * w, "head.nod": -0.6 * LEAN * w}
    rider.post.append(_ride)
    carrier.post.append(_carry)
    anim.arm_free(rider, t0)
    if not on:
        rider.event(t0, "takeoff")
        rider.event(t1, "sit")
        if scene is not None:
            scene.effect(t1, "sfx", name="hit_soft_light", gain=0.45)
    return max(0.0, t1)
