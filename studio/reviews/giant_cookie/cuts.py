"""Both sides of every cut between beats, in numbers (no Blender): which way body and head point, where the body and
the hands are.   python3 studio/reviews/giant_cookie/cuts.py [beats]     (3 = the cut from beat 2 into beat 3)
A jump of more than 20 deg or 0.6 studs on a friend who should just go on is a "pop"."""
import importlib.util
import math
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(R, "bounce", "core")]
import anim  # noqa: E402
spec = importlib.util.spec_from_file_location("story", os.path.join(R, "bounce", "clips", "giant_cookie", "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
sys.path.append(os.path.join(R, "bounce", "moves"))
import sledplay as SP  # noqa: E402


def state(S, t):
    out = {}
    for a in S.actors:
        a.prepare(S.duration + 0.5)
        if a.name.startswith("_"):
            continue
        p = a.sample(t)
        T, x, y, z, yw = SP._frame(a, p)
        eul = anim.joint_eulers(p)
        parts, geo = anim.body_shape(a.avatar)[1], anim.limb_geo(a.avatar)
        W = lambda v: SP._to_world(T, x, y, z, yw, v)
        way = lambda q, o: math.degrees(math.atan2(-(q[0] - o[0]), q[1] - o[1]))
        o, hd = W((0, 0, 0)), anim._mv(anim._euler(eul["Head"]), (0, 1, 0))
        d = {"body": way(W((0, 1, 0)), o), "head": way(W(hd), o), "at": W(parts["Head"][0])}
        for k, g in (("Left Arm", "larm"), ("Right Arm", "rarm")):
            q = anim._mv(anim._euler(eul[k]), anim.limb_point(geo[k], geo[k]["tip"], p[g + ".elbow"]))
            d[g] = W(tuple(parts[k][0][i] + q[i] for i in range(3)))
        out[a.name] = d
    return out


if __name__ == "__main__":
    for b in [int(v) for v in sys.argv[1:]] or range(1, 20):
        n = int(round((st.SEGMENTS[b - 1][2] - st.SEGMENTS[b - 1][1]) * 24))
        A, B = state(st.build(b - 1), (n - 1) / 24.0), state(st.build(b), 0.0)
        for w in A:
            if w in B:
                u, v = A[w], B[w]
                dd = lambda k: (v[k] - u[k] + 180) % 360 - 180
                m = lambda k: math.dist(u[k], v[k])
                pop = abs(dd("body")) > 20 or abs(dd("head")) > 20 or max(m("at"), m("larm"), m("rarm")) > 0.6
                print("cut %2d %-5s body %+4.0f  head %+4.0f deg | neck %.2f  hands %.2f %.2f studs %s" % (
                    b, w, dd("body"), dd("head"), m("at"), m("larm"), m("rarm"), "  <- pop" if pop else ""))
