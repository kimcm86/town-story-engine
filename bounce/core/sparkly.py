"""Film 6 "The Sparkly Footprints": where every shining print lies. Pure python (no Blender), read by the set
(render/setlib/sparkly_snow.py), the layouts (scenes/sparkly_layout.py) and the sheets.

The four shapes are slices of the friends' real soles (sparkly_feet.json: outline in studs at the friend's film size,
toes toward +y, the foot on the +x side; the other foot is its mirror). Wobi has three toes, and so has Moko, bigger.
A print = dict(who, x, y, yaw, left, scale); yaw as for a friend: toes point along (-sin yaw, cos yaw)."""
import json
import math
import os

FEET = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sparkly_feet.json")))
TREE = (0.0, 0.0)
TRAIL = ((20.0, 9.0), (4.0, 2.0))
N_TRAIL = 12                       # 16 (storyboard) stood so close (1.16) that shot 4 was full of prints; now 1.59 apart
RIDDLE = 1.05                       # Wobi's prints may be drawn 1.05 times bigger, no more
STEP = dict(wobi=0.48, moko=0.60, lolo=0.38, tavi=0.44)       # a foot's middle from the walking line
STEM = math.degrees(math.atan2(TRAIL[0][1] - TRAIL[1][1], TRAIL[0][0] - TRAIL[1][0]))      # the stem's direction from the tree
PETALS = (("moko", STEM + 135), ("wobi", STEM + 225), ("lolo", STEM + 45), ("tavi", STEM + 315))
PETAL = dict(r0=4.7, r1=12.9, half=3.4, drop=0.50)      # from the tree out to the tip; "drop" > 0: narrow at the tree, round outside


def _put(who, x, y, fx, fy, left, off=None, scale=1.0):
    """a print of `who` beside the line point (x, y), toes along (fx, fy)"""
    o = STEP[who] if off is None else off
    sx, sy = (-fy, fx) if left else (fy, -fx)                 # left / right of the walking direction
    return dict(who=who, x=x + sx * o, y=y + sy * o, yaw=math.degrees(math.atan2(-fx, fy)), left=left, scale=scale)


def trail():
    """the riddle: Wobi's steps from the wood to the tree, first = far from the tree"""
    (x0, y0), (x1, y1) = TRAIL
    L = math.hypot(x1 - x0, y1 - y0)
    fx, fy = (x1 - x0) / L, (y1 - y0) / L
    return [_put("wobi", x0 + (x1 - x0) * i / (N_TRAIL - 1), y0 + (y1 - y0) * i / (N_TRAIL - 1), fx, fy, i % 2 == 0, 0.38, RIDDLE)
            for i in range(N_TRAIL)]


def petal_line(angle, n=400, **kw):
    """the closed line a friend hops: out from the tree, round, and back in"""
    P = dict(PETAL, **kw)
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    out = []
    for k in range(n):
        u = 2 * math.pi * k / n
        r = P["r0"] + (P["r1"] - P["r0"]) * (1 - math.cos(u)) / 2
        w = P["half"] * math.sin(u) * (1.0 - P["drop"] * math.cos(u))
        out.append((r * c - w * s, r * s + w * c))
    return out


def petals(pair=True, gap=0.29, **kw):
    """every friend's prints on his own petal: hops, both feet side by side (pair) or steps in turn"""
    out = []
    for who, ang in PETALS:
        line = petal_line(ang, **kw)
        line.append(line[0])
        d = [0.0]
        for p, q in zip(line, line[1:]):
            d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        pitch = FEET[who]["print_length"] + gap
        n = int(round(d[-1] / pitch))
        j = 0
        for k in range(n):
            t = d[-1] * (k + 0.5) / n
            while d[j + 1] < t:
                j += 1
            u = (t - d[j]) / (d[j + 1] - d[j])
            p, q = line[j], line[j + 1]
            x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            f = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
            for left in ((True, False) if pair else (k % 2 == 0,)):
                out.append(_put(who, x, y, *f, left, STEP[who] if pair else STEP[who] * 0.5))
    return out


def under_foot(who, x, y, yaw, left):
    """the print that lies exactly under a foot of `who` standing at (x, y, yaw)"""
    a = math.radians(yaw)
    fx, fy = FEET[who]["foot_centre"]
    fx = -fx if left else fx
    return dict(who=who, x=x + fx * math.cos(a) - fy * math.sin(a), y=y + fx * math.sin(a) + fy * math.cos(a), yaw=yaw, left=left, scale=1.0)
