"""When is which sound spoken? Times for mouths that follow the words (bounce/core/lipsync.py).

    python3 audio_tools/lips.py <lines.json> <finished voice.wav> <out lips.json>

lines.json: a list in spoken order. Two kinds of lines, mixed as you like:
  {"who": "sori", "voice": "af_sky", "pitch": 3.0, "speed": 1.0, "text": "..."}     spoken by Kokoro
      The voice decides itself how long every sound lasts. The model file does not give that number out, so it gets one more output
      here, in memory only. The line is spoken once more, exactly as before, and laid over the finished recording where it fits
      best ("match" = 1.00: the same recording). Its numbers run LAG behind its sound; that is taken off here.
  {"who": "pado", "take": "mix/03_pado_3.wav", "text": "..."}                       any recorded or acted voice (no "voice")
      Found by listening (lips_listen.py). "take" (path from lines.json) is the single recording of this line: it is looked up in the
      finished voice, so lines that talk over each other stay apart. Without "take" the line is looked for in the whole recording.
Write the text as it is really spoken, numbers as words ("Hehe!" is read as a laugh).
lips_proof.py measures the result. "match" of a recorded line: how sure the letters were heard, 0-1.
Needs: pip install onnx (Apache 2.0); for recorded lines also the listening model, see lips_listen.py.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import correlate

DIR = os.path.expanduser("~/.cache/kokoro/")
LAG = 0.060                  # Kokoro's own numbers run this much behind its sound (measured on the dips of p b m and the hiss of s sh, 4 voices)


def model():
    import onnx
    import onnxruntime as rt
    from kokoro_onnx import Kokoro
    m = onnx.load(DIR + "kokoro-v1.0.onnx")
    m.graph.output.append(onnx.helper.make_empty_tensor_value_info("/encoder/Clip_output_0"))      # how many 25 ms steps every sound lasts
    fn = os.path.join(tempfile.mkdtemp(), "k.onnx")
    onnx.save(m, fn)
    del m
    s = rt.InferenceSession(fn, providers=["CPUExecutionProvider"])
    os.remove(fn)
    s._model_path = DIR + "kokoro-v1.0.onnx"
    return Kokoro.from_session(s, DIR + "voices-v1.0.bin")


def speak(k, ln):
    """-> sound, [(phoneme, start, end)] in seconds of that sound"""
    ph = " ".join(k.tokenizer.phonemize(ln["text"], "en-us").split()).replace("wʌzɐ", "wʌz ɐ").replace("aɪɐm ", "aɪ ɐm ")      # it writes "was a" and "I am" as one word
    ph = "".join(c for c in ph if c in k.tokenizer.vocab)
    tok = k.tokenizer.tokenize(ph)
    st = k.get_voice_style(ln["voice"])
    inp = dict(tokens=np.array([[0, *tok, 0]], np.int64), style=np.asarray(k._style_for(st, len(tok)), np.float32).reshape(1, 256),
               speed=np.array([ln.get("speed", 1.0)], np.float32))
    a, d = k.sess.run(None, inp)
    a, d = np.asarray(a).ravel(), np.asarray(d).ravel()
    e = np.concatenate([[0], np.cumsum(d)]) * (len(a) / d.sum()) / 24000.0
    from kokoro_onnx import trim_audio
    a, (head, _) = trim_audio(a)                                     # as Kokoro.create does before the pitch is raised
    e = np.maximum(e - head / 24000.0 - LAG, 0.0)
    if ln.get("pitch"):
        with tempfile.TemporaryDirectory() as t:
            sf.write(t + "/a.wav", a, 24000)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "rubberband=pitch=%r:formant=shifted" % (2 ** (ln["pitch"] / 12)), t + "/b.wav"], check=True)
            a, _ = sf.read(t + "/b.wav")
    return a, [(c, float(e[i + 1]), float(e[i + 2])) for i, c in enumerate(ph)]


def place(x, c, at):
    """where recording c lies in x, from sample `at` on -> (sample, how well it fits 0..1)"""
    y = x[at:]
    cc = correlate(y, c, "valid", "fft")
    en = np.sqrt(np.maximum((lambda q: q[len(c):] - q[:-len(c)])(np.concatenate([[0], np.cumsum(y ** 2)])), 1e-9))
    q = cc / en / np.linalg.norm(c)
    j = int(q.argmax())
    return at + j, float(q[j])


def kokoro_line(k, ln, x, at):
    a, ph = speak(k, ln)
    i = np.where(np.abs(a) > 0.02 * np.abs(a).max())[0]
    j, fit = place(x, a[i[0]:i[-1]], at)
    t = (j - i[0]) / 24000
    words, w = [], None                                      # spoken words with their own times
    txt = re.findall(r"[A-Za-z']+", ln["text"])
    for p, t0, t1 in ph:
        if p in " .,!?;:\u2014\u2026":
            w = None
        elif w is None:
            w = [txt[len(words)] if len(words) < len(txt) else "", t + t0, t + t1]
            words.append(w)
        else:
            w[2] = t + t1
    return dict(who=ln["who"], text=ln["text"], match=round(fit, 3), t0=round(t + ph[0][1], 3), t1=round(max(w_[2] for w_ in words), 3),
                words=[[a_, round(b, 3), round(c_, 3)] for a_, b, c_ in words], sounds=[[p, round(t + t0, 3), round(t + t1, 3)] for p, t0, t1 in ph]), j


def heard_line(k, ln, x, at, d, span):
    import lips_listen as LL
    if ln.get("take"):
        y, r = sf.read(os.path.join(d, ln["take"]))
        y = y.mean(1) if y.ndim > 1 else y
        if r != 24000:
            from scipy.signal import resample_poly
            y = resample_poly(y, 24000, r)
        i = np.where(np.abs(y) > 0.02 * np.abs(y).max())[0]            # a whisper after a loud hiss still counts
        a, b = i[0], i[-1]
        j, fit = (int(ln["laid"] * 24000) + int(a), 1.0) if "laid" in ln else place(x, y[a:b], at)      # dialogue.py knows where it laid it; in a crowd nobody can be found by sound
        if fit < 0.7:
            print("  WARNING: the take does not lie in the finished voice (fit %.2f): %s" % (fit, ln["take"]))
        a, b = max(0, a - 3600), min(len(y), b + 7200)
        j -= i[0] - a
        y = y[a:b]
    else:
        j, e = (int(q * 24000) for q in span)
        y = x[j:e]
    res, sure, words = LL.align(k, y, 24000, ln["text"])
    return LL.record(ln["who"], ln["text"], res, words, j / 24000, sure), j


def spans(x, lines):
    """no takes: where each line lies in the whole recording, by the letters heard"""
    import lips_listen as LL
    from scipy.signal import resample_poly
    ws, own = [], []
    for i, ln in enumerate(lines):
        w = re.findall(r"[A-Za-z']+", ln["text"])
        ws += w
        own += [i] * len(w)
    let, _ = LL.letters(resample_poly(x, 2, 3), ws)
    t = [[q[1] for q in let if own[q[0]] == i] for i in range(len(lines))]
    return [(max(0, q[0] - 0.4, (t[i - 1][-1] + q[0]) / 2 if i else 0), min(len(x) / 24000, q[-1] + 0.7, (q[-1] + t[i + 1][0]) / 2 if i + 1 < len(t) else 1e9))
            for i, q in enumerate(t)]


def main(lines, wav, out, listen=False):
    d = os.path.dirname(os.path.abspath(lines))
    lines = json.load(open(lines))
    x, r = sf.read(wav)
    x = x.mean(1) if x.ndim > 1 else x
    if r != 24000:
        from scipy.signal import resample_poly
        x = resample_poly(x, 24000, r)
    k, res, at = model(), [], 0
    heard = [listen or not ln.get("voice") for ln in lines]
    sp = spans(x, lines) if any(h and not ln.get("take") for h, ln in zip(heard, lines)) else [None] * len(lines)
    for ln, h, s in zip(lines, heard, sp):
        q, at = heard_line(k, ln, x, at, d, s) if h else kokoro_line(k, ln, x, at)
        res.append(q)
        print(ln["who"], ln["text"], "match %.2f" % q["match"], [(a_, round(float(b), 2), round(float(c_), 2)) for a_, b, c_ in q["words"]])
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q != "--listen"]                  # --listen: also Kokoro lines by listening (to compare)
    if len(a) != 3:
        sys.exit(__doc__)
    main(*a, listen="--listen" in sys.argv)
