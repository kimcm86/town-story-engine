"""One still of a beat for the look comparison (toon3d beside the cinema look): bake the beat, keep one frame,
open the eyes into the resting smile, and move the camera closer.

    python3 bounce/tools/cinema_bake.py <clip> <beat (from 0)> <frame (from 1, or -1 = last)> <out bake.json> [zoom] [who,who,...]

The picture is framed on the named friends' heads (default mellow,lolo,nubi); zoom divides the camera distance."""
import importlib.util
import json
import math
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, p) for p in ("core", "moves", "camera", "tools")] + [os.path.dirname(B)]
import anim  # noqa: E402

clip, beat, frame, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.6
who = (sys.argv[6] if len(sys.argv) > 6 else "mellow,lolo,nubi").split(",")
d = os.path.join(B, "clips", clip)
spec = importlib.util.spec_from_file_location("story", os.path.join(d, "story.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
os.environ["SEG"] = str(beat)
data = m.build(beat).bake(m.FPS)
fr = data["frames"][frame - 1 if frame > 0 else frame]
HAPPY = [60, -40, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0]         # blender/kids3d.py EXPR "happy": eyes open, closed smile
for n, a in fr["actors"].items():
    if a.get("act") and a.get("face"):
        a["face"] = "happy"
        a["act"] = HAPPY + list(a["act"][10:14])                 # (14 on: the talking mouth, core/lipsync.py)
        if len(a["act"]) > 10:
            a["act"][10] = 0.0                                   # no blink
c = fr["cam"]
tg = [sum(fr["actors"][n]["loc"][k] for n in who) / len(who) for k in range(3)]
tg[2] += float(os.environ.get("CINE_TZ", 3.0))
dv = [c["pos"][k] - c["target"][k] for k in range(3)]
r = math.sqrt(sum(v * v for v in dv)) / zoom
el = float(os.environ.get("CINE_EL", 4.0))
az = math.atan2(dv[1], dv[0]) + math.radians(float(os.environ.get("CINE_AZ", 0.0)))
e = math.radians(el)
c["pos"] = [tg[0] + r * math.cos(e) * math.cos(az), tg[1] + r * math.cos(e) * math.sin(az), tg[2] + r * math.sin(e)]
c["target"], c["sx"], c["sy"] = tg, 0.0, 0.0
fr["t"] = 0.0
data["frames"] = [fr, json.loads(json.dumps(fr))]                # two equal frames: frame 1 is the picture
anim.save(data, out)
print("cam", {k: (v if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in c.items()})
print({n: [round(v, 2) for v in a["loc"]] for n, a in fr["actors"].items() if a.get("vis")})
