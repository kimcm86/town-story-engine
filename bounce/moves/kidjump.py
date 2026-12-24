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


def splash_jump(a, t, height=2.2, scene=None, to=None, splash=True, spread=1.0, open=14.0, fwd=0.0, gain=1.0):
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

    import flow as _FLW
    jn = _FLW.jointed(a)

    @a.layer
    def _jump(actor, tt):
        out = _jump0(actor, tt)
        if not out or not jn:
            return out
        if tt < t_up:                                    # knees and elbows: the legs load, tuck and take the landing
            u = (tt - t) / CROUCH                        # (audit 2026-12-22: the crouch half as deep, the neck
            k = _smooth(u / 0.55) * (1 - 0.35 * _smooth((u - 0.8) / 0.2))      # stays in sight: knees do the work)
            out.update({"root.squash": 0.08 * k, "torso.pitch": 8 * k, "head.nod": 3 * k, "arms.swing": -30 * k,
                        "arms.raise": open * k})
            return _FLW.elbows(36 * k, out=_FLW.crouch(26 * k, out))
        if tt < t_land:
            u = (tt - t_up) / air
            up = min(1.0, u / 0.12)
            dn = _smooth((u - 0.72) / 0.28)
            k0 = 0.65 * (1 - up)
            out["root.squash"] = 0.08 * k0 + (out["root.squash"] - 0.2 * k0)
            out["torso.pitch"] = 8 * k0 - 4 * up * (1 - dn) + 4 * dn
            out["head.nod"] = 3 * k0 - 3 * up * (1 - dn)       # (the face stays in view: no head thrown back)
            # arms out to the sides and up with bent elbows (a "W"), never straight up against the neck
            out["arms.swing"] = -30 * k0 + (24 + fwd) * up * (1 - 0.4 * dn)     # fwd: a row of friends throws the arms forward, not out
            out["arms.raise"] = open + 62 * spread * up * (1 - 0.35 * dn)     # (below the shoulder: clear of ears and gills)
            out["lleg.knee"] = 52 * (1 - up) + 66 * up * (1 - dn) + 14 * dn
            out["rleg.knee"] = 52 * (1 - up) + 40 * up * (1 - dn) + 14 * dn
            out["lleg.foot"] = out["rleg.foot"] = 26 * up * (1 - dn)
            out["lleg.swing"] = out["lleg.swing"] * (1 - dn) + out["torso.pitch"] * dn     # both feet come down
            out["rleg.swing"] = out["rleg.swing"] * (1 - dn) + out["torso.pitch"] * dn     # together, under the body
            out["legs.raise"] = out.get("legs.raise", 0.0) * (1 - dn)
            return _FLW.elbows(36 * (1 - up) + 58 * up * (1 - 0.3 * dn), out=out)
        us = tt - t_land                                 # landing on both feet: the knees give, lowest 2 frames
        w = _smooth(us / 0.083) * (1 - _smooth((us - 0.083) / 0.375))     # after the contact, up again in 9 frames
        u = us / 0.6
        e = (1 - _smooth(u / 0.7))
        out.update({"root.squash": 0.12 * w, "torso.pitch": 6 * w, "head.nod": 3 * w,
                    "lleg.swing": 6 * w, "rleg.swing": 6 * w,           # legs under the body: soles flat
                    "arms.swing": (14 + 0.6 * fwd) * e, "arms.raise": open + 40 * spread * e * math.exp(-4.0 * u) + 8 * w * open / 14.0})   # arms come down with the body
        return _FLW.elbows(40 * e, out=_FLW.crouch(26 * w, out))

    def _jump0(actor, tt):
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
            scene.effect(t_land, "sfx", name="splash", gain=gain)     # plan "gain": a far, small splash is quieter
    return t_land
