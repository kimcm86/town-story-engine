"""Every frame's swing of the hanging ears (degrees back from rest, degrees out: minus = pressed in toward the cheek), as the
renderer keys them.   KIDS_AVATARS=... python3 studio/reviews/giant_cookie/ears.py [name] [beats]  (no picture is drawn)"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if "--" not in sys.argv:
    sys.path.insert(0, W)
    import settings
    who = next((a for a in sys.argv[1:] if not a.isdigit()), "nubi")
    beats = [a for a in sys.argv[1:] if a.isdigit()] or [str(k) for k in range(19)]
    tmp = tempfile.mkdtemp(prefix="ears_", dir=os.environ.get("TMPDIR"))
    f = os.path.join(tmp, "big.json")
    subprocess.run([sys.executable, os.path.join(HERE, "look.py"), f] + ["%s:1-999" % b for b in beats], env=dict(os.environ, BAKE_ONLY="1"), check=True)
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.abspath(__file__), "--", f, tmp, "--res", "90x160", "--samples", "1", "--blur", "0",
                        "--dof", "-1", "--grey", "workbench"], capture_output=True, text=True, env=dict(os.environ, KIDS_EAR_LOG="1"))
    label = json.load(open(f))["label"]
    rows = [q.split() for q in r.stdout.splitlines() if q.startswith("EAR %s " % who)]
    if not rows:
        print(r.stdout[-2000:] + r.stderr[-2000:])
    print("frame            side   back    in(-)/out(+)   before the 24 degree rule")
    for _e, _n, side, k, back, out, was in rows:
        print("%-16s %-5s %6s %8s %8s" % (label[int(k) - 1], side, back, out, was))
    bad = [q for q in rows if float(q[4]) > 24 and float(q[6]) < -0.05]
    print("over 24 back: %d ear-frames of %d; of these pressed in before the rule: %d, now: %d" % (
        sum(float(q[4]) > 24 for q in rows), len(rows), len(bad), sum(float(q[5]) < -0.05 and float(q[4]) > 24 for q in rows)))
    if rows:
        m = max(rows, key=lambda q: float(q[4]))
        print("largest backward swing: %s deg, %s ear, %s" % (m[4], m[2], label[int(m[3]) - 1]))
    subprocess.run(["rm", "-rf", tmp])
else:
    f = os.path.join(W, "bounce", "render", "blender_render.py")
    g = {"__name__": "__main__", "__file__": f}
    exec(compile(open(f).read().split("\nif GREY:\n    _grey_setup()")[0], f, "exec"), g)
