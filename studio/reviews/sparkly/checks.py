"""Film 6 without Blender, every frame of every shot, numbers only.   KIDS_AVATARS=... python3 studio/reviews/sparkly/checks.py [shots]
face: smallest distance of a face (no ears) to the picture's edge, lowest chin, smallest gap between two faces side by side, and how much of a
face a nearer head covers; "no feeling": a line spoken with the plain face "talk", or a friend in the picture whose face does not change while it is said; feet: how far a sole on the snow wanders in 1/3 s and how low / high the lowest sole is; jerk: biggest turn of a joint in one frame."""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes")] + [W]
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))
import cloudplay as C  # noqa: E402
import plan_story  # noqa: E402
import sparkly_layout as L  # noqa: E402
NUMS = [n for n in range(1, 27) if n != 21]
TOP = [C.L.TOP[0], C.L.TOP[1], C.L.TOP_Z]                        # cloudplay counts from film 5's hilltop
NOFACE = (4, 20, 24)
P = plan_story.Plan(os.environ.get("SPARKLY_CLIP") or os.path.join(W, "bounce", "clips", "sparkly_footprints"))      # SPARKLY_CLIP: a folder written by mkplan.py <folder>
bad = 0
LIPS = json.load(open(os.path.join(P.clip, "lips.json"), encoding="utf8"))
CUTS = [b[1:3] for b in plan_story.load(P.clip)[1]]
BACKS = (23,)                                                # seen from behind: no faces
for n in [int(v) for v in sys.argv[1:]] or NUMS:
    S = plan_story.build_beat(P, NUMS.index(n))
    F = S.bake(24)["frames"]
    A = {a.name: a for a in S.actors if a.name in P.p["beats"][NUMS.index(n)]["place"]}
    c0, c1 = CUTS[NUMS.index(n)]
    for ln in LIPS if n not in NOFACE[:2] + BACKS else ():
        said = [f for k, f in enumerate(F) if max(c0, ln["t0"] - 0.1) <= c0 + k / 24 <= min(c1, ln["t1"] + 0.45)]
        if min(c1, ln["t1"]) - max(c0, ln["t0"]) < 0.25:
            continue
        for m in A:
            seen = [f["actors"][m].get("face") for f in said]
            if (m == ln["who"] and "talk" in seen) or (m != ln["who"] and len(set(seen)) < 2):
                print("   no feeling: S%02d %s, \"%s\": only %s" % (n, m, ln["text"], sorted({str(v) for v in seen})))
    edge, chin, gap, cov, where = {}, {}, (9, ""), {}, {}
    for k, f in enumerate(F):
        c = f["cam"]
        cam = dict(pos=c["pos"], target=c["target"], fov=c["fov"]) if "pos" in c else L.cam_dict(c)
        q = [u - v for u, v in zip(cam["target"], cam["pos"])]
        ln = math.hypot(q[0], q[1]) or 1
        rt = (q[1] / ln, -q[0] / ln)
        B = {}
        for m, a in A.items():
            half, _e, lo, hi = L.FACE[m]
            h0 = C.head(a, k / 24)[1]
            h = lambda p, h0=h0: h0(p) + TOP      # noqa: E731
            p = [float(v) for v in h((0, 0.35, (lo + hi) / 2))]
            b = [L.project(cam, (p[0] + s * half * rt[0], p[1] + s * half * rt[1], p[2]))[0] for s in (-1, 1)]
            y = [L.project(cam, [float(v) for v in h((0, 0.8, z))])[1] for z in (hi, lo)]
            B[m] = (b[0], b[1], min(y), max(y), math.dist(p, cam["pos"]))
        for m, b in B.items():
            e_ = min(b[0], 1 - b[1], b[2])
            if e_ < edge.get(m, (9,))[0]:
                edge[m] = (e_, k / 24)
            chin[m] = max(chin.get(m, 0), b[3])
            for o, d in B.items():
                if o != m:
                    if d[4] < b[4] and d[2] < b[3] and d[3] > b[2]:
                        cv = max(0, min(b[1], d[1]) - max(b[0], d[0])) / (b[1] - b[0])
                        if cv > cov.get(m, (0.02,))[0]:
                            cov[m] = (cv, o, k / 24)
                    g = max(b[0], d[0]) - min(b[1], d[1])
                    if g < gap[0]:
                        gap = (g, "%s/%s at %.2f" % (m, o, k / 24))
    feet, jerk = [], (0, "")
    for m in A:
        q = [f["actors"][m] for f in F]
        if not q[0].get("feet"):
            continue
        slide, at, lo, hi = 0, 0, 9, -9
        for k in range(len(q)):
            z = min(q[k]["feet"][i][2] for i in (0, 1))
            lo, hi = min(lo, z), max(hi, z)
            if k + 4 < len(q):
                for i in (0, 1):
                    if all(q[j]["feet"][i][3] and q[j]["feet"][i][2] < 0.06 for j in range(k, k + 5)):
                        d = math.dist(q[k]["feet"][i][:2], q[k + 4]["feet"][i][:2])
                        if d > slide:
                            slide, at = d, k
        feet.append("%s slide %.2f@%.2f sole %.2f..%.2f" % (m, slide, at / 24, lo, hi))
        for k in range(1, len(q)):
            for j, v in q[k]["joints"].items():
                d = max(abs((math.degrees(x - y) + 180) % 360 - 180) for x, y in zip(v, q[k - 1]["joints"][j]))
                if d > jerk[0]:
                    jerk = (d, "%s %s at %.2f" % (m, j, k / 24))
    print("S%02d" % n, end=" ")
    if n not in NOFACE:
        print("edge", " ".join("%s %.0f@%.1f" % (m[:2], 100 * v[0], v[1]) for m, v in edge.items()), "| chin %.0f" % (100 * max(chin.values() or [0])), "| gap %.0f %s" % (100 * gap[0], gap[1]) if len(B) > 1 else "", "| covered", {m: "%.0f%% by %s@%.1f" % (100 * v[0], v[1][:2], v[2]) for m, v in cov.items()}, end=" ")
    print("| jerk %.0f %s" % jerk, "\n     feet", "; ".join(feet), flush=True)
