"""Elbows, knees and ankles of the sculpted kids friends (style kids3d). Pure Python: the animation side
(core/anim.py: ground contact, hand and foot positions) and the Blender side (blender/kids_joints.py: bones and
weights made when a character is loaded) both read the joint places from here, so they always agree.

The character files have six rigid bones. Nothing in them changes: the joints are worked out from avatar.json
(pivots, part boxes, fist) and added at load time.

    geometry(data, size=1.0) -> {part: seg} for "Left Arm", "Right Arm", "Left Leg", "Right Leg"
        seg = dict(kind="arm" | "leg",
                   piv=(x, y, z)    the shoulder / hip in character space (feet at z = 0),
                   mid=(x, y, z)    the elbow / knee RELATIVE to piv (limb-local, rest pose),
                   end=(x, y, z)    the ankle relative to piv (legs only, None for arms),
                   band=            half-width (along the limb) of the smooth weight blend at mid,
                   axis=            unit vector from piv along the limb,
                   tip=(x, y, z)    the fist / the sole point under the ankle, relative to piv,
                   heel=, toe=      legs: the heel edge and the ball of the foot on the sole, relative to piv,
                   boxes=[(which, ((x0, x1), (y0, y1), (z0, z1)))]   which: "up" | "lo" | "end" (foot))
Body numbers (2026-12-23, a body type per friend): body(data) gives every number the motion code needs for one
friend (hip, shoulder, ankle, knee, hand, foot, arm and leg length). A friend on the shared frame (hips 0.8 up,
shoulders 0.68 out and 2.2 up: every old model, and nubi's new body) gets exactly the old numbers, so its motion
does not change. A friend with an own frame gets them measured from its part boxes, and avatar.json "body"
{"ankle_z", "knee_z", "hand_r", "heel", "toe", "leg_x"} wins over the measurement when the builder writes it.
    avatar_file(name) / avatar_data(name)    avatar.json of a friend; KIDS_AVATARS=<dir> is looked in first
                                             (<dir>/<name>/avatar.json: models that are not in assets/ yet)
Channels (core/anim.py): larm.elbow / rarm.elbow, lleg.knee / rleg.knee, lleg.foot / rleg.foot, all hinges about
the limb's own left-right axis.
"""
import json
import math
import os

ELBOW_AT = 0.47      # elbow: this far from the shoulder to the middle of the hand
KNEE_AT = 0.68       # shared frame: knee height = this x the hip height (the middle between hip and ankle)
ANKLE_AT = 0.36      # shared frame: ankle height = this x the hip height
HAND_R = 0.26        # shared frame: the fist point in avatar.json is the bottom of the hand
HEEL_BACK = 0.20     # shared frame, sole: the heel edge this x hip height behind the ankle, the ball of the foot
TOE_FWD = 0.45       # TOE_FWD ahead
FRAME0 = dict(sh_x=0.68, sh_z=2.2, hip_x=0.42, hip_z=0.8, head_z=2.55)     # the frame every friend had (tools/kids_3d.py)
# own frames, measured from the part boxes (the builder's limbs(): ankle = max(0.3, 0.86 x leg radius + 0.01))
ANKLE_MIN, ANKLE_R = 0.30, 0.83      # ankle height = the larger of ANKLE_MIN and ANKLE_R x half the leg box width
HAND_OF_BOX = 0.40                   # hand radius = this x the depth (y) of the arm box
HEEL_OF_BOX, TOE_OF_BOX = 0.41, 0.58   # heel edge / ball of the foot = this x the box's reach behind / ahead of the ankle
ARM_BAND, LEG_BAND = 0.138, 0.55     # blend half-width at the elbow / knee: x the arm length / x the thigh length

_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = {}


def avatar_dir(name):
    """Folder of a friend's avatar.json and character.blend. KIDS_AVATARS=<dir> (models being built, test bodies)
    is looked in first; without it, or for a friend it does not hold, assets/avatars_classic/<name>."""
    alt = os.environ.get("KIDS_AVATARS")
    if alt and os.path.exists(os.path.join(alt, str(name), "avatar.json")):
        return os.path.join(alt, str(name))
    return os.path.join(_HERE, "..", "..", "assets", "avatars_classic", str(name))


def avatar_file(name):
    return os.path.join(avatar_dir(name), "avatar.json")


def avatar_data(name):
    """avatar.json of a friend as a dict ({} when there is none). Read once."""
    k = (os.environ.get("KIDS_AVATARS"), str(name))
    if k not in _DATA:
        fn = avatar_file(name)
        _DATA[k] = json.load(open(fn)) if os.path.exists(fn) else {}
    return _DATA[k]


def own_frame(data):
    """True when this friend's joints are not on the shared frame (an own body type with own hips or shoulders)."""
    piv = data.get("pivots") or {}
    L, A = piv.get("Right Leg"), piv.get("Right Arm")
    if not L or not A:
        return False
    return (abs(L[2] - FRAME0["hip_z"]) > 1e-6 or abs(abs(L[0]) - FRAME0["hip_x"]) > 1e-6
            or abs(A[2] - FRAME0["sh_z"]) > 1e-6 or abs(abs(A[0]) - FRAME0["sh_x"]) > 1e-6)


def body(data):
    """The body numbers of one friend (studs, character space, feet at z 0), or None without pivots and boxes:
    hip_x, hip_z, sh_x, sh_z, head_z (neck joint), ankle_z, knee_z, leg (hip to ankle), hand_r, heel, toe (sole
    edge behind / ball of the foot ahead of the ankle), arm (shoulder to the middle of the hand), own (own frame),
    k_leg = leg length against the shared frame (1.0 for every old model)."""
    piv, boxes = data.get("pivots") or {}, data.get("boxes") or {}
    if "Right Leg" not in piv or "Right Arm" not in piv or "Right Leg" not in boxes or "Right Arm" not in boxes:
        return None
    hp, sh = piv["Right Leg"], piv["Right Arm"]
    own = own_frame(data)
    b = dict(hip_x=abs(hp[0]), hip_z=hp[2], sh_x=abs(sh[0]), sh_z=sh[2], own=own,
             head_z=(piv.get("Head") or (0, 0, FRAME0["head_z"]))[2])
    llo, lhi = boxes["Right Leg"]
    alo, ahi = boxes["Right Arm"]
    if own:
        o = data.get("body") or {}
        b["ankle_z"] = o.get("ankle_z", max(ANKLE_MIN, ANKLE_R * (lhi[0] - llo[0]) / 2))
        b["ankle_z"] = min(b["ankle_z"], 0.72 * hp[2])                 # (a knee needs room above it)
        b["knee_z"] = o.get("knee_z", (hp[2] + b["ankle_z"]) / 2)
        b["hand_r"] = o.get("hand_r", HAND_OF_BOX * (ahi[1] - alo[1]))
        b["heel"] = o.get("heel", HEEL_OF_BOX * (0.02 - llo[1]))
        b["toe"] = o.get("toe", TOE_OF_BOX * (lhi[1] - 0.02))
    else:
        b["ankle_z"], b["knee_z"], b["hand_r"] = hp[2] * ANKLE_AT, hp[2] * KNEE_AT, HAND_R
        b["heel"], b["toe"] = HEEL_BACK * hp[2], TOE_FWD * hp[2]
    b["leg"] = hp[2] - b["ankle_z"]
    # how long the legs are against the shared frame (hips 0.8 up, hip to ankle 0.512): 1.0 for every old model
    b["k_leg"] = math.sqrt((hp[2] / FRAME0["hip_z"]) * (b["leg"] / 0.512)) if own else 1.0
    fist = data.get("fist")
    hc = (abs(fist[0]), fist[1], fist[2] + b["hand_r"]) if fist else ((alo[0] + ahi[0]) / 2, (alo[1] + ahi[1]) / 2, alo[2] + b["hand_r"])
    b["arm"] = math.sqrt(sum((hc[k] - (abs(sh[0]), sh[1], sh[2])[k]) ** 2 for k in range(3)))
    b["fist_z"] = fist[2] if fist else alo[2]
    b["head_half"] = (boxes["Head"][1][0] - boxes["Head"][0][0]) / 2 if "Head" in boxes else 0.6
    b["torso_half"] = (boxes["Torso"][1][0] - boxes["Torso"][0][0]) / 2 if "Torso" in boxes else 0.7
    b["height"] = boxes["Head"][1][2] if "Head" in boxes else 4.9
    return b


def geometry(data, size=1.0):
    piv, boxes = data.get("pivots") or {}, data.get("boxes") or {}
    fist = data.get("fist")
    B = body(data)
    own = bool(B and B["own"])
    hand_r = B["hand_r"] if own else HAND_R
    out = {}
    for sx, sd in ((-1.0, "Left"), (1.0, "Right")):
        A, L = sd + " Arm", sd + " Leg"
        if A in piv and A in boxes:
            sh = piv[A]
            lo, hi = boxes[A]
            if fist:
                hc = (sx * abs(fist[0]), fist[1], fist[2] + hand_r)
            else:
                hc = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + hand_r)
            d = [hc[k] - sh[k] for k in range(3)]
            n = math.sqrt(sum(v * v for v in d)) or 1.0
            mid = tuple(v * ELBOW_AT for v in d)
            tip = (hc[0] - sh[0], hc[1] - sh[1], hc[2] - hand_r - sh[2])
            bx = (lo[0] - sh[0], hi[0] - sh[0])
            by = (lo[1] - sh[1], hi[1] - sh[1])
            out[A] = dict(kind="arm", piv=tuple(sh), mid=mid, end=None, band=min(0.17, ARM_BAND * n) if own else 0.17,
                          axis=tuple(v / n for v in d),
                          tip=tip, boxes=[("up", (bx, by, (mid[2], hi[2] - sh[2]))),
                                          ("lo", (bx, by, (lo[2] - sh[2], mid[2])))])
        if L in piv and L in boxes:
            hp = piv[L]
            lo, hi = boxes[L]
            if own:
                kz, az = B["knee_z"] - hp[2], B["ankle_z"] - hp[2]
                band, heel, toe = min(0.14, LEG_BAND * (hp[2] - B["knee_z"])), B["heel"], B["toe"]
            else:
                kz, az = hp[2] * KNEE_AT - hp[2], hp[2] * ANKLE_AT - hp[2]
                band, heel, toe = 0.14, HEEL_BACK * hp[2], TOE_FWD * hp[2]
            mid = (0.0, 0.01, kz)
            end = (0.0, 0.02, az)
            bx = (lo[0] - hp[0], hi[0] - hp[0])
            r = (hi[0] - lo[0]) / 2
            out[L] = dict(kind="leg", piv=tuple(hp), mid=mid, end=end, band=band, axis=(0.0, 0.0, -1.0),
                          tip=(0.0, 0.02, lo[2] - hp[2]),
                          heel=(0.0, 0.02 - heel, lo[2] - hp[2]),
                          toe=(0.0, 0.02 + toe, lo[2] - hp[2]),
                          boxes=[("up", (bx, (-r, r), (kz, hi[2] - hp[2]))),
                                 ("lo", (bx, (-r, r), (az, kz))),
                                 ("end", (bx, (lo[1] - hp[1], hi[1] - hp[1]), (lo[2] - hp[2], az + 0.08)))])
    if size != 1.0:
        def sc(v):
            if isinstance(v, (tuple, list)):
                return tuple(sc(x) for x in v)
            return v * size if isinstance(v, (int, float)) else v
        for seg in out.values():
            for k in ("piv", "mid", "end", "tip", "band", "heel", "toe"):
                if seg.get(k) is not None:
                    seg[k] = sc(seg[k])
            seg["boxes"] = [(w, sc(b)) for w, b in seg["boxes"]]
    return out
