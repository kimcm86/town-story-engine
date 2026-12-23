"""nums.py <repo> <bakedir/clip> : gait numbers per segment and friend"""
import json, os, sys
repo, d = sys.argv[1], sys.argv[2]
sys.path[:0] = [os.path.join(repo, "bounce", "tools"), os.path.join(repo, "bounce", "core")]
import gait_stats
for fn in sorted(os.listdir(d), key=lambda s: int(s.split(".")[0])):
    if sys.argv[3:] and fn.split(".")[0] not in sys.argv[3:]: continue
    b = json.load(open(os.path.join(d, fn)))
    print("--", fn, len(b["frames"]), "frames", b.get("sizes"))
    for who in b["actors"]:
        s = gait_stats.stats(b, who)
        if s: print(gait_stats.line(who, s))
        if s and os.environ.get("CONTACTS") == who: print("   ", s["contacts"])
