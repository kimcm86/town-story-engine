"""Numbers behind the pictures (no Blender): how far a holding hand is from its place, and jumps of the head
or a hand from frame to frame.   python3 studio/reviews/one_sled/hands.py [beats]"""
import importlib.util
import math
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(R, "bounce", "core")]
import anim  # noqa: E402
spec = importlib.util.spec_from_file_location("story", os.path.join(R, "bounce", "clips", "one_sled", "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
sys.path.append(os.path.join(R, "bounce", "moves"))
import sledplay as SP  # noqa: E402

for b in [int(v) for v in sys.argv[1:]] or range(20):
    S = st.build(b)
    n = int(round((st.SEGMENTS[b][2] - st.SEGMENTS[b][1]) * 24))
    for a in S.actors:
        if a.name.startswith("_"):
            continue
        for h in getattr(a, "_holds", []):
            h["open"].clear()
        pts = {}
        for f in range(n + 1):
            p = a.sample(f / 24.0)
            T, x, y, z, yw = SP._frame(a, p)
            eul = anim.joint_eulers(p)
            parts, geo = anim.body_shape(a.avatar)[1], anim.limb_geo(a.avatar)
            ride = a.ride_fn(f / 24.0) if getattr(a, "ride_fn", None) else (0, 0, 0)
            pts.setdefault("head", []).append(SP._to_world(T, x, y, z, yw, anim.body_shape(a.avatar)[1]["Head"][0]))
            for k, g in (("Left Arm", "larm"), ("Right Arm", "rarm")):
                q = anim._mv(anim._euler(eul[k]), anim.limb_point(geo[k], geo[k]["tip"], p[g + ".elbow"]))
                pts.setdefault(g, []).append(SP._to_world(T, x, y, z, yw, tuple(parts[k][0][i] + q[i] for i in range(3))))
            pts.setdefault("ride", []).append(ride)
        for h in getattr(a, "_holds", []):             # the hand as it is drawn (after the face-clear rule of the arms)
            for g, fn in (("larm", h["left"]), ("rarm", h["right"])):
                w = [(math.dist(pts[g][f], fn(f / 24.0)), f / 24.0) for f in range(n + 1)
                     if fn is not None and h["t0"] + 0.42 <= f / 24.0 <= h["t1"] and fn(f / 24.0)[0] != "self"]
                if w and max(w)[0] > 0.45:
                    print("beat %2d %-5s %s drawn up to %.2f from its place at %.2f (mean %.2f)" % (
                        b, a.name, g, *max(w), sum(v for v, _ in w) / len(w)))
            o = [(g, t) for t, g in h["open"] if h["t0"] + 0.2 <= t <= h["t1"]]
            if o and max(o)[0] > 0.08:
                t = max(o)[1]
                for side, fn, k in ((-1, h["left"], "Left Arm"), (1, h["right"], "Right Arm")):
                    if fn is not None and fn(t)[0] != "self":
                        p = a.sample(t)
                        T, x, y, z, yw = SP._frame(a, p)
                        sh = SP._to_world(T, x, y, z, yw, anim.body_shape(a.avatar)[1][k][0])
                        d = [fn(t)[i] - sh[i] for i in range(3)]
                        print("        %s: from the shoulder %.2f right, %.2f ahead, %.2f up (arm %.2f)" % (
                            k, d[0] * math.cos(yw) + d[1] * math.sin(yw), -d[0] * math.sin(yw) + d[1] * math.cos(yw), d[2],
                            anim.body_nums(a.avatar)["arm"]))
                print("beat %2d %-5s hold %.2f-%.2f: hand up to %.2f off at %.2f" % (b, a.name, h["t0"], h["t1"], *max(o)))
        for k in ("head", "larm", "rarm"):
            q = pts[k]
            for f in range(2, len(q)):
                j = math.dist(q[f], tuple(2 * q[f - 1][i] - q[f - 2][i] for i in range(3)))
                if j > (0.42 if k == "head" else 0.62):
                    print("beat %2d %-5s %s jerks %.2f studs at f%d" % (b, a.name, k, j, f + 1))
