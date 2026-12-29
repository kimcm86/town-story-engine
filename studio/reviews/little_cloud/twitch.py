"""Film 5 without Blender: joints that jump for one picture and come back (a stutter), shot by shot.
KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/twitch.py [shots]"""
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
        q = [f["actors"][who]["joints"] for f in F]
        for j in q[0]:
            for ax in range(3):
                v = [math.degrees(x[j][ax]) for x in q]
                for k in range(1, len(v) - 1):
                    a, b = v[k] - v[k - 1], v[k] - v[k + 1]
                    if a * b > 0 and min(abs(a), abs(b)) > 5:
                        out.append("%s %s %.2f s %+.0f" % (who, j, k / 24, min(a, b, key=abs)))
    print(n, "; ".join(out) or "ok", flush=True)
