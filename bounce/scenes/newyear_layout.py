"""New Year special: places, poses and cameras of its pictures on the set new_year_square. The film's mkplan.py can read SHOTS, hands_to() and measure().

    python3 bounce/scenes/newyear_layout.py                  numbers of every picture: faces, edges, who hides whom, hand distances
    python3 studio/reviews/new_year/stills.py <out> open hug ...      draws them

In a picture s = studs to the right, d = toward the camera, both from the clock's axis (az 0: x = -s, y = d); yaw 0 faces the camera, + turns to the
right of the picture. A friend: dict(at=(s, d), yaw, z=height of the floor under him, pose={channels}, face, l= / r= target of his left / right
hand: ("clock", degrees round the body (0 = front, + = right of the picture), height), ("key", r along the wing, height, side), ("dial", degrees, radius),
("on", friend, (x, y, z) in that friend's own space) or ("at", s, d, z)).  Every hand target is solved with moves/carry.py."""
import json
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(B)
sys.path[:0] = [p for p in (os.path.join(B, "core"), os.path.join(B, "moves")) if p not in sys.path]
os.environ.setdefault("KIDS_AVATARS", os.path.join(ROOT, "assets", "avatars_newyear"))
import anim  # noqa: E402
import carry  # noqa: E402
import heights  # noqa: E402
import newyear as N  # noqa: E402
import newyearplay  # noqa: E402

LIMITS = json.load(open(os.path.join(ROOT, "assets", "avatars_classic", "arm_limits.json")))
ALL = ("bomi", "tali", "mellow", "tavi", "somi", "moko", "miso", "lolo", "nubi", "duru", "sori", "wobi", "pado", "tori", "pipo")
NIGHT = dict(      # the film look toon3d, its light as a bright cosy blue night; the friends' own front light (cam_fill) keeps every face clear
    exposure=0.0, sat=1.14, contrast=0.07, bloom=0.16, bloom_threshold=0.96, bloom_size=0.5, dof=None,
    sky=[(0.0, "#5B7FD0"), (0.05, "#3B59B4"), (0.14, "#263F98"), (0.32, "#1B2D78"), (1.0, "#172560")], clouds=[(0.5, "#35509F"), (0.75, "#6C8AD2")],
    sun=dict(energy=1.02, elev=44.0, az=-34.0, color="#DCE6FF", angle=1.0, filter=2.0), fill=dict(energy=0.22, elev=30.0, az=55.0, color="#FFD9B0", angle=40.0),
    ambient=dict(color="#AFC0FF", strength=0.62), haze=dict(color="#4A69BE", start=45.0, scale=110.0, max=0.45),
    cam_rim=dict(energy=2.6, elev=34.0, side=46.0, color="#FFD9A0", angle=12.0, back=0.5, front=0.8, spec=0.1),
    cam_fill=dict(energy=0.92, elev=16.0, side=18.0, color="#FFF0DE", angle=40.0, back=0.0, front=0.0, spec=0.0), toon=dict(set_sat=1.0, set_val=1.0))


def av(n):
    return anim.sized(n, heights.size_of(n))


def wave(n, side="r", up=1.0, **more):
    """a hand as high as it stays clear of his own face and ears (arm_limits.json)"""
    c = LIMITS[n]["clear"]
    a = side + "arm."
    return dict({a + "raise": c["raise"] * up, a + "elbow": c["elbow"], a + "twist": c["twist"]}, **more)


def both(n, up=1.0, **more):
    return dict(wave(n, "l", up), **wave(n, "r", up), **more)


def world(n, w, q):
    """a point of the friend's own space -> (x, y, z) of the set"""
    a = math.radians(w["yaw"])
    x, y = -w["at"][0], w["at"][1]
    return x + q[0] * math.cos(a) - q[1] * math.sin(a), y + q[0] * math.sin(a) + q[1] * math.cos(a), q[2] + w.get("z", 0.0) + w.get("sink", 0.0)


def own(w, p):
    a = math.radians(w["yaw"])
    dx, dy = p[0] + w["at"][0], p[1] - w["at"][1]
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a), p[2] - w.get("z", 0.0) - w.get("sink", 0.0)


def shoulder(n, w, side):
    import joints
    p, k = joints.avatar_data(av(n))["pivots"]["Right Arm"], heights.size_of(n)
    a = math.radians(w["pose"].get("torso.pitch", 0.0))             # with the lean at the hips (height 1)
    return world(n, w, (side * p[0] * k, (p[2] * k - 1.0) * math.sin(a), 1.0 + (p[2] * k - 1.0) * math.cos(a)))


def w_at(w):
    return -w["at"][0], w["at"][1]


def target(sh, t, me=None):
    kind = t[0]
    if kind == "clock":
        a, r = math.radians(t[1]), N.body_r(t[2]) + 0.16
        return -math.sin(a) * r, math.cos(a) * r, t[2]
    if kind == "dial":                                              # on the edge of the dial: degrees clockwise from 12, depth
        a, r = math.radians(t[1]), N.DIAL_R + 0.10
        return -math.sin(a) * r, t[2] if len(t) > 2 else 0.2, N.DIAL_Z + math.cos(a) * r
    if kind == "key":
        return N.key_point(sh["ny"].get("key", 35.0) + t[1], t[2], t[3], t[4])
    if kind == "hand":                                              # the big hand of the clock
        p = N.hand_point(sh["ny"].get("hands", -1.0), t[1])
        return p[0] - (t[2] if len(t) > 2 else 0.0), p[1] + 0.12, p[2]
    if kind in ("near", "body"):                                    # the nearest side of a friend's body (who, height, radius) or of the clock's (height), seen from the shoulder
        h = shoulder(*me)
        cx, cy, z0, r, z = (0.0, 0.0, 0.0, N.body_r(t[1]) + 0.10, t[1]) if kind == "body" else (-sh["who"][t[1]]["at"][0], sh["who"][t[1]]["at"][1], sh["who"][t[1]].get("z", 0.0), (t[3] if len(t) > 3 else 0.9), t[2])
        d = math.hypot(h[0] - cx, h[1] - cy)
        return cx + (h[0] - cx) / d * r, cy + (h[1] - cy) / d * r, z + z0
    if kind == "link":                                              # hand in hand with a friend: half way between the two, a little before them
        a, b = w_at(w_ := sh["who"][t[1]]), w_at(sh["who"][me[0]])
        return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.55, (t[2] if len(t) > 2 else 1.75) + (w_.get("z", 0.0) + sh["who"][me[0]].get("z", 0.0)) / 2
    if kind == "on":
        return world(t[1], sh["who"][t[1]], t[2])
    return -t[1], t[2], t[3]


REACH = ((-60, 150), (-10, 120), (-80, 80), (0, 100))
CACHE = {}


def solved(sh):
    """joints of every friend with the hands on their targets -> {name: (pose, {hand: studs short})}"""
    out = {}
    for n, w in sh["who"].items():
        p = {c: 0.0 for c in anim.ALL if not c.startswith("root")}
        p.update(w.get("pose", {}))
        for lg in ("lleg", "rleg"):                                  # a lean bends at the hips, the legs stay upright
            if not w.get("air"):
                p[lg + ".swing"] += p["torso.pitch"]
                p[lg + ".raise"] += p["torso.roll"] * (-1 if lg == "lleg" else 1)
        short = {}
        for side, k in ((1, "r"), (-1, "l")):
            if w.get(k):
                q = own(w, target(sh, w[k], (n, w, side)))
                key = json.dumps([n, side, [round(v, 3) for v in q], sorted(p.items())])
                if key not in CACHE:
                    CACHE[key] = carry._reach(av(n), side, q, p, w.get("rest_" + k, (70.0, 20.0, 0.0, 20.0)), w.get("lim", REACH))
                short[k], ch = CACHE[key]
                p.update(ch)
        out[n] = (p, short)
    return out


def cam_of(sh):
    c = sh["cam"]
    return dict(tx=-c.get("s", 0.0), ty=c.get("d", 0.0), tz=c["z"], dist=c["hp"] / 2 / math.tan(math.radians(c["fov"]) / 2), az=c.get("az", 0.0), el=c["el"], fov=c["fov"])


def project(sh, q):
    c = cam_of(sh)
    az, el = math.radians(c["az"]), math.radians(c["el"])
    f = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))
    pos = [c[k] - v * c["dist"] for k, v in zip(("tx", "ty", "tz"), f)]
    r = (-math.cos(az), -math.sin(az), 0.0)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = [a - b for a, b in zip(q, pos)]
    z = sum(a * b for a, b in zip(d, f))
    k = 0.5 / math.tan(math.radians(c["fov"]) / 2) / z
    return 0.5 + sum(a * b for a, b in zip(d, r)) * k * 16 / 9, 0.5 - sum(a * b for a, b in zip(d, u)) * k, z


def sky(sh, u, v, y):
    """the place on the upright plane at depth y that shows at (u, v) of the picture (0..1 from the top left corner)"""
    c = cam_of(sh)
    az, el, k = math.radians(c["az"]), math.radians(c["el"]), 2 * math.tan(math.radians(c["fov"]) / 2)
    f = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))
    r = (-math.cos(az), -math.sin(az), 0.0)
    up = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = [f[i] + r[i] * (u - 0.5) * k * 9 / 16 + up[i] * (0.5 - v) * k for i in range(3)]
    pos = [c[q] - w * c["dist"] for q, w in zip(("tx", "ty", "tz"), f)]
    t = (y - pos[1]) / d[1]
    return [round(p + t * w, 2) for p, w in zip(pos, d)]


WIDE = dict(tori=1.35, lolo=1.5, bomi=1.3, tavi=1.25, somi=1.25, wobi=1.2, nubi=1.2)      # spines, gills, ears and cheeks hide the friend behind, too


def measure(sh):
    """{name: face box in the picture (without ears), share of the face that no nearer head or body covers, ...}"""
    out, pose = {}, solved(sh)
    for n, w in sh["who"].items():
        p, short = pose[n]
        lo, hi = heights.head_box(n, heights.size_of(n))
        T = anim._euler(anim.joint_eulers(p)["Torso"])
        size = heights.size_of(n)
        half = min((hi[0] - lo[0]) / 2, 1.50 * size) * 1.07

        def at(x, z):
            v = anim._mv(T, (x, 0.9, z - 3.0 * size))
            return project(sh, world(n, w, (v[0], v[1], v[2] + 3.0 * size)))
        top = min(hi[2], lo[2] + 2.35 * size)
        mid = (lo[2] + top) / 2
        sc = at(0, mid)
        px = 0.5 / math.tan(math.radians(sh["cam"]["fov"]) / 2) / sc[2] * 16 / 9
        ears = (hi[0] - lo[0]) / 2 * 1.07
        out[n] = dict(x=sc[0], y=sc[1], half=half * px, ears=ears * px, top=at(0, top)[1], hat=at(0, hi[2])[1], chin=at(0, lo[2])[1], foot=project(sh, world(n, w, (0, 0, 0)))[1], depth=sc[2], short=short)
    for n, b in out.items():
        free = tot = 0
        for i in range(13):
            for j in range(13):
                u, v = (i - 6) / 6, (j - 6) / 6
                if u * u + v * v > 1:
                    continue
                X, Y, tot = b["x"] + u * b["half"], (b["top"] + b["chin"]) / 2 + v * (b["chin"] - b["top"]) / 2, tot + 1
                hid = any(o["depth"] < b["depth"] - 0.3 and ((((X - o["x"]) / (o["half"] * WIDE.get(m, 1.12))) ** 2 + ((Y - (o["top"] + o["chin"]) / 2) / ((o["chin"] - o["top"]) / 2 * 1.08)) ** 2 < 1)
                                                            or (abs(X - o["x"]) < o["half"] * (0.45 if m in ("tali", "sori", "miso", "tavi") else 0.95) and o["hat"] < Y < o["top"]) or (abs(X - o["x"]) < o["half"] * 0.62 and o["chin"] < Y < o["foot"])) for m, o in out.items() if m != n)
                free += not hid
        b["seen"] = free / tot
    return out


# ------------------------------------------------------------------ the pictures
TITLE = dict(lines=["HAPPY", "NEW YEAR", "2027"], scale=[1.0, 1.0, 1.12], t=-5.0, at=[0, -7.0, 17.3], h=2.75)
LEAN = {"torso.pitch": 10, "head.nod": -14}

SHOTS = {
    # (a) the opening: the countdown, everybody in front of the clock
    "open": dict(ny=dict(hands=-2.0, ice=0.0, glow=0.12), cam=dict(hp=31.0, fov=30, el=19, z=4.5, d=4.5), who=dict(
        tali=dict(at=(-3.59, -0.98), yaw=5, pose=wave("tali", "r", 0.9), face="bright"),
        bomi=dict(at=(-2.72, 3.04), yaw=4, pose=wave("bomi", "l"), face="bright"),
        mellow=dict(at=(-2.41, 7.80), yaw=3, pose={}, face="happy"),
        tavi=dict(at=(-6.88, -1.00), yaw=9, pose=both("tavi", 0.7), face="excited_talk"),
        somi=dict(at=(3.33, -1.35), yaw=-4, pose=both("somi", 0.7), face="excited_talk"),
        sori=dict(at=(6.63, -0.95), yaw=-9, pose=both("sori"), face="excited_talk"),
        moko=dict(at=(2.73, 15.36), yaw=-4, pose=both("moko"), face="excited_talk"),
        lolo=dict(at=(1.64, 8.50), yaw=-2, pose=both("lolo", 0.6), face="excited_talk"),
        miso=dict(at=(-2.79, 15.03), yaw=4, pose=both("miso"), face="excited_talk"),
        nubi=dict(at=(1.84, 4.12), yaw=-2, pose=both("nubi"), face="excited_talk"),
        wobi=dict(at=(5.07, 4.47), yaw=-7, pose=both("wobi", 0.6), face="excited_talk"),
        duru=dict(at=(4.65, 10.10), yaw=-6, pose=both("duru"), face="excited_talk"),
        tori=dict(at=(-5.50, 5.94), yaw=7, pose=both("tori"), face="excited_talk"),
        pado=dict(at=(-4.54, 10.58), yaw=6, pose=both("pado"), face="excited_talk"),
        pipo=dict(at=(0.28, 12.83), yaw=0, pose=both("pipo"), face="excited_talk"))),
    # (e) the last greeting: the letters and the bursts above all 15, every friend with his own motion, room round each of them
    "last": dict(ny=dict(hands=0.0, glow=1.0, title=TITLE), drange=(-1.5, 16), gap=3.5, noswap=1, dial=0.6, cam=dict(hp=35.5, fov=38, el=19, z=8.2, d=3.0), who=dict(
        tali=dict(at=(-3.5, -1.2), yaw=5, pose={"torso.pitch": 8, "head.nod": 6}, face="kind"),
        bomi=dict(at=(3.73, -1.2), yaw=-5, pose={"head.nod": -12}, shape=dict(blow=0.0), face="delight"),
        tavi=dict(at=(-7.99, -0.90), yaw=10, pose={"rarm.swing": 84, "rarm.raise": 8}, face="bright"),
        wobi=dict(at=(7.85, -1.6), yaw=-10, z=1.2, air=1, pose=both("wobi", 0.8, **{"lleg.swing": -20, "rleg.swing": -30}), face="delight"),
        sori=dict(at=(1.92, 8.58), yaw=-2, z=0.5, air=1, pose=both("sori", **{"lleg.swing": 12, "rleg.swing": 12}), face="joy_open"),
        somi=dict(at=(5.05, 15.7), yaw=-6, pose=both("somi"), face="happy"),
        pado=dict(at=(5.25, 5.0), yaw=-7, z=1.1, air=1, pose=both("pado", **{"lleg.raise": 22, "rleg.raise": 22}), face="big_joy"),
        moko=dict(at=(-6.75, 4.6), yaw=9, pose={"larm.raise": 60, "rarm.raise": 40, "torso.roll": 8, "lleg.swing": 20}, face="delight"),
        duru=dict(at=(7.11, 7.07), yaw=-9, pose=wave("duru"), face="beam"),
        tori=dict(at=(-0.95, 9.6), yaw=2, pose={}, l=("at", -1.10, 10.65, 2.3), r=("at", -1.10, 10.65, 2.3), face="bright"),
        nubi=dict(at=(-5.55, 9.9), yaw=7, pose=both("nubi"), face="beam"),
        mellow=dict(at=(4.35, 9.9), yaw=-6, pose=wave("mellow", "l", 0.8), face="happy"),
        lolo=dict(at=(-2.75, 15.5), yaw=2, pose={"rarm.swing": 60, "rarm.raise": 30, "rarm.elbow": 40}, face="kind"),
        miso=dict(at=(1.79, 15.15), yaw=-2, pose={"head.tilt": 9}, wink=1.0, face="happy"),
        pipo=dict(at=(-3.0, 3.7), yaw=4, z=0.5, air=1, pose=both("pipo"), face="big_joy"))),
}

# the bursts of the last greeting: place in the picture, size, colour (0 pink, 1 gold, 2 green, 3 blue, 4 lilac), kind. They stand behind the roofs and the letters;
# the big ones low behind the letters are blue, lilac and green (gold and pink ran into the letters), gold and pink stand at the edges
RING = ((0.50, 0.17, 10.0, 3, "round"), (0.90, 0.09, 7.0, 1, "round"), (0.13, 0.09, 6.4, 0, "heart"), (0.80, 0.30, 7.6, 4, "round"), (0.16, 0.27, 7.8, 2, "round"), (0.50, 0.04, 6.0, 0, "round"),
        (0.87, 0.10, 6.2, 1, "star"), (0.10, 0.12, 7.4, 1, "round"), (0.62, 0.20, 9.4, 4, "round"), (0.92, 0.33, 6.2, 0, "round"), (0.34, 0.16, 8.8, 3, "round"))


def bursts(sh, until, every=0.46, start=0.0, ring=RING, y=-37.0):
    """splendid fireworks for a whole shot: one new burst every `every` seconds, each about three seconds long, so four or five of different sizes and ages stand in the sky"""
    out, t, i = [], start, 0
    while t < until:
        u, v, r, c, kind = ring[i % len(ring)]
        out.append(dict(t=round(t, 2), at=sky(sh, u + 0.02 * math.sin(7 * i), v + 0.012 * math.cos(5 * i), y), r=round(r * (1 + 0.06 * math.sin(3 * i)), 2), color=c, kind=kind, seed=i + 1))
        t, i = t + every, i + 1
    return out


SHOTS["last"]["ny"]["title"] = dict(TITLE, at=sky(SHOTS["last"], 0.5, 0.25, TITLE["at"][1]))      # the three lines stand between 12 and 38 % of the height, whatever the camera does
SHOTS["last"]["ny"]["fireworks"] = bursts(SHOTS["last"], 6.0, start=-2.0)


def side(s, d, yaw, turn, face="happy", tilt=8, lean=8, **more):
    """a hugger: his body turned to what he hugs, his head back toward the camera and a little tilted"""
    sg = 1 if yaw < 0 else -1
    return dict(dict(at=(s, d), yaw=yaw, face=face, pose={"torso.pitch": lean, "head.turn": sg * turn, "head.tilt": sg * tilt, "head.nod": -lean * 0.5}), **more)


def hugger(s, d, yaw, turn, face="blushing", tilt=8, lean=10, **more):
    """a hugger: his body turned all the way in to what he hugs, his head as far back toward the camera as it goes (turn): his face shows from the side"""
    sg = 1 if yaw < 0 else -1
    return dict(dict(at=(s, d), yaw=yaw, face=face, pose={"torso.pitch": lean, "head.turn": sg * turn, "head.tilt": sg * tilt, "head.nod": -lean * 0.5 - 4}), **more)


def back(who, z=1.9, r=0.85):
    return "near", who, z, r


SHOTS["hug"] = dict(
    # (b) the big hug, seen from above: everybody is turned in. Seven hold the clock itself (Mellow and Tali from the stairs, Wobi in the air), the others the friend
    # before them; the middle stays open, so the clock with its red body and heart is seen
    ny=dict(hands=-1.0, ice=0.5, glow=0.6, key=95), dial=0.9, cam=dict(hp=27.5, fov=30, el=34, z=4.3, d=1.6), who=dict(
        tali=hugger(2.01, -1.54, -20, 10, tilt=14, z=2.9, r=("dial",34,-.45)),
        mellow=hugger(-2.06, -1.88, 20, 14, tilt=10, z=3.55, r=("dial",-50,-.6)),
        wobi=hugger(-3.36, -0.01, 81, 66, z=2.3, air=1, l=("dial",-75,.5), r=("dial",-97,.6)),
        sori=hugger(3.42, -0.75, -104, 62, l=("body",2.4), r=("body",2.4)),
        tavi=hugger(-3.21, 0.44, 103, 70, l=("body",2.4), r=("body",2.4)),
        pipo=hugger(-1.36, 2.15, 130, 72, l=("body",1.5), r=("body",1.5)),
        miso=hugger(1.71, 2.40, -135, 70, l=("body",1.8), r=("body",1.8)),
        somi=hugger(-5.75, -0.75, 84, 42, l=back("tavi"), r=back("tavi")),
        moko=hugger(-5.07, 3.06, 95, 44, l=back("nubi"), r=back("nubi")),
        tori=hugger(4.75, 1.35, -99, 50, l=back("miso"), r=back("miso")),
        bomi=hugger(5.88, -1.95, -72, 50, l=back("sori",2.1), r=back("sori",2.1)),
        nubi=hugger(-2.75, 3.74, 135, 71, l=back("pipo"), r=back("pipo")),
        pado=hugger(-3.62, 5.78, 142, 75, l=back("nubi"), r=back("nubi")),
        lolo=hugger(2.94, 4.45, -135, 72, l=back("miso"), r=back("miso")),
        duru=hugger(4.15, 5.85, -82, 62, l=back("lolo"), r=back("lolo"))))

# (c) Wobi alone: he flies up, feet against the rim, and pulls the big hand that is stuck in ice
SHOTS["pull"] = dict(ny=dict(hands=-1.0, ice=0.35), cam=dict(hp=12, fov=28, el=5, az=-30, z=5.6, d=1.0, s=0.2), who=dict(
    wobi=dict(at=(0.95, 1.25), yaw=-88, z=4.1, air=1, face="puffed_shut", pose={"torso.pitch": -14, "head.turn": 56, "head.tilt": 6, "head.nod": 8, "lleg.swing": 62, "rleg.swing": 70}, l=("hand", 1.0), r=("hand", 1.22))))
# (d) the winding key: Bomi walks one wing round, Sori the other, and Tori pushes Sori
def pusher(deg, r, back, turn, **more):
    """a friend who walks the key round: hands on the wing at r (- = the other wing), his middle `back` studs behind it, head turned to the camera"""
    sg = 1 if r > 0 else -1
    p = N.key_point(deg, r, 0, -sg * back)
    yaw = math.degrees(math.atan2(-sg * -math.sin(math.radians(deg)), sg * math.cos(math.radians(deg))))
    return dict(dict(at=(round(-p[0], 2), round(p[1], 2)), yaw=round(yaw, 1), pose={"torso.pitch": 14, "head.turn": turn, "head.nod": -6, "lleg.swing": 24, "rleg.swing": -24},
                     l=("key", 0, r + 0.3, 2.3, -sg * 0.16), r=("key", 0, r - 0.3, 2.3, -sg * 0.16)), **more)


SHOTS["key"] = dict(ny=dict(hands=-1.0, ice=0.5, key=52, lumps=[[-0.72, -6.6, 1.4, 9.3, 5.3], [-0.25, -2.5, 1.9, 8.0, 5.2], [-0.45, -0.95, 2.5, 7.5, 4.6]]), cam=dict(hp=17, fov=30, el=13, z=3.9, d=1.5, s=3.6), who=dict(
    bomi=pusher(52, -1.35, 1.55, 62, face="bright"), sori=pusher(52, 1.35, 1.15, -22, face="delight"),
    tori=dict(at=(0.95, 2.35), yaw=75, face="bright", pose={"torso.pitch": 14, "head.turn": -30, "head.nod": -6, "lleg.swing": -24, "rleg.swing": 24}, l=("near", "sori", 1.9, 0.7), r=("near", "sori", 1.7, 0.7))))
# close looks at the three hard greetings of the last shot
CLOSE = dict(hands=0.0, glow=1.0)
SHOTS["wink"] = dict(ny=dict(CLOSE, winks=[[-0.25, -1.25, 9.6, 4.35]]), cam=dict(hp=10.5, fov=30, el=10, z=3.3, d=8), who=dict(miso=dict(at=(0, 8), yaw=-4, face="happy", wink=1.0, pose=wave("miso", "r", 0.8, **{"head.tilt": 9}))))
SHOTS["kiss"] = dict(ny=dict(CLOSE, hearts=[{"t": -0.55, "from": [1.15, 9.6, 2.7], "to": [1.9, 12.6, 3.2], "size": 0.62, "dur": 1.6}]), cam=dict(hp=10.5, fov=30, el=10, z=3.3, d=8), who=dict(
    lolo=dict(at=(-0.3, 8), yaw=8, face="kind", pose={"head.tilt": -7}, r=("at", -1.15, 9.2, 2.35))))
SHOTS["heart"] = dict(ny=dict(CLOSE, hearts=[{"t": -0.55, "from": [0, 9.7, 2.00], "to": [0, 9.85, 2.60], "size": 0.90, "dur": 1.1}]), cam=dict(hp=10.5, fov=30, el=10, z=3.9, d=8), who=dict(
    somi=dict(at=(0, 8), yaw=0, face="touched", pose={"head.tilt": 8, "torso.pitch": 4}, l=("at", 0.17, 9.12, 1.92), r=("at", -0.17, 9.12, 1.92))))
# the clock alone: ice, and the notches at phone size
SHOTS["clock"] = dict(ny=dict(hands=-1.0, ice=1.0), cam=dict(hp=12.5, fov=28, el=7, z=4.3, d=0), who={})


def scene(name):
    sh = SHOTS[name]
    S = anim.Scene("newyear_" + name, duration=sh.get("len", 1) / 24, set_name="new_year_square")
    S.look, S.dof, S.abs0 = NIGHT, -1.0, 12.0
    for n, (p, _short) in solved(sh).items():
        w = sh["who"][n]
        a = S.actor(n, avatar=av(n), x=-w["at"][0], y=w["at"][1], yaw=w["yaw"])
        anim.arm_free(a, 0)
        a.key(0, dict(p, **{"root.z": w.get("z", 0.0) + w.get("sink", 0.0), "root.ground": 0.0}))
        if w.get("z") and not w.get("air"):
            a.floor_fn = lambda t, z=w["z"]: z
        a.face(0, w.get("face", "happy"))
        if w.get("gaze") or w.get("wink"):
            import acting
            a.act_fn = lambda t, v=list(acting.EXPR[w.get("face", "happy")]) + [w.get("wink", 0), *w.get("gaze", (0, 0))]: v
        for k, v in w.get("shape", {}).items():
            a.shape(0, k, v)
    S.cut(0.0, **cam_of(sh))
    newyearplay.stage(sh["ny"], S)
    return S


def report(name):
    sh, bad = SHOTS[name], 0
    M = measure(sh)
    print("==", name)
    for n, b in sorted(M.items(), key=lambda q: -q[1]["depth"]):
        edge = min(b["x"] - b["half"], 1 - b["x"] - b["half"], b["top"], 1 - b["chin"])
        e2 = min(b["x"] - b["ears"], 1 - b["x"] - b["ears"], b["hat"])
        flag = " ".join(t for t, c in (("EDGE", edge < 0.04), ("ears cut", e2 < 0.005), ("HIDDEN", b["seen"] < 0.85), ("HAND", any(v > 0.15 for v in b["short"].values()))) if c)
        bad += bool(flag)
        print("  %-7s face %.2f,%.2f  width %4.1f %%  edge %5.1f %%  seen %3d %%  %s %s" % (n, b["x"], (b["top"] + b["chin"]) / 2, 200 * b["half"], 100 * edge, 100 * b["seen"],
                                                                                 " ".join("%s %.2f" % q for q in b["short"].items()), flag))
    return bad


if __name__ == "__main__":
    for q in sys.argv[1:] or SHOTS:
        report(q)
