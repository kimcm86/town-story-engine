# dry run of the cookie builders without Blender: fake bmesh / bpy / sets, count faces per material, catch errors
import sys, types, math, collections
class V:
    def __init__(s, c): s.co = Vec(c); s.link_faces = [1]
class Vec:
    def __init__(s, c): s.x, s.y, s.z = c
    def __sub__(s, o): return Vec((s.x-o.x, s.y-o.y, s.z-o.z))
    @property
    def length(s): return math.sqrt(s.x**2+s.y**2+s.z**2)
class F:
    def __init__(s, vs): s.vs = vs; s.material_index = 0
class Seq(list):
    def __init__(s, cls): super().__init__(); s.cls = cls; s.keys=set()
    def new(s, a):
        if s.cls is F:
            key = frozenset(id(v) for v in a)
            if len(key) < 3 or key in s.keys: raise ValueError("dup")
            s.keys.add(key)
        o = s.cls(a); s.append(o); return o
class BM:
    def __init__(s): s.verts = Seq(V); s.faces = Seq(F)
    def free(s): pass
LAST = {}
bmesh = types.ModuleType("bmesh"); bmesh.new = BM
bmesh.ops = types.SimpleNamespace(remove_doubles=lambda *a, **k: None, delete=lambda *a, **k: None, recalc_face_normals=lambda *a, **k: None,
                                  extrude_face_region=lambda *a, **k: {"geom": []})
bmesh.types = types.SimpleNamespace(BMVert=V)
bpy = types.ModuleType("bpy"); bpy.data = types.SimpleNamespace(materials={})
sets = types.ModuleType("sets"); sets.mat = lambda *a, **k: a[1]; sets._SET_MOD = None
sys.modules.update(bmesh=bmesh, bpy=bpy, sets=sets)
sys.path.insert(0, "bounce/render")
import proplib
class Ob:
    def __init__(s): s.rotation_euler = None; s.data = types.SimpleNamespace(materials=[0], polygons=[])
class K:
    def __init__(s): s.n = collections.Counter(); s.bm = None
    def _ob(s, bm, *a, **k): s.bm = bm; s.n["mesh"] += 1; return Ob()
    def sphere(s, r, loc, color, **k): s.n["sphere " + color] += 1; assert all(abs(c) < 1e3 for c in loc); return Ob()
    def box(s, sz, loc, color, **k): s.n["box " + color] += 1; return Ob()
for name in ("giant_cookie", "giant_cookie_bitten", "giant_cookie_shared", "giant_cookie_piece"):
    k = K(); getattr(proplib, name)(k)
    bm = k.bm
    mats = collections.Counter(f.material_index for f in bm.faces)
    zs = [v.co.z for v in bm.verts]; rs = [math.hypot(v.co.x, v.co.y) for v in bm.verts]
    print(name, "verts", len(bm.verts), "faces by material", dict(sorted(mats.items())), "z %.3f..%.3f rmax %.3f" % (min(zs), max(zs), max(rs)), dict(k.n))
