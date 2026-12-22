"""Pauses the vice-president asked for (2026-12-22): no new words, only silence added to the approved voice.

    python3 studio/reviews/mellow_race2/pauses.py      (keeps audio/vo_orig.wav and timings_orig.json; safe to rerun)

- 0.7 s of quiet after "waits."            (the child feels the choice at the ribbon)
- "One, two, three" about 0.5 s apart      (a child can count along)
- 0.5 s after the last word                (the friends look at each other; the end matches the opening)
Each cut is moved to the quietest 10 ms within 60 ms of the word boundary and gets a 6 ms fade on both sides.
Nobody here can hear: the joins at "One, | two, | three" need a human ear (or a new take with real pauses).
"""
import json
import os
import shutil
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = os.path.join(ROOT, "bounce", "clips", "mellow_race2")
vo, vo0 = os.path.join(D, "audio", "vo.wav"), os.path.join(D, "audio", "vo_orig.wav")
tp, tp0 = os.path.join(D, "timings.json"), os.path.join(D, "timings_orig.json")
if not os.path.exists(vo0):
    shutil.copy(vo, vo0)
    shutil.copy(tp, tp0)
tm = json.load(open(tp0))
words, times = tm["words"], tm["times"]
w = wave.open(vo0)
sr, nch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
x = np.frombuffer(w.readframes(w.getnframes()), dtype={2: np.int16, 4: np.int32}[sw]).reshape(-1, nch).astype(np.float64)


def idx(word, nth=0):
    return [i for i, q in enumerate(words) if q.strip('".,!') == word][nth]


PAUSES = [(idx("waits"), 0.7), (idx("One"), 0.3), (idx("two"), 0.2)]       # after word i: seconds of silence
END = 0.5
cuts = []
for i, sec in PAUSES:
    b = int((times[i][1] + times[i + 1][0]) / 2 * sr)
    win, best = int(0.01 * sr), None
    for c in range(b - int(0.06 * sr), b + int(0.06 * sr), win // 2):
        e = float(np.abs(x[c - win // 2:c + win // 2]).mean())
        if best is None or e < best[0]:
            best = (e, c)
    cuts.append((best[1], sec, i))
cuts.sort()
out, prev, fade = [], 0, int(0.006 * sr)
for c, sec, i in cuts:
    seg = x[prev:c].copy()
    seg[-fade:] *= np.linspace(1, 0, fade)[:, None]
    out += [seg, np.zeros((int(sec * sr), nch))]
    x[c:c + fade] *= np.linspace(0, 1, fade)[:, None]
    prev = c
out += [x[prev:], np.zeros((int(END * sr), nch))]
y = np.concatenate(out)
o = wave.open(vo, "w")
o.setnchannels(nch); o.setsampwidth(sw); o.setframerate(sr)
o.writeframes(y.astype({2: np.int16, 4: np.int32}[sw]).tobytes())
o.close()
new = []
for k, (a, b) in enumerate(times):
    s = sum(sec for c, sec, i in cuts if k > i)
    new.append([round(a + s, 3), round(b + s, 3)])
json.dump(dict(words=words, times=new, duration=round(len(y) / sr, 3)), open(tp, "w"))
print("duration %.3f -> %.3f" % (tm["duration"], len(y) / sr), [(words[i], round(c / sr, 3), sec) for c, sec, i in cuts])
