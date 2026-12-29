"""mouths.py <who> -> json of the forced mouths: the lip sync's eight shapes at full size, the closed smile, half / wide open, yawn, laugh"""
import json, os, sys
W = os.environ["RW"]
sys.path[:0] = [os.path.join(W, "bounce", "core"), os.path.join(W, "blender")]
import lipsync as L
who = sys.argv[1]
out = [["smile", who, [1.0, 0.0, 1.0, 0.0, 0.0], None]]
for k in ("M", "F", "S", "EE", "EH", "AH", "OH", "OO"):
    for g, tag in ((1.0, ""),) + (((0.5, "half"),) if k == "AH" else ()):
        c, wd, sm, sd, o = L.SHAPES[k]
        v = [1 - (1 - c) * g, wd * g, sm, sd, o]
        own = [1.0 if n == k else 0.0 for n in L.OWN]
        left = [0.0] * 5 if k in L.OWN else v
        out.append([k + tag, who, v, own + left + [0.0, L.TEETH.get(k, 0.0)]])
out += [["yawn", who, [0.0, 0.9, 0.0, 0.0, 0.35], None], ["yawn_half", who, [0.35, 0.585, 0.175, 0.0, 0.23], None],
        ["joy_open", who, None, None]]
if len(sys.argv) > 2:
    out = [o for o in out if o[0] in sys.argv[2].split(',')]
print(json.dumps(out))
