"""Keyframe timeline for R6 actors and the camera. Pure Python (runs outside Blender); `Scene.bake()` writes the
per-frame data the Blender renderer reads.

Units: time in SECONDS (render fps is chosen at bake time), distances in studs, angles in degrees.
World: Blender axes. x right, y forward (away from the default camera), z up. Yaw 0 = facing +y... the default
camera sits on the -y side? No: see Camera: az=0 puts the camera on the +y side, so an actor with yaw 0 faces
the camera. Actor forward vector for yaw is (-sin yaw, cos yaw).

Channels (all default 0):
    root.x root.y root.z root.yaw      position (z = height of the lowest body point above the floor while
                                        root.ground = 1, the default) and facing
    root.ground                        1 = keep the lowest point of the body at root.z (feet on the floor,
                                        a lying body on the floor); 0 = raw (root.z is the feet base)
    torso.pitch torso.roll torso.twist lean forward +, lean to own right +, turn left +
    head.nod head.turn head.tilt       look down +, look left +, tilt to own right +
    larm.* rarm.* lleg.* rleg.*        swing (forward +), raise (sideways outward +), twist
    larm.elbow rarm.elbow              elbow bend (deg, + = the forearm folds forward / up toward the chest)
    lleg.knee rleg.knee                knee bend (deg, + = the heel folds back toward the bottom)
    lleg.foot rleg.foot                ankle (deg, + = toes point down, - = toes up)
                                       (elbows, knees and ankles exist on kids3d friends only: bounce/core/joints.py;
                                        all 0 = the old rigid limbs, and such a bake is unchanged)
Keys are per channel. A key's ease shapes the transition that ARRIVES at it. Each limb group can lag behind
the body (overlapping action): `Actor.lag = {"head": 0.06, ...}` shifts sampling of that group's keys.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ease as E  # noqa: E402

GROUPS = ("root", "torso", "head", "larm", "rarm", "lleg", "rleg")
CHANNELS = {
    "root": ("x", "y", "z", "yaw", "ground", "pivot"),
    "torso": ("pitch", "roll", "twist"),
    "head": ("nod", "turn", "tilt", "lift"),
    "larm": ("swing", "raise", "twist", "elbow"),
    "rarm": ("swing", "raise", "twist", "elbow"),
    "lleg": ("swing", "raise", "twist", "knee", "foot"),
    "rleg": ("swing", "raise", "twist", "knee", "foot"),
}
BEND_CH = (("Left Arm", "larm.elbow"), ("Right Arm", "rarm.elbow"), ("Left Leg", "lleg.knee"),
           ("Right Leg", "rleg.knee"), ("Left Foot", "lleg.foot"), ("Right Foot", "rleg.foot"),
           ("Head", "head.lift"))     # head.lift: studs (x the friend's size) the head rides up on the neck
DEFAULT = {"root.ground": 1.0}
F30 = 1 / 30.0
CAM_FLOOR = 0.3   # lowest camera height (studs)
# (period s, damping ratio) per group; measured: body period 5-6 fr, zeta ~0.5 (16-20 % overshoot, 1 visible
# oscillation, still in 3-6 fr); heads overshoot most and arrive last; arms period ~10 fr for gestures.
# Measured spring classes (analysis/curves.md, fitted to 12 tracked moves): (period s, zeta, kick).
# Use by name: a.spring["rarm"] = "pop". light = 11 % overshoot, settles 0.12 s; pop = 48 % overshoot, -6 %
# rebound, 0.37 s; heavy = over-damped, ~50 % overshoot that sinks back slowly with no rebound, 0.63 s.
SPRING_CLASS = {
    "light": (1 / 6.5, 0.70, 1.0),
    "pop": (1 / 3.2, 0.55, 1.8),
    "heavy": (1 / 2.17, 1.28, 4.55),
    "std": (5 * (1 / 30.0), 0.45, 0.0),
}
SPRING_DEFAULT = {
    "root": None, "root.z": (5 * F30, 0.5), "root.yaw": (5 * F30, 0.55),
    "torso": (5 * F30, 0.5), "head": (5 * F30, 0.4),
    "larm": (5 * F30, 0.45), "rarm": (5 * F30, 0.45),
    "lleg": (5 * F30, 0.55), "rleg": (5 * F30, 0.55),
}
ALL = ["%s.%s" % (g, c) for g in GROUPS for c in CHANNELS[g]]


class Channel:
    def __init__(self, default=0.0):
        self.keys = []          # (t, value, ease_fn)
        self.default = default

    def key(self, t, v, ease="smooth"):
        f = E.get(ease)
        ks = [k for k in self.keys if abs(k[0] - t) > 1e-6]
        ks.append((t, float(v), f))
        ks.sort(key=lambda k: k[0])
        self.keys = ks

    def sample(self, t):
        ks = self.keys
        if not ks:
            return self.default
        if t <= ks[0][0]:
            return ks[0][1]
        if t >= ks[-1][0]:
            return ks[-1][1]
        lo, hi = 0, len(ks) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ks[mid][0] <= t:
                lo = mid
            else:
                hi = mid
        t0, v0, _ = ks[lo]
        t1, v1, f = ks[hi]
        u = (t - t0) / (t1 - t0)
        return v0 + (v1 - v0) * f(u)


def _expand(pose):
    """Pose shorthand: {"arms.swing": 30} -> both arms; {"legs.raise": 5}; mirrored {"arms.raise": (10, -5)}
    gives (left, right)."""
    out = {}
    for k, v in pose.items():
        g, c = k.split(".")
        pair = {"arms": ("larm", "rarm"), "legs": ("lleg", "rleg")}.get(g)
        if pair:
            lv, rv = (v if isinstance(v, (tuple, list)) else (v, v))
            out["%s.%s" % (pair[0], c)] = lv
            out["%s.%s" % (pair[1], c)] = rv
        else:
            out[k] = v
    return out


PIVOT_UP = (2.0 - 0.8) / (2.2 - 0.8)     # the root.pivot "hips" point of the shared kids frame, from hip to shoulder


class Sized(str):
    """An avatar name that carries a body size (plan "heights": core/heights.py). body_shape() returns the part
    boxes of a Sized avatar scaled about the feet, so every move that asks for the body's shape gets the real one."""
    size = 1.0


def sized(avatar, size):
    if abs(float(size) - 1.0) < 1e-9:
        return str(avatar)
    s = Sized(avatar)
    s.size = float(size)
    return s


class Actor:
    def __init__(self, name, avatar=None, x=0.0, y=0.0, yaw=0.0, lag=None):
        self.name = name
        self.avatar = avatar or name
        self.size = getattr(self.avatar, "size", 1.0)   # body size x (1.0 unless the plan has "heights": true)
        self.ch = {c: Channel(DEFAULT.get(c, 0.0)) for c in ALL}
        self.ch["root.x"].default = x
        self.ch["root.y"].default = y
        self.ch["root.yaw"].default = yaw
        # overlapping action defaults (seconds): measured lags go in here (see analysis/STYLE.md)
        self.lag = dict(root=0.0, torso=0.0, head=F30, larm=F30, rarm=F30, lleg=0.0, rleg=0.0)
        if lag:
            self.lag.update(lag)
        # SPRING FOLLOW (the core of the style, see analysis/STYLE.md): each channel's keyed target is chased by a
        # damped spring (period seconds, damping ratio). Fast keys + spring = anticipation-free overshoot,
        # one visible settle wobble and natural overlap (heads/arms lag because their springs are softer).
        # None = no spring (follows keys exactly). Keys: group name or full channel name (channel wins).
        self.spring = dict(SPRING_DEFAULT)
        self._sim = {}
        self.spring_keys = {}    # channel or group -> [(t, spec)]: spring spec switches at t (spring_at)
        self.pitch_legs = 0.0    # 1 = legs counter-swing torso.pitch after the springs so planted feet stay down
        self.pivot_z = -1.0      # root.pivot point below the torso centre: -1 = hips, -3 = feet
        try:                     # an own body type (kids3d, core/joints.py): the same place between its own hips
            _b = body_nums(self.avatar)                              # and shoulders (the shared frame: 2.0 of 0.8..2.2)
            if _b and _b["own"]:
                self.pivot_z = (_b["hip_z"] + PIVOT_UP * (_b["sh_z"] - _b["hip_z"])) / self.size - 3.0
        except Exception:
            pass
        self._nospring = {}     # channel -> [(t0, t1)]: spring off (follows keys exactly) inside the window
        self.layers = []        # callables (actor, t) -> {channel: additive offset}
        self.post = []          # callables (actor, t, pose): run after every layer and may rewrite the pose
                                # (planted feet: the legs are solved from the finished torso, moves/flow.py)
        self.face_keys = []     # (t, face name) for expression swaps
        self.events = []        # recorded key moments (see event())
        self.visible = [(0.0, True)]

    # -------------------------------------------------- authoring
    def value(self, c, t):
        return self.ch[c].sample(t)

    def key(self, t, pose, ease="smooth"):
        """Hard keys at time t."""
        for c, v in _expand(pose).items():
            self.ch[c].key(t, v, ease)
        return self

    def move(self, t, dur, pose, ease="smooth", hold=True):
        """Transition into `pose` starting at t, arriving at t+dur. Adds a hold key at t (current value) so the
        move starts from wherever the channel is at that moment."""
        pose = _expand(pose)
        if hold:
            for c in pose:
                self.ch[c].key(t, self.ch[c].sample(t), "smooth")
        for c, v in pose.items():
            self.ch[c].key(t + dur, v, ease)
        return t + dur

    def hold(self, t, channels=None):
        for c in (channels or ALL):
            self.ch[c].key(t, self.ch[c].sample(t), "smooth")

    def _pivot_point(self, T, pv):
        """Horizontal shift (root space, size 1) that keeps the root.pivot point still under the torso pose T:
        pv 1 = the pivot_z point (hips), 3 = the feet, between them a straight blend."""
        if self.pivot_z == -1.0 or pv <= 1.0:
            hx, hy, _ = _mv(T, (0, 0, self.pivot_z))
            return -hx * pv, -hy * pv
        hx, hy, _ = _mv(T, (0, 0, self.pivot_z + (pv - 1.0) / 2.0 * (-3.0 - self.pivot_z)))
        return -hx, -hy

    def _pivot_offset(self, t, pv):
        p = {c: self.ch[c].sample(t) for c in ALL}
        T = _euler(joint_eulers(p)["Torso"])
        dx, dy = self._pivot_point(T, pv)
        yw = math.radians(p["root.yaw"])
        return dx * math.cos(yw) - dy * math.sin(yw), dx * math.sin(yw) + dy * math.cos(yw)

    def set_pivot(self, t, value):
        """Switch root.pivot to `value` at t without the body jumping: the root x/y keys from t on are shifted
        by the change in pivot offset at that moment (computed from the keyed torso pose at t). Use 1 for hips,
        3 for feet (with the default pivot_z = -1), 0 for the torso centre."""
        old = self.ch["root.pivot"].sample(t)
        ox, oy = self._pivot_offset(t, old)
        nx, ny = self._pivot_offset(t, value)
        dx, dy = ox - nx, oy - ny
        for c, d in (("root.x", dx), ("root.y", dy)):
            ch = self.ch[c]
            if not ch.keys:
                ch.key(0.0, ch.default, "smooth")
            ch.key(t - 1e-4, ch.sample(t - 1e-4), "smooth")
            ch.keys = [(kt, v + d if kt >= t - 1e-5 else v, f) for kt, v, f in ch.keys]
            if not any(abs(kt - t) < 1e-5 for kt, _, _ in ch.keys):
                ch.key(t, ch.sample(t - 1e-4) + d, "linear")
        self.ch["root.pivot"].key(t - 1e-4, old, "linear")
        self.ch["root.pivot"].key(t, value, "linear")

    def spring_at(self, t, channels, spec):
        """From time t on, use spring `spec` (class name, tuple, or None) for these channels/groups. E.g. a
        thrown point: a.spring_at(t, "rarm", (10*F, 0.4)); back to normal: a.spring_at(t2, "rarm", "std")."""
        if isinstance(channels, str):
            channels = [channels]
        for c in channels:
            self.spring_keys.setdefault(c, []).append((t, spec))
            self.spring_keys[c].sort(key=lambda k: k[0])

    def _spec_at(self, c, t):
        for key in (c, c.split(".")[0]):
            ks = self.spring_keys.get(key)
            if ks:
                cur = None
                found = False
                for tt, sp in ks:
                    if tt <= t:
                        cur, found = sp, True
                if found:
                    return cur
        return self.spring_of(c)

    def nospring(self, channels, t0, t1):
        """Switch the spring off for these channels (names or groups) between t0 and t1: the channel follows
        its keys exactly there (hard stops, hand-built paths) and the spring resumes from that state after."""
        if isinstance(channels, str):
            channels = [channels]
        pairs = {"arms": ("larm", "rarm"), "legs": ("lleg", "rleg")}
        flat = []
        for c in channels:
            g, _, n = c.partition(".")
            for gg in pairs.get(g, (g,)):
                flat.append(gg + "." + n if n else gg)
        for c in flat:
            for cc in ([c] if "." in c else ["%s.%s" % (c, n) for n in CHANNELS[c]]):
                self._nospring.setdefault(cc, []).append((t0, t1))

    def face(self, t, name):
        self.face_keys.append((t, name))
        self.face_keys.sort()

    def shape(self, t, name, value, dur=0.0):
        """A shape of the model over time (shape key `name` of the body, e.g. Bomi's "blow": the trunk tip lifts and
        straightens, 0 = curled at rest .. 1 = straight): from time t the value eases to `value` over `dur` seconds.
        A model without that shape ignores it."""
        if not hasattr(self, "shape_keys"):
            self.shape_keys = {}
        self.shape_keys.setdefault(name, []).append((t, float(value), max(0.0, dur)))
        self.shape_keys[name].sort()

    def show(self, t, on=True):
        self.visible = [v for v in self.visible if abs(v[0] - t) > 1e-9] + [(t, on)]
        self.visible.sort()

    def layer(self, fn):
        self.layers.append(fn)
        return fn

    # -------------------------------------------------- evaluation
    def spring_of(self, c):
        if c in self.spring:
            return self.spring[c]
        return self.spring.get(c.split(".")[0])

    def prepare(self, duration, rate=480):
        """Simulate every sprung channel over the scene (semi-implicit Euler at `rate` Hz)."""
        self._sim = {}
        n = int(duration * rate) + 2
        dt = 1.0 / rate
        def resolve(sp):
            if isinstance(sp, str):
                sp = SPRING_CLASS[sp]
            if not sp:
                return None
            return (2 * math.pi / sp[0], sp[1], sp[2] if len(sp) > 2 else 0.0)

        for c in ALL:
            varying = c in self.spring_keys or c.split(".")[0] in self.spring_keys
            sp = self.spring_of(c)
            if (not sp and not varying) or not self.ch[c].keys:
                continue
            cur = resolve(sp)
            w, zeta, kick = cur if cur else (1.0, 1.0, 0.0)
            lag = self.lag.get(c.split(".")[0], 0.0)
            x = self.ch[c].sample(-lag)
            prev = x
            v = 0.0
            arr = [x]
            wins = self._nospring.get(c, ())
            for i in range(1, n):
                tgt = self.ch[c].sample(i * dt - lag)
                if varying:
                    cur = resolve(self._spec_at(c, i * dt))
                    if cur is None:          # spring off: follow keys exactly
                        v = (tgt - x) / dt
                        x = prev = tgt
                        arr.append(x)
                        continue
                    w, zeta, kick = cur
                if wins:
                    win = next(((a0, a1) for a0, a1 in wins if a0 <= i * dt <= a1), None)
                    if win:
                        # follow the keys exactly; blend in over 1.5 fr on entry, carry the key velocity on exit
                        k = min(1.0, (i * dt - win[0]) / (1.5 / 30.0) + dt * 30)
                        nx = x + (tgt - x) * k
                        v = (nx - x) / dt
                        x = prev = nx
                        arr.append(x)
                        continue
                # kick (analysis/curves.md): extra launch velocity = kick * wn * (target change), so a fast
                # key is "thrown" into the pose (pop moves overshoot 35-50 %)
                if kick:
                    v += kick * w * (tgt - prev)
                prev = tgt
                acc = w * w * (tgt - x) - 2 * zeta * w * v
                v += acc * dt
                x += v * dt
                arr.append(x)
            self._sim[c] = (rate, arr)

    def _raw(self, c, t):
        s = self._sim.get(c)
        if s:
            rate, arr = s
            f = t * rate
            i = int(math.floor(f))
            if i < 0:
                return arr[0]
            if i >= len(arr) - 1:
                return arr[-1]
            k = f - i
            return arr[i] * (1 - k) + arr[i + 1] * k
        return self.ch[c].sample(t - self.lag.get(c.split(".")[0], 0.0))

    def sample(self, t):
        out = {}
        for c in ALL:
            out[c] = self._raw(c, t)
        if self.pitch_legs:
            k = self.pitch_legs * out["torso.pitch"]
            out["lleg.swing"] += k
            out["rleg.swing"] += k
        for fn in self.layers:
            for c, v in (fn(self, t) or {}).items():
                for cc, vv in _expand({c: v}).items():
                    out[cc] = out.get(cc, 0.0) + vv
        for fn in self.post:
            fn(self, t, out)
        clear_arms(self, t, out)
        return out

    def world(self, t):
        """Final posed state at t (springs + layers + pivot + ground contact): loc, yaw (rad), joint eulers."""
        p = self.sample(t)
        eul = joint_eulers(p)
        x, y = p["root.x"], p["root.y"]
        pv = p.get("root.pivot", 0.0)
        if pv:
            # rotate the torso about a point below its centre (hips/feet) instead of its centre: shift the root
            # so that point stays where it was (horizontal only; height is handled by ground contact)
            T = _euler(eul["Torso"])
            dx, dy = self._pivot_point(T, pv)
            if self.size != 1.0:
                dx, dy = dx * self.size, dy * self.size
            yw = math.radians(p["root.yaw"])
            x += dx * math.cos(yw) - dy * math.sin(yw)
            y += dx * math.sin(yw) + dy * math.cos(yw)
        z = p["root.z"]
        g = max(0.0, min(1.0, p["root.ground"]))
        bend = bends(p)
        if g > 0:
            z = z - g * lowest_point(eul, self.avatar, bend)
        return dict(loc=(x, y, z), yaw=math.radians(p["root.yaw"]), eul=eul, pose=p, bend=bend)

    def bounds(self, t, hair=0.6):
        """World-space box of the posed body at t: dict(min=(x,y,z), max=(x,y,z), head=(x,y,z) head centre,
        top=z of the head top incl. a hair/hat allowance). For camera framing of sitting/lying/jumping bodies."""
        w = self.world(t)
        pts, head = body_points(w["eul"])
        if self.size != 1.0:                           # plan "heights": the boxes grow with the friend
            k = self.size
            pts, head, hair = [tuple(v * k for v in q) for q in pts], tuple(v * k for v in head), hair * k
        yw = w["yaw"]
        c, s_ = math.cos(yw), math.sin(yw)
        lx, ly, lz = w["loc"]
        wp = [(lx + px * c - py * s_, ly + px * s_ + py * c, lz + pz) for px, py, pz in pts]
        hx, hy, hz = head
        hw = (lx + hx * c - hy * s_, ly + hx * s_ + hy * c, lz + hz)
        mn = tuple(min(q[i] for q in wp) for i in range(3))
        mx = tuple(max(q[i] for q in wp) for i in range(3))
        return dict(min=mn, max=mx, head=hw, top=max(mx[2], hw[2] + 0.6 * self.size + hair))

    def event(self, t, name, **data):
        """Record a key moment of a move (e.g. "land", "impact", "contact", "sit", "stop") so cameras and
        effects can hook onto it: Scene.events("land")."""
        data.update(t=t, name=name, actor=self.name)
        self.events.append(data)

    def face_at(self, t):
        cur = None
        for tt, n in self.face_keys:
            if tt <= t:
                cur = n
        return cur

    def visible_at(self, t):
        cur = True
        for tt, v in self.visible:
            if tt <= t:
                cur = v
        return cur

    def forward(self, t=None, yaw=None):
        y = math.radians(self.value("root.yaw", t) if yaw is None else yaw)
        return -math.sin(y), math.cos(y)


# ------------------------------------------------------------------ rig geometry (R6, studs, actor space)

def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def _mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def _euler(e, order="XYZ"):
    """Blender euler -> matrix. "XYZ" (default) = Rz * Ry * Rx; "XZY" = Ry * Rz * Rx (Blender's own convention:
    the mode names the axes in the order they are applied)."""
    if order == "XZY":
        return _mm(_ry(e[1]), _mm(_rz(e[2]), _rx(e[0])))
    return _mm(_rz(e[2]), _mm(_ry(e[1]), _rx(e[0])))


# Joint rotation order per part (also written to bake.json and used by the renderer as rotation_mode).
# Limbs use Roblox's own Motor6D convention: Transform = CFrame.Angles(raise, twist, swing) in the shoulder/hip
# joint frame (joint X = body forward, Y = up, Z = outward), i.e. swing about the lateral axis first, then twist
# about the vertical, then raise about the body's forward axis through the pivot = Blender "XZY" (Ry * Rz * Rx).
# So raise always hinges the limb sideways at the pivot (shoulder: torso edge, 0.5 below the top), and twist on a
# hanging or raised limb turns it about its own long axis instead of sweeping it around the torso's vertical.
# With raise = 0 or twist = 0 this is identical to the old XYZ order (Rz*Ry*Rx), so poses keyed with only
# swing+raise or only swing+twist (twist = azimuth of a forward arm) are unchanged.
JOINT_ORDER = {"Torso": "XYZ", "Head": "XYZ", "Left Arm": "XZY", "Right Arm": "XZY",
               "Left Leg": "XZY", "Right Leg": "XZY"}


def joint_matrix(name, e):
    """Rotation matrix of joint `name` (in its parent = torso frame) from its joint_eulers() triple."""
    return _euler(e, JOINT_ORDER.get(name, "XYZ"))


# public, stable aliases (move modules may build on these)
euler_matrix, mat_mul, mat_vec = None, None, None


def joint_eulers(p):
    """Semantic channels -> Blender joint eulers (radians; components x = swing, y = raise, z = twist for limbs)
    for the importer's joint empties. Rotation order per part: JOINT_ORDER (use joint_matrix(name, e))."""
    r = math.radians
    return {
        "Torso": (r(-p["torso.pitch"]), r(p["torso.roll"]), r(p["torso.twist"])),
        "Head": (r(-p["head.nod"]), r(p["head.tilt"]), r(p["head.turn"])),
        "Left Arm": (r(p["larm.swing"]), r(p["larm.raise"]), r(-p["larm.twist"])),
        "Right Arm": (r(p["rarm.swing"]), r(-p["rarm.raise"]), r(p["rarm.twist"])),
        "Left Leg": (r(p["lleg.swing"]), r(p["lleg.raise"]), r(-p["lleg.twist"])),
        "Right Leg": (r(p["rleg.swing"]), r(-p["rleg.raise"]), r(p["rleg.twist"])),
    }


# part: (pivot in torso space (x, y, z) Blender axes, half-size box (hx, hy, hz), box centre relative to pivot)
PARTS = {
    "Head": ((0, 0, 1.0), (0.6, 0.6, 0.6), (0, 0, 0.5)),
    "Left Arm": ((-1.0, 0, 0.5), (0.5, 0.5, 1.0), (-0.5, 0, -0.5)),
    "Right Arm": ((1.0, 0, 0.5), (0.5, 0.5, 1.0), (0.5, 0, -0.5)),
    "Left Leg": ((-0.5, 0, -1.0), (0.5, 0.5, 1.0), (0, 0, -1.0)),
    "Right Leg": ((0.5, 0, -1.0), (0.5, 0.5, 1.0), (0, 0, -1.0)),
}
TORSO_H = 3.0  # torso centre above the feet
euler_matrix, mat_mul, mat_vec = _euler, _mm, _mv


def body_points(eul):
    """Corner points of every posed part in root space (root at the feet, torso centre at z=3), and the head
    centre. Used by bounds() for framing."""
    T = _euler(eul["Torso"])
    pts = []
    for sx in (-1, 1):
        for sy in (-0.5, 0.5):
            for sz in (-1, 1):
                v = _mv(T, (sx, sy, sz))
                pts.append((v[0], v[1], v[2] + TORSO_H))
    head = None
    for name, (piv, half, cen) in PARTS.items():
        M = _mm(T, joint_matrix(name, eul[name]))
        pw = _mv(T, piv)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    v = _mv(M, (cen[0] + sx * half[0], cen[1] + sy * half[1], cen[2] + sz * half[2]))
                    pts.append((v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + TORSO_H))
        if name == "Head":
            v = _mv(M, cen)
            head = (v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + TORSO_H)
    return pts, head


_BODY = {}


def body_shape(avatar):
    """Part table for ground contact: the Roblox block body (PARTS) for most avatars; for sculpted kids avatars
    (style kids3d: short legs, hips at ~0.8 not 2) their real pivots and part boxes from avatar.json, so a floor
    sit does not bury them (nubi_ball 2026-12-20). Returns (torso corners rel. torso centre, parts) or None."""
    size = getattr(avatar, "size", 1.0)
    if size != 1.0:                                    # a Sized avatar: the same shape, scaled about the feet
        key = (str(avatar), size)
        if key not in _BODY:
            base = body_shape(str(avatar))
            if base:
                corners, parts, th = base
                base = ([tuple(v * size for v in c) for c in corners],
                        {n: tuple([v * size for v in q] for q in pt) for n, pt in parts.items()}, th * size)
            _BODY[key] = base
        return _BODY[key]
    if avatar in _BODY:
        return _BODY[avatar]
    shape = None
    try:
        import json as _json
        import os as _os
        import joints as _joints
        fn = _joints.avatar_file(avatar)
        d = _json.load(open(fn)) if _os.path.exists(fn) else {}
        if d.get("style") == "kids3d" and d.get("boxes") and d.get("pivots"):
            tc = d["pivots"]["Torso"]
            lo, hi = d["boxes"]["Torso"]
            corners = [(x - tc[0], y - tc[1], z - tc[2]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                       for z in (lo[2], hi[2])]
            parts = {}
            for name in PARTS:
                if name not in d["boxes"] or name not in d["pivots"]:
                    continue
                pv = d["pivots"][name]
                blo, bhi = d["boxes"][name]
                cen = [(blo[k] + bhi[k]) / 2 - pv[k] for k in range(3)]
                half = [(bhi[k] - blo[k]) / 2 for k in range(3)]
                parts[name] = ((pv[0] - tc[0], pv[1] - tc[1], pv[2] - tc[2]), half, cen)
            shape = (corners, parts, tc[2])
    except Exception:
        shape = None
    _BODY[avatar] = shape
    return shape


def bends(p):
    """Elbow / knee / ankle angles (deg) of a sampled pose by part name, or None when every one is 0."""
    out = {part: p.get(c, 0.0) for part, c in BEND_CH}
    return out if any(abs(v) > 0.01 for v in out.values()) else None


_LIMBS = {}


# ---- raised arms stay clear of the friend's own face, ears, gills, horns (CEO rule, 2026-12-23) ----
# One clamp on the final pose of every kids3d friend. Per-friend numbers: avatar.json "arm_clear":
# {"up": highest shoulder swing in degrees, "out": how far the raised arm opens to the side (twist, degrees),
#  "elbow": elbow bend of the raised arm}. Below up - ARM_KNEE nothing changes (the approved run swings to 45).
ARM_CLEAR = dict(up=100.0, out=74.0, elbow=32.0)
ARM_KNEE = 12.0
_ARM_CLEAR = {}


ARM_AUTO = False        # plan "arm_table": true -> friends on the shared frame get their own limit too (below)
ARM_AUTO_MIN, ARM_AUTO_IN = 60.0, 0.10


def _arm_up_auto(key, lim):
    """The highest shoulder swing (deg, ARM_AUTO_MIN..lim up) at which the hand middle of the opened, bent arm
    stays out of the friend's own head box (ears, gills, horns are in that box; the hand may dip ARM_AUTO_IN into
    its rounded corner). From the body numbers alone: every new or changed model gets its limit by itself."""
    shape, geo, nums = body_shape(key), limb_geo(key), body_nums(key)
    if not (shape and geo and nums):
        return lim["up"]
    _c, parts, th = shape
    seg, hr = geo["Left Arm"], nums.get("hand_r", 0.26)
    piv, half, cen = parts["Head"]
    pa = parts["Left Arm"][0]
    q0 = limb_point(seg, (seg["tip"][0], seg["tip"][1], seg["tip"][2] + hr), lim["elbow"])
    up = lim["up"]
    while up > ARM_AUTO_MIN:
        M = joint_matrix("Left Arm", (math.radians(up), 0.0, math.radians(lim["out"])))
        v = _mv(M, q0)
        d = [abs(v[i] + pa[i] - piv[i] - cen[i]) - half[i] for i in range(3)]
        if math.sqrt(sum(max(x, 0.0) ** 2 for x in d)) + min(max(d), 0.0) - hr >= -ARM_AUTO_IN:
            break
        up -= 1.0
    return up


def arm_clear(avatar):
    """The arm limit of a kids3d friend (ARM_CLEAR + the friend's own avatar.json "arm_clear"); None for others.
    Without an "up" of its own in avatar.json an own body type gets it from its numbers (_arm_up_auto), a friend on
    the shared frame only in a film that asks for it (plan "arm_table": true; approved films bake as they did)."""
    key = (str(avatar), ARM_AUTO)
    if key not in _ARM_CLEAR:
        lim = None
        try:
            import joints as _joints
            fn = _joints.avatar_file(key[0])
            d = json.load(open(fn)) if os.path.exists(fn) else {}
            if d.get("style") == "kids3d":
                lim = dict(ARM_CLEAR, **(d.get("arm_clear") or {}))
                if "up" not in (d.get("arm_clear") or {}) and (ARM_AUTO or (body_nums(key[0]) or {}).get("own")):
                    up0 = lim["up"]
                    lim["up"] = _arm_up_auto(key[0], lim)
                    if "elbow" not in (d.get("arm_clear") or {}):      # a lower limit = a short arm beside a wide
                        lim["elbow"] = max(8.0, lim["elbow"] - 0.8 * (up0 - lim["up"]))   # head: a straighter
                        # elbow keeps the waving hand off the cheek (the bend pulls the hand toward the head)
        except Exception:
            lim = None
        _ARM_CLEAR[key] = lim
    return _ARM_CLEAR[key]


def arm_free(a, t0, t1=1e9, side=None):
    """No arm clamp from t0 to t1 (side "larm" / "rarm" / None = both): the hand is MEANT to be at the head or
    above it (hand on the face, eating, holding swing ropes or an umbrella, a high five)."""
    if not hasattr(a, "arm_free_keys"):
        a.arm_free_keys = []
    a.arm_free_keys.append((t0, t1, side))


def arm_free_end(a, t):
    """Close the open arm_free windows at t (the next pose takes the hand away from the head)."""
    ks = getattr(a, "arm_free_keys", None)
    if ks:
        a.arm_free_keys = [(t0, (t if t0 < t < t1 and t1 > 1e8 else t1), sd) for t0, t1, sd in ks]


def clear_arms(a, t, p):
    """Clamp raised arms in the pose p (in place): the shoulder swing eases into the friend's limit and what is
    cut off turns into opening the arm to the side with a bent elbow (a "W": hands beside the head, not on it)."""
    lim = arm_clear(a.avatar)
    if not lim or os.environ.get("KIDS_ARM_CLEAR") == "0":
        return
    lo = lim["up"] - ARM_KNEE
    for side in ("larm", "rarm"):
        sw = p[side + ".swing"]
        if sw <= lo:
            continue
        f = 1.0
        for t0, t1, sd in getattr(a, "arm_free_keys", ()):
            if sd in (None, side) and t0 - 0.2 < t < t1 + 0.2:
                f = min(f, max(0.0, max(t0 - t, t - t1) / 0.2))
        if f <= 0.0:
            continue
        e = sw - lo
        w = min(1.0, e / 45.0)
        w = w * w * (3 - 2 * w) * f
        cut = lo + ARM_KNEE * (1.0 - math.exp(-e / ARM_KNEE))
        p[side + ".swing"] = sw + (cut - sw) * f
        p[side + ".twist"] = p[side + ".twist"] * (1 - w) - lim["out"] * w
        rock = max(-10.0, min(18.0, -1.2 * p[side + ".raise"] - 20.0))   # a wave rocks the raise: the forearm
        p[side + ".raise"] = p[side + ".raise"] * (1 - w)                  # keeps that rocking (elbow)
        p[side + ".elbow"] = max(p.get(side + ".elbow", 0.0), (lim["elbow"] + rock) * w)


_NUMS = {}


def body_nums(avatar):
    """The body numbers of a kids3d friend (core/joints.py body(): hip, shoulder, ankle, knee, leg, arm, hand,
    foot, `own` = an own body frame), lengths scaled for a Sized avatar; None for other avatars."""
    key = (str(avatar), getattr(avatar, "size", 1.0))
    if key not in _NUMS:
        b = None
        try:
            import joints as _joints
            d = _joints.avatar_data(avatar)
            if d.get("style") == "kids3d":
                b = _joints.body(d)
                if b and key[1] != 1.0:
                    b = {k: (v * key[1] if isinstance(v, float) and k != "k_leg" else v) for k, v in b.items()}
        except Exception:
            b = None
        _NUMS[key] = b
    return _NUMS[key]


def limb_geo(avatar):
    """Elbow / knee / ankle points and segment boxes of a kids3d avatar (core/joints.py), scaled for a Sized
    avatar; None for other avatars (their limbs stay rigid)."""
    key = (str(avatar), getattr(avatar, "size", 1.0))
    if key not in _LIMBS:
        geo = None
        try:
            import joints as _joints
            fn = _joints.avatar_file(avatar)
            d = json.load(open(fn)) if os.path.exists(fn) else {}
            if d.get("style") == "kids3d":
                geo = _joints.geometry(d, key[1])
        except Exception:
            geo = None
        _LIMBS[key] = geo
    return _LIMBS[key]


def limb_point(seg, q, bend, foot=0.0):
    """A limb-local point q (relative to the limb pivot, rest pose) after the limb's own bends: `bend` deg at the
    elbow / knee, `foot` deg at the ankle. seg = limb_geo()[part]. Points above the joint do not move."""
    kind = seg["kind"]
    mid = seg["mid"]
    a = math.radians(bend if kind == "arm" else -bend)
    if seg.get("end") is not None and foot and q[2] <= seg["end"][2] + 1e-9:      # the foot turns about the ankle
        e = seg["end"]
        f = math.radians(-foot)
        cy, cz = q[1] - e[1], q[2] - e[2]
        q = (q[0], e[1] + cy * math.cos(f) - cz * math.sin(f), e[2] + cy * math.sin(f) + cz * math.cos(f))
    if not a:
        return q
    cy, cz = q[1] - mid[1], q[2] - mid[2]
    return (q[0], mid[1] + cy * math.cos(a) - cz * math.sin(a), mid[2] + cy * math.sin(a) + cz * math.cos(a))


def foot_points(eul, avatar, bend=None):
    """Where the feet of a kids3d friend really are in this pose, in root space (x right, y forward, z up; the
    floor is at z = floor): {"Left Leg": dict(ankle=, heel=, toe=, sole=), "Right Leg": ..., "floor": z}.
    heel / toe = the heel edge and the ball of the foot on the sole. None for other avatars."""
    geo = limb_geo(avatar)
    shape = body_shape(avatar)
    if not geo or not shape:
        return None
    _c, parts, th = shape
    T = _euler(eul["Torso"])
    out = {}
    for name in ("Left Leg", "Right Leg"):
        seg = geo.get(name)
        if seg is None or name not in parts:
            return None
        M = _mm(T, joint_matrix(name, eul[name]))
        pw = _mv(T, parts[name][0])
        b = (bend or {}).get(name, 0.0)
        ft = (bend or {}).get(name.replace("Leg", "Foot"), 0.0)
        d = {}
        for k, q in (("ankle", seg["end"]), ("heel", seg["heel"]), ("toe", seg["toe"]), ("sole", seg["tip"])):
            q = limb_point(seg, q, b, 0.0 if k == "ankle" else ft)
            v = _mv(M, q)
            d[k] = (v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th)
        out[name] = d
    out["floor"] = geo["Left Leg"]["tip"][2] + geo["Left Leg"]["piv"][2]
    return out


def stand_feet(w, a, floor=0.0):
    """[[x, y, sole height above the floor, planted]] of both feet in the world for a jointed friend in any pose
    (w = a.world(t)): the contact shadows of friends who stand, hop, jump or land. Moves with their own planted
    feet (moves/flow.py) bake theirs instead. None for other avatars and for a friend sunk into the floor."""
    fp = foot_points(w["eul"], a.avatar, w.get("bend"))
    if not fp:
        return None
    x, y, z = w["loc"]
    k = a.size
    cy, sy = math.cos(w["yaw"]), math.sin(w["yaw"])
    out = []
    for name in ("Left Leg", "Right Leg"):
        d = fp[name]
        lo = min(d["heel"], d["toe"], d["sole"], key=lambda v: v[2])
        h = z + (lo[2] - fp["floor"]) * k - floor
        if h < -0.3 * k:
            return None
        mx, my = 0.5 * (d["heel"][0] + d["toe"][0]) * k, 0.5 * (d["heel"][1] + d["toe"][1]) * k
        h = max(0.0, h)
        out.append([round(x + mx * cy - my * sy, 4), round(y + mx * sy + my * cy, 4), round(h, 4),
                    1.0 if h < 0.03 * k else 0.0])
    return out


def lowest_point(eul, avatar=None, bend=None):
    """Lowest z of the posed body in root space (root at the feet, torso centre at z=3) for ground contact.
    bend: bends() of the pose; with it the forearms, lower legs and feet of a kids3d friend count where they
    really are."""
    T = _euler(eul["Torso"])
    low = 1e9
    shape = body_shape(avatar) if avatar else None
    geo = limb_geo(avatar) if (bend and shape) else None
    if geo:
        corners, parts, th = shape
        for v in corners:
            low = min(low, _mv(T, v)[2] + th)
        for name, (piv, half, cen) in parts.items():
            M = _mm(T, joint_matrix(name, eul[name]))
            pw = _mv(T, piv)
            seg = geo.get(name)
            if seg is None:
                boxes = [(None, [(cen[i] - half[i], cen[i] + half[i]) for i in range(3)])]
            else:
                boxes = seg["boxes"]
            b = bend.get(name, 0.0)
            ft = bend.get(name.replace("Leg", "Foot"), 0.0) if name.endswith("Leg") else 0.0
            for which, (bx, by, bz) in boxes:
                for x in bx:
                    for y in by:
                        for z in bz:
                            q = (x, y, z)
                            if which == "lo":
                                q = limb_point(seg, q, b)
                            elif which == "end":
                                q = limb_point(seg, q, b, ft)
                            low = min(low, _mv(M, q)[2] + pw[2] + th)
        return low
    if shape:
        corners, parts, th = shape
        for v in corners:
            low = min(low, _mv(T, v)[2] + th)
        for name, (piv, half, cen) in parts.items():
            M = _mm(T, joint_matrix(name, eul[name]))
            pw = _mv(T, piv)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        v = (cen[0] + sx * half[0], cen[1] + sy * half[1], cen[2] + sz * half[2])
                        low = min(low, _mv(M, v)[2] + pw[2] + th)
        return low
    # torso box 2 x 1 x 2
    for sx in (-1, 1):
        for sy in (-0.5, 0.5):
            for sz in (-1, 1):
                z = _mv(T, (sx, sy, sz))[2] + TORSO_H
                low = min(low, z)
    for name, (piv, half, cen) in PARTS.items():
        M = _mm(T, joint_matrix(name, eul[name]))
        pw = _mv(T, piv)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    v = (cen[0] + sx * half[0], cen[1] + sy * half[1], cen[2] + sz * half[2])
                    z = _mv(M, v)[2] + pw[2] + TORSO_H
                    low = min(low, z)
    return low


# ------------------------------------------------------------------ camera

class Camera:
    """Orbit camera around a target point. Channels: tx ty tz (target), dist, az (deg; 0 = camera on the +y side
    looking toward -y), el (deg up), roll (deg), fov (vertical deg), sx sy (framing shift, fraction of frame).
    `follow(actor, ...)` adds the actor's root position to the target (with its own optional spring lag)."""

    NAMES = ("tx", "ty", "tz", "dist", "az", "el", "roll", "fov", "sx", "sy")

    def __init__(self, **init):
        base = dict(tx=0, ty=0, tz=3, dist=14, az=0, el=8, roll=0, fov=50, sx=0, sy=0)
        base.update(init)
        self.ch = {n: Channel(base[n]) for n in self.NAMES}
        self.layers = []
        self.follows = []   # (actor, weight_channel, offset, lag seconds)

    def key(self, t, ease="smooth", **vals):
        for n, v in vals.items():
            self.ch[n].key(t, v, ease)

    def move(self, t, dur, ease="cam", **vals):
        for n in vals:
            self.ch[n].key(t, self.ch[n].sample(t), "smooth")
        for n, v in vals.items():
            self.ch[n].key(t + dur, v, ease)
        return t + dur

    def follow(self, actor, lag=0.0, weight=1.0, start=0.0, end=1e9, axes="xy"):
        self.follows.append(dict(actor=actor, lag=lag, weight=weight, start=start, end=end, axes=axes))

    def layer(self, fn):
        self.layers.append(fn)
        return fn

    def sample(self, t):
        v = {n: self.ch[n].sample(t) for n in self.NAMES}
        for f in self.follows:
            if f["start"] <= t <= f["end"]:
                a, tt = f["actor"], t - f["lag"]
                if "x" in f["axes"]:
                    v["tx"] += f["weight"] * a.value("root.x", tt)
                if "y" in f["axes"]:
                    v["ty"] += f["weight"] * a.value("root.y", tt)
                if "z" in f["axes"]:
                    v["tz"] += f["weight"] * a.value("root.z", tt)
        for fn in self.layers:
            for n, d in (fn(t) or {}).items():
                v[n] += d
        az, el = math.radians(v["az"]), math.radians(max(-85.0, min(85.0, v["el"])))  # no flip over the pole
        pos = (v["tx"] - v["dist"] * math.sin(az) * math.cos(el),
               v["ty"] + v["dist"] * math.cos(az) * math.cos(el),
               v["tz"] + v["dist"] * math.sin(el))
        if pos[2] < CAM_FLOOR:   # never below the floor (kicks/drops on ground-level shots)
            pos = (pos[0], pos[1], CAM_FLOOR)
        return dict(pos=pos, target=(v["tx"], v["ty"], v["tz"]), roll=v["roll"], fov=v["fov"], sx=v["sx"],
                    sy=v["sy"])


def drift(t0, t1=1e9, **rates):
    """Constant-rate camera drift layer (STYLE 4: the camera never stops). rates per second, e.g.
    dist=-0.6 (push in 0.6 stud/s), az=3 (orbit 3 deg/s), roll=4, tz=0.1."""
    def fn(t):
        if t < t0:
            return {}
        u = min(t, t1) - t0
        return {k: v * u for k, v in rates.items()}
    return fn


def shake(t0, dur=0.3, amp=0.25, freq=22.0, roll=1.5):
    """DEPRECATED (does not match the reference): use camera/shots.py shake (random per 1-2 fr, no roll)."""
    def fn(t):
        u = t - t0
        if u < 0 or u > dur:
            return {}
        k = (1 - u / dur) ** 2
        return dict(tx=amp * k * math.sin(u * freq * 6.28 + 1.3), tz=amp * k * math.sin(u * freq * 5.1 + 0.4),
                    roll=roll * k * math.sin(u * freq * 4.3))
    return fn


# ------------------------------------------------------------------ scene + bake

class Scene:
    def __init__(self, name="scene", duration=4.0, set_name="baseplate"):
        self.name = name
        self.duration = duration
        self.set = set_name
        self.look = None     # optional look preset override for the renderer ("day" | "night" | "interior")
        self.actors = []
        self.cam = Camera()
        self.cuts = []       # (t, Camera) camera switches: from t on use that camera
        self.captions = []   # (t0, t1, text, style)
        self.effects = []    # dict(t, kind, pos, ...)
        self.props = []      # dict(kind, pos, size, color, ...)

    def actor(self, *a, **kw):
        act = Actor(*a, **kw)
        self.actors.append(act)
        return act

    def camera_at(self, t):
        cam = self.cam
        for tt, c in self.cuts:
            if tt <= t + 1e-9:
                cam = c
        return cam

    def cut(self, t, **init):
        c = Camera(**init)
        self.cuts.append((t, c))
        self.cuts.sort(key=lambda x: x[0])
        return c

    def caption(self, t0, t1, text, style="title"):
        self.captions.append((t0, t1, text, style))

    def effect(self, t, kind, **kw):
        kw.update(t=t, kind=kind)
        self.effects.append(kw)

    def prepare(self):
        for a in self.actors:
            a.prepare(self.duration + 0.5)

    def bake(self, fps=30):
        self.prepare()
        n = int(round(self.duration * fps))
        frames = []
        fx_heads = getattr(self, "fx_heads", False) or any(e.get("kind") in ("snow", "rain") for e in self.effects)
        for i in range(n):
            t = i / fps
            fr = dict(t=round(t, 5), actors={}, cam=self.camera_at(t).sample(t),
                      cut=sum(1 for tt, _c in self.cuts if tt <= t + 1e-9))
            for a in self.actors:
                w = a.world(t)
                x, y, z = w["loc"]
                eul = w["eul"]
                fr["actors"][a.name] = dict(
                    loc=(x, y, z), yaw=w["yaw"],
                    joints={k: [round(x, 5) for x in v] for k, v in eul.items()},
                    face=a.face_at(t), vis=a.visible_at(t))
                if getattr(a, "tail_up", None):                       # a tail held up while seated (moves/swing.py)
                    fr["actors"][a.name]["tail"] = round(a.tail_up(t), 2)
                if w.get("bend"):                                     # elbows / knees / ankles (core/joints.py), deg
                    fr["actors"][a.name]["bend"] = {k: round(v, 3) for k, v in w["bend"].items()}
                for fn_ in getattr(a, "feet_fns", ()):                # planted feet (moves/flow.py): contact shadows
                    ft_ = fn_(t)
                    if ft_:
                        cy_, sy_ = math.cos(w["yaw"]), math.sin(w["yaw"])
                        fr["actors"][a.name]["feet"] = [
                            [round(x + fx * cy_ - fy * sy_, 4), round(y + fx * sy_ + fy * cy_, 4), round(fz, 4), fc]
                            for fx, fy, fz, fc in ft_]
                        break
                fl_ = a.floor_fn(t) if getattr(a, "floor_fn", None) else 0.0      # raised floor ("climb", prop spots)
                if "feet" not in fr["actors"][a.name] and fr["actors"][a.name]["vis"]:
                    ft_ = stand_feet(w, a, fl_)                       # standing, jumping, landing: same soft shadow
                    if ft_:
                        fr["actors"][a.name]["feet"] = ft_
                if abs(fl_) > 1e-4:                                   # 5th value: the height of the surface they are on
                    for q_ in fr["actors"][a.name].get("feet", ()):
                        q_.append(round(fl_, 4))
                for t0_, t1_ in getattr(a, "feet_off", ()):           # sits on a sled: no shadow of the feet on the snow
                    if t0_ <= t <= t1_:
                        fr["actors"][a.name].pop("feet", None)
                        fr["actors"][a.name]["feet_off"] = True
                if getattr(a, "foot_ground", None) and not fr["actors"][a.name].get("feet_off"):   # on a hill: over the snow that is under each foot
                    ft_ = [(q_, a.foot_ground(q_[0], q_[1])) for q_ in stand_feet(w, a, -100.0) or ()]
                    fr["actors"][a.name]["feet"] = [[q_[0], q_[1], round(max(0.0, q_[2] - 100.0 - g_), 4),
                                                     1.0 if q_[2] - 100.0 - g_ < 0.05 else 0.0, round(g_, 4)] for q_, g_ in ft_]
                if getattr(a, "feet_tilt", None):                     # 6th value: the slope under them (deg, up ahead)
                    for q_ in fr["actors"][a.name].get("feet", ()):
                        sl_ = a.feet_tilt(t)
                        if getattr(a, "foot_ground", None):
                            ux_, uy_ = -0.25 * math.sin(w["yaw"]), 0.25 * math.cos(w["yaw"])
                            sl_ = math.degrees(math.atan2(a.foot_ground(q_[0] + ux_, q_[1] + uy_) - a.foot_ground(q_[0] - ux_, q_[1] - uy_), 0.5))
                        q_ += [0.0] * (5 - len(q_)) + [round(sl_, 2)]
                        if getattr(a, "feet_across", False):          # opt-in 7th value: the slope to their right (deg), see moves/hillplay.py
                            ux_, uy_ = 0.4 * math.cos(w["yaw"]), 0.4 * math.sin(w["yaw"])
                            q_.append(round(math.degrees(math.atan2(a.foot_ground(q_[0] + ux_, q_[1] + uy_) - a.foot_ground(q_[0] - ux_, q_[1] - uy_), 0.8)), 2))
                if getattr(a, "seat_shadow", None):                   # on a hill: sits on the ground = a soft spot under the hips
                    s_ = a.seat_shadow(w)
                    if s_:
                        fr["actors"][a.name]["seat"] = s_
                if getattr(a, "act_fn", None):                        # acting kit (core/acting.py): face values + gaze
                    fr["actors"][a.name]["act"] = a.act_fn(t)
                sq = w["pose"].get("root.squash", 0.0)                # opt-in squash and stretch (moves/flow.py)
                if abs(sq) > 1e-4:
                    fr["actors"][a.name]["squash"] = round(max(-0.3, min(0.4, sq)), 4)
                if getattr(a, "shape_keys", None):                    # model shapes over time (Actor.shape)
                    sh_ = {}
                    for kn_, ks_ in a.shape_keys.items():
                        g = 0.0
                        for (t0, val, dur) in ks_:
                            if t >= t0 + dur:
                                g = val
                            elif t > t0:
                                u_ = (t - t0) / dur
                                g = g + (val - g) * u_ * u_ * (3 - 2 * u_)
                                break
                            else:
                                break
                        sh_[kn_] = round(g, 4)
                    fr["actors"][a.name]["shapes"] = sh_
                if getattr(a, "girth_keys", None):                    # belly size 0..1 (plan_story sink/girth)
                    g = 0.0
                    for (t0, val, dur) in sorted(a.girth_keys):
                        if t >= t0 + dur:
                            g = val
                        elif t > t0:
                            g = g + (val - g) * (t - t0) / dur
                            break
                        else:
                            break
                    fr["actors"][a.name]["girth"] = round(g, 4)
                if getattr(a, "bug_keys", None):                      # cooties stage 0..3 (plan_story bug/cure)
                    g = 0.0
                    for (t0, val, dur) in sorted(a.bug_keys):
                        if t >= t0 + dur:
                            g = val
                        elif t > t0:
                            g = g + (val - g) * (t - t0) / dur
                            break
                        else:
                            break
                    fr["actors"][a.name]["bug"] = round(g, 4)
            if fx_heads:                                              # head centres for render/fxlib.py
                fr["heads"] = {a.name: [round(v, 3) for v in a.bounds(t)["head"]] for a in self.actors
                               if a.visible_at(t) and not getattr(a, "extra", False)}
            frames.append(fr)
        _hide_blocking_extras(self, frames)
        extra = {"look": self.look} if self.look else {}
        if getattr(self, "abs0", None):                               # the segment's start in the video (set motion)
            extra["abs0"] = round(float(self.abs0), 5)
        if getattr(self, "set_motion", True) is False:                # switch the set's own motion off
            extra["set_motion"] = False
        if getattr(self, "skirt_legs", None) is not None:             # plan "skirt_legs": how much a dress hem follows
            extra["skirt_legs"] = float(self.skirt_legs)              # the thighs in this film (blender/kids_joints.py)
        if getattr(self, "sun_az", None) is not None:                 # plan beat "sun_az" (blender_render LOOK)
            extra["sun_az"] = float(self.sun_az)
        if getattr(self, "dof", None) is not None:                    # plan beat "dof" (blender_render --dof)
            extra["dof"] = float(self.dof)
        pb = [k + 1 for k, (_t, c) in enumerate(sorted(self.cuts, key=lambda x: x[0])) if getattr(c, "pass_by", False)]
        if pb:                                   # shots where foreground props may pass the lens (opt-in)
            extra["pass_by"] = pb
        sizes = {a.name: round(a.size, 4) for a in self.actors if a.size != 1.0}
        if sizes:                                # plan "heights": the renderer scales these friends about the feet
            extra["sizes"] = sizes
        return dict(name=self.name, fps=fps, set=self.set, frames=frames, **extra, joint_order=JOINT_ORDER,
                    actors={a.name: a.avatar for a in self.actors},
                    captions=self.captions, effects=self.effects, props=self.props, events=self.events(),
                    held={a.name: a.held for a in self.actors if getattr(a, "held", None)})

    def collisions(self, fps=12, shrink=0.35, min_overlap=0.25, skip_extras=True):
        """Body-overlap check: pairs of visible actors whose posed boxes (shrunk by `shrink` studs) overlap by more
        than `min_overlap` studs on every axis. Returns [(t, a, b, overlap)], one entry per pair (worst moment).
        Run it on every segment before rendering; fix by moving marks or timing."""
        self.prepare()
        acts = [a for a in self.actors if not (skip_extras and getattr(a, "extra", False))]
        worst = {}
        n = int(round(self.duration * fps))
        for i in range(n):
            t = i / fps
            boxes = []
            for a in acts:
                if not a.visible_at(t):
                    continue
                bb = a.bounds(t, hair=0.0)
                boxes.append((a.name, [v + shrink for v in bb["min"]], [v - shrink for v in bb["max"]]))
            for j in range(len(boxes)):
                for k in range(j + 1, len(boxes)):
                    na, la, ha = boxes[j]
                    nb, lb, hb = boxes[k]
                    ov = min(min(ha[q], hb[q]) - max(la[q], lb[q]) for q in range(3))
                    if any(c0 <= t <= c1 and {na, nb} == set(pair)       # intended contact (hug, carry, high five)
                           for (pair, c0, c1) in getattr(self, "contacts", [])):
                        continue
                    if ov > min_overlap and ov > worst.get((na, nb), (0, 0))[1]:
                        worst[(na, nb)] = (t, ov)
        return [(round(t, 2), a, b, round(ov, 2)) for (a, b), (t, ov) in sorted(worst.items(), key=lambda x: x[1][0])]

    def events(self, name=None):
        """All recorded actor events (sorted by time), optionally filtered by name."""
        ev = [e for a in self.actors for e in a.events if name is None or e["name"] == name]
        return sorted(ev, key=lambda e: e["t"])

    def channels(self, actor, fps=30, names=None):
        """Per-frame channel values (for curve plots / critique)."""
        n = int(round(self.duration * fps))
        if not actor._sim:
            self.prepare()
        names = names or ALL
        return {c: [actor.sample(i / fps)[c] for i in range(n)] for c in names}


def _hide_blocking_extras(scene, frames, near=5.5, far=10.0):
    """Background extras (actor.extra, moves/crowd.py) are hidden on frames where they are within `near` studs of
    the lens, or inside the camera's view, nearer than 75 % of the subject and within `far` studs (a big blurry
    body in front of the hero). They stay visible everywhere else, so crowds still fill the background."""
    extras = [a.name for a in scene.actors if getattr(a, "extra", False)]
    if not extras:
        return
    blocked = set()                                  # (cut, name): blocks somewhere in that shot
    for fr in frames:
        cam = fr["cam"]
        c, tg = cam["pos"], cam.get("target")
        if tg is None:
            continue
        d = [tg[i] - c[i] for i in range(3)]
        dt = max(1e-6, sum(v * v for v in d) ** 0.5)
        half_v = math.radians(cam.get("fov", 50.0)) / 2
        half_h = math.atan(math.tan(half_v) * 9.0 / 16.0)
        cone = math.cos(max(half_v, half_h) + math.radians(6))
        for name in extras:
            st = fr["actors"][name]
            if not st["vis"]:
                continue
            x, y, z = st["loc"]
            p = (x - c[0], y - c[1], z + 1.5 - c[2])
            dp = max(1e-6, sum(v * v for v in p) ** 0.5)
            cosang = sum(p[i] * d[i] for i in range(3)) / (dp * dt)
            if dp < near or (cosang > cone and dp < min(far, 0.75 * dt)):
                blocked.add((fr.get("cut", 0), name))
    for fr in frames:                                # hide for the WHOLE shot: changes only happen on cuts
        for name in extras:
            if (fr.get("cut", 0), name) in blocked:
                fr["actors"][name]["vis"] = False


def save(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f)
