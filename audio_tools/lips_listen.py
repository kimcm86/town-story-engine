"""Sound times of a RECORDED line (any voice, acted: slow, whispered, shouted), by listening. Used by lips.py; nothing is sent out.

1. A small speech model (wav2vec2-base-960h, Apache 2.0, 95 MB, ~/.cache/lips) says where every letter is heard: rough places.
2. Kokoro speaks the same text, twice, with its exact times: this is how each sound should look (spectrum) and how long it is.
3. One search over the whole line gives every sound a start and an end: it must look like its model sound, stay near the letters
   heard, have a sensible length; pauses, breaths and gasps between the words may be as long as they like.
4. m b p are put on the quiet dip of the closed lips. A laugh is read from its loud bursts."""
import json
import os
import re

import numpy as np
from scipy.fft import dct
from scipy.signal import resample_poly

DIR = os.path.expanduser("~/.cache/lips/")
URL = "https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/a19f851b3d42865797e410752b4c570c871e4825/"
H = 0.01                                             # one step, seconds
VOW = set("aeiouæɑɐɔəɚɛɜɪʊʌᵻAIOWYQ")
LONG = 3.0                                           # how much a stretched consonant costs against a stretched vowel
HISS, STOP = set("szʃʒʧʤfθ"), set("pbtdkg")
LAUGH = re.compile(r"^(h[aeiou]h?|a?ha+){2,}h?$|^(he|ha|ho)+$", re.I)
ONE = re.compile(r"^(sh+|m+)$", re.I)
_net = None


def net(x16):
    """log chances of every letter, one row per 20 ms"""
    global _net
    if _net is None:
        import onnxruntime as rt
        o = rt.SessionOptions()
        o.intra_op_num_threads = 2
        if not os.path.exists(DIR + "model_quantized.onnx"):
            raise SystemExit("missing: mkdir -p %s; curl -L -o %smodel_quantized.onnx %sonnx/model_quantized.onnx; curl -L -o %svocab.json %svocab.json" % (DIR, DIR, URL, DIR, URL))
        _net = rt.InferenceSession(DIR + "model_quantized.onnx", o, providers=["CPUExecutionProvider"]), json.load(open(DIR + "vocab.json"))
    x = (x16 - x16.mean()) / (x16.std() + 1e-7)
    y = _net[0].run(None, {_net[0].get_inputs()[0].name: x[None].astype(np.float32)})[0][0]
    return y - np.log(np.exp(y - y.max(1, keepdims=True)).sum(1, keepdims=True)) - y.max(1, keepdims=True)


def letters(x16, words):
    """[(word number, seconds)] of every letter heard, in order"""
    P = net(x16)
    tok, own = [], []
    for i, w in enumerate(words):
        for c in w.upper():
            if c in _net[1] and c != "|":
                tok.append(_net[1][c])
                own.append(i)
        tok.append(4)
        own.append(-1)
    tok, own = tok[:-1], own[:-1]
    n, T = len(tok), len(P)
    lab = [0]
    for t in tok:
        lab += [t, 0]
    D, B = np.full(len(lab), -1e9), np.zeros((T, len(lab)), np.int8)
    D[0], D[1] = P[0, 0], P[0, lab[1]]
    skip = np.array([j >= 2 and lab[j] != 0 and lab[j] != lab[j - 2] for j in range(len(lab))])
    for t in range(1, T):
        c = np.stack([D, np.append(-1e9, D[:-1]), np.where(skip, np.append([-1e9, -1e9], D[:-2]), -1e9)])
        B[t] = c.argmax(0)
        D = c.max(0) + P[t, lab]
    j = len(lab) - 1 if D[-1] > D[-2] else len(lab) - 2
    best = {}
    for t in range(T - 1, -1, -1):
        if j % 2:
            k = (j - 1) // 2
            if k not in best or P[t, lab[j]] > best[k][1]:
                best[k] = (t, P[t, lab[j]])
        j -= int(B[t, j])
    return [(own[k], best[k][0] * 0.02 + 0.0125, float(np.exp(best[k][1]))) for k in sorted(best) if own[k] >= 0], float(D.max() / T)


def looks(x16):
    """per 10 ms: 13 spectrum numbers + how they change; loudness (dB), loudness of the mouth band, share of hiss"""
    n = int(len(x16) / 160)
    y = np.append(np.zeros(200), np.append(x16, np.zeros(400)))
    F = np.stack([y[i * 160 + 80:i * 160 + 480] for i in range(n)]) * np.hanning(400)
    A = np.abs(np.fft.rfft(F, 512)) ** 2 + 1e-9
    f = np.arange(257) * 31.25
    mel = np.linspace(2595 * np.log10(1 + 80 / 700), 2595 * np.log10(1 + 7600 / 700), 28)
    c = 700 * (10 ** (mel / 2595) - 1)
    W = np.stack([np.clip(np.minimum((f - c[i]) / (c[i + 1] - c[i]), (c[i + 2] - f) / (c[i + 2] - c[i + 1])), 0, None) for i in range(26)])
    M = dct(np.log(A @ W.T + 1e-7), norm="ortho", axis=1)[:, :13]
    tot, band = 10 * np.log10(A.sum(1)), 10 * np.log10(A[:, (f > 500) & (f < 4000)].sum(1))
    hiss = 10 * np.log10(A[:, f > 3500].sum(1) / A[:, (f > 200) & (f < 3500)].sum(1))
    on = tot > tot.max() - 32
    M = (M - M[on].mean(0)) / (M[on].std(0) + 1e-6)
    d = np.gradient(M, axis=0) * 1.5
    return np.clip(np.hstack([M, d]), -3.5, 3.5), tot - tot.max(), band - band.max(), (hiss - np.median(hiss[on])) / (hiss[on].std() + 1e-6)


def model_sounds(k, text):
    """Kokoro's own reading: [(sound, word number, stressed, [its length per voice], [its looks per voice])]"""
    from lips import speak
    out = None
    for voice in ("af_sky", "am_puck", "af_heart"):
        a, ph = speak(k, dict(text=text, voice=voice))
        X = looks(resample_poly(a, 2, 3))[0]
        seq, w, new, st = [], -1, True, False
        for p, t0, t1 in ph:
            if p in " .,!?;:\u2014\u2026":
                new = True
            elif p in "\u02c8\u02cc":
                w, new, st = (w + 1 if new else w), False, (t0, p)
            elif p == "\u02d0" and seq:
                seq[-1][4] = t1
            else:
                w, new = (w + 1 if new else w), False
                seq.append([p, w, st[1] if st else "", st[0] if st else t0, t1])
                st = False
        for q in seq:
            a_, b_ = int(q[3] / H), max(int(q[3] / H) + 1, int(np.ceil(q[4] / H)))
            q[3:] = [[q[4] - q[3]], [X[max(0, min(a_, len(X) - 1)):b_]]]
        if out is None:
            out = seq
        else:
            assert len(out) == len(seq)
            for o, q in zip(out, seq):
                o[3] += q[3]
                o[4] += q[4]
    return out


def laugh(band, a, b):
    """he-he: open on every burst, a slit between; a long last "heee" goes over into a small smiling mouth"""
    e = np.convolve(np.pad(band, 2, "edge"), np.ones(5) / 5, "valid")
    pk = [t for t in range(a, b) if e[t] == e[max(a, t - 6):min(b, t + 7)].max() and e[t] > e[a:b].max() - 16]
    out, at = [], a
    for i, t in enumerate(pk):
        end = t + int(np.argmin(e[t:pk[i + 1]])) if i + 1 < len(pk) else b
        cut = min(end, max(at + 5, end - 6)) if i + 1 < len(pk) else end
        top = min(cut, at + 17) if cut - at > 25 else cut
        out += [("\u025b", at * H, top * H)] + ([("i", top * H, cut * H)] if cut > top else []) + ([("t", cut * H, end * H)] if end > cut else [])
        at = end
    return out or [("\u025b", a * H, b * H)]


def align(k, x, r, text):
    """-> [(sound, word number, stress mark, start, end)] in seconds of x, how sure the letters were (0..1)"""
    x16 = resample_poly(x, 16000, r) if r != 24000 else resample_poly(x, 2, 3)
    words = re.findall(r"[A-Za-z']+", text)
    X, L, B, HS = looks(x16)
    T = len(X)
    S = model_sounds(k, text)
    let, _ = letters(np.append(x16, np.zeros(400)), words)
    heard = {}
    for w, t, p in let:
        if p > 0.05:
            heard.setdefault(w, []).append(int(t / H))
    quiet = np.clip((-24 - L) / 10, 0, 1)                             # 1 = nothing is said
    near = np.array([B[max(0, t - 30):t + 31].max() for t in range(T)])
    dip = np.clip((near - B - 4) / 14, 0, 1)                          # 1 = as quiet as closed lips
    E = []
    for p, w, st, ln, lk in S:
        e = np.mean([np.min(np.linalg.norm(X[:, None] - q[None], axis=2), 1) for q in lk], 0) / 5.0
        if p in VOW:
            e = e + 0.9 * dip + 0.6 * quiet
        elif p == "m":                                                # hummed: less quiet than p b
            e = e + 0.9 * (1 - np.clip((near - B - 2) / 7, 0, 1)) + 0.35 * np.clip(HS + 0.7, 0, 1.5)      # and dull
        elif p in "pb":
            e = e + 0.9 * (1 - dip)
        elif p in STOP:
            e = e + 0.3 * (1 - dip)
        elif p in HISS:
            e = e + 0.5 * np.clip(0.8 - HS, 0, 1.5) + 0.4 * quiet
        else:
            e = e + 0.5 * quiet
        if w in heard:                                                # letters of other words do not belong here
            lo, hi = min(heard[w]) - 14, max(heard[w]) + 22
            t = np.arange(T)
            e = e + 0.06 * np.clip(np.maximum(lo - t, t - hi), 0, 25)
        E.append(e)
    gap = 1.15 - 1.0 * quiet
    C = [np.append(0, np.cumsum(e)) for e in E]
    G = np.append(0, np.cumsum(gap))
    ref = np.array([np.mean(q[3]) for q in S]) / H
    said = (T - quiet.sum()) / ref.sum()
    ref = np.maximum(ref * np.clip(said, 0.6, 2.2), 3)
    n = len(S)
    F = np.full((n + 1, T + 1), 1e9)                                  # best cost with sound i ending at t
    back = np.zeros((n + 1, T + 1), int)
    Fg, bg = np.zeros((n + 1, T + 1)), np.zeros((n + 1, T + 1), int)          # the same, after a pause
    Fg[0], bg[0] = G, 0
    for i, (p, w, st, _, _) in enumerate(S):
        src = Fg[i]
        dmax = min(T, 160 if p in VOW else 60)
        d = np.arange(2, dmax + 1)
        pen = 2.2 * np.log(d / ref[i]) ** 2
        if p not in VOW and not (p == "m" and i and S[i - 1][1] == w and (i + 1 == n or S[i + 1][1] != w)):     # "ummm" may be long, "mmme" is not
            pen = np.where(d > ref[i], LONG * pen, pen)
        for t in range(2, T + 1):
            m = d[d <= t]
            c = src[t - m] + C[i][t] - C[i][t - m] + pen[:len(m)]
            j = int(c.argmin())
            F[i + 1, t], back[i + 1, t] = c[j], t - m[j]
        if i + 1 == n or S[i + 1][1] != w:                            # after a word: a pause of any length, or none
            q, arg, o = F[i + 1] - G + 0.8, np.zeros(T + 1, int), F[i + 1]
            run = np.minimum.accumulate(q)
            arg = np.maximum.accumulate(np.where(q <= run, np.arange(T + 1), 0))
            v = run + G
            Fg[i + 1], bg[i + 1] = np.where(v < o, v, o), np.where(v < o, arg, np.arange(T + 1))
        else:
            Fg[i + 1], bg[i + 1] = F[i + 1], np.arange(T + 1)
    t, out = T, []
    for i in range(n, 0, -1):
        e = bg[i, t]
        a = back[i, e]
        out.append([S[i - 1][0], S[i - 1][1], S[i - 1][2], a, e])
        t = a
    out.reverse()
    i = 0
    while i < n:                                                      # closed lips (also two in a row: "mp"): on the quiet dip
        if out[i][0] not in "pbm":
            i += 1
            continue
        k = i
        while k + 1 < n and out[k + 1][0] in "pbm" and out[k + 1][3] - out[k][4] < 3:
            k += 1
        a, b = out[i][3], max(out[k][4], out[i][3] + 5)
        pre, post = out[i - 1] if i else None, out[k + 1] if k + 1 < n else None
        left, right = pre is not None and a - pre[4] < 3, post is not None and post[3] - b < 3     # joined to the sound before / after?
        lo, hi = max(1, a - 9), min(T - 1, b + 9)
        loud = L[lo - 1:hi + 1] > -28
        up = [lo + q - 1 for q in range(1, len(loud)) if loud[q] and not loud[q - 1]]
        down = [lo + q - 1 for q in range(1, len(loud)) if loud[q - 1] and not loud[q]]
        d = b - a
        if up and not left:                                           # after a silence: shut until it bursts out
            b = min(up, key=lambda q: abs(q - b)) + 1
            a = b - d
        elif down and not right:                                      # before a silence: shut when it stops
            a = min(down, key=lambda q: abs(q - a)) - 1
            b = a + d
        else:
            lo, hi = max(lo, a - 5, (pre[3] + pre[4]) // 2 if left else 0), min(hi, b + 5)
            c = lo + int(np.argmin(B[lo:hi] + 0.15 * np.abs(np.arange(lo, hi) - (a + b) / 2)))
            a = c - d // 2
            b = a + d
        a = max(a, pre[3] + 2 if left else pre[4] if pre else 0)
        b = max(a + 3, min(b, post[4] - 2 if right else post[3] if post else T))
        if left:
            pre[4] = a
        if right:
            post[3] = b
        for m in range(k + 1, n):                                     # nothing may end before it starts
            out[m][3] = max(out[m][3], out[m - 1][4])
            out[m][4] = max(out[m][4], out[m][3] + 1)
        for m in range(i, k + 1):
            out[m][3], out[m][4] = a + (b - a) * (m - i) // (k - i + 1), a + (b - a) * (m - i + 1) // (k - i + 1)
        i = k + 1
    for i, q in enumerate(out):                                       # a long "ooh": the word goes on as long as it is loud
        if q[0] in STOP or q[0] in HISS:
            continue
        hi, lo = out[i + 1][3] if i + 1 < n else T, out[i - 1][4] if i else 0
        while q[4] < hi and L[q[4]] > -20:
            q[4] += 1
        while q[3] > lo and L[q[3] - 1] > -20:
            q[3] -= 1
    res = []
    for w in range(max(q[1] for q in out) + 1):
        ws = [q for q in out if q[1] == w]
        if w < len(words) and LAUGH.match(words[w]):
            for p, a, b in laugh(B, ws[0][3], ws[-1][4]):
                res.append((p, w, "", a, b))
        elif w < len(words) and ONE.match(words[w]):                  # "shh", "mmm": one long sound, not letters
            res.append(("m" if words[w][0] in "mM" else "\u0283", w, "", ws[0][3] * H, ws[-1][4] * H))
        else:
            res += [(p, w_, s, a * H, b * H) for p, w_, s, a, b in ws]
    sure = np.mean([p for _, _, p in let]) if let else 0.0
    return res, float(sure), words


def record(who, text, res, words, at, sure):
    """the same form lips.py writes for Kokoro's own voice"""
    snd, ws = [], []
    for i, (p, w, s, a, b) in enumerate(res):
        if i and w != res[i - 1][1]:
            pa = res[i - 1][4]
            snd.append(["," if a - pa > 0.12 else " ", pa + at, a + at])
        if w == len(ws):
            ws.append([words[w] if w < len(words) else "", a + at, b + at])
        ws[-1][2] = b + at
        if s:
            snd.append([s, a + at, a + at])
        snd.append([p, a + at, b + at])
    rd = lambda q: [q[0], round(float(q[1]), 3), round(float(q[2]), 3)]      # noqa: E731
    t1 = round(float(ws[-1][2]), 3)
    return dict(who=who, text=text, match=round(sure, 3), t0=round(float(ws[0][1]), 3), t1=t1, end=t1, heard=True, words=[rd(q) for q in ws], sounds=[rd(q) for q in snd])
