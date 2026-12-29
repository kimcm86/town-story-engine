"""Stills of the rock test: python3 tiles.py <group> <out.json>   groups: shells, ride, drum, cover, ceo
One tile = N equal frames (faces are smoothed over frames), the picture is its middle frame."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "bounce", p) for p in ("core", "moves", "camera")] + [HERE]
import anim  # noqa: E402
import heights  # noqa: E402
import numpy as np  # noqa: E402
import shots  # noqa: E402
import sit as SI  # noqa: E402
import rockrig as RR  # noqa: E402

N, FPS, FAR = 6, 24, 3000.0
ZERO = {k: [0, 0, 0] for k in ("Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg")}
SOLES = {"Left Arm": (-1.45, 1.25, 0.0), "Right Arm": (1.45, 1.25, 0.0), "Left Leg": (-1.3, -1.2, 0.0), "Right Leg": (1.3, -1.2, 0.0)}
FILM = dict(k=2.0, h=2.65, p=3.6)                     # the test shell: 5.43 wide, 4.66 long, 2.44 high
APPROVED = dict(k=1.0, h=1.0, p=2.0)
LIFT = 0.74
LIFT2 = 0.88                                             # third round: the round shell stands a little higher, so that the hind feet show
HT = float(os.environ.get("HT", -5))                         # heads tipped a little away from each other
NOD = float(os.environ.get("NOD", -6))
HEAD_IN = ((0, -0.6, 0.05), np.eye(3), 1.0)


def state(who, pose, h=None):
    """one friend's joints and height for a pose given in channels; h = sits on something this high"""
    S = anim.Scene("t", duration=2 / 24, set_name="kids_meadow")
    a = S.actor(who, avatar=anim.sized(who, heights.size_of(who)), x=0, y=0, yaw=0)
    p = dict(pose)
    if h is not None:
        p = dict({"torso.pitch": SI.P["sit_pitch"], "legs.swing": 90 + SI.P["sit_pitch"], "legs.twist": -SI.P["leg_splay"],
                  "arms.raise": SI.P["sit_arms_raise"], "arms.swing": SI.P["sit_arms_swing"], "head.nod": SI.P["head_rest"]}, **p)
        a.ch["root.z"].default = h
    for c, v in anim._expand(p).items():
        a.ch[c].default = v
    shots.shot(S, 0, a, size="medium", move="hold")
    b = S.bake(24)
    return b["frames"][0]["actors"][who], b.get("joint_order", {})


def head_out(k):
    """where the neck joint is (shell's frame) when the head is out"""
    return (0, 1.2 * k + 1.10, -0.40)


def neck(R, o, k, hp):
    """the test neck, from inside the shell to the neck joint: (place, turn, scale) in the rock's root frame, studs"""
    a, b = o + R @ np.array([0, 0.4 * k, 0.42]), o + R @ (np.array(hp) + [0, 0.05, 0.42])
    d = b - a
    return a * RR.SIZE, RR.aim((0, 0, 1), d), [RR.SIZE, RR.SIZE, float(np.linalg.norm(d)) * RR.SIZE]


def rock(awake, spec):
    k = spec["k"]
    if awake and spec.get("tilt") is not None:                                # the chest and vest lean out, the neck carries the head high
        o, hp = np.array([0, 0, LIFT2]), spec["neck"]
        so = dict(SOLES, **{"Left Arm": (-1.30, 3.05, 0.0), "Right Arm": (1.30, 3.20, 0.0), "Left Leg": (-1.82, -1.05, 0.0), "Right Leg": (1.82, -0.95, 0.0)})
        return RR.pose((np.eye(3), o), so, (hp, RR.rz(spec["turn"]) @ RR.rx(spec["up"]), 1.0), k, spec["tilt"], spec["stand"])[0], None
    if not awake:
        return RR.pose((np.eye(3), np.zeros(3)), {}, HEAD_IN, k)[0], None
    o = np.array([0, 0, LIFT])
    J, _ = RR.pose((np.eye(3), o), {n: np.array(v) * [k / 1.8, k / 1.8, 1] for n, v in SOLES.items()}, (head_out(k), RR.rx(4), 1.0), k)
    return J, neck(np.eye(3), o, k, head_out(k))


def top(s, x, y):
    """height of the shell over the rim plane at (x, y) studs from its middle"""
    return float(RR.Shell(s["k"], s["h"], s["p"], 0.0, s.get("dome"), s.get("flare", 1.0)).top(x / RR.SIZE, y / RR.SIZE)) * RR.SIZE


def on_shell(sp, x, y, r, z):
    """a round thing standing on the sloping shell: its place and turn (studs), pressed in a hair so the whole hoop touches"""
    import fit
    _, _, _, c = fit.patch(RR.Shell(sp["k"], sp["h"], sp["p"], 0.0, sp.get("dome"), sp.get("flare", 1.0)), x, y, r)
    n = np.array([-c[0], -c[1], 1.0]) / np.sqrt(1 + c[0] ** 2 + c[1] ** 2)
    return (x, y, z + float(c[2]) - 0.03), RR.quat(RR.aim((0, 0, 1), n))


def build(group):
    T = []

    def tile(id, az, el, dist, tgt, rocks=(), friends=(), drum=None, sticks=(), fov=30, **k):
        T.append(dict(id=id, az=az, el=el, dist=dist, tgt=tgt, rocks=rocks, friends=friends, drum=drum, sticks=sticks, fov=fov, **k))
    stand = {"arms.raise": 8}
    x0, y0 = 2.0, 3.0                                                         # flat grass at the foot of the hill
    if group == "shells":
        V = dict(duru_a=dict(APPROVED), duru_b=dict(FILM), duru_c=dict(FILM, look="stone", moss=0.26), duru_d=dict(FILM, moss=0.50))
        for n, tag in (("duru_a", "approved size"), ("duru_b", "1 own colours"), ("duru_c", "2 stone + moss"), ("duru_d", "3 own + moss cover")):
            tile(tag, 28, 9, 17.0, (x0 - 1.6, y0, 2.3), rocks=[(n, x0, y0, 60, False)], friends=[("sori", x0 - 3.9, y0 - 0.2, 12, stand, "wide", None)])
        for n, tag in (("duru_b", "1 close"), ("duru_c", "2 close"), ("duru_d", "3 close")):
            tile(tag, 28, 14, 11.5, (x0, y0, 1.1), rocks=[(n, x0, y0, 60, False)])
        for n, tag in (("duru_b", "1 awake"), ("duru_c", "2 awake"), ("duru_d", "3 awake")):
            tile(tag, 40, 9, 17.0, (x0, y0 + 1.7, 1.7), rocks=[(n, x0, y0, 0, True)])
        return T, V
    NEW = dict(k=2.2, h=1.0, p=2.0, dome=2.5, flare=0.4)                      # the round shell (2026-12-26, third round)
    AWAKE = dict(NEW, no_vest=False, tilt=19, neck=(0, 3.18, 0.55), arch=1.15, turn=0, up=3, stand=(20, 1.16))
    if group == "cover":                                                      # 2026-12-26, second round: the earth cover, and Duru awake
        V = dict(duru_r=dict(NEW, cover=True), duru_w=AWAKE)
        for az, nm in ((0, "front"), (32, "3/4"), (90, "side")):
            tile("asleep " + nm, az, 8, 17.0, (x0, y0, 1.6), rocks=[("duru_r", x0, y0, 0, False)])
        for az, nm in ((0, "front"), (32, "3/4"), (90, "side")):
            tile("awake " + nm, az, 8, 17.0, (x0, y0 + 1.0, 1.6), rocks=[("duru_w", x0, y0, 0, True)], feet="duru_w")
        tile("asleep + sori", 32, 8, 19.5, (x0 - 0.6, y0, 2.9), rocks=[("duru_r", x0, y0, 0, False)],
             friends=[("sori", x0 - 4.2, y0 - 1.6, 30, stand, "wide", None)])
        return T, V
    if group == "ceo":                                                        # three pictures, one camera: Duru today, the rock, the new Duru
        V = dict(duru_r=dict(NEW, cover=True), duru_w=dict(AWAKE, turn=22, up=10))
        cam = (46, 13, 21.0, (x0, y0 + 0.75, 3.85))
        z = LIFT2 * RR.SIZE
        ps, c, r = np.radians(36), np.array([0.02, -0.12]), 1.57
        a, b = c + r * np.array([-np.cos(ps), -np.sin(ps)]), c + r * np.array([np.cos(ps), np.sin(ps)])
        a = a + np.array([0.12, 0.04])                                       # Sori a little further in: both feet over the shell
        dr = c + 1.40 * np.array([-np.sin(np.radians(37)), np.cos(np.radians(37))])
        drum, dq = on_shell(NEW, dr[0], dr[1], 0.66, z)
        out_, in_, tw = 68, 88, (4, 4)                                     # the outer leg hangs down the slope, the inner one lies along it
        sit = {"torso.pitch": 2}
        tile("1", *cam, friends=[("duru", x0, y0 + 0.6, 40, stand, "happy", None)])
        tile("2", *cam, rocks=[("duru_r", x0, y0, 0, False)])
        tile("3", *cam, rocks=[("duru_w", x0, y0, 0, True)], on="duru_w", settle=["sori", "pado"], seat=True, sink=0.16, feet="duru_w", sticks=["sori"],
             drum=(x0 + drum[0], y0 + drum[1], drum[2]), drum_q=dq,
             friends=[("sori", x0 + a[0], y0 + a[1], 38, dict(sit, **{"legs.swing": (out_, in_), "legs.twist": tw, "head.tilt": HT, "rarm.swing": 66, "rarm.raise": 2, "larm.swing": 30, "larm.raise": 12, "head.nod": SI.P["head_rest"] + NOD}), "kind", z + 2.0),
                      ("pado", x0 + b[0], y0 + b[1], 38, dict(sit, **{"legs.swing": (in_, out_), "legs.twist": tw[::-1], "head.tilt": -HT, "arms.swing": 46, "arms.raise": 6}), "happy", z + 2.0)],
             pairs=[("sori", "pado"), ("sori", "drum"), ("pado", "drum"), ("duru_w:head", "sori"), ("duru_w:head", "pado"), ("duru_w:head", "drum"), ("drum", "duru_w:shell")])
        return T, V
    if group == "ride":
        V = dict(duru_a=dict(APPROVED), duru_b=dict(FILM))
        lean, play = {"arms.swing": 20, "arms.raise": 6}, {"arms.swing": 44, "arms.raise": 4}
        for rk, awake, tag, gx, gy, dr in (("duru_b", False, "stand asleep", 1.52, -0.5, (0, 0.85)),
                                           ("duru_b", True, "sit awake", 1.5, -0.65, (0, 1.05)),
                                           ("duru_a", False, "approved stand", 1.42, 0.0, (0, 0.3))):
            sp = V[rk]
            z = LIFT * RR.SIZE if awake else 0.0
            hh = z + top(sp, gx, gy) * 0.9
            fr = [(w, x0 + sx * gx, y0 + gy, 0, play if awake else lean, fc, hh if awake else ("stand", hh))
                  for w, sx, fc in (("sori", -1, "joy_open"), ("pado", 1, "happy"))]   # Sori screen right: her hanging ear stays outside
            d = (x0 + dr[0], y0 + dr[1], z + top(sp, *dr) - 0.03)
            pairs = [("sori", "pado"), ("sori", "drum"), ("pado", "drum"), ("sori", rk + ":shell"), ("pado", rk + ":shell"),
                     ("drum", rk + ":shell")] + ([(rk + ":head", w) for w in ("drum", "sori", "pado", rk + ":shell")] if awake else [])
            for az, el, nm in ((0, 8, "front"), (38, 12, "tq"), (90, 5, "side"), (0, 74, "above")):
                if rk == "duru_a" and nm in ("above", "side"):
                    continue
                tile(tag + " " + nm, az, el, 17 if nm == "above" else 19.5, (x0, y0 + 0.4, 2.0 if nm == "above" else 3.4),
                     rocks=[(rk, x0, y0, 0, awake)], friends=fr, drum=d, on=rk, settle=["sori", "pado"], pairs=pairs if nm == "front" else None)
        return T, V
    d = (x0, y0, 0.0)                                                         # the drum
    tile("front", 0, 9, 4.6, (x0, y0, 0.55), drum=d)
    tile("above", 20, 34, 4.6, (x0, y0, 0.55), drum=d)
    tile("close", 12, 18, 2.9, (x0, y0, 0.62), drum=d)
    tile("far", 20, 9, 15.0, (x0, y0, 2.2), drum=d, friends=[("sori", x0 + 1.9, y0 - 0.6, -20, stand, "happy", None),
                                                          ("pado", x0 - 1.9, y0 - 0.6, 20, stand, "joy_open", None)])
    st = {"rarm.swing": 48, "rarm.raise": 6, "larm.raise": 8}
    tile("stick front", 0, 7, 9.5, (x0, y0, 2.5), friends=[("sori", x0, y0, 0, st, "happy", None)], sticks=["sori"])
    tile("stick side", -72, 7, 9.5, (x0, y0 + 0.3, 2.2), friends=[("sori", x0, y0 - 0.9, 0, st, "happy", None)], sticks=["sori"], drum=(x0 + 0.5, y0 + 0.95, 0.0))
    return T, {}


def main():
    group, out = sys.argv[1], sys.argv[2]
    T, V = build(group)
    who = sorted({f[0] for t in T for f in t["friends"]})
    frames, tiles, order = [], [], {}
    for i, t in enumerate(T):
        u = shots._u(t["az"], t["el"])
        cam = dict(pos=[t["tgt"][q] + u[q] * t["dist"] for q in range(3)], target=list(t["tgt"]), roll=0, fov=t["fov"], sx=0, sy=0)
        acts, rk, ex = {}, {}, {}
        for n in V:
            m = [r for r in t["rocks"] if r[0] == n]
            r = m[0] if m else (n, FAR, FAR, 0, False)
            rk[n], nk = rock(r[4], V[n])
            acts[n] = dict(loc=[r[1], r[2], 0.0], yaw=math.radians(r[3]), joints=ZERO, face=("kind" if V[n].get("dome") else "happy") if r[4] else "sleepy", vis=bool(m))
            if m and nk:
                Rz = RR.rz(r[3])
                ex["neck_" + n] = [(np.array([r[1], r[2], 0]) + Rz @ nk[0]).tolist(), RR.quat(Rz @ nk[1]), nk[2]]
        for n in who:
            m = [f for f in t["friends"] if f[0] == n]
            if not m:
                acts[n] = dict(loc=[FAR, FAR, 0], yaw=0.0, joints=ZERO, face=None, vis=False)
                continue
            _, x, y, yaw, pose, face, h = m[0]
            s, order = state(n, pose, h if isinstance(h, float) else None)
            acts[n] = dict(loc=[x, y, s["loc"][2] + (h[1] if isinstance(h, tuple) else 0.0)], yaw=math.radians(yaw), joints=s["joints"], face=face, vis=True)
        if t["drum"]:
            ex["drum"] = [list(t["drum"]), t.get("drum_q") or [1, 0, 0, 0], [1, 1, 1]]
        f0 = len(frames) + 1
        for _ in range(N):
            frames.append(dict(t=len(frames) / FPS, cut=i, cam=cam, actors=acts, heads={}, rock=rk, extra=ex))
        tiles.append(dict(id=t["id"], f0=f0, f1=f0 + N - 1, pick=f0 + N // 2, **{q: t[q] for q in ("on", "settle", "pairs", "sink", "seat", "feet") if t.get(q)}))
    ext = {n: ("neck" if n.startswith("neck") else "toy_drum") for f in frames for n in f["extra"]}
    held = {}
    for t, q in zip(T, tiles):
        for w in t["sticks"]:
            held.setdefault(w, []).append(["drum_stick", (q["f0"] - 1) / FPS, (q["f1"] - 1) / FPS])
    av = {n: ("duru" if n.startswith("duru") else n) for n in list(V) + who}
    d = dict(fps=FPS, frames=frames, set=os.environ.get("SET", "kids_hill"), look="toon3d", props=[], actors=av, joint_order=order, abs0=3.0,
             sizes={n: heights.size_of(a) for n, a in av.items()}, rock=V, no_dots=True, extra=ext, tiles=tiles, held=held)
    json.dump(d, open(out, "w"))
    print(group, len(T), "pick", ",".join(str(q["pick"]) for q in tiles))


if __name__ == "__main__":
    main()
