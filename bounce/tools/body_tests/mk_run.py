"""Body-type motion tests: writes bounce/clips/bt_run/{plan.json,timings.json,story.py}. Beats:
0 five run side by side (already moving)   1 start from standing, run, stop   2 five walk"""
import json, os, sys
REPO = sys.argv[1]
D = os.path.join(REPO, "bounce", "clips", "bt_run"); os.makedirs(D, exist_ok=True)
WHO = ["tali", "nubi", "mellow", "lolo", "moko"]
X = {w: -9.4 + 4.7 * i for i, w in enumerate(WHO)}
Y = {w: 3.6 * i - 14.0 for i, w in enumerate(WHO)}      # staggered: every friend shows in profile from the side
T = [0.0, 3.0, 6.5, 9.5, 11.5]
TEXT = ["The five friends run along the track.", "They run and stop.", "They walk.", "They run to us."]
def faces(f="joy_open"): return [{"who": w, "do": "face", "face": f, "at": 0} for w in WHO]
SIDE = {"at": 0, "on": "mellow", "cam": "track_side", "size": 0.36, "height": "chest", "az": 72, "el": 5, "face_y": 0.42, "ok": ["BACK", "TINY", "EDGE", "BLOCK"], "follow": True, "pass_by": True}
b0 = dict(text=TEXT[0], set="kids_meadow", life=[0, 0], acting={"listen": False},
          place={w: [X[w], Y[w], 0] for w in WHO},
          do=[{"who": w, "do": "run", "to": [X[w], 60 + Y[w]], "at": 0, "from": "moving", "through": True} for w in WHO] + faces(),
          shots=[SIDE])
b1 = dict(text=TEXT[1], set="kids_meadow", life=[0, 0], acting={"listen": False}, still_ok=True,
          place={w: [X[w], Y[w], 0] for w in WHO},
          do=[{"who": w, "do": "run", "to": [X[w], 9.0 + Y[w]], "at": 0.3} for w in WHO] + faces("grin_open"),
          shots=[SIDE])
b2 = dict(text=TEXT[2], set="kids_meadow", life=[0, 0], acting={"listen": False},
          place={w: [X[w], Y[w], 0] for w in WHO},
          do=[{"who": w, "do": "walk", "to": [X[w], 60 + Y[w]], "at": 0, "from": "moving", "through": True} for w in WHO] + faces("happy"),
          shots=[SIDE])
plan = dict(look="kids_golden", cast={w: w for w in WHO}, motion="smooth", acting=True, heights=True, beats=[b0, b1, b2, dict(b0, text=TEXT[3], shots=[{"at": 0, "on": "mellow", "cam": "track_front", "size": 0.2, "follow": True, "ok": ["BACK", "TINY", "EDGE", "BLOCK"]}])])
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times = [], []
for i, tx in enumerate(TEXT):
    ws = tx.split()
    for k, w in enumerate(ws):
        a = T[i] + (T[i + 1] - T[i]) * k / len(ws)
        words.append(w); times.append([round(a, 3), round(a + (T[i + 1] - T[i]) / len(ws), 3)])
json.dump(dict(words=words, times=times, duration=T[-1]), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
open(os.path.join(D, "story.py"), "w").write(open(os.path.join(REPO, "bounce", "clips", "run_v4", "story.py")).read())
