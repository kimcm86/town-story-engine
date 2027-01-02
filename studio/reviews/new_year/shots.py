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


def TICKTOCK(who, t0, beats, late=0.0, size=1.0, mirror=False, spin=None, until=9.0, b=0.5, hold=True):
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
            hands.append((t - 0.12, ("clock", "belly") if s < 0 else ("belly", "clock"), 0.24))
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
            hands.append((t - 0.10, ("open", "open"), 0.20))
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
     {"pado": [(0, "curious"), (s.w(4) - 0.18, "curious_talk"), (ck - 0.24, "amazed_talk"), (s.e(4) + 0.12, "amazed")], "duru": [(0, "happy"), (ck + 0.25, "curious"), (st + 0.35, "amazed")]},
     [HANDS("pado", (0, ((50, 30, 0, 30), (4, 10, 0, 14))), (ck - 0.16, ((34, 58, 0, 10), (8, 20, 0, 20)), 0.30), (s.e(4) + 0.1, ((26, 50, 0, 14), "rest"), 0.3)),
      TOUCH("pado", l=ON(-52, 2.5), at=0, until=ck - 0.20), MOVE("pado", torso_roll=[[0, 0], [ck - 0.28, 0], [ck + 0.04, 11], [ck + 0.3, 9]], head_tilt=[[0, 0], [s.w(4) - 0.1, 0], [s.w(4) + 0.10, -4], [ck - 0.2, -3], [ck + 0.1, 14]],
                                                           head_nod=[[0, 0], [ck - 0.1, 2], [ck + 0.12, -8], [s.len, -6]]),
      LOOK("pado", TOP, 0, ck - 0.22, only="eyes"), LOOK("pado", "camera", ck - 0.18, st + 0.42), LOOK("pado", TOP, st + 0.50), NOD("pado", st + 0.02, 7),
      HANDS("duru", (0, ("rest", "rest")), (st + 0.30, ((62, 0, 30, 75), "rest"), 0.32)), LOOK("duru", "pado", 0.28, ck + 0.30), LOOK("duru", TOP, ck + 0.40), MOVE("duru", head_nod=[[0, 0], [ck + 0.35, 0], [ck + 0.65, -12]])],
     dict(hands=-1, ice=0.4, glow=0.25), {"pado": dict(hips=[[0, -0.10, -0.08, 0], [ck - 0.28, -0.10, -0.08, 0], [ck + 0.06, 0.12, 0, 0]])},
     ko="파도가 귀를 대고 듣는다", why="시계가 멈춘 걸 안다", wish=["Pado's cheek at the clock, palm on the wood", "then he points at the dial with the arm on screen right", "Duru looks up late"])
s.ev(0.0, "Pado's palm lies on the clock", "soft tap on wood")

# ================================================================== 4 · Miso wonders; Wobi flies in: don't worry, I'll pull it
s = Shot(4)
m0, mc = s.w(5), s.w(5, "come")
d0, wr, pu = s.w(6), s.w(6, "worry"), s.w(6, "pull")
fl = d0 - 0.74
MI4, WO4 = (1.95, 8.0), (-2.05, 7.6)
shot(s, (5, 6), [(0, (0.95, 8.0, 3.75, 5, 1, 12.6, 25)), (fl + 0.05, (0.90, 8.0, 3.75, 5, 1, 12.4, 25)), (d0 + 0.35, (0.05, 8.0, 3.85, 5, 2, 15.8, 25)), (s.len, (0.0, 8.0, 3.9, 5, 2, 15.8, 25))],
     {"miso": (*MI4, -6, {}), "wobi": (*WO4, 24, {"lleg.swing": -14, "rleg.swing": -24, "lleg.knee": 24, "rleg.knee": 34})},
     {"miso": [(0, "curious"), (m0 - 0.2, "curious_talk"), (s.e(5) + 0.10, "touched"), (d0 + 0.10, "curious"), (wr + 0.30, "happy"), (pu + 0.35, "bright")],
      "wobi": [(0, "bright"), (d0 - 0.2, "gentle_talk"), (s.w(6, "i'll") - 0.16, "proud_talk"), (s.e(6, "it") + 0.10, "joy_open")]},
     [HANDS("miso", (0, "chin"), (wr + 0.34, ((44, 4, 34, 70), (44, 4, 34, 70)), 0.32), (pu + 0.30, "fists", 0.3)), LOOK("miso", (0.4, 30, 11), 0, d0 - 0.10), LOOK("miso", "wobi", d0 + 0.12), MOVE("miso", head_tilt=[[0, 4], [m0 - 0.1, 4], [m0 + 0.2, 14], [d0, 13], [d0 + 0.35, 4]], head_nod=[[0, -6], [mc, -6], [mc + 0.14, -11], [d0 + 0.2, -3], [pu + 0.36, -2], [pu + 0.50, 7], [pu + 0.72, -3]]),
      FLY("wobi", (0, -5.2, 0.6, 5.2), (fl, -4.6, 0.6, 4.6), (d0 - 0.02, -0.20, 0.0, 0.62), (d0 + 0.3, 0.0, 0, 0.80), (s.w(6, "i'll") - 0.05, 0, 0, 0.72), (s.len - 0.16, 0, 0, 0.95), (s.len, -0.15, -0.3, 1.35), until=s.len + 0.1),
      HANDS("wobi", (0, "wide"), (d0 - 0.05, ((40, 30, 0, 30), (56, 30, 0, 24)), 0.3), (s.w(6, "i'll") - 0.14, ("me", "wide"), 0.28), (pu - 0.14, ((30, 72, 0, 20), "fists"), 0.28)),
      LOOK("wobi", "miso", 0, pu - 0.05), LOOK("wobi", TOP, pu + 0.32, 9), MOVE("wobi", torso_roll=[[0, -12], [d0 - 0.2, -14], [d0 + 0.25, 8], [pu - 0.2, 6], [pu + 0.1, 0]], head_nod=[[0, 0], [wr - 0.05, 0], [wr + 0.12, 9], [wr + 0.36, 0], [pu - 0.02, 2], [pu + 0.14, -9], [s.len, -6]])],
     dict(hands=-1, ice=0.4, glow=0.35), {"miso": dict(hips=[[0, 0, 0, 0], [mc - 0.1, 0, -0.04, 0], [mc + 0.12, 0.05, 0.0, 0], [d0 + 0.2, 0, -0.03, 0]])}, free=("wobi",),
     ko="미소가 걱정, 워비가 달랜다", why="새해가 올까? 걱정 마!", wish=["Miso: hands under the chin, looks up", "Wobi flies in on the right, turns to Miso, hand out to her", "then points up to the clock"])
s.ev(fl + 0.1, "Wobi flies in", "soft flaps")

# ================================================================== 5 · he pulls
s = Shot(5)
oof = s.w(6, "oof")
HP = lambda r: (lambda p: (p[0], p[1] + 0.16, p[2]))(N.hand_point(-1, r))      # noqa: E731
WP = (-1.35, 1.75)
grab = min(0.42, max(0.3, oof - 0.55))
shot(s, (6,), [(0, (-0.55, 1.3, 5.9, 10, -5, 12.2, 28)), (s.len, (-0.55, 1.3, 5.9, 10, -5, 11.6, 28))],
     {"wobi": (*WP, -18, {"lleg.swing": -18, "rleg.swing": -26, "lleg.knee": 40, "rleg.knee": 30})}, {"wobi": [(0, "curious"), (grab + 0.10, "puffed_shut"), (oof - 0.12, "puffed_talk")]},
     [FLY("wobi", (0, -1.7, 0.5, 2.5), (grab - 0.02, 0.10, 0, 3.75), (grab + 0.22, 0.0, 0, 3.78), (grab + 0.45, -0.16, 0.05, 3.84), (oof - 0.10, 0.0, 0, 3.78), (oof + 0.14, -0.24, 0.05, 3.86), (s.len, -0.16, 0.05, 3.80), until=s.len + 0.1, amp=6, flap=4.0),
      HANDS("wobi", (0, "wide"), (grab - 0.24, ((20, 62, 0, 10), (70, 50, 0, 6)), 0.24)), TOUCH("wobi", r=HP(1.30), at=grab, until=9, ease=0.16),
      MOVE("wobi", larm_raise=[[0, 0], [grab, 0]] + [[round(grab + 0.09 * q, 3), (-26 if q % 2 else 20)] for q in range(1, int((s.len - grab) / 0.09) + 2)]),
      MOVE("wobi", torso_roll=[[0, -14], [grab, 4], [grab + 0.24, 4], [grab + 0.45, -12], [oof - 0.10, -2], [oof + 0.14, -18], [s.len, -15]], head_tilt=[[0, 6], [grab + 0.4, 10], [oof + 0.1, 15]], lleg_raise=[[0, 0], [grab + 0.45, 16], [oof - 0.1, 6], [oof + 0.14, 24]],
           rleg_raise=[[0, 0], [grab + 0.45, -6], [oof + 0.14, -10]]), EYES("wobi", 22, 4, 0, grab + 0.3), LOOK("wobi", "camera", oof - 0.1)],
     dict(hands=-1, ice=0.45, glow=0.35, tremble=[[0, 0], [oof, 0], [oof + 0.1, 0.8], [oof + 0.35, 0]]), free=("wobi",), ko="워비가 바늘을 당긴다", why="꿈쩍도 안 한다", wish=["his wing (screen left) on the big hand of the clock, the other one beats", "whole body leans to screen right"])
s.ev(grab + 0.06, "Wobi takes the big hand", "small icy tick")
s.ev(oof, "he pulls with all his strength", "wood creak, flaps")

# ================================================================== 6 · It's stuck! and down he slides
s = Shot(6)
k0, k1 = s.w(6, "stuck"), s.e(6)
q6 = max(0.0, min(1.0, (s.len - 1.05) / 0.55))                   # a short shot slides sooner and faster
sl = max(k0 + 0.16 + q6 * (k1 - k0 - 0.10), 0.50 + 0.12 * q6)
ld = sl + 0.34 + 0.18 * q6
WD = (-1.20, 2.55)
shot(s, (6,), [(0, (-0.5, 1.6, 5.75, 8, 2, 13.4, 28)), (sl, (-0.5, 1.6, 5.65, 8, 3, 13.4, 28)), (ld + 0.12, (-0.55, 2.0, 3.5, 8, 7, 13.2, 28)), (s.len, (-0.55, 2.0, 3.4, 8, 7, 13.0, 28))],
     {"wobi": (*WP, -4, {"lleg.swing": -4, "rleg.swing": -8, "lleg.knee": 16, "rleg.knee": 10, "torso.pitch": 2})}, {"wobi": [(0, "amazed_talk"), (max(k1 + 0.06, sl), "amazed"), (ld - 0.05, "gasp"), (ld + 0.42, "shy_smile")]},
     [FLY("wobi", (0, -0.14, 0.05, 3.72), (sl, -0.10, 0.08, 3.66), (ld, WD[0] - WP[0], WD[1] - WP[1], 0.30), (ld + 0.10, WD[0] - WP[0], WD[1] - WP[1], -0.42), (ld + 0.24, WD[0] - WP[0], WD[1] - WP[1], -0.30), (s.len, WD[0] - WP[0], WD[1] - WP[1], -0.32), flap=0),
      HANDS("wobi", (0, ((30, 58, 0, 12), (100, 40, 0, 0))), (sl + 0.04, "wide", 0.26), (ld + 0.20, ((34, 12, 30, 40), (34, 12, 30, 40)), 0.3)), TOUCH("wobi", r=HP(1.30), at=0, until=sl, ease_out=0.22),
      MOVE("wobi", torso_roll=[[0, -14], [k0 - 0.1, -12], [k0 + 0.1, -8], [sl, -10], [sl + 0.3, 0]], head_tilt=[[0, 14], [k0, 10], [sl, 12], [ld, 0], [ld + 0.42, 0], [ld + 0.66, 12]], head_nod=[[0, 0], [k0 - 0.08, -3], [k0 + 0.08, 7], [k0 + 0.3, -2], [ld, -6], [ld + 0.12, 8], [ld + 0.40, 0]],
           lleg_swing=[[0, 0], [sl + 0.1, 10], [ld, 88]], rleg_swing=[[0, 0], [sl + 0.1, 14], [ld, 92]], lleg_raise=[[0, 0], [ld, 16]], rleg_raise=[[0, 0], [ld, 16]], lleg_knee=[[0, 0], [ld - 0.1, -10]], rleg_knee=[[0, 0], [ld - 0.1, -6]], torso_pitch=[[0, 0], [sl, 0], [ld, -8], [ld + 0.14, 4], [ld + 0.4, -4]],
           root_squash=[[0, 0], [ld - 0.02, 0], [ld + 0.08, 0.12], [ld + 0.26, -0.03], [ld + 0.42, 0]]), LOOK("wobi", "camera", 0, sl + 0.1), EYES("wobi", 0, 26, ld + 0.14, ld + 0.60), LOOK("wobi", "camera", ld + 0.64)],
     dict(hands=-1, ice=0.45, glow=0.35, lumps=[[round(ld - 0.30, 3), WD[0], WD[1] - 0.1, 7.6, 4.25]]), free=("wobi",), ko="안 움직여! 주르륵", why="힘으로는 안 된다", wish=["he hangs from the hand and says it to us", "slides down the front, sits in the snow", "snow on his head, he smiles"])
s.ev(sl, "he slips and slides down the clock", "one smooth wooden slide")
s.ev(ld, "he sits down in the snow", "soft snow flop")
s.ev(ld + 0.15, "a lump of snow lands on his head", "small soft plop")

# ================================================================== 7, 8 · three at the winding key
KX, KY = N.KEY


def by_key(a, side, back, out=0.0):
    """stands behind the wing `side` (+1 = screen left when the key is at 0) of a key turned by a degrees, `back` behind it and `out` further along it -> (x, y)"""
    r = math.radians(a)
    return KX + side * math.cos(r) * (N.KEY_R + out) + math.sin(r) * back, KY + side * math.sin(r) * (N.KEY_R + out) - math.cos(r) * back


def GRIP(keys, side, r=N.KEY_R, off=-0.28, spread=0.34, z=0.60, z2=None, swap=False):
    """two hands on a loop of the key while it turns: keys = [[t, deg], ...] of the key -> (left, right) ways for TOUCH"""
    out = []
    ts = sorted({round(k[0] + (k2[0] - k[0]) * q / 5, 3) for k, k2 in zip(keys, keys[1:]) for q in range(6)})
    for h in (-1, 1):                                            # his left hand is further to the right of the picture
        out.append([(t, N.key_point(ny_at(keys, t), side * r + (-h if swap else h) * spread, N.KEY_Z + (z if h < 0 or z2 is None else z2), off)) for t in ts])
    return out


import newyearplay as NYPL  # noqa: E402
ny_at = NYPL._at

SIT = {"lleg.swing": 76, "rleg.swing": 70, "lleg.raise": 10, "rleg.raise": 10, "lleg.knee": 34, "rleg.knee": 44, "torso.pitch": -3}
s = Shot(7)
b0, rd, psh = s.w(7), s.w(7, "ready"), s.w(7, "push")
go = psh + 0.12
A7, D7 = 10.0, 10.0
K7 = [[0, A7], [round(go, 3), A7], [round(max(go + 0.2, s.len), 3), A7 + D7], [9.0, A7 + D7]]
B7, T7 = (*by_key(A7, 1, 1.22, 0.85), 10), (*by_key(A7, -1, 1.06, 0.80), -6)
SEAT = N.KEY_Z + N.KEY_HZ + 0.16                                    # the top of the key
gb, gt = GRIP(K7, 1, 1.72, spread=0.30), GRIP(K7, -1, 1.66, spread=0.30)
RIDE = lambda keys, until: [MOVE("sori", root_ground=[[0, -1]], root_yaw=[[round(q / 12, 3), ny_at(keys, q / 12) - keys[0][1]] for q in range(int(until * 12) + 2)])]      # noqa: E731
RIDER = dict(SIT, **{"z": SEAT - 0.50})
LEANS = lambda who, v=13: MOVE(who, torso_pitch=[[0, 2], [go - 0.34, 2], [go - 0.10, -4], [go + 0.16, v], [s.len + 0.3, v + 2]])      # noqa: E731
C7 = (KX + 0.05, 1.0, 3.9, 0, 11, 17.0, 28)
shot(s, (7,), [(0, C7), (s.len, C7[:5] + (16.4, 28))],
     {"bomi": B7, "tori": T7, "sori": (KX, KY, A7 - 4, RIDER)},
     {"bomi": [(0, "bright"), (b0 - 0.15, "gentle_talk"), (rd - 0.16, "curious_talk"), (psh - 0.16, "excited_talk"), (s.e(7) + 0.1, "bright")], "tori": [(0, "happy"), (b0 + 0.45, "bright"), (psh + 0.25, "puffed_shut")], "sori": [(0, "happy"), (b0 + 0.3, "curious"), (rd + 0.25, "amazed"), (psh + 0.25, "bright")]},
     [TOUCH("bomi", *gb), TOUCH("tori", *gt), RIDE(K7, 9), HANDS("sori", (0, "belly"), (rd - 0.10, "fists", 0.26), (go - 0.20, "belly", 0.16), (go - 0.02, "fists", 0.22)), LEANS("bomi", 12), LEANS("tori", 2),
      LOOK("bomi", "tori", 0, rd - 0.30), LOOK("bomi", "camera", rd - 0.25), LOOK("tori", "bomi", 0.25, psh + 0.1), LOOK("sori", "bomi", 0.35, psh + 0.2, only="eyes"), LOOK("tori", "camera", psh + 0.2),
      MOVE("bomi", head_tilt=[[0, 4], [rd - 0.1, 4], [rd + 0.15, 12], [psh - 0.05, 2]], head_nod=[[0, 0], [b0 + 0.02, 0], [b0 + 0.2, -6], [psh - 0.1, -6], [psh + 0.1, 6], [psh + 0.4, -7]]), NOD("tori", rd + 0.32, 9), MOVE("sori", head_nod=[[0, 0], [rd + 0.30, 0], [rd + 0.42, 8], [rd + 0.62, -2]]),
      {"who": "bomi", "do": "shape", "shape": "blow", "keys": [[0, 0], [round(max(0.05, psh - 0.18), 3), 0], [round(psh + 0.08, 3), 0.7], [round(psh + 0.5, 3), 0]]}],
     dict(hands=-1, ice=0.45, glow=0.35, key=K7), free=("sori",), body={n: dict(hips=[[0, 0, -0.05, 0], [go - 0.15, 0, -0.12, -0.05 * k], [go + 0.16, 0, -0.18, 0.10 * k], [s.len + 0.3, 0, -0.20, 0.14 * k]]) for n, k in (("bomi", 1), ("tori", -0.8))},
     ko="태엽을 셋이 함께", why="보미: 준비, 밀어!", wish=["Bomi and Tori with both hands on the key, Sori sits on top of it and cheers them on", "Bomi leans in on Push"])
s.ev(go + 0.06, "the key starts to turn", "first wooden clack")

s = Shot(8)
t_go, t_end = 0.0, round(min(1.25, s.len - 0.72), 3)
A8, D8 = 16.0, 46.0
K8 = [[0, A8]] + [[round(t_go + (t_end - t_go) * q, 3), A8 + D8 * v] for q, v in ((0.30, 0.31), (0.36, 0.33), (0.63, 0.65), (0.70, 0.67), (1.0, 1.0))] + [[9.0, A8 + D8]]
B8, T8, S8 = (*by_key(A8, 1, 1.22, 0.85), 14), (*by_key(A8, -1, 1.06, 0.80), 4), (KX, KY, A8 - 4)
body = {n: ROUND(*p, D8, t_go, t_end, max(3, round((t_end - t_go) / 0.21))) for n, p in (("bomi", B8), ("tori", T8))}
rot = lambda p, d: (KX + (p[0] - KX) * math.cos(math.radians(d)) - (p[1] - KY) * math.sin(math.radians(d)), KY + (p[0] - KX) * math.sin(math.radians(d)) + (p[1] - KY) * math.cos(math.radians(d)))      # noqa: E731
gb, gt = GRIP(K8, 1, 1.72, spread=0.30), GRIP(K8, -1, 1.66, spread=0.30)
lf = t_end + 0.14
UP = lambda who, v0, v1, p: MOVE(who, head_turn=[[0, 0], [t_end - 0.5, v0], [t_end + 0.22, v1]], head_nod=[[0, 0], [t_end, 0], [t_end + 0.2, -9], [lf + 0.16, -6], [lf + 0.24, 7], [lf + 0.5, -4]], torso_pitch=[[0, p], [t_end, p], [t_end + 0.22, 0]])      # noqa: E731
LUMP = [[round(lf + d, 3), *[round(v, 2) for v in rot(p, D8)], 8.9 if z < 6 else 11.0, z] for d, p, z in ((-0.20, B8, 5.1), (-0.12, T8, 4.4), (-0.06, S8, 7.3))]
shot(s, (), [(0, (KX, 1.0, 3.1, 40, 28, 18.0, 28)), (s.len, (KX, 1.0, 3.1, 40, 27, 17.2, 28))],
     {"bomi": B8, "tori": T8, "sori": (*S8, RIDER)},
     {"bomi": [(0, "bright"), (t_end + 0.05, "curious"), (lf + 0.28, "amused")], "tori": [(0, "bright"), (t_end + 0.1, "curious"), (lf + 0.34, "amused")], "sori": [(0, "joy_open"), (t_end + 0.08, "curious"), (lf + 0.40, "amused")]},
     [TOUCH("bomi", *gb, until=t_end + 0.18, ease_out=0.3), TOUCH("tori", *gt, until=t_end + 0.24, ease_out=0.3), RIDE(K8, s.len + 0.2), HANDS("sori", (0, "fists"), (t_end + 0.10, "belly", 0.30), (lf + 0.34, "belly", 0.28)), UP("bomi", 8, 6, 13), UP("tori", 6, -10, 2), MOVE("sori", head_turn=[[0, 10], [t_end, 0], [t_end + 0.25, -6]], head_nod=[[0, -4], [t_end, -4], [t_end + 0.2, -12], [lf + 0.18, -6], [lf + 0.26, 7], [lf + 0.5, -4]], torso_roll=[[0, 0], [t_end * 0.4, 6], [t_end, 7], [t_end + 0.14, -6], [t_end + 0.4, 0]])] +
     [EYES(n, 0, 24, t_end + 0.08, lf + 0.3) for n in ("bomi", "tori", "sori")] + [LOOK("sori", "bomi", lf + 0.42, only="eyes")],
     dict(hands=-1, ice=0.45, glow=0.35, key=K8, lumps=LUMP), body, free=("sori",),
     ko="빙글빙글 · 위에서", why="태엽은 도는데 시계는 안 간다", wish=["two walk round with the key, hands on it, the third rides on top, fists pumping", "snow on three heads, they laugh"])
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
for n, k in dict(moko=dict(size=1.15, spin=3), lolo=dict(size=0.95), nubi=dict(size=1.0, mirror=True), duru=dict(size=0.72, late=0.16)).items():
    if n == "nubi":                                                # the other way round; he notices on beat 5 and goes with them
        b1, m1 = TICKTOCK(n, t0, "".join({"k": "K", "K": "k"}.get(c, c) for c in steps[:4]) + steps[4:], size=1.0)
    else:
        b1, m1 = TICKTOCK(n, t0, steps, **k)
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
TA = (2.75, 1.75)
p0, p1 = ON(-42, 2.55), ON(-42, 2.55, 0.34)
pat = [(0.0, p1), (max(0.10, po - 0.16), p0), (yo - 0.34, p0), (yo - 0.18, p1), (yo - 0.04, p0), (co - 0.20, p1), (co - 0.02, p0), (9.0, p0)]
shot(s, (10,), [(0, (1.45, 1.6, 4.1, 16, 3, 13.0, 25)), (s.len, (1.4, 1.6, 4.05, 16, 3, 12.2, 25))],
     {"tavi": (*TA, 30, {"head.turn": -14, "torso.pitch": 3})}, {"tavi": [(0, "curious"), (po - 0.20, "gentle_talk"), (s.e(10, "cold") + 0.1, "touched")]},
     [HANDS("tavi", (0, ((60, 30, 0, 20), "belly")), (cl + 0.02, ((60, 30, 0, 20), "me"), 0.30)), TOUCH("tavi", l=pat), MOVE("tavi", head_tilt=[[0, -4], [po - 0.1, -4], [po + 0.2, -13], [co, -14]], head_nod=[[0, -2], [cl - 0.05, -2], [cl + 0.1, 7], [cl + 0.35, 0], [co - 0.03, 0], [co + 0.12, 7], [co + 0.36, 1]], torso_pitch=[[0, 0], [yo, 2], [co + 0.1, 7]],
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
TH = (1.95, 1.45)
shot(s, (10,), [(0, (1.15, 1.6, 4.15, -12, 4, 12.4, 25)), (s.len, (1.15, 1.6, 4.3, -12, 4, 12.0, 25))],
     {"tavi": (*TH, 92, {"head.turn": -60, "torso.pitch": 9, "head.tilt": -14, "head.nod": -3})}, {"tavi": [(0, "touched"), (dr + 0.18, "curious"), (he - 0.20, "amazed_talk"), (ml - 0.16, "excited_talk"), (s.e(10) + 0.10, "joy_open")]},
     [TOUCH("tavi", l=[(0, ON(-84, 2.2, 0.3)), (0.34, ON(-84, 2.2)), (9, ON(-84, 2.2))], r=[(0, ON(-42, 1.9, 0.25)), (0.34, ON(-42, 1.9)), (9, ON(-42, 1.9))], until=he - 0.14, ease_out=0.28),
      HANDS("tavi", (0, ("hold", "hold")), (he - 0.12, ((34, 40, 0, 34), (34, 40, 0, 34)), 0.28), (ml - 0.18, ((40, 62, 0, 8), "fists"), 0.30)),
      MOVE("tavi", head_tilt=[[0, 0], [dr + 0.1, 0], [dr + 0.3, 8], [he, 12], [ml, 22]], head_nod=[[0, 0], [dr + 0.05, 0], [dr + 0.28, 6], [he - 0.18, 4], [he, -9], [ml - 0.05, -8], [ml + 0.1, 3], [ml + 0.35, -7]], torso_pitch=[[0, 0], [0.34, 3], [he - 0.2, 3], [he + 0.02, -7], [ml, -9]],
           root_squash=[[0, 0], [0.24, 0.02], [0.42, 0.05], [0.72, 0.0], [he - 0.16, 0.05], [he + 0.02, -0.05], [he + 0.25, 0]], head_turn=[[0, 0], [ml - 0.2, 0], [ml + 0.1, 8]]),
      EYES("tavi", 34, -24, dr + 0.06, he - 0.22), LOOK("tavi", TOP, he - 0.12, ml - 0.25, only="eyes"), LOOK("tavi", "camera", ml - 0.12)],
     dict(hands=-1, ice=[[0, 1.0], [dr, 0.95], [s.len, 0.8]], glow=[[0, 0.4], [0.5, 0.55], [dr, 0.7], [s.len, 0.75]], drops=[[round(dr, 3), 0.55, 5.3], [round(ml + 0.05, 3), 0.1, 5.5]]), {"tavi": dict(hips=[[0, 0, -0.04, 0], [0.34, 0, -0.04, 0.10], [he - 0.2, 0, -0.04, 0.10], [he + 0.05, 0, 0, -0.06]])},
     ko="꼭 안아 준다, 똑!", why="어? 녹는다!", wish=["both arms round the clock, face to us", "a drop falls past his nose, he looks after it", "then surprise and joy"])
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
run = {"miso": (-6.0, 7.2, -0.5, 6.8), "nubi": (-9.4, 7.4, -3.9, 7.0), "lolo": (-4.5, 3.9, 1.5, 3.7), "bomi": (-8.3, 4.1, -2.0, 3.9)}
pl, do, faces = {}, [], {}
for n, (x0, y0, x1, y1) in run.items():
    pl[n] = (x0, y0, to(x0, y0, x1, y1))
    do += RUN(n, [(x1, y1)], at=0, pace=round(min(1.2, max(0.55, math.hypot(x1 - x0, y1 - y0) / (s.len + 0.15) / 4.6)), 2)) + [MOVE(n, head_turn=[[0, 44]])]
    faces[n] = [(0, "bright")]
pl["duru"] = (-1.0, 9.4, to(-1.0, 9.4, 1.8, 9.9))
do += RUN("duru", [(1.8, 9.9)], verb="walk", pace=1.0) + [MOVE("duru", head_turn=[[0, 46], [s.len, 46]])] + [LOOK("nubi", "miso", 0.5, 1.1, only="eyes")]
faces.update(lolo=[(0, "amazed")], duru=[(0, "happy"), (s.len * 0.4, "bright")], miso=[(0, "joy_open")])
shot(s, (), [(0, (-4.5, 6.0, 3.1, 0, 15, 21.0, 30)), (s.len, (-0.8, 6.0, 3.3, 0, 15, 21.5, 30))], pl, faces, do, dict(hands=-1, ice=0.8, glow=0.7, key=A8 + D8),
     ko="모두 달려간다", why="우리가 새해를 오게 하자", wish=["five friends run to the glowing clock, faces to us", "Duru walks and is happy"])
s.ev(0.0, "they run through the snow", "quick soft snow steps, two giggles without words")

# ================================================================== 17 · the big hug
s = Shot(17)
hug = L.SHOTS["hug"]
pl, do, faces, body, free = {}, [], {}, {}, []
rng = __import__("random").Random(7)
ORDER = sorted(ALL, key=lambda n: -math.hypot(*hug["who"][n]["at"]))
for n in ALL:
    v = hug["who"][n]
    x, y = -v["at"][0], v["at"][1]
    pl[n] = (x, y, v["yaw"], dict(v["pose"], **({"z": v["z"]} if v.get("z") is not None else {})))      # no height: the ground or the stone under him
    if n in ("mellow", "pipo", "bomi"):                           # the ones at the wood stand close enough to hold it
        x, y = x * 0.88, y * 0.88
        pl[n] = (x, y, *pl[n][2:])
    k = ORDER.index(n) * 0.018
    q0, q1 = 0.34 + k, 0.78 + k                                  # the squeeze runs from outside to inside
    body[n] = dict(hips=[[0, 0, -0.02, 0], [q0, 0, -0.02, 0], [q1, 0, -0.06, 0.09], [q1 + 0.45, 0, -0.02, 0.03], [s.len + 0.2, 0, -0.03, 0.05]])
    if v.get("air"):
        body[n] = dict(hips=[[0, 0, 0, 0], [q1, 0, 0.04, 0.06], [s.len, 0, 0, 0.02]], air=True)
    tl = {h: L.target(hug, v[h], (n, v, 1 if h == "r" else -1)) for h in "lr" if v.get(h)}
    if n == "pipo":
        tl.pop("l", None)                                         # one wing flat on the wood; the other would not reach
    v2 = [HANDS(n, (0, (ARMS["rest"], ARMS["rest"])))]
    if tl:
        v2.append(TOUCH(n, **{h: p for h, p in tl.items()}))
    do += v2 + [MOVE(n, head_tilt=[[0, 0], [q0, 0], [q1, 4 if v["yaw"] < 0 else -4], [s.len, 2 if v["yaw"] < 0 else -2]], root_squash=[[0, 0], [q0, 0], [q1, 0.05], [q1 + 0.4, 0]]), LOOK(n, "camera", 0, 9, only="eyes")]
    faces[n] = [(0, "happy")]
for n, f in dict(mellow=[(0, "touched"), (0.9, "joy"), (1.6, "happy")], duru=[(0, "happy"), (1.15, "joy"), (1.85, "happy")], lolo=[(0, "kind")], pipo=[(0, "bright")], tavi=[(0, "bright")], miso=[(0, "touched")], somi=[(0, "bright")], bomi=[(0, "touched")]).items():
    faces[n] = f
c17 = layout_cam("hug")
shot(s, (), [(0, c17[:5] + (c17[5] * 0.965, c17[6])), (s.len, c17[:5] + (c17[5] * 1.01, c17[6]))], pl, faces, do, dict(hands=-1, ice=[[0, 0.8], [0.8, 0.7], [s.len, 0.5]], glow=[[0, 0.6], [0.8, 0.8], [s.len, 1.0]], drops=[[round(s.len * 0.45, 3), -0.3, 5.2], [round(s.len * 0.7, 3), 0.6, 5.0]]), body,
     ko="열다섯 친구의 큰 포옹", why="영화의 심장", wish=["the glowing clock in a nest of friends", "all squeeze once"])
s.ev(0.05, "all arms close round the clock", "soft wool and wood, warm chord")
s.ev(0.85, "everybody squeezes", "a wooden creak like a happy sigh")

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
                 fireworks=[dict(t=round(rk, 3), at=[0.2, -14, 15.0], r=5.2, color=1, seed=11), dict(t=round(rk + 0.42, 3), at=[6.6, -15, 19.5], r=3.4, color=2, seed=12), dict(t=round(rk + 0.72, 3), at=[-6.4, -15, 18.6], r=3.4, color=0, seed=13)]), body,
     ko="하나! 째깍, 2027", why="바늘이 별에 닿는다", wish=["the hand jumps onto the star", "three cheer", "fireworks write 2027"])
s.ev(tk, "the big hand jumps onto the star", "the loudest TICK of the film, then three chimes")
s.ev(rk - 0.35, "a rocket climbs", "rocket whistle")
s.ev(rk, "it bursts and writes 2027", "warm boom, sparkles")

# ================================================================== 22 · Happy New Year!
s = Shot(22)
T = s.w(15)
yr = s.w(15, "year")
last = L.SHOTS["last"]["who"]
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
lx, ly, lyw = pl["lolo"]
ca, sa = math.cos(math.radians(lyw)), math.sin(math.radians(lyw))
own_ = lambda r, a, z: (lx + r * ca - a * sa, ly + r * sa + a * ca, z)      # noqa: E731
do.append(TOUCH("lolo", l=own_(-0.30, 1.16, 2.52), at=ks, until=ks + 0.40, ease=0.26, ease_out=0.16))
ARMK["lolo"] += [(ks - 0.04, ((70, 4, 30, 70), "rest"), 0.26), (ks + 0.40, ((66, 30, 0, 10), "rest"), 0.24), (ks + 1.15, ("rest", "rest"), 0.34)]
MV["lolo"].append(MOVE("lolo", head_nod=[[0, 0], [ks, 0], [ks + 0.26, 6], [ks + 0.44, 5], [ks + 0.62, -5], [ks + 1.1, 0]], head_tilt=[[0, 0], [ks, 0], [ks + 0.26, -6], [ks + 0.66, 9], [ks + 1.3, 3]], torso_pitch=[[0, 0], [ks + 0.38, -3], [ks + 0.62, 7], [ks + 1.1, 0]]))
faces["lolo"] += [(ks - 0.02, "kind"), (ks + 0.66, "amazed"), (ks + 1.5, "kind")]
HEART = dict(t=round(ks + 0.46, 3), to=[lx - 1.6, ly + 9.0, 3.4], size=1.0, dur=1.5)
HEART["from"] = [round(v, 3) for v in own_(-1.0, 2.0, 3.0)]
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
at22("pado", "jumps", [pj, pj + 0.62, 1.9, 0.9])
ARMK["pado"] += [(pj - 0.30, "droop", 0.18), (pj - 0.04, HIGH["pado"], 0.22), (pj + 0.74, "rest", 0.34)]
faces["pado"] += [(pj - 0.1, "big_joy"), (pj + 0.95, "bright")]
# Somi makes a heart before her chest
sh_ = tm(3.95)
ARMK["somi"] += [(sh_ - 0.1, "heart", 0.32), (sh_ + 1.1, "rest", 0.34)]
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
MV["tali"].append(MOVE("tali", torso_pitch=[[0, 0], [ta, 0], [ta + 0.4, 12], [ta + 0.9, 12], [ta + 1.3, 0]], head_nod=[[0, 0], [ta + 0.05, 0], [ta + 0.45, 7], [ta + 0.9, 7], [ta + 1.3, 0]], head_tilt=[[0, 0], [ta, 0], [ta + 0.45, 9], [ta + 1.3, 0]]))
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
nu, du, mw = tm(5.30), tm(5.50), tm(5.60)
for n, t_, hs, a_, d_ in (("nubi", nu, 4, (HIGH["nubi"], MIDDLE["nubi"]), 0.18), ("duru", du, 2, (WAVE["duru"]["l"], ((MIDDLE["duru"][0]), ARMS["rest"])), 0.28)):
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
shot(s, (15,), [(0, layout_cam("last"))], pl, faces, do, dict(hands=0, glow=1.0, title=dict(L.TITLE), fireworks=FW, hearts=[HEART], winks=[TWK(w1), TWK(w2)]), body,
     ko="해피 뉴 이어! 열다섯 친구", why="모두의 인사, 글자는 끝까지", wish=["HAPPY NEW YEAR 2027 whole from the first picture to the last", "all 15 faces", "wink, kiss with heart, clap, turn, high jump, heart, trunk, hops, bend, flying, hops, spin and point, waves"])
s.ev(0.12, "fifteen friends land", "many soft feet in snow, 15 voices together")
for b in FW:
    if b["t"] >= 0:
        s.ev(b["t"], "fireworks burst", "warm soft boom, never louder than the voices")
for t_, a_, b_ in ((w1, "Miso winks", "tiny sparkle"), (ks + 0.4, "Lolo blows a kiss", "little kiss, soft whoosh"), (cp + 0.25, "Tori claps", "three small claps"), (mk + 0.42, "Moko lands", "snow puff"), (pj + 0.62, "Pado lands", "soft big snow puff"), (sh_ + 0.2, "Somi's heart", "warm chime"), (bm + 0.2, "Bomi's trunk goes up", "tiny soft toot"), (pp + 0.46, "Pipo lands", "snow puff"), (wf + 0.1, "Wobi flies up", "flaps"), (so + 0.34, "Sori hops", "two soft hops"), (tv + 0.4, "Tavi lands from the spin", "snow puff"), (w2, "Miso winks again", "tiny sparkle")):
    s.ev(t_, a_, b_)
