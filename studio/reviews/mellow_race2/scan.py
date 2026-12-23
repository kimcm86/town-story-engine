"""Scan the baked plan for faults the eye missed twice (vice-president review 5, 2026-12-23).

    python3 studio/reviews/mellow_race2/scan.py [clip] [--beats 0,1]     (no Blender; about 10 s)

Per shot it lists:
  BODY   two friends whose bodies overlap (root distance under the sum of the body radii by more than 0.6 studs
         while their heights overlap). Pairs the plan declares as contact are listed too, marked "(contact)".
  POLE   a friend standing or passing within reach of a slim pole of the set or a post of a finish prop
         (under 1.2 studs = through the body, under 2.2 = an arm can touch it).
  JUMP   root height changing more than 0.9 studs, or the root moving more than 1.0 stud on the ground, between
         neighbouring frames inside a shot, also across the join of two beats (shot continues, or the friend stands
         on the same place after the cut).
  MOVE   the same height changes when the friend has a jump / hop / leap / sink / pop / splash / climb in that beat
         (listed apart, not counted).
  HELD   the arm that holds an item turning more than 25 degrees between neighbouring frames (the item jumps).
  CROP   friends cut by the frame edge at the first / middle / last frame of the shot (body width included).
Exit code 0 always: it is a list for the storyboard artist, the hard gate stays `make_video.py check`.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
B = os.path.join(ROOT, "bounce")
sys.path[:0] = [os.path.join(B, d) for d in ("core", "moves", "camera", "tools")]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
CLIP = args[0] if args else "mellow_race2"
ONLY = None
if "--beats" in sys.argv:
    ONLY = {int(x) for x in sys.argv[sys.argv.index("--beats") + 1].split(",")}
clip = os.path.join(B, "clips", CLIP)
spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
FPS = 24
BODY_R, BODY_H = 1.0, 5.6          # body radius and height in studs at size 1.0
# slim poles of the set kids_track (bounce/render/setlib/kids_track.py: MARKERS, START_FLAGS; arch feet)
SET_POLES = {"kids_track": [("marker pole", x, y) for x, y in
                            ((-12.9, 24.0), (-12.9, 40.0), (-12.9, 52.0), (12.9, 20.0), (12.9, 32.0), (12.9, 48.0))] +
             [("start flag", x, y) for x, y in ((-13.0, 0.0), (-13.8, -5.0), (20.8, -2.0), (18.6, -7.6))] +
             [("arch foot", -13.2, 68.0), ("arch foot", 13.2, 68.0)]}
PROP_POSTS = {"finish_ribbon_long": ((-12.0, 0.0), (12.0, 0.0))}      # posts of plan props, relative to the prop


def proj(c, p):
    f = [c["target"][i] - c["pos"][i] for i in range(3)]
    l = math.sqrt(sum(x * x for x in f)) or 1
    f = [x / l for x in f]
    r = [f[1], -f[0], 0.0]
    l = math.hypot(r[0], r[1]) or 1
    r = [x / l for x in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [p[i] - c["pos"][i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3))
    if z < 0.3:
        return None
    k = 1 / math.tan(math.radians(c["fov"]) / 2)
    return (sum(d[i] * r[i] for i in range(3)) / z * k - 2 * c.get("sx", 0),
            sum(d[i] * u[i] for i in range(3)) / z * k - 2 * c.get("sy", 0))


def seen(cam, st_, size):
    """-> (in picture, cut by the edge, height as a share of the frame)."""
    l = st_["loc"]
    a, b = proj(cam, l), proj(cam, [l[0], l[1], l[2] + BODY_H * size])
    if not a or not b:
        return False, False, 0.0
    h = abs(b[1] - a[1]) / 2
    if abs(b[0]) > 9 / 16 + 0.25 or min(a[1], b[1]) > 1.1 or max(a[1], b[1]) < -1.1:
        return False, False, h
    cut = abs(b[0]) + 0.56 * h > 9 / 16 or b[1] > 1.0 or a[1] < -1.0
    return True, cut, h


def adiff(a, b):
    return max(abs((x - y + math.pi) % (2 * math.pi) - math.pi) for x, y in zip(a, b))


def spans(fr):
    """frames [(frame no, value)] -> 'a-b (worst v)' groups."""
    out, run = [], []
    for n, v in fr:
        if run and n - run[-1][0] > 2:
            out.append(run)
            run = []
        run.append((n, v))
    if run:
        out.append(run)
    return out


segs = []
for si in range(len(st.SEGMENTS)):
    S = st.build(si)
    d = S.bake(FPS)
    segs.append((S, d))
T0 = [s[1] for s in st.SEGMENTS]
AIR = ("jump", "hop", "leap", "sink", "pop", "splash", "drop", "fall", "climb")
found = {"BODY": [], "POLE": [], "JUMP": [], "MOVE": [], "HELD": [], "CROP": []}
prev = None            # (shot name, frame dict, bake) of the last frame of the beat before
for si, (S, d) in enumerate(segs):
    b = plan["beats"][si]
    shots = b["shots"]
    sizes = d.get("sizes") or {}
    contacts = [set(p) for (p, _a, _z) in getattr(S, "contacts", [])]
    poles = list(SET_POLES.get(d["set"], []))
    for p in d["props"]:
        for ox, oy in PROP_POSTS.get(p.get("prop"), ()):
            poles.append((p.get("name", p["prop"]) + " post", p["pos"][0] + ox, p["pos"][1] + oy))
    held = d.get("held") or {}
    cutn = sorted({f.get("cut", 0) for f in d["frames"]})
    name_of = {c: shots[min(k, len(shots) - 1)]["name"] for k, c in enumerate(cutn)}
    body, pole, per_shot = {}, {}, {}
    for i, f in enumerate(d["frames"]):
        g = int(round(T0[si] * FPS)) + i + 1                 # frame number in the film, from 1
        sn = name_of[f.get("cut", 0)]
        per_shot.setdefault(sn, []).append((i, g))
        A = {n: s for n, s in f["actors"].items() if s.get("vis", True)}
        inpic = {n: seen(f["cam"], s, sizes.get(n, 1.0))[0] for n, s in A.items()}
        names = sorted(A)
        if ONLY is None or si in ONLY:
            for j, x in enumerate(names):
                for y in names[j + 1:]:
                    if not (inpic[x] or inpic[y]):
                        continue
                    lx, ly = A[x]["loc"], A[y]["loc"]
                    pen = BODY_R * (sizes.get(x, 1) + sizes.get(y, 1)) - math.hypot(lx[0] - ly[0], lx[1] - ly[1])
                    zov = min(lx[2] + BODY_H * sizes.get(x, 1), ly[2] + BODY_H * sizes.get(y, 1)) - max(lx[2], ly[2])
                    if pen > 0.6 and zov > 1.0:
                        body.setdefault((sn, x, y), []).append((g, round(pen, 2)))
            for x in names:
                if not inpic[x]:
                    continue
                for pn, px, py in poles:
                    dist = math.hypot(A[x]["loc"][0] - px, A[x]["loc"][1] - py)
                    if dist < 2.2 * sizes.get(x, 1) and A[x]["loc"][2] < 3.0:
                        pole.setdefault((sn, x, "%s (%.1f, %.1f)" % (pn, px, py)), []).append((g, round(dist, 2)))
            # neighbouring frames
            if i == 0 and prev:
                p_sn, pf, _pd = prev
                same_shot = bool(shots[0].get("cont"))
                pairs = [(n, pf["actors"][n], A[n]) for n in names if n in pf["actors"] and pf["actors"][n].get("vis", True)]
            elif i > 0:
                pf = d["frames"][i - 1]
                same_shot = pf.get("cut", 0) == f.get("cut", 0)
                pairs = [(n, pf["actors"][n], A[n]) for n in names if n in pf["actors"] and pf["actors"][n].get("vis", True)]
            else:
                pairs, same_shot = [], False
            for n, p0, p1 in pairs:
                dz = p1["loc"][2] - p0["loc"][2]
                dxy = math.hypot(p1["loc"][0] - p0["loc"][0], p1["loc"][1] - p0["loc"][1])
                if not same_shot and dxy > 1.0:
                    continue                          # a cut to another place: not a jump
                where = sn if same_shot else "%s (first frame, same place as before the cut)" % sn
                if abs(dz) > 0.9:
                    moves = sorted({x_["do"] for x_ in b["do"] if x_.get("who") == n and x_.get("do") in AIR})
                    key = "MOVE" if (moves and same_shot) else "JUMP"      # a jump the plan asks for is listed apart
                    found[key].append("%s frame %d (%.2f s): %s root height %+.1f studs in one frame (%.2f -> %.2f)%s"
                                      % (where, g, (g - 1) / FPS, n, dz, p0["loc"][2], p1["loc"][2],
                                         "  [plan move: %s]" % ", ".join(moves) if key == "MOVE" else ""))
                if same_shot and dxy > 1.0:
                    found["JUMP"].append("%s frame %d (%.2f s): %s moves %.1f studs on the ground in one frame"
                                         % (where, g, (g - 1) / FPS, n, dxy))
                if same_shot and n in held and isinstance(p0.get("joints"), dict):
                    t = i / FPS
                    for item, a, z in held[n]:
                        if a - 0.05 <= t <= z + 0.05 or i == 0:
                            turn = max(math.degrees(adiff(p0["joints"][k], p1["joints"][k])) for k in ("Left Arm", "Right Arm"))
                            if turn > 25:
                                found["HELD"].append("%s frame %d (%.2f s): %s holds %s and an arm turns %.0f deg in one frame"
                                                     % (sn, g, (g - 1) / FPS, n, item, turn))
        if i == len(d["frames"]) - 1:
            prev = (sn, f, d)
    if ONLY is not None and si not in ONLY:
        continue
    for (sn, x, y), fr in sorted(body.items()):
        for run in spans(fr):
            found["BODY"].append("%s frames %d-%d (%.2f-%.2f s): %s + %s overlap up to %.1f studs%s" % (
                sn, run[0][0], run[-1][0], (run[0][0] - 1) / FPS, (run[-1][0] - 1) / FPS, x, y, max(v for _n, v in run),
                " (contact)" if {x, y} in contacts else ""))
    for (sn, x, pn), fr in sorted(pole.items()):
        for run in spans(fr):
            near = min(v for _n, v in run)
            found["POLE"].append("%s frames %d-%d (%.2f-%.2f s): %s is %.1f studs from the %s: %s" % (
                sn, run[0][0], run[-1][0], (run[0][0] - 1) / FPS, (run[-1][0] - 1) / FPS, x, near, pn,
                "THROUGH the body" if near < 1.2 else "an arm can touch it"))
    for sn, idx in per_shot.items():
        row = []
        for i, g in (idx[0], idx[len(idx) // 2], idx[-1]):
            f = d["frames"][i]
            row.append(sorted(n for n, s in f["actors"].items() if s.get("vis", True) and
                              all(seen(f["cam"], s, sizes.get(n, 1.0))[:2])))
        if any(row):
            found["CROP"].append("%s (beat %d) first / middle / last: %s" % (
                sn, si, " / ".join(", ".join(r) or "-" for r in row)))
total = 0
for k in ("BODY", "POLE", "JUMP", "HELD", "CROP", "MOVE"):
    print("%s: %d%s" % (k, len(found[k]), "  (fast height changes inside a jump / sink the plan asks for: look, not a fault by itself)" if k == "MOVE" else ""))
    for m in found[k]:
        print("   " + m)
    total += len(found[k]) if k != "MOVE" else 0
print("scan: %d finding(s)" % total)
