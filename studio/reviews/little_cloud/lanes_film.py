"""lanes_film.py: the sight lanes of the FILM's cameras (plan.json; first, middle and last view of a shot) for bounce/render/setlib/kids_hill_cloud.py.
Prints how much of the present LANES covers them (30 Dec: 100 % everywhere; if not, add the lane it prints). The rule is the one of little_cloud_props/lanes.py."""
import importlib.util, json, math, os, re, sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SET = os.path.join(W, "bounce", "render", "setlib", "kids_hill_cloud.py")
out, names = [], []
for n, b in enumerate(json.load(open(os.path.join(W, "bounce", "clips", "little_cloud", "plan.json")))["beats"], 1):
    if not b["place"]:
        continue
    seen = set()
    for _t, c in b["shots"][0]["view"]:
        a, e = math.radians(c["az"]), math.radians(c["el"])
        u, r = (-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e)), (math.cos(a), math.sin(a))
        cam = (c["tx"] + u[0] * c["dist"], c["ty"] + u[1] * c["dist"])
        pts = [p[:2] for p in b["place"].values()] + [(c["tx"], c["ty"])]
        side = [(p[0] - cam[0]) * r[0] + (p[1] - cam[1]) * r[1] for p in pts]
        deep = max(-(p[0] - cam[0]) * u[0] - (p[1] - cam[1]) * u[1] for p in pts) + 2.0
        half = math.tan(math.radians(c["fov"] / 2)) * 9 / 16 * deep + 1.0
        lo, hi = min(min(side) - 3.0, -half), max(max(side) + 3.0, half)
        lane = tuple(tuple(round(v, 1) for v in p) for p in (cam, *[(cam[0] - u[0] * deep + r[0] * q, cam[1] - u[1] * deep + r[1] * q) for q in (lo, hi)]))
        if lane not in seen and not any(all(math.dist(p, q) < 1.0 for p, q in zip(lane, o)) for o in seen):
            seen.add(lane)
            out.append(lane)
            names.append(n)


def inside(p, tri, pad=2.5):
    c, a, b = tri
    d = [((q[0] - o[0]) * (p[1] - o[1]) - (q[1] - o[1]) * (p[0] - o[0])) / math.dist(o, q) for o, q in ((c, a), (a, b), (b, c))]
    return all(v > -pad for v in d) or all(v < pad for v in d)


src = open(SET, encoding="utf8").read()
old = eval(re.search(r"^LANES = (\[.*?\)\])", src, re.S | re.M).group(1))
for n, (c, a, b) in zip(names, out):
    free = [any(inside([c[i] + (a[i] + (b[i] - a[i]) * v - c[i]) * u for i in (0, 1)], o) for o in old) for u in (0.1, 0.3, 0.5, 0.7, 0.9) for v in (0.0, 0.25, 0.5, 0.75, 1.0)]
    print("shot %2d: %3d %% of the sight in the set's lanes" % (n, 100 * sum(free) / len(free)), "" if all(free) else (c, a, b))
