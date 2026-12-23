import json, os
# arm clamp (raised arms clear of face, ears, gills, horns) and the side hug: one frame each
D = os.path.dirname(os.path.abspath(__file__))
T = [0, 2.0, 4.0]
TEXT = ["Nubi cheers, Tali waves, Moko jumps.", "Lolo and Mellow hug side by side."]
b0 = dict(text=TEXT[0], set="kids_meadow", life=[0, 0], acting={"listen": False},
    place={"nubi": [0.0, 1.0, 0], "tali": [-6.4, 0.4, 8], "moko": [6.4, 0.4, -8]},
    do=[{"who": "nubi", "do": "pose", "pose": "both_arms_up", "face": "joy_open", "at": 0.3},
        {"who": "tali", "do": "wave", "at": 0.3},
        {"who": "moko", "do": "jump", "at": 0.7}],
    shots=[{"at": 0, "on": "tali", "size": 0.45, "height": "chest", "az": 0, "el": 8, "face_y": 0.4}])
b1 = dict(text=TEXT[1], set="kids_meadow", life=[0, 0], acting={"listen": False},
    place={"lolo": [-1.45, 1.0, 0], "mellow": [1.45, 1.0, 0]},
    do=[{"who": "lolo", "do": "side_hug", "to": "mellow", "face": "joy_open", "at": 0.3},
        {"who": "mellow", "do": "side_hug", "to": "lolo", "face": "happy", "at": 0.3}],
    shots=[{"at": 0, "on": "lolo", "size": 0.42, "height": "chest", "az": -8, "el": 8, "face_y": 0.4, "side": -0.2}])
plan = dict(look="kids_golden", cast={k: k for k in ("nubi", "tali", "moko", "lolo", "mellow")},
            motion="smooth", acting=True, heights=True, beats=[b0, b1])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
