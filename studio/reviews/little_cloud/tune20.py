"""Film 5, shot 20: finds the start and speed of Pipo's run with no foot slide, few steps a second and the turn finished before the puff.
KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/tune20.py    (no Blender, about 4 minutes; after new voices: mkplan.py, this, mkplan.py)
Writes run20.json, which mkplan.py reads."""
import copy
import itertools
import json
import math
import os
import re
import sys

H = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(H)))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import motion_check  # noqa: E402
import plan_story  # noqa: E402

P = plan_story.Plan(os.path.join(W, "bounce", "clips", "little_cloud"))
b = P.p["beats"][19]
base = copy.deepcopy(b)
now = json.load(open(os.path.join(H, "run20.json")))
run = next(d for d in base["do"] if d["who"] == "pipo" and d["do"] == "scurry")
turn = next(d for d in base["do"] if d["who"] == "pipo" and d["do"] == "turn")
t0 = run["at"] - now["after"]
num = lambda m, k, r: max([float(re.search(r, x).group(1)) for x in m if k in x] or [0.0])      # noqa: E731
best = None
for v, dt in itertools.product((4.0, 4.2, 4.4, 4.5, 4.6), [x / 100 for x in range(-4, 13, 2)]):
    b.clear()
    b.update(copy.deepcopy(base))
    next(d for d in b["do"] if d["who"] == "pipo" and d["do"] == "scurry").update(speed=v, at=round(t0 + dt, 3))
    S = plan_story.build_beat(P, 19)
    m = motion_check.check(S, b)
    q = S.bake(24)["frames"]
    off = abs(math.degrees(q[int((turn["at"] + 0.46) * 24)]["actors"]["pipo"]["yaw"]) - turn["yaw"])      # at the puff
    score = (off > 15) * 100 + 50 * sum("JERK" in x for x in m) + 5 * num(m, "SLIDE", r"slides ([\d.]+)") + 3 * num(m, "STEPS", r"takes ([\d.]+)")
    if best is None or score < best[0]:
        best = (score, v, dt, m)
        print("%.1f speed %.1f start %+.2f %s" % (score, v, dt, m), flush=True)
    if score == 0:
        break
json.dump({"after": best[2], "speed": best[1]}, open(os.path.join(H, "run20.json"), "w"))
