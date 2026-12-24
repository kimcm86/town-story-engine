"""fit_film.py <repo>: write the places of "Step, Step, Mellow!" (bounce/clips/mellow_race2/plan.json) that depend on
the friends' body numbers. Run it again (with KIDS_AVATARS set, if the models are not installed) whenever a model
of the film changes, above all mellow's: nothing here is typed in by hand.
  all beats    the resting face "proud" (half-shut lids: sleepy) becomes "happy" (open eyes, closed smile).
  shots        SHOTS below: framing refitted to the new sizes (the wider row, mellow's short legs, tall tali).
  beats 17-19  the row at the ribbon: neighbours stand half a head box + half a head box apart (lolo's gills may
               reach 15 % into that), never closer than the old 2.9, so heads and ears do not cross in the jump;
               the landing arms open 30 deg (55 put mellow's hand in nubi's face).
  beats 19-20  the group hug: moko and lolo stand cheek to cheek beside mellow (gesture.hug_distance - 0.1), each
               with a side hug, mellow with one arm round each ("arms": "near"), nubi on mellow's back (piggyback
               with free carrier arms) instead of standing on air behind him."""
import json, os, sys
REPO = sys.argv[1]
B = os.path.join(REPO, "bounce")
sys.path[:0] = [os.path.join(B, p) for p in ("core", "moves", "tools")]
import gesture as G  # noqa: E402
fn = os.path.join(B, "clips", "mellow_race2", "plan.json")
plan = json.load(open(fn, encoding="utf8"))
b18, b19, b20 = plan["beats"][18], plan["beats"][19], plan["beats"][20]
b17 = plan["beats"][17]
JUMP = 3.8                                     # S24: everyone jumps this far across the ribbon (y 64)
Y0 = b17["place"]["mellow"][1]                 # mellow waits here (beat 16-17); the front of the zigzag row
DEEP = 1.1                                     # nubi and lolo stand this far behind moko and mellow
xm, y = b19["place"]["mellow"][0], round(Y0 + JUMP, 2)
D = {w: round(G.cheek_half(w) + G.cheek_half("mellow") + G.HUG_GAP - 0.1, 2) for w in ("moko", "lolo")}
CLOSER = 0.3      # moko's arm is short: turned to mellow he stands this much closer, so the far hand lies on mellow
xk, xl = round(xm - D["moko"] + CLOSER, 2), round(xm + D["lolo"], 2)
import joints  # noqa: E402
def hw(w):
    lo, hi = joints.avatar_data(w)["boxes"]["Head"]
    return (hi[0] - lo[0]) / 2
# the row at the ribbon is a zigzag (2026-12-23): a straight row of four is 12.4 studs wide with ears and gills
# and fills a fifth of a phone frame; neighbours' hands met in the jump. Now moko and mellow stand in front, nubi
# and lolo DEEP behind: ears and gills go behind the neighbour's head, the faces stay free, hands cannot meet.
BACKROW = ("nubi", "lolo")
ROW = {"mellow": xm}
ROW["nubi"] = round(xm - max(2.5, 0.9 * (hw("nubi") + hw("mellow"))), 2)
ROW["moko"] = round(ROW["nubi"] - max(2.5, 0.9 * (hw("moko") + hw("nubi"))), 2)
ROW["lolo"] = round(xm + max(2.5, 0.75 * (hw("lolo") + hw("mellow"))), 2)
RY = {w: round(Y0 - (DEEP if w in BACKROW else 0.0), 2) for w in ROW}
for d in b17["do"]:
    if d["do"] == "run" and d["who"] in ROW:
        d["to"] = [ROW[d["who"]], RY[d["who"]]]
for w in ROW:
    b18["place"][w][:2] = [ROW[w], RY[w]]
    b19["place"][w][:2] = [ROW[w], round(RY[w] + JUMP, 2)]
import math  # noqa: E402
import anim  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pts  # noqa: E402
pts.setup(REPO)
def reach(w, deg):                             # body middle to the outside of the hand with the arm `deg` out
    p = {k: 0.0 for k in ("torso.pitch torso.roll torso.twist head.nod head.tilt head.turn larm.swing larm.raise "
                          "larm.twist rarm.swing rarm.raise rarm.twist lleg.swing lleg.raise lleg.twist rleg.swing "
                          "rleg.raise rleg.twist").split()}
    p["larm.raise"] = p["rarm.raise"] = deg
    bk = dict(actors={w: w}, frames=[dict(actors={w: dict(loc=[0, 0, 0], yaw=0.0, joints=anim.joint_eulers(p))})])
    P = pts.points(bk, w, 0)
    return max(abs(P["handL"][0]), abs(P["handR"][0])) + anim.body_nums(w)["hand_r"]
ORDER = sorted(ROW, key=lambda w: ROW[w])
OUT = {w: 22.0 for w in ORDER}                 # the arms open this far in the jump and the landing of S24 ...
for p, q in zip(ORDER, ORDER[1:]):             # ... less for two neighbours in the same row whose hands would meet
    o = 22.0
    while o > 0 and reach(p, o + 8) + reach(q, o + 8) > ROW[q] - ROW[p] - 0.12 + 0.5 * abs(RY[p] - RY[q]):
        o -= 1.0
    OUT[p], OUT[q] = min(OUT[p], o), min(OUT[q], o)
for d in b18["do"]:
    if d["do"] == "pose" and isinstance(d["pose"], dict) and "arms.raise" in d["pose"]:
        d["pose"]["arms.raise"] = [10, 10] if OUT[d["who"]] >= 20 else [0, 0]   # (adds to the jump's own landing arms)
    if d["do"] == "jump":
        d["open"] = min(14.0, OUT[d["who"]])
        d["fwd"] = round(36.0 * (1.0 - OUT[d["who"]] / 22.0), 1)   # what cannot open to the side goes forward
        d["spread"] = round(max(0.0, min(0.45, (OUT[d["who"]] - 14.0) / 62.0)), 2)
print("S24 arms open (deg):", OUT)
print("row at the ribbon:", ROW)
BACK = 2.6                                     # nubi gets ready this far behind mellow (moves/carry.py hop)
HUG = ("jump", "walk", "run", "turn", "climb", "pose", "side_hug", "piggyback")
def keep(d, who=("moko", "lolo", "nubi", "mellow")):
    return not (d["who"] in who and d["do"] in HUG)
# VP 2026-12-23: half a second of cheering to the front with raised arms (each friend's arm limit clamps it), then the
# hug: moko runs in and turns 40 deg to mellow with the far hand on mellow's belly side, nubi rides HIGH (chin over
# mellow's head, both hands on top of it).
TURN = 60
CHEER = {"moko": 80, "lolo": 125, "nubi": 125, "mellow": 108}     # arms up in a V; moko's straps and mellow's sleeves set theirs
do = [d for d in b19["do"] if keep(d)]
do += [{"who": w, "do": "pose", "pose": {"arms.swing": [0, 0], "arms.raise": [CHEER[w], CHEER[w]], "arms.elbow": [10, 10]}, "at": 0.02} for w in ("moko", "lolo", "nubi", "mellow")]
do += [{"who": w, "do": "pose", "pose": {"arms.raise": [0, 0]}, "at": 0.42} for w in ("moko", "lolo", "nubi")]
do += [
    {"who": "mellow", "do": "pose", "pose": {"arms.raise": [24, 24]}, "at": 0.5},
    {"who": "nubi", "do": "run", "to": [round(xm - 1.0, 2), round(y - 1.9, 2)], "at": 0.5, "speed": 6.0},
    {"who": "nubi", "do": "turn", "yaw": 0, "at": 0.85},
    {"who": "moko", "do": "jump", "at": 0.45, "dx": round(xk - b19["place"]["moko"][0], 2), "dy": 0.0, "height": 1.0},
    {"who": "lolo", "do": "walk", "to": [xl, y], "at": 0.45, "speed": 3.4},
    {"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.9, "hold": False, "high": True},
    {"who": "moko", "do": "side_hug", "to": "mellow", "at": 1.2, "turn": TURN},
    {"who": "lolo", "do": "side_hug", "to": "mellow", "at": 1.05},
    {"who": "mellow", "do": "side_hug", "to": "moko", "arms": "near", "at": 1.2},
    {"who": "mellow", "do": "side_hug", "to": "lolo", "arms": "near", "at": 1.1},
]
b19["do"] = do
b20["place"].update({"moko": [xk, y, -TURN], "lolo": [xl, y, 0], "nubi": [xm, y - BACK, 0], "mellow": [xm, y, 0]})
# "keep": without it plan_story relaxes a pose to NEUTRAL (whole body) 1.6 s later: mellow dropped both hug arms at 45.3 s
RESET = {"who": "mellow", "do": "pose", "pose": {"head.tilt": 0, "head.nod": 0}, "at": 1.0, "keep": True}
do = [d for d in b20["do"] if {k: v for k, v in d.items() if k != "keep"} != {k: v for k, v in RESET.items() if k != "keep"} and keep(d, ("moko", "lolo", "nubi")) and not (d["who"] == "mellow" and d["do"] == "pose" and d["pose"] == "neutral")
      and not (d["who"] == "mellow" and d["do"] in ("side_hug", "piggyback"))]
do += [
    {"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.0, "on": True, "hold": False, "high": True},
    {"who": "moko", "do": "side_hug", "to": "mellow", "at": 0.0, "on": True, "turn": TURN},
    {"who": "lolo", "do": "side_hug", "to": "mellow", "at": 0.0, "on": True},
    {"who": "mellow", "do": "side_hug", "to": "moko", "arms": "near", "at": 0.0, "on": True},
    {"who": "mellow", "do": "side_hug", "to": "lolo", "arms": "near", "at": 0.0, "on": True},
    dict(RESET),
]
b20["do"] = do
cx = round((ROW["moko"] + ROW["lolo"]) / 2, 2)
# tali (VP 2026-12-23): no jump. She walks up in S25 / the start of S26 and stands behind the ribbon, all outside
# the S26 frame (close on mellow), whole body in S27 from its first picture, and waves. Tried and dropped: behind
# lolo (gills cover her face), walking through the ribbon, hopping over it (cut by S26, legs vanish in the landing).
RIBBON = 64.0
S26 = 0.38
half26 = 1.18 * anim.body_nums("mellow")["height"] / S26 * 0.5625 / 2     # half the S26 frame at tali's depth
xt, yt = round(xm + half26 + hw("tali") + 2.0, 2), round(RIBBON - 0.7, 2)
gx = round((xk - hw("moko") + xt + hw("tali")) / 2, 2)          # middle of the five
gw = xt + hw("tali") - xk + hw("moko")                          # and their width
b20["do"] = [d for d in b20["do"] if d["who"] != "tali" or d["do"] not in ("walk", "turn", "wave", "jump")]
b20["do"] += [{"who": "tali", "do": "walk", "to": [xt, yt], "at": 0.0, "speed": 4.2, "from": "moving"},
              {"who": "tali", "do": "turn", "yaw": 12, "at": 0.92},
              {"who": "tali", "do": "wave", "at": 1.15, "face": "happy"},
              {"who": "tali", "do": "wave", "at": 2.1, "face": "happy"}]
# S20 (VP): mellow looks round to nubi once, slowly: eyes and head first, the body over 0.45 s; no second turn.
b15 = plan["beats"][15]
b15["do"] = [d for d in b15["do"] if not (d["who"] == "mellow" and d["do"] == "turn")]
for d in b15["do"]:
    if d["who"] == "mellow" and d["do"] == "look_at":
        if d.get("until"):
            d["until"] = "w7+0.3"
        elif isinstance(d.get("target"), list):    # toward nubi, but only as far as the face still shows (nubi is
            d["at"], d["target"] = "w7+0.35", [9.1, 68.7, 3.0]     # behind him: the real line shows the back of the head)
b15["do"].append({"who": "mellow", "do": "turn", "yaw": -30, "at": "w7+0.55", "dur": 0.45})
for d in plan["beats"][14]["do"]:              # S17, S18 (VP): no narrowed eyes before the gasp
    if d.get("face") == "determined":
        d["face"] = "happy"
    if d["do"] == "surprise":                  # ... and no lid dip in the gasp's ready phase (it was the glare)
        d["dip"] = 0
plan["beats"][0]["place"]["tali"][2] = plan["beats"][1]["place"]["tali"][2] = 0
for d in plan["beats"][0]["do"]:               # her second look went to lolo: the talking mouth crossed the profile
    if d["who"] == "tali" and d["do"] == "look_at" and d.get("at") == "w2+0.1":      # (84-86 deg) and ended at
        d["target"] = [11.0, 12.0, 4.0]          # 105 (face turned away). Now down the track ahead of the runners.
SHOTS = {"S01": {"on": {"x": 9, "y": -2.4}, "az": -66, "size": 0.27, "to_size": 0.29, "side": 0.0, "el": 8},
         "S02": {"on": {"x": -2.75, "y": 1.0}, "size": 0.23, "az": -32, "side": 0.05},
         "S03": {"size": 0.24, "to_size": 0.24, "az": -64, "to_az": None, "height": "high", "el": 9},   # above the 2.6 marker flag: it passes under the faces
         "S10": {"az": -60},
         "S12": {"az": -40},
         "S05": {"size": 0.18, "face_y": 0.5, "az": -42, "el": 2},
         "S14": {"size": 0.42, "to_size": 0.5},
         "S23": {"on": {"x": cx, "y": round(Y0 - 1.8, 2)}, "size": 0.26, "face_y": 0.38},
         "S24": {"on": {"x": cx, "y": round(Y0 + 2.9, 2)}, "size": 0.27, "face_y": 0.46, "el": 5},
         "S25": {"side": -0.1, "size": 0.25, "to_size": 0.35, "face_y": 0.46},
         "S26": {"side": 0.03, "size": S26},
         "S27": {"on": {"x": gx, "y": y}, "size": 0.25, "to_size": round(5.65 * 0.5625 / (gw + 0.3), 3), "az": -4, "el": 8,
                 "face_y": 0.52}}
for bb in plan["beats"]:
    for sh in bb["shots"]:
        if sh.get("name") in SHOTS:
            sh.update(SHOTS[sh["name"]])
            for k in [k for k, v in sh.items() if v is None]:
                del sh[k]
plan["arm_table"] = True    # nubi too (shared frame): a raised hand went under the hanging ear at 99-104 deg
plan.pop("skirt_legs", None)  # the repaired dresses (body/f6) carry their own hem: 0.3 would weaken it. (The old dress needed
                              # 0.3: at the built 0.95 the front hem split into a step at every stride of a run.)
for bb in plan["beats"]:
    for d in bb["do"]:
        if d.get("face") == "proud":
            d["face"] = "happy"
        if d.get("then") == "proud":
            d["then"] = "happy"
json.dump(plan, open(fn, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("hug: mellow x %.2f, moko %.2f (%.2f away), lolo %.2f (%.2f away), nubi hops on from %.1f behind" % (xm, xk, D["moko"], xl, D["lolo"], BACK))
