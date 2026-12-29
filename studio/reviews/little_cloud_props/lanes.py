"""lanes.py <layout.json>: the sight lanes of film 5 for the set kids_hill_cloud: for every shot of the VP's layout a triangle
(camera, left end, right end of the friends it shows, 3 studs wider on both sides), in the hill's own x, y. Prints the list to paste
into bounce/render/setlib/kids_hill_cloud.py, and which hand-set trees of kids_hill stand inside."""
import json
import math
import re
import sys

TOP = (180.0, -14.0)
out = []
for s in json.load(open(sys.argv[1]))["shots"]:
    c, fr = s["camera"], s["friends"]
    if not fr:
        continue
    a, e = math.radians(c["az"]), math.radians(c.get("el", 0))
    u = (-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e))
    cam = (TOP[0] + c["tx"] + u[0] * c["dist"], TOP[1] + c["ty"] + u[1] * c["dist"])
    r = (math.cos(a), math.sin(a))                       # across the picture
    pts = [(TOP[0] + f["place"][0], TOP[1] + f["place"][1]) for f in fr.values()] + [(TOP[0] + c["tx"], TOP[1] + c["ty"])]
    side = [(p[0] - cam[0]) * r[0] + (p[1] - cam[1]) * r[1] for p in pts]
    deep = max((p[0] - cam[0]) * -u[0] + (p[1] - cam[1]) * -u[1] for p in pts) + 2.0
    half = math.tan(math.radians(c["fov"] / 2)) * 9 / 16 * deep + 1.0      # the whole width of the picture at the friends
    lo, hi = min(min(side) - 3.0, -half), max(max(side) + 3.0, half)
    out.append((s["shot"], tuple(round(v, 1) for v in cam), tuple(round(cam[i] - u[i] * deep + r[i] * lo, 1) for i in (0, 1)),
                tuple(round(cam[i] - u[i] * deep + r[i] * hi, 1) for i in (0, 1))))
print("LANES = [" + ",\n         ".join("(%s, %s, %s)" % t[1:] for t in out) + "]   # shots " + ", ".join(t[0] for t in out))
src = open(__file__.replace("studio/reviews/little_cloud_props/lanes.py", "bounce/render/setlib/kids_hill.py")).read()
ns = {}
for k in ("TREES", "SAPLINGS"):
    exec(re.search(r"^%s = \[.*?\]$" % k, src, re.S | re.M).group(0), ns)


def inside(x, y, pad):
    for _n, c, a, b in out:
        d = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in ((c, a), (a, b), (b, c))]
        ln = [math.dist(p, q) for p, q in ((c, a), (a, b), (b, c))]
        e = [v / l for v, l in zip(d, ln)]
        if all(v > -pad for v in e) or all(v < pad for v in e):
            return _n
    return None


for k in ("TREES", "SAPLINGS"):
    for t in ns[k]:
        n = inside(t[0], t[1], 6.0)
        if n or math.dist(t[:2], TOP) < 60:
            print(k, t[:2], "dist from top %.0f" % math.dist(t[:2], TOP), "INSIDE lane of shot " + n if n else "clear")
