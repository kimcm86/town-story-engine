"""The ground of the kids_hill set (pure python + numpy, no Blender): staging, checks and the set itself read it here.

    import hillmap
    hillmap.ground_z(x, y)        height of the grass at (x, y), studs. Exactly the drawn surface (the set's mesh is
                                  this same 1-stud grid), so a friend put at z = ground_z(x, y) stands on it.
    hillmap.slope_deg(x, y)       how steep the ground is there (degrees) and which way is downhill (unit x, y)
    hillmap.line_xy(name, t)      a point on a walking line, t = 0 .. 1:  "slope" (top -> foot, the cookie's roll),
                                  "ridge" (slope top -> below the summit, the rock's walk), "spine" (foot -> summit)
    hillmap.line_len(name)        its length in studs
    hillmap.PLACES                named spots (x, y, z): foot, rest, tree, slope_foot, slope_mid, slope_top,
                                  ridge_a, ridge_mid, ridge_b, top, house_door
    hillmap.spine_d(x, y)         distance from the walking spine (things that stand keep away from it)

The lie of the land (studs; the default camera is on the +y side looking toward -y, so +x is screen LEFT):
    foot         flat ground (z 0) round the origin, about 14 each way: the resting place, with the big tree behind it
    long slope   from the foot at (12, 0) up to (96, 0, z 22): 84 long, about 15 degrees (17 in the middle); the hill
                 falls away on both sides of this line, so from the side the runners are against the sky
    ridge path   from the slope's top along the crest to (162, -12, z 26.5): nearly level, a small dip in the middle
    hilltop      a round top at (180, -14, z 30), about 8 studs of nearly flat ground: the view
    round it     low grassy rises (the mushroom house stands on one at (56, -64)), then flat meadow
"""
import math

import numpy as np

# spine: (x, y, z, r, L). r = how wide the top is rounded, L = how slowly the sides fall (bigger = gentler)
SPINE = [(12.0, 0.0, 0.0, 10.0, 34.0), (28.0, 0.0, 2.2, 10.0, 34.0), (46.0, 0.5, 7.5, 10.0, 34.0),
         (64.0, 1.0, 13.5, 10.0, 34.0), (82.0, 0.5, 19.0, 9.0, 33.0), (96.0, 0.0, 22.0, 7.0, 31.0),
         (112.0, -3.0, 23.2, 6.0, 30.0), (128.0, -6.0, 22.6, 6.0, 30.0), (146.0, -9.0, 24.0, 6.0, 30.0),
         (162.0, -12.0, 26.5, 8.0, 31.0), (180.0, -14.0, 30.0, 13.0, 34.0)]
# low rises round the hill: (x, y, height, r, L)
RISES = [(56.0, -64.0, 6.5, 12.0, 17.0), (96.0, -100.0, 10.0, 10.0, 22.0), (124.0, -70.0, 8.0, 8.0, 20.0),
         (168.0, -84.0, 9.0, 8.0, 22.0), (222.0, -44.0, 8.0, 8.0, 20.0), (70.0, 72.0, 6.0, 8.0, 20.0),
         (140.0, 78.0, 8.0, 10.0, 22.0), (208.0, 48.0, 7.0, 8.0, 20.0), (-46.0, -56.0, 6.0, 8.0, 18.0),
         (-56.0, 46.0, 5.0, 8.0, 18.0), (18.0, -44.0, 3.5, 6.0, 14.0), (10.0, 62.0, 3.0, 7.0, 15.0)]
X0, X1, Y0, Y1 = -100.0, 270.0, -140.0, 120.0      # the modelled ground (1-stud grid); flat (0) outside it
HOUSE = (56.0, -64.0)
PADS = [(HOUSE[0], HOUSE[1], 9.0, 16.0)]             # level ground: (x, y, flat radius, back to the slope by this radius)
_G = {}


def _smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def _spine_pts():
    """The spine as points one stud apart: columns x, y, z, r, L (a smooth curve through SPINE)."""
    if "sp" not in _G:
        P = np.array(SPINE, float)
        out = []
        n = len(P)
        for i in range(n - 1):
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
            steps = max(2, int(round(math.hypot(p2[0] - p1[0], p2[1] - p1[1]))))
            for k in range(steps):
                u = k / steps
                c = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
                c[3:] = p1[3:] + (p2[3:] - p1[3:]) * u
                out.append(c)
        out.append(P[-1])
        sp = np.array(out)
        sp[:, 2] = np.maximum(sp[:, 2], 0.0)
        _G["sp"] = sp
    return _G["sp"]


def _field(x, y):
    """The land as a formula (arrays in, array out). ground_z reads the 1-stud grid made from it."""
    sp = _spine_pts()
    x, y = np.asarray(x, float), np.asarray(y, float)
    shp = x.shape
    xf, yf = x.ravel(), y.ravel()
    z = np.zeros(len(xf))
    for a in range(0, len(xf), 4000):                    # nearest spine point, in blocks (memory)
        xs, ys = xf[a:a + 4000, None], yf[a:a + 4000, None]
        d2 = (xs - sp[None, :, 0]) ** 2 + (ys - sp[None, :, 1]) ** 2
        i = np.argmin(d2, axis=1)
        d = np.sqrt(d2[np.arange(len(i)), i])
        zs, r, L = sp[i, 2], sp[i, 3], sp[i, 4]
        z[a:a + 4000] = zs * np.exp(-(np.sqrt(d * d + r * r) - r) / L) * (1.0 - _smooth(105.0, 140.0, d))
    far0 = _smooth(16.0, 40.0, np.hypot(xf, yf))         # the foot stays flat
    for bx, by, h, r, L in RISES:
        d = np.hypot(xf - bx, yf - by)
        z += far0 * h * np.exp(-(np.sqrt(d * d + r * r) - r) / L) * (1.0 - _smooth(55.0, 85.0, d))
    for px, py, r0, r1 in PADS:                          # a level place (the house stands on one)
        d = np.hypot(xf - px, yf - py)
        k = int(np.argmin(d))
        z += (z[k] - z) * (1.0 - _smooth(r0, r1, d))
    edge = np.minimum(np.minimum(xf - X0, X1 - xf), np.minimum(yf - Y0, Y1 - yf))
    z *= _smooth(0.0, 26.0, edge)                        # down to the flat meadow before the modelled ground ends
    z[z < 0.012] = 0.0
    return z.reshape(shp)


def grid():
    """(xs, ys, Z): the 1-stud height grid, Z[i, j] = height at (xs[i], ys[j])."""
    if "grid" not in _G:
        xs, ys = np.arange(X0, X1 + 0.5, 1.0), np.arange(Y0, Y1 + 0.5, 1.0)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        _G["grid"] = (xs, ys, _field(X, Y))
    return _G["grid"]


def ground_z(x, y):
    """Height of the ground at (x, y): the drawn surface (bilinear in the 1-stud grid); 0 outside the hill."""
    xs, ys, Z = grid()
    fx, fy = x - X0, y - Y0
    if not (0.0 <= fx < len(xs) - 1 and 0.0 <= fy < len(ys) - 1):
        return 0.0
    i, j = int(fx), int(fy)
    u, v = fx - i, fy - j
    return float(Z[i, j] * (1 - u) * (1 - v) + Z[i + 1, j] * u * (1 - v) + Z[i, j + 1] * (1 - u) * v + Z[i + 1, j + 1] * u * v)


def slope_deg(x, y, h=1.0):
    """(steepness in degrees, downhill unit x, downhill unit y) at (x, y)."""
    gx = (ground_z(x + h, y) - ground_z(x - h, y)) / (2 * h)
    gy = (ground_z(x, y + h) - ground_z(x, y - h)) / (2 * h)
    g = math.hypot(gx, gy)
    return math.degrees(math.atan(g)), (-gx / g if g > 1e-6 else 0.0), (-gy / g if g > 1e-6 else 0.0)


def spine_d(x, y):
    sp = _spine_pts()
    return float(np.sqrt(np.min((sp[:, 0] - x) ** 2 + (sp[:, 1] - y) ** 2)))


def _line(name):
    sp = _spine_pts()
    top = int(np.argmin(np.hypot(sp[:, 0] - 96.0, sp[:, 1])))
    rb = int(np.argmin(np.hypot(sp[:, 0] - 162.0, sp[:, 1] + 12.0)))
    if name == "slope":
        return sp[top::-1]
    if name == "ridge":
        return sp[top:rb + 1]
    return sp


def line_len(name):
    p = _line(name)
    return float(np.sum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1]))))


def line_xy(name, t):
    """(x, y, z) at t = 0 .. 1 along "slope" (top -> foot), "ridge" (slope top -> below the summit) or "spine"."""
    p = _line(name)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1])))])
    u = min(1.0, max(0.0, t)) * s[-1]
    x, y = float(np.interp(u, s, p[:, 0])), float(np.interp(u, s, p[:, 1]))
    return x, y, ground_z(x, y)


def _pl(x, y):
    return (x, y, round(ground_z(x, y), 2))


def places():
    return dict(foot=_pl(0.0, 0.0), rest=_pl(-6.0, -4.5), tree=_pl(-9.0, -10.0), slope_foot=_pl(14.0, 0.0),
                slope_mid=_pl(55.0, 0.75), slope_top=_pl(96.0, 0.0), ridge_a=_pl(112.0, -3.0),
                ridge_mid=_pl(128.0, -6.0), ridge_b=_pl(162.0, -12.0), top=_pl(180.0, -14.0),
                house_door=_pl(HOUSE[0] + 0.2, HOUSE[1] + 6.0))


def __getattr__(name):
    if name == "PLACES":
        return places()
    raise AttributeError(name)


if __name__ == "__main__":
    import json
    print(json.dumps(places()))
    print("slope %.1f long, ridge %.1f long" % (line_len("slope"), line_len("ridge")))
    for t in (0.1, 0.3, 0.5, 0.7, 0.9):
        x, y, z = line_xy("slope", t)
        print("slope t %.1f  (%.1f, %.1f, %.2f)  %.1f deg" % (t, x, y, z, slope_deg(x, y)[0]))
    for t in (0.0, 0.5, 1.0):
        x, y, z = line_xy("ridge", t)
        print("ridge t %.1f  (%.1f, %.1f, %.2f)  across: %s" % (t, x, y, z, [round(ground_z(x, y + d), 1) for d in (-40, -20, -8, 0, 8, 20, 40)]))
    print("top", [round(ground_z(180 + d, -14), 2) for d in (-8, -4, 0, 4, 8)], "origin ring", max(ground_z(14 * math.cos(a), 14 * math.sin(a)) for a in np.linspace(0, 6.28, 40)))


def wheel_pos(x, y, r, e=0.6):
    """Where to put a wheel (the giant cookie) of radius r whose rim touches the ground at (x, y): -> (px, py, pz),
    the prop root (the lowest point of an upright wheel: its centre is r straight above). On a tilted ground the
    centre sits r along the ground normal, not r above the touching point (else the rim digs in on the high side)."""
    gx = (ground_z(x + e, y) - ground_z(x - e, y)) / (2 * e)
    gy = (ground_z(x, y + e) - ground_z(x, y - e)) / (2 * e)
    n = (gx * gx + gy * gy + 1.0) ** 0.5
    z = ground_z(x, y)
    return x - r * gx / n, y - r * gy / n, z + r / n - r


def roll_keys(line, t0, t1, u0, u1, r, n=24, yaw=0.0):
    """Path keys [(t, x, y, yaw, z)] for a wheel of radius r rolling along a named line from u0 to u1 (0 .. 1)
    between the times t0 and t1: one key per 1/n of the way, the rim on the ground at each."""
    out = []
    for i in range(n + 1):
        f = i / n
        p = line_xy(line, u0 + (u1 - u0) * f)
        px, py, pz = wheel_pos(p[0], p[1], r)
        out.append((t0 + (t1 - t0) * f, px, py, yaw, pz))
    return out
