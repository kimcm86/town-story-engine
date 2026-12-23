"""Film-move tests on the new bodies: writes bounce/clips/bt_film (the moves "Step, Step, Mellow!" uses, each from
two angles). mk_film.py <repo> [what ...]   what: swing swing2 run walk jump hug wave (default: all)"""
import json, os, sys
REPO = sys.argv[1]
WHAT = sys.argv[2:] or ["swing", "swing2", "run", "walk", "jump", "hug", "wave"]
D = os.path.join(REPO, "bounce", "clips", "bt_film"); os.makedirs(D, exist_ok=True)
WHO = ["tali", "nubi", "mellow", "lolo", "moko"]
OK = ["BACK", "TINY", "EDGE", "BLOCK", "CUT"]
def faces(f="happy", who=WHO): return [{"who": w, "do": "face", "face": f, "at": 0} for w in who]
def shot(on, size=0.3, az=0, **k): return dict({"at": 0, "on": on, "size": size, "az": az, "el": 5, "world_az": True, "ok": OK}, **k)
B = dict(set="kids_meadow", life=[0, 0], acting={"listen": False}, still_ok=True)
SW = [{"prop": "swing_set_kids", "name": "swing", "pos": [0.0, 6.0, 0], "yaw": 0}]
beats, text, durs = [], [], []
def add(tx, dur, **k):
    beats.append(dict(B, text=tx, **k)); text.append(tx); durs.append(dur)
def swing(a, b_):
    for on, az, sz in ((b_, -30, 0.5), (b_, -68, 0.5), (a, -30, 0.5), (a, -68, 0.5)):
        add("%s and %s swing." % (a, b_), 2.2, props=SW, place={a: [-3.1, 6.0, 0], b_: [3.1, 6.0, 0]},
            do=[{"who": a, "do": "swing", "on": "swing1", "at": 0, "going": True}, {"who": b_, "do": "swing", "on": "swing2", "at": 0, "going": True}] + faces("happy", [a, b_]),
            shots=[shot({"x": 3.1 if on == b_ else -3.1, "y": 6.0, "z": 3.4}, sz, az=az if on == b_ else -az, height="chest", cam="hold")])
if "swing" in WHAT: swing("tali", "moko")
if "swing2" in WHAT: swing("lolo", "mellow"); swing("nubi", "moko")
X = {w: -9.6 + 4.8 * i for i, w in enumerate(WHO)}
if "run" in WHAT:
    for az in (-80, -20):
        add("They run.", 3.0, place={w: [X[w], -6.0 + 0.0 * i, 0] for i, w in enumerate(WHO)},
            do=[{"who": w, "do": "run", "to": [X[w], 9.0], "at": 0.2, "speed": 6.0} for w in WHO] + faces(),
            shots=[shot({"x": 0.0, "y": 2.0}, 0.2, az=az, height="chest")])
if "walk" in WHAT:
    for az in (-80, -20):
        add("They walk.", 3.4, place={w: [X[w], -4.0, 0] for w in WHO},
            do=[{"who": w, "do": "walk", "to": [X[w], 6.0 if w != "mellow" else 2.0], "at": 0.2, "speed": 4.2 if w != "mellow" else 2.0} for w in WHO] + faces(),
            shots=[shot({"x": 0.0, "y": 1.0}, 0.2, az=az, height="chest")])
if "jump" in WHAT:
    J = [("nubi", 2.6, 14), ("moko", 2.4, -10), ("lolo", 2.3, 12), ("mellow", 1.9, 9), ("tali", 2.2, 10)]
    for az in (-8, -84):
        add("They all jump across.", 3.2, place={w: [X[w], 0.0, 0] for w in WHO},
            do=[{"who": w, "do": "jump", "at": 0.8, "dy": 3.8, "height": h} for w, h, _p in J]
               + [{"who": w, "do": "pose", "pose": {"torso.pitch": p, "arms.raise": [55, 55], "arms.swing": [20, -20]}, "at": 1.55} for w, h, p in J]
               + [{"who": w, "do": "pose", "pose": "neutral", "at": 1.9} for w, h, p in J] + faces(),
            shots=[shot({"x": 0.0, "y": 2.6}, 0.22, az=az, height="chest")])
if "wave" in WHAT:
    for az in (0, -60, -90):
        add("They wave.", 2.6, place={w: [X[w], 0.0, 0] for w in WHO},
            do=[{"who": w, "do": "wave", "at": 0.3} for w in WHO] + [{"who": w, "do": "surprise", "at": 1.4} for w in WHO] + faces(),
            shots=[shot({"x": 0.0, "y": 0.0}, 0.22, az=az, height="chest")])
plan = dict(look="kids_golden", cast={w: w for w in WHO}, motion="smooth", acting=True, heights=True, beats=beats)
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), indent=1)
words, times, t = [], [], 0.0
for tx, du in zip(text, durs):
    ws = tx.split()
    for k, w in enumerate(ws):
        words.append(w); times.append([round(t + du * k / len(ws), 3), round(t + du * (k + 1) / len(ws), 3)])
    t += du
json.dump(dict(words=words, times=times, duration=t), open(os.path.join(D, "timings.json"), "w"))
json.dump(dict(words=[], times=[]), open(os.path.join(D, "captions.json"), "w"))
open(os.path.join(D, "story.py"), "w").write(open(os.path.join(REPO, "bounce", "clips", "mellow_race2", "story.py")).read())
print(len(beats), "beats", t, "s")
