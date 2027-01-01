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
RINGS = ((6.7, 9), (8.6, 12), (10.6, 10), (12.3, 5))
BAG = dict(hip=(0.98, 0.10, 1.25), shoulder=(-0.62, 0.0, 2.34), at=(1.06, 0.16, 1.22))
# half a face without ears, and with ears / gills (studs, film size, the look's 1.07 head); height of chin and of the face's top
FACE = dict(wobi=(1.42, 2.02, 2.45, 4.85), moko=(1.41, 1.50, 2.30, 4.90), lolo=(1.40, 2.82, 2.35, 4.95), tavi=(1.50, 1.88, 2.75, 5.10))
EVE = dict(exposure=-0.1,
           sky=[(0.0, "#ffe3d2"), (0.06, "#ffcbd0"), (0.25, "#f7aecb"), (1.0, "#c79be0")], clouds=[(0.5, "#ffd9dd"), (0.75, "#fff0ea")],
           sun=dict(energy=2.1, elev=30.0, az=-38.0, color="#ffd3bd", angle=5.0, filter=4.0), fill=dict(energy=0.45, elev=26.0, az=50.0, color="#ffe6ee", angle=40.0),
           ambient=dict(color="#f2d3ea", strength=0.62), haze=dict(color="#ffd6df", start=55.0, scale=170.0, max=0.38))


def size_of(n):
    import heights
    return heights.size_of(n)


TR = SP.trail()
PRINTS = dict(prints1=dict(trail=TR[5:8]), flower=dict(trail=TR, petals=SP.petals()), evening=dict(petals=SP.petals())).get(GROUP, dict(trail=TR))
OWN = SP._put("tavi", 0, 0, 0, 1, True)
P9 = TR[8]                                                       # the print they try
SHOTS = {
    "prints1": [dict(shot="1 " + tag, word="", org=(TR[7]["x"], TR[7]["y"]), az=113.6, el=el, fov=30, hp=hp, feet=feet, mid=mid, who=who, tree=False)
                for tag, el, hp, feet, mid, who in (("as written", 25, 7.0, 0.60, 0.35, {}), ("42 down", 42, 5.4, 0.64, 0.25, {}),
                                                    ("42 down, Tavi", 42, 5.4, 0.64, 0.25, dict(tavi=(-1.75, -2.5, 14, {"torso.pitch": 38, "head.nod": -4}, "wide"))),
                                                    ("35 down, Tavi", 35, 7.0, 0.66, 0.0, dict(tavi=(-1.75, -2.5, 18, {"torso.pitch": 34, "head.nod": 0}, "wide"))))],
    "prints4": [dict(shot="4" + tag, word=word, org=(P9["x"], P9["y"]), az=113.6, el=el, fov=20, hp=hp, feet=0.60, mid=mid, who=who, tree=False)
                for tag, word, el, hp, mid, who in (("a", "big", 42, 3.6, 0.0, dict(moko="on")), ("b", "", 42, 3.6, 0.0, {}), ("c", "toes", 42, 3.6, -0.40, dict(lolo="beside")))],
    "flower": [dict(shot="24" + tag, word="flower", org=(3.2 * math.cos(math.radians(SP.STEM)), 3.2 * math.sin(math.radians(SP.STEM))), az=SP.STEM - 90.0, el=89.9, fov=30, hp=42.0, tz=0.0, wood=wood,
                     lights=(0, 1, 2, 3), lit=1.0, who=who)
               for tag, wood, who in (("", False, {}), (" friends", False, {n: (*(3.2 * 0 + 8.6 * v for v in (sx * math.sin(math.radians(45)), sy * math.cos(math.radians(45)))), 0, {"head.nod": -24}, "happy")
                                                                            for n, sx, sy in (("moko", 1, -1), ("lolo", 1, 1), ("tavi", -1, 1))}))],
}


def foot_spot(who, pr, left, ds=0.0, dd=0.0):
    """where `who` stands (x, y, yaw) so that one foot is on the print pr, moved by ds to the print's right and dd ahead"""
    a = math.radians(pr["yaw"])
    fx, fy = SP.FEET[who]["foot_centre"]
    lx, ly = ds - (-fx if left else fx), dd - fy
    return pr["x"] + lx * math.cos(a) - ly * math.sin(a), pr["y"] + lx * math.sin(a) + ly * math.cos(a), pr["yaw"]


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
            x, y, yaw = foot_spot(n, P9, P9["left"], ds=0.02, dd=0.11)
            out[n] = (x, y, yaw, {}, "happy", 0.0)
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
    return int((i + 0.8) * HOLD * FPS)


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


CH = ("head.nod", "head.turn", "head.tilt", "torso.pitch", "torso.roll", "larm.raise", "rarm.raise", "larm.swing", "rarm.swing", "lleg.swing", "rleg.swing", "root.ground")


def build():
    import anim
    S = anim.Scene("sparkly_" + GROUP, duration=len(LIST) * HOLD, set_name="sparkly_snow")
    S.look = EVE if EVENING else {}
    S.dof = -1.0
    S.abs0 = 12.0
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
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, face)
    for i, sh in enumerate(LIST):
        S.cut(i * HOLD, **camera(sh))
    return S
