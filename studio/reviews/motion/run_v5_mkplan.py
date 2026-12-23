"""Proof clip for the jointed walk / run (2026-12-22, v5): writes plan.json + timings.json.
(a) nubi, moko and lolo jog toward the camera, the camera backs away with them
(b) nubi from the side, whole body, the camera tracks, the ground slides past
(c) mellow walks
(d) nubi starts from standing, runs and stops
Feet and ground are in the picture in every shot. No narration: the lines only name what is staged."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T = [0.0, 2.5, 5.0, 7.5, 10.5]
TEXT = ["Nubi, Moko and Lolo run along the track.", "Moko and Lolo run.", "Mellow walks.", "Nubi runs and stops."]
L1, L2, L3 = -2.75, 2.75, 8.25                 # lanes

C0 = 2.75                                      # nubi in front in the middle, moko and lolo a little behind at the sides
ba = dict(text=TEXT[0], set="kids_track", life=[0, 0], acting={"listen": False},
    place={"nubi": [C0, 8.0, 0], "moko": [C0 - 3.0, 5.2, 0], "lolo": [C0 + 3.0, 5.6, 0]},
    do=[{"who": "nubi", "do": "run", "to": [C0, 60], "at": 0, "from": "moving", "through": True},
        {"who": "moko", "do": "run", "to": [C0 - 3.0, 60], "at": 0, "from": "moving", "through": True, "pace": 1.03},
        {"who": "lolo", "do": "run", "to": [C0 + 3.0, 60], "at": 0, "from": "moving", "through": True},
        {"who": "nubi", "do": "face", "face": "determined", "at": 0},
        {"who": "nubi", "do": "eyes_open", "at": 0, "until": 0.8},
        {"who": "nubi", "do": "look_at", "target": "moko", "at": 0.85, "until": 1.35},
        {"who": "nubi", "do": "face", "face": "joy_open", "at": 0.95},
        {"who": "nubi", "do": "blink", "at": 1.6},
        {"who": "nubi", "do": "face", "face": "grin_open", "at": 1.8},
        {"who": "moko", "do": "face", "face": "grin_open", "at": 0},
        {"who": "moko", "do": "look_at", "target": "nubi", "at": 0.5, "until": 1.3},
        {"who": "moko", "do": "face", "face": "joy_open", "at": 1.05},
        {"who": "moko", "do": "blink", "at": 2.0},
        {"who": "lolo", "do": "face", "face": "happy", "at": 0},
        {"who": "lolo", "do": "blink", "at": 0.5},
        {"who": "lolo", "do": "face", "face": "joy_open", "at": 1.4},
        {"who": "lolo", "do": "look_at", "target": "nubi", "at": 1.5, "until": 2.1}],
    shots=[{"at": 0, "on": "nubi", "cam": "track_front", "size": 0.37, "height": "chest", "az": 3,
            "el": 7, "face_y": 0.40, "fov": 40, "follow": True, "pass_by": True}])

bb = dict(text=TEXT[1], set="kids_track", life=[0, 0], acting={"listen": False},
    place={"moko": [L3 - 3.6, 8.0, 0], "lolo": [L3, 11.3, 0]},
    do=[{"who": "moko", "do": "run", "to": [L3 - 3.6, 70], "at": 0, "from": "moving", "through": True},
        {"who": "lolo", "do": "run", "to": [L3, 73.3], "at": 0, "from": "moving", "through": True},
        {"who": "moko", "do": "face", "face": "grin_open", "at": 0},
        {"who": "lolo", "do": "face", "face": "joy_open", "at": 0},
        {"who": "moko", "do": "look_at", "target": "lolo", "at": 0.6, "until": 1.4},
        {"who": "lolo", "do": "blink", "at": 0.9}, {"who": "moko", "do": "blink", "at": 1.8}],
    shots=[{"at": 0, "on": "moko", "cam": "track_side", "size": 0.42, "height": "chest", "az": 84, "el": 6,
            "face_y": 0.46, "side": 0.2, "follow": True, "pass_by": True, "ok": ["BACK"]}])

bc = dict(text=TEXT[2], set="kids_track", life=[0, 0], acting={"listen": False},
    place={"mellow": [L3, 20.0, 0]},
    do=[{"who": "mellow", "do": "walk", "to": [L3, 60], "at": 0, "from": "moving", "through": True},
        {"who": "mellow", "do": "face", "face": "happy", "at": 0}],
    shots=[{"at": 0, "on": "mellow", "cam": "track_side", "size": 0.62, "height": "chest", "az": 64, "el": 6, "face_y": 0.41,
            "follow": True, "pass_by": True}])

bd = dict(text=TEXT[3], set="kids_track", life=[0, 0], acting={"listen": False}, still_ok=True,
    place={"nubi": [L3, 10.0, 0]},
    do=[{"who": "nubi", "do": "face", "face": "happy", "at": 0},
        {"who": "nubi", "do": "run", "to": [L3, 17.6], "at": 0.3},
        {"who": "nubi", "do": "face", "face": "grin_open", "at": 0.5},
        {"who": "nubi", "do": "look_at", "target": "camera", "at": 2.42, "body": 0.35}],   # stop, then look: eyes, head, body
    shots=[{"at": 0, "on": "nubi", "cam": "track_side", "size": 0.5, "height": "chest", "az": 76, "el": 5, "face_y": 0.46, "ok": ["BACK"],
            "follow": True, "pass_by": True}])

plan = dict(look="kids_golden", cast={"nubi": "nubi", "moko": "moko", "lolo": "lolo", "mellow": "mellow"},
            motion="smooth", acting=True, heights=True, beats=[ba, bb, bc, bd])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
