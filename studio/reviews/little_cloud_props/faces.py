"""faces.py <out bake.json>: the stills of the cloud's face sheet (for the VP and the copyright check), in film light on the hilltop."""
import sys

from common import BEARD_AT, G, G0, at, cam, cloud_on, face_cam, high, write

AZ = 20.0
px, py = at(0.0, 0.0)
yw = face_cam(AZ)
T = []
import os  # noqa: E402

KIND = int(os.environ.get("EYE_KIND", "0"))          # which of the two eye designs
OPEN, SHUT, OH = dict(kind=KIND), dict(lid=0.0, kind=KIND), dict(oh=1.0, kind=KIND)


def fl(w, face, lz=6.0, tilt=0.0):
    return dict(cloud=dict(cloud_on(px, py, yw, 0, 0, lz, w, tilt=tilt), face=face))


C = lambda az=AZ, el=0, hh=6.4, up=7.0: cam(px, py, up, az, el, hh)      # noqa: E731
T += [("1 floating: eyes open, a tiny smile", C(), {}, fl({}, OPEN)),
      ("2 closed, happy", C(), {}, fl({}, SHUT)),
      ("3 a small surprise", C(), {}, fl({}, OH)),
      ("4 looking to the side and up", C(), {}, fl({}, dict(look=(1.0, 0.8), kind=KIND))),
      ("5 three quarter", C(AZ - 40), {}, fl({}, OPEN)),
      ("6 from the side", C(AZ - 75), {}, fl({}, OPEN)),
      ("7 from below", C(AZ, -22, up=6.6), {}, fl({}, OPEN)),
      ("8 from above", C(AZ, 25, up=7.2), {}, fl({}, OPEN)),
      ("9 on tiptoe", C(up=7.1), {}, fl({"tiptoe": 1.0}, OH)),
      ("10 sitting (as on a head)", C(up=6.8), {}, fl({"sit": 1.0}, OPEN))]
hat = dict(cloud=dict(cloud_on(px, py, yw, 0, 0.15, 4.05, {"hat": 1.0}), face=OPEN))
T += [("11 as a hat on Pipo", cam(px, py, 3.4, AZ, 3, 8.5), {"pipo": (px, py, yw)}, hat),
      ("12 hat, close", cam(px, py, 4.5, AZ, 0, 5.0), {"pipo": (px, py, yw)}, hat),
      ("13 hat, three quarter", cam(px, py, 4.6, AZ - 40, 3, 5.0), {"pipo": (px, py, yw)}, hat)]
bd = dict(cloud=dict(cloud_on(px, py, yw, *BEARD_AT, {"beard": 1.0}), face=OPEN))
T += [("14 as a beard on Tali", cam(px, py, 3.9, AZ, 3, 8.5), {"tali": (px, py, yw)}, bd),
      ("15 beard, close", cam(px, py, 3.5, AZ, 0, 4.2), {"tali": (px, py, yw)}, bd),
      ("16 beard, from the side", cam(px, py, 3.6, AZ - 60, 3, 5.0), {"tali": (px, py, yw)}, bd)]
# the family: sleepy and smiling, the little one clearly the smallest
c, lc = high(1.6, "normal")
gx, gy = at(-0.5, -1.0)
lc = dict(lc, big_faces=True, cloud=dict(lc["cloud"], face=OPEN))
T += [("17 the family asleep, the little one under them", cam(gx, gy, 16.6, 20, 0, 17.0, z=G0), {}, lc),
      ("18 the family, three quarter", cam(gx, gy, 16.6, 55, -4, 17.0, z=G0), {}, lc),
      ("19 close under the big one", cam(gx, gy, 15.9, 20, 0, 8.0, z=G0), {}, lc)]
PL = {"pipo": (4.9, 2.9), "bomi": (1.0, 0.6), "miso": (-1.6, -0.9), "tali": (-5.3, -3.0)}
who = {k: at(*v) + (face_cam(60),) for k, v in PL.items()}
far = dict(lc, big_yaw=face_cam(60), deep=None, cloud=dict(cloud_on(gx, gy, face_cam(60), 0, 0, 8.5, {}), face=OPEN))
T.append(("20 at film distance (shot 6)", cam(gx, gy, 9.5, 60, -3, 23.5), who, far))
write(sys.argv[1], [(t[0], 0.0, i, t[1], t[2], t[3]) for i, t in enumerate(T)])
print(len(T), "stills:", ", ".join("%d %s" % (i + 1, t[0]) for i, t in enumerate(T)))
