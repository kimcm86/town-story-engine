"""One-frame jumps of every friend's body, head and hands, over a whole film, from the bakes (no picture is drawn).
    KIDS_AVATARS=... python3 studio/reviews/one_sled/jumps.py [clip] [least=2.5] [beats ...]
A jump = the point goes at least `least` % of the picture's width in one frame, and at least 2.5 times as far as in the
frames on both sides (one or two quick frames between calm ones). Then it also says whether the film CUTS there (a cut
inside a beat is left out: everything moves). `start` / `end` = the first or last step of a beat, only one side is calm.
A hand that lets go, a fall and a tug are on the list too: look at each one, the tool does not judge."""
import importlib.util
import math
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(R, "bounce", "core")]
import anim  # noqa: E402

words = [a for a in sys.argv[1:] if not a.replace(".", "").isdigit()]
least = next((float(a) for a in sys.argv[1:] if "." in a), 2.5)
CLIP = words[0] if words else "one_sled"
spec = importlib.util.spec_from_file_location("story", os.path.join(R, "bounce", "clips", CLIP, "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(v):
    n = math.sqrt(dot(v, v)) or 1.0
    return tuple(x / n for x in v)


def on_screen(cam, p):
    """(x, y) in picture widths, or None behind the lens (9:16, fov = the height)."""
    f = unit(sub(cam["target"], cam["pos"]))
    r = unit(cross(f, (0, 0, 1)))
    u, d = cross(r, f), sub(p, cam["pos"])
    z = dot(d, f)
    if z < 0.5:
        return None
    k = 0.5 / math.tan(math.radians(cam["fov"]) / 2) / z * 16 / 9
    return dot(d, r) * k, dot(d, u) * k


def points(a, fr):
    """World places of the body's middle, the head's middle, both hands and both feet in one baked frame."""
    av, k = a.avatar, a.size
    shape, geo, nums = anim.body_shape(av), anim.limb_geo(av), anim.body_nums(av)
    if not shape or not geo:
        return {}
    parts, th, J, bend = shape[1], shape[2], fr["joints"], fr.get("bend", {})
    T = anim._euler(J["Torso"])
    c, s = math.cos(fr["yaw"]), math.sin(fr["yaw"])
    x, y, z = fr["loc"]

    def W(v):
        q = anim._mv(T, v)
        return x + q[0] * c - q[1] * s, y + q[0] * s + q[1] * c, z + th * (1 - fr.get("squash", 0.0)) + q[2]
    add = lambda n, v: tuple(i + j for i, j in zip(parts[n][0], anim._mv(anim.joint_matrix(n, J[n]), v)))
    out = {"body": W((0, 0, 0)), "head": W(add("Head", (0, 0, nums["head_half"] * k)))}
    for n in ("Left Arm", "Right Arm", "Left Leg", "Right Leg"):
        leg = n.endswith("Leg")
        tip = anim.limb_point(geo[n], geo[n]["tip"], bend.get(n, 0.0), *([bend.get(n.replace("Leg", "Foot"), 0.0)] if leg else []))
        out[n.lower().replace("arm", "hand").replace("leg", "foot")] = W(add(n, tip))
    return out


found = []
beats = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(len(st.SEGMENTS))
first = [sum(int(round((q[2] - q[1]) * st.FPS)) for q in st.SEGMENTS[:b]) for b in range(len(st.SEGMENTS))]
for b in beats:
    S = st.build(b)
    F = S.bake(st.FPS)["frames"]
    for a in S.actors:
        if a.name.startswith("_"):
            continue
        P = [points(a, f["actors"][a.name]) if f["actors"][a.name]["vis"] else {} for f in F]
        for w in P[0] or P[-1]:
            d = [None]                             # d[i] = % of the picture's width from frame i-1 to frame i, both seen by the later lens
            for i in range(1, len(F)):
                q = [on_screen(F[i]["cam"], P[j][w]) if w in P[j] else None for j in (i - 1, i)]
                seen = None not in q and abs(q[1][0]) < 0.6 and abs(q[1][1]) < 1.0
                d.append(100 * math.dist(*q) if seen and F[i]["cut"] == F[i - 1]["cut"] else None)
            i = 1
            while i < len(d):
                for n in (1, 2):                   # one quick step, or two in a row
                    run = d[i:i + n]
                    if len(run) < n or None in run or min(run) < least:
                        continue
                    side = [d[j] if 0 < j < len(d) else None for j in (i - 1, i + n)]
                    calm = [v for v in side if v is not None]
                    if calm and min(run) >= 2.5 * max(max(calm), 0.2):
                        found.append((max(run), b, i, n, a.name, w, "start" if side[0] is None else "end" if side[1] is None else "", calm))
                        i += n
                        break
                i += 1
for big, b, i, n, who, w, edge, calm in sorted(found, key=lambda q: (q[1], q[2], q[4])):
    f = first[b] + i                               # film frames counted from 1: the step f -> f+1
    print("beat %2d  f%d->%d  %5.2f s  %-6s %-10s %4.1f %% of the width in %d frame%s (beside it %s) %s" % (
        b, f, f + n, f / st.FPS, who, w, big, n, "s"[:n - 1], ", ".join("%.1f" % v for v in calm), edge))
print("%d jump(s) of %.1f %% or more in %s" % (len(found), least, CLIP))
