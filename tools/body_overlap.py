"""How alike are the bare bodies? (test list 1 and 2 of studio/study/2026-12-23-body-types.md, no Blender)

    python3 tools/body_overlap.py [--old] [--clothed] [--vox 0.03] [--shift 10] [names...]      default: the five friends, new bodies

Bodies are black shapes without head, ears, horns, gills, crest and tail (the neck stays, cut at the chin), arms
hanging, feet on the ground. For every pair: shared area / joined area
  real size   nubi with his head = 180 px, every body at that scale           limit 0.80
  equal height  every head-less body scaled to 180 px                          limit 0.85
front and side, each at the best sideways shift of up to --shift px. Also prints each friend's sizes against nubi.
Exit code 1 when a pair is over a limit.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_field as bf  # noqa: E402

LIMIT = dict(real=0.80, equal=0.85)
FIVE = ["nubi", "moko", "lolo", "tali", "mellow"]

if __name__ == "__main__":
    a = sys.argv[1:]
    new = "--old" not in a
    vox = float(a[a.index("--vox") + 1]) if "--vox" in a else 0.03
    shift = int(a[a.index("--shift") + 1]) if "--shift" in a else 10
    skip = {i for k in ("--vox", "--shift") if k in a for i in (a.index(k), a.index(k) + 1)}
    names = [v for i, v in enumerate(a) if i not in skip and not v.startswith("--")] or FIVE
    bodies = [bf.body(n, new) for n in names]
    ov = bf.overlaps(bodies, vox=vox, shift=shift, cloth="--clothed" in a)
    print("%s bodies%s, %d px, shift up to %d px. Limits: real size %.2f, equal height %.2f" %
          ("new" if new else "old", " in their clothes" if "--clothed" in a else "", 180, shift, LIMIT["real"], LIMIT["equal"]))
    print("| pair | front real | side real | front equal | side equal | over |")
    print("|---|---|---|---|---|---|")
    bad = 0
    for (n, m), v in ov.items():
        over = [k for k in v if v[k] > LIMIT[k.split("_")[1]]]
        bad += len(over)
        print("| %s - %s | %.2f | %.2f | %.2f | %.2f | %s |" % (n, m, v["front_real"], v["side_real"], v["front_equal"],
                                                           v["side_equal"], ", ".join(over) or "-"))
    print("pairs over a limit: %d of %d values" % (bad, 4 * len(ov)))
    ms = {b["name"]: bf.measure(b) for b in bodies}
    ref = ms.get("nubi") or bf.measure(bf.body("nubi", new))
    keys = list(ref)
    print("\n| size (studs, x nubi) | " + " | ".join(names) + " |")
    print("|---|" + "---|" * len(names))
    for k in keys:
        print("| %s | " % k + " | ".join("%.2f (%.2f)" % (ms[n][k], ms[n][k] / ref[k] if ref[k] else 0) for n in names) + " |")
    print("| shoulder / hip | " + " | ".join("%.2f" % (ms[n]["shoulder_w"] / ms[n]["hip_w"]) for n in names) + " |")
    sys.exit(1 if bad else 0)
