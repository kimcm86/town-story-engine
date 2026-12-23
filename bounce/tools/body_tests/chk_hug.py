import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pts
pts.setup(sys.argv[1])
sys.path.insert(0, os.path.join(sys.argv[1], "bounce", "moves"))
import gesture as G
b = json.load(open(sys.argv[2])); i = int(sys.argv[3])
for x, y in zip(sys.argv[4::2], sys.argv[5::2]):
    for a_, b_ in ((x, y), (y, x)):
        A, B = pts.points(b, a_, i), pts.points(b, b_, i)
        s = 1 if B["torso"][0] > A["torso"][0] else -1
        near, far = ("R", "L") if s > 0 else ("L", "R")
        fn, ff = A["fist" + near], A["fist" + far]
        st = b["frames"][i]["actors"][a_]
        print("%-6s -> %-6s lean %.1f | head centres %.2f apart (cheeks %.2f) | near fist: %.2f past %s's middle (- = short), %.2f behind it, z %.2f (their shoulder %.2f) | far fist %.2f from their near side, %.2f in front, z %.2f | arms %s" % (
            a_, b_, math.degrees(st["joints"]["Torso"][1]), abs(A["head"][0] - B["head"][0]), G.cheek_half(a_) + G.cheek_half(b_),
            s * (fn[0] - B["torso"][0]), b_, B["torso"][1] - fn[1], fn[2], B["sh" + near][2],
            s * (B["torso"][0] - s * B["torso_half"][0] - ff[0]), ff[1] - B["torso"][1], ff[2],
            {k: [round(math.degrees(v)) for v in st["joints"][k]] for k in ("Left Arm", "Right Arm")}), st.get("bend"))
