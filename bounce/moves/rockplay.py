"""FILM 4 "The Walking Rock" (2026-12-26): the plan keys that stage Duru as the rock, his cover, the drum and the riders.

plan.json, top level:   "avatars": "assets/avatars_film4"      (his model with the shell lives there)
                        "rocks": {"<act>": {...}}              one act = one stretch of story time that runs on through the cuts
plan.json, in a beat:   "rock": {"act": "<act>", ...}          this beat shows that act
Nothing here is loaded for a plan without these keys. All keys, with examples: studio/reviews/walking_rock/HANDOVER.md

Numbers: moves/rock_duru.py (Duru, clumps, plug, drum), moves/rock_ride.py (riders). Drawing: render/rockfx.py.
"""
import copy
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(os.path.dirname(HERE), "core")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import act as A  # noqa: E402
import acting as AC  # noqa: E402
import anim  # noqa: E402
import hillplay as HP  # noqa: E402
import kidjump as KJ  # noqa: E402
import rock_duru as D  # noqa: E402
import rock_ride as RD  # noqa: E402

FPS, SIZE = D.FPS, D.SIZE
_info = AC.avatar_info(D.AVATAR)                               # where his eyes are (the kit's rule is for heads over the feet)
_info.update(eye_y=4.35 * SIZE, eye_z=2.75 * SIZE)


# ------------------------------------------------------------------ times and acts

def when(plan, v):
    """a time in the video: seconds, or "L14w0" = the start of word 0 of line 14 (lines count from 1, words from 0), "L16w1e" = the word's end; both with +x / -x"""
    if v is None or isinstance(v, (int, float)):
        return v
    m = re.match(r"^L(\d+)w(\d+)(e?)\s*([+-]\s*[\d.]+)?$", str(v).strip())
    if not m:
        raise ValueError('rock: time %r: seconds or "L14w0+0.1"' % (v,))
    b = plan.p["beats"][int(m.group(1)) - 1]
    k = min(int(m.group(2)), len(b["_wt"]) - 1)
    t = b["_wt"][k]
    if m.group(3):
        t = min((q[1] for q in plan.tm["times"] if abs(q[0] - t) < 1e-6), default=t + 0.38) if plan.tm else t + 0.38
    return t + (float(m.group(4).replace(" ", "")) if m.group(4) else 0.0)


def snap(t):
    """a contact falls on a drawn frame"""
    return round(t * FPS) / FPS


def act(plan, name):
    """the act, built once per plan"""
    acts = plan.__dict__.setdefault("_rocks", {})
    if name in acts:
        return acts[name]
    if name not in plan.p.get("rocks", {}):
        raise ValueError("rock: no act %r in the plan's \"rocks\"" % name)
    c = plan.p["rocks"][name]
    T = lambda v: when(plan, v)                              # noqa: E731
    after = act(plan, c["after"]) if c.get("after") else None
    kind = c.get("kind", "rock")
    if kind == "wake":
        times = {k: T(v) for k, v in c.items() if k in list(D.WAKE) + ["duck", "hop", "slide", "slide2"] and k != "step"}
        a = D.Wake(T(c["pop"]), at=c.get("at"), after=after, talk=[(T(p), T(q)) for p, q in c.get("talk", [])], shake=T(c.get("shake")), **times)
        if c.get("shut_until_yawn"):                         # his eyes stay shut from the pop to the yawn: half open and looking aside reads as annoyed
            a.faces = [k for k in a.faces if not (k[1] == "sleepy" and k[0] < a.T["yawn"])]
    elif kind in ("rock", "awake"):
        at = c.get("at")
        if after is not None:
            s = after.state(after.end + 2.0)
            at = (float(s["root"][0]), float(s["root"][1]), math.degrees(s["yaw"]))
        w = dict(c["walk"]) if c.get("walk") else None
        if w:
            if w.get("beats"):
                w["beats"] = [snap(T(v)) for v in w["beats"]]
            if "start" in w:
                w["start"] = T(w["start"])
        dr = dict(c["drum"]) if c.get("drum") else None
        if dr and isinstance(dr.get("ground"), dict):          # {"near": [x, y, turn]}: in the grass beside him
            s = D.Rock(at=at, line=c.get("line"), u=c.get("u", 0.0), awake=kind == "awake").state(0.0)
            q = dr["ground"]["near"]
            v = s["root"] + D.rz(math.degrees(s["yaw"])) @ np.array([q[0], q[1], 0.0])
            dr["ground"] = (float(v[0]), float(v[1]), math.degrees(s["yaw"]) + (q[2] if len(q) > 2 else 0.0))
        if dr and dr.get("set_down"):
            q = dr["set_down"]
            dr["set_down"] = (T(q[0]), T(q[1]), T(q[2]), float(q[3]) if len(q) > 3 else 0.42)
        a = D.Rock(at=at, line=c.get("line"), u=c.get("u", 0.0), awake=kind == "awake", wiggles=[(T(p), int(q)) for p, q in c.get("wiggles", [])],
                   throws=[(snap(T(q[0])), q[1], q[2]) for q in c.get("throws", [])],
                   snores=[(T(q[0]), q[1] if len(q) > 1 else 0.7, q[2] if len(q) > 2 else 0.05) for q in c.get("snores", [])],
                   up=T(c.get("up")), standing=c.get("standing"), walk=w, drum=dr)
        a.talk = [(T(p), T(q)) for p, q in c.get("talk", [])]
        if a.awake and a.talk:                               # his words: one opening for every syllable, the closed smile between them
            for t0, t1 in a.talk:
                k = t0
                while k < t1 - 0.05:
                    a.faces += [(k, c.get("talk_face", "kind_talk")), (min(t1, k + 0.15), "kind")]
                    k += 0.24
    else:
        raise ValueError("rock: act kind %r (rock, wake, awake)" % kind)
    acts[name] = a
    return a


# ------------------------------------------------------------------ the top of the rock

_TOP = {}


class Top:
    """the surface friends stand on, in the world"""

    def __init__(self, ac):
        self.act = ac
        k = "shell" if ac.awake else "cover"
        if k not in _TOP:
            _TOP[k] = RD.Ground(k)
        self.G = _TOP[k]

    def world(self, x, y, T):
        """a spot of the shell's frame (x to his right, y forward) -> the world"""
        s = self.act.state(T)
        R, c = s["base"]
        p = np.array([x, y, float(self.G.top(x, y)) * s["swell"]])
        return s["root"] + D.rz(math.degrees(s["yaw"])) @ (c + R @ p) * SIZE

    def height(self, X, Y, T):
        """world height of the rock over (X, Y); None beside it"""
        s = self.act.state(T)
        R, c = s["base"]
        q = (D.rz(-math.degrees(s["yaw"])) @ np.array([X - s["root"][0], Y - s["root"][1], 0.0])) / SIZE - [c[0], c[1], 0]
        t = float(self.G.top(q[0], q[1]))
        if t < -8 or t != t:
            return None
        p = R @ np.array([q[0], q[1], t * s["swell"]])
        return float(s["root"][2] + (c[2] + p[2]) * SIZE)

    def under(self, a, X, Y, yaw, T):
        """... under a standing friend's two feet (the mean of both; the soft earth gives a little)"""
        k = getattr(a, "size", 1.0)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        h = [self.height(X + (sx * c - 0.12 * s) * k, Y + (sx * s + 0.12 * c) * k, T) for sx in (-0.42, 0.42)]
        h = [v for v in h if v is not None]
        return sum(h) / len(h) - 0.02 if h else None


# ------------------------------------------------------------------ one beat

class _Fn(anim.Channel):
    """a channel that is worked out, not keyed (where Duru and the riders are)"""

    def __init__(self, fn):
        super().__init__(0.0)
        self.fn = fn

    def sample(self, t):
        return self.fn(t)

    def key(self, *a, **k):
        pass


def spot(ac, T, x, y):
    """a point beside him (x to his right, y ahead, studs from the middle of the shell) -> world x, y"""
    s = ac.state(T)
    p = s["root"] + D.rz(math.degrees(s["yaw"])) @ np.array([x, y, 0.0])
    return float(p[0]), float(p[1])


def places(plan, b, T0):
    """called at the start of build_beat: fills "place" for everybody the "rock" key names, and turns {"near": [x, y]} into world points"""
    cfg = b["rock"]
    ac = act(plan, cfg["act"])
    yaw = math.degrees(ac.state(T0)["yaw"])
    pl = b.setdefault("place", {})
    pl.setdefault(cfg.get("as", "duru"), [0.0, 0.0, 0.0])
    for w, v in cfg.get("near", {}).items():
        x, y, a = (list(v) + [0.0])[:3]
        pl[w] = [*spot(ac, T0, x, y), yaw + a]
    top = Top(ac)
    for w, v in cfg.get("on", {}).items():
        x, y, a = (list(v) + [0.0])[:3]
        p = top.world(x, y, T0)
        pl[w] = [float(p[0]), float(p[1]), yaw + a]
    for w in cfg.get("riders", {}):
        pl.setdefault(w, [0.0, 0.0, 0.0])
    for d in b.get("do", []):
        if isinstance(d.get("to"), dict) and "near" in d["to"]:
            d["to"] = list(spot(ac, T0, *d["to"]["near"]))
    for d in cfg.get("jumps", []):
        if isinstance(d.get("to"), dict) and "near" in d["to"]:
            d["to"] = list(spot(ac, T0, *d["to"]["near"]))
    hill = b.get("ground", plan.p.get("ground")) == "hill"
    for d, k in [(p, "pos") for p in b.get("props", [])] + [(d, "target") for d in b.get("do", [])]:     # a thing beside him, and eyes that look at it
        if isinstance(d.get(k), dict) and "near" in d[k]:
            x, y = spot(ac, T0, *d[k]["near"][:2])
            d[k] = [round(x, 3), round(y, 3), round(HP.ground(x, y) if hill else 0.0, 3)]
    for sh in b.get("shots", []):
        if isinstance(sh.get("on"), dict) and "near" in sh["on"]:
            x, y = spot(ac, T0, *sh["on"]["near"][:2])
            sh["on"] = dict(x=x, y=y, yaw=yaw, z=sh["on"].get("z", 0.0))
        if isinstance(sh.get("to_on"), dict) and "near" in sh["to_on"]:
            sh["to_on"] = dict(zip("xy", spot(ac, T0, *sh["to_on"]["near"][:2])))


def _contact(S, a, b, t0=-1.0, t1=1e9):
    if not hasattr(S, "contacts"):
        S.contacts = []
    S.contacts.append(((a, b), t0, t1))


def _box(pts):
    q = np.array(pts)
    return tuple(map(float, q.min(0))), tuple(map(float, q.max(0)))


def _late(a, ride, w, sit, T0, seated):
    """a friend who stands on the rock until sit[0] and has sat down at sit[1]: a small hop, the legs come forward, the body turns to the seat"""
    t0, t1 = sit
    own = {c: a.ch[c] for c in ("root.x", "root.y", "root.z", "root.yaw")}
    raw, seat = [0], {}

    def stand(t):
        raw[0] += 1
        try:
            return type(a).world(a, t)
        finally:
            raw[0] -= 1

    def part(c):
        def fn(t):
            if raw[0] or t <= t0:
                return own[c].sample(t)
            if round(t, 5) not in seat:
                seat[round(t, 5)] = ride.actor(w, T0 + t)
            s = seat[round(t, 5)]
            v = dict(zip(("root.x", "root.y", "root.z"), s["loc"]), **{"root.yaw": math.degrees(s["yaw"])})[c]
            k = D.ss((t - t0) / (t1 - t0)) if t < t1 else 1.0
            o = own[c].sample(t)
            return o + (v - o) * k if c != "root.yaw" else o + ((v - o + 180) % 360 - 180) * k
        return fn
    for c in own:
        a.ch[c] = _Fn(part(c))

    def world(t):
        if t <= t0:
            return stand(t)
        q = seated(t)
        if t >= t1:
            return q
        p, u = stand(t), (t - t0) / (t1 - t0)
        k = D.ss(u)
        mix = lambda x, y: x + (y - x) * k                       # noqa: E731
        turn = (q["yaw"] - p["yaw"] + math.pi) % (2 * math.pi) - math.pi
        loc = [mix(x, y) for x, y in zip(p["loc"], q["loc"])]
        loc[2] += 0.45 * 4 * u * (1 - u)
        return dict(loc=tuple(loc), yaw=p["yaw"] + turn * k, eul={n: tuple(mix(x, y) for x, y in zip(p["eul"][n], q["eul"][n])) for n in q["eul"]}, pose=q["pose"],
                    bend={n: mix(p["bend"].get(n, 0.0), q["bend"].get(n, 0.0)) for n in set(p["bend"]) | set(q["bend"])})
    a.world, a.stand = world, stand
    a.feet_off = [(t0, 1e9)]


CARRY = {"larm.swing": 37.0, "rarm.swing": 37.0, "larm.raise": 11.0, "rarm.raise": 11.0, "larm.twist": 19.0, "rarm.twist": 19.0, "larm.elbow": 30.0, "rarm.elbow": 30.0}


def _brought(a, c, T0):
    """the drum between the two hands of a friend who stands, walks or jumps; then over to its place while he sits down -> fn(film time, place on the rock)"""
    import gesture as G
    t0, t1 = c["sit"]
    arms = dict(CARRY, **(c["brings"] if isinstance(c["brings"], dict) else {}))
    a.post.append(lambda actor, t, p: p.update(arms))
    seen = {}

    def fn(T, spot):
        t = T - T0
        key = (round(t, 5), len(a.layers), sum(len(c.keys) for c in a.ch.values() if hasattr(c, "keys")))
        if key not in seen:                                    # (the state of the rock is asked for hundreds of times a frame)
            w = a.stand(t)
            seen[key] = w, [G._fist(a.avatar, sd, w["pose"]) for sd in (-1, 1)]
        w, q = seen[key]
        k = getattr(a, "size", 1.0)
        m = np.array([(q[0][i] + q[1][i]) / 2 for i in range(3)]) * k + [0, 0.12, -0.62]
        p = np.array(w["loc"]) + D.rz(math.degrees(w["yaw"])) @ m
        tip = D.rx(-0.5 * w["pose"]["torso.pitch"])
        Q = D.quat(D.rz(math.degrees(w["yaw"])) @ tip)
        if t <= t0:
            return [p.tolist(), Q, [1, 1, 1]]
        u = min(1.0, (t - t0) / (t1 - t0))
        s = D.ss(u)
        b = np.array(spot[0])
        g = np.array(Q) * (1 if np.dot(Q, spot[1]) >= 0 else -1) * (1 - s) + np.array(spot[1]) * s
        v = p + (b - p) * s
        v[2] += 0.30 * 4 * u * (1 - u)
        return [v.tolist(), (g / np.linalg.norm(g)).tolist(), [1, 1, 1]]
    return fn


def _warn(said, i):
    def say(t):
        said.append(t)
        print("beat %2d %s" % (i, t), flush=True)
    return say


def stage(plan, b, i, S, actors, at, T0):
    """called by tools/plan_story.build_beat before the shots (a beat with the key "rock")"""
    cfg = b["rock"]
    ac = act(plan, cfg["act"])
    who = cfg.get("as", "duru")
    acting = b.get("acting", plan.p.get("acting"))
    n = int(round(S.duration * FPS))
    if not hasattr(S, "fx_problems"):
        S.fx_problems = []
    said = _warn(S.fx_problems, i)
    jumps = sorted((dict(j, t=j["at"] if isinstance(j.get("at"), (int, float)) else at(j.get("at", 0.0))) for j in cfg.get("jumps", [])), key=lambda j: j["t"])      # a number may be under 0: the picture begins in the jump
    av = anim.sized(D.AVATAR, SIZE)
    du = actors[who]
    if str(du.avatar) != D.AVATAR:
        raise ValueError('rock: cast %r must be "%s" in this film' % (who, D.AVATAR))
    du.avatar, du.size = av, SIZE

    # ---- friends who stand on the rock, jump onto it or down from it
    ac = copy.copy(ac)
    top = Top(ac)
    floor = {}                                                    # who -> [(t0, t1, "on" | "off" | (from, to))]
    for w in cfg.get("on", {}):
        floor[w] = [(-1.0, "on")]
    knocks = []
    for j in jumps:
        a, t = actors[j["who"]], j["t"]
        h = j.get("height", 1.9)
        onto = isinstance(j["to"], dict)
        t_up = t + KJ.CROUCH
        air = KJ.air_time(h * a.size)
        tl = snap(T0 + t_up + air) - T0                             # the feet meet the rock on a drawn frame
        t += tl - (t_up + air)
        to = tuple(map(float, top.world(*j["to"]["rock"], T0 + tl)[:2])) if onto else tuple(j["to"])
        t_up = t + KJ.CROUCH
        KJ.splash_jump(a, t, height=h, scene=S, to=to, splash=False, spread=j.get("spread", 1.0))      # spread: how wide the arms go (a friend sits close by: 0.4)
        fl = floor.setdefault(j["who"], [(-1.0, "off")])
        fl.append((t_up, (fl[-1][1], "on" if onto else "off", tl)))
        fl.append((tl, "on" if onto else "off"))
        if onto:
            knocks.append(T0 + tl)
        S.effect(tl, "sfx", name="hit_soft_light", gain=0.5)
        j.update(tl=tl, xy=to, onto=onto)
    ac.knocks = list(getattr(ac, "knocks", ())) + knocks
    top.act = ac
    hill = b.get("ground", plan.p.get("ground")) == "hill"

    def rise(a, t):
        """how much higher than the grass the floor under this friend is"""
        st = [f for f in floor[a.name] if f[0] <= t][-1][1]
        X, Y, yaw = (a.value("root." + c, t) for c in ("x", "y", "yaw"))
        g = HP.floor(a, t) if hill else 0.0

        def lev(k, x, y, tt):
            v = top.under(a, x, y, yaw, T0 + tt) if k == "on" else None
            return 0.0 if v is None else v - (HP.soft_ground(x, y) if hill else 0.0)
        if isinstance(st, tuple):
            t0, t1 = [f[0] for f in floor[a.name] if f[0] <= t][-1], st[2]
            u = min(1.0, (t - t0) / (t1 - t0))
            x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
            x1, y1 = a.value("root.x", t1), a.value("root.y", t1)
            z0 = lev(st[0], x0, y0, t0) + (HP.soft_ground(x0, y0) if hill else 0.0)
            z1 = lev(st[1], x1, y1, t1) + (HP.soft_ground(x1, y1) if hill else 0.0)
            return z0 + (z1 - z0) * u - g
        return lev(st, X, Y, t)
    for w in floor:
        a = actors[w]
        a.layer(lambda actor, t: {"root.z": rise(actor, t)})
        old = getattr(a, "floor_fn", None)
        a.floor_fn = lambda t, _a=a, _o=old: (_o(t) if _o else 0.0) + rise(_a, t)
        _contact(S, who, w)
    for j in jumps:                                               # do the feet clear the edge of the rock on the way?
        a = actors[j["who"]]
        t0, worst = j["tl"] - KJ.air_time(j.get("height", 1.9) * a.size), 9.0
        for k in range(1, 20):
            t = t0 + (j["tl"] - t0) * k / 20
            u = k / 20
            z = 4 * j.get("height", 1.9) * a.size * u * (1 - u) + rise(a, t) + (HP.floor(a, t) if hill else 0.0)
            X, Y = a.value("root.x", t), a.value("root.y", t)
            r = [top.height(X + dx, Y + dy, T0 + t) for dx in (-0.45, 0, 0.45) for dy in (-0.45, 0, 0.45)]
            r = [v for v in r if v is not None]
            if r and 0.08 < u < 0.92:
                worst = min(worst, z - max(r) + 0.25)                # (the edges are round and the legs are drawn up)
        if worst < 0:
            said("rock: %s's jump at %.2f s goes %.2f studs through the edge of the rock: jump higher or start closer" % (j["who"], j["t"], -worst))
    for w in cfg.get("touch", []):
        _contact(S, who, w)

    # ---- the riders
    ride, cache = None, {}
    if cfg.get("riders"):
        fr = {}
        for w, c in cfg["riders"].items():
            c, kind = dict(c or {}), str(actors[w].avatar)
            c["avatar"] = kind
            if c.get("arms") == "drum" and not (c.get("right") or c.get("left")):      # the band: Sori on every footfall, Pado's hands in turn, twice as fast
                c.update(dict(right="steps") if kind == "sori" else dict(right="steps", left="half"))
            if c.get("sit"):                                         # stands (or lands) on the rock first, sits down from t0 to t1
                c["sit"] = [at(q) for q in c["sit"]]
            if c.get("drop"):
                c["drop"] = [T0 + at(c["drop"][0]), c["drop"][1]]
            c["hops"] = [(T0 + at(q[0]), q[1], q[2] if len(q) > 2 else 0.26) for q in c.get("hops", [])]
            if c.get("taps"):
                c["taps"] = [snap(T0 + at(q)) for q in c["taps"]]
            for k in ("right", "left"):
                v = c.get(k)
                if v in ("steps", "half"):
                    if not ac.lands:
                        raise ValueError("rock: %r hits on the steps, but the act %r does not walk" % (w, cfg["act"]))
                    v = [q - (ac.step / 2 if v == "half" else 0.0) for q in ac.lands]
                elif v:
                    v = [T0 + at(q) for q in v]
                c[k] = [snap(q) for q in v if not c.get("drop") or q > c["drop"][0] + 0.25] if v else None
            fr[w] = c
        for w, c in fr.items():                                      # he brings the drum in both hands and puts it down in the middle as he sits
            if c.get("brings"):
                t0, t1 = c["sit"]
                h0 = 0.30
                low = lambda T, _a=T0 + t0, _b=T0 + t1 + 0.10: h0 * (1 - D.ramp(_a, _b, T))      # noqa: E731
                ac.drum_ = dict(ac.drum_, set_down=(T0 + t0, T0 + t0, T0 + t1 + 0.10, h0))
                ac.carry = (_brought(actors[w], c, T0), T0 + t1 + 0.12, low)
        ride = RD.Ride(ac, fr, T0, n)
        S.rock_ride = ride

        def look(w, t):
            p = actors[w].sample(t)
            return (p["head.turn"], p["head.nod"], p["head.tilt"]), (p["torso.pitch"], p["torso.roll"]), p

        def rider_world(w):
            a = actors[w]
            free = ride.f[w].get("arms") == "free"

            def world(t):
                key = (w, round(t, 5), len(a.layers), sum(len(c.keys) for c in a.ch.values()), w in ride._arms)
                if key not in cache:
                    head, torso, p = look(w, t)
                    arms = {sd: tuple(p[g + "." + c] for c in ("swing", "raise", "twist", "elbow")) for sd, g in ((1, "rarm"), (-1, "larm"))} if free else None
                    s = ride.actor(w, T0 + t, head, torso, arms)
                    eul = {k: tuple(v) for k, v in s["joints"].items()}
                    p.update({"root.x": s["loc"][0], "root.y": s["loc"][1], "root.z": s["loc"][2], "root.yaw": math.degrees(s["yaw"]), "torso.twist": 0.0,
                              "torso.pitch": -math.degrees(eul["Torso"][0]), "torso.roll": math.degrees(eul["Torso"][1]),
                              "head.turn": math.degrees(eul["Head"][2]), "head.nod": -math.degrees(eul["Head"][0]), "head.tilt": math.degrees(eul["Head"][1])})
                    cache[key] = dict(loc=tuple(s["loc"]), yaw=s["yaw"], eul=eul, pose=p, bend=s["bend"])
                return cache[key]
            return world
        for w in ride.f:
            a = actors[w]
            path = {}
            sit = ride.f[w].get("sit")
            if sit:
                _late(a, ride, w, sit, T0, rider_world(w))
                _contact(S, who, w)
                continue

            def spot(t, _w=w, _m=path):                         # where the seat is, without the sway of the head and arms
                k = round(t, 5)
                if k not in _m:
                    s = ride.actor(_w, T0 + t)
                    _m[k] = (s["loc"][0], s["loc"][1], s["loc"][2], math.degrees(s["yaw"]))
                return _m[k]
            for k, c in enumerate(("root.x", "root.y", "root.z", "root.yaw")):
                a.ch[c] = _Fn(lambda t, _k=k, _f=spot: _f(t)[_k])
            a.world = rider_world(w)
            a.feet_off = [(-1.0, 1e9)]
            _contact(S, who, w)
            if str(a.avatar) == "sori" and ride.f[w].get("right") and not any(h[0] == "drum_stick" for h in getattr(a, "held", ())):
                a.held = list(getattr(a, "held", ())) + [["drum_stick", 0.0, 99.0]]
        for p in ride.f:
            for q in ride.f:
                if p < q:
                    _contact(S, p, q)

    # ---- Duru himself
    zero = {k: (0.0, 0.0, 0.0) for k in ("Torso", "Head") + D.FEET}

    def state(t):
        key = ("duru", round(t, 5), len(du.layers), sum(len(c.keys) for c in du.ch.values()))
        if key not in cache:
            p = du.sample(t)
            s = ac.state(T0 + t, (p["head.turn"], p["head.nod"], p["head.tilt"]))
            q, Q, k = (np.zeros(3), np.eye(3), 1.0)
            for part in ("Torso", "Head"):
                l_, u_, s_ = s["J"][part]
                w_, x, y, z = u_
                M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w_ * z), 2 * (x * z + w_ * y)], [2 * (x * y + w_ * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w_ * x)],
                              [2 * (x * z - w_ * y), 2 * (y * z + w_ * x), 1 - 2 * (x * x + y * y)]])
                q, Q, k = q + Q @ np.array(l_) * k, Q @ M, k * s_
            s["neck"] = s["root"] + D.rz(math.degrees(s["yaw"])) @ q * SIZE
            s["head"] = s["neck"] + D.rz(math.degrees(s["yaw"])) @ Q @ np.array([0, 0.15, 1.05]) * SIZE
            p.update({"root.x": float(s["root"][0]), "root.y": float(s["root"][1]), "root.z": float(s["root"][2]), "root.yaw": math.degrees(s["yaw"])})
            s["pose"] = p
            cache[key] = s
        return cache[key]
    base = {}

    def root(t):
        k = round(t, 5)
        if k not in base:
            s = ac.state(T0 + t)
            base[k] = (float(s["root"][0]), float(s["root"][1]), float(s["root"][2]), math.degrees(s["yaw"]))
        return base[k]
    for k, c in enumerate(("root.x", "root.y", "root.z", "root.yaw")):
        du.ch[c] = _Fn(lambda t, _k=k: root(t)[_k])

    def out(t):
        """is his head outside (else the rock itself is the subject)"""
        return ac.awake or (isinstance(ac, D.Wake) and T0 + t > ac.T["out"] + 0.1)

    def world(t):
        s = state(t)
        return dict(loc=tuple(map(float, s["root"])), yaw=s["yaw"], eul=zero, pose=s["pose"], bend={})

    def bounds(t, hair=0.6):
        s = state(t)
        R, c = s["base"]
        Rz = D.rz(math.degrees(s["yaw"]))
        hx, hy, hz = (2.6, 2.4, 2.6) if ac.covered and not (isinstance(ac, D.Wake) and T0 + t > ac.T["slide2"] + 0.4) else (2.45, 2.25, 2.4)
        P = [s["root"] + Rz @ (c + R @ np.array([hx * math.cos(a), hy * math.sin(a), z])) * SIZE for a in np.linspace(0, 2 * math.pi, 16) for z in (-0.1, hz)]
        lo, hi = _box(P)
        lo = (lo[0], lo[1], min(lo[2], float(s["root"][2])))
        head = s["head"] if out(t) else s["root"] + Rz @ (c + R @ np.array([0, 0, 1.5])) * SIZE
        if out(t):
            f = s["neck"] + Rz @ np.array([0, 0.9, 0]) * SIZE
            lo = (min(lo[0], float(f[0])), min(lo[1], float(f[1])), lo[2])
            hi = (max(hi[0], float(f[0])), max(hi[1], float(f[1])), hi[2])
        return dict(min=lo, max=hi, head=tuple(map(float, head)), top=max(hi[2], float(s["head"][2]) + 1.25 * SIZE) if out(t) else hi[2])
    du.world, du.bounds, du.feet_off = world, bounds, [(-1.0, 1e9)]
    if cfg.get("faces", True) and not any(d.get("who") == who and d.get("face") for d in b.get("do", [])):
        keys = sorted(ac.faces + [(T0 + at(t), f) for t, f in cfg.get("more_faces", [])], key=lambda k: k[0])
        first = [f for t, f in keys if t <= T0 + 0.02]
        mine = [(0.0, first[-1] if first else keys[0][1])] + [(t - T0, f) for t, f in keys if T0 + 0.02 < t < T0 + S.duration]
        for t, f in mine:
            if acting and t > 0 and ("talk" in f or "yawn" in f or f == "sleepy"):
                AC.get(du).stage(t, f, lid=0.0, brow=0.0, mouth=0.0, d=(0.12, 0.16, 0.13 if "yawn" in f else 0.07))      # his words and the yawn: quicker than a change of mood
            else:
                du.face(t, f)
    if acting and not ac.awake:
        AC.get(du).listen = isinstance(ac, D.Wake)

    # ---- the rock and the drum as things a shot can ask for ("on": "prop:rock", "prop:drum") and eyes can look at ("target": "prop:drum")
    drum = cfg.get("drum", True)
    grid = [ac.state(T0 + k / FPS) for k in range(n + 1)]
    path = [(k / FPS, float(s["root"][0]), float(s["root"][1]), math.degrees(s["yaw"]), float(s["root"][2])) for k, s in enumerate(grid)]
    z = 3.4 if grid[0]["base"][1][2] > 0.5 else 2.6
    S.props.append(dict(kind="frame", name="rock", pos=(path[0][1], path[0][2], path[0][4]), size=(5.2, 4.8, z), yaw=path[0][3], path=path))
    if drum:
        path = [(k / FPS, *map(float, s["drum"][0][:2]), 0.0, float(s["drum"][0][2])) for k, s in enumerate(grid)]
        S.props.append(dict(kind="frame", name="drum", pos=(path[0][1], path[0][2], path[0][4]), size=(1.45, 1.45, 0.96), yaw=0, path=path))

    # ---- what the renderer needs on top of the usual bake
    r5 = lambda v: [round(float(q), 5) for q in v]           # noqa: E731
    r6 = lambda J: {k: [r5(p), [round(float(x), 6) for x in q], round(float(s), 6)] for k, (p, q, s) in J.items()}      # noqa: E731

    def bake(fps=30):
        S.prepare()
        if ride and not ride._arms:
            ride.solve(lambda w, k: look(w, k / FPS)[:2])
            for w, sides in ride.stat.items():
                for sd, st in sides.items():
                    ok = np.array([ride.goals(w, T0 + k / FPS, 0)[1].get(sd, 0) <= 0 for k in range(n)])
                    miss, face = np.abs(st[:, 1])[ok].max(initial=0), st[:, 3][ok].max(initial=0)
                    if miss > 0.08 or face > 0.05:
                        said("rock: %s's %s hand does not get there (misses by %.2f, %.2f into the face): turn the head less" % (w, "right" if sd > 0 else "left", miss, face))
        data = type(S).bake(S, fps)
        cov = bool(ac.covered)
        for k, f in enumerate(data["frames"]):
            t = k / fps
            s = state(t)
            f["rock"], f["sway"], f["flat"] = {who: r6(s["J"])}, round(float(s["sway"]), 5), s["flat"]
            if drum:
                p, q, sc = s["drum"]
                if any(a_ - 1e-3 <= t < b_ - 1e-3 for a_, b_ in cfg.get("drum_out", [])):       # "drum_out": [[from, to]], seconds of the beat: a close shot where the drum would peek out behind his head
                    p = (p[0], p[1], p[2] - 60.0)
                f["drum"] = [r5(p), [round(float(x), 6) for x in q], r5(sc)]
            if s.get("pieces"):
                f["pieces"] = {m: [r5(p), [round(float(x), 6) for x in q], r5(sc)] for m, (p, q, sc) in s["pieces"].items()}
                f["sway_plug"], f["crust"] = s["sway_plug"], round(float(s["crust"]), 5)
            if ride:
                f["hit"] = [h for w in ride.f for h in ride.hits_at(w, T0 + t)]
        data["rock4"] = {who: cov}
        data["puffs"] = [dict(f=int(math.ceil((p["t"] - T0) * fps - 1e-6)) + 1, pos=r5(p["pos"]), size=p["size"], n=p["n"])
                         for p in ac.puffs if -0.4 < p["t"] - T0 < S.duration]
        data["puffs"] += [dict(f=int(round(j["tl"] * fps)) + 1, pos=[round(j["xy"][0] + dx, 4), round(j["xy"][1] + dy, 4), round(float((top.height(*j["xy"], T0 + j["tl"]) if j["onto"] else HP.ground(*j["xy"]) if hill else 0.0) or 0.0), 4)],
                               size=0.15, n=5) for j in jumps for dx, dy in ((0.35, 0), (-0.35, 0))]
        if ride:
            data["seats"] = list(ride.f)
        return data
    S.bake = bake
