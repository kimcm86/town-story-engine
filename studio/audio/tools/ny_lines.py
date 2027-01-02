"""New Year special: joins the two lines with an action inside and writes voice_lines.json.  python3 studio/audio/tools/ny_lines.py <folder with mix/> <clip>; then audio_tools/dialogue.py <clip>"""
import json
import os
import shutil
import sys

import numpy as np
import soundfile as sf

import ny_crowd as C

R = 24000
BEAT = {"1a": 0.25, "1b": 1.25, "1c": 2.25}                # the clock's ticks; no tick at 2.25
L = [  # id, who, words, take, spare, dB, silence before, more
    ("02", "pado", "Huh? The clock stopped!", "02_pado_11", "02_pado_32", -18, 0.35, {}),
    ("03", "miso", "Will New Year still come?", "03_miso_53", "03_miso_32", -23, 0.45, {"max_pause": 0.26}),
    ("04", "wobi", "Don't worry! I'll pull it! ... Oof! It's stuck!", ("4a_wobi_31", 0, 1.0, "4b_wobi_32", 1), ("4a_wobi_32", 0, 1.0, "4b_wobi_83", 0), -20, 0.14, {}),
    ("05", "bomi", "Let's try together! Ready? Push!", "5n_bomi_12", "5n_bomi_32", -20, 0.38, {}),
    ("06", "moko", "Hmm... maybe it wants to dance!", "6n_moko_21", "6n_moko_11", -19, 1.55, {"max_pause": 0.4}),
    ("07", "somi", "Wait... look! It's frozen!", "7n_somi_32", "7n_somi_11", -21, 2.8, {}),
    ("08", "tavi", "Poor clock, you're cold! ... Hey! It's melting!", ("8a_tavi_22", -5, 1.5, "8b_tavi_12", 0), ("8a_tavi_11", -5, 1.5, "8b_tavi_31", 0), -19, 0.95, {}),
    ("09", "somi", "It likes hugs! Let's all hug it! We can make New Year come!", "9n_somi_21", "9n_somi_12", -19.5, 0.1, {"max_pause": 0.3}),
    ("10", "tali", "I'll get the top!", "10_tali_11", "10_tali_31", -18, 1.7, {}),
    ("11a", "mellow", "Hm? It's moving!", "11n_mellow_11", "11n_mellow_13", -22, 2.4, {"max_pause": 0.45}),
]
AFTER = {"11b": 1.3, "12": 1.65}                            # first vowel so long after the end of "moving!" / after the vowel of "One!"
TAIL = 5.0


def body(f):
    y, _ = sf.read(f)
    a, b = C.parts(y)[0][0], C.parts(y)[-1][1]
    y = y[max(0, a - 700):b + 900].copy()
    e = C.env(y)
    y *= 0.08 / np.sqrt(np.mean(e[e > e.max() * 0.1] ** 2))
    y[:200] *= np.linspace(0, 1, 200)
    y[-900:] *= np.linspace(1, 0, 900)
    return y


def main(src, clip):
    T = os.path.join(clip, "takes", "mix")
    os.makedirs(T, exist_ok=True)

    def take(t, i, who, tag):
        if isinstance(t, str):
            shutil.copy(os.path.join(src, "mix", t + ".wav"), T)
            return "mix/%s.wav" % t
        a, da, gap, b, db = t
        n = "%s_%s_%s.wav" % (i, who, tag)
        sf.write(os.path.join(T, n), np.concatenate([body(os.path.join(src, "mix", a + ".wav")) * 10 ** (da / 20), np.zeros(int((gap - 0.066) * R)), body(os.path.join(src, "mix", b + ".wav")) * 10 ** (db / 20)]), R)
        return "mix/" + n

    crowd = {}
    for q in C.rows(clip):
        crowd.setdefault(q["id"].split("_")[0], []).append(q)
    out = []

    def group(i, **w):
        for q in crowd[i]:
            b = q.pop("beat", None)
            if b is not None:
                q.update({k: round(v - b, 3) for k, v in w.items()})
            out.append(q)

    for i, t in BEAT.items():
        group(i, at=t)
    for i, who, text, t, s, db, gap, more in L:
        out.append(dict(dict(id=i, line=int(i.rstrip("ab")), who=who, text=text, db=db, gap=gap, lead=0.03, take=take(t, i, who, "join"), spare=take(s, i, who, "spare")), **more))
        if " ... " in text:
            out[-1]["text"] = text.replace(" ... ", "... ").replace("!... ", "! ")      # the captions show the words; the silence is in the take
    group("11b", gap=AFTER["11b"])
    d = [q for q in out if q["id"] == "11b_" + C.PICK["lead"]["11b"]][0]
    group("12", gap=0)
    f = [q for q in out if q["id"] == "12_" + C.PICK["lead"]["12"]][0]
    # the greeting hangs on the vowel of "One!": its gap is counted from the end of the last voice of "One!"
    import dialogue as D
    end = 0
    z = 0
    for q in crowd["11b"]:
        y, _ = sf.read(os.path.join(clip, "takes", q["take"]))
        y = D.ready(y, q)
        if "together" not in q:
            z = C.beat(y)
        end = max(end, q.get("together", 0) + len(y) / R)
    f["gap"] = round(AFTER["12"] - (end - z) + f["gap"], 3)
    order = []                                              # the plan counts 15 calls: 1a 1b 1c 2 ... 11a 11b 12 -> 1 to 15
    for q in out:
        i = q["id"].split("_")[0]
        if i not in order:
            order.append(i)
        q["line"] = order.index(i) + 1
    about = "New Year special (new_year), who says what, in order. Written by studio/audio/tools/ny_lines.py for audio_tools/dialogue.py. A crowd line has one row for each of the 15 friends; 'together' = seconds after the first row of the line."
    with open(os.path.join(clip, "voice_lines.json"), "w", encoding="utf8") as h:
        h.write('{"about": %s,\n "tail": %s,\n "limit": 0,\n "lines": [\n  %s\n ]}\n' % (json.dumps(about), TAIL, ",\n  ".join(json.dumps(q) for q in out)))


if __name__ == "__main__":
    main(*sys.argv[1:])
