"""bakeall.py <repo> <outdir> clip [clip...]: bake every segment of the clips (no render) -> outdir/<clip>/<i>.json"""
import importlib.util, json, os, sys, time
repo, out = sys.argv[1], sys.argv[2]
B = os.path.join(repo, "bounce")
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim
for clip in sys.argv[3:]:
    d = os.path.join(B, "clips", clip)
    spec = importlib.util.spec_from_file_location("story_" + clip, os.path.join(d, "story.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    os.makedirs(os.path.join(out, clip), exist_ok=True)
    for i, seg in enumerate(m.SEGMENTS):
        os.environ["SEG"] = str(i)
        t = time.time()
        S = m.build(i)
        anim.save(S.bake(m.FPS), os.path.join(out, clip, "%d.json" % i))
        print(clip, i, "%.1fs" % (time.time() - t), flush=True)
