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
Channels (core/anim.py): larm.elbow / rarm.elbow, lleg.knee / rleg.knee, lleg.foot / rleg.foot, all hinges about
the limb's own left-right axis.
"""
import math

ELBOW_AT = 0.47      # elbow: this far from the shoulder to the middle of the hand
KNEE_AT = 0.68       # knee height = this x the hip height
ANKLE_AT = 0.36      # ankle height = this x the hip height
HAND_R = 0.26        # the fist point in avatar.json is the bottom of the hand
HEEL_BACK = 0.20     # sole: the heel edge this x hip height behind the ankle, the ball of the foot TOE_FWD ahead
TOE_FWD = 0.45


def geometry(data, size=1.0):
    piv, boxes = data.get("pivots") or {}, data.get("boxes") or {}
    fist = data.get("fist")
    out = {}
    for sx, sd in ((-1.0, "Left"), (1.0, "Right")):
        A, L = sd + " Arm", sd + " Leg"
        if A in piv and A in boxes:
            sh = piv[A]
            lo, hi = boxes[A]
            if fist:
                hc = (sx * abs(fist[0]), fist[1], fist[2] + HAND_R)
            else:
                hc = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + HAND_R)
            d = [hc[k] - sh[k] for k in range(3)]
            n = math.sqrt(sum(v * v for v in d)) or 1.0
            mid = tuple(v * ELBOW_AT for v in d)
            tip = (hc[0] - sh[0], hc[1] - sh[1], hc[2] - HAND_R - sh[2])
            bx = (lo[0] - sh[0], hi[0] - sh[0])
            by = (lo[1] - sh[1], hi[1] - sh[1])
            out[A] = dict(kind="arm", piv=tuple(sh), mid=mid, end=None, band=0.17, axis=tuple(v / n for v in d),
                          tip=tip, boxes=[("up", (bx, by, (mid[2], hi[2] - sh[2]))),
                                          ("lo", (bx, by, (lo[2] - sh[2], mid[2])))])
        if L in piv and L in boxes:
            hp = piv[L]
            lo, hi = boxes[L]
            kz, az = hp[2] * KNEE_AT - hp[2], hp[2] * ANKLE_AT - hp[2]
            mid = (0.0, 0.01, kz)
            end = (0.0, 0.02, az)
            bx = (lo[0] - hp[0], hi[0] - hp[0])
            r = (hi[0] - lo[0]) / 2
            out[L] = dict(kind="leg", piv=tuple(hp), mid=mid, end=end, band=0.14, axis=(0.0, 0.0, -1.0),
                          tip=(0.0, 0.02, lo[2] - hp[2]),
                          heel=(0.0, 0.02 - HEEL_BACK * hp[2], lo[2] - hp[2]),
                          toe=(0.0, 0.02 + TOE_FWD * hp[2], lo[2] - hp[2]),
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
