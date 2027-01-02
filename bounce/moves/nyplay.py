"""New Year special: bodies with real weight (opt-in verbs, nothing here runs for other films).

  {"who", "do": "plant", "at", "until", "feet": [[t, side, right, ahead[, dur, lift]], ...], "hips": [[t, right, up, ahead], ...],
   "jumps": [[take-off, landing, height, tuck], ...], "yaw": [[t, deg], ...], "lift": [[t, studs], ...], "z": floor, "width": 1.0}
        The feet stand where they are and do not slide, whatever the body does: the hips stay over them (moved by "hips"), the legs are solved
        from hip to ankle with a bending knee. feet = a step: that foot (side -1 left, 1 right) goes to (right, ahead) of its own resting place,
        arriving at t, in an arc "lift" high (default 0.22) that takes "dur" (0.24 s). "up" < 0 = knees bent. jumps: both feet leave the ground
        at the first time and land at the second, the body flies a parabola of that height, the knees pulled up by tuck (0..1); getting ready and
        landing softly are added. yaw: the whole friend turns (in the air or on small steps). stone: [radius, height] = the round stone foot
        of the clock: a foot that stands on it stands higher. lift: he flies (Wobi): hips and feet go up together.
        All places are in the friend's own frame as he stands at the start of the beat.
  {"who", "do": "reach_for", "at", "until", "l": [[t, x, y, z], ...], "r": [...], "ease": 0.2, "on": true}
        that hand goes to the world point and stays on it (sledplay.hold_on), through everything the body does. Put it after "plant".
  {"who", "do": "neck", "keys": [[t, studs], ...]}        the neck grows by so many studs (Tali); the renderer draws it (blender/kids_neck.py)
  {"who", "do": "wink_hold", "at", "side": "l" | "r", "dur": 0.45}      one eye shuts quickly, stays shut, opens; the cheek comes up, the other eye stays wide open"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
import anim  # noqa: E402
import sledplay as SLP  # noqa: E402

VERBS = ("plant", "reach_for", "neck", "wink_hold")
G = 30.0                                     # only used to tell a jump's natural length


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def leg_to(avatar, side, g, foot_pitch=0.0):
    """leg channels (torso axes) that bring the ankle to g, measured from the hip; the knee bends forward -> (channels, studs left open)"""
    name = "Right Leg" if side > 0 else "Left Leg"
    seg = anim.limb_geo(avatar)[name]
    want = math.sqrt(sum(v * v for v in g)) or 1e-6
    ln = lambda k: math.sqrt(sum(v * v for v in anim.limb_point(seg, seg["end"], k)))      # noqa: E731
    lo, hi = 0.0, 125.0
    if want >= ln(0.0):
        k = 0.0
    elif want <= ln(hi):
        k = hi
    else:
        for _ in range(26):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if ln(m) > want else (lo, m)
        k = (lo + hi) / 2
    h = anim.limb_point(seg, seg["end"], k)
    r = ln(k)
    q = [v * r / want for v in g]
    R = math.hypot(h[1], h[2])                 # "XZY", twist 0: first the swing about x, then the raise about y
    c = max(-1.0, min(1.0, q[1] / R))
    base = math.atan2(-h[2], h[1])              # y of Rx(s) h = h1 cos s - h2 sin s = R cos(s - base)
    best = None
    for s in (base + math.acos(c), base - math.acos(c)):
        s = (s + math.pi) % (2 * math.pi) - math.pi
        v = anim._mv(anim._rx(s), h)
        a = math.atan2(q[0], q[2]) - math.atan2(v[0], v[2])
        a = (a + math.pi) % (2 * math.pi) - math.pi
        if best is None or abs(a) + 0.3 * abs(s) < best[0]:
            best = (abs(a) + 0.3 * abs(s), s, a)
    _c, s, a = best
    p = "rleg" if side > 0 else "lleg"
    return {p + ".swing": math.degrees(s), p + ".raise": math.degrees(-a if side > 0 else a), p + ".twist": 0.0, p + ".knee": k}, abs(want - r), s


def _tr(keys, i, d=0.0):
    ks = [(float(k[0]), float(k[i]) if len(k) > i else d) for k in keys]
    return SLP._track(ks) if ks else (lambda t: d)


def plant(a, t0, t1, feet=(), hips=(), jumps=(), yaw=(), lift=(), z=0.0, width=1.0, ahead=0.0, stone=None):
    av = a.avatar
    B = anim.body_nums(av)
    _c, parts, th = anim.body_shape(av)
    geo = anim.limb_geo(av)
    hz = {s: parts["Right Leg" if s > 0 else "Left Leg"][0] for s in (-1, 1)}            # hip pivots from the torso pivot
    an = {s: geo["Right Leg" if s > 0 else "Left Leg"]["end"] for s in (-1, 1)}
    hip0 = th + hz[1][2]                                                                     # height of the hips standing
    home = {s: (hz[s][0] * width + an[s][0], hz[s][1] + an[s][1] + ahead) for s in (-1, 1)}
    ank = hip0 + an[1][2]
    x0, y0, yaw0 = a.value("root.x", t0), a.value("root.y", t0), a.value("root.yaw", t0)
    hx, hu, ha = (_tr(hips, i) for i in (1, 2, 3))
    yw = _tr(yaw, 1) if yaw else (lambda t: 0.0)
    fl = _tr(lift, 1) if lift else (lambda t: 0.0)
    steps = {s: sorted([list(f) for f in feet if f[1] == s], key=lambda f: f[0]) for s in (-1, 1)}
    memo = a._plant = dict(open=[], jumps=list(jumps))

    def foot(s, t):
        """(right, ahead, up, turn) of the ankle from its home, in the frame of the start; a stepping foot takes the turn of the body with it"""
        x = y = up = tu = 0.0
        for f in steps[s]:
            t_, _sd, fx, fy = f[:4]
            d = f[4] if len(f) > 4 else 0.24
            h = f[5] if len(f) > 5 else 0.22
            if t >= t_:
                x, y, tu = fx, fy, yw(t_)
            elif t > t_ - d:
                u = (t - t_ + d) / d
                x, y, up = x + (fx - x) * _s(u), y + (fy - y) * _s(u), h * math.sin(math.pi * u) ** 1.2
                tu += (yw(t_) - tu) * _s(u)
                break
            else:
                break
        if not steps[s]:
            return x, y, up, yw(t)
        for j in jumps:                                                                      # in the air the feet turn with him
            if j[0] < t <= j[1]:
                tu = yw(t)
            elif t > j[1] and j[1] >= max([f[0] for f in steps[s] if f[0] <= t] or [-9.0]):
                tu = yw(j[1])
        return x, y, up, tu

    def fly(t):
        """(height of the jump, tuck, extra knee bend)"""
        h = tuck = dip = 0.0
        for j in jumps:
            ta, tb, H = j[:3]
            tk = j[3] if len(j) > 3 else 0.35
            k = min(1.0, 0.35 + 0.5 * H)
            if ta < t < tb:
                u = (t - ta) / (tb - ta)
                h += 4 * H * u * (1 - u)
                tuck += tk * math.sin(math.pi * u) ** 1.5
            dip += 0.30 * k * (_s((t - ta + 0.20) / 0.13) * (1 - _s((t - ta + 0.07) / 0.07)))       # getting ready
            dip += 0.26 * k * (_s((t - tb + 0.005) / 0.07) * (1 - _s((t - tb - 0.10) / 0.24)))       # a soft landing
        return h, tuck, dip

    def _plant(actor, t, p):
        if t < t0 - 1e-6 or t > t1 + 1e-6:
            return
        h, tuck, dip = fly(t)
        dy, up = yw(t), fl(t)
        a0, a1 = math.radians(yaw0), math.radians(yaw0 + dy)
        p["root.yaw"] = yaw0 + dy + (p["root.yaw"] - a.value("root.yaw", t))
        a1 = math.radians(p["root.yaw"])
        eul = anim.joint_eulers(p)
        T = anim._euler(eul["Torso"])
        mid = anim._mv(T, (0.0, 0.0, hz[1][2]))                                              # the middle between the hips
        sq = 1.0 - p.get("root.squash", 0.0)
        # where the hips should be (start frame): over the two feet + "hips"
        F = {s: foot(s, t) for s in (-1, 1)}
        mx, my = (F[-1][0] + F[1][0]) / 2 + hx(t), (F[-1][1] + F[1][1]) / 2 + ha(t) + hz[1][1]
        hipz = hip0 + hu(t) - dip * B["leg"] / max(0.6, 1.0)
        # the longest leg decides how high the hips can be
        c, s_ = math.cos(a1 - a0), math.sin(a1 - a0)
        tgt = {}
        for s in (-1, 1):
            fx, fy, fu, ft = F[s]
            bx, by = home[s]
            if ft:                                                                           # turning: the feet turn with him
                c1, s1 = math.cos(math.radians(ft)), math.sin(math.radians(ft))
                bx, by = bx * c1 - by * s1, bx * s1 + by * c1
            zs = 0.0
            if stone:                                                                        # [radius, height]: a round stone foot round the middle of the set
                wx, wy = x0 + (fx + bx) * math.cos(a0) - (fy + by) * math.sin(a0), y0 + (fx + bx) * math.sin(a0) + (fy + by) * math.cos(a0)
                r_ = math.hypot(wx, wy)
                zs = stone[1] * (max(0.0, min(1.0, (stone[0] + 0.25 - r_) / 0.4)) if fu > 0.01 else 1.0 if r_ < stone[0] else 0.0)
            tgt[s] = (fx + bx, fy + by, ank + fu + zs + tuck * 0.55 * B["leg"])
        up_ = min(tgt[-1][2], tgt[1][2]) - ank - tuck * 0.55 * B["leg"] - min(F[-1][2], F[1][2]) if stone else 0.0
        hipz += up_ + (0.35 * abs(tgt[-1][2] - tgt[1][2]) if stone and not (F[-1][2] or F[1][2]) else 0.0)
        for _ in range(8):                                                                   # the hips never further from a foot than its leg can go
            for s in (-1, 1):
                hp = anim._mv(T, hz[s])
                q = (mx + (hp[0] - mid[0]) * c - (hp[1] - mid[1]) * s_, my + (hp[0] - mid[0]) * s_ + (hp[1] - mid[1]) * c)
                ax, ay = tgt[s][0] - q[0], tgt[s][1] - q[1]
                d_, most = math.hypot(ax, ay), 0.72 * math.sqrt(sum(v * v for v in an[s]))
                if d_ > most:
                    mx, my = mx + ax * (1 - most / d_), my + ay * (1 - most / d_)
        for _ in range(3):
            for s in (-1, 1):
                hp = anim._mv(T, hz[s])
                q = (mx + (hp[0] - mid[0]) * c - (hp[1] - mid[1]) * s_, my + (hp[0] - mid[0]) * s_ + (hp[1] - mid[1]) * c)
                d2 = (tgt[s][0] - q[0]) ** 2 + (tgt[s][1] - q[1]) ** 2
                L = 0.999 * math.sqrt(sum(v * v for v in an[s]))
                low = tgt[s][2] + math.sqrt(max(0.0, (0.50 * L) ** 2 - d2)) - (hp[2] - mid[2])         # a knee bends only so far
                hipz = max(hipz, low)
                top = tgt[s][2] + math.sqrt(max(0.05, L * L - d2)) - (hp[2] - mid[2])
                hipz = min(hipz, top)
        ox, oy = mx - (mid[0] * c - mid[1] * s_), my - (mid[0] * s_ + mid[1] * c)            # root in the start frame
        oz = hipz - mid[2] - th
        worst = 0.0
        for s in (-1, 1):
            hp = anim._mv(T, hz[s])
            w = (tgt[s][0] - ox, tgt[s][1] - oy, tgt[s][2] - oz - th)
            r = (w[0] * c + w[1] * s_, -w[0] * s_ + w[1] * c, w[2])
            r = tuple(r[i] - hp[i] for i in range(3))
            ch, gap, sw = leg_to(av, s, anim._mv(tuple(zip(*T)), r))
            worst = max(worst, gap)
            pre = "rleg" if s > 0 else "lleg"
            p.update(ch)
            # the sole lies flat: undo thigh, knee and the body's pitch; in the air the toes hang a little
            fa = ch[pre + ".swing"] - p["torso.pitch"] - ch[pre + ".knee"]
            p[pre + ".foot"] = fa * (1 - 0.5 * min(1, tuck)) + 14 * min(1.0, tuck * 2)      # + = toes down
        memo["open"].append((t, worst))
        p["root.pivot"], p["root.ground"] = 0.0, 0.0
        p["root.x"] = x0 + ox * math.cos(a0) - oy * math.sin(a0)
        p["root.y"] = y0 + ox * math.sin(a0) + oy * math.cos(a0)
        p["root.z"] = z + up + h + oz + (0.0 if sq == 1.0 else 0.0)
    a.post.append(_plant)
    if stone:
        a.floor_fn = lambda t: stone[1] if math.hypot(a.value("root.x", t), a.value("root.y", t)) < stone[0] else 0.0
    if z:
        a.floor_fn = lambda t, z_=z: z_


def neck(a, keys):
    ks = [(float(k[0]), float(k[1])) for k in keys]
    f = SLP._track(ks)
    a._neck = f
    n = int(max(k[0] for k in ks) * 24) + 2
    last = None
    for i in range(n + 1):                                                                     # one short ramp a frame: the eased curve itself
        v = round(f(i / 24.0), 4)
        if v != last:
            a.shape(max(0.0, (i - 1) / 24.0), "neck", v, 1 / 24.0 if i else 0.0)
        last = v


def wink_hold(a, t, side="l", dur=0.45):
    import acting as AC
    act = AC.get(a)
    act.no_blink.append((t - 0.35, t + dur + 0.35))
    act.wink(t, side, dur)


def verb(S, b, a, d, t, at, actors, dur):
    v = d["do"]
    t1 = at(d["until"]) if "until" in d else dur + 1.0
    at0, at = at, lambda q: float(q) if isinstance(q, (int, float)) else at0(q)      # noqa: E731     plain seconds may lie before the cut (a jump that is under way in the first picture)
    K = lambda ks: [[at(k[0])] + list(k[1:]) for k in ks]      # noqa: E731
    if v == "plant":
        plant(a, -1.0 if t < 0.1 else t, t1, K(d.get("feet", ())), K(d.get("hips", ())), [[at(j[0]), at(j[1])] + list(j[2:]) for j in d.get("jumps", ())], K(d.get("yaw", ())), K(d.get("lift", ())), d.get("z", 0.0), d.get("width", 1.0), d.get("ahead", 0.0), d.get("stone"))
        if d.get("air"):
            a.feet_off = getattr(a, "feet_off", []) + [(-1.0, t1)]
    elif v == "reach_for":
        def way(ks):
            if not ks:
                return None
            ks = [[at(k[0]), *k[1:]] for k in ks]
            fs = [SLP._track([(k[0], k[i]) for k in ks]) if len(ks) > 1 else (lambda tt, v_=ks[0][i]: v_) for i in (1, 2, 3)]
            return lambda tt: tuple(f(tt) for f in fs)
        anim.arm_free(a, t - 0.1, t1 + 0.1)
        SLP.hold_on(a, t, t1, left=way(d.get("l")), right=way(d.get("r")), ease=d.get("ease", 0.2), ease_out=d.get("ease_out", 0.2), tw=d.get("tw", 0.0), front=d.get("front", True), on=bool(d.get("on")))
    elif v == "neck":
        neck(a, K(d["keys"]))
    elif v == "wink_hold":
        wink_hold(a, t, d.get("side", "l"), d.get("dur", 0.45))
