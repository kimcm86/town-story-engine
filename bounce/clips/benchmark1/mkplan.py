"""Writes plan.json + timings.json for the benchmark scene (no narration: the beat lines only name what is staged)."""
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
T = [0.0, 1.9, 3.7, 6.1]                      # beat starts and the end
TEXT = ["Oh! Something bounces past Nubi!", "Nubi, Moko and Lolo run after it.", "They jump for joy with Tali."]
R, G, FPS = 0.65, 100.0, 24                   # ball radius, cartoon gravity (studs/s2)


def ball(touch, t_end, roll_to=None):
    """Bouncing ball path, one key per frame: `touch` = [(t, x, y), ...] where it touches the ground (the first
    may lie before 0 = already in the air at the cut); between two touches a real arc (height from the hop time).
    After the last touch it rolls to `roll_to` (x, y, t_stop) and slows down, or keeps hopping off screen.
    The prop has "roll": true: the renderer turns it about its centre by the distance travelled (propinfo)."""
    keys = []
    for q in range(int(round(t_end * FPS)) + 1):
        t = q / FPS
        k = max([i for i in range(len(touch)) if touch[i][0] <= t] or [0])
        if k + 1 < len(touch):
            (t0, x0, y0), (t1, x1, y1) = touch[k], touch[k + 1]
            u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
            x, y, z = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, G * (t1 - t0) ** 2 / 2 * u * (1 - u)
        else:
            t0, x0, y0 = touch[-1]
            if roll_to:
                u = min(1.0, max(0.0, (t - t0) / (roll_to[2] - t0)))
                e = 1 - (1 - u) ** 2                                  # slows to a stop
                x, y, z = x0 + (roll_to[0] - x0) * e, y0 + (roll_to[1] - y0) * e, 0.0
            else:
                x, y, z = x0, y0, 0.0
        keys.append([round(t, 4), round(x, 3), round(y, 3), 0, round(z, 3)])      # z = the gap under the ball
    return keys

b0 = dict(text=TEXT[0], set="kids_meadow", life=[0, 0],
    place={"nubi": [4.0, 6.0, 0]},
    props=[{"prop": "soccer_ball", "name": "ball", "pos": [5.8, -3.0, 2.0],
            "roll": True, "path": ball([(-0.3, 5.8, -6.4), (0.2, 6.1, 1.4), (0.75, 6.1, 10.0), (1.2, 8.2, 16.6), (1.6, 9.6, 22.0),
                          (1.95, 10.6, 26.4), (2.3, 11.4, 30.0)], T[1] - T[0])}],
    do=[{"who": "nubi", "do": "face", "face": "happy", "at": 0},
        {"who": "nubi", "do": "look_at", "target": "prop:ball", "at": 0.12},
        {"who": "nubi", "do": "surprise", "at": 0.27, "then": "grin_open", "then_at": 0.85},
        {"who": "nubi", "do": "resolve", "at": 0.92, "until": 1.6, "face": "grin_open"},
        {"who": "nubi", "do": "run", "to": [7.6, 28], "at": 1.6, "through": True}],
    sfx=[["boing", 0.2, 0.3], ["boing", 0.75, 0.3]],
    shots=[{"at": 0, "on": "nubi", "cam": "zoom_in", "size": 0.5, "to_size": 0.62, "height": "shoulder",
            "az": 7, "el": 6, "world_az": True, "over": 1.0, "pass_by": True}])

NX = 4.0                               # nubi's lane; moko and lolo one and two lanes to the left, a little behind
MO, LO = (-4.9, -2.0), (-9.7, -3.2)    # where they settle, seen from nubi
BX = NX + 3.5                          # the ball hops along between the lens and the friends
V1 = 13.0                              # studs/s at pace 0.72
b1 = dict(text=TEXT[1], set="kids_meadow", life=[0, 0], acting={"listen": False},
    place={"nubi": [NX, -14.0, 0], "moko": [NX + MO[0] - 3.5, -19.2, -25], "lolo": [NX + LO[0] - 2.5, -24.8, -15]},
    props=[{"prop": "soccer_ball", "name": "ball", "pos": [BX, -8.0, 2.0],
            "roll": True, "path": ball([(-0.2, BX, -11.0), (0.25, BX, -5.0), (0.67, BX, 0.4), (1.03, BX, 4.9),
                          (1.33, BX, 8.5), (1.58, BX, 11.4), (1.8, BX, 13.9), (2.0, BX, 16.1)],
                         T[2] - T[1])}],
    do=[{"who": "nubi", "do": "run", "to": [NX, 30], "at": 0, "from": "moving", "through": True, "pace": 0.72},
        {"who": "moko", "do": "run", "to": [NX + MO[0], -14 + V1 * 0.75 + MO[1]], "at": 0, "from": "moving", "pace": 0.95},
        {"who": "moko", "do": "run", "to": [NX + MO[0], 30], "at": 0.75, "through": True, "pace": 0.72},
        {"who": "lolo", "do": "run", "to": [NX + LO[0], -14 + V1 * 1.0 + LO[1]], "at": 0, "from": "moving", "pace": 1.0},
        {"who": "lolo", "do": "run", "to": [NX + LO[0], 30], "at": 1.0, "through": True, "pace": 0.72},
        {"who": "nubi", "do": "face", "face": "grin_open", "at": 0},
        {"who": "moko", "do": "face", "face": "joy_open", "at": 0},
        {"who": "lolo", "do": "face", "face": "joy_open", "at": 0},
        {"who": "nubi", "do": "look_at", "target": "prop:ball", "at": 0, "until": 0.55, "then": "moko"},
        {"who": "nubi", "do": "look_at", "target": "prop:ball", "at": 1.0},
        {"who": "nubi", "do": "face", "face": "joy_open", "at": 0.6},
        {"who": "moko", "do": "look_at", "target": "nubi", "at": 0, "until": 0.9, "then": "prop:ball"},
        {"who": "lolo", "do": "look_at", "target": "prop:ball", "at": 0},
        {"who": "lolo", "do": "blink", "at": 1.25}],
    sfx=[["boing", 0.25, 0.22], ["boing", 0.67, 0.2], ["boing", 1.03, 0.16], ["boing", 1.33, 0.12]],
    shots=[{"at": 0, "on": "nubi", "cam": "track_front", "size": 0.36, "to_size": 0.42, "side": -0.22,
            "height": "chest", "az": -40, "el": 5, "world_az": True, "follow": True, "pass_by": True,
            "roll": 4, "to_roll": 9}])

b2 = dict(text=TEXT[2], set="kids_meadow", life=[0, 0],
    place={"nubi": [1.2, 4.4, 0], "moko": [1.9, -3.0, 0], "lolo": [3.5, 0.8, 0], "tali": [-3.3, 12.8, -14]},
    props=[{"prop": "soccer_ball", "name": "ball", "pos": [5.0, 8.0, 1.0],
            "roll": True, "path": ball([(-0.15, 3.4, 10.0), (0.15, 3.2, 13.0), (0.38, 3.0, 15.2), (0.55, 2.9, 16.6)], T[3] - T[2],
                         roll_to=(2.5, 17.9, 1.2))}],
    do=[{"who": "tali", "do": "face", "face": "happy", "at": 0},
        {"who": "tali", "do": "look_at", "target": "nubi", "at": 0.05, "until": 1.0},
        {"who": "tali", "do": "surprise", "at": 0.12, "amount": 0.7, "then": "joy_open", "then_at": 0.8},
        {"who": "tali", "do": "splash", "at": 1.08, "height": 1.5, "drops": False, "face": "joy_open"},
        {"who": "nubi", "do": "run", "to": [1.1, 9.4], "at": 0, "from": "moving", "pace": 0.72},
        {"who": "nubi", "do": "leap", "to": [0.1, 16.2], "at": 0.3},
        {"who": "moko", "do": "run", "to": [1.6, 9.2], "at": 0, "from": "moving", "pace": 0.72},
        {"who": "moko", "do": "splash", "at": 1.06, "height": 1.7, "drops": False, "face": "joy_open"},
        {"who": "lolo", "do": "run", "to": [3.5, 6.4], "at": 0, "from": "moving", "pace": 0.72},
        {"who": "lolo", "do": "leap", "to": [3.4, 12.8], "at": 0.46, "height": 2.2},
        {"who": "nubi", "do": "face", "face": "joy_open", "at": 0},
        {"who": "moko", "do": "face", "face": "grin_open", "at": 0},
        {"who": "lolo", "do": "face", "face": "joy_open", "at": 0},
        {"who": "moko", "do": "look", "to": "nubi", "at": 2.1},
        {"who": "lolo", "do": "look", "turn": 22, "nod": 4, "at": 2.12},
        {"who": "nubi", "do": "eyes_open", "at": 0.9, "until": 1.6},
        {"who": "tali", "do": "blink", "at": 1.72},
        {"who": "nubi", "do": "eyes_open", "at": 1.95}, {"who": "moko", "do": "eyes_open", "at": 1.95},
        {"who": "lolo", "do": "eyes_open", "at": 1.95}, {"who": "tali", "do": "eyes_open", "at": 1.95},
        {"who": "nubi", "do": "look", "turn": -26, "nod": -8, "at": 1.95},
        {"who": "tali", "do": "look", "to": "nubi", "at": 2.0}],
    sfx=[["boing", 0.15, 0.12], ["sparkle", 1.3, 0.4]],
    shots=[{"at": 0, "on": "nubi", "cam": "zoom_in", "size": 0.34, "to_size": 0.375, "side": -0.035,
            "height": "chest", "az": 6, "el": 11, "face_y": 0.655, "world_az": True, "pose_at": 2.35}])

plan = dict(look="kids_golden", cast={"nubi": "nubi", "moko": "moko", "lolo": "lolo", "tali": "tali"}, motion="smooth", acting=True,
            heights=True, beats=[b0, b1, b2])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))      # no narration: no word captions
