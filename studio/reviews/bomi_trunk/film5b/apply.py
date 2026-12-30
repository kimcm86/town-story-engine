"""blender -b --python apply.py -- in.blend out.blend patch.pkl : writes arrays made outside Blender into a model.
patch = {object: {"keys": {name: (n,3)}, "co": (n,3), "col": {attr: (n,4)}, "normals": (n,3), "newkeys": [names]}}"""
import bpy, sys, pickle, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
def one(a):
  bpy.ops.wm.open_mainfile(filepath=a[0])
  P = {}
  for f in a[2].split(","):
      for k, v in pickle.load(open(f, "rb")).items():
          d = P.setdefault(k, {})
          for kk, vv in v.items():
              if isinstance(vv, dict): d.setdefault(kk, {}).update(vv)
              else: d[kk] = vv
  for nm, p in P.items():
      ob = bpy.data.objects[nm]; me = ob.data
      if "extra" in p:                                               # more points and faces for this part
          import bmesh
          x = p["extra"]; n0 = len(me.vertices); mi = me.polygons[0].material_index
          bm = bmesh.new(); bm.from_mesh(me)
          vs = [bm.verts.new(q) for q in x["keys"]["Basis"].tolist()]
          for q in x["polys"]:
              fc = bm.faces.new([vs[i] for i in q]); fc.smooth = True; fc.material_index = mi
          bm.to_mesh(me); bm.free()
          p["keys"] = {k: np.vstack([v, x["keys"][k]]) for k, v in p["keys"].items()}
          p["col"] = {"Col": np.vstack([p["col"]["Col"], x["col"]])}; p["normals"] = np.vstack([p["normals"], x["normals"]])
          assert len(me.vertices) == len(p["normals"]), (len(me.vertices), len(p["normals"]))
          print("EXTRA", nm, n0, "->", len(me.vertices), [a.name for a in me.attributes])
      for k, X in p.get("keys", {}).items():
          kb = me.shape_keys.key_blocks
          if k not in kb:
              nk = ob.shape_key_add(name=k); nk.slider_min, nk.slider_max = 0.0, 1.0; nk.value = 0.0
          kb[k].data.foreach_set("co", np.asarray(X, float).ravel())
          if k == "Basis":
              me.vertices.foreach_set("co", np.asarray(X, float).ravel())
      if "co" in p:
          me.vertices.foreach_set("co", np.asarray(p["co"], float).ravel())
      for k, X in p.get("col", {}).items():
          me.color_attributes[k].data.foreach_set("color", np.asarray(X, float).ravel())
      me.update()
      if p.get("normals") is not None:
          me.normals_split_custom_set_from_vertices(np.asarray(p["normals"], float).tolist())
      print("APPLIED", nm, list(p.keys()), list(p.get("keys", {}).keys()))
  bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
  print("SAVED", a[1])

for i in range(0, len(a), 3):
    one(a[i:i + 3])
