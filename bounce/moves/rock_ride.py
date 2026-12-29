"""FILM 4 "The Walking Rock" (2026-12-26): Sori and Pado on Duru's back, with the drum between them. Pure python + numpy + scipy.

Used by moves/rockplay.py (plan key "rock": {"riders": ...}); nothing else reads it.

The two sit on his left (Sori) and right (Pado), half turned to the drum in the middle. A seat hangs on the shell: hips, legs and drum move with
it as one piece, so nothing can slide; only the upper bodies, heads and arms move on top. The arms that work on the drum are solved on every frame
against the real skin of the hand and the drum. A hit: the stick's tip lies on the drum's skin; Pado's palms land on the near rim with the fingers
over the skin, as on a bongo (his thick little arms would cut the rim if the palm went down to the skin inside it).
Everything here is in the shell's frame (x to Duru's right, y the way he walks, z up), in Duru's units.
"""
import hashlib
import json
import math
import os
import sys
import tempfile

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

import rock_duru as D
from rock_duru import FEET, FPS, SIZE

import heights  # noqa: E402
import joints as JN  # noqa: E402
import rock_shell as RS  # noqa: E402

SKIN = os.path.join(D.HOME, "_skins")                          # sori.npz, pado.npz (studio/reviews/walking_rock/skin_dump.py)
HOOP, INNER, RIM_Z = 0.70, 0.56, 0.96                         # the drum: hoop with cord, inside of the hoop, hoop's top
HOLD, GRIP = 0.30, 165.0                                      # Sori's fist closes this far above the stick's end; its turn: core/propinfo.py drum_stick, grip_by sori
# at: the hips on the shell (x to his right, y forward). yaw: which way they face (+ = to the left), lean forward, roll to the right, head: turn, nod down, tilt.
# legs: how far each leg opens. press: how deep the soft thighs press in at most. goal: where a hand comes down on the drum (its middle = 0, 0), out: how far
# that place moves away from the friend's face while the hand is up. rest: an arm that does nothing (swing, raise, twist, elbow)
PADO = dict(goal={1: (0.33, 0.24), -1: (0.17, -0.36)}, out={1: (-0.28, -0.12), -1: (0.05, -0.15)}, legs=(30, 30), press=0.12, rest={1: (22, 20, -10, 30), -1: (20, 5, -4, 26)},
            arm0={1: (85, 25, 38, 30)})
SORI = dict(goal={1: (0.15, 0.06), -1: (-0.40, 0.33)}, out={1: (0.0, 0.0), -1: (0.0, 0.0)}, legs=(30, 30), press=0.12, rest={1: (20, 5, -4, 26), -1: (22, 20, -10, 30)})          # (the arms between the two lie closer in)
SEAT = {"shell": {"sori": dict(SORI, at=(-1.36, -0.88), yaw=-38, lean=0, roll=-6, head=(33, 4, -6)), "pado": dict(PADO, at=(1.58, -0.30), yaw=71, lean=-4, roll=4, head=(-36, -8, 6))},
        "cover": {"sori": dict(SORI, at=(-1.27, -1.07), yaw=-34, lean=-3, roll=-9.5, head=(31, 4, -3)), "pado": dict(PADO, at=(1.55, -0.50), yaw=63, lean=-2, roll=3, head=(-30, -8, 6))}}
# how high the stick's tip / the hand goes between two hits (VP, 2026-12-26)
UP = {("sori", 1): 0.50, ("sori", -1): 0.35, ("pado", 1): 0.36, ("pado", -1): 0.38}
BOW = dict(sori=5.0, pado=2.5)                                             # degrees the upper body bends to the drum on a hit
BOUNCE = 0.05                                                 # hips up after every footfall (they still press into the shell: press)


def eul_xyz(M):
    return [math.atan2(M[2, 1], M[2, 2]), -math.asin(max(-1, min(1, M[2, 0]))), math.atan2(M[1, 0], M[0, 0])]


def eul_xzy(M):
    """M = Ry Rz Rx (the engine's order for limbs)"""
    return [math.atan2(-M[1, 2], M[1, 1]), math.atan2(-M[2, 0], M[0, 0]), math.asin(max(-1, min(1, M[1, 0])))]


def limb(side, swing, raise_, twist):
    """the engine's limb channels -> matrix; side -1 = left"""
    return D.ry(-side * raise_) @ D.rz(side * twist) @ D.rx(swing)


def drum_top(r):
    """height of the drum over its foot at the distance r from its middle: skin inside, hoop outside"""
    skin = np.interp(r, [0, 0.12, 0.24, 0.38, 0.52, 0.56], [0.856, 0.858, 0.863, 0.873, 0.885, 0.897])
    return np.where(r < INNER, skin, np.where(r < HOOP, RIM_Z, -9.0))


class Ground:
    """what they sit on, in the shell's frame"""

    def __init__(self, kind):
        self.kind = kind
        if kind == "cover":
            z = np.load(D.model_file("cover.npz"))
            v = np.concatenate([z[k][:int(z[k[:-2] + ".outer"])] for k in z.files if k.endswith(".v") and k != "crust.v"])
            v = v[v[:, 2] > 0.9]
            self.f = LinearNDInterpolator(v[::3, :2], v[::3, 2], fill_value=-9.0)
        self.drum = D.drum_tops()[0 if kind == "cover" else 1] + (0 if kind == "cover" else 0.005)

    def top(self, x, y):
        return self.f(x, y) if self.kind == "cover" else RS.shell_top(np.asarray(x), np.asarray(y))


class Body:
    """a friend's skin with elbows, knees and ankles, as blender/kids_joints.py makes them"""

    def __init__(self, who):
        z = np.load(os.path.join(SKIN, who + ".npz"))
        self.who, self.k = who, heights.size_of(who)
        av = JN.avatar_data(who)
        self.piv = {k: np.array(v, float) for k, v in av["pivots"].items()}
        self.geo = JN.geometry(av)
        self.fist = np.array(av["fist"], float)
        g = [str(x) for x in z["body.g"]]
        w = z["body.w"]
        self.p = z["body.v"].astype(float)                     # every 4th point of the skin: dense enough (0.03)
        self.part = np.array(g)[w.argmax(1)]
        h = self.p[self.part == "Head"][::2] - self.piv["Head"]
        h = h[(h[:, 2] < 1.6)]
        self.face = cKDTree(h)
        n = h - [0, 0.05, 0.95]
        self.out = n / np.linalg.norm(n, axis=1)[:, None]
        self.W = {}
        for i, nm in enumerate(g):
            a = w[:, i].astype(float)
            if nm not in self.geo:
                self.W[nm] = a
                continue
            s = self.geo[nm]
            q = self.p - np.array(s["piv"])
            m = np.array(s["mid"])
            u = (q - m) @ np.array(s["axis"]) if s["kind"] == "arm" else m[2] - q[:, 2]
            sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))      # noqa: E731
            t = sm((u + s["band"]) / (2 * s["band"]))
            tf = 0 * t
            if s["end"] is not None:
                e = s["end"]
                tf = sm((e[2] + 0.22 * np.clip(q[:, 1] - e[1], 0, None) - q[:, 2] + 0.07) / 0.14)
            self.W[nm], self.W[nm + ".lo"], self.W[nm + ".ft"] = a * (1 - t), a * t * (1 - tf), a * t * tf
        # the stick, as the renderer hangs it into the right fist (blender_render._hand_item, core/propinfo.py): a point z up the stick
        self.grip = GRIP

    def stick(self, z):
        return self.fist + [0, 0, 0.011 / self.k] + D.rx(-self.grip) @ np.array([0, 0, (z - HOLD) / self.k])

    def limb_pt(self, nm, q, L, bend=0.0, foot=0.0, lo=True, ft=False):
        """points q (body at rest) carried by a limb -> in the torso's frame (from the torso joint)"""
        s = self.geo[nm]
        q = np.atleast_2d(q) - np.array(s["piv"])
        if ft and foot:
            e = np.array(s["end"])
            q = e + (q - e) @ D.rx(-foot).T
        if lo and bend:
            m = np.array(s["mid"])
            q = m + (q - m) @ D.rx(bend if s["kind"] == "arm" else -bend).T
        return q @ np.asarray(L).T + self.piv[nm] - self.piv["Torso"]

    def skin(self, T, L, bend, H, sel=slice(None)):
        """-> points in the body's own frame (feet at 0)"""
        p = self.p[sel]
        o = np.zeros_like(p)
        o += self.W["Torso"][sel][:, None] * (p - self.piv["Torso"])
        o += self.W["Head"][sel][:, None] * ((p - self.piv["Head"]) @ H.T + self.piv["Head"] - self.piv["Torso"])
        for nm in FEET:
            b, f = bend.get(nm, 0.0), bend.get(nm.replace("Leg", "Foot"), 0.0) if "Leg" in nm else 0.0
            for sfx, lo, ft in (("", False, False), (".lo", True, False), (".ft", True, True)):
                w = self.W[nm + sfx][sel]
                if w.any():
                    o += w[:, None] * self.limb_pt(nm, p, L[nm], b, f, lo, ft)
        return o @ T.T + self.piv["Torso"]


class Rider:
    """one friend on one seat; everything in the shell's frame"""

    def __init__(self, who, G, seat=None, body=None):
        self.b, self.G, s = body or Body(who), G, seat or SEAT[G.kind][who]
        self.s, b = s, self.b
        self.kk = b.k / SIZE
        self.Y = D.rz(s["yaw"])
        self.T0 = D.ry(s.get("roll", 0)) @ D.rx(-s["lean"])
        self.hip = np.array([0, 0, 0.8])
        self.lift = self.dz = 0.0                              # the hips' bounce; how high the drum is held over its place
        rest = {n: np.eye(3) for n in FEET}
        # down until the seat touches
        self.bottom = np.where((b.part == "Torso") & (np.hypot(b.p[:, 0], b.p[:, 1]) < 0.55) & (b.p[:, 2] < 1.1))[0]
        self.org = np.array([*s["at"], 0.0])                   # the hips' place
        v = self.place(b.skin(self.T0, rest, {}, np.eye(3), self.bottom), self.T0)
        self.org[2] -= float((v[:, 2] - G.top(v[:, 0], v[:, 1])).min()) + 0.05
        # the legs: opened, laid down on the shell, knees a little bent. The hill rises under the thighs: up again until nothing presses in more than `press`
        self.L, self.bend = {}, {}
        legs = np.where(np.isin(b.part, ("Left Leg", "Right Leg")))[0]
        for _ in range(3):
            for i, nm in enumerate(("Left Leg", "Right Leg")):
                self.L[nm], self.bend[nm] = self.lay(nm, 1 if i else -1, s["legs"][i], rest)
                self.bend[nm.replace("Leg", "Foot")] = 0.0
            q = self.place(b.skin(self.T0, dict(rest, **self.L), self.bend, np.eye(3), legs), self.T0)
            v = self.place(b.skin(self.T0, rest, {}, np.eye(3), self.bottom), self.T0)
            low = min(float((p[:, 2] - G.top(p[:, 0], p[:, 1])).min()) for p in (q, v))
            self.org[2] += -s["press"] - low
        self.press = float((v[:, 2] - G.top(v[:, 0], v[:, 1])).min()) - s["press"] - low
        self.arm0 = {k: np.array((s.get("arm0") or {}).get(k, (70.0, 12.0, 15.0, 35.0)), float) for k in (-1, 1)}      # what the arm likes when nothing else decides
        self.hand = {}
        for side, nm in ((-1, "Left Arm"), (1, "Right Arm")):
            sel = np.where(b.part == nm)[0]
            self.hand[side] = sel[b.p[sel, 2] < 1.42], sel[(b.p[sel, 2] < 2.05)][::3]

    def lay(self, nm, side, open_, rest):
        """the leg's turn and the bend of the knee so that it lies on the shell: calf and foot touch, the soft thigh presses in a little"""
        b, G = self.b, self.G
        sel = np.where((b.part == nm) & (b.p[:, 2] < 0.85))[0]
        z = b.p[sel, 2]
        press = np.where(z < 0.70, 0.02, 0.09)

        def gaps(sw, kn):
            q = self.place(b.skin(self.T0, dict(rest, **{nm: limb(side, sw, 0, -open_)}), {nm: kn}, np.eye(3), sel), self.T0)
            g = q[:, 2] - G.top(q[:, 0], q[:, 1]) + press
            return float(g[z > 0.36].min()), float(g[z < 0.32].min())
        k0, k1 = 0.0, 55.0
        for _ in range(9):
            kn = (k0 + k1) / 2
            a, c = 40.0, 135.0                                 # higher swing = higher foot
            for _ in range(13):
                m = (a + c) / 2
                a, c = (m, c) if min(gaps(m, kn)) < 0 else (a, m)
            th, ft = gaps(c, kn)
            k0, k1 = (kn, k1) if ft > th + 0.002 else (k0, kn)    # the foot is in the air: bend the knee
        return limb(side, c, 0, -open_), kn

    def place(self, p, T):
        """body frame (turned by T about the torso joint) -> shell frame, so that the hips lie at self.org"""
        h = T @ (self.hip - self.b.piv["Torso"]) + self.b.piv["Torso"]
        return (np.asarray(p) - h) * self.kk @ self.Y.T + self.org + [0, 0, self.lift]

    def arm_pts(self, side, x, T, q):
        nm = "Right Arm" if side > 0 else "Left Arm"
        return self.place(self.b.limb_pt(nm, q, limb(side, x[0], x[1], x[2]), x[3]) @ T.T + self.b.piv["Torso"], T)

    def solve(self, side, T, goal, high, x0, stick=False, near=False, H=None, also=()):
        """arm channels that bring the lowest point of the hand (or the stick's tip) to goal (x, y) at `high` over the drum's skin"""
        b, hz = self.b, self.G.drum + self.dz
        tip = b.stick(np.array(1.18)) if stick else None
        hd, arm = self.hand[side]
        ph, pa = b.p[hd][::3], b.p[arm]
        mid = np.array([side * b.fist[0], b.fist[1], b.fist[2] + 0.22])
        sts = np.array([b.stick(z) for z in np.linspace(0.35, 1.08, 8)]) if stick else None
        base = self.arm0[side]
        hc = b.piv["Head"] - b.piv["Torso"]
        Hh = np.eye(3) if H is None else H

        def face(x):                                           # the arm stays out of the friend's own face and chin
            q = b.limb_pt("Right Arm" if side > 0 else "Left Arm", np.concatenate([ph, pa]), limb(side, *x[:3]), x[3]) - hc
            q = q @ Hh
            _, i = b.face.query(q)
            return np.clip(((b.face.data[i] - q) * b.out[i]).sum(1) + 0.03, 0, None)

        def res(x):
            if stick:
                q = self.arm_pts(side, x, T, tip)[0]
                r = [4 * (q[0] - goal[0]), 4 * (q[1] - goal[1]), 12 * (q[2] - 0.112 / SIZE - hz - float(drum_top(np.hypot(*goal))) - high)]
                a = self.arm_pts(side, x, T, np.concatenate([pa, sts]))
                m = np.r_[np.full(len(pa), 0.02), np.full(len(sts), 0.083)]
            else:
                q = self.arm_pts(side, x, T, mid)[0]
                a = self.arm_pts(side, x, T, np.concatenate([ph, pa]))
                h = a[:len(ph)]
                d = np.hypot(h[:, 0], h[:, 1])
                lo = (h[:, 2] - hz - drum_top(d))[d < HOOP]
                r = [0.8 * (q[0] - goal[0]), 0.8 * (q[1] - goal[1]), 12 * ((lo.min() if len(lo) else 1.0) - high - 0.003)]
                a, m = a[len(ph):], np.full(len(pa), 0.012 if high > 0.1 else 0.006)
            d = np.hypot(a[:, 0], a[:, 1])
            pen = np.clip(hz + drum_top(d) + m - a[:, 2], 0, None) * (a[:, 2] > hz)
            r += [6 * pen.max(), 1.5 * np.sqrt((pen ** 2).sum())]
            f = face(x)
            r += [14 * f.max(), 3 * np.sqrt((f ** 2).sum())]           # his face matters more than the last bit of height
            return np.array(r + list(np.array([0.002, 0.005, 0.003, 0.002]) * (x - base)))
        lo_, hi_ = np.array([-20, -10, -70, 0.0]), np.array([125, 75, 70, 115.0])
        best = None
        for x in ([x0] if near else [*also, x0, tuple(base), (60, 10, 20, 40), (80, 30, 0, 60), (50, 40, 45, 30)]):
            sc = np.array([30.0, 30, 30, 30])
            o = least_squares(lambda y: res(y * sc), np.clip(x, lo_ + 0.1, hi_ - 0.1) / sc, bounds=(lo_ / sc, hi_ / sc), diff_step=1e-3, max_nfev=40)
            if best is None or o.cost < best.cost - 1e-4:
                best = o
        if near and best.cost > 2e-3:                             # caught in a corner: once more from the arm's own place
            return self.solve(side, T, goal, high, base, stick=stick, near=False, H=H, also=[x0 + np.array(q, float) for q in ((0, 0, 0, 0), (0, 12, 0, 0), (0, 0, 22, 0), (0, 0, -22, 0), (8, 0, 0, 20), (-8, 8, 0, 20))])
        return best.x * sc, best.fun

    def state(self, T, H, arms, legs_T=None):
        """-> engine state in the shell's frame: T = the torso's turn (seat frame), the legs stay on the shell"""
        L = {n: T.T @ self.T0 @ self.L[n] for n in self.L}      # the upper body sways, the legs do not
        L["Left Arm"], L["Right Arm"] = limb(-1, *arms[-1][:3]), limb(1, *arms[1][:3])
        bend = dict(self.bend, **{"Left Arm": float(arms[-1][3]), "Right Arm": float(arms[1][3])})
        return L, bend, H

    def world(self, root, yaw, R, c, T, H, arms):
        """-> the renderer's actor: place, yaw, joints, bends"""
        L, bend, H = self.state(T, H, arms)
        Wd = D.rz(math.degrees(yaw)) @ R @ self.Y @ T          # the torso in the world
        hip = np.asarray(root) + D.rz(math.degrees(yaw)) @ (c + R @ (self.org + [0, 0, self.lift])) * SIZE
        ya = math.atan2(-Wd[0, 1], Wd[1, 1])
        Tw = D.rz(-math.degrees(ya)) @ Wd
        pt = self.b.piv["Torso"]
        loc = hip - D.rz(math.degrees(ya)) @ (pt + Tw @ (self.hip - pt)) * self.b.k
        J = {n: eul_xzy(L[n]) for n in L}
        J.update(Torso=eul_xyz(Tw), Head=eul_xyz(H))
        return dict(loc=loc.tolist(), yaw=ya, joints={k: list(map(float, v)) for k, v in J.items()}, bend=bend, vis=True)




# ------------------------------------------------------------------ a beat with riders

def beat(t, hits, high):
    """height of a hand over the skin: 0 exactly on every hit; quickly up, a moment there, quickly down; after the last hit it waits lower"""
    if t <= hits[0]:
        u = 1 - min(1, (hits[0] - t) / 0.16)
        return high * (1 - u * u)
    if t >= hits[-1]:
        return 0.6 * high * D.ss(min(1, (t - hits[-1]) / 0.25))
    a = max(h for h in hits if h <= t + 1e-6)
    b = min([h for h in hits if h > t + 1e-6])
    u = (t - a) / (b - a)
    return high * math.sin(math.pi * u) ** 0.75 if 0 < u < 1 else 0.0


_BODY = {}


class Ride:
    """act: the Rock or Wake they sit on. friends {name: dict(avatar, right [t..], left [t..], arms "rest" | "drum" | "hold" | "free", seat {..})}.
    right / left: the hits of that hand (video time). "hold": both hands on the hoop while the drum is set down (Rock drum set_down), then rest.
    taps [t..] with "hold": both hands go up and pat the hoop at these times, then rest.
    "free": the arms come from the friend's own channels (pose, wave ...).
    Also per friend: tip 0..1.5 (the body tips with the rock instead of staying upright), back (degrees the chest may lean back, usual 6),
    nod (degrees the head may bow, usual 12), drop [t, height] (comes down onto the seat at t), hops [[t, height, seconds]] (knocked up off the seat). T0: the beat's first frame in the video, n: how many frames"""

    def __init__(self, act, friends, T0, n):
        self.act, self.T0, self.n = act, T0, n
        self.G = Ground("shell" if act.awake else "cover")
        self.f, self.r = friends, {}
        for w, c in friends.items():
            av = c["avatar"]
            if av not in _BODY:
                _BODY[av] = Body(av)
            self.r[w] = Rider(av, self.G, dict(SEAT[self.G.kind][av], **(c.get("seat") or {})), _BODY[av])
        self._tilt, self._arms, self.stat = {}, {}, {}

    def base(self, t):
        s = self.act.state(t)
        return s["root"], s["yaw"], s["base"], s["hop"]

    def tilt(self, k):
        if k not in self._tilt:
            R, c = self.base(k / FPS)[2]
            self._tilt[k] = np.array([math.degrees(math.atan2(-R[2, 0], R[2, 2])), math.degrees(math.atan2(R[2, 1], R[1, 1])), c[0] / 0.075])
        return self._tilt[k]

    def tilt_at(self, x):
        k = math.floor(x)
        return self.tilt(k) + (self.tilt(k + 1) - self.tilt(k)) * (x - k) if x > k else self.tilt(k)

    def body(self, w, t, head=(0, 0, 0), torso=(0, 0)):
        """t = video time -> the upper body's turn (seat frame), the head's turn, the hips' bounce. head (turn left, nod down, tilt) and torso (pitch, roll)
        in degrees come on top: what the plan's look, pose or acting asks for"""
        r = self.r[w]
        s = r.s
        x = t * FPS
        k0 = math.floor(x)
        now = self.tilt_at(x)
        slow = sum(self.tilt(k0 + j) for j in range(-7, 8)) / 15.0
        lag = {"sori": 2.0, "pado": 3.0}.get(r.b.who, 2.5)      # frames: the bodies come a little later than the shell, not both at once
        q = self.tilt_at(x - lag)
        own = self.f[w]
        roll = (float(own.get("tip", 0.0)) - 0.55) * (now[0] - slow[0]) + 0.35 * (q[0] - slow[0]) + 2.6 * np.clip(q[2], -1.2, 1.2)
        pitch = -0.55 * (now[1] - slow[1]) + 0.35 * (q[1] - slow[1])
        S = D.ry(roll) @ D.rx(pitch + 0.5 * math.sin(2 * math.pi * t / 1.7 + (r.b.who == "pado")))
        hits = [h for sd in ("right", "left") for h in self.f[w].get(sd) or ()]
        bow = max([math.exp(-((t - h) / 0.075) ** 2) for h in hits], default=0.0)      # the body goes down with the hit
        late = lag / FPS - 0.04
        knock = max([D.dip(t - b - late, 0.36) for b in self.act.lands] or [0.0])      # a footfall: a small bounce, the head nods after it
        after = max([D.dip(t - b - late - 0.07, 0.40) for b in self.act.lands] or [0.0])
        lean = twist = 0.0
        side = 3 if len(self.r) > 1 else 6                         # two on the rock: they do not lean into each other
        if self.f[w].get("arms") == "hold":                        # both hands on the drum: the body goes with them, then sits up again
            k = 1 - D.ss((t - self.let_go(w) - 0.12) / 0.45)
            lean, twist = (k * v for v in HOLD_BOW[r.b.who])
        T = r.Y.T @ S @ r.Y @ D.rz(twist) @ D.rx(-lean) @ D.rx(-BOW[r.b.who] * bow - (2.0 if r.b.who == "sori" else 1.0) * knock - max(-float(own.get("back", 6)), min(10, torso[0]))) @ D.ry(max(-side, min(side, torso[1]))) @ r.T0
        h = s["head"]
        hi = (10, 1, 4) if r.b.who == "pado" and hits else (20, 12, 8)          # Pado plays right under his chin: his head has less room
        hi = (hi[0], float(own.get("nod", hi[1])), hi[2])
        nod = h[1] - 0.6 * lean + 0.6 * BOW[r.b.who] * bow + (5.0 if r.b.who == "sori" else 3.0) * after + max(-10, min(hi[1], head[1]))
        H = D.rz(h[0] + max(-hi[0], min(hi[0], head[0]))) @ D.rx(-nod) @ D.ry(h[2] + max(-hi[2], min(hi[2], head[2])) - 0.5 * float((r.Y.T @ np.array([pitch, roll, 0]))[1]))
        up = max([math.sin(math.pi * min(1, max(0, (t - b - 0.02) / 0.16))) for b in self.act.lands] or [0.0])
        return T, H, BOUNCE * up

    def let_go(self, w):
        """when both hands leave the drum: it stands, or they have tapped it for the last time"""
        return self.f[w]["taps"][-1] + 0.06 if self.f[w].get("taps") else self.act.drum_["set_down"][2]

    def goals(self, w, t, hop):
        """{side: (goal, high, stick)} for the arms that work now, {side: 0..1 how far the arm has gone to rest}"""
        c, s, av = self.f[w], self.r[w].s, self.r[w].b.who
        out, rest = {}, {}
        mode = c.get("arms") or ("drum" if c.get("right") or c.get("left") else "rest")
        for side, key in ((1, "right"), (-1, "left")):
            if mode == "drum" and c.get(key):
                hi = UP[av, side]
                h = beat(t, c[key], hi)
                k = min(1.0, h / hi)
                out[side] = (tuple(np.array(s["goal"][side]) + k * np.array(s["out"][side])), h + 1.1 * hop, av == "sori" and side == 1)
            elif mode == "hold":
                out[side] = (HOLDS[av][side], beat(t, c["taps"], 0.34 if av == "sori" else 0.55) if c.get("taps") and t < c["taps"][-1] else 0.0, False)
                rest[side] = D.ss((t - self.let_go(w) - (0.12 if av == "sori" else 0.27)) / 0.45)       # one after the other: the hands do not meet
        return out, rest

    def solve(self, look):
        """the arms of every frame of the beat; look(w, i) -> (head, torso) offsets. Kept on disk: the same beat is not worked out twice"""
        import inspect
        plan = []
        for i in range(self.n):
            t = self.T0 + i / FPS
            hop = self.base(t)[3]
            row = {}
            for w in self.f:
                T, H, up = self.body(w, t, *look(w, i))
                g, rest = self.goals(w, t, hop)
                sd = getattr(self.act, "drum_", {}).get("set_down") if any(self.f[q].get("arms") == "hold" for q in self.f) else None
                dz = sd[3] * (1 - D.ramp(sd[1], sd[2], t)) if sd else 0.0
                row[w] = (T, H, up, dz, g, rest)
            plan.append(row)
        for w, r in self.r.items():
            if not any(row[w][4] for row in plan):
                continue
            key = hashlib.md5(json.dumps([[np.round(T, 6).tolist(), np.round(H, 6).tolist(), round(up, 6), round(dz, 6), sorted((k, np.round(v[0], 6).tolist(), round(v[1], 6), v[2]) for k, v in g.items())]
                                          for T, H, up, dz, g, _ in (row[w] for row in plan)]).encode() + repr(sorted(r.s.items(), key=str)).encode()
                              + self.G.kind.encode() + inspect.getsource(Rider).encode()).hexdigest()
            d = os.path.join(tempfile.gettempdir(), "rock_arms")
            os.makedirs(d, exist_ok=True)
            fn = os.path.join(d, key + ".npz")
            if os.path.exists(fn):
                z = np.load(fn)
                self._arms[w], self.stat[w] = {int(k[1:]): z[k] for k in z.files if k[0] == "a"}, {int(k[1:]): z[k] for k in z.files if k[0] == "s"}
                continue
            arms, stat = {}, {}
            for side in plan[0][w][4]:
                x, A, st = r.arm0[side].copy(), [], []
                for i, row in enumerate(plan):
                    T, H, r.lift, r.dz, g, rest = row[w]
                    goal, high, stick = g[side]
                    if self.f[w].get("sit") and i < self.f[w]["sit"][0] * FPS - 1:      # not on his seat yet
                        A.append(x)
                        st.append((high, 0.0, 0.0, 0.0))
                        continue
                    if rest.get(side, 0) <= 0 or not A:              # (letting go: it stays where it was and blends to rest)
                        x, f = r.solve(side, T, goal, high, x, stick=stick, near=i > 0 and not self.f[w].get("sit"), H=H)
                    A.append(x)
                    st.append((high, f[2] / 12, f[3] / 6, f[5] / 14))      # wanted height, miss, deepest in the drum, deepest in the face
                arms[side], stat[side] = np.array(A), np.array(st)
            r.lift = r.dz = 0.0
            np.savez_compressed(fn + ".tmp.npz", **{"a%d" % k: v for k, v in arms.items()}, **{"s%d" % k: v for k, v in stat.items()})
            os.replace(fn + ".tmp.npz", fn)
            self._arms[w], self.stat[w] = arms, stat

    def arms(self, w, t):
        """-> {side: (swing, raise, twist, elbow)}: worked out (after solve), or the resting arm"""
        r, out = self.r[w], {}
        _, rest = self.goals(w, t, 0.0)
        for side in (1, -1):
            lazy = np.array(r.s["rest"][side], float) + [1.5 * math.sin(2 * math.pi * t / 1.7 + side), 0, 0, 0]
            a = self._arms.get(w, {}).get(side)
            if a is None:
                out[side] = lazy
                continue
            x = min(len(a) - 1.0, max(0.0, (t - self.T0) * FPS))
            k = min(len(a) - 2, int(x)) if len(a) > 1 else 0
            v = a[k] + (a[min(k + 1, len(a) - 1)] - a[k]) * (x - k)
            q = rest.get(side, 0.0)
            out[side] = v * (1 - q) + lazy * q + 4 * q * (1 - q) * np.array(LET_GO.get((r.b.who, side), LET_GO[None]))
        return out

    def air(self, w, T):
        """how high over the seat he is: the end of a jump onto it, or knocked up by the rock"""
        c, z = self.f[w], 0.0
        if c.get("drop"):
            tl, h = c["drop"]
            z += h * (1 - max(0.0, 1 - (tl - T) / 0.30) ** 2) if T < tl else 0.0
        for t, h, d in c.get("hops") or ():
            u = (T - t) / d
            z += 4 * h * u * (1 - u) if 0 < u < 1 else 0.0
        return z

    def hits_at(self, w, t):
        """names of the hands that touch the drum on this frame (for the measuring tool)"""
        return ["%s %s" % (w, sd) for sd in ("right", "left") if self.f[w].get(sd) and any(abs(h - t) < 1e-3 for h in self.f[w][sd])]

    def actor(self, w, t, head=(0, 0, 0), torso=(0, 0), arms=None):
        """-> place, yaw, joints, bends of the friend at the video time t, as the renderer takes them"""
        root, yaw, (R, c), _ = self.base(t)
        T, H, up = self.body(w, t, head, torso)
        r = self.r[w]
        r.lift = up
        a = r.world(root, yaw, R, c, T, H, arms or self.arms(w, t))
        r.lift = 0.0
        a["loc"][2] += self.air(w, t)
        return a


LET_GO = {None: (8.0, 0.0, 0.0, 30.0), ("pado", -1): (-10.0, -8.0, 10.0, 50.0)}                           # letting go: up and back to the body, then down (not through the drum)
HOLD_BOW = {"sori": (10, -14), "pado": (4, 0)}                # degrees: forward, + = turned to the left
HOLDS = {"sori": {1: (-0.25, -0.58), -1: (-0.62, -0.10)}, "pado": {1: (0.30, 0.50), -1: (0.60, 0.04)}}      # setting it down: hands on the near half of the hoop
