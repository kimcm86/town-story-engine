"""Stick preview without Blender: the baked camera projects friends (blobs with a nose) and props (boxes).

    python3 studio/reviews/one_sled/stick.py <out.jpg> [clip] [--beats 0,1] [--n 4]

n pictures per shot (first .. last frame). For framing only: who is in the picture, how big, cut by an edge,
which way the faces point (a filled nose dot = the face is toward the lens). Not for poses.
"""
import importlib.util
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
B = os.path.join(ROOT, "bounce")
sys.path[:0] = [os.path.join(B, d) for d in ("core", "moves", "camera", "tools")]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = args[0]
CLIP = args[1] if len(args) > 1 else "one_sled"
ONLY = {int(x) for x in sys.argv[sys.argv.index("--beats") + 1].split(",")} if "--beats" in sys.argv else None
NP = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3
clip = os.path.join(B, "clips", CLIP)
spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
W, H = 225, 400
COL = dict(tavi=(240, 140, 60), pipo=(250, 215, 70), miso=(150, 170, 215))
PROPS = {"sled": (1.4, 5.1, 1.0), "sled_pull": (1.4, 5.1, 1.0), "snowman": (1.45, 1.45, 4.5)}


def basis(c):
    f = [c["target"][i] - c["pos"][i] for i in range(3)]
    l = math.sqrt(sum(x * x for x in f)) or 1
    f = [x / l for x in f]
    r = [f[1], -f[0], 0.0]
    l = math.hypot(r[0], r[1]) or 1
    r = [x / l for x in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    return f, r, u


def proj(c, p):
    f, r, u = basis(c)
    d = [p[i] - c["pos"][i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3))
    if z < 0.3:
        return None
    k = 1 / math.tan(math.radians(c["fov"]) / 2)
    x = sum(d[i] * r[i] for i in range(3)) / z * k - 2 * c.get("sx", 0)
    y = sum(d[i] * u[i] for i in range(3)) / z * k - 2 * c.get("sy", 0)
    return (W / 2 + x * H / 2, H / 2 - y * H / 2, z, k / z * H / 2)


def prop_at(p, t):
    ks = p.get("path")
    if not ks:
        return p["pos"][0], p["pos"][1], (list(p["pos"]) + [0])[2], p.get("yaw", 0), 0.0
    k0 = ks[0]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            q = max(0.0, (t - a[0]) / max(1e-9, b[0] - a[0]))
            v = [a[i] + (b[i] - a[i]) * q for i in range(1, 6)]
            return v[0], v[1], v[3], v[2], v[4]
        k0 = b
    return k0[1], k0[2], k0[4], k0[3], k0[5]


def draw(d, fr, c, props, sizes, label):
    im = Image.new("RGB", (W, H), (226, 236, 246))
    g = ImageDraw.Draw(im)
    f, r, u = basis(c)
    hz = H / 2 + math.tan(math.asin(max(-1, min(1, f[2])))) / math.tan(math.radians(c["fov"]) / 2) * H / 2 + 2 * c.get("sy", 0) * H / 2
    g.rectangle([0, 0, W, max(0, min(H, hz))], fill=(190, 215, 245))
    items = []
    for p in props:
        hx, hy, hh = PROPS.get(p.get("prop"), (1, 1, 1))
        x, y, z, yaw, pitch = prop_at(p, fr["t"])
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        sp = math.sin(math.radians(pitch))
        pts = []
        for lx, ly in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
            for lz in (0.0, hh):
                pts.append(proj(c, (x + lx * cy - ly * sy, y + lx * sy + ly * cy, z + lz + ly * sp)))
        if all(pts):
            items.append((min(q[2] for q in pts), "prop", pts, p.get("prop")))
    for n, a in fr["actors"].items():
        if not a.get("vis", True) or n.startswith("_"):
            continue
        s = sizes.get(n, 1.0)
        l = a["loc"]
        ft, hd = proj(c, l), proj(c, (l[0], l[1], l[2] + 3.75 * s))
        if ft and hd:
            items.append((hd[2], "actor", (ft, hd, s, a), n))
    for z, kind, v, n in sorted(items, key=lambda q: -q[0]):
        if kind == "prop":
            lo, hi = v[0::2], v[1::2]
            col = (170, 120, 70) if n != "snowman" else (255, 255, 255)
            for k in range(4):
                g.line([lo[k][:2], lo[(k + 1) % 4][:2]], fill=col, width=3)
                g.line([hi[k][:2], hi[(k + 1) % 4][:2]], fill=col, width=2)
                g.line([lo[k][:2], hi[k][:2]], fill=col, width=1)
            g.line([lo[2][:2], lo[3][:2]], fill=(200, 40, 40), width=4)       # the nose end
        else:
            ft, hd, s, a = v
            px = hd[3]
            rh, rb = 1.55 * s * px, 1.05 * s * px
            col = COL.get(n, (200, 200, 200))
            g.ellipse([ft[0] - rb, ft[1] - 2.6 * s * px, ft[0] + rb, ft[1]], fill=tuple(int(x * 0.8) for x in col), outline=(60, 60, 60))
            g.ellipse([hd[0] - rh, hd[1] - rh, hd[0] + rh, hd[1] + rh], fill=col, outline=(60, 60, 60))
            yaw = a["yaw"] + a["joints"]["Head"][2]
            fx, fy = -math.sin(yaw), math.cos(yaw)
            toward = -(fx * f[0] + fy * f[1])            # 1 = straight at the lens
            side = fx * r[0] + fy * r[1]
            nx = hd[0] + side * rh * 0.9
            if toward > 0:
                g.ellipse([nx - 4, hd[1] - 2, nx + 4, hd[1] + 6], fill=(40, 40, 40))
                for e in (-1, 1):
                    ex = hd[0] + (side * 0.6 + e * 0.35 * toward) * rh
                    g.ellipse([ex - 3, hd[1] - 9, ex + 3, hd[1] - 3], fill=(40, 40, 40))
            else:
                g.ellipse([nx - 4, hd[1] - 2, nx + 4, hd[1] + 6], outline=(40, 40, 40))
            g.text((hd[0] - 8, hd[1] - rh - 11), n[:2], fill=(40, 40, 40))
    g.line([0, 0.77 * H, W, 0.77 * H], fill=(255, 120, 120))
    g.text((3, 3), label, fill=(0, 0, 0))
    return im


cells = []
for i, seg in enumerate(st.SEGMENTS):
    if ONLY is not None and i not in ONLY:
        continue
    S = st.build(i)
    d = S.bake(24)
    fr = d["frames"]
    cuts = [k for k in range(len(fr)) if k == 0 or fr[k].get("cut")]
    cams = [f.get("cam") for f in fr]
    # shot starts: where the camera target or pos jumps
    starts = [0]
    for k in range(1, len(fr)):
        a, b = cams[k - 1], cams[k]
        if a and b and (math.dist(a["pos"], b["pos"]) > 2.5 and abs(math.dist(a["pos"], a["target"]) - math.dist(b["pos"], b["target"])) + math.dist(a["target"], b["target"]) > 2.0):
            starts.append(k)
    starts.append(len(fr))
    for a, b in zip(starts, starts[1:]):
        for q in range(NP):
            k = a + (b - 1 - a) * q // max(1, NP - 1)
            cells.append(draw(d, fr[k], cams[k], d["props"], d.get("sizes") or {}, "b%d f%d %.2fs" % (i, k, seg[1] + fr[k]["t"])))
cols = NP * 3
rows = (len(cells) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * H), (255, 255, 255))
for k, im in enumerate(cells):
    sheet.paste(im, ((k % cols) * W, (k // cols) * H))
sheet.save(OUT, quality=88)
print(OUT, sheet.size, len(cells))
