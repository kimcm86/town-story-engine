"""Film 5 (little_cloud): block layouts of single shots for the VP, before any motion or colour. Stills only.

    bake build() to <dir>/bake.json, draw the frames frame_of(i) with blender_render.py --grey workbench --pick ...,
    then KIDS_AVATARS=<approved models> python3 bounce/tools/layout_sheet.py <dir> <sheet.jpg> <numbers.json>

One frame a shot. The friends are the real models, unchanged. The cloud, the hill, the sea, the rain and the rainbow
are plain stand-ins (render/setlib/little_cloud_blocks.py): no face and no colour on the cloud. Bomi's trunk is as
it is in his model: his blowing is not built.

Places are given as the picture sees them, in studs: s = to the right on screen, d = toward the camera, both from the
hilltop, turned by the shot's az. "hp" = height of the picture at the lead friend, "feet" = where the lead's feet
are (0 = top of the picture, 1 = bottom); the camera height follows from it. The hilltop (180, -14) is the origin."""
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core")]
import hillmap  # noqa: E402

TOP = (180.0, -14.0)
TOP_Z = hillmap.ground_z(*TOP)
BIG_LOW = 16.5            # lower edge of the big clouds above the grass
# friends: name -> (s, d, turn of the body from facing the camera (+ = to screen right), head keys, face)
SHOTS = [
    dict(shot="6", line=7, word="Up", az=70, el=-3, fov=30, hp=22.0, lead="bomi", ts=0.3, feet=0.78,
         friends=dict(pipo=(-4.5, -1.6, 35, dict(nod=-24, turn=0), "happy"), bomi=(-1.0, 0.0, 40, dict(nod=-20), "happy"),
                      miso=(1.95, 0.6, -25, dict(nod=-24), "happy"), tali=(4.65, -1.8, -25, dict(nod=-24), "happy")),
         cloud=dict(s=-1.0, d=0.0, top=11.5), steps=(7.5, 9.5), big=dict(s=0, d=0)),
    dict(shot="12", line=14, word="me", az=0, el=2, fov=30, hp=17.4, lead="miso", ts=0.0, feet=0.80,
         friends=dict(miso=(0, 3.0, 0, dict(nod=0), "talk"), bomi=(-3.0, -3.0, 0, dict(turn=10, nod=-4), "happy"),
                      tali=(3.6, -2.5, 0, dict(turn=-18, nod=4), "happy")),
         cloud=dict(s=0, d=3.0, low=6.2), rain=True),
    dict(shot="14", line=16, word="Pipo", az=30, el=2, fov=30, hp=17.4, lead="miso", ts=-0.25, feet=0.80,
         friends=dict(miso=(0.3, 3.0, -25, dict(turn=-8), "happy"), bomi=(-2.9, -3.0, -18, dict(turn=-8), "happy"),
                      tali=(3.3, -2.5, -22, dict(turn=-10, nod=4), "talk")),
         cloud=dict(s=0.3, d=3.0, low=5.9)),
    dict(shot="16", line=18, word="together", az=15, el=2, fov=30, hp=17.4, lead="miso", ts=-0.25, feet=0.80,
         friends=dict(miso=(0.3, 3.0, 0, dict(turn=-15), "happy"), bomi=(-2.9, -3.0, -5, dict(turn=20), "talk"),
                      tali=(3.45, -2.5, 5, dict(turn=-20, nod=4), "happy"), pipo=(-5.5, 4.5, 180, dict(), "happy")),
         cloud=dict(s=0.3, d=3.0, low=5.9)),
    dict(shot="19", line=19, word="tiny", az=-8, el=2, fov=30, hp=13.6, lead="tali", ts=0.0, feet=0.80,
         friends=dict(tali=(0.5, 4.0, -18, dict(turn=0), "talk"), bomi=(-2.65, -5.0, 0, dict(nod=-16), "happy"),
                      miso=(3.25, -3.5, 0, dict(turn=-12, nod=-6), "happy"))),
    dict(shot="24 start", line=24, word="tiny", az=5, el=-2, fov=45, hp=10.0, lead="pipo", ts=-0.8, feet=0.80,
         friends=dict(pipo=(-0.8, 4.0, 0, dict(nod=-4), "talk"), bomi=(-3.4, -2.0, -5, dict(turn=20), "happy"),
                      miso=(1.7, -3.5, 0, dict(turn=-15), "happy"), tali=(4.15, -1.5, 5, dict(turn=-20, nod=6), "happy")),
         rainbow=True),
    dict(shot="24 end", line=24, word="Bye-bye", az=5, el=-9, fov=45, hp=17.4, lead="pipo", ts=0.0, feet=0.80,
         friends=dict(pipo=(-0.8, 4.0, 0, dict(nod=-6), "talk"), bomi=(-3.4, -2.0, -5, dict(nod=-8), "happy"),
                      miso=(1.7, -3.5, 0, dict(nod=-8), "happy"), tali=(4.15, -1.5, 5, dict(nod=-6), "happy")),
         cloud=dict(s=0.5, d=-5.0, top=18.2), big=dict(s=0, d=-7.0), rainbow=True),
    dict(shot="18", line=19, word="Almost", az=20, el=0, fov=30, hp=6.0, lead=None, ts=0.0, tz=BIG_LOW - 0.4,
         friends={}, cloud=dict(s=0, d=0, top=BIG_LOW - 0.8), big=dict(s=0, d=0, bump=True), deep=True),
]


BOW = dict(y=-700.0, r=250.0, w=26.0)      # the rainbow stands far out on the sea


def cloud_mid(c):
    """height of the little cloud's middle from its given top or lower edge (it is 1.9 high)"""
    return c["top"] - 0.95 if "top" in c else c["low"] + 0.95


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


def camera(sh):
    """-> the S.cut values; the height is solved so that the lead's feet are at sh["feet"]"""
    dist = sh["hp"] / 2 / math.tan(math.radians(sh["fov"]) / 2)
    if sh["lead"] is None:
        tx, ty = place(sh, sh["ts"], 0)
        return dict(tx=tx, ty=ty, tz=sh["tz"], dist=dist, az=sh["az"], el=sh["el"], fov=sh["fov"])
    s, d = sh["friends"][sh["lead"]][:2]
    tx, ty = place(sh, sh["ts"], d)
    fx, fy = place(sh, s, d)
    az, el = math.radians(sh["az"]), math.radians(sh["el"])

    def feet(tz):
        pos = (tx - dist * math.sin(az) * math.cos(el), ty + dist * math.cos(az) * math.cos(el), tz + dist * math.sin(el))
        return project(dict(pos=pos, target=(tx, ty, tz), fov=sh["fov"]), (fx, fy, ground(fx, fy)))[1]
    lo, hi = -5.0, 20.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if feet(m) < sh["feet"] else (lo, m)
    return dict(tx=tx, ty=ty, tz=lo, dist=dist, az=sh["az"], el=sh["el"], fov=sh["fov"])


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
            f = sh["friends"].get(n)
            a.show(i * HOLD, f is not None)
            if not f:
                continue
            x, y = place(sh, f[0], f[1])
            k = {"root.x": x, "root.y": y, "root.z": ground(x, y), "root.yaw": sh["az"] + f[2],
                 "head.nod": f[3].get("nod", 0), "head.turn": f[3].get("turn", 0)}
            a.key(i * HOLD, k)
            a.key((i + 0.97) * HOLD, k)
            a.face(i * HOLD, f[4])
    for i, sh in enumerate(SHOTS):
        S.cut(i * HOLD, **camera(sh))
    return S
