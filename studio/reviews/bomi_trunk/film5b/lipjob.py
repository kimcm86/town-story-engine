"""one friend: tools/lip_edge.py, then dump.  blender -b --python lipjob.py -- in.blend out.blend dump.pkl [beak]"""
import sys, runpy, time
a = sys.argv[sys.argv.index("--") + 1:]
T = "/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/tools/"
W = "/tmp/claude-0/s/391583893702/scratchpad/f5b/"
t0 = time.time()
src = open(T + "lip_edge.py").read()
if len(a) > 3 and a[3] == "beak":
    sys.path.insert(0, T)
    import lip_beak
    old = src[src.index("def inside(c):"):src.index("def rings(")]
    src = src.replace(old, "from lip_beak import inside\n\n\n")
sys.argv = ["lip_edge.py", "--", a[0], a[1]]
exec(compile(src, T + "lip_edge.py", "exec"), {"__name__": "__main__"})
print("LIPJOB edge %.0fs" % (time.time() - t0))
sys.argv = ["x", "--", a[2]]
runpy.run_path(W + "dump.py", run_name="__main__")
print("LIPJOB all %.0fs" % (time.time() - t0))
