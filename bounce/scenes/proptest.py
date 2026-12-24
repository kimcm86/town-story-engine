"""Prop library check: python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only -> one still per prop.

ONLY=<one floor prop> whose propinfo entry has "spots" (places to stand on it) also draws a use test (2026-12-22):
a second copy on the stage (the origin) with its "test_with" props (e.g. puddles under stepping stones) and the
STAND friends (default HOLDER; comma list, e.g. pipo,tali) standing on the spots (at each spot's own z); the bare first copy is also seen along its row (every spot in frame). Then: from above, from the side, the friends
together, and each friend's feet.

ONLY=<one floor prop> with "seats" or "pull_spots" in propinfo (the sled, 2026-12-22) adds two pictures of a second
copy at the origin with the STAND friends sitting on its seats (front to back) or standing at its rope knots with
the pulling arm out: 3/4 front and from the side.

A hand prop with its own "hold_pose" in propinfo (e.g. the umbrella, held overhead) is shown the way plan "hold"
holds it: the arm already in that pose, whole body from the front and from the side; with ONLY=<that prop>,
HOLDER may be a comma list (nubi,sori,mellow) and every friend gets the two pictures; UNDER=sori,mellow adds
two pictures of the first holder with those friends on the prop's propinfo "under_spots" (sharing an umbrella):
front and from the side above. TOP=1 adds a third, straight down through a long lens (are the heads inside the
rim? any head part outside shows past the edge). That one is only grass and canopy when all is well, so
asset_check (which calls a one-colour picture a problem) does not ask for it: run it by hand. LOW=1 adds one from
below (the underside of the prop, e.g. the umbrella's ribs); also by hand."""
import math, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, sit as SI, act as A, propinfo  # noqa

FLOOR = [n for n, v in propinfo.PROPS.items() if not v.get("hand")]
if os.environ.get("HANDS"):
    FLOOR = []
HAND = [n for n in propinfo.PROPS if propinfo.PROPS[n].get("hand") and n not in ("phone", "camera")]
if os.environ.get("ONLY"):                      # ONLY=marker,sandbox -> just these
    _only = os.environ["ONLY"].split(",")
    FLOOR, HAND = [n for n in FLOOR if n in _only], [n for n in HAND if n in _only]


CLEAR = {"kids_meadow": (-14.0, 6.0), "kids_track": (18.0, 30.0), "kids_snow_hill": (9.0, 3.0), "kids_hill": (2.0, 3.0), "kids_hill_sea": (2.0, 3.0)}   # open ground per set
ON_LINE = ("finish_gate_track", "finish_ribbon_long")   # checked across the kids_track finish line (0, 64)


def build():
    n = len(FLOOR) + len(HAND)
    STAND = [w for w in os.environ.get("STAND", os.environ.get("HOLDER", "red")).split(",") if w][:3]
    USE = bool(os.environ.get("ONLY")) and len(FLOOR) == 1 and not HAND and bool(propinfo.PROPS[FLOOR[0]].get("spots"))
    if USE:
        n += 4 + len(STAND)
    _one = propinfo.PROPS[FLOOR[0]] if (os.environ.get("ONLY") and len(FLOOR) == 1 and not HAND) else {}
    RIDE = bool(_one.get("seats") or _one.get("pull_spots"))     # sled: friends on its seats / at its rope
    if RIDE:
        n += 2
    HOLDERS = [w for w in os.environ.get("HOLDER", "red").split(",") if w] or ["red"]
    UNDER = [w for w in os.environ.get("UNDER", "").split(",") if w][:2]
    for item in HAND:
        if propinfo.PROPS[item].get("hold_pose"):
            n += 2 * (len(HOLDERS) if len(HAND) == 1 else 1) - 1 + ((2 + bool(os.environ.get("TOP")) + bool(os.environ.get("LOW"))) if len(HAND) == 1 and UNDER and propinfo.PROPS[item].get("under_spots") else 0)
    S = anim.Scene("proptest", duration=n / 24, set_name=os.environ.get("SET", "baseplate"))
    k = 0
    for i, name in enumerate(FLOOR):
        x = (i % 6) * 14.0 - 35
        y = -(i // 6) * 14.0
        if len(FLOOR) == 1:                         # one prop alone: on open ground of that set (2026-12-23: the
            x, y = CLEAR.get(os.environ.get("SET", ""), (x, y))     # old spot stood in a tree / a snow drift)
            if name in ON_LINE and os.environ.get("SET") == "kids_track":      # spans the track: on the finish line
                x, y = 0.0, 64.0
        x0_, y0_ = (x, y) if i == 0 else (x0_, y0_)
        sx, sy, sz = propinfo.size(name)
        p = dict(kind="lib", prop=name, name=name, pos=(x, y, 0.0), yaw=0 if (x, y) == (0.0, 64.0) else 20, size=(sx, sy, sz))
        S.props.append(p)
        C.shot(S, k / 24, dict(pos=(x, y, 0.0), size=(max(sx, 1.5), max(sy, 1.5), max(sz, 1.5))), size="medium",
               height="high", az=25, move="hold")
        k += 1
    if USE:                                         # use test for a floor prop with spots (see the docstring)
        name = FLOOR[0]
        info = propinfo.PROPS[name]
        sx, sy, sz = info["size"]
        S.props.append(dict(kind="lib", prop=name, name=name + "_use", pos=(0.0, 0.0, 0.0), yaw=0, size=(sx, sy, sz)))
        for (w, dx, dy, *dz) in info.get("test_with", ()):
            S.props.append(dict(kind="lib", prop=w, name="%s_%d" % (w, len(S.props)),
                                pos=(dx, dy, dz[0] if dz else 0.0), yaw=0,
                                size=propinfo.size(w)))
        spots = info["spots"]
        pick = [0, len(spots) - 1, len(spots) // 2] if len(spots) >= 3 else list(range(len(spots)))
        actors = [S.actor("s_" + w, avatar=w, x=spots[i][0], y=spots[i][1], yaw=0) for w, i in zip(STAND, pick)]
        for a_, i in zip(actors, pick):             # on top of the spot (stone tops are above the ground)
            a_.ch["root.z"].default = spots[i][2] if len(spots[i]) > 2 else 0.0
        box = dict(pos=(0.0, 0.0, 0.0), size=(max(sx, 1.5), max(sy, 1.5), 1.5))
        C.shot(S, k / 24, dict(pos=(x0_, y0_, 0.0), size=(max(sx, 1.5), max(sx, 1.5) * 0.5, 1.5), yaw=20), size="wide",
               height="high", az=72, move="hold")            # the bare first copy along its row: every spot
        k += 1
        C.shot(S, k / 24, box, size="wide", height="top", az=10, move="hold")         # in use, from above
        k += 1
        C.shot(S, k / 24, box, size="wide", height="high", az=40, move="hold")
        k += 1
        C.shot(S, k / 24, actors, size="group", height="shoulder", az=0, el=14, move="hold")  # friends on spots
        k += 1
        for a in actors:                                                               # their feet, from low
            ax, ay = a.ch["root.x"].default, a.ch["root.y"].default
            C.shot(S, k / 24, dict(pos=(ax, ay, -1.1), size=(2.2, 2.2, 1.6)), size="medium", height="chest", az=25,
                   el=10, move="hold")
            k += 1
    if RIDE:                                        # a second copy at the origin with the STAND friends in use
        name = FLOOR[0]
        sx, sy, sz = _one["size"]
        S.props.append(dict(kind="lib", prop=name, name=name + "_use", pos=(0.0, 0.0, 0.0), yaw=0, size=(sx, sy, sz)))
        if _one.get("pull_spots"):                  # standing at the rope, the near arm out to the knot
            grp = []
            for w, (px, py, hd) in zip(STAND, _one["pull_spots"]):
                a = S.actor("p_" + w, avatar=w, x=px, y=py, yaw=0)
                a.ch[("rarm" if hd == "r" else "larm") + ".raise"].default = _one.get("pull_pose", 22.0)
                grp.append(a)
            views = (-50, -85)
        else:                                       # sitting on the seats, front to back (the plan "seated" pose)
            grp = []
            pose = {"torso.pitch": SI.P["sit_pitch"], "legs.swing": 90 + SI.P["sit_pitch"],
                    "legs.twist": -SI.P["leg_splay"], "arms.raise": SI.P["sit_arms_raise"],
                    "arms.swing": SI.P["sit_arms_swing"], "head.nod": SI.P["head_rest"]}
            for w, (px, py) in zip(STAND, _one["seats"]):
                a = S.actor("r_" + w, avatar=w, x=px, y=py, yaw=0)
                a.ch["root.z"].default = _one.get("seat_h", 0.0)
                for c, v in anim._expand(pose).items():
                    a.ch[c].default = v
                grp.append(a)
            views = (-35, -85)
        for az in views:                            # 3/4 front, then from the side (every friend in the row)
            C.shot(S, k / 24, grp, size="group", height="shoulder", az=az, move="hold")
            k += 1
    for j, item in enumerate(HAND):
        x, y = j * 6.0 - 30, -60.0
        own = propinfo.PROPS[item].get("hold_pose")
        if own:                                     # the item's own hold (e.g. umbrella overhead), as plan "hold"
            for h, w in enumerate(HOLDERS if len(HAND) == 1 else HOLDERS[:1]):
                a = S.actor("h%d_%d" % (j, h), avatar=w, x=x, y=y, yaw=0)
                if len(HAND) == 1 and len(HOLDERS) > 1:      # on the open stage, each clear of the others' cameras
                    a.ch["root.x"].default, a.ch["root.y"].default = 9.0 - 9.0 * h, -5.0 + 5.0 * h
                elif len(HAND) == 1:
                    a.ch["root.x"].default, a.ch["root.y"].default = 0.0, 0.0
                for c, v in own.items():            # already in the pose on frame 1
                    a.ch[c].default = v
                a.held = [[item, 0.0, S.duration]]
                for az in (-20, -75):               # whole body: from the front, then from the umbrella-arm side
                    C.shot(S, k / 24, a, size=0.4, height="shoulder", az=az, move="hold")
                    k += 1
            if len(HAND) == 1 and UNDER and propinfo.PROPS[item].get("under_spots"):   # sharing: the first holder again, friends under it
                gx, gy = 0.0, 45.0
                g = S.actor("g_hold", avatar=HOLDERS[0], x=gx, y=gy, yaw=0)
                for c, v in own.items():
                    g.ch[c].default = v
                g.held = [[item, 0.0, S.duration]]
                grp = [g] + [S.actor("g_%d" % i, avatar=w, x=gx + dx, y=gy + dy, yaw=0)
                             for i, (w, (dx, dy)) in enumerate(zip(UNDER, propinfo.PROPS[item]["under_spots"]))]
                views = [(0, None, None), (-40, 14, None)]                    # front, from the side above
                if os.environ.get("TOP"):                                     # straight down, long lens
                    views.append((0, 86, 9.0))
                if os.environ.get("LOW"):                                     # from below: the underside (ribs)
                    views.append((-35, -32, None))
                for az, el, fv in views:
                    C.shot(S, k / 24, grp, size="group", height="shoulder", az=az, el=el, fov=fv, width=0.55 if fv else None, move="hold")
                    k += 1
            continue
        a = S.actor("h%d" % j, avatar=HOLDERS[0], x=x, y=y, yaw=0)   # HOLDER=nubi for kids
        A.pose(a, 0.0, {"rarm.swing": 75, "rarm.raise": -10})
        a.held = [[item, 0.0, S.duration]]
        C.shot(S, k / 24, a, size="close", height="chest", az=-35, move="hold", pose_t=S.duration)
        k += 1
    return S
