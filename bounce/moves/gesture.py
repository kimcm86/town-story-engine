"""Acting verbs for the kids friends: staged emotions and small gestures (opt-in, STORY_PIPELINE 8 "Acting kit").

Faces, lids and eye direction live in core/acting.py; this file keys the body and tells acting.py when each part
of the face starts. Every emotion grows in steps over about 0.7 s: lids -> eyes / brows -> mouth -> body.

    surprise   lids dip -> eyes wide, brows up -> body leans in -> mouth opens, hands come up
    resolve    hands open wide -> fists in front -> crouch -> ready (use before a run or a jump)
    worry      inner brows up -> lids -> small frown -> head down and tilted, hands together
    shy        eyes look away -> half lids, closed smile -> head turns and tilts, hands behind, a slow sway
    relief     eyes shut for a breath, shoulders sink -> soft open eyes and smile -> stands up again
    cheek / hands_together / hug_turn / reach / arm_around / lean_in / present   gestures
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
import acting as AC  # noqa: E402
import act as A  # noqa: E402

LC = A.P["leg_comp"]
VERBS = ("look_at", "blink", "eyes_open", "chew", "wink", "lids", "focus", "surprise", "resolve", "worry", "shy", "relief", "cheek",
         "hands_together", "hug_turn", "reach", "arm_around", "side_hug", "lean_in", "present", "sway", "squeeze")
QUIET = ("sway", "squeeze", "face", "look_at", "blink", "eyes_open", "chew", "wink", "lids", "focus", "alive", "hide", "show", "sfx", "climb", "look")


def _pitch(p):
    return {"torso.pitch": p, "lleg.swing": p * LC, "rleg.swing": p * LC}


def _release(a, t, pose, dur=0.35):
    a.move(t, dur, {c: 0.0 for c in pose})


def _squash(a, t0, t1, amt, ramp=0.16):
    """A soft squash (the body sinks a little and widens) from t0 to t1."""
    @a.layer
    def _sq(actor, t):
        k = AC._ss((t - t0) / ramp) * (1 - AC._ss((t - t1) / (ramp * 1.5)))
        return {"root.squash": amt * k} if k > 0 else {}


_AIM = {}


def _hand_at(avatar, side, sw, ra, tw=0.0):
    """Fist point in the friend's own space (x right, y forward, z up from the feet) for an arm pose."""
    import anim
    info = AC.avatar_info(avatar)
    p = {c: 0.0 for c in anim.ALL}
    arm = "rarm" if side > 0 else "larm"
    p[arm + ".swing"], p[arm + ".raise"], p[arm + ".twist"] = sw, ra, tw
    nm = "Right Arm" if side > 0 else "Left Arm"
    M = anim.joint_matrix(nm, anim.joint_eulers(p)[nm])
    ap, fp = list(info["arm"]), list(info["fist"])
    ap[0], fp[0] = side * abs(ap[0]), side * abs(fp[0])
    v = anim.mat_vec(M, tuple(fp[i] - ap[i] for i in range(3)))
    return tuple(ap[i] + v[i] for i in range(3))


def _aim(a, side, point):
    """{arm.swing, arm.raise, arm.twist} that brings the fist of that arm closest to `point` (the friend's own
    space, studs at scale 1). The friends' arms are short and rigid, so this is a search, not a formula."""
    key = (a.avatar, side, tuple(round(v, 2) for v in point))
    if key not in _AIM:
        best = None
        for sw in range(-30, 171, 6):
            for ra in range(-30, 91, 6):
                for tw in range(-72, 73, 6):
                    h = _hand_at(a.avatar, side, sw, ra, tw)
                    d = sum((h[i] - point[i]) ** 2 for i in range(3)) + 2e-5 * (abs(sw) + 2 * abs(ra) + abs(tw))
                    if best is None or d < best[0]:
                        best = (d, sw, ra, tw)
        _AIM[key] = best[1:]
    arm = "rarm" if side > 0 else "larm"
    return {arm + ".swing": float(_AIM[key][0]), arm + ".raise": float(_AIM[key][1]), arm + ".twist": float(_AIM[key][2])}


def _head_box(a):
    import json
    import joints
    p = joints.avatar_file(a.avatar)
    try:
        return json.load(open(p))["boxes"]["Head"]
    except Exception:
        return [[-1.2, -1.2, 2.5], [1.2, 1.5, 4.9]]


def _side_of(a, t, xy):
    """(+1 right / -1 left, angle to the friend's right in deg) of a world point."""
    ang = A._local_angle(a, t, xy)
    return (1 if ang >= 0 else -1), ang


# ------------------------------------------------------------------ staged emotions

GASP_READY = 0.17     # s: anticipation, about 4 frames at 24 fps (lesson: 3-5)
GASP_HOLD = 0.5       # s: the gasp pose stays at least 12 frames; "big": true (a story beat) = 24 frames


def surprise(a, t, face="surprise", amount=1.0, hold=GASP_HOLD, dip=0.55):
    """A gasp in four parts: ready (lids dip, a small pull back, GASP_READY) -> action (eyes wide, lean in, hands
    up: on the pose at t + 0.42) -> the pose stays `hold` seconds -> it settles. Returns the first moment a next
    face or pose may start (t + 0.42 + hold)."""
    act = AC.get(a)
    t_pose = t + 0.42
    if dip > 0:                                                     # (plan "dip": 0: no lid dip. On big eyes the
        act.squint(t, t + GASP_READY, dip)                          # dip reads as a glare.) 1. ready: the lids dip
    act.stage(t + GASP_READY, face, lid=0.0, brow=0.03, mouth=0.1, d=(0.1, 0.14, 0.15))   # 2. eyes wide, mouth
    act.no_blink.append((t - 0.25, t_pose + hold + 0.3))
    k = amount
    a.move(t, GASP_READY, dict(_pitch(-5 * k), **{"head.nod": 4 * k}))           # a small pull back, chin in
    a.move(t + GASP_READY, 0.2, dict(_pitch(9 * k), **{"head.nod": -4 * k}))     # 3. the body leans in, chin up
    a.move(t + GASP_READY + 0.05, 0.2, {"arms.raise": (30 * k, 30 * k), "arms.swing": (24 * k, 24 * k)})   # hands up
    a.move(t_pose + hold, 0.4, dict(_pitch(5 * k), **{"arms.raise": (16 * k, 16 * k), "arms.swing": (14 * k, 14 * k)}))
    return t_pose + hold


def resolve(a, t, face="determined", until=None):
    act = AC.get(a)
    import flow as _FLW
    jn = _FLW.jointed(a)
    a.move(t, 0.18, {"arms.raise": (58, 58), "arms.swing": (18, 18), "head.nod": -5})        # 1. hands open wide
    act.stage(t + 0.2, face, lid=0.0, brow=0.0, mouth=0.1)
    if jn:                                                                                    # 2. fists in front
        a.move(t + 0.24, 0.16, {"arms.raise": (8, 8), "arms.swing": (22, 22), "larm.elbow": 104, "rarm.elbow": 104})
        cr = dict(_pitch(13), **{"head.nod": -10})                                            # 3. the knees give
        cr.update({"lleg.swing": cr["lleg.swing"] + 15, "rleg.swing": cr["rleg.swing"] + 15, "lleg.knee": 30,
                   "rleg.knee": 30, "lleg.foot": -15, "rleg.foot": -15})
        a.move(t + 0.44, 0.18, cr)
    else:
        a.move(t + 0.24, 0.16, {"arms.raise": (6, 6), "arms.swing": (64, 64)})
        a.move(t + 0.44, 0.18, dict(_pitch(15), **{"head.nod": -11}))                         # 3. crouch
    end = until if until is not None else t + 1.6
    _squash(a, t + 0.44, end, 0.03 if jn else 0.07)
    if jn:                                                                                    # 4. ready to go
        a.move(t + 0.6, 0.16, {"larm.swing": 34, "rarm.swing": -26, "arms.raise": (8, 8), "larm.elbow": 84,
                               "rarm.elbow": 74})
    else:
        a.move(t + 0.6, 0.16, {"larm.swing": 42, "rarm.swing": -30, "arms.raise": (10, 10)})
    if until is not None:
        rel = dict(_pitch(0), **{"head.nod": 0, "larm.swing": 0, "rarm.swing": 0, "larm.raise": 0, "rarm.raise": 0})
        if jn:
            rel.update({c: 0 for c in ("larm.elbow", "rarm.elbow", "lleg.knee", "rleg.knee", "lleg.foot", "rleg.foot")})
        _release(a, until, rel)
    return t + 0.76


def worry(a, t, face="concern", hands=True, until=None):
    act = AC.get(a)
    act.stage(t, face, lid=0.14, brow=0.0, mouth=0.34, d=(0.16, 0.2, 0.24))     # brows first, then lids, then mouth
    a.move(t + 0.28, 0.3, dict(_pitch(4), **{"head.nod": 8, "head.tilt": 5}))
    pose = dict(_pitch(0), **{"head.nod": 0, "head.tilt": 0})
    if hands:
        hands_together(a, t + 0.36)
        pose.update(dict(_aim(a, 1, (0.1, 1.05, 2.0)), **_aim(a, -1, (-0.1, 1.05, 2.0))))
    if until is not None:
        _release(a, until, pose)
    return t + 0.7


def shy(a, t, face="shy", side="r", until=None, hands=True):
    s = 1 if str(side).lower().startswith("r") else -1
    act = AC.get(a)
    act.look(t, {"right": 34 * s, "up": -9}, head=0.5, body=0.2, until=until)   # the eyes look away first
    act.stage(t + 0.12, face, lid=0.0, brow=0.08, mouth=0.2)
    a.move(t + 0.3, 0.3, {"head.tilt": 8 * s, "head.nod": 5})
    if hands:                                                                     # hands behind the back
        a.move(t + 0.36, 0.3, {"arms.swing": (-24, -24), "arms.raise": (5, 5)})
    end = until if until is not None else 1e9

    @a.layer
    def _sway(actor, tt):
        k = AC._ss((tt - t - 0.4) / 0.4) * (1 - AC._ss((tt - end) / 0.4))
        return {"torso.twist": 5.0 * k * math.sin(2 * math.pi * (tt - t) / 1.5)} if k > 0 else {}
    if until is not None:
        _release(a, until, {"head.tilt": 0, "head.nod": 0, "larm.swing": 0, "rarm.swing": 0, "larm.raise": 0,
                            "rarm.raise": 0})
    return t + 0.7


def relief(a, t, face="relief"):
    act = AC.get(a)
    act.blink(t + 0.04, 0.46)                                           # eyes shut for one breath out
    act.no_blink.append((t - 0.3, t + 1.3))
    a.move(t + 0.04, 0.3, dict(_pitch(6), **{"head.nod": 9, "arms.raise": (7, 7)}))   # shoulders sink
    _squash(a, t + 0.04, t + 0.5, 0.05, ramp=0.2)
    act.stage(t + 0.34, face, lid=0.0, brow=-0.12, mouth=0.02)
    a.move(t + 0.5, 0.4, dict(_pitch(0), **{"head.nod": -3, "head.tilt": 5, "arms.raise": (3, 3)}))
    return t + 0.9


# ------------------------------------------------------------------ gestures

def cheek(a, t, side="r", until=None):
    """One hand to the cheek, the head rests against it."""
    s = 1 if str(side).lower().startswith("r") else -1
    arm = "rarm" if s > 0 else "larm"
    lo, hi = _head_box(a)
    up = _aim(a, s, (s * min(1.25, hi[0] * 0.72), hi[1] * 0.5, lo[2] + 0.3 * (hi[2] - lo[2])))
    pose = dict(up, **{"head.tilt": 9 * s})
    a.move(t, 0.32, up)
    a.move(t + 0.14, 0.3, {"head.tilt": 9 * s})
    if until is not None:
        _release(a, until, pose)
    return t + 0.45


def hands_together(a, t, until=None):
    pose = dict(_aim(a, 1, (0.1, 1.05, 2.0)), **_aim(a, -1, (-0.1, 1.05, 2.0)))
    a.move(t, 0.3, pose)
    if until is not None:
        _release(a, until, pose)
    return t + 0.3


def hug_turn(a, t, away_from=None, turn=30.0, until=None):
    """Hug the held thing to the chest and turn the body away (from the point `away_from`, or to the left)."""
    s = 1
    if away_from is not None:
        s = -_side_of(a, t, away_from)[0]              # +1 = turn to own right
    hug = dict(_aim(a, 1, (0.22, 0.95, 2.3)), **_aim(a, -1, (-0.22, 0.95, 2.3)))
    a.move(t, 0.26, hug)
    a.move(t + 0.12, 0.3, dict(_pitch(6), **{"torso.twist": -16 * s}))
    yaw0 = a.value("root.yaw", t)
    a.spring_at(t, "root.yaw", None)
    a.move(t + 0.2, 0.5, {"root.yaw": yaw0 - turn * s})
    if until is not None:
        _release(a, until, dict(hug, **_pitch(0), **{"torso.twist": 0}))
        a.move(until, 0.45, {"root.yaw": yaw0})
    return t + 0.7


def reach(a, t, xy, until=None, amount=1.0):
    """Reach a hand out toward a point (a friend, a thing)."""
    s, ang = _side_of(a, t, xy)
    arm = "rarm" if s > 0 else "larm"
    ar = math.radians(max(-105.0, min(105.0, ang)))
    sh = AC.avatar_info(a.avatar)["arm"]
    out = _aim(a, s, (s * abs(sh[0]) + 1.4 * math.sin(ar), 1.4 * math.cos(ar), sh[2] + 0.15))
    c = max(0.0, math.cos(ar))
    body = dict(_pitch(7 * amount * c), **{"torso.twist": -0.2 * max(-60, min(60, ang)),
                                          "torso.roll": 5 * amount * math.sin(ar)})
    a.move(t, 0.16, {arm + ".swing": -12})                           # a small wind-up
    a.move(t + 0.16, 0.26, out)
    a.move(t + 0.2, 0.3, body)
    if until is not None:
        _release(a, until, dict(out, **body))
    return t + 0.5


def lean_in(a, t, xy, amount=10.0, until=None):
    """Lean the whole body toward a point, head first (curious)."""
    s, ang = _side_of(a, t, xy)
    c, sn = math.cos(math.radians(max(-90, min(90, ang)))), math.sin(math.radians(max(-90, min(90, ang))))
    pose = dict(_pitch(amount * c), **{"torso.roll": amount * 0.8 * sn, "lleg.raise": -amount * 0.8 * sn,
                                      "rleg.raise": amount * 0.8 * sn, "head.nod": 4, "head.tilt": 5 * s})
    a.move(t, 0.2, {"head.nod": 4, "head.tilt": 5 * s})              # the head goes first
    a.move(t + 0.1, 0.4, {k: v for k, v in pose.items() if not k.startswith("head")})
    if until is not None:
        _release(a, until, pose, dur=0.45)
    return t + 0.5


def arm_around(a, t, xy, until=None):
    """An arm around the friend standing next to this one (stand about 2.4-2.8 studs apart, side by side)."""
    s, _ang = _side_of(a, t, xy)
    arm = "rarm" if s > 0 else "larm"
    pose = {arm + ".raise": 82, arm + ".swing": -10, "torso.roll": 5 * s, "lleg.raise": -5 * s, "rleg.raise": 5 * s,
            "head.tilt": 6 * s}
    a.move(t, 0.34, {arm + ".raise": 82, arm + ".swing": -10})
    a.move(t + 0.15, 0.35, {k: v for k, v in pose.items() if not k.startswith(arm)})
    if until is not None:
        _release(a, until, pose)
    return t + 0.5


def _fist(avatar, side, pose):
    """Fist point in the friend's own space (x right, y forward, z up from the feet) for a pose with torso lean
    and elbow bend (kids3d friends)."""
    import anim
    _c, parts, th = anim.body_shape(avatar)
    nm = "Right Arm" if side > 0 else "Left Arm"
    seg = anim.limb_geo(avatar)[nm]
    p = {c: 0.0 for c in anim.ALL}
    p.update(pose)
    eul = anim.joint_eulers(p)
    T = anim._euler(eul["Torso"])
    M = anim._mm(T, anim.joint_matrix(nm, eul[nm]))
    pw = anim._mv(T, parts[nm][0])
    v = anim._mv(M, anim.limb_point(seg, seg["tip"], p[("rarm" if side > 0 else "larm") + ".elbow"]))
    return (v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th)


_REACH = {}


def _reach_to(avatar, side, point, roll, rest, lim):
    """Arm channels (swing, raise, twist, elbow) that bring the fist of that arm closest to `point` (own space)
    under a torso roll; `rest` = the pose it stays near when several reach, lim = ((low, high), ...) of the four
    channels (the arm stays in a pose that reads). Returns (distance left, channels)."""
    key = (str(avatar), getattr(avatar, "size", 1.0), side, tuple(round(v, 2) for v in point), round(roll, 1), rest, lim)
    if key not in _REACH:
        arm = "rarm" if side > 0 else "larm"

        def cost(q):
            f = _fist(avatar, side, {"torso.roll": roll, arm + ".swing": q[0], arm + ".raise": q[1],
                                     arm + ".twist": q[2], arm + ".elbow": q[3]})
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
        _REACH[key] = (best[0][1], dict(zip((".swing", ".raise", ".twist", ".elbow"), best[1])))
    d, ch = _REACH[key]
    arm = "rarm" if side > 0 else "larm"
    return d, {arm + k: v for k, v in ch.items()}


def cheek_half(avatar):
    """Half the width of the head where the cheeks are (the head box also holds ears, gills and horns, which may
    overlap a friend's head): the smaller of half the box width and half its depth; avatar.json body.cheek wins."""
    import joints
    d = joints.avatar_data(avatar)
    if (d.get("body") or {}).get("cheek"):
        return float(d["body"]["cheek"]) * getattr(avatar, "size", 1.0)
    lo, hi = (d.get("boxes") or {}).get("Head", [[-1.2, -1.2, 2.5], [1.2, 1.5, 4.9]])
    return min((hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2) * getattr(avatar, "size", 1.0)


HUG_GAP = 0.2        # studs between the cheeks of two friends who stand ready for a side hug (the lean closes it)


def hug_distance(av_a, av_b):
    """How far apart two friends stand side by side for a side hug: cheek to cheek plus HUG_GAP."""
    return cheek_half(av_a) + cheek_half(av_b) + HUG_GAP


def _arm_points(o, t, side):
    """World points along a friend's arm (side +1 = their right), from the middle of it to the hand, at time t."""
    import anim
    nm, arm = ("Right Arm", "rarm") if side > 0 else ("Left Arm", "larm")
    _c, parts, th = anim.body_shape(o.avatar)
    seg = anim.limb_geo(o.avatar)[nm]
    p = {c: o.value(c, t) for c in anim.ALL}
    eul = anim.joint_eulers(p)
    T = anim._euler(eul["Torso"])
    M = anim._mm(T, anim.joint_matrix(nm, eul[nm]))
    pw = anim._mv(T, parts[nm][0])
    yw = math.radians(p["root.yaw"])
    out = []
    for f in (0.45, 0.6, 0.75, 0.9):
        v = anim._mv(M, anim.limb_point(seg, tuple(f * c for c in seg["tip"]), p[arm + ".elbow"]))
        x, y, z = v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th
        out.append((p["root.x"] + x * math.cos(yw) - y * math.sin(yw),
                    p["root.y"] + x * math.sin(yw) + y * math.cos(yw), z))
    return out


def _side_hug_own(a, t, xy, other, until, arms="both", turn=0.0, tilt=None, wrap=0.35, hold=None, lean_to=0.0, far_down=False, settled=False, legs=None):
    """The side hug from the two bodies' own numbers: lean until the cheeks touch, the near arm round the friend's
    back as far as it reaches at shoulder-blade height (over the shoulder of a smaller friend, so the hand shows),
    the far arm across the own chest to the friend's near side."""
    import os

    import anim
    import joints
    s, _ang = _side_of(a, t, xy)
    near, far = ("rarm", "larm") if s > 0 else ("larm", "rarm")
    Ba, Bb = anim.body_nums(a.avatar), anim.body_nums(other.avatar)
    tv = max(0.0, t + 1.0 if settled else t)           # settled: aim at where both friends will have come to rest
    x0, y0 = a.value("root.x", tv if settled else t), a.value("root.y", tv if settled else t)
    d = math.hypot(xy[0] - x0, xy[1] - y0)
    gap = d - cheek_half(a.avatar) - cheek_half(other.avatar)
    ka, kb_ = getattr(a.avatar, "size", 1.0), getattr(other.avatar, "size", 1.0)
    ha = 0.5 * (Ba["head_z"] + Ba["height"]) - 3.0 * ka                        # the body rolls about the chest
    hb = 0.5 * (Bb["head_z"] + Bb["height"]) - 3.0 * kb_                       # (pivot Torso), the head tilts on
    lean = math.degrees(math.asin(max(-1.0, min(1.0, gap / (1.5 * (ha + hb))))))   # top: the same angle for both
    lean = max(3.0, min(12.0, lean))
    if arms == "near":                                                         # the friend in the middle of a group
        lean = 0.0                                                             # hug: one arm round each, no lean
    tb = joints.avatar_data(other.avatar)["boxes"]["Torso"]
    kb = getattr(other.avatar, "size", 1.0)
    back = max(-0.75 * Bb["torso_half"], 0.5 * tb[0][1] * kb)                # the friend's back, not the tail
    front = min(0.75 * Bb["torso_half"], 0.6 * tb[1][1] * kb)
    shift = (Bb["sh_z"] - 3.0 * kb) * math.sin(math.radians(lean))             # the friend leans in too
    zb = Bb["hip_z"] + 0.72 * (Bb["sh_z"] - Bb["hip_z"])                       # shoulder blades
    if Ba["sh_z"] > Bb["sh_z"] + 0.25:                                         # a taller friend: over the shoulder
        zb = Bb["sh_z"] + 0.12
    best = None
    for k in range(7):                                                         # from the far shoulder inward
        xb = d - shift - Bb["sh_x"] + (2 * Bb["sh_x"]) * (1 - k / 6.0)
        left, ch = _reach_to(a.avatar, s, (s * xb, back, zb), lean * s, (-20.0, 70.0, 0.0, 40.0),
                              ((-50, 10), (30, 92), (-40, 40), (0, 70)))
        if best is None or left < best[0] - 0.02:
            best = (left, ch)
        if left < 0.1:
            break
    pose = dict(best[1])
    if arms == "near":
        pose = {k_: v_ + (legs or {}).get(k_, 0.0) for k_, v_ in pose.items()}
        a.move(t, 0.34, pose)
        if until is not None:
            _release(a, until, pose)
        return t + 0.5
    zf = Bb["hip_z"] + 0.45 * (Bb["sh_z"] - Bb["hip_z"])
    if turn:                                   # turned toward the friend (plan "turn": 40): the body faces them, no
        lean = 0.0                             # lean; the far hand lies on the friend's belly side, the near arm
        th = math.radians(s * turn)            # goes behind their back as far as it reaches. Points in the turned
        cs, sn = math.cos(th), math.sin(th)    # body's own space:

        def tw(q):
            return (q[0] * cs - q[1] * sn, q[0] * sn + q[1] * cs, q[2])
        ps = math.radians(other.value("root.yaw", tv))          # the friend's place in their own axes: the
        ex, ey = xy[0] - x0, xy[1] - y0
        rx, ry = ex * math.cos(ps) + ey * math.sin(ps), -ex * math.sin(ps) + ey * math.cos(ps)
        _l, ch = _reach_to(a.avatar, s, tw((rx - s * Bb["sh_x"], ry + back, zb)), lean_to * s if arms == "back" else 0.0, (-20.0, 70.0, 0.0, 40.0),
                           ((-50, 30), (20, 92), (-40, 40), (0, 70)))
        pose = dict(ch)
        fr_ = min(Bb["torso_half"], 0.9 * tb[1][1] * kb)
        _left, ch = _reach_to(a.avatar, -s, tw((rx - s * 1.1 * Bb["torso_half"], ry + 0.2 * fr_, zf)), 0.0,
                              (58.0, 4.0, 40.0, 40.0), ((10, 95), (0, 30), (-20, 72), (0, 90)))
        if arms == "front":                    # "arms": "front": big heads keep the bodies apart, so the far hand never
            pose = {far + ".swing": -28 if far_down is True else float(far_down), far + ".raise": 2, far + ".elbow": 0} if far_down else \
                {far + ".swing": 14, far + ".raise": 12, far + ".elbow": 18}    # arrives. The NEAR arm does: across
            for w in (wrap, wrap + 0.2, wrap + 0.4, wrap + 0.6):   # the friend's tummy, in front, plain to see ("wrap":
                q = (rx - s * w * Bb["torso_half"],                # share of the half width from the middle; the
                     ry + fr_ * math.sqrt(max(0.0, 1 - min(1.0, w) ** 2)) + 0.8 * Ba["hand_r"], zf + 0.1)    # first
                _left, ch = _reach_to(a.avatar, s, tw(q), lean_to * s, (35.0, 70.0, 0.0, 15.0),    # point it reaches)
                                      ((0, 95), (25, 95), (-40, 40), (0, 45)))
                if _left < 0.12:
                    break
            off = 0.0 if hold == "arm" else float((hold or {}).get("gap", 0.0)) if isinstance(hold, dict) else 0.0
            if hold == "arm" or isinstance(hold, dict):                  # "hold": "arm": the hand lies on the arm the friend has round them
                ya = math.radians(other.value("root.yaw", tv) - s * turn)      # (a short arm cannot reach
                for w in _arm_points(other, tv + 0.6, -s):                    # the friend's body)
                    yo = math.radians(other.value("root.yaw", tv + 0.6))       # on the front of that arm
                    wx, wy = w[0] - x0 - off * math.sin(yo), w[1] - y0 + off * math.cos(yo)
                    q = (wx * math.cos(ya) + wy * math.sin(ya), -wx * math.sin(ya) + wy * math.cos(ya) + (0.0 if off else 0.8 * Ba["hand_r"]), w[2])
                    _left, ch = _reach_to(a.avatar, s, q, lean_to * s, (35.0, 70.0, 0.0, 15.0), ((0, 95), (25, 100), (-40, 40), (0, 45)))
                    if _left < 0.08:
                        break
        if arms == "back":                     # "arms": "back": only the near hand on the friend's back, the far arm hangs
            _left, ch = _l, {far + ".swing": 6, far + ".raise": 8, far + ".elbow": 14}
        a._hug_left = _left                    # studs the far hand stays short of the friend (tools print it)
        pose.update(ch)
        pose.update({"head.turn": 0.5 * s * turn, "head.tilt": (-6 if tilt is None else tilt) * s})    # the face comes back toward the camera, the head gives room
        if lean_to:                            # plan "lean": 7: the whole body leans to the friend, feet stay
            pose.update({"torso.roll": lean_to * s, "lleg.raise": -lean_to * s, "rleg.raise": lean_to * s})
        for k_, v_ in (legs or {}).items():    # plan "legs": added at the end (the exact stance the beat before ended on)
            pose[k_] = pose.get(k_, 0.0) + v_
        if os.environ.get("HUG_DBG"):
            print("HUG", a.name, "turned %g far hand short %.2f" % (turn, _left))
        yaw = other.value("root.yaw", tv) - s * turn
        a.move(t, 0.34, dict(pose, **{"root.yaw": yaw}))
        if until is not None:
            _release(a, until, pose)
        return t + 0.5
    _left, ch = _reach_to(a.avatar, -s, (s * (d - shift - 0.8 * Bb["torso_half"]), front, zf), lean * s,
                          (58.0, 4.0, 56.0, 58.0), ((20, 80), (0, 20), (0, 72), (20, 90)))
    if arms != "lean":                         # "lean": cheek to cheek and the near arm; the far arm stays down
        pose.update(ch)                        # (a short far arm ends on the own belly and reads as folded arms)
    a._hug_left = _left                        # studs the far hand stays short of the friend
    pose.update({"torso.roll": lean * s, "lleg.raise": -lean * s, "rleg.raise": lean * s, "head.tilt": 0.8 * lean * s,
                 "head.turn": 8 * s})
    if tilt:                                   # plan "tilt": 10: the head goes at least this far to the friend (on a
        pose["head.tilt"] = max(float(tilt), 0.8 * lean) * s     # phone a 3 deg lean does not read as a hug)
    if os.environ.get("HUG_DBG"):
        print("HUG", a.name, "lean %.1f far hand short %.2f" % (lean, _left))
    a.move(t, 0.34, {k: v for k, v in pose.items() if k.startswith(near)})
    a.move(t + 0.12, 0.36, {k: v for k, v in pose.items() if not k.startswith(near)})
    if until is not None:
        _release(a, until, pose)
    return t + 0.5


def side_hug(a, t, xy, until=None, other=None, arms="both", turn=0.0, tilt=None, wrap=0.35, hold=None, lean_to=0.0, far_down=False, settled=False, legs=None):
    """A hug from the side (stand side by side, 2.8-3.0 studs apart: the big heads just touch): the near arm goes behind the friend's back
    and the forearm wraps forward round it, the far arm comes across the chest to them, the body and head lean
    in. Both friends can do it at once.
    With `other` (the friend's actor) and an own body type on either side, the lean and both arms come from the two
    bodies' numbers (_side_hug_own); stand hug_distance() apart."""
    if other is not None:
        import anim
        Ba, Bb = anim.body_nums(a.avatar), anim.body_nums(other.avatar)
        if Ba and Bb and (Ba["own"] or Bb["own"]):
            return _side_hug_own(a, t, xy, other, until, arms, turn, tilt, wrap, hold, lean_to, far_down, settled, legs)
    s, _ang = _side_of(a, t, xy)
    near, far = ("rarm", "larm") if s > 0 else ("larm", "rarm")
    pose = {near + ".raise": 74, near + ".swing": -24, near + ".elbow": 64,
            far + ".swing": 58, far + ".twist": 56, far + ".raise": 4, far + ".elbow": 58,
            "torso.roll": 6 * s, "lleg.raise": -6 * s, "rleg.raise": 6 * s, "head.tilt": 5 * s, "head.turn": 8 * s}
    a.move(t, 0.34, {k: v for k, v in pose.items() if k.startswith(near)})
    a.move(t + 0.12, 0.36, {k: v for k, v in pose.items() if not k.startswith(near)})
    if until is not None:
        _release(a, until, pose)
    return t + 0.5


def sway(a, t, amp=2.5, period=1.6, until=None, phase=0.0):
    """A soft rock from side to side on both feet (a group hug that lives): the body rolls, the legs stay, the head
    follows a little later. It is added on top of a held pose. Friends in one hug get the same period and phase."""
    def rock(_a, tt):
        k = min(1.0, max(0.0, (tt - t) / 0.35))
        if until is not None:
            k *= min(1.0, max(0.0, (until - tt) / 0.35))
        if k <= 0.0:
            return {}
        w = 2 * math.pi * ((tt - t) / period + phase)
        r, h = amp * k * math.sin(w), amp * k * math.sin(w - 0.6)
        return {"torso.roll": r, "lleg.raise": -r, "rleg.raise": r, "head.tilt": 0.5 * h}
    a.layer(rock)


def squeeze(a, t, to=0.0, amount=5.0, dur=0.6):
    """A short, soft squeeze on top of a held hug: the body presses toward the friend (to = +1 own right, -1 own left,
    0 = squeezed from both sides: only gets a little shorter), then lets go."""
    def press(_a, tt):
        u = (tt - t) / dur
        if u <= 0.0 or u >= 1.0:
            return {}
        k = math.sin(math.pi * u) ** 2
        r = amount * to * k
        return {"torso.roll": r, "lleg.raise": -r, "rleg.raise": r, "head.tilt": 0.5 * r,
                "root.squash": 0.012 * amount * k * (0.5 if to else 1.0)}
    a.layer(press)


def present(a, t, until=None):
    """Hold the thing in the right hand up and out to show it."""
    pose = {"rarm.swing": 84, "rarm.raise": 16, "head.tilt": -4}      # chest height: the face stays clear
    a.move(t, 0.14, {"rarm.swing": 60})
    a.move(t + 0.14, 0.24, pose)
    if until is not None:
        _release(a, until, pose)
    return t + 0.4


# ------------------------------------------------------------------ plan.json glue (called by tools/plan_story.py)

def _xy(d, key, actors, t):
    v = d.get(key)
    if isinstance(v, str) and v in actors:
        return (actors[v].value("root.x", t), actors[v].value("root.y", t))
    if isinstance(v, (list, tuple)):
        return (float(v[0]), float(v[1]))
    return None


def verb(S, a, d, t, at, actors, dur):
    """One acting verb of a plan. Returns the friend it touches as well (arm_around), or None."""
    v = d["do"]
    act = AC.get(a)
    until = at(d["until"]) if "until" in d else None
    if v == "look_at":
        if d.get("targets"):                              # look from one to the other: {"targets": [...], "every": 1.2}
            tt, k = t, 0
            end = until if until is not None else dur
            while tt < end - 0.2:
                act.look(tt, d["targets"][k % len(d["targets"])], head=d.get("head"), body=d.get("body"), until=end)
                k += 1
                tt += d.get("every", 1.3)
        else:
            eyes = d.get("only") == "eyes"
            act.look(t, d.get("target"), head=0.0 if eyes else d.get("head"), body=0.0 if eyes else d.get("body"),
                     until=until, speed=d.get("speed", 1.0))
            if until is not None and until < dur - 0.2:      # then: "then" target, or back to whoever acts
                act.look(until, d.get("then"), auto=d.get("then") is None, resume=d.get("then") is None)
    elif v == "blink":
        act.blink(t, d.get("dur", 0.18))
    elif v == "eyes_open":                                # no automatic blink from `at` to `until` (a look that must
        act.no_blink.append((t, until if until is not None else dur + 1.0))   # read, the last frames of a shot)
    elif v == "chew":                                     # soft chews with the lips shut: {"times": [0.9, 1.12], "each": 0.2}
        act.chews += [(at(q), float(d.get("each", 0.2)), float(d.get("amount", 1.0))) + ((True,) if d.get("shut") else ()) for q in d["times"]]
        if d.get("cheek"):                                # opt-in: the lips stay shut and one cheek is full until the "swallow"
            act.cheek = (float(d["cheek"]), at(d["swallow"]))
    elif v == "wink":
        act.wink(t, d.get("side", "r"), d.get("dur", 0.34))
    elif v == "lids":                                     # {"lids": 0.5} half shut ... until
        act.squint(t, until if until is not None else dur, float(d.get("lids", 0.5)))
    elif v == "focus":
        pass
    elif v == "surprise":
        t_free = surprise(a, t, face=d.get("face", "surprise"), amount=d.get("amount", 1.0), dip=d.get("dip", 0.55),
                          hold=d.get("hold", 2 * GASP_HOLD if d.get("big") else GASP_HOLD))
        if d.get("then"):                                 # e.g. surprised, then happy: never before the gasp has
            act.stage(max(t_free, at(d["then_at"]) if "then_at" in d else t + 1.3), d["then"], lid=0.0, brow=0.05,
                      mouth=0.12)                         # been held ("hold" s, default 12 frames; "big": 24)
    elif v == "resolve":
        resolve(a, t, face=d.get("face", "determined"), until=until)
    elif v == "worry":
        worry(a, t, face=d.get("face", "concern"), hands=d.get("hands", True), until=until)
    elif v == "shy":
        shy(a, t, face=d.get("face", "shy"), side=d.get("side", "r"), until=until, hands=d.get("hands", True))
    elif v == "relief":
        relief(a, t, face=d.get("face", "relief"))
    elif v == "cheek":
        cheek(a, t, side=d.get("side", "r"), until=until)
    elif v == "hands_together":
        hands_together(a, t, until=until)
    elif v == "hug_turn":
        hug_turn(a, t, away_from=_xy(d, "from", actors, t), turn=d.get("turn", 30.0), until=until)
    elif v == "reach":
        reach(a, t, _xy(d, "to", actors, t) or (0.0, 8.0), until=until)
    elif v == "lean_in":
        lean_in(a, t, _xy(d, "to", actors, t) or (0.0, 8.0), amount=d.get("amount", 10.0), until=until)
    elif v == "arm_around":
        arm_around(a, t, _xy(d, "to", actors, t) or (0.0, 8.0), until=until)
        if d.get("to") in actors:
            return actors[d["to"]]
    elif v == "side_hug":
        side_hug(a, -1.0 if d.get("on") else t, _xy(d, "to", actors, t + (1.0 if d.get("settled") else 0.0)) or (0.0, 8.0), until=until, other=actors.get(d.get("to")),   # "on": true = already hugging when the beat starts
                 arms=d.get("arms", "both"), turn=d.get("turn", 0.0), tilt=d.get("tilt"), wrap=d.get("wrap", 0.35), hold=d.get("hold"), lean_to=d.get("lean", 0.0), far_down=True if d.get("far") == "down" else d.get("far", False), settled=bool(d.get("settled")), legs=d.get("legs"))   # "arms": "near" = only the arm on that side (a hug to each side); "turn": 40 = the body turned to the friend
        if d.get("to") in actors:
            return actors[d["to"]]
    elif v == "present":
        present(a, t, until=until)
    elif v == "sway":                            # {"do": "sway", "amp": 2.5, "period": 1.6}: a held hug keeps moving
        sway(a, t, d.get("amp", 2.5), d.get("period", 1.6), until, d.get("phase", 0.0))
    elif v == "squeeze":                         # {"do": "squeeze", "to": "mellow", "amount": 5}: a soft press in a held hug
        q_ = _xy(d, "to", actors, t)
        squeeze(a, t, _side_of(a, t, q_)[0] if q_ else 0.0, d.get("amount", 5.0), d.get("dur", 0.6))
    if d.get("face") and v in ("cheek", "hands_together", "hug_turn", "reach", "lean_in", "arm_around", "side_hug", "present"):
        act.stage(t, d["face"], lid=0.0, brow=0.05, mouth=0.14)
    return None


def finish(plan, b, i, S, actors, at):
    """End of build_beat: with "acting" on (plan or beat) every kids friend gets eyes, blinks and listening."""
    opt = b.get("acting", plan.p.get("acting"))
    if opt:
        for a in actors.values():
            if AC.avatar_info(a.avatar)["kids"]:
                AC.get(a)
    if not any(hasattr(a, "_act") for a in actors.values()):
        return
    opt = opt if isinstance(opt, dict) else {}
    for a in actors.values():
        if hasattr(a, "_act"):
            a._act.auto_blink = opt.get("blink", True)
    focus = []
    for d in b.get("do", []):
        if d.get("do") == "focus":
            focus.append((at(d.get("at", 0.0)), d.get("on", d.get("who"))))
        elif d.get("who") in actors and d.get("do") not in QUIET:
            focus.append((at(d.get("at", 0.0)), d["who"]))
    words = [re.sub(r"[^a-z0-9]", "", re.sub(r"'s$|’s$", "", w.lower().strip('".,!?;:'))) for w in b["text"].split()]
    for k, w in enumerate(words):                         # a friend the narrator names
        if w in actors:
            focus.append((at("w%d" % k), w))
    focus.sort(key=lambda f: f[0])
    calm = []
    for f in focus:                                       # calm: no new focus within 0.5 s, none twice in a row
        if calm and (f[1] == calm[-1][1] or f[0] - calm[-1][0] < 0.5):
            continue
        calm.append(f)
    AC.finalize(S, actors, focus=calm, seed=i, listen=bool(b.get("acting", plan.p.get("acting"))) and opt.get("listen", True))
