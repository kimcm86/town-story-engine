import json, os
# contact shadows away from the walk: standing on grass (nubi), a jump landing (moko), standing on a stepping
# stone (mellow, stone top 0.26 up). One close frame each.
D = os.path.dirname(os.path.abspath(__file__))
T = [0, 1.5, 3.0, 4.5]
TEXT = ["Nubi stands on the grass.", "Moko jumps and lands.", "Mellow stands on a stone."]
SX, SY = 0.0, 12.0                                  # the stones; spot 2 (the middle one) is at (0, 0.35, 0.26)
def cam(who): return [{"at": 0, "on": who, "size": 0.6, "height": "chest", "az": 62, "el": 8, "face_y": 0.36, "ok": ["BACK"]}]
b0 = dict(text=TEXT[0], set="kids_meadow", life=[0, 0], acting={"listen": False}, place={"nubi": [0.0, 12.5, 0]},
          do=[{"who": "nubi", "do": "face", "face": "happy", "at": 0}], shots=cam("nubi"))
b1 = dict(text=TEXT[1], set="kids_meadow", life=[0, 0], acting={"listen": False}, place={"moko": [0.0, 12.5, 0]},
          do=[{"who": "moko", "do": "jump", "at": 0.2}], shots=cam("moko"))
b2 = dict(text=TEXT[2], set="kids_meadow", life=[0, 0], acting={"listen": False},
          props=[{"prop": "stepping_stones", "name": "stones", "pos": [SX, SY, 0]}],
          place={"mellow": [SX, SY + 0.35, 0]},
          do=[{"who": "mellow", "do": "climb", "to": 0.26, "dur": 0.0, "at": 0},
              {"who": "mellow", "do": "hop", "at": 0.5}], shots=cam("mellow"))
plan = dict(look="kids_golden", cast={"nubi": "nubi", "moko": "moko", "mellow": "mellow"},
            motion="smooth", acting=True, heights=True, beats=[b0, b1, b2])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
