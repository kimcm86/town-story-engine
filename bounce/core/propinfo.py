"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "big_cookie":   dict(size=(1.25, 1.25, 0.2), hand=True, grip=(0.0, 0.25, -1.15), hold_rot=(180.0, 0.0, 0.0)),
    "cookie_piece": dict(size=(0.6, 0.85, 0.2), hand=True),
    "cookie_pieces": dict(size=(1.6, 1.6, 0.2), hand=True, grip=(0.0, 0.25, -1.15), hold_rot=(180.0, 0.0, 0.0)),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "ball":         dict(size=(0.84, 0.84, 0.84), hand=True, grip=(0.0, 0.25, -1.15), hold_rot=(0.0, 0.0, 0.0),
                         pivot=(0.0, 0.0, 0.0), roll_r=0.42),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "swing_frame":  dict(size=(10.0, 4.0, 7.0)),          # swing_set without seats ("swing" verb, moves/swing.py)
    # the kids swing (2026-12-22): a frame sized for the big-headed friends (bar 9.9 up, seats 6.2 apart). Use it
    # instead of swing_set in kids plans; "sit" / "swing" on "swing1" / "swing2" work the same.
    "swing_set_kids": dict(size=(15.0, 5.6, 10.3)),
    "swing_frame_kids": dict(size=(15.0, 5.6, 10.3)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    # balls (2026-12-22). The root of soccer_ball is the BOTTOM of the ball: "pos" and path z = the height of its
    # lowest point (0 = on the ground, also in the air: z = the gap under the ball). "pivot" = the point a path
    # turns the prop about (its centre), so it never swings around its bottom. "roll_r" = the rolling radius: a
    # plan prop with "roll": true turns by the distance it travels (one turn per 2 * pi * roll_r, about the axis
    # across its way; path yaw / pitch are then not used). "roll": "slope" (the giant cookie on kids_hill) counts
    # the way ALONG the tilted ground, so the wheel does not slip on a hill.
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3), pivot=(0.0, 0.0, 0.65), roll_r=0.65),
    "soccer_ball_old": dict(size=(1.3, 1.3, 1.3), pivot=(0.0, 0.0, 0.65), roll_r=0.65),
    # the giant cookie (2026-12-25). giant_cookie / _bitten stand on the rim: root = the lowest point of the rim, the
    # disc is in the x-z plane (axis y) and rolls along its own x: set "yaw" so x points down the way, "roll": true.
    # On a slope the path z must come from hillmap.wheel_pos (the rim touches the tilted ground, not the point below).
    "giant_cookie":        dict(size=(6.6, 0.9, 6.6), pivot=(0.0, 0.0, 3.3), roll_r=3.3),
    "giant_cookie_bitten": dict(size=(6.6, 0.9, 6.6), pivot=(0.0, 0.0, 3.3), roll_r=3.3),
    "giant_cookie_shared": dict(size=(6.8, 6.8, 0.95)),
    # the piece LIES ON the hand: arm forward and a little down, the piece level on top of the fist and reaching
    # past it (the hand is seen under it from the front and the side; held at the hip it pressed into the shorts,
    # VP 2026-12-25). Same fist point as big_cookie / ball. z -0.8: back on the palm (at -1.15 only its near end lay on the fingertips).
    "giant_cookie_piece":  dict(size=(1.2, 1.2, 0.45), hand=True, grip=(0.0, 0.2, -0.8), hold_rot=(-90.0, 0.0, 0.0),
                                hold_pose={"rarm.swing": 72, "rarm.raise": 6},
                                # seated and eating (film 3): from the fist (under and behind it) to the lips, measured on each
                                # friend by reviews/giant_cookie/eat.py SOLVE=1; the plan has the arm that belongs to it (EATS)
                                grip_by=dict(tori=((-0.173, 0.250, -0.461), (-60.2, 141.7, -50.2)), somi=((-0.286, 0.491, -0.259), (115.2, 6.4, 124.4)),
                                             nubi=((0.041, 0.007, -0.173), (17.4, 106.1, 42.9)), mellow=((-0.202, 0.028, -0.724), (-22.0, 116.0, -3.8)))),
    # the toy drum (2026-12-26, walking_rock) stands on its lower hoop; hit = the middle of the skin in prop space.
    # drum_stick lies forward and a little down out of the right fist (the engine holds props in the right hand only).
    "toy_drum":     dict(size=(1.45, 1.45, 0.96), hit=(0.0, 0.0, 0.86)),
    "drum_stick":   dict(size=(0.22, 0.22, 1.3), hand=True, grip=(0.0, 0.0, -0.98), hold_rot=(-115.0, 0.0, 0.0),
                         hold_pose={"rarm.swing": 48, "rarm.raise": 6},
                         # seated at the drum (film 4): her fist closes 0.3 above the stick's end and the stick goes on in line with the
                         # forearm, so that the tip comes down on the skin over the hoop (moves/rock_ride.py)
                         grip_by=dict(sori=((0.0, -0.0817, -0.1334), (-165.0, 0.0, 0.0)))),
    "big_tree":     dict(size=(4.8, 4.8, 8.0)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "puddle_kids":  dict(size=(4.6, 4.4, 0.1)),          # light-blue friendly puddle for kids scenes (splash)
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    "finish_ribbon_low": dict(size=(8.4, 0.6, 7.0)),     # kids: tape at 0.95 (belly height at scale 1.4)
    # the tape for the whole kids track (4 lanes): posts at x = +-13.6, feet from 13.16 out (rule: 13.0); tape 0.95 in the middle
    "finish_ribbon_long": dict(size=(28.1, 0.9, 2.0)),          # posts x +-13.6, feet to 14.04
    "finish_gate_track": dict(size=(28.4, 1.2, 11.9)),   # the whole kids track: posts x +-13.6 on the grass, banner 8.9-11.0
    "swing_set_kids_v": dict(size=(15.0, 5.6, 10.3)),    # swing_set_kids with yoke seats (board 2.6)
    # kids asset batch 1 (2026-12-21)
    "small_stone":  dict(size=(0.92, 0.8, 0.46)),
    "path_flowers": dict(size=(1.3, 0.7, 0.85)),
    # stepping_stones: spots = the five stone tops (x, y, z) in prop space, left to right: hop targets. The tops are
    # 0.4 up, 3.0 apart, each wider than two feet (2026-12-23: a block that stands clear of a kids puddle and of the meadow path), so a friend ON a
    # stone stands at z = 0.4, not 0. Plan: {"do": "climb", "on": "stones3"} reads this height (plan_story);
    # proptest stands friends at the spot's z. test_with: the recommended water under the stones
    # (prop, dx, dy[, dz]): three overlapping kids puddles, so all five stones are over water; proptest lays them out.
    "stepping_stones": dict(size=(14.8, 3.3, 0.4),
                            spots=((-6.0, 0.35, 0.4), (-3.0, -0.35, 0.4), (0.0, 0.35, 0.4), (3.0, -0.35, 0.4),
                                   (6.0, 0.35, 0.4)),
                            test_with=(("puddle_kids", -4.3, 0.0), ("puddle_kids", 0.0, 0.0, 0.004),
                                       ("puddle_kids", 4.3, 0.0))),
    # umbrella: the BIG shared one (canopy 6.5 wide, eight flat panels between eight ribs: two friends under it
    # besides the holder). big_hand=True: a hand prop that is allowed past the 3-stud hand limit;
    # tools/asset_check.py also needs its name on the approved list there.
    # Made for a right arm raised up and forward (kids heads are too big for the forward tool hold): grip / hold_rot put it upright
    # with the fist on the thick grip when the arm is at hold_pose (plan "hold" and proptest use it); hold_rot y
    # leans it in over the holder's head. under_spots: where friends stand to share it, (dx, dy) from the holder
    # in the holder's own frame (+x = the holder's right, the umbrella hand; +y = in front): (2.4, 0.7) beside,
    # (0.6, 2.35) in front. "All heads inside the rim from straight above" holds ONLY for the combinations that
    # were photographed (2026-12-22), not for any friend on any spot:
    #   tali holds, sori beside, nubi in front  |  duru holds, miso beside, somi in front (the "One Umbrella" cast)
    # somi never stands beside (ears and wool pass the rim); long ears (sori) stand beside. Any other combination:
    # shoot the straight-down picture first (proptest TOP=1). It is tight: three big heads touch, and the front
    # friend's back of the head meets the holder's nose, so do not move the front spot closer.
    # Faces: at most TWO whole faces in one shot (the third, usually the holder, is partly hidden; the CEO accepted
    # that faces may be partly hidden, 2026-12-22). sori never HOLDS it (the shaft touches / cuts into the cheek);
    # sori under it is fine. The engine does not read under_spots yet; proptest does.
    "umbrella":     dict(size=(6.5, 6.5, 5.35), hand=True, big_hand=True, grip=(0.037, -0.354, 0.218),
                         hold_rot=(214.0, 5.0, 0.0), hold_pose={"rarm.swing": 135, "rarm.raise": 0},
                         under_spots=((2.4, 0.7), (0.6, 2.35))),
    # party_popper (2026-12-22): a paper confetti popper, the race start signal. Held on a raised right arm, the
    # mouth up and out to the holder's side (never at a friend or the camera). mouth_z = the mouth along the prop's
    # own axis: the renderer reads the real mouth from the held prop at the pop (any friend, any height).
    # mouth / aim are only the fall-back (a pop that started in an earlier beat): the holder's own frame at
    # height scale 1 (+x = the holder's right, +y = in front, z up); plan verb "popper" scales and turns them.
    "party_popper": dict(size=(1.5, 1.5, 2.95), hand=True, grip=(0.22, 0.0, 0.75), hold_rot=(180.0, 0.0, 0.0),
                         hold_pose={"rarm.swing": 166, "rarm.raise": -38}, mouth_z=2.2,
                         mouth=(2.59, 0.47, 3.86), aim=(0.4, 0.1, 0.91)),
    # sled (2026-12-22): a long toboggan for THREE friends in a row. seats = (x, y) of each sitter in prop space,
    # FRONT to back (front = +y), seat_h = the seat top. Plan: {"do": "sit", "on": "sled1"} (1 = front); when the
    # sled prop has a "path" the sitter travels with it (STORY_PIPELINE 8, "Sled"). The gaps are the smallest that
    # keep three big heads apart (checked with pipo, miso, tavi): 2.7 behind seat 1, 3.45 behind seat 2 (seat 3 went
    # 0.15 back after the review: tavi's nose touched the head in front), so the
    # friend with the longest muzzle (tavi) sits LAST or first, never in the middle behind a head.
    "sled":         dict(size=(2.8, 10.2, 1.4), seats=((0.0, 2.6), (0.0, -0.1), (0.0, -3.55)), seat_h=0.45),
    # sled_pull: the same sled, rope pulled out ahead (+y) at fist height 1.19. pull_spots = (x, y, hand): where
    # a friend stands, facing the way the sled is pulled, so that fist is on a rope knot when the arm is at
    # pull_pose (that hand's arm 22 deg out: "rarm.raise" for "r", "larm.raise" for "l"). Two friends share the
    # first knot (left and right of the rope), the third leads at the second knot.
    # Plan: {"prop": "sled_pull", "tow": "tavi"} makes the sled follow that walker (STORY_PIPELINE 8, "Sled").
    # size y is the sled body + the rope ahead (y -5.0 .. 10.75): the origin is the sled's own middle, as "sled".
    "sled_pull":    dict(size=(2.8, 15.8, 1.4), seats=((0.0, 2.6), (0.0, -0.1), (0.0, -3.55)), seat_h=0.45,
                         pull_spots=((-1.6, 6.55, "r"), (1.6, 6.55, "l"), (-1.6, 9.85, "r")), pull_pose=22.0),
    # snowman (2026-12-22): two balls, face toward +y, 4.53 tall. A second, smaller one: "scale": 0.8 on the plan
    # prop entry. Stand white friends (sori, somi, nubi) 2+ studs away; next to it a warm-coloured friend reads best.
    "snowman":      dict(size=(2.9, 2.9, 4.53)),
    "umbrella_down": dict(size=(2.9, 2.9, 2.9)),          # not reviewed: do not use in a video (catalog)
}
for _c in ("red", "blue"):                                # moving seat + two ropes, origin at the top bar;
    for _h in (55, 100, 150, 190):                        # the number = half the rope distance x 100
        PROPS["swing_seat_%s_%d" % (_c, _h)] = dict(size=(_h / 50.0 + 0.3, 0.6, 0.2))
    for _h in range(120, 261, 10):                        # the same for swing_set_kids (longer ropes; under 150:
        PROPS["swing_seatk_%s_%d" % (_c, _h)] = dict(size=(_h / 50.0 + 0.3, 0.7, 0.2))   # own body types)
    for _h in range(150, 261, 10):
        PROPS["swing_seatv_%s_%d" % (_c, _h)] = dict(size=(max(2.6, _h / 50.0 + 0.3), 0.8, 0.2))
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    # kids_track: the front step of the two spectator benches, facing the track (not photographed with a sitter yet)
    "kids_track": {"bench1": (-26.6, 19.0, -90.0, 1.45), "bench2": (-26.6, 45.0, -90.0, 1.45)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66
SWING_SEATS_KIDS = ((-3.1, 0.0), (3.1, 0.0))  # ... inside a swing_set_kids prop; seat top 1.66
SWING_PROPS = ("swing_set", "swing_set_kids", "swing_set_kids_v")


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") in SWING_PROPS:
                ox, oy = (SWING_SEATS if p["prop"] == "swing_set" else SWING_SEATS_KIDS)[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name, who=None):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    if who in info.get("grip_by", {}):
        return info["grip_by"][who]
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


# film 7 (render/rainbits.py)
PROPS.update({n: dict(size=z) for z, ns in {
    (1.3, 1.8, 0.9): ("leaf_boat", "leaf_boat_strawberry", "leaf_boat_strawberry_big", "leaf_boat_slice", "leaf_boat_banana"), (2.0, 2.0, 0.9): ("leaf_plate_full_xl", "leaf_plate_slice_xl", "leaf_plate_berry_xl"),
    (0.7, 0.7, 0.8): ("strawberry", "orange_slice", "strawberry_top", "strawberry_held", "orange_slice_held"), (1.7, 0.6, 0.5): ("banana",), (6.0, 4.4, 0.1): ("picnic_blanket_flat", "picnic_blanket_fly"), (2.3, 1.3, 1.2): ("picnic_blanket_bundle",),
    (2.0, 2.6, 1.7): ("picnic_basket", "picnic_basket_open", "picnic_basket_empty", "picnic_basket_lid95", "picnic_basket_lid50")}.items() for n in ns})


def size(name):
    return PROPS[name]["size"]


def pivot(name):
    """-> the point (prop space) a moving prop turns about; default its root (0, 0, 0)."""
    return tuple(PROPS.get(name, {}).get("pivot", (0.0, 0.0, 0.0)))


def roll_path(keys, r, fps=24, slope=False, start=0.0):
    """Rolling without slipping. keys [(t, x, y, yaw, z[, ...]), ...] -> one key per frame
    [(t, x, y, z, (qw, qx, qy, qz))]: the turn (a quaternion) grows by distance / r about the level axis across the
    way travelled, on the ground and in the air (a bouncing ball keeps its spin)."""
    keys = sorted(keys, key=lambda k: k[0])
    def pos(t):
        if t <= keys[0][0]:
            k = keys[0]
            return k[1], k[2], (k[4] if len(k) > 4 else 0.0)
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1.0
                za, zb = (a[4] if len(a) > 4 else 0.0), (b[4] if len(b) > 4 else 0.0)
                return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, za + (zb - za) * u
        k = keys[-1]
        return k[1], k[2], (k[4] if len(k) > 4 else 0.0)
    import math
    out, q, prev = [], (1.0, 0.0, 0.0, 0.0), None
    if start:                              # "roll0": degrees it has already rolled along its way at the first key
        k0 = keys[0]
        k1 = next((k for k in keys if math.hypot(k[1] - k0[1], k[2] - k0[2]) > 1e-6), None)
        if k1:
            d = math.hypot(k1[1] - k0[1], k1[2] - k0[2])
            h = math.radians(start) / 2
            q = (math.cos(h), -(k1[2] - k0[2]) / d * math.sin(h), (k1[1] - k0[1]) / d * math.sin(h), 0.0)
    f0, f1 = int(math.floor(keys[0][0] * fps + 1e-6)), int(math.ceil(keys[-1][0] * fps - 1e-6))
    for f in range(f0, f1 + 1):
        x, y, z = pos(f / fps)
        if prev is not None:
            dx, dy = x - prev[0], y - prev[1]
            d = math.hypot(dx, dy)
            if d > 1e-9:
                # slope: the wheel stays on a tilted ground, so it turns by the way along the ground (up and down
                # counted). Not for a ball that also bounces: there the height is flight, not ground.
                h = (math.sqrt(d * d + (z - prev[2]) ** 2) if slope else d) / r / 2
                s = math.sin(h) / d
                w2, x2, y2, z2 = math.cos(h), -dy * s, dx * s, 0.0          # axis = up x direction
                w1, x1, y1, z1 = q
                q = (w2 * w1 - x2 * x1 - y2 * y1 - z2 * z1, w2 * x1 + x2 * w1 + y2 * z1 - z2 * y1,
                     w2 * y1 - x2 * z1 + y2 * w1 + z2 * x1, w2 * z1 + x2 * y1 - y2 * x1 + z2 * w1)
                n = math.sqrt(sum(v * v for v in q))
                q = tuple(v / n for v in q)
        prev = (x, y, z)
        out.append((f / fps, x, y, z, q))
    return out


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
