"""Film 6 (sparkly_footprints): first picture tests. Stills (and one short glide), toon3d, low samples, block tree and bag.

    SPARK=<group> KIDS_AVATARS=assets/avatars_film6 ; bake build(), draw frames frame_of(i) with blender_render.py --pick,
    then bounce/tools/sparkly_sheet.py (captions, numbers, one contact sheet a test).

GROUPS: prints1, prints4, flower, blocks, glide, evening. The snow is cut for the prints of ONE group, so a group is a bake.
On screen s = to the right, d = toward the camera, both in studs from the shot's "org" point; yaw 0 faces the camera,
+ turns to screen right. "feet": where the org point is in the picture (0 top, 1 bottom), "mid": how far right of org the
middle of the picture is."""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [p for p in (os.path.join(B, "core"), os.path.join(B, "moves")) if p not in sys.path]
import sparkly as SP  # noqa: E402

GROUP = os.environ.get("SPARK", "blocks")
EVENING = GROUP in ("flower", "evening")
FPS = 24
CROWN = dict(mid=9.3, up=3.7, down=3.5, r=3.5)                    # the block tree: 13 high, 7 wide
BRANCH = ((1.6, 0.2, 10.6), (5.3, 0.9, 10.9))                    # one side branch just below the top, to screen left at az 0
SEAT = (4.3, 0.75)                                              # where Wobi sits on it
BRANCH_LINE = ((0.0, 0.0, 8.3, 0.42), (1.3, 0.2, 9.9, 0.36), (3.0, 0.5, 10.75, 0.30), (4.3, 0.75, 10.84, 0.25), (5.2, 0.9, 10.95, 0.19), (6.0, 1.0, 11.3, 0.12))     # x, y, z, radius
N_LIGHTS, TREE_LIGHT = 44, 90.0
# Wobi's print: one sole and three toes grown onto it (middle x, y, half width, half length, turn), inside his real foot 0.598 x 0.845
SOLES = dict(a=(((-0.005, -0.112, 0.206, 0.311, -3), (0.005, 0.262, 0.092, 0.158, 0), (-0.190, 0.185, 0.090, 0.155, 22), (0.196, 0.185, 0.090, 0.155, -22)), 0.045, 0.15),
             b=(((0.0, -0.120, 0.212, 0.302, -2), (0.004, 0.318, 0.094, 0.104, 0), (-0.196, 0.262, 0.088, 0.104, 14), (0.202, 0.262, 0.088, 0.104, -14)), 0.020, 0.30),
             c=(((0.0, -0.115, 0.214, 0.307, -2), (0.004, 0.290, 0.094, 0.132, 0), (-0.190, 0.222, 0.089, 0.134, 20), (0.196, 0.222, 0.089, 0.134, -20)), 0.034, 0.26))
SOLE, SOLE_SOFT, SOLE_TAPER = SOLES[os.environ.get("SOLE", "c")]
CURIOUS = {"R": (0.20, -18), "L": (0.08, -14)}                     # Tavi's brows: one up
BAG = dict(hip=(0.74, 0.50, 1.25), shoulder=(-0.62, -0.05, 2.34), off=0.34)      # in front of the wing, which hangs out to 1.39
# half a face without ears, and with ears / gills (studs, film size, the look's 1.07 head); height of chin and of the face's top
FACE = dict(wobi=(1.42, 2.02, 2.45, 4.85), moko=(1.41, 1.50, 2.30, 4.90), lolo=(1.40, 2.82, 2.35, 4.95), tavi=(1.50, 1.88, 2.75, 5.10))
EVE = dict(exposure=-0.1,
           sky=[(0.0, "#ffe9d0"), (0.06, "#ffd6bd"), (0.25, "#fcc8ba"), (0.6, "#e6b2d2"), (1.0, "#bd9fe0")], clouds=[(0.5, "#ffe2d2"), (0.75, "#fff3e6")],
           sun=dict(energy=2.45, elev=30.0, az=-38.0, color="#ffdcb8", angle=5.0, filter=4.0), fill=dict(energy=0.45, elev=26.0, az=50.0, color="#fff0e2", angle=40.0),
           ambient=dict(color="#e0d6f4", strength=0.66), haze=dict(color="#ffdcc8", start=60.0, scale=190.0, max=0.30),
           cam_rim=dict(energy=4.2, color="#ffc58a"), bloom=0.22, bloom_threshold=0.95, toon=dict(set_sat=1.0, set_val=1.0))


def size_of(n):
    import heights
    return heights.size_of(n)


TR = SP.trail()
PRINTS = dict(prints1=dict(trail=TR[5:8]), flower=dict(trail=TR, petals=SP.petals()), evening=dict(petals=SP.petals())).get(GROUP, dict(trail=TR))
if GROUP == "prints4":
    TR[8]["dent"] = True                                          # the print Moko steps on
WOODS = GROUP in ("prints1", "prints4", "six")                     # looking back along the trail: the sun stands over the camera's right shoulder
SUN = 178.0 if WOODS else -38.0
SKY = 113.6 + 205.0                                              # in the wood's shade the light comes from the open sky at the trail's far end: a hollow's far wall is dark
OWN = SP._put("tavi", 0, 0, 0, 1, True)
P9 = TR[8]                                                       # the print they try
SHOTS = {
    "prints1": [dict(shot=tag, word="", org=(TR[7]["x"], TR[7]["y"]), az=113.6, el=35, fov=30, hp=4.58, feet=0.70, mid=-0.42, who=who, tree=False, lit=lit, brows=CURIOUS)
                for tag, lit, who in (("1 gold off (first frame)", 0.0, {}), ("1 third bell", 1.0, dict(tavi=(-3.15, -1.5, 58, {"torso.pitch": 52, "head.nod": -8}, "wide"))),
                                      ("1 at 2.1 s", 1.0, dict(tavi=(-0.86, -3.2, 14, {"torso.pitch": 50, "head.nod": -14, "head.tilt": 9}, "wide"))))]
    + [dict(shot="one print", word="", org=(TR[7]["x"], TR[7]["y"]), az=113.6, el=42, fov=20, hp=2.6, feet=0.50, mid=0.0, who={}, tree=False, lit=1.0)],
    "prints4": [dict(shot="4 " + tag, word=word, org=(P9["x"], P9["y"]), az=113.6, el=35, fov=20, hp=hp, feet=0.60, mid=mid, who=who, tree=False, lit=1.0, dent=dent)
                for tag, word, hp, mid, who, dent in (("foot down", "big", 2.7, 0.1, dict(moko="on"), "flat"), ("foot up", "", 2.7, 0.0, {}, "dent"), ("Lolo", "toes", 3.1, -0.30, dict(lolo="beside"), "dent"))],
    "six": [dict(shot="6", word="toes", org=(TR[11]["x"], TR[11]["y"]), az=108, el=19, fov=56, hp=5.72, feet=0.695, mid=-0.25, tree=False, lit=1.0, brows=CURIOUS,
                 heaps=((-4.5, -14.6, 1.9, 0.9, 0.75),),
                 who=dict(tavi=(-0.4, -11.5, 0, {"torso.pitch": 24, "head.nod": 4}, "talk"), moko=(-4.3, -16.0, 12, {"head.nod": 6}, "wide"), lolo=(3.85, -16.0, -12, {"head.nod": 6}, "happy")))],
    "flower": [dict(shot="24" + tag, word="flower", org=(3.2 * math.cos(math.radians(SP.STEM)), 3.2 * math.sin(math.radians(SP.STEM))), az=SP.STEM - 90.0, el=89.9, fov=30, hp=42.0, tz=0.0, wood=wood,
                     lights=(0, 1, 2, 3), lit=1.0, who=who)
               for tag, wood, who in (("", False, {}), (" friends", False, {n: (*(9.3 * v for v in (sx * math.sin(math.radians(45)), sy * math.cos(math.radians(45)) - 3.2 / 9.3)), 0, {"head.nod": -24}, "happy")
                                                                            for n, sx, sy in (("moko", 1, -1), ("lolo", 1, 1), ("tavi", -1, 1))}))],
    "blocks": [
        dict(shot="6", word="toes", org=(TR[11]["x"], TR[11]["y"]), az=97, el=20, fov=50, hp=10.0, feet=0.665, mid=-0.95, tree=False,
             who=dict(tavi=(-1.1, -6.3, 0, {"torso.pitch": 24, "head.nod": 4}, "talk"), moko=(-4.45, -9.4, 12, {"head.nod": 6}, "wide"), lolo=(2.45, -10.2, -12, {"head.nod": 6}, "happy"))),
        dict(shot="7", word="", org=(TR[5]["x"], TR[5]["y"]), az=0, el=6, fov=30, hp=22.5, feet=0.83, mid=0.1,
             who=dict(tavi=(3.9, -1.6, 62, {"torso.pitch": 20, "head.nod": 4, "lleg.swing": 26, "rleg.swing": -26}, "happy"),
                      moko=(0.2, -1.6, 62, {"torso.pitch": 6, "lleg.swing": -24, "rleg.swing": 24}, "happy"), lolo=(-3.6, -1.6, 62, {"lleg.swing": 22, "rleg.swing": -22}, "happy"))),
        dict(shot="11", word="go", at=0.3, org=(TR[-1]["x"], TR[-1]["y"]), az=113.6, el=24, fov=30, hp=18.5, feet=0.70, mid=0.35, tree=False,
             who=dict(tavi=(0.35, -5.0, 0, {"torso.pitch": 24, "head.nod": 4}, "talk"), moko=(-2.9, -7.4, 8, {"torso.pitch": 10, "head.nod": 5, "head.turn": 14}, "wide"),
                      lolo=(3.5, -7.6, -8, {"torso.pitch": 8, "head.nod": 8, "head.turn": -14}, "happy"))),
        dict(shot="14", word="you", org=(0.0, 0.0), az=-5, el=4, fov=30, hp=25.5, feet=0.77, mid=-2.1, bag=True,
             who=dict(tavi=(-1.0, 4.6, 30, {"larm.raise": 118, "rarm.raise": 118, "head.nod": -14}, "talk"), lolo=(-4.5, 1.6, 30, {"head.nod": -20}, "happy"),
                      moko=(-7.25, 3.0, 35, {"head.nod": -18}, "happy"), wobi=(2.3, 4.6, -35, {"larm.raise": 62, "rarm.raise": 62}, "happy"))),
        dict(shot="19", word="help", org=(0.0, 7.0), az=0, el=12, fov=30, hp=23.0, feet=0.80, mid=-0.12, bag=True,
             who=dict(wobi=(-4.5, 1.0, 32, {"head.nod": -2}, "happy"), lolo=(-1.6, -2.4, 0, {}, "happy"), tavi=(1.45, 1.0, -32, {"larm.swing": 45, "rarm.swing": 45}, "talk"),
                      moko=(4.75, -2.2, -14, {}, "happy"))),
        dict(shot="13", word="look", org=(4.3, 0.75), az=35, el=-24, fov=30, hp=13.0, tz=12.3, mid=-0.4, bag=True,
             who=dict(wobi=(0.0, 0.45, 6, {"torso.pitch": 24, "head.nod": 12, "head.tilt": 6, "larm.raise": 88, "larm.elbow": 30, "larm.twist": -90, "rarm.raise": 52, "lleg.swing": 34, "rleg.swing": 16, "root.ground": 0.0}, "wide", 10.35)))],
    "day": [
        dict(shot="14", word="you", org=(0.0, 0.0), az=-5, el=4, fov=30, hp=25.5, feet=0.77, mid=-2.1, bag=True, who={}),
        dict(shot="bag, day", word="", org=(-3.0, 9.0), az=0, el=6, fov=30, hp=6.2, feet=0.90, mid=-0.3, bag=True,
             who=dict(wobi=(0, 0, -18, {"larm.raise": 40, "rarm.raise": 30}, "happy")))],
    "evening": [
        dict(shot="26", word="prettier", org=(0.0, 9.0), az=0, el=6, fov=30, hp=23.0, feet=0.80, mid=-0.12, bag=True, lights=(0, 1, 2, 3), lit=1.0,
             who=dict(wobi=(-4.8, -1.0, 12, {"larm.raise": 30, "rarm.raise": 30}, "talk"), lolo=(-1.85, -6.4, -4, {"head.turn": 14}, "happy"), tavi=(1.6, -1.6, -8, {"head.turn": 18}, "happy"),
                      moko=(5.2, -6.0, -10, {"head.turn": 18}, "happy"))),
        dict(shot="bag, evening", word="", org=(-3.0, 9.0), az=0, el=6, fov=30, hp=6.2, feet=0.90, mid=-0.3, bag=True, lights=(0, 1, 2, 3), lit=1.0,
             who=dict(wobi=(0, 0, -18, {"larm.raise": 40, "rarm.raise": 30}, "happy"))),
        dict(shot="23", word="here", org=(0.0, 0.0), az=0, el=2, fov=30, hp=22.0, feet=0.77, mid=0.0, lights=(0, 1, 2, 3), lit=0.8,
             who=dict(moko=(3.5, 4.5, 170, {"head.nod": -30}, "happy"), lolo=(0.1, 4.0, 180, {"head.nod": -30}, "happy"), tavi=(-3.4, 4.5, 190, {"head.nod": -30}, "happy")))],
}


def foot_spot(who, pr, left, ds=0.0, dd=0.0):
    """where `who` stands (x, y, yaw) so that one foot is on the print pr, moved by ds to the print's right and dd ahead"""
    a = math.radians(pr["yaw"])
    fx, fy = SP.FEET[who]["foot_centre"]
    lx, ly = ds - (-fx if left else fx), dd - fy
    return pr["x"] + lx * math.cos(a) - ly * math.sin(a), pr["y"] + lx * math.sin(a) + ly * math.cos(a), pr["yaw"]


# ------------------------------------------------------------------ the one glide (shot 14)
G0, G1, G_END = 0.45, 1.25, 2.1                     # off the branch, down, end
PATH = ((4.3, 1.0, 10.45), (4.6, 6.0, 11.4), (-2.9, 7.0, 7.4), (-1.9, 4.7, -0.10))      # a curve out in front of the crown and down


def fly(t):
    """where his feet are at t"""
    u = max(0.0, min(1.0, (t - G0) / (G1 - G0)))
    u = u * u * (2.6 - 1.6 * u) if u < 1 else 1.0            # leaves slowly, comes down with some speed left
    a, b, c, d = PATH
    return tuple((1 - u) ** 3 * p + 3 * (1 - u) ** 2 * u * q + 3 * (1 - u) * u * u * r + u ** 3 * s_ for p, q, r, s_ in zip(a, b, c, d))


def _bag_swing():
    """the bag as a weight on a short strap, pulled by his own flight: [(forward, sideways) deg] every 1/240 s"""
    dt, out, th, om = 1 / 240.0, [], [0.0, 0.0], [0.0, 0.0]
    n = int(G_END * 240) + 1
    P = [fly(k * dt) for k in range(-2, n + 2)]
    acc = [[(P[k + 2][i] - 2 * P[k + 1][i] + P[k][i]) / dt / dt for i in range(3)] for k in range(n)]
    for k in range(n):
        lo, hi = max(0, k - 12), min(n, k + 12)
        a = [max(-90, min(90, sum(q[i] for q in acc[lo:hi]) / (hi - lo))) for i in range(3)]
        g = max(18.0, 62.0 + a[2])
        for i, pull in ((0, a[1]), (1, -a[0])):
            om[i] += dt * (-g / 0.9 * math.sin(th[i]) - 3.0 * om[i] - pull / 0.9 * 0.34)
            th[i] += dt * om[i]
            th[i] = max(-0.7, min(0.7 if i == 0 else 0.03, th[i]))
        out.append((math.degrees(th[0]), math.degrees(th[1])))
    return out


SHOTS["day"] = [dict(SHOTS["blocks"][3])] + SHOTS["day"][1:] + [dict(SHOTS["blocks"][5], bagturn=180.0)]
if GROUP == "glide":
    _SW = _bag_swing()
    SHOTS["glide"] = [dict(SHOTS["blocks"][3], shot="14", swing=lambda t: _SW[max(0, min(len(_SW) - 1, int(t * 240)))])]
LIST = SHOTS.get(GROUP, [])
HOLD = 1.0


def place(sh, s, d):
    """picture place from org -> set place"""
    a = math.radians(sh["az"])
    return sh["org"][0] - math.cos(a) * s - math.sin(a) * d, sh["org"][1] - math.sin(a) * s + math.cos(a) * d


def people(sh):
    """name -> (x, y, yaw, joints, face, z)"""
    out = {}
    for n, w in sh["who"].items():
        if w == "on":
            x, y, yaw = foot_spot(n, P9, P9["left"], ds=0.0, dd=0.05)
            out[n] = (x, y, yaw, {"head.nod": -34}, "happy", -0.035)
        elif w == "beside":
            x, y, yaw = foot_spot(n, P9, P9["left"], ds=0.80 if P9["left"] else -0.80, dd=-0.02)
            out[n] = (x, y, yaw, {}, "happy", 0.0)
        else:
            s, d, turn, joints, face = w[:5]
            out[n] = (*place(sh, s, d), sh["az"] + turn, joints, face, w[5] if len(w) > 5 else 0.0)
    return out


def light(sh, grp, i, t):
    v = sh.get("lit", 0.55)
    return v.get(grp, 0.0) if isinstance(v, dict) else v


def swing(sh, t):
    s = sh.get("swing", (0.0, 0.0))
    return s(t) if callable(s) else s


def shot_at(frame):
    t = (frame - 1) / FPS
    i = max(0, min(len(LIST) - 1, int(t / HOLD))) if GROUP != "glide" else 0
    return LIST[i], t - i * HOLD


def frame_of(i):
    """the picture of shot i in the bake (1 = first)"""
    return int((i + LIST[i].get("at", 0.8)) * HOLD * FPS)


def cam_dict(c):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    return dict(pos=(c["tx"] - c["dist"] * math.sin(az) * math.cos(el), c["ty"] + c["dist"] * math.cos(az) * math.cos(el), c["tz"] + c["dist"] * math.sin(el)),
                target=(c["tx"], c["ty"], c["tz"]), fov=c["fov"])


def project(c, q, aspect=9 / 16):
    """set point -> (x, y) in the picture, 0..1 from the top left"""
    sub = lambda a, b: [x - y for x, y in zip(a, b)]              # noqa: E731
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))           # noqa: E731
    f = sub(c["target"], c["pos"])
    f = [v / math.sqrt(dot(f, f)) for v in f]
    r = [f[1], -f[0], 0.0]
    r = [v / math.hypot(*r[:2]) for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = sub(q, c["pos"])
    k = 0.5 / math.tan(math.radians(c["fov"]) / 2) / dot(d, f)
    return 0.5 + dot(d, r) * k / aspect, 0.5 - dot(d, u) * k


def camera(sh):
    base = dict(dist=sh["hp"] / 2 / math.tan(math.radians(sh["fov"]) / 2), az=sh["az"], el=sh["el"], fov=sh["fov"])
    tx, ty = place(sh, sh.get("mid", 0.0), 0.0)
    if "tz" in sh:
        return dict(base, tx=tx, ty=ty, tz=sh["tz"])
    lo, hi = -12.0, 30.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if project(cam_dict(dict(base, tx=tx, ty=ty, tz=m)), (*sh["org"], 0.0))[1] < sh["feet"] else (lo, m)
    return dict(base, tx=tx, ty=ty, tz=lo)


def measure(sh):
    """a friend's face in the picture: left, right (without ears), ears, top, chin, feet; "seen" = share of its width that
    no nearer friend's head or body covers"""
    c = cam_dict(camera(sh))
    a = math.radians(sh["az"])
    out = {}
    for n, (x, y, yaw, joints, _f, z) in people(sh).items():
        half, ears, chin, top = FACE[n]
        k = (joints.get("torso.pitch", 0.0) + 0.0) * math.pi / 180        # a bent friend's head goes forward and down
        fwd, drop = 2.6 * math.sin(k), 2.6 * (1 - math.cos(k)) + 1.0 * math.sin(k)
        yr = math.radians(yaw)
        x2, y2 = x - math.sin(yr) * fwd, y + math.cos(yr) * fwd
        at = lambda q, h: project(c, (x2 - math.cos(a) * q, y2 - math.sin(a) * q, z + h - drop))          # noqa: E731
        mid = (chin + top) / 2
        out[n] = dict(left=at(-half, mid)[0], right=at(half, mid)[0], ear_left=at(-ears, mid)[0], ear_right=at(ears, mid)[0], top=at(0, top)[1],
                      chin=at(0, chin)[1], feet=project(c, (x, y, z))[1], d=-math.sin(a) * x + math.cos(a) * y)
    for n, b in out.items():
        l, r = b["left"], b["right"]
        free = [q / 40 for q in range(41) if not any(o["left"] < l + (r - l) * q / 40 < o["right"] and o["top"] < b["chin"] - 0.02 for m, o in out.items() if o["d"] > b["d"])]
        b["seen"] = len(free) / 41
    return out


CH = ("head.nod", "head.turn", "head.tilt", "torso.pitch", "torso.roll", "larm.raise", "rarm.raise", "larm.swing", "rarm.swing", "lleg.swing", "rleg.swing", "root.ground", "larm.elbow", "rarm.elbow", "larm.twist", "rarm.twist")


def build_glide():
    import anim
    S = anim.Scene("sparkly_glide", duration=G_END, set_name="sparkly_snow")
    S.look, S.dof, S.abs0 = {}, -1.0, 12.0
    sh = LIST[0]
    for n in ("tavi", "moko", "lolo"):
        x, y, yaw, joints, face, z = people(sh)[n]
        a = S.actor(n, avatar=anim.sized(n, size_of(n)), x=x, y=y, yaw=yaw)
        k = {c: 1.0 if c == "root.ground" else 0.0 for c in CH}
        a.key(0.0, dict(k, **dict(joints, **{"head.nod": -30})))
        a.key(G0 + 0.15, dict(k, **dict(joints, **{"head.nod": -30})))
        a.key(G1 + 0.05, dict(k, **dict(joints, **{"head.nod": -2})))             # three heads follow him down
        a.face(0.0, face)
    w = S.actor("wobi", avatar=anim.sized("wobi", size_of("wobi")))
    for c in ("root", "root.z", "root.yaw", "torso", "lleg", "rleg", "larm", "rarm", "head"):
        w.spring[c] = None
    w.lag = {k: 0.0 for k in w.lag}
    for q in range(int(G_END * 48) + 1):
        t = q / 48
        x, y, z = fly(t)
        w.key(t, {"root.x": x, "root.y": y, "root.z": z, "root.ground": 0.0}, "linear")
    sit = {"torso.pitch": 14, "head.nod": 14, "larm.raise": 30, "rarm.raise": 30, "lleg.swing": 62, "rleg.swing": 56, "root.yaw": 12}
    for t, p in ((0.0, sit), (0.18, sit), (G0 - 0.05, dict(sit, **{"torso.pitch": 30, "head.nod": 4, "larm.raise": 74, "rarm.raise": 74, "lleg.swing": 30, "rleg.swing": 26})),
                 (G0 + 0.22, {"torso.pitch": 40, "head.nod": -18, "larm.raise": 74, "rarm.raise": 74, "lleg.swing": -18, "rleg.swing": -24, "root.yaw": 26}),
                 (G1 - 0.20, {"torso.pitch": 20, "head.nod": -8, "larm.raise": 74, "rarm.raise": 74, "lleg.swing": 6, "rleg.swing": 0, "root.yaw": 6}),
                 (G1, {"torso.pitch": -6, "head.nod": 4, "larm.raise": 66, "rarm.raise": 66, "lleg.swing": 14, "rleg.swing": 8, "root.yaw": -18}),
                 (G1 + 0.10, {"torso.pitch": 14, "head.nod": 8, "larm.raise": 50, "rarm.raise": 50, "lleg.swing": 14, "rleg.swing": 14, "root.yaw": -26}),
                 (G1 + 0.32, {"torso.pitch": -2, "head.nod": -2, "larm.raise": 24, "rarm.raise": 24, "lleg.swing": -2, "rleg.swing": -2, "root.yaw": -30}),
                 (G1 + 0.55, {"torso.pitch": 0, "head.nod": 0, "larm.raise": 16, "rarm.raise": 16, "lleg.swing": 0, "rleg.swing": 0, "root.yaw": -32})):
        w.key(t, p)
    w.face(0.0, "happy")
    S.cut(0.0, **camera(sh))
    return S


def build():
    import anim
    if GROUP == "glide":
        return build_glide()
    S = anim.Scene("sparkly_" + GROUP, duration=len(LIST) * HOLD, set_name="sparkly_snow")
    S.look = EVE if EVENING else {}
    S.dof = -1.0
    S.abs0 = 12.0
    if WOODS:
        S.sun_az = SUN
    for n in ("tavi", "moko", "lolo", "wobi"):
        if not any(n in sh["who"] for sh in LIST):
            continue
        a = S.actor(n, avatar=anim.sized(n, size_of(n)), x=0.0, y=0.0, yaw=0)
        for i, sh in enumerate(LIST):
            P = people(sh)
            a.show(i * HOLD, n in P)
            if n not in P:
                continue
            x, y, yaw, joints, face, z = P[n]
            k = {c: 1.0 if c == "root.ground" else 0.0 for c in CH}
            k.update({"root.x": x, "root.y": y, "root.z": z, "root.yaw": yaw}, **joints)
            if k["root.ground"] and sh["shot"] != "4 foot down":
                lift = 0.0
                for c in ("lleg.swing", "rleg.swing"):                    # a bow turns the legs too: turned back, so the soles stay flat
                    k[c] += k["torso.pitch"]
                    lift = max(lift, abs(k[c] - k["torso.pitch"]))
                k["root.z"] -= 0.0034 * lift                              # the foot is round, the engine counts a box (measured: 0.09 at 26 deg)
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, face)
    for i, sh in enumerate(LIST):
        S.cut(i * HOLD, **camera(sh))
    return S
