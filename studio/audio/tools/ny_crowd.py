"""New Year special: the calls of all 15 friends, cut from each friend's own take and laid together as a crowd.

    python3 studio/audio/tools/ny_crowd.py cut  <folder with mix/> <clip>      every chosen take -> <clip>/takes/crowd/<1a|1b|1c|11b|12>_<who>.wav (one word or greeting each)
    python3 studio/audio/tools/ny_crowd.py rows <clip>                         prints the rows for voice_lines.json as JSON (who, take, db, together)

A crowd of people, not a choir: everybody keeps the own voice, pitch and melody; only the length is drawn a little towards the middle
(ny_crowd.json: limit, pitch untouched) so that the words fall together, and the first vowel lands on the beat with a small own difference (WHEN, +-60 ms).
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
R = 24000
PICK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ny_crowd.json")))      # takes: {"cnt": {friend: number}, ...}, lead, level, late
WORDS = dict(cnt=["1a", "1b", "11b"], who=["1c"], hny=["12"])
TEXT = {"1a": "Three!", "1b": "Two!", "11b": "One!", "1c": "Whoaaa?", "12": "Happy New Year!"}


def env(y, n=480, h=120):
    c = np.cumsum(np.append(np.zeros(n // 2 + 1), np.append(y, np.zeros(n)) ** 2))
    return np.sqrt(np.maximum(c[n::h] - c[:-n:h], 0) / n)


def parts(y, low=-33, join=0.065):
    """loud stretches (start, end) in samples"""
    on = np.nonzero(env(y) > env(y).max() * 10 ** (low / 20))[0]
    P = [[on[0], on[0]]]
    for i in on:
        if (i - P[-1][1]) * 120 > join * R:
            P.append([i, i])
        P[-1][1] = i
    return [(a * 120, b * 120 + 120) for a, b in P if (b - a) * 120 > 0.06 * R]


def beat(y):
    """where the first vowel is open: the moment one hears as the start"""
    e = env(y)
    return float(np.nonzero(e > e[:int(0.6 * R / 120)].max() * 0.4)[0][0] * 120 / R)


def stretch(y, k):
    """k times as long, same pitch"""
    if abs(k - 1) < 0.02:
        return y
    with tempfile.TemporaryDirectory() as t:
        sf.write(t + "/a.wav", y, R)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "rubberband=tempo=%r:formant=preserved" % (1 / k), t + "/b.wav"], check=True)
        return sf.read(t + "/b.wav")[0]


def cut(src, clip):
    out = os.path.join(clip, "takes", "crowd")
    os.makedirs(out, exist_ok=True)
    C = {}
    for kind, ids in WORDS.items():
        for who, no in PICK[kind].items():
            f = os.path.join(src, "mix", "%s_%s_%s.wav" % (kind, who, no))
            y, r = sf.read(f)
            assert r == R
            P = parts(y)
            if kind == "cnt":
                assert len(P) == 3, (f, [(round(a / R, 2), round(b / R, 2)) for a, b in P])
            else:
                P = [(P[0][0], P[-1][1])] if kind == "hny" else P[:1]               # "Whoa" only, the helping words after it go
                own = PICK["cuts"].get(kind + "_" + who)
                P = [(int(a * R), int(b * R)) for a, b in own] if own else P
            for i, (a, b) in zip(ids, P):
                C[i, who] = y[max(0, a - 720):b + (0 if kind + "_" + who in PICK["cuts"] else 1200)]
    for i in TEXT:
        L = {w: len(y) for (j, w), y in C.items() if j == i}
        mid = np.median(list(L.values())) * PICK.get("length", {}).get(i, 1)
        for w in L:
            k = float(np.clip((mid / L[w]) ** 0.8, *PICK["limit"]["who" if i == "1c" else "hny" if i == "12" else "cnt"]))
            y = stretch(C[i, w], k)
            f = int(0.008 * R)
            y[:f] *= np.linspace(0, 1, f)
            y[-4 * f:] *= np.linspace(1, 0, 4 * f)
            sf.write(os.path.join(out, "%s_%s.wav" % (i, w)), y, R)
            print(i, w, "%.2f s, drawn by %.2f, beat at %.2f" % (len(y) / R, k, beat(y)))


def rows(clip):
    import dialogue as D
    res = []
    for i in TEXT:
        L, lead = [], PICK["lead"][i]
        for n, w in enumerate(sorted(PICK["cnt"])):
            db = PICK["level"][i] - (0 if w == lead else PICK["back"].get(w, PICK["back"]["*"]) + PICK["less"].get(i, 0))
            ln = dict(id=i + "_" + w, line=int(i.rstrip("abc")), who=w, text=TEXT[i], db=db, lead=0.03, take="crowd/%s_%s.wav" % (i, w))
            if i == "1c":
                ln["spoken"] = "Whoa?"
            y, _ = sf.read(os.path.join(clip, "takes", ln["take"]))
            late = PICK["late"].get(w, 0) + 0.018 * np.sin(7.3 * n + 2.1 * len(i) + ord(i[-1]))      # an own small habit and a small chance, always the same
            if w == lead:
                late = 0
            L.append((late - beat(D.ready(y.copy(), ln)), w != lead, ln))
        zero = [q[0] for q in L if not q[1]][0]
        for t, back, ln in sorted(L, key=lambda q: q[1]):
            if back:
                ln["together"] = round(t - zero, 3)
            res.append(dict(ln, beat=round(-zero, 3)) if not back else ln)
    return res


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        cut(*sys.argv[2:])
    else:
        print(json.dumps(rows(sys.argv[2])))
