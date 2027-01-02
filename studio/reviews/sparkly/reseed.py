"""After a small change of the plan: keep every drawn picture whose bake did not change. python3 reseed.py <preview args> ; then preview.py draws only the rest.
Pictures are compared one by one: the same entry in "frames" and the same rest of the bake (but the focus key) -> the old picture stays."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(W, "bounce", "tools")); sys.path.insert(0, os.path.join(W, "bounce", "render"))
import plan_story                                            # noqa: E402
RES, SAMPLES, FORCE = sys.argv[1], sys.argv[2], {int(v) for v in sys.argv[3].split(",")} if len(sys.argv) > 3 and sys.argv[3] else set()
CLIP = os.path.join(W, "bounce", "clips", "sparkly_footprints")
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))


def near(a, b, tol=0.0011):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(near(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(near(x, y, tol) for x, y in zip(a, b))
    if type(a) in (int, float) and type(b) in (int, float):
        return abs(a - b) <= tol
    return a == b


P = plan_story.Plan(CLIP)
for n in range(1, 26):
    d = os.path.join(CLIP, "segs", str(n - 1)); bf = os.path.join(d, "bake.json")
    if not os.path.exists(bf):
        continue
    new = plan_story.build_beat(P, n - 1).bake(24); text = json.dumps(new); new = json.loads(text); old = json.load(open(bf))
    rest = [k for k in set(old) | set(new) if k != "frames" and not near(old.get(k), new.get(k))]
    bad = [k for k in range(len(new["frames"])) if rest or k >= len(old["frames"]) or not near(old["frames"][k], new["frames"][k])]
    if n in FORCE:
        bad = list(range(len(new["frames"])))
    if not bad:
        continue
    print("beat", n, "redraw", len(bad), "of", len(new["frames"]), "changed keys", rest, flush=True)
    if os.environ.get("DRY"):
        continue
    for k in bad:
        q = os.path.join(d, "frames", "%04d.png" % (k + 1))
        if os.path.exists(q):
            os.remove(q)
    open(bf, "w").write(text); open(os.path.join(d, "key"), "w").write(hashlib.sha256((text + RES + SAMPLES).encode()).hexdigest())
