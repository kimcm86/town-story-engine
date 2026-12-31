"""Effects a child hears on a phone. The method behind SFX_PHONE=1 of mix.py, and the check that names every effect that cannot be heard.

    python3 audio_tools/sfx_phone.py <clip>            after mix.py was run with SFX_PHONE=1
    python3 audio_tools/sfx_phone.py <clip> --plain    the same table for a film mixed the old way

A phone speaker plays almost nothing under 400 Hz, so all levels here are measured above 400 Hz: the loudest 80 ms of an effect against the mean level of the
voice while it speaks (0 dB = as loud as the voice). In sfx.json / sfx_extra.json a row may go on after the length:
    [time, name, gain, length or null, level, room]
  level = where the effect shall lie, dB against the voice: story-carrying -3..+2, supporting -10..-5, background -18 or lower. It then replaces the gain.
  room  = how far it stays from a word spoken at the same moment, dB (default -6). Outside the words nothing is turned down.
Rows without a level (steps, landings that foley.py finds by itself) take it from LEVEL by the start of their name; a name not listed keeps its old gain.
A thump that is all bass gets a knock on top, or a phone plays nothing of it.
Without SFX_PHONE mix.py ignores all of this and older films come out as they were, sample for sample.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 48000
W = int(.080 * SR)
LEVEL = {"step_": -10, "hit_soft": -10, "cloth": -17, "bodyfall": -5, "punch": -5, "hit_": -5, "whoosh": -8, "boing": 0, "thud": -2, "pop": -3, "ui_pop": -3, "splash": -2}
db = lambda v: 20 * np.log10(np.maximum(v, 1e-9))                                  # noqa: E731
amp = lambda d: 10 ** (d / 20)                                                     # noqa: E731


def hp(x):
    return sosfiltfilt(butter(4, 400, "high", fs=SR, output="sos"), np.pad(x, 2000))[2000:-2000]


def run(x):
    """loudness of every 80 ms window, one value a sample"""
    c = np.cumsum(np.concatenate([np.zeros(W // 2 + 1), np.asarray(x, float) ** 2, np.zeros(W - W // 2)]))
    return np.sqrt(np.maximum(c[W:] - c[:-W], 0)[:len(x)] / W)


def loud(x):
    return run(np.pad(x, W)).max()


class Phone:
    def __init__(self, vo):
        """vo: the voice track, 48 kHz"""
        self.on = np.abs(vo) > .01
        h = hp(vo)
        self.ref = np.sqrt(np.mean(h[self.on] ** 2)) if self.on.any() else .1       # 0 dB
        self.top = np.abs(vo).max() if self.on.any() else .8
        v = run(h)[::480]                                                          # the word around each 10 ms: its loudest part within 0.12 s
        self.word = np.max([np.roll(np.pad(v, 12), k)[12:-12] for k in range(-12, 13)], axis=0)
        self.word[self.word < self.ref * amp(-14)] = np.inf                          # nobody speaks

    def level(self, ev):
        if len(ev) > 4 and ev[4] is not None:
            return ev[4]
        return next((v for k, v in LEVEL.items() if ev[1].startswith(k)), None)

    def fit(self, x, ev):
        """x: the effect as mix.py would place it (gain and all)"""
        want = self.level(ev)
        if want is None or ev[2] <= 0 or not np.any(x):
            return x
        x = np.array(x, float)
        if loud(hp(x)) < loud(x) * amp(-8):                                         # all bass: a soft knock
            p = np.abs(x).max()
            x += hp(np.tanh(x / p * 4)) * p * .5
        if loud(hp(x)) < loud(x) * amp(-8):                                         # still nothing a phone can play: a round tap on its first hit
            p, u = np.abs(x).max(), np.arange(int(.12 * SR)) / SR
            k = max(0, int(np.argmax(np.abs(x) > .5 * p)) - int(.004 * SR))
            tap = np.sin(2 * np.pi * (560 * u + 1.2 * (1 - np.exp(-u / .01)))) * np.exp(-u / .022) * np.minimum(1, u / .003) * p * .6
            m = min(len(tap), len(x) - k)
            x[k:k + m] += tap[:m]
        x *= self.ref * amp(want) / loud(hp(x))
        x *= min(1, self.top / np.abs(x).max())                                     # never louder than the loudest voice
        X = run(hp(x))[::480]
        k = np.minimum(int(max(0, ev[0]) * SR) // 480 + np.arange(len(X)), len(self.word) - 1)
        g = np.minimum(1, self.word[k] * amp(ev[5] if len(ev) > 5 else -6) / np.maximum(X, 1e-9))
        g = np.convolve(np.pad(g, 2, "edge"), np.ones(5) / 5, "valid")
        return x * np.interp(np.arange(len(x)), np.arange(len(g)) * 480, g)


# ------------------------------------------------------------------ the check
BANDS = [(400, 700), (700, 1200), (1200, 2100), (2100, 3700), (3700, 7000)]


def rd(p):
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(o, np.float32).astype(float)


def check(clip, plain=False):
    """prints the table, gives back [(time, name, level, gap to the word, how far it stands out, verdict)]"""
    env = {k: v for k, v in os.environ.items() if k != "SFX_PHONE"}
    stems = os.path.join(clip, "audio", "_events.npz")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mix.py")] + ([repr(len(rd(os.path.join(clip, "audio", "mix.wav"))) / SR)]),
                   cwd=clip, check=True, stdout=subprocess.DEVNULL, env=dict(env, SFX_STEMS="audio/_events.npz", **({} if plain else {"SFX_PHONE": "1"})))
    Z = np.load(stems)
    os.remove(stems)
    vo, rest = Z["vo"], Z["vo"] + Z["music"] + Z["amb"]
    fin, mix = rd(os.path.join(clip, "audio", "final_audio.wav")), rd(os.path.join(clip, "audio", "mix.wav"))
    n = min(len(fin), len(mix), len(vo))
    G = (run(fin[:n]) + 1e-5) / (run(mix[:n]) + 1e-5)                                # what the mastering did at each moment
    h = hp(vo[:n]) * G
    on = np.abs(vo[:n]) > .01
    ref = np.sqrt(np.mean(h[on] ** 2)) if on.any() else .1
    P, V = Phone(vo), run(hp(vo[:n]))
    ev = json.load(open(os.path.join(clip, "sfx.json")))
    B = [butter(2, b, "band", fs=SR, output="sos") for b in BANDS]
    R = [run(sosfiltfilt(b, rest[:n])) for b in B]
    out = []
    print("  time  effect                 level  to the word  stands out")
    for k, q in enumerate(ev):
        x = Z["e%d" % k]
        i = int(max(0, q[0]) * SR)
        x = x[:max(0, n - i)]
        if q[2] <= 0 or not np.any(x):
            continue
        lv = run(hp(x)) * G[i:i + len(x)]
        word = np.where(V[i:i + len(x)] > P.ref * amp(-14), np.pad(np.repeat(P.word, 480), (0, n))[i:i + len(x)], np.inf)      # only where somebody really speaks
        gap = db((run(hp(x)) / word).max()) if np.isfinite(word).any() else None
        pad, own = np.pad(x, 4800), lv > lv.max() * amp(-6)                          # judged where the effect itself is loud, not in its tail
        out_by = max(float(np.max((db(run(sosfiltfilt(b, pad))[4800:-4800]) - db(r[i:i + len(x)] + 1e-4))[own])) for b, r in zip(B, R))
        L = float(db(lv.max() / ref))
        # a sound is noticed when in some moment and some part of the hearing it reaches at least what plays beside it, and is not too soft by itself
        v = "background" if L < -17 else "ok" if out_by >= 0 else "HIDDEN by voice or music"
        lvl = P.level(q)
        if L < -17 and (lvl if lvl is not None else -99) > -15:
            v = "TOO SOFT" if gap is None else "TOO SOFT (held down for a word)"
        out.append((q[0], q[1], round(L, 1), gap, round(out_by, 1), v))
        print("%6.2f  %-22s %5.1f  %11s  %10.1f  %s" % (q[0], q[1], L, "-" if gap is None else "%.1f" % gap, out_by, v), flush=True)
    bad = [q for q in out if q[5][:3] in ("HID", "TOO")]
    print("cannot be heard: %s" % (", ".join("%s at %.2f" % (q[1], q[0]) for q in bad) or "none"))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    sys.exit(1 if any(q[5][:3] in ("HID", "TOO") for q in check(os.path.abspath(sys.argv[1]), "--plain" in sys.argv)) else 0)
