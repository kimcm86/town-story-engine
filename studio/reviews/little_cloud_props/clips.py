"""clips.py <out bake.json>: four short clips to check the plain cloud in motion (24 pictures a second; one cut each):
1 the cover pops off Pipo, 2 the cloud lands on Bomi and becomes a hat, 3 it drops onto Tali's chin as a beard, 4 the rain over Miso."""
import math
import sys

from common import BEARD_AT, G, at, cam, cloud_on, face_cam, write

FPS = 24
AZ = 20.0
px, py = at(0.0, 0.0)
yw = face_cam(AZ)
T = []


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def bounce(u, amt):
    """after a landing: squash, then a soft spring back (u from 0)"""
    return 0.0 if u < 0 else amt * math.exp(-4.5 * u) * math.cos(9.0 * u)


# 1. cover: breathes on Pipo, squashes (2 pictures), pops off in 3 pictures (no slow blend), floats up with a little spring
C = cam(px, py, 3.6, AZ, 4, 12.0)
for i in range(48):
    t = i / FPS
    if i < 14:
        b = 0.02 * math.sin(t * 7)
        w, lz, sc = {"cover": 1.0}, 0.15, (1 - b, 1 - b, 1 + b)
    elif i < 16:                                   # the squash that hides the change
        u = (i - 13) / 2
        w, lz, sc = {"cover": 1.0}, 0.15, (1 + 0.10 * u, 1 + 0.10 * u, 1 - 0.16 * u)
    elif i < 19:                                   # 3 pictures: the cover is gone
        u = (i - 15) / 3
        w, lz, sc = {"cover": 1 - u}, lerp(0.15, 4.6, u), (lerp(1.10, 0.90, u), lerp(1.10, 0.90, u), lerp(0.84, 1.18, u))
    else:
        u = (i - 18) / FPS
        s = bounce(u, 0.18)
        w, lz, sc = {}, 5.3 - 0.7 * math.exp(-5 * u) + 0.06 * math.sin(u * 4), (1 - 0.5 * s, 1 - 0.5 * s, 1 + s)
    T.append(("1 cover", t, 0, C, {"pipo": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, 0, 0.1 * w.get("cover", 0), lz, w, sc))))

# 2. hat: the cloud sinks onto Bomi's head, squashes, sits; then (her puff) it becomes a hat in 4 pictures with a small spring
C = cam(px, py, 3.9, AZ, 4, 10.5)
for i in range(60):
    t = i / FPS
    if i < 12:
        u = ease(i / 12)
        w, lz, sc = {"sit": u * 0.6}, lerp(6.6, 4.62, u * u), (1, 1, 1)
    elif i < 34:
        s = bounce((i - 12) / FPS, 0.22)
        w, lz, sc = {"sit": 1.0}, 4.62, (1 + 0.5 * s, 1 + 0.5 * s, 1 - s)
    else:
        u = min(1.0, (i - 33) / 4)
        s = bounce((i - 37) / FPS, 0.16)
        w, lz, sc = {"sit": 1 - u, "hat": u}, 4.62, (1 + 0.5 * s, 1 + 0.5 * s, 1 - s)
    T.append(("2 hat", t, 1, C, {"bomi": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, 0, 0.25, lz, w, sc))))

# 3. beard: the cloud slips down before Tali's face and hangs from her chin; a stretch, then a small swing
C = cam(px, py, 4.1, AZ - 25, 4, 10.5)
bx, by, bz = BEARD_AT
for i in range(54):
    t = i / FPS
    if i < 10:
        u = i / 10
        w, lz, ly, sc, tilt = {"beard": ease(u * 1.3)}, lerp(6.9, bz, u * u), lerp(by + 1.1, by, u * u), (1, 1, 1), 0.0
        lz -= 0.0 if w["beard"] > 0.99 else 1.94 * (1 - w["beard"]) * (1 - u)      # (a normal cloud's origin is its underside)
    else:
        u = (i - 10) / FPS
        s = bounce(u, 0.20)
        w, lz, ly, sc, tilt = {"beard": 1.0}, bz, by, (1 - 0.4 * s, 1 - 0.4 * s, 1 + s), 9 * math.exp(-3 * u) * math.sin(8 * u)
    T.append(("3 beard", t, 2, C, {"tali": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, bx, ly, lz, w, sc, tilt))))

# 4. rain on Miso only: starts, full, thins out to the last drop
PN = {"bomi": (4.4, -1.2), "miso": (-0.4, 2.8), "tali": (-2.7, -1.6)}
who = {k: at(*v) + (face_cam(22),) for k, v in PN.items()}
mx, my, myaw = who["miso"]
gm = G(mx, my)
C = cam(mx, my, 5.0, 22, 3, 13.0)
for i in range(84):
    t = i / FPS
    amount = ease(t / 0.5) if t < 1.6 else max(0.02 if t < 3.2 else 0.0, 1 - ease((t - 1.6) / 1.2))
    b = 0.03 * math.sin(t * 9) * min(1.0, amount * 3)
    T.append(("4 rain", t, 3, C, who, dict(cloud=dict(loc=[mx, my, gm + 6.2], yaw=myaw, w={"sit": 0.6}, scale=[1 + b, 1 + b, 1 - b]),
                                           rain=dict(top=[mx, my, gm + 6.45], yaw=myaw, ground=gm + 0.02, head=[4.75, 1.12, 1.08], amount=amount, t=t))))

write(sys.argv[1], T, FPS)
cuts = [t[2] for t in T]
print(len(T), "pictures:", ", ".join("%s %d-%d" % (n, cuts.index(k) + 1, len(cuts) - cuts[::-1].index(k)) for k, n in enumerate(("cover", "hat", "beard", "rain"))))
