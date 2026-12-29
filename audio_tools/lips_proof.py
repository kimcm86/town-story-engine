"""How well do the mouth frames fit the sound? Numbers only, no picture needed.

    python3 audio_tools/lips_proof.py <lines.json> <lips.json> <voice.wav> [-v]

Uses the frames bounce/core/lipsync.py will show. A line's "take" is measured alone, so friends who talk at once are not mixed up.
  m b p         frames between the quiet dip of the closed lips and the nearest frame with shut lips. The dip is looked for in the sound
                itself; after a silence it is the last moment before the sound bursts out, before a silence the moment it stops
  loud vowels   share of the frames in the loud middle of each vowel with an open mouth
  pauses        silences over 0.15 s inside or between a friend's words: share of frames shut (one frame of easing at each end is free)"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), os.path.join(ROOT, "bounce", "core")]
import lips  # noqa: E402
import lips_listen as LL  # noqa: E402
import lipsync  # noqa: E402

FPS = lipsync.FPS
SHUT = ("M", "rest")


def sound(ln, src, x, at):
    """-> loudness per 10 ms (all, mouth band) and the time of step 0; only this friend's voice when there is a take"""
    if src.get("take"):
        y, r = sf.read(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), src["take"]))
        y = resample_poly(y, 24000, r) if r != 24000 else y
        i = np.where(np.abs(y) > 0.02 * np.abs(y).max())[0]
        j, _ = lips.place(x, y[i[0]:i[-1]], at)
        y = np.concatenate([np.zeros(12000), y[i[0]:i[-1]], np.zeros(12000)])
        t0, at = j / 24000 - 0.5, j
    else:
        t0 = max(0.0, ln["t0"] - 0.5)
        y = x[int(t0 * 24000):int((ln["t1"] + 0.6) * 24000)]
    _, L, B, _ = LL.looks(resample_poly(y, 2, 3))
    return L, B, t0, at


def dip(L, B, i):
    """the quiet moment of closed lips near step i -> (step, how much quieter than the voice around it)"""
    lo, hi = max(1, i - 9), min(len(B) - 1, i + 10)
    w = np.arange(lo, hi)
    if L[lo:hi].min() < -30:                                         # next to a silence: where the sound starts or stops
        s = L[lo - 1:hi + 1] > -28
        up, down = [lo + q - 1 for q in range(1, len(s)) if s[q] and not s[q - 1]], [lo + q - 1 for q in range(1, len(s)) if s[q - 1] and not s[q]]
        c = [(abs(q - i), q) for q in up + down]
        if c:
            return min(c)[1], 30.0
    q = int(w[np.argmin(B[lo:hi] + 0.15 * np.abs(w - i))])
    return q, B[max(0, q - 12):q + 13].max() - B[q]


def main(lines, lipf, wav, verbose=False):
    lines, L_ = json.load(open(lines)), json.load(open(lipf))
    x, r = sf.read(wav)
    x = resample_poly(x, 24000, r) if r != 24000 else x
    voice, at, off, vow, pau, n = lipsync.loudness(wav), 0, [], [], [], int(len(x) / 24000 * FPS) + 24
    lipsync.ends(L_, voice)
    for src, ln in zip(lines, L_):
        L, B, t0, at = sound(ln, src, x, at)
        tr = [k for k, _ in lipsync.frames(ln, n, 0.0, voice)[0]]
        step = lambda t: int(round((t - t0) / 0.01))                 # noqa: E731
        fr = lambda t: t * FPS - 0.5                                 # noqa: E731     frame whose middle is t
        for p, a, b in ln["sounds"]:
            if p in "pbm":
                q, deep = dip(L, B, step((a + b) / 2))
                f = fr(t0 + q * 0.01 + 0.005)
                shut = [k for k in range(max(0, int(f) - 9), min(n, int(f) + 11)) if tr[k] in SHUT]
                d = min((k - f for k in shut), key=abs) if shut else 99.0
                off.append(d)
                if verbose or abs(d) > 1:
                    print("  %-5s %-34s '%s' dip at %.2f s (%.0f dB): lips shut %s" % (ln["who"], ln["text"], p, t0 + q * 0.01, deep, "NEVER" if d == 99 else "%+.1f frames" % d))
            elif p in LL.VOW and b - a >= 0.06:
                for k in range(int(np.ceil(fr(a + (b - a) * 0.25))), int(fr(b - (b - a) * 0.25)) + 1):
                    i = step((k + 0.5) / FPS)
                    if 0 <= i < len(L) and L[i] > -10:
                        vow.append(tr[k] not in SHUT)
        i, end = step(ln["t0"]), step(ln["t1"])
        while i < end:
            j = i
            while j < end and L[j] < -28:
                j += 1
            if j - i > 15:
                fs = range(int(np.ceil(fr(t0 + i * 0.01))) + 1, int(fr(t0 + j * 0.01)))
                pau.append((sum(tr[k] == "rest" or tr[k] == "M" for k in fs), len(fs)))
                if verbose or pau[-1][0] < pau[-1][1]:
                    print("  %-5s %-34s pause %.2f-%.2f s: shut %d of %d frames" % ((ln["who"], ln["text"], t0 + i * 0.01, t0 + j * 0.01) + pau[-1]))
            i = j + 1
    o = np.abs(off)
    print("m b p: %d of %d shut within 1 frame of the dip (mean %.2f, worst %.1f)" % ((o <= 1.0).sum(), len(o), o.mean(), o.max()))
    print("loud vowels: mouth open in %d of %d frames (%.0f%%)" % (sum(vow), len(vow), 100 * np.mean(vow)))
    print("pauses over 0.15 s: %d, shut in %d of %d frames" % (len(pau), sum(a for a, _ in pau), sum(b for _, b in pau)))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4], verbose="-v" in sys.argv)
