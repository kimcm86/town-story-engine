"""Film 7 "The Picnic Came by Boat!": what a shot moves beside the friends' own curves. A beat with the key "rainy" gets this.

Times are seconds of the shot, keys are [[t, value ...], ...] with a soft step between two keys.

"rainy": {
  "state": "dry" | "wet" | "running"                            the water (render/setlib/kids_meadow_rain.py); data["rainy"]["state"]
  "cheeks": {"pado": keys}                                      puffed cheeks 0..1
  "one_brow": {"tori": keys}                                    -2..2, one brow up: + his right, - his left
  "seated": ["mellow"]
  "clear": [[x, y, z], ...]                                     no streak of rain in front of these places (food)
  "nose_drop": {"mellow": [t, until]}, "palm_drops": [["tori", side, [t, t]]]
  "fruit": [{"who", "side": 1 right | -1 left | 0 both, "prop", "from", "until", "lift", "ahead", "tip"}]      a small thing in a hand; tip = degrees about its own x (minus = its upper side turns to the front)
  "pull": {"who", "until", "heave": [[t, lean, knees]], "loop": [x, y, z], "back": [t, seconds, studs]}              both hands on the basket's loop, feet nailed until two small steps back
  "corners": {"who": [[t, x, y, z]] , ...}  or  {"cloth": [x, y], "who": {"tori": 1, "mellow": -1}}      holds the flying blanket
}
The floor: on the porch a friend stands on the boards, beside it on the grass (rainstream.in_porch)."""
import math

import rainstream as R


def _at(ks, t):
    if t <= ks[0][0]:
        return list(ks[0][1:])
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            u = u * u * (3 - 2 * u)
            return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


def _place(a, t):
    """-> f(point of the friend in torso axes) = world point, and his pose"""
    import anim
    import sledplay
    w = a.world(t)
    p, (x, y, z) = w["pose"], w["loc"]
    T, th = anim._euler(w["eul"]["Torso"]), anim.body_shape(a.avatar)[2]
    return w, T, lambda v: sledplay._to_world(T, x, y, z + th * (1.0 - p.get("root.squash", 0.0)), w["yaw"], v)


def hand(a, side, t):
    """the middle of the hand as it is drawn, bent elbow and all (acting._hand_point knows only a straight arm)"""
    import anim
    w, T, out = _place(a, t)
    nm = "Right Arm" if side > 0 else "Left Arm"
    seg, hr = anim.limb_geo(a.avatar)[nm], anim.body_nums(a.avatar)["hand_r"]
    tip = seg["tip"]
    q = anim.limb_point(seg, (tip[0], tip[1], tip[2] + hr), (w.get("bend") or {}).get(nm, 0.0))
    v = anim._mv(anim.joint_matrix(nm, w["eul"][nm]), q)
    return out(tuple(anim.body_shape(a.avatar)[1][nm][0][i] + v[i] for i in range(3)))


def nose(a, t, at):
    """a place on the head: at = its place in the model (feet at 0, looking along +y)"""
    import anim
    w, T, out = _place(a, t)
    piv, th = anim.body_shape(a.avatar)[1]["Head"][0], anim.body_shape(a.avatar)[2]
    v = anim._mv(anim.joint_matrix("Head", w["eul"]["Head"]), tuple(at[i] - piv[i] - (th if i == 2 else 0.0) for i in range(3)))
    return out(tuple(piv[i] + v[i] for i in range(3)))


def hand_place(a, side, t, lift=0.05, ahead=0.0):
    """side 0 = between both hands"""
    q = [hand(a, s, t) for s in ((side,) if side else (-1, 1))]
    x, y, z = (sum(v) / len(q) for v in zip(*q))
    yw = a.world(t)["yaw"]
    return x - ahead * math.sin(yw), y + ahead * math.cos(yw), z + lift


NOSE = {"mellow": (0.0, 1.47, 3.42)}


def drops(cfg, actors, t):
    """[[x, y, z, radius, height : width]]: falls for 0.14 s, flattens as it lands, then sits there"""
    todo = [(lambda q, n=n: nose(actors[n], q, NOSE[n]), t0, t1, 0.11) for n, (t0, t1) in cfg.get("nose_drop", {}).items()]
    for n, sd, ts in cfg.get("palm_drops", ()):
        todo += [(lambda q, n=n, sd=sd, k=k: tuple(p + o for p, o in zip(hand(actors[n], sd, q), ((0.09, -0.08)[k % 2], 0.06 * (k % 2), 0.25))), q0, 99.0, 0.095) for k, q0 in enumerate(ts)]
    out = []
    for fn, t0, t1, r in todo:
        if not t0 - 0.16 <= t <= t1:
            continue
        x, y, z = fn(t)
        if t < t0:
            out.append([x, y, z + 9.0 * (t0 - t), r * 0.85, 1.5])
        else:
            u = t - t0
            k = 0.72 + 0.35 * math.exp(-9 * u) * -math.cos(38 * u)
            out.append([x, y, z + 0.5 * r * k, r * 1.1, k])
    return [[round(v, 4) for v in q] for q in out]


def step_back(a, t0, dur, far, leg=0.95):
    """two small real steps straight back: the body goes softly, one foot after the other leaves the ground, the other one stays where it is"""
    sm = lambda u: max(0.0, min(1.0, u)) ** 2 * (3 - 2 * max(0.0, min(1.0, u)))      # noqa: E731

    def walk(actor, t, p):
        u = (t - t0) / dur
        if u <= 0:
            return
        b, yw = far * sm(u), math.radians(p["root.yaw"])
        p["root.x"] += b * math.sin(yw)
        p["root.y"] -= b * math.cos(yw)
        for g, v in (("lleg", 2 * u), ("rleg", 2 * u - 1)):
            up = math.sin(math.pi * v) if 0 < v < 1 else 0.0
            p[g + ".swing"] += math.degrees(math.atan2(b - far * sm(v), leg)) + 16 * up
            p[g + ".knee"] = p.get(g + ".knee", 0.0) + 30 * up
            p[g + ".foot"] = p.get(g + ".foot", 0.0) - 12 * up
    a.post.append(walk)


def stage(cfg, S, actors, at):
    import sledplay
    for a in actors.values():
        def floor(t, a=a):
            return R.DECK if R.in_porch(a.value("root.x", t), a.value("root.y", t), 0.25) else 0.0
        a.floor_fn = floor
    p = cfg.get("pull")
    if p:
        a, n = actors[p["who"]], int(S.duration * 48) + 8
        sledplay.tug(a, 0.0, 99.0, on=True, keys=[(i / 48.0, *_at(p["heave"], i / 48.0)) for i in range(-2, n)])
        grip = lambda s: (lambda t: (p["loop"][0], p["loop"][1] - 0.30 * s, p["loop"][2]))      # noqa: E731
        sledplay.hold_on(a, 0.0, p["until"], left=grip(-1), right=grip(1), ease_out=0.16, on=True)
        if p.get("back"):
            step_back(a, *p["back"])
    c = cfg.get("corners")
    if c:
        import picnic_cloth
        for n, sd in c["who"].items():
            place = lambda t, sd=sd: tuple(q + o for q, o in zip(picnic_cloth.hand(sd, t), (*c["cloth"], 0.0)))      # noqa: E731
            sledplay.hold_on(actors[n], 0.0, picnic_cloth.RELEASE, **{"left" if sd > 0 else "right": place}, ease_out=0.20, on=True)
    old = S.bake

    def bake(fps=30):
        n = int(round(S.duration * fps))
        for f in cfg.get("fruit", []):                           # carried: one key a frame, put on the props before they are baked
            a = actors[f["who"]]
            a.prepare(S.duration + 0.5)
            t0, t1 = f.get("from", 0.0), min(S.duration, f.get("until", S.duration + 1))
            path = []
            for i in range(int(t0 * fps), min(n, int(round(t1 * fps))) + 1):
                x, y, z = hand_place(a, f.get("side", 1), i / fps, f.get("lift", 0.10), f.get("ahead", 0.0))
                yw = f["yaw"] if "yaw" in f else math.degrees(a.world(i / fps)["yaw"])
                path.append((i / fps, round(x, 4), round(y, 4), round(yw, 2), round(z, 4), f.get("tip", 0.0)))
            S.props.append(dict(kind="lib", prop=f["prop"], name=f["prop"], said=False, pos=(path[0][1], path[0][2], path[0][4]), yaw=path[0][3], path=path,
                                vis=[[0.0, t0 <= 0.0]] + ([[t0, True]] if t0 > 0 else []) + ([[t1, False]] if t1 < S.duration else [])))
        data = old(fps)
        data["rainy"] = {"state": cfg.get("state", "running")}
        for i, fr in enumerate(data["frames"]):
            for what in ("cheeks", "one_brow"):
                if cfg.get(what):
                    fr.setdefault("rp", {})[what] = {w: round(_at(k, i / fps)[0], 3) for w, k in cfg[what].items()}
            for k, q in enumerate(cfg.get("clear", ())):         # a place, or the name of a thing that moves
                if "heads" in fr:
                    if isinstance(q, str):
                        ks = next(p for p in S.props if p.get("name") == q)["path"]
                        m = min(ks, key=lambda v: abs(v[0] - i / fps))
                        q = (m[1], m[2], 0.6)
                    fr["heads"]["_food%d" % k] = list(q)
            if "nose_drop" in cfg or "palm_drops" in cfg:
                fr.setdefault("rp", {})["drops"] = drops(cfg, actors, i / fps)
            for n, a in fr["actors"].items():                    # who sits has his soft contact shadow under the bottom, not under the lifted feet
                for q in a.get("feet", ()):                      # one foot already over the edge of the porch: its shadow lies on the grass, not in the air
                    if len(q) > 4 and q[4] > 0.1 and not R.in_porch(q[0], q[1], 0.10):
                        q[2], q[4] = round(q[2] + q[4], 4), 0.0
                if n in cfg.get("seated", ()):
                    (x, y), yw = a["loc"][:2], a["yaw"]
                    a["feet"] = [[round(x + sx * math.cos(yw) - 0.12 * math.sin(yw), 4), round(y + sx * math.sin(yw) + 0.12 * math.cos(yw), 4), 0.0, 1.0, R.DECK if R.in_porch(x, y, 0.25) else 0.0] for sx in (-0.42, 0.42)]
        return data
    S.bake = bake
