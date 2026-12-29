"""tiles.py <out bake.json>: the test stills as one bake (one still per frame). Places from the VP's layout
(studio/reviews/vp/2026-12-29-little-cloud-layout.md): studs from the hilltop (180, -14)."""
import json
import math
import os
import sys

W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "bounce"))
sys.path[:0] = [os.path.join(W, p) for p in ("core", "camera")]
import hillmap as H  # noqa: E402
import shots  # noqa: E402

TOP = (180.0, -14.0)
G = lambda x, y: H.ground_z(x, y)  # noqa: E731


def at(dx, dy):
    return TOP[0] + dx, TOP[1] + dy


def face_cam(x, y, az):
    """yaw of a friend who looks at a camera at this world_az"""
    u = shots._u(az, 0)
    return math.degrees(math.atan2(-u[0], u[1]))


def local(x, y, yaw, lx, ly):
    a = math.radians(yaw)
    return x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a)


def cam(tx, ty, up, az, el, hh, fov=30.0):
    z = G(tx, ty) + up
    u = shots._u(az, el)
    d = hh / (2 * math.tan(math.radians(fov / 2)))
    return dict(pos=[tx + u[0] * d, ty + u[1] * d, z + u[2] * d], target=[tx, ty, z], roll=0, fov=fov, sx=0, sy=0)


T = []          # (name, camera, {who: (x, y, yaw)}, lc)


def cloud_on(x, y, yaw, lx, ly, lz, w, scale=(1, 1, 1)):
    cx, cy = local(x, y, yaw, lx, ly)
    return dict(loc=[cx, cy, G(x, y) + lz], yaw=yaw, w=w, scale=list(scale))


# --- A. cover -> small cloud -> sits on Bomi -> hat -> falls -> beard on Tali (plain, no face)
AZ = 20.0
px, py = at(0.0, 0.0)
yw = face_cam(px, py, AZ)
for name, lz, w, sc, c_az in (("A1 cover on Pipo", 0.15, {"cover": 1.0}, (1, 1, 1), AZ), ("A1b cover, from the side", 0.15, {"cover": 1.0}, (1, 1, 1), AZ - 55),
                              ("A2 shrinking, half way", 1.6, {"cover": 0.5}, (1, 1, 1), AZ), ("A3 small cloud above her", 5.3, {}, (1, 1, 1), AZ)):
    T.append((name, cam(px, py, 3.2, c_az, 4, 10.5), {"pipo": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, 0, 0.1 if "cover" in w else 0, lz, w, sc))))
bx, by = at(0.0, 0.0)
for name, lz, w, sc, c_az in (("A4 lands on Bomi (squashed)", 4.62, {"sit": 1.0}, (1.12, 1.12, 0.78), AZ), ("A5 hat on Bomi", 4.62, {"hat": 1.0}, (1, 1, 1), AZ),
                              ("A5b hat, three quarter", 4.62, {"hat": 1.0}, (1, 1, 1), AZ - 40), ("A6 hat to beard, half way in the air", 6.0, {"hat": 0.5, "beard": 0.5}, (1, 1, 1), AZ)):
    T.append((name, cam(bx, by, 3.6, c_az, 4, 10.5), {"bomi": (bx, by, yw)}, dict(cloud=cloud_on(bx, by, yw, 0, 0.25, lz, w, sc))))
for name, w, c_az in (("A7 beard on Tali", {"beard": 1.0}, AZ), ("A7b beard, from the side", {"beard": 1.0}, AZ - 60)):
    T.append((name, cam(bx, by, 3.6, c_az, 4, 10.5), {"tali": (bx, by, yw)}, dict(cloud=cloud_on(bx, by, yw, 0, 1.10, 3.50, w))))
T.append(("A8 stretched upward", cam(bx, by, 3.6, AZ, 4, 10.5), {}, dict(cloud=cloud_on(bx, by, yw, 0, 0, 2.2, {"tall": 1.0}))))

# --- B. the big clouds 16.5 above the grass, shot 6's and 18's camera; the little one 0.8 under the low bump
PL = {"pipo": (4.9, 2.9), "bomi": (1.0, 0.6), "miso": (-1.6, -0.9), "tali": (-5.3, -3.0)}
gx, gy = at(-0.5, -1.0)
g0 = G(*TOP)
who = {k: at(*v) + (face_cam(0, 0, 60) ,) for k, v in PL.items()}
bigat = [gx, gy, g0 + 16.5]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudshape as CS  # noqa: E402
low = CS.gap_bump(CS.ball(40)[0])            # the low bump hangs this far under the other undersides
for name, c in (("B1 shot 6: all four, big clouds above", cam(gx, gy, 9.5, 60, -3, 23.5)), ("B2 big clouds from below, close", cam(gx, gy, 16.5, 60, -14, 13.0)),
                ("B3 the gap (shot 18): little cloud 0.8 under", cam(gx, gy, 16.5 - low - 1.6, 60, -2, 7.5))):
    _a = math.radians(60.0)
    lit = dict(loc=[gx - 0.5 * math.cos(_a), gy - 0.5 * math.sin(_a), g0 + 16.5 - low - 0.8 - 2.92], yaw=face_cam(0, 0, 60), w={"tall": 1.0}, scale=[1, 1, 1])
    T.append((name, c, who, dict(big=bigat, big_yaw=60.0, cloud=lit)))

# --- C. rain on Miso only (shots 11 to 13): the cloud 1 stud above her ears; full, thinning, the last drop
PN = {"bomi": (4.4, -1.2), "miso": (-0.4, 2.8), "tali": (-2.7, -1.6)}
who = {k: at(*v) + (face_cam(0, 0, 22),) for k, v in PN.items()}
mx, my, myaw = who["miso"]
gm = G(mx, my)
for name, c, amount, t in (("C1 shot 12: rain only on Miso", cam(mx, my, 6.0, 22, 2, 18.0), 1.0, 0.50), ("C2 close: full rain", cam(mx, my, 4.4, 22, 3, 9.5), 1.0, 0.50),
                           ("C2b close, from the side", cam(mx, my, 4.4, 22 - 70, 3, 9.5), 1.0, 0.62), ("C3 thinning out", cam(mx, my, 4.4, 22, 3, 9.5), 0.35, 0.80),
                           ("C4 the last drop", cam(mx, my, 4.4, 22, 3, 9.5), 0.02, 1.02)):
    T.append((name, c, who, dict(cloud=dict(loc=[mx, my, gm + 6.2], yaw=myaw, w={"sit": 0.6}, scale=[1, 1, 1]),
                                 rain=dict(top=[mx, my, gm + 6.45], yaw=myaw, ground=gm + 0.02, head=[4.75, 1.12, 1.08], amount=amount, t=t))))

FAR = (3000.0, 3000.0)
names = sorted({w for _, _, a, _ in T for w in a})
frames = []
for i, (name, c, a, lc) in enumerate(T):
    acts = {}
    for w in names:
        J = {k: [0, 0, 0] for k in ("Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg")}
        x, y, yaw = a.get(w, FAR + (0,))
        acts[w] = dict(loc=[x, y, G(x, y) if w in a else 0.0], yaw=math.radians(yaw), joints=J, face=None, vis=w in a)
    frames.append(dict(t=0.0, cut=i, cam=c, actors=acts, heads={}))
d = dict(fps=24, frames=frames, set="kids_hill_sea", look="toon3d", props=[], actors={w: w for w in names}, joint_order={}, abs0=3.0,
         lc=dict(frames=[t[3] for t in T]))
json.dump(d, open(sys.argv[1], "w"))
json.dump([t[0] for t in T], open(sys.argv[1] + ".names", "w"))
print(len(T), "stills:", ", ".join("%d %s" % (i + 1, t[0]) for i, t in enumerate(T)))
