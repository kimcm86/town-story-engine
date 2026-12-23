import json, os
# one frame each (2026-12-23, motion v6): cheer with both arms + kids jump landing, side hug, yoke swing grip,
# kids shock (hands off the head), feet on grass and on a stone with the contact shadow
D = os.path.dirname(os.path.abspath(__file__))
T = [0, 1.8, 3.6, 5.6, 7.4, 9.0]
TEXT = ["Nubi cheers and Moko jumps.", "Lolo and Mellow hug side by side.", "Moko swings.", "Nubi and Moko gasp.",
        "Nubi stands on the grass, Mellow on a stone."]
M = dict(set="kids_meadow", life=[0, 0], acting={"listen": False})
b0 = dict(M, text=TEXT[0], place={"nubi": [-2.7, 1.0, 0], "moko": [2.7, 1.0, 0]},
    do=[{"who": "nubi", "do": "pose", "pose": "both_arms_up", "face": "joy_open", "at": 0.3},
        {"who": "moko", "do": "face", "face": "grin_open", "at": 0}, {"who": "moko", "do": "jump", "at": 0.5}],
    shots=[{"at": 0, "on": ["nubi", "moko"], "size": 0.42, "height": "chest", "az": 0, "el": 6, "face_y": 0.4}])
b1 = dict(M, text=TEXT[1], place={"lolo": [-1.45, 1.0, 0], "mellow": [1.45, 1.0, 0]},
    do=[{"who": "lolo", "do": "side_hug", "to": "mellow", "face": "joy_open", "at": 0.3},
        {"who": "mellow", "do": "side_hug", "to": "lolo", "face": "happy", "at": 0.3}],
    shots=[{"at": 0, "on": ["lolo", "mellow"], "size": 0.42, "height": "chest", "az": -8, "el": 8, "face_y": 0.4}])
b2 = dict(M, text=TEXT[2], props=[{"prop": "swing_set_kids_v", "name": "swing", "pos": [0.0, 6.0, 0], "yaw": 0}],
    place={"moko": [3.1, 6.0, 0]},
    do=[{"who": "moko", "do": "swing", "on": "swing2", "at": 0, "going": True, "face": "joy_open"}],
    shots=[{"at": 0, "on": "moko", "cam": "hold", "size": 0.5, "height": "chest", "az": 18, "el": 4, "face_y": 0.42,
            "pass_by": True, "ok": ["EDGE", "BACK", "BLOCK"]}])
b3 = dict(M, text=TEXT[3], place={"nubi": [-2.4, 1.0, 0], "moko": [2.4, 1.0, 0]},
    do=[{"who": "nubi", "do": "shock", "at": 0.4}, {"who": "moko", "do": "shock", "at": 0.5}],
    shots=[{"at": 0, "on": ["nubi", "moko"], "size": 0.45, "height": "chest", "az": 0, "el": 6, "face_y": 0.4}])
SX, SY = 1.6, 12.0                                  # the stones; spot 2 (the middle one) is at (0, 0.35, 0.26)
b4 = dict(M, text=TEXT[4], props=[{"prop": "stepping_stones", "name": "stones", "pos": [SX, SY, 0]}],
    place={"nubi": [SX - 3.8, SY + 3.4, 0], "mellow": [SX, SY + 0.35, 0]},
    do=[{"who": "mellow", "do": "climb", "to": 0.26, "dur": 0.0, "at": 0},
        {"who": "nubi", "do": "face", "face": "happy", "at": 0}],
    shots=[{"at": 0, "on": ["nubi", "mellow"], "size": 0.5, "height": "chest", "az": 0, "el": 9, "face_y": 0.34,
            "ok": ["BACK"]}])
plan = dict(look="kids_golden", cast={k: k for k in ("nubi", "moko", "lolo", "mellow")},
            motion="smooth", acting=True, heights=True, beats=[b0, b1, b2, b3, b4])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
