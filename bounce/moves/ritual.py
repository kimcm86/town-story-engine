"""NOT USED (CEO, 2026-12-23: the one-two-three ritual is cancelled). The move is kept, not deleted.

The returning ritual of every kids film (CEO, 2026-12-23): "one" = a clear nod, "two" = crouch, "three" = hop.

count3(a, t1, t2, t3) is one move with no hand timing: give it the times of the three words (plan verb "count3"
reads them from the beat's words) and it is the same every time:

  one    the nod is at its lowest ON the word (down in 5-6 frames, stays 2-3, up in 6)
  two    the crouch is at its deepest ON the word and stays (this is the anticipation of the hop) until 2 frames
         before "three"
  three  the feet leave the ground ON the word; arms swing low and out to the side (never above the shoulder)
  after  a soft landing: knees give, lowest 2 frames after the contact, up again in 9 frames (24 fps); arms come
         down after that, ears and tails later still (blender/kids_joints.py)

Friends do it together: the three counts are on the same frame for everybody. Each keeps the SIZE of its own
style (OWN x flow.STYLES: hop height, crouch depth) and settles a little later after the landing.
"""
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402,F401

NOD = 30.0            # degrees, head down on "one" (the chin reaches the scarf); the body bows NOD_BODY with it
NOD_BODY = 9.0
CROUCH = 40.0         # degrees the thighs come forward on "two" (knees 80). The legs are a fifth of the body:
                      # knees alone lower the head 3 %, so the bow and the squash below do the rest
PITCH = 26.0          # degrees the body bows in the crouch (the chin comes up 18 against it: the face shows)
SQUASH = 0.15         # ... and the body squashes this much: together the head top comes down 21-22 % of the height
HOP = 1.15            # studs x the friend's size x the friend's bounce
LAND = 22.0           # degrees the knees give on the landing
G_AIR = 62.0          # studs / s2 (the kids jump)
STEP = 0.85           # s between the counts that reads and can be copied (0.5 still works: S24 of mellow_race2)
# each friend's own SIZE (hop, crouch) and how late the hands and the landing settle. The three counts themselves
# are on the same frame for everybody: a ritual done together (vice-president, 2026-12-23).
OWN = {"nubi": dict(hop=1.0), "moko": dict(hop=1.1, crouch=1.1, settle=0.06),
       "lolo": dict(hop=0.95, settle=0.1), "mellow": dict(hop=0.82, crouch=0.92, settle=0.15),
       "tali": dict(hop=1.05, settle=0.08), "pipo": dict(hop=0.9, settle=0.12)}


def _s(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def count3(a, t1, t2, t3, scene=None, offset=0.0, height=None, to=None, partner=None, faces=True):
    """NOT USED (CEO, 2026-12-23: no opening ritual like this). Kept, not deleted; do not put it in a plan.
    The one-two-three ritual for friend a; t1, t2, t3 = the times of the three words. offset: seconds this
    friend is late (0: together). to: (x, y) to land on (a hop across something). partner: the friend (name) they
    glance at before "one"; from 0.6 s before "one" to the end they look at the camera. faces: closed smile -> pleased -> wide eyes, mouth shut -> open
    laugh on "three". Returns (take-off time, landing time)."""
    import flow as _FLW
    st = _FLW.STYLES.get(a.name, {})
    size = getattr(a, "size", 1.0)
    own = OWN.get(a.name, {})
    d = offset or 0.0
    t1, t2, t3 = t1 + d, t2 + d, t3 + d
    h = (HOP * st.get("bounce", 1.0) * own.get("hop", 1.0) if height is None else height) * size
    air = 2 * math.sqrt(2 * h / G_AIR)
    th2 = CROUCH * min(1.15, st.get("sink", 1.0) * own.get("crouch", 1.0))
    late = own.get("settle", 0.0)
    t_land = t3 + air
    t_rel = t3 - 0.085                                   # the crouch lets go 2 frames before the take-off
    dn2 = min(0.25, max(0.12, (t2 - t1) * 0.4))          # time to sink into the crouch
    if to is not None:
        a.hold(t3, ["root.x", "root.y"])
        a.ch["root.x"].key(t_land, to[0], "linear")
        a.ch["root.y"].key(t_land, to[1], "linear")
    a.event(t3, "takeoff", small=True)
    a.event(t_land, "land", heavy=0.6)
    jn = _FLW.jointed(a)

    @a.layer
    def _count3(actor, tt):
        if tt <= t1 - 0.3 or tt >= t_land + 1.2:
            return {}
        out = {}
        # one: the nod. Down in 5-6 frames, stays 2-3 frames ON the word, up in 6
        n = _s((tt - (t1 - 0.23)) / 0.23) * (1 - _s((tt - (t1 + 0.1)) / 0.25))
        # two: the crouch, at its lowest ON the word and held: the anticipation of the hop
        c = _s((tt - (t2 - dn2)) / dn2) * (1 - _s((tt - t_rel) / 0.085))
        if tt >= t3:
            c = 0.0
        # three: in the air
        z = fly = 0.0
        if t3 <= tt < t_land:
            u = (tt - t3) / air
            z = h * 4 * u * (1 - u)
            fly = math.sin(math.pi * u) ** 0.7
        # landing on both feet: lowest 2 frames after the contact, up again in 9
        ld = 0.0
        if tt >= t_land:
            u = tt - t_land
            ld = _s(u / 0.083) * (1 - _s((u - 0.083) / 0.375))
        wide = 0.0                                                  # arms: wide in the air, down after the body
        if t3 <= tt < t_land:
            wide = _s((tt - t3) / 0.12)
        elif tt >= t_land:
            wide = 1 - _s((tt - t_land - 0.1 - late) / 0.45)
        out["root.z"] = z
        out["root.squash"] = SQUASH * min(1.1, th2 / CROUCH) * c - 0.07 * fly + 0.10 * ld
        out["torso.pitch"] = NOD_BODY * n + PITCH * c - 4.0 * fly + 7.0 * ld
        out["head.nod"] = NOD * n - 18.0 * c - 4.0 * fly + 3.0 * ld          # crouch: chin up, the face stays in view
        out["arms.swing"] = 6.0 * n - 42.0 * c + 6.0 * wide                # two: back; three: out to the sides
        out["arms.raise"] = 20.0 * c + 42.0 * wide                         # (below the shoulder, under the ears)
        out["legs.raise"] = 9.0 * c + 5.0 * ld                             # knees apart
        out["lleg.swing"] = out["rleg.swing"] = out["torso.pitch"]         # the legs stay under the body (R6: the
                                                                           # torso is the root), soles on the floor
        if jn:
            out["lleg.knee"] = out["rleg.knee"] = 30.0 * fly
            out["lleg.foot"] = out["rleg.foot"] = 22.0 * fly
            _FLW.elbows(34.0 * c + 46.0 * wide, out=out)
            _FLW.crouch(th2 * c + LAND * ld, out)
        else:
            out["root.z"] -= 0.9 * size * (c + 0.5 * ld)
        return out

    if faces or partner is not None:
        import acting as _AC
        act = _AC.get(a)
        if partner is not None:                                     # a short glance at the friend, then both
            act.look(max(0.0, t1 - 1.0), partner, head=0.5, body=0.0, until=t1 - 0.7)      # look at the child who
            act.look(t1 - 0.7, "camera")                                                   # copies them, to the end
        if faces:
            a.face(max(0.0, t1 - 0.9), "neutral")                   # closed smile
            act.stage(t1 - 0.12, "proud", lid=0.0, brow=0.03, mouth=0.05)          # one: pleased, mouth shut
            act.stage(t2 - 0.15, "wide", lid=0.0, brow=0.03, mouth=0.05)           # two: big eyes, holding it in
            act.stage(t3 - 0.04, "joy_open", lid=0.0, brow=0.02, mouth=0.02, d=(0.08, 0.1, 0.1))   # three!
            act.stage(t_land + 0.55, "grin_open", lid=0.0, brow=0.05, mouth=0.1)
            act.no_blink.append((t2 - 0.3, t_land + 0.3))
    if scene is not None and not getattr(scene, "_count3_snd", False):
        scene._count3_snd = True                                    # three rising notes, once for the group
        scene.effect(t1 - d, "sfx", name="count1", gain=0.55)
        scene.effect(t2 - d, "sfx", name="count2", gain=0.55)
        scene.effect(t3 - d, "sfx", name="count3", gain=0.6)
    if scene is not None:
        scene.effect(t_land, "sfx", name="hit_soft_light", gain=0.4)
    return t3, t_land
