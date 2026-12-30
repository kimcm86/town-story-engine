"""tiles.py <out bake.json>: the test stills as one bake (one still per frame)."""
import sys

from common import *  # noqa: F401,F403
import os

from common import BEARD_AT, CS, G, G0, at, cam, cloud_on, face_cam, high, local, shot_cam, stream, write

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

# --- D. the breaths as soft air (the motion maker's numbers: radius at the mouth, at the end; mouth = ahead, up for size 1)
SZ = dict(tali=6.08 / 5.0, miso=5.19 / 5.0, pipo=4.73 / 5.0)            # (size against the 5-stud model; only to place the mouth here)
MOUTH = dict(pipo=(1.35, 2.75), tali=(1.25, 3.10), miso=(1.25, 3.05))
KIND = dict(tali=("huge", 0.22, 1.1, 9, 0.5), miso=("thin", 0.13, 0.16, 34, 0.0), pipo=("round", 0.25, 0.25, 1, 0.0))
for wname in ("tali", "miso", "pipo"):
    kd, r0, r1, n, sp = KIND[wname]
    mx_, my_ = local(px, py, yw, 0, MOUTH[wname][0] * SZ[wname])
    mz_ = G(px, py) + MOUTH[wname][1] * SZ[wname] * (1.25 if wname == "tali" else 1.0)
    end = (mx_ + (mx_ - px) * 0.9, my_ + (my_ - py) * 0.9, mz_ + (4.2 if kd == "huge" else 3.0 if kd == "thin" else 0.9))
    pf = stream((mx_, my_, mz_ + 0.15), end, r0, r1, n, spread=sp)
    T.append(("D %s: %s breath" % (wname, kd), cam(px, py, 4.6, AZ - 55, 3, 12.0), {wname: (px, py, yw)}, dict(puffs=pf)))
    if wname == "tali":
        T.append(("D tali: huge breath, from the front", cam(px, py, 5.2, AZ, 3, 12.0), {wname: (px, py, yw)}, dict(puffs=pf)))

# --- E. the three planted tulips by Pipo (the layout's shot 15), the loose petal at rest and lifted; shot 1 without the front right one
import json  # noqa: E402
LAY = {s["shot"]: s for s in json.load(open(os.environ.get("LAYOUT", "/tmp/claude-0/s/391583893702/scratchpad/lcl_wt/studio/storyboards/little_cloud/layout.json")))["shots"]}
TU = list(at(5.0, 6.2))


def friends(n):
    return {k: at(*v["place"]) + (face_cam(LAY[n]["camera"]["az"]),) for k, v in LAY[n]["friends"].items()}


T.append(("E1 shot 15: Pipo by her tulips", shot_cam(LAY["15"]["camera"]), friends("15"), dict(tulips=dict(at=TU, lift=0.0))))
T.append(("E2 tulips close, petal lifted", cam(TU[0], TU[1], 2.2, -20, 0, 2.6), {}, dict(tulips=dict(at=TU, lift=1.0))))
T.append(("E3 tulips close, petal at rest", cam(TU[0], TU[1], 2.2, -20, 0, 2.6), {}, dict(tulips=dict(at=TU, lift=0.0))))

# --- F. tiny splashes: close on Miso's ears and the grass by her feet
for name, c, t in (("F1 splashes on her ears", cam(mx, my, 5.0, 22, 2, 3.2), 0.55), ("F2 splashes on the grass", cam(mx + 1.2, my, 0.5, 22, 8, 3.2), 0.71)):
    T.append((name, c, who, dict(cloud=dict(loc=[mx, my, gm + 6.2], yaw=myaw, w={"sit": 0.6}, scale=[1, 1, 1]),
                                 rain=dict(top=[mx, my, gm + 6.45], yaw=myaw, ground=gm + 0.02, head=[4.75, 1.12, 1.08], amount=1.0, t=t))))

# --- G. the hilltop of kids_hill_cloud through the layout's own cameras: is the sight free, are the tulips in their place
for n in ("1", "2", "4", "6", "7", "12", "20", "22"):
    T.append(("G shot %s: the set through the layout camera" % n, shot_cam(LAY[n]["camera"]), friends(n),
              dict(tulips=dict(at=TU, lift=0.0, which=[0, 1] if n in ("1", "3") else [0, 1, 2]))))
# --- H. the rainbow of shots 22 to 24: soft, wide, far out over the sea (the layout's place), never down to a friend
RB = dict(x=180.0 + 122.0, y=-14.0 - 700.0, r=188.0, w=20.0, up=0.87, z0=-0.3)
for n in ("22", "23", "24 start", "24 end"):
    T.append(("H shot %s: the rainbow" % n, shot_cam(LAY[n]["camera"]), friends(n), dict(rainbow=RB, tulips=dict(at=TU, lift=0.0))))
T.insert(1, ("A1c cover close: the eye holes", cam(px, py, 3.3, AZ, 2, 3.4), {"pipo": (px, py, yw)}, T[0][3]))

write(sys.argv[1], [(t[0], 0.0, i, t[1], t[2], t[3]) for i, t in enumerate(T)])
print(len(T), "stills:", ", ".join("%d %s" % (i + 1, t[0]) for i, t in enumerate(T)))
