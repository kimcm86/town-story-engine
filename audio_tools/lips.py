"""When is which sound spoken? Exact times for mouths that follow the words (bounce/core/lipsync.py).

    python3 audio_tools/lips.py <lines.json> <finished voice.wav> <out lips.json>

lines.json: [{"who": "sori", "voice": "af_sky", "pitch": 3.0, "speed": 1.0, "text": "..."}, ...] in spoken order.
The voice (Kokoro) decides itself how long every sound lasts. The model file does not give that number out, so it gets one more
output here, in memory only. Each line is spoken once more, exactly as before, and laid over the finished recording where it
fits best ("match" = 1.00: the same recording). So the times are the voice's own, not guessed by listening.
Needs: pip install onnx (Apache 2.0). A recorded human voice has no such numbers: that needs a listening aligner.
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
    ph = " ".join(k.tokenizer.phonemize(ln["text"], "en-us").split())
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
    e = e - head / 24000.0
    if ln.get("pitch"):
        with tempfile.TemporaryDirectory() as t:
            sf.write(t + "/a.wav", a, 24000)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "rubberband=pitch=%r:formant=shifted" % (2 ** (ln["pitch"] / 12)), t + "/b.wav"], check=True)
            a, _ = sf.read(t + "/b.wav")
    return a, [(c, float(e[i + 1]), float(e[i + 2])) for i, c in enumerate(ph)]


def main(lines, wav, out):
    lines = json.load(open(lines))
    x, r = sf.read(wav)
    x = x.mean(1) if x.ndim > 1 else x
    assert r == 24000
    k, res, at = model(), [], 0
    for ln in lines:
        a, ph = speak(k, ln)
        i = np.where(np.abs(a) > 0.02 * np.abs(a).max())[0]
        c = a[i[0]:i[-1]]
        y = x[at:]
        cc = correlate(y, c, "valid", "fft")
        en = np.sqrt(np.maximum((lambda q: q[len(c):] - q[:-len(c)])(np.concatenate([[0], np.cumsum(y ** 2)])), 1e-9))
        q = cc / en / np.linalg.norm(c)
        j = int(q.argmax())
        t = (at + j - i[0]) / r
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
        res.append(dict(who=ln["who"], text=ln["text"], match=round(float(q[j]), 3), t0=round(t + ph[0][1], 3), t1=round(max(w_[2] for w_ in words), 3),
                        words=[[a_, round(b, 3), round(c_, 3)] for a_, b, c_ in words], sounds=[[p, round(t + t0, 3), round(t + t1, 3)] for p, t0, t1 in ph]))
        at += j + len(c)
        print(ln["who"], ln["text"], "match %.3f" % q[j], [(a_, round(b, 2), round(c_, 2)) for a_, b, c_ in words])
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
