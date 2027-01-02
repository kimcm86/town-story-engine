"""New Year special: the clock, its ice and glow, the winding key, the fireworks and the letters in the sky.
A beat with the key "newyear" gets data["newyear"] in its bake; the set "new_year_square" draws it. Nothing here runs for other films.

"newyear": times are seconds of the shot; "keys" = [[t, value], ...], straight between the keys (a single number = the whole shot).
  hands      where the big hand stands, in notches before twelve (-3, -2, -1, 0 = twelve; one notch = 15 degrees). A number, or TICKS
             [[0, -3], [0.9, -2], [1.9, -1]]: at each later time the hand JUMPS there in 0.08 s, a little too far, and settles in 0.35 s
  tremble    degrees the big hand shivers to both sides (1 a little, 4 clearly), keys: [[2.0, 0], [2.1, 4], [3.0, 0]]
  ice        0 = none (default) ... 1 = hands and rim thick with ice; keys from the moment the hand sticks; melting goes back to 0 (icicles one after the other)
  glow       0 = the plain clock ... 1 = the whole clock glows warm and lights the friends near it
  key        degrees the winding key is turned (+ = counter-clockwise from above)
  drops      [[t, x, z], ...]  one drop of water that lets go at t from the front of the clock (x = right of the picture, z = height) and falls
  fireworks  [{"t", "at": [x, y, z], "r": 4.0, "color": 0..4, "seed": 1, "kind": "round" | "heart" | "star"}, ...]  glowing streaks with slow trails, 3 s each, their colour falls on snow and faces; x is a place in the set (right of the picture = -x)
  title      {"lines": ["HAPPY", "NEW YEAR", "2027"], "t": 0.3, "at": [x, y, z], "h": 3.0, "until": 99}  big soft letters with snow on top; "at" = the middle
             of the block, h = height of a letter; they pop up one after the other and stay to the last picture. Another year = another last line
  hearts     [{"t", "from": [x, y, z], "to": [x, y, z], "size": 0.5, "dur": 1.6}, ...]  a small soft heart that flies off in a curve (Lolo's blown kiss)
  lumps      [[t, x, y, z0, z1], ...]  a soft lump of snow lets go at t, falls from height z0 to z1 (the top of a head) and breaks into a few soft crumbs
  winks      [[t, x, y, z], ...]  a tiny star twinkles for half a second at that place (Miso's wink)"""
import math


def _at(keys, t):
    if not isinstance(keys, (list, tuple)):
        return float(keys)
    if t <= keys[0][0]:
        return float(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            return a[1] + (b[1] - a[1]) * (t - a[0]) / max(1e-6, b[0] - a[0])
    return float(keys[-1][1])


JUMP, OVER, RING, DIE = 0.08, 0.30, 5.0, 9.0      # seconds of a jump; how far too far (notches); swings a second and how fast they die


def ticks(keys, t):
    if not isinstance(keys, (list, tuple)):
        return float(keys)
    v = float(keys[0][1])
    for t0, to in keys[1:]:
        if t < t0:
            break
        if t < t0 + JUMP:
            u = (t - t0) / JUMP
            return v + (to - v) * u * (1 + OVER * u)
        s = t - t0 - JUMP
        way, v = (1 if to > v else -1), float(to)
        last = way * OVER * math.exp(-DIE * s) * math.cos(2 * math.pi * RING * s)
        v, rest = v, last
        if all(t < q[0] for q in keys[1:] if q[0] > t0):
            return v + rest
    return v


DEFAULT = dict(ice=0.0, glow=0.0, key=35.0)


def stage(cfg, S, actors=None, at=None):
    old = S.bake

    def bake(fps=30):
        data, fr = old(fps), []
        for i in range(len(data["frames"])):
            t = i / fps
            f = {k: round(_at(cfg.get(k, d), t), 4) for k, d in DEFAULT.items()}
            a = _at(cfg.get("tremble", 0.0), t)
            f["hand"] = round(ticks(cfg.get("hands", -1.0), t) * 15.0 + a * (0.7 * math.sin(2 * math.pi * 8.3 * t) + 0.3 * math.sin(2 * math.pi * 5.1 * t + 1)), 3)
            fr.append(f)
        data["newyear"] = dict({k: cfg[k] for k in ("drops", "fireworks", "title", "hearts", "lumps", "winks", "cheap") if k in cfg}, frames=fr)
        data.setdefault("slim_shadow", "moko:0.05,tavi:0.05")
        return data
    S.bake = bake
