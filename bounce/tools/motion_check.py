"""Smooth-motion check for plans that opt in with "motion": "smooth" (plan or beat). Old plans are not checked.

    check(S, beat) -> [problem text]          (make_video.py check calls it)

What it reports, per story friend with a walk / run / leap verb in the beat (24 fps bake):
  STILL    the line says the friends run / walk (run, race, zoom, dash, hurry, walk, step ...) but the mover stands
           still for more than 0.25 s right after the cut (fix: "from": "moving"), right before the next cut (fix:
           "through": true), or in the middle of the beat between two moves (fix: one trip, no pause)
  JERK     the root speed changes by more than 10 studs/s from one frame to the next (an instant start or stop),
           the body height jumps more than 1.5 studs in a frame, or a joint turns more than 120 deg in a frame
  STEPS    (friends with knees: kids3d) more than 4.3 steps a second: legs that flutter (studio/quality-guide.md,
           "달리기 기준": 3.2-3.8, a sprint up to 4.2). Fix: a lower "speed" / "pace"
  AIR      in the air for more than half of the time while running (outside leaps and jumps): the feet do not
           seem to touch the ground. Fix: a lower "speed" / "pace" (normal run 5.2 studs/s)
  SLIDE    a planted foot moves more than 2 % of the friend's height on the ground during one contact
The three are measured on the baked frames with the body's real geometry (bounce/tools/gait_stats.py).
A friend with a "ready" verb may wait at the start; a friend whose trip really ends (no "through") may stand at
the end when the line does not say running any more is the author's call: add "still_ok": true to the beat.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gait_stats  # noqa: E402

MOVE_WORDS = re.compile(r"\b(run|runs|running|ran|race|races|racing|zoom|zooms|dash|dashes|hurry|hurries|rush|"
                        r"rushes|sprint|sprints|chase|chases|jog|jogs|walk|walks|walking|step|steps)\b", re.I)
STILL_V = 0.4       # studs/s: slower than this = standing
STILL_T = 0.25      # s
JERK_V = 10.0       # studs/s change per frame
JERK_Z = 1.5        # studs per frame
JERK_J = 120.0      # deg per frame
STEPS_MAX = 4.3     # steps a second
AIR_MAX = 0.5       # part of the running time with no foot on the ground
SLIDE_MAX = 2.0     # % of the friend's height, per contact
GAIT_V = 1.2        # studs/s: faster than this = walking or running (the gait is measured there)


def opted_in(plan, beat):
    return beat.get("motion", plan.get("motion")) == "smooth"


def two_faces(beat):
    """Two "face" verbs of one friend at the same moment: only one is ever seen (the later name in the alphabet), and a "talk" that loses means
    that the friend who speaks keeps the mouth still (film 4, lines 5 and 8)."""
    seen, out = {}, []
    for d in beat.get("do", []):
        if d.get("do") == "face" and "who" in d and d.get("face"):
            at = d.get("at", 0.0)
            k = (d["who"], round(at, 2) if isinstance(at, (int, float)) else 0.0 if at == "w0" else str(at).replace(" ", ""))
            if seen.setdefault(k, d["face"]) != d["face"]:
                out.append("%s has two faces at %s: %s and %s (only one is seen; leave one out)" % (k[0], at, seen[k], d["face"]))
    return out


def _known_faces():
    """names of the faces in blender/kids3d.py (read as text: that file needs Blender to run)"""
    global _FACES
    if _FACES is None:
        import ast
        _FACES = set()
        fn = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "blender", "kids3d.py")
        for n in ast.parse(open(fn, encoding="utf8").read()).body:
            v = n.value if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "EXPR" else None
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(getattr(n.value.func, "value", None), "id", "") == "EXPR":
                v = n.value.args[0]
            if isinstance(v, ast.Dict):
                _FACES |= {k.value for k in v.keys if k is not None}
    return _FACES


_FACES = None


def no_such_face(beat):
    """A face name that the models do not have is drawn as "neutral", a shut smile, without a word (film 4, line 13: "shout")."""
    if not str(beat.get("set", "")).startswith("kids"):
        return []
    return ["%s: no face %r, a shut smile is drawn instead" % (d.get("who"), d[k]) for d in beat.get("do", []) for k in ("face", "hop_face")
            if d.get(k) and d[k] not in _known_faces()]


def check(S, beat, fps=24):
    out = two_faces(beat) + no_such_face(beat)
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
    out += gait(data, movers, fps)
    return out


def gait(data, movers, fps=24):
    """STEPS / AIR / SLIDE for every mover that has knees, on the stretches where it really walks or runs."""
    out = []
    fr = data["frames"]
    n = len(fr)
    for who in movers:
        if who not in fr[0]["actors"]:
            continue
        st = [f["actors"][who] for f in fr]
        sp = [0.0] + [math.dist(st[k]["loc"][:2], st[k - 1]["loc"][:2]) * fps for k in range(1, n)]
        ok = [v > GAIT_V and st[k].get("vis", True) for k, v in enumerate(sp)]
        for e in data.get("events", []):                 # leaps and jumps are not a gait
            if e.get("actor") == who and e.get("name") == "takeoff":
                t1 = min([x["t"] for x in data["events"] if x.get("actor") == who and x.get("name") == "land"
                          and x["t"] > e["t"]] or [e["t"] + 0.8])
                for k in range(max(0, int(e["t"] * fps) - 3), min(n, int(t1 * fps) + 4)):
                    ok[k] = False
        worst = dict(steps=0.0, air=0.0, slide=0.0)
        k = 0
        while k < n:
            if not ok[k]:
                k += 1
                continue
            j = k
            while j < n and ok[j]:
                j += 1
            if j - k >= fps // 2:                        # at least half a second of it
                s_ = gait_stats.stats(data, who, k, j)
                if s_ is None:
                    break
                run_like = s_["air"] > 0.02
                if len(s_["frames_per_step"]) >= 2:
                    worst["steps"] = max(worst["steps"], s_["steps_per_s"])
                if run_like:
                    worst["air"] = max(worst["air"], s_["air"])
                worst["slide"] = max(worst["slide"], s_["slide_pct"])
            k = j
        if worst["steps"] > STEPS_MAX:
            out.append("MOTION STEPS: %s takes %.1f steps a second (at most %.1f: slower legs, a lower \"speed\" / "
                       "\"pace\")" % (who, worst["steps"], STEPS_MAX))
        if worst["air"] > AIR_MAX:
            out.append("MOTION AIR: %s is in the air %.0f %% of the run (at most %.0f %%: a lower \"speed\" / "
                       "\"pace\")" % (who, 100 * worst["air"], 100 * AIR_MAX))
        if worst["slide"] > SLIDE_MAX:
            out.append("MOTION SLIDE: a planted foot of %s slides %.1f %% of the body height (at most %.0f %%)"
                       % (who, worst["slide"], SLIDE_MAX))
    return out
