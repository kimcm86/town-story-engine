"""Sori and Pado on Duru's back, with the drum between them. Pure python + numpy + scipy.

    python3 ride4.py <cover|shell> <side|back|front> <out.json>      cover = lines 1 and 3 (he sleeps, then the first wiggle), shell = line 19 (he walks)

The two sit on his left (Sori) and right (Pado), half turned to the drum in the middle. A seat hangs on the shell: hips, legs and drum move with
it as one piece, so nothing can slide; only the upper bodies, heads and arms move on top. The arms are solved on every frame against the real skin of
the hand and the drum. A hit: the stick's tip lies on the drum's skin; Pado's palms land on the near rim with the fingers over the skin, as on a bongo
(his thick little arms would cut the rim if the palm went down to the skin inside it).
KIDS_SKIN = the folder with sori.npz and pado.npz (skin_dump.py).
"""
import json
import math
import os
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

import duru4 as D
import rockrig as RR
from duru4 import FEET, FPS, SIZE

sys.path[:0] = [os.path.join(D.ROOT, "tools"), os.path.join(D.ROOT, "blender")]
import heights  # noqa: E402
import joints as JN  # noqa: E402
import rock_shell as RS  # noqa: E402

SKIN = os.environ.get("KIDS_SKIN", "/tmp/claude-0/s/391583893702/scratchpad/rock")
DK = 0.97                                                     # the drum's size in studs; / SIZE = 1.0 in the shell's frame
HOOP, INNER, RIM_Z = 0.70, 0.56, 0.96                         # the drum: hoop with cord, inside of the hoop, hoop's top
HOLD = 0.30                                                   # Sori's fist closes this far above the stick's end
GRIP = 165.0                                                  # and this is its turn in the fist: core/propinfo.py drum_stick, grip_by sori
PADO = dict(sides=(1, -1), goal={1: (0.33, 0.24), -1: (0.17, -0.36)}, legs=(30, 30), press=0.12)
SORI = dict(sides=(1,), goal={1: (0.15, 0.06)}, legs=(30, 30), press=0.12, rest=(22, 20, -10, 30))
# at: the hips on the shell (x to his right, y forward). yaw: which way they face (+ = to the left), lean forward, roll to the right, head: turn, nod down, tilt.
# legs: how far each leg opens. press: how deep the soft thighs press in at most. goal: where the hands come down, in the drum's middle = (0, 0)
SEAT = {"shell": {"sori": dict(SORI, at=(-1.36, -0.88), yaw=-38, lean=0, roll=-6, head=(16, 4, -6)), "pado": dict(PADO, at=(1.58, -0.30), yaw=71, lean=-2, roll=4, head=(-36, -5, 6))},
        "cover": {"sori": dict(SORI, at=(-1.27, -1.07), yaw=-34, lean=-3, roll=-9.5, head=(14, 4, -3)), "pado": dict(PADO, at=(1.55, -0.50), yaw=63, lean=0, roll=3, head=(-30, -5, 6))}}


def eul_xyz(M):
    return [math.atan2(M[2, 1], M[2, 2]), -math.asin(max(-1, min(1, M[2, 0]))), math.atan2(M[1, 0], M[0, 0])]


def eul_xzy(M):
    """M = Ry Rz Rx (the engine's order for limbs)"""
    return [math.atan2(-M[1, 2], M[1, 1]), math.atan2(-M[2, 0], M[0, 0]), math.asin(max(-1, min(1, M[1, 0])))]


def limb(side, swing, raise_, twist):
    """the engine's limb channels -> matrix; side -1 = left"""
    return RR.ry(-side * raise_) @ RR.rz(side * twist) @ RR.rx(swing)


def drum_top(r):
    """height of the drum over its foot at the distance r from its middle: skin inside, hoop outside"""
    skin = np.interp(r, [0, 0.12, 0.24, 0.38, 0.52, 0.56], [0.856, 0.858, 0.863, 0.873, 0.885, 0.897])
    return np.where(r < INNER, skin, np.where(r < HOOP, RIM_Z, -9.0))


class Ground:
    """what they sit on, in the shell's frame"""

    def __init__(self, kind):
        self.kind = kind
        if kind == "cover":
            z = np.load(os.path.join(os.environ["KIDS_AVATARS"], "duru_rock", "cover.npz"))
            v = np.concatenate([z[k][:int(z[k[:-2] + ".outer"])] for k in z.files if k.endswith(".v") and k != "crust.v"])
            v = v[v[:, 2] > 0.9]
            self.f = LinearNDInterpolator(v[::3, :2], v[::3, 2], fill_value=-9.0)
        self.drum = D.drum_at()[0 if kind == "cover" else 1] + (0 if kind == "cover" else 0.005)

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
        st = 4                                                 # every 4th point is dense enough (0.03)
        self.p = z["body.v"][::st].astype(float)
        self.part = np.array(g)[w[::st].argmax(1)]
        h = self.p[self.part == "Head"][::2] - self.piv["Head"]
        h = h[(h[:, 2] < 1.6)]
        self.face = cKDTree(h)
        n = h - [0, 0.05, 0.95]
        self.out = n / np.linalg.norm(n, axis=1)[:, None]
        self.W = {}
        for i, nm in enumerate(g):
            a = w[::st, i].astype(float)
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
        return self.fist + [0, 0, 0.011 / self.k] + RR.rx(-self.grip) @ np.array([0, 0, (z - HOLD) / self.k])

    def limb_pt(self, nm, q, L, bend=0.0, foot=0.0, lo=True, ft=False):
        """points q (body at rest) carried by a limb -> in the torso's frame (from the torso joint)"""
        s = self.geo[nm]
        q = np.atleast_2d(q) - np.array(s["piv"])
        if ft and foot:
            e = np.array(s["end"])
            q = e + (q - e) @ RR.rx(-foot).T
        if lo and bend:
            m = np.array(s["mid"])
            q = m + (q - m) @ RR.rx(bend if s["kind"] == "arm" else -bend).T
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
        self.Y = RR.rz(s["yaw"])
        self.T0 = RR.ry(s.get("roll", 0)) @ RR.rx(-s["lean"])
        self.hip = np.array([0, 0, 0.8])
        self.x0 = 0.0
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
        self.arm0 = {-1: np.array([70.0, 12.0, 15.0, 35.0]), 1: np.array([70.0, 12.0, 15.0, 35.0])}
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
        return (np.asarray(p) - h) * self.kk @ self.Y.T + self.org

    def arm_pts(self, side, x, T, q):
        nm = "Right Arm" if side > 0 else "Left Arm"
        return self.place(self.b.limb_pt(nm, q, limb(side, x[0], x[1], x[2]), x[3]) @ T.T + self.b.piv["Torso"], T)

    def solve(self, side, T, goal, high, x0, stick=False, near=False, H=None):
        """arm channels that bring the lowest point of the hand (or the stick's tip) to goal (x, y) at `high` over the drum's skin"""
        b, hz = self.b, self.G.drum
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
            r += [6 * f.max(), 1.5 * np.sqrt((f ** 2).sum())]
            return np.array(r + list(np.array([0.002, 0.005, 0.003, 0.002]) * (x - base)))
        lo_, hi_ = np.array([-20, -10, -70, 0.0]), np.array([125, 75, 70, 115.0])
        best = None
        for x in ([x0] if near else [x0, (60, 10, 20, 40), (80, 30, 0, 60), (50, 40, 45, 30)]):
            sc = np.array([30.0, 30, 30, 30])
            o = least_squares(lambda y: res(y * sc), np.clip(x, lo_ + 0.1, hi_ - 0.1) / sc, bounds=(lo_ / sc, hi_ / sc), diff_step=1e-3, max_nfev=40)
            if best is None or o.cost < best.cost - 1e-4:
                best = o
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
        Wd = RR.rz(math.degrees(yaw)) @ R @ self.Y @ T          # the torso in the world
        hip = np.asarray(root) + RR.rz(math.degrees(yaw)) @ (c + R @ self.org) * SIZE
        ya = math.atan2(-Wd[0, 1], Wd[1, 1])
        Tw = RR.rz(-math.degrees(ya)) @ Wd
        pt = self.b.piv["Torso"]
        loc = hip - RR.rz(math.degrees(ya)) @ (pt + Tw @ (self.hip - pt)) * self.b.k
        J = {n: eul_xzy(L[n]) for n in L}
        J.update(Torso=eul_xyz(Tw), Head=eul_xyz(H))
        return dict(loc=loc.tolist(), yaw=ya, joints={k: list(map(float, v)) for k, v in J.items()}, bend=bend, vis=True)


# ------------------------------------------------------------------ the two clips

UP = {("sori", 1): 0.50, ("pado", 1): 0.15, ("pado", -1): 0.24}                             # how high the stick / the hand goes between two hits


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


def clip(kind, n, base, shell_of, hits, extra):
    """base(t) -> root, yaw, (R, c); the sway comes from the shell's own turn"""
    G = Ground(kind)
    riders = {w: Rider(w, G) for w in ("sori", "pado")}
    tilt = []
    for i in range(-12, n + 1):
        _, yaw, (R, c) = base(max(0, i) / FPS)
        tilt.append((math.degrees(math.atan2(-R[2, 0], R[2, 2])), math.degrees(math.atan2(R[2, 1], R[1, 1])), c[0] / 0.075))
    tilt = np.array(tilt)
    slow = np.array([tilt[max(0, i - 7):i + 8].mean(0) for i in range(len(tilt))])
    arms = {w: {k: r.arm0[k].copy() for k in (-1, 1)} for w, r in riders.items()}
    out, stat = [], []
    for i in range(n):
        t, k = i / FPS, i + 12
        root, yaw, (R, c) = base(t)
        A, st = {}, {}
        for w, r in riders.items():
            s = r.s
            lag = {"sori": 2.0, "pado": 3.0}[w]                # frames: the bodies come a little later than the shell, not both at once
            q = [float(np.interp(k - lag, np.arange(len(tilt)), tilt[:, j])) for j in range(3)]
            roll = -0.55 * (tilt[k, 0] - slow[k, 0]) + 0.35 * (q[0] - slow[k, 0]) + 2.6 * np.clip(q[2], -1.2, 1.2)
            pitch = -0.55 * (tilt[k, 1] - slow[k, 1]) + 0.35 * (q[1] - slow[k, 1])
            S = RR.ry(roll) @ RR.rx(pitch + 0.5 * math.sin(2 * math.pi * t / 1.7 + (w == "pado")))
            T = r.Y.T @ S @ r.Y @ r.T0
            hd = s["head"]                                     # turn, nod, tilt
            nod = hd[1] + sum(3.0 * D.dip(t - h, 0.3) for h in hits[w][0])
            H = RR.rz(hd[0]) @ RR.rx(-nod) @ RR.ry(hd[2] - 0.5 * float((r.Y.T @ np.array([pitch, roll, 0]))[1]))
            for side, hs in zip(s["sides"], hits[w]):
                hi = beat(t, hs, UP[w, side]) + extra(t)
                x, f = r.solve(side, T, s["goal"][side], hi, arms[w][side], stick=w == "sori", near=i > 0, H=H)
                arms[w][side] = x
                st[w + (" right" if side > 0 else " left")] = (round(hi, 3), round(float(f[2]) / 12, 3), round(float(f[3]) / 6, 3), round(float(f[5]) / 6, 3))
            if w == "sori":                                    # her left hand rests beside her
                arms[w][-1] = np.array(s["rest"], float) + [1.5 * math.sin(2 * math.pi * t / 1.7), 0, 0, 0]
            A[w] = r.world(root, yaw, R, c, T, H, arms[w])
        out.append(A)
        stat.append(st)
    for w in stat[0]:
        q = np.array([x[w] for x in stat])
        print("arms", w, "worst miss in height %.3f, deepest in the drum %.3f, in the face %.3f; miss on a hit %.3f" % (np.abs(q[:, 1]).max(), q[:, 2].max(), q[:, 3].max(), np.abs(q[q[:, 0] < 1e-6][:, 1]).max()))
    return G, riders, out, stat


def view(cam, base, mid, zc):
    """side = from his right, back = from behind on Pado's side, front = from ahead on Sori's side"""
    turn, el, dist, h, ahead = dict(side=(-90, 6, 21.5, 3.1, 0.5), back=(-148, 13, 20.5, 3.1, 0.0), front=(32, 9, 20.5, 3.1, 0.6))[cam]
    a, e = math.radians(base + turn), math.radians(el)
    d = (math.cos(math.radians(base)), math.sin(math.radians(base)))
    tgt = np.array([mid[0] + d[0] * ahead, mid[1] + d[1] * ahead, zc + h])
    pos = tgt + dist * np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    return dict(pos=pos.tolist(), target=tgt.tolist(), roll=0, fov=30, sx=0, sy=0)


def build(kind, cam, out):
    zero = {k: [0, 0, 0] for k in ("Torso", "Head") + FEET}
    snap = lambda t: round(t * FPS) / FPS                     # noqa: E731   a hit falls on a drawn frame
    puffs = []
    if kind == "shell":
        W = D.Walk(True)
        n, who = int(W.end * FPS), "duru_w"
        F = [W.frame(i / FPS) for i in range(n)]
        base = lambda t: (lambda f: (f["root"], f["yaw"], f["base"]))(W.frame(t))      # noqa: E731
        ls = [snap(b) for b in W.lands]                        # Sori on every landing; Pado's hands in turn, twice as fast
        half = [snap(b - W.step / 2) for b in W.lands]
        hits = {"sori": [ls], "pado": [ls, half]}
        hop = lambda t: 0.0                                    # noqa: E731
        c, d = W.path(D.U0 + W.go / 2)
        C = view(cam, math.degrees(math.atan2(d[1], d[0])), c, D.HM.ground_z(*c))
        for n_, sw in W.swings.items():
            for a, b in sw:
                puffs.append(dict(f=int(math.ceil(b * FPS)) + 1, pos=W.foot(n_, b + 0.01)[0].tolist(), size=0.17, n=6))
        face = lambda w, t: "joy_open" if (t > 1.6) == (w == "sori") or t > 3.4 else "happy"      # noqa: E731
        J = [f["J"] for f in F]
        flat = [f["flat"] for f in F]
    else:
        n, who, t0 = int(4.4 * FPS), "duru_r", 2.2              # t0: the wiggle of line 4
        root = np.array([2.0, 3.0, 0.0])

        def motion(t):
            q, k = D.wiggle(t - t0, 4)
            return q, k + 0.02 * math.sin(2 * math.pi * t / 1.5)
        base = lambda t: (root, 0.0, (RR.ry(motion(t)[0]), np.array([0, 0, motion(t)[1]])))      # noqa: E731
        hop = lambda t: 0.30 * D.wiggle(t - t0, 4)[1] / 0.21 * abs(math.sin(2 * math.pi * (t - t0) / D.WIGGLE[4]["beat"]))      # noqa: E731
        hits = {"sori": [[snap(x) for x in (0.5, 1.0, 1.5)]], "pado": [[snap(x) for x in (0.5, 1.5)], [snap(x) for x in (1.0, 1.75)]]}
        C = view(cam, 90.0, root[:2], 0.0)
        face = lambda w, t: "happy" if t < t0 + 0.15 else "surprise" if t < t0 + 1.4 else "wide"      # noqa: E731
        J = [D.asleep(roll=motion(i / FPS)[0], up=motion(i / FPS)[1], toes=D.ss(3.2 * D.wiggle(i / FPS - t0, 4)[1] / 0.21) * 0.9) for i in range(n)]
        flat = [{k: False for k in FEET}] * n
    G, riders, A, stat = clip(kind, n, base, None, hits, lambda t: 1.1 * hop(t))
    fr = []
    for i in range(n):
        t = i / FPS
        rt, yaw, (R, c) = base(t)
        ac = {who: dict(loc=np.asarray(rt).tolist(), yaw=yaw, joints=zero, face="kind" if kind == "shell" else "asleep", vis=True)}
        ac.update({w: dict(a, face=face(w, t)) for w, a in A[i].items()})
        hit = [w for w, x in stat[i].items() if x[0] < 1e-6]
        fr.append(dict(t=t, cut=0, cam=C, heads={}, rock={who: J[i]}, flat=flat[i], actors=ac, hit=hit, sway=0.10 * D.wiggle(t - 2.2, 4)[0] / 3.2 if kind == "cover" else 0.0,
                       drum=D.piece(rt, yaw, R, c, (0, 0, G.drum + hop(t)))))
    D.save(out, fr, {who: kind == "cover"}, puffs=puffs, friends=["sori", "pado"], held={"sori": [["drum_stick", 0.0, 99.0]]}, seats=True)
    d = json.load(open(out))
    import anim
    d["joint_order"] = anim.JOINT_ORDER
    d["sizes"].update({k: heights.size_of(k) for k in ("sori", "pado")})
    json.dump(d, open(out, "w"))
    print("ride", kind, cam, n, "frames; hits", sum(len(f["hit"]) for f in fr))


if __name__ == "__main__":
    build(*sys.argv[1:4])
