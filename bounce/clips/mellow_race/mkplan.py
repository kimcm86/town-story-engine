import json
# mellow_race staging v1. Lessons from nubi_ball: faces big (medium/close), groups on a diagonal into the screen,
# big props only at the frame edge, every named thing on screen, shots <= 3 s, hook in the first second.
# World: the race runs toward +y. Camera az 0 (world) = in front of a runner (faces), az 180 = behind.
L = [l for l in open('scripts/mellow_race.txt').read().strip().split('\n')]
ALL = ["nubi", "moko", "lolo", "mellow"]


def RIB(x=0.0, y=0.0, scale=1.0, **k):
    d = {"prop": "finish_ribbon_low", "name": "finish ribbon", "pos": [x, y, 0], "scale": scale}; d.update(k); return d


def PUD(x, y):
    return {"prop": "puddle_kids", "name": "puddle", "pos": [x, y, 0]}


def SWING(x, y, yaw=0):
    return {"prop": "swing_set", "name": "swing", "pos": [x, y, 0], "yaw": yaw}


def SAND(x, y):
    return {"prop": "sandbox", "name": "sandbox", "pos": [x, y, 0]}


def B(i, place, do, shots, props=(), **kw):
    b = {"text": L[i], "set": "kids_meadow", "life": [0, 0], "place": place, "do": do, "shots": shots}
    if props:
        b["props"] = list(props)
    b.update(kw); return b


def sh(on, size="medium", h="shoulder", az=0, at=0, **k):
    d = {"at": at, "on": on, "size": size, "height": h, "az": az, "world_az": True}; d.update(k); return d


F = lambda who, face, at=0: {"who": who, "do": "face", "face": face, "at": at}
R = lambda who, to, at=0, **k: dict({"who": who, "do": "run", "to": to, "at": at}, **k)
Wk = lambda who, to, at=0, **k: dict({"who": who, "do": "walk", "to": to, "at": at}, **k)
STEP = lambda at: ["step_grass", at, 0.6]

beats = [
 # 0 hook: Nubi zooms in to the start line, "Ready, set, GO!" and the three dash off toward the lens
 B(0, {"nubi": [5.6, 0.4, 0], "moko": [0.2, -2.0, 0], "lolo": [-1.8, -5.6, 0], "mellow": [-3.4, -9.2, 0]},
   [R("nubi", [2.6, 1.6], 0), F("nubi", "joy", 0.3), F("moko", "grin"), F("lolo", "grin"), F("mellow", "happy"),
    R("nubi", [2.6, 16], "w2"), R("moko", [0.2, 12.4], "w2+0.15"), R("lolo", [-1.8, 8.8], "w2+0.3")],
   [sh(["nubi", "moko"], "medium", "chest", az=10, pose_at=0.7), sh("nubi", "medium", az=0, at="w3", follow=True)],
   sfx=[["whoosh", "w2", 0.6]]),
 # 1 the three zoom off toward the camera ... then from behind: the finish ribbon far ahead (race direction)
 B(1, {"nubi": [2.6, -2.0, 0], "moko": [0.0, -5.6, 0], "lolo": [-2.6, -9.2, 0]},
   [R("nubi", [2.6, 44], 0), R("moko", [0.0, 40.4], 0), R("lolo", [-2.6, 36.8], 0),
    F("nubi", "joy"), F("moko", "grin"), F("lolo", "joy")],
   [sh(["nubi", "moko", "lolo"], "medium", "chest", az=10, follow=True),
    # from beyond the finish ribbon: the three zoom toward it, faces to the lens, seen through the tape
    sh(["prop:finish_ribbon_low"], 0.4, "shoulder", az=0, at="w6")],
   [RIB(0, 47, scale=1.4)], sfx=[["whoosh", 0.1, 0.5]]),
 # 2 Mellow walks slowly, step, step, step (3/4 view)
 B(2, {"mellow": [0, 0, 0]},
   [F("mellow", "happy"), Wk("mellow", [0, 2.2], "w1"), Wk("mellow", [0, 4.6], "w3")],
   [sh("mellow", "medium", az=30, follow=True), sh("mellow", "medium", az=-35, at="w3", follow=True)],
   sfx=[STEP("w3"), STEP("w4"), STEP("w5")]),
 # 3 Nubi up the track turns back and waves (ribbon behind him)
 B(3, {"nubi": [0, 0, 180]},
   [{"who": "nubi", "do": "wave", "at": 0.1, "face": "joy"}, {"who": "nubi", "do": "hop", "at": "w2"}],
   [sh("nubi", "close", az=200)], [RIB(-1.0, 16, scale=1.4)]),
 # 4 Mellow smiles: step, step, step
 B(4, {"mellow": [0, 0, 0]},
   [F("mellow", "happy", "w1"), Wk("mellow", [0, 3.0], "w2")],
   [sh("mellow", "medium", az=25), sh("mellow", "medium", az=-30, at="w2", follow=True)],
   sfx=[STEP("w2"), STEP("w3"), STEP("w4")]),
 # 5 Lolo runs, stops, sees the puddle
 B(5, {"lolo": [-3.5, -3.5, -45]},
   [R("lolo", [0, 0], 0), {"who": "lolo", "do": "look", "turn": -15, "nod": 25, "at": "w2"},
    {"who": "lolo", "do": "shock", "at": "w4"}, F("lolo", "joy", "w4")],
   [sh("lolo", 0.45, az=-15, pose_at="w3")], [PUD(0.6, 2.4)]),
 # 6 "Just one splash!" Lolo hops in the puddle (Mellow walks by far behind)
 B(6, {"lolo": [0, 0, 0], "mellow": [-5.0, -11.0, 0]},
   [F("lolo", "joy"), {"who": "lolo", "do": "hop", "at": "w1"}, {"who": "lolo", "do": "hop", "at": "w3"},
    Wk("mellow", [-3.0, -8.0], 0)],
   [sh("lolo", "medium", az=15)], [PUD(0, 0)], sfx=[["hit_soft_light", "w1+0.3", 0.5], ["hit_soft_light", "w3+0.3", 0.5]]),
 # 7 Moko sees the swings (swing set at the frame edge behind him)
 B(7, {"moko": [0, 0, 0]},
   [{"who": "moko", "do": "hop", "at": 0}, {"who": "moko", "do": "look", "turn": 25, "at": "w1"}, F("moko", "joy", "w2")],
   [sh("moko", "medium", az=-15)], [SWING(-7.0, -8.0, 20)]),
 # 8 "Just one swing!" Moko sits on the swing
 B(8, {"moko": [-2.2, 1.4, 0]},
   [{"who": "moko", "do": "sit", "on": "swing1", "at": 0}, F("moko", "joy", "w1")],
   # the swing set's check box is solid (10 x 4 x 7) but the real frame is open: frame the seat spot
   [sh({"x": -1.2, "y": 0.3}, 0.8, az=15)], [SWING(0, 0)]),
 # 9 Nubi sees the sandbox
 B(9, {"nubi": [0, 0, 0]},
   [{"who": "nubi", "do": "hop", "at": 0}, {"who": "nubi", "do": "look", "turn": 25, "nod": 15, "at": "w1"},
    F("nubi", "joy", "w2")],
   [sh("nubi", "close", az=-20)], [SAND(-4.0, -6.5)]),
 # 10 "Just one jump!" Nubi jumps in the sandbox (Mellow walks by far behind)
 B(10, {"nubi": [0, 0, 0], "mellow": [-8.0, -12.0, 0]},
   [F("nubi", "joy"), {"who": "nubi", "do": "jump", "at": "w2-0.1"}, Wk("mellow", [-5.0, -9.0], 0)],
   [sh("nubi", "medium", az=15)], [SAND(0, 0)]),
 # 11 Mellow keeps going
 B(11, {"mellow": [0, 0, 0]},
   [F("mellow", "happy"), Wk("mellow", [0, 2.4], "w1"), Wk("mellow", [0, 5.0], "w3")],
   [sh("mellow", "medium", az=-35, follow=True), sh("mellow", "medium", az=50, at="w3", follow=True)],
   sfx=[STEP("w3"), STEP("w4"), STEP("w5")]),
 # 12 He walks right past all three friends (they play on a diagonal behind him)
 B(12, {"lolo": [-2.4, -6.0, 0], "moko": [-4.0, -9.6, 0], "nubi": [-5.6, -13.2, 0], "mellow": [1.0, -5.0, 0]},
   [Wk("mellow", [1.0, 1.0], 0), F("mellow", "happy"), {"who": "lolo", "do": "hop", "at": 0.2},
    {"who": "moko", "do": "hop", "at": 0.6}, {"who": "nubi", "do": "jump", "at": 0.9}, F("lolo", "joy"), F("moko", "joy"),
    F("nubi", "joy")],
   [sh(["mellow", "lolo"], "medium", az=10, pose_at=0.4), sh("mellow", "medium", az=-20, at="w4", follow=True)], [PUD(-2.4, -6.0)]),
 # 13 Mellow at the finish line first: walks up to the ribbon, turns, arms up
 B(13, {"mellow": [-3.6, -5.0, -56]},
   [Wk("mellow", [0.8, -1.8], 0), {"who": "mellow", "do": "turn", "yaw": 180, "at": "w3-0.1"},
    {"who": "mellow", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w6"}],
   [sh("mellow", "medium", az=-100, follow=True), sh("mellow", "close", az=195, at="w4+0.15")],
   [RIB(0, 0)], sfx=[["sparkle", "w6", 0.6]]),
 # 14 friends gasp
 B(14, {"nubi": [1.2, 1.5, 0], "moko": [-1.2, -1.5, 5], "lolo": [-3.6, -4.5, 10]},
   [{"who": "nubi", "do": "shock", "at": "w2"}, {"who": "moko", "do": "shock", "at": "w2+0.1"},
    {"who": "lolo", "do": "shock", "at": "w2+0.2"}, F("nubi", "shock", "w2"), F("moko", "shock", "w2"), F("lolo", "shock", "w2")],
   [sh(["nubi", "moko", "lolo"], "medium", "chest", az=0)]),
 # 15 Mellow stops at the ribbon and waits (faces the friends; ribbon behind him)
 B(15, {"mellow": [0.8, -1.8, 180]},
   [F("mellow", "happy"), {"who": "mellow", "do": "look", "turn": 25, "at": "w3"},
    {"who": "mellow", "do": "look", "turn": -25, "at": "w6"}],
   [sh("mellow", "medium", az=170)], [RIB(0, 0)]),
 # 16 "Come on, friends, let's finish together!"
 B(16, {"mellow": [0.8, -1.8, 180]},
   [{"who": "mellow", "do": "wave", "at": 0.05, "face": "joy"}, {"who": "mellow", "do": "wave", "side": "l", "at": "w3"}],
   [sh("mellow", "medium", az=200)], [RIB(0, 0)]),
 # 17 Moko, Lolo and Nubi run to Mellow
 B(17, {"nubi": [2.6, -2.0, 0], "moko": [0.0, -5.6, 0], "lolo": [-2.6, -9.2, 0]},
   [R("nubi", [2.6, 26], 0), R("moko", [0.0, 22.4], 0), R("lolo", [-2.6, 18.8], 0),
    F("nubi", "joy"), F("moko", "joy"), F("lolo", "joy")],
   [sh(["nubi", "moko", "lolo"], "medium", "chest", az=10, follow=True)]),
 # 18 One, two, three: all four hop over the low kids ribbon together (front: tape below the faces, then landed)
 B(18, {"mellow": [-4.5, -1.4, 0], "nubi": [-1.5, -5.0, 0], "moko": [1.5, -1.4, 0], "lolo": [4.5, -5.0, 0]},
   [F("mellow", "joy"), F("nubi", "joy"), F("moko", "joy"), F("lolo", "joy")] +
   [{"who": w, "do": "jump", "dy": dy, "at": "w5-0.1"} for w, dy in (("mellow", 6.0), ("nubi", 6.0), ("moko", 6.0), ("lolo", 6.0))],
   [sh(ALL, "medium", "chest", az=0), sh(["mellow", "nubi"], "medium", az=0, at="w6+0.1", pose_at="w7")],
   [RIB(0, 0, scale=1.4)], sfx=[["sparkle", "w5+0.3", 0.7], ["whoosh", "w5", 0.5]]),
 # 19 everyone cheers and hugs Mellow
 B(19, {"mellow": [1.0, 1.6, 0], "nubi": [-1.0, 0.6, 0], "moko": [-2.6, -3.0, 0], "lolo": [-5.0, -6.6, 0]},
   [F("mellow", "joy"), {"who": "nubi", "do": "hug", "to": "mellow", "at": "w3"},
    {"who": "moko", "do": "jump", "at": "w1"}, {"who": "lolo", "do": "jump", "at": "w1+0.15"},
    F("moko", "joy"), F("lolo", "joy"), F("nubi", "joy")],
   [sh(ALL, "medium", az=15), sh(["mellow", "nubi"], "medium", az=15, at="w3-0.2", pose_at="w4")]),
 # 20 warm ending: all four past the finish ribbon, hopping
 B(20, {"nubi": [2.1, 1.8, -5], "moko": [0.3, -1.4, 0], "mellow": [-1.5, -4.6, 5], "lolo": [-3.9, -7.8, 10]},
   [{"who": "moko", "do": "hop", "at": "w1"}, {"who": "lolo", "do": "hop", "at": "w2"}, {"who": "nubi", "do": "hop", "at": "w3"},
    {"who": "mellow", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w4"},
    F("moko", "joy"), F("lolo", "joy"), F("mellow", "happy"), F("nubi", "joy")],
   [sh(ALL, "medium", "chest", az=15), sh("mellow", "close", az=30, at="w4")],
   [RIB(-0.5, -13.0, scale=1.4)]),
]
assert len(beats) == len(L) == 21
plan = {"cast": {k: k for k in ALL}, "beats": beats}
json.dump(plan, open('bounce/clips/mellow_race/plan.json', 'w'), indent=1)
print(len(beats))
