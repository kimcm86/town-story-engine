"""Film 6 "The Sparkly Footprints": prints that light up, tree lights, Wobi's bag, falling sparkles.
A beat with the key "sparkly" gets data["sparkly"] in its bake; render/setlib/sparkly_snow.py draws it. Nothing here runs for other films.

"sparkly": times are seconds of the shot; every "keys" list is [[t, value ...], ...], straight between the keys.
  evening   true = pink evening (the beat needs the look too)
  prints    {group: [print, ...]} as made by core/sparkly.py; lit {group: {"all": keys, "3": keys}} 0..1 (-1 = not pressed yet: clean snow), one print's own keys win
  dent      [[t, "flat" | "dent" | ""], ...]   what the print marked "dent" looks like from t on
  rings     [keys x 4]  the tree's lights from the lowest ring up; tree, branch, wood: false hides them
  bag       {"swing": [[t, forward, sideways], ...], "turn": [[t, degrees], ...], "lift": [[t, studs], ...]}  (only when Wobi is there)
  drip      [[from, until], ...]   sparkles run out of the hole  star      [{"from", "until", "at": [x, y, z], "land": t}]   the one sparkle on Lolo's forehead, a twinkling star with four points; "at": it falls from there and lands at t; "size": bigger (wide shots)
  sole_gold true: a soft gold shimmer with a few twinkling stars on Wobi's soles, toes too (13);  leaves {"balls": [[x, y, z, r], ...], "until": picture}: the tree's leaves before him, only his feet stick out (13)
  fall      [{"keys": [[t, x, y, z, r], ...]}]   single sparkles on their way
  burst     [[t, x, y, z, n, width], ...]   a pinch of glitter thrown up;  rain [[from, until, n], ...]  slow warm rain in front of the tree
  patch     {"at": [x, y], "keys": [[t, radius], ...]}   a flat pool of light on the snow
  cloth     {...}   the bag's cloth right before the lens, with its hole (shot 16)
  brows     [[t, 0..1], ...]   Tavi's curious brow
  soft      {friend: [[t, 0..1], ...]}   brows up, inner ends highest: open and curious also when the head is low
  one_brow  {friend: [[t, -1..1], ...]}   one brow higher than the other on top of his face, + his right, - his left: curious, wondering
  brow_z    {friend: studs}   brows higher (+) or lower (-) for the whole shot (23: nothing sticks out over heads seen from behind);  clean_eyes 0.014: the skin ring round the eyes lies that many studs over the face (else 0.006): the face no longer pokes through it as thin pale arcs under Lolo's eyes (her near shots)
  flow      {"at": [x, y, z], "keys": [[from, until], ...]}   a dense stream from the hole onto one place
  glitter   [{"at": [x, y], "r": [rx, ry], "az": deg, "n": 60, "keys": [[t, 0..1], ...]}]   many separate points lying on the snow, they come one by one ("in": 0.5 leaves the middle free)
  branch_side -1: the branch grows to the other side;  tree_shift [x, y]: the whole tree moved a little (24, seen from above: its uneven crown sits in the middle of the petals);  hole_r: radius of the bag's hole;  moko_skin ["armpit", "tail"]: small repairs of Moko's skin (sparkly_snow.py _moko_repairs);  hide_tail true: Wobi's tail tucked in (seen from below it hung between his legs)"""
import math
import random


def _at(keys, t, step=False):
    if not keys:
        return None
    k = [q for q in keys if q[0] <= t + 1e-6]
    if not k:
        return keys[0][1:]
    i = len(k) - 1
    if step or i + 1 >= len(keys):
        return keys[i][1:]
    a, b = keys[i], keys[i + 1]
    u = (t - a[0]) / max(1e-6, b[0] - a[0])
    return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]


def _bursts(cfg, t, out):
    for j, (t0, x, y, z, n, w) in enumerate(cfg.get("burst", [])):
        rnd = random.Random(1000 * j + 7)
        for _ in range(int(n)):
            a, v, up, life, late, r = rnd.uniform(0, 6.283), rnd.uniform(0.3, 1.0), rnd.uniform(1.6, 3.4), rnd.uniform(0.42, 0.75), rnd.uniform(0, 0.05), rnd.uniform(0.022, 0.042)
            u = (t - t0 - late) / life
            if 0 <= u <= 1:
                s = u * life
                out.append([x + math.cos(a) * v * w * s / life, y + math.sin(a) * v * w * s / life, max(0.03, z + up * s - 4.6 * s * s), r * min(1, 6 * u) * (1 - u) ** 0.5])


def _rain(cfg, T, t, out):
    for t0, t1, n in cfg.get("rain", []):
        for i in range(int(n)):
            rnd = random.Random(31 * i + 5)
            per, x, y, r = rnd.uniform(2.6, 3.8), rnd.uniform(-5.5, 5.5), rnd.uniform(3.9, 7.0), rnd.uniform(0.045, 0.085)
            born = t0 + rnd.uniform(-0.1, 1.0) * max(0.2, t1 - t0)
            u = (t - born) / per
            if 0 <= u < 1:
                z = 17.0 * (1 - u)
                if z > 0.05:
                    out.append([x + 0.25 * math.sin(3 * t + i), y, z, r])


def _glitter(g, t):
    """separate points on the snow, thick in the middle and thin outside, without an edge"""
    rnd, out, n = random.Random(g.get("seed", 3)), [], int(g.get("n", 60))
    a0 = math.radians(g.get("az", 0))
    have, lain = _at(g["keys"], t)[0] * n, []
    for i in range(n):
        for _ in range(40):                                  # never so near that two points melt into one
            a, r, s = rnd.uniform(0, 6.283), g.get("in", 0.0) + (1 - g.get("in", 0.0)) * rnd.uniform(0.12, 1.0) ** 0.8, rnd.uniform(0.022, 0.052)
            u, v = g["r"][0] * r * math.cos(a), g["r"][1] * r * math.sin(a)
            if all(math.hypot(u - p, v - q) > 0.05 + s + z for p, q, z in lain):
                break
        lain.append((u, v, s))
        k = min(1.0, max(0.0, have - i))
        if k > 0:
            out.append([g["at"][0] - math.cos(a0) * u - math.sin(a0) * v, g["at"][1] - math.sin(a0) * u + math.cos(a0) * v, 0.03, s * k * (0.8 + 0.2 * math.sin(9 * t + i))])
    return out


def stage(cfg, S, actors, at):
    old, T0 = S.bake, S.abs0
    const = {k: cfg[k] for k in ("evening", "prints", "tree", "branch", "wood", "heaps", "org", "az", "cloth", "sky", "no_spots", "branch_side", "hole_r", "hide_tail", "tree_shift", "sole_gold", "leaves", "brow_z", "moko_skin") if k in cfg}

    def bake(fps=30):
        data, frames = old(fps), []
        r4 = lambda v: [round(float(x), 4) for x in v]      # noqa: E731
        for i in range(len(data["frames"])):
            t = i / fps
            f = {"lit": {}}
            for g, ps in cfg.get("prints", {}).items():
                k = cfg.get("lit", {}).get(g, {})
                every = _at(k.get("all", [[0, 1.0]]), t)[0]
                f["lit"][g] = [round(_at(k[str(q)], t)[0] if str(q) in k else every, 3) for q in range(len(ps))]
            if "dent" in cfg:
                f["dent"] = _at(cfg["dent"], t, True)[0] or None
            f["lights"] = [q for q, k in enumerate(cfg.get("rings", [])) if _at(k, t)[0] > 0.05]
            f["ring"] = r4(_at(k, t)[0] for k in cfg.get("rings", []))
            b = cfg.get("bag")
            f["bag"] = b is not None
            if b is not None:
                f["swing"] = r4(_at(b.get("swing", [[0, 0, 0]]), t))
                f["bagturn"] = round(_at(b.get("turn", [[0, 0]]), t)[0], 2)
                f["baglift"] = round(_at(b.get("lift", [[0, 0]]), t)[0], 4)
            out = []
            _bursts(cfg, t, out)
            _rain(cfg, T0, t, out)
            for d in cfg.get("fall", []):
                if d["keys"][0][0] <= t <= d["keys"][-1][0]:
                    out.append(_at(d["keys"], t))
            f["bits"] = [r4(q) for q in out]
            f["drip"] = next(([round(t - a, 4), round(t - e, 4)] for a, e in cfg.get("drip", []) if a <= t <= e + 0.6), None)
            f["nose"] = any(a <= t <= e for a, e in cfg.get("nose", []))
            if "star" in cfg:
                f["star"] = None
                for c in cfg["star"]:
                    if c["from"] <= t <= c["until"]:
                        u = min(1.0, max(0.0, (t - c["from"]) / max(1e-6, c.get("land", c["from"]) - c["from"]))) if c.get("at") else 1.0
                        pop = 1.0 + 0.9 * math.exp(-((t - c.get("land", -9)) / 0.07) ** 2)
                        f["star"] = r4([u, *(c.get("at") or (0, 0, 0)), c.get("size", 1.0) * pop * (0.80 + 0.20 * math.sin(11 * t)), 9 * math.sin(3.5 * t) + 160 * (1 - u)])
            if "soft" in cfg:
                f["soft"] = {n: round(_at(k, t)[0], 3) for n, k in cfg["soft"].items()}
            if "one_brow" in cfg:
                f["one_brow"] = {n: round(_at(k, t)[0], 3) for n, k in cfg["one_brow"].items()}
            if "flow" in cfg:
                f["flow"] = next(([round(t - a, 4), round(t - e, 4), *cfg["flow"]["at"]] for a, e in cfg["flow"]["keys"] if a <= t <= e + 0.8), None)
            if "glitter" in cfg:
                f["glit"] = [r4(q) for g in cfg["glitter"] for q in _glitter(g, t)]
            if "patch" in cfg:
                f["patch"] = r4([*cfg["patch"]["at"], _at(cfg["patch"]["keys"], t)[0]])
            f["brow"] = round(_at(cfg.get("brows", [[0, 0]]), t)[0], 3)
            frames.append(f)
        data["sparkly"] = dict(const, frames=frames)
        data["slim_shadow"] = "moko:0.05,tavi:0.05"          # no faint dotted lines under Moko's eyes and round Tavi's lids (the switch film 5 made)
        if cfg.get("clean_eyes"):
            data["rim_low"] = cfg["clean_eyes"]
        return data
    S.bake = bake
