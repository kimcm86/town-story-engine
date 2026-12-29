"""what tiles.py (stills) and clips.py (short clips) share: places from the VP's layout, in studs from the hilltop (180, -14)"""
import json
import math
import os
import sys

W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "bounce"))
sys.path[:0] = [os.path.join(W, p) for p in ("core", "camera", "render")]
import hillmap as H  # noqa: E402
import shots  # noqa: E402
import cloudshape as CS  # noqa: E402,F401

TOP = (180.0, -14.0)
G = lambda x, y: H.ground_z(x, y)  # noqa: E731
G0 = G(*TOP)
FAR = (3000.0, 3000.0)
BEARD_AT = (0.0, 1.00, 3.70)       # on Tali: the beard's top middle, from her feet (her front is +y)
HEAD = dict(bomi=4.62)             # where a sitting cloud's underside is


def at(dx, dy):
    return TOP[0] + dx, TOP[1] + dy


def face_cam(az):
    """yaw (deg) of a friend who looks at a camera at this world_az"""
    u = shots._u(az, 0)
    return math.degrees(math.atan2(-u[0], u[1]))


def local(x, y, yaw, lx, ly):
    a = math.radians(yaw)
    return x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a)


def cam(tx, ty, up, az, el, hh, fov=30.0, z=None):
    z = (G(tx, ty) if z is None else z) + up
    u = shots._u(az, el)
    d = hh / (2 * math.tan(math.radians(fov / 2)))
    return dict(pos=[tx + u[0] * d, ty + u[1] * d, z + u[2] * d], target=[tx, ty, z], roll=0, fov=fov, sx=0, sy=0)


def cloud_on(x, y, yaw, lx, ly, lz, w, scale=(1, 1, 1), tilt=0.0):
    cx, cy = local(x, y, yaw, lx, ly)
    return dict(loc=[cx, cy, G(x, y) + lz], yaw=yaw, w=w, scale=list(scale), tilt=tilt)


def high(touch=0.0, kind="tiptoe"):
    """shots 18 and 21 of the layout: camera 15.6 above the hilltop, az 20, picture 6 high; the big clouds' low lobe at 16.5;
    the little cloud under it with this gap (0.8 = "almost", -0.1 = it touches); a deep plain blue wall behind"""
    az, (gx, gy) = 20.0, at(-0.5, -1.0)
    yw = face_cam(az)
    c = cam(gx, gy, 15.6, az, 0, 6.0, z=G0)
    bx, by = local(gx, gy, yw, -CS.LOW[0], 0.0)
    h = 1.94 * (1.10 if kind == "tiptoe" else 1.0)
    u = shots._u(az, 0)
    r = (u[1], -u[0])
    wall = [[gx - u[0] * 45 + r[0] * sx * 90, gy - u[1] * 45 + r[1] * sx * 90, G0 + 15.6 + sz * 60] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return c, dict(big=[bx, by, G0 + 16.5], big_yaw=yw, deep=wall,
                   cloud=dict(loc=[gx, gy, G0 + 16.5 - touch - h], yaw=yw, w={kind: 1.0} if kind != "normal" else {}, scale=[1, 1, 1]))


def write(path, T, fps=24, set_name="kids_hill_cloud"):
    """T = [(name, time, cut, camera, {who: (x, y, yaw)}, lc)]"""
    names = sorted({w for t in T for w in t[4]})
    frames = []
    for name, t, cut, c, a, lc in T:
        acts = {}
        for w in names:
            J = {k: [0, 0, 0] for k in ("Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg")}
            x, y, yaw = a.get(w, FAR + (0,))
            acts[w] = dict(loc=[x, y, G(x, y) if w in a else 0.0], yaw=math.radians(yaw), joints=J, face=None, vis=w in a)
        frames.append(dict(t=t, cut=cut, cam=c, actors=acts, heads={}))
    d = dict(fps=fps, frames=frames, set=set_name, look="toon3d", props=[], actors={w: w for w in names}, joint_order={}, abs0=3.0,
             lc=dict(frames=[t[5] for t in T], kind=int(os.environ["EYE_KIND"]) if "EYE_KIND" in os.environ else None))
    json.dump(d, open(path, "w"))
    json.dump([t[0] for t in T], open(path + ".names", "w"))


def shot_cam(c):
    """a camera of the layout (layout.json "camera")"""
    return cam(TOP[0] + c["tx"], TOP[1] + c["ty"], c["tz"], c["az"], c.get("el", 0), 2 * c["dist"] * math.tan(math.radians(c["fov"] / 2)), c["fov"], z=G0)


def stream(p0, p1, r0, r1, n, strength=0.3, spread=0.0, seed=1):
    """a breath caught at one moment: n soft puffs on the way from the mouth p0 to p1, growing from r0 to r1 and fading"""
    import random
    rr = random.Random(seed)
    out = []
    for i in range(n):
        u = (i + 0.5) / n
        out.append([p0[0] + (p1[0] - p0[0]) * u + rr.uniform(-spread, spread) * u, p0[1] + (p1[1] - p0[1]) * u + rr.uniform(-spread, spread) * u,
                    p0[2] + (p1[2] - p0[2]) * u, r0 + (r1 - r0) * u, strength * (1 - 0.75 * u)])
    return out
