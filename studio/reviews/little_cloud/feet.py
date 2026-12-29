"""Film 5 without Blender: how far each foot wanders while its friend stands still (studs), shot by shot.
KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/feet.py [shots]"""
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story  # noqa: E402

P = plan_story.Plan(os.path.join(W, "bounce", "clips", "little_cloud"))
for n in [int(a) for a in sys.argv[1:]] or range(1, 25):
    F = plan_story.build_beat(P, n - 1).bake(24)["frames"]
    out = []
    for who in P.p["beats"][n - 1]["place"]:
        q = [f["actors"][who] for f in F]
        worst = lift = 0.0
        at = 0
        for k in range(len(q) - 8):
            a, b = q[k], q[k + 8]
            if max(math.dist(q[j]["loc"][:2], a["loc"][:2]) for j in range(k, k + 9)) > 0.75 or max(q[j]["loc"][2] for j in range(k, k + 9)) - a["loc"][2] > 0.15 or abs(a["yaw"] - b["yaw"]) > 0.03:
                continue                                            # he walks, hops or turns
            for i in (0, 1):
                d = math.dist(a["feet"][i][:2], b["feet"][i][:2])
                if d > worst:
                    worst, at = d, k
                lift = max(lift, min(a["feet"][0][2], a["feet"][1][2]))
        out.append("%s %.2f at %.2f s, both up %.2f" % (who, worst, at / 24, lift))
    print(n, " | ".join(out), flush=True)
