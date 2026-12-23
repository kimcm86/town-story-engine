"""Friend heights (CEO 2026-12-22: "a moderate difference only"). Opt-in: "heights": true at the top of plan.json.

The ONE table of body sizes is SIZES below. A size scales the whole friend uniformly about the ground (the root
is at the feet): looks and proportions stay, only the size changes. Everything else reads the size from the
actor (`a.size`) or from its avatar name (`anim.sized(name, size)`: `anim.body_shape` then returns the scaled
part boxes, so leg length, ground contact, seats and the swing all follow by themselves).

    size_of(avatar)                 1.12 for tali ... 0.90 for pipo, 1.0 for anybody not in the table
    eye(a, t)                       world point of the middle of the head (standing height) for looks
    look_at(a, b, t)                (head turn, head nod) deg so that a looks at b's head (eye level differs)
    fist_raise(avatar, z, size)     arm "raise" deg that puts the hanging fist at height z (a rope knot)
    under_spots(holder, prop)       umbrella `under_spots` moved with the holder's size
    python3 bounce/core/heights.py [names]      prints the table, head tops, fist heights, rope and umbrella values

What follows the size, and where:
    core/anim.py            body_shape (boxes, pivots, leg length), Actor.bounds (check, cameras), bake "sizes"
    render/blender_render   root scale; held props keep their own size and stay on the fist
    moves/flow.py           run bounce and leap height; stride locks to the ground for any leg length
    moves/kidjump.py, plan_story jump / hop / splash: jump height x size
    moves/swing.py          seat point, hands on the ropes, rope distance from the scaled head
    tools/plan_story.py     kids camera "part" boxes, "look" with "to", "grab" (fist to a rope height)
Seats (chairs, sled, swing, floor) need nothing: the lowest body point is put on the seat whatever the size.
"""
import json
import math
import os

SIZES = dict(tali=1.12, bomi=1.08, mellow=1.05, moko=1.03, tavi=1.03, miso=1.0, somi=1.0, nubi=0.98, lolo=0.97,
             duru=0.97, sori=0.95, wobi=0.95, pado=0.94, tori=0.92, pipo=0.90)

_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = {}


def size_of(avatar):
    """Body size x for plan "heights". A friend with an own body type (own hips / shoulders in avatar.json:
    joints.own_frame) carries its height in the model itself: 1.0, whatever the table says."""
    import joints
    if joints.own_frame(joints.avatar_data(avatar)):
        return 1.0
    return float(SIZES.get(str(avatar), 1.0))


def _data(avatar):
    k = str(avatar)
    if k not in _DATA:
        import joints
        _DATA[k] = joints.avatar_data(k)
    return _DATA[k]


def head_box(avatar, size=None):
    """(lo, hi) of the head box in root space (feet at 0) at this size; the block head for other avatars."""
    s = size_of(avatar) if size is None else size
    d = _data(avatar)
    if d.get("style") == "kids3d" and d.get("boxes"):
        lo, hi = d["boxes"]["Head"]
        return [v * s for v in lo], [v * s for v in hi]
    return [-0.6 * s, -0.6 * s, 3.9 * s], [0.6 * s, 0.6 * s, 5.1 * s]


def eye_z(avatar, size=None):
    """Eye level of the standing friend: the middle of the head box, but never higher than 0.36 x the head width
    above its bottom (long ears and horns make the box tall, the eyes stay low)."""
    lo, hi = head_box(avatar, size)
    return lo[2] + min(0.5 * (hi[2] - lo[2]), 0.36 * (hi[0] - lo[0]))


def eye(a, t):
    """Middle of the standing friend's head (world): where another friend looks."""
    return a.value("root.x", t), a.value("root.y", t), eye_z(a.avatar, getattr(a, "size", 1.0))


def look_at(a, b, t, max_turn=70.0, max_nod=28.0):
    """(turn, nod) deg of a's head so that it looks at b's head at t: turn + = to its own left, nod + = down.
    A tall friend looks down at a small one and the small one looks up."""
    ax, ay, az = eye(a, t)
    bx, by, bz = eye(b, t)
    d = math.hypot(bx - ax, by - ay)
    hd = math.degrees(math.atan2(-(bx - ax), (by - ay))) if d > 1e-6 else a.value("root.yaw", t)
    turn = (hd - a.value("root.yaw", t) + 180.0) % 360.0 - 180.0
    nod = -math.degrees(math.atan2(bz - az, max(d, 0.5)))
    return max(-max_turn, min(max_turn, turn)), max(-max_nod, min(max_nod, nod))


def _fist(avatar, raise_deg, size):
    """(x outward, z above the ground) of the right fist with the arm `raise_deg` out to the side."""
    d = _data(avatar)
    pv = d.get("pivots", {}).get("Right Arm", (1.0, 0.0, 3.5))
    f = d.get("fist") or (pv[0] + 0.5, pv[1], pv[2] - 1.5)
    fx, fz = f[0] - pv[0], f[2] - pv[2]
    c, s_ = math.cos(math.radians(raise_deg)), math.sin(math.radians(raise_deg))
    return size * (pv[0] + fx * c - fz * s_), size * (pv[2] + fx * s_ + fz * c)


def fist_raise(avatar, z, size=None):
    """Arm "raise" (deg, 0-80) that puts the fist at height z: the sled rope knot (1.19) for a friend of any size
    (22 deg at size 1.0, less for a tall friend, more for a small one). -> (raise, fist x from the body middle)."""
    s = size_of(avatar) if size is None else size
    lo, hi = 0.0, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if _fist(avatar, mid, s)[1] < z:
            lo = mid
        else:
            hi = mid
    r = (lo + hi) / 2
    return r, _fist(avatar, r, s)[0]


def under_spots(holder, prop="umbrella", size=None):
    """The prop's `under_spots` (dx, dy in the holder's frame) for a holder of this size: the canopy hangs from
    the holder's fist, so it moves out with a bigger holder (about 1.1 studs to the side and 1.0 ahead x size)."""
    import propinfo
    s = size_of(holder) if size is None else size
    return [(round(dx + 1.1 * (s - 1.0), 2), round(dy + 1.0 * (s - 1.0), 2))
            for dx, dy in propinfo.PROPS[prop].get("under_spots", ())]


if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or sorted(SIZES, key=lambda n: -SIZES[n])
    print("%-8s %5s %8s %9s %11s %s" % ("friend", "size", "head top", "eye level", "rope raise", "umbrella spots (holder)"))
    for n in names:
        s = size_of(n)
        lo, hi = head_box(n, s)
        r, fx = fist_raise(n, 1.19, s)
        print("%-8s %5.2f %8.2f %9.2f %8.1f deg %s" % (n, s, hi[2], eye_z(n, s), r, under_spots(n, size=s)))
