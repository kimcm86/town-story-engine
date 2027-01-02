"""Automatic staging: plan.json (beats: line, place, marks, actions, optional shots) -> animated segments.

A clip folder with plan.json gets this story.py (make_video.py writes it):

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import plan_story
    FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))

plan.json
{
  "cast": {"leo": "red", "mia": "mia"},                 role -> avatar (assets/avatars_classic/<avatar> preferred)
  "beats": [
    {"text": "In this world, when you fall for someone, you literally fall.",   exact script words, in order
     "set": "school_front",                                                     render/sets.py, sets_school, setlib
     "place": {"leo": [-7, 0.5, -90], "mia": [9, -1.5, 90]},                    x, y, yaw (yaw 0 faces the camera +y)
     "do": [{"who": "leo", "do": "run", "to": [-0.5, 0.5], "at": "w0"},
            {"who": "leo", "do": "face", "face": "love", "at": "w5"},
            {"who": "leo", "do": "fall", "at": "w9"}],                          fall: the IMPACT lands at that word
     "shots": [{"at": "w0", "on": "leo", "size": "medium", "height": "chest", "az": 45, "follow": true}],  optional
     "life": [4, 2],            extras: walkers, idle groups (default from the set; [0, 0] = nobody)
     "bus": "w2",               a school bus passes behind (school_front)
     "sfx": [["sparkle", "w5", 0.5]],
     "fx": [{"type": "snow", "amount": "light"}],   screen effects: snow | rain, amount light | medium (core/fx.py)
     "look": "hall_night"}      optional look override
  ],
  "kids_look": "toon3d"         written by `make_video.py new`: the look of kids_* sets in this plan (see NEW_PLAN_KIDS_LOOK)
}

"at": "wN" = start of the beat's N-th word (0-based), "wN+0.3" / "wN-0.2" offsets, or seconds from the beat start.
Verbs: walk run scurry carry (to [x,y], "stop": false keeps walking), fall (face, direction), fall_back,
drop (height: falls out of the sky, impact at "at"), sink (to/by, slam), pop (out of the floor), slide (dist, after a fall), backwards (dist, dur), get_up,
help_up (target), jump (dx, dy, height), hop, pose (pose, face), look (turn, nod), nod, shock, wave (side),
point (xy), face (face), turn (yaw), alive (until), hide, show, sfx (name, gain), hold (item), sit (on), stand,
lie, sleep (on: bed), eat (item, until), ride (to, until), give (to, item), climb (to z, dur),
break (item, into: snaps a held item in two hands, e.g. cookie -> cookie_pieces). See STORY_PIPELINE "Using the set".
Sled kit (STORY_PIPELINE 8, "Sled"): sit "on": "sled1" (a prop seat: rides the prop's path; "seated": true = already
sitting), a prop with "tow": "<who>" follows that walker, climb raises the floor under a walker (hills).
Kids motion kit (opt-in, STORY_PIPELINE section 8): "motion": "smooth" + "from": "moving" / "through": true on
walk / run, ready, leap, splash, swing, faces joy_open / grin_open, smooth camera shots ("cam": zoom_out ...).
Acting kit (opt-in, STORY_PIPELINE section 8, "Acting kit"): "acting": true (plan or beat) = eye direction, natural
blinks and listening friends; verbs look_at, blink, wink, lids, focus, surprise, resolve, worry, shy, relief, cheek,
hands_together, hug_turn, reach, lean_in, arm_around, present.
Actors with no actions in a beat stay alive (breathing). Shots: omitted -> automatic coverage (a cut every
<= 2.2 s, size/angle variety, follow on walkers, a low kick shot on every fall, a punch on reactions).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import walk as W  # noqa: E402
import jump as J  # noqa: E402
import fall as FL  # noqa: E402
import sit as SI  # noqa: E402
import act as A  # noqa: E402
import shots as C  # noqa: E402
import crowd  # noqa: E402
import setinfo  # noqa: E402
import propinfo  # noqa: E402
import use as U  # noqa: E402
import flow as FLW  # noqa: E402
import swing as SW  # noqa: E402
import kidjump as KJ  # noqa: E402
import ritual as RIT  # noqa: E402
import heights as HT  # noqa: E402
import gesture as GS  # noqa: E402
import carry as CY  # noqa: E402
import sledplay as SLP  # noqa: E402
import hillplay as HP  # noqa: E402
import nyplay as NYP  # noqa: E402

F = anim.F30
FPS = 24
AUTO = [("medium", "chest", 20), ("wide", "chest", -35), ("close", "chest", 10), ("medium", "high", 55),
        ("medium", "ground", -50), ("wide", "high", 120), ("close", "chest", -25)]


def _words(text):
    return [w for w in text.split() if w.strip()]


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


class Plan:
    def __init__(self, clip):
        self.clip = clip
        self.p = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
        tp = os.path.join(clip, "timings.json")
        self.tm = json.load(open(tp)) if os.path.exists(tp) else None
        self._time_beats()
        if self.p.get("avatars"):                # {"avatars": "assets/avatars_film4"}: this film's own models are looked in first
            os.environ.setdefault("KIDS_AVATARS", os.path.join(os.path.dirname(B), self.p["avatars"]))

    def _time_beats(self):
        beats = self.p["beats"]
        if self.tm:
            words, times = self.tm["words"], self.tm["times"]
            dur = self.tm["duration"]
        else:                                    # no voice yet: 2.6 words per second placeholder timing
            words = [w for b in beats for w in _words(b["text"])]
            times = [[i / 2.6, (i + 1) / 2.6] for i in range(len(words))]
            dur = len(words) / 2.6 + 0.5
        k = 0
        for b in beats:
            bw = _words(b["text"])
            b["_wt"] = []
            for w in bw:
                # tolerate small mismatches: search forward a few words for the same word
                j = k
                while j < min(len(words), k + 4) and _norm(words[j]) != _norm(w):
                    j += 1
                if j >= len(words) or _norm(words[j]) != _norm(w):
                    j = min(k, len(words) - 1)
                b["_wt"].append(times[j][0])
                k = j + 1
        starts, said, k = [], 0.0, 0                 # said: when the last word before this beat ends
        for i, b in enumerate(beats):
            t0 = b["_wt"][0] if b["_wt"] else said
            if b.get("start"):                       # {"start": "w0-0.4"}: the beat (= the cut) begins before or after its
                q = re.match(r"(w0|prev)\s*([+-]\s*[\d.]+)?$", b["start"])      # first word; "prev+0.2": after the last word
                t0 = (b["_wt"][0] if q.group(1) == "w0" else said) + float((q.group(2) or "0").replace(" ", ""))      # before it
            starts.append(0.0 if i == 0 else t0)
            k += len(b["_wt"])
            said = times[min(k, len(times)) - 1][1] if k else 0.0
        for i, b in enumerate(beats):
            b["_t0"], b["_t1"] = starts[i], starts[i + 1] if i + 1 < len(beats) else dur
        self.duration = dur

    def segments(self):
        return [("b%02d" % i, b["_t0"], b["_t1"], b.get("set", "baseplate"), None) for i, b in enumerate(self.p["beats"])]


def frames_of(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


def _at(b, v, T0):
    """'wN[+-x]' or seconds-from-beat-start -> segment-local seconds."""
    if isinstance(v, (int, float)):
        return max(0.0, b["_t0"] - T0 + v)
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", str(v).strip())
    if not m:
        return max(0.0, b["_t0"] - T0)
    i = min(int(m.group(1)), len(b["_wt"]) - 1)
    off = float(m.group(2).replace(" ", "")) if m.group(2) else 0.0
    return max(0.0, b["_wt"][i] - T0 + off)


# ------------------------------------------------------------------ story helpers (segment-local times)

def fall_now(S, a, t, face="love", direction=1):
    t0 = t - 5 * F
    if face:
        a.face(t0 - F, face)
    W.release(a, t0 - F)
    FL.trip_fall(a, t0, direction=direction, scene=S)


def drop_from(a, s, e, h):
    @a.layer
    def fn(actor, t):
        if t <= s:
            return {"root.z": h}
        if t >= e:
            return {}
        u = (t - s) / (e - s)
        return {"root.z": h * (1 - u * u)}


def slide(a, s, dist, dur=0.45):
    @a.layer
    def fn(actor, t):
        if t <= s:
            return {}
        u = min(1.0, (t - s) / dur)
        d = dist * (1 - (1 - u) ** 3)
        yaw = math.radians(actor.value("root.yaw", t))
        return {"root.x": -math.sin(yaw) * d, "root.y": math.cos(yaw) * d}


def backwards(a, s, e, dist):
    yaw = math.radians(a.value("root.yaw", s))
    x0, y0 = a.value("root.x", s), a.value("root.y", s)
    a.hold(s, ["root.x", "root.y"])
    a.ch["root.x"].key(e, x0 + math.sin(yaw) * dist, "linear")
    a.ch["root.y"].key(e, y0 - math.cos(yaw) * dist, "linear")

    @a.layer
    def fn(actor, t):
        if t < s or t > e:
            return {}
        k = math.sin(2 * math.pi * (t - s) / (10 * F))
        return {"lleg.swing": 26 * k, "rleg.swing": -26 * k, "larm.swing": -22 * k, "rarm.swing": 22 * k,
                "root.z": 0.05 * abs(k), "torso.pitch": -6}


def reach_down(a, t):
    W.release(a, t - F)
    A.pose(a, t, {"torso.pitch": 42, "head.nod": 18, "rarm.swing": 75, "larm.swing": 20, "rarm.raise": 6}, dur=2 * F)


def straighten(a, t, face=None):
    A.pose(a, t, {"torso.pitch": 0, "head.nod": 0, "rarm.swing": 0, "larm.swing": 0, "rarm.raise": 0}, dur=2 * F,
           face=face)


def bus_pass(S, t_mid, y=-9.5, speed=42.0, direction=1):
    span = 140.0
    ta, tb = t_mid - span / 2 / speed, t_mid + span / 2 / speed
    yaw = 0.0 if direction > 0 else 180.0
    S.props.append(dict(kind="bus", pos=(-direction * span / 2, y, 0.06), yaw=yaw,
                        path=[(ta, -direction * span / 2, y, yaw), (tb, direction * span / 2, y, yaw)]))
    S.effect(t_mid - 3.0, "sfx", name="bus_pass", gain=0.45)


# ------------------------------------------------------------------ creature props (turkey)

def _turkey_keys(start, legs, pecks, dur, speed=5.5, z0=0.0):
    """Waddle keys: start (t, x, y, yaw); legs [(t, x, y)] walk to each point from t; pecks [t]. Body bobs and
    rocks while walking, a peck pitches the whole bird forward. Keys every 1/12 s."""
    t0, x, y, yaw = start
    plan = []                         # (t_start, t_end, x0, y0, x1, y1)
    cx, cy, ct = x, y, t0
    for (t, x1, y1) in legs:
        ts = max(t, ct)
        d = math.hypot(x1 - cx, y1 - cy)
        plan.append((ts, ts + d / speed, cx, cy, x1, y1))
        cx, cy, ct = x1, y1, ts + d / speed
    keys = []
    n = int(dur * 12) + 1
    yw = yaw
    for i in range(n):
        t = i / 12.0
        px, py, z, rock, moving = x, y, 0.0, 0.0, False
        for (a, b_, x0, y0, x1, y1) in plan:
            if t >= b_:
                px, py = x1, y1
            elif t >= a:
                u = (t - a) / max(1e-6, b_ - a)
                px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                yw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
                z = 0.18 * abs(math.sin((t - a) * 14))
                rock = 8 * math.sin((t - a) * 14)
                moving = True
                break
        pitch = 0.0
        for pk in pecks:
            if 0 <= t - pk < 0.35:
                pitch = -28 * math.sin(math.pi * (t - pk) / 0.35)
        if not moving and pitch == 0.0:
            z = 0.03 * math.sin(t * 5)
        keys.append((t, px, py, yw + rock, z + z0, pitch))
        x, y = px, py
    return keys


def add_turkeys(S, b, at, actors):
    """beat["turkeys"]: [{"id": "t1", "at": [x, y, yaw] or actor name, "show": "w3" (default 0), "hide": "w9",
    "walk": [["w4", x, y], ...], "pecks": ["w12"], "scale": 1.0}] -> animated turkey props.
    Verbs: {"who": "dad", "do": "turkey", "id": "t1", "at": "w5"} hides the person and pops the turkey in at their
    spot; {"who": "jax", "do": "unturkey", "id": "t1", "at": ...} pops the person back and removes the turkey."""
    out = {}
    for tk in b.get("turkeys", []):
        show = at(tk["show"]) if "show" in tk else 0.0
        if isinstance(tk.get("at"), str) and tk["at"] in actors:
            a = actors[tk["at"]]
            x, y, yaw = a.value("root.x", show), a.value("root.y", show), a.value("root.yaw", show)
        else:
            x, y, yaw = (tk.get("at") or [0, 0, 0])[:3]
        vis = [[0.0, show <= 0.0]]
        if show > 0:
            vis.append([show, True])
        if "hide" in tk:
            vis.append([at(tk["hide"]), False])
        legs = [(at(w[0]), w[1], w[2]) for w in tk.get("walk", [])]
        keys = _turkey_keys((0.0, x, y, yaw), legs, [at(p) for p in tk.get("pecks", [])], S.duration,
                            speed=tk.get("speed", 5.5), z0=tk.get("z", 0.0))
        if tk.get("trail") in actors:                # glued to an actor's path (e.g. the person who poofed)
            src = actors[tk["trail"]]
            keys = [(t, src.value("root.x", t), src.value("root.y", t), src.value("root.yaw", t), z, pt)
                    for (t, _x, _y, _yw, z, pt) in keys]
        # cooties creatures: "z_keys" [["w3", -9], ["w5", 0]] (rise out of the sand / dive), "hover": 0.3 (buzzing
        # bob for fliers), "scale_keys" [["w9", 1], ["w11", 0.2]] (shrink / grow, x the base scale)
        zk = [(at(w), v) for w, v in tk.get("z_keys", [])]
        sk = [(at(w), v) for w, v in tk.get("scale_keys", [])]
        hov = tk.get("hover", 0.0)
        if zk or sk or hov:
            def _lerp(ks, t, dflt):
                if not ks:
                    return dflt
                if t <= ks[0][0]:
                    return ks[0][1]
                for (ta, va), (tb, vb) in zip(ks, ks[1:]):
                    if ta <= t <= tb:
                        u = (t - ta) / max(1e-6, tb - ta)
                        u = u * u * (3 - 2 * u)
                        return va + (vb - va) * u
                return ks[-1][1]
            base = tk.get("scale", 1.0)
            keys = [(t, x_, y_, yw, (_lerp(zk, t, z) if zk else z) + hov * math.sin(t * 2 * math.pi * 1.4), pt,
                     base * _lerp(sk, t, 1.0))
                    for (t, x_, y_, yw, z, pt) in keys]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=tk.get("scale", 1.0), path=keys,
                            vis=vis, style=tk.get("style", "turkey")))
        out[tk["id"]] = (x, y)
    return out


# ------------------------------------------------------------------ follower crowds

def add_followers(S, b, at, actors, cast, seed):
    """beat["followers"]: [{"leader": "jax", "n": 30, "cols": 5, "gap": 2.0, "row": 2.2, "back": 3.0,
    "leave": "w12", "gait": "walk", "avatars": [...]}] -> extras in a block BEHIND the leader that walk where he
    walks (same start/end, each a beat later), stand idle when he stands, and with "leave" turn around one by one
    and walk away. Formation is built against the leader's heading over the beat."""
    import random
    for k, fd in enumerate(b.get("followers", [])):
        L = actors[fd["leader"]]
        dur = S.duration
        x0, y0 = L.value("root.x", 0.0), L.value("root.y", 0.0)
        x1, y1 = L.value("root.x", dur), L.value("root.y", dur)
        moving = math.hypot(x1 - x0, y1 - y0) > 1.0
        hd = math.radians(L.value("root.yaw", 0.0)) if not moving else math.atan2(-(x1 - x0), (y1 - y0))
        fx, fy = -math.sin(hd), math.cos(hd)           # leader forward
        rx, ry = fy, -fx                               # leader right
        n, cols = fd.get("n", 20), fd.get("cols", 5)
        gap, row, back = fd.get("gap", 2.0), fd.get("row", 2.3), fd.get("back", 3.2)
        rng = random.Random(seed * 31 + k)
        pool = fd.get("avatars") or [a for a in crowd.EXTRAS if a not in set(cast.values())]
        leave = at(fd["leave"]) if "leave" in fd else None
        for i in range(n):
            r, c = i // cols, i % cols
            off_r = (c - (cols - 1) / 2) * gap + rng.uniform(-0.35, 0.35)
            off_b = back + r * row + rng.uniform(-0.3, 0.3)
            sx = x0 - fx * off_b + rx * off_r
            sy = y0 - fy * off_b + ry * off_r
            yaw = math.degrees(math.atan2(-fx, fy))
            a = S.actor(crowd._name(S), avatar=rng.choice(pool), x=sx, y=sy, yaw=yaw)
            a.extra = True
            a.face(0.0, rng.choice(("happy", "neutral", "joy", "smug")))
            if "appear" in fd:                          # pops in on a cue (one by one, front rows first)
                ta = at(fd["appear"]) + i * fd.get("appear_step", 0.03)
                a.visible = [(0.0, False), (ta, True)]
                if i % 6 == 0:
                    S.effect(ta, "sparkle", pos=(sx, sy, 5.0), n=1)
            if fd.get("loop"):                          # copy the leader's action (brushing teeth, waving...)
                A.loop(a, at(fd.get("loop_at", 0.0)) + rng.uniform(0, 0.2), leave if leave else dur, kind=fd["loop"])
            if moving:
                ex = x1 - fx * off_b + rx * off_r
                ey = y1 - fy * off_b + ry * off_r
                W.walk(a, 0.12 + 0.05 * r + rng.uniform(0, 0.12), ex, ey, scene=S, gait=fd.get("gait", "walk"),
                       stop_at_end=not fd.get("through", False))
            elif not fd.get("loop"):
                SI.hold(a, 0.0, leave if leave else dur, kind="alive")
            if leave is not None:                       # one by one: turn around and walk away
                tl = leave + (n - 1 - i) * fd.get("leave_step", 0.06) + rng.uniform(0, 0.1)
                ax, ay = a.value("root.x", tl), a.value("root.y", tl)
                W.walk(a, tl, ax - fx * 40 + rx * rng.uniform(-6, 6), ay - fy * 40 + ry * rng.uniform(-6, 6),
                       scene=S, stop_at_end=False)


# ------------------------------------------------------------------ sinking (heavy = sinks into the floor)

def _sink_layer(a):
    """Additive root.z layer driven by a.sink_keys [(t, depth, dur)] (depth in studs below the floor)."""
    if getattr(a, "_sink_on", False):
        return
    a._sink_on = True

    @a.layer
    def fn(actor, t):
        d = actor.sink_start
        for (t0, depth, dur) in sorted(actor.sink_keys):
            if t >= t0 + dur:
                d = depth
            elif t > t0:
                u = (t - t0) / dur
                e = 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * u) * (1 if depth > d else -1)   # small overshoot
                d = d + (depth - d) * min(1.1, e)
                break
            else:
                break
        return {"root.z": -d} if d else {}


# ------------------------------------------------------------------ cooties: bug stages + flying (2026-11-19)
# a.bug_keys [(t, stage, dur)] -> baked "bug" (0..3): 0-1 green spots climb the body (arm, torso, legs, head),
# 2 = antennae pop out, 3 = wings (flapping). Rendered by blender_render (_bug_kit).

CHEAT = 1.8      # hug / high five / draw: face a point this far toward the camera side (+y) of the partner, so
                 # both faces read on camera (stage "cheating out") instead of pure profiles


def _contact(S, a, b, t0, t1):
    """Intended body contact between a and b from t0 to t1 (hug, carry, high five): the collision check skips it."""
    if not hasattr(S, "contacts"):
        S.contacts = []
    S.contacts.append(((a.name, b.name), t0, t1))


def bug_to(a, t, stage, dur=0.6):
    if not hasattr(a, "bug_keys"):
        a.bug_keys = [(0.0, getattr(a, "bug_start", 0.0), 0.0)]
    a.bug_keys.append((t, max(0.0, min(3.0, stage)), dur))


def _fly_layer(a):
    """Additive root.z layer from a.fly_keys [(t, height, dur)]: eased take-off/landing, a buzz bob in the air."""
    if getattr(a, "_fly_on", False):
        return
    a._fly_on = True

    @a.layer
    def fn(actor, t):
        h = 0.0
        for (t0, hh, dur) in sorted(actor.fly_keys):
            if t >= t0 + dur:
                h = hh
            elif t > t0:
                u = (t - t0) / dur
                h = h + (hh - h) * (1 - (1 - u) ** 3)
                break
            else:
                break
        if h <= 0.01:
            return {}
        return {"root.z": h + 0.25 * math.sin(t * 2 * math.pi * 1.6) * min(1.0, h / 1.5)}


def fly_to(a, t, h, dur=0.5):
    if not hasattr(a, "fly_keys"):
        a.fly_keys = [(0.0, getattr(a, "fly_start", 0.0), 0.0)]
    a.fly_keys.append((t, h, dur))
    _fly_layer(a)


GIRTH_AT = 2.6     # sunk this deep (studs) = full belly (girth 1.0)
BELLY = True       # plan.json "belly": false -> sinking does not grow a belly (e.g. grounded = sinks, not heavy)


def girth_to(a, t, g, dur=0.35):
    if not hasattr(a, "girth_keys"):
        a.girth_keys = [(0.0, min(1.0, getattr(a, "sink_start", 0.0) / GIRTH_AT), 0.0)]
    a.girth_keys.append((t, max(0.0, min(1.0, g)), dur))


def sink_to(a, t, depth, dur=0.35):
    if not hasattr(a, "sink_keys"):
        a.sink_keys, a.sink_start = [], getattr(a, "sink_start", 0.0)
    a.sink_keys.append((t, depth, dur))
    _sink_layer(a)
    if BELLY:
        girth_to(a, t, depth / GIRTH_AT, dur)            # heavier = bigger belly (and back when lifted)


# ---- prop seats, climbing, towing (2026-12-22, the sled; all opt-in: nothing here runs unless a plan asks) ----

def _climb_z(a, t):
    """Floor height under an actor at t from its "climb" keys [(t, z, dur)]: 0 before the first. dur None = the
    height changes with the ground the actor covers from that moment to where it ends up (a walk up a hill)."""
    if getattr(a, "on_hill", False):                 # "ground": "hill" (moves/hillplay.py): the grass under the friend
        return HP.floor(a, t)
    z = 0.0
    for (t0, z1, dur) in getattr(a, "climb_keys", []):
        if t < t0:
            break
        if dur is None:
            x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
            x1, y1 = a.value("root.x", 1e4), a.value("root.y", 1e4)
            full = math.hypot(x1 - x0, y1 - y0)
            u = 1.0 if full < 1e-3 else min(1.0, math.hypot(a.value("root.x", t) - x0, a.value("root.y", t) - y0) / full)
        else:
            u = 1.0 if t >= t0 + dur else (t - t0) / dur
        z = z + (z1 - z) * u
        if u < 1.0:
            break
    return z


def _fx_on_floor(S, n0, a):
    """Dust thrown by a move of a friend on a raised floor ("climb", prop spots) starts at that floor's height."""
    for e in S.effects[n0:]:
        if e.get("kind") == "dust" and getattr(a, "climb_keys", None):
            e["pos"] = (e["pos"][0], e["pos"][1], e["pos"][2] + _climb_z(a, e["t"]))


def climb_to(a, t, z, dur=None):
    """The actor's floor goes to height z from t: over dur seconds, or (dur None) along the walk that follows."""
    if not hasattr(a, "climb_keys"):
        a.climb_keys = []

        @a.layer
        def _climb(actor, tt):
            return {"root.z": _climb_z(actor, tt)}
        a.floor_fn = lambda tt, _a=a: _climb_z(_a, tt)   # bake: contact shadows and dust lie on this surface
    a.climb_keys.append((t, float(z), None if dur is None else max(0.0, float(dur))))
    a.climb_keys.sort(key=lambda k_: k_[0])


def _pchip(ts, vs, rest0, rest1):
    """Slopes of a monotone cubic (pchip: no overshoot) through (ts, vs). rest0 / rest1: zero speed at the first /
    last key (the prop starts from rest / eases to a stop), else it is already moving there."""
    n = len(ts)
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    dl = [(vs[i + 1] - vs[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    for i, j, rest in ((0, 0, rest0), (n - 1, n - 2, rest1)):
        if rest or n < 2:
            continue
        if n == 2:
            m[i] = dl[0]
            continue
        k = 1 if i == 0 else n - 3                    # one-sided three-point end slope, kept monotone
        e = ((2 * h[j] + h[k]) * dl[j] - h[j] * dl[k]) / (h[j] + h[k])
        if e * dl[j] <= 0:
            e = 0.0
        elif dl[j] * dl[k] <= 0 and abs(e) > 3 * abs(dl[j]):
            e = 3 * dl[j]
        m[i] = e
    return m


def _smooth_path(pr, at):
    """A plan prop with "path" and "smooth": true -> fn(t) = (x, y, z, yaw, pitch[, scale]): every channel is a
    smooth no-overshoot curve through the keys instead of straight pieces, so the prop speeds up and slows down
    gently. It starts from rest and eases to a stop on the last key; "from": "moving" / "through": true keep it
    moving at the first / last key (a beat that cuts in or out mid-slide). Key times are snapped to frames.
    The sitters (_prop_at) and the drawn prop (lp["path"], one key per frame) read this same function."""
    if "_sp" not in pr:
        pz = (list(pr.get("pos", (0, 0, 0))) + [0.0])[2]
        ks = {}
        for k in pr["path"]:                          # (t, x, y, z, yaw, pitch[, scale]); a later key wins a frame
            row = [float(k[1]), float(k[2]), float(k[4]) if len(k) > 4 else pz, float(k[3]),
                   float(k[5]) if len(k) > 5 else 0.0] + ([float(k[6])] if len(k) > 6 else [])
            ks[round(at(k[0]) * FPS) / FPS] = row
        ts = sorted(ks)
        nch = min(len(ks[t_]) for t_ in ts)
        cols = [[ks[t_][c] for t_ in ts] for c in range(nch)]
        rest0, rest1 = pr.get("from") != "moving", not pr.get("through")
        ms = [_pchip(ts, col, rest0, rest1) if len(ts) > 1 else [0.0] for col in cols]

        def fn(t):
            if t <= ts[0]:
                return tuple(col[0] for col in cols)
            if t >= ts[-1]:
                return tuple(col[-1] for col in cols)
            lo, hi = 0, len(ts) - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if ts[mid] <= t:
                    lo = mid
                else:
                    hi = mid
            h = ts[hi] - ts[lo]
            u = (t - ts[lo]) / h
            u2, u3 = u * u, u * u * u
            return tuple((2 * u3 - 3 * u2 + 1) * col[lo] + (u3 - 2 * u2 + u) * h * m[lo]
                         + (-2 * u3 + 3 * u2) * col[hi] + (u3 - u2) * h * m[hi] for col, m in zip(cols, ms))
        pr["_sp"] = (fn, ts[0], ts[-1])
    return pr["_sp"]


def _prop_at(pr, t, at):
    """(x, y, z, yaw, pitch) of a plan prop entry at segment time t: its "path" keys, linear between them and held
    before / after (key times snapped to frames, as the renderer keys them), or its fixed "pos" / "yaw".
    "smooth": true on the prop: the eased curve of _smooth_path instead (the same one the renderer gets)."""
    px, py, pz = (list(pr.get("pos", (0, 0, 0))) + [0.0])[:3]
    if not pr.get("path"):
        return px, py, pz, float(pr.get("yaw", 0)), 0.0
    if pr.get("smooth"):
        return _smooth_path(pr, at)[0](t)[:5]
    ks = sorted((round(at(k[0]) * FPS) / FPS, float(k[1]), float(k[2]), float(k[4]) if len(k) > 4 else pz,
                 float(k[3]), float(k[5]) if len(k) > 5 else 0.0) for k in pr["path"])
    if t <= ks[0][0]:
        return ks[0][1:]
    for k0, k1 in zip(ks, ks[1:]):
        if t <= k1[0]:
            u = (t - k0[0]) / max(1e-9, k1[0] - k0[0])
            return tuple(v0 + (v1 - v0) * u for v0, v1 in zip(k0[1:], k1[1:]))
    return ks[-1][1:]


def _prop_seat(b, on):
    """"sled2" -> (plan prop entry, seat index) when the beat has a prop called "sled" (its "name" or its library
    name) whose propinfo entry lists "seats"; else None."""
    m = re.match(r"(.+?)(\d+)$", str(on))
    if not m:
        return None
    for pr in b.get("props", []):
        info = propinfo.PROPS.get(pr.get("prop"), {})
        k = int(m.group(2)) - 1
        if info.get("seats") and m.group(1) in (pr.get("prop"), pr.get("name")) and 0 <= k < len(info["seats"]):
            return pr, k
    return None


def _prop_spot(b, on):
    """"stones3" -> world (x, y, z) of spot 3 of the beat's prop called "stones" (its "name" or its library name)
    whose propinfo entry lists "spots" (x, y, z in prop space: where a friend stands ON it); else None."""
    m = re.match(r"(.+?)(\d+)$", str(on))
    if not m:
        return None
    for pr in b.get("props", []):
        sp = propinfo.PROPS.get(pr.get("prop"), {}).get("spots")
        k = int(m.group(2)) - 1
        if sp and m.group(1) in (pr.get("prop"), pr.get("name")) and 0 <= k < len(sp) and pr.get("pos"):
            sc, yw = pr.get("scale", 1.0), math.radians(pr.get("yaw", 0.0))
            x, y, z = (v * sc for v in sp[k])
            pos = list(pr["pos"]) + [0.0]
            return (pos[0] + x * math.cos(yw) - y * math.sin(yw), pos[1] + x * math.sin(yw) + y * math.cos(yw), pos[2] + z)
    return None


def _seat_world(pr, k, t, at):
    """(x, y, z, yaw) of seat k of a plan prop at segment time t (the prop's yaw and pitch applied)."""
    info = propinfo.PROPS[pr["prop"]]
    sc = pr.get("scale", 1.0)
    sx, sy = (v * sc for v in info["seats"][k][:2])
    h = info.get("seat_h", 0.0) * sc
    x, y, z, yaw, pitch = _prop_at(pr, t, at)
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    ly, lz = sy * cp - h * sp, sy * sp + h * cp
    cyw, syw = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + sx * cyw - ly * syw, y + sx * syw + ly * cyw, z + lz, yaw


def sit_on_prop(S, a, t, pr, k, at, face=None, seated=False):
    """Sit on seat k of a library prop (propinfo "seats"); the sitter then travels with the prop's "path" (place,
    height, facing), exactly: no spring. seated=True: already sitting at t (no sit-down motion)."""
    x0, y0, z0, yaw0 = _seat_world(pr, k, t, at)
    h = max(0.0, z0 - _climb_z(a, t))                       # seat height above the sitter's own floor
    if seated:
        SI.use_hip_pivot(a)
        if face:
            a.face(max(0.0, t - F), face)
        if t > F:
            a.hold(t - F)
        sp = SI.P["sit_pitch"]
        a.key(t, {"root.x": x0, "root.y": y0, "root.yaw": yaw0, "root.z": h, "torso.pitch": sp,
                  "legs.swing": 90 + sp, "legs.twist": -SI.P["leg_splay"], "legs.raise": 0,
                  "arms.raise": SI.P["sit_arms_raise"], "arms.swing": SI.P["sit_arms_swing"],
                  "head.nod": SI.P["head_rest"]})
        done = t
    else:
        far = math.hypot(x0 - a.value("root.x", t), y0 - a.value("root.y", t))
        seat = dict(x=x0, y=y0, yaw=yaw0, h=h, box=False)
        if far > 1.3:                                       # stepping in from beside the prop: the way onto the seat
            seat["drop_fr"] = round(far / 0.4)              # takes longer (at most 0.4 studs a frame on average)
        done = SI.sit(a, t, seat=seat, scene=S, face=face)

    @a.layer
    def _ride(actor, tt):
        if tt <= t:
            return {}
        x, y, z, yaw = _seat_world(pr, k, tt, at)
        return {"root.x": x - x0, "root.y": y - y0, "root.z": z - z0, "root.yaw": yaw - yaw0}
    # a "follow" camera rides along with the sitter: the ride is a layer, which the keyed root does not show
    a.ride_fn = lambda tt: tuple(p - q for p, q in zip(_seat_world(pr, k, max(tt, t), at)[:3], (x0, y0, z0)))
    return done


def _prop_now(b, name, t, at, actors):
    """(x, y, z, yaw, pitch) of the beat's prop `name` at t: its "path", or the walker it is towed by, or its place."""
    pr = next(p for p in b.get("props", []) if name in (p.get("name"), p.get("prop")))
    if pr.get("tow") in actors:
        o = actors[pr["tow"]]
        px, py, pz = (list(pr["pos"]) + [0.0])[:3]
        return (px + o.value("root.x", t) - o.value("root.x", 0.0), py + o.value("root.y", t) - o.value("root.y", 0.0),
                pz + _climb_z(o, t) - _climb_z(o, 0.0), float(pr.get("yaw", 0)), float(pr.get("pitch", 0)))
    return _prop_at(pr, t, at)


def _sled_play(S, b, a, d, t, at, actors, dur):
    """The verbs of moves/sledplay.py (its docstring says what each one does)."""
    v = d["do"]
    t1 = at(d["until"]) if "until" in d else dur + 1.0

    def point(P):
        """["prop:sled", x, y, z] or ["pipo", x, y, z] -> fn(t) = world point."""
        if P is None:
            return None
        nm, q = P[0], [float(c) for c in P[1:4]] if P[0] != "world" else None
        if nm == a.name:                              # an own place (a hand on the lap): from the shoulder line
            sh_ = anim.body_nums(a.avatar)["sh_z"] - anim.body_shape(a.avatar)[2]
            return lambda tt: ("self", (q[0], q[1], q[2] + sh_))
        if nm.startswith("prop:"):
            def fn(tt):
                x, y, z, yaw, pitch = _prop_now(b, nm[5:], tt, at, actors)
                r = anim._mm(anim._rz(math.radians(yaw)), anim._rx(math.radians(pitch)))
                w = anim._mv(r, q)
                return (x + w[0], y + w[1], z + w[2])
            return fn
        if nm == "world":                             # ["world", [[time, x, y, z], ...]]: a place, or a hand's way
            tr = [SLP._track([(at(k[0]), k[c]) for k in P[1]]) for c in (1, 2, 3)]
            return lambda tt: tuple(f_(tt) for f_ in tr)
        o = actors[nm]
        sh = anim.body_nums(o.avatar)["sh_z"] - anim.body_shape(o.avatar)[2]

        def fo(tt):
            w = o.world(tt)
            T = anim._euler(w["eul"]["Torso"])
            th = anim.body_shape(o.avatar)[2]
            return SLP._to_world(T, w["loc"][0], w["loc"][1], w["loc"][2] + th, w["yaw"], (q[0], q[1], q[2] + sh))
        return fo
    if v == "hold_on":
        SLP.hold_on(a, t, t1, left=point(d.get("left")), right=point(d.get("right")), ease=d.get("ease", 0.15),
                    ease_out=d.get("ease_out", 0.12), tw=d.get("tw", 0.0), front=d.get("front", True), on=bool(d.get("on")) or t < 0.03)
    elif v == "tug":
        SLP.tug(a, t, t1, lean=d.get("lean", 12.0), low=d.get("low", 14.0), pulls=[at(p) for p in d.get("pulls", [])],
                more=d.get("more", 9.0), dur=d.get("dur", 0.34), on=bool(d.get("on")), floor=_climb_z(a, t),
                keys=[[at(k[0]), k[1], k[2]] for k in d["keys"]] if d.get("keys") else None,
                grip=(point(d.get("left")), point(d.get("right"))) if d.get("left") or d.get("right") else None,
                aside=d.get("aside", 0.0))
    elif v == "plop":
        SLP.plop(a, t, dist=d.get("dist", 1.2), scene=S, off=d.get("off"), h=d.get("h", 0.5), drag=d.get("drag", 0.0),
                 air=d.get("air", 0.26), dirn=d.get("dir"))
    elif v in ("scoot", "seat_at"):
        dx, dy = d["to"]
        if v == "seat_at":
            t, du = -1.0, 0.0
        else:
            du = d.get("dur", 0.35)
        on = next((e["on"] for e in b["do"] if e.get("who") == a.name and e["do"] == "sit"), None)
        ps = _prop_seat(b, on)
        SLP.scoot(a, t, du, dx, dy, lambda tt: _prop_at(ps[0], tt, at)[3], hop=d.get("hop", 0.14),
                  pitch_fn=lambda tt: _prop_at(ps[0], tt, at)[4])
    elif v == "curve":
        SLP.curve(a, t, d["ch"])
    elif v == "set":                                 # {"ch": {...}}: this pose is already there at `at` (no travel)
        a.key(t, d["ch"])
    elif v == "soft":
        SLP.soft(a, t, min(t1, dur + 1.0), d.get("pitch", 18.0), d.get("nod", 10.0))
    elif v == "puff":
        S.effect(t, "dust", pos=tuple(d["pos"]), n=d.get("n", 6), spread=d.get("spread", 1.4), size=d.get("size", 0.6),
                 dur=d.get("dur", 0.5), **({"quick": True} if d.get("quick") else {}))      # quick: the last balls are gone sooner
    elif v == "feet_off":
        a.feet_off = getattr(a, "feet_off", []) + [(t if t > 0.03 else -1.0, t1)]
    elif v == "feet_tilt":
        a.feet_tilt = SLP._track([(at(k[0]), k[1]) for k in d["keys"]])
        if d.get("line"):
            SLP.slope_feet(a, d["line"], d.get("side", 0.0), until=at(d["until"]) if "until" in d else None)
    elif v == "bow":
        SLP.bow(a, [(at(k[0]), k[1]) for k in d["keys"]])
    elif v == "seat_shade":                          # sits on the ground from `at`: a soft dark spot under the hips ("r" studs)
        t0_, t1_, r_, z_, fw_ = t, t1, d.get("r", 1.0), d.get("z", 0.0), d.get("ahead", 0.0)      # ahead: under the legs too
        dk_ = [float(d["dark"])] if "dark" in d else []              # "dark" 0..0.95: how strong (0.95 = as always)
        a.seat_shadow = lambda w: [round(w["loc"][0] - fw_ * math.sin(w["yaw"]), 4), round(w["loc"][1] + fw_ * math.cos(w["yaw"]), 4),
                                   z_, r_] + dk_ if t0_ <= w["t"] <= t1_ else None
    elif v == "flow_in":
        if S.beat_before:
            q = next((o for o in S.beat_before().actors if o.name == a.name), None)
            if q is not None:
                SLP.flow_in(a, q.sample(S.beat_before().duration), d.get("dur", 0.35))
    elif v == "rise":
        SLP.rise(a, t, d.get("dur", 0.45), d.get("planted", False), d.get("sink", 0.0))
    elif v == "laugh":
        SLP.laugh(a, t, min(t1, dur + 1.0), d.get("amp", 1.0))


def _path_pos(keys, t):
    """(x, y, z) of a baked prop path [(t, x, y, yaw, z, ...), ...] at time t (linear between keys)."""
    if t <= keys[0][0]:
        k = keys[0]
        return (k[1], k[2], k[4] if len(k) > 4 else 0.0)
    for a_, b_ in zip(keys, keys[1:]):
        if t <= b_[0]:
            q = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
            za, zb = (a_[4] if len(a_) > 4 else 0.0), (b_[4] if len(b_) > 4 else 0.0)
            return (a_[1] + (b_[1] - a_[1]) * q, a_[2] + (b_[2] - a_[2]) * q, za + (zb - za) * q)
    k = keys[-1]
    return (k[1], k[2], k[4] if len(k) > 4 else 0.0)


def hold_item(a, item, t0, t1):
    if not hasattr(a, "held"):
        a.held = []
    a.held.append([item, round(t0, 3), round(t1, 3)])


def _depth_at(a, t):
    d = getattr(a, "sink_start", 0.0)
    for (t0, depth, dur) in sorted(getattr(a, "sink_keys", [])):
        if t0 <= t:
            d = depth
    return d


# ------------------------------------------------------------------ smooth trips (moves/flow.py)

MOVERS_ = ("walk", "run", "scurry", "leap")
TRIP_BREAK = ("jump", "hop", "count3", "sit", "stand", "fall", "drop", "fall_back", "get_up", "lie", "sleep", "ride", "turn",
              "swing", "splash", "slide", "backwards", "rock_race", "hug", "high_five", "scoop", "help_up", "ready")


def _smooth_trips(plan, b, at):
    """Group each friend's smooth walk / run / leap verbs into unbroken trips. Smooth = "motion": "smooth" on the
    plan or the beat, or "smooth": true on the verb (a leap is always smooth). A trip ends at a verb that moves
    the body another way (jump, sit, turn ...) or where the next verb starts more than 0.45 s after the friend
    would have arrived (a real pause: stop, then a new trip).
    -> ({id(first verb): [verbs]}, {id(other verbs in a trip)})"""
    all_smooth = b.get("motion", plan.p.get("motion")) == "smooth"
    trips, rest = {}, set()
    by_who = {}
    for d in b.get("do", []):
        if "who" in d:
            by_who.setdefault(d["who"], []).append(d)
    for who, ds in by_who.items():
        ds = sorted(ds, key=lambda d: at(d.get("at", 0.0)))
        pos = (b.get("place", {}).get(who) or [0.0, 0.0])[:2]
        cur, arrive = None, 0.0
        for d in ds:
            v = d["do"]
            if v in TRIP_BREAK:
                cur = None
                continue
            if v not in MOVERS_ or "to" not in d or not (all_smooth or d.get("smooth") or v == "leap"
                                                         or (v == "walk" and d.get("speed"))):
                if v in MOVERS_ or v == "carry":
                    cur = None
                    if "to" in d:
                        pos = d["to"]
                continue
            t = at(d.get("at", 0.0))
            G = FLW.GAITS[{"walk": "walk", "scurry": "scurry"}.get(d.get("gait", v), "run")]
            spd = d.get("speed") or G["speed"] * d.get("pace", 1.0)
            dist = math.hypot(d["to"][0] - pos[0], d["to"][1] - pos[1])
            if cur is not None and t - arrive <= 0.45 and not cur[-1].get("through"):
                cur.append(d)
                rest.add(id(d))
                arrive = max(arrive, t) + dist / max(0.5, spd)
            else:
                cur = [d]
                trips[id(d)] = cur
                arrive = t + 0.15 + dist / max(0.5, spd)
            pos = d["to"]
    return trips, rest


# ------------------------------------------------------------------ build one beat

# THE one setting for the studio's standard look of the kids style (CEO 2026-12-23: look B, "toon3d").
# `make_video.py new` writes it into a new plan.json as "kids_look"; it applies to every beat on a kids_* set that
# names no "look" of its own. Plans made before (no "kids_look" in them) render exactly as they did.
NEW_PLAN_KIDS_LOOK = "toon3d"


def build_beat(plan, i, flow=True):
    global BELLY
    BELLY = plan.p.get("belly", True)
    b = plan.p["beats"][i]
    f0, f1 = frames_of(b["_t0"], b["_t1"])
    T0 = f0 / FPS
    if b.get("rock"):                                # film 4 (moves/rockplay.py): places counted from the rock ("near", "on")
        import rockplay
        rockplay.places(plan, b, T0)
    S = anim.Scene("beat_%02d" % i, duration=(f1 - f0) / FPS, set_name=b.get("set", "baseplate"))
    S.beat_before = None                              # "flow_in" (sledplay): the beat before, built once when it is asked for
    if flow and i:
        got = []

        def beat_before():
            if not got:
                got.append(build_beat(plan, i - 1, flow=False))
                for o in got[0].actors:
                    o.prepare(got[0].duration + 0.5)
            return got[0]
        S.beat_before = beat_before
    anim.ARM_AUTO = bool(plan.p.get("arm_table"))    # {"arm_table": true}: every friend's arm limit from its numbers
    if b.get("skirt_legs", plan.p.get("skirt_legs")) is not None:   # {"skirt_legs": 0.3}: a film without sitting skirts
        S.skirt_legs = b.get("skirt_legs", plan.p.get("skirt_legs"))
    if b.get("sun_az") is not None:                  # {"sun_az": 134} on a beat: the sun stands there (degrees, -38 = as
        S.sun_az = b["sun_az"]                       # always). For a shot that looks the other way: faces stay in the light
    if b.get("dof", plan.p.get("dof")) is not None:  # {"dof": -1} on a beat: no background blur there (the focus is on
        S.dof = b.get("dof", plan.p.get("dof"))      # the shot's target: a friend far behind it would be soft); > 0 = f-stop
    look = b.get("look", plan.p.get("look"))         # per beat, or once for the whole plan
    if not look and str(b.get("set", "")).startswith("kids_"):
        look = plan.p.get("kids_look")               # new plans: the studio's standard look (NEW_PLAN_KIDS_LOOK)
    if look:
        S.look = look
        if S.look == "kids_golden":                  # its drifting air keeps faces clear: needs the head centres
            S.fx_heads = True
    S.abs0 = T0                                # set motion (swaying grass, clouds) follows the video's own clock
    if b.get("set_motion", plan.p.get("set_motion", True)) is False:
        S.set_motion = False
    cast = plan.p["cast"]
    who = set(b.get("place", {})) | {d["who"] for d in b.get("do", []) if "who" in d}
    actors = {}
    for k, name in enumerate(sorted(who)):
        x, y, yaw = (b.get("place", {}).get(name) or [-3.5 * (len(who) - 1) / 2 + 3.5 * k, 0.0, 0.0])[:3]
        av = cast.get(name, name)
        if plan.p.get("heights"):                      # friend heights (core/heights.py): opt-in, whole plan
            av = anim.sized(av, HT.size_of(av))
        actors[name] = S.actor(name, avatar=av, x=x, y=y, yaw=yaw)
        pl = b.get("place", {}).get(name) or []
        if len(pl) > 3 and pl[3]:                      # 4th value: already sunk this deep (studs)
            actors[name].sink_start = pl[3]
            actors[name].sink_keys = []
            _sink_layer(actors[name])
            if BELLY:
                girth_to(actors[name], 0.0, pl[3] / GIRTH_AT, 0.0)
    on_hill = b.get("ground", plan.p.get("ground")) == "hill"
    if on_hill:
        for a in actors.values():
            HP.stand_on(a)
    for name, st in (b.get("bugs") or {}).items():      # "bugs": {"lily": 2} = starts the beat at that bug stage
        if name in actors:
            actors[name].bug_start = float(st)
            bug_to(actors[name], 0.0, float(st), 0.0)
    for name, h in (b.get("flying") or {}).items():     # "flying": {"fogg": 5} = starts the beat in the air
        if name in actors:
            actors[name].fly_start = float(h)
            fly_to(actors[name], 0.0, float(h), 0.0)
    at = lambda v: _at(b, v, T0)  # noqa: E731
    dur = S.duration
    busy, falls, walkers, reactions = set(), [], [], []
    falls_soft = []                                  # landings of kids jumps (time, actor)
    swingers = {}                                    # seat index -> moves/swing.py info ("swing" verb)
    trips, in_trip = _smooth_trips(plan, b, at)
    for d in b.get("do", []):
        verb = d["do"]
        t = at(d.get("at", 0.0))
        if id(d) in trips:                           # smooth walking / running (moves/flow.py): one unbroken trip
            a = actors[d["who"]]
            busy.add(d["who"])
            tp = trips[id(d)]
            legs = [dict(t=at(v.get("at", 0.0)), to=tuple(v["to"]), kind="leap" if v["do"] == "leap" else "run",
                         gait={"walk": "walk", "scurry": "scurry"}.get(v.get("gait", v["do"]), "run"),
                         speed=v.get("speed"), pace=v.get("pace", 1.0), height=v.get("height"),
                         lean=v.get("lean"), land=v.get("land", "stick")) for v in tp]
            for k_, (lg, v) in enumerate(zip(legs, tp)):   # a leap runs like the leg before it
                if lg["kind"] == "leap" and k_ > 0:
                    lg["gait"] = legs[k_ - 1]["gait"]
                if lg["kind"] == "leap":             # landing in a sandbox = on the sand (0.55 up), or "land_z"
                    lz = v.get("land_z")
                    for pr in b.get("props", []):
                        if lz is None and pr.get("prop") == "sandbox" and pr.get("pos"):
                            sc_ = pr.get("scale", 1.0)
                            if abs(lg["to"][0] - pr["pos"][0]) < 3.9 * sc_ and abs(lg["to"][1] - pr["pos"][1]) < 3.6 * sc_:
                                lz = 0.55 * sc_
                    lg["land_z"] = lz
            start = "moving" if d.get("from") == "moving" else d.get("start", "stand")
            if start == "moving" and legs[0]["t"] < 0.06:
                legs[0]["t"] = 0.0                   # in mid-stride on the very first frame
            rd = getattr(a, "_flow_ready", None)
            if rd and rd[1] > t:                     # leaves the "ready" crouch with a burst
                a._flow_ready = (rd[0], t)
                start = d.get("start", "burst")
            n_leaps = len(getattr(a, "_flow_leaps", []))
            FLW.chain(a, legs, scene=S, T0=T0, start=start, through=bool(tp[-1].get("through")),
                      bits=d.get("bits", True))
            walkers.append((t, a))
            for v, lp in zip([v for v in tp if v["do"] == "leap"], getattr(a, "_flow_leaps", [])[n_leaps:]):
                lx, ly = lp["pos"]
                if v.get("puff", "sand") != "none":  # landing puff (sand by default; "puff": "dust" | "none")
                    S.effect(lp["t1"], "dust", pos=(lx, ly, 0.0), n=9, spread=2.0, size=0.5, dur=0.6,
                             **({"color": "#e7c98f"} if v.get("puff", "sand") == "sand" else {}))
                S.effect(lp["t0"], "sfx", name="whoosh", gain=0.35)
                S.effect(lp["t1"], "sfx", name="hit_soft_light", gain=0.5)
                reactions.append((lp["t0"], a))
            continue
        if id(d) in in_trip:
            busy.add(d["who"])
            continue
        if verb == "ready":                          # crouch at a start line until the next smooth run
            a = actors[d["who"]]
            busy.add(d["who"])
            FLW.ready(a, t, until=at(d["until"]) if "until" in d else None, scene=S)
            if d.get("face"):
                a.face(t, d["face"])
            continue
        if verb == "sfx":
            S.effect(t, "sfx", name=d["name"], gain=d.get("gain", 0.8), dur=d.get("dur"))
            continue
        if verb in GS.VERBS:                         # acting kit (moves/gesture.py + core/acting.py), opt-in
            if d.get("who") in actors:
                busy.add(d["who"])
                other = GS.verb(S, actors[d["who"]], d, t, at, actors, dur)
                if other is not None:
                    busy.add(other.name)
                    _contact(S, actors[d["who"]], other, t - 0.3, at(d["until"]) + 0.5 if "until" in d else dur)
                if verb in ("surprise", "resolve"):
                    reactions.append((t, actors[d["who"]]))
            continue
        a = actors[d["who"]]
        busy.add(d["who"])
        if verb in ("walk", "run", "scurry", "carry"):
            gait = "walk" if verb == "walk" else verb
            W.walk(a, t, d["to"][0], d["to"][1], scene=S, gait=gait, stop_at_end=d.get("stop", verb != "run"))
            walkers.append((t, a))
            if d.get("plow"):                        # sunk and moving: floor chunks and dust kick up along the path
                px, py = a.value("root.x", t), a.value("root.y", t)
                tt = t + 0.15
                while tt < dur - 0.1:
                    qx, qy = a.value("root.x", tt), a.value("root.y", tt)
                    if math.hypot(qx - px, qy - py) > 0.9:
                        S.effect(tt, "dust", pos=(qx, qy, 0.0), n=6, spread=1.6, size=0.5)
                        px, py = qx, qy
                    tt += 0.3
                S.effect(t + 0.1, "sfx", name="whoosh", gain=0.35)
        elif verb == "fall":
            fall_now(S, a, t, face=d.get("face", "love"), direction=d.get("direction", 1))
            S.effect(t, "sfx", name="thud", gain=d.get("gain", 0.8))
            falls.append((t, a))
        elif verb == "drop":
            h = d.get("height", 8.0)
            drop_from(a, max(0.0, t - d.get("time", 0.7)), t, h)
            fall_now(S, a, t, face=d.get("face", "love"))
            S.effect(t, "sfx", name="thud", gain=1.0)
            S.effect(t, "impact", pos=(a.value("root.x", t), a.value("root.y", t), 0.3))
            falls.append((t, a))
        elif verb == "fall_back":
            FL.fall_back(a, t, scene=S)
            S.effect(t + 0.2, "sfx", name="thud", gain=0.8)
            falls.append((t + 0.2, a))
        elif verb == "slide":
            slide(a, t, d.get("dist", 6.0), d.get("dur", 0.55))
            S.effect(t + 0.1, "sfx", name="whoosh", gain=0.5)
        elif verb == "backwards":
            backwards(a, t, t + d.get("dur", 1.4), d.get("dist", 5.0))
        elif verb == "get_up":
            FL.get_up(a, t, scene=S)
        elif verb == "help_up":
            tg = actors[d["target"]]
            reach_down(a, t)
            FL.get_up(tg, t + 0.6, scene=S)
            straighten(a, t + 0.8)
            S.effect(t + 0.7, "sfx", name="boing", gain=0.4)
        elif verb == "jump":
            n_fx = len(S.effects)
            if FLW.jointed(a) and d.get("kids", True):   # friends with knees: the kids jump (knees load, the face
                to_ = None                               # stays in view, both feet land, 9 frames to rise). Same
                if d.get("dx") or d.get("dy"):           # take-off moment as the block jump (t + 5 frames).
                    to_ = (a.value("root.x", t) + d.get("dx", 0.0), a.value("root.y", t) + d.get("dy", 0.0))
                KJ.splash_jump(a, max(0.0, t + 5 * F - KJ.CROUCH), height=d.get("height") or 0.9, scene=S, to=to_,
                               splash=False, spread=d.get("spread", 0.45), open=d.get("open", 14.0), fwd=d.get("fwd", 0.0))    # arms narrow: friends jump in a row
            else:
                J.jump(a, t, dx=d.get("dx", 0.0), dy=d.get("dy", 0.0), scene=S,
                       height=d.get("height") if a.size == 1.0 else (d.get("height") or J.P["clearance"]) * a.size)
            _fx_on_floor(S, n_fx, a)
        elif verb == "count3":                       # the ritual: nod on "one", crouch on "two", hop on "three".
            ws = [w.lower().strip(".,!?\"'") for w in _words(b["text"])]        # Times come from the words of
            tw = []                                  # the beat; {"one": "w3", ...} or seconds override them.
            for key in ("one", "two", "three"):
                if key in d:
                    tw.append(at(d[key]))
                elif key in ws:
                    tw.append(at("w%d" % ws.index(key)))
                else:
                    raise ValueError("count3: the beat has no word %r (give \"%s\": time)" % (key, key))
            to_ = d.get("to")                        # "to": [x, y] or "dx" / "dy": the hop carries them there
            if to_ is None and (d.get("dx") or d.get("dy")):
                to_ = (a.value("root.x", tw[2]) + d.get("dx", 0.0), a.value("root.y", tw[2]) + d.get("dy", 0.0))
            n_fx = len(S.effects)
            RIT.count3(a, tw[0], tw[1], tw[2], scene=S, offset=d.get("offset"), height=d.get("height"), to=to_,
                       partner=d.get("with"), faces=d.get("faces", True))
            _fx_on_floor(S, n_fx, a)
            reactions.append((tw[2], a))
        elif verb == "hop":
            n_fx = len(S.effects)
            if d.get("soft"):                        # {"soft": true, "arms": 50}: slower, arms <= 25 deg a frame
                HP.soft_hop(a, t, S, face=d.get("hop_face"), arms=d.get("arms", 46.0), height=d.get("height", 0.5))
                _fx_on_floor(S, n_fx, a)
                continue
            J.hop(a, t, scene=S, face=d.get("hop_face"), **({} if a.size == 1.0 else {"height": J.P["hop_height"] * a.size}))
            _fx_on_floor(S, n_fx, a)
        elif verb == "pose":
            A.pose(a, t, d["pose"], dur=d.get("dur"), face=d.get("face"))     # "dur": travel time (default 2 frames)
            reactions.append((t, a))
        elif verb == "look":
            if d.get("to") in actors:                # {"to": "pipo"}: look at that friend's head (eye levels
                lt, ln = HT.look_at(a, actors[d["to"]], t)       # differ with "heights": down at a small one)
                A.look(a, t, turn=lt + d.get("turn", 0.0), nod=ln + d.get("nod", 0.0))
            else:
                A.look(a, t, turn=d.get("turn", 0.0), nod=d.get("nod", 0.0))
        elif verb == "grab":                         # {"z": 1.19, "hand": "r"}: that fist to height z (a rope
            g_ = "larm" if d.get("hand", "r") == "l" else "rarm"       # knot), for a friend of any size; stays
            A.pose(a, t, {g_ + ".raise": HT.fist_raise(a.avatar, d.get("z", 1.19), a.size)[0]}, face=d.get("face"))
            if not hasattr(a, "_arm_hold"):
                a._arm_hold = {}
            a._arm_hold[g_] = (t, at(d["until"]) if "until" in d else 1e9)   # a smooth walk leaves this arm alone
        elif verb == "nod":
            A.nod(a, t)
        elif verb == "shock":
            A.shock(a, t)
            reactions.append((t, a))
        elif verb == "wave":
            A.wave(a, t, side=d.get("side", "r"), face=d.get("face", "happy"))
        elif verb == "point":
            A.point(a, t, at_xy=tuple(d.get("xy", (0.0, 8.0))), face=d.get("face"))
        elif verb == "face":
            a.face(t, d["face"])
        elif verb == "shape":                        # {"do": "shape", "shape": "blow", "keys": [[t, value], ...]}: a shape of the model (Bomi's trunk)
            ks = d["keys"]
            a.shape(at(ks[0][0]) - 0.02, d["shape"], ks[0][1])
            for (t0_, _v0), (t1_, v1_) in zip(ks, ks[1:]):
                a.shape(at(t0_), d["shape"], v1_, at(t1_) - at(t0_))
        elif verb == "turn":
            if d.get("steps"):                       # {"steps": 4, "dur": 0.6}: turns round on small steps, head first
                cur = a.value("root.yaw", t)
                dl = ((d.get("yaw", 0.0) - cur + 180) % 360) - 180
                dl = -180.0 if abs(abs(dl) - 180) < 1 and d.get("side") == "r" else dl
                n_, D_ = int(d["steps"]), d.get("dur", 0.6)
                q_, sg = D_ / n_, 1 if dl > 0 else -1
                ld_ = d.get("lead", 0.0)                 # {"lead": 0.08}: eyes and head go into the turn this long
                a.move(t - ld_, 0.14, {"head.turn": sg * 38 if ld_ else -sg * 30}, ease="smooth")    # before the body
                a.move(t + 0.6 * D_, 0.4 * D_, {"head.turn": 0}, ease="smooth")
                for k_ in range(n_):
                    lg_ = "lleg" if (k_ % 2 == 0) == (dl > 0) else "rleg"
                    ts_ = t + k_ * q_
                    a.move(ts_, q_, {"root.yaw": cur + dl * (k_ + 1) / n_}, ease="linear")
                    a.move(ts_, 0.45 * q_, {lg_ + ".swing": 14, lg_ + ".knee": 30}, ease="out")
                    a.move(ts_ + 0.45 * q_, 0.5 * q_, {lg_ + ".swing": 0, lg_ + ".knee": 0}, ease="smooth")
            elif d.get("dur"):                       # {"dur": 0.45}: a slow turn of the body (the snappy turn takes
                cur = a.value("root.yaw", t)         # 3 frames), for a calm friend who looks round
                a.move(t, d["dur"], {"root.yaw": cur + ((d.get("yaw", 0.0) - cur + 180) % 360) - 180})
            else:
                W.turn(a, t, d.get("yaw", 0.0), scene=S)
        elif verb == "alive":
            SI.hold(a, t, at(d["until"]) if "until" in d else dur, kind="alive")
        elif verb == "turkey":                       # the person poofs into turkey `id` (its show time = t)
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=4, area=1.2)
            S.effect(t, "dust", pos=(a.value("root.x", t), a.value("root.y", t), 0.0), n=9, spread=2.2)
            S.effect(t, "sfx", name="ui_pop", gain=0.6)
            S.effect(t, "sfx", name="sparkle", gain=0.4)
            reactions.append((t, a))
        elif verb == "unturkey":                     # the person pops back (turkey `id` hides at t)
            a.visible = [(0.0, False), (t, True)]
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=5, area=1.5)
            S.effect(t, "sfx", name="sparkle", gain=0.6)
            reactions.append((t, a))
        elif verb == "sink":                         # {"to": depth studs (0 = standing on the floor), "dur"}
            sink_to(a, t, d.get("to", _depth_at(a, t) + d.get("by", 0.3)), d.get("dur", 0.35))
            if d.get("slam"):                        # "slam": true = a hard drop: thud, dust ring, floor impact
                px, py = a.value("root.x", t), a.value("root.y", t)
                S.effect(t + 0.05, "sfx", name="thud", gain=0.9)
                S.effect(t + 0.05, "dust", pos=(px, py, 0.0), n=9, spread=2.0)
                S.effect(t + 0.05, "impact", pos=(px, py, 0.05), style="ground", radius=2.0)
                reactions.append((t, a))
            else:
                S.effect(t, "sfx", name="hit_soft_light", gain=0.4)
        elif verb == "pop":                          # pop out of the floor like a cork: fast rise + hop + dust
            sink_to(a, t, 0.0, d.get("dur", 0.22))
            J.hop(a, t + d.get("dur", 0.22), scene=S)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "dust", pos=(px, py, 0.0), n=8, spread=1.8)
            S.effect(t, "sfx", name="boing", gain=0.6)
            if d.get("sparkle", True):               # "sparkle": false = only the dust (a big head hides half a star)
                S.effect(t + 0.1, "sparkle", pos=(px, py, 4.5), n=2, area=1.0)
            reactions.append((t, a))
        elif verb == "hold":                         # {"item": any propinfo.HAND item, "until", "arm": "down"}
            t_end = at(d["until"]) if "until" in d else dur
            item = d.get("item", "phone")
            hold_item(a, item, t - (0.5 if d.get("carried") else 0.0), t_end)      # (0.017 late: the hand was empty on frame 0)
            anim.arm_free(a, t - 0.3, t_end + 0.3, "rarm")           # the hand is where the item needs it
            own = propinfo.PROPS.get(item, {}).get("hold_pose")      # e.g. umbrella: arm raised overhead
            if own and d.get("arm") != "down":
                # "carried": True = the friend already held it like this before the beat (a shot that runs on from
                # the beat before): the pose is keyed half a second early, so frame 0 has the arm up (no snap)
                A.pose(a, t - (0.5 if d.get("carried") else 0.0), dict(own), face=d.get("face"))
                if t_end < dur - 0.2:
                    A.pose(a, t_end, {k: 0 for k in own})
            elif item not in ("phone", "camera") and d.get("arm") != "down":   # classic Roblox tool hold
                A.pose(a, t, {"rarm.swing": 88, "rarm.raise": -4}, face=d.get("face"))
                if t_end < dur - 0.2:
                    A.pose(a, t_end, {"rarm.swing": 0, "rarm.raise": 0})
        elif verb == "popper":                       # the held party_popper pops: paper petals fan out and flutter
            info = propinfo.PROPS["party_popper"]    # down (render/popfx.py). Pair with "hold" of party_popper.
            px, py, yw = a.value("root.x", t), a.value("root.y", t), math.radians(a.value("root.yaw", t))
            cs, sn = math.cos(yw), math.sin(yw)
            hs = float(getattr(a, "height_scale", None) or getattr(a, "scale", None) or 1.0)   # friend heights
            mx, my, mz = (v * hs for v in info["mouth"])
            ax, ay, az = info["aim"]
            # the renderer reads the real mouth from the held prop at the pop frame ("holder"); pos / aim here are
            # the fall-back for a pop carried over a cut ("age")
            S.effect(t, "confetti", pos=(round(px + mx * cs - my * sn, 3), round(py + mx * sn + my * cs, 3), round(mz, 3)),
                     aim=(round(ax * cs - ay * sn, 4), round(ax * sn + ay * cs, 4), az), seed=d.get("seed", 7),
                     n=d.get("n", 220), streamers=d.get("streamers", 6), dur=d.get("dur", 6.0), age=d.get("age", 0.0),
                     speed=d.get("speed", 1.0), size=d.get("size", 1.0), holder=a.name, mouth_z=info["mouth_z"])
            if not d.get("age"):
                S.effect(t, "sfx", name=d.get("sfx", "ui_pop"), gain=0.7)
                if d.get("act", True):               # the friend acts the pop: a small gather, arm up, recoil, joy
                    hp = info["hold_pose"]
                    sw, rs = hp["rarm.swing"], hp["rarm.raise"]
                    a.move(t - 0.34, 0.24, {"rarm.swing": sw - 8, "rarm.raise": rs + 10, "torso.pitch": 6,
                                            "head.nod": 5, "larm.raise": 10, "larm.swing": 12})          # gather
                    a.move(t - 0.08, 0.08, {"rarm.swing": sw, "rarm.raise": rs, "torso.pitch": 0, "head.nod": 0})   # pop
                    a.move(t, 0.09, {"rarm.swing": sw + 10, "rarm.raise": rs - 4, "torso.pitch": -7, "head.nod": -9,
                                     "larm.raise": 34, "larm.swing": 26})                                # arm up, lean back
                    a.move(t + 0.09, 0.16, {"rarm.swing": sw - 5, "rarm.raise": rs + 3, "torso.pitch": -3})   # recoil
                    a.move(t + 0.25, 0.3, {"rarm.swing": sw + 3, "rarm.raise": rs, "torso.pitch": 0, "head.nod": -4,
                                           "larm.raise": 22, "larm.swing": 14})
                    a.move(t + 0.55, 0.45, {"rarm.swing": sw, "head.nod": 0, "larm.raise": 0, "larm.swing": 0})
                    a.face(t - 0.34, d.get("face_before", "happy"))
                    a.face(t - 0.02, "pop_joy")          # open-eyed joy; kids3d never blinks on this face
                    a.face(t + d.get("joy", 1.0), d.get("face_after", "joy_open"))
                    reactions.append((t, a))
        elif verb == "selfie":                       # arm up, flash, click, sinks a notch
            A.pose(a, t - 0.25, {"rarm.swing": 150, "rarm.raise": -12, "head.nod": -12, "larm.swing": 0},
                   face=d.get("face", "smug"))
            hold_item(a, "phone", max(0.0, t - 0.45), t + 0.9)
            anim.arm_free(a, t - 0.6, t + 1.2, "rarm")
            S.effect(t, "flash", color="#ffffff", half=1.5, peak=d.get("flash", 0.45), frames=5)
            S.effect(t, "sfx", name="ui_toggle", gain=0.6)
            if d.get("sink", 0.3):
                sink_to(a, t + 0.05, _depth_at(a, t) + d.get("sink", 0.3), 0.3)
                S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.3)
            reactions.append((t, a))
        elif verb == "photo":                        # camera to the eye, flash; the target rises a notch
            A.pose(a, t - 0.3, {"rarm.swing": 95, "larm.swing": 95, "rarm.raise": 18, "larm.raise": 18,
                                "head.nod": 5}, face=d.get("face", "happy"))
            hold_item(a, d.get("item", "camera"), max(0.0, t - 0.5), t + 1.0)
            S.effect(t, "flash", color="#ffffff", half=2.0, peak=d.get("flash", 0.6), frames=6)
            S.effect(t, "sfx", name="ui_toggle", gain=0.7)
            if d.get("target") in actors:
                tg = actors[d["target"]]
                sink_to(tg, t + 0.08, max(0.0, _depth_at(tg, t) - d.get("lift", 0.4)), 0.35)
                S.effect(t + 0.1, "sparkle", pos=(tg.value("root.x", t), tg.value("root.y", t), 4.5), n=1)
                S.effect(t + 0.1, "sfx", name="rise", gain=0.4)
            reactions.append((t, a))
        elif verb == "loop":                         # repeated arm motion: scrub / stir / sharpen
            A.loop(a, t, at(d["until"]) if "until" in d else dur, kind=d.get("kind", "scrub"))
        elif verb == "sit":                          # {"on": "chair2" | "bench1" | "bed" | "swing1" | "floor", "h"}
            on = d.get("on", "floor")
            ps = _prop_seat(b, on)
            if ps:                                   # a seat on a library prop ("sled1"): rides along its path
                done = sit_on_prop(S, a, t, ps[0], ps[1], at, face=d.get("face"), seated=bool(d.get("seated")))
                SI.sit_idle(a, done, at(d["until"]) if "until" in d else dur)
                reactions.append((t, a))
                continue
            if on == "floor" and d.get("seated"):    # {"on": "floor", "seated": true}: the beat opens with the friend
                SI.use_hip_pivot(a)                  # already sitting on the ground (sat down in the beat before)
                sp_ = SI.P["sit_pitch"]
                if d.get("face"):
                    a.face(max(0.0, t - F), d["face"])
                a.key(t, {"root.z": 0.0, "torso.pitch": sp_, "legs.swing": 90 + sp_, "legs.twist": -SI.P["leg_splay"],
                          "legs.raise": 0, "arms.raise": SI.P["sit_arms_raise"], "arms.swing": SI.P["sit_arms_swing"],
                          "head.nod": SI.P["head_rest"]})
                SI.sit_idle(a, t, at(d["until"]) if "until" in d else dur)
                reactions.append((t, a))
                continue
            if on == "floor":
                st_ = dict(h=0.0)
            else:
                st_ = propinfo.seat(b.get("set", "baseplate"), on, list(S.props) + [p for p in b.get("props", []) if p.get("pos")])
            st_["box"] = False
            done = SI.sit(a, t, seat=st_, scene=S, face=d.get("face"))
            if on.startswith("swing"):
                done = U.hold_ropes(a, done)
            SI.sit_idle(a, done, at(d["until"]) if "until" in d else dur)
            reactions.append((t, a))
        elif verb == "splash":                       # puddle jump: crouch, high jump, squash, drops + rings
            W.release(a, t)                          # {"height": 2.2, "to": [x, y] (optional), "drops": false}
            tl = KJ.splash_jump(a, t, height=d.get("height", 2.2), scene=S, to=d.get("to"),
                                splash=d.get("drops", True), gain=d.get("gain", 1.0))
            if d.get("face"):
                a.face(t, d["face"])
            reactions.append((t, a))
            falls_soft.append((tl, a))
        elif verb == "swing":                        # {"on": "swing1", "until", "going": true, "amp": 26, "period": 1.5}
            # getting on: "lead" crouch s, "up" hop height, "push": "forward" (comes from behind with speed); "tail" deg
            # held up and "lean" most lean deg: a tail at seat height stays off the board
            on = d.get("on", "swing1")                # really swings: the seat and ropes move with the friend
            plist = list(S.props) + [p for p in b.get("props", []) if p.get("pos")]
            st_ = propinfo.seat(b.get("set", "baseplate"), on, plist)
            sp_ = next((p for p in plist if p.get("prop") in propinfo.SWING_PROPS), {})
            sc_ = sp_.get("scale", 1.0)
            W.release(a, t)
            if d.get("face"):
                a.face(t, d["face"])
            if sp_.get("prop", "swing_set") == "swing_set":
                info = SW.swing(a, t, st_, scene=S, T0=T0, until=at(d["until"]) if "until" in d else None,
                                going=bool(d.get("going")), amp=d.get("amp", 26.0), period=d.get("period", 1.5),
                                scale=sc_)
            else:                                    # the kids swing: its own arc, period and rope distance
                info = SW.swing(a, t, st_, scene=S, T0=T0, until=at(d["until"]) if "until" in d else None,
                                going=bool(d.get("going")), amp=d.get("amp"), period=d.get("period"),
                                scale=sc_, kind=sp_["prop"], legs=d.get("legs"), lead=d.get("lead", 0.2),
                                up=d.get("up", 0.9), push=d.get("push"), tail=d.get("tail", 0.0), max_lean=d.get("lean"),
                                tuck=d.get("tuck"))
            swingers[int(on[5:] or 1) - 1] = info
            if not d.get("going"):
                S.effect(info["t_sit"], "sfx", name="hit_soft_light", gain=0.4)
            reactions.append((t, a))
        elif verb == "stand":
            SI.stand_up(a, t, face=d.get("face"))
        elif verb == "climb":                        # {"to": z[, "dur": s]}: the floor under this actor goes to
            sp_ = _prop_spot(b, d["on"]) if "on" in d else None      # height z: in dur s, or (no dur) along the walk
            if "on" in d and sp_ is None:                            # after it. {"on": "stones3"}: the top of spot 3 of
                raise ValueError("climb: no prop spot %r in this beat" % (d["on"],))     # that prop (propinfo "spots")
            # a climb with "dur": 0 inside the first frame = already up there when the beat starts (frame 0 too:
            # cue times carry a tiny order offset, which left the friend on the ground for one frame)
            climb_to(a, 0.0 if (t < 0.03 and d.get("dur") == 0) else t, sp_[2] if sp_ else d["to"], d.get("dur"))
        elif verb in ("lie", "sleep"):              # {"x", "y", "z" (bed top 2.5), "yaw"} or {"on": "bed"}
            if d.get("on") == "bed":
                lx, ly, lz, lyaw = -8.6, -3.6, 2.6, 0.0
            else:
                lx, ly = d.get("x", a.value("root.x", t)), d.get("y", a.value("root.y", t))
                lz, lyaw = d.get("z", 0.0), d.get("yaw", 0.0)
            done = U.lie(a, t, lx, ly, lz, lyaw, dur=d.get("dur", 0.45), belly=d.get("belly", False),  # dur 0.01: already lying
                         face="sleep" if verb == "sleep" else d.get("face"))
            if verb == "sleep":
                U.sleep_layer(a, done, dur)
        elif verb == "eat":                          # pair with "hold" of a cookie / pizza_slice
            if d.get("item"):
                hold_item(a, d["item"], t, at(d["until"]) if "until" in d else dur)
            U.eat(a, t, at(d["until"]) if "until" in d else dur)
            reactions.append((t, a))
        elif verb == "rock_race":                    # {"to": [x, y], "dur": 2.0}: sits in a rocking chair that
            x0, y0 = a.value("root.x", t), a.value("root.y", t)  # rocks itself along to [x, y] (the maze, 2026-11-20)
            x1, y1 = d["to"]
            yaw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
            ride = d.get("dur", 2.0)
            done = SI.sit(a, t, seat=dict(x=x0, y=y0, yaw=yaw, h=1.6, box=False), scene=S, face=d.get("face"))
            cx, cy = a.value("root.x", done), a.value("root.y", done)
            a.move(done, ride, {"root.x": cx + (x1 - x0), "root.y": cy + (y1 - y0)}, ease="linear")
            n = max(2, int(ride / 0.2))
            for k in range(n):                       # rock back and forth while rolling
                a.move(done + k * ride / n, ride / n, {"torso.pitch": 10 if k % 2 else -8, "head.nod": 6 if k % 2 else -4},
                       ease="out")
            fy = math.radians(yaw)
            ox, oy = math.sin(fy) * 0.0, -math.cos(fy) * 0.0
            keys = [(0.0, x0, y0, yaw, 0.0, 0.0), (done, x0, y0, yaw, 0.0, 0.0)]
            for k in range(n + 1):
                tk = done + k * ride / n
                u = k / n
                keys.append((tk, x0 + (x1 - x0) * u + ox, y0 + (y1 - y0) * u + oy, yaw, 0.0, (9 if k % 2 else -9)))
            S.props.append(dict(kind="lib", prop="rocking_chair", name="rocking chair", said=True, pos=(x0, y0, 0.0),
                                yaw=yaw, scale=1.0, size=propinfo.size("rocking_chair"), path=keys))
            walkers.append((t, a))
        elif verb == "ride":                         # {"to": [x, y], "until": "w9"}: pedal a bike there
            U.ride(S, a, t, at(d["until"]) if "until" in d else dur, d["to"][0], d["to"][1])
            walkers.append((t, a))
        elif verb == "break":                        # {"item": "cookie", "into": "cookie_pieces"}: snap it in two hands
            U.break_item(a, t, d.get("item", "cookie"), d.get("into", "cookie_pieces"),
                         hold_to=at(d["until"]) if "until" in d else dur)
            px, py, yw = a.value("root.x", t), a.value("root.y", t), math.radians(a.value("root.yaw", t))
            S.effect(t, "sfx", name=d.get("sfx", "ui_pop"), gain=0.6)
            S.effect(t, "sparkle", pos=(px - math.sin(yw) * 1.6, py + math.cos(yw) * 1.6, 3.2), n=3, area=0.6)
            reactions.append((t, a))
        elif verb == "give":                         # {"to": "mia", "item": "cookie"}
            U.give(a, actors[d["to"]], t, d.get("item", "cookie"),
                   hold_to=at(d["until"]) if "until" in d else dur)
            busy.add(d["to"])
            reactions.append((t, a))
        elif verb == "bug":                          # {"to": 1 spots | 2 antennae | 3 wings, "dur"}
            st_ = float(d.get("to", 1))
            bug_to(a, t, st_, d.get("dur", 0.9 if st_ <= 1 else 0.3))
            px, py = a.value("root.x", t), a.value("root.y", t)
            if st_ <= 1:
                S.effect(t, "sfx", name=d.get("sfx", "hit_soft_light"), gain=0.5)
            else:
                S.effect(t, "sfx", name="boing" if st_ < 3 else "whoosh", gain=0.6)
                S.effect(t, "sparkle", pos=(px, py, 5.2 if st_ < 3 else 3.5), n=2, area=0.8)
            reactions.append((t, a))
        elif verb == "cure":                         # drawn cootie shot: spots/antennae/wings gone, lands
            bug_to(a, t, 0.0, 0.15)
            if getattr(a, "fly_keys", None):
                fly_to(a, t, 0.0, 0.45)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "sparkle", pos=(px, py, 3.0), n=6, area=1.6)
            S.effect(t, "sfx", name="sparkle", gain=0.7)
            reactions.append((t, a))
        elif verb == "hug":                          # {"to": "mom", "until"}: both turn in and wrap their arms
            tg = actors[d["to"]]
            busy.add(d["to"])
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.6)
            hug = {"arms.swing": (88, 88), "arms.raise": (-30, -30), "arms.twist": (0, 0), "head.tilt": 8}
            _contact(S, a, tg, t - 0.4, t_end + 0.4)
            for p_, q_ in ((a, tg), (tg, a)):
                W.face(p_, t - 0.2, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                A.pose(p_, t, hug, face=d.get("face", "happy"))
                if t_end < dur - 0.2:
                    A.pose(p_, t_end, "neutral")
            S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.35)
            reactions.append((t, a))
        elif verb == "high_five":                    # {"to": "red"}: hands meet overhead with a slap
            tg = actors[d["to"]]
            busy.add(d["to"])
            _contact(S, a, tg, t - 0.4, t + 0.6)
            for p_, q_, arm in ((a, tg, "rarm"), (tg, a, "larm")):
                W.face(p_, t - 0.25, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                anim.arm_free(p_, t - 0.4, t + 0.6, arm)      # the hands must meet: no arm clamp
                A.pose(p_, t - 0.2, {arm + ".swing": 150, arm + ".raise": -18}, face=d.get("face", "happy"))
                A.pose(p_, t + 0.45, "neutral")
            mx = (a.value("root.x", t) + tg.value("root.x", t)) / 2
            my = (a.value("root.y", t) + tg.value("root.y", t)) / 2
            S.effect(t, "sfx", name="punch_light", gain=0.8)
            S.effect(t, "sparkle", pos=(mx, my, 6.0), n=2, area=0.6)
            reactions.append((t, a))
        elif verb == "draw":                         # {"on": "lily" (optional), "until"}: marker circles
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.2)
            hold_item(a, d.get("item", "marker"), t, t_end)
            if d.get("on") in actors:
                tg = actors[d["on"]]
                W.face(a, t - 0.2, tg.value("root.x", t), tg.value("root.y", t) + CHEAT, scene=S)
                _contact(S, a, tg, t - 0.2, t_end + 0.3)
                busy.add(d["on"])
            A.loop(a, t, t_end, kind="draw")
            if t_end < dur - 0.2:
                A.pose(a, t_end, "neutral")
            S.effect(t + 0.1, "sfx", name="ui_pop", gain=0.3)
        elif verb == "piggyback":                    # {"who": "mellow", "carry": "nubi"[, "on": true]}: the rider hops
            tg = actors[d["carry"]]                  # onto the carrier's back and stays there for the beat; the
            busy.add(d["carry"])                     # carrier may walk, run or turn (moves/carry.py)
            W.release(tg, t)
            _contact(S, a, tg, max(0.0, t - 0.2), dur + 1.0)
            CY.piggyback(a, tg, t, scene=S, on=bool(d.get("on")), hold=d.get("hold", True), high=bool(d.get("high")))
            reactions.append((t, a))
        elif verb == "scoop":                        # {"who": "dad", "target": "lily"}: lifts them into his arms
            tg = actors[d["target"]]
            busy.add(d["target"])
            A.lift(a, t, "hold_forward")
            _contact(S, a, tg, t - 0.2, dur)
            yaw = math.radians(a.value("root.yaw", t))
            fx, fy = -math.sin(yaw), math.cos(yaw)
            U.lie(tg, t + 0.1, a.value("root.x", t) + fx * 1.5, a.value("root.y", t) + fy * 1.5, 3.0,
                  a.value("root.yaw", t) + 90.0, face=d.get("face"))
            S.effect(t, "sfx", name="whoosh", gain=0.4)
            reactions.append((t, a))
        elif verb == "fly":                          # {"h": 5 (studs), "dur"}: hover with a buzz bob
            fly_to(a, t, d.get("h", 5.0), d.get("dur", 0.6))
            S.effect(t, "sfx", name="whoosh", gain=0.5)
        elif verb == "land":
            fly_to(a, t, 0.0, d.get("dur", 0.45))
        elif verb == "hide":
            a.show(t, False)
        elif verb == "vanish":                       # gone forever: poof of sparkles and the person disappears
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=6, area=1.6)
            S.effect(t, "sfx", name="ui_pop", gain=0.5)
        elif verb == "show":
            a.visible = [(0.0, False), (t, True)]
        elif verb in NYP.VERBS:                      # New Year special (moves/nyplay.py): planted feet, hands on the clock, neck, wink
            NYP.verb(S, b, a, d, t, at, actors, dur)
        elif verb == "set" or verb in SLP.VERBS:                      # sled play (moves/sledplay.py): hold_on, tug, plop, scoot ...
            _sled_play(S, b, a, d, t, at, actors, dur)
            if verb in ("tug", "plop"):
                reactions.append((t, a))
        else:
            raise ValueError("unknown verb %r in beat %d" % (verb, i))
    if on_hill:
        for n_, a in actors.items():
            a.hill_sink = b.get("hill_sink", {}).get(n_)
            HP.feet_on(a, calm=b.get("hill_legs", plan.p.get("hill_legs")) == "calm")
        HP.lift_effects(S)
    for d in b.get("do", []):
        if d.get("do") == "turkey":                  # turkeys born from a person appear when the person vanishes
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("show", d.get("at", 0.0))
                    tk.setdefault("at", d["who"])
        if d.get("do") == "unturkey":
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("hide", d.get("at", 0.0))
    for name, a in actors.items():
        if name not in busy:
            SI.hold(a, 0.0, dur, kind="alive")
        else:
            U.alive_layer(a, 0.0, dur)               # busy characters never freeze between actions
    # held reaction poses relax back to rest after ~1.6 s unless something else moves the arms first
    UPPER = ("pose", "point", "wave", "shock", "selfie", "photo", "hold", "eat", "give", "break", "sit", "lie", "sleep",
             "ride", "loop", "fall", "drop", "fall_back")
    evs = [(at(d.get("at", 0.0)), d) for d in b.get("do", []) if d.get("do") in UPPER and "who" in d]
    for t_, d in evs:
        if d["do"] != "pose" or d.get("keep"):
            continue
        nxt = min([u for u, e in evs if e["who"] == d["who"] and u > t_ + 0.01] + [dur])
        tr = t_ + d.get("hold", 1.6)
        if tr < nxt - 0.3 and tr < dur - 0.4:
            A.pose(actors[d["who"]], tr, "neutral")
    add_turkeys(S, b, at, actors)
    add_followers(S, b, at, actors, cast, i)
    for (na, nb, c0, c1) in b.get("contacts", []):  # intended touching: [["kai", "red", "w8", "w12"]] (holding hands)
        _contact(S, actors[na], actors[nb], at(c0), at(c1) if c1 != "end" else dur)
    for fr in b.get("frames", []):                   # invisible framing box for "prop:<name>" shots (aerials):
        S.props.append(dict(kind="frame", name=fr["name"], pos=tuple(fr["pos"]), size=tuple(fr["size"]), yaw=0))
    for sg in b.get("signs", []):                    # floating sign: {"text": "3 DAYS", "over": "lily" | "pos": [x,y,z],
        show = at(sg.get("show", 0.0))               #   "show": "w0", "hide": "w5", "color": "#facc15", "size": 1.0}
        if sg.get("over") in actors:
            o = actors[sg["over"]]
            pos = (o.value("root.x", show), o.value("root.y", show), sg.get("z", 6.4))
        else:
            pos = tuple((list(sg.get("pos", [0, 0, 6])) + [6.0])[:3])
        vis = [[0.0, show <= 0.0]] + ([[show, True]] if show > 0 else [])
        if "hide" in sg:
            vis.append([at(sg["hide"]), False])
        S.props.append(dict(kind="sign", text=sg["text"], pos=pos, vis=vis, show=show, color=sg.get("color", "#facc15"),
                            size=sg.get("size", 1.0), name="sign"))
        S.effect(show, "sfx", name=sg.get("sfx", "ding"), gain=0.5)
    for pr in b.get("props", []):
        if pr.get("prop"):                           # prop library: {"prop": "cookie_jar", "on": "dining_table", "x"}
            if pr.get("on"):
                px, py, pz = propinfo.place_on(b.get("set", "baseplate"), pr["on"], pr.get("x"), pr.get("y"))
            else:
                px, py, pz = (list(pr["pos"]) + [0.0])[:3]
            if pr["prop"] in propinfo.SWING_PROPS and swingers:   # someone swings: still frame + moving seats with ropes
                KS_ = SW.KINDS[pr["prop"]]
                sc_ = pr.get("scale", 1.0)
                nm = pr.get("name", pr["prop"])
                said = any(w and re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
                S.props.append(dict(kind="lib", prop=KS_["frame"], name=nm, said=said, pos=(px, py, pz),
                                    yaw=pr.get("yaw", 0), scale=sc_,
                                    size=tuple(v * sc_ for v in propinfo.size(KS_["frame"]))))
                for k_ in (0, 1):
                    info = swingers.get(k_)
                    if info is None:
                        st_ = propinfo.seat(b.get("set", "baseplate"), "swing%d" % (k_ + 1), [dict(pr, pos=(px, py, pz))])
                        info = dict(theta=lambda _t: 0.0, half=1.9 if pr["prop"] != "swing_set" else 0.55,
                                    seat=(st_["x"], st_["y"], st_["yaw"]), scale=sc_, kind=pr["prop"])
                    sp = KS_["seat_prop"] % ("red" if k_ == 0 else "blue", int(round(info["half"] * 100)))
                    keys = SW.seat_path(info, dur, FPS)
                    S.props.append(dict(kind="lib", prop=sp, name=None, said=False, pos=tuple(keys[0][1:3]) + (keys[0][4],),
                                        yaw=pr.get("yaw", 0), scale=sc_, size=propinfo.size(sp), path=keys))
                continue
            nm = pr.get("name", pr["prop"])
            said = any(w and re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
            if said and "prop:" + nm in (b.get("not_shown") or {}):      # opt-in: the prop is in the picture, only not whole
                said = False
                print("  waiver: prop:%s - %s" % (nm, b["not_shown"]["prop:" + nm]))
            lp = dict(kind="lib", prop=pr["prop"], name=nm, said=said, pos=(px, py, pz),
                      yaw=pr.get("yaw", 0), scale=pr.get("scale", 1.0),
                      size=tuple(v * pr.get("scale", 1.0) for v in propinfo.size(pr["prop"])))
            if pr.get("roll"):          # a ball: turns by the distance its path travels (propinfo "roll_r")
                if pr.get("roll0"):
                    lp["roll0"] = pr["roll0"]   # degrees already rolled at the first key
                lp["roll"] = pr["roll"]         # true, or "slope" (a wheel on a hill: sets.py)
            if pr.get("path"):          # moving prop: [[t, x, y, yaw(, z, pitch, scale)], ...], t = seconds or "wN"
                lp["path"] = [tuple([at(k[0]) if isinstance(k[0], str) else at(k[0])] + [float(v) for v in k[1:]])
                              for k in pr["path"]]
                for k_ in range(len(lp["path"])):    # pad z with the prop's own height so 4-value keys keep it
                    if len(lp["path"][k_]) == 4:
                        lp["path"][k_] = lp["path"][k_] + (pz,)
                if pr.get("smooth"):                 # eased path: one key per frame from the same curve the
                    fn_, ta_, tb_ = _smooth_path(pr, at)             # sitters follow (_prop_at)
                    lp["path"] = []
                    for q in range(int(round(ta_ * FPS)), int(round(tb_ * FPS)) + 1):
                        v_ = fn_(q / FPS)            # (x, y, z, yaw, pitch[, scale]) -> (t, x, y, yaw, z, pitch ...)
                        lp["path"].append((q / FPS, v_[0], v_[1], v_[3], v_[2], v_[4]) + tuple(v_[5:]))
            if pr.get("tow") in actors:      # {"tow": "tavi"}: pulled along by that walker, keeping the distance
                o = actors[pr["tow"]]        # it has at the beat start (and the walker's "climb" height)
                ox, oy, oz = o.value("root.x", 0.0), o.value("root.y", 0.0), _climb_z(o, 0.0)
                n_ = max(1, int(round(dur * FPS)))    # one key per frame (was 12 a second: stepped at 24 fps)
                lp["path"] = [(q / FPS, px + o.value("root.x", q / FPS) - ox, py + o.value("root.y", q / FPS) - oy,
                               float(pr.get("yaw", 0)), pz + _climb_z(o, q / FPS) - oz, float(pr.get("pitch", 0)))
                              for q in range(n_ + 1)]
            if pr.get("show") is not None or pr.get("hide") is not None:      # {"show": "w3", "hide": "w9"}
                sh = at(pr["show"]) if pr.get("show") is not None else 0.0
                lp["vis"] = [[0.0, sh <= 0.0]] + ([[sh, True]] if sh > 0 else [])
                if pr.get("hide") is not None:
                    lp["vis"].append([at(pr["hide"]), False])
            S.props.append(lp)
            continue
        # simple boxes: {"pos": [x, y, z_bottom], "size": [...], "color"}
        nm = pr.get("name")
        said = bool(nm) and any(re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
        S.props.append(dict(kind="box", pos=tuple(pr["pos"]), size=tuple(pr["size"]), color=pr.get("color", "#a3a2a5"),
                            yaw=pr.get("yaw", 0), name=nm, said=said))
    # extras
    info = setinfo.get(S.set)
    life = b.get("life", [4, 2] if info.get("lanes") else [0, 0])
    if life[0] or life[1]:
        xs = [a.value("root.x", 0) for a in actors.values()] or [0]
        ys = [a.value("root.y", 0) for a in actors.values()] or [0]
        ko = (min(xs) - 8, min(ys) - 4, max(xs) + 8, max(ys) + 4)
        avoid = tuple(set(cast.values()))           # extras never look like a story character
        if life[0]:
            crowd.walkers(S, 0.0, dur, n=life[0], seed=11 + i, keep_out=ko, avoid=avoid)
        if life[1]:
            crowd.groups(S, 0.0, dur, n=life[1], seed=61 + i, avoid=avoid)
    if b.get("bus") is not None:
        bus_pass(S, at(b["bus"]), direction=b.get("bus_dir", 1))
    for name, tt, g in b.get("sfx", []):
        S.effect(at(tt), "sfx", name=name, gain=g)
    if (b["fx"] if "fx" in b else plan.p.get("fx")):               # screen effects (snow, rain): core/fx.py
        import fx as FX
        FX.from_plan(S, b["fx"] if "fx" in b else plan.p.get("fx"), at, T0)
        for m in S.fx_problems:                                    # make_video check lists these; a render says so
            print("beat %d fx problem (effect left out): %s" % (i, m), file=sys.stderr)
    if b.get("cloud"):                               # film 5: the little cloud, breaths, rain, rainbow (moves/cloudplay.py)
        import cloudplay
        cloudplay.stage(b["cloud"], S, actors, at)
    if b.get("newyear"):                             # New Year special: clock, ice, glow, winding key, fireworks, letters (moves/newyearplay.py)
        import newyearplay
        newyearplay.stage(b["newyear"], S, actors, at)
    if b.get("sparkly"):                             # film 6: shining prints, tree lights, bag, sparkles (moves/sparklyplay.py)
        import sparklyplay
        sparklyplay.stage(b["sparkly"], S, actors, at)
    if b.get("rock"):                                # film 4: Duru as the rock, his cover, drum and riders (moves/rockplay.py)
        rockplay.stage(plan, b, i, S, actors, at, T0)
    # shots
    group = list(actors.values())
    if b.get("shots"):
        for sh in b["shots"]:
            if sh.get("view"):                       # a camera given in numbers (a layout the VP has passed): core cut + glide
                C.view(S, at(sh.get("at", 0.0)), sh, actors, at)
                continue
            on = sh.get("on")
            if isinstance(on, dict):                 # frame a spot (e.g. a turkey): invisible stand-in actor there
                px = S.actor("_spot%d" % len(S.actors), avatar="red", x=on["x"], y=on["y"], yaw=on.get("yaw", 0))
                px.visible = [(0.0, False)]
                px.extra = False
                SI.hold(px, 0.0, dur, kind="dead")
                z_spot = float(on.get("z") or 0.0) + (HP.ground(on["x"], on["y"]) if on_hill else 0.0)
                if z_spot:                           # a spot up on a hill
                    px.layer(lambda _a, _t, z_=z_spot: {"root.z": z_})
                subj = px
                # a spot is usually a small creature: frame it wide from chest height (never inside it)
                sh = dict(sh, size="medium" if sh.get("size") in ("close", None) else sh["size"],
                          height="chest" if sh.get("height") == "ground" else sh.get("height", "chest"))
            else:
                def _res(n):                          # "prop:<name>" frames a prop (pos + size) like an actor
                    if isinstance(n, str) and n.startswith("prop:"):
                        pn = n[5:].lower()
                        for pr in S.props:
                            if pn in ((pr.get("name") or "").lower(), (pr.get("prop") or "").lower()):
                                if pr.get("path") and (sh.get("follow") or at(sh.get("at", 0.0)) > 0.06):
                                    # a moving prop (the empty sled): frame it where it is when the shot starts,
                                    # and a "follow" shot rides along with it
                                    fn = lambda tt, _k=pr["path"]: _path_pos(_k, tt)
                                    return dict(pos=fn(at(sh.get("at", 0.0))), size=pr["size"], yaw=pr.get("yaw", 0),
                                                pos_fn=fn)
                                return dict(pos=pr["pos"], size=pr["size"], yaw=pr.get("yaw", 0))
                        raise ValueError("beat %d: shot on unknown prop %r" % (i, n))
                    return actors[n]
                subj = [_res(n) for n in on] if isinstance(on, list) else (_res(on) if on else group)
            t = at(sh.get("at", 0.0))
            t = 0.0 if t < 0.06 else t
            if _is_kids_cam(sh):                     # smooth kids camera moves (zoom, track, orbit, body part, ots)
                later = [at(x.get("at", 0.0)) for x in b["shots"]]
                t_end = min([x for x in later if x > t + 0.05] + [dur])
                _kids_cam(S, sh, t, t_end, subj, actors, at)
                continue
            subj_list = subj if isinstance(subj, list) else [subj]
            others = [x for x in actors.values() if x not in subj_list]
            c = None
            base_az = sh.get("az", 0)
            for daz in (0, 45, -45, 90, -90, 135, -135):      # auto-rotate until no cast member blocks the lens
                c = C.shot(S, t, subj, size=sh.get("size", "medium"), height=sh.get("height", "chest"),
                           az=base_az + daz, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                           follow=sh.get("follow", False), pose_t=at(sh["pose_at"]) if "pose_at" in sh else None,
                           world_az=sh.get("world_az", False))
                if not others or not _blocked(S, t, others):
                    break
                S.cuts.pop()
                c = None
            if c is None:
                c = C.shot(S, t, subj, size=sh.get("size", "medium"), height=sh.get("height", "chest"),
                           az=base_az, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                           follow=sh.get("follow", False), world_az=sh.get("world_az", False))
            if "kick" in sh:
                C.kick(c, at(sh["kick"]))
            if "punch" in sh:
                C.punch(c, at(sh["punch"]), sh.get("punch_amount", 0.13))
    else:
        _auto_shots(S, i, group, falls, walkers, reactions, dur)
    if plan.p.get("lips"):                           # dialogue: mouths that follow the words (core/lipsync.py)
        import lipsync
        lipsync.before(plan, b, S, actors, at, T0)
    GS.finish(plan, b, i, S, actors, at)             # acting kit: eyes, blinks, listeners (only when asked for)
    if plan.p.get("lips"):
        lipsync.after(plan, b, S, actors, T0)
    return S


# ------------------------------------------------------------------ smooth kids camera (2026-12-22)

CAM_KEYS = ("cam", "to_on", "to_size", "to_az", "to_height", "part", "ots")
CAM_PRESETS = {
    # name: defaults (only where the shot does not say)
    "zoom_out": dict(size="close", to_size="wide"),
    "zoom_in": dict(size="wide", to_size="close"),
    "track_side": dict(az=80, follow=True),
    "track_front": dict(az=0, follow=True),
    "orbit": dict(orbit=40),
    "low": dict(height="ground"),
    "high": dict(height="high"),
    "top": dict(height="top", size="wide"),
    "hold": dict(),
    "toward": dict(),      # still camera ahead on the path: the friend comes from far and runs out past the lens
    "away": dict(),        # still camera behind the start: the friend runs away and gets small
}
CAM_WAIVE = {"toward": ("TINY", "EDGE"), "away": ("TINY", "EDGE", "BACK")}
PARTS_BOX = {"feet": (0.0, 0.7, 2.6, 1.5), "hand": (2.2, 3.0, 2.2, 1.6), "face": (3.2, 5.6, 3.0, 2.4),
             "talk": (2.2, 4.8, 3.0, 2.4)}       # talk: chin to brow of a kids friend, for a talking close-up (mouth in the middle)


def _is_kids_cam(sh):
    return any(k in sh for k in CAM_KEYS)


def _kids_cam(S, sh, t, t_end, subj, actors, at):
    """One shot whose camera glides from a start framing to an end framing with ease in and ease out (no speed at
    the cut and none at the end), optionally riding along with a moving friend.
      "cam": zoom_out | zoom_in | track_side | track_front | orbit | low | high | top | hold
      "size" / "to_size", "az" / "to_az" (or "orbit": deg), "height" / "to_height": start / end framing
      "over": seconds the move takes (default: the whole shot), "settle": seconds held at the end (default 0.25)
      "follow": true = ride along with the first friend's path (exactly, no lag); "part": feet | hand | face
      "ots": "<name>" = over that friend's shoulder (camera/shots.py ots), held"""
    sh = dict(CAM_PRESETS.get(sh.get("cam", "hold"), {}), **sh)
    pose_t = at(sh["pose_at"]) if "pose_at" in sh else t
    subs = subj if isinstance(subj, list) else [subj]
    lead = next((x for x in subs if C._is_actor(x)), None)
    waive = list(sh.get("ok", [])) + list(CAM_WAIVE.get(sh.get("cam"), ()))
    if sh.get("cam") in ("toward", "away") and lead is not None:
        return _run_past_cam(S, sh, t, t_end, lead, subs, waive)
    if sh.get("ots") in actors and lead is not None:
        cam = C.ots(S, t, lead, over=actors[sh["ots"]], side=sh.get("ots_side", "right"),
                    size=sh.get("size", 0.30) if not isinstance(sh.get("size"), str) else 0.30, move="hold")
        return cam
    fsub = subj
    if sh.get("part") in PARTS_BOX and lead is not None:      # a small box at the feet / hand / face
        z0, z1, wd = (v * lead.size for v in PARTS_BOX[sh["part"]][:3])     # grows with the friend ("heights")
        w_ = lead.world(pose_t)
        yw = w_["yaw"]
        ox = 1.1 * lead.size if sh["part"] == "hand" else 0.0  # the right hand
        px = w_["loc"][0] + ox * math.cos(yw)
        py = w_["loc"][1] + ox * math.sin(yw)
        fsub = dict(pos=(px, py, w_["loc"][2] + z0), size=(wd, wd, z1 - z0), yaw=math.degrees(yw))
        sh.setdefault("size", 0.6)
        if not sh.get("world_az"):
            sh = dict(sh, az=sh.get("az", 0) + math.degrees(yw), world_az=True)
            if "to_az" in sh:
                sh["to_az"] += math.degrees(yw)

    def fr(size, height, az, on2=None):                   # "to_on": {"x", "y"}: the framed point slides there
        v = C.frame(S, fsub, pose_t, size=size, height=height, az=az, world_az=sh.get("world_az", False),
                    side=sh.get("side", 0.0), fov=sh.get("fov"), el=sh.get("el"), face_y=sh.get("face_y"))
        if on2 and isinstance(sh.get("on"), dict):
            v["tx"] += on2["x"] - sh["on"]["x"]
            v["ty"] += on2["y"] - sh["on"]["y"]
            v["tz"] += sh.get("to_z", 0.0)                # studs the framed point also rises ("to_on" alone is x and y only)
        return v
    s0, h0, a0 = sh.get("size", "medium"), sh.get("height", "chest"), sh.get("az", 0)
    s1, h1 = sh.get("to_size", s0), sh.get("to_height", h0)
    a1 = sh.get("to_az", a0 + sh.get("orbit", 0))
    v0, v1 = fr(s0, h0, a0), fr(s1, h1, a1, sh.get("to_on"))
    v0["roll"] = float(sh.get("roll", 0.0))              # tilted horizon for exciting shots (10-25), eased
    v1["roll"] = float(sh.get("to_roll", v0["roll"]))
    cam = S.cut(t, **v0)
    cam.pass_by = bool(sh.get("pass_by"))                # foreground things may sweep past the lens
    R = C.rig(cam)
    ta = t + sh.get("lead_in", 0.0)
    tb = t + sh["over"] if "over" in sh else max(ta + 0.3, t_end - sh.get("settle", 0.25))
    for n in cam.NAMES:
        if abs(v1[n] - v0[n]) > 1e-6:
            cam.ch[n].key(ta, v0[n], "smooth")
            cam.ch[n].key(tb, v1[n], "smooth")
    if sh.get("follow") and lead is not None:

        def path(tt):
            xs = [lead.value("root.x", tt + k) for k in (-0.06, 0.0, 0.06)]
            ys = [lead.value("root.y", tt + k) for k in (-0.06, 0.0, 0.06)]
            return sum(xs) / 3, sum(ys) / 3
        p0 = path(t)
        if getattr(lead, "ride_fn", None):               # sitting on a moving prop seat (sled): follow the ride, with
            r0 = lead.ride_fn(t)                         # its height (the keyed root stands still on the seat)
            R.off(lambda tt: dict(zip(("dx", "dy", "dz"), (p - q for p, q in zip(lead.ride_fn(tt), r0)))))
        else:
            up = (lambda tt: _climb_z(lead, tt) - _climb_z(lead, t)) if sh["follow"] == "up" else (lambda tt: 0.0)
            R.off(lambda tt: dict(dx=path(tt)[0] - p0[0], dy=path(tt)[1] - p0[1], dz=up(tt)))
    elif sh.get("follow") and subs and isinstance(subs[0], dict) and subs[0].get("pos_fn"):      # a moving prop
        fn_, q0 = subs[0]["pos_fn"], subs[0]["pos_fn"](t)
        R.off(lambda tt: dict(zip(("dx", "dy", "dz"), (p - q for p, q in zip(fn_(tt), q0)))))
    cam.info = dict(t=t, kind="shot", subjects=[x for x in subs if C._is_actor(x)], frame=v0, fg=None,
                    waive=waive + (["BLOCK"] if sh.get("pass_by") else []))
    return cam


def _run_past_cam(S, sh, t, t_end, lead, subs, waive):
    """A camera that stands still while the friend's size changes a lot: "toward" = it waits ahead on the path,
    low and a little to the side; the friend comes from far away and runs out past the lens about `hold`
    (0.2 s) before the cut. "away" = it stands behind the start and watches the friend get small.
    The aim follows the friend until it is close (toward), so it stays in frame. Options: "side_off" (studs
    to the side of the path, 1.4), "cam_z" (lens height), "hold", "fov", "roll" / "to_roll"."""
    C.prepare(S)
    toward = sh.get("cam") == "toward"
    hold = sh.get("hold", 0.2)

    def xy(tt):
        return lead.value("root.x", tt), lead.value("root.y", tt)
    (xa, ya), (xb, yb) = xy(t), xy(max(t + 0.1, t_end - hold))
    d = math.hypot(xb - xa, yb - ya) or 1.0
    fx, fy = (xb - xa) / d, (yb - ya) / d
    bb = lead.bounds(t)
    half = max(bb["max"][0] - bb["min"][0], bb["max"][1] - bb["min"][1]) / 2
    so = sh.get("side_off", half + 1.6)                 # beside the path: the runner passes next to the lens
    if abs(so) < half + 1.0:
        so = math.copysign(half + 1.0, so)
    hz = bb["head"][2]
    if toward:
        pos = (xb - fy * so, yb + fx * so, sh.get("cam_z", 2.4))
    else:
        pos = (xa - fx * 5.0 - fy * so, ya - fy * 5.0 + fx * so, sh.get("cam_z", 3.0))
    fov = sh.get("fov", 58.0)
    lin = anim.E.get("linear")
    keys = {n: [] for n in ("tx", "ty", "tz", "dist", "az", "el")}
    az_prev, frozen = None, None
    n = max(2, int(round((t_end - t) * 48)))
    for i in range(n + 1):
        tt = t + (t_end - t) * i / n
        x, y = xy(tt)
        tg = (x, y, hz * 0.7)
        near = math.hypot(x - pos[0], y - pos[1])
        if toward and (near < 9.0 or frozen):      # close: stop turning; the runner leaves past the lens and
            if frozen is None:                     # the lens keeps the ground and whoever comes behind
                frozen = tg
            tg = frozen
        dist, az, el = C._orbit_of(pos, tg)
        if az_prev is not None:
            while az - az_prev > 180:
                az -= 360
            while az - az_prev < -180:
                az += 360
        az_prev = az
        for nme, v in zip(("tx", "ty", "tz", "dist", "az", "el"), (tg[0], tg[1], tg[2], dist, az, el)):
            keys[nme].append((tt, v, lin))
    first = {nme: keys[nme][0][1] for nme in keys}
    cam = S.cut(t, fov=fov, roll=float(sh.get("roll", 0.0)), sx=0.0, sy=sh.get("sy", 0.08), **first)
    for nme in keys:
        cam.ch[nme].keys = keys[nme]
    if "to_roll" in sh:
        cam.ch["roll"].key(t, float(sh.get("roll", 0.0)), "smooth")
        cam.ch["roll"].key(t_end - hold, float(sh["to_roll"]), "smooth")
    cam.pass_by = bool(sh.get("pass_by"))
    cam.info = dict(t=t, kind="shot", subjects=[x for x in subs if C._is_actor(x)], frame=first, fg=None,
                    waive=waive + (["BLOCK"] if sh.get("pass_by") else []))
    return cam


def _blocked(S, t, others, samples=(0.05, 0.5)):
    """True when another character stands between the camera and the shot's target (start or 0.5 s in)."""
    for dt in samples:
        try:
            cam = S.camera_at(t + dt).sample(t + dt)
        except Exception:
            return False
        c, tg = cam["pos"], cam.get("target")
        if tg is None:
            continue
        d = [tg[k] - c[k] for k in range(3)]
        L2 = sum(v * v for v in d) or 1e-9
        for o in others:
            if not o.visible_at(t + dt):
                continue
            p = (o.value("root.x", t + dt), o.value("root.y", t + dt), 2.6 - getattr(o, "sink_start", 0.0))
            u = sum((p[k] - c[k]) * d[k] for k in range(3)) / L2
            if not 0.05 < u < 0.9:
                continue
            q = [c[k] + d[k] * u for k in range(3)]
            if sum((p[k] - q[k]) ** 2 for k in range(3)) ** 0.5 < 1.5:
                return True
    return False


def _auto_shots(S, i, group, falls, walkers, reactions, dur):
    """Coverage with a cut every <= 2.2 s. Hook beat (i == 0): punchy push + follow from frame 1."""
    cuts = [0.0]
    for t, a in falls:                       # a low kick shot 0.35 s before every impact
        cuts.append(max(0.0, t - 0.35))
    for t, a in reactions:
        cuts.append(max(0.0, t - 0.05))
    cuts = sorted(set(round(c, 2) for c in cuts if c < dur - 0.4))
    filled = []
    for k, c in enumerate(cuts):
        nxt = cuts[k + 1] if k + 1 < len(cuts) else dur
        filled.append(c)
        while nxt - filled[-1] > 2.2:
            filled.append(filled[-1] + min(2.0, (nxt - filled[-1]) / 2))
    out = []
    for c in filled:
        if not out or c - out[-1] > 0.45:
            out.append(c)
    for k, c in enumerate(out):
        fall = next(((t, a) for t, a in falls if c <= t < c + 1.0), None)
        walker = next((a for t, a in walkers if t <= c + 0.3), None)
        if fall:
            sh = C.shot(S, c, fall[1], size="wide", height="ground", az=50 if k % 2 else -50, move="hold",
                        pose_t=fall[0] + 0.3)
            C.kick(sh, fall[0])
            continue
        size, height, az = AUTO[(i * 3 + k) % len(AUTO)]
        subj = walker or (group if len(group) > 1 and size != "close" else (group[0] if group else None))
        if subj is None:
            continue
        hook = i == 0 and k == 0
        sh = C.shot(S, c, subj, size="medium" if hook else size, height=height, az=az,
                    move="push", amount=0.45 if hook else 0.25, follow=bool(walker))
        r = next((t for t, a in reactions if c <= t < c + 1.0), None)
        if r is not None:
            C.punch(sh, r, 0.13)


# ------------------------------------------------------------------ module interface for story_render / run.py

def load(clip):
    plan = Plan(clip)
    segs = plan.segments()

    def build(index=None):
        i = int(os.environ.get("SEG", "0")) if index is None else index
        return build_beat(plan, i)

    return FPS, segs, frames_of, build
