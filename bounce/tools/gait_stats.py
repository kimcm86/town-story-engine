"""Numbers for a walk / run, measured on the BAKED frames with the body's own geometry (not with what the walk
engine meant to do): where the heels and toes really are in every frame.

    stats(bake, who, f0=0, f1=None) -> dict or None (None: not a jointed kids3d friend)
        steps_per_s      contacts a second (a contact = a sole comes down)
        contact          part of the time with at least one foot planted
        air              part of the time with no foot planted
        frames_per_step  planted frames of each contact (list)
        sole_max         highest a planted sole floats above the ground (studs);  sole_min: deepest it sinks in
        slide_max        furthest a planted foot moves on the ground during one contact (studs), slide_pct (% of
                         the friend's height)
        bob              up-down travel of the hips (studs), head_bob the same for the head middle
        head_rot / torso_rot   how much the head / the torso turns and tilts in the world (deg, peak to peak)
        elbow            (min, max) elbow bend, shoulder (min, max) swing, knee_max
    python3 bounce/tools/gait_stats.py <bake.json> [who ...]      prints the table
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402

PLANT_Z = 0.02       # x body size: a sole point lower than this is on the ground
FIRM_Z = 0.008       # ... and lower than this it carries weight: it must not move at all


def _world(st, q, size=1.0):
    c, s = math.cos(st["yaw"]), math.sin(st["yaw"])
    x, y, z = st["loc"]
    return (x + q[0] * c - q[1] * s, y + q[0] * s + q[1] * c, z + q[2])


def feet(bake, who):
    """Per frame: {"Left Leg": dict(heel=(x, y, z), toe=..., ankle=...), ...} in the world, or None."""
    av = bake["actors"][who]
    size = (bake.get("sizes") or {}).get(who, 1.0)
    av = anim.sized(av, size)
    out = []
    for fr in bake["frames"]:
        st = fr["actors"][who]
        fp = anim.foot_points(st["joints"], av, st.get("bend"))
        if fp is None:
            return None
        fl = 0.0                                           # a raised floor (plan "climb": walking up a hill): the bake
        for q in st.get("feet", ()):                       # carries its height as the 5th value of each foot
            if len(q) > 4:
                fl = q[4]
        ff = st.get("feet") or ()
        if len(ff) == 2 and len(ff[0]) > 5:                # on a slope (sledplay "feet_tilt"): the ground under each foot
            row = {}
            for leg, q5 in zip(("Left Leg", "Right Leg"), ff):
                mid = 0.5 * (fp[leg]["heel"][1] + fp[leg]["toe"][1])
                row[leg] = {}
                for k, q in fp[leg].items():
                    p = _world(st, q)
                    row[leg][k] = (p[0], p[1], p[2] - q5[4] - math.tan(math.radians(q5[5])) * (q[1] - mid))
            out.append(row)
            continue
        out.append({leg: {k: (lambda p: (p[0], p[1], p[2] - fl))(_world(st, q)) for k, q in fp[leg].items()}
                    for leg in ("Left Leg", "Right Leg")})
    return out


HSCALE = {}        # who -> size (set by the caller when the friend is not size 1)


def stats(bake, who, f0=0, f1=None):
    fps = bake["fps"]
    ft = feet(bake, who)
    if ft is None:
        return None
    fr = bake["frames"]
    f1 = len(fr) if f1 is None else min(f1, len(fr))
    size = (bake.get("sizes") or {}).get(who, 1.0)
    av = anim.sized(bake["actors"][who], size)
    shape = anim.body_shape(av)
    height = 4.9 * size
    try:
        height = max(c[2] for c in [[0, 0, shape[1]["Head"][0][2] + shape[1]["Head"][2][2] + shape[1]["Head"][1][2] + shape[2]]])
    except Exception:
        pass
    thr = PLANT_Z * size
    firm = FIRM_Z * size
    on = {leg: [] for leg in ("Left Leg", "Right Leg")}
    contacts = []                                      # dict(leg, f0, f1, slide, zmax, zmin)
    for leg in on:
        cur = None
        for i in range(f0, f1):
            d = ft[i][leg]
            zh, zt = d["heel"][2], d["toe"][2]
            pl = min(zh, zt) < thr
            on[leg].append(pl)
            if pl:
                pts = []
                if zh < thr:
                    pts.append(d["heel"])
                if zt < thr:
                    pts.append(d["toe"])
                if cur is None:
                    cur = dict(leg=leg, f0=i, f1=i, slide=0.0, zmax=min(zh, zt), zmin=min(zh, zt), prev=d, path=0.0)
                    contacts.append(cur)
                else:
                    pd = cur["prev"]
                    mv = []                            # a point that is down in both frames must not move
                    for k in ("heel", "toe"):
                        if d[k][2] < firm and pd[k][2] < firm:
                            mv.append(math.dist(d[k][:2], pd[k][:2]))
                    if mv:
                        cur["path"] += min(mv)
                    cur["slide"] = cur["path"]
                    cur["f1"] = i
                    cur["zmax"], cur["zmin"] = max(cur["zmax"], min(zh, zt)), min(cur["zmin"], min(zh, zt))
                    cur["prev"] = d
            else:
                cur = None
    nfr = f1 - f0
    both = [on["Left Leg"][k] or on["Right Leg"][k] for k in range(nfr)]
    starts = [c for c in contacts if c["f0"] > f0]
    whole = [c for c in contacts if c["f0"] > f0 and c["f1"] < f1 - 1]
    hipz, headz, hrot, trot, elb, shl, knee = [], [], [], [], [], [], []
    for i in range(f0, f1):
        st = fr[i]["actors"][who]
        e = st["joints"]
        T = anim._euler(e["Torso"])
        Hm = anim._mm(T, anim._euler(e["Head"]))
        hipz.append(st["loc"][2] + anim._mv(T, shape[1]["Left Leg"][0])[2] / 2 + anim._mv(T, shape[1]["Right Leg"][0])[2] / 2 + shape[2])
        hp = shape[1]["Head"]
        hc = anim._mv(Hm, hp[2])
        sz_ = shape[1]["Head"][0][2] / max(1e-6, anim.body_shape(str(fr[i]["actors"][who].get("avatar", who)))[1]["Head"][0][2]) \
            if False else 1.0
        headz.append(st["loc"][2] + anim._mv(T, hp[0])[2] + hc[2] + shape[2]
                     + (st.get("bend") or {}).get("Head", 0.0) * HSCALE.get(who, 1.0))
        hrot.append((math.degrees(math.asin(max(-1, min(1, Hm[2][1])))), math.degrees(math.asin(max(-1, min(1, Hm[2][0])))),
                     math.degrees(math.atan2(Hm[1][0], Hm[0][0]))))
        trot.append((math.degrees(math.asin(max(-1, min(1, T[2][1])))), math.degrees(math.asin(max(-1, min(1, T[2][0])))),
                     math.degrees(math.atan2(T[1][0], T[0][0]))))
        b = st.get("bend") or {}
        elb.append(b.get("Left Arm", 0.0))
        knee.append(max(b.get("Left Leg", 0.0), b.get("Right Leg", 0.0)))
        shl.append(math.degrees(e["Left Arm"][0]))

    def pp(rows):
        return max(max(r[k] for r in rows) - min(r[k] for r in rows) for k in range(3))

    dur = nfr / fps
    return dict(
        steps_per_s=((len(starts) - 1) * fps / (max(c["f0"] for c in starts) - min(c["f0"] for c in starts))
                     if len(starts) > 1 and max(c["f0"] for c in starts) > min(c["f0"] for c in starts)
                     else (len(starts) / dur if dur > 0 else 0.0)),
        contact=sum(both) / max(1, nfr), air=1 - sum(both) / max(1, nfr),
        frames_per_step=[c["f1"] - c["f0"] + 1 for c in whole],
        sole_max=max([c["zmax"] for c in contacts] or [0.0]), sole_min=min([c["zmin"] for c in contacts] or [0.0]),
        slide_max=max([c["slide"] for c in whole] or [0.0]),
        slide_pct=100 * max([c["slide"] for c in whole] or [0.0]) / height, height=height,
        bob=max(hipz) - min(hipz), head_bob=max(headz) - min(headz), head_rot=pp(hrot), torso_rot=pp(trot),
        elbow=(min(elb), max(elb)), shoulder=(min(shl), max(shl)), knee_max=max(knee),
        contacts=[(c["leg"][0], c["f0"], c["f1"], round(c["slide"], 3)) for c in contacts])


def line(who, s):
    fps_ = s["frames_per_step"]
    return ("%-7s %.2f steps/s | planted %2.0f%% air %2.0f%% | frames/contact %s (min %s) | sole %.3f..%.3f | slide %.3f "
            "(%.1f%% of height) | hip bob %.2f head bob %.2f | head turns %.1f deg, torso %.1f | elbow %.0f-%.0f "
            "shoulder %.0f..%.0f knee max %.0f"
            % (who, s["steps_per_s"], 100 * s["contact"], 100 * s["air"],
               ("%.1f" % (sum(fps_) / len(fps_))) if fps_ else "-", min(fps_) if fps_ else "-", s["sole_min"],
               s["sole_max"], s["slide_max"], s["slide_pct"], s["bob"], s["head_bob"], s["head_rot"], s["torso_rot"],
               s["elbow"][0], s["elbow"][1], s["shoulder"][0], s["shoulder"][1], s["knee_max"]))


if __name__ == "__main__":
    b = json.load(open(sys.argv[1]))
    for who in (sys.argv[2:] or list(b["actors"])):
        s = stats(b, who)
        if s:
            print(line(who, s))
