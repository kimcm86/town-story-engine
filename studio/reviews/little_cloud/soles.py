"""Film 5 without Blender: height of each sole over the grass under it (studs; heel, middle, ball of the foot), shot by shot, from the bakes in segs/.
A friend who stands has one foot's lowest place at 0.03 or less; "worst" is the biggest gap under the LOWER foot while he is not in a hop.
KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/soles.py [--new] [shots]      --new: bake from the plan instead of reading segs/"""
import json
import math
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import anim  # noqa: E402
import hillmap as H  # noqa: E402
import plan_story  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "little_cloud")
NEW = "--new" in sys.argv
P = plan_story.Plan(CLIP)
for n in [int(a) for a in sys.argv[1:] if a.isdigit()] or range(1, 25):
    if not P.p["beats"][n - 1]["place"]:
        continue
    S = plan_story.build_beat(P, n - 1)
    row = []
    for who, a in S.actors.items() if isinstance(S.actors, dict) else ((q.name, q) for q in S.actors):
        res = []
        for f in range(int(S.duration * 24)):
            w = a.world(f / 24)
            fp = anim.foot_points(w["eul"], a.avatar, w.get("bend"))
            k, (x, y, z) = a.size, w["loc"]
            c, s = math.cos(w["yaw"]), math.sin(w["yaw"])
            g = []
            for leg in ("Left Leg", "Right Leg"):
                q = [fp[leg][p] for p in ("heel", "sole", "toe")]
                g.append([z + (v[2] - fp["floor"]) * k - H.ground_z(x + (v[0] * c - v[1] * s) * k, y + (v[0] * s + v[1] * c) * k) for v in q])
            res.append((min(min(g[0]), min(g[1])), g))
        mid = sorted(r[0] for r in res)
        i = max(range(len(res)), key=lambda j: res[j][0])
        row.append("%s lower foot %.2f (worst %.2f at %.2f s), feet L %.2f R %.2f" % (who, mid[len(mid) // 2], res[i][0], i / 24, *[sorted(min(r[1][j]) for r in res)[len(res) // 2] for j in (0, 1)]))
    print(n, " | ".join(row), flush=True)
