import json, os
# the one-two-three ritual (moves/ritual.py): nubi and mellow, side and front
D = os.path.dirname(os.path.abspath(__file__))
TEXT = ["Ready? One, two, three, hop!", "Again! One, two, three, hop!"]
WT = [[0.0, 0.5, 1.1, 1.7, 2.3], [3.0, 3.5, 4.1, 4.7, 5.3]]
END = 6.0
def beat(i, place, shot):
    return dict(text=TEXT[i], set="kids_track", life=[0, 0], acting={"listen": False}, place=place,
        do=[{"who": "nubi", "do": "count3"}, {"who": "mellow", "do": "count3"},
            {"who": "nubi", "do": "face", "face": "grin_open", "at": 0}, {"who": "mellow", "do": "face", "face": "happy", "at": 0}],
        shots=[shot])
# side: one behind the other along the track, so neither hides the other; front: side by side, 4.6 studs apart
SIDE = beat(0, {"nubi": [2.75, 12.6, 0], "mellow": [2.75, 8.0, 0]},
            {"at": 0, "on": ["nubi", "mellow"], "size": 0.3, "height": "chest", "az": 84, "el": 6, "face_y": 0.42, "ok": ["BACK"]})
FRONT = beat(1, {"nubi": [0.45, 8.0, 0], "mellow": [5.05, 8.0, 0]},
             {"at": 0, "on": ["nubi", "mellow"], "size": 0.3, "height": "chest", "az": 4, "el": 7, "face_y": 0.42})
plan = dict(look="kids_golden", cast={"nubi": "nubi", "mellow": "mellow"}, motion="smooth", acting=True, heights=True,
            beats=[SIDE, FRONT])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    for k, w in enumerate(tx.split()):
        words.append(w); times.append([WT[i][k], round(WT[i][k] + 0.4, 3)])
json.dump(dict(words=words, times=times, duration=END), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
