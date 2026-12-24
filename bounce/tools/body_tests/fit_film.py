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
def hugd(p, q):                                # cheek to cheek, as the side hug wants it
    return round(G.cheek_half(p) + G.cheek_half(q) + G.HUG_GAP - 0.1, 2)
# the standing group hug (VP colour review 2026-12-24): lolo | mellow | nubi | moko side by side in one row; nubi and
# lolo hug mellow, moko hugs nubi. No piggyback (in colour it read as stacked heads), no run round the back.
xn, xl = round(xm - hugd("nubi", "mellow"), 2), round(xm + hugd("lolo", "mellow"), 2)
xk = round(xn - hugd("moko", "nubi"), 2)
import joints  # noqa: E402
def hw(w):
    lo, hi = joints.avatar_data(w)["boxes"]["Head"]
    return (hi[0] - lo[0]) / 2
# the row at the ribbon is a zigzag (2026-12-23): a straight row of four is 12.4 studs wide with ears and gills
# and fills a fifth of a phone frame; neighbours' hands met in the jump. Now moko and mellow stand in front, nubi
# and lolo DEEP behind: ears and gills go behind the neighbour's head, the faces stay free, hands cannot meet.
BACKROW = ("nubi", "lolo")
ROW = {"mellow": xm}
WIDE = 0.55                                    # nubi and moko this much further out: mellow's head hid nubi's face in
ROW["nubi"] = round(xm - max(2.5, 0.9 * (hw("nubi") + hw("mellow"))) - WIDE, 2)   # the jump (they step in to hug)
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
HUG = ("jump", "walk", "run", "turn", "climb", "pose", "side_hug", "piggyback")
def keep(d, who=("moko", "lolo", "nubi", "mellow")):
    return not (d["who"] in who and d["do"] in HUG)
CHEER = {"moko": 80, "lolo": 125, "nubi": 125, "mellow": 108}     # arms up in a V; moko's straps and mellow's sleeves set theirs
STEP = 1.3
yh = round(y + STEP, 2)
# (who, to, arms, least head tilt): heads tilt 10 deg to the friend so the cheeks nearly touch; lolo's outer hand
# comes across to mellow's belly side ("both"), the short-armed ones keep the far arm down ("lean")
HUGS = [("nubi", "mellow", "lean", 10), ("lolo", "mellow", "both", 10), ("moko", "nubi", "lean", 10),
        ("mellow", "nubi", "near", None), ("mellow", "lolo", "near", None), ("nubi", "moko", "near", None)]
def hug_do(at_, on=False):
    out = []
    for k, (p, q, m, tl) in enumerate(HUGS):
        d = {"who": p, "do": "side_hug", "to": q, "arms": m, "at": 0.0 if on else round(at_ + 0.01 * k, 2)}
        if tl:
            d["tilt"] = tl
        if on:
            d["on"] = True
        out.append(d)
    return out
SHUT = "blushing"                              # the closed-eye smile (soft brows): about 1 s across the cut 19 -> 20
do = [d for d in b19["do"] if keep(d)]
do += [{"who": w, "do": "pose", "pose": {"arms.swing": [0, 0], "arms.raise": [CHEER[w], CHEER[w]], "arms.elbow": [10, 10]}, "at": 0.02, "keep": True} for w in CHEER]
do += [{"who": w, "do": "pose", "pose": {"arms.raise": [0, 0], "arms.elbow": [0, 0]}, "at": 0.38, "keep": True} for w in CHEER]
# all four step forward into the hug (a pure side step would need a turn to the side and back; a slow turn on the spot
# slides the planted feet): mellow STEP, the others to their places beside him
do += [{"who": w, "do": "walk", "to": [x_, yh], "at": 0.36, "speed": 2.6 if w == "lolo" else 3.4} for w, x_ in   # (lolo at 3.4: a planted foot slid 4.5 %)
       (("nubi", xn), ("lolo", xl), ("moko", xk), ("mellow", xm))]
# no turn back to the front: they arrive turned 8-35 deg toward the middle, which suits a hug (a turn slid the feet)
do += hug_do(1.33)
do = [d for d in do if not d.get("hug_face")]
do += [{"who": w, "do": "face", "face": SHUT, "at": 1.42, "hug_face": True} for w in CHEER]
b19["do"] = do
def head_(w, x_):                              # the yaw they arrive with (beat 20 starts as beat 19 ends)
    x0_, y0_ = b19["place"][w][:2]
    return round(-math.degrees(math.atan2(x_ - x0_, yh - y0_)), 1)
b20["place"].update({"moko": [xk, yh, head_("moko", xk)], "lolo": [xl, yh, head_("lolo", xl)], "nubi": [xn, yh, head_("nubi", xn)], "mellow": [xm, yh, 0]})
# "keep": without it plan_story relaxes a pose to NEUTRAL (whole body) 1.6 s later: mellow dropped both hug arms at 45.3 s
RESET = {"who": "mellow", "do": "pose", "pose": {"head.tilt": 0, "head.nod": 0}, "at": 1.0, "keep": True}
do = [d for d in b20["do"] if {k: v for k, v in d.items() if k != "keep"} != {k: v for k, v in RESET.items() if k != "keep"} and keep(d, ("moko", "lolo", "nubi")) and not (d["who"] == "mellow" and d["do"] == "pose" and d["pose"] == "neutral")
      and not (d["who"] == "mellow" and d["do"] in ("side_hug", "piggyback"))]
do += hug_do(0.0, on=True)
do += [dict(RESET)]
do = [d for d in do if not d.get("hug_face") and not (d["do"] == "face" and d["who"] in CHEER and d.get("at") in (0, 0.0))]
do += [{"who": w, "do": "face", "face": SHUT, "at": 0.0, "hug_face": True} for w in CHEER]
do += [{"who": w, "do": "face", "face": "happy", "at": 0.3 if w == "mellow" else 0.75, "hug_face": True} for w in CHEER]   # (mellow winks at 0.45)
b20["do"] = do
for bb in (b19, b20):
    bb.pop("contacts", None)
    bb["contacts"] = [[p, q, -1.0, "end"] for p, q in (("nubi", "mellow"), ("lolo", "mellow"), ("moko", "nubi"))]
cx = round((ROW["moko"] + ROW["lolo"]) / 2, 2)
# tali (VP 2026-12-23): no jump. She walks up in S25 / the start of S26 and stands behind the ribbon, all outside
# the S26 frame (close on mellow), whole body in S27 from its first picture, and waves. Tried and dropped: behind
# lolo (gills cover her face), walking through the ribbon, hopping over it (cut by S26, legs vanish in the landing).
RIBBON = 64.0
TALI_OUT = 2.2                                 # tali stands this far outside the S26 frame edge
cx4 = round((xk - hw("moko") + xl + hw("lolo")) / 2, 2)        # middle of the four in the hug
w4 = xl + hw("lolo") - xk + hw("moko")                         # and their width
S26 = round(5.65 * 0.5625 / (w4 + 1.1), 3)                     # S26: the four, a little room for lolo's gills
# VP 2026-12-24 (2): tali stands just behind lolo's outer side, so the last picture is close. She is HIDDEN during S26
# ("show" at the S27 cut) and waits far outside in beat 19: no bit of her at a frame edge.
xt, yt = round(xl + 0.9 * hw("lolo") + 0.5 * hw("tali") + 0.3, 2), round(RIBBON - 0.7, 2)
x_out = round(cx4 + (w4 + 0.6) / 2 + hw("tali") + 4.0, 2)
gx = round((xk - hw("moko") + xt + hw("tali")) / 2, 2)          # middle of the five
gw = xt + hw("tali") - xk + hw("moko")                          # and their width
for d in b19["do"]:
    if d["who"] == "tali" and d["do"] == "walk":
        d["to"] = [x_out, 61.2]
b20["place"]["tali"] = [xt, yt, 12]
b20["do"] = [d for d in b20["do"] if d["who"] != "tali" or d["do"] not in ("walk", "turn", "wave", "jump", "show")]
b20["do"] += [{"who": "tali", "do": "show", "at": "w3-0.1"},
              {"who": "tali", "do": "wave", "at": 1.25, "face": "happy"},
              {"who": "tali", "do": "wave", "at": 2.15, "face": "happy"}]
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
         "S02": {"on": {"x": -2.75, "y": 1.0}, "size": 0.168, "az": -32, "side": -0.04},
         "S03": {"size": 0.205, "to_size": 0.205, "az": -64, "to_az": None, "height": "high", "el": 9},   # above the 2.6 marker flag: it passes under the faces
         "S10": {"az": -60},
         "S12": {"az": -40},
         "S05": {"size": 0.26, "face_y": 0.42, "az": -42, "el": 2},
         "S14": {"size": 0.42, "to_size": 0.5},
         "S23": {"on": {"x": cx, "y": round(Y0 - 1.8, 2)}, "size": 0.21, "face_y": 0.38},
         "S18": {"on": {"x": 16.6, "y": 31.2}, "size": 0.34},
         "S24": {"on": {"x": cx, "y": round(Y0 + 2.9, 2)}, "size": 0.212, "face_y": 0.46, "el": 5, "az": 0},
         "S25": {"on": {"x": cx4, "y": y}, "side": 0.0, "size": round(S26 - 0.022, 3), "to_size": round(S26 - 0.008, 3), "face_y": 0.46},
         "S26": {"on": {"x": cx4, "y": yh}, "side": 0.0, "size": S26, "face_y": 0.46},
         "S27": {"on": {"x": gx, "y": yh}, "size": round(5.65 * 0.5625 / (gw + 0.9) - 0.008, 3), "to_size": round(5.65 * 0.5625 / (gw + 0.9), 3), "az": -4, "el": 8,
                 "face_y": 0.585}}
for bb in plan["beats"]:
    for sh in bb["shots"]:
        if sh.get("name") in SHOTS:
            sh.update(SHOTS[sh["name"]])
            for k in [k for k, v in sh.items() if v is None]:
                del sh[k]
# ---- VP colour review 2026-12-24 ----
B = plan["beats"]
for d in B[0]["do"]:                           # the new voice ends "set" at 0.85 s: tali's mouth stops at 0.9
    if d["who"] == "tali" and d["do"] == "face" and d["face"] == "happy" and d.get("at") in ("w3+0.3", 0.9):
        d["at"] = 0.9
for m_ in B[0].get("mouths", []):
    if m_[0] == "tali":
        m_[3] = 0.9
EARLY = 0.18                                   # S24: the new voice says "three" 0.27 s earlier: the jump follows
if not B[18].get("jump_early"):
    B[18]["jump_early"] = EARLY
    for d in B[18]["do"]:
        a_ = d.get("at")
        if isinstance(a_, str) and a_[:2] in ("w2", "w3"):
            d["at"] = "%s%+.2f" % (a_[:2], float(a_[2:] or 0) - EARLY)
B[18]["do"] = [d for d in B[18]["do"] if d["do"] != "eyes_open"]
B[18]["do"] += [{"who": w, "do": "eyes_open", "at": 0.85, "until": 2.1} for w in ("nubi", "moko", "lolo", "mellow")]   # 38.7-40.0 s: no half-shut blinks in the air
for _b in (14, 15):
  if B[_b]["place"]["lolo"][0] == 15.2:           # S18: lolo's wide gills lay over moko's head on screen: 0.6 apart
    B[_b]["place"]["lolo"][0] = 14.6
for d in B[12]["do"]:                          # lolo's splash far in the background, under "all three"
    if d["do"] == "splash":
        d["gain"] = 0.3
for d in B[18]["do"]:                          # S24: faces to the front in the jump (looking down at the ribbon showed
    if d["do"] == "look_at":                   # the tops of the heads: no necks)
        if d.get("then") == "prop:finish ribbon":
            d["then"] = "ahead"
        if d.get("target") == "prop:finish ribbon":
            d["target"] = "ahead"
B[17]["do"] = [d for d in B[17]["do"] if not (d["who"] == "mellow" and d["do"] == "turn")]   # S23: no snap turn; the cut to S24 covers it
for i_ in (9, 17):                             # no glare at the sandbox or on the way to mellow
    for d in B[i_]["do"]:
        if d.get("face") == "determined":
            d["face"] = "happy"
for d in B[10]["do"]:                          # S13: nubi sinks into the sand to the knees, never to the nose
    if d["do"] == "sink":
        d["to"] = round(0.9 * anim.body_nums("nubi")["knee_z"], 2)
B[5]["dof"] = -1                               # S08: the shot aims at the puddle, lolo far behind it was soft
for pr in B[6]["props"]:                       # S09: the "big puddle" of S08 looked small in the wide low shot
    if pr["prop"] == "puddle_kids":
        pr["scale"] = 1.8
for d in B[8]["do"]:                           # S11: legs straight at the camera read as two bare lumps on the overalls
    if d["do"] == "swing":
        d["legs"] = "low"
for d in B[15]["do"]:                          # S20: the head takes as long as the body
    if d["who"] == "mellow" and d["do"] == "look_at" and isinstance(d.get("target"), list):
        d["speed"] = 0.5
for d in B[4]["do"]:                           # S07: mellow says "Step, step, step" with a moving mouth
    if d["who"] == "mellow" and d["do"] == "face" and d.get("at") == "w2-0.08":
        d["face"] = "talk"
for d in B[14]["do"]:                          # S18: moko and lolo gasp with the word, not 0.25 s after it
    if d["who"] in ("moko", "lolo"):
        if d["do"] == "surprise":
            d["at"] = {"moko": 0.62, "lolo": 0.68}[d["who"]]
        if d["do"] == "look_at":
            d["at"] = 0.45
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
print("hug row: moko %.2f, nubi %.2f, mellow %.2f, lolo %.2f; tali %.2f; S26 size %.3f; five wide %.2f" % (xk, xn, xm, xl, xt, S26, gw))
