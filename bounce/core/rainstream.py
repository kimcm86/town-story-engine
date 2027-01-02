"""The little rain stream and the porch of film 7 (rainy_picnic): where they are, in numbers. Pure python, no Blender.

One place for the set (render/setlib/kids_meadow_rain.py), the boats, the rain rings and the plan. Studs; +x is screen left at az 0.

    LINE                    [(x, y)] the middle of the stream, one point every STEP studs from the rise to the pool
    LENGTH                  its length
    at(s)                   (x, y, heading deg) s studs down the stream; heading = the yaw a boat has when it points downstream
    half(s)                 half the width of the water there
    near(x, y)              (s, d): nearest place on the line, d = distance to the side (+ = the left bank, looking downstream)
    in_water(x, y, pad)     is that spot water?
    station(x, y)           only s of near()
    in_porch(x, y, pad)     is that spot porch floor?
    DRY                     [(x0, y0, z0, x1, y1, z1)] where no rain falls (render/fxlib.py)
"""
import math

WATER = 0.10                 # height of the water
LIP = 0.21                   # height of the grass edge beside it
POINTS = [(14.2, 9.9), (13.0, 9.0), (8.5, 6.2), (4.0, 4.0), (-3.0, 1.0), (-4.3, -4.5), (-4.9, -9.0), (-5.9, -12.8)]
HALF, POOL_HALF, POOL_LEN = 1.1, 1.8, 3.4
STEP = 0.2
PORCH = (-15.0, -22.3, -3.0, -13.7)          # floor: x0, y0, x1, y1
DECK = 0.35                                  # top of the floor
POSTS = [(-3.4, -14.1), (-14.6, -14.1)]
ROOF = dict(x0=-15.7, x1=-2.3, front=-13.5, z=6.6, back=-22.2, rise=0.235)
DRY = [(-15.7, -40.0, -1.0, -2.3, -13.5, 6.9)]


def _spline(pts, n=40):
    """Centripetal Catmull-Rom through the points."""
    p = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])] + list(pts) + [(2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        t = [0.0]
        for u, v in ((a, b), (b, c), (c, d)):
            t.append(t[-1] + math.dist(u, v) ** 0.5)
        for k in range(n):
            x = t[1] + (t[2] - t[1]) * k / n
            lerp = lambda u, v, t0, t1: tuple(((t1 - x) * q + (x - t0) * r) / (t1 - t0) for q, r in zip(u, v))      # noqa: E731
            a1, a2, a3 = lerp(a, b, t[0], t[1]), lerp(b, c, t[1], t[2]), lerp(c, d, t[2], t[3])
            b1, b2 = lerp(a1, a2, t[0], t[2]), lerp(a2, a3, t[1], t[3])
            out.append(lerp(b1, b2, t[1], t[2]))
    return out + [pts[-1]]


def _even(pts, step):
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    n = int(round(cum[-1] / step))
    out, j = [], 0
    for k in range(n + 1):
        s = cum[-1] * k / n
        while j < len(pts) - 2 and cum[j + 1] < s:
            j += 1
        u = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        out.append(tuple(a + (b - a) * u for a, b in zip(pts[j], pts[j + 1])))
    return out, cum[-1]


def _soft(pts, rounds):
    for _ in range(rounds):                  # round the bend: no corner sharper than the stream is wide
        pts = [pts[0]] + [tuple((a + 2 * b + c) / 4 for a, b, c in zip(*q)) for q in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    return pts


LINE, LENGTH = _even(_soft(_even(_spline(POINTS), STEP)[0], 26), STEP)
_DS = LENGTH / (len(LINE) - 1)


def at(s):
    k = max(0.0, min(len(LINE) - 1.001, s / _DS))
    i, u = int(k), k - int(k)
    a, b = LINE[i], LINE[i + 1]
    p, q = LINE[max(0, i - 2)], LINE[min(len(LINE) - 1, i + 3)]
    over = s - max(0.0, min(LENGTH, s))      # past the ends: straight on
    L = math.dist(p, q)
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    return a[0] + (b[0] - a[0]) * u + dx * over, a[1] + (b[1] - a[1]) * u + dy * over, math.degrees(math.atan2(-dx, dy))


def _sm(a, b, x):
    u = max(0.0, min(1.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def half(s):
    w = HALF + 0.07 * math.sin(s * 0.9 + 0.6) + 0.05 * math.sin(s * 2.1)
    w += (POOL_HALF - HALF) * _sm(LENGTH - POOL_LEN, LENGTH - 1.2, s)
    w *= 0.25 + 0.75 * _sm(0.0, 3.0, s)                              # it begins as a trickle on the rise
    e = s - LENGTH                                                   # round end of the pool
    return w * math.sqrt(max(0.0, 1 - (e / POOL_HALF) ** 2)) if e > 0 else w


def near(x, y):
    i = min(range(len(LINE)), key=lambda k: (LINE[k][0] - x) ** 2 + (LINE[k][1] - y) ** 2)
    px, py, h = at(i * _DS)
    a = math.radians(h)
    fx, fy = -math.sin(a), math.cos(a)
    along = (x - px) * fx + (y - py) * fy
    return i * _DS + along, (x - px) * -fy + (y - py) * fx


def station(x, y):
    return near(x, y)[0]


def in_water(x, y, pad=0.0):
    s, d = near(x, y)
    return -pad < s < LENGTH + POOL_HALF + pad and abs(d) < max(0.0, half(s)) + pad


def in_porch(x, y, pad=0.0):
    return PORCH[0] - pad < x < PORCH[2] + pad and PORCH[1] - pad < y < PORCH[3] + pad


if __name__ == "__main__":
    print("length %.1f" % LENGTH, "points", len(LINE))
    turn = [abs((at(s + 0.5)[2] - at(s - 0.5)[2] + 180) % 360 - 180) for s in [k * 0.5 for k in range(2, int(LENGTH * 2) - 2)]]
    print("tightest bend: radius %.1f" % (57.3 / max(turn)))
    for p in POINTS:
        print(p, "misses by %.2f at s %.1f" % (abs(near(*p)[1]), near(*p)[0]))
    for n, p in dict(basket=(1.8, 0.4), Pado=(-1.0, -0.5), Nubi=(1.7, -2.4), Tori=(4.9, 2.6), Mellow=(-5, -14.9), post=(-3.4, -14.1), Tori24=(-6.6, -10)).items():
        s, d = near(*p)
        print("%-8s %s from the water's edge %.2f" % (n, p, abs(d) - half(s)))
