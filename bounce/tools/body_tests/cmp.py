"""cmp.py dirA dirB [clip...]: largest difference of every number in every baked frame (0 = identical)."""
import json, os, sys
def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b: out[path + "/" + str(k) + " MISSING"] = 9e9
            else: walk(a[k], b[k], path + "/" + str(k), out)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b): out[path + " LEN"] = 9e9
        else:
            for i, (x, y) in enumerate(zip(a, b)): walk(x, y, path if isinstance(x, (int, float)) else path + "[]", out)
    elif isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str):
        if a != b: out[path + " VAL"] = 9e9
    else:
        d = abs(a - b)
        if d > 0: out[path] = max(out.get(path, 0), d)
A, Bd = sys.argv[1], sys.argv[2]
tot = 0
for clip in (sys.argv[3:] or sorted(os.listdir(A))):
    for fn in sorted(os.listdir(os.path.join(A, clip)), key=lambda s: int(s.split(".")[0])):
        a, b = json.load(open(os.path.join(A, clip, fn))), json.load(open(os.path.join(Bd, clip, fn)))
        out = {}
        na = len(a["frames"])
        if na != len(b["frames"]): out["FRAMES"] = 9e9
        for fa, fb in zip(a["frames"], b["frames"]): walk(fa, fb, "", out)
        walk({k: v for k, v in a.items() if k != "frames"}, {k: v for k, v in b.items() if k != "frames"}, "top", out)
        tot += len(out)
        print(clip, fn, na, "frames", "IDENTICAL" if not out else dict(sorted(out.items(), key=lambda kv: -kv[1])[:8]))
print("differing fields:", tot)
