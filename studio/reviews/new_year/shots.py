# The 22 shots. Read by mkplan.py (its helpers and times are used here); not a program of its own.
# Signs for a friend who faces us: torso.roll / head.tilt + = toward screen LEFT; yaw / head.turn / torso.twist + = toward screen RIGHT;
# in "feet" and "hips": right = his right = screen LEFT.
TOP = (0.0, 0.9, 6.2)                                             # the big hand near twelve: where everybody looks


def POSE(who, pose):
    """channels of newyear_layout (larm.raise ...) -> (left, right) for HANDS"""
    return tuple(tuple(pose.get(a + "." + c, 0.0) for c in ("swing", "raise", "twist", "elbow")) for a in ("larm", "rarm"))


HIGH = {n: POSE(n, L.both(n, 0.92)) for n in ALL}                  # both hands up, clear of his own face and ears
MIDDLE = {n: POSE(n, L.both(n, 0.55)) for n in ALL}
WAVE = {n: {"l": (POSE(n, L.wave(n, "l", 0.9))[0], ARMS["rest"]), "r": (ARMS["rest"], POSE(n, L.wave(n, "r", 0.9))[1])} for n in ALL}


def FLY(who, *keys, flap=3.0, amp=16, until=9.0, x0=0.0):
    """he hovers: [(t, dx, dy, z of the feet)] and beating wings; for a friend in free="""
    k = [(t, dx, dy, z) for t, dx, dy, z in keys]
    bob, n = [], int((until - 0) * 12)
    ch = dict(root_x=[[t, v] for t, v, _, _ in k], root_y=[[t, v] for t, _, v, _ in k], root_z=[[t, v] for t, _, _, v in k], root_ground=[[0, -1]])
    out = [MOVE(who, **ch)]
    if flap:
        q = [[round(i / 24, 4), amp * math.sin(2 * math.pi * flap * i / 24)] for i in range(0, int(until * 24), 2)]
        out.append(MOVE(who, larm_raise=q, rarm_raise=q, root_z=[[t, -0.006 * v] for t, v in q]))
    return out


def ROUND(x, y, yaw, deg, t0, t1, n, c=N.KEY):
    """walks sideways round the key, hands on it: n steps, feet planted in between -> body dict"""
    a0 = math.radians(yaw)

    def own(phi, turn):
        p = math.radians(phi)
        dx, dy = x - c[0], y - c[1]
        wx, wy = dx * math.cos(p) - dy * math.sin(p) - dx, dx * math.sin(p) + dy * math.cos(p) - dy
        return wx * math.cos(a0) + wy * math.sin(a0), -wx * math.sin(a0) + wy * math.cos(a0)
    d, feet = (t1 - t0) / n, []
    first = 1 if deg > 0 else -1
    for k in range(n):
        phi = deg * (k + (1.0 if k == n - 1 else 0.75)) / n
        sd = first if k % 2 == 0 else -first
        r, f = own(phi, 0)
        feet.append([round(t0 + d * (k + 0.85), 3), sd, round(r, 3), round(f, 3), round(min(0.34, d * 0.75), 3), 0.20])
    r, f = own(deg, 0)
    feet.append([round(t1 + 0.16, 3), -feet[-1][1], round(r, 3), round(f, 3), 0.24, 0.16])
    yw = [[round(t0 + (t1 - t0) * k / 6, 3), round(deg * k / 6, 2)] for k in range(7)]
    return dict(feet=feet, yaw=yw, hips=[[0, 0, -0.14, 0], [round(t1, 3), 0, -0.14, 0], [round(t1 + 0.3, 3), 0, 0, 0]])


def TICKTOCK(who, t0, beats, late=0.0, size=1.0, mirror=False, spin=None, until=9.0, b=0.5, hold=True, out="clock", pop="open"):
    """the Tick-Tock Dance. beats = a word of k (tick, to screen left), K (tock, to screen right), w (wind the key), p (pop: a hop). Feet step, the weight goes
    over them first, the arms (the hands of the clock) come two frames later. -> (body dict, [moves])"""
    m = -1 if mirror else 1
    feet, hips, jumps, yaw = [], [[0, 0, -0.05, 0]], [], []
    roll, tilt, nod, hands = [[0, 0]], [[0, 0]], [[0, 0]], [(0, ("belly", "belly"))]
    now, turned = {1: 0.0, -1: 0.0}, 0.0
    for i, q in enumerate(beats):
        t = t0 + i * b + late
        if q in "kK":
            s = (1 if q == "k" else -1) * m                       # the foot that goes out: his right (+1, screen left) on tick
            feet.append([t, s, s * 0.32 * size, 0.0, 0.22, 0.18 * size])
            if now[-s]:
                feet.append([t + 0.12, -s, 0.0, 0.0, 0.20, 0.10])
            now = {s: 1.0, -s: 0.0}
            hips += [[t - 0.22, None, -0.12 * size, 0], [t + 0.02, s * 0.16 * size, -0.03, 0], [t + 0.20, s * 0.20 * size, -0.05, 0]]
            roll += [[t - 0.16, None], [t + 0.10, s * 10 * size], [t + 0.24, s * 9 * size]]
            tilt += [[t - 0.08, None], [t + 0.18, -s * 9 * size]]
            hands.append((t - 0.12, (out, "belly") if s < 0 else ("belly", out), 0.24))
            nod += [[t, -2]]
        elif q == "w":
            for s in (1, -1):
                if now[s]:
                    feet.append([t, s, 0.0, 0.0, 0.20, 0.10])
            now = {1: 0.0, -1: 0.0}
            hips += [[t - 0.16, None, -0.08, 0], [t + 0.08, 0, -0.30 * size, 0], [t + 0.24, 0, -0.26 * size, 0]]
            roll += [[t - 0.1, None], [t + 0.10, 0]]
            tilt += [[t, None], [t + 0.16, 0]]
            hands += [(t - 0.10, ((58, 0, 22, 92), (34, 0, 30, 66)), 0.16), (t + 0.16, ((34, 0, 30, 66), (58, 0, 22, 92)), 0.16)]
            nod += [[t - 0.1, -2], [t + 0.10, 7], [t + 0.26, 5]]
        else:
            big = spin is not None and i == spin
            jumps.append([t - (0.24 if big else 0.08), t + 0.28, (0.62 if big else 0.36) * size, 0.4])
            hips += [[t - 0.12, 0, -0.16 * size, 0], [t, 0, 0, 0], [t + 0.34, 0, -0.06, 0]]
            hands.append((t - 0.10, (pop, pop), 0.20))
            nod += [[t - 0.08, 5], [t + 0.08, -8], [t + 0.3, -3]]
            if spin is not None and i == spin:
                yaw += [[t - 0.25, turned], [t + 0.28, turned - 360 * m]]
                turned -= 360 * m

    def done(ks):                                                # a None keeps the value before it
        out, last = [], 0.0
        for k in sorted(ks, key=lambda v: v[0]):
            k = [k[0]] + [last if (j == 0 and v is None) else v for j, v in enumerate(k[1:])]
            last = k[1]
            if out and k[0] <= out[-1][0] + 0.02:
                out[-1][1:] = k[1:]
            elif k[0] >= 0:
                out.append([round(k[0], 3)] + k[1:])
            else:
                out = [[0.0] + k[1:]]
        return out
    body = dict(feet=feet, hips=done(hips), jumps=jumps)
    if yaw:
        body["yaw"] = [[0.0, 0.0]] + [k for k in yaw if k[0] > 0]
    hs = [h for h in hands if h[0] < until]
    return body, [HANDS(who, *hs), MOVE(who, torso_roll=done(roll), head_tilt=done(tilt), head_nod=done(nod))]


# ================================================================== 1 · the countdown, all fifteen
s = Shot(1)
t1, t2, t3 = s.w(1), s.w(2), s.w(3)
op = L.SHOTS["open"]["who"]
pl, body, do, faces = layout_place("open"), {}, [], {}
GROUP = {n: k for k, g in enumerate((("miso", "sori", "pipo", "lolo", "tori"), ("pado", "moko", "tavi", "nubi", "bomi"), ("somi", "wobi", "duru", "mellow", "tali"))) for n in g}
for n in ALL:
    d = GROUP[n] * 2 / 24 - 0.04 + (0.16 if n == "duru" else 0)
    k = {"pipo": 1.9, "mellow": 0.0, "tali": 0.5, "bomi": 0.5, "duru": 0.7}.get(n, 1.0)
    up = [] if not k else [[t1 - 0.08 + d, t1 + 0.24 + d, 0.22 * k, 0.3], [t2 - 0.06 + d, t2 + 0.30 + d, 0.36 * k, 0.4]]
    g = t3 - 0.02 + d * 0.5
    body[n] = dict(jumps=up, hips=[[0, 0, 0, 0], [t3 - 0.42, 0, -0.04, 0], [t3 - 0.14, 0, -0.30, -0.06], [t3 + 0.16, 0, -0.06, 0.16], [t3 + 0.5, 0, -0.09, 0.12]] if k else
                   [[0, 0, 0.0, 0], [t3 - 0.14, 0, -0.14, 0], [t3 + 0.16, 0, -0.04, 0.12]])
    full, half = (HIGH[n], MIDDLE[n]) if n not in ("mellow", "tali", "bomi") else (POSE(n, op[n]["pose"]), POSE(n, op[n]["pose"]))
    bal = tuple((16, 48, 0, 10 + 6 * q) for q in ((0, 1) if GROUP[n] % 2 else (1, 0)))
    do += [HANDS(n, (0, full), (t1 + 0.42 + d, half, 0.22), (t2 - 0.06 + d, full, 0.22), (t2 + 0.38 + d * 0.4, "fists", 0.22), (g, bal, 0.34)),
           MOVE(n, torso_pitch=[[0, 0], [t3 - 0.36, 0], [t3 - 0.10, -5], [t3 + 0.18 + d, 10], [t3 + 0.5 + d, 8]], head_nod=[[0, -4], [t3 - 0.1, 0], [t3 + 0.18 + d, -9], [s.len, -8]])]
    faces[n] = [(0, "bright" if n in ("mellow", "tali", "bomi") else "excited_talk"), (t3 - 0.12 + d * 0.5, "amazed_talk")]
for k, n in enumerate(("pado", "miso", "somi", "wobi", "tavi")):
    do.append(LOOK(n, TOP, t3 + 0.42 + 0.09 * k))
c1 = layout_cam("open")
shot(s, (1, 2, 3), [(0, c1), (s.len, c1[:5] + (c1[5] * 0.965, c1[6]))], pl, faces, do, dict(hands=[[0, -3], [max(0.05, t1 + 0.05), -2], [t2, -1]], tremble=[[0, 0], [t3 - 0.02, 0], [t3 + 0.04, 3.2], [s.len, 2.4]], ice=[[0, 0.0], [t3, 0.0], [t3 + 0.3, 0.3]], glow=0.15),
     body, ko="모두 함께 카운트다운", why="셋, 둘, ... 다음 째깍이 오지 않는다", wish=["all 15 count and cheer", "then all tip forward: the tick does not come"])
s.ev(t1 + 0.05, "the big hand jumps to ten", "loud woody TICK")
s.ev(t2, "the big hand jumps to eleven", "loud woody TICK")
s.ev(t3, "no tick: all lose their balance", "nothing at all, only soft feet in snow")

# ================================================================== 2 · the hand tries and stops
s = Shot(2)
q = max(0.5, s.len - 0.45)
shot(s, (3,), [(0, (0.25, 0.9, 5.75, 0, -3, 6.4, 24)), (s.len, (0.25, 0.9, 5.75, 0, -3, 6.1, 24))], {}, {}, [], dict(hands=-1, tremble=[[0, 4.5], [q * 0.3, 3.5], [q * 0.6, 2.0], [q, 0]], ice=[[0, 0.3], [s.len, 0.42]], glow=0.3),
     ko="바늘이 떨다가 멈춘다", why="시간이 멈췄다", wish=["the big hand one dot before the star shakes and stops"])
s.ev(0.02, "the hand shakes, weaker and weaker", "small wooden rattle, then silence")
s.ev(q + 0.1, "a blue glint runs along the hand", "one tiny glassy ping")

# ================================================================== 3 · Pado listens at the clock, Duru looks
s = Shot(3)
ck, st = s.w(4, "clock"), s.w(4, "stopped")
PA, DU = (2.95, 1.85), (-2.35, 2.75)
shot(s, (4,), [(0, (0.2, 1.2, 4.2, -4, 4, 16.2, 26)), (s.len, (0.2, 1.2, 4.2, -4, 4, 15.8, 26))],
     {"pado": (*PA, 26, {"torso.roll": -8, "head.turn": -18, "head.tilt": -12}), "duru": (*DU, -24, {"head.turn": 8, "head.nod": 4})},
     {"pado": [(0, "puffed_shut"), (ck - 0.24, "amazed_talk"), (s.e(4) + 0.08, "puffed_shut")], "duru": [(0, "concern"), (st + 0.35, "amazed")]},
     [HANDS("pado", (0, ((50, 30, 0, 30), (4, 10, 0, 14))), (ck - 0.16, ((34, 58, 0, 10), (8, 20, 0, 20)), 0.30), (s.e(4) + 0.1, ((26, 50, 0, 14), "rest"), 0.3)),
      TOUCH("pado", l=ON(-52, 2.5), at=0, until=ck - 0.20), MOVE("pado", torso_roll=[[0, 0], [ck - 0.28, 0], [ck + 0.04, 11], [ck + 0.3, 9]], head_tilt=[[0, 0], [s.w(4) - 0.1, 0], [s.w(4) + 0.10, -4], [ck - 0.2, -3], [ck + 0.1, 14]],
                                                           head_nod=[[0, 0], [ck - 0.1, 2], [ck + 0.12, -8], [s.len, -6]]),
      LOOK("pado", TOP, 0, ck - 0.22, only="eyes"), LOOK("pado", "camera", ck - 0.18, st + 0.42), LOOK("pado", TOP, st + 0.50), NOD("pado", st + 0.02, 7),
      HANDS("duru", (0, ("rest", "rest")), (st + 0.30, ((62, 0, 30, 75), "rest"), 0.32)), LOOK("duru", TOP, 0, ck + 0.30, only="eyes"), LOOK("duru", TOP, ck + 0.40), MOVE("duru", head_nod=[[0, 0], [ck + 0.35, 0], [ck + 0.65, -12]])],
     dict(hands=-1, ice=0.4, glow=0.25), {"pado": dict(hips=[[0, -0.10, -0.08, 0], [ck - 0.28, -0.10, -0.08, 0], [ck + 0.06, 0.12, 0, 0]])},
     speech=dict(SPEAK((4,), ("pado",)), smile={"pado": 0.0}, mouth={"pado": dict(shut=0.0, open=0.0, swap=dict(AH="OH", EH="OH", EE="OO", S="OO", F="OO", M="OO", rest="OO"))}),      # round mouths, no smile in them
     ko="파도가 귀를 대고 듣는다", why="시계가 멈춘 걸 안다", wish=["Pado's cheek at the clock, palm on the wood", "then he points at the dial with the arm on screen right", "Duru looks up late"])
s.ev(0.0, "Pado's palm lies on the clock", "soft tap on wood")

# ================================================================== 4 · Miso wonders; Wobi flies in: don't worry, I'll pull it
s = Shot(4)
m0, mc = s.w(5), s.w(5, "come")
d0, wr, pu = s.w(6), s.w(6, "worry"), s.w(6, "pull")
fl = d0 - 0.74
MI4, WO4 = (1.95, 8.0), (-2.05, 7.6)
ASK4 = SPEAK((5, 6), ("miso", "wobi"))
ASK4["mouth"] = dict(miso=dict(swap=dict(AH="OH", EH="OH", EE="S")), wobi=dict(swap={}))      # she wonders: small mouth, no smile in it, never sad corners. (core/lipsync.py
ASK4["smile"] = dict(miso=0.0, wobi=1.2)                             # takes "shut" and "open" of the LAST speaker for everybody in the beat: with Wobi's 0.9 she beamed)
shot(s, (5, 6), [(0, (0.95, 8.0, 3.75, 5, 1, 12.6, 25)), (fl + 0.05, (0.90, 8.0, 3.75, 5, 1, 12.4, 25)), (d0 + 0.35, (0.05, 8.0, 3.85, 5, 2, 15.8, 25)), (s.len, (0.0, 8.0, 3.9, 5, 2, 15.8, 25))],
     {"miso": (*MI4, -6, {}), "wobi": (*WO4, 24, {"lleg.swing": -14, "rleg.swing": -24, "lleg.knee": 24, "rleg.knee": 34})},
     {"miso": [(0, "worried_talk"), (s.e(5) + 0.10, "curious"), (wr + 0.30, "happy"), (pu + 0.35, "bright")],
      "wobi": [(0, "bright"), (d0 - 0.2, "gentle_talk"), (s.w(6, "i'll") - 0.16, "proud_talk"), (s.e(6, "it") + 0.10, "joy_open")]},
     [HANDS("miso", (0, "chin"), (wr + 0.34, ((44, 4, 34, 70), (44, 4, 34, 70)), 0.32), (pu + 0.30, "fists", 0.3)), LOOK("miso", (0.4, 30, 11), 0, d0 - 0.10), LOOK("miso", "wobi", d0 + 0.12), MOVE("miso", head_tilt=[[0, 4], [m0 - 0.1, 4], [m0 + 0.2, 14], [d0, 13], [d0 + 0.35, 4]], head_nod=[[0, -6], [mc, -6], [mc + 0.14, -11], [d0 + 0.2, -3], [pu + 0.36, -2], [pu + 0.50, 7], [pu + 0.72, -3]]),
      FLY("wobi", (0, -5.2, 0.6, 5.2), (fl, -4.6, 0.6, 4.6), (d0 - 0.02, -0.20, 0.0, 0.62), (d0 + 0.3, 0.0, 0, 0.80), (s.w(6, "i'll") - 0.05, 0, 0, 0.72), (s.len - 0.16, 0, 0, 0.95), (s.len, -0.15, -0.3, 1.35), until=s.len + 0.1),
      HANDS("wobi", (0, "wide"), (d0 - 0.05, ((40, 30, 0, 30), (56, 30, 0, 24)), 0.3), (s.w(6, "i'll") - 0.14, ("me", "wide"), 0.28), (pu - 0.14, ((30, 72, 0, 20), "fists"), 0.28)),
      LOOK("wobi", "miso", 0, pu - 0.05), LOOK("wobi", TOP, pu + 0.32, 9), MOVE("wobi", torso_roll=[[0, -12], [d0 - 0.2, -14], [d0 + 0.25, 8], [pu - 0.2, 6], [pu + 0.1, 0]], head_nod=[[0, 0], [wr - 0.05, 0], [wr + 0.12, 9], [wr + 0.36, 0], [pu - 0.02, 2], [pu + 0.14, -9], [s.len, -6]])],
     dict(hands=-1, ice=0.4, glow=0.35), {"miso": dict(hips=[[0, 0, 0, 0], [mc - 0.1, 0, -0.04, 0], [mc + 0.12, 0.05, 0.0, 0], [d0 + 0.2, 0, -0.03, 0]])}, free=("wobi",),
     speech=ASK4,
     ko="미소가 걱정, 워비가 달랜다", why="새해가 올까? 걱정 마!", wish=["Miso: hands under the chin, looks up", "Wobi flies in on the right, turns to Miso, hand out to her", "then points up to the clock"])
s.ev(fl + 0.1, "Wobi flies in", "soft flaps")

# ================================================================== 5 · he pulls
# He hangs beside the dial on screen right, both hands on the big hand, feet against the rim, and leans back: seen from the side, so that
# his arms, the hand of the clock and its 12 lie open.
s = Shot(5)
oof = s.w(6, "oof")
HP = lambda r, k=0: (lambda p: (p[0] - 0.05 * k, p[1] + 0.14, p[2]))(N.hand_point(-1, r))      # noqa: E731
WY = -138
WLEG = {"lleg.swing": 46, "rleg.swing": 62, "lleg.knee": 18, "rleg.knee": 34}      # the feet push against the dial


def HANG(lean, arm=1.22, r=1.10):
    """where his feet are (x, y, z) when he hangs with straight arms on the big hand, leaning back by so many degrees"""
    up = 4.0 + 0.75 * lean                                        # the further back, the lower he hangs: the arms stay clear of his belly
    k = L.heights.size_of("wobi")                                 # in the air a body turns round its shoulders' height (3 studs), not round the hips
    zs, m, a, t = L.shoulder("wobi", dict(at=(0, 0), yaw=0, pose={}), 1)[2] - 3.0 * k, HP(r), math.radians(up), math.radians(WY)
    ys, zs = -zs * math.sin(math.radians(lean)), 3.0 * k + zs * math.cos(math.radians(lean))
    y, z = ys + arm * math.cos(a), zs + arm * math.sin(a)
    return round(m[0] + math.sin(t) * y, 3), round(m[1] - math.cos(t) * y, 3), round(m[2] - z, 3)


WP = HANG(0)[:2]


def TUG(*keys):
    """FLY keys of a pull: [(t, lean)]"""
    return [(t, HANG(v)[0] - WP[0], HANG(v)[1] - WP[1], HANG(v)[2]) for t, v in keys]


grab = 0.32
HOLD5 = ((84, 10, 0, 4), (84, 10, 0, 4))
P5 = (0.52, 0.87, oof + 0.04)                                     # three pulls, the last one on the word
LEAN5 = [(grab - 0.02, 4), (P5[0] - 0.02, 8), (P5[0] + 0.17, 30), (P5[1] - 0.02, 17), (P5[1] + 0.16, 33), (P5[2] - 0.02, 20), (P5[2] + 0.18, 40), (s.len, 37)]
C5 = (-0.45, 0.9, 5.35, -34, 2, 11.8, 28)
shot(s, (6,), [(0, C5), (s.len, C5[:5] + (11.2, 28))],
     {"wobi": (*WP, WY, {**WLEG, "head.turn": 50})}, {"wobi": [(0, "curious"), (grab + 0.10, "puffed_shut"), (oof - 0.12, "puffed_talk")]},
     [FLY("wobi", (0, -1.3, 0.5, HANG(0)[2] - 0.9), *TUG(*LEAN5), until=s.len + 0.1, flap=0),
      HANDS("wobi", (0, "wide"), (grab - 0.24, HOLD5, 0.24)), TOUCH("wobi", l=HP(0.99), r=HP(1.21), at=grab, until=9, ease=0.16),
      MOVE("wobi", torso_pitch=[[0, 4]] + [[t, -v] for t, v in LEAN5], head_tilt=[[0, 0], [P5[0] + 0.17, 7], [P5[1], 3], [P5[1] + 0.16, 8], [P5[2], 3], [P5[2] + 0.18, 11]], head_nod=[[0, 0], [grab, 0], [P5[0] + 0.17, 2], [P5[1], 3], [P5[1] + 0.16, 2], [P5[2], 6], [P5[2] + 0.18, 2], [s.len, 4]]),
      {"who": "wobi", "do": "eyes_open", "at": 0.3, "until": round(oof - 0.10, 3)}, {"who": "wobi", "do": "blink", "at": round(oof - 0.02, 3), "dur": 0.34}, EYES("wobi", 24, 4, 0, grab + 0.5), LOOK("wobi", "camera", oof - 0.1, only="eyes")],
     dict(hands=-1, ice=0.45, glow=0.35, tremble=[[0, 0], [oof, 0], [oof + 0.1, 0.8], [oof + 0.35, 0]]), free=("wobi",), ko="워비가 바늘을 당긴다", why="꿈쩍도 안 한다", wish=["both wings on the big hand, feet against the clock, body beside the dial", "whole body leans back to screen right"])
s.ev(grab + 0.06, "Wobi takes the big hand", "small icy tick")
s.ev(oof, "he pulls with all his strength", "wood creak")

# ================================================================== 6 · It's stuck! and down he slides
s = Shot(6)
k0, k1 = s.w(6, "stuck"), s.e(6)
q6 = max(0.0, min(1.0, (s.len - 1.05) / 1.10))                   # a short shot slides sooner and faster
sl = max(k0 + 0.16 + q6 * (k1 - k0 - 0.10), 0.50 + 0.12 * q6)
ld = sl + 0.34 + 0.18 * q6
WD = (-1.20, 2.55)
LEAN6 = [(0, 37), (k0 - 0.1, 30), (k0 + 0.1, 22), (sl, 26)]
C6 = lambda z, el, hp: (-0.45, 1.1, z, -28, el, hp, 28)      # noqa: E731
shot(s, (6,), [(0, C6(5.35, 2, 12.0)), (sl, C6(5.25, 3, 12.0)), (ld + 0.12, C6(3.5, 7, 12.6)), (s.len, C6(3.4, 7, 12.4))],
     {"wobi": (*WP, WY, {**WLEG, "head.turn": 62})}, {"wobi": [(0, "amazed_talk"), (max(k1 + 0.06, sl), "amazed"), (ld - 0.05, "gasp"), (ld + 0.42, "shy_smile")]},
     [FLY("wobi", *TUG(*LEAN6), (ld, WD[0] - WP[0], WD[1] - WP[1], 0.30), (ld + 0.10, WD[0] - WP[0], WD[1] - WP[1], -0.42), (ld + 0.24, WD[0] - WP[0], WD[1] - WP[1], -0.30), (s.len, WD[0] - WP[0], WD[1] - WP[1], -0.32), flap=0),
      HANDS("wobi", (0, HOLD5), (sl + 0.04, "wide", 0.26), (ld + 0.20, ((34, 12, 30, 40), (34, 12, 30, 40)), 0.3)), TOUCH("wobi", l=HP(0.99), r=HP(1.21), at=0, until=sl, ease_out=0.22),
      MOVE("wobi", torso_pitch=[[t, -v] for t, v in LEAN6] + [[ld, -8], [ld + 0.14, 4], [ld + 0.4, -4]], root_yaw=[[0, 0], [sl, 0], [ld, 100]], head_turn=[[0, 0], [sl, 0], [ld, -58]], head_tilt=[[0, 8], [k0, 4], [sl, 6], [ld, 0], [ld + 0.42, 0], [ld + 0.66, 12]], head_nod=[[0, 4], [k0 - 0.08, 5], [k0 + 0.08, 18], [k0 + 0.3, 10], [ld, -6], [ld + 0.12, 8], [ld + 0.40, 0]],
           lleg_swing=[[0, 0], [sl + 0.1, 10], [ld, 72]], rleg_swing=[[0, 0], [sl + 0.1, 8], [ld, 58]], lleg_raise=[[0, 0], [ld, 16]], rleg_raise=[[0, 0], [ld, 16]], lleg_knee=[[0, 0], [ld - 0.1, -20]], rleg_knee=[[0, 0], [ld - 0.1, -36]],
           root_squash=[[0, 0], [ld - 0.02, 0], [ld + 0.08, 0.12], [ld + 0.26, -0.03], [ld + 0.42, 0]]), LOOK("wobi", "camera", 0, sl + 0.1, only="eyes"), EYES("wobi", 0, 26, ld + 0.14, ld + 0.60), LOOK("wobi", "camera", ld + 0.64)],
     dict(hands=-1, ice=0.45, glow=0.35, lumps=[[round(ld - 0.30, 3), WD[0], WD[1] - 0.1, 7.6, 4.25]]), free=("wobi",), ko="안 움직여! 주르륵", why="힘으로는 안 된다", wish=["he hangs from the hand and says it to us", "slides down the front, sits in the snow", "snow on his head, he smiles"])
s.ev(sl, "he slips and slides down the clock", "one smooth wooden slide")
s.ev(ld, "he sits down in the snow", "soft snow flop")
s.ev(ld + 0.15, "a lump of snow lands on his head", "small soft plop")

# ================================================================== 7, 8 · three at the winding key
KX, KY = N.KEY


def by_key(a, side, back=1.5, out=0.25):
    """stands behind the wing `side` of a key turned by a degrees, on the side from which he pushes it round, `back` from it, `out` further along it -> (x, y, yaw)"""
    r = math.radians(a)
    u, v = side * (N.KEY_R + out), -side * back
    return KX + math.cos(r) * u - math.sin(r) * v, KY + math.sin(r) * u + math.cos(r) * v, a if side > 0 else a - 180


def GRIP(keys, side, r=1.55, off=0.20, spread=0.30, z=0.46):
    """two hands on a loop of the key while it turns: keys = [[t, deg], ...] of the key -> (left, right) ways for TOUCH. side 0 = the rider on top, a hand on each loop beside her"""
    out = []
    ts = sorted({round(k[0] + (k2[0] - k[0]) * q / 5, 3) for k, k2 in zip(keys, keys[1:]) for q in range(6)})
    for h in (-1, 1):                                            # his left hand is further to the right of the picture
        if side:
            out.append([(t, N.key_point(ny_at(keys, t), side * (r - h * side * spread * side), N.KEY_Z + z, -side * off)) for t in ts])
        else:
            out.append([(t, N.key_point(ny_at(keys, t), h * 0.88, N.KEY_Z + N.KEY_HZ + 0.12, 0.12)) for t in ts])
    return out


import newyearplay as NYPL  # noqa: E402
ny_at = NYPL._at

# All six hands hold the key: Bomi and Tori push a wing each, Sori rides on top, a hand on each loop, and throws her weight into it.
SIT = {"lleg.swing": 70, "rleg.swing": 66, "lleg.raise": 10, "rleg.raise": 10, "lleg.knee": 60, "rleg.knee": 64, "torso.pitch": 3, "head.nod": -4}
SEAT = N.KEY_Z + N.KEY_HZ + 0.16                                    # the top of the key
RIDER = dict(SIT, **{"z": SEAT - 1.0})
FWD = 0.0                                                          # in the air a body turns round its shoulders: so much before the shaft her hips sit on it


def RIDE(keys, until):
    """Sori on top goes round with the key"""
    p = lambda t: (math.cos(math.radians(ny_at(keys, t))) * FWD, math.sin(math.radians(ny_at(keys, t))) * FWD)      # noqa: E731
    ts = [round(q / 12, 3) for q in range(int(until * 12) + 2)]
    return [MOVE("sori", root_ground=[[0, -1]], root_yaw=[[t, ny_at(keys, t) - keys[0][1]] for t in ts], root_x=[[t, p(t)[0] - p(0)[0]] for t in ts], root_y=[[t, p(t)[1] - p(0)[1]] for t in ts])]


TB, BB, BO = 1.05, 0.95, 1.12                                     # how far behind the wing Tori and Bomi stand: arms stretched, hands on the loop are seen


# Bomi's brow must not come through Sori's cheek (their heads stood 0.6 deep in each other): Sori leans back on the key, Bomi stands a little further out and more upright
SORI_BACK, BOMI_BACK, BOMI_OUT = -12, -9, (0.12, 0.10)


def AT_KEY(a, dyaw):
    """the three places at a key turned by a degrees"""
    return {"tori": (*by_key(a, 1, TB, 0.50), {"head.turn": -22}), "bomi": (*by_key(a, -1, BB + BOMI_OUT[0], BO + BOMI_OUT[1])[:2], a - 180 + 78, {"head.turn": 58}), "sori": (KX + FWD * math.cos(math.radians(a)), KY + FWD * math.sin(math.radians(a)), a + dyaw, dict(RIDER, **{"head.turn": -16, "torso.roll": 15, "head.tilt": 9, "torso.pitch": 3 + SORI_BACK, "head.nod": -4 - 0.5 * SORI_BACK}))}


s = Shot(7)
b0, rd, psh = s.w(7), s.w(7, "ready"), s.w(7, "push")
go = psh + 0.12
A7, D7 = 36.0, 10.0
K7 = [[0, A7], [round(go, 3), A7], [round(max(go + 0.2, s.len), 3), A7 + D7], [9.0, A7 + D7]]
gb, gt, gs = GRIP(K7, -1, 1.58, 0.20, 0.14, 0.62), GRIP(K7, 1, 1.62, 0.20, 0.14, 0.22), GRIP(K7, 0)
LEANS = lambda who, v=13, d=0: MOVE(who, torso_pitch=[[0, 8 + d], [go - 0.34, 8 + d], [go - 0.10, 2 + d], [go + 0.16, v + d], [s.len + 0.3, v + 2 + d]])      # noqa: E731
C7 = (KX - 0.30, 1.0, 4.3, 22, 22, 17.9, 28)
shot(s, (7,), [(0, C7), (s.len, C7[:5] + (17.4, 28))], AT_KEY(A7, 0),
     {"bomi": [(0, "bright"), (b0 - 0.15, "gentle_talk"), (rd - 0.16, "curious_talk"), (psh - 0.16, "excited_talk"), (s.e(7) + 0.1, "bright")], "tori": [(0, "happy"), (b0 + 0.45, "bright"), (psh + 0.25, "joy_open")], "sori": [(0, "happy"), (b0 + 0.3, "curious"), (rd + 0.25, "amazed"), (psh + 0.25, "bright")]},
     [{"who": "bomi", "do": "eyes_open", "at": rd - 0.1, "until": s.len}, TOUCH("bomi", *gb), TOUCH("tori", *gt), RIDE(K7, 9), TOUCH("sori", *gs), LEANS("bomi", 11, BOMI_BACK), LEANS("tori", 13),
      LOOK("bomi", "tori", 0, rd - 0.30, only="eyes"), LOOK("bomi", "camera", rd - 0.25, only="eyes"), LOOK("tori", "bomi", 0.25, psh + 0.1, only="eyes"), LOOK("sori", "bomi", 0.35, psh + 0.2, only="eyes"), LOOK("tori", "camera", psh + 0.2, only="eyes"),
      MOVE("bomi", head_tilt=[[0, 4], [rd - 0.1, 4], [rd + 0.15, 12], [psh - 0.05, 2]], head_nod=[[0, -6], [b0 + 0.02, -6], [b0 + 0.2, -11], [psh - 0.1, -10], [psh + 0.1, 0], [psh + 0.4, -14]]), NOD("tori", rd + 0.32, 8, -6),
      MOVE("sori", torso_pitch=[[0, 0], [go - 0.30, 0], [go - 0.06, -12], [go + 0.18, 8], [s.len + 0.3, 5]], head_nod=[[0, -6], [rd + 0.30, -6], [rd + 0.42, 3], [rd + 0.62, -6]]),
      {"who": "bomi", "do": "shape", "shape": "blow", "keys": [[0, 0], [round(max(0.05, psh - 0.18), 3), 0], [round(psh + 0.08, 3), 0.7], [round(psh + 0.5, 3), 0]]}],
     dict(hands=-1, ice=0.45, glow=0.35, key=K7), free=("sori",), body={n: dict(hips=[[0, 0, -0.05, 0], [go - 0.15, 0, -0.12, -0.05], [go + 0.16, 0, -0.18, 0.10], [s.len + 0.3, 0, -0.20, 0.14]]) for n in ("bomi", "tori")},
     ko="태엽을 셋이 함께", why="보미: 준비, 밀어!", wish=["six hands on the key: Bomi and Tori push a wing each, Sori rides on top, a hand on each loop", "all lean in on Push"])
s.ev(go + 0.06, "the key starts to turn", "first wooden clack")

s = Shot(8)
t_go, t_end = 0.0, round(min(1.25, s.len - 0.72), 3)
A8, D8 = A7 + 6.0, 46.0
K8 = [[0, A8]] + [[round(t_go + (t_end - t_go) * q, 3), A8 + D8 * v] for q, v in ((0.30, 0.31), (0.36, 0.33), (0.63, 0.65), (0.70, 0.67), (1.0, 1.0))] + [[9.0, A8 + D8]]
P8 = AT_KEY(A8, 0)
body = {n: ROUND(*P8[n][:3], D8, t_go, t_end, max(3, round((t_end - t_go) / 0.21))) for n in ("bomi", "tori")}
rot = lambda p, d: (KX + (p[0] - KX) * math.cos(math.radians(d)) - (p[1] - KY) * math.sin(math.radians(d)), KY + (p[0] - KX) * math.sin(math.radians(d)) + (p[1] - KY) * math.cos(math.radians(d)))      # noqa: E731
gb, gt, gs = GRIP(K8, -1, 1.58, 0.20, 0.14, 0.62), GRIP(K8, 1, 1.62, 0.20, 0.14, 0.22), GRIP(K8, 0)
lf = t_end + 0.14
UP = lambda who, v0, v1, p, d=0: MOVE(who, head_turn=[[0, v0], [t_end - 0.3, v0], [t_end + 0.22, v1]], head_nod=[[0, -8], [t_end, -8], [t_end + 0.2, -12], [lf + 0.16, -8], [lf + 0.24, 4], [lf + 0.5, -6]], torso_pitch=[[0, p], [t_end, p], [t_end + 0.22, 6 + d]])      # noqa: E731
LUMP = [[round(lf + d, 3), *[round(v, 2) for v in rot(P8[n], D8)], 8.9 if z < 6 else 11.0, z] for d, n, z in ((-0.20, "bomi", 5.1), (-0.12, "tori", 4.4), (-0.06, "sori", 6.8))]
shot(s, (), [(0, (KX - 0.25, 1.0, 4.3, 52, 29, 17.0, 28))]      # the camera stands still: what turns are the three and the key
     , P8,
     {"bomi": [(0, "bright"), (t_end + 0.05, "curious"), (lf + 0.28, "amused")], "tori": [(0, "bright"), (t_end + 0.1, "curious"), (lf + 0.34, "amused")], "sori": [(0, "joy_open"), (t_end + 0.08, "curious"), (lf + 0.40, "amused")]},
     [{"who": "bomi", "do": "shape", "shape": "blow", "keys": [[0, 0], [9, 0]]},      # the trunk stays curled low: left alone, the light model lifts it over Sori's face
      TOUCH("bomi", *gb), TOUCH("tori", *gt), RIDE(K8, s.len + 0.2), TOUCH("sori", *gs), UP("bomi", 0, 4, 14 + BOMI_BACK, BOMI_BACK), UP("tori", 6, 0, 18),
      MOVE("sori", head_turn=[[0, 0], [t_end, 0], [t_end + 0.25, 6]], head_nod=[[0, -4], [t_end, -4], [t_end + 0.2, -12], [lf + 0.18, -6], [lf + 0.26, 7], [lf + 0.5, -4]], torso_roll=[[0, 0], [t_end * 0.4, 6], [t_end, 7], [t_end + 0.14, -6], [t_end + 0.4, 0]])] +
     [EYES(n, 0, 24, t_end + 0.08, lf + 0.3) for n in ("bomi", "tori", "sori")] + [LOOK("sori", "bomi", lf + 0.42, only="eyes")],
     dict(hands=-1, ice=0.45, glow=0.35, key=K8, lumps=LUMP), body, free=("sori",),
     ko="빙글빙글 · 위에서", why="태엽은 도는데 시계는 안 간다", wish=["two walk round with the key, the third rides on top, six hands on it all the time", "snow on three heads, they laugh"])
for k in range(3):
    s.ev(t_go + (t_end - t_go) * (0.15 + 0.33 * k), "the key turns", "clack")
s.ev(t_end, "the key stops", "wooden clunk")
s.ev(lf + 0.2, "snow falls on three heads", "three soft flops, small laugh without words")

# ================================================================== 9 · Moko's idea
s = Shot(9)
h0, mb, dn = s.w(8), s.w(8, "maybe"), s.w(8, "dance")
bmk, mvm = TICKTOCK("moko", dn + 0.06, "kKkK", late=0.0, size=0.8)
mvm[0] = HANDS("moko", (0, ("hold", "think")), (mb - 0.12, ("open", "belly"), 0.28), (dn - 0.06, ("belly", "clock"), 0.24), (dn + 0.44, ("clock", "belly"), 0.24), (dn + 0.94, ("belly", "clock"), 0.24))
MK9, LO9 = (1.95, 8.0), (-2.15, 6.6)
shot(s, (8,), [(0, (0.1, 7.0, 3.75, 0, 4, 15.4, 27)), (s.len, (0.1, 7.0, 3.75, 0, 4, 15.0, 27))],
     {"moko": (*MK9, 8, {"head.tilt": 12, "head.turn": 6}), "lolo": (*LO9, -12, {})},
     {"moko": [(0, "curious"), (h0 - 0.18, "curious_talk"), (mb - 0.16, "excited_talk"), (s.e(8) + 0.1, "bright")], "lolo": [(0, "curious"), (mb + 0.35, "kind"), (dn + 0.30, "amazed")]},
     mvm + [MOVE("moko", head_tilt=[[0, 0], [mb - 0.2, 0], [mb + 0.05, -14]], head_nod=[[0, 4], [mb - 0.15, 4], [mb + 0.08, -6]]), EYES("moko", -20, 22, 0, mb - 0.18), LOOK("moko", "lolo", mb - 0.05, dn - 0.20), LOOK("moko", "camera", dn - 0.12),
            LOOK("lolo", "moko", 0.25, dn + 0.55), LOOK("lolo", "camera", dn + 0.62), HANDS("lolo", (0, ("rest", "belly")), (dn + 0.24, ((58, 20, 10, 84), (58, 20, 10, 84)), 0.28)), MOVE("lolo", head_tilt=[[0, -5], [mb + 0.3, -5], [mb + 0.6, 8]], root_squash=[[0, 0], [dn + 0.16, 0.05], [dn + 0.30, -0.05], [dn + 0.5, 0]])],
     dict(hands=-1, ice=0.45, glow=0.4), {"moko": bmk}, ko="모코: 춤추고 싶은가 봐", why="재미있는 생각", wish=["Moko thinks, hand at his chin", "on dance he swings like a pendulum", "Lolo is delighted"])
s.ev(dn, "Moko starts to sway", "music begins: wood blocks and a small bell, 120 beats a minute")

# ================================================================== 10 · the Tick-Tock Dance
s = Shot(10)
DB = 0.5
steps = "kKwpkKwp"[:max(4, int((s.len - 0.10) / DB))]
t0 = 0.10
DP = {"moko": (4.5, 9.0, 10), "lolo": (2.15, 4.0, 4), "nubi": (-1.95, 4.0, -4), "duru": (-4.9, 9.0, -10)}
body, do = {}, []
BIG = dict(out=(8, 76, 0, 6), pop=(38, 74, 0, 10))                  # the hands of the clock: level with the shoulders, so that they are seen from far
for n, k in dict(moko=dict(size=1.15, spin=3), lolo=dict(size=0.95), nubi=dict(size=1.0, mirror=True), duru=dict(size=0.72, late=0.16)).items():
    if n == "nubi":                                                # the other way round; he notices on beat 5 and goes with them
        b1, m1 = TICKTOCK(n, t0, "".join({"k": "K", "K": "k"}.get(c, c) for c in steps[:4]) + steps[4:], size=1.0, **BIG)
    else:
        b1, m1 = TICKTOCK(n, t0, steps, **k, **BIG)
    body[n] = b1
    do += m1
t5 = t0 + 4 * DB
endt = t0 + (len(steps) - 1) * DB + 0.26
do += [LOOK("nubi", "lolo", t5 - 0.22, t5 + 0.20)] + [LOOK(n, "camera", 0, endt) for n in ("moko", "lolo", "duru")] + [LOOK(n, TOP, endt + 0.05 * k) for k, n in enumerate(("moko", "lolo", "duru"))] + [LOOK("nubi", "camera", 0, t5 - 0.25), LOOK("nubi", "camera", t5 + 0.25, endt + 0.1)]
shot(s, (), [(0, (0, 6.0, 3.7, 0, 15, 25.8, 28))], DP,
     {"moko": [(0, "joy_open"), (1.0, "bright"), (1.45, "joy_open")], "lolo": [(0, "amazed"), (0.9, "kind"), (1.5, "amazed")], "nubi": [(0, "focus" if "focus" in EXPR else "curious"), (t5 - 0.20, "amazed"), (t5 + 0.14, "amused")], "duru": [(0, "happy"), (0.8, "joy"), (1.55, "bright")]},
     do, dict(hands=-1, ice=0.45, glow=0.45), body, ko="똑딱 춤", why="팔이 시곗바늘", wish=["four friends sway like a pendulum, arms are clock hands", "one goes the other way and laughs"])
for i in range(len(steps)):
    s.ev(t0 + i * DB, "the dancers land on the beat", "steps in snow, music goes on")
s.ev(endt + 0.1, "they stop and look up at the clock", "music stops")

# ================================================================== 11 · Somi: wait... look!
s = Shot(11)
wt, lk = s.w(9), s.w(9, "look")
SO, MO = (2.45, 2.7), (-2.65, 3.0)
shot(s, (9,), [(0, (0.0, 1.9, 4.6, 0, 1, 16.8, 27)), (s.len, (0.0, 1.9, 4.7, 0, 1, 16.2, 27))],
     {"somi": (*SO, 14, {"torso.pitch": 8, "torso.roll": -6, "head.turn": -4}), "moko": (*MO, -18, {"head.turn": 6})},
     {"somi": [(0, "curious"), (wt - 0.16, "curious_talk"), (lk - 0.20, "amazed_talk"), (s.e(9, "look") + 0.1, "amazed")], "moko": [(0, "bright"), (wt + 0.28, "curious"), (lk + 0.32, "gasp"), (lk + 0.85, "amazed")]},
     [HANDS("somi", (0, ("stop", "rest")), (lk - 0.20, ((52, 66, 0, 0), "rest"), 0.30)), MOVE("somi", torso_pitch=[[0, 0], [lk - 0.25, 0], [lk, -8]], torso_roll=[[0, 0], [lk - 0.25, 0], [lk, 10]], head_tilt=[[0, -12], [lk - 0.2, -12], [lk + 0.08, 6]]), LOOK("somi", TOP, 0, lk - 0.15, only="eyes"), LOOK("somi", "moko", lk - 0.10, lk + 0.34), LOOK("somi", TOP, lk + 0.42),
      HANDS("moko", (0, ("clock", "belly")), (wt + 0.25, ("rest", "belly"), 0.30), (lk + 0.30, ("rest", "chin"), 0.3)), LOOK("moko", "somi", wt + 0.22, lk + 0.26), LOOK("moko", TOP, lk + 0.34), MOVE("moko", torso_roll=[[0, -8], [wt + 0.2, -8], [wt + 0.5, 0]])],
     dict(hands=-1, ice=[[0, 0.55], [s.len, 0.8]], glow=0.45), ko="소미가 가리킨다", why="아! 얼었다", wish=["Somi points at the dial with the arm on screen right", "Moko lowers his arms and looks"])
s.ev(lk - 0.1, "blue light shines on the dial", "one light glass bell")

# ================================================================== 12 · It's frozen!
s = Shot(12)
shot(s, (9,), [(0, (0.28, 0.9, 5.75, -8, 1, 5.4, 22)), (s.len, (0.28, 0.9, 5.75, -8, 1, 5.0, 22))], {}, {}, [], dict(hands=-1, ice=1.0, glow=0.35, tremble=[[0, 0], [0.34, 0], [0.42, 2.2], [0.7, 0]]),
     ko="얼음!", why="바늘이 꽁꽁", wish=["clear blue ice round the big hand"])
s.ev(0.36, "the hand gives one tiny shake inside the ice", "soft ice crackle")

# ================================================================== 13 · Poor clock, you're cold!
s = Shot(13)
po, cl, yo, co = s.w(10), s.w(10, "clock"), s.w(10, "you're"), s.w(10, "cold")
TA = (2.81, 1.77)                                                   # so far off that the arm is straight: a bent elbow lets his skin out of the sleeve
p0, p1 = ON(-42, 2.55), ON(-42, 2.80, 0.05)
pat = [(0.0, p1), (max(0.10, po - 0.16), p0), (yo - 0.34, p0), (yo - 0.18, p1), (yo - 0.04, p0), (co - 0.20, p1), (co - 0.02, p0), (9.0, p0)]
shot(s, (10,), [(0, (1.45, 1.6, 4.1, 16, 3, 13.0, 25)), (s.len, (1.4, 1.6, 4.05, 16, 3, 12.2, 25))],
     {"tavi": (*TA, 30, {"head.turn": -14, "torso.pitch": 3})}, {"tavi": [(0, "curious"), (po - 0.20, "gentle_talk"), (s.e(10, "cold") + 0.1, "touched")]},
     [HANDS("tavi", (0, ((60, 30, 0, 20), (34, 0, 36, 34))), (cl + 0.02, ((60, 30, 0, 20), (56, 0, 46, 40)), 0.30)), TOUCH("tavi", l=pat), MOVE("tavi", head_tilt=[[0, -4], [po - 0.1, -4], [po + 0.2, -13], [co, -14]], head_nod=[[0, -2], [cl - 0.05, -2], [cl + 0.1, 7], [cl + 0.35, 0], [co - 0.03, 0], [co + 0.12, 7], [co + 0.36, 1]], torso_pitch=[[0, 0], [yo, 2], [co + 0.1, 7]],
                                                                                                                       torso_twist=[[0, 0], [max(0.14, po - 0.10), 0], [max(0.19, po - 0.05), 3], [max(0.25, po + 0.01), -3], [max(0.31, po + 0.07), 2], [max(0.38, po + 0.14), 0]]),
      LOOK("tavi", TOP, 0, cl + 0.16), LOOK("tavi", "camera", cl + 0.24, yo - 0.1), LOOK("tavi", TOP, yo)],
     dict(hands=-1, ice=1.0, glow=0.4), {"tavi": dict(hips=[[0, 0, 0, 0], [co, 0, -0.06, 0.10]])}, ko="타비가 토닥토닥", why="시계야, 춥구나", wish=["palm on the wood, he shivers, then pats twice", "his face is soft and sorry"])
s.ev(max(0.10, po - 0.16), "Tavi's palm on the cold clock", "soft touch, tiny shiver")
s.ev(yo - 0.04, "pat", "warm wooden pat")
s.ev(co - 0.02, "pat", "warm wooden pat")

# ================================================================== 14 · the hug, the drop, Hey! It's melting!
s = Shot(14)
he, im, ml = s.w(10, "hey"), s.w(10, "it's"), s.w(10, "melting")
dr = he - 0.52
TH = (1.62, 1.12)
DROP14 = (-0.16, 5.62)                                            # the lower edge of the ice on the big hand
NEAR, FAR = (lambda off=0.0: ON(-6, 2.42, off)), (lambda off=0.0: ON(-100, 2.3, off))      # the near hand lies on the red front, right over the heart
shot(s, (10,), [(0, (1.05, 1.6, 4.15, -12, 4, 12.2, 25)), (s.len, (1.05, 1.6, 4.3, -12, 4, 11.8, 25))],
     {"tavi": (*TH, 84, {"head.turn": -52, "torso.pitch": 9, "head.tilt": -14, "head.nod": -3})}, {"tavi": [(0, "touched"), (dr + 0.18, "curious"), (he - 0.20, "amazed_talk"), (ml - 0.16, "excited_talk"), (s.e(10) + 0.10, "joy_open")]},
     [TOUCH("tavi", l=[(0, FAR(0.3)), (0.30, FAR()), (9, FAR())], r=[(0, NEAR(0.45)), (0.30, NEAR()), (9, NEAR())], until=ml - 0.02, ease_out=0.28),
      HANDS("tavi", (0, ("hold", "hold")), (ml, ((40, 62, 0, 8), (40, 62, 0, 8)), 0.30)), {"who": "tavi", "do": "blink", "at": 0.24, "dur": 0.90}, {"who": "tavi", "do": "eyes_open", "at": 0.96, "until": s.len},
      MOVE("tavi", head_tilt=[[0, 0], [0.34, -6], [dr + 0.1, -5], [dr + 0.3, 6], [he, 12], [ml, 20]], head_nod=[[0, 0], [0.34, 5], [dr + 0.05, 4], [dr + 0.28, 6], [he - 0.18, 4], [he, -9], [ml - 0.05, -8], [ml + 0.1, 3], [ml + 0.35, -7]], torso_pitch=[[0, 0], [0.34, 4], [ml - 0.10, 3], [ml + 0.16, -7]],
           root_squash=[[0, 0], [0.24, 0.02], [0.42, 0.07], [0.80, 0.02], [he - 0.16, 0.04], [he + 0.02, -0.03], [he + 0.25, 0]], head_turn=[[0, 0], [ml - 0.2, 0], [ml + 0.1, 8]]),
      EYES("tavi", 34, -10, dr + 0.10, he - 0.22), LOOK("tavi", TOP, he - 0.12, ml - 0.25, only="eyes"), LOOK("tavi", "camera", ml - 0.12)],
     dict(hands=-1, ice=[[0, 1.0], [dr, 0.95], [s.len, 0.8]], glow=[[0, 0.4], [0.5, 0.55], [dr, 0.7], [s.len, 0.75]], drops=[[round(dr, 3), DROP14[0], DROP14[1]], [round(ml + 0.05, 3), DROP14[0] + 0.05, DROP14[1] - 0.1]]), {"tavi": dict(hips=[[0, 0, -0.04, -0.06], [0.30, 0, -0.04, 0.10], [ml - 0.1, 0, -0.04, 0.10], [ml + 0.16, 0, 0, -0.06]])},
     ko="꼭 안아 준다, 똑!", why="어? 녹는다!", wish=["the near arm round the red front over the heart, cheek at the clock, eyes shut: he hugs it", "a drop falls from the ice of the hand, he looks after it", "then surprise and joy, the arm stays till melting"])
s.ev(0.30, "Tavi hugs the clock", "soft fur on wood, low warm hum begins")
s.ev(dr, "a drop falls", "one clear drop")
s.ev(ml + 0.05, "a second drop", "second drop, a little higher")

# ================================================================== 15 · It likes hugs! Let's all hug it!
s = Shot(15)
lh, hg, al, hi2 = s.w(11), s.w(11, "hugs"), s.w(11, "all"), W0[11][1].index("hug")
SM, NB, PD = (0.1, 8.0), (-3.35, 5.2), (3.35, 5.2)
shot(s, (11,), [(0, (0.0, 6.5, 3.4, 0, 8, 18.4, 27)), (s.len, (0.0, 6.5, 3.4, 0, 8, 17.8, 27))],
     {"somi": (*SM, 0, {}), "nubi": (*NB, 18, {}), "pado": (*PD, -18, {})},
     {"somi": [(0, "bright"), (lh - 0.1, "excited_talk")], "nubi": [(0, "curious"), (hg + 0.25, "amazed"), (al + 0.45, "bright")], "pado": [(0, "curious"), (hg + 0.38, "bright"), (al + 0.30, "joy_open")]},
     [HANDS("somi", (0, ("chin", "chin")), (hg - 0.20, ((52, 2, 40, 74), (52, 2, 40, 74)), 0.28), (al - 0.30, "open", 0.30), (s.len - 0.30, ((30, 62, 0, 8), (30, 62, 0, 8)), 0.26)), LOOK("somi", "pado", 0, hg - 0.05), LOOK("somi", "nubi", hg + 0.15, al - 0.1), LOOK("somi", "camera", al),
      MOVE("somi", head_tilt=[[0, 8], [hg - 0.1, 8], [hg + 0.2, -10], [al, 0]], head_nod=[[0, 0], [hg - 0.06, 0], [hg + 0.08, 8], [hg + 0.32, -2], [al - 0.05, -2], [al + 0.10, 8], [al + 0.32, -3]]),
      LOOK("nubi", "somi", 0.18, al + 0.2), LOOK("pado", "somi", 0.10, al + 0.2), HANDS("nubi", (0, "rest"), (hg + 0.30, ("give", "give"), 0.3), (al + 0.42, MIDDLE["nubi"], 0.3)), HANDS("pado", (0, "rest"), (hg + 0.40, "fists", 0.28), (al + 0.30, MIDDLE["pado"], 0.28)), NOD("pado", hg + 0.42, 9)],
     dict(hands=-1, ice=0.8, glow=0.6), {"somi": dict(jumps=[[al - 0.06, al + 0.26, 0.30, 0.4]]), "pado": dict(jumps=[[al + 0.34, al + 0.64, 0.28, 0.4]]), "nubi": dict(hips=[[0, 0, 0, 0], [al + 0.4, 0, -0.05, 0], [al + 0.6, 0, 0, 0]])},
     ko="소미: 안아 주자!", why="시계는 포옹을 좋아해", wish=["Somi between two friends, hugs herself on hugs", "opens both arms on all"])
s.ev(al, "Somi hops", "music comes back, quiet and warm")

# ================================================================== 16 · they run to the clock
s = Shot(16)
# lanes to the clock, which waits at the left edge: near lane Duru (walks), middle lane Miso and Nubi, far lane Lolo and Bomi
run = {"miso": (-6.6, 8.0, -2.7, 6.0), "nubi": (-9.1, 8.2, -5.4, 6.0), "lolo": (-4.3, 5.4, -0.4, 3.7), "bomi": (-9.0, 3.8, -4.5, 2.1)}
pl, do, faces = {}, [], {}
for n, (x0, y0, x1, y1) in run.items():
    pl[n] = (x0, y0, to(x0, y0, x1, y1))
    do += RUN(n, [(x1, y1)], at=0, pace=round(min(1.2, max(0.55, math.hypot(x1 - x0, y1 - y0) / (s.len + 0.15) / 4.6)), 2)) + [MOVE(n, head_turn=[[0, 66]])]
    faces[n] = [(0, "bright")]
pl["duru"] = (-2.4, 13.6, to(-2.4, 13.6, -0.6, 12.5))
do += RUN("duru", [(-0.6, 12.5)], verb="walk", pace=1.0) + [MOVE("duru", head_turn=[[0, 62], [s.len, 62]])] + [LOOK("nubi", "miso", 0.5, 1.1, only="eyes")]
faces.update(lolo=[(0, "amazed")], duru=[(0, "happy"), (s.len * 0.4, "bright")], miso=[(0, "joy_open")])
shot(s, (), [(0, (-3.9, 6.0, 3.1, 0, 19, 22.5, 30)), (s.len, (-2.1, 6.0, 3.3, 0, 19, 22.5, 30))], pl, faces, do, dict(hands=-1, ice=0.8, glow=0.7, key=A8 + D8),
     ko="모두 달려간다", why="우리가 새해를 오게 하자", wish=["five friends run to the glowing clock, faces to us", "Duru walks and is happy"])
s.ev(0.0, "they run through the snow", "quick soft snow steps, two giggles without words")

# ================================================================== 17 · the big hug
s = Shot(17)
hug = __import__("copy").deepcopy(L.SHOTS["hug"])
for n, v in dict(pipo=dict(at=(-2.05, 1.72), yaw=106), miso=dict(at=(2.15, 1.72), yaw=-106), pado=dict(at=(-3.90, 5.25)), sori=dict(at=(3.50, -1.25)), tavi=dict(at=(-3.50, 0.05)), lolo=dict(at=(2.86, 5.26)), duru=dict(at=(5.16, 6.52)), tori=dict(at=(4.86, 1.25))).items():
    hug["who"][n].update(v)
for n_, q_, v_ in (("lolo", "head.turn", -12), ("lolo", "head.tilt", 2), ("duru", "torso.pitch", -6), ("duru", "head.tilt", -8)):      # Lolo snuggles toward the clock, Duru stands upright: her wide gills stay clear of his head
    hug["who"][n_]["pose"][q_] += v_
hug["who"]["duru"]["yaw"] = -107                                     # he turns to Lolo and the clock; the hand on our side lies on her back
hug["who"]["duru"]["pose"]["head.turn"] = 66
hug["who"]["duru"]["pose"].update({"torso.twist": -18, "torso.pitch": -4, "head.nod": -20, "head.tilt": hug["who"]["duru"]["pose"]["head.tilt"] - 8})
hug["who"]["lolo"]["pose"]["head.tilt"] += 4                        # her gills turn up, off his face
hug["who"]["duru"]["at"] = (4.86, 6.36)
DURU17 = (-4.14, 5.62, 1.78)
SIDE17 = {"pipo": dict(r=ON(-23, 1.45)), "miso": dict(l=ON(22, 1.75)), "pado": dict(r=(3.05, 4.62, 1.95))}      # the arm on our side lies on the red front, beside the heart
COME = ("pado", "duru", "moko", "tori", "somi", "bomi")              # these six come the last half step in
SQ = 0.73                                                            # all squeeze together
pl, do, faces, body, free = {}, [], {}, {}, []
rng = __import__("random").Random(7)
ORDER = sorted(ALL, key=lambda n: -math.hypot(*hug["who"][n]["at"]))
for n in ALL:
    v = hug["who"][n]
    x, y = -v["at"][0], v["at"][1]
    pl[n] = (x, y, v["yaw"], dict(v["pose"], **({"z": v["z"]} if v.get("z") is not None else {})))      # no height: the ground or the stone under him
    k = ORDER.index(n) * 0.006
    q0, q1 = SQ - 0.20 + k, SQ + k
    sq = [[q0, 0, 0.0, -0.02], [q1, 0, -0.09, 0.18], [q1 + 0.30, 0, -0.09, 0.18], [q1 + 0.60, 0, -0.01, 0.02], [s.len + 0.2, 0, -0.03, 0.06]]
    body[n] = dict(hips=[[0, 0, -0.02, 0]] + sq)
    if n in COME:
        g, st = math.radians(v["yaw"]), 0.60
        x, y = x + math.sin(g) * st, y - math.cos(g) * st          # he starts a little way back and walks in, one foot after the other
        pl[n] = (x, y) + pl[n][2:]
        sd = 1 if COME.index(n) % 2 else -1
        d17 = 0.02 * COME.index(n)
        body[n] = dict(feet=[[0.15 + d17, sd, 0, 0.42, 0.20, 0.20], [0.32 + d17, -sd, 0, st, 0.20, 0.20], [0.47 + d17, sd, 0, st, 0.16, 0.14]], hips=[[0, 0, -0.06, 0.05], [0.30, 0, -0.06, 0.04]] + sq)
    if v.get("air"):
        body[n] = dict(hips=[[0, 0, 0, 0], [q0, 0, 0, 0], [q1, 0, 0.0, 0.14], [q1 + 0.30, 0, 0.0, 0.14], [q1 + 0.6, 0, 0, 0.02]], air=True)
    tl = {h: L.target(hug, v[h], (n, v, 1 if h == "r" else -1)) for h in "lr" if v.get(h)}
    gone = L.solved(hug)[n][1]                                    # the far arm, behind his body, only reaches forward where the place is out of its reach
    far = "l" if v["yaw"] > 0 else "r"
    if n in SIDE17:
        tl.update(SIDE17[n])
    elif gone.get(far, 0) > 0.3:
        tl.pop(far, None)
    if n == "duru":
        tl = {"l": DURU17}
        body[n]["hips"] = [[t_, r_, u_, a_ * 0.25] for t_, r_, u_, a_ in body[n]["hips"]]      # he squeezes with his arms, his head stays clear of her gills
    v2 = [HANDS(n, (0, "rest" if n in ("tali", "mellow") else ("tovw", (44, 14, 10, 70)) if n == "duru" else "tovw"))]
    if tl:
        v2.append(TOUCH(n, **{h: p for h, p in tl.items()}, **(dict(at=0.26, ease=0.24) if n in COME else {})))
    tt = 0 if n == "duru" else 7 if v["yaw"] < 0 else -7
    do += v2 + [MOVE(n, head_tilt=[[0, 0], [q0, 0], [q1, tt], [q1 + 0.30, tt], [q1 + 0.6, tt / 7]], root_squash=[[0, 0], [q0, -0.02], [q1, 0.09], [q1 + 0.30, 0.08], [q1 + 0.55, -0.02], [q1 + 0.75, 0]]), *([LOOK(n, "camera", 0, 9, only="eyes")] if n in ("tali", "wobi") else [LOOK(n, TOP, 0, 9, only="eyes")] if n == "duru" else [])]      # two look at us, the others are with the clock
    faces[n] = [(0, "happy")]
for n, f in dict(mellow=[(0, "touched"), (0.64, "joy")], pipo=[(0, "touched"), (0.58, "joy")], nubi=[(0, "happy"), (0.60, "joy")], bomi=[(0, "bright"), (0.66, "joy")], somi=[(0, "bright"), (0.62, "joy")],
                 pado=[(0, "bright"), (0.60, "joy")], miso=[(0, "touched")], lolo=[(0, "kind")], tavi=[(0, "bright")], duru=[(0, "bright"), (1.30, "joy")]).items():      # the squeeze shuts the eyes of six, one after the other
    faces[n] = f
do.append({"who": "duru", "do": "eyes_open", "at": 0.3, "until": 1.30})      # then they shut once and stay shut to the cut (0.9 s)
c17 = layout_cam("hug")
shot(s, (), [(0, c17[:5] + (c17[5] * 0.995, c17[6])), (s.len, c17[:5] + (c17[5] * 1.03, c17[6]))], pl, faces, do, dict(hands=-1, ice=[[0, 0.8], [0.8, 0.7], [s.len, 0.5]], glow=[[0, 0.30], [0.8, 0.42], [s.len, 0.52]], drops=[[round(s.len * 0.45, 3), -0.3, 5.2], [round(s.len * 0.7, 3), 0.6, 5.0]]), body,
     ko="열다섯 친구의 큰 포옹", why="영화의 심장", wish=["the glowing clock in a nest of friends", "all squeeze once"])
s.ev(0.05, "all arms close round the clock", "soft wool and wood, warm chord")
s.ev(SQ, "everybody squeezes", "a wooden creak like a happy sigh")

# ================================================================== 18 · Tali: I'll get the top!
s = Shot(18)
gt_, tp = s.w(12, "get"), s.w(12, "top")
up = s.e(12) + 0.10
TL = (-2.62, 0.75)
st_ = 2.15
c18 = (-1.35, 0.7, 5.3, 4, -2, 13.0, 26)
shot(s, (12,), [(0, c18), (up, c18), (up + 0.62, (-1.1, 0.7, 6.4, 4, -2, 13.0, 26)), (s.len, (-1.1, 0.7, 6.5, 4, -2, 12.6, 26))],
     {"tali": (*TL, 8)}, {"tali": [(0, "bright"), (s.w(12) - 0.16, "proud_talk"), (up - 0.02, "curious"), (up + 0.52, "touched"), (up + 0.80, "joy")]},
     [HANDS("tali", (0, ("rest", "rest")), (tp - 0.18, ("rest", (20, 76, 0, 10)), 0.30)), TOUCH("tali", r=ON(28, 3.1), at=up, ease=0.3), LOOK("tali", (0, 0.4, 7.4), 0, 0.02 + s.w(12)), LOOK("tali", "camera", s.w(12) + 0.06, tp + 0.10), LOOK("tali", (0, 0.4, 7.4), tp + 0.20, up + 0.5, only="eyes"),
      {"who": "tali", "do": "neck", "at": 0, "keys": [[0, 0], [round(up, 3), 0], [round(up + 0.10, 3), -0.06], [round(up + 0.60, 3), st_ + 0.12], [round(up + 0.80, 3), st_], [s.len + 1, st_]]},
      MOVE("tali", torso_roll=[[0, 0], [up, 0], [up + 0.6, 7]], head_tilt=[[0, 4], [up + 0.25, 4], [up + 0.68, 15], [s.len, 17]], head_nod=[[0, -4], [tp - 0.04, -4], [tp + 0.1, 5], [tp + 0.32, -4], [up + 0.3, -8], [up + 0.66, 0]])],
     dict(hands=-1, ice=[[0, 0.5], [up + 0.6, 0.45], [s.len, 0.3]], glow=[[0, 0.75], [up + 0.55, 0.75], [up + 0.85, 1.0]]), {"tali": dict(hips=[[0, 0, -0.05, 0], [up - 0.05, 0, -0.12, 0], [up + 0.3, 0.05, 0, 0]])},
     ko="탈리의 긴 목", why="꼭대기 별도 안아 준다", wish=["Tali says it to us", "the neck grows, the cheek lies on the star"])
s.ev(up, "Tali's neck grows", "soft rising slide whistle, short")
s.ev(up + 0.62, "the cheek touches the star", "warm low bell")

# ================================================================== 19 · the ice melts
s = Shot(19)
m = s.len
shot(s, (), [(0, (0.28, 0.9, 5.75, 6, -5, 5.8, 22)), (m, (0.28, 0.9, 5.65, 6, -5, 6.4, 22))], {}, {}, [], dict(hands=-1, ice=[[0, 1.0], [0.15, 0.95], [m * 0.85, 0.20], [m, 0.16]], glow=[[0, 0.6], [0.4, 1.0]], drops=[[round(m * q, 3), x, z] for q, x, z in ((0.12, -0.5, 5.9), (0.38, 0.35, 5.6), (0.62, -0.2, 5.7), (0.82, 0.1, 5.9))]),
     ko="얼음이 녹는다", why="온기가 퍼진다", wish=["golden light, the ice gets smaller, drops"])
for q, x in ((0.12, "first"), (0.38, "second"), (0.62, "third")):
    s.ev(m * q, "%s drop runs off the ice" % x, "drop, one note higher each time")

# ================================================================== 20 · Mellow feels it: Hm? It's moving!
s = Shot(20)
hm, mv = s.w(13), s.w(13, "it's")
ME, PI = (-2.05, 1.65), (1.45, 3.1)
trm = hm - 0.28
tk1 = min(s.len - 0.3, s.w(14) - 0.98)                          # the first tick of the sound, a second before the one that counts
shot(s, (13,), [(0, (-0.55, 1.9, 4.05, -3, 3, 14.2, 25)), (s.len, (-0.55, 1.9, 4.15, -3, 3, 13.8, 25))],
     {"mellow": (*ME, -80, {"head.turn": 52, "torso.pitch": 7, "head.tilt": 9}), "pipo": (*PI, -10, {"head.turn": 4})},
     {"mellow": [(0, "happy"), (hm - 0.20, "curious_talk"), (mv - 0.20, "amazed_talk"), (s.e(13) + 0.10, "joy_open")], "pipo": [(0, "happy"), (hm + 0.25, "curious"), (mv + 0.40, "amazed"), (mv + 0.95, "joy_open")]},
     [HANDS("mellow", (0, ("belly", "hold")), (mv + 0.1, "open", 0.28)), TOUCH("mellow", r=ON(50, 2.2), until=mv + 0.10, ease_out=0.35), MOVE("mellow", head_tilt=[[0, 0], [hm - 0.18, 0], [hm + 0.05, -4], [mv - 0.1, -4], [mv + 0.14, -14]], head_nod=[[0, 3], [hm - 0.2, 3], [hm + 0.06, -6], [mv + 0.04, -6], [mv + 0.2, 4], [mv + 0.44, -6]], torso_pitch=[[0, 0], [hm - 0.16, 0], [hm + 0.1, -3]], head_turn=[[0, 0], [mv - 0.05, 0], [mv + 0.3, 6], [mv + 0.55, 4], [mv + 0.9, -28]]),
      EYES("mellow", 8, -8, 0, trm + 0.04), LOOK("mellow", TOP, hm - 0.16, mv - 0.15, only="eyes"), LOOK("mellow", "pipo", mv - 0.05, mv + 0.45), LOOK("mellow", "camera", mv + 0.5, body=0),
      LOOK("pipo", "mellow", hm + 0.22, mv + 0.35), LOOK("pipo", TOP, mv + 0.42), HANDS("pipo", (0, ("belly", "belly")), (mv + 0.40, MIDDLE["pipo"], 0.28))],
     dict(hands=-1, ice=[[0, 0.16], [trm - 0.06, 0.14], [trm + 0.05, 0.0]], glow=0.95, tremble=[[0, 0], [trm, 0], [trm + 0.06, 2.4], [tk1 - 0.05, 1.6], [tk1, 6.0], [tk1 + 0.22, 2.2], [s.len, 2.8]], drops=[[round(trm, 3), -0.45, 6.0]]), {"pipo": dict(jumps=[[mv + 0.62, mv + 0.94, 0.30, 0.4]]), "mellow": dict(hips=[[0, 0, -0.05, 0.05], [mv + 0.1, 0, 0, 0]])},
     ko="멜로우가 느낀다", why="어? 움직인다!", wish=["a palm on the clock feels it tremble, eyes wide", "Pipo looks at him, then up"])
s.ev(trm, "the last ice slips off, the hand trembles", "ice clink, then tick... tock comes back, soft")

# ================================================================== 21 · One! The hand jumps to the star; 2027
s = Shot(21)
on = s.w(14)
tk = on + 0.02                                                   # on the second tick of the sound
tilt0 = tk + 0.62
rk = tilt0 + 0.42
M21 = {"miso": (2.65, 3.2, 14), "pipo": (0.05, 3.7, 0), "mellow": (-2.6, 3.2, -14)}
body = {"miso": dict(jumps=[[on - 0.06, on + 0.30, 0.34, 0.4], [tk + 0.40, tk + 0.78, 0.45, 0.5]]), "pipo": dict(jumps=[[on - 0.02, on + 0.34, 0.5, 0.5], [tk + 0.46, tk + 0.86, 0.6, 0.6]]), "mellow": dict(hips=[[0, 0, 0, 0], [on - 0.12, 0, -0.14, 0], [on + 0.08, 0, 0, 0]])}
do = []
for k, n in enumerate(("miso", "pipo", "mellow")):
    do += [HANDS(n, (0, ("fists", "fists")), (on - 0.10 + 0.03 * k, HIGH[n] if n != "mellow" else MIDDLE[n], 0.26)), LOOK(n, TOP, 0, on - 0.16, only="eyes"), LOOK(n, "camera", on - 0.05, tk + 0.95)]
ROW3 = 18.0 - 2.75 * 1.14 * (1 + 1.12 / 2 - 0.06)
shot(s, (14,), [(0, (0.0, 2.2, 5.2, 0, 3, 16.6, 29)), (tilt0, (0.0, 2.2, 5.3, 0, 3, 16.2, 29)), (tilt0 + 0.72, (0.0, 0.0, 9.3, 0, 0, 25.5, 34)), (s.len, (0.0, 0.0, 9.3, 0, 0, 25.0, 34))],
     M21, {"miso": [(0, "bright"), (on - 0.16, "excited_talk"), (tk + 0.16, "joy_open")], "pipo": [(0, "amazed"), (on - 0.16, "excited_talk"), (tk + 0.26, "big_joy")], "mellow": [(0, "bright"), (on - 0.16, "amazed_talk"), (tk + 0.36, "joy_open")]},
     do, dict(hands=[[0, -1], [tk, 0]], tremble=[[0, 2.8], [tk - 0.05, 3.2], [tk, 0]], glow=[[0, 0.95], [tk, 1.0]], title=dict(lines=["2027"], scale=[1.12], t=round(rk + 0.12, 3), at=[0, -7.0, 14.6], h=2.75),
                 fireworks=[dict(t=round(rk, 3), at=[0.2, -14, 15.0], r=8.0, color=1, seed=11), dict(t=round(rk + 0.42, 3), at=[6.6, -15, 19.5], r=3.4, color=2, seed=12), dict(t=round(rk + 0.72, 3), at=[-6.4, -15, 18.6], r=3.4, color=0, seed=13)]), body,
     ko="하나! 째깍, 2027", why="바늘이 별에 닿는다", wish=["the hand jumps onto the star", "three cheer", "fireworks write 2027"])
s.ev(tk, "the big hand jumps onto the star", "the loudest TICK of the film, then three chimes")
s.ev(rk - 0.35, "a rocket climbs", "rocket whistle")
s.ev(rk, "it bursts and writes 2027", "warm boom, sparkles")

# ================================================================== 22 · Happy New Year!
s = Shot(22)
T = s.w(15)
yr = s.w(15, "year")
last = __import__("copy").deepcopy(L.SHOTS["last"]["who"])
MOVED22 = dict(lolo=(-3.15, 15.9), tori=(-0.55, 8.7), mellow=(4.15, 8.6), pado=(5.75, 3.3), duru=(7.25, 7.3), moko=(-6.30, 3.7), nubi=(-5.55, 10.5), tavi=(-8.15, -1.1))      # every mouth free: gills off Tori, wool off Mellow, Pado's jump beside Bomi
for n, v in MOVED22.items():
    last[n]["at"] = v
pl, body, do, faces = {}, {}, [], {}
k_ = min(1.0, (s.len - 0.3) / 6.6)                                # a shorter last shot pulls the greetings together
tm = lambda v: round(v * k_, 3)      # noqa: E731
OUTER = {n: ("r" if last[n]["at"][0] < 0 else "l") for n in ALL}          # the hand on the outer side: screen left = his right
TAIL = {"lolo": "kind"}
for n in ALL:
    v = last[n]
    pl[n] = (-v["at"][0], v["at"][1], v["yaw"])
    d = 0.02 * (ALL.index(n) % 4)
    body[n] = dict(jumps=[[round(-0.16 + d, 3), round(0.16 + d, 3), 0.34 if n not in ("mellow", "tali", "bomi") else 0.12, 0.3]], feet=[], hips=[[0, 0, 0, 0]], yaw=[])
    faces[n] = [(0, "excited_talk"), (s.e(15) + 0.12, TAIL.get(n, "bright"))]
ARMK = {n: [(0, "fists"), (0.08 + 0.02 * (ALL.index(n) % 5), WAVE[n][OUTER[n]], 0.28), (1.40, ("rest", "rest"), 0.32)] for n in ALL}
MV = {n: [] for n in ALL}
SWAY = {n: 1.5 + 0.11 * k for k, n in enumerate(ALL)}


def at22(n, key, *v):
    body[n].setdefault(key, []).extend(v)


# Miso winks (1.6) and again as the last thing we see
w1, w2 = tm(1.62), round(s.len - 0.72, 3)
do += [{"who": "miso", "do": "wink_hold", "at": w1, "side": "l", "dur": 0.48}, {"who": "miso", "do": "wink_hold", "at": w2, "side": "l", "dur": 0.46}]
ARMK["miso"].pop()
ARMK["miso"] += [(w1 - 0.16, ("me", "rest"), 0.28), (w1 + 0.85, ("rest", "rest"), 0.3), (w2 - 0.2, ("rest", "me"), 0.28)]
MV["miso"].append(MOVE("miso", head_tilt=[[0, 0], [w1 - 0.12, 0], [w1 + 0.12, 14], [w1 + 0.6, 13], [w1 + 0.9, 0], [w2 - 0.14, 0], [w2 + 0.10, -13]], head_nod=[[0, 0], [w1, 0], [w1 + 0.14, 5], [w1 + 0.7, 0]]))
mx, my, _ = pl["miso"]
TWK = lambda t: [round(t + 0.10, 3), mx - 1.35, my + 1.35, 4.35]      # noqa: E731
# Lolo blows a kiss with the hand on screen right
ks = tm(2.20)
HEART_TO = [-0.83, 17.53, 6.57]                  # up through the gap between her gills and Miso, never on a face
lx, ly, lyw = pl["lolo"]
ca, sa = math.cos(math.radians(lyw)), math.sin(math.radians(lyw))
own_ = lambda r, a, z: (lx + r * ca - a * sa, ly + r * sa + a * ca, z)      # noqa: E731
KNOD, KTW, KPI, KTU, KAT = 28, -20, -4, 16, (-0.19, 1.38, 2.50)      # her arms are short: the head bows to the hand, her shoulder comes forward
KISS = own_(*KAT)                                     # right under the lips: they stay seen
do.append(TOUCH("lolo", l=KISS, at=ks - 0.10, until=ks + 0.50, ease=0.28, ease_out=0.22))
ARMK["lolo"] += [(ks - 0.14, ((84, 0, 30, 70), "rest"), 0.28), (ks + 0.50, ((62, 44, 0, 6), "rest"), 0.26), (ks + 1.45, ("rest", "rest"), 0.36)]
MV["lolo"].append(MOVE("lolo", head_nod=[[0, 0], [ks - 0.10, 0], [ks + 0.18, KNOD], [ks + 0.46, KNOD], [ks + 0.66, -6], [ks + 1.3, 0]], head_tilt=[[0, 0], [ks, 0], [ks + 0.22, -5], [ks + 0.46, -5], [ks + 0.70, 9], [ks + 1.4, 3]], torso_pitch=[[0, 0], [ks - 0.10, 0], [ks + 0.18, KPI], [ks + 0.46, KPI], [ks + 0.68, 7], [ks + 1.2, 0]], torso_twist=[[0, 0], [ks - 0.10, 0], [ks + 0.18, KTW], [ks + 0.48, KTW], [ks + 0.80, 0]], head_turn=[[0, 0], [ks - 0.10, 0], [ks + 0.18, KTU], [ks + 0.48, KTU], [ks + 0.80, 0]]))
faces["lolo"] += [(ks - 0.06, "amazed"), (ks + 0.64, "delight"), (ks + 1.3, "curious")]
HEART = dict(t=round(ks + 0.56, 3), size=0.85, dur=2.0)
HEART["from"] = [0.60, 18.20, 1.80]
HEART["to"] = HEART_TO
# Tori claps three times
cp = tm(2.55)
ARMK["tori"] += [(cp - 0.24, "clap", 0.28), (cp + 1.05, "rest", 0.32)]
MV["tori"].append(MOVE("tori", **{a + "_raise": [[0, 0], [cp, 0]] + [[cp + 0.14 * q, 22 if q % 2 else -3] for q in range(1, 7)] + [[cp + 1.0, 0]] for a in ("larm", "rarm")}))
faces["tori"].append((cp - 0.1, "joy_open"))
# Moko turns once round, his "pop"
mk = tm(3.05)
at22("moko", "jumps", [mk - 0.10, mk + 0.52, 0.85, 0.5])
at22("moko", "yaw", [0, 0], [mk - 0.12, 0], [mk + 0.52, -360])
ARMK["moko"] += [(mk - 0.34, "fists", 0.22), (mk + 0.54, HIGH["moko"], 0.28), (mk + 1.2, "rest", 0.34)]
faces["moko"].append((mk + 0.3, "joy_open"))
# Pado jumps high, far back
pj = tm(3.60)
at22("pado", "jumps", [pj, pj + 0.52, 0.90, 0.8])
ARMK["pado"] += [(pj - 0.30, "droop", 0.18), (pj - 0.04, HIGH["pado"], 0.22), (pj + 0.74, "rest", 0.34)]
faces["pado"] += [(pj - 0.1, "big_joy"), (pj + 0.95, "bright")]
# Somi makes a heart before her chest
sh_ = tm(3.95)
sx, sy, syw = pl["somi"]
sc, ss = math.cos(math.radians(syw)), math.sin(math.radians(syw))
own_s = lambda r, a, z: (sx + r * sc - a * ss, sy + r * ss + a * sc, z)      # noqa: E731
do.append(TOUCH("somi", l=own_s(-0.17, 1.12, 1.92), r=own_s(0.17, 1.12, 1.92), at=sh_, until=sh_ + 1.25, ease=0.28, ease_out=0.3))
ARMK["somi"] += [(sh_ - 0.1, "heart", 0.32), (sh_ + 1.2, "rest", 0.34)]
HEART_S = dict(t=round(sh_ + 0.24, 3), to=[round(v, 3) for v in own_s(0.0, 1.85, 2.60)], size=0.90, dur=1.1)      # a small heart right over her hands
HEART_S["from"] = [round(v, 3) for v in own_s(0.0, 1.70, 2.00)]
MV["somi"].append(MOVE("somi", head_tilt=[[0, 0], [sh_, 0], [sh_ + 0.3, 12], [sh_ + 1.0, 12], [sh_ + 1.35, 0]], torso_pitch=[[0, 0], [sh_ + 0.1, 0], [sh_ + 0.4, 5], [sh_ + 1.1, 0]]))
faces["somi"].append((sh_, "touched"))
# Bomi's trunk goes up, Pipo hops beside her
bm, pp = tm(4.10), tm(4.30)
do.append({"who": "bomi", "do": "shape", "shape": "blow", "keys": [[0, 0], [bm, 0], [round(bm + 0.25, 3), 1.0], [round(bm + 0.8, 3), 1.0], [round(bm + 1.1, 3), 0]]})
MV["bomi"].append(MOVE("bomi", head_nod=[[0, 0], [bm, 0], [bm + 0.28, -13], [bm + 0.8, -13], [bm + 1.1, 0]]))
ARMK["bomi"] += [(bm, MIDDLE["bomi"], 0.3), (bm + 1.0, "rest", 0.34)]
faces["bomi"].append((bm, "joy_open"))
at22("pipo", "jumps", [pp, pp + 0.46, 1.0, 0.7])
ARMK["pipo"] += [(pp - 0.10, HIGH["pipo"], 0.22), (pp + 0.60, "rest", 0.3)]
faces["pipo"].append((pp - 0.05, "big_joy"))
# Tali bends her neck down to us
ta = tm(4.50)
MV["tali"].append(MOVE("tali", torso_pitch=[[0, 0], [ta, 0], [ta + 0.45, 24], [ta + 1.0, 24], [ta + 1.5, 0]], head_nod=[[0, 0], [ta + 0.05, 0], [ta + 0.50, 4], [ta + 1.0, 4], [ta + 1.5, 0]], head_tilt=[[0, 0], [ta, 0], [ta + 0.45, 9], [ta + 1.3, 0]]))
faces["tali"].append((ta, "kind"))
# Wobi flies up, Sori hops twice
wf, so = tm(4.75), tm(4.95)
at22("wobi", "lift", [0, 0], [wf, 0], [wf + 0.35, 1.15], [wf + 0.75, 1.0], [wf + 1.15, 0.0])
ARMK["wobi"] += [(wf - 0.20, ((6, 62, 0, 6), (6, 62, 0, 6)), 0.26), (wf + 1.2, "rest", 0.32)]
MV["wobi"].append(MOVE("wobi", **{a + "_raise": [[0, 0], [wf + 0.02, 0]] + [[wf + 0.02 + 0.13 * q, -32 if q % 2 else 18] for q in range(1, 9)] + [[wf + 1.25, 0]] for a in ("larm", "rarm")}))
faces["wobi"].append((wf, "joy_open"))
at22("sori", "jumps", [so, so + 0.34, 0.6, 0.5], [so + 0.46, so + 0.80, 0.6, 0.5])
ARMK["sori"] += [(so - 0.12, "chin", 0.26), (so + 1.0, "rest", 0.3)]
faces["sori"].append((so, "joy_open"))
# Tavi spins and points to us
tv = tm(5.05)
at22("tavi", "jumps", [tv - 0.10, tv + 0.52, 0.75, 0.5])
at22("tavi", "yaw", [0, 0], [tv - 0.12, 0], [tv + 0.52, 360])
ARMK["tavi"] += [(tv - 0.36, "fists", 0.22), (tv + 0.54, ("rest", (76, 14, 0, 6)), 0.26)]
faces["tavi"].append((tv + 0.3, "joy_open"))
# Nubi waves both paws, Duru waves slowly, Mellow lifts one calm hand
nu, du, mw = 47.0 - 45.125, tm(5.50), tm(5.60)
for n, t_, hs, a_, d_ in (("nubi", nu, 18, (HIGH["nubi"], MIDDLE["nubi"]), 0.18), ("duru", du, 2, (WAVE["duru"]["l"], ((MIDDLE["duru"][0]), ARMS["rest"])), 0.28)):
    for q in range(hs):
        ARMK[n].append((t_ + q * (d_ + 0.02), a_[q % 2], d_))
ARMK["mellow"] += [(mw, WAVE["mellow"]["r"], 0.38)]
faces["nubi"].append((nu, "joy_open"))
faces["duru"].append((du, "beam" if "beam" in EXPR else "bright"))
faces["mellow"].append((mw + 0.1, "joy_open"))
for n in ALL:
    a_ = SWAY[n]
    do += [HANDS(n, *[h for h in ARMK[n] if h[0] < s.len - 0.1]), LOOK(n, "camera", 0, 9), NOD(n, yr, 5)] + MV[n]
    hp_ = [[0, 0, 0, 0], [round(a_, 3), 0, 0, 0]]
    t_ = a_
    while t_ < s.len:
        t_ += 0.62
        hp_.append([round(t_, 3), 0.07 if len(hp_) % 2 else -0.07, -0.02, 0])
    body[n]["hips"] = hp_
    body[n] = {k: v for k, v in body[n].items() if v}
    faces[n] = sorted(faces[n])
FW = L.bursts(L.SHOTS["last"], s.len - 0.1, every=0.46, start=-2.0)
shot(s, (15,), [(0, layout_cam("last"))], pl, faces, do, dict(hands=0, glow=1.0, title=dict(L.SHOTS["last"]["ny"]["title"]), fireworks=FW, hearts=[HEART, HEART_S], winks=[TWK(w1), TWK(w2)]), body, speech=dict(SPEAK((15,), ALL), purse={"lolo": [round(ks + 0.24, 3), round(ks + 0.54, 3)]}),
     ko="해피 뉴 이어! 열다섯 친구", why="모두의 인사, 글자는 끝까지", wish=["HAPPY NEW YEAR 2027 whole from the first picture to the last", "all 15 faces", "wink, kiss with heart, clap, turn, high jump, heart, trunk, hops, bend, flying, hops, spin and point, waves"])
s.ev(0.12, "fifteen friends land", "many soft feet in snow, 15 voices together")
for b in FW:
    if b["t"] >= 0:
        s.ev(b["t"], "fireworks burst", "warm soft boom, never louder than the voices")
for t_, a_, b_ in ((w1, "Miso winks", "tiny sparkle"), (ks + 0.4, "Lolo blows a kiss", "little kiss, soft whoosh"), (cp + 0.25, "Tori claps", "three small claps"), (mk + 0.42, "Moko lands", "snow puff"), (pj + 0.58, "Pado lands", "soft big snow puff"), (sh_ + 0.2, "Somi's heart", "warm chime"), (bm + 0.2, "Bomi's trunk goes up", "tiny soft toot"), (pp + 0.46, "Pipo lands", "snow puff"), (wf + 0.1, "Wobi flies up", "flaps"), (so + 0.34, "Sori hops", "two soft hops"), (tv + 0.4, "Tavi lands from the spin", "snow puff"), (w2, "Miso winks again", "tiny sparkle")):
    s.ev(t_, a_, b_)
