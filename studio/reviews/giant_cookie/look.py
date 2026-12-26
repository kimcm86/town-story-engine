"""Pictures of many beats from ONE Blender start (the start costs a minute, a picture about a second).

    KIDS_AVATARS=... python3 studio/reviews/giant_cookie/look.py out.jpg 0:0.05,0.5,1.0 5:1-49/2 ...

Each argument is beat:frames; a number with a dot is a share of the beat, a-b/s a range (every s-th frame).
It bakes the beats, puts the wanted frames of all of them into one bake (all beats share the set and the cast) and
draws that in grey. One row per beat, or COLS=8 to wrap. RES=270x480. Ears and tails settle only in ranges.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = os.path.join(W, "bounce", "clips", os.environ.get("CLIP", "giant_cookie"))
for p_ in ("core", "moves", "camera", "tools"):
    sys.path.insert(0, os.path.join(W, "bounce", p_))
sys.path.insert(0, W)
import anim  # noqa: E402
import propinfo  # noqa: E402
import settings  # noqa: E402

RES = os.environ.get("RES", "270x480")
spec = importlib.util.spec_from_file_location("story", os.path.join(C, "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)


def wanted(fr, n):
    out = []
    for x in fr.split(","):
        if "-" in x:
            r, _, s = x.partition("/")
            a, b = r.split("-")
            out += list(range(int(a), min(n, int(b or n)) + 1, int(s or 1)))
        else:
            out.append(max(1, min(n, int(round(float(x) * n)) if "." in x else int(x))))
    return out


def at(path, t):
    """Linear along the keys (t, x, y, yaw, z, pitch)."""
    p = [list(k) + [0.05, 0.0][len(k) - 4:] for k in path]
    if t <= p[0][0]:
        return p[0][1:6]
    for a, b in zip(p, p[1:]):
        if t <= b[0]:
            q = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * q for i in range(1, 6)]
    return p[-1][1:6]


tmp = tempfile.mkdtemp(prefix="look_", dir=os.environ.get("TMPDIR"))
big, label, rows, props, fx, turned = None, [], [], {}, [], {}
sun = None
for a in sys.argv[2:]:
    b, fr = a.split(":")
    os.environ["SEG"] = b
    f = os.path.join(tmp, "b.json")
    anim.save(st.build(int(b)).bake(st.FPS), f)
    d = json.load(open(f))
    n = len(d["frames"])
    if big is None:
        big = {k: v for k, v in d.items() if k not in ("frames", "props", "effects", "actors", "sun_az", "events")}
        big.update(frames=[], effects=[], events=[], pass_by=[], props=[], actors={}, held={})
        sun = d.get("sun_az")
    big["actors"].update({k: v for k, v in d["actors"].items() if not k.startswith("_")})
    F = wanted(fr, n)
    rows.append(len(F))
    if d.get("sun_az") is not None and big.get("sun_az") is None and len(sys.argv) == 3:
        big["sun_az"] = d["sun_az"]
    k0 = len(big["frames"])
    for f_ in F:
        fr_ = d["frames"][f_ - 1]
        fr_["actors"] = {k: v for k, v in fr_["actors"].items() if not k.startswith("_")}
        k = len(big["frames"])
        fr_["cut"] = 1000 * int(b) + fr_.get("cut", 0)
        big["pass_by"].append(fr_["cut"])
        for w_, its in (d.get("held") or {}).items():       # what a friend holds in that frame
            for it_, t0_, t1_ in its:
                if t0_ <= (f_ - 1) / d["fps"] <= t1_:
                    big["held"].setdefault(w_, []).append([it_, round((k - 0.3) / d["fps"], 4), round((k + 0.3) / d["fps"], 4)])
        big["frames"].append(fr_)
        label.append("B%s f%d/%d" % (b, f_, n))
        for p in d.get("props", []):
            if p.get("kind") != "lib":
                continue
            t = (f_ - 1) / d["fps"]
            vis = all(v for tv, v in sorted(p.get("vis") or [])[-1:] ) if p.get("vis") else True
            if p.get("vis"):
                vis = [v for tv, v in p["vis"] if t + 1e-6 >= tv][-1:] in ([True], [])
            q = at(p["path"], t) if p.get("path") else [p["pos"][0], p["pos"][1], p["yaw"], p["pos"][2], 0.0]
            rr = propinfo.PROPS.get(p["prop"], {}).get("roll_r")
            if p.get("roll") and rr and p.get("path"):       # rolled over the WHOLE beat, as the film does, not only over the picked frames
                key = (int(b), p["prop"], p.get("name"))
                if key not in turned:
                    turned[key] = {int(round(v[0] * d["fps"])): v for v in propinfo.roll_path(p["path"], rr * p.get("scale", 1.0), d["fps"], slope=p["roll"] == "slope", start=p.get("roll0", 0.0))}
                v = turned[key][min(max(f_ - 1, min(turned[key])), max(turned[key]))]
                q = list(v[1:3]) + [p.get("yaw", 0.0), v[3], 0.0, list(v[4])]
            if not vis:
                q = q[:3] + [-60.0, 0.0] + q[5:]
            props.setdefault((p["prop"], p.get("name")), (p, {}))[1][k] = q
    if F == list(range(F[0], F[-1] + 1)):
        for e in d.get("effects", []):
            k = e["t"] * d["fps"] + 1 - F[0]
            if 0 <= k < len(F):
                big["effects"].append(dict(e, t=(k0 + k) / d["fps"]))
fps = big["fps"]
for (_, _), (p, ks) in props.items():
    path, rolled = [], []
    for k in range(len(big["frames"])):
        q = ks.get(k, [0, 0, 0, -60.0, 0.0])
        path.append([k / fps] + list(q[:5]))
        rolled.append([k / fps, q[0], q[1], q[3], q[5] if len(q) > 5 else [1.0, 0.0, 0.0, 0.0], q[2]])
    big["props"].append(dict({k: v for k, v in p.items() if k not in ("vis", "path")}, path=path, pos=[0, 0, 0], **({"rolled": rolled} if any(len(q) > 5 for q in ks.values()) else {})))
for name in big["actors"]:                          # a friend who is not in that beat stands far away, unseen
    ref = next(f["actors"][name] for f in big["frames"] if name in f["actors"])
    for fr_ in big["frames"]:
        fr_["actors"].setdefault(name, dict({k: v for k, v in ref.items() if k != "feet"}, loc=[0.0, 0.0, -80.0], vis=False))
if os.environ.get("BAKE_ONLY"):                    # the merged bake for another tool (pierce.py)
    json.dump(dict(big, label=label), open(sys.argv[1], "w"))
    subprocess.run(["rm", "-rf", tmp])
    sys.exit(0)
json.dump(big, open(os.path.join(tmp, "big.json"), "w"))
t0 = time.time()
eng = os.environ.get("ENGINE", "workbench")
cmd = ["flock", os.environ.get("LOCK", os.path.join(os.path.dirname(W), "asset_blender.lock")), "nice", "-n", "19", settings.blender_exe(), "-b", "--python", os.path.join(W, "bounce", "render", "blender_render.py"), "--",
       os.path.join(tmp, "big.json"), os.path.join(tmp, "f"), "--res", RES, "--samples", os.environ.get("SAMPLES", "1"),
       "--blur", "0", "--dof", "-1"]
if eng != "toon":
    cmd += ["--grey", eng]
r = subprocess.run(cmd, capture_output=True, text=True)
if "RENDERED" not in r.stdout:
    print(r.stdout[-3000:], r.stderr[-3000:])
    sys.exit("render failed")
ims = []
for k, l_ in enumerate(label):
    im = Image.open(os.path.join(tmp, "f", "%04d.png" % (k + 1))).convert("RGB")
    ImageDraw.Draw(im).text((4, 4), l_, fill=(200, 0, 0))
    ims.append(im)
cols = int(os.environ.get("COLS", 0))
grid = []
if cols:
    grid = [ims[k:k + cols] for k in range(0, len(ims), cols)]
else:
    for m in rows:
        grid.append(ims[:m])
        ims = ims[m:]
w, h = grid[0][0].size
sheet = Image.new("RGB", (w * max(map(len, grid)), h * len(grid)))
for y, r_ in enumerate(grid):
    for x, im in enumerate(r_):
        sheet.paste(im, (x * w, y * h))
sheet.save(sys.argv[1], quality=88)
print(sys.argv[1], sheet.size, "%d pictures, %.0f s" % (len(label), time.time() - t0))
subprocess.run(["rm", "-rf", tmp])
