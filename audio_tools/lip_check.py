"""Measures how well the mouths follow the words, from the finished picture, and draws the sheet with the sound under it.

    python3 audio_tools/lip_check.py <clip dir> <sheet.jpg>        run while segs/<i>/bake.json and frames/ are still there

1. baked mouth opening against the loudness of the voice: the shift (frames) with the best match
2. every closed-lip sound (m b p): how many frames before or after its real time the lips are shut
3. shapes a second, shortest shape, and whether a listener's mouth ever moves"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "bounce", d) for d in ("core", "moves", "camera", "tools")]
import plan_story  # noqa: E402

FPS = 24
clip, out = sys.argv[1], sys.argv[2]
_L = plan_story.load(clip)
SEG, build = next(x for x in _L if isinstance(x, list) and x and len(x[0]) == 5), _L[3]
lines = json.load(open(os.path.join(clip, "lips.json")))
who = sorted({ln["who"] for ln in lines})
openv, name = {w: [] for w in who}, {w: [] for w in who}
for i in range(len(SEG)):
    S = build(i)
    d = S.bake(FPS)
    n = len(d["frames"])
    for w in who:
        fr = [f["actors"].get(w) for f in d["frames"]]
        openv[w] += [0.0 if a is None or not a.get("act") else max(0.0, 1.0 - a["act"][5]) for a in fr]
        name[w] += [k for k, _ in S.lips[w]][:n] if w in S.lips else ["rest"] * n
N = len(openv[who[0]])
a, sr = sf.read(os.path.join(clip, "audio", "vo.wav"))
a = a if a.ndim == 1 else a.mean(1)
hop = sr / FPS
env = np.array([np.sqrt(np.mean(a[int(k * hop):int((k + 1) * hop)] ** 2) + 1e-12) if int(k * hop) < len(a) else 0 for k in range(N)])
env = env / env.max()
talk = np.max([openv[w] for w in who], axis=0)


def best(mouth, sound, lo=-8, hi=8):
    r = {}
    for s in range(lo, hi + 1):                          # s > 0: the mouth is s frames after the sound
        x, y = mouth[max(0, s):N + min(0, s)], sound[max(0, -s):N - max(0, s)]
        r[s] = float(np.corrcoef(x, y)[0, 1])
    k = max(r, key=r.get)
    return k, r


k, r = best(talk, env)
print("mouth opening against loudness: best shift %+d frames (match %.2f; at 0: %.2f)" % (k, r[k], r[0]))
off = []
for ln in lines:
    v = np.array(openv[ln["who"]])
    for p, t0, t1 in ln["sounds"]:
        if p in "mbp":
            mid = (t0 + t1) / 2 * FPS - 0.5
            near = [f for f in range(max(0, int(mid) - 4), min(N, int(mid) + 6)) if v[f] < 0.05]
            c = min(near, key=lambda f: abs(f - mid)) if near else None
            off.append(None if c is None else round(c - mid, 1))
            print("  lips shut for '%s' at %.2f s: %s" % (p, t0, "NEVER" if c is None else "%+.1f frames" % off[-1]))
for ln in lines:
    v = np.array(openv[ln["who"]])
    on = next(f for f in range(max(0, int(ln["t0"] * FPS) - 4), N) if v[f] > 0.15)
    print("  %-5s starts at %.2f s: mouth opens %+.1f frames from it" % (ln["who"], ln["t0"], on - ln["t0"] * FPS))
for ln in lines:
    seq = name[ln["who"]][max(0, int(ln["t0"] * FPS) - 2):int(ln["t1"] * FPS)]
    runs = []
    for s in seq:
        if runs and runs[-1][0] == s:
            runs[-1][1] += 1
        else:
            runs.append([s, 1])
    print("  %-5s %-22s %.1f shapes a second, shortest %d frames: %s" % (ln["who"], ln["text"], sum(x[0] != "rest" for x in runs) / (ln["t1"] - ln["t0"]), min(
        q for x, q in runs[1:-1] if x != "rest"), " ".join("%s%d" % tuple(q) for q in runs)))
for w in who:
    quiet = [f for f in range(N) if not any(ln["who"] == w and ln["t0"] * FPS - 4 <= f <= ln["t1"] * FPS + 5 for ln in lines)]
    print("  %-5s listening %d frames: mouth open in %d" % (w, len(quiet), sum(openv[w][f] > 0.15 for f in quiet)))

# the same from the drawn picture: how much dark red mouth is really seen in each close-up
for i, sg in enumerate(SEG):
    f0, f1 = int(round(sg[1] * FPS)), int(round(sg[2] * FPS))
    sp = [ln["who"] for ln in lines if sg[1] <= ln["t0"] + 0.13 < sg[2]]
    fs = [os.path.join(clip, "segs", str(i), "frames", "%04d.png" % (k + 1)) for k in range(f1 - f0)]
    if len(sp) != 1 or not all(map(os.path.exists, fs)):
        continue
    px = []
    for p in fs:
        c = np.asarray(Image.open(p).convert("RGB")).astype(int)
        px.append(((c[..., 0] > 45) & (c[..., 0] < 130) & (c[..., 1] < 35) & (c[..., 2] < 60)).sum())
    px = np.array(px, float)
    res = {}
    for s in range(-5, 6):
        x, y = px[max(0, s):len(px) + min(0, s)], env[f0:f1][max(0, -s):len(px) - max(0, s)]
        res[s] = float(np.corrcoef(x, y)[0, 1])
    k = max(res, key=res.get)
    print("  drawn mouth, shot %d (%s): best shift %+d frames (match %.2f; at 0: %.2f)  %s" % (i, sp[0], k, res[k], res[0], px.astype(int).tolist()))

# the sheet: one picture per shape as it is in the film, the sound and the shape names under it
fdir = os.path.join(clip, "frames")
if not os.path.isdir(fdir):
    sys.exit()
col = dict(rest="#9aa0a6", M="#c2185b", F="#8e24aa", S="#5c6bc0", EE="#00897b", EH="#43a047", AH="#ef6c00", OH="#f9a825", OO="#1e88e5")
CROP = {k: v for k, v in (json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}).items()}   # {"sori": [x0, y0, side], ...} in frame pixels
W, cell = 1800, 200
im = Image.new("RGB", (W, 60 + 2 * (cell + 30) + 330), "white")
dr = ImageDraw.Draw(im)
order = ["rest", "M", "F", "S", "EE", "EH", "AH", "OH", "OO"]
cuts = [int(round(s[1] * FPS)) for s in SEG]
for rr, w in enumerate(("sori", "pado")):
    close = [i for i in range(len(SEG)) if any(ln["who"] == w and SEG[i][1] <= ln["t0"] + 0.13 < SEG[i][2] for ln in lines)][0]
    f0, f1 = cuts[close], int(round(SEG[close][2] * FPS))
    for c, s in enumerate(order):
        fs = [f for f in range(f0 + 1, f1) if name[w][f] == s and name[w][f - 1] == s]
        y = 40 + rr * (cell + 30)
        dr.text((c * cell + 6, y - 14), "%s  %s" % (w, s) + ("" if fs else "  (not in this shot)"), fill=col[s])
        if fs:
            f = fs[len(fs) // 2]
            x0, y0, q = CROP.get(w, [60, 380, 340])
            im.paste(Image.open(os.path.join(clip, "segs", str(close), "frames", "%04d.png" % (f - f0 + 1))).convert("RGB").crop((x0, y0, x0 + q, y0 + q)).resize((cell - 6, cell - 6)), (c * cell + 3, y))
y0 = 60 + 2 * (cell + 30)
X = lambda t: 10 + t * (W - 20) / (N / FPS)
mid = y0 + 60
for x in range(10, W - 10):
    s = a[int((x - 10) / (W - 20) * N / FPS * sr):int((x - 9) / (W - 20) * N / FPS * sr)]
    if len(s):
        dr.line((x, mid - 55 * abs(s).max() / abs(a).max(), x, mid + 55 * abs(s).max() / abs(a).max()), fill="#607d8b")
for rr, w in enumerate(("sori", "pado")):
    y = y0 + 150 + rr * 85
    dr.text((10, y - 16), w + ": shape, and how far the mouth is open", fill="black")
    for f in range(N):
        if name[w][f] != "rest":
            dr.rectangle((X(f / FPS), y, X((f + 1) / FPS) - 1, y + 14), fill=col[name[w][f]])
            if name[w][f - 1] != name[w][f]:
                dr.text((X(f / FPS) + 1, y + 1), name[w][f], fill="white")
    pts = [(X((f + .5) / FPS), y + 55 - 36 * openv[w][f]) for f in range(N)]
    dr.line(pts, fill="black", width=2)
for ln in lines:
    for q, t0, t1 in ln["words"]:
        dr.text((X(t0), y0 + 118), q, fill="black")
        dr.line((X(t0), y0, X(t0), y0 + 300), fill="#d0d0d0")
im.save(out, quality=88)
print("sheet ->", out)
