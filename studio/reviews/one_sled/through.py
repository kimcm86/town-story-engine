"""Feet and hips that go through the sled (no Blender): per beat and friend, the frames in which a foot or the bottom is
inside the deck.   python3 studio/reviews/one_sled/through.py [beats]"""
import json
import os
import sys

sys.argv, want = sys.argv[:1] + ["1"], [int(v) for v in sys.argv[1:]] or list(range(20))
import cuts as C  # noqa: E402
import math  # noqa: E402
import plan_story as P  # noqa: E402

PL = json.load(open(os.path.join(C.R, "bounce", "clips", "one_sled", "plan.json")))
for b in want:
    pr = next((q for q in PL["beats"][b]["props"] if q.get("name") == "sled"), None)
    if not pr:
        continue
    S = C.st.build(b)
    for a in [q for q in S.actors if not q.name.startswith("_")]:
        a.prepare(S.duration + 0.5)
        bad = []
        for f in range(int(round(S.duration * 24))):
            t = f / 24.0
            x, y, z, yaw, pi = P._prop_at(pr, t, float)
            p = a.sample(t)
            T, ax, ay, az, yw = C.SP._frame(a, p)
            th = C.anim.body_shape(a.avatar)[2]
            W = lambda v: C.SP._to_world(T, ax, ay, az, yw, v)
            fp = C.anim.foot_points(C.anim.joint_eulers(p), a.avatar, C.anim.bends(p))
            w = a.world(t)
            cw, sw = math.cos(w["yaw"]), math.sin(w["yaw"])
            pts = [(w["loc"][0] + q[k][0] * cw - q[k][1] * sw, w["loc"][1] + q[k][0] * sw + q[k][1] * cw, w["loc"][2] + q[k][2])
                   for n, q in fp.items() if n != "floor" for k in ("toe", "heel")]
            d = 0.0
            for q in pts:
                u = C.anim._mv(C.anim._mm(C.anim._rx(-math.radians(pi)), C.anim._rz(-math.radians(yaw))), (q[0] - x, q[1] - y, q[2] - z))
                if abs(u[0]) < 1.4 and -5.0 < u[1] < 4.6:
                    d = max(d, 0.42 - u[2])
            if d > 0.08:
                bad.append((f, round(d, 2)))
        if bad:
            print("beat %2d %-5s feet in the deck: %s" % (b, a.name, bad))
