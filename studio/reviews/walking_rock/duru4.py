"""Poses, stills and the grey walk of the film-4 Duru (tools/kids_3d_rock.py). Pure python + numpy.

    python3 duru4.py stills <out.json>              the contact sheet's pictures
    python3 duru4.py walk <rock|awake> <side|front> <out.json>

rock = under the earth cover, head inside: asleep, wiggles, stands up, walks.  awake = head out, no cover: walks.
Units: Duru's own (x SIZE in the picture). A foot on the ground does not move: its place is fixed in the world, the leg bends.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "bounce", p) for p in ("core", "moves", "camera")] + [HERE]
import hillmap as HM  # noqa: E402
import numpy as np  # noqa: E402
import rockrig as RR  # noqa: E402
import shots  # noqa: E402

FPS, SIZE = 24, RR.SIZE
AV = json.load(open(os.path.join(os.environ["KIDS_AVATARS"], "duru_rock", "avatar.json")))
PIV = {k: np.array(v, float) for k, v in AV["pivots"].items()}
PIV.update({k: np.array(e["pivot"], float) for k, e in AV["extra_bones"].items()})
PARENT = {k: "Torso" for k in ("Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg", "Shell")}
PARENT["Tail"] = "Shell"
O = PIV["Shell"]
FEET = ("Left Arm", "Right Arm", "Left Leg", "Right Leg")
SOLE = {"Left Arm": (-1.25, 3.12, 0), "Right Arm": (1.25, 3.12, 0), "Left Leg": (-1.60, -0.70, 0), "Right Leg": (1.60, -0.70, 0)}      # middle of each sole at rest
SOLE = {k: np.array(v, float) for k, v in SOLE.items()}
HEAD_IN, CHEST_IN = np.array([0, -0.60, 0.93]) - PIV["Head"], np.array([0, -1.60, 0.45])
ARM_IN = -1.72                                                # under the cover the front feet stand this much further back
UP_IN = 0.12                                                  # and he stands this much higher, so that his feet show
TUCK = {"Left Arm": (-0.95, 1.05, 0.40), "Right Arm": (0.95, 1.05, 0.40), "Left Leg": (-1.25, -0.80, 0.40), "Right Leg": (1.25, -0.80, 0.40)}    # in the shell's frame


def ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def pose(base, feet, out=1.0, head=np.eye(3), hoff=(0, 0, 0)):
    """base = (R, c): the shell's turn and the middle of its rim plane, in the root frame. feet {limb: (sole point, turn matrix, how far
    out of the shell 0..1)}. out: 1 = head and chest out, 0 = drawn in. head: its own turn on top of the shell's. -> joints for apply4"""
    R, c = base
    M = {}

    def put(n, p, Q, s=1.0):                                # rest point = the joint itself
        M[n] = (np.asarray(p, float), Q, s)
    on = lambda p: c + R @ (np.asarray(p, float) - O)       # noqa: E731   a rest point that hangs on the shell
    put("Shell", c, R)
    deep = (1 - out) * (1 - (feet["Left Arm"][2] + feet["Right Arm"][2]) / 2)            # asleep: the chest lies behind the head, the face looks at the opening
    put("Torso", on(PIV["Torso"] + CHEST_IN * (1 - out) + [0, -0.6 * deep, 0.05 * deep]), R, 1 - 0.4 * deep)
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
            J[n] = [p.tolist(), RR.quat(Q), s]
        else:
            q, T, k = M[PARENT[n]]
            J[n] = [(T.T @ (p - q) / k).tolist(), RR.quat(T.T @ Q), s / k]
    return J


def place(n, out=1.0):
    """where a foot stands under him: under the cover the feet stand a little wider (hind) and further back"""
    return SOLE[n] * [1 + (0.0 if "Arm" in n else 0.03) * (1 - out), 1, 1] + ([0, ARM_IN * (1 - out), 0] if "Arm" in n else 0)


def stand(out=1.0, dz=0.0, **k):
    f = {n: (place(n, out), np.eye(3), 1.0) for n in FEET}
    return pose((np.eye(3), O + [0, 0, dz + UP_IN * (1 - out)]), f, out, **k)


def asleep(roll=0.0, pitch=0.0, up=0.0, toes=0.0):
    f = {n: (place(n, 0.0) * [1.1, 1.1, 1], np.eye(3), toes) for n in FEET}
    return pose((RR.rx(pitch) @ RR.ry(roll), np.array([0, 0, up])), f, 0.0)


def step_pose(h=1.0):
    """one moment of the walk on flat ground, for the sheet: left hind foot in the air"""
    f = {}
    for n, dy, up in (("Left Arm", -0.35, 0), ("Right Arm", 0.38, 0), ("Left Leg", 0.10, 0.34), ("Right Leg", -0.25, 0)):
        f[n] = (SOLE[n] + [0, dy + (ARM_IN * (1 - h) if "Arm" in n else 0), up], RR.rx(-10 if up else 0), 1.0)
    return pose((RR.ry(2.4), O + [0.06, 0, 0.0]), f, h, head=RR.ry(-2.0) @ RR.rx(2))


# ------------------------------------------------------------------ stills

N, FAR = 6, 3000.0


def stills(out):
    x0, y0 = 2.0, 3.0                                        # flat grass at the foot of the hill
    T = []

    def tile(id, who, J, face, az, el, dist, tgt, fov=30, **k):
        T.append(dict(id=id, who=who, J=J, face=face, az=az, el=el, dist=dist, tgt=(x0 + tgt[0], y0 + tgt[1], tgt[2]), fov=fov, **k))
    for az, nm in ((0, "front"), (45, "45"), (90, "side"), (180, "back")):
        tile("rock_" + nm, "duru_r", asleep(), "asleep", az, 9, 15.5, (0, 0, 1.45))
        tile("tuck_" + nm, "duru_w", asleep(), "asleep", az, 9, 15.5, (0, 0, 1.45), measure=nm == "back")
        tile("awake_" + nm, "duru_w", stand(), "kind", az, 9, 15.5, (0, 0.9 if az in (45, 90) else 0, 1.75), measure=nm == "front")
    for f in ("asleep", "sleepy", "yawn", "kind"):
        tile("face_" + f, "duru_w", stand(head=RR.rx(14 if f == "yawn" else -5 if f in ("asleep", "sleepy") else 0)), f, 24, 5, 8.6, (0, 3.5, 2.45))
    tile("tuck_low", "duru_w", asleep(), "asleep", 0, 3, 9.0, (0, 0, 1.2))
    tile("yawn_side", "duru_w", stand(head=RR.rx(14)), "yawn", 84, 4, 8.6, (0, 3.6, 2.45))
    tile("wiggle", "duru_r", asleep(roll=4.5, pitch=1.2, up=0.16, toes=0.72), "asleep", 45, 9, 15.5, (0, 0, 1.45))
    tile("apart", "duru_r", asleep(), "asleep", 45, 16, 17.5, (0, 0, 1.45))      # only to show the six clumps: pulled apart by hand
    tile("rock_stand", "duru_r", stand(0.0), "asleep", 45, 9, 15.5, (0, 0, 1.75), measure=True)
    tile("step_45", "duru_w", step_pose(), "kind", 45, 9, 15.5, (0, 0.9, 1.75), measure=True)
    tile("step_side", "duru_w", step_pose(), "kind", 90, 6, 15.5, (0, 0.9, 1.75))
    tile("zoom", "duru_w", stand(), "kind", 12, 4, 6.4, (0, 4.0, 2.5))
    tile("low", "duru_w", stand(), "kind", 30, 2, 9.5, (0, 1.6, 1.2))
    frames, tiles = [], []
    zero = {k: [0, 0, 0] for k in ("Torso", "Head") + FEET}
    for i, t in enumerate(T):
        u = shots._u(t["az"], t["el"])
        cam = dict(pos=[t["tgt"][q] + u[q] * t["dist"] for q in range(3)], target=list(t["tgt"]), roll=0, fov=t["fov"], sx=0, sy=0)
        a, rk = {}, {}
        for n in ("duru_r", "duru_w"):
            m = n == t["who"]
            a[n] = dict(loc=[x0 if m else FAR, y0 if m else FAR, 0.0], yaw=0.0, joints=zero, face=t["face"] if m else "kind", vis=m)
            rk[n] = t["J"]
        f0 = len(frames) + 1
        for _ in range(N):
            frames.append(dict(t=len(frames) / FPS, cut=i, cam=cam, actors=a, heads={}, rock=rk))
        tiles.append(dict(id=t["id"], pick=f0 + N // 2, who=t["who"], measure=bool(t.get("measure"))))
    save(out, frames, dict(duru_r=True, duru_w=False), tiles)
    print("stills", ",".join("%s=%d" % (q["id"], q["pick"]) for q in tiles))


def save(out, frames, who, tiles=()):
    json.dump(dict(fps=FPS, frames=frames, set="kids_hill", look="toon3d", props=[], actors={n: "duru_rock" for n in who}, joint_order={}, abs0=0.0,
                   sizes={n: SIZE for n in who}, rock4=who, tiles=list(tiles)), open(out, "w"))


# ------------------------------------------------------------------ the walk, on the ridge of the hill

L = HM.line_len("ridge")
U0 = 0.30 * L
ORDER = ["Left Leg", "Left Arm", "Right Leg", "Right Arm"]    # a slow turtle: hind foot, front foot of the same side, then the other side
STEP_T, SWING, STRIDE, LIFT = 0.60, 0.50, 1.30, 0.30


class Walk:
    def __init__(self, awake, cycles=2):
        self.awake = awake
        self.w0 = 0.5 if awake else 2.2                      # when the first foot leaves the ground
        self.swings = {n: [(self.w0 + (4 * k + i) * STEP_T, self.w0 + (4 * k + i) * STEP_T + SWING) for k in range(cycles)] for i, n in enumerate(ORDER)}
        self.w1 = self.w0 + 4 * cycles * STEP_T
        self.end = self.w1 + 0.6
        self.go = cycles * STRIDE
        self.base = {n: place(n, 1.0 if awake else 0.0) for n in FEET}
        self.hold = {}
        for n in FEET:                                       # where the foot stands between its swings: under the leg in the middle of that time
            sw, h = self.swings[n], [U0]
            for k in range(len(sw)):
                h.append(U0 + self.go if k == len(sw) - 1 else self.mid((sw[k][1] + sw[k + 1][0]) / 2))
            self.hold[n] = h

    def mid(self, t):
        """how far the shell has come along the ridge: starts and stops softly, a little push with every step"""
        a, b, r = self.w0 - 0.05, self.w1 + 0.1, 0.7
        T_ = b - a
        x = min(T_, max(0.0, t - a))
        v = 1 / (T_ - r)
        s = v * x * x / (2 * r) if x < r else (v * (x - r / 2) if x < T_ - r else 1 - v * (T_ - x) ** 2 / (2 * r))
        k = 0.014 * math.sin(2 * math.pi * x / STEP_T) * ss(x / r) * ss((T_ - x) / r)
        return U0 + self.go * s - k

    def path(self, u):
        x, y, _ = HM.line_xy("ridge", u / L)
        x1, y1, _ = HM.line_xy("ridge", (u - 0.8) / L)
        x2, y2, _ = HM.line_xy("ridge", (u + 0.8) / L)
        d = np.array([x2 - x1, y2 - y1])
        return np.array([x, y]), d / np.linalg.norm(d)

    def spot(self, n, u):
        """foothold of n when the shell is u along the ridge: world point (studs) and the way the foot points"""
        c, d = self.path(u)
        b = self.base[n] * SIZE
        p = c + np.array([d[1], -d[0]]) * b[0] + d * b[1]
        return np.array([p[0], p[1], HM.ground_z(*p)]), math.atan2(-d[0], d[1])

    def foot(self, n, t):
        """-> world sole point, yaw, pitch of the foot in the air, stands on the ground?"""
        for k, (a, b) in enumerate(self.swings[n]):
            if t <= a:
                return self.spot(n, self.hold[n][k]) + (0.0, True)
            if t < b:
                u = (t - a) / (b - a)
                p, ya = self.spot(n, self.hold[n][k])
                q, yb = self.spot(n, self.hold[n][k + 1])
                w = p + (q - p) * ss(u)
                w[2] = max(w[2], HM.ground_z(w[0], w[1])) + LIFT * math.sin(math.pi * u) ** 1.3
                return w, ya + (yb - ya) * ss(u), -13 * math.sin(math.pi * u) * math.cos(math.pi * u * 0.8), False
        return self.spot(n, self.hold[n][-1]) + (0.0, True)

    def frame(self, t):
        u = self.mid(t)
        c, d = self.path(u)
        yaw = math.atan2(-d[0], d[1])
        Rz = RR.rz(math.degrees(yaw))
        g = {n: self.spot(n, u)[0][2] for n in FEET}
        zg = sum(g.values()) / 4
        fy, hy, sx = self.base["Left Arm"][1] * SIZE, self.base["Left Leg"][1] * SIZE, 1.5 * SIZE
        pitch = math.degrees(math.atan2((g["Left Arm"] + g["Right Arm"] - g["Left Leg"] - g["Right Leg"]) / 2, fy - hy))
        roll = math.degrees(math.atan2((g["Left Arm"] + g["Left Leg"] - g["Right Arm"] - g["Right Leg"]) / 2, 2 * sx))
        crown = HM.ground_z(*c) - zg
        dx = dz = dp = dr = 0.0
        for n in FEET:
            for a, b in self.swings[n]:                      # the weight goes over to the standing feet, and settles when the foot lands
                q = math.sin(math.pi * min(1, max(0, (t - a + 0.14) / (b - a + 0.24)))) ** 2
                sd, fo = np.sign(SOLE[n][0]), (1 if "Arm" in n else -1)
                dx -= 0.075 * sd * q
                dr += 1.9 * sd * q
                dp += 0.7 * fo * q
                e = (t - b) / 0.36
                if 0 < e < 1:
                    dz -= 0.045 * math.sin(math.pi * e) * (1 - e) * 1.6
        out, feet = 1.0, {}
        if self.awake:
            up = 1.0
            dz += 0.012 * math.sin(2 * math.pi * t / 2.0)
        else:
            out = 0.0
            up = ss((t - 1.35) / 0.65) + 0.05 * math.sin(math.pi * min(1, max(0, (t - 1.85) / 0.3)))
            if t < 0.6:
                dz += 0.025 * math.sin(2 * math.pi * t / 1.2)
            k = math.sin(math.pi * min(1, max(0, (t - 0.5) / 0.9)))                  # the wiggle: left, right, left
            dr += 3.2 * k * math.sin(2 * math.pi * (t - 0.5) / 0.45)
            dz += 0.13 * k
        low = (crown - 0.22) / SIZE                             # asleep: he lies on the crown, the foot of the cover is in the grass
        z = low + up * (O[2] + (0 if self.awake else UP_IN) - low) + dz
        R = RR.rx(pitch + dp) @ RR.ry(roll + dr)
        base = (R, np.array([dx, 0, z]))
        root = np.array([c[0], c[1], zg])
        flat = {}
        for i, n in enumerate(FEET):
            w, fyaw, fp, st = self.foot(n, t)
            Q = Rz.T @ RR.aim((0, 0, 1), HM_normal(w[0], w[1])) @ RR.rz(math.degrees(fyaw)) @ RR.rx(fp)
            o = 1.0 if self.awake else ss((t - 0.70 - 0.13 * i) / 0.30)
            feet[n] = (Rz.T @ (w - root) / SIZE, Q, o)
            flat[n] = bool(st and (self.awake or t > 1.45))
        hd = RR.rx(-0.75 * (pitch + dp) + 1.6 * math.sin(2 * math.pi * (t - self.w0) / STEP_T - 1.0) * (self.w0 < t < self.w1)) @ RR.ry(-0.7 * dr)
        pump = 0.05 * math.sin(2 * math.pi * (t - self.w0) / STEP_T) * ss((t - self.w0) / 0.6) * ss((self.w1 - t) / 0.6)
        J = pose(base, feet, out, hd, (0, pump, 0))
        return dict(root=root, yaw=yaw, J=J, flat=flat, u=u)


def HM_normal(x, y, e=0.22):
    n = np.array([HM.ground_z(x - e, y) - HM.ground_z(x + e, y), HM.ground_z(x, y - e) - HM.ground_z(x, y + e), 2 * e])
    return n / np.linalg.norm(n)


def walk(kind, cam, out):
    W = Walk(kind == "awake")
    n = int(W.end * FPS)
    F = [W.frame(i / FPS) for i in range(n)]
    c, d = W.path(U0 + W.go / 2)
    zc = HM.ground_z(*c)
    base = math.degrees(math.atan2(d[1], d[0]))
    turn, el, dist, h, ahead = dict(side=(-90, 4, 17.0, 1.75, 0.6), front=(-36, 9, 16.0, 1.6, 0.9))[cam]                # both cameras stand still
    a, e = math.radians(base + turn), math.radians(el)
    tgt = np.array([c[0] + d[0] * ahead, c[1] + d[1] * ahead, zc + h])
    pos = tgt + dist * np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    C = dict(pos=pos.tolist(), target=tgt.tolist(), roll=0, fov=30, sx=0, sy=0)
    who = "duru_w" if W.awake else "duru_r"
    zero = {k: [0, 0, 0] for k in ("Torso", "Head") + FEET}
    fr = [dict(t=i / FPS, cut=0, cam=C, heads={}, rock={who: f["J"]}, flat=f["flat"],
               actors={who: dict(loc=f["root"].tolist(), yaw=f["yaw"], joints=zero, face="kind" if W.awake else "asleep", vis=True)}) for i, f in enumerate(F)]
    save(out, fr, {who: not W.awake})
    print("walk", kind, cam, n, "frames; the shell moves", round(F[-1]["u"] - F[0]["u"], 2), "studs in", round(W.w1 - W.w0, 2), "s")


if __name__ == "__main__":
    stills(sys.argv[2]) if sys.argv[1] == "stills" else walk(*sys.argv[2:5])
