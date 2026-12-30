import bpy, sys, numpy as np, pickle
out = sys.argv[sys.argv.index("--") + 1]
D = {}
for ob in bpy.data.objects:
    d = dict(type=ob.type, parent=ob.parent.name if ob.parent else None, ptype=ob.parent_type, pbone=ob.parent_bone, mw=np.array(ob.matrix_world), loc=tuple(ob.location), scale=tuple(ob.scale), hide=ob.hide_render,
             mods=[(m.type, m.name) for m in ob.modifiers] if ob.type == "MESH" else [], props={k: (ob[k] if isinstance(ob[k], (int, float, str)) else str(ob[k])) for k in ob.keys()})
    if ob.type == "MESH":
        me = ob.data
        def get(c, k, m, t=float):
            q = np.empty(len(c) * m, dtype=t); c.foreach_get(k, q); return q.reshape(-1, m) if m > 1 else q
        d["co"] = get(me.vertices, "co", 3); d["edges"] = get(me.edges, "vertices", 2, np.int32)
        d["polys"] = [tuple(p.vertices) for p in me.polygons]; d["pmat"] = get(me.polygons, "material_index", 1, np.int32); d["smooth"] = get(me.polygons, "use_smooth", 1, bool)
        d["mats"] = [m.name if m else None for m in me.materials]
        d["cols"] = {a.name: (a.domain, a.data_type, get(a.data, "color", 4)) for a in me.color_attributes}
        d["keys"] = {k.name: get(k.data, "co", 3) for k in me.shape_keys.key_blocks} if me.shape_keys else {}
        ln = get(me.corner_normals, "vector", 3); li = get(me.loops, "vertex_index", 1, np.int32)
        N = np.zeros((len(me.vertices), 3)); np.add.at(N, li, ln); d["vn"] = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        d["attrs"] = {a.name: (a.domain, a.data_type) for a in me.attributes}
        for an in ("rest", "lip0", "nrm0"):
            if an in me.attributes: d["attr_" + an] = get(me.attributes[an].data, "vector", 3)
        d["vg"] = [g.name for g in ob.vertex_groups]
    D[ob.name] = d
D["_mats"] = {}
for m in bpy.data.materials:
    if m.use_nodes and m.node_tree:
        D["_mats"][m.name] = [(n.bl_idname, n.name, {i.name: (tuple(i.default_value) if hasattr(i.default_value, "__len__") else i.default_value) for i in n.inputs if hasattr(i, "default_value") and not i.is_linked}) for n in m.node_tree.nodes]
pickle.dump(D, open(out, "wb"))
print("DUMPED", out, len(D))
