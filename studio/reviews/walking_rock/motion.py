"""Grey motion of the walking rock on the ridge: python3 motion.py <out.json> [cam]   cam: side | front
0.0 asleep (slow breathing) - 0.5 feet come out one by one - 1.1 stands up - 1.7 four heavy steps - 4.1 stops - head pops
out - yawn - 5.5 end. A foot on the ground does not move: its place is fixed in the world, the leg follows."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "bounce", p) for p in ("core", "moves", "camera")] + [HERE]
import heights  # noqa: E402
import hillmap as HM  # noqa: E402
import numpy as np  # noqa: E402
import rockrig as RR  # noqa: E402
import shots  # noqa: E402
import tiles as TL  # noqa: E402

FPS, T_END = 24, 5.5
S = RR.SIZE
SPEC = dict(TL.FILM, look="stone", moss=0.26)
K = SPEC["k"]
L = HM.line_len("ridge")
U0 = 0.30 * L
# order of a slow turtle: hind foot, front foot of the same side, then the other side
ORDER = ["Left Leg", "Left Arm", "Right Leg", "Right Arm"]
STEP_T, SWING, STRIDE, W0 = 0.55, 0.46, 1.25, 1.75
BASE = {n: np.array(v[:2]) * [K / 1.8, K / 1.8] * S for n, v in TL.SOLES.items()}


def ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def path(u):
    x, y, _ = HM.line_xy("ridge", u / L)
    x2, y2, _ = HM.line_xy("ridge", (u + 0.5) / L)
    d = np.array([x2 - x, y2 - y])
    return np.array([x, y]), d / np.linalg.norm(d)


def spot(n, u):
    """where foot n stands when the rock's middle is u studs along the ridge"""
    c, d = path(u)
    r = np.array([d[1], -d[0]])                       # the rock's own right (x) when its front (y) is d
    p = c + r * BASE[n][0] + d * BASE[n][1]
    return np.array([p[0], p[1], HM.ground_z(*p)])


# rough test: every foot makes one step of STRIDE
STEPS = {n: (W0 + i * STEP_T, W0 + i * STEP_T + SWING) for i, n in enumerate(ORDER)}
END_W = W0 + 4 * STEP_T


def middle(t):
    """the shell's way along the ridge: starts softly, stops softly"""
    u = (t - W0 + 0.1) / (END_W - W0 + 0.1)
    if u <= 0 or u >= 1:
        return U0 + STRIDE * (u >= 1)
    e = u - 0.10 * math.sin(2 * math.pi * u)
    return U0 + STRIDE * (0.5 * ss(e) + 0.5 * e)


def foot(n, t):
    a, b = STEPS[n]
    p, q = spot(n, U0), spot(n, U0 + STRIDE)
    if t <= a:
        return p, True
    if t >= b:
        return q, True
    u = (t - a) / (b - a)
    w = p + (q - p) * ss(min(1, u * 1.08))
    w[2] += 0.42 * math.sin(math.pi * u ** 0.8) ** 1.1
    return w, False


OUT_T = {"Right Arm": 0.50, "Left Leg": 0.64, "Left Arm": 0.78, "Right Leg": 0.92}


def frame(t):
    u = middle(t)
    c, d = path(u)
    r = np.array([d[1], -d[0]])
    g = [spot(n, u)[2] for n in ("Left Arm", "Right Arm", "Left Leg", "Right Leg")]
    pitch = math.degrees(math.atan2((g[0] + g[1] - g[2] - g[3]) / 2, BASE["Left Arm"][1] - BASE["Left Leg"][1]))
    roll = math.degrees(math.atan2((g[0] + g[2] - g[1] - g[3]) / 2, 2 * BASE["Right Arm"][0] - 0.2))
    zg = sum(g) / 4
    crown = HM.ground_z(*c) - zg                      # the ridge is a little higher in the middle
    up = ss((t - 1.08) / 0.5) + 0.07 * math.sin(math.pi * min(1, max(0, (t - 1.45) / 0.35)))
    low = crown                       # asleep: the plate lies on the crown of the ridge
    z = low + up * (TL.LIFT * S - low + 0.10)
    if t < 1.0:
        z += 0.025 * math.sin(2 * math.pi * t / 1.0) + 0.05 * math.sin(math.pi * min(1, max(0, (t - 0.45) / 0.5)))
    dy, dr = 0.0, 1.6 * math.sin(2 * math.pi * 7 * t) * (0.45 < t < 1.0) * math.sin(math.pi * (t - 0.45) / 0.55 if 0.45 < t < 1.0 else 0)
    for n, (a, b) in STEPS.items():                    # leans off the lifted foot, drops a little when it lands: weight
        side, fore = np.sign(BASE[n][0]), np.sign(BASE[n][1])
        if a - 0.12 < t < b:
            q = math.sin(math.pi * (t - a + 0.12) / (b - a + 0.12))
            dr += 2.6 * side * q
            dy += 0.6 * fore * q
        if b <= t < b + 0.34:
            q = math.exp(-9 * (t - b)) * math.sin(math.pi * min(1, (t - b) / 0.17 / 2 + 0.25))
            z -= 0.10 * q
    pop = (t - 4.22) / 0.21
    if 4.0 < t:                                        # small gathering before the head comes out, a push when it does
        z += -0.06 * math.sin(math.pi * min(1, (t - 4.0) / 0.22)) * (t < 4.22)
    R = RR.rx(pitch + dy) @ RR.ry(roll - dr)
    o = np.array([0, 0, z / S])
    # neck joint: from inside the shell, out through the front, a little too far, back
    a_, b_ = np.array(TL.HEAD_IN[0], float), np.array(TL.head_out(K), float)
    if pop <= 0:
        w = 0.0
    elif pop < 1:
        w = 1.10 * (1 - (1 - pop) ** 2)
    else:
        w = 1 + 0.10 * math.exp(-7 * (t - 4.43)) * math.cos(9 * (t - 4.43))
    hp = a_ + (b_ - a_) * w
    y = ss((t - 4.55) / 0.35) * (1 - ss((t - 5.35) / 0.3))   # yawn: the chin drops a little, the head goes back, then level
    head = (hp, R @ RR.rx(4 * min(1, max(0, w)) + 20 * y), 1.0)
    yaw = math.atan2(-d[0], d[1])                      # local +y -> d
    Rz = RR.rz(math.degrees(yaw))
    root = np.array([c[0], c[1], zg])
    feet, flat = {}, {}
    for n in BASE:
        w_, pl = foot(n, t)
        q = ss((t - OUT_T[n]) / 0.20)
        if q <= 0:
            feet[n], flat[n] = None, False
            continue
        loc = Rz.T @ (w_ - root)
        ins = o * S + np.array([BASE[n][0] * 0.62, BASE[n][1] * 0.62, 0.10])
        tgt = ins + (loc - ins) * q
        tgt[2] += 0.20 * math.sin(math.pi * q)
        feet[n], flat[n] = tgt / S, bool(pl and q >= 1 and t > 1.62)      # (measured once he stands)
    J, st = RR.pose((R, o), feet, head, K)
    ex = {}
    drum_z = TL.top(SPEC, 0, 0.0) / S
    dp = o + R @ np.array([0, 0, drum_z - 0.02])
    ex["drum"] = [(root + Rz @ dp * S).tolist(), RR.quat(Rz @ R), [1, 1, 1]]
    if w > 0.5:
        a, Rn, sc = TL.neck(R, o, K, hp)
        ex["neck_duru_c"] = [(root + Rz @ a).tolist(), RR.quat(Rz @ Rn), sc]
    face = "sleepy" if t < 4.55 or t > 5.4 else "yawn"
    return dict(root=root, yaw=yaw, J=J, st=st, ex=ex, flat=flat, face=face, feet={n: foot(n, t)[0] for n in BASE})


def main():
    out, cam = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "side")
    n = int(T_END * FPS)
    F = [frame(i / FPS) for i in range(n)]
    c, d = path(U0 + 0.9)
    base = math.degrees(math.atan2(d[1], d[0]))
    zc = HM.ground_z(*c)
    # both cameras stand still; turn = degrees from the way the rock walks
    turn, el, dist, h = dict(side=(-90, 4, 17.5, 1.9), front=(-38, 9, 15.5, 1.7))[cam]
    dirs = np.array([math.cos(math.radians(base + turn)), math.sin(math.radians(base + turn))])
    tgt = np.array([c[0] + d[0] * 0.7, c[1] + d[1] * 0.7, zc + h])
    pos = tgt + np.array([dirs[0] * dist * math.cos(math.radians(el)), dirs[1] * dist * math.cos(math.radians(el)), dist * math.sin(math.radians(el))])
    C = dict(pos=pos.tolist(), target=tgt.tolist(), roll=0, fov=30, sx=0, sy=0)
    frames = []
    for i, f in enumerate(F):
        frames.append(dict(t=i / FPS, cut=0, cam=C, heads={}, rock=dict(duru_c=f["J"]), extra=f["ex"], flat=f["flat"], feet={k: v.tolist() for k, v in f["feet"].items()},
                           actors=dict(duru_c=dict(loc=f["root"].tolist(), yaw=f["yaw"], joints=TL.ZERO, face=f["face"], vis=True))))
    st = {k: [f["st"][k] for f in F if f["st"].get(k)] for k in BASE}
    print("leg stretch (1 = the approved limb's length):", {k: (round(float(min(v)), 2), round(float(max(v)), 2)) for k, v in st.items()}, file=sys.stderr)
    json.dump(dict(fps=FPS, frames=frames, set="kids_hill", look="toon3d", props=[], actors=dict(duru_c="duru"), joint_order={}, abs0=0.0, sizes=dict(duru_c=heights.size_of("duru")),
                   rock=dict(duru_c=SPEC), extra=dict(drum="toy_drum", neck_duru_c="neck"), tiles=[], held={}), open(out, "w"))
    print("motion", cam, n, "frames")


if __name__ == "__main__":
    main()
