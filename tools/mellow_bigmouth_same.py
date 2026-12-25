"""mellow_bigmouth_same.py: proof that tools/mellow_bigmouth.py changed nothing but the one new key.
    blender -b --python tools/mellow_bigmouth_same.py -- <accepted character.blend> <new character.blend> [new key=big]
Compares, object by object: point positions, every shape key, every colour layer, vertex-group weights, face lists,
materials, parents and places. Prints the largest difference of each kind (all must be 0) and what the new file has more."""
import bpy, sys
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
new_key = a[2] if len(a) > 2 else "big"


def read(path):
    with bpy.data.libraries.load(path) as (src, dst):
        names = list(src.objects)
        dst.objects = list(src.objects)
    out = {}
    for nm, o in zip(names, dst.objects):
        d = {"type": o.type, "parent": o.parent.name.split(".")[0] if o.parent else None,
             "place": np.array([list(r) for r in o.matrix_basis]).ravel(), "hide": np.array([float(o.hide_render)])}
        if o.type == "MESH":
            me = o.data
            v = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            d["points"] = v
            li = np.zeros(len(me.loops))
            me.loops.foreach_get("vertex_index", li)
            d["faces"] = li
            d["materials"] = np.array([hash(m.name.split(".")[0]) % 9973 if m else 0 for m in me.materials], float)
            for k in (me.shape_keys.key_blocks if me.shape_keys else []):
                v = np.zeros(len(me.vertices) * 3)
                k.data.foreach_get("co", v)
                d["key:" + k.name] = v
            for ca in me.color_attributes:
                v = np.zeros(len(ca.data) * 4)
                ca.data.foreach_get("color", v)
                d["colour:" + ca.name] = v
            if o.vertex_groups:
                w = np.zeros((len(me.vertices), len(o.vertex_groups)))
                for vt in me.vertices:
                    for g in vt.groups:
                        w[vt.index, g.group] = g.weight
                d["weights"] = w.ravel()
        out[nm] = d
    return out


A, B = read(a[0]), read(a[1])
worst, extra = {}, []
for nm in sorted(set(A) | set(B)):
    if nm not in A or nm not in B:
        extra.append("object only in one file: " + nm)
        continue
    for k in sorted(set(A[nm]) | set(B[nm])):
        if k not in A[nm] or k not in B[nm]:
            extra.append("%s: %s only in the %s file" % (nm, k, "new" if k in B[nm] else "accepted"))
            continue
        x, y = A[nm][k], B[nm][k]
        if isinstance(x, np.ndarray):
            df = 9.0 if x.shape != y.shape else (float(np.abs(x - y).max()) if x.size else 0.0)
        else:
            df = 0.0 if x == y else 9.0
        kind = k.split(":")[0]
        worst[kind] = max(worst.get(kind, 0.0), df)
        if df > 0:
            print("[same] DIFFERENT %s %s %.6f" % (nm, k, df))
print("[same] objects %d / %d" % (len(A), len(B)))
for k, v in sorted(worst.items()):
    print("[same] largest difference, %-10s %.9f" % (k, v))
for e in extra:
    print("[same] more:", e)
ok = all(v == 0 for v in worst.values()) and extra in (
    ["body: key:%s only in the new file" % new_key],
    ["%s: key:%s only in the new file" % (o, new_key) for o in ("body", "mouthline")])
print("[same] RESULT:", "identical but for the new key" if ok else "NOT identical")
