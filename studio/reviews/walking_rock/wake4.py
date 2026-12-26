"""Lines 15 to 17 in one grey test: the front plug pops off, the head comes out low and then up, two small steps, a stretch and a
shake, the drum hops first, the clumps slide off to the sides, the drum lands on the shell. Pure python + numpy.

    python3 wake4.py <side|front> <out.json>

He stands on the flat grass at the foot of the hill. Shell, clumps, plug and drum are keyed in the root frame, so the same numbers
are drawn and measured. T = the times in seconds; everything else hangs on them.
"""
import json
import math
import os
import sys

import numpy as np

import duru4 as D
import rockrig as RR
from duru4 import FEET, O, PIV, SIZE, UP_IN, place

sys.path.insert(0, os.path.join(D.ROOT, "tools"))
import rock_shell as RS  # noqa: E402

FPS = 24
T = dict(rise=0.40, pop=0.75, out=0.79, out1=1.20, up=1.12, up1=1.86, left=1.28, right=1.72, step=0.375, yawn=2.60, yawn1=3.62, say=3.85, said=5.45,
         duck=5.62, shake=5.77, hop=5.83, slide=6.10, land=6.80, end=8.2)
SWING, SWINGS, TURN, ROLL_, LATE = 0.33, 3, 17.0, 7.5, 0.07     # the shake: one swing there and back, how many, head turn, shell roll, how much later the shell comes
T["shake1"] = T["shake"] + SWING * SWINGS + LATE
X0, Y0 = 2.0, 3.0                                             # where he stands
PITCH, CHIN = 11.0, 0.05
AHEAD = 0.10                                                  # while he shakes, the head is this much further forward
CHEST1 = 0.66                                                 # so much of the chest comes out with the head, the rest with the two steps
CHEST_LOW = 0.47                                              # on its way out the chest stays this much lower than the straight way


def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def out_(a, b, t):
    """starts fast, ends softly"""
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return 1 - (1 - u) ** 2.4


HEAD_BOX = (-0.11, -1.20)                                     # under the chin, behind the back of the head: from the neck joint


def shake(t):
    """-1..1: like a wet dog: big from the first swing on, the last one smaller"""
    x, n = (t - T["shake"]) / SWING, SWINGS
    return math.sin(2 * math.pi * x) * ss(0, 0.16, x) * (1 - 0.45 * ss(n - 1.0, n - 0.3, x)) if 0 < x < n else 0.0


def duck(t):
    """the small crouch before it: 0..1"""
    return ss(T["duck"], T["shake"], t) * (1 - ss(T["shake"] + 0.02, T["shake"] + 0.20, t))


def duru(t):
    """-> joints, (R, c) of the shell in the root frame, which feet stand"""
    lift = ss(T["rise"], T["pop"] + 0.05, t) - ss(T["up"] + 0.15, T["up1"] + 0.20, t)
    y = ss(T["yawn"], T["yawn"] + 0.45, t) - ss(T["yawn1"] - 0.30, T["yawn1"] + 0.15, t)          # the stretch: chest low, back high
    w, q = shake(t - LATE), duck(t)
    settle = ss(T["right"], T["right"] + 0.5, t)
    pitch = PITCH * lift - 4.5 * y
    dz = UP_IN * (1 - settle) + 0.06 * lift + 0.05 * y - 0.10 * q + 0.012 * math.sin(2 * math.pi * t / 1.6)
    for k in ("left", "right"):                               # he settles on the foot that lands
        e = (t - T[k] - T["step"]) / 0.40
        if 0 < e < 1:
            dz -= 0.05 * math.sin(math.pi * e ** 0.5) * (1 - e)
    R = RR.rx(pitch) @ RR.ry(ROLL_ * w)
    c = O + [0.05 * w, 0, dz]
    f, flat = {}, {}
    for n in FEET:
        a, b, st = place(n, 0.0), place(n, 1.0), True
        k = {"Left Arm": "left", "Right Arm": "right"}.get(n)
        if not k:                                             # the hind feet stay where they stand under the cover
            f[n] = (a, np.eye(3), 1.0)
        else:
            u = min(1.0, max(0.0, (t - T[k]) / T["step"]))
            p = a + (b - a) * (u * u * (3 - 2 * u)) + [0, 0, 0.30 * math.sin(math.pi * u) ** 1.2]
            f[n] = (p, RR.rx(-13 * math.sin(math.pi * u) * math.cos(math.pi * u * 0.8)), 1.0)
            st = not 0 < u < 1
        flat[n] = st
    chest = CHEST1 * out_(T["out"] + 0.10, T["out1"] + 0.15, t) + (1 - CHEST1) / 2 * ss(T["left"], T["left"] + T["step"], t) + (1 - CHEST1) / 2 * ss(T["right"], T["right"] + T["step"], t)
    # the head: low over the grass out of the opening, a little too far, then up and back on the neck
    go, up = out_(T["out"], T["out1"], t), ss(T["up"], T["up1"], t)
    free = ss(T["slide"] + 0.35, T["shake1"] + 0.2, t)          # when the cover is gone, the head sits where it always sits
    size = 0.93 + 0.07 * ss(T["up"], T["up"] + 0.25, t)
    a = c + R @ (PIV["Head"] + D.HEAD_IN - O)                 # inside, on the way to the opening
    low = CHIN - HEAD_BOX[0] * size
    a = np.array([0, a[1], low + (a[2] - low) * (1 - ss(T["rise"], T["pop"], t))])
    b = np.array([0, PIV["Head"][1] + 0.55, low])
    sh = ss(T["duck"], T["shake"], t) * (1 - ss(T["shake1"] - 0.05, T["shake1"] + 0.25, t))
    e = c + RR.rx(pitch) @ RR.ry(0.35 * ROLL_ * w) @ (PIV["Head"] + [0, 0.22 * (1 - free) + 0.22 * y + AHEAD * sh, 0.02 - 0.06 * q] - O)
    p = a + (b - a) * go
    p = p + (e - p) * [0, ss(0.25, 1.0, up), ss(0, 0.85, up)]
    nod = -4 * (1 - up) * go + 7 * math.sin(math.pi * min(1, max(0, (t - T["up1"] + 0.12) / 0.50))) ** 2 + 8 * y + 7 * q      # a small nod when it is up
    if T["say"] < t < T["said"]:                              # he speaks: the head goes along a little
        nod += 2.2 * math.sin(2 * math.pi * (t - T["say"]) / 0.62) * ss(T["say"], T["say"] + 0.2, t) * (1 - ss(T["said"] - 0.2, T["said"], t))
    Q = RR.rz(TURN * shake(t)) @ RR.rx(nod + 0.25 * pitch) @ RR.ry(-3.5 * math.sin(math.pi * ss(T["up1"], T["up1"] + 0.6, t)))
    J = D.pose((R, c), f, 1.0, chest=min(1, chest), headp=(p, Q, size), sag=CHEST_LOW * math.sin(math.pi * min(1, chest)) ** 0.7)
    return J, (R, c), flat


def face(t):
    """yawn00..yawn10 and sleepy_talk: hook4.py"""
    if t < T["up"] + 0.25:
        return "asleep"
    if t < T["yawn"]:
        return "sleepy"
    if t < T["yawn1"]:                                        # opens slowly, stays wide open 0.4 s, closes
        return "yawn%02d" % round(10 * (ss(T["yawn"], T["yawn"] + 0.32, t) - ss(T["yawn"] + 0.72, T["yawn1"], t)))
    if T["say"] <= t < T["said"]:                             # "Good morning! Is it breakfast?"
        return "sleepy_talk" if ((t - T["say"]) / 0.23) % 1 < 0.62 and not 0.66 < t - T["say"] < 0.86 else "sleepy"
    return "sleepy" if t < T["duck"] + 0.05 else "asleep" if t < T["shake1"] - 0.10 else "kind"


# ------------------------------------------------------------------ plug, clumps, crust, drum

LAND = {  # clump: when it goes, which way it slides (his right = +x), how far
    "left_side": (0.00, (-1.0, 0.00), 3.05), "right_side": (0.03, (1.0, -0.02), 3.05), "left_front": (0.07, (-1.0, 0.10), 3.15),
    "right_front": (0.10, (1.0, 0.06), 3.15), "left_back": (0.12, (-1.0, -0.32), 3.25), "right_back": (0.15, (1.0, -0.34), 3.25)}
SLIDE, HOP = 0.72, 1.45
# the plug: the camera of line 15 stands on his right (+x), the friends in front on his left. The big top piece flies off to his left,
# on the camera's side the piece breaks in the dust and only a small lump drops low into the grass
POP = {"plug_left": (0.00, (-3.35, 5.00), 0.46, 0.55, 28), "plug_right": (0.00, (2.95, 3.45), 0.30, 0.06, -30), "plug_top": (0.00, (-4.75, 6.20), 0.66, 1.15, 70)}
TIP = {"plug_left": 84, "plug_right": 84, "plug_top": 34}    # how far a piece tips over on its back while it flies


class Pieces:
    """where every piece of earth is, frame by frame; the same shapes that are drawn"""

    def __init__(self):
        z = np.load(os.path.join(os.environ["KIDS_AVATARS"], "duru_rock", "cover.npz"))
        self.V = {k[:-2]: z[k].astype(float) for k in z.files if k.endswith(".v")}
        self.names = [n for n in self.V if n != "crust"]
        self.low = {}
        for n in LAND:                                       # how deep a clump may sink when it has slid d: it follows the shell
            v, (_, u, D_) = self.V[n][::5], LAND[n]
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
        """-> place, turn, size in the root frame"""
        R, c = shell(t)
        w, _, D_ = LAND[n]
        t0 = T["slide"] + w
        if t <= t0:
            return c, R, (1, 1, 1)
        u = min(1.0, (t - t0) / SLIDE)
        d = D_ * (0.35 * u + 0.65 * (u * u * (3 - 2 * u)))
        ds, al, dr = self.low[n]
        c0 = np.array([0, 0, O[2]])
        ground = -(c0[2] + self.V[n][:, 2].min()) - 0.05       # its foot a little in the grass
        fall = ground * min(1.0, max(0.0, (u - 0.18) / 0.72)) ** 2
        allow = -float(np.interp(d, ds, np.minimum.accumulate(np.minimum(al, 8)[::-1])[::-1]))
        h = max(fall, min(0.0, allow)) + (0.17 * math.sin(math.pi * min(1, u / 0.35)) if u < 0.35 else 0)
        k = ss(0.35, 0.95, u)                                    # near him it moves with the shell, then on its own
        cc = c * (1 - k) + c0 * k
        Rk = np.eye(3) * k + R * (1 - k)
        Rk = np.linalg.svd(Rk)
        Rk = Rk[0] @ Rk[2]
        q = ss(0.66, 1.18, (t - t0) / SLIDE)                     # it crumbles into a low heap when it comes down
        s = (1 - 0.12 * q, 1 - 0.12 * q, 1 - 0.72 * q)
        lowest = self.V[n][:, 2].min()
        p = cc + np.array([dr[0] * d, dr[1] * d, h + lowest * (1 - s[2])])
        m = self.V[n].mean(0)
        p = p + [m[0] * (1 - s[0]), m[1] * (1 - s[1]), 0]
        q = ((self.V[n][::4] * s) @ Rk.T + p - c) @ R             # he still shakes: the clump rides over the rolling shell, 0.05 clear of it
        top = RS.shell_top(q[:, 0], q[:, 1])
        on = (top > -8) & (q[:, 2] > 0.20)
        return p + [0, 0, max(0.0, float((top[on] + 0.05 - q[on, 2]).max(initial=0.0)))], Rk, s

    def plug(self, n, t, shell):
        R, c = shell(t)
        w, goal, dur, high, turn = POP[n]
        t0 = T["pop"] + w
        k = ss(T["rise"] + 0.1, T["pop"], t) * 0.03 * math.sin(2 * math.pi * t / 0.09)               # it trembles before it goes
        if t <= t0:
            return c + R @ np.array([0, k + 0.02 * abs(k) / 0.03, 0]), R, (1, 1, 1)
        R0, c0 = shell(t0)
        m = self.V[n].mean(0)
        u = min(1.0, (t - t0) / dur)
        Q = RR.rz(turn * u) @ RR.rx(TIP[n] * ss(0.05, 1.0, u)) @ R0
        s = 1 - (0.52 * ss(0.0, 0.55, u) if n == "plug_right" else 0)
        z1 = -((self.V[n][::3] - m) @ Q.T)[:, 2].min() * s - 0.05    # lying on the grass
        a = c0 + R0 @ m
        z = a[2] + (z1 - a[2]) * u + 4 * high * u * (1 - u)
        z = max(z, z1)
        b = (t - t0 - dur) / 0.22
        z += 0.10 * math.sin(math.pi * b) if 0 < b < 1 else 0
        e = 1 - (1 - u) ** 1.7
        p = np.array([a[0] + (goal[0] - a[0]) * e, a[1] + (goal[1] - a[1]) * (0.75 * e + 0.25 * u), z])
        return p - Q @ m * s, Q, (s, s, s)


def drum(t, shell, tops):
    """on the cover; at the shake it hops first, the clumps go, it comes down on the shell"""
    R, c = shell(t)
    up = lambda h: c + R @ np.array([0, 0, h])               # noqa: E731
    if t < T["hop"]:
        b = ss(T["hop"] - 0.12, T["hop"], t)
        return up(tops[0]), R, (1 + 0.03 * b, 1 + 0.03 * b, 1 - 0.07 * b)
    if t < T["land"]:
        u = (t - T["hop"]) / (T["land"] - T["hop"])
        a, b = shell(T["hop"]), shell(T["land"])
        p0, p1 = a[1] + a[0] @ [0, 0, tops[0]], b[1] + b[0] @ [0, 0, tops[1]]
        z = p0[2] + (p1[2] - p0[2]) * u + 4 * HOP * u * (1 - u)
        return np.array([*(p0 + (p1 - p0) * u)[:2], z]), RR.rx(7 * math.sin(2 * math.pi * u)) @ RR.ry(6 * math.sin(math.pi * u)), (0.98, 0.98, 1.04)
    e = t - T["land"]
    b = 0.16 * math.sin(math.pi * min(1, e / 0.22)) if e < 0.22 else 0.0
    q = D.dip(e, 0.2) if e < 0.2 else 0
    return up(tops[1] + 0.005 + b), R, (1 + 0.04 * q, 1 + 0.04 * q, 1 - 0.08 * q)


def build(cam, out):
    n = int(T["end"] * FPS)
    P, tops = Pieces(), D.drum_at()
    shell = lambda t: duru(t)[1]                             # noqa: E731
    root = np.array([X0, Y0, 0.0])
    world = lambda p, Q, s: [(root + np.asarray(p, float) * SIZE).tolist(), RR.quat(Q), list(map(float, s))]      # noqa: E731
    a, el, dist, tgt = dict(side=(-88, 4, 21.5, (0, 2.6, 1.75)), front=(-30, 9, 20.0, (0.0, 1.8, 1.7)))[cam]
    u = D.shots._u(a, el)
    tgt = root + tgt
    C = dict(pos=[float(tgt[i] + u[i] * dist) for i in range(3)], target=tgt.tolist(), roll=0, fov=30, sx=0, sy=0)
    zero = {k: [0, 0, 0] for k in ("Torso", "Head") + FEET}
    who = {"sori": (-4.6, 8.6, 152), "pado": (-2.3, 10.2, 168)}       # on the grass, on his left in front, away from every heap; yaw 180 looks at him
    fr = []
    for i in range(n):
        t = i / FPS
        J, _, flat = duru(t)
        ac = {"duru_r": dict(loc=root.tolist(), yaw=0.0, joints=zero, face=face(t), vis=True)}
        for w, (x, y, yaw) in who.items():
            ac[w] = dict(loc=[X0 + x, Y0 + y, 0.0], yaw=math.radians(yaw), joints=zero, vis=True,
                         face="happy" if t < T["pop"] else "surprise" if t < T["left"] else "happy" if t < T["hop"] + 0.05 else "surprise" if t < T["shake1"] else "joy_open")
        pc = {k: world(*(P.plug if k in POP else P.clump)(k, t, shell)) for k in P.names}
        fr.append(dict(t=t, cut=0, cam=C, heads={}, rock={"duru_r": J}, flat=flat, actors=ac, pieces=pc, drum=world(*drum(t, shell, tops)),
                       sway=0.30 * (D.ring(t - T["pop"]) + D.ring(t - T["shake1"])) + 0.8 * shake(t - LATE), sway_plug=0.0, crust=ss(T["slide"] - 0.02, T["slide"] + 0.35, t)))
    F = lambda t: int(round(t * FPS)) + 1                    # noqa: E731
    w = lambda x, y, z=0.0: (root + np.array([x, y, z]) * SIZE).tolist()        # noqa: E731
    puffs = [dict(f=F(T["pop"]), pos=w(sx * 0.9, 2.7, z), size=0.30, n=7) for sx in (-1, 1) for z in (0.5, 1.5)]
    puffs += [dict(f=F(T["pop"] + p[0] + p[2]), pos=w(*p[1]), size=0.24, n=7) for p in POP.values()]
    puffs += [dict(f=F(T[k] + T["step"]), pos=w(sx * 1.25, 3.12), size=0.17, n=6) for k, sx in (("left", -1), ("right", 1))]
    puffs += [dict(f=F(T["slide"] + a + 0.05), pos=w(u_[0] * 1.5, 1.3 + 0.4 * u_[1], 2.2), size=0.26, n=6) for a, u_, _ in LAND.values()]
    puffs += [dict(f=F(T["slide"] + LAND[k][0] + 0.86 * SLIDE), pos=w(*(P.V[k].mean(0)[:2] + P.low[k][2] * LAND[k][2])), size=0.34, n=9) for k in LAND]
    D.save(out, fr, {"duru_r": True}, puffs=puffs, friends=list(who), sizes_=None)
    d = json.load(open(out))
    import heights
    d["sizes"].update({k: heights.size_of(k) for k in who})
    json.dump(d, open(out, "w"))
    print("wake", cam, n, "frames, drum", np.round(tops, 2).tolist())


if __name__ == "__main__":
    build(*sys.argv[1:3])
