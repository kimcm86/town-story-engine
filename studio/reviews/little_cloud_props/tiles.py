"""tiles.py <out bake.json>: the test stills as one bake (one still per frame)."""
import sys

from common import *  # noqa: F401,F403
from common import BEARD_AT, CS, G, G0, at, cam, cloud_on, face_cam, high, write

T = []          # (name, camera, {who: (x, y, yaw)}, lc)
# --- A. cover -> small cloud -> sits on Bomi -> hat -> falls -> beard on Tali (plain, no face)
AZ = 20.0
px, py = at(0.0, 0.0)
yw = face_cam(AZ)
for name, lz, w, sc, c_az in (("A1 cover on Pipo", 0.15, {"cover": 1.0}, (1, 1, 1), AZ), ("A1b cover, from the side", 0.15, {"cover": 1.0}, (1, 1, 1), AZ - 55),
                              ("A3 small cloud above her", 5.3, {}, (1, 1, 1), AZ)):
    T.append((name, cam(px, py, 3.2, c_az, 4, 10.5), {"pipo": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, 0, 0.1 if "cover" in w else 0, lz, w, sc))))
for name, lz, w, sc, c_az in (("A4 lands on Bomi (squashed)", 4.62, {"sit": 1.0}, (1.12, 1.12, 0.78), AZ), ("A5 hat on Bomi", 4.62, {"hat": 1.0}, (1, 1, 1), AZ),
                              ("A5b hat, three quarter", 4.62, {"hat": 1.0}, (1, 1, 1), AZ - 40)):
    T.append((name, cam(px, py, 3.6, c_az, 4, 10.5), {"bomi": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, 0, 0.25, lz, w, sc))))
for name, c in (("A7 beard on Tali", cam(px, py, 3.6, AZ, 4, 10.5)), ("A7b beard, from the side", cam(px, py, 3.6, AZ - 75, 4, 10.5)),
                ("A7c beard, three quarter", cam(px, py, 3.6, AZ - 40, 4, 10.5)), ("A7d beard, close", cam(px, py, 3.6, AZ, 2, 5.0))):
    T.append((name, c, {"tali": (px, py, yw)}, dict(cloud=cloud_on(px, py, yw, *BEARD_AT, {"beard": 1.0}))))

# --- B. the big clouds: shot 6's wide picture, from below, then the layout's shots 18 (the gap) and 21 (it touches)
PL = {"pipo": (4.9, 2.9), "bomi": (1.0, 0.6), "miso": (-1.6, -0.9), "tali": (-5.3, -3.0)}
gx, gy = at(-0.5, -1.0)
who = {k: at(*v) + (face_cam(60),) for k, v in PL.items()}
_, hi = high(0.8)
wide = dict(hi, big_yaw=face_cam(60), deep=None)
T.append(("B1 shot 6: all four, big clouds above", cam(gx, gy, 9.5, 60, -3, 23.5), who, wide))
T.append(("B2 big clouds from below", cam(gx, gy, 14.0, 60, -16, 15.0), who, wide))
for name, gap, kind in (("B3 shot 18: almost (gap 0.8, on tiptoe)", 0.8, "tiptoe"), ("B4 shot 18 with the normal cloud", 0.8, "normal"), ("B5 shot 21: it touches", -0.1, "tiptoe")):
    c, lc = high(gap, kind)
    T.append((name, c, {}, lc))

# --- C. rain on Miso only (shots 11 to 13): the cloud 1 stud above her ears; full, thinning, the last drop
PN = {"bomi": (4.4, -1.2), "miso": (-0.4, 2.8), "tali": (-2.7, -1.6)}
who = {k: at(*v) + (face_cam(22),) for k, v in PN.items()}
mx, my, myaw = who["miso"]
gm = G(mx, my)
for name, c, amount, t in (("C1 shot 12: rain only on Miso", cam(mx, my, 6.0, 22, 2, 18.0), 1.0, 0.50), ("C2 close: full rain", cam(mx, my, 4.4, 22, 3, 9.5), 1.0, 0.50)):
    T.append((name, c, who, dict(cloud=dict(loc=[mx, my, gm + 6.2], yaw=myaw, w={"sit": 0.6}, scale=[1, 1, 1]),
                                 rain=dict(top=[mx, my, gm + 6.45], yaw=myaw, ground=gm + 0.02, head=[4.75, 1.12, 1.08], amount=amount, t=t))))

write(sys.argv[1], [(t[0], 0.0, i, t[1], t[2], t[3]) for i, t in enumerate(T)])
print(len(T), "stills:", ", ".join("%d %s" % (i + 1, t[0]) for i, t in enumerate(T)))
