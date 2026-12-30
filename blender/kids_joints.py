"""Elbows, knees, ankles and soft parts (ears, tail, gills, scarf ends) for the sculpted kids friends, made when
a character is LOADED (blender/kids3d.py load, when the renderer asks for it). The character files are not
touched: every limb bone gets a lower bone (and legs a foot bone) at the places bounce/core/joints.py gives, and
the limb's skin weight is shared between them with a smooth blend along the limb. All weights still add up to
the old ones and the new bones rest where the mesh is, so with every bend at 0 the picture is the old one.

    add(rig, obs, col, name, data)   -> rig["bend"] = {"Left Arm": empty, ..., "Left Foot": empty}
                                        rig["flop"] = [soft part dicts], hand part boxes follow the forearm
    key_bends(rig, bend, frame)      key one frame's bend angles (deg; None = all 0)
    FlopSim(rig, ...)                ears / tail / gills / scarf lag a beat behind the head or body

Soft parts: a mesh may carry its own vertex groups "Left Ear", "Right Ear", "Tail" (smooth weights 0..1 = how
much of the point belongs to the soft part); they are used when present. Otherwise the capsules in FLOPS (taken
from the builders' shapes, character space) pick the points.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bounce", "core"))
import joints as J  # noqa: E402

LO = {"Left Arm": "Left Arm.lo", "Right Arm": "Right Arm.lo", "Left Leg": "Left Leg.lo", "Right Leg": "Right Leg.lo"}
FOOT = {"Left Leg": "Left Foot", "Right Leg": "Right Foot"}

# soft parts without their own vertex groups: name -> [(bone name, parent part, root, tip, radius, stiffness Hz,
# damping ratio, max deg)], character space (feet at z 0, face toward +y). Both sides are listed by hand.
def _sides(nm, parent, root, tip, r, hz, zeta, mx):
    return [("%s %s" % (sd, nm), parent, (sx * root[0], root[1], root[2]), (sx * tip[0], tip[1], tip[2]), r, hz, zeta, mx)
            for sx, sd in ((-1, "Left"), (1, "Right"))]


FLOPS = {
    "nubi": _sides("Ear", "Head", (0.9, -0.04, 3.98), (1.3, 0.0, 3.0), 0.5, 2.6, 0.32, 34)
            + [("Tail", "Torso", (0, -0.5, 1.05), (0, -0.98, 1.56), 0.3, 3.4, 0.3, 30),
               ("Scarf", "Torso", (-0.33, 0.52, 2.42), (-0.3, 0.7, 1.78), 0.5, 2.4, 0.3, 32)],
    "moko": [("Tail", "Torso", (0, -0.55, 1.0), (0, -1.5, 0.92), 0.5, 2.4, 0.4, 20)],
    "lolo": _sides("Gill", "Head", (1.2, -0.2, 3.44), (2.0, -0.5, 3.6), 0.95, 3.0, 0.3, 26)
            + [("Tail", "Torso", (0, -0.5, 1.08), (0, -1.5, 1.25), 0.55, 2.4, 0.35, 24)],
    "tali": _sides("Ear", "Head", (1.0, -0.12, 3.6), (1.75, -0.12, 3.5), 0.85, 3.0, 0.35, 22),
}
TUFTS = {"pipo": [("Tuft", "Head", (0.03, -0.06, 4.24), (0.26, -0.12, 4.78), 0.62, 4.0, 0.20, 20)]}      # head feathers: only with KIDS_TUFT=1 (bake key "soft_tuft")
ONLY = {"Scarf": "scarf"}      # soft part -> only meshes whose name has this word (a garment's loose end)
GROUP_FLOPS = (("Left Ear", "Head", 2.1, 0.28, 42), ("Right Ear", "Head", 2.1, 0.28, 42), ("Tail", "Torso", 2.8, 0.26, 36))
# "Preserve volume" (dual quaternion skinning) is OFF since 2026-12-23: with an arm raised above about 112 degrees
# the upper arm and the forearm bone turn more than half a turn apart in the blend and the skin between them
# balloons into a big bubble beside the body. KIDS_PRESERVE_VOLUME=1 brings the old skinning back for a comparison.
PRESERVE_VOLUME = os.environ.get("KIDS_PRESERVE_VOLUME") == "1"
FOLD = 0.5           # arms above the shoulder: the ear tips go back by this x the ear's length (about 27 degrees)
FOLD_LEAD = 2        # frames the ears start before the arms
EAR_OUT = 26.0       # degrees an ear may swing out from the head (a hanging ear rests about 18 out: the tip stays low)
EAR_IN = 3.0         # ... and in toward the cheek (a hanging ear lies on it already)
EAR_FB = 30.0        # ... and to the front / back (FOLD needs about 27)
EAR_BACK = (20.0, 24.0)   # lying this far back an ear presses in less and less, from 24 deg on not at all (nubi's ear root
#                           shows small dots at 30 back + 3 in; vice-president, 2026-12-25)
LIFT = 0.11          # s: a soft part swings outward / up by (how fast its parent falls) x this, and back in as it rises


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _skinned(obs, rig_ob):
    return [ob for ob in obs.values() if ob.type == "MESH"
            and any(m.type == "ARMATURE" and m.object == rig_ob for m in ob.modifiers)]


def add(rig, obs, col, name, data, flops=True):
    geo = J.geometry(data)
    body = J.body(data)
    # the foot's share of the skin starts in a band round the ankle: as wide as on the shared frame, scaled with
    # the ankle height of an own body type
    fk = (body["ankle_z"] / (J.ANKLE_AT * J.FRAME0["hip_z"])) if (body and body["own"]) else 1.0
    arm = obs["rig"]
    meshes = _skinned(obs, arm)
    # ---- which soft parts does this character have?
    soft = []                                                        # (bone, parent, root, tip, r, hz, zeta, max, group?)
    if flops:
        have = {g.name for ob in meshes for g in ob.vertex_groups}
        for nm, parent, hz, zeta, mx in GROUP_FLOPS:
            if nm in have:
                soft.append([nm, parent, None, None, 0.0, hz, zeta, mx, True])
        taken = {s[0] for s in soft}
        for s in FLOPS.get(data.get("name"), []) + (TUFTS.get(data.get("name"), []) if os.environ.get("KIDS_TUFT") == "1" else []):
            if s[0] not in taken:
                s = list(s)
                if body and body["own"] and s[0] != "Tuft":         # an own body type (not the tuft, measured on her own): the capsule moves with the
                    dz = body["head_z"] - J.FRAME0["head_z"] if s[1] == "Head" else body["hip_z"] - J.FRAME0["hip_z"]
                    s[2], s[3] = (s[2][0], s[2][1], s[2][2] + dz), (s[3][0], s[3][1], s[3][2] + dz)   # head / the hips
                soft.append(s + [False])
    # ---- test switch KIDS_SKIRT_LEGS=<0..0.95>: how much of a dress hem follows the thighs (the model is built
    # with tools/kids_3d.py cloth skirt_legs 0.95). Less than the built value moves that share back to the torso.
    sk = os.environ.get("KIDS_SKIRT_LEGS")
    if sk is not None:
        keep = max(0.0, min(1.0, float(sk) / 0.95))
        for ob in meshes:
            if ob.name.split(".")[0] != "dress" or "Torso" not in ob.vertex_groups:
                continue
            legs = [ob.vertex_groups[n].index for n in ("Left Leg", "Right Leg") if n in ob.vertex_groups]
            tg = ob.vertex_groups["Torso"]
            for v in ob.data.vertices:
                for g in v.groups:
                    if g.group in legs and g.weight > 1e-4:
                        mv = g.weight * (1 - keep)
                        ob.vertex_groups[g.group].add([v.index], g.weight - mv, "REPLACE")
                        tg.add([v.index], mv, "ADD")
    # ---- weights first (object mode)
    for ob in meshes:
        gi = {g.name: g.index for g in ob.vertex_groups}
        new = {}
        for part, seg in geo.items():
            if part in gi:
                new[part] = [ob.vertex_groups.new(name=LO[part])]
                if seg["end"] is not None:
                    new[part].append(ob.vertex_groups.new(name=FOOT[part]))
        idx_part = {gi[p]: p for p in new}
        gsoft = {}
        for s in soft:
            if s[8]:
                if s[0] in gi:
                    gsoft[gi[s[0]]] = s
            elif s[1] in gi:
                s.append(ob.vertex_groups.new(name=s[0])) if len(s) == 9 else s.__setitem__(9, ob.vertex_groups.new(name=s[0]))
        pgi = {s[1]: gi.get(s[1]) for s in soft}
        edits = []                                                    # (group, vertex, weight)
        for v in ob.data.vertices:
            ws = {g.group: g.weight for g in v.groups}
            for g_, w in ws.items():
                part = idx_part.get(g_)
                if part is None or w <= 1e-5:
                    continue
                seg = geo[part]
                p = v.co - Vector(seg["piv"])
                m = seg["mid"]
                if seg["kind"] == "arm":
                    ax = seg["axis"]
                    u = (p.x - m[0]) * ax[0] + (p.y - m[1]) * ax[1] + (p.z - m[2]) * ax[2]
                else:
                    u = m[2] - p.z
                t = _smooth((u + seg["band"]) / (2 * seg["band"]))
                tf = 0.0
                if seg["end"] is not None:
                    e = seg["end"]
                    uf = (e[2] + 0.22 * max(0.0, p.y - e[1])) - p.z
                    tf = _smooth((uf + 0.07 * fk) / (0.14 * fk))
                if t <= 0.0:
                    continue
                edits.append((ob.vertex_groups[g_], v.index, w * (1 - t)))
                edits.append((new[part][0], v.index, w * t * (1 - tf)))
                if tf > 0:
                    edits.append((new[part][1], v.index, w * t * tf))
            for s in soft:                                            # soft parts take their share from the parent
                pg = pgi.get(s[1])
                if pg is None or ws.get(pg, 0.0) <= 1e-5:
                    continue
                w = ws[pg]
                if s[8]:
                    g_ = gi.get(s[0])
                    share = ws.get(g_, 0.0) if g_ is not None else 0.0
                    if share <= 1e-4:
                        continue
                    if w + share > 1.001:                             # group = "how much is ear": split the head weight
                        edits.append((ob.vertex_groups[pg], v.index, w * (1 - share)))
                        edits.append((ob.vertex_groups[g_], v.index, w * share))
                else:
                    if ONLY.get(s[0]) and ONLY[s[0]] not in ob.name.lower():
                        continue
                    a_, b_ = Vector(s[2]), Vector(s[3])
                    ab = b_ - a_
                    t = max(0.0, min(1.0, (v.co - a_).dot(ab) / ab.length_squared))
                    d = (v.co - (a_ + ab * t)).length
                    r = s[4] * (0.55 + 0.45 * t)
                    share = _smooth((t - 0.04) / 0.5) * (1 - _smooth((d - 0.75 * r) / (0.25 * r)))
                    if share <= 1e-4:
                        continue
                    edits.append((ob.vertex_groups[pg], v.index, w * (1 - share)))
                    edits.append((s[9], v.index, w * share))
                ws[pg] = w * (1 - share) if share > 1e-4 else w
        for g_, i, w in edits:
            g_.add([i], w, "REPLACE")
        for m in ob.modifiers:
            if m.type == "ARMATURE":                                  # plain (linear) skinning: "preserve volume"
                m.use_deform_preserve_volume = PRESERVE_VOLUME        # blew a bubble beside the body (see top)
    if soft:                                                          # group-made parts: root and tip from the points
        for s in soft:
            if not s[8]:
                continue
            fl_ = (data.get("flaps") or {}).get(s[0])                # (or as the character file says)
            if fl_:
                s[1], s[2], s[3] = fl_.get("parent", s[1]), tuple(fl_["pivot"]), tuple(fl_["tip"])
                continue
            pts = []
            for ob in meshes:
                g_ = ob.vertex_groups.get(s[0])
                if g_ is None:
                    continue
                for v in ob.data.vertices:
                    for g2 in v.groups:
                        if g2.group == g_.index and g2.weight > 0.02:
                            pts.append((g2.weight, v.co.copy()))
            if not pts:
                s[2] = None
                continue
            lo_w = [p for w, p in pts if w < 0.3] or [p for _w, p in pts]
            hi_w = [p for w, p in pts if w > 0.85] or [p for _w, p in pts]
            s[2] = tuple(sum(lo_w, Vector()) / len(lo_w))
            s[3] = tuple(sum(hi_w, Vector()) / len(hi_w))
        soft = [s for s in soft if s[2] is not None and (Vector(s[3]) - Vector(s[2])).length > 0.05]
    # ---- bones
    vl = bpy.context.view_layer
    vl.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones

    def bone(nm, parent, head):
        b = eb.get(nm) or eb.new(nm)                                 # (a character may bring its own ear bones)
        b.head = Vector(head)
        b.tail = Vector(head) + Vector((0, 0.3, 0))
        b.roll = eb[parent].roll
        b.parent = eb[parent]
        return b

    for part, seg in geo.items():
        k = Vector(seg["piv"]) + Vector(seg["mid"])
        bone(LO[part], part, k)
        if seg["end"] is not None:
            bone(FOOT[part], LO[part], Vector(seg["piv"]) + Vector(seg["end"]))
    for s in soft:
        bone(s[0], s[1], s[2])
    bpy.ops.object.mode_set(mode="OBJECT")

    def empty(nm, parent, loc):
        e = bpy.data.objects.new("%s_%s_joint" % (name, nm), None)
        e.empty_display_size = 0.2
        col.objects.link(e)
        e.parent, e.location = parent, loc
        c = arm.pose.bones[nm].constraints.new("COPY_TRANSFORMS")
        c.target = e
        return e

    bend = {}
    piv = data["pivots"]
    for part, seg in geo.items():
        j = empty(LO[part], rig["joints"][part], seg["mid"])
        bend[part] = j
        if seg["end"] is not None:
            bend[FOOT[part]] = empty(FOOT[part], j, Vector(seg["end"]) - Vector(seg["mid"]))
        if seg["kind"] == "arm" and part in rig["parts"]:            # hand props and hand boxes ride on the forearm
            pr = rig["parts"][part]
            pr.parent = j
            pr.location = Vector(pr.location) - Vector(seg["mid"])
    rig["bend"] = bend
    rig["flop"] = []
    for s in soft:
        e = empty(s[0], rig["joints"][s[1]], Vector(s[2]) - Vector(piv[s[1]]))
        e.rotation_mode = "QUATERNION"
        arm_ = Vector(s[3]) - Vector(s[2])
        out_ = Vector((s[2][0], 0, 0)) if abs(s[2][0]) > 0.2 else Vector((0, 0, 1))      # side flaps: outward; tail: up
        out_ = out_ - arm_.normalized() * out_.dot(arm_.normalized())
        rig["flop"].append(dict(name=s[0], joint=e, parent=s[1], root=Vector(s[2]) - Vector(piv[s[1]]), out=out_,
                                arm=Vector(s[3]) - Vector(s[2]), hz=s[5], zeta=s[6], max=s[7]))
    return rig


def key_bends(rig, bend, frame):
    hj = rig["joints"].get("Head")
    if hj is not None:                                               # "Head": the head rides up / down on the neck
        if "head_z0" not in rig:
            rig["head_z0"] = hj.location.z
        hj.location.z = rig["head_z0"] + (bend or {}).get("Head", 0.0)
        hj.keyframe_insert("location", index=2, frame=frame)
    for part, j in rig.get("bend", {}).items():
        v = (bend or {}).get(part, 0.0)
        sign = 1.0 if part.endswith("Arm") else -1.0
        j.rotation_euler = (math.radians(sign * v), 0.0, 0.0)
        j.keyframe_insert("rotation_euler", frame=frame)


def flop_keys(rig, frames, name, fps, order, scale=1.0, sub=4):
    """Simulate every soft part of `rig` over the baked frames and key its bone. Each part is a small weight at
    its tip on a damped spring: when the head (or body) moves, the tip arrives a beat later and overshoots a
    little. A cut or a jump of more than 3 studs in a frame starts it again from rest."""
    flops = rig.get("flop") or []
    if not flops:
        return
    P = {"Torso": Vector(rig["data"]["pivots"]["Torso"])}
    P["Head"] = Vector(rig["data"]["pivots"]["Head"]) - P["Torso"]

    def frame_mat(st, parent):
        M = Matrix.Translation(Vector(st["loc"])) @ Euler((0, 0, st["yaw"]), "XYZ").to_matrix().to_4x4()
        M = M @ Matrix.Diagonal((scale, scale, scale, 1.0))
        M = M @ Matrix.Translation(P["Torso"]) @ Euler(st["joints"]["Torso"], order.get("Torso", "XYZ")).to_matrix().to_4x4()
        if parent == "Head":
            M = M @ Matrix.Translation(P["Head"]) @ Euler(st["joints"]["Head"], order.get("Head", "XYZ")).to_matrix().to_4x4()
        return M

    dt = 1.0 / fps / sub
    for fl in flops:
        w = 2 * math.pi * fl["hz"]
        tip = fl["root"] + fl["arm"]
        L = fl["arm"].length
        x = v = None
        prevM = None
        prev_cut = None
        for i, fr in enumerate(frames):
            st = fr["actors"].get(name)
            if st is None:
                continue
            M = frame_mat(st, fl["parent"])
            tgt = M @ tip
            up_ = st.get("tail", 0.0) if fl["name"] == "Tail" else 0.0     # a tail held up (seated on a swing board)
            if up_:
                tgt = M @ (fl["root"] + Matrix.Rotation(-math.radians(up_), 3, "X") @ fl["arm"])
            if fl["name"] == "Tuft" and st.get("gust"):               # a breath of air on it: studs, in the head's own space
                tgt = tgt + M.to_3x3() @ Vector(st["gust"])
            # running bob: when the body drops the flap stays up (swings outward), when it rises the flap hangs in
            nb = frames[min(len(frames) - 1, i + 1)]["actors"].get(name) or st
            pv = frames[max(0, i - 1)]["actors"].get(name) or st
            vz = (nb["loc"][2] - pv["loc"][2]) * fps / 2.0
            if abs(vz) < 12.0 and frames[min(len(frames) - 1, i + 1)].get("cut", 0) == frames[max(0, i - 1)].get("cut", 0):
                tgt = tgt + (M.to_3x3() @ fl["out"]).normalized() * (-vz * LIFT * scale)
            if fl["parent"] == "Head" and "Ear" in fl["name"]:       # arms going up: the ears lie back out of
                ah = frames[min(len(frames) - 1, i + FOLD_LEAD)]["actors"].get(name) or st     # their way, a little
                up = max(ah["joints"]["Left Arm"][0], ah["joints"]["Right Arm"][0])           # before the arms
                u = _smooth((math.degrees(up) - 50.0) / 45.0)
                if u > 0:
                    tgt = tgt + (M.to_3x3() @ Vector((0, -1, 0))).normalized() * (FOLD * L * u * scale)
            if x is None or fr.get("cut", 0) != prev_cut or (tgt - prev_tgt).length > 3.0 or not st.get("vis", True):
                x, v = tgt.copy(), Vector((0, 0, 0))
                nx = frames[i + 1]["actors"].get(name) if i + 1 < len(frames) else None
                if nx is not None and frames[i + 1].get("cut", 0) == fr.get("cut", 0):
                    v = (frame_mat(nx, fl["parent"]) @ tip - tgt) * fps          # already moving at the cut:
                    if v.length < 3.0 * fps:                                     # starts trailing, as it will
                        x = tgt - v * (2 * fl["zeta"] / w)                       # a moment later
            else:
                for k in range(1, sub + 1):
                    tg = prev_tgt.lerp(tgt, k / sub)
                    acc = w * w * (tg - x) - 2 * fl["zeta"] * w * v
                    v += acc * dt
                    x += v * dt
            prev_tgt, prevM, prev_cut = tgt, M, fr.get("cut", 0)
            loc = M.inverted() @ x                                   # the weight in the parent's own space
            d = loc - fl["root"]
            q = fl["arm"].rotation_difference(d) if d.length > 1e-6 else None
            j = fl["joint"]
            if q is None:
                j.rotation_quaternion = (1, 0, 0, 0)
            else:
                ang = q.angle
                mx = math.radians(fl["max"] + up_)
                if ang > mx:                                         # soft limit
                    q = Matrix.Rotation(mx, 3, q.axis).to_quaternion()
                    x = M @ (fl["root"] + q @ fl["arm"])
                if fl["parent"] == "Head" and "Ear" in fl["name"] and os.environ.get("KIDS_EAR_LIMIT", "1") != "0":
                    # an ear is not a ball on a string: it can swing OUT from the head and a little front / back,
                    # but not INTO the cheek, and its tip never comes above its root (vice-president, 2026-12-23)
                    ah_ = fl["arm"].normalized()
                    o_ = fl["out"].normalized()
                    b_ = ah_.cross(o_)
                    dd = q @ fl["arm"]
                    along = max(1e-6, dd.dot(ah_))
                    a_o = math.degrees(math.atan2(dd.dot(o_), along))
                    a_b = math.degrees(math.atan2(dd.dot(b_), along))
                    hangs = fl["arm"].z < 0
                    c_b = max(-EAR_FB, min(EAR_FB, a_b))
                    back = -c_b if b_.y > 0 else c_b
                    in_ = EAR_IN * (1.0 - _smooth((back - EAR_BACK[0]) / (EAR_BACK[1] - EAR_BACK[0])))
                    c_o = max(-(in_ if hangs else EAR_OUT), min(EAR_OUT, a_o))
                    if os.environ.get("KIDS_EAR_LOG"):               # "EAR name side frame back out out-as-it-was-before"
                        print("EAR", name, fl["name"].split()[0], i + 1, round(back, 1), round(c_o, 1),
                              round(max(-(EAR_IN if hangs else EAR_OUT), min(EAR_OUT, a_o)), 1))
                    if abs(c_o - a_o) > 1e-6 or abs(c_b - a_b) > 1e-6 or dd.dot(ah_) <= 0:
                        d2 = ah_ + o_ * math.tan(math.radians(c_o)) + b_ * math.tan(math.radians(c_b))
                        q = fl["arm"].rotation_difference(d2)
                        x = M @ (fl["root"] + q @ fl["arm"])
                        v = v * 0.5                                  # it meets the head: no bounce back off it
                j.rotation_quaternion = q
            j.keyframe_insert("rotation_quaternion", frame=i + 1)
            if fl["name"] == "Tuft":
                j.scale = (1.0 - 0.5 * st.get("tuft_press", 0.0),) * 3
                j.keyframe_insert("scale", frame=i + 1)
