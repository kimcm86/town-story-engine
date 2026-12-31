"""Film 5 (little_cloud): block layouts of single shots for the VP, before any motion or colour. Stills only.

    bake build() to <dir>/bake.json, draw the frames frame_of(i) with blender_render.py --grey workbench --pick ...,
    then KIDS_AVATARS=<approved models> python3 bounce/tools/layout_sheet.py <dir> <sheet.jpg> <numbers.json>

One frame a shot. The friends are the real models, unchanged. The cloud, the hill, the sea, the rain and the rainbow
are plain stand-ins (render/setlib/little_cloud_blocks.py): no face and no colour on the cloud. Bomi's trunk is as
it is in his model: his blowing is not built.

Places are fixed for a group of shots (the VP's table, studio/reviews/vp/2026-12-29-little-cloud-layout.md): (x, y) in
studs from the hilltop (180, -14); inside a group only the camera moves. "hp" = height of the picture where the lead
stands (the one nearest to the camera, unless "lead" says so), "mid" = how far to the right (+) of the lead the
middle of the picture is (none: everybody shown is framed evenly), "feet" = where the lead's feet are (0 = top of the
picture, 1 = bottom): the camera height follows from it. Everybody of the group is in the set unless "hide" says so.
On screen s = to the right, d = toward the camera."""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core")]
import hillmap  # noqa: E402

TOP = (180.0, -14.0)
TOP_Z = hillmap.ground_z(*TOP)
BIG_LOW = 16.5            # lower edge of the big clouds above the grass
# places; "A" is ours (the VP's table starts at shot 6), "B".."E" are the VP's groups
GROUPS = {
    "A": dict(pipo=(3.2, 3.6), bomi=(2.2, -2.4), miso=(-5.1, 1.8), tali=(-1.8, 1.0)),       # 1 to 5
    "B": dict(pipo=(4.9, 2.9), bomi=(1.0, 0.6), miso=(-1.6, -0.9), tali=(-5.3, -3.0)),       # 6 to 10
    "C": dict(pipo=(4.3, 4.6), bomi=(4.4, -1.2), miso=(-0.4, 2.8), tali=(-2.7, -1.6)),       # 11 to 16
    "D": dict(pipo=(4.3, 4.6), bomi=(3.4, -4.4), miso=(-4.2, -2.7), tali=(-1.4, 3.7)),       # 17 to 20
    "E": dict(pipo=(0.8, 4.8), bomi=(4.4, 2.2), miso=(-1.8, -0.8), tali=(-4.6, -2.8)),       # 22 to 24
}
TULIPS = (5.0, 6.2)                      # three planted tulips, the same place in every shot
FACE = dict(pipo=1.23, bomi=1.45, miso=1.36, tali=1.15)      # half a face without ears (studs)
SKY = dict(at=(1.2, -6.9), low=15.5)     # 22 to 24: the big clouds have drifted 7 studs toward the sea, 1 lower
OVER = dict(at=(-0.5, -1.0), low=BIG_LOW)
HAPPY = (0, {}, "happy")
# who: name -> (turn of the body from facing the camera, + = to screen right; joint keys; face)
# cloud: kind (normal | cover | sit | hat | beard) on a friend, or at a place with its top or lower edge
SHOTS = [
    dict(shot="1", group="A", line="Narrator: Plop!", word="Plop", az=-15, el=0, fov=30, hp=9.4, lead="pipo", mid=0, hide=("bomi", "miso", "tali"),
         who=dict(pipo=HAPPY), cloud=dict(kind="cover", on="pipo")),
    dict(shot="2", group="A", line="Tali: Pipo! That's a cloud!", word="cloud", az=12, el=2, fov=30, hp=15.5, lead="pipo", mid=2.7,
         who=dict(pipo=(8, {"head.nod": -4}, "wide"), tali=(-35, {"head.nod": 14, "torso.pitch": 8}, "talk")), cloud=dict(kind="sit", on="pipo")),
    dict(shot="3", group="A", line="Pipo: Oh... is that...", word="that", az=-20, el=-10, fov=30, hp=8.6, lead="pipo", mid=-0.25, feet=0.90, hide=("bomi", "tali"),
         who=dict(pipo=(18, {"head.nod": -16}, "talk")), cloud=dict(kind="sit", on="pipo")),
    dict(shot="4", group="A", line="Tali: That's SO high!", word="so", az=-38, el=-9, fov=45, hp=26.0, feet=0.795,
         who=dict(pipo=(165, {"head.nod": -28}, "happy"), tali=(-95, {"head.nod": -26}, "talk"), bomi=(200, {"head.nod": -26}, "happy"), miso=(190, {"head.nod": -26}, "happy")),
         cloud=dict(kind="sit", on="pipo"), big=OVER),
    dict(shot="5", group="A", line="Bomi: Um... can we blow you home?", word="home", az=22, el=2, fov=30, hp=14.0, hide=("miso",),
         who=dict(bomi=(-18, {"head.nod": 2, "head.turn": -8}, "talk"), tali=(-30, {"head.turn": -20}, "happy"), pipo=(20, {}, "happy")), cloud=dict(kind="sit", on="pipo")),
    dict(shot="6", group="B", line="Narrator: Up, up, up... plop!", word="up", az=60, el=-3, fov=30, hp=23.5,
         who=dict(pipo=(35, {"head.nod": -24}, "happy"), bomi=(-20, {"head.nod": -20}, "happy"), miso=(-30, {"head.nod": -24}, "happy"), tali=(-35, {"head.nod": -22}, "happy")),
         cloud=dict(at=(1.0, 0.6), top=11.5), steps=(7.5, 9.5), big=OVER),
    dict(shot="7", group="B", line="Miso: Nice hat, Bomi. / Bomi: Oh... thank you.", word="hat", az=35, el=2, fov=30, hp=14.0, lead="miso", mid=-0.8,
         who=dict(bomi=(10, {}, "happy"), miso=(-28, {"head.turn": -12, "head.nod": -4}, "talk")), cloud=dict(kind="hat", on="bomi")),
    dict(shot="8", group="B", line="Tali: My turn!", word="turn", az=20, el=-10, fov=30, hp=10.0, lead="tali", mid=0,
         who=dict(tali=(-20, {"head.nod": -14}, "talk")), cloud=dict(at=(-3.3, -1.4), low=4.3)),
    dict(shot="9", group="B", line="Tali: Look! I'm a grandpa!", word="grandpa", az=35, el=0, fov=30, hp=10.0, lead="tali", mid=0.1,
         who=dict(tali=(-8, {"head.nod": -4}, "talk")), cloud=dict(kind="beard", on="tali")),
    dict(shot="10", group="B", line="Pipo: Hi, Grandpa Tali!", word="grandpa", az=35, el=2, fov=30, hp=15.0, lead="pipo", mid=2.0,
         who=dict(pipo=(28, {"larm.raise": 75, "rarm.raise": 75, "head.nod": -6}, "talk"), bomi=(6, {"head.turn": -8}, "happy"))),
    dict(shot="11", group="C", line="Miso: Easy.", word="easy", az=15, el=45, fov=30, hp=15.0, lead="miso", mid=-0.4, hide=("pipo",),
         who=dict(miso=(0, {"head.nod": -30}, "talk"), tali=(-15, {"head.nod": 8, "head.turn": -10}, "happy")), cloud=dict(kind="beard", on="tali")),
    dict(shot="12", group="C", line="Miso: It's raining. Only on me.", word="me", az=22, el=2, fov=30, hp=18.0, lead="miso", mid=0.1, hide=("pipo",),
         who=dict(miso=(0, {}, "talk"), bomi=(0, {"head.turn": 18, "head.nod": -2}, "happy"), tali=(0, {"head.turn": -18, "head.nod": 4}, "happy")),
         cloud=dict(at=(-0.4, 2.8), low=6.2), rain=True),
    dict(shot="13", group="C", line="Miso: Too high, huh?", word="high", az=-30, el=0, fov=30, hp=10.2, lead="miso", mid=0, feet=0.90, hide=("tali", "pipo"),
         who=dict(miso=(10, {"head.nod": -22}, "talk")), cloud=dict(at=(-0.4, 2.8), low=6.2)),
    dict(shot="14", group="C", line="Tali: Pipo?", word="Pipo", az=8, el=2, fov=30, hp=18.0, lead="miso", hide=("pipo",),
         who=dict(miso=(-25, {"head.turn": -14}, "happy"), bomi=(-18, {"head.turn": -14}, "happy"), tali=(-25, {"head.turn": -12, "head.nod": 4}, "talk")),
         cloud=dict(at=(-0.4, 2.8), low=6.2)),
    dict(shot="15", group="C", line="Pipo: My puff is too little.", word="little", az=-20, el=0, fov=30, hp=9.0, lead="pipo", mid=1.0, hide=("bomi", "miso", "tali"),
         who=dict(pipo=(-6, {"head.nod": 10}, "talk"))),
    dict(shot="16", group="C", line="Bomi: Maybe... all together?", word="together", az=15, el=2, fov=30, hp=18.0, lead="miso", hide=("pipo",),
         who=dict(miso=(0, {"head.turn": -15}, "happy"), bomi=(-5, {"head.turn": 20}, "talk"), tali=(5, {"head.turn": -20, "head.nod": 4}, "happy")),
         cloud=dict(at=(-0.4, 2.8), low=6.2)),
    dict(shot="17", group="D", line="(three breaths, no words)", word="", az=60, el=-3, fov=30, hp=23.5,
         who=dict(pipo=(35, {"head.nod": -28}, "happy"), bomi=(10, {"head.nod": -24}, "happy"), miso=(-20, {"head.nod": -28}, "happy"), tali=(-25, {"head.nod": -26}, "happy")),
         cloud=dict(at=(-0.5, -1.0), top=BIG_LOW - 0.8), big=OVER),
    dict(shot="18", group="D", line="Tali: Almost...", word="Almost", az=20, el=0, fov=30, hp=6.0, tz=15.6, look=(-0.5, -1.0), hide=("pipo", "bomi", "miso", "tali"), who={},
         cloud=dict(at=(-0.5, -1.0), top=BIG_LOW - 0.8), big=dict(OVER, bump=True), deep=True),
    dict(shot="19", group="D", line="Tali: ...one... tiny... puff!", word="tiny", az=6, el=2, fov=30, hp=15.0, lead="tali", mid=0,
         who=dict(tali=(-18, {}, "talk"), bomi=(0, {"head.nod": -12}, "happy"), miso=(0, {"head.turn": -12, "head.nod": -8}, "happy"))),
    dict(shot="20", group="D", line="Pipo: Tiny? I've got tiny!", word="tiny", az=-15, el=0, fov=30, hp=11.6, lead="pipo", mid=-1.2, move=dict(pipo=(1.5, 0.9)),
         who=dict(pipo=(60, {"head.nod": -30}, "talk"), bomi=(15, {"head.turn": 14}, "happy")), puff=dict(on="pipo", z=6.3)),
    dict(shot="21", group="D", line="Narrator: Up, up, up... home!", word="home", az=20, el=0, fov=30, hp=6.0, tz=15.6, look=(-0.5, -1.0), hide=("pipo", "bomi", "miso", "tali"), who={},
         cloud=dict(at=(-0.5, -1.0), top=BIG_LOW + 0.08), big=dict(OVER, bump=True), deep=True),
    dict(shot="22", group="E", line="Tali: Ooh! A rainbow!", word="rainbow", az=10, el=2, fov=52, hp=26.0, feet=0.785,
         who=dict(pipo=(180, {}, "happy"), bomi=(170, {}, "happy"), miso=(190, {}, "happy"), tali=(-100, {}, "talk")),
         cloud=dict(at=(1.0, -4.2), low=14.9), big=SKY, rainbow=True),
    dict(shot="23", group="E", line="Bomi: We needed you, Pipo.", word="needed", az=12, el=2, fov=30, hp=12.0, lead="pipo", mid=-1.8,
         who=dict(bomi=(40, {"head.nod": 8}, "talk"), pipo=(-40, {"head.nod": -8}, "happy")), rainbow=True),
    dict(shot="24 start", group="E", line="Pipo: So even a tiny puff helps!", word="tiny", az=10, el=-6, fov=45, hp=15.0, lead="pipo", mid=-0.4,
         who=dict(pipo=(0, {"head.nod": -4}, "talk"), bomi=(5, {"head.turn": 14}, "happy"), miso=(0, {"head.turn": -14}, "happy"), tali=(0, {"head.turn": -14}, "happy")),
         cloud=dict(at=(1.0, -4.2), low=14.9), big=SKY, rainbow=True),
    dict(shot="24 end", group="E", line="Pipo: Bye-bye!", word="Bye-bye", az=10, el=-9, fov=45, hp=20.0, lead="pipo", mid=0.9,
         who=dict(pipo=(0, {"head.nod": -8, "rarm.raise": 110}, "talk"), bomi=(0, {"head.nod": -8}, "happy"), miso=(0, {"head.nod": -8}, "happy"), tali=(0, {"head.nod": -6}, "happy")),
         cloud=dict(at=(1.0, -4.2), low=14.9), big=SKY, rainbow=True),
]


BOW = dict(x=122.0, y=-700.0, r=188.0, up=0.73, w=32.0)      # (0.73: the little cloud's underside stays clear of it) the rainbow: one place far out on the sea for 22 to 24


SIZE = dict(normal=(2.8, 1.9), cover=(4.0, 4.3), sit=(2.8, 1.6), hat=(3.2, 1.3), beard=(2.2, 1.4))      # wide, high
# on a friend: height of the lower edge, how far in front of the middle of the head
ON = dict(cover=(0.45, 0.35), sit=(3.85, 0.1), hat=(4.85, 0.2), beard=(2.3, 0.95))


def people(sh):
    """who is in the set: name -> (x, y)"""
    return {n: sh.get("move", {}).get(n, p) for n, p in GROUPS[sh["group"]].items() if n not in sh.get("hide", ())}


def yaw_of(sh, n):
    return sh["az"] + sh["who"].get(n, HAPPY)[0]


def cloud_at(sh):
    """middle of the little cloud and its size: (x, y, z), (wide, high)"""
    c = sh["cloud"]
    wd, hg = SIZE[c.get("kind", "normal")]
    if "on" in c:
        x, y = people(sh)[c["on"]]
        low, fwd = ON[c["kind"]]
        a = math.radians(yaw_of(sh, c["on"]))
        return (x - fwd * math.sin(a), y + fwd * math.cos(a), ground(x, y) + low + hg / 2), (wd, hg)
    return (*c["at"], c["top"] - hg / 2 if "top" in c else c["low"] + hg / 2), (wd, hg)


def ground(x, y):
    """height of the grass; the hilltop is 0"""
    return hillmap.ground_z(x + TOP[0], y + TOP[1]) - TOP_Z


def place(sh, s, d):
    """picture place -> set place"""
    a = math.radians(sh["az"])
    return -math.cos(a) * s - math.sin(a) * d, -math.sin(a) * s + math.cos(a) * d


def project(c, q, W=1.0, H=1.0, aspect=9 / 16):
    """set point -> (x, y) in the picture, 0..1 from the top left (or pixels)"""
    sub = lambda a, b: [x - y for x, y in zip(a, b)]              # noqa: E731
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))           # noqa: E731
    f = sub(c["target"], c["pos"])
    f = [v / math.sqrt(dot(f, f)) for v in f]
    r = [f[1], -f[0], 0.0]
    r = [v / math.hypot(*r[:2]) for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = sub(q, c["pos"])
    k = 0.5 / math.tan(math.radians(c["fov"]) / 2) / dot(d, f)
    return W * (0.5 + dot(d, r) * k / aspect), H * (0.5 - dot(d, u) * k)


def screen(sh, x, y):
    """set place -> picture place (s, d)"""
    a = math.radians(sh["az"])
    return -math.cos(a) * x - math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y


def lead_of(sh):
    return sh.get("lead") or max(people(sh), key=lambda n: screen(sh, *people(sh)[n])[1])


def cam_dict(c):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    return dict(pos=(c["tx"] - c["dist"] * math.sin(az) * math.cos(el), c["ty"] + c["dist"] * math.cos(az) * math.cos(el), c["tz"] + c["dist"] * math.sin(el)),
                target=(c["tx"], c["ty"], c["tz"]), fov=c["fov"])


def camera(sh):
    """-> the S.cut values; the height is solved so that the lead's feet are at sh["feet"]"""
    dist = sh["hp"] / 2 / math.tan(math.radians(sh["fov"]) / 2)
    base = dict(dist=dist, az=sh["az"], el=sh["el"], fov=sh["fov"])
    if "tz" in sh:
        return dict(base, tx=sh["look"][0], ty=sh["look"][1], tz=sh["tz"])
    P = people(sh)
    fx, fy = P[lead_of(sh)]
    s, d = screen(sh, fx, fy)

    def solve(mid):
        tx, ty = place(sh, mid, d)
        lo, hi = -8.0, 25.0
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if project(cam_dict(dict(base, tx=tx, ty=ty, tz=m)), (fx, fy, ground(fx, fy)))[1] < sh.get("feet", 0.80) else (lo, m)
        return dict(base, tx=tx, ty=ty, tz=lo)
    if sh.get("mid") is not None:
        return solve(s + sh["mid"])
    lo, hi = -12.0, 12.0                                    # framed evenly: as much air left as right
    for _ in range(30):
        m = (lo + hi) / 2
        c = cam_dict(solve(m))
        e = [project(c, (*place(sh, screen(sh, *P[n])[0] + q * FACE[n], screen(sh, *P[n])[1]), 3.5))[0] for n in P for q in (-1, 1)]
        lo, hi = (m, hi) if min(e) + max(e) > 1 else (lo, m)
    return solve(lo)


def measure(sh):
    """where everybody is in the picture, 0..1. A face is counted without ears; "seen" is the share of its width that no
    nearer friend stands before; "face" = in | out | cut by the edge of the picture"""
    import heights as HT
    c, P, out = cam_dict(camera(sh)), people(sh), {}
    for n, (x, y) in P.items():
        lo, hi = HT.head_box(n, HT.size_of(n))
        s, d = screen(sh, x, y)
        g = ground(x, y)
        at = lambda q, z: project(c, (*place(sh, s + q, d), g + z))          # noqa: E731
        zf = lo[2] + 0.9 * FACE[n]
        out[n] = dict(left=at(-FACE[n], zf)[0], right=at(FACE[n], zf)[0], ear_left=at(lo[0], zf)[0], ear_right=at(hi[0], zf)[0],
                      top=at(0, hi[2])[1], chin=at(0, lo[2])[1], feet=at(0, 0)[1], d=d, at=(x, y), grass=g)
    for n, b in out.items():
        l, r = b["left"], b["right"]
        b["face"] = "out" if r <= 0.005 or l >= 0.995 else "in" if l >= -0.005 and r <= 1.005 else "cut"
        free = [q / 40 for q in range(41) if not any(o["left"] < l + (r - l) * q / 40 < o["right"] and o["top"] < b["chin"] - 0.02 and o["feet"] > b["top"]
                                                     for m, o in out.items() if o["d"] > b["d"])]
        b["seen"] = len(free) / 41
    return out


HOLD = 2.0                # seconds a shot stands in the bake, so that every pose has settled when it is drawn
FPS = 24


def frame_of(i):
    """the picture of shot i in the bake (1 = first)"""
    return int((i + 0.8) * HOLD * FPS)


def build():
    import anim
    import heights as HT
    S = anim.Scene("little_cloud_layout", duration=len(SHOTS) * HOLD, set_name="little_cloud_blocks")
    S.look = "toon3d"
    S.dof = -1.0
    S.abs0 = 12.0
    for n in ("pipo", "bomi", "miso", "tali"):
        a = S.actor(n, avatar=anim.sized(n, HT.size_of(n)), x=0.0, y=0.0, yaw=0)
        for i, sh in enumerate(SHOTS):
            P = people(sh)
            a.show(i * HOLD, n in P)
            if n not in P:
                continue
            x, y = P[n]
            _, joints, face = sh["who"].get(n, HAPPY)
            k = {c: 0.0 for c in ("head.nod", "head.turn", "torso.pitch", "larm.raise", "rarm.raise")}
            k.update({"root.x": x, "root.y": y, "root.z": ground(x, y), "root.yaw": yaw_of(sh, n)}, **joints)
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, face)
    for i, sh in enumerate(SHOTS):
        S.cut(i * HOLD, **camera(sh))
    return S
