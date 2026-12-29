"""Film 5 without Blender: does Bomi's long trunk (model film 5, curled at rest) cross a face, the captions, the picture's edge,
a friend, his own hands or the cloud?   KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/trunk.py [shots]"""
import json
import math
import os
import sys

import numpy as np

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools", "scenes", "render")] + [W]
import anim  # noqa: E402
import cloudplay as C  # noqa: E402
import cloudshape as CS  # noqa: E402
import little_cloud_layout as L  # noqa: E402
import plan_story  # noqa: E402

CLIP = os.path.join(W, "bounce", "clips", "little_cloud")
P = plan_story.Plan(CLIP)
FACES = dict(                                    # on the model (tools/kids_3d.py: head scale, shift): eyes x, y, z, r; mouth y, z, r; middle of the head z
    pipo=(0.60, 1.02, 3.22, 0.35, 1.45, 2.60, 0.20, 3.10), miso=(0.66, 1.09, 3.65, 0.39, 1.25, 2.86, 0.28, 3.50), tali=(0.61, 0.95, 4.85, 0.32, 1.45, 3.94, 0.32, 4.55))
D, _ = CS.ball(12)
SH = {k: CS.shape(D, k) for k in CS.SHAPES}
SH["tiptoe"] = CS.tiptoe(SH["normal"])
HG = C.HEAD_GROWN
CAP = (0.725, 0.785)                             # the caption's band in the picture (tools/story_render.py --caption-y 0.77)


def hands(a, t):
    """middles of a friend's two hands in the set"""
    w, k = a.world(t), a.size
    geo, (_, parts, th) = anim.limb_geo(a.avatar), anim.body_shape(a.avatar)
    T, out = anim._euler(w["eul"]["Torso"]), []
    for n in ("Left Arm", "Right Arm"):
        seg = geo[n]
        q = anim.limb_point(seg, seg.get("end") or seg["tip"], w["bend"].get(n, 0.0))
        v = np.array(anim._mv(T, parts[n][0])) + np.array(anim._mv(anim._mm(T, anim.joint_matrix(n, w["eul"][n])), q)) + np.array([0, 0, th])
        out.append(np.array(w["loc"]) - np.array([L.TOP[0], L.TOP[1], L.TOP_Z]) + C.rz(math.degrees(w["yaw"])) @ v * k)
    return out


if __name__ == "__main__":
    for n in [int(v) for v in sys.argv[1:]] or range(1, 25):
        b = P.p["beats"][n - 1]
        if "bomi" not in b["place"]:
            continue
        S = plan_story.build_beat(P, n - 1)
        d = S.bake(24)
        A = {a.name: a for a in S.actors if a.name in b["place"]}
        hit, ang, box = {}, [], [9, -9, 9, -9]
        near = {}
        for i, f in enumerate(d["frames"]):
            t = i / 24
            c = f["cam"]
            cam = dict(pos=c["pos"], target=c["target"], fov=c["fov"]) if "pos" in c else L.cam_dict(c)
            top = np.array([*L.TOP, L.TOP_Z])
            cp = np.array(cam["pos"]) - top
            pj = lambda p: np.array(L.project(cam, tuple(p + top))) * np.array([9 / 16, 1.0])      # noqa: E731  (in picture heights)
            size = lambda p, r: r * 0.5 / math.tan(math.radians(cam["fov"]) / 2) / np.linalg.norm(p - cp)      # noqa: E731
            q, h = C.head(A["bomi"], t)
            k = A["bomi"].size
            pts, rad_ = C.trunk(A["bomi"], t)
            line = list(zip(pts, rad_))[8::2]                        # (the root lies in his own face)
            v_ = C.shape_at(A["bomi"], "blow", t)
            z_, r_ = h((0, 0.95 * HG * k, (2.62 + 1.02 * HG) * k)), 0.37 * k      # his own eyes: x 0.57, z 3.64 of the design
            face = q @ np.array([0, 1.0, 0])
            ang.append((v_, math.degrees(math.acos(max(-1, min(1, face[:2] @ (cp - z_)[:2] / np.linalg.norm(face[:2]) / np.linalg.norm((cp - z_)[:2])))))))
            Q = [(pj(p), size(p, r), np.linalg.norm(p - cp)) for p, r in line]
            for v, r, _z in Q:
                box = [min(box[0], (v[0] - r) * 16 / 9), max(box[1], (v[0] + r) * 16 / 9), min(box[2], v[1] - r), max(box[3], v[1] + r)]
            add = lambda w, g: (hit.setdefault(w, []).append((i, g)) if g < 0 else None, near.__setitem__(w, min(near.get(w, 9), g)))      # noqa: E731
            for o, a in A.items():
                if o == "bomi":
                    continue
                qo, ho = C.head(a, t)
                x, y, z, r, my, mz, mr, mid = FACES[o]
                for part, pt, rr in (("an eye of ", (-x, y, z), r), ("an eye of ", (x, y, z), r), ("the mouth of ", (0, my, mz), mr)):
                    p = ho(np.array(pt) * a.size)
                    if (qo @ np.array([pt[0] * 0.6, 1.0, 0])) @ (cp - p) < 0:
                        continue                                    # turned away from us
                    e, er, ez = pj(p), size(p, rr * a.size), np.linalg.norm(p - cp)
                    add(part + o, min(np.linalg.norm(v - e) - vr - er if vz < ez else 9 for v, vr, vz in Q) if 0 < e[0] * 16 / 9 < 1 else 9)
                ce = ho(np.array([0, 0, mid]) * a.size)                # his head as an egg, his body as a barrel
                bx = json.load(open(os.path.join(os.environ["KIDS_AVATARS"], o, "avatar.json")))["boxes"]
                rad = np.array([bx["Head"][1][0] * 0.85, 1.0 * HG * 0.95, (bx["Head"][1][2] - bx["Head"][0][2]) / 2 * 0.85]) * a.size
                for p, r in line:
                    v = qo.T @ (p - ce)
                    add("TOUCHES the head of " + o, float((np.linalg.norm(v / rad) - 1) * min(rad)) - r)
                    foot = np.array(a.world(t)["loc"]) - top
                    add("TOUCHES the body of " + o, float(np.linalg.norm((p - foot)[:2])) - 0.8 * a.size - r if (p - foot)[2] < bx["Torso"][1][2] * a.size else 9)
                for hh in hands(a, t):
                    add("TOUCHES a hand of " + o, min(np.linalg.norm(p - hh) - r for p, r in line) - 0.26 * a.size)
            for sx in (-1, 1):                                       # his own eyes: how much of the middle is behind the trunk
                e = pj(h((sx * 0.57 * HG * k, 0.80 * HG * k, (2.62 + 1.02 * HG) * k)))
                if (q @ np.array([sx * 0.6, 1.0, 0])) @ (cp - z_) > 0:
                    add("crosses his own eye", min(np.linalg.norm(v - e) - r for v, r, _z in Q))
            for hh in hands(A["bomi"], t):
                add("TOUCHES his own hand", min(np.linalg.norm(p - hh) - r for p, r in line) - 0.26 * k)
            for v, r, _z in Q:
                add("in the caption band", max(CAP[0] - v[1] - r, v[1] - r - CAP[1]))
                add("cut by the picture's edge", min(v[0] * 16 / 9 - r * 16 / 9, 1 - v[0] * 16 / 9 - r * 16 / 9, v[1] - r, 1 - v[1] - r))
            cf = d["cloud5"]["frames"][i]
            if "small" in cf and all(np.isfinite(cf["small"]["at"])):
                s = cf["small"]
                V = SH["normal"] + sum(v * (SH[m] - SH["normal"]) for m, v in zip(C.KINDS, s["w"]))
                V = (C.turn_of(s["q"]) @ (V * np.array(s["sc"])).T).T + np.array(s["at"])
                add("TOUCHES the cloud", min(float(np.linalg.norm(V - p, axis=1).min()) - r for p, r in line))
                sm = np.array([pj(v) for v in V])
                lo, hi, sz = sm.min(0), sm.max(0), np.linalg.norm(np.array(s["mid"]) - cp)
                add("over the cloud's middle", min(max(abs(v[0] - (lo[0] + hi[0]) / 2) - (hi[0] - lo[0]) * 0.3 - r, abs(v[1] - (lo[1] + hi[1]) / 2) - (hi[1] - lo[1]) * 0.3 - r) if z < sz else 9 for v, r, z in Q))
            for mt, x, y, z, r in cf["puffs"]:
                p0 = np.array([x, y, z])
                add("TOUCHES a " + mt, min(np.linalg.norm(p - p0) - rr for p, rr in line) - r)
        print("%d trunk in the picture x %.2f-%.2f y %.2f-%.2f | closest: %s" % (n, *box, ", ".join("%s %.2f" % (w, g) for w, g in sorted(near.items(), key=lambda v: v[1])[:4] if g < 1)))
        up = [g for v, g in ang if v > 0.5]
        print("   raised in %d pictures%s" % (len(up), ", head %.0f to %.0f degrees off the camera" % (min(up), max(up)) if up else ""))
        for w, v in hit.items():
            print("   **", w, "pictures", v[0][0], "to", v[-1][0], "(%d of %d), deepest %.2f at %.2f s" % (len({x[0] for x in v}), len(d["frames"]), min(g for _, g in v), min(v, key=lambda x: x[1])[0] / 24), flush=True)
