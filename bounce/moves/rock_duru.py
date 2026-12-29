"""FILM 4 "The Walking Rock" (2026-12-26): how Duru moves as a rock, as numbers. Pure python + numpy, no Blender.

Used by moves/rockplay.py (the plan's "rocks" and "rock" keys); nothing else reads it. All times are seconds of the VIDEO,
so one act (asleep .. gets up .. walks off) runs on through every cut of the lines it covers.

    Rock(...)   Duru under the earth cover, or bare and awake: sleeps, wiggles, snores, gets up, walks on the hill
    Wake(...)   the plug pops off, the head comes out, two small steps, a yawn, sleepy words, the wet-dog shake
    both: .state(t) -> dict(root, yaw, J, base, flat, drum, sway [, pieces, crust]), .puffs, .lands, .faces, .covered

Frames: the root frame has x to his right, y the way he walks, z up. The shell frame's origin is the middle of the shell's rim
plane. Lengths there are Duru's own units (x SIZE = studs in the picture).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for _p in (os.path.join(REPO, "bounce", "core"), os.path.join(REPO, "tools")):
    if _p not in sys.path:
        sys.path.append(_p)
import hillmap as HM  # noqa: E402
import joints as JN  # noqa: E402
import rock_shell as RS  # noqa: E402

FPS, SIZE = 24, 0.97
AVATAR, HOME = "duru_rock", os.path.join(REPO, "assets", "avatars_film4")


# ------------------------------------------------------------------ turns

def rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def quat(R):
    """rotation matrix -> [w, x, y, z]"""
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    i = int(np.argmax(np.diag(R)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(1e-9, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
    q = [0.0] * 4
    q[0] = (R[k, j] - R[j, k]) / s
    q[i + 1], q[j + 1], q[k + 1] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    return q


def aim(a, b):
    """the smallest turn that takes direction a to direction b"""
    a, b = np.array(a, float) / np.linalg.norm(a), np.array(b, float) / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ramp(a, b, t):
    return ss((t - a) / (b - a))


def fast(a, b, t):
    """starts fast, ends softly"""
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return 1 - (1 - u) ** 2.4


# ------------------------------------------------------------------ the body

def _avatar():
    fn = JN.avatar_file(AVATAR)
    return json.load(open(fn if os.path.exists(fn) else os.path.join(HOME, AVATAR, "avatar.json")))


def model_file(name):
    fn = os.path.join(JN.avatar_dir(AVATAR), name)
    return fn if os.path.exists(fn) else os.path.join(HOME, AVATAR, name)


AV = _avatar()
PIV = {k: np.array(v, float) for k, v in AV["pivots"].items()}
PIV.update({k: np.array(e["pivot"], float) for k, e in AV["extra_bones"].items()})
PARENT = {k: "Torso" for k in ("Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg", "Shell")}
PARENT["Tail"] = "Shell"
O = PIV["Shell"]
FEET = ("Left Arm", "Right Arm", "Left Leg", "Right Leg")                                     # his front feet are the "arms"
SOLE = {k: np.array(v, float) for k, v in {"Left Arm": (-1.25, 3.12, 0), "Right Arm": (1.25, 3.12, 0), "Left Leg": (-1.60, -0.70, 0), "Right Leg": (1.60, -0.70, 0)}.items()}
HEAD_IN, CHEST_IN = np.array([0, -0.60, 0.93]) - PIV["Head"], np.array([0, -1.60, 0.45])      # drawn in
ARM_IN = -1.72                                                # under the cover the front feet stand this much further back
UP_IN = 0.12                                                  # and he stands this much higher, so that his feet show
TUCK = {"Left Arm": (-0.95, 1.05, 0.40), "Right Arm": (0.95, 1.05, 0.40), "Left Leg": (-1.25, -0.80, 0.40), "Right Leg": (1.25, -0.80, 0.40)}    # in the shell's frame


def pose(base, feet, out=1.0, head=np.eye(3), hoff=(0, 0, 0), chest=None, headp=None, sag=0.0, swell=1.0):
    """base = (R, c): the shell's turn and place in the root frame. feet {limb: (sole point, turn, how far out of the shell 0..1)}.
    out: 1 = head and chest out, 0 = drawn in. head: its own turn on top of the shell's. headp: (neck joint, turn, size) when the head goes
    its own way. swell: size of the shell with all that lies on it (a deep breath). -> joints {part: [place, turn, size]} in the parent's frame"""
    R, c = base
    M = {}

    def put(n, p, Q, s=1.0):
        M[n] = (np.asarray(p, float), Q, s)
    on = lambda p: c + R @ (np.asarray(p, float) - O)       # noqa: E731   a rest point that hangs on the shell
    put("Shell", c, R, swell)
    deep = (1 - out) * (1 - (feet["Left Arm"][2] + feet["Right Arm"][2]) / 2)            # asleep: the chest lies behind the head
    put("Torso", on(PIV["Torso"] + CHEST_IN * (1 - (out if chest is None else chest)) + [0, -0.6 * deep, 0.05 * deep - sag]), R, 1 - 0.4 * deep)
    if headp:
        put("Head", *headp)
    else:
        put("Head", on(PIV["Head"] + HEAD_IN * (1 - out) + [0, 0.30 * deep, -0.10 * deep] + np.asarray(hoff, float) * out), R @ head, 1 - 0.07 * (1 - out))
    put("Tail", on(PIV["Tail"]), R, 0.15 + 0.85 * min(f[2] for f in feet.values()))
    for n in FEET:
        p, Q, w = feet[n]
        tk = c + R @ np.array(TUCK[n])
        s = 0.62 + 0.38 * w
        sole = tk + (np.asarray(p, float) - tk) * w
        put(n, sole + Q @ (PIV[n] - SOLE[n]) * s, Q, s)
    J = {}
    for n, (p, Q, s) in M.items():
        if n == "Torso":
            J[n] = [p.tolist(), quat(Q), s]
        else:
            q, T, k = M[PARENT[n]]
            J[n] = [(T.T @ (p - q) / k).tolist(), quat(T.T @ Q), s / k]
    return J


def place(n, out=1.0):
    """where a foot stands under him: under the cover the hind feet a little wider, the front feet closer together (the edge of the shell is
    highest in the middle) and further back"""
    return SOLE[n] * [1 + (-0.18 if "Arm" in n else 0.03) * (1 - out), 1, 1] + ([0, ARM_IN * (1 - out), 0] if "Arm" in n else 0)


def normal(x, y, e=0.22):
    n = np.array([HM.ground_z(x - e, y) - HM.ground_z(x + e, y), HM.ground_z(x, y - e) - HM.ground_z(x, y + e), 2 * e])
    return n / np.linalg.norm(n)


_TOPS = None


def drum_tops():
    """where the drum stands, up from the shell frame's origin: (on the cover, on the bare shell)"""
    global _TOPS
    if _TOPS is None:
        z = np.load(model_file("cover.npz"))
        top = max(float(v[np.hypot(v[:, 0], v[:, 1]) < 0.70][:, 2].max(initial=0)) for v in (z[k] for k in z.files if k.endswith(".v")))
        _TOPS = (top - 0.015, 2.5)
    return _TOPS


def head_turn(h):
    """head = (turn to his left, nod down, tilt to his right) in degrees, kept inside what the shell's edge allows"""
    a, b, c = (max(-m, min(n, v)) for v, m, n in zip(h, (20, 7, 8), (20, 14, 8)))
    b = max(b, -7.0 + 0.3 * max(0.0, abs(a) - 5.0))                # turned AND lifted, the back of his head meets the shell: less up the more he turns
    return rz(a) @ rx(-b) @ ry(c), 0.10 * min(1.0, abs(a) / 17 + max(0.0, -b) / 10)


# ------------------------------------------------------------------ asleep, wiggle, up, walk

ORDER = ["Left Leg", "Left Arm", "Right Leg", "Right Arm"]    # a slow turtle: hind foot, front foot of the same side, then the other side
CALM = dict(step=0.60, swing=0.50, stride=1.30, lift=0.30)     # awake, with the band on his back (line 19)
STOMP = dict(step=0.48, swing=0.38, stride=1.70, lift=0.36)    # under the cover (lines 12 and 14)
DIP = 0.11                                                    # he sinks this much when a foot lands: quickly down, slowly up again
WIGGLE = {4: dict(dur=1.35, roll=5.2, up=0.15, beat=0.54), 7: dict(dur=1.15, roll=5.2, up=0.17, beat=0.46), 11: dict(dur=1.45, roll=6.4, up=0.21, beat=0.48)}     # line: it grows
RISE = 0.65                                                   # seconds to stand up


def wiggle(t, size):
    """t from its start -> roll in degrees, lift"""
    g = WIGGLE[size]
    k = math.sin(math.pi * min(1, max(0, t / g["dur"]))) ** 0.8
    return g["roll"] * k * math.sin(2 * math.pi * t / g["beat"]), g["up"] * k


def dip(t, d=0.44):
    """0..1 after a landing at t = 0"""
    return 0.0 if not 0 < t < d else ss(t / 0.10) if t < 0.10 else 1 - ss((t - 0.10) / (d - 0.10))


def ring(t, d=0.7, f=4.2):
    """the grass on his back swings after a knock at t = 0"""
    return math.sin(2 * math.pi * f * t) * (1 - t / d) ** 2 if 0 < t < d else 0.0


def drum_hop(t, lands, high=0.13, dur=0.25):
    """every landing knocks the drum up a little -> how high, how far it tips (degrees; so little that its low edge never dips)"""
    for i, b in enumerate(lands):
        u = (t - b - 0.02) / dur
        if 0 < u < 1:
            h = 4 * high * u * (1 - u)
            return h, (1 if i % 2 else -1) * 38.0 * h
    return 0.0, 0.0


def on_shell(root, yaw, R, c, p, s=(1, 1, 1), Q=np.eye(3)):
    """a thing at p in the shell's frame -> [place, turn, size] in the world"""
    Rz = rz(math.degrees(yaw))
    return [(np.asarray(root) + Rz @ (c + R @ np.asarray(p, float)) * SIZE).tolist(), quat(Rz @ R @ Q), [float(q) for q in s]]


class Way:
    """the line he walks on: "ridge" (or another line of core/hillmap.py) from u of its length, or straight on from a spot (x, y, yaw)"""

    def __init__(self, at=None, line=None, u=0.0):
        self.line = line
        if line:
            self.L = HM.line_len(line)
            self.u0 = u * self.L
        else:
            self.at, self.u0 = np.array(at[:2], float), 0.0
            a = math.radians(at[2] if len(at) > 2 else 0.0)
            self.d = np.array([-math.sin(a), math.cos(a)])

    def path(self, u):
        if not self.line:
            return self.at + self.d * u, self.d
        p = [np.array(HM.line_xy(self.line, (u + e) / self.L)[:2]) for e in (0, -0.8, 0.8)]
        d = p[2] - p[1]
        return p[0], d / np.linalg.norm(d)

    def spot(self, b, u):
        """a foothold b (root frame, Duru's units) when the shell is u along the way: world point and the way the foot points"""
        c, d = self.path(u)
        p = c + np.array([d[1], -d[0]]) * b[0] * SIZE + d * b[1] * SIZE
        return np.array([p[0], p[1], HM.ground_z(*p)]), math.atan2(-d[0], d[1])


def tilt_of(g, b):
    """ground heights g and footholds b {limb} -> pitch, roll of the ground under him, degrees"""
    la, ra, ll, rl = (g[n] for n in FEET)
    return (math.degrees(math.atan2((la + ra - ll - rl) / 2, (b["Left Arm"][1] - b["Left Leg"][1]) * SIZE)),
            math.degrees(math.atan2((la + ll - ra - rl) / 2, 3.0 * SIZE)))


class Rock:
    """at (x, y, yaw) or line + u: where he is when the act starts. awake: head out and no cover.
    wiggles [(t, 4 | 7 | 11)], snores [(t, seconds, size .05 = 5 % bigger)], up: when he starts to stand up (None: `standing` says how he is).
    walk: dict(start | beats [t..], first, cycles, step, swing, stride, lift): start = the first foot leaves the grass; beats = the times on which
    landings fall, first = which landing (1..) falls on beats[0]; without a step the walk takes the beats' own pace. cycles = four steps each.
    drum: dict(ground (x, y, yaw), set_down (t cut, t start, t on the rock, height)) or None = it stands on the middle of his back all along.
    throws [(t, high, air)]: the rock throws the drum up once, so that it comes down exactly at t, `high` studs up, `air` seconds in the air (land it on a word).
    knocks [t]: someone lands on the rock: the grass shakes (the rock itself is not squashed)."""

    def __init__(self, at=None, line=None, u=0.0, awake=False, wiggles=(), snores=(), up=None, standing=None, walk=None, drum=None, knocks=(), throws=()):
        self.way, self.awake, self.covered = Way(at, line, u), awake, not awake
        self.wiggles, self.snores, self.up, self.drum_, self.knocks = list(wiggles), list(snores), up, drum or {}, list(knocks) + [q[0] for q in throws]
        self.throws = list(throws)
        self.standing = (awake or walk is not None) if standing is None else standing
        g = dict(CALM if awake else STOMP)
        w = dict(walk or {})
        beats = list(w.get("beats") or [])
        if len(beats) > 1 and not w.get("step"):                # the beats' own pace: every step takes the time between two beats
            w["step"] = (beats[-1] - beats[0]) / (len(beats) - 1)
        if w.get("step") and not w.get("swing"):
            w["swing"] = g["swing"] * w["step"] / g["step"]
        g.update({k: w[k] for k in ("step", "swing", "stride", "lift") if w.get(k)})
        self.step, SWING, self.lift = g["step"], g["swing"], g["lift"]
        n = int(w.get("cycles", 2 if walk else 0))
        first = int(w.get("first", 1)) - 1
        self.w0 = beats[0] - first * self.step - SWING if beats else w.get("start", 1e9)
        self.swings = {q: [(self.w0 + (4 * k + i) * self.step, self.w0 + (4 * k + i) * self.step + SWING) for k in range(n)] for i, q in enumerate(ORDER)}
        self.lands_ = sorted(b for s in self.swings.values() for _, b in s)
        self.beats, self.targets = beats, self.lands_[first:first + len(beats)]
        self.w1 = self.w0 + 4 * n * self.step
        self.go = n * g["stride"]
        self.base = {q: place(q, 1.0 if awake else 0.0) for q in FEET}
        self.hold = {}
        for q in FEET:                                       # where the foot stands between its swings: under the leg in the middle of that time
            s, h = self.swings[q], [self.way.u0]
            for k in range(n):
                h.append(self.way.u0 + self.go if k == n - 1 else self.mid((s[k][1] + s[k + 1][0]) / 2))
            self.hold[q] = h
        self.lands = [self.film(b) for b in self.lands_]      # in film time
        self.sink = 0.22 if line else 0.0                     # on the ridge's round top the foot of the cover goes into the grass
        self.puffs = []
        for q, s in self.swings.items():
            for _, b in s:
                self.puffs.append(dict(t=self.film(b), pos=self.foot(q, b + 0.01, 0.0)[0].tolist(), size=0.17, n=6))
        for t, _, _ in self.throws:                           # the drum comes down: small puffs of earth all round it
            s = self.state(t + 0.01)
            Q, up = rz(math.degrees(s["yaw"])) @ s["base"][0], drum_tops()[0]
            for a in range(5):
                c, d = math.cos(2 * math.pi * a / 5 + 0.3), math.sin(2 * math.pi * a / 5 + 0.3)
                self.puffs.append(dict(t=t, pos=(s["root"] + (rz(math.degrees(s["yaw"])) @ s["base"][1] + Q @ np.array([0.85 * c, 0.85 * d, up])) * SIZE).tolist(), size=0.13, n=3))
        self.faces = [(0.0, "kind" if awake else "asleep")]
        self.end = self.w1

    # -- the clock: a landing on every beat, also when the beats are not quite even
    def clock(self, t):
        if len(self.beats) < 2:
            return t
        a, b = [self.beats[0] - 0.5] + self.beats, [self.targets[0] - 0.5] + self.targets
        return t + b[0] - a[0] if t < a[0] else t + b[-1] - a[-1] if t > a[-1] else float(np.interp(t, a, b))

    def film(self, t):
        if len(self.beats) < 2:
            return t
        a, b = [self.beats[0] - 0.5] + self.beats, [self.targets[0] - 0.5] + self.targets
        return t + a[0] - b[0] if t < b[0] else t + a[-1] - b[-1] if t > b[-1] else float(np.interp(t, b, a))

    def mid(self, t):
        """how far the shell has come: starts and stops softly, a little push with every step"""
        if not self.go:
            return self.way.u0
        a, b, r = self.w0 - 0.05, self.w1 + 0.1, 0.7
        T_ = b - a
        x = min(T_, max(0.0, t - a))
        v = 1 / (T_ - r)
        s = v * x * x / (2 * r) if x < r else (v * (x - r / 2) if x < T_ - r else 1 - v * (T_ - x) ** 2 / (2 * r))
        return self.way.u0 + self.go * s - 0.014 * math.sin(2 * math.pi * x / self.step) * ss(x / r) * ss((T_ - x) / r)

    def foot(self, n, t, low):
        """-> world sole point, yaw, pitch of the foot in the air, stands on the ground?   low 1 = lying (the feet a little nearer the middle)"""
        b = self.base[n] * ([1, 1 - 0.05 * low, 1] if "Arm" in n else [1 + 0.1 * low, 1 + 0.1 * low, 1])
        for k, (a, e) in enumerate(self.swings[n]):
            if t <= a:
                return self.way.spot(b, self.hold[n][k]) + (0.0, True)
            if t < e:
                u = (t - a) / (e - a)
                p, ya = self.way.spot(b, self.hold[n][k])
                q, yb = self.way.spot(b, self.hold[n][k + 1])
                w = p + (q - p) * ss(u)
                w[2] = max(w[2], HM.ground_z(w[0], w[1])) + self.lift * (1.0 if "Arm" in n or self.awake else 0.78) * math.sin(math.pi * u) ** 1.3
                return w, ya + (yb - ya) * ss(u), -13 * math.sin(math.pi * u) * math.cos(math.pi * u * 0.8), False
        return self.way.spot(b, self.hold[n][-1]) + (0.0, True)

    def raised(self, T):
        """0 = lies, 1 = stands"""
        if self.up is None:
            return 1.0 if self.standing else 0.0
        t = T - self.up
        return ss(t / RISE) + 0.05 * math.sin(math.pi * min(1, max(0, (t - 0.5) / 0.3)))

    def swell(self, T):
        """the rock breathes in and sinks again: in slowly, out a little faster"""
        s = 0.0
        for t, d, k in self.snores:
            u = (T - t) / d
            if 0 < u < 1:
                s += k * (ss(u / 0.48) if u < 0.48 else 1 - ss((u - 0.56) / 0.44))
        return 1.0 + s

    def state(self, T, head=(0, 0, 0)):
        t = self.clock(T)
        way = self.way
        u = self.mid(t)
        c, d = way.path(u)
        yaw = math.atan2(-d[0], d[1])
        Rz = rz(math.degrees(yaw))
        g = {n: way.spot(self.base[n], u)[0][2] for n in FEET}
        zg = sum(g.values()) / 4
        pitch, roll = tilt_of(g, self.base)
        crown = HM.ground_z(*c) - zg
        dx = dz = dp = dr = 0.0
        for n in FEET:
            for a, b in self.swings[n]:                      # the weight goes over to the standing feet, and settles when the foot lands
                q = math.sin(math.pi * min(1, max(0, (t - a + 0.14) / (b - a + 0.24)))) ** 2
                sd, fo = np.sign(SOLE[n][0]), (1 if "Arm" in n else -1)
                dx -= 0.075 * sd * q
                dr += 1.9 * sd * q
                dp += 0.7 * fo * q
                dz -= DIP * dip(t - b)
        up, k, hop, sway = self.raised(T), 0.0, 0.0, 0.0
        if self.awake:
            dz += 0.012 * math.sin(2 * math.pi * T / 2.0)
        else:
            dz += 0.02 * math.sin(2 * math.pi * T / 1.5) * (1 - min(1, up))
        for a, size in self.wiggles:
            q, w = wiggle(T - a, size)
            dr += q
            k += w
            hop += 0.30 * w / 0.21 * abs(math.sin(2 * math.pi * (T - a) / WIGGLE[size]["beat"]))
            sway += 0.10 * q / 3.2
        for b, high, air in self.throws:                     # one high throw instead of the small hops; its landing pushes the rock down a little
            u = (T - b + air) / air
            if 0 < u < 1:
                hop = max(4 * high * u * (1 - u), hop * (1 - ss(4 * u)))
            u = (T - b) / 0.22
            if 0 < u < 1:
                hop += 4 * 0.10 * u * (1 - u)
            dz -= 0.10 * dip(T - b)
        dz += k
        low = (crown - self.sink) / SIZE
        z = low + up * (O[2] + (0 if self.awake else UP_IN) - low) + dz
        R = rx(pitch + dp) @ ry(roll + dr)
        base = (R, np.array([dx, 0, z]))
        root = np.array([c[0], c[1], zg])
        feet, flat = {}, {}
        lie = 1 - min(1.0, up) if self.up is None else 1 - ss((T - self.up + 0.75) / 0.3)
        for i, n in enumerate(FEET):
            w, fyaw, fp, st = self.foot(n, t, lie)
            Q = Rz.T @ aim((0, 0, 1), normal(w[0], w[1])) @ rz(math.degrees(fyaw)) @ rx(fp)
            o = 1.0 if self.awake or (self.up is None and self.standing) else max(ss(3.2 * k / 0.21) * 0.9, 0.0 if self.up is None else ss((T - self.up + 0.75 - 0.13 * i) / 0.30))
            feet[n] = (Rz.T @ (w - root) / SIZE, Q, o)
            flat[n] = bool(st and (self.awake or (self.standing if self.up is None else T > self.up)))
        going = float(self.w0 < t < self.w1)
        H, fwd = head_turn(head) if self.awake else (np.eye(3), 0.0)
        hd = rx(-0.75 * (pitch + dp) + 1.6 * math.sin(2 * math.pi * (t - self.w0) / self.step - 1.0) * going) @ ry(-0.7 * dr) @ H
        pump = 0.05 * math.sin(2 * math.pi * (t - self.w0) / self.step) * ss((t - self.w0) / 0.6) * ss((self.w1 - t) / 0.6)
        sw = self.swell(T)
        J = pose(base, feet, 1.0 if self.awake else 0.0, hd, (0, 0.10 + pump + fwd, 0), swell=sw)      # 0.10: the head stays clear of the thick front edge when he sinks
        sway += 0.35 * sum(ring(T - b) for b in self.lands) + 0.45 * sum(ring(T - b) for b in self.knocks)
        for t, d, q in self.snores:                         # a big breath out (a yawn, 9 % and more) lays the grass on his back forward
            u = (T - t) / d
            if q >= 0.09 and u > 0.5:
                sway += 0.9 * ss((u - 0.5) / 0.22) * (1 - ss((u - 0.95) / 0.35))
        out = dict(root=root, yaw=yaw, J=J, flat=flat, base=base, sway=sway, hop=hop, swell=sw)
        out["drum"] = self.drum(T, out, hop)
        return out

    def drum(self, T, st, hop=0.0):
        dr, (R, c) = self.drum_, st["base"]
        sd = dr.get("set_down")
        if getattr(self, "carry", None) and T < self.carry[1] and not getattr(self, "_asks", False):   # a friend brings it (moves/rockplay.py "brings")
            self._asks = True                                 # (his feet ask for the rock's top, and with it for the drum: not again)
            try:
                return self.carry[0](T, on_shell(st["root"], st["yaw"], R, c, (0, 0, drum_tops()[1 if self.awake else 0] * st["swell"] + self.carry[2](T))))
            finally:
                self._asks = False
        if dr.get("ground") and T < (sd[0] if sd else 1e9) - 1e-6:
            x, y, yaw = dr["ground"]
            k = 0.06 * sum(max(0.0, ring(T - b, 0.4, 5.0)) for b in self.knocks)      # it hops a little when somebody lands
            return [[x, y, HM.ground_z(x, y) + k], quat(rz(yaw)), [1, 1, 1]]
        top = drum_tops()[1 if self.awake else 0] * st["swell"]
        h = tip = 0.0
        if sd and T < sd[2]:
            h = sd[3] * (1 - ramp(sd[1], sd[2], T))
        elif not self.awake:
            h, tip = drum_hop(T, self.lands)
            h += hop
        else:
            top += 0.005
        return on_shell(st["root"], st["yaw"], R, c, (0, 0, top + h), Q=ry(tip))


# ------------------------------------------------------------------ lines 15 to 17: he wakes up

# all of them seconds after the pop, except shake (None = 0.10 s after the last word) and those that hang on it
WAKE = dict(rise=-0.35, out=0.04, out1=0.45, up=0.37, up1=1.05, left=0.45, right=0.83, step=0.36, yawn=1.25, yawn1=2.27)
SWING, SWINGS, TURN, ROLL_, LATE = 0.33, 3, 17.0, 7.5, 0.07    # the shake: one swing there and back, how many, head turn, shell roll, how much later the shell comes
SHAKE = dict(duck=-0.15, hop=SWING - 0.03, slide=SWING + LATE, slide2=2 * SWING + LATE, air=0.75, end=SWING * SWINGS + LATE)
PITCH, CHIN, AHEAD = 11.0, 0.05, 0.10                         # the back goes up when the head comes out; chin over the grass; the head is this much further forward while he shakes
CHEST1, CHEST_LOW = 0.66, 0.47                                # so much of the chest comes out with the head, the rest with the two steps; so much lower on its way
HEAD_LOW = -0.11                                              # under the chin, from the neck joint
# clump: with which swing it goes (1 or 2) and how much later, which way it slides (his right = +x), how far. Always to the sides, never to the front
LAND = {"right_side": (1, 0.00, (1.0, -0.02), 3.05), "left_front": (1, 0.02, (-1.0, 0.10), 3.15), "right_back": (1, 0.05, (1.0, -0.34), 3.25),
        "left_side": (2, 0.00, (-1.0, 0.00), 3.05), "right_front": (2, 0.02, (1.0, 0.06), 3.15), "left_back": (2, 0.04, (-1.0, -0.32), 3.25)}
SLIDE, HOP, POWER = 0.72, 0.95, 2.3                           # seconds a clump slides; how high the drum hops; how fast a clump starts (0.15 s: about 40 % of the way)
LOW = {"right_front": (0.46, 0.0, 1.2)}                       # seconds, lift, how the fall starts (2 = late): this one stood before Pado's mouth in S25, so it goes down at once
# the plug: the big top piece flies to his front left, on his right side only a small lump drops low into the grass (a camera stands there)
POP = {"plug_left": (0.00, (-3.35, 5.00), 0.46, 0.55, 28), "plug_right": (0.00, (2.95, 3.45), 0.30, 0.06, -30), "plug_top": (0.00, (-4.75, 6.20), 0.66, 1.15, 70)}
TIP = {"plug_left": 84, "plug_right": 84, "plug_top": 34}     # how far a piece tips over on its back while it flies


class Wake:
    """after: the Rock act whose last place he stands on, or at (x, y, yaw). pop: the time of the "Pop!". talk [(t0, t1)]: his spoken words.
    shake: when the wet-dog shake starts. Every time of WAKE can be given (video time): yawn, yawn1, left, right ..."""

    awake, covered = False, True

    def __init__(self, pop, at=None, after=None, talk=(), shake=None, **times):
        if after is not None:
            s = after.state(max(after.end + 1.0, pop - 0.5))
            self.root, self.yaw = s["root"], s["yaw"]
        else:
            self.yaw = math.radians(at[2] if len(at) > 2 else 0.0)
            self.root = np.array([at[0], at[1], 0.0])
        self.Rz = rz(math.degrees(self.yaw))
        self.b0, self.b1 = ({n: place(n, k) for n in FEET} for k in (0.0, 1.0))
        if after is None:
            self.root[2] = sum(HM.ground_z(*self.xy(b)) for b in self.b0.values()) / 4
        self.talk = [tuple(w) for w in talk]
        T = {k: pop + v for k, v in WAKE.items() if k != "step"}
        T.update(step=WAKE["step"], pop=pop)
        T["shake"] = shake if shake is not None else (self.talk[-1][1] + 0.10 if self.talk else pop + 5.0)
        T.update({k: T["shake"] + SHAKE[k] for k in ("duck", "hop", "slide", "slide2")})
        T.update({k: v for k, v in times.items() if v is not None})
        T["land"], T["shake1"] = T["hop"] + SHAKE["air"], T["shake"] + SHAKE["end"]
        self.T, self.end = T, T["shake1"] + 0.4
        self.P = Pieces(self)
        self._clumps()
        F = T
        w = lambda x, y, z=0.0: self.world((x, y, self.g((x, y)) + z)).tolist()        # noqa: E731
        pf = [dict(t=F["pop"], pos=w(sx * 0.9, 2.7, z), size=0.30, n=7) for sx in (-1, 1) for z in (0.5, 1.5)]
        pf += [dict(t=F["pop"] + p[0] + p[2], pos=w(*p[1]), size=0.24, n=7) for p in POP.values()]
        pf += [dict(t=F[k] + F["step"], pos=w(sx * 1.25, 3.12), size=0.17, n=6) for k, sx in (("left", -1), ("right", 1))]
        for n, (_, _, u, d) in LAND.items():
            m = self.P.V[n].mean(0)[:2]
            pf.append(dict(t=self.go[n] + 0.05, pos=w(u[0] * 1.5, 1.3 + 0.4 * u[1], 2.2), size=0.26, n=6))
            pf.append(dict(t=self.go[n] + 0.80 * LOW.get(n, (SLIDE,))[0], pos=w(*(m + self.P.low[n][2] * d)), size=0.34, n=9))
        self.puffs, self.lands = pf, []
        # his face, as keys for the engine: eyes shut, heavy lids, the slow yawn in steps, sleepy words, eyes shut while he shakes, friendly
        a, b = F["yawn"], F["yawn1"]
        fk = [(0.0, "asleep"), (F["up"] + 0.25, "sleepy"), (a, "yawn_small"), (a + 0.13, "yawn_half"), (a + 0.26, "yawn"), (b - 0.26, "yawn_half"), (b - 0.12, "yawn_small"), (b, "sleepy")]
        for t0, t1 in self.talk:
            k = t0
            while k < t1 - 0.05:                                # one opening for every syllable
                fk += [(k, "sleepy_talk"), (min(t1, k + 0.15), "sleepy")]
                k += 0.24
        fk += [(F["duck"] + 0.05, "asleep"), (F["shake1"] - 0.10, "kind")]
        self.faces = fk

    def _clumps(self):
        T = self.T
        self.go = {n: T["slide" if k == 1 else "slide2"] + w for n, (k, w, _, _) in LAND.items()}

    # -- the ground under him: he may stand on the flat grass or on the ridge
    def xy(self, p):
        q = self.root[:2] + (self.Rz @ np.array([p[0], p[1], 0.0]))[:2] * SIZE
        return float(q[0]), float(q[1])

    def g(self, p):
        """height of the grass at p (root frame, Duru's units) over his root"""
        return (HM.ground_z(*self.xy(p)) - self.root[2]) / SIZE

    def lean(self, p):
        """the turn that lays a thing at p flat on the grass there (root frame)"""
        return self.Rz.T @ aim((0, 0, 1), normal(*self.xy(p))) @ self.Rz

    def world(self, p):
        return self.root + self.Rz @ np.asarray(p, float) * SIZE

    def shake(self, t):
        """-1..1: like a wet dog: big from the first swing on, the last one smaller"""
        x, n = (t - self.T["shake"]) / SWING, SWINGS
        return math.sin(2 * math.pi * x) * ramp(0, 0.16, x) * (1 - 0.45 * ramp(n - 1.0, n - 0.3, x)) if 0 < x < n else 0.0

    def duru(self, t, head=(0, 0, 0)):
        """-> joints, (R, c) of the shell in the root frame, which feet stand"""
        T = self.T
        lift = ramp(T["rise"], T["pop"] + 0.05, t) - ramp(T["up"] + 0.15, T["up1"] + 0.20, t)
        y = ramp(T["yawn"], T["yawn"] + 0.45, t) - ramp(T["yawn1"] - 0.30, T["yawn1"] + 0.15, t)          # the stretch: chest low, back high
        w = self.shake(t - LATE)
        q = ramp(T["duck"], T["shake"], t) * (1 - ramp(T["shake"] + 0.02, T["shake"] + 0.20, t))          # the small crouch before it
        settle = ramp(T["right"], T["right"] + 0.5, t)
        pitch = PITCH * lift - 4.5 * y
        dz = UP_IN * (1 - settle) + 0.06 * lift + 0.05 * y - 0.10 * q + 0.012 * math.sin(2 * math.pi * t / 1.6)
        f, flat, spot = {}, {}, {}
        for n in FEET:
            a, b, st, fp, up = self.b0[n], self.b1[n], True, 0.0, 0.0
            k = {"Left Arm": "left", "Right Arm": "right"}.get(n)
            p = a
            if k:                                             # the hind feet stay where they stand under the cover
                u = min(1.0, max(0.0, (t - T[k]) / T["step"]))
                e = (t - T[k] - T["step"]) / 0.40
                if 0 < e < 1:                                 # he settles on the foot that lands
                    dz -= 0.05 * math.sin(math.pi * e ** 0.5) * (1 - e)
                p = a + (b - a) * ss(u)
                up, fp, st = 0.30 * math.sin(math.pi * u) ** 1.2, -13 * math.sin(math.pi * u) * math.cos(math.pi * u * 0.8), not 0 < u < 1
            spot[n], flat[n] = p, st
            f[n] = (np.array([p[0], p[1], self.g(p) + up]), self.lean(p) @ rx(fp), 1.0)
        gz = {n: self.g(p) * SIZE for n, p in spot.items()}
        p0, r0 = tilt_of(gz, spot)
        z0 = sum(gz.values()) / 4 / SIZE
        R = rx(p0 + pitch) @ ry(r0 + ROLL_ * w)
        c = O + [0.05 * w, 0, dz + z0]
        chest = CHEST1 * fast(T["out"] + 0.10, T["out1"] + 0.15, t) + (1 - CHEST1) / 2 * (ramp(T["left"], T["left"] + T["step"], t) + ramp(T["right"], T["right"] + T["step"], t))
        # the head: low over the grass out of the opening, a little too far, then up and back on the neck
        go, up = fast(T["out"], T["out1"], t), ramp(T["up"], T["up1"], t)
        free = ramp(T["slide"] + 0.35, T["shake1"] + 0.2, t)      # when the cover is gone, the head sits where it always sits
        size = 0.93 + 0.07 * ramp(T["up"], T["up"] + 0.25, t)
        a = c + R @ (PIV["Head"] + HEAD_IN - O)               # inside, on the way to the opening
        yb = PIV["Head"][1] + 0.55
        low = CHIN - HEAD_LOW * size + max(self.g((0, yb)), self.g((0, yb + 1.0)))
        la = CHIN - HEAD_LOW * size + z0
        a = np.array([0, a[1], la + (a[2] - la) * (1 - ramp(T["rise"], T["pop"], t))])
        b = np.array([0, yb, low])
        sh = ramp(T["duck"], T["shake"], t) * (1 - ramp(T["shake1"] - 0.05, T["shake1"] + 0.25, t))
        H, fwd = head_turn(head)
        e = c + rx(p0 + pitch) @ ry(r0 + 0.35 * ROLL_ * w) @ (PIV["Head"] + [0, 0.22 * (1 - free) + 0.22 * y + AHEAD * sh + fwd * up, 0.02 - 0.06 * q] - O)
        p = a + (b - a) * go
        p = p + (e - p) * [0, ramp(0.25, 1.0, up), ramp(0, 0.85, up)]
        nod = -4 * (1 - up) * go + 7 * math.sin(math.pi * min(1, max(0, (t - T["up1"] + 0.12) / 0.50))) ** 2 + 8 * y + 7 * q      # a small nod when it is up
        for t0, t1 in self.talk:                                  # he speaks: the head goes along a little
            if t0 < t < t1:
                nod += 2.2 * math.sin(2 * math.pi * (t - t0) / 0.62) * ramp(t0, t0 + 0.2, t) * (1 - ramp(t1 - 0.2, t1, t))
        Q = rz(TURN * self.shake(t)) @ rx(nod + 0.25 * (p0 + pitch)) @ ry(-3.5 * math.sin(math.pi * ramp(T["up1"], T["up1"] + 0.6, t)))
        if any(head):
            k = up * (1 - sh)
            Q = Q @ head_turn([v * k for v in head])[0]
        J = pose((R, c), f, 1.0, chest=min(1, chest), headp=(p, Q, size), sag=CHEST_LOW * math.sin(math.pi * min(1, chest)) ** 0.7)
        return J, (R, c), flat

    def state(self, t, head=(0, 0, 0)):
        J, base, flat = self.duru(t, head)
        shell = lambda q: self.duru(q)[1]                        # noqa: E731
        T = self.T
        w = lambda p, Q, s: [self.world(p).tolist(), quat(self.Rz @ Q), list(map(float, s))]      # noqa: E731
        return dict(root=self.root, yaw=self.yaw, J=J, flat=flat, base=base, swell=1.0, hop=0.0,
                    pieces={k: w(*(self.P.plug if k in POP else self.P.clump)(k, t, shell)) for k in self.P.names}, drum=w(*self.drum(t, shell)),
                    sway=0.30 * (ring(t - T["pop"]) + ring(t - T["shake1"])) + 0.8 * self.shake(t - LATE), sway_plug=0.0, crust=ramp(T["slide"] - 0.02, T["slide"] + 0.35, t))

    def drum(self, t, shell):
        """on the cover; in the shake it hops up, the clumps go, it comes down on the shell"""
        R, c = shell(t)
        T, tops = self.T, drum_tops()
        up = lambda h: c + R @ np.array([0, 0, h])               # noqa: E731
        if t < T["hop"]:
            b = ramp(T["hop"] - 0.12, T["hop"], t)
            return up(tops[0]), R, (1 + 0.03 * b, 1 + 0.03 * b, 1 - 0.07 * b)
        if t < T["land"]:
            u = (t - T["hop"]) / (T["land"] - T["hop"])
            a, b = shell(T["hop"]), shell(T["land"])
            p0, p1 = a[1] + a[0] @ [0, 0, tops[0]], b[1] + b[0] @ [0, 0, tops[1]]
            z = p0[2] + (p1[2] - p0[2]) * u + 4 * HOP * u * (1 - u)
            Rm = a[0] if u < 0.5 else b[0]
            k = ss(abs(2 * u - 1))                              # leaves as the shell tilts, turns through level, lands as the shell tilts
            Rm = aim((0, 0, 1), np.array([0, 0, 1.0]) * (1 - k) + Rm[:, 2] * k)
            return np.array([*(p0 + (p1 - p0) * u)[:2], z]), Rm @ rx(7 * math.sin(2 * math.pi * u)) @ ry(6 * math.sin(math.pi * u)), (0.98, 0.98, 1.04)
        e = t - T["land"]
        b = 0.16 * math.sin(math.pi * min(1, e / 0.22)) if e < 0.22 else 0.0
        q = dip(e, 0.2) if e < 0.2 else 0
        return up(tops[1] + 0.005 + b), R, (1 + 0.04 * q, 1 + 0.04 * q, 1 - 0.08 * q)


class Pieces:
    """where every piece of the cover is, frame by frame; the same shapes that are drawn. All in the root frame"""

    def __init__(self, W):
        z = np.load(model_file("cover.npz"))
        self.W = W
        self.V = {k[:-2]: z[k].astype(float) for k in z.files if k.endswith(".v")}
        self.names = [n for n in self.V if n != "crust"]
        self.low = {}
        for n, (_, _, u, D_) in LAND.items():                  # how deep a clump may sink when it has slid d: it follows the shell
            v = self.V[n][::5]
            u = np.array(u) / np.linalg.norm(u)
            ds = np.linspace(0, D_, 41)
            al = []
            for d in ds:
                q = v[:, :2] + u * d
                top = RS.shell_top(q[:, 0], q[:, 1])
                on = top > -8
                al.append(float((v[on, 2] - top[on])[v[on, 2] > 0.20].min(initial=9.0)))
            al = np.minimum(np.array(al), 9.0) - 0.13
            self.low[n] = (ds, np.where(ds < 0.12, np.maximum(al, 0.0), al), u)

    def clump(self, n, t, shell):
        """-> place, turn, size"""
        R, c = shell(t)
        t0, D_, V = self.W.go[n], LAND[n][3], self.V[n]
        if t <= t0:
            return c, R, (1, 1, 1)
        slide, lift, late = LOW.get(n, (SLIDE, 0.17, 2))
        u = min(1.0, (t - t0) / slide)
        d = D_ * (1 - (1 - u) ** POWER)
        ds, al, dr = self.low[n]
        c0 = np.array([0, 0, O[2]])
        m = V.mean(0)
        end = m[:2] + dr * D_
        ground = -(c0[2] + V[:, 2].min()) - 0.05 + self.W.g(end)           # its foot a little in the grass
        fall = ground * min(1.0, max(0.0, (u - 0.12) / 0.70)) ** late
        allow = -float(np.interp(d, ds, np.minimum.accumulate(np.minimum(al, 8)[::-1])[::-1]))
        h = max(fall, min(0.0, allow)) + (lift * math.sin(math.pi * min(1, u / 0.35)) if u < 0.35 else 0)
        k = ramp(0.35, 0.95, u)                                    # near him it moves with the shell, then on its own
        cc = c * (1 - k) + c0 * k
        N = self.W.lean(end)
        Rk = np.linalg.svd(N * k + R * (1 - k))
        Rk = Rk[0] @ Rk[2]
        q = ramp(0.66, 1.18, (t - t0) / slide)                     # it crumbles into a low heap when it comes down
        s = (1 - 0.12 * q, 1 - 0.12 * q, 1 - 0.72 * q)
        p = cc + np.array([dr[0] * d, dr[1] * d, h + V[:, 2].min() * (1 - s[2])])
        p = p + [m[0] * (1 - s[0]), m[1] * (1 - s[1]), 0]
        f = np.array([m[0], m[1], V[:, 2].min()])                  # it lies down along the slope about its own foot
        p = p + k * (f - N @ f)
        q = ((V[::4] * s) @ Rk.T + p - c) @ R                       # he still shakes: the clump rides over the rolling shell, 0.05 clear of it
        top = RS.shell_top(q[:, 0], q[:, 1])
        on = (top > -8) & (q[:, 2] > 0.20)
        return p + [0, 0, max(0.0, float((top[on] + 0.05 - q[on, 2]).max(initial=0.0)))], Rk, s

    def plug(self, n, t, shell):
        R, c = shell(t)
        T = self.W.T
        w, goal, dur, high, turn = POP[n]
        t0 = T["pop"] + w
        k = ramp(T["rise"] + 0.1, T["pop"], t) * 0.03 * math.sin(2 * math.pi * (t - T["pop"]) / 0.09)               # it trembles before it goes
        if t <= t0:
            return c + R @ np.array([0, k + 0.02 * abs(k) / 0.03, 0]), R, (1, 1, 1)
        R0, c0 = shell(t0)
        m = self.V[n].mean(0)
        u = min(1.0, (t - t0) / dur)
        N = self.W.lean(goal)
        Q = np.linalg.svd(np.eye(3) * (1 - u) + N * u)
        Q = Q[0] @ Q[2] @ rz(turn * u) @ rx(TIP[n] * ramp(0.05, 1.0, u)) @ R0
        s = 1 - (0.52 * ramp(0.0, 0.55, u) if n == "plug_right" else 0)
        z1 = -((self.V[n][::3] - m) @ Q.T @ N)[:, 2].min() * s - 0.05 + self.W.g(goal)      # lying on the grass
        a = c0 + R0 @ m
        z = max(a[2] + (z1 - a[2]) * u + 4 * high * u * (1 - u), z1)
        b = (t - t0 - dur) / 0.22
        z += 0.10 * math.sin(math.pi * b) if 0 < b < 1 else 0
        e = 1 - (1 - u) ** 1.7
        p = np.array([a[0] + (goal[0] - a[0]) * e, a[1] + (goal[1] - a[1]) * (0.75 * e + 0.25 * u), z])
        return p - Q @ m * s, Q, (s, s, s)
