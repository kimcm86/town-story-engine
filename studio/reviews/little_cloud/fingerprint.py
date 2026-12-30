"""fingerprint.py bake <folder> [shots]      writes the motion of every shot (<folder>/01.json ...), no Blender
fingerprint.py compare <before> <after>       says shot by shot whether the motion is the same to the last digit, and names what differs
Left out of the comparison, because they are pictures and not approved motion: the set's name, the cloud's surprise ("oh"), the soft head feather ("soft_tuft", "gust", "tuft_press")."""
import hashlib, json, os, sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKIP = {"set", "oh", "soft_tuft", "gust", "tuft_press"}


def bake(out, shots):
    sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes", "render")] + [W]
    import plan_story
    P = plan_story.Plan(os.path.join(W, "bounce", "clips", "little_cloud"))
    os.makedirs(out, exist_ok=True)
    for n in shots:
        json.dump(plan_story.build_beat(P, n - 1).bake(24), open(os.path.join(out, "%02d.json" % n), "w"))
        print(n, flush=True)


def strip(d):
    return {k: strip(v) for k, v in d.items() if k not in SKIP} if isinstance(d, dict) else [strip(v) for v in d] if isinstance(d, list) else d


def diff(a, b, path, out):
    if type(a) is not type(b) or isinstance(a, list) and len(a) != len(b):
        out.append(path)
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            diff(a.get(k), b.get(k), path + (k,), out)
    elif isinstance(a, list):
        for i, (p, q) in enumerate(zip(a, b)):
            diff(p, q, path + (i,), out)
    elif a != b:
        out.append(path)


def compare(x, y):
    bad = 0
    for n in range(1, 25):
        a, b = (strip(json.load(open(os.path.join(f, "%02d.json" % n)))) for f in (x, y))
        h = [hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12] for d in (a, b)]
        o = []
        diff(a, b, (), o)
        bad += bool(o)
        fr = sorted({p[1] for p in o if len(p) > 1 and p[0] == "frames"})
        print("shot %2d  %s  %s  %s" % (n, *h, "same" if not o else "DIFFERS: %d values, %s, frames %s" % (len(o), sorted({"/".join(str(q) for q in p[2:5]) for p in o})[:5], fr[:12])))
    print("%d of 24 shots differ" % bad)


if sys.argv[1] == "bake":
    bake(sys.argv[2], [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(1, 25))
else:
    compare(*sys.argv[2:4])
