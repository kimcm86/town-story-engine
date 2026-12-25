"""Beat 5: the front rope of the sled runs knot - pipo's fist - miso's fist - knot. The fists are where the posed bodies
have them, so this reads them from the built story and writes rope5.json, which mkplan.py turns into rope paths.
Run mkplan.py, then this, then mkplan.py again whenever beat 5 changes.   KIDS_AVATARS=... python3 rope5.py"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(R, "bounce", "core"), os.path.join(R, "bounce", "moves")]
import anim  # noqa: E402
import sledplay as SP  # noqa: E402
spec = importlib.util.spec_from_file_location("story", os.path.join(R, "bounce", "clips", "one_sled", "story.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
S = st.build(5)
n = int(round((st.SEGMENTS[5][2] - st.SEGMENTS[5][1]) * 24))
out = {}
for a in S.actors:
    k, g = {"pipo": ("Left Arm", "larm"), "miso": ("Right Arm", "rarm")}.get(a.name, (None, None))
    if k is None:
        continue
    parts, geo = anim.body_shape(a.avatar)[1], anim.limb_geo(a.avatar)
    for f in range(n + 2):
        p = a.sample(f / 24.0)
        T, x, y, z, yw = SP._frame(a, p)
        q = anim._mv(anim._euler(anim.joint_eulers(p)[k]), anim.limb_point(geo[k], geo[k]["tip"], p[g + ".elbow"]))
        q = [v * 0.88 for v in q]                      # the middle of the fist, not its end
        out.setdefault(a.name, []).append([round(v, 4) for v in SP._to_world(T, x, y, z, yw, tuple(parts[k][0][i] + q[i] for i in range(3)))])
json.dump(out, open(os.path.join(HERE, "rope5.json"), "w"))
