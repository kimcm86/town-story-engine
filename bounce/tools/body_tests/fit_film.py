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
xm, y = b19["place"]["mellow"][0], b19["place"]["mellow"][1]
D = {w: round(G.cheek_half(w) + G.cheek_half("mellow") + G.HUG_GAP - 0.1, 2) for w in ("moko", "lolo")}
xk, xl = round(xm - D["moko"], 2), round(xm + D["lolo"], 2)
import joints  # noqa: E402
def hw(w):
    lo, hi = joints.avatar_data(w)["boxes"]["Head"]
    return (hi[0] - lo[0]) / 2
ROW = {"mellow": xm}
ROW["nubi"] = round(xm - max(2.9, hw("nubi") + hw("mellow")), 2)
ROW["moko"] = round(ROW["nubi"] - max(2.9, hw("moko") + hw("nubi")), 2)
ROW["lolo"] = round(xm + max(2.9, 0.85 * (hw("lolo") + hw("mellow"))), 2)
b17 = plan["beats"][17]
for d in b17["do"]:
    if d["do"] == "run" and d["who"] in ROW:
        d["to"][0] = ROW[d["who"]]
for bb in (b18, b19):
    for w in ROW:
        bb["place"][w][0] = ROW[w]
for d in b18["do"]:
    if d["do"] == "pose" and isinstance(d["pose"], dict) and "arms.raise" in d["pose"]:
        d["pose"]["arms.raise"] = [30, 30]
print("row at the ribbon:", ROW)
BACK = 2.6                                     # nubi gets ready this far behind mellow (moves/carry.py hop)
HUG = ("jump", "walk", "run", "turn", "climb", "pose", "side_hug", "piggyback")
def keep(d, who=("moko", "lolo", "nubi", "mellow")):
    return not (d["who"] in who and d["do"] in HUG)
do = [d for d in b19["do"] if keep(d)]
do += [
    {"who": "nubi", "do": "run", "to": [round(xm - 1.6, 2), round(y - 1.9, 2)], "at": 0.0, "speed": 6.0},
    {"who": "nubi", "do": "turn", "yaw": 0, "at": 0.8},
    {"who": "moko", "do": "jump", "at": 0.12, "dx": round(xk - b19["place"]["moko"][0], 2), "dy": 0.0, "height": 1.0},
    {"who": "lolo", "do": "walk", "to": [xl, y], "at": 0.1, "speed": 3.4},
    {"who": "mellow", "do": "pose", "pose": {"arms.raise": [24, 24]}, "at": 0.02},
    {"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.95, "hold": False},
    {"who": "moko", "do": "side_hug", "to": "mellow", "at": "w2+0.00"},
    {"who": "lolo", "do": "side_hug", "to": "mellow", "at": "w2+0.06"},
    {"who": "mellow", "do": "side_hug", "to": "moko", "arms": "near", "at": "w2+0.10"},
    {"who": "mellow", "do": "side_hug", "to": "lolo", "arms": "near", "at": "w2+0.14"},
]
b19["do"] = do
b20["place"].update({"moko": [xk, y, 0], "lolo": [xl, y, 0], "nubi": [xm, y - BACK, 0], "mellow": [xm, y, 0]})
do = [d for d in b20["do"] if keep(d, ("moko", "lolo", "nubi")) and not (d["who"] == "mellow" and d["do"] == "pose" and d["pose"] == "neutral")
      and not (d["who"] == "mellow" and d["do"] in ("side_hug", "piggyback"))]
do += [
    {"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.0, "on": True, "hold": False},
    {"who": "moko", "do": "side_hug", "to": "mellow", "at": 0.0, "on": True},
    {"who": "lolo", "do": "side_hug", "to": "mellow", "at": 0.0, "on": True},
    {"who": "mellow", "do": "side_hug", "to": "moko", "arms": "near", "at": 0.0, "on": True},
    {"who": "mellow", "do": "side_hug", "to": "lolo", "arms": "near", "at": 0.0, "on": True},
    {"who": "mellow", "do": "pose", "pose": {"head.tilt": 0, "head.nod": 0}, "at": 1.0},
]
b20["do"] = do
cx = round((ROW["moko"] + ROW["lolo"]) / 2, 2)
SHOTS = {"S01": {"size": 0.34, "to_size": 0.36, "side": -0.3, "az": -38},
         "S05": {"size": 0.13, "face_y": 0.35},
         "S14": {"size": 0.42, "to_size": 0.5},
         "S23": {"on": {"x": cx, "y": 60.5}, "size": 0.21},
         "S24": {"on": {"x": cx, "y": 65.2}, "size": 0.225},
         "S25": {"side": 0.0, "size": 0.21, "to_size": 0.3},
         "S26": {"side": 0.03}}
for bb in plan["beats"]:
    for sh in bb["shots"]:
        if sh.get("name") in SHOTS and not sh.get("cont"):
            sh.update(SHOTS[sh["name"]])
            for k in [k for k, v in sh.items() if v is None]:
                del sh[k]
plan["arm_table"] = True    # nubi too (shared frame): a raised hand went under the hanging ear at 99-104 deg
plan["skirt_legs"] = 0.3      # nobody in a skirt sits in this film: the hem follows the thighs 0.3 (built: 0.95, which
                              # splits the front hem into a step at every stride of a run)
for bb in plan["beats"]:
    for d in bb["do"]:
        if d.get("face") == "proud":
            d["face"] = "happy"
        if d.get("then") == "proud":
            d["then"] = "happy"
json.dump(plan, open(fn, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("hug: mellow x %.2f, moko %.2f (%.2f away), lolo %.2f (%.2f away), nubi hops on from %.1f behind" % (xm, xk, D["moko"], xl, D["lolo"], BACK))
