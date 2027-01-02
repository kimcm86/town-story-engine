"""Film 7 "The Picnic Came by Boat!": what a shot moves beside the friends' own curves. A beat with the key "rainy" gets this.

Times are seconds of the shot, keys are [[t, value ...], ...] with a soft step between two keys.

"rainy": {
  "state": "dry" | "wet" | "running"                            the water (render/setlib/kids_meadow_rain.py); data["rainy"]["state"]
  "cheeks": {"pado": keys}                                      puffed cheeks 0..1
  "one_brow": {"tori": keys}                                    -2..2, one brow up: + his right, - his left
  "seated": ["mellow"]
  "clear": [[x, y, z], ...]                                     no streak of rain in front of these places (food)
  "fruit": [{"who", "side": 1 right | -1 left, "prop", "from", "until", "lift", "ahead"}]      a small thing in a hand
  "pull": {"who", "until", "heave": [[t, lean, knees]], "loop": [x, y, z], "gap"}              both hands on the basket's loop, feet nailed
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


def hand_place(a, side, t, lift=0.05, ahead=0.22):
    import acting
    w = a.world(t)
    x, y, z = acting._hand_point(a, (w["loc"], w["yaw"], 0, 0, w["eul"]), side)
    return x - ahead * math.sin(w["yaw"]), y + ahead * math.cos(w["yaw"]), z + lift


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
        hand = lambda s: (lambda t: (p["loop"][0], p["loop"][1] - 0.30 * s, p["loop"][2]))      # noqa: E731
        sledplay.hold_on(a, 0.0, p["until"], left=hand(-1), right=hand(1), ease_out=0.16, on=True)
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
                x, y, z = hand_place(a, f.get("side", 1), i / fps, f.get("lift", 0.05), f.get("ahead", 0.22))
                path.append((i / fps, x, y, f.get("yaw", 180.0), z, 0.0))
            S.props.append(dict(kind="lib", prop=f["prop"], name=f["prop"], said=False, pos=(path[0][1], path[0][2], path[0][4]), yaw=f.get("yaw", 180.0), path=path,
                                vis=[[0.0, t0 <= 0.0]] + ([[t0, True]] if t0 > 0 else []) + ([[t1, False]] if t1 < S.duration else [])))
        data = old(fps)
        data["rainy"] = {"state": cfg.get("state", "running")}
        for i, fr in enumerate(data["frames"]):
            for what in ("cheeks", "one_brow"):
                if cfg.get(what):
                    fr.setdefault("rp", {})[what] = {w: round(_at(k, i / fps)[0], 3) for w, k in cfg[what].items()}
            for k, q in enumerate(cfg.get("clear", ())):
                if "heads" in fr:
                    fr["heads"]["_food%d" % k] = list(q)
            for n, a in fr["actors"].items():                    # who sits has his soft contact shadow under the bottom, not under the lifted feet
                if n in cfg.get("seated", ()):
                    (x, y), yw = a["loc"][:2], a["yaw"]
                    a["feet"] = [[round(x + sx * math.cos(yw) - 0.12 * math.sin(yw), 4), round(y + sx * math.sin(yw) + 0.12 * math.cos(yw), 4), 0.0, 1.0, R.DECK if R.in_porch(x, y, 0.25) else 0.0] for sx in (-0.42, 0.42)]
        return data
    S.bake = bake
