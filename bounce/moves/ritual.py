"""The returning ritual of every kids film (CEO, 2026-12-23): "one" = a clear nod, "two" = crouch, "three" = hop.

count3(a, t1, t2, t3) is one move with no hand timing: give it the times of the three words (plan verb "count3"
reads them from the beat's words) and it is the same every time:

  one    the nod is at its lowest ON the word (down in 3 frames, up in 5)
  two    the crouch is at its deepest ON the word and stays (this is the anticipation of the hop) until 2 frames
         before "three"
  three  the feet leave the ground ON the word; arms swing low and out to the side (never above the shoulder)
  after  a soft landing: knees give, lowest 2 frames after the contact, up again in 9 frames (24 fps); arms come
         down after that, ears and tails later still (blender/kids_joints.py)

Friends do it together but not in unison: each one is `offset` seconds late (OWN, 0-0.15 s), and each keeps
the size of its own style (OWN x flow.STYLES: bounce = hop height, sink = crouch depth).
"""
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402,F401

NOD = 17.0            # degrees, head down on "one"
CROUCH = 24.0         # degrees the knees give on "two" (x the friend's sink)
HOP = 1.0             # studs x the friend's size x the friend's bounce
LAND = 20.0           # degrees the knees give on the landing
G_AIR = 62.0          # studs / s2 (the kids jump)
OFFSETS = (0.05, 0.1, 0.15)
# each friend's own way: late = seconds behind the word, hop / crouch = size of the move (x flow.STYLES)
OWN = {"nubi": dict(late=0.0, hop=1.0), "moko": dict(late=0.06, hop=1.1, crouch=1.15),
       "lolo": dict(late=0.1, hop=0.9), "mellow": dict(late=0.15, hop=0.7, crouch=0.85),
       "tali": dict(late=0.08, hop=1.05), "pipo": dict(late=0.12, hop=0.9)}


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def offset_of(name):
    """The friend's own small delay (s): always the same for the same friend."""
    if name in OWN:
        return OWN[name]["late"]
    return OFFSETS[zlib.crc32(name.encode()) % len(OFFSETS)]


def count3(a, t1, t2, t3, scene=None, offset=None, height=None, to=None):
    """The one-two-three ritual for friend a; t1, t2, t3 = the times of the three words. offset: seconds this
    friend is late (None = the friend's own, offset_of). to: (x, y) to land on (a hop across something).
    Returns (take-off time, landing time)."""
    import flow as _FLW
    st = _FLW.STYLES.get(a.name, {})
    size = getattr(a, "size", 1.0)
    d = offset_of(a.name) if offset is None else offset
    t1, t2, t3 = t1 + d, t2 + d, t3 + d
    own = OWN.get(a.name, {})
    h = (HOP * st.get("bounce", 1.0) * own.get("hop", 1.0) if height is None else height) * size
    air = 2 * math.sqrt(2 * h / G_AIR)
    th2 = CROUCH * min(1.3, st.get("sink", 1.0) * own.get("crouch", 1.0))
    t_land = t3 + air
    t_rel = t3 - 0.085                                   # the crouch lets go 2 frames before the take-off
    if to is not None:
        a.hold(t3, ["root.x", "root.y"])
        a.ch["root.x"].key(t_land, to[0], "linear")
        a.ch["root.y"].key(t_land, to[1], "linear")
    a.event(t3, "takeoff", small=True)
    a.event(t_land, "land", heavy=0.6)
    jn = _FLW.jointed(a)

    @a.layer
    def _count3(actor, tt):
        if tt <= t1 - 0.2 or tt >= t_land + 1.0:
            return {}
        out = {}
        # one: the nod
        n = _s((tt - (t1 - 0.125)) / 0.125) * (1 - _s((tt - t1) / 0.21))
        if n > 0:
            out.update({"head.nod": NOD * n, "torso.pitch": 3.0 * n})
        # two: the crouch, held as the anticipation of the hop
        c = _s((tt - (t2 - 0.21)) / 0.21) * (1 - _s((tt - t_rel) / 0.085))
        if tt >= t3:
            c = 0.0
        # three: in the air
        z = fly = 0.0
        if t3 <= tt < t_land:
            u = (tt - t3) / air
            z = h * 4 * u * (1 - u)
            fly = math.sin(math.pi * u) ** 0.7
        # landing: lowest 2 frames after the contact, up again in 9
        ld = 0.0
        if tt >= t_land:
            u = tt - t_land
            ld = _s(u / 0.083) * (1 - _s((u - 0.083) / 0.375))
        arms_late = 0.0                                             # arms: out in the air, down after the body
        if t3 <= tt < t_land:
            arms_late = _s((tt - t3) / 0.12)
        elif tt >= t_land:
            arms_late = 1 - _s((tt - t_land - 0.1) / 0.45)
        out["root.z"] = z
        out["root.squash"] = 0.07 * c - 0.06 * fly + 0.08 * ld
        out["torso.pitch"] = out.get("torso.pitch", 0.0) + 9.0 * c - 5.0 * fly + 6.0 * ld
        out["head.nod"] = out.get("head.nod", 0.0) + 4.0 * c - 8.0 * fly + 5.0 * ld
        out["arms.swing"] = -26.0 * c + 8.0 * arms_late            # back and low in the crouch
        out["arms.raise"] = 12.0 * c + 22.0 * arms_late            # out to the side, below the shoulder
        if jn:
            out["lleg.knee"] = out["rleg.knee"] = 34.0 * fly
            out["lleg.foot"] = out["rleg.foot"] = 22.0 * fly
            _FLW.elbows(22.0 * c + 30.0 * arms_late, out=out)
            _FLW.crouch(th2 * c + LAND * ld, out)
        else:
            out["root.z"] -= 0.3 * size * (c + 0.8 * ld)
        return out

    if scene is not None:
        scene.effect(t_land, "sfx", name="hit_soft_light", gain=0.45)
    return t3, t_land
