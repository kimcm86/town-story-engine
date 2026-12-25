"""Give a finished film a new Kokoro voice without touching its pictures.

    python audio_tools/fit_voice.py <clip_dir> <voice> <out_dir> [Name ...]

With names, only the sentences with those words are spoken again; the rest of <clip_dir>/audio/vo.wav stays as it is.

Reads <clip_dir>/timings.json (the words and times the pictures were staged to). Every sentence is spoken alone, made
to last as long as the old one and put at the old start, so mouths and cuts still fit. Writes <out_dir>/vo.wav
(48 kHz mono) and <out_dir>/captions.json (the new voice's own word times), and prints how far words moved.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrate as N  # noqa: E402
from make_voice import KOKORO_DIR, kokoro_download, say  # noqa: E402

SR = 48000


def trim(a, sr):
    """Cut the silence before and after the speech (keeps 15 ms)."""
    h = int(sr * 0.01)
    e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)])
    on = np.where(e > 0.02 * e.max())[0]
    return a[max(0, on[0] * h - int(.015 * sr)): (on[-1] + 1) * h + int(.015 * sr)]


def main():
    clip, voice, out = sys.argv[1:4]
    only = set(sys.argv[4:])
    os.makedirs(out, exist_ok=True)
    tm = json.load(open(os.path.join(clip, "timings.json")))
    W, T = tm["words"], tm["times"]
    from kokoro_onnx import Kokoro
    kokoro_download()
    tts = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    ends = [i for i, w in enumerate(W) if re.search(r'[.!?]"?$', w) and w != 'set..."'] or [len(W) - 1]
    # a long sentence is also split at a pause when both parts have 3 words or more (shorter bits spoken alone sound chopped)
    for i in range(len(W) - 1):
        lo, hi = max([e + 1 for e in ends if e < i] or [0]), min(e for e in ends if e >= i)
        if W[i][-1] == "," and T[i + 1][0] - T[i][1] > 0.12 and i - lo >= 2 and hi - i >= 3:
            ends = sorted(set(ends + [i]))
    # a quote and its "says Tali." are one sentence for the voice
    sents, a = [], 0
    for e in ends:
        if e + 1 < len(W) and W[e].endswith('"') and W[e + 1] in ("says", "calls", "asks", "laughs", "shouts", "cries", "whispers"):
            continue
        sents.append((a, e + 1))
        a = e + 1
    mix = np.zeros(int((tm["duration"] + 0.5) * SR), np.float32)
    rates = []
    if only:
        old = sf.read(os.path.join(clip, "audio", "vo.wav"), dtype="float32")[0]
        mix[:len(old)] = old
        sents = [(a, b) for a, b in sents if only & {re.sub(r"\W", "", w) for w in W[a:b]}]
        print("spoken again:", [" ".join(W[a:b]) for a, b in sents])
    for a, b in sents:
        text, want = " ".join(W[a:b]), T[b - 1][1] - T[a][0]
        room = (T[b][0] if b < len(W) else tm["duration"]) - T[a][0] - 0.06
        s, sr = tts.create(say(text), voice=voice, speed=1.0, lang="en-us")
        s = trim(s, sr)
        speed = min(1.35, max(0.8, len(s) / sr / want))                   # let the voice itself speak faster or slower
        s, sr = tts.create(say(text), voice=voice, speed=speed, lang="en-us")
        s = trim(s, sr)
        k = min(1.12, max(0.92, len(s) / sr / want))                       # the small rest is stretched
        if len(s) / sr / k > room:
            k = len(s) / sr / room
        sf.write(os.path.join(out, "_s.wav"), s, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "_s.wav"), "-af", "atempo=%.4f" % k,
                        "-ar", str(SR), "-ac", "1", os.path.join(out, "_t.wav")], check=True)
        s = sf.read(os.path.join(out, "_t.wav"), dtype="float32")[0]
        s *= 0.12 / (np.sqrt(np.mean(s ** 2)) + 1e-9)                      # every sentence equally loud
        from scipy.ndimage import gaussian_filter1d, minimum_filter1d       # one loud syllable must not stick out
        g = np.minimum(1, 0.70 / np.maximum(abs(s), 1e-6))
        s = (s * gaussian_filter1d(minimum_filter1d(g, int(.012 * SR)), .003 * SR)).astype(np.float32)
        i = int(T[a][0] * SR)
        s = s[: len(mix) - i]
        if only:                                                           # take the old sentence out first
            j = int((T[b][0] - 0.03 if b < len(W) else tm["duration"]) * SR)
            mix[max(0, i - int(.02 * SR)):j] = 0
        mix[i:i + len(s)] += s
        rates.append((round(speed * k, 2), text))
    for f in ("_s.wav", "_t.wav"):
        os.remove(os.path.join(out, f))
    mix = np.clip(mix, -0.98, 0.98)[: int(tm["duration"] * SR)]
    sf.write(os.path.join(out, "vo.wav"), mix, SR)
    al = N.aligner()
    from scipy.signal import resample_poly
    new = al(resample_poly(mix, N.SR, SR).astype(np.float32) if N.SR != SR else mix, W)
    miss = sum(x is None for x in new)
    new = [list(map(float, x)) if x is not None else T[i] for i, x in enumerate(new)]
    json.dump({"words": W, "times": new}, open(os.path.join(out, "captions.json"), "w"))
    d = np.array([n[0] - o[0] for n, o in zip(new, T)])
    print("sentences %d, words %d, not aligned %d" % (len(sents), len(W), miss))
    print("word starts moved: mean %.3f s, 90%% within %.3f s, worst %.3f s" % (abs(d).mean(), np.quantile(abs(d), .9), abs(d).max()))
    for i in np.argsort(-abs(d))[:8]:
        print("  %6.2f s  %-10s %+.2f" % (T[i][0], W[i], d[i]))
    print("fastest / slowest sentence:", max(rates), min(rates))


if __name__ == "__main__":
    main()
