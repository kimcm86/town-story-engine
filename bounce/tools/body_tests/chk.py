import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pts
pts.setup(sys.argv[1])
b = json.load(open(sys.argv[2]))
for who in sorted(b["actors"]):
    P = [pts.points(b, who, i) for i in range(len(b["frames"]))]
    lows = [p["low"] for p in P]
    z = [fr["actors"][who]["loc"][2] for fr in b["frames"]]
    print("%-7s lowest body point %.3f..%.3f (first %.3f last %.3f) | root z %.2f..%.2f | head z %.2f..%.2f" % (who, min(lows), max(lows), lows[0], lows[-1], min(z), max(z), min(p["head"][2] for p in P), max(p["head"][2] for p in P)))
