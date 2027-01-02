"""A film where the friends talk themselves: one table of lines -> the finished voice, the word times and the lip times.

    python3 audio_tools/dialogue.py <clip>              (KIDS_TAKES=<folder>: takes from somewhere else than <clip>/takes)

<clip>/voice_lines.json: {"tail": seconds after the last word, "lines": [...]}; a line, in spoken order:
("limit": 0 = dB; only where many voices together go over this peak the sound is bent down softly, so that a crowd does not make the whole film quieter)
  {"id": "05a", "line": 5, "who": "sori", "text": "the words of the caption", "take": "mix/05a_sori_2.wav", "db": -22, "gap": 0.75}      an acted take
  {"id": "04", "line": 4, "who": "narrator", "text": "...", "voice": "af_heart", "speed": 1.0, "db": -20, "gap": 0.28}                   made here by Kokoro
  gap = silence before the line (negative: talks over the friend). db = how loud it feels (rms of its loud parts), as acted: never levelled to one value.
  mouth_early = the first vowel's mouth opens so many seconds before the voice.
  first_word_at = [0.04, 0.08, 0.20]: the first word's sounds, set by hand where the listener put them late: start of each sound, then the end, seconds in the line.
  spoken = the words as really said, when more is heard than the caption shows (a laugh: "Hehe!"). max_pause = a pause inside the take is cut to this.
  to_next = so many of its last words already belong to the next beat (a cut in the middle of a line).
  muffle = said under something soft (a cloud, a blanket): dull in vo.wav only; lines/<id>.wav, word and lip times stay those of the clear voice.
  wait = [[0.49, 0.2]]: at 0.49 s of the trimmed take (in a pause) 0.2 s more silence.
  lead = 0.03: so much of the quiet before the first sound is kept, for a line that starts hard (a "k", a clear vowel).
  together = 0.06: the same word called by several friends at once: this voice starts so many seconds after the line before it began. Own mouth, no second caption.
  at = 2.8: starts exactly then (seconds in the film) instead of after a gap: a countdown on the clock's ticks.
  off = why the line is left out for now. "line" = the beat of the plan it belongs to.
Any line may be exchanged alone: change its take, run again.
Writes audio/lines/<id>.wav (each line as used), audio/vo.wav (48 kHz), script.txt, timings.json (all words), lips.json (friends only: a narrator
never moves a mouth) and prints the table. New takes: ask for the rights check before they are committed.
"""
import json
import os
import re
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lips  # noqa: E402
import make_voice as MV  # noqa: E402
import narrate as N  # noqa: E402

R = 24000


def rms(y, n=1024, h=256):
    z = np.pad(y, n // 2)
    return np.array([np.sqrt(np.mean(z[i:i + n] ** 2)) for i in range(0, len(y) + 1, h)])


def ready(y, ln):
    """ends cut off, long pauses shortened, as loud as the table says, soft ends"""
    k = np.nonzero(rms(y) > rms(y).max() * 10 ** (-38 / 20))[0]
    y = y[max(0, k[0] * 256 - int(ln.get("lead", 0) * R)):min(len(y), (k[-1] + 1) * 256)]
    if ln.get("max_pause"):
        e = rms(y, 480, 240)
        q = np.append(e < e.max() * 10 ** (-32 / 20), False)
        parts, pos, s, keep, f = [], 0, None, int(ln["max_pause"] * R / 2), 240
        for i, v in enumerate(q):
            if v and s is None:
                s = i
            elif not v and s is not None:
                a, b = s * 240, i * 240
                s = None
                if b - a > 2 * keep + 480:
                    p = y[pos:a + keep].copy()
                    p[-f:] *= np.linspace(1, 0, f)
                    parts.append(p)
                    y = y.copy()
                    y[b - keep:b - keep + f] *= np.linspace(0, 1, f)
                    pos = b - keep
        y = np.concatenate(parts + [y[pos:]])
    for at, more in sorted(ln.get("wait", []), reverse=True):            # a longer silence inside a pause
        i, f = int(at * R), 120
        assert np.abs(y[i - f:i + f]).max() < 0.02 * np.abs(y).max(), "no pause there: line " + ln["id"]
        y = np.concatenate([y[:i - f], y[i - f:i] * np.linspace(1, 0, f), np.zeros(int(more * R)), y[i:i + f] * np.linspace(0, 1, f), y[i + f:]])
    e = rms(y)
    y = y * 10 ** (ln["db"] / 20) / np.sqrt(np.mean(e[e > e.max() * 0.1] ** 2))
    f = int(0.012 * R)
    y[:f] *= np.linspace(0, 1, f)
    y[-3 * f:] *= np.linspace(1, 0, 3 * f)
    return y


def muffled(y):
    """through a thick, soft cover: the top gone, a little chesty, still easy to understand"""
    lo = sosfiltfilt(butter(2, 1150, "low", fs=R, output="sos"), y)
    x = lo + 0.25 * sosfiltfilt(butter(1, [250, 600], "band", fs=R, output="sos"), y) + 0.10 * sosfiltfilt(butter(1, 3200, "low", fs=R, output="sos"), y)
    return x * np.sqrt((y ** 2).sum() / (x ** 2).sum()) * 0.95


def limited(x, top):
    """peaks held under `top`, 5 ms ahead, let go in about 60 ms; everything under it stays as it is"""
    need = np.minimum(1, top / np.maximum(np.abs(x), 1e-9))
    w = int(0.005 * R)
    g = minimum_filter1d(need, 2 * w + 1)
    for i in np.nonzero(g[1:] > g[:-1])[0]:                            # let go slowly
        g[i + 1] = min(g[i + 1], g[i] + (1 - g[i]) / (0.06 * R))
    return x * uniform_filter1d(g, w)


def main(clip):
    P = json.load(open(os.path.join(clip, "voice_lines.json"), encoding="utf8"))
    L = [ln for ln in P["lines"] if not ln.get("off")]
    A = os.path.join(clip, "audio")
    D = os.path.join(A, "lines")
    os.makedirs(D, exist_ok=True)
    k, t, laid = lips.model(), 0.0, []
    for ln in L:
        if ln.get("take"):
            y, r = sf.read(os.path.join(os.environ.get("KIDS_TAKES", os.path.join(clip, "takes")), ln["take"]))
            y = y.mean(1) if y.ndim > 1 else y
            y = y if r == R else resample_poly(y, R, r)
        else:
            y, _ = k.create(MV.say(ln["text"]), voice=ln["voice"], speed=float(ln.get("speed", 1.0)), lang="en-us")
            y = N.tidy(np.asarray(y, np.float32), R, 0.22)              # as vo_prep.py does it for a film with a narrator alone
        y = ready(np.asarray(y, float), ln)
        if "together" in ln:
            at = first + ln["together"]
        elif "at" in ln:
            at = first = ln["at"]
        else:
            at = first = t + ln["gap"]
        laid.append((ln, at, y))
        t = max(t, at + len(y) / R)
    out = np.zeros(int((t + P["tail"]) * R))
    for _, a, y in laid:
        i = int(a * R)
        out[i:i + len(y)] += y[:len(out) - i]
    if "limit" in P:
        out = limited(out, 10 ** (P["limit"] / 20))
    g = min(1.0, 0.9 / np.abs(out).max())
    for ln, a, y in laid:
        sf.write(os.path.join(D, ln["id"] + ".wav"), y * g, R)
    sf.write(os.path.join(A, "vo.wav"), resample_poly(out * g, 2, 1), 2 * R)
    json.dump([dict(who=ln["who"], take=ln["id"] + ".wav", text=ln.get("spoken", ln["text"]), laid=round(a, 4)) for ln, a, _ in laid], open(os.path.join(D, "lines.json"), "w"), indent=1)
    lips.main(os.path.join(D, "lines.json"), os.path.join(A, "vo.wav"), os.path.join(D, "all.json"))
    S = json.load(open(os.path.join(D, "all.json")))
    if any(ln.get("muffle") for ln in L):                               # after the listening, which needs the clear voice
        for ln, a, y in laid:
            if ln.get("muffle"):
                i = int(a * R)
                out[i:i + len(y)] += muffled(y) - y
        sf.write(os.path.join(A, "vo.wav"), resample_poly(out * g, 2, 1), 2 * R)
    for ln, s in zip([q[0] for q in laid], S):                          # "mouth_early": the mouth is already open on the first sound (a line that begins the film with a "B")
        if ln.get("mouth_early"):
            q = [r for r in s["sounds"]]
            while q[0][0] in "pbmˈˌ":                                  # the shut lips lie before the picture
                q.pop(0)
            q[0][1] = round(max(0.0, q[0][1] - ln["mouth_early"]), 3)
            s["sounds"] = q
    for (ln, at, _), s in zip(laid, S):
        if ln.get("first_word_at"):
            T, q = ln["first_word_at"], []
            for r in s["sounds"]:
                if r[0] in " ,":
                    break
                if r[0] not in "ˈˌ":
                    q.append(r)
            assert len(q) == len(T) - 1, "first_word_at of line " + ln["id"]
            for r, b, e in zip(q, T, T[1:]):
                r[1], r[2] = round(at + b, 3), round(at + e, 3)
            for i, r in enumerate(s["sounds"][:-1]):                       # a stress mark sits on the sound it belongs to
                if r[0] in "ˈˌ" and s["sounds"][i + 1] in q:
                    r[1] = r[2] = s["sounds"][i + 1][1]
            s["words"][0][1], s["words"][0][2] = q[0][1], q[-1][2]
    words, times, said = [], [], {}
    for (ln, a, y), s in zip(laid, S):
        w = ln["text"].split()
        assert len(w) <= len(s["words"]), "words of line " + ln["id"]
        if "together" in ln:
            continue
        words += w
        times += [q[1:] for q in s["words"][:len(w)]]
        t = (ln["text"] if ln["who"] == "narrator" else '"%s"' % ln["text"]).split()
        k = len(t) - ln.get("to_next", 0)
        for n, part in ((ln["line"], t[:k]), (ln["line"] + 1, t[k:])):
            if part:
                said.setdefault(n, []).append(" ".join(part))
    for i in range(len(times) - 1):                                     # one caption at a time, also when two friends overlap
        times[i][1] = min(times[i][1], times[i + 1][0])
    script = " ".join(" ".join(said[n]) for n in sorted(said))
    dur = round(len(out) / R, 3)
    open(os.path.join(clip, "script.txt"), "w", encoding="utf8").write(script)
    json.dump(dict(words=script.split(), times=times, duration=dur, lines=[" ".join(said[n]) for n in sorted(said)]), open(os.path.join(clip, "timings.json"), "w"), indent=0)
    json.dump([s for s in S if s["who"] != "narrator"], open(os.path.join(clip, "lips.json"), "w"), indent=1, ensure_ascii=False)
    print("\nid   who       from   until  before  dB   sure  words")
    end = 0.0
    for (ln, a, y), s in zip(laid, S):
        print("%-4s %-9s %5.2f  %5.2f  %5.2f  %3d  %.2f  %s" % (ln["id"], ln["who"], a, a + len(y) / R, a - end, ln["db"], s["match"], re.sub(r"\s+", " ", ln.get("spoken", ln["text"]))))
        end = a + len(y) / R
    print("length %.2f s, scaled by %.2f, loudest peak %.2f" % (dur, g, np.abs(out * g).max()))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
