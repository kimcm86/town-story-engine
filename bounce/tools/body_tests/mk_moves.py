"""Body-type motion tests 2: writes bounce/clips/bt_moves. Beats:
0 jump   1 sit on the floor and stand up   2 swing (tali, mellow)   3 swing (moko, lolo)   4 side hugs   5 piggyback"""
import json, os, sys
REPO = sys.argv[1]
D = os.path.join(REPO, "bounce", "clips", "bt_moves"); os.makedirs(D, exist_ok=True)
WHO = ["tali", "nubi", "mellow", "lolo", "moko"]
X = {w: -8.0 + 4.0 * i for i, w in enumerate(WHO)}
T = [0.0, 2.5, 6.0, 8.5, 11.0, 13.5, 17.5, 19.5]
TEXT = ["The five friends jump.", "They sit down and stand up.", "Tali and Mellow swing.", "Moko and Lolo swing.", "Hugs for everyone.", "Mellow carries Nubi.", "High five."]
def faces(f="happy", who=WHO): return [{"who": w, "do": "face", "face": f, "at": 0} for w in who]
def shot(on, size=0.3, az=0, **k): return dict({"at": 0, "on": on, "size": size, "az": az, "el": 5, "ok": ["BACK", "TINY", "EDGE", "BLOCK", "CUT"]}, **k)
B = dict(set="kids_meadow", life=[0, 0], acting={"listen": False}, still_ok=True)
SWING = [{"prop": "swing_set_kids_v", "name": "swing", "pos": [0.0, 6.0, 0], "yaw": 0}]
beats = [
 dict(B, text=TEXT[0], place={w: [X[w], 0.0, 0] for w in WHO},
      do=[{"who": w, "do": "jump", "at": 0.6 + 0.1 * i} for i, w in enumerate(WHO)] + faces("joy_open"), shots=[shot("mellow", 0.22)]),
 dict(B, text=TEXT[1], place={w: [X[w], 0.0, 0] for w in WHO},
      do=[{"who": w, "do": "sit", "on": "floor", "at": 0.3, "until": 2.0} for w in WHO] + [{"who": w, "do": "stand", "at": 2.1} for w in WHO] + faces(), shots=[shot("mellow", 0.22, az=25)]),
 dict(B, text=TEXT[2], props=SWING, place={"tali": [-3.1, 6.0, 0], "mellow": [3.1, 6.0, 0]},
      do=[{"who": "tali", "do": "swing", "on": "swing1", "at": 0, "going": True}, {"who": "mellow", "do": "swing", "on": "swing2", "at": 0, "going": True}] + faces("joy_open", ["tali", "mellow"]), shots=[shot("mellow", 0.3, az=35)]),
 dict(B, text=TEXT[3], props=SWING, place={"moko": [-3.1, 6.0, 0], "lolo": [3.1, 6.0, 0]},
      do=[{"who": "moko", "do": "swing", "on": "swing1", "at": 0, "going": True}, {"who": "lolo", "do": "swing", "on": "swing2", "at": 0, "going": True}] + faces("joy_open", ["moko", "lolo"]), shots=[shot("moko", 0.3, az=35)]),
 dict(B, text=TEXT[4], place={"lolo": [-1.385, 1.0, 0], "mellow": [1.385, 1.0, 0], "tali": [-9.38, 1.0, 0], "moko": [-6.62, 1.0, 0], "nubi": [6.55, 1.0, 0]},
      do=[{"who": "lolo", "do": "side_hug", "to": "mellow", "at": 0.3}, {"who": "mellow", "do": "side_hug", "to": "lolo", "at": 0.3},
          {"who": "tali", "do": "side_hug", "to": "moko", "at": 0.3}, {"who": "moko", "do": "side_hug", "to": "tali", "at": 0.3}] + faces(), shots=[shot("mellow", 0.3)]),
 dict(B, text=TEXT[5], place={"mellow": [0.0, 0.0, 0], "nubi": [0.0, -2.6, 0]},
      do=[{"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.3}, {"who": "mellow", "do": "walk", "to": [0.0, 6.0], "at": 1.6}] + faces("joy_open", ["mellow", "nubi"]), shots=[shot("mellow", 0.3, az=40)]),
 dict(B, text=TEXT[6], place={"tali": [-1.6, 0.0, 0], "moko": [1.6, 0.0, 0], "nubi": [5.6, 0.0, 0], "lolo": [8.8, 0.0, 0]},
      do=[{"who": "tali", "do": "high_five", "to": "moko", "at": 0.8}, {"who": "nubi", "do": "high_five", "to": "lolo", "at": 0.8}] + faces("happy", ["tali", "moko", "nubi", "lolo"]), shots=[shot("moko", 0.3)]),
]
if os.environ.get("NO_PIGGY"): beats, TEXT, T = beats[:5], TEXT[:5], T[:6]
plan = dict(look="kids_golden", cast={w: w for w in WHO}, motion="smooth", acting=True, heights=True, beats=beats)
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
