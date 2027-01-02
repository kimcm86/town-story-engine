"""Mouths that follow the words (dialogue test, 2026-12-27). Opt-in: nothing here runs for a plan without "lips".

plan.json, top level:   "lips": "lips.json"        when which sound is spoken, made by audio_tools/lips.py from the voice itself
plan.json, in a beat:   "speech": {"hands": [{"who", "at", "until", "right": [swing, raise, twist, elbow], "left": [...]}],
                                   "nods": 1.0, "loose": ["who", ...],
                                   "lean": [{"who", "at", "until", "pitch"}]}     all optional (at / until: like in "do")

plan.json, top level:   "lips_clean": {"shut": [who, ...], "half": [who, ...]}      lips that tear in a close-up, see clean()
plan.json, top level:   "lids_low": {who: degrees | [from second, degrees]}      a wide open eye opens no further down than this (opened further, the lower edge of
                        Pipo's and Miso's eyes gets a corner); a beat may have a rule of its own
plan.json, in a beat:   "speech": {"mouth": {who: {"shut": 0.9, "open": 0.9, "swap": {"OO": "EE"}}}}      he speaks with a smile: at least so much smile while the lips are
                        shut / open, never a sad corner; "swap": one mouth shape (SHAPES) drawn in place of another
                        "speech": {"purse": {who: [from, until]}}     a friend of this beat's line purses the lips without a word (a blown kiss)
                        "speech": {"rest_smile": 0.35}     a shut mouth of this beat smiles a little, whatever his face says (eyes and brows stay)

What it does, for every friend who speaks in the beat (all friends need "acting": true):
  * mouth: 8 shapes (SHAPES) chosen from the sounds, LEAD seconds early, eased over 2-3 frames, no shape under 2 frames, at most
    RATE_MAX a second. Loud vowels open wider than quiet ones. Everybody else keeps the mouth of his face: only the speaker's moves.
  * body: a small nod on every stressed word, brows up over a question, hands from "hands".
The shapes are weights of the mouth keys every kids friend already has (blender/kids3d.py KEYS: close, wide, smile, sad, o), so
eyes, lids, brows and the resting mouth stay those of the approved face.
"""
import json
import math
import os
import re
import sys

FPS = 24
LEAD = 0.0                   # seconds the mouth is ahead of the sound (lips.py gives the true times; before, 0.055 here made up for Kokoro's lag)
RATE_MAX = 8                 # shapes a second
#              close wide  smile sad  o        spoken like
SHAPES = {
    "rest": None,                             # the face's own mouth
    "M": (1.00, 0.00, 0.35, 0.0, 0.10),       # m b p: shut, a little pressed
    "F": (0.66, 0.00, 0.10, 0.1, 0.00),       # f v: the lower lip all but up
    "S": (0.55, 0.00, 0.35, 0.0, 0.25),       # t d n l s z k g th: a small slit
    "EE": (0.42, 0.00, 1.15, 0.0, 0.00),      # ee, i, y: wide and flat
    "EH": (0.22, 0.10, 0.65, 0.0, 0.05),      # e, short i, uh: half open
    "AH": (0.00, 0.45, 0.45, 0.0, 0.10),      # ah, a: open
    "OH": (0.05, 0.10, 0.00, 0.45, 0.70),     # oh: open and round
    "OO": (0.40, 0.00, 0.00, 0.50, 1.00),     # oo, w: small and round
}
OWN = ("OO", "OH", "F", "S", "EE")               # drawn as a small mouth of its own (blender/kids_talk.py); the numbers above serve the frames between
TEETH = {"AH": 1.0, "EH": 0.75}       # front teeth (sori): only where there is room behind the lip
OF = {}
for _k, _v in dict(M="pbm", F="fv", S="tdnlszkgŋðθʃʒɹrɾʧʤT", EE="ij", EH="ɪeɛəɚɜᵻʌA", AH="aɑæɐIW", OH="oɔOY", OO="uʊwQ").items():
    for _c in _v:
        OF[_c] = _k
FIRM = {"M": 3, "F": 2, "S": 0}                # what must be seen: lips that shut; the small slit goes first when time is short


def shapes(line):
    """[(shape, start, end, how open 0..1.1)] of one spoken line, in seconds, without lead"""
    out = []
    for p, t0, t1 in line["sounds"]:
        if p == "ː" and out:
            out[-1][2] = t1
        elif p in "ˈˌ":
            out.append(["+", t0, t1])
        elif p in " ,.!?;:—…":
            out.append(["rest" if t1 - t0 > 0.14 and p != " " else " ", t0, t1])
        elif p == "h":
            out.append(["+", t0, t1])                        # h has no mouth of its own: it takes the vowel's
        elif p == "ʃ" and t1 - t0 > 0.25:
            out.append(["OO", t0, t1])                       # a long "shh": the lips are round and pushed forward
        else:
            out.append([OF.get(p, "S"), t0, t1])
    for i in range(len(out) - 1, -1, -1):                      # a stress mark is the start of its vowel, a gap between words the end of the sound before
        if out[i][0] == "+" and i + 1 < len(out):
            out[i + 1][1] = out[i][1]
            del out[i]
    for i in range(len(out) - 1, 0, -1):
        if out[i][0] == " ":
            out[i - 1][2] = out[i][2]
            del out[i]
    while out and out[-1][0] in (" ", "rest"):
        del out[-1]
    return out


def frames(line, n, T0, voice=None):
    """-> [(shape, open)] for the n frames of a beat that starts at T0 (video time)"""
    seg = shapes(line)
    seg[-1][2] = min(seg[-1][2], line.get("end", seg[-1][2]))
    f0 = lambda t: int(round((t - LEAD) * FPS))                # noqa: E731     whole frames of the video
    ev = []
    for k, a, b in seg:
        a, b = f0(a), f0(b)
        if ev and ev[-1][0] == k:
            ev[-1][2] = b
        else:
            ev.append([k, a, b])
    # every shape 2 frames or more: what is too short takes from its longer neighbour, or falls out (the small slit first)
    def short():
        c = [i for i, e in enumerate(ev) if e[2] - e[1] < 2]
        return min(c, key=lambda i: FIRM.get(ev[i][0], 1)) if c else None
    while True:
        i = short()
        if i is None:
            break
        e, need = ev[i], 2 - (ev[i][2] - ev[i][1])
        prev, nxt = ev[i - 1] if i else None, ev[i + 1] if i + 1 < len(ev) else None
        room = [(q[2] - q[1] - 2, w) for q, w in ((prev, -1), (nxt, 1)) if q]
        if FIRM.get(e[0], 1) and i == 0:
            e[1] -= need                                       # the first sound: the lips are there before it
        elif FIRM.get(e[0], 1) and room and max(room)[0] >= need:
            if max(room)[1] < 0:
                prev[2] -= need
                e[1] -= need
            else:
                nxt[1] += need
                e[2] += need
        elif len(ev) == 1:
            e[2] = e[1] + 2
        elif FIRM.get(e[0], 1) >= 2 and any(q and FIRM.get(q[0], 1) < 2 and q[2] - q[1] >= need for q in (prev, nxt)):
            q = max((q for q in (prev, nxt) if q and FIRM.get(q[0], 1) < 2), key=lambda q: q[2] - q[1])
            if q is prev:                                       # no room at all: lips that shut are kept, the vowel beside them gives way
                prev[2] -= need
                e[1] -= need
            else:
                nxt[1] += need
                e[2] += need
        else:
            if e[0] == "S" and prev and nxt:                    # between two vowels: each takes half
                m = (e[1] + e[2] + 1) // 2
                prev[2], nxt[1] = m, m
            elif prev:
                prev[2] = e[2]
            else:
                nxt[1] = e[1]
            del ev[i]
        for j in range(len(ev) - 1, 0, -1):
            if ev[j][0] == ev[j - 1][0]:
                ev[j - 1][2] = ev[j][2]
                del ev[j]
    while True:                                                 # never more than RATE_MAX in any second
        bad = next((i for i, e in enumerate(ev) if sum(1 for q in ev if e[1] <= q[1] < e[1] + FPS) > RATE_MAX), None)
        if bad is None:
            break
        c = [j for j in range(bad, len(ev)) if ev[j][1] < ev[bad][1] + FPS and 0 < j < len(ev) - 1]
        j = min(c, key=lambda q: (FIRM.get(ev[q][0], 1), ev[q][2] - ev[q][1]))
        ev[j - 1][2] = ev[j][2]
        del ev[j]
        if j < len(ev) and ev[j][0] == ev[j - 1][0]:
            ev[j - 1][2] = ev[j][2]
            del ev[j]
    out = [("rest", 0.0)] * n
    F0 = int(round(T0 * FPS))
    for k, a, b in ev:
        g = 1.0
        if voice is not None and k in ("EE", "EH", "AH", "OH"):     # as loud as it is spoken
            g = 0.72 + 0.38 * min(1.0, voice(a / FPS + LEAD, b / FPS + LEAD))
        for f in range(a, b):
            if 0 <= f - F0 < n:
                out[f - F0] = (k, g)
    return out, [(k, a, b) for k, a, b in ev]


def loudness(wav):
    """-> f(t0, t1): how loud 0..1 against the loudest place of the whole voice"""
    import numpy as np
    import soundfile as sf
    x, r = sf.read(wav)
    x = x.mean(1) if x.ndim > 1 else x
    h = r // 100
    e = np.sqrt(np.array([np.mean(x[i:i + 3 * h] ** 2) for i in range(0, len(x) - 3 * h, h)]))
    e = e / np.percentile(e, 98)
    return lambda a, b: float(e[max(0, int(a * 100)):max(int(a * 100) + 1, int(b * 100))].max(initial=0))


def ends(lines, loud):
    for ln in lines:
        if ln.get("heard"):                                     # a recorded line: its end is measured already (a whisper is quiet, not silent)
            continue
        t = ln["t1"]
        while t > ln["t0"] and loud(t - 0.03, t) < 0.10:
            t -= 0.02
        ln["end"] = t


def load(plan):
    if not hasattr(plan, "_lips"):
        d = plan.clip
        plan._lips = json.load(open(os.path.join(d, plan.p["lips"]), encoding="utf8"))
        wav = os.path.join(d, "audio", "vo.wav")
        plan._loud = loudness(wav) if os.path.exists(wav) else None
        if plan._loud:                                          # the voice's last sound rings out inside a pause: end where it is silent
            ends(plan._lips, plan._loud)
        for b in plan.p["beats"]:                               # beat key "blow": [{"who", "at", "until"}]: a small round mouth without a word
            for q in b.get("blow", []):
                t0, t1 = (b["_t0"] + q[k] for k in ("at", "until"))
                plan._lips.append(dict(who=q["who"], text="", t0=t0, t1=t1, end=t1, heard=True, words=[], sounds=[[q.get("sound", "u"), t0, t1]]))
    return plan._lips


def _bump(t, a, b, up=0.22, down=0.30):
    s = lambda u: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, u)))      # noqa: E731
    return s((t - a) / up) * (1 - s((t - b) / down))


REST = {"right": (20, 8, -4, 28), "left": (20, 12, -8, 30)}


def before(plan, b, S, actors, at, T0):
    """before the acting kit: nods and hands (so that the eyes stay on their target)"""
    cfg = b.get("speech") or {}
    for ln in load(plan):
        if ln["who"] not in actors or ln["t1"] < T0 or ln["t0"] > T0 + S.duration:
            continue
        hits, snd = [], ln["sounds"]
        for i, (p, t0, _) in enumerate(snd):
            if p == "ˈ":
                hits.append(t0 - T0)
        k = cfg.get("nods", 1.0)

        def nod(actor, t, hits=hits, k=k):
            v = sum(math.sin(math.pi * (t - h + 0.08) / 0.34) ** 2 for h in hits if 0 <= t - h + 0.08 <= 0.34)
            return {"head.nod": 4.0 * k * min(1.0, v), "torso.pitch": 1.6 * k * min(1.0, v)}
        actors[ln["who"]].layer(nod)
    for h in cfg.get("lean", []):                                # {"who", "at", "until", "pitch"}: bends forward to look at something
        actors[h["who"]].layer(lambda actor, t, a=at(h["at"]), e=at(h["until"]), h=h: {"torso.pitch": h.get("pitch", 8.0) * _bump(t, a, e, 0.3, 0.3)})
    loose = set(cfg.get("loose", []))
    for w in loose | {h["who"] for h in cfg.get("hands", [])}:
        hs = [(at(h["at"]), at(h["until"]), h) for h in cfg.get("hands", []) if h["who"] == w]

        def hands(actor, t, hs=hs, base=w in loose):
            out = {}
            for sd, g in (("right", "rarm"), ("left", "larm")):
                v = list(REST[sd]) if base else [0.0] * 4
                for a, e, h in hs:
                    if h.get(sd):
                        q = _bump(t, a, e)
                        v = [x + (y - (0 if base else 0) - x) * q for x, y in zip(v, h[sd])]
                out.update({g + "." + c: x for c, x in zip(("swing", "raise", "twist", "elbow"), v)})
            return out
        actors[w].layer(hands)


SHUT, WIDE = 0.60, 0.20       # clean(): from this "close" on a mouth is drawn shut; up to this "wide" a half open one is drawn small


def clean(v, shut, half):
    """One frame's face values without the two poses that tear a friend's own mouth (lips, lining and tongue are one cut skin):
      shut: nearly shut (close 0.6 to 0.97): the smooth shut face is off already while the folded lips still cross each other. Lasts one
            frame, on the way in or out: drawn shut.
      half: half open and not wide (sori): the tongue is pushed over the lower lip. Drawn as a small mouth (blender/kids_talk.py), oh and ee mixed."""
    if v is None or sum(v[14:19]) >= 0.5 or (v[5] >= 0.97 and v[6] < 0.05):
        return v
    v = list(v)
    talk = len(v) > 14
    if shut and v[5] >= SHUT and v[6] < WIDE:
        v[5:10] = [1.0, 0.0, v[7], v[8], 0.0]
        if talk:
            v[14:] = [0.0] * 5 + v[5:10] + [1.0, 0.0]
    elif half and talk and 0.10 <= v[5] < SHUT and v[6] < WIDE:
        k = min(1.0, (SHUT - v[5]) / 0.40)                        # the wider open, the rounder and higher
        v[14:] = [0.0, round(0.65 * k, 3), 0.0, 0.0, round(1 - 0.65 * k, 3)] + [0.0] * 7
    return v


def after(plan, b, S, actors, T0):
    """the mouths of the beat, then the poses that tear taken out"""
    smile = (b.get("speech") or {}).get("rest_smile")
    if smile is not None:
        for a in actors.values():
            if getattr(a, "act_fn", None):
                def rest(t, old=a.act_fn):
                    v = list(old(t))
                    if v[5] >= 0.97 and v[6] < 0.05:
                        v[7], v[8] = max(v[7], smile), 0.0
                    return v
                a.act_fn = rest
    _speak(plan, b, S, actors, T0)
    for w, (gl, gt) in (b.get("brow_gain", plan.p.get("brow_gain")) or {}).items():
        if getattr(actors.get(w), "act_fn", None):
            actors[w].act_fn = lambda t, old=actors[w].act_fn, gl=gl, gt=gt: (lambda v: v if v is None else [*v[:3], v[3] * gl, v[4] * gt, *v[5:]])(old(t))
    for w, low in (b.get("lids_low") or plan.p.get("lids_low") or {}).items():
        a = actors.get(w)
        t0, low = low if isinstance(low, list) else (-1.0, low)
        if a is not None and getattr(a, "act_fn", None):
            a.act_fn = lambda t, old=a.act_fn, low=low, t0=t0: (lambda v: v if v is None or v[1] >= low or t < t0 else [v[0], low, *v[2:]])(old(t))
    c = b.get("lips_clean") or plan.p.get("lips_clean")           # a beat may have a rule of its own
    for w, a in actors.items() if c else ():
        d = w in c.get("shut", ()), w in c.get("half", ())
        if any(d) and getattr(a, "act_fn", None):
            a.act_fn = lambda t, old=a.act_fn, d=d: clean(old(t), *d)


def _speak(plan, b, S, actors, T0):
    """after the acting kit: the speaker's mouth and brows on top of the finished face"""
    n = int(round(S.duration * FPS)) + 1
    S.lips = {}
    for w, a in actors.items():
        mine = [ln for ln in load(plan) if ln["who"] == w and ln["t1"] > T0 and ln["t0"] < T0 + S.duration]
        if not mine or not getattr(a, "act_fn", None):
            continue
        tr = [("rest", 0.0)] * n
        for ln in mine:
            f, _ = frames(ln, n, T0, plan._loud)
            tr = [y if y[0] != "rest" else x for x, y in zip(tr, f)]
        S.lips[w] = tr
        ask = []
        for ln in mine:
            e = ln.get("end", ln["t1"])
            k = 0
            for q in re.findall(r"[^.!?\u2026]+[.!?\u2026]*", ln["text"]):      # brows up over every question of the line, not over its answer
                n_ = len(re.findall(r"[A-Za-z']+", q))
                if "?" in q and n_ and k < len(ln["words"]):
                    last = k + n_ >= len(ln["words"])
                    ask.append((ln["words"][k][1] - T0, (e if last else ln["words"][k + n_ - 1][2]) - T0 + 0.25))
                k += n_

        say = [(ln["t0"] - T0 - 0.2, ln.get("end", ln["t1"]) - T0 + 0.45) for ln in mine]

        lift = (b.get("speech") or {}).get("lift", {}).get(w, 0.0)
        hits = [t0 - T0 for ln in mine for p, t0, _ in ln["sounds"] if p == "ˈ"] if lift else []

        glad = (b.get("speech") or {}).get("smile", {}).get(w, 1.0)        # beat key "speech": {"smile": {who: 0..1}}: less smile in the open sounds (out of breath)

        warm = (b.get("speech") or {}).get("mouth", {}).get(w)
        if warm:
            tr = [(warm.get("swap", {}).get(k, k), g) for k, g in tr]

        purse = (b.get("speech") or {}).get("purse", {}).get(w)
        if purse:
            tr = [("OO", 1.0) if purse[0] <= k / FPS < purse[1] else q for k, q in enumerate(tr)]

        def smiling(m):
            if not warm or m[4] >= 0.99 and purse:
                return m
            return [m[0], m[1], max(m[2], warm.get("shut" if m[0] >= 0.97 else "open", 0.0)), 0.0, m[4]]

        def act(t, old=a.act_fn, tr=tr, ask=ask, say=say, glad=glad, smiling=smiling, lift=lift, hits=hits):
            v = old(t)
            x = t * FPS

            def val(i):
                k, g = tr[max(0, min(len(tr) - 1, i))]
                if k == "rest":                                   # a pause in the line: shut, also when the plan gave him a talking face
                    return smiling([1.0, 0.0, v[7], v[8], 0.0]) if any(p <= t <= q for p, q in say) else v[5:10]
                c, wd, sm, sd, o = SHAPES[k]
                return smiling([1 - (1 - c) * g, wd * g, sm * glad, sd, o])
            i = int(math.floor(x + 1e-6))
            m = [0.0] * 5
            for j, q in ((-1, 0.22), (0, 0.56), (1, 0.22)):       # eased: a change is spread over 2-3 frames
                m = [p + q * r for p, r in zip(m, val(i + j))]
            if tr[max(0, min(len(tr) - 1, i))][0] == "M":            # the lips really meet
                m = smiling(list(SHAPES["M"]))
            v[5:10] = [round(q, 3) for q in m]
            # how much of each small shape, what is left for the face keys, how much of it is the resting face, teeth
            own, left, rest, teeth = [0.0] * 5, [0.0] * 5, 0.0, 0.0
            press = tr[max(0, min(len(tr) - 1, i))][0] == "M"
            for j, q in ((0, 1.0),) if press else ((-1, 0.22), (0, 0.56), (1, 0.22)):
                k, _ = tr[max(0, min(len(tr) - 1, i + j))]
                if k in OWN:
                    own[OWN.index(k)] += q
                else:
                    left = [p + q * r for p, r in zip(left, val(i + j))]
                rest += q if k == "rest" else 0.0
                teeth += q * TEETH.get(k, 0.0)
            v += [0.0] * (14 - len(v)) + [round(q, 3) for q in own + left + [rest, teeth]]
            up = max([_bump(t, p, q, 0.18, 0.3) for p, q in ask] or [0.0])
            up *= (b.get("speech") or {}).get("ask", 1.0)          # beat key "speech": {"ask": 0}: no raised brows over a question (a hat sits on them)
            v[3] += 0.055 * up
            v[4] += -5.0 * up
            if lift:                                          # the brow goes up with the voice: 0.1 s before the stress, slowly down after it
                k_ = lift * max([_bump(t, h - 0.10, h + 0.14, 0.14, 0.26) for h in hits] or [0.0])
                v[3] += k_
                if v[0] > 30:
                    v[0] += 100.0 * k_
            return v
        a.act_fn = act
