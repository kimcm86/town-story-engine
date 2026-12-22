"""Smooth-motion check for plans that opt in with "motion": "smooth" (plan or beat). Old plans are not checked.

    check(S, beat) -> [problem text]          (make_video.py check calls it)

What it reports, per story friend with a walk / run / leap verb in the beat (24 fps bake):
  STILL    the line says the friends run / walk (run, race, zoom, dash, hurry, walk, step ...) but the mover stands
           still for more than 0.25 s right after the cut (fix: "from": "moving"), right before the next cut (fix:
           "through": true), or in the middle of the beat between two moves (fix: one trip, no pause)
  JERK     the root speed changes by more than 10 studs/s from one frame to the next (an instant start or stop),
           the body height jumps more than 1.5 studs in a frame, or a joint turns more than 120 deg in a frame
A friend with a "ready" verb may wait at the start; a friend whose trip really ends (no "through") may stand at
the end when the line does not say running any more is the author's call: add "still_ok": true to the beat.
"""
import math
import re

MOVE_WORDS = re.compile(r"\b(run|runs|running|ran|race|races|racing|zoom|zooms|dash|dashes|hurry|hurries|rush|"
                        r"rushes|sprint|sprints|chase|chases|jog|jogs|walk|walks|walking|step|steps)\b", re.I)
STILL_V = 0.4       # studs/s: slower than this = standing
STILL_T = 0.25      # s
JERK_V = 10.0       # studs/s change per frame
JERK_Z = 1.5        # studs per frame
JERK_J = 120.0      # deg per frame


def opted_in(plan, beat):
    return beat.get("motion", plan.get("motion")) == "smooth"


def check(S, beat, fps=24):
    out = []
    data = S.bake(fps)
    fr = data["frames"]
    if len(fr) < 3:
        return out
    movers = {}
    for d in beat.get("do", []):
        if d.get("do") in ("walk", "run", "scurry", "leap") and "who" in d:
            movers.setdefault(d["who"], []).append(d)
    waits = {d["who"] for d in beat.get("do", []) if d.get("do") == "ready"}
    says = bool(MOVE_WORDS.search(beat.get("text", "")))
    n = len(fr)
    for who in movers:
        if who not in fr[0]["actors"]:
            continue
        st = [f["actors"][who] for f in fr]
        sp = [0.0] + [math.dist(st[k]["loc"][:2], st[k - 1]["loc"][:2]) * fps for k in range(1, n)]
        sp[0] = sp[1]
        still = [v < STILL_V for v in sp]
        if says and not beat.get("still_ok"):
            k = 0
            while k < n and still[k]:
                k += 1
            if k / fps > STILL_T and who not in waits and k < n:
                out.append("MOTION STILL: %s stands for %.2f s after the cut while the line says moving "
                           "(\"from\": \"moving\")" % (who, k / fps))
            e = n
            while e > 0 and still[e - 1]:
                e -= 1
            if (n - e) / fps > STILL_T and e > 0:
                out.append("MOTION STILL: %s stands for the last %.2f s before the cut while the line says moving "
                           "(\"through\": true)" % (who, (n - e) / fps))
            i = k
            while i < e:
                if still[i]:
                    j = i
                    while j < e and still[j]:
                        j += 1
                    if (j - i) / fps > STILL_T:
                        out.append("MOTION STILL: %s stops for %.2f s at %.2f s in the middle of the beat "
                                   "(make it one trip)" % (who, (j - i) / fps, i / fps))
                    i = j
                else:
                    i += 1
        worst = (0.0, 0)
        for k in range(2, n):
            if not (st[k].get("vis", True) and st[k - 1].get("vis", True)):
                continue
            dv = abs(sp[k] - sp[k - 1])
            if dv > worst[0]:
                worst = (dv, k)
        if worst[0] > JERK_V:
            out.append("MOTION JERK: %s changes speed by %.0f studs/s in one frame at %.2f s (instant start or stop)"
                       % (who, worst[0], worst[1] / fps))
        wz = max(((abs(st[k]["loc"][2] - st[k - 1]["loc"][2]), k) for k in range(1, n)), default=(0, 0))
        if wz[0] > JERK_Z:
            out.append("MOTION JERK: %s jumps %.1f studs in height in one frame at %.2f s" % (who, wz[0], wz[1] / fps))
        wj = (0.0, 0, "")
        for k in range(1, n):
            for part, e in st[k]["joints"].items():
                e0 = st[k - 1]["joints"][part]
                dj = max(abs(math.degrees(a - b)) for a, b in zip(e, e0))
                if dj > wj[0]:
                    wj = (dj, k, part)
        if wj[0] > JERK_J:
            out.append("MOTION JERK: %s's %s turns %.0f deg in one frame at %.2f s" % (who, wj[2], wj[0], wj[1] / fps))
    return out
