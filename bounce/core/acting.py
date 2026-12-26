"""Acting kit for the sculpted kids friends (opt-in: plan.json "acting": true, or any acting verb).

What it adds to a friend (pure Python; the renderer only applies the numbers):
  * EYE DIRECTION. The eyeballs turn to a friend, a prop, a hand or a point. Eyes go first (0.09 s), the head
    follows 0.1 s later and takes about 60 % of the turn, the body twists a little last. While the head catches
    up the eyes turn back, so they stay on the target.
  * LIDS. Blinks of 0.16-0.2 s at irregular times, different for every friend, and often on a big change of
    gaze. Winks. A half-lid "squint" pulse. Looking down lowers the lid a little.
  * STAGED FACES. A face change is split into lids -> brows -> mouth, each with its own start time, so an
    emotion grows over about 0.7 s instead of switching in one step.
  * LISTENERS. Friends who are not acting look at whoever acts or is named, a little later each (never in
    unison), tilt the head, lean in a little, nod once in a while.

A friend with acting gets, in every baked frame, "act": [10 face values, wink, eyes right (deg), eyes up (deg)]
(blender/kids3d.py FaceCtl uses them as they are). Head / torso offsets are an additive layer on the actor.
Friends whose pupils cannot show a direction (bead eyes: see BEAD) use lids and head instead.
"""
import json
import math
import os
import random
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RATE = 48                    # samples per second of the gaze tracks

# Friends whose eyes are a dark bead (almost no white): a turned eyeball does not read. They turn the head more.
BEAD = {"lolo"}
SMALL = {"mellow"}           # small eyes on the sides of the head: the turn shows only in close-ups; more head
EYE_MAX = (24.0, 15.0)       # the eyeball turns at most this far (deg right/left, up/down)
HEAD_MAX = (36.0, 18.0)
TORSO_MAX = 10.0


def _load_expr():
    src = open(os.path.join(ROOT, "blender", "kids3d.py"), encoding="utf8").read()
    ns = {}
    exec(src[src.index("N = ("):src.index("KEYS = (")], ns)        # the expression table only (no bpy needed)
    return ns["EXPR"]


EXPR = _load_expr()
_AV = {}


def avatar_info(avatar):
    if avatar not in _AV:
        import joints
        p = joints.avatar_file(avatar)
        d = json.load(open(p)) if os.path.exists(p) else {}
        sc = d.get("render_scale", 1.0)
        box = (d.get("boxes") or {}).get("Head")
        piv = d.get("pivots") or {}
        _AV[avatar] = dict(kids=d.get("style") == "kids3d", scale=sc,
                           eye_z=((box[0][2] + box[1][2]) / 2 - 0.1) * sc if box else 4.5,
                           eye_y=(-box[0][1] * 0.6) * sc if box else 0.5,
                           arm=piv.get("Right Arm", [1.0, 0, 3.5]), torso=piv.get("Torso", [0, 0, 3.0]),
                           fist=d.get("fist", [1.5, 0, 2.0]))
    return _AV[avatar]


def _ss(u):
    u = 0.0 if u < 0 else 1.0 if u > 1 else u
    return u * u * (3 - 2 * u)


def _fold(keys, t, zero=0.0):
    """keys: [(t0, dur, value)] sorted. Each key blends the running value into its own with a smooth step."""
    v = zero
    for t0, d, val in keys:
        if t < t0:
            break
        w = _ss((t - t0) / d) if d > 1e-6 else 1.0
        v = v + (val - v) * w
    return v


class Act:
    def __init__(self, actor):
        self.a = actor
        self.looks = []          # dict(t, target, head, body, auto, until)
        self.stages = {}         # (round(face key time, 3), name) -> dict(lid=(t0, d), brow=(t0, d), mouth=(t0, d))
        self.blinks = []         # (t, dur)
        self.winks = []          # (t, side +1 R / -1 L, dur)
        self.squints = []        # (t0, t1, amount 0..1)
        self.no_blink = []       # (t0, t1)
        self.cheek = None        # (how full, time of the swallow): one full cheek while chewing (opt-in, plan verb "chew")
        self.chews = []          # (t, dur, amount): one soft chew each (opt-in, plan verb "chew")
        self.auto_blink = True
        self.listen = True
        self.reacts = []         # extra body keys of the listener (set in finalize)

    # ---- authoring
    def look(self, t, target, head=None, body=None, until=None, auto=False, speed=1.0, resume=False):
        """resume=True: an automatic look placed where an explicit one ends; a listening friend turns it into
        "back to whoever acts" (target is only used when nobody listens)."""
        self.looks.append(dict(t=max(0.0, t), target=target, head=head, body=body, until=until, auto=auto,
                               speed=speed, resume=resume))

    def stage(self, t, name, lid=0.0, brow=0.08, mouth=0.3, d=(0.14, 0.18, 0.24)):
        """The face `name` arrives in stages: lids start at t + lid, brows at t + brow, the mouth at t + mouth.
        The actor's face key (the name checks and old code see) sits at t."""
        self.a.face(t, name)
        self.stages[(round(t, 3), name)] = dict(lid=(t + lid, d[0]), brow=(t + brow, d[1]), mouth=(t + mouth, d[2]))

    def blink(self, t, dur=0.18):
        self.blinks.append((t, dur))

    def wink(self, t, side="r", dur=0.34):
        self.winks.append((t, 1 if str(side).lower().startswith("r") else -1, dur))
        self.no_blink.append((t - 0.3, t + dur + 0.3))

    def squint(self, t0, t1, amount=0.5):
        self.squints.append((t0, t1, amount))


def get(actor):
    if not hasattr(actor, "_act"):
        actor._act = Act(actor)
    return actor._act


# ------------------------------------------------------------------ geometry

def _base(a, n):
    out = []
    for i in range(n):
        w = a.world(i / RATE)
        p = w["pose"]
        out.append((w["loc"], w["yaw"], p["head.turn"] + p["torso.twist"], p["head.nod"] + p["torso.pitch"], w["eul"]))
    return out


def _eye_point(a, bs):
    info = avatar_info(a.avatar)
    (x, y, z), yaw = bs[0], bs[1]
    f = info["eye_y"]
    return (x - math.sin(yaw) * f, y + math.cos(yaw) * f, z + info["eye_z"])


def _hand_point(a, bs, side=1):
    """World point of a fist (side 1 = right)."""
    import anim
    info = avatar_info(a.avatar)
    (x, y, z), yaw, eul = bs[0], bs[1], bs[4]
    T = anim.joint_matrix("Torso", eul["Torso"])
    nm = "Right Arm" if side > 0 else "Left Arm"
    A = anim.joint_matrix(nm, eul[nm])
    tp, ap, fp = info["torso"], list(info["arm"]), list(info["fist"])
    ap[0], fp[0] = side * abs(ap[0]), side * abs(fp[0])
    v = anim.mat_vec(A, tuple(fp[i] - ap[i] for i in range(3)))
    v = anim.mat_vec(T, tuple(ap[i] - tp[i] + v[i] for i in range(3)))
    px, py, pz = (tp[i] + v[i] for i in range(3))
    sc = info["scale"]
    px, py, pz = px * sc, py * sc, pz * sc
    c, s = math.cos(yaw), math.sin(yaw)
    return (x + px * c - py * s, y + px * s + py * c, z + pz)


def _prop_point(pr, t):
    x, y, z = (list(pr.get("pos", (0, 0, 0))) + [0.0])[:3]
    path = pr.get("path")
    if path:
        ks = sorted(path)
        if t <= ks[0][0]:
            k = ks[0]
            x, y, z = k[1], k[2], (k[4] if len(k) > 4 else z)
        elif t >= ks[-1][0]:
            k = ks[-1]
            x, y, z = k[1], k[2], (k[4] if len(k) > 4 else z)
        else:
            for k0, k1 in zip(ks, ks[1:]):
                if k0[0] <= t <= k1[0]:
                    u = (t - k0[0]) / max(k1[0] - k0[0], 1e-6)
                    x, y = k0[1] + (k1[1] - k0[1]) * u, k0[2] + (k1[2] - k0[2]) * u
                    if len(k0) > 4 and len(k1) > 4:
                        z = k0[4] + (k1[4] - k0[4]) * u
                    break
    sz = pr.get("size") or (0, 0, 1.0)
    return (x, y, z + min(sz[2] * 0.5, 3.0))


def _resolver(S, actors, bases, target):
    """target -> fn(sample index) -> world point, or ("rel", right deg, up deg), or None (straight ahead)."""
    if target is None or target == "ahead":
        return None
    if isinstance(target, dict):
        return ("rel", float(target.get("right", -target.get("turn", 0.0))), float(target.get("up", 0.0)))
    if isinstance(target, (list, tuple)):
        pt = (float(target[0]), float(target[1]), float(target[2]) if len(target) > 2 else 3.4)
        return lambda i: pt
    if target == "camera":
        return lambda i: tuple(S.camera_at(i / RATE).sample(i / RATE)["pos"])
    if target.startswith(("hand:", "held:")):
        nm = target.split(":", 1)[1]
        side = 1
        if nm.endswith((".l", ".r")):
            side = -1 if nm.endswith(".l") else 1
            nm = nm[:-2]
        if nm in actors:
            return lambda i: _hand_point(actors[nm], bases[nm][min(i, len(bases[nm]) - 1)], side)
        return None
    if target.startswith("prop:"):
        pn = target[5:].lower()
        for pr in getattr(S, "props", []):
            if str(pr.get("name") or "").lower() == pn or str(pr.get("prop") or "").lower() == pn:
                return lambda i, pr=pr: _prop_point(pr, i / RATE)
        return None
    if target in actors:
        return lambda i: _eye_point(actors[target], bases[target][min(i, len(bases[target]) - 1)])
    return None


def _angles(a, bs, pt):
    """(deg to the friend's right, deg up) from the friend's eyes to world point pt."""
    ex, ey, ez = _eye_point(a, bs)
    yaw = bs[1]
    dx, dy, dz = pt[0] - ex, pt[1] - ey, pt[2] - ez
    fx, fy = -math.sin(yaw), math.cos(yaw)
    rx, ry = math.cos(yaw), math.sin(yaw)
    fwd, rgt = dx * fx + dy * fy, dx * rx + dy * ry
    return math.degrees(math.atan2(rgt, fwd)), math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 0.3)))


# ------------------------------------------------------------------ listeners

def _auto_looks(S, actors, acting, focus, dur, seed):
    """focus: [(t, who or target string)] sorted. Adds automatic looks + small reactions to every acting friend
    that has `listen` on. Explicit looks win: an automatic look is dropped inside an explicit look's window (and
    in the 0.6 s before it); when an explicit look ends (`until`) the friend looks back at whoever acts."""
    names = [n for n in actors if not getattr(actors[n], "extra", False)]
    for li, name in enumerate(sorted(acting)):
        act = get(actors[name])
        if not act.listen:
            continue
        rnd = random.Random(zlib.crc32(name.encode()) * 31 + seed)
        base_delay = 0.10 + 0.10 * ((zlib.crc32(name.encode()) + seed) % 3) + 0.03 * li
        explicit = sorted((lk["t"], lk["until"] if lk["until"] is not None else 1e9) for lk in act.looks
                          if not lk["auto"])
        resumes = [lk for lk in act.looks if lk.get("resume")]

        def free(t):
            # an explicit look holds until its `until`, or else until the next focus change after it
            for t0, t1 in explicit:
                if t1 >= 1e9:
                    nxt = [ft for ft, _w in focus if ft > t0 + 0.05]
                    t1 = nxt[0] if nxt else 1e9
                if t0 - 0.6 <= t < t1:
                    return False
            return True
        for k, (t, who) in enumerate(focus):
            t_end = focus[k + 1][0] if k + 1 < len(focus) else dur + 1.0
            mine = [lk for lk in resumes if t <= lk["t"] < t_end]
            if who == name:                              # the one acting: looks at the others in turn
                others = [n for n in names if n != name and actors[n].visible_at(t)]
                if not others:
                    continue
                rnd.shuffle(others)
                marks = sorted([(t + 0.25, None)] + [(lk["t"], lk) for lk in mine], key=lambda m: m[0])
                j = 0
                for q, (tt, lk) in enumerate(marks):
                    stop = marks[q + 1][0] if q + 1 < len(marks) else t_end
                    if lk is not None:                   # an explicit look ends here: on to the next friend
                        lk["target"] = others[j % len(others)]
                        j += 1
                        tt += rnd.uniform(1.0, 1.5)
                    while tt < stop - 0.25:
                        if free(tt):
                            act.look(tt, others[j % len(others)], auto=True)
                            j += 1
                            tt += rnd.uniform(1.0, 1.5)
                        else:
                            tt += 0.3
                continue
            for lk in mine:
                lk["target"] = who
            dl = base_delay + rnd.uniform(0.0, 0.08)
            t0 = t + dl if t > 0.05 else 0.0             # a beat that opens on a focus: already looking
            tgt = who
            if free(t0):
                act.look(t0, tgt, auto=True)
                if t > 0.05:
                    act.reacts.append(dict(t=t0, target=tgt, lean=rnd.uniform(2.5, 4.5), tilt=rnd.choice((-1, 1)) * rnd.uniform(3.0, 6.0)))
                else:
                    act.reacts.append(dict(t=-1.0, target=tgt, lean=rnd.uniform(1.5, 3.0), tilt=rnd.choice((-1, 1)) * rnd.uniform(2.0, 4.0)))
            # once in a while: a short look at what the speaker holds, eyes first, then back
            if who in actors and getattr(actors[who], "held", None):
                tg = t0 + rnd.uniform(1.3, 2.2)
                while tg < t_end - 0.9:
                    if free(tg) and free(tg + 0.8):
                        act.look(tg, "hand:" + who, head=0.25, body=0.0, auto=True)
                        act.look(tg + rnd.uniform(0.55, 0.8), tgt, auto=True)
                    tg += rnd.uniform(2.2, 3.4)
        # a small nod now and then (never two friends at the same time: each has its own clock)
        tn = rnd.uniform(1.0, 2.6) + 0.37 * li
        while tn < dur - 0.5:
            act.reacts.append(dict(t=tn, nod=rnd.uniform(3.0, 5.0)))
            tn += rnd.uniform(2.4, 3.8)


# ------------------------------------------------------------------ build

def finalize(S, actors, focus=None, seed=0, listen=True):
    """Call once per beat after every verb and prop is in. actors: name -> Actor (story friends). Friends that
    have an Act (anim side `get(actor)`) get the gaze layer and the per-frame face values."""
    acting = {n: a for n, a in actors.items() if hasattr(a, "_act") and avatar_info(a.avatar)["kids"]}
    if not acting:
        return
    dur = S.duration
    n = int(math.ceil((dur + 0.3) * RATE)) + 1
    S.prepare()
    bases = {nm: _base(a, n) for nm, a in actors.items()}
    if listen and focus:
        _auto_looks(S, actors, acting, sorted(focus, key=lambda f: f[0]), dur, seed)
    for name, a in acting.items():
        _build_actor(S, actors, bases, name, a, n, dur, seed)


def _build_actor(S, actors, bases, name, a, n, dur, seed):
    import act as A
    act = a._act
    bs = bases[name]
    bead = a.avatar in BEAD
    rnd = random.Random(zlib.crc32(name.encode()) * 17 + seed * 7919 + 5)
    looks = sorted(act.looks, key=lambda lk: lk["t"])
    # ---- desired direction of every look, per sample
    des = []
    for lk in looks:
        r = _resolver(S, actors, bases, lk["target"])
        if r is None:
            arr = [(0.0, 0.0)] * n
        elif isinstance(r, tuple):
            arr = [(r[1], r[2])] * n
        else:
            arr = [_angles(a, bs[i], r(i)) for i in range(n)]
            arr = [((y if abs(y) < 150 else 0.0), p) for y, p in arr]       # right behind: do not snap around
        des.append(arr)
    eye_y, eye_p, head_y, head_p, tor_y = ([0.0] * n for _ in range(5))
    for i in range(n):
        t = i / RATE
        ey = ep = hy = hp = ty = 0.0
        for lk, arr in zip(looks, des):
            if t < lk["t"] and lk["t"] > 0.02:
                break
            dy, dp = arr[i]
            hs = lk["head"] if lk["head"] is not None else (0.82 if bead else 0.72 if a.avatar in SMALL else 0.6)
            bsr = lk["body"] if lk["body"] is not None else 0.14
            sp = lk["speed"]
            if lk["t"] <= 0.02:
                we = wh = wb = 1.0
            else:
                we = _ss((t - lk["t"]) / (0.09 / sp))
                wh = _ss((t - lk["t"] - 0.10) / (0.34 / sp))
                wb = _ss((t - lk["t"] - 0.22) / (0.5 / sp))
            ey, ep = ey + (dy - ey) * we, ep + (dp - ep) * we
            hy, hp = hy + (dy * hs - hy) * wh, hp + (dp * hs * 0.8 - hp) * wh
            ty = ty + (dy * bsr - ty) * wb
        hy = max(-HEAD_MAX[0], min(HEAD_MAX[0], hy))
        hp = max(-HEAD_MAX[1], min(HEAD_MAX[1], hp))
        ty = max(-TORSO_MAX, min(TORSO_MAX, ty))
        base_right = -bs[i][2]                                # what other moves already turn the head (drift, look)
        gy = ey - hy - ty - base_right
        gp = ep - hp + bs[i][3] * 0.6
        eye_y[i] = max(-EYE_MAX[0], min(EYE_MAX[0], gy))
        eye_p[i] = max(-EYE_MAX[1], min(EYE_MAX[1], gp))
        head_y[i], head_p[i], tor_y[i] = hy, hp, ty
    # ---- listener reactions: lean toward the one who acts, tilt, a nod now and then
    lean_k, tilt_k, nods = [], [], []
    for r in sorted(act.reacts, key=lambda r: r["t"]):
        if "nod" in r:
            nods.append((r["t"], r["nod"]))
            continue
        t0 = r["t"]
        res = _resolver(S, actors, bases, r["target"])
        ang = 0.0
        if callable(res):
            ang = _angles(a, bs[min(n - 1, max(0, int(t0 * RATE)))], res(min(n - 1, max(0, int(t0 * RATE)))))[0]
        if t0 < 0:
            lean_k.append((0.0, 0.0, (r["lean"], ang)))
            tilt_k.append((0.0, 0.0, r["tilt"]))
        else:
            lean_k.append((t0 + 0.18, 0.55, (r["lean"], ang)))
            lean_k.append((t0 + 1.7, 1.2, (r["lean"] * 0.55, ang)))
            tilt_k.append((t0 + 0.3, 0.5, r["tilt"]))
    lean_k.sort(key=lambda k: k[0])

    def lean_at(t):
        p = rl = 0.0
        for t0, d, (amt, ang) in lean_k:
            if t < t0:
                break
            w = _ss((t - t0) / d) if d > 1e-6 else 1.0
            c = math.cos(math.radians(max(-90, min(90, ang))))
            s_ = math.sin(math.radians(max(-90, min(90, ang))))
            p, rl = p + (amt * c - p) * w, rl + (amt * s_ * 0.8 - rl) * w
        return p, rl

    def arr_at(arr, t):
        f = t * RATE
        i = int(f)
        if i < 0:
            return arr[0]
        if i >= n - 1:
            return arr[-1]
        k = f - i
        return arr[i] * (1 - k) + arr[i + 1] * k

    lc = A.P["leg_comp"]

    def layer(actor, t):
        hy, hp, ty = arr_at(head_y, t), arr_at(head_p, t), arr_at(tor_y, t)
        pitch, roll = lean_at(t)
        nod = 0.0
        for tn, amp in nods:
            if tn <= t <= tn + 0.42:
                nod += amp * math.sin(math.pi * (t - tn) / 0.42) ** 2
        out = {"head.turn": -hy, "head.nod": -hp + nod - 0.4 * pitch, "torso.twist": -ty,
               "head.tilt": _fold(tilt_k, t) + 0.12 * hy}
        if pitch or roll:
            out.update({"torso.pitch": pitch, "torso.roll": roll, "lleg.swing": pitch * lc, "rleg.swing": pitch * lc,
                        "lleg.raise": -roll, "rleg.raise": roll})
        return out
    a.layer(layer)

    # ---- face: lids / brows / mouth each on their own clock
    G = {"lid": (0, 1, 2), "brow": (3, 4), "mouth": (5, 6, 7, 8, 9)}
    plain = {"lid": (-0.05, 0.13), "brow": (-0.01, 0.17), "mouth": (0.03, 0.2)}
    tl = {g: [] for g in G}
    fk = sorted(a.face_keys)
    first = None
    for t, nm in fk:
        if t <= 0.02:
            first = nm
    v0 = EXPR.get(first or "neutral", EXPR["neutral"])
    for t, nm in fk:
        if t <= 0.02:
            continue
        v = EXPR.get(nm or "neutral", EXPR["neutral"])
        st = act.stages.get((round(t, 3), nm))
        for g, idx in G.items():
            t0, d = st[g] if st else (t + plain[g][0], plain[g][1])
            tl[g].append((t0, d, [v[i] for i in idx]))
    for g in tl:
        tl[g].sort(key=lambda k: k[0])

    def face_at(t):
        v = list(v0)
        for g, idx in G.items():
            cur = [v0[i] for i in idx]
            for t0, d, val in tl[g]:
                if t < t0:
                    break
                w = _ss((t - t0) / d)
                cur = [c + (x - c) * w for c, x in zip(cur, val)]
            for i, c in zip(idx, cur):
                v[i] = c
        return v

    # ---- blinks: irregular, own rhythm per friend, and with big changes of gaze
    blinks = list(act.blinks)
    if act.auto_blink:
        rate = 0.8 + ((zlib.crc32(name.encode()) >> 3) % 50) / 100.0
        t = rnd.uniform(0.35, 2.3)
        while t < dur + 0.2:
            blinks.append((t, rnd.uniform(0.16, 0.2)))
            if rnd.random() < 0.15:
                blinks.append((t + rnd.uniform(0.3, 0.4), rnd.uniform(0.16, 0.19)))
            t += rnd.uniform(1.7, 4.4) * rate
        for lk, arr in zip(looks, des):
            i0 = min(n - 1, int(lk["t"] * RATE))
            if lk["t"] > 0.1 and i0 >= 2:
                was = eye_y[i0 - 1] + head_y[i0 - 1] + tor_y[i0 - 1]
                if abs(arr[i0][0] - was) > 22 and rnd.random() < 0.65:
                    blinks.append((lk["t"] + 0.02, 0.17))
    blinks.sort()
    keep = []
    for t, d in blinks:                                    # no blink inside a no-blink window, none too close
        if any(t0 <= t <= t1 for t0, t1 in act.no_blink) and (t, d) not in act.blinks:
            continue
        if keep and t - keep[-1][0] < 0.3 and (t, d) not in act.blinks:
            continue
        keep.append((t, d))

    def closure(t):
        c = 0.0
        for tb, d in keep:
            if tb <= t <= tb + d:
                u = (t - tb) / d
                c = max(c, _ss(u / 0.32) if u < 0.32 else 1.0 if u < 0.52 else 1.0 - _ss((u - 0.52) / 0.48))
        for t0, t1, amt in act.squints:
            if t0 - 0.07 <= t <= t1 + 0.07:
                c = max(c, amt * min(_ss((t - t0 + 0.07) / 0.07), 1.0 - _ss((t - t1) / 0.07)))
        return c

    def wink_at(t):
        w = 0.0
        for tw, side, d in act.winks:
            if tw <= t <= tw + d:
                u = (t - tw) / d
                k = _ss(u / 0.25) if u < 0.25 else 1.0 if u < 0.65 else 1.0 - _ss((u - 0.65) / 0.35)
                if k > abs(w):
                    w = side * k
        return w

    bigs = [(t, next((t2 for t2, nm2 in fk if t2 > t and nm2 != "big_joy"), 1e9)) for t, nm in fk if nm == "big_joy"]

    def big_at(t):                                          # the very big mouth opens over 0.4 s and shuts in 2 frames
        return max((1.0 if t0 <= 0.02 else _ss((t - t0) / 0.4)) * (1.0 - _ss((t - t1) / 0.084)) for t0, t1 in bigs)      # wide open from the beat before

    def cheek_at(t):                                        # full, rolling with every chew, gone with the swallow
        am, ts = act.cheek
        roll = sum(math.sin(math.pi * (t - tc) / dc) ** 2 for tc, dc, *_r in act.chews if tc <= t <= tc + dc)
        return am * (0.62 + 0.38 * roll) * (1.0 - _ss((t - ts + 0.04) / 0.14))

    def act_fn(t):
        v = face_at(t)
        gy, gp = arr_at(eye_y, t), arr_at(eye_p, t)
        if v[0] > 30:
            v[0] += 0.45 * min(gp, 6.0)                     # the lid follows the eye up and down
            c = closure(t)
            if c > 0:
                v[0] += c * (-8 - v[0])
                v[1] += c * (-5 - v[1])
        for tc, dc, am, *shut in act.chews:                 # a chew: the shut lips purse and spread again (values the face
            if tc <= t <= tc + dc:                          # already has: smile, o, and a small slit; never an open mouth)
                q = am * math.sin(math.pi * (t - tc) / dc) ** 2
                if shut:                                    # "shut": the lips never part, they only purse a little
                    v[7] *= 1.0 - 0.8 * q
                    v[9] += 0.45 * q
                    continue
                v[5] -= 0.38 * q * v[5]
                v[7] *= 1.0 - 0.9 * q
                v[9] += 0.6 * q
        w = wink_at(t)
        if w:                                               # a wink: the cheek and brow on that side help
            v[7] += 0.15 * abs(w)
        return [round(x, 3) for x in v] + [round(w, 3), round(gy, 2), round(gp, 2)] + ([round(big_at(t), 3)] if bigs else [0.0] if act.cheek else []) + ([round(cheek_at(t), 3)] if act.cheek else [])
    a.act_fn = act_fn
    a._act_dbg = dict(eye_y=eye_y, eye_p=eye_p, head_y=head_y, tor_y=tor_y, blinks=keep)
