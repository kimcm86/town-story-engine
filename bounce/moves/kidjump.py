"""KIDS JUMPS (2026-12-22): one smooth additive layer per jump, with real squash and stretch.

    splash_jump(a, t, height=2.2, scene=None, to=None, splash=True) -> landing time
        puddle jump on the spot (or to a point): t..t+0.3 anticipation crouch (squash, arms back, head down),
        take-off stretch with the arms thrown up, legs tucked apart in the air, landing squash that wobbles out
        over 0.45 s with the arms flung wide. `t` is when the crouch starts; the landing is the return value.

The run-up leap (sandbox) is a "leap" leg of a smooth trip: moves/flow.py.
Everything is additive on top of the friend's pose and fades in and out, so it can follow a walk, a look or a
wave without a pop. Height uses root.z ("lowest point" height), so the feet really leave the ground.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402

G_AIR = 45.0
CROUCH = 0.30


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def air_time(height):
    return 2 * math.sqrt(2 * height / G_AIR)


def splash_jump(a, t, height=2.2, scene=None, to=None, splash=True):
    height *= getattr(a, "size", 1.0)                    # plan "heights": a bigger friend jumps a little higher
    air = air_time(height)
    t_up = t + CROUCH
    t_land = t_up + air
    if to is not None:                                   # travel only while in the air
        a.hold(t_up, ["root.x", "root.y"])
        a.ch["root.x"].key(t_land, to[0], "linear")
        a.ch["root.y"].key(t_land, to[1], "linear")
    a.event(t_up, "takeoff")
    a.event(t_land, "land", heavy=1.0)

    @a.layer
    def _jump(actor, tt):
        if tt <= t or tt >= t_land + 0.6:
            return {}
        if tt < t_up:                                    # crouch: down fast, hold a beat, start to spring
            u = (tt - t) / CROUCH
            k = _smooth(u / 0.55) * (1 - 0.35 * _smooth((u - 0.8) / 0.2))
            return {"root.squash": 0.2 * k, "torso.pitch": 16 * k, "head.nod": 14 * k, "arms.swing": -38 * k,
                    "arms.raise": 10 * k}
        if tt < t_land:
            u = (tt - t_up) / air
            z = height * 4 * u * (1 - u)
            up = min(1.0, u / 0.12)                      # throw
            dn = _smooth((u - 0.72) / 0.28)              # reach for the ground
            k0 = 0.65 * (1 - up)                         # leftover crouch
            st = math.sin(math.pi * min(1.0, u / 0.45)) * (1 - u)
            return {"root.z": z, "root.squash": 0.2 * k0 - 0.13 * st + 0.04 * math.sin(math.pi * u) * (u > 0.4),
                    "torso.pitch": 16 * k0 - 7 * up * (1 - dn) + 6 * dn, "head.nod": 14 * k0 - 12 * up * (1 - dn),
                    "arms.swing": -38 * k0 + 150 * up * (1 - 0.45 * dn), "arms.raise": 10 + 22 * up,
                    "lleg.swing": 26 * up * (1 - dn), "rleg.swing": -18 * up * (1 - dn),
                    "legs.raise": 12 * up * (1 - dn)}
        u = (tt - t_land) / 0.6                          # landing: deep squash, one wobble, arms flung wide
        w = math.exp(-3.2 * u) * math.cos(6.5 * u) * (1 - u) * _smooth(u / 0.05)   # soft: reads for 4-5 frames
        e = (1 - _smooth(u / 0.7))
        return {"root.squash": 0.24 * w, "torso.pitch": 12 * w + 6 * e * 0, "head.nod": 10 * w,
                "arms.swing": 82 * e * math.exp(-3 * u), "arms.raise": 32 * e + 20 * w}

    if scene is not None:
        scene.effect(t_up, "sfx", name="whoosh", gain=0.3)
        if splash:
            x = to[0] if to is not None else a.value("root.x", t)
            y = to[1] if to is not None else a.value("root.y", t)
            scene.effect(t_land, "splash", pos=(x, y, 0.05), n=14, spread=2.6, height=2.4)
            scene.effect(t_land, "sfx", name="hit_soft_light", gain=0.7)
    return t_land
