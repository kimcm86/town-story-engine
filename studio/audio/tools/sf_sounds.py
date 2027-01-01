"""Film 6: the friends' sounds without words (small laughs, "huh?", "hoo!", "ahh!") on their own track, and the table of all times.

    python3 studio/audio/tools/sf_sounds.py <clip>      after audio_tools/dialogue.py <clip>

"sounds" in <clip>/voice_lines.json: take, who, db, and "after" (line id) + "at" seconds after that line's end, or "before" + "at" seconds ahead of its start.
Writes audio/vo_sounds.wav (as long as vo.wav: play both together), sound_times.tsv, line_times.tsv.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "audio_tools"))
import dialogue as D  # noqa: E402

C, R = sys.argv[1], 24000
P = json.load(open(os.path.join(C, "voice_lines.json"), encoding="utf8"))
vo, _ = sf.read(os.path.join(C, "audio", "vo.wav"))
t, at, rows = 0.0, {}, []
for ln in P["lines"]:
    n = sf.info(os.path.join(C, "audio", "lines", ln["id"] + ".wav")).frames / R
    a, t0 = t + ln["gap"], t
    at[ln["id"]], t = (a, a + n), a + n
    rows.append("%s\t%s\t%.2f\t%.2f\t%.2f\t%.2f\t%d\t%s\t%s" % (ln["id"], ln["who"], a, n, t, a - t0, ln["db"], ln["take"], ln["text"]))
open(os.path.join(C, "line_times.tsv"), "w").write("id\twho\tstart_s\tlength_s\tend_s\tpause_before_s\tdB\ttake\twords\n" + "\n".join(rows) + "\nwhole track\t\t0.00\t%.2f\n" % (len(vo) / 2 / R))
out, rows = np.zeros(len(vo) // 2 + 1), []
for q in P["sounds"]:
    y, _ = sf.read(os.path.join(C, "takes", q["take"]))
    if q.get("cut"):
        y = y[int(q["cut"][0] * R):int(q["cut"][1] * R)]
    y = D.ready(y, q)
    a = at[q["after"]][1] + q["at"] if "after" in q else at[q["before"]][0] - q["at"]
    i = int(a * R)
    assert i + len(y) <= len(out), q["id"] + " runs past the end"
    out[i:i + len(y)] += y
    rows.append("%s\t%s\t%.2f\t%.2f\t%d\t%s\t%s" % (q["id"], q["who"], a, a + len(y) / R, q["db"], q["take"], q["what"]))
sf.write(os.path.join(C, "audio", "vo_sounds.wav"), resample_poly(out, 2, 1)[:len(vo)], 2 * R)
open(os.path.join(C, "sound_times.tsv"), "w").write("id\twho\tstart_s\tend_s\tdB\ttake\twhat\n" + "\n".join(rows) + "\n")
print(open(os.path.join(C, "line_times.tsv")).read(), open(os.path.join(C, "sound_times.tsv")).read(), "peak of both %.2f" % abs(vo + resample_poly(out, 2, 1)[:len(vo)]).max(), sep="\n")
