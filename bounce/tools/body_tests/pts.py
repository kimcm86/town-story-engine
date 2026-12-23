"""World points of a friend in a baked frame: fists (bottom of the hand), hands (its middle), elbows, head box centre, shoulders, lowest body point."""
import json, math, os, sys
def setup(repo):
    sys.path[:0] = [os.path.join(repo, "bounce", "tools"), os.path.join(repo, "bounce", "core")]
    global anim, joints
    import anim, joints
def points(bake, who, i):
    size = (bake.get("sizes") or {}).get(who, 1.0)
    av = anim.sized(bake["actors"][who], size)
    st = bake["frames"][i]["actors"][who]
    eul, bend = st["joints"], st.get("bend") or {}
    corners, parts, th = anim.body_shape(av)
    geo = anim.limb_geo(av)
    T = anim._euler(eul["Torso"])
    c, s = math.cos(st["yaw"]), math.sin(st["yaw"])
    def W(q):
        return (st["loc"][0] + q[0] * c - q[1] * s, st["loc"][1] + q[0] * s + q[1] * c, st["loc"][2] + q[2])
    out = {}
    for name, key in (("Left Arm", "L"), ("Right Arm", "R")):
        seg = geo[name]
        M = anim._mm(T, anim.joint_matrix(name, eul[name]))
        pw = anim._mv(T, parts[name][0])
        hr = (anim.body_nums(av) or {}).get("hand_r", 0.26)
        for k, q in (("fist", seg["tip"]), ("elbow", seg["mid"]), ("hand", (seg["tip"][0], seg["tip"][1], seg["tip"][2] + hr))):
            q = anim.limb_point(seg, q, bend.get(name, 0.0))
            v = anim._mv(M, q)
            out[k + key] = W((v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th))
        out["sh" + key] = W((pw[0], pw[1], pw[2] + th))
    piv, half, cen = parts["Head"]
    M = anim._mm(T, anim.joint_matrix("Head", eul["Head"]))
    pw = anim._mv(T, piv)
    v = anim._mv(M, cen)
    out["head"] = W((v[0] + pw[0], v[1] + pw[1], v[2] + pw[2] + th))
    out["head_half"] = half
    out["torso"] = W((0, 0, th + sum(cc[2] for cc in corners) / 8.0))
    out["torso_half"] = (max(cc[0] for cc in corners), max(abs(cc[1]) for cc in corners))
    out["low"] = st["loc"][2] + anim.lowest_point(eul, av, bend) 
    return out
